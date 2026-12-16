<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page FMHA Code Generation System · fetched 2026-11-17 -->

# FMHA Code Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ck_tile/01_fmha/CMakeLists.txt](example/ck_tile/01_fmha/CMakeLists.txt)
- [example/ck_tile/01_fmha/README.md](example/ck_tile/01_fmha/README.md)
- [example/ck_tile/01_fmha/codegen/cpp_symbol_map.py](example/ck_tile/01_fmha/codegen/cpp_symbol_map.py)
- [example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py](example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py)
- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py](example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py)
- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py](example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py)
- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py](example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py)
- [example/ck_tile/01_fmha/codegen/ops/fmha_pagedkv_prefill.py](example/ck_tile/01_fmha/codegen/ops/fmha_pagedkv_prefill.py)
- [example/ck_tile/01_fmha/example_fmha_bwd.cpp](example/ck_tile/01_fmha/example_fmha_bwd.cpp)
- [example/ck_tile/01_fmha/example_fmha_fwd.cpp](example/ck_tile/01_fmha/example_fmha_fwd.cpp)
- [example/ck_tile/01_fmha/fmha_bwd.hpp](example/ck_tile/01_fmha/fmha_bwd.hpp)
- [example/ck_tile/01_fmha/fmha_bwd_runner.hpp](example/ck_tile/01_fmha/fmha_bwd_runner.hpp)
- [example/ck_tile/01_fmha/fmha_fwd.hpp](example/ck_tile/01_fmha/fmha_fwd.hpp)
- [example/ck_tile/01_fmha/fmha_fwd_runner.hpp](example/ck_tile/01_fmha/fmha_fwd_runner.hpp)
- [example/ck_tile/01_fmha/generate.py](example/ck_tile/01_fmha/generate.py)
- [example/ck_tile/01_fmha/quant.hpp](example/ck_tile/01_fmha/quant.hpp)
- [example/ck_tile/01_fmha/script/benchmark_bwd.sh](example/ck_tile/01_fmha/script/benchmark_bwd.sh)
- [example/ck_tile/01_fmha/script/benchmark_fwd.sh](example/ck_tile/01_fmha/script/benchmark_fwd.sh)
- [example/ck_tile/01_fmha/script/run_full_test.sh](example/ck_tile/01_fmha/script/run_full_test.sh)
- [example/ck_tile/01_fmha/script/smoke_test_bwd.sh](example/ck_tile/01_fmha/script/smoke_test_bwd.sh)
- [example/ck_tile/01_fmha/script/smoke_test_fwd.sh](example/ck_tile/01_fmha/script/smoke_test_fwd.sh)
- [include/ck_tile/core/tensor/load_tile.hpp](include/ck_tile/core/tensor/load_tile.hpp)
- [include/ck_tile/core/tensor/load_tile_transpose.hpp](include/ck_tile/core/tensor/load_tile_transpose.hpp)
- [include/ck_tile/core/tensor/tensor_view.hpp](include/ck_tile/core/tensor/tensor_view.hpp)
- [include/ck_tile/core/tensor/tile_window.hpp](include/ck_tile/core/tensor/tile_window.hpp)
- [include/ck_tile/core/tensor/tile_window_linear.hpp](include/ck_tile/core/tensor/tile_window_linear.hpp)
- [include/ck_tile/ops/fmha/block/block_attention_quant_scale_enum.hpp](include/ck_tile/ops/fmha/block/block_attention_quant_scale_enum.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_bwd_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_bwd_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp)
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_v3_kernel.hpp](include/ck_tile/ops/fmha/kernel/fmha_fwd_v3_kernel.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dot_do_o.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dot_do_o.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_kr_ktr_vr.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_kr_ktr_vr.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_kr_ktr_vr_iglp.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_kr_ktr_vr_iglp.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_selector.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_selector.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_trload_kr_ktr_vr.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_trload_kr_ktr_vr.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_trload_qr_qtr_dor.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_dq_dk_dv_pipeline_trload_qr_qtr_dor.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_problem.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_problem.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_trload_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_bwd_pipeline_trload_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_v3_pipeline.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_v3_pipeline.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_v3_pipeline_default_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_fwd_v3_pipeline_default_policy.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_async.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_tdm.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_tdm.hpp)
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_tdm_policy.hpp](include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs_tdm_policy.hpp)
- [include/ck_tile/ops/gemm/block/block_gemm_areg_breg_creg_v2.hpp](include/ck_tile/ops/gemm/block/block_gemm_areg_breg_creg_v2.hpp)
- [library/src/tensor_operation_instance/gpu/mha/CMakeLists.txt](library/src/tensor_operation_instance/gpu/mha/CMakeLists.txt)
- [test/ck_tile/fmha/CMakeLists.txt](test/ck_tile/fmha/CMakeLists.txt)
- [test/ck_tile/fmha/test_fmha_bwd.cpp](test/ck_tile/fmha/test_fmha_bwd.cpp)
- [test/ck_tile/fmha/test_fmha_fwd.cpp](test/ck_tile/fmha/test_fmha_fwd.cpp)
- [test/ck_tile/fmha/test_qr_tdm_causal_mapping.cpp](test/ck_tile/fmha/test_qr_tdm_causal_mapping.cpp)
- [test/ck_tile/fmha/test_qr_tdm_lds_padding.cpp](test/ck_tile/fmha/test_qr_tdm_lds_padding.cpp)

