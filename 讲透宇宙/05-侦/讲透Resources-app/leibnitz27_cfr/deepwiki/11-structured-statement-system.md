<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 11 Structured Statement System · fetched 2026-11-16 -->

# Structured Statement System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java](src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java)

</details>



## Purpose and Scope

The Structured Statement System represents the final intermediate representation (Op04) in CFR's decompilation pipeline. After bytecode has been transformed through Op01, Op02, and Op03 stages, the Op04 stage produces properly nested, hierarchical statements that directly map to Java source code constructs. This system defines the `StructuredStatement` interface and its implementations, which form a tree structure representing control flow blocks, loops, conditionals, and other Java statements ready for output generation.

For information about the preceding transformation stages, see [Bytecode Analysis Pipeline](#4). For details on how these statements are converted to text output, see [Output Generation](#9).

---

## StructuredStatement Interface

The `StructuredStatement` interface defines the contract that all structured statement types must implement. It serves as the foundation for the Op04 representation and provides methods for transformation, scope management, and code generation.

### Core Interface Contract

```mermaid
graph TB
    StructuredStatement["StructuredStatement<br/>(Interface)"]
    
    subgraph "Container Management"
        GetContainer["getContainer()<br/>Op04StructuredStatement"]
        SetContainer["setContainer(container)"]
    end
    
    subgraph "Block Hierarchy"
        ClaimBlock["claimBlock(innerBlock, blockId, blocks)"]
        InformBlock["informBlockHeirachy(blockIds)"]
        GetBreakable["getBreakableBlockOrNull()"]
    end
    
    subgraph "Transformation"
        TransformChildren["transformStructuredChildren(transformer, scope)"]
        TransformReverse["transformStructuredChildrenInReverse(...)"]
        RewriteExprs["rewriteExpressions(rewriter)"]
    end
    
    subgraph "Scope Management"
        TraceScope["traceLocalVariableScope(discoverer)"]
        MarkCreator["markCreator(scopedEntity, hint)"]
        AlwaysDefines["alwaysDefines(scopedEntity)"]
        CanDefine["canDefine(scopedEntity, cache)"]
    end
    
    subgraph "Properties"
        IsStructured["isProperlyStructured()"]
        IsRecursive["isRecursivelyStructured()"]
        IsScopeBlock["isScopeBlock()"]
        SupportsBreak["supportsBreak()"]
        SupportsContinue["supportsContinueBreak()"]
    end
    
    subgraph "Output"
        Dump["dump(dumper)"]
        Linearize["linearizeInto(out)"]
        CollectTypes["collectTypeUsages(collector)"]
    end
    
    StructuredStatement --> GetContainer
    StructuredStatement --> SetContainer
    StructuredStatement --> ClaimBlock
    StructuredStatement --> InformBlock
    StructuredStatement --> GetBreakable
    StructuredStatement --> TransformChildren
    StructuredStatement --> TransformReverse
    StructuredStatement --> RewriteExprs
    StructuredStatement --> TraceScope
    StructuredStatement --> MarkCreator
    StructuredStatement --> AlwaysDefines
    StructuredStatement --> CanDefine
    StructuredStatement --> IsStructured
    StructuredStatement --> IsRecursive
    StructuredStatement --> IsScopeBlock
    StructuredStatement --> SupportsBreak
    StructuredStatement --> SupportsContinue
    StructuredStatement --> Dump
    StructuredStatement --> Linearize
    StructuredStatement --> CollectTypes
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:21-80]()

### Key Interface Methods

For details, see [StructuredStatement Interface](#11.1).

| Method | Purpose |
|--------|---------|
| `getContainer()` / `setContainer()` | Links statement to its containing `Op04StructuredStatement` wrapper [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:23-25]() |
| `claimBlock()` | Called during nesting to claim child blocks when entering a scope [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:27-27]() |
| `transformStructuredChildren()` | Recursively applies transformers to child statements [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:31-31]() |
| `rewriteExpressions()` | Applies expression-level transformations [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:36-36]() |
| `traceLocalVariableScope()` | Discovers variable declarations and usage for proper scoping [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:52-52]() |
| `markCreator()` | Marks this statement as the declaration point for a variable [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:54-54]() |
| `isScopeBlock()` | Returns true if this statement introduces a new variable scope [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:64-64]() |
| `linearizeInto()` | Flattens the statement tree into a linear sequence for output [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:50-50]() |
| `dump()` | Generates the final Java source code representation (via `Dumpable`) [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:21-21]() |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:21-80]()

---

## Block and Nesting

The `Block` class is the primary container for a sequence of structured statements and represents Java's `{ }` block syntax. It manages the containment hierarchy of `Op04StructuredStatement` objects.

For details, see [Block and Nesting](#11.2).

### Block Structure and Operations

```mermaid
graph TB
    Block["Block"]
    
    subgraph "State"
        ContainedStmts["containedStatements<br/>LinkedList&lt;Op04StructuredStatement&gt;"]
        Indenting["indenting: boolean<br/>Whether to output braces"]
        BlockId["blockIdentifier: BlockIdentifier<br/>Optional label"]
    end
    
    subgraph "Operations"
        AddStatement["addStatement(stm)"]
        RemoveLast["removeLastContinue(block)<br/>removeLastGoto()<br/>removeLastNVReturn()"]
        GetLast["getLast()<br/>Returns last non-comment statement"]
        FlattenOthers["flattenOthersIn()"]
    end
    
    Block --> ContainedStmts
    Block --> Indenting
    Block --> BlockId
    Block --> AddStatement
    Block --> RemoveLast
    Block --> GetLast
    Block --> FlattenOthers
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:30-161]()

