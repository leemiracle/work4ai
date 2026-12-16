<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · page 9 ONNX Export · fetched 2026-11-19 -->

# ONNX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/inductor/test_analysis.py](test/inductor/test_analysis.py)
- [test/inductor/test_aoti_torchbind_constants.py](test/inductor/test_aoti_torchbind_constants.py)
- [test/inductor/test_fusion_regions.py](test/inductor/test_fusion_regions.py)
- [test/test_flop_counter.py](test/test_flop_counter.py)
- [torch/_inductor/analysis/device_info.py](torch/_inductor/analysis/device_info.py)
- [torch/_inductor/analysis/profile_analysis.py](torch/_inductor/analysis/profile_analysis.py)
- [torch/_inductor/compile_worker/__main__.py](torch/_inductor/compile_worker/__main__.py)
- [torch/_inductor/compile_worker/timer.py](torch/_inductor/compile_worker/timer.py)
- [torch/_inductor/fx_passes/profile_guided_estimation.py](torch/_inductor/fx_passes/profile_guided_estimation.py)
- [torch/_inductor/runtime/caching/interfaces.py](torch/_inductor/runtime/caching/interfaces.py)
- [torch/csrc/autograd/autograd.h](torch/csrc/autograd/autograd.h)
- [torch/csrc/inductor/aoti_torch/oss_proxy_executor.h](torch/csrc/inductor/aoti_torch/oss_proxy_executor.h)
- [torch/csrc/inductor/aoti_torch/proxy_executor.h](torch/csrc/inductor/aoti_torch/proxy_executor.h)
- [torch/csrc/jit/mobile/flatbuffer_loader.cpp](torch/csrc/jit/mobile/flatbuffer_loader.cpp)
- [torch/csrc/jit/passes/onnx/constant_fold.cpp](torch/csrc/jit/passes/onnx/constant_fold.cpp)
- [torch/nativert/kernels/KernelHandlerRegistry.cpp](torch/nativert/kernels/KernelHandlerRegistry.cpp)
- [torch/onnx/_internal/torchscript_exporter/README.md](torch/onnx/_internal/torchscript_exporter/README.md)
- [torch/utils/_runtime_estimation.py](torch/utils/_runtime_estimation.py)
- [torch/utils/flop_counter.py](torch/utils/flop_counter.py)

</details>



PyTorch provides capabilities to export models to the Open Neural Network Exchange (ONNX) format, enabling interoperability with various inference engines and hardware accelerators. The ecosystem currently supports two primary export paths: the legacy **TorchScript-based exporter** and the modern **`torch.export`-based exporter**.

## Overview of Exporter Architectures

The ONNX export infrastructure has evolved from a tracing/scripting approach to a graph-capture approach based on PyTorch 2.0 technologies.

| Feature | TorchScript Exporter (Legacy) | `torch.export` Exporter (Modern) |
| :--- | :--- | :--- |
| **Core Technology** | TorchScript (JIT) | `torch.export` / TorchDynamo |
| **Graph Capture** | Tracing or Scripting | FX Graph (`ExportedProgram`) |
| **Operator Mapping** | `symbolic_opset*.py` | `torchlib` / `onnxscript` |
| **Decompositions** | Limited / Manual | High (via Core ATen Ops) |
| **Entry Point** | `torch.onnx.export(..., dynamo=False)` | `torch.onnx.export(..., dynamo=True)` |

### High-Level Export Flow
The following diagram illustrates how PyTorch entities are transformed into ONNX IR across the different pipelines.

```mermaid
graph TD
    subgraph "PyTorch Model Space"
        M["nn.Module"] -- "torch.export.export()" --> EP["ExportedProgram"]
        M["nn.Module"] -- "torch.jit.trace/script" --> TS_IR["TorchScript IR"]
    end

    subgraph "Modern Pipeline (torch.export)"
        EP -- "Step 1: Capture" --> FX_ATEN["FX Graph (ATen)"]
        FX_ATEN -- "Step 2: Decompose" --> FX_CORE["FX Graph (Core ATen)"]
        FX_CORE -- "Step 3: Lowering" --> ONNX_IR["ONNX IR (onnxscript)"]
    end

    subgraph "Legacy Pipeline (TorchScript)"
        TS_IR -- "Symbolic Dispatch" --> S_OP["symbolic_opset*.py"]
        S_OP -- "C++ Protobuf Gen" --> ONNX_PROTO["ONNX Protobuf"]
    end

    ONNX_IR --> OP["OnnxProgram"]
    ONNX_PROTO --> OM["ONNX Model"]
```
Sources: [test/export/test_export.py:57]()

