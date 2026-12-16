<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page PIR Transformation Passes · fetched 2026-11-19 -->

# PIR Transformation Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/cinn/hlir/dialect/operator/ir/CMakeLists.txt](paddle/cinn/hlir/dialect/operator/ir/CMakeLists.txt)
- [paddle/cinn/hlir/framework/pir/broadcast_with_cf.cc](paddle/cinn/hlir/framework/pir/broadcast_with_cf.cc)
- [paddle/fluid/framework/executor.cc](paddle/fluid/framework/executor.cc)
- [paddle/fluid/framework/ir/fuse_optimizer_ops_pass/fuse_optimizer_op_pass.cc](paddle/fluid/framework/ir/fuse_optimizer_ops_pass/fuse_optimizer_op_pass.cc)
- [paddle/fluid/framework/new_executor/instruction/control_flow/if_instruction.cc](paddle/fluid/framework/new_executor/instruction/control_flow/if_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/control_flow/if_instruction.h](paddle/fluid/framework/new_executor/instruction/control_flow/if_instruction.h)
- [paddle/fluid/framework/new_executor/instruction/control_flow/pylayer_instruction.cc](paddle/fluid/framework/new_executor/instruction/control_flow/pylayer_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/control_flow/pylayer_instruction.h](paddle/fluid/framework/new_executor/instruction/control_flow/pylayer_instruction.h)
- [paddle/fluid/framework/new_executor/instruction/control_flow/while_instruction.cc](paddle/fluid/framework/new_executor/instruction/control_flow/while_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/control_flow/while_instruction.h](paddle/fluid/framework/new_executor/instruction/control_flow/while_instruction.h)
- [paddle/fluid/framework/new_executor/instruction/control_flow/yield_instruction.cc](paddle/fluid/framework/new_executor/instruction/control_flow/yield_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/control_flow/yield_instruction.h](paddle/fluid/framework/new_executor/instruction/control_flow/yield_instruction.h)
- [paddle/fluid/framework/new_executor/instruction/custom_kernel_instruction.cc](paddle/fluid/framework/new_executor/instruction/custom_kernel_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/instruction_base.cc](paddle/fluid/framework/new_executor/instruction/instruction_base.cc)
- [paddle/fluid/framework/new_executor/instruction/instruction_base.h](paddle/fluid/framework/new_executor/instruction/instruction_base.h)
- [paddle/fluid/framework/new_executor/instruction/instruction_util.cc](paddle/fluid/framework/new_executor/instruction/instruction_util.cc)
- [paddle/fluid/framework/new_executor/instruction/instruction_util.h](paddle/fluid/framework/new_executor/instruction/instruction_util.h)
- [paddle/fluid/framework/new_executor/instruction/legacy_kernel_instruction.cc](paddle/fluid/framework/new_executor/instruction/legacy_kernel_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/phi_kernel_instruction.cc](paddle/fluid/framework/new_executor/instruction/phi_kernel_instruction.cc)
- [paddle/fluid/framework/new_executor/interpreter/interpreter_util.cc](paddle/fluid/framework/new_executor/interpreter/interpreter_util.cc)
- [paddle/fluid/framework/new_executor/interpreter/interpreter_util.h](paddle/fluid/framework/new_executor/interpreter/interpreter_util.h)
- [paddle/fluid/framework/new_executor/interpreter/static_build.cc](paddle/fluid/framework/new_executor/interpreter/static_build.cc)
- [paddle/fluid/framework/new_executor/interpreter/static_build.h](paddle/fluid/framework/new_executor/interpreter/static_build.h)
- [paddle/fluid/framework/new_executor/interpreter/stream_analyzer.cc](paddle/fluid/framework/new_executor/interpreter/stream_analyzer.cc)
- [paddle/fluid/framework/new_executor/interpreter/stream_analyzer.h](paddle/fluid/framework/new_executor/interpreter/stream_analyzer.h)
- [paddle/fluid/framework/new_executor/new_executor_defs.cc](paddle/fluid/framework/new_executor/new_executor_defs.cc)
- [paddle/fluid/framework/new_executor/new_executor_defs.h](paddle/fluid/framework/new_executor/new_executor_defs.h)
- [paddle/fluid/framework/new_executor/pir_adaptor/pir_adaptor_util.cc](paddle/fluid/framework/new_executor/pir_adaptor/pir_adaptor_util.cc)
- [paddle/fluid/framework/new_executor/pir_adaptor/pir_adaptor_util.h](paddle/fluid/framework/new_executor/pir_adaptor/pir_adaptor_util.h)
- [paddle/fluid/framework/new_executor/pir_interpreter.cc](paddle/fluid/framework/new_executor/pir_interpreter.cc)
- [paddle/fluid/framework/new_executor/program_interpreter.cc](paddle/fluid/framework/new_executor/program_interpreter.cc)
- [paddle/fluid/operators/generator/generate_op.py](paddle/fluid/operators/generator/generate_op.py)
- [paddle/fluid/operators/generator/ops_extra_info_gen.py](paddle/fluid/operators/generator/ops_extra_info_gen.py)
- [paddle/fluid/operators/generator/templates/op.c.j2](paddle/fluid/operators/generator/templates/op.c.j2)
- [paddle/fluid/operators/generator/templates/sparse_ks.c.j2](paddle/fluid/operators/generator/templates/sparse_ks.c.j2)
- [paddle/fluid/pir/dialect/CMakeLists.txt](paddle/fluid/pir/dialect/CMakeLists.txt)
- [paddle/fluid/pir/dialect/op_generator/cache_grad_op_symbol_shape_gen.py](paddle/fluid/pir/dialect/op_generator/cache_grad_op_symbol_shape_gen.py)
- [paddle/fluid/pir/dialect/op_generator/gen_utils.py](paddle/fluid/pir/dialect/op_generator/gen_utils.py)
- [paddle/fluid/pir/dialect/op_generator/op_gen.py](paddle/fluid/pir/dialect/op_generator/op_gen.py)
- [paddle/fluid/pir/dialect/op_generator/ops_onednn_extra_parser.py](paddle/fluid/pir/dialect/op_generator/ops_onednn_extra_parser.py)
- [paddle/fluid/pir/dialect/operator/interface/infermeta.h](paddle/fluid/pir/dialect/operator/interface/infermeta.h)
- [paddle/fluid/pir/dialect/operator/ir/control_flow_op.cc](paddle/fluid/pir/dialect/operator/ir/control_flow_op.cc)
- [paddle/fluid/pir/dialect/operator/ir/control_flow_op.h](paddle/fluid/pir/dialect/operator/ir/control_flow_op.h)
- [paddle/fluid/pir/dialect/operator/ir/manual_onednn_op.cc](paddle/fluid/pir/dialect/operator/ir/manual_onednn_op.cc)
- [paddle/fluid/pir/dialect/operator/ir/manual_onednn_op.h](paddle/fluid/pir/dialect/operator/ir/manual_onednn_op.h)
- [paddle/fluid/pir/dialect/operator/ir/manual_op.cc](paddle/fluid/pir/dialect/operator/ir/manual_op.cc)
- [paddle/fluid/pir/dialect/operator/ir/manual_op.h](paddle/fluid/pir/dialect/operator/ir/manual_op.h)
- [paddle/fluid/pir/dialect/operator/ir/manual_pylayer_op.cc](paddle/fluid/pir/dialect/operator/ir/manual_pylayer_op.cc)
- [paddle/fluid/pir/dialect/operator/ir/manual_pylayer_op.h](paddle/fluid/pir/dialect/operator/ir/manual_pylayer_op.h)
- [paddle/fluid/pir/dialect/operator/utils/shape_analysis_utils.h](paddle/fluid/pir/dialect/operator/utils/shape_analysis_utils.h)
- [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc](paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc)
- [paddle/fluid/pybind/control_flow_api.cc](paddle/fluid/pybind/control_flow_api.cc)
- [paddle/pir/include/dialect/shape/utils/original_attributes_filter.h](paddle/pir/include/dialect/shape/utils/original_attributes_filter.h)
- [paddle/pir/src/dialect/shape/utils/original_attributes_filter.cc](paddle/pir/src/dialect/shape/utils/original_attributes_filter.cc)
- [python/paddle/jit/dy2static/py_layer.py](python/paddle/jit/dy2static/py_layer.py)
- [python/paddle/jit/sot/translate.py](python/paddle/jit/sot/translate.py)
- [python/paddle/static/nn/static_pylayer.py](python/paddle/static/nn/static_pylayer.py)
- [test/auto_parallel/pir/test_elementwise_spmd_rule.py](test/auto_parallel/pir/test_elementwise_spmd_rule.py)
- [test/collective/fleet/c_comm_init_op.py](test/collective/fleet/c_comm_init_op.py)
- [test/dygraph_to_static/test_ifelse.py](test/dygraph_to_static/test_ifelse.py)
- [test/dygraph_to_static/test_pylayer.py](test/dygraph_to_static/test_pylayer.py)
- [test/ir/inference/test_onednn_matmul_elementwise_add_fuse_pass.py](test/ir/inference/test_onednn_matmul_elementwise_add_fuse_pass.py)
- [tools/get_quick_disable_lt.py](tools/get_quick_disable_lt.py)

