<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page TensorRT Subgraph Extraction · fetched 2026-11-17 -->

# TensorRT Subgraph Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.cu](paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.cu)
- [paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.h](paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.h)
- [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc](paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc)
- [python/paddle/tensorrt/__init__.py](python/paddle/tensorrt/__init__.py)
- [python/paddle/tensorrt/converter.py](python/paddle/tensorrt/converter.py)
- [python/paddle/tensorrt/converter_utils.py](python/paddle/tensorrt/converter_utils.py)
- [python/paddle/tensorrt/export.py](python/paddle/tensorrt/export.py)
- [python/paddle/tensorrt/impls/activation.py](python/paddle/tensorrt/impls/activation.py)
- [python/paddle/tensorrt/impls/common.py](python/paddle/tensorrt/impls/common.py)
- [python/paddle/tensorrt/impls/conv.py](python/paddle/tensorrt/impls/conv.py)
- [python/paddle/tensorrt/impls/creation.py](python/paddle/tensorrt/impls/creation.py)
- [python/paddle/tensorrt/impls/linalg.py](python/paddle/tensorrt/impls/linalg.py)
- [python/paddle/tensorrt/impls/manipulation.py](python/paddle/tensorrt/impls/manipulation.py)
- [python/paddle/tensorrt/impls/math.py](python/paddle/tensorrt/impls/math.py)
- [python/paddle/tensorrt/impls/norm.py](python/paddle/tensorrt/impls/norm.py)
- [python/paddle/tensorrt/impls/ops.py](python/paddle/tensorrt/impls/ops.py)
- [python/paddle/tensorrt/impls/others.py](python/paddle/tensorrt/impls/others.py)
- [python/paddle/tensorrt/impls/pooling.py](python/paddle/tensorrt/impls/pooling.py)
- [python/paddle/tensorrt/impls/search.py](python/paddle/tensorrt/impls/search.py)
- [python/paddle/tensorrt/util.py](python/paddle/tensorrt/util.py)
- [test/tensorrt/CMakeLists.txt](test/tensorrt/CMakeLists.txt)
- [test/tensorrt/get_program.py](test/tensorrt/get_program.py)
- [test/tensorrt/tensorrt_test_base.py](test/tensorrt/tensorrt_test_base.py)
- [test/tensorrt/test_converter_activation.py](test/tensorrt/test_converter_activation.py)
- [test/tensorrt/test_converter_attribute.py](test/tensorrt/test_converter_attribute.py)
- [test/tensorrt/test_converter_common.py](test/tensorrt/test_converter_common.py)
- [test/tensorrt/test_converter_conv.py](test/tensorrt/test_converter_conv.py)
- [test/tensorrt/test_converter_creation.py](test/tensorrt/test_converter_creation.py)
- [test/tensorrt/test_converter_input.py](test/tensorrt/test_converter_input.py)
- [test/tensorrt/test_converter_manipulation.py](test/tensorrt/test_converter_manipulation.py)
- [test/tensorrt/test_converter_math.py](test/tensorrt/test_converter_math.py)
- [test/tensorrt/test_converter_model_bert.py](test/tensorrt/test_converter_model_bert.py)
- [test/tensorrt/test_converter_model_dummy.py](test/tensorrt/test_converter_model_dummy.py)
- [test/tensorrt/test_converter_model_resnet50.py](test/tensorrt/test_converter_model_resnet50.py)
- [test/tensorrt/test_converter_norm.py](test/tensorrt/test_converter_norm.py)
- [test/tensorrt/test_converter_ops.py](test/tensorrt/test_converter_ops.py)
- [test/tensorrt/test_converter_others.py](test/tensorrt/test_converter_others.py)
- [test/tensorrt/test_converter_pooling.py](test/tensorrt/test_converter_pooling.py)
- [test/tensorrt/test_converter_search.py](test/tensorrt/test_converter_search.py)
- [test/tensorrt/test_export.py](test/tensorrt/test_export.py)

</details>



## Purpose and Scope

This document describes the TensorRT subgraph extraction system in PaddlePaddle, which identifies and partitions portions of a PIR program that can be accelerated using NVIDIA TensorRT. The extraction process analyzes operations in a PIR program, marks compatible operations, and groups them into subgraphs that will be converted into TensorRT engines.

