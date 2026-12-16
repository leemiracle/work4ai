<!-- source: DeepWiki mcp.deepwiki.com · repo syssec-utd/pylingual · page 3 Control Flow Reconstruction · fetched 2026-11-16 -->

# Control Flow Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/control_flow_reconstruction/cfg.py](pylingual/control_flow_reconstruction/cfg.py)
- [pylingual/control_flow_reconstruction/templates/CDG.py](pylingual/control_flow_reconstruction/templates/CDG.py)
- [pylingual/control_flow_reconstruction/utils.py](pylingual/control_flow_reconstruction/utils.py)

</details>



Control Flow Reconstruction is the core system that reconstructs Python control structures (loops, conditionals, exception handlers, etc.) from bytecode using template-based pattern matching on control flow graphs. This system takes a control flow graph built from bytecode instructions and iteratively applies templates to condense the graph into high-level control structures that can be converted back to Python source code.

For information about specific template types like loops and exception handling, see [Exception Handling Templates](#3.1), [Loop Templates](#3.2), [Block Templates](#3.3), [Conditional Templates](#3.4), and [Context Manager and Generator Templates](#3.5). For details on the underlying template definition system, see [Template System Architecture](#3.6).

## CFG Class and Graph Representation

The `CFG` class extends NetworkX's `DiGraph` to represent control flow as a directed graph where nodes are control flow templates and edges represent execution flow between them.

```mermaid
graph TB
    subgraph "CFG Structure"
        START["start: MetaTemplate"]
        INST1["InstTemplate"]
        INST2["InstTemplate"] 
        BLOCK["BlockTemplate"]
        END["end: MetaTemplate"]
    end
    
    subgraph "Node Types"
        METATEMPLATE["MetaTemplate<br/>start/end markers"]
        INSTTEMPLATE["InstTemplate<br/>individual bytecode instructions"]
        CONTROLFLOWTEMPLATE["ControlFlowTemplate<br/>high-level constructs"]
    end
    
    subgraph "Edge Categories"
        NATURAL["Natural: sequential flow"]
        CONDITIONAL["Conditional: branch conditions"] 
        EXCEPTION["Exception: exception handling"]
        META["Meta: graph structure"]
    end
    
    START --> INST1
    INST1 --> INST2
    INST2 --> BLOCK
    BLOCK --> END
    
    METATEMPLATE --- START
    INSTTEMPLATE --- INST1
    CONTROLFLOWTEMPLATE --- BLOCK
    
    style METATEMPLATE fill:#e8f4fd
    style INSTTEMPLATE fill:#fff2e8
    style CONTROLFLOWTEMPLATE fill:#e8f5e8
```

The CFG manages bytecode through an `EditableBytecode` instance and provides methods for graph analysis including dominator trees, loop detection, and visualization. Key methods include:

- `from_graph()`: Creates a CFG from a NetworkX graph and bytecode
- `iterate()`: Triggers template matching and graph reduction
- `cdg()`: Builds a Control Dependence Graph as fallback
- `is_loop_header()`: Identifies loop header nodes using dominance analysis

Sources: [pylingual/control_flow_reconstruction/cfg.py:21-196]()

## Template Definition System

Templates are defined using a domain-specific language built around three core functions: `T()` for templates, `N()` for nodes, and `E()` for edges.

```mermaid
graph TD
    subgraph "Template DSL Components"
        T_FUNC["T() Function<br/>Creates Template objects"]
        N_FUNC["N() Function<br/>Creates NodeTemplate builders"]
        E_FUNC["E() Function<br/>Creates EdgeMatcher objects"]
    end
    
    subgraph "Node Configuration"
        CONDITIONS["Node Conditions<br/>.with_cond(), .of_type()"]
        EDGES["Edge Specifications<br/>Natural, Conditional, Exception, Meta"]
        OPTIONAL["Optional Nodes<br/>.optional()"]
    end
    
    subgraph "Edge Types"
        EDGETEMPLATE["EdgeTemplate<br/>exact node matches"]
        OPTIONALEDGE["OptionalEdge<br/>optional connections"]
        EXITABLEEDGE["ExitableEdge<br/>can exit template"]
        RAISEOUTEDGE["RaiseOutEdge<br/>exception propagation"]
    end
    
    T_FUNC --> N_FUNC
    N_FUNC --> CONDITIONS
    N_FUNC --> EDGES
    N_FUNC --> OPTIONAL
    E_FUNC --> EDGETEMPLATE
    E_FUNC --> OPTIONALEDGE
    E_FUNC --> EXITABLEEDGE
    E_FUNC --> RAISEOUTEDGE
```

### Template Construction Example

Templates are built by specifying nodes and their connections:

| Function | Purpose | Example Usage |
|----------|---------|---------------|
| `T(root, **nodes)` | Define template with root node | `T("header", header=N(...), body=N(...))` |
| `N(*edges)` | Define node with edge specifications | `N("body", "exit", None, "exc")` |
| `E._()` | Create edge matchers | `E._("target")`, `E._("target?")`, `E._("target.")` |

Node conditions can be chained using methods like `.with_cond()`, `.of_type()`, and `.with_in_deg()`. The system supports optional nodes with `.optional()` and automatic exception handling with the `~` and `+` operators.

Sources: [pylingual/control_flow_reconstruction/utils.py:166-378]()

## Template Matching and Graph Reduction

The control flow reconstruction process operates through iterative template matching and graph condensation using a priority-based system.

```mermaid
flowchart TD
    START["CFG with bytecode instructions"] --> ITER["iterate()"]
    
    subgraph MATCHING["Template Matching Loop"]
        PRIORITY["Apply templates by priority:<br/>Exception(65.30) → Loop(35.29) → Block(26.19)<br/>→ With/Generator(19.97) → Conditional(17.10)"]
        TRYMATCH["template.try_match(cfg, node)"]
        CHECKMATCH{"Match found?"}
        CONDENSE["condense_mapping()"]
        CONTINUE{"More templates<br/>to try?"}
    end
    
    subgraph CONDENSATION["Graph Condensation"]
        REMOVENODES["remove_nodes()"]
        ADDTEMPLATE["Add new template node"]
        REDIRECTEDGES["Redirect in/out edges"]
        GRAPHREDUCE["Graph size reduced"]
    end
    
    ITER --> PRIORITY
    PRIORITY --> TRYMATCH
    TRYMATCH --> CHECKMATCH
    CHECKMATCH -->|Yes| CONDENSE
    CHECKMATCH -->|No| CONTINUE
    CONDENSE --> REMOVENODES
    REMOVENODES --> ADDTEMPLATE
    ADDTEMPLATE --> REDIRECTEDGES
    REDIRECTEDGES --> GRAPHREDUCE
    GRAPHREDUCE --> CONTINUE
    CONTINUE -->|Yes| PRIORITY
    CONTINUE -->|No| CHECKDONE{"Single node<br/>remaining?"}
    CHECKDONE -->|No| CDG["CDG Fallback"]
    CHECKDONE -->|Yes| SUCCESS["Reconstruction complete"]
    CDG --> SUCCESS
```

The `condense_mapping()` function is central to this process, taking matched nodes and replacing them with a single template node while preserving graph connectivity. This function:

1. Creates a new template instance from matched nodes
2. Removes the matched nodes from the CFG
3. Redirects incoming and outgoing edges to the new template node
4. Continues iteration until the graph reduces to a single node

Sources: [pylingual/control_flow_reconstruction/utils.py:422-463]()

## Template Registration and Priority System

Templates are registered using the `@register_template` decorator with priority values that determine matching order. Higher priority templates are matched first to ensure correct reconstruction of nested control structures.

| Template Category | Priority | Purpose |
|------------------|----------|---------|
| Exception Templates | 65.30 | `try-except-finally` constructs |
| Loop Templates | 35.29 | `for/while` loops, `break/continue` |
| Block Templates | 26.19 | Sequential code blocks, jumps |
| With/Generator Templates | 19.97 | Context managers, generators |
| Conditional Templates | 17.10 | `if-elif-else` statements |

The priority system ensures that exception handling is recognized before loops, which are recognized before simple conditionals, preventing incorrect pattern matches in complex nested structures.

Sources: [pylingual/control_flow_reconstruction/cft.py](), [pylingual/control_flow_reconstruction/utils.py:422-463]()

## Control Dependence Graph Fallback

When template matching fails to reduce the CFG to a single node, the system falls back to using a Control Dependence Graph (CDG) to generate source code.

```mermaid
graph TD
    subgraph "CDG Construction Process"
        CFG_FAIL["Template matching incomplete"]
        BUILD_PDT["Build Post-Dominator Tree"]
        CALC_CDG["Calculate Control Dependencies"] 
        GENERATE["Generate source with CDG traversal"]
    end
    
    subgraph "CDG Properties"
        IRREDUCIBLE["Handles irreducible control flow"]
        FALLBACK["Last resort when templates fail"]
        COMMENT["Adds '# irreducible cflow' comment"]
    end
    
    CFG_FAIL --> BUILD_PDT
    BUILD_PDT --> CALC_CDG
    CALC_CDG --> GENERATE
    
    IRREDUCIBLE --> CFG_FAIL
    FALLBACK --> BUILD_PDT
    COMMENT --> GENERATE
```

The CDG system computes control dependencies between nodes by analyzing post-dominance relationships. A node A is control dependent on node B if B has multiple successors and A is post-dominated by some but not all of B's successors.

The `CDG` template has the highest priority (101) and only activates when normal template matching fails, ensuring it serves as a true fallback mechanism rather than interfering with standard reconstruction.

Sources: [pylingual/control_flow_reconstruction/templates/CDG.py:1-52](), [pylingual/control_flow_reconstruction/cfg.py:184-195]()

## Integration with Decompilation Pipeline

Control Flow Reconstruction integrates with the broader decompilation pipeline by accepting CFGs built from bytecode and producing structured templates ready for source code generation.

```mermaid
flowchart LR
    subgraph "Input"
        BYTECODE["EditableBytecode"]
        NETWORKX["NetworkX DiGraph"]
    end
    
    subgraph "Control Flow Reconstruction"
        CFG_BUILD["CFG.from_graph()"]
        TEMPLATE_MATCH["Template Matching"]
        GRAPH_REDUCE["Graph Reduction"]
    end
    
    subgraph "Output" 
        TEMPLATES["ControlFlowTemplate tree"]
        SOURCE_READY["Ready for source generation"]
    end
    
    BYTECODE --> CFG_BUILD
    NETWORKX --> CFG_BUILD
    CFG_BUILD --> TEMPLATE_MATCH
    TEMPLATE_MATCH --> GRAPH_REDUCE
    GRAPH_REDUCE --> TEMPLATES
    TEMPLATES --> SOURCE_READY
```

The system provides several extension points:

- **Template Registration**: New control structures can be added via `@register_template`
- **Node Conditions**: Custom matching logic via condition functions
- **Edge Categories**: Support for new edge types through `EdgeCategory` enum
- **Visualization**: Graph debugging through configurable visualization

This architecture allows the system to handle the complexity of Python's control structures while remaining extensible for new constructs or Python version changes.

Sources: [pylingual/control_flow_reconstruction/cfg.py:38-62](), [pylingual/control_flow_reconstruction/utils.py:380-444]()

---

