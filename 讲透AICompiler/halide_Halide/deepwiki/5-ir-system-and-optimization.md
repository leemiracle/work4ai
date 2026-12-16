<!-- source: DeepWiki mcp.deepwiki.com · repo halide/Halide · page 5 IR System and Optimization · fetched 2026-11-17 -->

# IR System and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CodeGen_C.cpp](src/CodeGen_C.cpp)
- [src/CodeGen_C.h](src/CodeGen_C.h)
- [src/CodeGen_D3D12Compute_Dev.cpp](src/CodeGen_D3D12Compute_Dev.cpp)
- [src/CodeGen_D3D12Compute_Dev.h](src/CodeGen_D3D12Compute_Dev.h)
- [src/CodeGen_GPU_Dev.cpp](src/CodeGen_GPU_Dev.cpp)
- [src/CodeGen_GPU_Dev.h](src/CodeGen_GPU_Dev.h)
- [src/CodeGen_Metal_Dev.cpp](src/CodeGen_Metal_Dev.cpp)
- [src/CodeGen_Metal_Dev.h](src/CodeGen_Metal_Dev.h)
- [src/CodeGen_OpenCL_Dev.cpp](src/CodeGen_OpenCL_Dev.cpp)
- [src/CodeGen_OpenCL_Dev.h](src/CodeGen_OpenCL_Dev.h)
- [src/CodeGen_PTX_Dev.h](src/CodeGen_PTX_Dev.h)
- [src/CodeGen_Vulkan_Dev.cpp](src/CodeGen_Vulkan_Dev.cpp)
- [src/CodeGen_WebGPU_Dev.cpp](src/CodeGen_WebGPU_Dev.cpp)
- [src/Expr.h](src/Expr.h)
- [src/FuseGPUThreadLoops.cpp](src/FuseGPUThreadLoops.cpp)
- [src/IR.cpp](src/IR.cpp)
- [src/IR.h](src/IR.h)
- [src/IRMatch.cpp](src/IRMatch.cpp)
- [src/IRMatch.h](src/IRMatch.h)
- [src/IROperator.cpp](src/IROperator.cpp)
- [src/IROperator.h](src/IROperator.h)
- [src/IRPrinter.cpp](src/IRPrinter.cpp)
- [src/IRPrinter.h](src/IRPrinter.h)
- [src/Simplify.cpp](src/Simplify.cpp)
- [src/Simplify_Add.cpp](src/Simplify_Add.cpp)
- [src/Simplify_And.cpp](src/Simplify_And.cpp)
- [src/Simplify_Call.cpp](src/Simplify_Call.cpp)
- [src/Simplify_Div.cpp](src/Simplify_Div.cpp)
- [src/Simplify_EQ.cpp](src/Simplify_EQ.cpp)
- [src/Simplify_LT.cpp](src/Simplify_LT.cpp)
- [src/Simplify_Max.cpp](src/Simplify_Max.cpp)
- [src/Simplify_Min.cpp](src/Simplify_Min.cpp)
- [src/Simplify_Mod.cpp](src/Simplify_Mod.cpp)
- [src/Simplify_Mul.cpp](src/Simplify_Mul.cpp)
- [src/Simplify_Or.cpp](src/Simplify_Or.cpp)
- [src/Simplify_Select.cpp](src/Simplify_Select.cpp)
- [src/Simplify_Sub.cpp](src/Simplify_Sub.cpp)
- [src/runtime/ptx_dev.ll](src/runtime/ptx_dev.ll)
- [test/correctness/metal_precompiled_shaders.cpp](test/correctness/metal_precompiled_shaders.cpp)
- [test/correctness/simplify.cpp](test/correctness/simplify.cpp)
- [test/correctness/vector_shuffle.cpp](test/correctness/vector_shuffle.cpp)

</details>



