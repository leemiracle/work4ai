<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-llm · page 2 Getting Started · fetched 2026-11-18 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/img/project-workflow.svg](docs/_static/img/project-workflow.svg)
- [docs/community/guideline.rst](docs/community/guideline.rst)
- [docs/compilation/compile_models.rst](docs/compilation/compile_models.rst)
- [docs/compilation/convert_weights.rst](docs/compilation/convert_weights.rst)
- [docs/compilation/define_new_models.rst](docs/compilation/define_new_models.rst)
- [docs/deploy/cli.rst](docs/deploy/cli.rst)
- [docs/deploy/ios.rst](docs/deploy/ios.rst)
- [docs/deploy/mlc_chat_config.rst](docs/deploy/mlc_chat_config.rst)
- [docs/deploy/python_engine.rst](docs/deploy/python_engine.rst)
- [docs/get_started/introduction.rst](docs/get_started/introduction.rst)
- [docs/get_started/quick_start.rst](docs/get_started/quick_start.rst)
- [docs/index.rst](docs/index.rst)
- [examples/python/sample_mlc_engine.py](examples/python/sample_mlc_engine.py)
- [python/mlc_llm/__init__.py](python/mlc_llm/__init__.py)
- [python/mlc_llm/cli/delivery.py](python/mlc_llm/cli/delivery.py)
- [python/mlc_llm/support/auto_config.py](python/mlc_llm/support/auto_config.py)
- [python/mlc_llm/support/constants.py](python/mlc_llm/support/constants.py)
- [python/mlc_llm/support/download_cache.py](python/mlc_llm/support/download_cache.py)
- [python/mlc_llm/testing/__init__.py](python/mlc_llm/testing/__init__.py)
- [python/mlc_llm/testing/pytest_utils.py](python/mlc_llm/testing/pytest_utils.py)
- [tests/python/serve/test_serve_engine_rnn.py](tests/python/serve/test_serve_engine_rnn.py)

</details>



## Purpose and Scope

This page provides a technical guide for installing and using MLC LLM. It covers the installation of prebuilt nightly wheels, verification of the environment, and running initial inferences using the `MLCEngine` Python API and CLI tools. This guide also points to specialized workflows for mobile (Android/iOS) and Web deployment.

Sources: [docs/index.rst:9-30](), [docs/get_started/quick_start.rst:4-10]()

---

## Installation

MLC LLM is distributed via `pip` as prebuilt nightly wheels. The installation requires two main components: the `mlc-llm` package (runtime and CLI) and the `mlc-ai` package (TVM Unity compiler backend).

### Recommended Environment
It is highly recommended to use an isolated `conda` environment to manage dependencies.

```bash
conda create --name mlc-llm python=3.11
conda activate mlc-llm
```

### Installing Prebuilt Wheels
Select the command corresponding to your operating system and hardware accelerator:

| Platform | Command |
|----------|---------|
| **Linux (CUDA 12.1)** | `pip install --pre -U -f https://mlc.ai/wheels mlc-llm-nightly-cu121 mlc-ai-nightly-cu121` |
| **macOS (Metal)** | `pip install --pre -U -f https://mlc.ai/wheels mlc-llm-nightly-cpu mlc-ai-nightly-cpu` |
| **Windows (Vulkan)** | `pip install --pre -U -f https://mlc.ai/wheels mlc-llm-nightly-cpu mlc-ai-nightly-cpu` |

### Verification
Verify the installation by checking the package path and the CLI help message:

```bash
# Verify Python Package
python -c "import mlc_llm; print(mlc_llm.__path__)"

# Verify CLI
mlc_llm --help
```
If the command `mlc_llm` is not found, use `python -m mlc_llm --help`.

Sources: [docs/get_started/introduction.rst:17-31](), [docs/compilation/compile_models.rst:43-70](), [docs/deploy/cli.rst:12-23]()

---

## First Inference with MLCEngine

The `MLCEngine` class provides a high-performance Python interface that is synchronous and aligns with the OpenAI API protocol. For concurrent request batching, `AsyncMLCEngine` is used.

### Basic Python Inference
This example demonstrates running a 4-bit quantized Llama-3 model. MLC LLM will automatically download the weights from Hugging Face and JIT-compile the model library if it is not found in the local cache.

```python
from mlc_llm import MLCEngine

# 1. Initialize the engine with a model string or local path
model = "HF://mlc-ai/Llama-3-8B-Instruct-q4f16_1-MLC"
engine = MLCEngine(model)

# 2. Run chat completion (Streaming)
for response in engine.chat.completions.create(
    messages=[{"role": "user", "content": "What is the meaning of life?"}],
    model=model,
    stream=True,
):
    for choice in response.choices:
        print(choice.delta.content, end="", flush=True)

# 3. Clean up
engine.terminate()
```

