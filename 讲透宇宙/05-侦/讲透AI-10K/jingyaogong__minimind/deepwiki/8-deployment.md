<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind · page 8 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/convert_model.py](scripts/convert_model.py)
- [scripts/serve_openai_api.py](scripts/serve_openai_api.py)
- [scripts/web_demo.py](scripts/web_demo.py)

</details>





This page provides an overview of the deployment ecosystem for MiniMind models. It covers the transition from raw PyTorch training checkpoints to production-ready formats, API serving, and integration with popular third-party inference engines.

## Overview

MiniMind deployment follows a structured path from training outputs to user-facing applications. The process involves format conversion for ecosystem compatibility, followed by serving via native scripts or specialized inference engines.

```mermaid
graph TD
    subgraph "Training_Space"
        [PTH]:::code --> [LORA]:::code
        [PTH] -- "train_*.py" --> [CONV]
        [LORA] -- "train_lora.py" --> [MERGE]
    end

    subgraph "Conversion_Logic"
        [CONV]:::file["scripts/convert_model.py"]
        [MERGE]:::func["merge_lora()"]
    end

    subgraph "Deployment_Formats"
        [HF]:::format["Transformers Format"]
        [QWEN]:::format["Qwen3/Qwen3-MoE Format"]
        [GGUF]:::format["GGUF (llama.cpp)"]
    end

    subgraph "Serving_Layer"
        [API]:::file["serve_openai_api.py"]
        [WEB]:::file["web_demo.py"]
        [ENGINES]:::engine["Third-Party Engines"]
    end

    [PTH] --> [CONV]
    [LORA] --> [MERGE]
    [MERGE] --> [CONV]
    [CONV] --> [HF]
    [CONV] --> [QWEN]
    [HF] --> [API]
    [HF] --> [WEB]
    [QWEN] --> [ENGINES]
    [ENGINES] --> [GGUF]

    classDef code font-family:monospace;
    classDef file font-family:monospace,stroke-dasharray: 5 5;
    classDef func font-family:monospace,font-style:italic;
    classDef format font-weight:bold;
```
**Diagram: Deployment Flow from Training to Serving**

Sources: [README.md:85-97](), [scripts/convert_model.py:1-15]()

---

## [OpenAI-Compatible API](#8.1)

MiniMind includes a production-ready API server implemented in `serve_openai_api.py`. This server uses **FastAPI** to expose endpoints that strictly follow the OpenAI Chat Completions specification.

### Key Features
*   **Protocol Compatibility**: Supports `/v1/chat/completions` and `/v1/models` [scripts/serve_openai_api.py:252]().
*   **Advanced Fields**: Implemented via the `ChatRequest` model, it supports `reasoning_content` for thinking models, `tool_calls` for agentic workflows, and an `open_thinking` toggle [scripts/serve_openai_api.py:46-78]().
*   **Streaming**: Supports Server-Sent Events (SSE) for real-time response generation via `generate_stream_response` [scripts/serve_openai_api.py:105-173](). The `CustomStreamer` class facilitates this streaming [scripts/serve_openai_api.py:71-79]().
*   **LoRA Support**: Can dynamically load LoRA weights during startup using the `apply_lora` and `load_lora` utilities [scripts/serve_openai_api.py:41-43]().

For implementation details and client examples, see [OpenAI-Compatible API](#8.1).

Sources: [scripts/serve_openai_api.py:1-252](), [README.md:127-128]()

---

## [Model Format Conversion](#8.2)

The `scripts/convert_model.py` utility is the bridge between the native MiniMind training environment and the broader LLM ecosystem.

### Conversion Modes
1.  **MiniMind Transformers**: Converts native `.pth` to a format compatible with the project's custom `MiniMindForCausalLM` via `convert_torch2transformers_minimind` [scripts/convert_model.py:16-34]().
2.  **Qwen3 Compatibility**: The `convert_torch2transformers` function maps MiniMind weights to `Qwen3Config` and `Qwen3ForCausalLM` (or MoE variants). This is critical for using third-party tools like `vLLM` or `llama.cpp` [scripts/convert_model.py:40-81]().
3.  **LoRA Merging**: The `convert_merge_base_lora` function utilizes `merge_lora` to combine base model weights with low-rank adapters into a single static checkpoint [scripts/convert_model.py:105-112]().

For mapping tables and conversion commands, see [Model Format Conversion](#8.2).

Sources: [scripts/convert_model.py:1-125](), [README.md:129-130]()

---

## [Third-Party Inference Engines](#8.3)

By converting models to the Qwen3-compatible format, MiniMind gains access to highly optimized inference runtimes.

| Engine | Primary Use Case | Format Required |
| :--- | :--- | :--- |
| **Ollama** | Local desktop deployment | GGUF |
| **vLLM** | High-throughput server serving | Transformers (Qwen3) |
| **llama.cpp** | Edge devices & CPU inference | GGUF |
| **MNN** | Mobile (iOS/Android) deployment | MNN optimized |
| **sglang** | High-speed rollout for RL training | Transformers |

### System Integration
The project provides a `RolloutEngine` abstraction in `model/rollout_engine.py` to switch between native PyTorch generation (`TorchRolloutEngine`) and high-performance backends like `SGLangRolloutEngine` during reinforcement learning [model/rollout_engine.py:56-111]().

For setup guides for each engine, see [Third-Party Inference Engines](#8.3).

Sources: [README.md:152-158](), [model/rollout_engine.py:1-120]()

---

## [Production Deployment](#8.4)

Deploying MiniMind in a production environment requires considerations for precision, model registry, and hosting infrastructure.

### Deployment Architecture

```mermaid
graph LR
    subgraph "Registry"
        [MS]:::node["ModelScope (gongjy/MiniMind-3)"]
        [HF]:::node["HuggingFace (jingyaogong/minimind-3)"]
    end

    subgraph "Inference_Node"
        [GPU]:::hw["GPU (3090/4090)"]
        [VLLM_SRV]:::srv["vLLM / sglang Server"]
        [COLL]:::srv["Collector / Logger"]
    end

    subgraph "Application"
        [UI]:::app["Open-WebUI / Dify"]
        [CLIENT]:::app["chat_api.py / SDK"]
    end

    [MS] -- "Download" --> [GPU]
    [HF] -- "Download" --> [GPU]
    [GPU] --- [VLLM_SRV]
    [VLLM_SRV] -- "OpenAI API" --> [UI]
    [VLLM_SRV] -- "OpenAI API" --> [CLIENT]
    [VLLM_SRV] --> [COLL]

    classDef node font-style:italic;
    classDef hw font-weight:bold;
    classDef srv font-family:monospace;
    classDef app font-family:monospace;
```
**Diagram: Production Serving Infrastructure**

### Best Practices
*   **Precision**: Use `torch.float16` or `bfloat16` for serving to maintain numerical stability during weight conversion [scripts/convert_model.py:16,40]().
*   **Quantization**: Utilize `llama.cpp` for 4-bit or 8-bit quantization to run MiniMind on hardware with <1GB VRAM [README.md:92]().
*   **Hosting**: Recommended platforms include ModelScope and HuggingFace for weight distribution [README.md:53-68]().

For detailed configuration templates, see [Production Deployment](#8.4).

Sources: [README.md:34-42](), [scripts/convert_model.py:16-40]()

---

