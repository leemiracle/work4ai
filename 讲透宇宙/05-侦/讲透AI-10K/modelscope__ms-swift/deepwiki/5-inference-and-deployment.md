<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 5 Inference and Deployment · fetched 2026-11-19 -->

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Qwen3-Best-Practice.md](docs/source/BestPractices/Qwen3-Best-Practice.md)
- [docs/source/Customization/Custom-model.md](docs/source/Customization/Custom-model.md)
- [docs/source/Instruction/Inference-and-deployment.md](docs/source/Instruction/Inference-and-deployment.md)
- [docs/source_en/BestPractices/Qwen3-Best-Practice.md](docs/source_en/BestPractices/Qwen3-Best-Practice.md)
- [docs/source_en/Instruction/Inference-and-deployment.md](docs/source_en/Instruction/Inference-and-deployment.md)
- [swift/infer_engine/grpo_vllm_engine.py](swift/infer_engine/grpo_vllm_engine.py)
- [swift/infer_engine/infer_engine.py](swift/infer_engine/infer_engine.py)
- [swift/infer_engine/lmdeploy_engine.py](swift/infer_engine/lmdeploy_engine.py)
- [swift/infer_engine/sglang_engine.py](swift/infer_engine/sglang_engine.py)
- [swift/infer_engine/transformers_engine.py](swift/infer_engine/transformers_engine.py)
- [swift/infer_engine/vllm_engine.py](swift/infer_engine/vllm_engine.py)
- [tests/infer/test_prompt_usage.py](tests/infer/test_prompt_usage.py)
- [tests/infer/test_transformers_adapter_cache.py](tests/infer/test_transformers_adapter_cache.py)
- [tests/infer/test_transformers_worker.py](tests/infer/test_transformers_worker.py)

</details>



This page provides a high-level overview of the inference and deployment subsystem in `ms-swift`, covering available backend engines, command-line and programmatic inference workflows, serving architectures, rollout servers for RLHF, and sampling tools for data generation. Inference refers to using trained models to generate predictions, while deployment encompasses making models accessible for production use through OpenAI-compatible APIs or interactive web/CLI apps.

