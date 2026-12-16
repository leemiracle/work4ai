<!-- source: DeepWiki mcp.deepwiki.com · repo mstrobel/procyon · page 5 Expressions Framework · fetched 2026-11-16 -->

# Expressions Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/.name](.idea/.name)
- [.idea/inspectionProfiles/Project_Default.xml](.idea/inspectionProfiles/Project_Default.xml)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java](Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java](Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java](Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/BinaryExpressionTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/BinaryExpressionTests.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/UnaryExpressionTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/UnaryExpressionTests.java)
- [README.md](README.md)

</details>



This page introduces `procyon-expressions`: what it is, its design origin, and how its major components fit together. Detailed API reference for the expression node types is in [Expression Tree API](#5.1), and the compilation pipeline is documented in [Lambda Compilation](#5.2). For the `TypeBuilder` and `MethodBuilder` types that the compiler emits against, see [Dynamic Type Generation](#4.2).

---

## Overview

`procyon-expressions` provides a declarative API for constructing code as data. Rather than emitting bytecode instructions directly through a `CodeGenerator`, you build a tree of `Expression` nodes that describe the computation. The tree can then be compiled into an executable `Delegate<T>`, or injected into an existing `MethodBuilder`.

The design is a direct port of `System.Linq.Expressions` from .NET's Dynamic Language Runtime (DLR), minus dynamic callsite support, and with relaxed rules around type conversions. It depends on both `procyon-core` and `procyon-reflection`.

**Typical use pattern:**

1. Build a tree of `Expression` nodes using static factory methods on `Expression`.
2. Wrap the body in a `LambdaExpression<T>` (where `T` is a functional interface).
3. Call `lambda.compile()` or `lambda.compileHandle()` to get an executable result.

```java
// From README.md example
LambdaExpression<Runnable> runnable = lambda(
    Type.of(Runnable.class),
    forEach(item, items, call(...))
);
Runnable delegate = runnable.compile();
delegate.run();
```

Sources: [README.md:47-109]()

---

## Module Position

**Module diagram** showing `procyon-expressions` and its dependencies:

```mermaid
graph TD
    C["procyon-core"]
    R["procyon-reflection\nType, TypeBuilder, MethodBuilder, CodeGenerator"]
    E["procyon-expressions\nExpression, LambdaExpression, LambdaCompiler, Delegate"]

    C --> R
    C --> E
    R --> E
```

`procyon-expressions` depends on `procyon-reflection` for:
- `Type<T>` — the type representation used on every `Expression` node
- `TypeBuilder` / `MethodBuilder` — used by `LambdaCompiler` to generate a class at runtime
- `CodeGenerator` — the bytecode emitter driven by `LambdaCompiler`
- `MethodInfo`, `FieldInfo`, `ConstructorInfo` — referenced in call, field, and `new` nodes

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:1-50](), [README.md:47-56]()

---

## Key Classes

The following table lists every significant class in the `com.strobel.expressions` package and its role.

| Class / Interface | Role |
|---|---|
| `Expression` | Abstract base for all expression nodes; hosts all static factory methods |
| `ExpressionType` | Enum identifying the operation kind of a node (`Add`, `Call`, `Lambda`, `Try`, …) |
| `LambdaExpression<T>` | Top-level node representing a closure; produced by `Expression.lambda(…)` |
| `UnaryExpression` | Wraps a single operand; covers negation, conversion, increment, is-null, etc. |
| `BinaryExpression` | Wraps two operands; covers arithmetic, comparison, assignment, array index, etc. |
| `ConstantExpression` | Holds a literal value or a reference to a captured object |
| `ParameterExpression` | Represents a variable or lambda parameter |
| `BlockExpression` | Sequence of expressions with optional local variable declarations |
| `ConditionalExpression` | Ternary conditional (`if/then/else`) |
| `LoopExpression` | Infinite loop with optional break and continue labels |
| `ForEachExpression` | High-level for-each reducible to a `LoopExpression` |
| `ForExpression` | High-level for-loop reducible to a `LoopExpression` |
| `TryExpression` | try/catch/finally block |
| `CatchBlock` | Catch clause attached to a `TryExpression` |
| `GotoExpression` | Goto, break, continue, or return transfer |
| `LabelExpression` | A reachable label target within a body |
| `MemberExpression` | Field read; produced by `Expression.field(…)` |
| `MethodCallExpression` | Method invocation; produced by `Expression.call(…)` |
| `NewExpression` | Constructor invocation |
| `NewArrayExpression` | Array creation (`newArrayInit` / `newArrayBounds`) |
| `LambdaCompiler` | Translates a `LambdaExpression` into JVM bytecode via reflection's `TypeBuilder` |
| `AnalyzedTree` | Output of the analysis phase; maps lambda nodes to `CompilerScope` and `BoundConstants` |
| `StackSpiller` | Rewrites expression trees to ensure exception-handler entry points have empty stacks |
| `VariableBinder` | Resolves all variable references; assigns each to a `CompilerScope` |
| `BoundConstants` | Tracks constants too complex to inline; emits them into a `Closure` field |
| `CompilerScope` | Maps `ParameterExpression` nodes to JVM locals or closure slots during emission |
| `Delegate<T>` | Returned by `compile()`; holds the generated object instance and its method |
| `ExpressionVisitor` | Visitor base class for tree traversal and rewriting |

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:44-170](), [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:41-103](), [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java:27-86]()

