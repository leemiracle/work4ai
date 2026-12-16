<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Condition Processing · fetched 2026-11-16 -->

# Condition Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/condition_processor.py](angr/analyses/decompiler/condition_processor.py)
- [angr/analyses/decompiler/optimization_passes/flip_boolean_cmp.py](angr/analyses/decompiler/optimization_passes/flip_boolean_cmp.py)
- [angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py](angr/analyses/decompiler/optimization_passes/lowered_switch_simplifier.py)
- [angr/analyses/decompiler/region_identifier.py](angr/analyses/decompiler/region_identifier.py)
- [angr/analyses/decompiler/structuring/dream.py](angr/analyses/decompiler/structuring/dream.py)
- [angr/analyses/decompiler/structuring/phoenix.py](angr/analyses/decompiler/structuring/phoenix.py)
- [angr/analyses/decompiler/structuring/recursive_structurer.py](angr/analyses/decompiler/structuring/recursive_structurer.py)
- [angr/analyses/decompiler/structuring/structurer_base.py](angr/analyses/decompiler/structuring/structurer_base.py)
- [angr/analyses/decompiler/utils.py](angr/analyses/decompiler/utils.py)
- [tests/analyses/decompiler/test_lowered_switch_simplifier.py](tests/analyses/decompiler/test_lowered_switch_simplifier.py)

</details>



The `ConditionProcessor` class is responsible for **simplifying boolean expressions** during control flow structuring. Complex conditional logic from binary code—involving comparisons, logical operations, and control flow predicates—is converted into canonical, simplified forms suitable for generating readable C code. This process involves bidirectional translation between AIL expressions and Claripy symbolic ASTs, allowing algebraic simplification and boolean minimization to be applied.

Condition simplification is essential because:
- **Binary compiler output** often contains redundant or obfuscated conditionals.
- **SSA form and optimization passes** can introduce complex nested conditions.
- **Control flow structuring** requires clean predicates for if/else/loop generation.
- **Human readability** benefits from minimized boolean expressions (e.g., `!(a && b)` becomes `!a || !b`).