</details>



## Purpose and Scope

This document describes the PIR (Program Intermediate Representation) transformation pass system in PaddlePaddle. Transformation passes are responsible for converting high-level operator representations into executable kernel operations, inserting necessary data transfers, and optimizing the program for execution. The primary transformation pass is `pd_op_to_kernel_pass`, which converts paddle dialect operations (`pd_op`) to kernel dialect operations (`kernel_op`) that can be directly executed.

For information about the PIR architecture and core data structures, see [PIR Architecture and Python Bindings](#2.3.1). For execution of transformed programs, see [Static Graph Execution](#4.2).

---

## Transformation Pass Pipeline

PIR transformation passes modify the program structure to prepare it for execution. The main pass converts operator-level representations to kernel-level representations while inserting necessary data transformation operations.

```mermaid
graph TD
    Input["Input PIR Program<br/>(pd_op dialect)"]
    Pass1["pd_op_to_kernel_pass"]
    TypeConv["Type Conversion<br/>OpType → KernelType"]
    KernelSel["Kernel Selection<br/>KernelFactory lookup"]
    DataTrans["Data Transfer Insertion<br/>memcpy, cast ops"]
    ControlFlow["Control Flow Handling<br/>IfOp, WhileOp, PyLayerOp"]
    Output["Output PIR Program<br/>(kernel_op dialect)"]
    
    Input --> Pass1
    Pass1 --> TypeConv
    Pass1 --> KernelSel
    Pass1 --> DataTrans
    Pass1 --> ControlFlow
    TypeConv --> Output
    KernelSel --> Output
    DataTrans --> Output
    ControlFlow --> Output
```

**Main Transformation Pass Pipeline**

The transformation process involves multiple coordinated steps that convert operations, select appropriate kernels, and insert data transfer operations as needed.

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:1-100]()

