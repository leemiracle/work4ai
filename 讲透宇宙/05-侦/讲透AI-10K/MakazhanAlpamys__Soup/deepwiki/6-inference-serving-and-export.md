<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 6 Inference, Serving, and Export · fetched 2026-11-19 -->

# Inference, Serving, and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [src/soup_cli/commands/export.py](src/soup_cli/commands/export.py)
- [src/soup_cli/commands/serve.py](src/soup_cli/commands/serve.py)
- [src/soup_cli/utils/deepspeed.py](src/soup_cli/utils/deepspeed.py)
- [src/soup_cli/utils/vllm.py](src/soup_cli/utils/vllm.py)
- [tests/test_deepspeed.py](tests/test_deepspeed.py)
- [tests/test_issue144_gguf_export.py](tests/test_issue144_gguf_export.py)
- [tests/test_issue332_vllm_prompt.py](tests/test_issue332_vllm_prompt.py)
- [tests/test_issue336_deepspeed_lora.py](tests/test_issue336_deepspeed_lora.py)
- [tests/test_multi_gpu.py](tests/test_multi_gpu.py)
- [tests/test_v07135.py](tests/test_v07135.py)
- [tests/test_vllm_serve.py](tests/test_vllm_serve.py)

</details>



This section covers the post-training lifecycle of models within the Soup ecosystem. Once a model has been fine-tuned, Soup provides a suite of tools for high-performance serving, batch inference, and cross-platform export. The system supports multiple inference backends (transformers, vLLM, SGLang, MII), quantization formats (GGUF, AWQ, GPTQ, ONNX, TensorRT-LLM), and automated deployment pipelines to local providers like Ollama.

### Architectural Overview

The following diagram illustrates the transition from a trained model artifact to a deployed inference endpoint or exported format.

#### Post-Training Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / JSONL"]
        Response["Model Response"]
    end

    subgraph "Code Entity Space"
        CLI_Serve["soup serve (commands/serve.py)"]
        CLI_Export["soup export (commands/export.py)"]
        CLI_Infer["soup infer (commands/infer.py)"]
        
        VLLM_Backend["vLLM Engine (utils/vllm.py)"]
        TR_Backend["Transformers Backend"]
        
        GGUF_Conv["convert_hf_to_gguf.py (llama.cpp)"]
        
        CLI_Serve --> TR_Backend
        CLI_Serve --> VLLM_Backend
        CLI_Export --> GGUF_Conv
        CLI_Infer --> TR_Backend
    end

    UserPrompt --> CLI_Serve
    UserPrompt --> CLI_Infer
    TR_Backend --> Response
    VLLM_Backend --> Response
    GGUF_Conv --> Artifact[".gguf File"]
```
**Sources:** [src/soup_cli/commands/serve.py:1-20]() | [src/soup_cli/commands/export.py:1-30]() | [src/soup_cli/commands/infer.py:1-20]() | [src/soup_cli/utils/vllm.py:1-15]()

---

### Model Serving (`soup serve`)

The `soup serve` command instantiates an OpenAI-compatible API server. It supports multiple backends to balance compatibility and throughput.

*   **Backends:** Defaults to `transformers`, but supports `vllm`, `sglang`, and `mii` for high-throughput production environments [src/soup_cli/commands/serve.py:106-110]().
*   **Multi-Adapter Serving:** Supports hot-swapping and multi-tenant serving via the `--adapters` flag [src/soup_cli/commands/serve.py:145-149]().
*   **Optimization Features:** Includes speculative decoding (`--speculative-decoding`), prefix caching for RAG workloads (`--prefix-cache`), and structured output via JSON schema or Regex [src/soup_cli/commands/serve.py:135-174]().
*   **Monitoring:** Provides a live continuous-batching dashboard and a `/metrics` endpoint for observability [src/soup_cli/commands/serve.py:175-179]().

For details, see [Model Serving (soup serve)](#6.1).

**Sources:** [src/soup_cli/commands/serve.py:68-220]() | [docs/commands.md:63-78]()

---

### Model Export and Quantization

The `soup export` subsystem handles the conversion of PyTorch models (and LoRA adapters) into deployment-ready formats.

| Format | Tooling / Dependency | Key Capabilities |
| :--- | :--- | :--- |
| **GGUF** | `llama.cpp` | Multi-tier quantization (`q4_k_m`, `q8_0`), BitNet 1.58-bit `TQ1_0` support [src/soup_cli/commands/export.py:220-225](). |
| **AWQ / GPTQ** | `AutoAWQ` / `AutoGPTQ` | 4-bit and 8-bit weight quantization with calibration data [src/soup_cli/commands/export.py:86-105](). |
| **ONNX** | `optimum` | Cross-platform execution for text-generation or feature-extraction [src/soup_cli/commands/export.py:71-75](). |
| **TensorRT-LLM** | `tensorrt_llm` | NVIDIA-optimized high-throughput GPU inference [src/soup_cli/commands/export.py:179-182](). |
| **TorchAO** | `torchao` | Post-Training Quantization (PTQ) including Float8 and Int4 [src/soup_cli/commands/export.py:23-25](). |

#### Export Lifecycle Entity Map
```mermaid
graph LR
    subgraph "Code Entity Space"
        ExportCMD["export() (commands/export.py)"]
        MergeLogic["soup merge logic"]
        QuantLogic["_run_quantize() (commands/export.py)"]
        
        subgraph "Backends"
            GGUF["GGUF_QUANT_TYPES"]
            AWQ["_export_awq()"]
            ONNX["_export_onnx()"]
        end
    end

    Adapter[LoRA Adapter] --> MergeLogic
    MergeLogic --> ExportCMD
    ExportCMD --> QuantLogic
    QuantLogic --> GGUF
    QuantLogic --> AWQ
    QuantLogic --> ONNX
```
**Sources:** [src/soup_cli/commands/export.py:18-53]() | [docs/serving-and-export.md:32-64]()

For details, see [Model Export and Quantization](#6.2).

---

### Distributed Infrastructure

For large-scale inference and training, Soup integrates with distributed orchestration frameworks.

*   **DeepSpeed & FSDP2:** Soup manages multi-GPU orchestration, specifically addressing issues like empty parameter groups in LoRA+DeepSpeed runs [tests/test_issue336_deepspeed_lora.py:6-16]().
*   **Hardware-Aware Configs:** The `resolve_deepspeed_config` utility automatically adjusts settings like `zero_hpz_partition_size` based on the available GPU count [src/soup_cli/utils/deepspeed.py]() | [tests/test_issue336_deepspeed_lora.py:135-160]().

For details, see [Distributed Training (DeepSpeed and FSDP2)](#6.3).

---

### Specialized Platforms (Apple Silicon)

Soup provides dedicated support for Apple Silicon via the MLX backend, allowing for memory-efficient SFT, DPO, and GRPO on Mac hardware.

For details, see [MLX Backend (Apple Silicon)](#6.4).

**Sources:** [docs/commands.md:47-48]() | [src/soup_cli/commands/export.py:27-28]()

---