</details>



## Purpose and Scope

The FMHA (Fused Multi-Head Attention) Code Generation System is a Python-driven framework within the Composable Kernel (CK) library that generates thousands of specialized C++ GPU kernel instances tailored for various FMHA configurations.

This system addresses the compile-time explosion challenges inherent in template-heavy C++ codebases by generating each kernel configuration as an independent source file. This approach enables parallel compilation, dramatically improves build scalability, and ensures manageable build times.

This page provides a comprehensive technical overview of this system’s architecture, data flow, key classes and functions, and output code patterns. For descriptions of FMHA kernel algorithms and runtime usage, refer to related FMHA operation documentation.

---
## System Architecture

The FMHA code generation system is structured into several distinct functional components:

- **Entry Point: `generate.py`**  
  The master script parsing command-line arguments, selecting GPU architectures, APIs, optimization dimensions, output directories, and kernel filtering patterns. It dynamically discovers FMHA operation modules and orchestrates kernel and API dispatch file generation.

- **Operation Modules (`example/ck_tile/01_fmha/codegen/ops/*.py`)**  
  Dedicated Python modules implement generators for FMHA variants including:  
  - `fmha_fwd.py`: Forward FMHA kernels with comprehensive tiling and pipeline variants.  
  - `fmha_bwd.py`: Backward FMHA kernels for gradients.  
  - `fmha_fwd_splitkv.py`, `fmha_fwd_appendkv.py`, `fmha_pagedkv_prefill.py`: Specialized forward-kernel variants for Split-KV, Append-KV, and Paged KV cache prefill operations.

- **Kernel Configuration Management**  
  Configuration classes and dataclasses encapsulate tuning parameters like tile sizes, data types, padding, pipeline types, and architectural traits. A kernel component factory enumerates valid kernel parameter combinations based on GPU target and head dimension (hdim).

- **Symbol Mapping (`cpp_symbol_map.py`)**  
  Python dictionaries map codegen parameter names to exact C++ type names, enums, and compile-time constants for template instantiations, ensuring consistent and type-safe kernel generation.

- **Output Artifacts**  
  The system produces:  
  - Per-kernel C++ source blobs (`.cpp` files) with explicit template instantiations.  
  - API dispatch source files that implement runtime kernel selection logic based on device properties and runtime parameters.

### Architecture Diagram: Overall Codegen Structure

