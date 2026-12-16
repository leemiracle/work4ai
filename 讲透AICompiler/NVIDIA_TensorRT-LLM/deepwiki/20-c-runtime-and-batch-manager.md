<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 20 C++ Runtime and Batch Manager · fetched 2026-11-17 -->

# C++ Runtime and Batch Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/include/tensorrt_llm/batch_manager/kvCacheManager.h](cpp/include/tensorrt_llm/batch_manager/kvCacheManager.h)
- [cpp/include/tensorrt_llm/batch_manager/kvCacheTransferManager.h](cpp/include/tensorrt_llm/batch_manager/kvCacheTransferManager.h)
- [cpp/include/tensorrt_llm/batch_manager/llmRequest.h](cpp/include/tensorrt_llm/batch_manager/llmRequest.h)
- [cpp/include/tensorrt_llm/executor/dataTransceiverState.h](cpp/include/tensorrt_llm/executor/dataTransceiverState.h)
- [cpp/include/tensorrt_llm/executor/executor.h](cpp/include/tensorrt_llm/executor/executor.h)
- [cpp/include/tensorrt_llm/runtime/utils/mpiUtils.h](cpp/include/tensorrt_llm/runtime/utils/mpiUtils.h)
- [cpp/tensorrt_llm/batch_manager/CMakeLists.txt](cpp/tensorrt_llm/batch_manager/CMakeLists.txt)
- [cpp/tensorrt_llm/batch_manager/capacityScheduler.cpp](cpp/tensorrt_llm/batch_manager/capacityScheduler.cpp)
- [cpp/tensorrt_llm/batch_manager/kvCacheManager.cpp](cpp/tensorrt_llm/batch_manager/kvCacheManager.cpp)
- [cpp/tensorrt_llm/batch_manager/kvCacheTransferManager.cpp](cpp/tensorrt_llm/batch_manager/kvCacheTransferManager.cpp)
- [cpp/tensorrt_llm/batch_manager/llmRequest.cpp](cpp/tensorrt_llm/batch_manager/llmRequest.cpp)
- [cpp/tensorrt_llm/common/CMakeLists.txt](cpp/tensorrt_llm/common/CMakeLists.txt)
- [cpp/tensorrt_llm/executor/CMakeLists.txt](cpp/tensorrt_llm/executor/CMakeLists.txt)
- [cpp/tensorrt_llm/executor/kvCacheRetentionConfig.cpp](cpp/tensorrt_llm/executor/kvCacheRetentionConfig.cpp)
- [cpp/tensorrt_llm/executor/samplingConfigSerialization.cpp](cpp/tensorrt_llm/executor/samplingConfigSerialization.cpp)
- [cpp/tensorrt_llm/executor/serialization.cpp](cpp/tensorrt_llm/executor/serialization.cpp)
- [cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp](cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp)
- [cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManager.cpp](cpp/tensorrt_llm/nanobind/batch_manager/kvCacheManager.cpp)
- [cpp/tensorrt_llm/nanobind/executor/request.cpp](cpp/tensorrt_llm/nanobind/executor/request.cpp)
- [cpp/tensorrt_llm/runtime/CMakeLists.txt](cpp/tensorrt_llm/runtime/CMakeLists.txt)
- [cpp/tensorrt_llm/runtime/bufferManager.cpp](cpp/tensorrt_llm/runtime/bufferManager.cpp)
- [cpp/tensorrt_llm/runtime/bufferManagerNvls.cpp](cpp/tensorrt_llm/runtime/bufferManagerNvls.cpp)
- [cpp/tensorrt_llm/runtime/utils/mpiUtils.cpp](cpp/tensorrt_llm/runtime/utils/mpiUtils.cpp)
- [cpp/tests/CMakeLists.txt](cpp/tests/CMakeLists.txt)
- [cpp/tests/unit_tests/batch_manager/CMakeLists.txt](cpp/tests/unit_tests/batch_manager/CMakeLists.txt)
- [cpp/tests/unit_tests/batch_manager/capacitySchedulerTest.cpp](cpp/tests/unit_tests/batch_manager/capacitySchedulerTest.cpp)
- [cpp/tests/unit_tests/batch_manager/kvCacheManagerTest.cpp](cpp/tests/unit_tests/batch_manager/kvCacheManagerTest.cpp)
- [cpp/tests/unit_tests/batch_manager/kvCacheManagerV2SlotAllocatorTest.cpp](cpp/tests/unit_tests/batch_manager/kvCacheManagerV2SlotAllocatorTest.cpp)
- [cpp/tests/unit_tests/batch_manager/kvCacheUtilsTest.cpp](cpp/tests/unit_tests/batch_manager/kvCacheUtilsTest.cpp)
- [cpp/tests/unit_tests/batch_manager/llmRequestTest.cpp](cpp/tests/unit_tests/batch_manager/llmRequestTest.cpp)
- [cpp/tests/unit_tests/common/CMakeLists.txt](cpp/tests/unit_tests/common/CMakeLists.txt)
- [cpp/tests/unit_tests/executor/CMakeLists.txt](cpp/tests/unit_tests/executor/CMakeLists.txt)
- [cpp/tests/unit_tests/executor/genUniqueAgentNameTest.cpp](cpp/tests/unit_tests/executor/genUniqueAgentNameTest.cpp)
- [cpp/tests/unit_tests/executor/serializeUtilsTest.cpp](cpp/tests/unit_tests/executor/serializeUtilsTest.cpp)
- [cpp/tests/unit_tests/runtime/CMakeLists.txt](cpp/tests/unit_tests/runtime/CMakeLists.txt)
- [cpp/tests/unit_tests/runtime/mpiUtilsTest.cpp](cpp/tests/unit_tests/runtime/mpiUtilsTest.cpp)
- [tensorrt_llm/_torch/pyexecutor/pp_utils.py](tensorrt_llm/_torch/pyexecutor/pp_utils.py)
- [tests/unittest/_torch/executor/test_pp_mpi_progress_pump.py](tests/unittest/_torch/executor/test_pp_mpi_progress_pump.py)
- [tests/unittest/_torch/executor/test_pp_mpi_progress_thread.py](tests/unittest/_torch/executor/test_pp_mpi_progress_thread.py)
- [tests/unittest/bindings/test_bindings_ut.py](tests/unittest/bindings/test_bindings_ut.py)
- [tests/unittest/bindings/test_executor_bindings.py](tests/unittest/bindings/test_executor_bindings.py)

