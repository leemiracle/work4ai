<!-- source: DeepWiki mcp.deepwiki.com · repo cea-sec/miasm · page 5 Integration and Extensions · fetched 2026-11-16 -->

# Integration and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/expression/access_c.py](example/expression/access_c.py)
- [example/expression/expr_c.py](example/expression/expr_c.py)
- [example/expression/expr_reduce.py](example/expression/expr_reduce.py)
- [example/ida/ctype_propagation.py](example/ida/ctype_propagation.py)
- [example/ida/depgraph.py](example/ida/depgraph.py)
- [example/ida/graph_ir.py](example/ida/graph_ir.py)
- [example/ida/symbol_exec.py](example/ida/symbol_exec.py)
- [example/ida/utils.py](example/ida/utils.py)
- [miasm/core/bin_stream_ida.py](miasm/core/bin_stream_ida.py)
- [test/expr_type/test_chandler.py](test/expr_type/test_chandler.py)
- [test/ir/translators/smt2.py](test/ir/translators/smt2.py)
- [test/ir/translators/z3_ir.py](test/ir/translators/z3_ir.py)

</details>



## Purpose and Scope

This document describes how Miasm integrates with external tools and supports various extensions to enhance its reverse engineering capabilities. It covers the high-level integration architecture and key extension points, including integration with IDA Pro, Z3/SMT2 solvers, and C type inference capabilities. For detailed analyses capabilities, see [Analysis Capabilities](#3).

## Integration Architecture Overview

Miasm provides a flexible architecture that allows it to integrate with various external tools and be extended in multiple ways. The framework exposes several interfaces for integration and maintains translation layers between its internal representation and external formats.

```mermaid
flowchart TD
    subgraph "Miasm Core"
        IR["IR System"]
        Expr["Expression System"]
        SymbExec["Symbolic Execution"]
    end

    subgraph "IDA Pro Integration"
        IDAPlugins["IDA Python Plugins"]
        IDAViz["Graph Visualization"]
        IDATypes["Type Propagation"]
        IDADep["Dependency Analysis"]
    end

    subgraph "SMT Integration"
        Z3Trans["Z3 Translator"]
        SMT2Trans["SMT2 Translator"]
        Solvers["Constraint Solving"]
    end

    subgraph "C Type System"
        CTypes["C Types Manager"]
        CHandler["C Handler"]
        TypeInfer["Type Inference"]
        CodeGen["C Code Generation"]
    end

    IR --> IDAViz
    Expr --> Z3Trans
    Expr --> SMT2Trans
    Z3Trans --> Solvers
    SMT2Trans --> Solvers
    SymbExec --> IDAPlugins
    SymbExec --> Z3Trans
    CTypes --> IDATypes
    CTypes --> TypeInfer
    TypeInfer --> CodeGen
    IDAPlugins --> IDAViz
    IDAPlugins --> IDADep
    IDAPlugins --> IDATypes
```

Sources: [example/ida/graph_ir.py]()), [example/ida/symbol_exec.py]()), [test/ir/translators/z3_ir.py]()), [test/ir/translators/smt2.py]()), [example/expression/access_c.py]())

## IDA Pro Integration

Miasm integrates with IDA Pro through a set of Python plugins that extend IDA's functionality with Miasm's analysis capabilities. This integration leverages IDA's user interface while using Miasm's powerful analysis engine.

### Architecture

```mermaid
flowchart TD
    subgraph "IDA Pro"
        UI["IDA UI"]
        API["IDA API"]
        Binary["Binary Data"]
    end

    subgraph "Miasm IDA Integration"
        BinStreamIDA["bin_stream_ida"]
        ActionHandlers["IDA Action Handlers"]
        Forms["IDA Forms"]
        Visualization["Visualization Tools"]
    end

    subgraph "Miasm Core"
        MiasmEngine["Miasm Engine"]
        IRSystem["IR System"]
        Lifters["Lifters"]
        SymbExec["Symbolic Execution"]
        DepGraph["Dependency Graph"]
        TypeSys["Type System"]
    end

    Binary --> BinStreamIDA
    BinStreamIDA --> MiasmEngine
    UI --> Forms
    Forms --> ActionHandlers
    ActionHandlers --> MiasmEngine
    IRSystem --> Visualization
    Visualization --> UI
    MiasmEngine --> IRSystem
    MiasmEngine --> Lifters
    MiasmEngine --> SymbExec
    MiasmEngine --> DepGraph
    MiasmEngine --> TypeSys
    API --> BinStreamIDA
```

