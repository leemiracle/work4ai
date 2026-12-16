<!-- source: DeepWiki mcp.deepwiki.com · repo hx1997/dayu · page 6 Control Flow Structuring · fetched 2026-11-16 -->

# Control Flow Structuring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/passes/control_flow_structuring.py](decompile/passes/control_flow_structuring.py)
- [docs/how_it_works.md](docs/how_it_works.md)

</details>



Control Flow Structuring is a critical component of the dayu decompiler responsible for recovering high-level control flow constructs (such as if-statements, loops, and switch cases) from the Control Flow Graph (CFG). This pass transforms the flat, unstructured representation of code into a hierarchical structure that resembles human-written code, which is essential for producing readable pseudocode output.

This page details the structural analysis algorithm implementation used in dayu, which is based on the approach described in "Advanced Compiler Design and Implementation" by Steven S. Muchnick.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#2.1). For details on how Control Flow Graphs are constructed, see [Control Flow Graph](#2.3).

Sources: [decompile/passes/control_flow_structuring.py:23-30](), [docs/how_it_works.md:142-166]()

## Algorithm Overview

The structural analysis algorithm used for control flow structuring follows an iterative region-based approach:

1. Find dominators in the control flow graph
2. Perform a post-order traversal of the CFG
3. Identify regions (patterns) in the CFG
4. Reduce (or collapse) identified regions into single nodes
5. Repeat steps 2-4 until the entire CFG is reduced to a single node

The key insight behind this approach is that common control flow structures like if-statements and loops create recognizable patterns in the control flow graph. By identifying and reducing these patterns iteratively, we can reconstruct the original high-level control structures.

```mermaid
flowchart TD
    subgraph "Control Flow Structuring Algorithm"
        A["Find Dominators"] --> B["Post-order Traversal"]
        B --> C["Identify Region"]
        C --> D{"Region Type?"}
        D -->|"Acyclic"| E["Reduce to Block, IfThen, or IfThenElse"]
        D -->|"Cyclic"| F["Reduce to SelfLoop, WhileLoop, or NaturalLoop"]
        E --> G{"More to process?"}
        F --> G
        G -->|"Yes"| B
        G -->|"No"| H["Structured Pseudocode"]
    end
```

Sources: [decompile/passes/control_flow_structuring.py:123-157](), [docs/how_it_works.md:142-166]()

## Region Types

The algorithm identifies two major categories of regions:

### Acyclic Regions

Acyclic regions are control flow patterns that don't contain cycles:

1. **Block**: Sequential blocks with one entry and one exit
2. **IfThen**: Conditional branch with one taken path
3. **IfThenElse**: Conditional branch with two possible paths

### Cyclic Regions

Cyclic regions are control flow patterns that contain cycles (loops):

1. **SelfLoop**: A basic block that jumps back to itself
2. **WhileLoop**: A loop with a condition at the beginning
3. **NaturalLoop**: A general loop structure with one entry point

```mermaid
flowchart TD
    subgraph "Acyclic Regions"
        subgraph "Block"
            B1["Block 1"] --> B2["Block 2"] --> B3["Block 3"]
        end
        
        subgraph "IfThen"
            I1["Condition"] -->|"True"| I2["Then Block"]
            I1 -->|"False"| I3["Exit"]
            I2 --> I3
        end
        
        subgraph "IfThenElse"
            E1["Condition"] -->|"True"| E2["Then Block"]
            E1 -->|"False"| E3["Else Block"]
            E2 --> E4["Exit"]
            E3 --> E4
        end
    end
    
    subgraph "Cyclic Regions"
        subgraph "SelfLoop"
            S1["Loop Block"] --> S1
        end
        
        subgraph "WhileLoop"
            W1["Loop Header"] -->|"Condition True"| W2["Loop Body"]
            W2 --> W1
            W1 -->|"Condition False"| W3["Exit"]
        end
        
        subgraph "NaturalLoop"
            N1["Entry"] --> N2["Loop Body"]
            N2 --> N3["Back Edge Source"]
            N3 --> N1
            N1 -->|"Exit Condition"| N4["Exit"]
        end
    end
```

Sources: [decompile/passes/control_flow_structuring.py:11-20](), [decompile/passes/control_flow_structuring.py:165-225]()

## Implementation

The `ControlFlowStructuring` class is implemented as a `MethodPass` and operates on the high-level IR representation. It's designed to be used in the final stages of decompilation once all optimizations have been applied.

```mermaid
classDiagram
    class MethodPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    class ControlFlowStructuring {
        -struct_of: dict
        -struct_type: dict
        -structures: OrderedSet
        -struct_nodes: dict
        -dominators: dict
        +run_on_method(method: IRMethod)
        -structural_analysis(method: IRMethod)
        -find_dominators(method: IRMethod, reverse_graph: bool)
        -acyclic_region_type(node: IRBlock, nset: OrderedSet)
        -cyclic_region_type(node: IRBlock, nset: OrderedSet)
        -reduce(method: IRMethod, rtype: RegionType, node_set: OrderedSet)
        -create_node_with_rtype(parent_method: IRMethod, node_set: OrderedSet, rtype: RegionType)
        -replace(method: IRMethod, node: IRBlock, node_set: OrderedSet)
    }
    
    class RegionType {
        <<enumeration>>
        Block
        IfThen
        IfThenElse
        Case
        Proper
        SelfLoop
        WhileLoop
        NaturalLoop
        Improper
    }
    
    MethodPass <|-- ControlFlowStructuring
    ControlFlowStructuring --> RegionType
```

