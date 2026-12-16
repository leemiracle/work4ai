<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 7 PyExecutor Runtime System · fetched 2026-11-17 -->

# PyExecutor Runtime System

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
- [tensorrt_llm/llmapi/llm.py](tensorrt_llm/llmapi/llm.py)
- [tensorrt_llm/llmapi/llm_args.py](tensorrt_llm/llmapi/llm_args.py)
- [tensorrt_llm/llmapi/llm_utils.py](tensorrt_llm/llmapi/llm_utils.py)
- [tensorrt_llm/usage/llm_args_golden_manifest.json](tensorrt_llm/usage/llm_args_golden_manifest.json)
- [tests/unittest/_torch/executor/test_py_executor.py](tests/unittest/_torch/executor/test_py_executor.py)
- [tests/unittest/_torch/executor/test_resource_manager.py](tests/unittest/_torch/executor/test_resource_manager.py)
- [tests/unittest/_torch/executor/test_seq_slot_sizing.py](tests/unittest/_torch/executor/test_seq_slot_sizing.py)
- [tests/unittest/api_stability/references/llm.yaml](tests/unittest/api_stability/references/llm.yaml)
- [tests/unittest/api_stability/references/trtllm_serve_cli.yaml](tests/unittest/api_stability/references/trtllm_serve_cli.yaml)
- [tests/unittest/llmapi/lora_test_utils.py](tests/unittest/llmapi/lora_test_utils.py)
- [tests/unittest/llmapi/test_llm.py](tests/unittest/llmapi/test_llm.py)
- [tests/unittest/llmapi/test_llm_args.py](tests/unittest/llmapi/test_llm_args.py)
- [tests/unittest/llmapi/test_llm_multi_gpu_pytorch.py](tests/unittest/llmapi/test_llm_multi_gpu_pytorch.py)
- [tests/unittest/llmapi/test_llm_pytorch.py](tests/unittest/llmapi/test_llm_pytorch.py)

</details>



## Purpose and Scope

This page gives a high-level overview of PyExecutor, TensorRT-LLM’s PyTorch-based execution engine for LLM inference. Its implementation brings together request execution, a model engine, resource management, sampling, and scheduling components. For subsystem details, see the child pages listed below. [tensorrt_llm/_torch/pyexecutor/py_executor.py:83-133]()

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:83-133]()

## High-Level Architecture

`PyExecutor` imports the core components that make up its runtime, including `ModelEngine`, `ResourceManager`, `Sampler`, `RequestScheduler`, `ExecutorRequestQueue`, and `ADPRouter`. The engine abstraction includes `PyTorchModelEngine`; resource management includes a V2 KV cache manager. [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-133]() [tensorrt_llm/_torch/pyexecutor/model_engine.py:83-104]() [tensorrt_llm/_torch/pyexecutor/resource_manager.py:154-162]()

### Diagram: Runtime Concepts Mapped to Code Entities

```mermaid
graph TD
    Runtime["PyExecutor runtime"]
    Requests["Request intake and scheduling"]
    Execution["Model execution"]
    Memory["Resource and KV cache management"]
    Generation["Token sampling"]

    Runtime --> Requests
    Runtime --> Execution
    Runtime --> Memory
    Runtime --> Generation

    Requests --> Queue["ExecutorRequestQueue"]
    Requests --> Scheduler["RequestScheduler"]
    Requests --> Router["ADPRouter"]
    Execution --> Engine["ModelEngine"]
    Execution --> TorchEngine["PyTorchModelEngine"]
    Memory --> Manager["ResourceManager"]
    Memory --> KVManager["KVCacheManagerV2"]
    Generation --> Sampler["Sampler"]
```

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-133](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:83-104](), [tensorrt_llm/_torch/pyexecutor/resource_manager.py:154-162]()

### Diagram: Executor Construction Components Mapped to Code Entities

The executor construction utilities import and assemble components such as `PyTorchModelEngine`, `PyExecutor`, KV cache managers, samplers, and scheduler implementations. [tensorrt_llm/_torch/pyexecutor/py_executor_creator.py:46-61]() [tensorrt_llm/_torch/pyexecutor/_util.py:64-87]()

```mermaid
graph LR
    Construction["Executor construction"]
    Args["TorchLlmArgs"]
    Creator["py_executor_creator.py"]
    Utility["create_py_executor_instance"]
    Engine["PyTorchModelEngine"]
    Cache["KVCacheManagerV2"]
    Sampling["instantiate_sampler"]
    Runtime["PyExecutor"]

    Construction --> Args
    Construction --> Creator
    Creator --> Utility
    Creator --> Engine
    Utility --> Cache
    Utility --> Sampling
    Creator --> Runtime
```

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor_creator.py:46-61](), [tensorrt_llm/_torch/pyexecutor/_util.py:64-87]()

## Sub-Topics and Child Pages

### 7.1. PyExecutor Event Loop and Request Scheduling

The runtime’s request-related components include `ExecutorRequestQueue`, `RequestScheduler`, `WaitingQueue`, and `ADPRouter`. This page stays at the subsystem level; event-loop behavior, queueing, scheduling policies, and diagnostics are covered in the child page. [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-99]() [tensorrt_llm/_torch/pyexecutor/py_executor.py:125-133]()

For details, see [PyExecutor Event Loop and Request Scheduling](#7.1).

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:89-99](), [tensorrt_llm/_torch/pyexecutor/py_executor.py:125-133]()