Halide's Intermediate Representation (IR) is a tree-structured representation of computation that serves as the foundation for all optimization passes. The IR is generated from the frontend API (page 3) and consumed by code generation backends (page 6). All transformation passes operate by traversing and mutating the IR tree using the visitor/mutator pattern.

## IR Node Hierarchy

The IR consists of two node categories: `Expr` (expressions that produce values) and `Stmt` (statements with side effects). All nodes derive from `IRNode` and use reference-counted pointers (`IntrusivePtr`) for memory management.

**IR Node Type Hierarchy**
```mermaid
graph TD
    IRNode["IRNode<br/>(base class)"]
    IRNode --> ExprNode["ExprNode&lt;T&gt;<br/>(src/Expr.h:83-243)"]
    IRNode --> StmtNode["StmtNode&lt;T&gt;<br/>(src/Expr.h:245-310)"]
    
    ExprNode --> IntImm["IntImm"]
    ExprNode --> Add["Add"]
    ExprNode --> Mul["Mul"]
    ExprNode --> Load["Load"]
    ExprNode --> Call["Call"]
    ExprNode --> Ramp["Ramp"]
    ExprNode --> Cast["Cast"]
    
    StmtNode --> For["For"]
    StmtNode --> Store["Store"]
    StmtNode --> Allocate["Allocate"]
    StmtNode --> LetStmt["LetStmt"]
    StmtNode --> IfThenElse["IfThenElse"]
    
    Add --> AddMake["Add::make(a, b)"]
    For --> ForMake["For::make(name, min, extent, ...)"]
```

The complete node type enumeration is defined in `IRNodeType` enum. Each node type has a static `make()` factory method and participates in the visitor pattern via `accept()`.

Sources: [src/Expr.h:24-79](), [src/IR.h:36-482](), [src/IR.cpp:13-421]()

**Key Expression Node Types**

| Node Class | Factory Method | Purpose |
|------------|---------------|---------|
| `IntImm`, `UIntImm`, `FloatImm` | `IntImm::make(type, value)` | Constant literals |
| `Add`, `Sub`, `Mul`, `Div`, `Mod` | `Add::make(a, b)` | Arithmetic operations |
| `Min`, `Max` | `Min::make(a, b)` | Min/max operations |
| `EQ`, `NE`, `LT`, `LE`, `GT`, `GE` | `EQ::make(a, b)` | Comparisons |
| `And`, `Or`, `Not` | `And::make(a, b)` | Boolean logic |
| `Select` | `Select::make(cond, true_val, false_val)` | Ternary conditional |
| `Load` | `Load::make(type, name, index, ...)` | Memory read |
| `Call` | `Call::make(type, name, args, ...)` | Function call or intrinsic |
| `Cast` | `Cast::make(type, value)` | Type conversion |
| `Ramp` | `Ramp::make(base, stride, lanes)` | Vector of consecutive values |
| `Broadcast` | `Broadcast::make(value, lanes)` | Replicate scalar to vector |
| `Let` | `Let::make(name, value, body)` | Expression-level variable binding |

Sources: [src/IR.h:40-288](), [src/IR.cpp:13-303]()

**Key Statement Node Types**

| Node Class | Factory Method | Purpose |
|------------|---------------|---------|
| `LetStmt` | `LetStmt::make(name, value, body)` | Statement-level variable binding |
| `For` | `For::make(name, min, extent, for_type, ...)` | Loop construct |
| `Store` | `Store::make(name, value, index, ...)` | Memory write |
| `Provide` | `Provide::make(name, values, args, ...)` | Multi-dimensional store |
| `Allocate` | `Allocate::make(name, type, extents, ...)` | Allocate buffer |
| `Free` | `Free::make(name)` | Free buffer |
| `Realize` | `Realize::make(name, types, bounds, ...)` | Allocate multi-dimensional buffer |
| `Block` | `Block::make(first, rest)` | Sequential statement composition |
| `IfThenElse` | `IfThenElse::make(cond, then, else)` | Conditional branching |
| `ProducerConsumer` | `ProducerConsumer::make(name, is_producer, body)` | Mark producer/consumer regions |