```mermaid
graph TB
    subgraph "Entry Point"
        generate["generate.py<br/>- Parses CLI<br/>- Dispatches to op generators"]
    end
    
    subgraph "Operation Generators [codegen/ops/]"
        fmha_fwd["fmha_fwd.py<br/>- Kernel enumeration<br/>- Kernel codegen<br/>- API dispatch"]
        fmha_bwd["fmha_bwd.py<br/>- Backward pass kernels"]
        fmha_splitkv["fmha_fwd_splitkv.py<br/>- Split-KV support"]
        fmha_appendkv["fmha_fwd_appendkv.py<br/>- Append-KV support"]
        fmha_batch_prefill["fmha_pagedkv_prefill.py<br/>- Paged KV cache prefill"]
    end
    
    subgraph "Configuration Space & Factories"
        KernelComponentFactory["KernelComponentFactoryGfx9, Gfx950<br/>- get_hdim_tile_size_dict()"]
        KernelConfigClasses["@dataclass FmhaFwdTileSize<br/>@dataclass FmhaFwdPipeline<br/>@dataclass FmhaFwdKernel"]
    end
    
    subgraph "Symbol Mapping"
        cpp_symbol_map["cpp_symbol_map.py<br/>Maps python values to C++ types/enums"]
    end
    
    subgraph "Generated Files"
        kernel_blobs["Kernel instantiation files<br/>e.g., fmha_fwd_d128_fp16_batch_*.cpp"]
        api_files["API dispatch source files<br/>fmha_fwd_api.cpp"]
    end
    
    generate --> fmha_fwd
    generate --> fmha_bwd
    generate --> fmha_splitkv
    generate --> fmha_appendkv
    generate --> fmha_batch_prefill
    
    fmha_fwd --> KernelComponentFactory --> KernelConfigClasses
    fmha_fwd --> cpp_symbol_map
    
    KernelConfigClasses --> kernel_blobs
    fmha_fwd --> api_files
    
    cpp_symbol_map --> kernel_blobs
    cpp_symbol_map --> api_files
```

### CLI and Operation Module Handler Discovery

`generate.py` accepts command-line arguments such as:  

- `--api` specifying FMHA APIs to generate (e.g., `fwd`, `fwd_splitkv`, `bwd`)  
- `--targets` listing GPU architectures to target (e.g., gfx90a, gfx942, gfx12xx)  
- `--optdim` specifying head dimensions to generate  
- `--filter` applying fnmatch-style filters to kernel instances  
- `--output_dir` designating the directory to write generated files

The script dynamically loads all operation modules under `codegen/ops/` using Python's `pkgutil` and dispatches generation calls to these modules based on the `api` argument.

```mermaid
graph LR
    CLI["argparse parsing<br/>--api, --targets, --filter, --output_dir, --optdim"]
    parse["args = parser.parse_args()"]
    discover["for mod in pkgutil.iter_modules(codegen.ops):<br/>load mod and register handlers"]
    dispatch["call handler based on API and mode"]
    
    CLI --> parse --> discover --> dispatch
```

---
## Configuration Space Enumeration

Because FMHA kernels use heavy C++ template specialization, the codegen enumerates over multiple parameter dimensions:

- **GPU architectures:** gfx9, gfx11, gfx12, gfx125 (GFX11/12/1250 and variants)  
- **Head dimensions (`hdim`):** Various sizes e.g., 32, 48, 64, 80, 96, 128, 160, 192, 256 depending on arch  
- **Data types:** fp32, fp16, bf16, fp8 variants (fp8bf16, fp8fp32), and mx_fp4/fp8  
- **Tile sizes:** Detailed tiling parameters including block and warp tile sizes for Q/K/V matrices  
- **Pipelines:** Pipeline classes representing different compute strategies (QR, QS, QR Async, Transpose Load, V3)  
- **Feature flags:** Padding types, bias types, masks, dropout, quantization scales, occupancy settings  

### Tile Size Parameters Example

Each kernel configuration is represented by the `FmhaFwdTileSize` dataclass with members like:

