<!-- source: DeepWiki mcp.deepwiki.com · repo cea-sec/miasm · page 3 Analysis Capabilities · fetched 2026-11-16 -->

# Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ir/lift.ipynb](doc/ir/lift.ipynb)
- [doc/locationdb/locationdb.ipynb](doc/locationdb/locationdb.ipynb)
- [example/asm/simple.py](example/asm/simple.py)
- [example/disasm/dis_binary.py](example/disasm/dis_binary.py)
- [example/expression/solve_condition_stp.py](example/expression/solve_condition_stp.py)
- [example/symbol_exec/single_instr.py](example/symbol_exec/single_instr.py)
- [miasm/analysis/cst_propag.py](miasm/analysis/cst_propag.py)
- [miasm/analysis/data_flow.py](miasm/analysis/data_flow.py)
- [miasm/analysis/debugging.py](miasm/analysis/debugging.py)
- [miasm/analysis/depgraph.py](miasm/analysis/depgraph.py)
- [miasm/analysis/dse.py](miasm/analysis/dse.py)
- [miasm/analysis/modularintervals.py](miasm/analysis/modularintervals.py)
- [miasm/arch/mep/regs.py](miasm/arch/mep/regs.py)
- [miasm/arch/x86/sem.py](miasm/arch/x86/sem.py)
- [miasm/core/modint.py](miasm/core/modint.py)
- [miasm/expression/simplifications.py](miasm/expression/simplifications.py)
- [miasm/expression/simplifications_common.py](miasm/expression/simplifications_common.py)
- [miasm/expression/simplifications_explicit.py](miasm/expression/simplifications_explicit.py)
- [miasm/ir/translators/C.py](miasm/ir/translators/C.py)
- [miasm/jitter/loader/utils.py](miasm/jitter/loader/utils.py)
- [miasm/loader/minidump.py](miasm/loader/minidump.py)
- [miasm/loader/pe.py](miasm/loader/pe.py)
- [test/arch/arm/sem.py](test/arch/arm/sem.py)
- [test/arch/mep/ir/test_loadstore.py](test/arch/mep/ir/test_loadstore.py)
- [test/arch/msp430/sem.py](test/arch/msp430/sem.py)
- [test/arch/x86/sem.py](test/arch/x86/sem.py)
- [test/core/parse_asm.py](test/core/parse_asm.py)
- [test/ir/symbexec.py](test/ir/symbexec.py)

</details>