Sources: [example/ida/graph_ir.py]()), [example/ida/utils.py]()), [miasm/core/bin_stream_ida.py]())

### Key Components

#### Binary Stream IDA

The `bin_stream_ida` class provides an implementation of Miasm's binary stream interface for IDA Pro, allowing Miasm to read binary data directly from IDA's database:

```python
class bin_stream_ida(bin_stream_str):
    """bin_stream implementation for IDA"""
    def _getbytes(self, start, l=1):
        # Reads bytes directly from IDA database
```

Sources: [miasm/core/bin_stream_ida.py:10-45]())

#### Machine Identification

Miasm can automatically detect the architecture of the binary being analyzed in IDA:

```python
def guess_machine(addr=None):
    "Return an instance of Machine corresponding to the IDA guessed processor"
    processor_name = get_inf_attr(INF_PROCNAME)
    info = idaapi.get_inf_structure()
    # Determine architecture and create appropriate Machine instance
```

Sources: [example/ida/utils.py:10-75]())

#### Integration Features

The IDA integration provides several features:

1. **IR Graph Visualization** - Displays Miasm's IR graphs in IDA
2. **Dependency Graph Analysis** - Analyzes data dependencies in IDA
3. **Type Propagation** - Propagates C types through assembly code
4. **Symbolic Execution** - Executes code symbolically and displays results

##### IR Graph Visualization

The `GraphMiasmIR` class in [example/ida/graph_ir.py]() extends IDA's `GraphViewer` to visualize Miasm's IR:

```python
class GraphMiasmIR(idaapi.GraphViewer):
    def __init__(self, ircfg, title, result):
        # Initialize graph viewer with Miasm IR
    
    def OnRefresh(self):
        # Create nodes for each IR block
```

Sources: [example/ida/graph_ir.py:121-162]())

This allows for analysis at different levels of abstraction:
- Raw IR
- IR with SSA transformation
- IR with SSA and simplifications

##### Dependency Graph Analysis

The dependency graph analysis in IDA allows users to track dependencies of registers and memory locations:

```python
def launch_depgraph():
    # Set up dependency graph analysis
    dg = settings.depgraph
    graphs = dg.get(loc_key, elements, line_nb,
                    set([loc_db.get_offset_location(func.start_ea)]))
```

Sources: [example/ida/depgraph.py:209-273]())

##### Type Propagation

Type propagation allows Miasm to infer and propagate C types through assembly code in IDA:

```python
class TypePropagationEngine(SymbExecCType):
    def __init__(self, lifter, types_mngr, state):
        mychandler = MyCHandler(types_mngr, state.symbols)
        super(TypePropagationEngine, self).__init__(lifter,
                                                   state.symbols,
                                                   mychandler)
```

Sources: [example/ida/ctype_propagation.py:149-156]())

##### Symbolic Execution

The symbolic execution integration allows running Miasm's symbolic engine on code selected in IDA:

```python
def symbolic_exec():
    # Set up and run symbolic execution
    sb = SymbolicExecutionEngine(lifter_model_call, machine.mn.regs.regs_init)
    sb.run_at(ircfg, start)
    modified = {}
    for dst, src in sb.modified(init_state=machine.mn.regs.regs_init):
        modified[dst] = src
```

Sources: [example/ida/symbol_exec.py:133-169]())

### Usage Example

To use the IDA integration:

1. Load the Miasm plugins in IDA Pro
2. Select code to analyze
3. Run the appropriate Miasm function (graph IR, dependency analysis, type propagation, symbolic execution)
4. View results in IDA's interface

Sources: [example/ida/graph_ir.py:346-368]())

## Z3/SMT2 Integration

Miasm can translate its expressions to Z3 and SMT2 formats for constraint solving and formal verification.

### Architecture

