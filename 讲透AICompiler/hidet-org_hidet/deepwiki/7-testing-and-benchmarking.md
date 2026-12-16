<!-- source: DeepWiki mcp.deepwiki.com · repo hidet-org/hidet · page 7 Testing and Benchmarking · fetched 2026-11-17 -->

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/hidet/runtime/int_fastdiv.h](include/hidet/runtime/int_fastdiv.h)
- [python/hidet/graph/ops/linear.py](python/hidet/graph/ops/linear.py)
- [python/hidet/ir/primitives/cuda/fastintdiv.py](python/hidet/ir/primitives/cuda/fastintdiv.py)
- [python/hidet/ir/primitives/runtime.py](python/hidet/ir/primitives/runtime.py)
- [python/hidet/testing/torch_utils.py](python/hidet/testing/torch_utils.py)
- [python/hidet/transforms/convert_div_to_fastintdiv.py](python/hidet/transforms/convert_div_to_fastintdiv.py)
- [src/hidet/runtime/int_fastdiv.cpp](src/hidet/runtime/int_fastdiv.cpp)
- [tests/benchmarks/bench_dynamic.py](tests/benchmarks/bench_dynamic.py)
- [tests/benchmarks/bench_op.py](tests/benchmarks/bench_op.py)
- [tests/benchmarks/bench_op_torch_api.py](tests/benchmarks/bench_op_torch_api.py)
- [tests/benchmarks/bench_transformer.py](tests/benchmarks/bench_transformer.py)
- [tests/benchmarks/bench_vision.py](tests/benchmarks/bench_vision.py)
- [tests/benchmarks/run_configs.json](tests/benchmarks/run_configs.json)
- [tests/benchmarks/run_configs_full.json](tests/benchmarks/run_configs_full.json)
- [tests/frontends/torch/test_torch_dyn_shape.py](tests/frontends/torch/test_torch_dyn_shape.py)

</details>



This document covers Hidet's testing and benchmarking infrastructure, which provides comprehensive tools for validating correctness and measuring performance of compiled models and operators. The system supports both unit-level operator testing and end-to-end model benchmarking across multiple ML frameworks and hardware targets.