---

## The pd_op_to_kernel_pass

The `pd_op_to_kernel_pass` is the primary transformation pass that converts paddle dialect operations to executable kernel operations. It processes each operation in the program, selects appropriate kernels, and inserts data transfer operations.

### Core Transformation Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `ConvertOpTypeToKernelType` | Converts operator types to kernel types with place information | [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:81-112]() |
| `AddPlaceTransferOp` | Inserts memcpy operations between different devices | [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:479-565]() |
| `AddDtypeTransferOp` | Inserts cast operations for dtype conversion | [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:794-859]() |
| `BuildOutputType` | Constructs output types for kernel operations | [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:719-752]() |

```mermaid
graph LR
    subgraph "Operation Processing"
        PdOp["pd_op Operation"]
        CheckKernel["Check Kernel Availability<br/>KernelFactory::HasKernel"]
        SelectKernel["Select Kernel<br/>Based on KernelKey"]
        InsertTransfer["Insert Transfer Ops<br/>if needed"]
        CreateKernelOp["Create PhiKernelOp"]
    end
    
    subgraph "Kernel Key Selection"
        Backend["Backend Selection<br/>(CPU/GPU/XPU)"]
        DataType["DataType Selection<br/>(FP32/FP16/INT32)"]
        Layout["Layout Selection<br/>(NCHW/NHWC/ANY)"]
        KernelKey["phi::KernelKey"]
    end
    
    PdOp --> CheckKernel
    CheckKernel --> SelectKernel
    SelectKernel --> Backend
    SelectKernel --> DataType
    SelectKernel --> Layout
    Backend --> KernelKey
    DataType --> KernelKey
    Layout --> KernelKey
    KernelKey --> InsertTransfer
    InsertTransfer --> CreateKernelOp
```