| Parameter | Description | Typical Values |
|-|-|-|
| `F_bm0` | Block tile size along Q length (M dimension) | 16, 32, 64, 128 |
| `F_bn0` | Block tile size along K length (N dimension) | 32, 64, 128 |
| `F_bk0` | GEMM inner dimension size (K dimension) | 16, 32, 64, 128 |
| `F_bn1` | Block tile size along V head dimension | 32, 64, 128, 256 |
| `F_bk1` | GEMM dimension for KV (K dimension) | 16, 32 |
| `F_bk0max` | Maximum K dimension for Q reload | 32, 64, 96, 128, 192, 256 |
| Warp layout parameters `F_rm0, F_rn0, F_rk0`, `F_rm1, F_rn1, F_rk1` | Warp-level tiling per GEMM | 1, 2, 4 |
| Warp tile sizes `F_wm0, F_wn0, F_wk0`, `F_wm1, F_wn1, F_wk1` | Warp-level tile sizes | 16, 32 |
| `F_occupancy` | Block concurrency parameter | -1 (auto), 1, 2 |

Each GPU architecture filters and validates allowed tile sizes with the factory method `get_hdim_tile_size_dict()`, returning permissible tile size sets for a given configuration.

### Pipeline Variant to C++ Template Mapping

Pipeline tags (strings) map to C++ template classes. Major pipeline variants include:

| Pipeline Tag            | C++ Template Class                           | Description                                |
|------------------------|----------------------------------------------|--------------------------------------------|
| `qr`                   | `ck_tile::BlockFmhaFwdPipelineQRKSVS`       | Default QR pipeline where Q loads once    |
| `qs`                   | `ck_tile::BlockFmhaFwdPipelineQSKSVS`       | QS pipeline with alternative load strategy |
| `qr_async`             | `ck_tile::BlockFmhaFwdPipelineQRKSVSAsync`  | Async copy version with K async loading   |
| `qr_async_trload`      | `ck_tile::BlockFmhaFwdPipelineQRKSVSTrLoad` | Transpose load variation                  |
| `qr_async_trload_v3`   | `ck_tile::FmhaFwdV3Kernel`                   | Specialized kernel for gfx950 arch        |

### Diagram: Pipeline and Feature Integration

```mermaid
graph TB
    qr["'qr' Pipeline<br/>BlockFmhaFwdPipelineQRKSVS"]
    qs["'qs' Pipeline<br/>BlockFmhaFwdPipelineQSKSVS"]
    qr_async["'qr_async' Pipeline<br/>BlockFmhaFwdPipelineQRKSVSAsync"]
    trload["'qr_async_trload' Pipeline<br/>BlockFmhaFwdPipelineQRKSVSTrLoad"]
    trload_v3["'qr_async_trload_v3' Pipeline<br/>FmhaFwdV3Kernel (gfx950 specialized)"]
    
    vlayout["V layout: 'row' / 'col' mapped to C++ types"]
    padding["Padding flags: spad, skpad, dpad, dvpad"]
    features["Feature flags:<br/>logits, bias (no/elementwise/alibi), mask (no/causal/generic), lse, dropout, qscale"]
    
    qr --> vlayout --> padding --> features
    qs --> vlayout --> padding --> features
    qr_async --> vlayout --> padding --> features
    trload --> vlayout --> padding --> features
    trload_v3 --> vlayout --> padding --> features
```

### Kernel Instance Enumeration

The system enumerates kernel combinations with the function `get_pipelines()`. It yields a stream of `FmhaFwdKernel` dataclass instances combining architecture traits, tile sizes, data types, pipeline variants, and feature flags.

---
## Code Generation Process

### Kernel Class Representation and Rendering

Each kernel configuration is encapsulated by the `FmhaFwdKernel` dataclass defined in `fmha_fwd.py`. It holds:

- Architecture trait object (e.g., Gfx9, Gfx950)
- Head dimension (`hdim`)
- Data type (fp16, bf16, etc.)
- Mode (batch or group)
- Tile size parameters (`FmhaFwdTileSize` instance)
- Pipeline variant (`FmhaFwdPipeline` instance)

This class implements a `render()` method that performs string substitution on a large C++ kernel template (`FMHA_FWD_KERNEL_BODY_TEMPLATE`), producing a complete `.cpp` source file string for the given kernel instance.

The template includes multiple `using` type aliases defining:

- `fmha_dtype` as the C++ data type structure (e.g., `FmhaFwdFp16`)  
- Tile sizes encapsulated in type sequences (`fmha_block_tile`, `fmha_shape`)  
- `fmha_traits` indicating feature flags (bias, dropout, mask, qscale)  
- The pipeline and epilogue kernel classes bound to the parameterized problem  
- The explicit template specialization of a `fmha_fwd_<trait>()` function which launches the kernel and handles argument validation

### Diagram: Kernel Object to Generated C++ Source

```mermaid
graph TB
    kernel_obj["@dataclass FmhaFwdKernel"]
    render_method["render(): formats FMHA_FWD_KERNEL_BODY_TEMPLATE"]
    cplus_code["C++ declarations and kernel instantiation:<br/>- fmha_dtype<br/>- fmha_block_tile<br/>- fmha_shape<br/>- fmha_traits<br/>- fmha_pipeline_problem<br/>- fmha_kernel<br/>- template<> float fmha_fwd_<trait>()"]
    
    kernel_obj --> render_method --> cplus_code
```

### API Trait Registration and Runtime Dispatch

Generated kernel traits are registered in an API pool class `FmhaFwdApiPool` that maintains a collection of all kernel traits keyed by architecture, data type, and head dimension ranges.

The kernel traits are represented by `FmhaFwdApiTrait` objects that include compile-time constants and runtime filter checks (e.g., checking bias type, mask type, padding constraints).

The API pool's `render()` method produces a C++ source file implementing a layered dispatch function named `fmha_fwd()`. This runtime function performs hierarchical filtering:

1. Select kernels for the current GPU architecture  
2. Filter by requested data type  
3. Filter by head dimension class  
4. At lowest level, filter using runtime checks on padding, bias, dropout, mask, quantization flags

The dispatch is implemented as a cascade of `if` statements over trait properties, calling the associated specialized kernel launch function.

### Diagram: API Pool Trait Registration and Runtime Dispatch

```mermaid
graph TB
    api_pool["FmhaFwdApiPool:<br/>pool keyed by arch/dtype/hdim"]
    register_traits["register_traits(trait)<br/>checks duplicates and stores trait"]
    trait_class["@dataclass FmhaFwdApiTrait"]
    runtime_checks["Runtime checks:<br/>scheck, skcheck, dcheck, dvcheck, seqtune, constraint"]
    api_render["render(): produces C++ API dispatch function"]
    cascading_dispatch["Runtime dispatch:<br/>nested if-statements filtering by traits"]
    kernel_call["Call kernel: fmha_fwd_<trait>()"]
    
    api_pool --> register_traits --> trait_class
    trait_class --> runtime_checks
    runtime_checks --> api_render --> cascading_dispatch --> kernel_call
```

### File Generation Workflow

The automated generation workflow is encapsulated in the `write_blobs()` function of `fmha_fwd.py`. It performs:

- Enumerate kernels matching specified architectures and features (`get_all_fwd_kernels()`)  
- Filter kernels by optdim list, fnmatch patterns specified by user arguments  
- For each kernel, generate `.cpp` source code with `render()`  
- Accumulate all registered API traits into one API dispatch source file  
- Write all generated files to the specified output directory  

```mermaid
graph TB
    write_blobs["write_blobs()"]
    enumerate["Enumerate kernels with get_all_fwd_kernels()"]
    filter_kernels["Apply fnmatch and optdim filters"]
    generate_files["Generate kernel source files"]
    register_traits["Register traits in API pool"]
    generate_api["Generate API dispatch source"]
    write_out["Write files to output directory"]
    
    write_blobs --> enumerate --> filter_kernels
    filter_kernels --> generate_files
    filter_kernels --> register_traits
    register_traits --> generate_api
    generate_files --> write_out
    generate_api --> write_out
```

---
## Runtime Dispatch System

The generated FMHA API source implements a multi-stage dispatch mechanism in C++ that selects the most suitable kernel at runtime.

- **Architecture dispatch:** Filters kernels compiled for the detected GPU architecture.
- **Data type dispatch:** Selects kernels matching the requested input and output data types.
- **Head dimension dispatch:** Chooses kernels specialized for head dimension sizes (e.g., 32, 64, 128).
- **Detailed trait filtering:** Applies runtime checks on:

  - Whether the operation is in group or batch mode  
  - V tensor layout (row or column major)  
  - Whether logits soft cap is enabled  
  - Masking and bias type filters  
  - Other feature flags such as dropout, quantization scale type, padding flags

