<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · page 6 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GraphCompiler/include/GraphCompiler/Interfaces/EmitMojoState.h](GraphCompiler/include/GraphCompiler/Interfaces/EmitMojoState.h)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPAttrs.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPAttrs.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPDialect.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPDialect.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.h](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.h)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOpInterfaces.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.h](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.h)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.td](GraphCompiler/include/GraphCompiler/MAPDialect/Dialect/MAPOps.td)
- [GraphCompiler/include/GraphCompiler/MAPDialect/Transforms/MAPTransforms.td](GraphCompiler/include/GraphCompiler/MAPDialect/Transforms/MAPTransforms.td)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/KernelDeclAdaptor.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/KernelDeclAdaptor.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/MojoRegistry.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Analysis/MojoRegistry.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td](GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGPasses.td](GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGPasses.td)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoBuilder.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoBuilder.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoIdentifiers.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Support/MojoIdentifiers.h)
- [GraphCompiler/include/GraphCompiler/MOGGDialect/Support/PlatformPredicate.h](GraphCompiler/include/GraphCompiler/MOGGDialect/Support/PlatformPredicate.h)
- [GraphCompiler/lib/Conversion/MOToMAP/MOToMAP.cpp](GraphCompiler/lib/Conversion/MOToMAP/MOToMAP.cpp)
- [GraphCompiler/lib/GraphCompiler.cpp](GraphCompiler/lib/GraphCompiler.cpp)
- [GraphCompiler/lib/Interfaces/EmitMojoState.cpp](GraphCompiler/lib/Interfaces/EmitMojoState.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPAttrs.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPAttrs.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPDialect.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPDialect.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOps.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOps.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsAsm.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOpsAsm.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOpsLowerableToMOGG.cpp)
- [GraphCompiler/lib/MAPDialect/Dialect/MAPOpsTraits.cpp](GraphCompiler/lib/MAPDialect/Dialect/MAPOpsTraits.cpp)
- [GraphCompiler/lib/MAPDialect/Transforms/FuseKernels.cpp](GraphCompiler/lib/MAPDialect/Transforms/FuseKernels.cpp)
- [GraphCompiler/lib/MAPDialect/Transforms/InferMaxSimdWidth.cpp](GraphCompiler/lib/MAPDialect/Transforms/InferMaxSimdWidth.cpp)
- [GraphCompiler/lib/MOGGDialect/Analysis/KernelDeclAdaptor.cpp](GraphCompiler/lib/MOGGDialect/Analysis/KernelDeclAdaptor.cpp)
- [GraphCompiler/lib/MOGGDialect/Analysis/MojoRegistry.cpp](GraphCompiler/lib/MOGGDialect/Analysis/MojoRegistry.cpp)
- [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp](GraphCompiler/lib/MOGGDialect/MOGGOps.cpp)
- [GraphCompiler/lib/MOGGDialect/Support/MojoBuilder.cpp](GraphCompiler/lib/MOGGDialect/Support/MojoBuilder.cpp)
- [GraphCompiler/lib/MOGGDialect/Support/PlatformPredicate.cpp](GraphCompiler/lib/MOGGDialect/Support/PlatformPredicate.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/EmitMojo.cpp](GraphCompiler/lib/MOGGDialect/Transforms/EmitMojo.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/ImportPackages.cpp](GraphCompiler/lib/MOGGDialect/Transforms/ImportPackages.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/TestKernelRegistrations.cpp](GraphCompiler/lib/MOGGDialect/Transforms/TestKernelRegistrations.cpp)
- [GraphCompiler/lib/MOGGDialect/Transforms/ValidateKernelRegistry.cpp](GraphCompiler/lib/MOGGDialect/Transforms/ValidateKernelRegistry.cpp)
- [GraphCompiler/lib/MOGGDialect/VerifyKernels.cpp](GraphCompiler/lib/MOGGDialect/VerifyKernels.cpp)
- [GraphCompiler/test/integration/cpu/BUILD.bazel](GraphCompiler/test/integration/cpu/BUILD.bazel)
- [GraphCompiler/test/kernels/testing_kernels.mojo](GraphCompiler/test/kernels/testing_kernels.mojo)
- [GraphCompiler/test/kernels/unfused_execute_invalid_stubs/unfused_execute_invalid_kernels.mojo](GraphCompiler/test/kernels/unfused_execute_invalid_stubs/unfused_execute_invalid_kernels.mojo)
- [GraphCompiler/test/kernels/view_kernel_stubs/view_kernels.mojo](GraphCompiler/test/kernels/view_kernel_stubs/view_kernels.mojo)
- [GraphCompiler/test/mo-opt/MAPDialect/Parsing/gcd-attr.mlir](GraphCompiler/test/mo-opt/MAPDialect/Parsing/gcd-attr.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/existing-limit.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/existing-limit.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise-phases.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise-phases.mlir)
- [GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise.mlir](GraphCompiler/test/mo-opt/MAPDialect/Transforms/InferMaxSimdWidth/rowwise.mlir)
- [GraphCompiler/test/mo-opt/MGPDialect/Transforms/collective-device-graph-emit-mojo.mlir](GraphCompiler/test/mo-opt/MGPDialect/Transforms/collective-device-graph-emit-mojo.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/import-platforms.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/import-platforms.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/mogg-import-unfused-execute-errors.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/mogg-import-unfused-execute-errors.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/test-kernel-registrations.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/test-kernel-registrations.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-builtin-kernel-registry.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-builtin-kernel-registry.mlir)
- [GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-kernel-registry.mlir](GraphCompiler/test/mo-opt/MOGGDialect/Transforms/validate-kernel-registry.mlir)
- [Kernels/lib/max_license/MojoString/mojo_string_c_api.mojo](Kernels/lib/max_license/MojoString/mojo_string_c_api.mojo)
- [Mojo/test/mojo-integration/max_license/unified_closures_device_passable.mojo](Mojo/test/mojo-integration/max_license/unified_closures_device_passable.mojo)
- [max/kernels/benchmarks/BUILD.bazel](max/kernels/benchmarks/BUILD.bazel)
- [max/kernels/benchmarks/gpu/linalg/bench_grouped_matmul_amd.mojo](max/kernels/benchmarks/gpu/linalg/bench_grouped_matmul_amd.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_mla.mojo](max/kernels/benchmarks/gpu/nn/bench_mla.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_mla_decode_sparse_bf16_amd.mojo](max/kernels/benchmarks/gpu/nn/bench_mla_decode_sparse_bf16_amd.mojo)
- [max/kernels/src/graph_compiler/extensibility/decorators.mojo](max/kernels/src/graph_compiler/extensibility/decorators.mojo)
- [max/kernels/src/linalg/matmul/gpu/amd/__init__.mojo](max/kernels/src/linalg/matmul/gpu/amd/__init__.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/attention.mojo](max/kernels/src/nn/attention/gpu/amd_structured/attention.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/buffers.mojo](max/kernels/src/nn/attention/gpu/amd_structured/buffers.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/config.mojo](max/kernels/src/nn/attention/gpu/amd_structured/config.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/kv_buffer.mojo](max/kernels/src/nn/attention/gpu/amd_structured/kv_buffer.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_decode.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_decode.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_decode_streaming.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_decode_streaming.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mha_prefill.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mha_prefill.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mla_decode.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mla_decode.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/mla_prefill.mojo](max/kernels/src/nn/attention/gpu/amd_structured/mla_prefill.mojo)
- [max/kernels/src/nn/attention/gpu/amd_structured/softmax.mojo](max/kernels/src/nn/attention/gpu/amd_structured/softmax.mojo)
- [max/kernels/src/nn/attention/gpu/mha.mojo](max/kernels/src/nn/attention/gpu/mha.mojo)
- [max/kernels/src/nn/attention/gpu/mha_decode_partition_heuristic.mojo](max/kernels/src/nn/attention/gpu/mha_decode_partition_heuristic.mojo)
- [max/kernels/src/nn/attention/gpu/mla.mojo](max/kernels/src/nn/attention/gpu/mla.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm90/attention.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm90/attention.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm90/mha.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm90/mha.mojo)
- [max/kernels/src/nn/attention/mha_mask.mojo](max/kernels/src/nn/attention/mha_mask.mojo)
- [max/kernels/src/nn/attention/mha_utils.mojo](max/kernels/src/nn/attention/mha_utils.mojo)
- [max/kernels/src/structured_kernels/amd_tile_io.mojo](max/kernels/src/structured_kernels/amd_tile_io.mojo)
- [max/kernels/test/gpu/fuzz/corpus/mla_prefill/mla_prefill_pass_batch_size1_mu_target_x10990_num_keys67_spike_mode1.json](max/kernels/test/gpu/fuzz/corpus/mla_prefill/mla_prefill_pass_batch_size1_mu_target_x10990_num_keys67_spike_mode1.json)
- [max/kernels/test/gpu/kv_cache/BUILD.bazel](max/kernels/test/gpu/kv_cache/BUILD.bazel)
- [max/kernels/test/gpu/kv_cache/test_mha_rel_logits_ragged_paged.mojo](max/kernels/test/gpu/kv_cache/test_mha_rel_logits_ragged_paged.mojo)
- [max/kernels/test/gpu/linalg/BUILD.bazel](max/kernels/test/gpu/linalg/BUILD.bazel)
- [max/kernels/test/gpu/linalg/test_mxfp4_grouped_matmul_amd_kernels.mojo](max/kernels/test/gpu/linalg/test_mxfp4_grouped_matmul_amd_kernels.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp4_moe_matmul_amd_routed.mojo](max/kernels/test/gpu/linalg/test_mxfp4_moe_matmul_amd_routed.mojo)
- [max/kernels/test/gpu/linalg/test_mxfp4_preshuffle_layouts.mojo](max/kernels/test/gpu/linalg/test_mxfp4_preshuffle_layouts.mojo)
- [max/kernels/test/gpu/nn/BUILD.bazel](max/kernels/test/gpu/nn/BUILD.bazel)
- [max/kernels/test/gpu/nn/test_attention_fp8_tail_stress_amd.mojo](max/kernels/test/gpu/nn/test_attention_fp8_tail_stress_amd.mojo)
- [max/kernels/test/gpu/nn/test_flash_attention_amd.mojo](max/kernels/test/gpu/nn/test_flash_attention_amd.mojo)
- [max/kernels/test/gpu/nn/test_mha_causal_mask_amd.mojo](max/kernels/test/gpu/nn/test_mha_causal_mask_amd.mojo)
- [max/kernels/test/gpu/nn/test_mha_sink_weights.mojo](max/kernels/test/gpu/nn/test_mha_sink_weights.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_fold.mojo](max/kernels/test/gpu/nn/test_mla_decode_fold.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_partition_policy_amd.mojo](max/kernels/test/gpu/nn/test_mla_decode_partition_policy_amd.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_sparse_bf16_key_amd.mojo](max/kernels/test/gpu/nn/test_mla_decode_sparse_bf16_key_amd.mojo)
- [max/kernels/test/gpu/nn/test_mla_decode_sparse_rows_bf16_amd.mojo](max/kernels/test/gpu/nn/test_mla_decode_sparse_rows_bf16_amd.mojo)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager_interface.py](max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager_interface.py)
- [max/python/max/pipelines/lib/arch_lookup.py](max/python/max/pipelines/lib/arch_lookup.py)
- [max/python/max/pipelines/lib/config/__init__.py](max/python/max/pipelines/lib/config/__init__.py)
- [max/python/max/pipelines/lib/config/config.py](max/python/max/pipelines/lib/config/config.py)
- [max/python/max/pipelines/lib/config/model_config.py](max/python/max/pipelines/lib/config/model_config.py)
- [max/python/max/pipelines/lib/config/profiling_config.py](max/python/max/pipelines/lib/config/profiling_config.py)
- [max/python/max/pipelines/lib/model_manifest.py](max/python/max/pipelines/lib/model_manifest.py)
- [max/python/max/pipelines/lib/pipeline_args.py](max/python/max/pipelines/lib/pipeline_args.py)
- [max/python/max/pipelines/lib/pipeline_runtime_config.py](max/python/max/pipelines/lib/pipeline_runtime_config.py)
- [max/python/max/pipelines/lib/registry.py](max/python/max/pipelines/lib/registry.py)
- [max/python/max/pipelines/lora/config.py](max/python/max/pipelines/lora/config.py)
- [max/python/max/serve/scheduler/base.py](max/python/max/serve/scheduler/base.py)
- [max/python/max/serve/scheduler/batch_constructor/text_batch_constructor.py](max/python/max/serve/scheduler/batch_constructor/text_batch_constructor.py)
- [max/python/max/serve/scheduler/batch_constructor/token_budget.py](max/python/max/serve/scheduler/batch_constructor/token_budget.py)
- [max/python/max/serve/scheduler/config.py](max/python/max/serve/scheduler/config.py)
- [max/python/max/serve/scheduler/decode_scheduler.py](max/python/max/serve/scheduler/decode_scheduler.py)
- [max/python/max/serve/scheduler/di_dispatchers.py](max/python/max/serve/scheduler/di_dispatchers.py)
- [max/python/max/serve/scheduler/prefill_scheduler.py](max/python/max/serve/scheduler/prefill_scheduler.py)
- [max/tests/integration/pipelines/test_model_config_encoding_resolution.py](max/tests/integration/pipelines/test_model_config_encoding_resolution.py)
- [max/tests/integration/pipelines/test_model_config_subfolder.py](max/tests/integration/pipelines/test_model_config_subfolder.py)
- [max/tests/integration/pipelines/test_model_manifest.py](max/tests/integration/pipelines/test_model_manifest.py)
- [max/tests/integration/pipelines/test_pipeline_config_model_override.py](max/tests/integration/pipelines/test_pipeline_config_model_override.py)
- [max/tests/integration/pipelines/test_pipeline_config_resolve.py](max/tests/integration/pipelines/test_pipeline_config_resolve.py)
- [max/tests/integration/test_common/mocks/pipeline_config.py](max/tests/integration/test_common/mocks/pipeline_config.py)
- [max/tests/integration/unorganized/test_config_pure.py](max/tests/integration/unorganized/test_config_pure.py)
- [max/tests/integration/unorganized/test_registry.py](max/tests/integration/unorganized/test_registry.py)
- [max/tests/tests/pipelines/lib/test_cli_config_file_precedence.py](max/tests/tests/pipelines/lib/test_cli_config_file_precedence.py)
- [max/tests/tests/pipelines/lib/test_max_config_basic.py](max/tests/tests/pipelines/lib/test_max_config_basic.py)
- [max/tests/tests/pipelines/lib/test_pipeline_args.py](max/tests/tests/pipelines/lib/test_pipeline_args.py)
- [max/tests/tests/serve/scheduler/common.py](max/tests/tests/serve/scheduler/common.py)
- [max/tests/tests/serve/scheduler/test_decode_scheduler_cancel_race.py](max/tests/tests/serve/scheduler/test_decode_scheduler_cancel_race.py)
- [max/tests/tests/serve/scheduler/test_decode_ttl.py](max/tests/tests/serve/scheduler/test_decode_ttl.py)
- [max/tests/tests/serve/scheduler/test_di.py](max/tests/tests/serve/scheduler/test_di.py)
- [max/tests/tests/serve/scheduler/test_paged_scheduler.py](max/tests/tests/serve/scheduler/test_paged_scheduler.py)
- [max/tests/tests/serve/scheduler/test_scheduler_config.py](max/tests/tests/serve/scheduler/test_scheduler_config.py)
- [max/tests/tests/serve/scheduler/test_text_batch_constructor.py](max/tests/tests/serve/scheduler/test_text_batch_constructor.py)
- [max/tests/tests/serve/scheduler/test_token_budget.py](max/tests/tests/serve/scheduler/test_token_budget.py)
- [max/tests/tests/serve/test_di_prefill_context_serialization.py](max/tests/tests/serve/test_di_prefill_context_serialization.py)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Modular repository at https://github.com/modular/modular. It serves as a comprehensive reference for onboarding engineers to understand the relationship between high-level concepts, MLIR dialects, and their implementation in the Mojo language and MAX platform ecosystems.

