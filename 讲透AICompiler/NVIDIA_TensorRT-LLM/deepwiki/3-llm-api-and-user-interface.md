<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 3 LLM API and User Interface · fetched 2026-11-17 -->

# LLM API and User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorrt_llm/_torch/model_config.py](tensorrt_llm/_torch/model_config.py)
- [tensorrt_llm/_torch/pyexecutor/_util.py](tensorrt_llm/_torch/pyexecutor/_util.py)
- [tensorrt_llm/_torch/pyexecutor/llm_request.py](tensorrt_llm/_torch/pyexecutor/llm_request.py)
- [tensorrt_llm/_torch/pyexecutor/model_engine.py](tensorrt_llm/_torch/pyexecutor/model_engine.py)
- [tensorrt_llm/_torch/pyexecutor/py_executor.py](tensorrt_llm/_torch/pyexecutor/py_executor.py)
- [tensorrt_llm/_torch/pyexecutor/py_executor_creator.py](tensorrt_llm/_torch/pyexecutor/py_executor_creator.py)
- [tensorrt_llm/_torch/pyexecutor/resource_manager.py](tensorrt_llm/_torch/pyexecutor/resource_manager.py)
- [tensorrt_llm/commands/serve.py](tensorrt_llm/commands/serve.py)
- [tensorrt_llm/llmapi/__init__.py](tensorrt_llm/llmapi/__init__.py)
- [tensorrt_llm/llmapi/llm.py](tensorrt_llm/llmapi/llm.py)
- [tensorrt_llm/llmapi/llm_args.py](tensorrt_llm/llmapi/llm_args.py)
- [tensorrt_llm/llmapi/llm_utils.py](tensorrt_llm/llmapi/llm_utils.py)
- [tensorrt_llm/usage/llm_args_golden_manifest.json](tensorrt_llm/usage/llm_args_golden_manifest.json)
- [tests/unittest/_torch/executor/test_py_executor.py](tests/unittest/_torch/executor/test_py_executor.py)
- [tests/unittest/_torch/executor/test_resource_manager.py](tests/unittest/_torch/executor/test_resource_manager.py)
- [tests/unittest/_torch/executor/test_seq_slot_sizing.py](tests/unittest/_torch/executor/test_seq_slot_sizing.py)
- [tests/unittest/api_stability/references/llm.yaml](tests/unittest/api_stability/references/llm.yaml)
- [tests/unittest/api_stability/references/trtllm_serve_cli.yaml](tests/unittest/api_stability/references/trtllm_serve_cli.yaml)
- [tests/unittest/api_stability/references_committed/llm.yaml](tests/unittest/api_stability/references_committed/llm.yaml)
- [tests/unittest/llmapi/lora_test_utils.py](tests/unittest/llmapi/lora_test_utils.py)
- [tests/unittest/llmapi/test_llm.py](tests/unittest/llmapi/test_llm.py)
- [tests/unittest/llmapi/test_llm_args.py](tests/unittest/llmapi/test_llm_args.py)
- [tests/unittest/llmapi/test_llm_multi_gpu_pytorch.py](tests/unittest/llmapi/test_llm_multi_gpu_pytorch.py)
- [tests/unittest/llmapi/test_llm_pytorch.py](tests/unittest/llmapi/test_llm_pytorch.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the primary Python API exposed by TensorRT-LLM for Large Language Model (LLM) inference and generation. It introduces the central `LLM` class used by applications, explains its configuration system, the key generation methods, telemetry reporting, and how multi-GPU and disaggregated setups are managed.

This page acts as a parent overview. Detailed technical aspects, code usage examples, and configuration options are covered in child pages:

- For `LLM` class details, usage examples, and generation methods, see [LLM Class and Generation Methods](#3.1).
- For the Python configuration system including `TorchLlmArgs`/`TrtLlmArgs`, KV cache management, scheduling, and attention backends, see [Configuration System and LlmArgs](#3.2).
- For sampling control, beam search, logits processing, and output customization, see [SamplingParams and Generation Control](#3.3).
- For multi-GPU distributed setups, MPI session management, launching, and Ray executor usage, see [Multi-GPU Setup and MPI Sessions](#3.4).
- For disaggregated serving and specialized inference parameter management, see [Disaggregated Serving Parameters](#3.5).
- For usage telemetry, telemetry configuration, context reporting, and golden manifests, see [Usage Telemetry and Reporting](#3.6).

Sources: [tensorrt_llm/llmapi/llm.py:70-82]()

---

## Architecture Overview

The user-facing LLM API is anchored around the `LLM` class defined in `tensorrt_llm/llmapi/llm.py`. This class encapsulates model loading, configuration parsing, backend selection, and generation handling.

At initialization, `LLM` parses user-provided configuration arguments into specialized classes (`TorchLlmArgs` or `TrtLlmArgs`), chooses the runtime backend, and instantiates a `GenerationExecutor`. The executor manages all model inference and token generation logic, including multi-GPU coordination if requested.

Key components of the API are:

- **LLM**: The main user-facing class for loading models and issuing inference/generation requests [tensorrt_llm/llmapi/llm.py:202]().
- **LlmArgs subclasses**: Configuration dataclasses (`TorchLlmArgs` [tensorrt_llm/llmapi/llm_args.py:575](), `TrtLlmArgs` [tensorrt_llm/llmapi/llm_args.py:795]()) that specify model, executor, KV cache, attention backend, parallelism, and runtime settings.
- **GenerationExecutor**: Runtime abstraction executing the model with efficient batching, scheduling, and multi-GPU support [tensorrt_llm/_torch/pyexecutor/py_executor.py:61]().
- **RequestOutput**: Encapsulates the output of generation calls including tokens and logits [tensorrt_llm/llmapi/llm.py:77]().
- **TokenizerBase**: Interface for tokenizing text and multimodal inputs [tensorrt_llm/llmapi/tokenizer.py]().

### Diagram: Natural Language to Code Entity Mapping (Request Flow)

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        User["UserApplication"]
        InputData["TextOrMultimodalInput"]
        Config["ModelAndRuntimeConfiguration"]
        Result["GenerationOutput"]
    end

    subgraph "CodeEntitySpace"
        LLM["LLM\n(tensorrt_llm/llmapi/llm.py)"]
        Args["TorchLlmArgs / TrtLlmArgs\n(tensorrt_llm/llmapi/llm_args.py)"]
        Executor["PyExecutor\n(tensorrt_llm/_torch/pyexecutor/py_executor.py)"]
        Output["RequestOutput\n(tensorrt_llm/llmapi/llm.py)"]
        Tokenizer["TokenizerBase\n(tensorrt_llm/llmapi/tokenizer.py)"]
    end

    User -->|uses| LLM
    Config -->|parsed into| Args
    LLM -->|configured by| Args
    InputData -->|tokenized via| Tokenizer
    LLM -->|calls generate/generate_async| Executor
    Executor -->|produces| Output
    Output -->|returned to| User
```

Sources: [tensorrt_llm/llmapi/llm.py:70-123](), [tensorrt_llm/llmapi/llm_args.py:575-800](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:61]()

---

## Public API Surface

The LLM API symbols exposed for direct user usage are exported from `tensorrt_llm/llmapi/__init__.py`. The major user-relevant classes and types include:

| Symbol | Description | Source Location |
|:---|:---|:---|
| `LLM` | Main user-facing class for loading models and generating text| [tensorrt_llm/llmapi/llm.py:202]() |
| `RequestOutput` | Result class containing generation outputs | [tensorrt_llm/llmapi/llm.py:77]() |
| `EncoderOutput` | Output from encoder-only classification or embedding models | [tensorrt_llm/llmapi/llm.py:130]() |
| `SamplingParams` | Configuration controlling temperature, beam search, etc. | [tensorrt_llm/sampling_params.py]() |
| `KvCacheConfig` | Configuration for KV cache sizing and behavior | [tensorrt_llm/llmapi/llm_args.py:62]() |
| `TorchLlmArgs` | PyTorch backend runtime and executor configuration | [tensorrt_llm/llmapi/llm_args.py:575]() |
| `TrtLlmArgs` | TensorRT backend runtime and executor configuration | [tensorrt_llm/llmapi/llm_args.py:795]() |
| `DisaggregatedParams` | Parameters to enable disaggregated serving mode | [tensorrt_llm/disaggregated_params.py]() |
| `LoRARequest` | LoRA adapter request control for LoRA-augmented models | [tensorrt_llm/executor/request.py]() |

These objects provide the interfaces that user applications interact with for loading, configuring, and running inference on LLM models.

Sources: [tensorrt_llm/llmapi/llm.py:77-145](), [tensorrt_llm/llmapi/llm_args.py:62,575,795]()

---

## Class Hierarchy and Relationships

### Diagram: Class Hierarchy and Relationships

```mermaid
classDiagram
    class LLM {
        +args: BaseLlmArgs
        +_executor: PyExecutor
        +generate(inputs, sampling_params) RequestOutput
        +generate_async(inputs, sampling_params) RequestOutput
        +preprocess(inputs) PreprocessedInputs
        +shutdown()
    }

    class RequestOutput {
        +request_id: int
        +prompt: Optional[str]
        +prompt_token_ids: List[int]
        +outputs: List[CompletionOutput]
        +finished: bool
        +error: Optional[str]
    }

    class BaseLlmArgs {
        +model: str | Path
        +tokenizer: TokenizerBase
        +tensor_parallel_size: int
        +dtype: str
        +kv_cache_config: KvCacheConfig
        +sampling_params: SamplingParams
    }

    class TorchLlmArgs {
        +max_num_tokens: int
        +enable_chunked_prefill: bool
        +attn_backend: str
        +cuda_graph_config: CudaGraphConfig
        +scheduler_config: SchedulerConfig
    }

    class TrtLlmArgs {
        +executor_config: ExecutorConfig
        +kv_cache_config: KvCacheConfig
        +cache_transceiver_config: CacheTransceiverConfig
    }

    LLM --> BaseLlmArgs : configured by
    BaseLlmArgs <|-- TorchLlmArgs
    BaseLlmArgs <|-- TrtLlmArgs
    LLM --> PyExecutor : uses internally
    LLM --> RequestOutput : produces
```

This diagram shows how `LLM` is configured by specialized argument classes extending `BaseLlmArgs`, and internally utilizes the `PyExecutor`. The output of generation calls is wrapped in `RequestOutput`.

Sources: [tensorrt_llm/llmapi/llm.py:202-300](), [tensorrt_llm/llmapi/llm_args.py:575-800](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:61]()

---

## Sub-Topics and Child Page Reference

The LLM API subsystem is structured around several modular domains. Each topic is documented thoroughly in its corresponding child page:

### 3.1 LLM Class and Generation Methods
Covers `LLM` class initialization, synchronous `generate` and asynchronous `generate_async` methods, preprocessing utilities, and KV cache event handling.

See [LLM Class and Generation Methods](#3.1) for complete details.

### 3.2 Configuration System and LlmArgs
Documents the Pydantic-based configuration objects `TorchLlmArgs` and `TrtLlmArgs`, including validation logic, parameters controlling executor behavior, KV cache policies, scheduling, attention backend selection, and curated model configs located under `examples/configs`.

See [Configuration System and LlmArgs](#3.2) for complete details.

### 3.3 SamplingParams and Generation Control
Examines generation-specific parameters such as temperature, top-k/p, beam search, logits processors, sampling strategies, early stopping, and output filtering.

See [SamplingParams and Generation Control](#3.3) for complete details.

### 3.4 Multi-GPU Setup and MPI Sessions
Documents the setup for distributed execution including multi-GPU configurations, MPI session types like `MpiPoolSession`, launching scripts like `trtllm-llmapi-launch`, and the integration of Ray executors for scalable GPU inference.

See [Multi-GPU Setup and MPI Sessions](#3.4) for complete details.

### 3.5 Disaggregated Serving Parameters
Explains how disaggregated model serving leverages specialized parameters to separate context and generation workloads, and configures KV cache transfer through native or Python transceivers.

See [Disaggregated Serving Parameters](#3.5) for complete details.

### 3.6 Usage Telemetry and Reporting
Covers the telemetry and usage reporting system inside the `tensorrt_llm.usage` package, which includes telemetry configuration, usage context management, event reporting functions, GXT event schemas, allowlist control, user opt-out mechanisms, and the golden manifest defining captured fields.

See [Usage Telemetry and Reporting](#3.6) for complete details.

Sources: [tensorrt_llm/llmapi/llm.py:1010-1180](), [tensorrt_llm/llmapi/llm_args.py:28-76]()

---

