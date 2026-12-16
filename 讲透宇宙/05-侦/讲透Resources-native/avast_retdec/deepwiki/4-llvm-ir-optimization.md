<!-- source: DeepWiki mcp.deepwiki.com · repo avast/retdec · page 4 LLVM IR Optimization · fetched 2026-11-16 -->

# LLVM IR Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/bin2llvmir/optimizations/param_return/param_return.h](include/retdec/bin2llvmir/optimizations/param_return/param_return.h)
- [include/retdec/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.h](include/retdec/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.h)
- [include/retdec/bin2llvmir/providers/abi/abi.h](include/retdec/bin2llvmir/providers/abi/abi.h)
- [src/bin2llvmir/optimizations/param_return/param_return.cpp](src/bin2llvmir/optimizations/param_return/param_return.cpp)
- [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp](src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp)
- [src/bin2llvmir/providers/abi/abi.cpp](src/bin2llvmir/providers/abi/abi.cpp)
- [src/bin2llvmir/providers/calling_convention/x64/x64_conv.cpp](src/bin2llvmir/providers/calling_convention/x64/x64_conv.cpp)
- [tests/bin2llvmir/optimizations/param_return/param_return_tests.cpp](tests/bin2llvmir/optimizations/param_return/param_return_tests.cpp)

</details>



This page documents the LLVM IR optimization phase in RetDec's decompilation pipeline. After a binary is parsed and translated to LLVM IR, a series of custom optimization passes are applied to transform the low-level, machine-like IR into a form suitable for high-level code generation. This phase is critical for recovering function signatures, variable types, and control flow structures.

For details on the initial IR generation, see page [3] and [3.2]. For high-level code generation, see page [5].


## Overview of LLVM IR Optimization

RetDec's LLVM IR optimization phase consists of a sequence of custom passes that incrementally raise the abstraction level of the IR. The main goals are:

- Recovering stack/local variables
- Inferring function parameters and return types
- Reconstructing control flow
- Propagating type information
- Cleaning up stack pointer and redundant operations

### Diagram: LLVM IR Optimization Pipeline

```mermaid
flowchart TB
    subgraph "LLVMIR_Optimization_Pipeline"
        "InitialLLVMIR"["Initial LLVM IR (machine-like)"]
        "StackPointerOpsRemove"["StackPointerOpsRemove (stack pointer cleanup)"]
        "ParamReturn"["ParamReturn (parameter/return analysis)"]
        "TypeRecovery"["Type Recovery"]
        "ControlFlowReconstruction"["Control Flow Reconstruction"]
        "HighLevelIR"["High-level LLVM IR"]
        
        "InitialLLVMIR" --> "StackPointerOpsRemove"
        "StackPointerOpsRemove" --> "ParamReturn"
        "ParamReturn" --> "TypeRecovery"
        "TypeRecovery" --> "ControlFlowReconstruction"
        "ControlFlowReconstruction" --> "HighLevelIR"
    end
```
Sources: [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp:1-203](), [src/bin2llvmir/optimizations/param_return/param_return.cpp:1-1244](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:1-146]()


## Main Optimization Passes

RetDec applies several custom passes to the LLVM IR. The most important are:

### 1. Stack Pointer Operations Removal

The `StackPointerOpsRemove` pass removes unnecessary stack pointer operations and cleans up stack pointer stores that are artifacts of the original machine code.

**Key class:** `StackPointerOpsRemove`  
**File:** `src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp`

#### Diagram: Stack Pointer Operation Removal

```mermaid
flowchart TD
    "StackPointerOpsRemove.run()"["StackPointerOpsRemove::run()"]
    "removeStackPointerStores()"["removeStackPointerStores()"]
    "removePreservationStores()"["removePreservationStores()"]

    "StackPointerOpsRemove.run()" --> "removeStackPointerStores()"
    "StackPointerOpsRemove.run()" --> "removePreservationStores()"
```
Sources: [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp:60-199](), [include/retdec/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.h:19-35]()

---

### 2. Parameter and Return Analysis

The `ParamReturn` pass is responsible for recovering function parameters and return values. It analyzes data flow, calling conventions, debug info, demangled names, and library type information to infer accurate function signatures.

**Key class:** `ParamReturn`  
**File:** `src/bin2llvmir/optimizations/param_return/param_return.cpp`

#### Diagram: ParamReturn Pass Data Flow

