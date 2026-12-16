<!-- source: DeepWiki mcp.deepwiki.com · repo uxlfoundation/oneDNN · page 6 Testing and Validation Infrastructure · fetched 2026-11-17 -->

# Testing and Validation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/benchdnn/benchdnn.cpp](tests/benchdnn/benchdnn.cpp)
- [tests/benchdnn/binary/binary.cpp](tests/benchdnn/binary/binary.cpp)
- [tests/benchdnn/bnorm/bnorm.cpp](tests/benchdnn/bnorm/bnorm.cpp)
- [tests/benchdnn/bnorm/ref_bnorm.cpp](tests/benchdnn/bnorm/ref_bnorm.cpp)
- [tests/benchdnn/common.cpp](tests/benchdnn/common.cpp)
- [tests/benchdnn/common.hpp](tests/benchdnn/common.hpp)
- [tests/benchdnn/concat/concat.cpp](tests/benchdnn/concat/concat.cpp)
- [tests/benchdnn/conv/conv.cpp](tests/benchdnn/conv/conv.cpp)
- [tests/benchdnn/deconv/deconv.cpp](tests/benchdnn/deconv/deconv.cpp)
- [tests/benchdnn/dnn_types.cpp](tests/benchdnn/dnn_types.cpp)
- [tests/benchdnn/dnn_types.hpp](tests/benchdnn/dnn_types.hpp)
- [tests/benchdnn/dnnl_common.cpp](tests/benchdnn/dnnl_common.cpp)
- [tests/benchdnn/dnnl_common.hpp](tests/benchdnn/dnnl_common.hpp)
- [tests/benchdnn/doc/benchdnn_general_info.md](tests/benchdnn/doc/benchdnn_general_info.md)
- [tests/benchdnn/doc/knob_summary.md](tests/benchdnn/doc/knob_summary.md)
- [tests/benchdnn/doc/knobs_attr.md](tests/benchdnn/doc/knobs_attr.md)
- [tests/benchdnn/doc/knobs_common.md](tests/benchdnn/doc/knobs_common.md)
- [tests/benchdnn/doc/knobs_encoding.md](tests/benchdnn/doc/knobs_encoding.md)
- [tests/benchdnn/eltwise/eltwise.cpp](tests/benchdnn/eltwise/eltwise.cpp)
- [tests/benchdnn/gnorm/gnorm.cpp](tests/benchdnn/gnorm/gnorm.cpp)
- [tests/benchdnn/ip/ip.cpp](tests/benchdnn/ip/ip.cpp)
- [tests/benchdnn/lnorm/lnorm.cpp](tests/benchdnn/lnorm/lnorm.cpp)
- [tests/benchdnn/lrn/lrn.cpp](tests/benchdnn/lrn/lrn.cpp)
- [tests/benchdnn/matmul/matmul.cpp](tests/benchdnn/matmul/matmul.cpp)
- [tests/benchdnn/pool/pool.cpp](tests/benchdnn/pool/pool.cpp)
- [tests/benchdnn/reduction/reduction.cpp](tests/benchdnn/reduction/reduction.cpp)
- [tests/benchdnn/reorder/reorder.cpp](tests/benchdnn/reorder/reorder.cpp)
- [tests/benchdnn/resampling/resampling.cpp](tests/benchdnn/resampling/resampling.cpp)
- [tests/benchdnn/rnn/rnn.cpp](tests/benchdnn/rnn/rnn.cpp)
- [tests/benchdnn/self/common.cpp](tests/benchdnn/self/common.cpp)
- [tests/benchdnn/softmax/softmax.cpp](tests/benchdnn/softmax/softmax.cpp)
- [tests/benchdnn/sum/sum.cpp](tests/benchdnn/sum/sum.cpp)
- [tests/benchdnn/utils/bench_mode.cpp](tests/benchdnn/utils/bench_mode.cpp)
- [tests/benchdnn/utils/bench_mode.hpp](tests/benchdnn/utils/bench_mode.hpp)
- [tests/benchdnn/utils/impl_filter.cpp](tests/benchdnn/utils/impl_filter.cpp)
- [tests/benchdnn/utils/impl_filter.hpp](tests/benchdnn/utils/impl_filter.hpp)
- [tests/benchdnn/utils/parser.cpp](tests/benchdnn/utils/parser.cpp)
- [tests/benchdnn/utils/parser.hpp](tests/benchdnn/utils/parser.hpp)
- [tests/benchdnn/utils/settings.hpp](tests/benchdnn/utils/settings.hpp)
- [tests/benchdnn/utils/summary.cpp](tests/benchdnn/utils/summary.cpp)
- [tests/benchdnn/utils/summary.hpp](tests/benchdnn/utils/summary.hpp)
- [tests/benchdnn/utils/timer.cpp](tests/benchdnn/utils/timer.cpp)
- [tests/benchdnn/utils/timer.hpp](tests/benchdnn/utils/timer.hpp)

