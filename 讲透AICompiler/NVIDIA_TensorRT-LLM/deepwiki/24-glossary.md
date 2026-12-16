<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 24 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorrt_llm/_torch/autotuner.py](tensorrt_llm/_torch/autotuner.py)
- [tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py](tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py)
- [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py](tensorrt_llm/_torch/custom_ops/torch_custom_ops.py)
- [tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py](tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py)
- [tensorrt_llm/_torch/model_config.py](tensorrt_llm/_torch/model_config.py)
- [tensorrt_llm/_torch/models/modeling_bert.py](tensorrt_llm/_torch/models/modeling_bert.py)
- [tensorrt_llm/_torch/models/modeling_deepseekv3.py](tensorrt_llm/_torch/models/modeling_deepseekv3.py)
- [tensorrt_llm/_torch/models/modeling_llama.py](tensorrt_llm/_torch/models/modeling_llama.py)
- [tensorrt_llm/_torch/models/modeling_llama_min_latency.py](tensorrt_llm/_torch/models/modeling_llama_min_latency.py)
- [tensorrt_llm/_torch/models/modeling_mixtral.py](tensorrt_llm/_torch/models/modeling_mixtral.py)
- [tensorrt_llm/_torch/models/modeling_mllama.py](tensorrt_llm/_torch/models/modeling_mllama.py)
- [tensorrt_llm/_torch/models/modeling_nemotron.py](tensorrt_llm/_torch/models/modeling_nemotron.py)
- [tensorrt_llm/_torch/models/modeling_qwen.py](tensorrt_llm/_torch/models/modeling_qwen.py)
- [tensorrt_llm/_torch/models/modeling_qwen3.py](tensorrt_llm/_torch/models/modeling_qwen3.py)
- [tensorrt_llm/_torch/models/modeling_qwen3_moe.py](tensorrt_llm/_torch/models/modeling_qwen3_moe.py)
- [tensorrt_llm/_torch/models/modeling_qwen_moe.py](tensorrt_llm/_torch/models/modeling_qwen_moe.py)
- [tensorrt_llm/_torch/models/modeling_utils.py](tensorrt_llm/_torch/models/modeling_utils.py)
- [tensorrt_llm/_torch/modules/attention.py](tensorrt_llm/_torch/modules/attention.py)
- [tensorrt_llm/_torch/modules/embedding.py](tensorrt_llm/_torch/modules/embedding.py)
- [tensorrt_llm/_torch/modules/linear.py](tensorrt_llm/_torch/modules/linear.py)
- [tensorrt_llm/_torch/pyexecutor/_util.py](tensorrt_llm/_torch/pyexecutor/_util.py)
- [tensorrt_llm/_torch/pyexecutor/llm_request.py](tensorrt_llm/_torch/pyexecutor/llm_request.py)
- [tensorrt_llm/_torch/pyexecutor/model_engine.py](tensorrt_llm/_torch/pyexecutor/model_engine.py)
- [tensorrt_llm/_torch/pyexecutor/py_executor.py](tensorrt_llm/_torch/pyexecutor/py_executor.py)
- [tensorrt_llm/_torch/pyexecutor/py_executor_creator.py](tensorrt_llm/_torch/pyexecutor/py_executor_creator.py)
- [tensorrt_llm/_torch/pyexecutor/resource_manager.py](tensorrt_llm/_torch/pyexecutor/resource_manager.py)
- [tensorrt_llm/_torch/utils.py](tensorrt_llm/_torch/utils.py)
- [tensorrt_llm/commands/serve.py](tensorrt_llm/commands/serve.py)
- [tensorrt_llm/llmapi/llm.py](tensorrt_llm/llmapi/llm.py)
- [tensorrt_llm/llmapi/llm_args.py](tensorrt_llm/llmapi/llm_args.py)
- [tensorrt_llm/llmapi/llm_utils.py](tensorrt_llm/llmapi/llm_utils.py)
- [tensorrt_llm/llmapi/reasoning_parser.py](tensorrt_llm/llmapi/reasoning_parser.py)
- [tensorrt_llm/serve/chat_tokenization.py](tensorrt_llm/serve/chat_tokenization.py)
- [tensorrt_llm/serve/extensions/__init__.py](tensorrt_llm/serve/extensions/__init__.py)
- [tensorrt_llm/serve/extensions/nemotron.py](tensorrt_llm/serve/extensions/nemotron.py)
- [tensorrt_llm/serve/harmony_adapter.py](tensorrt_llm/serve/harmony_adapter.py)
- [tensorrt_llm/serve/openai_protocol.py](tensorrt_llm/serve/openai_protocol.py)
- [tensorrt_llm/serve/openai_server.py](tensorrt_llm/serve/openai_server.py)
- [tensorrt_llm/serve/postprocess_handlers.py](tensorrt_llm/serve/postprocess_handlers.py)
- [tensorrt_llm/serve/render/__init__.py](tensorrt_llm/serve/render/__init__.py)
- [tensorrt_llm/serve/render/chat.py](tensorrt_llm/serve/render/chat.py)
- [tensorrt_llm/serve/render/prompt_types.py](tensorrt_llm/serve/render/prompt_types.py)
- [tensorrt_llm/serve/render/resources.py](tensorrt_llm/serve/render/resources.py)
- [tensorrt_llm/serve/resource_governor.py](tensorrt_llm/serve/resource_governor.py)
- [tensorrt_llm/serve/responses_utils.py](tensorrt_llm/serve/responses_utils.py)
- [tensorrt_llm/serve/router_utils.py](tensorrt_llm/serve/router_utils.py)
- [tensorrt_llm/serve/serving_extensions.py](tensorrt_llm/serve/serving_extensions.py)
- [tensorrt_llm/serve/tool_parser/base_tool_parser.py](tensorrt_llm/serve/tool_parser/base_tool_parser.py)
- [tensorrt_llm/serve/tool_parser/kimi_k3_tool_parser.py](tensorrt_llm/serve/tool_parser/kimi_k3_tool_parser.py)
- [tensorrt_llm/serve/tool_parser/qwen3_coder_parser.py](tensorrt_llm/serve/tool_parser/qwen3_coder_parser.py)
- [tensorrt_llm/serve/tool_parser/tool_parser_factory.py](tensorrt_llm/serve/tool_parser/tool_parser_factory.py)
- [tensorrt_llm/usage/llm_args_golden_manifest.json](tensorrt_llm/usage/llm_args_golden_manifest.json)
- [tests/unittest/_torch/attention/test_flashinfer_decode_tensor_cores.py](tests/unittest/_torch/attention/test_flashinfer_decode_tensor_cores.py)
- [tests/unittest/_torch/executor/test_py_executor.py](tests/unittest/_torch/executor/test_py_executor.py)
- [tests/unittest/_torch/executor/test_resource_manager.py](tests/unittest/_torch/executor/test_resource_manager.py)
- [tests/unittest/_torch/executor/test_seq_slot_sizing.py](tests/unittest/_torch/executor/test_seq_slot_sizing.py)
- [tests/unittest/_torch/misc/test_autotuner.py](tests/unittest/_torch/misc/test_autotuner.py)
- [tests/unittest/api_stability/references/llm.yaml](tests/unittest/api_stability/references/llm.yaml)
- [tests/unittest/api_stability/references/trtllm_serve_api.yaml](tests/unittest/api_stability/references/trtllm_serve_api.yaml)
- [tests/unittest/api_stability/references/trtllm_serve_cli.yaml](tests/unittest/api_stability/references/trtllm_serve_cli.yaml)
- [tests/unittest/llmapi/apps/_test_openai_chat_harmony.py](tests/unittest/llmapi/apps/_test_openai_chat_harmony.py)
- [tests/unittest/llmapi/apps/_test_openai_chat_harmony_perf_metrics.py](tests/unittest/llmapi/apps/_test_openai_chat_harmony_perf_metrics.py)
- [tests/unittest/llmapi/apps/_test_openai_responses.py](tests/unittest/llmapi/apps/_test_openai_responses.py)
- [tests/unittest/llmapi/apps/test_chat_template_kwargs_guard.py](tests/unittest/llmapi/apps/test_chat_template_kwargs_guard.py)
- [tests/unittest/llmapi/apps/test_harmony_channel_validation.py](tests/unittest/llmapi/apps/test_harmony_channel_validation.py)
- [tests/unittest/llmapi/apps/test_harmony_parsing.py](tests/unittest/llmapi/apps/test_harmony_parsing.py)
- [tests/unittest/llmapi/apps/test_openai_protocol_chat_store.py](tests/unittest/llmapi/apps/test_openai_protocol_chat_store.py)
- [tests/unittest/llmapi/apps/test_reasoning_prompt_resolution.py](tests/unittest/llmapi/apps/test_reasoning_prompt_resolution.py)
- [tests/unittest/llmapi/apps/test_render_callers.py](tests/unittest/llmapi/apps/test_render_callers.py)
- [tests/unittest/llmapi/apps/test_render_core.py](tests/unittest/llmapi/apps/test_render_core.py)
- [tests/unittest/llmapi/apps/test_responses_streaming_tool_calls.py](tests/unittest/llmapi/apps/test_responses_streaming_tool_calls.py)
- [tests/unittest/llmapi/apps/test_serving_extensions.py](tests/unittest/llmapi/apps/test_serving_extensions.py)
- [tests/unittest/llmapi/apps/test_tool_parsers.py](tests/unittest/llmapi/apps/test_tool_parsers.py)
- [tests/unittest/llmapi/lora_test_utils.py](tests/unittest/llmapi/lora_test_utils.py)
- [tests/unittest/llmapi/test_llm.py](tests/unittest/llmapi/test_llm.py)
- [tests/unittest/llmapi/test_llm_args.py](tests/unittest/llmapi/test_llm_args.py)
- [tests/unittest/llmapi/test_llm_multi_gpu_pytorch.py](tests/unittest/llmapi/test_llm_multi_gpu_pytorch.py)
- [tests/unittest/llmapi/test_llm_pytorch.py](tests/unittest/llmapi/test_llm_pytorch.py)
- [tests/unittest/llmapi/test_reasoning_parser.py](tests/unittest/llmapi/test_reasoning_parser.py)