Sources: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:14-38](), [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:14-28]()

---

## 1. Mojo Language Core & Compiler Terms

Foundational concepts related to the Mojo programming language, standard library primitives, type systems, and the compiler dialect stack (`LIT`, `KGEN`, `POP`, `CO`, `HLCF`).

- **`Parameter`**
  A compile-time constant or type passed to a struct or function inside square brackets `[]`, enabling genericity and specialization. Parameters influence code generation and are represented by compiler attributes and manipulated via parameter evaluation contexts.
  Implementation: Handled in the parser and elaborator, mapped to backend attributes.
  See: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:64-70]()

- **`TileTensor`**
  A core data structure providing structured memory access with compile-time layout information, multi-dimensional coordinate spaces, and architecture-specific optimizations (such as TMA and swizzling).
  Implementation: Defined in layout modules and utilized extensively in tensor computations.
  See: [max/kernels/src/nn/attention/gpu/mha.mojo:68-76]()

- **`Origin`**
  A metadata construct used to track ownership, lifetime, and mutability invariants for references, ensuring memory safety across asynchronous tasks and GPU memory spaces.
  See: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:128-133]()

- **`DType`**
  Represents data types such as `float32`, `bfloat16`, `int8`, and `fp8` variants used throughout MAX and Mojo compiler IR for tensor elements and kernel dispatch.
  See: [max/tests/integration/unorganized/test_config_pure.py:25-26]()