```mermaid
flowchart TD
    "ParamReturn.runOnModule()"["ParamReturn::runOnModule()"]
    "collectAllCalls()"["collectAllCalls()"]
    "filterCalls()"["filterCalls()"]
    "propagateWrapped()"["propagateWrapped()"]
    "applyToIr()"["applyToIr()"]

    "ParamReturn.runOnModule()" --> "collectAllCalls()"
    "collectAllCalls()" --> "filterCalls()"
    "filterCalls()" --> "propagateWrapped()"
    "propagateWrapped()" --> "applyToIr()"
```
Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:53-109](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:31-140]()

---

### 3. Type Recovery

Type recovery is performed as part of parameter/return analysis and other passes. It uses usage patterns, debug info, demangled names, and ABI information to infer types for variables and function signatures.

**Relevant code:**  
- `ParamReturn::extractType()`  
- `ParamReturn::modifyType()`

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:808-924]()

---

### 4. Control Flow and Data Flow Analysis

Control flow and data flow analyses are used to reconstruct high-level control structures and track variable usage. These analyses are integrated into the parameter/return analysis and other passes.

**Relevant code:**  
- `ReachingDefinitionsAnalysis` (used in `ParamReturn`)
- Data flow tracking in `ParamReturn::collectAllCalls()`

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:96]()


## Implementation Details

### ParamReturn: Function Parameter and Return Value Analysis

The `ParamReturn` class is the main entry point for parameter and return value analysis. It is implemented as an LLVM `ModulePass` and orchestrates the following steps:

1. **Call Collection:** Scans the module for all function calls and creates a `DataFlowEntry` for each function or call target.
2. **Data Extraction:** Gathers extra data from debug info, demangled names, configuration, and library type info.
3. **Filtering:** Applies calling convention-specific filters to distinguish real parameters from incidental memory/register usage.
4. **Wrapper Propagation:** Propagates parameter/return info from wrapper functions (e.g., PLT stubs) to the actual library functions.
5. **IR Modification:** Updates the LLVM IR to reflect the recovered function signatures and argument types.

#### Diagram: ParamReturn Class and Data Flow

```mermaid
flowchart TD
    "ParamReturn"["ParamReturn (ModulePass)"]
    "collectAllCalls()"["collectAllCalls()"]
    "createDataFlowEntry()"["createDataFlowEntry()"]
    "filterCalls()"["filterCalls()"]
    "propagateWrapped()"["propagateWrapped()"]
    "applyToIr()"["applyToIr()"]

    "ParamReturn" --> "collectAllCalls()"
    "collectAllCalls()" --> "createDataFlowEntry()"
    "ParamReturn" --> "filterCalls()"
    "ParamReturn" --> "propagateWrapped()"
    "ParamReturn" --> "applyToIr()"
```
Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:53-109](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:31-140]()

#### Data Sources Used in ParamReturn

| Data Source                  | Code Entity / Provider                | Usage in Analysis                        |
|------------------------------|---------------------------------------|------------------------------------------|
| Reaching Definitions         | `ReachingDefinitionsAnalysis`         | Tracks variable definitions/uses         |
| Debug Information            | `DebugFormatProvider`                 | Provides original function signatures    |
| Demangler                    | `DemanglerProvider`                   | Recovers C++/mangled function signatures |
| ABI Information              | `AbiProvider` / `Abi`                 | Determines calling conventions           |
| Config Settings              | `ConfigProvider`                      | User-supplied overrides                  |
| Library Type Information     | `LtiProvider`                         | Known library function signatures        |

Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:187-352](), [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:31-140]()

---

### Calling Convention and ABI Handling

RetDec supports multiple calling conventions and architectures. The ABI and calling convention are determined using the `AbiProvider` and `CallingConvention` classes. This affects how parameters and return values are identified.

#### Diagram: ABI and Calling Convention Selection

```mermaid
flowchart TD
    "AbiProvider::addAbi()"["AbiProvider::addAbi()"]
    "Abi"["Abi"]
    "CallingConvention"["CallingConvention"]
    "Config"["Config"]

    "AbiProvider::addAbi()" --> "Abi"
    "Abi" --> "CallingConvention"
    "Abi" --> "Config"
```
Sources: [src/bin2llvmir/providers/abi/abi.cpp:262-287](), [src/bin2llvmir/providers/calling_convention/x64/x64_conv.cpp:16-32](), [include/retdec/bin2llvmir/providers/abi/abi.h:26-157]()