The dispatch finally calls directly an explicitly instantiated kernel template specialization function like `fmha_fwd_<trait>()`.

Example dispatch condition snippet:

```cpp
if ((t.is_group_mode == MODE_MAP[mode]) &&
    (t.is_v_rowmajor == LAYOUT_MAP[vlayout]) &&
    (t.has_logits_soft_cap == BOOL_MAP[logits]) &&
    (MASK_CHECK_MAP[mask]) &&
    (t.bias_type == BIAS_CHECK_MAP[bias]) &&
    (t.has_lse == BOOL_MAP[lse]) &&
    (t.has_dropout == BOOL_MAP[dropout]) &&
    (t.do_fp8_static_quant == BOOL_MAP[squant]) &&
    (t.skip_min_seqlen_q == BOOL_MAP[skip]) &&
    (scheck) && (seqtune) &&
    (skcheck) && (dcheck) &&
    (dvcheck) && (constraint)) {
        using trait_ = fmha_fwd_traits_< ... >;
        return fmha_fwd_<trait_>(s, a);
}
```

This mechanism ensures correctness and performance by selecting kernels optimized for input parameters and hardware capabilities.

---
## Specialized Variant Generation

The codegen system also generates kernel variations beyond the standard FMHA forward kernels:

### Split-KV Forward Kernels

Split-KV splits the Key/Value sequence length axis for very long sequences requiring partitioned computation and merging.

- Implements two kernel classes:

  - `FmhaFwdSplitKVKernel`: Kernel for each split partition, outputs partial accumulations.  
  - `FmhaFwdSplitKVCombineKernel`: Combines partial results into final outputs.

- Uses `BlockFmhaFwdSplitKVPipelineQRKSVS` as pipeline class.

- Kernel code bodies are generated with special flags for uneven splits and paged KV cache usage.

### Diagram: Split-KV Kernel Generation Workflow

```mermaid
graph TB
    splitkv_config["fmha_fwd_splitkv.py: get_all_splitkv_fwd_kernels()"]
    stage1["@dataclass FmhaFwdSplitKVKernel:<br/>Generates split-KV partition kernels"]
    stage2["@dataclass FmhaFwdSplitKVCombineKernel:<br/>Generates combining kernel"]
    dispatch["Dispatch by num_splits:<br/>run_instance<kHasUnevenSplits=bool>()"]
    pagedkv_flags["Paged KV support:<br/>pagedkv flags,<br/>block_table_ptr"]
    
    splitkv_config --> stage1 --> stage2
    splitkv_config --> dispatch
    splitkv_config --> pagedkv_flags
```

### Append-KV Forward Kernels

Append-KV kernels update the KV cache with new tokens and optionally apply rotary embeddings.

- Kernel classes specify special pointers to new KV tensors and token indices.

- Rotary embeddings supported include: none, default, freqs_cis mapped to `NoRotaryEmbedding`, `DefaultRotaryEmbedding`, `FreqsCisRotaryEmbedding` C++ types.

- Paged KV cache layouts controlled by `block_table_ptr` and `page_block_size`.

- The pipeline class is `BlockFmhaFwdAppendKVPipeline`.

### Diagram: Append-KV Kernel Generation Workflow

```mermaid
graph TB
    appendkv_main["fmha_fwd_appendkv.py: get_all_appendkv_fwd_kernels()"]
    kv_args["@dataclass FmhaFwdAppendKVKernel:<br/>New KV pointers, sequence length"]
    rotary_map["Rotary embeddings:<br/>none -> NoRotaryEmbedding<br/>default -> DefaultRotaryEmbedding<br/>freqs_cis -> FreqsCisRotaryEmbedding"]
    pagedkv_support["Paged KV cache traits:<br/>block_table_ptr, page_block_size"]
    pipeline_setup["Pipeline:<br/>BlockFmhaFwdAppendKVPipeline instantiation"]
    
    appendkv_main --> kv_args
    appendkv_main --> rotary_map
    appendkv_main --> pagedkv_support
    kv_args --> pipeline_setup
    rotary_map --> pipeline_setup
    pagedkv_support --> pipeline_setup
```