### Data Flow and Component Interaction
The following diagram maps the Python API calls to the underlying C++ entities and data structures.

**MLCEngine to C++ Core Mapping**

```mermaid
graph TD
    subgraph "Python Space"
        PY_ENG["MLCEngine (mlc_llm/serve/engine.py)"]
        ASYNC_ENG["AsyncMLCEngine (mlc_llm/serve/async_engine.py)"]
        FFI["JSONFFIEngine (mlc_llm/chat_module.py)"]
    end

    subgraph "C++ Entity Space"
        CPP_ENG["ThreadedEngine (cpp/serve/threaded_engine.cc)"]
        ACTION["EngineAction (cpp/serve/engine_actions.cc)"]
        STATE["EngineState (cpp/serve/engine_state.cc)"]
        MODEL["Model (cpp/serve/model.cc)"]
    end

    PY_ENG -->|FFI Call| FFI
    ASYNC_ENG -->|FFI Call| FFI
    FFI -->|JSON Request| CPP_ENG
    CPP_ENG -->|Step()| ACTION
    ACTION -->|Update| STATE
    ACTION -->|Compute| MODEL
```

Sources: [docs/get_started/introduction.rst:93-118](), [docs/deploy/python_engine.rst:35-63](), [python/mlc_llm/serve/engine.py:1-50](), [python/mlc_llm/chat_module.py:1-100]()

---

## Running the Chat CLI

The Chat CLI is a convenient tool for interactive testing. It supports multi-GPU execution via tensor parallelism.

```bash
# Basic usage
mlc_llm chat HF://mlc-ai/Llama-3-8B-Instruct-q4f16_1-MLC

# Multi-GPU (e.g., 2 GPUs)
mlc_llm chat HF://mlc-ai/Llama-3-8B-Instruct-q4f16_1-MLC --overrides "tensor_parallel_shards=2"
```

### CLI Execution Logic
When running `mlc_llm chat`, the system undergoes three phases:
1. **Weight Download**: Fetches pre-quantized weights from Hugging Face and stores them in `~/.cache/mlc_llm`.
2. **JIT Compilation**: Uses TVM to generate the binary model library (`.so` or `.dylib`).
3. **Runtime Initialization**: Launches the `JSONFFIEngine` to handle the interactive loop.

Sources: [docs/get_started/introduction.rst:32-70](), [docs/deploy/cli.rst:25-64](), [python/mlc_llm/support/constants.py:26-46]()

---

## Platform-Specific Guides

MLC LLM supports a wide range of deployment targets beyond the standard Python/CLI environment.

### Mobile Deployment
*   **iOS**: Requires Xcode, Rust (for tokenizers), and CMake. Use the `mlc_llm package` command to generate the `libmlc_llm.a` and model libraries.
*   **Android**: Requires Android NDK and Rust. The workflow involves generating an APK that bundles the model library or downloads weights at runtime.

### Web Deployment
*   **WebGPU**: Models are compiled to WASM and WebGPU shaders. The runtime is delivered via the `WebLLM` package, which consumes `.wasm` libraries and quantized weights.

### REST Serving
The `mlc_llm serve` command launches a FastAPI server that provides OpenAI-compatible endpoints.

```bash
mlc_llm serve HF://mlc-ai/Llama-3-8B-Instruct-q4f16_1-MLC
```

**Deployment Pipeline Diagram**

```mermaid
graph LR
    subgraph "Compilation (mlc_llm compile)"
        TIR["TVM TIR/Relax"]
        PASS["Compiler Passes"]
    end

    subgraph "Artifacts"
        LIB["Model Library (.so/.wasm/.a)"]
        WEIGHTS["Quantized Weights (.bin)"]
        CONFIG["mlc-chat-config.json"]
    end

    subgraph "Targets"
        S_CLI["CLI / Python API"]
        S_SRV["REST Server (FastAPI)"]
        S_IOS["iOS (Swift/ObjC++)"]
        S_AND["Android (Java/JNI)"]
        S_WEB["Web (WebGPU/WASM)"]
    end

    TIR --> PASS
    PASS --> LIB
    LIB --> S_CLI & S_SRV & S_IOS & S_AND & S_WEB
    WEIGHTS --> S_CLI & S_SRV & S_IOS & S_AND & S_WEB
    CONFIG --> S_CLI & S_SRV & S_IOS & S_AND & S_WEB
```

Sources: [docs/deploy/ios.rst:54-95](), [docs/deploy/rest.rst:1-20](), [docs/deploy/cli.rst:1-10](), [docs/compilation/compile_models.rst:1-29]()

---

