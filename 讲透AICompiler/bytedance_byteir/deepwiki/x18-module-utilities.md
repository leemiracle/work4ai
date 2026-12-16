<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Module Utilities · fetched 2026-11-17 -->

# Module Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir-c/Translation.h](compiler/include/byteir-c/Translation.h)
- [compiler/include/byteir/Utils/ModuleUtils.h](compiler/include/byteir/Utils/ModuleUtils.h)
- [compiler/lib/CAPI/Translation.cpp](compiler/lib/CAPI/Translation.cpp)
- [compiler/lib/Utils/ModuleUtils.cpp](compiler/lib/Utils/ModuleUtils.cpp)
- [compiler/python/ByteIRModules.cpp](compiler/python/ByteIRModules.cpp)
- [compiler/python/test/api/test_py_api.py](compiler/python/test/api/test_py_api.py)
- [compiler/test/Utils/testMergeTwoModulesCase2.mlir](compiler/test/Utils/testMergeTwoModulesCase2.mlir)
- [compiler/test/Utils/testMergeTwoModulesCase2_1.mlir](compiler/test/Utils/testMergeTwoModulesCase2_1.mlir)

</details>



## Purpose and Scope

Module Utilities provide functionality for merging two MLIR modules into a single combined module. This capability is essential for model composition, pipeline construction, and combining separately compiled units. The primary API exposed is `mergeTwoModules`, which intelligently connects outputs from one module to inputs of another module based on either tensor names (via `byteir.entry_point` attributes) or explicit index mappings.

