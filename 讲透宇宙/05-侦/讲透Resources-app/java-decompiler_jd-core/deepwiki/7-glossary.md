<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-core · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/BaseExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LoopStatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/LoopStatementMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/ChangeFrameOfLocalVariablesVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/ChangeFrameOfLocalVariablesVisitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateOuterFieldTypeVisitor.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateOuterFieldTypeVisitor.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java)

</details>



## Purpose and Scope
This page defines the central terminology, concepts, data structures, and architectural components used throughout `jd-core`. It serves as a reference guide linking natural language terms to their corresponding code entities, classes, and mechanisms within the decompiler codebase.

---

## Term Definitions

### 1. Internal Type Name
* **Definition**: The internal representation of a class or interface name as defined by the Java Virtual Machine Specification (JVMS §4.2.1), where package components and enclosing names are separated by forward slashes (`/`) instead of dots (`.`), and nested classes use a dollar sign (`$`). For example, `java/lang/String` or `org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser`.
* **Code Entities**: Referenced via `ClassFile#getInternalTypeName()` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:71] and `ObjectType`.

### 2. Basic Block
* **Definition**: A straight-line sequence of bytecode instructions with no branches (no jumps into or out of the middle of the block, except at the entry and exit points). Basic blocks form the nodes of a Control Flow Graph (`ControlFlowGraph`).
* **Code Entities**: `BasicBlock` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:22], `ControlFlowGraph` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:23].

### 3. Control Flow Graph (CFG)
* **Definition**: A directed graph representing all paths that might be traversed through a method's bytecode during its execution. The graph consists of `BasicBlock` nodes connected by edges representing conditional branches, unconditional jumps, or sequential execution.
* **Code Entities**: `ControlFlowGraph`, reduced via `ControlFlowGraphReducer` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:19].

### 4. Fragment
* **Definition**: A structural unit in the source generation backend that wraps collections of tokens, representing elements such as compilation units, imports, or layout structures before being written out by a `Printer`.
* **Code Entities**: `Fragment` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:12], `Fragments`.

### 5. Token
* **Definition**: The atomic lexical unit emitted during code formatting and source generation (e.g., keyword tokens, operator tokens, text tokens, reference tokens, and line number tokens).
* **Code Entities**: `KeywordToken` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:35], `TextToken`, `ReferenceToken` [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:164], `PrintTokenVisitor`.

### 6. Bridge Method
* **Definition**: A synthetic method generated by the Java compiler (typically to support covariant return types or generic type erasure) that delegates calls to another method with matching semantics.
* **Code Entities**: `UpdateBridgeMethodTypeVisitor` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java:21].

### 7. Binder
* **Definition**: Utility components responsible for mapping generic type parameters to actual type arguments across class signatures, method declarations, and expressions.
* **Code Entities**: `AbstractTypeParametersToTypeArgumentsBinder` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:59], `Java5TypeParametersToTypeArgumentsBinder` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:78], `BindTypesToTypesVisitor` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/TypeMaker.java:19].

### 8. Frame (Scope Frame)
* **Definition**: Represents lexical scopes for local variables and blocks during statement generation, tracking variable declarations, lifetimes, and nesting.
* **Code Entities**: `LocalVariableMaker`, `ChangeFrameOfLocalVariablesVisitor` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/ChangeFrameOfLocalVariablesVisitor.java:19].

### 9. Watchdog
* **Definition**: A safety and cycle-detection mechanism used during CFG reduction, loop structuring, and statement generation to prevent infinite loops or excessive iterations when processing malformed or complex control flow graphs.
* **Code Entities**: `WatchDog` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java:82].

---

## Architectural Mapping Diagram

The following diagram illustrates how natural language concepts map to concrete classes within the `jd-core` codebase:

```mermaid
graph TD
    A["Internal Type Name"] --> B["ObjectType / ClassFile.getInternalTypeName()"]
    C["Basic Block & CFG"] --> D["BasicBlock & ControlFlowGraph"]
    E["Fragment & Token"] --> F["Fragment & KeywordToken / ReferenceToken"]
    G["Bridge Method"] --> H["UpdateBridgeMethodTypeVisitor"]
    I["Binder"] --> J["AbstractTypeParametersToTypeArgumentsBinder"]
    K["Frame"] --> L["LocalVariableMaker"]
    M["Watchdog"] --> N["WatchDog"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:22-79](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java:82](), [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:12-35]()*, [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/visitor/UpdateJavaSyntaxTreeStep0Visitor.java:21]()

---

## Decompilation Lifecycle Terms

```mermaid
sequenceDiagram
    participant Loader as Loader API
    participant Deserializer as ClassFileDeserializer
    participant CFG as ControlFlowGraph / BasicBlock
    participant Statement as StatementMaker / ByteCodeParser
    participant Backend as Fragmenter / Tokenizer

    Loader->>Deserializer: Read .class bytes
    Deserializer->>CFG: Build BasicBlocks & CFG
    CFG->>Statement: Parse Bytecode & Reduce CFG (WatchDog)
    Statement->>Backend: Generate AST & Java Syntax
    Backend->>Printer: Emit Tokens & Fragments
```
*Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java:85-110](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/StatementMaker.java:79-121](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:21-62]()*, [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/ExpressionVisitor.java:46-60]()