For information about the actual conversion of extracted subgraphs to TensorRT engines, see [TensorRT Operator Converters](#6.3.2). For the high-level inference API and configuration, see [TensorRT Integration](#6.3).

## Extraction Pipeline Overview

The TensorRT subgraph extraction process consists of two main phases executed as PIR passes:

```mermaid
graph TB
    Input["PIR Program<br/>(pir::Program)"]
    Marker["Op Marker Pass<br/>(trt_op_marker_pass)"]
    Extract["Subgraph Extract Pass<br/>(trt_sub_graph_extract_pass)"]
    Output["Partitioned Program<br/>(with group ops)"]
    
    Input --> Marker
    Marker --> Extract
    Extract --> Output
    
    subgraph "Phase 1: Marking"
        Marker
        MarkerDetail["Sets __l_trt__ attribute<br/>on compatible ops"]
        Marker -.-> MarkerDetail
    end
    
    subgraph "Phase 2: Extraction"
        Extract
        ExtractDetail["Groups marked ops into<br/>cinn_op.group or builtin.group"]
        Extract -.-> ExtractDetail
    end
```

**Sources:** [python/paddle/tensorrt/util.py:89-151](), [python/paddle/tensorrt/converter.py:614-625]()

## Op Marking Phase

The op marking phase is implemented in the `trt_op_marker_pass`, which analyzes each operation in the program and sets a boolean attribute `__l_trt__` (exposed as `kCanRunTrtAttr` in code) to indicate TensorRT compatibility.

### Marker Pass Architecture

```mermaid
graph LR
    subgraph "Pattern-Based Marking"
        OpRewritePattern["pir::OpRewritePattern&lt;OpType&gt;"]
        MatchAndRewrite["MatchAndRewrite()"]
        
        OpRewritePattern --> MatchAndRewrite
    end
    
    subgraph "Operation Classes"
        GeneralPattern["DEFINE_GENERAL_PATTERN<br/>(simple ops)"]
        ReducePattern["ReduceCommonOpPattern<br/>(reduce ops)"]
        ElementwisePattern["ElementwiseCommonOpPattern<br/>(elementwise ops)"]
        CustomPattern["Custom patterns<br/>(complex validation)"]
        
        GeneralPattern --> OpRewritePattern
        ReducePattern --> OpRewritePattern
        ElementwisePattern --> OpRewritePattern
        CustomPattern --> OpRewritePattern
    end
    
    subgraph "Validation Logic"
        CheckAttr["Check attributes"]
        CheckDtype["Check data types"]
        CheckShape["Check tensor shapes"]
        CheckVersion["Check TensorRT version"]
        
        MatchAndRewrite --> CheckAttr
        MatchAndRewrite --> CheckDtype
        MatchAndRewrite --> CheckShape
        MatchAndRewrite --> CheckVersion
    end
    
    Result["Set __l_trt__ = true"]
    CheckAttr --> Result
    CheckDtype --> Result
    CheckShape --> Result
    CheckVersion --> Result
```

**Sources:** [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:35-48](), [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:133-193]()

### Pattern Categories

The marker pass implements different pattern categories for different operation types:

| Pattern Type | Description | Example Operations |
|-------------|-------------|-------------------|
| **General Pattern** | Simple ops with minimal validation | `pd_op.relu`, `pd_op.tanh`, `pd_op.add`, `pd_op.matmul` |
| **Reduce Pattern** | Reduction ops with axis/keepdim checks | `pd_op.max`, `pd_op.min`, `pd_op.mean`, `pd_op.sum` |
| **Elementwise Pattern** | Binary ops with dtype validation | `pd_op.multiply`, `pd_op.divide`, `pd_op.subtract` |
| **Custom Pattern** | Complex validation logic | `pd_op.pool2d`, `pd_op.conv2d`, `pd_op.transpose` |

**Sources:** [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:50-131](), [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:203-271]()

### Marking Criteria Examples

#### Simple Operations (General Pattern)

For straightforward operations like activations and basic math, the pattern simply checks if the attribute is already set and sets it to `true`:

```mermaid
graph TD
    Op["Operation<br/>(e.g., pd_op.relu)"]
    HasAttr{"Has __l_trt__<br/>already?"}
    IsTrue{"Attr value<br/>is true?"}
    SetAttr["Set __l_trt__ = true"]
    Skip["Skip (no change)"]
    
    Op --> HasAttr
    HasAttr -->|Yes| IsTrue
    HasAttr -->|No| SetAttr
    IsTrue -->|Yes| Skip
    IsTrue -->|No| SetAttr
```

**Sources:** [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:35-48](), [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:50-69]()

#### Reduction Operations

Reduction operations have additional validation requirements:

```mermaid
graph TD
    Op["Reduce Operation<br/>(pd_op.max/min/mean)"]
    HasKeepdim{"Has 'keepdim'<br/>attribute?"}
    CheckDtype{"Input dtype is<br/>int32/int64/float32/float64?"}
    SetAttr["Set __l_trt__ = true"]
    Reject["Do not mark<br/>for TensorRT"]
    
    Op --> HasKeepdim
    HasKeepdim -->|No| Reject
    HasKeepdim -->|Yes| CheckDtype
    CheckDtype -->|Yes| SetAttr
    CheckDtype -->|No| Reject
```

**Sources:** [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:133-193](), [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:196-201]()

#### Pool2d Operation

The `pd_op.pool2d` operation has complex validation logic including padding checks and precision considerations:

```mermaid
graph TD
    Op["pd_op.pool2d"]
    CheckFormat{"data_format is<br/>NCHW?"}
    CheckType{"pooling_type is<br/>max or avg?"}
    CheckPadding{"Padding validation"}
    CheckPrecision{"Meets precision<br/>requirements?"}
    SetAttr["Set __l_trt__ = true"]
    Reject["Reject"]
    
    Op --> CheckFormat
    CheckFormat -->|No| Reject
    CheckFormat -->|Yes| CheckType
    CheckType -->|No| Reject
    CheckType -->|Yes| CheckPadding
    CheckPadding -->|Fail| Reject
    CheckPadding -->|Pass| CheckPrecision
    CheckPrecision -->|Pass| SetAttr
    CheckPrecision -->|Fail| Reject
```

Specific validation checks include:
- Padding size must be less than 2
- For exclusive average pooling, kernel size must be greater than padding size
- Input height/width conditions to avoid precision issues with certain padding configurations

**Sources:** [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:348-462]()

#### Elementwise Operations

Elementwise operations check for unsupported data types:

```mermaid
graph TD
    Op["Elementwise Op<br/>(multiply/divide/subtract)"]
    CheckBool{"Either input<br/>is bool?"}
    CheckInt32{"For pow op,<br/>input is int32?"}
    SetAttr["Set __l_trt__ = true"]
    Reject["Reject"]
    
    Op --> CheckBool
    CheckBool -->|Yes| Reject
    CheckBool -->|No| CheckInt32
    CheckInt32 -->|Yes| Reject
    CheckInt32 -->|No| SetAttr
```

**Sources:** [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:203-271]()

## Subgraph Extraction Phase

After operations are marked, the `trt_sub_graph_extract_pass` groups contiguous marked operations into subgraphs. The pass creates `cinn_op.group` or `builtin.group` operations that encapsulate these subgraphs.

### Extraction Process

```mermaid
graph TB
    Start["PIR Program with<br/>marked operations"]
    Scan["Scan operations<br/>sequentially"]
    CheckMarked{"Operation has<br/>__l_trt__ = true?"}
    AddToGroup["Add to current<br/>subgraph"]
    CreateGroup["Create new group<br/>if needed"]
    FinalizeGroup["Finalize current<br/>subgraph"]
    NextOp["Move to next<br/>operation"]
    GroupOp["Create cinn_op.group<br/>or builtin.group"]
    End["Output partitioned<br/>program"]
    
    Start --> Scan
    Scan --> CheckMarked
    CheckMarked -->|Yes| AddToGroup
    CheckMarked -->|No| FinalizeGroup
    AddToGroup --> CreateGroup
    CreateGroup --> NextOp
    FinalizeGroup --> GroupOp
    GroupOp --> NextOp
    NextOp --> CheckMarked
    NextOp --> End
```

The extraction pass respects operation dependencies and ensures that:
- All inputs to a grouped operation are either external inputs or outputs from operations within the same group
- Operations are grouped to maximize TensorRT coverage while respecting the minimum subgraph size constraint

**Sources:** [python/paddle/tensorrt/util.py:154-159](), [python/paddle/tensorrt/converter.py:94-129]()

## Integration with Conversion Pipeline

The marked and extracted subgraphs are processed by the conversion system:

```mermaid
graph TB
    subgraph "run_pir_pass()"
        MarkerPass["trt_op_marker_pass"]
        ConstFold["constant_folding_pass"]
        DeadCode["dead_code_elimination_pass"]
        Conv2dAddFuse["conv2d_add_fuse_pass"]
        MarkerPass2["trt_op_marker_pass<br/>(for fused ops)"]
        
        MarkerPass --> ConstFold
        ConstFold --> DeadCode
        DeadCode --> Conv2dAddFuse
        Conv2dAddFuse --> MarkerPass2
    end
    
    subgraph "run_trt_partition()"
        ExtractPass["trt_sub_graph_extract_pass"]
    end
    
    subgraph "convert_program_to_trt()"
        FindGroups["Find group operations"]
        ConvertSubgraph["convert_subgraph_to_trt()"]
        ReplaceOp["Replace group with<br/>pd_op.tensorrt_engine"]
        
        FindGroups --> ConvertSubgraph
        ConvertSubgraph --> ReplaceOp
    end
    
    MarkerPass2 --> ExtractPass
    ExtractPass --> FindGroups
```

**Sources:** [python/paddle/tensorrt/util.py:89-151](), [python/paddle/tensorrt/util.py:154-159](), [python/paddle/tensorrt/converter.py:614-645]()

### Subgraph Identification

The converter identifies extracted subgraphs by iterating through operations in the global block and finding `cinn_op.group` or `builtin.group` operations:

```mermaid
graph LR
    Program["PIR Program"]
    GlobalBlock["program.global_block()"]
    IterateOps["Iterate ops"]
    CheckName{"op.name() ==<br/>'cinn_op.group' or<br/>'builtin.group'?"}
    ConvertGroup["convert_subgraph_to_trt()"]
    CreateEngine["Create pd_op.tensorrt_engine"]
    ReplaceUses["replace_all_uses_with()"]
    RemoveOp["program.global_block().remove_op()"]
    
    Program --> GlobalBlock
    GlobalBlock --> IterateOps
    IterateOps --> CheckName
    CheckName -->|Yes| ConvertGroup
    CheckName -->|No| IterateOps
    ConvertGroup --> CreateEngine
    CreateEngine --> ReplaceUses
    ReplaceUses --> RemoveOp
```

**Sources:** [python/paddle/tensorrt/converter.py:614-625]()

### Group Operation Structure

Each group operation encapsulates a subgraph with its own block containing the operations:

```mermaid
graph TB
    GroupOp["cinn_op.group or<br/>builtin.group"]
    Block["Block (operations)"]
    Inputs["Input Values"]
    Outputs["Output Values"]
    Ops["Operations<br/>(pd_op.*)"]
    YieldOp["cf.yield"]
    
    GroupOp --> Block
    GroupOp --> Inputs
    GroupOp --> Outputs
    Block --> Ops
    Ops --> YieldOp
```

The converter uses `find_graph_inputs_outputs()` to identify the inputs and outputs of each subgraph by analyzing value dependencies:

- **Input values**: Values that are in `all_values` but not in `output_values` (defined outside the group)
- **Output values**: Values that have a use by `cf.yield` operation

**Sources:** [python/paddle/tensorrt/converter.py:94-129]()

## Configuration and Control

### Disabling Operations

Operations can be prevented from entering TensorRT through configuration:

| Method | Description | Code Reference |
|--------|-------------|----------------|
| `disable_ops` | List of operation names to exclude | [python/paddle/tensorrt/export.py:237]() |
| `forbid_op_lower_trt()` | Programmatically set `__l_trt__ = false` | [python/paddle/tensorrt/util.py:162-167]() |
| `min_subgraph_size` | Minimum operations required in subgraph | [python/paddle/tensorrt/export.py:235]() |

**Sources:** [python/paddle/tensorrt/export.py:231-279](), [python/paddle/tensorrt/util.py:162-173]()

### Minimum Subgraph Size

The `min_subgraph_size` parameter (default 3) controls the minimum number of operations required for a subgraph to be offloaded to TensorRT. This prevents the overhead of TensorRT engine creation for trivial subgraphs.

**Sources:** [python/paddle/tensorrt/export.py:235]()

## Builtin Operations

Special handling exists for `builtin.split` and `builtin.combine` operations. These are marker operations that facilitate conversion but do not themselves enter TensorRT subgraphs:

```mermaid
graph LR
    CombineOp["builtin.combine"]
    PdOp["pd_op.concat"]
    SplitOp["builtin.split"]
    
    Inputs["Multiple inputs"] --> CombineOp
    CombineOp --> PdOp
    PdOp --> SplitOp
    SplitOp --> Outputs["Multiple outputs"]
    
    Note["Marked if pd_op is marked<br/>but don't create subgraph"]
    CombineOp -.-> Note
    SplitOp -.-> Note
```

The `mark_builtin_op()` function propagates the `__l_trt__` attribute from the actual operation to its associated builtin operations:

**Sources:** [python/paddle/tensorrt/util.py:222-241](), [python/paddle/tensorrt/converter.py:240-274]()

---