- **`KGEN Dialect`**
  The MLIR dialect responsible for kernel generation, parameterized types, low-level intrinsics, and SIMD vector operations within the Mojo compiler toolchain.
  See: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:38-39]()

### Diagram: Mojo Language Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ParamConcept["Compile-Time Parameter"]
        LayoutConcept["Structured Tensor Layout"]
        MemoryConcept["Reference Lifetime & Ownership"]
    end

    subgraph "CodeEntitySpace"
        ParamEntity["FusionInfoAttr"]
        LayoutEntity["TileTensor"]
        MemoryEntity["UntrackedOrigin"]
    end

    ParamConcept --> ParamEntity
    LayoutConcept --> LayoutEntity
    MemoryConcept --> MemoryEntity
```
Sources: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:64-70](), [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:128-133](), [max/kernels/src/nn/attention/gpu/mha.mojo:68-76]()

---

## 2. MAX Platform & MLIR Dialects

Core architectural abstractions powering the MAX inference engine, pipelines, graph compiler, and internal MLIR dialects (`MO`, `MAP`, `MOGG`, `MGP`).

- **`Pipeline`**
  An end-to-end inference workflow orchestrating model execution stages, tokenizers, request scheduling, and memory management.
  Implementation: Configured via pipeline manifests and model execution registries.
  See: [max/python/max/pipelines/lib/config/config.py:14-15]()

- **`KVCacheConfig`**
  A configuration structure managing paged key-value cache memory blocks across layers to support continuous batching and efficient memory utilization during autoregressive generation.
  See: [max/python/max/pipelines/lib/config/config.py:28-28]()

- **`MO Dialect (!mo)`**
  The high-level graph compiler MLIR dialect representing architecture-agnostic tensor operations, shapes, and composite data flows.
  See: [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:27-28]()

- **`MAP Dialect (!map)`**
  An intermediate MLIR dialect in the graph compiler handling parallel loop nests, index spaces, and affine tensor transformations before kernel fusion.
  See: [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:21-25]()

- **`MOGG Dialect (!mogg)`**
  The graph compiler dialect responsible for kernel outlining, fusion analysis, and generating Mojo kernel stubs from tensor operations.
  See: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:17-18]()

- **`MGP Dialect (!mgp)`**
  The lower-level device-graph synthesis dialect that maps fused execution routines and memory barriers to hardware targets.
  See: [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:21-23]()

### Diagram: MAX Platform Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        KVCacheStore["KV Cache Configuration"]
        DialectMO["MO Tensor Operations"]
        DialectMAP["MAP Parallel Loop Dialect"]
        DialectMOGG["MOGG Kernel Fusion"]
    end

    subgraph "CodeEntitySpace"
        CacheEntity["KVCacheConfig"]
        MOEntity["GraphCompiler/MODialect"]
        MAPEntity["GraphCompiler/MAPDialect"]
        MOGGEntity["GraphCompiler/MOGGDialect"]
    end

    KVCacheStore --> CacheEntity
    DialectMO --> MOEntity
    DialectMAP --> MAPEntity
    DialectMOGG --> MOGGEntity
```
Sources: [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:21-28](), [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:17-23](), [max/python/max/pipelines/lib/config/config.py:28-28]()