---

## Expression Node Taxonomy

**Node type categories** drawn from `ExpressionType` and the dispatch switch in `LambdaCompiler.emitExpression`:

```mermaid
graph TD
    E["Expression (abstract)"]

    E --> LEAF["Leaf nodes"]
    E --> UNARY["UnaryExpression"]
    E --> BINARY["BinaryExpression"]
    E --> CTRL["Control flow"]
    E --> OBJ["Object/array"]
    E --> LAMBDA["LambdaExpression"]

    LEAF --> C1["ConstantExpression\n(Constant)"]
    LEAF --> C2["ParameterExpression\n(Parameter)"]
    LEAF --> C3["DefaultValueExpression\n(DefaultValue)"]

    UNARY --> U1["Negate, Not, OnesComplement\nIsTrue, IsFalse, IsNull, IsNotNull"]
    UNARY --> U2["Convert, ConvertChecked, Unbox"]
    UNARY --> U3["Increment, Decrement\nPreIncrementAssign, PostIncrementAssign\n(reducible)"]
    UNARY --> U4["ArrayLength, Throw"]

    BINARY --> B1["Add, Subtract, Multiply, Divide, Modulo"]
    BINARY --> B2["And, Or, ExclusiveOr\nLeftShift, RightShift, UnsignedRightShift"]
    BINARY --> B3["Equal, NotEqual, LessThan, GreaterThan\nReferenceEqual, InstanceOf"]
    BINARY --> B4["Assign, ArrayIndex, Coalesce"]

    CTRL --> CF1["BlockExpression (Block)"]
    CTRL --> CF2["ConditionalExpression (Conditional)"]
    CTRL --> CF3["LoopExpression (Loop)"]
    CTRL --> CF4["ForEachExpression, ForExpression (reducible)"]
    CTRL --> CF5["GotoExpression (Goto/Break/Continue/Return)"]
    CTRL --> CF6["LabelExpression (Label)"]
    CTRL --> CF7["TryExpression (Try)"]
    CTRL --> CF8["SwitchExpression (Switch)"]

    OBJ --> O1["NewExpression (New)"]
    OBJ --> O2["NewArrayExpression\n(NewArrayInit, NewArrayBounds)"]
    OBJ --> O3["MemberExpression (MemberAccess)"]
    OBJ --> O4["MethodCallExpression (Call)"]
    OBJ --> O5["ConcatExpression"]

    LAMBDA --> L1["Lambda (compiled or nested)"]
    LAMBDA --> L2["InvocationExpression (Invoke)"]
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:473-666](), [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:169-760]()

---

## End-to-End Compilation Flow

**Compilation pipeline** from `LambdaExpression.compile()` to a running `Delegate<T>`:

```mermaid
flowchart TD
    LE["LambdaExpression&lt;T&gt;\n.compile()"]

    subgraph Analysis ["Analysis Phase (analyzeLambda)"]
        SS["StackSpiller.analyzeLambda(lambda)\nRewrites tree to empty stack at handler entries"]
        VB["VariableBinder.bind(analyzedLambda)\nBuilds CompilerScope tree + BoundConstants"]
        AT["AnalyzedTree\n(scopes map, constants map)"]
        SS --> VB --> AT
    end

    subgraph Emit ["Emission Phase (LambdaCompiler)"]
        TB["TypeBuilder\n(fresh generated class, implements T)"]
        MB["MethodBuilder\n(implements T's functional interface method)"]
        CG["CodeGenerator\n(emits JVM bytecode)"]
        ELB["emitLambdaBody()\ndispatches per ExpressionType"]
        TB --> MB --> CG
        ELB --> CG
    end

    subgraph Closure ["Closure (if needed)"]
        BC["BoundConstants.emitCacheConstants()\nStores complex constants as fields"]
        CF["Closure object\n(Object[] constants array)"]
        BC --> CF
    end

    subgraph Output ["Result"]
        CT["typeBuilder.createType()\nGenerates and loads the class"]
        DL["createDelegate(generatedClass)\nInstantiates + wraps in Delegate&lt;T&gt;"]
        D["Delegate&lt;T&gt;\n(instance + MethodInfo)"]
        CT --> DL --> D
    end

    LE --> Analysis
    Analysis --> Emit
    Emit --> Closure
    Emit --> Output
    Closure --> Output
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:278-331](), [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:352-362]()

