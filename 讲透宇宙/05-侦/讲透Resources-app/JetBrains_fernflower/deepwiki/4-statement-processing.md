<!-- source: DeepWiki mcp.deepwiki.com · repo JetBrains/fernflower · page 4 Statement Processing · fetched 2026-11-16 -->

# Statement Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java](src/org/jetbrains/java/decompiler/code/cfg/BasicBlock.java)
- [src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java](src/org/jetbrains/java/decompiler/main/rels/LambdaProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DecHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/StrongConnectivityHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java](src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/BasicBlockStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/GeneralStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SequenceStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/SynchronizedStatement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/CheckTypesResult.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java)
- [src/org/jetbrains/java/decompiler/util/InterpreterUtil.java](src/org/jetbrains/java/decompiler/util/InterpreterUtil.java)

</details>



Statement processing is responsible for reconstructing Java control flow structures (if statements, loops, try-catch blocks, switch statements, etc.) from analyzed bytecode control flow graphs. This system transforms the low-level control flow representation into a high-level statement hierarchy suitable for conversion back to readable Java source code.

For details on specific statement implementations, see [Statement Types](#4.1). For the algorithms used to simplify complex control flow, see [Control Flow Transformation](#4.2).

## Statement Hierarchy

The decompiler uses a comprehensive statement hierarchy where all structures inherit from the base `Statement` class. Each structure is identified by a `StatementType` and managed through specialized subclasses.

### Core Statement Types

```mermaid
graph TD
    Statement["Statement (Base Class)"] --> BasicBlockStatement["BasicBlockStatement"]
    Statement --> IfStatement["IfStatement"]  
    Statement --> SwitchStatement["SwitchStatement"]
    Statement --> DoStatement["DoStatement (Loops)"]
    Statement --> CatchStatement["CatchStatement (try-catch)"]
    Statement --> CatchAllStatement["CatchAllStatement (finally)"]
    Statement --> SynchronizedStatement["SynchronizedStatement"]
    Statement --> SequenceStatement["SequenceStatement"]
    Statement --> GeneralStatement["GeneralStatement"]
    Statement --> RootStatement["RootStatement"]
    
    DoStatement --> LoopTypes["LoopType: DO, DO_WHILE, WHILE, FOR"]
    IfStatement --> IfTypes["iftype: IFTYPE_IF, IFTYPE_IFELSE"]
    CatchStatement --> CatchTypes["CatchStatementType: NORMAL, RESOURCES"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java:1-50](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/DoStatement.java:18-25](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:22-27](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:25-28]()

### Statement Identification Pattern

Each statement type implements a static `isHead()` method. This method performs structural analysis on a candidate `Statement` (usually a `BasicBlockStatement`) to determine if it can form the head of a more complex structure.

| Statement Type | Recognition Criteria |
|----------------|---------------------|
| `IfStatement` | Head is a `BASIC_BLOCK` ending in an `IF` opcode [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:161-164]() |
| `SwitchStatement` | Head is a `BASIC_BLOCK` ending in a `SWITCH` opcode [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:156-157]() |
| `CatchStatement` | Head has unique predecessor exceptions and valid handlers [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:74-80]() |
| `CatchAllStatement` | Head has exactly one unique exception handler (typically `finally`) [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:67-75]() |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:161-190](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/SwitchStatement.java:156-172](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:74-148](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchAllStatement.java:67-100]()

## Control Flow Graph Conversion

The transition from raw `BasicBlock` objects to a `Statement` hierarchy is managed by `DomHelper`. It converts a `ControlFlowGraph` into a `RootStatement` containing a nested tree of statements.

### CFG to Statement Mapping

```mermaid
graph LR
    subgraph "Code Entity Space (CFG)"
        BB["BasicBlock"]
        CFG["ControlFlowGraph"]
    </subgraph>

    subgraph "Natural Language Space (Statements)"
        BBS["BasicBlockStatement"]
        RS["RootStatement"]
        GS["GeneralStatement"]
    end

    BB -- "wrapped by" --> BBS
    CFG -- "graphToStatement()" --> RS
    BBS -- "contained in" --> GS
    GS -- "contained in" --> RS
```

The process involves:
1. Creating `BasicBlockStatement` instances for every `BasicBlock` in the graph [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:47-52]().
2. Connecting statements via `StatEdge` objects based on the original graph successors [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:71-95]().
3. Handling exception edges by mapping them to handler statements [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:98-106]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:45-111]()

## Analysis and Transformation

Once the initial hierarchy is built, Fernflower applies several passes to simplify the graph into high-level Java constructs.

### Dominance Analysis
`DomHelper` calculates post-dominators to identify where branches merge, which is critical for determining the scope of `if` and `try` blocks [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:113-185](). `FastExtendedPostdominanceHelper` provides more advanced analysis for complex irreducible graphs [src/org/jetbrains/java/decompiler/modules/decompiler/decompose/FastExtendedPostdominanceHelper.java:24-76]().

### Label Management
`LabelHelper` identifies where explicit labels and `break`/`continue` statements are required. It "lowers" closures and identifies edges that cannot be represented by standard block nesting [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:29-51]().

### Variable and Type Analysis
`VarTypeProcessor` traverses the statement tree to calculate variable types, specifically handling variables introduced in `catch` and `finally` blocks [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:41-86]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/DomHelper.java:113-185](), [src/org/jetbrains/java/decompiler/modules/decompiler/LabelHelper.java:26-51](), [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarTypeProcessor.java:66-86]()

## Java Code Generation

The final stage of statement processing is the conversion to Java source code via the `toJava()` method implemented by every `Statement` subclass.

### Code Generation Workflow

```mermaid
graph TD
    ToJVM["Statement.toJava()"]
    ToJVM --> Defs["ExprProcessor.listToJava(varDefinitions)"]
    ToJVM --> Head["Output Header (e.g., 'if (cond) {')"]
    ToJVM --> Body["ExprProcessor.jmpWrapper(body)"]
    ToJVM --> Tail["Output Footer (e.g., '}')"]

    subgraph "Helper Classes"
        EP["ExprProcessor"]
        BMT["BytecodeMappingTracer"]
    end

    Body -- "uses" --> EP
    ToJVM -- "tracks lines with" --> BMT
```

Key features of code generation:
- **Nesting**: `ExprProcessor.jmpWrapper` is used to recursively generate code for nested statements while handling indentation [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:230]().
- **Line Mapping**: `BytecodeMappingTracer` tracks the relationship between original bytecode offsets and generated source lines [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:187-191]().
- **Simplification**: Helpers like `ConcatenationHelper` are called during or before generation to simplify complex expressions (like string concatenation) back into readable forms [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:31-44]().

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/stats/IfStatement.java:193-232](), [src/org/jetbrains/java/decompiler/modules/decompiler/stats/CatchStatement.java:151-199](), [src/org/jetbrains/java/decompiler/modules/decompiler/ConcatenationHelper.java:31-44]()

---