---

## 3. GPU Architecture & Quantization Terminology

Hardware-specific acceleration concepts, matrix multiplication kernels, and precision formats.

- **`TMA (Tensor Memory Accelerator)`**
  A hardware feature on NVIDIA Hopper (SM90) and Blackwell (SM100) GPUs for asynchronous, multi-dimensional tensor copies between global memory (DRAM) and shared memory (SRAM).
  See: [max/kernels/src/nn/attention/gpu/mha.mojo:77-82]()

- **`MMA / WGMMA (Matrix Multiply-Accumulate)`**
  Hardware-accelerated matrix multiplication instructions executed at warp and block granularity (e.g., Hopper WGMMA, Blackwell tcgen05, AMD MFMA).
  See: [max/kernels/src/nn/attention/gpu/mha.mojo:87-90]()

- **`Flash Attention (FA2 / FA3)`**
  Optimized attention algorithms minimizing high-bandwidth memory (HBM) round-trips via tiling, online softmax, and recomputation.
  Implementation: `flash_attention` in `max/kernels/src/nn/attention/gpu/mha.mojo`.
  See: [max/kernels/src/nn/attention/gpu/mha.mojo:13-20]()

- **`MLA (Multi-head Latent Attention)`**
  Attention mechanism compressing key-value states into low-rank latent vectors (used in models like DeepSeek-V3), supported by specialized decode and prefill kernels.
  See: [max/kernels/src/nn/attention/gpu/mla.mojo:14-20]()