</details>



## Purpose and scope

This page introduces the C++ inference runtime, batch manager, KV-cache components, and Python bindings at a high level. The C++ code organizes batch scheduling, request state, cache management, and runtime interfaces; the sections below point to child pages for implementation detail. [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:15-32](), [cpp/include/tensorrt_llm/batch_manager/llmRequest.h:37-79]()

Sources: [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:15-32](), [cpp/include/tensorrt_llm/batch_manager/llmRequest.h:37-79]()

---

### System Architecture Overview

The codebase separates executor-facing types from batch-manager request and cache components. The CMake targets show the batch scheduler, legacy KV-cache implementation, and batch-manager library as distinct build components; the nanobind module also exposes executor and internal batch-manager submodules. [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:92-140](), [cpp/tensorrt_llm/nanobind/bindings.cpp:76-147]()

**Diagram: Runtime concepts and code entities**

```mermaid
graph TD
    subgraph "Executor_API"
        ExecutorTypes["executor::SamplingConfig"]
        PublicRequest["executor::Request"]
    end

    subgraph "Batch_Manager"
        RequestState["LlmRequestState"]
        GenericRequest["GenericLlmRequest"]
        Scheduler["tllm_batch_scheduler"]
        CacheManager["KVCacheManager"]
    end

    subgraph "Python_Bindings"
        NanobindModule["TRTLLM_NB_MODULE"]
        ExecutorSubmodule["m.executor"]
        InternalBatchManager["m.internal.batch_manager"]
    end

    PublicRequest --> ExecutorTypes
    GenericRequest --> RequestState
    Scheduler --> GenericRequest
    CacheManager --> GenericRequest
    NanobindModule --> ExecutorSubmodule
    NanobindModule --> InternalBatchManager
```

Sources: [cpp/include/tensorrt_llm/executor/executor.h:61-89](), [cpp/include/tensorrt_llm/batch_manager/llmRequest.h:37-79](), [cpp/include/tensorrt_llm/batch_manager/llmRequest.h:92-130](), [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:92-114](), [cpp/tensorrt_llm/nanobind/bindings.cpp:76-147]()

