<!-- source: DeepWiki mcp.deepwiki.com · repo hidet-org/hidet · page 2 Frontend Integration · fetched 2026-11-17 -->

# Frontend Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/graph/frontend/torch/interpreter.py](python/hidet/graph/frontend/torch/interpreter.py)
- [python/hidet/graph/frontend/torch/register_functions.py](python/hidet/graph/frontend/torch/register_functions.py)
- [python/hidet/graph/frontend/torch/register_methods.py](python/hidet/graph/frontend/torch/register_methods.py)
- [python/hidet/graph/frontend/torch/register_modules.py](python/hidet/graph/frontend/torch/register_modules.py)
- [python/hidet/graph/frontend/torch/utils.py](python/hidet/graph/frontend/torch/utils.py)
- [python/hidet/graph/ops/__init__.py](python/hidet/graph/ops/__init__.py)
- [python/hidet/graph/ops/arithmetic.py](python/hidet/graph/ops/arithmetic.py)
- [python/hidet/graph/ops/transform.py](python/hidet/graph/ops/transform.py)
- [python/hidet/graph/tensor.py](python/hidet/graph/tensor.py)
- [tests/frontends/torch/test_torch_fxgraph.py](tests/frontends/torch/test_torch_fxgraph.py)
- [tests/frontends/torch/test_torch_interoperability.py](tests/frontends/torch/test_torch_interoperability.py)
- [tests/frontends/torch/test_torch_split.py](tests/frontends/torch/test_torch_split.py)

</details>



This document covers how Hidet integrates with external machine learning frameworks, enabling seamless interoperability and compilation of models from different ecosystems. Frontend integration provides translation layers that convert framework-specific operations and graph representations into Hidet's internal representation for optimization and execution.

For information about Hidet's core graph system and internal operators, see [Core Systems](#3). For details about the compilation pipeline that processes converted graphs, see [Compilation Pipeline](#4).

## Integration Architecture

Hidet provides frontend integration for multiple ML frameworks through a layered architecture that handles function mapping, graph interpretation, and tensor interoperability.

### Framework Support Overview

```mermaid
graph TB
    subgraph "External Frameworks"
        PT["PyTorch Models"]
        ON["ONNX Models"]
        TF["TensorFlow (Future)"]
    end
    
    subgraph "Frontend Layer"
        PTF["PyTorch Frontend"]
        ONF["ONNX Frontend"] 
        TFF["TensorFlow Frontend (Future)"]
    end
    
    subgraph "Registration Systems"
        FR["Function Registry"]
        MR["Method Registry"]
        MOD["Module Registry"]
    end
    
    subgraph "Conversion Layer"
        INT["FX Graph Interpreter"]
        TC["Tensor Conversion"]
        SC["Symbol Conversion"]
    end
    
    subgraph "Hidet Core"
        FG["FlowGraph"]
        OPS["Hidet Operators"]
        IR["Hidet IR"]
    end
    
    PT --> PTF
    ON --> ONF
    TF --> TFF
    
    PTF --> FR
    PTF --> MR  
    PTF --> MOD
    
    FR --> INT
    MR --> INT
    MOD --> INT
    
    INT --> TC
    INT --> SC
    
    TC --> FG
    SC --> FG
    FG --> OPS
    OPS --> IR
```

Sources: [python/hidet/graph/frontend/torch/register_functions.py:1-50](), [python/hidet/graph/frontend/torch/register_methods.py:1-30](), [python/hidet/graph/frontend/torch/register_modules.py:1-25](), [python/hidet/graph/frontend/torch/interpreter.py:64-75]()

### PyTorch Integration Components

```mermaid
graph LR
    subgraph "PyTorch Side"
        TM["torch.compile"]
        FX["FX Graph"]
        TT["torch.Tensor"]
        TF["torch.nn.functional"]
        TNM["torch.nn.Module"]
    end
    
    subgraph "Registration System"
        RF["register_function"]
        RM["register_method"] 
        RMD["register_module"]
        REG["Registry"]
    end
    
    subgraph "Interpretation"
        INTERP["Interpreter"]
        CONV["CompileTimeInputConverter"]
        RTC["RuntimeInputConverter"]
    end
    
    subgraph "Hidet Side"
        HT["hidet.Tensor"]
        HOP["hidet.ops"]
        HM["HidetModule"]
        FG["FlowGraph"]
    end
    
    TM --> FX
    FX --> INTERP
    
    TF --> RF
    TT --> RM
    TNM --> RMD
    
    RF --> REG
    RM --> REG
    RMD --> REG
    
    REG --> INTERP
    INTERP --> CONV
    CONV --> RTC
    
    INTERP --> HT
    INTERP --> HOP
    INTERP --> HM
    HOP --> FG
```

Sources: [python/hidet/graph/frontend/torch/register_functions.py:29-42](), [python/hidet/graph/frontend/torch/register_methods.py:21-33](), [python/hidet/graph/frontend/torch/register_modules.py:19-24](), [python/hidet/graph/frontend/torch/interpreter.py:127-140]()