**Kernel Selection and Transformation Process**

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:81-565]()

### Special Operation Handling

Certain operations require special handling during transformation:

| Operation Category | Operations | Special Handling |
|-------------------|-----------|------------------|
| **Unchanged Output** | `pir::CombineOp`, `pir::SliceOp`, `pir::SplitOp`, `pir::ConstantTensorOp` | Output types remain unchanged | 
| **No Lowering** | `pir::YieldOp`, `IfOp`, `WhileOp`, `PyLayerOp` | Processed separately with custom logic |
| **No Buffer Related** | `ReshapeOp`, `SqueezeOp`, `UnsqueezeOp`, `FlattenOp` | Special handling for xshape outputs |
| **OneDNN Only** | Operations in `onednn_only_op_set` | Must use OneDNN backend |

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:142-187]()

---

## Type Conversion System

The type conversion system transforms high-level operator types to low-level kernel types that include device placement information.

```mermaid
graph TD
    subgraph "Operator Types (pd_op dialect)"
        DenseTensor["DenseTensorType<br/>dtype, dims, layout"]
        DenseTensorArray["DenseTensorArrayType"]
        SelectedRows["SelectedRowsType"]
        SparseCoo["SparseCooTensorType"]
        SparseCsr["SparseCsrTensorType"]
    end
    
    subgraph "Kernel Types (kernel_op dialect)"
        AllocDense["AllocatedDenseTensorType<br/>place, dtype, dims, layout"]
        AllocArray["AllocatedDenseTensorArrayType<br/>place"]
        AllocSelected["AllocatedSelectedRowsType<br/>place"]
        AllocCoo["AllocatedSparseCooTensorType<br/>place"]
        AllocCsr["AllocatedSparseCsrTensorType<br/>place"]
    end
    
    DenseTensor --> AllocDense
    DenseTensorArray --> AllocArray
    SelectedRows --> AllocSelected
    SparseCoo --> AllocCoo
    SparseCsr --> AllocCsr
```

**Type Conversion from Operator Types to Kernel Types**

The `ConvertOpTypeToKernelType` function adds place information to operator types, converting them to allocated types that specify where the tensor data resides:

```cpp
// Example conversion: DenseTensorType → AllocatedDenseTensorType
if (op_type.isa<DenseTensorType>()) {
    return AllocatedDenseTensorType::get(
        ctx, place, op_type.dyn_cast<DenseTensorType>());
}
```

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:81-112]()

---

## Data Transfer Operations

When tensor data needs to move between devices or change dtype/layout, the pass automatically inserts transfer operations.

### Place Transfer (Device-to-Device)

```mermaid
graph LR
    subgraph "Host to Device"
        H2D_In["Input on CPU<br/>CPUPlace"]
        H2D_Op["memcpy_h2d kernel"]
        H2D_Out["Output on GPU<br/>GPUPlace"]
        H2D_In --> H2D_Op
        H2D_Op --> H2D_Out
    end
    
    subgraph "Device to Host"
        D2H_In["Input on GPU<br/>GPUPlace"]
        D2H_Op["memcpy_d2h kernel"]
        D2H_Out["Output on CPU<br/>CPUPlace"]
        D2H_In --> D2H_Op
        D2H_Op --> D2H_Out
    end
```

**Place Transfer Operations**

The `AddPlaceTransferOp` function creates memcpy operations when data needs to transfer between CPU and accelerator devices:

| Transfer Direction | Kernel Name | Key Configuration |
|-------------------|-------------|-------------------|
| CPU → GPU/XPU | `memcpy_h2d` | Backend set to target device |
| GPU/XPU → CPU | `memcpy_d2h` | Backend set to source device |
| GPU/XPU → CPU (array) | `memcpy_d2h_multi_io` | For tensor arrays |

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:479-565]()

### Dtype Transfer (Type Conversion)

The `AddDtypeTransferOp` function inserts `cast` operations when tensor dtypes need to change:

```mermaid
graph LR
    Input["Input Tensor<br/>dtype=float32"]
    Cast["cast kernel<br/>CastOp"]
    Output["Output Tensor<br/>dtype=float16"]
    
    Input --> Cast
    Cast --> Output
```

