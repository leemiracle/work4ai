<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 14 Environment and Configuration · fetched 2026-11-22 -->

# Environment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/advanced_features/hisparse_guide.mdx](docs/docs/advanced_features/hisparse_guide.mdx)
- [docs/docs/advanced_features/server_arguments.mdx](docs/docs/advanced_features/server_arguments.mdx)
- [docs/docs/references/environment_variables.mdx](docs/docs/references/environment_variables.mdx)
- [python/sglang/srt/arg_groups/cuda_graph_hook.py](python/sglang/srt/arg_groups/cuda_graph_hook.py)
- [python/sglang/srt/arg_groups/field_order.py](python/sglang/srt/arg_groups/field_order.py)
- [python/sglang/srt/arg_groups/fields/exec_.py](python/sglang/srt/arg_groups/fields/exec_.py)
- [python/sglang/srt/arg_groups/fields/model.py](python/sglang/srt/arg_groups/fields/model.py)
- [python/sglang/srt/arg_groups/hisparse_hook.py](python/sglang/srt/arg_groups/hisparse_hook.py)
- [python/sglang/srt/arg_groups/memory_hook.py](python/sglang/srt/arg_groups/memory_hook.py)
- [python/sglang/srt/arg_groups/model_hook.py](python/sglang/srt/arg_groups/model_hook.py)
- [python/sglang/srt/arg_groups/overrides.py](python/sglang/srt/arg_groups/overrides.py)
- [python/sglang/srt/arg_groups/pd_disaggregation_hook.py](python/sglang/srt/arg_groups/pd_disaggregation_hook.py)
- [python/sglang/srt/arg_groups/pipeline.py](python/sglang/srt/arg_groups/pipeline.py)
- [python/sglang/srt/arg_groups/platform_hook.py](python/sglang/srt/arg_groups/platform_hook.py)
- [python/sglang/srt/arg_groups/resolution_hooks.py](python/sglang/srt/arg_groups/resolution_hooks.py)
- [python/sglang/srt/arg_groups/validation_hook.py](python/sglang/srt/arg_groups/validation_hook.py)
- [python/sglang/srt/configs/model_config.py](python/sglang/srt/configs/model_config.py)
- [python/sglang/srt/environ.py](python/sglang/srt/environ.py)
- [python/sglang/srt/managers/scheduler_components/gc_freezer.py](python/sglang/srt/managers/scheduler_components/gc_freezer.py)
- [python/sglang/srt/mem_cache/kv_cache_dtype.py](python/sglang/srt/mem_cache/kv_cache_dtype.py)
- [python/sglang/srt/server_args.py](python/sglang/srt/server_args.py)
- [python/sglang/srt/utils/gc_utils.py](python/sglang/srt/utils/gc_utils.py)
- [test/registered/unit/configs/test_model_config.py](test/registered/unit/configs/test_model_config.py)
- [test/registered/unit/managers/scheduler_components/test_gc_freezer.py](test/registered/unit/managers/scheduler_components/test_gc_freezer.py)
- [test/registered/unit/managers/test_tokenizer_manager_audio_rejection.py](test/registered/unit/managers/test_tokenizer_manager_audio_rejection.py)
- [test/registered/unit/server_args/test_resolution_hook_registry.py](test/registered/unit/server_args/test_resolution_hook_registry.py)
- [test/registered/unit/server_args/test_server_args.py](test/registered/unit/server_args/test_server_args.py)
- [test/registered/unit/test_model_overrides.py](test/registered/unit/test_model_overrides.py)
- [test/registered/unit/test_rocm_pageable_h2d_staging.py](test/registered/unit/test_rocm_pageable_h2d_staging.py)

</details>



## Purpose and Scope

SGLang’s environment and configuration mechanisms supply runtime settings and connect platform metadata to execution entities. The environment variable subsystem manages process environment values via typed fields and singletons, while platform detection mechanisms inspect hardware capabilities (such as CUDA, ROCm/HIP, and NPU) to drive runtime dispatch and optimization strategies. 

For detailed information, see the child pages:
- [Environment Variables System](#14.1)
- [Hardware Detection and Platform Configuration](#14.2)

Sources: [python/sglang/srt/environ.py:45-124]()

## 14.1 Environment Variables System

The environment variable subsystem centers around `EnvField` and its typed subclasses in `python/sglang/srt/environ.py`. These classes handle retrieving, parsing, validating, and temporarily overriding environment configurations (such as cache directories, timeout thresholds, and feature flags). The singleton pattern ensures unified access across modules, and deprecated aliases provide backward compatibility with warnings.

For details, see [Environment Variables System](#14.1).

**Diagram: Configuration flow from environment variables to runtime components**

```mermaid
flowchart LR
    OS["os.environ"] --> FIELD["EnvField.get()"]
    FIELD --> PARSE["EnvBool / EnvInt / EnvStr / EnvJSON / EnvTuple"]
    PARSE --> ENV["envs"]
    ENV --> ARGS["ServerArgs"]
    ARGS --> CONTEXT["RuntimeContext"]
    CONTEXT --> SCHEDULER["Scheduler"]
```
Sources: [python/sglang/srt/environ.py:45-124](), [python/sglang/srt/environ.py:125-211]()

## 14.2 Hardware Detection and Platform Configuration

Hardware detection utilities inspect the underlying device architecture (e.g., checking `is_cuda`, `is_hip`, `is_npu`, or device capability versions) to initialize appropriate backend kernels, memory pools, and execution modes. These capabilities interface with `RuntimeContext` and `ServerArgs` to configure model runners and attention backends accordingly.

For details, see [Hardware Detection and Platform Configuration](#14.2).

**Diagram: Platform detection and hardware dispatch routing**

```mermaid
flowchart LR
    CHECKS["is_cpu / is_hip / is_npu / is_xpu"] --> UTILS["sglang.srt.utils"]
    UTILS --> PARALLEL["parallel_state.py"]
    UTILS --> BATCH["ForwardBatch"]
    ENV["envs"] --> ARGS["ServerArgs"]
    ARGS --> CONTEXT["RuntimeContext"]
    CONTEXT --> RUNNER["ModelRunner"]
    CONTEXT --> SCHEDULER["Scheduler"]
```
Sources: [python/sglang/srt/environ.py:11-26](), [python/sglang/srt/server_args.py:50-58](), [python/sglang/srt/runtime_context.py:14-23]()

## Summary

Environment variables and hardware platform checks work in tandem to establish the operating bounds of an SGLang deployment. Configuration inputs feed into `ServerArgs` and runtime singletons, while platform checks dictate which hardware-specific optimizations and attention kernels are activated. 

Sources: [python/sglang/srt/environ.py:45-124](), [python/sglang/srt/runtime_context.py:14-23]()

---

