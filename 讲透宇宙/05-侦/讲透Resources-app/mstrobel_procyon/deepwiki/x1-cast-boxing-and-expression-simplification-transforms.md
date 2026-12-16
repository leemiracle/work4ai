<!-- source: DeepWiki mcp.deepwiki.com · repo mstrobel/procyon · extra page Cast, Boxing, and Expression Simplification Transforms · fetched 2026-11-16 -->

# Cast, Boxing, and Expression Simplification Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CompilerTarget.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CompilerTarget.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConstantPoolPrinter.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConstantPoolPrinter.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConversionType.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConversionType.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericMethodInstance.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericMethodInstance.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericParameter.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericParameter.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JvmType.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JvmType.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataResolver.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataResolver.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/AnsiTextOutput.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/AnsiTextOutput.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerHelpers.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerHelpers.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstKeys.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstKeys.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Lambda.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Lambda.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Variable.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Variable.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/BinaryOperatorType.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/BinaryOperatorType.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/JavaResolver.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/JavaResolver.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyArithmeticExpressionsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyArithmeticExpressionsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyAssignmentsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyAssignmentsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/VarArgsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/VarArgsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/TypeUtilities.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/TypeUtilities.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataHelperTests.java](Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataHelperTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataResolverTests.java](Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataResolverTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ArrayCreationTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ArrayCreationTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/BoxingTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/BoxingTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CastTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CastTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EncodingTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EncodingTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/StringTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/StringTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/TypeInferenceTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/TypeInferenceTests.java)
- [Procyon.Core/src/main/java/com/strobel/core/CollectionUtilities.java](Procyon.Core/src/main/java/com/strobel/core/CollectionUtilities.java)
- [Procyon.Core/src/main/java/com/strobel/core/StringUtilities.java](Procyon.Core/src/main/java/com/strobel/core/StringUtilities.java)

</details>



## Purpose and Scope

This page documents the Java AST transforms that clean up type coercions, remove or insert explicit casts, eliminate unnecessary boxing/unboxing method calls, and simplify arithmetic and assignment expressions. These transforms run on the Java AST (Layer 2) as part of `TransformationPipeline`, after control flow has been reconstructed.