For information about module translation (PTX, LLVM IR/BC, Byre serialization), see [Translation APIs](#4.4.1).

**Sources:** [compiler/include/byteir/Utils/ModuleUtils.h:1-52]()

## API Layers

The module merging functionality is exposed through three API layers: C++, C, and Python, providing flexibility for different integration scenarios.

### API Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        PyAPI["byteir.merge_two_modules()"]
    end
    
    subgraph "C API Layer"
        CAPI["byteirMergeTwoModules(module0, module1, mappingData, mappingLength)"]
    end
    
    subgraph "C++ Implementation Layer"
        CPP_NAME["mergeTwoModulesByNameOrOrder(module0, module1)"]
        CPP_MAP["mergeTwoModulesByMapping(module0, module1, mapping)"]
    end
    
    subgraph "Core Logic"
        MERGE["mergeTwoModules()"]
        RENAME["renameAndCloneFuncToNewModule()"]
        GET_TYPES["getMainFuncArgumentTypes()"]
        GET_NAMES["getMainFuncInputNames()"]
    end
    
    PyAPI --> CAPI
    CAPI --> CPP_NAME
    CAPI --> CPP_MAP
    CPP_NAME --> MERGE
    CPP_MAP --> MERGE
    MERGE --> RENAME
    MERGE --> GET_TYPES
    MERGE --> GET_NAMES
```

**Sources:** [compiler/include/byteir/Utils/ModuleUtils.h:1-52](), [compiler/lib/CAPI/Translation.cpp:169-182](), [compiler/python/ByteIRModules.cpp:302-316]()

## C++ API

The C++ API provides two functions for different merging scenarios.

### Function Signatures

| Function | Parameters | Return Type | Description |
|----------|------------|-------------|-------------|
| `mergeTwoModulesByNameOrOrder` | `ModuleOp module0, ModuleOp module1` | `OwningOpRef<ModuleOp>` | Merges modules automatically based on entry point names or argument order |
| `mergeTwoModulesByMapping` | `ModuleOp module0, ModuleOp module1, ArrayRef<int64_t> mapping` | `OwningOpRef<ModuleOp>` | Merges modules with explicit output-to-input mapping |

Both functions return `nullptr` on failure and emit error messages to `llvm::errs()`.

### Entry Point Attribute

The `byteir.entry_point` attribute is a `DictionaryAttr` that contains input and output tensor names:

```
{
  inputs = ["input0", "input1", ...],
  outputs = ["output0", "output1", ...]
}
```

This attribute is accessed via the constant `getByteIREntryPointName()` which returns `"byteir.entry_point"`.

**Sources:** [compiler/include/byteir/Utils/ModuleUtils.h:29-48](), [compiler/lib/Utils/ModuleUtils.cpp:197-314]()

## C and Python APIs

### C API

The C API wrapper consolidates both merging strategies into a single function:

```c
MlirModule byteirMergeTwoModules(MlirModule module0,
                                 MlirModule module1,
                                 const void *mappingData,
                                 size_t mappingLength);
```

- If `mappingLength == 0`, uses name/order-based merging
- If `mappingLength > 0`, uses explicit mapping with provided array

**Sources:** [compiler/include/byteir-c/Translation.h:47-50](), [compiler/lib/CAPI/Translation.cpp:169-182]()

### Python API

The Python binding exposes:

```python
def merge_two_modules(module0: ir.Module, 
                      module1: ir.Module,
                      mapping: List[int] = []) -> ir.Module
```

The function raises a `ValueError` if merging fails.

**Sources:** [compiler/python/ByteIRModules.cpp:302-316]()

## Merging Strategies

### Module Merging Decision Flow

```mermaid
graph TB
    START["merge_two_modules(module0, module1, mapping)"]
    CHECK_MAPPING{"mappingLength > 0?"}
    CHECK_EP{"Both modules have<br/>byteir.entry_point?"}
    NAME_MERGE["Name-based merging:<br/>Match output names to input names"]
    ORDER_MERGE["Order-based merging:<br/>Connect outputs[i] to inputs[i]"]
    EXPLICIT_MERGE["Explicit mapping:<br/>Use provided mapping array"]
    ERROR["Return nullptr/<br/>raise ValueError"]
    
    START --> CHECK_MAPPING
    CHECK_MAPPING -- "Yes" --> EXPLICIT_MERGE
    CHECK_MAPPING -- "No" --> CHECK_EP
    CHECK_EP -- "Both have" --> NAME_MERGE
    CHECK_EP -- "Neither has" --> ORDER_MERGE
    CHECK_EP -- "Only one has" --> ERROR
```

**Sources:** [compiler/lib/Utils/ModuleUtils.cpp:197-314]()

### Strategy 1: Name-Based Merging

When both modules have `byteir.entry_point` attributes, the merger matches output names from `module0` to input names in `module1`. 

**Matching Algorithm:**
1. Extract output names from `module0.entry_point.outputs`
2. Extract input names from `module1.entry_point.inputs`
3. For each output in `module0`, find matching input in `module1` by name
4. Build implicit mapping array with `-1` for unmatched outputs

**Requirements:**
- At least one name must match between outputs and inputs
- Matched tensors must have identical types

**Sources:** [compiler/lib/Utils/ModuleUtils.cpp:224-263]()

### Strategy 2: Order-Based Merging

When neither module has entry point attributes, outputs are connected to inputs by index order:
- `module0.output[0]` → `module1.input[0]`
- `module0.output[1]` → `module1.input[1]`
- etc.

This creates a sequential mapping: `[0, 1, 2, ..., n-1]` where `n` is the number of outputs in `module0`.

**Sources:** [compiler/lib/Utils/ModuleUtils.cpp:264-273]()

### Strategy 3: Explicit Mapping

The mapping array specifies output-to-input connections:
- `mapping[i] = j`: `module0.output[i]` → `module1.input[j]`
- `mapping[i] = -1`: `module0.output[i]` is a final output (not passed to `module1`)

**Constraints:**
- `mapping.size()` must equal number of outputs in `module0`
- At least one mapping entry must be ≥ 0
- Type checking: `module0.resultTypes[i]` must match `module1.argumentTypes[mapping[i]]`

**Sources:** [compiler/lib/Utils/ModuleUtils.cpp:115-193](), [compiler/lib/Utils/ModuleUtils.cpp:276-314]()

## Implementation Details

### Merging Process

The core merging logic follows this sequence:

```mermaid
graph TB
    START["mergeTwoModules(module0, module1, mapping)"]
    VALIDATE["Validate:<br/>- One function per module<br/>- Mapping length matches<br/>- Type compatibility"]
    CREATE["Create new ModuleOp"]
    CLONE0["renameAndCloneFuncToNewModule()<br/>→ __byteir__merge_model_0"]
    CLONE1["renameAndCloneFuncToNewModule()<br/>→ __byteir__merge_model_1"]
    MAIN["Create main function"]
    ARGS["Compute main argument types:<br/>getMainFuncArgumentTypes()"]
    RETS["Compute main result types:<br/>getMainFuncResultTypes()"]
    ENTRY["Create main entry block"]
    CALL0["Insert func.call to model_0"]
    CALL1_OPS["Build call operands for model_1:<br/>- Mapped from model_0 results<br/>- Unmapped from main arguments"]
    CALL1["Insert func.call to model_1"]
    RETURN_OPS["Build return operands:<br/>- Unmapped model_0 results<br/>- All model_1 results"]
    RETURN["Insert func.return"]
    UPDATE_EP["Update entry_point attributes:<br/>- Remove from cloned funcs<br/>- Add to main func"]
    
    START --> VALIDATE
    VALIDATE --> CREATE
    CREATE --> CLONE0
    CLONE0 --> CLONE1
    CLONE1 --> MAIN
    MAIN --> ARGS
    ARGS --> RETS
    RETS --> ENTRY
    ENTRY --> CALL0
    CALL0 --> CALL1_OPS
    CALL1_OPS --> CALL1
    CALL1 --> RETURN_OPS
    RETURN_OPS --> RETURN
    RETURN --> UPDATE_EP
```

**Sources:** [compiler/lib/Utils/ModuleUtils.cpp:115-194]()

### Function Naming

The implementation renames original functions to avoid conflicts:
- `module0` main function → `__byteir__merge_model_0` (private)
- `module1` main function → `__byteir__merge_model_1` (private)
- New function → `main` (public entry point)

The constants are defined at [compiler/lib/Utils/ModuleUtils.cpp:31-32]().

**Sources:** [compiler/lib/Utils/ModuleUtils.cpp:31-43]()

### Argument Type Computation

The merged module's main function argument types are computed as:

| Source | Included Arguments |
|--------|-------------------|
| `module0` | All arguments (index 0 to N-1) |
| `module1` | Only arguments not in mapping set |

Example: If `module0` has 2 args, `module1` has 3 args, and mapping is `[0, -1]`:
- Main args: `[module0.arg0, module0.arg1, module1.arg1, module1.arg2]`
- (`module1.arg0` is excluded because `mapping[0] = 0`)

**Sources:** [compiler/lib/Utils/ModuleUtils.cpp:45-56]()

### Result Type Computation

The merged module's main function result types are computed as:

| Source | Included Results |
|--------|-----------------|
| `module0` | Results where `mapping[i] = -1` |
| `module1` | All results |

Example: If mapping is `[0, -1]`:
- `module0.result[0]` is consumed by `module1` (not a final output)
- `module0.result[1]` becomes a final output
- All `module1` results become final outputs

**Sources:** [compiler/lib/Utils/ModuleUtils.cpp:81-92]()

## Usage Examples

### Example 1: Name-Based Merging

Test case showing automatic name matching:

```mlir
// module0
func.func @main(%arg0: tensor<f32>, %arg1: tensor<f32>) 
    -> (tensor<f32>, tensor<f32>)
    attributes {byteir.entry_point = {
        inputs = ["module0_input0", "module0_input1"], 
        outputs = ["x", "y"]
    }}

// module1
func.func @main(%arg0: tensor<f32>, %arg1: tensor<f32>) 
    -> tensor<f32>
    attributes {byteir.entry_point = {
        inputs = ["xx", "yy"], 
        outputs = ["module1_output"]
    }}
```

If called without explicit mapping, the merger attempts to match `["x", "y"]` with `["xx", "yy"]` by name. Since no names match, this would fail with an error.

**Sources:** [compiler/test/Utils/testMergeTwoModulesCase2.mlir:1-6](), [compiler/test/Utils/testMergeTwoModulesCase2_1.mlir:1-9]()

### Example 2: Explicit Mapping

Python test demonstrating explicit index mapping:

```python
# Load two modules
module0 = ir.Module.parse(open(path0, 'r').read(), context)
module1 = ir.Module.parse(open(path1, 'r').read(), context)

# Map module0.output[0] -> module1.input[0]
# Map module0.output[1] -> (unmapped, becomes final output)
module2 = byteir.merge_two_modules(module0, module1, [0, -1])
```

This creates a pipeline where:
- `module0`'s first output feeds `module1`'s first input
- `module0`'s second output bypasses `module1` and becomes a final output
- All remaining `module1` inputs come from new main function arguments
- All `module1` outputs become final outputs

**Sources:** [compiler/python/test/api/test_py_api.py:55-72]()

### Example 3: Sequential Pipeline

For a simple sequential pipeline without name attributes:

```python
# Connect all outputs to inputs in order
module0 = ir.Module.parse(...)  # outputs: [A, B, C]
module1 = ir.Module.parse(...)  # inputs: [A, B, C]
merged = byteir.merge_two_modules(module0, module1)  # Auto-mapping: [0, 1, 2]
```

This works when neither module has `byteir.entry_point` attributes and assumes outputs connect to inputs sequentially.

**Sources:** [compiler/python/test/api/test_py_api.py:36-53]()

## Integration with Translation Pipeline

Module merging is exposed alongside other translation utilities in the same C API and Python binding modules:

| Utility | Purpose |
|---------|---------|
| `byteirMergeTwoModules` | Combine two MLIR modules |
| `byteirTranslateToPTX` | Generate PTX from MLIR |
| `byteirTranslateToLLVMBC` | Generate LLVM bitcode |
| `byteirTranslateToLLVMIR` | Generate LLVM IR |
| `byteirSerializeByre` | Serialize to Byre format |
| `byteirDeserializeByre` | Deserialize from Byre format |

All utilities share the same C API header and Python binding module, providing a unified interface for module manipulation and code generation.

**Sources:** [compiler/include/byteir-c/Translation.h:1-57](), [compiler/lib/CAPI/Translation.cpp:1-183](), [compiler/python/ByteIRModules.cpp:175-416]()

---