- **`Block-Scaled Quantization (MXFP4 / MXFP8 / NVFP4)`**
  Quantization formats where blocks of elements share scale factors (microscaling formats), executed via specialized block-scaled tensor core instructions.
  See: [max/kernels/test/gpu/linalg/BUILD.bazel:24-32]()

Sources: [max/kernels/src/nn/attention/gpu/mha.mojo:13-90](), [max/kernels/src/nn/attention/gpu/mla.mojo:14-20](), [max/kernels/test/gpu/linalg/BUILD.bazel:24-32]()

---

## 4. Serving, Pipelines & Benchmarking Metrics

Operational terms and performance indicators for MAX serving infrastructure.

- **`Ragged Batching`**
  A sequence batching strategy where variable-length input sequences are concatenated into a single flat tensor along the sequence dimension, tracked via row offsets.
  Implementation: Handled in ragged KV cache and attention kernels.
  See: [max/kernels/src/nn/attention/gpu/mla.mojo:105-112]()

- **`TTFT (Time To First Token)`**
  The latency duration from receiving an inference request until the first output token is generated, dominated by the prefill phase.

- **`ITL (Inter-Token Latency)`**
  The average time elapsed between consecutive generated tokens during autoregressive decoding.

Sources: [max/kernels/src/nn/attention/gpu/mla.mojo:105-112]()

