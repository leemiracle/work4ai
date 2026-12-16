<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · page 1 ByteIR Overview · fetched 2026-11-17 -->

# ByteIR Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/README.md](compiler/README.md)
- [compiler/cmake/CMakeLists.txt](compiler/cmake/CMakeLists.txt)
- [compiler/cmake/mhlo.cmake](compiler/cmake/mhlo.cmake)
- [compiler/include/byteir-c/Dialects.h](compiler/include/byteir-c/Dialects.h)
- [compiler/include/byteir/Dialect/SCF/Util/Util.h](compiler/include/byteir/Dialect/SCF/Util/Util.h)
- [compiler/include/byteir/Utils/OpInterfaceUtils.h](compiler/include/byteir/Utils/OpInterfaceUtils.h)
- [compiler/lib/CAPI/Dialects.cpp](compiler/lib/CAPI/Dialects.cpp)
- [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp](compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp)
- [compiler/lib/Utils/OpInterfaceUtils.cpp](compiler/lib/Utils/OpInterfaceUtils.cpp)
- [compiler/python/CMakeLists.txt](compiler/python/CMakeLists.txt)
- [compiler/python/byteir/__init__.py](compiler/python/byteir/__init__.py)
- [compiler/python/byteir/_mlir_libs/_site_initialize_0.py](compiler/python/byteir/_mlir_libs/_site_initialize_0.py)
- [compiler/python/byteir/compile.py](compiler/python/byteir/compile.py)
- [compiler/python/byteir/dialects/cat/ir_processor.py](compiler/python/byteir/dialects/cat/ir_processor.py)
- [compiler/python/byteir/tools/compiler.py](compiler/python/byteir/tools/compiler.py)
- [compiler/python/byteir/utils.py](compiler/python/byteir/utils.py)
- [compiler/python/setup.py](compiler/python/setup.py)
- [compiler/tools/byteir-opt/CMakeLists.txt](compiler/tools/byteir-opt/CMakeLists.txt)
- [compiler/tools/byteir-opt/byteir-opt.cpp](compiler/tools/byteir-opt/byteir-opt.cpp)
- [frontends/torch-frontend/torch-frontend/include/torch-frontend/Dialect/Torch/Transforms/DecomposeOnTorch.h](frontends/torch-frontend/torch-frontend/include/torch-frontend/Dialect/Torch/Transforms/DecomposeOnTorch.h)
- [frontends/torch-frontend/torch-frontend/include/torch-frontend/Utils/CustomCallUtil.h](frontends/torch-frontend/torch-frontend/include/torch-frontend/Utils/CustomCallUtil.h)
- [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp](frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp)
- [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToStablehloExt.cpp](frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToStablehloExt.cpp)
- [frontends/torch-frontend/torch-frontend/lib/Dialect/Torch/Transforms/DecomposeOnTorch.cpp](frontends/torch-frontend/torch-frontend/lib/Dialect/Torch/Transforms/DecomposeOnTorch.cpp)
- [frontends/torch-frontend/torch-frontend/lib/Pipelines/Pipelines.cpp](frontends/torch-frontend/torch-frontend/lib/Pipelines/Pipelines.cpp)
- [frontends/torch-frontend/torch-frontend/python/test/pytest.ini](frontends/torch-frontend/torch-frontend/python/test/pytest.ini)
- [frontends/torch-frontend/torch-frontend/python/test/test_torchscript/test_byteir_customcall_ops.py](frontends/torch-frontend/torch-frontend/python/test/test_torchscript/test_byteir_customcall_ops.py)
- [frontends/torch-frontend/torch-frontend/python/test/test_torchscript/test_ops.py](frontends/torch-frontend/torch-frontend/python/test/test_torchscript/test_ops.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py)
- [frontends/torch-frontend/torch-frontend/python/version.txt](frontends/torch-frontend/torch-frontend/python/version.txt)
- [frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToCustomCall.mlir](frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToCustomCall.mlir)
- [frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToStablehloExt.mlir](frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToStablehloExt.mlir)
- [runtime/README.md](runtime/README.md)
- [runtime/cmake/brt_ir.cmake](runtime/cmake/brt_ir.cmake)
- [runtime/python/brt/backend.py](runtime/python/brt/backend.py)
- [tests/numerical_test/execute.py](tests/numerical_test/execute.py)
- [tests/numerical_test/main.py](tests/numerical_test/main.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to ByteIR, an MLIR-based machine learning compiler infrastructure. ByteIR enables compilation of ML models from multiple frameworks (PyTorch, TensorFlow, ONNX) to optimized code for CPU and GPU targets, with a unified runtime system.

For detailed information about specific subsystems:
- Frontend compilation details: See [Frontend Compilers](#3)
- Core compiler architecture and passes: See [Compiler Architecture](#4)
- Runtime execution: See [Runtime Execution](#5)
- Installation and building: See [Getting Started](#2)

---

## System Architecture

ByteIR implements a multi-tier compilation system consisting of four main layers: frontend compilers, compiler core, backend code generators, and runtime execution.

**System Components Diagram**

```mermaid
graph TB
    subgraph Frontend["Frontend Layer"]
        PyTorch["PyTorch Models<br/>torch.nn.Module"]
        TF["TensorFlow Models"]
        ONNX["ONNX Models"]
    end
    
    subgraph FrontendCompilers["Frontend Compilers"]
        TorchFrontend["torch_frontend.compile<br/>→ StableHLO"]
        TFFrontend["tf_mlir_ext<br/>→ MHLO"]
        ONNXFrontend["onnx-mlir<br/>→ StableHLO"]
    end
    
    subgraph CompilerCore["Compiler Core"]
        MHLO["MHLO/StableHLO Dialect<br/>Optimization Passes"]
        Cat["Cat Dialect<br/>Fused Operations"]
        Byre["Byre Dialect<br/>Runtime IR"]
    end
    
    subgraph Backends["Backend Targets"]
        CUDA["CUDA Backend<br/>byteir.translate_to_ptx"]
        CPU["CPU Backend<br/>byteir.translate_to_llvmbc"]
    end
    
    subgraph Runtime["Runtime Execution"]
        BRT["brt.Session<br/>BRTBackend"]
    end
    
    PyTorch --> TorchFrontend
    TF --> TFFrontend
    ONNX --> ONNXFrontend
    
    TorchFrontend --> MHLO
    TFFrontend --> MHLO
    ONNXFrontend --> MHLO
    
    MHLO --> Cat
    Cat --> Byre
    
    Byre --> CUDA
    Byre --> CPU
    
    CUDA --> BRT
    CPU --> BRT
```

**Sources:** [compiler/python/byteir/compile.py:1-562](), [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:1-399](), [runtime/python/brt/backend.py:1-170]()

---

## Frontend Layer

ByteIR provides three frontend compilers that convert models from different ML frameworks into MLIR-based intermediate representations.

### Frontend Compilation Paths

| Framework | Entry Point | Output Dialect | Key Features |
|-----------|-------------|----------------|--------------|
| PyTorch | `torch_frontend.compile()` | StableHLO | TorchScript, Dynamo, FX graph processing |
| ONNX | onnx-mlir conversion | StableHLO + CustomCall | Pattern-based rewrites |
| TensorFlow | `tf_mlir_ext` | MHLO | Dynamic shape handling |

**Frontend API and Conversion Pipeline**

```mermaid
graph LR
    subgraph PyTorchPath["PyTorch Compilation"]
        PTModel["torch.nn.Module"]
        PTCompile["torch_frontend.compile<br/>output_type='stablehlo'"]
        PTBackendOps["backend_legal_ops<br/>GENERIC_CUSTOM_OPS"]
        PTStableHLO["StableHLO MLIR"]
        
        PTModel --> PTCompile
        PTBackendOps -.-> PTCompile
        PTCompile --> PTStableHLO
    end
    
    subgraph ByteIRCompile["ByteIR Compilation"]
        ByteIRAPI["byteir.compile<br/>target='cuda'/'cpu'"]
        ByteIRPasses["hlo-graph-opt<br/>hlo-fusion-opt<br/>byre-opt"]
        ByteIROutput["ByRE MLIR<br/>.mlir/.mlirbc"]
        
        PTStableHLO --> ByteIRAPI
        ByteIRAPI --> ByteIRPasses
        ByteIRPasses --> ByteIROutput
    end
    
    subgraph Runtime["Runtime Execution"]
        BRTBackend["BRTBackend<br/>device='cuda'/'cpu'"]
        BRTSession["brt.Session"]
        
        ByteIROutput --> BRTBackend
        BRTBackend --> BRTSession
    end
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:148-274](), [compiler/python/byteir/compile.py:83-490](), [runtime/python/brt/backend.py:8-77]()

### Custom Operations

ByteIR frontends convert framework-specific operations to `stablehlo.custom_call` operations with standardized names. This provides a contract between frontends and the compiler.

**Custom Call Mapping**

```mermaid
graph LR
    subgraph TorchOps["PyTorch Operations"]
        AtenSoftmax["aten._softmax<br/>aten.softmax.int"]
        AtenLayerNorm["aten.native_layer_norm<br/>aten.layer_norm"]
        AtenGelu["aten.gelu"]
        AtenTopK["aten.topk"]
    end
    
    subgraph CustomCalls["StableHLO CustomCall"]
        ByteIRSoftmax["stablehlo.custom_call<br/>@byteir.softmax"]
        ByteIRLayerNorm["stablehlo.custom_call<br/>@byteir.layer_norm"]
        ByteIRGelu["stablehlo.custom_call<br/>@byteir.gelu"]
        ByteIRTopK["stablehlo.custom_call<br/>@byteir.top_k"]
    end
    
    AtenSoftmax --> ByteIRSoftmax
    AtenLayerNorm --> ByteIRLayerNorm
    AtenGelu --> ByteIRGelu
    AtenTopK --> ByteIRTopK
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:18-82](), [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:84-396](), [frontends/torch-frontend/torch-frontend/include/torch-frontend/Utils/CustomCallUtil.h:1-127]()

---

## Compiler Core

The compiler core implements a progressive lowering strategy through multiple MLIR dialects, transforming high-level operations into runtime-executable forms.

### Dialect Hierarchy

**Compilation Dialect Flow**

```mermaid
graph TB
    Input["Input: StableHLO/MHLO"]
    
    subgraph HighLevel["High-Level Optimization"]
        HloGraphOpt["hlo-graph-opt<br/>Canonicalization"]
        HloFusionOpt["hlo-fusion-opt<br/>Element/Reduction Fusion"]
    end
    
    subgraph Specialized["Specialized Dialects"]
        CatDialect["Cat Dialect<br/>cat.gemm_rrr<br/>cat.softmax<br/>cat.layernorm"]
        LinalgDialect["Linalg Dialect<br/>Generic Operations"]
    end
    
    subgraph Lowering["Tensor → MemRef"]
        LinalgTensorOpt["linalg-tensor-opt<br/>Tiling, Vectorization"]
        Bufferize["byteir-bufferize-opt"]
        LinalgMemrefOpt["linalg-memref-opt"]
    end
    
    subgraph Backend["Backend-Specific"]
        GpuOpt["gpu-opt<br/>Kernel Configuration"]
        HostOpt["host-opt<br/>CPU Functions"]
    end
    
    subgraph RuntimeDialect["Runtime Dialect"]
        ByreTensorOpt["byre-tensor-opt<br/>Device Clustering"]
        ByreHost["byre-host<br/>Entry Points"]
        ByreOpt["byre-opt<br/>Serialization"]
    end
    
    Input --> HloGraphOpt
    HloGraphOpt --> HloFusionOpt
    HloFusionOpt --> CatDialect
    HloFusionOpt --> LinalgDialect
    
    CatDialect --> LinalgTensorOpt
    LinalgDialect --> LinalgTensorOpt
    
    LinalgTensorOpt --> Bufferize
    Bufferize --> LinalgMemrefOpt
    
    LinalgMemrefOpt --> GpuOpt
    LinalgMemrefOpt --> HostOpt
    
    GpuOpt --> ByreTensorOpt
    HostOpt --> ByreTensorOpt
    
    ByreTensorOpt --> ByreHost
    ByreHost --> ByreOpt
```

**Sources:** [compiler/python/byteir/compile.py:83-173](), [compiler/python/byteir/compile.py:405-489]()

### Core Dialects

| Dialect | Purpose | Key Operations |
|---------|---------|----------------|
| **MHLO** | Primary IR, HLO operations | `mhlo.dot`, `mhlo.convolution`, `mhlo.reduce` |
| **Cat** | Fused specialized operations | `cat.gemm_rrr`, `cat.bmm_rcr`, `cat.softmax`, `cat.layernorm` |
| **Byre** | Runtime IR, serializable format | `byre.compute`, `byre.copy`, entry point annotations |
| **Ace** | MHLO supplement operations | Additional compute operations |
| **Ccl** | Distributed communication | `ccl.all_reduce`, `ccl.all_gather` |

**Sources:** [compiler/README.md:102-135](), [compiler/lib/CAPI/Dialects.cpp:1-54]()

---

## Compilation Pipelines

ByteIR provides target-specific compilation pipelines that orchestrate passes for different backend targets.

### Main Compilation Targets

**Target-Specific Compilation**

```mermaid
graph TB
    InputMLIR["Input MHLO/StableHLO"]
    
    subgraph CUDAPath["CUDA Target"]
        CUDAGraphOpt["hlo-graph-opt<br/>target=cuda"]
        CUDAFusion["hlo-fusion-opt"]
        CUDALinalg["linalg-tensor-opt"]
        CUDAByre["byre-tensor-opt<br/>enable-tf32"]
        CUDABufferize["byteir-bufferize-opt"]
        CUDAGpu["gpu-opt<br/>device-file-name=*.ptx"]
        CUDANvvm["nvvm-codegen<br/>gpu-arch=sm_XX"]
        CUDAPtx["PTX File<br/>byteir.translate_to_ptx"]
    end
    
    subgraph CPUPath["CPU Target"]
        CPUGraphOpt["hlo-graph-opt<br/>target=cpu"]
        CPUFusion["hlo-fusion-opt"]
        CPULinalg["linalg-tensor-opt<br/>arch=x86_64"]
        CPUByre["byre-tensor-opt"]
        CPUBufferize["byteir-bufferize-opt"]
        CPUHost["host-opt<br/>file-name=*.ll.bc"]
        CPULlvm["to-llvm"]
        CPUBitcode["LLVM Bitcode<br/>byteir.translate_to_llvmbc"]
    end
    
    subgraph Common["Common Final Steps"]
        ByreHost["byre-host"]
        ByreOptFinal["byre-opt"]
        OutputMLIR["Output .mlir/.mlirbc<br/>byteir.serialize_byre"]
    end
    
    InputMLIR --> CUDAGraphOpt
    InputMLIR --> CPUGraphOpt
    
    CUDAGraphOpt --> CUDAFusion
    CUDAFusion --> CUDALinalg
    CUDALinalg --> CUDAByre
    CUDAByre --> CUDABufferize
    CUDABufferize --> CUDAGpu
    CUDAGpu --> CUDANvvm
    CUDANvvm --> CUDAPtx
    CUDAPtx --> ByreHost
    
    CPUGraphOpt --> CPUFusion
    CPUFusion --> CPULinalg
    CPULinalg --> CPUByre
    CPUByre --> CPUBufferize
    CPUBufferize --> CPUHost
    CPUHost --> CPULlvm
    CPULlvm --> CPUBitcode
    CPUBitcode --> ByreHost
    
    ByreHost --> ByreOptFinal
    ByreOptFinal --> OutputMLIR
```

**Sources:** [compiler/python/byteir/compile.py:83-173](), [compiler/python/byteir/compile.py:405-489]()

### Advanced Compilation Targets

ByteIR supports integration with external kernel generators:

| Target | Description | Key Components |
|--------|-------------|----------------|
| `cuda` | Standard CUDA path | PTX generation via NVVM |
| `cuda_with_ait` | AITemplate integration | `IRProcessor.ait_opt_pass`, generates `.so` libraries |
| `cuda_with_triton` | Triton kernel integration | `IRProcessor.triton_opt_pass`, generates `.ptx` files |
| `cpu` | CPU target | LLVM bitcode generation |

**Sources:** [compiler/python/byteir/compile.py:175-288](), [compiler/python/byteir/compile.py:290-402](), [compiler/python/byteir/dialects/cat/ir_processor.py:1-285]()

---

## Runtime System

The ByteIR Runtime (BRT) manages execution of compiled models through a session-based interface.

### Runtime Architecture

**BRT Execution Flow**

```mermaid
graph TB
    subgraph Input["Compiled Artifacts"]
        ByreMLIR["ByRE MLIR<br/>func with byre.entry_point"]
        PTXFile["PTX Files / LLVM BC<br/>Device Kernels"]
        AITLib["AIT .so Libraries<br/>Optional"]
    end
    
    subgraph SessionMgmt["Session Management"]
        BRTBackend["BRTBackend<br/>__init__(byre_file, device)"]
        BRTSession["brt.Session<br/>device='CUDA'/'CPU'"]
        LoadModule["session.load(mlir_file)"]
    end
    
    subgraph Execution["Execution"]
        RequestCtx["Request Context<br/>I/O Binding"]
        Allocator["Memory Allocator<br/>torch.cuda caching"]
        Run["session.run(entry_func, inputs)"]
    end
    
    subgraph Kernels["Kernel Dispatch"]
        CustomCall["Custom Call Dispatcher<br/>byteir.* operations"]
        PTXExec["PTX Executor<br/>CUDA Kernels"]
        CPUExec["CPU Executor<br/>LLVM JIT"]
        AITExec["AIT Executor<br/>dlopen .so"]
    end
    
    ByreMLIR --> BRTBackend
    PTXFile -.-> PTXExec
    AITLib -.-> AITExec
    
    BRTBackend --> BRTSession
    BRTSession --> LoadModule
    LoadModule --> RequestCtx
    RequestCtx --> Allocator
    RequestCtx --> Run
    
    Run --> CustomCall
    CustomCall --> PTXExec
    CustomCall --> CPUExec
    CustomCall --> AITExec
```

**Sources:** [runtime/python/brt/backend.py:8-77](), [runtime/README.md:1-67]()

### Session API

The `BRTBackend` class provides the primary interface for model execution:

```python
# Initialization
backend = BRTBackend(byre_file_path="model.mlir", device="cuda")

# Execution
outputs = backend.run(torch_inputs)

# Or with pre-allocated outputs
backend.run_with_outputs(torch_inputs, torch_outputs)

# Performance profiling
avg_time = backend.profile_with_outputs(torch_inputs, torch_outputs, 
                                        warmup=10, number=100)
```

**Key Methods:**

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__` | Initialize session | `byre_file_path`, `device` |
| `run` | Execute with automatic output allocation | `inputs` → `List[torch.Tensor]` |
| `run_with_outputs` | Execute with pre-allocated outputs | `inputs`, `outputs` |
| `profile_with_outputs` | Benchmark execution time | `inputs`, `outputs`, `warmup`, `number` |

**Sources:** [runtime/python/brt/backend.py:8-77]()

---

## Build System and Packaging

ByteIR uses CMake for building and Python setuptools for packaging.

### Build Components

**Build System Structure**

```mermaid
graph TB
    subgraph Sources["Source Code"]
        CompilerCpp["compiler/lib/*<br/>C++ Dialects & Passes"]
        CompilerPy["compiler/python/byteir/*<br/>Python API"]
        FrontendCpp["frontends/torch-frontend/lib/*<br/>PyTorch Integration"]
        RuntimeCpp["runtime/src/*<br/>BRT Implementation"]
    end
    
    subgraph CMakeBuild["CMake Build"]
        CMakeLists["compiler/cmake/CMakeLists.txt"]
        TableGen["mlir-tblgen<br/>Generate Ops, Passes"]
        CompilerLibs["Shared Libraries<br/>ByteIRMhloPasses.so<br/>MLIRByreDialect.so"]
        CAPI["CAPI Libraries<br/>ByteIRCAPI.so"]
        Tools["Tools<br/>byteir-opt<br/>byteir-translate"]
    end
    
    subgraph PythonPkg["Python Packaging"]
        SetupPy["setup.py"]
        ByteIRPython["byteir Package<br/>__init__.py<br/>compile.py<br/>dialects/*"]
        PyExt["Python Extensions<br/>_byteir.*.so"]
        Wheel["Distribution<br/>byteir-X.Y.Z.whl"]
    end
    
    subgraph RuntimeBuild["Runtime Build"]
        RuntimeCMake["runtime/cmake/CMakeLists.txt"]
        BRTLib["libbrt.so"]
        BRTPython["brt Python Bindings"]
        BRTWheel["brt-X.Y.Z.whl"]
    end
    
    CompilerCpp --> CMakeLists
    CMakeLists --> TableGen
    TableGen --> CompilerLibs
    CMakeLists --> CAPI
    CMakeLists --> Tools
    
    CompilerPy --> SetupPy
    CAPI --> PyExt
    PyExt --> ByteIRPython
    ByteIRPython --> Wheel
    
    RuntimeCpp --> RuntimeCMake
    RuntimeCMake --> BRTLib
    RuntimeCMake --> BRTPython
    BRTPython --> BRTWheel
```

**Sources:** [compiler/python/CMakeLists.txt:1-122](), [compiler/python/setup.py:1-112](), [runtime/README.md:1-67]()

### Distribution Packages

ByteIR produces three main distributable packages:

| Package | Contents | Installation |
|---------|----------|-------------|
| **byteir** | Compiler core, passes, dialects | `pip install byteir` |
| **torch_frontend** | PyTorch frontend integration | `pip install torch_frontend` |
| **brt** | ByteIR Runtime | `pip install brt` |

**Command-Line Tools:**

- **`byteir-opt`**: MLIR pass pipeline tool for testing and development
- **`python -m byteir.tools.compiler`**: Python-based compilation entry point

**Sources:** [compiler/README.md:83-101](), [compiler/tools/byteir-opt/byteir-opt.cpp:1-131](), [compiler/python/byteir/tools/compiler.py:1-46]()

---

## Key Configuration Points

### Compilation Options

The `byteir.compile` function accepts the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_file_path` | str | Path to input MLIR file |
| `output_file_path` | str | Path to output `.mlir` or `.mlirbc` |
| `entry_func` | str | Entry function name (default: `"main"`) |
| `target` | str | Target backend: `"cuda"`, `"cuda_with_ait"`, `"cpu"` |
| `gpu_arch` | str | GPU architecture: `"sm_70"`, `"sm_80"`, etc. or `"local"` |
| `enable_tf32` | bool | Enable TensorFloat-32 on Ampere+ GPUs |
| `verbose` | bool | Print detailed compilation logs |

**Sources:** [compiler/python/byteir/compile.py:491-562]()

### Frontend Compilation Options

The `torch_frontend.compile` function provides:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | torch.nn.Module | PyTorch model to compile |
| `example_inputs` | Sequence[Tensor] | Example inputs for tracing |
| `output_type` | str | `"raw"`, `"torch"`, `"stablehlo"` |
| `backend_legal_ops` | Sequence[str] | Operations to preserve as custom calls |
| `debug` | DebugType | Debug printing configuration |

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:148-274]()

---

## Testing Infrastructure

ByteIR includes comprehensive testing at multiple levels:

**Testing Layers**

```mermaid
graph TB
    subgraph UnitTests["Unit Tests"]
        FileCheck["FileCheck Tests<br/>*.mlir test files<br/>RUN: byteir-opt<br/>CHECK: patterns"]
        UnitTest["C++ Unit Tests<br/>compiler/test/*"]
    end
    
    subgraph NumericalTests["Numerical Tests"]
        MLIRTests["MLIR Numerical Tests<br/>tests/numerical_test/<br/>MLIRDataGenerator"]
        TorchTests["PyTorch Tests<br/>torch_frontend/test/"]
        Golden["Golden Outputs<br/>mhlo_tools.Interpreter<br/>ONNX Runtime"]
    end
    
    subgraph E2ETests["End-to-End Tests"]
        DynamoTests["TorchDynamo Tests<br/>byteir_compile_fx backend"]
        CompileRun["compile_and_run_mlir<br/>compile_and_run_torch"]
        Compare["torch.testing.assert_close"]
    end
    
    FileCheck --> UnitTest
    
    MLIRTests --> Golden
    TorchTests --> Golden
    
    Golden --> Compare
    DynamoTests --> Compare
    CompileRun --> Compare
```

**Sources:** [tests/numerical_test/execute.py:1-291](), [tests/numerical_test/main.py:1-155](), [frontends/torch-frontend/torch-frontend/python/test/test_torchscript/test_byteir_customcall_ops.py:1-366]()

### Running Tests

```bash
# Unit tests
cmake --build ./compiler/build --target check-byteir

# Numerical tests
python tests/numerical_test/main.py --target cuda --filter ".*"

# Frontend tests
pytest frontends/torch-frontend/torch-frontend/python/test/
```

**Sources:** [compiler/README.md:74-82](), [tests/numerical_test/main.py:85-155]()

---

## Dialect Registration

ByteIR dialects are registered in MLIR contexts through CAPI and Python bindings:

**Dialect Registration Flow**

```mermaid
graph LR
    subgraph CAPI["C API Layer"]
        DialectsCpp["byteir/CAPI/Dialects.cpp<br/>MLIR_DEFINE_CAPI_DIALECT_REGISTRATION"]
        RegisterCat["register_cat_dialect"]
        RegisterByre["register_byre_dialect"]
        RegisterCcl["register_ccl_dialect"]
    end
    
    subgraph PythonInit["Python Initialization"]
        SiteInit["_site_initialize_0.py<br/>context_init_hook"]
        MLIRContext["ir.Context()"]
    end
    
    subgraph Tools["Command-Line Tools"]
        ByteIROpt["byteir-opt<br/>registerAllDialects"]
    end
    
    DialectsCpp --> RegisterCat
    DialectsCpp --> RegisterByre
    DialectsCpp --> RegisterCcl
    
    RegisterCat --> SiteInit
    RegisterByre --> SiteInit
    RegisterCcl --> SiteInit
    
    SiteInit --> MLIRContext
    
    DialectsCpp --> ByteIROpt
```

**Sources:** [compiler/lib/CAPI/Dialects.cpp:1-54](), [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-18](), [compiler/tools/byteir-opt/byteir-opt.cpp:1-131]()

---

## Summary

ByteIR is a comprehensive MLIR-based ML compiler providing:

1. **Multi-framework frontend support** via `torch_frontend`, ONNX, and TensorFlow frontends
2. **Extensible dialect system** with MHLO, Cat, Byre, and CCL dialects  
3. **Target-specific optimization pipelines** for CUDA and CPU backends
4. **Unified runtime system** through BRT with session-based execution
5. **Flexible integration** via Python API (`byteir.compile`) and command-line tools (`byteir-opt`)

The compilation flow follows: **Frontend → MHLO/StableHLO → Cat/Linalg → Byre → PTX/LLVM → Runtime**.

**Sources:** [compiler/README.md:1-138](), [compiler/python/byteir/compile.py:1-562](), [runtime/README.md:1-67]()

---

