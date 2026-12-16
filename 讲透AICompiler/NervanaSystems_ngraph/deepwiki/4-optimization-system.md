<!-- source: DeepWiki mcp.deepwiki.com · repo NervanaSystems/ngraph · page 4 Optimization System · fetched 2026-11-17 -->

# Optimization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/pass/algebraic_simplification.cpp](src/ngraph/pass/algebraic_simplification.cpp)
- [src/ngraph/pass/concat_fusion.cpp](src/ngraph/pass/concat_fusion.cpp)
- [src/ngraph/pass/cse.cpp](src/ngraph/pass/cse.cpp)
- [src/ngraph/pass/like_replacement.cpp](src/ngraph/pass/like_replacement.cpp)
- [src/ngraph/pass/nop_elimination.cpp](src/ngraph/pass/nop_elimination.cpp)
- [src/ngraph/pass/nop_elimination.hpp](src/ngraph/pass/nop_elimination.hpp)
- [src/ngraph/pass/reshape_sinking.cpp](src/ngraph/pass/reshape_sinking.cpp)
- [src/ngraph/pass/reshape_sinking.hpp](src/ngraph/pass/reshape_sinking.hpp)
- [src/ngraph/runtime/cpu/op/batch_norm_relu.cpp](src/ngraph/runtime/cpu/op/batch_norm_relu.cpp)
- [src/ngraph/runtime/cpu/pass/cpu_collapse_dims.cpp](src/ngraph/runtime/cpu/pass/cpu_collapse_dims.cpp)
- [src/ngraph/runtime/cpu/pass/cpu_horizontal_fusion.cpp](src/ngraph/runtime/cpu/pass/cpu_horizontal_fusion.cpp)
- [test/algebraic_simplification.cpp](test/algebraic_simplification.cpp)
- [test/backend/slice.in.cpp](test/backend/slice.in.cpp)
- [test/concat_fusion.cpp](test/concat_fusion.cpp)
- [test/control_dependencies.cpp](test/control_dependencies.cpp)
- [test/copy.cpp](test/copy.cpp)
- [test/cse.cpp](test/cse.cpp)
- [test/nop_elimination.cpp](test/nop_elimination.cpp)
- [test/reshape_elimination.cpp](test/reshape_elimination.cpp)
- [test/reshape_sinking.cpp](test/reshape_sinking.cpp)
- [test/zero_dim_tensor_elimination.cpp](test/zero_dim_tensor_elimination.cpp)

</details>



The nGraph Optimization System provides a comprehensive framework for analyzing and transforming computational graphs to improve performance and reduce computation overhead. This system operates on the intermediate representation after graph construction but before backend compilation, applying various optimization passes to eliminate redundant operations, simplify mathematical expressions, and restructure the graph for better execution efficiency.