**Dtype Transfer via Cast Operation**

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:794-859]()

### Layout Transfer (OneDNN)

For OneDNN operations, layout transformations may be needed:

```mermaid
graph LR
    OneDNNLayout["Tensor in OneDNN layout<br/>ONEDNN"]
    LayoutTransfer["onednn_to_paddle_layout"]
    PaddleLayout["Tensor in Paddle layout<br/>NCHW/NHWC"]
    
    OneDNNLayout --> LayoutTransfer
    LayoutTransfer --> PaddleLayout
```

**OneDNN Layout Transfer**

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:567-607]()

---

## Control Flow Handling

Control flow operations (`IfOp`, `WhileOp`, `PyLayerOp`) require recursive transformation of their sub-blocks.

```mermaid
graph TD
    MainBlock["Main Block Processing"]
    IfOp["Encounter IfOp"]
    TrueBlock["Process True Branch<br/>Recursive Transform"]
    FalseBlock["Process False Branch<br/>Recursive Transform"]
    WhileOp["Encounter WhileOp"]
    BodyBlock["Process While Body<br/>Recursive Transform"]
    PyLayerOp["Encounter PyLayerOp"]
    FwdBlock["Process Forward Block<br/>Recursive Transform"]
    BwdBlock["Process Backward Block<br/>Recursive Transform"]
    Continue["Continue Main Block"]
    
    MainBlock --> IfOp
    MainBlock --> WhileOp
    MainBlock --> PyLayerOp
    IfOp --> TrueBlock
    IfOp --> FalseBlock
    TrueBlock --> Continue
    FalseBlock --> Continue
    WhileOp --> BodyBlock
    BodyBlock --> Continue
    PyLayerOp --> FwdBlock
    PyLayerOp --> BwdBlock
    FwdBlock --> Continue
    BwdBlock --> Continue
```

**Control Flow Operation Transformation**

### IfOp Transformation

The `IfOp` contains two sub-blocks (true and false branches) that are recursively transformed. Each branch's inputs and outputs must be properly mapped:

| Component | Handling |
|-----------|----------|
| Condition Value | Converted to bool DenseTensor |
| True Branch Block | Recursively processed with own value mappings |
| False Branch Block | Recursively processed with own value mappings |
| Output Values | Merged from both branches with compatible types |

Sources: [paddle/fluid/pir/dialect/operator/ir/control_flow_op.cc:46-214](), [paddle/fluid/framework/new_executor/instruction/control_flow/if_instruction.cc:48-168]()

### WhileOp Transformation

The `WhileOp` requires transformation of its loop body block with special handling for loop-carried variables:

| Component | Handling |
|-----------|----------|
| Condition Computation | Body block must yield bool condition |
| Loop Body | Recursively processed, may execute multiple times |
| Loop-Carried Variables | Values that persist across iterations |

Sources: [paddle/fluid/pir/dialect/operator/ir/control_flow_op.cc:216-400](), [paddle/fluid/framework/new_executor/instruction/control_flow/while_instruction.cc:1-180]()

### PyLayerOp Transformation

The `PyLayerOp` supports custom forward and backward computation with two sub-blocks:

| Block | Purpose |
|-------|---------|
| Forward Block | Custom forward computation |
| Backward Block | Custom gradient computation |

Sources: [paddle/fluid/pir/dialect/operator/ir/manual_pylayer_op.cc:1-250]()

---

## Kernel Selection and Device Placement

The transformation pass selects appropriate kernels based on the kernel key (backend, dtype, layout) and may fall back to CPU if necessary.

```mermaid
graph TD
    Start["Start Kernel Selection"]
    ParseKey["Parse Kernel Key<br/>from operation attrs"]
    CheckBackend["Check if kernel exists<br/>for target backend"]
    GPUDNNFallback{"GPUDNN<br/>fallback?"}
    GPUCheck["Check GPU kernel"]
    CPUFallback{"CPU<br/>fallback?"}
    CPUCheck["Check CPU kernel"]
    CustomFallback{"Custom<br/>blacklist?"}
    Selected["Kernel Selected"]
    Error["Throw Error:<br/>No kernel found"]
    
    Start --> ParseKey
    ParseKey --> CheckBackend
    CheckBackend -->|Found| Selected
    CheckBackend -->|Not Found| GPUDNNFallback
    GPUDNNFallback -->|Yes| GPUCheck
    GPUDNNFallback -->|No| CPUFallback
    GPUCheck -->|Found| Selected
    GPUCheck -->|Not Found| CPUFallback
    CPUFallback -->|Yes| CPUCheck
    CPUFallback -->|No| CustomFallback
    CPUCheck -->|Found| Selected
    CPUCheck -->|Not Found| Error
    CustomFallback -->|In blacklist| CPUCheck
    CustomFallback -->|Not in blacklist| Error
```