```mermaid
flowchart TD
    subgraph "Miasm Expression System"
        Expr["Miasm Expressions"]
        ExprId["ExprId"]
        ExprInt["ExprInt"]
        ExprMem["ExprMem"]
        ExprOp["ExprOp"]
        ExprCond["ExprCond"]
    end

    subgraph "Translation Layer"
        TransZ3["TranslatorZ3"]
        TransSMT2["TranslatorSMT2"]
    end

    subgraph "Z3/SMT2 Integration"
        Z3Mem["Z3Mem"]
        Z3Expr["Z3 Expressions"]
        SMT2Str["SMT2 Strings"]
        Z3Solver["Z3 Solver"]
    end

    Expr --> TransZ3
    Expr --> TransSMT2
    ExprId --> TransZ3
    ExprInt --> TransZ3
    ExprMem --> TransZ3
    ExprOp --> TransZ3
    ExprCond --> TransZ3
    ExprId --> TransSMT2
    ExprInt --> TransSMT2
    ExprMem --> TransSMT2
    ExprOp --> TransSMT2
    ExprCond --> TransSMT2
    TransZ3 --> Z3Expr
    TransZ3 --> Z3Mem
    TransSMT2 --> SMT2Str
    Z3Expr --> Z3Solver
    SMT2Str --> Z3Solver
```

Sources: [test/ir/translators/z3_ir.py]()), [test/ir/translators/smt2.py]())

### Key Components

#### Z3 Translation

The `TranslatorZ3` class translates Miasm expressions to Z3 expressions:

```python
translator = TranslatorZ3(endianness="<", loc_db=loc_db)
z3_expr = translator.from_expr(miasm_expr)
```

Sources: [test/ir/translators/z3_ir.py:11-12]())

#### Z3Mem for Memory Modeling

The `Z3Mem` class provides a way to model memory in Z3, handling different endianness:

```python
mem = Z3Mem(endianness='<')  # little endian
# Access memory at expression
mem.get(expr, size)
```

Sources: [test/ir/translators/z3_ir.py:41-42]())

#### SMT2 Translation

The `TranslatorSMT2` class translates Miasm expressions to SMT2 strings:

```python
t_smt2 = TranslatorSMT2()
smt2 = t_smt2.to_smt2([t_smt2.from_expr(expr)])
```

Sources: [test/ir/translators/smt2.py:37-43]())

### Usage Examples

#### Constraint Solving

```python
# Translate to Z3
z3_expr = translator.from_expr(expr)
# Create solver
solver = z3.Solver()
# Add constraint
solver.add(z3_expr == 10)
# Check satisfiability
solver.check()
# Get model
model = solver.model()
```

Sources: [test/ir/translators/z3_ir.py:96-101]())

#### Proving Equivalence

```python
# Translate expressions to Z3
e_z3 = t_z3.from_expr(e)
# Translate to SMT2
smt2 = t_smt2.to_smt2([t_smt2.from_expr(e)])
# Parse SMT2 string with Z3
result = parse_smt2_string(smt2)
smt2_z3 = result[0]
# Prove equivalence
s = Solver()
s.add(e_z3 != smt2_z3)
assert (s.check() == unsat)
```

Sources: [test/ir/translators/smt2.py:40-53]())

## C Type Inference and Code Generation

Miasm provides capabilities for C type inference and code generation from binary code. This allows for recovering high-level C-like representations from assembly.

### Architecture

```mermaid
flowchart TD
    subgraph "Miasm Core"
        IR["IR System"]
        DepGraph["Dependency Graph"]
        Expr["Expression System"]
    end

    subgraph "C Type System"
        CAstTypes["CAstTypes"]
        CTypesManager["CTypesManagerNotPacked"]
        CHandler["CHandler"]
        BaseTypes["Base Types"]
    end

    subgraph "C Code Generation"
        ExprToC["ExprToAccessC"]
        CReducer["Expression Reducer"]
        CodeGen["C Code Generator"]
    end

    IR --> DepGraph
    DepGraph --> Expr
    Expr --> ExprToC
    BaseTypes --> CTypesManager
    CAstTypes --> CTypesManager
    CTypesManager --> CHandler
    CHandler --> ExprToC
    ExprToC --> CReducer
    CReducer --> CodeGen
```

Sources: [example/expression/access_c.py]()), [example/expression/expr_c.py]()), [example/expression/expr_reduce.py]())

### Key Components

#### C Types Management

The C types system in Miasm uses several components:

1. **CAstTypes** - Parses C declarations and creates an AST
2. **CTypesManagerNotPacked** - Manages C types and structures
3. **Base type classes** (e.g., `CTypeAMD64_unk`) - Provides architecture-specific base types

```python
# Parse C declarations
base_types = CTypeAMD64_unk()
types_ast = CAstTypes()
types_ast.add_c_decl(text)  # Add C types definition
types_mngr = CTypesManagerNotPacked(types_ast, base_types)
```

