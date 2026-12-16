<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/stablehlo · page 4 Reference Interpreter · fetched 2026-11-17 -->

# Reference Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [docs/status.md](docs/status.md)
- [stablehlo/dialect/StablehloOps.td](stablehlo/dialect/StablehloOps.td)
- [stablehlo/reference/CMakeLists.txt](stablehlo/reference/CMakeLists.txt)
- [stablehlo/reference/Element.cpp](stablehlo/reference/Element.cpp)
- [stablehlo/reference/Element.h](stablehlo/reference/Element.h)
- [stablehlo/reference/Ops.cpp](stablehlo/reference/Ops.cpp)
- [stablehlo/reference/Ops.h](stablehlo/reference/Ops.h)
- [stablehlo/reference/Tensor.cpp](stablehlo/reference/Tensor.cpp)
- [stablehlo/reference/Tensor.h](stablehlo/reference/Tensor.h)
- [stablehlo/reference/Types.cpp](stablehlo/reference/Types.cpp)
- [stablehlo/tests/interpret/check.mlir](stablehlo/tests/interpret/check.mlir)
- [stablehlo/tests/interpret/printing.mlir](stablehlo/tests/interpret/printing.mlir)
- [stablehlo/tools/CMakeLists.txt](stablehlo/tools/CMakeLists.txt)
- [stablehlo/tools/StablehloLspServerMain.cpp](stablehlo/tools/StablehloLspServerMain.cpp)
- [stablehlo/tools/StablehloTranslateMain.cpp](stablehlo/tools/StablehloTranslateMain.cpp)

</details>



The StableHLO Reference Interpreter provides a canonical implementation of the semantics for StableHLO operations. It serves as the definitive reference for how StableHLO operations should behave, ensuring consistent execution across different compilers and platforms that implement StableHLO. This document explains the architecture, components, and usage of the Reference Interpreter.

