<!-- source: DeepWiki mcp.deepwiki.com · repo steveicarus/iverilog · page 4 Target-Specific Code Generators · fetched 2026-11-19 -->

# Target-Specific Code Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emit.cc](emit.cc)
- [libveriuser/a_initialize.c](libveriuser/a_initialize.c)
- [target.cc](target.cc)
- [target.h](target.h)
- [tgt-vhdl/cast.cc](tgt-vhdl/cast.cc)
- [tgt-vhdl/expr.cc](tgt-vhdl/expr.cc)
- [tgt-vhdl/logic.cc](tgt-vhdl/logic.cc)
- [tgt-vhdl/lpm.cc](tgt-vhdl/lpm.cc)
- [tgt-vhdl/process.cc](tgt-vhdl/process.cc)
- [tgt-vhdl/scope.cc](tgt-vhdl/scope.cc)
- [tgt-vhdl/state.cc](tgt-vhdl/state.cc)
- [tgt-vhdl/state.hh](tgt-vhdl/state.hh)
- [tgt-vhdl/stmt.cc](tgt-vhdl/stmt.cc)
- [tgt-vhdl/support.cc](tgt-vhdl/support.cc)
- [tgt-vhdl/support.hh](tgt-vhdl/support.hh)
- [tgt-vhdl/vhdl.cc](tgt-vhdl/vhdl.cc)
- [tgt-vhdl/vhdl_element.cc](tgt-vhdl/vhdl_element.cc)
- [tgt-vhdl/vhdl_element.hh](tgt-vhdl/vhdl_element.hh)
- [tgt-vhdl/vhdl_helper.hh](tgt-vhdl/vhdl_helper.hh)
- [tgt-vhdl/vhdl_syntax.cc](tgt-vhdl/vhdl_syntax.cc)
- [tgt-vhdl/vhdl_syntax.hh](tgt-vhdl/vhdl_syntax.hh)
- [tgt-vhdl/vhdl_target.h](tgt-vhdl/vhdl_target.h)
- [tgt-vhdl/vhdl_type.cc](tgt-vhdl/vhdl_type.cc)
- [tgt-vhdl/vhdl_type.hh](tgt-vhdl/vhdl_type.hh)
- [tgt-vlog95/Makefile.in](tgt-vlog95/Makefile.in)
- [tgt-vlog95/event.c](tgt-vlog95/event.c)
- [tgt-vlog95/expr.c](tgt-vlog95/expr.c)
- [tgt-vlog95/logic_lpm.c](tgt-vlog95/logic_lpm.c)
- [tgt-vlog95/misc.c](tgt-vlog95/misc.c)
- [tgt-vlog95/numbers.c](tgt-vlog95/numbers.c)
- [tgt-vlog95/scope.c](tgt-vlog95/scope.c)
- [tgt-vlog95/stmt.c](tgt-vlog95/stmt.c)
- [tgt-vlog95/udp.c](tgt-vlog95/udp.c)
- [tgt-vlog95/vlog95.c](tgt-vlog95/vlog95.c)
- [tgt-vlog95/vlog95_priv.h](tgt-vlog95/vlog95_priv.h)

</details>



## Purpose and Overview

This page documents the target-specific code generators in Icarus Verilog, which form the backend of the compiler. After a Verilog design is parsed, elaborated, and optimized into a netlist representation, these code generators translate the netlist into different output formats for simulation, synthesis, or other purposes.