## Function Registration System

The registration system provides a mapping layer that translates PyTorch operations to equivalent Hidet operations. This system uses decorators to register functions, methods, and modules.

### Function Registration Pattern

PyTorch functions are mapped to Hidet operators using the `@register_function` decorator:

```python
@register_function(torch.nn.functional.conv2d)
def conv2d(x: Tensor, weight: Tensor, bias: Optional[Tensor] = None, stride=1, padding=0, dilation=1, groups=1):
    y = ops.conv2d(x, weight, stride, dilation, groups, padding=padding)
    if bias is not None:
        y = y + ops.unsqueeze(bias, [0, 2, 3])
    return y
```

### Registration Categories

| Registration Type | Decorator | Purpose | Example |
|------------------|-----------|---------|---------|
| Functions | `@register_function` | Maps `torch.nn.functional` and `torch` functions | `torch.add` → `ops.add` |
| Methods | `@register_method` | Maps `torch.Tensor` methods | `tensor.reshape()` → `ops.reshape()` |
| Modules | `@register_module` | Maps `torch.nn.Module` classes | `torch.nn.Linear` → `HidetLinear` |

### Registry Storage and Lookup

```mermaid
graph TB
    subgraph "Registry Classes"
        REG["Registry"]
        EXP["ExpectedRegistry"]
    end
    
    subgraph "Storage Maps"
        RF_MAP["registered_functions"]
        RM_MAP["registered_methods"]
        RMD_MAP["registered_modules"]
    end
    
    subgraph "Function Types"
        TF["torch functions"]
        TTM["torch.Tensor methods"]
        TNM["torch.nn.Module classes"]
    end
    
    subgraph "Hidet Implementations"
        HF["Hidet functions"]
        HM["Hidet methods"]
        HMOD["HidetModule classes"]
    end
    
    REG --> RF_MAP
    REG --> RM_MAP
    REG --> RMD_MAP
    
    TF --> RF_MAP
    TTM --> RM_MAP
    TNM --> RMD_MAP
    
    RF_MAP --> HF
    RM_MAP --> HM
    RMD_MAP --> HMOD
```

Sources: [python/hidet/graph/frontend/torch/registry.py:1-100](), [python/hidet/graph/frontend/torch/register_functions.py:36-70](), [python/hidet/graph/frontend/torch/register_methods.py:25-50](), [python/hidet/graph/frontend/torch/register_modules.py:25-50]()

## Graph Interpretation Process

The FX graph interpreter processes PyTorch's intermediate representation and converts it to Hidet's FlowGraph representation.

### Interpreter Workflow

```mermaid
graph TD
    subgraph "Input Processing"
        FXG["FX GraphModule"]
        EI["Example Inputs"]
        CTC["CompileTimeInputConverter"]
    end
    
    subgraph "Node Processing"
        PH["placeholder nodes"]
        GA["get_attr nodes"]
        CF["call_function nodes"]
        CM["call_method nodes"]
        CMO["call_module nodes"]
        OUT["output nodes"]
    end
    
    subgraph "Conversion"
        TLU["_lookup_hidet_function"]
        MLU["_lookup_hidet_method"]
        MODLU["_lookup_hidet_module"]
        ENV["hidet_env"]
    end
    
    subgraph "Output"
        HT["Hidet Tensors"]
        SYMB["Symbol Variables"]
        RES["Graph Result"]
    end
    
    FXG --> PH
    EI --> CTC
    CTC --> ENV
    
    PH --> ENV
    GA --> ENV
    CF --> TLU
    CM --> MLU
    CMO --> MODLU
    
    TLU --> ENV
    MLU --> ENV
    MODLU --> ENV
    
    ENV --> OUT
    OUT --> RES
    RES --> HT
    RES --> SYMB
```

### Node Type Processing

| Node Type | Purpose | Processing Method |
|-----------|---------|------------------|
| `placeholder` | Graph inputs | Convert to Hidet tensors or symbols |
| `get_attr` | Model parameters | Extract and convert weights/parameters |
| `call_function` | Function calls | Lookup registered function and execute |
| `call_method` | Method calls | Lookup registered method and execute |
| `call_module` | Module forward | Lookup registered module and execute |
| `output` | Graph outputs | Return final result |

Sources: [python/hidet/graph/frontend/torch/interpreter.py:230-290](), [python/hidet/graph/frontend/torch/interpreter.py:140-160]()

### Error Handling and Diagnostics

The interpreter provides comprehensive error reporting for unsupported operations:

```mermaid
graph LR
    subgraph "Error Detection"
        US["gather_unsupported_ops"]
        CHECK["_check_support_and_raise_error"]
    end
    
    subgraph "Error Types"
        UF["Unsupported Functions"]
        UM["Unsupported Methods"]
        UMOD["Unsupported Modules"]
    end
    
    subgraph "Error Response"
        MSG["Error Message"]
        GUIDE["Implementation Guide"]
        CONTRIB["Contribution Links"]
    end
    
    US --> UF
    US --> UM
    US --> UMOD
    
    CHECK --> MSG
    MSG --> GUIDE
    MSG --> CONTRIB
```