For information about the broader development infrastructure and CI/CD processes, see [CI/CD Pipeline](#7.3). For details about specific testing frameworks and utilities, see [Testing Framework](#7.1).

## Testing Infrastructure Overview

Hidet's testing system is built around a unified framework that supports correctness verification, performance measurement, and cross-framework compatibility testing. The core infrastructure provides abstractions for backend compilation, result verification, and benchmark execution.

```mermaid
graph TB
    subgraph "Testing Core"
        TU["torch_utils.py<br/>TestingUtilities"]
        CM["check_module()<br/>CorrectnessVerification"] 
        BE["Backend<br/>CompilationManager"]
        BM["bench_model()<br/>PerformanceMeasurement"]
    end
    
    subgraph "Test Types"
        UT["UnitTests<br/>OperatorLevel"]
        IT["IntegrationTests<br/>ModelLevel"] 
        PT["PerformanceTests<br/>BenchmarkSuite"]
        DT["DynamicTests<br/>ShapeVariation"]
    end
    
    subgraph "Target Frameworks"
        TF["TorchFrontend<br/>torch.compile"]
        OF["ONNXFrontend<br/>ModelImport"]
        HN["HidetNative<br/>DirectAPI"]
    end
    
    TU --> CM
    TU --> BE  
    TU --> BM
    
    CM --> UT
    BM --> PT
    BE --> IT
    BE --> DT
    
    UT --> TF
    IT --> TF
    PT --> TF
    DT --> TF
    
    IT --> OF
    PT --> HN
    
    style TU fill:#f9f9f9
    style CM fill:#e6f3ff  
    style BE fill:#fff2e6
    style BM fill:#e6ffe6
```

Sources: [python/hidet/testing/torch_utils.py:1-253]()

## Core Testing Components

### Backend Management

The `Backend` class provides a unified interface for configuring and managing different compilation backends during testing:

```mermaid
graph LR
    subgraph "Backend Configuration"
        BC["Backend<br/>Class"]
        BCfg["BackendConfig<br/>{backend,mode,dtype,cache}"]
        BINIT["init_hidet()<br/>HidetSetup"]
    end
    
    subgraph "Compilation Targets"
        HID["hidet<br/>HidetBackend"]
        EAG["eager<br/>PyTorchEager"]
        IND["inductor<br/>TorchInductor"]
        CUS["custom<br/>OtherBackends"]
    end
    
    subgraph "Runtime Configuration"
        TC["tensor_core<br/>EnableTensorCore"]
        SW["steal_weights<br/>WeightOptimization"]
        CS["compile_server<br/>RemoteCompilation"]
        CD["cache_dir<br/>CacheManagement"]
    end
    
    BC --> BCfg
    BCfg --> BINIT
    
    BC --> HID
    BC --> EAG
    BC --> IND  
    BC --> CUS
    
    BINIT --> TC
    BINIT --> SW
    BINIT --> CS
    BINIT --> CD
    
    style BC fill:#ffeeee
    style BINIT fill:#eeffee
```

Sources: [python/hidet/testing/torch_utils.py:121-160]()

### Correctness Verification

The `check_module` function performs comprehensive correctness validation by comparing outputs between eager PyTorch execution and compiled Hidet execution:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `torch.nn.Module` | The module to verify |
| `args` | `Sequence[torch.Tensor]` | Input arguments for the model |
| `device` | `str` | Target device ('cuda', 'cpu', 'hip') |
| `atol` | `float` | Absolute tolerance for numerical comparison |
| `rtol` | `float` | Relative tolerance for numerical comparison |
| `dynamic` | `bool` | Enable dynamic shape support |
| `dynamic_indices` | `Dict[int, List[int]]` | Axes to mark as dynamic per argument |

The verification process includes shape validation, dtype consistency checks, and numerical accuracy assessment with automatic precision handling for `bfloat16` data types.

Sources: [python/hidet/testing/torch_utils.py:32-118]()

### Performance Measurement

The benchmarking system provides multiple measurement functions optimized for different use cases:

```mermaid
graph TD
    subgraph "Benchmark Functions"
        BM["bench_model()<br/>StandardBenchmark"]
        BGM["bench_gen_model()<br/>GenerativeModels"]
        _BM["_bench_model()<br/>CoreImplementation"]
        _BGM["_bench_gen_model()<br/>GenerativeCore"]
    end
    
    subgraph "Measurement Process"
        WU["WarmupIterations<br/>SystemStabilization"]
        GC["GarbageCollection<br/>MemoryCleanup"]
        TM["TimeMapping<br/>CUDAEvents/time.time_ns"]
        CC["CorrectnessCheck<br/>OutputValidation"]
    end
    
    subgraph "Optimization Features"
        GCD["gc_disabled()<br/>PythonGCDisabled"]
        CE["CudaEvents<br/>PreciseTiming"]
        CS["CudaSync<br/>FullSynchronization"]
        MC["MemoryCache<br/>CacheClearing"]
    end
    
    BM --> _BM
    BGM --> _BGM
    
    _BM --> WU
    _BM --> GC
    _BM --> TM
    _BM --> CC
    
    WU --> GCD
    TM --> CE
    TM --> CS
    GC --> MC
    
    style BM fill:#e6f3ff
    style _BM fill:#fff2e6
    style GCD fill:#f0f8f0
```

Sources: [python/hidet/testing/torch_utils.py:163-244]()

## Benchmark Suite Architecture

### Configuration-Driven Benchmarking

The benchmark system uses JSON configuration files to define comprehensive test suites covering models, operators, and parameter variations:

```mermaid
graph TB
    subgraph "Configuration Structure"
        RC["run_configs.json<br/>BenchmarkDefinitions"]
        RCF["run_configs_full.json<br/>ExtendedSuite"]
    end
    
    subgraph "Benchmark Categories"
        MOD["Models<br/>EndToEndWorkloads"]
        OPS["Operators<br/>PrimitiveOperations"] 
        PAR["Parameters<br/>InputConfigurations"]
        DTY["DataTypes<br/>PrecisionVariants"]
    end
    
    subgraph "Model Types"
        TRANS["Transformers<br/>bert,llama,gemma"]
        VIS["Vision<br/>resnet,efficientnet,vit"]
        GEN["Generative<br/>CausalLM,MaskedLM"]
    end
    
    subgraph "Operator Types"  
        MAT["MatMul<br/>matmul_f16,batch_matmul"]
        CONV["Convolution<br/>conv2d,conv2d_gemm_f16"]
        ATT["Attention<br/>attn,attn_mask_add"]
        RED["Reduction<br/>reduce,sum"]
        LIN["Linear<br/>linear_static,linear_dynamic"]
    end
    
    RC --> MOD
    RC --> OPS
    RCF --> PAR
    RCF --> DTY
    
    MOD --> TRANS
    MOD --> VIS
    MOD --> GEN
    
    OPS --> MAT
    OPS --> CONV
    OPS --> ATT
    OPS --> RED
    OPS --> LIN
    
    style RC fill:#fff2e6
    style MOD fill:#e6f3ff
    style OPS fill:#f0f8f0
```

Sources: [tests/benchmarks/run_configs.json:1-1252](), [tests/benchmarks/run_configs_full.json:1-3072]()

### Benchmark Execution Pipeline

Each benchmark type follows a standardized execution pattern with specialized implementations for different workload characteristics:

| Benchmark Script | Purpose | Key Features |
|------------------|---------|--------------|
| `bench_transformer.py` | Transformer model benchmarking | Supports both causal and masked LM, generation benchmarks |
| `bench_vision.py` | Computer vision model benchmarking | TorchVision model integration, accuracy validation |
| `bench_op.py` | Operator-level benchmarking | Direct Hidet API usage, CUDA graph optimization |
| `bench_op_torch_api.py` | Torch API operator benchmarking | PyTorch frontend comparison testing |
| `bench_dynamic.py` | Dynamic shape benchmarking | Shape variation and recompilation testing |

Sources: [tests/benchmarks/bench_transformer.py:1-188](), [tests/benchmarks/bench_vision.py:1-67](), [tests/benchmarks/bench_op.py:1-201]()

## Advanced Testing Features

### Dynamic Shape Testing

The dynamic shape testing infrastructure validates Hidet's ability to handle variable input dimensions without recompilation:

```mermaid
graph LR
    subgraph "Dynamic Shape Pipeline"
        DST["DynamicShapeTest<br/>TestFramework"]
        MD["mark_dynamic()<br/>TorchDynamo"]
        NC["no_compilation()<br/>ValidationMode"]
    end
    
    subgraph "Test Phases"
        P1["Phase1<br/>InitialCompilation"]
        P2["Phase2<br/>ShapeVariation"]
        P3["Phase3<br/>NoRecompilation"]
    end
    
    subgraph "Validation Methods"
        MAN["Manual<br/>mark_dynamic()"]
        HEU["Heuristic<br/>AutomaticDetection"]
        VER["Verification<br/>OutputCorrectness"]
    end
    
    DST --> MD
    DST --> NC
    
    MD --> P1
    P1 --> P2
    P2 --> P3
    
    P1 --> MAN
    P2 --> HEU
    P3 --> VER
    
    style DST fill:#ffeeee
    style P2 fill:#eeffee
    style VER fill:#eeeeff
```

Sources: [tests/frontends/torch/test_torch_dyn_shape.py:1-103]()

### Performance Optimization Features

The testing infrastructure includes several optimizations to ensure accurate and reliable performance measurements:

- **Garbage Collection Control**: Uses `gc_disabled()` context manager to prevent Python GC interference during timing
- **CUDA Event Timing**: Leverages CUDA events for high-precision GPU timing measurements  
- **Memory Management**: Automatic cache clearing and workspace management
- **Warmup Iterations**: Configurable warmup phases to ensure stable performance baselines
- **TF32 Control**: Disables TF32 for accuracy testing, enables for performance testing

Sources: [python/hidet/testing/torch_utils.py:91-196]()

This comprehensive testing and benchmarking infrastructure ensures Hidet maintains both correctness and performance across its supported models, operators, and hardware targets while providing developers with robust tools for validation and optimization.

---