This is a parent page. For technical details, see the following child pages:
- [Inference Engines](#5.1) — Document the four backends (`TransformersEngine`, `VllmEngine`, `SglangEngine`, `LmdeployEngine`), selection via `--infer_backend`, capability matrix, `InferRequest`/`RequestConfig`, protocol definitions, adapter caching, and streaming.
- [Deployment and Serving](#5.2) — Document `swift deploy`: OpenAI-compatible endpoints, multi-adapter serving, TP/PP for serving, streaming, client examples, and `swift app` interactive mode.
- [RLHF Rollout Server](#5.3) — Document `swift rollout`, `SwiftRolloutDeploy`, `VLLMClient`, external (async) vLLM server mode, colocate mode and weight sync, agent loop / gym environments, and `RolloutTrainerMixin`.
- [Sampling and Data Generation](#5.4) — Document `swift sample`: `VanillaSampler`, `DistillSampler`, `SamplingArguments`, MCTS/rejection-sampling style workflows, and the `examples/sampler` recipes used for RFT and distillation data.

---

## 1. Overview of Inference Engines

The ms-swift inference subsystem relies on a unified `InferEngine` abstraction [swift/infer_engine/infer_engine.py:21-35]() that standardizes interaction across different underlying acceleration backends. Users can select a backend using the `--infer_backend` argument.

### Backend Capability Matrix

| Inference Acceleration Engine | OpenAI API | Multimodal | Quantized Model | Multiple LoRAs | QLoRA | Batch Inference | Parallel Techniques |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `transformers` | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/deploy/client/llm/chat/openai_client.py) | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/app/mllm.sh) | ✅ | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/infer/demo_lora.py) | ✅ | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/infer/transformers/batch_ddp.sh) | DDP/device_map |
| `vllm` | ✅ | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/infer/vllm/mllm_tp.sh) | ✅ | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/deploy/lora/server.sh) | ❌ | ✅ | TP/PP/DP |
| `sglang` | ✅ | ❌ | ✅ | ❌ | ❌ | ✅ | TP/PP/DP/EP |
| `lmdeploy` | ✅ | [✅](https://github.com/modelscope/ms-swift/blob/main/examples/infer/lmdeploy/mllm_tp.sh) | ✅ | ❌ | ❌ | ✅ | TP/DP |

Sources: [docs/source_en/Instruction/Inference-and-deployment.md:5-10]()

### Inference Engine Control Flow

The diagram below bridges natural language user inputs and configuration objects to the concrete inference engine classes.

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        User_Query["Query: 'who are you?'"]
        User_Images["Images/Videos/Audios"]
        User_Config["RequestConfig Parameters"]
    end

    subgraph "Code Entity Space: Protocol (swift/infer_engine/protocol.py)"
        IR["InferRequest(messages, images, ...)"]
        RC["RequestConfig(max_tokens, temperature, ...)"]
    end

    subgraph "Code Entity Space: Engines (swift/infer_engine/)"
        Base["InferEngine (swift/infer_engine/infer_engine.py)"]
        TE["TransformersEngine (swift/infer_engine/transformers_engine.py)"]
        VE["VllmEngine (swift/infer_engine/vllm_engine.py)"]
        SE["SglangEngine (swift/infer_engine/sglang_engine.py)"]
        LE["LmdeployEngine (swift/infer_engine/lmdeploy_engine.py)"]
    end

    User_Query --> IR
    User_Images --> IR
    User_Config --> RC

    IR --> Base
    RC --> Base

    Base --> TE
    Base --> VE
    Base --> SE
    Base --> LE

    TE -- "uses" --> TransformersGen["transformers.GenerationConfig"]
    VE -- "uses" --> VllmSampling["vllm.SamplingParams"]
```

Sources: [swift/infer_engine/protocol.py:45-210](), [swift/infer_engine/infer_engine.py:21-35](), [swift/infer_engine/transformers_engine.py:51-76](), [swift/infer_engine/vllm_engine.py:121-166](), [swift/infer_engine/sglang_engine.py:27-60](), [swift/infer_engine/lmdeploy_engine.py:39-60]()

For comprehensive details on configuring engines, protocol definitions, adapter caching, and streaming semantics, see [Inference Engines](#5.1).

---

## 2. Deployment and Serving Architecture

Deployment bridges local inference engines with production-grade serving infrastructure using `swift deploy` and `swift app`. 

### Deployment Workflow Architecture

```mermaid
graph TD
    subgraph "Client Interface Space"
        Client["OpenAI Client / Chat UI / cURL"]
    end

    subgraph "Code Entity Space: Server & Protocol (swift/deploy/)"
        FastAPIApp["FastAPI App / swift deploy CLI"]
        OpenAIEndpoints["OpenAI-Compatible Endpoints (/v1/chat/completions, /v1/models)"]
    end

    subgraph "Code Entity Space: Engine Backends"
        EngineInstance["InferEngine (TransformersEngine / VllmEngine / SglangEngine)"]
    end

    Client -- "HTTP / JSON" --> FastAPIApp
    FastAPIApp --> OpenAIEndpoints
    OpenAIEndpoints -- "Internal Async Call" --> EngineInstance
```

Sources: [swift/infer_engine/protocol.py:25-32](), [docs/source_en/Instruction/Inference-and-deployment.md:14-18]()

For details on launching API servers, multi-adapter serving, tensor/pipeline parallelism for serving, and interactive web/app modes, see [Deployment and Serving](#5.2).

---

## 3. RLHF Rollout Server

Reinforcement Learning from Human Feedback (such as GRPO training) requires high-throughput rollout generation. The framework supports specialized rollout engines and server integrations under `swift rollout`.

### RLHF Rollout Architecture

```mermaid
graph LR
    subgraph "Training Framework"
        Trainer["RolloutTrainerMixin / GRPO Trainer"]
    end

    subgraph "Rollout Engine Space"
        GRPOEngine["GRPOVllmEngine (swift/infer_engine/grpo_vllm_engine.py)"]
        VClient["VLLMClient / SwiftRolloutDeploy"]
    end

    Trainer -- "Dispatches Rollout Request" --> GRPOEngine
    Trainer -- "Async RPC / HTTP" --> VClient
    GRPOEngine -- "RolloutOutput" --> Trainer
    VClient -- "External Generation" --> Trainer
```

Sources: [swift/infer_engine/grpo_vllm_engine.py:25-96](), [swift/infer_engine/protocol.py:128-158]()

For details on `swift rollout`, `SwiftRolloutDeploy`, colocate vs. asynchronous vLLM server modes, and weight synchronization, see [RLHF Rollout Server](#5.3).

---

## 4. Sampling and Data Generation

For constructing Supervised Fine-Tuning (SFT) datasets, data distillation, and RFT workflows, ms-swift provides `swift sample`. This tool wraps inference engines to batch-process datasets, generating reasoning traces or distilled outputs.

For details on `VanillaSampler`, `DistillSampler`, `SamplingArguments`, and rejection-sampling pipelines, see [Sampling and Data Generation](#5.4).

Sources: [docs/source_en/BestPractices/Qwen3-Best-Practice.md:118-132]()

---