</details>



## Purpose and scope

This page defines selected TensorRT-LLM terms and abbreviations used in the Python LLM API, PyTorch executor, model execution, KV-cache configuration, speculative decoding, and integration tests. Each definition is paired with a code pointer to help engineers locate the relevant implementation or test usage [tensorrt_llm/llmapi/llm_args.py:45-79]().

Sources: [tensorrt_llm/llmapi/llm_args.py:45-79](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:45-131]()

---

## Core System Entities

The Python LLM API, executor, and model engine are distinct layers: the API exposes user-facing configuration and inference, while the PyTorch executor coordinates runtime components and the model engine defines the forward-pass interface. The supplied `py_executor.py` imports the request, scheduler, resource-manager, sampler, and model-engine components used in that runtime [tensorrt_llm/_torch/pyexecutor/py_executor.py:105-131]().

### API to Runtime Mapping

**Diagram: User-facing inference concepts mapped to runtime code entities**

```mermaid
graph TD
    User["User inference request"]
    API["LLM"]
    Args["TorchLlmArgs"]
    Executor["PyExecutor"]
    Queue["ExecutorRequestQueue"]
    Scheduler["RequestScheduler"]
    Resources["ResourceManager"]
    Engine["ModelEngine"]

    User --> API
    API --> Args
    API --> Executor
    Executor --> Queue
    Executor --> Scheduler
    Executor --> Resources
    Executor --> Engine
```