---

### PLT Wrapper and Library Function Integration

For dynamically-linked functions (e.g., via the Procedure Linkage Table), RetDec:

- Detects wrapper functions (PLT stubs)
- Propagates parameter/return info from the wrapper to the real function
- Connects wrappers so that calls are redirected with correct signatures

#### Diagram: PLT Wrapper Propagation

```mermaid
flowchart TD
    "getWrapper()"["ParamReturn::getWrapper()"]
    "propagateWrapped()"["ParamReturn::propagateWrapped()"]
    "connectWrappers()"["ParamReturn::connectWrappers()"]
    "applyToIr()"["ParamReturn::applyToIr()"]

    "getWrapper()" --> "propagateWrapped()"
    "propagateWrapped()" --> "connectWrappers()"
    "connectWrappers()" --> "applyToIr()"
```
Sources: [include/retdec/bin2llvmir/optimizations/param_return/param_return.h:93-124](), [src/bin2llvmir/optimizations/param_return/param_return.cpp:926-1190]()


## Example Transformations

The following examples illustrate the effect of RetDec's LLVM IR optimization passes.

### Example: Stack Variable Recovery

**Before:**
```
%stack_offset = add i32 %esp, -8
store i32 123, i32* %stack_offset
%val = load i32, i32* %stack_offset
```
**After:**
```
%local_var = alloca i32
store i32 123, i32* %local_var
%val = load i32, i32* %local_var
```
Sources: [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp:69-106]()

---

### Example: Function Parameter Recovery

**Before:**
```
define void @function() {
  %stack_-4 = alloca i32
  %stack_-8 = alloca i32
  store i32 123, i32* %stack_-4
  store i32 456, i32* %stack_-8
  %func_ptr = bitcast i32* @global to void()*
  call void %func_ptr()
  ret void
}
```
**After:**
```
define void @function() {
  %stack_-4 = alloca i32
  %stack_-8 = alloca i32
  store i32 123, i32* %stack_-4
  store i32 456, i32* %stack_-8
  %func_ptr = bitcast i32* @global to void()*
  %arg1 = load i32, i32* %stack_-8
  %arg2 = load i32, i32* %stack_-4
  %typed_func = bitcast void ()* %func_ptr to void (i32, i32)*
  call void %typed_func(i32 %arg1, i32 %arg2)
  ret void
}
```
Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:990-1075]()

---

### Example: Return Value Recovery

**Before:**
```
define void @function() {
  %result = call void @library_func()
  %eax = load i32, i32* @eax
  ret void
}
```
**After:**
```
define i32 @function() {
  %result = call i32 @library_func()
  store i32 %result, i32* @eax
  %return_val = load i32, i32* @eax
  ret i32 %return_val
}
```
Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:990-1075]()


## Integration with LLVM Optimization Pipeline

RetDec's custom passes are run before standard LLVM optimization passes. This ensures that the IR is in a high-level, analyzable form before further simplification and code generation.

### Diagram: Optimization Pass Integration

```mermaid
flowchart TD
    "InitialLLVMIR"["Initial LLVM IR"]
    "RetDecCustomPasses"["RetDec Custom Passes"]
    "LLVMStandardPasses"["LLVM Standard Passes"]
    "OptimizedLLVMIR"["Optimized LLVM IR"]

    "InitialLLVMIR" --> "RetDecCustomPasses"
    "RetDecCustomPasses" --> "LLVMStandardPasses"
    "LLVMStandardPasses" --> "OptimizedLLVMIR"
```
Sources: [src/bin2llvmir/optimizations/param_return/param_return.cpp:1-1244](), [src/bin2llvmir/optimizations/stack_pointer_ops/stack_pointer_ops.cpp:1-203]()


## Performance Considerations

The optimization process has been refined over time to improve both speed and quality:
- Register localization (transforming global variables to local variables) speeds up decompilation by about 20% on average
- Parameter and return analysis has been optimized to handle large binaries efficiently
- Signature matching for common libraries reduces the need for complex analysis

Sources: [CHANGELOG.md:104-106](), [CHANGELOG.md:119]()

This comprehensive set of optimization passes turns the low-level LLVM IR derived from machine code into a form that can be effectively translated into human-readable high-level language code, completing a crucial step in the decompilation process.

---