For information about the structuring algorithms that use condition processing, see [Phoenix Structurer](#6.4.2) and [DREAM and SAILR Structurers](#6.4.3). For the broader context of control flow structuring, see [Control Flow Structuring](#6.4).

Sources: [angr/analyses/decompiler/condition_processor.py:247-263](), [angr/analyses/decompiler/condition_processor.py:1165-1189]()

## Overview and Architecture

The `ConditionProcessor` acts as the central hub for all condition-related operations during decompilation. It maintains mappings between AIL expressions and symbolic representations while computing conditions that describe when code regions are executed.

Title: ConditionProcessor Architecture and Data Flow
```mermaid
graph TB
    subgraph "Input Sources"
        AIL["AIL Expressions<br/>(ConditionalJump, BinaryOp)"]
        CFG["Control Flow Graph<br/>(NetworkX DiGraph)"]
        Blocks["AIL Blocks<br/>(ailment.Block)"]
    end
    
    subgraph "ConditionProcessor Core"
        CondProc["ConditionProcessor"]
        Mapping["_condition_mapping<br/>(AIL to Claripy mapping)"]
        OpMap["_ail2claripy_op_mapping<br/>(Operation converters)"]
    end
    
    subgraph "Condition Computation"
        EdgeCond["recover_edge_condition()<br/>Extract predicates"]
        ReachCond["recover_reaching_conditions()<br/>Compute path conditions"]
        GuardCond["guarding_conditions<br/>Divergence conditions"]
    end
    
    subgraph "Output Representations"
        Claripy["Claripy ASTs<br/>(claripy.And, claripy.Or)"]
        AILOut["AIL Expressions<br/>(BinaryOp, UnaryOp)"]
        Structured["Structured Nodes<br/>(ConditionNode, LoopNode)"]
    end
    
    AIL --> CondProc
    CFG --> EdgeCond
    Blocks --> EdgeCond
    
    CondProc --> Mapping
    CondProc --> OpMap
    
    CondProc --> EdgeCond
    CondProc --> ReachCond
    EdgeCond --> ReachCond
    
    EdgeCond --> Claripy
    ReachCond --> GuardCond
    
    Claripy --> AILOut
    AILOut --> Structured
    
    ReachCond -.stores.-> GuardDict
```

Sources: [angr/analyses/decompiler/condition_processor.py:212-235](), [angr/analyses/decompiler/condition_processor.py:327-447]()

## AIL to Claripy Conversion

The condition processor converts AIL expressions into Claripy symbolic ASTs to enable symbolic reasoning and simplification. This conversion is essential for combining conditions, checking equivalence, and performing boolean simplification.

Title: AIL Condition to Claripy AST Conversion
```mermaid
graph LR
    subgraph "AIL Expression Types"
        BinOp["BinaryOp<br/>(CmpEQ, CmpLT, etc)"]
        UnOp["UnaryOp<br/>(Not, Neg)"]
        LogOp["Logical Ops<br/>(LogicalAnd, LogicalOr)"]
        Var["Variables<br/>(Register, VirtualVariable)"]
    end
    
    subgraph "Conversion Layer"
        Converter["claripy_ast_from_ail_condition()"]
        OpMapping["_ail2claripy_op_mapping"]
        DummyVar["_dummy_bvs() / _dummy_bools()"]
    end
    
    subgraph "Claripy AST Types"
        Compare["Comparison<br/>(==, !=, <, >, etc)"]
        Logic["Logic<br/>(And, Or, Not)"]
        BV["BitVectors<br/>(BVS, BVV)"]
        Bool["Booleans<br/>(BoolS, true/false)"]
    end
    
    BinOp --> Converter
    UnOp --> Converter
    LogOp --> Converter
    Var --> Converter
    
    Converter --> OpMapping
    OpMapping --> Compare
    OpMapping --> Logic
    
    Var --> DummyVar
    DummyVar --> BV
    DummyVar --> Bool
```

Sources: [angr/analyses/decompiler/condition_processor.py:747-850](), [angr/analyses/decompiler/condition_processor.py:102-205]()

### Operation Mapping Table

The `_ail2claripy_op_mapping` dictionary defines how AIL operations translate to Claripy operations:

| AIL Operation | Claripy Equivalent | Notes |
|---------------|-------------------|-------|
| `CmpEQ` | `==` | Equality comparison |
| `CmpNE` | `!=` | Inequality comparison |
| `CmpLE` | `<=` (unsigned) | Less or equal |
| `CmpLEs` | `claripy.SLE` | Signed less or equal |
| `CmpLT` | `<` (unsigned) | Less than |
| `CmpLTs` | `claripy.SLT` | Signed less than |
| `CmpGE` | `>=` (unsigned) | Greater or equal |
| `CmpGEs` | `claripy.SGE` | Signed greater or equal |
| `CmpGT` | `>` (unsigned) | Greater than |
| `CmpGTs` | `claripy.SGT` | Signed greater than |
| `LogicalAnd` | `claripy.And` | Boolean AND |
| `LogicalOr` | `claripy.Or` | Boolean OR |
| `Not` | `claripy.Not` | Boolean negation |

Sources: [angr/analyses/decompiler/condition_processor.py:141-183]()

### Handling Unsupported Operations

For operations without direct Claripy equivalents (e.g., floating-point comparisons or rotations), the processor creates dummy symbolic variables using `_dummy_bvs()` or `_dummy_bools()`. These maintain structural integrity while preserving the original AIL expression in the `_condition_mapping`:

```python
# Example of dummy mapping for complex AIL operations
"CmpF": lambda expr, _, m, *args: _dummy_bvs(expr, m),
"Rol": lambda expr, _, m, *args: _dummy_bvs(expr, m),
```

Sources: [angr/analyses/decompiler/condition_processor.py:185-205](), [angr/analyses/decompiler/condition_processor.py:90-100]()

## Edge Condition Recovery

Edge condition recovery extracts the predicate that determines when control flows from one node to another. This is fundamental for understanding conditional branches.

Title: Edge Condition Recovery Workflow
```mermaid
graph TB
    subgraph "Input"
        SrcNode["Source Node<br/>(Block/SequenceNode)"]
        DstNode["Destination Node<br/>(Block/GraphRegion)"]
        Edge["Edge in Graph<br/>(src, dst)"]
    end
    
    subgraph "Extraction Methods"
        CondNode["ConditionNode Check<br/>Direct condition access"]
        LastStmt["Last Statement Analysis<br/>ConditionalJump extraction"]
        EdgeData["Edge Data<br/>Stored edge type"]
    end
    
    subgraph "Processing"
        ExtractPred["_extract_predicate()<br/>Parse conditional jump"]
        Opposite["have_opposite_edge_conditions()<br/>Check for negation"]
        Simplify["simplify_condition()<br/>Boolean simplification"]
    end
    
    subgraph "Output"
        Predicate["Edge Predicate<br/>(claripy.ast.Bool)"]
        Cached["edge_conditions dict<br/>(src, dst) -> condition"]
    end
    
    SrcNode --> CondNode
    SrcNode --> LastStmt
    Edge --> EdgeData
    
    CondNode --> ExtractPred
    LastStmt --> ExtractPred
    EdgeData --> ExtractPred
    
    ExtractPred --> Opposite
    ExtractPred --> Simplify
    
    Opposite --> Predicate
    Simplify --> Predicate
    
    Predicate --> Cached
```

Sources: [angr/analyses/decompiler/condition_processor.py:281-313](), [angr/analyses/decompiler/condition_processor.py:706-746]()

### Optimized Condition Checking

The `have_opposite_edge_conditions()` method provides an optimized check for whether two edges have negated conditions without full symbolic evaluation:

1. **Fast path**: If source is a `SequenceNode` ending with `ConditionNode`, directly check if destinations match true/false branches [angr/analyses/decompiler/condition_processor.py:240-246]().
2. **ConditionalJump check**: Verify the last statement is a conditional jump with targets matching the destinations [angr/analyses/decompiler/condition_processor.py:250-263]().
3. **Fallback**: Perform full condition recovery and check if `Not(cond1) == cond2` symbolically [angr/analyses/decompiler/condition_processor.py:273-280]().

Sources: [angr/analyses/decompiler/condition_processor.py:236-280]()

## Reaching Condition Computation

Reaching conditions describe under what conditions a particular node is reachable from the entry point. This is crucial for generating accurate if-statements.

Title: Reaching Condition Calculation Logic
```mermaid
graph TB
    subgraph "Input Graph Analysis"
        Region["GraphRegion<br/>(acyclic assumed)"]
        EdgeConds["Edge Conditions<br/>(recover_edge_conditions)"]
        TopoSort["Quasi-topological Sort<br/>(GraphUtils)"]
    end
    
    subgraph "Reaching Condition Algorithm"
        Init["Head Node<br/>reaching_condition = true()"]
        Iterate["For each node in topo order"]
        Combine["Combine Predecessor Conditions<br/>Or(And(pred_reach, edge_cond))"]
    end
    
    subgraph "Special Handling"
        Switch["Switch-Case Entries<br/>jump_target_var == addr"]
        PostDom["Post-dominator Check<br/>Always reachable if post-dom"]
        Simplify["simplify_condition()<br/>Reduce complexity"]
    end
    
    subgraph "Output"
        ReachDict["reaching_conditions dict<br/>node -> claripy AST"]
        GuardDict["guarding_conditions dict<br/>node -> divergence negation"]
    end
    
    Region --> EdgeConds
    EdgeConds --> TopoSort
    
    TopoSort --> Init
    Init --> Iterate
    Iterate --> Combine
    
    Combine --> Switch
    Combine --> PostDom
    Combine --> Simplify
    
    Simplify --> ReachDict
    
    Region --> GuardDict
    ReachDict --> GuardDict
```

Sources: [angr/analyses/decompiler/condition_processor.py:327-447]()

### Algorithm Details

The `recover_reaching_conditions()` method implements a forward dataflow analysis:

1. **Initialize**: Set entry node reaching condition to `claripy.true()` [angr/analyses/decompiler/condition_processor.py:350-353]().
2. **Iterate in topological order**: For each node, combine conditions from all predecessors:
   `reaching_cond = Or(And(pred_cond1, edge_cond1), And(pred_cond2, edge_cond2), ...)` [angr/analyses/decompiler/condition_processor.py:382-392]().
3. **Switch-case entries**: Create synthetic conditions using `jump_target_var == node.addr` [angr/analyses/decompiler/condition_processor.py:370-375]().
4. **Guarding Conditions**: Computed for nodes where paths converge, describing divergences that *don't* lead to the node [angr/analyses/decompiler/condition_processor.py:406-447]().

Sources: [angr/analyses/decompiler/condition_processor.py:327-447]()

## Claripy to AIL Conversion

After symbolic reasoning, Claripy ASTs are converted back to AIL expressions via `convert_claripy_bool_ast()` [angr/analyses/decompiler/condition_processor.py:851-1040]().

Title: Claripy AST to AIL Expression Conversion
```mermaid
graph TB
    subgraph "Input Claripy ASTs"
        And["claripy.And"]
        Or["claripy.Or"]
        Not["claripy.Not"]
        Compare["Comparison<br/>(==, !=, <, >, etc)"]
        BV["BitVectors<br/>(BVS)"]
    end
    
    subgraph "Conversion Process"
        Conv["convert_claripy_bool_ast()"]
        UnifyOp["_unify_local_variables()<br/>Handle operator variants"]
        Memo["memo dict<br/>(Cache conversions)"]
        CondMap["_condition_mapping<br/>(Retrieve original AIL)"]
    end
    
    subgraph "Output AIL"
        BinOpAIL["BinaryOp<br/>(CmpEQ, CmpLT, etc)"]
        UnOpAIL["UnaryOp<br/>(Not)"]
        LogOpAIL["BinaryOp<br/>(LogicalAnd, LogicalOr)"]
        VarAIL["Original AIL Expression<br/>(from mapping)"]
    end
    
    And --> Conv
    Or --> Conv
    Not --> Conv
    Compare --> Conv
    BV --> Conv
    
    Conv --> UnifyOp
    Conv --> Memo
    Conv --> CondMap
    
    UnifyOp --> BinOpAIL
    CondMap --> VarAIL
    
    Conv --> BinOpAIL
    Conv --> UnOpAIL
    Conv --> LogOpAIL
```

Sources: [angr/analyses/decompiler/condition_processor.py:851-1040]()

### Integration with Structured Nodes

The method `remove_claripy_bool_asts()` recursively traverses a structured node tree (e.g., `SequenceNode`, `ConditionNode`, `LoopNode`) and replaces all internal Claripy AST conditions with AIL expressions [angr/analyses/decompiler/condition_processor.py:448-540]().

| Node Type | Fields Processed |
|-----------|------------------|
| `ConditionNode` | `condition`, `reaching_condition` |
| `LoopNode` | `condition` |
| `CodeNode` | `reaching_condition` |
| `SwitchCaseNode` | `switch_expr` |

Sources: [angr/analyses/decompiler/condition_processor.py:455-538]()

## Condition Simplification Strategy

The `simplify_condition()` method [angr/analyses/decompiler/condition_processor.py:1165-1189]() orchestrates the reduction of complex boolean logic:

1. **Claripy Simplification**: Uses `claripy.simplify()` for algebraic transformations (De Morgan's laws, distribution) [angr/analyses/decompiler/condition_processor.py:1182]().
2. **Peephole Optimizations**: Applies specific AIL-level rules like `InvertNegatedLogicalConjunctionsAndDisjunctions` and `RemoveRedundantNots` [angr/analyses/decompiler/condition_processor.py:1185-1186]().

Sources: [angr/analyses/decompiler/condition_processor.py:1165-1189](), [angr/analyses/decompiler/condition_processor.py:19-20]()

## Utility Methods

The `ConditionProcessor` provides helpers for statement extraction from structured nodes:

- `get_last_statement(node)`: Retrieves the final statement of a block or structured node [angr/analyses/decompiler/condition_processor.py:541-607]().
- `get_last_statements(node)`: Handles branching nodes (like `ConditionNode`) by returning a list of terminal statements from all paths [angr/analyses/decompiler/condition_processor.py:608-699]().

Sources: [angr/analyses/decompiler/condition_processor.py:541-699]()

---