For information about operation evaluation by the Reference Interpreter, see [Operation Evaluation](#4.2). For information about the tensor implementation used by the interpreter, see [Tensor Implementation](#4.1).

## Architecture Overview

The Reference Interpreter is designed around a few core abstractions that work together to evaluate StableHLO operations:

```mermaid
graph TD
    subgraph "Reference Interpreter Core"
        eval["eval(Region, InterpreterValue[], InterpreterFallback*, Process*, Scope*)"]
        scope["Scope"]
        element["Element"]
        tensor["Tensor"]
        value["InterpreterValue"]
    end
    
    subgraph "Operation Handlers"
        ops["Operation Implementation Functions<br>(absOp, addOp, etc.)"]
    end
    
    subgraph "Execution & Data Flow"
        process["Process"]
        token["Token"]
    end
    
    subgraph "Extension Mechanisms"
        fallback["InterpreterFallback"]
    end
    
    eval --> ops
    eval --> scope
    scope --> value
    value --> tensor
    value --> token
    tensor --> element
    ops --> tensor
    ops --> process
    ops --> token
    eval --> fallback
```

The main entry point for the Reference Interpreter is the `eval` function in `Ops.cpp`, which takes a MLIR region (containing StableHLO operations), input values, and execution context, then evaluates the operations and returns the results.

Sources: [stablehlo/reference/Ops.h:216-221](), [stablehlo/reference/Ops.cpp:348-367]()

## Core Components

### InterpreterValue

`InterpreterValue` is a container that can hold either a `Tensor` or a `Token`. It's used to represent the values that flow through a StableHLO program during execution.

```mermaid
classDiagram
    class InterpreterValue {
        +isTensor(): bool
        +isToken(): bool
        +get~Tensor~(): Tensor
        +get~Token~(): Token
    }
    
    InterpreterValue --> Tensor: may contain
    InterpreterValue --> Token: may contain
```

Sources: [stablehlo/reference/Value.h](), [stablehlo/reference/Value.cpp]()

### Tensor

The `Tensor` class is a central abstraction in the Reference Interpreter, representing an n-dimensional array of elements. It provides methods to access and modify individual elements, as well as to query metadata like shape and element type.

```mermaid
classDiagram
    class Tensor {
        +getType(): ShapedType
        +getRank(): int64_t
        +getShape(): Sizes
        +getNumElements(): int64_t
        +getElementType(): Type
        +get(Index): Element
        +set(Index, Element): void
    }
    
    class Element {
        +getType(): Type
        +getIntegerValue(): APInt
        +getBooleanValue(): bool
        +getFloatValue(): APFloat
        +getComplexValue(): complex~APFloat~
    }
    
    class Buffer {
        +getType(): ShapedType
        +getData(): ArrayRef~char~
        +getMutableData(): MutableArrayRef~char~
    }
    
    Tensor --> "1" Buffer: stores data in
    Tensor ..> Element: returns/accepts
```

The `Tensor` class uses a reference-counted buffer to store its data, which allows for efficient copying and passing of tensors. Elements are accessed and modified using multi-dimensional indices.

Sources: [stablehlo/reference/Tensor.h](), [stablehlo/reference/Tensor.cpp](), [stablehlo/reference/Element.h](), [stablehlo/reference/Element.cpp]()

### Scope

The `Scope` class manages the mapping between MLIR values and their runtime values during execution. It's used to track the values of variables as operations are executed.

```mermaid
graph TD
    subgraph "Scope Management"
        Scope["Scope"]
        Parent["Parent Scope"]
        ValueMap["Value Map<br>MLIR Value → InterpreterValue"]
    end
    
    Scope --> Parent: "optional parent scope"
    Scope --> ValueMap: "manages"
```

Sources: [stablehlo/reference/Scope.h](), [stablehlo/reference/Scope.cpp]()

### Process 

The `Process` class represents a process in a distributed computation environment. It's used for operations that involve communication or need process-specific information.

Sources: [stablehlo/reference/Process.h](), [stablehlo/reference/Process.cpp]()

## Operation Evaluation

The Reference Interpreter evaluates StableHLO operations by mapping each operation to a corresponding implementation function. The main evaluation logic is in the `eval` function, which:

1. Creates a new scope for the region being evaluated
2. Adds the input arguments to the scope
3. Iterates through each operation in the region
4. Dispatches to the appropriate operation handler function
5. Stores the results in the scope
6. Returns the values for the region's terminator operation

```mermaid
flowchart TD
    Start["eval(Region, inputs...)"] --> CreateScope["Create scope and add inputs"]
    CreateScope --> LoopStart["For each operation in region"]
    LoopStart --> CheckOp["Identify operation type"]
    CheckOp --> Dispatch["Dispatch to operation handler<br>(e.g., absOp, addOp, etc.)"]
    Dispatch --> GetInputs["Get input tensors from scope"]
    GetInputs --> ExecuteOp["Execute operation-specific logic"]
    ExecuteOp --> StoreResult["Store result in scope"]
    StoreResult --> LoopNext["Next operation"]
    LoopNext --> LoopStart
    LoopStart -- "all operations processed" --> Return["Return terminator values"]
```

Operation handler functions implement the semantics for specific StableHLO operations. For example, `absOp` computes the absolute value of a tensor, and `addOp` adds two tensors element-wise.

Sources: [stablehlo/reference/Ops.cpp:348-367](), [stablehlo/reference/Ops.cpp:370-1087]()

### Supported Operations

The Reference Interpreter supports all StableHLO operations defined in the specification. Each operation is implemented as a standalone function in the `stablehlo` namespace. For instance:

- Unary operations: `absOp`, `expOp`, `logOp`, etc.
- Binary operations: `addOp`, `mulOp`, `divOp`, etc.
- Reduction operations: `reduceOp`, `reduceWindowOp`, etc.
- Shape manipulation: `reshapeOp`, `transposeOp`, etc.
- Control flow: `ifOp`, `whileOp`, `caseOp`, etc.

The implementation status of each operation can be found in the status document. Most core operations are fully implemented, while some more complex operations are still being worked on.

| Operation Category | Examples | Status |
|-------------------|----------|--------|
| Unary Elementwise | abs, ceil, floor, log, sqrt | Fully implemented |
| Binary Elementwise | add, subtract, multiply, divide | Fully implemented |
| Reduction | reduce, reduce_window | Fully implemented |
| Shape Manipulation | reshape, transpose, broadcast_in_dim | Fully implemented |
| Control Flow | if, while, case | Fully implemented |
| Linear Algebra | dot, dot_general, convolution | Fully implemented |
| Collective | all_gather, all_reduce, all_to_all | Fully implemented |
| Complex | FFT | In progress |

Sources: [stablehlo/reference/Ops.h:34-209](), [docs/status.md:44-159]()

## Using the Reference Interpreter

The Reference Interpreter can be invoked using the `stablehlo-translate` tool with the `--interpret` option. This tool reads a StableHLO program from standard input, executes it, and outputs the results.

```bash
stablehlo-translate --interpret input.mlir
```

Additional options include:

- `--args=[dense<...>, ...]`: Provide input arguments to the interpreter
- `--interpreter-print-dense`: Print results as dense attributes
- `--probe-output-dir=<dir>`: Save intermediate tensor values to a directory

Sources: [stablehlo/tools/StablehloTranslateMain.cpp:80-86](), [stablehlo/tools/StablehloTranslateMain.cpp:240-336]()

### Example

The following example shows how to use the Reference Interpreter to evaluate a simple StableHLO program:

```mlir
func.func @main() -> tensor<3xi32> {
  %0 = stablehlo.constant dense<[1, 2, 3]> : tensor<3xi32>
  %1 = stablehlo.constant dense<[4, 5, 6]> : tensor<3xi32>
  %2 = stablehlo.add %0, %1 : tensor<3xi32>
  return %2 : tensor<3xi32>
}
```

When executed with the Reference Interpreter, this will output:

```
tensor<3xi32> {
  [5, 7, 9]
}
```

Sources: [stablehlo/tests/interpret/printing.mlir:1-79]()

## Integration with Testing Framework

The Reference Interpreter includes built-in support for testing via `check` operations that compare actual results with expected results. This allows for validation of StableHLO implementations against the reference semantics.

Example test using the check operations:

```mlir
func.func @check_eq() {
  %operand = stablehlo.constant dense<[-2, 0, 2]> : tensor<3xi64>
  %result = stablehlo.constant dense<[-2, 0, 2]> : tensor<3xi64>
  check.expect_eq %operand, %result : tensor<3xi64>
  func.return
}
```

Sources: [stablehlo/tests/interpret/check.mlir:1-60](), [stablehlo/tools/StablehloTranslateMain.cpp:126-246]()

## Implementation Details

### Tensor Storage and Element Access

Tensors store their data in a contiguous memory buffer, with elements laid out in row-major order. The `Tensor` class provides methods to access elements by their multi-dimensional indices, which are internally converted to linear indices into the buffer.

```mermaid
flowchart LR
    subgraph "Tensor Access"
        MultiDimIndex["Multi-dimensional Index<br>(i, j, k, ...)"] --> FlattenIndex["Flatten Index<br>linear = i*stride[0] + j*stride[1] + ..."]
        FlattenIndex --> AccessBuffer["Access Buffer<br>at linear offset"]
        AccessBuffer --> CreateElement["Create Element<br>with appropriate type"]
    end
```

Sources: [stablehlo/reference/Tensor.cpp:67-90](), [stablehlo/reference/Tensor.cpp:114-209]()

### Element Operations

The `Element` class provides a rich set of operations for manipulating tensor elements, including arithmetic, logical, and comparison operations. These operations are type-aware and handle different numeric types (integer, floating-point, complex) appropriately.

Sources: [stablehlo/reference/Element.h:84-133](), [stablehlo/reference/Element.cpp:314-433]()

### Fallback Mechanism

The Reference Interpreter provides a fallback mechanism through the `InterpreterFallback` interface, which allows handling operations that are not directly supported by the interpreter. This is particularly useful for testing operations that have specialized implementations.

Sources: [stablehlo/tools/StablehloTranslateMain.cpp:150-169]()

## Conclusion

The Reference Interpreter is a critical component of the StableHLO ecosystem, providing a standard implementation of StableHLO semantics that serves as the ground truth for operation behavior. It's used for testing, validation, and as a reference for correctness when implementing StableHLO in other systems.

By providing a complete and accurate implementation of the StableHLO specification, the Reference Interpreter ensures interoperability between different ML frameworks and compilers that use StableHLO as a portability layer.

---