Sources: [tensorrt_llm/llmapi/llm_args.py:45-79](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-131](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:82-104]()

| Term | Definition | Code pointer |
|---|---|---|
| **LLM** | User-facing API imported by the integration accuracy tests. Those tests construct `LLM` with model, parallelism, token-limit, batch, and KV-cache settings [tests/integration/defs/accuracy/test_llm_api_pytorch.py:31-41]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:140-172](). | [tensorrt_llm/llmapi/llm.py]() |
| **LlmArgs / TorchLlmArgs** | Configuration models defined in `llm_args.py`; the file imports executor, KV-cache, scheduler, tokenizer, telemetry, and distributed-mapping types used by the API configuration system [tensorrt_llm/llmapi/llm_args.py:45-79](). | [tensorrt_llm/llmapi/llm_args.py:45-79]() |
| **PyExecutor** | PyTorch runtime executor. Its module imports request-queue, scheduler, resource-management, sampling, model-engine, and KV-cache components [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-131](). | [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-131]() |
| **ModelEngine** | Abstract interface for execution engines. It requires `get_max_num_sequences()` and `forward(...)`; `warmup(...)` is an overridable hook for actions such as CUDA-graph instantiation or compilation [tensorrt_llm/_torch/pyexecutor/model_engine.py:82-103](). | [tensorrt_llm/_torch/pyexecutor/model_engine.py:82-103]() |
| **LlmRequest** | Runtime request type imported by `PyExecutor` alongside request state and response types [tensorrt_llm/_torch/pyexecutor/py_executor.py:105-111](). | [tensorrt_llm/_torch/pyexecutor/llm_request.py]() |

Sources: [tests/integration/defs/accuracy/test_llm_api_pytorch.py:31-41](), [tests/integration/defs/accuracy/test_llm_api_pytorch.py:140-172](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:105-131](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:82-103]()

---

## Memory and Resource Management