**Kernel Selection Decision Tree**

### Fallback Mechanisms

The pass implements several fallback strategies:

| Fallback Type | Condition | Action |
|--------------|-----------|--------|
| **CPU Fallback** | Target kernel not found | Check if CPU kernel exists via `NeedFallBackCpu()` |
| **GPUDNN → GPU** | GPUDNN kernel not found or specific op conditions | Fall back to regular GPU kernel |
| **Custom Device** | Op in custom device blacklist | Force CPU execution |
| **OneDNN Only** | Op in `onednn_only_op_set` | Must use OneDNN backend |

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:214-259](), [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:261-329]()

### Backend Selection

The `DeriveBackend()` function determines the appropriate backend for each input:

```cpp
// Special cases for backend selection
if (op == pir::SetParameterOp::name() && is_accelerator_place) {
    return phi::TransToPhiBackend(place);  // Parameters on executor place
}
if (op_info_parser->IsTensorAttribute(input_index)) {
    return phi::Backend::CPU;  // Tensor attributes on CPU
}
return kernel_backend;  // Default to kernel backend
```

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:331-348]()

---

## Integration with Execution System

The transformed program integrates with PaddlePaddle's execution system through multiple layers.

```mermaid
graph TD
    subgraph "Transformation Layer"
        PdOp["pd_op Operations"]
        Transform["pd_op_to_kernel_pass"]
        KernelOp["kernel_op Operations<br/>(PhiKernelOp)"]
    end
    
    subgraph "Interpreter Layer"
        PirInterpreter["PirInterpreter"]
        BuildInstr["Build Instructions"]
        PhiKernelInstr["PhiKernelInstruction"]
        IfInstr["IfInstruction"]
        WhileInstr["WhileInstruction"]
    end
    
    subgraph "Execution Layer"
        Schedule["Instruction Scheduling"]
        Execute["Kernel Execution<br/>(phi::Kernel)"]
        DeviceCtx["DeviceContext<br/>(CPUContext/GPUContext)"]
    end
    
    PdOp --> Transform
    Transform --> KernelOp
    KernelOp --> PirInterpreter
    PirInterpreter --> BuildInstr
    BuildInstr --> PhiKernelInstr
    BuildInstr --> IfInstr
    BuildInstr --> WhileInstr
    PhiKernelInstr --> Schedule
    IfInstr --> Schedule
    WhileInstr --> Schedule
    Schedule --> Execute
    Execute --> DeviceCtx
```

**Integration with Execution System**

### Instruction Building

After transformation, the `PirInterpreter` builds instruction objects from kernel operations:

| Kernel Operation Type | Instruction Class | Location |
|----------------------|------------------|----------|
| `PhiKernelOp` | `PhiKernelInstruction` | [paddle/fluid/framework/new_executor/instruction/phi_kernel_instruction.cc:1-200]() |
| `IfOp` | `IfInstruction` | [paddle/fluid/framework/new_executor/instruction/control_flow/if_instruction.cc:48-168]() |
| `WhileOp` | `WhileInstruction` | [paddle/fluid/framework/new_executor/instruction/control_flow/while_instruction.cc:1-180]() |
| `OneDNNPhiKernelOp` | `OneDNNPhiKernelInstruction` | OneDNN-specific |

Sources: [paddle/fluid/framework/new_executor/pir_interpreter.cc:1-100]()

### Value Execution Info

The `ValueExecutionInfo` class maintains mappings between PIR values and runtime variables:

| Mapping | Purpose |
|---------|---------|
| `value_2_var_name_` | Maps `pir::Value` to variable name |
| `var_name_2_id_` | Maps variable name to integer ID |
| `var_list_` | Vector of runtime `Variable*` objects |

