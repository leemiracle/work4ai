# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/doxygen-docs-publish.yml](.github/workflows/doxygen-docs-publish.yml)
- [CODING_PRACTICE.md](CODING_PRACTICE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/ConstPropagationPass.md](docs/ConstPropagationPass.md)
- [docs/ONNXAI.md](docs/ONNXAI.md)
- [docs/Workflow.md](docs/Workflow.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/_data/navigation.yml](docs/_data/navigation.yml)
- [docs/_layouts/default.html](docs/_layouts/default.html)
- [docs/assets/css/style.scss](docs/assets/css/style.scss)
- [docs/assets/img/onnx-mlir-logo.png](docs/assets/img/onnx-mlir-logo.png)
- [utils/install-mlir.sh](utils/install-mlir.sh)
- [utils/mlirAffine2cpp.py](utils/mlirAffine2cpp.py)
- [utils/testing/dim_param.py](utils/testing/dim_param.py)

</details>



## Purpose and Scope

This page provides a high-level introduction to ONNX-MLIR: its purpose as a compiler for ONNX models using the MLIR infrastructure, and a summary of the compilation pipeline from ONNX to executable code. It acts as the parent overview page connecting high-level concepts to detailed architectural and practical guides.

For detailed information, please refer to the child pages:
- **System Architecture**: Describe the multi-layer architecture from ONNX dialect through Krnl dialect to LLVM, explaining the role of each layer and how they interact. See [System Architecture](#1.1).
- **Quick Start and Examples**: Walk through compiling and running a model end to end (mnist example, docs/doc_example, RunONNXModel.py, PyRuntime), including Docker images for trying ONNX-MLIR. See [Quick Start and Examples](#1.2).

Sources: [README.md:1-22](), [docs/ONNXAI.md:1-8]()

## What is ONNX-MLIR?

ONNX-MLIR is an open-source compiler technology designed to transform valid Open Neural Network Exchange (ONNX) computation graphs into optimized native code (shared libraries, object files, LLVM bytecode, or JAR archives) with minimal runtime support. It implements the [ONNX standard](https://github.com/onnx/onnx#readme) and leverages the underlying LLVM/MLIR compiler infrastructure.

The project contributes an ONNX dialect suitable for integration into other ML tools, compiler interfaces, the `onnx-mlir` driver tool, and a robust multi-language runtime environment supporting Python, C, C++, and Java bindings.

Sources: [README.md:4-22](), [docs/ONNXAI.md:5-8]()

## Compilation Pipeline Overview

The compilation pipeline ingests ONNX models in protobuf or text format, parses them via `FrontendDialectTransformer` into the ONNX dialect, optimizes the graph through canonicalization, constant propagation, and shape inference, and subsequently lowers operations through the Krnl dialect down to LLVM IR and machine code.

Diagram: Compilation Pipeline High-Level Flow
```mermaid
graph TB
    subgraph "Frontend Layer"
        ONNX["ONNX Model (.onnx)"] --> IMPORT["FrontendDialectTransformer"]
    end
    
    subgraph "ONNX Dialect & Optimization"
        IMPORT --> ONNX_OPS["ONNX Dialect<br/>src/Dialect/ONNX/"]
        ONNX_OPS --> OPT["Optimization Passes<br/>Shape Inference, Canonicalization,<br/>Constant Propagation"]
    end
    
    subgraph "Lowering & Code Generation"
        OPT --> KRNL_OPS["Krnl Dialect<br/>src/Dialect/Krnl/"]
        KRNL_OPS --> AFFINE["Affine / SCF / MemRef"]
        AFFINE --> LLVM_IR["LLVM IR / Dialect"]
        LLVM_IR --> TARGET["Executable Output<br/>(.so, .dll, .o, .jar)"]
    end

    style ONNX fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ONNX_OPS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style KRNL_OPS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LLVM_IR fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:17-22](), [src/Compiler/CompilerUtils.cpp:702-736]()

## Subsystem Navigation

For in-depth technical documentation and hands-on usage guides, explore the child pages below:

- **1.1. System Architecture**: For detailed breakdowns of the multi-layer architecture from ONNX dialect through Krnl dialect to LLVM, pass management, and layer interactions, see [System Architecture](#1.1).
- **1.2. Quick Start and Examples**: For end-to-end instructions on building, running models (such as the MNIST example), using `RunONNXModel.py`, leveraging `PyRuntime`, and utilizing Docker images, see [Quick Start and Examples](#1.2).

Sources: [.circleci/config.yml:35-56](), [docs/Workflow.md:164-177]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [CODING_PRACTICE.md](CODING_PRACTICE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/ConstPropagationPass.md](docs/ConstPropagationPass.md)
- [docs/Workflow.md](docs/Workflow.md)
- [src/Compiler/CompilerOptions.cpp](src/Compiler/CompilerOptions.cpp)
- [src/Compiler/CompilerOptions.hpp](src/Compiler/CompilerOptions.hpp)
- [src/Compiler/CompilerPasses.cpp](src/Compiler/CompilerPasses.cpp)
- [src/Compiler/CompilerPasses.hpp](src/Compiler/CompilerPasses.hpp)
- [src/Compiler/CompilerUtils.cpp](src/Compiler/CompilerUtils.cpp)
- [src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp](src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp)
- [src/Dialect/Krnl/DialectBuilder.cpp](src/Dialect/Krnl/DialectBuilder.cpp)
- [src/Dialect/Krnl/DialectBuilder.hpp](src/Dialect/Krnl/DialectBuilder.hpp)
- [src/Dialect/Krnl/Krnl.td](src/Dialect/Krnl/Krnl.td)
- [src/Dialect/Krnl/KrnlHelper.cpp](src/Dialect/Krnl/KrnlHelper.cpp)
- [src/Dialect/Krnl/KrnlHelper.hpp](src/Dialect/Krnl/KrnlHelper.hpp)
- [src/Dialect/Krnl/KrnlOps.cpp](src/Dialect/Krnl/KrnlOps.cpp)
- [src/Dialect/Krnl/KrnlOps.hpp](src/Dialect/Krnl/KrnlOps.hpp)
- [src/Dialect/Mlir/DialectBuilder.cpp](src/Dialect/Mlir/DialectBuilder.cpp)
- [src/Dialect/Mlir/DialectBuilder.hpp](src/Dialect/Mlir/DialectBuilder.hpp)
- [src/Dialect/Mlir/DialectBuilder.hpp.inc](src/Dialect/Mlir/DialectBuilder.hpp.inc)
- [src/Dialect/ONNX/Transforms/InstrumentONNXSignaturePass.cpp](src/Dialect/ONNX/Transforms/InstrumentONNXSignaturePass.cpp)
- [src/Pass/Passes.hpp](src/Pass/Passes.hpp)
- [src/Tools/onnx-mlir-opt/RegisterPasses.cpp](src/Tools/onnx-mlir-opt/RegisterPasses.cpp)
- [src/Transform/CMakeLists.txt](src/Transform/CMakeLists.txt)
- [utils/install-mlir.sh](utils/install-mlir.sh)
- [utils/mlirAffine2cpp.py](utils/mlirAffine2cpp.py)
- [utils/testing/dim_param.py](utils/testing/dim_param.py)

</details>



## Purpose and Scope

ONNX-MLIR uses a multi-layer dialect architecture to transform Open Neural Network Exchange (ONNX) models into optimized, native executable code or shared libraries with minimal runtime dependencies [README.md:6-7](). The compiler progressively lowers operations across four primary intermediate representation (IR) layers: 
1. **ONNX Dialect** (`onnx`) — High-level machine learning operations mirroring the ONNX standard [README.md:18]().
2. **Krnl Dialect** (`krnl`) — Explicit memory references, loop definitions, and specialized runtime call primitives.
3. **Affine/SCF Dialects** (`affine`, `scf`) — Structured control flow and polyhedral loop representations.
4. **LLVM Dialect** (`llvm`) — Machine-level abstractions translating directly to LLVM IR and target-specific object code.

This page documents the role of each layer, data flow, key code entities, and compilation interactions.

Sources:
- [README.md:6-7]()
- [src/Dialect/Krnl/KrnlOps.cpp:36-43]()

---

## Overview of Dialect Layers

The compilation pipeline routes input ONNX models through progressive abstraction layers, orchestrated by the compiler driver and MLIR `PassManager`.

```mermaid
graph TB
    subgraph InputSpace["Input Space"]
        ONNXModel["ONNX Model<br/>(\"inputFilename\")"]
    end
    
    subgraph Layer1["Layer 1: ONNX Dialect"]
        ONNXOps["ONNXOps<br/>(\"ONNXAddOp\", \"ONNXMatMulOp\")"]
        ONNXShape["Shape Inference<br/>(\"ShapeInferencePass\")"]
    end
    
    subgraph Layer2["Layer 2: Krnl Dialect"]
        KrnlOps["KrnlOps<br/>(\"KrnlDefineLoopsOp\", \"KrnlIterateOp\", \"KrnlCallOp\")"]
        KrnlBuilders["Builders<br/>(\"KrnlBuilder\", \"MemRefBuilder\")"]
    end
    
    subgraph Layer3["Layer 3: Affine/SCF Dialects"]
        AffineOps["AffineOps<br/>(\"affine.for\", \"affine.load\")"]
        ScfOps["SCFOps<br/>(\"scf.for\", \"scf.parallel\")"]
    end
    
    subgraph Layer4["Layer 4: LLVM Dialect & Runtime"]
        LlvmOps["LLVMOps<br/>(\"llvm.func\", \"llvm.call\")"]
        EntryPoint["Entry Points<br/>(\"run_main_graph\", \"omInputSignature\")"]
    end
    
    ONNXModel --> ONNXOps
    ONNXOps --> ONNXShape
    ONNXShape --> KrnlOps
    KrnlOps --> KrnlBuilders
    KrnlBuilders --> AffineOps
    KrnlBuilders --> ScfOps
    AffineOps --> LlvmOps
    ScfOps --> LlvmOps
    LlvmOps --> EntryPoint
```

Sources:
- [src/Compiler/CompilerPasses.cpp:83-154]()
- [src/Dialect/Krnl/Krnl.td:31-45]()
- [src/Pass/Passes.hpp:64-136]()

---

## Layer 1: ONNX Dialect

The ONNX dialect serves as the high-level frontend representation. Operations correspond directly to ONNX operators, managing high-level semantics, attributes, and tensor type systems.

### Operations and Types
- **Operations**: Generated via TableGen definitions and categorized into Math, Neural Network, Tensor Manipulation, and Control Flow [src/Pass/Passes.hpp:34-45]().
- **Types**: Tensors, sequences (`SeqType`), optionals (`OptType`), and strings (`krnl::StringType`) [src/Dialect/Krnl/KrnlOps.cpp:36-43]().

```mermaid
graph TD
    subgraph ONNXEntitySpace["ONNX Dialect Entity Space"]
        Ops["ONNXOps<br/>(\"ONNXAddOp\", \"ONNXConvOp\")"]
        Passes["Passes<br/>(\"createONNXOpTransformPass\", \"createConstPropONNXToONNXPass\")"]
        Shape["Shape Processing<br/>(\"ShapeInferencePass\", \"ONNXOpShapeHelper\")"]
    end
    
    Ops --> Passes
    Passes --> Shape
```

Sources:
- [src/Pass/Passes.hpp:34-45]()
- [src/Tools/onnx-mlir-opt/RegisterPasses.cpp:67-110]()

---

## Layer 2: Krnl Dialect

The Krnl dialect (`krnl`) bridges high-level tensor operations and imperative loop nests. It introduces explicit loops and memory staging (`MemRef`), allowing precise control over tiling, parallelization, and SIMD vectorization.

### Key Operations and Implementation
- **`krnl.define_loops`**: Defined by `KrnlDefineLoopsOp`, creates induction variables for loop nests [src/Dialect/Krnl/Krnl.td:112-138]().
- **`krnl.iterate`**: Executes structured loop iterations over defined loops.
- **`krnl.call`**: Defined by `KrnlCallOp`, routes an operation to an external helper or accelerator kernel [src/Dialect/Krnl/KrnlOps.cpp:79-116]().

```mermaid
graph TB
    subgraph KrnlCodeSpace["Krnl Code Entity Space"]
        DefineLoops["KrnlDefineLoopsOp<br/>(\"num_loops\")"]
        IterateOp["KrnlIterateOp<br/>(\"KrnlYieldOp\")"]
        CallOp["KrnlCallOp<br/>(\"funcName\", \"numOfOutput\")"]
    end
    
    DefineLoops --> IterateOp
    IterateOp --> CallOp
```

Sources:
- [src/Dialect/Krnl/Krnl.td:52-138]()
- [src/Dialect/Krnl/KrnlOps.cpp:79-116]()

---

## Conversion Passes and Pipeline Flow

Conversion passes manage the translation between dialect layers. The pass manager adds passes sequentially based on compilation targets and optimization flags (`-O0` to `-O3`) [src/Compiler/CompilerPasses.cpp:83-154]().

```mermaid
graph LR
    subgraph PassPipeline["Compiler Pass Pipeline"]
        P1["ONNX Optimization<br/>(\"createONNXOpTransformPass\")"]
        P2["Lower to Krnl<br/>(\"createLowerToKrnlPass\")"]
        P3["Convert to Affine<br/>(\"createConvertKrnlToAffinePass\")"]
        P4["Convert to LLVM<br/>(\"createConvertKrnlToLLVMPass\")"]
    end
    
    P1 --> P2
    P2 --> P3
    P3 --> P4
```

Sources:
- [src/Compiler/CompilerPasses.cpp:83-154]()
- [src/Tools/onnx-mlir-opt/RegisterPasses.cpp:142-168]()

---

## Layer 3: Affine and SCF Dialects

The Affine (`affine`) and Structured Control Flow (`scf`) dialects represent mid-level loop nests and conditional branches. 
- **`affine.for` / `affine.load` / `affine.store`**: Enable polyhedral analysis and affine-map-based memory access optimizations.
- **`scf.parallel`**: Handles parallel execution blocks, lowered further via `SCFToOpenMP` conversions when parallelization is enabled [src/Tools/onnx-mlir-opt/RegisterPasses.cpp:34-36]().

Sources:
- [src/Tools/onnx-mlir-opt/RegisterPasses.cpp:32-48]()

---

## Layer 4: LLVM Dialect and Runtime Integration

The final transformation stage converts MLIR constructs into the LLVM dialect (`llvm`), generating entry points and signatures for runtime execution [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.hpp]().

### Entry Point Generation
The compiler generates standard C-compatible runtime hooks:
- `run_main_graph`: Core inference execution function.
- `omInputSignature` / `omOutputSignature`: Provide JSON metadata for input/output shapes and types.

Sources:
- [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.hpp]()
- [src/Compiler/CompilerUtils.cpp:163-194]()

---

# Page: Quick Start and Examples

# Quick Start and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildbot/LLVM-Watch-Docker-Build.xml](.buildbot/LLVM-Watch-Docker-Build.xml)
- [.buildbot/llvm-watch.html](.buildbot/llvm-watch.html)
- [.gitignore](.gitignore)
- [docs/DebuggingNumericalError.md](docs/DebuggingNumericalError.md)
- [docs/Docker.md](docs/Docker.md)
- [docs/TestingHighLevel.md](docs/TestingHighLevel.md)
- [docs/UsingPyRuntime.md](docs/UsingPyRuntime.md)
- [docs/devcontainer-example/Dockerfile.llvm-project](docs/devcontainer-example/Dockerfile.llvm-project)
- [docs/devcontainer-example/devcontainer.json](docs/devcontainer-example/devcontainer.json)
- [docs/docker-example/Dockerfile](docs/docker-example/Dockerfile)
- [docs/mnist_example/mnist-compile.py](docs/mnist_example/mnist-compile.py)
- [docs/mnist_example/mnist-runPyCompileAndRuntime.py](docs/mnist_example/mnist-runPyCompileAndRuntime.py)
- [docs/mnist_example/mnist-runPyRuntime.py](docs/mnist_example/mnist-runPyRuntime.py)
- [src/Compiler/CommandUtils.cpp](src/Compiler/CommandUtils.cpp)
- [src/Compiler/CommandUtils.hpp](src/Compiler/CommandUtils.hpp)
- [src/Compiler/OMCompile.cpp](src/Compiler/OMCompile.cpp)
- [src/Compiler/OMCompile.hpp](src/Compiler/OMCompile.hpp)
- [src/Runtime/python/OMPyCompile/src/OMPyCompile/__init__.py](src/Runtime/python/OMPyCompile/src/OMPyCompile/__init__.py)
- [src/Runtime/python/OMPyCompile/src/OMPyCompile/standalone_driver.py](src/Runtime/python/OMPyCompile/src/OMPyCompile/standalone_driver.py)
- [src/Runtime/python/PyOMCompile.cpp](src/Runtime/python/PyOMCompile.cpp)
- [src/Runtime/python/PyOMCompile.hpp](src/Runtime/python/PyOMCompile.hpp)
- [src/Runtime/python/PyOMCompile.py](src/Runtime/python/PyOMCompile.py)
- [src/Runtime/python/om_pyrt/src/om_pyrt/__init__.py](src/Runtime/python/om_pyrt/src/om_pyrt/__init__.py)
- [src/Runtime/python/om_pyrt/tests/use_standalone_compile.py](src/Runtime/python/om_pyrt/tests/use_standalone_compile.py)
- [test/backend/conftest.py](test/backend/conftest.py)
- [test/multiple-models/add_sub_onnx.py](test/multiple-models/add_sub_onnx.py)
- [utils/RunONNXModel.py](utils/RunONNXModel.py)
- [utils/RunONNXModelZoo.py](utils/RunONNXModelZoo.py)
- [utils/check-onnx-numerical.cmd](utils/check-onnx-numerical.cmd)
- [utils/onnx-mlir-print.sh](utils/onnx-mlir-print.sh)

</details>



## Purpose and Scope
This section walks through compiling and running ONNX models end-to-end using ONNX-MLIR. It covers containerized execution via Docker images, programmatic compilation and execution in Python using the `OMCompile` and `OMExecutionSession` classes, the end-to-end MNIST example, and model debugging/verification via `RunONNXModel.py`.

Sources: `docs/Docker.md`[], `docs/UsingPyRuntime.md`[], `utils/RunONNXModel.py`[]

---

## 1. Trying ONNX-MLIR with Docker Images

ONNX-MLIR provides prebuilt Docker containers on GitHub Container Registry to facilitate trying and developing the compiler without manual dependency management [docs/Docker.md:10-17]().

### Prebuilt Image Variants
* **`onnxmlir/onnx-mlir`**: Contains the compiled `onnx-mlir` binary and libraries. It is designed for compiling models into shared libraries (`.so`) but does not include full host runtime/development dependencies [docs/Docker.md:18-20]().
* **`onnxmlir/onnx-mlir-dev`**: Contains the complete build tree, development headers, testing infrastructure, and Python runtime bindings (`PyRuntime`, `PyOMCompile`) required to run compiled models locally [docs/Docker.md:18-21]().

### The Convenience Compilation Script
The `docker/onnx-mlir.py` script automatically pulls the required container image, mounts the local directory containing your ONNX model, and invokes the compiler inside the container [docs/Docker.md:22-37]().

```bash
# Compile an ONNX model to a shared library using the docker wrapper script
docker/onnx-mlir.py -O3 --EmitLib mnist/model.onnx
```

Sources: `docs/Docker.md`[]

```mermaid
graph TD
    A["HostModelFile.onnx"] -->| "docker/onnx-mlir.py" | B["DockerContainer"]
    B -->| "onnx-mlir -O3 --EmitLib" | C["SharedLibraryModel.so"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Containerized Compilation Data Flow*
Sources: `docs/Docker.md`[]

---

## 2. End-to-End Python Compilation and Runtime (`mnist_example`)

The Python runtime and compilation bindings (`PyOMCompile` and `PyRuntime`) allow users to script the entire pipeline from loading an ONNX file to executing inference using NumPy arrays [docs/UsingPyRuntime.md:3-21]().

### The MNIST Python Driver Example
The script `docs/mnist_example/mnist-runPyCompileAndRuntime.py` demonstrates programmatic compilation via `OMCompile` and execution via `OMExecutionSession` [docs/mnist_example/mnist-runPyCompileAndRuntime.py:1-22]().

```python
import numpy as np
from PyOMCompile import OMCompile
from PyRuntime import OMExecutionSession

# 1. Compile the ONNX model using PyOMCompile
try:
    compiler = OMCompile()
    compiler.compile("./mnist.onnx", "-O3 -o mnist2", reuse_compiled_model=True)
except RuntimeError as e:
    print(f"Compilation failed: {e}")
    exit(1)

# 2. Load the compiled shared library using OMExecutionSession
session = OMExecutionSession("./mnist2.so")

# Inspect input and output signatures
print("input signature in json", session.input_signature())
print("output signature in json", session.output_signature())

# 3. Execute inference with NumPy inputs
input_data = np.full((1, 1, 28, 28), 1.0, dtype=np.float32)
outputs = session.run(inputs=[input_data])
for output in outputs:
    print(output.shape)
```

Sources: `docs/UsingPyRuntime.md`[], `docs/mnist_example/mnist-runPyCompileAndRuntime.py`[]

```mermaid
graph TD
    A["mnist.onnx"] -->| "PyOMCompile::compile" | B["OMCompile"]
    B -->| "Emits ELF Library" | C["mnist2.so"]
    C -->| "OMExecutionSession" | D["PyRuntime Session"]
    D -->| "session.run(inputs)" | E["NumPy Output Tensors"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Python Compile and Runtime Workflow*
Sources: `docs/UsingPyRuntime.md`[], `src/Runtime/python/PyOMCompile.cpp:41-66`[]

---

## 3. Debugging and Verification with `RunONNXModel.py`

When a model's numerical outputs deviate from training frameworks or `onnxruntime`, `utils/RunONNXModel.py` provides an automated script to verify inference results layer-by-layer [utils/RunONNXModel.py:10-15](), [docs/DebuggingNumericalError.md:25-33]().

### Key Command-Line Options
* `-m / --model`: Path to the input model (`.onnx`, `.mlir`, or `.onnxtext`) [utils/RunONNXModel.py:131-137]()
* `-c / --compile-args`: Arguments passed directly to the `onnx-mlir` compiler driver [utils/RunONNXModel.py:147-152]()
* `--shape-info`: Concrete shapes for dynamic inputs used when generating random test tensors [docs/DebuggingNumericalError.md:86-105]()
* `--verify {onnxruntime,ref}`: Selects the reference validation backend [docs/DebuggingNumericalError.md:72-72]()
* `--verify-all-ops`: Validates intermediate tensor outputs across all operations rather than solely the final layer [docs/DebuggingNumericalError.md:73-73]()

### Example Verification Invocation
```bash
utils/RunONNXModel.py --model model.onnx \
  --shape-info 0:1x384 \
  --verify=onnxruntime --verify-all-ops --verify-every-value
```
Sources: `utils/RunONNXModel.py`[], `docs/DebuggingNumericalError.md`[]

---

## 4. Python Runtime Architecture and Bindings

The runtime bindings bridge Python execution with compiled C/C++ model libraries through `pybind11` [docs/UsingPyRuntime.md:6-10]().

* **`OMCompile`**: Defined in `src/Compiler/OMCompile.hpp` and exposed via `PyOMCompile` (`src/Runtime/python/PyOMCompile.cpp`), handling local or containerized model compilation [src/Runtime/python/PyOMCompile.cpp:24-66]().
* **`OMExecutionSession`**: Manages the loaded `.so` shared library, extracts input/output signatures, and executes inference operations [docs/UsingPyRuntime.md:44-61]().

```mermaid
graph TD
    A["PythonInterpreter"] -->| "import PyOMCompileC" | B["PyOMCompile"]
    A -->| "import PyRuntimeC" | C["OMExecutionSession"]
    B -->| "OMCompile::compile" | D["onnx-mlir Binary"]
    C -->| "dlopen / dlsym" | E["CompiledModelSharedLibrary.so"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 3: Python Extension Module Architecture*
Sources: `docs/UsingPyRuntime.md`[], `src/Runtime/python/PyOMCompile.cpp`[], `src/Runtime/python/PyOMCompile.hpp`[]

---

# Page: ONNX Dialect

# ONNX Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Dialects/onnx.md](docs/Dialects/onnx.md)
- [docs/SupportedONNXOps-cpu.md](docs/SupportedONNXOps-cpu.md)
- [src/Accelerators/NNPA/Dialect/ZHigh/CMakeLists.txt](src/Accelerators/NNPA/Dialect/ZHigh/CMakeLists.txt)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td](src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps.hpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps.hpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/ShapeHelper.hpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/ShapeHelper.hpp)
- [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td](src/Accelerators/NNPA/Dialect/ZLow/ZLow.td)
- [src/Builder/OpBuildTable.inc](src/Builder/OpBuildTable.inc)
- [src/Conversion/ONNXToKrnl/CMakeLists.txt](src/Conversion/ONNXToKrnl/CMakeLists.txt)
- [src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp](src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp)
- [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp](src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp)
- [src/Dialect/ONNX/AdditionalONNXOps.td](src/Dialect/ONNX/AdditionalONNXOps.td)
- [src/Dialect/ONNX/CMakeLists.txt](src/Dialect/ONNX/CMakeLists.txt)
- [src/Dialect/ONNX/ONNX.td](src/Dialect/ONNX/ONNX.td)
- [src/Dialect/ONNX/ONNXOps.cpp](src/Dialect/ONNX/ONNXOps.cpp)
- [src/Dialect/ONNX/ONNXOps.td.inc](src/Dialect/ONNX/ONNXOps.td.inc)
- [src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp](src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp)
- [src/Dialect/ONNX/ONNXUnsupportedOps.hpp](src/Dialect/ONNX/ONNXUnsupportedOps.hpp)
- [test/backend/inference_backend.py](test/backend/inference_backend.py)
- [test/backend/test.py](test/backend/test.py)
- [test/mlir/onnx/invalid.mlir](test/mlir/onnx/invalid.mlir)
- [test/mlir/onnx/onnx_shape_inference.mlir](test/mlir/onnx/onnx_shape_inference.mlir)
- [utils/gen_onnx_mlir.py](utils/gen_onnx_mlir.py)

</details>



The ONNX Dialect is the core intermediate representation in ONNX-MLIR, containing 400+ operations that directly mirror the ONNX standard [utils/gen_onnx_mlir.py:1-298](). It serves as the primary abstraction layer after importing ONNX models and before lowering to executable code [src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:1-32](). All ONNX operations are represented in this dialect with full type information, shape inference capabilities, and optimization support [src/Dialect/ONNX/ONNXOps.td.inc:1-46]().

For information about importing ONNX models into this dialect, see [ONNX Model Import](#3.1). For details on optimization passes that transform ONNX operations, see [Optimization Passes](#4).

Sources: [utils/gen_onnx_mlir.py:1-298](), [src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:1-32](), [src/Dialect/ONNX/ONNXOps.td.inc:1-46]()

## Role in Compilation Pipeline

```mermaid
graph TB
    IMPORT["FrontendDialectTransformer"]
    ONNX["ONNXDialect"]
    SHAPE_INF["ShapeInferencePass"]
    CANON["CanonicalizationPass"]
    LOWER["ONNXToKrnlConversion"]
    KRNL["KrnlDialect"]
    
    IMPORT --> ONNX
    ONNX --> SHAPE_INF
    SHAPE_INF --> CANON
    CANON --> LOWER
    LOWER --> KRNL
```

Sources: [src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:1-32]()

## 2.1. Operation Generation

ONNX operations are automatically generated from the ONNX specification using a Python-based code generation script (`utils/gen_onnx_mlir.py`) and MLIR TableGen definitions (`src/Dialect/ONNX/ONNXOps.td.inc`) [utils/gen_onnx_mlir.py:1-70](), [src/Dialect/ONNX/ONNXOps.td.inc:1-46](). The script maintains a `version_dict` tracking which opset version is implemented for each operation, generating appropriate TableGen records.

For detailed information on how operations are generated from TableGen definitions, the code generation pipeline, and operation versioning, see [Operation Generation](#2.1).

Sources: [utils/gen_onnx_mlir.py:1-239](), [src/Dialect/ONNX/ONNXOps.td.inc:1-46]()

## 2.2. Shape Inference and Helpers

Every ONNX operation implements shape inference interfaces (`ShapeInferenceOpInterface` and `ShapeHelperOpInterface`) [src/Dialect/ONNX/ONNXOps.td.inc:7-46](). Shape computation is driven by the `ONNXOpShapeHelper` class hierarchy and utilizes the `IndexExpr` system to unify static and dynamic dimension handling [src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp:1-54](), [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:35-52]().

For details on the shape inference system, `ONNXOpShapeHelper` classes, `IndexExpr` for symbolic shapes, and how dynamic dimensions are handled, see [Shape Inference and Helpers](#2.2).

Sources: [src/Dialect/ONNX/ONNXOps.td.inc:7-46](), [src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp:1-54](), [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:35-52]()

## 2.3. Type System and Broadcasting

The ONNX dialect supports the complete ONNX type system including tensors, sequences, and optionals, mapping them into MLIR types [src/Dialect/ONNX/ONNXOps.cpp:38-68](). Internal attributes like `ElementsAttr` and `DisposableElementsAttr` manage memory for constants, while broadcasting helpers implement NumPy-style broadcasting rules for binary operations [src/Dialect/ONNX/ONNXOps.cpp:18-93](), [src/Dialect/ONNX/ONNXOps.td.inc:106-138]().

For detailed documentation on the ONNX type system, attributes, type conversions to MLIR types, and broadcasting semantics, see [Type System and Broadcasting](#2.3).

Sources: [src/Dialect/ONNX/ONNXOps.cpp:18-93](), [src/Dialect/ONNX/ONNXOps.td.inc:106-138]()

---

# Page: Operation Generation

# Operation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/Dialects/onnx.md](docs/Dialects/onnx.md)
- [docs/ImportONNXDefs.md](docs/ImportONNXDefs.md)
- [docs/SupportedONNXOps-cpu.md](docs/SupportedONNXOps-cpu.md)
- [src/Builder/OpBuildTable.inc](src/Builder/OpBuildTable.inc)
- [src/Conversion/ONNXToKrnl/CMakeLists.txt](src/Conversion/ONNXToKrnl/CMakeLists.txt)
- [src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp](src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp)
- [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp](src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp)
- [src/Dialect/ONNX/CMakeLists.txt](src/Dialect/ONNX/CMakeLists.txt)
- [src/Dialect/ONNX/ONNXOps.cpp](src/Dialect/ONNX/ONNXOps.cpp)
- [src/Dialect/ONNX/ONNXOps.td.inc](src/Dialect/ONNX/ONNXOps.td.inc)
- [src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp](src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp)
- [src/Dialect/ONNX/ONNXUnsupportedOps.hpp](src/Dialect/ONNX/ONNXUnsupportedOps.hpp)
- [test/backend/inference_backend.py](test/backend/inference_backend.py)
- [test/backend/test.py](test/backend/test.py)
- [test/mlir/onnx/invalid.mlir](test/mlir/onnx/invalid.mlir)
- [test/mlir/onnx/onnx_shape_inference.mlir](test/mlir/onnx/onnx_shape_inference.mlir)
- [utils/gen_onnx_mlir.py](utils/gen_onnx_mlir.py)

</details>



## Purpose and Scope

Operation Generation is the automated process by which ONNX standard operations are converted into MLIR dialect operations for the ONNX dialect. This system reads ONNX operation specifications from the ONNX Python package and generates TableGen definitions, which are then processed by MLIR's code generation tools to produce C++ operation classes.

This page covers the generation pipeline, versioning, special operation handling, and the artifacts produced. For information about the resulting operation classes and their runtime behavior, see [ONNX Dialect](#2). For shape inference on these operations, see [Shape Inference and Helpers](#2.2).

Sources: [utils/gen_onnx_mlir.py:1-80](), [src/Dialect/ONNX/ONNXOps.cpp:1-76](), [src/Dialect/ONNX/ONNXOps.td.inc:1-6]()

## Generation Pipeline Overview

Diagram: Generation Pipeline Overview bridging Natural Language Space to `utils/gen_onnx_mlir.py` and TableGen compilation targets.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ONNX_PKG["ONNXPythonPackage<br/>onnx.defs.OpSchema"]
        VERSION_DICT["VersionDictionary<br/>version_dict"]
        SPECIAL_HANDLERS["SpecialHandlers<br/>special_op_handler"]
    end
    
    subgraph "CodeEntitySpace"
        GEN_SCRIPT["gen_onnx_mlir.py"]
        PARSE["ParseOpSchema"]
        GEN_TD["GenerateTableGen"]
        GEN_BUILD["GenerateBuildTables"]
        TD_INC["ONNXOps.td.inc"]
        BUILD_INC["OpBuildTable.inc"]
        TBLGEN["mlir-tblgen"]
        CPP_INC["ONNXOps.cpp.inc"]
        ONNX_OPS_CPP["ONNXOps.cpp"]
        DIALECT["ONNXDialect"]
    end
    
    ONNX_PKG --> GEN_SCRIPT
    VERSION_DICT --> GEN_SCRIPT
    SPECIAL_HANDLERS --> GEN_SCRIPT
    
    GEN_SCRIPT --> PARSE
    PARSE --> GEN_TD
    PARSE --> GEN_BUILD
    
    GEN_TD --> TD_INC
    GEN_BUILD --> BUILD_INC
    
    TD_INC --> TBLGEN
    TBLGEN --> CPP_INC
    
    CPP_INC --> ONNX_OPS_CPP
    BUILD_INC --> ONNX_OPS_CPP
    ONNX_OPS_CPP --> DIALECT
```

**Generation Flow**: The pipeline transforms ONNX specifications into executable MLIR operations through multiple stages of code generation.

Sources: [utils/gen_onnx_mlir.py:1-80](), [src/Dialect/ONNX/ONNXOps.cpp:1-76](), [src/Dialect/ONNX/ONNXOps.td.inc:1-6]()

## The Generation Script

### Script Location and Invocation

The generation script is located at [utils/gen_onnx_mlir.py:1-10](). To trigger regeneration after modifying the script:

```bash
# In the build directory
make OMONNXOpsIncTranslation
```

For documentation updates:
```bash
make onnx-mlir-docs
```

Sources: [utils/gen_onnx_mlir.py:1-10]()

### Operation Version Tracking

Diagram: Version Dictionary Mapping to `OpBuildTable.inc`

```mermaid
graph LR
    subgraph "VersionDictionary"
        VERSION_DICT["version_dict"]
        OP_ENTRY["Add_14"]
        MULTI_VERSION["Clip_13_12_11_6"]
    end
    
    subgraph "ONNXPackage"
        ONNX_VERSION["current_onnx_version"]
        OP_SCHEMA["onnx.defs.OpSchema"]
    end
    
    subgraph "GeneratedOutput"
        BUILD_TABLE["OpBuildTable.inc<br/>op_dialect_version_map_"]
        TD_DEFS["ONNXOps.td.inc"]
    end
    
    ONNX_VERSION --> VERSION_DICT
    OP_SCHEMA --> VERSION_DICT
    VERSION_DICT --> OP_ENTRY
    VERSION_DICT --> MULTI_VERSION
    OP_ENTRY --> BUILD_TABLE
    MULTI_VERSION --> BUILD_TABLE
    VERSION_DICT --> TD_DEFS
```

**Version Management**: Each operation tracks which opset versions are supported, enabling version-specific operation definitions.

The `version_dict` at [utils/gen_onnx_mlir.py:87-239]() maps operation names to supported opset versions:

| Operation | Supported Versions | Notes |
|-----------|-------------------|-------|
| `Abs` | [13] | Single version |
| `Add` | [14] | Single version |
| `Clip` | [13, 12, 11, 6] | Multiple versions |
| `Pad` | [21, 18, 13, 11, 2] | Multiple versions |

The script validates that the imported ONNX package version matches `current_onnx_version` at [utils/gen_onnx_mlir.py:69-79]().

Sources: [utils/gen_onnx_mlir.py:87-239](), [utils/gen_onnx_mlir.py:69-79](), [src/Builder/OpBuildTable.inc:1-153]()

### Operation Metadata Generation

Diagram: Metadata Extraction and Generation Pipeline (`gen_onnx_mlir.py`)

```mermaid
graph TB
    subgraph "InputOpSchema"
        SCHEMA["onnx.defs.OpSchema"]
        INPUTS["schema.inputs"]
        OUTPUTS["schema.outputs"]
        ATTRS["schema.attributes"]
        TYPE_CONSTRAINTS["schema.type_constraints"]
    end
    
    subgraph "ProcessingFunctions"
        GET_OPERANDS["get_operands_or_results"]
        GET_ATTRS["get_attrs"]
        PARSE_TYPES["parse_type_constraints"]
        GEN_BUILDERS["Generate custom builders"]
        GEN_HELPERS["Generate shape helpers"]
    end
    
    subgraph "GeneratedComponents"
        OPERAND_TYPES["Input/Output types"]
        ATTR_DEFS["Attribute definitions"]
        BUILDERS["Builder methods"]
        SHAPE_HELPER["ShapeHelper interface"]
        VERIFIER["Verifier method"]
    end
    
    SCHEMA --> INPUTS
    SCHEMA --> OUTPUTS
    SCHEMA --> ATTRS
    SCHEMA --> TYPE_CONSTRAINTS
    
    INPUTS --> GET_OPERANDS
    OUTPUTS --> GET_OPERANDS
    ATTRS --> GET_ATTRS
    TYPE_CONSTRAINTS --> PARSE_TYPES
    
    GET_OPERANDS --> OPERAND_TYPES
    GET_ATTRS --> ATTR_DEFS
    PARSE_TYPES --> BUILDERS
    SCHEMA --> GEN_BUILDERS
    SCHEMA --> GEN_HELPERS
    
    GEN_BUILDERS --> BUILDERS
    GEN_HELPERS --> SHAPE_HELPER
    GEN_BUILDERS --> VERIFIER
```

**Operation Component Generation**: The script extracts metadata from OpSchema and generates corresponding MLIR operation components.

Sources: [utils/gen_onnx_mlir.py:1-100]()

### Type System Mapping

The script maps ONNX types to MLIR TableGen types. Complex type specifications including tensors, sequences, and optional types are handled dynamically.

Sources: [utils/gen_onnx_mlir.py:1-100]()

## Special Operation Handling

### Special Handler Registry

Diagram: Special Handler Registry bridging to `special_op_handler`

```mermaid
graph TB
    subgraph "SpecialHandlerDictionary"
        HANDLER_MAP["special_op_handler"]
        BATCH_NORM["BatchNormalization"]
        DROPOUT["Dropout"]
        CAST["Cast"]
        MAXPOOL["MaxPool"]
        PAD["Pad"]
        SLICE["Slice"]
    end
    
    subgraph "OperationLists"
        CANONICALIZER["OpsWithCanonicalizer"]
        VERIFIER["OpsWithVerifier"]
        FOLDER["OpsWithFolder"]
        CUSTOM_FORMAT["OpsWithCustomAssemblyFormat"]
        RESULT_INFERENCE["OpsWithResultTypeInference"]
    end
    
    HANDLER_MAP --> BATCH_NORM
    HANDLER_MAP --> DROPOUT
    HANDLER_MAP --> CAST
    HANDLER_MAP --> MAXPOOL
    HANDLER_MAP --> PAD
    HANDLER_MAP --> SLICE
```

**Special Handling Mechanisms**: Certain operations require custom import handlers or special compiler support beyond standard generation.

Sources: [utils/gen_onnx_mlir.py:1-150]()

### Operation Capabilities

Operations with special capabilities are tracked in dedicated lists within `gen_onnx_mlir.py`.

| List | Purpose | Example Operations |
|------|---------|-------------------|
| `OpsWithCanonicalizer` | Pattern-based simplification | Add, Cast, Concat, Reshape |
| `OpsWithVerifier` | Custom verification logic | Conv, Gemm, MatMul, Split |
| `OpsWithFolder` | Constant folding support | Constant, Squeeze |
| `OpsWithCustomAssemblyFormat` | Custom printing/parsing | Constant, ConstantOfShape |
| `OpsWithResultTypeInference` | Result type deduction | Cast, If, Loop, Scan |

Sources: [utils/gen_onnx_mlir.py:1-200]()

### Custom Builder Generation

Diagram: Custom Builder Classifications

```mermaid
graph LR
    subgraph "BuilderTypes"
        UNRANKED["Unranked Builder"]
        BROADCAST["Broadcast Builder"]
    end
    
    subgraph "UnrankedOperations"
        ABS["Abs"]
        CONV["Conv"]
        SOFTMAX["Softmax"]
        SQUEEZE["Squeeze"]
    end
    
    subgraph "BroadcastSameType"
        ADD["Add"]
        MUL["Mul"]
        DIV["Div"]
        SUB["Sub"]
    end
    
    subgraph "BroadcastBool"
        EQUAL["Equal"]
        GREATER["Greater"]
        LESS["Less"]
    end
    
    UNRANKED --> ABS
    UNRANKED --> CONV
    UNRANKED --> SOFTMAX
    UNRANKED --> SQUEEZE
    
    BROADCAST --> ADD
    BROADCAST --> MUL
    BROADCAST --> DIV
    BROADCAST --> SUB
    BROADCAST --> EQUAL
    BROADCAST --> GREATER
    BROADCAST --> LESS
```

**Custom Builders**: Different operation classes require specialized builder methods based on their output type characteristics.

Sources: [utils/gen_onnx_mlir.py:1-200](), [src/Dialect/ONNX/ONNXOps.td.inc:106-139]()

## Generated Artifacts

### TableGen Definitions (ONNXOps.td.inc)

The primary generated file is [src/Dialect/ONNX/ONNXOps.td.inc](). Each operation definition specifies traits, arguments, results, builders, and extra class declarations.

Example from [src/Dialect/ONNX/ONNXOps.td.inc:7-46]() for `ONNXAbsOp`:
- Operation name: `"Abs"`
- Traits: `Pure`, `DeclareOpInterfaceMethods<ShapeInferenceOpInterface>`, `DeclareOpInterfaceMethods<ShapeHelperOpInterface>`
- Custom builders for unranked tensor results
- Static methods: `getNumberOfOperands()`, `getNumberOfResults()`, `getTypeMap()`
- Shape helper method: `getShapeHelper()`

Sources: [src/Dialect/ONNX/ONNXOps.td.inc:7-46](), [src/Dialect/ONNX/ONNXOps.td.inc:106-139]()

### Operation Build Table

Diagram: OpBuildTable Map Structure

```mermaid
graph TB
    subgraph "OpBuildTableStructure"
        MAP["op_dialect_version_map_"]
        ENTRY1["Abs_13"]
        ENTRY2["Add_14"]
        ENTRY3["Clip_13_12_11_6"]
    end
    
    subgraph "UsageContext"
        IMPORT["FrontendDialectTransformer"]
        VERSION_CHECK["Version Validation"]
        OP_CREATION["Operation Creation"]
    end
    
    MAP --> ENTRY1
    MAP --> ENTRY2
    MAP --> ENTRY3
    ENTRY1 --> IMPORT
    ENTRY2 --> IMPORT
    ENTRY3 --> IMPORT
    IMPORT --> VERSION_CHECK
    VERSION_CHECK --> OP_CREATION
```

**Build Table**: Maps operation names to supported opset versions for frontend import validation.

Generated at [src/Builder/OpBuildTable.inc:1-153](), this file populates `op_dialect_version_map_` with version mappings.

Sources: [src/Builder/OpBuildTable.inc:1-153]()

### Generated C++ Code

After `mlir-tblgen` processes the TableGen definitions, it produces `ONNXOps.cpp.inc` which is included in [src/Dialect/ONNX/ONNXOps.cpp:74-75]().

Sources: [src/Dialect/ONNX/ONNXOps.cpp:74-75]()

## Operation Interfaces and Traits

### Generated Interface Methods

Each operation automatically receives interface method declarations for `ShapeInferenceOpInterface`, `ShapeHelperOpInterface`, `ResultTypeInferenceOpInterface`, and `HasOnnxSubgraphOpInterface`.

The generation adds these declarations via traits in the operation definition at [src/Dialect/ONNX/ONNXOps.td.inc:7-14]().

Sources: [src/Dialect/ONNX/ONNXOps.td.inc:7-46](), [src/Dialect/ONNX/ONNXOps.cpp:1-46]()

### Static Operation Metadata

Each generated operation includes static metadata methods at [src/Dialect/ONNX/ONNXOps.td.inc:27-37]().

Sources: [src/Dialect/ONNX/ONNXOps.td.inc:27-37](), [utils/gen_onnx_mlir.py:1-100]()

## Build System Integration

### CMake Targets

Diagram: CMake Build Integration for ONNX Dialect

```mermaid
graph TB
    subgraph "GenerationTargets"
        GEN_TARGET["OMONNXOpsIncTranslation"]
        GEN_SCRIPT["utils/gen_onnx_mlir.py"]
    end
    
    subgraph "TableGenTargets"
        TBLGEN_TARGET["OMONNXIncGen"]
        MLIR_TBLGEN["mlir-tblgen"]
    end
    
    subgraph "OutputFiles"
        TD_INC["ONNXOps.td.inc"]
        BUILD_INC["OpBuildTable.inc"]
        CPP_INC["ONNXOps.cpp.inc"]
    end
    
    subgraph "LibraryTarget"
        LIB["OMONNXOps"]
        CPP["ONNXOps.cpp"]
    end
    
    GEN_TARGET --> GEN_SCRIPT
    GEN_SCRIPT --> TD_INC
    GEN_SCRIPT --> BUILD_INC
    
    TD_INC --> TBLGEN_TARGET
    TBLGEN_TARGET --> MLIR_TBLGEN
    MLIR_TBLGEN --> CPP_INC
    
    CPP_INC --> LIB
    BUILD_INC --> LIB
    TD_INC --> LIB
    CPP --> LIB
```

**Build Integration**: CMake orchestrates the multi-stage generation process from Python script through TableGen to final C++ library.

Sources: [src/Conversion/ONNXToKrnl/CMakeLists.txt:1-109]()

### Regeneration Workflow

To regenerate operations after modifying the generator:
1. Modify [utils/gen_onnx_mlir.py]()
2. Rebuild in build directory via `make OMONNXOpsIncTranslation` and `make OMONNXOps`
3. Verify generated files in `src/Dialect/ONNX/` and `src/Builder/`
4. Update documentation via `make onnx-mlir-docs`

Sources: [utils/gen_onnx_mlir.py:1-10](), [src/Conversion/ONNXToKrnl/CMakeLists.txt:1-109]()

## Unsupported Operations

Operations without shape inference implementations are handled via stub implementations defined with the `UNSUPPORTED_OPS` macro at [src/Dialect/ONNX/ONNXOps.cpp:28-36]().

Sources: [src/Dialect/ONNX/ONNXOps.cpp:28-36]()

---

# Page: Shape Inference and Helpers

# Shape Inference and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DynamicDimensionAnalysis.md](docs/DynamicDimensionAnalysis.md)
- [src/Dialect/ONNX/ONNXDimAnalysis.cpp](src/Dialect/ONNX/ONNXDimAnalysis.cpp)
- [src/Dialect/ONNX/ONNXDimAnalysis.hpp](src/Dialect/ONNX/ONNXDimAnalysis.hpp)
- [src/Dialect/ONNX/ONNXOps/Additional/Custom.cpp](src/Dialect/ONNX/ONNXOps/Additional/Custom.cpp)
- [src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp](src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp)
- [src/Interface/ShapeHelperOpInterface.cpp](src/Interface/ShapeHelperOpInterface.cpp)
- [src/Interface/ShapeHelperOpInterface.hpp](src/Interface/ShapeHelperOpInterface.hpp)
- [test/mlir/accelerators/nnpa/analysis/dyn-dim-analysis.mlir](test/mlir/accelerators/nnpa/analysis/dyn-dim-analysis.mlir)
- [test/mlir/onnx/onnx_dim_analysis.mlir](test/mlir/onnx/onnx_dim_analysis.mlir)
- [test/mlir/onnx/onnx_shape_inference_error.mlir](test/mlir/onnx/onnx_shape_inference_error.mlir)
- [utils/AnalyzeShape.py](utils/AnalyzeShape.py)
- [utils/CheckONNXModel.py](utils/CheckONNXModel.py)
- [utils/IsolatePass.py](utils/IsolatePass.py)
- [utils/mlir_log_utils.py](utils/mlir_log_utils.py)

</details>



## Purpose and Scope

This document details the shape inference system, `ONNXOpShapeHelper` classes, `IndexExpr` symbolic shape abstractions, and dynamic dimension analysis (`DimAnalysis`) in ONNX-MLIR. Shape inference resolves tensor output dimensions at compile time, enabling memory allocation, loop bound generation, and accelerator code generation without relying on runtime evaluations.

---

## Shape Inference System Overview

The shape inference subsystem operates during ONNX model import and as a dedicated compiler optimization pass (`--shape-inference`). It bridges high-level frontend protobuf types (`onnx::TypeProto`) with MLIR ranked/unranked tensor types, populating shape information via operation-specific helpers.

### Code-to-Concept Bridge: Shape Inference Architecture

```mermaid
graph TB
    subgraph "Frontend Space"
        MODEL["onnx::ModelProto"]
        IMPORT["FrontendDialectTransformer"]
        TYPE_PROTO["onnx::TypeProto"]
    end
    
    subgraph "IR Optimization Space"
        PASS["ShapeInferencePass"]
        OP["Operation::inferShapes()"]
        HELPER["ONNXOpShapeHelper"]
    end
    
    subgraph "Lowering & Analysis Space"
        DIM_ANALYSIS["onnx_mlir::DimAnalysis"]
        INDEX_EXPR["onnx_mlir::IndexExpr"]
        MEMREF["MemRefType"]
    end
    
    MODEL --> TYPE_PROTO
    TYPE_PROTO --> IMPORT
    IMPORT --> OP
    OP --> PASS
    PASS --> HELPER
    HELPER --> DIM_ANALYSIS
    DIM_ANALYSIS --> INDEX_EXPR
    INDEX_EXPR --> MEMREF
```

**Sources:** [src/Builder/FrontendDialectTransformer.cpp:296-335](), [src/Dialect/ONNX/ONNXDimAnalysis.hpp:133-160]()

---

## ONNXOpShapeHelper Infrastructure

Every ONNX operation implementing shape computation defines a specialized shape helper derived from the abstract base struct `ONNXOpShapeHelper` declared in `[src/Interface/ShapeHelperOpInterface.hpp:30-157]()`. 

### Shape Helper Class Hierarchy and Methods

```mermaid
graph TB
    BASE["ONNXOpShapeHelper<br/>(src/Interface/ShapeHelperOpInterface.hpp)"]
    
    subgraph "Specialized Helpers"
        BROADCAST["ONNXBroadcastOpShapeHelper"]
        UNARY["ONNXUnaryOpShapeHelper"]
        MATMUL["ONNXMatMulOpShapeHelper"]
        POOL["ONNXGenericPoolOpShapeHelper"]
    end
    
    subgraph "Operations"
        ADD["ONNXAddOpShapeHelper"]
        ABS["ONNXAbsOpShapeHelper"]
        CONV["ONNXConvOpShapeHelper"]
    end
    
    BASE --> BROADCAST
    BASE --> UNARY
    BASE --> MATMUL
    BASE --> POOL
    
    BROADCAST --> ADD
    UNARY --> ABS
    POOL --> CONV
```

The base class manages the target `Operation`, input `ValueRange`, `IndexExprBuilder`, and `IndexExprScope`. Key interface methods include:
- `computeShape()`: Pure virtual method implemented by leaf helpers to calculate output dimensions (`[src/Interface/ShapeHelperOpInterface.hpp:100-100]()`).
- `computeShapeAndUpdateType()`: Invokes `computeShape()` and updates the MLIR operation result types (`[src/Interface/ShapeHelperOpInterface.hpp:109-114]()`).
- `getOutputDims(int n)`: Retrieves computed output dimensions as a `DimsExpr` reference (`[src/Interface/ShapeHelperOpInterface.hpp:118-127]()`).
- `setOutputDims()`: Merges inferred dimensions with existing types via `refineDims()` (`[src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp:77-137]()`).

**Sources:** [src/Interface/ShapeHelperOpInterface.hpp:30-157](), [src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp:77-172]()

---

## Dynamic Dimension Analysis (`DimAnalysis`)

When tensor dimensions are dynamic (`?`), determining whether two separate dynamic dimensions are equal at compile time is critical for skipping broadcast checks or offloading to hardware accelerators. The `DimAnalysis` class (`[src/Dialect/ONNX/ONNXDimAnalysis.hpp:31-178]`) evaluates dynamic dimension relationships across a `ModuleOp`.

### Analysis Algorithm and Data Structures

`DimAnalysis` operates via a fixed-point iteration algorithm consisting of two primary phases:
1. **Expand Phase**: Discovers equivalent dynamic dimensions using shape helpers or existing group assignments.
2. **Merge Phase**: Merges intersecting sets of dimension pairs (`DimT`, represented as `std::pair<Value, uint64_t>`) until stability is achieved.

```mermaid
graph TB
    subgraph "DimAnalysis Execution"
        START["DimAnalysis::DimAnalysis(ModuleOp)"]
        ANALYZE["DimAnalysis::analyze()"]
        EXPAND["Expand: Find same dynamic dims<br/>via ShapeHelper / DimGroup"]
        MERGE["Merge: Combine intersecting sets"]
        FIXED["Fixed Point Reached?"]
    end
    
    subgraph "Query Interfaces"
        SAME["DimAnalysis::sameDim()"]
        SYNDIM["DimAnalysis::sameDynDim()"]
        OFFSET["DimAnalysis::getDimOffset()"]
    end
    
    START --> ANALYZE
    ANALYZE --> EXPAND
    EXPAND --> MERGE
    MERGE --> FIXED
    FIXED -->|"No"| EXPAND
    FIXED -->|"Yes"| SAME
    FIXED -->|"Yes"| SYNDIM
    FIXED -->|"Yes"| OFFSET
```

The `--onnx-dim-analysis` pass exposes this functionality for debugging, emitting `onnx.DimGroup` operations in the IR to annotate equivalent axes (`[test/mlir/onnx/onnx_dim_analysis.mlir:1-19]()`, `[docs/DynamicDimensionAnalysis.md:1-139]()`).

**Sources:** [src/Dialect/ONNX/ONNXDimAnalysis.hpp:31-178](), [src/Dialect/ONNX/ONNXDimAnalysis.cpp:109-188](), [docs/DynamicDimensionAnalysis.md:1-139]()

---

## Index Expressions (`IndexExpr` and `DimsExpr`)

`IndexExpr` abstracts tensor dimension values, shielding shape computation logic from whether a dimension is a compile-time literal or a runtime value.

### IndexExpr Type Hierarchy

```mermaid
graph TB
    IE["IndexExpr"]
    
    subgraph "Subclasses"
        LIT["LiteralIndexExpr<br/>(Compile-time constant)"]
        AFF["AffineIndexExpr<br/>(Affine expression)"]
        NON_AFF["NonAffineIndexExpr<br/>(Arbitrary runtime value)"]
        DIM["DimIndexExpr<br/>(Tensor dimension value)"]
    end
    
    IE --> LIT
    IE --> AFF
    IE --> NON_AFF
    IE --> DIM
```

- **`DimsExpr`**: Defined as `llvm::SmallVector<IndexExpr, 4>`, holding the complete set of dimensions for a tensor.
- **`IndexExprBuilder`**: Generates and manipulates `IndexExpr` objects. During shape inference, `IndexExprBuilderForAnalysis` uses question marks for unknown values (`[src/Interface/ShapeHelperOpInterface.hpp:57-63]()`), while lowering passes use target-specific builders (e.g., `IndexExprBuilderForKrnl`) to emit active lowering IR.

**Sources:** [src/Dialect/Mlir/IndexExpr.hpp](), [src/Interface/ShapeHelperOpInterface.hpp:57-70]()

---

## Lowering Integration and Helper Usage

During the transition from ONNX operations to lower-level dialects (such as Krnl), shape helpers supply the exact dimension bounds needed for memory allocation and loop construction.

### Lowering Data Flow with Shape Helpers

```mermaid
graph LR
    subgraph "Conversion Phase"
        PATTERN["ConversionPattern::matchAndRewrite()"]
        OP["onnx.Add / onnx.MatMul"]
    end
    
    subgraph "Shape Helper Invocation"
        GET["op.getShapeHelper()"]
        COMPUTE["helper->computeShape()"]
        DIMS["helper->getOutputDims()"]
    end
    
    subgraph "Codegen Output"
        ALLOC["create.mem.alignedAlloc()"]
        LOOPS["create.krnl.iterate()"]
    end
    
    PATTERN --> OP
    OP --> GET
    GET --> COMPUTE
    COMPUTE --> DIMS
    DIMS --> ALLOC
    DIMS --> LOOPS
```

**Sources:** [src/Conversion/ONNXToKrnl/Math/Elementwise.cpp:78-106](), [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:55-113]()

---

# Page: Type System and Broadcasting

# Type System and Broadcasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Dialect/ONNX/ElementsAttr/BType.hpp](src/Dialect/ONNX/ElementsAttr/BType.hpp)
- [src/Dialect/ONNX/ElementsAttr/CMakeLists.txt](src/Dialect/ONNX/ElementsAttr/CMakeLists.txt)
- [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.cpp](src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.cpp)
- [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp](src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp)
- [src/Dialect/ONNX/ElementsAttr/ElementsAttrHelper.hpp](src/Dialect/ONNX/ElementsAttr/ElementsAttrHelper.hpp)
- [src/Dialect/ONNX/ONNXAttributes.cpp](src/Dialect/ONNX/ONNXAttributes.cpp)
- [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp](src/Dialect/ONNX/ONNXOps/Canonicalize.cpp)
- [src/Dialect/ONNX/ONNXOps/Canonicalize.td](src/Dialect/ONNX/ONNXOps/Canonicalize.td)
- [src/Dialect/ONNX/ONNXOps/Math/ElementwiseBroadcast.cpp](src/Dialect/ONNX/ONNXOps/Math/ElementwiseBroadcast.cpp)
- [src/Dialect/ONNX/ONNXOps/Math/ElementwiseUnary.cpp](src/Dialect/ONNX/ONNXOps/Math/ElementwiseUnary.cpp)
- [src/Dialect/ONNX/ONNXOps/OpHelper.cpp](src/Dialect/ONNX/ONNXOps/OpHelper.cpp)
- [src/Dialect/ONNX/ONNXOps/OpHelper.hpp](src/Dialect/ONNX/ONNXOps/OpHelper.hpp)
- [src/Support/Arrays.hpp](src/Support/Arrays.hpp)
- [test/mlir/onnx/onnx_canonicalization.mlir](test/mlir/onnx/onnx_canonicalization.mlir)
- [test/mlir/onnx/onnx_canonicalization_locations.mlir](test/mlir/onnx/onnx_canonicalization_locations.mlir)

</details>



This page documents the type system used in ONNX-MLIR's ONNX dialect, the attribute infrastructure including `ElementsAttr` and `DisposableElementsAttr`, type conversions to MLIR types, and broadcasting semantics for operations. For information about shape inference and how output shapes are computed, see page 2.2.

Sources: [src/Builder/FrontendDialectTransformer.cpp:296-380](), [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:37-87]()

## ONNX Type Categories

ONNX-MLIR supports four primary type categories from the ONNX specification, each represented differently in MLIR:

| ONNX TypeProto Category | MLIR Type | Purpose |
|------------------------|-----------|---------|
| `tensor_type` | `TensorType` (ranked or unranked) | Multi-dimensional arrays with element type |
| `sequence_type` | `mlir::SeqType` | Variable-length sequences of tensors |
| `optional_type` | `mlir::OptType` | Optional values that may be present or absent |
| (none) | `NoneType` | Absent/missing values |

The type conversion occurs in [src/Builder/FrontendDialectTransformer.cpp:364-380]() where `ImportType()` dispatches to specialized import functions based on the ONNX TypeProto category.

**ONNX Type Hierarchy**

```mermaid
graph TB
    TypeProto["onnx::TypeProto"]
    TensorProto["tensor_type<br/>TensorProto"]
    SequenceProto["sequence_type<br/>SequenceProto"]
    OptionalProto["optional_type<br/>OptionalProto"]
    
    RankedTensor["RankedTensorType<br/>(e.g., tensor<3x4xf32>)"]
    UnrankedTensor["UnrankedTensorType<br/>(e.g., tensor<*xf32>)"]
    SeqType["mlir::SeqType<br/>(e.g., !onnx.Seq<tensor<3xf32>>)"]
    OptType["mlir::OptType<br/>(e.g., !onnx.Opt<tensor<3xf32>>)"]
    NoneType["NoneType"]
    
    TypeProto --> TensorProto
    TypeProto --> SequenceProto
    TypeProto --> OptionalProto
    
    TensorProto --> RankedTensor
    TensorProto --> UnrankedTensor
    SequenceProto --> SeqType
    OptionalProto --> OptType
    
    NoType["(no type)"] --> NoneType
```

Sources: [src/Builder/FrontendDialectTransformer.cpp:296-380](), [src/Builder/FrontendDialectTransformer.cpp:258-278]()

## Element Type Mapping and BType

ONNX defines numerous element types, which are mapped to corresponding MLIR types. The numeric representation of basic data types in ONNX-MLIR is managed via the `BType` enumeration, which faithfully mirrors `onnx::TensorProto_DataType` [src/Dialect/ONNX/ElementsAttr/BType.hpp:26-31]().

**Commonly Used Element Types (`BType`)**

| ONNX Type Index (`BType`) | ONNX Type Name | MLIR TableGen Type | MLIR C++ Type |
|-------------------------|----------------|-------------------|---------------|
| 1 | `FLOAT` | `F32` | `Float32Type` |
| 2 | `UINT8` | `AnyUI8` | `IntegerType(8, unsigned)` |
| 3 | `INT8` | `AnyI8` | `IntegerType(8, signed)` |
| 6 | `INT32` | `AnyI32` | `IntegerType(32, signed)` |
| 7 | `INT64` | `AnyI64` | `IntegerType(64, signed)` |
| 9 | `BOOL` | `AnyI1` | `IntegerType(1)` |
| 10 | `FLOAT16` | `F16` | `Float16Type` |
| 11 | `DOUBLE` | `F64` | `Float64Type` |
| 16 | `BFLOAT16` | `BF16` | `BFloat16Type` |

**FP8 and 4-bit Integer Types**

| ONNX Type Index (`BType`) | ONNX Type Name | MLIR TableGen Type |
|-------------------------|----------------|-------------------|
| 17 | `FLOAT8E4M3FN` | `F8E4M3FN` |
| 18 | `FLOAT8E4M3FNUZ` | `F8E4M3FNUZ` |
| 19 | `FLOAT8E5M2` | `F8E5M2` |
| 20 | `FLOAT8E5M2FNUZ` | `F8E5M2FNUZ` |
| 21 | `UINT4` | `AnyUI4` |
| 22 | `INT4` | `AnyI4` |

Sources: [src/Dialect/ONNX/ElementsAttr/BType.hpp:31-73](), [utils/gen_onnx_mlir.py:631-680]()

## ElementsAttr and DisposableElementsAttr Attributes

For constant tensors and element attributes, ONNX-MLIR supports standard MLIR attributes alongside `DisposableElementsAttr`, a specialized, garbage-collectable alternative to `DenseElementsAttr` [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:41-43]().

### Key Features of DisposableElementsAttr
1. **Garbage Collection**: Memory can be heap-allocated or mmap'ed from a file via `MemoryBuffer` and is automatically released between compiler passes when no longer reachable from the operation graph [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:44-47]().
2. **Higher Precision Representation**: Data can be represented with higher precision (`WideNum`) than the underlying element data type to avoid cumulative precision loss during constant propagation [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:48-50]().
3. **Lazy Transformations**: Element-wise transformations can be recorded lazily as lambdas and materialized only on read [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:51-53]().
4. **Metadata Strides**: Tensors can be broadcast, reshaped, and transposed lazily using `strides` metadata without rewriting underlying data [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:54-58]().
5. **Interchangeability**: Helper functions allow working with `DisposableElementsAttr` and `DenseElementsAttr` interchangeably, with custom assembly printing integration [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:59-64]().

**Attribute Storage and Pool Architecture**

```mermaid
graph TB
    DisposableElementsAttr["DisposableElementsAttr"]
    DisposablePool["DisposablePool<br/>(Interface registered in ONNXDialect)"]
    Storage["DisposableElementsAttributeStorage<br/>(buffer, strides, transformer, btype)"]
    MemoryBuffer["llvm::MemoryBuffer<br/>(Heap or Mmap)"]
    DenseElementsAttr["DenseElementsAttr<br/>(via toDenseElementsAttr())"]
    
    DisposableElementsAttr --> Storage
    DisposablePool -->|Tracks & Garbage Collects| DisposableElementsAttr
    Storage --> MemoryBuffer
    DisposableElementsAttr -->|Interchangeable Conversion| DenseElementsAttr
```

Sources: [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:37-87](), [src/Dialect/ONNX/ONNXAttributes.cpp:110-116]()

## Type Conversion During Import

The `FrontendDialectTransformer` class orchestrates the conversion of ONNX models to MLIR. Type conversion occurs across specialized import functions:

**Type Import Pipeline**

```mermaid
graph LR
    ONNX["onnx::ModelProto"]
    ValueInfo["onnx::ValueInfoProto<br/>(inputs/outputs)"]
    TypeProto["onnx::TypeProto"]
    
    ImportType["ImportType()<br/>line 364"]
    ImportTensorType["ImportTensorType()<br/>line 296"]
    ImportSequenceType["ImportSequenceType()<br/>line 337"]
    ImportOptionalType["ImportOptionalType()<br/>line 354"]
    
    MLIRType["mlir::Type<br/>(RankedTensorType,<br/>UnrankedTensorType,<br/>SeqType, OptType)"]
    
    ONNX --> ValueInfo
    ValueInfo --> TypeProto
    TypeProto --> ImportType
    ImportType --> ImportTensorType
    ImportType --> ImportSequenceType
    ImportType --> ImportOptionalType
    ImportTensorType --> MLIRType
    ImportSequenceType --> MLIRType
    ImportOptionalType --> MLIRType
```

Sources: [src/Builder/FrontendDialectTransformer.cpp:154-179](), [src/Builder/FrontendDialectTransformer.cpp:296-380]()

### Tensor, Sequence, and Optional Type Conversions
- **Tensors**: Ranked tensor dimensions map `dim_value > 0` to concrete dimensions, while missing or negative dimensions become `ShapedType::kDynamic` (-1). Unranked tensors map to `UnrankedTensorType` [src/Builder/FrontendDialectTransformer.cpp:296-335]().
- **Sequences**: Variable-length lists of tensors map to `mlir::SeqType` with dynamic length (`-1`) [src/Builder/FrontendDialectTransformer.cpp:337-352]().
- **Optionals**: Wraps nested types using `mlir::OptType` via recursive `ImportType()` calls [src/Builder/FrontendDialectTransformer.cpp:354-362]().

Sources: [src/Builder/FrontendDialectTransformer.cpp:296-362]()

## Broadcasting Semantics

ONNX-MLIR implements Numpy-style multidirectional broadcasting for binary and variadic elementwise operations. Broadcasting allows operations between tensors of different but compatible shapes by automatically expanding dimensions.

### Broadcasting Rules
1. **Right-align dimensions**: Compare shapes from right to left (trailing dimensions first).
2. **Dimension compatibility**: Two dimensions are compatible if they are equal or if one of them is 1.
3. **Dimension expansion**: Size-1 dimensions are conceptually replicated to match the other operand.
4. **Rank extension**: If ranks differ, the smaller-rank tensor is prepended with size-1 dimensions.

**Broadcasting Dimension Alignment**

```mermaid
graph TB
    A["Tensor A: 3x1x5<br/>(rank 3)"]
    B["Tensor B: 1x4x5<br/>(rank 3)"]
    Align["Align from right:<br/>dim 2: 5 == 5 ✓<br/>dim 1: 1 vs 4 ✓<br/>dim 0: 3 vs 1 ✓"]
    Result["Result: 3x4x5"]
    
    A --> Align
    B --> Align
    Align --> Result
    
    A2["Tensor C: 5<br/>(rank 1)"]
    B2["Tensor D: 3x4x5<br/>(rank 3)"]
    Align2["Extend rank:<br/>C becomes 1x1x5<br/>dim 2: 5 == 5 ✓<br/>dim 1: 1 vs 4 ✓<br/>dim 0: 1 vs 3 ✓"]
    Result2["Result: 3x4x5"]
    
    A2 --> Align2
    B2 --> Align2
    Align2 --> Result2
```

Sources: [test/mlir/onnx/onnx_shape_inference.mlir:110-122](), [src/Dialect/ONNX/ONNXOps.cpp:47-66]()

### Type Broadcasting Implementation
The `getBroadcastedRankedType()` function computes the broadcasted result type for operations [src/Dialect/ONNX/ONNXOps.cpp:47-66](). Operations that support broadcasting use custom builders defined via TableGen and Python generation scripts to automatically infer output types at construction time [utils/gen_onnx_mlir.py:538-552]().

Sources: [src/Dialect/ONNX/ONNXOps.cpp:47-66](), [utils/gen_onnx_mlir.py:538-552]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Accelerators/Accelerator.cpp](src/Accelerators/Accelerator.cpp)
- [src/Accelerators/Accelerator.hpp](src/Accelerators/Accelerator.hpp)
- [src/Accelerators/CMakeLists.txt](src/Accelerators/CMakeLists.txt)
- [src/Accelerators/NNPA/NNPAAccelerator.hpp](src/Accelerators/NNPA/NNPAAccelerator.hpp)
- [src/Compiler/CMakeLists.txt](src/Compiler/CMakeLists.txt)
- [src/Compiler/CompilerOptions.cpp](src/Compiler/CompilerOptions.cpp)
- [src/Compiler/CompilerOptions.hpp](src/Compiler/CompilerOptions.hpp)
- [src/Compiler/CompilerPasses.cpp](src/Compiler/CompilerPasses.cpp)
- [src/Compiler/CompilerPasses.hpp](src/Compiler/CompilerPasses.hpp)
- [src/Compiler/CompilerUtils.cpp](src/Compiler/CompilerUtils.cpp)
- [src/Dialect/ONNX/Transforms/InstrumentONNXSignaturePass.cpp](src/Dialect/ONNX/Transforms/InstrumentONNXSignaturePass.cpp)
- [src/Pass/Passes.hpp](src/Pass/Passes.hpp)
- [src/Tools/onnx-mlir-opt/CMakeLists.txt](src/Tools/onnx-mlir-opt/CMakeLists.txt)
- [src/Tools/onnx-mlir-opt/RegisterPasses.cpp](src/Tools/onnx-mlir-opt/RegisterPasses.cpp)
- [src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp](src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp)
- [src/Tools/onnx-mlir-reduce/CMakeLists.txt](src/Tools/onnx-mlir-reduce/CMakeLists.txt)
- [src/Tools/onnx-mlir-reduce/onnx-mlir-reduce.cpp](src/Tools/onnx-mlir-reduce/onnx-mlir-reduce.cpp)
- [src/Transform/CMakeLists.txt](src/Transform/CMakeLists.txt)
- [src/onnx-mlir.cpp](src/onnx-mlir.cpp)
- [test/mlir/driver/compile_phases.mlir](test/mlir/driver/compile_phases.mlir)
- [test/mlir/driver/static_quantization.mlir](test/mlir/driver/static_quantization.mlir)

</details>



The purpose of this page is to provide a high-level overview of the complete compilation flow in `onnx-mlir`, starting from ONNX model input, passing through optimization and lowering stages, and culminating in executable output. As a parent page, this document summarizes major architectural components and links to dedicated child pages for deep technical details.

Sources: [src/Compiler/CompilerUtils.cpp:1-57](), [src/onnx-mlir.cpp:1-164]()

```mermaid
flowchart TD
    subgraph Pipeline ["Compilation Pipeline Flow"]
        direction LR
        in["ONNX Model"] --> import["3.1 ONNX Model Import"]
        import --> passes["3.3 Pass Management & Opts"]
        passes --> driver["3.2 Compiler Driver"]
        driver --> exec["Executable Output"]
    end
    lib["3.4 Compiler as Library"] -.-> import
```
Sources: [src/onnx-mlir.cpp:115-164](), [src/Compiler/CompilerPasses.cpp:83-106]()

---

## Overview of the Compilation Flow

The `onnx-mlir` compiler transforms machine learning models defined in the ONNX format into optimized native binaries, shared libraries, or integration packages (such as JNI/JAR files). The compiler driver orchestrates this through several distinct phases: loading the model, running optimization passes across multiple MLIR dialects (ONNX, Krnl, Affine, SCF, LLVM), translating to LLVM IR, and invoking system tools (`opt` and `llc`) to emit code.

Sources: [src/onnx-mlir.cpp:115-164](), [src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp:122-196]()

---

## 3.1 ONNX Model Import

The compilation pipeline begins by parsing ONNX protobuf models and translating them into MLIR operations within the ONNX dialect. This stage handles external data loading, setting up entry functions, and applying model input shape overrides or dimension parameterizations.

For details, see [ONNX Model Import](#3.1).

Sources: [src/Compiler/CompilerUtils.cpp:163-194](), [src/onnx-mlir.cpp:115-128]()

---

## 3.2 Compiler Driver and Options

The command-line interface is driven by `onnx-mlir`, alongside companion utilities like `onnx-mlir-opt`, `onnx-mlir-reduce`, and language server tools. These drivers parse configuration files, handle environment variables (such as `ONNX_MLIR_FLAGS`), manage compilation emission targets (`--EmitObj`, `--EmitLib`, `--EmitJNI`), and govern verbosity and output preservation.

For details, see [Compiler Driver and Options](#3.2).

Sources: [src/Compiler/CompilerOptions.cpp:30-118](), [src/onnx-mlir.cpp:29-65]()

---

## 3.3 Pass Management

Transformation and lowering logic is managed through the MLIR `PassManager` architecture. This infrastructure registers and sequences optimization passes, handles pass configurations, and implements dual compilation paths—such as the traditional Krnl-based lowering versus selective Linalg-based conversion paths.

For details, see [Pass Management](#3.3).

Sources: [src/Compiler/CompilerPasses.cpp:56-118](), [src/Pass/Passes.hpp:30-146]()

---

## 3.4 Embedding the Compiler as a Library

Beyond command-line usage, `onnx-mlir` exposes C and C++ compiler APIs (`include/onnx-mlir/Compiler/OnnxMlirCompiler.h` and `OMCompilerTypes.h`) centered around functions like `OMCompile`, allowing host applications to embed the compilation pipeline directly. Python bindings also wrap these interfaces for runtime model compilation.

For details, see [Embedding the Compiler as a Library](#3.4).

Sources: [src/Compiler/CompilerOptions.hpp:18-62](), [src/Compiler/CMakeLists.txt:181-195]()

---

# Page: ONNX Model Import

# ONNX Model Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/LocationInfo.md](docs/LocationInfo.md)
- [src/Builder/FrontendDialectHelper.cpp](src/Builder/FrontendDialectHelper.cpp)
- [src/Builder/FrontendDialectHelper.hpp](src/Builder/FrontendDialectHelper.hpp)
- [src/Builder/FrontendDialectTransformer.cpp](src/Builder/FrontendDialectTransformer.cpp)
- [src/Builder/FrontendDialectTransformer.hpp](src/Builder/FrontendDialectTransformer.hpp)
- [src/Builder/ModelInputShaper.cpp](src/Builder/ModelInputShaper.cpp)
- [src/Builder/ModelInputShaper.hpp](src/Builder/ModelInputShaper.hpp)
- [src/Builder/SymbolTable.hpp](src/Builder/SymbolTable.hpp)
- [test/mlir/driver/shape_information_set_batch_size.mlir](test/mlir/driver/shape_information_set_batch_size.mlir)
- [test/mlir/onnx/parse/external_data_traversal.json](test/mlir/onnx/parse/external_data_traversal.json)
- [test/mlir/onnx/parse/external_data_traversal_v2.json](test/mlir/onnx/parse/external_data_traversal_v2.json)
- [test/mlir/onnx/parse/external_data_traversal_v3.json](test/mlir/onnx/parse/external_data_traversal_v3.json)

</details>



## Purpose and Scope

This document describes the ONNX model import system, which serves as the frontend of the ONNX-MLIR compiler. The import system parses ONNX protobuf models (.onnx files) and transforms them into MLIR's ONNX dialect operations. This is the first stage of the compilation pipeline that converts external ONNX models into the compiler's internal intermediate representation.

For information about the ONNX dialect operations themselves, see [ONNX Dialect](#2). For compiler driver configuration and pass management that occurs after import, see [Compiler Driver and Options](#3.2) and [Pass Management](#3.3).

**Sources:** `[src/Builder/FrontendDialectTransformer.cpp:1-20]()`, `[src/Builder/FrontendDialectTransformer.hpp:1-113]()`

## Overview

The import process transforms an ONNX model through several stages:

1. **Parse ONNX Protobuf**: Read the ONNX model from file or memory buffer
2. **Extract Metadata**: Gather opset versions, model-local functions, and type information
3. **Import Graph Structure**: Convert nodes, initializers, inputs, and outputs
4. **Convert Types**: Map ONNX types to MLIR types (tensors, sequences, optionals)
5. **Create Operations**: Build MLIR operations from ONNX nodes using specialized handlers
6. **Handle Subgraphs**: Recursively import control flow subgraphs as MLIR regions
7. **Establish Symbol Mapping**: Link ONNX tensor names to MLIR values
8. **Track Locations**: Preserve debugging information for error reporting

```mermaid
graph TB
    subgraph "Input Sources"
        ONNX_FILE["ONNX File (.onnx)"]
        ONNX_BUFFER["Memory Buffer (void*)"]
        MODEL_PROTO["ModelProto (onnx::ModelProto)"]
    end
    
    subgraph "Entry Points"
        IMPORT_FILE["ImportFrontendModelFile"]
        IMPORT_ARRAY["ImportFrontendModelArray"]
        IMPORT_PROTO["ImportFrontendModel"]
    end
    
    subgraph "Configuration"
        IMPORT_OPTS["ImportOptions: useOnnxModelTypes, shapeInformation, dimParams, externalDataDir, verboseOutput"]
    end
    
    subgraph "Core Import Engine"
        FRONTEND_IMPL["FrontendGenImpl"]
        OPSET_MAP["OpsetImportsMap"]
        FUNCTIONS_MAP["ModelLocalFunctionsMap"]
        SYMBOL_MAP["ValueSymbolMapping"]
        TYPE_MAP["SymbolToOnnxTypeMapping"]
    end
    
    subgraph "Conversion Process"
        IMPORT_GRAPH["importGraph"]
        IMPORT_NODE["ImportNode"]
        IMPORT_TENSOR["ImportTensor"]
        IMPORT_TYPE["ImportType"]
        IMPORT_ATTRS["ImportNodeAttributes"]
    end
    
    subgraph "Output"
        MODULE_OP["ModuleOp"]
        FUNC_OP["func.func"]
        ONNX_OPS["ONNX Dialect Operations"]
    end
    
    ONNX_FILE --> IMPORT_FILE
    ONNX_BUFFER --> IMPORT_ARRAY
    MODEL_PROTO --> IMPORT_PROTO
    
    IMPORT_FILE --> FRONTEND_IMPL
    IMPORT_ARRAY --> FRONTEND_IMPL
    IMPORT_PROTO --> FRONTEND_IMPL
    
    IMPORT_OPTS -.configures.-> FRONTEND_IMPL
    
    FRONTEND_IMPL --> OPSET_MAP
    FRONTEND_IMPL --> FUNCTIONS_MAP
    FRONTEND_IMPL --> SYMBOL_MAP
    FRONTEND_IMPL --> TYPE_MAP
    
    FRONTEND_IMPL --> IMPORT_GRAPH
    IMPORT_GRAPH --> IMPORT_NODE
    IMPORT_GRAPH --> IMPORT_TENSOR
    IMPORT_NODE --> IMPORT_TYPE
    IMPORT_NODE --> IMPORT_ATTRS
    
    IMPORT_GRAPH --> MODULE_OP
    MODULE_OP --> FUNC_OP
    FUNC_OP --> ONNX_OPS
```

**Sources:** `[src/Builder/FrontendDialectTransformer.cpp:154-179]()`, `[src/Builder/FrontendDialectTransformer.hpp:39-76]()`

## Import Entry Points

The frontend provides three public entry points for importing ONNX models, defined in `[src/Builder/FrontendDialectTransformer.hpp:79-106]()`:

| Function | Input | Description | Return |
|----------|-------|-------------|--------|
| `ImportFrontendModelFile` | `llvm::StringRef model_fname` | Import from .onnx file path | Error code (0 = success) |
| `ImportFrontendModelArray` | `const void* onnxBuffer, int bufferSize` | Import from memory buffer | Error code (0 = success) |
| `ImportFrontendModel` | `const onnx::ModelProto& model` | Import from parsed protobuf | void (populates module reference) |

All three functions accept:
- `mlir::MLIRContext& context`: MLIR context for operation creation
- `mlir::OwningOpRef<mlir::ModuleOp>& module`: Output parameter for generated module
- `ImportOptions options`: Configuration options (optional, defaults to empty)

The file and array variants additionally accept:
- `std::string* errorMessage`: Output parameter for error messages

**Sources:** `[src/Builder/FrontendDialectTransformer.hpp:85-106]()`

## ImportOptions Configuration and Input Shape Overrides

The `ImportOptions` structure controls the import behavior. All fields have default values making it suitable for basic usage without configuration.

```mermaid
graph LR
    subgraph "ImportOptions Structure"
        VERBOSE["verboseOutput"]
        USE_TYPES["useOnnxModelTypes"]
        INVOKE_CONV["invokeOnnxVersionConverter"]
        ALLOW_SORT["allowSorting"]
        SHAPE_INFO["shapeInformation"]
        DIM_PARAMS["dimParams"]
        EXT_DATA["externalDataDir"]
        FUNCS_DECOMP["functionsToDecompose"]
    end
    
    VERBOSE -.affects.-> LOGGING["Prints parameter count statistics"]
    USE_TYPES -.affects.-> TYPE_SYS["Uses ONNX model types vs inference"]
    SHAPE_INFO -.affects.-> INPUT_SHAPE["Overrides input tensor shapes via ModelInputShaper"]
    DIM_PARAMS -.affects.-> DIM_PARAMS_OUT["Adds dim_param attributes"]
    EXT_DATA -.affects.-> TENSOR_LOAD["Loads external tensor data"]
```

### Configuration Fields

- **`verboseOutput`**: When true, prints the total number of elements in initializers (approximates parameter count) `[src/Builder/FrontendDialectTransformer.cpp:169-177]()`.
- **`useOnnxModelTypes`**: When true, uses type information from the ONNX model's ValueInfoProto for intermediate values `[src/Builder/FrontendDialectTransformer.hpp:42-46]()`.
- **`invokeOnnxVersionConverter`**: Enables ONNX version conversion for older models `[src/Builder/FrontendDialectTransformer.hpp:47]()`.
- **`allowSorting`**: Controls topological sorting of nodes during import `[src/Builder/FrontendDialectTransformer.hpp:48]()`.
- **`shapeInformation`**: Specifies custom shapes for graph inputs. Format: `"input_id:dim,dim,dim|input_id:dim,dim,dim"`. Example: `"0:3,4,5|1:10,5"` sets arg0 to shape `[3,4,5]` and arg1 to `[10,5]` `[src/Builder/FrontendDialectTransformer.hpp:49-58]()`. Managed via `ModelInputShaper` `[src/Builder/ModelInputShaper.hpp:58-98]()`.
- **`dimParams`**: Specifies symbolic dimension parameters for dynamic shapes `[src/Builder/FrontendDialectTransformer.hpp:59-70]()`.
- **`externalDataDir`**: Directory path for loading external tensor data when tensors use external storage `[src/Builder/FrontendDialectTransformer.hpp:71-73]()`.
- **`functionsToDecompose`**: List of ONNX function names to decompose during import `[src/Builder/FrontendDialectTransformer.hpp:75]()`.

### ModelInputShaper and Environment Overrides

Input shapes can also be forced dynamic at runtime via the environment variable `IMPORTER_FORCE_DYNAMIC` parsed by `ModelInputShaper` `[src/Builder/ModelInputShaper.cpp:28-54]()`. The BNF grammar for `IMPORTER_FORCE_DYNAMIC` is defined as:

```
<ImportForceDynamicExpr> ::= `'` <expr> `'`
                  <expr> ::= <inputString> | <inputString> `|` <expr>
            <inputString> ::= <inputIndex> `:` <dimString>
             <dimString> ::= <dimIndex> | <dimIndex> `,` <dimString>
            <inputIndex> ::= <index>
              <dimIndex> ::= <index>
                 <index> ::= -1 | <number>
```

Value `-1` (`ModelInputShaper::kUserDynamic` or `ModelInputShaper::kUserAllInputs`) represents all inputs or all dimensions with the highest priority `[src/Builder/ModelInputShaper.hpp:60-64]`, `[src/Builder/ModelInputShaper.cpp:82-89]()`.

**Sources:** `[src/Builder/FrontendDialectTransformer.hpp:42-76]`, `[src/Builder/ModelInputShaper.hpp:58-98]`, `[src/Builder/ModelInputShaper.cpp:28-123]()`

## External Data Handling and Security

When ONNX models store initializer weights externally (`dataLocation == EXTERNAL`), `readExternalData_LE` in `[src/Builder/FrontendDialectHelper.cpp:51-125]()` loads the tensor data from disk. 

```mermaid
graph TB
    START["onnxTensorProtoToElmAttr"]
    CHECK_EXT{"Has external data?"}
    READ_EXT["readExternalData_LE"]
    
    VALIDATE_REL["Verify path is relative<br/>(no absolute paths)"]
    VALIDATE_UP["Verify no '..' traversal components"]
    VALIDATE_SYM["Verify not a symlink<br/>(CVE-2026-27489)"]
    VALIDATE_HARD["Verify not a hardlink<br/>(CVE-2026-34446)"]
    
    GET_SLICE["llvm::MemoryBuffer::getFileSlice"]
    BUILD_ATTR["Build ElementsAttr"]
    
    START --> CHECK_EXT
    CHECK_EXT -->|yes| READ_EXT
    READ_EXT --> VALIDATE_REL
    VALIDATE_REL --> VALIDATE_UP
    VALIDATE_UP --> VALIDATE_SYM
    VALIDATE_SYM --> VALIDATE_HARD
    VALIDATE_HARD --> GET_SLICE
    GET_SLICE --> BUILD_ATTR
    CHECK_EXT -->|no| BUILD_ATTR
```

### Security Validations

To protect against path traversal attacks and arbitrary file reads, strict security checks are enforced prior to file opening:
1. **Relative Path Check**: Absolute paths in external data locations are rejected `[src/Builder/FrontendDialectHelper.cpp:74-78]()`.
2. **Up-Directory Stripping/Rejection**: Up-directory components (`..`) are disallowed and trigger an assertion error `[src/Builder/FrontendDialectHelper.cpp:79-87]()` (tested via `[test/mlir/onnx/parse/external_data_traversal.json]`, `[test/mlir/onnx/parse/external_data_traversal_v2.json]`, `[test/mlir/onnx/parse/external_data_traversal_v3.json]()`).
3. **Symlink and Hardlink Protection**: Symlinks (`[src/Builder/FrontendDialectHelper.cpp:97-102]()`) and hardlinks (`[src/Builder/FrontendDialectHelper.cpp:108-115]()`) are explicitly rejected to mitigate CVE-2026-27489 and CVE-2026-34446.

**Sources:** `[src/Builder/FrontendDialectHelper.cpp:38-125]`, `[test/mlir/onnx/parse/external_data_traversal.json:1-59]()`

## FrontendGenImpl: Core Import Engine

The `FrontendGenImpl` class is the internal implementation that orchestrates the entire import process. It is instantiated and used by the public entry points `[src/Builder/FrontendDialectTransformer.cpp:154-179]()`.

**Key Data Members:**
- `context_`: `MLIRContext&` for creating operations and types `[src/Builder/FrontendDialectTransformer.cpp:183]()`
- `module_`: `ModuleOp` output module `[src/Builder/FrontendDialectTransformer.cpp:184]()`
- `builder_`: `OpBuilder` for building operations `[src/Builder/FrontendDialectTransformer.cpp:185]()`
- `frontend_symbols_`: `ValueSymbolMapping` mapping ONNX tensor names to MLIR Values `[src/Builder/FrontendDialectTransformer.cpp:195]()`
- `modelInputShaper_`: `ModelInputShaper` handling shape overrides `[src/Builder/FrontendDialectTransformer.cpp:199]()`

**Sources:** `[src/Builder/FrontendDialectTransformer.cpp:154-218]()`

## Type System Conversion

The import system converts ONNX types to MLIR types via `ImportTensorType`, `ImportSequenceType`, and `ImportOptionalType` `[src/Builder/FrontendDialectTransformer.cpp:296-380]()`. ONNX element type integers map to corresponding MLIR standard and builtin types (`f32`, `i1`, `si64`, etc.).

**Sources:** `[src/Builder/FrontendDialectTransformer.cpp:296-380]()`

## Node Import Process

Operations are imported using a dispatch map (`import_handler_map_`) that routes specific op types to custom handlers or falls back to generic operation building `[src/Builder/FrontendDialectTransformer.cpp:159]`, `[753-884]()`.

**Sources:** `[src/Builder/FrontendDialectTransformer.cpp:753-884]()`

## Attribute Conversion

Attributes are translated using `convertOnnxAttributeProtoToMlirNamedAttribute()` converting ONNX attribute protos into MLIR `NamedAttribute` instances `[src/Builder/FrontendDialectTransformer.cpp:392-437]()`.

**Sources:** `[src/Builder/FrontendDialectTransformer.cpp:392-456]()`

## Subgraph Handling

Operations containing control flow subgraphs (e.g., `Loop`, `If`, `Scan`) utilize `importGraph` recursively to populate nested MLIR regions under `HasOnnxSubgraphOpInterface` operations `[src/Builder/FrontendDialectTransformer.cpp:492-620]()`. Symbol scoping is managed via `pushScope` and `popScope` `[src/Builder/FrontendDialectTransformer.cpp:494-495]`, `[617-618]()`.

**Sources:** `[src/Builder/FrontendDialectTransformer.cpp:492-620]()`

## Symbol and Value Mapping

The system uses `ValueSymbolMapping` (`SymbolMapping<Value>`) to track mappings between ONNX string names and SSA `Value` instances across scopes `[src/Builder/SymbolTable.hpp:67-111]()`, `[src/Builder/FrontendDialectTransformer.cpp:195]()`.

**Sources:** `[src/Builder/SymbolTable.hpp:67-111]`, `[src/Builder/FrontendDialectTransformer.cpp:249-256]()`

## Location Tracking

Location tracking assigns `NameLoc` or `UnknownLoc` to operations based on node names or `onnx_node_name` string attributes `[src/Builder/FrontendDialectTransformer.cpp:219-228]`, `[451-454]`, `[docs/LocationInfo.md:1-85]()`.

**Sources:** `[src/Builder/FrontendDialectTransformer.cpp:219-228]`, `[docs/LocationInfo.md:1-85]()`

## Initializer and Constant Import

Initializers are loaded via `onnxTensorProtoToElmAttr`, incorporating external data verification checks and registered as `ONNXConstantOp` instances `[src/Builder/FrontendDialectTransformer.cpp:280-289]`, `[src/Builder/FrontendDialectHelper.cpp:26-29]()`.

**Sources:** `[src/Builder/FrontendDialectTransformer.cpp:280-289]`, `[src/Builder/FrontendDialectHelper.cpp:26-29]()`

## Summary

The ONNX model import system provides a robust frontend for translating ONNX protobuf models into MLIR representation with built-in shape overrides, secure external data resolution, and comprehensive location and symbol handling.

**Sources:** `[src/Builder/FrontendDialectTransformer.cpp:1-1500]`, `[src/Builder/FrontendDialectHelper.cpp:1-318]()`

---

# Page: Compiler Driver and Options

# Compiler Driver and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Accelerators/Accelerator.cpp](src/Accelerators/Accelerator.cpp)
- [src/Accelerators/Accelerator.hpp](src/Accelerators/Accelerator.hpp)
- [src/Accelerators/CMakeLists.txt](src/Accelerators/CMakeLists.txt)
- [src/Accelerators/NNPA/NNPAAccelerator.hpp](src/Accelerators/NNPA/NNPAAccelerator.hpp)
- [src/Compiler/CMakeLists.txt](src/Compiler/CMakeLists.txt)
- [src/Compiler/CompilerOptions.cpp](src/Compiler/CompilerOptions.cpp)
- [src/Compiler/CompilerOptions.hpp](src/Compiler/CompilerOptions.hpp)
- [src/Compiler/CompilerPasses.cpp](src/Compiler/CompilerPasses.cpp)
- [src/Compiler/CompilerPasses.hpp](src/Compiler/CompilerPasses.hpp)
- [src/Compiler/CompilerUtils.cpp](src/Compiler/CompilerUtils.cpp)
- [src/Dialect/ONNX/Transforms/InstrumentONNXSignaturePass.cpp](src/Dialect/ONNX/Transforms/InstrumentONNXSignaturePass.cpp)
- [src/Pass/Passes.hpp](src/Pass/Passes.hpp)
- [src/Tools/CMakeLists.txt](src/Tools/CMakeLists.txt)
- [src/Tools/inspect-so/CMakeLists.txt](src/Tools/inspect-so/CMakeLists.txt)
- [src/Tools/inspect-so/InspectSo.cpp](src/Tools/inspect-so/InspectSo.cpp)
- [src/Tools/lrodata-script/CMakeLists.txt](src/Tools/lrodata-script/CMakeLists.txt)
- [src/Tools/lrodata-script/s390x-lrodata.ld](src/Tools/lrodata-script/s390x-lrodata.ld)
- [src/Tools/onnx-lsp-server/CMakeLists.txt](src/Tools/onnx-lsp-server/CMakeLists.txt)
- [src/Tools/onnx-lsp-server/onnx-lsp-server.cpp](src/Tools/onnx-lsp-server/onnx-lsp-server.cpp)
- [src/Tools/onnx-mlir-opt/CMakeLists.txt](src/Tools/onnx-mlir-opt/CMakeLists.txt)
- [src/Tools/onnx-mlir-opt/RegisterPasses.cpp](src/Tools/onnx-mlir-opt/RegisterPasses.cpp)
- [src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp](src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp)
- [src/Tools/onnx-mlir-reduce/CMakeLists.txt](src/Tools/onnx-mlir-reduce/CMakeLists.txt)
- [src/Tools/onnx-mlir-reduce/onnx-mlir-reduce.cpp](src/Tools/onnx-mlir-reduce/onnx-mlir-reduce.cpp)
- [src/Transform/CMakeLists.txt](src/Transform/CMakeLists.txt)
- [src/Version/CMakeLists.txt](src/Version/CMakeLists.txt)
- [src/Version/Version.cpp](src/Version/Version.cpp)
- [src/Version/Version.hpp](src/Version/Version.hpp)
- [src/onnx-mlir.cpp](src/onnx-mlir.cpp)
- [test/mlir/driver/compile_phases.mlir](test/mlir/driver/compile_phases.mlir)
- [test/mlir/driver/llvm.ident.mlir](test/mlir/driver/llvm.ident.mlir)
- [test/mlir/driver/static_quantization.mlir](test/mlir/driver/static_quantization.mlir)
- [test/mlir/driver/version.mlir](test/mlir/driver/version.mlir)

</details>



This page documents the `onnx-mlir` command-line driver, associated developer tools (`onnx-mlir-opt`, `onnx-mlir-reduce`, `onnx-lsp-server`), the comprehensive set of compiler options, emission targets, and environment variables.

## Purpose and Scope

This documentation covers:
- The `onnx-mlir` compiler executable and companion utility tools (`onnx-mlir-opt`, `onnx-mlir-reduce`, `onnx-lsp-server`)
- Supported emission targets and output formats
- Option organization using LLVM's command-line infrastructure (`llvm::cl`)
- Environment variable configuration (`ONNX_MLIR_FLAGS`)
- Programmatic compiler APIs and option processing workflows

Sources: `[src/Compiler/CompilerOptions.cpp:1-118]()`, `[src/onnx-mlir.cpp:29-164]()`, `[src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp:122-228]()`

## Command-Line Drivers and Tools

The ONNX-MLIR toolchain provides several binaries for compilation, pass testing, IR reduction, and language server support:

1. **`onnx-mlir`**: The primary compiler driver responsible for ingesting ONNX models or MLIR modules, applying optimization pipelines, lowering through Krnl to LLVM IR, and emitting target objects, libraries, or archives [src/onnx-mlir.cpp:29-164]().
2. **`onnx-mlir-opt`**: A modular optimizer and pass-testing driver patterned after `mlir-opt`. It allows running arbitrary pass pipelines on ONNX, Krnl, or lower-level MLIR dialects [src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp:122-228]().
3. **`onnx-mlir-reduce`**: A test-case reduction tool used to shrink failing MLIR test inputs while preserving compiler diagnostic behaviors.
4. **`onnx-lsp-server`**: A Language Server Protocol implementation providing IDE support (syntax checking, navigation, diagnostic reporting) for ONNX and ONNX-MLIR dialects.

### Basic Usage of `onnx-mlir`

```bash
onnx-mlir [options] <input file>
```

Accepted input formats include `.onnx` (protobuf), `.onnxtext`, `.json`, `.mlir`, and `-` (standard input).

Sources: `[src/onnx-mlir.cpp:29-164]()`, `[src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp:122-228]()`

## Emission Targets

The `emissionTarget` option controls the compilation stopping point and output representation:

| Emission Target | Description | Output Extension |
|----------------|-------------|------------------|
| `EmitONNXBasic` | ONNX operations without shape inference | `.onnx.mlir` |
| `EmitONNXIR` | ONNX dialect with inferred shapes | `.onnx.mlir` |
| `EmitMLIR` | MLIR built-in / lowered transformation dialect | `.onnx.mlir` |
| `EmitLLVMIR` | LLVM dialect / LLVM IR representation | `.onnx.mlir` or `.ll` |
| `EmitObj` | Native object file | `.o` / `.obj` |
| `EmitLib` | Shared library (default) | `.so` / `.dll` / `.dylib` |
| `EmitJNI` | Archive package containing JNI bindings | `.jar` |

Sources: `[src/Compiler/CompilerOptions.cpp:61-61]()`, `[src/Compiler/CompilerOptions.hpp:127-127]()`

## Compiler Driver Architecture

The following diagram illustrates how the `onnx-mlir` driver (`src/onnx-mlir.cpp`) initializes contexts, parses arguments, processes input models via `processInputFile()`, and invokes `compileModule()` [src/onnx-mlir.cpp:29-164]().

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        MAIN["main(int argc, char *argv[])<br/>src/onnx-mlir.cpp"]
        PARSE["parseCustomEnvFlagsCommandLineOption()<br/>src/Compiler/CompilerOptions.cpp"]
        PROCESS["processInputFile()<br/>src/Compiler/CompilerUtils.cpp"]
        CONTEXT["mlir::MLIRContext<br/>src/onnx-mlir.cpp"]
        LOAD["loadDialects(context)<br/>src/onnx-mlir.cpp"]
        COMPILE["compileModule(module, context, outputBaseName, emissionTarget)<br/>src/Compiler/CompilerUtils.cpp"]
    end
    
    MAIN --> PARSE
    PARSE --> PROCESS
    MAIN --> CONTEXT
    CONTEXT --> LOAD
    LOAD --> COMPILE
    PROCESS --> COMPILE
```

Sources: `[src/onnx-mlir.cpp:29-164]`, `[src/Compiler/CompilerUtils.cpp:163-194]()`

## Compiler Options and Categories

Compiler options are categorized into distinct option groups using LLVM's `llvm::cl::OptionCategory` mechanism and stored in global variables defined in `src/Compiler/CompilerOptions.hpp` and `src/Compiler/CompilerOptions.cpp`.

### Option Categories

- **`OnnxMlirCommonOptions`**: Shared flags available in both `onnx-mlir` and `onnx-mlir-opt` (e.g., optimization levels, target architecture) [src/Compiler/CompilerOptions.hpp:94-94]().
- **`OnnxMlirOptions`**: Driver-specific options for output emission, file preservation, and shaping [src/Compiler/CompilerOptions.hpp:96-96]().
- **`OnnxMlirOptOptions`**: Optimization tool options [src/Compiler/CompilerOptions.hpp:98-98]().

### Key Global Options

| Global Variable | CLI Flag / Representation | Description |
|-----------------|---------------------------|-------------|
| `inputFilename` | Positional argument | Path to input model or IR file [src/Compiler/CompilerOptions.cpp:36-36]() |
| `outputBaseName` | `-o <path>` | Base path for generated output files [src/Compiler/CompilerOptions.cpp:37-37]() |
| `OptimizationLevel` | `-O0`, `-O1`, `-O2`, `-O3` | Compiler optimization level [src/Compiler/CompilerOptions.cpp:39-39]() |
| `mtriple` | `--mtriple=<string>` | Target triple specification [src/Compiler/CompilerOptions.cpp:40-40]() |
| `march` | `--march=<string>` | Target architecture specification [src/Compiler/CompilerOptions.cpp:43-43]() |
| `emissionTarget` | `--Emit...` | Target emission format enum [src/Compiler/CompilerOptions.cpp:61-61]() |
| `compilationNumThreads` | `--compilation-num-threads=<int>` | Number of threads used in compilation context [src/Compiler/CompilerOptions.cpp:56-56]() |

Sources: `[src/Compiler/CompilerOptions.cpp:33-118]()`, `[src/Compiler/CompilerOptions.hpp:93-147]()`

## Environment Variables

### ONNX_MLIR_FLAGS

The `ONNX_MLIR_FLAGS` environment variable provides default arguments injected before command-line parsing. Command-line parameters take precedence over environment variable settings.

```bash
export ONNX_MLIR_FLAGS="-O3 --march=z16"
onnx-mlir model.onnx
```

Sources: `[src/Compiler/CompilerOptions.cpp:31-32]()`

## Option Processing and Pass Configuration

Options parsed from the command line, configuration files (`omconfig.json`), or environment variables are ingested and translated into compiler pass configurations via `configurePasses()` [src/Compiler/CompilerPasses.cpp:56-81]().

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        PARSE_CLI["llvm::cl::ParseCommandLineOptions()<br/>src/onnx-mlir.cpp"]
        CONF_PASSES["configurePasses()<br/>src/Compiler/CompilerPasses.cpp"]
        VEC_SUP["VectorMachineSupport::setGlobalVectorMachineSupport()<br/>src/Compiler/CompilerPasses.cpp"]
        PAR_SUP["ParallelMachineSupport::setGlobalParallelMachineSupport()<br/>src/Compiler/CompilerPasses.cpp"]
        CONST_PROP["configureConstPropONNXToONNXPass()<br/>src/Compiler/CompilerPasses.cpp"]
        KRNL_LOWER["configureOnnxToKrnlLoweringPass()<br/>src/Compiler/CompilerPasses.cpp"]
    end
    
    PARSE_CLI --> CONF_PASSES
    CONF_PASSES --> VEC_SUP
    CONF_PASSES --> PAR_SUP
    CONF_PASSES --> CONST_PROP
    CONF_PASSES --> KRNL_LOWER
```

Sources: `[src/Compiler/CompilerPasses.cpp:56-81]`, `[src/onnx-mlir.cpp:57-64]()`

---

# Page: Pass Management

# Pass Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Compiler/CompilerOptions.cpp](src/Compiler/CompilerOptions.cpp)
- [src/Compiler/CompilerOptions.hpp](src/Compiler/CompilerOptions.hpp)
- [src/Compiler/CompilerPasses.cpp](src/Compiler/CompilerPasses.cpp)
- [src/Compiler/CompilerPasses.hpp](src/Compiler/CompilerPasses.hpp)
- [src/Compiler/CompilerUtils.cpp](src/Compiler/CompilerUtils.cpp)
- [src/Dialect/ONNX/Transforms/CMakeLists.txt](src/Dialect/ONNX/Transforms/CMakeLists.txt)
- [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp](src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp)
- [src/Dialect/ONNX/Transforms/InstrumentONNXSignaturePass.cpp](src/Dialect/ONNX/Transforms/InstrumentONNXSignaturePass.cpp)
- [src/Dialect/ONNX/Transforms/Passes.td](src/Dialect/ONNX/Transforms/Passes.td)
- [src/Pass/Passes.hpp](src/Pass/Passes.hpp)
- [src/Tools/onnx-mlir-opt/RegisterPasses.cpp](src/Tools/onnx-mlir-opt/RegisterPasses.cpp)
- [src/Transform/BufferOMPLoopHoist.cpp](src/Transform/BufferOMPLoopHoist.cpp)
- [src/Transform/CMakeLists.txt](src/Transform/CMakeLists.txt)
- [src/Transform/InstrumentCleanupPass.cpp](src/Transform/InstrumentCleanupPass.cpp)
- [src/Transform/InstrumentPass.cpp](src/Transform/InstrumentPass.cpp)
- [src/Transform/LowerKrnlRegion.cpp](src/Transform/LowerKrnlRegion.cpp)
- [src/Transform/ONNXCSEWithNodeName.cpp](src/Transform/ONNXCSEWithNodeName.cpp)
- [src/Transform/Passes.td](src/Transform/Passes.td)
- [src/Transform/ProcessKrnlParallelClause.cpp](src/Transform/ProcessKrnlParallelClause.cpp)
- [src/Transform/ProcessScfParallelPrivate.cpp](src/Transform/ProcessScfParallelPrivate.cpp)
- [src/Transform/ProcessScfParallelPrivate.hpp](src/Transform/ProcessScfParallelPrivate.hpp)
- [test/mlir/onnx/onnx_cse_with_node_name.mlir](test/mlir/onnx/onnx_cse_with_node_name.mlir)
- [test/mlir/onnx/onnx_expand_attention_mask.mlir](test/mlir/onnx/onnx_expand_attention_mask.mlir)

</details>



## Purpose and Scope

This document explains the pass management infrastructure in ONNX-MLIR, including how compiler passes are registered, configured, and organized into compilation pipelines. It covers the `PassManager` architecture, pass configuration mechanisms, pipeline construction functions, and the dual compilation path system (Krnl and Linalg).

For information about specific optimization passes, see [Optimization Passes](#4). For details about conversion passes and lowering strategies, see [Conversion Passes](#5). For compiler options that control pass behavior, see [Compiler Driver and Options](#3.2).

Sources: `[src/Compiler/CompilerPasses.cpp:1-76]()`, `[src/Compiler/CompilerPasses.hpp:1-38]()`

---

## Architecture Overview

ONNX-MLIR builds upon MLIR's `PassManager` infrastructure to orchestrate the multi-stage compilation from ONNX operations to executable code. The pass management system consists of four major components:

1. **Pass Registration**: Making passes available as command-line options and to the `PassManager`.
2. **Pass Configuration**: Setting pass-specific options based on global compiler flags (`[src/Compiler/CompilerOptions.cpp:33-118]()`).
3. **Pipeline Construction**: Assembling passes into ordered sequences for different compilation targets (`[src/Compiler/CompilerPasses.cpp:545-623]()`).
4. **Execution**: Running the configured pipeline through MLIR's `PassManager` (`[src/Compiler/CompilerPasses.cpp:27-32]()`).

The system supports two distinct compilation paths:
- **Krnl Path**: ONNX → Krnl → Affine → LLVM (traditional path)
- **Linalg Path**: ONNX → Linalg → Affine → LLVM (experimental path using MLIR's Linalg dialect)

Sources: `[src/Compiler/CompilerPasses.cpp:1-76]`, `[src/Compiler/CompilerPasses.hpp:1-38]()`

---

## Pass Manager Architecture

```mermaid
graph TB
    subgraph "MLIR Infrastructure"
        PM["mlir::PassManager"]
        OPM["mlir::OpPassManager"]
        NEST["NestedPassManagers<br/>(func::FuncOp, ModuleOp)"]
    end
    
    subgraph "ONNX-MLIR Pass Organization"
        CONFIGURE["onnx_mlir::configurePasses<br/>CompilerPasses.cpp:54"]
        ADD["onnx_mlir::addPasses<br/>CompilerPasses.cpp:545"]
        ONNX_MLIR["onnx_mlir::addONNXToMLIRPasses<br/>CompilerPasses.cpp:77"]
        ONNX_KRNL["onnx_mlir::addONNXToKrnlPasses<br/>CompilerPasses.cpp:231"]
        KRNL_AFFINE["onnx_mlir::addKrnlToAffinePasses<br/>CompilerPasses.cpp:286"]
        KRNL_LLVM["onnx_mlir::addKrnlToLLVMPasses<br/>CompilerPasses.cpp:409"]
        ONNX_LINALG["onnx_mlir::addONNXToLinalgPasses<br/>CompilerPasses.cpp:291"]
        LINALG_AFFINE["onnx_mlir::addLinalgToAffinePasses<br/>CompilerPasses.cpp:356"]
    end
    
    subgraph "Configuration Sources"
        OPTS["Global Options<br/>CompilerOptions.cpp"]
        VMS["onnx_mlir::VectorMachineSupport"]
        ACCEL["onnx_mlir::accel::Accelerator"]
    end
    
    OPTS --> CONFIGURE
    VMS --> CONFIGURE
    ACCEL --> CONFIGURE
    
    CONFIGURE --> ADD
    ADD --> ONNX_MLIR
    ADD --> ONNX_KRNL
    ADD --> KRNL_AFFINE
    ADD --> KRNL_LLVM
    ADD --> ONNX_LINALG
    ADD --> LINALG_AFFINE
    
    ONNX_MLIR --> PM
    ONNX_KRNL --> PM
    KRNL_AFFINE --> OPM
    KRNL_LLVM --> OPM
    ONNX_LINALG --> PM
    LINALG_AFFINE --> PM
    
    PM --> NEST
    OPM --> NEST
```
*Figure 1: Pass Manager Architecture linking MLIR core infrastructure with ONNX-MLIR pass pipeline routines.*

Sources: `[src/Compiler/CompilerPasses.cpp:54-75]`, `[src/Compiler/CompilerPasses.cpp:545-623]()`

---

## Pass Registration System

```mermaid
graph LR
    subgraph "Pass Definition"
        TD["Passes.td<br/>TableGen Definition"]
        CPP["Pass Implementation<br/>.cpp files"]
        HEADER["onnx_mlir::Passes.hpp"]
    end
    
    subgraph "Code Generation"
        TBLGEN["mlir-tblgen"]
        PASSES_INC["Passes.h.inc<br/>Generated Declarations"]
    end
    
    subgraph "Registration"
        REG_CPP["onnx_mlir::registerOMPasses<br/>RegisterPasses.cpp:63"]
        REG_MAIN["onnx_mlir::registerOMPasses<br/>RegisterPasses.cpp:203"]
    end
    
    subgraph "Pass Registry"
        MLIR_REG["mlir::registerPass()"]
        CMD_LINE["Command-line Flags<br/>--pass-pipeline"]
    end
    
    TD --> TBLGEN
    TBLGEN --> PASSES_INC
    CPP --> HEADER
    PASSES_INC --> REG_CPP
    HEADER --> REG_CPP
    
    REG_CPP --> REG_MAIN
    REG_MAIN --> MLIR_REG
    MLIR_REG --> CMD_LINE
```
*Figure 2: Pass Registration Flow connecting TableGen declarations to MLIR command-line pass registry.*

Pass registration makes passes available to both the `onnx-mlir-opt` tool and the main compiler. The system uses a two-stage process:

1. **Pass Definition**: Passes are defined either in TableGen (`.td` files) or directly in C++ with creation functions exposed in `[src/Pass/Passes.hpp:1-170]()`.
2. **Pass Registration**: The `[src/Tools/onnx-mlir-opt/RegisterPasses.cpp:1-267]()` file registers all passes by calling `mlir::registerPass()` with lambda functions that create pass instances.

### Registration Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `registerOMPasses()` | Registers ONNX-MLIR-specific passes | `[src/Tools/onnx-mlir-opt/RegisterPasses.cpp:63-203]()` |
| `registerMLIRPasses()` | Registers MLIR built-in passes | `[src/Tools/onnx-mlir-opt/RegisterPasses.cpp:27-48]()` |

Sources: `[src/Tools/onnx-mlir-opt/RegisterPasses.cpp:1-242]`, `[src/Transform/CMakeLists.txt:3-13]`, `[src/Pass/Passes.hpp:63-71]()`

---

## Pass Configuration

```mermaid
graph TB
    subgraph "Configuration Entry Point"
        CONF_MAIN["onnx_mlir::configurePasses()<br/>CompilerPasses.cpp:56"]
    end
    
    subgraph "Global Options"
        MARCH["march / mcpu"]
        OPT_LEVEL["OptimizationLevel"]
        CONST_PROP["onnxConstPropRoundFPToInt"]
    end
    
    subgraph "Pass-Specific Configuration"
        VMS["onnx_mlir::VectorMachineSupport::setGlobalVectorMachineSupport()"]
        CONST_CONF["onnx_mlir::configureConstPropONNXToONNXPass()"]
        KRNL_CONF["onnx_mlir::configureOnnxToKrnlLoweringPass()"]
    end
    
    MARCH --> CONF_MAIN
    OPT_LEVEL --> CONF_MAIN
    CONST_PROP --> CONF_MAIN
    
    CONF_MAIN --> VMS
    CONF_MAIN --> CONST_CONF
    CONF_MAIN --> KRNL_CONF
```
*Figure 3: Pass Configuration System wiring global command-line options into compiler passes.*

The `configurePasses()` function (`[src/Compiler/CompilerPasses.cpp:56-81]()`) sets up pass-specific state before pipeline construction. This function must be called before `addPasses()` to ensure passes use the correct configuration.

### Configuration Functions

| Function | Configures | Parameters |
|----------|------------|------------|
| `VectorMachineSupport::setGlobalVectorMachineSupport()` | SIMD/Vector support | `march`, `mcpu`, `""` |
| `configureConstPropONNXToONNXPass()` | Constant propagation behavior | `roundFPToInt`, `expansionBound`, `disabledPatterns`, `constantPropIsDisabled` |
| `configureOnnxToKrnlLoweringPass()` | Krnl lowering options | `reportOnParallel`, `parallelIsEnabled`, `specificParallelOps`, `reportOnSimd`, `simdIsEnabled` |

Sources: `[src/Compiler/CompilerPasses.cpp:54-75]`, `[src/Pass/Passes.hpp:56-105]()`

---

## Pass Pipeline Construction

The `addPasses()` function orchestrates the entire compilation pipeline based on input IR level, emission target, and compilation path flags.

### Input IR Level Detection

The `determineInputIRLevel()` function (`[src/Compiler/CompilerPasses.cpp:520-543]()`) walks the module and checks dialect namespaces:
- `ONNXLevel`: Module contains `ONNXDialect` operations.
- `MLIRLevel`: Module contains `KrnlDialect` operations (without ONNX).
- `LLVMLevel`: Module contains neither (lowest level).

Sources: `[src/Compiler/CompilerPasses.cpp:545-623]`, `[src/Compiler/CompilerPasses.cpp:520-543]()`

---

## ONNX to MLIR Preprocessing

The `addONNXToMLIRPasses()` function (`[src/Compiler/CompilerPasses.cpp:77-229]`) prepares ONNX operations for lowering through a series of preprocessing and optimization passes, including graph decomposition, recomposition, constant folding, shape inference, and instrumentation.

Sources: `[src/Compiler/CompilerPasses.cpp:77-229]`

---

## Dual Compilation Paths

ONNX-MLIR supports two compilation paths for lowering ONNX operations, with an experimental mixed mode:

### Krnl Path (Default)
The traditional path uses the `Krnl` dialect, which provides explicit loop control operations. Lowering proceeds via `addONNXToKrnlPasses()`, `createConvertKrnlToAffinePass()`, and `createConvertKrnlToLLVMPass()` (`[src/Compiler/CompilerPasses.cpp:231-284]`, `[src/Compiler/CompilerPasses.cpp:286-289]`, `[src/Compiler/CompilerPasses.cpp:409-518]()`).

### Linalg Path (Experimental)
The Linalg path uses MLIR structured operations. Lowering proceeds via `addONNXToLinalgPasses()`, bufferization, `addLinalgToAffinePasses()`, and `addLinalgToLLVMPasses()` (`[src/Compiler/CompilerPasses.cpp:291-354]`, `[src/Compiler/CompilerPasses.cpp:356-380]`, `[src/Compiler/CompilerPasses.cpp:382-407]()`).

### Selective Linalg (Mixed Mode)
The `--linalg-ops` option enables selective lowering (`[src/Compiler/CompilerPasses.cpp:82-95]()`), allowing specific operations to lower through Linalg while others lower through Krnl.

Sources: `[src/Compiler/CompilerPasses.cpp:82-95]`, `[src/Compiler/CompilerPasses.cpp:231-284]`, `[src/Compiler/CompilerPasses.cpp:291-407]`, `[src/Compiler/CompilerPasses.cpp:409-518]()`

---

## Pass Instrumentation and Profiling

ONNX-MLIR supports runtime instrumentation for profiling and debugging via passes like `createInstrumentPass()` and `createInstrumentONNXSignaturePass()` (`[src/Pass/Passes.hpp:77-101]()`). Instrumentation controls are configured through global command-line options (`[src/Compiler/CompilerOptions.cpp:44-88]()`) and embedded into the pass manager pipeline (`[src/Compiler/CompilerPasses.cpp:199-221]()`).

Sources: `[src/Compiler/CompilerPasses.cpp:199-221]`, `[src/Pass/Passes.hpp:63-76]()`

---

# Page: Embedding the Compiler as a Library

# Embedding the Compiler as a Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/UsingPyRuntime.md](docs/UsingPyRuntime.md)
- [docs/mnist_example/README.md](docs/mnist_example/README.md)
- [docs/mnist_example/mnist-compile.py](docs/mnist_example/mnist-compile.py)
- [docs/mnist_example/mnist-runPyCompileAndRuntime.py](docs/mnist_example/mnist-runPyCompileAndRuntime.py)
- [docs/mnist_example/mnist-runPyRuntime.py](docs/mnist_example/mnist-runPyRuntime.py)
- [include/OnnxMlirCompiler.h](include/OnnxMlirCompiler.h)
- [include/OnnxMlirRuntime.h](include/OnnxMlirRuntime.h)
- [include/onnx-mlir/Compiler/OMCompilerTypes.h](include/onnx-mlir/Compiler/OMCompilerTypes.h)
- [include/onnx-mlir/Runtime/OMEntryPoint.h](include/onnx-mlir/Runtime/OMEntryPoint.h)
- [include/onnx-mlir/Runtime/OMSignature.h](include/onnx-mlir/Runtime/OMSignature.h)
- [src/Compiler/CommandUtils.cpp](src/Compiler/CommandUtils.cpp)
- [src/Compiler/CommandUtils.hpp](src/Compiler/CommandUtils.hpp)
- [src/Compiler/CompilerUtils.hpp](src/Compiler/CompilerUtils.hpp)
- [src/Compiler/OMCompile.cpp](src/Compiler/OMCompile.cpp)
- [src/Compiler/OMCompile.hpp](src/Compiler/OMCompile.hpp)
- [src/Runtime/python/OMPyCompile/src/OMPyCompile/__init__.py](src/Runtime/python/OMPyCompile/src/OMPyCompile/__init__.py)
- [src/Runtime/python/OMPyCompile/src/OMPyCompile/standalone_driver.py](src/Runtime/python/OMPyCompile/src/OMPyCompile/standalone_driver.py)
- [src/Runtime/python/PyOMCompile.cpp](src/Runtime/python/PyOMCompile.cpp)
- [src/Runtime/python/PyOMCompile.hpp](src/Runtime/python/PyOMCompile.hpp)
- [src/Runtime/python/PyOMCompile.py](src/Runtime/python/PyOMCompile.py)
- [src/Runtime/python/om_pyrt/src/om_pyrt/__init__.py](src/Runtime/python/om_pyrt/src/om_pyrt/__init__.py)
- [src/Runtime/python/om_pyrt/tests/use_standalone_compile.py](src/Runtime/python/om_pyrt/tests/use_standalone_compile.py)
- [test/compilerlib/CompilerLibTest.cpp](test/compilerlib/CompilerLibTest.cpp)
- [test/multiple-models/add_sub_onnx.py](test/multiple-models/add_sub_onnx.py)

</details>



The `onnx-mlir` compiler can be embedded directly into C, C++, and Python applications as a library, enabling programmatic compilation of ONNX models without invoking the command-line executable. This wiki page documents the compiler API headers (`include/OnnxMlirCompiler.h`, `include/onnx-mlir/Compiler/OMCompilerTypes.h`), the high-level `OMCompile` C++ interface (`src/Compiler/OMCompile.hpp`), compiler utilities (`src/Compiler/CompilerUtils.hpp`), and the Python compilation bindings (`PyOMCompile`).

Sources: `[include/OnnxMlirCompiler.h:1-54]()`, `[include/onnx-mlir/Compiler/OMCompilerTypes.h:1-88]`, `[src/Compiler/OMCompile.hpp:1-120]`, `[src/Compiler/CompilerUtils.hpp:1-87]()`

---

## C/C++ Compiler Types and Error Handling

The low-level configuration types shared across the compilation infrastructure are defined in `include/onnx-mlir/Compiler/OMCompilerTypes.h`. This header defines emission targets and error codes without pulling in heavy MLIR/LLVM dependencies.

### Emission Targets and Error Codes
The `EmissionTargetType` enumeration defines the output stages supported by the compilation pipeline:
- `EmitONNXBasic`: Basic ONNX representation.
- `EmitONNXIR`: Lowered ONNX intermediate representation.
- `EmitMLIR`: General MLIR output.
- `EmitLLVMIR`: LLVM IR text format.
- `EmitObj`: Compiled machine code object file (`.o`/`.obj`).
- `EmitLib`: Shared library (`.so`/`.dylib`/`.dll`).
- `EmitJNI`: Java Native Interface archive (`.jar`).

Compiler error codes are defined using an X-macro pattern (`ONNX_MLIR_COMPILER_ERROR_CODES`) that generates the `OnnxMlirCompilerErrorCodes` enumeration along with human-readable description strings via `getOnnxMlirCompilerErrorDescription()`.

### Export Macros
The `include/OnnxMlirCompiler.h` header manages symbol visibility for shared library exports (`ONNX_MLIR_EXPORT`). It handles platform-specific directives (`__declspec(dllexport)` / `__declspec(dllimport)` on MSVC and `__attribute__((__visibility__("default")))` on POSIX systems), or static linking (`ONNX_MLIR_BUILT_AS_STATIC`).

Sources: `[include/onnx-mlir/Compiler/OMCompilerTypes.h:1-88]`, `[include/OnnxMlirCompiler.h:1-54]()`

---

## The `OMCompile` C++ Interface

The `OMCompile` class (`src/Compiler/OMCompile.hpp`) provides a unified, thread-safe C++ interface for compiling ONNX models (`.onnx`, `.mlir`, or `.onnxtext`) into shared libraries, object files, or JNI archives.

### Compilation Modes and Execution
`OMCompile` supports two primary execution modes:
1. **Local Compilation**: Directly invokes the local `onnx-mlir` compiler binary.
2. **Container Compilation**: Executes `onnx-mlir` inside a container engine (`Docker` or `Podman`), supporting automatic image pulling and Docker-in-Docker (DinD) path translations.

Errors during compilation throw `OMCompileException`, a subclass of `std::runtime_error`.

### C++ Test Driver Example
The compiler library can be tested and exercised programmatically, as demonstrated in the compiler library test driver (`test/compilerlib/CompilerLibTest.cpp`), which parses command-line flags and invokes `OMCompile::compile()`.

Sources: `[src/Compiler/OMCompile.hpp:1-120]`, `[test/compilerlib/CompilerLibTest.cpp:1-40]()`

---

## Compiler Utilities and Module Processing

Internal compiler operations are managed through `src/Compiler/CompilerUtils.hpp`. This module exposes core routines that process input files or raw buffers, manage compilation phases, and invoke the pass manager.

### Key Functions and Phases
- `loadDialects(mlir::MLIRContext &context)`: Registers and loads all required MLIR and ONNX-MLIR dialects and initializes hardware accelerators [src/Compiler/CompilerUtils.hpp:58()].
- `processInputFile(...)` and `processInputArray(...)`: Parse input models into `mlir::OwningOpRef<mlir::ModuleOp>` [src/Compiler/CompilerUtils.hpp:61-65()].
- `compileModule(...)`: Drives optimization, lowering, and target emission on the loaded MLIR module [src/Compiler/CompilerUtils.hpp:82()].
- `SET_TOTAL_COMPILE_PHASE(emissionTarget)`: Dynamically adjusts `TOTAL_COMPILE_PHASE` counters depending on whether the target is `EmitObj`, `EmitLib`, `EmitJNI`, or intermediate IR [src/Compiler/CompilerUtils.hpp:42-52()].

Sources: `[src/Compiler/CompilerUtils.hpp:1-87]()`

---

## Python Compilation Bindings (`PyOMCompile`)

Python integration is exposed via the pybind11 extension module `PyOMCompileC` defined in `src/Runtime/python/PyOMCompile.hpp` and implemented in `src/Runtime/python/PyOMCompile.cpp`, with a frontend Python wrapper in `src/Runtime/python/PyOMCompile.py`.

### Class Hierarchy and Binding API
- `onnx_mlir::PyOMCompile` (`src/Runtime/python/PyOMCompile.hpp`) wraps `onnx_mlir::OMCompile`, exposing constructors for local and containerized execution, compilation flags handling, output filename prediction (`pyPredictOutputFilename`), and compilation status checking (`pyIsSuccessfullyCompiled`) [src/Runtime/python/PyOMCompile.hpp:29-54()].
- `PyOMCompile` (`src/Runtime/python/PyOMCompile.py`) inherits from the pybind11-generated `OMCompile_` class, adding support for standalone compiler path discovery via `OMPyCompile` and caching strategies [src/Runtime/python/PyOMCompile.py:27-72()].

Sources: `[src/Runtime/python/PyOMCompile.hpp:1-56]`, `[src/Runtime/python/PyOMCompile.cpp:1-97]`, `[src/Runtime/python/PyOMCompile.py:1-72]()`

---

## Architecture and Data Flow

### Compilation Library Invocation Flow
The following diagram links natural language compilation requests to the underlying C++ code entities responsible for processing inputs and emitting artifacts.

```mermaid
graph TD
    UserCode["User C/C++ Application"] -->|Calls| OMCompileClass["OMCompile (src/Compiler/OMCompile.hpp)"]
    OMCompileClass -->|Invokes Binary/Process| CompilerUtils["CompilerUtils (src/Compiler/CompilerUtils.hpp)"]
    CompilerUtils -->|Loads Dialects & Parses| ProcessInput["processInputFile / processInputArray"]
    ProcessInput -->|Builds ModuleOp| CompileModule["compileModule"]
    CompileModule -->|Emits Target| Output["Shared Library / Object File"]

    subgraph "Code Entity Space"
      OMCompileClass
      CompilerUtils
      ProcessInput
      CompileModule
    end
```
Sources: `[src/Compiler/OMCompile.hpp:1-120]`, `[src/Compiler/CompilerUtils.hpp:1-87]()`

### Python Compilation Binding Architecture
The following diagram illustrates how Python code interacts with the pybind11 module layer to drive compilation sessions.

```mermaid
graph TD
    PyScript["Python Script (PyOMCompile.py)"] -->|Imports| PyOMCompileModule["PyOMCompileC Module"]
    PyOMCompileModule -->|Instantiates| PyOMCompileCpp["PyOMCompile (PyOMCompile.hpp/cpp)"]
    PyOMCompileCpp -->|Delegates to| OMCompileCpp["OMCompile (src/Compiler/OMCompile.hpp)"]
    OMCompileCpp -->|Invokes Compiler Executable| Binary["onnx-mlir Binary"]

    subgraph "Code Entity Space"
      PyOMCompileModule
      PyOMCompileCpp
      OMCompileCpp
    end
```
Sources: `[src/Runtime/python/PyOMCompile.hpp:1-56]`, `[src/Runtime/python/PyOMCompile.cpp:1-97]`, `[src/Runtime/python/PyOMCompile.py:1-73]`, `[src/Compiler/OMCompile.hpp:1-120]()`

---

# Page: Optimization Passes

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Dialect/ONNX/Transforms/CMakeLists.txt](src/Dialect/ONNX/Transforms/CMakeLists.txt)
- [src/Dialect/ONNX/Transforms/Decompose.cpp](src/Dialect/ONNX/Transforms/Decompose.cpp)
- [src/Dialect/ONNX/Transforms/Decompose.td](src/Dialect/ONNX/Transforms/Decompose.td)
- [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp](src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp)
- [src/Dialect/ONNX/Transforms/Passes.td](src/Dialect/ONNX/Transforms/Passes.td)
- [test/mlir/onnx/onnx_decompose.mlir](test/mlir/onnx/onnx_decompose.mlir)
- [test/mlir/onnx/onnx_expand_attention_mask.mlir](test/mlir/onnx/onnx_expand_attention_mask.mlir)

</details>



This section provides an overview of the optimization passes in ONNX-MLIR that transform, rewrite, and simplify high-level ONNX operations while preserving model semantics. These passes operate primarily on the ONNX dialect to improve computational efficiency, eliminate redundancy, and prepare the graph for lower-level lowering and hardware acceleration.

For detailed information, refer to the child pages:
- [Canonicalization Pass](#4.1)
- [Constant Propagation](#4.2)
- [Shape Simplification](#4.3)
- [Decomposition, Recomposition and Fusion](#4.4)

## Architecture Overview

Optimization passes in ONNX-MLIR are structured as modular MLIR passes registered through CMake and pass definition files [src/Dialect/ONNX/Transforms/CMakeLists.txt:1-196](), [src/Dialect/ONNX/Transforms/Passes.td:1-57](). They bridge high-level model structures and lower-level code generation targets.

Diagram: Optimization Passes Architecture Mapping
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        PassManager["Pass Management & Scheduling"]
        Canonicalization["Canonicalization & Rewriting"]
        ConstProp["Constant Folding & Propagation"]
        ShapeSimplification["Shape Simplification"]
        DecompFusion["Decomposition & Fusion"]
    end

    subgraph CodeEntity["Code Entity Space"]
        OMOpTransform["OMOpTransform (OMOpTransform/ONNXOpTransformPass.cpp)"]
        OMONNXRewrite["OMONNXRewrite (OMONNXRewrite/ConstProp.cpp, Decompose.cpp, Recompose.cpp)"]
        OMShapeSimplify["OMONNXSimplifyShapeRelatedOps (SimplifyShapeRelatedOps.cpp)"]
        OMFusion["OMFusionOpTransform (FusionOpTransform.cpp, ExpandAttentionMask.cpp)"]
    end

    PassManager --> OMOpTransform
    Canonicalization --> OMONNXRewrite
    ConstProp --> OMONNXRewrite
    ShapeSimplification --> OMShapeSimplify
    DecompFusion --> OMFusion
```
Sources: [src/Dialect/ONNX/Transforms/CMakeLists.txt:7-196](), [src/Dialect/ONNX/Transforms/Passes.td:16-55]()

## Pipeline Flow

The optimization pipeline executes passes sequentially or via driver mechanisms to refine the ONNX graph before translation to the Krnl or Linalg dialects.

Diagram: Optimization Pipeline Flow
```mermaid
flowchart LR
    subgraph "Optimization Pipeline"
        Input["ONNX Model IR"] --> Decomp["Decomposition (Decompose.cpp)"]
        Decomp --> Const["Constant Propagation (ConstProp.cpp)"]
        Const --> Canon["Canonicalization (Canonicalize.cpp)"]
        Canon --> Shape["Shape Simplification (SimplifyShapeRelatedOps.cpp)"]
        Shape --> Fusion["Fusion & Recomposition (FusionOpTransform.cpp)"]
        Fusion --> Output["Optimized ONNX IR"]
    end
```
Sources: [src/Dialect/ONNX/Transforms/CMakeLists.txt:7-139](), [src/Dialect/ONNX/Transforms/Decompose.cpp:1-42]()

---

## 4.1 Canonicalization Pass

The canonicalization pass transforms operations into a standardized form, enabling pattern-based optimizations such as operation fusion (`MatMul` + `Add` $\rightarrow$ `Gemm`, `Conv` + `BatchNorm`), transpose optimization, reshape simplification, and identity elimination. It leverages MLIR pattern matchers and declarative rewrite rules (`.td`) to clean up redundant nodes.

For details, see [Canonicalization Pass](#4.1).

Sources: [src/Dialect/ONNX/Transforms/CMakeLists.txt:78-96]()

---

## 4.2 Constant Propagation

Constant propagation evaluates operations with static constant operands at compile time. It uses utility frameworks like `ElementsAttrBuilder`, `WideNum`, `Strides`, and memory management structures like `DisposableElementsAttr` to handle large model weights and tensors efficiently without excessive memory overhead.

For details, see [Constant Propagation](#4.2).

Sources: [src/Dialect/ONNX/Transforms/CMakeLists.txt:78-86]()

---

## 4.3 Shape Simplification

Shape-related optimizations focus on resolving and simplifying dynamic and static tensor shapes. This includes Shape-to-Dim conversion, dimension constant folding, dynamic dimension analysis (`DimAnalysis`), and propagation of tensor shapes across complex subgraphs.

For details, see [Shape Simplification](#4.3).

Sources: [src/Dialect/ONNX/Transforms/CMakeLists.txt:129-140]()

---

## 4.4 Decomposition, Recomposition and Fusion

Complex or specialized ONNX operations are broken down into primitive operations via `Decompose.cpp` and `Decompose.td` [src/Dialect/ONNX/Transforms/Decompose.cpp:11-38](), [src/Dialect/ONNX/Transforms/Decompose.td:1-120](). Conversely, the `Recompose` patterns rebuild fused operations, the `FusionOp` framework groups operations for target execution [src/Dialect/ONNX/Transforms/CMakeLists.txt:9-38](), and specialized passes like `ExpandAttentionMaskPass` expand attention masks in `MatMul-Add-Softmax` patterns to eliminate broadcasting [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:11-55](), [test/mlir/onnx/onnx_expand_attention_mask.mlir:1-15]().

Diagram: Decomposition and Fusion Components
```mermaid
flowchart TD
    subgraph "Decomposition & Fusion Infrastructure"
        DecomposeFiles["Decompose.cpp / Decompose.td"] --> Primitives["Primitive ONNX Ops"]
        FusionHelper["FusionOpHelper / FusionOpTransform.cpp"] --> FusedOps["ONNXFusedOp"]
        AttentionMask["ExpandAttentionMask.cpp"] --> BroadcastOpt["Expanded Mask / No-Broadcast Add"]
    end
```
Sources: [src/Dialect/ONNX/Transforms/Decompose.cpp:11-38](), [src/Dialect/ONNX/Transforms/Decompose.td:1-120](), [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:11-55](), [src/Dialect/ONNX/Transforms/CMakeLists.txt:9-38]()

For details, see [Decomposition, Recomposition and Fusion](#4.4).

---

# Page: Canonicalization Pass

# Canonicalization Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp](src/Dialect/ONNX/ONNXOps/Canonicalize.cpp)
- [src/Dialect/ONNX/ONNXOps/Canonicalize.td](src/Dialect/ONNX/ONNXOps/Canonicalize.td)
- [src/Dialect/ONNX/ONNXOps/Math/ElementwiseBroadcast.cpp](src/Dialect/ONNX/ONNXOps/Math/ElementwiseBroadcast.cpp)
- [src/Dialect/ONNX/ONNXOps/Math/ElementwiseUnary.cpp](src/Dialect/ONNX/ONNXOps/Math/ElementwiseUnary.cpp)
- [src/Dialect/ONNX/ONNXOps/OpHelper.cpp](src/Dialect/ONNX/ONNXOps/OpHelper.cpp)
- [src/Dialect/ONNX/ONNXOps/OpHelper.hpp](src/Dialect/ONNX/ONNXOps/OpHelper.hpp)
- [test/mlir/onnx/onnx_canonicalization.mlir](test/mlir/onnx/onnx_canonicalization.mlir)
- [test/mlir/onnx/onnx_canonicalization_locations.mlir](test/mlir/onnx/onnx_canonicalization_locations.mlir)

</details>



Canonicalization in ONNX-MLIR is a transformation process that normalizes and simplifies ONNX operations into a standard canonical form. It uses pattern-based rewrite rules to eliminate redundancy, fuse dependent operations, simplify shapes, and structure the computation graph for downstream lowering and optimization passes.

Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp:5-17](), [test/mlir/onnx/onnx_canonicalization.mlir:1-2]()

## Pipeline Integration

The canonicalization pass runs early in the ONNX-MLIR compilation pipeline immediately following shape inference, ensuring that types and dimensions are resolved before graph rewrites are applied.

```mermaid
flowchart TD
    subgraph "CompilationPipeline"
        Import["FrontendDialectTransformer"] --> ShapeInference["shape-inference pass"]
        ShapeInference --> Canonicalize["onnx-mlir-opt --canonicalize"]
        Canonicalize --> ConstProp["Constant Propagation Pass"]
        ConstProp --> Decompose["Decomposition Pass"]
    end
    
    subgraph "CanonicalizationEngine"
        GreedyPatternRewrite["mlir::GreedyPatternRewriteDriver"] --> Match["Pattern Matcher"]
        Match --> Rewrite["Pattern Rewriter"]
        Rewrite --> IterationCheck["Iterate Until Convergence"]
        IterationCheck -->|"More Patterns"| Match
    end
    
    Canonicalize --- GreedyPatternRewrite
```
Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp:5-17](), [test/mlir/onnx/onnx_canonicalization.mlir:1-2]()

## Pattern Systems and Architecture

ONNX-MLIR supports two distinct methods for defining canonicalization rules:

1. **Declarative Rewrite Rules (DRR)**: Specified using TableGen in `src/Dialect/ONNX/ONNXOps/Canonicalize.td`. These rules define source patterns, constraints, and result patterns.
2. **Imperative C++ Patterns**: Written as classes inheriting from MLIR pattern rewrite infrastructure in `src/Dialect/ONNX/ONNXOps/Canonicalize.cpp`.

```mermaid
classDiagram
    class OpRewritePattern {
        +matchAndRewrite(Operation* op, PatternRewriter& rewriter)
    }
    
    class BinaryOpBroadcastAxisPattern {
        +matchAndRewrite()
    }
    
    class PropagateScalarConstantExpandPattern {
        +matchAndRewrite()
    }
    
    class PropagateReshapeThroughBinaryOpPattern {
        +matchAndRewrite()
    }
    
    OpRewritePattern <|-- BinaryOpBroadcastAxisPattern
    OpRewritePattern <|-- PropagateScalarConstantExpandPattern
    OpRewritePattern <|-- PropagateReshapeThroughBinaryOpPattern
    
    class CanonicalizeCpp {
        +subtractOrNeg()
        +getReturnTypeForMatMulOpND2D()
        +transposeVariadicInput()
        +areProducedByTransposeOp()
    }
    
    BinaryOpBroadcastAxisPattern --> CanonicalizeCpp : calls
    PropagateScalarConstantExpandPattern --> CanonicalizeCpp : calls
```
Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp:45-143](), [src/Dialect/ONNX/ONNXOps/Canonicalize.td:1-31]()

## Key Optimizations and Transformations

### Operation Fusion

Canonicalization combines sequential operations into a single specialized operator when constraints allow.

- **MatMul + Add $\rightarrow$ Gemm**: Fuses a 2D matrix multiplication followed by an addition into a single `onnx.Gemm` operation. Non-2D matrices or multiple uses of the `MatMul` output inhibit fusion.
  - Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.td:290-292](), [test/mlir/onnx/onnx_canonicalization.mlir:5-11]()
- **Conv + BatchNorm**: Fuses convolution and batch normalization into a re-scaled convolution operator with adjusted weights and biases.
  - Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.td:837-868](), [test/mlir/onnx/onnx_canonicalization.mlir:142-186]()

```mermaid
flowchart LR
    subgraph "BeforeFusion"
        MatMulOp["onnx.MatMul(X, Y)"] --> AddOp["onnx.Add(MatMulOp, Z)"]
    end
    
    subgraph "AfterFusion"
        GemmOp["onnx.Gemm(X, Y, Z)"]
    end
    
    BeforeFusion --> AfterFusion
```
Sources: [test/mlir/onnx/onnx_canonicalization.mlir:5-11]()

### Transpose and Reshape Optimization

- **Identity Transpose Removal**: Transposes with identity permutation vectors are eliminated.
  - Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.td:611-617]()
- **Consecutive Transpose Fusion**: Two adjacent `ONNXTransposeOp` instances are combined into a single transpose with a composed permutation array using `CombinedTransposePattern()`.
  - Sources: [src/Dialect/ONNX/ONNXOps/OpHelper.cpp:411-427](), [src/Dialect/ONNX/ONNXOps/Canonicalize.td:516-520]()
- **Reshape Simplification**: Redundant identity reshapes or consecutive reshapes collapse into a single operation.
  - Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.td:642-664](), [test/mlir/onnx/onnx_canonicalization.mlir:362-371]()

```mermaid
flowchart LR
    subgraph "BeforeTransposePass"
        T1["onnx.Transpose(X, perm1)"] --> T2["onnx.Transpose(T1, perm2)"]
    end
    
    subgraph "AfterTransposePass"
        TCombined["onnx.Transpose(X, composedPerm)"]
    end
    
    BeforeTransposePass --> AfterTransposePass
```
Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.td:516-520](), [test/mlir/onnx/onnx_canonicalization.mlir:312-318]()

### Identity and Redundancy Elimination

- Operations such as `onnx.Identity` or redundant element casts (`onnx.Cast`) mapped to identical source and destination types are stripped out of the graph.
  - Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.td:423-426](), [test/mlir/onnx/onnx_canonicalization.mlir:125-130]()

Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.td:423-426](), [test/mlir/onnx/onnx_canonicalization.mlir:125-130]()

## Implementation Details and Helper Functions

The underlying C++ implementation provides helper utilities in `Canonicalize.cpp` and `OpHelper.cpp` to inspect tensors, shapes, and handle edge cases during rewrites.

| Utility Function | Role | Code Reference |
|------------------|------|----------------|
| `subtractOrNeg()` | Returns tensor subtraction or negation if left operand is `NoneType` | [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp:45-49]() |
| `createDenseElementsAttrOfNToM()` | Constructs `DenseElementsAttr` for integer ranges $[N, M]$ | [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp:59-66]() |
| `getReturnTypeForMatMulOpND2D()` | Computes result type for higher-rank batched MatMul operations | [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp:69-78]() |
| `transposeVariadicInput()` | Applies `ONNXTransposeOp` across variadic input arguments | [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp:107-119]() |
| `areProducedByTransposeOp()` | Validates if all input values originate from `ONNXTransposeOp` | [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp:137-143]() |

Sources: [src/Dialect/ONNX/ONNXOps/Canonicalize.cpp:45-143]()

---

# Page: Constant Propagation

# Constant Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Dialect/ONNX/ElementsAttr/BType.hpp](src/Dialect/ONNX/ElementsAttr/BType.hpp)
- [src/Dialect/ONNX/ElementsAttr/CMakeLists.txt](src/Dialect/ONNX/ElementsAttr/CMakeLists.txt)
- [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.cpp](src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.cpp)
- [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp](src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp)
- [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.cpp](src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.cpp)
- [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.hpp](src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.hpp)
- [src/Dialect/ONNX/ElementsAttr/ElementsAttrHelper.cpp](src/Dialect/ONNX/ElementsAttr/ElementsAttrHelper.cpp)
- [src/Dialect/ONNX/ElementsAttr/ElementsAttrHelper.hpp](src/Dialect/ONNX/ElementsAttr/ElementsAttrHelper.hpp)
- [src/Dialect/ONNX/ElementsAttr/ElementsAttrHelper.hpp.inc](src/Dialect/ONNX/ElementsAttr/ElementsAttrHelper.hpp.inc)
- [src/Dialect/ONNX/ElementsAttr/Strides.cpp](src/Dialect/ONNX/ElementsAttr/Strides.cpp)
- [src/Dialect/ONNX/ElementsAttr/Strides.hpp](src/Dialect/ONNX/ElementsAttr/Strides.hpp)
- [src/Dialect/ONNX/ElementsAttr/StridesRange.hpp](src/Dialect/ONNX/ElementsAttr/StridesRange.hpp)
- [src/Dialect/ONNX/ElementsAttr/StridesRange.hpp.inc](src/Dialect/ONNX/ElementsAttr/StridesRange.hpp.inc)
- [src/Dialect/ONNX/ElementsAttr/WideNum.cpp](src/Dialect/ONNX/ElementsAttr/WideNum.cpp)
- [src/Dialect/ONNX/ElementsAttr/WideNum.hpp](src/Dialect/ONNX/ElementsAttr/WideNum.hpp)
- [src/Dialect/ONNX/ONNXAttributes.cpp](src/Dialect/ONNX/ONNXAttributes.cpp)
- [src/Dialect/ONNX/ONNXOps/CMakeLists.txt](src/Dialect/ONNX/ONNXOps/CMakeLists.txt)
- [src/Dialect/ONNX/ONNXOps/Tensor/Upsample.cpp](src/Dialect/ONNX/ONNXOps/Tensor/Upsample.cpp)
- [src/Dialect/ONNX/Transforms/ConstProp.cpp](src/Dialect/ONNX/Transforms/ConstProp.cpp)
- [src/Dialect/ONNX/Transforms/ConstProp.hpp](src/Dialect/ONNX/Transforms/ConstProp.hpp)
- [src/Dialect/ONNX/Transforms/ConstProp.td](src/Dialect/ONNX/Transforms/ConstProp.td)
- [src/Dialect/ONNX/Transforms/ConvOpt.hpp](src/Dialect/ONNX/Transforms/ConvOpt.hpp)
- [src/Dialect/ONNX/Transforms/ConvOpt.td](src/Dialect/ONNX/Transforms/ConvOpt.td)
- [src/Support/Arrays.hpp](src/Support/Arrays.hpp)
- [test/mlir/onnx/onnx_constprop.mlir](test/mlir/onnx/onnx_constprop.mlir)
- [test/mlir/onnx/onnx_constprop_locations.mlir](test/mlir/onnx/onnx_constprop_locations.mlir)
- [test/mlir/onnx/onnx_constprop_parallel.mlir](test/mlir/onnx/onnx_constprop_parallel.mlir)
- [test/unit/DisposableElementsAttr/TestDisposableElementsAttr.cpp](test/unit/DisposableElementsAttr/TestDisposableElementsAttr.cpp)
- [test/unit/Strides/TestStrides.cpp](test/unit/Strides/TestStrides.cpp)

</details>



This page details constant propagation in ONNX-MLIR, an optimization pass that evaluates operations with constant inputs at compile time and replaces them with pre-computed results. We examine the implementation using `ElementsAttrBuilder`, `WideNum`, `Strides`, and `DisposableElementsAttr` memory management.

Sources: [test/mlir/onnx/onnx_constprop.mlir:1-30](), [src/Dialect/ONNX/Transforms/ConstProp.cpp:11-36]()

## Purpose and Scope

The constant propagation pass operates on the ONNX dialect level as part of the optimization phase in the ONNX-MLIR pipeline (`src/Dialect/ONNX/Transforms/ConstProp.cpp`). It executes after shape inference and before canonicalization, leveraging known shape information to reduce runtime overhead, simplify the computational graph, and expose further constant-folding opportunities.

```mermaid
flowchart LR
    onnxModel["ONNX Model"] --> onnxIR["ONNX IR"]
    onnxIR --> shapeInference["Shape Inference"]
    shapeInference --> constProp["Constant Propagation\nsrc/Dialect/ONNX/Transforms/ConstProp.cpp"]
    constProp --> canonicalization["Canonicalization"]
    canonicalization --> krnlDialect["Krnl Dialect"]
    krnlDialect --> llvmIR["LLVM IR"]
    llvmIR --> executable["Executable"]
```
*(Diagram 1: Natural Language Space to Code Entity Space for Compilation Pipeline)*

Sources: [test/mlir/onnx/onnx_constprop.mlir:1-30](), [src/Dialect/ONNX/Transforms/ConstProp.cpp:11-25]()

## Core Components and Data Structures

Constant propagation relies on specialized infrastructure classes defined under `src/Dialect/ONNX/ElementsAttr/`.

```mermaid
classDiagram
    class WideNum {
        +double dbl
        +int64_t i64
        +uint64_t u64
        +narrow()
        +widen()
    }
    class ElementsAttrBuilder {
        +fromMemoryBuffer()
        +toDisposableElementsAttr()
        +transform()
        +combine()
        +equal()
        +allEqual()
    }
    class Strides {
        +getStridesPosition()
        +areStridesContiguous()
        +getDefaultStrides()
        +reshapeStrides()
        +expandStrides()
    }
    class StridesRange {
        +begin()
        +end()
    }
    class DisposableElementsAttr {
        +create()
        +dispose()
        +isSplat()
        +getWideNums()
        +toDenseElementsAttr()
    }
    class DisposablePool {
        +isActive()
    }

    WideNum <-- ElementsAttrBuilder : "uses WideNum"
    Strides <-- ElementsAttrBuilder : "computes strides"
    StridesRange <-- ElementsAttrBuilder : "iterates via StridesRange"
    DisposableElementsAttr <-- ElementsAttrBuilder : "builds DisposableElementsAttr"
    ElementsAttrBuilder --> DisposablePool : "queries pool"
```
*(Diagram 2: Natural Language Space to Code Entity Space for ElementsAttr Infrastructure)*

Sources: [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.hpp:29-155](), [src/Dialect/ONNX/ElementsAttr/WideNum.hpp:40-144](), [src/Dialect/ONNX/ElementsAttr/Strides.hpp:37-113](), [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:84-174]()

### WideNum

`WideNum` acts as a unified union type representing numeric values of different precisions in a common format, avoiding cumulative precision loss during constant propagation chains:

```cpp
union WideNum {
  double dbl;   // Floating point numbers
  int64_t i64;  // Signed integers
  uint64_t u64; // Unsigned integers and booleans
};
```

It supports widening and narrowing conversions to specific C++ types via `WideNum::widen<btype>` and `WideNum::narrow<btype>` [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.cpp:31-54]().

Sources: [src/Dialect/ONNX/ElementsAttr/WideNum.hpp:40-144](), [src/Dialect/ONNX/ElementsAttr/WideNum.cpp:1-67]()

### ElementsAttrBuilder

`ElementsAttrBuilder` is the primary interface for tensor manipulations and evaluations during constant propagation:

- `fromMemoryBuffer(ShapedType type, std::unique_ptr<llvm::MemoryBuffer> membuf)`: Creates a `DisposableElementsAttr` backed by raw buffer data [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.hpp:39-40]().
- `transform(ElementsAttr elms, Type transformedElementType, Function fun)`: Lazily applies an element-wise function [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.hpp:93-97]().
- `combine(ElementsAttr lhs, ElementsAttr rhs, ShapedType combinedType, WideNum (*combiner)(WideNum, WideNum))`: Applies binary functions pairwise after broadcasting [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.hpp:108-109]().
- `equal(ElementsAttr lhs, ElementsAttr rhs)`: Compares contents for equality across broadcast-compatible shapes [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.cpp:109-138]().

Sources: [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.hpp:29-155](), [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.cpp:66-170]()

### Strides and StridesRange

- `Strides` provides layout mapping functions, such as `getStridesPosition(index, strides)` and `reshapeStrides(...)`, supporting operations like transpose and broadcast without physical data movement [src/Dialect/ONNX/ElementsAttr/Strides.hpp:49-83]().
- `StridesRange` provides efficient row-major iterators (`StridesIterator`) over multi-dimensional strided tensor buffers [src/Dialect/ONNX/ElementsAttr/StridesRange.hpp:72-161]().

Sources: [src/Dialect/ONNX/ElementsAttr/Strides.hpp:1-114](), [src/Dialect/ONNX/ElementsAttr/StridesRange.hpp:1-167]()

### DisposableElementsAttr Memory Management

`DisposableElementsAttr` serves as a garbage-collectible alternative to `DenseElementsAttr`:
1. **Memory Pooling**: Instances are tracked by `DisposablePool`, which frees heap allocations or unmaps memory files between passes when unreachable [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:41-47]().
2. **Lazy Transformations**: Element-wise operations are recorded lazily as lambdas (`Transformer`) and materialized only upon read [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:48-53]().
3. **Interoperability**: Provides helper conversions to and from `DenseElementsAttr` via `toDenseElementsAttr()` and `ElementsAttrBuilder::toDisposableElementsAttr()` [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.cpp:75-106](), [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.cpp:149-157]().

Sources: [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:37-124](), [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.cpp:66-106]()

## Constant Propagation Process

The constant propagation pass identifies nodes defined by `ONNXConstantOp`, evaluates expressions via `ElementsAttrBuilder`, and rewrites the graph using Declarative Rewrite Rules (DRR) defined in TableGen (`src/Dialect/ONNX/Transforms/ConstProp.td`).

```mermaid
flowchart TD
    identify["Identify Constant Inputs\nisDenseONNXConstant()"] --> evaluate["Evaluate Operation\nConstPropElementwiseBinary / Unary"]
    evaluate --> replace["Replace with Computed Constant\ncreateReplacingConstantOp()"]
    replace --> optimize["Apply Algebraic & Identity Patterns\nsrc/Dialect/ONNX/Transforms/ConstProp.td"]
```
*(Diagram 3: Constant Propagation Execution Flow)*

Sources: [src/Dialect/ONNX/Transforms/ConstProp.cpp:112-140](), [src/Dialect/ONNX/Transforms/ConstProp.td:22-144]()

## Optimization Patterns and Supported Operations

The pass implements unary, binary, arithmetic, and logical folding rules. Examples include:

| Category | Operations / Patterns | Source Citations |
|----------|----------------------|------------------|
| Arithmetic | `Add`, `Sub`, `Mul`, `Div` | [test/mlir/onnx/onnx_constprop.mlir:10-48]() |
| Unary Math | `Abs`, `Ceil`, `Cos`, `Exp`, `Floor`, `Log`, `Neg`, `Sin`, `Sqrt`, `Relu` | [src/Dialect/ONNX/Transforms/ConstProp.td:145-181]() |
| Identity Elimination | `x + 0 -> x`, `x * 1 -> x` | [test/mlir/onnx/onnx_constprop.mlir:59-80]() |
| Associative Folding | `(x + c1) + c2 -> x + (c1 + c2)` | [test/mlir/onnx/onnx_constprop.mlir:85-94]() |
| Algebraic Rewrites | `Sub(x, c) -> Add(x, -c)` | [test/mlir/onnx/onnx_constprop.mlir:357-377]() |

Sources: [test/mlir/onnx/onnx_constprop.mlir:10-377](), [src/Dialect/ONNX/Transforms/ConstProp.td:133-181]()

Sources: [test/mlir/onnx/onnx_constprop.mlir:1-30](), [src/Dialect/ONNX/Transforms/ConstProp.cpp:11-36](), [src/Dialect/ONNX/ElementsAttr/ElementsAttrBuilder.hpp:29-155](), [src/Dialect/ONNX/ElementsAttr/WideNum.hpp:40-144](), [src/Dialect/ONNX/ElementsAttr/Strides.hpp:37-113](), [src/Dialect/ONNX/ElementsAttr/DisposableElementsAttr.hpp:37-124]()

---

# Page: Shape Simplification

# Shape Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DynamicDimensionAnalysis.md](docs/DynamicDimensionAnalysis.md)
- [src/Dialect/ONNX/ONNXDimAnalysis.cpp](src/Dialect/ONNX/ONNXDimAnalysis.cpp)
- [src/Dialect/ONNX/ONNXDimAnalysis.hpp](src/Dialect/ONNX/ONNXDimAnalysis.hpp)
- [src/Dialect/ONNX/Transforms/ConvOpt.cpp](src/Dialect/ONNX/Transforms/ConvOpt.cpp)
- [src/Dialect/ONNX/Transforms/Decompose.hpp](src/Dialect/ONNX/Transforms/Decompose.hpp)
- [src/Dialect/ONNX/Transforms/ONNXHybridTransformPass.cpp](src/Dialect/ONNX/Transforms/ONNXHybridTransformPass.cpp)
- [src/Dialect/ONNX/Transforms/ONNXOpTransformPass.cpp](src/Dialect/ONNX/Transforms/ONNXOpTransformPass.cpp)
- [src/Dialect/ONNX/Transforms/ShapeInferencePass.cpp](src/Dialect/ONNX/Transforms/ShapeInferencePass.cpp)
- [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp](src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp)
- [test/mlir/accelerators/nnpa/analysis/dyn-dim-analysis.mlir](test/mlir/accelerators/nnpa/analysis/dyn-dim-analysis.mlir)
- [test/mlir/onnx/onnx_dim_analysis.mlir](test/mlir/onnx/onnx_dim_analysis.mlir)
- [test/mlir/onnx/onnx_simplify_shape_related_ops.mlir](test/mlir/onnx/onnx_simplify_shape_related_ops.mlir)
- [utils/AnalyzeShape.py](utils/AnalyzeShape.py)
- [utils/CheckONNXModel.py](utils/CheckONNXModel.py)
- [utils/IsolatePass.py](utils/IsolatePass.py)
- [utils/mlir_log_utils.py](utils/mlir_log_utils.py)

</details>



## Purpose and Scope

Shape Simplification encompasses a suite of optimization passes and analysis tools in the ONNX dialect layer (`src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp` [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:1-546]() and `src/Dialect/ONNX/ONNXDimAnalysis.cpp` [src/Dialect/ONNX/ONNXDimAnalysis.cpp:1-2261]()) designed to transform shape-related operations, resolve dynamic dimension equalities, and refine tensor types. 

The primary goals of this infrastructure are:
1. Decomposing coarse-grained shape operations (`onnx.Shape`) into fine-grained per-dimension operations (`onnx.Dim` and `onnx.Concat`) [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:129-183]().
2. Analyzing relationships and equalities among dynamic dimensions across the computation graph via `DimAnalysis` [src/Dialect/ONNX/ONNXDimAnalysis.hpp:31-163]().
3. Propagating dimension values through operations such as casts, gathers, and slices [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:48-127]().
4. Refining operation output types (e.g., `onnx.Reshape`, `onnx.ConstantOfShape`) when individual dimension parameters become statically known [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:115-127]().

Sources: [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:1-546](), [src/Dialect/ONNX/ONNXDimAnalysis.cpp:1-2261](), [src/Dialect/ONNX/ONNXDimAnalysis.hpp:31-163]()

---

## Overview of Shape Optimizations

ONNX models frequently manipulate shapes as opaque 1D integer tensors (via `onnx.Shape`). While flexible, opaque shape tensors obscure individual dimensions, preventing optimization passes from folding constants or reasoning about dynamic dimension alignment across distinct tensors. ONNX-MLIR addresses this by lowering shape representations into individual dimension handles and tracking them globally.

```mermaid
graph TB
    subgraph "Shape Optimization Pipeline"
        A["Input ONNX IR<br/>(Opaque onnx.Shape)"] --> B["SimplifyShapeRelatedOps<br/>(--simplify-shape-related-ops-onnx)"]
        B --> C["Decomposed Dims<br/>(onnx.Dim + onnx.Concat)"]
        C --> D["DimAnalysis Pass<br/>(--onnx-dim-analysis)"]
        D --> E["Dimension Grouping<br/>(onnx.DimGroup / #onnx.dg)"]
        E --> F["Type Refinement &<br/>Constant Folding"]
    end
```

Sources: [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:1-184](), [src/Dialect/ONNX/ONNXDimAnalysis.cpp:1-188](), [docs/DynamicDimensionAnalysis.md:1-139]()

---

## Shape-to-Dim Conversion

The pass implemented in `src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp` converts `onnx.Shape` operations into a combination of `onnx.Dim` and `onnx.Constant` operations connected via `onnx.Concat` [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:129-183]().

### The `ShapeToDimConcatPattern` Class

`ShapeToDimConcatPattern` matches `onnx.Shape` operations on ranked tensors and rewrites them [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:142-183](). For each axis within the requested start/end range:
- If the dimension is static, it emits an `onnx.Constant` with the dimension value [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:173-176]().
- If the dimension is dynamic (`ShapedType::isDynamic`), it emits an `onnx.Dim` operation targeting the specific tensor axis [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:173-176]().
- It then concatenates these individual components using `emitConcatOpForDims` [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:93-111]().

```mermaid
graph LR
    Input["tensor<?x256xi64>"] --> Shape["onnx.Shape(data)"]
    Shape -. "ShapeToDimConcatPattern" .-> Dim["onnx.Dim(data, axis=0)<br/>tensor<1xi64>"]
    Shape -. "ShapeToDimConcatPattern" .-> Const["onnx.Constant(256)<br/>tensor<1xi64>"]
    Dim --> Concat["onnx.Concat(axis=0)"]
    Const --> Concat
    Concat --> Result["tensor<2xi64>"]
```

Sources: [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:78-183]()

---

## Dynamic Dimension Analysis

The `DimAnalysis` class (`src/Dialect/ONNX/ONNXDimAnalysis.hpp` and `src/Dialect/ONNX/ONNXDimAnalysis.cpp`) implements an analysis framework for tracking and equating dynamic dimensions across tensors [src/Dialect/ONNX/ONNXDimAnalysis.hpp:31-163](), [src/Dialect/ONNX/ONNXDimAnalysis.cpp:1-2261]().

### Core Data Structures

| Class / Structure | Description | File Location |
|----------------|-------------|---------------|
| `DimAnalysis` | Main analysis driver for module or scoped operations | [src/Dialect/ONNX/ONNXDimAnalysis.hpp:31-163]() |
| `DimT` | A dimension identifier pair: `std::pair<mlir::Value, uint64_t>` | [src/Dialect/ONNX/ONNXDimAnalysis.hpp:34]() |
| `DimSetT` | A set of dimensions (`llvm::SmallDenseSet<DimT, 4>`) | [src/Dialect/ONNX/ONNXDimAnalysis.hpp:36]() |
| `DimRelation` | Base struct for dimension relationships (offsets and scales) | [src/Dialect/ONNX/ONNXDimAnalysis.hpp:42-63]() |
| `DimOffsetRelation` | Represents offset equality: `dim1 + offset1 == dim2 + offset2` | [src/Dialect/ONNX/ONNXDimAnalysis.hpp:65-79]() |
| `DimScaleRelation` | Represents scale equality: `dim1 * scale1 == dim2 * scale2` | [src/Dialect/ONNX/ONNXDimAnalysis.hpp:81-96]() |
| `DimNameInfo` | Metadata tracking symbolic names (e.g., `onnx.dim_params`) | [src/Dialect/ONNX/ONNXDimAnalysis.hpp:112-130]() |

Sources: [src/Dialect/ONNX/ONNXDimAnalysis.hpp:31-130]()

### Fixed-Point Iteration Algorithm

The analysis operates via `DimAnalysis::analyze()`, which executes a fixed-point iteration consisting of two phases:
1. **Expand**: Discovers equivalent dynamic dimensions by utilizing shape helpers (`ONNXOpShapeHelper`) and current analysis sets [src/Dialect/ONNX/ONNXDimAnalysis.cpp:165-188]().
2. **Merge**: Merges sets that share common dimension elements, ensuring transitive equivalence [docs/DynamicDimensionAnalysis.md:60-68]().

```mermaid
graph TD
    Start["Initialize singleton sets<br/>for each dynamic dimension"] --> Iter["Fixed-Point Iteration"]
    Iter --> Expand["Expand Phase:<br/>Find equal dims via ShapeHelper & ops"]
    Expand --> Merge["Merge Phase:<br/>Combine sets with overlapping elements"]
    Merge --> Check{"Has any set changed?"}
    Check -- Yes --> Iter
    Check -- No --> Done["Analysis Converged"]
```

Sources: [src/Dialect/ONNX/ONNXDimAnalysis.hpp:150-160](), [docs/DynamicDimensionAnalysis.md:58-71]()

### Querying Analysis Results

Once converged, `DimAnalysis` provides public query methods to test dimension relationships at compile time [src/Dialect/ONNX/ONNXDimAnalysis.hpp:165-178](), [docs/DynamicDimensionAnalysis.md:73-117]():

- `sameDim(tensor1, axis1, tensor2, axis2)`: Tests if two dimensions are provably equal (static or dynamic).
- `sameDynDim(tensor1, axis1, tensor2, axis2)`: Tests if two *dynamic* dimensions are equal.
- `getDimOffset(tensor1, axis1, tensor2, axis2)`: Returns the constant integer offset if `tensor1[axis1] + offset == tensor2[axis2]`.
- `getDimName(tensor, axis)`: Retrieves the symbolic dimension name (e.g., from `onnx.dim_params`) [docs/DynamicDimensionAnalysis.md:109-112]().

Sources: [src/Dialect/ONNX/ONNXDimAnalysis.hpp:165-178](), [docs/DynamicDimensionAnalysis.md:73-117]()

---

## Shape Propagation and Type Refinement

After dimensions are exposed and analyzed, shape propagation passes push dimension values through standard tensor manipulation operations [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:48-127]().

### Supported Propagation Operators

- **`onnx.Cast`**: Pushes casting operations down onto individual dimension operands [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:90-105]().
- **`onnx.Concat`**: Flattens nested concatenations of shapes and dimensions [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:109-124]().
- **`onnx.Gather`**: Extracts specific dimensions from concatenated shape arrays, converting index references to direct dimension queries [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:48-86]().
- **`onnx.Squeeze`**: Converts single-element dimension tensors into scalar values [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:48-64]().

### Type Refinement in Reshape and ConstantOfShape

When shape arguments are resolved to a mix of constants and `onnx.Dim` operations, consumer operations (`onnx.Reshape`, `onnx.ConstantOfShape`) update their output result types via `updateOutputType` [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:115-127]().

```mermaid
graph LR
    Sub["onnx.Constant dense<[-1, 1, 256, 256]>"] --> Reshape["onnx.Reshape"]
    Input["tensor<?x256x256xf32>"] --> Reshape
    Reshape -. "updateOutputType" .-> Output["Refined Output Type:<br/>tensor<?x1x256x256xf32>"]
```

Sources: [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:115-185]()

---

## Interaction with Compilation Pipeline

Shape Simplification sits between initial shape inference and subsequent lowering passes:

```mermaid
graph LR
    SI["--shape-inference<br/>(Page 2.2)"] --> SS["--simplify-shape-related-ops-onnx<br/>(Section 4.3)"]
    SS --> DA["--onnx-dim-analysis<br/>(Section 4.3)"]
    DA --> CP["--constprop-onnx<br/>(Section 4.2)"]
    CP --> Krnl["ONNX to Krnl Conversion<br/>(Section 5.1)"]
```

1. **Shape Inference** (`--shape-inference`) establishes initial result types and unranked/ranked tensor propagation [src/Dialect/ONNX/Transforms/ONNXHybridTransformPass.cpp:115-118]().
2. **Shape Simplification** (`--simplify-shape-related-ops-onnx`) unwraps `onnx.Shape` into `onnx.Dim` and `onnx.Concat` [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:129-183]().
3. **Dimension Analysis** (`--onnx-dim-analysis`) groups related dynamic dimensions and annotates the IR with `onnx.DimGroup` operations for debugging and accelerator code generation [docs/DynamicDimensionAnalysis.md:134-139]().
4. **Constant Propagation** (`--constprop-onnx`) folds isolated dimension arithmetic and static bounds [src/Dialect/ONNX/Transforms/ONNXHybridTransformPass.cpp:127-130]().

Sources: [src/Dialect/ONNX/Transforms/ONNXHybridTransformPass.cpp:112-141](), [src/Dialect/ONNX/Transforms/SimplifyShapeRelatedOps.cpp:1-546](), [docs/DynamicDimensionAnalysis.md:1-139]()

---

# Page: Decomposition, Recomposition and Fusion

# Decomposition, Recomposition and Fusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Dialect/ONNX/DialectBuilder.cpp](src/Dialect/ONNX/DialectBuilder.cpp)
- [src/Dialect/ONNX/DialectBuilder.hpp](src/Dialect/ONNX/DialectBuilder.hpp)
- [src/Dialect/ONNX/Transforms/CMakeLists.txt](src/Dialect/ONNX/Transforms/CMakeLists.txt)
- [src/Dialect/ONNX/Transforms/Decompose.cpp](src/Dialect/ONNX/Transforms/Decompose.cpp)
- [src/Dialect/ONNX/Transforms/Decompose.td](src/Dialect/ONNX/Transforms/Decompose.td)
- [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp](src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp)
- [src/Dialect/ONNX/Transforms/Passes.td](src/Dialect/ONNX/Transforms/Passes.td)
- [src/Dialect/ONNX/Transforms/Recompose.cpp](src/Dialect/ONNX/Transforms/Recompose.cpp)
- [test/mlir/onnx/onnx_decompose.mlir](test/mlir/onnx/onnx_decompose.mlir)
- [test/mlir/onnx/onnx_expand_attention_mask.mlir](test/mlir/onnx/onnx_expand_attention_mask.mlir)
- [test/mlir/onnx/onnx_recompose.mlir](test/mlir/onnx/onnx_recompose.mlir)
- [test/mlir/onnx/onnx_recompose_combine_parallel_conv.mlir](test/mlir/onnx/onnx_recompose_combine_parallel_conv.mlir)
- [test/mlir/onnx/onnx_recompose_locations.mlir](test/mlir/onnx/onnx_recompose_locations.mlir)

</details>



This section covers the high-level graph transformation passes in `onnx-mlir` that manipulate ONNX operations before lowering to the `Krnl` dialect. Specifically, it details the decomposition of complex or version-deprecated ONNX operations into primitive flows (`Decompose.cpp` and `Decompose.td`), the recomposition of primitive subgraphs back into specialized fused macro-operations (`Recompose.cpp`), the generic `FusionOp` transformation framework, and specialized transformations like attention-mask expansion for hardware accelerators.

---

## 1. Decomposition (`Decompose.cpp` and `Decompose.td`)

The decomposition pass (`--decompose-onnx`) runs early in the compilation pipeline. It rewrites high-level, composite, or version-specific ONNX operations (such as `ReduceL1`, `ReduceL2`, `GridSampleV16`, and `DFTV17`) into lower-level primitive ONNX operations (`Abs`, `ReduceSum`, `Sqrt`, `Exp`, `Sub`, `DFT`, etc.). 

Because this pass executes before shape inference has fully resolved dynamic tensor dimensions across the entire graph, decomposition logic frequently constructs scalar attributes or helper tensors dynamically using `OnnxBuilder` and TableGen C++ extensions.

### TableGen Declarative Rewrite Rules (DRR)
Patterns are defined using MLIR's TableGen DRR framework in `src/Dialect/ONNX/Transforms/Decompose.td` [src/Dialect/ONNX/Transforms/Decompose.td:1-120](). Native code calls and constraints are bound to C++ functions defined in `src/Dialect/ONNX/Transforms/Decompose.cpp` [src/Dialect/ONNX/Transforms/Decompose.cpp:1-178]().

For example, `ReduceL1` is decomposed into an `Abs` operation followed by a `ReduceSum` operation [src/Dialect/ONNX/Transforms/Decompose.td:123-125]():
```tablegen
def ReduceL1OpPattern
    : Pat<(ONNXReduceL1Op $oprd, $axes, $keepdims, $noop),
          (ONNXReduceSumOp(ONNXAbsOp $oprd), $axes, $keepdims, $noop)>;
```

### Architectural Data Flow

```mermaid
graph TD
    subgraph "Input Space"
      A["Complex ONNX Ops\n(ReduceL1, GridSampleV16, DFTV17)"]
    end
    subgraph "Code Entity Space"
      B["src/Dialect/ONNX/Transforms/Decompose.td"]
      C["src/Dialect/ONNX/Transforms/Decompose.cpp"]
      D["mlir::PatternRewriter"]
    end
    subgraph "Output Space"
      E["Primitive ONNX Subgraphs\n(Abs, ReduceSum, Sqrt, DFT)"]
    end
    A --> B
    B --> C
    C --> D
    D --> E
```
Sources: `src/Dialect/ONNX/Transforms/Decompose.td:1-120` [src/Dialect/ONNX/Transforms/Decompose.td:1-120](), `src/Dialect/ONNX/Transforms/Decompose.cpp:1-178` [src/Dialect/ONNX/Transforms/Decompose.cpp:1-178]()

Sources: `src/Dialect/ONNX/Transforms/Decompose.td` [src/Dialect/ONNX/Transforms/Decompose.td:1-120](), `src/Dialect/ONNX/Transforms/Decompose.cpp` [src/Dialect/ONNX/Transforms/Decompose.cpp:1-178]()

---

## 2. Recomposition (`Recompose.cpp`)

While decomposition breaks operations down, the recomposition pass (`--recompose-onnx`) scans the graph for sequences of primitive operations that implement well-known mathematical layers (such as Layer Normalization and Root Mean Square Layer Normalization) and folds them back into high-level composite operations like `ONNXLayerNormalizationOp`.

### Pattern Matching Layer Normalization
The `RecomposeLayerNormFromMulPattern` struct matches the arithmetic expansion of Layer Normalization or RMS Layer Normalization [src/Dialect/ONNX/Transforms/Recompose.cpp:94-120]() and replaces them with a single `onnx.LayerNormalization` node.

The standard Layer Normalization math recognized by `matchLayerNormPattern` follows [src/Dialect/ONNX/Transforms/Recompose.cpp:123-148]():
$$\text{mean} = \text{ReduceMean}(X)$$
$$D = X - \text{mean}$$
$$\text{var} = \text{ReduceMean}(D \times D)$$
$$\text{stdDev} = \sqrt{\text{var} + \epsilon}$$
$$Y = \text{scale} \times \left(\frac{D}{\text{stdDev}}\right)$$

### Recomposition Pipeline

```mermaid
graph TD
    subgraph "Code Entity Space"
      F["RecomposeLayerNormFromMulPattern"]
      G["matchLayerNormPattern"]
      H["onnx_mlir::OnnxBuilder"]
    end
    subgraph "Transformation Steps"
      I["Match Primitive Subgraph\n(ReduceMean, Sub, Mul, Sqrt, Div)"]
      J["Extract Epsilon, Axis, Scale"]
      K["ReplaceOp with ONNXLayerNormalizationOp"]
    end
    I --> F
    F --> G
    G --> J
    J --> H
    H --> K
```
Sources: `src/Dialect/ONNX/Transforms/Recompose.cpp:94-184` [src/Dialect/ONNX/Transforms/Recompose.cpp:94-184]()

Sources: `src/Dialect/ONNX/Transforms/Recompose.cpp` [src/Dialect/ONNX/Transforms/Recompose.cpp:1-184]()

---

## 3. The FusionOp Framework (`FusionOpTransform.cpp`)

The `FusionOpTransformPass` provides a non-accelerator-specific framework to detect and fuse chains of ONNX operations into single `ONNXFusedOp` blocks [src/Dialect/ONNX/Transforms/Passes.td:16-27]().

### Pass Organization
The fusion subsystem is broken into distinct utility libraries within the build system (`src/Dialect/ONNX/Transforms/CMakeLists.txt`) [src/Dialect/ONNX/Transforms/CMakeLists.txt:9-37]():
* `OMFusionOpHelper`: Defines core helper data structures (`FusionOpHelper.cpp`).
* `OMONNXFusionOpHelper`: Implements specific operation matching rules (`ONNXFusionOpHelper.cpp`).
* `OMFusionOpTransform`: Houses the `FusionOpTransformPass` implementation (`FusionOpTransform.cpp`).

When target-specific hardware accelerators (such as IBM NNPA/zAI) are enabled, this pass is conditionally bypassed in favor of accelerator-specific merge and layout-propagation passes [src/Dialect/ONNX/Transforms/Passes.td:16-27]().

Sources: `src/Dialect/ONNX/Transforms/Passes.td` [src/Dialect/ONNX/Transforms/Passes.td:16-27](), `src/Dialect/ONNX/Transforms/CMakeLists.txt` [src/Dialect/ONNX/Transforms/CMakeLists.txt:9-37]()

---

## 4. Attention-Mask Expansion (`ExpandAttentionMask.cpp`)

Certain hardware targets (such as IBM NNPA) do not support broadcasting within binary elementwise operations like `onnx.Add` when applied to multi-head attention masks. The `ExpandAttentionMaskPass` (`--expand-attention-mask`) resolves this by explicitly expanding shared attention masks via `onnx.Expand` [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:5-15]().

### Algorithm and Thresholds
The pass operates on `func::FuncOp` modules using `DimAnalysis` to evaluate dynamic and static dimensions [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:43-67]().

1. **Analysis Phase**: Walks the function to find `onnx.Add` operations participating in a `MatMul -> Add -> Softmax` pattern [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:69-101]().
2. **Usage Count Validation**: Aggregates mask usage. Expansion is only applied if a mask is referenced across at least `minUses = 4` attention layers to avoid unnecessary memory inflation [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:52-54]().
3. **Shape Consistency Check**: Confirms via `DimAnalysis::sameShape()` that all consuming `Add` operations target identical tensor shapes [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:125-142]().
4. **Transformation Phase**: Dynamically constructs the target shape tensor using `onnx.Dim` and `onnx.Concat`, emits an `onnx.Expand` operation, and rewrites the `onnx.Add` operands [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:145-196]().

### Attention Mask Expansion Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
      L["ExpandAttentionMaskPass"]
      M["isAttentionMaskAdd"]
      N["onnx_mlir::DimAnalysis"]
      O["onnx_mlir::OnnxBuilder"]
    end
    subgraph "Execution Flow"
      P["Walk Function for Add Ops"] --> M
      M --> N
      N --> Q{"Usage Count >= 4\n& Consistent Shape?"}
      Q -- Yes --> O
      O --> R["Emit onnx.Concat & onnx.Expand"]
      R --> S["Update Add Operands"]
      Q -- No --> T["Skip Expansion"]
    end
```
Sources: `src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:43-205` [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:43-205]()

Sources: `src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp` [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:1-224](), `src/Dialect/ONNX/Transforms/Passes.td` [src/Dialect/ONNX/Transforms/Passes.td:41-55]()

---

# Page: Conversion Passes

# Conversion Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp](src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp)
- [src/Conversion/ONNXToKrnl/Math/Elementwise.cpp](src/Conversion/ONNXToKrnl/Math/Elementwise.cpp)
- [src/Conversion/ONNXToKrnl/Math/Gemm.cpp](src/Conversion/ONNXToKrnl/Math/Gemm.cpp)
- [src/Conversion/ONNXToKrnl/Math/MatMul.cpp](src/Conversion/ONNXToKrnl/Math/MatMul.cpp)
- [src/Conversion/ONNXToKrnl/Math/Reduction.cpp](src/Conversion/ONNXToKrnl/Math/Reduction.cpp)
- [src/Conversion/ONNXToKrnl/Math/Softmax.cpp](src/Conversion/ONNXToKrnl/Math/Softmax.cpp)
- [src/Conversion/ONNXToKrnl/NN/Conv.cpp](src/Conversion/ONNXToKrnl/NN/Conv.cpp)
- [src/Conversion/ONNXToKrnl/NN/Normalization.cpp](src/Conversion/ONNXToKrnl/NN/Normalization.cpp)
- [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp](src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Concat.cpp](src/Conversion/ONNXToKrnl/Tensor/Concat.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Gather.cpp](src/Conversion/ONNXToKrnl/Tensor/Gather.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Slice.cpp](src/Conversion/ONNXToKrnl/Tensor/Slice.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Transpose.cpp](src/Conversion/ONNXToKrnl/Tensor/Transpose.cpp)
- [src/Dialect/Krnl/DialectBuilder.cpp](src/Dialect/Krnl/DialectBuilder.cpp)
- [src/Dialect/Krnl/DialectBuilder.hpp](src/Dialect/Krnl/DialectBuilder.hpp)
- [src/Dialect/Krnl/Krnl.td](src/Dialect/Krnl/Krnl.td)
- [src/Dialect/Krnl/KrnlHelper.cpp](src/Dialect/Krnl/KrnlHelper.cpp)
- [src/Dialect/Krnl/KrnlHelper.hpp](src/Dialect/Krnl/KrnlHelper.hpp)
- [src/Dialect/Krnl/KrnlOps.cpp](src/Dialect/Krnl/KrnlOps.cpp)
- [src/Dialect/Krnl/KrnlOps.hpp](src/Dialect/Krnl/KrnlOps.hpp)
- [src/Dialect/Mlir/DialectBuilder.cpp](src/Dialect/Mlir/DialectBuilder.cpp)
- [src/Dialect/Mlir/DialectBuilder.hpp](src/Dialect/Mlir/DialectBuilder.hpp)
- [src/Dialect/Mlir/DialectBuilder.hpp.inc](src/Dialect/Mlir/DialectBuilder.hpp.inc)

</details>



Conversion passes transform high-level ONNX operations into progressively lower-level representations, culminating in executable code. The primary conversion pipeline lowers the ONNX dialect to the loop-based Krnl dialect [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-50](), which is subsequently lowered to LLVM IR. Additionally, alternative lowering paths target experimental representations such as TOSA, StableHLO, and Linalg.

Conversion Pipeline Overview:

```mermaid
flowchart LR
    ONNX["ONNX Dialect"]
    Krnl["Krnl Dialect"]
    LLVM["LLVM Dialect / IR"]
    TOSA["TOSA / StableHLO / Linalg"]
    
    ONNX -->|"ONNXToKrnl Conversion"| Krnl
    Krnl -->|"KrnlToLLVM Conversion"| LLVM
    ONNX -->|"Alternative Lowering"| TOSA
```

Sources: [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-50](), [src/Conversion/ONNXToKrnl/NN/Conv.cpp:22-35]()

---

## 5.1 ONNX to Krnl Conversion

The `ONNXToKrnl` pass translates high-level ONNX operations into explicit loop nests and memory operations expressed in the Krnl dialect. Operations are categorized into mathematical operators (such as element-wise math, matrix multiplication, and reductions), neural network building blocks (such as convolutions, pooling, and normalizations), and tensor manipulations (such as transpose, concatenation, slice, and gather). 

Lowering patterns utilize shape helper classes [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:50-52]() and multi-dialect builders to analyze input dimensions, plan parallel execution [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:37-41](), apply tiling strategies [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:44](), and generate SIMD-vectorized loops where applicable.

For details, see [ONNX to Krnl Conversion](#5.1).

Sources: [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-50](), [src/Conversion/ONNXToKrnl/NN/Conv.cpp:22-35]()

---

## 5.2 Krnl Dialect

The Krnl dialect (`krnl`) serves as a bridge between high-level tensor semantics and low-level loop/memory lowering. It provides dedicated abstractions for defining loops (`krnl.define_loops`) [src/Dialect/Krnl/Krnl.td:112-138](), iterating over them (`krnl.iterate`), blocking (`krnl.block`), permuting (`krnl.permute`), unrolling (`krnl.unroll`), and parallelizing. 

It also defines memory management primitives, global constants (`KrnlGlobalOp`), external function calls (`KrnlCallOp`) [src/Dialect/Krnl/Krnl.td:52-110](), specialized matrix multiplication kernels (`krnl.matmul`), and rules for lowering Krnl constructs down to MLIR Affine and standard dialects.

For details, see [Krnl Dialect](#5.2).

Sources: [src/Dialect/Krnl/Krnl.td:31-138](), [src/Dialect/Krnl/KrnlOps.cpp:36-64]()

---

## 5.3 Krnl to LLVM Conversion

The final lowering stage converts Krnl constructs and standard MLIR dialects into LLVM IR. This step handles entry point generation, signature functions required by the runtime environment, constant externalization, emission of runtime API calls, instrumentation hooks, and memory ownership analysis. It prepares the compiled model to be emitted as a shared library (`.so`, `.dylib`, or `.dll`) or object file that can be invoked via the runtime C API.

For details, see [Krnl to LLVM Conversion](#5.3).

Sources: [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp:34-112]()

---

## 5.4 Alternative Lowering Targets (TOSA, StableHLO, Linalg)

In addition to the primary Krnl-to-LLVM pipeline, ONNX-MLIR provides experimental and alternative lowering paths that translate ONNX operations into standard intermediate representations such as TOSA (`ONNXToTOSA`), StableHLO (`ONNXToStablehlo`), and Linalg (`ONNXToLinalg`). These conversion paths leverage pattern-matching rewrites to map ONNX operators into portable representations suitable for integration with other MLIR-based compiler ecosystems.

For details, see [Alternative Lowering Targets (TOSA, StableHLO, Linalg)](#5.4).

Sources: [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp:1-50]()

---

# Page: ONNX to Krnl Conversion

# ONNX to Krnl Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Conversion/ONNXToKrnl/ControlFlow/Loop.cpp](src/Conversion/ONNXToKrnl/ControlFlow/Loop.cpp)
- [src/Conversion/ONNXToKrnl/ControlFlow/Scan.cpp](src/Conversion/ONNXToKrnl/ControlFlow/Scan.cpp)
- [src/Conversion/ONNXToKrnl/KrnlParallelPlan.cpp](src/Conversion/ONNXToKrnl/KrnlParallelPlan.cpp)
- [src/Conversion/ONNXToKrnl/Math/Attention.cpp](src/Conversion/ONNXToKrnl/Math/Attention.cpp)
- [src/Conversion/ONNXToKrnl/Math/Elementwise.cpp](src/Conversion/ONNXToKrnl/Math/Elementwise.cpp)
- [src/Conversion/ONNXToKrnl/Math/Gemm.cpp](src/Conversion/ONNXToKrnl/Math/Gemm.cpp)
- [src/Conversion/ONNXToKrnl/Math/LRN.cpp](src/Conversion/ONNXToKrnl/Math/LRN.cpp)
- [src/Conversion/ONNXToKrnl/Math/MatMul.cpp](src/Conversion/ONNXToKrnl/Math/MatMul.cpp)
- [src/Conversion/ONNXToKrnl/Math/Reduction.cpp](src/Conversion/ONNXToKrnl/Math/Reduction.cpp)
- [src/Conversion/ONNXToKrnl/Math/Softmax.cpp](src/Conversion/ONNXToKrnl/Math/Softmax.cpp)
- [src/Conversion/ONNXToKrnl/NN/Conv.cpp](src/Conversion/ONNXToKrnl/NN/Conv.cpp)
- [src/Conversion/ONNXToKrnl/NN/Normalization.cpp](src/Conversion/ONNXToKrnl/NN/Normalization.cpp)
- [src/Conversion/ONNXToKrnl/NN/Pooling.cpp](src/Conversion/ONNXToKrnl/NN/Pooling.cpp)
- [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp](src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp)
- [src/Conversion/ONNXToKrnl/Quantization/DynamicQuantizeLinear.cpp](src/Conversion/ONNXToKrnl/Quantization/DynamicQuantizeLinear.cpp)
- [src/Conversion/ONNXToKrnl/Quantization/QuantizeHelper.hpp](src/Conversion/ONNXToKrnl/Quantization/QuantizeHelper.hpp)
- [src/Conversion/ONNXToKrnl/Quantization/QuantizeLinear.cpp](src/Conversion/ONNXToKrnl/Quantization/QuantizeLinear.cpp)
- [src/Conversion/ONNXToKrnl/RNN/GRU.cpp](src/Conversion/ONNXToKrnl/RNN/GRU.cpp)
- [src/Conversion/ONNXToKrnl/RNN/LSTM.cpp](src/Conversion/ONNXToKrnl/RNN/LSTM.cpp)
- [src/Conversion/ONNXToKrnl/RNN/RNN.cpp](src/Conversion/ONNXToKrnl/RNN/RNN.cpp)
- [src/Conversion/ONNXToKrnl/RNN/RNNBase.cpp](src/Conversion/ONNXToKrnl/RNN/RNNBase.cpp)
- [src/Conversion/ONNXToKrnl/RNN/RNNBase.hpp](src/Conversion/ONNXToKrnl/RNN/RNNBase.hpp)
- [src/Conversion/ONNXToKrnl/Tensor/Concat.cpp](src/Conversion/ONNXToKrnl/Tensor/Concat.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Gather.cpp](src/Conversion/ONNXToKrnl/Tensor/Gather.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/ScatterElements.cpp](src/Conversion/ONNXToKrnl/Tensor/ScatterElements.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/ScatterND.cpp](src/Conversion/ONNXToKrnl/Tensor/ScatterND.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Slice.cpp](src/Conversion/ONNXToKrnl/Tensor/Slice.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Split.cpp](src/Conversion/ONNXToKrnl/Tensor/Split.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Tile.cpp](src/Conversion/ONNXToKrnl/Tensor/Tile.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Transpose.cpp](src/Conversion/ONNXToKrnl/Tensor/Transpose.cpp)
- [src/Dialect/ONNX/ONNXOps/Math/Scatter.cpp](src/Dialect/ONNX/ONNXOps/Math/Scatter.cpp)
- [test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/layout-transform-collapse.mlir](test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/layout-transform-collapse.mlir)
- [test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/layout-transform-parallel.mlir](test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/layout-transform-parallel.mlir)
- [test/mlir/conversion/onnx_to_krnl/Quantization/DequantizeLinear_with_canonicalize.mlir](test/mlir/conversion/onnx_to_krnl/Quantization/DequantizeLinear_with_canonicalize.mlir)
- [test/mlir/conversion/onnx_to_krnl/Quantization/DynamicQuantizeLinear_with_canonicalize.mlir](test/mlir/conversion/onnx_to_krnl/Quantization/DynamicQuantizeLinear_with_canonicalize.mlir)
- [test/mlir/conversion/onnx_to_krnl/Quantization/DynamicQuantizeLinear_with_simd_canonicalize.mlir](test/mlir/conversion/onnx_to_krnl/Quantization/DynamicQuantizeLinear_with_simd_canonicalize.mlir)
- [test/mlir/conversion/onnx_to_krnl/Quantization/DynamicQuantizeLinear_with_simd_parallel_canonicalize.mlir](test/mlir/conversion/onnx_to_krnl/Quantization/DynamicQuantizeLinear_with_simd_parallel_canonicalize.mlir)
- [test/mlir/conversion/onnx_to_krnl/Quantization/QuantizationWithoutZeroPoint.mlir](test/mlir/conversion/onnx_to_krnl/Quantization/QuantizationWithoutZeroPoint.mlir)
- [test/mlir/conversion/onnx_to_krnl/Quantization/QuantizeLinear_with_canonicalize.mlir](test/mlir/conversion/onnx_to_krnl/Quantization/QuantizeLinear_with_canonicalize.mlir)
- [test/mlir/conversion/onnx_to_krnl/Tensor/Expand_with_parallel_canonicalize_O3.mlir](test/mlir/conversion/onnx_to_krnl/Tensor/Expand_with_parallel_canonicalize_O3.mlir)
- [test/mlir/conversion/onnx_to_krnl/Tensor/Gather_with_parallel_canonicalize_O3.mlir](test/mlir/conversion/onnx_to_krnl/Tensor/Gather_with_parallel_canonicalize_O3.mlir)
- [test/mlir/conversion/onnx_to_krnl/Tensor/ScatterElements.mlir](test/mlir/conversion/onnx_to_krnl/Tensor/ScatterElements.mlir)
- [test/mlir/conversion/onnx_to_krnl/Tensor/ScatterND.mlir](test/mlir/conversion/onnx_to_krnl/Tensor/ScatterND.mlir)

</details>



This page details the pattern-based lowering from ONNX operations to Krnl dialect. The conversion is implemented in the `FrontendToKrnlLoweringPass` and uses MLIR's dialect conversion framework to transform high-level ONNX operations into explicit loop nests, memory accesses, and scalar operations in the Krnl dialect.

## Overview and Conversion Architecture

The ONNX to Krnl conversion is implemented in `[src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:303-360]()` as the `FrontendToKrnlLoweringPass`. This pass uses MLIR's pattern rewriting infrastructure to convert each ONNX operation to equivalent Krnl dialect operations through specialized conversion patterns.

**ONNX to Krnl Conversion Flow**
```mermaid
flowchart LR
    ONNXOp["ONNX Operation<br/>(e.g., ONNXMatMulOp)"]
    Pattern["Conversion Pattern<br/>(ONNXMatMulOpLowering)"]
    ShapeHelper["Shape Helper<br/>(ONNXMatMulOpShapeHelper)"]
    Alloc["Memory Allocation<br/>(create.mem.alignedAlloc)"]
    LoopGen["Loop Generation<br/>(create.krnl.defineLoops,<br/>create.krnl.iterate)"]
    Compute["Computation Logic<br/>(create.krnl.load/store,<br/>create.math.mul/add)"]
    Opt["Optimizations<br/>(SIMD, tiling, parallel)"]
    KrnlOps["Krnl Operations<br/>(krnl.iterate, krnl.load,<br/>krnl.store, arith.mulf)"]

    ONNXOp --> Pattern
    Pattern --> ShapeHelper
    ShapeHelper --> Alloc
    Alloc --> LoopGen
    LoopGen --> Compute
    Compute --> Opt
    Opt --> KrnlOps
```
*Sources: `[src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:303-457]()`, `[src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-47]()`*

## Type Conversion System

The `KrnlTypeConverter` class defined in `[src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:290-315]()` converts ONNX types to types suitable for the Krnl dialect. This is a prerequisite for pattern-based conversion.

**Type Conversion Architecture**
```mermaid
flowchart TD
    TensorType["TensorType<br/>(tensor<10x20xf32>)"]
    SeqType["SeqType"]
    StringType["onnx.StringType"]
    
    KrnlTypeConverter["KrnlTypeConverter"]
    
    MemRefType["MemRefType<br/>(memref<10x20xf32>)"]
    SeqMemRef["MemRef of MemRefs"]
    KrnlStringType["krnl.StringType"]
    
    TensorType --> KrnlTypeConverter
    SeqType --> KrnlTypeConverter
    StringType --> KrnlTypeConverter
    
    KrnlTypeConverter --> MemRefType
    KrnlTypeConverter --> SeqMemRef
    KrnlTypeConverter --> KrnlStringType
    
    FuncOp["func::FuncOp signature conversion"]
    CallOp["func::CallOp operand conversion"]
    ReturnOp["func::ReturnOp operand conversion"]
    
    KrnlTypeConverter --> FuncOp
    KrnlTypeConverter --> CallOp
    KrnlTypeConverter --> ReturnOp
```
*Sources: `[src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:290-315]()`, `[src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:424-439]()`*

## Pattern-Based Lowering Architecture

The conversion uses MLIR's `OpConversionPattern` framework. Each ONNX operation has a specialized lowering pattern registered in `populateONNXToKrnlConversionPattern()` `[src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:192-295]()`.

**Pattern Registration and Categories**
```mermaid
flowchart TD
    PopulatePatterns["populateONNXToKrnlConversionPattern()"]
    
    MathPatterns["Math Operation Patterns"]
    NNPatterns["Neural Network Patterns"]
    TensorPatterns["Tensor Manipulation Patterns"]
    RNNPatterns["RNN Operation Patterns"]
    QuantPatterns["Quantization Patterns"]
    ControlFlowPatterns["Control Flow Patterns"]
    
    PopulatePatterns --> MathPatterns
    PopulatePatterns --> NNPatterns
    PopulatePatterns --> TensorPatterns
    PopulatePatterns --> RNNPatterns
    PopulatePatterns --> QuantPatterns
    PopulatePatterns --> ControlFlowPatterns
    
    MathPatterns --> Elementwise["populateLoweringONNXElementwiseOpPattern"]
    MathPatterns --> Reduction["populateLoweringONNXReductionOpPattern"]
    MathPatterns --> MatMul["populateLoweringONNXMatMulOpPattern"]
    
    NNPatterns --> Conv["populateLoweringONNXConvOpPattern"]
    NNPatterns --> Norm["populateLoweringONNXNormalizationOpPattern"]
    
    TensorPatterns --> Transpose["populateLoweringONNXTransposeOpPattern"]
    TensorPatterns --> Concat["populateLoweringONNXConcatOpPattern"]
```
*Sources: `[src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:192-295]`, `[src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:322-518]()`*

## Helper Infrastructure

Conversion patterns rely on several helper systems to simplify code generation.

### MultiDialectBuilder and ShapeHelpers

The `MultiDialectBuilder<Builders...>` template provides unified access to multiple dialect builders (`KrnlBuilder`, `MathBuilder`, `MemRefBuilder`, `VectorBuilder`) `[src/Conversion/ONNXToKrnl/Math/Elementwise.cpp:79-85]()`.

Every ONNX operation uses an associated `ShapeHelper` (such as `ONNXMatMulOpShapeHelper` or `ONNXConvOpShapeHelper`) to compute output shapes using the `IndexExpr` framework `[src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-141]`, `[src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp:1-119]()`.

*Sources: `[src/Conversion/ONNXToKrnl/Math/Elementwise.cpp:79-85]()`, `[src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-141]()`*

---

## Operation Categories

### 1. Math Operations

Math operations include element-wise operations (`Add`, `Sub`, `Mul`, `Div`, `Abs`, etc.), matrix multiplications (`MatMul`, `Gemm`), and reductions (`ReduceSum`, `ReduceMean`, `ReduceMax`, `Softmax`).

- **Elementwise Operations**: Implemented via `[src/Conversion/ONNXToKrnl/Math/Elementwise.cpp]()`, supporting broadcasting, scalar optimizations, and `allocOrReuse()` buffer recycling `[src/Conversion/ONNXToKrnl/Math/Elementwise.cpp:79-106]()`.
- **Matrix Multiplication (`MatMul` / `Gemm`)**: Handled by `ONNXMatMulOpLowering` `[src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-47]()` and `ONNXGemmOpLowering` `[src/Conversion/ONNXToKrnl/Math/Gemm.cpp:34-44]()`, featuring register/cache tiling, SIMD vectorization along vector dimensions, and parallel plan integration.
- **Reductions and Softmax**: Lowered via `[src/Conversion/ONNXToKrnl/Math/Reduction.cpp]()` and `[src/Conversion/ONNXToKrnl/Math/Softmax.cpp]()`, supporting horizontal vector combining kinds (`VectorBuilder::CombiningKind`) and multi-axis reductions.

*Sources: `[src/Conversion/ONNXToKrnl/Math/Elementwise.cpp:1-2758]()`, `[src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-535]()`, `[src/Conversion/ONNXToKrnl/Math/Gemm.cpp:34-454]()`, `[src/Conversion/ONNXToKrnl/Math/Softmax.cpp:1-323]()`*

### 2. Neural Network Operations

NN operations include convolutions (`Conv`), pooling (`MaxPool`, `AveragePool`), and normalizations (`BatchNormalization`, `InstanceNormalization`, `LayerNormalization`).

- **Convolution**: Lowered in `[src/Conversion/ONNXToKrnl/NN/Conv.cpp]()` with nested loop structures over batch, groups, output channels, and spatial dimensions incorporating strides, dilations, and padding calculations `[src/Conversion/ONNXToKrnl/NN/Conv.cpp:34-158]()`.
- **Pooling**: Implemented in `[src/Conversion/ONNXToKrnl/NN/Pooling.cpp]()`, handling window extractions, padding inclusion (`getCountIncludePad`), and average/max reductions.
- **Normalization**: Implemented in `[src/Conversion/ONNXToKrnl/NN/Normalization.cpp]()`, hoisting statistics calculations along channel dimensions (`C`) to maximize reuse across spatial batches `[src/Conversion/ONNXToKrnl/NN/Normalization.cpp:31-147]()`.

*Sources: `[src/Conversion/ONNXToKrnl/NN/Conv.cpp:22-263]()`, `[src/Conversion/ONNXToKrnl/NN/Pooling.cpp:1-507]()`, `[src/Conversion/ONNXToKrnl/NN/Normalization.cpp:31-1116]()`*

### 3. Tensor Operations

Tensor manipulation operations include `Transpose`, `Concat`, `Slice`, `Gather`, `Split`, `Tile`, and scatter/gather variants.

- **Transpose**: Lowered in `[src/Conversion/ONNXToKrnl/Tensor/Transpose.cpp]()` via zero-cost view interpretations (`memref.reinterpret_cast`), block copying for unchanged inner dimensions, or scalar loops `[src/Conversion/ONNXToKrnl/Tensor/Transpose.cpp:25-99]()`.
- **Concatenation**: Implemented in `[src/Conversion/ONNXToKrnl/Tensor/Concat.cpp]()`, allocating concatenated destination memrefs and copying inputs along the specified `axis` with `KrnlParallelPlan` integration `[src/Conversion/ONNXToKrnl/Tensor/Concat.cpp:25-141]()`.

*Sources: `[src/Conversion/ONNXToKrnl/Tensor/Transpose.cpp:25-346]()`, `[src/Conversion/ONNXToKrnl/Tensor/Concat.cpp:25-151]()`*

### 4. RNN Operations

Recurrent Neural Network operations include `LSTM`, `GRU`, and `RNN` base blocks.

- Handled in the `RNN/` directory (`[src/Conversion/ONNXToKrnl/RNN/LSTM.cpp]()`, `[src/Conversion/ONNXToKrnl/RNN/GRU.cpp]()`, `[src/Conversion/ONNXToKrnl/RNN/RNNBase.cpp]()`), unrolling sequential time steps into explicit loops or iterative updates while managing hidden states, cell states, gates, and bidirectional flags.

*Sources: `[src/Conversion/ONNXToKrnl/RNN/RNNBase.hpp:1-100]()`*

### 5. Quantization Operations

Quantization operations include `QuantizeLinear`, `DequantizeLinear`, and `DynamicQuantizeLinear`.

- Located in `[src/Conversion/ONNXToKrnl/Quantization/QuantizeLinear.cpp]()` and related files, transforming floating-point tensors to quantized integer types (or vice versa) using scale and zero-point factors, optimized with SIMD vectorization paths.

*Sources: `[src/Conversion/ONNXToKrnl/Quantization/QuantizeLinear.cpp:1-100]()`*

### 6. Control Flow Operations

Control flow operations include `Loop`, `If`, and `Scan`.

- **Loop**: Implemented in `[src/Conversion/ONNXToKrnl/ControlFlow/Loop.cpp]()`, lowering ONNX graph sub-loops to `scf.if` combined with `krnl.iterate` constructs, managing sequence types (`SeqType`), loop-carried dependencies, and scan outputs `[src/Conversion/ONNXToKrnl/ControlFlow/Loop.cpp:25-157]()`.

*Sources: `[src/Conversion/ONNXToKrnl/ControlFlow/Loop.cpp:25-783]()`*

---

## Advanced Optimization Strategies

### Buffer Reuse
`allocOrReuse()` `[src/Conversion/ONNXToKrnl/Math/Elementwise.cpp:79-106]` avoids memory allocation overhead by reusing single-use input buffers as outputs when static shapes and ranks match exactly.

### Tiling Strategies
Register tiling (`iRegTile`, `jRegTile`, `kRegTile`) and cache tiling (`iCacheTile`, `jCacheTile`, `kCacheTile`) are applied in matrix multiplication and convolution lowerings to keep working sets within CPU registers and caches `[src/Conversion/ONNXToKrnl/Math/MatMul.cpp:143-189]`, `[src/Conversion/ONNXToKrnl/Math/Gemm.cpp:151-155]()`.

### SIMD Vectorization
Operations integrate `VectorBuilder` to generate vector instructions with specific `CombiningKind` policies (e.g., `VectorBuilder::CombiningKind::ADD` or `MUL`), reporting success or failure via `onnxToKrnlSimdReport()` `[src/Conversion/ONNXToKrnl/Math/Reduction.cpp:59-61]`, `[src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp:637-711]()`.

### Parallel Planning (`KrnlParallelPlan`)
Parallelization across loop nests is coordinated by the `KrnlParallelPlan` utility class `[src/Conversion/ONNXToKrnl/KrnlParallelPlan.cpp:1-50]()`, which determines optimal loop collapse configurations, cost models, and parallel region boundaries (`krnl.parallel`).

**Parallel Planning Code-Entity Integration**
```mermaid
flowchart TD
    Config["OnnxToKrnlLoweringConfiguration<br/>(enableSpecificParallelOps)"] --> Plan["KrnlParallelPlan<br/>(src/Conversion/ONNXToKrnl/KrnlParallelPlan.cpp)"]
    Plan --> Check{"Cost & Trip Count<br/>meets threshold?"}
    Check -->|"Yes"| TryParallel["tryCreateParallel()<br/>Inserts krnl.parallel"]
    Check -->|"No"| Sequential["Keep Sequential Loops"]
    TryParallel --> Iterate["krnl.iterateIE(...)"]
    Sequential --> Iterate
```
*Sources: `[src/Conversion/ONNXToKrnl/KrnlParallelPlan.cpp:1-50]`, `[src/Conversion/ONNXToKrnl/Tensor/Concat.cpp:109-115]()`*

---

## Summary

The ONNX to Krnl conversion bridges high-level ONNX operations and low-level loop/memory representations in the Krnl dialect. Through robust shape inference, pattern-based rewriting, multi-dialect builders, and advanced performance strategies (tiling, SIMD, and parallel planning), ONNX-MLIR achieves high-performance execution on diverse hardware targets.

*Sources: `[src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:1-457]()`, `[src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp:1-1069]()`*

---

# Page: Krnl Dialect

# Krnl Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Dialects/krnl.md](docs/Dialects/krnl.md)
- [docs/Dialects/zhigh.md](docs/Dialects/zhigh.md)
- [docs/Dialects/zlow.md](docs/Dialects/zlow.md)
- [src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp](src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp)
- [src/Dialect/Krnl/DialectBuilder.cpp](src/Dialect/Krnl/DialectBuilder.cpp)
- [src/Dialect/Krnl/DialectBuilder.hpp](src/Dialect/Krnl/DialectBuilder.hpp)
- [src/Dialect/Krnl/Krnl.td](src/Dialect/Krnl/Krnl.td)
- [src/Dialect/Krnl/KrnlHelper.cpp](src/Dialect/Krnl/KrnlHelper.cpp)
- [src/Dialect/Krnl/KrnlHelper.hpp](src/Dialect/Krnl/KrnlHelper.hpp)
- [src/Dialect/Krnl/KrnlOps.cpp](src/Dialect/Krnl/KrnlOps.cpp)
- [src/Dialect/Krnl/KrnlOps.hpp](src/Dialect/Krnl/KrnlOps.hpp)
- [src/Dialect/Mlir/DialectBuilder.cpp](src/Dialect/Mlir/DialectBuilder.cpp)
- [src/Dialect/Mlir/DialectBuilder.hpp](src/Dialect/Mlir/DialectBuilder.hpp)
- [src/Dialect/Mlir/DialectBuilder.hpp.inc](src/Dialect/Mlir/DialectBuilder.hpp.inc)
- [src/Dialect/ONNX/ONNXOps.hpp](src/Dialect/ONNX/ONNXOps.hpp)
- [src/Support/KrnlSupport.cpp](src/Support/KrnlSupport.cpp)
- [src/Support/KrnlSupport.hpp](src/Support/KrnlSupport.hpp)
- [test/backend/all_test_names.txt](test/backend/all_test_names.txt)
- [utils/pre-onnx-mlir.py](utils/pre-onnx-mlir.py)

</details>



## Purpose and Scope

The Krnl dialect provides loop-based abstractions that serve as an intermediate representation between high-level ONNX operations and low-level LLVM IR. It enables loop-level optimizations such as tiling, permutation, unrolling, and parallelization while maintaining explicit control over memory access patterns and loop structure. This dialect is the target of ONNX-to-Krnl conversion (see [ONNX to Krnl Conversion](#5.1)) and the source for Krnl-to-LLVM lowering (see [Krnl to LLVM Conversion](#5.3)).

The dialect supports:
- Loop structure definition and optimization
- Explicit memory operations (`load`, `store`, `memcpy`)
- Specialized kernels like optimized matrix multiplication
- External function calls for library integration
- Profiling and instrumentation capabilities

Sources: [src/Dialect/Krnl/Krnl.td:1-45]()

---

## Krnl Dialect Architecture

```mermaid
graph TB
    subgraph "Krnl Dialect Definition"
        TD["Krnl.td"] --> DIALECT["KrnlDialect"]
        DIALECT --> TYPES["krnl::LoopType<br/>krnl::StringType"]
    end
    
    subgraph "Loop Operations"
        DEFINE["KrnlDefineLoopsOp<br/>krnl.define_loops"] --> BLOCK["KrnlBlockOp<br/>krnl.block"]
        DEFINE --> PERMUTE["KrnlPermuteOp<br/>krnl.permute"]
        DEFINE --> COLLAPSE["KrnlCollapseOp<br/>krnl.collapse"]
        DEFINE --> UNROLL["KrnlUnrollOp<br/>krnl.unroll"]
        DEFINE --> PARALLEL["KrnlParallelOp<br/>krnl.parallel"]
        BLOCK --> ITERATE["KrnlIterateOp<br/>krnl.iterate"]
        PERMUTE --> ITERATE
        COLLAPSE --> ITERATE
        UNROLL --> ITERATE
        PARALLEL --> ITERATE
    end
    
    subgraph "Memory Operations"
        LOAD["KrnlLoadOp<br/>krnl.load"]
        STORE["KrnlStoreOp<br/>krnl.store"]
        MEMCPY["KrnlMemcpyOp<br/>krnl.memcpy"]
        SEQALLOC["KrnlSeqAllocOp<br/>krnl.seqalloc"]
        SEQEXTRACT["KrnlSeqExtractOp<br/>krnl.seqextract"]
        SEQSTORE["KrnlSeqStoreOp<br/>krnl.seqstore"]
    end
    
    subgraph "Special Operations"
        MATMUL["KrnlMatMulOp<br/>krnl.matmul"]
        CALL["KrnlCallOp<br/>krnl.call"]
        INSTRUMENT["KrnlInstrumentOp<br/>krnl.instrument"]
        GLOBAL["KrnlGlobalOp<br/>krnl.global"]
    end
    
    subgraph "Helper Infrastructure"
        PACK["KrnlIterateOperandPack"] --> HELPER["printBound<br/>printDimAndSymbolList"]
        REGION["KrnlRegionOp"] --> ITERATE
    end

    DIALECT --> DEFINE
    DIALECT --> LOAD
    DIALECT --> MATMUL
    ITERATE --> PACK
```

**Krnl Dialect Component Organization**

This diagram illustrates the correspondence between Krnl dialect concepts and their concrete C++/TableGen implementations (`KrnlDialect`, `KrnlDefineLoopsOp`, `KrnlIterateOp`, `KrnlIterateOperandPack`, etc.).

Sources: [src/Dialect/Krnl/Krnl.td:31-45](), [src/Dialect/Krnl/KrnlOps.cpp:36-64](), [src/Dialect/Krnl/KrnlHelper.hpp:42-87]()

---

## Custom Types

### LoopType

The `krnl::LoopType` represents a loop handle in the Krnl dialect. Loop handles are opaque references to loops that allow loop transformations to be specified independently of loop execution. This separation enables schedule optimization without immediately committing to a specific loop structure.

```mlir
%loops:3 = krnl.define_loops 3
// %loops#0, %loops#1, %loops#2 are values of type !krnl.loop
```

The `LoopType` is defined in the dialect initialization and parsed/printed with the keyword `loop`:

Sources: [src/Dialect/Krnl/KrnlOps.cpp:36-64](), [src/Dialect/Krnl/Krnl.td:31-45]()

### StringType

The `krnl::StringType` represents string values in the Krnl dialect, primarily used for operation attributes and metadata.

Sources: [src/Dialect/Krnl/Krnl.td:47](), [src/Dialect/Krnl/KrnlOps.cpp:52-53]()

---

## Loop Operations

### Loop Definition and Structure

```mermaid
graph LR
    DEFINE["KrnlDefineLoopsOp"] --> OPT["Loop Optimizations<br/>krnl.block, krnl.permute, krnl.collapse"]
    OPT --> ITERATE["KrnlIterateOp"]
    ITERATE --> YIELD["KrnlYieldOp"]
    
    subgraph "Loop Bounds"
        LB["Lower Bound"] --> ITERATE
        UB["Upper Bound"] --> ITERATE
    end
```

**Loop Operation Flow**

This diagram shows how loop operations work together from definition through optimization (`krnl.block`, `krnl.permute`, `krnl.collapse`) to iteration (`krnl.iterate`).

Sources: [src/Dialect/Krnl/Krnl.td:112-138](), [src/Dialect/Krnl/Krnl.td:167-256]()

### KrnlDefineLoopsOp

The `krnl.define_loops` operation creates loop handles without specifying bounds or bodies. This operation is the entry point for loop-based computation in Krnl.

**Syntax:**
```mlir
%loops:N = krnl.define_loops N
```

**Example:**
```mlir
%i, %j, %k = krnl.define_loops 3
```

The operation takes an integer attribute specifying the number of loops and returns that many `!krnl.loop` handles. These handles are used in subsequent optimization and iteration operations.

Sources: [src/Dialect/Krnl/Krnl.td:112-138](), [src/Dialect/Krnl/KrnlOps.cpp:186-217]()

### KrnlIterateOp

The `krnl.iterate` operation executes loops with specified bounds. It is conceptually equivalent to nested for-loops but separates the loop schedule (optimization) from loop execution.

**Syntax:**
```mlir
krnl.iterate (%opt_loops) with (%input_loop -> %iv = lb to ub, ...) {
  // loop body
}
```

**Example:**
```mlir
%i, %j = krnl.define_loops 2
krnl.iterate (%i, %j) with (%i -> %ii = 0 to 10, %j -> %jj = 0 to 20) {
  // Equivalent nested loops over ii and jj
}
```

**Bound Specification:**

Loop bounds can be specified in three ways:

| Bound Type | Example | Description |
|------------|---------|-------------|
| **Constant** | `0 to 10` | Integer literal bounds |
| **SSA Value** | `%N to %M` | Dynamic bounds from SSA values |
| **Affine Map** | `max affine_map<(d0) -> (0, d0-1)>(%i) to min affine_map<(d0) -> (d0+10, N)>(%i)` | Complex bounds using affine maps |

Sources: [src/Dialect/Krnl/Krnl.td:167-256](), [src/Dialect/Krnl/KrnlOps.cpp:244-337]()

**Iteration Arguments:**

`krnl.iterate` supports iteration arguments (similar to `scf.for`) for carrying values across loop iterations:

```mlir
%result = krnl.iterate (%i) with (%i -> %ii = 0 to 10) 
    iter_args(%arg = %init) -> (f32) {
  %new = // compute new value
  krnl.yield %new : f32
}
```

Sources: [src/Dialect/Krnl/Krnl.td:167-256](), [src/Dialect/Krnl/KrnlOps.cpp:339-347]()

### KrnlBlockOp

The `krnl.block` operation tiles a loop by a constant tile size, producing two new loop handles: one for iterating over tiles (block loop) and one for iterating within tiles (local loop).

**Syntax:**
```mlir
%block, %local = krnl.block %loop tile_size : (!krnl.loop) -> (!krnl.loop, !krnl.loop)
```

**Example:**
```mlir
%i = krnl.define_loops 1
%ib, %il = krnl.block %i 4 : (!krnl.loop) -> (!krnl.loop, !krnl.loop)
krnl.iterate (%ib, %il) with (%i -> %ii = 0 to 1024) {
  // Blocked iteration
}
```

Sources: [src/Dialect/Krnl/Krnl.td:421-438](), [src/Dialect/Krnl/KrnlOps.cpp:706-712]()

### KrnlPermuteOp

The `krnl.permute` operation reorders a set of loops according to a permutation map.

**Syntax:**
```mlir
krnl.permute(%loops...) [permutation_map] : !krnl.loop, ...
```

Sources: [src/Dialect/Krnl/Krnl.td:440-505](), [src/Dialect/Krnl/KrnlOps.cpp:718-734]()

### KrnlCollapseOp

The `krnl.collapse` operation fuses two or more perfectly nested loops into a single loop whose trip count is the product of the original trip counts. Operands are given outer-to-inner.

**Syntax:**
```mlir
%fused = krnl.collapse (%loop0, %loop1) : (!krnl.loop, !krnl.loop) -> !krnl.loop
```

Sources: [docs/Dialects/krnl.md:252-267]()

### KrnlUnrollOp

The `krnl.unroll` operation fully unrolls the specified loop.

**Syntax:**
```mlir
krnl.unroll %loop : !krnl.loop
```

Sources: [src/Dialect/Krnl/Krnl.td:507-522]()

### KrnlParallelOp

The `krnl.parallel` operation marks loops for parallel execution.

**Syntax:**
```mlir
krnl.parallel (%loops...) : !krnl.loop, ...
```

Sources: [src/Dialect/Krnl/Krnl.td:524-549]()

Sources: [src/Dialect/Krnl/Krnl.td:112-549]()

---

## Memory and Sequence Operations

### KrnlLoadOp and KrnlStoreOp

The `krnl.load` and `krnl.store` operations provide explicit memory access in the Krnl dialect.

**Syntax:**
```mlir
%value = krnl.load %memref[%indices...] : memref<...>
krnl.store %value, %memref[%indices...] : memref<...>
```

Sources: [src/Dialect/Krnl/Krnl.td:680-752]()

### KrnlMemcpyOp

Copies elements between memrefs with offset support.

**Syntax:**
```mlir
krnl.memcpy %dest, %src, %num_elems, %dest_offset, %src_offset : memref<...>, memref<...>, i64, index, index
```

Sources: [src/Dialect/Krnl/Krnl.td:391-405]()

### Sequence Operations

Operations for ONNX sequence types (`!onnx.Seq`), implemented as memrefs of memrefs:
- `krnl.seqalloc`: Allocates a new sequence.
- `krnl.seqextract`: Extracts an element from a sequence.
- `krnl.seqstore`: Stores an element into a sequence.

Sources: [src/Dialect/Krnl/Krnl.td:273-336]()

Sources: [src/Dialect/Krnl/Krnl.td:273-405](), [src/Dialect/Krnl/Krnl.td:680-752]()

---

## Special Operations

### KrnlMatMulOp

The `krnl.matmul` operation performs optimized tiled matrix multiplication `C = A * B + C` with extensive control over tiling, buffering, and SIMD vectorization.

**Example:**
```mlir
krnl.matmul %a[%c0, %c0], %b[%c0, %c0], %c[%c0, %c0], (%i, %j, %k),
    %c0, %c0, %c0, %c128, %c512, %c256
    {computeTileSize = [32, 32, 32], simdize = true, unroll = false}
```

Sources: [src/Dialect/Krnl/Krnl.td:957-1075](), [src/Dialect/Krnl/KrnlOps.cpp:862-947]()

### KrnlCallOp

The `krnl.call` operation provides a generic mechanism to call external functions, typically used when lowering ONNX operations to optimized library calls.

**Syntax:**
```mlir
krnl.call @function_name(%params...) {numOfOutput = N} : (types...)
```

Sources: [src/Dialect/Krnl/Krnl.td:52-110](), [src/Dialect/Krnl/KrnlOps.cpp:79-166]()

### KrnlInstrumentOp and KrnlGlobalOp

- `krnl.instrument`: Inserts profiling and performance instrumentation.
- `krnl.global`: Represents global constant data.

Sources: [src/Dialect/Krnl/Krnl.td:407-419](), [src/Dialect/Krnl/Krnl.td:645-665]()

---

## Helper Infrastructure

### KrnlIterateOperandPack

The `KrnlIterateOperandPack` class manages operands and bound attributes when constructing `krnl.iterate` operations.

Sources: [src/Dialect/Krnl/KrnlHelper.hpp:42-87](), [src/Dialect/Krnl/KrnlHelper.cpp:89-157]()

### Bound Printing and Parsing & KrnlRegionOp

Helper functions `printBound` and `printDimAndSymbolList` handle custom assembly formatting for bounds. `KrnlRegionOp` creates a region with the `AffineScope` trait.

Sources: [src/Dialect/Krnl/KrnlHelper.cpp:46-85](), [src/Dialect/Krnl/Krnl.td:350-374]()

---

## Krnl-to-Affine Lowering

```mermaid
graph TB
    subgraph "Krnl Dialect Level"
        DEF["krnl.define_loops"] --> OPT["krnl.block / krnl.permute / krnl.collapse"]
        OPT --> ITER["krnl.iterate"]
    end
    
    subgraph "Lowering Infrastructure (ConvertKrnlToAffine.cpp)"
        LOWER["ConvertKrnlToAffine Pass"] --> MOVER["LoopBodyMover"]
        LOWER --> TRIP["CollapseTripCounts"]
    end
    
    subgraph "Target Dialect Level"
        ITER --> AFFINE["affine.for / scf.for"]
        MOVER --> PLACEMENT["Per-tile Buffer Allocation"]
    end

    LOWER --> AFFINE
```

**Krnl to Affine Lowering Flow**

This diagram depicts how high-level Krnl loop structures and optimization recipes are lowered to the Affine dialect using `ConvertKrnlToAffine.cpp`, `LoopBodyMover`, and `CollapseTripCounts`.

The lowering pass (`ConvertKrnlToAffine.cpp`) translates optimization recipes into concrete nested `affine.for` loops. The `LoopBodyMover` class manages the relocation of temporary buffer allocations (like tile-level buffers) into the newly materialized loop nests. Additionally, `CollapseTripCounts` maintains dimension mapping for collapsed loops so that `krnl.get_induction_var_value` can correctly reconstruct multi-dimensional iteration indices.

Sources: [src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp:43-164]()

---

## Operation Summary Table

| Operation | Purpose | Key Attributes |
|-----------|---------|----------------|
| `krnl.define_loops` | Create loop handles | `num_loops` |
| `krnl.iterate` | Execute loops with bounds | `bounds`, `num_optimized_loops` |
| `krnl.block` | Tile loop by constant size | `tile_size` |
| `krnl.permute` | Reorder loops | `map` (permutation) |
| `krnl.collapse` | Fuse nested loops | - |
| `krnl.unroll` | Fully unroll loop | - |
| `krnl.parallel` | Mark loops for parallelization | `num_threads`, `proc_bind` |
| `krnl.load` | Load from memref | - |
| `krnl.store` | Store to memref | - |
| `krnl.memcpy` | Copy between memrefs | - |
| `krnl.seqalloc` | Allocate sequence | - |
| `krnl.seqextract` | Extract from sequence | `copy` |
| `krnl.seqstore` | Store to sequence | - |
| `krnl.matmul` | Optimized matrix multiply | `computeTileSize`, `simdize`, `unroll` |
| `krnl.call` | Call external function | `funcName`, `numOfOutput` |
| `krnl.instrument` | Insert instrumentation | `opName`, `tag`, `nodeName` |
| `krnl.global` | Define global constant | `name`, `value`, `offset`, `alignment` |

Sources: [src/Dialect/Krnl/Krnl.td:1-1500]()

---

# Page: Krnl to LLVM Conversion

# Krnl to LLVM Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BuildOnLinuxOSX.md](docs/BuildOnLinuxOSX.md)
- [docs/BuildOnWindows.md](docs/BuildOnWindows.md)
- [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp](src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp)
- [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.hpp](src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.hpp)
- [src/Conversion/KrnlToLLVM/KrnlCall.cpp](src/Conversion/KrnlToLLVM/KrnlCall.cpp)
- [src/Conversion/KrnlToLLVM/KrnlEntryPoint.cpp](src/Conversion/KrnlToLLVM/KrnlEntryPoint.cpp)
- [src/Conversion/KrnlToLLVM/KrnlFindIndex.cpp](src/Conversion/KrnlToLLVM/KrnlFindIndex.cpp)
- [src/Conversion/KrnlToLLVM/KrnlGlobal.cpp](src/Conversion/KrnlToLLVM/KrnlGlobal.cpp)
- [src/Conversion/KrnlToLLVM/KrnlMemcpy.cpp](src/Conversion/KrnlToLLVM/KrnlMemcpy.cpp)
- [src/Conversion/KrnlToLLVM/KrnlPrint.cpp](src/Conversion/KrnlToLLVM/KrnlPrint.cpp)
- [src/Conversion/KrnlToLLVM/KrnlPrintTensor.cpp](src/Conversion/KrnlToLLVM/KrnlPrintTensor.cpp)
- [src/Conversion/KrnlToLLVM/KrnlRandomNormal.cpp](src/Conversion/KrnlToLLVM/KrnlRandomNormal.cpp)
- [src/Conversion/KrnlToLLVM/KrnlStrlen.cpp](src/Conversion/KrnlToLLVM/KrnlStrlen.cpp)
- [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.cpp](src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.cpp)
- [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.hpp](src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.hpp)
- [src/Conversion/KrnlToLLVM/KrnlUnaryMath.cpp](src/Conversion/KrnlToLLVM/KrnlUnaryMath.cpp)
- [src/Conversion/KrnlToLLVM/KrnlVectorTypeCast.cpp](src/Conversion/KrnlToLLVM/KrnlVectorTypeCast.cpp)
- [src/Conversion/KrnlToLLVM/RuntimeAPI.cpp](src/Conversion/KrnlToLLVM/RuntimeAPI.cpp)
- [src/Conversion/KrnlToLLVM/RuntimeAPI.hpp](src/Conversion/KrnlToLLVM/RuntimeAPI.hpp)
- [src/Runtime/OMExternalConstant.c](src/Runtime/OMExternalConstant.c)
- [test/mlir/conversion/krnl_to_llvm/call_with_return.mlir](test/mlir/conversion/krnl_to_llvm/call_with_return.mlir)
- [test/mlir/conversion/krnl_to_llvm/constants_to_file/big_endian/constants.mlir](test/mlir/conversion/krnl_to_llvm/constants_to_file/big_endian/constants.mlir)
- [test/mlir/conversion/krnl_to_llvm/constants_to_file/big_endian/symbol-postfix.mlir](test/mlir/conversion/krnl_to_llvm/constants_to_file/big_endian/symbol-postfix.mlir)
- [test/mlir/conversion/krnl_to_llvm/constants_to_file/litte_endian/constants.mlir](test/mlir/conversion/krnl_to_llvm/constants_to_file/litte_endian/constants.mlir)
- [test/mlir/conversion/krnl_to_llvm/constants_to_file/litte_endian/symbol-postfix.mlir](test/mlir/conversion/krnl_to_llvm/constants_to_file/litte_endian/symbol-postfix.mlir)
- [test/mlir/conversion/krnl_to_llvm/krnl_category_mapper.mlir](test/mlir/conversion/krnl_to_llvm/krnl_category_mapper.mlir)
- [utils/clone-mlir.sh](utils/clone-mlir.sh)

</details>



## Purpose and Scope
The Krnl to LLVM conversion is the final lowering stage in the ONNX-MLIR compilation pipeline. It transforms `Krnl` dialect operations, along with remaining `Affine`, `SCF`, `Vector`, `Math`, `MemRef`, and other standard MLIR dialects, into the `LLVM` dialect using `ConvertKrnlToLLVMPass` defined in `src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp` [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp:75-181](). This `LLVM` dialect IR can then be translated to LLVM IR and compiled into native machine code.

This conversion implements several critical features:
- **Entry point generation**: Wraps model functions with runtime API calls via `KrnlEntryPointOpLowering` in `src/Conversion/KrnlToLLVM/KrnlEntryPoint.cpp` [src/Conversion/KrnlToLLVM/KrnlEntryPoint.cpp:43-156]() to create C-compatible entry points.
- **Memory management**: Determines ownership of output tensors using `shouldOwn()` and `determineOwnershipForOutputOMTensors()` in `src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp` [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp:92-180]() and integrates with the `OMTensor` runtime via `RuntimeAPIRegistry` in `src/Conversion/KrnlToLLVM/RuntimeAPI.cpp` [src/Conversion/KrnlToLLVM/RuntimeAPI.cpp:62-104]().
- **External constant storage**: Stores large constants using `KrnlGlobalOpLowering` in `src/Conversion/KrnlToLLVM/KrnlGlobal.cpp` [src/Conversion/KrnlToLLVM/KrnlGlobal.cpp:38-112]() and C runtime routines in `src/Runtime/OMExternalConstant.c` [src/Runtime/OMExternalConstant.c:70-193]().

Sources: [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp:75-181](), [src/Conversion/KrnlToLLVM/KrnlEntryPoint.cpp:43-156](), [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp:92-180](), [src/Conversion/KrnlToLLVM/RuntimeAPI.cpp:62-104](), [src/Conversion/KrnlToLLVM/KrnlGlobal.cpp:38-112](), [src/Runtime/OMExternalConstant.c:70-193]()

## Pass Structure
The conversion pipeline is orchestrated through pattern application and module transformations using `populateAffineAndKrnlToLLVMConversion()` and `populateKrnlToLLVMConversion()` declared in `src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.hpp` [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.hpp:27-49]().

Title: Krnl to LLVM Pass Flow
```mermaid
graph TB
    subgraph "Initialization and Analysis"
        A["ModuleOp"] --> B["shouldOwn(Value v)"]
        A --> C["determineOwnershipForOutputOMTensors()"]
    end
    
    subgraph "Pattern Lowering"
        C --> D["KrnlEntryPointOpLowering"]
        D --> E["KrnlGlobalOpLowering"]
        E --> F["KrnlCallOpLowering"]
    end
    
    subgraph "Runtime API Registration"
        F --> G["RuntimeAPIRegistry::RuntimeAPIRegistry()"]
        G --> H["RuntimeAPI::callApi()"]
    end

    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.hpp:27-49](), [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp:92-180](), [src/Conversion/KrnlToLLVM/KrnlEntryPoint.cpp:43-78](), [src/Conversion/KrnlToLLVM/RuntimeAPI.cpp:62-104]()

## Type Conversion System
The conversion uses MLIR's `LLVMTypeConverter` to map high-level types to `LLVM` dialect types. Helper functions like `getRankFromMemRefType()` and `mlirTypeToOnnxType()` are implemented in `src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.cpp` [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.cpp:113-136]() and declared in `src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.hpp` [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.hpp:28-32]().

| Source Type | Target Type | Code Entity / Notes |
|-------------|-------------|---------------------|
| `MemRefType` | `LLVM::LLVMStructType` | Descriptors processed via `getRankFromMemRefType()` [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.cpp:113-128]() |
| `krnl.StringType` | `!llvm.ptr<i8>` | Handled via `getI8PointerType()` [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.hpp:106-107]() |
| `Type` | `int64_t` | Mapped via `mlirTypeToOnnxType()` [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.cpp:130-136]() |

Sources: [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.cpp:113-136](), [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.hpp:28-32](), [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.hpp:106-107]()

## Entry Point Generation
Entry points are generated by `KrnlEntryPointOpLowering` in `src/Conversion/KrnlToLLVM/KrnlEntryPoint.cpp` [src/Conversion/KrnlToLLVM/KrnlEntryPoint.cpp:43-156](). They wrap model functions with dynamic signatures taking opaque pointers (`OMTensorList*`).

Title: Entry Point Lowering Architecture
```mermaid
graph LR
    subgraph "MLIR IR Space"
        A["KrnlEntryPointOp"] --> B["KrnlEntryPointOpLowering::matchAndRewrite()"]
    end
    
    subgraph "LLVM Code Generation"
        B --> C["LLVM::LLVMFuncOp dynamicEntryPointFunc"]
        C --> D["RuntimeAPIRegistry"]
        D --> E["omTensorCreateUntyped"]
    end

    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [src/Conversion/KrnlToLLVM/KrnlEntryPoint.cpp:43-156](), [src/Conversion/KrnlToLLVM/RuntimeAPI.cpp:62-104]()

### Memory Ownership Analysis
The function `shouldOwn(Value v)` in `src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp` [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp:92-125]() determines whether an intermediate tensor or output value owns its storage, interacting with `determineOwnershipForOutputOMTensors()` [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp:127-180](). It traces through `ViewLikeOpInterface` and `arith::SelectOp`.

Title: Ownership Determination Logic
```mermaid
graph TB
    subgraph "Code Entity Space"
        A["shouldOwn(Value v)"] --> B{{"Block Argument or KrnlGlobalOp?"}}
        B -->|Yes| C["Return false (No ownership)"]
        B -->|No| D{{"ViewLikeOpInterface?"}}
        D -->|Yes| E["Trace back via getViewSource()"]
        D -->|No| F{{"arith::SelectOp?"}}
        F -->|Yes| G["Check true and false branches recursively"]
        F -->|No| H["Return true (Owns storage)"]
    end

    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style H fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp:92-180]()

## External Constant Storage and Globals
Constant values and global data are lowered via `KrnlGlobalOpLowering` in `src/Conversion/KrnlToLLVM/KrnlGlobal.cpp` [src/Conversion/KrnlToLLVM/KrnlGlobal.cpp:38-112](). External file constants are managed at runtime by `omLoadConstantData()`, `omGetExternalConstantAddr()`, and `omUnloadConstantData()` in `src/Runtime/OMExternalConstant.c` [src/Runtime/OMExternalConstant.c:70-193]().

Sources: [src/Conversion/KrnlToLLVM/KrnlGlobal.cpp:38-112](), [src/Runtime/OMExternalConstant.c:70-193]()

## Runtime API Integration
The runtime API layer is defined in `src/Conversion/KrnlToLLVM/RuntimeAPI.cpp` [src/Conversion/KrnlToLLVM/RuntimeAPI.cpp:28-104]() through `RuntimeAPI` and `RuntimeAPIRegistry`. It registers C runtime functions such as `omTensorListCreate`, `omTensorCreateUntyped`, `omTensorDestroy`, and `omLoadConstantData` into the MLIR module. Function calls are emitted via `RuntimeAPI::callApi()` [src/Conversion/KrnlToLLVM/RuntimeAPI.cpp:37-54]().

Sources: [src/Conversion/KrnlToLLVM/RuntimeAPI.cpp:28-104]()

## Helper Functions and Utilities
Utilities such as `fillOMTensorWithMemRef()` [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.cpp:138-161](), `getRankFromMemRefType()` [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.cpp:113-128](), and pointer acquisition helpers (`getPointerType`, `getI8PointerType`) in `src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.hpp` [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.hpp:97-108]() facilitate type and memory descriptor conversions during lowering.

Sources: [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.cpp:113-161](), [src/Conversion/KrnlToLLVM/KrnlToLLVMHelper.hpp:97-108]()

---

# Page: Alternative Lowering Targets (TOSA, StableHLO, Linalg)

# Alternative Lowering Targets (TOSA, StableHLO, Linalg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Conversion/ONNXToLinalg/CMakeLists.txt](src/Conversion/ONNXToLinalg/CMakeLists.txt)
- [src/Conversion/ONNXToLinalg/ConvertONNXToLinalg.cpp](src/Conversion/ONNXToLinalg/ConvertONNXToLinalg.cpp)
- [src/Conversion/ONNXToLinalg/Math/MatMul.cpp](src/Conversion/ONNXToLinalg/Math/MatMul.cpp)
- [src/Conversion/ONNXToLinalg/NN/Conv.cpp](src/Conversion/ONNXToLinalg/NN/Conv.cpp)
- [src/Conversion/ONNXToLinalg/ONNXToLinalgCommon.hpp](src/Conversion/ONNXToLinalg/ONNXToLinalgCommon.hpp)
- [src/Conversion/ONNXToStablehlo/Math/Gemm.cpp](src/Conversion/ONNXToStablehlo/Math/Gemm.cpp)
- [src/Conversion/ONNXToStablehlo/NN/Conv.cpp](src/Conversion/ONNXToStablehlo/NN/Conv.cpp)
- [src/Conversion/ONNXToStablehlo/NN/ConvTranspose.cpp](src/Conversion/ONNXToStablehlo/NN/ConvTranspose.cpp)
- [src/Conversion/ONNXToStablehlo/NN/Pooling.cpp](src/Conversion/ONNXToStablehlo/NN/Pooling.cpp)
- [src/Conversion/ONNXToStablehlo/ONNXToStablehloCommon.cpp](src/Conversion/ONNXToStablehlo/ONNXToStablehloCommon.cpp)
- [src/Conversion/ONNXToStablehlo/Tensor/Expand.cpp](src/Conversion/ONNXToStablehlo/Tensor/Expand.cpp)
- [src/Conversion/ONNXToTOSA/CMakeLists.txt](src/Conversion/ONNXToTOSA/CMakeLists.txt)
- [src/Conversion/ONNXToTOSA/ConvertONNXToTOSA.cpp](src/Conversion/ONNXToTOSA/ConvertONNXToTOSA.cpp)
- [src/Conversion/ONNXToTOSA/DialectBuilder.cpp](src/Conversion/ONNXToTOSA/DialectBuilder.cpp)
- [src/Conversion/ONNXToTOSA/DialectBuilder.hpp](src/Conversion/ONNXToTOSA/DialectBuilder.hpp)
- [src/Conversion/ONNXToTOSA/Math/Elementwise.cpp](src/Conversion/ONNXToTOSA/Math/Elementwise.cpp)
- [src/Conversion/ONNXToTOSA/NN/AveragePool.cpp](src/Conversion/ONNXToTOSA/NN/AveragePool.cpp)
- [src/Conversion/ONNXToTOSA/NN/MaxPoolSingleOut.cpp](src/Conversion/ONNXToTOSA/NN/MaxPoolSingleOut.cpp)
- [src/Conversion/ONNXToTOSA/ONNXToTOSACommon.hpp](src/Conversion/ONNXToTOSA/ONNXToTOSACommon.hpp)
- [src/Conversion/ONNXToTOSA/ONNXToTOSACommon.hpp.inc](src/Conversion/ONNXToTOSA/ONNXToTOSACommon.hpp.inc)
- [src/Conversion/ONNXToTOSA/ONNXToTOSALegalizeUtils.cpp](src/Conversion/ONNXToTOSA/ONNXToTOSALegalizeUtils.cpp)
- [src/Conversion/ONNXToTOSA/ONNXToTOSALegalizeUtils.hpp](src/Conversion/ONNXToTOSA/ONNXToTOSALegalizeUtils.hpp)
- [src/Conversion/ONNXToTOSA/Tensor/Concat.cpp](src/Conversion/ONNXToTOSA/Tensor/Concat.cpp)
- [src/Conversion/ONNXToTOSA/Tensor/Split.cpp](src/Conversion/ONNXToTOSA/Tensor/Split.cpp)
- [src/Conversion/ONNXToTOSA/Tensor/SqueezeUnsqueeze.cpp](src/Conversion/ONNXToTOSA/Tensor/SqueezeUnsqueeze.cpp)
- [src/Dialect/ONNX/ONNXOps/NN/Conv.cpp](src/Dialect/ONNX/ONNXOps/NN/Conv.cpp)
- [test/mlir/conversion/onnx_to_linalg/Math/MatMul.mlir](test/mlir/conversion/onnx_to_linalg/Math/MatMul.mlir)
- [test/mlir/conversion/onnx_to_linalg/NN/Conv.mlir](test/mlir/conversion/onnx_to_linalg/NN/Conv.mlir)
- [test/mlir/conversion/onnx_to_stablehlo/NN/ConvTranspose.mlir](test/mlir/conversion/onnx_to_stablehlo/NN/ConvTranspose.mlir)
- [test/mlir/conversion/onnx_to_stablehlo/RNN/LSTM-loop.mlir](test/mlir/conversion/onnx_to_stablehlo/RNN/LSTM-loop.mlir)
- [test/mlir/conversion/onnx_to_stablehlo/Tensor/Expand.mlir](test/mlir/conversion/onnx_to_stablehlo/Tensor/Expand.mlir)
- [test/mlir/conversion/onnx_to_tosa/Math/Elementwise.mlir](test/mlir/conversion/onnx_to_tosa/Math/Elementwise.mlir)
- [test/mlir/conversion/onnx_to_tosa/NN/AveragePool.mlir](test/mlir/conversion/onnx_to_tosa/NN/AveragePool.mlir)
- [test/mlir/conversion/onnx_to_tosa/NN/MaxPoolSingleOut.mlir](test/mlir/conversion/onnx_to_tosa/NN/MaxPoolSingleOut.mlir)
- [test/mlir/conversion/onnx_to_tosa/Tensor/Concat.mlir](test/mlir/conversion/onnx_to_tosa/Tensor/Concat.mlir)
- [test/mlir/conversion/onnx_to_tosa/Tensor/Constant.mlir](test/mlir/conversion/onnx_to_tosa/Tensor/Constant.mlir)
- [test/mlir/conversion/onnx_to_tosa/Tensor/Split.mlir](test/mlir/conversion/onnx_to_tosa/Tensor/Split.mlir)
- [test/mlir/conversion/onnx_to_tosa/Tensor/SqueezeUnsqueeze.mlir](test/mlir/conversion/onnx_to_tosa/Tensor/SqueezeUnsqueeze.mlir)
- [test/mlir/onnx/onnx_decompose_convtranspose.mlir](test/mlir/onnx/onnx_decompose_convtranspose.mlir)

</details>



## Purpose and Scope
This page documents the experimental and alternative conversion paths in ONNX-MLIR: `ONNXToTOSA`, `ONNXToStablehlo`, and `ONNXToLinalg`. While the primary lowering path relies on the `Krnl` dialect, these alternative targets lower high-level ONNX operations directly to standard MLIR upstream dialects (`tosa`, `stablehlo`, and `linalg`), enabling integration with a broader ecosystem of compiler backends, hardware accelerators, and framework runtimes.

---

## 1. TOSA Lowering (`ONNXToTOSA`)

The TOSA (Tensorial Standard Architecture) lowering path converts ONNX operations into operations in the `tosa` dialect. This path is implemented in `src/Conversion/ONNXToTOSA/` and is structured around a pass-wrapper, dedicated dialect builders, and categorized lowering patterns.

### Pass Architecture and Entry Point
The conversion is orchestrated by `FrontendToTosaLoweringPass`, which operates on `ModuleOp` and registers the `--convert-onnx-to-tosa` command-line option [src/Conversion/ONNXToTOSA/ConvertONNXToTOSA.cpp:57-70](). 

During execution, the pass sets up a `TypeConverter` that restricts legal types to signless integers and floating-point types supported by TOSA (`bfloat16`, `float16`, `float32`), while rejecting quantized types in the initial implementation [src/Conversion/ONNXToTOSA/ConvertONNXToTOSA.cpp:82-92](). It defines the conversion target to include `tosa::TosaDialect`, `func::FuncDialect`, and `arith::ArithDialect` [src/Conversion/ONNXToTOSA/ConvertONNXToTOSA.cpp:95-96]().

```mermaid
graph TD
    ModuleOp["ModuleOp"] --> Pass["FrontendToTosaLoweringPass"]
    Pass --> TypeConv["TypeConverter"]
    Pass --> Target["ConversionTarget"]
    Pass --> Patterns["RewritePatternSet"]
    Patterns --> PopPatterns["populateONNXToTOSAConversionPattern"]
    PopPatterns --> Math["Math Patterns (Elementwise, Gemm, Conv)"]
    PopPatterns --> NN["NN Patterns (MaxPool, AveragePool)"]
    PopPatterns --> Tensor["Tensor Patterns (Reshape, Concat, Slice)"]
```
*Sources: [src/Conversion/ONNXToTOSA/ConvertONNXToTOSA.cpp:22-108]()*

### Pattern Organization
Lowering patterns are grouped into functional subdirectories corresponding to ONNX sub-domains:
* **Math**: Element-wise operations (`Elementwise.cpp`), matrix multiplication (`Gemm.cpp`), softmax (`Softmax.cpp`), reductions (`ReduceMean.cpp`), and convolutions (`Conv2D.cpp`) [src/Conversion/ONNXToTOSA/CMakeLists.txt:8-12]().
* **NN**: Pooling operations such as `MaxPoolSingleOut.cpp` and `AveragePool.cpp` [src/Conversion/ONNXToTOSA/CMakeLists.txt:13-14]().
* **Tensor**: Structural operations including `Concat.cpp`, `Constant.cpp`, `Reshape.cpp`, `Resize.cpp`, `Split.cpp`, and `SqueezeUnsqueeze.cpp` [src/Conversion/ONNXToTOSA/CMakeLists.txt:15-20]().

Binary element-wise operations leverage common trait checking and rank equalization through `TosaBuilder` [src/Conversion/ONNXToTOSA/Math/Elementwise.cpp:45-96](). Unary operations like `onnx.Relu` are lowered directly to `tosa.clamp` [test/mlir/conversion/onnx_to_tosa/Math/Elementwise.mlir:3-10](), and `onnx.Neg` lowers to `tosa.negate` [test/mlir/conversion/onnx_to_tosa/Math/Elementwise.mlir:27-34]().

### Dialect Builders and Shape Helpers
To aid in constructing TOSA IR, ONNX-MLIR provides `TosaBuilder`, extending `DialectBuilder` [src/Conversion/ONNXToTOSA/DialectBuilder.hpp:34-37]() and offering helper functions for constant creation, rank expansion, broadcasting, and transpositions [src/Conversion/ONNXToTOSA/DialectBuilder.hpp:41-70]().

Dynamic and static shapes are reconciled using `IndexExprBuilderForTosa`, which bridges ONNX shape inference with TOSA's requirements for shape and tensor dimension representations [src/Conversion/ONNXToTOSA/DialectBuilder.hpp:99-110](). Legalization utils such as `CreateOpAndInfer` perform local shape inference during pattern rewriting [src/Conversion/ONNXToTOSA/ONNXToTOSALegalizeUtils.hpp:45-74]().

*Sources: [src/Conversion/ONNXToTOSA/ConvertONNXToTOSA.cpp:22-108](), [src/Conversion/ONNXToTOSA/DialectBuilder.hpp:34-110](), [src/Conversion/ONNXToTOSA/ONNXToTOSALegalizeUtils.hpp:45-74]()*, and [src/Conversion/ONNXToTOSA/CMakeLists.txt:3-26]().

---

## 2. StableHLO Lowering (`ONNXToStablehlo`)

The StableHLO lowering path provides an alternative bridge from the ONNX dialect to StableHLO primitives. Similar in architectural pattern organization to `ONNXToTOSA`, it targets high-level graph serialization and portability across MLIR-compatible runtimes.

*Sources: [src/Conversion/ONNXToStablehlo/NN/Conv.cpp](), [src/Conversion/ONNXToStablehlo/ONNXToStablehloCommon.cpp]()*.

---

## 3. Linalg Lowering (`ONNXToLinalg`)

The `ONNXToLinalg` conversion path translates high-level ONNX operations (such as `onnx.MatMul` and `onnx.Conv`) into structured control flow and loop nests represented by the `linalg` and `tensor` dialects [src/Conversion/ONNXToLinalg/ConvertONNXToLinalg.cpp:41-65]().

### Pass Architecture and Options
The conversion pass `ConvertONNXToLinalgPass` is defined via TableGen (`Passes.td`) and generated declarations [src/Conversion/ONNXToLinalg/ConvertONNXToLinalg.cpp:34-43](). It accepts two key configuration options:
1. `linalgOps`: A regex string specifying which operations to convert [src/Conversion/ONNXToLinalg/ConvertONNXToLinalg.cpp:70-74]().
2. `useLinalgPath`: A boolean flag determining whether the global Linalg fallback path is enabled [src/Conversion/ONNXToLinalg/ConvertONNXToLinalg.cpp:70-74]().

### Operation Filtering and Regex Matcher
Before converting an operation, ONNX-MLIR checks whether the operation qualifies using `shouldConvertToLinalg()` [src/Conversion/ONNXToLinalg/ONNXToLinalgCommon.hpp:37-78](). This function inspects the `linalgOps` option string via `EnableByRegexOption` to perform precise dialect-qualified matching (e.g., matching `onnx.MatMul` or `*.MatMul`) [src/Conversion/ONNXToLinalg/ONNXToLinalgCommon.hpp:51-78]().

```mermaid
graph TD
    Op["Operation* op"] --> CheckFunc["shouldConvertToLinalg"]
    CheckFunc --> EmptyCheck{"linalgOps.empty()?"}
    EmptyCheck -->|Yes| DefaultTrue["Return true (default conversion)"]
    EmptyCheck -->|No| GetName["Extract opNameWithDialect"]
    GetName --> Matcher["linalgOpsMatcher->isEnabled"]
    Matcher --> ReturnRes["Return boolean match result"]
```
*Sources: [src/Conversion/ONNXToLinalg/ONNXToLinalgCommon.hpp:37-78]()*.

---

## 4. Enabling Alternative Targets

Alternative lowering targets are invoked via `onnx-mlir-opt` or compiler option APIs. To run the TOSA lowering pass on an ONNX model represented in MLIR:

```bash
onnx-mlir-opt --shape-inference --convert-onnx-to-tosa model.mlir
```
*Sources: [test/mlir/conversion/onnx_to_tosa/Math/Elementwise.mlir:1]()*

Similarly, the Linalg conversion pass can be explicitly invoked with custom regex filtering for targeted op lowering:

```bash
onnx-mlir-opt --convert-onnx-to-linalg="linalg-ops=onnx.MatMul use-linalg-path=true" model.mlir
```
*Sources: [src/Conversion/ONNXToLinalg/ConvertONNXToLinalg.cpp:41-78]()*

---

# Page: Helper Utilities and Infrastructure

# Helper Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp](src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp)
- [src/Dialect/Krnl/DialectBuilder.cpp](src/Dialect/Krnl/DialectBuilder.cpp)
- [src/Dialect/Krnl/DialectBuilder.hpp](src/Dialect/Krnl/DialectBuilder.hpp)
- [src/Dialect/Krnl/Krnl.td](src/Dialect/Krnl/Krnl.td)
- [src/Dialect/Krnl/KrnlHelper.cpp](src/Dialect/Krnl/KrnlHelper.cpp)
- [src/Dialect/Krnl/KrnlHelper.hpp](src/Dialect/Krnl/KrnlHelper.hpp)
- [src/Dialect/Krnl/KrnlOps.cpp](src/Dialect/Krnl/KrnlOps.cpp)
- [src/Dialect/Krnl/KrnlOps.hpp](src/Dialect/Krnl/KrnlOps.hpp)
- [src/Dialect/Mlir/DialectBuilder.cpp](src/Dialect/Mlir/DialectBuilder.cpp)
- [src/Dialect/Mlir/DialectBuilder.hpp](src/Dialect/Mlir/DialectBuilder.hpp)
- [src/Dialect/Mlir/DialectBuilder.hpp.inc](src/Dialect/Mlir/DialectBuilder.hpp.inc)
- [src/Support/Diagnostic.cpp](src/Support/Diagnostic.cpp)
- [src/Support/Diagnostic.hpp](src/Support/Diagnostic.hpp)

</details>



This page provides a high-level overview of the shared utility systems, builder classes, shape computation helpers, and diagnostic infrastructure used throughout the ONNX-MLIR codebase. These utilities abstract away MLIR boilerplate, unify expression handling across dialects, and ensure consistent error reporting during compilation.

For detailed information, refer to the child pages:
- For builder systems and target vector support, see [Multi-Dialect Builders](#6.1).
- For symbolic shape handling and index expressions, see [Index Expressions and Shape Computation](#6.2).
- For operation shape helpers, interfaces, and diagnostics, see [Operation Helper Classes](#6.3).

## Purpose and Scope

Helper utilities in ONNX-MLIR bridge high-level ONNX semantics and low-level MLIR/Krnl construction. They are organized into three core pillars:
1. **Multi-Dialect Builders**: Streamline the creation of operations across `krnl`, `math`, `memref`, `vector`, and `affine` dialects [src/Dialect/Mlir/DialectBuilder.hpp:37-66]().
2. **Index Expressions**: Provide unified handling of static and dynamic dimensions during loop bound calculation and shape inference [src/Dialect/Krnl/KrnlHelper.hpp:22]().
3. **Operation Helper Classes & Diagnostics**: Manage shape inference contexts (`ONNXOpShapeHelper`), verification interfaces, and structured diagnostic messages [src/Support/Diagnostic.hpp:27-80]().

```mermaid
graph TB
    subgraph "Infrastructure & Utilities"
        DB["Multi-Dialect Builders<br/>(KrnlBuilder, MathBuilder, etc.)"]
        IE["Index Expressions<br/>(IndexExpr, IndexExprBuilder)"]
        OH["Operation Helpers & Diagnostics<br/>(ONNXOpShapeHelper, Diagnostic)"]
    end
    
    subgraph "Compilation Pipeline Roles"
        Lowering["ONNX-to-Krnl Lowering & SIMD Generation"]
        ShapeInf["Shape Inference & Loop Bounds"]
        Verif["Semantic Verification & Error Emissions"]
    end
    
    DB --> Lowering
    IE --> ShapeInf
    OH --> Verif
    
    style DB fill:#f9f9f9
    style IE fill:#f9f9f9
    style OH fill:#f9f9f9
```

**Diagram: Overview of Helper Utilities and Infrastructure**

Sources: [src/Dialect/Mlir/DialectBuilder.hpp:37-66](), [src/Dialect/Krnl/KrnlHelper.hpp:22](), [src/Support/Diagnostic.hpp:27-80]()

## Multi-Dialect Builders

The builder infrastructure centers around `DialectBuilder` and composite wrappers like `MultiDialectBuilder`. They allow developers to instantiate and mix builders for `KrnlBuilder`, `MathBuilder`, `MemRefBuilder`, `VectorBuilder`, and others using clean, template-based member access without manual boilerplate [src/Dialect/Mlir/DialectBuilder.hpp:37-66]().

For details on the builder hierarchy, pattern expansion, and vector machine support (`VectorMachineSupport`), see [Multi-Dialect Builders](#6.1).

Sources: [src/Dialect/Mlir/DialectBuilder.hpp:37-66]()

## Index Expressions and Shape Computation

To handle both compile-time static dimensions and runtime dynamic dimensions uniformly, ONNX-MLIR employs the `IndexExpr` framework [src/Dialect/Krnl/KrnlHelper.hpp:22](). Backed by `IndexExprBuilder` and `DimsExpr`, this system translates shape attributes and tensor dimensions into affine expressions or SSA values seamlessly.

For details on expression construction, lowering to affine maps, and use in loop bound calculations, see [Index Expressions and Shape Computation](#6.2).

Sources: [src/Dialect/Krnl/KrnlHelper.hpp:22]()

## Operation Helper Classes and Diagnostics

Operations in the ONNX dialect rely on helper classes—most notably the `ONNXOpShapeHelper` hierarchy—to compute output shapes and manage type inferences prior to lowering. Additionally, the `Diagnostic` class provides standardized error emission utilities for attribute out-of-range checks, rank mismatches, and unexpected dimensions [src/Support/Diagnostic.hpp:27-80]().

```mermaid
graph LR
    subgraph "Diagnostic API"
        Diag["onnx_mlir::Diagnostic"]
        EmitRange["emitAttributeOutOfRangeError"]
        EmitRank["emitInputsMustHaveSameRankError"]
        EmitVal["emitDimensionHasUnexpectedValueError"]
    end
    
    subgraph "Target"
        Op["mlir::Operation"]
    end
    
    Diag --> EmitRange
    Diag --> EmitRank
    Diag --> EmitVal
    
    EmitRange --> Op
    EmitRank --> Op
    EmitVal --> Op
    
    style Diag fill:#f9f9f9
```

**Diagram: Diagnostic Utility Interaction with Operations**

For details on shape helper hierarchies, dialect interfaces (`ShapeInference`, `ResultTypeInference`, `HasOnnxSubgraph`), and diagnostic methods, see [Operation Helper Classes](#6.3).

Sources: [src/Support/Diagnostic.hpp:27-80](), [src/Support/Diagnostic.cpp:21-71]()

---

# Page: Multi-Dialect Builders

# Multi-Dialect Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp](src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp)
- [src/Dialect/Krnl/DialectBuilder.cpp](src/Dialect/Krnl/DialectBuilder.cpp)
- [src/Dialect/Krnl/DialectBuilder.hpp](src/Dialect/Krnl/DialectBuilder.hpp)
- [src/Dialect/Krnl/Krnl.td](src/Dialect/Krnl/Krnl.td)
- [src/Dialect/Krnl/KrnlHelper.cpp](src/Dialect/Krnl/KrnlHelper.cpp)
- [src/Dialect/Krnl/KrnlHelper.hpp](src/Dialect/Krnl/KrnlHelper.hpp)
- [src/Dialect/Krnl/KrnlOps.cpp](src/Dialect/Krnl/KrnlOps.cpp)
- [src/Dialect/Krnl/KrnlOps.hpp](src/Dialect/Krnl/KrnlOps.hpp)
- [src/Dialect/Mlir/DialectBuilder.cpp](src/Dialect/Mlir/DialectBuilder.cpp)
- [src/Dialect/Mlir/DialectBuilder.hpp](src/Dialect/Mlir/DialectBuilder.hpp)
- [src/Dialect/Mlir/DialectBuilder.hpp.inc](src/Dialect/Mlir/DialectBuilder.hpp.inc)
- [src/Dialect/Mlir/VectorMachineSupport.cpp](src/Dialect/Mlir/VectorMachineSupport.cpp)
- [src/Dialect/Mlir/VectorMachineSupport.hpp](src/Dialect/Mlir/VectorMachineSupport.hpp)
- [src/Dialect/ONNX/DialectBuilder.cpp](src/Dialect/ONNX/DialectBuilder.cpp)
- [src/Dialect/ONNX/DialectBuilder.hpp](src/Dialect/ONNX/DialectBuilder.hpp)
- [src/Dialect/ONNX/Transforms/Recompose.cpp](src/Dialect/ONNX/Transforms/Recompose.cpp)
- [test/mlir/onnx/onnx_recompose.mlir](test/mlir/onnx/onnx_recompose.mlir)
- [test/mlir/onnx/onnx_recompose_combine_parallel_conv.mlir](test/mlir/onnx/onnx_recompose_combine_parallel_conv.mlir)
- [test/mlir/onnx/onnx_recompose_locations.mlir](test/mlir/onnx/onnx_recompose_locations.mlir)

</details>



## Purpose and Scope

Multi-Dialect Builders provide a composable, type-safe API for generating operations across multiple MLIR dialects within a single code generation context. The system uses template-based composition (`MultiDialectBuilder<T1, T2, ...>`) to combine specialized builders (`KrnlBuilder`, `MemRefBuilder`, `MathBuilder`, `VectorBuilder`, `OnnxBuilder`, etc.) into a unified interface. This architecture enables lowering passes to emit operations from different dialects without manual context switching, simplifying the implementation of complex transformations that span multiple abstraction levels.

The builder system is central to ONNX-MLIR's compilation pipeline, where ONNX operations are progressively lowered through Krnl dialect to LLVM IR. Each lowering pass composes the specific builders it needs—for example, `MultiDialectBuilder<KrnlBuilder, IndexExprBuilderForKrnl, MathBuilder, MemRefBuilder, VectorBuilder>` provides loop construction, shape computation, arithmetic, memory management, and SIMD operations in a single object.

For information about IndexExpr (symbolic shape computation used with builders), see [Index Expressions and Shape Computation](#6.2). For ONNX-to-Krnl lowering patterns that extensively use these builders, see [ONNX to Krnl Conversion](#5.1). For Krnl dialect operations themselves, see [Krnl Dialect](#5.2).

**Sources:** `[src/Conversion/ONNXToKrnl/Math/Reduction.cpp:285-287]()`, `[src/Dialect/ONNX/DialectBuilder.hpp:29-35]()`

## Core Architecture

### Base DialectBuilder Class

All builder classes inherit from `DialectBuilder`, which encapsulates an MLIR `OpBuilder` and `Location`:

```mermaid
classDiagram
    class DialectBuilder {
        -OpBuilder* builder
        -Location location
        +OpBuilder& getBuilder()
        +Location getLoc()
        #OpBuilder& b()
        #Location loc()
    }
    
    class MathBuilder {
        +Value add(Value, Value)
        +Value mul(Value, Value)
        +Value constant(Type, double)
        +Value select(Value, Value, Value)
        +bool splatToMatch(Value&, Value&)
    }
    
    class MemRefBuilder {
        +Value load(Value, ValueRange)
        +void store(Value, Value, ValueRange)
        +AllocOp alloc(MemRefType)
        +AllocOp alignedAlloc(MemRefType, int64_t)
        +Value dim(Value, int64_t)
    }
    
    class KrnlBuilder {
        +ValueRange defineLoops(int64_t)
        +void iterate(ValueRange, ValueRange, ValueRange, ValueRange)
        +void parallel(ValueRange)
        +void matmul(Value, Value, Value)
        +void printf(StringRef, Value)
    }
    
    class VectorBuilder {
        +Value load(VectorType, Value, ValueRange)
        +Value splat(VectorType, Value)
        +Value fma(Value, Value, Value)
        +Value reduction(CombiningKind, Value)
    }

    class OnnxBuilder {
        +Value abs(Value)
        +Value add(Value, Value)
        +Value cast(Type, Value, IntegerAttr, TypeAttr, bool)
        +Value constant(Attribute)
        +Value conv(...)
        +Value matmul(Type, Value, Value, bool)
    }
    
    DialectBuilder <|-- MathBuilder
    DialectBuilder <|-- MemRefBuilder
    DialectBuilder <|-- KrnlBuilder
    DialectBuilder <|-- VectorBuilder
    DialectBuilder <|-- OnnxBuilder
```

**Sources:** `[src/Dialect/Mlir/DialectBuilder.hpp:37-66]()`, `[src/Dialect/ONNX/DialectBuilder.hpp:29-35]()`

### MultiDialectBuilder Pattern

`MultiDialectBuilder` is a variadic template that composes multiple builder types into a single object through recursive template specialization. Each template parameter adds a corresponding member field, enabling uniform access to operations from different dialects.

**Diagram: MultiDialectBuilder Composition Mechanism**

```mermaid
graph TB
    subgraph "Template Specialization Chain"
        Base["MultiDialectBuilder<>"]
        
        Base --> Step1["MultiDialectBuilder<MathBuilder><br/>+ MathBuilder math"]
        Step1 --> Step2["MultiDialectBuilder<MathBuilder, MemRefBuilder><br/>+ MemRefBuilder mem"]
        Step2 --> Step3["MultiDialectBuilder<MathBuilder, MemRefBuilder, KrnlBuilder><br/>+ KrnlBuilder krnl"]
    end
    
    subgraph "Usage in Lowering Pass"
        Typedef["typedef MultiDialectBuilder<KrnlBuilder,<br/>  IndexExprBuilderForKrnl,<br/>  MathBuilder,<br/>  MemRefBuilder,<br/>  VectorBuilder> MDBuilder"]
        
        Typedef --> Instantiate["MDBuilder create(rewriter, loc)"]
        Instantiate --> Use1["create.krnl.defineLoops()"]
        Instantiate --> Use2["create.krnlIE.getShapeAsDims()"]
        Instantiate --> Use3["create.math.add()"]
        Instantiate --> Use4["create.mem.alignedAlloc()"]
        Instantiate --> Use5["create.vec.load()"]
    end
```

**Builder Member Field Mapping**

| Template Specialization | Member Field | Dialect Operations |
|-------------------------|--------------|-------------------|
| `MultiDialectBuilder<MathBuilder, ...>` | `math` | `arith.addf`, `arith.mulf`, `math.sqrt`, `arith.select` |
| `MultiDialectBuilder<MemRefBuilder, ...>` | `mem` | `memref.alloc`, `memref.load`, `memref.store`, `memref.dim` |
| `MultiDialectBuilder<KrnlBuilder, ...>` | `krnl` | `krnl.define_loops`, `krnl.iterate`, `krnl.load`, `krnl.matmul` |
| `MultiDialectBuilder<VectorBuilder, ...>` | `vec` | `vector.load`, `vector.fma`, `vector.reduction`, `vector.splat` |
| `MultiDialectBuilder<OnnxBuilder, ...>` | `onnx` | `onnx.abs`, `onnx.add`, `onnx.matmul`, `onnx.conv` |
| `MultiDialectBuilder<SCFBuilder, ...>` | `scf` | `scf.for`, `scf.if`, `scf.parallel`, `scf.yield` |
| `MultiDialectBuilder<AffineBuilder, ...>` | `affine` | `affine.for`, `affine.load`, `affine.store`, `affine.apply` |
| `MultiDialectBuilder<IndexExprBuilderForKrnl, ...>` | `krnlIE` | IndexExpr operations with Krnl ops |
| `MultiDialectBuilder<LLVMBuilder, ...>` | `llvm` | `llvm.add`, `llvm.call`, `llvm.getelementptr`, `llvm.load` |

**Sources:** `[src/Dialect/Krnl/DialectBuilder.hpp:361-393]()`, `[src/Conversion/ONNXToKrnl/Math/Reduction.cpp:285-287]()`

## Key Builder Classes

### MathBuilder

Provides arithmetic and mathematical operations with automatic type handling for integers, floats, and vectors. Includes automatic splatting when combining scalars with vectors.

**Key Methods:**
- **Arithmetic:** `add()`, `sub()`, `mul()`, `div()`, `rem()`, `neg()`, `abs()` `[src/Dialect/Mlir/DialectBuilder.hpp:125-150]()`
- **Bitwise:** `andi()`, `ori()`, `xori()`, `shli()`, `shri()` `[src/Dialect/Mlir/DialectBuilder.hpp:127-145]()`
- **Mathematical:** `sqrt()`, `exp()`, `log()`, `pow()`, `ceil()`, `floor()`, `tanh()`, `cos()`, `erf()` `[src/Dialect/Mlir/DialectBuilder.hpp:128-150]()`

**Sources:** `[src/Dialect/Mlir/DialectBuilder.cpp:55-182]`, `[src/Dialect/Mlir/DialectBuilder.hpp:86-150]()`

### MemRefBuilder

Manages memory allocation, load/store operations, and MemRef manipulations with support for alignment, SIMD padding, and dynamic shapes.

**Key Operations:**
- **Allocation:** `alloc()`, `alignedAlloc()`, `alignedAllocWithSimdPadding()` `[src/Dialect/Mlir/DialectBuilder.hpp:256-439]()`
- **Load/Store:** Common interface `load()`, `loadIE()`, `store()`, `storeIE()` supporting offsets in least-significant dimensions `[src/Dialect/Krnl/KrnlHelper.hpp:35-43]()`
- **Reshaping:** `reshape()`, `reshapeToFlatInnermost()`, `reshapeToFlat2D()`, `reshapeFromFlat()` `[src/Dialect/Mlir/DialectBuilder.hpp:256-439]()`

**Sources:** `[src/Dialect/Mlir/DialectBuilder.hpp:256-439]()`, `[src/Dialect/Krnl/KrnlHelper.hpp:35-43]()`

### KrnlBuilder

Specialized builder for Krnl dialect operations, providing loop construction (`defineLoops`, `block`, `permute`, `parallel`, `iterate`, `iterateIE`), memory operations (`load`, `store`, `prefetch`), and runtime library calls (`matmul`, `printf`) `[src/Dialect/Krnl/DialectBuilder.hpp:26-142]()`.

**Sources:** `[src/Dialect/Krnl/DialectBuilder.hpp:26-142]()`, `[src/Dialect/Krnl/DialectBuilder.cpp:60-191]()`

### VectorBuilder

Handles vector operations including load/store, splat/broadcast (`splat()`, `broadcast()`), reductions (`reduction()`), FMA (`fma()`), and SIMD transformations `[src/Dialect/Mlir/DialectBuilder.hpp:539-611]()`.

**Sources:** `[src/Dialect/Mlir/DialectBuilder.hpp:539-611]()`

### OnnxBuilder

Inherits from `DialectBuilder` and provides helper methods to build ONNX dialect operations with shape inference (`createOpAndInferShapes`, `createTypedOpAndInferShapes`) `[src/Dialect/ONNX/DialectBuilder.hpp:29-43]()`.

**Key Methods:**
- `abs()`, `add()`, `argMax()`, `cast()`, `ceil()`, `clip()`, `concat()`, `constant()`, `conv()`, `dequantizeLinear()`, `div()`, `dim()`, `matmul()`, `mul()`, `pad()`, `reduceSum()`, `transpose()` `[src/Dialect/ONNX/DialectBuilder.hpp:45-186]()`.

**Sources:** `[src/Dialect/ONNX/DialectBuilder.hpp:29-186]`, `[src/Dialect/ONNX/DialectBuilder.cpp:30-175]()`

### VectorMachineSupport

`VectorMachineSupport` manages architecture-specific vector lengths and target configuration. It provides utilities to query hardware SIMD vector widths, assisting builders and conversion passes in generating appropriate vector operations for target hardware (such as AVX, SME, or z16 vector facilities).

**Sources:** `[src/Dialect/Mlir/VectorMachineSupport.hpp:1-50]`, `[src/Dialect/Mlir/DialectBuilder.hpp:31-32]()`

## Common Patterns

### Load/Store with Offsets

All memory builders support a common load/store interface with optional offsets applied to least significant dimensions:

```mermaid
graph LR
    subgraph "Load with Offsets"
        Input["load(memref, indices, offsets)"]
        Input --> Compute["addOffsetToLeastSignificant()<br/>indices[-n:] += offsets"]
        Compute --> Execute["Create Load Op:<br/>KrnlLoadOp or<br/>AffineLoadOp or<br/>memref.load"]
    end
    
    subgraph "IndexExpr Variant"
        InputIE["loadIE(memref, IndexExpr[], offsets)"]
        InputIE --> Convert["IndexExpr::getValues()"]
        Convert --> Compute
    end
```

**Sources:** `[src/Dialect/Krnl/DialectBuilder.hpp:35-43]()`, `[src/Dialect/Krnl/DialectBuilder.cpp:61-84]()`

### SIMD Iteration and Reduction Patterns

`simdIterateIE()` provides automatic vectorization with scalar fallback for non-multiple trip counts, while `simdReduceIE()` performs vectorized reductions with separate SIMD accumulation and final scalar reduction `[src/Dialect/Mlir/DialectBuilder.hpp.inc:136-539]()`.

**Sources:** `[src/Dialect/Mlir/DialectBuilder.hpp.inc:136-539]()`, `[src/Dialect/Krnl/DialectBuilder.cpp:360-381]()`

## Usage in Lowering Passes

Multi-Dialect Builders enable lowering passes to compose exactly the dialects they need. For example, reduction passes combine `KrnlBuilder`, `IndexExprBuilderForKrnl`, `MathBuilder`, `MemRefBuilder`, `VectorBuilder`, and `SCFBuilder` to generate efficient vectorized loops and reductions `[src/Conversion/ONNXToKrnl/Math/Reduction.cpp:285-287]()`.

**Sources:** `[src/Conversion/ONNXToKrnl/Math/Reduction.cpp:285-287]()`, `[src/Conversion/ONNXToKrnl/Math/MatMul.cpp:283-326]()`

---

# Page: Index Expressions and Shape Computation

# Index Expressions and Shape Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Dialect/Mlir/IndexExpr.cpp](src/Dialect/Mlir/IndexExpr.cpp)
- [src/Dialect/Mlir/IndexExpr.hpp](src/Dialect/Mlir/IndexExpr.hpp)
- [src/Dialect/Mlir/IndexExprBuilder.cpp](src/Dialect/Mlir/IndexExprBuilder.cpp)
- [src/Dialect/Mlir/IndexExprBuilder.hpp](src/Dialect/Mlir/IndexExprBuilder.hpp)
- [src/Dialect/Mlir/IndexExprDetail.cpp](src/Dialect/Mlir/IndexExprDetail.cpp)
- [src/Dialect/Mlir/IndexExprDetail.hpp](src/Dialect/Mlir/IndexExprDetail.hpp)
- [src/Dialect/ONNX/ONNXOps/Math/Gemm.cpp](src/Dialect/ONNX/ONNXOps/Math/Gemm.cpp)
- [src/Dialect/ONNX/ONNXOps/Math/MatMul.cpp](src/Dialect/ONNX/ONNXOps/Math/MatMul.cpp)
- [src/Dialect/ONNX/ONNXOps/NN/Dropout.cpp](src/Dialect/ONNX/ONNXOps/NN/Dropout.cpp)
- [src/Dialect/ONNX/ONNXOps/NN/RoiAlign.cpp](src/Dialect/ONNX/ONNXOps/NN/RoiAlign.cpp)
- [src/Dialect/ONNX/ONNXOps/Quantize/DequantizeLinear.cpp](src/Dialect/ONNX/ONNXOps/Quantize/DequantizeLinear.cpp)
- [src/Dialect/ONNX/ONNXOps/Quantize/QuantizeLinear.cpp](src/Dialect/ONNX/ONNXOps/Quantize/QuantizeLinear.cpp)
- [src/Dialect/ONNX/ONNXOps/RNN/RNN.cpp](src/Dialect/ONNX/ONNXOps/RNN/RNN.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/Expand.cpp](src/Dialect/ONNX/ONNXOps/Tensor/Expand.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/OneHot.cpp](src/Dialect/ONNX/ONNXOps/Tensor/OneHot.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/Pad.cpp](src/Dialect/ONNX/ONNXOps/Tensor/Pad.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/Range.cpp](src/Dialect/ONNX/ONNXOps/Tensor/Range.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/Slice.cpp](src/Dialect/ONNX/ONNXOps/Tensor/Slice.cpp)

</details>



## Purpose and Scope

Index Expressions (`IndexExpr`) provide a unified abstraction for representing and manipulating integer-valued expressions during ONNX-MLIR compilation. The system enables symbolic shape computation, affine map construction, and runtime value tracking throughout the lowering process from the ONNX dialect to the Krnl dialect and beyond [src/Dialect/Mlir/IndexExpr.hpp:1-50](), [src/Dialect/Mlir/IndexExprBuilder.hpp:1-75]().

The `IndexExpr` system addresses a fundamental challenge in compiler construction: managing expressions that may be compile-time constants, symbolic affine expressions, or runtime values within a single unified interface. This enables shape computation and loop bound generation to work seamlessly across static and dynamic dimensions.

Sources: [src/Dialect/Mlir/IndexExpr.hpp:1-50](), [src/Dialect/Mlir/IndexExprBuilder.hpp:1-75]()

## Core Concepts

### IndexExpr Abstraction

An `IndexExpr` represents an integer value that can take one of several forms:
- `LiteralIndexExpr`: Compile-time constant integer (`isLiteral() == true`) [src/Dialect/Mlir/IndexExpr.hpp:83-84]()
- `AffineIndexExpr`: Affine expression over dimensions and symbols (`isAffine() == true`) [src/Dialect/Mlir/IndexExpr.hpp:99-103]()
- `NonAffineIndexExpr`: Runtime SSA value (`!isAffine() && !isLiteral()`) [src/Dialect/Mlir/IndexExpr.hpp:85-89]()
- `PredicateIndexExpr`: Boolean expression (`isPredType() == true`) [src/Dialect/Mlir/IndexExpr.hpp:95-98]()
- `QuestionmarkIndexExpr`: Unknown/uninitialized (`isQuestionmark() == true`) [src/Dialect/Mlir/IndexExpr.hpp:91-94]()
- `UndefinedIndexExpr`: Uninitialized or error state [src/Dialect/Mlir/IndexExpr.hpp:80-81]()
- `DimIndexExpr`: Variable in affine dialects (runtime dimensions or loop indices) [src/Dialect/Mlir/IndexExpr.hpp:104-112]()
- `SymbolIndexExpr`: Constant in a given scope (runtime parameters known to be constant) [src/Dialect/Mlir/IndexExpr.hpp:115-116]()

Sources: [src/Dialect/Mlir/IndexExpr.hpp:33-119](), [src/Dialect/Mlir/IndexExprDetail.hpp:30-67]()

### IndexExprScope

An `IndexExprScope` manages the context for creating affine expressions by tracking dimensions and symbols [src/Dialect/Mlir/IndexExpr.hpp:120-128](). All `IndexExpr` objects created within the same scope share dimension and symbol mappings, ensuring consistency in affine map construction.

Title: IndexExprScope and IndexExpr creation context
```mermaid
graph TB
    Scope["IndexExprScope"]
    Builder["IndexExprBuilder"]
    
    Scope --> |"tracks"| Dims["DimsList<br/>(affine dims)"]
    Scope --> |"tracks"| Syms["SymbolsList<br/>(affine symbols)"]
    
    Builder --> |"uses"| Scope
    
    IE1["IndexExprLiteral"]
    IE2["IndexExprAffine"]
    IE3["IndexExprNonAffine"]
    
    Builder --> |"creates"| IE1
    Builder --> |"creates"| IE2
    Builder --> |"creates"| IE3
    
    IE2 --> |"references"| Dims
    IE2 --> |"references"| Syms
```

Sources: [src/Dialect/Mlir/IndexExpr.cpp:42-96](), [src/Dialect/Mlir/IndexExpr.hpp:120-150]()

## IndexExpr Type Hierarchy

Title: IndexExpr type hierarchy and operations
```mermaid
graph TB
    subgraph "IndexExprTypes"
        Base["IndexExpr<br/>(base representation)"]
        
        Base --> Literal["LiteralIndexExpr<br/>isLiteral() == true"]
        Base --> Affine["AffineIndexExpr<br/>isAffine() == true"]
        Base --> NonAffine["NonAffineIndexExpr<br/>!isAffine() && !isLiteral()"]
        Base --> Pred["PredicateIndexExpr<br/>isPredType() == true"]
        Base --> QM["QuestionmarkIndexExpr<br/>isQuestionmark() == true"]
    end
    
    subgraph "SpecializedTypes"
        Literal --> DimIE["DimIndexExpr<br/>For dimension values"]
        Literal --> SymIE["SymbolIndexExpr<br/>For symbol values"]
    end
    
    subgraph "Operations"
        Affine --> AffineOps["AffineOperations<br/>add, mul, floorDiv, ceilDiv"]
        NonAffine --> RuntimeOps["RuntimeOperations<br/>Generates code at runtime"]
    end
```

Sources: [src/Dialect/Mlir/IndexExpr.hpp:76-119](), [src/Dialect/Mlir/IndexExprDetail.hpp:30-86]()

## Creating IndexExprs with IndexExprBuilder

The `IndexExprBuilder` provides factory methods for extracting index expressions from operation attributes, operands, and shaped types [src/Dialect/Mlir/IndexExprBuilder.hpp:48-150](). Subclasses implement `IndexExprValueProvider` (`getConst`, `getVal`, `getShapeVal`) or use `IndexExprBuilderWithProvider` [src/Dialect/Mlir/IndexExprBuilder.hpp:78-87]().

Title: IndexExpr creation patterns
```mermaid
graph LR
    subgraph "InputSources"
        Const["ConstantInt64"]
        MLIRVal["MLIRValue<br/>SSA value"]
        Attr["Attribute<br/>IntegerAttr"]
        MemRef["MemRefDimension<br/>via memref.dim"]
    end
    
    subgraph "IndexExprBuilderMethods"
        Const --> |"LitIE(val)"| LiteralExpr["LiteralIndexExpr"]
        MLIRVal --> |"getIntAsDim(value)"| DimExpr["DimIndexExpr"]
        Attr --> |"getIntFromArrayAsLiteral()"| LiteralExpr2["LiteralIndexExpr"]
        MemRef --> |"getShapeAsDim()"| DimList["DimsExprVector"]
    end
    
    subgraph "Operations"
        LiteralExpr --> Add["add/mul/sub/div"]
        DimExpr --> Add
        Add --> Result["ResultIndexExpr"]
    end
```

Sources: [src/Dialect/Mlir/IndexExprBuilder.hpp:78-150](), [src/Dialect/Mlir/IndexExprBuilder.cpp:80-153]()

## Usage in Shape Computation

`IndexExpr` is central to ONNX shape inference and shape helper implementations such as `ONNXSliceOpShapeHelper` [src/Dialect/ONNX/ONNXOps/Tensor/Slice.cpp:28-140](), `ONNXGenericMatMulOpShapeHelper` [src/Dialect/ONNX/ONNXOps/Math/MatMul.cpp:47-165](), `ONNXRangeOpShapeHelper` [src/Dialect/ONNX/ONNXOps/Tensor/Range.cpp:27-79](), and `ONNXGemmOpShapeHelper` [src/Dialect/ONNX/ONNXOps/Math/Gemm.cpp:28-118]().

Title: IndexExpr in shape computation workflow
```mermaid
graph TB
    subgraph "ShapeHelperClass"
        ShapeHelper["ONNXOpShapeHelper"]
        
        ShapeHelper --> |"contains"| OutputDims["outputDims<br/>vector&lt;DimsExpr&gt;"]
        ShapeHelper --> |"uses"| IEBuilder["IndexExprBuilder"]
        ShapeHelper --> |"operates in"| IEScope["IndexExprScope"]
    end
    
    subgraph "ShapeComputationFlow"
        Op["ONNXOperation"]
        Op --> |"1. create"| ShapeHelper
        ShapeHelper --> |"2. computeShape()"| Compute["SymbolicComputation<br/>Using IndexExpr"]
        Compute --> |"3. stores in"| OutputDims
        OutputDims --> |"4. used by"| TypeInfer["TypeInference<br/>updateType()"]
    end
```

Sources: [src/Dialect/ONNX/ONNXOps/Tensor/Slice.cpp:28-140](), [src/Dialect/ONNX/ONNXOps/Math/MatMul.cpp:47-165]()

## Usage in Loop Bounds

The Krnl dialect uses `IndexExpr` extensively for loop bound specification through `KrnlIterateOperandPack` and related kernel builder routines.

Title: IndexExpr usage in Krnl loop bounds
```mermaid
graph TB
    subgraph "LoopDefinition"
        DefineLoops["krnl.define_loops"]
        DefineLoops --> |"produces"| LoopHandles["LoopHandles"]
    end
    
    subgraph "BoundSpecification"
        Pack["KrnlIterateOperandPack"]
        IE_LB["LowerBound<br/>IndexExpr"]
        IE_UB["UpperBound<br/>IndexExpr"]
        
        IE_LB --> |"pushIndexExprBound()"| Pack
        IE_UB --> |"pushIndexExprBound()"| Pack
    end
    
    subgraph "IterateOperation"
        Pack --> |"used to build"| Iterate["krnl.iterate"]
        LoopHandles --> Iterate
    end
```

Sources: [src/Dialect/Mlir/IndexExpr.hpp:1-150]()

## Key IndexExpr Operations and Arithmetic

Arithmetic (`+`, `-`, `*`, `/`, `ceilDiv`, `floorDiv`, `mod`), comparison (`eq`, `lt`, `gt`), `clamp`, and `select` (`IndexExpr::select()`) allow complex calculations that automatically maintain affine properties when possible and fall back to SSA values (`getValue()`) when non-linear or non-affine operations occur [src/Dialect/Mlir/IndexExpr.hpp:56-75](), [src/Dialect/Mlir/IndexExprDetail.hpp:80-86]().

Sources: [src/Dialect/Mlir/IndexExpr.hpp:56-75](), [src/Dialect/Mlir/IndexExprDetail.hpp:80-86]()

---

# Page: Operation Helper Classes

# Operation Helper Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Dialect/ONNX/ONNXOps/Additional/Custom.cpp](src/Dialect/ONNX/ONNXOps/Additional/Custom.cpp)
- [src/Dialect/ONNX/ONNXOps/Math/Bernoulli.cpp](src/Dialect/ONNX/ONNXOps/Math/Bernoulli.cpp)
- [src/Dialect/ONNX/ONNXOps/Math/RandomNormal.cpp](src/Dialect/ONNX/ONNXOps/Math/RandomNormal.cpp)
- [src/Dialect/ONNX/ONNXOps/Math/RandomNormalLike.cpp](src/Dialect/ONNX/ONNXOps/Math/RandomNormalLike.cpp)
- [src/Dialect/ONNX/ONNXOps/Sequence/Sequence.cpp](src/Dialect/ONNX/ONNXOps/Sequence/Sequence.cpp)
- [src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp](src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/Compress.cpp](src/Dialect/ONNX/ONNXOps/Tensor/Compress.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/Constant.cpp](src/Dialect/ONNX/ONNXOps/Tensor/Constant.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/ConstantOfShape.cpp](src/Dialect/ONNX/ONNXOps/Tensor/ConstantOfShape.cpp)
- [src/Interface/ShapeHelperOpInterface.cpp](src/Interface/ShapeHelperOpInterface.cpp)
- [src/Interface/ShapeHelperOpInterface.hpp](src/Interface/ShapeHelperOpInterface.hpp)
- [src/Support/Diagnostic.cpp](src/Support/Diagnostic.cpp)
- [src/Support/Diagnostic.hpp](src/Support/Diagnostic.hpp)

</details>



## Purpose and Scope

Operation Helper Classes provide infrastructure for analyzing and computing shape information, operand/attribute metadata, and operation-specific logic for ONNX operations during compilation. These classes assist in shape inference (see [Shape Inference and Helpers](#2.2)), canonicalization, and lowering to Krnl dialect (see [ONNX to Krnl Conversion](#5.1)).

This page covers:
- The `ONNXOpShapeHelper` class hierarchy and its lifecycle
- Operation interfaces (`ShapeInference`, `ResultTypeInference`, `HasOnnxSubgraph`)
- Operation-specific helper implementations
- Attribute and operand management utilities
- Diagnostics support for reporting malformed operations and out-of-range attributes

Sources: [src/Interface/ShapeHelperOpInterface.hpp:1-30](), [src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp:1-46]()

## ONNXOpShapeHelper Hierarchy

The `ONNXOpShapeHelper` class forms the base of a hierarchy that provides shape computation capabilities for ONNX operations. Each operation that requires custom shape logic derives its own helper class from this base.

```mermaid
graph TB
    ShapeHelperOpInterface["ShapeHelperOpInterface"]
    ONNXOpShapeHelper["ONNXOpShapeHelper"]
    
    subgraph "Element-wise Operations"
        ONNXUnaryOpShapeHelper["ONNXUnaryOpShapeHelper"]
        ONNXBroadcastOpShapeHelper["ONNXBroadcastOpShapeHelper"]
    end
    
    subgraph "Math Operations"
        ONNXMatMulOpShapeHelper["ONNXMatMulOpShapeHelper"]
        ONNXGemmOpShapeHelper["ONNXGemmOpShapeHelper"]
        ONNXReduceOpShapeHelper["ONNXReduceOpShapeHelper"]
    end
    
    subgraph "NN Operations"
        ONNXConvOpShapeHelper["ONNXConvOpShapeHelper"]
        ONNXPoolOpShapeHelper["ONNXPoolOpShapeHelper"]
        ONNXBatchNormOpShapeHelper["ONNXBatchNormOpShapeHelper"]
    end
    
    subgraph "Tensor Operations"
        ONNXConstantOfShapeOpShapeHelper["ONNXConstantOfShapeOpShapeHelper"]
        ONNXCompressOpShapeHelper["ONNXCompressOpShapeHelper"]
        ONNXConstantOpShapeHelper["ONNXConstantOpShapeHelper"]
    end
    
    ShapeHelperOpInterface -.-> ONNXOpShapeHelper
    ONNXOpShapeHelper --> ONNXUnaryOpShapeHelper
    ONNXOpShapeHelper --> ONNXBroadcastOpShapeHelper
    ONNXOpShapeHelper --> ONNXMatMulOpShapeHelper
    ONNXOpShapeHelper --> ONNXGemmOpShapeHelper
    ONNXOpShapeHelper --> ONNXReduceOpShapeHelper
    ONNXOpShapeHelper --> ONNXConvOpShapeHelper
    ONNXOpShapeHelper --> ONNXPoolOpShapeHelper
    ONNXOpShapeHelper --> ONNXBatchNormOpShapeHelper
    ONNXOpShapeHelper --> ONNXConstantOfShapeOpShapeHelper
    ONNXOpShapeHelper --> ONNXCompressOpShapeHelper
    ONNXOpShapeHelper --> ONNXConstantOpShapeHelper
```

Sources: [src/Interface/ShapeHelperOpInterface.hpp:30-100](), [src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp:143-172]()

### Base Class Structure

The `ONNXOpShapeHelper` base class provides key state and virtualization for shape inference and lowering:

| Member | Type | Purpose |
|--------|------|---------|
| `op` | `mlir::Operation*` | The operation being analyzed |
| `operands` | `mlir::ValueRange` | Operation operands |
| `scope` | `IndexExprScope*` | Scope for index expressions |
| `createIE` | `IndexExprBuilder*` | Builder for index expressions |
| `privateOutputsDims` | `std::vector<DimsExpr>` | Computed output dimensions |

**Key Methods:**

- `computeShape()`: Pure virtual method that subclasses override to output shape expressions [src/Interface/ShapeHelperOpInterface.hpp:82-100]().
- `computeShapeAndAssertOnFailure()`: Computes shape and asserts if it fails [src/Interface/ShapeHelperOpInterface.hpp:102-104]().
- `computeShapeAndUpdateType(elementType, encoding)`: Invokes `computeShape()` and updates the operation's result types [src/Interface/ShapeHelperOpInterface.hpp:105-115]().
- `getOutputDims(int n)`: Returns the computed dimensions for output `n` [src/Interface/ShapeHelperOpInterface.hpp:116-127]().
- `setOutputDims(DimsExpr &dims, int n, bool refineShape)`: Sets and refines output dimensions [src/Interface/ShapeHelperOpInterface.hpp:128-132](), [src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp:77-137]().

Sources: [src/Interface/ShapeHelperOpInterface.hpp:30-157](), [src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp:143-172]()

## Operation Interfaces and Op-Specific Helpers

ONNX operations leverage several core interfaces to define their typing and shape inference behavior:

1. **`ShapeInference`**: Interface requiring an `inferShapes` method to determine result tensor shapes and element types at compile time (e.g., `ONNXConstantOfShapeOp::inferShapes` [src/Dialect/ONNX/ONNXOps/Tensor/ConstantOfShape.cpp:111-139](), `ONNXCompressOp::inferShapes` [src/Dialect/ONNX/ONNXOps/Tensor/Compress.cpp:114-124]()).
2. **`ResultTypeInference`**: Interface implemented by operations that provide a `resultTypeInference()` method to compute output types from attributes and operand types independently of shape inference (e.g., `ONNXConstantOfShapeOp::resultTypeInference()` [src/Dialect/ONNX/ONNXOps/Tensor/ConstantOfShape.cpp:97-105](), `ONNXConstantOp::resultTypeInference()` [src/Dialect/ONNX/ONNXOps/Tensor/Constant.cpp:51-76]()).
3. **`HasOnnxSubgraph`**: Interface for control flow operations containing regions/subgraphs (such as `Loop`, `If`, `Scan`), managing nested block arguments and region inference.

### Example: ConstantOfShape Shape Helper

`ONNXConstantOfShapeOpShapeHelper` computes output dimensions based on a 1D tensor input that specifies target dimensions, handling empty input tensors by producing a scalar output:

```cpp
template <>
LogicalResult ONNXConstantOfShapeOpShapeHelper::computeShape() {
  ONNXConstantOfShapeOpAdaptor operandAdaptor(operands);
  Value input = operandAdaptor.getInput();
  DimsExpr outputDims;
  auto inputShape = mlir::cast<RankedTensorType>(input.getType()).getShape();
  if (inputShape[0] == 0) {
    outputDims.clear();
  } else {
    createIE->getIntFromArrayAsDims(input, outputDims);
  }
  setOutputDims(outputDims);
  return success();
}
```

Sources: [src/Dialect/ONNX/ONNXOps/Tensor/ConstantOfShape.cpp:28-45]()

### Example: Compress Shape Helper

`ONNXCompressOpShapeHelper` handles dynamic squeezing/compression along an optional axis, assigning a questionmark index expression for dynamic dimension analysis:

```cpp
template <>
LogicalResult ONNXCompressOpShapeHelper::computeShape() {
  ONNXCompressOp compressOp = mlir::dyn_cast<ONNXCompressOp>(op);
  ONNXCompressOpAdaptor operandAdaptor(operands);
  Value input = operandAdaptor.getInput();
  Value cond = operandAdaptor.getCondition();
  // ... validates rank, axis, and allocates DimsExpr with QuestionmarkIndexExpr
  setOutputDims(outputDims, /*n*/ 0, /*refineShape*/ false);
  return success();
}
```

Sources: [src/Dialect/ONNX/ONNXOps/Tensor/Compress.cpp:27-75]()

Sources: [src/Dialect/ONNX/ONNXOps/Tensor/ConstantOfShape.cpp:28-45](), [src/Dialect/ONNX/ONNXOps/Tensor/Compress.cpp:27-75](), [src/Dialect/ONNX/ONNXOps/Tensor/Constant.cpp:27-41]()

## Helper Infrastructure for Attributes and Operands

Beyond shape helpers, the codebase provides utility functions for common operations on ONNX operation attributes and operands.

### Attribute Helper Functions

```mermaid
graph TB
    subgraph "Attribute Access"
        OptionalAttr["getOptionalAttributeValue<T>"]
        ArrayAttr["getArrayAttrFromAttribute"]
    end
    
    subgraph "Attribute Validation"
        CheckPads["checkPadsAttribute"]
        CheckStrides["checkStridesAttribute"]
        CheckDilations["checkDilationsAttribute"]
    end
    
    subgraph "Defaults"
        GetPadsDefault["getDefaultPads"]
        GetStridesDefault["getDefaultStrides"]
    end
```

Sources: [src/Interface/ShapeHelperOpInterface.hpp:1-50](), [src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp:39-68]()

### Operand Helper Functions

Operand analysis utilities (`hasShapeAndRank`, `getShape`, `getRank`, `getElementType`, etc.) inspect input `Value` handles without modifying IR. Broadcasting helpers determine broadcasted types across binary element-wise or reduction operations.

Sources: [src/Interface/ShapeHelperOpInterface.hpp:133-146]()

## Diagnostics Support

The `Diagnostic` class (`src/Support/Diagnostic.hpp` [src/Support/Diagnostic.hpp:27-80]()) provides a centralized set of static utilities to emit consistent error messages and verify constraints during verification phases of ONNX operations:

```mermaid
graph LR
    OpVerification["Operation verification()"] --> DiagCheck{"Check fails?"}
    DiagCheck -->|Yes| DiagnosticClass["Diagnostic API"]
    DiagnosticClass --> OutOfRange["emitAttributeOutOfRangeError"]
    DiagnosticClass --> RankErr["emitInputsMustHaveSameRankError"]
    DiagnosticClass --> DimErr["emitDimensionsMustHaveSameValueError"]
    DiagCheck -->|No| Success["return success()"]
```

**Key Diagnostic APIs:**
- `emitAttributeOutOfRangeError`: Reports an attribute value violating valid numerical boundaries [src/Support/Diagnostic.cpp:21-38]().
- `emitInputsMustHaveSameRankError`: Asserts that two operand inputs share equal tensor ranks [src/Support/Diagnostic.cpp:40-55]().
- `emitDimensionsMustHaveSameValueError`: Validates matching dimension constraints across inputs [src/Support/Diagnostic.cpp:57-71]().
- `emitOperandHasUnexpectedRankError`: Verifies specific operand rank expectations [src/Support/Diagnostic.cpp:73-81]().
- `emitDimensionHasUnexpectedValueError`: Checks dimension constants or expected values [src/Support/Diagnostic.cpp:83-93]().

Sources: [src/Support/Diagnostic.hpp:27-80](), [src/Support/Diagnostic.cpp:21-113]()

## Shape Helper Interface Integration

The `ShapeHelperOpInterface` connects operations to their shape helpers, enabling uniform shape computation across the compiler pipeline during shape inference and lowering passes.

```mermaid
sequenceDiagram
    participant Pass as Pass / Lowering
    participant Op as ONNX Operation
    participant Helper as ONNXOpShapeHelper
    participant Builder as IndexExprBuilder
    
    Pass->>Op: inferShapes() or Lowering Pattern
    Op->>Helper: getShapeHelper(op, operands, builder, scope)
    Helper->>Helper: computeShape()
    Helper->>Builder: Gather DimsExpr
    Helper-->>Op: update types / return DimsExpr
```

Sources: [src/Interface/ShapeHelperOpInterface.hpp:82-143](), [src/Dialect/ONNX/ONNXOps/Tensor/ConstantOfShape.cpp:111-139]()

---

# Page: Accelerator Support

# Accelerator Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Accelerators/Accelerator.cpp](src/Accelerators/Accelerator.cpp)
- [src/Accelerators/Accelerator.hpp](src/Accelerators/Accelerator.hpp)
- [src/Accelerators/CMakeLists.txt](src/Accelerators/CMakeLists.txt)
- [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp](src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp)
- [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.hpp](src/Accelerators/NNPA/Compiler/NNPACompilerOptions.hpp)
- [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp](src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/CMakeLists.txt](src/Accelerators/NNPA/Conversion/ONNXToZHigh/CMakeLists.txt)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp](src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp)
- [src/Accelerators/NNPA/NNPAAccelerator.cpp](src/Accelerators/NNPA/NNPAAccelerator.cpp)
- [src/Accelerators/NNPA/NNPAAccelerator.hpp](src/Accelerators/NNPA/NNPAAccelerator.hpp)
- [src/Accelerators/NNPA/Pass/NNPAPasses.hpp](src/Accelerators/NNPA/Pass/NNPAPasses.hpp)
- [src/Compiler/CMakeLists.txt](src/Compiler/CMakeLists.txt)
- [src/Tools/onnx-mlir-opt/CMakeLists.txt](src/Tools/onnx-mlir-opt/CMakeLists.txt)
- [src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp](src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp)
- [src/Tools/onnx-mlir-reduce/CMakeLists.txt](src/Tools/onnx-mlir-reduce/CMakeLists.txt)
- [src/Tools/onnx-mlir-reduce/onnx-mlir-reduce.cpp](src/Tools/onnx-mlir-reduce/onnx-mlir-reduce.cpp)
- [src/onnx-mlir.cpp](src/onnx-mlir.cpp)
- [test/mlir/driver/compile_phases.mlir](test/mlir/driver/compile_phases.mlir)
- [test/mlir/driver/static_quantization.mlir](test/mlir/driver/static_quantization.mlir)

</details>



This document describes the accelerator plugin architecture in ONNX-MLIR, which enables specialized hardware accelerators to integrate into the compilation pipeline. The architecture provides a clean abstraction layer for accelerators to register custom dialects, optimization passes, and code generation strategies while maintaining compatibility with the standard ONNX-MLIR compilation flow.

Sources: [src/Accelerators/Accelerator.hpp:62-170](), [src/Accelerators/NNPA/NNPAAccelerator.cpp:1-50]()

## Accelerator Plugin Architecture

The accelerator system is built around a plugin architecture where each accelerator implementation extends the `Accelerator` base class and registers itself with the compiler (`[src/Accelerators/Accelerator.hpp:62-170]()`). This design allows multiple accelerator types to coexist and enables clean separation between core compiler functionality and accelerator-specific code.

```mermaid
graph TB
    subgraph "Accelerator Interface"
        BASE["Accelerator<br/>base class"]
        FACTORY["createNNPA()<br/>factory"]
    end
    
    subgraph "NNPA Implementation"
        SINGLETON["NNPAAccelerator<br/>singleton"]
        INSTANCE["getInstance()"]
        VERSION["getVersionNumber()"]
    end
    
    subgraph "Registration Points"
        REG_DIAL["registerDialects()<br/>ZHigh/ZLow"]
        REG_PASS["registerPasses()<br/>DevicePlacement"]
        CONFIG["configurePasses()<br/>configurePassesNNPA()"]
    end
    
    subgraph "Integration Hooks"
        ADD_PASSES["addPasses()<br/>addPassesNNPA()"]
        CONV_TARGET["conversionTargetONNXToKrnl()"]
        REWRITE["rewritePatternONNXToKrnl()"]
        TYPE_CONV["convertTensorTypeToMemRefType()"]
    end
    
    FACTORY --> SINGLETON
    SINGLETON --> INSTANCE
    SINGLETON --> VERSION
    
    SINGLETON --> REG_DIAL
    SINGLETON --> REG_PASS
    SINGLETON --> CONFIG
    
    SINGLETON --> ADD_PASSES
    SINGLETON --> CONV_TARGET
    SINGLETON --> REWRITE
    SINGLETON --> TYPE_CONV
```

**Accelerator Lifecycle and Hook Points**

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:46-189](), [src/Accelerators/Accelerator.hpp:62-170]()

---

## 7.1. NNPA Accelerator Overview

The reference implementation of this architecture supports the IBM Telum Neural Network Processing Assist (NNPA) accelerator (`[src/Accelerators/NNPA/NNPAAccelerator.cpp:11-32]()`). The NNPA accelerator architecture detects hardware generation levels (such as M14/z16 or M15/z16+) to configure saturation handling, hardware features, and runtime library dependencies (`[src/Accelerators/NNPA/NNPAAccelerator.cpp:51-92]`, [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:53-58]() ).

For detailed information about the NNPA accelerator architecture, compiler options, and the compilation pipeline, see [NNPA Accelerator Overview](#7.1).

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:11-92](), [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:51-109]()

---

## 7.2. ZHigh and ZLow Dialects

To represent workloads at different abstraction levels, the NNPA integration introduces two custom MLIR dialects: **ZHigh** for high-level machine learning operations and **ZLow** for low-level hardware instructions (`[src/Accelerators/NNPA/NNPAAccelerator.cpp:111-115]()`). These dialects use specialized `ZTensor` and `ZMemRef` types with layout attributes (such as stickified formats) to manage data transformations (`[src/Accelerators/NNPA/NNPAAccelerator.cpp:184-189]`).

For detailed documentation on the ZHigh and ZLow dialects, layout attributes, stick/unstick data transformations, and quantization support, see [ZHigh and ZLow Dialects](#7.2).

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:111-115](), [src/Accelerators/NNPA/NNPAAccelerator.cpp:170-189]()

---

## 7.3. Device Placement and Optimization

Optimizing workloads for NNPA requires determining whether operations execute on the CPU or the accelerator (`[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:5-25]()`). The compiler provides heuristic-based device placement passes, cost models, quantization selection passes, and layout propagation optimizations (`[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:111-168]`, [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:25-99]() ).

For details on device placement heuristics, quantization selection, and NNPA-specific optimizations like stick/unstick fusion, see [Device Placement and Optimization](#7.3).

Sources: [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:111-168](), [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:25-99]()

---

## 7.4. NNPA Runtime (`zdnnx`)

The runtime layer bridges generated compiled artifacts with the underlying IBM `zdnn` library (`[src/Accelerators/NNPA/NNPAAccelerator.cpp:61-82]()`). It manages operation wrappers, memory initialization, stickification helpers, and sequential or OpenMP-split execution modes.

For documentation on the NNPA runtime layer, operation wrappers, and `OMRuntimeNNPA` initialization, see [NNPA Runtime (zdnnx)](#7.4).

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:61-82]()

---

# Page: NNPA Accelerator Overview

# NNPA Accelerator Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp](src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp)
- [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.hpp](src/Accelerators/NNPA/Compiler/NNPACompilerOptions.hpp)
- [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp](src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/CMakeLists.txt](src/Accelerators/NNPA/Conversion/ONNXToZHigh/CMakeLists.txt)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp](src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXLegalityCheck.cpp](src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXLegalityCheck.cpp)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXLegalityCheck.hpp](src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXLegalityCheck.hpp)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHigh.cpp](src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHigh.cpp)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHigh.td](src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHigh.td)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHighCommon.cpp](src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHighCommon.cpp)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHighCommon.hpp](src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHighCommon.hpp)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/RewriteONNXForZHigh.cpp](src/Accelerators/NNPA/Conversion/ONNXToZHigh/RewriteONNXForZHigh.cpp)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/RewriteONNXForZHigh.td](src/Accelerators/NNPA/Conversion/ONNXToZHigh/RewriteONNXForZHigh.td)
- [src/Accelerators/NNPA/NNPAAccelerator.cpp](src/Accelerators/NNPA/NNPAAccelerator.cpp)
- [src/Accelerators/NNPA/Pass/NNPAPasses.hpp](src/Accelerators/NNPA/Pass/NNPAPasses.hpp)
- [test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/extended-layout-transform-mul.mlir](test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/extended-layout-transform-mul.mlir)
- [test/mlir/accelerators/nnpa/conversion/onnx-to-zhigh/pool.mlir](test/mlir/accelerators/nnpa/conversion/onnx-to-zhigh/pool.mlir)
- [test/mlir/accelerators/nnpa/conversion/rewrite-onnx-for-zhigh-arch15.mlir](test/mlir/accelerators/nnpa/conversion/rewrite-onnx-for-zhigh-arch15.mlir)
- [test/mlir/accelerators/nnpa/conversion/rewrite-onnx-for-zhigh.mlir](test/mlir/accelerators/nnpa/conversion/rewrite-onnx-for-zhigh.mlir)

</details>



## Purpose and Scope

This document describes the Neural Network Processing Assist (NNPA) accelerator integration in ONNX-MLIR. NNPA is a hardware accelerator available on IBM z16 (Telum) and newer processors (z16+). The ONNX-MLIR compiler provides support for automatically offloading compatible operations to NNPA hardware via zDNN library calls for improved performance.

For details on the ZHigh and ZLow dialect operations, see [ZHigh and ZLow Dialects](#7.2). For device placement algorithms and optimization strategies, see [Device Placement and Optimization](#7.3).

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:10-13]()

## Accelerator Plugin Architecture

NNPA integration follows ONNX-MLIR's accelerator plugin pattern, implementing a singleton `NNPAAccelerator` class (`src/Accelerators/NNPA/NNPAAccelerator.hpp`) that extends the base `Accelerator` interface. This architecture enables the compiler to transparently support accelerator-specific transformations while maintaining separation from the core compilation infrastructure.

```mermaid
graph TB
    subgraph "Code Entity Space: Plugin Initialization"
        FACTORY["createNNPA()"] --> SINGLETON["NNPAAccelerator::getInstance()"]
        SINGLETON --> INSTANCE["NNPAAccelerator::NNPAAccelerator()"]
    end
    
    subgraph "Accelerator Interface Implementation"
        INSTANCE --> REG_DIAL["NNPAAccelerator::registerDialects()"]
        INSTANCE --> REG_PASS["NNPAAccelerator::registerPasses()"]
        INSTANCE --> CONF_PASS["NNPAAccelerator::configurePasses()"]
        INSTANCE --> ADD_PASS["NNPAAccelerator::addPasses()"]
    end
    
    subgraph "Registered Dialects & Passes"
        REG_DIAL --> ZHIGH_D["zhigh::ZHighDialect"]
        REG_DIAL --> ZLOW_D["zlow::ZLowDialect"]
        REG_PASS --> ONNX_ZHIGH["onnx_mlir::createONNXToZHighPass()"]
        REG_PASS --> REWRITE_ZHIGH["onnx_mlir::createRewriteONNXForZHighPass()"]
        REG_PASS --> DEV_PLACE["onnx_mlir::createDevicePlacementPass()"]
    end
    
    INSTANCE --> LIBS["addCompilerConfig(CCM_SHARED_LIB_DEPS, ['RuntimeNNPA', 'zdnn'])"]
```
*Figure 1: NNPA plugin architecture linking `NNPAAccelerator` code entities to dialect and pass registration.*

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:41-82](), [src/Accelerators/NNPA/NNPAAccelerator.cpp:104-177]()

### NNPAAccelerator Singleton

The `NNPAAccelerator` class is implemented as a singleton accessed via `NNPAAccelerator::getInstance()` [src/Accelerators/NNPA/NNPAAccelerator.cpp:46-50](). It configures shared library dependencies such as `RuntimeNNPA` and `zdnn` (along with OpenMP runtime libraries like `ompruntime` or `gomp` when parallel execution is enabled) [src/Accelerators/NNPA/NNPAAccelerator.cpp:61-81]().

| Method | Role / Code Entity |
|--------|---------------------|
| `createNNPA()` | Factory function defined at [src/Accelerators/NNPA/NNPAAccelerator.cpp:42]() |
| `getInstance()` | Returns the singleton `NNPAAccelerator*` instance [src/Accelerators/NNPA/NNPAAccelerator.cpp:46-50]() |
| `getVersionNumber()` | Computes hardware version from `NNPALevel::M14` or `NNPALevel::M15` [src/Accelerators/NNPA/NNPAAccelerator.cpp:86-91]() |
| `registerDialects()` | Registers `zhigh::ZHighDialect` and `zlow::ZLowDialect` [src/Accelerators/NNPA/NNPAAccelerator.cpp:111-115]() |
| `registerPasses()` | Registers passes like `createDevicePlacementPass()`, `createONNXToZHighPass()`, and `zlow::ZLowRewritePass` [src/Accelerators/NNPA/NNPAAccelerator.cpp:117-177]() |

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:41-82](), [src/Accelerators/NNPA/NNPAAccelerator.cpp:86-91](), [src/Accelerators/NNPA/NNPAAccelerator.cpp:111-177]()

## Two-Level Dialect System

NNPA operations are represented using two custom MLIR dialects that provide different abstraction levels:

```mermaid
graph LR
    subgraph "High-Level: ZHigh Dialect"
        ZHIGH_ADD["zhigh::ZHighAddOp"]
        ZHIGH_MATMUL["zhigh::ZHighMatMulOp"]
        ZHIGH_CONV["zhigh::ZHighConv2DOp"]
        ZHIGH_STICK["zhigh::ZHighStickOp"]
        ZHIGH_UNSTICK["zhigh::ZHighUnstickOp"]
    end
    
    subgraph "Low-Level: ZLow Dialect"
        ZLOW_ADD["zlow::ZLowAddOp"]
        ZLOW_MATMUL["zlow::ZLowMatMulOp"]
        ZLOW_CONV["zlow::ZLowConv2DOp"]
        ZLOW_STICK["zlow::ZLowStickOp"]
        ZLOW_UNSTICK["zlow::ZLowUnstickOp"]
    end
    
    subgraph "Type System & Layouts"
        Z_TENSOR["RankedTensorType with ZTensorEncodingAttr"]
        MEMREF["MemRefType with Affine Layout Maps"]
    end
    
    ZHIGH_ADD --> ZLOW_ADD
    ZHIGH_MATMUL --> ZLOW_MATMUL
    ZHIGH_CONV --> ZLOW_CONV
    ZHIGH_STICK --> ZLOW_STICK
    ZHIGH_UNSTICK --> ZLOW_UNSTICK
    
    Z_TENSOR -.-> ZHIGH_ADD
    MEMREF -.-> ZLOW_ADD
```
*Figure 2: Mapping from ZHigh operations and types to ZLow operations and MemRefs.*

Sources: [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:29-34](), [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:21-25]()

**ZHigh Dialect** provides high-level operations close to ONNX semantics but with NNPA-specific layouts and constraints. **ZLow Dialect** provides low-level operations that map closely to `zdnn` library calls and hardware memory layouts.

Sources: [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:29-34](), [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:21-25]()

## Compilation Pipeline

The NNPA compilation pipeline integrates accelerator-specific passes into the ONNX-MLIR pipeline via `addPassesNNPA()` and `addONNXToZHighPasses()` [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:53-166]().

```mermaid
graph TB
    subgraph "Compilation Pipeline"
        P1["DevicePlacementPass"] --> P2["QuantOpSelectionPass"]
        P2 --> P3["RewriteONNXForZHighPass"]
        P3 --> P4["SimplifyShapeRelatedOpsPass"]
        P4 --> P5["ONNXToZHighPass"]
        P5 --> P6["zhigh::ZHighLayoutPropagationPass"]
        P6 --> P7["ZHighDecomposeStickUnstickPass"]
        P7 --> P8["FusionOpStickUnstick"]
        P8 --> P9["ZHighToZLowPass"]
        P9 --> P10["zlow::ZLowRewritePass"]
        P10 --> P11["ZLowToLLVM"]
    end
```
*Figure 3: Key passes in the NNPA compilation pipeline.*

Sources: [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:53-166](), [src/Accelerators/NNPA/NNPAAccelerator.cpp:104-109]()

### Key Pipeline Phases

1. **Device Placement & Quantization Selection**: Determines whether operations execute on CPU or NNPA using `createDevicePlacementPass()` and selects quantization parameters using `createQuantOpSelectionPass()` [src/Accelerators/NNPA/NNPAAccelerator.cpp:119-125]().
2. **ONNX-to-ZHigh Lowering**: `createRewriteONNXForZHighPass()` and `createONNXToZHighPass()` convert qualifying ONNX operations (such as `onnx.MatMul`, `onnx.Conv`, `onnx.BatchNormalizationInferenceMode`) into ZHigh equivalents [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:111-131]().
3. **ZHigh Optimizations**: Includes `zhigh::createZHighLayoutPropagationPass()`, `zhigh::createZHighConstPropagationPass()`, and `zhigh::createFusionOpStickUnstick()` [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:141-193](), [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:63-83]().
4. **ZHigh-to-ZLow Lowering**: Lowers ZHigh ops to ZLow operations and eventually via `ZLowToLLVM` to runtime `zdnn` function calls [src/Accelerators/NNPA/NNPAAccelerator.cpp:21-25]().

Sources: [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:111-166](), [src/Accelerators/NNPA/NNPAAccelerator.cpp:117-177]()

## Compiler Options

NNPA compiler options are defined using LLVM command-line options in `src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp` [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:1-152]().

| Option | Flag / Enum | Description |
|--------|-------------|-------------|
| Emission Target | `nnpaEmissionTarget` (`--nnpa-emission-target`) | Emit `EmitZHighIR` or `EmitZLowIR` [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:24-31]() |
| Placement Heuristic | `nnpaPlacementHeuristic` (`--nnpa-placement-heuristic`) | Choose placement strategy (`QualifyingOps`, `FasterOps`, `FasterOpsWSU`, `MuchFasterOpsWSU`) [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:64-75]() |
| Dynamic Quantization | `nnpaQuantDynamic` (`--nnpa-quant-dynamic`) | Enable dynamic quantization (`symWeight`, `asymWeight`, `symActivation`, `asymActivation`) [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:82-104]() |
| Stick/Unstick Control | `nnpaDisableCompilerStickUnstick` (`--disable-compiler-stick-unstick`) | Control compiler-generated stick/unstick optimizations [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:51-55]() |

Sources: [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:24-148](), [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.hpp:45-86]()

## Runtime Integration

NNPA operations rely on the underlying IBM `zdnn` library. The `NNPAAccelerator` constructor ensures that `RuntimeNNPA` and `zdnn` are included in shared library dependencies (`CCM_SHARED_LIB_DEPS`) [src/Accelerators/NNPA/NNPAAccelerator.cpp:61-81]().

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:61-82]()

---

# Page: ZHigh and ZLow Dialects

# ZHigh and ZLow Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Accelerators/NNPA/Conversion/ZHighToZLow/ZHighToZLow.cpp](src/Accelerators/NNPA/Conversion/ZHighToZLow/ZHighToZLow.cpp)
- [src/Accelerators/NNPA/Conversion/ZLowToLLVM/CMakeLists.txt](src/Accelerators/NNPA/Conversion/ZLowToLLVM/CMakeLists.txt)
- [src/Accelerators/NNPA/Conversion/ZLowToLLVM/ZLowToLLVM.cpp](src/Accelerators/NNPA/Conversion/ZLowToLLVM/ZLowToLLVM.cpp)
- [src/Accelerators/NNPA/Conversion/ZLowToLLVM/ZLowToLLVMCommon.cpp](src/Accelerators/NNPA/Conversion/ZLowToLLVM/ZLowToLLVMCommon.cpp)
- [src/Accelerators/NNPA/Conversion/ZLowToLLVM/ZLowToLLVMCommon.hpp](src/Accelerators/NNPA/Conversion/ZLowToLLVM/ZLowToLLVMCommon.hpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/CMakeLists.txt](src/Accelerators/NNPA/Dialect/ZHigh/CMakeLists.txt)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td](src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps.hpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps.hpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/OpHelper.cpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/OpHelper.cpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/OpHelper.hpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/OpHelper.hpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/OpHelper.td](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/OpHelper.td)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/ShapeHelper.hpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/ShapeHelper.hpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/Stick/Stick.cpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/Stick/Stick.cpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/Stick/ZHighStick.td](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/Stick/ZHighStick.td)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/Unstick/Unstick.cpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/Unstick/Unstick.cpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/Unstick/ZHighUnstick.td](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/Unstick/ZHighUnstick.td)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/ZHighFusionOpHelper.cpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/ZHighFusionOpHelper.cpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/ZHighFusionOpHelper.hpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/ZHighFusionOpHelper.hpp)
- [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td](src/Accelerators/NNPA/Dialect/ZLow/ZLow.td)
- [src/Accelerators/NNPA/Transform/ZHigh/FusionOpStickUnstick.cpp](src/Accelerators/NNPA/Transform/ZHigh/FusionOpStickUnstick.cpp)
- [src/Conversion/KrnlToLLVM/KrnlRoundEven.cpp](src/Conversion/KrnlToLLVM/KrnlRoundEven.cpp)
- [src/Dialect/ONNX/ONNX.td](src/Dialect/ONNX/ONNX.td)
- [src/Dialect/ONNX/Transforms/FusionOpBasePattern.hpp](src/Dialect/ONNX/Transforms/FusionOpBasePattern.hpp)
- [src/Dialect/ONNX/Transforms/FusionOpHelper.cpp](src/Dialect/ONNX/Transforms/FusionOpHelper.cpp)
- [src/Dialect/ONNX/Transforms/FusionOpHelper.hpp](src/Dialect/ONNX/Transforms/FusionOpHelper.hpp)
- [src/Dialect/ONNX/Transforms/ONNXFusionOpHelper.hpp](src/Dialect/ONNX/Transforms/ONNXFusionOpHelper.hpp)
- [test/mlir/accelerators/nnpa/conversion/lower-all-to-llvm-constant-shape.mlir](test/mlir/accelerators/nnpa/conversion/lower-all-to-llvm-constant-shape.mlir)
- [test/mlir/accelerators/nnpa/conversion/lower-all-to-llvm-typed-pointer.mlir](test/mlir/accelerators/nnpa/conversion/lower-all-to-llvm-typed-pointer.mlir)
- [test/mlir/accelerators/nnpa/conversion/lower-all-to-llvm.mlir](test/mlir/accelerators/nnpa/conversion/lower-all-to-llvm.mlir)
- [test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/concat-expand-stick-dynamic.mlir](test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/concat-expand-stick-dynamic.mlir)
- [test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/concat-expand-stick-mul.mlir](test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/concat-expand-stick-mul.mlir)
- [test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/concat-expand-stick-unfuse.mlir](test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/concat-expand-stick-unfuse.mlir)
- [test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/concat-expand-stick.mlir](test/mlir/accelerators/nnpa/conversion/onnx-to-krnl/concat-expand-stick.mlir)
- [test/mlir/accelerators/nnpa/transform/zhigh-combine.mlir](test/mlir/accelerators/nnpa/transform/zhigh-combine.mlir)
- [test/mlir/accelerators/nnpa/transform/zhigh-fold-op-stick-unstick-fused-op.mlir](test/mlir/accelerators/nnpa/transform/zhigh-fold-op-stick-unstick-fused-op.mlir)
- [test/mlir/accelerators/nnpa/transform/zhigh-fused-concat-expand-stick-mul.mlir](test/mlir/accelerators/nnpa/transform/zhigh-fused-concat-expand-stick-mul.mlir)
- [test/mlir/conversion/krnl_to_llvm/input_verification.mlir](test/mlir/conversion/krnl_to_llvm/input_verification.mlir)
- [test/mlir/conversion/krnl_to_llvm/krnl_C_library_function_lowering.mlir](test/mlir/conversion/krnl_to_llvm/krnl_C_library_function_lowering.mlir)
- [test/mlir/conversion/krnl_to_llvm/krnl_random_normal_lowering.mlir](test/mlir/conversion/krnl_to_llvm/krnl_random_normal_lowering.mlir)
- [utils/make-report.py](utils/make-report.py)

</details>



## Purpose and Scope

This document details the ZHigh and ZLow dialects, which serve as the core intermediate representations for compiling operations to target the IBM Telum NNPA (Neural Network Processing Assist) accelerator. `ZHigh` is a high-level dialect representing NNPA operations with semantics close to ONNX, while `ZLow` is a low-level dialect that maps directly to the NNPA hardware instruction set through the `zdnn` runtime library.

For broader details on NNPA accelerator integration and pipeline structure, see [NNPA Accelerator Overview](#7.1). For details on device placement and optimization passes, see [Device Placement and Optimization](#7.3).

Sources: [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:29-34](), [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:21-25]()

---

## Overview of Dialect Hierarchy

The ZHigh and ZLow dialects form a multi-tier abstraction bridging high-level ONNX operations down to low-level hardware runtime calls.

### Dialect Architecture

Diagram: ZHigh and ZLow Dialect Architecture
```mermaid
graph TB
    subgraph "High Level"
        ONNX["ONNX Dialect<br/>onnx.Add, onnx.MatMul<br/>Standard tensor types"]
    end
    
    subgraph "ZHigh Dialect (zhigh)"
        ZHIGH_OPS["ZHigh Operations<br/>zhigh.Add, zhigh.MatMul<br/>zhigh.Stick, zhigh.Unstick"]
        ZTENSOR["ZTensor Types<br/>tensor&lt;...xf16, #zhigh.encoding&gt;<br/>with layout attributes"]
        ZHIGH_OPS --> ZTENSOR
    end
    
    subgraph "ZLow Dialect (zlow)"
        ZLOW_OPS["ZLow Operations<br/>zlow.add, zlow.matmul<br/>zlow.stick, zlow.unstick"]
        ZMEMREF["ZMemRef Types<br/>memref&lt;...xf16&gt;<br/>with affine maps"]
        ZLOW_OPS --> ZMEMREF
    end
    
    subgraph "Runtime Layer"
        LLVM_IR["LLVM IR"]
        ZDNN["zdnn Library API<br/>zdnn_add, zdnn_matmul"]
    end
    
    ONNX -->|"ONNXToZHigh"| ZHIGH_OPS
    ZHIGH_OPS -->|"ZHighToZLow"| ZLOW_OPS
    ZLOW_OPS -->|"ZLowToLLVM"| LLVM_IR
    LLVM_IR --> ZDNN
```

**Key Characteristics:**

| Aspect | ZHigh Dialect (`zhigh`) | ZLow Dialect (`zlow`) |
|--------|--------------------------|------------------------|
| **Abstraction Level** | High-level, operation-oriented | Low-level, hardware-oriented |
| **Type System** | `tensor<...xf16, #zhigh.encoding>` | `memref<...xf16>` with custom affine maps |
| **Operations** | ONNX-like ops (`Add`, `MatMul`, `Conv2D`) | Hardware instruction wrappers |
| **Memory Management** | SSA values (Tensors) | Explicit MemRefs |
| **Layout Encoding** | Encoded via `#zhigh.encoding` | Expressed via MemRef affine maps |

Sources: [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:29-34](), [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:21-25]()

---

## ZTensor Type System

The ZTensor type system is responsible for attaching custom hardware layout and quantization metadata to MLIR ranked tensors.

### ZTensorEncodingAttr Structure

Diagram: ZTensorEncodingAttr Structure
```mermaid
graph LR
    subgraph "ZTensor Type"
        TENSOR["tensor&lt;NxMxf16,<br/>#zhigh.encoding&lt;...&gt;&gt;"]
    end
    
    subgraph "ZTensorEncodingAttr"
        LAYOUT["dataLayout:<br/>DataLayout enum"]
        QTYPE["quantizedType:<br/>QuantizedType enum"]
        
        LAYOUT_VALS["Values:<br/>_1D, _2D, _3D, _4D<br/>_2DS, _3DS, _4DS<br/>NHWC, NCHW, HWCK<br/>FICO, ZRH, BFICO, BZRH"]
        
        QTYPE_VALS["Values:<br/>UNDEFINED<br/>DLFLOAT16<br/>INT8<br/>WEIGHTS"]
        
        LAYOUT --> LAYOUT_VALS
        QTYPE --> QTYPE_VALS
    end
    
    TENSOR --> LAYOUT
    TENSOR --> QTYPE
```

- **DataLayout Enum:** Defines how pre-stickified data is laid out (e.g., standard `_1D` through `_4D`, stacked variants `_2DS` through `_4DS`, vision layouts `NHWC`/`NCHW`/`HWCK`, and RNN gate layouts `FICO`/`ZRH`/`BFICO`/`BZRH`) [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:76-80]().
- **QuantizedType Enum:** Specifies quantization state such as `UNDEFINED`, `DLFLOAT16`, `INT8`, or `WEIGHTS` [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:81-83]().

Sources: [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:44-89]()

---

## ZHigh Dialect Operations

The `zhigh` dialect defines high-level compute and layout transformation operations.

### Core Operation Categories
- **Layout Transformations:** `zhigh.Stick`, `zhigh.Unstick`, `zhigh.QuantizedStick` [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:180-258]()
- **Arithmetic & Elementwise:** `zhigh.Add`, `zhigh.Sub`, `zhigh.Mul`, `zhigh.Div`, `zhigh.Relu`, `zhigh.Tanh`, `zhigh.Sigmoid`, `zhigh.Log`, `zhigh.Exp` [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:260-400]()
- **Neural Network Operations:** `zhigh.MatMul`, `zhigh.Conv2D`, `zhigh.AvgPool2D`, `zhigh.MaxPool2D`, `zhigh.LSTM`, `zhigh.GRU` [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:401-500]()

Sources: [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:180-693]()

---

## ZLow Dialect Operations

The `zlow` dialect operations wrap `zdnn` library functions, operating directly on `ZMemRef` values with explicit shapes and scratch memory work areas.

### Representative ZLow Operations
- `zlow.add`, `zlow.sub`, `zlow.mul`, `zlow.div` [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:54-104]()
- `zlow.relu`, `zlow.leakyrelu`, `zlow.gelu` [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:169-202]()
- `zlow.matmul_op`, `zlow.quantized_matmul_op` [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:278-362]()
- `zlow.lstm`, `zlow.gru` [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:364-424]()
- `zlow.stick`, `zlow.unstick` [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:426-446]()

Sources: [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:54-446]()

---

## Data Layout and Stickification

Stickification transforms standard row-major tensors into NNPA hardware-optimized blocked/tiled layouts. Each stick contains 64 cells (2-byte DLFLOAT16 or 8-bit integers), organized into pages of 32 sticks.

Sources: [src/Accelerators/NNPA/Conversion/ZHighToZLow/ZHighToZLow.cpp:131-138]()

---

## Quantization Support

Quantization support in ZHigh and ZLow dialects enables accelerated INT8 matrix multiplications and convolutions via `QuantizedStick`, `QuantizedMatMul`, and associated scale/offset operands.

Sources: [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td:219-258](), [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td:314-362]()

---

## Conversion Passes

### ZHighToZLow Lowering
The `ZHighToZLow` pass converts high-level `zhigh` operations into `zlow` operations by:
1. Computing output shapes using shape helper classes [src/Accelerators/NNPA/Conversion/ZHighToZLow/ZHighToZLow.cpp:77-106]().
2. Converting tensor types to `ZMemRefType` using `convertZTensorToMemRefType` [src/Accelerators/NNPA/Conversion/ZHighToZLow/ZHighToZLow.cpp:65-68]().
3. Inserting 4K-aligned memory allocations (`insertAllocForZMemRef`) [src/Accelerators/NNPA/Conversion/ZHighToZLow/ZHighToZLow.cpp:83-93]().
4. Emitting corresponding `zlow` operations [src/Accelerators/NNPA/Conversion/ZHighToZLow/ZHighToZLow.cpp:537-654]().

### ZLowToLLVM Lowering
The `ZLowToLLVM` pass maps `zlow` operations to runtime API calls (`zdnnx_add`, `zdnn_lstm`, `zdnn_transform_ztensor`, etc.) registered via `RegisterAllApis` [src/Accelerators/NNPA/Conversion/ZLowToLLVM/ZLowToLLVMCommon.cpp:32-108]().

Sources: [src/Accelerators/NNPA/Conversion/ZHighToZLow/ZHighToZLow.cpp:1-654](), [src/Accelerators/NNPA/Conversion/ZLowToLLVM/ZLowToLLVMCommon.cpp:32-108]()

---

## Implementation Files Reference

- [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td]() — ZHigh dialect TableGen definitions
- [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td]() — ZLow dialect TableGen definitions
- [src/Accelerators/NNPA/Conversion/ZHighToZLow/ZHighToZLow.cpp]() — ZHigh-to-ZLow lowering implementation
- [src/Accelerators/NNPA/Conversion/ZLowToLLVM/ZLowToLLVMCommon.cpp]() — ZLow runtime API registry for LLVM lowering
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/OpHelper.hpp]() — ZHigh helper utilities and layout checks

---

# Page: Device Placement and Optimization

# Device Placement and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/DLF16ToF32/DLF16ToF32.cpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/DLF16ToF32/DLF16ToF32.cpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/DLF16ToF32/ZHighDLF16ToF32.td](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/DLF16ToF32/ZHighDLF16ToF32.td)
- [src/Accelerators/NNPA/Dialect/ZLow/CMakeLists.txt](src/Accelerators/NNPA/Dialect/ZLow/CMakeLists.txt)
- [src/Accelerators/NNPA/Dialect/ZLow/ZLowCombine.cpp](src/Accelerators/NNPA/Dialect/ZLow/ZLowCombine.cpp)
- [src/Accelerators/NNPA/Dialect/ZLow/ZLowCombine.td](src/Accelerators/NNPA/Dialect/ZLow/ZLowCombine.td)
- [src/Accelerators/NNPA/Transform/FoldStdAlloc.cpp](src/Accelerators/NNPA/Transform/FoldStdAlloc.cpp)
- [src/Accelerators/NNPA/Transform/ZHigh/CMakeLists.txt](src/Accelerators/NNPA/Transform/ZHigh/CMakeLists.txt)
- [src/Accelerators/NNPA/Transform/ZHigh/ZHighConstPropagation.cpp](src/Accelerators/NNPA/Transform/ZHigh/ZHighConstPropagation.cpp)
- [src/Accelerators/NNPA/Transform/ZHigh/ZHighDecomposeStickUnstick.cpp](src/Accelerators/NNPA/Transform/ZHigh/ZHighDecomposeStickUnstick.cpp)
- [src/Accelerators/NNPA/Transform/ZHigh/ZHighDecomposeStickUnstick.td](src/Accelerators/NNPA/Transform/ZHigh/ZHighDecomposeStickUnstick.td)
- [src/Accelerators/NNPA/Transform/ZHigh/ZHighLayoutPropagation.cpp](src/Accelerators/NNPA/Transform/ZHigh/ZHighLayoutPropagation.cpp)
- [src/Accelerators/NNPA/Transform/ZHigh/ZHighRecomposeToStickUnstick.cpp](src/Accelerators/NNPA/Transform/ZHigh/ZHighRecomposeToStickUnstick.cpp)
- [src/Accelerators/NNPA/Transform/ZHigh/ZHighRecomposeToStickUnstick.td](src/Accelerators/NNPA/Transform/ZHigh/ZHighRecomposeToStickUnstick.td)
- [src/Accelerators/NNPA/Transform/ZLow/CMakeLists.txt](src/Accelerators/NNPA/Transform/ZLow/CMakeLists.txt)
- [src/Accelerators/NNPA/Transform/ZLow/ZLowDummyOpForMultiDerefPass.cpp](src/Accelerators/NNPA/Transform/ZLow/ZLowDummyOpForMultiDerefPass.cpp)
- [src/Accelerators/NNPA/Transform/ZLow/ZLowRewrite.cpp](src/Accelerators/NNPA/Transform/ZLow/ZLowRewrite.cpp)
- [src/Accelerators/NNPA/Transform/ZLow/ZLowStickExpansion.cpp](src/Accelerators/NNPA/Transform/ZLow/ZLowStickExpansion.cpp)
- [src/Conversion/ONNXToKrnl/Math/RandomUniform.cpp](src/Conversion/ONNXToKrnl/Math/RandomUniform.cpp)
- [src/Dialect/ONNX/ONNXOps/Additional/ShapeTransform.cpp](src/Dialect/ONNX/ONNXOps/Additional/ShapeTransform.cpp)
- [test/mlir/accelerators/nnpa/conversion/normalize-memref.mlir](test/mlir/accelerators/nnpa/conversion/normalize-memref.mlir)
- [test/mlir/accelerators/nnpa/conversion/zhigh-to-zlow/compiler-stick-unstick.mlir](test/mlir/accelerators/nnpa/conversion/zhigh-to-zlow/compiler-stick-unstick.mlir)
- [test/mlir/accelerators/nnpa/conversion/zhigh-to-zlow/stick-unstick.mlir](test/mlir/accelerators/nnpa/conversion/zhigh-to-zlow/stick-unstick.mlir)
- [test/mlir/accelerators/nnpa/conversion/zhigh-to-zlow/test-datalayout.mlir](test/mlir/accelerators/nnpa/conversion/zhigh-to-zlow/test-datalayout.mlir)
- [test/mlir/accelerators/nnpa/driver/ccfd.mlir](test/mlir/accelerators/nnpa/driver/ccfd.mlir)
- [test/mlir/accelerators/nnpa/driver/data-transformation-on-ztensor-num2.mlir](test/mlir/accelerators/nnpa/driver/data-transformation-on-ztensor-num2.mlir)
- [test/mlir/accelerators/nnpa/driver/data-transformation-on-ztensor.mlir](test/mlir/accelerators/nnpa/driver/data-transformation-on-ztensor.mlir)
- [test/mlir/accelerators/nnpa/driver/matmul-div-in-attention-layer.mlir](test/mlir/accelerators/nnpa/driver/matmul-div-in-attention-layer.mlir)
- [test/mlir/accelerators/nnpa/driver/saturation.mlir](test/mlir/accelerators/nnpa/driver/saturation.mlir)
- [test/mlir/accelerators/nnpa/driver/softmax-matmul-in-attention-layer.mlir](test/mlir/accelerators/nnpa/driver/softmax-matmul-in-attention-layer.mlir)
- [test/mlir/accelerators/nnpa/transform/zhigh-decompose-stick-unstick.mlir](test/mlir/accelerators/nnpa/transform/zhigh-decompose-stick-unstick.mlir)
- [test/mlir/accelerators/nnpa/transform/zhigh-recompose-to-stick-unstick.mlir](test/mlir/accelerators/nnpa/transform/zhigh-recompose-to-stick-unstick.mlir)
- [test/mlir/accelerators/nnpa/transform/zlow-canonicalize.mlir](test/mlir/accelerators/nnpa/transform/zlow-canonicalize.mlir)
- [test/mlir/accelerators/nnpa/transform/zlow-normalize-by-using-dummyop.mlir](test/mlir/accelerators/nnpa/transform/zlow-normalize-by-using-dummyop.mlir)
- [test/mlir/accelerators/nnpa/transform/zlow-rewrite.mlir](test/mlir/accelerators/nnpa/transform/zlow-rewrite.mlir)
- [test/mlir/accelerators/nnpa/transform/zlow-stick-alloc-normalization.mlir](test/mlir/accelerators/nnpa/transform/zlow-stick-alloc-normalization.mlir)
- [test/mlir/accelerators/nnpa/transform/zlow-stick-unstick-expansion.mlir](test/mlir/accelerators/nnpa/transform/zlow-stick-unstick-expansion.mlir)
- [test/mlir/conversion/krnl_to_affine/krnl_to_affine_parallel_clause.mlir](test/mlir/conversion/krnl_to_affine/krnl_to_affine_parallel_clause.mlir)
- [test/mlir/conversion/onnx_to_krnl/Quantization/QuantizeLinear_with_fast_math_canonicalize.mlir](test/mlir/conversion/onnx_to_krnl/Quantization/QuantizeLinear_with_fast_math_canonicalize.mlir)
- [test/mlir/conversion/onnx_to_krnl/Tensor/Transpose.mlir](test/mlir/conversion/onnx_to_krnl/Tensor/Transpose.mlir)
- [test/mlir/conversion/onnx_to_krnl/Tensor/Transpose_with_canonicalize.mlir](test/mlir/conversion/onnx_to_krnl/Tensor/Transpose_with_canonicalize.mlir)
- [test/mlir/parallel/buffer_omploop_hoisting.mlir](test/mlir/parallel/buffer_omploop_hoisting.mlir)
- [test/mlir/parallel/krnl_parallel_clause_to_omp.mlir](test/mlir/parallel/krnl_parallel_clause_to_omp.mlir)

</details>



## Purpose and Scope

This page documents the device placement system and NNPA-specific optimizations in ONNX-MLIR. Device placement determines whether operations execute on the CPU or the NNPA (IBM Telum) accelerator based on legality checks, cost models, and configuration `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:127-228]()`. Once operations are assigned to NNPA, specialized optimization passes at the `ZHigh` and `ZLow` levels improve performance through layout propagation, stick/unstick fusion, unstick/stick expansion, and other NNPA-aware transformations `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:108-222]()`.

For information about the `ZHigh` and `ZLow` dialects themselves, see [ZHigh and ZLow Dialects](#7.2). For the overall NNPA compilation pipeline, see [NNPA Accelerator Overview](#7.1).

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:127-228](), [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:108-222]()`

---

## Device Placement Architecture

Device placement is implemented as a compilation pass that annotates ONNX operations with a `device` attribute indicating execution target. The placement decision is made before lowering ONNX operations to `ZHigh` dialect `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:127-228]()`.

### Device Attribute System

Each operation can have a `device` attribute with one of three values:

| Device Value | Meaning |
|-------------|---------|
| `""` (empty string) | Compiler decides based on legality and heuristics |
| `"nnpa"` | Operation is suitable for NNPA; compiler may place on NNPA or CPU |
| `"cpu"` | Operation guaranteed to run on CPU; will not be lowered to `ZHigh` |

The attribute constants are defined as:
- `DEVICE_ATTRIBUTE = "device"` 
- `CPU_DEVICE = "cpu"`
- `NNPA_DEVICE = "nnpa"`

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHighCommon.hpp:27-29]()`

### Placement Pass Pipeline

Diagram: Device Placement Compilation Flow
```mermaid
graph TB
    Input["ModuleOp with ONNX Operations"]
    DimAnalysis["DimAnalysis<br/>Unknown dimension analysis"]
    CollectOps["Collect Target Operations<br/>Exclude: ONNXEntryPointOp,<br/>ONNXReturnOp, ONNXConstantOp"]
    LoadConfig["Load JSON Config<br/>(optional)<br/>--nnpa-load-config-file"]
    
    RewritePass["RewriteONNXForZHigh<br/>Pattern Analysis"]
    MultiOpPass["ONNXToZHigh<br/>Multi-op Pattern Analysis"]
    SingleOpPass["ONNXToZHigh<br/>Single-op Pattern Analysis"]
    
    IntersectOps["Compute CPU Ops<br/>set_intersection of<br/>legalized ops"]
    
    ApplyHeuristic{"Placement Heuristic"}
    QualifyingOpsH["PlaceAllLegalOpsOnNNPA"]
    FasterOpsH["PlaceBeneficialOpsOnNNPA"]
    FasterOpsWSUH["PlaceBeneficialOpsOnNNPA<br/>WithStickUnstick"]
    MuchFasterH["PlaceBeneficialOpsOnNNPA<br/>WithStickUnstick<br/>(min factor 3.0)"]
    
    SaveConfig["Save JSON Config<br/>(optional)<br/>--nnpa-save-config-file"]
    Output["Operations Annotated<br/>with device attribute"]
    
    Input --> DimAnalysis
    DimAnalysis --> CollectOps
    CollectOps --> LoadConfig
    LoadConfig --> RewritePass
    
    RewritePass --> MultiOpPass
    MultiOpPass --> SingleOpPass
    SingleOpPass --> IntersectOps
    
    IntersectOps --> ApplyHeuristic
    ApplyHeuristic -->|QualifyingOps| QualifyingOpsH
    ApplyHeuristic -->|FasterOps| FasterOpsH
    ApplyHeuristic -->|FasterOpsWSU| FasterOpsWSUH
    ApplyHeuristic -->|MuchFasterOpsWSU| MuchFasterH
    
    QualifyingOpsH --> SaveConfig
    FasterOpsH --> SaveConfig
    FasterOpsWSUH --> SaveConfig
    MuchFasterH --> SaveConfig
    
    SaveConfig --> Output
    
    style ApplyHeuristic fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:127-228]()`

---

## DevicePlacementPass Implementation

The `DevicePlacementPass` is the main entry point for device placement, implemented in `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp]()`.

### Pass Configuration

Diagram: Code Entity Mapping for DevicePlacementPass Configuration
```mermaid
graph LR
    CLI["Command Line Options"]
    PassOptions["DevicePlacementPass Options"]
    GlobalConfig["Global Configuration<br/>nnpaLoadConfigFile<br/>nnpaSaveConfigFile<br/>nnpaPlacementHeuristic"]
    CreatePass["createDevicePlacementPass()"]

    CLI -->|"--nnpa-load-config-file"| PassOptions
    CLI -->|"--nnpa-save-config-file"| PassOptions
    CLI -->|"--nnpa-placement-heuristic"| PassOptions
    CLI -->|"--use-much-faster-wsu"| PassOptions
    CLI -->|"--use-faster-wsu"| PassOptions
    CLI -->|"--use-faster"| PassOptions
    
    PassOptions --> GlobalConfig
    GlobalConfig --> CreatePass
```

**Options:**
- `loadConfigFile`: Path to JSON configuration file to load pre-determined placement decisions
- `saveConfigFile`: Path to save placement decisions as JSON configuration
- `placementHeuristic`: Enum selecting placement strategy (`QualifyingOps`, `FasterOps`, `FasterOpsWSU`, `MuchFasterOpsWSU`)
- `useFasterOps`, `useFasterWithStickOps`, `useMuchFasterWithStickOps`: Boolean flags to override heuristic

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:49-103](), [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.hpp:51-56](), [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:79-90]()`

### Analysis Phase

The pass uses analysis conversion rather than full conversion to determine which operations can legally be lowered to `ZHigh` without actually transforming the IR `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:163-196]()`:

```mermaid
graph TB
    subgraph "Analysis Conversion Process"
        Target["ConversionTarget<br/>ONNXDialect, func, arith legal"]
        
        Patterns1["RewritePatternSet 1<br/>getRewriteONNXForZHighPatterns"]
        Legal1["getRewriteONNXForZHighDynamicallyLegal"]
        Apply1["applyAnalysisConversion<br/>legalizableOps → legalizedOps1"]
        
        Patterns2["RewritePatternSet 2<br/>getONNXToZHighMultipleOpPatterns"]
        Apply2["applyAnalysisConversion<br/>legalizableOps → legalizedOps2"]
        
        Patterns3["RewritePatternSet 3<br/>getONNXToZHighOneOpPatterns"]
        Legal3["getONNXToZHighOneOpDynamicallyLegal"]
        Apply3["applyAnalysisConversion<br/>legalizableOps → legalizedOps3"]
        
        Intersect["cpuOps = intersection<br/>(legalizedOps1,<br/>legalizedOps2,<br/>legalizedOps3)"]
    end
    
    Target --> Patterns1
    Patterns1 --> Legal1
    Legal1 --> Apply1
    
    Target --> Patterns2
    Apply1 --> Apply2
    Patterns2 --> Apply2
    
    Target --> Patterns3
    Patterns3 --> Legal3
    Apply2 --> Apply3
    Legal3 --> Apply3
    
    Apply3 --> Intersect
```

The `legalizedOps` sets contain operations that were **not** converted (i.e., operations that must run on CPU). The intersection identifies operations that are consistently legal across all three pattern sets, meaning they cannot be converted to `ZHigh` `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:163-196]()`.

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:163-196]()`

### Dynamic Legality Checking

The `addDynamicallyLegalOpFor` template function in `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHighCommon.hpp:46-98]()` implements the legality logic:

```cpp
// Pseudo-code representation of the logic:
bool isOpLegal(Operation *op) {
    // Check for explicit CPU device attribute
    if (op has device="cpu")
        return true;  // Legal (stays ONNX, not converted to ZHigh)
    
    // Check NNPA suitability
    if (exceeds dimension limits)
        return true;  // Legal (cannot be converted)
    
    if (!isSuitableForZDNN(op))
        return true;  // Legal (cannot be converted)
    
    return false;  // Illegal (can be converted to ZHigh)
}
```

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/ONNXToZHighCommon.hpp:46-98]()`

---

## Placement Heuristics

The compiler provides four placement heuristics with increasing conservatism regarding NNPA placement.

### Heuristic Comparison

| Heuristic | Symbol | Description | Min Speed Factor |
|-----------|--------|-------------|------------------|
| Qualifying Ops | `QualifyingOps` | Place all operations that qualify for NNPA | N/A (all legal ops) |
| Faster Ops | `FasterOps` | Place only ops that are faster on NNPA | 1.0x |
| Faster With Stick/Unstick | `FasterOpsWSU` | Faster Ops accounting for stick/unstick overhead | 1.0x (including overhead) |
| Much Faster With Stick/Unstick | `MuchFasterOpsWSU` | Only significantly faster ops with overhead | 3.0x (including overhead) |

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:198-209](), [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.hpp:51-56]()`

### QualifyingOps: PlaceAllLegalOpsOnNNPA

The most aggressive heuristic places all operations that can legally be lowered to `ZHigh` on the NNPA device:

```mermaid
graph LR
    AllOps["All Operations"]
    CheckCPU{"Has device='cpu'?"}
    CheckExcluded{"Is excluded op?<br/>(Constant, Return, etc)"}
    CheckInCPUSet{"In cpuOps set?"}
    
    SetNNPA["Set device='nnpa'"]
    SkipOp["Skip (leave unmarked)"]
    
    AllOps --> CheckCPU
    CheckCPU -->|Yes| SkipOp
    CheckCPU -->|No| CheckExcluded
    CheckExcluded -->|Yes| SkipOp
    CheckExcluded -->|No| CheckInCPUSet
    CheckInCPUSet -->|Yes| SkipOp
    CheckInCPUSet -->|No| SetNNPA
```

This heuristic maximizes NNPA utilization but may place operations on NNPA even when CPU execution would be faster.

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacementHeuristic.hpp](), [src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacementHeuristic.cpp]()`

### FasterOps: PlaceBeneficialOpsOnNNPA

Uses a performance model to estimate execution time on CPU vs NNPA and places operations only if NNPA is faster:

```mermaid
graph TB
    Op["Operation"]
    EstimateCPU["PerfModel::estimateExecutionTime<br/>(op, CPU)"]
    EstimateNNPA["PerfModel::estimateExecutionTime<br/>(op, NNPA)"]
    
    Compare{"NNPA time <<br/>CPU time?"}
    
    SetNNPA["Set device='nnpa'"]
    SetCPU["Set device='cpu'"]
    
    Op --> EstimateCPU
    Op --> EstimateNNPA
    EstimateCPU --> Compare
    EstimateNNPA --> Compare
    
    Compare -->|Yes| SetNNPA
    Compare -->|No| SetCPU
```

**Performance Model Features:**
- Operation-specific cost functions for common ops (`MatMul`, `Conv`, `Add`, `Mul`, etc.)
- Considers tensor dimensions and data types
- Uses hardware-specific parameters (SIMD width, memory bandwidth)
- Estimates cycles based on FLOPs and memory accesses

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/PerfModel.hpp](), [src/Accelerators/NNPA/Conversion/ONNXToZHigh/PerfModel.cpp]()`

### FasterOpsWSU: Accounting for Stick/Unstick Overhead

Extends `FasterOps` by including the cost of stickification (data layout transformation) and unstickification:

```mermaid
graph TB
    subgraph "Cost Analysis with Stick/Unstick"
        Op["NNPA Operation"]
        
        CheckPred["Check Predecessor Ops"]
        NeedStick{"Need Stick?<br/>(predecessor not NNPA)"}
        AddStickCost["Add Stick Cost"]
        
        CheckSucc["Check Successor Ops"]
        NeedUnstick{"Need Unstick?<br/>(successor not NNPA)"}
        AddUnstickCost["Add Unstick Cost"]
        
        TotalCost["Total NNPA Cost =<br/>Op Cost + Stick Cost + Unstick Cost"]
        
        CompareCPU{"NNPA Cost <<br/>CPU Cost?"}
        SetNNPA["Set device='nnpa'"]
        SetCPU["Set device='cpu'"]
    end
    
    Op --> CheckPred
    CheckPred --> NeedStick
    NeedStick -->|Yes| AddStickCost
    NeedStick -->|No| CheckSucc
    AddStickCost --> CheckSucc
    
    CheckSucc --> NeedUnstick
    NeedUnstick -->|Yes| AddUnstickCost
    NeedUnstick -->|No| TotalCost
    AddUnstickCost --> TotalCost
    
    TotalCost --> CompareCPU
    CompareCPU -->|Yes| SetNNPA
    CompareCPU -->|No| SetCPU
```

**Stick/Unstick Cost Model:**
- Stick operation converts `NHWC`/`NCHW` $\rightarrow$ `NHWC_STICK` (4K-aligned format)
- Unstick converts back to standard format
- Cost depends on tensor size and is typically 10-100 microseconds
- Multiple stick/unstick operations in a sequence significantly impact overall performance

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacementHeuristic.cpp](), [src/Accelerators/NNPA/Conversion/ONNXToZHigh/PerfModel.cpp]()`

### MuchFasterOpsWSU: Conservative Placement

The most conservative heuristic requires operations to be **significantly** faster on NNPA to justify placement:

```cpp
// Default factors in DevicePlacement.cpp:206-209
PlaceBeneficialOpsOnNNPAWithStickUnstick(
    context, module, ops, &dimAnalysis, cpuOps,
    /*min factor*/ 3.0,
    /*significant CPU Factor*/ 2.0,
    /*significant NNPA Factor*/ 8.0
);
```

**Factors:**
- `minFactor = 3.0`: NNPA must be at least 3x faster than CPU (including stick/unstick)
- `significantCPUFactor = 2.0`: CPU ops must be at least 2x slower to be considered slow
- `significantNNPAFactor = 8.0`: NNPA ops must be at least 8x faster to be considered fast

This heuristic minimizes stick/unstick overhead by only placing operations with substantial performance benefit on NNPA.

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:206-209]()`

---

## NNPA-Specific Optimizations

After device placement, a series of optimization passes transform and optimize operations destined for NNPA execution.

### Optimization Pipeline

```mermaid
graph TB
    subgraph "Pre-Lowering Optimizations"
        RewriteONNX["RewriteONNXForZHigh<br/>3 iterations with<br/>SimplifyShapeRelatedOps"]
        
        ONNXToZHigh["ONNXToZHigh<br/>Lower ONNX → ZHigh"]
        ShapeInf1["ShapeInferencePass"]
        RemoveDim["RemoveSameONNXDimPass"]
        ConstProp1["ConstPropONNXToONNXPass"]
        Canon1["CanonicalizerPass"]
    end
    
    subgraph "ZHigh Level Optimizations"
        LayoutProp["ZHighLayoutPropagationPass"]
        ShapeInf2["ShapeInferencePass"]
        Canon2["CanonicalizerPass"]
        
        HybridOrNormal{"enableONNXHybridPass?"}
        HybridPass["ONNXHybridTransformPass"]
        NormalPasses["ShapeInference +<br/>Canonicalizer +<br/>ShapeInference"]
    end
    
    subgraph "Stick/Unstick Optimization"
        DecomposeStick["ZHighDecomposeStickUnstickPass<br/>(if enabled)"]
        Canon3["CanonicalizerPass"]
        RecomposeStick["ZHighRecomposeToStickUnstickPass"]
        
        ZHighToONNX["ZHighToONNXPass<br/>Undo light-weight ops<br/>(if enabled)"]
        
        ConstPropZHigh["ZHighConstPropagationPass<br/>(BE machines only)"]
        CSE["CSEPass"]
        SymbolDCE["SymbolDCEPass"]
        ScrubDisposable["ZHighScrubDisposablePass"]
        
        FusionOp["FusionOpStickUnstick<br/>(if enabled)"]
    end
    
    RewriteONNX --> ONNXToZHigh
    ONNXToZHigh --> ShapeInf1
    ShapeInf1 --> RemoveDim
    RemoveDim --> ConstProp1
    ConstProp1 --> Canon1
    
    Canon1 --> LayoutProp
    LayoutProp --> ShapeInf2
    ShapeInf2 --> Canon2
    Canon2 --> HybridOrNormal
    
    HybridOrNormal -->|Yes| HybridPass
    HybridOrNormal -->|No| NormalPasses
    HybridPass --> DecomposeStick
    NormalPasses --> DecomposeStick
    
    DecomposeStick --> Canon3
    Canon3 --> RecomposeStick
    RecomposeStick --> ZHighToONNX
    
    ZHighToONNX --> ConstPropZHigh
    ConstPropZHigh --> CSE
    CSE --> SymbolDCE
    SymbolDCE --> ScrubDisposable
    ScrubDisposable --> FusionOp
```

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:108-222]()`

### Layout Propagation: ZHighLayoutPropagationPass

The `ZHighLayoutPropagationPass` optimizes data layout transformations by propagating stickified formats through sequences of operations, reducing unnecessary stick/unstick operations.

**Key Transformations:**

| Pattern | Before | After |
|---------|--------|-------|
| Stick Elimination | `stick → op → unstick → stick` | `stick → op` |
| Layout Hoisting | `op1 → stick → op2` | `stick → op1(NNPA) → op2` |
| Batch Dimension | Operations with batch=1 | Convert to more efficient layouts |

**Implementation:**
- Defined in `[src/Accelerators/NNPA/Transform/ZHigh/ZHighLayoutPropagation.cpp]()`
- Uses layout attribute analysis from `ZTensorEncodingAttr`
- Tracks stickified format requirements through dataflow

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:129-133](), [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:54]()`

### Stick/Unstick Decomposition and Recomposition

The decomposition pass breaks stick/unstick into two phases for optimization opportunities:

```mermaid
graph LR
    subgraph "Decomposition Phase"
        Stick["zhigh.Stick"]
        F32ToDLF16["zhigh.F32ToDLF16<br/>(data conversion)"]
        LayoutTrans1["onnx.LayoutTransform<br/>(layout change)"]
        
        Unstick["zhigh.Unstick"]
        LayoutTrans2["onnx.LayoutTransform"]
        DLF16ToF32["zhigh.DLF16ToF32"]
    end
    
    Stick --> F32ToDLF16
    F32ToDLF16 --> LayoutTrans1
    
    Unstick --> LayoutTrans2
    LayoutTrans2 --> DLF16ToF32
```

**Optimization Opportunities:**
- Layout transforms can be fused or eliminated
- Data conversions can be moved or combined
- Dead layout transforms can be removed by canonicalization `[src/Accelerators/NNPA/Transform/ZHigh/ZHighDecomposeStickUnstick.td:37-96]()`

After optimizations, the `ZHighRecomposeToStickUnstickPass` combines remaining layout and data conversion back into stick/unstick operations `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:148-157]()`.

**Compiler Options:**
- `--disable-zhigh-decompose-stick-unstick`: Disables this optimization

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:148-157](), [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:41-47](), [src/Accelerators/NNPA/Transform/ZHigh/ZHighDecomposeStickUnstick.td:37-96]()`

### ZHighToONNXPass: Undoing Light-Weight Operations

After all optimizations, operations in the pattern `stick → light-weight-op → unstick` are converted back to ONNX:

```mermaid
graph LR
    Before["onnx.X → zhigh.Stick →<br/>zhigh.Add/Sub/Mul/Div →<br/>zhigh.Unstick → onnx.Y"]
    After["onnx.X → onnx.Add/Sub/Mul/Div → onnx.Y"]
    
    Before -->|ZHighToONNXPass| After
```

**Rationale:**
- CPU is efficient for element-wise operations (SIMD vectorization)
- Avoiding stick/unstick overhead is beneficial for small tensors
- NNPA benefit is minimal for simple element-wise ops

**Exception:** This pass is **disabled** when using `FasterOpsWSU` or `MuchFasterOpsWSU` heuristics, as those already account for stick/unstick costs in placement decisions.

**Compiler Options:**
- `--disable-zhigh-to-onnx`: Disables this pass

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:164-169](), [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:33-39]()`

### Constant Propagation: ZHighConstPropagationPass

Performs constant stickification at compile time for constant tensors that will be used in stickified format `[src/Accelerators/NNPA/Transform/ZHigh/ZHighConstPropagation.cpp:96-141]()`:

```mermaid
graph TB
    ConstOp["onnx.Constant<br/>(large weight tensor)"]
    StickOp["zhigh.Stick"]
    MatMul["zhigh.MatMul"]
    
    OptimizedConst["zhigh.StickifiedConstant<br/>(pre-stickified at compile time)"]
    OptimizedMatMul["zhigh.MatMul"]
    
    ConstOp --> StickOp
    StickOp --> MatMul
    
    OptimizedConst --> OptimizedMatMul
    
    ConstOp -.ZHighConstPropagationPass.-> OptimizedConst
```

**Benefits:**
- Eliminates runtime stick operations for weights
- Reduces model initialization time
- Constant data stored in stickified format (4K-aligned)

**Limitations:**
- Only enabled on big-endian machines (current implementation constraint)
- Applies only to constant tensors, not dynamic inputs

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:171-175](), [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:56-57](), [src/Accelerators/NNPA/Transform/ZHigh/ZHighConstPropagation.cpp:96-141]()`

### Fusion: FusionOpStickUnstick

Fuses eligible operations with surrounding stick/unstick operations to create combined NNPA operations `[src/Accelerators/NNPA/Transform/ZHigh/FusionOpStickUnstick.cpp]()`:

```mermaid
graph TB
    subgraph "Fusion Patterns"
        P1["unstick → Add → stick"]
        P1Opt["Fused Add with NNPA format"]
        
        P2["unstick → Conv → stick"]
        P2Opt["Fused Conv with NNPA format"]
        
        P3["Multiple ops between<br/>unstick and stick"]
        P3Opt["Fused operation sequence"]
    end
    
    P1 -->|Fusion| P1Opt
    P2 -->|Fusion| P2Opt
    P3 -->|Fusion| P3Opt
```

**Implementation Details:**
- Looks for operations that can accept stickified input/output formats
- Merges format conversion into the operation itself
- Reduces separate stick/unstick API calls
- Applied just before lowering to `ZLow` (final optimization before code generation)

**Compiler Options:**
- `--nnpa-disable-fusion-op-stick-unstick`: Disables fusion

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:191-192](), [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:142-146](), [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:69-70]()`

---

## ZLow Level Optimizations

After lowering from `ZHigh` to `ZLow`, additional optimizations are applied at the lower level:

### ZLowRewritePass

Performs `ZLow`-specific transformations and optimizations (`[src/Accelerators/NNPA/Transform/ZLow/ZLowRewrite.cpp:37-189]()`):
- Optimization of affine maps in MemRef operations (`ReshapeToReinterpretCastPattern`)
- Simplification and removal of redundant stick/unstick sequences (`UnstickRemovalPattern`, `StickRemovalPattern`, `UnstickStickRemovalPattern`, `StickViewUnstickRemovalPattern`)
- Applied multiple times in the pipeline (after Krnl-to-Affine lowering)

**Pipeline Locations:**
1. After ONNXToKrnl conversion: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:295]()`
2. After KrnlToAffine conversion: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:303]()`
3. After normalizing MemRefs: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:318]()`

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:295-319](), [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:76-77](), [src/Accelerators/NNPA/Transform/ZLow/ZLowRewrite.cpp:37-189]()`

### ZLowStickOptimizationPass & Stick Expansion

Late-stage stick/unstick code generation and optimization implemented in `[src/Accelerators/NNPA/Transform/ZLow/ZLowStickExpansion.cpp:82-165]()`:
- `UnstickOutputAllocPattern`: Resizes and aligns allocations for `ZLowUnstickOp` outputs to 4K boundaries (`gAlignment`), beneficial for `march=arch15`.
- `UnstickExpansionPattern`: Generates compiler-generated loop-based unstick code (via `generateUnstickCodeNoBuffer`) for supported non-1D/2DS layouts, utilizing vectorized loads/stores (`vector.load`/`vector.store`) and parallelism.

**Parameters:**
- `enableStickExpansion`: Generate compiler-generated stick/unstick code (default: true)
- `enableAllocNormalization`: Normalize allocations for NNPA Level M15+ (4K alignment)
- `enableParallel`: Generate parallel stick/unstick code

**Decision Logic:**
```cpp
// From NNPACompilerUtils.cpp:306-310
bool expansion = !nnpaDisableCompilerStickUnstick;
bool allocNormalization = isCompatibleWithNNPALevel(NNPALevel::M15);
if (expansion || allocNormalization)
    pm.addPass(zlow::createZLowStickOptimizationPass(
        expansion, allocNormalization, enableParallel));
```

**Hardware Version Handling:**
- z16 (M14): Does not support hardware saturation, forces compiler-generated stick/unstick
- z15+ (M15): Supports 4K allocation alignment normalization

**Compiler Options:**
- `--disable-compiler-stick-unstick`: Disables compiler-generated stick/unstick

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:51-55, 306-310](), [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:51-55](), [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:80-82](), [src/Accelerators/NNPA/Transform/ZLow/ZLowStickExpansion.cpp:82-165]()`

### Normalize MemRefs

Special handling for normalizing MemRef operations that works around MLIR limitations:

```mermaid
graph LR
    Intro["ZLowDummyOpForMultiDerefPass<br/>Insert dummy ops for<br/>multiple dereferences"]
    Normalize["NormalizeMemRefsPass<br/>(MLIR built-in)"]
    Cleanup["CanonicalizerPass<br/>Remove dummy ops"]
    
    Intro --> Normalize
    Normalize --> Cleanup
```

The `normalize-memrefs` pass does not support operations with multiple dereferencing uses. The dummy op pass works around this limitation by introducing temporary operations.

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:224-233](), [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:85]()`

---

## Quantization Selection

The `QuantOpSelectionPass` determines which operations should use dynamic quantization for NNPA execution.

### Quantization Pass Architecture

```mermaid
graph TB
    Input["ONNX Operations"]
    LoadConfig["Load JSON Config<br/>(optional)"]
    
    CheckQuant{"Has quantize<br/>attribute?"}
    ConfigValue["Use config value"]
    
    CheckOpType{"Operation type<br/>in quantOpTypes?"}
    CheckDType{"Input dtype<br/>is FP32?"}
    CheckDevice{"device = 'nnpa'?"}
    
    SetQuantize["Set quantize='true'"]
    SkipOp["Skip operation"]
    
    SaveConfig["Save JSON Config<br/>(optional)"]
    
    Input --> LoadConfig
    LoadConfig --> CheckQuant
    CheckQuant -->|Yes| ConfigValue
    CheckQuant -->|No| CheckOpType
    
    CheckOpType -->|Yes| CheckDType
    CheckOpType -->|No| SkipOp
    CheckDType -->|Yes| CheckDevice
    CheckDType -->|No| SkipOp
    CheckDevice -->|Yes| SetQuantize
    CheckDevice -->|No| SkipOp
    
    ConfigValue --> SaveConfig
    SetQuantize --> SaveConfig
    SkipOp --> SaveConfig
```

**Quantization Configuration:**

Configured via `configureONNXToZHighLoweringPass` in `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:51-106]()`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `isDynQuant` | bool | false | Enable dynamic quantization |
| `isActivationSym` | bool | false | Symmetric quantization for activations |
| `isWeightSym` | bool | true | Symmetric quantization for weights |
| `quantOpTypes` | vector\<string\> | ["MatMul"] | Operation types to quantize |

**Compiler Options:**
- `--nnpa-quant-dynamic[=options]`: Enable dynamic quantization with optional configuration
  - `symWeight`: Symmetric quantization for weights
  - `asymWeight`: Asymmetric quantization for weights (not yet supported)
  - `symActivation`: Symmetric quantization for activations
  - `asymActivation`: Asymmetric quantization for activations
  - Empty value: Compiler auto mode (default: symmetric weights, asymmetric activations)
- `--nnpa-quant-op-types=MatMul,Conv,...`: Specify operation types to quantize
- `--nnpa-cpu-dql`: Use dynamic quantize linear on CPU
- `--nnpa-cpu-dql-scale`: Use CPU for scale/offset computation

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:51-106, 268-269](), [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp:97-146](), [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:31-34]()`

---

## Configuration File System

Both device placement and quantization can be controlled via JSON configuration files.

### JSON Configuration Structure

```json
{
  "device_placement": [
    {
      "name": "onnx.MatMul",
      "location": "module.entry_point.MatMul_0",
      "device": "nnpa"
    },
    {
      "name": "onnx.Add",
      "location": "module.entry_point.Add_1",
      "device": "cpu"
    }
  ],
  "quantization": [
    {
      "name": "onnx.MatMul",
      "location": "module.entry_point.MatMul_0",
      "quantize": "true"
    }
  ]
}
```

**JSON Keys:**
- `"device_placement"`: Array of device placement decisions
- `"quantization"`: Array of quantization decisions
- Each entry matches operations using `name` and `location` fields
- Regex patterns supported for matching operation names

### Configuration Workflow

```mermaid
graph TB
    subgraph "Configuration Save Workflow"
        RunPass1["Run DevicePlacementPass"]
        Annotate1["Operations annotated<br/>with device attribute"]
        Save1["--nnpa-save-config-file<br/>Write to JSON"]
    end
    
    subgraph "Configuration Load Workflow"
        LoadFile["Load JSON config file"]
        Match["Match operations by<br/>name and location"]
        SetAttr["Set attributes from config"]
        RunPass2["Run passes with<br/>pre-configured attributes"]
    end
    
    subgraph "NNPAJsonConfig Implementation"
        LoadMethod["loadConfigFromFile()"]
        SaveMethod["saveConfigToFile()"]
        MatchOps["Match operations using regex"]
        UpdateAttr["Update operation attributes"]
    end
    
    RunPass1 --> Annotate1
    Annotate1 --> Save1
    Save1 -.produces.-> LoadFile
    
    LoadFile --> Match
    Match --> SetAttr
    SetAttr --> RunPass2
    
    LoadMethod --> Match
    SaveMethod --> Save1
    MatchOps --> Match
    UpdateAttr --> SetAttr
```

**Implementation:**
- `NNPAJsonConfig` class in `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/JsonConfigFile.cpp]()`
- Operations matched using ECMAScript regex patterns
- Multiple passes can share the same configuration file
- Configuration allows reproducible compilation across runs

Sources: `[src/Accelerators/NNPA/Conversion/ONNXToZHigh/JsonConfigFile.hpp](), [src/Accelerators/NNPA/Conversion/ONNXToZHigh/JsonConfigFile.cpp](), [src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:148-227]()`

---

## Integration with Compiler Pipeline

Device placement and optimization are integrated into the main NNPA compilation pipeline through `addPassesNNPA`:

```mermaid
graph TB
    subgraph "Main Pipeline Entry"
        AddPassesNNPA["addPassesNNPA()<br/>Called from NNPAAccelerator::addPasses"]
        ConfigPasses["configurePasses()"]
        EmptyConfigFile["Empty save config file<br/>if specified"]
    end
    
    subgraph "ONNX Level (EmitONNXIR)"
        AddONNXPasses["addONNXToMLIRPasses"]
        DevicePlacement["DevicePlacementPass"]
        QuantOpSelection["QuantOpSelectionPass"]
    end
    
    subgraph "ZHigh Level (EmitMLIR)"
        AddZHighPasses["addONNXToZHighPasses"]
        ZHighOpts["ZHigh optimizations<br/>(layout, stick/unstick, etc)"]
    end
    
    subgraph "ZLow Level"
        AddKrnlPasses["addONNXToKrnlPasses"]
        ZLowOpts["ZLow optimizations<br/>(rewrite, stick optimization)"]
    end
    
    subgraph "LLVM Level (EmitLLVMIR)"
        AddLLVMPasses["addKrnlToLLVMPasses"]
    end
    
    AddPassesNNPA --> ConfigPasses
    ConfigPasses --> EmptyConfigFile
    EmptyConfigFile --> AddONNXPasses
    
    AddONNXPasses --> DevicePlacement
    DevicePlacement --> QuantOpSelection
    QuantOpSelection --> AddZHighPasses
    
    AddZHighPasses --> ZHighOpts
    ZHighOpts --> AddKrnlPasses
    AddKrnlPasses --> ZLowOpts
    ZLowOpts --> AddLLVMPasses
```

**Key Integration Points:**

1. **Configuration** (`[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:51-106]()`):
   - `configurePassesNNPA()` sets up quantization and other options
   - Handles hardware version differences (z16 vs z15+)
   - Disables conflicting constant propagation patterns

2. **Device Placement** (`[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:266-270]()`):
   - Runs after `addONNXToMLIRPasses` but before lowering to `ZHigh`
   - Uses command-line options or configuration files
   - Sets `device` attributes on operations

3. **Quantization Selection** (`[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:268-269]()`):
   - Runs immediately after device placement
   - Sets `quantize` attributes for dynamic quantization
   - Uses same configuration file mechanism

4. **ZHigh Optimizations** (`[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:108-222]()`):
   - Multiple iterations of `RewriteONNXForZHigh`
   - Layout propagation and stick/unstick optimization
   - Constant propagation for BE machines

5. **ZLow Optimizations** (`[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:293-322]()`):
   - Applied after lowering to Affine dialect
   - Stick optimization with hardware-specific parameters
   - MemRef normalization

Sources: `[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:51-338](), [src/Accelerators/NNPA/NNPAAccelerator.cpp:92-97]()`

---

# Page: NNPA Runtime (zdnnx)

# NNPA Runtime (zdnnx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/optimization-onnx-lowering/ConvTranspose-OutputShape.md](docs/optimization-onnx-lowering/ConvTranspose-OutputShape.md)
- [docs/optimization-onnx-lowering/ConvTranspose.md](docs/optimization-onnx-lowering/ConvTranspose.md)
- [src/Accelerators/NNPA/CMakeLists.txt](src/Accelerators/NNPA/CMakeLists.txt)
- [src/Accelerators/NNPA/Runtime/CMakeLists.txt](src/Accelerators/NNPA/Runtime/CMakeLists.txt)
- [src/Accelerators/NNPA/Runtime/OMRuntimeNNPA.c](src/Accelerators/NNPA/Runtime/OMRuntimeNNPA.c)
- [src/Accelerators/NNPA/Runtime/zdnnx/omp_ops.c](src/Accelerators/NNPA/Runtime/zdnnx/omp_ops.c)
- [src/Accelerators/NNPA/Runtime/zdnnx/omp_ops.h](src/Accelerators/NNPA/Runtime/zdnnx/omp_ops.h)
- [src/Accelerators/NNPA/Runtime/zdnnx/seq_ops.c](src/Accelerators/NNPA/Runtime/zdnnx/seq_ops.c)
- [src/Accelerators/NNPA/Runtime/zdnnx/seq_ops.h](src/Accelerators/NNPA/Runtime/zdnnx/seq_ops.h)
- [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx.c](src/Accelerators/NNPA/Runtime/zdnnx/zdnnx.c)
- [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx_ops.c](src/Accelerators/NNPA/Runtime/zdnnx/zdnnx_ops.c)
- [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx_ops.h](src/Accelerators/NNPA/Runtime/zdnnx/zdnnx_ops.h)
- [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx_ops_private.c](src/Accelerators/NNPA/Runtime/zdnnx/zdnnx_ops_private.c)
- [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx_ops_private.h](src/Accelerators/NNPA/Runtime/zdnnx/zdnnx_ops_private.h)
- [src/Accelerators/NNPA/Support/Stickify/Stickify.cpp](src/Accelerators/NNPA/Support/Stickify/Stickify.cpp)
- [src/Accelerators/NNPA/Transform/CMakeLists.txt](src/Accelerators/NNPA/Transform/CMakeLists.txt)
- [src/Accelerators/NNPA/Transform/ReplaceMallocByHugePageMalloc.cpp](src/Accelerators/NNPA/Transform/ReplaceMallocByHugePageMalloc.cpp)
- [src/Accelerators/NNPA/zdnn.cmake](src/Accelerators/NNPA/zdnn.cmake)
- [test/mlir/accelerators/nnpa/module_op_be/lit.local.cfg](test/mlir/accelerators/nnpa/module_op_be/lit.local.cfg)
- [test/mlir/accelerators/nnpa/module_op_be/module_op.mlir](test/mlir/accelerators/nnpa/module_op_be/module_op.mlir)
- [test/mlir/accelerators/nnpa/module_op_le/module_op.mlir](test/mlir/accelerators/nnpa/module_op_le/module_op.mlir)
- [test/mlir/accelerators/nnpa/transform/replace-malloc-hugepage.mlir](test/mlir/accelerators/nnpa/transform/replace-malloc-hugepage.mlir)

</details>



## Purpose and Scope
This page documents the Neural Network Processing Assistant (NNPA) runtime layer, known as `zdnnx`, which provides the underlying support for executing compiled ONNX-MLIR models on IBM Telum zAIU (zDNN) hardware. It covers the runtime initialization and compatibility checking (`OMRuntimeNNPA`), operation wrappers, sequential (`seq_ops.c`) vs. OpenMP (`omp_ops.c`) split execution strategies for tensor tiling, and stickify layout support.

---

## 1. OMRuntimeNNPA Initialization and Lifecycle

The NNPA runtime layer manages the lifecycle of the accelerator device through thread-safe initialization and version compatibility hooks [src/Accelerators/NNPA/Runtime/OMRuntimeNNPA.c:38-68](). 

The initialization state is tracked by the global variable `OMIsInitAccelNNPA`, synchronized via `OMMutexForInitShutdownNNPA` [src/Accelerators/NNPA/Runtime/OMRuntimeNNPA.c:91-94](). The function `OMInitAccelNNPA()` ensures that `zdnnx_init()` is called exactly once across potentially concurrent threads [src/Accelerators/NNPA/Runtime/OMRuntimeNNPA.c:105-118]().

```c
long OMIsInitAccelNNPA = 0;
pthread_mutex_t OMMutexForInitShutdownNNPA = PTHREAD_MUTEX_INITIALIZER;

void OMInitAccelNNPA() {
  if (!OMIsInitAccelNNPA) {
    pthread_mutex_lock(&OMMutexForInitShutdownNNPA);
    if (!OMIsInitAccelNNPA) {
      zdnnx_init();
      OMIsInitAccelNNPA = 1;
    }
    pthread_mutex_unlock(&OMMutexForInitShutdownNNPA);
  }
}
```
*Sources: [src/Accelerators/NNPA/Runtime/OMRuntimeNNPA.c:91-118]()*

Additionally, `OMInitCompatibleAccelNNPA(uint64_t versionNum)` verifies that the architecture level or library version embedded at compile time matches the capability of the executing hardware via `zdnn_is_version_runnable()` [src/Accelerators/NNPA/Runtime/OMRuntimeNNPA.c:159-172]().

### Diagram: Initialization Flow
```mermaid
graph TD
    Start["Model Execution Entry"] --> CheckInit{"OMIsInitAccelNNPA == 1?"}
    CheckInit -- "No" --> LockMutex["pthread_mutex_lock(OMMutexForInitShutdownNNPA)"]
    LockMutex --> Recheck{"OMIsInitAccelNNPA == 1?"}
    Recheck -- "No" --> CallInit["zdnnx_init()"]
    CallInit --> SetFlag["OMIsInitAccelNNPA = 1"]
    SetFlag --> UnlockMutex["pthread_mutex_unlock(...)"]
    Recheck -- "Yes" --> UnlockMutex
    UnlockMutex --> Proceed["Execute NNPA Kernel"]
    CheckInit -- "Yes" --> Proceed
```
*Sources: [src/Accelerators/NNPA/Runtime/OMRuntimeNNPA.c:70-118]()*

---

## 2. zdnnx Operation Wrappers and Memory Management

The `zdnnx` library extends `libzdnn` by introducing tile-based processing, memory alignment routines, and status checking.

### 4K-Aligned Memory Allocation
Because AIU operations demand strict physical page alignment, `zdnnx` implements `malloc_aligned_4k()` which allocates memory with an offset to align buffers to `AIU_PAGESIZE_IN_BYTES` (4096 bytes) and stores the original pointer immediately preceding the aligned boundary [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx.c:38-62]().

### Maximum Dimension and Tensor Size Queries
Runtime constraints such as maximum dimension sizes (`nnpa_max_dim_size_e4`, etc.) and maximum tensor limits are queried dynamically through wrappers in `zdnnx_ops_private.c`, respecting environment overrides like `ZDNNX_MAX_TILE_SIZE_IN_MB` [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx_ops_private.c:24-106]().

*Sources: [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx.c:38-62](), [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx_ops_private.c:24-106]()*

---

## 3. Sequential vs OpenMP Split Execution

When tensors exceed NNPA maximum dimension or tensor size limitations, `zdnnx` splits the workload into smaller tiles. Execution can happen sequentially on a single zAIU or in parallel across multiple zAIUs using OpenMP.

### Sequential Tiling (`seq_ops.c`)
In sequential execution (`zdnnx_seq_unary_elementwise`), `select_tile_sizes()` determines appropriate tile sizes across axes (`E4`, `E3`, `E2`, `E1`) [src/Accelerators/NNPA/Runtime/zdnnx/seq_ops.c:33-143](). If splitting is necessary (`zdnnx_has_one_tile` returns false), buffers are allocated and `copy_data_for_tile()` manages data transfer between full tensors and individual tiles [src/Accelerators/NNPA/Runtime/zdnnx/seq_ops.c:145-196](), [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx.c:75-182]().

### OpenMP Split Execution (`omp_ops.c`)
When `ZDNNX_WITH_OMP` is enabled, operations like matrix multiplication (`zdnnx_omp_matmul`) compute optimal tile dimensions across batch size (`E4`), `M` (`E2`), and `N` (`E1`) to distribute work across multiple zAIUs [src/Accelerators/NNPA/Runtime/zdnnx/omp_ops.c:73-162](). The number of threads is determined via `OM_NUM_ZAIU_THREADS` or `Omp_NUM_THREADS` [src/Accelerators/NNPA/Runtime/zdnnx/omp_ops.c:37-55]().

### Diagram: Execution Strategy Dispatch
```mermaid
graph TD
    OpCall["zdnnx Operation Request"] --> CheckOMP{"ZDNNX_WITH_OMP Enabled?"}
    CheckOMP -- "Yes" --> OMPExec["zdnnx_omp_* (omp_ops.c)"]
    CheckOMP -- "No" --> SeqExec["zdnnx_seq_* (seq_ops.c)"]
    OMPExec --> ComputeOMPTiles["compute_tile_sizes_for_matmul()"]
    SeqExec --> SelectSeqTiles["select_tile_sizes()"]
    ComputeOMPTiles --> DistributeThreads["OpenMP Parallel Loop across zAIUs"]
    SelectSeqTiles --> SingleLoop["Sequential Tile Iteration"]
    DistributeThreads --> CopyData["copy_data_for_tile()"]
    SingleLoop --> CopyData
    CopyData --> CallZDNN["Underlying zdnn primitive"]
```
*Sources: [src/Accelerators/NNPA/Runtime/zdnnx/omp_ops.c:37-162](), [src/Accelerators/NNPA/Runtime/zdnnx/seq_ops.c:33-196](), [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx.c:75-182]()*

*Sources: [src/Accelerators/NNPA/Runtime/zdnnx/seq_ops.c:33-196](), [src/Accelerators/NNPA/Runtime/zdnnx/omp_ops.c:37-162](), [src/Accelerators/NNPA/Runtime/zdnnx/zdnnx.c:75-182]*

---

## 4. Stickify Support and Memory Layouts

Data used by the NNPA accelerator must be transformed into hardware-friendly "stickified" layouts. The `Stickify.cpp` translation unit provides helper routines, cell dimensions, and descriptor verifications [src/Accelerators/NNPA/Support/Stickify/Stickify.cpp:33-180]().

Key layout properties defined for AIU sticks include:
* `AIU_BYTES_PER_STICK`: `128` bytes [src/Accelerators/NNPA/Support/Stickify/Stickify.cpp:51]()
* `AIU_2BYTE_CELLS_PER_STICK`: `64` cells [src/Accelerators/NNPA/Support/Stickify/Stickify.cpp:53]()
* `AIU_PAGESIZE_IN_BYTES`: `4096` bytes [src/Accelerators/NNPA/Support/Stickify/Stickify.cpp:57]()

Functions such as `get_rnn_concatenated_dim1()` and `get_rnn_concatenated_dim2()` compute padded and concatenated dimensional boundaries required for recurrent neural network gates (e.g., `ZDNN_FICO`, `ZDNN_ZRH`) [src/Accelerators/NNPA/Support/Stickify/Stickify.cpp:162-181]().

*Sources: [src/Accelerators/NNPA/Support/Stickify/Stickify.cpp:33-181]()*

---

# Page: Runtime Library and Language Bindings

# Runtime Library and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DockerInDocker.md](docs/DockerInDocker.md)
- [docs/doc_example/main.cpp](docs/doc_example/main.cpp)
- [include/onnx-mlir/Runtime/OMTensor.h](include/onnx-mlir/Runtime/OMTensor.h)
- [include/onnx-mlir/Runtime/OMTensorList.h](include/onnx-mlir/Runtime/OMTensorList.h)
- [include/onnx-mlir/Runtime/OnnxDataType.h](include/onnx-mlir/Runtime/OnnxDataType.h)
- [include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc](include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc)
- [src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp](src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp)
- [src/Runtime/CMakeLists.txt](src/Runtime/CMakeLists.txt)
- [src/Runtime/ExecutionSession.cpp](src/Runtime/ExecutionSession.cpp)
- [src/Runtime/ExecutionSession.hpp](src/Runtime/ExecutionSession.hpp)
- [src/Runtime/OMTensor.inc](src/Runtime/OMTensor.inc)
- [src/Runtime/OMTensorList.inc](src/Runtime/OMTensorList.inc)
- [src/Runtime/jni/CMakeLists.txt](src/Runtime/jni/CMakeLists.txt)
- [src/Runtime/jni/Jsoniter.cmake](src/Runtime/jni/Jsoniter.cmake)
- [src/Runtime/jni/jnilog.c](src/Runtime/jni/jnilog.c)
- [src/Runtime/jni/jnilog.h](src/Runtime/jni/jnilog.h)
- [src/Runtime/jni/jniwrapper.c](src/Runtime/jni/jniwrapper.c)
- [src/Runtime/python/PyExecutionSession.cpp](src/Runtime/python/PyExecutionSession.cpp)
- [src/Runtime/python/PyExecutionSession.hpp](src/Runtime/python/PyExecutionSession.hpp)
- [src/Runtime/python/PyFloat16.hpp](src/Runtime/python/PyFloat16.hpp)
- [src/Runtime/python/PyRuntime.py](src/Runtime/python/PyRuntime.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/fx_utils.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/fx_utils.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/register.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/register.py)
- [src/Support/CMakeLists.txt](src/Support/CMakeLists.txt)

</details>



The ONNX-MLIR runtime library provides the execution infrastructure required to load and run compiled model shared libraries (`.so`, `.dll`, or `.dylib`) across multiple host languages (C, C++, Python, Java, and PyTorch). The runtime decouples statically compiled MLIR memrefs from dynamic host environments by defining a neutral data representation (`OMTensor`), managing shared library entry points, and exposing unified session abstractions.

For deep technical details, refer to the child pages:
- [OMTensor and Runtime C API](#8.1)
- [Python Runtime and PyTorch Integration](#8.2)
- [Java/JNI Runtime](#8.3)

---

## 8.1. OMTensor and Runtime C API

At the lowest level, compiled models expose standard C entry points (such as `run_main_graph`) that accept and return pointers to `OMTensorList` structures [src/Runtime/jni/jniwrapper.c:33-34]. The `OMTensor` struct mirrors MLIR memref descriptors dynamically, tracking data pointers, ranks, shapes, strides, and memory ownership (`_owning`) [src/Runtime/OMTensor.inc:72-141, include/onnx-mlir/Runtime/OMTensor.h:39-52]. 

The runtime C API (`cruntime`) also bundles helper kernels required during model execution, such as sorting (`OMSort`), top-k extraction (`OMTopK`), unique elements (`OMUnique`), image resizing (`OMResize`), and performance instrumentation (`OMInstrument`) [src/Runtime/CMakeLists.txt:18-45].

For full details on tensor memory management, creation functions (`omTensorCreate`, `omTensorCreateEmpty`), signature queries, and helper kernels, see [OMTensor and Runtime C API](#8.1).

```mermaid
graph TD
  subgraph "Runtime C Layer [src/Runtime/]"
    A["OMTensor [src/Runtime/OMTensor.inc:72-141]"] --> B["OMTensorList [src/Runtime/OMTensorList.inc:34-71]"]
    C["cruntime [src/Runtime/CMakeLists.txt:18-45]" --> A
    D["OMInstrument [src/Runtime/OMInstrument.h]()"] --> C
  end
```
Sources: `src/Runtime/OMTensor.inc:72-141`, `src/Runtime/CMakeLists.txt:18-45`, `src/Runtime/OMTensorList.inc:34-71`

---

## 8.2. Python Runtime and PyTorch Integration

The C++ `ExecutionSession` class (`[src/Runtime/ExecutionSession.hpp:69-140]()`) handles dynamic library loading (`dlopen` / `DynamicLibrary`), symbol resolution (`omQueryEntryPoints`, `omInputSignature`), and invocation safety (`[src/Runtime/ExecutionSession.cpp:61-186]()`). 

The `PyExecutionSession` class (`[src/Runtime/python/PyExecutionSession.hpp:28-64]()`) wraps `ExecutionSession` using pybind11, exposing `OMExecutionSession` to Python via the `PyRuntimeC` module (`[src/Runtime/python/PyExecutionSession.hpp:74-90]()`). The high-level Python wrapper (`[src/Runtime/python/PyRuntime.py:28-64]()`) further adapts NumPy arrays to underlying memory layouts. Additionally, `torch_onnxmlir` integrates ONNX-MLIR as a PyTorch execution backend with caching and metrics.

For complete coverage of packaging (`om_pyrt`), compilation bindings (`PyOMCompile`), and PyTorch integration, see [Python Runtime and PyTorch Integration](#8.2).

```mermaid
graph TD
  subgraph "Python Layer [src/Runtime/python/]"
    A["PyRuntime.py [src/Runtime/python/PyRuntime.py:28-64]"] --> B["PyExecutionSession [src/Runtime/python/PyExecutionSession.hpp:28-64]"]
  end
  subgraph "C++ Core [src/Runtime/]"
    B --> C["ExecutionSession [src/Runtime/ExecutionSession.hpp:69-140]"]
    C --> D["OMTensorUtils [src/Runtime/CMakeLists.txt:59-74]"]
  end
```
Sources: `src/Runtime/ExecutionSession.hpp:69-140`, `src/Runtime/python/PyExecutionSession.hpp:28-90`, `src/Runtime/python/PyRuntime.py:28-64`, `src/Runtime/CMakeLists.txt:59-74`

---

## 8.3. Java/JNI Runtime

Java integration is facilitated through a Java Native Interface (JNI) wrapper layer (`[src/Runtime/jni/jniwrapper.c:11-34]()`) that maps Java Native Methods to the underlying C runtime APIs and `OMTensor` operations. Thread-safe logging utilities (`[src/Runtime/jni/jnilog.c:15-34]`, `[src/Runtime/jni/jnilog.h:16-22]()`) handle diagnostic tracing and error propagation across the JNI boundary.

The Java runtime packaging (`EmitJNI`) provides `OMModel` and `OMTensor` Java classes for model loading and tensor manipulation.

For details on JNI packaging, class specifications, and error handling, see [Java/JNI Runtime](#8.3).

```mermaid
graph TD
  subgraph "Java JNI Layer [src/Runtime/jni/]"
    A["jniwrapper.c [src/Runtime/jni/jniwrapper.c:11-34]"] --> B["jnilog.c [src/Runtime/jni/jnilog.c:15-34]"]
    A --> C["OMTensor [src/Runtime/OMTensor.inc:72-141]"]
  end
```
Sources: `src/Runtime/jni/jniwrapper.c:11-34`, `src/Runtime/jni/jnilog.c:15-34`, `src/Runtime/jni/jnilog.h:16-22`

---

# Page: OMTensor and Runtime C API

# OMTensor and Runtime C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Instrumentation.md](docs/Instrumentation.md)
- [include/onnx-mlir/Runtime/OMInstrument.h](include/onnx-mlir/Runtime/OMInstrument.h)
- [include/onnx-mlir/Runtime/OMTensor.h](include/onnx-mlir/Runtime/OMTensor.h)
- [include/onnx-mlir/Runtime/OMTensorList.h](include/onnx-mlir/Runtime/OMTensorList.h)
- [include/onnx-mlir/Runtime/OnnxDataType.h](include/onnx-mlir/Runtime/OnnxDataType.h)
- [include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc](include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc)
- [src/Conversion/KrnlToLLVM/KrnlInstrument.cpp](src/Conversion/KrnlToLLVM/KrnlInstrument.cpp)
- [src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp](src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp)
- [src/Runtime/OMIndexLookup.c](src/Runtime/OMIndexLookup.c)
- [src/Runtime/OMInstrument.c](src/Runtime/OMInstrument.c)
- [src/Runtime/OMResize.c](src/Runtime/OMResize.c)
- [src/Runtime/OMSort.c](src/Runtime/OMSort.c)
- [src/Runtime/OMTensor.inc](src/Runtime/OMTensor.inc)
- [src/Runtime/OMTensorList.inc](src/Runtime/OMTensorList.inc)
- [src/Runtime/OMTopK.c](src/Runtime/OMTopK.c)
- [src/Runtime/OMUnique.c](src/Runtime/OMUnique.c)
- [src/Runtime/PerfData.inc](src/Runtime/PerfData.inc)
- [src/Runtime/jni/CMakeLists.txt](src/Runtime/jni/CMakeLists.txt)
- [src/Runtime/jni/Jsoniter.cmake](src/Runtime/jni/Jsoniter.cmake)
- [src/Runtime/jni/jnilog.c](src/Runtime/jni/jnilog.c)
- [src/Runtime/jni/jnilog.h](src/Runtime/jni/jnilog.h)
- [src/Runtime/jni/jniwrapper.c](src/Runtime/jni/jniwrapper.c)
- [test/unit/BType/TestBType.cpp](test/unit/BType/TestBType.cpp)
- [test/unit/CMakeLists.txt](test/unit/CMakeLists.txt)
- [test/unit/GemmVersionConv/CMakeLists.txt](test/unit/GemmVersionConv/CMakeLists.txt)
- [test/unit/GemmVersionConv/TestGemmVersionConv.cpp](test/unit/GemmVersionConv/TestGemmVersionConv.cpp)
- [test/unit/TestInstrumentation.cpp](test/unit/TestInstrumentation.cpp)
- [utils/collect_perf_stats.sh](utils/collect_perf_stats.sh)
- [utils/parse-cntr-report.py](utils/parse-cntr-report.py)
- [utils/perf_counters.txt](utils/perf_counters.txt)

</details>



## Purpose and Scope

This page documents the ONNX-MLIR runtime library, focusing on the `OMTensor` and `OMTensorList` data structures, the C-compatible runtime API (`include/onnx-mlir/Runtime`), data type definitions, and built-in runtime helper kernels (`OMSort`, `OMTopK`, `OMUnique`, `OMResize`, and `OMInstrument`). The runtime layer bridges statically compiled MLIR `MemRef` abstractions to dynamically managed C structures, enabling seamless integration with execution engines, foreign function interfaces (FFIs), and language bindings.

---

## 1. OMTensor and OMTensorList Data Structures

Compiled MLIR models deal with `MemRef` types where element types, ranks, and static dimensions are encoded at compile time. To interact with compiled executables dynamically at runtime, ONNX-MLIR provides `OMTensor`—a runtime-amenable representation of multi-dimensional arrays.

An `OMTensor` struct encapsulates pointers to allocated and aligned memory, tensor rank, shape, strides, data type, and memory ownership flags [src/Runtime/OMTensor.inc:72-141]():

```c
struct OMTensor {
  void *_allocatedPtr; 
  void *_alignedPtr;   
  int64_t _offset;   
  int64_t *_shape;   
  int64_t *_strides; 
  int64_t _rank;     
  OM_DATA_TYPE _dataType; 
  int64_t _owning; 
};
```

An `OMTensorList` aggregates multiple `OMTensor` instances (representing model inputs or outputs) into a unified list container [src/Runtime/OMTensorList.inc:34-71]():

```c
struct OMTensorList {
  OMTensor **_omts; 
  int64_t _size; 
  bool _shallow; 
};
```

```mermaid
graph TD
  subcol1["OMTensorList Structure"]
  TL["OMTensorList"] -->|"_omts"| Arr["OMTensor* Array"]
  Arr --> T1["OMTensor 0"]
  Arr --> T2["OMTensor 1"]
  T1 -->|"_allocatedPtr"| Mem1["Data Buffer"]
  T1 -->|"_shape / _strides"| Shape1["Shape/Stride Arrays"]
  T1 -->|"_dataType"| DType1["OM_DATA_TYPE"]
```
*Diagram 1: Structural layout of `OMTensorList` and `OMTensor` interacting with raw data buffers.*

Sources: `src/Runtime/OMTensor.inc`, `src/Runtime/OMTensorList.inc`, `include/onnx-mlir/Runtime/OMTensor.h`

---

## 2. Entry Point and Signature APIs

The compiled shared library exports an entry point function (conventionally `run_main_graph`) that accepts an `OMTensorList*` of inputs and returns an `OMTensorList*` of outputs [src/Runtime/jni/jniwrapper.c:33](). 

The runtime C API provides lifecycle management functions defined in `include/onnx-mlir/Runtime/OMTensor.h` and `include/onnx-mlir/Runtime/OMTensorList.h`:

* `omTensorCreate(void *data_ptr, const int64_t *shape, int64_t rank, OM_DATA_TYPE dtype)` [include/onnx-mlir/Runtime/OMTensor.h:92-93]()
* `omTensorCreateWithOwnership(void *data_ptr, const int64_t *shape, int64_t rank, OM_DATA_TYPE dtype, int64_t owning)` [include/onnx-mlir/Runtime/OMTensor.h:123-124]()
* `omTensorCreateEmpty(const int64_t *shape, int64_t rank, OM_DATA_TYPE dtype)` [include/onnx-mlir/Runtime/OMTensor.h:143-144]()
* `omTensorDestroy(OMTensor *tensor)` [include/onnx-mlir/Runtime/OMTensor.h:159]()
* `omTensorListCreate(OMTensor **tensors, int64_t n)` [src/Runtime/OMTensorList.inc:74]()
* `omTensorListDestroy(OMTensorList *list)` [src/Runtime/OMTensorList.inc:99]()
* `omTensorListDestroyShallow(OMTensorList *list)` [src/Runtime/OMTensorList.inc:112]()

Sources: `src/Runtime/OMTensor.inc`, `src/Runtime/OMTensorList.inc`, `include/onnx-mlir/Runtime/OMTensor.h`, `src/Runtime/jni/jniwrapper.c`

---

## 3. Data Types and Type System

ONNX-MLIR defines runtime data types through the `OM_DATA_TYPE` enum (`OnnxDataType.h`), which mirrors the ONNX standard type system. Supported types include:
* Integers: `ONNX_TYPE_INT8`, `ONNX_TYPE_UINT8`, `ONNX_TYPE_INT16`, `ONNX_TYPE_UINT16`, `ONNX_TYPE_INT32`, `ONNX_TYPE_UINT32`, `ONNX_TYPE_INT64`, `ONNX_TYPE_UINT64`
* Floats: `ONNX_TYPE_FLOAT16`, `ONNX_TYPE_BFLOAT16`, `ONNX_TYPE_FLOAT`, `ONNX_TYPE_DOUBLE`
* Booleans and Complex numbers: `ONNX_TYPE_BOOL`, `ONNX_TYPE_COMPLEX64`, `ONNX_TYPE_COMPLEX128`
* Other types: `ONNX_TYPE_STRING`, `ONNX_TYPE_UNDEFINED`

Metadata helpers in `OnnxDataTypeMetaData.inc` provide element size queries (`getDataTypeSize`) and conversion functions used by runtime logging and kernels.

Sources: `include/onnx-mlir/Runtime/OnnxDataType.h`, `include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc`

---

## 4. Runtime Helper Kernels

ONNX-MLIR includes standalone runtime helper kernels implemented in C to support complex operations that are inefficient or impractical to lower entirely into basic MLIR loops.

### 4.1. OMTopK and OMSort
* `omTensorSort`: Performs multidimensional tensor sorting along a specified axis.
* `omTensorTopK`: Implements stable partial sorting via a heapsort partial reduction [src/Runtime/OMTopK.c:115-151](). Depending on $K$ relative to the axis size, `omTensorTopK` automatically falls back to a full `omTensorSort` when $K \ge 0.9 \times \text{size}$ [src/Runtime/OMTopK.c:148-151]().

Sources: `src/Runtime/OMTopK.c`, `src/Runtime/OMSort.c`

### 4.2. OMUnique and OMResize
* `OMUnique`: Computes unique elements and inverse indices for tensor compression or set operations.
* `OMResize`: Implements image and tensor resizing algorithms (nearest neighbor, bilinear/bicubic interpolation) required by ONNX Resize operators.

Sources: `src/Runtime/OMUnique.c`, `src/Runtime/OMResize.c`

### 4.3. OMInstrument and Performance Profiling
The `OMInstrument` library (`OMInstrument.c`, `OMInstrument.h`) provides fine-grained runtime instrumentation for time and memory usage tracking. When models are compiled with instrumentation flags (e.g., `--instrument-ops`, `--InstrumentReportTime`, `--InstrumentReportMemory`), instrumentation points log execution metrics [docs/Instrumentation.md:15-38]():

```mermaid
graph TD
  subcol2["Instrumentation Workflow"]
  App["Compiled Model .so"] -->|"OMInstrumentPointInit"| Inst["OMInstrument.c"]
  Inst -->|"GetTime / ReportMemory"| Output["==PERF-REPORT== / ==MEM-REPORT=="]
  Env["ONNX_MLIR_NO_INSTRUMENT"] -->|"Disables"| Inst
```
*Diagram 2: Flow of runtime performance reporting via `OMInstrument.c`.*

Runtime behavior can be controlled via environment variables:
* `ONNX_MLIR_NO_INSTRUMENT`: Disables all instrumentation reporting [docs/Instrumentation.md:80]().
* `ONNX_MLIR_NO_INSTRUMENT_TIME`: Disables time usage logging [docs/Instrumentation.md:81]().
* `ONNX_MLIR_NO_INSTRUMENT_MEMORY`: Disables memory footprint reports [docs/Instrumentation.md:82]().
* `ONNX_MLIR_INSTRUMENT_FILE`: Redirects instrumentation output to a specified file path [docs/Instrumentation.md:83]().

Sources: `src/Runtime/OMInstrument.c`, `include/onnx-mlir/Runtime/OMInstrument.h`, `docs/Instrumentation.md`

---

# Page: Python Runtime and PyTorch Integration

# Python Runtime and PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildbot/jenkins-verify-om-package.py](.buildbot/jenkins-verify-om-package.py)
- [OMPyRt.cmake](OMPyRt.cmake)
- [docker/Dockerfile.om-pyrt-light](docker/Dockerfile.om-pyrt-light)
- [docs/BuildPyRuntimeLight.md](docs/BuildPyRuntimeLight.md)
- [docs/DockerInDocker.md](docs/DockerInDocker.md)
- [docs/RunTorchModel.md](docs/RunTorchModel.md)
- [docs/UsingPyRuntime.md](docs/UsingPyRuntime.md)
- [docs/doc_example/main.cpp](docs/doc_example/main.cpp)
- [docs/mnist_example/Mnist.java](docs/mnist_example/Mnist.java)
- [docs/mnist_example/gen_mnist_onnx.py](docs/mnist_example/gen_mnist_onnx.py)
- [docs/mnist_example/mnist-compile.py](docs/mnist_example/mnist-compile.py)
- [docs/mnist_example/mnist-runPyCompileAndRuntime.py](docs/mnist_example/mnist-runPyCompileAndRuntime.py)
- [docs/mnist_example/mnist-runPyRuntime.py](docs/mnist_example/mnist-runPyRuntime.py)
- [docs/mnist_example/mnist.onnx](docs/mnist_example/mnist.onnx)
- [pyproject.toml](pyproject.toml)
- [src/Compiler/CommandUtils.cpp](src/Compiler/CommandUtils.cpp)
- [src/Compiler/CommandUtils.hpp](src/Compiler/CommandUtils.hpp)
- [src/Compiler/OMCompile.cpp](src/Compiler/OMCompile.cpp)
- [src/Compiler/OMCompile.hpp](src/Compiler/OMCompile.hpp)
- [src/Compiler/OMPyRt.cmake](src/Compiler/OMPyRt.cmake)
- [src/Runtime/CMakeLists.txt](src/Runtime/CMakeLists.txt)
- [src/Runtime/ExecutionSession.cpp](src/Runtime/ExecutionSession.cpp)
- [src/Runtime/ExecutionSession.hpp](src/Runtime/ExecutionSession.hpp)
- [src/Runtime/python/CMakeLists.txt](src/Runtime/python/CMakeLists.txt)
- [src/Runtime/python/OMPyCompile/src/OMPyCompile/__init__.py](src/Runtime/python/OMPyCompile/src/OMPyCompile/__init__.py)
- [src/Runtime/python/OMPyCompile/src/OMPyCompile/standalone_driver.py](src/Runtime/python/OMPyCompile/src/OMPyCompile/standalone_driver.py)
- [src/Runtime/python/PyExecutionSession.cpp](src/Runtime/python/PyExecutionSession.cpp)
- [src/Runtime/python/PyExecutionSession.hpp](src/Runtime/python/PyExecutionSession.hpp)
- [src/Runtime/python/PyFloat16.hpp](src/Runtime/python/PyFloat16.hpp)
- [src/Runtime/python/PyOMCompile.cpp](src/Runtime/python/PyOMCompile.cpp)
- [src/Runtime/python/PyOMCompile.hpp](src/Runtime/python/PyOMCompile.hpp)
- [src/Runtime/python/PyOMCompile.py](src/Runtime/python/PyOMCompile.py)
- [src/Runtime/python/PyRuntime.py](src/Runtime/python/PyRuntime.py)
- [src/Runtime/python/om_pyrt/src/om_pyrt/__init__.py](src/Runtime/python/om_pyrt/src/om_pyrt/__init__.py)
- [src/Runtime/python/om_pyrt/tests/use_container_compiler.py](src/Runtime/python/om_pyrt/tests/use_container_compiler.py)
- [src/Runtime/python/om_pyrt/tests/use_local_compiler.py](src/Runtime/python/om_pyrt/tests/use_local_compiler.py)
- [src/Runtime/python/om_pyrt/tests/use_standalone_compile.py](src/Runtime/python/om_pyrt/tests/use_standalone_compile.py)
- [src/Runtime/python/onnxmlirdocker.py](src/Runtime/python/onnxmlirdocker.py)
- [src/Runtime/python/torch_onnxmlir/README.md](src/Runtime/python/torch_onnxmlir/README.md)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/__init__.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/__init__.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/backend.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/backend.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/config.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/config.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/explain.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/explain.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/fx_utils.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/fx_utils.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/metrics.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/metrics.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/register.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/register.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/sessioncache.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/sessioncache.py)
- [src/Runtime/python/torch_onnxmlir/tests/CMakeLists.txt](src/Runtime/python/torch_onnxmlir/tests/CMakeLists.txt)
- [src/Runtime/python/torch_onnxmlir/tests/test_cache_integrity.py](src/Runtime/python/torch_onnxmlir/tests/test_cache_integrity.py)
- [src/Runtime/python/torch_onnxmlir/tests/test_explain_context.py](src/Runtime/python/torch_onnxmlir/tests/test_explain_context.py)
- [src/Runtime/python/torch_onnxmlir/tests/test_explain_simple_model.py](src/Runtime/python/torch_onnxmlir/tests/test_explain_simple_model.py)
- [src/Support/CMakeLists.txt](src/Support/CMakeLists.txt)
- [test/multiple-models/add_sub_onnx.py](test/multiple-models/add_sub_onnx.py)
- [utils/example-cfg.yaml](utils/example-cfg.yaml)
- [utils/python/transformers/run_gpt2_from_huggingface.py](utils/python/transformers/run_gpt2_from_huggingface.py)

</details>



The purpose of this section is to document how Python programs interact with compiled ONNX models through the ONNX-MLIR runtime layer. This includes the underlying C++ `ExecutionSession` class, the `PyRuntime` and `PyExecutionSession` pybind11 wrappers, `om_pyrt` wheel packaging, `PyOMCompile` for on-the-fly compilation, and the `torch_onnxmlir` backend which integrates ONNX-MLIR with PyTorch's `torch.compile()` infrastructure complete with hash-based session caching and performance metrics.

---

## 1. C++ ExecutionSession Infrastructure

The core mechanism allowing host applications to load and execute compiled model shared libraries (`.so`, `.dylib`, or `.dll`) is the `onnx_mlir::ExecutionSession` class [src/Runtime/ExecutionSession.hpp:55-69](). 

### Key Classes and Methods
* `ExecutionSession::ExecutionSession(const std::string &sharedLibPath, const std::string &tag, const bool defaultEntryPoint)`: Loads the shared library via `dlopen` (POSIX) or `llvm::sys::DynamicLibrary` (Windows), setting up `OM_CONSTANT_PATH` if needed [src/Runtime/ExecutionSession.cpp:61-143]().
* `ExecutionSession::loadModel()`: Resolves critical entry points using symbol lookups, including `omQueryEntryPoints`, `omInputSignature`, `omOutputSignature`, `omCompilationInfo`, and the model entry point function (`run_main_graph` or tagged equivalents) [src/Runtime/ExecutionSession.cpp:71-186]().
* `ExecutionSession::run(OMTensorList *input)`: Executes inference by passing an `OMTensorList` pointer to the compiled model entry point [src/Runtime/ExecutionSession.hpp:107]().
* `ExecutionSession::runDebug()`: Executes inference within a POSIX signal handler context to intercept segmentation faults or assertion failures and throw structured exceptions [src/Runtime/ExecutionSession.hpp:118-119]().

```mermaid
graph TD
    A["ExecutionSession::ExecutionSession"] --> B["ExecutionSession::loadModel"]
    B --> C["dlopen / DynamicLibrary::getLibrary"]
    C --> D["dlsym: omQueryEntryPoints"]
    C --> E["dlsym: omInputSignature"]
    C --> F["dlsym: omOutputSignature"]
    C --> G["dlsym: entryPointFuncType run_main_graph"]
    G --> H["ExecutionSession::run"]

    subclass: "Sources: [src/Runtime/ExecutionSession.hpp:69-139](), [src/Runtime/ExecutionSession.cpp:61-186]()"
```
Sources: [src/Runtime/ExecutionSession.hpp:69-139](), [src/Runtime/ExecutionSession.cpp:61-186]()

---

## 2. PyRuntime and om_pyrt Packaging

Python bindings are exposed via `PyExecutionSession`, which inherits from `onnx_mlir::ExecutionSession` and uses `pybind11` to bridge C++ tensor lists with NumPy arrays [src/Runtime/python/PyExecutionSession.hpp:28-31]().

### PyExecutionSession and PyRuntime.py
* `PyExecutionSession::pyRunImplementation`: Unpacks incoming NumPy arrays, shapes, and strides, converting them into internal `OMTensor` structures before invoking the compiled model [src/Runtime/python/PyExecutionSession.hpp:46-51]().
* `OMExecutionSession` (in `PyRuntime.py`) subclasses the underlying C++ exported `OMExecutionSession_` class from `PyRuntimeC`, flattening NumPy arrays (`inp.ravel()`) and constructing signature tracking arrays [src/Runtime/python/PyRuntime.py:18-45]().

```mermaid
graph TD
    A["Python Script"] --> B["OMExecutionSession::run (PyRuntime.py)"]
    B --> C["PyExecutionSession::pyRunImplementation (PyExecutionSession.cpp)"]
    C --> D["ExecutionSession::run (ExecutionSession.cpp)"]
    D --> E["Compiled model.so entryPointFuncType"]

    subclass: "Sources: [src/Runtime/python/PyExecutionSession.hpp:28-64](), [src/Runtime/python/PyRuntime.py:28-45]()"
```
Sources: [src/Runtime/python/PyExecutionSession.hpp:28-64](), [src/Runtime/python/PyRuntime.py:28-45]()

### Packaging om_pyrt
The `om_pyrt` package layout bundles the shared libraries and Python wrapper modules (`PyRuntime.py`, `PyOMCompile.py`) into a wheel-ready directory structure via CMake custom targets [src/Runtime/python/CMakeLists.txt:108-134]().

Sources: [src/Runtime/python/CMakeLists.txt:108-134](), [src/Runtime/python/PyExecutionSession.hpp:28-64](), [src/Runtime/python/PyRuntime.py:28-45]()

---

## 3. PyOMCompile Integration

Compiler capabilities are exposed to Python through the `PyOMCompileC` pybind11 module and the `PyOMCompile.py` wrapper [src/Runtime/python/CMakeLists.txt:9-11](), [src/Runtime/python/CMakeLists.txt:162-171](). This module embeds the `OMCompile` library interface, enabling callers to parse `.onnx` files, apply compiler options programmatically, and generate executable model shared libraries directly within Python pipelines.

Sources: [src/Runtime/python/CMakeLists.txt:9-11](), [src/Runtime/python/CMakeLists.txt:162-171]()

---

## 4. PyTorch Integration (`torch_onnxmlir`)

The `torch_onnxmlir` package provides an ONNX-MLIR backend for PyTorch's `torch.compile()` framework [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/backend.py:9-11]().

### Backend Architecture and Execution Flow
When a model is compiled via `torch.compile(model, backend="onnxmlir", options=om_options)`, the `onnnxmlir_backend` entry point checks graph validity, constructs a `TorchONNXMLIR` object, exports the graph, compiles it using ONNX-MLIR, and executes inference through `om_pyrt`'s `InferenceSession` [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/backend.py:141-170]().

```mermaid
graph TD
    A["torch.compile(model, backend='onnxmlir')"] --> B["onnxmlir_backend (backend.py)"]
    B --> C{"has_no_inputs_or_outputs or unsupported ops?"}
    C -- "Yes" --> D["eager_forward_fn (Fallback)"]
    C -- "No" --> E["TorchONNXMLIR Export & Compile"]
    E --> F["generate_hash_key"]
    F --> G["SessionCache::get / load_from_disk"]
    G -- "Cache Miss" --> H["Compile via om_pyrt / onnx-mlir"]
    H --> I["SessionCache::put (Write to disk)"]
    G -- "Cache Hit" --> J["InferenceSession::run"]
    I --> J

    subclass: "Sources: [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/backend.py:141-170](), [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/sessioncache.py:89-112]()"
```
Sources: [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/backend.py:141-170](), [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/sessioncache.py:89-112]()

### Session Cache and Security
The `SessionCache` class manages compiled model artifacts to avoid redundant compilation overhead [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/sessioncache.py:89-95]().
* **Secure Storage**: Cache directories are initialized with `0o700` permissions (`_makedirs_secure`) to restrict local access [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/sessioncache.py:40-73]().
* **Artifact Integrity**: Cached `.so` and `.constants.bin` files maintain SHA-256 digests recorded in `om_backend_config.json`. Upon loading from disk, `load_from_disk` verifies these hashes before executing `dlopen`, treating any mismatch as a cache miss to defend against tampering [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/sessioncache.py:124-171]().

Sources: [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/sessioncache.py:40-171]()

### Configuration and Performance Metrics
* **Configuration (`config.py`)**: Controls parameters such as `same_hash_size`, `session_cache_limit`, custom `cache_dir`, and test dataset generation flags [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/config.py:18-45]().
* **Metrics and Explain (`explain.py`, `metrics.py`)**: Collects telemetry during compilation and execution, tracking cache hit rates, execution times, and eager fallbacks via context managers like `torch_onnxmlir.explain_context()` [src/Runtime/python/torch_onnxmlir/README.md:99-158]().

Sources: [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/config.py:18-45](), [src/Runtime/python/torch_onnxmlir/README.md:99-158]()

---

# Page: Java/JNI Runtime

# Java/JNI Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/onnx-mlir/Runtime/CMakeLists.txt](include/onnx-mlir/Runtime/CMakeLists.txt)
- [include/onnx-mlir/Runtime/OMTensor.h](include/onnx-mlir/Runtime/OMTensor.h)
- [include/onnx-mlir/Runtime/OMTensorList.h](include/onnx-mlir/Runtime/OMTensorList.h)
- [include/onnx-mlir/Runtime/OnnxDataType.h](include/onnx-mlir/Runtime/OnnxDataType.h)
- [include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc](include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc)
- [src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp](src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp)
- [src/Runtime/OMTensor.inc](src/Runtime/OMTensor.inc)
- [src/Runtime/OMTensorList.inc](src/Runtime/OMTensorList.inc)
- [src/Runtime/jni/CMakeLists.txt](src/Runtime/jni/CMakeLists.txt)
- [src/Runtime/jni/Jsoniter.cmake](src/Runtime/jni/Jsoniter.cmake)
- [src/Runtime/jni/jnidummy.c](src/Runtime/jni/jnidummy.c)
- [src/Runtime/jni/jnilog.c](src/Runtime/jni/jnilog.c)
- [src/Runtime/jni/jnilog.h](src/Runtime/jni/jnilog.h)
- [src/Runtime/jni/jniwrapper.c](src/Runtime/jni/jniwrapper.c)
- [src/Runtime/jni/src/com/ibm/onnxmlir/OMLogger.java](src/Runtime/jni/src/com/ibm/onnxmlir/OMLogger.java)
- [src/Runtime/jni/src/com/ibm/onnxmlir/OMModel.java](src/Runtime/jni/src/com/ibm/onnxmlir/OMModel.java)
- [src/Runtime/jni/src/com/ibm/onnxmlir/OMRunner.java](src/Runtime/jni/src/com/ibm/onnxmlir/OMRunner.java)
- [src/Runtime/jni/src/com/ibm/onnxmlir/OMTensor.java](src/Runtime/jni/src/com/ibm/onnxmlir/OMTensor.java)
- [src/Runtime/jni/src/com/ibm/onnxmlir/OMTensorList.java](src/Runtime/jni/src/com/ibm/onnxmlir/OMTensorList.java)
- [test/unit/Runtime/OMTensorTest.c](test/unit/Runtime/OMTensorTest.c)

</details>



## Purpose and Scope
This page documents the ONNX-MLIR Java/JNI runtime architecture, detailing how Java applications interact with compiled ONNX models. It covers the Java API classes (`OMModel`, `OMTensor`, and `OMTensorList`), the native JNI wrapper implementation (`jniwrapper.c`), thread-local logging mechanisms (`jnilog.c`), and the compilation packaging flow (`EmitJNI`).

---

## 1. Component Architecture and System Interaction

The ONNX-MLIR Java runtime bridges managed Java bytecode with native compiled model libraries (`.so` or `.dll`) encapsulated inside a Java Archive (JAR) produced by the compiler driver when `--EmitJNI` is specified.

```mermaid
graph TD
    subgraph "Managed Java Space"
        A["com.ibm.onnxmlir.OMModel"] -->|Calls static method| B["com.ibm.onnxmlir.OMTensorList"]
        B -->|Contains| C["com.ibm.onnxmlir.OMTensor"]
    end
    subgraph "Native JNI Boundary"
        A -->|JNI Native Call main_graph_jni| D["src/Runtime/jni/jniwrapper.c"]
        D -->|Wraps/Unwraps| E["OMTensorList"]
    end
    subgraph "Compiled Model Library"
        D -->|Invokes entry point| F["run_main_graph"]
    end

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Component Architecture bridging Java classes to native runtime structures.*

Sources: `src/Runtime/jni/src/com/ibm/onnxmlir/OMModel.java` [src/Runtime/jni/src/com/ibm/onnxmlir/OMModel.java:105-184](), `src/Runtime/jni/jniwrapper.c` [src/Runtime/jni/jniwrapper.c:33-35](), `src/Runtime/OMTensorList.inc` [src/Runtime/OMTensorList.inc:34-71]()

---

## 2. Java API Classes (`OMModel`, `OMTensor`, and `OMTensorList`)

The Java runtime package provides core classes under the `com.ibm.onnxmlir` namespace. 

* **`OMModel`**: Implements the model entry point wrapper and handles dynamic extraction and loading of native shared libraries packaged within the JAR file [src/Runtime/jni/src/com/ibm/onnxmlir/OMModel.java:105-168](). Its static initializer extracts embedded `.so` files into a temporary directory, loads them using `System.load()`, and defines native method declarations such as `main_graph_jni` [src/Runtime/jni/src/com/ibm/onnxmlir/OMModel.java:170-174]().
* **`OMTensor`**: Manages tensor data, shapes, strides, and data types on the Java side, backed by NIO `ByteBuffer` objects for efficient zero-copy or direct memory operations [src/Runtime/jni/src/com/ibm/onnxmlir/OMTensor.java:18-107](). It defines standard ONNX data type constants and type size mappings [src/Runtime/jni/src/com/ibm/onnxmlir/OMTensor.java:26-71]().
* **`OMTensorList`**: Acts as a container for an array of `OMTensor` instances, serving as both the input and output structure for model execution.

Sources: `src/Runtime/jni/src/com/ibm/onnxmlir/OMModel.java` [src/Runtime/jni/src/com/ibm/onnxmlir/OMModel.java:105-184](), `src/Runtime/jni/src/com/ibm/onnxmlir/OMTensor.java` [src/Runtime/jni/src/com/ibm/onnxmlir/OMTensor.java:18-107]()

---

## 3. JNI Wrapper and Native Execution

The native JNI layer [src/Runtime/jni/jniwrapper.c:1-139]() translates between Java objects and the C-neutral runtime types (`OMTensor` and `OMTensorList`) defined in `include/onnx-mlir/Runtime/OMTensor.h` and `include/onnx-mlir/Runtime/OMTensorList.h`.

```mermaid
sequenceDiagram
    participant Java as "OMModel.java"
    participant JNI as "jniwrapper.c"
    participant Native as "run_main_graph"

    Java->>JNI: main_graph_jni(OMTensorList list)
    JNI->>JNI: Unpack Java OMTensorList to C OMTensorList*
    JNI->>Native: run_main_graph(C_OMTensorList*)
    Native--->JNI: Return output C_OMTensorList*
    JNI->>JNI: Wrap C OMTensorList into Java OMTensorList
    JNI--->Java: Return Java OMTensorList
```
*Diagram 2: Execution Data Flow across the JNI boundary during inference.*

The wrapper defines robust error-checking and exception-handling macros (`CHECK_CALL`, `JNI_CALL`, and `LIB_CALL`) to catch pointer allocation failures, bad return codes, or JVM exceptions and safely propagate them back to the Java virtual machine [src/Runtime/jni/jniwrapper.c:39-112]().

Sources: `src/Runtime/jni/jniwrapper.c` [src/Runtime/jni/jniwrapper.c:1-139](), `include/onnx-mlir/Runtime/OMTensor.h` [include/onnx-mlir/Runtime/OMTensor.h:92-124](), `include/onnx-mlir/Runtime/OMTensorList.h` [include/onnx-mlir/Runtime/OMTensorList.h:44-57]()

---

## 4. Logging Infrastructure

Logging in the JNI wrapper is implemented via thread-local routines defined in `jnilog.c` and `jnilog.h`. 

* **Log Levels**: Supports trace, debug, info, warning, error, and fatal severity levels [src/Runtime/jni/jnilog.h:21]().
* **Thread Safety**: Uses either `pthread_key_t` thread-specific data storage or compiler thread-local storage (`__thread` / `__declspec(thread)`) to maintain isolated log states and file pointers per thread [src/Runtime/jni/jnilog.c:37-117]().
* **Formatting**: Provides macro helpers like `LOG_BUF` and `LOG_BUF_ONNX_TYPE` to safely serialize tensor elements (handling truncation and formatting for various ONNX data types) into fixed-size buffers [src/Runtime/jni/jnilog.h:28-114]().

Sources: `src/Runtime/jni/jnilog.c` [src/Runtime/jni/jnilog.c:37-117](), `src/Runtime/jni/jnilog.h` [src/Runtime/jni/jnilog.h:21-114]()

---

## 5. Packaging and Build System (`EmitJNI`)

The build and packaging configuration for the Java runtime is managed by CMake in `src/Runtime/jni/CMakeLists.txt` and `src/Runtime/jni/Jsoniter.cmake`.

* **`javaruntime` Target**: Built using CMake's `add_jar` macro, compiling Java source files (`OMModel.java`, `OMTensor.java`, `OMTensorList.java`, `OMLogger.java`, `OMRunner.java`) and utilizing the Jsoniter library for JSON serialization [src/Runtime/jni/CMakeLists.txt:16-28]().
* **Header Generation**: Uses `GENERATE_NATIVE_HEADERS` (via `jniruntime_header`) to automatically generate JNI C header files from Java class native declarations without deprecated external tools [src/Runtime/jni/CMakeLists.txt:24]().
* **`jniruntime` Library**: Compiled as a static position-independent library (`jniruntime`) containing `jniwrapper.c` and `jnilog.c`, linked against Java include paths [src/Runtime/jni/CMakeLists.txt:47-65]().
* **JAR Integration**: Post-build custom commands copy the resulting `javaruntime.jar` into the designated ONNX-MLIR library path [src/Runtime/jni/CMakeLists.txt:39-44](). When compiling models with `--EmitJNI`, the compiler packages the generated shared libraries alongside the runtime classes into an executable JAR.

Sources: `src/Runtime/jni/CMakeLists.txt` [src/Runtime/jni/CMakeLists.txt:1-67](), `src/Runtime/jni/Jsoniter.cmake` [src/Runtime/jni/Jsoniter.cmake:14-83]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DocumentList.md](docs/DocumentList.md)
- [docs/GroundedLitTests.md](docs/GroundedLitTests.md)
- [docs/InputVerification.md](docs/InputVerification.md)
- [docs/Testing.md](docs/Testing.md)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/backend/input_verification_backend.py](test/backend/input_verification_backend.py)
- [test/mlir/conversion/krnl_to_llvm/symbol_consistency_verification.mlir](test/mlir/conversion/krnl_to_llvm/symbol_consistency_verification.mlir)
- [test/modellib/CMakeLists.txt](test/modellib/CMakeLists.txt)
- [test/numerical/CMakeLists.txt](test/numerical/CMakeLists.txt)
- [utils/GroundLitTest.py](utils/GroundLitTest.py)
- [utils/check-onnx-backend-numerical.sh](utils/check-onnx-backend-numerical.sh)
- [utils/fixLitTest.py](utils/fixLitTest.py)
- [utils/mlir2FileCheck.py](utils/mlir2FileCheck.py)

</details>



ONNX-MLIR employs a comprehensive testing infrastructure that validates compiler correctness across multiple abstraction levels [docs/Testing.md:3-10](). The framework ensures that intermediate representations transform correctly, compiled shared libraries execute with numerical accuracy against ONNX reference models [docs/Testing.md:12-20](), and compiler performance remains stable.

The testing infrastructure is organized into three main pillars:
1. **Backend Tests**: End-to-end inference, dynamic shape, input verification, and Model Zoo validation [docs/Testing.md:12-58]().
2. **MLIR Lit Tests**: FileCheck-based intermediate representation transformation verification using LLVM's `lit` harness [docs/GroundedLitTests.md:1-26]().
3. **Numerical, Unit, and Performance Tests**: C++ regression tests using modellib model generators, unit tests for core types/attributes, and runtime performance benchmarks [test/numerical/CMakeLists.txt:25-40]().

```mermaid
graph TB
    subgraph "Testing Framework Architecture"
        Backend["Backend Tests<br/>test/backend/"]
        Lit["MLIR Lit Tests<br/>test/mlir/"]
        Numerical["Numerical & Unit Tests<br/>test/numerical/, test/unit/"]
        Perf["Performance Benchmarks<br/>test/perf/"]
        
        Backend --> E2E["End-to-End Execution & Verification"]
        Lit --> IR["FileCheck IR Transformations"]
        Numerical --> CppValid["C++ ModelLib & Component Verification"]
        Perf --> Bench["Profiling & Speed Regressions"]
    end
```

**Testing Framework Overview**

Sources: [docs/Testing.md:3-10](), [docs/GroundedLitTests.md:1-26](), [test/numerical/CMakeLists.txt:25-40]()

---

## 9.1. Backend Tests

Backend tests execute complete ONNX models through the full compilation pipeline and compare runtime outputs against ONNX reference implementations [docs/Testing.md:12-20](). Managed primarily via `test/backend/test.py` and `test/backend/inference_backend.py`, these tests cover static shapes, dynamic dimensions via `IMPORTER_FORCE_DYNAMIC` [docs/Testing.md:53-58](), signature generation, input verification [docs/InputVerification.md:1-20](), and ONNX Model Zoo validation.

For detailed documentation on backend testing systems, test configurations, dynamic shape handling, and input verification test cases, see [Backend Tests](#9.1).

Sources: [docs/Testing.md:12-58](), [docs/InputVerification.md:1-20](), [test/backend/input_verification_backend.py:28-108]()

---

## 9.2. MLIR Lit Tests

LLVM `lit` and FileCheck tests validate specific compiler passes, shape inference rules, canonicalization patterns, and lowerings [docs/GroundedLitTests.md:1-26](). Located under `test/mlir/`, these `.mlir` files use `RUN` directives and `CHECK` assertions to verify compiler transformations [test/mlir/conversion/krnl_to_llvm/symbol_consistency_verification.mlir:1-12](). Tooling utilities such as `utils/mlir2FileCheck.py` [utils/mlir2FileCheck.py:11-19](), `utils/fixLitTest.py` [utils/fixLitTest.py:11-13](), and `utils/GroundLitTest.py` [docs/GroundedLitTests.md:40-53]() automate test maintenance and grounding.

For details on MLIR FileCheck tests, pass validation, and test tooling scripts, see [MLIR Lit Tests](#9.2).

Sources: [docs/GroundedLitTests.md:1-53](), [utils/mlir2FileCheck.py:11-19](), [utils/fixLitTest.py:11-13](), [test/mlir/conversion/krnl_to_llvm/symbol_consistency_verification.mlir:1-12]()

---

## 9.3. Numerical, Unit and Performance Tests

To validate individual components and numerical algorithms without relying on the python-based ONNX test suite, ONNX-MLIR provides C++ numerical tests (`test/numerical/`) [test/numerical/CMakeLists.txt:3-40]() built on `ModelLib` model generators [test/modellib/CMakeLists.txt:3-23](), component unit tests (`test/unit/`) [test/CMakeLists.txt:71]() covering structures like `Strides`, `DisposableElementsAttr`, and `Einsum`, and performance benchmarks (`test/perf/`) [test/CMakeLists.txt:73-75]().

For details on C++ numerical regression suites, unit testing modules, and benchmarking tools, see [Numerical, Unit and Performance Tests](#9.3).

Sources: [test/numerical/CMakeLists.txt:3-40](), [test/modellib/CMakeLists.txt:3-23](), [test/CMakeLists.txt:70-75]()

---

# Page: Backend Tests

# Backend Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildbot/LLVM-Watch-Docker-Build.xml](.buildbot/LLVM-Watch-Docker-Build.xml)
- [.buildbot/llvm-watch.html](.buildbot/llvm-watch.html)
- [docs/DebuggingNumericalError.md](docs/DebuggingNumericalError.md)
- [docs/SupportedONNXOps-NNPA.md](docs/SupportedONNXOps-NNPA.md)
- [src/Conversion/ONNXToKrnl/ML/CategoryMapper.cpp](src/Conversion/ONNXToKrnl/ML/CategoryMapper.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Compress.cpp](src/Conversion/ONNXToKrnl/Tensor/Compress.cpp)
- [src/Dialect/ONNX/ONNXOps/ML/CategoryMapper.cpp](src/Dialect/ONNX/ONNXOps/ML/CategoryMapper.cpp)
- [src/Dialect/ONNX/ONNXOps/Math/LRN.cpp](src/Dialect/ONNX/ONNXOps/Math/LRN.cpp)
- [src/Dialect/ONNX/ONNXOps/Sequence/SplitToSequence.cpp](src/Dialect/ONNX/ONNXOps/Sequence/SplitToSequence.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/Gather.cpp](src/Dialect/ONNX/ONNXOps/Tensor/Gather.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/GatherElements.cpp](src/Dialect/ONNX/ONNXOps/Tensor/GatherElements.cpp)
- [src/Dialect/ONNX/ONNXOps/Tensor/GatherND.cpp](src/Dialect/ONNX/ONNXOps/Tensor/GatherND.cpp)
- [test/accelerators/NNPA/backend/CMakeLists.txt](test/accelerators/NNPA/backend/CMakeLists.txt)
- [test/backend-cpp/CMakeLists.txt](test/backend-cpp/CMakeLists.txt)
- [test/backend-cpp/TestCategoryMapper.cpp](test/backend-cpp/TestCategoryMapper.cpp)
- [test/backend/CMakeLists.txt](test/backend/CMakeLists.txt)
- [test/backend/common.py](test/backend/common.py)
- [test/backend/signature_backend.py](test/backend/signature_backend.py)
- [test/backend/test_config.py.in](test/backend/test_config.py.in)
- [test/backend/variables.py](test/backend/variables.py)
- [utils/RunONNXModel.py](utils/RunONNXModel.py)
- [utils/RunONNXModelZoo.py](utils/RunONNXModelZoo.py)
- [utils/check-doc-example.sh](utils/check-doc-example.sh)
- [utils/documentOps.py](utils/documentOps.py)
- [utils/onnx-mlir-print.sh](utils/onnx-mlir-print.sh)

</details>



## Purpose and Scope

Backend tests in ONNX-MLIR are comprehensive end-to-end integration tests designed to verify the correctness of compiled ONNX models. They validate the complete compilation pipeline—from ONNX model import through optimization passes and lowering to executable code—ensuring that compiled binaries produce numerically accurate results across various configurations, including static shapes, dynamic shapes, constant inputs, compiler-as-library integrations, and validation against the official ONNX Model Zoo.

For testing individual compiler passes or dialect transformations in isolation, refer to [MLIR Lit Tests](#9.2) instead.

Sources: [test/backend/CMakeLists.txt:104-204](), [docs/DebuggingNumericalError.md:25-55]()

## Overview of Backend Testing System

The backend testing system combines Python's `unittest` framework (leveraging `onnx.backend.test.BackendTest`) with ONNX-MLIR-specific harness scripts, environment variables, and CMake custom targets.

```mermaid
flowchart TD
    subgraph "Python Test Infrastructure"
        test_py[""test.py""]
        inference_backend[""inference_backend.py""]
        variables[""variables.py""]
        common[""common.py compile_model()""]
    end
    
    subgraph "ONNX Backend Framework"
        onnx_backend[""onnx.backend.test.BackendTest""]
    end
    
    subgraph "Compiler & Runtime"
        onnx_mlir[""onnx-mlir executable""]
        pyruntime[""PyRuntime ExecutionSession""]
    end
    
    onnx_backend --> inference_backend
    test_py --> inference_backend
    inference_backend --> variables
    inference_backend --> common
    common --> onnx_mlir
    onnx_mlir --> pyruntime
```

**Key Components:**
- **`test.py`**: The primary entry point that invokes unit testing routines across node and model test suites [test/backend/CMakeLists.txt:104-152]().
- **`variables.py`**: Parses environment variables (such as `TEST_DYNAMIC`, `TEST_CONSTANT`, `TEST_SIGNATURE`, and `TEST_COMPILERLIB`) into mutable configuration parameters [test/backend/variables.py:37-178]().
- **`common.py`**: Implements shared utility functions like `compile_model()` which prepares ONNX models, constructs command-line arguments for `onnx-mlir`, and invokes the compiler [test/backend/common.py:80-171]().
- **`inference_backend.py`**: Defines custom test classes and test enabling dictionaries (`node_test_to_enable_dict`) [test/backend/common.py:27-41]().

Sources: [test/backend/test.py:1-107](), [test/backend/variables.py:37-178](), [test/backend/common.py:80-171]()

## Types of Backend Tests and CMake Targets

ONNX-MLIR organizes backend tests into several specialized target suites defined in CMake, allowing selective execution of node tests, model tests, dynamic shape tests, and library-API bindings.

| CMake Target | Description | Configuration / Environment |
|--------------|-------------|----------------------------|
| `check-onnx-backend` | Standard static-shape backend tests | Default settings |
| `check-onnx-backend-dynamic` | Dynamic shape inference tests | `TEST_DYNAMIC=true` [test/backend/CMakeLists.txt:113-121]() |
| `check-onnx-backend-constant` | Constant input folding tests | `TEST_CONSTANT=true` [test/backend/CMakeLists.txt:123-131]() |
| `check-onnx-backend-node` | Isolated operator/node test suite | `TEST_TYPE=node` [test/backend/CMakeLists.txt:133-141]() |
| `check-onnx-backend-model` | Complete end-to-end model tests | `TEST_TYPE=model` [test/backend/CMakeLists.txt:143-151]() |
| `check-onnx-backend-signature` | Input/output signature verification tests | `TEST_SIGNATURE=true` [test/backend/CMakeLists.txt:165-173]() |
| `check-onnx-backend-input-verification` | Input tensor shape/type validation checks | `TEST_INPUT_VERIFICATION=true` [test/backend/CMakeLists.txt:187-194]() |
| `check-onnx-backend-compilerlib` | Compiler-as-a-library integration tests | `TEST_COMPILERLIB=true` [test/backend/CMakeLists.txt:196-203]() |

Parallel execution is automatically enabled when `pytest-xdist` is detected in the python environment, utilizing worker pools governed by `NPROC` [test/backend/CMakeLists.txt:74-91].

Sources: [test/backend/CMakeLists.txt:104-203](), [test/backend/variables.py:37-59]()

## Test Execution Flow and Implementation

The end-to-end test execution sequence governs how models are retrieved, compiled, executed, and verified against reference outputs.

```mermaid
flowchart TD
    subgraph "Execution Flow"
        disc[""test.py discovery""]
        prep[""Model serialization (.onnx)""]
        comp[""compile_model() in common.py""]
        exec_lib[""Load shared library (.so)""]
        run_sess[""ExecutionSession run""]
        verify[""Compare against ONNX reference""]
    end
    
    disc --> prep
    prep --> comp
    comp --> exec_lib
    exec_lib --> run_sess
    run_sess --> verify
```

**Detailed Flow Stages:**
1. **Discovery & Configuration**: `test.py` discovers test cases defined in ONNX backend test data and filters them using dictionaries specified in `variables.py` [test/backend/variables.py:37-110]().
2. **Model Serialization**: `compile_model()` saves in-memory ONNX models to disk within isolated model directories (`result_dir/name`) to prevent race conditions during concurrent test runs [test/backend/common.py:80-100]().
3. **Compiler Invocation**: `onnx-mlir` is invoked via `subprocess.run()` with appropriate flags (`--EmitLib`, optimization levels, target architecture `--march`, and feature flags) [test/backend/common.py:114-157]().
4. **Execution & Verification**: The generated shared library (`.so`) is loaded via `PyRuntime` execution sessions, fed test inputs derived from ONNX test fixtures, and verified against reference outputs within specified numerical tolerances [test/backend/common.py:168-171]().

Sources: [test/backend/test.py:1-107](), [test/backend/common.py:80-171]()

## Dynamic Shape and Constant Input Testing

Dynamic shapes and constant inputs are verified by forcing specific tensor dimensions or inputs to unknown (`-1`) or constant values at compile time.

- **Dynamic Shapes**: Controlled by setting `TEST_DYNAMIC=true` and passing `--dimParams` or configuring `IMPORTER_FORCE_DYNAMIC` environment variables [test/backend/variables.py:51](), [test/backend/common.py:51-68](). The mapping dictionary in `inference_backend.py` defines which input indices and dimension axes are treated as dynamic [test/backend/common.py:27-41]().
- **Constant Inputs**: Controlled by `TEST_CONSTANT=true` and `IMPORTER_FORCE_CONSTANT`, which converts selected input tensors into compile-time constants [test/backend/variables.py:52]().
- **Constants-to-File**: Large model constants can be stored out-of-line into separate files using `--constants-to-file=true` to test external data loading mechanisms [test/backend/variables.py:57](), [test/backend/common.py:130-136]().

Sources: [test/backend/variables.py:37-110](), [test/backend/common.py:27-68]()

## Compiler-as-Library and C++ Backend Tests

In addition to Python-based backend tests, ONNX-MLIR includes C++ backend test suites that exercise the compiler-as-library API and custom C++ model builders (such as ` modellib`).

```mermaid
flowchart TD
    subgraph "C++ Model Lib"
        builder[""CategoryMapperLibBuilder""]
        build_api[""build() & compileAndLoad()""]
        run_api[""prepareInputs() & run()""]
        verify_api[""verifyOutputs()""]
    end
    
    builder --> build_api
    build_api --> run_api
    run_api --> verify_api
```

**Implementation Highlights:**
- **`TestCategoryMapper.cpp`**: Tests the `CategoryMapper` operator end-to-end by programmatically constructing models using `onnx_mlir::test::CategoryMapperLibBuilder` [test/backend-cpp/TestCategoryMapper.cpp:20-60]().
- **Compiler Options**: Configures optimization levels programmatically via `setCompilerOption(onnx_mlir::OptionKind::CompilerOptLevel, "3")` before invoking compilation workflows [test/backend-cpp/TestCategoryMapper.cpp:66]().

Sources: [test/backend-cpp/TestCategoryMapper.cpp:1-82](), [src/Conversion/ONNXToKrnl/ML/CategoryMapper.cpp:30-60]()

## Signature, Input Verification, and Model Zoo Validation

Robustness and integration are further verified through signature checks, input verification tests, and external Model Zoo validation scripts.

- **Signature Tests**: Executed via `signature_backend.py`, verifying that compiled shared libraries correctly expose entry points and input/output signatures [test/backend/CMakeLists.txt:165-173]().
- **Input Verification Tests**: Executed via `check-onnx-backend-input-verification`, ensuring runtime guards correctly catch malformed input tensors and shape mismatches [test/backend/CMakeLists.txt:187-194]().
- **Model Zoo Validation**: `utils/RunONNXModelZoo.py` automates downloading, compiling, and running models from the official ONNX Model Zoo (`https://github.com/onnx/models`) in parallel using `joblib`, delegating execution to `utils/RunONNXModel.py` [utils/RunONNXModelZoo.py:33-80]().

Sources: [utils/RunONNXModel.py:38-96](), [utils/RunONNXModelZoo.py:10-80](), [test/backend/CMakeLists.txt:165-194]()

---

# Page: MLIR Lit Tests

# MLIR Lit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DocumentList.md](docs/DocumentList.md)
- [docs/GroundedLitTests.md](docs/GroundedLitTests.md)
- [docs/InputVerification.md](docs/InputVerification.md)
- [docs/Testing.md](docs/Testing.md)
- [src/Conversion/KrnlToAffine/KrnlMatmul.cpp](src/Conversion/KrnlToAffine/KrnlMatmul.cpp)
- [src/Conversion/ONNXToKrnl/ObjectDetection/NonMaxSuppression.cpp](src/Conversion/ONNXToKrnl/ObjectDetection/NonMaxSuppression.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/NonZero.cpp](src/Conversion/ONNXToKrnl/Tensor/NonZero.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/PrintSignature.cpp](src/Conversion/ONNXToKrnl/Tensor/PrintSignature.cpp)
- [test/backend/input_verification_backend.py](test/backend/input_verification_backend.py)
- [test/mlir/CMakeLists.txt](test/mlir/CMakeLists.txt)
- [test/mlir/conversion/krnl_to_llvm/symbol_consistency_verification.mlir](test/mlir/conversion/krnl_to_llvm/symbol_consistency_verification.mlir)
- [test/mlir/conversion/onnx_to_krnl/Math/Elementwise.mlir](test/mlir/conversion/onnx_to_krnl/Math/Elementwise.mlir)
- [test/mlir/conversion/onnx_to_krnl/Math/Elementwise_with_canonicalize.mlir](test/mlir/conversion/onnx_to_krnl/Math/Elementwise_with_canonicalize.mlir)
- [test/mlir/conversion/onnx_to_krnl/Math/Elementwise_with_canonicalize_O3.mlir](test/mlir/conversion/onnx_to_krnl/Math/Elementwise_with_canonicalize_O3.mlir)
- [test/mlir/conversion/onnx_to_krnl/Math/Elementwise_with_parallel_canonicalize_O3.mlir](test/mlir/conversion/onnx_to_krnl/Math/Elementwise_with_parallel_canonicalize_O3.mlir)
- [test/mlir/conversion/onnx_to_krnl/Math/MatMulInteger_with_canonicalize_O3.mlir](test/mlir/conversion/onnx_to_krnl/Math/MatMulInteger_with_canonicalize_O3.mlir)
- [test/mlir/conversion/onnx_to_krnl/Math/Reduction_with_canonicalize.mlir](test/mlir/conversion/onnx_to_krnl/Math/Reduction_with_canonicalize.mlir)
- [test/mlir/conversion/onnx_to_krnl/Math/Softmax_with_canonicalize.mlir](test/mlir/conversion/onnx_to_krnl/Math/Softmax_with_canonicalize.mlir)
- [test/mlir/conversion/onnx_to_krnl/Math/Softmax_with_parallel_canonicalize_O3.mlir](test/mlir/conversion/onnx_to_krnl/Math/Softmax_with_parallel_canonicalize_O3.mlir)
- [test/mlir/conversion/onnx_to_krnl/NN/Pooling.mlir](test/mlir/conversion/onnx_to_krnl/NN/Pooling.mlir)
- [test/mlir/conversion/onnx_to_krnl/Tensor/NonZero.mlir](test/mlir/conversion/onnx_to_krnl/Tensor/NonZero.mlir)
- [test/mlir/driver/check_passthrough_options.mlir](test/mlir/driver/check_passthrough_options.mlir)
- [test/mlir/driver/invalid_output_path.mlir](test/mlir/driver/invalid_output_path.mlir)
- [test/mlir/driver/product.version.mlir](test/mlir/driver/product.version.mlir)
- [test/mlir/driver/run_onnx_lib_static.mlir](test/mlir/driver/run_onnx_lib_static.mlir)
- [test/mlir/driver/unix/check_verbosity.mlir](test/mlir/driver/unix/check_verbosity.mlir)
- [test/mlir/driver/windows/check_verbosity.mlir](test/mlir/driver/windows/check_verbosity.mlir)
- [test/mlir/driver/windows/dllexport.mlir](test/mlir/driver/windows/dllexport.mlir)
- [test/mlir/lit.cfg.py](test/mlir/lit.cfg.py)
- [test/mlir/lit.site.cfg.py.in](test/mlir/lit.site.cfg.py.in)
- [test/mlir/module_op_be/lit.local.cfg](test/mlir/module_op_be/lit.local.cfg)
- [test/mlir/module_op_le/lit.local.cfg](test/mlir/module_op_le/lit.local.cfg)
- [test/mlir/onnx/onnx_location.mlir](test/mlir/onnx/onnx_location.mlir)
- [utils/GroundLitTest.py](utils/GroundLitTest.py)
- [utils/RunONNXLib.cpp](utils/RunONNXLib.cpp)
- [utils/build-run-onnx-lib.sh](utils/build-run-onnx-lib.sh)
- [utils/check-onnx-backend-numerical.sh](utils/check-onnx-backend-numerical.sh)
- [utils/fixLitTest.py](utils/fixLitTest.py)
- [utils/install-onnx-mlir.sh](utils/install-onnx-mlir.sh)
- [utils/mlir2FileCheck.py](utils/mlir2FileCheck.py)

</details>



## Purpose and Scope

This page documents the LLVM `lit` and FileCheck-based regression testing infrastructure used in ONNX-MLIR. These tests validate individual compiler passes, shape inference logic, canonicalization patterns, lowering transformations (from ONNX to Krnl and LLVM), and compiler driver behavior. We cover configuration files, test suite organization, assertion formats, and helper tooling such as `utils/mlir2FileCheck.py` and `utils/fixLitTest.py`.

---

## Lit Infrastructure and Configuration

The ONNX-MLIR regression test suite is driven by the LLVM `lit` testing framework integrated via CMake. The top-level test configuration is defined in `test/mlir/lit.cfg.py`, which sets up test formats, suffixes, tool paths, and environment substitutions [test/mlir/lit.cfg.py:1-84]().

The suite collects test files ending in `.mlir`, `.json`, and `.onnxtext` [test/mlir/lit.cfg.py:23-24](). It utilizes `lit.formats.ShTest()` to execute shell commands specified inside test headers [test/mlir/lit.cfg.py:21](). Tool directories for `onnx-mlir`, `onnx-mlir-opt`, `mlir-opt`, `mlir-translate`, and `binary-decoder` are automatically added as substitutions [test/mlir/lit.cfg.py:61-71]().

```mermaid
title "Lit Test Configuration and Execution Flow"

flowchart TD
    CMake["CMakeLists.txt"] --> SiteCfg["lit.site.cfg.py.in"]
    SiteCfg --> LitCfg["lit.cfg.py"]
    LitCfg --> ShTest["lit.formats.ShTest"]
    ShTest --> Tools["onnx-mlir-opt / FileCheck"]
    Tools --> ExecRoot["test/mlir Executable Root"]
```
Sources: [test/mlir/lit.cfg.py:1-84](), [test/mlir/lit.site.cfg.py.in:1-29](), [test/mlir/CMakeLists.txt:1-71]()

Configuration site parameters are generated dynamically via CMake through `test/mlir/lit.site.cfg.py.in` [test/mlir/lit.site.cfg.py.in:1-29](), and the test suite target `check-onnx-lit` is registered in `test/mlir/CMakeLists.txt` [test/mlir/CMakeLists.txt:61-65]().

Sources: [test/mlir/lit.site.cfg.py.in:1-29](), [test/mlir/CMakeLists.txt:1-71]()

---

## Test File Structure and FileCheck Assertions

Test files consist of MLIR source code annotated with `// RUN:` commands and `// CHECK:` assertions. A typical test runs `onnx-mlir-opt` with specific pass pipelines and checks the resulting IR structure.

For example, tests verifying binary elementwise lowering combine shape inference, conversion, and canonicalization [test/mlir/conversion/onnx_to_krnl/Math/Elementwise_with_canonicalize.mlir:1-34]():

```mlir
// RUN: onnx-mlir-opt --shape-inference --convert-onnx-to-krnl --canonicalize %s -split-input-file | FileCheck %s
```

Files are often partitioned into multiple test cases using `-split-input-file` and `// -----` separators [test/mlir/conversion/onnx_to_krnl/Math/Elementwise_with_canonicalize.mlir:1-36](). Within each function block, `// CHECK-DAG:` and `// CHECK-LABEL:` verify IR correctness [test/mlir/conversion/onnx_to_krnl/Math/Elementwise_with_canonicalize.mlir:12-33]().

Sources: [test/mlir/conversion/onnx_to_krnl/Math/Elementwise_with_canonicalize.mlir:1-36]()

---

## Lit Test Tooling: `mlir2FileCheck.py` and `fixLitTest.py`

Maintaining complex FileCheck patterns manually is error-prone. ONNX-MLIR provides Python utilities to generate and repair test assertions automatically.

### `utils/mlir2FileCheck.py`

The `utils/mlir2FileCheck.py` script translates raw `.mlir` output from standard input into FileCheck format, performing variable renaming and analyzing def-use chains to assign check colors for `CHECK-DAG` grouping [utils/mlir2FileCheck.py:1-93](). 

Key functions include:
- `process_def_use_chains(line)`: Associates colors with lines to determine eligibility for `CHECK-DAG` blocks [utils/mlir2FileCheck.py:63-93]().
- `record_name_def(...)` and `translate_use_name(...)`: Manage variable remapping to generic FileCheck patterns (`[[VAR_:%.+]]`) [utils/mlir2FileCheck.py:122-168]().

```mermaid
title "mlir2FileCheck Translation Pipeline"

flowchart TD
    Stdin["Raw MLIR Stream"] --> DefUse["process_def_use_chains"]
    DefUse --> RecordName["record_name_def"]
    RecordName --> FormatOutput["FileCheck Pattern Output"]
```
Sources: [utils/mlir2FileCheck.py:1-179]()

### `utils/fixLitTest.py`

The `utils/fixLitTest.py` utility repairs or generates assertions for existing lit test files function-by-function [utils/fixLitTest.py:11-54](). It invokes `onnx-mlir-opt` and `mlir2FileCheck.py` internally [utils/fixLitTest.py:139-175]().

Key helper functions:
- `run_onnx_mlir_opt(...)`: Executes optimization and lowering passes on test segments [utils/fixLitTest.py:139-151]().
- `run_mlir2FileCheck(...)`: Invokes the translation script on compiled outputs [utils/fixLitTest.py:153-177]().

Sources: [utils/fixLitTest.py:1-177]()

---

## Grounded Lit Tests

For numeric validation of transformation passes, ONNX-MLIR uses grounded lit tests (`docs/GroundedLitTests.md`) powered by `utils/GroundLitTest.py`. These tests ground MLIR test files against numerical baselines before freezing assertions with `utils/fixLitTest.py` [docs/DocumentList.md:64-70]().

Sources: [docs/DocumentList.md:64-70]()

---

# Page: Numerical, Unit and Performance Tests

# Numerical, Unit and Performance Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/Windows-CI.yml](.azure-pipelines/Windows-CI.yml)
- [docs/Prerequisite.md](docs/Prerequisite.md)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/accelerators/NNPA/numerical/CMakeLists.txt](test/accelerators/NNPA/numerical/CMakeLists.txt)
- [test/modellib/CMakeLists.txt](test/modellib/CMakeLists.txt)
- [test/modellib/CategoryMapperModel.cpp](test/modellib/CategoryMapperModel.cpp)
- [test/modellib/ConvModel.cpp](test/modellib/ConvModel.cpp)
- [test/modellib/GRUModel.cpp](test/modellib/GRUModel.cpp)
- [test/modellib/GemmModel.cpp](test/modellib/GemmModel.cpp)
- [test/modellib/LSTMModel.cpp](test/modellib/LSTMModel.cpp)
- [test/modellib/LeakyReluModel.cpp](test/modellib/LeakyReluModel.cpp)
- [test/modellib/MatMulModel.cpp](test/modellib/MatMulModel.cpp)
- [test/modellib/ModelLib.cpp](test/modellib/ModelLib.cpp)
- [test/modellib/ModelLib.hpp](test/modellib/ModelLib.hpp)
- [test/modellib/RNNModel.cpp](test/modellib/RNNModel.cpp)
- [test/modellib/ScanModel.cpp](test/modellib/ScanModel.cpp)
- [test/numerical/CMakeLists.txt](test/numerical/CMakeLists.txt)
- [test/numerical/Common.hpp](test/numerical/Common.hpp)
- [test/numerical/TestConv.cpp](test/numerical/TestConv.cpp)
- [test/numerical/TestGRU.cpp](test/numerical/TestGRU.cpp)
- [test/numerical/TestGemm.cpp](test/numerical/TestGemm.cpp)
- [test/numerical/TestLSTM.cpp](test/numerical/TestLSTM.cpp)
- [test/numerical/TestLoop.cpp](test/numerical/TestLoop.cpp)
- [test/numerical/TestMatMul2D.cpp](test/numerical/TestMatMul2D.cpp)
- [test/numerical/TestRNN.cpp](test/numerical/TestRNN.cpp)
- [test/numerical/TestScan.cpp](test/numerical/TestScan.cpp)
- [test/perf/CMakeLists.txt](test/perf/CMakeLists.txt)
- [test/perf/PerfConv.cpp](test/perf/PerfConv.cpp)
- [test/perf/PerfGemm.cpp](test/perf/PerfGemm.cpp)
- [test/perf/PerfHelper.cpp](test/perf/PerfHelper.cpp)
- [test/perf/PerfHelper.hpp](test/perf/PerfHelper.hpp)
- [test/perf/PerfRNN.cpp](test/perf/PerfRNN.cpp)
- [utils/build-onnx-mlir.cmd](utils/build-onnx-mlir.cmd)
- [utils/check-onnx-mlir.cmd](utils/check-onnx-mlir.cmd)
- [utils/install-mlir.cmd](utils/install-mlir.cmd)
- [utils/install-protobuf.cmd](utils/install-protobuf.cmd)

</details>



## Purpose and Scope
This section documents the C++ testing infrastructure in ONNX-MLIR that evaluates numerical correctness, isolated unit functionality, and execution performance outside of standard MLIR `lit` filecheck tests or Python backend tests. This infrastructure comprises the `modellib` model generation framework, numerical regression drivers, C++ unit tests for core data structures, and performance benchmarks.

---

## 1. Numerical Testing Framework and Modellib

Numerical tests in ONNX-MLIR validate that compiled models produce results matching reference or naive implementations across a wide combinatorial space of dimensions, data types, layouts, and compiler options. These tests are built programmatically using the `modellib` infrastructure rather than loading static ONNX protobuf files.

### The `ModelLibBuilder` Architecture
The core abstraction for programmatic model generation is `ModelLibBuilder`, defined in `[test/modellib/ModelLib.hpp:90-130]()`. Subclasses implement specific operators (e.g., convolutions, matrix multiplications, LSTMs, GRUs, RNNs, and loops) by programmatically constructing ONNX dialect operations inside an MLIR `ModuleOp`.

The execution lifecycle of a `ModelLibBuilder` instance follows a strict sequence:
1. `build()`: Programmatically creates the ONNX computation graph and `func.func @main_graph` within the `mlir::ModuleOp`.
2. `compileAndLoad()`: Compiles the MLIR module into a shared library via `compileModule()` and initializes an `ExecutionSession` (`[test/modellib/ModelLib.cpp:30-67]()`).
3. `prepareInputs()`: Allocates and populates input `OMTensor` structures (optionally randomized using seeds from `ModelLibBuilder::setRandomNumberGeneratorSeed` or bounded via `getDataRangeFromEnv`).
4. `run()`: Executes the compiled shared library entry point using `ExecutionSession::runDebug()` (`[test/modellib/ModelLib.cpp:122-136]()`).
5. `verifyOutputs()`: Compares output tensors against reference data (e.g., naive CPU implementations) using floating-point tolerance checks (`areCloseFloat`).

```mermaid
graph TD
  A["ModelLibBuilder subclass (e.g. Conv2DLibBuilder)"] -->|"1. build()"| B["mlir::ModuleOp (ONNX Dialect)"]
  B -->|"2. compileAndLoad()"| C["ExecutionSession"]
  D["Environment Variables (TEST_SEED, TEST_DATARANGE)"] -->|"3. prepareInputs()"| E["OMTensorList Inputs"]
  C -->|"4. run()"| F["OMTensorList Outputs"]
  E --> F
  F -->|"5. verifyOutputs()"| G["Naive Reference Implementation Verification"]

  subclass["ModelLibBuilder"]
  module["ModuleOp"]
  exec["ExecutionSession"]
  
  style subclass fill:#fff,stroke:#000,stroke-width:1px
  style module fill:#fff,stroke:#000,stroke-width:1px
  style exec fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `[test/modellib/ModelLib.hpp:90-130]()`, `[test/modellib/ModelLib.cpp:30-136]()`*

### Concrete Numerical Test Drivers
The `test/numerical/` directory contains executables wrapping specific operators:
- **Convolutions (`TestConv.cpp`)**: Tests 2D convolutions with varying strides, dilations, padding types, and dynamic NCHW dimensions (`[test/numerical/TestConv.cpp:31-56]()`).
- **GEMM (`TestGemm.cpp`)**: Evaluates `Gemm` operations across transposed inputs, arbitrary ranks of bias tensor `C`, and alpha/beta scaling factors using RapidCheck property-based testing (`[test/numerical/TestGemm.cpp:58-74]()`).
- **Recurrent Networks (`TestLSTM.cpp`, `TestGRU.cpp`, `TestRNN.cpp`)**: Verifies recurrent cells across forward, reverse, and bidirectional configurations, sequence length/batch size dynamic dimensions, and layout variations (`[test/numerical/TestLSTM.cpp:29-45]()`, `[test/numerical/TestGRU.cpp:29-44]`, `[test/numerical/TestRNN.cpp:29-39]()`).
- **Control Flow (`TestLoop.cpp`, `TestScan.cpp`)**: Tests structured control flow nodes containing nested region blocks and loop-carried dependencies (`[test/numerical/TestLoop.cpp:96-154]()`).

CMake integrates these numerical tests via `add_numerical_test`, which compiles each test as an executable linked against `rapidcheck` and `ModelLib`, registering them with CTest under the `numerical` label (`[test/numerical/CMakeLists.txt:25-40]()`).

*Sources: `[test/modellib/ModelLib.hpp:90-130]()`, `[test/modellib/ModelLib.cpp:30-136]()`, `[test/numerical/TestConv.cpp:31-56]()`, `[test/numerical/TestGemm.cpp:58-74]`, `[test/numerical/TestLSTM.cpp:29-45]()`, `[test/numerical/TestLoop.cpp:96-154]`, `[test/numerical/CMakeLists.txt:25-40]()`*

---

## 2. C++ Unit Tests

The `test/unit/` directory contains isolated unit tests targeting core data structures, attribute managers, and utility classes that do not require full compilation pipeline execution:
- **`BType`**: Validates bit-width and tensor element type mappings between ONNX, MLIR, and runtime representations.
- **`Strides`**: Tests multi-dimensional stride calculations, offset computations, and layout indexing.
- **`DisposableElementsAttr`**: Verifies memory management semantics for large constant tensor attributes, ensuring efficient resource handling and cleanup.
- **`Einsum`**: Tests Einstein summation index parsing, equation validation, and dimension permutation/contraction logic.

*Sources: `[test/CMakeLists.txt:66-71]()`*

---

## 3. Performance Benchmarks

Performance benchmarks residing in `test/perf/` measure the execution throughput and latency of key operators and end-to-end models compiled under various optimization levels (`-O0` through `-O3`).

### Benchmark Architecture
The performance infrastructure utilizes helper utilities to time execution iterations and report metrics:
- `PerfConv.cpp`: Benchmarks 2D convolution execution times across mobile and server configurations.
- `PerfGemm.cpp`: Measures GEMM throughput across large matrix dimensions.
- `PerfRNN.cpp`: Benchmarks recurrent network sequence processing speeds.
- `PerfHelper.hpp` / `PerfHelper.cpp`: Provide common timing routines, input initialization, and iteration wrappers.

```mermaid
graph TD
  A["PerfDriver (e.g. PerfConv.cpp)"] -->|"Initializes"| B["PerfHelper.hpp"]
  B -->|"Allocates"| C["OMTensor Inputs"]
  A -->|"Executes & Times"| D["ExecutionSession::run()"]
  C --> D
  D -->|"Reports Latency/Throughput"| E["Standard Output Metrics"]

  perfConv["PerfConv.cpp"]
  perfHelper["PerfHelper.hpp"]
  execSession["ExecutionSession"]

  style perfConv fill:#fff,stroke:#000,stroke-width:1px
  style perfHelper fill:#fff,stroke:#000,stroke-width:1px
  style execSession fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `[test/CMakeLists.txt:73-75]()`*

---

## Summary of Test Suites and Execution Targets

| Test Category | Directory | CMake Target | Primary Runner / Tool |
| :--- | :--- | :--- | :--- |
| **Numerical Tests** | `test/numerical/` | `check-onnx-numerical` | CTest / Direct Executable (`TestConv`, `TestGemm`, etc.) |
| **Unit Tests** | `test/unit/` | Integrated in unit target | C++ Unit Test Executables |
| **Performance Benchmarks** | `test/perf/` | `LLVM_INCLUDE_BENCHMARKS` | `PerfConv`, `PerfGemm`, `PerfRNN` |

*Sources: `[test/CMakeLists.txt:60-76]()`, `[test/numerical/CMakeLists.txt:6-11]()`*

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CODING_PRACTICE.md](CODING_PRACTICE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MLIR.cmake](MLIR.cmake)
- [README.md](README.md)
- [docs/ConstPropagationPass.md](docs/ConstPropagationPass.md)
- [docs/Workflow.md](docs/Workflow.md)
- [src/Builder/CMakeLists.txt](src/Builder/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Conversion/KrnlToLLVM/CMakeLists.txt](src/Conversion/KrnlToLLVM/CMakeLists.txt)
- [src/Dialect/Krnl/CMakeLists.txt](src/Dialect/Krnl/CMakeLists.txt)
- [src/Interface/CMakeLists.txt](src/Interface/CMakeLists.txt)
- [utils/install-mlir.sh](utils/install-mlir.sh)
- [utils/mlirAffine2cpp.py](utils/mlirAffine2cpp.py)
- [utils/testing/dim_param.py](utils/testing/dim_param.py)

</details>



This development guide provides a high-level overview of practical workflows, build processes, contribution guidelines, debugging tools, and CI/CD infrastructure for developers working on ONNX-MLIR. As a parent page, this document summarizes core concepts and links to dedicated child pages for deep technical details.

## Building ONNX-MLIR

Building ONNX-MLIR requires a two-phase build process: first, building the required LLVM/MLIR infrastructure from a specific pinned commit, and second, configuring and building ONNX-MLIR itself with dependencies like protobuf and `third_party/onnx`. 

Prerequisites include Python >= 3.11, Clang >= 18.1.3, Protobuf >= 33.5, CMake >= 3.26.0, and Make >= 4.3 or Ninja >= 1.10.2 [README.md:51-58] (with Java 21 optional for JNI support). Supported development environments include native setups on Linux, macOS, and Windows, as well as containerized Docker and devcontainer environments.

For step-by-step build instructions, prerequisite setup, MLIR dependency management, standalone builds, and Docker environments, see [Building ONNX-MLIR](#10.1).

```mermaid
graph TB
    subgraph "Code Entity Space"
        CLONE["utils/clone-mlir.sh"]
        INSTALL_MLIR["utils/install-mlir.sh"]
        ROOT_CMAKE["CMakeLists.txt"]
        MLIR_CMAKE["MLIR.cmake"]
        SRC_CMAKE["src/CMakeLists.txt"]
        BIN["onnx-mlir (Executable)"]
    end

    subgraph "Natural Language Space"
        P1["Phase 1: Build LLVM/MLIR"]
        P2["Phase 2: Configure & Build ONNX-MLIR"]
        EXE["Generate Compiler Binary"]
    end

    P1 --> CLONE
    CLONE --> INSTALL_MLIR
    INSTALL_MLIR --> P2
    P2 --> ROOT_CMAKE
    ROOT_CMAKE --> MLIR_CMAKE
    MLIR_CMAKE --> SRC_CMAKE
    SRC_CMAKE --> BIN
    BIN --> EXE
```

Sources: [README.md:48-78](), [CMakeLists.txt:4-16](), [MLIR.cmake:13-41]()

## Adding New Operations

Implementing support for new ONNX operations involves defining the operation using TableGen specifications, implementing shape inference interfaces, writing canonicalization and rewrite patterns, and lowering the high-level constructs down to the Krnl dialect. Supported operation statuses are tracked via documentation generators.

For a comprehensive guide on implementing TableGen definitions, shape inference classes, canonicalization rules, lowering strategies, and documentation generation, see [Adding New Operations](#10.2).

```mermaid
graph LR
    subgraph "Code Entity Space"
        TD["*.td (TableGen Definitions)"]
        TBLGEN["mlir-tblgen"]
        GEN_PY["utils/documentOps.py"]
        SUP_OPS["docs/SupportedONNXOps-cpu.md"]
    end

    subgraph "Natural Language Space"
        DEF["Define Operation Spec"]
        GEN["Generate Code & Headers"]
        DOC["Update Supported Ops"]
    end

    DEF --> TD
    TD --> TBLGEN
    TBLGEN --> GEN
    GEN --> GEN_PY
    GEN_PY --> SUP_OPS
```

Sources: [MLIR.cmake:87-125](), [CONTRIBUTING.md:15-26]()

## Codebase Organization and Build System

The ONNX-MLIR codebase is structured into modular directories under `src/`, covering dialects, conversion passes, optimization transformations, runtime support, and compiler drivers. The build system is driven by CMake and relies heavily on custom macros defined in `MLIR.cmake` for generating TableGen files, custom dialects, and library targets.

For a detailed walkthrough of the directory hierarchy, CMake targets, `MLIR.cmake` helper macros, library versioning, and target bindings, see [Codebase Organization and Build System](#10.3).

```mermaid
graph TB
    subgraph "Code Entity Space"
        ROOT_CM["CMakeLists.txt"]
        MLIR_CM["MLIR.cmake"]
        SRC_CM["src/CMakeLists.txt"]
        BUILDER_DIR["src/Builder/CMakeLists.txt"]
        KRNL_DIR["src/Dialect/Krnl/CMakeLists.txt"]
        OM_BUILDER["OMBuilder (Library Target)"]
        OM_KRNL["OMKrnlOps (Library Target)"]
        OM_EXEC["onnx-mlir (Executable Target)"]
    end

    subgraph "Natural Language Space"
        CFG["Configure Root Project"]
        MACRO["Process MLIR Macros"]
        TARGETS["Build Subdirectories & Libraries"]
        LINK["Link Executable"]
    end

    CFG --> ROOT_CM
    ROOT_CM --> MLIR_CM
    MLIR_CM --> SRC_CM
    SRC_CM --> BUILDER_DIR
    SRC_CM --> KRNL_DIR
    BUILDER_DIR --> OM_BUILDER
    KRNL_DIR --> OM_KRNL
    OM_BUILDER --> OM_EXEC
    OM_KRNL --> OM_EXEC
```

Sources: [CMakeLists.txt:1-173](), [MLIR.cmake:1-141](), [src/CMakeLists.txt:1-39](), [src/Builder/CMakeLists.txt:7-20]()

## Debugging and Diagnostic Tools

Debugging model compilation and execution issues requires specialized tooling. Developers can leverage utilities such as `RunONNXModel.py`, `CheckONNXModel.py`, and pass isolation utilities to debug numerical discrepancies, profile execution via instrumentation, and analyze SIMD vectorization behaviors.

For documentation on numerical debugging, profiling, instrumentation, pass isolation utilities, and location tracking, see [Debugging and Diagnostic Tools](#10.4).

```mermaid
graph TB
    subgraph "Code Entity Space"
        RUN_MODEL["RunONNXModel.py"]
        CHECK_MODEL["CheckONNXModel.py"]
        ISOLATE["IsolatePass Utility"]
        INSTRUMENT["KrnlInstrument.cpp"]
    end

    subgraph "Natural Language Space"
        EXEC["Execute Model & Validate"]
        NUM["Debug Numerical Errors"]
        PASS_DEBUG["Isolate Compiler Passes"]
        PROF["Profile & Instrument Code"]
    end

    EXEC --> RUN_MODEL
    NUM --> CHECK_MODEL
    PASS_DEBUG --> ISOLATE
    PROF --> INSTRUMENT
```

Sources: [src/Conversion/KrnlToLLVM/KrnlInstrument.cpp:1-22](), [src/CMakeLists.txt:41-45]()

## CI/CD Infrastructure

ONNX-MLIR uses automated continuous integration pipelines across multiple platforms—including GitHub Actions, CircleCI, Azure Pipelines, and Jenkins buildbots—to ensure cross-platform correctness, test suite execution, docker image publishing, and LLVM watch automation.

For details on workflow definitions, Jenkins buildbot scripts, caching strategies, docker image publishing, and pipeline configurations, see [CI/CD Infrastructure](#10.5).

```mermaid
graph TB
    subgraph "Code Entity Space"
        CIRCLE_CFG[".circleci/config.yml"]
        AZURE_CFG[".azure-pipelines/Windows-CI.yml"]
        MAC_ACTION[".github/workflows/macos-amd64-build.yml"]
        INSTALL_SH["utils/install-mlir.sh"]
    end

    subgraph "Natural Language Space"
        CI_LINUX["CircleCI Linux Build"]
        CI_WIN["Azure Pipelines Windows CI"]
        CI_MAC["GitHub Actions macOS CI"]
        CACHE["Cache MLIR Artifacts"]
    end

    CI_LINUX --> CIRCLE_CFG
    CI_WIN --> AZURE_CFG
    CI_MAC --> MAC_ACTION
    CIRCLE_CFG --> INSTALL_SH
    AZURE_CFG --> INSTALL_SH
```

Sources: [README.md:9-16](), [.circleci/config.yml:1-78](), [utils/install-mlir.sh:1-3]()

---

# Page: Building ONNX-MLIR

# Building ONNX-MLIR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macos-amd64-build.yml](.github/workflows/macos-amd64-build.yml)
- [.gitignore](.gitignore)
- [docker/Dockerfile.llvm-project](docker/Dockerfile.llvm-project)
- [docker/Dockerfile.onnx-mlir](docker/Dockerfile.onnx-mlir)
- [docker/Dockerfile.onnx-mlir-dev](docker/Dockerfile.onnx-mlir-dev)
- [docs/BuildOnLinuxOSX.md](docs/BuildOnLinuxOSX.md)
- [docs/BuildOnWindows.md](docs/BuildOnWindows.md)
- [docs/BuildStandalone.md](docs/BuildStandalone.md)
- [docs/Docker.md](docs/Docker.md)
- [docs/TestingHighLevel.md](docs/TestingHighLevel.md)
- [docs/devcontainer-example/Dockerfile.llvm-project](docs/devcontainer-example/Dockerfile.llvm-project)
- [docs/devcontainer-example/devcontainer.json](docs/devcontainer-example/devcontainer.json)
- [docs/docker-example/Dockerfile](docs/docker-example/Dockerfile)
- [docs/mnist_example/mnist-simple.png](docs/mnist_example/mnist-simple.png)
- [docs/mnist_example/requirements.txt](docs/mnist_example/requirements.txt)
- [requirements.txt](requirements.txt)
- [src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp](src/Conversion/KrnlToLLVM/ConvertKrnlToLLVM.cpp)
- [src/Runtime/omp/CMakeLists.txt](src/Runtime/omp/CMakeLists.txt)
- [test/backend/conftest.py](test/backend/conftest.py)
- [utils/build-mlir-standalone.sh](utils/build-mlir-standalone.sh)
- [utils/build-mlir.cmd](utils/build-mlir.cmd)
- [utils/build-mlir.sh](utils/build-mlir.sh)
- [utils/check-onnx-numerical.cmd](utils/check-onnx-numerical.cmd)
- [utils/clone-mlir.sh](utils/clone-mlir.sh)
- [utils/install-onnx-mlir-standalone.sh](utils/install-onnx-mlir-standalone.sh)
- [utils/install-onnx.sh](utils/install-onnx.sh)

</details>



This page provides step-by-step instructions for building ONNX-MLIR from source on Linux, macOS, and Windows platforms. It covers prerequisites, the two-phase build process (MLIR followed by ONNX-MLIR), platform-specific considerations, build configuration options, and CI/CD setup.

For information about the codebase organization and CMake structure, see [Codebase Organization and Build System](#10.3). For guidance on using the compiled `onnx-mlir` executable, see [Compiler Driver and Options](#3.2).

## Prerequisites

ONNX-MLIR requires specific software packages to be installed before building, as captured in [requirements.txt:1-6]() and documentation files:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| Python | 3.10+ | Required for ONNX and test execution; managed via `requirements.txt` |
| C++ Compiler | C++17 support | GCC 6.4+, Clang, or MSVC 2019+ |
| Protobuf | 4.21.12 / 33.5 | Required for ONNX model parsing [docs/BuildOnLinuxOSX.md:135-141](), [docker/Dockerfile.llvm-project:111-114]() |
| CMake | 3.13.4+ | Build configuration tool |
| Make or Ninja | 4.2.1 / 1.10.2 | Build system backend (Ninja recommended) |
| Java JDK | 11+ | Optional, required only for `--EmitJNI` option [docs/BuildOnLinuxOSX.md:32]() |

Python package dependencies are listed in [requirements.txt:1-6](), including `lit`, `numpy==2.2.6`, `protobuf`, and `onnx`.

**Important**: ONNX-MLIR depends on a specific commit of the LLVM project. This commit hash is maintained in [utils/clone-mlir.sh:3]() and must match between MLIR and ONNX-MLIR builds. The required commit hash is `43574226b712f94de17f07392a64282ac8ddab23`.

Sources: [docs/BuildOnLinuxOSX.md:1-44](), [docs/BuildOnWindows.md:1-80](), [utils/clone-mlir.sh:1-3](), [requirements.txt:1-6]()

## Build Process Overview

ONNX-MLIR follows a strict two-phase build process. MLIR must be built first as a prerequisite, then ONNX-MLIR is built against that MLIR installation.

```mermaid
graph TB
    subgraph "Phase 1: MLIR Build"
        CLONE["clone-mlir.sh<br/>utils/clone-mlir.sh"]
        MLIR_CMAKE["build-mlir.sh<br/>utils/build-mlir.sh"]
        MLIR_BUILD["CMake Build<br/>llvm-project/build"]
        MLIR_INSTALL["MLIR Install / Build Output<br/>llvm-project/build/lib/cmake/mlir"]
    end
    
    subgraph "Phase 2: ONNX-MLIR Build"
        OM_CMAKE["CMake Configuration<br/>CMakeLists.txt"]
        MLIR_CMAKE_MOD["MLIR Integration<br/>MLIR.cmake"]
        THIRD_PARTY["Third Party Dependencies<br/>third_party/onnx"]
        SRC_BUILD["Source Build<br/>src/CMakeLists.txt"]
        OM_BINARY["Compiler Executable<br/>onnx-mlir"]
    end
    
    CLONE -->|"git checkout 43574226b712f94de17f07392a64282ac8ddab23"| MLIR_CMAKE
    MLIR_CMAKE --> MLIR_BUILD
    MLIR_BUILD --> MLIR_INSTALL
    
    MLIR_INSTALL -->|"DMLIR_DIR"| OM_CMAKE
    OM_CMAKE --> MLIR_CMAKE_MOD
    MLIR_CMAKE_MOD --> THIRD_PARTY
    THIRD_PARTY --> SRC_BUILD
    SRC_BUILD --> OM_BINARY
    
    style MLIR_INSTALL fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OM_BINARY fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The MLIR build produces libraries and tools in `llvm-project/build`, which ONNX-MLIR links against via the `MLIR_DIR` CMake variable pointing to `llvm-project/build/lib/cmake/mlir`.

Sources: [docs/BuildOnLinuxOSX.md:10-38](), [docs/BuildOnWindows.md:48-80](), [utils/clone-mlir.sh:1-3]()

## Phase 1: Building MLIR

### Cloning LLVM Project

The first step is to clone the LLVM project repository and check out the specific commit required by ONNX-MLIR:

```bash
git clone -n https://github.com/llvm/llvm-project.git
cd llvm-project && git checkout 43574226b712f94de17f07392a64282ac8ddab23 && cd ..
```

This exact sequence is defined in [utils/clone-mlir.sh:1-3]().

Sources: [utils/clone-mlir.sh:1-3](), [docs/BuildOnLinuxOSX.md:14-19](), [docs/BuildOnWindows.md:51-56]()

### Configuring MLIR Build

MLIR is configured with specific CMake options to build only the necessary components:

```mermaid
graph LR
    subgraph "MLIR CMake Configuration"
        LLVM_ENABLE_PROJECTS["LLVM_ENABLE_PROJECTS<br/>mlir;clang"]
        LLVM_ENABLE_RUNTIMES["LLVM_ENABLE_RUNTIMES<br/>openmp"]
        LLVM_TARGETS["LLVM_TARGETS_TO_BUILD<br/>host"]
        BUILD_TYPE["CMAKE_BUILD_TYPE<br/>Release"]
        ENABLE_ASSERTIONS["LLVM_ENABLE_ASSERTIONS<br/>ON"]
        ENABLE_RTTI["LLVM_ENABLE_RTTI<br/>ON"]
    end
    
    LLVM_ENABLE_PROJECTS --> BUILD["LLVM/MLIR build targets<br/>utils/build-mlir.sh"]
    LLVM_ENABLE_RUNTIMES --> BUILD
    LLVM_TARGETS --> BUILD
    BUILD_TYPE --> BUILD
    ENABLE_ASSERTIONS --> BUILD
    ENABLE_RTTI --> BUILD
    
    BUILD --> OUTPUT["llvm-project/build/bin<br/>mlir-opt, mlir-tblgen"]
```

Key configuration options specified in [docs/BuildOnLinuxOSX.md:21-33]() and [docs/BuildOnWindows.md:58-75]():
- `LLVM_ENABLE_PROJECTS="mlir;clang"`: Builds MLIR and Clang components.
- `LLVM_ENABLE_RUNTIMES="openmp"`: Builds OpenMP runtime.
- `LLVM_TARGETS_TO_BUILD="host"`: Restricts target generation to host architecture.
- `LLVM_ENABLE_ASSERTIONS=ON`: Enables assertions.
- `LLVM_ENABLE_RTTI=ON`: Required for C++ RTTI support.

On macOS with M-series chips or link errors regarding `___kmpc_atomic...`, include `compiler-rt` in runtimes: `-DLLVM_ENABLE_RUNTIMES="compiler-rt;openmp"` [docs/BuildOnLinuxOSX.md:39-43]().

Sources: [docs/BuildOnLinuxOSX.md:21-44](), [docs/BuildOnWindows.md:58-80]()

## Phase 2: Building ONNX-MLIR

### Cloning ONNX-MLIR

Clone the ONNX-MLIR repository along with its submodules [docs/BuildOnLinuxOSX.md:57](), [.github/workflows/macos-amd64-build.yml:9-11]():

```bash
git clone --recursive https://github.com/onnx/onnx-mlir.git
```

The `--recursive` flag ensures submodules like `third_party/onnx` are checked out.

Sources: [docs/BuildOnLinuxOSX.md:57](), [.github/workflows/macos-amd64-build.yml:9-11]()

### CMake Configuration

```mermaid
graph TB
    subgraph "CMake Input Variables"
        MLIR_DIR["MLIR_DIR<br/>llvm-project/build/lib/cmake/mlir"]
        BUILD_TYPE["CMAKE_BUILD_TYPE<br/>Release or Debug"]
        ACCELERATORS["ONNX_MLIR_ACCELERATORS<br/>e.g. NNPA"]
    end
    
    subgraph "Build System Orchestration"
        CMAKE_ROOT["Root CMakeLists.txt"]
        MLIR_CMAKE["MLIR.cmake"]
        SRC_CMAKE["src/CMakeLists.txt"]
    end
    
    MLIR_DIR --> CMAKE_ROOT
    BUILD_TYPE --> CMAKE_ROOT
    ACCELERATORS --> CMAKE_ROOT
    
    CMAKE_ROOT --> MLIR_CMAKE
    MLIR_CMAKE --> SRC_CMAKE
    SRC_CMAKE --> OM_EXE["Executable Output<br/>onnx-mlir"]
```

The minimum configuration command is:

```bash
cmake -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DMLIR_DIR=/path/to/llvm-project/build/lib/cmake/mlir \
  ..
```

Sources: [docs/BuildOnLinuxOSX.md:62-77](), [docs/BuildOnWindows.md:99-106]()

### Build Options Reference

Key CMake options defined in [CMakeLists.txt]() and build scripts:
- `ONNX_MLIR_BUILD_TESTS`: Builds test suites (`ON` by default).
- `ONNX_MLIR_ENABLE_STABLEHLO`: Enables StableHLO dialect conversion targets.
- `ONNX_MLIR_ENABLE_WERROR`: Treats warnings as errors.
- `ONNX_MLIR_ACCELERATORS`: Configures accelerator support such as `NNPA` [docs/BuildOnLinuxOSX.md:92]().

Sources: [CMakeLists.txt:1-81](), [docs/BuildOnLinuxOSX.md:92-111]()

### MLIR.cmake Integration and Component Build Structure

The `MLIR.cmake` script bridges MLIR modules with ONNX-MLIR targets, providing helper functions like `add_onnx_mlir_dialect`, `add_onnx_mlir_library`, and `add_onnx_mlir_executable`. The source tree in [src/CMakeLists.txt:1-47]() organizes compilation across `Dialect/`, `Conversion/`, `Transform/`, and `Runtime/` directories.

Sources: [src/CMakeLists.txt:1-47]()

## Platform-Specific Instructions

### Linux and macOS

Follow the standard CMake workflow with Ninja as outlined in [docs/BuildOnLinuxOSX.md:56-83](). On macOS Big Sur and later, explicitly supply `-DCMAKE_CXX_COMPILER=/usr/bin/c++` [docs/BuildOnLinuxOSX.md:85]().

Sources: [docs/BuildOnLinuxOSX.md:56-85]()

### Windows

Building on Windows requires Visual Studio 2019+ and building Protobuf statically beforehand [docs/BuildOnWindows.md:5-14]().

```cmd
set protobuf_version=21.12
git clone -b v%protobuf_version% --recursive https://github.com/protocolbuffers/protobuf.git
set root_dir=%cd%
md protobuf_build && cd protobuf_build
cmake %root_dir%\protobuf\cmake -G "Ninja" ^
   -DCMAKE_INSTALL_PREFIX="%root_dir%\protobuf_install" ^
   -DCMAKE_BUILD_TYPE=Release ^
   -Dprotobuf_BUILD_SHARED_LIBS=OFF ^
   -Dprotobuf_BUILD_TESTS=OFF
cmake --build . --config Release --target install
```

Sources: [docs/BuildOnWindows.md:13-36]()

## Special Build Modes

### NNPA Accelerator Build

To enable IBM Telum NNPA accelerator support, pass `-DONNX_MLIR_ACCELERATORS=NNPA` during CMake configuration [docs/BuildOnLinuxOSX.md:92](). Note that Ninja is currently unsupported for NNPA builds due to process limits, so standard `make` should be used [docs/BuildOnLinuxOSX.md:92]().

Sources: [docs/BuildOnLinuxOSX.md:91-110]()

### Docker and Devcontainer Environments

Prebuilt container images (`onnxmlir/onnx-mlir` and `onnxmlir/onnx-mlir-dev`) are available on Docker Hub [docs/Docker.md:10-16]() for running and developing ONNX-MLIR without manual environment setup. The `Dockerfile.onnx-mlir-dev` and `Dockerfile.llvm-project` scripts orchestrate containerized builds [docker/Dockerfile.onnx-mlir-dev:1-143](), [docker/Dockerfile.llvm-project:1-133]().

Sources: [docs/Docker.md:1-114](), [docker/Dockerfile.onnx-mlir-dev:1-143]()

## Verification and Testing

Verify the build by running test targets like `check-onnx-lit` and backend validation tests [docs/BuildOnLinuxOSX.md:80-83](), [.github/workflows/macos-amd64-build.yml:81-84]():

```bash
cmake --build . --target check-onnx-lit
cmake --build . --target check-onnx-backend-numerical
```

Sources: [docs/BuildOnLinuxOSX.md:80-83](), [.github/workflows/macos-amd64-build.yml:81-84]()

---

# Page: Adding New Operations

# Adding New Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/Dialects/onnx.md](docs/Dialects/onnx.md)
- [docs/ImportONNXDefs.md](docs/ImportONNXDefs.md)
- [docs/SupportedONNXOps-cpu.md](docs/SupportedONNXOps-cpu.md)
- [src/Builder/OpBuildTable.inc](src/Builder/OpBuildTable.inc)
- [src/Conversion/ONNXToKrnl/CMakeLists.txt](src/Conversion/ONNXToKrnl/CMakeLists.txt)
- [src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp](src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp)
- [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp](src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp)
- [src/Dialect/ONNX/AdditionalONNXOps.td](src/Dialect/ONNX/AdditionalONNXOps.td)
- [src/Dialect/ONNX/CMakeLists.txt](src/Dialect/ONNX/CMakeLists.txt)
- [src/Dialect/ONNX/ONNXOps.cpp](src/Dialect/ONNX/ONNXOps.cpp)
- [src/Dialect/ONNX/ONNXOps.td.inc](src/Dialect/ONNX/ONNXOps.td.inc)
- [src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp](src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp)
- [src/Dialect/ONNX/ONNXUnsupportedOps.hpp](src/Dialect/ONNX/ONNXUnsupportedOps.hpp)
- [test/backend/inference_backend.py](test/backend/inference_backend.py)
- [test/backend/test.py](test/backend/test.py)
- [test/mlir/onnx/invalid.mlir](test/mlir/onnx/invalid.mlir)
- [test/mlir/onnx/onnx_shape_inference.mlir](test/mlir/onnx/onnx_shape_inference.mlir)
- [utils/gen_onnx_mlir.py](utils/gen_onnx_mlir.py)

</details>



This guide explains the complete process of implementing new ONNX operations in ONNX-MLIR. For information about the overall compilation pipeline and how operations flow through the system, see [Compilation Pipeline](#3). For details about the ONNX dialect structure, see [ONNX Dialect](#2).

The implementation of a new operation involves several stages: operation definition generation, shape inference implementation, optional canonicalization patterns, and lowering to the Krnl dialect. This document walks through each stage with concrete code references and examples.

---

## Operation Implementation Pipeline

The following diagram shows the complete pipeline for implementing a new ONNX operation, from initial definition to executable code:

```mermaid
graph TB
    ONNX_SPEC["ONNX Specification<br/>github.com/onnx/onnx"]
    
    subgraph "Step 1: Version Registration"
        VERSION_DICT["version_dict<br/>utils/gen_onnx_mlir.py:87-239"]
        UPDATE_VERSION["Update operation version<br/>e.g., 'Abs': [13]"]
    end
    
    subgraph "Step 2: Code Generation"
        GEN_SCRIPT["gen_onnx_mlir.py<br/>Python script"]
        MAKE_TARGET["make OMONNXOpsIncTranslation"]
        TD_INC["ONNXOps.td.inc<br/>Generated TableGen"]
        OP_BUILD["OpBuildTable.inc<br/>Version mapping"]
    end
    
    subgraph "Step 3: Shape Inference"
        SHAPE_HELPER_HPP["ONNXMyOpOpShapeHelper<br/>ShapeHelper.hpp"]
        SHAPE_HELPER_CPP["computeShape()<br/>ShapeHelper.cpp"]
        INFER_SHAPES["inferShapes()<br/>ONNXOps.cpp"]
    end
    
    subgraph "Step 4: Canonicalization (Optional)"
        CANON_LIST["OpsWithCanonicalizer<br/>gen_onnx_mlir.py"]
        CANON_TD["Pattern in<br/>Canonicalize.td"]
        CANON_CPP["getCanonicalizationPatterns()<br/>Canonicalize.cpp"]
    end
    
    subgraph "Step 5: Lowering to Krnl"
        CONVERSION_PATTERN["ONNXMyOpOpLowering<br/>ConversionPattern"]
        SCALAR_OP["emitScalarOpFor<br/>template specialization"]
        GENOP_MIX["getGenOpMix<br/>SIMD analysis"]
        POPULATE["populateLowering...Pattern<br/>registration"]
    end
    
    subgraph "Step 6: Testing"
        MLIR_TEST["MLIR Lit Tests<br/>onnx_shape_inference.mlir"]
        BACKEND_TEST["Backend Tests<br/>inference_backend.py"]
        NODE_TEST["node_test_to_enable_dict"]
    end
    
    ONNX_SPEC --> VERSION_DICT
    VERSION_DICT --> UPDATE_VERSION
    UPDATE_VERSION --> GEN_SCRIPT
    GEN_SCRIPT --> MAKE_TARGET
    MAKE_TARGET --> TD_INC
    MAKE_TARGET --> OP_BUILD
    
    TD_INC --> SHAPE_HELPER_HPP
    SHAPE_HELPER_HPP --> SHAPE_HELPER_CPP
    SHAPE_HELPER_CPP --> INFER_SHAPES
    
    INFER_SHAPES --> CANON_LIST
    CANON_LIST --> CANON_TD
    CANON_LIST --> CANON_CPP
    
    CANON_CPP --> CONVERSION_PATTERN
    CONVERSION_PATTERN --> SCALAR_OP
    CONVERSION_PATTERN --> GENOP_MIX
    SCALAR_OP --> POPULATE
    
    POPULATE --> MLIR_TEST
    POPULATE --> BACKEND_TEST
    BACKEND_TEST --> NODE_TEST
```

**Pipeline Overview**: New operations flow through six distinct stages. The operation version is registered in `utils/gen_onnx_mlir.py`, code generation produces TableGen definitions, shape inference computes output dimensions, canonicalization (optional) adds optimizations, lowering converts to Krnl dialect, and testing validates correctness.

Sources: `[utils/gen_onnx_mlir.py:1-239]()`, `[src/Dialect/ONNX/ONNXOps.cpp:1-76]`, `[src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:1-161]()`

---

## Step 1: Updating the Operation Version Dictionary

Before generating code for a new operation, register its version in the `version_dict` dictionary in `utils/gen_onnx_mlir.py`. This dictionary maps operation names to lists of supported opset versions.

```mermaid
graph LR
    subgraph "Version Registration"
        DICT["version_dict<br/>Python Dictionary"]
        ENTRY["'OperationName': [versions]"]
        EXAMPLE1["'Abs': [13]"]
        EXAMPLE2["'Clip': [13, 12, 11, 6]"]
    end
    
    subgraph "Version Handling"
        SINGLE["Single Version<br/>Most operations"]
        MULTI["Multiple Versions<br/>Operation evolved"]
        SUFFIX["Version Suffix<br/>e.g., ClipV11, ClipV13"]
    end
    
    subgraph "Generation Control"
        CHECK["--check-operation-version<br/>Validation flag"]
        LIST["--list-operation-version<br/>Display versions"]
        UPDATE_TAG["==UPDATE_ONNX_VERSION_OPSET==<br/>Search for this tag"]
    end
    
    DICT --> ENTRY
    ENTRY --> EXAMPLE1
    ENTRY --> EXAMPLE2
    
    EXAMPLE1 --> SINGLE
    EXAMPLE2 --> MULTI
    MULTI --> SUFFIX
    
    DICT --> CHECK
    DICT --> LIST
    DICT --> UPDATE_TAG
```

**Version Dictionary Structure**: Each operation name maps to a list of supported opset versions. Single-version operations (like `Abs`) are common. Multi-version operations (like `Clip`) indicate the operation evolved across ONNX versions and may generate multiple variants with version suffixes.

**Adding a New Operation**:

1. Locate `version_dict` in `[utils/gen_onnx_mlir.py:87-239]()`
2. Add an entry in alphabetical order:
   ```python
   "MyNewOp": [13],
   ```
3. For operations with multiple versions, list all supported versions:
   ```python
   "MyNewOp": [13, 11, 6],
   ```
4. Verify the version exists in the installed ONNX package:
   ```bash
   python utils/gen_onnx_mlir.py --check-operation-version
   ```

**Version Requirements**:
- The ONNX package version must match `current_onnx_version` at `[utils/gen_onnx_mlir.py:67-79]()`
- When upgrading ONNX support, search for `==UPDATE_ONNX_VERSION_OPSET==` at `[utils/gen_onnx_mlir.py:67-68]()`
- The script validates that registered versions exist in the ONNX schema at `[utils/gen_onnx_mlir.py:72-79]()`

Sources: `[utils/gen_onnx_mlir.py:67-239]()`

---

## Step 2: Generating Operation Definitions

After registering the operation version, run the generation script to create TableGen operation definitions. The script reads ONNX schemas and generates MLIR operation definitions with type constraints, attributes, and builder methods.

```mermaid
graph TB
    subgraph "Input Sources"
        ONNX_SCHEMA["ONNX OpSchema<br/>from onnx.defs"]
        VERSION_DICT["version_dict<br/>Supported versions"]
    end
    
    subgraph "gen_onnx_mlir.py Processing"
        GEN_OP_DEF["gen_op_def()<br/>Generate operation"]
        GET_OPERANDS["get_operands_or_results()<br/>Build I/O signatures"]
        SHAPE_HELPER["gen_shape_helper_code()<br/>Helper method"]
    end
    
    subgraph "Generated Files"
        ONNX_OPS_TD["ONNXOps.td.inc<br/>TableGen definitions"]
        OP_BUILD_TABLE["OpBuildTable.inc<br/>Version mapping"]
        OP_EXAMPLE["def ONNXMyOpOp:ONNX_Op"]
    end
    
    subgraph "Build Process"
        MAKE_CMD["make OMONNXOpsIncTranslation"]
        TBLGEN["mlir-tblgen<br/>TableGen compiler"]
        CPP_INC["ONNXOps.cpp.inc<br/>C++ implementation"]
    end
    
    ONNX_SCHEMA --> GEN_OP_DEF
    VERSION_DICT --> GEN_OP_DEF
    GEN_OP_DEF --> GET_OPERANDS
    GEN_OP_DEF --> SHAPE_HELPER
    
    GEN_OP_DEF --> ONNX_OPS_TD
    GEN_OP_DEF --> OP_BUILD_TABLE
    ONNX_OPS_TD --> OP_EXAMPLE
    
    MAKE_CMD --> TBLGEN
    ONNX_OPS_TD --> TBLGEN
    TBLGEN --> CPP_INC
```

**Code Generation Flow**: The script parses ONNX schemas, extracts type constraints and attributes, and generates TableGen definitions with operation traits, I/O signatures, and helper methods. The generated `.td.inc` file is then compiled by `mlir-tblgen` to produce C++ code.

**Generation Process**:

1. Run the generation command from the build directory:
   ```bash
   make OMONNXOpsIncTranslation
   ```
   This invokes `[utils/gen_onnx_mlir.py]()` to regenerate `[src/Dialect/ONNX/ONNXOps.td.inc]()`

2. The script generates an operation definition with structure:
   - Operation name: `ONNXMyOpOp:ONNX_Op<"MyOp", [traits]>`
   - Traits: `Pure`, `DeclareOpInterfaceMethods<ShapeInferenceOpInterface>`, `DeclareOpInterfaceMethods<ShapeHelperOpInterface>`
   - Summary and description from ONNX spec
   - Arguments (inputs and attributes)
   - Results (outputs)
   - Static methods in `extraClassDeclaration`
   - Shape helper method in `extraClassDefinition`

**Generated Files**:

After running the generation script, verify these files were updated:
- `[src/Dialect/ONNX/ONNXOps.td.inc:1-46]()` - TableGen operation definitions
- `[src/Builder/OpBuildTable.inc:1-153]()` - Operation version mapping

If the generated definitions require modification, rebuild the entire project:
```bash
make onnx-mlir
```

Sources: `[utils/gen_onnx_mlir.py:1-62]()`, `[src/Dialect/ONNX/ONNXOps.td.inc:1-46]()`, `[src/Builder/OpBuildTable.inc:1-153]()`

---

## Step 3: Implementing Shape Inference

Shape inference computes output tensor shapes based on input shapes and operation attributes. Every operation must implement the `ShapeInferenceOpInterface` and `ShapeHelperOpInterface` declared in its TableGen definition.

```mermaid
graph TB
    subgraph "Shape Inference Interfaces"
        SHAPE_INF_INTERFACE["ShapeInferenceOpInterface<br/>inferShapes()"]
        SHAPE_HELPER_INTERFACE["ShapeHelperOpInterface<br/>getShapeHelper()"]
    end
    
    subgraph "Shape Helper Class Hierarchy"
        BASE_HELPER["ONNXOpShapeHelper<br/>Base class"]
        CUSTOM_HELPER["ONNXMyOpOpShapeHelper<br/>Custom implementation"]
    end
    
    subgraph "Shape Computation"
        COMPUTE_SHAPE["computeShape()<br/>Virtual method"]
        INDEX_EXPR["IndexExpr<br/>Literal or symbolic"]
        SET_OUTPUT["setOutputDims(index, dims)<br/>Store result"]
    end
    
    subgraph "Operation Implementation"
        INFER_SHAPES_IMPL["inferShapes() override<br/>in ONNXOps.cpp"]
        CREATE_HELPER["Create ShapeHelper<br/>with IndexExprScope"]
        COMPUTE["Call computeShape()"]
    end
    
    SHAPE_INF_INTERFACE --> INFER_SHAPES_IMPL
    SHAPE_HELPER_INTERFACE --> CREATE_HELPER
    
    BASE_HELPER --> CUSTOM_HELPER
    CUSTOM_HELPER --> COMPUTE_SHAPE
    COMPUTE_SHAPE --> INDEX_EXPR
    INDEX_EXPR --> SET_OUTPUT
    
    CREATE_HELPER --> CUSTOM_HELPER
    CUSTOM_HELPER --> COMPUTE
```

**Shape Inference Architecture**: Operations implement two interfaces. The `ShapeInferenceOpInterface::inferShapes()` method orchestrates shape computation, while `ShapeHelperOpInterface::getShapeHelper()` provides a helper class. Shape helpers inherit from `ONNXOpShapeHelper` and compute output dimensions using `IndexExpr` for unified handling of static and dynamic shapes.

**Implementation Steps**:

1. **Declare Shape Helper Class** in `[src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp]()`

   Add the class declaration after the base helper classes:
   ```cpp
   struct ONNXMyOpOpShapeHelper : public ONNXOpShapeHelper {
     ONNXMyOpOpShapeHelper(mlir::Operation *op, 
         llvm::ArrayRef<mlir::Value> operands,
         IndexExprBuilder *ieb, IndexExprScope *scope)
         : ONNXOpShapeHelper(op, operands, ieb, scope,
               /*hasShapeInference=*/true, 
               /*hasShapeHelper=*/true) {}
     
     mlir::LogicalResult computeShape() override;
   };
   ```

2. **Implement computeShape()** in `[src/Dialect/ONNX/ONNXOps/ShapeHelper.cpp]()` (or related shape helper file)

   The method computes output dimensions using `IndexExpr`:
   ```cpp
   mlir::LogicalResult ONNXMyOpOpShapeHelper::computeShape() {
     ONNXMyOpOp myOp = llvm::cast<ONNXMyOpOp>(op);
     DimsExpr outputDims;
     // ... computation logic using IndexExpr ...
     setOutputDims(outputDims);
     return mlir::success();
   }
   ```

3. **Implement inferShapes()** in `[src/Dialect/ONNX/ONNXOps.cpp]()` or respective op files. Unimplemented operations fall back to `UNSUPPORTED_OPS` macro `[src/Dialect/ONNX/ONNXOps.cpp:28-36]()`.

**IndexExpr for Shape Computation**:

The `IndexExpr` class provides unified handling of static (literal) and dynamic (symbolic) dimensions:
- `isLiteral()`: Check if value is compile-time constant.
- `getLiteral()`: Get static value.
- `getValue()`: Get MLIR value.

**Common Shape Inference Patterns**:

For element-wise unary operations (same shape as input) or custom operations, reference existing examples in `[test/mlir/onnx/onnx_shape_inference.mlir:1-120]()`.

Sources: `[src/Dialect/ONNX/ONNXOps.cpp:1-76]()`, `[src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp]()`, `[test/mlir/onnx/onnx_shape_inference.mlir:1-120]()`

---

## Step 4: Adding Canonicalization Patterns

Canonicalization optimizes operations through pattern-based rewrites. This step is optional but recommended for operations that can be simplified or fused with other operations.

```mermaid
graph TB
    subgraph "Canonicalization Registration"
        HAS_CANON["hasCanonicalizer = 1<br/>in TableGen definition"]
        INTERFACE["getCanonicalizationPatterns()<br/>Method declaration"]
    end
    
    subgraph "Pattern Definition Methods"
        TABLEGEN_DRR["Declarative Rewrite Rules (DRR)<br/>Canonicalize.td"]
        CPP_PATTERNS["C++ Pattern Classes<br/>Canonicalize.cpp"]
    end
    
    subgraph "Pattern Categories"
        IDENTITY["Identity Removal<br/>f(x) = x"]
        CONSTANT["Constant Folding<br/>Compile-time eval"]
        FUSION["Operation Fusion<br/>Combine ops"]
    end
    
    HAS_CANON --> INTERFACE
    INTERFACE --> TABLEGEN_DRR
    INTERFACE --> CPP_PATTERNS
    
    TABLEGEN_DRR --> IDENTITY
    CPP_PATTERNS --> CONSTANT
    CPP_PATTERNS --> FUSION
```

**Canonicalization Methods**: Patterns are defined using Declarative Rewrite Rules (DRR) in TableGen for simple transformations or C++ pattern classes for complex logic. Both approaches implement the `getCanonicalizationPatterns()` interface method.

**Implementation via TableGen or C++**:
- Set `let hasCanonicalizer = 1;` in the TableGen definition (e.g., `[src/Dialect/ONNX/ONNXOps.td.inc:108]()` for `Add`).
- Implement `getCanonicalizationPatterns` in C++ to match and rewrite operations using `OpRewritePattern`.

Sources: `[src/Dialect/ONNX/ONNXOps.td.inc:106-109]()`, `[src/Dialect/ONNX/ONNXOps.cpp:1-76]()`

---

## Step 5: Implementing Lowering to Krnl

Lowering converts high-level ONNX operations to the Krnl dialect, which provides loop-based abstractions closer to executable code. This is the most complex step, requiring loop generation, memory allocation, and scalar computation implementations.

```mermaid
graph TB
    subgraph "Lowering Pattern Structure"
        PATTERN_CLASS["ONNXMyOpOpLowering<br/>ConversionPattern"]
        MATCH_REWRITE["matchAndRewrite()<br/>Entry point"]
    end
    
    subgraph "Step 1: Memory Allocation"
        ALLOC["MemRefBuilder::alloc()<br/>Allocate output buffer"]
        REUSE["allocOrReuse()<br/>Buffer reuse optimization"]
    end
    
    subgraph "Step 2: Loop Generation"
        DEFINE_LOOPS["defineLoops()<br/>Create loop handles"]
        ITERATE_OP["KrnlIterateOp<br/>Multi-dimensional iteration"]
    end
    
    subgraph "Step 3: Scalar Operation"
        EMIT_SCALAR["emitScalarOpFor<br/>Template function"]
    end
    
    subgraph "Registration"
        POPULATE_FUNC["populateLoweringONNXMyOpPattern()"]
        CMAKE_UPDATE["Update CMakeLists.txt"]
    end
    
    PATTERN_CLASS --> MATCH_REWRITE
    MATCH_REWRITE --> ALLOC
    ALLOC --> REUSE
    REUSE --> DEFINE_LOOPS
    DEFINE_LOOPS --> ITERATE_OP
    ITERATE_OP --> EMIT_SCALAR
    
    PATTERN_CLASS --> POPULATE_FUNC
    POPULATE_FUNC --> CMAKE_UPDATE
```

**Lowering Architecture**: Lowering patterns inherit from `ConversionPattern` and implement `matchAndRewrite()`. The method allocates output memory, generates loops using `KrnlIterateOp`, and emits scalar computations via `emitScalarOpFor<>()` template or explicit builders (`[src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:1-161]()`).

**Lowering Pattern Organization**:
Operations are organized by category under `[src/Conversion/ONNXToKrnl/CMakeLists.txt:1-109]()` (`Math/`, `NN/`, `Tensor/`, `ControlFlow/`, `RNN/`, `Sequence/`).

**Registration Steps**:
1. Implement lowering in `[src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp]()` or a category subdirectory.
2. Register the pattern collection function in `[src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp]()`.
3. Add the source file to `[src/Conversion/ONNXToKrnl/CMakeLists.txt:4-97]()`.

Sources: `[src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:1-161]()`, `[src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:1-108]`, `[src/Conversion/ONNXToKrnl/CMakeLists.txt:4-97]()`

---

## Step 6: Adding Tests

Testing validates that the operation works correctly at multiple levels: MLIR transformations, shape inference, canonicalization, lowering, and numerical accuracy.

```mermaid
graph TB
    subgraph "Test Categories"
        MLIR_LIT["MLIR Lit Tests<br/>FileCheck validation"]
        BACKEND["Backend Tests<br/>Numerical validation"]
    end
    
    subgraph "MLIR Lit Test Files"
        SHAPE_INF_TEST["onnx_shape_inference.mlir<br/>Shape inference validation"]
    end
    
    subgraph "Backend Test Structure"
        TEST_DICT["node_test_to_enable_dict<br/>inference_backend.py"]
        BACKEND_CLASS["InferenceBackend<br/>Compile and execute"]
    end
    
    MLIR_LIT --> SHAPE_INF_TEST
    BACKEND --> TEST_DICT
    TEST_DICT --> BACKEND_CLASS
```

**Testing Architecture**: Two test categories validate operations. MLIR Lit tests use FileCheck to verify IR transformations (e.g., `[test/mlir/onnx/onnx_shape_inference.mlir:1-120]()`). Backend tests compile models with `onnx-mlir` and validate numerical accuracy against ONNX runtime (`[test/backend/inference_backend.py:1-200]()`, `[test/backend/test.py:1-107]()`).

**Adding Backend Tests**:
Update `node_test_to_enable_dict` in `[test/backend/inference_backend.py:34-200]()` with annotations:
```python
# ==ARCH== cpu
# ==OP== MyOp
# ==MIN== 13
"test_myop_cpu": {
    STATIC_SHAPE: {},
    DYNAMIC_SHAPE: {-1: {-1}},
    CONSTANT_INPUT: {-1},
},
```

Sources: `[test/mlir/onnx/onnx_shape_inference.mlir:1-120]`, `[test/backend/test.py:1-108]`, `[test/backend/inference_backend.py:34-200]()`

---

## Summary Checklist

- [ ] Add operation to `version_dict` in `[utils/gen_onnx_mlir.py:87-239]()`
- [ ] Run `make OMONNXOpsIncTranslation` to generate TableGen definitions
- [ ] Implement shape helper and `computeShape()` in shape helper sources
- [ ] Implement lowering pattern under `[src/Conversion/ONNXToKrnl/]` and update `[src/Conversion/ONNXToKrnl/CMakeLists.txt:4-97]()`
- [ ] Add shape inference tests in `[test/mlir/onnx/onnx_shape_inference.mlir]()`
- [ ] Add backend tests in `[test/backend/inference_backend.py]()`

Sources: `[utils/gen_onnx_mlir.py:87-239]`, `[src/Conversion/ONNXToKrnl/CMakeLists.txt:4-97]`, `[test/backend/inference_backend.py:34-200]()`

---

# Page: Codebase Organization and Build System

# Codebase Organization and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [MLIR.cmake](MLIR.cmake)
- [VERSION_NUMBER](VERSION_NUMBER)
- [docs/docker-example/.vscode/c_cpp_properties.json](docs/docker-example/.vscode/c_cpp_properties.json)
- [docs/docker-example/.vscode/launch.json](docs/docker-example/.vscode/launch.json)
- [docs/docker-example/.vscode/settings.json](docs/docker-example/.vscode/settings.json)
- [src/Builder/CMakeLists.txt](src/Builder/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Conversion/KrnlToLLVM/CMakeLists.txt](src/Conversion/KrnlToLLVM/CMakeLists.txt)
- [src/Dialect/Krnl/CMakeLists.txt](src/Dialect/Krnl/CMakeLists.txt)
- [src/Interface/CMakeLists.txt](src/Interface/CMakeLists.txt)
- [src/Version/AddLLVMVersionHeader.cmake](src/Version/AddLLVMVersionHeader.cmake)
- [src/Version/CMakeLists.txt](src/Version/CMakeLists.txt)
- [src/Version/Version.cpp](src/Version/Version.cpp)
- [src/Version/Version.hpp](src/Version/Version.hpp)
- [test/mlir/driver/llvm.ident.mlir](test/mlir/driver/llvm.ident.mlir)
- [test/mlir/driver/version.mlir](test/mlir/driver/version.mlir)

</details>



## Purpose and Scope

This document describes the directory structure, CMake build system architecture, versioning mechanisms, and component organization of the ONNX-MLIR codebase. It explains how source code is organized into functional components, how CMake coordinates multi-dialect compilation, and how TableGen rules automate dialect and pass generation.

For information about building ONNX-MLIR from source, see [Building ONNX-MLIR](#10.1). For guidance on extending the codebase with new operations, see [Adding New Operations](#10.2).

Sources: [CMakeLists.txt:1-173](), [src/CMakeLists.txt:1-47]()

## Root Directory Structure

The ONNX-MLIR repository is structured around core directories containing compiler passes, dialects, runtimes, and support utilities.

```mermaid
graph TB
    subgraph "RepositoryRoot"
        ROOT["/"]
        SRC["src/"]
        INCLUDE["include/"]
        DOCS["docs/"]
        TEST["test/"]
        UTILS["utils/"]
        THIRD["third_party/"]
        CMAKE["CMakeLists.txt"]
    end
    
    ROOT --> SRC
    ROOT --> INCLUDE
    ROOT --> DOCS
    ROOT --> TEST
    ROOT --> UTILS
    ROOT --> THIRD
    ROOT --> CMAKE
    
    subgraph "CodeEntitySpace"
        DIALECT["src/Dialect/"]
        CONVERSION["src/Conversion/"]
        TRANSFORM["src/Transform/"]
        BUILDER["src/Builder/"]
        RUNTIME["src/Runtime/"]
        COMPILER["src/Compiler/"]
        VERSION_MOD["src/Version/"]
    end
    
    SRC --> DIALECT
    SRC --> CONVERSION
    SRC --> TRANSFORM
    SRC --> BUILDER
    SRC --> RUNTIME
    SRC --> COMPILER
    SRC --> VERSION_MOD
```

Sources: [CMakeLists.txt:1-173](), [src/CMakeLists.txt:1-47]()

## CMake Build System Architecture

The build system utilizes a root `CMakeLists.txt` configuration paired with `MLIR.cmake` to manage dependencies on LLVM/MLIR and configure compilation flags, optimization levels, and optional subsystems.

### Root Build Configuration

The root configuration establishes global policies, handles compiler detection, defines standard output directories (`CMAKE_RUNTIME_OUTPUT_DIRECTORY`, `CMAKE_LIBRARY_OUTPUT_DIRECTORY`), and processes user-configurable options [CMakeLists.txt:1-173]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        ROOT_CMAKE["CMakeLists.txt"]
        MLIR_CMAKE["MLIR.cmake"]
        SRC_CMAKE["src/CMakeLists.txt"]
        VERSION_CMAKE["src/Version/CMakeLists.txt"]
    end
    
    subgraph "ConfigurationOptions"
        OPT_TESTS["ONNX_MLIR_BUILD_TESTS"]
        OPT_STABLEHLO["ONNX_MLIR_ENABLE_STABLEHLO"]
        OPT_JAVA["ONNX_MLIR_ENABLE_JAVA"]
        OPT_STANDALONE["ONNX_MLIR_BUILD_STANDALONE"]
    end
    
    ROOT_CMAKE --> MLIR_CMAKE
    ROOT_CMAKE --> SRC_CMAKE
    ROOT_CMAKE --> OPT_TESTS
    ROOT_CMAKE --> OPT_STABLEHLO
    ROOT_CMAKE --> OPT_JAVA
    ROOT_CMAKE --> OPT_STANDALONE
    SRC_CMAKE --> VERSION_CMAKE
```

Sources: [CMakeLists.txt:1-173](), [MLIR.cmake:1-141](), [src/CMakeLists.txt:1-47]()

### MLIR Integration and Standalone Builds

Integration with LLVM and MLIR is handled via `MLIR.cmake`, which invokes `find_package(MLIR REQUIRED CONFIG)` and sets up include directories and TableGen modules [MLIR.cmake:13-41](). In standalone mode (`ONNX_MLIR_BUILD_STANDALONE=ON`), static linking is enforced, dynamic LLVM shared libraries are disallowed, and utility tools like `llc` and `opt` are copied into the binary output folder [CMakeLists.txt:15](), [MLIR.cmake:44-60](), [src/CMakeLists.txt:47-87]().

Sources: [CMakeLists.txt:1-173](), [MLIR.cmake:1-141](), [src/CMakeLists.txt:1-47]()

## Custom CMake Infrastructure and TableGen Generation

ONNX-MLIR defines custom CMake macros in `MLIR.cmake` to streamline dialect creation, interface definitions, and TableGen file processing.

### Dialect Generation Macros

The `add_onnx_mlir_dialect` macro parses dialect TableGen (`.td`) files to generate C++ declarations and definitions for operations, types, attributes, and dialects [MLIR.cmake:131-141]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        TD_INPUT["dialect.td"]
        MACRO["add_onnx_mlir_dialect()"]
        TBLGEN["mlir_tablegen()"]
        GEN_OPS["dialectOps.hpp.inc<br/>dialectOps.cpp.inc"]
        GEN_DIALECT["dialectDialect.hpp.inc<br/>dialectDialect.cpp.inc"]
        GEN_TYPES["dialectTypes.hpp.inc<br/>dialectTypes.cpp.inc"]
        GEN_ATTRS["dialectAttributes.hpp.inc<br/>dialectAttributes.cpp.inc"]
        TARGET["OMdialectIncGen"]
    end
    
    TD_INPUT --> MACRO
    MACRO --> TBLGEN
    TBLGEN --> GEN_OPS
    TBLGEN --> GEN_DIALECT
    TBLGEN --> GEN_TYPES
    TBLGEN --> GEN_ATTRS
    GEN_OPS --> TARGET
    GEN_DIALECT --> TARGET
    GEN_TYPES --> TARGET
    GEN_ATTRS --> TARGET
```

Sources: [MLIR.cmake:131-141]()

## Versioning System

The versioning subsystem combines release numbers, git commit hashes, and LLVM/ONNX versions into compiler-accessible constants via `OMVersion` [src/Version/CMakeLists.txt:1-101]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        VERSION_TXT["VERSION_NUMBER"]
        VCS_SCRIPT["GenerateVersionFromVCS.cmake"]
        VCS_INC["VCSVersion.inc"]
        VERSION_CPP["OMVersion<br/>Version.cpp"]
    end
    
    VERSION_TXT --> VCS_SCRIPT
    VCS_SCRIPT --> VCS_INC
    VCS_INC --> VERSION_CPP
```

The version target reads `VERSION_NUMBER` (e.g., `0.5.1`), extracts git commit identifiers for both ONNX-MLIR and LLVM using `get_short_hash`, and defines `ONNX_MLIR_VERSION`, `ONNX_MLIR_SHA`, and `LLVM_PACKAGE_VERSION` preprocessor symbols [src/Version/CMakeLists.txt:65-101](), [VERSION_NUMBER:1-1]().

Sources: [src/Version/CMakeLists.txt:1-101](), [VERSION_NUMBER:1-1]()

## Source Code Organization

The `src/` directory delegates implementation across well-defined component subdirectories linked by `src/CMakeLists.txt` [src/CMakeLists.txt:20-31]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        SRC_DIR["src/"]
        DIALECT_DIR["src/Dialect/"]
        CONV_DIR["src/Conversion/"]
        TRANS_DIR["src/Transform/"]
        BUILDER_DIR["src/Builder/"]
        RUNTIME_DIR["src/Runtime/"]
        COMPILER_DIR["src/Compiler/"]
        VERSION_DIR["src/Version/"]
        TOOLS_DIR["src/Tools/"]
    end
    
    SRC_DIR --> DIALECT_DIR
    SRC_DIR --> CONV_DIR
    SRC_DIR --> TRANS_DIR
    SRC_DIR --> BUILDER_DIR
    SRC_DIR --> RUNTIME_DIR
    SRC_DIR --> COMPILER_DIR
    SRC_DIR --> VERSION_DIR
    SRC_DIR --> TOOLS_DIR
```

- `src/Dialect/`: Contains custom dialect definitions including `ONNX`, `Krnl`, `ZHigh`, and `ZLow` [src/Dialect/Krnl/CMakeLists.txt:1-35]().
- `src/Conversion/`: Lowering passes converting high-level abstractions down to `Krnl`, `Affine`, and `LLVM` dialects [src/Conversion/KrnlToLLVM/CMakeLists.txt:1-42]().
- `src/Builder/`: Front-end model importing utilities (`FrontendDialectTransformer.cpp`, `ModelInputShaper.cpp`) [src/Builder/CMakeLists.txt:7-20]().
- `src/Interface/`: Operation interfaces like `ShapeInferenceOpInterface` and `HasOnnxSubgraphOpInterface` [src/Interface/CMakeLists.txt:1-63]().

Sources: [src/CMakeLists.txt:1-47](), [src/Builder/CMakeLists.txt:1-25](), [src/Dialect/Krnl/CMakeLists.txt:1-35](), [src/Conversion/KrnlToLLVM/CMakeLists.txt:1-42](), [src/Interface/CMakeLists.txt:1-63]()

---

# Page: Debugging and Diagnostic Tools

# Debugging and Diagnostic Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildbot/LLVM-Watch-Docker-Build.xml](.buildbot/LLVM-Watch-Docker-Build.xml)
- [.buildbot/llvm-watch.html](.buildbot/llvm-watch.html)
- [docs/DebuggingNumericalError.md](docs/DebuggingNumericalError.md)
- [docs/DynamicDimensionAnalysis.md](docs/DynamicDimensionAnalysis.md)
- [docs/Instrumentation.md](docs/Instrumentation.md)
- [include/onnx-mlir/Runtime/OMInstrument.h](include/onnx-mlir/Runtime/OMInstrument.h)
- [src/Dialect/ONNX/ONNXDimAnalysis.cpp](src/Dialect/ONNX/ONNXDimAnalysis.cpp)
- [src/Dialect/ONNX/ONNXDimAnalysis.hpp](src/Dialect/ONNX/ONNXDimAnalysis.hpp)
- [test/mlir/accelerators/nnpa/analysis/dyn-dim-analysis.mlir](test/mlir/accelerators/nnpa/analysis/dyn-dim-analysis.mlir)
- [test/mlir/onnx/onnx_dim_analysis.mlir](test/mlir/onnx/onnx_dim_analysis.mlir)
- [test/modellib/ElementwiseModel.cpp](test/modellib/ElementwiseModel.cpp)
- [test/numerical/TestElementwise.cpp](test/numerical/TestElementwise.cpp)
- [test/numerical/TestLeakyRelu.cpp](test/numerical/TestLeakyRelu.cpp)
- [test/numerical/TestMatMulBroadcast.cpp](test/numerical/TestMatMulBroadcast.cpp)
- [test/perf/PerfElementwise.cpp](test/perf/PerfElementwise.cpp)
- [test/unit/BType/TestBType.cpp](test/unit/BType/TestBType.cpp)
- [test/unit/CMakeLists.txt](test/unit/CMakeLists.txt)
- [test/unit/GemmVersionConv/CMakeLists.txt](test/unit/GemmVersionConv/CMakeLists.txt)
- [test/unit/GemmVersionConv/TestGemmVersionConv.cpp](test/unit/GemmVersionConv/TestGemmVersionConv.cpp)
- [test/unit/TestInstrumentation.cpp](test/unit/TestInstrumentation.cpp)
- [utils/AnalyzeShape.py](utils/AnalyzeShape.py)
- [utils/CheckONNXModel.py](utils/CheckONNXModel.py)
- [utils/IsolatePass.py](utils/IsolatePass.py)
- [utils/RunONNXModel.py](utils/RunONNXModel.py)
- [utils/RunONNXModelZoo.py](utils/RunONNXModelZoo.py)
- [utils/analyze-simd.py](utils/analyze-simd.py)
- [utils/mlir_log_utils.py](utils/mlir_log_utils.py)
- [utils/onnx-mlir-print.sh](utils/onnx-mlir-print.sh)

</details>



This page documents the diagnostic utilities, instrumentation frameworks, numerical error debugging scripts, pass isolation tools, SIMD assembly analysis scripts, and dimension analysis passes provided by ONNX-MLIR. These tools assist developers in tracking down numerical discrepancies, performance bottlenecks, compilation bugs, and memory issues.

Sources: `docs/DebuggingNumericalError.md:1-24`(), `docs/Instrumentation.md:1-14`()

---

## 1. Numerical Verification and Error Detection

When an ONNX-MLIR compiled model produces numerical outputs that diverge from reference training frameworks or runtime engines, `onnx-mlir` provides python-based diagnostic scripts under `utils/` to compare models layer-by-layer and option-by-option.

### `RunONNXModel.py`
`utils/RunONNXModel.py` executes an ONNX model through both ONNX-MLIR (via `PyRuntime.OMExecutionSession`) and a reference backend (such as `onnxruntime` or pre-captured protobuf tensors), comparing intermediate and final values [utils/RunONNXModel.py:38-96](), [docs/DebuggingNumericalError.md:25-31]().

Key command-line options include:
- `--model` / `-m`: Path to the ONNX, MLIR, or ONNXText model file [utils/RunONNXModel.py:134-137]().
- `--compile-args` / `-c`: Arguments passed directly to the `onnx-mlir` compiler driver [utils/RunONNXModel.py:147-152]().
- `--shape-info`: Specifies dynamic dimensions for input tensors (e.g., `0:1x384`) [docs/DebuggingNumericalError.md:86-105]().
- `--verify`: Selects the reference backend (`onnxruntime` or `ref`) [utils/RunONNXModel.py:179-185]().
- `--verify-all-ops`: Validates every intermediate operation's output rather than only the final output tensor [docs/DebuggingNumericalError.md:73-84]().

### `CheckONNXModel.py`
`utils/CheckONNXModel.py` automates regression testing by compiling and executing a model twice under different compiler options (e.g., comparing baseline `-O0` against optimized `-O3` or custom target flags) to verify functional equivalence [utils/CheckONNXModel.py:10-48]().

```mermaid
graph TD
    A["CheckONNXModel.py"] -->|run 1 reference| B["onnx-mlir -O0"]
    A -->|run 2 test| C["onnx-mlir -O3"]
    B --> D["OMExecutionSession"]
    C --> D
    D --> E["Compare Values --verify-every-value"]
    F["RunONNXModel.py"] -->|invokes| G["OMExecutionSession"]
    F -->|verifies against| H["onnxruntime"]
```
*Diagram 1: Model Verification Pipeline bridging test scripts (`CheckONNXModel.py`, `RunONNXModel.py`) to runtime execution (`OMExecutionSession`).*

Sources: `utils/RunONNXModel.py:38-185`(), `utils/CheckONNXModel.py:10-48`(), `docs/DebuggingNumericalError.md:25-85`()

---

## 2. Runtime Instrumentation and Profiling

Instrumentation allows capturing time and memory utilization at specific points in the generated code.

### Compile-Time Options
Instrumentation is enabled via compiler flags that inject profiling calls around specified operations or compilation stages:
- `--instrument-stage=<value>`: Selects the stage to instrument (`Onnx`, `ZHigh`, or `ZLow`) [docs/Instrumentation.md:21-24]().
- `--instrument-ops=<string>`: Specifies operations to target (e.g., `onnx.Conv,onnx.Add` or `onnx.*`) [docs/Instrumentation.md:26-31]().
- `--InstrumentBeforeOp` / `--InstrumentAfterOp`: Inserts measurement hooks before and/or after targeted operations [docs/Instrumentation.md:34-35]().
- `--InstrumentReportTime` / `--InstrumentReportMemory`: Enables time and virtual memory reporting [docs/Instrumentation.md:36-37]().

### Runtime Output and Control
At runtime, the generated binary calls initialization routines defined in `include/onnx-mlir/Runtime/OMInstrument.h` and outputs diagnostic logs [docs/Instrumentation.md:40-55]():
- `==PERF-REPORT==, <op-name>, <node-name>, <before/after>, <elapsed>, <accumulated>` [docs/Instrumentation.md:48-64]()
- `==MEM-REPORT==, <op-name>, <node-name>, <vmem-kb>` [docs/Instrumentation.md:65-69]()

Runtime behavior can be modulated via environment variables:
- `ONNX_MLIR_NO_INSTRUMENT`: Disables all instrumentation output [docs/Instrumentation.md:80]().
- `ONNX_MLIR_NO_INSTRUMENT_TIME`: Suppresses time measurements [docs/Instrumentation.md:81]().
- `ONNX_MLIR_NO_INSTRUMENT_MEMORY`: Suppresses memory measurements [docs/Instrumentation.md:82]().
- `ONNX_MLIR_INSTRUMENT_FILE`: Redirects log output to a specified file path [docs/Instrumentation.md:83]().

Sources: `docs/Instrumentation.md:1-86`(), `include/onnx-mlir/Runtime/OMInstrument.h:1-20`(), `test/unit/TestInstrumentation.cpp:1-45`()

---

## 3. Pass Isolation and IR Inspection

When diagnosing compiler crashes or incorrect transformations across multi-pass optimization pipelines, `onnx-mlir` supports full-pipeline IR dumps via `--mlir-print-after-all`.

### `IsolatePass.py`
`utils/IsolatePass.py` parses compiler log files containing multiple IR dumps and extracts specific pass states [utils/IsolatePass.py:10-13]().

- `scan_listing(filename, print_list_name)`: Scans the log file, splits entries using `extract_ir_pass_name(text)` matching `// -----// IR Dump After(.*?) //----- //`, and indexes them into `pass_listing` and `pass_name_to_id` [utils/IsolatePass.py:104-178]().
- `locate_pass(name, num)`: Retrieves specific pass IDs using regular expression matching over pass names [utils/IsolatePass.py:185-193]().

Sources: `utils/IsolatePass.py:10-89`(), `utils/IsolatePass.py:104-178`()

---

## 4. SIMD and Vectorization Analysis

To evaluate whether compiler lowerings effectively utilize vector hardware, `utils/analyze-simd.py` inspects generated assembly (`.s`) files.

### Architecture Support
`define_arch_op_names(arch)` configures regular expression patterns for vector instructions across target instruction set architectures [utils/analyze-simd.py:77-80]():
- `z` / `z+`: IBM z14/z15/z16 vector facility instructions (`vload`, `vstore`, `vadd`, `vmul`, `vfma`, `vconv`) [utils/analyze-simd.py:80-125]().
- `x86`: x86 SSE/AVX vector instructions (`v?movup[sd]`, `v?addp[sd]`, `v?fmadd`) [utils/analyze-simd.py:126-143]().
- `neon`: ARM NEON vector instructions (`vld1-4`, `vdup`, `vst1-4`) [utils/analyze-simd.py:144-160]().

Sources: `utils/analyze-simd.py:10-57`(), `utils/analyze-simd.py:77-160`()

---

## 5. Dynamic Dimension Analysis

Dimension analysis tracks and correlates dynamic tensor dimensions across ONNX operations, enabling optimizations and proper loop bound calculations.

### `DimAnalysis` Class
Implemented in `src/Dialect/ONNX/ONNXDimAnalysis.cpp` and declared in `src/Dialect/ONNX/ONNXDimAnalysis.hpp`, the `DimAnalysis` class analyzes relationships among dynamic dimensions [src/Dialect/ONNX/ONNXDimAnalysis.cpp:1-13](), [src/Dialect/ONNX/ONNXDimAnalysis.hpp:31-35]().

```mermaid
graph TD
    A["ModuleOp"] -->|passed to constructor| B["DimAnalysis::DimAnalysis"]
    B -->|executes fixed-point iteration| C["analyze()"]
    C -->|expands dimension sets| D["DimAnalysis::DimSetT"]
    C -->|merges overlapping sets| E["DimAnalysis::DimSetMapT"]
    E -->|annotates IR with| F["onnx.DimGroup"]
    G["ONNXOpShapeHelper"] -->|queries shape constraints| B
```
*Diagram 2: Code entity mapping for dynamic dimension analysis workflow.*

#### Key Data Structures and Methods
- `DimT`: A pair representing a tensor `mlir::Value` and dimension axis index (`std::pair<mlir::Value, uint64_t>`) [src/Dialect/ONNX/ONNXDimAnalysis.hpp:34]().
- `DimSetT`: A dense set of `DimT` elements (`llvm::SmallDenseSet<DimT, 4>`) [src/Dialect/ONNX/ONNXDimAnalysis.hpp:36]().
- `DimSetMapT`: Maps set IDs to `DimSetT` groupings [src/Dialect/ONNX/ONNXDimAnalysis.hpp:40]().
- `analyze()`: Implements a fixed-point iteration algorithm consisting of two phases [src/Dialect/ONNX/ONNXDimAnalysis.hpp:151-160]():
  1. *Expand*: Discovers and adds identical dynamic dimensions using operation `ShapeHelper` utilities [src/Dialect/ONNX/ONNXDimAnalysis.hpp:153-156]().
  2. *Merge*: Unifies sets sharing common dimension elements [src/Dialect/ONNX/ONNXDimAnalysis.hpp:157-159]().

Sources: `src/Dialect/ONNX/ONNXDimAnalysis.cpp:1-139`(), `src/Dialect/ONNX/ONNXDimAnalysis.hpp:31-163`(), `test/mlir/onnx/onnx_dim_analysis.mlir:1-39`()

---

# Page: CI/CD Infrastructure

# CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/Windows-CI.yml](.azure-pipelines/Windows-CI.yml)
- [.buildbot/Jenkinsfile](.buildbot/Jenkinsfile)
- [.buildbot/ONNX-MLIR-Pipeline-Docker-Build.xml](.buildbot/ONNX-MLIR-Pipeline-Docker-Build.xml)
- [.buildbot/jenkins-build-llvm-project.py](.buildbot/jenkins-build-llvm-project.py)
- [.buildbot/jenkins-build-onnx-mlir.py](.buildbot/jenkins-build-onnx-mlir.py)
- [.buildbot/jenkins-check-model-zoo.py](.buildbot/jenkins-check-model-zoo.py)
- [.buildbot/jenkins-cleanup-build-states.py](.buildbot/jenkins-cleanup-build-states.py)
- [.buildbot/jenkins-publish-docker-images.py](.buildbot/jenkins-publish-docker-images.py)
- [.buildbot/jenkins-stop-previous-build.py](.buildbot/jenkins-stop-previous-build.py)
- [.buildbot/jenkins-verify-user-image.py](.buildbot/jenkins-verify-user-image.py)
- [.buildbot/jenkins-watch-llvm-project.py](.buildbot/jenkins-watch-llvm-project.py)
- [.buildbot/jenkins_common.py](.buildbot/jenkins_common.py)
- [.github/workflows/macos-amd64-build.yml](.github/workflows/macos-amd64-build.yml)
- [docker/Dockerfile.llvm-project](docker/Dockerfile.llvm-project)
- [docker/Dockerfile.onnx-mlir](docker/Dockerfile.onnx-mlir)
- [docker/Dockerfile.onnx-mlir-dev](docker/Dockerfile.onnx-mlir-dev)
- [docker/onnx-mlir.py](docker/onnx-mlir.py)
- [docs/Prerequisite.md](docs/Prerequisite.md)
- [docs/mnist_example/mnist-simple.png](docs/mnist_example/mnist-simple.png)
- [docs/mnist_example/requirements.txt](docs/mnist_example/requirements.txt)
- [requirements.txt](requirements.txt)
- [src/Runtime/omp/CMakeLists.txt](src/Runtime/omp/CMakeLists.txt)
- [test/numerical/Common.hpp](test/numerical/Common.hpp)
- [test/perf/CMakeLists.txt](test/perf/CMakeLists.txt)
- [test/perf/PerfConv.cpp](test/perf/PerfConv.cpp)
- [test/perf/PerfGemm.cpp](test/perf/PerfGemm.cpp)
- [test/perf/PerfHelper.cpp](test/perf/PerfHelper.cpp)
- [test/perf/PerfHelper.hpp](test/perf/PerfHelper.hpp)
- [test/perf/PerfRNN.cpp](test/perf/PerfRNN.cpp)
- [utils/build-onnx-mlir.cmd](utils/build-onnx-mlir.cmd)
- [utils/check-onnx-mlir.cmd](utils/check-onnx-mlir.cmd)
- [utils/install-mlir.cmd](utils/install-mlir.cmd)
- [utils/install-onnx.sh](utils/install-onnx.sh)
- [utils/install-protobuf.cmd](utils/install-protobuf.cmd)

</details>



## Purpose and Scope
This document details the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for `onnx-mlir`. It covers the Jenkins buildbot automation scripts, containerized Docker image publishing workflows, GitHub Actions workflows for macOS, Azure Pipelines workflows for Windows, and automated upstream LLVM synchronization and testing via the LLVM watch system.

---

## 1. Jenkins Buildbot Infrastructure
The Jenkins infrastructure orchestrates multi-architecture testing (e.g., `amd64`, `s390x`, `ppc64le`) and pull-request validation through a declarative pipeline defined in `[.buildbot/Jenkinsfile]()[.buildbot/Jenkinsfile:24-40]`. 

The pipeline configures build timeouts, execution nodes, and global environment variables pointing to internal scripts [.buildbot/Jenkinsfile:25-30, 110-120]`:
- `JENKINS_BUILD_LLVM_PROJECT`: Executes `[.buildbot/jenkins-build-llvm-project.py]()` to manage LLVM container dependencies.
- `JENKINS_BUILD_ONNX_MLIR`: Executes `[.buildbot/jenkins-build-onnx-mlir.py]()` to compile the compiler and execute test suites.
- `JENKINS_VERIFY_USER_IMAGE`: Executes `[.buildbot/jenkins-verify-user-image.py]()`.
- `JENKINS_CHECK_MODEL_ZOG`: Executes `[.buildbot/jenkins-check-model-zoo.py]()`.

```mermaid
graph TD
    JF[".buildbot/Jenkinsfile"] -->|Calls| JBL["jenkins-build-llvm-project.py"]
    JF -->|Calls| JBO["jenkins-build-onnx-mlir.py"]
    JF -->|Calls| JVI["jenkins-verify-user-image.py"]
    JF -->|Calls| JCM["jenkins-check-model-zoo.py"]
    JBL -->|Builds/Pulls| DLP["docker/Dockerfile.llvm-project"]
    JBO -->|Builds| DOD["docker/Dockerfile.onnx-mlir-dev"]
    JVI -->|Builds| DOM["docker/Dockerfile.onnx-mlir"]
    JCM -->|Runs| ROM["RunONNXModelZoo.py"]

    subgraph "Natural Language Space -> Code Entity Space"
        JF
        JBL
        DLP
    end
```
Sources: `[.buildbot/Jenkinsfile:24-120](), [.buildbot/jenkins-build-llvm-project.py:1-57]()`

---

## 2. Containerized Docker Image Build Pipeline
`onnx-mlir` relies on a multi-stage Docker build pipeline separating LLVM base setup from compiler development and user release packaging.

### LLVM Base Image (`Dockerfile.llvm-project`)
The base image installation is defined in `[docker/Dockerfile.llvm-project]()`. It installs core compilation tools, Bazel `[docker/Dockerfile.llvm-project:83-99]`, Rust/Cargo `[docker/Dockerfile.llvm-project:101-108]`, and Protocol Buffers `[docker/Dockerfile.llvm-project:111-133]`. It compiles the LLVM/MLIR project to serve as a shared static or dynamic dependency layer.

### Development Image (`Dockerfile.onnx-mlir-dev`)
Defined in `[docker/Dockerfile.onnx-mlir-dev()`, this container copies the workspace `[docker/Dockerfile.onnx-mlir-dev:14-15]`, installs Python dependencies for ONNX `[docker/Dockerfile.onnx-mlir-dev:17-27]`, builds `onnx-mlir` in `Debug` mode, runs lit tests (`check-onnx-lit`), unit tests (`check-unittest`), and numerical validation (`check-onnx-backend-numerical`) `[docker/Dockerfile.onnx-mlir-dev:34-80]`. It also exercises the Python inference wrapper `om_pyrt` and `torch_onnxmlir` `[docker/Dockerfile.onnx-mlir-dev:92-116]`.

### Production Release Image (`Dockerfile.onnx-mlir`)
Defined in `[docker/Dockerfile.onnx-mlir]()`, this container uses Red Hat UBI-9 as a base `[docker/Dockerfile.onnx-mlir:1-3]`, builds `onnx-mlir` in `Release` mode with assertions enabled `[docker/Dockerfile.onnx-mlir:40-56]`, runs test suites, strips unnecessary build dependencies, and sets the entry point to the `onnx-mlir` binary `[docker/Dockerfile.onnx-mlir:68-121]`.

```mermaid
graph LR
DLP["Dockerfile.llvm-project"] -->|Base Image| DOD["Dockerfile.onnx-mlir-dev"]
DOD -->|Squashed/Scratch| DOM["Dockerfile.onnx-mlir"]

subgraph "Container Hierarchy"
    DLP
    DOD
    DOM
end
```
Sources: `[docker/Dockerfile.llvm-project:1-133](), [docker/Dockerfile.onnx-mlir-dev:1-143](), [docker/Dockerfile.onnx-mlir:1-122]()`

---

## 3. Cloud CI Workflows (GitHub Actions & Azure Pipelines)
Cross-platform compilation is maintained via GitHub Actions and Azure Pipelines.

### macOS GitHub Actions (`macos-amd64-build.yml`)
The GitHub Action for macOS (`[.github/workflows/macos-amd64-build.yml]()`) runs on `macos-15-intel` `[.github/workflows/macos-amd64-build.yml:7]`. It sets up Python 3.10 `[.github/workflows/macos-amd64-build.yml:13-15]`, installs Homebrew dependencies like Protocol Buffers and pybind11 `[.github/workflows/macos-amd64-build.yml:23]`, uses GitHub Actions caching to restore or build MLIR `[.github/workflows/macos-amd64-build.yml:32-53]`, installs Python requirements `[.github/workflows/macos-amd64-build.yml:59-63]`, and executes doc, unit, and backend numerical validation scripts `[.github/workflows/macos-amd64-build.yml:70-84]`.

### Windows Azure Pipelines (`Windows-CI.yml`)
Windows builds are orchestrated via `[.azure-pipelines/Windows-CI.yml]()`. The pipeline runs on `windows-2019` `[.azure-pipelines/Windows-CI.yml:17]`, installs Ninja via Chocolatey `[.azure-pipelines/Windows-CI.yml:30-38]`, configures MSVC environment variables using `vcvarsall.bat` `[.azure-pipelines/Windows-CI.yml:41]`, and checks for pre-built MLIR pipeline artifacts in Azure DevOps storage before falling back to a clean compilation `[.azure-pipelines/Windows-CI.yml:57-120]`.

```mermaid
graph TD
    GA[".github/workflows/macos-amd64-build.yml"] -->|Clones/Builds| MLIR_MAC["utils/build-mlir.sh"]
    GA -->|Installs| REQ["requirements.txt"]
    GA -->|Runs Tests| TEST_MAC["utils/check-onnx-backend-numerical.sh"]

    AZ[".azure-pipelines/Windows-CI.yml"] -->|Restores/Builds| MLIR_WIN["utils/install-mlir.cmd"]
    AZ -->|Compiles| OM_WIN["utils/build-onnx-mlir.cmd"]
    AZ -->|Validates| CHK_WIN["utils/check-onnx-numerical.cmd"]

    subgraph "Cloud CI Layer"
        GA
        AZ
    end
```
Sources: `[.github/workflows/macos-amd64-build.yml:1-84](), [.azure-pipelines/Windows-CI.yml:1-162]()`

---

## 4. LLVM Watch Automation
The upstream LLVM watch daemon is implemented in `[.buildbot/jenkins-watch-llvm-project.py]()`. It periodically polls the upstream LLVM GitHub repository for new commits, tracks commit histories, maintains state in `llvm-watch-state.json`, and triggers containerized verification builds to ensure `onnx-mlir` remains compatible with the latest MLIR changes.

Key components in `[.buildbot/jenkins-watch-llvm-project.py]()`:
- `get_remote_repo_sha1_history`: Fetches main branch commit metrics `[.buildbot/jenkins-watch-llvm-project.py:151-193]`.
- `INIT_WATCH_STATE`: Dict schema storing build convergence and commit histories `[.buildbot/jenkins-watch-llvm-project.py:91-110]`.

Sources: `[.buildbot/jenkins-watch-llvm-project.py:1-110]()`

---

## 5. Model Zoo Verification Pipeline
Model Zoo validation is managed by `[.buildbot/jenkins-check-model-zoo.py]()`. It extracts Git commit metadata from the active repository workspace `[.buildbot/jenkins-check-model-zoo.py:47-56]` and spawns a Docker container executing `RunONNXModelZoo.py` with multi-processing support (`NPROC`) `[.buildbot/jenkins-check-model-zoo.py:58-98]`. Results and stdout logs are aggregated into an HTML report directory alongside `renderjson.js` `[.buildbot/jenkins-check-model-zoo.py:102-120]`.

Sources: `[.buildbot/jenkins-check-model-zoo.py:1-123]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [CODING_PRACTICE.md](CODING_PRACTICE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/ConstPropagationPass.md](docs/ConstPropagationPass.md)
- [docs/Dialects/krnl.md](docs/Dialects/krnl.md)
- [docs/Dialects/zhigh.md](docs/Dialects/zhigh.md)
- [docs/Dialects/zlow.md](docs/Dialects/zlow.md)
- [docs/Workflow.md](docs/Workflow.md)
- [include/onnx-mlir/Runtime/OMTensor.h](include/onnx-mlir/Runtime/OMTensor.h)
- [include/onnx-mlir/Runtime/OMTensorList.h](include/onnx-mlir/Runtime/OMTensorList.h)
- [include/onnx-mlir/Runtime/OnnxDataType.h](include/onnx-mlir/Runtime/OnnxDataType.h)
- [include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc](include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc)
- [src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp](src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp)
- [src/Dialect/Krnl/DialectBuilder.cpp](src/Dialect/Krnl/DialectBuilder.cpp)
- [src/Dialect/Krnl/DialectBuilder.hpp](src/Dialect/Krnl/DialectBuilder.hpp)
- [src/Dialect/Krnl/Krnl.td](src/Dialect/Krnl/Krnl.td)
- [src/Dialect/Krnl/KrnlHelper.cpp](src/Dialect/Krnl/KrnlHelper.cpp)
- [src/Dialect/Krnl/KrnlHelper.hpp](src/Dialect/Krnl/KrnlHelper.hpp)
- [src/Dialect/Krnl/KrnlOps.cpp](src/Dialect/Krnl/KrnlOps.cpp)
- [src/Dialect/Krnl/KrnlOps.hpp](src/Dialect/Krnl/KrnlOps.hpp)
- [src/Dialect/Mlir/DialectBuilder.cpp](src/Dialect/Mlir/DialectBuilder.cpp)
- [src/Dialect/Mlir/DialectBuilder.hpp](src/Dialect/Mlir/DialectBuilder.hpp)
- [src/Dialect/Mlir/DialectBuilder.hpp.inc](src/Dialect/Mlir/DialectBuilder.hpp.inc)
- [src/Dialect/ONNX/ONNXOps.hpp](src/Dialect/ONNX/ONNXOps.hpp)
- [src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp](src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp)
- [src/Runtime/OMTensor.inc](src/Runtime/OMTensor.inc)
- [src/Runtime/OMTensorList.inc](src/Runtime/OMTensorList.inc)
- [src/Runtime/jni/CMakeLists.txt](src/Runtime/jni/CMakeLists.txt)
- [src/Runtime/jni/Jsoniter.cmake](src/Runtime/jni/Jsoniter.cmake)
- [src/Runtime/jni/jnilog.c](src/Runtime/jni/jnilog.c)
- [src/Runtime/jni/jnilog.h](src/Runtime/jni/jnilog.h)
- [src/Runtime/jni/jniwrapper.c](src/Runtime/jni/jniwrapper.c)
- [test/backend/all_test_names.txt](test/backend/all_test_names.txt)
- [utils/install-mlir.sh](utils/install-mlir.sh)
- [utils/mlirAffine2cpp.py](utils/mlirAffine2cpp.py)
- [utils/pre-onnx-mlir.py](utils/pre-onnx-mlir.py)
- [utils/testing/dim_param.py](utils/testing/dim_param.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used across the `onnx-mlir` repository. It provides technical descriptions, architectural context, and exact code pointers to help developers navigate the compiler pipeline, dialects, runtime structures, and testing utilities.

---

## Core Terms and Definitions

### 1. Canonicalization Pass
A pattern-based optimization phase that simplifies, fuses, and normalizes operations while preserving semantics (e.g., fusing `MatMul` + `Add` into `Gemm`, folding constant subexpressions, and eliminating identity operations).
* **Code Pointers**: `src/Dialect/ONNX/Transforms/`

### 2. Declarative Rule Rewriter (DRR)
An MLIR framework based on TableGen that allows compiler engineers to define transformation and optimization patterns declaratively rather than imperatively in C++.
* **Code Pointers**: `src/Dialect/ONNX/ONNXPatterns.td`

### 3. DisposableElementsAttr
A custom attribute class designed to handle large constant tensor payloads in memory efficiently without triggering heavy duplication during serialization and deserialization.
* **Code Pointers**: `src/Dialect/ONNX/ONNXAttributes.hpp`

### 4. EmissionTargetType
Compiler configuration flags that determine the stage at which the compilation pipeline terminates and what output artifact is emitted (e.g., `--EmitONNXIR`, `--EmitMLIR`, `--EmitLLVMIR`, `--EmitObj`, `--EmitLib`, `--EmitJNI`).
* **Code Pointers**: `README.md` [README.md:100-108]()

### 5. IndexExpr
A unified expression wrapper used throughout the codebase for handling both static and dynamic dimensions, simplifying index arithmetic, and computing loop bounds.
* **Code Pointers**: `src/Dialect/Mlir/IndexExpr.hpp`

### 6. Krnl Dialect (`krnl`)
A lower-level MLIR dialect created by `onnx-mlir` to represent explicit loop nests, memory allocations, prefetching, and kernel invocations (`krnl.define_loops`, `krnl.iterate`, `krnl.call`). It bridges high-level ONNX operations and low-level affine/standard dialects.
* **Code Pointers**: `src/Dialect/Krnl/KrnlOps.cpp` [src/Dialect/Krnl/KrnlOps.cpp:33-42](), `src/Dialect/Krnl/Krnl.td` [src/Dialect/Krnl/Krnl.td:31-45]()

### 7. Lit
The LLVM testing infrastructure (`llvm-lit`) used to execute FileCheck-based test suites verifying shape inference, canonicalization patterns, lowering correctness, and driver behavior.
* **Code Pointers**: `.circleci/config.yml` [__file__:39-61]()

### 8. NNPA (Neural Network Processing Accelerator)
The hardware accelerator integrated into IBM z16 and Telum processors. `onnx-mlir` supports target-specific lowering to exploit NNPA instructions via specialized dialects.
* **Code Pointers**: `README.md` [README.md:25](), `docs/SupportedONNXOps-NNPA.md`

### 9. OMTensor
The core C/C++ neutral runtime data structure representing multi-dimensional arrays, holding pointers to allocated and aligned data buffers, shapes, strides, rank, and data types.
* **Code Pointers**: `src/Runtime/OMTensor.inc` [src/Runtime/OMTensor.inc:72-141](), `include/onnx-mlir/Runtime/OMTensor.h`

### 10. ONNX Dialect (`onnx`)
The primary high-level intermediate representation dialect containing over 400 operations mirroring the ONNX standard specification.
* **Code Pointers**: `src/Dialect/ONNX/ONNXOps.hpp` [src/Dialect/ONNX/ONNXOps.hpp:1-36](), `src/Dialect/ONNX/ONNXDialect.hpp`

### 11. OpSet
The version specification level of the ONNX standard supported by the compiler release.
* **Code Pointers**: `src/Dialect/ONNX/ONNXOps.hpp` [src/Dialect/ONNX/ONNXOps.hpp:28-32]()

### 12. ShapeHelper / ONNXOpShapeHelper
A hierarchy of C++ helper classes responsible for dynamic shape propagation, dimension analysis, and computing tensor output shapes for ONNX operations prior to code generation.
* **Code Pointers**: `src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp`

### 13. Stickification (Stick / Unstick)
A specialized hardware data layout transformation required by IBM's NNPA accelerator (`zdnn`), where standard row-major multi-dimensional tensors are re-ordered ("stuck") into blocked physical layouts for high-performance matrix operations.
* **Code Pointers**: `docs/Dialects/zhigh.md`, `docs/Dialects/zlow.md`

### 14. ZHigh and ZLow Dialects
IBM Telum accelerator-specific MLIR dialects. `ZHigh` represents high-level NNPA operations operating on `ZTensor` types, while `ZLow` models low-level runtime kernel interfaces and hardware primitives.
* **Code Pointers**: `docs/Dialects/zhigh.md`, `docs/Dialects/zlow.md`

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Concepts to Compiler Code Entities
```mermaid
graph TD
    subgraph NaturalSpace["Natural Language Space"]
        ONNXModel["ONNX Model / Protobuf"]
        LoopDialect["Krnl Loop Nest Dialect"]
        RuntimeTensor["Runtime Tensor Container"]
    end

    subgraph CodeSpace["Code Entity Space"]
        FrontendTransformer["src/Conversion/FrontendDialectTransformer.cpp"]
        KrnlOpsDef["src/Dialect/Krnl/KrnlOps.cpp"]
        OMTensorStruct["struct OMTensor in src/Runtime/OMTensor.inc"]
    end

    ONNXModel --> FrontendTransformer
    LoopDialect --> KrnlOpsDef
    RuntimeTensor --> OMTensorStruct
```
*Sources: `src/Conversion/FrontendDialectTransformer.cpp`, `src/Dialect/Krnl/KrnlOps.cpp`, `src/Runtime/OMTensor.inc` [src/Runtime/OMTensor.inc:72-141]()*

### Diagram 2: Accelerator Concepts to Dialects and Runtime
```mermaid
graph TD
    subgraph AcceleratorDomain["Accelerator Concepts"]
        NNPAHardware["IBM Telum NNPA Hardware"]
        LayoutTransform["Stickification / Layout Padding"]
    end

    subgraph DialectAndRuntimeSpace["Code Implementation Space"]
        ZHighDialect["docs/Dialects/zhigh.md (ZHigh Dialect)"]
        ZLowDialect["docs/Dialects/zlow.md (ZLow Dialect)"]
        ZDNNRuntime["src/Runtime/jni/jniwrapper.c"]
    end

    NNPAHardware --> ZHighDialect
    LayoutTransform --> ZLowDialect
    ZLowDialect --> ZDNNRuntime
```
*Sources: `docs/Dialects/zhigh.md`, `docs/Dialects/zlow.md`, `src/Runtime/jni/jniwrapper.c` [src/Runtime/jni/jniwrapper.c:1-34]*