The PyExecutor imports resource-management and KV-cache components as separate runtime dependencies. Its utility module selects between `KVCacheManagerV2` and `KVCacheManager` based on configuration and model KV-cache geometry: V2 is selected when explicitly requested or when layer geometry varies [tensorrt_llm/_torch/pyexecutor/py_executor.py:100-103]()[tensorrt_llm/_torch/pyexecutor/_util.py:117-129]().

### Resource Manager Architecture

**Diagram: Resource and KV-cache manager entities referenced by the PyExecutor**

```mermaid
graph LR
    PyExecutor["PyExecutor"]
    ResourceManager["ResourceManager"]
    KVManager["KVCacheManager"]
    KVManagerV2["KVCacheManagerV2"]
    Connector["KvCacheConnectorManager"]
    SeqSlot["SeqSlotManager"]
    Memory["GPU memory and KV-cache pools"]

    PyExecutor --> ResourceManager
    PyExecutor --> KVManagerV2
    PyExecutor --> Connector
    ResourceManager --> KVManager
    ResourceManager --> SeqSlot
    KVManager --> Memory
    KVManagerV2 --> Memory
```

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:84-103](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:118-123](), [tensorrt_llm/_torch/pyexecutor/_util.py:117-129]()

| Term | Definition | Code pointer |
|---|---|---|
| **ResourceManager** | Runtime component imported by `PyExecutor` and `_util.py`; the utility module also uses it in the types and configuration involved in executor construction [tensorrt_llm/_torch/pyexecutor/py_executor.py:121-123]()[tensorrt_llm/_torch/pyexecutor/_util.py:77-82](). | [tensorrt_llm/_torch/pyexecutor/resource_manager.py]() |
| **KVCacheManagerV2** | V2 KV-cache manager imported by `PyExecutor` and `_util.py`. The utility module selects it when the configuration requests V2 or the model has variable per-layer KV-cache geometry [tensorrt_llm/_torch/pyexecutor/py_executor.py:100-103]()[tensorrt_llm/_torch/pyexecutor/_util.py:117-129](). | [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py]() |
| **KVCacheManager** | Non-V2 manager referenced by `_util.py` as the alternative to `KVCacheManagerV2` [tensorrt_llm/_torch/pyexecutor/_util.py:123-129](). | [tensorrt_llm/_torch/pyexecutor/resource_manager.py]() |
| **KV-cache layer geometry** | Per-layer attributes including head dimension and number of KV heads. `_has_variable_kv_cache_geometry` compares these pairs across layer specifications [tensorrt_llm/_torch/pyexecutor/_util.py:117-120](). | [tensorrt_llm/_torch/pyexecutor/_util.py:117-120]() |
| **KvCacheConnectorManager** | Connector manager imported into the PyExecutor and utility modules for KV-cache connector functionality [tensorrt_llm/_torch/pyexecutor/py_executor.py:83-85]()[tensorrt_llm/_torch/pyexecutor/_util.py:66-67](). | [tensorrt_llm/_torch/pyexecutor/connectors/kv_cache_connector.py]() |
| **OutOfPagesError** | Error type imported by the PyExecutor from the runtime KV-cache manager V2 module [tensorrt_llm/_torch/pyexecutor/py_executor.py:57-59](). | [tensorrt_llm/runtime/kv_cache_manager_v2.py]() |

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:57-59](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:83-103](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:118-123](), [tensorrt_llm/_torch/pyexecutor/_util.py:66-82](), [tensorrt_llm/_torch/pyexecutor/_util.py:117-129]()

---

## Speculative Decoding Concepts

The PyExecutor imports `Drafter`, `SpecSampler`, and `SpeculationGate` as distinct speculative-decoding components. The model engine imports `SpecMetadata`, while `_util.py` imports helpers for speculative decoder selection and KV-token sizing [tensorrt_llm/_torch/pyexecutor/py_executor.py:79-82]()[tensorrt_llm/_torch/pyexecutor/model_engine.py:47-49]()[tensorrt_llm/_torch/pyexecutor/_util.py:54-56]().