Sources: [decompile/passes/control_flow_structuring.py:23-46]()

### Key Methods

The implementation contains several key methods:

1. **run_on_method()**: Entry point for the control flow structuring process
2. **structural_analysis()**: Main algorithm implementation
3. **find_dominators()**: Computes dominance relationships between blocks
4. **acyclic_region_type()**: Identifies acyclic regions (if statements, sequential blocks)
5. **cyclic_region_type()**: Identifies cyclic regions (loops)
6. **reduce()**: Transforms a region into a single block with the appropriate structure
7. **create_node_with_rtype()**: Creates a new node with the appropriate structured code
8. **replace()**: Updates the CFG by replacing the region with the new structured node

Sources: [decompile/passes/control_flow_structuring.py:45-486]()

## Structural Analysis Process

The structural analysis algorithm begins with finding dominators, which is a fundamental property used to identify back edges and loops in the control flow graph. A block X dominates block Y if all paths from the entry point to Y must go through X.

### Finding Dominators

The dominator finding algorithm builds a set of dominators for each block in the control flow graph. This information is essential for identifying cycles and proper regions.

```python
dominators = {
    block1: {block1},                       # A block always dominates itself
    block2: {block1, block2},               # If block1 is the entry point
    block3: {block1, block3},               # Block3 is dominated by block1 and itself
    # ...
}
```

Sources: [decompile/passes/control_flow_structuring.py:78-115]()

### Region Identification and Reduction

After finding dominators, the algorithm traverses the CFG in post-order, which helps ensure inner regions are processed before outer ones. For each node encountered:

1. Try to identify an acyclic region starting from this node
2. If none is found, try to identify a cyclic region
3. If a region is identified, reduce it to a single node and update the CFG

When a region is reduced, a new block is created that contains the structured code representing that region. For example, a WhileLoop region is transformed into a block containing a while statement with the loop condition and body.

```mermaid
flowchart TD
    subgraph "Before Reduction" 
        A1["Header"] -->|"Condition True"| B1["Body"]
        B1 --> A1
        A1 -->|"Condition False"| C1["Exit"]
    end
    
    subgraph "After Reduction"
        A2["while (condition) {
            body statements
        }"] --> C2["Exit"]
    end
```

Sources: [decompile/passes/control_flow_structuring.py:227-468]()

## Region Type Examples

### IfThen Region

An IfThen region consists of a conditional block that branches to a "then" block when a condition is true, and to an exit block when the condition is false.

```mermaid
flowchart TD
    subgraph "IfThen Region Pattern"
        A["Condition Block"] -->|"Condition True"| B["Then Block"]
        A -->|"Condition False"| C["Exit Block"]
        B --> C
    end
```

When this pattern is identified, it's transformed into a single block with an if statement:

```
if (condition) {
    then block statements
}
```

Sources: [decompile/passes/control_flow_structuring.py:345-386]()

### WhileLoop Region

A WhileLoop region consists of a header block that checks a condition, a body block that executes when the condition is true, and an exit block that's reached when the condition is false.

```mermaid
flowchart TD
    subgraph "WhileLoop Region Pattern"
        A["Header Block"] -->|"Condition True"| B["Body Block"]
        B --> A
        A -->|"Condition False"| C["Exit Block"]
    end
```

When this pattern is identified, it's transformed into a single block with a while loop:

```
while (condition) {
    body block statements
}
```

Sources: [decompile/passes/control_flow_structuring.py:240-295]()

### SelfLoop Region

A SelfLoop region is the simplest form of loop where a block jumps back to itself.

```mermaid
flowchart TD
    subgraph "SelfLoop Region Pattern"
        A["Loop Block"] --> A
    end
```

This is transformed into a do-while(true) loop:

```
do {
    loop block statements
} while (true);
```

Sources: [decompile/passes/control_flow_structuring.py:332-344]()

## Limitations and Future Work

Currently, the implementation does not handle improper regions, which are regions that don't fit into any of the predefined patterns. As mentioned in the code:

```
# FIXME: handle Improper regions
```

Improper regions typically require edge splitting techniques, where certain edges are removed and replaced with goto statements to transform the improper region into a proper one.

Additionally, the current implementation doesn't handle more complex control structures like switch-case statements (although there is a RegionType.Case enum value defined).

Future enhancements could include:
1. Support for improper regions
2. Recognition of switch-case patterns
3. Optimization of the generated structured code

Sources: [decompile/passes/control_flow_structuring.py:219]()

## Integration with the Decompilation Pipeline

Control Flow Structuring is one of the final passes in the decompilation pipeline, applied during the HLIR to Pseudocode transformation stage. It operates after variable allocation but before the final code generation.

```mermaid
flowchart LR
    subgraph "HLIR to Pseudocode Stage"
        VarAlloc["Variable Allocation"] --> PropAccess["Property Access Prettify"] 
        PropAccess --> MethodCall["Method Call Prettify"]
        MethodCall --> ControlFlow["Control Flow Structuring"]
        ControlFlow --> Pseudocode["Final Pseudocode"]
    end
```

By this stage, the code has already gone through extensive optimization and transformation, making it easier to identify control flow patterns accurately.

Sources: [docs/how_it_works.md:141-166]()

---

