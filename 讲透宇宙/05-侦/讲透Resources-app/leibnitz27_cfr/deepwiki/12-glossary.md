<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 12 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java](src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java](src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java](src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java](src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java](src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the CFR decompiler. It serves as a technical reference for onboarding engineers to understand the internal abstractions and data flow.

## OpGraph Stages

CFR processes bytecode through a series of "Operation Graphs" (OpGraphs), each representing a different level of abstraction and analysis.

| Stage | Class | Purpose |
| :--- | :--- | :--- |
| **Op01** | `Op01WithProcessedDataAndByteJumps` | Raw bytecode instructions and their immediate byte offsets. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:6]() |
| **Op02** | `Op02WithProcessedDataAndRefs` | Stack-aware representation. Handles stack simulation, stack depth calculation, and basic exception block identification. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58]() |
| **Op03** | `Op03SimpleStatement` | SSA-form graph where stack slots have been replaced by variables. This is the primary stage for control flow analysis (loops, conditionals). [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:51]() |
| **Op04** | `Op04StructuredStatement` | High-level structured representation (e.g., `if`, `while`, `try-catch`). This stage is used for final code generation. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:47]() |

### Pipeline Data Flow

The following diagram illustrates how raw bytecode is transformed through these stages within the `CodeAnalyser`.

**Diagram: Pipeline Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Bytecode["Bytecode Stream"]
        StackAnalysis["Stack Simulation"]
        ControlFlow["Control Flow Recovery"]
        StructuredCode["Structured AST"]
    end

    subgraph "Code Entity Space"
        ByteData["ByteData"]
        Op01["Op01WithProcessedDataAndByteJumps"]
        Op02["Op02WithProcessedDataAndRefs"]
        Op03["Op03SimpleStatement"]
        Op04["Op04StructuredStatement"]
        
        ByteData -- "parsed by" --> Op01
        Op01 -- "stack simulated in" --> Op02
        Op02 -- "SSA transformed to" --> Op03
        Op03 -- "structured into" --> Op04
    end

    Bytecode -.-> ByteData
    StackAnalysis -.-> Op02
    ControlFlow -.-> Op03
    StructuredCode -.-> Op04
```
Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:6-10](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58-110](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:75-100]()

---

## SSA (Static Single Assignment)

CFR uses a variant of SSA form in the **Op03** stage to track variable versions and simplify data flow analysis.

*   **SSAIdent**: A unique identifier for a version of a variable. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdent.java]()
*   **SSAIdentifiers**: A container mapping `LValue` (like local variables) to their current `SSAIdent`. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:61]()
*   **Slot**: Represents a JVM local variable index. In Op02, these are tracked via `localVariablesBySlot`. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:85]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:61-79](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:84-85]()

---

## Type System Concepts

CFR maintains a sophisticated type system to handle generics, primitives, and class hierarchies.

*   **JavaTypeInstance**: The base interface for all types in CFR. [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java]()
*   **InferredJavaType**: A wrapper that allows types to be refined during analysis. Multiple expressions may point to the same `InferredJavaType` instance, allowing type information to propagate (e.g., if a variable is passed to a method requiring `char`, the inferred type of that variable becomes `char`). [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:39-60]()
*   **BindingSuperContainer**: Stores information about superclasses and interfaces with their generic bindings. [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java]()
*   **RawJavaType**: Represents primitive types (INT, BOOLEAN, etc.) and the special `NULL` type. [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java]()

### Type Hierarchy and Inference

**Diagram: Type System Abstractions**
```mermaid
graph BT
    subgraph "JavaTypeInstance Hierarchy"
        JavaRefTypeInstance["JavaRefTypeInstance (Classes)"]
        JavaArrayTypeInstance["JavaArrayTypeInstance"]
        JavaGenericRefTypeInstance["JavaGenericRefTypeInstance"]
        RawJavaType["RawJavaType (Primitives)"]
        
        JavaRefTypeInstance -- "implements" --> JTI["JavaTypeInstance"]
        JavaArrayTypeInstance -- "implements" --> JTI
        JavaGenericRefTypeInstance -- "extends" --> JavaRefTypeInstance
        RawJavaType -- "implements" --> JTI
    end

    subgraph "Inference Wrapper"
        IJT["InferredJavaType"]
        IJT -- "points to" --> JTI
    end
```
Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:16-38](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:25](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:1]()

---

## Sugar and Resugaring

"Sugar" refers to high-level Java constructs that are compiled into simpler bytecode patterns. "Resugaring" is the process of recovering these high-level constructs.

*   **ConstructorInvokationSimple**: A standard `new X()` call. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java]()
*   **ConstructorInvokationAnonymousInner**: An anonymous class instantiation, which requires resugaring the `InnerClass` and its constructor. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java]()
*   **Enum Resugaring**: Handled by `EnumClassRewriter` and `MethodPrototype.hide(int)` to remove synthetic arguments (like `name` and `ordinal`) from enum constructors. [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:119-125]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:104-125](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:1]()

---

## Block and Control Flow Identifiers

*   **BlockIdentifier**: A unique ID used to mark a range of instructions belonging to a specific structure (like a `try` block or a `loop`). [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockIdentifier.java]()
*   **InstrIndex**: A comparable index used to maintain the linear order of instructions even as the graph is manipulated. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:59]()
*   **containedInBlocks**: A set of `BlockIdentifier`s that a specific statement belongs to. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:73]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:59-73]()

---

## Recovery System

CFR employs a progressive recovery system when standard decompilation fails. This is controlled by `RecoveryOptions`.

*   **RecoveryOptions**: A collection of `RecoveryOption` flags that are toggled when analysis fails. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-115]()
*   **DecompilerComment**: Metadata added to the output to explain why certain code looks the way it does or to warn about failed analysis (e.g., `AGGRESSIVE_EXCEPTION_AGG`). [src/org/benf/cfr/reader/util/DecompilerComment.java]()
*   **TypeClash**: A situation where SSA analysis finds a variable used as two incompatible types, requiring the `RECOVER_TYPECLASHES` strategy. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:100]()

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-130](), [src/org/benf/cfr/reader/util/DecompilerComment.java:1]()

---

## JVM Abstractions

*   **ClassFile**: The internal representation of a `.class` file, containing the constant pool, fields, and methods. [src/org/benf/cfr/reader/entities/ClassFile.java:91]()
*   **ConstantPool**: The JVM constant pool, accessed frequently to resolve names, types, and literals. [src/org/benf/cfr/reader/entities/constantpool/ConstantPool.java]()
*   **AttributeCode**: The attribute containing the actual bytecode of a method. [src/org/benf/cfr/reader/entities/attributes/AttributeCode.java]()
*   **JVMInstr**: An enum representing individual JVM opcodes (e.g., `aload_0`, `invokevirtual`). [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java]()

Sources: [src/org/benf/cfr/reader/entities/ClassFile.java:91-118](), [src/org/benf/cfr/reader/entities/Method.java:94-105]()