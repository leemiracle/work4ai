<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · page 4 Frontend Systems · fetched 2026-11-19 -->

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/frontend/__init__.py](python/tvm/relax/frontend/__init__.py)
- [python/tvm/relax/frontend/common.py](python/tvm/relax/frontend/common.py)
- [python/tvm/relax/frontend/nn/_tensor_op.py](python/tvm/relax/frontend/nn/_tensor_op.py)
- [python/tvm/relax/frontend/torch/dynamo.py](python/tvm/relax/frontend/torch/dynamo.py)
- [python/tvm/topi/nn/pad.py](python/tvm/topi/nn/pad.py)
- [python/tvm/topi/utils.py](python/tvm/topi/utils.py)
- [tests/python/relax/test_frontend_common.py](tests/python/relax/test_frontend_common.py)
- [tests/python/relax/test_frontend_dynamo.py](tests/python/relax/test_frontend_dynamo.py)
- [tests/python/relax/test_frontend_nn_tensor.py](tests/python/relax/test_frontend_nn_tensor.py)
- [tests/python/relax/test_vm_builtin.py](tests/python/relax/test_vm_builtin.py)

</details>



This page provides a high-level overview of TVM's frontend systems responsible for importing models from various deep learning frameworks into TVM's intermediate representations, primarily Relax IR. Frontends are the initial stage of the TVM compilation pipeline, translating framework-specific model formats and operators into TVM's IR form for subsequent optimization and code generation.

## Overview

Frontend systems bridge external machine learning frameworks such as PyTorch, ONNX, TensorFlow, TFLite, and native Python definitions with TVM's internal IR. They parse model definitions, extract and convert parameters, and map framework-specific operators to TVM operators, enabling a unified compilation and optimization flow within TVM.

The frontends aim to support rich model constructs, dynamic shapes, control flow, and symbolic dimension handling, ensuring faithful model representation in Relax IR.

### Diagram: High-Level Frontend Flow Linking External Models to Relax IR

```mermaid
flowchart TB
    subgraph "ExternalFrameworks"
        "PyTorchModel"["PyTorch Model"]
        "ONNXModel"["ONNX Model"]
        "TFLiteModel"["TFLite Model"]
        "StableHLOModel"["StableHLO Model"]
    end

    subgraph "FrontendEntryPoints"
        "from_fx"["from_fx()"]
        "from_exported_program"["from_exported_program()"]
        "relax_dynamo"["relax_dynamo()"]
        "from_onnx"["from_onnx()"]
        "from_tflite"["from_tflite()"]
        "nn_Module"["nn.Module Frontend"]
    end

    subgraph "IR"
        "RelaxIR"["Relax Intermediate Representation"]
        "TensorIR"["Tensor IR (TIR)"]
    end

    "PyTorchModel" --> "from_fx"
    "PyTorchModel" --> "from_exported_program"
    "PyTorchModel" --> "relax_dynamo"
    "ONNXModel" --> "from_onnx"
    "TFLiteModel" --> "from_tflite"
    "nn_Module" --> "RelaxIR"

    "from_fx" --> "RelaxIR"
    "from_exported_program" --> "RelaxIR"
    "relax_dynamo" --> "RelaxIR"
    "from_onnx" --> "RelaxIR"
    "from_tflite" --> "RelaxIR"

    "RelaxIR" --> "TensorIR"
```

Sources: [python/tvm/relax/frontend/torch/fx_translator.py:20-32](), [python/tvm/relax/frontend/torch/dynamo.py:41-110](), [python/tvm/relax/frontend/onnx/onnx_frontend.py:18-37]()

## Subsystems and Their Relationships

TVM provides several specialized frontends tailored for different model formats and frameworks. Most convert models to Relax IR, serving as a common graphical IR for subsequent compilation passes.

Below is an outline mapping system names to specific code entities across the codebase:

### Diagram: Key Frontend Systems Mapped to Code Entities

```mermaid
graph TD
    "TorchFXImporter"["TorchFXImporter\npython/tvm/relax/frontend/torch/fx_translator.py"]
    "ExportedProgramImporter"["ExportedProgramImporter\npython/tvm/relax/frontend/torch/exported_program_translator.py"]
    "RelaxDynamo"["relax_dynamo\npython/tvm/relax/frontend/torch/dynamo.py"]
    "OnnxFrontend"["OnnxFrontend\npython/tvm/relax/frontend/onnx/onnx_frontend.py"]
    "NNModuleFrontend"["nn.Module\npython/tvm/relax/frontend/nn"]
    "CommonFrontend"["Frontend Common\npython/tvm/relax/frontend/common.py"]

    "TorchFXImporter" -->|Imports via FX trace| "RelaxIR"["Relax IR Module"]
    "ExportedProgramImporter" -->|Imports via ExportedProgram| "RelaxIR"
    "RelaxDynamo" -->|Captures subgraphs via torch.compile| "RelaxIR"
    "OnnxFrontend" -->|Imports ONNX ModelProto| "RelaxIR"
    "NNModuleFrontend" -->|Direct Python model API| "RelaxIR"
    "CommonFrontend" -->|Provides autopad and detach_params| "RelaxIR"
```