</details>



## Purpose and Scope

This document describes oneDNN's comprehensive testing and validation infrastructure, which ensures correctness and measures performance across all primitives and backends. The infrastructure centers around **benchdnn**, a command-line testing tool that validates primitive implementations against reference computations and benchmarks their performance.

For information about the Graph API testing, see [Graph Testing Infrastructure](#6.3). For CI/CD automation details, see [CI/CD and Automation](#7.1).

## Architecture Overview

The testing infrastructure consists of three major components: the **benchdnn framework** (core testing harness), **primitive-specific drivers** (per-operation testing logic), and **validation utilities** (comparison, timing, reporting).

```mermaid
graph TD
    subgraph "Entry Point"
        MAIN["benchdnn.cpp::main()"]
        DISPATCH["Driver Dispatch"]
    end
    
    subgraph "Driver Layer"
        MATMUL_DRV["matmul::bench()"]
        CONV_DRV["conv::bench()"]
        BNORM_DRV["bnorm::bench()"]
        OTHER_DRV["Other Drivers..."]
    end
    
    subgraph "Core Framework [dnnl_common]"
        INIT_PRIM["init_prim()<br/>Primitive Creation"]
        EXEC["execute_and_wait()<br/>Execution"]
        CHECK["check_correctness()<br/>Validation"]
        PERF["measure_perf()<br/>Benchmarking"]
    end
    
    subgraph "Type System [dnn_types]"
        PRB["prb_t<br/>Problem Descriptor"]
        ATTR["attr_t<br/>Attributes"]
        RES["res_t<br/>Result Tracking"]
        ARGS["args_t<br/>Memory Arguments"]
    end
    
    subgraph "Utilities"
        PARSER["parser<br/>Command-line Parsing"]
        TIMER["timer_t<br/>Performance Timing"]
        COMPARE["compare_t<br/>Numerical Comparison"]
        FILL["fill_t<br/>Data Generation"]
    end
    
    subgraph "Validation Flow"
        REF["compute_ref()<br/>Reference Computation"]
        COMP["Compare Output<br/>vs Reference"]
        REPORT["parse_result()<br/>Report Status"]
    end
    
    MAIN --> DISPATCH
    DISPATCH --> MATMUL_DRV
    DISPATCH --> CONV_DRV
    DISPATCH --> BNORM_DRV
    DISPATCH --> OTHER_DRV
    
    MATMUL_DRV --> INIT_PRIM
    CONV_DRV --> INIT_PRIM
    
    INIT_PRIM --> EXEC
    EXEC --> CHECK
    EXEC --> PERF
    
    CHECK --> REF
    REF --> COMP
    COMP --> REPORT
    
    INIT_PRIM -.uses.-> PRB
    INIT_PRIM -.uses.-> ATTR
    EXEC -.uses.-> ARGS
    REPORT -.updates.-> RES
    PERF -.uses.-> TIMER
    COMP -.uses.-> COMPARE
    REF -.uses.-> FILL
    
    MATMUL_DRV -.uses.-> PARSER
```

**Sources:** [tests/benchdnn/benchdnn.cpp:82-134](), [tests/benchdnn/dnnl_common.hpp:99-559](), [tests/benchdnn/dnn_types.hpp:38-550]()

## benchdnn Core Framework

The core framework provides primitive-agnostic testing functionality implemented in [tests/benchdnn/dnnl_common.cpp]() and [tests/benchdnn/dnnl_common.hpp]().

### Primitive Lifecycle Management

```mermaid
graph LR
    subgraph "init_prim() Flow"
        START["Start"]
        CREATE_PD["create_primitive()<br/>Create Descriptor"]
        FETCH["fetch_impl()<br/>Check skip-impl"]
        CACHE_CHK["check_caches()<br/>Validate Caching"]
        END["Return primw"]
    end
    
    subgraph "Primitive Creation"
        INIT_PD_FUNC["init_pd_func()<br/>Driver-specific"]
        CHECK_STATUS["check_dnnl_status()<br/>Handle Errors"]
        CREATE_PRIM["dnnl_primitive_create()"]
    end
    
    subgraph "Caching Validation"
        PD_CACHE["check_pd_cache()<br/>PD in cache?"]
        PRIM_CACHE["check_primitive_cache()<br/>Primitive in cache?"]
        PERSIST["test_persistent_cache_api()<br/>Blob serialization"]
    end
    
    START --> CREATE_PD
    CREATE_PD --> INIT_PD_FUNC
    INIT_PD_FUNC --> CHECK_STATUS
    CHECK_STATUS --> FETCH
    FETCH --> CREATE_PRIM
    CREATE_PRIM --> CACHE_CHK
    CACHE_CHK --> PD_CACHE
    PD_CACHE --> PRIM_CACHE
    PRIM_CACHE --> PERSIST
    PERSIST --> END
```

**Key functions:**
- `init_prim()` [tests/benchdnn/dnnl_common.hpp:499-560](): Template function that creates primitives with full validation.
- `create_primitive()` [tests/benchdnn/dnnl_common.hpp:413-471](): Internal helper for primitive creation.
- `check_pd_cache()` [tests/benchdnn/dnnl_common.cpp:132-153](): Verifies primitive descriptor is fetched from cache when expected.
- `check_primitive_cache()` [tests/benchdnn/dnnl_common.cpp:155-170](): Verifies primitive is fetched from cache when expected.
- `get_cache_blob()` [tests/benchdnn/dnnl_common.cpp:193-201](): Retrieves binary blob for persistent cache testing.

**Sources:** [tests/benchdnn/dnnl_common.hpp:412-573](), [tests/benchdnn/dnnl_common.cpp:132-201]()

### Execution Infrastructure

The execution system manages memory arguments and provides synchronous/asynchronous execution support.

| Component | Type | Purpose |
|-----------|------|---------|
| `args_t` | Class | Container for execution arguments (memory + arg IDs) [tests/benchdnn/dnnl_common.hpp:169-188]() |
| `dnn_mem_map_t` | Type | Map from arg ID to `dnn_mem_t` (owns memory) |
| `execute_and_wait()` | Function | Execute primitive and wait for completion [tests/benchdnn/dnnl_common.cpp:536-582]() |
| `measure_perf()` | Function | Benchmark primitive with timing [tests/benchdnn/dnnl_common.cpp:758-815]() |

**args_t Construction:**
```mermaid
graph TD
    MEMMAP["dnn_mem_map_t<br/>Owner of memories"]
    ARGS["args_t<br/>Pointers to memories"]
    INPLACE["Handle Inplace<br/>DST→SRC, DIFF_SRC→DIFF_DST"]
    EXEC["execute_and_wait()"]
    
    MEMMAP --> ARGS
    ARGS --> INPLACE
    INPLACE --> EXEC
```

**Execution modes:**
1. **Direct mode:** Standard CPU/GPU execution via `dnnl_primitive_execute()`.
2. **Graph mode:** SYCL graph execution for specific runtimes [tests/benchdnn/dnnl_common.cpp:490-534]().

**Sources:** [tests/benchdnn/dnnl_common.hpp:169-188](), [tests/benchdnn/dnnl_common.cpp:365-582]()

### Correctness Validation Flow

The `check_correctness()` template function orchestrates validation:

```mermaid
graph TD
    START["check_correctness()"]
    
    subgraph "Pre-checks"
        ZEROPAD["check_zero_padding()<br/>Verify padding zeroed"]
        OVERWRITE["check_buffer_overwrite()<br/>Verify boundaries"]
    end
    
    subgraph "Reference Computation"
        COMPUTE["compute_ref(prb, ref_args)<br/>Driver-specific reference"]
        PRIM_REF["Optional: prim_ref<br/>CPU primitive for GPU"]
    end
    
    subgraph "Per-kind Validation"
        SETUP_CMP["setup_cmp_func()<br/>Configure thresholds"]
        CMP_CREATE["compare_t::compare()"]
        UPDATE_RES["Update res_t state"]
    end
    
    START --> ZEROPAD
    ZEROPAD --> OVERWRITE
    OVERWRITE --> COMPUTE
    COMPUTE --> PRIM_REF
    PRIM_REF --> SETUP_CMP
    SETUP_CMP --> CMP_CREATE
    CMP_CREATE --> UPDATE_RES
```

**Key validation steps:**
1. Check zero padding: `check_zero_padding()` [tests/benchdnn/dnnl_memory.cpp:469-507]().
2. Check buffer overwrite: `check_buffer_overwrite()` [tests/benchdnn/dnnl_memory.cpp:509-555]().
3. Compute reference: Driver-specific `compute_ref()` (e.g., [tests/benchdnn/matmul/ref_matmul.cpp:33-283]()).
4. Configure comparison: Driver-specific `setup_cmp()` function.
5. Compare outputs: `compare_t::compare()` [tests/benchdnn/utils/compare.cpp]().

**Sources:** [tests/benchdnn/dnnl_common.hpp:619-672](), [tests/benchdnn/dnnl_common.cpp:568-806]()

## Type System and Problem Descriptors

### Attribute System (attr_t)

The `attr_t` class [tests/benchdnn/dnn_types.hpp:63-550]() encapsulates all primitive attributes:

| Attribute Type | Class | Description |
|----------------|-------|-------------|
| Scales | `arg_scales_t` | Per-argument scaling policies (COMMON, PER_OC, MX, DYNAMIC_FP) [tests/benchdnn/dnn_types.hpp:215-260]() |
| Zero Points | `zero_points_t` | Integer quantization offsets [tests/benchdnn/dnn_types.hpp:95-170]() |
| Post-ops | `post_ops_t` | Fusion operations (sum, eltwise, binary, etc.) [tests/benchdnn/dnn_types.hpp:330-480]() |
| Rounding Mode | `rounding_mode_t` | Environment or stochastic rounding [tests/benchdnn/dnn_types.hpp:482-510]() |

**Scales Example:**
```mermaid
graph LR
    ENTRY["arg_scales_t::entry_t"]
    POLICY["policy_t<br/>COMMON, PER_OC,<br/>MX, DYNAMIC_FP"]
    SCALE["float scale"]
    DT["dnnl_data_type_t dt<br/>f32, f16, bf16, e8m0"]
    GROUPS["std::vector groups<br/>Grouping dimensions"]
    
    ENTRY --> POLICY
    ENTRY --> SCALE
    ENTRY --> DT
    ENTRY --> GROUPS
```

**Sources:** [tests/benchdnn/dnn_types.hpp:63-550](), [tests/benchdnn/dnn_types.cpp:135-210](), [tests/benchdnn/doc/knobs_attr.md]()

### Result Tracking (res_t)

The `res_t` structure tracks test case execution state.

**State values:** [tests/benchdnn/common.cpp:37-55]()
- `PASSED`: Test completed successfully.
- `FAILED`: Correctness validation failed.
- `SKIPPED`: Test skipped (unsupported configuration).
- `UNIMPLEMENTED`: Primitive not implemented.
- `INVALID_ARGUMENTS`: Invalid primitive descriptor.

**Result parsing:** `parse_result()` [tests/benchdnn/common.cpp:81-186]() updates global statistics and prints formatted output.

**Sources:** [tests/benchdnn/common.cpp:37-186]()

## Primitive Driver Architecture

Each primitive has a dedicated driver that implements primitive-specific testing logic. For details, see [benchdnn Primitive Drivers](#6.2).

### Driver Structure

```mermaid
graph TD
    subgraph "Driver Components"
        BENCH["bench(argc, argv)<br/>Entry point"]
        SETTINGS["settings_t<br/>Configuration states"]
        PRB["prb_t<br/>Problem descriptor"]
    end
    
    subgraph "Core Functions"
        INIT_PD["init_pd(init_pd_args_t)<br/>Create descriptor"]
        COMPUTE_REF["compute_ref(prb, ref_args)<br/>Reference computation"]
        SETUP_CMP["setup_cmp(cmp, prb, kind)<br/>Comparison setup"]
    end
    
    BENCH --> SETTINGS
    SETTINGS --> PRB
    PRB --> INIT_PD
    INIT_PD --> COMPUTE_REF
    COMPUTE_REF --> SETUP_CMP
```

**Key driver responsibilities:**
1. **Parsing:** Convert command-line options to `prb_t` problem descriptor.
2. **Primitive creation:** Implement `init_pd()` to create primitive descriptor (e.g., [tests/benchdnn/matmul/matmul.cpp:170-220]()).
3. **Data generation:** Implement filling strategies (e.g., `fill_data_fwd` in [tests/benchdnn/softmax/softmax.cpp:101-185]()).
4. **Reference computation:** Implement `compute_ref()` for correctness baseline.

**Sources:** [tests/benchdnn/dnnl_common.hpp:746-826](), [tests/benchdnn/matmul/matmul.cpp:170-220](), [tests/benchdnn/softmax/softmax.cpp:101-185]()

## Performance Measurement Infrastructure

### Timer System

The `timer_t` class [tests/benchdnn/utils/timer.hpp:47-90]() provides high-precision performance measurement.

**Timer usage pattern:**
```cpp
timer_t &t = res->timer_map.perf_timer();
t.start();
execute_primitive(...);
t.stamp();
```

**Sources:** [tests/benchdnn/utils/timer.hpp:19-102](), [tests/benchdnn/utils/timer.cpp:1-97]()

### Performance Benchmarking

The `measure_perf()` function [tests/benchdnn/dnnl_common.cpp:758-815]() implements adaptive performance measurement, handling synchronous and asynchronous runtimes. For details, see [benchdnn Core Framework](#6.1).

**Sources:** [tests/benchdnn/dnnl_common.cpp:758-815]()

## Command-Line Interface and Parsing

### Parser Architecture

The parser system [tests/benchdnn/utils/parser.cpp]() converts command-line strings into test configurations.

**Key parsing functions:**
- `parse_bench_settings()` [tests/benchdnn/utils/parser.cpp:583-881](): Parse global options.
- `parse_attr_post_ops_func()` [tests/benchdnn/utils/parser.cpp:173-380](): Parse post-ops string.
- `stoll_safe()` / `stof_safe()` [tests/benchdnn/utils/parser.cpp:88-124](): Safe numeric parsing.

**Sources:** [tests/benchdnn/utils/parser.cpp:28-881](), [tests/benchdnn/utils/parser.hpp:36-274]()

## Engine and Runtime Management

### Engine Selection

Engines are selected via `--engine=KIND[:INDEX]`.

**Engine utilities:**
- `is_cpu()`, `is_gpu()` [tests/benchdnn/dnnl_common.cpp:62-68](): Check engine kind.
- `is_async()` [tests/benchdnn/dnnl_common.cpp:70-80](): Check if runtime is asynchronous.
- `is_nvidia_gpu()`, `is_amd_gpu()` [tests/benchdnn/dnnl_common.cpp:98-122](): Vendor detection.

**Sources:** [tests/benchdnn/dnnl_common.cpp:59-165](), [tests/benchdnn/dnnl_common.hpp:99-151]()

## Memory Management and Validation

### Zero Padding Validation

Zero padding verification ensures proper memory handling [tests/benchdnn/dnnl_memory.cpp:469-507]().

### Buffer Overwrite Detection

For GPU testing, buffer overwrite detection guards against out-of-bounds writes [tests/benchdnn/dnnl_memory.cpp:509-555]().

**Sources:** [tests/benchdnn/dnnl_memory.cpp:469-555]()

## Child Pages

- [benchdnn Core Framework](#6.1) — benchdnn architecture, attribute system, and caching validation.
- [benchdnn Primitive Drivers](#6.2) — Primitive-specific logic, data filling, and reference implementations.
- [Graph Testing Infrastructure](#6.3) — Graph driver, JSON deserialization, and reference partition execution.

---