For the overall pipeline ordering, see [3.6](#3.6). For control-flow and loop transforms that run before these, see [3.6.1](#3.6.1). For class-structure reconstruction transforms (synthetic accessors, field initializers, enum rewriting) that follow these, see [3.6.3](#3.6.3).

---

## Transforms at a Glance

All classes in this group reside under:
`Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/`

| Class | Role |
|---|---|
| `RemoveRedundantCastsTransform` | Removes provably redundant `CastExpression` nodes |
| `InsertNecessaryConversionsTransform` | Inserts explicit casts mandated by the Java type system |
| `RemoveImplicitBoxingTransform` | Eliminates explicit `valueOf()`/`xValue()` autoboxing calls |
| `SimplifyArithmeticExpressionsTransform` | Rewrites `x + (-y)` → `x - y`, `x ^ -1` → `~x` |
| `SimplifyAssignmentsTransform` | Introduces `+=`, `++`, `--` compound forms |
| `VarArgsTransform` | Collapses `new T[]{ a, b }` at varargs call sites into inline args |

Each class extends `ContextTrackingVisitor<Void>` and implements `IAstTransform`, traversing and mutating the Java AST in place.

---

## Cast Analysis Infrastructure

The cast-related transforms share a common analysis utility rather than re-implementing type compatibility checks independently.

**Diagram: Cast analysis class structure**

```mermaid
classDiagram
    class RemoveRedundantCastsTransform {
        -JavaResolver _resolver
        +run(compilationUnit)
        +visitCastExpression(node, data)
    }
    class InsertNecessaryConversionsTransform {
        -JavaResolver _resolver
        +visitCastExpression(node, data)
        +visitAssignmentExpression(node, data)
        +visitVariableDeclaration(node, data)
        +visitReturnStatement(node, data)
        -addCastForAssignment(left, right)
    }
    class RedundantCastUtility {
        +getRedundantCastsInside(resolver, site)
        +isCastRedundant(resolver, cast)
        +removeCast(castExpression)
    }
    class IsRedundantVisitor {
        -Function~AstNode_ResolveResult~ _resolver
        +visitAssignmentExpression()
        +visitBinaryOperatorExpression()
        +visitInvocationExpression()
        +visitCastExpression()
        +processPossibleTypeCast()
        +processBinaryExpressionOperand()
        +processCall()
        +processAlreadyHasTypeCast()
    }
    class CastCollector {
        -Set~CastExpression~ _foundCasts
        +addToResults(cast, force)
    }
    class JavaResolver {
        +apply(AstNode) ResolveResult
    }
    class TypeUtilities {
        +isBinaryOperatorApplicable()
        +getExpectedTypeByParent()
        +isBoolean()
        +isArithmetic()
    }

    RemoveRedundantCastsTransform --> RedundantCastUtility
    InsertNecessaryConversionsTransform --> RedundantCastUtility
    RedundantCastUtility --> IsRedundantVisitor
    CastCollector --|> IsRedundantVisitor
    RemoveRedundantCastsTransform --> JavaResolver
    InsertNecessaryConversionsTransform --> JavaResolver
    IsRedundantVisitor --> TypeUtilities
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java:39-165](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java:30-72](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java:39-593]()

---

## `RemoveRedundantCastsTransform` and `RedundantCastUtility`

`RemoveRedundantCastsTransform` is the pipeline entry point for cast removal. Its `visitCastExpression` delegates all real analysis to `RedundantCastUtility`. The transform is gated by `DecompilerSettings.getRetainRedundantCasts()`: if that flag is set, the whole transform is skipped.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java:39-44]()

### `RedundantCastUtility` Analysis Logic

`RedundantCastUtility` contains an `IsRedundantVisitor` that walks the parent AST node of a cast and tests whether the cast can be removed. Key decision points:

| Context | Redundancy Criterion |
|---|---|
| Assignment (`x = (T) y`) | Cast is redundant if `y`'s type is assignable to `x`'s declared type without the cast |
| Return statement | Cast is redundant if `y` is assignable to the method's return type |
| Binary operator operand | Cast is redundant if the operator still resolves to the same result type without the cast |
| Method/constructor argument | Cast is redundant if removing it still selects the same overload with the same parameter types |
| Nested cast `(T)(U)x` | Inner cast may be redundant if `x → T` is a direct conversion |
| Array initializer element | Cast is redundant if the element type is implicitly assignable to the array element type |

The `processCall` method in `IsRedundantVisitor` performs overload re-resolution using `MethodBinder.selectMethod` after hypothetically dropping the cast, verifying that the same method would still be selected.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java:557-784]()

The companion `CastCollector` subclass collects all redundant casts within an AST subtree at once via `getRedundantCastsInside()`. It bypasses nested type declarations so inner class bodies are not scanned during outer class analysis.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java:121-166]()

`removeCast` performs the actual AST surgery: it unwraps any enclosing `ParenthesizedExpression` nodes and replaces the cast node with its inner operand.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java:73-97]()

---

## `InsertNecessaryConversionsTransform`

This transform is the inverse of `RemoveRedundantCastsTransform`: it identifies places where a cast is *required* by the Java type system but absent, and inserts one. It also incidentally calls `RedundantCastUtility.isCastRedundant`/`removeCast` when it visits an existing `CastExpression` that turns out to be unnecessary.

**Diagram: InsertNecessaryConversionsTransform dispatch**

```mermaid
flowchart TD
    A["visitCastExpression(node)"]
    B["ConversionType == NONE?"]
    C["addCastForAssignment(type, operand)"]
    D["isCastRedundant(resolver, node)?"]
    E["removeCast(node)"]
    F["visitAssignmentExpression(node)"]
    G["visitVariableDeclaration(node)"]
    H["visitReturnStatement(node)"]
    I["visitArrayInitializerExpression(node)"]
    J["addCastForAssignment(left, right)"]
    K["getConversionType(target, value)"]
    L["EXPLICIT or EXPLICIT_TO_UNBOXED"]
    M["Insert CastExpression wrapping right"]
    N["NONE (boolean/numeric mismatch)"]
    O["convertBooleanToNumeric or convertNumericToBoolean"]

    A --> B
    B -- yes --> C
    A --> D
    D -- yes --> E
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K
    K --> L --> M
    K --> N --> O
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java:62-345]()