| Term | Definition | Code pointer |
|---|---|---|
| **Drafter** | Speculative component imported by the PyExecutor [tensorrt_llm/_torch/pyexecutor/py_executor.py:79-82](). | [tensorrt_llm/_torch/speculative/drafter.py]() |
| **SpecSampler** | Speculative-sampling interface imported by the PyExecutor [tensorrt_llm/_torch/pyexecutor/py_executor.py:79-82](). | [tensorrt_llm/_torch/speculative/spec_sampler_base.py]() |
| **SpeculationGate** | Speculative-decoding component imported by the PyExecutor [tensorrt_llm/_torch/pyexecutor/py_executor.py:79-82](). | [tensorrt_llm/_torch/speculative/speculation_gate.py]() |
| **SpecMetadata** | Speculative metadata imported by the model engine [tensorrt_llm/_torch/pyexecutor/model_engine.py:47-49](). | [tensorrt_llm/_torch/speculative/interface.py]() |
| **MTP (Multi-Token Prediction)** | A decoding configuration represented in the LLM API configuration types and exercised in the integration tests. Test cases parameterize `MTPDecodingConfig` and include `mtp_nextn` settings [tensorrt_llm/_torch/pyexecutor/_util.py:30-35]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:35-41](). | [tensorrt_llm/_torch/speculative/mtp.py]() |
| **EAGLE3** | A decoding configuration imported by the integration accuracy tests; tests construct `Eagle3DecodingConfig` for a draft model [tests/integration/defs/accuracy/test_llm_api_pytorch.py:35-41]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:161-164](). | [tensorrt_llm/_torch/speculative/eagle3.py]() |

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:79-82](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:47-49](), [tensorrt_llm/_torch/pyexecutor/_util.py:30-35](), [tensorrt_llm/_torch/pyexecutor/_util.py:54-56](), [tests/integration/defs/accuracy/test_llm_api_pytorch.py:35-41](), [tests/integration/defs/accuracy/test_llm_api_pytorch.py:161-164]()

---

## Attention and Kernel Optimization

The model engine imports the attention backend-selection interface, attention metadata, CUDA graph runner, compilation backend, and multiple runner types. These imports identify the main code entities involved in configuring and running model execution [tensorrt_llm/_torch/pyexecutor/model_engine.py:33-72]().

| Term | Definition | Code pointer |
|---|---|---|
| **AttentionBackend** | Backend interface used by the model engine together with `AttentionMetadata` and `get_attention_backend` [tensorrt_llm/_torch/pyexecutor/model_engine.py:33-36](). | [tensorrt_llm/_torch/attention/backends/interface.py]() |
| **AttentionMetadata** | Attention-related metadata imported by the model engine from the backend interface [tensorrt_llm/_torch/pyexecutor/model_engine.py:33-35](). | [tensorrt_llm/_torch/attention/backends/interface.py]() |
| **CUDA graph** | Graph execution feature referenced by `ModelEngine.warmup`; the method documentation lists graph instantiation as a possible warmup action [tensorrt_llm/_torch/pyexecutor/model_engine.py:96-103](). | [tensorrt_llm/_torch/pyexecutor/cuda_graph_runner.py]() |
| **CUDAGraphRunner** | CUDA graph runner imported by `model_engine.py` [tensorrt_llm/_torch/pyexecutor/model_engine.py:51-54](). | [tensorrt_llm/_torch/pyexecutor/cuda_graph_runner.py]() |
| **torch.compile** | Compilation mechanism referenced in `ModelEngine.warmup`; `model_engine.py` also imports the project compilation backend [tensorrt_llm/_torch/pyexecutor/model_engine.py:13-14]()[tensorrt_llm/_torch/pyexecutor/model_engine.py:33-36]()[tensorrt_llm/_torch/pyexecutor/model_engine.py:96-103](). | [tensorrt_llm/_torch/compilation/backend.py]() |
| **MLA (Multi-head Latent Attention)** | Attention-family predicate exposed through the PyExecutor utility module as `is_mla` [tensorrt_llm/_torch/pyexecutor/_util.py:59-65](). | [tensorrt_llm/_torch/pyexecutor/_util.py:59-65]() |

Sources: [tensorrt_llm/_torch/pyexecutor/model_engine.py:13-14](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:33-36](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:51-72](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:96-103](), [tensorrt_llm/_torch/pyexecutor/_util.py:59-65]()

---

## Distributed Serving Jargon

The configuration and runtime code use explicit terms for parallelism, disaggregated scheduling, and KV-cache transfer. `Mapping` and `CpType` are imported by both configuration and executor modules; the executor also imports disaggregation coordination and transfer components [tensorrt_llm/llmapi/llm_args.py:69-72]()[tensorrt_llm/_torch/pyexecutor/py_executor.py:62-73]().