Sources: [paddle/fluid/framework/new_executor/pir_adaptor/pir_adaptor_util.cc:54-183]()

### Device Context Management

The `ParseDeviceContext()` function assigns appropriate device contexts to instructions based on execution requirements:

```cpp
// Examples of device context assignment
if (execution_stream == kCustomStream) {
    dev_ctx = ctx_manager.Get(kCustomStream + "-" + execution_stream, place);
}
if (op_name == "pd_op.memcpy_d2h") {
    dev_ctx = ctx_manager.Get(kD2HStream, place);
}
if (op_name == "pd_op.memcpy_h2d") {
    dev_ctx = ctx_manager.Get(kH2DStream, place);
}
```

Sources: [paddle/fluid/framework/new_executor/instruction/instruction_util.cc:95-286]()

---

## OneDNN-Specific Transformations

OneDNN (formerly MKLDNN) operations require additional transformation logic for optimal performance on Intel CPUs.

```mermaid
graph LR
    subgraph "OneDNN Pass Processing"
        CheckOneDNN["Check OneDNN<br/>enabled"]
        OneDNNOp["OneDNN Operation"]
        ExtraArgs["Process Extra Args<br/>from ops_onednn_extra.yaml"]
        DataFormat["Handle data_format_tensors"]
        LayoutOpt["Layout Optimization"]
        FallbackCheck["Dynamic Fallback Check"]
    end
    
    subgraph "Special Handling"
        OnlyOneDNN["is_onednn_only operations<br/>Must use OneDNN"]
        DynamicFallback["dynamic_fallback enabled<br/>Can fall back to Paddle"]
        ExtraAttrDefaults["Extra Attribute Defaults"]
    end
    
    CheckOneDNN --> OneDNNOp
    OneDNNOp --> ExtraArgs
    OneDNNOp --> DataFormat
    OneDNNOp --> LayoutOpt
    OneDNNOp --> FallbackCheck
    FallbackCheck --> OnlyOneDNN
    FallbackCheck --> DynamicFallback
    ExtraArgs --> ExtraAttrDefaults
```

**OneDNN Transformation Flow**

### OneDNN Extra Configuration

OneDNN operations can have additional configuration specified in YAML files:

| Configuration | Purpose | Source File |
|--------------|---------|-------------|
| `extra_args` | Additional OneDNN-specific arguments | `ops_yaml_dir/inconsistent/onednn_ops_extra.yaml` |
| `data_format_tensors` | Tensors requiring format conversion | Parsed from YAML |
| `is_onednn_only` | Operations that must use OneDNN | Operation YAML definition |
| `dynamic_fallback` | Whether can fallback to Paddle | Operation YAML definition |

Sources: [paddle/fluid/pir/dialect/op_generator/op_gen.py:551-572](), [paddle/fluid/pir/dialect/CMakeLists.txt:130-164]()

### OneDNN Layout Handling

The `AddOneDNN2PaddleLayoutTransferOp()` function converts OneDNN-specific layouts back to standard Paddle layouts when needed:

```cpp
// OneDNN layout transfer operation
op_attribute = {
    {"op_name", pir::StrAttribute::get(ctx, "pd_op.onednn_to_paddle_layout")},
    {"kernel_name", pir::StrAttribute::get(ctx, "onednn_to_paddle_layout")},
    {"kernel_key", KernelAttribute::get(ctx, kernel_key)},
    {"dst_layout", pir::Int32Attribute::get(ctx, static_cast<int>(dst_layout))}
};
```

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:567-607]()

---

## Summary

PIR transformation passes are essential for converting high-level operator representations into executable kernel operations. The main `pd_op_to_kernel_pass` handles:

1. **Type Conversion**: Adding device placement information to tensor types
2. **Kernel Selection**: Choosing appropriate kernels with fallback strategies
3. **Data Transfer**: Inserting memcpy and cast operations as needed
4. **Control Flow**: Recursively transforming sub-blocks in control flow operations
5. **Special Handling**: OneDNN optimization and custom operation support

The transformed program integrates seamlessly with the execution system through instruction building and runtime variable mapping.

Sources: [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:1-3000](), [paddle/fluid/framework/new_executor/pir_interpreter.cc:1-1000]()

---