Sources: [src/IR.h:292-448](), [src/IR.cpp:305-421]()

For detailed information on the IR node structure and the visitor/mutator pattern, see page 5.1.

## IR Transformation Pipeline

The IR undergoes multiple transformation passes, each implemented as an `IRMutator` subclass. The passes are applied in a specific order within the lowering pipeline (see page 4.1 for the complete lowering sequence).

**Major IR Transformation Passes**
```mermaid
graph LR
    Func["Func definitions"] --> Lower["lower()"]
    Lower --> Stmt1["Stmt (initial IR)"]
    
    Stmt1 --> Simplify["simplify()<br/>(Simplify class)"]
    Simplify --> Stmt2["Simplified IR"]
    
    Stmt2 --> Bounds["bounds_inference()<br/>(BoundsInference)"]
    Bounds --> Stmt3["IR + allocation bounds"]
    
    Stmt3 --> Storage["storage_flattening()<br/>(StorageFlatten)"]
    Storage --> Stmt4["Flattened storage"]
    
    Stmt4 --> Vectorize["vectorize_loops()<br/>(VectorizeLoops)"]
    Vectorize --> Stmt5["Vectorized IR"]
    
    Stmt5 --> CSE["common_subexpression_elimination()<br/>(CSE)"]
    CSE --> Stmt6["CSE-optimized IR"]
    
    Stmt6 --> CodeGen["Code generation"]
```

Sources: [src/Lower.cpp:428-567](), [src/Simplify.cpp:363-395](), [src/BoundsInference.cpp](), [src/StorageFlattening.cpp](), [src/VectorizeLoops.cpp]()

## Simplification

The `Simplify` class (`src/Simplify.cpp`) is a core IR transformation pass that performs algebraic simplification, constant folding, and dead code elimination. It is invoked multiple times throughout the lowering pipeline.

**Simplify Class Architecture**
```mermaid
graph TD
    Simplify["Simplify<br/>(IRMutator)"]
    
    Simplify --> ExprInfo["ExprInfo<br/>bounds/alignment tracking"]
    Simplify --> ScopedFact["ScopedFact<br/>contextual reasoning"]
    Simplify --> VarInfo["VarInfo<br/>variable substitution"]
    
    ExprInfo --> Bounds["ConstantInterval bounds"]
    ExprInfo --> Alignment["ModulusRemainder alignment"]
    
    ScopedFact --> Truths["truths: set&lt;Expr&gt;"]
    ScopedFact --> Falsehoods["falsehoods: set&lt;Expr&gt;"]
    
    VarInfo --> Replacement["replacement: Expr"]
```

The simplifier maintains three key data structures:
- **`ExprInfo`**: Tracks bounds (`ConstantInterval`) and alignment (`ModulusRemainder`) for each subexpression
- **`ScopedFact`**: Maintains proven facts (truths/falsehoods) in the current scope for contextual reasoning
- **`VarInfo`**: Tracks variable substitutions and usage counts

**Main simplification entry points:**
- `simplify(Expr)` - Simplifies an expression
- `simplify(Stmt)` - Simplifies a statement
- `can_prove(Expr)` - Proves boolean expressions true via simplification

Sources: [src/Simplify.cpp:18-52](), [src/Simplify_Internal.h](), [src/Simplify.cpp:363-395](), [src/Simplify.cpp:409-484]()

For details on the `IRMatcher` pattern matching system and rewrite rules, see page 5.2.

## Vectorization

The `VectorizeLoops` pass (`src/VectorizeLoops.cpp`) converts scalar loops into vector operations. It identifies loops marked with `vectorize()` scheduling directives and replaces scalar operations with their vector equivalents.