| Term | Definition | Code pointer |
|---|---|---|
| **Disaggregated serving** | Runtime functionality represented in the PyExecutor by transfer admission, coordination, transfer management, and a KV-cache transceiver [tensorrt_llm/_torch/pyexecutor/py_executor.py:62-73](). | [tensorrt_llm/_torch/pyexecutor/py_executor.py:62-73]() |
| **KV-cache transceiver** | Runtime component imported by the PyExecutor for KV-cache transfer [tensorrt_llm/_torch/pyexecutor/py_executor.py:62-64](). | [tensorrt_llm/_torch/disaggregation/kv_cache_transceiver.py]() |
| **TP (Tensor Parallelism)** | Integration accuracy tests pass `tensor_parallel_size` through the LLM construction path; the test helper names the corresponding argument `tp_size` [tests/integration/defs/accuracy/test_llm_api_pytorch.py:140-152]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:166-172](). | [tensorrt_llm/mapping.py]() |
| **PP (Pipeline Parallelism)** | Integration accuracy tests pass `pipeline_parallel_size`; the helper names the corresponding argument `pp_size` [tests/integration/defs/accuracy/test_llm_api_pytorch.py:140-152]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:166-172](). | [tensorrt_llm/mapping.py]() |
| **EP (Expert Parallelism)** | Integration accuracy tests pass `moe_expert_parallel_size`; the helper names the corresponding argument `ep_size` [tests/integration/defs/accuracy/test_llm_api_pytorch.py:140-152]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:166-172](). | [tensorrt_llm/mapping.py]() |
| **ADP (Attention Data Parallelism)** | Configuration type `AttentionDpConfig` is imported by the integration accuracy tests; the PyExecutor imports `ADPRouter` and related iteration-statistics types [tests/integration/defs/accuracy/test_llm_api_pytorch.py:35-41]()[tensorrt_llm/_torch/pyexecutor/py_executor.py:128-130](). | [tensorrt_llm/_torch/pyexecutor/scheduler/adp_router.py]() |
| **DWDP** | The PyExecutor imports `DwdpManager` as a runtime component [tensorrt_llm/_torch/pyexecutor/py_executor.py:84-88](). | [tensorrt_llm/_torch/pyexecutor/dwdp.py]() |

Sources: [tensorrt_llm/llmapi/llm_args.py:69-72](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:62-73](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:84-88](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:128-130](), [tests/integration/defs/accuracy/test_llm_api_pytorch.py:35-41](), [tests/integration/defs/accuracy/test_llm_api_pytorch.py:140-172]()

---

## Model Architecture Concepts

The model engine imports model, decoder-layer, multimodal, MoE, and checkpoint-loader components. The PyExecutor utility module includes predicates for model families and attention layouts, including hybrid-linear, MLA, Mamba, and Qwen-family classifications [tensorrt_llm/_torch/pyexecutor/model_engine.py:40-48]()[tensorrt_llm/_torch/pyexecutor/model_engine.py:56-77]()[tensorrt_llm/_torch/pyexecutor/_util.py:59-65]().

| Term | Definition | Code pointer |
|---|---|---|
| **MoE (Mixture of Experts)** | Model-engine dependency represented by `ExpertStatistic` and MoE load-balancer imports [tensorrt_llm/_torch/pyexecutor/model_engine.py:43-46](). | [tensorrt_llm/_torch/moe/]() |
| **RoPE (Rotary Positional Embedding)** | Term present in the repository’s attention-related model and kernel terminology; the supplied excerpts identify the attention modules but do not expose a specific RoPE definition [tensorrt_llm/_torch/pyexecutor/model_engine.py:33-36](). | [tensorrt_llm/_torch/modules/attention.py]() |
| **NVFP4** | Quantization algorithm exposed as `QuantAlgo` and used as a test configuration in the integration accuracy suite [tensorrt_llm/llmapi/llm_args.py:69-72]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:43-43](). | [tensorrt_llm/quantization/]() |
| **EPLB (Expert Parallel Load Balancing)** | Runtime component represented by `MoeLoadBalancer` in the model engine and `MoeLoadBalancerConfig` imported by the integration accuracy tests [tensorrt_llm/_torch/pyexecutor/model_engine.py:43-46]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:31-32](). | [tensorrt_llm/_torch/moe/fused_moe/moe_load_balancer.py]() |
| **Mamba / hybrid cache** | The PyExecutor imports Mamba cache-manager classes; the utility module imports Mamba cache-manager variants and helpers for hybrid model classification [tensorrt_llm/_torch/pyexecutor/py_executor.py:100-103]()[tensorrt_llm/_torch/pyexecutor/_util.py:59-76](). | [tensorrt_llm/_torch/pyexecutor/kv_cache/mamba_cache_manager.py]() |