---

## Integration with procyon-reflection

`LambdaCompiler` does not write bytecode directly to a file or byte array. Instead, it drives `procyon-reflection`'s code generation layer:

1. A `TypeBuilder` is created for a fresh class named after the lambda, implementing the target functional interface (`lambda.getType()`). [LambdaCompiler.java:65-71]()
2. A `MethodBuilder` is defined on that type, corresponding to the single abstract method of the interface. [LambdaCompiler.java:75-89]()
3. A `CodeGenerator` is obtained from the `MethodBuilder` and used throughout `emitExpression` to push opcodes. [LambdaCompiler.java:91]()
4. If captured constants are needed, `ensureClosure()` adds a constructor accepting a `Closure` argument and a field storing it. [LambdaCompiler.java:98-100]()
5. `typeBuilder.createType()` finalizes and loads the class via `MethodHandles.Lookup` package access provided by `ExpressionContext.current()`. [LambdaCompiler.java:296]()

An alternative entry point — `LambdaCompiler.compile(lambda, methodBuilder, debugInfoGenerator)` [LambdaCompiler.java:333-350]() — skips class generation entirely and emits the lambda body directly into a caller-supplied `MethodBuilder`. This path is used by `procyon-reflection`'s `ExpressionContext` to compile expression trees that are part of a type being constructed by a `TypeBuilder`.

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:62-103](), [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:333-350]()

---

## Reducible Nodes

Some node types are not directly emitted by `LambdaCompiler`. Instead they implement `canReduce() == true` and override `reduce()` to return a lower-level equivalent tree. The compiler calls `reduceAndCheck()` on these before emitting.

Examples:
- `ForEachExpression` reduces to a `LoopExpression` with iterator bookkeeping.
- `ForExpression` reduces to a `LoopExpression`.
- `UnaryExpression` with `PreIncrementAssign`, `PostIncrementAssign`, `PreDecrementAssign`, `PostDecrementAssign` reduces to a combination of `assign` and `Increment`/`Decrement` nodes. [UnaryExpression.java:74-103]()
- `UnaryExpression` with `UnaryPlus` and no custom method reduces to its operand directly. [UnaryExpression.java:91-93]()

Extension nodes (custom subclasses of `Expression` with `getNodeType() == ExpressionType.Extension`) must also be reduced before compilation; `LambdaCompiler` throws `Error.extensionNotReduced()` if one is encountered without being reduced first. [LambdaCompiler.java:668-670]()

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:74-130](), [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java:74-171]()

---

## Sub-Pages

| Page | Content |
|---|---|
| [Expression Tree API (5.1)](#5.1) | `Expression` base class, `ExpressionType` enum, all factory methods, `UnaryExpression`, `BinaryExpression`, visitor pattern |
| [Lambda Compilation (5.2)](#5.2) | `LambdaCompiler` internals, `AnalyzedTree`, `StackSpiller`, `VariableBinder`, `BoundConstants`, `Closure`, `Delegate`, `CustomDelegateTypeCache` |

---