### 7.2. Resource Management and KV Cache

`ResourceManager` and KV-cache components are part of the executor’s resource subsystem. The resource manager defines categories including KV cache, draft KV cache, PEFT cache, sequence slots, and speculative resources. [tensorrt_llm/_torch/pyexecutor/py_executor.py:100-104]() [tensorrt_llm/_torch/pyexecutor/resource_manager.py:154-162]()

For details, see [Resource Management and KV Cache](#7.2).

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:100-104](), [tensorrt_llm/_torch/pyexecutor/resource_manager.py:154-162]()

#### 7.2.1. KV Cache Manager V2

The runtime imports `KVCacheManagerV2`; manager selection utilities include logic for choosing between cache manager versions. The V2 design and its related storage components are covered in the child page. [tensorrt_llm/_torch/pyexecutor/py_executor.py:100-103]() [tensorrt_llm/_torch/pyexecutor/_util.py:115-127]()

For details, see [KV Cache Manager V2](#7.2.1).

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:100-103](), [tensorrt_llm/_torch/pyexecutor/_util.py:115-127]()

### 7.3. ModelEngine and Forward Pass Execution

`ModelEngine` defines the engine interface, including `forward` and `warmup`; `PyTorchModelEngine` is its PyTorch implementation. Runner types and `CUDAGraphRunner` are among the model-engine components. [tensorrt_llm/_torch/pyexecutor/model_engine.py:83-104]() [tensorrt_llm/_torch/pyexecutor/model_engine.py:51-73]()

For details, see [ModelEngine and Forward Pass Execution](#7.3).

Sources: [tensorrt_llm/_torch/pyexecutor/model_engine.py:51-73](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:83-104]()

### 7.4. Sampler and Token Generation

The executor imports sampler abstractions and sample-state types, while executor construction utilities import `TorchSampler` and `instantiate_sampler`. Sampling strategies and token-generation behavior are documented in the child page. [tensorrt_llm/_torch/pyexecutor/py_executor.py:123-124]() [_util.py:75-82]()

For details, see [Sampler and Token Generation](#7.4).

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:123-124](), [tensorrt_llm/_torch/pyexecutor/_util.py:75-82]()

### 7.5. Proxy-Worker Architecture and IPC

The proxy-worker and IPC architecture is documented separately from the in-process runtime components described here. For details, see [Proxy-Worker Architecture and IPC](#7.5).

Sources: [tensorrt_llm/llmapi/llm.py:43-50]()

### 7.6. Post-Processing Workers

The public LLM API imports post-processing worker configuration and post-processing types. The child page follows result handling through post-processing and detokenization. [tensorrt_llm/llmapi/llm.py:43-48]()

For details, see [Post-Processing Workers](#7.6).

Sources: [tensorrt_llm/llmapi/llm.py:43-48]()

## Factory and Initialization Sequence

The construction utilities connect configuration and runtime components: `py_executor_creator.py` imports `PyTorchModelEngine` and `PyExecutor`, while `_util.py` imports resource managers, samplers, scheduler implementations, and `KVCacheManagerV2`. This overview does not prescribe a detailed initialization order. [tensorrt_llm/_torch/pyexecutor/py_executor_creator.py:46-61]() [_util.py:64-87]()

### Diagram: Construction Utilities and Runtime Components

```mermaid
flowchart TD
    Args["TorchLlmArgs"]
    Creator["py_executor_creator.py"]
    Util["_util.py"]
    ModelEngine["PyTorchModelEngine"]
    Resource["ResourceManager"]
    Cache["KVCacheManagerV2"]
    Sampler["TorchSampler"]
    Scheduler["SimpleScheduler"]
    Executor["PyExecutor"]

    Args --> Creator
    Creator --> Util
    Creator --> ModelEngine
    Util --> Resource
    Util --> Cache
    Util --> Sampler
    Util --> Scheduler
    Creator --> Executor
```

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor_creator.py:46-61](), [_util.py:64-87]()

## References

- `tensorrt_llm/_torch/pyexecutor/py_executor.py` [tensorrt_llm/_torch/pyexecutor/py_executor.py:83-133]()
- `tensorrt_llm/_torch/pyexecutor/model_engine.py` [tensorrt_llm/_torch/pyexecutor/model_engine.py:51-104]()
- `tensorrt_llm/_torch/pyexecutor/resource_manager.py` [tensorrt_llm/_torch/pyexecutor/resource_manager.py:138-162]()
- `tensorrt_llm/_torch/pyexecutor/_util.py` [_util.py:64-87]()
- `tensorrt_llm/_torch/pyexecutor/py_executor_creator.py` [tensorrt_llm/_torch/pyexecutor/py_executor_creator.py:46-61]()
- `tensorrt_llm/llmapi/llm.py` [tensorrt_llm/llmapi/llm.py:43-50]()

Sources: [tensorrt_llm/_torch/pyexecutor/py_executor.py:83-133](), [tensorrt_llm/_torch/pyexecutor/model_engine.py:51-104](), [tensorrt_llm/_torch/pyexecutor/resource_manager.py:138-162](), [tensorrt_llm/_torch/pyexecutor/_util.py:64-87](), [tensorrt_llm/_torch/pyexecutor/py_executor_creator.py:46-61](), [tensorrt_llm/llmapi/llm.py:43-50]()

---