For information about the overall compilation pipeline, see [Compilation Pipeline](#2).

## Target Architecture Overview

```mermaid
classDiagram
    class target_t {
        <<abstract>>
        +int errors
        +bool start_design(Design*)
        +void scope(NetScope*)
        +void signal(NetNet*)
        +bool process(NetProcTop*)
        +void logic(NetLogic*)
        +void lpm_abs(NetAbs*)
        +void lpm_add_sub(NetAddSub*)
        ...
    }

    class tgt_vvp {
        +emit VVP instructions
    }

    class tgt_vhdl {
        +emit VHDL code
    }

    class tgt_vlog95 {
        +emit Verilog-95 code
    }

    target_t <|-- tgt_vvp
    target_t <|-- tgt_vhdl
    target_t <|-- tgt_vlog95
```

The `target_t` abstract class defines the interface that all code generators must implement. Each target receives the elaborated netlist objects (like scopes, signals, processes) and translates them to its specific output format.

Sources: [target.h:48-455](), [target.cc:29-390]()

## Code Generation Process

```mermaid
flowchart TD
    A["Design (Netlist)"] --> |"design->emit(target)"|B["Target::start_design()"]
    B --> C["Emit Scopes"]
    C --> |"For each scope"|D["Emit Signals"]
    D --> E["Emit Functions/Tasks"]
    E --> F["Emit Processes"]
    F --> |"For each process"|G["Emit Process Body"]
    G --> H["Emit Logic Gates"]
    H --> I["Emit LPM Modules"]
```

The emission process is driven by the `emit.cc` file, which walks through the netlist structure and calls appropriate methods on the target object. The target then translates these calls into its specific output format.

Sources: [emit.cc:1-212](), [emit.cc:547-597]()

## Available Target Generators

| Target | Description | Output Format | Primary Use |
|--------|-------------|---------------|------------|
| VVP | Verilog Virtual Processor | VVP Assembly | Simulation |
| VHDL | VHDL Code Generator | VHDL | Synthesis, Translation |
| VLOG95 | Verilog-95 Code Generator | Verilog-95 | Legacy Tool Compatibility |
| Others | Various other targets | Various | Specialized purposes |

## VHDL Code Generator

The VHDL target translates Verilog designs to VHDL code. It features a sophisticated architecture that models VHDL syntax constructs and provides translations for Verilog expressions, statements, and modules.

```mermaid
flowchart TB
    A["NetScope (Verilog Module)"] --> B["vhdl_entity (VHDL Entity)"]
    B --> C["vhdl_arch (VHDL Architecture)"]
    
    subgraph "Netlist Objects"
        D["NetSignal"] --> D1["vhdl_signal_decl"]
        E["NetLogic"] --> E1["vhdl_cassign_stmt"]
        F["NetLPM"] --> F1["VHDL Expression/Statement"]
        G["NetProcTop"] --> G1["vhdl_process"]
    end
    
    C --> D1
    C --> E1
    C --> F1
    C --> G1
```

### VHDL Internal Representation

The VHDL target first translates the Verilog netlist to an intermediate VHDL syntax tree, which is then emitted as text. This representation includes entities like:

- `vhdl_entity`: Represents a VHDL entity declaration
- `vhdl_arch`: Represents a VHDL architecture
- `vhdl_scope`: Contains declarations for a VHDL scope
- `vhdl_process`: Represents a VHDL process statement
- Various expression and statement classes for VHDL constructs

Sources: [tgt-vhdl/vhdl_syntax.hh:30-747](), [tgt-vhdl/vhdl_syntax.cc:33-976]()

### Translation Process

The translation process involves several key components:

1. **Scope Translation**: Verilog modules become VHDL entities and architectures
2. **Signal Translation**: Verilog nets and registers become VHDL signals
3. **Expression Translation**: Converts Verilog expressions to equivalent VHDL
4. **Statement Translation**: Converts Verilog procedural blocks to VHDL processes
5. **Logic Gate Translation**: Maps Verilog primitives to VHDL concurrent statements
6. **LPM Translation**: Translates Library of Parameterized Modules to VHDL

Sources: [tgt-vhdl/scope.cc:21-137](), [tgt-vhdl/expr.cc:21-150](), [tgt-vhdl/stmt.cc:21-142](), [tgt-vhdl/process.cc:21-72]()

### VHDL Statement Translation

```mermaid
flowchart TD
    A["Verilog Statement"] --> B{"Statement Type"}
    B -->|"Blocking Assignment"| C["vhdl_assign_stmt"]
    B -->|"Non-blocking Assignment"| D["vhdl_nbassign_stmt"]
    B -->|"If Statement"| E["vhdl_if_stmt"]
    B -->|"Case Statement"| F["vhdl_case_stmt"]
    B -->|"While Loop"| G["vhdl_while_stmt"]
    B -->|"For Loop"| H["vhdl_for_stmt"]
    B -->|"Wait Statement"| I["vhdl_wait_stmt"]
    B -->|"System Task"| J["vhdl_report_stmt or special handling"]
```

The statement translator (`draw_stmt` function) maps Verilog statements to their VHDL counterparts, handling the semantic differences between the languages.

Sources: [tgt-vhdl/stmt.cc:35-850]()

### VHDL Expression Translation

```mermaid
flowchart TD
    A["Verilog Expression"] --> B{"Expression Type"}
    B -->|"Constant"| C["vhdl_const_*"]
    B -->|"Signal"| D["vhdl_var_ref"]
    B -->|"Binary Operation"| E["vhdl_binop_expr"]
    B -->|"Unary Operation"| F["vhdl_unaryop_expr"]
    B -->|"Concatenation"| G["vhdl_binop_expr (CONCAT)"]
    B -->|"Function Call"| H["vhdl_fcall"]
    B -->|"Part Select"| I["vhdl_var_ref with slice"]
```

The expression translator (`translate_expr` function) converts Verilog expressions to their VHDL equivalents, handling type differences and operator semantics.

Sources: [tgt-vhdl/expr.cc:44-475]()

## Verilog-95 Code Generator

The VLOG95 target translates modern Verilog code back to the Verilog-95 standard. This is useful for compatibility with older tools that only support the older standard.

```mermaid
flowchart TB
    A["Modern Verilog Design"] --> B["tgt-vlog95"]
    B --> C["Verilog-95 Compatible Code"]
    
    subgraph "Translation Components"
        D["Scope Translation"]
        E["Expression Translation"]
        F["Statement Translation"]
        G["Logic/LPM Translation"]
    end
    
    B --> D
    B --> E
    B --> F
    B --> G
```

### Key Features

1. **Expression Translation**: Converts modern expressions to Verilog-95 syntax
2. **Statement Translation**: Maps newer statement forms to Verilog-95 equivalents
3. **Module Port Declaration**: Updates to Verilog-95 style port declarations
4. **Strength Handling**: Proper translation of signal strengths
5. **Signed/Unsigned Handling**: Explicit conversions where needed

Sources: [tgt-vlog95/expr.c:18-110](), [tgt-vlog95/stmt.c:18-56](), [tgt-vlog95/logic_lpm.c:18-214]()

## Implementation Details

### Target Interface

The core of the target system is the `target_t` abstract class, which defines methods that each target must implement:

```
target_t::start_design(const Design*) → bool
target_t::scope(const NetScope*) → void
target_t::signal(const NetNet*) → void
target_t::process(const NetProcTop*) → bool
```

Plus numerous methods for specific netlist elements like logic gates, LPM modules, and expressions.

Sources: [target.h:48-455](), [target.cc:29-54]()

### Emission Process

The emission process is driven by `Design::emit(target_t*)` which:

1. Calls `target->start_design(this)`
2. Enumerates all package scopes and emits them
3. Enumerates all root module scopes and emits them
4. Each scope recursively emits its children, signals, and processes

Sources: [emit.cc:547-597]()

### Adding a New Target

To create a new target generator:

1. Implement a class derived from `target_t`
2. Implement required virtual methods
3. Create a target registration function
4. Package the target as a loadable module

## Usage

Target-specific code generators are selected using the `-t` option when running Icarus Verilog:

```
iverilog -t vhdl design.v    # Generate VHDL output
iverilog -t vvp design.v     # Generate VVP (default)
iverilog -t vlog95 design.v  # Generate Verilog-95 compatible output
```

Sources: [tgt-vhdl/vhdl.cc:1-33](), [tgt-vlog95/vlog95.c:1-16]()

---