### Key Block Features
- **Containment:** Blocks hold a `LinkedList` of `Op04StructuredStatement` wrappers [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:34-34]().
- **Flattening:** `flattenOthersIn()` collapses nested blocks that don't require explicit braces [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:63-80]().
- **Linearization:** Blocks linearize by adding a `BeginBlock` marker, their children, and an `EndBlock` marker [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:487-493]().

---

## Variable Scope Discovery

The structured statement system participates in variable scope discovery through the `LValueScopeDiscoverer` visitor pattern. This process determines where variables should be declared in the final source code.

For details, see [Variable Scope Discovery](#11.3).

### Discovery Mechanism

```mermaid
graph TB
    Discoverer["LValueScopeDiscoverer"]
    
    subgraph "Structured Entity Space"
        Block_trace["Block.traceLocalVariableScope()"]
        For_trace["StructuredFor.traceLocalVariableScope()"]
        Iter_trace["StructuredIter.traceLocalVariableScope()"]
        Assign_trace["StructuredAssignment.traceLocalVariableScope()"]
    end
    
    subgraph "Scope Actions"
        EnterBlock["scopeDiscoverer.enterBlock(this)"]
        LeaveBlock["scopeDiscoverer.leaveBlock(this)"]
        MarkCreator["stmt.markCreator(lvalue, hint)"]
    end
    
    Discoverer --> Block_trace
    Block_trace --> EnterBlock
    Block_trace --> LeaveBlock
    
    Discoverer --> MarkCreator
    MarkCreator --> StructuredAssignment["StructuredAssignment.markCreator()"]
    MarkCreator --> StructuredFor["StructuredFor.markCreator()"]
```

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:496-504]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:108-146]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:83-103]()

### Creator Marking
- **Assignment:** `StructuredAssignment` can be marked as a creator, which changes its output from `x = 1` to `int x = 1` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:63-71]().
- **For Loops:** `StructuredFor` and `StructuredIter` are scope blocks [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:87-89]() and often declare their own loop variables within the `for(...)` header [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:63-83]().
- **Placement:** If a variable is discovered to be local to a `Block`, the discoverer calls `markCreator` on the block, which may insert a `StructuredDefinition` at the top of the block [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:510-521]().

---

## Loop and Control Flow Statements

The system includes specialized statements for Java control flow constructs.

### Loop Statements
- **StructuredFor:** Represents `for(init; cond; update)` loops [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:32-46]().
- **StructuredIter:** Represents enhanced `for(var : iterable)` loops [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java:20-30]().
- **StructuredWhile/Do:** Standard loop constructs (not shown in provided snippets but part of the hierarchy).

### Simple Statements
- **StructuredAssignment:** Represents variable assignments [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:26-44]().
- **AbstractPlaceholder:** Base for non-code markers like `BeginBlock` and `EndBlock` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java:23-23]().

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:32-46]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java:20-30]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:26-44]()

---

