<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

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
- [frontends/torch-frontend/torch-frontend/python/CMakeLists.txt](frontends/torch-frontend/torch-frontend/python/CMakeLists.txt)
- [frontends/torch-frontend/torch-frontend/python/setup.py](frontends/torch-frontend/torch-frontend/python/setup.py)
- [frontends/torch-frontend/torch-frontend/python/test/test_utils/test_jit_transforms.py](frontends/torch-frontend/torch-frontend/python/test/test_utils/test_jit_transforms.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/__init__.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/__init__.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/tools/compiler.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/tools/compiler.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/utils/__init__.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/utils/__init__.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/utils/jit_transforms.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/utils/jit_transforms.py)
- [runtime/README.md](runtime/README.md)
- [runtime/cmake/brt_ir.cmake](runtime/cmake/brt_ir.cmake)
- [runtime/python/brt/backend.py](runtime/python/brt/backend.py)
- [tests/numerical_test/execute.py](tests/numerical_test/execute.py)
- [tests/numerical_test/main.py](tests/numerical_test/main.py)

</details>



## Purpose and Scope

This document guides users through installing ByteIR and running a basic compilation workflow. It covers building the compiler, frontends, and runtime from source, then demonstrates compiling and executing a simple model. For architectural details, see [ByteIR Overview](#1). For detailed compilation pipeline information, see [Compilation Pipeline](#4.1). For frontend-specific usage, see [Frontend Compilers](#3).

---

## Prerequisites

ByteIR requires the following dependencies:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **C++ Compiler** | GCC ≥8.5 or Clang ≥7 | Compiling C++ code |
| **CMake** | ≥3.13.4 | Build system |
| **Python** | ≥3.6 | Python bindings and frontends |
| **Ninja** | Latest | Fast build tool (recommended) |
| **CUDA Toolkit** | 11.0+ (optional) | GPU backend support |
| **Python Packages** | numpy, pybind11 | Python bindings |

Sources: [compiler/README.md:5-8](), [compiler/cmake/CMakeLists.txt:2]()

---

## System Overview

The following diagram shows how the main components interact during a typical workflow:

```mermaid
graph TB
    subgraph "User Input"
        TORCH["PyTorch Model<br/>(torch.nn.Module)"]
        MLIR_IN["MLIR File<br/>(StableHLO/MHLO)"]
    end
    
    subgraph "Frontends"
        TF_COMPILE["torch_frontend.compile()"]
        BYTEIR_COMPILE["byteir.compile()"]
    end
    
    subgraph "Compiler Output"
        MLIR_OUT["*.mlir<br/>(ByRE IR)"]
        PTX["*.ptx<br/>(GPU Kernels)"]
        LLVMBC["*.ll.bc<br/>(CPU Kernels)"]
        AITSO["*.so<br/>(AIT Libraries)"]
    end
    
    subgraph "Runtime"
        BRT_SESSION["brt.Session"]
        BRT_BACKEND["BRTBackend.run()"]
    end
    
    TORCH --> TF_COMPILE
    MLIR_IN --> BYTEIR_COMPILE
    TF_COMPILE --> BYTEIR_COMPILE
    
    BYTEIR_COMPILE --> MLIR_OUT
    BYTEIR_COMPILE --> PTX
    BYTEIR_COMPILE --> LLVMBC
    BYTEIR_COMPILE --> AITSO
    
    MLIR_OUT --> BRT_SESSION
    PTX --> BRT_SESSION
    LLVMBC --> BRT_SESSION
    AITSO --> BRT_SESSION
    
    BRT_SESSION --> BRT_BACKEND
    
    style BYTEIR_COMPILE fill:#e1f5ff,stroke:#333,stroke-width:2px
    style BRT_SESSION fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Workflow Summary**: Users provide PyTorch models or MLIR files as input. Frontend compilers convert models to intermediate representations. The ByteIR compiler applies optimization passes and generates device-specific code. The ByteIR Runtime executes the compiled artifacts.

Sources: [compiler/python/byteir/compile.py:1-596](), [frontends/torch-frontend/torch-frontend/python/torch_frontend/__init__.py:1-10](), [runtime/python/brt/backend.py:1-145]()

---

## Installation

### Building LLVM/MLIR

ByteIR requires a specific LLVM commit. Build LLVM first:

```bash
cd /path_to_byteir
git submodule update --init external/llvm-project

cd external/llvm-project
cmake -H./llvm \
      -B./build \
      -GNinja \
      -DLLVM_ENABLE_PROJECTS=mlir \
      -DLLVM_TARGETS_TO_BUILD="X86;NVPTX" \
      -DCMAKE_BUILD_TYPE=Release \
      -DLLVM_ENABLE_ASSERTIONS=ON \
      -DLLVM_INSTALL_UTILS=ON \
      -DLLVM_CCACHE_BUILD=OFF \
      -DLLVM_ENABLE_TERMINFO=OFF \
      -DMLIR_ENABLE_BINDINGS_PYTHON=ON \
      -DCMAKE_INSTALL_PREFIX=$(pwd)/build/install

cmake --build ./build --target all --target install
```

**Key Options**:
- `LLVM_TARGETS_TO_BUILD`: Includes NVPTX for GPU support
- `MLIR_ENABLE_BINDINGS_PYTHON`: Required for Python APIs
- `CMAKE_INSTALL_PREFIX`: Installation directory

Sources: [compiler/README.md:13-37]()

### Building ByteIR Compiler

After building LLVM, compile ByteIR:

```bash
cd /path_to_byteir
git submodule update --init external/mlir-hlo

cmake -B./compiler/build \
      -H./compiler/cmake \
      -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DLLVM_INSTALL_PATH=$(pwd)/external/llvm-project/build/install \
      -DLLVM_EXTERNAL_LIT=$(which lit) \
      -DBYTEIR_ENABLE_BINDINGS_PYTHON=ON

cmake --build ./compiler/build --target check-byteir
```

**Build Targets**:
- `check-byteir`: Run compiler unit tests
- `byteir-python-pack`: Create Python wheel package

The build produces:
- `byteir-opt`: Command-line optimization tool at `compiler/build/bin/byteir-opt`
- Python packages at `compiler/build/python_packages/byteir/`

Sources: [compiler/README.md:40-78](), [compiler/cmake/CMakeLists.txt:1-173]()

### Building PyTorch Frontend

To compile PyTorch models, build the torch-frontend:

```bash
cd /path_to_byteir

# Build torch-frontend with Python bindings
cmake -B./frontends/torch-frontend/build \
      -H./frontends/torch-frontend \
      -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DLLVM_INSTALL_PATH=$(pwd)/external/llvm-project/build/install \
      -DTORCH_FRONTEND_ENABLE_JIT_IR_IMPORTER=ON

cmake --build ./frontends/torch-frontend/build

# Pack wheel
cmake --build ./frontends/torch-frontend/build --target torch_frontend_python_pack
```

The torch-frontend wheel is located at `frontends/torch-frontend/python/dist/torch-frontend-*.whl`.

Sources: [frontends/torch-frontend/torch-frontend/python/setup.py:1-131](), [frontends/torch-frontend/torch-frontend/python/CMakeLists.txt:1-109]()

### Building Runtime (BRT)

Build the ByteIR Runtime for model execution:

```bash
cd /path_to_byteir

git submodule update --init --recursive -f external/mlir-hlo external/cutlass

cmake -H./runtime/cmake \
      -B./runtime/build \
      -G Ninja \
      -DCMAKE_BUILD_TYPE=Release \
      -DLLVM_INSTALL_PATH=$(pwd)/external/llvm-project/build/install \
      -DCMAKE_INSTALL_PREFIX="$(pwd)/runtime/build/install" \
      -Dbrt_ENABLE_PYTHON_BINDINGS=ON \
      -Dbrt_USE_CUDA=ON

cmake --build ./runtime/build --target all --target install

# Pack wheel
cd runtime/python
python3 setup.py bdist_wheel
```

The BRT wheel is at `runtime/python/dist/brt-*.whl`.

Sources: [runtime/README.md:12-60]()

### Installing Python Packages

Install the built wheels:

```bash
pip install compiler/build/python/dist/byteir-*.whl
pip install frontends/torch-frontend/python/dist/torch-frontend-*.whl
pip install runtime/python/dist/brt-*.whl
```

---

## Quick Start Tutorial

### Key APIs and Tools

The following diagram maps user-facing APIs to their implementations:

```mermaid
graph TB
    subgraph "Command Line Tools"
        BYTEIR_OPT["byteir-opt"]
        COMPILER_PY["python -m byteir.tools.compiler"]
        TF_COMPILER["python -m torch_frontend.tools.compiler"]
    end
    
    subgraph "Python APIs"
        BYTEIR_COMPILE["byteir.compile()"]
        BYTEIR_COMPILE_STR["byteir.compile_from_string()"]
        TF_COMPILE["torch_frontend.compile()"]
        BRT_BACKEND["BRTBackend"]
    end
    
    subgraph "Core Implementation"
        COMPILE_PY["compile.py::compile()"]
        COMPILE_OPTIONS["CompileOptions"]
        BACKEND_REGISTRY["_backend_registry.py"]
        PM["PassManager"]
        SESSION["brt.Session"]
    end
    
    COMPILER_PY --> BYTEIR_COMPILE
    BYTEIR_COMPILE --> COMPILE_PY
    BYTEIR_COMPILE_STR --> COMPILE_PY
    
    TF_COMPILER --> TF_COMPILE
    
    COMPILE_PY --> COMPILE_OPTIONS
    COMPILE_PY --> BACKEND_REGISTRY
    COMPILE_OPTIONS --> PM
    
    BRT_BACKEND --> SESSION
    
    style BYTEIR_COMPILE fill:#e1f5ff,stroke:#333,stroke-width:2px
    style BRT_BACKEND fill:#e1ffe1,stroke:#333,stroke-width:2px
```

Sources: [compiler/python/byteir/compile.py:1-596](), [compiler/python/byteir/tools/compiler.py:1-46](), [frontends/torch-frontend/torch-frontend/python/torch_frontend/__init__.py:1-10](), [runtime/python/brt/backend.py:8-145]()

### Compiling MLIR Input

Compile an MLIR file containing MHLO or StableHLO operations:

**Using Command Line**:
```bash
python -m byteir.tools.compiler \
    input.mlir \
    -o output.mlir \
    --entry_func main \
    --target cuda \
    --gpu_arch sm_80
```

**Using Python API**:
```python
import byteir

byteir.compile(
    input_file_path="input.mlir",
    output_file_path="output.mlir",
    entry_func="main",
    target="cuda",
    gpu_arch="sm_80"
)
```

**Target Options**:
| Target | Description | Output Files |
|--------|-------------|--------------|
| `cuda` | Basic CUDA backend | `*.mlir`, `*.ptx` |
| `cuda_with_ait` | CUDA + AITemplate fusion | `*.mlir`, `*.ptx`, `*.so` |
| `cpu` | CPU backend | `*.mlir`, `*.ll.bc` |

**Compilation Parameters** (from `CompileOptions`):
- `entry_func`: Entry point function name (default: `"main"`)
- `gpu_arch`: GPU architecture (`"sm_70"`, `"sm_80"`, `"sm_90"`, or `"local"` for auto-detect)
- `verbose`: Print intermediate IR after each pass
- `enable_tf32`: Use TF32 precision for matrix operations (requires `sm_80+`)

Sources: [compiler/python/byteir/compile.py:17-49](), [compiler/python/byteir/tools/compiler.py:6-46]()

### Compiling PyTorch Models

Compile a PyTorch model to ByRE IR:

```python
import torch
import torch_frontend
import byteir

# Define a simple model
class SimpleModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.linear = torch.nn.Linear(10, 5)
    
    def forward(self, x):
        return self.linear(x)

model = SimpleModel()
inputs = [torch.randn(4, 10)]

# Step 1: Compile to StableHLO
stablehlo_module = torch_frontend.compile(
    model, 
    inputs, 
    output_type="stablehlo"
)

# Save StableHLO IR
with open("model.mlir", "w") as f:
    f.write(stablehlo_module.operation.get_asm())

# Step 2: Compile to ByRE
byteir.compile(
    "model.mlir",
    "model_rt.mlir",
    entry_func="forward",
    target="cuda",
    gpu_arch="local"
)
```

Sources: [tests/numerical_test/execute.py:198-234](), [frontends/torch-frontend/torch-frontend/python/torch_frontend/__init__.py:4]()

### Running with BRT

Execute compiled models using the ByteIR Runtime:

```python
import torch
import brt
from brt.backend import BRTBackend

# Load compiled model
backend = BRTBackend("model_rt.mlir", device="cuda")

# Prepare inputs (must match model signature)
inputs = [torch.randn(4, 10).cuda()]

# Run inference
outputs = backend.run(inputs)

# Or profile performance
outputs, avg_time_ms = backend.profile(inputs)
print(f"Average execution time: {avg_time_ms:.2f} ms")
```

**BRTBackend Methods**:
| Method | Parameters | Description |
|--------|------------|-------------|
| `__init__()` | `byre_file_path`, `device` | Initialize session |
| `run()` | `inputs` | Execute and allocate outputs |
| `run_with_outputs()` | `inputs`, `outputs` | Execute with pre-allocated outputs |
| `profile()` | `inputs`, `warmup_trials=10`, `run_trials=50` | Measure performance |

The `BRTBackend` class wraps `brt.Session` and handles:
- Automatic memory allocation for outputs
- Shape and dtype validation
- Tensor binding to session arguments

Sources: [runtime/python/brt/backend.py:8-145](), [tests/numerical_test/execute.py:140-161]()

---

## Compilation Pipeline Overview

The following diagram shows the pass pipeline for CUDA targets:

```mermaid
graph TB
    INPUT["StableHLO/MHLO Module"]
    
    HLO_GRAPH["hlo-graph-opt"]
    HLO_FUSION["hlo-fusion-opt"]
    LINALG_TENSOR["linalg-tensor-opt"]
    BYRE_TENSOR["byre-tensor-opt"]
    BUFFERIZE["byteir-bufferize-opt"]
    LINALG_MEMREF["linalg-memref-opt"]
    SCF_OPT["scf-opt"]
    GPU_OPT["gpu-opt"]
    
    DEVICE_MODULE["Device Module"]
    NVVM["nvvm-codegen"]
    PTX["*.ptx"]
    
    HOST_MODULE["Host Module"]
    BYRE_HOST["byre-host"]
    BYRE_OPT["byre-opt"]
    OUTPUT["*.mlir (ByRE)"]
    
    INPUT --> HLO_GRAPH
    HLO_GRAPH --> HLO_FUSION
    HLO_FUSION --> LINALG_TENSOR
    LINALG_TENSOR --> BYRE_TENSOR
    BYRE_TENSOR --> BUFFERIZE
    BUFFERIZE --> LINALG_MEMREF
    LINALG_MEMREF --> SCF_OPT
    SCF_OPT --> GPU_OPT
    
    GPU_OPT --> DEVICE_MODULE
    GPU_OPT --> HOST_MODULE
    
    DEVICE_MODULE --> NVVM
    NVVM --> PTX
    
    HOST_MODULE --> BYRE_HOST
    BYRE_HOST --> BYRE_OPT
    BYRE_OPT --> OUTPUT
    
    style HLO_FUSION fill:#e1f5ff,stroke:#333,stroke-width:2px
    style BYRE_OPT fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Pass Responsibilities**:
- `hlo-graph-opt`: Graph-level canonicalization and fusion preparation
- `hlo-fusion-opt`: Operator fusion (elementwise, matmul epilogue)
- `linalg-tensor-opt`: Linalg tiling and vectorization
- `byre-tensor-opt`: Device clustering and argument type annotation
- `byteir-bufferize-opt`: Tensor to MemRef conversion
- `gpu-opt`: GPU kernel extraction and launch configuration
- `nvvm-codegen`: PTX generation for CUDA
- `byre-host`: Generate runtime entry points

Sources: [compiler/python/byteir/compile.py:83-173]()

---

## Verifying Installation

Run numerical tests to verify the installation:

```bash
cd /path_to_byteir/tests

# Run CUDA tests
python numerical_test/main.py --target cuda -v

# Run CPU tests  
python numerical_test/main.py --target cpu -v

# Run specific test with filter
python numerical_test/main.py --target cuda -f ".*gemm.*" -v
```

The test framework:
1. Generates random inputs using `MLIRDataGenerator`
2. Computes golden outputs via `mhlo_tools.Interpreter`
3. Compiles with `byteir.compile()`
4. Executes with `BRTBackend`
5. Compares results with `torch.testing.assert_close()`

Successful tests indicate a working installation.

Sources: [tests/numerical_test/main.py:1-155](), [tests/numerical_test/execute.py:42-196]()

---

## Additional Resources

| Resource | Description |
|----------|-------------|
| `byteir-opt` | Command-line tool for applying individual passes ([compiler/tools/byteir-opt/byteir-opt.cpp:1-165]()) |
| FileCheck tests | MLIR transformation tests in `compiler/test/` |
| Dialect documentation | See [MLIR Dialects](#4.2) for Byre, Cat, and other dialects |
| Runtime API | See [BRT Execution Engine](#5.1) for advanced usage |

Sources: [compiler/README.md:74-95](), [compiler/tools/byteir-opt/byteir-opt.cpp:109-164]()

---