### Backward FMHA Pass Kernels

Backward pass kernel generation is split into three categories, each with their own dataclass:

| Kernel Type          | Dataclass                | Purpose                                   | Outputs                           |
|----------------------|--------------------------|-------------------------------------------|---------------------------------|
| Dot product kernel    | `FmhaBwdOGradDotOKernel` | Computes dot(dO, O)                        | D tensor (M0=64 pipeline)       |
| Gradient kernel       | `FmhaBwdDQDKDVKernel`    | Computes gradients dQ, dK, dV via 5 GEMMs | dQ, dK, dV tensors              |
| Conversion kernel     | `FmhaBwdConvertDQKernel` | Converts and reformats dQ memory layout  | Reformatted dQ tensor            |

The `render()` methods for these classes generate special template instantiations specifying pipeline, tile sizes, and modes. The final FMHA backward dispatch launches these kernels in sequence, efficiently computing backward passes.

### Diagram: Backward Kernel Generation and Dispatch

```mermaid
graph LR
    dot_kernel["@dataclass FmhaBwdOGradDotOKernel"]
    dq_dk_dv_kernel["@dataclass FmhaBwdDQDKDVKernel"]
    convert_kernel["@dataclass FmhaBwdConvertDQKernel"]
    kernel_dispatch["fmha_bwd_<...>() dispatches kernels in sequence"]
    
    dot_kernel --> kernel_dispatch
    dq_dk_dv_kernel --> kernel_dispatch
    convert_kernel --> kernel_dispatch
```

---
## CMake Integration and Build

- Kernel source files generated by the Python codegen are compiled independently to enable parallel builds.

- The CMake build system for FMHA (defined in `example/ck_tile/01_fmha/CMakeLists.txt`) filters kernel instances by:

  - Supported GPU targets (gfx9, gfx11, gfx12)  
  - Data types allowed (from `DTYPES` configuration)  
  - File pattern filters (e.g., exclude fp8 kernels if not enabled)

- The build uses Python scripts to list generated blobs (`fwd_blob_list.txt` and `bwd_blob_list.txt`) and incorporates them into compile targets with correct architecture flags.

- The `--receipt` option in `generate.py` allows generating a subset of kernel instances for particular integration consumers (e.g., FlashAttention).

---
## Symbol Mapping

The module `cpp_symbol_map.py` defines comprehensive Python-to-C++ mappings for:

- Data types (e.g., `"fp16"` → `FmhaFwdFp16`)  
- Pipeline classes (e.g., `"qr"` → `ck_tile::BlockFmhaFwdPipelineQRKSVS`)  
- Boolean flags (`"t"` → `true`)  
- Layout enums (`"row"` → `ck_tile::tensor_layout::gemm::RowMajor`)  
- Attention bias enums (`"no"` → `ck_tile::BlockAttentionBiasEnum::NO_BIAS`)  
- Mask type mappings and mask checking expressions  

This mapping ensures that generated C++ code is consistent and correctly typed based on the symbolic parameters defined in Python.

---
# References

- [example/ck_tile/01_fmha/generate.py:1-168]()
- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd.py:1-178]()
- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd_splitkv.py:1-166]()
- [example/ck_tile/01_fmha/codegen/ops/fmha_fwd_appendkv.py:1-178]()
- [example/ck_tile/01_fmha/codegen/ops/fmha_bwd.py:1-141]()
- [example/ck_tile/01_fmha/codegen/cpp_symbol_map.py:1-90]()
- [example/ck_tile/01_fmha/CMakeLists.txt:1-163]()
- [include/ck_tile/ops/fmha/kernel/fmha_fwd_kernel.hpp:1-175]()
- [include/ck_tile/ops/fmha/pipeline/block_fmha_pipeline_qr_ks_vs.hpp:1-136]()

---