Sources: [python/tvm/relax/frontend/torch/fx_translator.py:31-40](), [python/tvm/relax/frontend/torch/dynamo.py:41-150](), [python/tvm/relax/frontend/onnx/onnx_frontend.py:22-37](), [python/tvm/relax/frontend/common.py:26-129]()

---

## Frontend Modules Overview

### PyTorch Frontend

TVM supports PyTorch model import through multiple mechanisms:
- **FX Importer (`from_fx`)**: Translates PyTorch models symbolically traced with `torch.fx` into Relax IR [python/tvm/relax/frontend/torch/fx_translator.py:31-32]().
- **ExportedProgram Importer (`from_exported_program`)**: Handles models exported via the PyTorch `torch.export` API.
- **Dynamo Backend (`relax_dynamo`)**: Integrates with PyTorch's `torch.compile` infrastructure to capture and compile subgraphs dynamically [python/tvm/relax/frontend/torch/dynamo.py:41-150]().

For detailed design and usage, see [PyTorch Frontend](#4.1).

### ONNX Frontend

The ONNX frontend parses ONNX `ModelProto` objects and converts them into equivalent Relax functions using `from_onnx` [python/tvm/relax/frontend/onnx/onnx_frontend.py:22-37](). It utilizes versioned operator converters and parses symbolic dimension names into `tvm_tirx.tirx.Var` [python/tvm/relax/frontend/onnx/onnx_frontend.py:162-177]().

For comprehensive details, see [ONNX Frontend](#4.2).

### TFLite and Other Frontends

TVM provides importers for TensorFlow Lite (`from_tflite`), parsing operator converters, handling flexbuffer decoding, and managing quantization parameters. It also includes support for StableHLO and shared frontend utilities [python/tvm/relax/frontend/common.py:1-129]().

Refer to [TFLite and Other Frontends](#4.3) for implementation details.

### nn.Module Frontend

The Relax `nn.Module` frontend (`relax.frontend.nn`) allows defining models directly in TVM using a PyTorch-like Python API with `Tensor`, `Parameter`, and built-in layers [tests/python/relax/test_frontend_nn_tensor.py:26-36](). It also supports advanced LLM modules and paged KV cache implementations.

Details on this frontend's API can be found in [nn.Module Frontend](#4.4).

### Hybrid Python Modules (BasePyModule)

TVM supports mixing Python functions with TIR/Relax functions via `BasePyModule` and the `relax_to_pyfunc` converter, allowing seamless embedding of custom Python execution logic within compiled Relax graphs.

For details, see [Hybrid Python Modules (BasePyModule)](#4.5).

---

## Common Frontend Themes and Concepts

### BlockBuilder-based Construction
All Relax frontends use the `relax.BlockBuilder` API to incrementally build IR modules, ensuring structural validity and dataflow block emission [tests/python/relax/test_frontend_common.py:47-66]().

### Operator Conversion Maps
Importers maintain conversion dictionaries mapping framework operators to Relax/TOPI equivalents, handling data type promotions and special cases [python/tvm/relax/frontend/torch/dynamo.py:41-110]().

### Parameter Management
Utilities such as `detach_params` enable separating model graphs from parameter tensors so they can be bound as constants or constants-as-inputs [python/tvm/relax/frontend/common.py:26-57]().

### Autopadding and Layout Handling
Shared helpers like `autopad` compute dynamic input padding based on kernel shape, strides, and dilations, lowering directly to `topi.nn.pad` or mirror/replicate padding [python/tvm/relax/frontend/common.py:60-129]().

---

## Available Child Pages

- [PyTorch Frontend](#4.1) — Document from_exported_program, from_fx, the shared BaseFXGraphImporter, convert maps, and the Dynamo backend.
- [ONNX Frontend](#4.2) — Document from_onnx: the OnnxOpConverter versioned converter system, dynamic shape handling, and operator coverage.
- [TFLite and Other Frontends](#4.3) — Document from_tflite (OperatorConverter, flexbuffer decoding, quantization) and the stablehlo frontend, plus shared frontend/common utilities.
- [nn.Module Frontend](#4.4) — Document relax.frontend.nn: Module/Tensor/Parameter abstractions, built-in layers, ModuleSpec, Exporter, extern modules and JIT.
- [Hybrid Python Modules (BasePyModule)](#4.5) — Document BasePyModule and the mixing of Python functions with TIR/Relax functions including the relax_to_pyfunc converter.

---

# Sources
- [python/tvm/relax/frontend/torch/fx_translator.py:20-40]()
- [python/tvm/relax/frontend/torch/dynamo.py:41-150]()
- [python/tvm/relax/frontend/onnx/onnx_frontend.py:18-37]()
- [python/tvm/relax/frontend/common.py:26-129]()
- [tests/python/relax/test_frontend_common.py:47-66]()
- [tests/python/relax/test_frontend_nn_tensor.py:26-36]()

---