**Vectorization Process**
```mermaid
graph LR
    ScalarLoop["for x:<br/>  f[x] = g[x] + 1"] --> Replace["replace_var(x, ramp)"]
    Replace --> VectorLoop["f[ramp] = g[ramp] + broadcast(1)"]
    VectorLoop --> Scalarize["scalarize if needed"]
    Scalarize --> Result["Vectorized or scalar code"]
```

Key mechanisms:
- **Replacement**: Loop variable `x` replaced with `Ramp(base, 1, lanes)` expression
- **Predication**: Out-of-bounds lanes handled via `if_then_else()` selection
- **Deinterleaving**: `Deinterleave` pass restructures interleaved loads/stores

The `Deinterleave` pass is applied after vectorization to optimize memory access patterns.

Sources: [src/VectorizeLoops.cpp](), [src/Deinterleave.cpp]()

For details on vectorization strategies, predication, and deinterleaving, see page 5.3.

## Type System

Halide's type system is defined by the `Type` class (`src/Type.h`) and the C-compatible `halide_type_t` struct. Types specify the element type (int/uint/float/handle), bit width, and lane count for vectors.

**Type Representation**
```mermaid
graph TD
    Type["Type<br/>(Halide::Type)"]
    Type --> Code["TypeCode code<br/>(Int/UInt/Float/Handle)"]
    Type --> Bits["int bits<br/>(8/16/32/64)"]
    Type --> Lanes["int lanes<br/>(vector width)"]
    
    Type --> HalideTypeT["halide_type_t<br/>(C struct)"]
    HalideTypeT --> CCode["uint8_t code"]
    HalideTypeT --> CBits["uint8_t bits"]
    HalideTypeT --> CLanes["uint16_t lanes"]
```

**Type construction examples:**
- `Int(32)` - 32-bit signed integer scalar
- `UInt(8, 16)` - 16-lane vector of 8-bit unsigned integers
- `Float(32)` - 32-bit floating-point scalar
- `Handle()` - Opaque pointer type

**Handle types** represent C++ pointers and support type introspection via `halide_handle_cplusplus_type` for proper C++ name mangling.

Sources: [src/Type.h:17-361](), [src/Type.cpp](), [src/runtime/HalideRuntime.h:222-285]()

For details on type checking, handle types, and C++ name mangling, see page 5.4.

## IR Traversal and Mutation

All IR analysis and transformation is implemented using the visitor pattern via two base classes: `IRVisitor` (read-only traversal) and `IRMutator` (transforming traversal).

**Visitor and Mutator Pattern**
```mermaid
graph TD
    IRVisitor["IRVisitor<br/>(src/IRVisitor.h)"]
    IRMutator["IRMutator<br/>(src/IRMutator.h)"]
    
    IRVisitor --> VisitExpr["visit(const Add*)<br/>visit(const Mul*)<br/>..."]
    IRVisitor --> VisitStmt["visit(const For*)<br/>visit(const Store*)<br/>..."]
    
    IRMutator --> MutateExpr["visit(const Add*): Expr<br/>visit(const Mul*): Expr<br/>..."]
    IRMutator --> MutateStmt["visit(const For*): Stmt<br/>visit(const Store*): Stmt<br/>..."]
    
    IRVisitor --> Examples1["IRGraphVisitor<br/>ExprUsesVar<br/>TypeInfoGatherer"]
    IRMutator --> Examples2["Simplify<br/>BoundsInference<br/>VectorizeLoops<br/>StorageFlattening"]
```

**`IRVisitor` (analysis)**: Traverses IR without modification. Subclasses override `visit()` methods to analyze specific node types.

**`IRMutator` (transformation)**: Traverses IR and returns modified nodes. The pattern is to call `mutate()` on children, check if they changed with `same_as()`, and return the original or a new node.

Sources: [src/IRVisitor.h](), [src/IRMutator.h](), [src/IRVisitor.cpp](), [src/IRMutator.cpp]()

**IR Utility Operations**

