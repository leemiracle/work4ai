<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile.user](docker/Dockerfile.user)
- [docs/source/_ext/llmapi_config_telemetry.py](docs/source/_ext/llmapi_config_telemetry.py)
- [docs/source/_static/custom.css](docs/source/_static/custom.css)
- [docs/source/_static/switcher.json](docs/source/_static/switcher.json)
- [docs/source/commands/trtllm-serve/index.rst](docs/source/commands/trtllm-serve/index.rst)
- [docs/source/commands/trtllm-serve/render-endpoints.md](docs/source/commands/trtllm-serve/render-endpoints.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/developer-guide/telemetry.md](docs/source/developer-guide/telemetry.md)
- [docs/source/features/visual-generation.md](docs/source/features/visual-generation.md)
- [docs/source/helper.py](docs/source/helper.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/quick-start-guide.md](docs/source/quick-start-guide.md)
- [examples/constraints.txt](examples/constraints.txt)
- [scripts/cuda_driver_stub.py](scripts/cuda_driver_stub.py)
- [tensorrt_llm/__init__.py](tensorrt_llm/__init__.py)
- [tensorrt_llm/_torch/attention/__init__.py](tensorrt_llm/_torch/attention/__init__.py)
- [tensorrt_llm/_torch/attention/backends/fmha/flashinfer_sparse_mla.py](tensorrt_llm/_torch/attention/backends/fmha/flashinfer_sparse_mla.py)
- [tensorrt_llm/_torch/attention/rotary_embedding.py](tensorrt_llm/_torch/attention/rotary_embedding.py)
- [tensorrt_llm/_torch/moe/fused_moe/deep_ep_utils.py](tensorrt_llm/_torch/moe/fused_moe/deep_ep_utils.py)
- [tensorrt_llm/_torch/pyexecutor/sampler/__init__.py](tensorrt_llm/_torch/pyexecutor/sampler/__init__.py)
- [tensorrt_llm/_torch/visual_gen/modules/__init__.py](tensorrt_llm/_torch/visual_gen/modules/__init__.py)
- [tensorrt_llm/commands/_telemetry.py](tensorrt_llm/commands/_telemetry.py)
- [tensorrt_llm/inputs/tokenization.py](tensorrt_llm/inputs/tokenization.py)
- [tensorrt_llm/serve/__init__.py](tensorrt_llm/serve/__init__.py)
- [tensorrt_llm/serve/render/trtllm-render](tensorrt_llm/serve/render/trtllm-render)
- [tensorrt_llm/usage/__init__.py](tensorrt_llm/usage/__init__.py)
- [tensorrt_llm/usage/config.py](tensorrt_llm/usage/config.py)
- [tensorrt_llm/usage/llmapi_config.py](tensorrt_llm/usage/llmapi_config.py)
- [tensorrt_llm/usage/schema.py](tensorrt_llm/usage/schema.py)
- [tensorrt_llm/usage/schemas/README.md](tensorrt_llm/usage/schemas/README.md)
- [tensorrt_llm/usage/schemas/trtllm_usage_event_schema.json](tensorrt_llm/usage/schemas/trtllm_usage_event_schema.json)
- [tensorrt_llm/usage/usage_lib.py](tensorrt_llm/usage/usage_lib.py)
- [tensorrt_llm/version.py](tensorrt_llm/version.py)
- [tensorrt_llm/visual_gen/__init__.py](tensorrt_llm/visual_gen/__init__.py)
- [tests/unittest/_torch/attention/sparse/deepseek_v4/test_compressor_module.py](tests/unittest/_torch/attention/sparse/deepseek_v4/test_compressor_module.py)
- [tests/unittest/_torch/attention/sparse/dsa/test_dsa_fp4_indexer.py](tests/unittest/_torch/attention/sparse/dsa/test_dsa_fp4_indexer.py)
- [tests/unittest/_torch/attention/test_package_exports.py](tests/unittest/_torch/attention/test_package_exports.py)
- [tests/unittest/llmapi/apps/test_render_standalone.py](tests/unittest/llmapi/apps/test_render_standalone.py)
- [tests/unittest/llmapi/test_llm_telemetry.py](tests/unittest/llmapi/test_llm_telemetry.py)
- [tests/unittest/llmapi/test_llm_telemetry_payload.py](tests/unittest/llmapi/test_llm_telemetry_payload.py)
- [tests/unittest/others/test_lazy_getattr_errors.py](tests/unittest/others/test_lazy_getattr_errors.py)
- [tests/unittest/scripts/test_serve_schema_packaging.py](tests/unittest/scripts/test_serve_schema_packaging.py)
- [tests/unittest/usage/test_cli_telemetry.py](tests/unittest/usage/test_cli_telemetry.py)
- [tests/unittest/usage/test_config.py](tests/unittest/usage/test_config.py)
- [tests/unittest/usage/test_e2e_capture.py](tests/unittest/usage/test_e2e_capture.py)
- [tests/unittest/usage/test_llmapi_config_capture.py](tests/unittest/usage/test_llmapi_config_capture.py)
- [tests/unittest/usage/test_llmapi_model_sequences.py](tests/unittest/usage/test_llmapi_model_sequences.py)
- [tests/unittest/usage/test_reporter.py](tests/unittest/usage/test_reporter.py)
- [tests/unittest/usage/test_schema.py](tests/unittest/usage/test_schema.py)
- [tests/unittest/usage/test_transport.py](tests/unittest/usage/test_transport.py)