---

## TorchScript ONNX Exporter (Legacy)

The legacy exporter operates by either tracing a sample execution or compiling the model into TorchScript IR. It relies on a large collection of symbolic functions that manually map PyTorch operators to ONNX operators.

- **Symbolic Registry:** Operators are mapped via version-specific files such as `symbolic_opset10.py` through `symbolic_opset20.py`.
- **Symbolic Helper:** A utility library `symbolic_helper.py` provides functions for manipulating TorchScript nodes and types during the conversion process.
- **Operator Dispatch:** The C++ backend dispatches PyTorch ops to these Python symbolic functions to construct the ONNX graph.

For details, see [TorchScript ONNX Exporter](#9.1).

Sources: [torch/_jit_internal.py:1-41]()

---

## torch.export-based ONNX Exporter (Modern)

The modern exporter (often referred to as the Dynamo-based or FX exporter) is built on top of the PyTorch 2.0 compilation stack. It uses `torch.export` to produce a stable FX graph which is then lowered to ONNX using `onnxscript`.

### The Three-Step Pipeline
The conversion process is explicitly divided into stages:
1. **Graph Capture:** Capturing the model using `torch.export.export` to produce an `ExportedProgram`. This involves `FakeTensorMode` for shape and metadata propagation.
2. **Decomposition:** Transforming complex ATen operators into simpler Core ATen operators via FX passes to ensure compatibility with ONNX schemas.
3. **ONNX Conversion:** Mapping the simplified FX graph to ONNX IR nodes using `torchlib` and `onnxscript`.

### Core Components
- **ATen Decompositions**: Many operators are decomposed into simpler primitives defined in internal decomposition tables.
- **Operator Mapping**: Maps ATen operators (e.g., `aten.add`, `aten.relu`) to ONNX equivalents.
- **Symbolic Shapes**: The exporter leverages the `ShapeEnv` and `SymInt` infrastructure to handle dynamic dimensions during the export process.

For details, see [torch.export-based ONNX Exporter](#9.2).

Sources: [test/export/test_export.py:57](), [torch/_utils.py:1-25]()

---

## Verification and Testing Infrastructure

To ensure correctness, the ONNX exporter includes a verification suite that compares execution results between PyTorch and target inference runtimes.

### Key Verification Tools
- **OpInfo Integration**: Systematic testing of operators using the `OpInfo` framework. This drives systematic coverage across different dtypes and devices.
- **Fake Device Simulation**: Testing export logic for different devices (like CUDA) on CPU-only machines using `FakeTensorMode`.
- **Reference Implementations**: Using Python-based reference implementations to validate the behavior of ATen operators before they are lowered to ONNX.

### Verification Flow Logic
The following diagram maps the verification process to the code entities involved in the export testing suite.

```mermaid
graph LR
    subgraph "Verification Process"
        PT["torch.nn.Module"] -- "torch.export.export" --> EP["ExportedProgram"]
        EP -- "ONNX Converter" --> ONNX["ONNX Model"]
        
        INPUTS["Sample Inputs"] -- "Module(*args)" --> OUT_PT["PyTorch Tensor"]
        INPUTS -- "InferenceEngine.run()" --> OUT_ONNX["ONNX Output"]
        
        OUT_PT -- "TestCase.assertEqual" --> V_INFO["Verification Results"]
        OUT_ONNX -- "TestCase.assertEqual" --> V_INFO
    end

    subgraph "Code Entities"
        V_INFO -- "OpInfo" --> DB["torch.testing._internal.common_utils"]
        EP -- "Metadata" --> META["FakeTensorMode"]
        PT -- "Reference" --> REFS["torch._utils"]
    end
```

Sources: [test/test_serialization.py:40-68](), [torch/_utils.py:1-30]()

---