Sources: [python/hidet/graph/frontend/torch/interpreter.py:92-125]()

## Tensor Interoperability

Hidet tensors support PyTorch's `__torch_function__` protocol, enabling seamless use of Hidet tensors with PyTorch operations.

### PyTorch Function Protocol

```python
@classmethod
def __torch_function__(cls, func, types, args=(), kwargs=None):
    if not all(issubclass(t, (torch.Tensor, Tensor)) for t in types):
        return NotImplemented
    args = (arg.torch() if isinstance(arg, Tensor) else arg for arg in args)
    kwargs = {k: v.torch() if isinstance(v, Tensor) else v for k, v in kwargs.items()}
    return func(*args, **kwargs)
```

### Interoperability Flow

```mermaid
graph LR
    subgraph "PyTorch Operation"
        PTF["torch.abs(hidet_tensor)"]
        CHK["Type Check"]
        CONV["Convert to torch.Tensor"]
        EXEC["Execute PyTorch Function"]
    end
    
    subgraph "Hidet Tensor"
        HT["hidet.Tensor"]
        TF_PROTO["__torch_function__"]
        TO_TORCH["tensor.torch()"]
    end
    
    subgraph "Result"
        PTR["torch.Tensor Result"]
    end
    
    PTF --> TF_PROTO
    TF_PROTO --> CHK
    CHK --> CONV
    CONV --> TO_TORCH
    TO_TORCH --> EXEC
    EXEC --> PTR
```

### DLPack Support

Hidet tensors implement the DLPack protocol for zero-copy interoperability:

| Method | Purpose | Stream Handling |
|--------|---------|-----------------|
| `__dlpack__` | Export tensor to DLPack | Supports CUDA streams |
| `__dlpack_device__` | Report device info | Returns device type and ID |

Sources: [python/hidet/graph/tensor.py:575-600](), [python/hidet/graph/tensor.py:520-574]()

## Backend Integration

Hidet integrates with PyTorch's compilation system as a backend for `torch.compile`.

### Compilation Backend Flow

```mermaid
graph TD
    subgraph "PyTorch Compilation"
        TC["torch.compile(model, backend='hidet')"]
        DYN["TorchDynamo"]
        FX["FX Graph Generation"]
    end
    
    subgraph "Hidet Backend"
        BE["hidet_backend"]
        INT["Interpreter"]
        FG["FlowGraph Creation"]
    end
    
    subgraph "Optimization"
        OPT["Graph Optimization"]
        COMP["Task Compilation"]
        CG["Code Generation"]
    end
    
    subgraph "Execution"
        EXE["Compiled Function"]
        RT["Runtime Execution"]
    end
    
    TC --> DYN
    DYN --> FX
    FX --> BE
    BE --> INT
    INT --> FG
    FG --> OPT
    OPT --> COMP
    COMP --> CG
    CG --> EXE
    EXE --> RT
```

### Dynamic Shape Support

The backend supports dynamic shapes through symbolic variables and runtime shape resolution:

```mermaid
graph LR
    subgraph "Shape Information"
        FS["FakeTensor Shapes"]
        SYM["torch.SymInt"]
        DYN_MARK["torch._dynamo.mark_dynamic"]
    end
    
    subgraph "Conversion"
        SLT["symbol_like_torch"]
        HSV["hidet.symbol_var"]
        SSV["set_symbol_value"]
    end
    
    subgraph "Runtime"
        RT_CONV["RuntimeInputConverter"]
        SYM_RES["Symbol Resolution"]
        EXEC["Execution"]
    end
    
    FS --> SLT
    SYM --> HSV
    DYN_MARK --> SLT
    
    SLT --> RT_CONV
    HSV --> RT_CONV
    RT_CONV --> SYM_RES
    SYM_RES --> EXEC
```

Sources: [python/hidet/graph/frontend/torch/utils.py:137-162](), [python/hidet/graph/frontend/torch/utils.py:213-294](), [python/hidet/graph/frontend/torch/utils.py:296-350]()

## Configuration and Options

Frontend integration behavior can be controlled through various configuration options and context managers.

### Integration Options

| Option | Purpose | Default |
|--------|---------|---------|
| `steal_weights` | Reuse PyTorch parameter memory | `True` |
| `use_example_input_shapes` | Use example shapes vs FakeTensor | `False` |
| `fail_on_unsupport` | Raise error on unsupported ops | `True` |

### Warning System

The frontend includes a warning system to alert users about unsupported features or behavioral differences:

```python
warnings.warn_once("hidet: batch_norm training=True is not supported, treat it as training=False.")
```

Sources: [python/hidet/graph/frontend/torch/interpreter.py:29-57](), [python/hidet/graph/frontend/torch/dynamo_config.py:1-50]()

---