| Utility | File | Purpose |
|---------|------|---------|
| `equal(Expr, Expr)` | `src/IREquality.cpp` | Structural equality testing |
| `expr_match()` | `src/IRMatch.h` | Pattern matching with wildcards |
| `substitute()` | `src/Substitute.cpp` | Variable substitution |
| `operator<<(Expr)` | `src/IRPrinter.cpp` | Human-readable IR printing |
| `IRMatcher::rewriter` | `src/IRMatch.h` | Template-based pattern matching |

Sources: [src/IREquality.cpp](), [src/IRMatch.h:20-73](), [src/Substitute.cpp](), [src/IRPrinter.cpp]()

## IR Construction Operators

The `IROperator.h` header provides C++ operator overloads and helper functions for constructing IR nodes with automatic type coercion.

**IR Construction Functions**
```mermaid
graph LR
    Operators["C++ operators"] --> IRNodes["IR nodes"]
    
    Plus["a + b"] --> Add["Add::make(a, b)"]
    Times["a * b"] --> Mul["Mul::make(a, b)"]
    Less["a < b"] --> LT["LT::make(a, b)"]
    
    Min["min(a, b)"] --> MinNode["Min::make(a, b)"]
    Max["max(a, b)"] --> MaxNode["Max::make(a, b)"]
    Cast["cast&lt;int32_t&gt;(x)"] --> CastNode["Cast::make(Int(32), x)"]
    
    MakeConst["make_const(type, val)"] --> IntImm["IntImm/UIntImm/FloatImm"]
    Select["select(cond, a, b)"] --> SelectNode["Select::make(cond, a, b)"]
```

**Key helper functions:**
- `make_const(Type, value)` - Creates typed constants
- `make_zero(Type)`, `make_one(Type)` - Convenience constructors
- `const_true()`, `const_false()` - Boolean constants
- `is_const(Expr)`, `as_const_int(Expr)` - Constant checking/extraction
- `lossless_cast(Type, Expr)` - Safe narrowing casts

Sources: [src/IROperator.h:23-821](), [src/IROperator.cpp:107-560]()

## Example: IR Transformation

Let's trace how a simple Halide function goes through the optimization pipeline:

```
Func f;
Var x, y;
f(x, y) = x + y;
```

1. **Initial IR**:
```
produce f {
  for y:
    for x:
      f(x, y) = x + y
}
```

2. **After bounds inference**:
```
produce f {
  allocate f[min_x:max_x, min_y:max_y]
  for y = min_y to max_y:
    for x = min_x to max_x:
      f(x, y) = x + y
}
```

3. **After storage flattening**:
```
produce f {
  allocate f[width * height]
  for y = 0 to height-1:
    for x = 0 to width-1:
      f[y * stride + x] = x + y
}
```

4. **After vectorization (if scheduled with `f.vectorize(x, 4)`)**:
```
produce f {
  allocate f[width * height]
  for y = 0 to height-1:
    for x_vec = 0 to (width/4):
      f[y * stride + x_vec*4:4] = 
        ramp(x_vec*4, 1, 4) + broadcast(y, 4)
}
```

Sources: [src/IRPrinter.cpp:219-271](src/IRPrinter.cpp:219-271)

## Conclusion

Halide's IR and optimization system form the core of its ability to generate high-performance code from high-level descriptions. By representing computation in a structured form and applying a series of transformations, Halide can produce code that is both portable and efficient.

Understanding the IR structure and optimization passes is valuable for:
- Debugging performance issues
- Creating effective scheduling strategies
- Extending Halide with new features or target platforms

For more specific details about the IR structure, see [IR Structure](#4.1). For information about individual optimization passes, see the subsequent sections [Simplification Pipeline](#4.2), [Bounds Inference](#4.3), and [Loop Optimization](#4.4).

Sources: [src/IR.h](src/IR.h), [src/Simplify.cpp](src/Simplify.cpp), [src/Bounds.cpp](src/Bounds.cpp), [src/BoundsInference.cpp](src/BoundsInference.cpp), [src/IROperator.h](src/IROperator.h)

---

