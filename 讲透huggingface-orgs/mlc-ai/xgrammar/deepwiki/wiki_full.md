# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Package.swift](Package.swift)
- [README.md](README.md)
- [docs/defining_structures/json_generation.md](docs/defining_structures/json_generation.md)
- [docs/index.rst](docs/index.rst)
- [docs/start/constrained_decoding.md](docs/start/constrained_decoding.md)
- [docs/start/quick_start.md](docs/start/quick_start.md)
- [docs/using_xgrammar/engine_integration.md](docs/using_xgrammar/engine_integration.md)
- [include/module.modulemap](include/module.modulemap)

</details>



XGrammar is an open-source library designed for efficient, flexible, and portable structured generation for Large Language Models (LLMs) [README.md:36-37](). The project's core mission is to bring zero-overhead structured generation everywhere across diverse hardware, platforms, and inference engines [README.md:42-48](), [docs/index.rst:4-5](). 

This page provides a high-level overview of XGrammar's architecture, key features, and integration ecosystem. For detailed installation steps, refer to [Installation and Setup](#1.1). For hands-on usage examples, see the [Quick Start Guide](#1.2).

Sources: [README.md:36-48](), [docs/index.rst:4-5]()

## What is Structured Generation?

Structured generation forces LLM outputs to adhere strictly to a predefined format or schema (such as JSON, regular expressions, or custom context-free grammars) [README.md:38](). Without structural constraints, LLMs can produce malformed syntax or semantically invalid outputs. XGrammar implements **constrained decoding** to intercept token generation logits and mask out invalid tokens, guaranteeing 100% structural correctness [README.md:36-39](), [docs/start/constrained_decoding.md:3-5]().

Diagram: Structured Generation Pipeline Mapping

```mermaid
graph LR
    GrammarSpec["GrammarSpecification<br/>(xgrammar.Grammar)"]
    Compiler["GrammarCompiler<br/>(cpp/compiler/compiler.cc)"]
    CompiledObj["CompiledGrammar<br/>(cpp/grammar/grammar.h)"]
    Matcher["GrammarMatcher<br/>(cpp/grammar/grammar_matcher.cc)"]
    Logits["LLMRawLogits<br/>(float tensor)"]
    Bitmask["TokenBitmask<br/>(allocate_token_bitmask)"]
    Output["StructuredOutput<br/>(100% Valid)"]
    
    GrammarSpec --> Compiler
    Compiler --> CompiledObj
    CompiledObj --> Matcher
    Logits --> Matcher
    Matcher --> Bitmask
    Bitmask --> Logits
    Logits --> Output
    Output -.-> Matcher
```

Sources: [README.md:36-39](), [docs/start/constrained_decoding.md:26-30]()

## Problems XGrammar Solves

XGrammar addresses three main limitations in existing structured generation solutions:

1. **Correctness**: Eliminates syntax errors and schema deviations through token-level constrained decoding [README.md:36-39]().
2. **Performance**: Minimizes serving latency via multi-level caching, precomputed token bitmasks, and hardware-accelerated logits manipulation [README.md:40-41]().
3. **Portability**: Unifies deployment across operating systems (Linux, macOS, Windows), hardware backends (CPU, NVIDIA GPU, AMD GPU, Apple Silicon), and host languages (Python, C++, JavaScript, Swift) [README.md:42-45](), [Package.swift:14-16]().

Sources: [README.md:36-47](), [Package.swift:14-16]()

## Key Features

### 100% Structural Correctness

XGrammar maintains precise state machines during generation to compute valid token sets dynamically, preventing the model from deviating from the target grammar [README.md:38-39](), [docs/start/constrained_decoding.md:13]().

Sources: [README.md:36-39](), [docs/start/constrained_decoding.md:13]()

### Near-Zero Overhead Performance

Through efficient C++ implementations, precomputed finite state machines (`CompactFSM`), and CPU-GPU overlap pipelines, XGrammar achieves near-zero overhead during JSON generation [README.md:40-41](), [docs/using_xgrammar/engine_integration.md:38-42]().

Sources: [README.md:40-41](), [docs/using_xgrammar/engine_integration.md:38-42]()

### Universal Deployment

XGrammar is built for cross-platform integration, supporting multiple languages and inference frameworks [README.md:42-48]().

Sources: [README.md:42-48]()

### Multiple Input Formats

XGrammar normalizes multiple input specifications into an internal representation (`Grammar`), supporting EBNF, JSON Schema, Regular Expressions, Lark grammars, and Structural Tags [README.md:38](), [docs/start/quick_start.md:6-15]().

Sources: [README.md:38](), [docs/start/quick_start.md:6-15]()

## System Architecture Overview

XGrammar separates its pipeline into distinct layers, handling parsing, compilation, and runtime token matching using a high-performance C++ core bridged via foreign function interfaces [Package.swift:1-12]().

Diagram: Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph Layer1["Grammar Definition Layer"]
        Inputs["InputParsing<br/>(Grammar::from_ebnf / from_json_schema)"]
    end
    
    subgraph Layer2["Conversion Layer"]
        Converters["FormatConverters<br/>(cpp/grammar/json_schema_converter.cc)"]
    end
    
    subgraph Layer3["Grammar Core"]
        GrammarClass["GrammarClass<br/>(cpp/grammar/grammar.cc)"]
    end
    
    subgraph Layer4["Compilation Layer"]
        Compiler["GrammarCompiler<br/>(cpp/compiler/compiler.cc)"]
        Compiled["CompiledGrammar<br/>(cpp/grammar/compiled_grammar.cc)"]
    end
    
    subgraph Layer5["Matching Layer"]
        Matcher["GrammarMatcher<br/>(cpp/grammar/grammar_matcher.cc)"]
        BitmaskFn["apply_token_bitmask_inplace<br/>(cpp/support/bitmask.cc)"]
    end
    
    Inputs --> Converters
    Converters --> GrammarClass
    GrammarClass --> Compiler
    Compiler --> Compiled
    Compiled --> Matcher
    Matcher --> BitmaskFn
```

Sources: [include/module.modulemap:1-4](), [Package.swift:1-12]()

Diagram: Execution and Runtime Code Entity Mapping

```mermaid
graph LR
    TokenInput["TokenInput<br/>(tokenizer.decode)"]
    MatcherEngine["GrammarMatcher<br/>(cpp/grammar/grammar_matcher.cc)"]
    BitmaskGen["FillNextTokenBitmask<br/>(cpp/grammar/grammar_matcher.cc)"]
    LogitsMod["ApplyTokenBitmaskInplace<br/>(cpp/support/bitmask.cc)"]
    Sampler["TokenSampler<br/>(model.generate)"]

    TokenInput --> MatcherEngine
    MatcherEngine --> BitmaskGen
    BitmaskGen --> LogitsMod
    LogitsMod --> Sampler
    Sampler -.-> TokenInput
```

Sources: [docs/using_xgrammar/engine_integration.md:46-63]()

## Integration with LLM Inference Engines

XGrammar serves as the default structured generation backend for major open-source inference frameworks [README.md:48]().

| Inference Engine | Ecosystem | Integration Status |
|------------------|-----------|--------------------|
| **vLLM** | UC Berkeley / vLLM Project | Official Integration [README.md:28]() |
| **SGLang** | LMSys | Official Integration [README.md:30]() |
| **TensorRT-LLM** | NVIDIA | Official Integration [README.md:27]() |
| **MLC-LLM** | MLC Community | Official Integration [README.md:31]() |
| **OpenVINO GenAI** | Intel | Official Integration [README.md:25]() |
| **Modular MAX** | Modular | Official Integration [README.md:26]() |
| **Mirai (Uzu)** | Mirai | Official Integration [README.md:24]() |

Sources: [README.md:23-32](), [README.md:48]()

## Getting Started

To begin working with XGrammar:
- For detailed installation instructions via pip, conda, and from source, platform-specific setup, and verification steps, see [Installation and Setup](#1.1).
- For a rapid introduction with practical examples showing how to define grammars, compile them, and perform constrained generation using HuggingFace models, see the [Quick Start Guide](#1.2).

Sources: [README.md:52-69](), [docs/index.rst:11-12]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build_and_release.yaml](.github/workflows/build_and_release.yaml)
- [.github/workflows/routine_unit_test.yaml](.github/workflows/routine_unit_test.yaml)
- [.github/workflows/tmate.yaml](.github/workflows/tmate.yaml)
- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/developer_guide/building_docs.md](docs/developer_guide/building_docs.md)
- [docs/developer_guide/code_coverage.md](docs/developer_guide/code_coverage.md)
- [docs/start/installation.md](docs/start/installation.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides comprehensive instructions for installing XGrammar on your system, covering pre-built package installation via `pip` and `conda`, building from source using `scikit-build-core` and `CMake`, and platform-specific configurations for CPU, CUDA, and Metal [docs/start/installation.md:1-91](), [pyproject.toml:54-56]().

XGrammar is a hybrid library written in C++ and Python, leveraging the `apache-tvm-ffi` bridge for cross-language interop [pyproject.toml:18](). It provides high-performance, structured generation for LLMs across multiple hardware backends [pyproject.toml:4]().

Sources: [docs/start/installation.md:1-91](), [pyproject.toml:1-56]()

---

## Installation Options Overview

XGrammar can be installed through three primary pathways depending on user requirements:

| Method | Use Case | Build & Runtime Requirements |
|--------|----------|------------------------------|
| **Pip Installation** | Standard usage, fastest setup | Python ≥3.8, `pip`, prebuilt wheel [pyproject.toml:16-17]() |
| **Conda Installation** | Managed conda-forge environments | Conda, Python ≥3.8 [docs/start/installation.md:24-28]() |
| **Build from Source** | Development, custom C++ configurations | CMake, C++17 compiler, `scikit-build-core` [pyproject.toml:54-56]() |

### Installation Workflow

The following diagram maps high-level installation methods to underlying package management and build orchestration entities like `scikit-build-core` and `cmake`.

```mermaid
graph TD
    User["User"] --> Choice{"Installation Method"}
    Choice -->|Standard Usage| PyPI["PyPI Installation"]
    Choice -->|Environment Management| Conda["Conda Installation"]
    Choice -->|Development/Custom| Source["Build from Source"]
    
    PyPI --> PipInstall["python -m pip install xgrammar"]
    Conda --> CondaInstall["conda install -c conda-forge xgrammar"]
    
    Source --> Clone["git clone --recursive repository"]
    Clone --> PreCommit["pre-commit install"]
    PreCommit --> CMakeConfig["cp cmake/config.cmake ."]
    CMakeConfig --> ScikitBuild["pip install --no-build-isolation -e ."]
    
    PipInstall --> Verify["python -c 'import xgrammar; print(xgrammar)'"]
    CondaInstall --> Verify
    ScikitBuild --> Verify
    
    Verify --> Ready["Ready to Use"]
```

**Diagram: Installation Workflow Options**

Sources: [docs/start/installation.md:5-49](), [pyproject.toml:54-56](), [.pre-commit-config.yaml:11]()

---

## Installing via Pip and Conda

### Supported Platforms and Python Versions

XGrammar officially supports [docs/start/installation.md:7-10]():
* **Operating Systems**: Linux, macOS, and Windows [docs/start/installation.md:8]().
* **Hardware**: CPU, NVIDIA GPUs, AMD GPUs, Apple Silicon, and TPU [docs/start/installation.md:9]().
* **Python**: Python 3.9 and later in documentation [docs/start/installation.md:10](), with `pyproject.toml` establishing a minimum requirement of Python `>=3.8` [pyproject.toml:16]().

### Core Dependencies

The package automatically resolves and installs core runtime dependencies defined in `pyproject.toml`:

- `apache-tvm-ffi>=0.1.10`: TVM Foreign Function Interface bridge [pyproject.toml:18]()
- `pydantic`: Schema validation [pyproject.toml:19]()
- `torch>=1.10.0`: Tensor manipulation backend [pyproject.toml:20]()
- `transformers>=4.38.0`: Tokenizer loading and integration [pyproject.toml:27]()
- `numpy`: Numerical array operations [pyproject.toml:29]()
- `triton`: GPU compilation backend (restricted to Linux `x86_64`) [pyproject.toml:28]()

### Hardware-Specific Configurations

- **Standard (CPU / NVIDIA CUDA)**:
  ```bash
  python -m pip install xgrammar
  ```
- **Metal (Apple Silicon)**:
  To utilize Metal Performance Shaders (MPS) via `mlx-lm`, install the `metal` extra [docs/start/installation.md:21](), [pyproject.toml:52]().
  ```bash
  python -m pip install "xgrammar[metal]"
  ```

### Conda Installation
XGrammar packages are maintained on `conda-forge` [docs/start/installation.md:27]():
```bash
conda install -c conda-forge xgrammar
```

Sources: [pyproject.toml:16-52](), [docs/start/installation.md:1-29]()

---

## Building from Source

Building from source is required when modifying C++ internals or targeting custom compilation flags [docs/start/installation.md:37-39]().

### Prerequisites

- **C++ Compiler**: Requires C++17 compliance.
- **CMake**: Build configuration engine.
- **Build Orchestrator**: Ninja is recommended for fast C++ builds [docs/start/installation.md:79]().
- **Pre-commit**: Enforces formatting (`black`, `isort`, `clang-format`, etc.) [.pre-commit-config.yaml:1-75]().

### Python Package Build Process

1. **Clone Repository with Submodules**:
   ```bash
   git clone --recursive https://github.com/mlc-ai/xgrammar.git
   cd xgrammar
   ```
2. **Configure Environment and Install**:
   ```bash
   pre-commit install
   cp cmake/config.cmake .
   python3 -m pip install scikit-build-core apache-tvm-ffi
   python3 -m pip install --no-build-isolation -e .
   ```
   This invokes `scikit-build-core` as specified in `pyproject.toml` [pyproject.toml:56](). The editable flag (`-e`) triggers incremental builds on `import xgrammar` [docs/start/installation.md:48-52]().

### C++ Library Only Build
For native C++ or Rust integrations, the static library can be built via CMake directly without Python bindings [docs/start/installation.md:68-72]():
```bash
git clone --recursive https://github.com/mlc-ai/xgrammar.git && cd xgrammar
cp cmake/config.cmake .
mkdir build && cd build
cmake -G Ninja ..
ninja
```

### Python-C++ FFI Architecture

The following diagram bridges natural language configuration space to concrete code entities in `python/xgrammar/`, `cpp/tvm_ffi/tvm_ffi.cc`, and the compiled C++ core components.

```mermaid
graph LR
    subgraph "PythonSpace [python/xgrammar/]"
        G["Grammar"]
        GM["GrammarMatcher"]
        GC["GrammarCompiler"]
    end

    subgraph "FFIBridge [cpp/tvm_ffi/]"
        FFI["tvm_ffi.cc"]
    end

    subgraph "CppCore [cpp/]"
        LIB["xgrammar (Static Library)"]
    end

    G -->|"TVM-FFI Bindings"| FFI
    GM -->|"TVM-FFI Bindings"| FFI
    GC -->|"TVM-FFI Bindings"| FFI
    FFI -->|"Invokes C++ API"| LIB
```

**Diagram: Python-C++ FFI Bridge and Entity Mapping**

Sources: [pyproject.toml:18](), [docs/start/installation.md:51-52](), [pyproject.toml:55-56]()

---

## Platform-Specific Considerations

### Linux
- **Architectures**: Targets `x86_64` and `aarch64` [pyproject.toml:167]().
- **Triton Integration**: Automatically pulled on Linux `x86_64` for optimized GPU kernels [pyproject.toml:28]().
- **Wheel Repair**: Uses `auditwheel` while explicitly excluding `libtvm_ffi.so`, ensuring `apache-tvm-ffi` provides the shared library dynamically at import time [pyproject.toml:169]().

### macOS
- **Apple Silicon**: Supports `arm64` via `mlx-lm` [pyproject.toml:52, 172]().
- **Wheel Repair**: Uses `delocate-wheel` excluding `libtvm_ffi.dylib` with `--ignore-missing-dependencies` [pyproject.toml:174-177]().
- **Deployment Target**: Configured to `MACOSX_DEPLOYMENT_TARGET = "10.14"` [pyproject.toml:173]().

### Windows
- **Architectures**: Supports `AMD64` [pyproject.toml:180]().
- **Wheel Repair**: Uses `delvewheel` excluding `tvm_ffi.dll`, which is provided by `apache-tvm-ffi` [pyproject.toml:181-183]().

Sources: [pyproject.toml:166-183]()

---

## Verifying Installation and Troubleshooting

### Verification Steps
Execute the following python command to verify installation and confirm symbol resolution [docs/start/installation.md:32-35]():
```bash
python -c "import xgrammar; print(xgrammar)"
```

To run the complete Python test suite via `pytest`:
```bash
# Install testing extras
python3 -m pip install ".[test]"

# Run tests (excludes gated HuggingFace models if no token is set)
python3 -m pytest -m "not hf_token_required"
```

### Troubleshooting Common Issues

- **`ImportError: libtvm_ffi`**: Verify that `apache-tvm-ffi` is installed properly. XGrammar wheels exclude this library because it is supplied at runtime by the `apache-tvm-ffi` package [pyproject.toml:169, 177, 183]().
- **Triton Availability**: Triton kernel acceleration is exclusive to Linux `x86_64` platforms [pyproject.toml:28]().
- **Enabling C++ Stack Traces**: On Linux debug builds, stack traces can be enabled by setting `XGRAMMAR_ENABLE_CPPTRACE=ON` in CMake configuration.
- **C++ Unit Tests**: Enable GoogleTest integration by setting `XGRAMMAR_BUILD_CXX_TESTS=ON` in `cmake/config.cmake`.
- **Code Coverage**: Configure `XGRAMMAR_ENABLE_COVERAGE=ON` and run `./scripts/run_coverage.sh` [docs/developer_guide/code_coverage.md:1-19]().

Sources: [pyproject.toml:1-56](), [docs/start/installation.md:1-91](), [docs/developer_guide/code_coverage.md:1-19]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/tvm_ffi/tvm_ffi.cc](cpp/tvm_ffi/tvm_ffi.cc)
- [docs/defining_structures/json_generation.md](docs/defining_structures/json_generation.md)
- [docs/index.rst](docs/index.rst)
- [docs/start/constrained_decoding.md](docs/start/constrained_decoding.md)
- [docs/start/quick_start.md](docs/start/quick_start.md)
- [docs/start/workflow_of_xgrammar.md](docs/start/workflow_of_xgrammar.md)
- [docs/using_xgrammar/engine_integration.md](docs/using_xgrammar/engine_integration.md)
- [include/xgrammar/compiler.h](include/xgrammar/compiler.h)
- [python/xgrammar/compiler.py](python/xgrammar/compiler.py)
- [python/xgrammar/grammar.py](python/xgrammar/grammar.py)
- [tests/cpp/test_lark_converter.cc](tests/cpp/test_lark_converter.cc)

</details>



This guide provides a rapid introduction and practical examples showing how to define grammars, compile them, create matchers, and perform constrained generation using XGrammar. It covers the complete workflow from grammar definition to LLM output, focusing on Python APIs, batch processing, compilation caching, and structural tags.

Sources: [docs/start/quick_start.md:1-18](), [docs/start/workflow_of_xgrammar.md:1-21]()

---

## Basic Workflow and Data Flow

The XGrammar workflow consists of three primary stages: defining the output structure using EBNF, JSON Schema, or Structural Tags, compiling it into an optimized format using `GrammarCompiler`, and matching tokens during inference using `GrammarMatcher`.

### Mapping Input Formats to Code Entities
The following diagram bridges the conceptual "Natural Language Space" where users define constraints to the "Code Entity Space" representing the specific classes and functions in the codebase.

**Diagram: Mapping Input Formats to XGrammar Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EBNF["EBNFString"]
        JSON["JSONSchema"]
        Regex["RegexPattern"]
        Lark["LarkGrammar"]
        STag["StructuralTag"]
    end

    subgraph "CodeEntitySpace"
        Grammar["xgrammar.Grammar"]
        TokInfo["xgrammar.TokenizerInfo"]
        Compiler["xgrammar.GrammarCompiler"]
        Compiled["xgrammar.CompiledGrammar"]
        Matcher["xgrammar.GrammarMatcher"]
    end

    EBNF -->|"compile_grammar()"| Compiler
    JSON -->|"compile_json_schema()"| Compiler
    Regex -->|"compile_regex()"| Compiler
    Lark -->|"Grammar.from_lark()"| Grammar
    STag -->|"compile_structural_tag()"| Compiler

    Grammar --> Compiler
    TokInfo --> Compiler
    Compiler --> Compiled
    Compiled --> Matcher
    
    Matcher -->|"fill_next_token_bitmask()"| Bitmask["TokenBitmaskTensor"]
    Bitmask -->|"apply_token_bitmask_inplace()"| Logits["LLMLogits"]
```
Sources: [docs/start/quick_start.md:6-16](), [python/xgrammar/compiler.py:100-110]()

---

## Example 1: JSON Generation with Transformers

The most common use case is generating valid JSON. XGrammar provides high-level integration for HuggingFace `transformers` via `xgr.contrib.hf.LogitsProcessor`.

```python
import xgrammar as xgr
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, AutoConfig

# 1. Preparation: Load Model and Tokenizer
device = "cuda" if torch.cuda.is_available() else "cpu"
model_name = "meta-llama/Llama-3.2-1B-Instruct"
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.float32, device_map=device)
tokenizer = AutoTokenizer.from_pretrained(model_name)
config = AutoConfig.from_pretrained(model_name)

# 2. Compile Grammar: Built-in JSON support
# Note: vocab_size should match the LLM output logits dimension (config.vocab_size)
tokenizer_info = xgr.TokenizerInfo.from_huggingface(tokenizer, vocab_size=config.vocab_size)
grammar_compiler = xgr.GrammarCompiler(tokenizer_info)
compiled_grammar = grammar_compiler.compile_builtin_json_grammar()

# 3. Generate: Use the LogitsProcessor for automatic constraint enforcement
messages = [{"role": "user", "content": "Introduce yourself in JSON briefly."}]
texts = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
model_inputs = tokenizer(texts, return_tensors="pt").to(model.device)

xgr_logits_processor = xgr.contrib.hf.LogitsProcessor(compiled_grammar)
generated_ids = model.generate(
    **model_inputs, max_new_tokens=512, logits_processor=[xgr_logits_processor]
)
print(tokenizer.decode(generated_ids[0][len(model_inputs.input_ids[0]):], skip_special_tokens=True))
```

### Key Components
- `xgr.TokenizerInfo`: Encapsulates vocabulary information [docs/start/workflow_of_xgrammar.md:35-48](). It is critical to use the model's logit dimension (`config.vocab_size`) rather than the tokenizer's raw vocabulary size to account for padding.
- `xgr.GrammarCompiler`: Performs preprocessing to build automata and compute adaptive token mask caches [python/xgrammar/compiler.py:100-143]().
- `xgr.contrib.hf.LogitsProcessor`: Simplifies integration by handling the bitmask application loop within the standard HuggingFace `model.generate` call [docs/start/quick_start.md:67-75]().

Sources: [docs/start/quick_start.md:20-75](), [python/xgrammar/compiler.py:100-143]()

---

## Example 2: Batch Processing with Matchers

For serving engines, `xgr.BatchGrammarMatcher` allows parallel processing of multiple generation streams, significantly reducing Python-side overhead.

```python
import xgrammar as xgr

# Initialize matchers for each request in the batch
matchers = [xgr.GrammarMatcher(compiled_grammar) for _ in range(batch_size)]
# Allocate bitmask tensor: shape (batch_size, ceil(vocab_size / 32))
token_bitmask = xgr.allocate_token_bitmask(batch_size, tokenizer_info.vocab_size)
# Initialize batch matcher for multi-threaded processing
batch_matcher = xgr.BatchGrammarMatcher(max_threads=8)

# In each decoding step:
# 1. Fill the bitmask for the entire batch
batch_matcher.batch_fill_next_token_bitmask(matchers, token_bitmask)

# 2. Apply the bitmask to the logits on GPU (or CPU)
xgr.apply_token_bitmask_inplace(logits, token_bitmask.to(logits.device))

# 3. Accept sampled tokens for the entire batch
next_token_ids = sample(logits) 
batch_matcher.batch_accept_token(matchers, next_token_ids)
```

### Batch Operations API
- `batch_fill_next_token_bitmask`: Computes masks for multiple matchers in parallel on the C++ side [docs/using_xgrammar/engine_integration.md:76-89]().
- `batch_accept_token`: Updates states for all matchers in the batch based on a list of token IDs [docs/using_xgrammar/engine_integration.md:76-89]().
- `allocate_token_bitmask`: Creates a compressed `int32` bitset on the CPU to store constraints [docs/using_xgrammar/engine_integration.md:80-81]().
- `apply_token_bitmask_inplace`: Sets masked logits to `-inf` across backends like `triton`, `cpu`, and `torch_compile` [docs/using_xgrammar/engine_integration.md:54-58]().

Sources: [docs/using_xgrammar/engine_integration.md:69-89]()

---

## Performance Optimization: Compilation Cache

`xgr.GrammarCompiler` implements a thread-safe cache to reuse compilation results for identical structures, which is vital for complex JSON schemas or EBNF.

```python
# Enable cache with memory limits
grammar_compiler = xgr.GrammarCompiler(
    tokenizer_info, 
    max_threads=8,
    cache_enabled=True, 
    cache_limit_bytes=128 * 1024 * 1024 # 128MB limit
)

# First call: performs full compilation (automata construction + mask precomputation)
compiled_1 = grammar_compiler.compile_json_schema(schema_string)

# Second call: returns immediately from cache
compiled_2 = grammar_compiler.compile_json_schema(schema_string)
```

### Cache Behavior
- Input structures and schema strings serve as cache keys [docs/start/workflow_of_xgrammar.md:113-123]().
- Uses an LRU eviction policy governed by `cache_limit_bytes` [docs/start/workflow_of_xgrammar.md:113-116]().

Sources: [docs/start/workflow_of_xgrammar.md:113-130](), [python/xgrammar/compiler.py:100-143]()

---

## Advanced Feature: Structural Tags

Structural tags allow for mixing free-form text, reasoning, and structured tool calls in a single generation, supporting common model styles like Llama, Qwen, and DeepSeek.

```python
compiled_grammar = grammar_compiler.compile_structural_tag(structural_tag_json)
matcher = xgr.GrammarMatcher(compiled_grammar)
```

### Runtime Interaction Sequence
The following diagram maps the runtime interaction between the LLM engine and XGrammar components during the generation loop, bridging system execution steps to underlying classes.

**Diagram: Runtime Interaction Loop**
```mermaid
sequenceDiagram
    participant LLM as "LLMEngine"
    participant BGM as "BatchGrammarMatcher"
    participant GM as "GrammarMatcher"
    participant BM as "TokenBitmaskTensor"

    Note over LLM, BM: "Decoding Step i"
    LLM->>BGM: "batch_fill_next_token_bitmask(matchers, bitmask)"
    BGM->>GM: "Multi-threaded: fill_next_token_bitmask"
    GM-->>BGM: "Update Matcher State"
    BGM->>BM: "Write bitset data (int32)"
    LLM->>LLM: "apply_token_bitmask_inplace(logits, bitmask)"
    LLM->>LLM: "GPU Forward Pass and Sampling"
    LLM->>BGM: "batch_accept_token(matchers, next_tokens)"
    BGM->>GM: "Advance state machines (accept_token)"
```

Sources: [docs/using_xgrammar/engine_integration.md:34-89](), [include/xgrammar/compiler.h:105-107]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/grammar.cc](cpp/grammar.cc)
- [include/xgrammar/grammar.h](include/xgrammar/grammar.h)
- [tests/python/test_grammar_parser.py](tests/python/test_grammar_parser.py)

</details>



## Purpose and Scope

This page provides a high-level conceptual overview of the fundamental components underlying XGrammar. It explains what grammars are, how they are compiled into optimized execution artifacts, and how runtime components guide Large Language Model (LLM) generation via token masking. 

As a parent page, this section outlines the big-picture architecture and data flow. For deep technical details, internal implementations, and data structures, please refer to the dedicated child pages:
- For grammar structures and representations, see [Grammar Representation](#2.1).
- For compilation pipelines and optimizations, see [Grammar Compilation](#2.2).
- For runtime matching algorithms and bitmask generation, see [Grammar Matching](#2.3).

Sources: [include/xgrammar/grammar.h:37-82]()

---

## 2.1 Grammar Representation

The `Grammar` object represents the abstract syntax tree (AST) and structural definition of a context-free grammar (CFG) [include/xgrammar/grammar.h:37-41](). XGrammar uses extended Backus-Naur Form (EBNF) and supports conversions from various schema languages like JSON Schema [include/xgrammar/grammar.h:101-116](), regular expressions [include/xgrammar/grammar.h:133-135](), and Lark [include/xgrammar/grammar.h:137-146](). 

Internally, grammars are stored using memory-efficient Compressed Sparse Row (CSR) style arrays (`grammar_expr_data_` and `grammar_expr_indptr_`) to represent grammar expressions and rule expansions without excessive pointer overhead [include/xgrammar/grammar.h:73-76](). Rules are organized into named productions, where the root rule defines the entry point of valid LLM outputs [include/xgrammar/grammar.h:42-46]().

For detailed information on AST structures, rule definitions, and internal CSR layouts, see [Grammar Representation](#2.1).

Sources: [include/xgrammar/grammar.h:37-82](), [cpp/grammar.cc:43-88]()

---

## 2.2 Grammar Compilation

To enable real-time token masking during inference, raw grammars must be processed by the `GrammarCompiler` class. Grammar compilation bridges abstract grammar rules with concrete tokenizer vocabularies defined in `TokenizerInfo` [include/xgrammar/grammar.h:139-141]().

During compilation, the compiler simplifies rules, constructs Finite State Machines (FSMs), and precomputes token masks [cpp/grammar.cc:43-66](). The output is a `CompiledGrammar` object, which encapsulates the preprocessed artifacts and supports serialization for persistent caching [include/xgrammar/grammar.h:37-82]().

For detailed information on the compilation pipeline, multi-threaded worker pools, caching strategies, and tokenizer integration, see [Grammar Compilation](#2.2).

Sources: [include/xgrammar/grammar.h:137-156](), [cpp/grammar.cc:43-88]()

---

## 2.3 Grammar Matching

At runtime, the `GrammarMatcher` tracks the parser state and enforces structural correctness token by token [include/xgrammar/grammar.h:37-82](). Built upon an optimized `EarleyParser` implementation, the matcher processes accepted tokens and queries precomputed bitmasks [cpp/grammar.cc:90-175]().

The resulting bitmasks are packed into memory-efficient bitsets that directly mask LLM logits on CPU or GPU hardware [cpp/grammar.cc:90-175](). The matcher also supports speculative decoding via draft tree traversal and state rollbacks.

For detailed information on state management, token acceptance, and hardware acceleration kernels, see [Grammar Matching](#2.3).

Sources: [include/xgrammar/grammar.h:37-82](), [cpp/grammar.cc:90-175]()

---

## System Architecture & Data Flow

The following diagrams illustrate how XGrammar's components interact and bridge natural grammar specifications with execution-level code entities.

Title: "XGrammarObjectPipeline"
```mermaid
graph LR
    Grammar["Grammar<br/>include/xgrammar/grammar.h"]
    CompiledGrammar["CompiledGrammar<br/>include/xgrammar/compiler.h"]
    GrammarMatcher["GrammarMatcher<br/>include/xgrammar/matcher.h"]
    TokenizerInfo["TokenizerInfo<br/>include/xgrammar/tokenizer_info.h"]
    GrammarCompiler["GrammarCompiler<br/>include/xgrammar/compiler.h"]

    Grammar -->|"compile_grammar()"| GrammarCompiler
    TokenizerInfo -->|"vocabulary"| GrammarCompiler
    GrammarCompiler -->|"CompiledGrammar"| CompiledGrammar
    CompiledGrammar -->|"initialize"| GrammarMatcher
    GrammarMatcher -->|"fill_next_token_bitmask()"| TokenBitmask["TokenBitmask<br/>allocate_token_bitmask()"]
    TokenBitmask -->|"apply_token_bitmask_inplace()"| Logits["LLM Logits"]
```
Sources: [include/xgrammar/grammar.h:37-164]()

Title: "NaturalLanguageToCodeEntitySpace"
```mermaid
graph TB
    subgraph "Natural Language & Input Space"
        InputSpec["User EBNF / JSON Schema / Regex"]
    end

    subgraph "High-Level Python/C++ API"
        PyGrammar["xgrammar::Grammar<br/>include/xgrammar/grammar.h"]
        PyCompiler["xgrammar::GrammarCompiler<br/>include/xgrammar/compiler.h"]
        PyMatcher["xgrammar::GrammarMatcher<br/>include/xgrammar/matcher.h"]
    end

    subgraph "C++ Core Entity Space"
        CppGrammarImpl["xgrammar::Grammar::Impl<br/>cpp/grammar.cc"]
        CppGrammarParser["xgrammar::ParseEBNF<br/>cpp/grammar.cc"]
        CppJsonConverter["xgrammar::JSONSchemaToGrammar<br/>cpp/grammar.cc"]
        CppCompiledGrammar["xgrammar::CompiledGrammar<br/>include/xgrammar/compiler.h"]
    end

    InputSpec --> PyGrammar
    PyGrammar --> PyCompiler
    PyCompiler --> PyMatcher

    PyGrammar -.->|"PImpl Handle"| CppGrammarImpl
    PyGrammar -.->|"EBNF Parser"| CppGrammarParser
    PyGrammar -.->|"JSON Schema"| CppJsonConverter
    PyCompiler -.->|"outputs"| CppCompiledGrammar
```
Sources: [include/xgrammar/grammar.h:37-164](), [cpp/grammar.cc:40-88]()

---

# Page: Grammar Representation

# Grammar Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/grammar.cc](cpp/grammar.cc)
- [cpp/grammar_impl.h](cpp/grammar_impl.h)
- [include/xgrammar/grammar.h](include/xgrammar/grammar.h)
- [tests/python/test_grammar_parser.py](tests/python/test_grammar_parser.py)

</details>



This wiki page explains the internal Abstract Syntax Tree (AST) representation of grammars in XGrammar. It covers the `Grammar::Impl` class structure, how rules and expressions are stored, the CSR-style data format used for efficient storage and traversal, and the integration of Finite State Machines (FSMs) `[include/xgrammar/grammar.h:37-82]`, `[cpp/grammar_impl.h:25-70]`.

For information about parsing EBNF strings into this representation, see [EBNF Parser and Grammar Construction](#7.1). For compilation of grammars into finite state machines, see [Grammar Compilation](#2.2). For lower-level C++ implementation details, see [Grammar Internal Representation](#11.1).

## Overview

The `Grammar::Impl` class stores the complete AST of a Backus-Naur Form (BNF) grammar. Each grammar consists of:
- **Rules**: Named production rules, each defined by a `GrammarExpr` `[include/xgrammar/grammar.h:42-45]`.
- **GrammarExprs**: Expression nodes that define rule bodies (strings, character classes, sequences, choices, etc.) `[include/xgrammar/grammar.h:48-67]`.
- **Auxiliary data**: Finite State Machines (FSMs), lookahead assertions, and optimization metadata `[cpp/grammar_impl.h:79-101]`.

All grammars are internally normalized to a canonical form where rules reference other rules, and expressions are stored in a compact CSR (Compressed Sparse Row) format for efficient traversal `[include/xgrammar/grammar.h:70-81]`.

Sources: `[include/xgrammar/grammar.h:37-82]`, `[cpp/grammar_impl.h:25-70]`

## Grammar::Impl Class Structure

The internal implementation of the `Grammar` object uses a PImpl pattern, where `Grammar::Impl` holds the actual data structures `[cpp/grammar_impl.h:71]`.

### Natural Language to Code Entity Mapping

This diagram bridges high-level grammar concepts to the specific C++ classes and members used in the XGrammar codebase.

Title: "Grammar Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Rule["ProductionRule"] --> NL_Prod["Rule"]
        NL_Expr["GrammarExpression"] --> NL_Data["ExpressionBody"]
        NL_Root["EntryPoint"] --> NL_Start["RootRule"]
        NL_FSM["StateMachines"] --> NL_Engine["FSMGraph"]
    end

    subgraph "CodeEntitySpace"
        CE_Rule["Grammar::Impl::Rule"] --> CE_Fields["body_expr_id"]
        CE_Expr["Grammar::Impl::GrammarExprType"] --> CE_Types["TypeIdentifiers"]
        CE_Data["grammar_expr_data_"] --> CE_CSRData["CSRDataVector"]
        CE_Ptr["grammar_expr_indptr_"] --> CE_CSRPtr["CSRIndPtrVector"]
        CE_Root["root_rule_id_"] --> CE_RootID["RootRuleId"]
        CE_FSM["complete_fsm"] --> CE_CompactFSM["CompactFSM"]
    end

    NL_Rule --> CE_Rule
    NL_Expr --> CE_Expr
    NL_Expr --> CE_Data
    NL_Expr --> CE_Ptr
    NL_Root --> CE_Root
    NL_FSM --> CE_FSM
```

Sources: `[cpp/grammar_impl.h:71-150]`, `[cpp/grammar_impl.h:252-261]`

### Class Hierarchy

Title: "Grammar Internal Architecture"
```mermaid
classDiagram
    class Grammar_Impl {
        -vector~Rule~ rules_
        -vector~int32_t~ grammar_expr_data_
        -vector~int32_t~ grammar_expr_indptr_
        -int32_t root_rule_id_
        +CompactFSM complete_fsm
        +vector~optional~CompactFSMWithStartEnd~~ per_rule_fsms
        +unordered_set~int32_t~ allow_empty_rule_ids
        +NumRules() int32_t
        +GetRule(rule_id) Rule
        +GetRootRuleId() int32_t
    }
    
    class Rule {
        +string name
        +int32_t body_expr_id
        +int32_t lookahead_assertion_id
        +bool is_exact_lookahead
        +int32_t max_tokens
        +int32_t max_chars
        +string capture_name
        +bool is_lazy
        +optional~float~ temperature
    }
    
    class GrammarExpr {
        +GrammarExprType type
        +const int32_t* data
        +int32_t data_len
    }
    
    class GrammarExprType {
        <<enumeration>>
        kByteString
        kCharacterClass
        kCharacterClassStar
        kEmptyStr
        kRuleRef
        kSequence
        kChoices
        kTagDispatch
        kRepeat
        kToken
        kExcludeToken
    }
    
    Grammar_Impl "1" *-- "many" Rule
    Grammar_Impl "1" *-- "many" GrammarExpr
    GrammarExpr --> GrammarExprType
    Rule --> GrammarExpr : "references via body_expr_id"
```

Sources: `[cpp/grammar_impl.h:71-150]`, `[cpp/grammar_impl.h:252-261]`

## Rule Structure

Each `Rule` represents a production rule in the grammar with extensive metadata for controlled generation `[cpp/grammar_impl.h:74-101]`:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `std::string` | Unique identifier for the rule `[cpp/grammar_impl.h:76]`. |
| `body_expr_id` | `int32_t` | ID of the `GrammarExpr` defining the rule body `[cpp/grammar_impl.h:78]`. |
| `lookahead_assertion_id` | `int32_t` | Optional lookahead assertion expression ID (-1 if none) `[cpp/grammar_impl.h:81]`. |
| `is_exact_lookahead` | `bool` | Whether the lookahead assertion is exact `[cpp/grammar_impl.h:83]`. |
| `max_tokens` | `int32_t` | Token budget to bound LLM generation for this rule `[cpp/grammar_impl.h:87]`. |
| `max_chars` | `int32_t` | Unicode codepoint budget to bound generation `[cpp/grammar_impl.h:91]`. |
| `capture_name` | `std::string` | Name for matched input span retrieval `[cpp/grammar_impl.h:95]`. |
| `is_lazy` | `bool` | Committed-shortest matching semantics `[cpp/grammar_impl.h:98]`. |
| `temperature` | `optional<float>` | Rule-specific sampling temperature `[cpp/grammar_impl.h:100]`. |

Additionally, rules can have `SuffixStopInfo` metadata to handle hidden trailing bytes or markers for capture groups `[cpp/grammar_impl.h:104-123]`.

Sources: `[cpp/grammar_impl.h:74-123]`, `[include/xgrammar/grammar.h:37-45]`

## GrammarExpr Types and Formats

The `GrammarExprType` enum defines the building blocks of the grammar AST `[include/xgrammar/grammar.h:55-68]`, `[cpp/grammar_impl.h:43-56]`:

Title: "Grammar Expression Types"
```mermaid
graph TB
    subgraph "TerminalExpressions"
        A["kByteString"] --> A1["Literal string bytes"]
        B["kCharacterClass"] --> B1["Unicode character ranges"]
        C["kCharacterClassStar"] --> C1["[a-z]* optimization"]
        D["kEmptyStr"] --> D1["Empty string epsilon"]
        J["kToken"] --> J1["Specific token IDs"]
        K["kExcludeToken"] --> K1["Excluded token IDs"]
    end
    
    subgraph "ReferenceExpressions"
        E["kRuleRef"] --> E1["Reference to another rule"]
        F["kRepeat"] --> F1["Repetition {m,n}"]
    end
    
    subgraph "CompositeExpressions"
        G["kSequence"] --> G1["Concatenation of exprs"]
        H["kChoices"] --> H1["Alternation operator"]
        I["kTagDispatch"] --> I1["String-based branching"]
    end
    
    G --> A
    G --> B
    G --> E
    H --> G
    H --> A
```

Sources: `[cpp/grammar_impl.h:43-56]`, `[include/xgrammar/grammar.h:55-68]`

## CSR Storage Format

Grammar expressions are stored in a Compressed Sparse Row (CSR) format for memory efficiency and cache locality `[include/xgrammar/grammar.h:73-75]`.

Title: "CSR Data Flow"
```mermaid
graph LR
    subgraph "ExecutionSpace"
        User["GrammarBuilder"] --> AddExpr["AddSequence / AddChoices"]
    end

    subgraph "StorageSpace"
        Indptr["grammar_expr_indptr_"] --> PtrVec["Per-expression Offsets"]
        Data["grammar_expr_data_"] --> DataVec["Concatenated Payload Elements"]
    end

    subgraph "AccessSpace"
        Matcher["Grammar::Impl::GetGrammarExpr"] --> Lookup["O(1) Slice via indptr"]
    end

    User --> Indptr
    User --> Data
    Indptr --> Lookup
    Data --> Lookup
```

All `GrammarExpr` nodes are stored consecutively in a single data vector `grammar_expr_data_`, while `grammar_expr_indptr_` records the starting position of each expression `[cpp/grammar_impl.h:61-63]`.

Sources: `[cpp/grammar_impl.h:57-64]`, `[include/xgrammar/grammar.h:69-75]`, `[cpp/grammar_builder.cc:57-67]`

## Finite State Machines (FSMs) and Edges

During compilation, grammar rules and expressions are transformed into Finite State Machines (`FSM` and `CompactFSM`) `[cpp/fsm.h:204-216]`. Each state transition is represented by an `FSMEdge` structure `[cpp/fsm.h:33-69]`:

| Edge Type (`min` field) | `max` Field / Auxiliary Data | Description |
|-------------------------|------------------------------|-------------|
| `kCharRange` (`>= 0`)   | `max` = upper character bound | Matches a character range `[min, max]` `[cpp/fsm.h:41]`. |
| `kEpsilon` (`-1`)       | Unused | Epsilon transition (empty transition) `[cpp/fsm.h:43]`. |
| `kRuleRef` (`-2`)       | `max` = `rule_id` | References another grammar rule `[cpp/fsm.h:45]`. |
| `kEOS` (`-3`)           | Unused | Accepts the End-Of-Sequence token `[cpp/fsm.h:47]`. |
| `kRepeatRef` (`-4`)     | `aux_index` into `edge_aux_data` | Bounded repetition `[rule_id, lower, upper]` `[cpp/fsm.h:49]`. |
| `kToken` (`-5`)         | `aux_index` into `edge_aux_data` | Accepts a specific set of token IDs `[cpp/fsm.h:53]`. |
| `kExcludeToken` (`-6`)  | `aux_index` into `edge_aux_data` | Accepts any token not in the given set `[cpp/fsm.h:56]`. |

Sources: `[cpp/fsm.h:33-69]`, `[cpp/fsm.cc:38-140]`

## Programmatic Construction and Serialization

The `Grammar` class provides several static factory methods to construct grammars from various formats:
- `Grammar::FromEBNF` `[cpp/grammar.cc:43]`
- `Grammar::FromJSONSchema` `[cpp/grammar.cc:49]`
- `Grammar::FromRegex` `[cpp/grammar.cc:68]`
- `Grammar::FromLark` `[cpp/grammar.cc:76]`
- `Grammar::FromStructuralTag` `[cpp/grammar.cc:84]`
- `Grammar::BuiltinJSONGrammar` `[cpp/grammar.cc:172]`

Serialization is supported via JSON serialization helper functions to persist AST and CSR data structures `[cpp/grammar.cc:20-22]`.

Sources: `[cpp/grammar.cc:40-195]`, `[include/xgrammar/grammar.h:96-180]`

---

# Page: Grammar Compilation

# Grammar Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/compiled_grammar.cc](cpp/compiled_grammar.cc)
- [cpp/grammar_compiler.cc](cpp/grammar_compiler.cc)

</details>



This page documents the grammar compilation system, which transforms `Grammar` objects into optimized `CompiledGrammar` objects ready for runtime matching. The compilation process includes grammar optimization, FSM generation, and token mask precomputation. For information about grammar definition and construction, see [Grammar Representation](2.1).

## Overview

The `GrammarCompiler` class is the primary interface for transforming high-level grammar definitions into engine-ready artifacts. Compilation is a computationally expensive process involving multiple optimization passes, NFA-to-DFA conversion, and exhaustive token vocabulary testing. To mitigate this, XGrammar implements a two-tier caching strategy: a **Grammar-Level Cache** (implemented via `ThreadSafeCache`) for full compilation results and a **Rule-Level Cache** for sharing precomputed token masks across different grammars that reuse similar rules.

Sources: `[include/xgrammar/compiler.h:51-56]`, `[cpp/grammar_compiler.cc:27-29]`, `[cpp/grammar_compiler.cc:42-57]`

## GrammarCompiler Class

### Python API and Tokenizer Integration

The `GrammarCompiler` is associated with a specific `TokenizerInfo` because token masks are vocabulary-dependent. It manages a `ThreadPool` to parallelize the precomputation of token masks. The `TokenizerInfo` class provides critical vocabulary details, including vocabulary types and metadata.

```python
import xgrammar as xgr

# TokenizerInfo handles vocabulary decoding
tokenizer_info = xgr.TokenizerInfo.from_huggingface(hf_tokenizer)

compiler = xgr.GrammarCompiler(
    tokenizer_info,
    max_threads=8,          # Parallel token mask generation
    cache_enabled=True,     # Enable grammar-level LRU cache
    cache_limit_bytes=-1    # -1 means unlimited memory for cache
)
```

Sources: `[python/xgrammar/compiler.py:100-142]`, `[include/xgrammar/compiler.h:57-72]`, `[cpp/grammar_compiler.cc:27-29]`

### Compilation Methods

The `GrammarCompiler` provides several entry points depending on the input format. All methods eventually produce a `CompiledGrammar`.

| Method | Description | Input Type |
|--------|-------------|------------|
| `compile_grammar(grammar)` | Compiles a pre-constructed `Grammar` object. | `Grammar` |
| `compile_json_schema(schema, ...)` | Converts JSON schema to EBNF and compiles. Supports formatting options like `indent` and `separators`. | `dict`, `str`, or `pydantic.BaseModel` |
| `compile_regex(regex)` | Converts regex to EBNF and compiles. | `str` |
| `compile_structural_tag(tag, ...)` | Compiles dynamic structural tag formats for complex tool-calling or mixed-text scenarios. | `StructuralTag` |

Sources: `[python/xgrammar/compiler.py:144-210]`, `[include/xgrammar/compiler.h:74-99]`

## Compilation Pipeline Architecture

The diagram below bridges the high-level input formats to the internal C++ classes responsible for the transformation, establishing explicit links between natural language/system concepts and code entities.

Title: "Compilation Pipeline: System Component Association"
```mermaid
graph TB
    subgraph "InputSpace_Python"
        PY_SCHEMA["schema: Union[str, Type[BaseModel], Dict[str, Any]]"]
        EBNF_STR["ebnf_str: str"]
        TOK_PY["tokenizer_info: TokenizerInfo"]
    end
    
    subgraph "Frontend_Conversion"
        JSON_CONV["JSONSchemaToGrammar"]
        TAG_CONV["StructuralTagToGrammar"]
    end

    subgraph "Core_Entities_CPP"
        G_IMPL["xgrammar::Grammar::Impl"]
        G_MUT["xgrammar::GrammarMutator"]
        G_FSM["xgrammar::FSM"]
    end
    
    subgraph "Compilation_Engine"
        G_COMP["xgrammar::GrammarCompiler"]
        GL_CACHE["xgrammar::ThreadSafeCache"]
        RL_CACHE["xgrammar::RuleLevelCache"]
        MASK_GEN["xgrammar::GrammarMatcherForTokenMaskCache"]
    end

    subgraph "Output_Artifacts"
        C_GRAM["xgrammar::CompiledGrammar"]
        ADAPT_MASK["xgrammar::AdaptiveTokenMask"]
    end

    PY_SCHEMA --> JSON_CONV
    JSON_CONV --> G_COMP
    EBNF_STR --> G_COMP
    TOK_PY --> G_COMP
    
    G_COMP --> G_IMPL
    G_IMPL --> G_MUT
    G_MUT --> G_FSM
    
    G_COMP --> MASK_GEN
    MASK_GEN --> RL_CACHE
    RL_CACHE --> ADAPT_MASK
    
    G_COMP --> GL_CACHE
    GL_CACHE --> C_GRAM
```

Sources: `[cpp/grammar_compiler.cc:39-57]`, `[cpp/grammar_functor.h:23-30]`, `[include/xgrammar/compiler.h:57-111]`, `[python/xgrammar/base.py:9-10]`, `[cpp/grammar.cc:46-63]`, `[cpp/grammar.cc:81-85]`

## Grammar Optimization Passes

Before generating FSMs, the grammar undergoes normalization to simplify the matching logic. This is handled by functors and mutators that transform the internal `GrammarExpr` representation.

| Pass | Implementation Class | Purpose |
|------|----------------------|---------|
| **SubGrammarAdder** | `SubGrammarAdderImpl` | Recursively visits and adds rules from a subgrammar into a target `GrammarBuilder`. |
| **GrammarUnion** | `GrammarUnionFunctorImpl` | Creates a new grammar accepting strings from any of the input grammars via a new root rule. |
| **GrammarConcat** | `GrammarConcatFunctorImpl` | Creates a new grammar accepting concatenations of strings from input grammars in order. |
| **EBNF Parsing** | `ParseEBNF` | Parses EBNF strings into the initial AST-like `Grammar` representation. |

Sources: `[cpp/grammar_functor.cc:47-88]`, `[cpp/grammar_functor.cc:132-153]`, `[cpp/grammar_functor.cc:169-188]`, `[include/xgrammar/grammar.h:96-98]`, `[cpp/grammar_parser.h:103-103]`

## FSM Generation and Tokenizer Integration

For every rule, XGrammar builds a Finite State Machine (FSM). The `TokenizerInfo` provides the vocabulary necessary to map these FSM transitions to valid token IDs.

1. **AST to FSM**: Rules defined in `Grammar::Impl` are converted to FSM representations stored in `per_rule_fsms`. `[cpp/grammar.cc:32-32]`
2. **Compact Representation**: FSMs are stored as `CompactFSM` using `Compact2DArray<FSMEdge>` for memory efficiency. `[cpp/earley_parser.h:20-21]`
3. **Hashing**: A structural hash of the `ParserState` is used by the **Rule-Level Cache** to reuse precomputed token masks. `[cpp/earley_parser.h:183-185]`, `[cpp/grammar_compiler.cc:48-56]`
4. **Tokenizer Mapping**: `TokenizerInfo` provides access to the sorted decoded vocabulary for matching via `GetSortedDecodedVocab`. `[cpp/grammar_compiler.cc:151-152]`

Sources: `[include/xgrammar/compiler.h:51-56]`, `[cpp/grammar_compiler.cc:152-156]`, `[cpp/earley_parser.h:183-185]`

## Token Mask Precomputation

The `GrammarMatcherForTokenMaskCache` (inheriting from `EarleyParser`) performs the exhaustive simulation of the vocabulary against the grammar to generate `AdaptiveTokenMask` objects. `[cpp/grammar_compiler.cc:41-57]`

### AdaptiveTokenMask Storage Logic

To save memory, `AdaptiveTokenMask` dynamically chooses its internal representation based on the density of accepted vs rejected tokens.

Title: "AdaptiveTokenMask: Internal Storage Selection"
```mermaid
graph TD
    START["xgrammar::GrammarMatcherForTokenMaskCache::GetAdaptiveTokenMask"]
    CALC["Compute accepted/rejected/uncertain indices"]
    
    STORE_TYPE{"Density Check [USE_BITSET_THRESHOLD]"}
    
    BITSET["StoreType::kAcceptedBitset"]
    ACC_VEC["StoreType::kAccepted"]
    REJ_VEC["StoreType::kRejected"]

    START --> CALC
    CALC --> STORE_TYPE
    STORE_TYPE -->|"High Density (>1000)"| BITSET
    STORE_TYPE -->|"Low Density (Accepted < Rejected)"| ACC_VEC
    STORE_TYPE -->|"Low Density (Rejected < Accepted)"| REJ_VEC
```

Sources: `[cpp/grammar_compiler.cc:39-63]`, `[cpp/grammar_compiler.cc:135-137]`, `[cpp/compiled_grammar_impl.h:40-51]`

### Precomputation Optimization Techniques

* **Longest Common Prefix (LCP) Optimization**: In `AdaptCacheWithLookahead`, the compiler avoids re-matching prefixes shared by consecutive tokens in the sorted vocabulary by checking `lcp_len`. `[cpp/grammar_compiler.cc:178-185]`
* **Speculative Calculation**: `GetSpeculativeCalculation` identifies if a grammar state allows a character set that can instantly accept entire tokens based on the first character. `[cpp/grammar_compiler.cc:91-98]`
* **First Character Filtering**: `GetFirstCharacterMask` uses a `std::bitset<256>` to quickly prune tokens that cannot start at the current state. `[cpp/grammar_compiler.cc:100-104]`
* **Tag Dispatch Slicing**: For `TagDispatch` rules, `tag_dispatch_rule_id_to_second_slicing_bitset_` is used to accelerate token validation by checking if token substrings can be accepted by the start state of an AC automaton. `[cpp/grammar_compiler.cc:120-128]`

Sources: `[cpp/grammar_compiler.cc:73-128]`, `[cpp/grammar_compiler.cc:148-185]`

## CompiledGrammar and Serialization

The output of the compiler is a `CompiledGrammar`. This object is portable and can be serialized to JSON for persistence. It holds the optimized grammar and the precomputed token masks. `[cpp/compiled_grammar_impl.h:107-134]`

### Serialization Content
A serialized `CompiledGrammar` includes:
1. The optimized `Grammar` structure. `[python/xgrammar/compiler.py:31-33]`
2. Tokenizer metadata (to ensure compatibility upon loading). `[python/xgrammar/compiler.py:52-53]`
3. The memory usage estimation via `memory_size_bytes`. `[python/xgrammar/compiler.py:41-43]`

Sources: `[python/xgrammar/compiler.py:46-60]`, `[python/xgrammar/compiler.py:63-97]`, `[include/xgrammar/compiler.h:28-48]`, `[cpp/compiled_grammar.cc:167-173]`

## Caching Strategy Summary

XGrammar uses a multi-level cache to ensure near-zero overhead during repeated requests.

| Cache Level | Key | Value | Purpose |
|-------------|-----|-------|---------|
| **Grammar-Level** | Grammar + Configuration | `CompiledGrammar` | Avoid re-compiling the exact same grammar for the same model. `[include/xgrammar/compiler.h:51-56]` |
| **Rule-Level** | `ParserState` (Structural Hash) | `AdaptiveTokenMask` | Share precomputed results for common rules across different grammars. `[cpp/grammar_compiler.cc:48-56]` |

Sources: `[include/xgrammar/compiler.h:51-56]`, `[cpp/grammar_compiler.cc:42-57]`, `[cpp/grammar_compiler.cc:131-133]`

---

# Page: Grammar Matching

# Grammar Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/earley_parser.cc](cpp/earley_parser.cc)
- [cpp/earley_parser.h](cpp/earley_parser.h)
- [cpp/grammar_matcher.cc](cpp/grammar_matcher.cc)
- [include/xgrammar/matcher.h](include/xgrammar/matcher.h)
- [python/xgrammar/matcher.py](python/xgrammar/matcher.py)
- [tests/python/test_grammar_matcher_basic.py](tests/python/test_grammar_matcher_basic.py)

</details>



Grammar matching is the runtime core of XGrammar that validates whether token sequences conform to a specified grammar. After a grammar is compiled (`cpp/grammar_compiler.cc` [cpp/grammar_compiler.cc:6-30](), `python/xgrammar/compiler.py` [python/xgrammar/compiler.py:13-14]()), the matching engine uses an `EarleyParser` (`cpp/earley_parser.h` [cpp/earley_parser.h:1-5]()) to incrementally validate tokens as they are generated by an LLM, producing bitmasks that constrain which tokens can be sampled next.

## Purpose and Scope

The grammar matching system serves three primary functions:

1. **Token Validation**: Accept or reject individual token IDs based on whether they conform to the grammar (`GrammarMatcher::AcceptToken` in `include/xgrammar/matcher.h` [include/xgrammar/matcher.h:88-97]()).
2. **Bitmask Generation**: Produce efficient bitmasks indicating which tokens are valid at each generation step (`GrammarMatcher::FillNextTokenBitmask` in `include/xgrammar/matcher.h` [include/xgrammar/matcher.h:109-116]()).
3. **State Management**: Maintain parser state to support rollback, reset, and termination detection (`GrammarMatcher::Rollback` in `include/xgrammar/matcher.h` [include/xgrammar/matcher.h:155-160]()).

The matching engine operates on `CompiledGrammar` objects (`python/xgrammar/matcher.py` [python/xgrammar/matcher.py:13-13]()) and integrates directly with LLM inference loops to constrain generation.

Sources: [cpp/grammar_matcher.cc:1-7](), [python/xgrammar/matcher.py:1-3](), [include/xgrammar/matcher.h:40-66]()

## Architecture Overview

The grammar matching system consists of a Python API layer (`python/xgrammar/matcher.py` [python/xgrammar/matcher.py:1-146]()) and a C++ implementation layer (`cpp/grammar_matcher.cc` [cpp/grammar_matcher.cc:1-193]()). The Python `GrammarMatcher` class provides a high-level interface, while the C++ `GrammarMatcher` wraps an `EarleyParser` (`cpp/earley_parser.h` [cpp/earley_parser.h:44-162]()) for core logic.

### System Components to Code Entities

The following diagram bridges the natural language generation flow to specific classes, functions, and files in the codebase, connecting system names to code entities.

**Generation Flow and Code Mapping**
```mermaid
graph TB
    subgraph PythonAPI["python/xgrammar/matcher.py"]
        PyGrammarMatcher["GrammarMatcher"]
        PyBatchMatcher["BatchGrammarMatcher"]
        PyApplyMask["apply_token_bitmask_inplace"]
    end
    
    subgraph CppImplementation["cpp/grammar_matcher.cc"]
        CppGrammarMatcher["GrammarMatcher"]
        CppEarleyParser["EarleyParser"]
        CppParserState["ParserState"]
    end
    
    subgraph DataEntities["include/xgrammar/matcher.h"]
        CompiledGrammar["CompiledGrammar"]
        TokenBitmask["DLTensorInt32Bitmask"]
        Tokens["TokenIDsInt32"]
    end
    
    PyGrammarMatcher -->|"TVMFFIBridge"| CppGrammarMatcher
    PyBatchMatcher -->|"BatchFillNextTokenBitmask"| CppGrammarMatcher
    CppGrammarMatcher -->|"Inherits"| CppEarleyParser
    CppEarleyParser -->|"ManagesStates"| CppParserState
    
    CompiledGrammar -->|"ImplBinding"| CppGrammarMatcher
    CppGrammarMatcher -->|"FillNextTokenBitmask"| TokenBitmask
    Tokens -->|"AcceptToken"| CppGrammarMatcher
    TokenBitmask -->|"AppliedBy"| PyApplyMask
```

Sources: [cpp/grammar_matcher.cc:37-162](), [python/xgrammar/matcher.py:12-14](), [include/xgrammar/matcher.h:67-185]()

## The Earley Parser Approach

XGrammar uses an `EarleyParser` (`cpp/earley_parser.h` [cpp/earley_parser.h:1-5]()) for grammar matching. This algorithm is well-suited for constrained generation because it:

1. Supports arbitrary context-free grammars without requiring grammar transformations.
2. Processes input incrementally, validating one character at a time.
3. Maintains multiple parallel parsing states, handling ambiguous grammars efficiently.
4. Allows efficient backtracking for speculative decoding and rollback scenarios (`EarleyParser::PopLastStates` in `cpp/earley_parser.cc` [cpp/earley_parser.cc:107-124]()).

The Earley parser operates through three fundamental operations:
* **Predict**: When a rule reference is encountered, predict which rules could match next (`EarleyParser::Complete` in `cpp/earley_parser.cc` [cpp/earley_parser.cc:160-167]()).
* **Scan**: Accept a character if it matches the current position in any active parsing state.
* **Complete**: When a rule finishes, advance parent states that were waiting for it (`EarleyParser::Complete` in `cpp/earley_parser.cc` [cpp/earley_parser.cc:126-176]()).

Sources: [cpp/earley_parser.cc:126-176](), [cpp/earley_parser.h:1-5](), [cpp/earley_parser.h:44-162]()

## Core Components

### ParserState

The `ParserState` struct (`cpp/earley_parser.h` [cpp/earley_parser.h:44-162]()) represents a position in the parsing process. Each state tracks:

| Field | Purpose | Code Reference |
| :--- | :--- | :--- |
| `rule_id` | Which grammar rule is being processed | `ParserState::rule_id` [cpp/earley_parser.h:77-77]() |
| `sequence_id` | Which choice within the rule is active | `ParserState::sequence_id` [cpp/earley_parser.h:80-80]() |
| `element_id` | Position within the sequence or FSM node | `ParserState::element_id` [cpp/earley_parser.h:86-86]() |
| `rule_start_pos` | Where this rule started (parent node index) | `ParserState::rule_start_pos` [cpp/earley_parser.h:89-89]() |
| `sub_element_id` | Position within multi-byte elements | `ParserState::sub_element_id` [cpp/earley_parser.h:97-97]() |
| `repeat_count` | Number of times a repeated element has matched | `ParserState::repeat_count` [cpp/earley_parser.h:99-99]() |
| `partial_codepoint` | Accumulated codepoint for UTF-8 character validation | `ParserState::partial_codepoint` [cpp/earley_parser.h:103-103]() |
| `budget_deadline` | Token budget constraint for the current rule | `ParserState::budget_deadline` [cpp/earley_parser.h:94-94]() |

Sources: [cpp/earley_parser.h:44-162](), [cpp/earley_parser.h:178-185]()

### GrammarMatcher

The `GrammarMatcher` class (`include/xgrammar/matcher.h` [include/xgrammar/matcher.h:67-185]()) provides token-specific functionality:
* **Token Acceptance**: Validates token IDs against the grammar (`GrammarMatcher::AcceptToken` in `include/xgrammar/matcher.h` [include/xgrammar/matcher.h:97-97]()).
* **Stop Token Handling**: Detects when grammar completion allows accepting stop tokens (`EarleyParser::Complete` in `cpp/earley_parser.cc` [cpp/earley_parser.cc:141-142]()).
* **Token Bitmask Generation**: Populates a `DLTensor` with valid token masks (`GrammarMatcher::FillNextTokenBitmask` in `include/xgrammar/matcher.h` [include/xgrammar/matcher.h:116-116]()).
* **History Tracking**: Maintains `scanable_state_history_` and `rule_id_to_completable_states_` for rollback support (`EarleyParser::PopLastStates` in `cpp/earley_parser.cc` [cpp/earley_parser.cc:112-114]()).

Sources: [include/xgrammar/matcher.h:67-185](), [cpp/earley_parser.cc:107-124]()

## Matching Workflow

The typical workflow linking natural language generation loops to specific Python and C++ methods follows this pattern:

**Constrained Generation Loop and Code Mapping**
```mermaid
graph TB
    Init["InitializeMatcher<br/>xgr.GrammarMatcher"]
    FillMask["FillTokenMask<br/>GrammarMatcher::FillNextTokenBitmask"]
    ApplyMask["ApplyMaskInplace<br/>xgr.apply_token_bitmask_inplace"]
    Sample["SampleNextToken<br/>LLMSamplingEngine"]
    Accept["AcceptToken<br/>GrammarMatcher::AcceptToken"]
    CheckTerm{"IsTerminated<br/>GrammarMatcher::IsTerminated"}
    Done["CompleteGeneration"]
    
    Init --> FillMask
    FillMask --> ApplyMask
    ApplyMask --> Sample
    Sample --> Accept
    Accept --> CheckTerm
    CheckTerm -->|"No"| FillMask
    CheckTerm -->|"Yes"| Done
```

Sources: [include/xgrammar/matcher.h:67-185](), [python/xgrammar/matcher.py:58-146]()

## Token Acceptance Algorithm

When `AcceptToken` (`include/xgrammar/matcher.h` [include/xgrammar/matcher.h:88-97]()) is called, the following process occurs:

1. **Special Token Check**: Stop tokens receive special handling; if the root rule is completed, only stop tokens are accepted.
2. **Token Decoding**: The token ID is processed as a sequence of bytes (`TokenizerInfo` [cpp/grammar_compiler.cc:152-153]()).
3. **Earley Advance**: The parser attempts to advance through the grammar using the bytes (`EarleyParser` [cpp/earley_parser.h:1-5]()).
4. **State Updates**: If the token is valid, the matcher updates its internal history (`scanable_state_history_`, `rule_id_to_completable_states_`) to allow future rollbacks (`EarleyParser::PopLastStates` in `cpp/earley_parser.cc` [cpp/earley_parser.cc:112-114]()).

Sources: [include/xgrammar/matcher.h:88-97](), [cpp/earley_parser.cc:107-124]()

## Token Bitmask Generation

The `FillNextTokenBitmask` method (`include/xgrammar/matcher.h` [include/xgrammar/matcher.h:110-116]()) determines which tokens are valid at the current parsing position. It leverages precomputed `AdaptiveTokenMask` objects (`cpp/grammar_compiler.cc` [cpp/grammar_compiler.cc:63-63]()):

1. **Retrieve Current States**: Get all active `ParserState` objects from the current step.
2. **Lookup Adaptive Masks**: For each state, find its precomputed `AdaptiveTokenMask` in the `CompiledGrammar`.
3. **Process Uncertain Tokens**: For tokens marked as "uncertain" in the adaptive mask, speculatively test them by simulating the parser advance.
4. **Final Bitmask Assembly**: Combine definitely accepted tokens and validated uncertain tokens into the final bitmask (`DynamicBitset` [cpp/support/dynamic_bitset.h:36-36]()).

The result is a packed bitset stored in an int32 `DLTensor` (`python/xgrammar/matcher.py` [python/xgrammar/matcher.py:15-21]()).

Sources: [include/xgrammar/matcher.h:110-116](), [python/xgrammar/matcher.py:19-50](), [cpp/earley_parser.cc:26-26]()

## State Management and Rollback

### Rollback
The `Rollback(num_tokens)` method reverts the parser state by a specified number of tokens (`GrammarMatcher::Rollback` in `include/xgrammar/matcher.h` [include/xgrammar/matcher.h:155-160]()). This is essential for speculative decoding. Rollback is supported by popping `scanable_state_history_`, `rule_id_to_completable_states_`, and `capture_event_history_` (`EarleyParser::PopLastStates` in `cpp/earley_parser.cc` [cpp/earley_parser.cc:107-124]()).

Sources: [include/xgrammar/matcher.h:159-159](), [cpp/earley_parser.cc:107-124]()

### Reset
The `Reset()` method returns the matcher to its initial state, clearing history and returning to the grammar root (`include/xgrammar/matcher.h` [include/xgrammar/matcher.h:173-173]()).

Sources: [include/xgrammar/matcher.h:173-173]()

### Termination Detection
* `IsCompleted()`: Checks if the grammar's root rule has been fully matched by input accepted so far (`EarleyParser::IsCompleted` in `cpp/earley_parser.cc` [cpp/earley_parser.cc:26-26]()).
* `IsTerminated()`: Checks if the matcher has accepted a stop token and terminated generation (`include/xgrammar/matcher.h` [include/xgrammar/matcher.h:163-170]()).

Sources: [include/xgrammar/matcher.h:163-170](), [cpp/earley_parser.cc:26-26]()

## Speculative Decoding Support

XGrammar supports speculative decoding through `TraverseDraftTree` (`GrammarMatcher::TraverseDraftTree` in `include/xgrammar/matcher.h` [include/xgrammar/matcher.h:138-145]()). This validates an entire tree of draft tokens and generates bitmasks for all valid nodes in a single recursive traversal (`details::TraverseDraftTreeRecursive` in `cpp/grammar_matcher.cc` [cpp/grammar_matcher.cc:55-162]()).

**TraverseDraftTree Data Flow**
```mermaid
graph LR
    subgraph InputData["cpp/grammar_matcher.cc"]
        DraftTokens["draft_tokens"]
        NextToken["retrieve_next_token"]
        NextSibling["retrieve_next_sibling"]
    end
    
    subgraph RecursiveTraversal["cpp/grammar_matcher.cc"]
        DFS["TraverseDraftTreeRecursive"]
        AcceptCheck["AcceptToken"]
        FillMask["FillNextTokenBitmask"]
        Rollback["Rollback"]
    end
    
    subgraph OutputData["DLTensor"]
        BitmaskTensor["token_bitmask_2d"]
    end
    
    DraftTokens --> DFS
    NextToken --> DFS
    NextSibling --> DFS
    DFS --> AcceptCheck
    AcceptCheck --> FillMask
    FillMask --> BitmaskTensor
    FillMask --> DFS
    DFS --> Rollback
```

Sources: [cpp/grammar_matcher.cc:55-162](), [include/xgrammar/matcher.h:138-145]()

## Integration with LLM Inference

The bitmask is generated as an `int32` tensor (`python/xgrammar/matcher.py` [python/xgrammar/matcher.py:15-16]()). The function `apply_token_bitmask_inplace` applies this mask to LLM logits, setting invalid token values to `-inf` (`python/xgrammar/matcher.py` [python/xgrammar/matcher.py:58-81]()). Supported backends include:
* **CPU**: C++ implementation (`ApplyTokenBitmaskInplaceCPU` in `include/xgrammar/matcher.h` [include/xgrammar/matcher.h:32-37]()).
* **Triton**: Default CUDA implementation (`python/xgrammar/matcher.py` [python/xgrammar/matcher.py:166-167]()).
* **Torch Compile**: Multi-hardware support (`python/xgrammar/matcher.py` [python/xgrammar/matcher.py:168-169]()).
* **CUDA**: Native CUDA C++ extension (`python/xgrammar/matcher.py` [python/xgrammar/matcher.py:144-144]()).

Sources: [python/xgrammar/matcher.py:58-146](), [cpp/grammar_matcher.cc:167-193]()

---

# Page: Python API Reference

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/xgrammar/__init__.py](python/xgrammar/__init__.py)

</details>



This document provides a comprehensive high-level reference for XGrammar's Python API. The Python API exposes high-performance C++ grammar-guided generation capabilities through an intuitive, Pythonic interface designed to integrate seamlessly with LLM inference engines.

Sources: [python/xgrammar/__init__.py:1-66]()

## API Organization

XGrammar's Python API is organized into modular components handling grammar definitions, compilation, stateful matching, batching, tokenizer integration, and runtime configuration:

| Module | Primary Classes / Functions | Purpose |
|--------|----------------|---------|
| `xgrammar.grammar` | `Grammar`, `StructuralTagItem` | Grammar creation from EBNF, JSON Schema, regex, Lark, and structural tags [python/xgrammar/__init__.py:22]() |
| `xgrammar.compiler` | `GrammarCompiler`, `CompiledGrammar` | Compilation of grammars against tokenizers with caching and multi-threading [python/xgrammar/__init__.py:8]() |
| `xgrammar.matcher` | `GrammarMatcher`, `BatchGrammarMatcher` | Stateful token matching, bitmask generation, and parallel batch operations [python/xgrammar/__init__.py:23-31]() |
| `xgrammar.tokenizer_info` | `TokenizerInfo`, `VocabType` | Tokenizer vocabulary handling, special tokens, and metadata management [python/xgrammar/__init__.py:33]() |
| `xgrammar.config` | `max_recursion_depth`, `get_serialization_version` | Runtime safeguards, recursion limits, and serialization versioning [python/xgrammar/__init__.py:9-14]() |
| `xgrammar.testing` | (internal utilities) | Testing helpers, functors, and speculative decoding tools [python/xgrammar/__init__.py:1]() |

Sources: [python/xgrammar/__init__.py:1-66]()

## Python-C++ Architecture

The Python API wraps high-performance C++ implementations via underlying FFI bridges. Core classes inherit from base management objects which handle object lifecycles using internal handles across language boundaries.

### Python-C++ Layer Structure

**Diagram: Python-C++ API Binding Architecture**

```mermaid
graph TB
    subgraph "Python_Layer"
        [Grammar_Py]
        [GrammarCompiler_Py]
        [CompiledGrammar_Py]
        [GrammarMatcher_Py]
        [BatchGrammarMatcher_Py]
        [TokenizerInfo_Py]
        [StructuralTag_Py]
    end
    
    subgraph "Binding_Layer"
        [XGRObject]
        [core_module]
        [tvm_ffi_bridge]
    end
    
    subgraph "CPP_Core_Space"
        [xgrammar_Grammar]
        [xgrammar_GrammarCompiler]
        [xgrammar_CompiledGrammar]
        [xgrammar_GrammarMatcher]
        [xgrammar_TokenizerInfo]
    end
    
    [Grammar_Py] --> [XGRObject]
    [GrammarCompiler_Py] --> [XGRObject]
    [CompiledGrammar_Py] --> [XGRObject]
    [GrammarMatcher_Py] --> [XGRObject]
    [BatchGrammarMatcher_Py] --> [XGRObject]
    [TokenizerInfo_Py] --> [XGRObject]
    [StructuralTag_Py] -.->|"model_dump_json"| [core_module]
    
    [XGRObject] -->|"_handle"| [core_module]
    
    [core_module] -->|"TVM_FFI"| [tvm_ffi_bridge]
    [tvm_ffi_bridge] -->|"C_API_Dispatch"| [xgrammar_Grammar]
    [tvm_ffi_bridge] -->|"C_API_Dispatch"| [xgrammar_GrammarCompiler]
    [tvm_ffi_bridge] -->|"C_API_Dispatch"| [xgrammar_CompiledGrammar]
    [tvm_ffi_bridge] -->|"C_API_Dispatch"| [xgrammar_GrammarMatcher]
    [tvm_ffi_bridge] -->|"C_API_Dispatch"| [xgrammar_TokenizerInfo]
```

Sources: [python/xgrammar/__init__.py:1-33]()

### Typical Usage Workflow

**Diagram: End-to-End API Workflow**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        [JSON_Schema]
        [EBNF_String]
        [Regex_Pattern]
        [StructuralTag_Spec]
        [Lark_Syntax]
    end
    
    subgraph "Code_Entity_Space"
        [Grammar_from_json_schema]
        [Grammar_from_ebnf]
        [Grammar_from_regex]
        [Grammar_from_structural_tag]
        [Grammar_from_lark]
        [Grammar_Instance]
    end
    
    subgraph "Tokenizer_Context"
        [HF_Tokenizer]
        [TokenizerInfo_from_huggingface]
        [TokenizerInfo_Instance]
    end
    
    subgraph "Compilation_Pipeline"
        [GrammarCompiler_Instance]
        [CompileGrammar_Method]
        [CompiledGrammar_Instance]
    end
    
    subgraph "Runtime_Matching_Engine"
        [GrammarMatcher_Instance]
        [allocate_token_bitmask]
        [fill_next_token_bitmask]
        [apply_token_bitmask_inplace]
        [accept_token]
    end
    
    [JSON_Schema] --> [Grammar_from_json_schema]
    [EBNF_String] --> [Grammar_from_ebnf]
    [Regex_Pattern] --> [Grammar_from_regex]
    [StructuralTag_Spec] --> [Grammar_from_structural_tag]
    [Lark_Syntax] --> [Grammar_from_lark]
    
    [Grammar_from_json_schema] --> [Grammar_Instance]
    [Grammar_from_ebnf] --> [Grammar_Instance]
    [Grammar_from_regex] --> [Grammar_Instance]
    [Grammar_from_structural_tag] --> [Grammar_Instance]
    [Grammar_from_lark] --> [Grammar_Instance]
    
    [HF_Tokenizer] --> [TokenizerInfo_from_huggingface]
    [TokenizerInfo_from_huggingface] --> [TokenizerInfo_Instance]
    
    [TokenizerInfo_Instance] --> [GrammarCompiler_Instance]
    [Grammar_Instance] --> [CompileGrammar_Method]
    [GrammarCompiler_Instance] --> [CompileGrammar_Method]
    [CompileGrammar_Method] --> [CompiledGrammar_Instance]
    
    [CompiledGrammar_Instance] --> [GrammarMatcher_Instance]
    [GrammarMatcher_Instance] --> [allocate_token_bitmask]
    [allocate_token_bitmask] --> [fill_next_token_bitmask]
    [fill_next_token_bitmask] --> [apply_token_bitmask_inplace]
    [apply_token_bitmask_inplace] --> [accept_token]
    [accept_token] -.->|"loop"| [fill_next_token_bitmask]
```

Sources: [python/xgrammar/__init__.py:1-66]()

## Subsections and Detailed Modules

- [Grammar Definition and Construction](#3.1) — Document the `Grammar` class and its factory methods (`from_ebnf`, `from_json_schema`, `from_regex`, `from_lark`, `from_structural_tag`, `builtin_json_grammar`). Cover grammar combination operations (`union`, `concat`), `StructuralTagItem`, and serialization. For details, see [Grammar Definition and Construction](#3.1).
- [Grammar Compilation](#3.2) — Document the `GrammarCompiler` class, its constructor parameters (`tokenizer_info`, `max_threads`, cache configuration), compilation methods (`compile_grammar`, `compile_json_schema`, `compile_regex`, `compile_structural_tag`), and cache management. For details, see [Grammar Compilation](#3.2).
- [Grammar Matching and Validation](#3.3) — Document the `GrammarMatcher` class and its methods: `accept_token`, `accept_string`, `fill_next_token_bitmask`, `find_jump_forward_string`, `rollback`, `is_terminated`, `is_completed`, `reset`, `fork`, `get_captures`, and `traverse_draft_tree`. For details, see [Grammar Matching and Validation](#3.3).
- [Batch Processing](#3.4) — Document the `BatchGrammarMatcher` class for parallel processing of multiple matchers. Cover `batch_fill_next_token_bitmask`, `batch_accept_token`, `batch_accept_string`, and threading configuration. For details, see [Batch Processing](#3.4).
- [Token Bitmask Operations](#3.5) — Document token bitmask utilities: `allocate_token_bitmask`, `reset_token_bitmask`, `get_bitmask_shape`, `apply_token_bitmask_inplace`, and conversion functions (`bool_mask_to_bitmask`, `bitmask_to_bool_mask`). For details, see [Token Bitmask Operations](#3.5).
- [Tokenizer Integration](#3.6) — Document the `TokenizerInfo` class and its `from_huggingface` factory method. Cover vocabulary handling, special tokens, stop tokens, and metadata management. For details, see [Tokenizer Integration](#3.6).
- [Runtime Configuration and Safeguards](#3.7) — Document the `xgrammar.config` module: `get_max_recursion_depth`, `set_max_recursion_depth`, `max_recursion_depth` context manager, and `get_serialization_version`. For details, see [Runtime Configuration and Safeguards](#3.7).
- [Testing and Development Utilities](#3.8) — Document the `xgrammar.testing` module: `GrammarFunctor` transformations, `_json_schema_to_ebnf`, speculative decoding utilities, and other internal testing functions. For details, see [Testing and Development Utilities](#3.8).

Sources: [python/xgrammar/__init__.py:1-66]()

---

# Page: Grammar Definition and Construction

# Grammar Definition and Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/tvm_ffi/tvm_ffi.cc](cpp/tvm_ffi/tvm_ffi.cc)
- [docs/start/workflow_of_xgrammar.md](docs/start/workflow_of_xgrammar.md)
- [include/xgrammar/compiler.h](include/xgrammar/compiler.h)
- [python/xgrammar/compiler.py](python/xgrammar/compiler.py)
- [python/xgrammar/grammar.py](python/xgrammar/grammar.py)
- [tests/cpp/test_lark_converter.cc](tests/cpp/test_lark_converter.cc)
- [tests/python/test_grammar_matcher_structural_tag.py](tests/python/test_grammar_matcher_structural_tag.py)
- [tests/python/test_grammar_union_concat.py](tests/python/test_grammar_union_concat.py)
- [tests/python/test_json_schema_direct_converter.py](tests/python/test_json_schema_direct_converter.py)

</details>



## Purpose and Scope

This document details the `Grammar` class and its associated construction methods within the XGrammar Python API. The `Grammar` class represents a context-free grammar (CFG) using Extended Backus-Naur Form (EBNF) and provides factory methods to instantiate grammars from JSON Schemas, regular expressions, Lark grammars, EBNF strings, structural tags, and built-in JSON definitions. Additionally, this page covers grammar combination operations (`union`, `concat`), the `StructuralTagItem` structure, and serialization routines.

Sources: `[python/xgrammar/grammar.py:1-12](), [include/xgrammar/grammar.h:1-20]()`

---

## Grammar Class Overview

The `Grammar` class is the core Python abstraction for a context-free grammar in XGrammar [python/xgrammar/grammar.py:158-168](). It wraps an underlying C++ implementation (`Grammar::Impl`) and exposes methods for rule inspection, combination, and serialization.

### Key Characteristics
- **Inheritance**: Inherits from `XGRObject`, enabling cross-language object management via TVM-FFI [python/xgrammar/grammar.py:158]().
- **Format Specification**: Adheres to the GBNF (GGML BNF) grammar specification used by `llama.cpp` [python/xgrammar/grammar.py:163-168]().
- **String Conversion**: The `__str__` method renders the internal AST back into an EBNF string format [python/xgrammar/grammar.py:170-178]().

Sources: `[python/xgrammar/grammar.py:158-178](), [include/xgrammar/grammar.h:37-82]()`

---

## Grammar Construction Pipeline

The construction pipeline transforms high-level grammar inputs from natural language specifications or schema definitions into normalized, internal rule representations within the C++ core [python/xgrammar/grammar.py:39-156]().

Title: "Grammar Construction Data Flow"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        EBNFIn["EBNFTextSpecification"]
        JSONIn["JSONSchemaOrPydanticModel"]
        RegexIn["RegexPatternString"]
        LarkIn["LarkGrammarString"]
        TagIn["StructuralTagJSONOrList"]
    end
    
    subgraph PythonAPIModule["PythonAPIModule"]
        FromEBNF["Grammar.from_ebnf()"]
        FromJSON["Grammar.from_json_schema()"]
        FromRegex["Grammar.from_regex()"]
        FromLark["Grammar.from_lark()"]
        FromTag["Grammar.from_structural_tag()"]
        
        ConvSchema["_convert_schema_to_str()"]
        ConvTag["_convert_instance_to_str()"]
        GetStag["_get_structural_tag_str_from_args()"]
    end
    
    subgraph CPPCodeEntitySpace["CPPCodeEntitySpace"]
        ParseEBNF["ParseEBNF()"]
        JSONConv["JSONSchemaToGrammar()"]
        RegexConv["RegexToEBNF()"]
        LarkConv["LarkToGrammar()"]
        TagConv["StructuralTagToGrammar()"]
        GrammarBuilder["GrammarBuilder"]
        GrammarImpl["Grammar::Impl"]
    end
    
    EBNFIn --> FromEBNF
    JSONIn --> FromJSON
    RegexIn --> FromRegex
    LarkIn --> FromLark
    TagIn --> FromTag
    
    FromJSON --> ConvSchema
    FromTag --> GetStag
    GetStag --> ConvTag
    
    FromEBNF --> ParseEBNF
    ConvSchema --> JSONConv
    FromRegex --> RegexConv
    FromLark --> LarkConv
    ConvTag --> TagConv
    
    JSONConv --> ParseEBNF
    RegexConv --> ParseEBNF
    
    ParseEBNF --> GrammarBuilder
    GrammarBuilder --> GrammarImpl
    LarkConv --> GrammarImpl
    TagConv --> GrammarImpl
```

Sources: `[python/xgrammar/grammar.py:39-156](), [include/xgrammar/compiler.h:75-120]()`

---

## Construction Method Reference

### from_ebnf()
Constructs a `Grammar` from an EBNF string following the GBNF specification [python/xgrammar/grammar.py:180-192]().
- **Parameters**: `ebnf_string` (`str`), `root_rule_name` (`str`, default `"root"`).
- **Behavior**: Invokes C++ parsing routines and normalizes rule structures [cpp/grammar.cc:40-44]().

Sources: `[python/xgrammar/grammar.py:180-192](), [cpp/grammar.cc:40-44]()`

### from_json_schema()
Constructs a `Grammar` enforcing compliance with a JSON Schema, Pydantic model, or schema dictionary [python/xgrammar/grammar.py:76-115]().
- **Parameters**: `schema` (JSON string, dictionary, or `BaseModel` class), formatting flags (`any_whitespace`, `indent`, `separators`, `strict_mode`, `max_whitespace_cnt`, `any_order`) [include/xgrammar/compiler.h:75-83]().
- **Behavior**: Normalizes input schemas via `_convert_schema_to_str()` and converts them into EBNF expressions [python/xgrammar/grammar.py:76-115]().

Sources: `[python/xgrammar/grammar.py:76-115](), [include/xgrammar/compiler.h:75-83]()`

### from_regex()
Creates a `Grammar` from a regular expression pattern [cpp/grammar.cc:65-71]().
- **Parameters**: `regex` (`str`), `print_converted_ebnf` (`bool`).
- **Behavior**: Translates the regular expression to EBNF rules before building the grammar [cpp/grammar.cc:65-71]().

Sources: `[cpp/grammar.cc:65-71]()`

### from_lark()
Constructs a `Grammar` from Lark grammar syntax [tests/cpp/test_lark_converter.cc:12-19]().
- **Parameters**: `lark_string` (`str`), `tokenizer_info` (`Optional[TokenizerInfo]`), `named_grammars` (`Optional[List[Tuple[str, Union[str, Grammar]]]]`) [tests/cpp/test_lark_converter.cc:46-54]().
- **Behavior**: Parses Lark syntax dialects, handling terminals, directives, and `@name` references [tests/cpp/test_lark_converter.cc:43-80]().

Sources: `[tests/cpp/test_lark_converter.cc:12-80]()`

### from_structural_tag() and StructuralTagItem
Creates a grammar containing dynamic dispatch structures for tool calling and mixed text-structured formats [python/xgrammar/grammar.py:327-365]().
- **StructuralTagItem**: Defines discrete structural blocks with `begin`, `schema`, and `end` delimiters [tests/python/test_grammar_matcher_structural_tag.py:23-27]().
- **Behavior**: Parses arguments using `_get_structural_tag_str_from_args()` and invokes C++ structural tag compilation [python/xgrammar/grammar.py:118-156]().

Sources: `[python/xgrammar/grammar.py:118-156](), [tests/python/test_grammar_matcher_structural_tag.py:16-40]()`

### builtin_json_grammar()
Returns an optimized pre-compiled `Grammar` instance specifically for general JSON parsing [cpp/grammar.cc:88-172]().
- **Behavior**: Instantiates the hardcoded `kJSONGrammarString` directly within the C++ core [cpp/grammar.cc:169-172]().

Sources: `[cpp/grammar.cc:88-172]()`

---

## Grammar Combination Operations

Grammars can be combined dynamically using union and concatenation operators without manual string manipulation [tests/python/test_grammar_union_concat.py:11-85]().

| Operation | Python Method | Description | C++ Functor |
|-----------|---------------|-------------|-------------|
| **Union** | `Grammar.union(*grammars)` | Matches any one of the provided grammars (logical OR) [tests/python/test_grammar_union_concat.py:11-46]() | `GrammarUnionFunctor` [cpp/grammar.cc:175]() |
| **Concat** | `Grammar.concat(*grammars)` | Matches the sequential concatenation of input grammars [tests/python/test_grammar_union_concat.py:49-84]() | `GrammarConcatFunctor` [cpp/grammar.cc:179]() |

Sources: `[tests/python/test_grammar_union_concat.py:11-84](), [cpp/grammar.cc:174-180]()`

---

## Structural Tag & Lark Processing Pipeline

Advanced grammar specs like Lark files and Structural Tags require specialized intermediate processing before they reach the core `GrammarBuilder`.

Title: "Structural Tag and Lark Processing Pipeline"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        LarkSource["LarkStringOrNamedGrammars"]
        TagList["List[StructuralTagItem]OrJSON"]
    end

    subgraph PythonAPIModule["PythonAPIModule"]
        FromLarkPy["Grammar.from_lark()"]
        FromTagPy["Grammar.from_structural_tag()"]
        ConvertNamed["_convert_named_grammars_to_lists()"]
        GetStagStr["_get_structural_tag_str_from_args()"]
    end

    subgraph CPPCodeEntitySpace["CPPCodeEntitySpace"]
        LarkToGrammar["LarkToGrammar()"]
        StructuralTagToGrammar["StructuralTagToGrammar()"]
        StructuralTagAnalyzer["StructuralTagAnalyzer"]
        GrammarBuilder["GrammarBuilder"]
        GrammarImpl["Grammar::Impl"]
    end

    LarkSource --> FromLarkPy
    TagList --> FromTagPy
    
    FromLarkPy --> ConvertNamed
    FromTagPy --> GetStagStr
    
    ConvertNamed --> LarkToGrammar
    GetStagStr --> StructuralTagToGrammar
    
    LarkToGrammar --> GrammarBuilder
    StructuralTagToGrammar --> StructuralTagAnalyzer
    StructuralTagAnalyzer --> GrammarBuilder
    
    GrammarBuilder --> GrammarImpl
```

Sources: `[python/xgrammar/grammar.py:16-36](), [python/xgrammar/grammar.py:118-156](), [tests/cpp/test_lark_converter.cc:12-80]()`

---

## Internal Representation and Serialization

The internal C++ architecture uses a compressed CSR-style representation to store grammar rules and states efficiently [include/xgrammar/grammar.h:37-82]().

Title: "Internal Grammar Representation and PImpl Pattern"
```mermaid
classDiagram
    class Grammar {
        +ToString() string
        +SerializeJSON() string
        +static FromEBNF() Grammar
    }
    class Grammar_Impl {
        +vector~Rule~ rules_
        +vector~int32_t~ grammar_expr_data_
        +vector~int32_t~ grammar_expr_indptr_
        +CompactFSM complete_fsm
        +set~int32_t~ allow_empty_rule_ids
    }
    Grammar *-- Grammar_Impl : pimpl_
```

### Serialization Methods
- **`serialize_json()`**: Exports the grammar object into a JSON string via C++ persistence handlers [cpp/grammar.cc:187-187]().
- **`deserialize_json()`**: Rebuilds a `Grammar` instance from a validated JSON string representation [cpp/grammar.cc:189-195]().

Sources: `[include/xgrammar/grammar.h:37-82](), [cpp/grammar.cc:187-195]()`

---

# Page: Grammar Compilation

# Grammar Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/tvm_ffi/tvm_ffi.cc](cpp/tvm_ffi/tvm_ffi.cc)
- [docs/start/workflow_of_xgrammar.md](docs/start/workflow_of_xgrammar.md)
- [include/xgrammar/compiler.h](include/xgrammar/compiler.h)
- [python/xgrammar/compiler.py](python/xgrammar/compiler.py)
- [python/xgrammar/grammar.py](python/xgrammar/grammar.py)
- [tests/cpp/test_lark_converter.cc](tests/cpp/test_lark_converter.cc)
- [tests/python/test_grammar_compiler.py](tests/python/test_grammar_compiler.py)
- [tests/python/test_grammar_matcher_ebnf.py](tests/python/test_grammar_matcher_ebnf.py)
- [tests/python/test_grammar_matcher_json_schema.py](tests/python/test_grammar_matcher_json_schema.py)

</details>



This page documents the grammar compilation system, which transforms `Grammar` objects into optimized `CompiledGrammar` objects ready for runtime matching. The scope covers the `GrammarCompiler` class, its constructor parameters, individual compilation methods for various grammar formats, and multi-level cache management.

## Overview

The `GrammarCompiler` class is the primary interface for transforming high-level grammar definitions into engine-ready artifacts `[include/xgrammar/compiler.h:57-72]`. Compilation is a computationally expensive process involving multiple optimization passes, NFA-to-DFA conversion, and exhaustive token vocabulary testing. To mitigate this, XGrammar implements a two-tier caching strategy: a grammar-level LRU cache (`ThreadSafeCache`) for full compilation results and a rule-level cache for sharing precomputed token masks across different grammars that reuse similar rules `[include/xgrammar/compiler.h:51-56]`, `[cpp/grammar_compiler.cc:27-29]`, `[cpp/grammar_compiler.cc:42-57]`.

Sources: `[include/xgrammar/compiler.h:51-56]`, `[cpp/grammar_compiler.cc:27-29]`, `[cpp/grammar_compiler.cc:42-57]`

## GrammarCompiler Constructor Parameters

The `GrammarCompiler` is associated with a specific `TokenizerInfo` because token masks are vocabulary-dependent `[python/xgrammar/compiler.py:100-105]`. It manages a thread pool to parallelize the precomputation of token masks `[python/xgrammar/compiler.py:102-104]`.

```python
import xgrammar as xgr

tokenizer_info = xgr.TokenizerInfo.from_huggingface(hf_tokenizer)

compiler = xgr.GrammarCompiler(
    tokenizer_info,
    max_threads=8,          # Maximum number of threads for compilation
    cache_enabled=True,     # Whether to enable grammar-level LRU caching
    cache_limit_bytes=-1    # Maximum cache memory in bytes (-1 for unlimited)
)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tokenizer_info` | `TokenizerInfo` | (Required) | The vocabulary and tokenizer metadata associated with the target model `[python/xgrammar/compiler.py:109-120]`. |
| `max_threads` | `int` | `8` | The maximum number of threads used to compile grammars and precompute token masks `[python/xgrammar/compiler.py:111-123]`. |
| `cache_enabled` | `bool` | `True` | Whether to enable the internal grammar-level compilation cache `[python/xgrammar/compiler.py:112-126]`. |
| `cache_limit_bytes` | `int` | `-1` | The maximum memory usage limit for the compilation cache in bytes (`-1` means unlimited) `[python/xgrammar/compiler.py:113-128]`. |

Sources: `[python/xgrammar/compiler.py:100-142]`, `[include/xgrammar/compiler.h:57-72]`, `[cpp/grammar_compiler.cc:27-29]`

## Compilation Methods

The `GrammarCompiler` provides several entry points depending on the input grammar format `[include/xgrammar/compiler.h:74-109]`. All methods return an instance of `CompiledGrammar` `[python/xgrammar/compiler.py:144-185]`.

| Method | Description | Input Type |
|--------|-------------|------------|
| `compile_grammar(grammar)` | Compiles a pre-constructed `Grammar` object `[include/xgrammar/compiler.h:98-98]`. | `Grammar` |
| `compile_json_schema(schema, ...)` | Converts a JSON schema or Pydantic model to EBNF and compiles it. Supports formatting options like `indent` and `separators` `[python/xgrammar/compiler.py:144-185]`, `[include/xgrammar/compiler.h:75-83]`. | `dict`, `str`, or `Type[BaseModel]` |
| `compile_builtin_json_grammar()` | Compiles the built-in unrestricted JSON grammar `[include/xgrammar/compiler.h:86-86]`. | None |
| `compile_lark(lark_string, named_grammars)` | Compiles a Lark dialect grammar string with optional named imports `[include/xgrammar/compiler.h:93-95]`. | `str`, `List[NamedGrammar]` |
| `compile_regex(regex)` | Converts a regular expression string to EBNF and compiles it `[include/xgrammar/compiler.h:109-109]`. | `str` |
| `compile_structural_tag(structural_tag_json)` | Compiles a structural tag JSON specification for tool calling or mixed outputs `[include/xgrammar/compiler.h:106-106]`. | `str` |

Sources: `[python/xgrammar/compiler.py:144-210]`, `[include/xgrammar/compiler.h:74-109]`

## Cache Management

The compiler manages an LRU cache to store compiled results for identical grammar inputs, avoiding redundant preprocessing and FSM generation `[python/xgrammar/compiler.py:100-104]`, `[docs/start/workflow_of_xgrammar.md:115-122]`.

* `clear_cache()`: Clears the internal cache of compiled grammars, freeing associated memory `[include/xgrammar/compiler.h:111-112]`, `[tests/python/test_grammar_compiler.py:78-78]`.
* `get_cache_size_bytes()` / `GetCacheSizeBytes()`: Returns the approximate memory usage of the cache in bytes `[include/xgrammar/compiler.h:115-115]`.
* `cache_limit_bytes()` / `CacheLimitBytes()`: Returns the configured memory limit of the cache `[include/xgrammar/compiler.h:118-118]`.

Sources: `[include/xgrammar/compiler.h:111-118]`, `[docs/start/workflow_of_xgrammar.md:113-130]`, `[tests/python/test_grammar_compiler.py:78-85]`

## Compilation Pipeline Architecture

The diagram below maps user-facing inputs to internal C++ execution classes, bridging the natural language/schema space to code entity objects.

Title: "Compilation Pipeline System Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PY_SCHEMA["schema: Union[str, Type[BaseModel], Dict[str, Any]]"]
        EBNF_STR["ebnf_str: str"]
        TOK_PY["tokenizer_info: TokenizerInfo"]
    end
    
    subgraph "FrontendConversionCode"
        JSON_CONV["JSONSchemaToGrammar"]
        TAG_CONV["StructuralTagToGrammar"]
    end

    subgraph "CodeEntitySpaceCore"
        G_IMPL["xgrammar::Grammar::Impl"]
        G_MUT["xgrammar::GrammarMutator"]
        G_FSM["xgrammar::FSM"]
    end
    
    subgraph "CompilationEngine"
        G_COMP["xgrammar::GrammarCompiler"]
        GL_CACHE["xgrammar::ThreadSafeCache"]
        RL_CACHE["xgrammar::RuleLevelCache"]
        MASK_GEN["xgrammar::GrammarMatcherForTokenMaskCache"]
    end

    subgraph "OutputArtifacts"
        C_GRAM["xgrammar::CompiledGrammar"]
        ADAPT_MASK["xgrammar::AdaptiveTokenMask"]
    end

    PY_SCHEMA --> JSON_CONV
    JSON_CONV --> G_COMP
    EBNF_STR --> G_COMP
    TOK_PY --> G_COMP
    
    G_COMP --> G_IMPL
    G_IMPL --> G_MUT
    G_MUT --> G_FSM
    
    G_COMP --> MASK_GEN
    MASK_GEN --> RL_CACHE
    RL_CACHE --> ADAPT_MASK
    
    G_COMP --> GL_CACHE
    GL_CACHE --> C_GRAM
```

Sources: `[cpp/grammar_compiler.cc:39-57]`, `[cpp/grammar_functor.h:23-30]`, `[include/xgrammar/compiler.h:57-111]`, `[python/xgrammar/base.py:9-10]`, `[cpp/grammar.cc:46-63]`, `[cpp/grammar.cc:81-85]`

## Token Mask Precomputation and Storage

During compilation, `xgrammar::GrammarMatcherForTokenMaskCache` exhaustively tests vocabulary tokens against states to precompute matching rules `[cpp/grammar_compiler.cc:41-57]`. The resulting `xgrammar::AdaptiveTokenMask` chooses its internal storage representation dynamically based on token density.

Title: "AdaptiveTokenMask Internal Storage Selection"
```mermaid
graph TD
    START["xgrammar::GrammarMatcherForTokenMaskCache::GetAdaptiveTokenMask"]
    CALC["Compute accepted/rejected/uncertain indices"]
    
    STORE_TYPE{"Density Check [USE_BITSET_THRESHOLD]"}
    
    BITSET["StoreType::kAcceptedBitset"]
    ACC_VEC["StoreType::kAccepted"]
    REJ_VEC["StoreType::kRejected"]

    START --> CALC
    CALC --> STORE_TYPE
    STORE_TYPE -->|"High Density (>1000)"| BITSET
    STORE_TYPE -->|"Low Density (Accepted < Rejected)"| ACC_VEC
    STORE_TYPE -->|"Low Density (Rejected < Accepted)"| REJ_VEC
```

Sources: `[cpp/grammar_compiler.cc:39-63]`, `[cpp/grammar_compiler.cc:135-137]`, `[cpp/compiled_grammar_impl.h:40-51]`

---

# Page: Grammar Matching and Validation

# Grammar Matching and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/python/grammar_matcher.rst](docs/api/python/grammar_matcher.rst)
- [include/xgrammar/matcher.h](include/xgrammar/matcher.h)
- [python/xgrammar/matcher.py](python/xgrammar/matcher.py)
- [tests/python/test_grammar_matcher_basic.py](tests/python/test_grammar_matcher_basic.py)

</details>



This page documents the `GrammarMatcher` class and its methods, state machine behavior, and termination conditions for runtime validation of token sequences against compiled grammars `[include/xgrammar/matcher.h:40-46]()`. The matcher maintains a stateful parser that accepts tokens or strings, generates token bitmasks for LLM sampling, and supports rollback for speculative decoding `[include/xgrammar/matcher.h:40-66]()`.

## Overview

The `xgr.GrammarMatcher` class is the core runtime component for grammar-guided generation `[include/xgrammar/matcher.h:40-46]()`. It implements a non-deterministic pushdown automaton (NPDA) matching algorithm to validate characters and tokens against a BNF grammar `[include/xgrammar/matcher.h:43-46]()`. It efficiently generates token bitmasks to constrain LLM output by querying precomputed token masks from the `CompiledGrammar` `[include/xgrammar/matcher.h:47-50]()`.

Title: GrammarMatcher State Machine and Method Flow
```mermaid
graph TB
    subgraph "Python/C++ Matcher Lifecycle"
        Init["GrammarMatcher.__init__()"]
        Accept["accept_token() / accept_string()"]
        FillMask["fill_next_token_bitmask()"]
        Check["is_terminated()"]
        Rollback["rollback()"]
        Reset["reset()"]
        
        Init --> Accept
        Accept --> FillMask
        FillMask --> Accept
        Accept --> Check
        Check -->|"Not terminated"| Accept
        Check -->|"Terminated"| End["End: Stop Token Accepted"]
        Accept --> Rollback
        Rollback --> Accept
        Init --> Reset
        Accept --> Reset
        Reset --> Accept
    end
    
    style Init fill:none
    style End fill:none
```
Sources: `[python/xgrammar/matcher.py:12-13]()`, `[include/xgrammar/matcher.h:40-66]`, `[include/xgrammar/matcher.h:67-160]()`

The matcher operates in a loop: at each step, `fill_next_token_bitmask()` generates constraints for the next token, the LLM samples a token respecting those constraints, and `accept_token()` advances the parser state `[include/xgrammar/matcher.h:48-61]()`. The matcher terminates after accepting a stop token (or after matching the full grammar if `terminate_without_stop_token=True`) `[include/xgrammar/matcher.h:75-97]()`.

Sources: `[include/xgrammar/matcher.h:75-97]()`

## Constructor

### `GrammarMatcher.__init__()`

```python
def __init__(
    self,
    compiled_grammar: CompiledGrammar,
    *,
    override_stop_tokens: Optional[Union[int, List[int]]] = None,
    terminate_without_stop_token: bool = False,
    max_rollback_tokens: int = -1,
    default_temperature: Optional[float] = None,
) -> None
```

Creates a new matcher instance from a compiled grammar `[include/xgrammar/matcher.h:79-85]()`.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `compiled_grammar` | `CompiledGrammar` | The compiled grammar obtained from `GrammarCompiler.compile_grammar()` `[include/xgrammar/matcher.h:70-74]()`. |
| `override_stop_tokens` | `Optional[Union[int, List[int]]]` | Custom stop token IDs to replace those detected from the tokenizer `[include/xgrammar/matcher.h:81-81]()`. |
| `terminate_without_stop_token` | `bool` | If `True`, matcher terminates after matching the grammar without requiring a stop token `[include/xgrammar/matcher.h:82-82]()`. |
| `max_rollback_tokens` | `int` | Maximum number of tokens that can be rolled back (deprecated/unused) `[include/xgrammar/matcher.h:83-83]()`. |
| `default_temperature` | `Optional[float]` | Temperature used when no active rule specifies one `[include/xgrammar/matcher.h:84-84]()`. |

Sources: `[include/xgrammar/matcher.h:79-85]()`

## Core Validation Methods

### `accept_token()`

```python
def accept_token(self, token_id: int, *, debug_print: bool = False) -> bool
```

Accepts a single token and advances the matcher state `[include/xgrammar/matcher.h:88-97]()`. This is the primary method for feeding LLM-generated tokens to the matcher `[include/xgrammar/matcher.h:40-46]()`.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `token_id` | `int32_t` | The token ID to accept `[include/xgrammar/matcher.h:89-89]()`. |
| `debug_print` | `bool` | If `True`, prints internal parser state information for debugging `[include/xgrammar/matcher.h:97-97]()`. |

**Returns:**

`bool` - `True` if the token was accepted, `False` otherwise `[include/xgrammar/matcher.h:90-90]()`.

**Termination State:**
When the end of the root rule is reached, the matcher can only accept the stop token `[include/xgrammar/matcher.h:91-95]`. The matcher is terminated after accepting the stop token, and no further `AcceptToken` or `FindNextTokenMask` operations can be performed until `Rollback()` is called `[include/xgrammar/matcher.h:91-96]()`.

Sources: `[include/xgrammar/matcher.h:88-97]()`

### `accept_string()`

```python
def accept_string(self, input_str: Union[str, bytes], *, debug_print: bool = False) -> bool
```

Accepts a string or byte sequence and advances the matcher state `[include/xgrammar/matcher.h:99-107]()`. The entire string is considered as one step in rollback `[include/xgrammar/matcher.h:101-103]()`. It supports both UTF-8 strings and raw bytes, correctly handling multi-byte codepoints `[tests/python/test_grammar_matcher_basic.py:25-32]()`.

**Returns:**

`bool` - `True` if the string was accepted, `False` otherwise `[include/xgrammar/matcher.h:105-105]()`.

Sources: `[include/xgrammar/matcher.h:99-107]()`, `[tests/python/test_grammar_matcher_basic.py:35-38]()`

## Token Bitmask Generation

### `fill_next_token_bitmask()`

```python
def fill_next_token_bitmask(
    self, bitmask: ArrayLike, index: int = 0, *, debug_print: bool = False
) -> bool
```

Generates a token bitmask indicating which tokens are valid at the current matcher state `[include/xgrammar/matcher.h:109-116]()`. This bitmask is used to constrain LLM logits during sampling via `apply_token_bitmask_inplace()` `[python/xgrammar/matcher.py:58-69]()`.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `next_token_bitmask` | `DLTensor*` | Pre-allocated bitmask tensor (CPU, int32) with shape `(GetBitmaskSize(),)` `[include/xgrammar/matcher.h:110-114]()`. |
| `index` | `int` | Batch index where the bitmask should be written `[include/xgrammar/matcher.h:116-116]()`. |

**Returns:**

`bool` - `True` if the bitmask needs to be applied (not all-true) `[include/xgrammar/matcher.h:115-115]()`.

Title: Token Masking Pipeline from GrammarMatcher to Logits Application
```mermaid
flowchart LR
    GM["GrammarMatcher"] -->|"fill_next_token_bitmask()"| BM["TokenBitmask Tensor"]
    BM -->|"apply_token_bitmask_inplace()"| LG["Logits Tensor"]
    LG -->|"Sampling"| TK["Accepted Token"]
    TK -->|"accept_token()"| GM
    
    style GM fill:none
    style BM fill:none
    style LG fill:none
```
Sources: `[python/xgrammar/matcher.py:58-80]()`, `[include/xgrammar/matcher.h:109-116]()`

## State Management Methods

### `rollback()`

```python
def rollback(self, num_tokens: int = 1) -> None
```

Rolls back the matcher state by a specified number of tokens `[include/xgrammar/matcher.h:155-159]()`. This is essential for speculative decoding where draft tokens may be rejected `[include/xgrammar/matcher.h:138-145]()`. It cannot exceed the current number of steps nor the maximum rollback limit `[include/xgrammar/matcher.h:156-158]()`.

Sources: `[include/xgrammar/matcher.h:155-159]`, `[tests/python/test_grammar_matcher_basic.py:179-200]()`

### `reset()`

```python
def reset(self) -> None
```

Resets the matcher to its initial state, clearing all accepted tokens and parser history `[include/xgrammar/matcher.h:176-176]()`.

Sources: `[include/xgrammar/matcher.h:176-176]()`

### `is_terminated()`

```python
def is_terminated(self) -> bool
```

Checks whether the matcher has accepted a stop token and reached a terminal state `[include/xgrammar/matcher.h:166-166]()`. In this state, no further tokens can be accepted `[include/xgrammar/matcher.h:88-90]()`.

Sources: `[include/xgrammar/matcher.h:166-166]()`

### `is_completed()`

```python
def is_completed(self) -> bool
```

Checks if the grammar's root rule has been fully matched by the input accepted so far `[include/xgrammar/matcher.h:169-171]()`. Unlike `is_terminated()`, this does not require the stop token to have been accepted `[include/xgrammar/matcher.h:169-171]()`.

Sources: `[include/xgrammar/matcher.h:169-171]()`

## Advanced Features

### `find_jump_forward_string()`

```python
def find_jump_forward_string(self) -> str
```

Identifies the longest string that is valid according to the current syntax for jump-forward decoding `[include/xgrammar/matcher.h:150-153]()`. This method does not change the internal grammar state `[include/xgrammar/matcher.h:150-150]()`.

Sources: `[include/xgrammar/matcher.h:150-153]()`

### `traverse_draft_tree()`

```python
def traverse_draft_tree(
    self,
    retrieve_next_token: ArrayLike,
    retrieve_next_sibling: ArrayLike,
    draft_tokens: ArrayLike,
    token_bitmask: ArrayLike,
    time_threshold: float = -1.0,
    temperatures: Optional[ArrayLike] = None
) -> bool
```

Performs a DFS traversal of a speculative decoding tree and fills token bitmasks for each node based on grammar constraints `[include/xgrammar/matcher.h:138-145]()`.

Sources: `[include/xgrammar/matcher.h:138-145]()`

### `get_captures()`

```python
def get_captures(self, *, deduplicate: bool = True) -> List[Tuple[str, str]]
```

Retrieves capture groups recorded during matching, ordered by completion position `[include/xgrammar/matcher.h:163-164]()`.

Sources: `[include/xgrammar/matcher.h:163-164]()`

### `fork()`

```python
def fork(self) -> "GrammarMatcher"
```

Creates a copy of the current `GrammarMatcher` with the same internal parser state `[include/xgrammar/matcher.h:182-182]()`.

Sources: `[include/xgrammar/matcher.h:182-182]()`

## Implementation Details

### Internal Architecture

Title: Code Entity Architecture for GrammarMatcher and Parsing Engine
```mermaid
graph TB
    subgraph "Python Entity Space"
        PyMatcher["xgrammar.GrammarMatcher"]
        PyCompiler["xgrammar.CompiledGrammar"]
    end
    
    subgraph "C++ Entity Space"
        CppMatcher["xgrammar::GrammarMatcher"]
        EarleyParser["xgrammar::EarleyParser"]
        ParserState["xgrammar::ParserState"]
        CompiledGrammarImpl["xgrammar::CompiledGrammar"]
        CompactFSM["xgrammar::CompactFSM"]
    end
    
    PyMatcher --> CppMatcher
    PyCompiler --> CompiledGrammarImpl
    CppMatcher --> EarleyParser
    EarleyParser --> ParserState
    CppMatcher --> CompiledGrammarImpl
    CompiledGrammarImpl --> CompactFSM
    
    style PyMatcher fill:none
    style CppMatcher fill:none
    style EarleyParser fill:none
    style CompactFSM fill:none
```
Sources: `[include/xgrammar/matcher.h:40-66]()`, `[include/xgrammar/compiler.h:1-50]()`

The matcher uses an Earley parsing algorithm (`EarleyParser`) to match tokens against BNF grammars, maintaining stacks of possible hypotheses in an NPDA `[include/xgrammar/matcher.h:43-46]()`. It relies on precompiled FSM structures (`CompiledGrammar`, `CompactFSM`) and fast bitset representations (`DynamicBitset`) to compute token acceptance and bitmasks with minimal overhead `[include/xgrammar/matcher.h:47-50]()`.

Sources: `[include/xgrammar/matcher.h:40-66]()`, `[include/xgrammar/compiler.h:1-50]()`

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/support/thread_pool.h](cpp/support/thread_pool.h)
- [include/xgrammar/matcher.h](include/xgrammar/matcher.h)
- [python/xgrammar/matcher.py](python/xgrammar/matcher.py)
- [tests/python/test_grammar_matcher_basic.py](tests/python/test_grammar_matcher_basic.py)

</details>



This page documents the batch processing capabilities in XGrammar, specifically the `BatchGrammarMatcher` class and its methods for parallel processing of multiple grammar matchers. Batch processing enables efficient handling of multiple concurrent grammar-constrained generation requests by utilizing multi-threading.

For information about individual matcher operations, see [Grammar Matching and Validation](3.3).

## Overview

XGrammar provides batch processing capabilities to improve throughput when handling multiple grammar matchers simultaneously. This is particularly useful in scenarios where:

- Multiple LLM requests with structured output constraints are processed in parallel.
- A server handles concurrent requests requiring grammar-guided generation.
- Different requests use different grammars or are at different stages of generation.

The `BatchGrammarMatcher` class coordinates parallel execution of matcher operations across multiple `GrammarMatcher` instances using a configurable thread pool.

Sources: [include/xgrammar/matcher.h:188-190]()

## Architecture

```mermaid
graph TB
    subgraph "Natural Language Space (User Concepts)"
        USER["UserCode"]
        MATCHERS["ListOfMatchers"]
    end
    
    subgraph "Code Entity Space (Python API)"
        BATCH_API["BatchGrammarMatcher"]
        BATCH_FILL["batch_fill_next_token_bitmask"]
        BATCH_ACCEPT_TOKEN["batch_accept_token"]
        BATCH_ACCEPT_STRING["batch_accept_string"]
    end
    
    subgraph "Code Entity Space (C++ Core)"
        BATCH_IMPL["BatchGrammarMatcher"]
        THREAD_POOL["ThreadPool"]
        MATCHER_IMPLS["GrammarMatcher"]
    end
    
    USER --> MATCHERS
    MATCHERS --> BATCH_API
    BATCH_API --> BATCH_FILL
    BATCH_API --> BATCH_ACCEPT_TOKEN
    BATCH_API --> BATCH_ACCEPT_STRING
    
    BATCH_FILL --> BATCH_IMPL
    BATCH_ACCEPT_TOKEN --> BATCH_IMPL
    BATCH_ACCEPT_STRING --> BATCH_IMPL
    
    BATCH_IMPL --> THREAD_POOL
    BATCH_IMPL --> MATCHER_IMPLS
```

**BatchGrammarMatcher Architecture**: The batch matcher wraps multiple `GrammarMatcher` instances and coordinates their parallel execution using an optional thread pool based on the `max_threads` configuration.

Sources: [include/xgrammar/matcher.h:188-213]()

## BatchGrammarMatcher Class

### Initialization

The `BatchGrammarMatcher` class is instantiated with a threading configuration:

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_threads` | `Union[int, Literal["auto"]]` | Maximum threads for parallel processing. Default: `"auto"` |

When `max_threads` is set to:
- **Integer (≥ 1)**: Uses exactly that many threads.
- **"auto"**: Uses `std::thread::hardware_concurrency()` in the underlying C++ implementation [cpp/support/thread_pool.h:36-37]().
- **1**: Effectively disables multi-threading for certain operations.

```python
# Example initialization
batch_matcher = xgr.BatchGrammarMatcher(max_threads=4)
```

Sources: [include/xgrammar/matcher.h:191-198](), [cpp/support/thread_pool.h:36-37]()

### Thread Pool Management

The `BatchGrammarMatcher` utilizes a `ThreadPool` for parallel execution of bitmask generation. The `ThreadPool` manages a set of worker threads and a task queue [cpp/support/thread_pool.h:30-37]().

```mermaid
graph LR
    subgraph "Natural Language Space (User Requests)"
        REQ["ParallelRequests"]
    end

    subgraph "Code Entity Space (C++)"
        INIT["BatchGrammarMatcher"]
        POOL["ThreadPool"]
        WORKERS["workers"]
        QUEUE["task_queue"]
    end

    REQ --> INIT
    INIT --> POOL
    POOL --> WORKERS
    POOL --> QUEUE
```

**Thread Pool Lifecycle**: The `ThreadPool` is initialized during the construction of the `BatchGrammarMatcher` in its C++ implementation [include/xgrammar/matcher.h:191-198](). Worker threads wait on tasks to be submitted to the `task_queue_` using a condition variable [cpp/support/thread_pool.h:39-47]().

Sources: [include/xgrammar/matcher.h:191-198](), [cpp/support/thread_pool.h:30-47]()

## Batch Token Mask Generation

### batch_fill_next_token_bitmask Method

The primary use case for batch processing is generating token bitmasks for multiple matchers in parallel:

| Parameter | Type | Description |
|-----------|------|-------------|
| `matchers` | `List[GrammarMatcher]` | List of matcher instances to process |
| `bitmask` | `torch.Tensor` | 2D `int32` tensor with shape `(batch_size, bitmask_size)` |
| `indices` | `Optional[List[int]]` | Optional mapping of matchers to bitmask rows |
| `debug_print` | `bool` | Whether to print debug information |

**Bitmask Shape**: The bitmask must be 2-dimensional with shape `(batch_size, ceil(vocab_size / 32))` [python/xgrammar/matcher.py:19-21]().

**Index Mapping**: When `indices` is provided, `matchers[i]` writes to `bitmask[indices[i]]`. When `indices` is `None`, `matchers[i]` writes to `bitmask[i]`.

Sources: [python/xgrammar/matcher.py:19-21](), [include/xgrammar/matcher.h:200-205]()

### Parallel Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant BatchMatcher as BatchGrammarMatcher
    participant ThreadPool as ThreadPool
    participant Matchers as GrammarMatcher[]
    participant Bitmask as DLTensor
    
    User->>BatchMatcher: batch_fill_next_token_bitmask(matchers, bitmask, indices)
    
    loop For each matcher
        BatchMatcher->>ThreadPool: Submit task via Execute()
        ThreadPool->>Matchers: GrammarMatcher::FillNextTokenBitmask()
        Matchers->>Bitmask: Write to bitmask[index]
    end
    
    BatchMatcher->>ThreadPool: Wait() for completion
    BatchMatcher->>User: Return
```

**Parallel Token Mask Generation**: The batch matcher submits `FillNextTokenBitmask` operations to the internal `ThreadPool` via `Execute` [cpp/support/thread_pool.h:102-120](). Each worker thread calls the C++ `FillNextTokenBitmask` method for its assigned matcher, writing directly to the pre-allocated `DLTensor` at the specified index [include/xgrammar/matcher.h:116](), [include/xgrammar/matcher.h:200-205](). The batch matcher calls `Wait()` to ensure all tasks are finished before returning control [cpp/support/thread_pool.h:127-133]().

Sources: [include/xgrammar/matcher.h:116](), [include/xgrammar/matcher.h:200-205](), [cpp/support/thread_pool.h:102-133]()

## Batch Token and String Acceptance

### batch_accept_token Method

Static method for accepting tokens across multiple matchers:

| Parameter | Type | Description |
|-----------|------|-------------|
| `matchers` | `List[GrammarMatcher]` | List of matcher instances |
| `tokens` | `List[int]` | List of token IDs (must match matchers length) |
| `debug_print` | `bool` | Whether to print debug information |

**Returns**: `List[bool]` indicating whether each token was accepted by its corresponding matcher.

Sources: [include/xgrammar/matcher.h:207-209]()

### batch_accept_string Method

Static method for accepting strings across multiple matchers:

| Parameter | Type | Description |
|-----------|------|-------------|
| `matchers` | `List[GrammarMatcher]` | List of matcher instances |
| `strings` | `List[Union[str, bytes]]` | List of strings to accept |
| `debug_print` | `bool` | Whether to print debug information |

**Returns**: `List[bool]` indicating whether each string was accepted by its corresponding matcher.

Sources: [include/xgrammar/matcher.h:211-213]()

## Speculative Decoding Support

The `GrammarMatcher` provides specialized support for speculative decoding via `TraverseDraftTree`. This function performs a depth-first search (DFS) over a tree of draft tokens, validating each node against the grammar and filling bitmasks.

| Component | Description |
|-----------|-------------|
| `TraverseDraftTree` | Entry point for tree-based validation in `GrammarMatcher` [include/xgrammar/matcher.h:138-145]() |
| `time_threshold` | Optional timeout parameter to prevent excessive compute during tree traversal [include/xgrammar/matcher.h:143-143]() |

Sources: [include/xgrammar/matcher.h:138-145]()

## Usage Examples

### Basic Batch Token Mask Generation

```python
import xgrammar as xgr
import torch

# ... setup matchers and tokenizer_info ...

# Allocate bitmask for batch
batch_size = len(matchers)
bitmask = xgr.allocate_token_bitmask(batch_size, tokenizer_info.vocab_size)

# Batch process with "auto" threads
batch_matcher = xgr.BatchGrammarMatcher(max_threads="auto")
batch_matcher.batch_fill_next_token_bitmask(matchers, bitmask)
```

Sources: [python/xgrammar/matcher.py:27-50]()

### Batch Acceptance

```python
# Accept tokens for a batch of matchers
tokens = [67, 42, 101]
accepted_results = xgr.BatchGrammarMatcher.batch_accept_token(matchers, tokens)

# Check results
for i, accepted in enumerate(accepted_results):
    if not accepted:
        print(f"Matcher {i} rejected token {tokens[i]}")
```

Sources: [python/xgrammar/matcher.py:477-505]() (implied)

## Implementation Details

### Bitmask Management

Bitmasks are managed as `int32` tensors. XGrammar provides utilities to allocate and reset these masks efficiently.

| Function | Purpose |
|----------|---------|
| `allocate_token_bitmask` | Allocates a tensor of shape `(batch_size, ceil(vocab_size / 32))` [python/xgrammar/matcher.py:27-50](). |
| `reset_token_bitmask` | Fills the bitmask with `-1` (all bits set to 1) [python/xgrammar/matcher.py:53-55](). |
| `get_bitmask_shape` | Calculates the required tensor dimensions [python/xgrammar/matcher.py:19-21](). |

Sources: [python/xgrammar/matcher.py:19-55]()

### Hardware Acceleration

While `BatchGrammarMatcher` handles the identification of valid tokens, the application of these masks to LLM logits can be accelerated via various backends (Triton, CUDA, etc.) using `apply_token_bitmask_inplace` [python/xgrammar/matcher.py:58-146](). The operation involves setting masked logits (where bitmask bit is 0) to `-inf` [python/xgrammar/matcher.py:66-69]().

Sources: [python/xgrammar/matcher.py:58-146]()

---

# Page: Token Bitmask Operations

# Token Bitmask Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/python/bitmask_ops.rst](docs/api/python/bitmask_ops.rst)
- [python/xgrammar/kernels/__init__.py](python/xgrammar/kernels/__init__.py)
- [python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py](python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py)
- [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py](python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py)
- [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py](python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py)
- [tests/python/test_token_bitmask_operations.py](tests/python/test_token_bitmask_operations.py)

</details>



This document covers the utility functions for creating, managing, and applying token bitmasks in XGrammar. Token bitmasks are compact binary data structures that encode which tokens are valid at each step of grammar-guided generation. These utilities are used in conjunction with matchers to mask invalid tokens during LLM inference [tests/python/test_token_bitmask_operations.py:1-40]().

Sources: [tests/python/test_token_bitmask_operations.py:1-40](), [python/xgrammar/kernels/__init__.py:1-8]()

## Overview

Token bitmasks are bitwise-compressed tensors where each bit represents whether a token in the vocabulary is valid (1) or masked (0). This compression reduces memory usage by a factor of 32 compared to boolean arrays, making it efficient to transfer bitmasks from CPU to GPU and apply them to logits during inference [tests/python/test_token_bitmask_operations.py:30-39]().

The bitmask system consists of core operations exposed in Python and implemented via optimized backend kernels [docs/api/python/bitmask_ops.rst:6-12](), [python/xgrammar/kernels/__init__.py:1-8]().

Sources: [docs/api/python/bitmask_ops.rst:6-12](), [python/xgrammar/kernels/__init__.py:1-8]()

### Bitmask Tensor Format

XGrammar uses `int32` tensors where each element holds 32 bits, determining whether tokens are valid [tests/python/test_token_bitmask_operations.py:78-78](). The shape of the bitmask tensor is `(batch_size, (vocab_size + 31) // 32)` [tests/python/test_token_bitmask_operations.py:34-34]().

Title: "Bitmask Tensor Structure Mapping Code Entities"
```mermaid
graph LR
    subgraph "TensorSpace[allocate_token_bitmask]"
        BitmaskTensor["BitmaskTensor<br/>torch.Tensor(batch_size, (vocab_size+31)//32, dtype=torch.int32)<br/>tests/python/test_token_bitmask_operations.py:33"]
    end
    
    subgraph "MemorySpace[Int32Array]"
        Row0["Row_0<br/>int32[ceil(V/32)]<br/>tests/python/test_token_bitmask_operations.py:34"]
        Int32Val["int32_value<br/>0xFFFFFFFF = all valid<br/>tests/python/test_token_bitmask_operations.py:36"]
    end

    subgraph "BitwiseSpace[TokenBits]"
        Bit0["Bit_0: Token i*32+0"]
        Bit1["Bit_1: Token i*32+1"]
        Bit31["Bit_31: Token i*32+31"]
    end
    
    BitmaskTensor -->|"contains"| Row0
    Row0 -->|"contains"| Int32Val
    Int32Val --> Bit0
    Int32Val --> Bit1
    Int32Val --> Bit31
```

Sources: [tests/python/test_token_bitmask_operations.py:32-39](), [docs/api/python/bitmask_ops.rst:6-14]()

## Core Functions and API Reference

### allocate_token_bitmask and reset_token_bitmask

`allocate_token_bitmask` allocates a bitmask tensor initialized to the full mask (all tokens valid, i.e., `0xFFFFFFFF`) [tests/python/test_token_bitmask_operations.py:33-36](). `reset_token_bitmask` resets an existing bitmask tensor back to all valid tokens [tests/python/test_token_bitmask_operations.py:37-39](). `get_bitmask_shape` computes the required shape for a given batch and vocabulary size [docs/api/python/bitmask_ops.rst:12-12]().

Sources: [tests/python/test_token_bitmask_operations.py:30-40](), [docs/api/python/bitmask_ops.rst:6-12]()

### apply_token_bitmask_inplace

`apply_token_bitmask_inplace` applies the bitmask to a logits tensor in-place, setting masked token positions to `-inf` [tests/python/test_token_bitmask_operations.py:72-85](). It dispatches to specific backend implementations based on the tensor device and configuration [tests/python/test_token_bitmask_operations.py:128-156]().

Sources: [tests/python/test_token_bitmask_operations.py:72-85](), [tests/python/test_token_bitmask_operations.py:128-156]()

## Backend Implementations

XGrammar dispatches to specialized kernels depending on the hardware and tensor backend [tests/python/test_token_bitmask_operations.py:128-156](), [python/xgrammar/kernels/__init__.py:1-8]().

Title: "Backend Dispatch Logic Code Mapping"
```mermaid
graph TD
    Input["apply_token_bitmask_inplace<br/>tests/python/test_token_bitmask_operations.py:84"] --> DeviceCheck{"Device Type"}
    
    DeviceCheck -->|"cpu"| CPUKernel["apply_token_bitmask_inplace_cpu<br/>python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py:10"]
    DeviceCheck -->|"cuda"| CUDAKernel["apply_token_bitmask_inplace_cuda<br/>python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py:110"]
    DeviceCheck -->|"cuda (triton)"| TritonKernel["apply_token_bitmask_inplace_triton<br/>python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:80"]
    DeviceCheck -->|"mps / metal"| MetalKernel["apply_token_bitmask_mlx<br/>tests/python/test_token_bitmask_operations.py:146"]
    DeviceCheck -->|"torch compile"| CompileKernel["apply_token_bitmask_inplace_torch_compile<br/>tests/python/test_token_bitmask_operations.py:150"]
```

Sources: [tests/python/test_token_bitmask_operations.py:128-156](), [python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py:10-87](), [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py:110-119](), [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:80-129](), [python/xgrammar/kernels/__init__.py:1-8]()

### CPU Backend

The CPU implementation validates tensor devices (`cpu`), data types (`int32` for bitmask, `float32`/`bfloat16`/`float16` for logits), and invokes the underlying C++ kernel via FFI [python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py:10-87]().

Sources: [python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py:10-87]()

### Triton Backend

The Triton backend uses `@triton.jit` compiled kernels (`apply_token_bitmask_inplace_kernel`) with block-based parallelization to unpack bitmasks and apply `-inf` masks to logits efficiently on CUDA/HIP devices [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:12-129]().

Sources: [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:12-129]()

### CUDA Native Backend

The CUDA native backend uses inline CUDA sources loaded via `torch.utils.cpp_extension.load_inline` and supports `torch.compile` via registered fake kernels [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py:83-119]().

Sources: [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py:83-119]()

## Conversion Utilities

Conversion functions are provided in `xgrammar.testing` to translate between boolean tensors and compressed bitmasks [tests/python/test_token_bitmask_operations.py:19-24]():
- `bool_mask_to_bitmask`: Converts boolean tensors to `int32` bitmasks [tests/python/test_token_bitmask_operations.py:49-49]().
- `bitmask_to_bool_mask`: Converts `int32` bitmasks back to boolean tensors [tests/python/test_token_bitmask_operations.py:22-22]().
- Helper validation utilities such as `_get_masked_tokens_from_bitmask` and `_is_single_token_bitmask` [tests/python/test_token_bitmask_operations.py:20-21]().

Sources: [tests/python/test_token_bitmask_operations.py:19-68]()

---

# Page: Tokenizer Integration

# Tokenizer Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/picojson/picojson.h](3rdparty/picojson/picojson.h)
- [cpp/support/compact_2d_array.h](cpp/support/compact_2d_array.h)
- [cpp/support/encoding.h](cpp/support/encoding.h)
- [cpp/tokenizer_info.cc](cpp/tokenizer_info.cc)
- [cpp/tokenizer_info_impl.h](cpp/tokenizer_info_impl.h)
- [include/xgrammar/tokenizer_info.h](include/xgrammar/tokenizer_info.h)
- [python/xgrammar/tokenizer_info.py](python/xgrammar/tokenizer_info.py)
- [tests/cpp/test_serialization.cc](tests/cpp/test_serialization.cc)
- [tests/python/test_tokenizer_info.py](tests/python/test_tokenizer_info.py)

</details>



This page documents the `TokenizerInfo` class and its role in integrating tokenizers with XGrammar's grammar-guided generation system. For information about compiling grammars with tokenizer information, see [Grammar Compilation](3.2) []. For information about using compiled grammars in matching, see [Grammar Matching and Validation](3.3) [].

## Purpose and Scope

The `TokenizerInfo` class provides a unified representation of tokenizer vocabularies and metadata that XGrammar uses to perform grammar-guided generation. It handles:

1. **Vocabulary Decoding**: Converting tokenizer-specific encoded tokens (like byte-fallback strings or byte-level BPE characters) to their raw byte representations [python/xgrammar/tokenizer_info.py:75-88]().
2. **Metadata Detection**: Automatically detecting tokenizer properties (vocab type, prefix space rules) from HuggingFace tokenizers [cpp/tokenizer_info.cc:128-244]().
3. **Stop Token Management**: Identifying and managing stop tokens for generation termination [include/xgrammar/tokenizer_info.h:42]().
4. **Vocabulary Organization**: Structuring the vocabulary into a lexicographically sorted trie-like structure for efficient token matching [include/xgrammar/tokenizer_info.h:44-45]().

The `TokenizerInfo` object is required when constructing a `GrammarCompiler` [python/xgrammar/tokenizer_info.py:75-88](), and its metadata is validated during the processing of a `CompiledGrammar`.

Sources: [python/xgrammar/tokenizer_info.py:75-88](), [include/xgrammar/tokenizer_info.h:28-82](), [python/xgrammar/tokenizer_info.py:172-192]()

## VocabType Enumeration

XGrammar supports three types of tokenizer vocabularies, represented by the `VocabType` enum [python/xgrammar/tokenizer_info.py:22-51]() and [include/xgrammar/tokenizer_info.h:22-26]():

| VocabType | Value | Description | Example Models |
| :--- | :--- | :--- | :--- |
| `RAW` | 0 | Tokens in original form without post-processing [python/xgrammar/tokenizer_info.py:27-33](). | Phi-3-small, Qwen-7B-Chat, GLM-4 [tests/python/test_tokenizer_info.py:36-44]() |
| `BYTE_FALLBACK` | 1 | Tokens use byte-fallback conversion (e.g., `"\u001b"` → `"<0x1B>"`) [python/xgrammar/tokenizer_info.py:35-41](). | Llama-2, Phi-3.5-mini, Gemma-2 [tests/python/test_tokenizer_info.py:19-33]() |
| `BYTE_LEVEL` | 2 | Tokens use byte-level BPE encoding with bytes-to-unicode mapping [python/xgrammar/tokenizer_info.py:43-51](). | Llama-3, Qwen2, DeepSeek-V2, Kimi-K2 [tests/python/test_tokenizer_info.py:21-50]() |

Sources: [python/xgrammar/tokenizer_info.py:22-51](), [include/xgrammar/tokenizer_info.h:22-26]()

## Vocabulary Type Detection and Decoding

XGrammar bridges the "Natural Language Space" (where tokens appear as strings like `Ġapple` or `<0x1B>`) to the "Code Entity Space" (where tokens are raw bytes processed by the `GrammarMatcher`).

### Title: Natural Language to Code Entity Space Decoding Pipeline
```mermaid
graph TB
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        EncodedVocab["EncodedVocab"]
        VocabTypeParam["VocabType"]
    end
    
    subgraph CodeEntitySpace["CodeEntitySpace"]
        Dispatcher["TokenDecoder::DecodeToken"]
        RawDecoder["RawDecoder"]
        ByteFallbackDecoder["ByteFallbackDecoder"]
        ByteLevelDecoder["ByteLevelDecoder"]
        DecodedVocab["decoded_vocab_"]
    end
    
    EncodedVocab --> Dispatcher
    VocabTypeParam --> Dispatcher
    
    Dispatcher --> RawDecoder
    Dispatcher --> ByteFallbackDecoder
    Dispatcher --> ByteLevelDecoder
    
    RawDecoder --> DecodedVocab
    ByteFallbackDecoder --> DecodedVocab
    ByteLevelDecoder --> DecodedVocab
```
Sources: [python/xgrammar/tokenizer_info.py:22-51](), [cpp/tokenizer_info.cc:29-125](), [tests/python/test_tokenizer_info.py:18-51]()

**Decoding Logic Details**:
* **BYTE_FALLBACK**: `ByteFallbackDecoder` transforms tokens like `<0x1B>` to the hex char byte `0x1B` [cpp/tokenizer_info.cc:47-59](). `SpaceReplacerDecoder` transforms the unicode "lower one eighth block" (`\u2581`, UTF8 `0xE2 0x96 0x81`) back to a standard space [cpp/tokenizer_info.cc:62-76]().
* **BYTE_LEVEL**: `ByteLevelDecoder` inverses the bytes-to-unicode transformation used in GPT-2/Llama-3 tokenizers by using a static `char_to_byte_map` [cpp/tokenizer_info.cc:83-124]().

Sources: [cpp/tokenizer_info.cc:29-126]()

## TokenizerInfo Class and Constructor

The `TokenizerInfo` class is instantiated via Python or C++ constructors [python/xgrammar/tokenizer_info.py:90-125](), [include/xgrammar/tokenizer_info.h:30-36]().

```python
# python/xgrammar/tokenizer_info.py:90-98
def __init__(
    self,
    encoded_vocab: Union[List[bytes], List[str]],
    vocab_type: VocabType = VocabType.RAW,
    *,
    vocab_size: Optional[int] = None,
    stop_token_ids: Optional[Union[List[int], int]] = None,
    add_prefix_space: bool = False,
) -> None
```

**Parameters**:
* `encoded_vocab`: The encoded vocabulary of the tokenizer [python/xgrammar/tokenizer_info.py:103-104]().
* `vocab_type`: The type of the vocabulary (`VocabType`) [python/xgrammar/tokenizer_info.py:106-107]().
* `vocab_size`: The size of the vocabulary [python/xgrammar/tokenizer_info.py:109-110]().
* `stop_token_ids`: Stop token IDs [python/xgrammar/tokenizer_info.py:112-114]().
* `add_prefix_space`: Whether the tokenizer prepends a space during tokenization [python/xgrammar/tokenizer_info.py:116-117]().

Sources: [python/xgrammar/tokenizer_info.py:90-125](), [include/xgrammar/tokenizer_info.h:30-36]()

## Factory Method: from_huggingface

The `from_huggingface` method initializes `TokenizerInfo` by inspecting a HuggingFace `PreTrainedTokenizerBase`.

### Title: Metadata Detection Architecture bridging Natural Language Space to Code Entity Space
```mermaid
graph TB
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        HFTokenizer["PreTrainedTokenizerBase"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        FromHF["TokenizerInfo::from_huggingface"]
        DetectType["_is_byte_level_tokenizer"]
        HFAnalyzer["HFTokenizerAnalyzer::DetectVocabType"]
        DetectPrefix["DetectAddPrefixSpace"]
    end

    HFTokenizer --> FromHF
    FromHF --> DetectType
    FromHF --> HFAnalyzer
    HFAnalyzer --> DetectVocab
    HFAnalyzer --> DetectPrefix
```
Sources: [python/xgrammar/tokenizer_info.py:172-255](), [cpp/tokenizer_info.cc:129-261]()

**Detection Logic**:
1. **VocabType**: `HFTokenizerAnalyzer::DetectVocabType` inspects the `decoder` field in `tokenizer.json` [cpp/tokenizer_info.cc:136-165](). Python-side helpers like `_is_byte_level_tokenizer` perform checks by encoding a space [python/xgrammar/tokenizer_info.py:146-170]().
2. **Prefix Space**: `HFTokenizerAnalyzer::DetectAddPrefixSpace` inspects pre-tokenizers or normalizers [cpp/tokenizer_info.cc:200-244]().
3. **Stop Tokens**: Defaults to `tokenizer.eos_token_id` [python/xgrammar/tokenizer_info.py:231-255]().

Sources: [python/xgrammar/tokenizer_info.py:172-255](), [cpp/tokenizer_info.cc:129-261]()

## Internal Vocabulary Organization

To achieve low overhead during matching, `TokenizerInfo::Impl` organizes the decoded vocabulary [cpp/tokenizer_info_impl.h:17-110]():
* `sorted_decoded_vocab_`: Contains all non-special, non-stop tokens sorted lexicographically to maximize prefix reuse [cpp/tokenizer_info_impl.h:71-73]().
* `trie_subtree_nodes_range_`: Stores prefix subtree ranges for trie-like traversal [cpp/tokenizer_info_impl.h:74-76]().
* `stop_token_ids_` and `special_token_ids_`: Managed for generation control and masking [cpp/tokenizer_info_impl.h:78-82]().

Sources: [cpp/tokenizer_info_impl.h:17-110]()

## Metadata Management and Serialization

`TokenizerInfo` supports JSON serialization for caching and persistence [include/xgrammar/tokenizer_info.h:46-79]():
* `SerializeJSON()`: Serializes metadata and vocabulary to JSON [include/xgrammar/tokenizer_info.h:69]().
* `DeserializeJSON()`: Reconstructs `TokenizerInfo` from a JSON string [include/xgrammar/tokenizer_info.h:77-79]().
* `DumpMetadata()`: Dumps metadata as a JSON string [include/xgrammar/tokenizer_info.h:46]().

**Vocabulary Size Misalignment**: Models that pad their `lm_head` to a multiple of 32 require explicit `vocab_size` configuration in `TokenizerInfo` so token masks align with expected logit shapes [python/xgrammar/tokenizer_info.py:84-88]().

Sources: [python/xgrammar/tokenizer_info.py:75-88](), [include/xgrammar/tokenizer_info.h:46-79]()

---

# Page: Runtime Configuration and Safeguards

# Runtime Configuration and Safeguards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/python/config.rst](docs/api/python/config.rst)
- [docs/api/python/exception.rst](docs/api/python/exception.rst)
- [docs/using_xgrammar/runtime_safeguards.md](docs/using_xgrammar/runtime_safeguards.md)
- [include/xgrammar/exception.h](include/xgrammar/exception.h)
- [python/xgrammar/config.py](python/xgrammar/config.py)
- [python/xgrammar/exception.py](python/xgrammar/exception.py)

</details>



## Purpose and Scope
This page documents the `xgrammar.config` module, runtime safeguards such as recursion depth limits and cache size limits, serialization versioning, and the error types and exception hierarchies used across XGrammar to maintain stability and robust error reporting in LLM inference engines.

---

## Configuration Module (`xgrammar.config`)

The `xgrammar.config` module provides functions to manage global settings that affect the behavior of the grammar matching engine and serialization [python/xgrammar/config.py:1-64]().

### Recursion Depth Management
The maximum allowed recursion depth can be queried and modified globally per process using functions exposed in `xgrammar.config` [python/xgrammar/config.py:8-34]().

*   **`get_max_recursion_depth()`**: Retrieves the current maximum allowed recursion depth. The value is determined by manual setting, the `XGRAMMAR_MAX_RECURSION_DEPTH` environment variable, or a default of 10,000 [python/xgrammar/config.py:8-22]().
*   **`set_max_recursion_depth(max_recursion_depth: int)`**: Sets the maximum recursion depth globally for the process in a thread-safe manner [python/xgrammar/config.py:25-34]().
*   **`max_recursion_depth(temp_depth: int)`**: A context manager for temporarily overriding the recursion depth within a specific code block, restoring the previous value upon exit [python/xgrammar/config.py:37-54]().

### Serialization Versioning
*   **`get_serialization_version()`**: Returns the serialization version string to ensure compatibility across serialized `Grammar` or `CompiledGrammar` objects [python/xgrammar/config.py:56-64]().

### Configuration Data Flow and Code Entity Mapping
The following diagram bridges the natural language concepts of configuration and recursion depth adjustment to their concrete C++ and Python code entities.

**Configuration Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Config["ProcessConfiguration"]
        NL_Temp["TemporaryDepthScope"]
    end

    subgraph "Code Entity Space"
        CE_Get["xgrammar.config::get_max_recursion_depth"]
        CE_Set["xgrammar.config::set_max_recursion_depth"]
        CE_Ctx["xgrammar.config::max_recursion_depth"]
        CE_Guard["xgrammar::RecursionGuard::SetMaxRecursionDepth"]
    end

    NL_Config --> CE_Get
    NL_Config --> CE_Set
    NL_Temp --> CE_Ctx
    CE_Ctx --> CE_Set
    CE_Set --> CE_Guard
```
Sources: [python/xgrammar/config.py:8-54]()

---

## Runtime Safeguards

### Recursion Limits and Safeguards
The C++ implementation historically tracked recursion depth using `RecursionGuard` to prevent stack overflows [docs/using_xgrammar/runtime_safeguards.md:8-12](). 

*   **Earley Parser Migration**: While pushdown automata parsers in older versions relied heavily on recursion, the migration to the Earley parser has made stack-based overflow during matching obsolete for standard parsing operations [docs/using_xgrammar/runtime_safeguards.md:30-30](). However, configuration hooks remain active for compatibility and other recursive compiler passes.

### Cache Size Limits
The `GrammarCompiler` maintains an LRU cache for compiled grammars to avoid redundant compilation overhead [docs/using_xgrammar/runtime_safeguards.md:34-37]().
*   **Cache Limit**: Configured via `cache_limit_bytes` during `GrammarCompiler` instantiation [docs/using_xgrammar/runtime_safeguards.md:40-43]().
*   **Default Value**: `-1`, indicating no memory limit [docs/using_xgrammar/runtime_safeguards.md:36-37]().

Sources: [docs/using_xgrammar/runtime_safeguards.md:1-43]()

---

## Error Types and Exceptions

XGrammar defines an exception hierarchy rooted in `XGrammarError` to handle structural, schema, and serialization failures [include/xgrammar/exception.h:17-20](). These are exposed to Python via `tvm_ffi` error registration [python/xgrammar/exception.py:3-25]().

### Exception Summary Table

| Exception Class | Description | Source |
| :--- | :--- | :--- |
| `DeserializeFormatError` | Raised when serialized data does not follow the expected format [include/xgrammar/exception.h:40-44](). | [python/xgrammar/exception.py:6-7](), [include/xgrammar/exception.h:40-44]() |
| `DeserializeVersionError` | Raised when the serialization version does not match [include/xgrammar/exception.h:22-26](). | [python/xgrammar/exception.py:10-11](), [include/xgrammar/exception.h:22-26]() |
| `InvalidJSONError` | Raised when input JSON is invalid [include/xgrammar/exception.h:31-35](). | [python/xgrammar/exception.py:18-19](), [include/xgrammar/exception.h:31-35]() |
| `InvalidStructuralTagError` | Raised when a structural tag is malformed [include/xgrammar/exception.h:58-62](). | [python/xgrammar/exception.py:14-15](), [include/xgrammar/exception.h:58-62]() |
| `InvalidJSONSchemaError` | Raised when a JSON schema is invalid or unsatisfiable [include/xgrammar/exception.h:49-53](). | [include/xgrammar/exception.h:49-53]() |

### Exception Mapping Architecture
The following diagram maps the natural language classification of errors to the corresponding C++ structs and Python bindings.

**Exception Mapping Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Ver["VersionMismatchError"]
        NL_JSON["MalformedJSONError"]
        NL_Tag["StructuralTagError"]
    end

    subgraph "Code Entity Space C++"
        CE_Base["xgrammar::XGrammarError"]
        CE_Ver["xgrammar::DeserializeVersionError"]
        CE_JSON["xgrammar::InvalidJSONError"]
        CE_Tag["xgrammar::InvalidStructuralTagError"]
    end

    subgraph "Code Entity Space Python"
        PY_Ver["xgrammar.exception.DeserializeVersionError"]
        PY_JSON["xgrammar.exception.InvalidJSONError"]
        PY_Tag["xgrammar.exception.InvalidStructuralTagError"]
        PY_Reg["tvm_ffi::register_error"]
    end

    NL_Ver --> CE_Ver
    NL_JSON --> CE_JSON
    NL_Tag --> CE_Tag

    CE_Ver -- "inherits" --> CE_Base
    CE_JSON -- "inherits" --> CE_Base
    CE_Tag -- "inherits" --> CE_Base

    CE_Ver -. "registered via" .-> PY_Reg
    CE_JSON -. "registered via" .-> PY_Reg
    CE_Tag -. "registered via" .-> PY_Reg

    PY_Reg --> PY_Ver
    PY_Reg --> PY_JSON
    PY_Reg --> PY_Tag
```
Sources: [python/xgrammar/exception.py:3-25](), [include/xgrammar/exception.h:17-62]()

---

# Page: Testing and Development Utilities

# Testing and Development Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/testing.cc](cpp/testing.cc)
- [cpp/testing.h](cpp/testing.h)
- [docs/api/python/testing.rst](docs/api/python/testing.rst)
- [python/xgrammar/testing.py](python/xgrammar/testing.py)
- [tests/python/test_speculative_decoding.py](tests/python/test_speculative_decoding.py)

</details>



This page documents the `xgrammar.testing` module, which provides utilities for testing, debugging, and developing grammar implementations [python/xgrammar/testing.py:1-4](). These APIs expose internal implementation details, parser hooks, and transformation passes that are useful when:

- Writing unit tests for grammar behavior and syntax conversion [python/xgrammar/testing.py:19-108]()
- Debugging grammar compilation issues and FSM structures [cpp/testing.cc:47-60]()
- Developing new grammar features and optimization passes [python/xgrammar/testing.py:403-451]()
- Testing individual compiler transformation passes in isolation [python/xgrammar/testing.py:403-451]()
- Profiling speculative decoding and draft tree validation performance [tests/python/test_speculative_decoding.py:1-138]()

**Target Audience**: Developers working on XGrammar core implementation or advanced users debugging complex schema-to-grammar conversions.

**Stability Warning**: All functions in this module are marked as unstable and subject to change. The module header explicitly states: "The APIs in this module are used for testing and debugging and are prone to change. Don't use them in production." [python/xgrammar/testing.py:1-4]()

## Module Organization

The `xgrammar.testing` module [python/xgrammar/testing.py:1-455]() provides Python wrappers around C++ testing utilities [cpp/testing.h:1-30](). The module is organized into functional categories:

| Category | Functions / Classes | Purpose |
|----------|-----------|---------|
| **Format Conversion** | `_json_schema_to_ebnf`, `_regex_to_ebnf` | Test schema and regex conversion logic in isolation [python/xgrammar/testing.py:19-108]() |
| **Grammar Creation** | `_ebnf_to_grammar_no_normalization`, `_get_matcher_from_grammar` | Create unnormalized test grammars and lightweight matchers [python/xgrammar/testing.py:111-149]() |
| **Validation** | `_is_grammar_accept_string`, `_is_rule_fsm_accept_string` | Test string acceptance at grammar or rule level [python/xgrammar/testing.py:151-201]() |
| **Bitmask Debug** | `_get_masked_tokens_from_bitmask`, `bool_mask_to_bitmask`, `bitmask_to_bool_mask` | Inspect and convert token bitmasks [python/xgrammar/testing.py:202-315]() |
| **Grammar Inspection** | `_print_grammar_fsms`, `PrintTokenByIds` | Examine internal FSM states and token vocabularies [cpp/testing.cc:21-60]() |
| **Optimization Passes** | `GrammarFunctor` | Apply individual graph/grammar transformation passes [python/xgrammar/testing.py:403-451]() |
| **Speculative Decoding** | `_traverse_draft_tree` | Test draft tree traversal and validation [tests/python/test_speculative_decoding.py:10-138]() |

Title: TestingModuleArchitectureAndCodeEntityMapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space: Testing Utilities"]
        API["Python Testing Module"]
        Converter["Schema and Regex Converters"]
        MatcherBuilder["Test Matcher Factory"]
    end

    subgraph CodeEntitySpace["Code Entity Space: python/xgrammar/testing.py and cpp/testing.cc"]
        TestingModule["xgrammar.testing"]
        JsonToEbnf["_json_schema_to_ebnf()<br/>python/xgrammar/testing.py:19"]
        RegexToEbnf["_regex_to_ebnf()<br/>python/xgrammar/testing.py:84"]
        EbnfToGrammar["_ebnf_to_grammar_no_normalization()<br/>python/xgrammar/testing.py:111"]
        GetMatcher["_get_matcher_from_grammar()<br/>python/xgrammar/testing.py:130"]
        AcceptString["_is_grammar_accept_string()<br/>python/xgrammar/testing.py:151"]
        PrintFsms["_print_grammar_fsms()<br/>python/xgrammar/testing.py:358"]
        CppEbnfParser["_EBNFToGrammarNoNormalization()<br/>cpp/testing.cc:41"]
        CppPrintFsm["_PrintGrammarFSMs()<br/>cpp/testing.cc:47"]
    end

    API --> TestingModule
    Converter --> JsonToEbnf
    Converter --> RegexToEbnf
    MatcherBuilder --> GetMatcher
    TestingModule --> EbnfToGrammar
    TestingModule --> AcceptString
    TestingModule --> PrintFsms
    EbnfToGrammar --> CppEbnfParser
    PrintFsms --> CppPrintFsm
```

Sources: [python/xgrammar/testing.py:1-451](), [cpp/testing.cc:1-61](), [cpp/testing.h:1-30]()

## Format Conversion Utilities

These functions convert various input formats into EBNF strings to facilitate testing of the underlying parsing pipelines.

### JSON Schema to EBNF Conversion

The `_json_schema_to_ebnf()` function converts a JSON schema (provided as a string, Pydantic model class, or dictionary) into an EBNF grammar string [python/xgrammar/testing.py:19-31](). This exposes the internal conversion logic used by `Grammar.from_json_schema()` [python/xgrammar/testing.py:71-81]().

**Function Signature**:
```python
def _json_schema_to_ebnf(
    schema: Union[str, Type[BaseModel], Dict[str, Any]],
    *,
    any_whitespace: bool = True,
    indent: Optional[int] = None,
    separators: Optional[Tuple[str, str]] = None,
    max_whitespace_cnt: Optional[int] = None,
    strict_mode: bool = True,
    json_format: Literal[
        "json", "qwen_xml", "minimax_xml", "deepseek_xml", "glm_xml", "cohere_xml", "kimi_k3_xml"
    ] = "json",
    any_order: bool = False,
) -> str
```

**Parameters**:
- `schema`: The schema string, Pydantic `BaseModel` class, or JSON schema dictionary [python/xgrammar/testing.py:36-37]().
- `any_whitespace`: Whether to permit arbitrary whitespace [python/xgrammar/testing.py:22]().
- `indent`: Number of spaces for indentation (`None` produces single-line output) [python/xgrammar/testing.py:39-41]().
- `separators`: Tuple of comma and colon separators [python/xgrammar/testing.py:42-45]().
- `strict_mode`: Disallow unevaluated properties and items [python/xgrammar/testing.py:47-53]().
- `max_whitespace_cnt`: Maximum allowed consecutive whitespace characters [python/xgrammar/testing.py:55-59]().
- `json_format`: Root format wrapper (`"json"` or XML-style tool calling formats) [python/xgrammar/testing.py:61-64]().
- `any_order`: Allow object properties to appear in any order [python/xgrammar/testing.py:30]().

Sources: [python/xgrammar/testing.py:19-81]()

### Regex to EBNF Conversion

The `_regex_to_ebnf()` function converts a JavaScript-style regular expression (ECMA 262) into an EBNF grammar string [python/xgrammar/testing.py:84-87]().

**Supported & Unsupported Features**:
- **Supported**: Character classes (`[a-z]`, `\d`, `\w`), quantifiers (`*`, `+`, `?`), groupings (`(...)`), and alternations (`|`) [python/xgrammar/testing.py:84-88]().
- **Unsupported**: Backreferences (`\1`), non-capturing groups or assertions (`(?...)`), Unicode property escapes (`\p{...}`), word boundaries (`\b`), and bounded range quantifiers (`{x,y}`) [python/xgrammar/testing.py:88-94]().

Sources: [python/xgrammar/testing.py:84-108]()

## Grammar and Matcher Creation Utilities

### Unnormalized Grammar Creation

The `_ebnf_to_grammar_no_normalization()` function parses an EBNF string directly into a `Grammar` object without executing optimization passes [python/xgrammar/testing.py:111-114](). 

```python
def _ebnf_to_grammar_no_normalization(
    ebnf_string: str, 
    root_rule_name: str = "root"
) -> Grammar
```

**Implementation Details**: It invokes the C++ parsing routine `ParseEBNF` via `_EBNFToGrammarNoNormalization()` [cpp/testing.cc:41-45]().

Sources: [python/xgrammar/testing.py:111-127](), [cpp/testing.cc:41-45]()

### Lightweight Matcher Construction

```python
def _get_matcher_from_grammar(
    grammar: Union[Grammar, str], 
    **kwargs
) -> GrammarMatcher
```

Creates a `GrammarMatcher` initialized with an empty `TokenizerInfo([])` [python/xgrammar/testing.py:130-145](). This helper is intended for testing string-level acceptance where tokenization is bypassed (`cache_enabled=False`, `terminate_without_stop_token=True`) [python/xgrammar/testing.py:146-148]().

Sources: [python/xgrammar/testing.py:130-149]()

## Grammar Validation and Testing

The module provides helpers to verify string and rule acceptance:

- `_is_grammar_accept_string()`: Tests whether a grammar (or EBNF string) accepts an input string `input_str`, with optional microsecond timing and debug printing [python/xgrammar/testing.py:151-187]().
- Rule-level FSM acceptance inspection routines [python/xgrammar/testing.py:197-201]().

Sources: [python/xgrammar/testing.py:151-201]()

## Token Bitmask Utilities

To inspect and manipulate packed token bitmasks used by the runtime matching engine, the module provides conversion functions:

- `_get_masked_tokens_from_bitmask()`: Inspects a bitmask tensor and returns rejected token IDs [python/xgrammar/testing.py:202-204]().
- `bool_mask_to_bitmask()`: Converts a boolean tensor mask into packed bitmask format [python/xgrammar/testing.py:253]().
- `bitmask_to_bool_mask()`: Decodes packed bitmasks back into boolean tensors [python/xgrammar/testing.py:282]().

Sources: [python/xgrammar/testing.py:202-315]()

## Speculative Decoding Utilities

### Draft Tree Traversal and Validation

The testing module and test suite validate speculative decoding routines using tree structures [tests/python/test_speculative_decoding.py:1-138](). The `GrammarMatcher.traverse_draft_tree` method evaluates draft token trees represented as parent/sibling index tensors [tests/python/test_speculative_decoding.py:44-53]().

Title: SpeculativeDecodingValidationPipelineAndCodeEntities

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space: Speculative Decoding"]
        DraftTree["Draft Tree Structures"]
        TreeValidation["Draft Tree Traversal Logic"]
    end

    subgraph CodeEntitySpace["Code Entity Space: tests/python/test_speculative_decoding.py and python/xgrammar/matcher.py"]
        LinearTree["LINEAR_TREE<br/>tests/python/test_speculative_decoding.py:18"]
        SiblingTree["SIBLING_TREE<br/>tests/python/test_speculative_decoding.py:28"]
        TestTraverse["_run_traverse()<br/>tests/python/test_speculative_decoding.py:44"]
        TraverseDraft["traverse_draft_tree()<br/>python/xgrammar/matcher.py"]
        Matcher["GrammarMatcher"]
        BitmaskAlloc["allocate_token_bitmask()<br/>python/xgrammar/matcher.py"]
    end

    DraftTree --> LinearTree
    DraftTree --> SiblingTree
    LinearTree --> TestTraverse
    SiblingTree --> TestTraverse
    TestTraverse --> BitmaskAlloc
    TestTraverse --> TraverseDraft
    TraverseDraft --> Matcher
```

**Implementation Details**:
- Tree tensors (`retrieve_next_token`, `retrieve_next_sibling`, `draft_tokens`) define the candidate token paths [tests/python/test_speculative_decoding.py:46-52]().
- Rejected or terminated nodes automatically receive zeroed bitmasks [tests/python/test_speculative_decoding.py:73-86]().
- State rollbacks allow exploration of valid sibling branches [tests/python/test_speculative_decoding.py:88-102]().

Sources: [python/xgrammar/testing.py:370-400](), [tests/python/test_speculative_decoding.py:1-150]()

## Grammar Transformation (GrammarFunctor)

The `GrammarFunctor` class exposes individual grammar transformation and optimization passes [python/xgrammar/testing.py:403-405]() for granular testing and compiler pipeline debugging:

| Method / Pass | Description |
|--------------|-------------|
| `structure_normalizer` | Normalizes grammar structure [python/xgrammar/testing.py:407]() |
| `byte_string_fuser` | Fuses adjacent literal byte string elements [python/xgrammar/testing.py:414]() |
| `rule_inliner` | Inlines simple non-recursive rule references [python/xgrammar/testing.py:421]() |
| `dead_code_eliminator` | Prunes unreferenced rules from the grammar [python/xgrammar/testing.py:428]() |
| `lookahead_assertion_analyzer` | Computes and injects lookahead assertions [python/xgrammar/testing.py:435]() |
| `grammar_optimizer` | Executes the complete optimization pass pipeline [python/xgrammar/testing.py:442]() |

Sources: [python/xgrammar/testing.py:403-451]()

---

# Page: Grammar Input Formats

# Grammar Input Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/lark_converter.cc](cpp/lark_converter.cc)
- [docs/defining_structures/ebnf_grammar.md](docs/defining_structures/ebnf_grammar.md)
- [docs/defining_structures/lark_grammar.md](docs/defining_structures/lark_grammar.md)
- [tests/python/test_lark.py](tests/python/test_lark.py)

</details>



## Purpose and Scope

XGrammar supports multiple specification formats for defining grammars and structural constraints. These formats range from low-level Extended Backus-Naur Form (EBNF) to higher-level abstractions like JSON Schema, regular expressions, Lark grammars, and the dynamic Structural Tags system. Regardless of the input format, all specifications are ultimately normalized and converted into XGrammar's internal CSR-style representation within `Grammar::Impl` [include/xgrammar/grammar.h:73-75]() before compilation into Finite State Machines.

This page provides a high-level overview of each format and its use cases. For deep technical details, syntax references, and conversion specifics, refer to the child pages linked in each section.

Sources: [include/xgrammar/grammar.h:73-75](), [cpp/grammar.cc:40-85]()

## 4.1 EBNF Grammar Specification

Extended Backus-Naur Form (EBNF) is XGrammar's native grammar specification format [docs/defining_structures/ebnf_grammar.md:3-9](). It provides fine-grained control over grammar rules, sequences, choices, quantifiers (`*`, `+`, `?`, `{m,n}`), character classes (`[...]`), and special constructs like token macros and `TagDispatch`. 

EBNF serves as XGrammar's common intermediate language: all other frontends (JSON Schema, regular expressions, Lark, structural tags) translate their definitions into EBNF before final normalization and automaton construction [docs/defining_structures/ebnf_grammar.md:9-12](). 

For complete details on EBNF syntax, rules, and macros, see [EBNF Grammar Specification](#4.1).

Sources: [docs/defining_structures/ebnf_grammar.md:3-16](), [python/xgrammar/grammar.py:158-175]()

## 4.2 JSON Schema Conversion

XGrammar provides robust conversion from JSON schemas—whether supplied as JSON strings, Python dictionaries, or Pydantic `BaseModel` classes—into underlying EBNF rules [docs/defining_structures/ebnf_grammar.md:9-12](), [python/xgrammar/grammar.py:178-216](). This allows developers to enforce strict JSON structure output from LLMs without manual grammar authoring.

The conversion pipeline supports a wide array of JSON Schema keywords (such as `type`, `properties`, `required`, `anyOf`, `allOf`, and `$ref`) and offers configuration controls for whitespace, indentation, strict mode (rejecting unexpected extra properties), and object key ordering [python/xgrammar/grammar.py:178-216]().

For details on schema feature support, Pydantic integration, and configuration flags, see [JSON Schema Conversion](#4.2).

Sources: [python/xgrammar/grammar.py:178-216](), [cpp/grammar.cc:46-63]()

## 4.3 Regular Expression Grammars

Regular expression grammars allow developers to specify lexical constraints using standard regex patterns [docs/defining_structures/ebnf_grammar.md:129-143](). XGrammar compiles regex patterns via an internal `RegexToEBNF` converter [cpp/grammar.cc:66-71]() into equivalent EBNF representations.

While extremely convenient for validating identifiers, numeric strings, or custom formats, XGrammar's regex support has limitations compared to full-featured backtracking regex engines (e.g., lack of arbitrary lookaround assertions and backreferences) due to the constraints of real-time token bitmask generation.

For details on supported syntax, flags, and conversion rules, see [Regular Expression Grammars](#4.3).

Sources: [cpp/grammar.cc:65-71](), [include/xgrammar/grammar.h:129-134]()

## 4.4 Structural Tags System

The Structural Tags system is an advanced feature designed for dynamic, multi-modal generation scenarios such as function/tool calling and mixed text-plus-structured output [python/xgrammar/grammar.py:228-261](). It uses JSON-configurable format hierarchies (`Format` type hierarchy) to dynamically dispatch between free-form text, reasoning blocks, and structured JSON parameter payloads.

Behind the scenes, structural tags are analyzed and converted into EBNF grammars utilizing special `TagDispatch` constructs, enabling seamless transitions during LLM generation.

For details on format types, tool-calling specs, and analysis pipelines, see [Structural Tags System](#4.4).

Sources: [python/xgrammar/grammar.py:228-261](), [include/xgrammar/grammar.h:148-156]()

## 4.5 Lark Grammar Specification

XGrammar supports a robust dialect of the Lark grammar language via `Grammar.from_lark` [docs/defining_structures/lark_grammar.md:3-9](). Lark provides a highly readable and compact notation for writing rules, terminals, and directives (such as `%import` and `%ignore`) that is fully compatible with the `llguidance` ecosystem [docs/defining_structures/lark_grammar.md:28-30]().

The Lark parser handles terminals, case-insensitive literals, custom regular expression terminals, and external named grammars referenced via `@name` [docs/defining_structures/lark_grammar.md:34-47]().

For details on Lark syntax, terminals, directives, and compiler integration, see [Lark Grammar Specification](#4.5).

Sources: [docs/defining_structures/lark_grammar.md:3-48](), [python/xgrammar/grammar.py:218-226]()

## Format Conversion Architecture

To bridge natural language input specifications to internal code entities, XGrammar routes each input format through dedicated parsers and converters before applying the `GrammarNormalizer` [cpp/grammar.cc:40-85]().

Diagram: "Format-to-Grammar Conversion Pipeline"
```mermaid
graph TB
    subgraph "Natural Language Space"
        EBNFInput["EBNFString"]
        JSONInput["JSONSchemaOrPydantic"]
        RegexInput["RegexPattern"]
        LarkInput["LarkString"]
        STInput["StructuralTagJSON"]
    end

    subgraph "Code Entity Space"
        EBNFParser["Grammar::from_ebnf"]
        JSONConv["Grammar::from_json_schema"]
        RegexConv["Grammar::from_regex"]
        LarkConv["Grammar::from_lark"]
        STConv["Grammar::from_structural_tag"]
        Normalizer["GrammarNormalizer"]
        GrammarObj["Grammar::Impl"]
    end

    EBNFInput --> EBNFParser
    JSONInput --> JSONConv
    RegexInput --> RegexConv
    LarkInput --> LarkConv
    STInput --> STConv

    EBNFParser --> Normalizer
    JSONConv --> Normalizer
    RegexConv --> Normalizer
    LarkConv --> Normalizer
    STConv --> Normalizer

    Normalizer --> GrammarObj
```

Sources: [cpp/grammar.cc:40-85](), [python/xgrammar/grammar.py:158-261]()

Diagram: "Grammar Compilation Flow"
```mermaid
graph LR
    subgraph "Input Space"
        Grammar["Grammar"]
        Tokenizer["TokenizerInfo"]
    end

    subgraph "Code Entity Space"
        Compiler["GrammarCompiler"]
        Cache["ThreadSafeLRU"]
        CompiledGrammar["CompiledGrammar"]
    end

    Grammar & Tokenizer --> Compiler
    Compiler --> Cache
    Cache --> CompiledGrammar
```

Sources: [include/xgrammar/grammar.h:73-75](), [include/xgrammar/compiler.h:57-112]()

---

# Page: EBNF Grammar Specification

# EBNF Grammar Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/lark_converter.cc](cpp/lark_converter.cc)
- [docs/defining_structures/ebnf_grammar.md](docs/defining_structures/ebnf_grammar.md)
- [docs/defining_structures/lark_grammar.md](docs/defining_structures/lark_grammar.md)
- [tests/python/test_grammar_matcher_macro.py](tests/python/test_grammar_matcher_macro.py)
- [tests/python/test_grammar_parser_macro.py](tests/python/test_grammar_parser_macro.py)
- [tests/python/test_lark.py](tests/python/test_lark.py)

</details>



This page documents the Extended Backus-Naur Form (EBNF) syntax supported by XGrammar for defining context-free grammars. EBNF serves as XGrammar's primary grammar specification language and is the universal intermediate representation for all grammar input formats.

For information about converting other formats to EBNF, see [JSON Schema Conversion](#4.2), [Regular Expression Grammars](#4.3), and [Structural Tags System](#4.4). For implementation details of the EBNF parser, see [EBNF Parser and Grammar Construction](#7.1).

## Specification Basis

XGrammar follows the EBNF specification defined by GBNF (GGML BNF) from llama.cpp. This ensures compatibility with existing GBNF grammars while adding XGrammar-specific extensions for advanced features like token-level constraints and dynamic dispatch via macros `[cpp/grammar_parser.h:91-98]()`.

Sources: `[cpp/grammar_parser.cc:6-20]()`, `[cpp/grammar_parser.h:91-98]()`, `[tests/python/test_grammar_parser.py:6-10]()`

## Grammar Rules

### Rule Definition Syntax

A grammar consists of named rules defined using the `::=` assignment operator. Each rule has a name (identifier) and a body (grammar expression).

Title: "EBNF Rule Structure and Code Entities"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Rule["RuleName"] --> NL_Assign["::="] --> NL_Body["RuleBody"]
    end

    subgraph "CodeEntitySpace"
        CE_Lexer["xgrammar::EBNFLexer::Impl"] --> CE_Builder["xgrammar::GrammarBuilder"] --> CE_Expr["xgrammar::Grammar::Impl::GrammarExpr"]
    end

    NL_Rule -.-> CE_Lexer
    NL_Body -.-> CE_Builder
```
Sources: `[cpp/grammar_parser.cc:112-115]()`, `[cpp/grammar_parser.cc:132-157]()`

**Rule name requirements:**
- Must start with a letter, underscore, or hyphen `[cpp/grammar_parser.cc:112-115]()`.
- Can contain letters, numbers, underscores, hyphens, and dots `[cpp/grammar_parser.cc:112-115]()`.
- The lexer converts these into `TokenType::RuleName` `[cpp/grammar_parser.h:21-21]()`.

**Rule Attributes:**
A rule definition may carry an attribute block in brackets before the `::=`. These attributes are parsed by `EBNFLexer::Impl::ParseIdentifierOrBooleanToken` `[cpp/grammar_parser.cc:132-157]()`. Supported attributes include:
- `max_tokens`: Budget for the rule `[cpp/grammar_parser.h:62-63]()`.
- `max_chars`: Character limit `[cpp/grammar_parser.h:64-65]()`.
- `capture`: Named capture group `[cpp/grammar_parser.h:66-67]()`.
- `lazy`: Boolean flag for lazy evaluation `[cpp/grammar_parser.h:77-78]()`.
- `temperature`: Sampling temperature for the rule `[cpp/grammar_parser.h:79-80]()`.

The bracket group is treated as an attribute block only when it is followed by `::=`; otherwise, it is lexed as a character class `[cpp/grammar_parser.cc:158-164]()`.

Sources: `[cpp/grammar_parser.cc:112-115]()`, `[cpp/grammar_parser.cc:132-157]()`, `[cpp/grammar_parser.h:21-21]`, `[cpp/grammar_parser.h:62-81]()`

### Root Rule

Every grammar must have a root rule that serves as the entry point. By default, XGrammar expects a rule named `root`, but this can be customized in the parsing interface `[cpp/grammar_parser.h:103-103]()`.

Sources: `[cpp/grammar_parser.h:100-103]()`

## Basic Elements

### String Literals

String literals are enclosed in double quotes and support UTF-8 characters. The lexer processes these into `TokenType::StringLiteral` `[cpp/grammar_parser.h:23-23]()`.

| Syntax | Description | Example |
|--------|-------------|---------|
| `"text"` | Basic string | `"hello"` |
| `""` | Empty string | `""` |
| `"a" "b"` | Concatenation | Matches "ab" |

**Escape sequences supported:**
XGrammar supports standard C-style escape sequences and Unicode escapes. The `EBNFLexer` handles standard escapes like `\n`, `\t`, `\r`, and `\"` `[cpp/grammar_parser.cc:232-235]()`.

Title: "String Literal Escape Support"
```mermaid
graph TB
    subgraph "StandardEscapes"
        E1["\\n_newline"]
        E2["\\t_tab"]
        E3["\\r_carriage_return"]
        E4["\\\"_double_quote"]
        E5["\\\\_backslash"]
        E6["\\/_forward_slash"]
    end
    
    subgraph "UnicodeEscapes"
        U1["\\uXXXX_4_hex_digits"]
        U2["\\UXXXXXXXX_8_hex_digits"]
        U3["\\xXX_2_hex_digits"]
    end
```
Sources: `[cpp/grammar_parser.cc:232-253]`, `[tests/python/test_grammar_parser.py:230-253]()`

### Character Classes

Character classes match a single character from a specified set.

**Syntax:**
- `[abc]` - Matches `a`, `b`, or `c` `[tests/python/test_grammar_parser.py:38-44]()`.
- `[a-z]` - Matches any character from 'a' to 'z' `[tests/python/test_grammar_parser.py:38-44]()`.
- `[^a-z]` - Negated: matches any character NOT in 'a' to 'z' `[tests/python/test_grammar_parser.py:49-55]()`.
- `[a-zA-Z0-9_]` - Multiple ranges and individual characters `[tests/python/test_grammar_parser.py:60-66]()`.
- `[\]]` - Literal closing bracket (escaped) `[tests/python/test_grammar_parser.py:60-66]()`.

Sources: `[cpp/grammar_parser.h:42-49]`, `[tests/python/test_grammar_parser.py:32-63]()`

### Rule References

A rule can reference another rule by name. These are lexed as `TokenType::Identifier` `[cpp/grammar_parser.h:22-22]()`. During the transformation process, `GrammarFunctor` handles these as `VisitRuleRef` `[cpp/grammar_functor.cc:90-92]()`.

Sources: `[cpp/grammar_parser.h:22-22]`, `[cpp/grammar_functor.cc:90-92]()`

## Operators and Quantifiers

### Sequence and Choice

- **Sequence**: Elements separated by whitespace are concatenated. The internal representation uses `GrammarExprType::kSequence` `[cpp/grammar_functor.h:132-133]()`.
- **Alternative**: Elements separated by `|` (`TokenType::Pipe`) represent alternatives, mapped to `GrammarExprType::kChoices` `[cpp/grammar_functor.h:134-135]()`.
- **Group**: Parentheses `()` group expressions to override precedence `[cpp/grammar_parser.h:26-27]()`.

Sources: `[cpp/grammar_parser.h:26-30]`, `[cpp/grammar_functor.h:130-164]`, `[tests/python/test_grammar_parser.py:65-96]()`

### Quantifiers

XGrammar supports standard regex-style quantifiers. Note that `*` and `+` on complex expressions are transformed into recursive rules or specific repetition types during parsing `[tests/python/test_grammar_parser.py:102-124]()`.

| Quantifier | Meaning | Implementation |
|------------|---------|----------------|
| `x?` | Zero or one | Choice with empty string `[tests/python/test_grammar_parser.py:126-136]()` |
| `x*` | Zero or more | `VisitCharacterClassStar` or recursion `[cpp/grammar_functor.h:142-143]()` |
| `x+` | One or more | Recursive rule `[tests/python/test_grammar_parser.py:114-124]()` |
| `x{n,m}` | Range | `VisitRepeat` `[cpp/grammar_functor.cc:94-98]()` |

**Special case: Character class star**
If a character class is followed by `*`, it is often optimized as a `kCharacterClassStar` expression `[cpp/grammar_functor.h:142-143]()`, `[tests/python/test_grammar_parser.py:138-147]()`.

Sources: `[cpp/grammar_functor.h:142-156]`, `[cpp/grammar_parser.h:37-39]`, `[tests/python/test_grammar_parser.py:102-147]()`

### Repetition Ranges

The `{n,m}` syntax specifies exact repetition counts or ranges. These are handled via `VisitRepeat` in the grammar transformation pipeline `[cpp/grammar_functor.cc:94-98]()`.

```python
# Exactly 3 times
"a"{3}          # Equivalent to "aaa"

# Between 2 and 4 times
"a"{2,4}        # aa, aaa, or aaaa

# At least 2 times
"a"{2,}         # aa, aaa, aaaa, ... (Represented internally as {2, -1})
```

Sources: `[cpp/grammar_functor.cc:94-98]`, `[tests/python/test_grammar_parser.py:145-180]()`

## Advanced Features

### Lookahead Assertions

Lookahead assertions specify what must follow an expression without consuming the input. They are denoted with `(= ... )` and lexed as `TokenType::LookaheadLParen` `[cpp/grammar_parser.h:51-51]()`. The `GrammarFunctor` handles these via `VisitLookaheadAssertion` `[cpp/grammar_functor.h:113-122]()`.

```python
# Lookahead syntax
rule ::= "a" (="b")
```

Sources: `[cpp/grammar_parser.h:51-51]`, `[cpp/grammar_functor.h:113-122]`, `[tests/python/test_grammar_parser.py:208-224]()`

### Comments

Comments begin with `#` and continue to the end of the line. The lexer consumes these in `EBNFLexer::Impl::ConsumeSpace` `[cpp/grammar_parser.cc:83-100]()`.

Sources: `[cpp/grammar_parser.cc:83-100]`, `[tests/python/test_grammar_parser.py:280-293]()`

## Macro Functions

XGrammar extends standard EBNF with macro functions for direct access to internal grammar constructs.

Title: "Macro Function Dispatch and Code Entities"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        M1["TagDispatch(...)"] --> F["xgrammar::GrammarFunctor"]
        M2["Token(...)"] --> F
        M3["ExcludeToken(...)"] --> F
        M4["TokenTagDispatch(...)"] --> F
    end

    subgraph "CodeEntitySpace"
        F --> Impl["xgrammar::Grammar::Impl"]
    end
```
Sources: `[cpp/grammar_functor.cc:100-120]()`

### TagDispatch Macro

The `TagDispatch` macro enables grammar dispatching based on string prefixes. It is visited via `VisitTagDispatch` `[cpp/grammar_functor.cc:100-109]()`.

**Syntax:**
```python
TagDispatch(
    ("trigger_string", rule_name),
    loop_after_dispatch=true
)
```

Sources: `[cpp/grammar_functor.cc:100-109]`, `[cpp/grammar_parser.h:22-22]()`

### Token and ExcludeToken Macros

These macros reference tokens by their integer IDs, bypassing character-level matching for efficiency.

**Token syntax:**
```python
# Match any of the specified token IDs
Token(123, 456)
```

**ExcludeToken syntax:**
```python
# Match any token EXCEPT the specified IDs
ExcludeToken(10, 20)
```

Sources: `[cpp/grammar_functor.h:150-153]()`

### TokenTagDispatch Macro

Similar to `TagDispatch`, but triggers on token IDs instead of strings. This is handled by `VisitTokenTagDispatch` `[cpp/grammar_functor.cc:111-120]()`.

Sources: `[cpp/grammar_functor.cc:111-120]()`

## Parsing and Data Flow

The parsing process transforms raw EBNF text into a `Grammar` object containing `GrammarExpr` nodes.

Title: "EBNF Parsing Data Flow"
```mermaid
graph TB
    subgraph "InputSpace"
        Text["EBNFString"]
    end

    subgraph "LexerComponent"
        Lex["xgrammar::EBNFLexer::Tokenize"]
        Tokens["std::vector<Token>"]
    end

    subgraph "ParserComponent"
        Parse["ParseEBNF"]
        Builder["xgrammar::GrammarBuilder"]
    end

    subgraph "CodeEntitySpace"
        GObj["xgrammar::Grammar"]
        GExpr["xgrammar::Grammar::Impl::GrammarExpr"]
        Rule["xgrammar::Grammar::Impl::Rule"]
    end

    Text --> Lex
    Lex --> Tokens
    Tokens --> Parse
    Parse --> Builder
    Builder --> GObj
    GObj -- contains --> Rule
    Rule -- body --> GExpr
```
Sources: `[cpp/grammar_parser.h:83-103]`, `[cpp/grammar_functor.h:26-85]()`

### Lexical Analysis

The `EBNFLexer` tokenizes the input string. It handles spaces, comments, identifiers, and literals using `EBNFLexer::Impl` `[cpp/grammar_parser.cc:28-63]()`.

Title: "Lexer Pipeline"
```mermaid
graph LR
    subgraph "LexerPipeline"
        Input["EBNFString"]
        Tokenize["xgrammar::EBNFLexer::Tokenize"]
        Tokens["TokenVector"]
        ParseID["ParseIdentifierOrBooleanToken"]
        Output["FinalTokens"]
        
        Input --> Tokenize
        Tokenize --> Tokens
        Tokens --> ParseID
        ParseID --> Output
    end
```
Sources: `[cpp/grammar_parser.cc:28-63]`, `[cpp/grammar_parser.cc:132-157]()`

## Error Handling

Detailed error reporting is provided via `ReportLexerError`, which includes line and column information to pinpoint issues in the grammar specification `[cpp/grammar_parser.cc:103-109]()`.

**Common Errors:**
- Expect identifier: Triggered when an identifier is missing `[cpp/grammar_parser.cc:125-127]()`.
- Lexer errors: Reports fatal errors with `XGRAMMAR_LOG(FATAL)` `[cpp/grammar_parser.cc:106-108]()`.

Sources: `[cpp/grammar_parser.cc:103-109]`, `[cpp/grammar_parser.cc:125-127]()`

---

# Page: JSON Schema Conversion

# JSON Schema Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/json_schema_converter.cc](cpp/json_schema_converter.cc)
- [cpp/json_schema_converter.h](cpp/json_schema_converter.h)
- [tests/cpp/test_json.cc](tests/cpp/test_json.cc)
- [tests/python/test_grammar_matcher_json.py](tests/python/test_grammar_matcher_json.py)
- [tests/python/test_json_schema_converter.py](tests/python/test_json_schema_converter.py)

</details>



This page documents how JSON schemas are converted to EBNF grammars in XGrammar. JSON schema is a widely-used standard for describing JSON data structures, and XGrammar provides comprehensive support for converting schemas to executable grammars for constrained generation.

For detailed implementation of the conversion pipeline, see [JSON Schema Converter Deep Dive](). For information about other grammar input formats, see [EBNF Grammar Specification](), [Regular Expression Grammars](), and [Structural Tags System]().

## Overview

JSON schema conversion transforms schema definitions (from Pydantic models, JSON schema strings, or dictionaries) into EBNF grammars that can guide LLM generation. The converter supports the majority of JSON Schema Draft 2020-12 features and provides precise control over output formatting.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Pydantic["PydanticModel<br/>(Python class)"]
        JSONStr["JSONSchemaString<br/>(JSON text)"]
        Dict["PythonDict<br/>(Python dict)"]
    end
    
    subgraph "CodeEntitySpace"
        FromJSONSchema["xgrammar::Grammar::from_json_schema"]
        CompileJSON["xgrammar::GrammarCompiler::compile_json_schema"]
        SchemaParser["xgrammar::SchemaParser"]
        JSONConverter["xgrammar::JSONSchemaConverter"]
        EBNF["EBNFString"]
        Grammar["xgrammar::Grammar"]
        Compiled["xgrammar::CompiledGrammar"]
    end
    
    Pydantic --> FromJSONSchema
    JSONStr --> FromJSONSchema
    Dict --> FromJSONSchema
    
    Pydantic --> CompileJSON
    JSONStr --> CompileJSON
    Dict --> CompileJSON
    
    FromJSONSchema --> SchemaParser
    CompileJSON --> SchemaParser
    
    SchemaParser --> JSONConverter
    JSONConverter --> EBNF
    EBNF --> Grammar
    EBNF --> Compiled
```

**Conversion Flow: From Schema to Grammar**

Sources: [cpp/json_schema_converter.h:273-278](), [cpp/json_schema_converter.cc:146-150]()

## Python API Usage

XGrammar provides two primary methods for JSON schema conversion:

### Grammar.from_json_schema()

Creates a `Grammar` object directly from a schema. This is the simplest approach for one-time grammar construction.

```python
from pydantic import BaseModel
import xgrammar as xgr

# Using Pydantic model
class Person(BaseModel):
    name: str
    age: int
    email: str

grammar = xgr.Grammar.from_json_schema(
    Person,
    indent=2,
    strict_mode=True
)

# Using JSON schema string
schema_str = '{"type": "object", "properties": {"name": {"type": "string"}}}'
grammar = xgr.Grammar.from_json_schema(schema_str)
```

Sources: [tests/python/test_json_schema_converter.py:77-83](), [tests/python/test_json_schema_converter.py:97-141]()

### GrammarCompiler.compile_json_schema()

Compiles a schema with a specific tokenizer. This is the recommended approach when compiling multiple schemas, as it enables caching and is required for use with `GrammarMatcher`.

```python
from transformers import AutoTokenizer
import xgrammar as xgr

tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-3-8B-Instruct")
tokenizer_info = xgr.TokenizerInfo.from_huggingface(tokenizer)

compiler = xgr.GrammarCompiler(tokenizer_info, max_threads=8)
compiled_grammar = compiler.compile_json_schema(
    Person,
    indent=2,
    strict_mode=True
)
```

Sources: [tests/python/test_json_schema_converter.py:77-83](), [tests/python/test_grammar_compiler.py:119-121]()

Sources for Python API Usage: [tests/python/test_json_schema_converter.py:77-141]()

## Conversion Architecture

The conversion process uses a two-stage architecture to separate schema parsing from EBNF generation. This design enables extensibility and supports multiple output formats (standard JSON, XML tool calling).

```mermaid
graph LR
    subgraph "ParsingStage"
        JSON["picojson::value"]
        Parser["xgrammar::SchemaParser"]
        IR["xgrammar::SchemaSpec"]
    end
    
    subgraph "GenerationStage"
        Generator["xgrammar::JSONSchemaConverter"]
        EBNF["EBNFString"]
    end
    
    subgraph "SchemaSpecVariants"
        IntSpec["xgrammar::IntegerSpec"]
        NumSpec["xgrammar::NumberSpec"]
        StrSpec["xgrammar::StringSpec"]
        ArrSpec["xgrammar::ArraySpec"]
        ObjSpec["xgrammar::ObjectSpec"]
        AnyOfSpec["xgrammar::AnyOfSpec"]
        RefSpec["xgrammar::RefSpec"]
    end
    
    JSON --> Parser
    Parser --> IR
    IR --> Generator
    Generator --> EBNF
    
    IR -.-> IntSpec
    IR -.-> NumSpec
    IR -.-> StrSpec
    IR -.-> ArrSpec
    IR -.-> ObjSpec
    IR -.-> AnyOfSpec
    IR -.-> RefSpec
```

**Two-Stage Conversion Architecture and Code Entities**

Sources: [cpp/json_schema_converter.h:29-192](), [cpp/json_schema_converter.cc:146-150]()

### Stage 1: SchemaParser (JSON → SchemaSpec)

The `SchemaParser` class (internal to `cpp/json_schema_converter.cc`) parses JSON schema objects into a typed intermediate representation called `SchemaSpec`. This IR uses a variant type system to represent different schema types:

| SchemaSpec Type | JSON Schema Type | Purpose |
|----------------|------------------|---------|
| `IntegerSpec` | `{"type": "integer"}` | Integer constraints (min, max, multipleOf) [cpp/json_schema_converter.h:36-44]() |
| `NumberSpec` | `{"type": "number"}` | Floating-point constraints [cpp/json_schema_converter.h:46-53]() |
| `StringSpec` | `{"type": "string"}` | String patterns, formats, length constraints [cpp/json_schema_converter.h:55-62]() |
| `BooleanSpec` | `{"type": "boolean"}` | Boolean values [cpp/json_schema_converter.h:64-66]() |
| `NullSpec` | `{"type": "null"}` | Null value [cpp/json_schema_converter.h:68-70]() |
| `ArraySpec` | `{"type": "array"}` | Array items, prefix items, length constraints [cpp/json_schema_converter.h:77-85]() |
| `ObjectSpec` | `{"type": "object"}` | Properties, required fields, additional properties [cpp/json_schema_converter.h:87-112]() |
| `AnySpec` | `{}` (empty schema) | Matches any JSON value [cpp/json_schema_converter.h:72-74]() |
| `ConstSpec` | `{"const": value}` | Single constant value [cpp/json_schema_converter.h:115-119]() |
| `EnumSpec` | `{"enum": [values]}` | Choice from enumerated values [cpp/json_schema_converter.h:121-125]() |
| `RefSpec` | `{"$ref": "..."}` | Reference to another schema [cpp/json_schema_converter.h:127-131]() |
| `AnyOfSpec` | `{"anyOf": [...]}` | Union of multiple schemas [cpp/json_schema_converter.h:133-137]() |
| `OneOfSpec` | `{"oneOf": [...]}` | Exclusive choice (falls back to anyOf) [cpp/json_schema_converter.h:139-143]() |
| `AllOfSpec` | `{"allOf": [...]}` | Intersection of multiple schemas [cpp/json_schema_converter.h:145-149]() |
| `TypeArraySpec` | `{"type": ["string", "integer"]}` | Multiple type alternatives [cpp/json_schema_converter.h:151-156]() |

Sources: [cpp/json_schema_converter.h:36-174](), [cpp/json_schema_converter.cc:38-140]()

### Stage 2: JSONSchemaConverter (SchemaSpec → EBNF)

The `JSONSchemaConverter` class generates EBNF grammar rules from the `SchemaSpec` IR. Each schema type has a corresponding generation method. It uses an `IndentManager` to handle formatting and a `GenerateCacheManager` for deduplication.

Sources: [cpp/json_schema_converter.h:215-300](), [cpp/json_schema_converter.cc:38-140]()

## Extended Formats: XML Tool Calling

XGrammar supports specialized converters for XML-based tool calling formats used by models like Qwen, MiniMax, DeepSeek, and GLM. The `XMLToolCallingConverter` extends `JSONSchemaConverter` to wrap parameters in XML tags while maintaining standard JSON for inner structures.

Supported XML formats include:
- `JSONFormat::kQwenXML`: `<parameter=name>value</parameter>` [cpp/json_schema_converter.h:198]()
- `JSONFormat::kMiniMaxXML`: `<parameter name=\"name\">value</parameter>` [cpp/json_schema_converter.h:199]()
- `JSONFormat::kDeepSeekXML`: Specialized DeepSeek parameters [cpp/json_schema_converter.h:200]()
- `JSONFormat::kGlmXML`: GLM-specific argument tags [cpp/json_schema_converter.h:201]()
- `JSONFormat::kCohereXML`: Cohere-specific XML format [cpp/json_schema_converter.h:202]()
- `JSONFormat::kKimiK3XML`: Kimi K3-specific XML format [cpp/json_schema_converter.h:203]()

Sources: [cpp/json_schema_converter.h:196-204]()

## Formatting Options

The JSON schema converter provides precise control over output formatting through several parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `any_whitespace` | `bool` | `True` | Allow any amount of whitespace between elements. [cpp/json_schema_converter.h:259]() |
| `indent` | `Optional[int]` | `None` | Number of spaces for indentation. `None` means single-line output. [cpp/json_schema_converter.h:261]() |
| `separators` | `Optional[Tuple[str, str]]` | `None` | Comma and colon separators. [cpp/json_schema_converter.h:262]() |
| `strict_mode` | `bool` | `True` | Disallow properties/items not in schema. [cpp/json_schema_converter.cc:153]() |
| `max_whitespace_cnt` | `Optional[int]` | `None` | Maximum whitespace characters allowed when `any_whitespace=True`. [cpp/json_schema_converter.h:265]() |

**Example: Indent and Separator Control**

The `IndentManager` class manages the generation of indentation strings and separators like `,\n  ` based on the configuration.

Sources: [cpp/json_schema_converter.h:238-268](), [tests/python/test_json_schema_converter.py:143-172]()

## Supported Schema Features

XGrammar supports a comprehensive subset of JSON Schema Draft 2020-12:

### Basic Types
- `integer`, `number`, `string`, `boolean`, `null`
- Numeric ranges: `minimum`, `maximum`, `exclusiveMinimum`, `exclusiveMaximum` [cpp/json_schema_converter.h:36-53]()
- String constraints: `minLength`, `maxLength`, `pattern`, `format` [cpp/json_schema_converter.h:55-62]()
- Numeric `multipleOf` constraints (up to `kIntegerMultipleOfMax` = 1024) [cpp/json_schema_converter.cc:156-167]()

### Complex Types
- Arrays: `items`, `prefixItems`, `minItems`, `maxItems`, `allow_additional_items` [cpp/json_schema_converter.h:77-85]()
- Objects: `properties`, `required`, `additionalProperties`, `patternProperties`, `propertyNames`, `minProperties`, `maxProperties` [cpp/json_schema_converter.h:87-112]()

### Composition
- `const`, `enum` [cpp/json_schema_converter.h:115-125]()
- `anyOf`, `allOf`, `oneOf` (falls back to `anyOf` if non-disjoint) [cpp/json_schema_converter.h:133-149](), [cpp/json_schema_converter.cc:169-171]()
- `$ref` (including circular references) [cpp/json_schema_converter.h:127-131]()
- `type` arrays: `{"type": ["string", "integer"]}` [cpp/json_schema_converter.h:151-156]()

Sources: [cpp/json_schema_converter.h:36-156](), [cpp/json_schema_converter.cc:156-171](), [tests/python/test_json_schema_converter.py:97-123]()

## Error Handling

The schema converter validates schemas during parsing and raises specific errors using the `SchemaError` type.

| Error Type | Trigger |
|-----------|---------|
| `SchemaErrorType::kInvalidSchema` | Schema violates JSON Schema specification [cpp/json_schema_converter.cc:147]() |
| `SchemaErrorType::kUnsatisfiableSchema` | Schema constraints are contradictory (e.g., min > max) [cpp/json_schema_converter.cc:148]() |
| `SchemaErrorType::kUnsupportedSchema` | Schema uses keywords not yet supported by XGrammar [cpp/json_schema_converter.cc:149]() |

Sources: [cpp/json_schema_converter.cc:146-152]()

## Performance Considerations

The conversion process includes several optimization strategies:

1. **Schema Caching**: The `GenerateCacheManager` deduplicates schemas with identical cache keys to avoid generating duplicate rules. [cpp/json_schema_converter.h:218-236]()
2. **Intermediate Representation**: Converting to `SchemaSpec` first allows for easier analysis and optimization before EBNF generation. [cpp/json_schema_converter.h:176-192]()
3. **Regex Conversion**: Constraints like numeric ranges or string patterns are converted into efficient EBNF character classes and sequences via the `RegexConverter`. [cpp/json_schema_converter.cc:31]()
4. **MultipleOf Constraints**: For integers, `multipleOf` is implemented via modulo DFAs. To prevent state explosion, the multiplier is capped at `kIntegerMultipleOfMax`. [cpp/json_schema_converter.cc:154-158]()

Sources: [cpp/json_schema_converter.h:176-236](), [cpp/json_schema_converter.cc:30-31](), [cpp/json_schema_converter.cc:154-158]()

---

# Page: Regular Expression Grammars

# Regular Expression Grammars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/regex_converter.cc](cpp/regex_converter.cc)
- [tests/python/test_grammar_matcher_regex.py](tests/python/test_grammar_matcher_regex.py)
- [tests/python/test_regex_converter.py](tests/python/test_regex_converter.py)

</details>



This page documents the regular expression support in XGrammar. It covers how regex patterns are converted to EBNF, the architecture of the conversion engine, supported syntax, and current limitations compared to full regex engines.

For information about other input formats, see [EBNF Grammar Specification](4.1), [JSON Schema Conversion](4.2), and [Structural Tags System](4.4).

Sources: `[cpp/regex_converter.cc:19-22]()`, `[tests/python/test_regex_converter.py:11-19]()`

## Overview

XGrammar provides native support for regular expression patterns, allowing users to constrain LLM generation using standard regex syntax. Internally, XGrammar does not use a traditional backtracking regex engine at runtime; instead, it converts the regex pattern into an EBNF grammar string via a specialized converter (`RegexConverter`). This EBNF is then compiled into a high-performance Finite State Machine (FSM) by the core grammar compiler (`GrammarCompiler`).

This approach ensures that regex constraints benefit from the same "near-zero overhead" and "100% structural correctness" as complex EBNF grammars, as the matching logic is unified under the same FSM-based runtime.

Sources: `[cpp/regex_converter.cc:23-35]()`, `[tests/python/test_regex_converter.py:11-19]()`

## Conversion Architecture

The conversion from a regex string to a functional `Grammar` object involves a specialized C++ component, the `RegexConverter` defined in `cpp/regex_converter.cc`. This class performs a single-pass scan of the regex string and builds a corresponding EBNF representation.

### Regex to Code Entity Mapping

The following diagram shows how a user-provided regex string flows through the system components to become a runtime-ready `Grammar`.

Title: "Regex Processing Data Flow"
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        UserRegex["Regex String: '[a-z]+[0-9]*'"]
    end

    subgraph "Code Entity Space"
        RC["RegexConverter (cpp/regex_converter.cc)"]
        RT["Grammar::FromRegex (cpp/grammar.cc)"]
        GP["EBNFParser (cpp/grammar_parser.cc)"]
        GM["Grammar (include/xgrammar/grammar.h)"]
        GC["GrammarCompiler (include/xgrammar/grammar_compiler.h)"]
        RFB["RegexFSMBuilder (cpp/fsm_builder.cc)"]
    end

    UserRegex --> RT
    UserRegex --> GC
    RT --> RC
    GC --> RC
    RC -- "Generates EBNF string" --> GP
    GP -- "Builds AST" --> GM
    
    RC -- "Uses" --> UTF8["ParseUTF8 (cpp/support/encoding.h)"]
    RC -- "Uses" --> ESC["ParseNextEscaped (cpp/support/encoding.h)"]
    
    UserRegex --> RFB
    RFB -- "Generates" --> FSM["FSMWithStartEnd (cpp/fsm.h)"]
```

Sources: `[cpp/regex_converter.cc:23-35]()`, `[cpp/regex_converter.cc:67-72]()`, `[tests/python/test_regex_converter.py:8-13]()`, `[cpp/support/encoding.h:61-61]()`, `[cpp/fsm_builder.h:50-64]()`

## Supported Regex Syntax

XGrammar targets compatibility with the JavaScript (ECMA 262) regular expression specification, specifically focusing on the features that define regular languages.

### Core Features
| Feature | Syntax | EBNF Translation Example |
|---------|--------|--------------------------|
| **Literals** | `abc` | `root ::= "a" "b" "c"` |
| **Disjunction** | `a\|b` | `root ::= "a" \| "b"` |
| **Character Classes** | `[a-z]` | `root ::= [a-z]` |
| **Negated Classes** | `[^abc]` | `root ::= [^abc]` |
| **Quantifiers** | `*`, `+`, `?` | Translated to EBNF `*`, `+`, `?` |
| **Range Quantifiers** | `{n}`, `{n,}`, `{n,m}` | Expanded to EBNF repetitions |
| **Groups** | `(abc)` | `root ::= ( "a" "b" "c" )` |
| **Dot (Any)** | `.` | `[\u0000-\U0010FFFF]` |

### Predefined Character Classes
The `RegexConverter` (`[cpp/regex_converter.cc:23-43]`) expands standard shorthand classes into explicit EBNF character ranges to ensure compatibility with the EBNF parser:
* `\d`: `[0-9]` `[cpp/regex_converter.cc:202-205]()`
* `\D`: `\x00-\x2F\x3A-\U0010FFFF` (everything except digits) `[cpp/regex_converter.cc:205-208]()`
* `\w`: `a-zA-Z0-9_` `[cpp/regex_converter.cc:208-211]()`
* `\W`: `\x00-\x2F\x3A-\x40\x5B-\x5E\x60\x7B-\U0010FFFF` `[cpp/regex_converter.cc:211-214]()`
* `\s`: `[\f\n\r\t\v\u0020\u00a0]` (standard whitespace) `[cpp/regex_converter.cc:214-217]()`
* `\S`: `\x00-\x08\x0E-\x1F\x21-\x9F\xA1-\U0010FFFF` `[cpp/regex_converter.cc:217-220]()`

Sources: `[cpp/regex_converter.cc:198-220]()`, `[tests/python/test_regex_converter.py:68-75]()`, `[tests/python/test_regex_converter.py:158-166]()`

## Implementation Details

The `RegexConverter` class in `cpp/regex_converter.cc` maintains a pointer-based state (`current_`, `start_`, `end_`) to iterate through UTF-8 codepoints of the input regex (`[cpp/regex_converter.cc:25-42]()`). It utilizes `ParseUTF8` from `cpp/support/encoding.h` to handle multi-byte characters correctly.

### Data Flow within RegexConverter

The following sequence diagram illustrates the internal logic of the conversion process when `Convert()` (`[cpp/regex_converter.cc:43-43]()`) is invoked.

Title: "RegexConverter Internal Execution"
```mermaid
sequenceDiagram
    participant P as "Python/C++ API"
    participant RC as "RegexConverter (cpp/regex_converter.cc)"
    participant S as "Support Utils (cpp/support/encoding.h)"
    
    P->>RC: "constructor(regex_string)"
    RC->>S: "ParseUTF8()"
    S-->>RC: "vector<TCodepoint> regex_codepoints_"
    P->>RC: "Convert()"
    loop "Until End of Codepoints"
        alt "is Character Class '['"
            RC->>RC: "HandleCharacterClass()"
        else "is Escape '\'"
            RC->>RC: "HandleEscape()"
        else "is Quantifier '{'"
            RC->>RC: "HandleRepetitionRange()"
        else "is Group Modifier '(?'"
            RC->>RC: "HandleGroupModifier()"
        end
        RC->>RC: "AddEBNFSegment()"
    end
    RC-->>P: "result_ebnf_"
```

Sources: `[cpp/regex_converter.cc:23-43]()`, `[cpp/regex_converter.cc:67-73]()`, `[cpp/regex_converter.cc:93-113]()`, `[cpp/regex_converter.cc:118-150]()`, `[cpp/support/encoding.h:54-61]()`

### Handling Escapes
The converter supports complex escape sequences including:
* **Unicode**: `\u{20BB7}`, `\u0300` `[tests/python/test_regex_converter.py:43-48]()`, `[cpp/regex_converter.cc:168-180]()`
* **Hex/Control**: `\x1F`, `\cJ` (Control character, e.g., Control+J maps to `\n`) `[cpp/regex_converter.cc:181-187]()`
* **Special Characters**: Escaping of `^$.*+?\()[]{}|/` `[tests/python/test_regex_converter.py:30-36]()`, `[cpp/regex_converter.cc:152-159]()`

The `HandleCharEscape` function uses a `CUSTOM_ESCAPE_MAP` for regex-specific syntax and delegates to `ParseNextEscaped` for standard C-style escapes (`[cpp/regex_converter.cc:152-166]()`).

Sources: `[cpp/regex_converter.cc:152-187]()`, `[tests/python/test_regex_converter.py:30-48]()`

### FSM Construction
Beyond EBNF conversion, XGrammar can build FSMs directly from regex strings using `RegexFSMBuilder` (`[cpp/fsm_builder.h:50-64]()`). This component handles Unicode ranges by generating multi-byte transitions. The `AddPackedUTF8RangeEdges` function is responsible for adding edges that accept UTF-8 encoded characters in a given range (`[cpp/fsm_builder.cc:188-205]()`).

Sources: `[cpp/fsm_builder.cc:188-205]()`, `[cpp/fsm_builder.h:50-64]()`

## Constraints and Limitations

While XGrammar supports a wide range of regex features, it is fundamentally constrained by what can be represented as a Context-Free Grammar (CFG) or Finite State Machine (FSM).

### Unsupported Features
1. **Backreferences**: `(a)\1` is not a regular language and cannot be represented in EBNF/FSM.
2. **Lookahead/Lookbehind**: `(?=...)` and `(?!...)` are not supported during the regex-to-EBNF conversion phase. Attempting to use lookaheads will result in a `RuntimeError` (`[tests/python/test_grammar_matcher_regex.py:59-72]()`).
3. **Consecutive Quantifiers**: Patterns like `a++`, `a??`, or `a+?{1,3}` are explicitly rejected with a `RuntimeError` to prevent ambiguity in the grammar definition (`[tests/python/test_regex_converter.py:140-157]()`).
4. **Anchors in Middle**: While `^` and `$` are handled at boundaries, complex anchor positioning may lead to unexpected results as XGrammar treats the entire regex as a complete match for the `root` rule (`[tests/python/test_regex_converter.py:97-105]()`).

### Performance Considerations
* **Range Quantifiers**: Large ranges like `{n,m}` are expanded into repetition constructs (`[cpp/regex_converter.cc:118-150]()`). For example, `[a-z]{100,20000}` is supported but involves expansion during compilation (`[tests/python/test_grammar_matcher_regex.py:164-175]()`).
* **Any Character**: The `.` character is converted to a range covering all Unicode codepoints `[\u0000-\U0010FFFF]` (`[tests/python/test_regex_converter.py:168-176]()`).

Sources: `[tests/python/test_grammar_matcher_regex.py:59-72]()`, `[tests/python/test_regex_converter.py:140-157]()`, `[cpp/regex_converter.cc:118-150]()`

## Usage via API

### Python API
Users can compile regex directly through the `GrammarCompiler` or create a standalone `Grammar` object using `from_regex`.

```python
import xgrammar as xgr

# 1. Direct compilation via GrammarCompiler
# This integrates with the tokenizer to produce a CompiledGrammar
compiler = xgr.GrammarCompiler(tokenizer_info)
compiled_grammar = compiler.compile_regex(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,4}")

# 2. Manual Grammar creation
# This produces a raw Grammar object (EBNF-based)
grammar = xgr.Grammar.from_regex(r"(\d{3})-(\d{3})-(\d{4})")
```

### Testing Utilities
For developers, XGrammar exposes internal conversion functions in the testing module to inspect the generated EBNF.

```python
from xgrammar.testing import _regex_to_ebnf

# Inspect the EBNF generated from a regex
# Returns: 'root ::= [0-9] [0-9] [0-9]'
ebnf = _regex_to_ebnf(r"\d{3}")
```

Sources: `[tests/python/test_regex_converter.py:8-15]()`, `[tests/python/test_grammar_matcher_regex.py:12-18]()`, `[cpp/regex_converter.cc:19-22]()`

---

# Page: Structural Tags System

# Structural Tags System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/structural_tag.h](cpp/structural_tag.h)
- [docs/api/python/builtin_structural_tag.rst](docs/api/python/builtin_structural_tag.rst)
- [docs/api/python/openai_tool_call_schema.rst](docs/api/python/openai_tool_call_schema.rst)
- [docs/api/python/structural_tag.rst](docs/api/python/structural_tag.rst)
- [docs/structural_tag/advanced_usage.md](docs/structural_tag/advanced_usage.md)
- [docs/structural_tag/structural_tag.md](docs/structural_tag/structural_tag.md)
- [python/xgrammar/structural_tag.py](python/xgrammar/structural_tag.py)

</details>



The Structural Tags System provides a flexible, JSON-configurable format specification language for defining structured generation constraints in LLM applications [docs/structural_tag/structural_tag.md:3-4](). Unlike fixed JSON schemas or EBNF grammars, structural tags support **dynamic grammar dispatching**, where different constraints activate based on trigger strings or tokens generated by the LLM [docs/structural_tag/advanced_usage.md:23-24]().

## Overview

This system is designed for advanced LLM use cases that require:
- **Tool calling with multiple functions**: The LLM can choose which tool to invoke based on generated text, switching between different schemas dynamically [docs/structural_tag/advanced_usage.md:25-27]().
- **Mixed free-form and structured output**: Allowing natural language explanations alongside validated structured data (e.g., Chain-of-Thought followed by JSON) [docs/structural_tag/structural_tag.md:3-9]().
- **Model-specific formatting**: Supporting XML-style parameters (Qwen, MiniMax, DeepSeek, GLM, Cohere, Kimi) via high-level abstractions [python/xgrammar/structural_tag.py:34-42]().
- **Compositional constraints**: Building complex response formats by nesting sequences, choices, and tags [cpp/structural_tag.h:52-72]().

Sources: [cpp/structural_tag.h:1-72](), [python/xgrammar/structural_tag.py:1-42](), [docs/structural_tag/structural_tag.md:1-12]()

---

## Format Type Hierarchy

Structural tags define a recursive hierarchy of format specifications. In C++, these are represented as a `std::variant` named `Format` [cpp/structural_tag.h:52-72]().

### Basic Formats
Atomic building blocks for matching specific content types:

| Format Type | Code Entity | Purpose |
|------------|-------------|---------|
| `const_string` | `ConstStringFormat` | Matches an exact string literal [cpp/structural_tag.h:76-81](). |
| `json_schema` | `JSONSchemaFormat` | Validates JSON against a schema with support for `json`, `qwen_xml`, `minimax_xml`, `deepseek_xml`, `glm_xml`, `cohere_xml`, and `kimi_k3_xml` styles [cpp/structural_tag.h:83-93](). |
| `any_text` | `AnyTextFormat` | Matches arbitrary text, optionally excluding specific strings [cpp/structural_tag.h:120-130](). |
| `grammar` | `GrammarFormat` | Embeds a raw EBNF grammar string [cpp/structural_tag.h:106-111](). |
| `regex` | `RegexFormat` | Matches a regular expression pattern [cpp/structural_tag.h:113-118](). |
| `token` | `TokenFormat` | Matches a specific token by ID or string representation [cpp/structural_tag.h:137-152](). |
| `exclude_token`| `ExcludeTokenFormat`| Matches a single token not in the exclusion list [cpp/structural_tag.h:154-167](). |
| `any_tokens` | `AnyTokensFormat` | Matches zero or more tokens excluding specific ones [cpp/structural_tag.h:169-185](). |

### Combinatorial Formats
Formats that compose other `Format` objects:

| Format Type | Code Entity | Purpose |
|------------|-------------|---------|
| `sequence` | `SequenceFormat` | Matches a list of formats in a specific order [cpp/structural_tag.h:189-200](). |
| `or` | `OrFormat` | Matches any one of the provided formats [cpp/structural_tag.h:202-213](). |
| `tag` | `TagFormat` | Wraps content with `begin` and `end` markers (strings or tokens) [cpp/structural_tag.h:215-228](). |
| `optional` | `OptionalFormat` | Matches a format zero or one time [cpp/structural_tag.h:41-41](). |
| `plus` | `PlusFormat` | Matches a format one or more times [cpp/structural_tag.h:42-42](). |
| `star` | `StarFormat` | Matches a format zero or more times [cpp/structural_tag.h:43-43](). |
| `repeat` | `RepeatFormat` | Matches a format a specific number of times [cpp/structural_tag.h:48-48](). |

### Dynamic Dispatching Formats
These enable conditional grammar activation at runtime:

| Format Type | Code Entity | Key Feature |
|------------|-------------|-------------|
| `triggered_tags` | `TriggeredTagsFormat` | **String-level dispatch**: Allows any text until a trigger string matches a tag's prefix [docs/structural_tag/advanced_usage.md:23-24](). |
| `token_triggered_tags` | `TokenTriggeredTagsFormat` | **Token-level dispatch**: Uses specific token IDs to trigger grammar switches [python/xgrammar/structural_tag.py:186-196](). |
| `tags_with_separator` | `TagsWithSeparatorFormat` | Matches multiple tags separated by a specific string [cpp/structural_tag.h:40-40](). |
| `dispatch` | `DispatchFormat` | Pattern-based free-form dispatch [cpp/structural_tag.h:49-49](). |
| `token_dispatch` | `TokenDispatchFormat` | Token-based free-form dispatch [cpp/structural_tag.h:50-50](). |

Sources: [cpp/structural_tag.h:27-72](), [python/xgrammar/structural_tag.py:15-171](), [docs/structural_tag/advanced_usage.md:23-24]()

---

## Processing Pipeline

The transformation from a JSON specification to an optimized EBNF grammar involves three specialized C++ components, bridging natural language request spaces to internal code entities.

Title: Natural Language Space to Code Entity Space Processing Flow
```mermaid
graph TD
    UserJSON["UserJSONSpecification"]
    PyModel["xgrammar.structural_tag.StructuralTag"]
    CppFormat["xgrammar::Format"]
    Resolver["xgrammar::StructuralTagTokenResolver"]
    Analyzer["xgrammar::StructuralTagAnalyzer"]
    Converter["xgrammar::StructuralTagGrammarConverter"]
    GrammarObj["xgrammar::Grammar"]

    UserJSON -- "pydantic.parse_obj" --> PyModel
    PyModel -- "Grammar.from_structural_tag" --> CppFormat
    CppFormat -- "1. Resolve token strings to IDs" --> Resolver
    Resolver -- "2. Propagate end conditions" --> Analyzer
    Analyzer -- "3. Generate TagDispatch EBNF" --> Converter
    Converter -- "Final Grammar" --> GrammarObj

    subgraph PythonSpace ["PythonSpace"]
    PyModel
    end

    subgraph CppCoreSpace ["CppCoreSpace"]
    CppFormat
    Resolver
    Analyzer
    Converter
    GrammarObj
    end
```

1. **Token Resolution**: `StructuralTagTokenResolver` walks the format tree and converts string-based token representations into actual `int32_t` token IDs using the provided `TokenizerInfo` [cpp/structural_tag.h:148-152]().
2. **Context Analysis**: `StructuralTagAnalyzer` identifies "unlimited" formats (like `any_text` or `triggered_tags`). It detects the `end` condition of the nearest enclosing `tag` and automatically adds those strings/tokens to the exclusion set of the content to prevent over-generation [docs/structural_tag/advanced_usage.md:5-15]().
3. **Grammar Conversion**: `StructuralTagGrammarConverter` transforms the logical hierarchy into EBNF rules. It uses internal constructs to implement the dynamic switching logic required for triggered tags [cpp/structural_tag.h:134-134]().

Sources: [cpp/structural_tag.h:125-185](), [docs/structural_tag/advanced_usage.md:5-15]()

---

## Built-in Model Support

XGrammar provides utility functions to generate model-specific tool-calling and reasoning formats. This abstracts the underlying XML or JSON delimiters used by different model families [python/xgrammar/structural_tag.py:34-42]().

Title: Natural Language Space to Code Entity Space Model Mapping
```mermaid
graph LR
    API["get_model_structural_tag"]
    Llama["LlamaStyleFormat"]
    Qwen["QwenXMLParameterFormat"]
    DeepSeek["DeepSeekXMLFormat"]
    Harmony["HarmonyTagsWithSeparator"]

    API -->|"model='llama'"| Llama
    API -->|"model='qwen_3'"| Qwen
    API -->|"model='deepseek_v3_2'"| DeepSeek
    API -->|"model='harmony'"| Harmony

    subgraph CodeEntitySpace ["CodeEntitySpace"]
    Llama --- L_Spec["TriggeredTagsFormat"]
    Qwen --- Q_Spec["JSONSchemaFormat"]
    DeepSeek --- D_Spec["JSONSchemaFormat"]
    Harmony --- H_Spec["TagsWithSeparatorFormat"]
    end
```

**Key Features:**
- **Reasoning Support**: Automatically wraps reasoning in model-specific tags like `<think>` or special reasoning tokens [docs/structural_tag/structural_tag.md:7-7]().
- **XML Integration**: High-level styles for `qwen_xml`, `minimax_xml`, `deepseek_xml`, `glm_xml`, `cohere_xml`, and `kimi_k3_xml` handle complex tag-based parameter passing [python/xgrammar/structural_tag.py:34-42]().
- **Flexible Ordering**: The `any_order` flag in `JSONSchemaFormat` allows properties to appear in any sequence, which is essential for models that do not strictly follow schema key ordering [python/xgrammar/structural_tag.py:43-53]().

Sources: [python/xgrammar/structural_tag.py:34-53](), [docs/structural_tag/structural_tag.md:1-108](), [cpp/structural_tag.h:83-104]()

---

## Technical Details

### Automatic End Detection
One of the most powerful features of the `StructuralTagAnalyzer` is the automatic propagation of end strings to unlimited content formats [docs/structural_tag/advanced_usage.md:5-15](). 

The detection works by walking up to the nearest enclosing `tag`:
- If the tag's `end` is a **string** (or list of strings), the end strings are added to the exclude set of string-level unlimited formats (`any_text`, `triggered_tags`) [docs/structural_tag/advanced_usage.md:12-12]().
- If the tag's `end` is a **`token` format**, the end token ID is added to the exclude set of token-level formats (`any_tokens`, `token_triggered_tags`) [docs/structural_tag/advanced_usage.md:13-13]().

The analyzer detects that an `any_text` is inside a tag and automatically updates the format's internal detected end strings list. This prevents the LLM from generating the closing tag string inside the content, which would break the grammar's state machine [cpp/structural_tag.h:132-135]().

### Serialization
All structural tag formats implement a `ToJSON()` method in C++ using `picojson`. This allows the C++ core to serialize the analyzed and resolved format back into a JSON string for debugging or transmission [cpp/structural_tag.h:10-10]().

Sources: [cpp/structural_tag.h:10-10](), [cpp/structural_tag.h:76-228](), [python/xgrammar/structural_tag.py:1-244](), [docs/structural_tag/advanced_usage.md:5-15]()

---

# Page: Lark Grammar Specification

# Lark Grammar Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/lark_converter.cc](cpp/lark_converter.cc)
- [cpp/lark_converter.h](cpp/lark_converter.h)
- [docs/defining_structures/ebnf_grammar.md](docs/defining_structures/ebnf_grammar.md)
- [docs/defining_structures/lark_grammar.md](docs/defining_structures/lark_grammar.md)
- [tests/python/test_lark.py](tests/python/test_lark.py)

</details>



XGrammar supports a powerful dialect of the [Lark grammar language](https://lark-parser.readthedocs.io/en/latest/grammar.html) via the `Grammar.from_lark` factory method [python/xgrammar/grammar.py:500](). This dialect provides a compact and readable notation for defining structured text, supporting recursion, regular expressions, and specialized LLM-centric features like special token handling and inline JSON schemas [docs/defining_structures/lark_grammar.md:3-9]().

XGrammar's Lark implementation is designed for compatibility with the [llguidance](https://github.com/guidance-ai/llguidance) dialect [docs/defining_structures/lark_grammar.md:28-29]().

Sources: [docs/defining_structures/lark_grammar.md:3-29](), [python/xgrammar/grammar.py:500]()

## Architecture and Data Flow

Lark grammars are converted into XGrammar's internal representation using the `LarkToGrammar` converter [cpp/lark_converter.h:18-22](). This process involves a custom lexer and parser that translate Lark constructs into the core `Grammar` object.

### Grammar Conversion Pipeline

The following diagram illustrates the transformation from a Lark string to a `CompiledGrammar` ready for the `GrammarMatcher`, bridging natural language space to code entity space.

**Lark Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LarkStr["LarkStringSource"]
    end

    subgraph "Code Entity Space"
        LarkLexer["LarkLexer(cpp/lark_converter.cc)"]
        LarkParser["LarkToGrammar(cpp/lark_converter.cc)"]
        GrammarObj["Grammar(include/xgrammar/grammar.h)"]
        GCompiler["GrammarCompiler(python/xgrammar/compiler.py)"]
        CGrammar["CompiledGrammar(include/xgrammar/compiler.h)"]
        GMatcher["GrammarMatcher(python/xgrammar/matcher.py)"]
    end

    LarkStr --> LarkLexer
    LarkLexer --> LarkParser
    LarkParser --> GrammarObj
    GrammarObj --> GCompiler
    GCompiler --> CGrammar
    CGrammar --> GMatcher
```
Sources: [cpp/lark_converter.cc:113-115](), [python/xgrammar/grammar.py:500](), [python/xgrammar/compiler.py:100-105]()

## Grammar Structure

A Lark grammar consists of a sequence of rule definitions, terminal definitions, and directives [docs/defining_structures/lark_grammar.md:69-73]().

### Rules vs. Terminals
*   **Rules**: Defined with lowercase names (e.g., `start: ...`). They can be recursive and reference other rules or terminals [docs/defining_structures/lark_grammar.md:86-88]().
*   **Terminals**: Defined with uppercase names (e.g., `INT: ...`). They are matched as indivisible units. Terminals cannot reference rules and cannot be recursive [docs/defining_structures/lark_grammar.md:105-108]().

### Core Syntax Table

| Construct | Example | Description |
| :--- | :--- | :--- |
| **Sequence** | `"a" "b"` | Matches "a" followed by "b" |
| **Alternative** | `"a" \| "b"` | Matches either "a" or "b" |
| **Repetition** | `x*`, `x+`, `x?` | Standard Kleene star, plus, and optional |
| **Range** | `x~3`, `x{2,4}` | Exact count or range of repetitions [docs/defining_structures/lark_grammar.md:182-188]() |
| **Literal** | `"abc"`, `"abc"i` | String literals; `i` suffix denotes case-insensitivity [docs/defining_structures/lark_grammar.md:118-126]() |
| **Regex** | `/pattern/`, `/p/s` | Regex pattern; `s` flag enables dot-all mode [docs/defining_structures/lark_grammar.md:134-142]() |
| **Character Range** | `"a".."z"` | Matches a single character in the Unicode range [docs/defining_structures/lark_grammar.md:128-132]() |

Sources: [docs/defining_structures/lark_grammar.md:71-188](), [cpp/lark_converter.cc:68-104]()

## Directives and Advanced Features

XGrammar implements several directives to extend the standard Lark syntax for LLM workflows.

### Imports and Common Terminals
The `%import` directive allows using pre-defined terminals from the `common` library [docs/defining_structures/lark_grammar.md:198-201]().
*   **Example**: `%import common.INT` or `%import common.WS`.
*   **Ignore**: The `%ignore` directive (e.g., `%ignore WS`) specifies terminals that should be allowed between any two symbols in rules [docs/defining_structures/lark_grammar.md:222-225]().

### Special Tokens and Wildcards
XGrammar supports LLM-specific tokens directly in the grammar [docs/defining_structures/lark_grammar.md:232-235]().
*   **Named Tokens**: `<|endoftext|>` or `<|tool_call|>` are resolved using the provided `TokenizerInfo` [python/xgrammar/grammar.py:500]().
*   **All-Token Wildcard**: `<[*]>` matches any single valid token from the vocabulary [docs/defining_structures/lark_grammar.md:251-253]().

### Inline JSON Schemas
The `%json` directive allows embedding a JSON schema directly into the Lark grammar [docs/defining_structures/lark_grammar.md:261-263]().
*   **Syntax**: `rule: %json { "type": "integer" }` or `rule: %json(name)` where `name` is a key in `named_grammars` [docs/defining_structures/lark_grammar.md:267-270]().
*   **Implementation**: XGrammar internally converts the JSON schema to EBNF and grafts it into the Lark rule structure.

### Named Grammars
External `Grammar` objects or Lark strings can be referenced using the `@` prefix [docs/defining_structures/lark_grammar.md:279-282]().
*   **Usage**: `start: "Header" @sub_grammar`
*   The `sub_grammar` must be provided in the `named_grammars` dictionary passed to `from_lark` [python/xgrammar/grammar.py:500]().

### Grammar Options
The `%grammar_options` directive allows setting global configuration for the grammar, such as `no_standard_common=true` to prevent automatic inclusion of the standard `common` library [docs/defining_structures/lark_grammar.md:214-218]().

Sources: [docs/defining_structures/lark_grammar.md:198-282](), [python/xgrammar/grammar.py:500]()

## Implementation Details: LarkToGrammar

The conversion from Lark to the internal `Grammar` IR is handled by the `LarkToGrammar` function in `cpp/lark_converter.cc` [cpp/lark_converter.h:18-22]().

### Lark to Grammar Object Mapping

The following diagram bridges natural language space to code entity space for object construction during parsing.

**Lark to Grammar Object Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LarkScript["LarkGrammarSourceText"]
    end

    subgraph "Code Entity Space"
        LarkLexer["LarkLexer(cpp/lark_converter.cc)"]
        LarkParser["LarkToGrammar(cpp/lark_converter.h)"]
        GrammarBuilder["GrammarBuilder(cpp/grammar_builder.h)"]
        GrammarObj["Grammar(include/xgrammar/grammar.h)"]
    end

    LarkScript --> LarkLexer
    LarkLexer --> LarkParser
    LarkParser --> GrammarBuilder
    GrammarBuilder --> GrammarObj
```
Sources: [cpp/lark_converter.cc:113-254](), [cpp/grammar_builder.h:36-82](), [cpp/lark_converter.h:18-22]()

### Key Implementation Logic:
1.  **Lexing**: The `LarkLexer` scans the input string into `TokenType` enums including `kName`, `kString`, `kRegex`, `kJson`, and `kSpecialToken` [cpp/lark_converter.cc:68-104]().
2.  **Error Handling**: If a syntax error occurs, `RaiseLarkError` provides a formatted error message including the line, column, and a visual pointer to the error location [cpp/lark_converter.cc:41-66]().
3.  **Optimization**: The resulting `Grammar` is typically passed through the `GrammarCompiler` which applies normalization passes like `RuleInliner` and `DeadCodeEliminator` before matching [python/xgrammar/compiler.py:134-150]().

Sources: [cpp/lark_converter.cc:1-254](), [docs/defining_structures/lark_grammar.md:1-280](), [tests/python/test_lark.py:1-150]()

---

# Page: JSON Schema Converter Deep Dive

# JSON Schema Converter Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/json_schema_converter.cc](cpp/json_schema_converter.cc)
- [cpp/json_schema_converter.h](cpp/json_schema_converter.h)
- [tests/python/test_json_schema_converter.py](tests/python/test_json_schema_converter.py)

</details>



This document provides a detailed examination of the JSON Schema to EBNF conversion pipeline in xgrammar. It covers the architecture, intermediate representations, and generation algorithms that transform JSON Schema specifications into executable EBNF grammars for constrained LLM generation.

For information about the Python API for JSON schema grammars, see [Grammar Definition and Construction](#3.1). For details on structural tags which provide an alternative schema system, see [Structural Tags Deep Dive](#6).

## Purpose and Scope

The JSON Schema Converter system transforms JSON Schema documents (Draft 2020-12 compatible) into EBNF grammar rules that can be compiled and executed by xgrammar's runtime matching engine. This enables grammar-guided generation that enforces complex structural and type constraints defined in JSON Schema.

The system consists of three main phases:
1. Parsing: JSON Schema → `SchemaSpec` Intermediate Representation [cpp/json_schema_converter.cc:142-144]()
2. Conversion: `SchemaSpec` IR → EBNF Grammar Rules [cpp/json_schema_converter.cc:276-285]()
3. Optimization: Rule deduplication and caching via `GenerateCacheManager` [cpp/json_schema_converter.h:218-236]()

This page provides an architectural overview. Detailed subsystems are covered in the child sections below.

Sources: [cpp/json_schema_converter.cc:142-144](), [cpp/json_schema_converter.cc:276-285](), [cpp/json_schema_converter.h:218-236]()

## Conversion Pipeline Overview

The conversion process transforms JSON Schema through multiple stages to produce optimized EBNF grammar. The entry point is typically `Grammar::FromJSONSchema` [cpp/grammar.cc:46-63](), which internally invokes the JSON schema conversion pipeline.

**Title: JSON Schema to EBNF Pipeline**
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Input["JSON Schema Document"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Parse["SchemaParser::Parse() [cpp/json_schema_converter.cc:142-144]()"]
        IR["SchemaSpec [cpp/json_schema_converter.h:176-192]()"]
        Convert["JSONSchemaConverter::Convert() [cpp/json_schema_converter.cc:276-285]()"]
        Cache["GenerateCacheManager [cpp/json_schema_converter.h:218-236]()"]
        EBNF["Grammar AST / EBNF String"]

        Input --> Parse
        Parse --> IR
        IR --> Convert
        Convert --> Cache
        Cache --> EBNF
    end
```

Sources: [cpp/json_schema_converter.cc:142](), [cpp/json_schema_converter.h:159-174](), [cpp/json_schema_converter.h:218-236](), [cpp/grammar.cc:46-63]()

## Core Architecture

The architecture separates the logic of understanding JSON Schema semantics from the logic of generating EBNF syntax.

**Title: System Architecture and Code Entities**
```mermaid
graph TB
    subgraph CodeEntitySpace ["Code Entity Space"]
        Parser["SchemaParser [cpp/json_schema_converter.cc:142-144]()"]
        SchemaSpec["SchemaSpec [cpp/json_schema_converter.h:176-192]()"]
        IntSpec["IntegerSpec [cpp/json_schema_converter.h:36-44]()"]
        NumSpec["NumberSpec [cpp/json_schema_converter.h:46-53]()"]
        StrSpec["StringSpec [cpp/json_schema_converter.h:55-62]()"]
        ArrSpec["ArraySpec [cpp/json_schema_converter.h:77-85]()"]
        ObjSpec["ObjectSpec [cpp/json_schema_converter.h:87-112]()"]
        Converter["JSONSchemaConverter [cpp/json_schema_converter.h:276-285]()"]
        XMLConverter["XMLToolCallingConverter [cpp/json_schema_converter_ext.h:28-128]()"]
        IndentMgr["IndentManager [cpp/json_schema_converter.h:241-268]()"]
        CacheMgr["GenerateCacheManager [cpp/json_schema_converter.h:218-236]()"]

        Parser --> SchemaSpec
        SchemaSpec --> IntSpec
        SchemaSpec --> NumSpec
        SchemaSpec --> StrSpec
        SchemaSpec --> ArrSpec
        SchemaSpec --> ObjSpec
        SchemaSpec --> Converter
        Converter --> XMLConverter
        Converter --> IndentMgr
        Converter --> CacheMgr
    end
```

Sources: [cpp/json_schema_converter.h:36-285](), [cpp/json_schema_converter.cc:142-144](), [cpp/json_schema_converter_ext.h:28-128]()

---

## 5.1 Converter Architecture

The conversion pipeline relies on a two-stage design: `SchemaParser` parses raw JSON input into a typed intermediate representation (`SchemaSpec`), and `JSONSchemaConverter` translates the intermediate representation into EBNF rules. Additionally, `XMLToolCallingConverter` extends the base generator to support specialized model-specific XML tool-calling formats.

For details, see [Converter Architecture](#5.1).

Sources: [cpp/json_schema_converter.cc:142-144](), [cpp/json_schema_converter_ext.h:28-128]()

---

## 5.2 Supported JSON Schema Features

xgrammar supports a comprehensive subset of JSON Schema Draft 2020-12 constructs, including basic types (`integer`, `number`, `string`, `boolean`, `null`), composite keywords (`anyOf`, `allOf`, `enum`, `const`), and structural constraints.

For details, see [Supported JSON Schema Features](#5.2).

Sources: [cpp/json_schema_converter.h:36-174]()

---

## 5.3 Object and Array Schema Processing

Object and array schemas require careful handling of property ordering, required versus optional keys, additional properties, pattern properties, prefix items, and cardinality bounds (`minItems`, `maxItems`, `minProperties`, `maxProperties`). These are translated into corresponding EBNF sequence and choice structures.

For details, see [Object and Array Schema Processing](#5.3).

Sources: [cpp/json_schema_converter.h:77-112]()

---

## 5.4 Formatting and Whitespace Control

Generated output formatting is managed through `IndentManager`, which handles flexible whitespace (`any_whitespace`), pretty-printing indentation (`indent`), custom key-value or item separators (`separators`), strict mode validation, and whitespace token bounds (`max_whitespace_cnt`).

For details, see [Formatting and Whitespace Control](#5.4).

Sources: [cpp/json_schema_converter.h:241-268](), [tests/python/test_json_schema_converter.py:19-28]()

---

## 5.5 String Formats and Numeric Ranges

String constraints (`pattern`, `format`, `min_length`, `max_length`) and numeric constraints (`minimum`, `maximum`, `exclusiveMinimum`, `exclusiveMaximum`, `multipleOf`) are compiled into precise regular expressions and EBNF token patterns.

For details, see [String Formats and Numeric Ranges](#5.5).

Sources: [cpp/json_schema_converter.h:36-62]()

---

# Page: Converter Architecture

# Converter Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/json_schema_converter.cc](cpp/json_schema_converter.cc)
- [cpp/json_schema_converter.h](cpp/json_schema_converter.h)
- [cpp/json_schema_converter_ext.cc](cpp/json_schema_converter_ext.cc)
- [cpp/json_schema_converter_ext.h](cpp/json_schema_converter_ext.h)
- [tests/python/test_function_calling_converter.py](tests/python/test_function_calling_converter.py)
- [tests/python/test_json_schema_converter.py](tests/python/test_json_schema_converter.py)

</details>



This document explains the architecture of the JSON Schema to EBNF conversion system, focusing on the **SchemaParser**, **SchemaSpec** intermediate representation, and the **JSONSchemaConverter** pipeline, including specialized extensions like **XMLToolCallingConverter**.

## Purpose and Scope

The converter architecture implements a multi-stage pipeline transforming JSON schemas or specialized tool-calling formats into EBNF grammar strings:

1.  **Parsing Stage**: `SchemaParser` converts `picojson::value` (JSON AST) into a `SchemaSpec` intermediate representation (IR) [cpp/json_schema_converter.cc:144-197]().
2.  **Generation Stage**: `JSONSchemaConverter` (or its subclasses) converts the `SchemaSpec` IR into EBNF grammar rules using `GrammarBuilder` [cpp/json_schema_converter.h:273-283]().

This architecture enables:
*   **Extensibility**: Support for XML-style tool calling (Qwen, MiniMax, DeepSeek, GLM, Cohere, Kimi) by extending the base converter [cpp/json_schema_converter_ext.h:28-146]().
*   **Deduplication**: Identical schema structures share a single `SchemaSpec` via structural hashing and rule-level caching [cpp/json_schema_converter.cc:265-270]().
*   **Recursion**: Support for circular references (e.g., recursive tree structures) through `RefSpec` and a reference resolution system [cpp/json_schema_converter.cc:909-956]().

Sources: [cpp/json_schema_converter.h:4-5](), [cpp/json_schema_converter.cc:4-5](), [cpp/json_schema_converter_ext.h:4-5]()

## High-Level Architecture

### Component Pipeline

The following diagram bridges the high-level conversion flow to the specific C++ classes and methods responsible for each stage.

Title: "JSON Schema to EBNF Pipeline"
```mermaid
graph TB
    subgraph Input["InputSpace: JSON Schema / Tool Call Spec"]
        JSON_OBJ["picojson::value<br/>(JSON AST)"]
    end
    
    subgraph Parse["ParsingSpace: SchemaParser [cpp/json_schema_converter.cc:144]"]
        PARSER["SchemaParser::Parse()<br/>[cpp/json_schema_converter.cc:157]"]
        SCHEMA_CACHE["schema_cache_<br/>[cpp/json_schema_converter.cc:265]"]
        REF_CACHE["ref_cache_<br/>[cpp/json_schema_converter.cc:264]"]
        PARSE_OBJ["ParseObject()<br/>[cpp/json_schema_converter.cc:671]"]
    end
    
    subgraph IR["IntermediateRepresentationSpace"]
        SCHEMA_SPEC["SchemaSpec<br/>[cpp/json_schema_converter.h:176]"]
        SPEC_VARIANT["SchemaSpecVariant<br/>std::variant&lt;15 types&gt;<br/>[cpp/json_schema_converter.h:159]"]
    end
    
    subgraph Generate["GenerationSpace: Converters"]
        direction TB
        BASE_CONV["JSONSchemaConverter<br/>[cpp/json_schema_converter.h:273]"]
        XML_CONV["XMLToolCallingConverter<br/>[cpp/json_schema_converter_ext.h:28]"]
        COHERE_CONV["CohereXMLToolCallingConverter<br/>[cpp/json_schema_converter_ext.h:137]"]
        
        GEN_DISPATCH["GenerateFromSpec()<br/>[cpp/json_schema_converter.cc:1360]"]
    end
    
    subgraph Support["SupportingSpace"]
        BUILDER["GrammarBuilder<br/>[cpp/grammar_builder.h:35]"]
        INDENT_MGR["IndentManager<br/>[cpp/json_schema_converter.h:241]"]
        RULE_CACHE["GenerateCacheManager<br/>[cpp/json_schema_converter.h:218]"]
    end
    
    subgraph Output["OutputSpace: Grammar AST"]
        GRAMMAR_OBJ["xgrammar::Grammar<br/>[cpp/grammar.h:43]"]
    end
    
    JSON_OBJ --> PARSER
    PARSER --> SCHEMA_CACHE
    PARSER --> REF_CACHE
    PARSER --> PARSE_OBJ
    
    PARSE_OBJ --> SCHEMA_SPEC
    SCHEMA_SPEC --> SPEC_VARIANT
    
    SCHEMA_SPEC --> BASE_CONV
    BASE_CONV -.-> XML_CONV
    XML_CONV -.-> COHERE_CONV
    
    COHERE_CONV --> GEN_DISPATCH
    XML_CONV --> GEN_DISPATCH
    BASE_CONV --> GEN_DISPATCH
    
    GEN_DISPATCH --> BUILDER
    GEN_DISPATCH --> INDENT_MGR
    GEN_DISPATCH --> RULE_CACHE
    
    BUILDER --> GRAMMAR_OBJ
```

Sources: [cpp/json_schema_converter.h:276-283](), [cpp/json_schema_converter.cc:144-197](), [cpp/json_schema_converter_ext.h:28-38](), [cpp/json_schema_converter_ext.h:137-146]()

---

## SchemaSpec: Intermediate Representation

The `SchemaSpec` structure decouples JSON parsing from grammar generation. It contains a `SchemaSpecVariant` holding one of 15 concrete spec types [cpp/json_schema_converter.h:159-174]().

### Structure and Variants

**SchemaSpec Definition** [cpp/json_schema_converter.h:176-192]():

```cpp
struct SchemaSpec {
  SchemaSpecVariant spec;        // The actual type-specific data (std::variant)
  std::string cache_key;         // For deduplication via schema_cache_
  std::string rule_name_hint;    // Suggested EBNF rule name
};
```

### Key Spec Types

| Spec Type | Definition | Key Fields |
| :--- | :--- | :--- |
| `IntegerSpec` | [cpp/json_schema_converter.h:36-44]() | `minimum`, `maximum`, `exclusive_minimum`, `exclusive_maximum`, `multiple_of` |
| `NumberSpec` | [cpp/json_schema_converter.h:46-53]() | `minimum`, `maximum`, `exclusive_minimum`, `exclusive_maximum` |
| `StringSpec` | [cpp/json_schema_converter.h:55-62]() | `pattern`, `format`, `min_length`, `max_length` |
| `ArraySpec` | [cpp/json_schema_converter.h:77-85]() | `prefix_items`, `additional_items`, `min_items`, `max_items` |
| `ObjectSpec` | [cpp/json_schema_converter.h:87-112]() | `properties`, `pattern_properties`, `required`, `additional_properties_schema` |
| `RefSpec` | [cpp/json_schema_converter.h:127-131]() | `uri` (e.g., `"#/$defs/MyType"`) |
| `TypeArraySpec`| [cpp/json_schema_converter.h:151-156]()| `type_schemas` (Handles `"type": ["string", "null"]`) |

Sources: [cpp/json_schema_converter.h:29-192]()

---

## SchemaParser: JSON to SchemaSpec

The `SchemaParser` implements recursive descent with structural caching to transform raw JSON into the `SchemaSpec` IR [cpp/json_schema_converter.cc:144-197]().

### Parsing Logic
1.  **Cache Key Computation**: `ComputeCacheKey()` [cpp/json_schema_converter.cc:958-999]() generates a canonical string by sorting keys and removing non-semantic fields (e.g., `title`, `description`, `default`) [cpp/json_schema_converter.cc:173-186]().
2.  **Structural Deduplication**: Before parsing a sub-schema, it checks `schema_cache_` [cpp/json_schema_converter.cc:265-270](). If a schema with the same structure was already parsed, the existing `SchemaSpecPtr` is returned.
3.  **Reference Resolution**: `ResolveRef()` [cpp/json_schema_converter.cc:909-956]() handles internal JSON pointers (e.g., `$ref`). It uses `ref_cache_` to detect circularities by inserting placeholders [cpp/json_schema_converter.cc:916-916]().

Sources: [cpp/json_schema_converter.cc:958-999](), [cpp/json_schema_converter.cc:265-270](), [cpp/json_schema_converter.cc:909-956]()

---

## JSONSchemaConverter: SchemaSpec to EBNF

The `JSONSchemaConverter` translates the IR into a final Grammar AST [cpp/json_schema_converter.h:273-283](). It uses `GrammarBuilder` to manage rule creation [cpp/json_schema_converter.h:24]() .

### Basic Rules
During initialization, `AddBasicRules()` [cpp/json_schema_converter.cc:1226-1258]() pre-populates the grammar with fundamental JSON types:
*   `basic_any`, `basic_integer`, `basic_number`, `basic_string`, `basic_boolean`, `basic_null`, `basic_array`, `basic_object` [cpp/json_schema_converter.cc:1226-1258]().

### Generation Dispatch
`GenerateFromSpec()` [cpp/json_schema_converter.cc:1360-1403]() uses `std::visit` to call the appropriate generator for the variant type. Each generator (e.g., `GenerateObject` [cpp/json_schema_converter.cc:1743-1886]()) calls `CreateRule()` [cpp/json_schema_converter.cc:1343-1358]() for nested components, which manages the `GenerateCacheManager` [cpp/json_schema_converter.h:218-236]() to ensure each unique schema results in exactly one rule.

Sources: [cpp/json_schema_converter.cc:1226-1258](), [cpp/json_schema_converter.cc:1343-1403](), [cpp/json_schema_converter.cc:1743-1886]()

---

## XMLToolCallingConverter Extension

The `XMLToolCallingConverter` [cpp/json_schema_converter_ext.h:28-38]() supports XML-wrapped tool calling formats used by models like Qwen, MiniMax, DeepSeek, GLM, and Kimi.

### Architecture Shift
Unlike the standard JSON converter, this extension uses a two-layer approach:
1.  **Outer Layer (XML)**: Uses XML tags for parameters (e.g., `<parameter=name>...</parameter>`) [cpp/json_schema_converter_ext.cc:71-86]().
2.  **Inner Layer (JSON)**: Nested objects or arrays within parameters fall back to standard JSON rules [cpp/json_schema_converter_ext.h:24-27]().

### Implementation Details
*   **Format Mapping**: `kKeyWrapperMap` [cpp/json_schema_converter_ext.cc:69-87]() defines the specific tags for each `JSONFormat`:
    *   `JSONFormat::kQwenXML`: `<parameter=...>` [cpp/json_schema_converter_ext.cc:71]()
    *   `JSONFormat::kMiniMaxXML`: `<parameter name=\"...\">` [cpp/json_schema_converter_ext.cc:72]()
    *   `JSONFormat::kDeepSeekXML`: `<｜DSML｜parameter name=\"...\" ...>` [cpp/json_schema_converter_ext.cc:73-78]()
    *   `JSONFormat::kKimiK3XML`: `<|open|>argument key=\"...\" ... <|close|>argument<|sep|>` [cpp/json_schema_converter_ext.cc:81-86]()
*   **TagDispatch Integration**: It defines a specialized `xml_string` rule [cpp/json_schema_converter_ext.cc:65]() using the `TagDispatch` construct [tests/python/test_function_calling_converter.py:91](). This ensures that generated strings do not prematurely include the closing XML tag (e.g., `</parameter>`) by excluding it from the accepted characters [tests/python/test_function_calling_converter.py:91]().
*   **Nesting Level Tracking**: `nested_object_level_` [cpp/json_schema_converter_ext.h:126]() tracks depth. When level > 0, the converter typically reverts to standard JSON logic for inner formatting [cpp/json_schema_converter_ext.cc:102-107]().

### Specialized Formats
*   **Kimi-K3**: Implements `KimiK3TypeAttr` [cpp/json_schema_converter_ext.cc:146-197]() to pin the `type` attribute in the XML tag (e.g., `type="number"`) to match the schema's type, ensuring correct decoding by the model's parser [cpp/json_schema_converter_ext.cc:103-114]().
*   **Cohere**: `CohereXMLToolCallingConverter` [cpp/json_schema_converter_ext.h:137-146]() generates recursive value tags: `<cofl:value name="key" type="raw|json|dict|list">` [cpp/json_schema_converter_ext.h:133-135]().

Title: "XML Extension Code Flow"
```mermaid
graph LR
    subgraph ConverterSpace["XMLToolCallingConverter [cpp/json_schema_converter_ext.cc:89]"]
        CONV["Convert() [cpp/json_schema_converter_ext.cc:105]"]
        BASIC["AddBasicRules() [cpp/json_schema_converter_ext.cc:200]"]
    end
    
    subgraph RuleSpace["Generated Grammar Rules"]
        XML_STR["xml_string<br/>(TagDispatch) [cpp/json_schema_converter_ext.cc:65]"]
        XML_OBJ["xml_object<br/>(XML Tags) [cpp/json_schema_converter_ext.cc:67]"]
        JSON_RULES["JSON Basic Rules<br/>(Inner Layer)"]
    end
    
    CONV --> BASIC
    BASIC --> XML_STR
    BASIC --> XML_OBJ
    BASIC --> JSON_RULES
```

Sources: [cpp/json_schema_converter.h:28-128](), [cpp/json_schema_converter_ext.h:28-128](), [cpp/json_schema_converter_ext.cc:64-197]()

---

## Supporting Components

### IndentManager
The `IndentManager` [cpp/json_schema_converter.h:241-268]() handles the complexity of `any_whitespace` vs. strict formatting.
*   **Strict Mode**: Generates specific strings based on `indent` and `separators` [cpp/json_schema_converter.h:241-257]().
*   **Any Whitespace**: Generates rule references to `[ \n\t]*` [cpp/json_schema_converter.h:246]().
*   **Bounded Whitespace**: Uses `max_whitespace_cnt_` to limit repetitions [cpp/json_schema_converter.h:247]().

### GenerateCacheManager
The `GenerateCacheManager` [cpp/json_schema_converter.h:218-236]() deduplicates generated rules. It uses a `std::pair<std::string, bool>` key [cpp/json_schema_converter.h:235](), where the boolean represents `is_inner_layer` [cpp/json_schema_converter.h:221-222](). This allows the system to distinguish between a schema used in an XML outer layer vs. a standard JSON inner layer.

Sources: [cpp/json_schema_converter.h:218-236](), [cpp/json_schema_converter.h:241-268]()

---

# Page: Supported JSON Schema Features

# Supported JSON Schema Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/json_schema_converter.cc](cpp/json_schema_converter.cc)
- [cpp/json_schema_converter.h](cpp/json_schema_converter.h)
- [tests/python/test_grammar_compiler.py](tests/python/test_grammar_compiler.py)
- [tests/python/test_grammar_matcher_ebnf.py](tests/python/test_grammar_matcher_ebnf.py)
- [tests/python/test_grammar_matcher_json_schema.py](tests/python/test_grammar_matcher_json_schema.py)
- [tests/python/test_json_schema_converter.py](tests/python/test_json_schema_converter.py)

</details>



This page provides a comprehensive reference of JSON Schema keywords and constructs that XGrammar's JSON Schema Converter supports. The converter transforms JSON schemas into EBNF grammars that can be used for grammar-guided generation.

For information about the conversion architecture and pipeline stages, see [Converter Architecture](5.1). For details on how specific schema types are processed, see [Object and Array Schema Processing](5.3).

Sources: [cpp/json_schema_converter.cc:1-30](), [cpp/json_schema_converter.h:1-30]()

## Overview

The JSON Schema Converter (`JSONSchemaConverter`) parses JSON schemas into an intermediate representation (`SchemaSpec`) and generates corresponding EBNF grammar rules [cpp/json_schema_converter.cc:1-30](). The conversion process supports a substantial subset of JSON Schema Draft 2020-12 features, with a focus on those most relevant for structured LLM output generation.

The converter handles:
- All basic JSON types (string, number, integer, boolean, null, object, array) [cpp/json_schema_converter.cc:199-221]().
- Numeric range constraints and string length/pattern constraints [cpp/json_schema_converter.cc:378-539]().
- Array tuple validation and item constraints [cpp/json_schema_converter.cc:541-667]().
- Object property requirements and additional property handling [cpp/json_schema_converter.cc:671-812]().
- Schema composition via `anyOf`, `allOf`, and type arrays [cpp/json_schema_converter.cc:889-973]().
- References via `$ref` with circular reference support [cpp/json_schema_converter.cc:840-887]().
- Extended formats like XML tool calling (Qwen, DeepSeek, MiniMax, GLM, Cohere, Kimi) [cpp/json_schema_converter.h:196-204]().

Sources: [cpp/json_schema_converter.cc:1-30](), [cpp/json_schema_converter.h:1-30]()

## JSON Schema to SchemaSpec Mapping

The `SchemaParser` (internal to `cpp/json_schema_converter.cc` [cpp/json_schema_converter.cc:144]()) converts JSON schemas into a typed intermediate representation using variant-based `SchemaSpec` objects defined in `cpp/json_schema_converter.h` [cpp/json_schema_converter.h:159-174](). Each JSON schema keyword maps to a specific spec variant class.

Title: "JSON Schema Keyword to SchemaSpec Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        JSONInteger[""type: integer""]
        JSONNumber[""type: number""]
        JSONString[""type: string""]
        JSONBoolean[""type: boolean""]
        JSONNull[""type: null""]
        JSONArray[""type: array""]
        JSONObject[""type: object""]
        JSONConst[""const""]
        JSONEnum[""enum""]
        JSONRef[""$ref""]
        JSONAnyOf[""anyOf/oneOf""]
        JSONAllOf[""allOf""]
        JSONTypeArr[""type: [...]""]
    end
    
    subgraph "CodeEntitySpace"
        IntSpec[""IntegerSpec (cpp/json_schema_converter.h:36)""]
        NumSpec[""NumberSpec (cpp/json_schema_converter.h:46)""]
        StrSpec[""StringSpec (cpp/json_schema_converter.h:55)""]
        BoolSpec[""BooleanSpec (cpp/json_schema_converter.h:64)""]
        NullSpec[""NullSpec (cpp/json_schema_converter.h:68)""]
        ArrSpec[""ArraySpec (cpp/json_schema_converter.h:77)""]
        ObjSpec[""ObjectSpec (cpp/json_schema_converter.h:87)""]
        ConstSpec[""ConstSpec (cpp/json_schema_converter.h:115)""]
        EnumSpec[""EnumSpec (cpp/json_schema_converter.h:121)""]
        RefSpec[""RefSpec (cpp/json_schema_converter.h:127)""]
        AnyOfSpec[""AnyOfSpec (cpp/json_schema_converter.h:133)""]
        AllOfSpec[""AllOfSpec (cpp/json_schema_converter.h:145)""]
        TypeArrSpec[""TypeArraySpec (cpp/json_schema_converter.h:151)""]
    end
    
    JSONInteger --> IntSpec
    JSONNumber --> NumSpec
    JSONString --> StrSpec
    JSONBoolean --> BoolSpec
    JSONNull --> NullSpec
    JSONArray --> ArrSpec
    JSONObject --> ObjSpec
    JSONConst --> ConstSpec
    JSONEnum --> EnumSpec
    JSONRef --> RefSpec
    JSONAnyOf --> AnyOfSpec
    JSONAllOf --> AllOfSpec
    JSONTypeArr --> TypeArrSpec
```

Sources: [cpp/json_schema_converter.h:32-182](), [cpp/json_schema_converter.cc:259-376]()

## Core Type Keywords

### Basic Types

The converter supports all JSON Schema primitive types via the `type` keyword:

| Type Keyword | SchemaSpec Variant | Description |
|--------------|-------------------|-------------|
| `"integer"` | `IntegerSpec` | Whole numbers (64-bit signed) |
| `"number"` | `NumberSpec` | Floating-point numbers (double precision) |
| `"string"` | `StringSpec` | Text strings with UTF-8 support |
| `"boolean"` | `BooleanSpec` | True or false values |
| `"null"` | `NullSpec` | Null values |
| `"array"` | `ArraySpec` | Ordered lists of values |
| `"object"` | `ObjectSpec` | Key-value mappings |

When no `type` is specified, the schema may be inferred from other keywords (e.g., `properties` implies `type: object`, `items` implies `type: array`) [cpp/json_schema_converter.cc:320-370]().

Sources: [cpp/json_schema_converter.cc:315-370]()

### Type Arrays

Multiple allowed types can be specified using a type array:

```json
{
  "type": ["string", "integer", "null"]
}
```

This is parsed into a `TypeArraySpec` containing multiple `SchemaSpecPtr` options, generating an EBNF choice between the alternatives [cpp/json_schema_converter.cc:931-973]().

Sources: [cpp/json_schema_converter.cc:316-319](), [cpp/json_schema_converter.cc:931-973]()

## Numeric Validation Keywords

### Integer Constraints

`IntegerSpec` [cpp/json_schema_converter.h:36-44]() supports the following validation keywords:

| Keyword | Type | Description | Implementation |
|---------|------|-------------|----------------|
| `minimum` | int64 | Inclusive lower bound | [cpp/json_schema_converter.cc:414-418]() |
| `maximum` | int64 | Inclusive upper bound | [cpp/json_schema_converter.cc:419-423]() |
| `exclusiveMinimum` | int64 | Exclusive lower bound | [cpp/json_schema_converter.cc:424-434]() |
| `exclusiveMaximum` | int64 | Exclusive upper bound | [cpp/json_schema_converter.cc:435-445]() |
| `multipleOf` | int64 | Multiple constraint | [cpp/json_schema_converter.cc:446-453]() |

The parser validates that constraints are satisfiable (e.g., `minimum ≤ maximum`) and converts exclusive bounds to inclusive equivalents by adjusting the value by 1 [cpp/json_schema_converter.cc:424-445](). For `multipleOf`, XGrammar supports values up to `kIntegerMultipleOfMax` (1024) [cpp/json_schema_converter.cc:156]().

Sources: [cpp/json_schema_converter.cc:378-461](), [cpp/json_schema_converter.h:36-44]()

### Number Constraints

`NumberSpec` [cpp/json_schema_converter.h:46-53]() supports floating-point values:

| Keyword | Type | Description |
|---------|------|-------------|
| `minimum` | double | Inclusive lower bound |
| `maximum` | double | Inclusive upper bound |
| `exclusiveMinimum` | double | Exclusive lower bound |
| `exclusiveMaximum` | double | Exclusive upper bound |

Range validation ensures `minimum ≤ maximum` (or appropriate inequality for exclusive bounds) [cpp/json_schema_converter.cc:502-507]().

Sources: [cpp/json_schema_converter.cc:463-509](), [cpp/json_schema_converter.h:46-53]()

## String Validation Keywords

`StringSpec` [cpp/json_schema_converter.h:55-62]() supports string constraints and pattern matching:

| Keyword | Type | Description | Default |
|---------|------|-------------|---------|
| `minLength` | int | Minimum string length (in characters) | 0 |
| `maxLength` | int | Maximum string length (in characters) | -1 (unlimited) |
| `pattern` | string | Regular expression pattern | (none) |
| `format` | string | Named format specifier | (none) |

Sources: [cpp/json_schema_converter.cc:511-539](), [cpp/json_schema_converter.h:55-62]()

### Format Keywords

The `format` keyword supports various string formats that are converted to regex patterns via `JSONFormatToRegexPattern()` [cpp/json_schema_converter.cc:1650-1758]():
- `uuid`, `email`, `date`, `time`, `date-time`, `uri`, `ipv4`, `ipv6`, etc.

### Pattern Matching

When `pattern` is specified, the regex is converted to EBNF using the `RegexConverter` [cpp/json_schema_converter.cc:514]().

Sources: [cpp/json_schema_converter.cc:514](), [cpp/regex_converter.cc:23]()

## Array Validation Keywords

Title: "Array Validation Mapping and Processing Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLPrefixItems[""prefixItems keyword""]
        NLItems[""items / unevaluatedItems keyword""]
        NLMinItems[""minItems keyword""]
        NLMaxItems[""maxItems keyword""]
    end
    
    subgraph "CodeEntitySpace"
        ArraySpecStruct[""ArraySpec (cpp/json_schema_converter.h:77)""]
        PrefixItemsField[""prefix_items vector (cpp/json_schema_converter.h:78)""]
        AllowAddlField[""allow_additional_items bool (cpp/json_schema_converter.h:79)""]
        AddlItemsField[""additional_items SchemaSpecPtr (cpp/json_schema_converter.h:80)""]
        MinItemsField[""min_items int64_t (cpp/json_schema_converter.h:81)""]
        MaxItemsField[""max_items int64_t (cpp/json_schema_converter.h:82)""]
        ConverterFunc[""JSONSchemaConverter::Visit(const ArraySpec&) (cpp/json_schema_converter.cc:541)""]
    end
    
    NLPrefixItems --> ArraySpecStruct
    NLItems --> ArraySpecStruct
    NLMinItems --> ArraySpecStruct
    NLMaxItems --> ArraySpecStruct
    
    ArraySpecStruct --> PrefixItemsField
    ArraySpecStruct --> AllowAddlField
    ArraySpecStruct --> AddlItemsField
    ArraySpecStruct --> MinItemsField
    ArraySpecStruct --> MaxItemsField
    
    PrefixItemsField --> ConverterFunc
    AllowAddlField --> ConverterFunc
    AddlItemsField --> ConverterFunc
    MinItemsField --> ConverterFunc
    MaxItemsField --> ConverterFunc
```

### Tuple Validation

`prefixItems` defines schemas for specific array positions [cpp/json_schema_converter.cc:553-573](). `false` schemas in `prefixItems` are rejected as unsatisfiable [cpp/json_schema_converter.cc:560-563]().

### Additional Items

The `items` and `unevaluatedItems` keywords control validation of array elements beyond `prefixItems` [cpp/json_schema_converter.cc:575-610]().

### Array Length Constraints

`minItems` and `maxItems` constrain the array length. The converter validates that `minItems` cannot exceed the number of `prefixItems` if additional items are disallowed [cpp/json_schema_converter.cc:612-667]().

Sources: [cpp/json_schema_converter.cc:541-667](), [cpp/json_schema_converter.h:77-85]()

## Object Validation Keywords

### Property Specifications

The `ObjectSpec` structure [cpp/json_schema_converter.h:87-112]() supports multiple ways to specify object properties:

Title: "ObjectSpec Data Flow"
```mermaid
graph TB
    subgraph "ObjectSpecFields"
        Props["properties"]
        PatternProps["pattern_properties"]
        Required["required"]
        AddlProps["additional_properties_schema"]
        AllowAddl["allow_additional_properties"]
        UnevalProps["unevaluated_properties_schema"]
        AllowUneval["allow_unevaluated_properties"]
        PropNames["property_names"]
    end
    
    subgraph "EBNFGenerationLogic"
        Props --> EBNF1["Named property rules"]
        Required --> EBNF1
        PatternProps --> EBNF2["Pattern-matched properties"]
        AddlProps --> EBNF3["Catch-all properties"]
        AllowAddl --> EBNF3
        PropNames --> EBNF4["Key validation"]
    end
```

### Named and Required Properties

`properties` defines expected properties [cpp/json_schema_converter.cc:674-686](), and `required` specifies mandatory keys [cpp/json_schema_converter.cc:688-695]().

### Pattern and Additional Properties

`patternProperties` allows properties matching a regex [cpp/json_schema_converter.cc:697-709](). `additionalProperties` and `unevaluatedProperties` control catch-all validation [cpp/json_schema_converter.cc:730-758]().

Sources: [cpp/json_schema_converter.cc:671-812](), [cpp/json_schema_converter.h:87-112]()

## Schema Composition Keywords

### anyOf, oneOf, and allOf

- `anyOf` and `oneOf` generate a choice between schemas [cpp/json_schema_converter.cc:889-905](). `oneOf` falls back to `anyOf` semantics if branches are not provably disjoint [cpp/json_schema_converter.cc:170-172]().
- `allOf` attempts to merge multiple schemas into one combined schema during EBNF generation [cpp/json_schema_converter.cc:907-929]().

### const and enum

`const` [cpp/json_schema_converter.cc:814-819]() and `enum` [cpp/json_schema_converter.cc:821-829]() store values as JSON-serialized strings to handle any JSON type.

Sources: [cpp/json_schema_converter.cc:814-929](), [cpp/json_schema_converter.h:115-149]()

## References and Definitions

### $ref Resolution

The `$ref` keyword allows schema reuse and recursive structures via JSON Pointers (e.g., `#/definitions/name`) [cpp/json_schema_converter.cc:840-887]().

### Circular Reference Handling

The parser uses a `ref_cache_` to detect and handle circular references by inserting placeholders before parsing the referenced schema [cpp/json_schema_converter.cc:840-887]().

Sources: [cpp/json_schema_converter.cc:840-887](), [tests/python/test_json_schema_converter.py:476-572]()

## Extended Formats (XML Tool Calling)

XGrammar provides support for XML-based tool calling formats via `XMLToolCallingConverter` [cpp/json_schema_converter_ext.cc:15-31](). Supported formats include:
- `QwenXML`
- `MiniMaxXML`
- `DeepSeekXML`
- `GlmXML`
- `CohereXML`
- `KimiK3XML`

These formats are mapped from JSON schemas into structured XML tags instead of standard JSON [cpp/json_schema_converter.h:196-204]().

Sources: [cpp/json_schema_converter_ext.cc:15-155](), [cpp/json_schema_converter.h:196-204]()

## Schema Validation and Error Handling

### Satisfiability Checks

The parser rejects unsatisfiable schemas such as invalid numeric ranges [cpp/json_schema_converter.cc:455-459]() or impossible property counts [cpp/json_schema_converter.cc:787-793]().

### Strict Mode

`strict_mode` (default: true) enforces `additionalProperties: false` and `unevaluatedItems: false` unless explicitly overridden [cpp/json_schema_converter.cc:144-151](), [cpp/json_schema_converter.cc:605-610]().

Sources: [cpp/json_schema_converter.cc:144-151](), [cpp/json_schema_converter.cc:605-610]()

## Unsupported JSON Schema Features

The following are recognized but generate warnings or are handled as best-effort:
- `not`, `if/then/else` [cpp/json_schema_converter.cc:246-257]().
- `uniqueItems`, `contains` [cpp/json_schema_converter.cc:550]().
- `dependentRequired`, `dependentSchemas` [cpp/json_schema_converter.cc:288-290]().

Sources: [cpp/json_schema_converter.cc:246-257](), [cpp/json_schema_converter.cc:288-290](), [cpp/json_schema_converter.cc:550]()

---

# Page: Object and Array Schema Processing

# Object and Array Schema Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/json_schema_converter.cc](cpp/json_schema_converter.cc)
- [cpp/json_schema_converter.h](cpp/json_schema_converter.h)
- [tests/python/test_json_schema_converter.py](tests/python/test_json_schema_converter.py)

</details>



This page details how JSON Schema object and array definitions are parsed into intermediate representations (`ObjectSpec` and `ArraySpec`) and converted to EBNF grammar rules. It covers property handling, required fields, array tuples, item constraints, and number-based constraints (`minItems`, `maxItems`, `minProperties`, `maxProperties`).

For general JSON Schema conversion architecture, see [Converter Architecture](5.1). For string formats and numeric ranges, see [String Formats and Numeric Ranges](5.5).

---

## ArraySpec Intermediate Representation

The `ArraySpec` structure represents a parsed array schema, capturing all array validation constraints as an intermediate form before EBNF generation. This struct is defined in [cpp/json_schema_converter.h:77-85]() and populated by `SchemaParser::ParseArray`.

**ArraySpec Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `prefix_items` | `std::vector<SchemaSpecPtr>` | Ordered schemas for specific array positions (tuple validation) |
| `allow_additional_items` | `bool` | Whether items beyond `prefix_items` are allowed |
| `additional_items` | `SchemaSpecPtr` | Schema for items beyond `prefix_items` (nullptr if not allowed) |
| `min_items` | `int64_t` | Minimum number of items required (default: 0) |
| `max_items` | `int64_t` | Maximum number of items allowed (-1 means unlimited) |

**ArraySpec Field Mapping from JSON Schema Keywords**

Title: "Mapping JSON Schema Keywords to ArraySpec Entities"
```mermaid
graph TB
    subgraph "ArraySpec_Fields"
        PREFIX["ArraySpec::prefix_items<br/>vector&lt;SchemaSpecPtr&gt;"]
        ALLOW["ArraySpec::allow_additional_items<br/>bool"]
        ADDITIONAL["ArraySpec::additional_items<br/>SchemaSpecPtr"]
        MIN["ArraySpec::min_items<br/>int64_t"]
        MAX["ArraySpec::max_items<br/>int64_t"]
    end
    
    subgraph "JSON_Schema_Keywords"
        PREFIXITEMS["prefixItems: [...]<br/>ParseArray"]
        ITEMS["items: {...}<br/>ParseArray"]
        UNEVAL["unevaluatedItems: {...}<br/>ParseArray"]
        MINITEMS["minItems: N<br/>ParseArray"]
        MAXITEMS["maxItems: N<br/>ParseArray"]
        MINCONTAINS["minContains: N<br/>ParseArray"]
    end
    
    subgraph "Validation"
        VALIDATE["Constraint Validation<br/>ParseArray"]
    end
    
    PREFIXITEMS --> PREFIX
    ITEMS --> ALLOW
    ITEMS --> ADDITIONAL
    UNEVAL --> ALLOW
    UNEVAL --> ADDITIONAL
    MINITEMS --> MIN
    MINCONTAINS --> MIN
    MAXITEMS --> MAX
    
    PREFIX --> VALIDATE
    MIN --> VALIDATE
    MAX --> VALIDATE
```
Sources: [cpp/json_schema_converter.h:77-85](), [cpp/json_schema_converter.cc:549-669]()

---

## ObjectSpec Intermediate Representation

The `ObjectSpec` structure represents a parsed object schema, capturing property definitions, constraints, and validation rules. It is defined in [cpp/json_schema_converter.h:87-112]().

**ObjectSpec Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `properties` | `vector<Property>` | Named properties with their schemas (preserves order) |
| `pattern_properties` | `vector<PatternProperty>` | Properties matching regex patterns |
| `required` | `unordered_set<string>` | Set of required property names |
| `allow_additional_properties` | `bool` | Whether undefined properties are allowed |
| `additional_properties_schema` | `SchemaSpecPtr` | Schema for additional properties |
| `allow_unevaluated_properties` | `bool` | Whether unevaluated properties are allowed |
| `unevaluated_properties_schema` | `SchemaSpecPtr` | Schema for unevaluated properties |
| `property_names` | `SchemaSpecPtr` | Schema that all property names must match |
| `min_properties` | `int` | Minimum number of properties required |
| `max_properties` | `int` | Maximum number of properties allowed (-1 means unlimited) |

**Nested Types:**

```cpp
struct Property {
    std::string name;
    SchemaSpecPtr schema;
};

struct PatternProperty {
    std::string pattern;  // regex pattern for key
    SchemaSpecPtr schema;
};
```
Sources: [cpp/json_schema_converter.h:87-112]()

---

## Array Schema Parsing

The `SchemaParser::ParseArray` method converts a JSON Schema array definition into an `ArraySpec` structure, validating constraints and handling various array keyword combinations.

### Array Parsing Flow

Title: "SchemaParser::ParseArray Control Flow"
```mermaid
flowchart TB
    START["ParseArray(schema)"]
    INIT["Initialize ArraySpec"]
    
    PREFIX_CHECK{{"schema has<br/>prefixItems?"}}
    PREFIX_PARSE["Parse each prefixItems schema<br/>into prefix_items vector"]
    
    ITEMS_CHECK{{"schema has<br/>items?"}}
    ITEMS_BOOL{{"items is<br/>boolean?"}}
    ITEMS_FALSE["allow_additional_items = false"]
    ITEMS_SCHEMA["Parse items schema<br/>additional_items = parsed"]
    
    UNEVAL_CHECK{{"schema has<br/>unevaluatedItems?"}}
    UNEVAL_PARSE["Parse unevaluatedItems schema"]
    
    STRICT_CHECK{{"strict_mode?"}}
    STRICT_FALSE["allow_additional_items = false"]
    STRICT_TRUE["allow_additional_items = true<br/>additional_items = AnySpec"]
    
    MIN_CHECK{{"schema has<br/>minItems?"}}
    MIN_PARSE["spec.min_items = max(0, value)"]
    
    MAX_CHECK{{"schema has<br/>maxItems?"}}
    MAX_PARSE["spec.max_items = value"]
    
    VALIDATE["Validate constraints:<br/>- min &le; max<br/>- max &ge; prefix_items.size()<br/>- prefix compatible with min/max"]
    
    RETURN["Return ArraySpec"]
    
    START --> INIT
    INIT --> PREFIX_CHECK
    PREFIX_CHECK -->|Yes| PREFIX_PARSE
    PREFIX_CHECK -->|No| ITEMS_CHECK
    PREFIX_PARSE --> ITEMS_CHECK
    
    ITEMS_CHECK -->|Yes| ITEMS_BOOL
    ITEMS_CHECK -->|No| UNEVAL_CHECK
    
    ITEMS_BOOL -->|false| ITEMS_FALSE
    ITEMS_BOOL -->|schema| ITEMS_SCHEMA
    ITEMS_FALSE --> MIN_CHECK
    ITEMS_SCHEMA --> MIN_CHECK
    
    UNEVAL_CHECK -->|Yes| UNEVAL_PARSE
    UNEVAL_CHECK -->|No| STRICT_CHECK
    UNEVAL_PARSE --> MIN_CHECK
    
    STRICT_CHECK -->|true| STRICT_FALSE
    STRICT_CHECK -->|false| STRICT_TRUE
    STRICT_FALSE --> MIN_CHECK
    STRICT_TRUE --> MIN_CHECK
    
    MIN_CHECK -->|Yes| MIN_PARSE
    MIN_CHECK -->|No| MAX_CHECK
    MIN_PARSE --> MAX_CHECK
    
    MAX_CHECK -->|Yes| MAX_PARSE
    MAX_CHECK -->|No| VALIDATE
    MAX_PARSE --> VALIDATE
    
    VALIDATE --> RETURN
```
Sources: [cpp/json_schema_converter.cc:549-669]()

### Array Validation Logic

The `SchemaParser::ParseArray` method performs comprehensive constraint validation at [cpp/json_schema_converter.cc:635-667](). These checks ensure the schema is satisfiable before EBNF generation.

**Constraint Validation Checks:**

1. **min_items ≤ max_items** (lines 635-640): Ensures range validity
   - Error: `"minItems is greater than maxItems: {min} > {max}"`

2. **max_items ≥ prefix_items.size()** (lines 642-648): Cannot have fewer items than required prefix
   - Error: `"maxItems is less than the number of prefixItems: {max} < {size}"`

3. **Prefix compatibility with min constraint** (lines 649-658): If additional items are forbidden
   - Error: `"minItems is greater than the number of prefixItems, but additional items are not allowed: {min} > {size}"`

4. **Prefix compatibility with max constraint** (lines 659-667): If additional items are forbidden
   - Error: `"maxItems is less than the number of prefixItems, but additional items are not allowed: {max} < {size}"`

**Array Validation Error Paths**

Title: "Array Constraint Validation Error States"
```mermaid
graph TB
    START["SchemaParser::ParseArray<br/>validation phase"]
    
    CHECK1{"min_items > max_items<br/>&& max_items != -1"}
    ERR1["UnsatisfiableSchema:<br/>Invalid range"]
    
    CHECK2{"max_items != -1<br/>&& max_items < prefix_items.size()"}
    ERR2["UnsatisfiableSchema:<br/>maxItems too small"]
    
    CHECK3{"!allow_additional_items<br/>&& prefix_items.size() < min_items"}
    ERR3["UnsatisfiableSchema:<br/>Cannot satisfy min"]
    
    CHECK4{"!allow_additional_items<br/>&& max_items != -1<br/>&& prefix_items.size() > max_items"}
    ERR4["UnsatisfiableSchema:<br/>Cannot satisfy max"]
    
    SUCCESS["Return ArraySpec"]
    
    START --> CHECK1
    CHECK1 -->|Yes| ERR1
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| ERR2
    CHECK2 -->|No| CHECK3
    CHECK3 -->|Yes| ERR3
    CHECK3 -->|No| CHECK4
    CHECK4 -->|Yes| ERR4
    CHECK4 -->|No| SUCCESS
```
Sources: [cpp/json_schema_converter.cc:635-667]()

---

## Array EBNF Generation

The `JSONSchemaConverter::GenerateArray` method converts an `ArraySpec` into EBNF grammar rules that match valid JSON arrays according to the specification.

### Array Generation Algorithm

The `JSONSchemaConverter::GenerateArray` method at [cpp/json_schema_converter.cc:1425-1525]() converts an `ArraySpec` into EBNF grammar rules. The generation process involves several phases:

**JSONSchemaConverter::GenerateArray Implementation Flow**

Title: "JSONSchemaConverter::GenerateArray Implementation Logic"
```mermaid
flowchart TB
    START["JSONSchemaConverter::GenerateArray"]
    INDENT_START["indent_manager_.StartIndent()"]
    
    GET_SEPS["Get separators:<br/>StartSeparator()<br/>MiddleSeparator()<br/>EndSeparator()<br/>EmptySeparator()"]
    
    PROCESS_PREFIX["Process prefix_items:<br/>for i in 0..prefix_items.size()<br/>CreateRule(prefix_items[i])"]
    
    PROCESS_ADD{{"allow_additional_items<br/>&& additional_items?"}}
    PROCESS_ADD_YES["CreateRule(additional_items)<br/>additional_rule_name"]
    
    INDENT_END["indent_manager_.EndIndent()"]
    
    BRANCH{{"prefix_items.empty()?"}}
    
    EMPTY_PATH["Build empty prefix case"]
    PREFIX_PATH["Build non-empty prefix case"]
    
    COMBINE["Combine with repetition:<br/>EBNFScriptCreator::Repeat()<br/>Apply min/max constraints"]
    
    RETURN["Return EBNF string"]
    
    START --> INDENT_START
    INDENT_START --> GET_SEPS
    GET_SEPS --> PROCESS_PREFIX
    PROCESS_PREFIX --> PROCESS_ADD
    PROCESS_ADD -->|Yes| PROCESS_ADD_YES
    PROCESS_ADD -->|No| INDENT_END
    PROCESS_ADD_YES --> INDENT_END
    INDENT_END --> BRANCH
    
    BRANCH -->|Yes| EMPTY_PATH
    BRANCH -->|No| PREFIX_PATH
    
    EMPTY_PATH --> COMBINE
    PREFIX_PATH --> COMBINE
    COMBINE --> RETURN
```
Sources: [cpp/json_schema_converter.cc:1425-1525]()

### Array Generation Cases

The generation logic has distinct code paths based on whether `prefix_items` is empty and whether additional items are allowed.

**Case 1: Empty prefix_items** (lines 1456-1491)

```ebnf
# Subcase 1a: No additional items allowed
"[" ws "]"

# Subcase 1b: min=0, max=0
"[" ws "]"

# Subcase 1c: min=0, max>0
# Example: min=0, max=2
("[" ws basic_integer (ws "," ws basic_integer)? ws "]") | ("[" ws "]")

# Subcase 1d: min>0
# Example: min=2, max=3
"[" ws basic_integer (ws "," ws basic_integer){1,2} ws "]"
```

**Case 2: Non-empty prefix_items, no additional** (lines 1501-1505)

```ebnf
# Example: prefix_items: [string, integer], items: false
"[" ws (basic_string ws "," ws basic_integer) ws "]"
```

**Case 3: Non-empty prefix_items with additional** (lines 1506-1524)

```ebnf
# Example: prefix_items: [string, integer], additional: boolean, min=3, max=4
"[" ws (basic_string ws "," ws basic_integer) 
    (ws "," ws basic_boolean){1,2} 
    ws "]"
```

**EBNFScriptCreator::Repeat Quantifier Generation:**

The `EBNFScriptCreator::Repeat(pattern, min, max)` method generates EBNF quantifiers at [cpp/json_schema_converter.cc:1072-1087]():
- `(pattern)*` when `min == 0 && max == -1`
- `(pattern)?` when `min == 0 && max == 1`
- `pattern` when `min == 1 && max == 1`
- `(pattern)+` when `min == 1 && max == -1`
- `(pattern){min,max}` when `max > 0`
- `(pattern){min,}` when `max == -1 && min > 1`
Sources: [cpp/json_schema_converter.cc:1425-1525](), [cpp/json_schema_converter.cc:1072-1087]()

---

## Object Schema Parsing

The `SchemaParser::ParseObject` method converts a JSON Schema object definition into an `ObjectSpec` structure, handling property definitions, requirements, and constraints.

### Object Parsing Flow

Title: "SchemaParser::ParseObject Logic Flow"
```mermaid
flowchart TB
    START["ParseObject(schema)"]
    INIT["Initialize ObjectSpec"]
    
    PROPS_CHECK{{"schema has<br/>properties?"}}
    PROPS_PARSE["Parse each property:<br/>- Preserve order from ordered_keys()<br/>- Store as Property{name, schema}"]
    
    REQ_CHECK{{"schema has<br/>required?"}}
    REQ_PARSE["Parse required array<br/>into required set"]
    
    PATTERN_CHECK{{"schema has<br/>patternProperties?"}}
    PATTERN_PARSE["Parse each pattern property:<br/>Store as PatternProperty{pattern, schema}"]
    
    PROPNAMES_CHECK{{"schema has<br/>propertyNames?"}}
    PROPNAMES_PARSE["Parse propertyNames schema<br/>Validate type is string"]
    
    ADDL_CHECK{{"schema has<br/>additionalProperties?"}}
    ADDL_BOOL{{"is boolean?"}}
    ADDL_FALSE["allow_additional_properties = false"]
    ADDL_SCHEMA["allow_additional_properties = true<br/>Parse additional_properties_schema"]
    ADDL_DEFAULT["Default based on strict_mode"]
    
    UNEVAL_CHECK{{"schema has<br/>unevaluatedProperties?"}}
    UNEVAL_PARSE["Parse unevaluated_properties_schema"]
    
    MINMAX["Parse minProperties, maxProperties"]
    
    VALIDATE["Validate constraints:<br/>- min &le; max<br/>- max &ge; required.size()<br/>- min compatible with properties"]
    
    RETURN["Return ObjectSpec"]
    
    START --> INIT
    INIT --> PROPS_CHECK
    PROPS_CHECK -->|Yes| PROPS_PARSE
    PROPS_CHECK -->|No| REQ_CHECK
    PROPS_PARSE --> REQ_CHECK
    
    REQ_CHECK -->|Yes| REQ_PARSE
    REQ_CHECK -->|No| PATTERN_CHECK
    REQ_PARSE --> PATTERN_CHECK
    
    PATTERN_CHECK -->|Yes| PATTERN_PARSE
    PATTERN_CHECK -->|No| PROPNAMES_CHECK
    PATTERN_PARSE --> PROPNAMES_CHECK
    
    PROPNAMES_CHECK -->|Yes| PROPNAMES_PARSE
    PROPNAMES_CHECK -->|No| ADDL_CHECK
    PROPNAMES_PARSE --> ADDL_CHECK
    
    ADDL_CHECK -->|Yes| ADDL_BOOL
    ADDL_CHECK -->|No| UNEVAL_CHECK
    
    ADDL_BOOL -->|false| ADDL_FALSE
    ADDL_BOOL -->|schema| ADDL_SCHEMA
    ADDL_FALSE --> UNEVAL_CHECK
    ADDL_SCHEMA --> UNEVAL_CHECK
    
    UNEVAL_CHECK -->|Yes| UNEVAL_PARSE
    UNEVAL_CHECK -->|No| MINMAX
    UNEVAL_PARSE --> MINMAX
    
    MINMAX --> VALIDATE
    VALIDATE --> RETURN
```
Sources: [cpp/json_schema_converter.cc:671-812]()

### Property Order Preservation

The parser uses `picojson::object::ordered_keys()` to preserve the property definition order from the JSON schema. This is critical for generating deterministic EBNF output and matching user expectations.

```cpp
// From cpp/json_schema_converter.cc:681-686
for (const auto& key : properties_obj.ordered_keys()) {
    auto prop_result = Parse(properties_obj.at(key), key);
    if (prop_result.IsErr()) return ResultErr(std::move(prop_result).UnwrapErr());
    spec.properties.push_back({key, std::move(prop_result).Unwrap()});
}
```
Sources: [cpp/json_schema_converter.cc:681-686]()

### Object Validation Logic

**Constraint Validation** (lines 787-810):

1. **min_properties ≤ max_properties**: Basic range validity
2. **max_properties ≥ required.size()**: Cannot require more properties than maximum allows
3. **Satisfiability check**: If no additional properties allowed and `min_properties` exceeds the number of defined properties, the schema is unsatisfiable
Sources: [cpp/json_schema_converter.cc:787-810]()

---

## Object EBNF Generation

The `JSONSchemaConverter::GenerateObject` method generates EBNF rules for objects. This is the most complex generation method due to property ordering, optional vs. required properties, and number constraints.

### Object Generation Strategy

Title: "Object Generation Structural Strategy"
```mermaid
graph TB
    subgraph "Property_Classification"
        PROPS["All Properties"]
        REQ["Required Properties"]
        OPT["Optional Properties"]
        PROPS --> REQ
        PROPS --> OPT
    end
    
    subgraph "Generation_Steps"
        PART1["Generate partial rules<br/>for property sequences"]
        PART2["Handle optional property<br/>combinations"]
        PART3["Apply min/max property<br/>constraints"]
        PART4["Add additional/unevaluated<br/>property handling"]
    end
    
    subgraph "Property_Types"
        NAMED["Named properties"]
        PATTERN["Pattern properties"]
        ADDITIONAL["Additional properties"]
        PROPNAMES["Property names constraint"]
    end
    
    REQ --> PART1
    OPT --> PART2
    PART1 --> PART3
    PART2 --> PART3
    PART3 --> PART4
    
    NAMED -.-> PART1
    PATTERN -.-> PART4
    ADDITIONAL -.-> PART4
    PROPNAMES -.-> PART4
```
Sources: [cpp/json_schema_converter.cc:1527-2079]()

### Property Sequence Generation

The core algorithm in `JSONSchemaConverter::GetPartialRuleForProperties` at [cpp/json_schema_converter.cc:1566-1673]() generates EBNF for a sequence of properties with complex logic for handling optional properties and required fields. This method is called by `GenerateObject` to construct the property ordering and optional combinations.

**Algorithm Overview:**

1. **Build property patterns**: Convert each property to EBNF pattern via `FormatProperty(name, value_rule, rule_name, idx)`
2. **Separate required vs optional**: Partition properties into two sets using `is_required` boolean array
3. **Generate partial rules**: Build backward from the last property, creating rules that handle all valid property combinations
4. **Inject additional properties**: Add patterns for additional/unevaluated properties between fixed properties using `GetPropertyWithNumberConstraints`

**GetPartialRuleForProperties Implementation Flow**

Title: "JSONSchemaConverter::GetPartialRuleForProperties Implementation Flow"
```mermaid
flowchart TB
    START["GetPartialRuleForProperties"]
    
    CHECK_MAX{{"max_properties == 0?"}}
    RETURN_EMPTY["return empty string"]
    
    GET_SEPS["NextSeparator() calls:<br/>first_sep<br/>mid_sep<br/>last_sep"]
    
    BUILD_PATTERNS["Build prop_patterns[]:<br/>for each property<br/>FormatProperty(name, value_rule)"]
    
    CLASSIFY["Build is_required[] array:<br/>check if name in required set"]
    
    GEN_LAST["Generate last rule_names[n-1]:<br/>Handle additional properties"]
    
    LOOP_START["For i = n-2 down to 0"]
    LOOP_CHECK{{"i >= 0?"}}
    
    BUILD_RULE["Build rule_names[i]:<br/>Required: fixed pattern<br/>Optional: Or(with_prop, without_prop)"]
    
    ADD_ADDITIONAL{{"Has additional<br/>properties?"}}
    INJECT_ADDITIONAL["GetPropertyWithNumberConstraints<br/>Inject additional property pattern"]
    
    COMBINE["Combine with separators:<br/>mid_sep + prop_patterns[i]<br/>+ continuation"]
    
    FINISH["Return rule_names[0]"]
    
    START --> CHECK_MAX
    CHECK_MAX -->|Yes| RETURN_EMPTY
    CHECK_MAX -->|No| GET_SEPS
    GET_SEPS --> BUILD_PATTERNS
    BUILD_PATTERNS --> CLASSIFY
    CLASSIFY --> GEN_LAST
    GEN_LAST --> LOOP_START
    LOOP_START --> LOOP_CHECK
    LOOP_CHECK -->|Yes| BUILD_RULE
    BUILD_RULE --> ADD_ADDITIONAL
    ADD_ADDITIONAL -->|Yes| INJECT_ADDITIONAL
    ADD_ADDITIONAL -->|No| COMBINE
    INJECT_ADDITIONAL --> COMBINE
    COMBINE --> LOOP_START
    LOOP_CHECK -->|No| FINISH
```
Sources: [cpp/json_schema_converter.cc:1566-1673]()

**Example: Property Combination Logic**

For schema with properties `{"a": int, "b": string, "c": bool}` where `a` and `c` are required:

```ebnf
# Generated partial rules (working backward)
root_part_2 ::= ""
root_part_1 ::= (", " "\"c\"" ":" basic_boolean root_part_2)
root_part_0 ::= (", " "\"b\"" ":" basic_string root_part_1) | root_part_1

# Root rule
root ::= "{" ws (("\"a\"" ":" basic_integer root_part_0)) ws "}"
```
Sources: [cpp/json_schema_converter.cc:1527-1673]()

---

## Property Number Constraints

When `minProperties` or `maxProperties` are specified, the generator must ensure the produced EBNF enforces these constraints while respecting required properties.

### Number Constraint Handling

The `JSONSchemaConverter::GetPropertyWithNumberConstraints` method at [cpp/json_schema_converter.cc:1546-1564]() generates EBNF repetition patterns that enforce property counts. This is used to ensure `minProperties` and `maxProperties` constraints are satisfied.

**Method Signature:**

```cpp
std::string GetPropertyWithNumberConstraints(
    const std::string& pattern,          // Property pattern to repeat
    int min_properties,                  // Global min constraint
    int max_properties,                  // Global max constraint (-1 = unlimited)
    int already_repeated_times = 0       // Properties already generated
);
```

**Implementation Logic:**

1. **Early return** (line 1549-1551): If `max_properties != -1 && max_properties == already_repeated_times`, return `""`
2. **Calculate effective range** (lines 1552-1553):
   - `lower = max(0, min_properties - already_repeated_times)`
   - `upper = max_properties == -1 ? -1 : max(0, max_properties - already_repeated_times)`
3. **Generate quantifier** (lines 1554-1563):
   - Uses `EBNFScriptCreator::Repeat` to produce `*`, `?`, `+`, or `{min,max}`.
Sources: [cpp/json_schema_converter.cc:1546-1564]()

### Constraint Application Strategy

Title: "Mapping Constraints to EBNF Repetition Patterns"
```mermaid
graph TB
    subgraph "Known_Properties"
        REQUIRED["Required: R properties"]
        OPTIONAL["Optional: O properties"]
        TOTAL["Total defined: R + O"]
    end
    
    subgraph "Constraints"
        MIN["minProperties: M"]
        MAX["maxProperties: N"]
    end
    
    subgraph "Additional_Properties"
        PATTERN["Pattern properties"]
        ADDL["Additional properties"]
        UNEVAL["Unevaluated properties"]
    end
    
    subgraph "Generation_Logic"
        CHECK1{{"N < R?"}}
        ERROR1["ERROR:<br/>Unsatisfiable"]
        
        CHECK2{{"M > R + O?"}}
        ERROR2["ERROR:<br/>Need additional"]
        
        FIXED["Generate fixed<br/>required properties"]
        OPTIONAL_GEN["Generate optional<br/>combinations"]
        ADDL_GEN["Generate additional<br/>with repetition {lower,upper}"]
    end
    
    REQUIRED --> CHECK1
    MIN --> CHECK1
    MAX --> CHECK1
    CHECK1 -->|Yes| ERROR1
    CHECK1 -->|No| CHECK2
    
    TOTAL --> CHECK2
    MIN --> CHECK2
    CHECK2 -->|Yes && no additional| ERROR2
    CHECK2 -->|No| FIXED
    
    REQUIRED --> FIXED
    OPTIONAL --> OPTIONAL_GEN
    FIXED --> OPTIONAL_GEN
    OPTIONAL_GEN --> ADDL_GEN
    
    PATTERN --> ADDL_GEN
    ADDL --> ADDL_GEN
    UNEVAL --> ADDL_GEN
    MIN --> ADDL_GEN
    MAX --> ADDL_GEN
```
Sources: [cpp/json_schema_converter.cc:1546-1564]()

---

## Pattern Properties and Property Names

### Pattern Properties

Pattern properties allow schemas to validate keys matching regex patterns. The parsing occurs at [cpp/json_schema_converter.cc:697-709]() and generation at [cpp/json_schema_converter.cc:1895-2079]().

**Pattern Property Processing Flow:**

1. Parse pattern property schema (line 705): `Parse(pattern_props.at(key), "pattern_prop")`
2. Store as `PatternProperty{pattern, schema}` in `ObjectSpec::pattern_properties`
3. During generation, convert pattern using `RegexToEBNF(pattern)` 
4. Combine with value: `FormatOtherProperty(key_pattern, value_rule, rule_name, suffix)`
5. Multiple pattern properties create an OR choice for additional keys

Title: "Pattern Property Processing Architecture"
```mermaid
graph TB
    subgraph "Pattern_Property_Flow"
        PARSE["SchemaParser::ParseObject"]
        STORE["ObjectSpec::pattern_properties<br/>vector&lt;PatternProperty&gt;"]
        GENERATE["JSONSchemaConverter::GenerateObject"]
        REGEX["RegexToEBNF(pattern)<br/>convert pattern to EBNF"]
        FORMAT["FormatOtherProperty<br/>key_pattern : value_rule"]
        COMBINE["Combine with OR<br/>multiple patterns"]
    end
    
    PARSE --> STORE
    STORE --> GENERATE
    GENERATE --> REGEX
    REGEX --> FORMAT
    FORMAT --> COMBINE
```
Sources: [cpp/json_schema_converter.cc:697-709](), [cpp/json_schema_converter.cc:1895-2079]()

### Property Names

The `propertyNames` schema at [cpp/json_schema_converter.cc:711-728]() validates that all property keys (not just additional ones) match a constraint. This is converted to a string schema and used as the key pattern for additional properties.

**propertyNames Processing:**

```cpp
// Parsing phase (line 711-728)
if (schema.count("propertyNames")) {
    // Validate type constraint
    if (property_names_obj.count("type") && 
        property_names_obj.at("type").get<std::string>() != "string") {
        return ResultErr("propertyNames must validate string");
    }
    // Parse with default type "string"
    auto prop_names_result = Parse(
        schema.at("propertyNames"), 
        "property_name", 
        "string"  // default_type parameter
    );
    spec.property_names = std::move(prop_names_result).Unwrap();
}
```
Sources: [cpp/json_schema_converter.cc:711-728]()

---

## Extended Format: XML Tool Calling

XGrammar supports extended formats like XML tool calling (e.g., Qwen style) via `XMLToolCallingConverter` [cpp/json_schema_converter_ext.h:24-93](). This subclass overrides property and object generation to wrap keys and values in XML tags.

**XML Generation Logic:**
- **Root Level**: Uses XML tags like `<parameter=name>value</parameter>` [cpp/json_schema_converter_ext.cc:22-31]().
- **Nested Levels**: Reverts to standard JSON format for objects/arrays inside parameters [cpp/json_schema_converter_ext.cc:109-114]().
- **TagDispatch**: Uses `TagDispatch` for strings to handle exclusions like `</parameter>` [cpp/json_schema_converter_ext.cc:62-70]().
Sources: [cpp/json_schema_converter_ext.h:24-93](), [cpp/json_schema_converter_ext.cc:22-31](), [cpp/json_schema_converter_ext.cc:62-70](), [cpp/json_schema_converter_ext.cc:109-114]()

---

## Complete Object Generation Example

**Schema:**
```json
{
  "type": "object",
  "properties": {
    "name": {"type": "string"},
    "age": {"type": "integer"},
    "email": {"type": "string"}
  },
  "required": ["name", "age"],
  "minProperties": 2,
  "maxProperties": 4,
  "additionalProperties": {"type": "boolean"}
}
```

**Generated EBNF Structure (Conceptual):**

```ebnf
root_prop_0 ::= basic_string        # name value
root_prop_1 ::= basic_integer       # age value  
root_prop_2 ::= basic_string        # email value
root_addl ::= basic_boolean         # additional property value

# Partial rules (working backward from end)
root_part_2 ::= (", " basic_string ":" root_addl){0,2}
root_part_1 ::= (", " "\"email\"" ":" root_prop_2 root_part_2) | root_part_2
root_part_0 ::= ", " "\"age\"" ":" root_prop_1 root_part_1

# Root: must start with required "name", then required "age", then optional email and additional
root ::= "{" ws (("\"name\"" ":" root_prop_0 root_part_0)) ws "}"
```
Sources: [cpp/json_schema_converter.cc:1527-2079](), [tests/python/test_json_schema_converter.py:1165-1421]()

---

# Page: Formatting and Whitespace Control

# Formatting and Whitespace Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/json_schema_converter.cc](cpp/json_schema_converter.cc)
- [cpp/json_schema_converter.h](cpp/json_schema_converter.h)
- [tests/python/test_json_schema_converter.py](tests/python/test_json_schema_converter.py)

</details>



## Purpose and Scope

This document explains how XGrammar's JSON Schema converter controls whitespace and formatting in generated EBNF grammars. The formatting system determines whether JSON output must follow strict indentation rules or can have flexible whitespace, and how separators (commas, colons, newlines) are handled during grammar generation.

For the broader JSON Schema converter architecture, see [5.1](). For details on how these formatting rules apply to objects and arrays specifically, see [5.3]().

Sources: `[cpp/json_schema_converter.h:1-5]`, `[cpp/json_schema_converter.cc:3-5]`

## Overview

The formatting system provides fine-grained control over whitespace in generated JSON, balancing three competing needs:
- **Strict formatting**: Requiring exact indentation for human-readable output.
- **Flexible formatting**: Allowing any whitespace for robustness against LLM variations.
- **Bounded flexibility**: Limiting whitespace to prevent excessive generation or "hallucinated" spacing.

The system is built around two main components: parameter configuration and the `IndentManager` class that translates parameters into EBNF patterns.

Sources: `[cpp/json_schema_converter.h:238-265]`, `[cpp/json_schema_converter.cc:42-121]`

## Configuration Parameters

The JSON Schema converter (and the high-level `Grammar.from_json_schema` API) accepts parameters that control formatting behavior. These parameters are passed from the Python API to the C++ core.

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `any_whitespace` | `bool` | `true` | Allow any amount/type of whitespace between elements. |
| `indent` | `std::optional<int>` | `None` | Number of spaces per indentation level; `None` means single-line output. |
| `separators` | `std::optional<tuple>` | `None` | Comma and colon separators; defaults to `(",", ": ")` with indent or `(", ", ": ")` without. |
| `strict_mode` | `bool` | `true` | If true, strictly follows the schema. |
| `max_whitespace_cnt` | `std::optional<int>` | `None` | Maximum whitespace characters when `any_whitespace` is true; `None` means unlimited. |

### Parameter Interactions

The logic for determining the formatting mode is primarily handled in the `JSONSchemaConverter` constructor `[cpp/json_schema_converter.cc:586-623]()`.

Title: Formatting Mode Selection Logic
```mermaid
graph TD
    Input["JSONSchemaConverterParameters"]
    
    AnyWS{"any_whitespace_true"}
    HasIndent{"indent_not_nullopt"}
    HasMaxWS{"max_whitespace_cnt_not_nullopt"}
    
    StrictMode["StrictIndentationMode"]
    FlexUnbounded["FlexibleUnboundedMode"]
    FlexBounded["FlexibleBoundedMode"]
    OneLine["SingleLineMode"]
    
    Input --> AnyWS
    AnyWS -->|No| HasIndent
    AnyWS -->|Yes| HasMaxWS
    
    HasIndent -->|Yes| StrictMode
    HasIndent -->|No| OneLine
    
    HasMaxWS -->|No| FlexUnbounded
    HasMaxWS -->|Yes| FlexBounded
```

Sources: `[cpp/json_schema_converter.cc:586-623]`, `[cpp/json_schema_converter.h:238-262]`, `[tests/python/test_json_schema_converter.py:44-58]`

## IndentManager Class

The `IndentManager` class manages indentation state and generates separator strings for the EBNF grammar. It is defined in `cpp/json_schema_converter.h` `[238-265]` and implemented in `cpp/json_schema_converter.cc` `[42-121]`.

### Class Structure

Title: IndentManager and JSONSchemaConverter Relationship
```mermaid
classDiagram
    class IndentManager {
        -bool any_whitespace_
        -bool enable_newline_
        -int64_t indent_
        -string separator_
        -int64_t total_indent_
        -vector~bool~ is_first_
        -optional~int~ max_whitespace_cnt_
        
        +IndentManager(indent, separator, any_whitespace, max_whitespace_cnt)
        +StartIndent()
        +EndIndent()
        +StartSeparator() string
        +MiddleSeparator() string
        +EndSeparator() string
        +EmptySeparator() string
        +NextSeparator(is_end) string
    }
    
    class JSONSchemaConverter {
        -optional~IndentManager~ indent_manager_
        -string colon_pattern_
        -bool any_whitespace_
        -optional~int~ max_whitespace_cnt_
        
        +JSONSchemaConverter(indent, separators, any_whitespace, max_whitespace_cnt)
        +Convert(spec) string
    }
    
    JSONSchemaConverter --> IndentManager : "uses for structural spacing"
```

Sources: `[cpp/json_schema_converter.h:238-273]`, `[cpp/json_schema_converter.cc:42-121]`

### State Management

The `IndentManager` maintains a stack-based indentation state to handle nested objects and arrays:

- **`total_indent_`**: Current total indentation level (in spaces) `[cpp/json_schema_converter.h:263]()`.
- **`is_first_`**: A `std::vector<bool>` acting as a stack tracking whether we're at the first element in each nesting level `[cpp/json_schema_converter.h:264]()`.
- **`indent_`**: Number of spaces to add per level `[cpp/json_schema_converter.h:261]()`.

When entering a nested structure, the converter calls `StartIndent()` `[cpp/json_schema_converter.cc:62-67]()`, which increases `total_indent_`. When exiting, `EndIndent()` `[cpp/json_schema_converter.cc:69-72]()` reverses it.

Sources: `[cpp/json_schema_converter.cc:62-72]`, `[cpp/json_schema_converter.h:250-265]`

## Separator Generation

The `IndentManager` generates separator strings that are inserted into the EBNF grammar. Each separator type corresponds to a different position in the JSON structure.

### Separator Types

Title: JSON Array Structural Separators
```mermaid
graph LR
    subgraph JSON_Array_Example
        A["["] --> B["StartSeparator_newline_indent"]
        B --> C["element1"]
        C --> D["MiddleSeparator_comma_newline"]
        D --> E["element2"]
        E --> F["EndSeparator_newline"]
        F --> G["]"]
    end
```

| Method | Purpose | Strict Mode Example | Flexible Mode Pattern |
|--------|---------|---------------------|----------------------|
| `StartSeparator()` | Before first element | `"\n  "` (with indent=2) | `[ \n\t]*` or `[ \n\t]{0,N}` |
| `MiddleSeparator()` | Between elements | `",\n  "` | `[ \n\t]* "," [ \n\t]*` |
| `EndSeparator()` | After last element | `"\n"` | `[ \n\t]*` |
| `EmptySeparator()` | Empty containers | `""` | `[ \n\t]*` |

Sources: `[cpp/json_schema_converter.cc:74-110]`

### Implementation Details

#### Strict Indentation Mode
When `any_whitespace = false` and `indent` is set, separators include exact whitespace strings `[cpp/json_schema_converter.cc:74-85]`:
```cpp
// From IndentManager::StartSeparator()
if (enable_newline_) {
    return "\"\\n" + std::string(total_indent_, ' ') + "\"";
}
```

#### Flexible Mode
When `any_whitespace = true`, separators become EBNF character classes `[cpp/json_schema_converter.cc:74-85]`:
```cpp
// From IndentManager::StartSeparator()
if (any_whitespace_) {
    return max_whitespace_cnt_.has_value() 
        ? "[ \\n\\t]{0," + std::to_string(*max_whitespace_cnt_) + "}" 
        : "[ \\n\\t]*";
}
```

Sources: `[cpp/json_schema_converter.cc:74-85]`, `[cpp/json_schema_converter.cc:87-101]`

## Whitespace Patterns in EBNF Grammar

The formatting parameters affect how whitespace is encoded throughout the generated EBNF grammar via the `kWhiteSpace` constant and `colon_pattern_`.

### Colon Pattern
The colon separator between object keys and values receives special handling in the `JSONSchemaConverter` constructor `[cpp/json_schema_converter.cc:609-620]`:

```cpp
// Flexible mode (any_whitespace = true, unbounded)
colon_pattern_ = kWhiteSpace + " \":\" " + kWhiteSpace;

// Strict mode (any_whitespace = false)
colon_pattern_ = "\"" + separators->second + "\"";
```

Sources: `[cpp/json_schema_converter.cc:609-620]`

### String Lookahead Pattern
For string validation, a special lookahead pattern ensures strings end properly with separators. The `whitespace_part` uses the same bounded/unbounded pattern logic `[cpp/json_schema_converter.cc:701-715]`:

```cpp
// From AddJSONHelperRules
std::string whitespace_part =
    !max_whitespace_cnt_.has_value()
        ? "[ \\n\\t]*"
        : "[ \\n\\t]{0," + std::to_string(max_whitespace_cnt_.value()) + "}";

ebnf_script_creator_.AddRule(
    kBasicStringSub,
    "(\"\\\"\" | [^\\0-\\x1f\\\"\\\\\\r\\n] " + kBasicStringSub + 
    " | \"\\\\\" " + kBasicEscape + " " + kBasicStringSub + 
    ") (= " + whitespace_part + " [,}\\]:])"
);
```

Sources: `[cpp/json_schema_converter.cc:701-715]`

## Usage Examples

### Example: Array with Indentation
Consider a schema with `indent=2`, `any_whitespace=False`. The `IndentManager` generates exact strings as shown in the tests:

```python
# From test_indent() in tests/python/test_json_schema_converter.py
ebnf_grammar = r"""...
root_prop_0 ::= (("[" "\n    " basic_string (",\n    " basic_string)* "\n  " "]") | ("[" "" "]"))
...
"""
```

### Example: Flexible Whitespace
With `any_whitespace=True`, the grammar allows arbitrary spacing between JSON tokens using the `[ \n\t]*` pattern:

```python
# From basic_json_rules_ebnf in tests/python/test_json_schema_converter.py
basic_array ::= (("[" [ \n\t]* basic_any ([ \n\t]* "," [ \n\t]* basic_any)* [ \n\t]* "]") | ("[" [ \n\t]* "]"))
```

Sources: `[tests/python/test_json_schema_converter.py:19-29]`, `[tests/python/test_json_schema_converter.py:150-157]`

## Integration with XML Formats

When using XML formats (e.g., `JSONFormat::kQwenXML`), the `XMLToolCallingConverter` overrides structural methods to use specific XML tags while maintaining formatting control. It uses `TagDispatch` for XML strings to exclude specific end tags `[cpp/json_schema_converter_ext.cc:62-70]`.

```cpp
// From XMLToolCallingConverter::AddBasicRules
ebnf_script_creator_.AddRule(
    kXMLString,
    "TagDispatch("
    "loop_after_dispatch=false,"
    "excludes=(\"" + xml_wrapper_.parameter_suffix + "\")"
    ")"
);
```

The `XMLToolCallingConverter` also manages `nested_object_level_` to distinguish between the XML-formatted root object and JSON-formatted inner values `[cpp/json_schema_converter_ext.cc:42-53]`.

Sources: `[cpp/json_schema_converter_ext.cc:42-70]`, `[cpp/json_schema_converter_ext.h:76-93]`

---

# Page: String Formats and Numeric Ranges

# String Formats and Numeric Ranges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/fsm_builder.cc](cpp/fsm_builder.cc)
- [cpp/fsm_builder.h](cpp/fsm_builder.h)
- [cpp/json_schema_converter.cc](cpp/json_schema_converter.cc)
- [cpp/json_schema_converter.h](cpp/json_schema_converter.h)
- [tests/cpp/test_fsm_builder.cc](tests/cpp/test_fsm_builder.cc)
- [tests/python/test_grammar_regex_macro.py](tests/python/test_grammar_regex_macro.py)
- [tests/python/test_json_schema_converter.py](tests/python/test_json_schema_converter.py)

</details>



This page documents how the JSON Schema converter handles string format validation and numeric range constraints. These features enable precise validation of string patterns (email, UUID, etc.) and bounded numeric values in generated grammars.

For overall JSON Schema conversion architecture, see [Converter Architecture](./5.1). For object and array processing, see [Object and Array Schema Processing](./5.3).

## Overview

The JSON Schema converter supports two key validation mechanisms:

1.  **String Formats**: Converting JSON Schema `format` keywords into regex patterns for email addresses, URLs, UUIDs, date-time strings, and other standardized formats.
2.  **Numeric Ranges**: Transforming numeric constraints (`minimum`, `maximum`, `exclusiveMinimum`, `exclusiveMaximum`) into efficient regex patterns that accept only values within the specified range.

Both mechanisms operate during the schema parsing phase, producing `SchemaSpec` intermediate representations that are later converted to EBNF grammar rules.

Sources: [cpp/json_schema_converter.h:32-62](), [cpp/json_schema_converter.cc:378-539]()

---

## String Format Specifications

### StringSpec Structure

The `StringSpec` struct stores all string validation constraints extracted from the JSON schema.

**Diagram: Natural Language to Code Entity: String Specification Pipeline**
```mermaid
classDiagram
    class StringSpec {
        +optional~string~ pattern
        +optional~string~ format
        +int min_length
        +int max_length
        +ToString() string
    }
    
    class SchemaParser {
        +ParseString(schema) Result~StringSpec~
    }
    
    class JSONSchemaConverter {
        +GenerateString(spec, rule_name) string
        -JSONFormatToRegexPattern(format) optional~string~
    }
    
    SchemaParser --> StringSpec : "creates"
    JSONSchemaConverter --> StringSpec : "consumes"
```
Sources: [cpp/json_schema_converter.h:55-62](), [cpp/json_schema_converter.cc:57-62]()

**String Format Fields**:
*   `pattern`: Custom regex pattern from the `pattern` keyword [cpp/json_schema_converter.h:56-56]().
*   `format`: Standard format keyword (e.g., `email`, `ipv4`) [cpp/json_schema_converter.h:57-57]().
*   `min_length`: Minimum string length (default: 0) [cpp/json_schema_converter.h:58-58]().
*   `max_length`: Maximum string length (-1 means no limit) [cpp/json_schema_converter.h:59-59]().

Sources: [cpp/json_schema_converter.h:55-62](), [cpp/json_schema_converter.cc:57-62]()

---

### Parsing String Constraints

The schema parser extracts constraints from the JSON object via internal parsing routines. It validates that `minLength` and `maxLength` are non-negative integers and that `minLength <= maxLength` if both are present.

**Diagram: String Parsing Flow**
```mermaid
flowchart TD
    SchemaParser_ParseString["SchemaParser::ParseString"] --> CheckFormat["Check format"]
    CheckFormat --> CheckPattern["Check pattern"]
    CheckPattern --> CheckMinLen["Check minLength"]
    CheckMinLen --> CheckMaxLen["Check maxLength"]
    CheckMaxLen --> Validate["Validate min_length <= max_length"]
    Validate -->|Valid| Return["Return StringSpec"]
    Validate -->|Invalid| Error["Return kUnsatisfiableSchema"]
    
    CheckFormat -->|Present| StoreFormat["spec.format = value"]
    CheckPattern -->|Present| StorePattern["spec.pattern = value"]
    CheckMinLen -->|Present| StoreMinLen["spec.min_length = value"]
    CheckMaxLen -->|Present| StoreMaxLen["spec.max_length = value"]
```
Sources: [cpp/json_schema_converter.cc:511-539]()

---

### Format-to-Regex Mapping

The internal helper maps standard JSON Schema formats to complex regex strings.

| Format | Pattern Source / Standard | Implementation Detail |
| :--- | :--- | :--- |
| `email` | RFC 5321 | Comprehensive pattern for local and domain parts [cpp/json_schema_converter.cc:2673-2708]() |
| `uri` | RFC 3986 | Handles scheme, authority, path, query, and fragment [cpp/json_schema_converter.cc:2721-2748]() |
| `uuid` | RFC 4122 | Matches `8-4-4-4-12` hex digit structure [cpp/json_schema_converter.cc:2750-2752]() |
| `date-time` | ISO 8601 | Matches `YYYY-MM-DDTHH:MM:SS` with optional offset [cpp/json_schema_converter.cc:2754-2775]() |
| `ipv4` | Dotted Decimal | Matches four octets (0-255) [cpp/json_schema_converter.cc:2813-2824]() |
| `ipv6` | RFC 4291 | Matches various IPv6 hex/compressed forms [cpp/json_schema_converter.cc:2826-2894]() |

Sources: [cpp/json_schema_converter.cc:2673-2956]()

---

### String EBNF Generation

`JSONSchemaConverter::GenerateString` transforms the `StringSpec` into EBNF. If a `format` or `pattern` is present, it uses that regex; otherwise, it defaults to the `basic_string` rule [cpp/json_schema_converter.cc:2532-2596]().

In the extended `XMLToolCallingConverter`, strings are often wrapped in `TagDispatch` to handle XML parameter suffixes [cpp/json_schema_converter_ext.cc:62-70](). Specifically, `XMLToolCallingConverter::GenerateString` checks `nested_object_level_` to decide whether to use `TagDispatch` (for top-level XML parameters) or standard JSON string rules (for nested objects) [cpp/json_schema_converter_ext.cc:119-155]().

Sources: [cpp/json_schema_converter.cc:2532-2596](), [cpp/json_schema_converter_ext.cc:62-70](), [cpp/json_schema_converter_ext.cc:119-155](), [cpp/regex_converter.h:21]()

---

## Numeric Range Specifications

### Integer and Number Specs

Numeric constraints are split into `IntegerSpec` (64-bit signed integers) and `NumberSpec` (double-precision floats).

**Diagram: Natural Language to Code Entity: Numeric Range Specifications**
```mermaid
classDiagram
    class IntegerSpec {
        +optional~int64_t~ minimum
        +optional~int64_t~ maximum
        +optional~int64_t~ exclusive_minimum
        +optional~int64_t~ exclusive_maximum
        +optional~int64_t~ multiple_of
        +ToString() string
    }
    
    class NumberSpec {
        +optional~double~ minimum
        +optional~double~ maximum
        +optional~double~ exclusive_minimum
        +optional~double~ exclusive_maximum
        +ToString() string
    }
    
    class SchemaParser {
        +ParseInteger(schema) Result
        +ParseNumber(schema) Result
    }
    
    SchemaParser --> IntegerSpec : "Populates"
    SchemaParser --> NumberSpec : "Populates"
```
Sources: [cpp/json_schema_converter.h:36-53]()

---

### Parsing Integer Constraints

`SchemaParser::ParseInteger` performs strict validation on bounds. It ensures values fit within `int64_t` range and handles precision issues when the input is a JSON double.

**Key Logic**:
*   **Exclusive Bounds**: Converted to inclusive by adding/subtracting 1 (e.g., `exclusiveMinimum: 5` becomes `effective_min: 6`) [cpp/json_schema_converter.cc:427-434]().
*   **Precision Checks**: Rejects doubles near the 64-bit integer limits that cannot be represented exactly [cpp/json_schema_converter.cc:315-322]().
*   **MultipleOf**: Validates that `multipleOf` is within safe bounds (`kIntegerMultipleOfMax = 1024`) to prevent state explosion in the generated DFA [cpp/json_schema_converter.cc:156-156](), [cpp/json_schema_converter.cc:435-442]().
*   **Unsatisfiability**: Returns `kUnsatisfiableSchema` if `effective_min > effective_max` [cpp/json_schema_converter.cc:454-457]().

Sources: [cpp/json_schema_converter.cc:378-461](), [cpp/json_schema_converter.cc:152-163]()

---

## Range Regex Generation

### Integer Range Regex Algorithm

The `GenerateRangeRegex` function converts a numeric range `[start, end]` into a regex string. It splits the range into negative, zero, and positive parts to handle signs correctly [cpp/json_schema_converter.cc:1235-1351]().

**Diagram: Range Regex Generation Flow**
```mermaid
flowchart TD
    GenerateRangeRegex["GenerateRangeRegex(start, end)"] --> Split["Split into Neg, Zero, Pos"]
    Split --> Neg["Handle Negative: Recurse on abs(range), prepend '-'"]
    Split --> Zero["Handle Zero: Add '0' if in range"]
    Split --> Pos["Handle Positive: GenerateSubRangeRegex"]
    
    Neg --> Combine["Combine with '|'"]
    Zero --> Combine
    Pos --> Combine
    Combine --> Return["Final Regex"]
```
Sources: [cpp/json_schema_converter.cc:1235-1351]()

### Sub-Range Pattern Generation

For positive ranges, `GenerateSubRangeRegex` optimizes the pattern by grouping numbers with the same digit count and common prefixes.

*   **Digit Count Splitting**: A range like `[5, 120]` is split into `[5, 9]`, `[10, 99]`, and `[100, 120]` [cpp/json_schema_converter.cc:1545-1563]().
*   **Common Prefix Extraction**: For `[120, 129]`, it extracts `"12"` and generates `[0-9]` for the last digit [cpp/json_schema_converter.cc:1578-1588]().

Sources: [cpp/json_schema_converter.cc:1535-1625]()

---

### Float Range Regex Algorithm

`GenerateFloatRangeRegex` generates patterns for `NumberSpec`. It handles the integer part, the decimal point, and fractional digits. By default, it uses a precision of 6 digits to generate the fractional pattern [cpp/json_schema_converter.cc:1353-1446]().

Sources: [cpp/json_schema_converter.cc:1353-1446](), [cpp/json_schema_converter.cc:2508-2508]()

---

## EBNF Rule Generation

### Integer EBNF

`JSONSchemaConverter::GenerateInteger` calculates the final `effective_min` and `effective_max` by intersecting all provided constraints. If the range is valid, it calls `GenerateRangeRegex` and adds the resulting pattern as a new EBNF rule via `ebnf_script_creator_.AddRule` [cpp/json_schema_converter.cc:2403-2482]().

Sources: [cpp/json_schema_converter.cc:2403-2482]()

### Number EBNF

Similarly, `JSONSchemaConverter::GenerateNumber` calculates effective floating-point bounds. It uses `GenerateFloatRangeRegex` to create a pattern that supports standard notation and scientific notation [cpp/json_schema_converter.cc:2484-2530]().

Sources: [cpp/json_schema_converter.cc:2484-2530]()

---

## Testing and Validation

XGrammar includes extensive Python tests to verify that generated EBNF correctly accepts values within ranges and rejects those outside.

*   **Range Tests**: Validates integer ranges (including `INT64_MAX` boundaries) and float ranges with scientific notation. Testing utilities like `_generate_range_regex` and `_generate_float_regex` are used to verify the regex generation logic directly [tests/python/test_json_schema_converter.py:13-14]().
*   **Regex Macro Tests**: Verifies that the `Regex` macro in EBNF correctly handles constraints like `json_string=true`, which excludes unescaped quotes and backslashes from the matched string.
*   **Pydantic Integration**: Tests constraints defined via Pydantic `Field(ge=..., le=...)` and other numeric validators [tests/python/test_json_schema_converter.py:8-10]().
*   **Validation Logic**: The `check_schema_with_instance` function ensures that generated grammars correctly accept or reject JSON instances based on schema constraints [tests/python/test_json_schema_converter.py:67-94]().

Sources: [tests/python/test_json_schema_converter.py:1-136](), [tests/python/test_json_schema_converter.py:44-94]()

---

# Page: Structural Tags Deep Dive

# Structural Tags Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/structural_tag.cc](cpp/structural_tag.cc)
- [tests/python/test_structural_tag_converter.py](tests/python/test_structural_tag_converter.py)

</details>



## Purpose and Scope

This document provides a technical exploration of the **Structural Tag** system in XGrammar. Structural tags are XGrammar's most advanced feature, providing a JSON-configurable framework for dynamic grammar generation. Unlike static EBNF, structural tags allow for flexible, context-output formats that can mix free-form text with strictly constrained structures like tool calls and reasoning blocks [tests/python/test_structural_tag_converter.py:1-14]().

The system is designed to be:
*   **Flexible**: Supports complex nested structures including reasoning tags and parallel tool calling [tests/python/test_structural_tag_converter.py:152-184]().
*   **Dynamic**: Dispatches to specific grammars only when pre-set string or token triggers are encountered [cpp/structural_tag.cc:80-139]().
*   **Model-Agnostic**: Provides built-in support for various model families through standardized format generators.

Sources: [tests/python/test_structural_tag_converter.py:1-14](), [cpp/structural_tag.cc:80-139]()

## System Architecture

The Structural Tag system operates as a high-level abstraction layer over the core EBNF engine. It follows a multi-phase transformation pipeline to turn a JSON-based `Format` specification into a compiled `Grammar` object.

### Structural Tag Transformation Pipeline

Title: "Structural Tag Transformation Pipeline"
```mermaid
graph TB
    subgraph "InputSpace"
        [ST]"StructuralTagObject/JSON"
        [BT]"get_model_structural_tag"
    end

    subgraph "AnalysisAndResolution"
        [STR]"xgrammar::StructuralTagTokenResolver"
        [STA]"xgrammar::StructuralTagAnalyzer"
    end

    subgraph "Conversion"
        [STGC]"xgrammar::StructuralTagGrammarConverter"
        [GB]"xgrammar::GrammarBuilder"
    end

    subgraph "CodeEntitySpace"
        [G]"xgrammar::Grammar"
        [TD]"TagDispatchExpression"
    end

    ST --> STR
    BT --> STR
    STR -- "ResolveTokenIDs" --> STA
    STA -- "PropagateEndConditions" --> STGC
    STGC -- "VisitFormats" --> GB
    GB -- "BuildEBNFAST" --> G
    STGC -- "InjectSpecialOp" --> TD
```

**Pipeline Phases:**
1.  **Token Resolution**: `StructuralTagTokenResolver` converts human-readable token strings or integer IDs into the internal vocabulary mapping used by `TokenizerInfo`.
2.  **Structural Analysis**: `StructuralTagAnalyzer` performs a recursive pass to detect "unlimited" formats (like `any_text`) and automatically propagates "end conditions" from parent tags to child content.
3.  **Grammar Conversion**: `StructuralTagGrammarConverter` visits the format hierarchy and generates EBNF rules, utilizing the `TagDispatch` construct for efficient trigger-based switching [cpp/structural_tag.cc:80-139]().

Sources: [cpp/structural_tag.cc:80-196]()

## Format Type Hierarchy

The system defines a rich hierarchy of `Format` types, categorized into basic atomic units and combinatorial structures. These are implemented as a `std::variant` in C++ and Pydantic models in Python [tests/python/test_structural_tag_converter.py:1-12]().

| Category | Type | Code Reference | Purpose |
| :--- | :--- | :--- | :--- |
| **Atomic** | `ConstStringFormat` | [cpp/structural_tag.cc:87-92]() | Matches a literal string exactly. |
| | `JSONSchemaFormat` | [cpp/structural_tag.cc:94-111]() | Generates EBNF from a JSON Schema with XML style support. |
| | `AnyTextFormat` | [cpp/structural_tag.cc:127-139]() | Matches arbitrary text with exclusions. |
| | `TokenFormat` | [cpp/structural_tag.cc:187-196]() | Matches a specific token ID or string. |
| | `RegexFormat` | [cpp/structural_tag.cc:120-125]() | Matches a regular expression pattern. |
| **Composite** | `SequenceFormat` | [cpp/structural_tag.cc:147-152]() | Ordered list of formats. |
| | `OrFormat` | [cpp/structural_tag.cc:154-159]() | Choice between multiple formats. |
| | `TagFormat` | [cpp/structural_tag.cc:161-185]() | Wraps content in `begin` and `end` tags. |
| **Dynamic** | `TriggeredTagsFormat` | [cpp/structural_tag.cc:80-86]() | String-trigger based dispatching for tool calling. |
| | `TokenTriggeredTagsFormat` | [cpp/structural_tag.cc:80-86]() | Token-trigger based dispatching for special tokens. |

For a full specification of each format type and its parameters, see **[Format Type Hierarchy and Specification](#6.1)**.

Sources: [cpp/structural_tag.cc:80-207](), [tests/python/test_structural_tag_converter.py:1-12]()

## Dynamic Dispatch and Tool Calling

The core strength of Structural Tags lies in dynamic dispatch mechanisms that allow the model to generate free-form text until a specific "trigger" is encountered, at which point the grammar switches to a constrained mode for tool calls or structured payloads [tests/python/test_structural_tag_converter.py:175-184]().

### The Triggering Mechanism

Title: "Dynamic Trigger and Dispatch Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        [Input]"'I will check the weather.'"
        [Trigger]"'<function='"
        [Content]"'get_weather({\"city\": \"London\"})'"
        [End]"'</function>'"
    end

    subgraph "CodeEntitySpace"
        [Matcher]"xgrammar::GrammarMatcher"
        [TD]"TagDispatch"
        [JS]"xgrammar::JSONSchemaConverter"
        [STC]"xgrammar::StructuralTagGrammarConverter"
    end

    Input --> Matcher
    Trigger -- "Matches AC Automaton" --> TD
    TD -- "Activate Schema Rule" --> JS
    Content --> JS
    End -- "Exit Dispatch" --> TD
    STC -- "Generates Rules" --> TD
```

**Key Features:**
*   **Automatic End Detection**: Unlimited formats like `any_text` automatically inherit the `end` strings of their parent `TagFormat` as exclusion rules via detected end strings [cpp/structural_tag.cc:131-131]().
*   **Dispatch Controls**: Parameters allow fine-grained control over parallel tool calling and forced responses.

For details on implementing tool calling patterns, see **[Triggered Tags and Tool Calling](#6.3)**.

Sources: [cpp/structural_tag.cc:120-139](), [tests/python/test_structural_tag_converter.py:175-184]()

## Model-Specific Built-ins

To simplify deployment, XGrammar provides built-in model structural tag utilities. These functions abstract the complexities of different model providers' tool-calling formats (e.g., Llama's JSON-in-text vs. Qwen's XML-style parameters) into a single API call [tests/python/test_structural_tag_converter.py:175-176]().

Supported model styles include:
*   `llama`: Meta-Llama family integration.
*   `qwen`: Qwen family XML-based parameter tags.
*   `deepseek`: Support for reasoning (`<think>`) and specialized tool tokens.
*   `minimax`, `glm`, `cohere`, `exaone`, `kimi`: XML and structured formats for various model providers.

For documentation on model-specific configurations and reasoning support, see **[Built-in Structural Tags for Model Types](#6.4)**.

Sources: [tests/python/test_structural_tag_converter.py:175-184]()

## Child Pages

*   **[Format Type Hierarchy and Specification](#6.1)**: Detailed reference for all `Format` subclasses and their JSON/Python parameters.
*   **[Analysis and Conversion Pipeline](#6.2)**: Deep dive into `StructuralTagAnalyzer`, `StructuralTagTokenResolver`, and the EBNF generation logic.
*   **[Triggered Tags and Tool Calling](#6.3)**: Advanced implementation guide for dynamic dispatch, parallel tool calling, and complex tool-use patterns.
*   **[Built-in Structural Tags for Model Types](#6.4)**: Guide to using structural tag builders for production model integration with reasoning and tool definition.

---

# Page: Format Type Hierarchy and Specification

# Format Type Hierarchy and Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/structural_tag.cc](cpp/structural_tag.cc)
- [cpp/structural_tag.h](cpp/structural_tag.h)
- [docs/structural_tag/structural_tag.md](docs/structural_tag/structural_tag.md)
- [python/xgrammar/structural_tag.py](python/xgrammar/structural_tag.py)
- [tests/python/test_structural_tag_converter.py](tests/python/test_structural_tag_converter.py)

</details>



This page provides a comprehensive reference for all format types available in the XGrammar structural tag system. Each format type specifies a pattern that can be matched against text. Formats can be simple (matching literal strings or tokens) or compositional (combining other formats). For information about how these formats are analyzed and converted to grammars, see [docs/structural_tag/structural_tag.md:1](). For details on triggered tag dispatching, see [python/xgrammar/structural_tag.py:1]().

## Overview and Purpose

A structural tag specification describes LLM outputs as a tree of composable format objects [python/xgrammar/structural_tag.py:3-5](). These objects are used when standard JSON schemas are insufficient, such as for reasoning tags (e.g., `<think>`), mixed free-form text with structured fragments, or tool calling with model-specific XML wrappers [python/xgrammar/structural_tag.py:6-9]().

The structural tag system in `cpp/structural_tag.cc` validates and parses these format specifications from JSON into internal C++ representations (`Format` variant), which are then analyzed and converted to EBNF grammars [cpp/structural_tag.cc:1-29](), [cpp/structural_tag.h:52-72]().

**Type Inference**: When the `type` field is omitted in a JSON specification, the parser tries each format type in a specific order to determine which one matches the provided fields. The `tag` format is prioritized during inference [python/xgrammar/structural_tag.py:358-382]().

Sources: [cpp/structural_tag.cc:1-29](), [cpp/structural_tag.h:52-72](), [python/xgrammar/structural_tag.py:3-9]()

## Format Type Hierarchy

The complete hierarchy of format types in XGrammar is represented as a `std::variant` named `Format` in C++ [cpp/structural_tag.h:52-72]() and a Pydantic discriminated union in Python [python/xgrammar/structural_tag.py:3-5]().

### Natural Language to Code Entity Mapping

This table associates high-level structural concepts with their specific C++ class implementations and Python Pydantic models.

| Concept | C++ Class | Python Model | Description |
| :--- | :--- | :--- | :--- |
| **Literal** | `ConstStringFormat` | `ConstStringFormat` | Exact string match [cpp/structural_tag.h:76](). |
| **Schema** | `JSONSchemaFormat` | `JSONSchemaFormat` | Structured JSON or XML-style data [cpp/structural_tag.h:83](). |
| **Composition** | `SequenceFormat` | `SequenceFormat` | Ordered list of formats [cpp/structural_tag.h:189](). |
| **Dispatch** | `TagFormat` | `TagFormat` | Delimited content blocks [cpp/structural_tag.h:215](). |
| **Tokens** | `TokenFormat` | `TokenFormat` | Direct vocabulary ID matching [cpp/structural_tag.h:137](). |

### Structural Tag Architecture (Natural Language Space to Code Entity Space)

The following diagram bridges the Natural Language Space (the user's intent for structured output) to the Code Entity Space (the classes and files implementing those formats).

Title: StructuralTagFormatHierarchyMapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LiteralMatch["LiteralMatch"]
        Composition["Composition"]
        DynamicDispatch["DynamicDispatch"]
        Repetition["Repetition"]
        TokenControl["TokenControl"]
    end

    subgraph "CodeEntitySpace"
        LiteralMatch --> ConstStringFormat["ConstStringFormat"]
        LiteralMatch --> RegexFormat["RegexFormat"]
        LiteralMatch --> JSONSchemaFormat["JSONSchemaFormat"]
        
        Composition --> SequenceFormat["SequenceFormat"]
        Composition --> OrFormat["OrFormat"]
        
        DynamicDispatch --> TagFormat["TagFormat"]
        DynamicDispatch --> TriggeredTagsFormat["TriggeredTagsFormat"]
        DynamicDispatch --> TokenTriggeredTagsFormat["TokenTriggeredTagsFormat"]
        DynamicDispatch --> DispatchFormat["DispatchFormat"]
        DynamicDispatch --> TokenDispatchFormat["TokenDispatchFormat"]
        
        Repetition --> OptionalFormat["OptionalFormat"]
        Repetition --> RepeatFormat["RepeatFormat"]
        Repetition --> StarFormat["StarFormat"]
        Repetition --> PlusFormat["PlusFormat"]
        
        TokenControl --> TokenFormat["TokenFormat"]
        TokenControl --> ExcludeTokenFormat["ExcludeTokenFormat"]
        TokenControl --> AnyTokensFormat["AnyTokensFormat"]
    end

    ConstStringFormat --- ConstStringFile["cpp/structural_tag.h:76"]
    SequenceFormat --- SequenceFile["cpp/structural_tag.h:189"]
    TagFormat --- TagFile["cpp/structural_tag.h:215"]
    TokenFormat --- TokenFile["cpp/structural_tag.h:137"]
    JSONSchemaFormat --- JSONSchemaFile["cpp/structural_tag.h:83"]
    DispatchFormat --- DispatchFile["cpp/structural_tag.h:49"]
```
Sources: [cpp/structural_tag.h:31-72](), [python/xgrammar/structural_tag.py:18-353]()

## Basic Formats

### ConstStringFormat
Matches a literal constant string exactly [python/xgrammar/structural_tag.py:18-25]().
- **C++ Class**: `ConstStringFormat` [cpp/structural_tag.h:76]()
- **Example**: `{"type": "const_string", "value": "Hello!"}` results in EBNF `const_string ::= (("Hello!"))` [tests/python/test_structural_tag_converter.py:97-101]().

Sources: [cpp/structural_tag.h:76-81](), [python/xgrammar/structural_tag.py:18-25](), [tests/python/test_structural_tag_converter.py:97-101]()

### JSONSchemaFormat
Converts a JSON Schema into a grammar. It supports multiple rendering styles for tool calling [python/xgrammar/structural_tag.py:27-56]().
- **Styles**: `"json"`, `"qwen_xml"`, `"minimax_xml"`, `"deepseek_xml"`, `"glm_xml"`, `"cohere_xml"`, `"kimi_k3_xml"` [python/xgrammar/structural_tag.py:34-42]().
- **XML Styles**: Specifically handles various model-specific parameter wrapping, such as Qwen's `<parameter=key>value</parameter>` [python/xgrammar/structural_tag.py:37-38]() or MiniMax XML's `<parameter name="key">value</parameter>` [python/xgrammar/structural_tag.py:38-39]().
- **Implementation**: The `JSONSchemaConverter` [cpp/structural_tag.cc:22]() generates the underlying EBNF.

Sources: [cpp/structural_tag.h:83-104](), [python/xgrammar/structural_tag.py:27-56](), [cpp/structural_tag.cc:22-23]()

### AnyTextFormat
Matches arbitrary text, optionally excluding specific strings [python/xgrammar/structural_tag.py:58-66]().
- **C++ Class**: `AnyTextFormat` [cpp/structural_tag.h:120]()
- **Internal Logic**: If `detected_end_strs_` is populated by `StructuralTagAnalyzer`, it generates a `TagDispatch` that stops at those strings [cpp/structural_tag.h:132-135]().

Sources: [cpp/structural_tag.h:120-135](), [python/xgrammar/structural_tag.py:58-75]()

### GrammarFormat and RegexFormat
- **GrammarFormat**: Matches an EBNF grammar string directly [cpp/structural_tag.h:106]().
- **RegexFormat**: Matches a regular expression pattern [cpp/structural_tag.h:113](). This is converted to EBNF during compilation [python/xgrammar/structural_tag.py:121-129]().

Sources: [cpp/structural_tag.h:106-118](), [python/xgrammar/structural_tag.py:111-129]()

## Compositional and Quantifier Formats

### SequenceFormat and OrFormat
- **SequenceFormat**: Matches a list of elements in strict order [cpp/structural_tag.h:189]().
- **OrFormat**: Matches exactly one of the provided alternatives [cpp/structural_tag.h:202]().

Sources: [cpp/structural_tag.h:189-213](), [python/xgrammar/structural_tag.py:134-150]()

### Quantifiers (OptionalFormat, PlusFormat, StarFormat, RepeatFormat)
These formats wrap a `content` format to specify repetition counts.
- **OptionalFormat**: 0 or 1 occurrences [cpp/structural_tag.h:41]().
- **PlusFormat**: 1 or more occurrences [cpp/structural_tag.h:42]().
- **StarFormat**: 0 or more occurrences [cpp/structural_tag.h:43]().
- **RepeatFormat**: Custom `min` and `max` counts. Use `-1` for infinity in `max` [cpp/structural_tag.h:48]().

Sources: [cpp/structural_tag.h:41-48](), [python/xgrammar/structural_tag.py:303-353]()

## Tag and Dispatch Formats

### TagFormat
Wraps content between delimiters. The `begin` and `end` fields can be strings or `TokenFormat` [cpp/structural_tag.h:215-228]().
- **Multiple End Strings**: The `end` field can accept a `std::vector<std::string>`, allowing multiple valid termination sequences for a single tag [cpp/structural_tag.h:219](), [python/xgrammar/structural_tag.py:182-183]().

Sources: [cpp/structural_tag.h:215-228](), [python/xgrammar/structural_tag.py:152-184]()

### TriggeredTagsFormat and TokenTriggeredTagsFormat
Used for dynamic switching between free-form text and structured tags.
- **TriggeredTagsFormat**: Uses string-based triggers to enter a tag [cpp/structural_tag.h:230]().
- **TokenTriggeredTagsFormat**: Uses token-ID based triggers for high-performance dispatching [cpp/structural_tag.h:266]().
- **Parameters**: Supports `at_least_one` and `stop_after_first` flags to control generation flow [python/xgrammar/structural_tag.py:221-222]().

Sources: [cpp/structural_tag.h:230-280](), [python/xgrammar/structural_tag.py:186-250]()

### DispatchFormat and TokenDispatchFormat
Lower-level primitives for pattern-based dispatching without the automatic "free-form text" handling found in `triggered_tags`.
- **DispatchFormat**: Dispatches based on string prefixes [cpp/structural_tag.h:49]().
- **TokenDispatchFormat**: Dispatches based on token IDs [cpp/structural_tag.h:50]().

Sources: [cpp/structural_tag.h:49-50](), [python/xgrammar/structural_tag.py:252-301]()

### TagsWithSeparatorFormat
Matches a list of tags separated by a specific separator string (e.g., comma-separated tool calls) [cpp/structural_tag.h:245]().

Sources: [cpp/structural_tag.h:245-265](), [python/xgrammar/structural_tag.py:252-280]()

## Token-Level Formats

These formats operate directly on the model's vocabulary at the token level, bypassing standard character-based matching where possible.

| Format Type | Description | Code Reference |
|-------------|-------------|----------------|
| `token` | Matches a specific token ID or its string representation. | [cpp/structural_tag.h:137]() |
| `exclude_token` | Matches exactly one token NOT in the provided list. | [cpp/structural_tag.h:154]() |
| `any_tokens` | Matches zero or more tokens NOT in the provided list. | [cpp/structural_tag.h:169]() |

### Token Resolution Flow and Mapping

The `StructuralTagTokenResolver` is responsible for mapping string tokens to their respective integer IDs from the `TokenizerInfo` [cpp/structural_tag.h:149,164,182]().

Title: TokenResolutionAndMappingPipeline
```mermaid
graph LR
    TokenStringOrID["TokenStringOrID"] --> StructuralTagTokenResolver["StructuralTagTokenResolver"]
    StructuralTagTokenResolver --> TokenizerInfo["TokenizerInfo"]
    TokenizerInfo --> ResolvedTokenID["ResolvedTokenID"]
    ResolvedTokenID --> GrammarBuilder["GrammarBuilder::AddToken/AddExcludeToken"]
```
Sources: [cpp/structural_tag.h:137-185](), [python/xgrammar/structural_tag.py:77-109]()

## Analysis and Conversion Pipeline

The transformation from a `Format` hierarchy to a compiled `Grammar` involves three phases:

1. **Token Resolution**: `StructuralTagTokenResolver` iterates through the hierarchy to convert all string-based tokens into integer IDs based on the `TokenizerInfo` [cpp/structural_tag.h:149,164,182]().
2. **Analysis**: `StructuralTagAnalyzer` performs a recursive pass to detect "unlimited" formats (like `any_text` or `any_tokens`) and propagates "end conditions". For example, it identifies that an `any_text` inside a `tag` must stop when the `end` delimiter is encountered [docs/structural_tag/structural_tag.md:113-125]().
3. **Conversion**: `StructuralTagGrammarConverter` generates the final EBNF rules. It maps complex dispatching logic to the internal `TagDispatch` and `TokenTagDispatch` grammar constructs [cpp/structural_tag.h:135,152,167,185]().

Sources: [cpp/structural_tag.cc:35-84](), [docs/structural_tag/structural_tag.md:109-125]()

---

# Page: Analysis and Conversion Pipeline

# Analysis and Conversion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/structural_tag.cc](cpp/structural_tag.cc)
- [tests/python/test_structural_tag_converter.py](tests/python/test_structural_tag_converter.py)

</details>



This page explains the three-phase processing pipeline that transforms structural tag specifications into executable `Grammar` objects within XGrammar. The pipeline is responsible for parsing, token resolution, structural analysis, and converting high-level formatting structures into optimized EBNF grammar rules containing specialized constructs like `TagDispatch`.

## Pipeline Overview

The structural tag conversion pipeline processes user-provided specifications (supplied via dictionaries, JSON schemas, or Python objects) through three sequential C++ phases before yielding a compiled `Grammar` object.

```mermaid
flowchart LR
    Input["Input (JSON/Dict)"]
    IR["StructuralTag IR (Format Variant)"]
    Resolved["Resolved IR (Token IDs)"]
    Analyzed["Analyzed IR (End Conds)"]
    Grammar["Grammar Object"]
    
    Parser["StructuralTagParser::FromJSON"]
    Resolver["StructuralTagTokenResolver"]
    Analyzer["StructuralTagAnalyzer"]
    Converter["StructuralTagGrammarConverter"]
    
    Input --> Parser
    Parser --> IR
    IR --> Resolver
    Resolver --> Resolved
    Resolved --> Analyzer
    Analyzer --> Analyzed
    Analyzed --> Converter
    Converter --> Grammar
```

**Pipeline Entry Point**

The entire process is orchestrated through internal C++ functions that invoke each phase sequentially, returning error results or the final grammar:

```mermaid
graph TB
    Entry["StructuralTagToGrammar()"]
    Parse["StructuralTagParser::FromJSON()"]
    Resolve["StructuralTagTokenResolver::Resolve()"]
    Analyze["StructuralTagAnalyzer::Analyze()"]
    Convert["StructuralTagGrammarConverter::Convert()"]
    
    Entry --> Parse
    Parse --> Resolve
    Resolve --> Analyze
    Analyze --> Convert
    
    Parse --> |"Result&lt;Format, Error&gt;"| Resolve
    Resolve --> |"std::optional&lt;Error&gt;"| Analyze
    Analyze --> |"std::optional&lt;Error&gt;"| Convert
    Convert --> |"Result&lt;Grammar, Error&gt;"| Entry
```

Sources: [cpp/structural_tag.cc:1147-1157](), [cpp/structural_tag.h:298-301]()

---

## Phase 1: Parsing and Token Resolution

### StructuralTagParser
The `StructuralTagParser` class parses JSON strings or `picojson::value` structures into an internal `Format` intermediate representation (`IR`). It operates via recursive descent, mapping JSON fields to C++ `std::variant` structures defined in `cpp/structural_tag.h`.

| Format Type | Parser Method | Key Fields |
|-------------|---------------|------------|
| `const_string` | `ParseConstStringFormat` | `value: string` |
| `json_schema` | `ParseJSONSchemaFormat` | `json_schema: object`, `style: string`, `any_order: bool` |
| `any_text` | `ParseAnyTextFormat` | `excludes: string[]` |
| `tag` | `ParseTagFormat` | `begin`, `content`, `end` |
| `triggered_tags`| `ParseTriggeredTagsFormat` | `triggers`, `tags`, `excludes`, `at_least_one` |

Sources: [cpp/structural_tag.cc:173-182](), [cpp/structural_tag.cc:184-212](), [cpp/structural_tag.cc:305-363](), [cpp/structural_tag.cc:365-443](), [cpp/structural_tag.h:52-72](), [cpp/structural_tag.h:83-103]()

### StructuralTagTokenResolver
Following parsing, `StructuralTagTokenResolver` traverses the IR to convert string-based token references into concrete integer token IDs utilizing the provided `TokenizerInfo`. This ensures efficient lookup during generation for `TokenFormat`, `ExcludeTokenFormat`, and `AnyTokensFormat`.

```mermaid
graph TD
    Resolver["StructuralTagTokenResolver"]
    TokenFmt["TokenFormat"]
    ExclFmt["ExcludeTokenFormat"]
    AnyFmt["AnyTokensFormat"]
    
    Resolver --> |"Visit"| TokenFmt
    Resolver --> |"Visit"| ExclFmt
    Resolver --> |"Visit"| AnyFmt
    
    TokenFmt --> |"GetTokenId()"| ID["resolved_token_id_"]
    ExclFmt --> |"GetTokenId()"| IDs["resolved_token_ids_"]
    AnyFmt --> |"GetTokenId()"| EIDs["resolved_exclude_token_ids_"]
```

Sources: [cpp/structural_tag.cc:1118-1144](), [cpp/structural_tag.h:141-143](), [cpp/structural_tag.h:155-160](), [cpp/structural_tag.h:170-175]()

Sources: [cpp/structural_tag.cc:1118-1157](), [cpp/structural_tag.h:141-175]()

---

## Phase 2: Structural Analysis

The `StructuralTagAnalyzer` traverses the IR to identify unlimited formats, compute boundary exclusions, and propagate end conditions. This phase guarantees that free-form blocks (such as `any_text` or `any_tokens`) know when to terminate based on surrounding context.

### Context-Aware End Detection
The analyzer maintains a context stack during AST/IR traversal. When encountering an unlimited format, it inspects enclosing scopes for parent `TagFormat` or `TriggeredTagsFormat` nodes to discover termination strings or stop tokens.

```mermaid
graph LR
    subgraph "Context Propagation"
        Tag["TagFormat (end: '&lt;/think&gt;')"]
        Content["AnyTextFormat"]
    end
    
    Analyzer["StructuralTagAnalyzer"]
    Analyzer --> |"Visit"| Content
    Content --> |"DetectEndStrings()"| Tag
    Tag --> |"Return '&lt;/think&gt;'"| Content
    Content --> |"Populate"| DE["detected_end_strs_"]
```

Sources: [cpp/structural_tag.cc:547-557](), [cpp/structural_tag.cc:629-632](), [cpp/structural_tag.h:126-127](), [cpp/structural_tag.h:268-269]()

### Property Propagation
The analyzer computes critical structural flags:
- **`is_unlimited_`**: Identifies whether a sequence or alternative can generate text of arbitrary length without a fixed boundary.
- **Recursion Guard**: Uses `RecursionGuard` to prevent stack overflow when inspecting deeply nested grammar formats [cpp/structural_tag.cc:25-26]().

Sources: [cpp/structural_tag.cc:559-579](), [cpp/structural_tag.cc:642-657](), [cpp/structural_tag.h:188-190](), [cpp/structural_tag.h:201-203]()

Sources: [cpp/structural_tag.cc:547-657](), [cpp/structural_tag.h:126-269]()

---

## Phase 3: Grammar Conversion

The `StructuralTagGrammarConverter` transforms the analyzed IR into standard EBNF rules via `GrammarBuilder`. It maps high-level structural constructs directly into underlying matcher expressions.

### Key Mapping Logic

| Structural Format | Grammar Expression / Strategy |
|-------------------|-------------------------------|
| `ConstStringFormat` | `builder_.AddByteString(value)` [cpp/structural_tag.cc:795-801]() |
| `JSONSchemaFormat` | Dispatches to JSON converters or style-specific XML tools (e.g., `qwen_xml`, `minimax_xml`, `deepseek_xml`, `glm_xml`, `cohere_xml`, `kimi_k3_xml`) [cpp/structural_tag.cc:803-830]() |
| `TagFormat` | `builder_.AddSequence({begin_rule, content_rule, end_rule})` [cpp/structural_tag.cc:844-861]() |
| `AnyTextFormat` | `builder_.AddTagDispatch` with `detected_end_strs_` exclusion criteria [cpp/structural_tag.cc:894-928]() |
| `TriggeredTagsFormat` | Complex `TagDispatch` with trigger-to-rule mapping for dynamic tool routing [cpp/structural_tag.cc:1063-1070]() |
| `TokenFormat` | `builder_.AddToken(resolved_token_id_)` [python/xgrammar/structural_tag.py:34-38]() |

Sources: [cpp/structural_tag.cc:795-1070](), [python/xgrammar/structural_tag.py:34-38]()

### TagDispatch and Tool Calling
For `TriggeredTagsFormat` and `TokenTriggeredTagsFormat`, the converter generates a `TagDispatch` construct. This enables the LLM to emit free-form text until a designated trigger string or token prefix (e.g., `<function=`) is matched, dynamically routing generation to the appropriate tool schema.

```mermaid
graph TD
    Converter["StructuralTagGrammarConverter"]
    TrigTags["TriggeredTagsFormat / TokenTriggeredTagsFormat"]
    Builder["GrammarBuilder"]
    
    Converter --> |"Visit"| TrigTags
    TrigTags --> |"Group tags by trigger"| Groups
    Groups --> |"Create sub-rules"| SubRules
    SubRules --> |"AddTagDispatch()"| Builder
    Builder --> |"Generate"| EBNF["root ::= TagDispatch(...)"]
```

Sources: [cpp/structural_tag.cc:930-1048](), [cpp/structural_tag.cc:1072-1116](), [cpp/structural_tag.h:221-240]()

Sources: [cpp/structural_tag.cc:795-1116](), [cpp/structural_tag.h:221-240]()

---

## Python Integration and Testing

The pipeline is exposed to Python through `xgrammar.Grammar.from_structural_tag`. Under the hood, Pydantic data models validate user payloads in `xgrammar.structural_tag` before crossing the FFI boundary into the C++ engine.

```python
# Example structural tag definition processed by the pipeline
structural_tag = {
    "type": "qwen_xml_parameter",
    "json_schema": {
        "type": "object",
        "properties": {"name": {"type": "string"}, "age": {"type": "integer"}},
        "required": ["name", "age"],
    },
}
stag_grammar = xgr.Grammar.from_structural_tag(structural_tag)
```

Sources: [python/xgrammar/structural_tag.py:27-51](), [tests/python/test_structural_tag_converter.py:176-186](), [python/xgrammar/structural_tag.py:302-368]()

---

# Page: Triggered Tags and Tool Calling

# Triggered Tags and Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/json_schema_converter_ext.cc](cpp/json_schema_converter_ext.cc)
- [cpp/json_schema_converter_ext.h](cpp/json_schema_converter_ext.h)
- [cpp/structural_tag.cc](cpp/structural_tag.cc)
- [tests/python/test_function_calling_converter.py](tests/python/test_function_calling_converter.py)
- [tests/python/test_structural_tag_converter.py](tests/python/test_structural_tag_converter.py)

</details>



This page provides a full technical deep dive into `TriggeredTagsFormat` and `TokenTriggeredTagsFormat`, which are the primary structural tag formats in XGrammar for implementing LLM tool calling and dynamic dispatch [cpp/structural_tag.cc:87-207](). These mechanisms enable language models to generate unconstrained free-form text (such as chain-of-thought reasoning or conversational text) until encountering a designated trigger, which then dynamically constrains generation to follow a tool's parameter schema.

---

## Overview

Triggered tag formats monitor generation tokens for specific boundary patterns and dispatch to structured tag handlers upon detection [cpp/structural_tag.cc:87-207]().

**Core Mechanism:**
- **Triggers**: Define string markers (e.g., `<parameter=`) or token IDs (`trigger_tokens`) signaling a tool call [cpp/json_schema_converter_ext.cc:69-87]().
- **Tags**: Define bounded structures (`TagFormat`) containing a `begin`, `content` (schema), and `end` [cpp/structural_tag.cc:161-185]().
- **Dispatch**: The LLM freely generates text until a trigger matches. The matcher then forces the grammar into the corresponding tool parameter schema [tests/python/test_function_calling_converter.py:91-94]().
- **Continuation**: Depending on configuration flags, generation can either terminate or resume free-form text generation after a tool call completes [cpp/structural_tag.cc:87-207]().

Sources: [cpp/structural_tag.cc:87-207](), [cpp/json_schema_converter_ext.cc:69-87](), [tests/python/test_function_calling_converter.py:91-94]()

---

## TriggeredTagsFormat (String-level Dispatch)

`TriggeredTagsFormat` governs string-triggered dynamic dispatch, widely used by models utilizing XML tags or text delimiters to initiate tool calls [cpp/structural_tag.cc:87-207]().

### Structure and Configuration

`TriggeredTagsFormat` relies on defining structural tags, exclusion strings, and behavior flags governing parallel or single tool execution [cpp/structural_tag.cc:87-207]().

| Field | Type | Description |
|-------|------|-------------|
| `triggers` | `std::vector<std::string>` | Trigger strings to watch for in the output stream [cpp/structural_tag.cc:87-207](). |
| `tags` | `std::vector<TagFormat>` | Tag definitions corresponding to available tools [cpp/structural_tag.cc:56-63](). |
| `excludes` | `std::vector<std::string>` | Strings prohibited in the free-text portion [cpp/structural_tag.cc:127-138](). |
| `at_least_one` | `bool` | Enforces that at least one tool call must occur [tests/python/test_function_calling_converter.py:91-94](). |
| `stop_after_first` | `bool` | Terminates matching after the first completed tag [tests/python/test_function_calling_converter.py:91-94](). |

Sources: [cpp/structural_tag.cc:56-185](), [tests/python/test_function_calling_converter.py:91-94]()

### Configuration States and Flow

```mermaid
graph TD
    TriggeredTagsFormat["TriggeredTagsFormat"] -->|"at_least_one=false, stop_after_first=false"| OptionalParallel["OptionalParallelToolCalls"]
    TriggeredTagsFormat -->|"at_least_one=true, stop_after_first=false"| RequiredParallel["RequiredParallelToolCalls"]
    TriggeredTagsFormat -->|"at_least_one=false, stop_after_first=true"| OptionalSingle["OptionalSingleToolCall"]
    TriggeredTagsFormat -->|"at_least_one=true, stop_after_first=true"| ForcedSingle["ForcedSingleToolCall"]
```
Sources: [cpp/structural_tag.cc:87-207](), [tests/python/test_function_calling_converter.py:91-94]()

---

## TokenTriggeredTagsFormat (Token-level Dispatch)

`TokenTriggeredTagsFormat` provides high-efficiency dispatch based directly on model token IDs rather than substring matching [cpp/structural_tag.cc:187-203]().

### Implementation Details

`TokenTriggeredTagsFormat` uses variant vectors to support both integer token IDs and string representations during intermediate construction [cpp/structural_tag.cc:187-203]():

- **`trigger_tokens`**: Vector of `std::variant<int32_t, std::string>` representing dispatch tokens [cpp/structural_tag.cc:187-203]().
- **`exclude_tokens`**: Prohibited tokens during free-text generation [cpp/structural_tag.cc:198-203]().
- **`TokenFormat`**: Integrates with single-token boundaries for efficient low-latency parsing [cpp/structural_tag.cc:187-196]().

Sources: [cpp/structural_tag.cc:187-203]()

---

## TagsWithSeparatorFormat

`TagsWithSeparatorFormat` handles scenarios where multiple structured tags or tool calls must be separated by a specific delimiter (such as commas or newlines) during parallel tool execution [cpp/structural_tag.cc:147-159](). It coordinates sequences of tags separated by uniform layout boundaries.

Sources: [cpp/structural_tag.cc:147-159]()

---

## XML Tool Calling Converters and Model Families

XGrammar provides specialized schema converters extending `JSONSchemaConverter` to support proprietary XML-based tool calling formats used by various model families, implemented in `XMLToolCallingConverter` and `CohereXMLToolCallingConverter` [cpp/json_schema_converter_ext.h:28-146]().

Supported formats map via `XMLToolCallingConverter::kKeyWrapperMap`:
- **Qwen XML (`JSONFormat::kQwenXML`)**: Uses `<parameter=name>value</parameter>` [cpp/json_schema_converter_ext.cc:71-71]()
- **MiniMax XML (`JSONFormat::kMiniMaxXML`)**: Uses `<parameter name="name">value</parameter>` [cpp/json_schema_converter_ext.cc:72-72]()
- **DeepSeek XML (`JSONFormat::kDeepSeekXML`)**: Uses `<｜DSML｜parameter name="name" string="true">value</｜DSML｜parameter>` [cpp/json_schema_converter_ext.cc:73-78]()
- **GLM XML (`JSONFormat::kGlmXML`)**: Uses `<arg_key>name</arg_key><arg_value>value</arg_value>` [cpp/json_schema_converter_ext.cc:79-79]()
- **Cohere XML (`JSONFormat::kCohereXML`)**: Uses recursive value tags `<cofl:value name="key" type="...">value</cofl:value>` [cpp/json_schema_converter_ext.cc:80-80](), [cpp/json_schema_converter_ext.h:137-146]()
- **Kimi-K3 XML (`JSONFormat::kKimiK3XML`)**: Uses `<|open|>argument key="name" type="..."<|sep|>value<|close|>argument<|sep|>` [cpp/json_schema_converter_ext.cc:81-86]()

Sources: [cpp/json_schema_converter_ext.cc:69-87](), [cpp/json_schema_converter_ext.h:28-146]()

---

## Analysis and Conversion Pipeline

The translation from a high-level structural tag specification into an optimized EBNF grammar involves a multi-phase processing pipeline executed by C++ converter classes.

```mermaid
graph LR
    subgraph Natural_Language_Space
        UserToolRequest["UserToolRequest"] --> StructuralTagInput["StructuralTagDict"]
    end

    subgraph Code_Entity_Space
        StructuralTagInput --> StructuralTagAnalyzer["StructuralTagAnalyzer"]
        StructuralTagAnalyzer --> StructuralTagTokenResolver["StructuralTagTokenResolver"]
        StructuralTagTokenResolver --> StructuralTagGrammarConverter["StructuralTagGrammarConverter"]
        StructuralTagGrammarConverter --> GrammarBuilder["GrammarBuilder"]
        GrammarBuilder --> TagDispatchEBNF["TagDispatchEBNF"]
    end
```
Sources: [cpp/structural_tag.cc:630-760](), [cpp/json_schema_converter_ext.cc:105-108]()

### 1. StructuralTagAnalyzer
Inspects format hierarchies to identify unbounded regions, validates unambiguous dispatch boundaries, and propagates outer closing tags into inner exclusion lists [cpp/structural_tag.cc:630-650]().
Sources: [cpp/structural_tag.cc:630-650]()

### 2. StructuralTagTokenResolver
Resolves string-based token names and markers into concrete vocabulary indices using `TokenizerInfo` for token-level dispatch mechanisms [cpp/structural_tag.cc:740-760]().
Sources: [cpp/structural_tag.cc:740-760]()

### 3. StructuralTagGrammarConverter
Emits low-level EBNF constructs, mapping `TriggeredTagsFormat` to the `TagDispatch` macro and `TokenTriggeredTagsFormat` to `TokenTagDispatch` [cpp/structural_tag.cc:214-255]().
Sources: [cpp/structural_tag.cc:214-255]()

---

## Runtime Matching and Execution

During token generation, the runtime engine evaluates input streams against the compiled FSM representation generated from `TagDispatch` rules.

```mermaid
graph TD
    subgraph Natural_Language_Space
        LLMTokenOutputStream["LLMTokenOutputStream"] --> TokenInputStream["TokenStream"]
    end

    subgraph Code_Entity_Space
        TokenInputStream --> GrammarMatcher["GrammarMatcher"]
        GrammarMatcher --> TagDispatchExecution["TagDispatchExecution"]
        TagDispatchExecution --> CompactFSM["CompactFSM"]
        CompactFSM --> ApplyTokenBitmaskInplace["apply_token_bitmask_inplace"]
    end
```
Sources: [cpp/json_schema_converter_ext.cc:105-108](), [cpp/structural_tag.cc:214-255]()

### Key Functions and Classes
- **`GrammarMatcher`**: Manages parser state transitions and token validation against active production rules [cpp/json_schema_converter_ext.cc:105-108]().
- **`XMLToolCallingConverter`**: Converts schemas into XML tool calling EBNF structures containing `xml_string`, `xml_any`, and `xml_object` rules [cpp/json_schema_converter_ext.cc:65-68]().
- **`apply_token_bitmask_inplace`**: Constrains the logits processor using precomputed bitmasks corresponding to active grammar states [cpp/structural_tag.cc:214-255]().

Sources: [cpp/json_schema_converter_ext.cc:65-108](), [cpp/structural_tag.cc:214-255]()

---

# Page: Built-in Structural Tags for Model Types

# Built-in Structural Tags for Model Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/structural_tag/tool_calling_and_reasoning.md](docs/structural_tag/tool_calling_and_reasoning.md)
- [python/xgrammar/builtin_structural_tag.py](python/xgrammar/builtin_structural_tag.py)
- [python/xgrammar/openai_tool_call_schema.py](python/xgrammar/openai_tool_call_schema.py)
- [tests/python/test_builtin_structural_tag.py](tests/python/test_builtin_structural_tag.py)
- [tests/python/test_builtin_structural_tag_alignment.py](tests/python/test_builtin_structural_tag_alignment.py)

</details>



This page documents `get_model_structural_tag`, `register_model_structural_tag`, and all supported model families and parameter types [python/xgrammar/builtin_structural_tag.py:31-210](), [docs/structural_tag/tool_calling_and_reasoning.md:26-26](). It also covers the underlying tool and tool choice schema types defined in `python/xgrammar/openai_tool_call_schema.py` (`BuiltinToolParam`, `AllowedToolChoiceParam`, and associated classes) [python/xgrammar/openai_tool_call_schema.py:78-108](), [python/xgrammar/openai_tool_call_schema.py:211-218]().

---

## Purpose and Scope

When serving LLMs that mix reasoning blocks, plain text, and structured tool calls, serving engines require precise grammar constraints [docs/structural_tag/tool_calling_and_reasoning.md:5-5](). Constructing these grammars manually for each model vendor's specific token layout and syntax is complex and error-prone. 

The built-in structural tag system provides pre-configured, declarative templates via `get_model_structural_tag` that translate high-level requests (modeled after the OpenAI Chat Completions API) into formal `StructuralTag` definitions [python/xgrammar/builtin_structural_tag.py:31-48](), [docs/structural_tag/tool_calling_and_reasoning.md:5-7]().

Sources: [python/xgrammar/builtin_structural_tag.py:31-48](), [docs/structural_tag/tool_calling_and_reasoning.md:1-8]()

---

## Core API Functions

The primary entry points for managing and retrieving model-specific structural tags are defined in `python/xgrammar/builtin_structural_tag.py` and exposed via the `xgrammar` package [docs/api/python/builtin_structural_tag.rst:9-18]():

- `get_model_structural_tag(...)`: The primary public function [python/xgrammar/builtin_structural_tag.py:31-40](). It accepts a `model` style string, a list of `tools`, a `tool_choice` policy, reasoning flags, and formatting options, returning a configured `StructuralTag` [docs/structural_tag/tool_calling_and_reasoning.md:24-53]().
- `get_builtin_structural_tag(...)`: A deprecated alias for `get_model_structural_tag` preserved for backward compatibility [docs/api/python/builtin_structural_tag.rst:20-23]().
- `register_model_structural_tag(model_name, builder_func)`: A registration function that allows developers to add custom model tag generator functions to the internal registry [python/xgrammar/builtin_structural_tag.py:205-208](), [docs/api/python/builtin_structural_tag.rst:18-18]().

Title: API to Code Entity Mapping for Structural Tags
```mermaid
graph TD
    UserAPI["UserAPI_Space"] -->|Calls| GMST["get_model_structural_tag(model, tools, tool_choice) [python/xgrammar/builtin_structural_tag.py:31]"]
    UserAPI -->|LegacyAlias| GBST["get_builtin_structural_tag [docs/api/python/builtin_structural_tag.rst:20]"]
    UserAPI -->|Extends| RMST["register_model_structural_tag(model_name, func) [python/xgrammar/builtin_structural_tag.py:205]"]
    
    GMST --> Registry["_structural_tag_registry [python/xgrammar/builtin_structural_tag.py]"]
    RMST --> Registry
    GBST --> GMST
    
    Registry -->|Dispatches| ModelGen["ModelSpecificGenerator [python/xgrammar/builtin_structural_tag.py]"]
    ModelGen -->|Returns| StructTag["StructuralTag [python/xgrammar/structural_tag.py:13]"]
```
Sources: [python/xgrammar/builtin_structural_tag.py:31-210](), [docs/api/python/builtin_structural_tag.rst:9-24](), [docs/api/python/structural_tag.rst:13-13]()

---

## Tool Parameter and Choice Schema Types

The Python module `python/xgrammar/openai_tool_call_schema.py` provides Pydantic data models mirroring the OpenAI Chat Completions API and extended for XGrammar's constrained decoding [python/xgrammar/openai_tool_call_schema.py:1-8]().

### Tool Parameter Definitions

- `FunctionDefinition`: Describes a JSON-schema-based function with `name`, `description`, `parameters`, and `strict` flags [python/xgrammar/openai_tool_call_schema.py:23-54]().
- `FunctionToolParam`: Wraps `FunctionDefinition` into the standard Chat Completions shape `{"type": "function", "function": {...}}` [python/xgrammar/openai_tool_call_schema.py:57-75]().
- `BuiltinToolParam`: Represents server-hosted or provider builtin tools (e.g., web search). Defines `type`, an optional model-output `name` (defaulting to `type`), and a `parameters` JSON schema [python/xgrammar/openai_tool_call_schema.py:78-105]().
- `ToolParam`: A union type combining `FunctionToolParam` and `BuiltinToolParam` [python/xgrammar/openai_tool_call_schema.py:108-110]().

### Tool Choice and Allowed Tools

- `NamedToolChoiceParam`: Forces the model to invoke a specific function [python/xgrammar/openai_tool_call_schema.py:132-153]().
- `BuiltinToolChoiceParam`: Forces the model to invoke a specific builtin tool matched by `type` [python/xgrammar/openai_tool_call_schema.py:155-167]().
- `AllowedToolsParam`: Restricts available tools to a pre-defined set with a specified `mode` [python/xgrammar/openai_tool_call_schema.py:190-210]().
- `AllowedToolChoiceParam`: Combines allowed tool restrictions into a single tool choice parameter option [python/xgrammar/openai_tool_call_schema.py:211-218]().

Title: Tool Parameter and Choice Schema Class Hierarchy
```mermaid
graph TD
    SchemaSpace["Schema_Entity_Space [python/xgrammar/openai_tool_call_schema.py]"] --> TP["ToolParam [python/xgrammar/openai_tool_call_schema.py:108]"]
    TP --> FTP["FunctionToolParam [python/xgrammar/openai_tool_call_schema.py:57]"]
    TP --> BTP["BuiltinToolParam [python/xgrammar/openai_tool_call_schema.py:78]"]
    
    FTP --> FD["FunctionDefinition [python/xgrammar/openai_tool_call_schema.py:23]"]
    
    SchemaSpace --> TCP["ToolChoiceOptionParam [python/xgrammar/openai_tool_call_schema.py]"]
    TCP --> NTCP["NamedToolChoiceParam [python/xgrammar/openai_tool_call_schema.py:132]"]
    TCP --> BTCP["BuiltinToolChoiceParam [python/xgrammar/openai_tool_call_schema.py:155]"]
    TCP --> ATCP["AllowedToolChoiceParam [python/xgrammar/openai_tool_call_schema.py:211]"]
    
    ATCP --> ATP["AllowedToolsParam [python/xgrammar/openai_tool_call_schema.py:190]"]
    ATP --> ATR["AllowedToolRef [python/xgrammar/openai_tool_call_schema.py:169]"]
```
Sources: [python/xgrammar/openai_tool_call_schema.py:23-218]()

---

## Supported Model Styles

The `model` argument in `get_model_structural_tag` accepts specific string identifiers mapped to internal generators [docs/structural_tag/tool_calling_and_reasoning.md:26-26](), [tests/python/test_builtin_structural_tag.py:11-28]().

| Model Style String | Target Families & Models | Formatting & Trigger Characteristics |
| :--- | :--- | :--- |
| `"llama"` | Meta-Llama-3.1, Llama-3.2 | Standard JSON-based tool calls with designated header triggers [docs/structural_tag/tool_calling_and_reasoning.md:26-26](), [tests/python/test_builtin_structural_tag_alignment.py:81-81](). |
| `"qwen_3"` | Qwen3, Qwen3-Next | Reasoning block (`<think>`) integration with standard Qwen tool formatting [docs/structural_tag/tool_calling_and_reasoning.md:26-26](), [tests/python/test_builtin_structural_tag_alignment.py:95-98](). |
| `"qwen_3_5"` | Qwen3.5, Qwen3.6 | Configurable thinking modes alongside structured tool outputs [python/xgrammar/builtin_structural_tag.py:181-182](), [tests/python/test_builtin_structural_tag_alignment.py:91-94](). |
| `"qwen_3_coder"` | Qwen3-Coder | Specialized code execution and tool triggering sequences [tests/python/test_builtin_structural_tag.py:25-25](), [tests/python/test_builtin_structural_tag_alignment.py:89-90](). |
| `"kimi"` | Kimi-K2, Kimi-K2.5 | Kimi-specific thinking tags and invocation structures [tests/python/test_builtin_structural_tag.py:19-20](), [tests/python/test_builtin_structural_tag_alignment.py:82-83](). |
| `"kimi_k3"` | Kimi-K3 | Kimi K3 format support [tests/python/test_builtin_structural_tag.py:19-19](), [tests/python/test_builtin_structural_tag_alignment.py:84-85](). |
| `"deepseek_r1"` | DeepSeek-R1 | Robust `<think>` reasoning block handling [docs/structural_tag/tool_calling_and_reasoning.md:26-26](), [tests/python/test_builtin_structural_tag_alignment.py:86-86](). |
| `"deepseek_v3_1"` | DeepSeek-V3.1 | V3.1 formatting conventions [tests/python/test_builtin_structural_tag.py:14-14](), [tests/python/test_builtin_structural_tag_alignment.py:87-88](). |
| `"deepseek_v3_2"` | DeepSeek-V3.2 | XML-based parameter formats utilizing DSML markers [tests/python/test_builtin_structural_tag.py:15-15](), [tests/python/test_builtin_structural_tag_alignment.py:101-102](). |
| `"deepseek_v4"` | DeepSeek-V4 | Advanced reasoning and DSML tool representations [python/xgrammar/builtin_structural_tag.py:182-182](), [tests/python/test_builtin_structural_tag_alignment.py:106-107](). |
| `"harmony"` | OpenAI gpt-oss | OpenAI internal format compatibility, supporting builtin tool parameters [python/xgrammar/builtin_structural_tag.py:87-100](), [tests/python/test_builtin_structural_tag_alignment.py:99-100](). |
| `"minimax"` | MiniMax-M2.5 | MiniMax specific tool dispatch and reasoning layouts [tests/python/test_builtin_structural_tag.py:22-22](), [tests/python/test_builtin_structural_tag_alignment.py:103-103](). |
| `"glm_4_7"` | GLM-4.7 | GLM tool calling patterns and thinking tokens [tests/python/test_builtin_structural_tag.py:17-17](), [tests/python/test_builtin_structural_tag_alignment.py:104-105](). |
| `"cohere"` | Command R+ / CMD5 | Cohere Melody / CMD5 XML value formatting for tool calls [tests/python/test_builtin_structural_tag_alignment.py:110-111](). |
| `"exaone"` | EXAONE-4.0 | LG AI Research EXAONE reasoning and tool block structures [tests/python/test_builtin_structural_tag_alignment.py:112-118](). |

Title: Natural Language Space to Model Entity Space Mapping
```mermaid
graph TD
    NLSpace["Natural_Language_User_Space"] -->|ModelName: llama| CodeLlama["get_llama_structural_tag [tests/python/test_builtin_structural_tag.py:21]"]
    NLSpace -->|ModelName: qwen_3| CodeQwen["get_qwen_3_structural_tag [tests/python/test_builtin_structural_tag.py:26]"]
    NLSpace -->|ModelName: kimi| CodeKimi["get_kimi_structural_tag [tests/python/test_builtin_structural_tag.py:20]"]
    NLSpace -->|ModelName: deepseek_r1| CodeR1["get_deepseek_r1_structural_tag [tests/python/test_builtin_structural_tag.py:13]"]
    NLSpace -->|ModelName: harmony| CodeHarmony["get_harmony_structural_tag [tests/python/test_builtin_structural_tag.py:18]"]
    NLSpace -->|ModelName: cohere| CodeCohere["get_cohere_structural_tag [tests/python/test_builtin_structural_tag.py:12]"]
    
    CodeLlama --> TagOut["StructuralTag [python/xgrammar/builtin_structural_tag.py:40]"]
    CodeQwen --> TagOut
    CodeKimi --> TagOut
    CodeR1 --> TagOut
    CodeHarmony --> TagOut
    CodeCohere --> TagOut
```
Sources: [docs/structural_tag/tool_calling_and_reasoning.md:26-26](), [python/xgrammar/builtin_structural_tag.py:157-185](), [tests/python/test_builtin_structural_tag.py:11-28](), [tests/python/test_builtin_structural_tag_alignment.py:80-119]()

---

## Tool Choice and Reasoning Control

The execution policy for tools is governed by the `tool_choice` parameter [python/xgrammar/builtin_structural_tag.py:164-179](), [docs/structural_tag/tool_calling_and_reasoning.md:9-14]():

- `"auto"` (or `None`): The model chooses freely between text output, reasoning, and tool calls [python/xgrammar/builtin_structural_tag.py:168-169](), [docs/structural_tag/tool_calling_and_reasoning.md:11-11]().
- `"none"`: Disables all tool calls, restricting output to text and reasoning [python/xgrammar/builtin_structural_tag.py:170-170](), [docs/structural_tag/tool_calling_and_reasoning.md:14-14]().
- `"required"`: Requires the model to generate at least one valid tool call [python/xgrammar/builtin_structural_tag.py:171-171](), [docs/structural_tag/tool_calling_and_reasoning.md:12-12]().
- Forced Tool Dict (`{"type": "function", "function": {"name": ...}}` or builtin type): Forces the model to execute the designated tool [python/xgrammar/builtin_structural_tag.py:172-175]().
- Allowed Tools Dict (`{"type": "allowed_tools", ...}`): Filters available tools before enforcing a selection mode [python/xgrammar/builtin_structural_tag.py:176-179]().

The `reasoning` parameter (boolean, default `True`) controls whether model reasoning blocks are activated [python/xgrammar/builtin_structural_tag.py:180-185](), [docs/structural_tag/tool_calling_and_reasoning.md:50-50](). For models that enforce mandatory reasoning, setting `reasoning=False` forces an empty reasoning block [python/xgrammar/builtin_structural_tag.py:184-185](). The legacy `force_reasoning` parameter is deprecated [python/xgrammar/builtin_structural_tag.py:186-189]().

Sources: [python/xgrammar/builtin_structural_tag.py:164-196](), [docs/structural_tag/tool_calling_and_reasoning.md:9-16]()

---

## Usage Examples

### Generating a Structural Tag for Llama with Function Tools

```python
from xgrammar import get_model_structural_tag, Grammar

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "parameters": {
                "type": "object",
                "properties": {"location": {"type": "string"}},
            },
        },
    }
]

structural_tag = get_model_structural_tag("llama", tools=tools)
grammar = Grammar.from_structural_tag(structural_tag)
```
Sources: [docs/structural_tag/tool_calling_and_reasoning.md:64-89](), [python/xgrammar/builtin_structural_tag.py:67-81]()

### Configuring Built-in Tools for Harmony Models

```python
structural_tag = get_model_structural_tag(
    "harmony",
    tools=[
        {
            "type": "web_search_preview",
            "name": "browser.search",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        }
    ],
)
```
Sources: [docs/structural_tag/tool_calling_and_reasoning.md:92-117](), [python/xgrammar/builtin_structural_tag.py:87-100]()

Sources: [python/xgrammar/builtin_structural_tag.py:31-100](), [docs/structural_tag/tool_calling_and_reasoning.md:60-118]()

---

# Page: Grammar Processing Pipeline

# Grammar Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/grammar_functor.cc](cpp/grammar_functor.cc)
- [cpp/grammar_functor.h](cpp/grammar_functor.h)
- [cpp/grammar_parser.h](cpp/grammar_parser.h)

</details>



## Purpose and Scope

This document provides a high-level examination of the grammar processing pipeline in `xgrammar`. It traces how grammar definitions from diverse input formats—such as EBNF, JSON Schema, Regex, and Structural Tags—are parsed, optimized, converted into finite state machines, and precomputed into adaptive token masks ready for LLM inference.

As a parent page, this section outlines the overarching architecture and data flow. For detailed technical specifications on each stage, please refer to the respective child pages:
- [EBNF Parser and Grammar Construction](#7.1) — Explains `EBNFLexer`, `ParseEBNF`, macro functions, and `GrammarBuilder` usage [cpp/grammar_parser.h:17-103]().
- [Grammar Optimization Passes](#7.2) — Documents the `GrammarOptimizer` pipeline passes and structural analyzers [cpp/grammar_functor.h:34-85]().
- [Finite State Machine Generation](#7.3) — Details FSM construction, NFA generation, subset construction, minimization, and `CompactFSM` storage [cpp/fsm.h:33-228]().
- [Adaptive Token Mask Precomputation](#7.4) — Explains how `AdaptiveTokenMask` objects are precomputed for tokenizer integration.

For runtime matching using compiled grammars, see [Runtime Matching Engine](#8).

Sources: [cpp/grammar_parser.h:1-107](), [cpp/grammar_functor.h:1-187]()

## Pipeline Overview

The grammar processing pipeline bridges high-level user specifications (Natural Language / Schema Space) with low-level executable data structures (Code Entity Space). The system ingests text representations, builds a CSR-style internal AST via `GrammarBuilder`, applies optimization passes, compiles finite state machines, and precomputes token masks.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["InputFormats<br/>(EBNF, JSON Schema, Regex, Structural Tags)"]
    end

    subgraph "ConversionAndParsing"
        Convert["FormatConverters<br/>(JSONSchemaConverter, etc.)"]
        Lexer["EBNFLexer::Tokenize"]
        Parser["ParseEBNF"]
        Builder["GrammarBuilder"]
    end

    subgraph "NormalizationAndOptimization"
        Mutator["GrammarMutator / GrammarFunctor"]
        Optimizer["GrammarOptimizer<br/>(Inliner, Fuser, DCE)"]
    end

    subgraph "CompilationAndExecution"
        FSM["FSMConstruction<br/>(NFA -> DFA -> CompactFSM)"]
        Masks["AdaptiveTokenMaskPrecomputation"]
        Cache["ThreadSafeLRU / CompiledGrammar"]
    end

    Input --> Convert
    Convert --> Lexer
    Lexer --> Parser
    Parser --> Builder
    Builder --> Mutator
    Mutator --> Optimizer
    Optimizer --> FSM
    FSM --> Masks
    Masks --> Cache
    Cache --> Compiled["CompiledGrammarObject"]
```
**Title**: Complete Grammar Processing Data Flow

Sources: [cpp/grammar_parser.cc:28-104](), [cpp/grammar_functor.cc:47-188](), [cpp/grammar_builder.h:26-164]()

## Stage 1: EBNF Parser and Grammar Construction

The parsing stage ingests EBNF text and constructs an Abstract Syntax Tree (AST) using a Compact Sparse Row (CSR)-style storage format within `Grammar::Impl`. 

Lexical analysis is performed by `EBNFLexer` [cpp/grammar_parser.h:17-87](), which recognizes rule definitions, string literals, character classes, and special attribute blocks (such as `max_tokens`, `capture`, `lazy`, and `temperature`) [cpp/grammar_parser.h:55-81](). The parser `ParseEBNF` [cpp/grammar_parser.h:103-103]() processes these tokens and drives `GrammarBuilder` to construct rule bodies and handle macro functions like `TagDispatch`, `Token`, `ExcludeToken`, and `TokenTagDispatch`.

For details on tokenization rules, macro handling, and AST construction, see [EBNF Parser and Grammar Construction](#7.1).

Sources: [cpp/grammar_parser.h:17-107](), [cpp/grammar_builder.h:26-164]()

## Stage 2: Grammar Optimization Passes

Once the initial grammar is constructed, it undergoes a series of normalization and optimization passes. These passes are implemented as subclasses of `GrammarFunctor` [cpp/grammar_functor.h:34-35]() and `GrammarMutator` [cpp/grammar_functor.cc:47-48](), enabling transformations such as subgrammar merging via `SubGrammarAdderImpl` [cpp/grammar_functor.cc:47-88](), rule unions via `GrammarUnionFunctorImpl` [cpp/grammar_functor.cc:132-153](), and concatenations via `GrammarConcatFunctorImpl` [cpp/grammar_functor.cc:169-188]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        BaseGrammar["Grammar Object"] --> Functor["GrammarFunctor / GrammarMutator"]
        Functor --> SubAdd["SubGrammarAdderImpl"]
        Functor --> Union["GrammarUnionFunctorImpl"]
        Functor --> Concat["GrammarConcatFunctorImpl"]
        SubAdd --> Optimized["Optimized Grammar AST"]
        Union --> Optimized
        Concat --> Optimized
    end
```
**Title**: Grammar Mutator and Functor Processing Workflow

| Component | Role | Code Reference |
|-----------|------|----------------|
| `SubGrammarAdderImpl` | Merges subgrammar rules into a main builder while remapping rule IDs. | [cpp/grammar_functor.cc:47-88]() |
| `GrammarUnionFunctorImpl` | Combines multiple grammars into a single choice-based root rule. | [cpp/grammar_functor.cc:132-153]() |
| `GrammarConcatFunctorImpl` | Concatenates multiple grammars in sequential order. | [cpp/grammar_functor.cc:169-188]() |
| `GrammarFunctor` | Template base class for visitors and mutators across expression types. | [cpp/grammar_functor.h:34-35]() |

For detailed documentation on each optimizer pass, see [Grammar Optimization Passes](#7.2).

Sources: [cpp/grammar_functor.cc:47-188](), [cpp/grammar_functor.h:34-164]()

## Stage 3: Finite State Machine Generation

To achieve high-performance runtime validation, grammar expressions are compiled into Finite State Machines (FSMs). The core FSM architecture utilizes `FSM` [cpp/fsm.h:204-204]() and `FSMEdge` [cpp/fsm.h:33-33]() structures to represent state transitions over character ranges, rule references, and tokens.

1. **NFA Generation**: Grammar expressions are translated into Non-deterministic Finite Automata.
2. **Subset Construction**: NFAs are converted into Deterministic Finite Automata (DFAs).
3. **Hopcroft Minimization**: DFAs are minimized to reduce the state space.
4. **CompactFSM Format**: Minimized DFAs are serialized into a cache-friendly `CompactFSM` [cpp/fsm.h:198-198]() container using `Compact2DArray` [cpp/fsm.h:22-22]().

```mermaid
classDiagram
    class Rule {
      +string name
      +int32_t body_expr_id
      +int32_t lookahead_assertion_id
      +bool is_lazy
      +float temperature
    }
    class GrammarBuilder {
      +AddRule(Rule rule)
      +AddSequence(vector~int32_t~ elements)
      +AddChoices(vector~int32_t~ choices)
      +AddRepeat(int32_t ref_rule_id, int32_t min, int32_t max)
    }
    class FSMEdge {
      +int32_t min
      +int32_t max
      +int32_t target
      +IsCharRange()
      +IsRuleRef()
      +IsToken()
    }
    class FSM {
      +NumStates()
      +GetEdges(int state)
      +ToCompact()
    }
    GrammarBuilder ..> Rule : configures
    FSM *-- FSMEdge : contains
```
**Title**: Grammar Rule and FSM Entity Relationships

For detailed algorithms and data structures, see [Finite State Machine Generation](#7.3).

Sources: [cpp/grammar_builder.h:26-192](), [cpp/fsm.h:33-228]()

## Stage 4: Adaptive Token Mask Precomputation

The final phase of compilation precomputes `AdaptiveTokenMask` objects. This subsystem bridges the grammar state machine with the LLM tokenizer vocabulary. 

Key techniques include:
- **First-Character Filtering**: Prunes vocabulary tokens using character-level bitsets.
- **Token Edge Fast Paths**: Optimizes matching for multi-byte tokens.
- **Lookahead Assertions & LCP Optimization**: Uses Longest Common Prefix matching to avoid redundant parsing during lookahead simulation.
- **Categorization**: Classifies vocabulary tokens into accepted, rejected, or uncertain states for efficient runtime bitmask assembly.

For detailed information on mask precomputation strategies and caching, see [Adaptive Token Mask Precomputation](#7.4).

Sources: [cpp/grammar_parser.cc:28-33](), [cpp/grammar_functor.cc:47-88]()

---

# Page: EBNF Parser and Grammar Construction

# EBNF Parser and Grammar Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/grammar_builder.cc](cpp/grammar_builder.cc)
- [cpp/grammar_builder.h](cpp/grammar_builder.h)
- [cpp/grammar_parser.cc](cpp/grammar_parser.cc)
- [cpp/grammar_printer.cc](cpp/grammar_printer.cc)

</details>



This page explains the EBNF (Extended Backus-Naur Form) parser implementation in XGrammar, which translates grammar specification strings into internal `Grammar` objects. The parsing system is implemented in C++ and comprises two main components: `EBNFLexer` for tokenization and `EBNFParser` for syntactic analysis and AST translation via `GrammarBuilder`.

## Architecture Overview

The EBNF parser uses a two-phase compilation architecture consisting of lexical analysis (converting character streams into token streams via `EBNFLexer::Impl`) and syntactic analysis (using recursive descent parsing in `EBNFParser` to construct the grammar representation via `GrammarBuilder`) [cpp/grammar_parser.cc:28-63]().

**Parser Architecture and Code Entities**

```mermaid
graph TB
    Input["EBNF String"]
    Lexer["xgrammar::EBNFLexer::Impl"]
    Tokens["Token Stream"]
    Parser["xgrammar::EBNFParser"]
    Builder["xgrammar::GrammarBuilder"]
    Grammar["xgrammar::Grammar"]
    
    Input --> Lexer
    Lexer --> Tokens
    Tokens --> Parser
    Parser --> Builder
    Builder --> Grammar
    
    subgraph "Lexical Phase"
        Lexer
        Tokens
    end
    
    subgraph "Syntactic Phase"
        Parser
        Builder
    end
```

Sources: [cpp/grammar_parser.cc:28-63]()

**Data Flow Through Parser Components**

```mermaid
graph LR
    Input["EBNF String<br/>root ::= [a-z]+"]
    
    subgraph "xgrammar::EBNFLexer::Impl"
        Tokenize["Tokenize()"]
        NextToken["NextToken()"]
        ParseString["ParseStringToken()"]
        ParseChar["ParseCharClassToken()"]
        ParseInt["ParseIntegerToken()"]
    end
    
    subgraph "xgrammar::EBNFParser"
        InitRules["InitRuleNames()"]
        ParseRule["ParseRule()"]
        ParseChoices["ParseChoices()"]
        ParseSeq["ParseSequence()"]
        ParseElem["ParseElement()"]
        ParseQuant["ParseElementWithQuantifier()"]
    end
    
    subgraph "xgrammar::GrammarBuilder"
        AddRule["AddRule()"]
        AddCharClass["AddCharacterClass()"]
        AddSeq["AddSequence()"]
        AddChoices["AddChoices()"]
    end
    
    Output["Grammar::Impl<br/>CSR representation"]
    
    Input --> Tokenize
    Tokenize --> NextToken
    NextToken --> ParseString
    NextToken --> ParseChar
    NextToken --> ParseInt
    
    ParseChar --> InitRules
    InitRules --> ParseRule
    ParseRule --> ParseChoices
    ParseChoices --> ParseSeq
    ParseSeq --> ParseElem
    ParseElem --> ParseQuant
    
    ParseQuant --> AddCharClass
    AddCharClass --> AddSeq
    AddSeq --> AddChoices
    AddChoices --> AddRule
    AddRule --> Output
```

Sources: [cpp/grammar_parser.cc:28-63]()

## Token Types and Lexical Structure

The `EBNFLexer::Token` structure represents individual lexical units with line and column position data for error diagnostics [cpp/grammar_parser.h:55-81](). Tokens encapsulate rule attributes such as `max_tokens`, `capture_name`, and `is_lazy`.

| Token Type | Example | Description |
|------------|---------|-------------|
| `StringLiteral` | `"hello"` | String enclosed in double quotes [cpp/grammar_parser.h:20-52]() |
| `IntegerLiteral` | `42`, `-10` | Signed integer value [cpp/grammar_parser.h:20-52]() |
| `BooleanLiteral` | `true`, `false` | Boolean value [cpp/grammar_parser.h:20-52]() |
| `Identifier` | `my_rule` | Reference to a rule or macro name [cpp/grammar_parser.h:20-52]() |
| `RuleName` | `root` before `::=` | Name of a rule definition [cpp/grammar_parser.h:20-52]() |
| `CharInCharClass` | `a` in `[a-z]` | Character inside a character class [cpp/grammar_parser.h:20-52]() |
| `EscapeInCharClass` | `\d` in `[\d]` | Escape sequence in character class [cpp/grammar_parser.h:20-52]() |
| `LParen`, `RParen` | `(`, `)` | Grouping parentheses [cpp/grammar_parser.h:20-52]() |
| `LBrace`, `RBrace` | `{`, `}` | Repetition range delimiters [cpp/grammar_parser.h:20-52]() |
| `Pipe` | `\|` | Choice operator [cpp/grammar_parser.h:20-52]() |
| `Star`, `Plus`, `Question` | `*`, `+`, `?` | Quantifiers [cpp/grammar_parser.h:20-52]() |
| `Assign` | `::=` | Rule assignment operator [cpp/grammar_parser.h:20-52]() |
| `LookaheadLParen` | `(=` | Lookahead assertion start [cpp/grammar_parser.h:20-52]() |

Sources: [cpp/grammar_parser.h:20-52](), [cpp/grammar_parser.h:55-81]()

## EBNFLexer Implementation and Rule Attributes

The `EBNFLexer::Impl` class manages lexical scanning, handling whitespace skipping, comment removal (`#`), and unicode escape sequence parsing [cpp/grammar_parser.cc:83-100]().

**Lexer Subsystem and Methods**

```mermaid
graph TB
    subgraph "xgrammar::EBNFLexer::Impl"
        Input["input_"]
        Cursor["cur_"]
        Line["cur_line_"]
        Column["cur_column_"]
        NextToken["NextToken()"]
        ParseIdent["ParseIdentifierOrBooleanToken()"]
        ParseStr["ParseStringToken()"]
        ParseChar["ParseCharClassToken()"]
        ParseInt["ParseIntegerToken()"]
        ConsumeSpace["ConsumeSpace()"]
        ReportError["ReportLexerError()"]
    end
    
    NextToken --> ParseIdent
    NextToken --> ParseStr
    NextToken --> ParseChar
    NextToken --> ParseInt
    NextToken --> ConsumeSpace
    ParseIdent --> ReportError
```

Sources: [cpp/grammar_parser.cc:28-63]()

### Rule Attributes and Metadata

Rule definitions support an optional attribute block preceding `::=`, such as `name[max_tokens=10, capture="x", lazy] ::= ...` [cpp/grammar_parser.cc:149-157](). Supported attributes include:
- `max_tokens`: Token budget constraint attached to the rule [cpp/grammar_parser.cc:189]().
- `max_chars`: Character budget constraint attached to the rule [cpp/grammar_parser.cc:190]().
- `capture`: Name for captured output segments [cpp/grammar_parser.cc:195]().
- `lazy`: Marks the rule for lazy evaluation [cpp/grammar_parser.cc:186]().
- `temperature`: Sampling temperature for the rule [cpp/grammar_parser.cc:187-188]().
- `capture_hidden_suffix_bytes` / `capture_hidden_stop_bytes`: Boundary management metadata [cpp/grammar_parser.cc:191-192]().

Sources: [cpp/grammar_parser.cc:149-196]()

## EBNFParser Implementation

The `EBNFParser` class executes a recursive descent parsing algorithm over the token stream generated by the lexer [cpp/grammar_parser.cc:427-538]().

### Parsing Algorithm

Parsing is performed in two passes:
1. **Rule Name Collection**: Scans all tokens to register rule names, enabling forward references [cpp/grammar_parser.cc:1164-1179]().
2. **Rule Body Parsing**: Parses rule expressions via `ParseRule()`, `ParseChoices()`, `ParseSequence()`, `ParseElementWithQuantifier()`, and `ParseElement()` [cpp/grammar_parser.cc:496-554](), [cpp/grammar_parser.cc:712-724](), [cpp/grammar_parser.cc:914-957](), [cpp/grammar_parser.cc:1181-1203]().

Sources: [cpp/grammar_parser.cc:496-554](), [cpp/grammar_parser.cc:712-724](), [cpp/grammar_parser.cc:914-957](), [cpp/grammar_parser.cc:1164-1203]()

## Grammar Construction via GrammarBuilder

The parser interfaces directly with `GrammarBuilder` to build the internal Compressed Sparse Row (CSR) representation of grammar expressions and rules [cpp/grammar_builder.cc:20-245]().

| GrammarBuilder Method | Purpose | Source Reference |
|-----------------------|---------|------------------|
| `AddByteString(str)` | Add string literal expression | [cpp/grammar_builder.cc:75-84]() |
| `AddCharacterClass(elements, negated)` | Add character class expression | [cpp/grammar_builder.cc:109-122]() |
| `AddCharacterClassStar(elements, negated)` | Add optimized `[...]⋆` expression | [cpp/grammar_builder.cc:124-137]() |
| `AddSequence(elements)` | Add concatenation expression | [cpp/grammar_builder.cc:162-166]() |
| `AddChoices(choices)` | Add alternative choices expression | [cpp/grammar_builder.cc:168-172]() |
| `AddRuleRef(rule_id)` | Add rule reference expression | [cpp/grammar_builder.cc:155-160]() |
| `AddRule(name, body_id)` | Register a complete rule | [cpp/grammar_builder.cc:175-180]() |

Sources: [cpp/grammar_builder.h:26-213](), [cpp/grammar_builder.cc:20-245]()

## Character Class Parsing and Quantifier Transformations

Character classes support ranges, individual characters, and negation (`[^...]`) [cpp/grammar_parser.cc:574-625]().

### Quantifier Transformation Strategies

Quantifiers are rewritten into equivalent recursive rule structures or optimized FSM nodes:
- `*` (Star): Transformed into `rule ::= "" | base rule` [cpp/grammar_parser.cc:726-751]()
- `+` (Plus): Transformed into `rule ::= base rule | base` [cpp/grammar_parser.cc:753-765]()
- `?` (Question): Transformed into `rule ::= "" | base` [cpp/grammar_parser.cc:767-773]()
- `{n,m}` (Repetition Range): Handled via `HandleRepetitionRange()` using unrolling for small ranges and `AddRepeat()` for large bounds [cpp/grammar_parser.cc:775-830]()

Sources: [cpp/grammar_parser.cc:574-625](), [cpp/grammar_parser.cc:712-830]()

## Macro System and TagDispatch

Special macros enable high-level control constructs for tool calling and structural formatting:
- `TagDispatch`: Encodes tag-rule routing pairs, loops, and exclusion strings via `AddTagDispatch` [cpp/grammar_parser.cc:1046-1136](), [cpp/grammar_builder.cc:174-190]().
- `Token`: Matches specific token IDs via `AddTokenSet` [cpp/grammar_builder.cc:143-147]().
- `ExcludeToken`: Matches any token except specified IDs via `AddExcludeTokenSet` [cpp/grammar_builder.cc:149-153]().
- `TokenTagDispatch`: Token-level tag dispatching based on trigger tokens [cpp/grammar_builder.cc:192-204]().

Sources: [cpp/grammar_parser.cc:960-1136](), [cpp/grammar_builder.cc:130-204]()

## Error Handling

The parser reports syntax and lexer errors with precise line and column numbers computed by `EBNFLexer::Impl` [cpp/grammar_parser.cc:103-109](), [cpp/grammar_parser.cc:556-563](). Common errors include undefined rule references [cpp/grammar_parser.cc:1175-1178](), duplicate rule definitions [cpp/grammar_parser.cc:1170-1173](), and invalid character class bounds [cpp/grammar_parser.cc:614-616]().

Sources: [cpp/grammar_parser.cc:103-109](), [cpp/grammar_parser.cc:556-563](), [cpp/grammar_parser.cc:614-616](), [cpp/grammar_parser.cc:1170-1178]()

---

# Page: Grammar Optimization Passes

# Grammar Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/grammar_functor.cc](cpp/grammar_functor.cc)
- [cpp/grammar_functor.h](cpp/grammar_functor.h)
- [cpp/grammar_parser.h](cpp/grammar_parser.h)
- [tests/cpp/test_repetition_range.cc](tests/cpp/test_repetition_range.cc)

</details>



This page documents the `GrammarOptimizer` pipeline, a series of transformation passes that convert raw EBNF-parsed grammars into a normalized, efficient representation. These passes are implemented using the `GrammarFunctor` architecture and are executed sequentially during grammar compilation to improve runtime matching performance and reduce memory overhead.

## Overview

The `GrammarOptimizer` transforms the internal `Grammar` representation (stored in a CSR-style format) through a series of functors. Each pass visits the grammar's abstract syntax tree (AST) and either mutates it into a new form or performs semantic analysis. [cpp/grammar_functor.cc:47-88](), [cpp/grammar_functor.h:33-85]()

The pipeline serves several critical functions:
- **Normalization**: Reducing complex EBNF constructs (like nested quantifiers) into a canonical structure. [cpp/grammar_functor.h:167-181]()
- **Efficiency**: Inlining simple rules to reduce recursion and fusing byte strings to speed up matching. [cpp/grammar_functor.cc:498-503](), [cpp/grammar_functor.cc:1100-1105]()
- **Analysis**: Identifying nullable rules (rules that can match the empty string) and lookahead constraints. [cpp/grammar_functor.cc:857-865](), [cpp/grammar_functor.cc:681-685]()
- **FSM Generation**: Converting rule bodies into Finite State Machines (FSMs) for high-performance execution. [cpp/grammar_compiler.cc:20-24]()

Sources: [cpp/grammar_functor.cc:1-88](), [cpp/grammar_functor.h:1-85]()

## GrammarFunctor Architecture

The optimization framework relies on two primary base classes that implement the visitor pattern:

1.  **`GrammarFunctor<T, ReturnType>`**: The base template. `T` is the return type of individual expression visits (usually `int32_t` for the new expression ID), and `ReturnType` is the result of the `Apply` method. [cpp/grammar_functor.h:33-85]()
2.  **`GrammarMutator`**: A type alias for `GrammarFunctor<int32_t, Grammar>`. It is used for passes that transform one grammar into another. [cpp/grammar_functor.h:237-237]()
3.  **`GrammarVisitor<ReturnType>`**: A type alias for `GrammarFunctor<void, ReturnType>`. It is used for analysis passes that do not modify the grammar (e.g., finding used rules). [cpp/grammar_functor.h:239-239]()

### System Entity Mapping

The following diagram bridges the high-level optimization concepts to the specific C++ classes and data structures used in the codebase.

**Optimization Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Pass["Optimization Pass"]
        AST["Grammar AST"]
        Builder["Grammar Builder"]
    end

    subgraph "Code Entity Space (C++)"
        Pass --> GF["xgrammar::GrammarFunctor"]
        AST --> GE["xgrammar::Grammar::Impl::GrammarExpr"]
        Builder --> GB["xgrammar::GrammarBuilder"]
        
        GF --> |"Visits"| GE
        GF --> |"Uses"| GB
        GB --> |"Produces"| G["xgrammar::Grammar"]
    end
```
Sources: [cpp/grammar_functor.h:33-85](), [cpp/grammar_functor.cc:47-88](), [cpp/grammar_builder.h:20-30]()

---

## Optimization Pipeline Passes

### 1. RootRuleRenamer
This pass ensures the entry point of the grammar is consistently named `"root"`. If the user-provided grammar uses a different name for the starting rule, this pass renames it to satisfy the expectations of the `GrammarCompiler`. [cpp/grammar_functor.cc:479-487]()

Sources: [cpp/grammar_functor.cc:479-487]()

### 2. ByteStringFuser
Consecutive `kByteString` expressions within a sequence are merged into a single `kByteString`. This reduces the number of steps the `GrammarMatcher` must take during runtime string matching by processing larger chunks of literal text at once. [cpp/grammar_functor.cc:1100-1105]()
Sources: [cpp/grammar_functor.cc:1100-1150]()

### 3. RuleInliner
Replaces references to simple rules with the rule's actual body. 
- **Criteria**: A rule is inlined if it is a simple choice of sequences and does not contain recursive references. [cpp/grammar_functor.cc:505-520]()
- **Purpose**: Reduces the overhead of rule stack management and prediction steps in the Earley parser. [cpp/grammar_functor.cc:498-503]()
Sources: [cpp/grammar_functor.cc:498-579]()

### 4. RepetitionRangeExpander
Handles fixed-range quantifiers like `{n, m}` and repetitions.
- **Expansion**: Fixed repetitions (e.g., `a{3}`) are expanded into sequences (`a a a`). [cpp/grammar_functor.cc:1200-1250]()
- **Thresholds**: For repetitions with a lower bound above `kUnzipThreshold` (128), the expander creates a recursive structure to avoid excessive memory usage in the expression data. [tests/cpp/test_repetition_range.cc:19-25]()
Sources: [cpp/grammar_functor.cc:1200-1270](), [tests/cpp/test_repetition_range.cc:1-25]()

### 5. DeadCodeEliminator
Removes any rules that are not reachable from the `"root"` rule.
- **Process**: It uses a `UsedRulesAnalyzer` (a BFS traversal) to identify reachable rules and then rebuilds the grammar excluding the orphans. [cpp/grammar_functor.cc:585-610]()
Sources: [cpp/grammar_functor.cc:630-679]()

### 6. LookaheadAssertionAnalyzer
Identifies rules that are always followed by a specific static pattern and attaches that pattern as a `lookahead_assertion`.
- **Optimization**: This allows the `GrammarMatcher` to reject tokens early if they satisfy the current rule but violate the immediate future context. [cpp/grammar_functor.cc:681-685]()
Sources: [cpp/grammar_functor.cc:681-803]()

### 7. AllowEmptyRuleAnalyzer
Analyzes the grammar to find "nullable" rules—rules that can match an empty string (ε).
- **Implementation**: It uses a fixed-point iteration over the rule reference graph to propagate nullability. [cpp/grammar_functor.cc:857-880]()
- **Importance**: Nullable rules require special handling in the Earley parser's `Predict` and `Complete` steps to avoid missing valid transitions that skip these rules. [cpp/grammar_functor.cc:900-920]()
Sources: [cpp/grammar_functor.cc:857-957]()

### 8. RepetitionNormalizer
Converts high-level quantifiers into canonical recursive rule structures during the transformation phase. For example, `a*` is transformed into a rule structure that is easier for the FSM builder to process. [cpp/grammar_functor.cc:94-98]()
Sources: [cpp/grammar_functor.cc:94-98]()

---

## Data Flow and Execution

The optimization pipeline is typically invoked during the compilation phase. The following diagram illustrates how a raw grammar moves through these passes.

**Optimization Data Flow**
```mermaid
graph LR
    Raw["Raw xgrammar::Grammar<br/>(from EBNF Parser)"] --> Renamer["xgrammar::RootRuleRenamer<br/>(Standardize Root)"]
    Renamer --> Fuser["xgrammar::ByteStringFuser<br/>(Merge Literals)"]
    Fuser --> Inline["xgrammar::RuleInliner<br/>(Reduce Indirection)"]
    Inline --> Expander["xgrammar::RepetitionRangeExpander<br/>(Expand Quantifiers)"]
    Expander --> Dead["xgrammar::DeadCodeEliminator<br/>(Clean up)"]
    Dead --> Lookahead["xgrammar::LookaheadAssertionAnalyzer<br/>(Early Rejection)"]
    Lookahead --> EmptyRule["xgrammar::AllowEmptyRuleAnalyzer<br/>(Handle Nullability)"]
    EmptyRule --> Normalizer["xgrammar::RepetitionNormalizer<br/>(Canonicalize Repetitions)"]
    Normalizer --> Final["Final Optimized Grammar"]

    subgraph "GrammarFunctor Hierarchy"
        direction LR
        GF["GrammarFunctor"] --- GM["GrammarMutator"]
        GF --- GV["GrammarVisitor"]
    end

    Renamer -- "inherits" --> GM
    Fuser -- "inherits" --> GM
    Inline -- "inherits" --> GM
    Expander -- "inherits" --> GM
    Dead -- "inherits" --> GM
    Lookahead -- "inherits" --> GM
    EmptyRule -- "inherits" --> GM
    Normalizer -- "inherits" --> GM
```
Sources: [cpp/grammar_functor.cc:53-72](), [cpp/grammar_functor.h:33-85](), [cpp/grammar_functor.h:237-239]()

### Summary Table of Optimization Impact

| Pass | Target | Primary Benefit |
| :--- | :--- | :--- |
| **RootRuleRenamer** | Root Rule Name | Consistency for compiler. [cpp/grammar_functor.cc:479-487]() |
| **ByteStringFuser** | Literal Strings | Increases throughput of literal matching. [cpp/grammar_functor.cc:1100-1105]() |
| **RuleInliner** | Rule References | Reduces Earley parser state transitions. [cpp/grammar_functor.cc:498-503]() |
| **RepetitionRangeExpander** | Quantifiers | Handles fixed-range repetitions efficiently. [tests/cpp/test_repetition_range.cc:19-25]() |
| **DeadCodeEliminator** | Unused Rules | Reduces memory footprint. [cpp/grammar_functor.cc:630-635]() |
| **LookaheadAssertionAnalyzer** | Token Filtering | Faster matching via early rejection. [cpp/grammar_functor.cc:681-685]() |
| **AllowEmptyRuleAnalyzer** | Nullable Rules | Correctness for ε-transitions in Earley parsing. [cpp/grammar_functor.cc:857-865]() |
| **RepetitionNormalizer** | Quantifiers | Canonical representation for FSM builder. [cpp/grammar_functor.cc:94-98]() |

Sources: [cpp/grammar_functor.cc:498-503](), [cpp/grammar_functor.cc:1100-1105](), [cpp/grammar_functor.cc:630-635](), [cpp/grammar_functor.cc:857-865](), [cpp/grammar_functor.cc:681-685](), [cpp/grammar_functor.cc:479-487](), [tests/cpp/test_repetition_range.cc:19-25](), [cpp/grammar_functor.cc:94-98]()

---

# Page: Finite State Machine Generation

# Finite State Machine Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/fsm.cc](cpp/fsm.cc)
- [cpp/fsm.h](cpp/fsm.h)
- [cpp/fsm_builder.cc](cpp/fsm_builder.cc)
- [cpp/fsm_builder.h](cpp/fsm_builder.h)
- [cpp/support/union_find_set.h](cpp/support/union_find_set.h)
- [tests/cpp/test_fsm.cc](tests/cpp/test_fsm.cc)
- [tests/cpp/test_fsm_builder.cc](tests/cpp/test_fsm_builder.cc)
- [tests/python/test_grammar_fsm_builder.py](tests/python/test_grammar_fsm_builder.py)
- [tests/python/test_grammar_regex_macro.py](tests/python/test_grammar_regex_macro.py)

</details>



## Purpose and Scope

This page documents the Finite State Machine (FSM) generation system in xgrammar, which converts grammar expressions into efficient automata for pattern matching. FSM generation is a core component of the compilation pipeline that transforms high-level grammar rules into low-level state machines optimized for token validation.

The system supports Non-deterministic Finite Automata (NFA) generation, epsilon simplification, subset construction for DFA conversion, Hopcroft's algorithm for DFA minimization, and conversion into the optimized `CompactFSM` format used during runtime matching.

---

## Overview: FSM Construction Pipeline

The FSM generation process follows a classic automata theory pipeline with specialized optimizations for Unicode and memory efficiency. High-level grammar expressions are compiled into mutable NFAs, converted to DFAs via subset construction, minimized, and packed into `CompactFSM` objects.

### Pipeline Data Flow

```mermaid
flowchart TD
    GrammarExpr["GrammarExpr\ncpp/grammar_impl.h"] -->|GrammarFSMBuilder| NFA["FSM\ncpp/fsm.h: FSM"]
    NFA -->|FSM::ToDFA| DFA["FSM\ncpp/fsm.h: FSM"]
    DFA -->|FSM::MinimizeDFA| MinDFA["FSM\ncpp/fsm.h: FSM"]
    MinDFA -->|FSM::ToCompact| CompactFSM["CompactFSM\ncpp/fsm.h: CompactFSM"]
    
    subgraph Builders["Builders (cpp/fsm_builder.cc)"]
        Trie["TrieFSMBuilder::Build"]
        Regex["RegexFSMBuilder::Build"]
        Grammar["GrammarFSMBuilder"]
        TagDisp["GrammarFSMBuilder::TagDispatch"]
    end
    
    Trie -.-> NFA
    Regex -.-> NFA
    Grammar -.-> NFA
    TagDisp -.-> NFA
```

Sources: `[cpp/fsm.cc:815-1141]()`, `[cpp/fsm_builder.cc:192-212]()`, `[cpp/fsm_builder.h:50-88]()`, `[cpp/fsm_builder.cc:315-350]()`

---

## FSM Data Structures and Code Entities

The FSM implementation revolves around several primary C++ classes and structures defined in `cpp/fsm.h` and `cpp/fsm.cc`.

### Class Architecture and System Mapping

```mermaid
classDiagram
    class FSMImplBase {
        #ContainerType edges_
        #vector_int32_t edge_aux_data_
        +NumStates() int
        +EdgesToString() string
        +GetEpsilonClosure() void
    }
    
    class FSM {
        +AddEdge() void
        +AddEpsilonEdge() void
        +ToDFA() FSM
        +MinimizeDFA() FSM
        +ToCompact() CompactFSM
    }
    
    class CompactFSM {
        -Compact2DArray_FSMEdge_ edges_
        +ToFSM() FSM
    }
    
    class FSMEdge {
        +int32_t min
        +int32_t max
        +int32_t target
        +IsCharRange() bool
        +IsEpsilon() bool
        +IsRuleRef() bool
    }

    FsmithBase <|-- FSM : inherits
    FsmithBase <|-- CompactFSM : inherits
    FSM --> FSMEdge : contains
    CompactFSM --> FSMEdge : contains
```

Sources: `[cpp/fsm.h:33-142]()`, `[cpp/fsm.h:204-451]()`, `[cpp/fsm.cc:41-91]()`

### FSMEdge Specification

`FSMEdge` represents a transition between states. The `min` field encodes the transition type, while `max` and `target` provide auxiliary parameters or destination states `[cpp/fsm.h:33-59]()`:

| Edge Type | `min` Value | `max` Value | Meaning |
|-----------|------------|-------------|---------|
| Character Range | ≥ 0 | character code | Accepts characters in range `[min, max]` `[cpp/fsm.h:41-42]()` |
| Epsilon | -1 | unused | Epsilon transition `[cpp/fsm.h:43-44]()` |
| Rule Reference | -2 | rule_id | Reference to another grammar rule `[cpp/fsm.h:45-46]()` |
| EOS | -3 | unused | End-of-string marker `[cpp/fsm.h:47-48]()` |
| Repeat Reference | -4 | aux_index | Index into `edge_aux_data` for repeat ranges `[cpp/fsm.h:49-52]()` |
| Token | -5 | aux_index | Index into `edge_aux_data` for token IDs `[cpp/fsm.h:53-55]()` |
| Exclude Token | -6 | aux_index | Index into `edge_aux_data` for excluded token IDs `[cpp/fsm.h:56-58]()` |

Sources: `[cpp/fsm.h:33-142]()`, `[cpp/fsm.h:145-178]()`

---

## Unicode Handling and UTF-8 Range Expansion

xgrammar supports full Unicode character ranges in FSMs by breaking down codepoint ranges into multi-byte UTF-8 transition sequences via `AddPackedUTF8RangeEdges` `[cpp/fsm_builder.cc:188-205]()`.

- **1-byte (ASCII)**: Directly added as a character range edge `[cpp/fsm_builder.cc:75-78]()`.
- **2-4 bytes**: Recursively decomposed into prefix-matched byte segments, allocating intermediate states to handle partial UTF-8 sequences correctly `[cpp/fsm_builder.cc:80-186]()`.
- **Packed Format**: Codepoints are packed left-aligned into a `uint32_t` representation `(byte0 << 24) | (byte1 << 16) | (byte2 << 8) | byte3` during range processing `[cpp/fsm_builder.h:20-29]()`.

Sources: `[cpp/fsm_builder.cc:60-205]()`, `[cpp/fsm_builder.h:20-38]()`

---

## Subset Construction: NFA to DFA Conversion

The subset construction algorithm transforms NFAs into deterministic finite automata by grouping sets of NFA states reachable via epsilon closures.

### Implementation Details
- **Epsilon Closure**: Computed using `GetEpsilonClosure()`, which traverses all outgoing `kEpsilon` edges from a given state set `[cpp/fsm.cc:157-176]()`.
- **DFA State Generation**: The `ToDFA()` method maps sets of NFA states to unique DFA state identifiers, avoiding redundant state combinations using hash maps and work queues.
- **Transition Merging**: Overlapping character ranges and transitions are merged to ensure determinism.

Sources: `[cpp/fsm.cc:815-1141]()`

---

## DFA Minimization: Hopcroft's Algorithm

After subset construction, DFAs undergo minimization to merge equivalent states using Hopcroft's algorithm.

- **Initial Partition**: Splits states into accepting and non-accepting partitions `[cpp/fsm.cc:1143-1160]()`.
- **Refinement**: Iteratively refines partitions by testing whether transitions lead to different partitions.
- **Union-Find Set**: Utilizes `UnionFindSet` to manage and merge state partitions efficiently during refinement `[cpp/support/union_find_set.h:18-101]()`.

Sources: `[cpp/fsm.cc:1143-1391]()`, `[cpp/support/union_find_set.h:18-101]()`

---

## Specialized FSM Builders

Several builder classes construct FSMs for specific grammar constructs:
- **TrieFSMBuilder**: Builds prefix trees for token/string literals and can add back-edges for Aho-Corasick matching `[cpp/fsm_builder.h:93-115]()`.
- **RegexFSMBuilder**: Converts regular expression strings into FSMs, supporting case insensitivity (`(?i)`) and forbidden character filtering `[cpp/fsm_builder.h:50-88]()`.
- **TagDispatch / TokenTagDispatch**: Constructs specialized dispatch FSMs for structural tag routing and tool-calling triggers `[cpp/fsm_builder.cc:315-350]()`.

Sources: `[cpp/fsm_builder.cc:262-350]()`, `[cpp/fsm_builder.h:50-115]()`

---

## CompactFSM Format and Serialization

Once an FSM is finalized and minimized, it is converted to `CompactFSM` for production matching.

- **Compact2DArray**: Stores all edges in a single contiguous memory block where each row corresponds to a state's edge list `[cpp/fsm.cc:88-91]()`.
- **Edge Sorting**: Edges are sorted to enable fast binary search lookups during runtime matching `[cpp/fsm.cc:278-283]()`.
- **Serialization**: FSM structures can be serialized/deserialized via `picojson`, persisting states, edges, and `edge_aux_data` `[cpp/fsm.cc:1652-1678]()`.

Sources: `[cpp/fsm.h:334-451]()`, `[cpp/fsm.cc:257-339]()`, `[cpp/fsm.cc:1652-1678]()`

---

# Page: Adaptive Token Mask Precomputation

# Adaptive Token Mask Precomputation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/grammar_compiler.cc](cpp/grammar_compiler.cc)
- [cpp/suffix_automata.cc](cpp/suffix_automata.cc)
- [cpp/suffix_automata.h](cpp/suffix_automata.h)
- [tests/python/test_token_edge.py](tests/python/test_token_edge.py)

</details>



## Purpose and Scope

This document describes the adaptive token mask precomputation system, a core optimization in XGrammar that determines which tokens can be accepted or rejected at each grammar state before runtime. This precomputation happens during grammar compilation and enables efficient token filtering during LLM generation.

For information about the overall grammar compilation pipeline, see [Grammar Compilation](2.2). For runtime usage of these masks, see [Token Bitmask Generation](8.3).

Sources: [cpp/grammar_compiler.cc:40-145]()

## Architecture Overview

The adaptive token mask precomputation system operates during grammar compilation to create efficient token acceptance/rejection data structures for each parser state. The system divides the vocabulary into three categories for each state: definitely accepted tokens, definitely rejected tokens, and uncertain tokens (whose acceptance depends on parent rule context).

The precomputation is primarily handled by the `GrammarMatcherForTokenMaskCache` class [cpp/grammar_compiler.cc:40-42](), which extends the `EarleyParser` [cpp/grammar_compiler.cc:40-40]() to simulate token matching against the grammar.

```mermaid
graph TB
    subgraph "CompilationPhaseCodeEntitySpace"
        Grammar["GrammarImplCppGrammarImplH11"]
        Tokenizer["TokenizerInfoCppTokenizerInfoImplH11"]
        GrammarCompiler["GrammarCompilerCppGrammarCompilerCc35"]
        TokenMaskGen["GrammarMatcherForTokenMaskCacheCppGrammarCompilerCc40"]
    end
    
    subgraph "CacheLayers"
        GrammarCache["ThreadSafeCacheCppSupportThreadSafeCacheH7"]
        RuleCache["RuleLevelCacheCppGrammarCompilerCc132"]
    end
    
    subgraph "PrecomputationLogic"
        FirstChar["GetFirstCharacterMaskCppGrammarCompilerCc103"]
        Speculative["GetSpeculativeCalculationCppGrammarCompilerCc97"]
        Lookahead["AdaptCacheWithLookaheadCppGrammarCompilerCc83"]
        TagDispatch["tag_dispatch_rule_id_to_second_slicing_bitset_CppGrammarCompilerCc128"]
        TokenEdge["GetTokenEdgeAcceptedIndicesCppGrammarCompilerCc111"]
    end
    
    subgraph "OutputEntities"
        AdaptiveMask["AdaptiveTokenMaskCppCompiledGrammarImplH40"]
        CompiledGrammar["CompiledGrammarImplCppCompiledGrammarImplH107"]
    end
    
    Grammar --> GrammarCompiler
    Tokenizer --> GrammarCompiler
    GrammarCompiler --> TokenMaskGen
    TokenMaskGen --> RuleCache
    
    TokenMaskGen --> FirstChar
    TokenMaskGen --> Speculative
    TokenMaskGen --> Lookahead
    TokenMaskGen --> TagDispatch
    TokenMaskGen --> TokenEdge
    
    FirstChar --> AdaptiveMask
    Speculative --> AdaptiveMask
    Lookahead --> AdaptiveMask
    TagDispatch --> AdaptiveMask
    TokenEdge --> AdaptiveMask
    
    AdaptiveMask --> CompiledGrammar
    RuleCache -.->|reuse| AdaptiveMask
```

**Diagram: Adaptive Token Mask Precomputation Architecture**

Sources: [cpp/grammar_compiler.cc:40-145](), [cpp/compiled_grammar_impl.h:40-144](), [cpp/grammar_compiler.cc:40-57]()

## AdaptiveTokenMask Data Structure

The `AdaptiveTokenMask` stores token acceptance information in one of three storage modes, chosen based on the ratio of accepted to rejected tokens to minimize memory footprint. These modes are defined in `AdaptiveTokenMask::StoreType` [cpp/compiled_grammar_impl.h:41-51]().

| Storage Type | When Used | Storage Format |
|--------------|-----------|----------------|
| `kAccepted` | Few accepted tokens | `std::vector<int32_t> accepted_indices` [cpp/compiled_grammar_impl.h:55-55]() |
| `kRejected` | Few rejected tokens | `std::vector<int32_t> rejected_indices` [cpp/compiled_grammar_impl.h:56-56]() |
| `kAcceptedBitset` | Balanced or high density | `DynamicBitset accepted_bitset` [cpp/compiled_grammar_impl.h:57-57]() |

All modes also maintain `std::vector<int32_t> uncertain_indices` [cpp/compiled_grammar_impl.h:60-60]() for tokens that require parent context evaluation (e.g., reaching the end of a sub-rule).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Vocab["FullVocabulary"]
        Accepted["DefinitelyAccepted"]
        Rejected["DefinitelyRejected"]
        Uncertain["ContextDependent"]
    end
    
    subgraph "CodeEntitySpace"
        TokenizerInfo["TokenizerInfoCppTokenizerInfoImplH11"]
        AcceptedIndices["tmp_accepted_indices_CppGrammarCompilerCc135"]
        RejectedIndices["tmp_rejected_indices_CppGrammarCompilerCc136"]
        UncertainIndices["tmp_uncertain_indices_CppGrammarCompilerCc137"]
    end
    
    Vocab --- TokenizerInfo
    Accepted --- AcceptedIndices
    Rejected --- RejectedIndices
    Uncertain --- UncertainIndices

    subgraph "DecisionLogic"
        CheckRatio["StoreTypeSelectionLogic"]
        kAccepted["StoreTypekAcceptedCppCompiledGrammarImplH42"]
        kRejected["StoreTypekRejectedCppCompiledGrammarImplH47"]
        kBitset["StoreTypekAcceptedBitsetCppCompiledGrammarImplH50"]
    end

    AcceptedIndices --> CheckRatio
    RejectedIndices --> CheckRatio
    CheckRatio --> kAccepted
    CheckRatio --> kRejected
    CheckRatio --> kBitset
```

**Diagram: Token Category to Code Structure Mapping**

Sources: [cpp/compiled_grammar_impl.h:40-86](), [cpp/grammar_compiler.cc:135-137]()

## Precomputation Algorithm

The token mask precomputation is performed by simulating grammar matching for each token in the vocabulary.

### Main Algorithm Flow

1.  **Cache Lookup**: Check if a mask already exists for the current FSM state hash in `rule_level_cache_` [cpp/grammar_compiler.cc:56-56](). The hash is generated using `StateHashForCache` [cpp/earley_parser.h:183-185]().
2.  **First Character Filtering**: Identify which first bytes are valid and find corresponding token intervals in the sorted vocabulary via `GetFirstCharacterMask()` [cpp/grammar_compiler.cc:103-103]().
3.  **Speculative Calculation**: Detect self-recursive patterns to bypass full parsing via `GetSpeculativeCalculation()` [cpp/grammar_compiler.cc:97-97]().
4.  **Token Edge Fast Path**: Directly accept/exclude tokens based on FSM `kToken` or `kExcludeToken` edges using `GetTokenEdgeAcceptedIndices()` [cpp/grammar_compiler.cc:111-111](). This handles grammar constructs where tokens are explicitly accepted or rejected by ID via `FSMEdge::kToken` [cpp/fsm.h:55-55]() or `FSMEdge::kExcludeToken` [cpp/fsm.h:58-58]().
5.  **TagDispatch Optimization**: Use `tag_dispatch_rule_id_to_second_slicing_bitset_` [cpp/grammar_compiler.cc:128-128]() for trigger-based rules.
6.  **Full Simulation with LCP**: For remaining tokens, perform byte-by-byte parsing using Longest Common Prefix (LCP) to avoid redundant state transitions [cpp/grammar_compiler.cc:179-186]().
7.  **Lookahead Refinement**: Adapt the mask based on lookahead assertions via `AdaptCacheWithLookahead()` [cpp/grammar_compiler.cc:83-83]().

Sources: [cpp/grammar_compiler.cc:40-145](), [cpp/grammar_compiler.cc:147-164](), [cpp/fsm.h:40-59](), [cpp/earley_parser.h:183-185]()

### First Character Filtering

The first character filtering optimization dramatically reduces the number of tokens to check by identifying which first bytes can possibly match the current grammar state.

The algorithm calls `GetFirstCharacterMask()` [cpp/grammar_compiler.cc:103-103]() to build a `std::bitset<256>` of valid first bytes and then uses `GetPossibleTokenIntervals` from `TokenizerInfo` to search the sorted vocabulary.

```mermaid
graph TB
    subgraph "FirstCharacterAnalysis"
        ParserState["ParserStateCppEarleyParserH44"]
        FSM["CompactFSMCppFsmH198"]
        FirstCharMask["stdbitset256first_character_mask"]
    end
    
    subgraph "TokenVocabulary"
        SortedVocab["TokenizerInfoGetSortedDecodedVocabCppTokenizerInfoImplH20"]
        AllTokens["VocabularyTokens"]
    end
    
    subgraph "IntervalCalculation"
        BinarySearch["TokenizerInfoGetPossibleTokenIntervals"]
        Intervals["possible_intervals"]
        FilteredTokens["FilteredTokenIndices"]
    end
    
    ParserState --> FSM
    FSM --> FirstCharMask
    FirstCharMask --> BinarySearch
    SortedVocab --> BinarySearch
    AllTokens --> SortedVocab
    
    BinarySearch --> Intervals
    Intervals --> FilteredTokens
```

**Diagram: First Character Filtering Process**

Sources: [cpp/grammar_compiler.cc:103-103](), [cpp/fsm.h:198-200](), [cpp/earley_parser.h:44-68]()

### Speculative Calculation

Speculative calculation is an optimization for self-recursive grammar patterns where tokens can be accepted without full parsing simulation. The system detects states with self-loops or immediate self-recursion in `GetSpeculativeCalculation()` [cpp/grammar_compiler.cc:97-97]().

```mermaid
graph LR
    subgraph "PatternDetection"
        CheckFSM["ScanFSMEdges"]
        SelfLoop{"Target == initial_state"}
        BuildMask1["Update speculative_mask"]
        
        CheckStart{"initial_state == FSM Start"}
        CheckNext["Scannextstateedges"]
        SelfRef{"Edge.rule_id == init_rule_id"}
        BuildMask2["Update speculative_mask"]
    end
    
    subgraph "Application"
        TokenCheck["TokenValidation"]
        AllMatch{"Chars in speculative_mask"}
        DirectAccept["DirectlyAccept"]
        NormalParse["FullEarleySimulation"]
    end
    
    CheckFSM --> SelfLoop
    SelfLoop -->|Yes| BuildMask1
    SelfLoop -->|No| CheckStart
    
    CheckStart -->|Yes| CheckNext
    CheckNext --> SelfRef
    SelfRef -->|Yes| BuildMask2
    
    BuildMask1 --> TokenCheck
    BuildMask2 --> TokenCheck
    
    TokenCheck --> AllMatch
    AllMatch -->|Yes| DirectAccept
    AllMatch -->|No| NormalParse
```

**Diagram: Speculative Calculation Pattern Detection**

Sources: [cpp/grammar_compiler.cc:97-97]()

### Lookahead Assertion Adaptation

Lookahead assertions refine the token mask by checking if tokens that can reach the end of a rule satisfy subsequent grammar constraints. `AdaptCacheWithLookahead()` [cpp/grammar_compiler.cc:147-150]() processes tokens through lookahead validation.

If a token reaches the end of the current rule and `is_exact_lookahead` is true [cpp/grammar_compiler.cc:154-154](), the token classification is adjusted. The implementation uses LCP optimization to avoid redundant matching for tokens sharing prefixes [cpp/grammar_compiler.cc:179-186]().

Sources: [cpp/grammar_compiler.cc:147-164](), [cpp/grammar_compiler.cc:179-186]()

### TagDispatch Optimization

For `TagDispatch` rules, the system uses a `tag_dispatch_rule_id_to_second_slicing_bitset_` [cpp/grammar_compiler.cc:128-128](). This bitset is precomputed to indicate if a token's `substr(1, n-1)` can be accepted by the start state of the AC automaton. This allows for faster acceptance during mask generation by performing a quick lookup rather than full automaton traversal [cpp/grammar_compiler.cc:124-127]().

Sources: [cpp/grammar_compiler.cc:124-128]()

### Longest Common Prefix (LCP) Optimization

When iterating through sorted tokens, XGrammar utilizes the LCP between the current token and the previous token to avoid re-parsing the shared prefix. This is implemented in `AdaptCacheWithLookahead` [cpp/grammar_compiler.cc:179-186](). If the LCP length is greater than the previously matched size, the parser can reuse results from the previous token, significantly speeding up the precomputation for large vocabularies.

Sources: [cpp/grammar_compiler.cc:179-186]()

## Performance Optimizations Summary

| Optimization | Description | Impact |
|--------------|-------------|--------|
| **First Character Filtering** | Binary search to filter tokens by first byte | Reduces tokens to check significantly [cpp/grammar_compiler.cc:103](). |
| **Longest Common Prefix (LCP)** | Reuses parsing work between adjacent tokens | Avoids redundant state transitions [cpp/grammar_compiler.cc:179-186](). |
| **Speculative Calculation** | Direct acceptance for self-recursive patterns | Eliminates parsing for string-heavy rules [cpp/grammar_compiler.cc:97](). |
| **TagDispatch Second Slicing** | Pre-computed bitset for substring acceptance | Optimized tool-calling performance [cpp/grammar_compiler.cc:128](). |
| **Token Edge Fast Path** | Atomic acceptance of token sets | Bypasses byte-by-byte simulation for `Token()` edges [cpp/grammar_compiler.cc:111](). |

Sources: [cpp/grammar_compiler.cc:111-111](), [cpp/grammar_compiler.cc:179-186](), [cpp/grammar_compiler.cc:97-97]()

---

# Page: Runtime Matching Engine

# Runtime Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/earley_parser.cc](cpp/earley_parser.cc)
- [cpp/earley_parser.h](cpp/earley_parser.h)
- [cpp/grammar_matcher.cc](cpp/grammar_matcher.cc)

</details>



The Runtime Matching Engine is the core component that performs real-time grammar matching during LLM generation. It accepts tokens from the LLM, validates them against the compiled grammar, and generates bitmasks that constrain which tokens are valid for the next generation step [cpp/grammar_matcher.cc:4-7](). This page covers the matching algorithm, state management, bitmask generation, and hardware acceleration.

**Related Pages**: For grammar compilation that prepares grammars for matching, see [Grammar Compilation](#2.2). For conceptual overview of matching, see [Grammar Matching](#2.3).

## System Architecture

The runtime matching engine consists of several interconnected components working together to enable grammar-guided generation:

Title: Runtime Matching Engine Data Flow
```mermaid
graph TB
    subgraph "InputSpace"
        CompiledGrammar["CompiledGrammar"]
        Token["TokenIDOrString"]
    end
    
    subgraph "GrammarMatcher[cpp/grammar_matcher.cc]"
        EarleyParser["EarleyParser[cpp/earley_parser.cc]"]
        StateHistory["StateHistory"]
    end
    
    subgraph "Token Acceptance Logic"
        AtomicPath["AtomicTokenPath"]
        BytePath["ByteByBytePath"]
        Merge["MergeResults"]
    end
    
    subgraph "Bitmask Generation"
        EpsilonClosure["EpsilonClosure"]
        MaskQuery["AdaptiveTokenMaskQuery"]
        Simulation["UncertainTokenSimulation"]
        Assembly["BitmaskAssembly"]
    end
    
    subgraph "Hardware Acceleration Kernels"
        Bitmask["TokenBitmask"]
        CPUKernel["ApplyTokenBitmaskInplaceCPU"]
        TritonKernel["apply_token_bitmask_inplace_triton"]
        CUDAKernel["apply_token_bitmask_inplace_cuda"]
        MLXKernel["apply_token_bitmask_inplace_mlx"]
    end
    
    subgraph "OutputSpace"
        Logits["MaskedLogits"]
    end
    
    CompiledGrammar --> EarleyParser
    Token --> AtomicPath
    Token --> BytePath
    
    AtomicPath --> Merge
    BytePath --> Merge
    Merge --> StateHistory
    StateHistory --> EarleyParser
    
    EarleyParser --> EpsilonClosure
    EpsilonClosure --> MaskQuery
    MaskQuery --> Simulation
    Simulation --> Assembly
    
    Assembly --> Bitmask
    Bitmask --> CPUKernel
    Bitmask --> TritonKernel
    Bitmask --> CUDAKernel
    Bitmask --> MLXKernel
    
    CPUKernel --> Logits
    TritonKernel --> Logits
    CUDAKernel --> Logits
    MLXKernel --> Logits
```

**Sources**: [cpp/grammar_matcher.cc:4-7](), [cpp/earley_parser.cc:3-4](), [cpp/grammar_matcher.cc:332-422]()

The matching engine operates in two main phases:
1. **Token Acceptance Phase**: Updates parser state by accepting a token (either via atomic token edges or byte-by-byte character matching) [cpp/grammar_matcher.cc:99]().
2. **Bitmask Generation Phase**: Computes which tokens are valid for the next step by querying precomputed masks and simulating uncertain tokens [cpp/grammar_matcher.cc:104]().

## Core Components and Data Structures

### GrammarMatcher Class Hierarchy

Title: GrammarMatcher Implementation Hierarchy
```mermaid
graph TB
    subgraph "Python Layer"
        PyGrammarMatcher["GrammarMatcher"]
    end
    
    subgraph "C++ Layer"
        CppGrammarMatcher["GrammarMatcherImpl"]
        EarleyParserBase["EarleyParser[cpp/earley_parser.h]"]
    end
    
    subgraph "Core Data Structures"
        ParserState["ParserState[cpp/earley_parser.h]"]
        StateHistory["scanable_state_history_"]
        CompletableStates["rule_id_to_completable_states_"]
    end
    
    PyGrammarMatcher --> CppGrammarMatcher
    CppGrammarMatcher -.inherits.-> EarleyParserBase
    
    CppGrammarMatcher --> ParserState
    EarleyParserBase --> StateHistory
    EarleyParserBase --> CompletableStates
```

**Sources**: [cpp/grammar_matcher.cc:332-422](), [cpp/earley_parser.h:44-162]()

### ParserState Structure

The `ParserState` struct encapsulates a position in the Earley parsing process [cpp/earley_parser.h:44-162]():

| Field | Type | Purpose |
|-------|------|---------|
| `rule_id` | `int32_t` | Current rule being matched [cpp/earley_parser.h:77]() |
| `sequence_id` | `int32_t` | Which choice/sequence within the rule [cpp/earley_parser.h:80]() |
| `element_id` | `int32_t` | Position within the sequence or FSM node ID [cpp/earley_parser.h:86]() |
| `rule_start_pos` | `int32_t` | Input position where this rule was predicted [cpp/earley_parser.h:89]() |
| `sub_element_id` | `int32_t` | Position within current element (byte offset or UTF-8 state) [cpp/earley_parser.h:97]() |
| `repeat_count` | `int32_t` | Number of repetitions completed for `kRepeat` [cpp/earley_parser.h:100]() |
| `partial_codepoint` | `int32_t` | Accumulated UTF-8 codepoint during decoding [cpp/earley_parser.h:103]() |
| `budget_deadline` | `int32_t` | Token budget constraint for the current rule [cpp/earley_parser.h:94]() |
| `active_temperature_rule_id` | `int32_t` | Innermost rule specifying sampling temperature [cpp/earley_parser.h:106]() |
| `char_budget_deadline` | `int32_t` | Character budget constraint for the current rule [cpp/earley_parser.h:110]() |

**Sources**: [cpp/earley_parser.h:44-162]()

---

## Earley Parser Implementation

The Earley parser is a top-down chart parsing algorithm optimized for LLM token generation with specific enhancements for FSM-based rules and token edges [cpp/earley_parser.cc:3-4](). It handles Scan, Predict, and Complete operations, manages parser states, and utilizes `RepeatDetector` for loop detection.

For full technical details, see [Earley Parser Implementation](#8.1).

**Sources**: [cpp/earley_parser.cc:3-132](), [cpp/earley_parser.h:44-176]()

---

## Token Acceptance and State Management

XGrammar employs a dual-path token acceptance mechanism supporting both atomic tokens and byte-by-byte matching [cpp/grammar_matcher.cc:99](). It manages state histories, supports rollbacks for speculative decoding [cpp/grammar_matcher.cc:124](), enforces token and character budgets, tracks captures, and validates stop tokens.

For full technical details, see [Token Acceptance and State Management](#8.2).

**Sources**: [cpp/grammar_matcher.cc:99-135](), [cpp/earley_parser.cc:107-124]()

---

## Token Bitmask Generation

The bitmask generation routine (`FillNextTokenBitmask`) computes the set of legal tokens for the next inference step [cpp/grammar_matcher.cc:104](). It executes epsilon closure traversal, queries `AdaptiveTokenMask` structures, simulates uncertain tokens, and assembles the compressed bitmask via `DynamicBitset` [cpp/grammar_matcher.cc:42]().

For full technical details, see [Token Bitmask Generation](#8.3).

**Sources**: [cpp/grammar_matcher.cc:42-53](), [cpp/grammar_matcher.cc:104]()

---

## Hardware Acceleration Kernels

XGrammar provides multi-backend acceleration kernels (`apply_token_bitmask_inplace`) to apply bitmasks directly to model logits [cpp/grammar_matcher.cc:166-193](). Supported backends include CPU, Triton, CUDA, MLX, and Torch Compile, automatically selected based on device specifications.

For full technical details, see [Hardware Acceleration Kernels](#8.4).

**Sources**: [cpp/grammar_matcher.cc:166-193]()

---

## LLM Integration Patterns

Integration with LLM serving engines and frameworks (such as HuggingFace `LogitsProcessor` or `mlx-lm`) is achieved by coordinating bitmask generation, in-place logit masking, and token acceptance [cpp/grammar_matcher.cc:99-110]().

For full technical details, see [LLM Integration Patterns](#8.5).

**Sources**: [cpp/grammar_matcher.cc:99-110]()

---

# Page: Earley Parser Implementation

# Earley Parser Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/earley_parser.cc](cpp/earley_parser.cc)
- [cpp/earley_parser.h](cpp/earley_parser.h)
- [cpp/grammar_matcher.cc](cpp/grammar_matcher.cc)

</details>



## Purpose and Scope

This document describes the Earley parsing algorithm implementation used in XGrammar for context-free grammar recognition during LLM generation. The Earley parser is the core matching engine that validates character sequences against compiled grammars and enables the generation of token bitmasks for constrained decoding.

The implementation is designed for high performance and portability, supporting arbitrary context-free grammars (CFGs) including those with left recursion, right recursion, and ambiguity. It integrates directly with the `GrammarMatcher` to provide structural constraints for LLM sampling.

Sources: [cpp/earley_parser.h:1-21](), [cpp/earley_parser.cc:1-20]()

## Overview of the Earley Algorithm

The Earley parsing algorithm is a chart-based parsing technique. The algorithm operates by maintaining multiple parse states in parallel and processing input one character at a time through three operations:

- **Scan**: Advance states when the current character matches a terminal (byte, character class, or FSM edge). [cpp/earley_parser.cc:256-259]()
- **Predict**: Expand states when a rule reference is encountered, predicting the possible start of the referenced rule. [cpp/earley_parser.cc:187-189]()
- **Complete**: Propagate completed rules back to their parent states to advance the parent's progress. [cpp/earley_parser.cc:115-115]()

XGrammar implements an optimized version of this algorithm that supports Finite State Machine (FSM) integration for high-speed matching of regular sub-patterns via `per_rule_fsms`. [cpp/earley_parser.cc:191-197]()

Sources: [cpp/earley_parser.cc:115-185](), [cpp/earley_parser.cc:187-246]()

## Core Data Structures

### ParserState Structure

The `ParserState` struct represents a specific position within the grammar during the parsing process.

Diagram Title: Mapping Grammar Concepts to ParserState
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        grammar_rule["GrammarRuleDefinition"]
        current_pos["CurrentPositionInSequence"]
        nesting["NestingDepthStack"]
        repetition["RepetitionProgress"]
        budget["TokenBudgetConstraint"]
        char_budget["CharacterBudgetConstraint"]
        temp["ActiveSamplingTemperature"]
    end

    subgraph "CodeEntitySpace"
        ParserState["struct ParserState (cpp/earley_parser.h)"]
        rule_id["ParserState::rule_id"]
        sequence_id["ParserState::sequence_id"]
        element_id["ParserState::element_id"]
        rule_start_pos["ParserState::rule_start_pos"]
        repeat_count["ParserState::repeat_count"]
        budget_deadline["ParserState::budget_deadline"]
        char_budget_deadline["ParserState::char_budget_deadline"]
        active_temp_id["ParserState::active_temperature_rule_id"]
    end

    grammar_rule --> rule_id
    current_pos --> element_id
    nesting --> rule_start_pos
    repetition --> repeat_count
    budget --> budget_deadline
    char_budget --> char_budget_deadline
    temp --> active_temp_id
```
Sources: [cpp/earley_parser.h:44-162]()

| Field | Description |
| :--- | :--- |
| `rule_id` | ID of the current grammar rule. [cpp/earley_parser.h:77-77]() |
| `sequence_id` | Which choice/alternative in the rule is selected. [cpp/earley_parser.h:80-80]() |
| `element_id` | Position in the sequence or node ID in a TagDispatch FSM. [cpp/earley_parser.h:86-86]() |
| `rule_start_pos` | The input position where this rule began parsing (parent node ID). [cpp/earley_parser.h:89-89]() |
| `budget_deadline` | The last token index this state's derivation may consume. [cpp/earley_parser.h:94-94]() |
| `sub_element_id` | Progress within an element (e.g., byte index in a string). [cpp/earley_parser.h:97-97]() |
| `repeat_count` | Iteration count for `kRepeat` elements. [cpp/earley_parser.h:100-100]() |
| `partial_codepoint` | Accumulator for multi-byte UTF-8 characters. [cpp/earley_parser.h:103-103]() |
| `active_temperature_rule_id` | The innermost active rule specifying a sampling temperature. [cpp/earley_parser.h:106-106]() |
| `char_budget_deadline` | The number of Unicode codepoints this derivation may consume. [cpp/earley_parser.h:109-110]() |

Sources: [cpp/earley_parser.h:44-162]()

### State Tracking and History

The `EarleyParser` maintains the history of parse states to support character-by-character advancement and rollback.

Diagram Title: Parser State Management Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        history["InputHistoryRollbackLog"]
        parents["ParentRuleReferences"]
        completion["CompletionStatus"]
        captures["CaptureEvents"]
        char_count["CharacterCountHistory"]
        char_budget_entry["CharacterBudgetEntryHistory"]
    end

    subgraph "CodeEntitySpace"
        EarleyParser["class EarleyParser (cpp/earley_parser.h)"]
        scanable_hist["EarleyParser::scanable_state_history_"]
        completable_states["EarleyParser::rule_id_to_completable_states_"]
        is_completed["EarleyParser::is_completed_"]
        capture_hist["EarleyParser::capture_event_history_"]
        char_count_hist["EarleyParser::char_count_history_"]
        char_budget_entry_hist["EarleyParser::char_budget_entry_history_"]
    end

    history --> scanable_hist
    parents --> completable_states
    completion --> is_completed
    captures --> capture_hist
    char_count --> char_count_hist
    char_budget_entry --> char_budget_entry_hist
```
Sources: [cpp/earley_parser.h:422-451](), [cpp/earley_parser.cc:26-36](), [cpp/earley_parser.cc:118-123]()

- **`scanable_state_history_`**: Stores states that are ready to perform a **Scan** operation at each input position. [cpp/earley_parser.h:425-426]()
- **`rule_id_to_completable_states_`**: Maps a `rule_id` to its parent `ParserState`. When a rule finishes, this is used to find which parents to advance. [cpp/earley_parser.h:432-433]()
- **`is_completed_`**: Tracks if the root rule has reached a completion state at each position. [cpp/earley_parser.h:429-429]()
- **`capture_event_history_`**: Stores capture and hidden-span events for definitive advances. [cpp/earley_parser.h:443-443]()
- **`char_count_history_`**: Records the number of characters consumed at each position. [cpp/earley_parser.h:446-446]()
- **`char_budget_entry_history_`**: Stores character budget entries for each position. [cpp/earley_parser.h:449-449]()

Sources: [cpp/earley_parser.h:422-451](), [cpp/earley_parser.cc:26-36](), [cpp/earley_parser.cc:118-123]()

### RepeatDetector Optimization

The `RepeatDetector` is used to prevent redundant processing of the same `ParserState` within a single input position. It uses an adaptive strategy for efficiency.

- **Small State Sets**: Uses a `std::vector` with linear search if the number of states is below `transition_threshold_` (default 50). [cpp/earley_parser.h:217-219](), [cpp/earley_parser.cc:910-920]()
- **Large State Sets**: Automatically transitions to a `std::unordered_set` for $O(1)$ lookups once the threshold is exceeded. [cpp/earley_parser.h:221-221](), [cpp/earley_parser.cc:928-942]()

Sources: [cpp/earley_parser.h:215-237](), [cpp/earley_parser.cc:910-942]()

## Parser Operations

### Advance: The Character Processing Loop

The `Advance` function is the primary entry point for processing a new character. It follows these steps:

1. **Initialize**: Clear temporary queues and the `RepeatDetector`. [cpp/earley_parser.cc:250-254]()
2. **Scan**: Iterate through all scanable states from the previous position and attempt to match the character `ch`. [cpp/earley_parser.cc:256-259]()
3. **Process Queue**: While the `tmp_process_state_queue_` is not empty:
    - Pop a state and call `Predict`. [cpp/earley_parser.cc:271-272]()
    - If `Predict` indicates the state is **completable**, call `Complete`. [cpp/earley_parser.cc:273-275]()
    - If `Predict` indicates the state is **scanable**, add it to the next position's scanable list. [cpp/earley_parser.cc:276-278]()
4. **Update History**: Push the new set of scanable states and completion status into the history arrays. [cpp/earley_parser.cc:280-283]()

Sources: [cpp/earley_parser.cc:248-284]()

### Predict Operation

The `Predict` operation examines the current element in a sequence or the current node in an FSM to determine if it should expand into a sub-rule or prepare for a scan.

- **FSM Rules**: If the rule has an associated FSM, it expands next rule references on the FSM edges. [cpp/earley_parser.cc:191-196]()
- **Rule References**: Calls `ExpandNextRuleRefElement` to predict the start of a referenced rule. [cpp/earley_parser.cc:209-212]()
- **Repetitions**: Manages `kRepeat` logic by checking `min_repeat_count` and `max_repeat_count`. [cpp/earley_parser.cc:221-233]()
- **Terminals**: Identifies `kByteString` or `kCharacterClass` as scanable. [cpp/earley_parser.cc:213-220]()

Sources: [cpp/earley_parser.cc:187-246]()

### Complete Operation

The `Complete` operation handles the "upward" propagation in the parse tree.

1. **Capture Recording**: If enabled, records capture events and hidden-span information via `RecordCaptureEvent`. [cpp/earley_parser.cc:129-131]()
2. **Root Check**: If `rule_start_pos` is `kNoPrevInputPos`, the root rule is finished. [cpp/earley_parser.cc:136-142]()
3. **Parent Lookup**: It looks up the parent states that predicted the current rule using `rule_id_to_completable_states_`. [cpp/earley_parser.cc:151-152]()
4. **State Advancement**:
    - For FSM-based parents, it advances the FSM state via `Enqueue`. [cpp/earley_parser.cc:162-191]()
    - For sequence-based parents, it increments the `element_id` to move to the next item in the sequence. [cpp/earley_parser.cc:167-174]()
    - For repetition-based parents, it manages the `repeat_count` and handles both continuing the loop or exiting it. [cpp/earley_parser.cc:178-195]()

Sources: [cpp/earley_parser.cc:126-196]()

### Scan Operation

The `Scan` operation matches the input character against grammar terminals.

- **`AdvanceByteString`**: Compares `ch` against the expected byte in a string literal. [cpp/earley_parser.cc:610-628]()
- **`AdvanceCharacterClass`**: Handles UTF-8 multi-byte decoding and range validation. It accumulates bytes into `partial_codepoint` until a full character is formed. [cpp/earley_parser.cc:630-763]()
- **`AdvanceFsm`**: Traverses edges in the `CompactFSM` based on character ranges. [cpp/earley_parser.cc:892-908]()

Sources: [cpp/earley_parser.cc:610-908]()

## Token Mask Integration

The Earley Parser is used by the `GrammarCompiler` to precompute token masks via `GrammarMatcherForTokenMaskCache`.

Diagram Title: Token Mask Computation Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        tokenizer["TokenizerVocabulary"]
        lookahead["LookaheadConstraints"]
        mask["FinalTokenBitmask"]
    end

    subgraph "CodeEntitySpace"
        GrammarMatcherForTokenMaskCache["class GrammarMatcherForTokenMaskCache (cpp/grammar_compiler.cc)"]
        EarleyParser["EarleyParser"]
        GetAdaptiveTokenMask["GrammarMatcherForTokenMaskCache::GetAdaptiveTokenMask"]
        AdaptCacheWithLookahead["GrammarMatcherForTokenMaskCache::AdaptCacheWithLookahead"]
    end

    tokenizer --> GrammarMatcherForTokenMaskCache
    lookahead --> AdaptCacheWithLookahead
    EarleyParser --> GetAdaptiveTokenMask
    GetAdaptiveTokenMask --> mask
```
Sources: [cpp/grammar_compiler.cc:40-150](), [cpp/grammar_matcher.cc:95-162]()

- **`GrammarMatcherForTokenMaskCache`**: A specialized `EarleyParser` used to simulate token acceptance during compilation. [cpp/grammar_compiler.cc:40-56]()
- **`GetAdaptiveTokenMask`**: Computes which tokens in the vocabulary are accepted, rejected, or uncertain (requiring simulation) based on the current parser state. [cpp/grammar_compiler.cc:62-62]()
- **`AdaptCacheWithLookahead`**: Refines the token mask by simulating lookahead assertions to ensure that accepting a token won't lead to a dead end in the grammar. [cpp/grammar_compiler.cc:147-150]()

Sources: [cpp/grammar_compiler.cc:40-150](), [cpp/grammar_matcher.cc:95-162]()

## Captures and Events

The Earley Parser includes a specialized mechanism for tracking capture groups and "hidden" bytes (e.g., markers in TagDispatch).

- **`RecordCaptureEvent`**: Logs the occurrence of a rule completion that requires capture tracking. [cpp/earley_parser.cc:71-100]()
- **`CollectStopCaptureTargets`**: Traverses parent links to identify all active rules that should be terminated by a specific stop event. [cpp/earley_parser.cc:38-69]()
- **`hidden_suffix_bytes`**: Tracks bytes that are part of the grammar structure but should be excluded from captured content. [cpp/earley_parser.cc:77-78]()

Sources: [cpp/earley_parser.cc:38-100]()

---

# Page: Token Acceptance and State Management

# Token Acceptance and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/earley_parser.cc](cpp/earley_parser.cc)
- [cpp/earley_parser.h](cpp/earley_parser.h)
- [cpp/grammar_matcher.cc](cpp/grammar_matcher.cc)
- [tests/python/test_max_chars.py](tests/python/test_max_chars.py)
- [tests/python/test_temperature.py](tests/python/test_temperature.py)

</details>



## Purpose and Scope

This document explains how `GrammarMatcher` accepts tokens and strings, manages its internal state, and handles rollback operations during grammar-guided generation [cpp/grammar_matcher.cc:1-7](). It covers the dual-path token acceptance strategy (atomic token paths via explicit FSM edges vs. byte-by-byte paths), state history tracking, rollback mechanisms for speculative decoding, and the enforcement of budgets (`max_tokens`, `max_chars`), captures, and stop tokens [cpp/grammar_matcher.cc:55-152](), [cpp/earley_parser.cc:70-124]().

For information about the underlying Earley parsing algorithm, see [Earley Parser Implementation](). For details on generating token bitmasks, see [Token Bitmask Generation]().

## Core Components and State Lifecycle

The token acceptance system is built on two primary C++ classes that maintain parsing state and enable rollback:

* **`GrammarMatcher::Impl`**: The main implementation class that manages token acceptance, string acceptance, and rollback operations. It extends `EarleyParser` and maintains additional state for token history tracking [cpp/grammar_matcher.cc:332-420]().
* **`EarleyParser`**: The base class that implements the Earley parsing algorithm with state management. It maintains multiple parallel parser states and a history of scanable states [cpp/earley_parser.h:219-482]().

### GrammarMatcher State Transitions

```mermaid
stateDiagram-v2
    direction TB
    StateInitial["GrammarMatcher()"] --> StateReady["EarleyParser Initialized"]
    StateReady --> StateProcessing["AcceptToken() / AcceptString()"]
    StateProcessing --> StateReady["Input Accepted"]
    StateProcessing --> StateReady["Input Rejected"]
    StateProcessing --> StateCompleted["IsCompleted() == true"]
    StateCompleted --> StateTerminated["AcceptStopToken()"]
    StateTerminated --> [*]
    StateReady --> StateReady["Reset()"]
    StateCompleted --> StateReady["Reset()"]
    StateReady --> StateReady["Rollback()"]
    StateProcessing --> StateReady["Rollback()"]
    StateCompleted --> StateReady["Rollback()"]
```

Sources: [cpp/grammar_matcher.cc:332-420](), [cpp/earley_parser.h:219-482]()

## Token Acceptance Operation

### Dual-Path Acceptance Strategy

XGrammar uses a dual-path strategy for efficiency:
1. **Atomic Token Path**: Fast-path for tokens matching explicit token edges in the FSM, allowing the parser to advance across token boundaries without byte-by-byte simulation [cpp/earley_parser.cc:115-143]().
2. **Byte-by-Byte Path**: The standard path where tokens are decoded into UTF-8 bytes and advanced sequentially through `EarleyParser::Advance()` [cpp/grammar_matcher.cc:534-546]().

### AcceptToken Method

The `AcceptToken` method processes a single token ID atomically: either the entire token is accepted, or the parser state remains unchanged.

### Token Acceptance Logic Flow

```mermaid
flowchart TD
    Start["GrammarMatcher::AcceptToken(token_id)"] --> CheckTerminated{"IsTerminated()?"}
    CheckTerminated -->|Yes| Warn["Log Warning & Return False"]
    CheckTerminated -->|No| CheckRange{"token_id in Vocab?"}
    CheckRange -->|No| RejectRange["Return False"]
    CheckRange -->|Yes| CheckStopToken{"Is Stop Token?"}
    CheckStopToken -->|Yes| TryAcceptStop["AcceptStopToken()"]
    TryAcceptStop --> ReturnStopResult["Return Result"]
    CheckStopToken -->|No| GetTokenBytes["token = decoded_vocab[token_id]"]
    GetTokenBytes --> IterateBytes["pos = 0"]
    IterateBytes --> CheckByte{"pos < token.size()?"}
    CheckByte -->|No| RecordSuccess["token_length_history.push_back()"]
    RecordSuccess --> Success["Return True"]
    CheckByte -->|Yes| AdvanceChar["EarleyParser::Advance(token[pos])"]
    AdvanceChar --> CharAccepted{"Accepted?"}
    CharAccepted -->|No| Rollback["PopLastStates(pos)"]
    Rollback --> Failure["Return False"]
    CharAccepted -->|Yes| NextByte["pos++"]
    NextByte --> CheckByte
```

**Key Implementation Details:**
1. **Token Validation**: Validates vocabulary bounds, special token status, and stop token constraints [cpp/grammar_matcher.cc:492-531]().
2. **Byte-by-Byte Processing**: Iterates through UTF-8 bytes using `EarleyParser::Advance()` [cpp/grammar_matcher.cc:534-546]().
3. **Partial Rollback**: If any intermediate byte fails, `PopLastStates()` rolls back all bytes consumed during the attempted token [cpp/grammar_matcher.cc:542-543]().
4. **History Tracking**: On success, records the byte length in `token_length_history` [cpp/grammar_matcher.cc:547]().

Sources: [cpp/grammar_matcher.cc:491-555]()

### AcceptString Method

The `AcceptString` method processes arbitrary byte strings as a single monolithic step in rollback history, enabling pre-filling and jump-forward decoding [cpp/grammar_matcher.cc:557-592]().

Sources: [cpp/grammar_matcher.cc:557-592]()

## State Management Architecture

### ParserState Structure

The `ParserState` struct tracks position and progress within grammar rules.

| Field | Type | Purpose |
|-------|------|---------|
| `rule_id` | `int32_t` | Current grammar rule ID [cpp/earley_parser.h:77]() |
| `sequence_id` | `int32_t` | Selected choice/sequence index [cpp/earley_parser.h:80]() |
| `element_id` | `int32_t` | Element index within sequence or FSM node ID [cpp/earley_parser.h:86]() |
| `rule_start_pos` | `int32_t` | Input position where the rule started [cpp/earley_parser.h:89]() |
| `sub_element_id` | `int32_t` | Progress within byte string or UTF-8 character [cpp/earley_parser.h:97]() |
| `repeat_count` | `int32_t` | Repetition counter for `kRepeat` elements [cpp/earley_parser.h:100]() |
| `partial_codepoint` | `int32_t` | Accumulated Unicode codepoint for multi-byte sequences [cpp/earley_parser.h:103]() |
| `budget_deadline` | `int32_t` | Token budget deadline for the current rule [cpp/earley_parser.h:94]() |
| `char_budget_deadline` | `int32_t` | Codepoint budget deadline for the current rule [cpp/earley_parser.h:110]() |
| `active_temperature_rule_id` | `int32_t` | Innermost rule specifying sampling temperature [cpp/earley_parser.h:106]() |

Sources: [cpp/earley_parser.h:44-162]()

### State History Tracking

`EarleyParser` maintains scanable states and completion history using `Compact2DArray` structures [cpp/earley_parser.h:219-269]().

### Parser State History Data Flow

```mermaid
graph TB
    subgraph "EarleyParser History"
        SLHS["scanable_state_history_<br/>Compact2DArray&lt;ParserState&gt;"]
        RCLS["rule_id_to_completable_states_<br/>Compact2DArray&lt;pair&lt;int32_t, ParserState&gt;&gt;"]
        IC["is_completed_<br/>vector&lt;bool&gt;"]
    end
    
    subgraph "GrammarMatcher History"
        TLH["token_length_history<br/>deque&lt;int&gt;"]
    end
    
    subgraph "Input Position i"
        States_i["Scanable states<br/>after input[i-1]"]
        Completable_i["Completable rule states<br/>at position i"]
        Completed_i["Can accept<br/>stop token?"]
        TokenLen_i["Bytes in<br/>token i"]
    end
    
    SLHS --> States_i
    RCLS --> Completable_i
    IC --> Completed_i
    TLH --> TokenLen_i
```

**Key Properties:**
1. **Scanable State History**: Stores states capable of accepting the next byte [cpp/earley_parser.h:254]().
2. **Completable States**: Maps rule IDs to parent states for Earley completion [cpp/earley_parser.h:248]().
3. **Token Length History**: Maps token counts to byte lengths for multi-byte rollbacks [cpp/grammar_matcher.cc:414]().

Sources: [cpp/earley_parser.h:242-269](), [cpp/grammar_matcher.cc:414]()

### Rollback Mechanism

Rollback reverts the matcher state by a specified number of tokens, supporting speculative decoding trees via `TraverseDraftTreeRecursive` [cpp/grammar_matcher.cc:55-126]().

### Rollback Sequence

```mermaid
sequenceDiagram
    participant Client
    participant GMI as "GrammarMatcher::Impl"
    participant EP as "EarleyParser"
    participant TLH as "token_length_history"
    
    Client->>GMI: Rollback(num_tokens=2)
    GMI->>TLH: Check history size
    TLH-->>GMI: size = 5 (sufficient)
    
    loop For each token to rollback
        GMI->>TLH: steps = token_length_history.back()
        TLH-->>GMI: steps = bytes in token
        GMI->>EP: PopLastStates(steps)
        EP->>EP: PopBack(cnt) from rule states & history
        GMI->>TLH: token_length_history.pop_back()
    end
    
    GMI-->>Client: Rollback complete
```

Sources: [cpp/grammar_matcher.cc:838-848](), [cpp/earley_parser.cc:107-124]()

## Budgets and Captures

### Token and Character Budgets

Grammar rules can specify `max_tokens` and `max_chars` attributes tracked via `budget_deadline` and `char_budget_deadline` [cpp/earley_parser.h:94-110]().
* **`max_tokens`**: Limits token consumption within a rule scope.
* **`max_chars`**: Limits Unicode codepoint consumption across token boundaries [tests/python/test_max_chars.py:45-54](). `char_count_history_` and `char_budget_entry_history_` manage enforcement and rollback [cpp/earley_parser.cc:118-123]().

Sources: [cpp/earley_parser.h:94-110](), [cpp/earley_parser.cc:118-123](), [tests/python/test_max_chars.py:45-54]()

### Captures

Captures allow extracting portions of generated text matching named rules.
* **`capture_tracking_`**: Enables capture recording [cpp/earley_parser.h:260]().
* **`capture_event_history_`**: Stores `CaptureEvent` records [cpp/earley_parser.h:263]().
* **`RecordCaptureEvent`**: Invoked during the `Complete` phase [cpp/earley_parser.cc:70-99]().

Sources: [cpp/earley_parser.h:260-263](), [cpp/earley_parser.cc:70-99]()

## Stop Token Handling

Termination requires accepting a stop token after reaching completion, unless auto-terminate mode (`terminate_without_stop_token`) is active [cpp/grammar_matcher.cc:468-489]().

Sources: [cpp/grammar_matcher.cc:468-489]()

## Termination and Reset

The `Reset()` method restores the parser to initial conditions, clearing history and resetting state arrays [cpp/earley_parser.cc:353-366]().

Sources: [cpp/earley_parser.cc:353-366]()

## Integration with Batch Processing

`BatchGrammarMatcher` provides parallel token and string acceptance across multiple matchers using a thread pool [cpp/grammar_matcher.cc:453-461]().

Sources: [cpp/grammar_matcher.cc:453-461]()

## State Validation and Error Handling

| Validation Check | Location | Error Handling |
|-----------------|----------|----------------|
| Token ID in range | `AcceptToken` | Log warning, return false [cpp/grammar_matcher.cc:513-517]() |
| Not already terminated | `AcceptToken` | Log warning, return false [cpp/grammar_matcher.cc:492-496]() |
| Not a special token | `AcceptToken` | Log warning, return false [cpp/grammar_matcher.cc:524-531]() |
| Stop token at completion | `AcceptStopToken` | Return false if grammar not complete [cpp/grammar_matcher.cc:471-474]() |
| Sufficient rollback history | `PopLastStates` | `XGRAMMAR_LOG(FATAL)` if out of bounds [cpp/earley_parser.cc:109-111]() |

Sources: [cpp/grammar_matcher.cc:491-555](), [cpp/earley_parser.cc:107-124]()

---

# Page: Token Bitmask Generation

# Token Bitmask Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/earley_parser.cc](cpp/earley_parser.cc)
- [cpp/earley_parser.h](cpp/earley_parser.h)
- [cpp/grammar_matcher.cc](cpp/grammar_matcher.cc)
- [include/xgrammar/matcher.h](include/xgrammar/matcher.h)
- [python/xgrammar/matcher.py](python/xgrammar/matcher.py)
- [tests/python/test_grammar_matcher_basic.py](tests/python/test_grammar_matcher_basic.py)

</details>



Token bitmask generation is the core runtime operation that determines which tokens are valid at the current parser state. This process queries the Earley parser for active states, retrieves or computes token validity information for each state, and produces a compact bitmask that can be efficiently applied to model logits. For information about how bitmasks are applied to logits, see [8.4 Hardware Acceleration Kernels](). For information about how tokens are accepted after selection, see [8.2 Token Acceptance and State Management]().

## Bitmask Format and Data Structures

Token bitmasks use a compact bitwise representation to minimize memory overhead and enable efficient GPU operations.

### Bitmask Storage Format

The bitmask is stored as an `int32` array (using `int32` for compatibility with older PyTorch versions and DLPack standards) where each bit represents one token:
- Bit value `1`: token is **accepted** (allowed)
- Bit value `0`: token is **rejected** (masked)

For a vocabulary of size `V`, the bitmask requires `(V + 31) / 32` `int32` elements [cpp/grammar_matcher.cc:42-42](). The bitmask can be 1D (single request) or 2D (batched requests) with shape `(batch_size, ceil(vocab_size / 32))` [cpp/grammar_matcher.cc:166-184](). The DLPack data type is defined as 32-bit signed integer [cpp/grammar_matcher.cc:44-44]().

Sources: [cpp/grammar_matcher.cc:42-44](), [cpp/grammar_matcher.cc:166-184]()

### Key Data Structures

The generation process relies on the `AdaptiveTokenMask` and temporary bitsets to aggregate constraints from multiple parallel parser states.

"Token Bitmask Generation Data Flow"
```mermaid
graph TB
    ParserStates["ParserState[]"]
    AdaptiveCache["adaptive_token_mask_cache_"]
    AdaptiveMask["AdaptiveTokenMask"]
    TmpAccepted["tmp_accepted_bitset_"]
    TmpRejected["tmp_rejected_indices_"]
    FinalBitmask["int32* bitmask_data_ptr"]
    
    ParserStates --> AdaptiveCache
    AdaptiveCache --> AdaptiveMask
    AdaptiveMask --> TmpAccepted
    AdaptiveMask --> TmpRejected
    TmpAccepted --> FinalBitmask
    TmpRejected --> FinalBitmask
```

Sources: [cpp/grammar_matcher.cc:633-651](), [cpp/compiled_grammar_impl.h:50-86]()

**`AdaptiveTokenMask`** stores precomputed token validity for a specific parser state [cpp/compiled_grammar_impl.h:50-86](). It has three storage strategies (`StoreType`) [cpp/compiled_grammar_impl.h:51-51]():
- **`kAcceptedBitset`**: Stores accepted tokens as a bitset (when accepted tokens are common).
- **`kAccepted`**: Stores accepted token indices (when accepted tokens are sparse).
- **`kRejected`**: Stores rejected token indices (when rejected tokens are sparse).

The `uncertain_indices` field contains tokens whose validity depends on parent rule context (epsilon closures and completions) and must be tested dynamically via simulation [cpp/compiled_grammar_impl.h:85-85]().

Sources: [cpp/compiled_grammar_impl.h:50-86]()

## FillNextTokenBitmask Algorithm

The `FillNextTokenBitmask` method is the main entry point for token bitmask generation. It coordinates cache lookups, uncertain token testing, and multi-state mask combination.

### Algorithm Overview

"FillNextTokenBitmask Implementation Logic"
```mermaid
flowchart TB
    Start["GrammarMatcher::FillNextTokenBitmask"]
    GetStates["Get latest scanable states"]
    InitTmp["Initialize temporary structures"]
    LoopStates["For each ParserState"]
    LookupCache["Lookup AdaptiveTokenMask"]
    CheckStoreType["Check StoreType"]
    UnionBitset["Union into accepted bitset"]
    UnionIndices["Add indices to bitset"]
    ProcessRejected["Process rejected set"]
    TestUncertain["Test uncertain tokens"]
    UpdateDelta["Update rejected delta"]
    IntersectRejected["Intersect rejected sets"]
    CheckCompleted["Check IsCompleted"]
    SetBitmask["SetTokenBitmask output"]
    Return["Return !all_true"]

    Start --> GetStates
    GetStates --> InitTmp
    InitTmp --> LoopStates
    LoopStates --> LookupCache
    LookupCache --> CheckStoreType
    CheckStoreType -->|kAcceptedBitset| UnionBitset
    CheckStoreType -->|kAccepted| UnionIndices
    CheckStoreType -->|kRejected| ProcessRejected
    UnionBitset --> TestUncertain
    UnionIndices --> TestUncertain
    ProcessRejected --> TestUncertain
    TestUncertain --> UpdateDelta
    UpdateDelta --> IntersectRejected
    IntersectRejected --> LoopStates
    LoopStates -->|done| CheckCompleted
    CheckCompleted --> SetBitmask
    SetBitmask --> Return
```

Sources: [cpp/grammar_matcher.cc:633-786]()

### Main Algorithm Steps

The implementation at [cpp/grammar_matcher.cc:633-786]() follows these steps:

1.  **Retrieve Parser States**: Get all scanable states from the `EarleyParser`. These represent all possible parsing positions that can accept input characters [cpp/grammar_matcher.cc:638-640]().
2.  **Initialize Accumulators**:
    -   `tmp_accepted_bitset_`: A `DynamicBitset` for accumulating accepted tokens (union across states) [cpp/grammar_matcher.cc:642-644]().
    -   `tmp_rejected_indices_`: A list starting with `{-1}` representing the universal set for intersection [cpp/grammar_matcher.cc:645-646]().
3.  **First Pass - Gather Precomputed Masks**: For each state, look up its `AdaptiveTokenMask` from the cache and merge:
    -   If `kAcceptedBitset` or `kAccepted`: Union accepted tokens into `tmp_accepted_bitset_` [cpp/grammar_matcher.cc:671-679]().
    -   If `kRejected`: Defer for intersection computation [cpp/grammar_matcher.cc:680-682]().
4.  **Second Pass - Test Uncertain Tokens**: For each state, test tokens in `uncertain_indices` by temporarily advancing the `EarleyParser` in a simulation mode [cpp/grammar_matcher.cc:695-765]().
5.  **Combine Rejected Sets**: Perform set intersection of all rejected token lists using `IntsetIntersection` [cpp/grammar_matcher.cc:773-775]().
6.  **Populate Output Bitmask**: Call `SetTokenBitmask` to write the final combined mask, including stop tokens if the grammar is completed [cpp/grammar_matcher.cc:783-784]().

Sources: [cpp/grammar_matcher.cc:633-786]()

## Uncertain Token Processing via Simulation

Uncertain tokens are those whose validity depends on whether they can complete the current rule and be accepted by parent rules. Testing them requires temporarily advancing the `EarleyParser`.

### Simulation Algorithm

"Uncertain Token Simulation with Prefix Optimization"
```mermaid
flowchart TB
    Start["For each token_idx in uncertain_indices"]
    CheckAccepted["Check if in tmp_accepted_bitset_"]
    CheckRejectedRange["Check if in rejected subtree range"]
    GetToken["Get token string from decoded vocab"]
    FindLCP["Find LCP with previous token"]
    CheckLCPvsMatched["Compare LCP length"]
    RejectSubtree["Reject entire subtree"]
    Rollback["Rollback parser states"]
    Advance["Advance parser via EarleyParser::Advance"]
    CheckResult["Check if all bytes accepted"]
    UpdateAccepted["Mark as accepted"]
    UpdateRejected["Add to rejected delta"]
    Next["Next uncertain token"]

    Start --> CheckAccepted
    CheckAccepted -->|yes| Next
    CheckAccepted -->|no| CheckRejectedRange
    CheckRejectedRange -->|yes| Next
    CheckRejectedRange -->|no| GetToken
    GetToken --> FindLCP
    FindLCP --> CheckLCPvsMatched
    CheckLCPvsMatched -->|"lcp > prev"| RejectSubtree
    CheckLCPvsMatched -->|"lcp < prev"| Rollback
    CheckLCPvsMatched -->|"lcp == prev"| Advance
    RejectSubtree --> Next
    Rollback --> Advance
    Advance --> CheckResult
    CheckResult -->|yes| UpdateAccepted
    CheckResult -->|no| UpdateRejected
    UpdateAccepted --> Next
    UpdateRejected --> Next
```

Sources: [cpp/grammar_matcher.cc:695-765](), [cpp/earley_parser.cc:107-124]()

### Optimization: Prefix Reuse and Subtree Rejection

The algorithm leverages the fact that `sorted_decoded_vocab` orders tokens by codepoint. This allows a trie-like optimization:
-   **Prefix Reuse**: If token B shares a prefix with token A, we only need to rollback the parser to the LCP and then advance with the unique suffix of B using `PopLastStates` [cpp/grammar_matcher.cc:727-732](), [cpp/earley_parser.cc:107-124]().
-   **Subtree Rejection**: If a prefix is found to be invalid, all subsequent tokens in the sorted vocabulary that share that prefix (the "subtree") are automatically rejected without further testing by checking the trie range [cpp/grammar_matcher.cc:715-722]().

Sources: [cpp/grammar_matcher.cc:695-765](), [cpp/earley_parser.cc:107-124]()

## Final Bitmask Assembly

After combining masks from all states, the final step populates the output bitmask array (a `DLTensor`).

### SetTokenBitmask Logic

The `SetTokenBitmask` function converts the accumulated accepted/rejected sets into the packed bitset format.

| Component | Logic | Code Pointer |
| :--- | :--- | :--- |
| **Initial Mask** | If `rejected_indices` is empty, use `accepted_bitset`. Otherwise, start with all-true and clear `rejected_indices`. | [cpp/grammar_matcher.cc:913-930]() |
| **Stop Tokens** | Set bits for `stop_token_ids` only if `can_reach_end` is true. | [cpp/grammar_matcher.cc:932-946]() |
| **Special Tokens** | Always clear bits for `special_token_ids` to ensure they are never generated. | [cpp/grammar_matcher.cc:948-951]() |
| **Final Write** | Copy bits to the target `DLTensor` data pointer. | [cpp/grammar_matcher.cc:953-957]()

Sources: [cpp/grammar_matcher.cc:904-959]()

### Multi-State Combination Rules

The `GrammarMatcher` maintains multiple parallel paths in `scanable_state_history_`. The combination logic is:
-   **Accepted Tokens**: Union across all states (`tmp_accepted_bitset_ |= mask.accepted_bitset`) [cpp/grammar_matcher.cc:671-679]().
-   **Rejected Tokens**: Intersection across all states (`IntsetIntersection(&tmp_rejected_indices_, delta)`) [cpp/grammar_matcher.cc:773-775]().

This ensures that a token is allowed if at least one parsing path can accept it, and rejected only if all paths reject it.

Sources: [cpp/grammar_matcher.cc:671-775]()

## Integration with Batch Processing

For high-throughput inference, `BatchGrammarMatcher` provides a parallelized version of bitmask generation.

-   **`BatchFillNextTokenBitmask`**: Distributes bitmask generation for multiple `GrammarMatcher` objects across a thread pool [cpp/grammar_matcher.cc:1143-1190]().
-   **Hardware Backends**: The bitmask is consumed by hardware-specific kernels for logit masking (CPU, Triton, CUDA, MLX). See [8.4 Hardware Acceleration Kernels]() for details on backend selection.

Sources: [cpp/grammar_matcher.cc:1143-1190](), [python/xgrammar/matcher.py:163-170]()

---

# Page: Hardware Acceleration Kernels

# Hardware Acceleration Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark/README.md](examples/benchmark/README.md)
- [examples/benchmark/bench_apply_token_bitmask_inplace.py](examples/benchmark/bench_apply_token_bitmask_inplace.py)
- [python/xgrammar/kernels/__init__.py](python/xgrammar/kernels/__init__.py)
- [python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py](python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py)
- [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.cu](python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.cu)
- [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py](python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py)
- [python/xgrammar/kernels/apply_token_bitmask_inplace_torch.py](python/xgrammar/kernels/apply_token_bitmask_inplace_torch.py)
- [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py](python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py)
- [tests/python/test_token_bitmask_operations.py](tests/python/test_token_bitmask_operations.py)

</details>



This document describes the hardware-accelerated kernel implementations for applying token bitmasks to logits during constrained generation. These kernels form the performance-critical path in the token generation loop, where the bitmask computed by the grammar matcher is applied to LLM logits to enforce grammar constraints.

For information about how bitmasks are generated from grammar states, see **8.3 Token Bitmask Generation**. For the overall runtime matching process, see **8 Runtime Matching Engine**.

---

## Overview

XGrammar provides multiple backend implementations of the `apply_token_bitmask_inplace` operation, each optimized for different hardware platforms and deployment scenarios:

| Backend | Target Hardware | Implementation Method | Primary Use Case |
|---------|----------------|----------------------|------------------|
| **CPU** | x86/ARM CPUs | Native C++ / PyTorch dispatcher | CPU-only inference |
| **Triton** | NVIDIA/AMD GPUs | Triton JIT compilation | Default GPU backend |
| **CUDA** | NVIDIA GPUs | Native CUDA C++ Extension (`.cu`) | High-performance C++ integration |
| **MLX** | Apple Silicon | MLX Native Ops | macOS/Metal inference |
| **Torch Compile** | Cross-platform | PyTorch compiler / pure PyTorch | Fallback / Integration |

The operation modifies logits in-place by setting masked token logits to `-inf`, preventing the LLM from sampling tokens that would violate the grammar.

Sources: [python/xgrammar/kernels/__init__.py:1-8](), [python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py:10-15]()

---

## Bitmask Format and Operation

The token bitmask is a compact bit-packed representation stored as an `int32` tensor with shape `(batch_size, (vocab_size + 31) // 32)`. Each bit represents whether a token is allowed (`1`) or masked (`0`) at the current grammar state.

### Bitmask Data Flow

```mermaid
graph TD
    subgraph "Natural-Language-Space-(Logic)"
        A["Constraint: Token 'ID' is allowed?"]
        B["Grammar-State-Machine"]
    end

    subgraph "Code-Entity-Space-(XGrammar)"
        C["GrammarMatcher::fill_next_token_bitmask"]
        D["torch.Tensor-(dtype=int32)"]
        E["apply_token_bitmask_inplace_triton"]
        F["apply_token_bitmask_inplace_cuda"]
    end

    A --> B
    B --> C
    C -->|"Generate"| D
    D -->|"Input-to-Kernel"| E
    D -->|"Input-to-Kernel"| F
```
Sources: [tests/python/test_token_bitmask_operations.py:29-38](), [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:96-104]()

**Bit Packing Logic:**
- Token `0` maps to bit `0` of `bitmask[batch_id, 0]` [tests/python/test_token_bitmask_operations.py:32-33]()
- Token `35` maps to bit `3` of `bitmask[batch_id, 1]` ($35 = 32 + 3$)
- Token `127` maps to bit `31` of `bitmask[batch_id, 3]` ($127 = 96 + 31$)

Sources: [tests/python/test_token_bitmask_operations.py:29-38]()

---

## Triton Backend (Default GPU)

The Triton backend provides a high-performance GPU implementation using Triton's Python DSL for kernel authoring. This serves as the default GPU backend for CUDA tensors.

```mermaid
graph TB
    subgraph "Triton-Kernel-Architecture"
        Grid["Grid: (NUM_SMS,)"]
        WorkDist["Work-Distribution:<br/>tl.program_id(0) → row_id, block_offset"]
        LoadBitmask["tl.load(bitmask_ptr)<br/>(int32 values)"]
        Unpack["Unpack-bits:<br/>(packed >> tl.arange(0,32)) & 1"]
        WriteMasked["tl.store(logits_ptr, -inf)<br/>Mask: vocab_mask & bitmask"]
    end
    
    subgraph "Configuration-[python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py]"
        NumSMS["NUM_SMS: multi_processor_count"]
        BlockSize["BLOCK_SIZE: 4096"]
    end
    
    Grid --> WorkDist
    WorkDist --> LoadBitmask
    LoadBitmask --> Unpack
    Unpack --> WriteMasked
    
    NumSMS --> Grid
    BlockSize --> WorkDist
```
Sources: [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:12-87]()

**Kernel Implementation Details:**
1. **Grid Configuration:** Launches `NUM_SMS` thread blocks corresponding to the GPU's multi-processor count [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:86-87]().
2. **Work Distribution:** Each block processes multiple row-block pairs through a persistent loop: `for work_id in tl.range(pid, num_rows * num_blocks, NUM_SMS)` [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:61-63]().
3. **Bit Unpacking:** Loads packed `int32` bitmask values and unpacks them into boolean arrays via bitwise shifts: `((packed_bitmask[:, None] >> (tl.arange(0, 32)[None, :])) & 1) == 0` [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:69-73]().
4. **Conditional Store:** Writes `-inf` only to masked indices: `tl.store(..., -float("inf"), vocab_mask & bitmask)` [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:75-77]().

**AMD GPU Support:** The kernel detects AMD architectures via `gcnArchName` and adjusts `WARP_SIZE` to `64` for non-Navi architectures, while maintaining `32` for NVIDIA and modern AMD architectures [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:89-94]().

Sources: [python/xgrammar/kernels/apply_token_bitmask_inplace_triton.py:12-129]()

---

## CUDA Native Backend

The CUDA native backend compiles custom CUDA C++ extensions on the fly using PyTorch's `cpp_extension.load_inline` referencing `apply_token_bitmask_inplace_cuda.cu`.

### CUDA Implementation Flow

```mermaid
flowchart TD
    subgraph "Initialization-[python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py]"
        Check["_check_cuda_toolchain()"]
        RemoveFlags["_remove_torch_nvcc_flags()"]
        LoadSource["_load_torch_ops()"]
    end

    subgraph "Kernel-[python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.cu]"
        Dispatch1["ApplyTokenBitmaskInplaceDispatchToPackedT"]
        Dispatch2["ApplyTokenBitmaskInplaceDispatchToBitsPerThread"]
        Kernel["LogitsBitmaskKernel"]
    end

    Check --> RemoveFlags
    RemoveFlags --> LoadSource
    LoadSource -->|"JIT-Compile"| Dispatch1
    Dispatch1 --> Dispatch2
    Dispatch2 --> Kernel
```
Sources: [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py:72-96](), [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.cu:120-159]()

**Implementation Details:**
- **Vectorization:** Supports `float4` alignment for optimal memory bandwidth utilization when tensor strides permit [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.cu:171-180]().
- **Hierarchical Dispatch:** `ApplyTokenBitmaskInplaceDispatchToBitsPerThread` selects block and grid configurations based on `num_bits_per_thread` (thresholds at 4, 8, 16, or 32) [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.cu:131-159]().
- **Supported Data Types:** Handles `float32`, `float16`, and `bfloat16` types with specialized negative infinity representation macros [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.cu:26-50]().
- **Torch Compile Integration:** Registers a fake kernel via `torch.library.register_fake` to support `torch.compile` with `fullgraph=True` [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py:99-107]().

Sources: [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.py:72-119](), [python/xgrammar/kernels/apply_token_bitmask_inplace_cuda.cu:37-180]()

---

## Apple Silicon (MLX) Backend

The MLX backend provides an optimized implementation for Apple Silicon architectures using Metal Shading Language and MLX framework primitives.

**Implementation Details:**
- **Metal Interop:** Automatically engaged when `MLX_AVAILABLE` is true and Apple Silicon MPS backend is active [tests/python/test_token_bitmask_operations.py:26-27]().
- **Integration:** Exposed via `apply_token_bitmask_mlx` in `python/xgrammar/kernels/apply_token_bitmask_mlx.py` and wrapped inside `XGrammarLogitsProcessor` for `mlx-lm` pipelines [python/xgrammar/contrib/mlxlm.py:17-35]().

Sources: [tests/python/test_token_bitmask_operations.py:10-27](), [python/xgrammar/contrib/mlxlm.py:17-35]()

---

## CPU Backend

The CPU backend interfaces directly with the C++ core engine (`_core.kernels.apply_token_bitmask_inplace_cpu`), handling CPU tensors across different precisions (`float32`, `float16`, `bfloat16`).

**Implementation Details:**
- Validates tensor devices and dimensions (`dim == 1` or `dim == 2`) [python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py:17-26]().
- Extracts underlying data pointers and strides via `.data_ptr()` and `.stride()` [python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py:28-40]().
- Dispatches to the compiled C++ implementation based on tensor dtype [python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py:50-87]().

Sources: [python/xgrammar/kernels/apply_token_bitmask_inplace_cpu.py:10-87]()

---

## Torch Compile Backend

The Torch Compile backend provides a pure PyTorch implementation designed for compatibility with `torch.compile` and generic non-CUDA devices.

**Implementation Details:**
- **Bit Expansion:** Expands the bitmask by repeating each `int32` element 32 times along the dimension [python/xgrammar/kernels/apply_token_bitmask_inplace_torch.py:12-16]().
- **Bit Extraction:** Computes bit indices and extracts individual bit flags using bitwise right-shift and mask operations [python/xgrammar/kernels/apply_token_bitmask_inplace_torch.py:14-18]().
- **In-Place Modification:** Applies `masked_fill_` to update logits with `-inf` at restricted token positions [python/xgrammar/kernels/apply_token_bitmask_inplace_torch.py:20-21]().

Sources: [python/xgrammar/kernels/apply_token_bitmask_inplace_torch.py:1-21]()

---

## Performance and Benchmarking

XGrammar includes benchmark suites under `examples/benchmark/` to measure overhead and scaling across backends on accelerators like the NVIDIA H100.

### H100 Performance Comparison (128k Vocab)

| Batch Size | Masked Count | Torch Compile (Baseline) | Triton (Speedup) | CUDA (Speedup) |
|-----------:|-------------:|-------------------------:|-----------------:|---------------:|
| 64 | 1 | 48.59 us | 13.10 us (3.71x) | 9.68 us (5.02x) |
| 512 | 1 | 349.84 us | 67.34 us (5.20x) | 37.06 us (9.44x) |
| 4096 | 127,000 | 2720.67 us | 1935.24 us (1.41x) | 1207.38 us (2.25x) |

Sources: [examples/benchmark/README.md:28-46]()

**Key Findings:**
- Specialized CUDA and Triton kernels achieve up to **11.5x speedup** over `torch.compile` baselines at scale [examples/benchmark/README.md:44]().
- Native CUDA C++ kernels outperform Triton at very high batch sizes ($4096+$) due to finely tuned thread block dispatch [examples/benchmark/README.md:44-46]().
- Acceleration benefits are most pronounced under sparse masking constraints (low `masked_cnt`) [examples/benchmark/README.md:38-41]().

Sources: [examples/benchmark/README.md:28-46](), [examples/benchmark/bench_apply_token_bitmask_inplace.py:61-137]()

---

# Page: LLM Integration Patterns

# LLM Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/defining_structures/json_generation.md](docs/defining_structures/json_generation.md)
- [docs/index.rst](docs/index.rst)
- [docs/start/constrained_decoding.md](docs/start/constrained_decoding.md)
- [docs/start/quick_start.md](docs/start/quick_start.md)
- [docs/using_xgrammar/engine_integration.md](docs/using_xgrammar/engine_integration.md)
- [examples/benchmark/bench_grammar_compile_mask_gen.py](examples/benchmark/bench_grammar_compile_mask_gen.py)
- [examples/hf_transformers/transformers_example.py](examples/hf_transformers/transformers_example.py)
- [python/xgrammar/contrib/__init__.py](python/xgrammar/contrib/__init__.py)
- [python/xgrammar/contrib/hf.py](python/xgrammar/contrib/hf.py)
- [python/xgrammar/contrib/mlxlm.py](python/xgrammar/contrib/mlxlm.py)
- [python/xgrammar/kernels/apply_token_bitmask_mlx.py](python/xgrammar/kernels/apply_token_bitmask_mlx.py)

</details>



This page provides practical patterns and examples for integrating XGrammar with LLM inference engines to enable grammar-constrained generation [docs/using_xgrammar/engine_integration.md:1-5](). It focuses on the runtime integration code needed to apply grammar constraints during token generation, including bitmask operations, device management, batch processing, and framework-specific contrib integrations [docs/using_xgrammar/engine_integration.md:1-5](), [python/xgrammar/contrib/hf.py:1-4](), [python/xgrammar/contrib/mlxlm.py:1-4]().

XGrammar is designed for high performance and has been integrated into major inference engines including vLLM, SGLang, TensorRT-LLM, and MLC-LLM [docs/using_xgrammar/engine_integration.md:1-5]().

## Core Integration Pattern

The fundamental pattern for grammar-constrained generation involves a tight decoding loop where the matcher generates token bitmasks that are applied to LLM logits before sampling [docs/using_xgrammar/engine_integration.md:44-64](). This pattern consists of three primary integration points in each decoding step [docs/using_xgrammar/engine_integration.md:44-64]():
1. **Fill the token bitmask** via `xgr.GrammarMatcher.fill_next_token_bitmask` [docs/using_xgrammar/engine_integration.md:46-51]().
2. **Apply the bitmask to the logits** via `xgr.apply_token_bitmask_inplace` [docs/using_xgrammar/engine_integration.md:54-58]().
3. **Accept the sampled token** via `xgr.GrammarMatcher.accept_token` [docs/using_xgrammar/engine_integration.md:60-64]().

### System Integration Flow
The following diagram bridges the **Natural Language Space** (User Prompts/LLM Output) to the **Code Entity Space** (`xgr.GrammarMatcher`, `xgr.apply_token_bitmask_inplace`, etc.).

```mermaid
sequenceDiagram
    participant LLM as "LLMInferenceEngine"
    participant Matcher as "xgr.GrammarMatcher"
    participant Bitmask as "TokenBitmaskTensor"
    participant Logits as "LogitsTensor"
    
    Note over LLM,Logits: "Initialization Phase"
    LLM->>Matcher: "xgr.GrammarMatcher(compiled_grammar)"
    LLM->>Bitmask: "xgr.allocate_token_bitmask(batch_size, vocab_size)"
    
    Note over LLM,Logits: "Generation Loop (Token-by-Token)"
    loop Until "matcher.is_terminated()"
        LLM->>Matcher: "matcher.fill_next_token_bitmask(token_bitmask, index)"
        Note over Matcher: "Query Earley parser state & combine adaptive masks"
        Matcher->>Bitmask: "Write packed int32 bitmask"
        
        LLM->>Bitmask: "Transfer to GPU (non-blocking)"
        LLM->>Logits: "xgr.apply_token_bitmask_inplace(logits, token_bitmask)"
        Note over Logits: "Masked tokens set to -inf"
        
        LLM->>Logits: "Sample token from masked distribution"
        Logits->>LLM: "token_id"
        
        LLM->>Matcher: "matcher.accept_token(token_id)"
    end
```

The basic Python implementation follows this structure [docs/using_xgrammar/engine_integration.md:9-67](), [examples/hf_transformers/transformers_example.py:28-58](), [python/xgrammar/contrib/hf.py:68-106]():

```python
# Initialization
tokenizer_info = xgr.TokenizerInfo.from_huggingface(tokenizer, vocab_size=full_vocab_size)
compiler = xgr.GrammarCompiler(tokenizer_info)
compiled_grammar = compiler.compile_builtin_json_grammar()
matcher = xgr.GrammarMatcher(compiled_grammar)

# Allocate CPU bitmask
token_bitmask = xgr.allocate_token_bitmask(batch_size=1, vocab_size=tokenizer_info.vocab_size)

# Generation loop
while not matcher.is_terminated():
    # 1. Generate token constraints
    matcher.fill_next_token_bitmask(token_bitmask)
    
    # 2. Transfer bitmask to GPU (if needed)
    token_bitmask_gpu = token_bitmask.to(device='cuda', non_blocking=True)
    
    # 3. Apply constraints to logits
    xgr.apply_token_bitmask_inplace(logits, token_bitmask_gpu)
    
    # 4. Sample token
    token_id = sample_from_logits(logits)
    
    # 5. Update matcher state
    if not matcher.accept_token(token_id):
        raise RuntimeError("Token rejected by grammar")
```

Sources: [docs/using_xgrammar/engine_integration.md:9-67](), [examples/hf_transformers/transformers_example.py:28-58](), [python/xgrammar/contrib/hf.py:68-106](), [examples/benchmark/bench_grammar_compile_mask_gen.py:27-42]()

## Bitmask Operations

### Bitmask Allocation and Format

Token bitmasks are represented as `int32` tensors with shape `(batch_size, (vocab_size + 31) // 32)` [docs/start/workflow_of_xgrammar.md:136-143](). Each `int32` word packs 32 individual token permission bits, where bit `i` specifies whether token `(word_index * 32 + i)` is permitted [python/xgrammar/contrib/hf.py:81-81](). Bitmask generation executes on the CPU, running asynchronously or overlapping with GPU forward passes [docs/using_xgrammar/engine_integration.md:38-42]().

```mermaid
graph LR
    subgraph BitmaskLayout["xgr.allocate_token_bitmask Structure"]
        A["BatchDimension<br/>(batch_size)"]
        B["PackedDimension<br/>((vocab_size + 31) // 32)"]
    end
    
    subgraph WordLayout["Single int32 Word"]
        C["Bit31: Token31"]
        D["Bit30: Token30"]
        E["..."]
        F["Bit1: Token1"]
        G["Bit0: Token0"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    subgraph TokenState["Token State"]
        H["1 = Allowed"]
        I["0 = Masked (-inf)"]
    end
```

| Function / Class | Purpose | Return Type / Details |
|------------------|---------|-----------------------|
| `xgr.allocate_token_bitmask(batch_size, vocab_size)` | Allocate CPU bitmask initialized to all-allowed [docs/start/workflow_of_xgrammar.md:136-140]() | `torch.Tensor` (`int32`, CPU) |
| `xgr.apply_token_bitmask_inplace(logits, bitmask)` | Mask logits in-place using the bitmask tensor [docs/using_xgrammar/engine_integration.md:54-58]() | `None` |

Sources: [docs/using_xgrammar/engine_integration.md:46-59](), [docs/start/workflow_of_xgrammar.md:136-143](), [python/xgrammar/contrib/hf.py:81-81](), [python/xgrammar/contrib/mlxlm.py:21-21](), [python/xgrammar/kernels/apply_token_bitmask_mlx.py:9-25](), [examples/benchmark/bench_grammar_compile_mask_gen.py:143-143]()

### Applying Bitmasks to Logits

The `xgr.apply_token_bitmask_inplace` function updates logits in-place by setting prohibited token scores to `-inf` [docs/using_xgrammar/engine_integration.md:54-58](). For Apple Silicon (Metal), `xgr.kernels.apply_token_bitmask_mlx` views the bitmask as `uint8` and indexes into precomputed `-inf` lookup blocks [python/xgrammar/kernels/apply_token_bitmask_mlx.py:21-25]().

Sources: [python/xgrammar/contrib/hf.py:106-106](), [python/xgrammar/kernels/apply_token_bitmask_mlx.py:8-25](), [examples/benchmark/bench_grammar_compile_mask_gen.py:38-38]()

## Contrib Integrations

XGrammar provides ready-to-use integration modules under `xgrammar.contrib`.

### HuggingFace Transformers

`xgr.contrib.hf.LogitsProcessor` integrates XGrammar directly into the HuggingFace `model.generate()` loop [python/xgrammar/contrib/hf.py:14-14]().

```python
import xgrammar as xgr
from xgrammar.contrib.hf import LogitsProcessor

# 1. Compile grammar
tokenizer_info = xgr.TokenizerInfo.from_huggingface(tokenizer, vocab_size=full_vocab_size)
grammar_compiler = xgr.GrammarCompiler(tokenizer_info)
compiled_grammar = grammar_compiler.compile_builtin_json_grammar()

# 2. Instantiate logits_processor
xgr_logits_processor = LogitsProcessor(compiled_grammar)

# 3. Call generate()
generated_ids = model.generate(
    **model_inputs, 
    max_new_tokens=512, 
    logits_processor=[xgr_logits_processor]
)
```

**Implementation Details:**
- **Lazy Initialization**: `LogitsProcessor.__call__` instantiates `xgr.GrammarMatcher` objects and allocates the bitmask tensor upon the first invocation based on the active batch size [python/xgrammar/contrib/hf.py:68-81]().
- **State Tracking**: Uses a `prefilled` flag to manage initial generation steps where no token has been sampled yet [python/xgrammar/contrib/hf.py:89-92]().
- **Token Acceptance**: Calls `matcher.accept_token()` on the previously sampled token found at `input_ids[i][-1]` [python/xgrammar/contrib/hf.py:93-96]().

Sources: [python/xgrammar/contrib/hf.py:14-114](), [examples/hf_transformers/transformers_example.py:54-58]()

### MLX-LM (Apple Silicon)

`xgr.contrib.mlxlm.XGrammarLogitsProcessor` adapts XGrammar for Apple's `mlx_lm` framework [python/xgrammar/contrib/mlxlm.py:17-17](), utilizing Metal-accelerated kernels [python/xgrammar/contrib/mlxlm.py:32-34]().

```python
class XGrammarLogitsProcessor:
    def __init__(self, grammar: xgrammar.CompiledGrammar, max_rollback_tokens: int = 16):
        self.matcher = xgrammar.GrammarMatcher(grammar, max_rollback_tokens=max_rollback_tokens)
        self.vocab_size = grammar.tokenizer_info.vocab_size
        self.bitmask = xgrammar.allocate_token_bitmask(1, self.vocab_size)

    def __call__(self, tokens: mx.array, logits: mx.array) -> mx.array:
        assert tokens.size > 0
        last_token = tokens[-1].item()
        if not self.matcher.is_terminated():
            acc = self.matcher.accept_token(last_token)
            if not acc:
                self.matcher.reset()
                self.matcher.accept_token(last_token)
        
        if not self.matcher.is_terminated():
            self.matcher.fill_next_token_bitmask(self.bitmask)
            return apply_token_bitmask_inplace_kernels["metal"](
                mx.array(self.bitmask.numpy()), logits, self.vocab_size
            )
        return logits
```

Sources: [python/xgrammar/contrib/mlxlm.py:17-35](), [python/xgrammar/kernels/apply_token_bitmask_mlx.py:8-25]()

## Batch Processing and Speculative Decoding

### Batch Operations

In batched execution, each inference request maintains its own `xgr.GrammarMatcher`, while all requests within the batch share a unified bitmask tensor [docs/using_xgrammar/engine_integration.md:71-74](). `xgr.BatchGrammarMatcher` executes parallel operations such as `batch_fill_next_token_bitmask` across multiple threads on the C++ backend [docs/using_xgrammar/engine_integration.md:76-89]().

```mermaid
graph TD
    subgraph BatchArch["Batch Processing Architecture"]
        LP["xgr.contrib.hf.LogitsProcessor"]
        M1["xgr.GrammarMatcher (Index 0)"]
        M2["xgr.GrammarMatcher (Index 1)"]
        Mn["xgr.GrammarMatcher (Index N)"]
        BM["Unified TokenBitmaskTensor<br/>(Batch, PackedVocab)"]
    end
    
    LP --> M1
    LP --> M2
    LP --> Mn
    M1 -.->|"matcher.fill_next_token_bitmask(bitmask, 0)"| BM
    M2 -.->|"matcher.fill_next_token_bitmask(bitmask, 1)"| BM
    Mn -.->|"matcher.fill_next_token_bitmask(bitmask, n)"| BM
```

Sources: [docs/using_xgrammar/engine_integration.md:71-89](), [python/xgrammar/contrib/hf.py:78-100]()

### Speculative Decoding Support

XGrammar accommodates speculative verification pipelines via:
- **Draft Tree Traversal**: `xgr.GrammarMatcher.traverse_draft_tree` processes a draft token tree and populates bitmasks for every node in a single CPU traversal [docs/using_xgrammar/engine_integration.md:112-117]().
- **Rollback and Fork**: `xgr.GrammarMatcher.rollback` restores matcher states following verification failures [docs/using_xgrammar/engine_integration.md:123-128](), and `xgr.GrammarMatcher.fork` duplicates matchers for exploring parallel search paths [docs/using_xgrammar/engine_integration.md:129-130]().
- **Jump-Forward Detection**: `xgr.GrammarMatcher.find_jump_forward_string` identifies deterministic suffixes that can be appended without LLM evaluation [docs/using_xgrammar/engine_integration.md:133-135]().

Sources: [docs/using_xgrammar/engine_integration.md:71-135]()

## Best Practices

1. **Object Lifecycle Management**: Instantiate `xgr.TokenizerInfo`, `xgr.GrammarCompiler`, and `xgr.CompiledGrammar` once per model as persistent resources. Instantiate `xgr.GrammarMatcher` per request [docs/using_xgrammar/engine_integration.md:11-26]().
2. **Asynchronous Compilation**: Trigger grammar compilation asynchronously upon request receipt so that compilation overlaps with the request prefill phase [docs/using_xgrammar/engine_integration.md:28-32]().
3. **Vocabulary Size Alignment**: Ensure that `vocab_size` provided to `xgr.TokenizerInfo` aligns with `config.vocab_size`, accounting for any padding tokens added by the model configuration [docs/start/quick_start.md:55-56]().
4. **Early Termination Checks**: Check `xgr.GrammarMatcher.is_terminated()` in engine stopping criteria to detect when structured generation has completed [docs/using_xgrammar/engine_integration.md:65-67]().
5. **CUDA Synchronization**: In performance benchmarks, call `torch.cuda.synchronize()` before timing execution steps to accurately measure combined CPU bitmask generation and GPU mask application overhead [examples/benchmark/bench_grammar_compile_mask_gen.py:159-160]().

Sources: [docs/using_xgrammar/engine_integration.md:9-67](), [docs/start/quick_start.md:55-56](), [examples/benchmark/bench_grammar_compile_mask_gen.py:159-185]()

---

# Page: Performance and Optimization

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/support/thread_safe_cache.h](cpp/support/thread_safe_cache.h)

</details>



This page provides a high-level examination of XGrammar's performance features and optimization strategies. The system employs multi-level caching, parallel processing, memory-efficient data structures, and algorithmic optimizations to achieve high-performance grammar-guided generation with near-zero overhead.

## Overview of Optimization Strategies

XGrammar achieves high-performance structured generation through optimizations at multiple stages: grammar compilation, FSM construction, token mask caching, and runtime matching. The system is designed to minimize latency during LLM inference by precomputing as much information as possible.

### Key Optimization Areas

| Optimization Area | Primary Techniques | Key Code Components |
|------------------|-------------------|---------------------|
| **Grammar Compilation** | Normalization, inlining, fusion, dead code elimination | `GrammarMutator`, `SubGrammarAdderImpl`, `GrammarBuilder` |
| **FSM Construction** | NFA→DFA conversion, minimization, Hopcroft's algorithm | `FSM`, `CompactFSM`, `FSMEdge` |
| **Token Mask Caching** | Two-tier caching (grammar-level + rule-level) | `ThreadSafeLRU`, `RuleLevelCache` |
| **Token Mask Generation** | First char filtering, LCP reuse, speculative calculation | `GrammarMatcherForTokenMaskCache` |
| **Memory Efficiency** | CSR format, compact arrays, bitmask compression | `Grammar::Impl`, `Compact2DArray`, `AdaptiveTokenMask` |
| **Parallel Processing** | Thread pools for compilation and batch matching | `ThreadPool`, `BatchGrammarMatcher` |

Sources: [cpp/grammar_compiler.cc:40-56](), [cpp/grammar_functor.cc:47-122]()

### Performance Optimization Pipeline

The following diagram bridges the high-level optimization stages in the Natural Language Space to the specific C++ classes and methods in the Code Entity Space.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Input["Input Grammar<br/>(EBNF/JSON/Regex)"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        subgraph CompileOpts["Compilation-Time Optimizations"]
            Mutator["GrammarMutator"]
            Adder["SubGrammarAdderImpl"]
            Builder["GrammarBuilder"]
            FSMBuild["FSM Construction"]
        end
        
        subgraph Cache["Caching Layer"]
            GrammarCache["ThreadSafeLRU<br/>in GrammarCompiler"]
            RuleCache["RuleLevelCache<br/>fsm_hash based"]
        end
        
        subgraph Runtime["Runtime Optimizations"]
            FirstChar["GetFirstCharacterMask<br/>GetSpeculativeCalculation"]
            Token["GetTokenEdgeAcceptedIndices<br/>kToken/kExcludeToken edges"]
            LCP["LCP optimization<br/>std::mismatch in AdaptCacheWithLookahead"]
            TagDispatch["tag_dispatch_rule_id_to_second_slicing_bitset_"]
            Adaptive["AdaptiveTokenMask<br/>accepted/rejected/uncertain sets"]
        end
        
        CompiledGrammar["CompiledGrammar"]
        Matcher["GrammarMatcher"]
    end
    
    Input --> Mutator
    Mutator --> Adder
    Adder --> Builder
    Builder --> FSMBuild
    
    FSMBuild --> GrammarCache
    FSMBuild --> RuleCache
    GrammarCache --> CompiledGrammar
    RuleCache --> CompiledGrammar
    
    CompiledGrammar --> Matcher
    Matcher --> FirstChar
    Matcher --> Token
    FirstChar --> LCP
    Token --> LCP
    LCP --> TagDispatch
    TagDispatch --> Adaptive
```

Sources: [cpp/grammar_functor.cc:47-123](), [cpp/grammar_compiler.cc:40-145]()

## Multi-Level Caching Strategy

XGrammar implements a two-level caching architecture to avoid redundant computation across different generation requests and grammars.

*   **Grammar-Level Cache**: Uses `ThreadSafeLRU` to store complete `CompiledGrammar` objects. This allows the system to instantly retrieve pre-compiled results for frequently used JSON schemas or EBNF definitions. The `ThreadSafeLRU` is a thread-safe Least Recently Used (LRU) cache implementation [cpp/support/thread_safe_cache.h:191-199]().
*   **Rule-Level Cache**: An FSM hash-based cache (`RuleLevelCache`) that allows sharing `AdaptiveTokenMask` results across different grammars that contain identical sub-rules [cpp/grammar_compiler.cc:48-56]().
*   **Lookahead Adaptation**: The `AdaptCacheWithLookahead` method allows the system to reuse cached masks while adjusting them for dynamic lookahead assertions, significantly reducing the cost of complex grammar constraints [cpp/grammar_compiler.cc:147-164]().

For details, see [Multi-Level Caching Strategy](#9.1).

Sources: [cpp/grammar_compiler.cc:48-56](), [cpp/grammar_compiler.cc:147-164](), [cpp/support/thread_safe_cache.h:191-199]()

## Multi-threaded Compilation and Matching

To handle large vocabularies and high-concurrency workloads, XGrammar parallelizes heavy computational tasks.

*   **GrammarCompiler ThreadPool**: Uses a `ThreadPool` to parallelize the generation of `AdaptiveTokenMask` objects for different FSM states during the compilation phase [cpp/grammar_compiler.cc:28-33]().
*   **Adaptive Mask Precomputation**: The `GrammarMatcherForTokenMaskCache` class performs intensive character-level simulations to precompute masks. This process utilizes speculative calculation and longest common prefix (LCP) optimizations to minimize redundant string operations [cpp/grammar_compiler.cc:92-103](), [cpp/grammar_compiler.cc:178-183]().
*   **Parallel Execution**: The system supports multi-threaded matching through `BatchGrammarMatcher` for parallel processing of multiple concurrent generation streams.

For details, see [Multi-threaded Compilation and Matching](#9.2).

Sources: [cpp/grammar_compiler.cc:28-33](), [cpp/grammar_compiler.cc:92-103](), [cpp/grammar_compiler.cc:178-183]()

## Memory-Efficient Data Structures

XGrammar is optimized for low memory footprint, which is critical for deploying alongside large LLMs.

*   **CSR Storage**: Grammar expressions are stored in a Compressed Sparse Row (CSR) style within `Grammar::Impl` to minimize overhead for rule definitions [cpp/grammar_functor.cc:35-37]().
*   **Compact FSMs**: Finite State Machines are stored using `Compact2DArray` to ensure cache locality and minimize pointer chasing during state transitions [cpp/earley_parser.h:20-22]().
*   **Bitmask Packing**: 32 boolean bitmask values are packed into 32-bit integers in `TraverseDraftTreeRecursive` to reduce memory bandwidth and storage during bitmask operations [cpp/grammar_matcher.cc:81-84]().
*   **Adaptive Token Storage**: `AdaptiveTokenMask` categorizes tokens into `accepted_indices`, `rejected_indices`, and `uncertain_indices`, allowing the engine to only process "uncertain" tokens via full simulation while using bitsets for the rest [cpp/grammar_compiler.cc:135-137]().

### Data Structure Relationship Diagram

The following diagram bridges the Natural Language Space concepts to the Code Entity Space data structures.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        GE["Grammar Expression"]
        FSMState["FSM State Transitions"]
        TokenMask["Token Validity Mask"]
        Bitmask["Bitmask Compression"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GImpl["Grammar::Impl"]
        C2D["Compact2DArray"]
        ATM["AdaptiveTokenMask"]
        DBS["DynamicBitset"]
    end

    GE --- GImpl
    FSMState --- C2D
    TokenMask --- ATM
    Bitmask --- DBS
```

Sources: [cpp/grammar_functor.cc:35-37](), [cpp/earley_parser.h:20-22](), [cpp/grammar_compiler.cc:135-145](), [cpp/grammar_matcher.cc:42-44]()

For details, see [Memory-Efficient Data Structures](#9.3).

Sources: [cpp/grammar_matcher.cc:81-84](), [cpp/earley_parser.h:20-22](), [cpp/grammar_compiler.cc:135-145]()

---

# Page: Multi-Level Caching Strategy

# Multi-Level Caching Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/support/memory_size.h](cpp/support/memory_size.h)
- [cpp/support/thread_safe_cache.h](cpp/support/thread_safe_cache.h)
- [tests/cpp/test_thread_pool.cc](tests/cpp/test_thread_pool.cc)
- [tests/cpp/test_thread_safe_cache.cc](tests/cpp/test_thread_safe_cache.cc)
- [tests/python/test_pressure.py](tests/python/test_pressure.py)

</details>



## Purpose and Scope

This document describes the two-tier caching architecture used in XGrammar to optimize grammar compilation and token mask generation. The caching system consists of a **grammar-level cache** (implemented via `ThreadSafeLRUCache` for complete `CompiledGrammar` objects) and a **rule-level cache** (managed using FSM hashes for `AdaptiveTokenMask` sharing across grammars).

For information about the grammar compilation process itself, see [Grammar Compilation](). For details on token mask generation, see [Token Bitmask Generation]().

Sources: `[cpp/support/thread_safe_cache.h:23-93]()`, `[cpp/support/thread_safe_cache.h:192-287]()`

## Overview

Grammar compilation and token mask precomputation are computationally expensive operations. The multi-level caching strategy addresses this by caching results at two granularities:

- **Grammar-level**: Caches complete `CompiledGrammar` objects to avoid recompiling the same grammar specification.
- **Rule-level**: Caches `AdaptiveTokenMask` objects for individual FSM states to enable sharing across different grammars with similar structure.

This architecture provides both fast cache hits for identical grammars and partial reuse for structurally similar grammars.

### Data Flow and Code Entity Association

The following diagram bridges the natural language concept of the compilation and cache lookup flow to the specific C++ classes and methods responsible for the caching logic.

```mermaid
graph TB
    subgraph "CompilationFlow [cpp/grammar_compiler.cc]"
        Input["InputGrammar"] --> GC["GrammarCompiler::CompileGrammar"]
        GC --> GrammarCache["ThreadSafeLRUCache_GrammarLevel"]
        
        GrammarCache -->|Hit| Return1["ReturnCachedCompiledGrammar"]
        
        GrammarCache -->|Miss| Process["GrammarOptimizerPipeline"]
        Process --> BuildMasks["GrammarCompiler::Impl::Compile"]
        
        BuildMasks --> RuleCache["RuleLevelCache_RuleLevel"]
        
        RuleCache -->|Hit| ReuseMask["ReuseAdaptiveTokenMask"]
        RuleCache -->|Miss| ComputeMask["GrammarMatcherForTokenMaskCache::GetAdaptiveTokenMask"]
        
        ComputeMask --> StoreMask["StoreInRuleLevelCache"]
        ReuseMask --> Adapt["AdaptCacheWithLookahead"]
        StoreMask --> Adapt
        
        Adapt --> StoreGrammar["StoreInThreadSafeLRUCache"]
        StoreGrammar --> Return2["ReturnNewCompiledGrammar"]
    end
```

**Diagram: Cache Lookup Flow and Code Entity Mapping**

Sources: `[cpp/support/thread_safe_cache.h:234-287]()`, `[cpp/grammar_compiler.cc:37-62]()`

## Grammar-Level Cache

The grammar-level cache stores complete `CompiledGrammar` objects, keyed by the grammar specification and tokenizer configuration. This cache is managed by the `GrammarCompiler` class.

### Cache Structure

The grammar-level cache is implemented using a thread-safe LRU cache (`ThreadSafeLRUCache`):

| Property | Description |
|----------|-------------|
| **Key** | Grammar serialization hash (includes grammar structure, tokenizer info, compilation options) |
| **Value** | `CompiledGrammar` object (contains optimized grammar, FSMs, and precomputed token masks) |
| **Thread Safety** | Thread-safe via `ThreadSafeLRUCache` using `std::shared_mutex` |
| **Implementation** | `ThreadSafeLRUCache<Key, Value, ...>` `[cpp/support/thread_safe_cache.h:234-287]()` |

### Configuration and Management

The grammar-level cache can be configured with size limits (e.g., `cache_limit_bytes` as seen in python pressure tests `[tests/python/test_pressure.py:182]()`) or cleared to free memory. Internally, `LRUCacheImpl` manages the eviction policy using a doubly linked list to track access order `[cpp/support/thread_safe_cache.h:192-231]()`.

- **Eviction Policy**: Evicts the least recently used entries when capacity is exceeded `[cpp/support/thread_safe_cache.h:209-228]`.
- **Clear cache**: Removes all entries via `Clear()` `[cpp/support/thread_safe_cache.h:275-279]()`.
- **Thread Safety**: Protected by `cache_mutex_` (`std::shared_mutex`) during map access and updates `[cpp/support/thread_safe_cache.h:284-286]()`.

Sources: `[cpp/support/thread_safe_cache.h:192-287]`, `[tests/python/test_pressure.py:181-183]()`

## Rule-Level Cache

The rule-level cache stores `AdaptiveTokenMask` objects for individual FSM states, allowing cross-grammar sharing of token masks for equivalent sub-rules.

### Cache Structure and Key Computation

The rule-level cache relies on stable hashing of FSM state structures. 

```mermaid
graph LR
    subgraph "KeyGeneration [cpp/earley_parser.h]"
        State["ParserState"] --> Hash["StateHashForCache"]
        Hash --> Filter["ExcludePosRepeatPartial"]
        Filter --> FinalKey["CacheKey"]
    end
    
    subgraph "CacheInteraction [cpp/grammar_compiler.cc]"
        FinalKey --> Lookup["RuleLevelCache::Get"]
        Lookup --> ATM["AdaptiveTokenMask"]
    end
```

**Diagram: Rule-Level Cache Key Computation and Code Entities**

The cache key is derived from the `ParserState` while filtering out fields that do not alter token validity, such as rule start positions, repetition counts, and partial code point progress `[cpp/earley_parser.h:179-183]()`.

Sources: `[cpp/support/thread_safe_cache.h:105-187]()`, `[cpp/earley_parser.h:179-183]()`, `[cpp/grammar_compiler.cc:48-56]()`

## Implementation Details

### Key Code Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `ThreadSafeCache` | `[cpp/support/thread_safe_cache.h:30-187]()` | Generic thread-safe cache implementation for single values or key-value pairs using `std::shared_mutex` `[cpp/support/thread_safe_cache.h:92]()`. |
| `ThreadSafeLRUCache` | `[cpp/support/thread_safe_cache.h:234-287]()` | Thread-safe LRU cache used for grammar-level caching. |
| `LRUCacheImpl` | `[cpp/support/thread_safe_cache.h:192-231]()` | Internal LRU logic using a doubly linked list and map for eviction policies. |
| `MemorySize` | `[cpp/support/memory_size.h:62-82]()` | Protocol utility to compute heap memory consumption of containers and cached structures. |
| `ThreadPool` | `[cpp/support/thread_pool.h:29-173]()` | Used for parallel precomputation of token masks stored in the cache. |

### Thread Safety and Locking

The caching system utilizes a dual-lock strategy to maximize concurrency:
1. **`cache_mutex_`**: A `std::shared_mutex` protecting the underlying `std::unordered_map` during inserts and lookups `[cpp/support/thread_safe_cache.h:184]()`.
2. **`erase_mutex_`**: A `std::shared_mutex` ensuring references to cached values remain valid even if the map undergoes rehashing, unless an explicit `Clear()` is executed `[cpp/support/thread_safe_cache.h:132-156]()`.

For individual entries, `std::call_once` ensures that concurrent cache misses on the exact same key only invoke the computation function once `[cpp/support/thread_safe_cache.h:169-178]()`.

Sources: `[cpp/support/thread_safe_cache.h:120-187]`, `[cpp/support/memory_size.h:62-82]()`

---

# Page: Multi-threaded Compilation and Matching

# Multi-threaded Compilation and Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/support/thread_pool.h](cpp/support/thread_pool.h)
- [tests/cpp/test_thread_pool.cc](tests/cpp/test_thread_pool.cc)
- [tests/cpp/test_thread_safe_cache.cc](tests/cpp/test_thread_safe_cache.cc)

</details>



## Purpose and Scope

This document describes the multi-threading capabilities in XGrammar for parallel grammar compilation and batch matching operations. XGrammar utilizes internal thread pools to accelerate the generation of `AdaptiveTokenMask` objects and to coordinate parallel token matching across multiple `GrammarMatcher` instances.

For information about caching strategies that complement threading, see [9.1 Multi-Level Caching Strategy](). For memory optimization techniques, see [9.3 Memory-Efficient Data Structures]().

---

## Overview

XGrammar provides multi-threading support in two primary areas:

1.  **Multi-threaded Compilation**: `GrammarCompiler` parallelizes the generation of `AdaptiveTokenMask` objects. During compilation, masks for different rules and states are computed in parallel using a `ThreadPool` (`xgrammar::ThreadPool`) [cpp/support/thread_pool.h:30-67]().
2.  **Multi-threaded Batch Matching**: `BatchGrammarMatcher` coordinates parallel token acceptance, string acceptance, and bitmask filling across a collection of `GrammarMatcher` instances.

Both components utilize a configurable `max_threads` parameter that supports explicit integer counts or hardware-based detection via `std::thread::hardware_concurrency()` [cpp/support/thread_pool.h:37-37]().

Sources: [cpp/support/thread_pool.h:30-67](), [cpp/support/thread_pool.h:37-37]()

---

## Multi-threaded Compilation

### GrammarCompiler Thread Pool

The `GrammarCompiler` uses a `ThreadPool` (defined in [cpp/support/thread_pool.h:30-198]()) to parallelize the precomputation of `AdaptiveTokenMask` objects. This is critical because a single grammar may contain many rules, each requiring simulation to determine which tokens are valid.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        Compiler["xgrammar::GrammarCompiler"]
        Pool["xgrammar::ThreadPool"]
        Task["xgrammar::ThreadPool::Submit"]
        Compiled["xgrammar::CompiledGrammar"]
    end
    
    subgraph "NaturalLanguageSpace"
        Init["CompileGrammar()"]
        TaskWorker["Rule Simulation Task"]
        Masks["AdaptiveTokenMask Cache"]
    end
    
    Compiler --> Init
    Init --> Pool
    Pool -.-> Task
    Task -.-> TaskWorker
    TaskWorker --> Compiled
    Compiled --> Masks
```
**Title:** GrammarCompiler Parallel Token Mask Generation Code-Entity Mapping

Sources: [cpp/support/thread_pool.h:79-99](), [cpp/support/thread_pool.h:30-67]()

### AdaptiveTokenMask Generation

The compilation process involves simulating the parsing of the vocabulary against specific grammar rules. This simulation is performed independently for different rules and can be distributed across threads using worker tasks managed by `ThreadPool` [cpp/support/thread_pool.h:39-66]().

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Task Runner** | `xgrammar::ThreadPool` | Manages worker threads for parallel task execution via a thread-safe queue. [cpp/support/thread_pool.h:30-67]() |
| **Future Result** | `std::shared_future` | Handles asynchronous result propagation for submitted compilation jobs. [cpp/support/thread_pool.h:79-99]() |
| **Exception Handling** | `std::exception_ptr` | Captures and propagates worker thread exceptions back to the calling thread. [cpp/support/thread_pool.h:55-62]() |

Sources: [cpp/support/thread_pool.h:30-67](), [cpp/support/thread_pool.h:79-99](), [cpp/support/thread_pool.h:55-62]()

---

## Multi-threaded Batch Matching

### Batch Operations

`BatchGrammarMatcher` leverages parallel processing for bitmask generation and token acceptance. It distributes matching work across multiple `GrammarMatcher` instances. For complex operations like speculative decoding in `TraverseDraftTreeRecursive`, it processes rules and child states concurrently while managing matcher states and rollbacks [include/xgrammar/matcher.h:138-145]().

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        Matcher["xgrammar::BatchGrammarMatcher"]
        PoolRef["xgrammar::ThreadPool"]
        SubMatcher["xgrammar::GrammarMatcher"]
    end

    subgraph "NaturalLanguageSpace"
        BatchOp["Batch FillNextTokenBitmask"]
        WorkerTask["Parallel Batch Iteration"]
        TokenMatch["Individual Token Acceptance"]
    end

    Matcher --> BatchOp
    BatchOp --> PoolRef
    PoolRef -.-> WorkerTask
    WorkerTask --> SubMatcher
    SubMatcher --> TokenMatch
```
**Title:** BatchGrammarMatcher Parallel Processing Flow

Sources: [cpp/support/thread_pool.h:30-120](), [include/xgrammar/matcher.h:116-116]()

---

## Implementation Details

### Parallel Execution Pattern

XGrammar uses a task-queue pattern for batch and parallel operations. Tasks are submitted via `ThreadPool::Submit` or `ThreadPool::Execute`, and the caller waits for completion using `ThreadPool::Wait()` or `ThreadPool::Join()` [cpp/support/thread_pool.h:79-147]().

**Code-Level Data Flow:**
*   **Task Queue**: Tasks are encapsulated as `std::function<void()>` items pushed into `task_queue_` and protected by `queue_mutex_` [cpp/support/thread_pool.h:195-200]().
*   **Condition Variables**: Worker threads block on `queue_condition_` waiting for work or shutdown signals [cpp/support/thread_pool.h:45-47]().
*   **Exception Propagation**: If a worker throws an exception, `first_exception_` captures it via `std::current_exception()`, which is later rethrown on the calling thread during `Wait()` or `Join()` [cpp/support/thread_pool.h:55-62](), [cpp/support/thread_pool.h:174-183]().

Sources: [cpp/support/thread_pool.h:79-147](), [cpp/support/thread_pool.h:45-62](), [cpp/support/thread_pool.h:174-200]()

### Thread Pool Management

The `ThreadPool` class manages worker threads and ensures graceful shutdown [cpp/support/thread_pool.h:30-173]().

```mermaid
stateDiagram-v2
    state "xgrammar::ThreadPool" as TP {
        [*] --> Idle
        Idle --> Working : "queue_condition_.notify_one()"
        Working --> TaskExecution : "task()"
        TaskExecution --> TaskComplete : "TaskComplete()"
        TaskComplete --> Idle : "unfinished_count == 0"
        Idle --> ShutdownState : "Shutdown()"
        ShutdownState --> [*] : "worker.join()"
    }
```
**Title:** ThreadPool Task Lifecycle and State Transitions

Sources: [cpp/support/thread_pool.h:37-67](), [cpp/support/thread_pool.h:161-172]()

---

## Configuration and Performance

### Thread Configuration

The `ThreadPool` constructor defaults to `std::thread::hardware_concurrency()` if no thread count is explicitly provided [cpp/support/thread_pool.h:37-37]().

Sources: [cpp/support/thread_pool.h:37-37]()

### Performance Considerations

*   **Overhead**: For very small workloads, task submission overhead to a `ThreadPool` can exceed sequential execution time. XGrammar optimizes this by allowing single-threaded paths when `max_threads=1`.
*   **Thread Safety**: The `ThreadSafeLRUCache` implementation ensures thread-safe access to compiled grammars and FSM artifacts without lock contention bottlenecks [tests/cpp/test_thread_safe_cache.cc:1-105]().
*   **Concurrency Limits**: Tasks are executed in FIFO order by worker threads [cpp/support/thread_pool.h:76-76](), and synchronization barriers are enforced via `tasks_done_condition_` [cpp/support/thread_pool.h:185-191]().

Sources: [cpp/support/thread_pool.h:76-76](), [cpp/support/thread_pool.h:185-191](), [tests/cpp/test_thread_safe_cache.cc:1-105]()

---

# Page: Memory-Efficient Data Structures

# Memory-Efficient Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/picojson/picojson.h](3rdparty/picojson/picojson.h)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/config.cmake](cmake/config.cmake)
- [cpp/support/compact_2d_array.h](cpp/support/compact_2d_array.h)
- [cpp/support/container.h](cpp/support/container.h)
- [cpp/support/dynamic_bitset.h](cpp/support/dynamic_bitset.h)
- [cpp/support/encoding.h](cpp/support/encoding.h)
- [cpp/support/logging.h](cpp/support/logging.h)
- [cpp/support/utils.h](cpp/support/utils.h)
- [cpp/tokenizer_info.cc](cpp/tokenizer_info.cc)
- [cpp/tokenizer_info_impl.h](cpp/tokenizer_info_impl.h)
- [include/xgrammar/tokenizer_info.h](include/xgrammar/tokenizer_info.h)
- [scripts/run_coverage.sh](scripts/run_coverage.sh)
- [tests/cpp/test_serialization.cc](tests/cpp/test_serialization.cc)

</details>



This document describes the memory-efficient data structures used throughout the XGrammar system to minimize memory footprint while maintaining high performance. These structures are fundamental to the system's ability to handle large grammars and vocabularies efficiently.

## Purpose and Scope

The XGrammar system processes large grammars with thousands of rules and vocabularies with tens of thousands of tokens. To maintain reasonable memory usage while achieving high performance, the system employs several specialized data structures:

- **`Compact2DArray`**: A contiguous 2D array structure for cache-friendly access to sparse data [cpp/support/compact_2d_array.h:26-42]().
- **`CompactFSM`**: An immutable, compact representation of finite state machines using flattened edge storage.
- **CSR-Style Grammar Storage**: Compressed storage for grammar expressions to reduce pointer overhead [cpp/support/compact_2d_array.h:26-42]().
- **`FSMEdge`**: Optimized structures for transition data [cpp/fsm.h:33-59]().
- **Bitmask Compression**: Use of bitsets for efficient boolean array storage and bitmask operations (providing a 32:1 compression ratio for token filtering) [cpp/support/dynamic_bitset.h:36-48]().
- **`DynamicBitset`**: A dynamic bitset implementation for efficient boolean array storage [cpp/support/dynamic_bitset.h:36-48]().

These structures enable the system to scale to production workloads while keeping memory consumption under control.

Sources: [cpp/support/compact_2d_array.h:26-42](), [cpp/support/dynamic_bitset.h:36-48]()

---

## Compact2DArray and CompactFSM

The system uses `Compact2DArray` to store finite state machine edges and other sparse structures in a memory-contiguous layout, enabling better cache performance compared to nested vectors [cpp/support/compact_2d_array.h:26-42]().

### `Compact2DArray` Implementation

The `Compact2DArray` implements a Compressed Sparse Row (CSR) array data structure [cpp/support/compact_2d_array.h:26-28](). It stores rows contiguously in memory using two vectors: `data_` for elements and `indptr_` for row offsets [cpp/support/compact_2d_array.h:36-39](). The structure ensures that all rows are stored contiguously, which is significantly more cache-friendly than `std::vector<std::vector<T>>` [cpp/support/compact_2d_array.h:26-28]().

Title: "Compact2DArray Storage Architecture"
```mermaid
graph TB
    subgraph "Compact2DArray_Class [cpp/support/compact_2d_array.h:43]"
        C2D["Compact2DArray<DataType> [cpp/support/compact_2d_array.h:44]"]
        DataVec["data_: std::vector<DataType> [cpp/support/compact_2d_array.h:37]"]
        IndptrVec["indptr_: std::vector<int32_t> [cpp/support/compact_2d_array.h:38]"]
        
        subgraph "Row_Struct [cpp/support/compact_2d_array.h:49]"
            RowStruct["Row [cpp/support/compact_2d_array.h:49]"]
            RowPtr["data: const DataType* [cpp/support/compact_2d_array.h:54]"]
            RowLen["data_len: int32_t [cpp/support/compact_2d_array.h:56]"]
        end
    end
    
    C2D --> DataVec
    C2D --> IndptrVec
    IndptrVec -->|"Row Offsets"| RowStruct
    DataVec -->|"Contiguous Data"| RowPtr
```

Sources: [cpp/support/compact_2d_array.h:26-199]()

### `CompactFSM` and Edge Representation

Finite State Machines (FSMs) are stored in a `CompactFSM` format which utilizes `Compact2DArray<FSMEdge>` for transitions. `FSMEdge` is a specialized struct that encodes both character ranges and special transition types.

**`FSMEdge` Layout:**
- `min` (`int32_t`): Lower bound of character range (if `>= 0`) or `EdgeType` enum (if `< 0`).
- `max` (`int32_t`): Upper bound of character range or auxiliary data index.
- `target` (`int32_t`): ID of the destination state.

Sources: [cpp/support/compact_2d_array.h:26-199]()

---

## CSR-Style Grammar Storage

Grammar expressions are stored using a Compressed Sparse Row (CSR) style within internal grammar implementations to avoid the overhead of many small heap allocations for individual expression objects [cpp/support/compact_2d_array.h:26-42]().

### Storage Layout

The internal grammar representation maintains contiguous buffers for expressions. All components are stored consecutively in a single data vector, and the starting position of each expression is recorded in an `indptr` vector [cpp/support/compact_2d_array.h:36-39](). This format supports various expression types, including byte strings, character classes, sequences, and choices.

Title: "Grammar CSR Storage"
```mermaid
graph TB
    subgraph "Grammar_CSR_Storage [cpp/support/compact_2d_array.h:26]"
        Rules["Rules / Non-Terminals"]
        Indptr["indptr_: std::vector<int32_t><br/>(CSR Row Pointers) [cpp/support/compact_2d_array.h:38]"]
        Data["data_: std::vector<DataType><br/>(CSR Data Buffer) [cpp/support/compact_2d_array.h:37]"]
    end
    
    Rules -->|"Expression ID"| Indptr
    Indptr -->|"Offsets"| Data
```

Sources: [cpp/support/compact_2d_array.h:26-199]()

---

## Bitmask Compression

XGrammar utilizes specialized bitmask utilities to manage token filtering with high memory efficiency. This provides a significant compression ratio compared to using boolean arrays (1 bit vs 8 bits/1 byte per token) [cpp/support/dynamic_bitset.h:36-48]().

### Bitmask Operations
The bitmask operations are implemented in the `xgrammar` namespace and used for efficient token filtering [cpp/support/dynamic_bitset.h:25-48]().

Key features include:
- **Compressed Representation**: Uses `uint32_t` as the base unit for bitmasks, effectively storing 32 token states per word [cpp/support/dynamic_bitset.h:39-43]().
- **Memory Management**: The system provides methods to allocate and reset these bitmasks to avoid frequent reallocations [cpp/support/dynamic_bitset.h:55-65]().

Title: "Bitmask Data Flow"
```mermaid
graph LR
    subgraph "Token_Filtering_Logic [cpp/support/dynamic_bitset.h:36]"
        Voc["Vocabulary (N Tokens)"]
        BS["Token Bitmask (N Bits)"]
        Buf["uint32_t[] Buffer (N/32 Elements) [cpp/support/dynamic_bitset.h:43]"]
    end
    
    Voc -->|"Mapping"| BS
    BS -->|"Storage"| Buf
    Buf -->|"Logit Processing"| Res["Filtered Logits"]
```

Sources: [cpp/support/dynamic_bitset.h:25-207]()

---

## `DynamicBitset`

For managing sets of flags and tokens, XGrammar employs `DynamicBitset` [cpp/support/dynamic_bitset.h:36-48]().

### `DynamicBitset` Class
The `DynamicBitset` class provides a dynamic-sized bitset, which is more memory-efficient than `std::vector<bool>` for storing boolean flags, especially when the number of elements is large [cpp/support/dynamic_bitset.h:36-48](). It allows for efficient bitwise operations and fast search using intrinsics [cpp/support/dynamic_bitset.h:158-196]().

Title: "DynamicBitset Architecture"
```mermaid
graph TB
    subgraph "DynamicBitset_Class [cpp/support/dynamic_bitset.h:36]"
        Bitset["DynamicBitset [cpp/support/dynamic_bitset.h:36]"]
        Size["size_: int [cpp/support/dynamic_bitset.h:55]"]
        BufSize["buffer_size_: int [cpp/support/dynamic_bitset.h:56]"]
        DataPtr["data_: uint32_t* [cpp/support/dynamic_bitset.h:55]"]
        InternalBuf["internal_buffer_: std::vector<uint32_t> [cpp/support/dynamic_bitset.h:58]"]
    end

    Bitset --> Size
    Bitset --> BufSize
    Bitset --> DataPtr
    Bitset --> InternalBuf
    DataPtr -.->|"points to"| InternalBuf
```

Sources: [cpp/support/dynamic_bitset.h:36-207]()

---

## Summary of Memory Size Tracking

The system provides utilities to monitor the footprint of these structures, which is critical for cache management and resource allocation [cpp/support/compact_2d_array.h:174-176]().

| Structure | Calculation Method | File Reference |
|-----------|--------------------|----------------|
| **`Compact2DArray`** | `MemorySize(data_) + MemorySize(indptr_)` | [cpp/support/compact_2d_array.h:174-176]() |
| **`FSMEdge`** | Contiguous struct packing (12 bytes per edge) | [cpp/support/compact_2d_array.h:26-42]() |
| **`DynamicBitset`** | `buffer_size_ * sizeof(uint32_t)` | [cpp/support/dynamic_bitset.h:36-65]() |

Sources: [cpp/support/compact_2d_array.h:174-176](), [cpp/support/dynamic_bitset.h:36-65]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xgrammar/xgrammar.h](include/xgrammar/xgrammar.h)

</details>



This document provides a high-level architectural overview of XGrammar's system design, explaining how the major components interact to enable efficient grammar-guided generation for LLMs. It covers the layered architecture, data flow from grammar specification to token masking, and the organization of the codebase.

For detailed information about specific aspects of the architecture, see:
- Core component interactions and data flow: [Core Components and Data Flow](#10.1)
- Python-C++ binding architecture: [Python-C++ Architecture](#10.2)
- Internal data structure design: [Key Data Structures](#10.3)
- WebAssembly and JavaScript Bindings: [WebAssembly and JavaScript Bindings](#10.4)

## Five-Layer Architecture

XGrammar is organized into five distinct architectural layers that transform high-level grammar specifications into low-level token constraints for LLM generation.

### High-Level Component Interaction

```mermaid
graph TB
    subgraph Layer1["Layer 1: Grammar Definition"]
        EBNF["EBNF String<br/>Grammar.from_ebnf"]
        JSON["JSON Schema<br/>Grammar.from_json_schema"]
        Regex["Regular Expression<br/>Grammar.from_regex"]
        Lark["Lark Grammar<br/>Grammar.from_lark"]
        StructTag["Structural Tag<br/>Grammar.from_structural_tag"]
        Builtin["Builtin JSON<br/>Grammar.builtin_json_grammar"]
    end
    
    subgraph Layer2["Layer 2: Conversion to EBNF"]
        EBNFParser["EBNFParser<br/>cpp/grammar_parser.h"]
        JSONConv["JSONSchemaToGrammar<br/>cpp/json_schema_converter.h"]
        RegexConv["RegexToEBNF<br/>cpp/regex_converter.h"]
        LarkConv["LarkToGrammar<br/>cpp/lark_converter.h"]
        StructConv["StructuralTagToGrammar<br/>cpp/structural_tag.h"]
    end
    
    subgraph Layer3["Layer 3: Grammar Core"]
        GrammarObj["Grammar::Impl<br/>cpp/grammar.cc"]
        Normalizer["GrammarNormalizer<br/>cpp/grammar_functor.h"]
    end
    
    subgraph Layer4["Layer 4: Compilation"]
        Compiler["GrammarCompiler<br/>include/xgrammar/compiler.h"]
        CompiledGrammar["CompiledGrammar<br/>include/xgrammar/compiler.h"]
        TokenizerInfo["TokenizerInfo<br/>include/xgrammar/tokenizer_info.h"]
    end
    
    subgraph Layer5["Layer 5: Matching & Masking"]
        Matcher["GrammarMatcher<br/>include/xgrammar/matcher.h"]
        TokenMask["Token Bitmask<br/>DLTensor"]
    end
    
    EBNF --> EBNFParser
    JSON --> JSONConv
    Regex --> RegexConv
    Lark --> LarkConv
    StructTag --> StructConv
    Builtin --> GrammarObj
    
    EBNFParser --> GrammarObj
    JSONConv --> GrammarObj
    RegexConv --> EBNFParser
    LarkConv --> GrammarObj
    StructConv --> GrammarObj
    
    GrammarObj --> Normalizer
    Normalizer --> GrammarObj
    
    GrammarObj --> Compiler
    TokenizerInfo --> Compiler
    Compiler --> CompiledGrammar
    
    CompiledGrammar --> Matcher
    Matcher --> TokenMask
```

**Sources:** `[python/xgrammar/grammar.py:158-168]()`, `[python/xgrammar/compiler.py:19-29]()`, `[include/xgrammar/compiler.h:28-48]()`, `[include/xgrammar/grammar.h:37-82]()`, `[include/xgrammar/tokenizer_info.h:1-15]()`, `[include/xgrammar/matcher.h:1-30]()`

### Layer 1: Grammar Definition
The Grammar Definition layer provides multiple input formats for specifying output constraints. These are exposed through factory methods in the Python API `[python/xgrammar/grammar.py:158-228]()` and handled by C++ factory functions.

| Input Format | Implementation | Primary Use Case |
|-------------|----------------|------------------|
| EBNF | `Grammar.from_ebnf` | Direct BNF grammar specification |
| JSON Schema | `Grammar.from_json_schema` | Structured JSON output, Pydantic models |
| Regex | `Grammar.from_regex` | Pattern-based string matching |
| Lark | `Grammar.from_lark` | Lark-dialect grammar support |
| Structural Tag | `Grammar.from_structural_tag` | Tool calling, mixed text/structured output |
| Builtin JSON | `Grammar.builtin_json_grammar` | Optimized standard JSON format |

**Sources:** `[python/xgrammar/grammar.py:181-228]()`, `[python/xgrammar/compiler.py:143-185]()`

### Layer 2: Conversion to EBNF
All non-EBNF input formats are converted to EBNF or the internal `Grammar` AST. The conversion logic resides in the C++ core to ensure high performance and consistency across different language bindings. For example, `Grammar.from_json_schema` `[python/xgrammar/grammar.py:230-247]()` internally uses `_convert_schema_to_str` `[python/xgrammar/grammar.py:76-115]()` to pass the schema string to the C++ backend, where `JSONSchemaToGrammar` `[cpp/tvm_ffi/tvm_ffi.cc:22-22]()` handles the conversion. Similarly, `Grammar.from_regex` `[python/xgrammar/grammar.py:270-280]()` leverages `RegexToEBNF` `[cpp/tvm_ffi/tvm_ffi.cc:23-23]()`. Lark grammars are processed by `LarkToGrammar` `[cpp/tvm_ffi/tvm_ffi.cc:22-22]()` (implicitly via `Grammar::FromLark` `[tests/cpp/test_lark_converter.cc:12-19]()`).

**Sources:** `[python/xgrammar/grammar.py:76-115]()`, `[python/xgrammar/grammar.py:230-280]()`, `[cpp/tvm_ffi/tvm_ffi.cc:22-23]()`, `[tests/cpp/test_lark_converter.cc:12-19]()`

### Layer 3: Grammar Core
The Grammar Core manages the internal representation and optimization of grammars.
- **Grammar Object**: The `Grammar` class `[python/xgrammar/grammar.py:158-168]()` in Python wraps a C++ `xgrammar::Grammar` object `[include/xgrammar/grammar.h:37-82]()`. This object stores rules and finite state machines (FSMs) in a CSR-style storage format.
- **Normalization**: The `GrammarCompiler` `[python/xgrammar/compiler.py:100-105]()` applies various optimization passes, including normalization, to simplify the grammar structure.
- **Composition**: The `Grammar` class supports grammar combination through `union` `[python/xgrammar/grammar.py:400-413]()` and `concat` `[python/xgrammar/grammar.py:415-428]()` operations.

**Sources:** `[python/xgrammar/grammar.py:158-168]()`, `[python/xgrammar/grammar.py:400-428]()`, `[python/xgrammar/compiler.py:100-105]()`, `[include/xgrammar/grammar.h:37-82]()`

### Layer 4: Compilation
The Compilation layer combines grammars with `TokenizerInfo` to produce optimized `CompiledGrammar` objects.
- **GrammarCompiler**: The `GrammarCompiler` class `[python/xgrammar/compiler.py:100-105]()` manages the compilation process, parallelization via `max_threads` `[python/xgrammar/compiler.py:123-123]()`, and caching `[python/xgrammar/compiler.py:124-124]()`. It exposes methods like `compile_json_schema` `[python/xgrammar/compiler.py:143-185]()` and `compile_grammar` `[include/xgrammar/compiler.h:98-103]()`.
- **CompiledGrammar**: The `CompiledGrammar` object `[python/xgrammar/compiler.py:19-29]()` stores precomputed token masks and optimized FSMs associated with a specific tokenizer. It can be serialized and deserialized `[python/xgrammar/compiler.py:45-97]()`.
- **TokenizerInfo**: The `TokenizerInfo` class `[python/xgrammar/tokenizer_info.py:1-15]()` holds vocabulary data and metadata for the compiler.

**Sources:** `[python/xgrammar/compiler.py:19-29]()`, `[python/xgrammar/compiler.py:45-97]()`, `[python/xgrammar/compiler.py:100-105]()`, `[python/xgrammar/compiler.py:123-124]()`, `[python/xgrammar/compiler.py:143-185]()`, `[include/xgrammar/compiler.h:98-103]()`

### Layer 5: Matching & Masking
The Matching & Masking layer performs runtime grammar matching and token constraint application.
- **GrammarMatcher**: The `GrammarMatcher` class `[include/xgrammar/matcher.h:1-30]()` is a stateful matcher managing parsing state through methods like `AcceptToken` and `FillNextTokenBitmask`.
- **Earley Parser**: The core matching logic uses an Earley parser implementation to handle context-free grammars efficiently.
- **Hardware Acceleration**: Bitmasks are typically returned as `DLTensor` objects for efficient application in inference backends.

**Sources:** `[include/xgrammar/matcher.h:1-30]()`

## Core Data Flow

The following diagram shows the complete data flow through XGrammar from grammar specification to constrained LLM output:

```mermaid
graph TB
    User["User Input<br/>EBNF/JSON/Regex"] --> Grammar["Grammar Object<br/>xgrammar.Grammar"]
    Tokenizer["Tokenizer<br/>xgrammar.TokenizerInfo"] --> Compiler["GrammarCompiler<br/>xgrammar.GrammarCompiler"]
    Grammar --> Compiler
    
    Compiler --> CompiledGrammar["CompiledGrammar<br/>xgrammar.CompiledGrammar"]
    
    CompiledGrammar --> Matcher["GrammarMatcher<br/>xgrammar.GrammarMatcher"]
    
    Matcher --> FillBitmask["fill_next_token_bitmask"]
    FillBitmask --> Bitmask["Token Bitmask<br/>DLTensor"]
    
    Bitmask --> ApplyMask["apply_token_bitmask_inplace"]
    
    Token["Sampled Token ID"] --> AcceptToken["accept_token"]
    AcceptToken --> Matcher
```

**Sources:** `[python/xgrammar/grammar.py:158-168]()`, `[python/xgrammar/tokenizer_info.py:1-15]()`, `[python/xgrammar/compiler.py:100-105]()`, `[python/xgrammar/compiler.py:19-29]()`, `[python/xgrammar/matcher.py:19-29]()`, `[python/xgrammar/matcher.py:100-100]()`, `[python/xgrammar/token_bitmask.py:10-10]()`, `[python/xgrammar/matcher.py:116-116]()`

## Python-C++ Architecture

XGrammar uses a three-layer architecture to separate the user-facing Python API from the high-performance C++ core, utilizing the `apache-tvm-ffi` bridge.

```mermaid
graph TD
    subgraph PythonLayer["Python User API"]
        XGRObject_py["XGRObject (python/xgrammar/base.py)"]
        Grammar_py["Grammar (python/xgrammar/grammar.py)"]
        Compiler_py["GrammarCompiler (python/xgrammar/compiler.py)"]
        Matcher_py["GrammarMatcher (python/xgrammar/matcher.py)"]
        TokenizerInfo_py["TokenizerInfo (python/xgrammar/tokenizer_info.py)"]
    end

    subgraph TVMFFIBridge["TVM-FFI Bridge (cpp/tvm_ffi/tvm_ffi.cc)"]
        TVMFFI_Module["tvm::ffi::Module"]
        XGRObject_ffi["XGRObject (tvm_ffi.cc)"]
        GrammarObj_ffi["GrammarObj (tvm_ffi.cc)"]
        CompiledGrammarObj_ffi["CompiledGrammarObj (tvm_ffi.cc)"]
        TokenizerInfoObj_ffi["TokenizerInfoObj (tvm_ffi.cc)"]
        DLTensor_ffi["DLTensor Conversions"]
    end

    subgraph CppCore["C++ Core (include/xgrammar/, cpp/)"]
        XGRObject_cpp["xgrammar::XGRObject (include/xgrammar/object.h)"]
        Grammar_cpp["xgrammar::Grammar (include/xgrammar/grammar.h)"]
        Grammar_Impl_cpp["xgrammar::Grammar::Impl (cpp/grammar.cc)"]
        CompiledGrammar_cpp["xgrammar::CompiledGrammar (include/xgrammar/compiler.h)"]
        CompiledGrammar_Impl_cpp["xgrammar::CompiledGrammar::Impl (cpp/compiler.cc)"]
        TokenizerInfo_cpp["xgrammar::TokenizerInfo (include/xgrammar/tokenizer_info.h)"]
        TokenizerInfo_Impl_cpp["xgrammar::TokenizerInfo::Impl (cpp/tokenizer_info.cc)"]
        PImpl_Macro["XGRAMMAR_DEFINE_PIMPL_METHODS"]
    end

    Grammar_py -- "_handle" --> GrammarObj_ffi
    Compiler_py -- "_handle" --> CompiledGrammarObj_ffi
    TokenizerInfo_py -- "_handle" --> TokenizerInfoObj_ffi
    Matcher_py -- "_handle" --> CompiledGrammarObj_ffi

    XGRObject_py -- "Inherits" --> XGRObject_ffi
    XGRObject_ffi -- "Wraps" --> XGRObject_cpp

    GrammarObj_ffi -- "Wraps" --> Grammar_cpp
    CompiledGrammarObj_ffi -- "Wraps" --> CompiledGrammar_cpp
    TokenizerInfoObj_ffi -- "Wraps" --> TokenizerInfo_cpp

    Grammar_cpp -- "PImpl Pattern" --> Grammar_Impl_cpp
    CompiledGrammar_cpp -- "PImpl Pattern" --> CompiledGrammar_Impl_cpp
    TokenizerInfo_cpp -- "PImpl Pattern" --> TokenizerInfo_Impl_cpp
    PImpl_Macro -- "Generates PImpl boilerplate" --> Grammar_cpp
    PImpl_Macro -- "Generates PImpl boilerplate" --> CompiledGrammar_cpp
    PImpl_Macro -- "Generates PImpl boilerplate" --> TokenizerInfo_cpp

    TVMFFI_Module -- "Registers classes/methods" --> GrammarObj_ffi
    TVMFFI_Module -- "Registers classes/methods" --> CompiledGrammarObj_ffi
    TVMFFI_Module -- "Registers classes/methods" --> TokenizerInfoObj_ffi
    TVMFFI_Module -- "Registers classes/methods" --> DLTensor_ffi
```

**Sources:** `[python/xgrammar/base.py:9-10]()`, `[python/xgrammar/grammar.py:9-10]()`, `[python/xgrammar/compiler.py:7-7]()`, `[cpp/tvm_ffi/tvm_ffi.cc:31-33]()`, `[cpp/tvm_ffi/tvm_ffi.cc:136-175]()`, `[cpp/tvm_ffi/tvm_ffi.cc:200-201]()`, `[include/xgrammar/object.h:28-47]()`, `[include/xgrammar/grammar.h:37-82]()`, `[include/xgrammar/compiler.h:28-48]()`, `[include/xgrammar/tokenizer_info.h:1-15]()`

### Key Implementation Patterns
- **TVM-FFI Bridge**: XGrammar leverages `apache-tvm-ffi` `[cpp/tvm_ffi/tvm_ffi.cc:8-12]()` for efficient and robust type conversion between Python and C++. This includes handling `DLTensor` objects for token bitmasks `[cpp/tvm_ffi/tvm_ffi.cc:7-7]()`. The `_core` object in Python `[python/xgrammar/base.py:9-9]()` is the entry point to the C++ functions exposed via TVM-FFI.
- **XGRObject Base**: The Python `XGRObject` `[python/xgrammar/base.py:9-9]()` serves as the base class for all XGrammar objects that wrap C++ counterparts. It manages the lifecycle of the underlying C++ object handle (`_handle`) `[python/xgrammar/grammar.py:29-29]()`, ensuring proper memory management.
- **PImpl Pattern**: C++ classes like `xgrammar::Grammar` `[include/xgrammar/grammar.h:37-82]()` and `xgrammar::CompiledGrammar` `[include/xgrammar/compiler.h:28-48]()` utilize the Pointer to Implementation (PImpl) pattern. This is facilitated by the `XGRAMMAR_DEFINE_PIMPL_METHODS` macro `[include/xgrammar/compiler.h:47-47]()`, which hides implementation details (e.g., `Grammar::Impl`) and maintains a stable Application Binary Interface (ABI).
- **Serialization**: Both `Grammar` and `CompiledGrammar` support JSON serialization for persistence. For instance, `CompiledGrammar.serialize_json` `[python/xgrammar/compiler.py:45-60]()` and `CompiledGrammar.deserialize_json` `[python/xgrammar/compiler.py:62-97]()` handle the conversion to and from JSON strings.

**Sources:** `[python/xgrammar/base.py:9-9]()`, `[python/xgrammar/grammar.py:29-29]()`, `[python/xgrammar/compiler.py:45-97]()`, `[cpp/tvm_ffi/tvm_ffi.cc:7-12]()`, `[include/xgrammar/compiler.h:47-47]()`, `[include/xgrammar/grammar.h:37-82]()`, `[include/xgrammar/compiler.h:28-48]()`

## Platform Support and Deployment

XGrammar is designed for portability across diverse environments:

- **Native C++**: The core logic is implemented in C++17 for high performance.
- **Python**: High-level bindings `[python/xgrammar/grammar.py:1-11]()` are provided for integration with PyTorch and HuggingFace ecosystems.
- **WebAssembly**: XGrammar can be compiled to WebAssembly via Emscripten for browser and Node.js environments.
- **Swift Support**: Swift Package Manager support is available for macOS and iOS integration.

For detailed information on these layers, see the child pages:
- [Core Components and Data Flow](#10.1)
- [Python-C++ Architecture](#10.2)
- [Key Data Structures](#10.3)
- [WebAssembly and JavaScript Bindings](#10.4)

---

# Page: Core Components and Data Flow

# Core Components and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/tvm_ffi/tvm_ffi.cc](cpp/tvm_ffi/tvm_ffi.cc)
- [docs/start/workflow_of_xgrammar.md](docs/start/workflow_of_xgrammar.md)
- [include/xgrammar/compiler.h](include/xgrammar/compiler.h)
- [include/xgrammar/xgrammar.h](include/xgrammar/xgrammar.h)
- [python/xgrammar/compiler.py](python/xgrammar/compiler.py)
- [python/xgrammar/grammar.py](python/xgrammar/grammar.py)
- [tests/cpp/test_lark_converter.cc](tests/cpp/test_lark_converter.cc)

</details>



## Purpose and Scope

This page documents the core components of XGrammar and the complete data flow from grammar specification to token mask generation. It details the five-layer architecture: Grammar Definition, Conversion, Grammar Core, Compilation, and Matching. XGrammar provides efficient, flexible, and portable structured generation for LLMs, ensuring 100% structural correctness with near-zero overhead [docs/start/constrained_decoding.md:4-5]().

Sources: [docs/start/constrained_decoding.md:4-5]()

## System Overview

XGrammar processes grammar specifications through five primary architectural layers, bridging high-level user inputs to optimized C++ runtime execution engines:

1. **Grammar Definition Layer**: Accepts diverse user-facing formats including EBNF strings, JSON Schemas (via Pydantic or dictionaries), Regular Expressions, Lark grammars, and Structural Tags [python/xgrammar/grammar.py:158-220]().
2. **Conversion Layer**: Normalizes and translates high-level specifications into standardized internal EBNF representations or abstract syntax trees via helper routines like `_convert_schema_to_str` and `_get_structural_tag_str_from_args` [python/xgrammar/grammar.py:76-156]().
3. **Grammar Core Layer**: Parses EBNF into structured rule databases, performs grammar optimization passes, and manages CSR-style expression storage using internal builder facilities [docs/start/workflow_of_xgrammar.md:67-70]().
4. **Compilation Layer**: Compiles grammars using `GrammarCompiler` (defined in `include/xgrammar/compiler.h`) into `CompiledGrammar` objects, building Finite State Machines (FSMs) and precomputing adaptive token mask caches [include/xgrammar/compiler.h:57-121]().
5. **Matching Layer**: Executes runtime validation and generates compressed bitmasks via `GrammarMatcher` and `BatchGrammarMatcher`, interacting directly with LLM inference engines [docs/start/constrained_decoding.md:28-31]().

Sources: [python/xgrammar/grammar.py:158-220](), [python/xgrammar/grammar.py:76-156](), [docs/start/workflow_of_xgrammar.md:67-70](), [include/xgrammar/compiler.h:57-121](), [docs/start/constrained_decoding.md:28-31]()

## End-to-End Data Flow

The following diagram illustrates the transformation of data from initial specifications through the Python API and TVM-FFI bridge to the C++ core execution space.

Title: XGrammar Complete Data Flow
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language & Schema Space"]
        EBNF_In["EBNF String"]
        JSON_In["JSON Schema / Pydantic"]
        REGEX_In["Regex Pattern"]
        STAG_In["Structural Tag"]
        Lark_In["Lark Grammar"]
    end
    
    subgraph PythonCodeSpace["Python API Layer (python/xgrammar/)"]
        Grammar_FromEBNF["Grammar.from_ebnf()"]
        Grammar_FromJSONSchema["Grammar.from_json_schema()"]
        Grammar_FromRegex["Grammar.from_regex()"]
        Grammar_FromStructuralTag["Grammar.from_structural_tag()"]
        Grammar_FromLark["Grammar.from_lark()"]
        Compiler_Init["GrammarCompiler.__init__()"]
    end

    subgraph FFIBridgeSpace["TVM-FFI Bridge (cpp/tvm_ffi/)"]
        TVM_FFI["tvm_ffi.cc Object Wrappers"]
    end

    subgraph CPlusPlusCoreSpace["C++ Core Execution Space (include/xgrammar/)"]
        Grammar_Obj["xgrammar::Grammar"]
        CompiledGrammar_Obj["xgrammar::CompiledGrammar"]
        GrammarMatcher_Obj["xgrammar::GrammarMatcher"]
        FillNextTokenBitmask["GrammarMatcher::FillNextTokenBitmask()"]
    end

    subgraph RuntimeIntegrationSpace["Inference Integration Layer"]
        TokenBitmask_Obj["Token Bitmask (DLTensor)"]
        ApplyMask_Func["xgr.apply_token_bitmask_inplace()"]
        LLM_Logits["LLM Logits"]
    end
    
    EBNF_In --> Grammar_FromEBNF
    JSON_In --> Grammar_FromJSONSchema
    REGEX_In --> Grammar_FromRegex
    STAG_In --> Grammar_FromStructuralTag
    Lark_In --> Grammar_FromLark
    
    Grammar_FromEBNF --> TVM_FFI
    Grammar_FromJSONSchema --> TVM_FFI
    Grammar_FromRegex --> TVM_FFI
    Grammar_FromStructuralTag --> TVM_FFI
    Grammar_FromLark --> TVM_FFI
    Compiler_Init --> TVM_FFI
    
    TVM_FFI --> Grammar_Obj
    Grammar_Obj --> CompiledGrammar_Obj
    
    CompiledGrammar_Obj --> GrammarMatcher_Obj
    GrammarMatcher_Obj --> FillNextTokenBitmask
    FillNextTokenBitmask --> TokenBitmask_Obj
    
    TokenBitmask_Obj --> ApplyMask_Func
    LLM_Logits --> ApplyMask_Func
```

Sources: [python/xgrammar/grammar.py:181-287](), [python/xgrammar/compiler.py:100-145](), [cpp/tvm_ffi/tvm_ffi.cc:136-201](), [include/xgrammar/compiler.h:57-121]()

## Architecture to Code Entity Mapping

To bridge conceptual layers directly to the codebase, the following diagram maps architectural modules to their exact implementation classes and files.

Title: Architecture to Code Entity Mapping
```mermaid
flowchart LR
    subgraph Layer1["1. Grammar Definition"]
        D1["Grammar Class <br/> python/xgrammar/grammar.py"]
    end

    subgraph Layer2["2. Conversion"]
        D2["Converters <br/> json_schema_converter.h <br/> regex_converter.h"]
    end

    subgraph Layer3["3. Grammar Core"]
        D3["GrammarImpl & Builder <br/> include/xgrammar/grammar.h"]
    end

    subgraph Layer4["4. Compilation"]
        D4["GrammarCompiler <br/> include/xgrammar/compiler.h"]
    end

    subgraph Layer5["5. Matching"]
        D5["GrammarMatcher <br/> include/xgrammar/matcher.h"]
    end

    Layer1 --> Layer2 --> Layer3 --> Layer4 --> Layer5
```

Sources: [python/xgrammar/grammar.py:158-168](), [include/xgrammar/grammar.h:1-25](), [include/xgrammar/compiler.h:57-121](), [include/xgrammar/matcher.h:1-30]()

## Core Components

### Grammar Definition Layer

The `Grammar` class serves as the primary Python object for defining grammars, providing static factory methods to ingest various specification formats [python/xgrammar/grammar.py:158-162]().

**Key Implementation Details**:
- **`Grammar.from_ebnf(ebnf_string)`**: Constructs a `Grammar` from an EBNF string following GBNF specifications [python/xgrammar/grammar.py:181-192]().
- **`Grammar.from_json_schema(schema)`**: Converts a JSON schema (string, Pydantic model, or dict) into a `Grammar` [python/xgrammar/grammar.py:220-231](). The `_convert_schema_to_str` helper normalizes schema inputs [python/xgrammar/grammar.py:76-115]().
- **`Grammar.from_regex(regex_string)`**: Creates a `Grammar` from a regular expression pattern [python/xgrammar/grammar.py:249-258]().
- **`Grammar.from_structural_tag(*args, **kwargs)`**: Generates a `Grammar` from a `StructuralTag` object, JSON string, or dictionary [python/xgrammar/grammar.py:260-271](). The `_get_structural_tag_str_from_args` helper parses parameters [python/xgrammar/grammar.py:118-156]().
- **`Grammar.from_lark(lark_string, named_grammars)`**: Supports Lark grammar syntax, handling named grammar references via `_convert_named_grammars_to_lists` [python/xgrammar/grammar.py:16-36]().

Sources: [python/xgrammar/grammar.py:158-231](), [python/xgrammar/grammar.py:76-156](), [python/xgrammar/grammar.py:249-287](), [python/xgrammar/grammar.py:16-36]()

### Compilation Layer

#### `GrammarCompiler`

The `GrammarCompiler` class transforms a `Grammar` object into an optimized `CompiledGrammar` object [python/xgrammar/compiler.py:100-145](). It is defined in C++ in `include/xgrammar/compiler.h` and exposed via TVM-FFI [cpp/tvm_ffi/tvm_ffi.cc:1-30]().

**Key Responsibilities**:
1. **Initialization**: Accepts a `TokenizerInfo` instance, `max_threads`, `cache_enabled`, and `cache_limit_bytes` [python/xgrammar/compiler.py:107-131]().
2. **Compilation API**: Provides `compile_grammar`, `compile_json_schema`, `compile_regex`, `compile_structural_tag`, and `compile_lark` methods [include/xgrammar/compiler.h:74-109]().
3. **Caching**: Implements thread-safe LRU caching to eliminate redundant compilation overhead [docs/start/workflow_of_xgrammar.md:113-125]().
4. **Multi-threading**: Uses a thread pool (`max_threads`) to parallelize heavy FSM and adaptive token mask precomputations [docs/start/workflow_of_xgrammar.md:89-95]().

#### `CompiledGrammar`

The `CompiledGrammar` object encapsulates preprocessed grammar structures and tokenizer metadata for runtime matching [python/xgrammar/compiler.py:19-22]().

**Key Properties**:
- **`grammar`**: Returns the original `Grammar` instance [python/xgrammar/compiler.py:33-35]().
- **`tokenizer_info`**: Returns the associated `TokenizerInfo` [python/xgrammar/compiler.py:38-40]().
- **`memory_size_bytes`**: Returns approximate memory usage in bytes [python/xgrammar/compiler.py:43-45]().
- **Serialization**: Supports JSON serialization and deserialization via `serialize_json()` and `deserialize_json()` [python/xgrammar/compiler.py:47-97]().

Sources: [python/xgrammar/compiler.py:100-145](), [include/xgrammar/compiler.h:57-121](), [cpp/tvm_ffi/tvm_ffi.cc:1-30](), [docs/start/workflow_of_xgrammar.md:113-125](), [docs/start/workflow_of_xgrammar.md:89-95](), [python/xgrammar/compiler.py:19-45](), [python/xgrammar/compiler.py:47-97]()

### Matching Layer

#### `GrammarMatcher`

The `GrammarMatcher` is the runtime execution engine performing grammar-guided decoding for a single sequence [docs/start/constrained_decoding.md:28-31]().

**Key Methods**:
- **`accept_token(token_id)`**: Advances internal state based on generated token IDs [docs/using_xgrammar/engine_integration.md:61-62]().
- **`fill_next_token_bitmask(token_bitmask)`**: Computes valid token bitmasks for the next decoding step [docs/using_xgrammar/engine_integration.md:46-48]().
- **`rollback(steps)`**: Reverts matcher state by a given number of steps [docs/using_xgrammar/engine_integration.md:125-126]().
- **`is_terminated()`**: Checks whether the grammar has reached an accepting terminal state [docs/using_xgrammar/engine_integration.md:66-67]().

#### `BatchGrammarMatcher`

For batched LLM generation, `BatchGrammarMatcher` executes parallel operations across multiple matcher instances without Python-side loop overhead [docs/using_xgrammar/engine_integration.md:76-79]().

Sources: [docs/start/constrained_decoding.md:28-31](), [docs/using_xgrammar/engine_integration.md:61-62](), [docs/using_xgrammar/engine_integration.md:46-48](), [docs/using_xgrammar/engine_integration.md:125-126](), [docs/using_xgrammar/engine_integration.md:66-67](), [docs/using_xgrammar/engine_integration.md:76-79]()

## Token Mask Generation Flow

At runtime, the LLM inference engine supplies generated tokens to the `GrammarMatcher`, which updates its state and populates bitmasks applied directly to logits.

Title: Runtime Token Bitmask Generation
```mermaid
sequenceDiagram
    participant LLM as "LLM Engine"
    participant Matcher as "xgr.GrammarMatcher"
    participant BitmaskAlloc as "xgr.allocate_token_bitmask"
    participant ApplyMask as "xgr.apply_token_bitmask_inplace"
    
    LLM->>Matcher: "accept_token(last_token_id)"
    Note over Matcher: "Updates internal Earley parser state"
    Matcher->>Matcher: "fill_next_token_bitmask(token_bitmask_buffer)"
    Note over Matcher: "Computes valid next tokens based on grammar state"
    Matcher-->>BitmaskAlloc: "Returns filled token_bitmask_buffer (DLTensor)"
    LLM->>ApplyMask: "apply_token_bitmask_inplace(logits, token_bitmask_buffer.to(logits.device))"
    Note over ApplyMask: "Sets invalid token logits to -inf"
    ApplyMask-->>LLM: "Modified logits"
    LLM->>LLM: "Sample next token from modified logits"
```

Sources: [docs/using_xgrammar/engine_integration.md:61-62](), [docs/using_xgrammar/engine_integration.md:46-48](), [docs/using_xgrammar/engine_integration.md:53-55]()

## Component Interactions Summary

| Component | Role | Source Reference |
|-----------|------|----------------|
| `Grammar` | Python object representing the grammar, constructed from various inputs. | [python/xgrammar/grammar.py:158-162]() |
| `TokenizerInfo` | Encapsulates tokenizer vocabulary and metadata. | [docs/start/workflow_of_xgrammar.md:36-38]() |
| `GrammarCompiler` | Compiles `Grammar` and `TokenizerInfo` into `CompiledGrammar`, with caching and multi-threading. | [python/xgrammar/compiler.py:100-105]() |
| `CompiledGrammar` | Optimized, preprocessed grammar representation for efficient matching. | [python/xgrammar/compiler.py:19-22]() |
| `GrammarMatcher` | Runtime engine for single-sequence grammar matching and bitmask generation. | [docs/start/constrained_decoding.md:28-31]() |
| `BatchGrammarMatcher` | Optimized for parallel operations on multiple `GrammarMatcher` instances. | [docs/using_xgrammar/engine_integration.md:76-79]() |
| `xgr.allocate_token_bitmask` | Allocates memory for the compressed token bitmask. | [docs/start/workflow_of_xgrammar.md:143-147]() |
| `xgr.apply_token_bitmask_inplace` | Applies the generated bitmask to LLM logits, setting invalid tokens to `-inf`. | [docs/using_xgrammar/engine_integration.md:53-55]() |

Sources: [python/xgrammar/grammar.py:158-162](), [docs/start/workflow_of_xgrammar.md:36-38](), [python/xgrammar/compiler.py:100-105](), [python/xgrammar/compiler.py:19-22](), [docs/start/constrained_decoding.md:28-31](), [docs/using_xgrammar/engine_integration.md:76-79](), [docs/start/workflow_of_xgrammar.md:143-147](), [docs/using_xgrammar/engine_integration.md:53-55]()

---

# Page: Python-C++ Architecture

# Python-C++ Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/tvm_ffi/tvm_ffi.cc](cpp/tvm_ffi/tvm_ffi.cc)
- [docs/start/workflow_of_xgrammar.md](docs/start/workflow_of_xgrammar.md)
- [include/xgrammar/compiler.h](include/xgrammar/compiler.h)
- [include/xgrammar/object.h](include/xgrammar/object.h)
- [python/xgrammar/base.py](python/xgrammar/base.py)
- [python/xgrammar/compiler.py](python/xgrammar/compiler.py)
- [python/xgrammar/grammar.py](python/xgrammar/grammar.py)
- [tests/cpp/test_lark_converter.cc](tests/cpp/test_lark_converter.cc)

</details>



## Purpose and Scope

This document explains the Python-C++ interoperability architecture in XGrammar, focusing on how the `apache-tvm-ffi` binding layer enables efficient communication between Python user code and the C++ core. It covers the class wrapper pattern, `DLTensor` interop for zero-copy tensor sharing, memory management, and the migration from `nanobind`.

XGrammar migrated from `nanobind` to `apache-tvm-ffi` to improve portability and alignment with the MLC-AI ecosystem [cpp/tvm_ffi/tvm_ffi.cc:1-5](). This migration allows for a unified object model (`XGRObject`) and simplified cross-language type conversion [python/xgrammar/base.py:24-35](). The build system utilizes `scikit-build-core` to manage these bindings during the compilation process.

Sources: [cpp/tvm_ffi/tvm_ffi.cc:1-5](), [python/xgrammar/base.py:24-35]()

## Architecture Overview

XGrammar uses a three-layer architecture where Python provides the user-facing API, a TVM-FFI bridge handles type conversion and data sharing, and the C++ core implements all performance-critical logic.

### Three-Layer Architecture Pattern

The architecture consists of three distinct layers:
1. **Python User API**: Pythonic interfaces (e.g., `Grammar`, `GrammarMatcher`, `GrammarCompiler`) that manage object lifetimes and provide high-level utilities [docs/start/workflow_of_xgrammar.md:16-17]().
2. **TVM-FFI Bridge**: A C++ layer using `apache-tvm-ffi` to expose C++ functions and classes to Python, handling complex types like `DLTensor` and `ffi::Array` [cpp/tvm_ffi/tvm_ffi.cc:7-12]().
3. **C++ Core**: The performance-critical engine using the PImpl (Pointer to Implementation) pattern for stable ABI and fast execution [include/xgrammar/object.h:21-27]().

```mermaid
graph TB
    subgraph Python["Python Layer (xgrammar package)"]
        Grammar_PY["Grammar python/xgrammar/grammar.py"]
        TokenizerInfo_PY["TokenizerInfo python/xgrammar/tokenizer_info.py"]
        GrammarCompiler_PY["GrammarCompiler python/xgrammar/compiler.py"]
        CompiledGrammar_PY["CompiledGrammar python/xgrammar/compiler.py"]
        GrammarMatcher_PY["GrammarMatcher python/xgrammar/matcher.py"]
        XGRObject["XGRObject Base Class python/xgrammar/base.py"]
    end
    
    subgraph FFI_Bridge["TVM-FFI Bridge cpp/tvm_ffi/"]
        FFI_Main["tvm_ffi.cc Object Registration cpp/tvm_ffi/tvm_ffi.cc"]
        FFI_Helpers["Type Conversion Helpers cpp/tvm_ffi/tvm_ffi.cc"]
        DLTensor_Interop["DLTensor Interop cpp/tvm_ffi/tvm_ffi.cc"]
    end
    
    subgraph CPP_Core["C++ Core Implementation"]
        Grammar_CPP["Grammar include/xgrammar/grammar.h"]
        TokenizerInfo_CPP["TokenizerInfo include/xgrammar/tokenizer_info.h"]
        GrammarCompiler_CPP["GrammarCompiler include/xgrammar/compiler.h"]
        GrammarMatcher_CPP["GrammarMatcher include/xgrammar/matcher.h"]
    end
    
    Grammar_PY -->|"inherits"| XGRObject
    XGRObject -->|"calls"| FFI_Main
    FFI_Main -->|"uses"| FFI_Helpers
    FFI_Helpers -->|"instantiates"| Grammar_CPP
    GrammarMatcher_PY -->|"passes pointer"| DLTensor_Interop
    DLTensor_Interop -->|"wraps as DLTensor"| GrammarMatcher_CPP
```
Sources: [cpp/tvm_ffi/tvm_ffi.cc:136-228](), [python/xgrammar/base.py:1-22](), [include/xgrammar/object.h:28-48](), [docs/start/workflow_of_xgrammar.md:16-17]()

## XGRObject and Handle Management

All major XGrammar Python classes interact with the C++ core through the `XGRObject` base class. This base class facilitates the handle-based wrapper pattern where the Python object stores a reference to the C++ object managed by the TVM-FFI runtime [python/xgrammar/base.py:24-35]().

### Object Lifecycle and Handle Mapping

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Conceptual Object Space"]
        PythonUserObject["Python User Object xgrammar.grammar.Grammar"]
        FFICppWrapper["FFI C++ Object Wrapper xgrammar.tvm_ffi_binding.Grammar"]
        CppCoreImpl["C++ Core Implementation xgrammar::Grammar"]
    end

    subgraph CodeEntitySpace["Code Entity Mapping"]
        PyObj["XGRObject python/xgrammar/base.py"]
        Handle["_handle property python/xgrammar/base.py:70-78"]
        GrammarObj["GrammarObj cpp/tvm_ffi/tvm_ffi.cc:167-175"]
        CoreGrammar["Grammar include/xgrammar/grammar.h"]
    end

    PythonUserObject --> PyObj
    FFICppWrapper --> GrammarObj
    CppCoreImpl --> CoreGrammar

    PyObj -->|"holds handle"| Handle
    Handle -->|"points to"| GrammarObj
    GrammarObj -->|"contains value"| CoreGrammar
```
Sources: [python/xgrammar/base.py:24-78](), [cpp/tvm_ffi/tvm_ffi.cc:167-175](), [include/xgrammar/grammar.h:1-50]()

## TVM-FFI Bridge Implementation

The bridge layer is located in `cpp/tvm_ffi/`. It uses `tvm::ffi::Object` to wrap C++ core types and register them with the TVM-FFI runtime [cpp/tvm_ffi/tvm_ffi.cc:31-32]().

### Type Conversion and Wrappers

The bridge implements several helper functions to convert between TVM-FFI types and native C++ types:

| Function | Purpose | Source |
| :--- | :--- | :--- |
| `BytesToString` | Converts `ffi::Bytes` to `std::string` | [cpp/tvm_ffi/tvm_ffi.cc:40-43]() |
| `ArrayAnyToVectorString` | Converts `ffi::Array<ffi::Any>` to `std::vector<std::string>` | [cpp/tvm_ffi/tvm_ffi.cc:47-62]() |
| `OptionalInt32VectorFromView` | Extracts `std::vector<int32_t>` from an `ffi::AnyView` | [cpp/tvm_ffi/tvm_ffi.cc:83-91]() |
| `ParseMaxThreads` | Handles both `int` and `"auto"` string for thread configuration | [cpp/tvm_ffi/tvm_ffi.cc:111-123]() |
| `_convert_named_grammars_to_lists` | Converts Python `named_grammars` dict to lists for C++ | [python/xgrammar/grammar.py:16-36]() |
| `_convert_schema_to_str` | Converts Python schema types (Pydantic, dict) to JSON string for C++ | [python/xgrammar/grammar.py:76-115]() |
| `_get_structural_tag_str_from_args` | Converts Python structural tag arguments to JSON string for C++ | [python/xgrammar/grammar.py:118-155]() |

### Error Handling

The bridge layer uses the `XGRAMMAR_FFI_TRY_BEGIN` and `XGRAMMAR_FFI_TRY_END` macros to wrap C++ calls [cpp/tvm_ffi/tvm_ffi.cc:126-132](). These macros catch `XGrammarError` exceptions and re-throw them as `ffi::Error`, ensuring that C++ exceptions are gracefully converted into Python exceptions.

Sources: [cpp/tvm_ffi/tvm_ffi.cc:37-132](), [python/xgrammar/grammar.py:16-155]()

## DLTensor Interop

XGrammar uses the DLPack standard (`DLTensor`) for zero-copy sharing of token bitmasks and logits between Python (PyTorch/Numpy) and C++ [cpp/tvm_ffi/tvm_ffi.cc:7-12]().

### Tokenizer and Bitmask Interop

A key application of this interop is in managing vocabulary and bitmasks. `TokenizerInfoObj` handles vocabulary representation in the FFI layer, supporting multiple vocabulary types and stop token configurations [cpp/tvm_ffi/tvm_ffi.cc:136-165](). The `TokenizerInfo` class in Python is constructed from a HuggingFace tokenizer or a list of raw tokens, and its internal `_handle` points to the C++ `TokenizerInfo` object [docs/start/workflow_of_xgrammar.md:36-48]().

The bridge layer ensures that token bitmasks, which are often stored as `torch.Tensor` in Python, can be processed by C++ kernels efficiently via `_kernels_ffi` [python/xgrammar/base.py:11-18]().

Sources: [cpp/tvm_ffi/tvm_ffi.cc:136-165](), [python/xgrammar/base.py:11-18](), [docs/start/workflow_of_xgrammar.md:36-48]()

## C++ Core and PImpl Pattern

The C++ core utilizes the PImpl (Pointer to Implementation) pattern to provide a stable ABI and manage complex internal states while exposing a clean interface. This is facilitated by the `XGRAMMAR_DEFINE_PIMPL_METHODS` macro [include/xgrammar/object.h:28-48]().

### PImpl Mechanics
The macro defines standard boilerplate for PImpl classes, including:
- A nested `Impl` class definition [include/xgrammar/object.h:30]().
- Constructors for null objects using `NullObj` [include/xgrammar/object.h:32]().
- Shared pointer management (`std::shared_ptr<Impl> pimpl_`) for reference-counted memory safety [include/xgrammar/object.h:34,47]().
- Pointer accessors (`ImplPtr()` and `operator->`) for internal use [include/xgrammar/object.h:41-44]().

For example, `CompiledGrammar` and `GrammarCompiler` in C++ both use this pattern, storing their actual implementation in an `Impl` class and exposing a lightweight handle [include/xgrammar/compiler.h:47,120]().

Sources: [include/xgrammar/object.h:1-51](), [include/xgrammar/compiler.h:47,120]()

## Testing and Development Bridge

XGrammar exposes internal C++ testing utilities to Python through the `xgrammar.testing` module [python/xgrammar/testing.py:1-4](). This bridge allows developers to verify internal transformations like JSON-to-EBNF conversion and grammar construction directly from Python tests.

### Testing Bridge Code Mapping

```mermaid
graph LR
    subgraph ConceptualTesting["Testing Abstraction Space"]
    PythonTesting["Python xgrammar.testing Module"]
    CppTestBindings["C++ Testing FFI Bindings"]
    end

    subgraph CodeSpace["Code Entity Space"]
    PyTestFuncs["_json_schema_to_ebnf python/xgrammar/testing.py:19-79"]
    CoreTestAPI["_core.testing python/xgrammar/base.py:15"]
    CppTestImpl["_json_schema_to_ebnf cpp/tvm_ffi/tvm_ffi.cc"]
    end

    PythonTesting --> PyTestFuncs
    CppTestBindings --> CoreTestAPI
    PyTestFuncs -->|"invokes"| CoreTestAPI
    CoreTestAPI -->|"maps to"| CppTestImpl
```
Sources: [python/xgrammar/testing.py:1-125](), [python/xgrammar/base.py:9-18](), [cpp/tvm_ffi/tvm_ffi.cc:21-27]()

## Build and Packaging

The architecture is supported by a build system using `CMake` and `scikit-build-core`.
- **Module Structure**: The `tvm_ffi_binding` package provides the internal structure for `_core`, `_kernels`, and `_testing` modules, mapping directly to C++ namespaces registered in the FFI layer [python/xgrammar/base.py:9-18]().
- **Documentation Support**: The architecture handles conditional loading when building documentation to avoid dependency issues [python/xgrammar/base.py:6-21]().

Sources: [python/xgrammar/base.py:1-22](), [cpp/tvm_ffi/tvm_ffi.cc:1-12]()

---

# Page: Key Data Structures

# Key Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/compiled_grammar_impl.h](cpp/compiled_grammar_impl.h)
- [cpp/config.cc](cpp/config.cc)
- [cpp/fsm.cc](cpp/fsm.cc)
- [cpp/fsm.h](cpp/fsm.h)
- [cpp/grammar_impl.h](cpp/grammar_impl.h)
- [cpp/support/union_find_set.h](cpp/support/union_find_set.h)
- [tests/cpp/test_fsm.cc](tests/cpp/test_fsm.cc)

</details>



This page documents the core data structures used throughout XGrammar's implementation. These structures form the foundation for representing grammars, finite state machines (FSMs), parser states, and token masks.

---

## FSM Data Structures

### FSMEdge

The `FSMEdge` structure is the fundamental building block of all finite state machines in XGrammar. It represents a single transition in the FSM graph [cpp/fsm.h:31-33]().

**Structure Definition**

```cpp
struct FSMEdge {
  enum EdgeType : int32_t {
    kCharRange = 0,   // min >= 0: character range [min, max]
    kEpsilon = -1,
    kRuleRef = -2,
    kEOS = -3,
    kRepeatRef = -4,
    kToken = -5,
    kExcludeToken = -6,
  };
  
  int32_t min, max;  // Edge information (meaning depends on type)
  int32_t target;    // Target state id
};
```
[cpp/fsm.h:33-68]()

**Edge Type Semantics**

| Edge Type | `min` Value | `max` Value | Meaning |
|-----------|-------------|-------------|---------|
| `kCharRange` | ≥ 0 | ≥ min | Accepts any byte in range [min, max] [cpp/fsm.h:41-42]() |
| `kEpsilon` | -1 | unused | Epsilon transition (no input consumed) [cpp/fsm.h:43-44]() |
| `kRuleRef` | -2 | rule_id | Reference to another rule [cpp/fsm.h:45-46]() |
| `kEOS` | -3 | unused | End-of-sequence marker [cpp/fsm.h:47-48]() |
| `kRepeatRef` | -4 | aux_index | Repeated rule reference (points to `edge_aux_data`) [cpp/fsm.h:49-52]() |
| `kToken` | -5 | aux_index | Atomic token acceptance (points to `edge_aux_data`) [cpp/fsm.h:53-55]() |
| `kExcludeToken`| -6 | aux_index | Negative token constraint (points to `edge_aux_data`) [cpp/fsm.h:56-58]() |

**Auxiliary Data Accessors**
For edges that require more than two parameters (like `kRepeatRef`, `kToken`, or `kExcludeToken`), XGrammar uses an auxiliary data vector (`edge_aux_data_`) [cpp/fsm.cc:89](). Specialized reference structures provide a view into this data:
- `RepeatEdgeRef`: Provides `RuleId()`, `Lower()`, and `Upper()` bounds [cpp/fsm.h:145-150]().
- `TokenEdgeRef`: Provides `Count()` and `TokenIds()` [cpp/fsm.h:153-163]().
- `ExcludeTokenEdgeRef`: Provides `Count()` and `TokenIds()` for blacklisted tokens [cpp/fsm.h:166-177]().

Sources: [cpp/fsm.h:33-177](), [cpp/fsm.cc:38-89]()

---

### FSM and CompactFSM

The system provides two FSM representations: a mutable `FSM` for construction and an immutable `CompactFSM` for efficient storage and runtime traversal [cpp/fsm.h:201-204]().

**FSM Implementation Hierarchy**

Title: "FSM Implementation Hierarchy"
```mermaid
graph TB
    subgraph "FSM_Logic_(cpp/fsm.cc)"
        FSMImplBase["FSMImplBase&lt;ContainerType&gt;<br/>(shared logic)"]
        FSMImpl["FSM::Impl<br/>(mutable)"]
        CompactFSMImpl["CompactFSM::Impl<br/>(immutable)"]
    end
    
    FSMImpl -->|inherits| FSMImplBase
    CompactFSMImpl -->|inherits| FSMImplBase
    
    subgraph "Storage_(cpp/support/)"
        VectorEdges["std::vector&lt;std::vector&lt;FSMEdge&gt;&gt;<br/>(mutable edges)"]
        CompactEdges["Compact2DArray&lt;FSMEdge&gt;<br/>(immutable edges)"]
    end
    
    FSMImpl -->|uses| VectorEdges
    CompactFSMImpl -->|uses| CompactEdges
    
    EdgeAuxData["edge_aux_data_<br/>std::vector&lt;int32_t&gt;<br/>(repeat/token info)"]
    
    FSMImplBase -->|contains| EdgeAuxData
```

**FSM Storage Comparison**

| Aspect | FSM | CompactFSM |
|--------|-----|------------|
| Mutability | Mutable | Immutable [cpp/fsm.h:201-204]() |
| Edge Storage | `std::vector<std::vector<FSMEdge>>` [cpp/fsm.h:215]() | `Compact2DArray<FSMEdge>` [cpp/fsm.cc:44]() |
| Memory Efficiency | Lower (vector overhead per state) | Higher (contiguous memory) |
| Use Case | Construction, NFA/DFA operations | Storage, runtime matching |
| Conversion | `fsm.ToCompact()` [tests/cpp/test_fsm.cc:166]() | `compact_fsm.ToFSM()` [tests/cpp/test_fsm.cc:169]() |

Sources: [cpp/fsm.h:198-216](), [cpp/fsm.cc:38-91](), [tests/cpp/test_fsm.cc:166-169]()

---

## Grammar Representation Structures

### Grammar::Impl

The `Grammar::Impl` class stores the internal representation of a grammar as a collection of rules and grammar expressions in CSR (Compressed Sparse Row) format for high-performance access [cpp/grammar_impl.h:60-63]().

**Core Storage Format**

Title: "Grammar Internal Storage (CSR)"
```mermaid
graph TB
    subgraph "Grammar::Impl_(cpp/grammar_impl.h)"
        Rules["rules_<br/>std::vector&lt;Rule&gt;<br/>(name, body_expr_id)"]
        ExprData["grammar_expr_data_<br/>std::vector&lt;int32_t&gt;"]
        ExprIndptr["grammar_expr_indptr_<br/>std::vector&lt;int32_t&gt;"]
    end
    
    subgraph "FSM_Components"
        PerRuleFSMs["per_rule_fsms<br/>vector&lt;optional&lt;CompactFSMWithStartEnd&gt;&gt;"]
        CompleteFSM["complete_fsm<br/>CompactFSM"]
    end
    
    Rules -->|body_expr_id| ExprIndptr
    ExprIndptr -->|indexes into| ExprData
```

**Grammar::Impl Fields and Rules**

Each rule contains metadata such as bounds and capture names [cpp/grammar_impl.h:74-101]().
- `body_expr_id`: The GrammarExpr ID of the rule body [cpp/grammar_impl.h:78]().
- `max_tokens`: LLM token budget per occurrence [cpp/grammar_impl.h:87]().
- `max_chars`: Unicode codepoint budget per occurrence [cpp/grammar_impl.h:91]().
- `capture_name`: Span capture group name [cpp/grammar_impl.h:95]().
- `is_lazy`: Committed-shortest matching semantics [cpp/grammar_impl.h:98]().

Sources: [cpp/grammar_impl.h:71-123]()

---

## Parser State Structures

### ParserState

The `ParserState` structure represents a single state in the Earley parser, encoding the parser's current position within the grammar hierarchy.

**Field Semantics**:
- `ParserState` serves as a key in caches and tracks active matching contexts across grammar rules.

Sources: [cpp/compiled_grammar_impl.h:119-120]()

---

## Token Mask Structures

### AdaptiveTokenMask

The `AdaptiveTokenMask` is an optimized structure precomputed during compilation to represent token acceptance for a given grammar state [cpp/compiled_grammar_impl.h:28-40](). It minimizes the overhead of calculating bitmasks at runtime.

**Storage Modes [cpp/compiled_grammar_impl.h:41-51]()**:
- `kAccepted`: Stores a list of valid token indices.
- `kRejected`: Stores a list of invalid token indices.
- `kAcceptedBitset`: Stores accepted tokens in a `DynamicBitset` when sets are large.
- `uncertain_indices`: Tokens that must be simulated at runtime [cpp/compiled_grammar_impl.h:60]().

**Optimization Strategy**:
The compiler precomputes these masks and caches them in `adaptive_token_mask_cache` [cpp/compiled_grammar_impl.h:119-120](). It uses `USE_BITSET_THRESHOLD` (set to 1000) to switch between list-based and bitset-based storage [cpp/compiled_grammar_impl.h:54]().

Sources: [cpp/compiled_grammar_impl.h:28-100]()

---

## Compiled Grammar Structure

### CompiledGrammar::Impl

This class holds all preprocessed information required to match tokens against a specific grammar and tokenizer [cpp/compiled_grammar_impl.h:107-114]().

Title: "Compiled Grammar Data Flow"
```mermaid
graph LR
    subgraph "Compilation_Output"
        CG["CompiledGrammar::Impl"]
        CG -->|"contains"| G["Grammar"]
        CG -->|"contains"| TI["TokenizerInfo"]
        CG -->|"contains"| Cache["adaptive_token_mask_cache<br/>(Map: ParserState -> AdaptiveTokenMask)"]
    end

    subgraph "Runtime_Matching"
        Matcher["GrammarMatcher"]
        Matcher -->|"queries"| Cache
    end
```

Sources: [cpp/compiled_grammar_impl.h:107-144]()

---

## Utility Structures

### DynamicBitset

A bitset whose length is specified at runtime, used extensively for token masking and member functions of `AdaptiveTokenMask` [cpp/compiled_grammar_impl.h:58]().

Sources: [cpp/compiled_grammar_impl.h:58]()

### Logging and Checks

XGrammar provides macros for internal consistency checks:
- `XGRAMMAR_DCHECK(x)`: Debug-only check used for performance-critical assertions [cpp/grammar_impl.h:129-130](), [cpp/fsm.h:74]().
- `XGRAMMAR_CHECK(x)`: Always-on check that throws an exception if the condition is false [cpp/support/union_find_set.h:47-48]().

Sources: [cpp/grammar_impl.h:129-130](), [cpp/fsm.h:74-75](), [cpp/support/union_find_set.h:47-48]()

---

## Serialization

XGrammar uses JSON-based serialization to persist `Grammar` and `CompiledGrammar` objects.

**Version Control**: Version string is retrieved via `GetSerializationVersion()` [cpp/config.cc:19](). 
**Hash Support**: Key structures like `FSMEdge` implement `XGRAMMAR_HASH_BY_MEMBERS` to facilitate efficient caching [cpp/fsm.h:192-194]().

Sources: [cpp/fsm.h:192-194](), [cpp/compiled_grammar_impl.h:119-120](), [cpp/config.cc:19]()

---

# Page: WebAssembly and JavaScript Bindings

# WebAssembly and JavaScript Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/using_xgrammar/javascript_api.md](docs/using_xgrammar/javascript_api.md)
- [web/build.sh](web/build.sh)
- [web/example/package.json](web/example/package.json)
- [web/example/src/example.ts](web/example/src/example.ts)
- [web/jest.config.cjs](web/jest.config.cjs)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/run_test.sh](web/run_test.sh)
- [web/src/index.ts](web/src/index.ts)
- [web/src/structural_tag.ts](web/src/structural_tag.ts)
- [web/src/xgrammar.ts](web/src/xgrammar.ts)
- [web/src/xgrammar_binding.cc](web/src/xgrammar_binding.cc)
- [web/tests/grammar.test.ts](web/tests/grammar.test.ts)
- [web/tsconfig.json](web/tsconfig.json)

</details>



The `web/` directory contains the WebAssembly (Wasm) port of XGrammar, enabling efficient structured generation in browser-based LLM applications and Node.js environments [docs/using_xgrammar/javascript_api.md:1-7](). This implementation compiles the C++ core via Emscripten and provides a high-level TypeScript API that mirrors the Python interface, ensuring cross-platform consistency for developers.

Sources: [docs/using_xgrammar/javascript_api.md:1-7](), [web/build.sh:1-14]()

## Architecture and Data Flow

The Wasm bindings consist of a three-layer stack: the C++ core, an Emscripten bridge, and a TypeScript wrapper. The bridge uses `EMSCRIPTEN_BINDINGS` to expose C++ classes and functions to JavaScript [web/src/xgrammar_binding.cc:154-243](), while the TypeScript layer provides type safety and manages the asynchronous initialization of the Wasm module via `asyncInitBinding` [web/src/xgrammar.ts:31-35]().

### Data Flow Diagram: From Grammar to Bitmask

The following diagram illustrates how data flows from a JSON Schema in TypeScript through the Wasm bridge to the C++ matching engine, and finally back as a bitmask.

**Grammar Processing Flow**
```mermaid
graph TD
    subgraph "TypeScript_User_Space"
        TS_Schema["JSON Schema / EBNF String"] --> TS_GC["GrammarCompiler.createGrammarCompiler()"]
        TS_GC --> TS_CG["CompiledGrammar"]
        TS_CG --> TS_GM["GrammarMatcher.createGrammarMatcher()"]
    end

    subgraph "Emscripten_Bridge_xgrammar_binding_cc"
        TS_GM -- "acceptToken(token_id)" --> B_Accept["GrammarMatcher::AcceptToken"]
        TS_GM -- "getNextTokenBitmask()" --> B_Bitmask["GrammarMatcher_GetNextTokenBitmask"]
    end

    subgraph "C++_Core_Wasm_Runtime"
        B_Accept --> CPP_Matcher["xgrammar::GrammarMatcher::Impl"]
        B_Bitmask --> CPP_Fill["xgrammar::GrammarMatcher::FillNextTokenBitmask"]
        CPP_Fill --> CPP_Mask["AdaptiveTokenMask"]
    end

    CPP_Mask -- "std::vector<int32_t>" --> B_Bitmask
    B_Bitmask -- "Int32Array (Zero-copy view)" --> TS_GM
```
Sources: [web/src/xgrammar.ts:31-35](), [web/src/xgrammar_binding.cc:96-114](), [web/src/xgrammar_binding.cc:202-230]()

## Key TypeScript Classes

The TypeScript API is designed to be asynchronous due to the nature of Wasm module loading. Most classes are instantiated via static factory methods that await the module initialization.

### Grammar and GrammarCompiler
*   **`Grammar`**: Represents the AST of a grammar. It can be constructed from EBNF strings, JSON schemas, or structural tags [web/src/xgrammar.ts:181-238](). It holds a `handle` to the underlying C++ `Grammar` object [web/src/xgrammar.ts:182]().
*   **`GrammarCompiler`**: Handles the transformation of a `Grammar` into a `CompiledGrammar`. It requires a `TokenizerInfo` object to precompute token-level constraints [web/src/xgrammar.ts:384-440]().

### GrammarMatcher
The `GrammarMatcher` maintains the state of the structural generation process.
*   **`acceptToken(tokenId: number)`**: Updates the internal state machine with a new token [web/src/xgrammar.ts:517-519]().
*   **`getNextTokenBitmask()`**: Returns a `Promise<Int32Array>` containing the bitmask for the next token. This uses `vecIntToView` in the bridge to provide a zero-copy view of the underlying Wasm memory where possible [web/src/xgrammar.ts:503-511](), [web/src/xgrammar_binding.cc:143-145]().

### TokenizerInfo
This class bridges the gap between the LLM's tokenizer and XGrammar's matching engine. It processes the vocabulary and handles different encoding types like `RAW`, `BYTE_LEVEL`, or `BYTE_FALLBACK` [web/src/xgrammar.ts:286-318](), [web/src/xgrammar_binding.cc:72-76]().

**Entity Mapping: TS API to C++ Implementation**
```mermaid
graph LR
    subgraph "TypeScript_API_xgrammar_ts"
        TS_GC["class GrammarCompiler"]
        TS_GM["class GrammarMatcher"]
        TS_TI["class TokenizerInfo"]
        TS_G["class Grammar"]
    end

    subgraph "C++_Implementation_xgrammar_h_xgrammar_binding_cc"
        CPP_GC["xgrammar::GrammarCompiler"]
        CPP_GM["xgrammar::GrammarMatcher"]
        CPP_TI["xgrammar::TokenizerInfo"]
        CPP_G["xgrammar::Grammar"]
    end

    TS_GC -. "binds to" .-> CPP_GC
    TS_GM -. "binds to" .-> CPP_GM
    TS_TI -. "binds to" .-> CPP_TI
    TS_G -. "binds to" .-> CPP_G
```
Sources: [web/src/xgrammar_binding.cc:202-243](), [web/src/xgrammar.ts:181-550]()

## Structural Tag Support

The web bindings include comprehensive support for XGrammar's Structural Tag system, allowing for complex mixed-mode generation (e.g., text interspersed with tool calls).

*   **Format Hierarchy**: Supported formats include `JSONSchemaFormat`, `RegexFormat`, `TriggeredTagsFormat`, and `TagFormat` [web/src/structural_tag.ts:7-81]().
*   **Tag Normalization**: The system handles the conversion of TypeScript objects or `StructuralTagItem` objects into the JSON representation expected by the C++ core via `structuralTagArgsToJSONString` [web/src/structural_tag.ts:170-185]().
*   **C++ Integration**: The bridge provides `Grammar_FromStructuralTag` and `GrammarCompiler_CompileStructuralTag` helpers that unwrap the C++ `std::variant` results and throw appropriate errors to the JS environment [web/src/xgrammar_binding.cc:39-58]().

Sources: [web/src/xgrammar.ts:1-27](), [web/src/xgrammar_binding.cc:39-58](), [web/src/structural_tag.ts:1-255]()

## Build Process and Testing

### Compilation Pipeline
The build process uses `emcmake` and `emcc` to compile the C++ source and the Emscripten bridge into a single Wasm/JS bundle.

1.  **C++ Compilation**: The core library is compiled to a static library `build/libxgrammar.a` with `-DCOMPILE_WASM_RUNTIME` and `-DXGRAMMAR_LOG_CUSTOMIZE=1` [web/build.sh:4-8]().
2.  **Linking**: `em++` links the bridge code `xgrammar_binding.cc` with the static library, enabling ES6 module export (`-s EXPORT_ES6=1`) and memory growth (`-s ALLOW_MEMORY_GROWTH=1`) [web/build.sh:11-14]().
3.  **Bundling**: Rollup is used to package the TypeScript source and the generated Wasm bridge into the final `lib/` directory [web/package.json:9]().

### Testing with Jest
The project uses `jest` and `ts-jest` for unit testing [web/package.json:38-41](). The test runner script `run_test.sh` prepares the environment by ensuring Wasm bindings are in the `lib/` directory and handling ESM/CommonJS compatibility for dependencies.

Tests cover:
*   **Grammar Construction**: Verifying EBNF, JSON Schema, and Structural Tag parsing [web/tests/grammar.test.ts:55-137]().
*   **Tokenizer Integration**: Testing `TokenizerInfo` with real vocabularies from HuggingFace (e.g., Llama-3.2, Phi-3.5) [web/tests/grammar.test.ts:152-168]().
*   **Matcher Logic**: Validating token acceptance and bitmask generation using the `Testings` utility class [web/tests/grammar.test.ts:200-220]().

Sources: [web/build.sh:1-14](), [web/package.json:8-12](), [web/tests/grammar.test.ts:1-220]()

## Limitations and Differences from Python API

While the WebAssembly bindings mirror the Python API closely, some differences exist due to the environment:
1.  **Asynchronicity**: Initialization and many factory methods are asynchronous in JS/TS to accommodate Wasm loading [web/src/xgrammar.ts:31-35]().
2.  **Memory Management**: Users must manually call `.dispose()` on objects (Grammar, Matcher, etc.) to free Wasm memory via the `handle.delete()` method, as JavaScript's garbage collector does not manage the Wasm heap [web/src/xgrammar.ts:196-198]().
3.  **Threading**: The Wasm version currently operates in a single-threaded mode; while `GrammarCompiler` includes a `maxThreads` parameter, it is typically constrained by the single-threaded nature of standard Wasm runtimes [web/src/xgrammar.ts:384]().
4.  **Bitmask Operations**: Hardware-accelerated kernels (Triton/CUDA) are not available; bitmasks are generated and applied on the CPU within the Wasm runtime using `DLDevice{kDLCPU, 0}` [web/src/xgrammar_binding.cc:103]().

Sources: [web/src/xgrammar.ts:31-35](), [web/src/xgrammar.ts:196-198](), [web/src/xgrammar_binding.cc:103]()

---

# Page: C++ Implementation Details

# C++ Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/grammar.cc](cpp/grammar.cc)
- [include/xgrammar/grammar.h](include/xgrammar/grammar.h)
- [tests/python/test_grammar_parser.py](tests/python/test_grammar_parser.py)

</details>



## Purpose and Scope

This page documents the internal C++ implementation details of XGrammar, intended for advanced users and contributors who need to understand or modify the core library. It covers the internal representation of grammars, the finite state machine (FSM) architecture, the Earley parser matching engine, and the TVM-FFI binding layer.

For a high-level architecture overview, see [System Architecture](#10). For the grammar compilation pipeline, see [Grammar Processing Pipeline](#7).

Sources: `[cpp/grammar.cc](), [include/xgrammar/grammar.h]()`

---

## Grammar Internal Representation

The `Grammar::Impl` class stores the abstract syntax tree (AST) of the Backus-Naur Form (BNF) grammar using a **Compressed Sparse Row (CSR) matrix-style** format for high memory efficiency and cache locality. Grammar expressions (`GrammarExpr`) are stored consecutively in a single data vector, with an `indptr` vector tracking starting positions. 

For detailed information on CSR expression storage, rule management, and grammar printing, see [Grammar Internal Representation](#11.1).

Title: Grammar Internal Data Layout
```mermaid
graph LR
    subgraph "CodeEntities"
        GrammarImpl["Grammar::Impl"]
        rules_["rules_ vector"]
        expr_data["grammar_expr_data_ vector"]
        expr_indptr["grammar_expr_indptr_ vector"]
        complete_fsm["complete_fsm"]
    end
    GrammarImpl --> rules_
    GrammarImpl --> expr_data
    GrammarImpl --> expr_indptr
    GrammarImpl --> complete_fsm
    expr_indptr -->|"Indexing"| expr_data
```
Sources: `[include/xgrammar/grammar.h](), [cpp/grammar.cc]()`

---

## FSM Implementation

Finite state machines are the core data structure for both token-level precomputation and character-level matching. XGrammar uses a packed edge representation via the `FSMEdge` struct to minimize the memory footprint across character ranges and special transition types.

For detailed information on `FSM`, `FSMWithStartEnd`, `CompactFSM`, and NFA/DFA operations, see [FSM Implementation](#11.2).

Sources: `[cpp/grammar.cc]()`

---

## GrammarMatcher Internal Architecture

The `GrammarMatcher` logic is driven by an `EarleyParser` implementation capable of handling non-deterministic context-free grammars. The parser manages state histories, partial UTF-8 codepoints, and repetition tracking via `RepeatDetector`.

For detailed information on `GrammarMatcher::Impl`, state histories, and parsing operations, see [GrammarMatcher Internal Architecture](#11.3).

Title: Runtime Matching State Machine
```mermaid
graph TD
    subgraph "ParserEntities"
        EarleyParser["EarleyParser"]
        ParserState["ParserState"]
        History["scanable_state_history_"]
    end
    subgraph "Operations"
        Predict["Predict()"]
        Complete["Complete()"]
    end
    EarleyParser --> ParserState
    EarleyParser --> History
    ParserState --> Predict
    Predict --> Complete
```
Sources: `[cpp/grammar.cc]()`

---

## Python Bindings with TVM-FFI

The C++ core is exposed to Python via the Apache TVM-FFI bridge located in `cpp/tvm_ffi/tvm_ffi.cc`. This layer handles type conversion, memory management via reference counting, and exception mapping.

For detailed information on module registration, class bindings, and DLTensor conversions, see [Python Bindings with TVM-FFI](#11.4).

Title: Python Bridge Architecture
```mermaid
graph TD
    subgraph "PythonLayer"
        PyGrammar["Grammar"]
    end
    subgraph "FFIBridge"
        FFIReg["TVM_FFI_REGISTER_GLOBAL"]
    end
    subgraph "CppCore"
        CppGrammar["xgrammar::Grammar"]
        XGRObj["xgrammar::XGRObject"]
    end
    PyGrammar --> FFIReg
    FFIReg --> CppGrammar
    CppGrammar --|> XGRObj
```
Sources: `[cpp/grammar.cc]()`

---

## Serialization and Persistence

XGrammar provides JSON serialization and deserialization routines for `Grammar` and `CompiledGrammar`. The system employs automated metadata validation and versioning fields to guarantee compatibility.

For detailed information on serialization schemas and error types, see [Serialization and Persistence](#11.5).

Sources: `[cpp/grammar.cc]()`

---

## Error Handling and Result Types

XGrammar uses robust logging and error reporting patterns, including `XGRAMMAR_LOG` macros, `Result<T, Error>` containers, and integration with `cpptrace` for stack trace collection during failures.

For detailed information on exception types, recursion guards, and error codes, see [Error Handling and Result Types](#11.6).

Sources: `[cpp/grammar.cc]()`

---

### Child Pages
- [Grammar Internal Representation](#11.1) — Grammar::Impl structure: CSR expression storage, rule management, FSM storage, GrammarBuilder, grammar printing/EBNF script creation.
- [FSM Implementation](#11.2) — FSM and FSMWithStartEnd classes, FSMEdge types, edge auxiliary data, CompactFSM, NFA/DFA operations, union-find helpers.
- [GrammarMatcher Internal Architecture](#11.3) — GrammarMatcher::Impl inheritance from EarleyParser, state histories, UTF-8 handling, RepeatDetector.
- [Python Bindings with TVM-FFI](#11.4) — The TVM-FFI binding layer in cpp/tvm_ffi/tvm_ffi.cc: module definition, class bindings, DLTensor conversions, tvm_ffi_binding package.
- [Serialization and Persistence](#11.5) — JSON serialization/deserialization for Grammar and CompiledGrammar; versioning, metadata validation, error types.
- [Error Handling and Result Types](#11.6) — Error handling patterns: XGRAMMAR_LOG macros, Result<T,Error>, exception types, cpptrace integration, recursion guard, error reporting.

---

# Page: Grammar Internal Representation

# Grammar Internal Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/ebnf_script_creator.h](cpp/ebnf_script_creator.h)
- [cpp/grammar_impl.h](cpp/grammar_impl.h)
- [cpp/grammar_printer.h](cpp/grammar_printer.h)

</details>



This page documents the internal C++ representation of the `Grammar` class, focusing on how grammar rules and expressions are stored in memory using a Compressed Sparse Row (CSR) style structure, managed via `Grammar::Impl` and constructed through `GrammarBuilder`, as well as printed using `GrammarPrinter` and `EBNFScriptCreator`.

Sources: `[cpp/grammar_impl.h:1-22]()`

---

## Grammar::Impl Core Structure

The `Grammar::Impl` class contains the complete internal representation of a grammar, storing the abstract syntax tree (AST) of a Backus-Naur Form (BNF) grammar where characters use regex-style character classes `[a-z]`, `[^a-z]` [cpp/grammar_impl.h:24-27]().

### Primary Data Members

The `Grammar::Impl` structure uses flattened vectors instead of nested object trees to represent the AST efficiently [cpp/grammar_impl.h:60-62]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        EBNFInput["EBNFInputString"]
        JSONSchemaInput["JSONSchemaInput"]
    end

    subgraph "CodeEntitySpace"
        Impl["Grammar::Impl [cpp/grammar_impl.h:71]"]
        Rules["rules_<br/>std::vector&lt;Rule&gt;<br/>List of production rules"]
        ExprData["grammar_expr_data_<br/>std::vector&lt;int32_t&gt;<br/>Flattened expression data"]
        ExprIndptr["grammar_expr_indptr_<br/>std::vector&lt;int32_t&gt;<br/>Expression boundaries (CSR)"]
        CompleteFSM["complete_fsm<br/>FSM<br/>Full grammar DFA"]
        PerRuleFSMs["per_rule_fsms<br/>std::vector&lt;FSMWithStartEnd&gt;<br/>FSMs for individual rules"]
        AllowEmptySet["allow_empty_rule_ids<br/>std::vector&lt;int32_t&gt;<br/>Nullable rules"]
        SuffixStopInfos["suffix_stop_infos_<br/>std::vector&lt;SuffixStopInfo&gt;<br/>Sparse per-rule metadata"]
    end

    EBNFInput --> Impl
    JSONSchemaInput --> Impl
    Impl --> Rules
    Impl --> ExprData
    Impl --> ExprIndptr
    Impl --> CompleteFSM
    Impl --> PerRuleFSMs
    Impl --> AllowEmptySet
    Impl --> SuffixStopInfos
    Rules --> ExprData
    Rules --> ExprIndptr
```
*Diagram 1: Grammar::Impl Structure and Storage bridging input spaces to code entities.*

Sources: `[cpp/grammar_impl.h:24-118]`, `[cpp/grammar_impl.h:162-173]`, `[cpp/grammar_impl.h:203-210]()`

---

## CSR-Style Expression Storage

Grammar expressions (`GrammarExpr`) are stored consecutively to minimize memory overhead and improve cache locality [cpp/grammar_impl.h:61-63]().

### Storage Layout

The `GetGrammarExpr` function [cpp/grammar_impl.h:162-173]() retrieves expressions from the CSR structure:

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        ExprID["grammar_expr_id"]
        Indptr["grammar_expr_indptr_<br/>[cpp/grammar_impl.h:205]"]
        Data["grammar_expr_data_<br/>[cpp/grammar_impl.h:204]"]
    end

    ExprID --> Indptr
    Indptr --> Data
```
*Diagram 2: CSR Access Layout.*

For any `grammar_expr_id`, the system performs the following [cpp/grammar_impl.h:162-173]():
1. Looks up the start index in `grammar_expr_indptr_` [cpp/grammar_impl.h:167]().
2. Accesses `grammar_expr_data_` at that index.
3. Reads `data[0]` as the `GrammarExprType` [cpp/grammar_impl.h:169]().
4. Reads `data[1]` as the length of the data array [cpp/grammar_impl.h:171]().
5. Uses `data + 2` as the pointer to the expression-specific data [cpp/grammar_impl.h:170]().

Sources: `[cpp/grammar_impl.h:60-63]`, `[cpp/grammar_impl.h:162-173]`, `[cpp/grammar_impl.h:204-205]()`

---

## GrammarExpr Types and Data Encoding

Every `GrammarExpr` is represented by a type and a variable-length array of `int32_t` data [cpp/grammar_impl.h:44-45]().

### GrammarExprType Enumeration

The supported types are defined in `GrammarExprType` [cpp/grammar_impl.h:152-160]():

| Type | Data Format | Description |
|------|-------------|-------------|
| `kByteString` | `[byte0, byte1, ...]` | A string of bytes (0-255). Supports UTF-8 [cpp/grammar_impl.h:46](). |
| `kCharacterClass` | `[is_neg, low0, up0, ...]` | Ranges of unicode codepoints [cpp/grammar_impl.h:47-49](). |
| `kCharacterClassStar` | Same as CharClass | A star quantifier of a character class [cpp/grammar_impl.h:50](). |
| `kEmptyStr` | `[]` | Matches an empty string [cpp/grammar_impl.h:51](). |
| `kRuleRef` | `[rule_id]` | Reference to another rule [cpp/grammar_impl.h:52](). |
| `kSequence` | `[expr_id0, expr_id1, ...]` | A sequence of grammar expressions [cpp/grammar_impl.h:53-54](). |
| `kChoices` | `[expr_id0, expr_id1, ...]` | A choice between grammar expressions [cpp/grammar_impl.h:55-56](). |
| `kTagDispatch` | `[tag_expr0, rule0, ..., loop, excludes_choice]` | Pattern-based free-form dispatch [cpp/grammar_builder.h:144](). |
| `kToken` | `[token_id0, token_id1, ...]` | A specific set of accepted tokens [cpp/grammar_builder.h:126](). |
| `kExcludeToken` | `[token_id0, token_id1, ...]` | A specific set of excluded tokens [cpp/grammar_builder.h:129](). |
| `kRegex` | `[is_json_string, byte0, byte1, ...]` | Embedded regex pattern [cpp/grammar_builder.h:94](). |
| `kSubstring` | `[len0, byte0..., len1, byte1...]` | A set of string chunks [cpp/grammar_builder.h:102](). |
| `kRepeat` | `[rule_id, min, max]` | Repetition of a rule [cpp/grammar_builder.h:149](). |
| `kTokenTagDispatch` | `[num_pairs, token0, rule0, ..., loop, num_excludes, ex_token0, ...]` | Token-level dispatch [cpp/grammar_builder.h:147](). |

Sources: `[cpp/grammar_impl.h:43-70]`, `[cpp/grammar_impl.h:152-160]`, `[cpp/grammar_builder.h:94]`, `[cpp/grammar_builder.h:102]`, `[cpp/grammar_builder.h:126]`, `[cpp/grammar_builder.h:129]`, `[cpp/grammar_builder.h:144]`, `[cpp/grammar_builder.h:147]`, `[cpp/grammar_builder.h:149]()`

---

## GrammarBuilder Construction Interface

The `GrammarBuilder` class [cpp/grammar_builder.h:26]() is the primary interface for programmatically constructing a `Grammar` object. It abstracts CSR management and provides high-level methods for adding expressions and rules.

### Builder Data Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        EBNFScript["EBNFParserInput"]
    end

    subgraph "CodeEntitySpace"
        GB["GrammarBuilder [cpp/grammar_builder.h:26]"]
        AddRule["AddRule() [cpp/grammar_builder.h:175]"]
        AddExpr["AddSequence() / AddChoices() [cpp/grammar_builder.h:135-139]"]
        AddBS["AddByteString() [cpp/grammar_builder.h:84]"]
        GData["grammar_expr_data_<br/>[cpp/grammar_impl.h:204]"]
        GIndptr["grammar_expr_indptr_<br/>[cpp/grammar_impl.h:205]"]
    end

    EBNFScript --> GB
    GB --> AddRule
    AddRule --> AddExpr
    AddExpr --> AddBS
    AddBS --> GData
    AddBS --> GIndptr
```
*Diagram 3: Builder Data Flow from input strings to CSR storage.*

**Key Construction Methods**:
- `AddGrammarExpr`: Low-level method pushing a `GrammarExpr` into storage and returning its ID [cpp/grammar_builder.h:71]().
- `AddByteString`: Converts strings or byte vectors into `kByteString` expressions [cpp/grammar_builder.h:78-84]().
- `AddRule`: Adds a new `Rule` object and returns its ID [cpp/grammar_builder.h:175-177]().
- `AddSequence`: Creates a sequence of expression IDs [cpp/grammar_builder.h:135]().
- `AddChoices`: Creates a choice between multiple expression IDs [cpp/grammar_builder.h:138]().
- `Get`: Finalizes construction by setting the root rule and returning a `Grammar` handle [cpp/grammar_builder.h:59-66]().

Sources: `[cpp/grammar_builder.h:26-186]`, `[cpp/grammar_impl.h:203-210]()`

---

## Grammar Printing and EBNF Script Creation

The `GrammarPrinter` utility [cpp/grammar_printer.h:21]() converts the internal CSR representation back into a human-readable EBNF format, handling rule reconstruction, attributes (`max_tokens`, `lazy`), and nested expressions [cpp/grammar_printer.h:36-75]().

**Key Printing Logic**:
- `PrintRule`: Concatenates rule names, attributes in brackets, and body expressions [cpp/grammar_printer.h:39]().
- `PrintGrammarExpr`: Dispatches printing based on `GrammarExprType` [cpp/grammar_printer.h:45]().
- `PrintByteString`: Converts byte sequences back to escaped string literals [cpp/grammar_printer.h:49]().
- `PrintCharacterClass`: Reconstructs `[a-z]` syntax from range data [cpp/grammar_printer.h:51]().

The `EBNFScriptCreator` class [cpp/ebnf_script_creator.h:29]() provides static helpers for constructing EBNF rule bodies, such as `Concat` for sequences [cpp/ebnf_script_creator.h:83](), `Or` for choices [cpp/ebnf_script_creator.h:101](), `Str` for escaped string literals [cpp/ebnf_script_creator.h:119](), and `Repeat` for quantifiers [cpp/ebnf_script_creator.h:132](), while managing unique rule names [cpp/ebnf_script_creator.h:49]().

Sources: `[cpp/grammar_printer.h:21-81]`, `[cpp/ebnf_script_creator.h:29-184]()`

---

# Page: FSM Implementation

# FSM Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/fsm.cc](cpp/fsm.cc)
- [cpp/fsm.h](cpp/fsm.h)
- [cpp/fsm_builder.cc](cpp/fsm_builder.cc)
- [cpp/fsm_builder.h](cpp/fsm_builder.h)
- [cpp/support/union_find_set.h](cpp/support/union_find_set.h)
- [tests/cpp/test_fsm.cc](tests/cpp/test_fsm.cc)
- [tests/cpp/test_fsm_builder.cc](tests/cpp/test_fsm_builder.cc)
- [tests/python/test_grammar_regex_macro.py](tests/python/test_grammar_regex_macro.py)

</details>



This page documents the C++ implementation of finite state machines (FSMs) in XGrammar. FSMs serve as the fundamental data structure for representing grammar rules, performing structural validation, and guiding token selection during LLM generation.

---

## Overview

The FSM implementation provides a hierarchy of classes designed for both flexible construction and high-performance runtime matching. It supports Non-deterministic Finite Automata (NFA) with epsilon transitions and Deterministic Finite Automata (DFA) [cpp/fsm.h:201-203]().

### Key Classes
- **`FSM`**: A mutable finite state machine used during grammar parsing and optimization. It stores edges in a `std::vector<std::vector<FSMEdge>>` [cpp/fsm.h:204-205](), [cpp/fsm.cc:43-46]().
- **`CompactFSM`**: An immutable, memory-efficient representation optimized for the matching engine using a `Compact2DArray<FSMEdge>` [cpp/fsm.h:386-388](), [cpp/fsm.cc:44]().
- **`FSMWithStartEnd` / `CompactFSMWithStartEnd`**: Wrappers that associate an FSM with a specific start state and a set of accepting (end) states [cpp/fsm.h:520-522]().

Sources: [cpp/fsm.h:1-522](), [cpp/fsm.cc:38-91]()

---

## FSM Class Hierarchy and Code Entities

The following diagram bridges the conceptual FSM space to the specific C++ entities used in the codebase.

### Entity Relationship Diagram
```mermaid
graph TB
    subgraph "Data Storage"
        FSMEdge["FSMEdge (struct)<br/>8-byte tagged union"]
        Compact2D["Compact2DArray&lt;FSMEdge&gt;<br/>Contiguous memory storage"]
    end

    subgraph "Core Implementation"
        FSMImplBase["FSMImplBase&lt;ContainerType&gt;<br/>Template for shared logic"]
        FSMImpl["FSM::Impl<br/>Uses vector&lt;vector&lt;FSMEdge&gt;&gt;"]
        CFSMImpl["CompactFSM::Impl<br/>Uses Compact2DArray&lt;FSMEdge&gt;"]
    end

    subgraph "Public Interfaces"
        FSM["FSM<br/>Mutable / Construction"]
        CompactFSM["CompactFSM<br/>Immutable / Runtime"]
        FSMWSE["FSMWithStartEnd<br/>Adds start/ends metadata"]
    end

    FSMEdge --> FSMImplBase
    Compact2D --> CFSMImpl
    FSMImplBase --> FSMImpl
    FSMImplBase --> CFSMImpl
    FSMImpl --> FSM
    CFSMImpl --> CompactFSM
    FSM --> FSMWSE
    FSM -. "ToCompact()" .-> CompactFSM
```

Sources: [cpp/fsm.h:33-522](), [cpp/fsm.cc:38-91](), [cpp/fsm.h:386-388]()

---

## FSMEdge Structure

`FSMEdge` is a highly optimized structure representing a transition. It uses the `min` field as a type tag: if `min >= 0`, it represents a character range; otherwise, it identifies a special transition type [cpp/fsm.h:33-59]().

### Edge Data Layout
| Field | Type | Description |
| :--- | :--- | :--- |
| `min` | `int32_t` | Type tag or character range start [cpp/fsm.h:63]() |
| `max` | `int32_t` | Character range end or auxiliary data index [cpp/fsm.h:63]() |
| `target` | `int32_t` | ID of the destination state [cpp/fsm.h:68]() |

### Supported Edge Types
- **`kCharRange` (min >= 0)**: Matches a single byte in the range `[min, max]` [cpp/fsm.h:41-42]().
- **`kEpsilon` (min = -1)**: A transition that consumes no input, used in NFA construction [cpp/fsm.h:44]().
- **`kRuleRef` (min = -2)**: A reference to another grammar rule; `max` stores the `rule_id` [cpp/fsm.h:45-46]().
- **`kEOS` (min = -3)**: Matches the End-Of-String condition [cpp/fsm.h:47-48]().
- **`kRepeatRef` (min = -4)**: Represents a repetition quantifier; `max` points to `edge_aux_data` containing `[rule_id, lower, upper]` [cpp/fsm.h:49-52]().
- **`kToken` (min = -5)**: Matches a specific set of token IDs; `max` points to `edge_aux_data` [cpp/fsm.h:53-55]().
- **`kExcludeToken` (min = -6)**: Matches any token ID *not* in the specified set; `max` points to `edge_aux_data` [cpp/fsm.h:56-58]().

Sources: [cpp/fsm.h:33-142]()

---

## Edge Auxiliary Data Storage

For complex edges (Token, ExcludeToken, Repeat), the `FSM` class stores additional data in `edge_aux_data_`, a `std::vector<int32_t>` [cpp/fsm.h:215-216](). Access to this data is provided through specialized reference views:

- **`RepeatEdgeRef`**: Accesses `rule_id`, `lower` bound, and `upper` bound [cpp/fsm.h:145-150]().
- **`TokenEdgeRef`**: Accesses a `Count()` and a pointer to `TokenIds()` [cpp/fsm.h:153-163]().
- **`ExcludeTokenEdgeRef`**: Similar to TokenEdgeRef, but provides an `Accepts(token_id)` method that returns true if the token is absent from the set [cpp/fsm.h:166-177]().

Sources: [cpp/fsm.h:144-178](), [cpp/fsm.cc:75-85]()

---

## NFA and DFA Operations

XGrammar implements standard automata algorithms to transform high-level grammar expressions into efficient matching machines.

### Transformation Flow
```mermaid
graph LR
    Regex["Regex / EBNF"] --> NFA["NFA<br/>(with Epsilon)"]
    NFA --> Eclosure["Epsilon Closure<br/>(BFS Traversal)"]
    Eclosure --> DFA["DFA<br/>(Subset Construction)"]
    DFA --> MinDFA["Minimized DFA<br/>(Hopcroft's)"]
    MinDFA --> Compact["CompactFSM<br/>(Contiguous)"]
```

### Key Algorithms
1.  **Epsilon Closure**: Computed using a queue-based BFS in `GetEpsilonClosure`. It expands a set of states to include all states reachable via `kEpsilon` edges [cpp/fsm.cc:157-176]().
2.  **Subset Construction**: Performed in `FSM::ToDFA()`. It converts an NFA into a DFA by grouping NFA states into unique sets that represent single DFA states [cpp/fsm.cc:698-750]().
3.  **Minimization**: Implemented via Hopcroft's algorithm to merge equivalent states. It utilizes a `UnionFindSet` to track and merge state partitions [cpp/fsm.cc:815-890](), [cpp/support/union_find_set.h:18-101]().
4.  **Compaction**: The `ToCompact()` method transforms the mutable `std::vector<std::vector<FSMEdge>>` into a `Compact2DArray`, improving cache locality during runtime matching [cpp/fsm.cc:400-413]().

Sources: [cpp/fsm.cc:157-209](), [cpp/fsm.cc:698-890](), [cpp/fsm.h:268-285](), [cpp/support/union_find_set.h:18-101]()

---

## Builders: Regex, Trie, and Grammar

XGrammar provides utility builders to generate FSMs from common patterns:

### RegexFSMBuilder
Converts a regex string into a FSM. It handles standard regex syntax including character classes, repetitions, and groupings [cpp/fsm_builder.h:50-64]().
- **UTF-8 Handling**: Multi-byte Unicode characters are handled by converting codepoints to a packed UTF-8 format and adding corresponding byte-level edges via `AddPackedUTF8RangeEdges` [cpp/fsm_builder.cc:32-186](), [cpp/fsm_builder.h:20-38]().
- **Case Insensitivity**: Supports leading `(?i)` for ASCII case-insensitive matching [cpp/fsm_builder.h:54]().
- **Forbidden Characters**: Can build FSMs that exclude specific characters from every transition [cpp/fsm_builder.h:76-81]().

### TrieFSMBuilder
Constructs a trie-based FSM from a list of literal strings [cpp/fsm_builder.h:93-115](). 
- **Aho-Corasick**: Can optionally add back edges to complement the trie into an Aho-Corasick automaton for efficient multi-pattern matching [cpp/fsm_builder.h:104-113](), [tests/cpp/test_fsm_builder.cc:19-55]().
- **Overlap Control**: Supports controlling whether patterns that are prefixes of others are allowed [cpp/fsm_builder.h:101-103]().

### GrammarFSMBuilder
Specialized builder for internal grammar structures:
- **`TagDispatch`**: Used for efficient string-triggered rule selection. It builds a trie-like structure where reaching a tag leads to a `kRuleRef` edge [tests/cpp/test_fsm_builder.cc:57-125]().
- **`TokenTagDispatch`**: Operates on token IDs directly using `kToken` and `kExcludeToken` edges [tests/cpp/test_fsm_builder.cc:127-139]().
- **`ByteString`**: Converts a `kByteString` expression into a chain of character transitions [tests/cpp/test_fsm_builder.cc:143-181]().
- **`RuleRef` & `CharacterClass`**: Basic builders for rule references and character range expressions [tests/cpp/test_fsm_builder.cc:183-201]().

Sources: [cpp/fsm_builder.h:1-115](), [cpp/fsm_builder.cc:32-255](), [tests/cpp/test_fsm.cc:1-180](), [tests/cpp/test_fsm_builder.cc:1-201]()

---

# Page: GrammarMatcher Internal Architecture

# GrammarMatcher Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/picojson/picojson.h](3rdparty/picojson/picojson.h)
- [cpp/earley_parser.cc](cpp/earley_parser.cc)
- [cpp/earley_parser.h](cpp/earley_parser.h)
- [cpp/grammar_matcher.cc](cpp/grammar_matcher.cc)
- [cpp/support/compact_2d_array.h](cpp/support/compact_2d_array.h)
- [cpp/support/encoding.h](cpp/support/encoding.h)
- [cpp/tokenizer_info.cc](cpp/tokenizer_info.cc)
- [cpp/tokenizer_info_impl.h](cpp/tokenizer_info_impl.h)
- [include/xgrammar/tokenizer_info.h](include/xgrammar/tokenizer_info.h)
- [tests/cpp/test_serialization.cc](tests/cpp/test_serialization.cc)

</details>



## Purpose and Scope

This document describes the internal architecture of `GrammarMatcher::Impl`, the core runtime component responsible for validating tokens and strings against compiled grammars. The GrammarMatcher implements an Earley parser to track all valid parser states and generates token bitmasks that constrain LLM output to grammatically valid tokens.

For information about the Earley parsing algorithm details, see [Earley Parser Implementation](#8.1). For token mask precomputation during grammar compilation, see [Adaptive Token Mask Precomputation](#7.4). For the Python API surface, see [Grammar Matching and Validation](#3.3).

Sources: `[cpp/grammar_matcher.cc:1-7]()`

---

## Class Hierarchy

The `GrammarMatcher` uses the PIMPL (Pointer to Implementation) pattern with `GrammarMatcher::Impl` as the concrete implementation. This implementation class inherits from `EarleyParser`, extending it with token-specific functionality.

**Inheritance Relationship:**
- `EarleyParser` provides the core character-by-character parsing algorithm (Scan/Predict/Complete operations) `[cpp/earley_parser.h:232-234]()`.
- `GrammarMatcher::Impl` adds token-level operations, adaptive mask integration, and rollback support `[cpp/grammar_matcher.cc:363-364]()`.
- `BatchGrammarMatcher` orchestrates parallel processing of multiple matchers using a `ThreadPool` `[cpp/grammar_matcher.cc:453-475]()`.

### Architecture Mapping: Code to Logic

The following diagram bridges the Natural Language concepts to the specific C++ classes and data structures found in the codebase.

Title: "GrammarMatcher Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ParsingAlgorithm"]
        B["StateHistory"]
        C["TokenConstraint"]
        D["DuplicatePrevention"]
    end

    subgraph "CodeEntitySpace"
        A1["EarleyParser"]
        B1["scanable_state_history_"]
        C1["FillNextTokenBitmask"]
        D1["RepeatDetector"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|"inherits to"| GMI["GrammarMatcher::Impl"]
    GMI -->|"manages"| B1
    GMI -->|"implements"| C1
    A1 -->|"uses"| D1
```
Sources: `[cpp/earley_parser.h:232-284]()`, `[cpp/grammar_matcher.cc:363-451]`, `[cpp/earley_parser.h:208-210]()`

---

## Core Data Structures

### ParserState

`ParserState` is the fundamental unit representing a position in the grammar during parsing. It encodes where the parser currently is within a specific rule.

| Field | Type | Purpose |
|-------|------|---------|
| `rule_id` | `int32_t` | ID of the current rule being matched `[cpp/earley_parser.h:77]()` |
| `sequence_id` | `int32_t` | Which choice/sequence within the rule `[cpp/earley_parser.h:80]()` |
| `element_id` | `int32_t` | Position within the sequence or FSM state ID `[cpp/earley_parser.h:86]()` |
| `rule_start_pos` | `int32_t` | History index where this rule started (for completion) `[cpp/earley_parser.h:89]()` |
| `sub_element_id` | `int32_t` | Byte position within byte strings or UTF-8 continuation bytes `[cpp/earley_parser.h:97]()` |
| `repeat_count` | `int32_t` | Current iteration count for repetition constructs `[cpp/earley_parser.h:100]()` |
| `partial_codepoint` | `int32_t` | Accumulated UTF-8 codepoint during multi-byte matching `[cpp/earley_parser.h:103]()` |
| `budget_deadline` | `int32_t` | Token budget deadline for the rule `[cpp/earley_parser.h:91]()` |
| `active_temperature_rule_id` | `int32_t` | Innermost rule specifying sampling temperature `[cpp/earley_parser.h:106]()` |
| `char_budget_deadline` | `int32_t` | Character budget deadline for the rule `[cpp/earley_parser.h:109]()` |

Special sentinel values:
- `kNoPrevInputPos` (-1): Root of parsing stack (no parent) `[cpp/earley_parser.h:74]()`

Sources: `[cpp/earley_parser.h:44-162]()`

### GrammarMatcher::Impl Member Variables

The `GrammarMatcher::Impl` class maintains the necessary context for token-level matching and bitmask generation.

| Member | Type | Purpose |
|--------|------|---------|
| `compiled_grammar_` | `CompiledGrammar` | Optimized FSMs and token mask cache `[cpp/grammar_matcher.cc:366]()` |
| `tokenizer_info_` | `TokenizerInfo` | Vocabulary and special token IDs `[cpp/grammar_matcher.cc:367]()` |
| `stop_token_ids_` | `vector<int>` | Token IDs that can terminate generation `[cpp/grammar_matcher.cc:369]()` |
| `token_length_history_` | `std::vector<int>` | Character count of each accepted token (for rollback) `[cpp/grammar_matcher.cc:374]()` |
| `tmp_accepted_bitset_` | `DynamicBitset` | Reusable buffer for accepted tokens `[cpp/grammar_matcher.cc:376]()` |

Sources: `[cpp/grammar_matcher.cc:363-451]()`

### EarleyParser State Management

The `EarleyParser` base class maintains parser state history using specialized data structures:

| Member | Type | Purpose |
|--------|------|---------|
| `grammar_` | `Grammar` | The compiled grammar with rules and FSMs `[cpp/earley_parser.h:245]()` |
| `scanable_state_history_` | `Compact2DArray<ParserState>` | History of scanable states after each character `[cpp/earley_parser.h:248]()` |
| `rule_id_to_completable_states_` | `Compact2DArray<pair<int32_t, ParserState>>` | Map from rule IDs to states waiting for completion `[cpp/earley_parser.h:256]()` |
| `is_completed_` | `vector<bool>` | Whether grammar can accept stop token at each position `[cpp/earley_parser.h:266]()` |
| `tmp_states_visited_in_queue_` | `RepeatDetector` | Prevents duplicate state processing `[cpp/earley_parser.h:283]()` |

Sources: `[cpp/earley_parser.h:245-283]()`

---

## Token Acceptance and Advancement

### Advancement Logic

The `EarleyParser::Advance` method is the core of the character-level matching logic. It processes a single byte and updates the `scanable_state_history_`.

Title: "Advancement Data Flow"
```mermaid
sequenceDiagram
    participant GM as "GrammarMatcher::Impl"
    participant EP as "EarleyParser"
    participant RD as "RepeatDetector"
    participant FSM as "CompactFSM"

    GM->>EP: Advance(char)
    EP->>EP: "Get scanable states from previous step"
    loop "For each scanable state"
        EP->>FSM: "GetEdges(element_id)"
        FSM-->>EP: "List of FSMEdge"
        EP->>EP: "Filter edges matching char"
        EP->>EP: "Enqueue target states"
    end
    EP->>RD: "Check if state visited"
    RD-->>EP: "Boolean"
    EP->>EP: "Predict/Complete new states"
    EP->>EP: "Push results to scanable_state_history_"
```
Sources: `[cpp/earley_parser.cc:163-205]()`, `[cpp/earley_parser.h:208-230]()`, `[cpp/grammar_matcher.cc:522-586]()`

### AcceptToken Method

The `AcceptToken` method validates and advances the parser state for a single token ID. It converts the token to its UTF-8 byte sequence and advances character-by-character via `EarleyParser::Advance`.

**Key behaviors:**
1. **Termination check**: Rejects tokens after stop token accepted `[cpp/grammar_matcher.cc:524-527]()`.
2. **Stop token handling**: If token is a stop token, only accept if `IsCompleted()` returns true `[cpp/grammar_matcher.cc:537-546]()`.
3. **Rollback on failure**: If any character fails, all previously accepted characters in the token are rolled back `[cpp/grammar_matcher.cc:575-578]()`.
4. **History tracking**: Token byte length stored in `token_length_history_` for later rollback `[cpp/grammar_matcher.cc:582]()`.

Sources: `[cpp/grammar_matcher.cc:522-586]()`

---

## Token Bitmask Generation

### FillNextTokenBitmask Algorithm

The `FillNextTokenBitmask` method determines which tokens are valid at the current parser state. It leverages precomputed `AdaptiveTokenMask` objects from the cache.

1. **State Gathering**: Retrieves all scanable states from the current history position `[cpp/grammar_matcher.cc:661-662]()`.
2. **Cache Lookup**: For each state, it fetches the precomputed `AdaptiveTokenMask` `[cpp/grammar_matcher.cc:682-686]()`.
3. **Set Operations**:
    - **Union of Accepted**: Tokens guaranteed valid are OR-ed into `tmp_accepted_bitset_` `[cpp/grammar_matcher.cc:697-709]()`.
    - **Intersection of Rejected**: Tokens guaranteed invalid across all states are tracked `[cpp/grammar_matcher.cc:881-891]()`.
4. **Uncertain Token Simulation**: Tokens that are "uncertain" (e.g., partial UTF-8 sequences) are tested by simulating character advancement `[cpp/grammar_matcher.cc:737-791]()`.

### Uncertain Token Simulation (LCP Optimization)

To speed up uncertain token testing, XGrammar uses a Longest Common Prefix (LCP) optimization. When testing tokens in lexicographical order, the parser only rolls back the bytes that differ from the previous tested token `[cpp/grammar_matcher.cc:749-755]()`.

### Token Constraint Mapping: Concept to Code

The following diagram associates high-level token filtering and constraint concepts with their corresponding code entities.

Title: "Token Constraint Entity Mapping"
```mermaid
graph TD
    subgraph "ConstraintConceptSpace"
        A["TokenMaskGeneration"]
        B["VocabularyQuery"]
        C["UncertainSimulation"]
        D["BitmaskAssembly"]
    end

    subgraph "CodeEntitySpace"
        A1["FillNextTokenBitmask"]
        B1["TokenizerInfo"]
        C1["TraverseDraftTreeRecursive"]
        D1["DynamicBitset"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|"queries"| B1
    A1 -->|"uses"| C1
    A1 -->|"writes to"| D1
```
Sources: `[cpp/grammar_matcher.cc:655-808]()`, `[cpp/tokenizer_info.h:28-82]()`

Sources: `[cpp/grammar_matcher.cc:655-808]()`, `[cpp/grammar_matcher.cc:881-936]()`

---

## RepeatDetector and Duplicate Prevention

The `RepeatDetector` class prevents the Earley parser from processing duplicate states in the queue, which is essential for preventing exponential blowup during Predict/Complete operations.

It uses an adaptive storage strategy:
- **Small Sets**: Stores states in a `visited_vector_` for fast linear search `[cpp/earley_parser.h:212]()`.
- **Large Sets**: Transitions to an `visited_set_` once a threshold (default 50) is reached to maintain O(1) lookup `[cpp/earley_parser.h:214]()`, `[cpp/earley_parser.cc:925-941]`.

Sources: `[cpp/earley_parser.h:200-230]()`, `[cpp/earley_parser.cc:925-957]()`

---

## UTF-8 and Multi-byte Handling

The GrammarMatcher processes tokens as UTF-8 byte sequences. Multi-byte UTF-8 characters are handled incrementally using `ParserState` fields:

- `sub_element_id`: Tracks how many bytes are left to be read in the current UTF-8 character or byte string `[cpp/earley_parser.h:97]()`.
- `partial_codepoint`: Accumulates the codepoint value as bytes are matched `[cpp/earley_parser.h:103]()`.

During character class matching, the parser validates that the partial codepoint can still potentially match the allowed ranges before accepting continuation bytes `[cpp/earley_parser.cc:759-884]()`. The `Substring` macro also handles multi-byte UTF-8 chunks atomically, ensuring no partial chunk can be matched `[tests/python/test_grammar_substring_macro.py:145-157]()`.

Sources: `[cpp/earley_parser.h:44-162]()`, `[cpp/earley_parser.cc:759-884]`, `[tests/python/test_grammar_substring_macro.py:145-157]()`

---

## Rollback Mechanism

The `Rollback` method allows undoing previously accepted tokens. It uses `token_length_history_` to determine how many character states to pop from the `EarleyParser` history `[cpp/grammar_matcher.cc:914-924]()`.

```cpp
void GrammarMatcher::Impl::Rollback(int num_tokens) {
  for (int i = 0; i < num_tokens; ++i) {
    int steps = token_length_history_.back();
    PopLastStates(steps); // Calls EarleyParser::PopLastStates
    token_length_history_.pop_back();
  }
}
```

Sources: `[cpp/grammar_matcher.cc:914-924]()`, `[cpp/earley_parser.cc:107-124]()`

---

## Batch Processing

The `BatchGrammarMatcher` provides parallelized versions of bitmask generation and token acceptance. It uses a `ThreadPool` to distribute work across available CPU cores `[cpp/grammar_matcher.cc:453-475]()`.

- **`BatchFillNextTokenBitmask`**: Distributes `FillNextTokenBitmask` calls for a batch of matchers `[cpp/grammar_matcher.cc:477-492]()`.
- **`BatchAcceptToken`**: Parallelizes the advancement of multiple matchers `[cpp/grammar_matcher.cc:494-497]()`.

Sources: `[cpp/grammar_matcher.cc:453-497]()`

---

# Page: Python Bindings with TVM-FFI

# Python Bindings with TVM-FFI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/tvm_ffi/tvm_ffi.cc](cpp/tvm_ffi/tvm_ffi.cc)
- [docs/start/workflow_of_xgrammar.md](docs/start/workflow_of_xgrammar.md)
- [include/xgrammar/compiler.h](include/xgrammar/compiler.h)
- [python/xgrammar/base.py](python/xgrammar/base.py)
- [python/xgrammar/compiler.py](python/xgrammar/compiler.py)
- [python/xgrammar/grammar.py](python/xgrammar/grammar.py)
- [tests/cpp/test_lark_converter.cc](tests/cpp/test_lark_converter.cc)

</details>



## Purpose and Scope

This page documents the Python-C++ binding layer implemented using the `apache-tvm-ffi` library. The binding layer exposes XGrammar's C++ core functionality to Python, enabling high-level Python APIs while maintaining C++ performance for compute-intensive operations. XGrammar has migrated from a previous `nanobind` approach to `apache-tvm-ffi` to leverage better interoperability with the TVM ecosystem and unified object management [cpp/tvm_ffi/tvm_ffi.cc:1-12]().

The bindings handle type conversions, zero-copy tensor operations via `DLTensor`/DLPack, and error handling through specialized macros. For information about the high-level Python API that users interact with, see **3. Python API Reference**. For details on the C++ implementation being bound, see **11. C++ Implementation Details**.

Sources: [cpp/tvm_ffi/tvm_ffi.cc:1-12](), [cpp/tvm_ffi/tvm_ffi.cc:28-33]()

## Binding Architecture Overview

The `TVM-FFI` binding layer bridges Python and C++ through a single shared library module loaded into the `_core` namespace [python/xgrammar/base.py:9-18](). The architecture uses wrapper classes that inherit from `ffi::Object` to provide managed C++ objects [cpp/tvm_ffi/tvm_ffi.cc:136-225](). XGrammar uses the PImpl (Pointer to Implementation) pattern in its core C++ classes to ensure efficient object copying and reference-counted memory management when passing objects between layers [include/xgrammar/compiler.h:46]().

Title: "TVM-FFI Binding Layer Architecture"
```mermaid
graph TB
    subgraph "Python_Layer" ["Python Layer"]
        PyUser["Python User Code"]
        PyGrammar["xgrammar.Grammar"]
        PyCompiler["xgrammar.GrammarCompiler"]
        PyMatcher["xgrammar.GrammarMatcher"]
        XGRObject["xgrammar.base.XGRObject"]
    end
    
    subgraph "TVM_FFI_Bridge" ["TVM-FFI Bridge"]
        FFI_MOD["cpp/tvm_ffi/tvm_ffi.cc<br/>TVM_FFI_EXPORT"]
        PyMethods["cpp/tvm_ffi/python_methods.h<br/>Native Helpers"]
        CoreMod["python/xgrammar/base.py<br/>_core mapping"]
    end
    
    subgraph "Cpp_Core" ["C++ Core"]
        CppGrammar["GrammarObj"]
        CppCompiler["GrammarCompilerObj"]
        CppMatcher["GrammarMatcherObj"]
        CppTokenizer["TokenizerInfoObj"]
        CppImpl["xgrammar/xgrammar.h Classes"]
    end
    
    PyUser --> PyGrammar
    PyUser --> PyCompiler
    PyUser --> PyMatcher
    
    PyGrammar -- "inherits" --> XGRObject
    PyCompiler -- "inherits" --> XGRObject
    PyMatcher -- "inherits" --> XGRObject
    
    XGRObject -- "holds handle" --> CoreMod
    CoreMod --> FFI_MOD
    FFI_MOD --> PyMethods
    
    PyMethods --> CppGrammar
    PyMethods --> CppCompiler
    PyMethods --> CppMatcher
    PyMethods --> CppTokenizer
    
    CppGrammar --> CppImpl
    CppCompiler --> CppImpl
```

Sources: [cpp/tvm_ffi/tvm_ffi.cc:136-225](), [python/xgrammar/base.py:9-18](), [include/xgrammar/compiler.h:46]()

## Module Structure and Organization

The `TVM-FFI` module defines C++ wrapper classes that inherit from `ffi::Object` to wrap native XGrammar types. These wrappers are registered with the TVM-FFI system using the `TVM_FFI_DECLARE_OBJECT_INFO_FINAL` macro [cpp/tvm_ffi/tvm_ffi.cc:162-164]().

| Python Class / Function | C++ Wrapper Class | Purpose |
|-------------------------|-------------------|---------|
| `TokenizerInfo` | `TokenizerInfoObj` | Tokenizer metadata and vocabulary management [cpp/tvm_ffi/tvm_ffi.cc:136-165]() |
| `Grammar` | `GrammarObj` | AST and FSM representation of the grammar [cpp/tvm_ffi/tvm_ffi.cc:167-175]() |
| `CompiledGrammar` | `CompiledGrammarObj` | Optimized grammar with precomputed token masks [cpp/tvm_ffi/tvm_ffi.cc:201]() |
| `GrammarCompiler` | `GrammarCompilerObj` | Compilation engine with multi-threading and caching [cpp/tvm_ffi/tvm_ffi.cc:227]() |
| `GrammarMatcher` | `GrammarMatcherObj` | Runtime state machine for token validation [cpp/tvm_ffi/tvm_ffi.cc:249]() |

### The XGRObject Base Class
In the Python layer, `XGRObject` serves as the base class for all XGrammar objects [python/xgrammar/base.py:24-35](). It manages the underlying FFI handle via `_create_from_handle` and `_init_handle` [python/xgrammar/base.py:38-68](). Equality between Python objects is determined by comparing their underlying C++ FFI handles [python/xgrammar/base.py:80-95]().

### Error Handling
The binding layer uses `XGRAMMAR_FFI_TRY_BEGIN` and `XGRAMMAR_FFI_TRY_END` macros to catch C++ `XGrammarError` and rethrow them as `ffi::Error` to be propagated into Python exceptions [cpp/tvm_ffi/tvm_ffi.cc:126-132]().

Sources: [cpp/tvm_ffi/tvm_ffi.cc:126-132](), [cpp/tvm_ffi/tvm_ffi.cc:136-165](), [cpp/tvm_ffi/tvm_ffi.cc:167-175](), [cpp/tvm_ffi/tvm_ffi.cc:201](), [cpp/tvm_ffi/tvm_ffi.cc:227](), [cpp/tvm_ffi/tvm_ffi.cc:249](), [python/xgrammar/base.py:24-35](), [python/xgrammar/base.py:38-68](), [python/xgrammar/base.py:80-95]()

## DLTensor Handling for Zero-Copy Operations

XGrammar uses `DLTensor` (from the DLPack standard) for zero-copy tensor interoperability between Python frameworks (PyTorch, NumPy) and C++. This is critical for performance in bitmask operations [cpp/tvm_ffi/tvm_ffi.cc:7-12]().

Title: "DLTensor Data Flow in TVM-FFI"
```mermaid
graph LR
    subgraph "Python_Space" ["Python Space"]
        PyTorch["torch.Tensor"]
        NumPy["numpy.ndarray"]
    end
    
    subgraph "FFI_Layer" ["FFI Layer"]
        Ptr["intptr_t (Data Pointer)"]
        Shape["std::vector&lt;int64_t&gt;"]
    end
    
    subgraph "Cpp_Core" ["C++ Core"]
        DLT["DLTensor Structure"]
        MatchFunc["Testing_DebugGetMaskedTokensFromBitmask"]
        KernelFunc["Kernels_ApplyTokenBitmaskInplaceCPU"]
    end
    
    PyTorch --> Ptr
    NumPy --> Ptr
    Ptr --> DLT
    Shape --> DLT
    DLT --> MatchFunc
    DLT --> KernelFunc
```

### Pointer and DLTensor Conversion

The FFI layer converts Python-side pointers and shapes into C++ `DLTensor` objects. In `Testing_DebugGetMaskedTokensFromBitmask`, a `DLTensor` is constructed manually using `reinterpret_cast<void*>(token_bitmask_ptr)` and `GetBitmaskDLType()` to allow direct memory access to the bitmask data [cpp/tvm_ffi/python_methods.h:51-60](). The FFI helper `OptionalIntVectorFromView` is used to extract shapes and metadata from FFI arguments [cpp/tvm_ffi/tvm_ffi.cc:93-101](). For hardware acceleration, `Kernels_ApplyTokenBitmaskInplaceCPU` similarly wraps raw pointers into `DLTensor` objects to perform in-place bitmasking on logits using `ApplyTokenBitmaskInplaceCPU` [cpp/tvm_ffi/python_methods.h:68]().

Sources: [cpp/tvm_ffi/tvm_ffi.cc:7-12](), [cpp/tvm_ffi/tvm_ffi.cc:93-101](), [cpp/tvm_ffi/python_methods.h:51-60](), [cpp/tvm_ffi/python_methods.h:68]()

## Class Bindings and Helper Methods

### TokenizerInfo Binding

The `TokenizerInfo` binding provides a bridge for vocabulary management. The `TokenizerInfoObj` constructor handles complex conversions like `ArrayAnyToVectorString` to support both string and byte-based vocabulary elements [cpp/tvm_ffi/tvm_ffi.cc:47-62]().

- **Initialization**: `TokenizerInfo_Init` (called within the wrapper) handles the conversion of vocabulary types and stop token IDs [cpp/tvm_ffi/tvm_ffi.cc:150-157](), [cpp/tvm_ffi/python_methods.h:24-40]().
- **FFI Helpers**: `ArrayAnyToVectorString` iterates through `ffi::Array<ffi::Any>` to handle both `ffi::Bytes` and `ffi::String` types [cpp/tvm_ffi/tvm_ffi.cc:47-62]().

Sources: [cpp/tvm_ffi/tvm_ffi.cc:47-62](), [cpp/tvm_ffi/tvm_ffi.cc:150-157](), [cpp/tvm_ffi/python_methods.h:24-40]()

### Grammar and Compilation Binding

The `Grammar` and `CompiledGrammar` classes are bound with specific support for serialization and specialized construction:

- **Grammar Construction**: Supports construction from structural tags via `Grammar_FromStructuralTag` [cpp/tvm_ffi/python_methods.h:68](). It also handles named grammars for `Grammar.from_lark` by converting Python lists of names and values into `std::vector<NamedGrammar>` using `NamedGrammarsFromViews` [cpp/tvm_ffi/tvm_ffi.cc:177-199](), [python/xgrammar/grammar.py:16-36]().
- **Serialization**: Both classes implement `DeserializeJSON` methods in the FFI layer to restore objects from JSON strings while handling potential serialization errors [cpp/tvm_ffi/python_methods.h:68]().
- **CompiledGrammar**: Wraps the optimized representation and provides access to metadata such as `GetAllowEmptyRuleIds` [cpp/tvm_ffi/python_methods.h:68]().

Sources: [cpp/tvm_ffi/tvm_ffi.cc:177-199](), [cpp/tvm_ffi/python_methods.h:68](), [python/xgrammar/grammar.py:16-36]()

### Testing and Debugging Utilities

Several internal functions are exposed for testing purposes via `python/xgrammar/testing.py`, allowing Python to inspect internal C++ state:
- `_get_masked_tokens_from_bitmask`: Retrieves the list of rejected token IDs from a bitmask tensor using `Testing_DebugGetMaskedTokensFromBitmask` [python/xgrammar/testing.py:195-201](), [cpp/tvm_ffi/python_methods.h:31-64]().
- `_ebnf_to_grammar_no_normalization`: Creates a `Grammar` object without applying standard optimization passes [python/xgrammar/testing.py:111-127]().
- `_json_schema_to_ebnf`: Exposes the internal schema-to-EBNF converter to Python for verification [python/xgrammar/testing.py:19-81]().
- `_regex_to_ebnf`: Converts regex strings to EBNF for testing [python/xgrammar/testing.py:84-108]().

Sources: [cpp/tvm_ffi/python_methods.h:31-64](), [python/xgrammar/testing.py:19-81](), [python/xgrammar/testing.py:84-108](), [python/xgrammar/testing.py:111-127](), [python/xgrammar/testing.py:195-201]()

---

# Page: Serialization and Persistence

# Serialization and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/support/json_parse.h](cpp/support/json_parse.h)
- [cpp/support/json_serializer.h](cpp/support/json_serializer.h)
- [docs/using_xgrammar/serialization.md](docs/using_xgrammar/serialization.md)
- [tests/python/test_serialization.py](tests/python/test_serialization.py)

</details>



This page documents the serialization and deserialization architecture in XGrammar, which enables persistent storage, caching, and cross-process or cross-network transfer of `Grammar`, `TokenizerInfo`, and `CompiledGrammar` objects [docs/using_xgrammar/serialization.md:3-4](). This subsystem uses a reflection-based C++ JSON backend built on top of `picojson` [cpp/support/json_serializer.h:4-5](), avoiding repeated parsing and compilation overhead across runtime sessions.

---

## 1. Overview of Serializable Objects

XGrammar provides JSON serialization for core runtime objects. Each class implements `serialize_json()` to produce a portable JSON string and a static `deserialize_json()` to reconstruct the instance [docs/using_xgrammar/serialization.md:6-8]().

| Object | Purpose | Serialization Scope |
|--------|---------|-------------------|
| `Grammar` | Contains the abstract syntax tree (AST) and grammar rules | Full grammar structure, rules, and CSR-style expression data (`grammar_expr_data`, `grammar_expr_indptr`) [tests/python/test_serialization.py:61-78](). |
| `TokenizerInfo` | Metadata about the LLM tokenizer | Vocabulary, vocabulary type, special tokens, stop tokens, and trie structures [tests/python/test_serialization.py:155-161](). |
| `CompiledGrammar` | Precomputed data for efficient matching | Optimized finite state machines and token masks; references tokenizer metadata rather than bundling the full vocabulary [docs/using_xgrammar/serialization.md:69-74](). |

Sources: [tests/python/test_serialization.py:61-78](), [tests/python/test_serialization.py:155-161](), [cpp/support/json_serializer.h:77-92](), [docs/using_xgrammar/serialization.md:3-9]()

---

## 2. Versioning and Error Types

### Serialization Versioning
To guarantee binary and structural compatibility across library upgrades, every serialized JSON object incorporates a `__VERSION__` field managed by `SerializeVersion` [cpp/support/json_serializer.h:38-48](). The current active serialization version is `"v16"` [cpp/support/json_serializer.h:66](). During deserialization, `SerializeVersion::Check()` validates this field against the runtime version [cpp/support/json_serializer.h:51-54]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        JSONInput["RawJSONString"]
    end

    subgraph "Code_Entity_Space"
        SV["SerializeVersion::Check"]
        VerField["__VERSION__ Key"]
        CurrentVer["GetVersion() v16"]
        Err["DeserializeVersionError"]
        Pass["ProceedToDeserialization"]
    end

    JSONInput --> SV
    SV --> VerField
    VerField --> CurrentVer
    CurrentVer -- "Mismatch" --> Err
    CurrentVer -- "Match" --> Pass
```
**Diagram: Version validation check during deserialization**

Sources: [cpp/support/json_serializer.h:38-66](), [tests/python/test_serialization.py:52-54](), [docs/using_xgrammar/serialization.md:10-15]()

### Error Types
When parsing or validation fails, XGrammar raises specific exception types:

*   **`InvalidJSONError`**: Raised when the input string is syntactically invalid JSON [docs/using_xgrammar/serialization.md:22]().
*   **`DeserializeFormatError`**: Raised when the JSON structure does not match the expected schema for the target object type (e.g., missing required fields like `rules`) [cpp/support/json_serializer.h:137-143](), [docs/using_xgrammar/serialization.md:23]().
*   **`DeserializeVersionError`**: Raised when the `__VERSION__` field in the JSON string does not match `GetVersion()` [cpp/support/json_serializer.h:153-165](), [docs/using_xgrammar/serialization.md:24-25]().

Sources: [cpp/support/json_serializer.h:137-165](), [tests/python/test_serialization.py:106-116](), [docs/using_xgrammar/serialization.md:20-26]()

---

## 3. Grammar Serialization and CSR Layout

The `Grammar` class uses a Compressed Sparse Row (CSR) storage pattern for its grammar expressions to optimize memory layout. Serialization preserves this structure via `grammar_expr_data` and `grammar_expr_indptr` vectors [tests/python/test_serialization.py:67-72]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        EBNF["EBNFSpecification"]
    end

    subgraph "Code_Entity_Space"
        G["xgr.Grammar"]
        Impl["Grammar::Impl"]
        Data["grammar_expr_data"]
        Indptr["grammar_expr_indptr"]
        Ser["AutoSerializeJSON"]
        JSON["JSONString"]
        Deser["AutoDeserializeJSON"]

        EBNF -- "Grammar::from_ebnf" --> G
        G --> Impl
        Impl --> Data
        Impl --> Indptr
        G -- "serialize_json" --> Ser
        Ser --> JSON
        JSON -- "deserialize_json" --> Deser
        Deser --> G
    end
```
**Diagram: Data flow from EBNF specification through Grammar internals to JSON serialization**

Sources: [cpp/support/json_serializer.h:91-92](), [tests/python/test_serialization.py:61-78](), [docs/using_xgrammar/serialization.md:27-45]()

---

## 4. TokenizerInfo and CompiledGrammar Persistence

### Decoupled Serialization
A `CompiledGrammar` depends heavily on a specific `TokenizerInfo`. To avoid bloating storage, `CompiledGrammar` serialization excludes the raw vocabulary and instead stores tokenizer metadata [docs/using_xgrammar/serialization.md:67-72]().

When invoking `CompiledGrammar.deserialize_json()`, the caller must supply a corresponding `TokenizerInfo` instance [docs/using_xgrammar/serialization.md:72-74](). The deserializer cross-checks the provided tokenizer metadata against the stored metadata fields [docs/using_xgrammar/serialization.md:71-74]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant CG as "xgr.CompiledGrammar"
    participant TI as "xgr.TokenizerInfo"
    participant S as "AutoSerializeJSON"

    Note over User, S: "Serialization Phase"
    User->>CG: "serialize_json()"
    CG->>S: "AutoSerializeJSON(CompiledGrammar::Impl)"
    S-->>User: "JSON String (metadata + compiled FSM)"

    Note over User, S: "Deserialization Phase"
    User->>CG: "deserialize_json(json_str, tokenizer_info)"
    CG->>S: "AutoDeserializeJSON(CompiledGrammar::Impl)"
    S->>TI: "Validate tokenizer metadata compatibility"
    alt Metadata Mismatch
        TI-->>S: "Mismatch detected"
        S-->>User: "Raise DeserializeFormatError"
    else Metadata Match
        S-->>User: "Reconstructed CompiledGrammar"
    end
```
**Diagram: Decoupled deserialization workflow for CompiledGrammar**

Sources: [cpp/support/json_serializer.h:149-163](), [tests/python/test_serialization.py:37-43](), [docs/using_xgrammar/serialization.md:67-90]()

---

## 5. C++ Auto-Serialization Infrastructure & Depth-Guarded Parsing

XGrammar implements reflection-based JSON serialization in C++ to eliminate boilerplate [cpp/support/json_serializer.h:4-5]().

### Key Components
*   **`SerializeVersion`**: Handles version insertion (`Apply`) and verification (`Check`) [cpp/support/json_serializer.h:38-54]().
*   **`AutoSerializeJSON`**: Template function supporting STL types, PImpl structures, and reflection tables (`XGRAMMAR_MEMBER_TABLE` or `XGRAMMAR_MEMBER_ARRAY`) [cpp/support/json_serializer.h:78-93]().
*   **`AutoDeserializeJSON`**: Reconstructs C++ objects from parsed JSON values while running invariant validation methods (e.g., `Validate()`) [cpp/support/json_serializer.h:109-134]().
*   **`DepthGuardedParseContext`**: Wraps `picojson` parsing inside `ParseJSON` to enforce recursion depth bounds via `RecursionGuard`, preventing stack overflows on maliciously deep inputs [cpp/support/json_parse.h:24-83]().

Sources: [cpp/support/json_serializer.h:38-143](), [cpp/support/json_parse.h:24-116]()

---

## 6. Usage Patterns

### Caching Compiled Grammars to Disk
```python
import xgrammar as xgr
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-3.1-8B-Instruct")
grammar = xgr.Grammar.builtin_json_grammar()

# 1. Compile and Serialize
tokenizer_info = xgr.TokenizerInfo.from_huggingface(tokenizer)
compiler = xgr.GrammarCompiler(tokenizer_info)
compiled = compiler.compile_grammar(grammar)

with open("compiled_grammar.json", "w") as f:
    f.write(compiled.serialize_json())

# 2. Deserialize in a separate process or session
with open("compiled_grammar.json", "r") as f:
    loaded_compiled = xgr.CompiledGrammar.deserialize_json(f.read(), tokenizer_info)
```

Sources: [tests/python/test_serialization.py:37-43](), [docs/using_xgrammar/serialization.md:76-90]()

---

# Page: Error Handling and Result Types

# Error Handling and Result Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/config.cmake](cmake/config.cmake)
- [cpp/support/cpptrace.h](cpp/support/cpptrace.h)
- [cpp/support/dynamic_bitset.h](cpp/support/dynamic_bitset.h)
- [cpp/support/logging.h](cpp/support/logging.h)
- [cpp/support/recursion_guard.h](cpp/support/recursion_guard.h)
- [cpp/support/utils.h](cpp/support/utils.h)
- [docs/api/python/config.rst](docs/api/python/config.rst)
- [docs/api/python/exception.rst](docs/api/python/exception.rst)
- [include/xgrammar/exception.h](include/xgrammar/exception.h)
- [python/xgrammar/exception.py](python/xgrammar/exception.py)
- [scripts/run_coverage.sh](scripts/run_coverage.sh)
- [scripts/run_ctest.sh](scripts/run_ctest.sh)

</details>



This page documents XGrammar's error handling mechanisms, focusing on how errors are detected, reported, and propagated through the system. XGrammar uses a combination of a robust logging infrastructure, functional `Result<T, E>` types, recursion guards to prevent stack overflows, stack trace integration via `cpptrace`, and specialized exception types for Python/C++ interoperability.

---

## Result Types and Functional Error Propagation

To handle non-fatal errors explicitly without resorting to exceptions in performance-critical parsing pathways, XGrammar provides a custom `Result` type implementation in `cpp/support/utils.h` [cpp/support/utils.h:124-217](). Modeled after Rust's `Result<T, E>`, it represents either a success value (`Ok`) or an error (`Err`).

### Core Components of the Result Library

* `PartialResult<T, IsOk>`: A helper helper template that stores either a success or error value prior to final `Result` construction [cpp/support/utils.h:130-135]().
* `ResultOk(...)`: Helper functions returning a `PartialResult` indicating success, supporting both variadic construction and universal references [cpp/support/utils.h:138-169]().
* `ResultErr(...)`: Helper functions returning a `PartialResult` indicating an error condition, defaulting to `std::runtime_error` or custom error types [cpp/support/utils.h:172-212]().

**Diagram: Result Flow and Functional Propagation**
```mermaid
graph TB
    subgraph "ExecutionSpace[Parser / Converter Logic]"
        ["ParseExpression(cpp/support/utils.h)"]
        ["ResultOk(ParsedNode)"]
        ["ResultErr(std::runtime_error)"]
    end
    
    subgraph "ResultSpace[xgrammar::Result]"
        ["PartialResult<T, true>"]
        ["PartialResult<E, false>"]
    end
    
    ["ParseExpression(cpp/support/utils.h)"] --> ["ResultOk(ParsedNode)"]
    ["ParseExpression(cpp/support/utils.h)"] --> ["ResultErr(std::runtime_error)"]
    ["ResultOk(ParsedNode)"] --> ["PartialResult<T, true>"]
    ["ResultErr(std::runtime_error)"] --> ["PartialResult<E, false>"]
```

**Sources:** [cpp/support/utils.h:124-217]()

---

## Logging Infrastructure and Fatal Errors

XGrammar provides a custom logging library in `cpp/support/logging.h` that supports different levels: `INFO`, `DEBUG`, `WARNING`, and `FATAL` [cpp/support/logging.h:191-194]().

### XGRAMMAR_LOG Macros and Check Utilities

| Macro / Class | Role & Behavior |
|-------|-----------------|
| `XGRAMMAR_LOG(INFO)` | Logs informational messages to `std::cerr` with a local timestamp [cpp/support/logging.h:174-182, 196](). |
| `XGRAMMAR_LOG(DEBUG)` | Logs debug-level diagnostic output [cpp/support/logging.h:197](). |
| `XGRAMMAR_LOG(WARNING)` | Logs warning conditions [cpp/support/logging.h:198](). |
| `XGRAMMAR_LOG(FATAL)` | Accumulates message in a thread-local `LogFatal` entry and throws `LogFatalError` upon destruction [cpp/support/logging.h:135-168, 199](). |
| `XGRAMMAR_CHECK(x)` | Evaluates condition `x`; if false, logs a fatal error detailing the failed condition [cpp/support/logging.h:211-212](). |
| `XGRAMMAR_ICHECK(x)` | Internal invariant check [cpp/support/logging.h:218-219](). |
| `XGRAMMAR_DCHECK(x)` | Debug-only check; active only when internal checks are enabled [cpp/support/logging.h:225-228](), [CMakeLists.txt:144-148](). |

### Fatal Error Implementation and `LogFatalError`
The `LogFatal` class is engineered as an empty class to minimize stack consumption, utilizing thread-local storage via an internal `Entry` struct [cpp/support/logging.h:132-135, 167](). When a fatal error occurs, it instantiates `LogFatalError` (inheriting from `std::runtime_error`), which captures:
* The source file path and line number [cpp/support/logging.h:41-46, 54-59]().
* A formatted local time string [cpp/support/logging.h:48-52]().
* The complete error string via `what()` [cpp/support/logging.h:61]().

**Sources:** [cpp/support/logging.h:32-228](), [CMakeLists.txt:144-148]()

---

## Stack Trace Integration with `cpptrace`

When debugging or building with trace support enabled, XGrammar integrates the `cpptrace` library (housed in `3rdparty/cpptrace`) to capture full backtraces upon encountering fatal errors or when explicitly requested [cpp/support/cpptrace.h:11-37](), [CMakeLists.txt:85-91]().

### Configuration and Interface
* Build Option: Controlled by `-DXGRAMMAR_ENABLE_CPPTRACE=ON` in CMake [CMakeLists.txt:19-21]().
* `xgrammar::PrintTrace()`: Generates and prints the current stack trace to standard error [cpp/support/cpptrace.h:24]().
* `xgrammar::GetTraceString()`: Returns the stack trace as a formatted `std::string` [cpp/support/cpptrace.h:25]().

**Sources:** [cpp/support/cpptrace.h:11-37](), [CMakeLists.txt:19-21, 85-91]()

---

## Recursion Guard and Stack Protection

To protect recursive grammar parsing and FSM traversal algorithms against stack overflow, XGrammar provides the `RecursionGuard` class in `cpp/support/recursion_guard.h` [cpp/support/recursion_guard.h:26-124]().

### Key Mechanisms
* RAII Tracking: `RecursionGuard` increments the depth counter on construction and decrements it via `SubtractRecursionDepth` upon destruction [cpp/support/recursion_guard.h:33-37, 49-51]().
* Atomic Limits: Uses thread-safe atomic operations to check and enforce `max_recursion_depth_`, governed by the `XGRAMMAR_MAX_RECURSION_DEPTH` environment variable [cpp/support/recursion_guard.h:57-70, 107-112]().
* Configurable Limits: Defaults to a maximum depth of `10000`, with an upper bound of `1000000` (`kMaxReasonableDepth`) [cpp/support/recursion_guard.h:117-122]().

**Diagram: RecursionGuard Execution Flow**
```mermaid
graph TB
    subgraph "ExecutionSpace[Recursive Parser / Builder]"
        ["EnterFunction(cpp/support/recursion_guard.h)"]
        ["RecursionGuard(int* current_recursion_depth)"]
        ["AddRecursionDepth(...)"]
    end
    
    subgraph "ValidationSpace[Depth Check]"
        ["current_depth > max_recursion_depth_"]
        ["Throw std::runtime_error"]
        ["Continue Execution"]
    end
    
    ["EnterFunction(cpp/support/recursion_guard.h)"] --> ["RecursionGuard(int* current_recursion_depth)"]
    ["RecursionGuard(int* current_recursion_depth)"] --> ["AddRecursionDepth(...)"]
    ["AddRecursionDepth(...)"] --> ["current_depth > max_recursion_depth_"]
    ["current_depth > max_recursion_depth_"] -- "Yes" --> ["Throw std::runtime_error"]
    ["current_depth > max_recursion_depth_"] -- "No" --> ["Continue Execution"]
```

**Sources:** [cpp/support/recursion_guard.h:26-124]()

---

## Specialized Exceptions and Python Integration

XGrammar defines specialized C++ exceptions in `include/xgrammar/exception.h` and maps them cleanly into Python-side exceptions through the TVM FFI binding layer (`tvm_ffi`) [python/xgrammar/exception.py:1-25]().

### Exception Mapping Table

| C++ Exception Category | Python Exception Class (`python/xgrammar/exception.py`) |
|------------------------|---------------------------------------------------------|
| `DeserializeFormatError` | `xgrammar.exception.DeserializeFormatError` [python/xgrammar/exception.py:6-7, 22]() |
| `DeserializeVersionError` | `xgrammar.exception.DeserializeVersionError` [python/xgrammar/exception.py:10-11, 23]() |
| `InvalidStructuralTagError` | `xgrammar.exception.InvalidStructuralTagError` [python/xgrammar/exception.py:14-15, 24]() |
| `InvalidJSONError` | `xgrammar.exception.InvalidJSONError` [python/xgrammar/exception.py:18-19, 25]() |

**Diagram: Error Propagation from C++ Core to Python**
```mermaid
graph TB
    subgraph "ErrorDetection[C++ Core]"
        ["XGRAMMAR_CHECK / XGRAMMAR_ICHECK"]
        ["XGRAMMAR_LOG(FATAL)"]
        ["LogFatalError(cpp/support/logging.h)"]
    end
    
    subgraph "FFIBridge[TVM FFI Layer]"
        ["tvm_ffi::register_error"]
    end
    
    subgraph "PythonUserSpace[python/xgrammar/exception.py]"
        ["DeserializeFormatError"]
        ["DeserializeVersionError"]
        ["InvalidStructuralTagError"]
        ["InvalidJSONError"]
    end
    
    ["XGRAMMAR_CHECK / XGRAMMAR_ICHECK"] --> ["XGRAMMAR_LOG(FATAL)"]
    ["XGRAMMAR_LOG(FATAL)"] --> ["LogFatalError(cpp/support/logging.h)"]
    ["LogFatalError(cpp/support/logging.h)"] --> ["tvm_ffi::register_error"]
    ["tvm_ffi::register_error"] --> ["DeserializeFormatError"]
    ["tvm_ffi::register_error"] --> ["DeserializeVersionError"]
    ["tvm_ffi::register_error"] --> ["InvalidStructuralTagError"]
    ["tvm_ffi::register_error"] --> ["InvalidJSONError"]
```

**Sources:** [cpp/support/logging.h:32-68](), [python/xgrammar/exception.py:1-25](), [docs/api/python/exception.rst:1-9]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/tvm_ffi/CMakeLists.txt](cpp/tvm_ffi/CMakeLists.txt)

</details>



This guide provides essential information for developers contributing to or extending XGrammar. It covers the development environment setup, build system configuration, testing practices, code quality standards, and contribution workflows. The focus is on the practical aspects of working with the codebase, including both C++ and Python components.

For detailed API documentation, see [Python API Reference](#3). For C++ implementation details, see [C++ Implementation Details](#11). For system architecture overview, see [System Architecture](#10).

## Development Environment Overview

The XGrammar project uses a hybrid Python-C++ architecture with a build system that orchestrates both ecosystems. The development workflow involves editing source code, building the project, running tests, and ensuring code quality through automated checks.

### Development Workflow Diagram

The following diagram maps the high-level development process to specific code entities and configurations.

Title: Development Workflow and Entity Mapping
```mermaid
graph TB
    Developer["Developer"] --> CPPSrc["C++ Source<br/>cpp/*.cc<br/>include/xgrammar/*.h"]
    Developer --> PySrc["Python Source<br/>python/xgrammar/*.py"]
    Developer --> Tests["Tests<br/>tests/*.py<br/>tests/cpp/*.cc"]
    
    subgraph BuildConfiguration["Build Configuration"]
        PyProject["pyproject.toml"]
        CMakeLists["CMakeLists.txt"]
        ConfigCMake["cmake/config.cmake"]
    end
    
    subgraph BuildProcess["Build Process"]
        ScikitBuild["scikit-build-core"]
        CMakeBuild["CMake Build"]
        TVMFFI["apache-tvm-ffi"]
        WheelBuild["Wheel Creation"]
    end
    
    subgraph QualityChecks["Quality Checks"]
        PreCommitRun["pre-commit run"]
        PyTest["pytest"]
        CppTest["ctest"]
        RuffCheck["ruff check"]
    end
    
    subgraph Distribution["Distribution"]
        LocalInstall["pip install -e ."]
        CIBuildWheel["cibuildwheel"]
    end
    
    PyProject --> ScikitBuild
    CMakeLists --> CMakeBuild
    ConfigCMake --> CMakeLists
    
    CPPSrc --> CMakeBuild
    PySrc --> WheelBuild
    CMakeBuild --> TVMFFI
    TVMFFI --> WheelBuild
    
    ScikitBuild --> CMakeBuild
    ScikitBuild --> WheelBuild
    
    WheelBuild --> LocalInstall
    WheelBuild --> CIBuildWheel
    
    Tests --> PyTest
    Tests --> CppTest
    
    PreCommitRun --> PyTest
    RuffCheck --> PyTest
    PyTest --> CIBuildWheel
```

Sources: [CONTRIBUTING.md:1-20](), [cpp/tvm_ffi/CMakeLists.txt:1-53]()

## Quick Setup for Developers

### Prerequisites

The following tools and dependencies are required for development:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | >=3.8, <4 | Runtime and bindings |
| CMake | >=3.18 | C++ build system [cpp/tvm_ffi/CMakeLists.txt:1-53]() |
| C++ Compiler | C++17 support | Compile core library |
| scikit-build-core | >=0.10.0 | Python build backend |
| apache-tvm-ffi | >=0.1.10 | Python-C++ FFI layer [cpp/tvm_ffi/CMakeLists.txt:1-18]() |

Sources: [cpp/tvm_ffi/CMakeLists.txt:1-53](), [CONTRIBUTING.md:1-20]()

### Development Installation

For local development with editable installation:

```bash
# Clone repository
git clone --recursive https://github.com/mlc-ai/xgrammar.git
cd xgrammar

# Install in editable mode with test dependencies
pip install -e ".[test]"
```

The editable install is configured to rebuild the C++ extension automatically when source files change using `scikit-build-core`.

Sources: [CONTRIBUTING.md:1-20]()

### Directory Structure

The project structure separates high-level Python logic from performance-critical C++ core:

- **`cpp/`**: C++ source code implementation [cpp/CMakeLists.txt:1-2]() and bindings [cpp/tvm_ffi/CMakeLists.txt:1-53]().
- **`include/xgrammar/`**: Public C++ header files.
- **`python/xgrammar/`**: Python package source.
- **`tests/`**: Test suites for both Python and C++.
- **`3rdparty/`**: Third-party dependencies like `picojson`, `dlpack`, and `googletest`.

Sources: [cpp/CMakeLists.txt:1-2](), [cpp/tvm_ffi/CMakeLists.txt:1-53]()

---

## Child Pages & Core Sub-Topics

For detailed instructions and in-depth exploration of each development domain, please refer to the following child pages:

### 12.1. Build System and Configuration
Covered in detail on the child page: **Build System and Configuration**.
- CMake-based build system structure (`CMakeLists.txt`, `cpp/tvm_ffi/CMakeLists.txt`).
- Build options, `scikit-build-core` integration, and target outputs [cpp/tvm_ffi/CMakeLists.txt:38-44]().
- Swift Package/module map and web builds.

Sources: [cpp/CMakeLists.txt:1-2](), [cpp/tvm_ffi/CMakeLists.txt:1-53]()

### 12.2. Project Dependencies
Covered in detail on the child page: **Project Dependencies**.
- Core Python dependencies, platform-specific libraries, and build dependencies.
- Third-party C++ libraries in `3rdparty/` (such as `dlpack`, `picojson`, and `googletest`).

Sources: [cpp/tvm_ffi/CMakeLists.txt:1-53]()

### 12.3. Testing Framework and Practices
Covered in detail on the child page: **Testing Framework and Practices**.
- Testing infrastructure using `pytest`, `tests/python`, and `tests/cpp`.
- GoogleTest and CTest integration, conftest fixtures, HuggingFace token requirements, and coverage scripts.

Sources: [CONTRIBUTING.md:1-20]()

### 12.4. Code Quality and Pre-commit Hooks
Covered in detail on the child page: **Code Quality and Pre-commit Hooks**.
- Pre-commit configuration for formatters (`black`, `isort`, `clang-format`, etc.) and linters (`ruff`).
- Lint scripts, installation, and usage instructions (`pre-commit install`, `pre-commit run -a`) [CONTRIBUTING.md:11-16]().

Sources: [CONTRIBUTING.md:11-16]()

### 12.5. Continuous Integration and Benchmarks
Covered in detail on the child page: **Continuous Integration and Benchmarks**.
- GitHub Actions workflows for automated test execution and package verification.
- Performance regression tracking using the `examples/benchmark` suite.

Sources: [CONTRIBUTING.md:58-69]()

### 12.6. Release Process and Versioning
Covered in detail on the child page: **Release Process and Versioning**.
- Version management conventions and release automation scripts (`release_new_version.sh`).
- PyPI and conda-forge publishing pipelines via `cibuildwheel`.

Sources: [CONTRIBUTING.md:1-20]()

### 12.7. Contributing Guidelines
Covered in detail on the child page: **Contributing Guidelines**.
- Developer onboarding, coding standards, and PR naming conventions (`<type>: <brief description>`) [CONTRIBUTING.md:20-40]().
- Review requirements, community committer responsibilities, `CODEOWNERS` routing, and issue templates [CONTRIBUTING.md:49-72](), [CODEOWNERS:1-22]().

Sources: [CONTRIBUTING.md:1-72](), [CODEOWNERS:1-22]()

### 12.8. Documentation and Website
Covered in detail on the child page: **Documentation and Website**.
- Sphinx documentation setup under `docs/` and Jekyll landing page under `site/`.
- Deployment scripts and documentation build workflows.

Sources: [CODEOWNERS:1-22]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Package.swift](Package.swift)
- [README.md](README.md)
- [cmake/config.cmake](cmake/config.cmake)
- [cpp/support/dynamic_bitset.h](cpp/support/dynamic_bitset.h)
- [cpp/support/logging.h](cpp/support/logging.h)
- [cpp/support/utils.h](cpp/support/utils.h)
- [include/module.modulemap](include/module.modulemap)
- [scripts/run_coverage.sh](scripts/run_coverage.sh)
- [web/README.md](web/README.md)
- [web/config.cmake](web/config.cmake)

</details>



## Purpose and Scope

This document explains the build system and configuration for XGrammar, covering the integration of `scikit-build-core` with CMake for building the Python package with native C++ extensions. Topics include Python package configuration, CMake build options and targets, compilation flags, Swift Package Manager integration, WebAssembly builds via Emscripten, and debugging tools.

For information about project dependencies, see [Project Dependencies](#12.2).

---

## Build System Architecture

XGrammar uses a modern Python build system based on `scikit-build-core`, which orchestrates CMake to compile C++ code into a native extension module.

### Build Pipeline Overview

The following diagram illustrates the flow from a user invocation (like `pip install`) to the final installed package.

Title: XGrammar Build and Installation Flow
```mermaid
flowchart TD
    User["User invokes:<br/>pip install .<br/>python -m build"]
    
    Pyproject["pyproject.toml<br/>[build-system]<br/>requires=['scikit-build-core>=0.10.0',<br/>'apache-tvm-ffi>=0.1.10']"]
    
    SkBuild["scikit_build_core.build<br/>Backend Process"]
    
    CMakeInvoke["Execute CMake<br/>PROJECT_SOURCE_DIR/CMakeLists.txt"]
    
    Config["Configuration Discovery<br/>1. CMAKE_BINARY_DIR/config.cmake<br/>2. PROJECT_SOURCE_DIR/config.cmake<br/>3. cmake/config.cmake"]
    
    GlobSources["GLOB_RECURSE cpp/*.cc<br/>Filter out cpp/tvm_ffi/.*\\.cc<br/>→ XGRAMMAR_SOURCES_PATH"]
    
    LibXGrammar["add_library(xgrammar STATIC)<br/>Sources: XGRAMMAR_SOURCES_PATH<br/>Includes: include/, 3rdparty/"]
    
    TVMFFI["add_subdirectory(cpp/tvm_ffi)<br/>→ xgrammar_bindings target<br/>Links to: python_methods, tvm_ffi::shared"]
    
    WheelPkg["wheel.packages=['python/xgrammar']<br/>wheel.install-dir='xgrammar'<br/>+ xgrammar_bindings.so/.pyd"]
    
    Install["Install to site-packages/<br/>xgrammar/"]
    
    User --> Pyproject
    Pyproject --> SkBuild
    SkBuild --> CMakeInvoke
    CMakeInvoke --> Config
    Config --> GlobSources
    GlobSources --> LibXGrammar
    LibXGrammar --> TVMFFI
    TVMFFI --> WheelPkg
    WheelPkg --> Install
```

**Sources:** [CMakeLists.txt:1-115]()

---

## CMake Configuration

### Configuration File Discovery

CMake searches for optional configuration files in this order:
1. `${CMAKE_BINARY_DIR}/config.cmake` [CMakeLists.txt:4-6]()
2. `${PROJECT_SOURCE_DIR}/config.cmake` [CMakeLists.txt:7-9]()
3. `${PROJECT_SOURCE_DIR}/cmake/config.cmake` [CMakeLists.txt:10-12]()

If no file is found, it uses default values [CMakeLists.txt:13-15](). The default `cmake/config.cmake` sets `CMAKE_BUILD_TYPE` to `RelWithDebInfo` if not already specified, and configures various `XGRAMMAR_BUILD_*` and `XGRAMMAR_ENABLE_*` options [cmake/config.cmake:1-11]().

**Sources:** [CMakeLists.txt:4-15](), [cmake/config.cmake:1-11]()

### Build Options

| CMake Option | Default | Description |
|--------------|---------|-------------|
| `XGRAMMAR_BUILD_PYTHON_BINDINGS` | `ON` | Build the TVM-FFI extension module [CMakeLists.txt:17]() |
| `XGRAMMAR_BUILD_CXX_TESTS` | `OFF` | Build C++ tests using GoogleTest [CMakeLists.txt:18]() |
| `XGRAMMAR_ENABLE_CPPTRACE` | `OFF` | Enable C++ stack traces (Linux only) [CMakeLists.txt:19-21]() |
| `XGRAMMAR_ENABLE_COVERAGE` | `OFF` | Enable code coverage with gcov [CMakeLists.txt:22]() |
| `XGRAMMAR_ENABLE_INTERNAL_CHECK` | `OFF` | Enable internal assertions [CMakeLists.txt:23]() |

**Sources:** [CMakeLists.txt:17-23](), [cmake/config.cmake:7-11]()

### Compilation Flags

The build system applies architecture-specific flags:
- **RISC-V 64-bit**: Disables LTO to prevent linker errors [CMakeLists.txt:54-58]().
- **PowerPC 64-bit LE**: Downgrades `-Wfree-nonheap-object` to a warning [CMakeLists.txt:59-65]().
- **General**: Uses `-O3` for non-debug builds [CMakeLists.txt:51-53]() and `-flto=auto` for link-time optimization on supported platforms [CMakeLists.txt:67-69]().
- **Standard**: C++17 is required and position-independent code is enabled [CMakeLists.txt:30-32]().

**Sources:** [CMakeLists.txt:30-32](), [CMakeLists.txt:48-71]()

---

## Build Targets and Data Flow

The build system produces a static library and optionally a shared binding module and test executable.

### Code Entity Association

The following diagram maps high-level system components to their respective CMake targets and source files.

Title: Association between System Components and Code Entities
```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        CoreLib["Core C++ Library"]
        FFIBindings["Python Bindings Layer"]
        Tests["C++ Unit Tests"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        target_xgrammar["add_library(xgrammar STATIC)"]
        target_bindings["add_subdirectory(cpp/tvm_ffi)"]
        target_test["add_executable(xgrammar_test)"]
        
        sources_core["cpp/*.cc (excluding tvm_ffi)"]
        sources_ffi["cpp/tvm_ffi/*.cc"]
        sources_test["tests/cpp/*.cc"]
    end

    CoreLib --- target_xgrammar
    FFIBindings --- target_bindings
    Tests --- target_test
    
    target_xgrammar --> sources_core
    target_bindings --> sources_ffi
    target_test --> sources_test
    
    target_bindings -.-> target_xgrammar
    target_test -.-> target_xgrammar
```

**Sources:** [CMakeLists.txt:77-80](), [CMakeLists.txt:113-115](), [CMakeLists.txt:120-125]()

### xgrammar Static Library
The primary library `xgrammar` is built from recursive sources in `cpp/`, excluding the FFI binding files located in `cpp/tvm_ffi/` [CMakeLists.txt:77-80](). It includes `3rdparty/picojson` and `3rdparty/dlpack` as system includes [CMakeLists.txt:73-75](). When not building Python wheels (`SKBUILD` is not defined), the static library and public headers are installed for C++ users [CMakeLists.txt:96-111]().

**Sources:** [CMakeLists.txt:73-83](), [CMakeLists.txt:96-111]()

### Python Bindings (TVM-FFI)
When `XGRAMMAR_BUILD_PYTHON_BINDINGS` is enabled, CMake enters the `cpp/` subdirectory to build the FFI bridge [CMakeLists.txt:113-115]().

**Sources:** [CMakeLists.txt:113-115]()

---

## Swift Package and Module Map

XGrammar provides Swift Package Manager support via `Package.swift`, allowing Swift projects to directly import the C++ source without a separate CMake build step [Package.swift:1-59]().

### Swift Package Structure
- **Product**: Defines an `XGrammar` library product [Package.swift:17-19]().
- **Platforms**: Supports macOS 14.0+ and iOS 17.0+ [Package.swift:16]().
- **Excluded Paths**: Excludes configuration files, test suites, web bindings, and python-specific directories (`cpp/tvm_ffi`) [Package.swift:24-47]().
- **C++ Settings**: Adds header search paths for `cpp`, `3rdparty/dlpack/include`, and `3rdparty/picojson`, alongside C++17 language standard settings [Package.swift:49-58]().

### Module Map
A `module.modulemap` file is provided in `include/` to define the `XGrammar` module, exposing `xgrammar/xgrammar.h` as the umbrella header [include/module.modulemap:1-4]().

**Sources:** [Package.swift:1-59](), [include/module.modulemap:1-4]()

---

## Web Build and Emscripten

The `web/` directory contains source code and Emscripten configurations for compiling XGrammar to JavaScript/TypeScript via WebAssembly [web/README.md:1-3]().

### Web Build Workflow
1. Install and source Emscripten (`emsdk_env.sh`) [web/README.md:6-8]().
2. Configure CMake by copying `web/config.cmake` to `cmake/config.cmake` [web/config.cmake:1-3](), setting `XGRAMMAR_BUILD_PYTHON_BINDINGS` and `XGRAMMAR_BUILD_CXX_TESTS` to `OFF`.
3. Run `npm install` and `npm run build` to generate the WASM artifacts [web/README.md:17-18]().

**Sources:** [web/README.md:1-33](), [web/config.cmake:1-3]()

---

## Debugging and Quality Tools

### C++ Stack Traces
If `XGRAMMAR_ENABLE_CPPTRACE` is enabled, the build system pulls in the `3rdparty/cpptrace` submodule [CMakeLists.txt:85-87](), enabling enhanced error reporting in the C++ core [CMakeLists.txt:19-21]().

**Sources:** [CMakeLists.txt:19-21](), [CMakeLists.txt:85-91]()

### Logging and Checks
XGrammar provides several logging and assertion macros in `cpp/support/logging.h`:
- `XGRAMMAR_LOG(level)`: For `INFO`, `DEBUG`, `WARNING`, and `FATAL` logging [cpp/support/logging.h:191-205]().
- `XGRAMMAR_CHECK(condition)`: For validating user inputs [cpp/support/logging.h:211-213]().
- `LogFatalError`: Specialized exception containing backtrace information [cpp/support/logging.h:32-68]().

**Sources:** [cpp/support/logging.h:32-68](), [cpp/support/logging.h:191-205](), [cpp/support/logging.h:211-213]()

### Coverage Workflow
When `XGRAMMAR_ENABLE_COVERAGE` is `ON`, the system adds coverage flags and links against `gcov` [CMakeLists.txt:131-142](). The `scripts/run_coverage.sh` script automates this process [scripts/run_coverage.sh:1-11]().

**Sources:** [CMakeLists.txt:131-142](), [scripts/run_coverage.sh:1-11]()

---

# Page: Project Dependencies

# Project Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build_and_release.yaml](.github/workflows/build_and_release.yaml)
- [.github/workflows/routine_unit_test.yaml](.github/workflows/routine_unit_test.yaml)
- [.github/workflows/tmate.yaml](.github/workflows/tmate.yaml)
- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [.gitmodules](.gitmodules)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [cpp/support/cpptrace.h](cpp/support/cpptrace.h)
- [pyproject.toml](pyproject.toml)
- [scripts/build-environment.yaml](scripts/build-environment.yaml)

</details>



This page documents all third-party dependencies required by XGrammar, including Python runtime dependencies, build system requirements, C++ third-party libraries, and platform-specific considerations. For information about the build system configuration itself, see [12.1 Build System and Configuration]().

## Overview

XGrammar has a multi-layered dependency structure comprising Python runtime dependencies, build-time orchestrators, vendored or submodule-managed C++ third-party libraries, and optional packages for hardware acceleration and testing. All core and optional Python dependencies are defined in `pyproject.toml` [pyproject.toml:17-53]().

Sources: [pyproject.toml:1-53]()

## Python Runtime Dependencies

### Core Dependencies

The following packages are required for all XGrammar Python runtime installations:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `apache-tvm-ffi` | `>=0.1.10` | High-performance Python/C++ FFI bridge [pyproject.toml:18]() |
| `pydantic` | (no constraint) | JSON schema parsing and validation [pyproject.toml:19]() |
| `torch` | `>=1.10.0` | Tensor operations and DLTensor interface [pyproject.toml:20]() |
| `transformers` | `>=4.38.0` | Tokenizer integration [pyproject.toml:27](). Specific version considerations for v5 and tokenizer compatibility are managed via resolver logic [pyproject.toml:22-26]() |
| `numpy` | (no constraint) | Array operations and buffer management [pyproject.toml:29]() |
| `typing-extensions`| `>=4.9.0` | Advanced type hints for Python compatibility [pyproject.toml:30]() |
| `triton` | (no constraint) | GPU kernel compilation (Linux x86_64 only) [pyproject.toml:28]() |

**Platform-Specific Note:** The `triton` dependency is conditionally included only on Linux x86_64 systems via the environment marker `platform_system == 'Linux' and platform_machine == 'x86_64'` [pyproject.toml:28]().

**Python Version Requirement:** XGrammar requires Python `>=3.8, <4` [pyproject.toml:16]().

Sources: [pyproject.toml:16-31]()

### Optional Test Dependencies

The `test` extra includes additional packages required for running the test suite and validating integrations:

```bash
pip install "xgrammar[test]"
```

| Package | Purpose |
|---------|---------|
| `cohere_melody` | Source of truth for Cohere tool-call alignment (Python >= 3.10) [pyproject.toml:39-40]() |
| `huggingface-hub[cli]` | Model and tokenizer downloading [pyproject.toml:41]() |
| `protobuf` | Protocol buffer serialization for tokenizers [pyproject.toml:42]() |
| `pytest` | Test framework [pyproject.toml:43]() |
| `sentencepiece` | SentencePiece tokenizer support (version constrained for Python compatibility) [pyproject.toml:44-49]() |
| `tiktoken` | OpenAI tokenizer support [pyproject.toml:50]() |

Sources: [pyproject.toml:37-51]()

### Optional Metal Dependencies

The `metal` extra enables Apple Silicon GPU acceleration and MLX-based LLM support:

```bash
pip install "xgrammar[metal]"
```

| Package | Platform Constraint | Purpose |
|---------|---------------------|---------|
| `mlx-lm` | macOS arm64 only | MLX framework integration for Apple Silicon [pyproject.toml:52]() |

Sources: [pyproject.toml:52]()

## Build System Dependencies

### Python Build Backend

XGrammar uses `scikit-build-core` as its PEP 517 build backend to coordinate CMake-based C++ compilation. It also requires `apache-tvm-ffi` at build time to configure the FFI bindings [pyproject.toml:54-56]().

```toml
[build-system]
requires = ["scikit-build-core>=0.10.0", "apache-tvm-ffi>=0.1.10"]
build-backend = "scikit_build_core.build"
```

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `scikit-build-core` | `>=0.10.0` | CMake-based Python build backend [pyproject.toml:55]() |
| `apache-tvm-ffi` | `>=0.1.10` | C++/Python FFI bridge and build requirement [pyproject.toml:55]() |

Sources: [pyproject.toml:54-56]()

### Build Configuration

The build process is configured via `pyproject.toml` and CMake. For wheels, XGrammar is built in `Release` mode to minimize binary size [pyproject.toml:71](). Source distributions include all necessary C++ source files, headers, and `3rdparty/` libraries [pyproject.toml:81-107]().

Sources: [pyproject.toml:58-107]()

## C++ Third-Party Libraries

### Vendored and Submodule Dependencies

XGrammar manages several third-party libraries as git submodules in the `3rdparty/` directory to ensure portability and high performance.

Title: C++ Library Integration
```mermaid
graph TB
    subgraph "Third_Party_Space"
        DLP["3rdparty/dlpack"]
        CPPT["3rdparty/cpptrace"]
        GTE["3rdparty/googletest"]
    end
    
    subgraph "XGrammar_Code_Space"
        XG_LIB["xgrammar_core"]
        XG_TEST["tests/cpp/xgrammar_test"]
        TRACE_WRAP["cpp/support/cpptrace.h"]
    end
    
    DLP --> XG_LIB
    CPPT --> TRACE_WRAP
    XG_LIB --> XG_TEST
    GTE --> XG_TEST
```

Sources: [.gitmodules:1-9](), [cpp/support/cpptrace.h:1-13]()

### dlpack

**Purpose:** In-memory tensor structure standard for zero-copy tensor exchange between different frameworks (e.g., PyTorch and XGrammar).

**Location:** `3rdparty/dlpack` [.gitmodules:1-3]().

Sources: [.gitmodules:1-3]()

### picojson

**Purpose:** Header-only JSON serialization/deserialization library used across core C++ components for parsing and data persistence.

Sources: [pyproject.toml:97]()

### cpptrace

**Purpose:** C++ stack trace library for debugging and error reporting.

**Location:** `3rdparty/cpptrace` [.gitmodules:7-9]().

**Conditional Compilation:** Enabled when `XGRAMMAR_ENABLE_CPPTRACE` is set to `1` [cpp/support/cpptrace.h:11](). This feature takes effect on Linux and `RelWithDebugInfo` or `Debug` builds [cpp/support/cpptrace.h:4-6](). The header encapsulates this dependency, providing `PrintTrace()` and `GetTraceString()` functions [cpp/support/cpptrace.h:24-25]().

Sources: [.gitmodules:7-9](), [cpp/support/cpptrace.h:1-38]()

### googletest

**Purpose:** Google's C++ testing framework.

**Location:** `3rdparty/googletest` [.gitmodules:4-6]().

**Usage:** Used for executing C++ unit tests when `XGRAMMAR_BUILD_CXX_TESTS` is enabled.

Sources: [.gitmodules:4-6]()

## Platform-Specific Dependencies

### Dependency Matrix by Platform

Title: Platform Specific Stack
```mermaid
graph LR
    subgraph "Natural_Language_Platforms"
        LNX["Linux_x86_64_aarch64"]
        MAC["macOS_arm64_x86_64"]
        WIN["Windows_AMD64_ARM64"]
    end

    subgraph "Code_Entity_Dependencies"
        TRITON["triton"]
        MLX["mlx-lm"]
        TVM["apache-tvm-ffi"]
        AUDIT["auditwheel"]
        DELOC["delocate-wheel"]
        DELVE["delvewheel"]
    end

    LNX --> TRITON
    LNX --> TVM
    LNX --> AUDIT
    MAC --> MLX
    MAC --> TVM
    MAC --> DELOC
    WIN --> TVM
    WIN --> DELVE
```

| Platform | Triton | MLX-LM | Repair Tool |
|----------|--------|--------|-------------|
| Linux | ✓ (x86_64 only) [pyproject.toml:28]() | ✗ | `auditwheel` [pyproject.toml:169]() |
| macOS | ✗ | ✓ (arm64 only) [pyproject.toml:52]() | `delocate-wheel` [pyproject.toml:177]() |
| Windows | ✗ | ✗ | `delvewheel` [pyproject.toml:181-183]() |

**Exclusion Logic:**
- PyPy builds are skipped due to compatibility issues [pyproject.toml:155-161]().
- `musllinux` builds are explicitly excluded [pyproject.toml:159]().
- Specific macOS x86_64 configurations are skipped for newer Python versions due to PyTorch distribution availability [pyproject.toml:153-160]().

Sources: [pyproject.toml:28](), [pyproject.toml:52](), [pyproject.toml:150-183]()

## Developer and Quality Tools

XGrammar uses several tools to maintain code quality, managed through `pre-commit` hooks and CI workflows.

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Python code formatting | [pyproject.toml:138-142](), [.pre-commit-config.yaml:42-45]() |
| `isort` | Python import sorting | [pyproject.toml:143-148](), [.pre-commit-config.yaml:47-50]() |
| `ruff` | Python linting | [pyproject.toml:123-136]() |
| `clang-format`| C++/CUDA formatting | [.pre-commit-config.yaml:52-58]() |
| `cmake-format`| CMake file formatting | [.pre-commit-config.yaml:60-64]() |
| `yamlfmt` | YAML file formatting | [.pre-commit-config.yaml:66-69]() |
| `taplo` | TOML file formatting | [.pre-commit-config.yaml:71-75]() |

Sources: [.pre-commit-config.yaml:20-75](), [pyproject.toml:123-148]()

---

# Page: Testing Framework and Practices

# Testing Framework and Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/testing.cc](cpp/testing.cc)
- [cpp/testing.h](cpp/testing.h)
- [python/xgrammar/testing.py](python/xgrammar/testing.py)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/python/test_recursion_depth.py](tests/python/test_recursion_depth.py)
- [tests/python/test_speculative_decoding.py](tests/python/test_speculative_decoding.py)

</details>



This page documents XGrammar's testing infrastructure, including the dual-language testing setup (Python and C++), testing utilities, test organization, and execution practices.

## Overview

XGrammar implements a comprehensive testing framework supporting both Python and C++ test suites. The system provides specialized testing utilities for grammar validation, FSM verification, token masking, and speculative decoding simulation. Tests are executed via `pytest` for Python and `GoogleTest`/`CTest` for C++, with configuration managed through `pyproject.toml`, `CMakeLists.txt`, and GitHub Action workflows.

**Sources:** [.github/workflows/unit_test.yaml:31-118](), [tests/conftest.py:1-25]()

## Test Organization

The following diagram illustrates the relationship between the test suites and the CI infrastructure:

**Test Infrastructure and Execution Flow**
```mermaid
graph TB
    subgraph TestDirectoryStructure["Test Directory Structure"]
        tests_dir["tests/"] --> tests_python["tests/python/"]
        tests_dir --> tests_cpp["tests/cpp/"]
    end
    
    subgraph PythonTestSuite["Python Test Suite"]
        pytest_run["pytest"] --> test_files["test_*.py files"]
        conftest_py["tests/conftest.py"] --> pytest_run
    end
    
    subgraph CPlusPlusTestSuite["C++ Test Suite"]
        GoogleTest["GoogleTest Framework"] --> xgrammar_test_bin["xgrammar_test executable"]
        xgrammar_test_bin --> CTest["CTest"]
    end
    
    subgraph CICDInfrastructure["CI/CD Infrastructure"]
        unit_test_yaml[".github/workflows/unit_test.yaml"] --> CTest
        unit_test_yaml --> pytest_run
    end
```
**Sources:** [.github/workflows/unit_test.yaml:31-118](), [tests/conftest.py:1-25]()

### Python Test Structure

Python tests are organized in the `tests/python/` directory. The `tests/conftest.py` file handles global configuration, such as defining the `thread_unsafe` marker for tests that cannot run in parallel when `pytest-run-parallel` is not available [tests/conftest.py:28-32]().

| Feature | Description |
|--------------|-------------|
| `thread_unsafe` | Marker for tests that modify global state (e.g., recursion depth) [tests/python/test_recursion_depth.py:9-10](). |
| `hf_token_required` | Marker for tests requiring HuggingFace authentication [tests/conftest.py:42-43](). |
| `num_parallel_threads` | Fixture to control concurrency in environments without `pytest-run-parallel` [tests/conftest.py:48-50](). |

**Sources:** [tests/conftest.py:1-50](), [tests/python/test_recursion_depth.py:9-30]()

### C++ Test Structure

C++ tests are conditionally built when `XGRAMMAR_BUILD_CXX_TESTS` is enabled in `cmake/config.cmake`. The CI environment explicitly enables these tests and internal checks during the build phase.

1. **Build Configuration**: CI adds `set(XGRAMMAR_BUILD_CXX_TESTS ON)` to `cmake/config.cmake` [.github/workflows/unit_test.yaml:81]().
2. **Execution**: Tests are run using `ctest --test-dir build -V` [.github/workflows/unit_test.yaml:94-95]().
3. **Internal Checks**: `XGRAMMAR_ENABLE_INTERNAL_CHECK` is enabled for more rigorous assertions during testing [.github/workflows/unit_test.yaml:82]().

**Sources:** [.github/workflows/unit_test.yaml:79-96]()

## Testing Infrastructure and Data Flow

The `xgrammar.testing` module provides high-level Python wrappers for internal C++ testing functions.

**Testing Data Flow: Python to C++ Core**
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space (Python API)"]
        _json_schema_to_ebnf["xgrammar.testing._json_schema_to_ebnf"]
        _ebnf_to_grammar_no_normalization["xgrammar.testing._ebnf_to_grammar_no_normalization"]
        _get_matcher_from_grammar["xgrammar.testing._get_matcher_from_grammar"]
        _regex_to_ebnf["xgrammar.testing._regex_to_ebnf"]
        _is_grammar_accept_string["xgrammar.testing._is_grammar_accept_string"]
        _traverse_draft_tree["xgrammar.testing._traverse_draft_tree"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space (C++ Core)"]
        tvm_ffi_cc["cpp/tvm_ffi/tvm_ffi.cc"] --> cpp_json_schema_to_ebnf["xgrammar::testing::_json_schema_to_ebnf"]
        tvm_ffi_cc --> cpp_ebnf_to_grammar_no_normalization["xgrammar::_EBNFToGrammarNoNormalization"]
        tvm_ffi_cc --> cpp_regex_to_ebnf["xgrammar::testing::_regex_to_ebnf"]
        tvm_ffi_cc --> GrammarCompiler["xgrammar::GrammarCompiler"]
        tvm_ffi_cc --> GrammarMatcher_accept_string["xgrammar::GrammarMatcher::accept_string"]
        tvm_ffi_cc --> GrammarMatcher_traverse_draft_tree["xgrammar::GrammarMatcher::traverse_draft_tree"]
    end
    
    _json_schema_to_ebnf -- "TVM-FFI Bridge" --> cpp_json_schema_to_ebnf
    _ebnf_to_grammar_no_normalization -- "TVM-FFI Bridge" --> cpp_ebnf_to_grammar_no_normalization
    _regex_to_ebnf -- "TVM-FFI Bridge" --> cpp_regex_to_ebnf
    _get_matcher_from_grammar -- "FFI Call" --> GrammarCompiler
    _is_grammar_accept_string -- "FFI Call" --> GrammarMatcher_accept_string
    _traverse_draft_tree -- "FFI Call" --> GrammarMatcher_traverse_draft_tree
```
**Sources:** [python/xgrammar/testing.py:19-125](), [cpp/tvm_ffi/tvm_ffi.cc:26-30](), [python/xgrammar/testing.py:151-187](), [python/xgrammar/testing.py:300-310]()

### Grammar and Token Utilities

#### `_json_schema_to_ebnf`
Exposed in `xgrammar.testing`, this function converts a JSON schema (as a string, dict, or Pydantic model) into an EBNF string for validation purposes [python/xgrammar/testing.py:19-79](). It calls the core C++ implementation via `_core.testing._json_schema_to_ebnf` [python/xgrammar/testing.py:70-79](). It supports various formats like `json`, `qwen_xml`, `minimax_xml`, `deepseek_xml`, `glm_xml`, `cohere_xml`, and `kimi_k3_xml` [python/xgrammar/testing.py:27-29]().

#### `_regex_to_ebnf`
Converts a regex string (ECMA 262 syntax) to an EBNF grammar string for testing [python/xgrammar/testing.py:82-106](). It allows developers to verify regex-to-grammar conversion without initializing the full compiler pipeline.

#### `_ebnf_to_grammar_no_normalization`
Converts an EBNF string directly to a `Grammar` object without applying standard normalization passes. This is critical for testing the raw parser and specific FSM construction scenarios [python/xgrammar/testing.py:109-125](). The C++ counterpart is `xgrammar::_EBNFToGrammarNoNormalization` [cpp/testing.cc:41-44]().

#### `_get_matcher_from_grammar`
A utility to quickly instantiate a `GrammarMatcher` for a given EBNF string or `Grammar` object. It uses an empty `TokenizerInfo` and disables caching, making it suitable for unit tests that focus on string matching rather than token-level logic [python/xgrammar/testing.py:128-146]().

#### `_is_grammar_accept_string`
Checks if a given grammar accepts an input string. This utility creates a `GrammarMatcher` using `_get_matcher_from_grammar` and then calls `accept_string` on it [python/xgrammar/testing.py:177-182](). It can optionally print debug and timing information [python/xgrammar/testing.py:167-186]().

#### `_traverse_draft_tree`
This function is a testing wrapper for `GrammarMatcher.traverse_draft_tree` [python/xgrammar/testing.py:300-310](), which is used for speculative decoding. It takes a draft tree represented by `next_token`, `next_sibling`, and `draft_tokens` tensors, and a `GrammarMatcher` instance, then populates a `bitmask` indicating accepted tokens [tests/python/test_speculative_decoding.py:44-53]().

#### Recursion Depth Management
XGrammar provides utilities to manage the maximum recursion depth for the Earley Parser during testing to prevent stack overflows on deeply nested grammars.
- `xgr.get_max_recursion_depth()`: Returns current limit [tests/python/test_recursion_depth.py:12-13]().
- `xgr.set_max_recursion_depth(val)`: Updates limit [tests/python/test_recursion_depth.py:15-17]().
- `xgr.max_recursion_depth(val)`: Context manager for scoped depth changes [tests/python/test_recursion_depth.py:22-28]().

**Sources:** [python/xgrammar/testing.py:1-187](), [python/xgrammar/testing.py:300-310](), [tests/python/test_recursion_depth.py:1-40](), [cpp/testing.cc:41-44]()

## CI/CD and Build Practices

XGrammar uses GitHub Actions to ensure code quality across multiple platforms (Ubuntu, Windows, macOS) and Python versions (3.8 to 3.14).

### Automated Test Workflows
- **`unit_test.yaml`**: Runs on every PR and push to `main`. It handles building from source, running C++ tests via `ctest`, and Python tests via `pytest` [.github/workflows/unit_test.yaml:1-118]().
- **`routine_unit_test.yaml`**: A scheduled workflow that runs the full test suite daily on the `main` branch [.github/workflows/routine_unit_test.yaml:1-75]().
- **`build_and_release.yaml`**: Automates wheel building using `cibuildwheel` across platforms and uploads to PyPI [.github/workflows/build_and_release.yaml:1-111]().
- **`benchmark.yaml`**: A scheduled daily workflow that runs performance benchmarks on self-hosted Linux runners [.github/workflows/benchmark.yaml:1-44]().

### Environment and Tokens
- **HuggingFace Token**: Required for tests that download gated models. CI uses `secrets.HF_TOKEN` [.github/workflows/unit_test.yaml:99](). The `_hf_token_available()` helper in `conftest.py` checks for the token in environment variables or the local cache [tests/conftest.py:14-19]().
- **Skipping Logic**: If the token is missing, the `pytest_collection_modifyitems` hook in `conftest.py` skips tests marked with `hf_token_required` [tests/conftest.py:35-44](). CI runs `pytest -m "not hf_token_required"` if no token is provided [.github/workflows/unit_test.yaml:110]().
- **Free-threaded Python**: For Python 3.14t, CI runs tests with `pytest-run-parallel` and `PYTHON_GIL=0` to verify thread safety [.github/workflows/unit_test.yaml:113-118]().

**Sources:** [.github/workflows/unit_test.yaml:1-118](), [tests/conftest.py:1-50](), [.github/workflows/routine_unit_test.yaml:1-75](), [.github/workflows/build_and_release.yaml:1-111](), [.github/workflows/benchmark.yaml:1-44]()

## Code Quality and Pre-commit Hooks

XGrammar maintains code quality through a rigorous set of pre-commit hooks. These hooks ensure consistent formatting and basic sanity checks before code is committed.

**Pre-commit Hook Pipeline**
```mermaid
graph TD
    Git_Commit["Git Commit"] --> Standard_Hooks["Standard Hooks"]
    Standard_Hooks --> Formatters["Formatters"]
    
    subgraph StandardHooks["Standard Hooks"]
        check_added_large_files["check-added-large-files"]
        check_merge_conflict["check-merge-conflict"]
        end_of_file_fixer["end-of-file-fixer"]
    end
    
    subgraph FormattersSub["Formatters"]
        black_fmt["black"] --> isort_fmt["isort"]
        isort_fmt --> clang_format["clang-format"]
        clang_format --> cmake_format["cmake-format"]
        cmake_format --> yamlfmt["yamlfmt"]
        yamlfmt --> taplo_format["taplo-format"]
    end
    
    taplo_format --> Commit_Success["Commit Success"]
```

Key tools include:
- **Black & Isort**: For Python code formatting and import sorting.
- **Clang-format**: For C++, C, and CUDA code formatting.
- **Cmake-format**: For `CMakeLists.txt` consistency.
- **Taplo**: For TOML file formatting, specifically `pyproject.toml`.
- **Ruff**: Fast Python linter used in CI [.github/workflows/unit_test.yaml:28-29]().

**Sources:** [.github/workflows/unit_test.yaml:1-118](), [tests/conftest.py:1-50](), [.github/workflows/routine_unit_test.yaml:1-75]()

---

# Page: Code Quality and Pre-commit Hooks

# Code Quality and Pre-commit Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build_and_release.yaml](.github/workflows/build_and_release.yaml)
- [.github/workflows/close_issues.yaml](.github/workflows/close_issues.yaml)
- [.github/workflows/routine_unit_test.yaml](.github/workflows/routine_unit_test.yaml)
- [.github/workflows/tmate.yaml](.github/workflows/tmate.yaml)
- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yamlfmt](.yamlfmt)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [scripts/lint.sh](scripts/lint.sh)

</details>



## Purpose and Scope

This document describes XGrammar's code quality infrastructure and pre-commit hook configuration. It covers the automated formatting and validation tools that run before commits, their configuration, and developer workflows for maintaining code consistency across the project.

XGrammar employs a multi-layered approach to code quality, utilizing the `pre-commit` framework to enforce standards across Python, C++, CUDA, CMake, YAML, and TOML files. While the pre-commit hooks focus on formatting, supplementary linting and unit testing are integrated into the development environment and CI pipelines [`.pre-commit-config.yaml:18-19`]().

Sources: [`.pre-commit-config.yaml:18-19`]()

---

## Pre-commit Framework Overview

XGrammar uses the [pre-commit](https://pre-commit.com/) framework to automate code formatting and validation. Pre-commit hooks execute before git commits to ensure all code meets project standards without requiring manual intervention.

The framework is configured via [`.pre-commit-config.yaml:20-76`](), which defines repositories, hooks, and their execution parameters. The configuration emphasizes **formatting over linting**: hooks automatically fix formatting issues, while linting (using tools like `ruff` or `mypy`) is delegated to CI systems or manual developer execution [`.pre-commit-config.yaml:18-19`]().

### Key Usage Commands

| Command | Purpose |
|---------|---------|
| `pre-commit run` | Run hooks on staged files only [`.pre-commit-config.yaml:1-3`]() |
| `pre-commit run -a` | Run hooks on all files in repository [`.pre-commit-config.yaml:5-7`]() |
| `pre-commit install` | Install hooks to run automatically on every commit [`.pre-commit-config.yaml:9-11`]() |
| `pre-commit autoupdate` | Update this file's hook versions [`.pre-commit-config.yaml:13-15`]() |

Sources: [`.pre-commit-config.yaml:1-19`]()

---

## Hook Configuration Architecture

The pre-commit configuration is organized into three categories: standard validation hooks, whitespace/encoding fixers, and language-specific formatters.

### System Entity Mapping

The following diagram maps high-level quality domains (Natural Language Space) to specific hook identifiers and configuration entities in the codebase (Code Entity Space).

Title: Quality Infrastructure and Tool Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ["StructuralIntegrity"]
        ["CodingStyle"]
        ["EnvironmentConsistency"]
    end
    
    subgraph "CodeEntitySpace"
        direction LR
        checkAdded["check-added-large-files"]
        checkMerge["check-merge-conflict"]
        blackIsort["black & isort"]
        clangFmt["clang-format"]
        cmakeFmt["cmake-format"]
        yamlTaplo["yamlfmt & taplo-format"]
        whitespaceFix["remove-tabs & trailing-whitespace"]
    end

    ["StructuralIntegrity"] --> checkAdded
    ["StructuralIntegrity"] --> checkMerge
    ["CodingStyle"] --> blackIsort
    ["CodingStyle"] --> clangFmt
    ["CodingStyle"] --> cmakeFmt
    ["CodingStyle"] --> yamlTaplo
    ["EnvironmentConsistency"] --> whitespaceFix

    subgraph "ExternalRepos"
        direction BT
        repoBlack["psf/black-pre-commit-mirror"]
        repoClang["mirrors-clang-format"]
        repoIsort["pycqa/isort"]
    end

    blackIsort -.-> repoBlack
    blackIsort -.-> repoIsort
    clangFmt -.-> repoClang
```

Sources: [`.pre-commit-config.yaml:20-76`]()

---

## Standard Validation and Whitespace Fixers

XGrammar uses a suite of standard hooks to prevent common repository issues and normalize file encoding.

### Repository: `pre-commit/pre-commit-hooks` v5.0.0
These hooks detect issues like merge conflicts, large files, and incorrect line endings [`.pre-commit-config.yaml:22-32`]().

- **`check-added-large-files`**: Prevents accidental commits of large binaries [`.pre-commit-config.yaml:25-25`]().
- **`check-case-conflict`**: Detects files that would conflict on case-insensitive filesystems [`.pre-commit-config.yaml:26-26`]().
- **`check-merge-conflict`**: Ensures no `<<<<<<<` markers remain [`.pre-commit-config.yaml:27-27`]().
- **`check-symlinks`**: Checks for broken symlinks [`.pre-commit-config.yaml:28-28`]().
- **`end-of-file-fixer`**: Ensures files end with a newline [`.pre-commit-config.yaml:29-29`]().
- **`mixed-line-ending`**: Normalizes line endings [`.pre-commit-config.yaml:30-30`]().
- **`requirements-txt-fixer`**: Sorts entries in requirements.txt [`.pre-commit-config.yaml:31-31`]().
- **`trailing-whitespace`**: Strips whitespace from the end of lines [`.pre-commit-config.yaml:32-32`]().

### Repository: `Lucas-C/pre-commit-hooks` v1.5.5
Used specifically for whitespace normalization [`.pre-commit-config.yaml:35-39`]().
- **`remove-tabs`**: Converts tabs to spaces [`.pre-commit-config.yaml:38-38`]().
- **`remove-crlf`**: Converts Windows line endings to Unix (LF) [`.pre-commit-config.yaml:39-39`]().

Sources: [`.pre-commit-config.yaml:22-39`]()

---

## Language-Specific Formatters

XGrammar uses dedicated formatters for each language in the codebase. All formatters operate in auto-fix mode, modifying files in place.

### Python: Black and Isort
Python code is formatted using **Black** (v24.1.0) for style consistency [`.pre-commit-config.yaml:42-45`](). Black is configured with a `line-length` of 100 and excludes the `3rdparty/` directory [`pyproject.toml:138-140`](). Imports are organized by **Isort** (v6.0.0) [`.pre-commit-config.yaml:47-50`](), which is configured with the `black` profile and a line length of 100 [`pyproject.toml:143-147`]().

### C++ and CUDA: Clang-format
C++ and CUDA source files are formatted using **clang-format** (v19.1.7) [`.pre-commit-config.yaml:52-58`](). It targets files of types `c++`, `c`, and `cuda` [`.pre-commit-config.yaml:56-56`](). The configuration for `clang-format` is defined in [`.clang-format:1-5`](), setting `BasedOnStyle: Google`, `ColumnLimit: 100`, and `PointerAlignment: Left`.

**Exclusions:** Certain generated or third-party files are excluded from clang-format [`.pre-commit-config.yaml:57-58`]():
- `.*cubin.cpp`
- `.*fmha_cubin.h`
- `3rdparty/.*`

### Build and Config: CMake, YAML, TOML
- **`cmake-format`**: Formats CMake files using `pyyaml` as a dependency [`.pre-commit-config.yaml:60-64`]().
- **`yamlfmt`**: Formats YAML configuration files [`.pre-commit-config.yaml:66-69`](). Configured via `.yamlfmt` to use an indent of 2 and a max line length of 100 [`.yamlfmt:1-7`]().
- **`taplo-format`**: Formats TOML files with a specific `column_width=100` argument [`.pre-commit-config.yaml:71-75`]().

Sources: [`.pre-commit-config.yaml:41-76`](), [`pyproject.toml:138-147`](), [`.yamlfmt:1-7`](), [`.clang-format:1-5`]()

---

## Developer Workflow and Scripts

Beyond pre-commit hooks, XGrammar provides configurations for linters and automated execution scripts.

### Linter Configuration
While pre-commit hooks focus primarily on formatting, static analysis and linting are configured via `pyproject.toml`:
- **Ruff**: Configured to include `python/` and `tests/` directories [`pyproject.toml:123-124`](). It ignores specific rules like `E501` (line length) as Black handles line wrapping [`pyproject.toml:127-128`](). A convenience script `scripts/lint.sh` is provided to run pre-commit hooks followed by `ruff check . --fix` [`scripts/lint.sh:6-7`]().
- **Mypy**: Set to `strict = true` for strict type checking [`pyproject.toml:120-121`]().

### Developer Quality Workflow Mapping

The following diagram links human development steps (Natural Language Space) to execution scripts and tool entrypoints (Code EntitySpace).

Title: Developer Quality Workflow
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ["StagedFilesCheck"]
        ["RepositoryLinting"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        preCommitRun["pre-commit run"]
        lintSh["scripts/lint.sh"]
        ruffCheck["ruff check . --fix"]
    end

    ["StagedFilesCheck"] --> preCommitRun
    ["RepositoryLinting"] --> lintSh
    lintSh --> ruffCheck
```

Sources: [`pyproject.toml:120-147`](), [`scripts/lint.sh:1-8`]()

---

## Summary of Configuration

| Tool | Scope | Configuration Detail |
| :--- | :--- | :--- |
| `black` | Python Formatting | v24.1.0, 100 column limit [`pyproject.toml:138-140`]() |
| `isort` | Python Imports | v6.0.0, black profile, 100 column limit [`pyproject.toml:143-147`]() |
| `clang-format` | C++, CUDA Formatting | v19.1.7, excludes 3rdparty, Google style, 100 column limit [`.pre-commit-config.yaml:53-58`](), [`.clang-format:1-5`]() |
| `cmake-format` | Build Files | v0.6.13 [`.pre-commit-config.yaml:61`]() |
| `taplo` | TOML Formatting | 100 Column Width [`.pre-commit-config.yaml:75`]() |
| `yamlfmt` | YAML Formatting | v0.16.0, indent: 2, 100 column limit [`.yamlfmt:1-7`]() |
| `ruff` | Python Linting | Selects C, E, F, W; ignores E501 [`pyproject.toml:127-129`]() |
| `mypy` | Python Typing | Strict mode enabled [`pyproject.toml:121`]() |

Sources: [`.pre-commit-config.yaml:20-76`](), [`pyproject.toml:120-147`](), [`.yamlfmt:1-7`](), [`.clang-format:1-5`]()

---

# Page: Continuous Integration and Benchmarks

# Continuous Integration and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build_and_release.yaml](.github/workflows/build_and_release.yaml)
- [.github/workflows/build_web_xgrammar.yaml](.github/workflows/build_web_xgrammar.yaml)
- [.github/workflows/routine_unit_test.yaml](.github/workflows/routine_unit_test.yaml)
- [.github/workflows/tmate.yaml](.github/workflows/tmate.yaml)
- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/benchmark/cibench_grammar_compile_mask_gen.py](examples/benchmark/cibench_grammar_compile_mask_gen.py)
- [pyproject.toml](pyproject.toml)
- [tests/python/encoding_dsv32.py](tests/python/encoding_dsv32.py)
- [tests/python/encoding_dsv4.py](tests/python/encoding_dsv4.py)

</details>



This page documents the Continuous Integration (CI) workflows implemented using GitHub Actions and the benchmarking suite used to track performance regressions in the XGrammar codebase. The CI ensures code quality, correctness, and compatibility across various platforms and Python versions, while the benchmarks provide insights into performance characteristics and help identify potential bottlenecks or regressions.

## GitHub Actions Workflows

XGrammar utilizes several GitHub Actions workflows to automate various development tasks. These workflows are defined in the `.github/workflows/` directory.

### Unit Test Workflow (`unit_test.yaml`)

The `unit_test.yaml` workflow [.github/workflows/unit_test.yaml:1-127]() is triggered on `workflow_dispatch` (manual trigger), `pull_request` events, and `push` events to the `main` branch. Its primary purpose is to run pre-checks and comprehensive unit tests across multiple operating systems and Python versions.

**Triggers:**
*   `workflow_dispatch`: Manual trigger.
*   `pull_request`: On every pull request.
*   `push`: On pushes to the `main` branch.

**Concurrency:**
The workflow uses a concurrency group `unit-test-${{ github.ref }}` to cancel in-progress runs for the same reference, ensuring only the latest commit's tests are actively running [.github/workflows/unit_test.yaml:8-11]().

**Jobs:**

1.  **`pre_check`**:
    *   Runs on `ubuntu-latest`.
    *   Checks out the repository with submodules [.github/workflows/unit_test.yaml:17-21]().
    *   Sets up Python [.github/workflows/unit_test.yaml:22-24]().
    *   Executes `pre-commit` hooks to enforce code style and quality [.github/workflows/unit_test.yaml:25-27]().
    *   Performs a `ruff` check for Python linting [.github/workflows/unit_test.yaml:28-30]().

2.  **`run_unit_test`**:
    *   Depends on `pre_check` [.github/workflows/unit_test.yaml:31-32]().
    *   Runs on a matrix of operating systems (`ubuntu-latest`, `ubuntu-24.04-arm`, `windows-latest`, `macos-14`, `macos-15-intel`) and Python versions (`3.8` to `3.14t`) [.github/workflows/unit_test.yaml:33-44]().
    *   Checks out the repository with submodules [.github/workflows/unit_test.yaml:57-61]().
    *   Sets up the specified Python version [.github/workflows/unit_test.yaml:62-66]().
    *   Caches Hugging Face models to speed up subsequent runs [.github/workflows/unit_test.yaml:67-73]().
    *   On `macos-15-intel`, it installs LLVM clang 17 and sets `CC`/`CXX` environment variables [.github/workflows/unit_test.yaml:74-83]().
    *   Builds XGrammar from source, enabling C++ tests and internal checks via `cmake/config.cmake` [.github/workflows/unit_test.yaml:88-94]().
    *   Installs MLX on `macos-14` for specific Python versions [.github/workflows/unit_test.yaml:96-101]().
    *   Runs C++ tests using `ctest` [.github/workflows/unit_test.yaml:102-105]().
    *   Runs Python tests using `pytest`. It conditionally uses `HF_TOKEN` if available, otherwise skips tests marked `hf_token_required` [.github/workflows/unit_test.yaml:106-120]().
    *   For Python `3.14t`, it installs `pytest-run-parallel` and runs tests in parallel [.github/workflows/unit_test.yaml:121-127]().

```mermaid
graph TD
    A["Push/PR Trigger"] --> B["pre_check Job"]
    B --> C["actions/checkout@v4"]
    C --> D["actions/setup-python@v5"]
    D --> E["pre-commit/action@v3.0.1"]
    E --> F["astral-sh/ruff-action@v3"]
    F -- Success --> G["run_unit_test Job (Matrix)"]
    G --> H["actions/checkout@v4"]
    H --> I["actions/setup-python@v5"]
    I --> J["actions/cache@v4 (HuggingFace)"]
    J --> K["Install LLVM clang 17 (macOS)"]
    K --> L["Build xgrammar (cmake/config.cmake)"]
    L --> M["Install MLX (macOS arm64)"]
    M --> N["ctest (C++ Tests)"]
    N --> O["pytest (Python Tests)"]
    O -- HF_TOKEN present --> P["pytest"]
    O -- No HF_TOKEN --> Q["pytest -m not_hf_token_required"]
    P --> R["pytest-run-parallel (Python 3.14t)"]
    Q --> R
    R --> S["Tests Complete"]
```
**Diagram: `unit_test.yaml` Workflow Execution**
Sources: [.github/workflows/unit_test.yaml:1-127]()

Sources: [.github/workflows/unit_test.yaml:1-127]()

### Routine Unit Test Workflow (`routine_unit_test.yaml`)

The `routine_unit_test.yaml` workflow [.github/workflows/routine_unit_test.yaml:1-75]() is similar to `unit_test.yaml` but is scheduled to run daily (`cron: '0 0 * * *'`) and only on the `main` branch. It ensures continuous monitoring of the codebase's health.

**Triggers:**
*   `workflow_dispatch`: Manual trigger.
*   `schedule`: Daily at midnight UTC.

**Jobs:**

*   **`run_unit_test`**: This job is almost identical to the `run_unit_test` job in `unit_test.yaml`, covering the same matrix of OS and Python versions, build steps, and test execution. The main difference is its scheduled nature and the `if: github.ref == 'refs/heads/main'` condition [.github/workflows/routine_unit_test.yaml:10-11]().

Sources: [.github/workflows/routine_unit_test.yaml:1-75]()

### Build and Release Workflow (`build_and_release.yaml`)

The `build_and_release.yaml` workflow [.github/workflows/build_and_release.yaml:1-112]() is responsible for building Python wheels and source distributions, and then publishing them to PyPI.

**Triggers:**
*   `workflow_dispatch`: Manual trigger.
*   `pull_request`: On every pull request.
*   `push`: On pushes to the `main` branch.
*   `release`: When a new GitHub release is published.

**Jobs:**

1.  **`build_wheels`**:
    *   Runs on a matrix of operating systems and architectures [.github/workflows/build_and_release.yaml:15-27]().
    *   Uses `astral-sh/setup-uv` for environment setup [.github/workflows/build_and_release.yaml:29]().
    *   Checks out the repository with submodules [.github/workflows/build_and_release.yaml:31-33]().
    *   Conditionally sets up LLVM clang 17 on `macos-15-intel` [.github/workflows/build_and_release.yaml:35-43]().
    *   Uses `pypa/cibuildwheel@v3.3.0` to build wheels, skipping tests (`CIBW_TEST_SKIP: '*'`) [.github/workflows/build_and_release.yaml:46-53]().
    *   Uploads the built wheels as artifacts [.github/workflows/build_and_release.yaml:55-58]().

2.  **`build_sdist`**:
    *   Runs on `ubuntu-latest` [.github/workflows/build_and_release.yaml:61]().
    *   Checks out the repository [.github/workflows/build_and_release.yaml:64-66]().
    *   Uses `astral-sh/setup-uv` [.github/workflows/build_and_release.yaml:68]().
    *   Builds the source distribution (`sdist`) using `pyproject-build` [.github/workflows/build_and_release.yaml:70-71]().
    *   Checks the metadata of the sdist using `twine` [.github/workflows/build_and_release.yaml:73-74]().
    *   Uploads the sdist as an artifact [.github/workflows/build_and_release.yaml:76-79]().

3.  **`upload_pypi`**:
    *   Depends on `build_wheels` and `build_sdist` [.github/workflows/build_and_release.yaml:81-82]().
    *   Runs on `ubuntu-latest` [.github/workflows/build_and_release.yaml:83]().
    *   Only runs on `release` events (type `published`) or `workflow_dispatch` [.github/workflows/build_and_release.yaml:87-89]().
    *   Downloads all built artifacts [.github/workflows/build_and_release.yaml:93-98]().
    *   Generates artifact attestations for supply chain security [.github/workflows/build_and_release.yaml:100-103]().
    *   Publishes the packages to PyPI using `pypa/gh-action-pypi-publish@release/v1` [.github/workflows/build_and_release.yaml:105-111]().

```mermaid
graph TD
    A["Push/PR/Release Trigger"] --> B["build_wheels Job"]
    B --> C["setup-uv"]
    C --> D["cibuildwheel@v3.3.0"]
    D --> E["actions/upload-artifact@v4"]
    
    A --> F["build_sdist Job"]
    F --> G["pyproject-build"]
    G --> H["twine check"]
    H --> I["actions/upload-artifact@v4"]

    E & I --> J["upload_pypi Job"]
    J --> K["actions/download-artifact@v4"]
    K --> L["actions/attest-build-provenance@v1"]
    L --> M["gh-action-pypi-publish"]
```
**Diagram: `build_and_release.yaml` Workflow**
Sources: [.github/workflows/build_and_release.yaml:1-112]()

### Benchmark Workflow (`benchmark.yaml`)

The `benchmark.yaml` workflow [.github/workflows/benchmark.yaml:1-44]() is designed to run performance benchmarks and track results.

**Triggers:**
*   `workflow_dispatch`: Manual trigger.
*   `schedule`: Daily at midnight UTC.

**Jobs:**

*   **`run_benchmark`**:
    *   Runs only on the `main` branch and for the `mlc-ai` repository owner [.github/workflows/benchmark.yaml:10]().
    *   Uses a `self-hosted` runner with `Linux, X64` labels [.github/workflows/benchmark.yaml:11]().
    *   Checks out the repository with submodules [.github/workflows/benchmark.yaml:13-16]().
    *   Sets up Python 3.11 [.github/workflows/benchmark.yaml:18-21]().
    *   Builds XGrammar from source and installs it [.github/workflows/benchmark.yaml:23-26]().
    *   Installs dependencies like `torch`, `transformers`, `datasets`, `tqdm`, `requests` [.github/workflows/benchmark.yaml:28-32]().
    *   Runs the benchmark script `examples/benchmark/cibench_grammar_compile_mask_gen.py` [.github/workflows/benchmark.yaml:33-38](). The output is piped to `benchmark_output.txt`.
    *   Uploads `benchmark_output.txt` as an artifact [.github/workflows/benchmark.yaml:40-44]().

Sources: [.github/workflows/benchmark.yaml:1-44]()

### Build Web XGrammar Workflow (`build_web_xgrammar.yaml`)

The `build_web_xgrammar.yaml` workflow [.github/workflows/build_web_xgrammar.yaml:1-38]() builds the WebAssembly version of XGrammar.

**Triggers:**
*   `workflow_dispatch`: Manual trigger.
*   `pull_request`: On every pull request.
*   `push`: On pushes to the `main` branch.

**Jobs:**

*   **`build`**:
    *   Runs on `ubuntu-latest` [.github/workflows/build_web_xgrammar.yaml:11-12]().
    *   Checks out the repository with submodules [.github/workflows/build_web_xgrammar.yaml:14-17]().
    *   Builds `emsdk` (Emscripten SDK) [.github/workflows/build_web_xgrammar.yaml:19-24]().
    *   Builds Web-XGrammar by sourcing `emsdk_env.sh`, disabling Python bindings (`XGRAMMAR_BUILD_PYTHON_BINDINGS OFF`), and running `npm install` and `npm run build` in the `web` directory [.github/workflows/build_web_xgrammar.yaml:26-33]().

Sources: [.github/workflows/build_web_xgrammar.yaml:1-38]()

### Tmate Workflow (`tmate.yaml`)

The `tmate.yaml` workflow [.github/workflows/tmate.yaml:1-33]() provides a way to debug CI failures by opening an interactive `tmate` session on a GitHub Actions runner.

**Triggers:**
*   `workflow_dispatch`: Manual trigger.

**Jobs:**

*   **`run_tmate_session`**:
    *   Runs on a matrix of OS and Python versions [.github/workflows/tmate.yaml:6-17]().
    *   Checks out the repository [.github/workflows/tmate.yaml:19-22]().
    *   Sets up the specified Python version [.github/workflows/tmate.yaml:24-27]().
    *   Uses `mxschmitt/action-tmate@v3` to set up a `tmate` session, limiting access to the actor who triggered the workflow [.github/workflows/tmate.yaml:29-33]().

Sources: [.github/workflows/tmate.yaml:1-33]()

## Benchmarking Suite

XGrammar includes a benchmarking suite in the `examples/benchmark/` directory to measure and track performance, especially for critical operations like grammar compilation and token bitmask generation.

### Benchmark Grammar Compile and Mask Generation

This benchmark focuses on the performance of `xgrammar.GrammarCompiler` and `xgrammar.GrammarMatcher` for JSON schema processing.

**Script:** `examples/benchmark/cibench_grammar_compile_mask_gen.py` [examples/benchmark/cibench_grammar_compile_mask_gen.py:1-189]()

**Purpose:**
Measures the time taken for:
1.  Compiling a JSON schema into an XGrammar grammar.
2.  Generating token bitmasks during the matching process.

**Key Functions and Data Flow:**

*   **`download_gorilla_file(filename: str)`**: Downloads function definitions and answers from the Gorilla dataset on GitHub [examples/benchmark/cibench_grammar_compile_mask_gen.py:25-64]().
*   **`load_gorilla_data()`**: Loads and processes the Gorilla BFCL dataset, converting function definitions into JSON schemas and ground truths into completion strings [examples/benchmark/cibench_grammar_compile_mask_gen.py:66-131]().
*   **`convert_function_to_schema(function_def: Dict)`**: Transforms a Gorilla function definition dictionary into a JSON schema string [examples/benchmark/cibench_grammar_compile_mask_gen.py:134-169]().
*   **`xgrammar_build(schema: str, grammar_compiler: xgr.GrammarCompiler)`**: Compiles a given JSON schema using `grammar_compiler.compile_json_schema()` and creates a `xgr.GrammarMatcher` [examples/benchmark/cibench_grammar_compile_mask_gen.py:19-22]().

```mermaid
graph TD
    A["benchmark.yaml Trigger"] --> B["run_benchmark Job"]
    B --> C["cibench_grammar_compile_mask_gen.py"]
    C --> D["load_gorilla_data()"]
    D --> E["convert_function_to_schema()"]
    E --> F["xgrammar_build()"]
    F --> G["GrammarCompiler.compile_json_schema()"]
    G --> H["xgr.GrammarMatcher()"]
    H --> I["Measure Compilation & Mask Gen Time"]
    I --> J["benchmark_output.txt"]
```
**Diagram: Benchmark Suite Data Flow to Code Entities**
Sources: [.github/workflows/benchmark.yaml:1-44](), [examples/benchmark/cibench_grammar_compile_mask_gen.py:1-189]()

Sources: [.github/workflows/benchmark.yaml:1-44](), [examples/benchmark/cibench_grammar_compile_mask_gen.py:1-189]()

---

# Page: Release Process and Versioning

# Release Process and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build_and_release.yaml](.github/workflows/build_and_release.yaml)
- [.github/workflows/routine_unit_test.yaml](.github/workflows/routine_unit_test.yaml)
- [.github/workflows/tmate.yaml](.github/workflows/tmate.yaml)
- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [scripts/release_new_version.sh](scripts/release_new_version.sh)

</details>



This document describes the release process for XGrammar, including version number management, tagging conventions, and publishing workflows to PyPI and conda-forge. It is intended for maintainers who need to create and publish new releases of the library.

## Overview

XGrammar follows a tag-based release process where version releases are triggered by creating and pushing git tags. The release automation handles building platform-specific wheels and publishing them to PyPI. The process is supported by a GitHub Actions workflow that handles multi-platform builds and artifact attestation.

### Release Workflow Data Flow

The following diagram bridges the natural language release steps to the specific script and configuration entities used in the codebase.

Title: "Release Workflow Data Flow"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Step1["Step_1:_Prepare_Release"] --> Step2["Step_2:_Execute_Tagging"]
        Step3["Step_3:_Automated_Build"]
        Step4["Step_4:_Distribution"]
    end

    subgraph "Code_Entity_Space"
        VersionFile["pyproject.toml"]
        ReleaseScript["scripts/release_new_version.sh"]
        CIConfig[".github/workflows/build_and_release.yaml"]
    end

    Step1 -.-> VersionFile
    Step2 -.-> ReleaseScript
    Step3 -.-> CIConfig

    VersionFile -- "Defines_version" --> ReleaseScript
    ReleaseScript -- "Creates_Git_Tag" --> GitTag["Git_Tag"]
    GitTag -- "Triggers_CI" --> CIConfig
    CIConfig -- "Uses_cibuildwheel" --> Step3
    Step3 -- "Uploads_to_PyPI" --> Step4
```

Sources: [pyproject.toml:3-3](), [scripts/release_new_version.sh:1-17](), [.github/workflows/build_and_release.yaml:1-12]()

## Version Number Management

XGrammar version numbers are managed as the single source of truth within the project metadata. The project follows semantic versioning principles where version numbers have the format `MAJOR.MINOR.PATCH`:

-   **MAJOR**: Incremented for incompatible API changes.
-   **MINOR**: Incremented for backwards-compatible functionality additions.
-   **PATCH**: Incremented for backwards-compatible bug fixes.

The version is defined in the `[project]` section of `pyproject.toml` [pyproject.toml:3-3](). The release process relies on the `release_new_version.sh` script to synchronize the git state with the intended version tag [scripts/release_new_version.sh:16-17]().

Sources: [pyproject.toml:3-3](), [scripts/release_new_version.sh:1-17]()

## Release Script Usage

The primary tool for creating releases is the `release_new_version.sh` script located in the `scripts/` directory [scripts/release_new_version.sh:1-17]().

### Basic Usage

```bash
./scripts/release_new_version.sh <version>
```

Where `<version>` is the version number to release (e.g., `0.2.6`).

### Script Implementation

The script performs the following operations to ensure the release is based on the latest `main` branch:

| Step | Command | Purpose |
|------|---------|---------|
| 1 | `git pull origin main` | Sync with remote main branch [scripts/release_new_version.sh:14-14]() |
| 2 | `git checkout main` | Ensure local environment is on main branch [scripts/release_new_version.sh:15-15]() |
| 3 | `git tag $1 HEAD` | Create a git tag at the current HEAD with the provided version [scripts/release_new_version.sh:16-16]() |
| 4 | `git push origin $1` | Push the tag to the remote repository to trigger CI [scripts/release_new_version.sh:17-17]() |

The script uses `set -ex` flags to ensure the script exits immediately on any command failure and prints each command before execution [scripts/release_new_version.sh:5-5]().

### Error Handling

The script validates that a version argument is provided before proceeding with any git operations:

```bash
if [ -z "$1" ]; then
    echo "Error: Version argument is required"
    echo "Usage: $0 <version>"
    exit 1
fi
```

Sources: [scripts/release_new_version.sh:7-11]()

## Git Tagging Conventions

XGrammar uses lightweight git tags for version releases. The tagging conventions are:

### Tag Format
Tags should match the version number exactly. The `release_new_version.sh` script creates tags using `git tag $1 HEAD` where `$1` is the user-provided argument [scripts/release_new_version.sh:16-16]().

### Tag Pushing
Tags are pushed individually to trigger the CI release workflow:
```bash
git push origin <version>
```
Pushing the tag to the `origin` remote triggers the automated build and release workflows [.github/workflows/build_and_release.yaml:9-11]().

Title: "Tag Trigger Mechanism"
```mermaid
graph LR
    subgraph "Local_Environment"
        Script["scripts/release_new_version.sh"]
        Meta["pyproject.toml"]
    end

    subgraph "GitHub_Remote"
        GitTags["Git_Tags"]
        Workflow[".github/workflows/build_and_release.yaml"]
    end

    Script -- "git push origin version" --> GitTags
    Meta -- "Metadata check" --> Script
    GitTags -- "on: release published" --> Workflow
```

Sources: [scripts/release_new_version.sh:1-17](), [pyproject.toml:3-3](), [.github/workflows/build_and_release.yaml:9-11]()

## PyPI and Conda-Forge Publishing

The publishing workflow is automated via GitHub Actions in `.github/workflows/build_and_release.yaml`. This workflow is triggered by a published release, a push to main, or manually via `workflow_dispatch` [.github/workflows/build_and_release.yaml:4-11]().

### Build and Release Pipeline Space Mapping

Title: "Build and Release Pipeline Space Mapping"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        BuildWheels["Build_Platform_Wheels"]
        BuildSdist["Build_Source_Distribution"]
        PublishPyPI["Publish_to_PyPI_via_OIDC"]
    end

    subgraph "Code_Entity_Space"
        CIBWConfig["tool.cibuildwheel in pyproject.toml"]
        WorkflowBuild[".github/workflows/build_and_release.yaml"]
        PublishJob["upload_pypi job"]
    end

    BuildWheels -.-> CIBWConfig
    BuildSdist -.-> WorkflowBuild
    PublishPyPI -.-> PublishJob

    CIBWConfig -- "Configures" --> WorkflowBuild
    WorkflowBuild -- "Invokes" --> PublishJob
    PublishJob -- "Attests_and_Publishes" --> PyPI["PyPI_Registry"]
```

Sources: [pyproject.toml:150-183](), [.github/workflows/build_and_release.yaml:14-111]()

### Automated Build Configuration

XGrammar uses `cibuildwheel` to manage multi-platform builds across various architectures and operating systems [.github/workflows/build_and_release.yaml:45-53]():

1.  **Platform Matrix**:
    -   **Linux**: `ubuntu-latest` (x86_64) and `ubuntu-24.04-arm` (aarch64) using `manylinux` images [.github/workflows/build_and_release.yaml:21-22]().
    -   **macOS**: `macos-14` (arm64) and `macos-15-intel` (x86_64) [.github/workflows/build_and_release.yaml:24-25]().
    -   **Windows**: `windows-latest` (AMD64) [.github/workflows/build_and_release.yaml:23]().
2.  **Tooling**:
    -   Uses `astral-sh/setup-uv` for environment management [.github/workflows/build_and_release.yaml:29]() (referencing `astral-sh/setup-uv@v4`).
    -   Uses `pypa/cibuildwheel` for wheel generation [.github/workflows/build_and_release.yaml:46]().
    -   Builds source distribution (`sdist`) using `uv tool run --from build pyproject-build --sdist` [.github/workflows/build_and_release.yaml:71]().
3.  **Security and Provenance**:
    -   Generates artifact attestations for all distributions [.github/workflows/build_and_release.yaml:100-104]().
    -   Uses OpenID Connect (OIDC) for PyPI publishing via `pypa/gh-action-pypi-publish` [.github/workflows/build_and_release.yaml:105-107]().

### Wheel Repair and Dependencies
To ensure portability, XGrammar excludes TVM FFI shared libraries from its wheels, as this dependency is provided by the `apache-tvm-ffi` package at runtime [pyproject.toml:168-183]().
- **Linux**: Uses `auditwheel repair --exclude libtvm_ffi.so` [pyproject.toml:169]().
- **macOS**: Uses `delocate-wheel --exclude libtvm_ffi.dylib` [pyproject.toml:177]().
- **Windows**: Uses `delvewheel repair --exclude tvm_ffi.dll` [pyproject.toml:183]().

### Conda-Forge Publishing
Conda-forge packages are maintained via the `xgrammar-feedstock`. 
1.  Once the PyPI release is live, the conda-forge bot typically opens a PR to update the version and checksum in the feedstock.
2.  Maintainers review and merge the PR.

Sources: [.github/workflows/build_and_release.yaml:1-111](), [pyproject.toml:150-183]()

## Post-Release Verification

After the release script finishes and the CI workflows complete, maintainers should verify the release:

1.  **Tag Verification**: Ensure the tag exists on GitHub and points to the correct commit [scripts/release_new_version.sh:16-17]().
2.  **Installation**: Verify that `pip install xgrammar==<version>` successfully installs the new version.
3.  **Routine Testing**: The project runs daily routine unit tests across all supported OS/Python combinations to ensure stability [.github/workflows/routine_unit_test.yaml:5-6](). This includes testing across Python 3.8 to 3.13 [.github/workflows/routine_unit_test.yaml:17-17](). The `unit_test.yaml` workflow also covers Python 3.14 and 3.14t (with `pytest-run-parallel`) for more comprehensive testing [.github/workflows/unit_test.yaml:39-39]().
4.  **Benchmarking**: A daily benchmark workflow monitors performance metrics for grammar compilation and mask generation via `examples/benchmark/cibench_grammar_compile_mask_gen.py` [.github/workflows/benchmark.yaml:4-38]().

Sources: [scripts/release_new_version.sh:1-17](), [.github/workflows/routine_unit_test.yaml:1-22](), [.github/workflows/benchmark.yaml:1-44](), [.github/workflows/unit_test.yaml:39-39](), [.github/workflows/unit_test.yaml:112-118]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTICE](NOTICE)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/tvm_ffi/CMakeLists.txt](cpp/tvm_ffi/CMakeLists.txt)

</details>



This document provides comprehensive guidelines for contributing to the XGrammar project. It covers development environment setup, coding standards, testing requirements, pull request processes, code ownership, and issue templates.

## Purpose and Scope

The purpose of this guide is to assist new and existing contributors in setting up their local development environments, adhering to coding standards, running tests, and submitting high-quality pull requests. XGrammar relies on robust community participation, and following these guidelines ensures stability, performance, and maintainability across Python, C++, and Web bindings.

**Sources:** [CONTRIBUTING.md:1-6]()

---

## Development Environment Setup

### Initial Repository Setup

To begin contributing to XGrammar, clone the repository with submodules and configure the development environment:

```bash
git clone --recursive https://github.com/mlc-ai/xgrammar.git
cd xgrammar
```

The `--recursive` flag ensures that all third-party dependencies are properly initialized. These include `picojson` for JSON parsing, `dlpack` for tensor interop, and `googletest` for C++ testing. The build system uses `scikit-build-core` as the backend and `apache-tvm-ffi` for Python-C++ bindings.

### Installing Pre-commit Hooks

XGrammar uses pre-commit hooks to enforce code quality standards automatically. Install the hooks immediately after cloning:

```bash
pre-commit install [CONTRIBUTING.md:13-13]()
```

The configuration includes formatters (`black`, `isort`, `clang-format`, `cmake-format`, `yamlfmt`, `taplo-format`) and standard check hooks [.pre-commit-config.yaml:22-75](). Once installed, the hooks will run automatically on every `git commit`.

**Manual Hook Execution:**

```bash
# Run hooks on all files
pre-commit run -a [CONTRIBUTING.md:14-14]()
# Run ruff specifically (XGrammar uses ruff for linting)
ruff check [CONTRIBUTING.md:15-15]()
```

### Installing Python Package from Source

For development, install XGrammar in editable mode to allow changes to take effect without re-installation. XGrammar uses `apache-tvm-ffi` for its binding layer [cpp/tvm_ffi/CMakeLists.txt:25-26]().

```bash
# Install in editable mode with test dependencies
pip install -v -e ".[test]"
```

The C++ bindings are entry-pointed at `cpp/tvm_ffi/tvm_ffi.cc` [cpp/tvm_ffi/CMakeLists.txt:25-25](), which links against the `python_methods` static library [cpp/tvm_ffi/CMakeLists.txt:20-22](). 

**Sources:** [CONTRIBUTING.md:1-17](), [cpp/tvm_ffi/CMakeLists.txt:1-36](), [.pre-commit-config.yaml:20-75]()

---

## Development Workflow

The following diagram illustrates the complete development workflow from initial setup through pull request submission, mapping natural language steps to specific code entities and configurations.

**Diagram: Development to PR Workflow**

```mermaid
graph TD
    subgraph "LocalDevelopment"
        ["git_clone_--recursive"] --> ["pre-commit_install"]
        ["pre-commit_install"] --> ["pip_install_-e_."]
        ["pip_install_-e_."] --> ["Edit_Code"]
    end

    subgraph "ValidationSpace"
        ["Edit_Code"] --> ["pre-commit_run_-a"]
        ["pre-commit_run_-a"] --> ["ruff_check"]
        ["ruff_check"] --> ["pytest_tests"]
        ["ruff_check"] --> ["ctest_build"]
    end

    subgraph "SubmissionSpace"
        ["pytest_tests"] --> ["git_push_origin_branch"]
        ["ctest_build"] --> ["git_push_origin_branch"]
        ["git_push_origin_branch"] --> ["Open_Pull_Request"]
        ["Open_Pull_Request"] --> ["CODEOWNERS_Review"]
        ["Open_Pull_Request"] --> ["Community_Committer_Merge"]
    end

    %% Mapping to Code Entities
    ["Edit_Code"] -.-> "python/xgrammar/**/*.py"
    ["Edit_Code"] -.-> "cpp/**/*.cc"
    ["pre-commit_run_-a"] -.-> ".pre-commit-config.yaml"
    ["CODEOWNERS_Review"] -.-> "CODEOWNERS"
    ["pytest_tests"] -.-> "tests/python"
    ["ctest_build"] -.-> "tests/cpp"
```

**Sources:** [CONTRIBUTING.md:7-18](), [CODEOWNERS:1-22](), [cpp/tvm_ffi/CMakeLists.txt:1-36]()

---

## Coding Standards

XGrammar enforces strict coding standards via automated tools and configuration.

### Python Standards
- **Linter**: `ruff` is used for Python linting [CONTRIBUTING.md:15-15]().
- **Formatting**: `black` and `isort` are used to maintain consistent style.
- **Type Checking**: `mypy` is used with strict settings.

### C++ and Build Standards
- **Logging**: Use `XGRAMMAR_LOG(INFO)`, `XGRAMMAR_LOG(WARNING)`, or `XGRAMMAR_LOG(FATAL)` [cpp/support/logging.h:196-200]().
- **Checks**: Use `XGRAMMAR_CHECK(x)` for user input validation and `XGRAMMAR_ICHECK(x)` for internal assertions [cpp/support/logging.h:211-219]().
- **Formatting**: `clang-format` is applied to all `.cc`, `.cpp`, and `.cuda` files [.pre-commit-config.yaml:52-58]().
- **CMake**: `cmake-format` is used for all CMake files [.pre-commit-config.yaml:60-64]().

**Sources:** [CONTRIBUTING.md:11-16](), [.pre-commit-config.yaml:20-75](), [cpp/support/logging.h:191-220]()

---

## Testing Requirements

Contributors are expected to run tests locally before submitting a PR.

### Python Tests
Python tests are located in `tests/python` [CODEOWNERS:12-12]().
```bash
pytest tests/python
```

### C++ Tests
C++ tests are located in `tests/cpp` [CODEOWNERS:11-11](). To build them, enable the test flag in `config.cmake` or via CMake args:
```cmake
set(XGRAMMAR_BUILD_CXX_TESTS ON)
set(XGRAMMAR_ENABLE_INTERNAL_CHECK ON)
```

Run them via `ctest`:
```bash
ctest --test-dir build -V --timeout 60 --stop-on-failure
```

**Sources:** [CODEOWNERS:10-13](), [CONTRIBUTING.md:10-10]()

---

## Pull Request Process

### Naming Convention

All pull requests must follow the naming convention: `<type>: <brief description>` [CONTRIBUTING.md:20-26]().

| Type | Description | Example |
| :--- | :--- | :--- |
| `feat` | A new feature or enhancement | `feat: support XGrammar with FP16 logits` [CONTRIBUTING.md:43-43]() |
| `fix` | A bug fix | `fix: correct token mask generation with Unicode characters` [CONTRIBUTING.md:44-44]() |
| `perf` | Performance improvement | `perf: optimize the generation of token masks` [CONTRIBUTING.md:45-45]() |
| `refactor` | Code refactoring without changing functionality | `refactor: simplify Earley parser logic` [CONTRIBUTING.md:33-33]() |
| `test` | Adding or updating tests | `test: add unit tests for structural tags` [CONTRIBUTING.md:47-47]() |
| `docs` | Documentation changes | `docs: update installation guide` [CONTRIBUTING.md:46-46]() |
| `style` | Code style changes (formatting, whitespace, etc.) | `style: format python files with black` [CONTRIBUTING.md:36-36]() |
| `build` | Changes to build system or dependencies | `build: update scikit-build-core` [CONTRIBUTING.md:37-37]() |
| `ci` | Changes to CI/CD configuration | `ci: update github actions` [CONTRIBUTING.md:38-38]() |
| `chore` | Maintenance tasks and other changes | `chore: update license headers` [CONTRIBUTING.md:39-39]() |

**Sources:** [CONTRIBUTING.md:20-48]()

---

## CODEOWNERS and Review Structure

To ensure code quality and domain expertise during review, XGrammar uses a `CODEOWNERS` file to route pull requests to the appropriate maintainers. A pull request must receive at least **one approval** from a designated code owner or project lead [CONTRIBUTING.md:54-54]().

### Ownership Mapping

The following diagram associates directory paths in the repository with the code owners responsible for them.

**Diagram: Code Owners and Codebase Paths**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["CoreC++Review"]
        ["TVMFFIBindingsReview"]
        ["PythonAPIReview"]
        ["WebBindingsReview"]
        ["TestsReview"]
    end

    subgraph "CodeEntitySpace"
        ["/include"]
        ["/cpp/*.cc"]
        ["/cpp/tvm_ffi"]
        ["/python"]
        ["/web"]
        ["/tests"]
    end

    subgraph "Owners"
        ["@Ubospica"]
        ["@Seven-Streams"]
        ["@DarkSharpness"]
        ["@CharlieFRuan"]
    end

    ["CoreC++Review"] --> ["/include"]
    ["CoreC++Review"] --> ["/cpp/*.cc"]
    ["TVMFFIBindingsReview"] --> ["/cpp/tvm_ffi"]
    ["PythonAPIReview"] --> ["/python"]
    ["WebBindingsReview"] --> ["/web"]
    ["TestsReview"] --> ["/tests"]

    ["/include"] -.-> ["@Ubospica", "@Seven-Streams", "@DarkSharpness"]
    ["/cpp/*.cc"] -.-> ["@Ubospica", "@Seven-Streams", "@DarkSharpness"]
    ["/cpp/tvm_ffi"] -.-> ["@Ubospica", "@Seven-Streams"]
    ["/python"] -.-> ["@Ubospica"]
    ["/web"] -.-> ["@CharlieFRuan"]
    ["/tests"] -.-> ["@Ubospica", "@Seven-Streams", "@DarkSharpness"]
```

**Sources:** [CODEOWNERS:1-22](), [CONTRIBUTING.md:54-54]()

---

## Issue Templates

XGrammar provides structured issue templates to streamline bug reports and feature requests.

### Bug Report Template
Defined in `.github/ISSUE_TEMPLATE/bug_report.yml` [bug_report.yml:1-38](), requiring:
- A checklist confirming prior searches and version verification [bug_report.yml:7-14]().
- A clear description of the bug [bug_report.yml:16-20]().
- A minimal reproduction code snippet [bug_report.yml:21-29]().
- Environment details (XGrammar version, serving engine) [bug_report.yml:30-37]().

### Feature Request Template
Defined in `.github/ISSUE_TEMPLATE/feature_request.yml` [feature_request.yml:1-42](), requiring:
- A checklist confirming prior searches and version verification [feature_request.yml:7-14]().
- Description of the requested feature [feature_request.yml:15-23]().
- Motivation [feature_request.yml:24-32]().
- Considered alternatives [feature_request.yml:33-41]().

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-37](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-41]()

---

# Page: Documentation and Website

# Documentation and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yaml](.github/workflows/documentation.yaml)
- [assets/logo.svg](assets/logo.svg)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/_static/img/mlc-logo-with-text-landscape.svg](docs/_static/img/mlc-logo-with-text-landscape.svg)
- [docs/_static/version_switcher.js](docs/_static/version_switcher.js)
- [docs/api/python/index.rst](docs/api/python/index.rst)
- [docs/build_docs.sh](docs/build_docs.sh)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/wrap_run_llm.py](docs/wrap_run_llm.py)
- [scripts/gh_deploy_site.sh](scripts/gh_deploy_site.sh)
- [scripts/local_deploy_site.sh](scripts/local_deploy_site.sh)
- [scripts/support/update_gh_pages.sh](scripts/support/update_gh_pages.sh)
- [site/404.html](site/404.html)
- [site/_includes/arrow.svg](site/_includes/arrow.svg)
- [site/_includes/github.svg](site/_includes/github.svg)
- [site/_includes/head.html](site/_includes/head.html)
- [site/_includes/hero.html](site/_includes/hero.html)
- [site/assets/css/hero.scss](site/assets/css/hero.scss)
- [site/index.md](site/index.md)

</details>



## Purpose and Scope

This page details the documentation and website infrastructure for XGrammar. It covers the Sphinx-based API and tutorial documentation setup in `docs/`, the Jekyll-based landing page and static site generation in `site/`, local deployment utilities, and the automated GitHub Actions workflow for building, versioning, and publishing documentation to GitHub Pages.

Sources:
* [docs/conf.py:1-139]()
* [.github/workflows/documentation.yaml:1-153]()

---

## Sphinx Documentation Setup

The core technical documentation and API reference for XGrammar are generated using Sphinx, which translates reStructuredText (`.rst`) and Markdown (`.md`) inputs into HTML.

### Configuration (`docs/conf.py`)

The central Sphinx configuration is defined in `docs/conf.py` [docs/conf.py:1-139](). It handles project metadata, Python path injections, and extension wiring:
* **Metadata & Versioning**: Loads `__version__` dynamically from `pyproject.toml` [docs/conf.py:15-17]() and sets `version` and `release` [docs/conf.py:23-24](). Sets `XGRAMMAR_BUILD_DOCS = "1"` in environment variables [docs/conf.py:10]().
* **Path Injections**: Appends `../python` and `../` to `sys.path` to allow autodoc discovery of Python modules [docs/conf.py:11-12]().
* **Extensions**: Integrates extensions such as `myst_parser` for Markdown, `nbsphinx` for notebooks, `autodocsumm` and `sphinx.ext.autodoc` for docstring generation, `sphinxcontrib.mermaid` for diagrams, and `sphinx_copybutton` [docs/conf.py:28-46]().
* **Autodoc & Pydantic**: Configures `autodoc_default_options` to document members by source order [docs/conf.py:77-83]() and sets up `sphinxcontrib.autodoc_pydantic` [docs/conf.py:85-87](). Mocks heavy optional dependencies like `torch`, `safetensors`, `transformers`, and `tvm_ffi` during doc builds [docs/conf.py:76]().
* **Redirects**: Manages legacy documentation URLs via the `redirects` mapping dictionary [docs/conf.py:95-108]().
* **Theme & Version Switching**: Configures the `furo` theme (`html_theme = "furo"`) [docs/conf.py:124]() with custom logos [docs/conf.py:134-135]() and injects `version_switcher.js` into `html_js_files` [docs/conf.py:131]().

Sources:
* [docs/conf.py:1-139]()
* [docs/requirements.txt:1-31]()

### Requirements and Build Automation

Dependencies for building Sphinx documentation are locked in `docs/requirements.txt` [docs/requirements.txt:1-31](), including Sphinx, Furo, MyST-Parser, nbsphinx, autodoc-pydantic, and sphinxcontrib-mermaid. 

The `docs/Makefile` [docs/Makefile:1-20]() exposes standard targets via `python3 -m sphinx` (`make html`, `make help`), while `docs/.gitignore` [docs/.gitignore:1-2]() ensures build artifacts under `_build/` and `_generated/` are ignored. The API structure is organized via root reStructuredText files such as `docs/api/python/index.rst` [docs/api/python/index.rst:1-20](), which aggregates submodules via `.. toctree::`.

Sources:
* [docs/requirements.txt:1-31]()
* [docs/Makefile:1-20]()
* [docs/api/python/index.rst:1-20]()
* [docs/.gitignore:1-2]()

---

## Jekyll Landing Page and Local Testing

The landing page of the XGrammar website is located in `site/` and built using Jekyll.

### Structure and Components

* **Homepage (`site/index.md`)**: Defines the main entry point utilizing Jekyll templates (`{% include hero.html %}`), outlining XGrammar's purpose, cross-environment portability, and quick-start links [site/index.md:1-24]().
* **Error Handling (`site/404.html`)**: Implements client-side JavaScript redirection to handle legacy URL structures, routing old paths like `/docs/<page>` to `/docs/latest/<page>` or falling back to version indices [site/404.html:1-38]().

Sources:
* [site/index.md:1-24]()
* [site/404.html:1-38]()

### Local Development (`scripts/local_deploy_site.sh`)

Local verification of the website and documentation is driven by `scripts/local_deploy_site.sh` [scripts/local_deploy_site.sh:1-9](). It compiles the site assets and invokes `jekyll serve` on `localhost:8888` with base URL configuration [scripts/local_deploy_site.sh:7-9]().

Sources:
* [scripts/local_deploy_site.sh:1-9]()

---

## Deployment Scripts and Versioning Architecture

Deployment scripts automate syncing built HTML documentation and Jekyll pages to the `gh-pages` branch.

### Script Workflow: `update_gh_pages.sh`

The versioning logic is implemented in `scripts/support/update_gh_pages.sh` [scripts/support/update_gh_pages.sh:1-103](). It operates in two primary modes (`latest` and `version`):
1. **`latest` mode**: Deploys the main branch build. It syncs the Jekyll landing site to the repository root, populates `docs/latest/` with Sphinx HTML output, and writes a root redirect `index.html` [scripts/support/update_gh_pages.sh:17-49]().
2. **`version` mode**: Validates the tag version string (`^v?[0-9][A-Za-z0-9._+-]*$`) [scripts/support/update_gh_pages.sh:57-60]() and copies documentation into `docs/<VERSION>/` [scripts/support/update_gh_pages.sh:61]().
3. **`versions.json` Generation**: Automatically scans versioned directories under `docs/`, sorts them using PEP 440-compliant parsing (`sort_key`), and outputs `versions.json` at the site root [scripts/support/update_gh_pages.sh:68-103](). This file is queried by `docs/_static/version_switcher.js` [docs/_static/version_switcher.js:19-21]() to render the sidebar version selector dropdown [docs/_static/version_switcher.js:26-34]().

Additionally, `scripts/gh_deploy_site.sh` [scripts/gh_deploy_site.sh:1-23]() handles direct branch checkouts, copying built site assets into `docs`, creating `.nojekyll` [scripts/gh_deploy_site.sh:17](), and pushing updates to origin `gh-pages`.

Sources:
* [scripts/gh_deploy_site.sh:1-23]()
* [scripts/support/update_gh_pages.sh:1-103]()
* [docs/_static/version_switcher.js:1-85]()

---

## Documentation GitHub Actions Workflow

Continuous integration and deployment for documentation are managed via `.github/workflows/documentation.yaml` [.github/workflows/documentation.yaml:1-153](). The pipeline triggers on workflow dispatch, pull requests, pushes to `main`, and published releases [.github/workflows/documentation.yaml:3-19]().

### Build and Deploy Flow

Title: "Documentation CI/CD Pipeline Architecture"
```mermaid
graph TD
    A["Trigger: workflow_dispatch / push / release"] --> B["build_docs Job [.github/workflows/documentation.yaml:24-89]"];
    B --> C["Checkout Submodules [.github/workflows/documentation.yaml:35-40]"];
    C --> D["Determine Deploy Mode: latest vs version [.github/workflows/documentation.yaml:47-55]"];
    D --> E["Install Python Deps docs/requirements.txt [.github/workflows/documentation.yaml:57-58]"];
    E --> F["Build Sphinx Docs docs/build_docs.sh [.github/workflows/documentation.yaml:60-64]"];
    F --> G["Upload docs-html Artifact [.github/workflows/documentation.yaml:65-69]"];
    D -- "mode == latest" --> H["Setup Ruby & Build Jekyll site/ [.github/workflows/documentation.yaml:71-82]"];
    H --> I["Upload site-root Artifact [.github/workflows/documentation.yaml:83-89]"];
    G --> J["deploy_docs Job [.github/workflows/documentation.yaml:90-154]"];
    I --> J;
    J --> K["Checkout gh-pages Branch [.github/workflows/documentation.yaml:110-113]"];
    K --> L["Run update_gh_pages.sh [.github/workflows/documentation.yaml:126-132]"];
    L --> M["Push to gh-pages & Deploy Pages [.github/workflows/documentation.yaml:134-154]"];
```
Sources:
* [.github/workflows/documentation.yaml:1-153]()

### Versioning and Artifact Mapping

Title: "Natural Language to Code Entity Mapping for Documentation Workflow"
```mermaid
graph LR
    NL1[""Documentation Trigger""] --> CE1[".github/workflows/documentation.yaml:workflow_dispatch"]
    NL2[""Version Determination Metadata""] --> CE2[".github/workflows/documentation.yaml:meta"]
    NL3[""Sphinx Documentation Build""] --> CE3["docs/build_docs.sh"]
    NL4[""Jekyll Landing Site Build""] --> CE4["site/ (jekyll b)"]
    NL5[""GitHub Pages Version Script""] --> CE5["scripts/support/update_gh_pages.sh"]
    NL6[""Sidebar Version Dropdown UI""] --> CE6["docs/_static/version_switcher.js"]
```
Sources:
* [.github/workflows/documentation.yaml:1-89]()
* [scripts/support/update_gh_pages.sh:1-103]()
* [docs/_static/version_switcher.js:1-85]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/earley_parser.cc](cpp/earley_parser.cc)
- [cpp/earley_parser.h](cpp/earley_parser.h)
- [cpp/fsm.cc](cpp/fsm.cc)
- [cpp/fsm.h](cpp/fsm.h)
- [cpp/grammar_functor.cc](cpp/grammar_functor.cc)
- [cpp/grammar_functor.h](cpp/grammar_functor.h)
- [cpp/grammar_matcher.cc](cpp/grammar_matcher.cc)
- [cpp/grammar_parser.h](cpp/grammar_parser.h)
- [cpp/structural_tag.h](cpp/structural_tag.h)
- [cpp/support/union_find_set.h](cpp/support/union_find_set.h)
- [docs/structural_tag/structural_tag.md](docs/structural_tag/structural_tag.md)
- [python/xgrammar/structural_tag.py](python/xgrammar/structural_tag.py)
- [tests/cpp/test_fsm.cc](tests/cpp/test_fsm.cc)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout XGrammar. It covers core data structures, algorithms, and system components required for onboarding engineers to understand the implementation and data flow.

## Core Concepts

### EBNF (Extended Backus-Naur Form)
The primary input format for XGrammar. The library uses a specific flavor of EBNF to define the structural constraints of LLM generation, following the GBNF (GGML BNF) specification. It supports standard constructs (sequences, choices) and custom extensions like `TagDispatch`, `Token`, and `ExcludeToken` macros [cpp/grammar_impl.h:160-170]().
*   **Implementation**: `EBNFLexer` and `EBNFParser` process the string into a `GrammarBuilder` [cpp/grammar_parser.h:17-104]().
*   **Code Pointers**: `xgrammar::Grammar::FromEBNF` [cpp/grammar.cc:40-44](), `ParseEBNF` [cpp/grammar_parser.h:103-103]().

### Structural Tag
A high-level abstraction for defining complex structured outputs (like tool calls or reasoning blocks) without writing raw EBNF. It allows for dynamic dispatch based on triggers and handles transitions between "Any Text" and structured segments [cpp/structural_tag.h:222-235]().
*   **Implementation**: Defined as a `std::variant` of various format types (e.g., `ConstStringFormat`, `JSONSchemaFormat`, `TriggeredTagsFormat`) in `cpp/structural_tag.h` [cpp/structural_tag.h:52-72]().
*   **Code Pointers**: `xgrammar.structural_tag` [python/xgrammar/structural_tag.py:186-196](), `xgrammar::Grammar::FromStructuralTag` [cpp/grammar.cc:81-85]().

### Token Bitmask
A compressed bit-vector (using `int32_t` elements) where each bit corresponds to a token ID in the LLM's vocabulary. A `1` indicates the token is accepted by the grammar at the current state, and `0` indicates it is rejected [cpp/grammar_matcher.cc:42-45]().
*   **Implementation**: The bitmask uses `int32` for PyTorch and FFI compatibility [cpp/grammar_matcher.cc:167-170](). It is managed via `DynamicBitset` [cpp/grammar_matcher.cc:29-29]().
*   **Code Pointers**: `CheckAndGetBitmaskPtr` [cpp/grammar_matcher.cc:166-166](), `FillNextTokenBitmask` [cpp/grammar_matcher.cc:104-104]().

Sources: [cpp/structural_tag.h:52-72](), [cpp/grammar_matcher.cc:29-170](), [cpp/grammar.cc:40-85](), [cpp/grammar_impl.h:160-170](), [cpp/grammar_parser.h:17-104](), [python/xgrammar/structural_tag.py:186-196]().

---

## Data Structures

### Grammar (Internal Representation)
The internal representation of the parsed EBNF. It stores rules and grammar expressions in a CSR-style (Compressed Sparse Row) format for memory efficiency.
*   **Implementation**: `Grammar::Impl` stores expressions using an `indptr` and `data` structure [cpp/grammar_impl.h:233-234]().
*   **Code Pointers**: `Grammar` class [cpp/grammar.cc:37-37](), `GrammarBuilder` [cpp/grammar_functor.cc:26-26]().

### FSM (Finite State Machine)
XGrammar converts grammar rules into FSMs (NFAs or DFAs) to perform byte-level or token-level matching.
*   **Implementation**: FSMs use specific edge types to handle characters, rule references, and tokens [cpp/fsm.h:40-59]().
*   **Edge Types**: Includes `kCharRange`, `kRuleRef`, `kToken`, and `kExcludeToken` [cpp/fsm.h:42-58]().
*   **Storage**: Uses `CompactFSM` with `Compact2DArray` for efficient edge lookups [cpp/fsm.h:22-24]().

### AdaptiveTokenMask
A precomputed structure associated with a grammar state. It categorizes the entire vocabulary into sets of accepted, rejected, and uncertain tokens (tokens that require further simulation) [cpp/grammar_compiler.cc:135-140]().
*   **Implementation**: Managed by the `GrammarCompiler` and cached to avoid redundant bitmask computations [cpp/grammar_compiler.cc:62-84]().

### ParserState
Represents the current position of the Earley Parser within a grammar rule.
*   **Fields**: Includes `rule_id`, `sequence_id`, `element_id`, and `rule_start_pos` [cpp/earley_parser.h:44-68]().
*   **Sub-elements**: Tracks `sub_element_id` for multi-byte UTF-8 sequences and `partial_codepoint` [cpp/earley_parser.h:97-103]().

Sources: [cpp/grammar_impl.h:233-234](), [cpp/fsm.h:22-59](), [cpp/earley_parser.h:44-103](), [cpp/grammar_compiler.cc:62-140](), [cpp/grammar_functor.cc:26-26]().

---

## Algorithms

### Earley Parsing
The core algorithm used for matching strings against the grammar. It supports context-free grammars and handles recursion. XGrammar optimizes this by using FSMs for the "Scan" phase [cpp/earley_parser.cc:126-150]().
*   **Operations**: Implements `Scan`, `Predict`, and `Complete` [cpp/earley_parser.cc:126-150]().
*   **Implementation**: `EarleyParser` serves as the base for the matching engine [cpp/earley_parser.h:40-40]().

### JSON Schema to EBNF Conversion
A two-stage process that parses JSON Schema into a `SchemaSpec` IR and then generates EBNF rules.
*   **Implementation**: `JSONSchemaToGrammar` handles the conversion of JSON types into EBNF [cpp/grammar.cc:56-58](). The `JSONSchemaConverter` class is responsible for this process [cpp/json_schema_converter.cc:6-6]().
*   **Formatting**: Supports options like `max_whitespace_cnt` for generated JSON [cpp/json_schema_converter.h:92-92]().

Sources: [cpp/earley_parser.cc:126-150](), [cpp/earley_parser.h:40](), [cpp/grammar.cc:56-58](), [cpp/json_schema_converter.cc:6-6](), [cpp/json_schema_converter.h:92-92]().

---

## System Components

### GrammarCompiler
The component responsible for taking a `Grammar` and a `TokenizerInfo` and producing a `CompiledGrammar`. It precomputes `AdaptiveTokenMask` objects and manages the rule-level cache [cpp/grammar_compiler.cc:42-56]().

### GrammarMatcher
The runtime engine that tracks the state of generation. It accepts tokens/strings and fills bitmasks for the LLM [cpp/grammar_matcher.cc:3-7]().
*   **Key Methods**: `AcceptToken`, `AcceptString`, `FillNextTokenBitmask`, `Rollback` [cpp/grammar_matcher.cc:99-124]().

### TokenizerInfo
A wrapper around LLM tokenizer metadata. It provides the decoded vocabulary used to build FSM edges and bitmasks [cpp/grammar_matcher.cc:167-184]().

Sources: [cpp/grammar_compiler.cc:42-56](), [cpp/grammar_matcher.cc:3-184]().

---

## Architecture Diagrams

### From Grammar Definition to Code Entities
This diagram maps high-level input formats to the specific C++ and Python classes that handle them.

```mermaid
graph TD
    subgraph Natural_Language_User_Space
        EBNF_Str["EBNF String"]
        JSON_Schema["JSON Schema / Pydantic"]
        ST_Dict["Structural Tag Dict"]
    end

    subgraph Python_Entity_Space
        PyGrammar["xgrammar.Grammar"]
        PyCompiler["xgrammar.GrammarCompiler"]
        PyMatcher["xgrammar.GrammarMatcher"]
    end

    subgraph Cpp_Entity_Space_Core
        CppGrammar["xgrammar::Grammar::Impl"]
        GrammarBuilder["xgrammar::GrammarBuilder"]
        JSONSchemaConverter["xgrammar::JSONSchemaConverter"]
        EarleyParser["xgrammar::EarleyParser"]
    end

    EBNF_Str -->|"from_ebnf"| GrammarBuilder
    JSON_Schema -->|"from_json_schema"| JSONSchemaConverter
    ST_Dict -->|"from_structural_tag"| GrammarBuilder
    
    JSONSchemaConverter --> GrammarBuilder
    GrammarBuilder --> CppGrammar
    
    CppGrammar -->|"Compiled_by"| PyCompiler
    PyCompiler -->|"Produces"| PyMatcher
    PyMatcher -->|"Uses"| EarleyParser
```
Sources: [cpp/grammar.cc:40-85](), [cpp/grammar_functor.cc:26-26](), [cpp/earley_parser.h:40](), [cpp/json_schema_converter.cc:6-6]().

### Data Flow: Token Acceptance and Masking
This diagram illustrates how a token is processed and how the next mask is generated, bridging system logic to code symbols.

```mermaid
sequenceDiagram
    participant LLM as "LLM Inference Engine"
    participant GM as "GrammarMatcher (cpp/grammar_matcher.cc)"
    participant EP as "EarleyParser (cpp/earley_parser.cc)"
    participant FSM as "CompactFSM (cpp/fsm.h)"

    LLM->>GM: "AcceptToken(token_id)"
    GM->>EP: "Advance state"
    EP->>FSM: "Check FSMEdgeType::kToken"
    Note over EP: "Updates ParserState<br/>(rule_id, element_id)"
    
    LLM->>GM: "FillNextTokenBitmask(bitmask)"
    GM->>EP: "Get possible transitions"
    EP->>FSM: "GetEdges(state_id)"
    
    alt is uncertain
        GM->>EP: "Simulation via Scan/Predict/Complete"
    end
    
    GM->>LLM: "apply_token_bitmask_inplace(logits)"
```
Sources: [cpp/grammar_matcher.cc:95-124](), [cpp/earley_parser.cc:126-150](), [cpp/fsm.h:40-59]().

---

## Technical Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CSR Storage** | Compressed Sparse Row format used to store grammar expressions. | `grammar_expr_data_` in [cpp/grammar_impl.h:234]() |
| **TagDispatch** | A grammar expression that routes matching to different sub-rules based on triggers. | `kTagDispatch` in [cpp/grammar_impl.h:168]() |
| **Lookahead Assertion** | A constraint that requires a pattern to follow a rule without consuming it. | `lookahead_assertion_id` in [cpp/grammar_impl.h:81]() |
| **EdgeAuxData** | Auxiliary data storage for FSM edges like `kRepeatRef` or `kToken`. | `edge_aux_data_` in [cpp/fsm.h:215]() |
| **Epsilon Closure** | The set of states reachable from a given state using only epsilon transitions. | `GetEpsilonClosure` in [cpp/fsm.cc:157]() |
| **GrammarFunctor** | Base class for visitors and mutators of the BNF grammar. | `GrammarFunctor` in [cpp/grammar_functor.h:34]() |
| **RepeatEdgeRef** | View into auxiliary data for a repeat edge. | `RepeatEdgeRef` in [cpp/fsm.h:145]() |
| **Earley Parser** | The underlying engine used to handle context-free grammars. | `EarleyParser` in [cpp/earley_parser.h:40]() |
| **SubGrammarAdder** | Helper to visit a subgrammar and add its rules to a builder. | `SubGrammarAdderImpl` in [cpp/grammar_functor.cc:47]() |
| **SchemaSpec** | Intermediate Representation (IR) for JSON Schema elements. | `SchemaSpec` in [cpp/json_schema_converter.h:176]() |
| **SuffixStopInfo** | Metadata for handling dynamic termination markers (e.g. `</think>`). | `SuffixStopInfo` in [cpp/grammar_impl.h:116]() |
| **JSONFormat** | Enum specifying model-specific structured output flavors (JSON, XML variants). | `JSONFormat` in [cpp/json_schema_converter.h:196]() |
| **CaptureOccurrence** | Represents a specific instance of a captured rule during parsing. | `CaptureOccurrence` in [cpp/earley_parser.cc:38-44]() |
| **LarkToGrammar** | Converter for the Lark grammar dialect into XGrammar's internal representation. | `LarkToGrammar` in [cpp/grammar.cc:78]() |

Sources: [cpp/grammar_impl.h:81-234](), [cpp/fsm.h:145-215](), [cpp/fsm.cc:157](), [cpp/grammar_functor.cc:47](), [cpp/grammar_functor.h:34](), [cpp/earley_parser.h:40](), [cpp/json_schema_converter.h:176-204](), [cpp/earley_parser.cc:38-44](), [cpp/grammar.cc:78]().