---

## 5. Comprehensive Abbreviations Reference

| Term | Full Name | Context / Notes |
|---|---|---|
| **AST** | Abstract Syntax Tree | Parsed syntactic representation of Mojo code. |
| **FA2 / FA3** | FlashAttention-2 / FlashAttention-3 | High-performance GPU attention algorithms. [max/kernels/src/nn/attention/gpu/mha.mojo:13-20]() |
| **ITL** | Inter-Token Latency | Serving metric measuring time between output tokens. |
| **MAP** | Mapped Parallel Dialect | MLIR dialect for parallel loops and affine index spaces. [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:21-25]() |
| **MEF** | Model Emission Format | Compiled model serialization format for MLRT. [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:49-49]() |
| **MGP** | Modular GPU Dialect | Device-graph synthesis MLIR dialect. [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:21-23]() |
| **MLA** | Multi-head Latent Attention | Low-rank compressed KV attention architecture. [max/kernels/src/nn/attention/gpu/mla.mojo:14-20]() |
| **MMA** | Matrix Multiply-Accumulate | Hardware tensor core instruction primitive. [max/kernels/src/nn/attention/gpu/mha.mojo:87-90]() |
| **MO** | Modular Operations Dialect | High-level graph compiler MLIR dialect for tensor ops. [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:27-28]() |
| **MOGG** | Modular Graph Generator | MLIR dialect for kernel outlining and stub generation. [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:17-18]() |
| **MTP** | Multi-Token Prediction | Speculative decoding draft mechanism. [max/kernels/src/nn/attention/gpu/mla.mojo:14-19]() |
| **MXFP** | Microscaling Formats | Block-scaled low-precision data types (MXFP4, MXFP8). [max/kernels/test/gpu/linalg/BUILD.bazel:24-32]() |
| **TMA** | Tensor Memory Accelerator | Asynchronous memory copy engine on modern GPUs. [max/kernels/src/nn/attention/gpu/mha.mojo:77-82]() |
| **TTFT** | Time To First Token | Serving latency metric for request prefill phase. |
| **WGMMA** | Warpgroup Matrix Multiply-Accumulate | NVIDIA Hopper tensor core intrinsic. [max/kernels/src/nn/attention/gpu/mha.mojo:87-90]() |

Sources: [GraphCompiler/include/GraphCompiler/MOGGDialect/MOGGOps.td:21-49](), [GraphCompiler/lib/MOGGDialect/MOGGOps.cpp:17-23](), [max/kernels/src/nn/attention/gpu/mha.mojo:13-90](), [max/kernels/src/nn/attention/gpu/mla.mojo:14-20](), [max/kernels/test/gpu/linalg/BUILD.bazel:24-32]()