Sources: [tensorrt_llm/_torch/pyexecutor/model_engine.py:40-48](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:56-77](), [tensorrt_llm/_torch/pyexecutor/_util.py:59-76](), [tests/integration/defs/accuracy/test_llm_api_pytorch.py:31-43]()

---

## Testing and CI/CD Infrastructure

Integration test lists select tests by hardware and execution conditions. The H100 and B200 YAML files shown here define GPU-count and GPU-model conditions and distinguish backend or orchestrator terms. The waives file contains test node IDs marked `SKIP` with associated issue identifiers [tests/integration/test_lists/test-db/l0_h100.yml:3-18]()[tests/integration/test_lists/test-db/l0_b200.yml:3-18]()[tests/integration/test_lists/waives.txt:1-9]().

### Test Configuration to Hardware Mapping

**Diagram: Hardware-specific test lists, accuracy tests, and waives**

```mermaid
graph TD
    H100["l0_h100.yml"]
    B200["l0_b200.yml"]
    A10["l0_a10.yml"]
    Conditions["Hardware and stage conditions"]
    Tests["Integration test entries"]
    Accuracy["test_llm_api_pytorch.py"]
    Waives["waives.txt"]

    H100 --> Conditions
    B200 --> Conditions
    A10 --> Conditions
    Conditions --> Tests
    Tests --> Accuracy
    Waives --> Tests
```

Sources: [tests/integration/test_lists/test-db/l0_h100.yml:3-18](), [tests/integration/test_lists/test-db/l0_b200.yml:3-18](), [tests/integration/test_lists/test-db/l0_a10.yml:1-18](), [tests/integration/test_lists/waives.txt:1-9](), [tests/integration/defs/accuracy/test_llm_api_pytorch.py:53-59]()

| Term | Definition | Code pointer |
|---|---|---|
| **Hardware test list** | YAML test database entries associate test cases with hardware conditions, such as GPU model, GPU count, stage, backend, and orchestrator [tests/integration/test_lists/test-db/l0_h100.yml:3-18]()[tests/integration/test_lists/test-db/l0_b200.yml:3-18](). | [tests/integration/test_lists/test-db/l0_h100.yml:3-18](), [tests/integration/test_lists/test-db/l0_b200.yml:3-18]() |
| **Waives** | `waives.txt` records test node IDs with statuses such as `SKIP` and an issue identifier [tests/integration/test_lists/waives.txt:1-9](). | [tests/integration/test_lists/waives.txt:1-9]() |
| **LlmapiAccuracyTestHarness** | Accuracy-harness symbol imported by the PyTorch LLM API integration test file alongside benchmark task classes [tests/integration/defs/accuracy/test_llm_api_pytorch.py:53-59](). | [tests/integration/defs/accuracy/accuracy_core.py]() |
| **Benchmark task** | The integration test imports benchmark task symbols including `GSM8K`, `MMLU`, and `CnnDailymail` [tests/integration/defs/accuracy/test_llm_api_pytorch.py:53-59](). | [tests/integration/defs/accuracy/test_llm_api_pytorch.py:53-59]() |
| **MPI pool session** | The integration test uses `MPIPoolExecutor` and patches `MpiPoolSession._start_mpi_pool` to construct the pool with worker count, Python path, and environment variables [tests/integration/defs/accuracy/test_llm_api_pytorch.py:27-28]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:66-86](). | [tensorrt_llm/llmapi/mpi_session.py]() |

Sources: [tests/integration/test_lists/test-db/l0_h100.yml:3-18](), [tests/integration/test_lists/test-db/l0_b200.yml:3-18](), [tests/integration/test_lists/test-db/l0_a10.yml:1-18](), [tests/integration/test_lists/waives.txt:1-9](), [tests/integration/defs/accuracy/test_llm_api_pytorch.py:27-28](), [tests/integration/defs/accuracy/test_llm_api_pytorch.py:53-86]()

---

## Bridging Natural Language Entities to Code Entities

This map connects common runtime concepts to symbols imported by the implementation. The PyExecutor module provides a useful navigation index because it imports request-queue, scheduler, resource, model-engine, and sampling entities together [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-131]().

**Diagram: Request lifecycle concepts mapped to PyExecutor symbols**

```mermaid
graph TD
    NaturalRequest["Incoming generation request"]
    NaturalQueue["Request queue"]
    NaturalSchedule["Scheduling"]
    NaturalResources["Runtime resources"]
    NaturalForward["Model forward pass"]

    LlmRequest["LlmRequest"]
    Queue["ExecutorRequestQueue"]
    Scheduler["RequestScheduler"]
    ResourceManager["ResourceManager"]
    Engine["ModelEngine"]
    Sampler["Sampler"]

    NaturalRequest --> LlmRequest
    NaturalQueue --> Queue
    NaturalSchedule --> Scheduler
    NaturalResources --> ResourceManager
    NaturalForward --> Engine
    NaturalForward --> Sampler
```

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-131](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:82-103]()