</details>



## Purpose and Scope

TensorRT-LLM is NVIDIA's comprehensive library for accelerating and optimizing inference performance for large language models (LLMs) and visual generation models on NVIDIA GPUs [README.md:3-5](). This page introduces its purpose, architecture overview, key features, and major subsystems. The current version is `1.4.0rc2` [tensorrt_llm/version.py:15-15]().

As a parent page, this document provides a high-level summary and links to child pages for detailed information:
- For repository structure and documentation organization, see [Repository Layout and Documentation Map](#1.1).
- For contribution workflows, coding standards, and ownership policies, see [Contributing, Coding Guidelines, and Code Ownership](#1.2).

Sources: [README.md:3-5](), [tensorrt_llm/version.py:15-15]()

---

## Core Capabilities and Features

TensorRT-LLM delivers state-of-the-art inference performance across various NVIDIA GPU architectures (such as Hopper and Blackwell) through specialized optimization features [README.md:19-53]():

- **Pythonic LLM API:** A high-level interface (`tensorrt_llm.llmapi.llm.LLM`) that simplifies model initialization, configuration, and offline/online inference [tensorrt_llm/__init__.py:88-88]().
- **Visual Generation API:** Provides a similar interface (`tensorrt_llm.visual_gen.visual_gen.VisualGen`) for diffusion-based image and video generation [tensorrt_llm/__init__.py:100-100]().
- **In-Flight Batching and Paged Attention:** Dynamically schedules request context prefill and token generation phases to maximize GPU utilization and reduce latency [docs/source/features/paged-attention-ifb-scheduler.md]() [README.md:42]().
- **Advanced Quantization:** Native support for FP8 (Hopper) and FP4 (Blackwell) data formats alongside block-scale quantization and weight scale management [docs/source/features/quantization.md]() [README.md:34-46]().
- **Speculative Decoding:** Accelerates generation using algorithms like EAGLE3, Multi-Token Prediction (MTP), and NGram [docs/source/features/speculative-decoding.md]() [README.md:47]().
- **Disaggregated Serving:** Splits prefill and decode compute phases across separate GPU instances for optimal throughput and resource isolation [docs/source/features/disagg-serving.md]() [README.md:53]().

Sources: [README.md:13-53](), [docs/source/index.rst:1-57](), [tensorrt_llm/__init__.py:88-88](), [tensorrt_llm/__init__.py:100-100]()

---

## System Architecture and Major Subsystems

TensorRT-LLM adopts a modular design bridging natural language requirements and user interfaces with lower-level PyTorch components, custom CUDA kernels, and distributed runtimes.

### Diagram: Architecture Mapping (Natural Language to Code Entity Space)
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAPI["User LLM API and Serving"]
        CLI["Command-Line Interfaces"]
        VisualGen["Visual Generation Pipeline"]
    end

    subgraph "Code Entity Space"
        LLMClass["tensorrt_llm.llmapi.LLM"]
        CommandsMod["tensorrt_llm.commands"]
        VisualGenClass["tensorrt_llm.visual_gen.VisualGen"]
        PyExecutor["tensorrt_llm._torch.pyexecutor.py_executor.PyExecutor"]
        ModelRegistry["tensorrt_llm._torch.models"]
        AttentionBackend["tensorrt_llm._torch.attention"]
        QuantModule["tensorrt_llm.quantization"]
    end

    UserAPI --> LLMClass
    CLI --> CommandsMod
    VisualGen --> VisualGenClass

    LLMClass --> PyExecutor
    PyExecutor --> ModelRegistry
    ModelRegistry --> AttentionBackend
    ModelRegistry --> QuantModule
```
Sources: [tensorrt_llm/__init__.py:88-88](), [tensorrt_llm/__init__.py:100-100](), [tensorrt_llm/__init__.py:71-71](), [tensorrt_llm/__init__.py:73-73](), [tensorrt_llm/__init__.py:74-74](), [tensorrt_llm/__init__.py:75-75]()

### Subsystem Summary Table

| Subsystem | Responsibilities | Key Code Modules |
|-----------|------------------|------------------|
| **LLM API & Serving** | User-facing inference interface, OpenAI-compatible server, and disaggregated roles. | `tensorrt_llm.llmapi`, `tensorrt_llm.serve` |
| **Visual Generation** | Diffusion-based image and video generation pipelines. | `tensorrt_llm.visual_gen` |
| **Model Architecture** | Causal LM classes, decoder layers, normalization, linear layers, and checkpoints. | `tensorrt_llm._torch.models` |
| **Execution Runtime** | PyTorch-based execution engine, scheduling, KV cache management, and sampling. | `tensorrt_llm._torch.pyexecutor` |
| **Attention & Kernels** | Pluggable attention backends (TRTLLM, FlashInfer) and custom CUDA operators. | `tensorrt_llm._torch.attention`, `cpp/tensorrt_llm/thop` |
| **Quantization & MoE** | FP8/FP4 quantization schemes, scale management, and expert parallel routing. | `tensorrt_llm.quantization`, `tensorrt_llm.moe` |

Sources: [docs/source/index.rst:60-96](), [README.md:13-53](), [tensorrt_llm/__init__.py:88-88](), [tensorrt_llm/__init__.py:100-100](), [tensorrt_llm/__init__.py:71-71](), [tensorrt_llm/__init__.py:73-73](), [tensorrt_llm/__init__.py:74-74](), [tensorrt_llm/__init__.py:75-75]()

---

## Execution Flow

The end-to-end execution flow connects user prompts through the Python LLM API to the runtime executor, model engines, and hardware-accelerated kernels.

### Diagram: Execution Flow to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Prompt Submission"]
        GenerationLoop["Token Generation"]
    end

    subgraph "Code Entity Space"
        LLMGen["tensorrt_llm.LLM.generate"]
        Executor["tensorrt_llm._torch.pyexecutor.py_executor.PyExecutor"]
        Scheduler["RequestQueue and Scheduler"]
        ModelEngine["tensorrt_llm._torch.models.DecoderModelForCausalLM"]
        Sampler["tensorrt_llm._torch.pyexecutor.sampler.Sampler"]
    end

    Prompt --> LLMGen
    LLMGen --> Executor
    Executor --> Scheduler
    Scheduler --> ModelEngine
    ModelEngine --> Sampler
    Sampler --> GenerationLoop
```
Sources: [tensorrt_llm/__init__.py:88-88](), [docs/source/index.rst:60-96]()

---

## Child Pages

- [Repository Layout and Documentation Map](#1.1) — Maps top-level directories (`tensorrt_llm/`, `cpp/`, `tests/`, `examples/`, `docs/`, `jenkins/`, etc.) to subsystems and explains Sphinx doc organization.
- [Contributing, Coding Guidelines, and Code Ownership](#1.2) — Documents contribution workflows, coding rules, pre-commit configurations, and code ownership.

Sources: [docs/source/index.rst:17-30](), [README.md:3-40]()

---