---

## Inflight Batching and Decoder

The batch-manager build includes scheduler components such as `capacityScheduler.cpp` and `microBatchScheduler.cpp`, alongside KV-cache management and request-state code. `KVCacheManager` is built as part of the legacy cache target; its header defines cache-pool configuration and block-related types. [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:92-114](), [cpp/include/tensorrt_llm/batch_manager/kvCacheManager.h:64-91]()

This page does not detail the decoder or scheduler policies. For details on `TrtGptModelInflightBatching`, `GptDecoderBatched`, `decoderState`, scheduling, eviction, and radix block trees, see [Inflight Batching and Decoder](#20.1). [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:92-114]()

Sources: [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:92-114](), [cpp/include/tensorrt_llm/batch_manager/kvCacheManager.h:64-91]()

---

## C++ Executor and Python Bindings

The executor API declares request-related configuration types such as `SamplingConfig`; batch-manager requests are represented by `GenericLlmRequest`, which carries request identifiers, token types, and sampling configuration in its constructor interface. Nanobind exposes executor and internal batch-manager submodules, and its batch-manager bindings register `GenericLlmRequest` methods for Python access. [cpp/include/tensorrt_llm/executor/executor.h:61-89](), [cpp/include/tensorrt_llm/batch_manager/llmRequest.h:92-130](), [cpp/tensorrt_llm/nanobind/bindings.cpp:138-147](), [cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp:49-54](), [cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp:93-151]()

**Diagram: Executor and request types across the binding boundary**

```mermaid
graph LR
    ExecutorAPI["executor::SamplingConfig"]
    InternalRequest["GenericLlmRequest<ITensor::SharedPtr>"]
    BindingInit["initBindings"]
    PyRequest["GenericLlmRequest Python class"]
    Module["m.executor and m.internal.batch_manager"]

    ExecutorAPI --> InternalRequest
    InternalRequest --> BindingInit
    BindingInit --> PyRequest
    BindingInit --> Module
```

Sources: [cpp/include/tensorrt_llm/executor/executor.h:61-89](), [cpp/include/tensorrt_llm/batch_manager/llmRequest.h:92-130](), [cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp:49-54](), [cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp:93-151](), [cpp/tensorrt_llm/nanobind/bindings.cpp:138-147]()

The executor and bindings child page covers the public API, serialization, environment utilities, C++ KV-cache manager, and build structure. For those details, see [C++ Executor and Python Bindings](#20.2). [cpp/tensorrt_llm/executor/serialization.cpp:82-141]()

Sources: [cpp/tensorrt_llm/executor/serialization.cpp:82-141]()

---

## KV Cache Transfer and Disaggregated Cache

The batch manager includes KV-cache transfer and cache-formatting components in its build, including `cacheTransceiver.cpp`, `cacheFormatter.cpp`, and `mlaCacheFormatter.cpp`. Its KV-cache manager interfaces also reference transfer-agent and cache-connector types. [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:21-32](), [cpp/include/tensorrt_llm/batch_manager/kvCacheManager.h:19-29]()

For details on transfer agents, cache transceivers and formatters, transfer buffers, and split/concat kernels, see [KV Cache Transfer and Disaggregated Cache](#20.3). [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:21-32]()

Sources: [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:21-32](), [cpp/include/tensorrt_llm/batch_manager/kvCacheManager.h:19-29]()

---

## LoRA and PEFT Runtime

The batch-manager build includes `peftCacheManager.cpp`, and its nanobind bindings include PEFT cache-manager types and register PEFT-related exceptions. These are the code-level entry points for the adapter-runtime topic on this page. [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:21-32](), [cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp:21-23](), [cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp:56-77]()

For details on LoRA management, C++ cache and module types, kernels, and PEFT integration, see [LoRA and PEFT Runtime](#20.4). [cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp:21-23]()

Sources: [cpp/tensorrt_llm/batch_manager/CMakeLists.txt:21-32](), [cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp:21-23](), [cpp/tensorrt_llm/nanobind/batch_manager/bindings.cpp:56-77]()

---

