<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 13 AutoTuner and Kernel Optimization · fetched 2026-11-19 -->

# AutoTuner and Kernel Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorrt_llm/_torch/autotuner.py](tensorrt_llm/_torch/autotuner.py)
- [tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py](tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py)
- [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py](tensorrt_llm/_torch/custom_ops/torch_custom_ops.py)
- [tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py](tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py)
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
- [tensorrt_llm/_torch/utils.py](tensorrt_llm/_torch/utils.py)
- [tests/unittest/_torch/attention/test_flashinfer_decode_tensor_cores.py](tests/unittest/_torch/attention/test_flashinfer_decode_tensor_cores.py)
- [tests/unittest/_torch/misc/test_autotuner.py](tests/unittest/_torch/misc/test_autotuner.py)

</details>



## Purpose and Scope

TensorRT-LLM’s PyTorch autotuning system helps select kernel tactics for supported operations. Tuning configurations describe shape buckets, constraints, profiling options, and distributed tuning behavior; custom-op runners connect operation-specific candidates to the `AutoTuner` framework. This page is a high-level map. For implementation details, see [AutoTuner Architecture](#13.1) and [Custom Op Integration and Tunable Runners](#13.2). [tensorrt_llm/_torch/autotuner.py:51-63]()

Sources: `tensorrt_llm/_torch/autotuner.py`, `tensorrt_llm/_torch/custom_ops/torch_custom_ops.py`

---

## System Architecture Overview

`TuningConfig` provides the configuration surface for tuning, including dynamic tensor dimensions, constraints, CUDA-graph and cold-L2 options, and distributed tuning strategies. The autotuner module also imports the global timer interfaces `delay_kernel` and `record_global_timer`; the tuning lifecycle and profiling-cache behavior are covered in [AutoTuner Architecture](#13.1). [tensorrt_llm/_torch/autotuner.py:42-43]()[tensorrt_llm/_torch/autotuner.py:51-63]()[tensorrt_llm/_torch/autotuner.py:96-157]()

The code connects `AutoTuner`, `TunableRunner`, and operation-specific custom-op modules. For example, `torch_custom_ops.py` imports the tuning interfaces, while `cute_dsl_custom_ops.py` imports `AutoTuner`, `TunableRunner`, and tuning configuration types. [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py:37-39]()[tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py:19-21]()

**Diagram: Autotuning concepts mapped to code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Tune["Configure tuning"]
        Shapes["Describe dynamic shapes"]
        Coordinate["Choose distributed tuning policy"]
        Time["Time candidate kernels"]
    end

    subgraph "Code Entity Space"
        TuningConfig["TuningConfig"]
        DynamicTensorSpec["DynamicTensorSpec"]
        DistributedTuningStrategy["DistributedTuningStrategy"]
        AutoTuner["AutoTuner"]
        record_global_timer["record_global_timer"]
    end

    Tune --> TuningConfig
    Shapes --> DynamicTensorSpec
    Coordinate --> DistributedTuningStrategy
    Time --> AutoTuner
    AutoTuner --> record_global_timer
```

Sources: `tensorrt_llm/_torch/autotuner.py`

For details on tuning configuration, profiling-cache behavior, kernel selection, and profiling timers, see [AutoTuner Architecture](#13.1). [tensorrt_llm/_torch/autotuner.py:42-43]()[tensorrt_llm/_torch/autotuner.py:96-157]()

---

## Custom Ops and Tunable Runners

Custom-op modules connect operation-specific implementations to the tuning abstractions. `torch_custom_ops.py` imports `AutoTuner`, `TunableRunner`, `TuningConfig`, and related types; it defines `MoERunner` as a `TunableRunner` subclass and supplies a tuning configuration with dynamic token buckets and a distributed strategy. [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py:37-39]()[tensorrt_llm/_torch/custom_ops/torch_custom_ops.py:82-103]()

`trtllm_gen_custom_ops.py` includes `prepare_dummy_topk_and_hook`, which checks whether tuning is active and prepares dummy routing inputs and a tuning hook for profiling. Other custom-op integration points include `cpp_custom_ops.py`, `flashinfer_custom_ops.py`, and `cute_dsl_custom_ops.py`; their interfaces and responsibilities are documented in [Custom Op Integration and Tunable Runners](#13.2). [tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py:83-141]()[tensorrt_llm/_torch/custom_ops/torch_custom_ops.py:61-70]()

**Diagram: Custom-op tuning concepts mapped to code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Op["Custom operation"]
        Runner["Provide tunable runner"]
        Inputs["Prepare representative profiling inputs"]
        Backends["Integrate backend-specific operations"]
    end

    subgraph "Code Entity Space"
        torch_custom_ops["tensorrt_llm/_torch/custom_ops/torch_custom_ops.py"]
        MoERunner["MoERunner"]
        TunableRunner["TunableRunner"]
        prepare_dummy_topk_and_hook["prepare_dummy_topk_and_hook"]
        trtllm_gen_custom_ops["tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py"]
        cpp_custom_ops["cpp_custom_ops.py"]
        flashinfer_custom_ops["flashinfer_custom_ops.py"]
        cute_dsl_custom_ops["tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py"]
    end

    Op --> torch_custom_ops
    Runner --> MoERunner
    MoERunner --> TunableRunner
    Inputs --> prepare_dummy_topk_and_hook
    prepare_dummy_topk_and_hook --> trtllm_gen_custom_ops
    Backends --> cpp_custom_ops
    Backends --> flashinfer_custom_ops
    Backends --> cute_dsl_custom_ops
```

Sources: `tensorrt_llm/_torch/custom_ops/torch_custom_ops.py`, `tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py`, `tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py`

For the `TunableRunner` interface and backend-specific integration details, see [Custom Op Integration and Tunable Runners](#13.2). [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py:37-39]()[tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py:19-21]()

---

## Links to Child Pages

- **[AutoTuner Architecture](#13.1)** — Covers the `AutoTuner`, tuning configuration, profiling cache, kernel selection strategies, `trtllm_gen_custom_ops`, and profiling timer.
- **[Custom Op Integration and Tunable Runners](#13.2)** — Covers the `TunableRunner` interface and integration points for `cpp_custom_ops`, `flashinfer_custom_ops`, and `cute_dsl_custom_ops`.

Sources: `tensorrt_llm/_torch/autotuner.py`, `tensorrt_llm/_torch/custom_ops/torch_custom_ops.py`, `tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py`

---

This overview maps the tuning abstractions to the custom-op integration points. Follow the child pages for implementation specifics.

---