This page provides an overview of Miasm's analysis capabilities, which form a comprehensive suite of tools for analyzing binary code. These capabilities build upon Miasm's [Core Components](#2) to enable advanced program analysis, reverse engineering, and vulnerability research.

## Overview of Analysis Components

Miasm's analysis capabilities include several interrelated components that work together to analyze program behavior:

```mermaid
graph TD
    subgraph "Core Components"
        Expr["Expression System"]
        IR["IR System"]
        Arch["Architecture Support"]
    end
    
    subgraph "Analysis Capabilities"
        DFA["Data Flow Analysis"]
        DepGraph["Dependency Graph"]
        SymbExec["Symbolic Execution"]
        DSE["Dynamic Symbolic Execution"]
        ExpSimp["Expression Simplifications"]
        TypeInf["Type Inference"]
    end
    
    Expr --> DFA
    Expr --> DepGraph
    Expr --> SymbExec
    Expr --> DSE
    
    IR --> DFA
    IR --> DepGraph
    IR --> SymbExec
    IR --> TypeInf
    
    SymbExec --> DSE
    ExpSimp --> SymbExec
    ExpSimp --> DSE
```

Sources: [miasm/analysis/data_flow.py](), [miasm/analysis/depgraph.py](), [miasm/analysis/dse.py](), [miasm/expression/simplifications.py]()

## Analysis Workflow

The following diagram shows a typical analysis workflow in Miasm, from a binary file to various analysis results:

```mermaid
graph LR
    Binary["Binary File"] --> Container["Container"]
    Container --> Machine["Machine"]
    Machine --> Disassembler["Disassembler"]
    Disassembler --> AsmCFG["Assembly CFG"]
    AsmCFG --> Lifter["Lifter"]
    Lifter --> IRCFG["IR CFG"]
    
    IRCFG --> DataFlow["Data Flow Analysis"]
    IRCFG --> DepGraph["Dependency Graph"]
    IRCFG --> SymbExec["Symbolic Execution"]
    
    SymbExec --> DSE["Dynamic Symbolic Execution"]
    DSE --> Z3["Z3 Solver"]
    Z3 --> NewInputs["New Inputs"]
```

Sources: [example/symbol_exec/single_instr.py](), [miasm/analysis/dse.py](), [miasm/expression/simplifications.py]()

## Data Flow Analysis

Data flow analysis tracks how data moves through a program, which is essential for understanding program behavior and performing optimizations.

### Reaching Definitions

The `ReachingDefinitions` class computes for each assignment block the set of reaching definitions - variable definitions that reach a particular point in the program without being overwritten.

```python
# Example of creating a ReachingDefinitions object
reaching_defs = ReachingDefinitions(ircfg)
```

The computed reaching definitions can be accessed using `get_definitions(block_lbl, assignblk_index)`, which returns a dictionary mapping lvalues to the set of locations where they were defined.

### DefUse Graph

The `DiGraphDefUse` class represents a Use-Definition graph, showing how variables are defined and used throughout a program.

```mermaid
classDiagram
    class DiGraphDefUse {
        +blocks: dict
        +edge_attr: dict
        +add_node(node)
        +add_data_edge(src, dst)
        +node2lines(node)
    }
    
    class AssignblkNode {
        +label: LocKey
        +index: int
        +var: Expr
    }
    
    DiGraphDefUse "1" --> "*" AssignblkNode: contains
```

Sources: [miasm/analysis/data_flow.py:114-197]()

### Dead Code Elimination

The `DeadRemoval` class identifies and removes assignments that have no effect on the program's output, which is known as dead code elimination.

```python
# Example of performing dead code elimination
remover = DeadRemoval(lifter)
remover(ircfg)  # Modifies ircfg by removing dead code
```

Sources: [miasm/analysis/data_flow.py:211-395]()

## Dependency Graph

The dependency graph tracks data dependencies between expressions, allowing for advanced analyses like taint tracking and understanding how different parts of a program influence each other.

### DependencyNode and DependencyGraph

A `DependencyNode` represents a node in the dependency graph, corresponding to an expression at a specific location in the program. The `DependencyGraph` class builds and manages the complete dependency graph.

```mermaid
classDiagram
    class DependencyGraph {
        +heads: list
        +pending: set
        +depnodes: dict
        +relevant_nodes: set
        +links: dict
        +build_depgraph()
        +get_relevant_nodes()
    }
    
    class DependencyNode {
        +loc_key: LocKey
        +element: Expr
        +line_nb: int
    }
    
    DependencyGraph "1" --> "*" DependencyNode: contains
```

The dependency graph can be used to:
- Trace back all expressions that influence a given expression
- Identify expressions affected by a specific input
- Analyze how values propagate through a program

Sources: [miasm/analysis/depgraph.py:22-78]()

## Symbolic Execution

Symbolic execution analyzes a program by tracking symbolic values instead of concrete ones, allowing for exploration of multiple execution paths simultaneously.

### SymbolicExecutionEngine

The `SymbolicExecutionEngine` class performs symbolic execution of a program, tracking symbolic values and constraints on those values.

```python
# Example of symbolic execution
symb = SymbolicExecutionEngine(lifter)
symb.run_at(ircfg, addr)  # Execute starting at addr
```

The symbolic execution engine maintains a mapping from expressions to their symbolic values, which can be accessed through the `symbols` attribute.

```mermaid
graph TD
    subgraph "Symbolic Execution"
        SymbInit["Initialize Symbolic State"]
        SymbEval["Evaluate IR Block"]
        SymbBranch["Handle Branching"]
        SymbUpdate["Update Symbolic State"]
    end
    
    SymbInit --> SymbEval
    SymbEval --> SymbBranch
    SymbBranch --> SymbUpdate
    SymbUpdate --> SymbEval
```

Sources: [test/ir/symbexec.py](), [example/symbol_exec/single_instr.py]()

## Dynamic Symbolic Execution (DSE)

Dynamic Symbolic Execution extends symbolic execution by combining it with concrete execution, allowing for more precise analysis and exploration of execution paths.

### DSEEngine

The `DSEEngine` class performs dynamic symbolic execution, tracking both symbolic and concrete values and using constraint solving to explore different execution paths.

```python
# Example of dynamic symbolic execution
dse = DSEEngine(machine, loc_db)
dse.attach(jitter)  # Attach to a jitter for concrete execution
```

### Path Constraints and Solving

DSE can track constraints on symbolic values that must be satisfied for a particular path to be taken. These constraints can be used to generate inputs that will cause the program to follow specific paths using constraint solvers like Z3.

```mermaid
graph TD
    subgraph "Dynamic Symbolic Execution"
        ConcreteExec["Concrete Execution"]
        SymbolicTrack["Symbolic Tracking"]
        PathConstr["Path Constraint Collection"]
        ConstrSolve["Constraint Solving"]
        NewInputs["Generate New Inputs"]
    end
    
    ConcreteExec --> SymbolicTrack
    SymbolicTrack --> PathConstr
    PathConstr --> ConstrSolve
    ConstrSolve --> NewInputs
    NewInputs --> ConcreteExec
```

Sources: [miasm/analysis/dse.py:158-233](), [example/expression/solve_condition_stp.py]()

## Expression Simplifications

Expression simplifications reduce the complexity of expressions for more efficient analysis by applying transformation rules.

### ExpressionSimplifier

The `ExpressionSimplifier` class manages different simplification passes, applying them to expressions to reduce their complexity.

```python
# Using the expression simplifier
simplified = expr_simp(expr)  # Simplify an expression
```

### Simplification Passes

Miasm includes many simplification passes for different types of expressions that can be enabled or disabled based on the needs of the analysis.

| Pass Category | Description | Example |
|---------------|-------------|---------|
| Commons | Common simplifications like constant folding | `a + 0 => a` |
| Heavy | Rare passes for obfuscated code | Complex pattern matching |
| Cond | Conditional expression simplification | `(a?1:0) == 1 => a` |
| High to Explicit | Transform high-level ops to explicit computations | Flags computation |

Sources: [miasm/expression/simplifications.py:26-201](), [miasm/expression/simplifications_common.py]()

## Integration of Analysis Capabilities

Miasm's analysis capabilities are designed to work together, creating a powerful ecosystem for binary analysis:

1. **Data Flow Analysis** provides information about variable definitions and uses
2. **Dependency Graph** tracks relationships between expressions
3. **Symbolic Execution** evaluates program behavior with symbolic values
4. **Dynamic Symbolic Execution** enables path exploration and bug finding
5. **Expression Simplifications** make all analyses more efficient

This integration enables complex analyses like:

- Finding vulnerabilities by symbolically executing user input and tracking its influence
- Analyzing malware behavior without executing harmful code
- Optimizing programs by identifying dead code
- Reconstructing high-level logic from binary code

Sources: [example/expression/solve_condition_stp.py](), [test/arch/x86/sem.py](), [test/arch/arm/sem.py]()

## Example Use Cases

### Solving Conditions

Miasm can use symbolic execution and constraint solving to find inputs that satisfy specific conditions:

```python
# Excerpt from example/expression/solve_condition_stp.py
symbexec = SymbolicExecutionEngine(lifter)
cond = translator_smt2.from_expr(ExprAssign(expr_test, value))
# Solve using STP to find values that satisfy the condition
```

### Analyzing Instructions

Symbolic execution can be used to analyze the effects of individual instructions:

```python
# From example/symbol_exec/single_instr.py
symb = SymbolicExecutionEngine(lifter_model_call)
symb.run_at(ircfg, START_ADDR)
# Print modified registers and memory
symb.dump(mems=False)
```

### Debugging and Tracing

Miasm provides debugging facilities for analyzing execution step by step:

```python
# From miasm/analysis/debugging.py
# Add a breakpoint at a specific address
debugger.add_breakpoint(addr)
# Run until the breakpoint is hit
debugger.run()
```

Sources: [example/expression/solve_condition_stp.py](), [example/symbol_exec/single_instr.py](), [miasm/analysis/debugging.py]()

## Conclusion

Miasm's analysis capabilities form a comprehensive and integrated system for binary analysis, reverse engineering, and vulnerability research. By combining data flow analysis, dependency tracking, symbolic execution, and constraint solving, Miasm provides powerful tools for understanding and manipulating binary code.

---