The `addCastForAssignment` helper resolves both sides via `JavaResolver`, then consults `MetadataHelper.getConversionType()` to determine what action to take:

- `EXPLICIT` or `EXPLICIT_TO_UNBOXED` → wraps `right` in a `CastExpression` to the target type.
- `NONE` with boolean/numeric mismatch → calls `convertBooleanToNumeric` (produces a ternary `e ? 1 : 0`) or `convertNumericToBoolean` (produces `e != 0`).
- `IMPLICIT` / `IDENTITY` → no action needed.

The boolean/numeric conversion handles cases where the bytecode used an `int` where a `boolean` was expected (or vice versa), which can happen with bitwise operators operating on boolean results.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java:248-344]()

### `ConversionType` Enum

Type compatibility decisions throughout the cast transforms use `ConversionType`:

| Value | Meaning |
|---|---|
| `IDENTITY` | Types are the same; no conversion |
| `IMPLICIT` | Widening primitive/reference conversion; no cast needed |
| `IMPLICIT_LOSSY` | Widening but potentially lossy (e.g., `int → float`) |
| `EXPLICIT` | Narrowing; explicit cast required |
| `EXPLICIT_TO_UNBOXED` | Narrowing via unboxing then narrowing primitive |
| `NONE` | Incompatible types; no valid conversion exists |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConversionType.java:1-50]()

---

## `RemoveImplicitBoxingTransform`

The Java compiler emits explicit `Integer.valueOf(x)` (boxing) and `x.intValue()` (unboxing) calls in bytecode wherever autoboxing occurs. This transform detects those explicit calls and removes them when they are implicit in the Java source.

**Diagram: RemoveImplicitBoxingTransform patterns**

