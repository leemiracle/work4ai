<!-- source: DeepWiki mcp.deepwiki.com · repo JetBrains/fernflower · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/CodeConstants.java](src/org/jetbrains/java/decompiler/code/CodeConstants.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/AssertProcessor.java](src/org/jetbrains/java/decompiler/main/AssertProcessor.java)
- [src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java](src/org/jetbrains/java/decompiler/main/ClassReference14Processor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeMappingTracer.java)
- [src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java](src/org/jetbrains/java/decompiler/main/collectors/BytecodeSourceMapper.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java](src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java)
- [src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java](src/org/jetbrains/java/decompiler/modules/code/DeadCodeHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/FinallyProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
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
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/DirectGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/FlattenStatementsHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarDefinitionHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsProcessor.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)
- [src/org/jetbrains/java/decompiler/util/InterpreterUtil.java](src/org/jetbrains/java/decompiler/util/InterpreterUtil.java)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the Fernflower decompiler. It serves as a technical reference for onboarding engineers to understand the mapping between high-level decompilation concepts and their implementation in the code.

## Core Domain Terms

| Term | Definition | Key Code Pointers |
| :--- | :--- | :--- |
| **Exprent** | Short for "Expression". The base class for all code elements that yield a value or perform an operation within a statement. | `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:30-30]()` |
| **Statement** | A high-level control flow unit (e.g., `IfStatement`, `DoStatement`). Statements form a hierarchical tree representing the program structure. | `[src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:36-36]()` |
| **Struct** | Classes prefixed with `Struct` represent the raw, static structure of the Java class file as parsed from bytecode. | `[src/org/jetbrains/java/decompiler/struct/StructClass.java:27-27]()`, `[src/org/jetbrains/java/decompiler/struct/StructMethod.java:25-25]()` |
| **Wrapper** | Classes ending in `Wrapper` contain the state of a class or method during the active decompilation process, including the statement graph and variable analysis. | `[src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:29-29]()`, `[src/org/jetbrains/java/decompiler/main/rels/MethodWrapper.java:18-18]()` |
| **LVT** | Local Variable Table. A bytecode attribute used to recover original variable names and scopes. | `[src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java:13-13]()` |
| **SSA** | Static Single Assignment. A form where every variable is assigned exactly once. Fernflower uses a sparse SSA representation for type inference. | `[src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java:31-31]()` |

**Sources:** `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java]()`, `[src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java]()`, `[src/org/jetbrains/java/decompiler/struct/attr/StructLocalVariableTableAttribute.java]()`

---

## Technical Jargon & Abbreviations

### CFG (Control Flow Graph)
The initial representation of a method's logic, consisting of `BasicBlock` objects connected by edges. It is constructed directly from the `InstructionSequence` of a `StructMethod`.
*   **Implementation:** `[src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:32-32]()`
*   **Data Flow:** `ControlFlowGraph` -> `DomHelper` (Dominance analysis) -> `Statement` hierarchy.

### VarVersion
A pair consisting of a variable index and a version number. Used during SSA construction and variable renaming to distinguish between different usages of the same stack slot or local variable index.
*   **Implementation:** `[src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersion.java:10-10]()`
*   **Usage in Code:** `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:147-149]()`

### Exprent Types
Fernflower categorizes expressions into specific types for specialized processing:
*   **InvocationExprent:** Represents method calls (`invokevirtual`, `invokestatic`, etc.). `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:43-43]()`
*   **NewExprent:** Represents object or array instantiation. `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:30-30]()`
*   **FunctionExprent:** Represents operators like `+`, `-`, `&&`, and casts. `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:29-29]()`
*   **ConstExprent:** Represents literal values (null, numbers, strings). `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:31-31]()`

**Sources:** `[src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java]()`

---

## System Architecture Diagrams

### From Bytecode Structure to Decompiled Source
The following diagram illustrates how the system transitions from "Natural Language" domain concepts to specific "Code Entities" during the high-level decompilation flow.

**Decompilation Entity Mapping**
```mermaid
graph TD
    subgraph "Bytecode Representation Space"
        A["Class File"] -- "parsed into" --> B["StructClass"]
        C["Method Body"] -- "parsed into" --> D["StructMethod"]
        E["Bytecode Instructions"] -- "wrapped in" --> F["InstructionSequence"]
    end

    subgraph "Processing & Analysis Space"
        B -- "managed by" --> G["ClassWrapper"]
        D -- "processed by" --> H["MethodProcessorRunnable"]
        F -- "converted to" --> I["ControlFlowGraph"]
        I -- "structured into" --> J["RootStatement"]
    end

    subgraph "Output Generation Space"
        J -- "serialized by" --> K["ClassWriter"]
        K -- "writes to" --> L["TextBuffer"]
        L -- "final result" --> M["Java Source Code"]
    end

    style B font-weight:bold
    style G font-weight:bold
    style H font-weight:bold
    style J font-weight:bold
```
**Sources:** `[src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:29-34]()`, `[src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:49-58]()`, `[src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java:55-57]()`, `[src/org/jetbrains/java/decompiler/main/ClassWriter.java:18-18]()`

### Expression System Hierarchy
This diagram maps Java language expressions to the `Exprent` hierarchy in the codebase.

**Expression Entity Association**
```mermaid
graph TD
    subgraph "Language Concept"
        LC1["Method Call"]
        LC2["Object Creation"]
        LC3["Math/Logic Ops"]
        LC4["Variable Access"]
        LC5["Constants"]
    end

    subgraph "Code Entity (Exprent Subclasses)"
        E1["InvocationExprent"]
        E2["NewExprent"]
        E3["FunctionExprent"]
        E4["VarExprent"]
        E5["ConstExprent"]
    end

    LC1 --> E1
    LC2 --> E2
    LC3 --> E3
    LC4 --> E4
    LC5 --> E5

    E1 & E2 & E3 & E4 & E5 -- "Inherit from" --> BASE["Exprent"]
```
**Sources:** `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:30-30]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:43-43]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:30-30]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:29-29]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:40-40]()`, `[src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:31-31]()`

---

## Key Processing Classes

### ClassesProcessor
The central coordinator for loading and processing classes. It maintains the `ClassNode` tree which represents the relationship between outer classes, inner classes, and lambdas.
*   **Code Pointer:** `[src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:32-32]()`
*   **Key Function:** `loadClasses(IMemberIdentifierRenamer helper)` parses the input and initializes the node structure. `[src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:124-124]()`

### MethodProcessorRunnable
A task-based processor that handles the decompilation of a single method. It executes the pipeline: CFG construction -> Structuring -> Variable Analysis -> SSA.
*   **Code Pointer:** `[src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:49-49]()`
*   **Key Function:** `codeToJava(...)` is the entry point for the method decompilation logic. `[src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-96]()`

### DecompilerContext
A thread-local container that holds the current state of the decompiler, including preferences, the current `StructContext`, and the `CancellationManager`.
*   **Code Pointer:** `[src/org/jetbrains/java/decompiler/main/DecompilerContext.java:23-23]()`
*   **Usage:** Used throughout the codebase to access shared services without passing them through every function signature.

**Sources:** `[src/org/jetbrains/java/decompiler/main/ClassesProcessor.java]()`, `[src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java]()`, `[src/org/jetbrains/java/decompiler/main/DecompilerContext.java]()`