For information about pattern matching infrastructure and pass management details, see [Pass Infrastructure and Pattern Matching](#4.1). For specific details about constant folding optimization, see [Constant Folding](#4.2). For implementation details of algebraic simplification and other core passes, see [Algebraic Simplification and Other Passes](#4.3).

## Architecture Overview

The optimization system is built around a pass-based architecture where each optimization technique is implemented as a separate pass that can be applied to computational graphs. The system provides both function-level passes that operate on entire graphs and pattern-based passes that identify and transform specific subgraph patterns.

```mermaid
graph TB
    subgraph "Input"
        FUNC["ngraph::Function<br/>Computational Graph"]
    end
    
    subgraph "Pass Manager"
        PM["pass::Manager"]
        VALIDATE["pass::Validate"]
    end
    
    subgraph "Core Optimization Passes"
        ALG_SIMP["pass::AlgebraicSimplification"]
        CSE["pass::CommonSubexpressionElimination"] 
        NOP_ELIM["pass::NopElimination"]
        RESHAPE_SINK["pass::ReshapeSinking"]
        CONST_FOLD["pass::ConstantFolding"]
    end
    
    subgraph "Pattern Infrastructure"
        PATTERN_MATCH["pattern::Matcher"]
        GRAPH_REWRITE["pass::GraphRewrite"]
        PATTERN_OPS["pattern::op::Label<br/>pattern::op::Skip"]
    end
    
    subgraph "Output"
        OPT_FUNC["Optimized Function"]
    end
    
    FUNC --> PM
    PM --> VALIDATE
    PM --> ALG_SIMP
    PM --> CSE
    PM --> NOP_ELIM  
    PM --> RESHAPE_SINK
    PM --> CONST_FOLD
    
    ALG_SIMP --> PATTERN_MATCH
    CSE --> PATTERN_MATCH
    GRAPH_REWRITE --> PATTERN_MATCH
    PATTERN_MATCH --> PATTERN_OPS
    
    PM --> OPT_FUNC
```

Sources: [src/ngraph/pass/algebraic_simplification.cpp:827-844](), [src/ngraph/pass/cse.cpp:299-324](), [src/ngraph/pass/nop_elimination.cpp:428-444](), [src/ngraph/pass/reshape_sinking.cpp]()

## Pass Execution Pipeline

The optimization system executes passes through the `pass::Manager` which coordinates the application of multiple optimization passes in sequence. Each pass implements the `FunctionPass` interface and operates on an `ngraph::Function` object representing the computational graph.

```mermaid
graph LR
    subgraph "Pass Execution Flow"
        START["Function Input"] 
        MANAGER["pass::Manager::run_passes"]
        
        subgraph "Pass Sequence"
            P1["Pass 1<br/>run_on_function"]
            P2["Pass 2<br/>run_on_function"] 
            P3["Pass N<br/>run_on_function"]
        end
        
        MODIFIED{"Graph Modified?"}
        RESULT["Optimized Function"]
    end
    
    START --> MANAGER
    MANAGER --> P1
    P1 --> P2
    P2 --> P3
    P3 --> MODIFIED
    MODIFIED -->|Yes| RESULT
    MODIFIED -->|No| RESULT
```

Each pass returns a boolean indicating whether the graph was modified, allowing the pass manager to track optimization progress and potentially re-run passes that may benefit from previous transformations.

Sources: [src/ngraph/pass/algebraic_simplification.cpp:827](), [src/ngraph/pass/cse.cpp:299](), [src/ngraph/pass/nop_elimination.cpp:428]()

## Core Optimization Passes

### Algebraic Simplification

The `AlgebraicSimplification` pass applies mathematical identities and simplifications to reduce computation complexity. It maintains a registry of operation types mapped to specific simplification functions.

```mermaid
graph TB
    subgraph "AlgebraicSimplification"
        MAIN["AlgebraicSimplification::run_on_function"]
        OPS_MAP["ops_to_simplifiers<br/>unordered_map"]
        
        subgraph "Simplification Functions"
            SIMP_ADD["simplify_add<br/>a + 0 → a"]
            SIMP_MUL["simplify_multiply<br/>a * 1 → a<br/>a * 0 → 0"]
            SIMP_GATHER["simplify_gather<br/>gather whole tensor → identity"]
            SIMP_CONCAT["simplify_concat<br/>slice+concat → identity"]
        end
        
        NODE_ITER["For each node in graph"]
        TYPE_CHECK["Check node type_info"]
        APPLY["Apply simplification"]
    end
    
    MAIN --> NODE_ITER
    NODE_ITER --> TYPE_CHECK
    TYPE_CHECK --> OPS_MAP
    OPS_MAP --> SIMP_ADD
    OPS_MAP --> SIMP_MUL  
    OPS_MAP --> SIMP_GATHER
    OPS_MAP --> SIMP_CONCAT
    SIMP_ADD --> APPLY
    SIMP_MUL --> APPLY
    SIMP_GATHER --> APPLY
    SIMP_CONCAT --> APPLY
```

Sources: [src/ngraph/pass/algebraic_simplification.cpp:807-825](), [src/ngraph/pass/algebraic_simplification.cpp:827-844](), [src/ngraph/pass/algebraic_simplification.cpp:424-485]()

### Common Subexpression Elimination

The `CommonSubexpressionElimination` pass identifies and merges duplicate computations in the graph. It uses a hash-based approach with `NodeKey` objects to efficiently compare nodes for structural equivalence.

```mermaid
graph TB
    subgraph "CSE Implementation"
        CSE_MAIN["CommonSubexpressionElimination::run_on_function"]
        EXPR_MAP["expressions<br/>unordered_map<NodeKey, Node>"]
        
        subgraph "Node Comparison"
            NODE_KEY["NodeKey<br/>type_index + inputs"]
            CSE_HANDLERS["ops_to_cse_handlers<br/>comparison functions"]
            
            subgraph "Handler Functions"
                CSE_UNARY["cse_unarywise<br/>compare input"]
                CSE_BINARY["cse_binarywise<br/>compare inputs + commutativity"]
                CSE_CONST["cse_constant<br/>compare values"]
                CSE_RESHAPE["cse_reshape<br/>compare order + shape"]
            end
        end
        
        HASH["hash<NodeKey><br/>type + argument IDs"]
        REPLACE["replace_node"]
    end
    
    CSE_MAIN --> EXPR_MAP
    CSE_MAIN --> NODE_KEY
    NODE_KEY --> CSE_HANDLERS
    NODE_KEY --> HASH
    
    CSE_HANDLERS --> CSE_UNARY
    CSE_HANDLERS --> CSE_BINARY
    CSE_HANDLERS --> CSE_CONST
    CSE_HANDLERS --> CSE_RESHAPE
    
    EXPR_MAP --> REPLACE
```

Sources: [src/ngraph/pass/cse.cpp:299-324](), [src/ngraph/pass/cse.cpp:214-255](), [src/ngraph/pass/cse.cpp:171-209](), [src/ngraph/pass/cse.cpp:67-166]()

### NOP Elimination

The `NopElimination` pass removes operations that have no computational effect, such as identity reshapes, empty reductions, and redundant type conversions.

```mermaid
graph TB
    subgraph "NOP Elimination"
        NOP_MAIN["NopElimination::run_on_function"]
        DISPATCHER["dispatcher<br/>NodeTypeInfo → function"]
        
        subgraph "Elimination Functions"
            ELIM_NOP["eliminate_nop<br/>input_shape == output_shape"]
            ELIM_SUM["eliminate_sum<br/>empty reduction_axes"]
            ELIM_CONVERT["eliminate_convert<br/>same element type"]
            ELIM_RESHAPE["eliminate_reshape_v1<br/>identity reshape"]
            ELIM_SQUEEZE["eliminate_squeeze/unsqueeze<br/>redundant dimension ops"]
        end
        
        REPLACE_OUT["replace_output_update_name"]
    end
    
    NOP_MAIN --> DISPATCHER
    DISPATCHER --> ELIM_NOP
    DISPATCHER --> ELIM_SUM
    DISPATCHER --> ELIM_CONVERT
    DISPATCHER --> ELIM_RESHAPE
    DISPATCHER --> ELIM_SQUEEZE
    
    ELIM_NOP --> REPLACE_OUT
    ELIM_SUM --> REPLACE_OUT
    ELIM_CONVERT --> REPLACE_OUT
    ELIM_RESHAPE --> REPLACE_OUT
    ELIM_SQUEEZE --> REPLACE_OUT
```

Sources: [src/ngraph/pass/nop_elimination.cpp:428-444](), [src/ngraph/pass/nop_elimination.cpp:415-426](), [src/ngraph/pass/nop_elimination.cpp:47-93]()

## Optimization Pass Categories

The optimization system organizes passes into several categories based on their transformation approach:

| Category | Purpose | Example Passes |
|----------|---------|----------------|
| **Algebraic** | Apply mathematical identities | `AlgebraicSimplification` |
| **Structural** | Remove redundant operations | `NopElimination`, `ReshapeSinking` |
| **Data Flow** | Eliminate duplicate computations | `CommonSubexpressionElimination` |
| **Constant** | Pre-compute constant expressions | `ConstantFolding` |
| **Fusion** | Combine operations for efficiency | `ConcatFusion` |

### Reshape Optimization

The `ReshapeSinking` pass attempts to move reshape operations toward graph inputs to reduce the number of transformations and enable better optimization opportunities downstream.

```mermaid
graph TB
    subgraph "Reshape Sinking"
        SINK_MAIN["ReshapeSinking::run_on_function"]
        RESHAPE_MAP["ReshapeMap<br/>Node → Reshape mapping"]
        
        subgraph "Sinking Operations"
            SINK_UNARY["sink_unary<br/>propagate through elementwise"]
            SINK_BINARY["sink_binary<br/>handle different orders"]
            SINK_SLICE["sink_slice<br/>transform coordinates"]
            MATERIALIZE["materialize_shapes<br/>insert actual reshapes"]
        end
        
        SWIM["swim<br/>push reshapes toward parameters"]
    end
    
    SINK_MAIN --> RESHAPE_MAP
    RESHAPE_MAP --> SINK_UNARY
    RESHAPE_MAP --> SINK_BINARY
    RESHAPE_MAP --> SINK_SLICE
    RESHAPE_MAP --> MATERIALIZE
    
    SINK_BINARY --> SWIM
```

Sources: [src/ngraph/pass/reshape_sinking.cpp:316-631](), [src/ngraph/pass/reshape_sinking.cpp:150-257](), [src/ngraph/pass/reshape_sinking.cpp:284-314]()

## Integration with Graph Representation

The optimization system operates directly on the nGraph IR, leveraging the type system and shape inference to ensure correctness of transformations. Each pass validates that optimizations preserve the semantic meaning of the computation while potentially changing the graph structure.

Sources: [src/ngraph/pass/algebraic_simplification.cpp](), [src/ngraph/pass/cse.cpp](), [src/ngraph/pass/nop_elimination.cpp](), [src/ngraph/pass/reshape_sinking.cpp]()

---

