<!-- source: DeepWiki mcp.deepwiki.com · repo Vineflower/vineflower · page 5 Special Features · fetched 2026-11-16 -->

# Special Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)

</details>



This page provides an overview of the specialized decompilation features in Vineflower that handle complex Java language constructs. These features go beyond basic bytecode-to-source transformation to reconstruct modern Java syntax and make decompiled code more readable and maintainable.

## Modern Java Language Features

Vineflower supports decompilation of modern Java language features introduced in Java 8 through Java 21+. The orchestration of these features is primarily handled during the statement and expression transformation phases.

```mermaid
flowchart TD
    classDef feature fill:#f5f5f5,stroke:#333,stroke-width:1px

    subgraph "Java 8 Features":::feature
        Lambdas["Lambda Expressions"]
        MethodRef["Method References"]
        DefaultMethods["Interface Default Methods"]
    end

    subgraph "Java 9-15 Features":::feature
        PrivateInterfaceMethods["Private Interface Methods"]
        VarHandles["VarHandles"]
        StringConcat["String Concatenation Strategies"]
    end

    subgraph "Java 16+ Features":::feature
        Records["Record Classes"]
        SealedClasses["Sealed Classes"]
        PatternMatching["Pattern Matching for instanceof"]
        SwitchExpr["Switch Expressions"]
        SwitchPattern["Pattern Matching in Switch"]
    end

    subgraph "Java 21 Features":::feature
        RecordPatterns["Record Patterns"]
        StringTemplates["String Templates"]
        UnnamedVars["Unnamed Variables"]
    end
```

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:180-202](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:60-71]()

### Feature Sub-Topics

For detailed technical implementation details, see the following child pages:

- **[Switch Processing](#5.1)**: Covers `SwitchStatement`, `SwitchExprent`, and the `SwitchHelper` used for enum and string switch simplification [src/org/jetbrains/java/decompiler/modules/decompiler/SwitchHelper.java:91-100]().
- **[Exception Handling](#5.2)**: Details the processing of `try-catch-finally` blocks, `try-with-resources`, and the `FinallyProcessor` which handles de-inlining [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:138-142]().
- **[Pattern Matching](#5.3)**: Explains the recovery of `instanceof` patterns and switch patterns introduced in modern Java [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:180-184]().
- **[Lambda and Nested Class Recovery](#5.4)**: Describes how `LambdaProcessor` and `NestedClassProcessor` reconstruct anonymous classes and functional expressions [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java:1-20]().
- **[Bytecode Mapping](#5.5)**: Details the `BytecodeSourceMapper` and `TextBuffer` mechanisms for linking source lines to bytecode offsets [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:150-154]().
- **[String Concatenation and Special Expressions](#5.6)**: Covers `ConcatenationHelper`, `CondyHelper`, and assertion recovery [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:36-40]().

## Special Value and Expression Handling

Vineflower includes several helpers to simplify complex bytecode patterns back into idiomatic Java expressions.

### Mathematical and Special Constants

The `ConstExprent` class recognizes raw numeric values that correspond to known mathematical constants or boundary values. This significantly improves readability by replacing obscure literals with named constants like `Math.PI` or `Double.MAX_VALUE`.

```mermaid
flowchart TD
    RawValue["Raw Numeric Value (ConstExprent)"] -->|"Recognize Pattern"| SpecialValue["Special Value Check"]
    
    SpecialValue -->|"π/e Constants"| MathConstants["UNINLINED_DOUBLES / UNINLINED_FLOATS"]
    SpecialValue -->|"NaN/Infinity"| FloatingConstants["Double/Float Constants"]
    SpecialValue -->|"MIN/MAX Values"| BoundaryConstants["Type Boundary Constants"]
    
    MathConstants --> FormattedOutput["toJava() Output"]
    FloatingConstants --> FormattedOutput
    BoundaryConstants --> FormattedOutput
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:42-130]()

### Complex Constant Dynamic (Condy)

Vineflower supports the decompilation of `CONSTANT_Dynamic` entries. When `DECOMPILE_COMPLEX_CONDYS` is enabled, the decompiler attempts to resugar these into readable expressions rather than leaving them as raw bootstrap method calls.

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:361-365](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:117-120]()

## Control Flow Enhancement

### Ternary and If-Else Simplification

The `SimplifyExprentsHelper` and `IfHelper` work together to collapse complex control flow into ternary expressions (`? :`) or simplified `if` structures. This includes merging composed conditions and simplifying boolean logic.

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/SimplifyExprentsHelper.java:72-74](), [src/org/jetbrains/java/decompiler/main/ClassWriter.java:102-106]()

### Try-Loop Fixes

Vineflower includes specific logic to handle try-catch blocks that are interleaved with loop structures in ways that are difficult to structure. The `TRY_LOOP_FIX` preference enables heuristics to correctly nest these blocks.

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:186-190]()

## Type Handling and Inference

Vineflower performs advanced type inference to properly reconstruct generic type information, especially for method invocations and variable assignments.

```mermaid
graph TD
    subgraph "Type System Components"
        direction TB
        VarType["VarType (Basic & Object Types)"]
        GenericType["GenericType (Type Parameters & Bounds)"]
        MethodDescriptor["MethodDescriptor (Parameter/Return Types)"]
    end

    subgraph "Inference Logic"
        direction TB
        InvocationExprent["InvocationExprent.getInferredExprType()"]
        AssignmentExprent["AssignmentExprent.checkExprTypeBounds()"]
        NewExprent["NewExprent.getInferredExprType()"]
    end

    VarType --> Inference["Type Inference Engine"]
    GenericType --> Inference
    MethodDescriptor --> Inference
    
    Inference --> InvocationExprent
    Inference --> AssignmentExprent
    Inference --> NewExprent
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:206-308](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:58-87](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:90-118]()

### Record Classes and Enums

Vineflower has specialized logic for high-level class types:
- **Records**: Reconstructs components and canonical constructors [src/org/jetbrains/java/decompiler/main/ClassWriter.java:143-144]().
- **Enums**: Clears synthetic methods like `values()` and `valueOf()` to restore the original `enum` declaration [src/org/jetbrains/java/decompiler/main/ClassWriter.java:137-139]().

## Configuration and Extension

The behavior of these special features is governed by the `IFernflowerPreferences` system, allowing users to toggle specific resugaring logic (e.g., `DECOMPILE_INNER`, `REMOVE_BRIDGE`, `FINALLY_DEINLINE`).

Sources: [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:12-148]()

---