**Diagram: Configuration and model-engine concepts mapped to code entities**

```mermaid
graph LR
    NaturalConfiguration["Inference configuration"]
    NaturalAttention["Attention backend selection"]
    NaturalCompilation["Compilation and warmup"]
    NaturalModelRunner["Model runner"]
    NaturalKVCache["KV-cache manager selection"]

    Args["TorchLlmArgs"]
    Backend["get_attention_backend"]
    CompileConfig["TorchCompileConfig"]
    Warmup["ModelEngine.warmup"]
    Runner["DecoderRunner"]
    ManagerSelect["_non_hybrid_kv_cache_manager_cls"]

    NaturalConfiguration --> Args
    NaturalAttention --> Backend
    NaturalCompilation --> CompileConfig
    NaturalCompilation --> Warmup
    NaturalModelRunner --> Runner
    NaturalKVCache --> ManagerSelect
```

Sources: [tensorrt_llm/llmapi/llm_args.py:45-79](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:24-36](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:59-72](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:96-103](), [tensorrt_llm/_torch/pyexecutor/_util.py:117-129]()

---

## Summary Table of Key Terms, Jargon, and Abbreviations

| Term | Description | Code reference |
|---|---|---|
| `LLM` | User-facing class used by integration tests to construct and run inference [tests/integration/defs/accuracy/test_llm_api_pytorch.py:31-41]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:166-172](). | [tensorrt_llm/llmapi/llm.py]() |
| `PyExecutor` | PyTorch runtime executor importing request, scheduling, resource, engine, and sampling components [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-131](). | [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-131]() |
| `ModelEngine` | Abstract engine interface requiring sequence-capacity and forward methods, with an optional warmup hook [tensorrt_llm/_torch/pyexecutor/model_engine.py:82-103](). | [tensorrt_llm/_torch/pyexecutor/model_engine.py:82-103]() |
| `LlmRequest` | Request type imported by the executor with request-state and response types [tensorrt_llm/_torch/pyexecutor/py_executor.py:105-111](). | [tensorrt_llm/_torch/pyexecutor/llm_request.py]() |
| `KVCacheManagerV2` | KV-cache manager selected when explicitly enabled or when layer KV-cache geometry varies [tensorrt_llm/_torch/pyexecutor/_util.py:117-129](). | [tensorrt_llm/_torch/pyexecutor/kv_cache/kv_cache_manager_v2.py]() |
| `AttentionBackend` | Backend interface used by the model engine to obtain an attention backend [tensorrt_llm/_torch/pyexecutor/model_engine.py:33-36](). | [tensorrt_llm/_torch/attention/backends/interface.py]() |
| `Drafter` | Speculative-decoding component imported by the PyExecutor [tensorrt_llm/_torch/pyexecutor/py_executor.py:79-82](). | [tensorrt_llm/_torch/speculative/drafter.py]() |
| `SpecMetadata` | Speculative metadata imported by the model engine [tensorrt_llm/_torch/pyexecutor/model_engine.py:47-49](). | [tensorrt_llm/_torch/speculative/interface.py]() |
| `TP` / `PP` / `EP` | Parallelism dimensions passed as tensor, pipeline, and MoE expert parallel sizes in integration tests [tests/integration/defs/accuracy/test_llm_api_pytorch.py:140-152]()[tests/integration/defs/accuracy/test_llm_api_pytorch.py:166-172](). | [tensorrt_llm/mapping.py]() |
| `Waives` | Test entries marked with skip status and issue identifiers [tests/integration/test_lists/waives.txt:1-9](). | [tests/integration/test_lists/waives.txt:1-9]() |

Sources: [tests/integration/defs/accuracy/test_llm_api_pytorch.py:31-41](), [tests/integration/defs/accuracy/test_llm_api_pytorch.py:140-172](), [tests/integration/test_lists/waives.txt:1-9](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:79-131](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:33-103](), [tensorrt_llm/_torch/pyexecutor/_util.py:117-129]()

This glossary is a navigation aid for the code entities and terms cited above. For an unfamiliar symbol, follow the file pointer to its definition or to the module that imports it into the runtime path [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-131]()[tensorrt_llm/_torch/pyexecutor/model_engine.py:82-103]().

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-131](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:82-103]()