```mermaid
flowchart LR
    subgraph "Boxing removal (removeBoxing)"
        B1["InvocationExpression\n1 arg, MemberRef target"]
        B2["key in BOX_METHODS?\ne.g. Integer.valueOf:(I)Ljava/lang/Integer;"]
        B3["isValidPrimitiveParent?"]
        B4["getNumericConversionType(target, source)"]
        B5["IMPLICIT/IMPLICIT_LOSSY/EXPLICIT:\nReplace with CastExpression or remove"]
        B1 --> B2 --> B3 --> B4 --> B5
    end
    subgraph "Unboxing removal (removeUnboxing)"
        U1["InvocationExpression\nno args, target is MemberRef"]
        U2["key in UNBOX_METHODS?\ne.g. java/lang/Integer.intValue:()I"]
        U3["performUnboxingRemoval"]
        U4["getNumericConversionType(returnType, declaringType)"]
        U5["IDENTITY/IMPLICIT/IMPLICIT_LOSSY:\nReplace with CastExpression on boxedValue"]
        U1 --> U2 --> U3 --> U4 --> U5
    end
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java:32-481]()

`BOX_METHODS` contains the eight `valueOf` signatures (one per primitive type). `UNBOX_METHODS` contains `byteValue`, `shortValue`, `intValue`, `longValue`, `floatValue`, `doubleValue`, `charValue`, and `booleanValue` across the wrapper types.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java:33-85]()

### Safety Constraints

The transform does **not** remove boxing in these cases:
- The expression is used directly in `ExpressionStatement` context (standalone call with no result).
- The parent is a `SynchronizedStatement`, `ThrowStatement`, or `ClassOfExpression`.
- For unboxing: a `ExpressionStatement` parent prevents removal.
- For `Double → int` (narrowing through a boxed type), `performUnboxingRemoval` only proceeds when `getNumericConversionType` returns `IDENTITY`, `IMPLICIT`, or `IMPLICIT_LOSSY`, not `EXPLICIT` — this preserves the semantic that boxed types cannot be directly cast to non-widening primitive types.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java:110-163](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java:247-287]()

The `BoxingTests` test class documents the expected behavior across combinations of boxed and primitive types.

[Procyon.CompilerTools/src/test/java/com/strobel/decompiler/BoxingTests.java:1-332]()

---

## `SimplifyArithmeticExpressionsTransform`

This transform folds sign operators into numeric literals and rewrites expressions that are semantically equivalent to simpler forms.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyArithmeticExpressionsTransform.java:26-200]()

### Unary Sign Folding

`visitUnaryOperatorExpression` handles `PLUS` and `MINUS` applied directly to `PrimitiveExpression` literals:

- `-(5)` → the unary node is replaced by the literal `-5`.
- `-(-5)` → the double negation cancels and leaves `5`.
- Floating-point sign is handled by checking the raw IEEE 754 sign bit to correctly handle `-0.0`.

### Binary Literal Simplification

`visitBinaryOperatorExpression` handles ADD and SUBTRACT with a negative literal on the right:

- `x + (-5)` → `x - 5`
- `x - (-5)` → `x + 5`

The operator is flipped and the literal's stored value is negated. The string type is excluded: if the left operand resolves to `String`, the transform is skipped.

### XOR-to-Complement Rewrite

`x ^ -1` is a common compiler pattern for bitwise NOT. The transform rewrites it to `~x`. This is tested in `OperatorTests`:

[Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java:306-343]()

---

## `SimplifyAssignmentsTransform`

This transform introduces compound assignment operators and pre/post-increment/decrement forms from explicit read-modify-write sequences.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyAssignmentsTransform.java:28-200]()

### Compound Assignment Introduction

An assignment `x = x OP y` (where `x` appears identically on both sides, and `OP` is one of `+`, `-`, `*`, `/`, `%`, `&`, `|`, `^`, `<<`, `>>`, `>>>`) is rewritten to `x OP= y`, provided:

- The left-hand side and the inner left operand of the binary expression are structurally identical.
- For string concatenation (`+`), compound form is only allowed when the variable is on the *left* side of the concatenation (`s = s + "x"` → `s += "x"`, but `s = "x" + s` stays as-is).

From `OperatorTests`:

```
s += "allow compound assignment";   // allowed: s is left operand
s = "forbid compound assignment" + s;  // forbidden: s is right operand
```

[Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java:279-303]()

### Increment and Decrement Promotion

Assignments of the form `x = x + 1` or `x = x - 1` are promoted to `++x` / `--x` (pre) or `x++` / `x--` (post), depending on whether the original value is used before or after the store. This applies to local variables, fields, array elements, and static fields. The transform handles complex cases like `this.a[n++]` and `++G.b[++G.y]`.

[Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java:250-277]()

---

## `VarArgsTransform`

When a varargs method such as `void f(String... args)` is called, the compiler emits an explicit array creation: `f(new String[] { "a", "b" })`. `VarArgsTransform` detects this pattern and collapses it back to `f("a", "b")`.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/VarArgsTransform.java:1-100]()

The transform visits `InvocationExpression` nodes, retrieves the `MEMBER_REFERENCE` key on the node to get the target `MethodReference`, checks whether the method is varargs (`isVarArgs()`), and tests whether the last argument is a `NewArrayExpression` or `ArrayInitializerExpression` whose element type matches the varargs parameter type. If so, the array creation is replaced by its elements as individual arguments.

Note that `RedundantCastUtility.processCall` deliberately skips marking a cast as redundant when it is the last argument of a varargs method call, preserving necessary disambiguation.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java:698-710]()

---

## Supporting Utilities

### `JavaResolver`

`JavaResolver` implements `Function<AstNode, ResolveResult>` and is instantiated by each transform that needs type information. It dispatches to an inner `ResolveVisitor` that walks an AST node and returns a `ResolveResult` containing the resolved `TypeReference`. All cast analysis depends on this for computing operand types.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/JavaResolver.java:29-600]()

### `TypeUtilities`

`TypeUtilities` provides static helpers consumed by `RedundantCastUtility` and `InsertNecessaryConversionsTransform`:

| Method | Purpose |
|---|---|
| `isBinaryOperatorApplicable()` | Checks if a given operator is valid given operand types and expected result type |
| `getExpectedTypeByParent()` | Infers the required type of an expression from its parent context |
| `isBoolean()` | Checks whether a type (including wrapper) is boolean |
| `isArithmetic()` | Checks whether a type is numeric and non-boolean |
| `isValidPrimitiveLiteralAssignment()` | Checks whether a compile-time constant value fits a target primitive type |

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/TypeUtilities.java:39-539]()

---

## Interaction Between Transforms

**Diagram: Data flow between cast/boxing transforms**

```mermaid
flowchart TD
    IR["IR Block\n(from AstOptimizer)"]
    Build["AstMethodBodyBuilder\n.createMethodBody()"]
    BoxRemove["RemoveImplicitBoxingTransform\nEliminates valueOf/xValue calls"]
    InsertConv["InsertNecessaryConversionsTransform\nAdds missing casts; removes some redundant casts\nvia RedundantCastUtility"]
    RemoveRedund["RemoveRedundantCastsTransform\nScans CastExpression nodes\nvia RedundantCastUtility"]
    SimplifyArith["SimplifyArithmeticExpressionsTransform\nFolds signs, x+(-y), x^-1"]
    SimplifyAssign["SimplifyAssignmentsTransform\nCompound assignments, ++/--"]
    VarArgs["VarArgsTransform\nCollapses varargs array args"]
    Output["JavaOutputVisitor"]

    IR --> Build
    Build --> BoxRemove
    BoxRemove --> InsertConv
    InsertConv --> RemoveRedund
    RemoveRedund --> SimplifyArith
    SimplifyArith --> SimplifyAssign
    SimplifyAssign --> VarArgs
    VarArgs --> Output
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java:1-30](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java:1-60](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java:1-40](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyArithmeticExpressionsTransform.java:1-30](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyAssignmentsTransform.java:1-30](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/VarArgsTransform.java:1-30]()

The ordering matters: `RemoveImplicitBoxingTransform` runs first so that the remaining cast transforms see fewer explicit boxing calls to reason about. `InsertNecessaryConversionsTransform` runs before `RemoveRedundantCastsTransform` so that required casts are in place before the redundancy analysis examines them. `SimplifyAssignmentsTransform` runs after arithmetic simplification so that `x = x + (-1)` is first normalized to `x = x - 1` before increment detection.

---

## Test Coverage

Key test classes that verify this group of transforms:

| Test Class | Covers |
|---|---|
| `CastTests` | Redundant cast removal, numeric precision casts, cast retention in binary ops |
| `BoxingTests` | Boxing/unboxing removal, exceptional unboxing preservation, overload disambiguation |
| `OperatorTests` | Compound assignments, increment/decrement, XOR-to-complement, string concat forms |
| `ArrayCreationTests` | Varargs collapse, array init casts |
| `TypeInferenceTests` | Boolean/integer inference, compound binary expressions |

[Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CastTests.java:1-212](), [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/BoxingTests.java:1-332](), [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java:1-344]()

---