Sources: [example/expression/access_c.py:137-141]())

#### C Handler

The `CHandler` class connects Miasm expressions with C types:

```python
ptr_rectangle = types_mngr.get_objc(CTypePtr(CTypeStruct('rectangle')))
ptr = ExprId('ptr', 64)
c_context = {ptr.name: ptr_rectangle}
mychandler = CHandler(types_mngr, C_types=c_context)
```

Sources: [example/expression/expr_c.py:42-46]())

#### Expression to C Conversion

The `ExprToAccessC` class translates Miasm expressions to C code:

```python
class MyExprToAccessC(ExprToAccessC):
    """Custom ExprToAccessC to complete expression traduction to C"""
    def reduce_compose(self, node, **kwargs):
        # Custom reduction rule
```

Sources: [example/expression/access_c.py:81-95]())

### Type Inference Workflow

1. **Define C types** that could be present in the binary
2. **Initialize type context** with known types for arguments or variables
3. **Analyze dependencies** to find expressions for variables
4. **Infer types** based on usage patterns
5. **Generate C code** for accessing the variables

```python
# Initialize with types
expr_types = {arg0: (ptr_llhuman,)}
mychandler = MyCHandler(types_mngr, expr_types)

# For each expression found through dependency analysis
for expr in get_funcs_arg0(ctx, lifter, ircfg, lbl_head):
    # Get C representation and type
    for c_str, ctype in mychandler.expr_to_c_and_types(expr):
        print('\taccess:', c_str)
        print('\tc type:', ctype)
```

Sources: [example/expression/access_c.py:168-172]())

### C to Expression Conversion

Miasm can also parse C expressions and convert them to Miasm expressions:

```python
# Parse C accesses
c_acceses = ["ptr->width",
             "ptr->length",
             "ptr->line"]
for c_str in c_acceses:
    expr = mychandler.c_to_expr(c_str)
    c_type = mychandler.c_to_type(c_str)
```

Sources: [example/expression/expr_c.py:48-62]())

### Expression Reduction

The `ExprReducer` class provides a framework for expression pattern matching and reduction:

```python
class StructLookup(ExprReducer):
    """ExprReduce example to retrieve the nature of a given expression"""
    # Reduction rules
    def reduce_ptr_struct(self, node, **kwargs):
        # Reduction: ECX -> FIELD_A_PTR
        if node.expr.is_id("ECX"):
            return self.FIELD_A_PTR
        return None
```

Sources: [example/expression/expr_reduce.py:5-72]())

## Extension Points

Miasm provides several extension points that allow users to customize and extend its functionality.

### Custom Translators

Miasm's translator system can be extended to support new target languages:

```python
class TranslatorIDA(Translator):
    """Translate a Miasm expression to a IDA colored string"""
    # Implemented language
    __LANG__ = "ida_w_color"
    
    def from_ExprId(self, expr):
        # Custom translation for IDA
```

Sources: [example/ida/utils.py:78-152]())

### Custom Expression Reducers

Extend the `ExprReducer` class to implement custom expression pattern matching:

```python
class MyReducer(ExprReducer):
    # Define custom reduction rules
    def my_rule(self, node, **kwargs):
        # Custom pattern matching and reduction
    
    reduction_rules = [my_rule]
```

Sources: [example/expression/expr_reduce.py:5-72]())

### Custom Model Lifters

Create custom lifters for modifying how Miasm handles specific instructions:

```python
def get_lifter_model_call_call_fixer(lifter_model_call):
    class lifter_model_callCallStackFixer(lifter_model_call):
        def call_effects(self, ad, instr):
            # Custom handling of call effects
    return lifter_model_callCallStackFixer
```

Sources: [example/ida/ctype_propagation.py:225-244]())

## Summary

Miasm's integration and extension capabilities allow it to connect with external tools like IDA Pro and Z3, and to be extended with custom type systems, expression reducers, and translators. These features make Miasm a powerful and flexible framework for reverse engineering and binary analysis.

By leveraging these integrations and extensions, users can:

1. Visualize and analyze Miasm's IR in IDA Pro
2. Perform advanced dependency analysis
3. Infer C types from binary code
4. Translate expressions to Z3/SMT2 for constraint solving
5. Generate C code from assembly
6. Create custom extensions for specific needs

---

