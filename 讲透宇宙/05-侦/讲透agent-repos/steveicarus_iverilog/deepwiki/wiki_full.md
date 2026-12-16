# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.in](Makefile.in)
- [README.md](README.md)
- [aclocal.m4](aclocal.m4)
- [cadpli/Makefile.in](cadpli/Makefile.in)
- [compiler.h](compiler.h)
- [driver-vpi/Makefile.in](driver-vpi/Makefile.in)
- [driver/Makefile.in](driver/Makefile.in)
- [driver/cflexor.lex](driver/cflexor.lex)
- [driver/cfparse.y](driver/cfparse.y)
- [driver/cfparse_misc.h](driver/cfparse_misc.h)
- [driver/globals.h](driver/globals.h)
- [driver/iverilog.man.in](driver/iverilog.man.in)
- [driver/main.c](driver/main.c)
- [iverilog-vpi.man.in](iverilog-vpi.man.in)
- [ivlpp/Makefile.in](ivlpp/Makefile.in)
- [libveriuser/Makefile.in](libveriuser/Makefile.in)
- [load_module.cc](load_module.cc)
- [main.cc](main.cc)
- [msys2/PKGBUILD](msys2/PKGBUILD)
- [scripts/MAKE_RELEASE.sh](scripts/MAKE_RELEASE.sh)
- [scripts/MAKE_SNAPSHOT.sh](scripts/MAKE_SNAPSHOT.sh)
- [tgt-fpga/Makefile.in](tgt-fpga/Makefile.in)
- [tgt-null/Makefile.in](tgt-null/Makefile.in)
- [tgt-pal/Makefile.in](tgt-pal/Makefile.in)
- [tgt-stub/Makefile.in](tgt-stub/Makefile.in)
- [tgt-verilog/Makefile.in](tgt-verilog/Makefile.in)
- [tgt-vhdl/Makefile.in](tgt-vhdl/Makefile.in)
- [tgt-vvp/Makefile.in](tgt-vvp/Makefile.in)
- [tgt-vvp/vvp_config.h.in](tgt-vvp/vvp_config.h.in)
- [verilog.spec](verilog.spec)
- [version.c](version.c)
- [version_base.h](version_base.h)
- [vpi/Makefile.in](vpi/Makefile.in)
- [vvp/Makefile.in](vvp/Makefile.in)
- [vvp/config.h.in](vvp/config.h.in)
- [vvp/main.cc](vvp/main.cc)
- [vvp/permaheap.cc](vvp/permaheap.cc)
- [vvp/permaheap.h](vvp/permaheap.h)
- [vvp/sfunc.cc](vvp/sfunc.cc)
- [vvp/statistics.cc](vvp/statistics.cc)
- [vvp/statistics.h](vvp/statistics.h)
- [vvp/stop.cc](vvp/stop.cc)
- [vvp/vvp.man.in](vvp/vvp.man.in)

</details>



Icarus Verilog is an open-source Verilog compiler and simulation tool designed to translate Verilog hardware description language (HDL) code into executable programs for simulation or other netlist formats for further processing. It aims to be compliant with IEEE-1364 Verilog standards while providing a modular and extensible architecture.

This page provides a high-level introduction to the major components and architecture of Icarus Verilog. For specific subsystems, see the [Compilation Pipeline](#2) or the [Runtime System](#3).

## Architecture Overview

Icarus Verilog follows a traditional compiler architecture with distinct phases organized into several major subsystems:

```mermaid
flowchart LR
    subgraph "Frontend"
        A["Verilog Source"] --> B["Preprocessor\nivlpp"]
        B --> C["Parser\nparse.y lexor.lex"]
        C --> D["P-Form\npform.cc/.h"]
    end
    
    subgraph "Middle-end"
        D --> E["Elaboration\nelaborate.cc"]
        E --> F["Netlist\nnetlist.h/.cc"]
        F --> G["Optimization\ncprop.cc synth2.cc"]
    end
    
    subgraph "Backend"
        G --> H["Code Generation\nemit.cc target.h/.cc"]
        
        H --> I1["VVP\ntgt-vvp"]
        H --> I2["VHDL\ntgt-vhdl"]
        H --> I3["Verilog-95\ntgt-vlog95"]
        H --> I4["Other Targets"]
    end
    
    subgraph "Runtime"
        I1 --> J["VVP Runtime\nvvp/vthread.cc"]
        J <--> K["VPI Interface\nvpi_priv.h"]
        K <--> L["VPI Modules\nsys_display.c etc."]
    end
```

Sources: [Makefile.in:39-41](Makefile.in:39-41), [main.cc:40-63](main.cc:40-63), [driver/main.c:109-112](driver/main.c:109-112)

## Key Components

Icarus Verilog consists of multiple cooperating executables and modules:

| Component | Description | Source File |
|-----------|-------------|-------------|
| iverilog  | Driver program that coordinates the compilation process | driver/main.c |
| ivlpp     | Preprocessor that handles file inclusions and macro expansions | ivlpp/ |
| ivl       | Core compiler engine (parsing, elaboration, optimization) | main.cc |
| tgt-vvp   | VVP code generator (primary simulation target) | tgt-vvp/ |
| vvp       | Simulation runtime engine | vvp/ |
| VPI modules | System tasks, functions, and user extensions | vpi/ |

Sources: [Makefile.in:39-42](Makefile.in:39-42), [vpi/Makefile.in:55-64](vpi/Makefile.in:55-64)

## Compilation Process

The compilation process in Icarus Verilog follows these steps:

1. The `iverilog` driver program parses command-line arguments and configures the compilation process
2. The source files are preprocessed by `ivlpp` to handle include directives and macro expansions
3. The parser converts the Verilog source code into P-Form (Parse Form) intermediate representation
4. The elaboration phase transforms the P-Form into a hierarchical netlist structure
5. Optimization passes are applied to the netlist
6. Code generation produces the target output format (typically VVP for simulation)
7. For simulation, the resulting output is executed by the VVP runtime engine

```mermaid
sequenceDiagram
    participant User
    participant iverilog as "iverilog driver"
    participant ivlpp as "Preprocessor (ivlpp)"
    participant ivl as "Compiler (ivl)"
    participant tgt as "Target Code Generator"
    participant vvp as "VVP Runtime"
    
    User->>iverilog: iverilog source.v
    iverilog->>ivlpp: Preprocess source
    ivlpp-->>iverilog: Preprocessed code
    iverilog->>ivl: Compile code
    ivl->>ivl: Parse & elaborate
    ivl->>tgt: Generate target code
    tgt-->>ivl: Generated code
    ivl-->>iverilog: Compiled output
    iverilog-->>User: a.out
    
    User->>vvp: vvp a.out
    vvp->>vvp: Execute simulation
    vvp-->>User: Simulation results
```

Sources: [driver/main.c:357-417](driver/main.c:357-417), [main.cc:861-883](main.cc:861-883)

## VVP Runtime System

The VVP (Verilog Virtual Processor) runtime is the primary execution engine for Icarus Verilog simulations. It operates on compiled VVP code, which represents the design as an interconnected network of nodes with threads of execution.

Key components of the VVP runtime:

```mermaid
classDiagram
    class vthread_s {
        +vvp_code_t pc
        +stack_vec4_
        +stack_real_
        +execute()
    }
    
    class vvp_net_t {
        +vvp_net_ptr_t port[4]
        +vvp_net_fun_t* fun
        +send_vec4()
    }
    
    class vvp_net_fun_t {
        <<abstract>>
        +recv_vec4()
        +recv_real()
    }
    
    class __vpiHandle {
        <<abstract>>
        +vpi_get()
        +vpi_get_str()
        +vpi_get_value()
        +vpi_put_value()
    }
    
    vthread_s "1" -- "*" vvp_code_t: executes
    vvp_net_t "1" -- "0..4" vvp_net_t: connects to
    vvp_net_t "1" -- "0..1" vvp_net_fun_t: has functor
    __vpiHandle <|-- __vpiSignal
    __vpiHandle <|-- __vpiScope
```

Sources: [vvp/vthread.cc](vvp/vthread.cc), [vvp/main.cc:46-48](vvp/main.cc:46-48), [vvp/Makefile.in:76-85](vvp/Makefile.in:76-85)

## Language Support

Icarus Verilog supports multiple generations of the Verilog language and a subset of SystemVerilog features:

| Generation Flag | Standard | Description |
|-----------------|----------|-------------|
| 1995            | IEEE1364-1995 | Original Verilog standard |
| 2001            | IEEE1364-2001 | Enhanced Verilog |
| 2005            | IEEE1364-2005 | Further Verilog enhancements (default) |
| 2005-sv         | IEEE1800-2005 | SystemVerilog |
| 2009            | IEEE1800-2009 | SystemVerilog with enhancements |
| 2012            | IEEE1800-2012 | Latest SystemVerilog |

Various language features (specify blocks, assertions, etc.) can be enabled or disabled through command-line options.

Sources: [main.cc:288-386](main.cc:288-386), [compiler.h:157-165](compiler.h:157-165), [driver/main.c:706-840](driver/main.c:706-840)

## VPI Interface

The VPI (Verilog Procedural Interface) system allows for extending Icarus Verilog with custom functionality:

- System tasks and functions are implemented as VPI modules
- Standard VPI modules provide essential functionality:
  - system.vpi: Basic system tasks ($display, $finish, etc.)
  - va_math.vpi: Mathematical functions
  - v2005_math.vpi: IEEE-1364-2005 math functions
  - v2009.vpi: SystemVerilog features
- Custom VPI modules can be developed and loaded at runtime

Sources: [vpi/Makefile.in:55-64](vpi/Makefile.in:55-64), [vvp/main.cc:142-147](vvp/main.cc:142-147)

## Command-Line Interface

The primary user interfaces to Icarus Verilog are:

1. **iverilog**: The compiler driver, which accepts Verilog source files and compilation options
   - Command format: `iverilog [options] source_files`
   - Key options include:
     - `-t<target>`: Specify output format
     - `-o<filename>`: Output file name
     - `-g<generation>`: Verilog language generation
     - `-m<module>`: Load VPI module

2. **vvp**: The simulation runtime engine
   - Command format: `vvp [options] compiled_file`
   - Key options include:
     - `-m<module>`: Load VPI module
     - `-l<logfile>`: Write output to log file
     - `-i`: Interactive mode

Sources: [driver/main.c:40-49](driver/main.c:40-49), [vvp/main.c:50-73](vvp/main.c:50-73), [driver/iverilog.man.in:6-13](driver/iverilog.man.in:6-13)

## Project Structure

The Icarus Verilog codebase is organized into several main directories:

| Directory | Purpose |
|-----------|---------|
| driver/   | The iverilog command driver |
| ivlpp/    | Verilog preprocessor |
| vvp/      | VVP runtime engine |
| vpi/      | VPI modules and interface |
| tgt-*/    | Code generators for different targets |
| libveriuser/ | Legacy PLI support |

Sources: [Makefile.in:39-43](Makefile.in:39-43)

---

Icarus Verilog was designed to be modular and extensible. Its architecture allows for adding new language features, optimization passes, code generators, and VPI modules while maintaining compatibility with existing Verilog standards.

Sources: [README.md](README.md), [verilog.spec:13-34](verilog.spec:13-34), [driver/main.c:1-2](driver/main.c:1-2), [main.cc:1-2](main.cc:1-2)

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module.cc](Module.cc)
- [Module.h](Module.h)
- [PExpr.cc](PExpr.cc)
- [PExpr.h](PExpr.h)
- [Statement.cc](Statement.cc)
- [Statement.h](Statement.h)
- [compiler.h](compiler.h)
- [design_dump.cc](design_dump.cc)
- [driver/cflexor.lex](driver/cflexor.lex)
- [driver/cfparse.y](driver/cfparse.y)
- [driver/cfparse_misc.h](driver/cfparse_misc.h)
- [driver/globals.h](driver/globals.h)
- [driver/main.c](driver/main.c)
- [elab_expr.cc](elab_expr.cc)
- [elab_lval.cc](elab_lval.cc)
- [elab_net.cc](elab_net.cc)
- [elab_scope.cc](elab_scope.cc)
- [elab_sig.cc](elab_sig.cc)
- [elab_type.cc](elab_type.cc)
- [elaborate.cc](elaborate.cc)
- [expr_synth.cc](expr_synth.cc)
- [ivl.def](ivl.def)
- [ivl_target.h](ivl_target.h)
- [lexor.lex](lexor.lex)
- [load_module.cc](load_module.cc)
- [main.cc](main.cc)
- [net_design.cc](net_design.cc)
- [net_scope.cc](net_scope.cc)
- [netlist.cc](netlist.cc)
- [netlist.h](netlist.h)
- [netmisc.cc](netmisc.cc)
- [netmisc.h](netmisc.h)
- [parse.y](parse.y)
- [parse_misc.cc](parse_misc.cc)
- [parse_misc.h](parse_misc.h)
- [pform.cc](pform.cc)
- [pform.h](pform.h)
- [pform_dump.cc](pform_dump.cc)
- [pform_pclass.cc](pform_pclass.cc)
- [pform_types.cc](pform_types.cc)
- [pform_types.h](pform_types.h)
- [symbol_search.cc](symbol_search.cc)
- [t-dll-api.cc](t-dll-api.cc)
- [t-dll-proc.cc](t-dll-proc.cc)
- [t-dll.cc](t-dll.cc)
- [t-dll.h](t-dll.h)
- [tgt-stub/stub.c](tgt-stub/stub.c)
- [tgt-vvp/vvp_scope.c](tgt-vvp/vvp_scope.c)

</details>



The Icarus Verilog Compilation Pipeline describes the sequence of transformations performed on Verilog source code to generate an executable simulation. This document provides an overview of the entire compilation process, from source code parsing to code generation, explaining the major transformations and components involved at each stage. For detailed information about specific stages, see [Frontend: Parser and P-Form](#2.1), [Middle-end: Elaboration and Netlist](#2.2), [Optimization Passes](#2.3), and [Backend: Code Generation](#2.4).

## Pipeline Overview

The compilation pipeline consists of three major stages: Frontend, Middle-end, and Backend. Each stage transforms the input into increasingly executable representations until a final simulation binary is produced.

**Diagram: Icarus Verilog Compilation Pipeline Overview**

```mermaid
flowchart LR
    src["Verilog Source Files"] --> frontend
    
    subgraph frontend["Frontend"]
        lexical["Lexical Analysis\n(lexor.lex)"] --> parser["Parsing\n(parse.y)"] --> pform["P-Form\n(pform.cc/.h)"]
    end
    
    frontend --> middle
    
    subgraph middle["Middle-end"]
        elaborate["Elaboration\n(elaborate.cc)"] --> netlist["Netlist\n(netlist.h)"] --> optimize["Optimization\n(cprop/synth)"]
    end
    
    middle --> backend
    
    subgraph backend["Backend"]
        codegen["Code Generation\n(t-dll.cc)"]
    end
    
    backend --> target["Target Output\n(VVP, VHDL, etc.)"]
```

Sources: [parse.y:1-1077]()), [elaborate.cc:1-63]()), [netlist.h:1-50]()), [t-dll.cc:1-50]())

## Frontend: Lexical Analysis and Parsing

The frontend stage transforms Verilog source code into an internal data structure called P-Form (Parse Form). This involves:

1. **Lexical Analysis**: The lexical analyzer (implemented in lexor.lex) breaks the input source code into tokens such as keywords, identifiers, operators, and literals.

2. **Parsing**: The parser (implemented in parse.y) uses the tokens generated by the lexical analyzer to build a parse tree according to the Verilog grammar. It validates the syntax and structure of the code.

3. **P-Form Creation**: The parse tree is transformed into a more structured representation called the P-Form, which closely mirrors the syntactic structure of the original Verilog code.

**Diagram: Frontend Processing Flow**

```mermaid
flowchart TD
    src["Verilog Source"] --> lexer["Lexical Analyzer\n(VLlex)"]
    lexer --> tokens["Token Stream"]
    tokens --> parser["Parser\n(VLparse)"]
    parser --> ptree["Parse Tree"]
    ptree --> pform["P-Form Structure"]
    
    subgraph "P-Form Components"
        pmodule["PModule\n(module definitions)"]
        pwire["PWire\n(wires/regs)"]
        pexpr["PExpr\n(expressions)"]
        pgate["PGate\n(gates)"]
        ptask["PTask\n(tasks/functions)"]
    end
    
    pform --> pmodule
    pform --> pwire
    pform --> pexpr
    pform --> pgate
    pform --> ptask
```

Sources: [lexor.lex:1-86]()), [parse.y:1-461]()), [pform.cc:1-100]()), [pform.h:1-65]())

The P-Form consists of various classes such as:
- `Module` - Represents module definitions
- `PWire` - Represents wires, registers, and other signal types
- `PExpr` - Base class for parse expressions
- `PGate` - Base class for parse gates
- `PTask` - Represents tasks and functions

## Middle-end: Elaboration

The middle-end transforms the P-Form into a netlist representation, which is a flattened representation of the design that's closer to actual hardware. The main process in the middle-end is elaboration.

Elaboration involves:

1. **Scope Elaboration**: Resolving module hierarchies, tasks, functions, and other scoped constructs.
2. **Signal Elaboration**: Processing wires, registers, and other signals to create netlist objects.
3. **Expression Elaboration**: Evaluating and connecting expressions to form the computational elements of the design.
4. **Net Elaboration**: Establishing connectivity between components.

**Diagram: Elaboration Process**

```mermaid
flowchart TD
    pform["P-Form Structure"] --> elaborate["Elaboration\n(elaborate.cc)"]
    
    subgraph "Elaboration Components"
        elab_scope["Scope Elaboration\n(elab_scope.cc)"]
        elab_sig["Signal Elaboration\n(elab_sig.cc)"]
        elab_expr["Expression Elaboration\n(elab_expr.cc)"]
        elab_net["Net Elaboration\n(elab_net.cc)"]
    end
    
    elaborate --> elab_scope
    elaborate --> elab_sig
    elaborate --> elab_expr
    elaborate --> elab_net
    
    elab_scope --> netscope["NetScope Objects"]
    elab_sig --> netnet["NetNet Objects"]
    elab_expr --> netexpr["NetExpr Objects"]
    elab_net --> netnodes["NetNode Objects"]
    
    netscope --> netlist["Complete Netlist"]
    netnet --> netlist
    netexpr --> netlist
    netnodes --> netlist
```

Sources: [elaborate.cc:20-107]()), [elab_expr.cc:1-178]()), [elab_scope.cc:1-65]()), [netlist.h:20-107]())

The key components of the netlist representation include:

- `NetScope`: Represents modules, tasks, functions, and other scope-related constructs
- `NetNet`: Represents signals (wires, regs, etc.)
- `NetNode`: Base class for nodes in the netlist (gates, etc.)
- `NetExpr`: Base class for expressions in the netlist

The elaboration process is primarily implemented in `elaborate.cc` and related files. It takes the P-Form representation of the design and transforms it into a flattened, fully-connected netlist representation.

## Optimization

After elaboration, the netlist undergoes various optimization passes to improve efficiency. These may include:

1. **Constant Propagation**: Replacing variables with their constant values where possible
2. **Dead Code Elimination**: Removing unused circuit elements
3. **Logic Optimization**: Simplifying logic expressions
4. **Strength Reduction**: Replacing expensive operations with cheaper ones

The optimized netlist maintains the same functionality as the original but may have a simpler structure or use more efficient constructs.

For more details, see [Optimization Passes](#2.3).

## Backend: Code Generation

The backend transforms the optimized netlist into executable code in the target format. This is done through a target-specific code generator.

**Diagram: Code Generation Process**

```mermaid
flowchart TD
    netlist["Optimized Netlist"] --> dll_mgr["DLL Target Manager\n(t-dll.cc)"]
    
    dll_mgr --> vvp["VVP Target\n(tgt-vvp)"]
    dll_mgr --> vhdl["VHDL Target\n(tgt-vhdl)"]
    dll_mgr --> other["Other Targets"]
    
    vvp --> vvp_out["VVP Code\n(Default for Simulation)"]
    vhdl --> vhdl_out["VHDL Code"]
    other --> other_out["Other Outputs"]
```

Sources: [t-dll.cc:1-160]()), [tgt-vvp/vvp_scope.c:1-100]())

The main target format is VVP (Verilog Virtual Processor), which is a virtual machine designed to execute Verilog simulations. Other targets include VHDL and Verilog-95.

The code generation process is managed by the DLL target system, which loads the appropriate code generator dynamically. This allows for a modular approach to supporting multiple output formats.

## Compilation Data Flow

To summarize the entire compilation pipeline, here's a detailed diagram showing the data flow from source code to executable simulation:

**Diagram: Complete Compilation Data Flow**

```mermaid
flowchart LR
    src["Verilog Source"] --> lexer["Lexical Analyzer\n(lexor.lex)"]
    lexer --> parser["Parser\n(parse.y)"]
    parser --> pform["P-Form\n(pform.cc/.h)"]
    
    pform --> elaborate["Elaboration\n(elaborate.cc)"]
    elaborate --> netlist["Netlist\n(netlist.h)"]
    netlist --> optimize["Optimization"]
    
    optimize --> codegen["Code Generation\n(t-dll.cc)"]
    codegen --> vvp["VVP Code"]
    
    vvp --> compile["VVP Compiler"]
    compile --> exec["Executable Simulation"]
    
    subgraph "Frontend"
        lexer
        parser
        pform
    end
    
    subgraph "Middle-end"
        elaborate
        netlist
        optimize
    end
    
    subgraph "Backend"
        codegen
        vvp
        compile
        exec
    end
```

Sources: [parse.y:1-200]()), [pform.cc:1-100]()), [elaborate.cc:1-100]()), [netlist.h:1-100]()), [t-dll.cc:1-100]())

This diagram illustrates how source code flows through the various stages of compilation, being transformed at each step until it becomes an executable simulation.

## Key Interfaces Between Stages

The compilation pipeline relies on well-defined interfaces between stages:

1. **Frontend to Middle-end Interface**: The P-Form representation serves as the interface between the frontend and middle-end. It includes classes like `Module`, `PWire`, `PExpr`, etc.

2. **Middle-end to Backend Interface**: The netlist representation serves as the interface between the middle-end and backend. It includes classes like `NetScope`, `NetNet`, `NetNode`, etc.

3. **Backend to Runtime Interface**: The VVP code (or other target format) serves as the interface between the backend and the runtime system.

These well-defined interfaces allow each stage to evolve independently as long as the interface contracts are maintained.

## Summary

The Icarus Verilog Compilation Pipeline transforms Verilog source code into an executable simulation through a series of stages:

1. **Frontend**: Parses source code and creates a P-Form representation
2. **Middle-end**: Elaborates the P-Form into a netlist representation
3. **Backend**: Generates code in the target format (typically VVP)

Each stage performs specific transformations, with well-defined interfaces between stages. This modular design allows for flexibility and extensibility in the compiler architecture.

For more detailed information about specific stages, see [Frontend: Parser and P-Form](#2.1), [Middle-end: Elaboration and Netlist](#2.2), [Optimization Passes](#2.3), and [Backend: Code Generation](#2.4).

---

# Page: Frontend: Parser and P-Form

# Frontend: Parser and P-Form

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module.cc](Module.cc)
- [Module.h](Module.h)
- [Statement.cc](Statement.cc)
- [Statement.h](Statement.h)
- [elab_scope.cc](elab_scope.cc)
- [elab_sig.cc](elab_sig.cc)
- [elab_type.cc](elab_type.cc)
- [ivlpp/globals.h](ivlpp/globals.h)
- [ivlpp/lexor.lex](ivlpp/lexor.lex)
- [ivlpp/main.c](ivlpp/main.c)
- [ivtest/ivltests/attrib_expr.v](ivtest/ivltests/attrib_expr.v)
- [lexor.lex](lexor.lex)
- [net_design.cc](net_design.cc)
- [net_scope.cc](net_scope.cc)
- [parse.y](parse.y)
- [parse_misc.cc](parse_misc.cc)
- [parse_misc.h](parse_misc.h)
- [pform.cc](pform.cc)
- [pform.h](pform.h)
- [pform_dump.cc](pform_dump.cc)
- [pform_pclass.cc](pform_pclass.cc)
- [pform_types.cc](pform_types.cc)
- [pform_types.h](pform_types.h)
- [tgt-null/null.c](tgt-null/null.c)
- [tgt-vvp/vvp.c](tgt-vvp/vvp.c)
- [vvp/udp.cc](vvp/udp.cc)
- [vvp/udp.h](vvp/udp.h)

</details>



This document describes the frontend of the Icarus Verilog compiler, focusing specifically on the parser and P-Form (Parse Form). The frontend is responsible for reading Verilog source code, parsing it according to the language grammar, and creating an in-memory representation called the P-Form. This representation serves as the starting point for subsequent elaboration phases. For information about the middle-end elaboration process, see [Middle-end: Elaboration and Netlist](#2.2).

## Overview of the Frontend Process

The Icarus Verilog frontend follows a traditional compiler design with three main stages:

1. **Preprocessing** - Handles include files, macro expansion, and conditional compilation
2. **Lexical Analysis** - Breaks the code into tokens
3. **Parsing** - Processes tokens according to grammar rules and builds the P-Form

The result of this process is a hierarchical P-Form representation of the design that can be elaborated into a netlist in subsequent phases.

```mermaid
flowchart LR
    subgraph "Frontend"
        A["Verilog Source\n(.v files)"] --> B["Preprocessor\nivlpp"]
        B --> C["Lexical Analysis\nlexor.lex"]
        C --> D["Parsing\nparse.y"]
        D --> E["P-Form Construction\npform.cc"]
    end
    
    E --> F["Elaboration\n(Middle-end)"]
    
    style A fill:#f9f9f9,stroke:#666
    style B fill:#f9f9f9,stroke:#666
    style C fill:#f9f9f9,stroke:#666
    style D fill:#f9f9f9,stroke:#666
    style E fill:#f9f9f9,stroke:#666
    style F fill:#f9f9f9,stroke:#666
```

Sources: [parse.y:1-464](), [lexor.lex:1-144](), [pform.cc:1-95]()

## Preprocessing Phase

Before parsing begins, the Verilog source code is preprocessed by the `ivlpp` tool, which:

1. Handles `include` directives
2. Processes macro definitions and expansions
3. Manages conditional compilation directives (`ifdef`, `ifndef`, etc.)
4. Handles line directives

The preprocessor maintains internal state to track macro definitions, include file stacks, and conditional compilation blocks.

```mermaid
flowchart TD
    A["Input Source"] --> B["Process Macros\n(`define, `undef)"]
    B --> C["Handle Includes\n(`include)"]
    C --> D["Process Conditionals\n(`ifdef, `ifndef, `else)"]
    D --> E["Expand Macros"]
    E --> F["Preprocessed\nOutput"]
    
    style A fill:#f9f9f9,stroke:#666
    style B fill:#f9f9f9,stroke:#666
    style C fill:#f9f9f9,stroke:#666
    style D fill:#f9f9f9,stroke:#666
    style E fill:#f9f9f9,stroke:#666
    style F fill:#f9f9f9,stroke:#666
```

Sources: [ivlpp/main.c:1-69](), [ivlpp/lexor.lex:1-200]()

## Lexical Analysis

The lexical analyzer is implemented using Flex in the file `lexor.lex`. It converts the preprocessed source code into a series of tokens that are consumed by the parser.

### Key Lexical Elements

The lexer recognizes several types of tokens:

- **Keywords**: Verilog keywords like `module`, `always`, `function`, etc.
- **Identifiers**: User-defined names (signals, modules, variables)
- **Numbers**: Decimal, hexadecimal, octal, and binary numbers
- **Strings**: Text literals enclosed in double quotes
- **Operators**: Arithmetic, logical, and bitwise operators
- **Punctuation**: Parentheses, brackets, semicolons, etc.

The lexer also handles:
- Comments (both single-line `//` and multi-line `/* */`)
- Special SystemVerilog tokens
- Timescale directives

```mermaid
classDiagram
    class LexicalToken {
        +token_type
        +lexical_value
        +line_number
        +column_number
        +file_name
    }
    
    class Identifier {
        +perm_string name
        +unsigned lexical_pos
    }
    
    class Number {
        +verinum value
    }
    
    class String {
        +char* text
    }
    
    LexicalToken <|-- Identifier
    LexicalToken <|-- Number
    LexicalToken <|-- String
    LexicalToken <|-- Keyword
    LexicalToken <|-- Operator
```

Sources: [lexor.lex:142-490](), [parse_misc.h:1-63]()

## Parsing

The parser is implemented using Bison/Yacc in the file `parse.y`. It consumes tokens produced by the lexer and builds the P-Form representation according to the Verilog grammar rules.

### Parser Structure

The parser defines rules for all Verilog language constructs, including:

- Module declarations
- Port declarations
- Parameter declarations
- Wire/register declarations
- Continuous assignments
- Behavioral blocks (initial, always)
- Task and function definitions
- Expressions
- Statements

When a rule is matched, the associated action builds the corresponding P-Form structure.

```mermaid
flowchart TD
    A["Token Stream"] --> B["Parsing Rules\n(parse.y)"]
    B --> C["Rule Actions"]
    C --> D["P-Form Construction"]
    
    subgraph "Rule Examples"
        E["module_declaration"]
        F["always_statement"]
        G["function_declaration"]
        H["expression"]
    end
    
    B --- E
    B --- F
    B --- G
    B --- H
    
    style A fill:#f9f9f9,stroke:#666
    style B fill:#f9f9f9,stroke:#666
    style C fill:#f9f9f9,stroke:#666
    style D fill:#f9f9f9,stroke:#666
    style E fill:#f9f9f9,stroke:#666
    style F fill:#f9f9f9,stroke:#666
    style G fill:#f9f9f9,stroke:#666
    style H fill:#f9f9f9,stroke:#666
```

Sources: [parse.y:464-876](), [parse.y:876-1090]()

### Scoping and Context

The parser maintains context information during parsing to handle:

- Lexical scopes (modules, tasks, functions, begin-end blocks)
- Port types (input, output, inout)
- Net types (wire, reg)
- Type checking
- Name resolution

This context is essential for building the correct P-Form structures and handling nested scopes.

```mermaid
flowchart LR
    subgraph "Lexical Scope Stack"
        A["Global\nScope"] --> B["Module\nScope"] --> C["Task/Function\nScope"] --> D["Block\nScope"]
    end
    
    E["Port Declaration\nContext"] --> B
    F["Parameter\nContext"] --> B
    
    style A fill:#f9f9f9,stroke:#666
    style B fill:#f9f9f9,stroke:#666
    style C fill:#f9f9f9,stroke:#666
    style D fill:#f9f9f9,stroke:#666
    style E fill:#f9f9f9,stroke:#666
    style F fill:#f9f9f9,stroke:#666
```

Sources: [pform.cc:339-446](), [parse.y:52-85]()

## P-Form (Parse Form)

The P-Form is an intermediate representation created during parsing that captures the structure and semantics of the Verilog design. It's a hierarchical data structure composed of classes that represent different aspects of the Verilog language.

### Core P-Form Classes

The P-Form uses a rich set of classes to represent the Verilog design:

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `Module` | Represents a Verilog module | name, ports, parameters, wires, gates, behaviors |
| `PWire` | Represents a Verilog net or variable | name, dimensions, net_type, port_type |
| `PExpr` | Base class for expressions | type, width, signed/unsigned |
| `PGate` | Represents a gate or module instance | name, parameters, connections |
| `PProcess` | Represents behavioral blocks | type (initial/always), statement |
| `Statement` | Base class for behavioral statements | (various statement types) |
| `PTask` | Represents a task definition | name, ports, statement |
| `PFunction` | Represents a function definition | name, return type, ports, statement |

Sources: [pform.h:47-65](), [Module.h:48-58](), [Statement.h:77-89]()

### P-Form Construction

The P-Form is built incrementally during parsing. As the parser recognizes Verilog constructs, it calls functions in `pform.cc` to create and populate the appropriate P-Form structures.

Key construction functions include:

- `pform_startmodule` - Begins a new module definition
- `pform_module_define_port` - Adds a port to the current module
- `pform_makewire` - Creates a wire or reg declaration
- `pform_make_behavior` - Creates a behavioral process (initial/always)
- `pform_push_scope` - Creates a new lexical scope
- `pform_pop_scope` - Closes the current lexical scope

```mermaid
flowchart TD
    A["Parser\nRecognizes Rule"] --> B["Call P-Form\nConstruction Function"]
    B --> C["Create P-Form\nObject"]
    C --> D["Add to\nLexical Scope"]
    
    E["Example: Module Declaration"] --> F["pform_startmodule()"]
    G["Example: Port Declaration"] --> H["pform_module_define_port()"]
    I["Example: Net Declaration"] --> J["pform_makewire()"]
    K["Example: Always Block"] --> L["pform_make_behavior()"]
    
    style A fill:#f9f9f9,stroke:#666
    style B fill:#f9f9f9,stroke:#666
    style C fill:#f9f9f9,stroke:#666
    style D fill:#f9f9f9,stroke:#666
    style E fill:#f9f9f9,stroke:#666
    style F fill:#f9f9f9,stroke:#666
    style G fill:#f9f9f9,stroke:#666
    style H fill:#f9f9f9,stroke:#666
    style I fill:#f9f9f9,stroke:#666
    style J fill:#f9f9f9,stroke:#666
    style K fill:#f9f9f9,stroke:#666
    style L fill:#f9f9f9,stroke:#666
```

Sources: [pform.cc:58-108](), [pform.cc:142-160](), [pform.cc:339-367]()

### Expression Handling

Expressions are a critical part of the P-Form. The parser builds expression trees using various `PExpr` subclasses.

Common expression classes include:

- `PENumber` - Constant number
- `PEIdent` - Identifier reference
- `PEBinary` - Binary operation (add, subtract, etc.)
- `PEUnary` - Unary operation (negate, bitwise not, etc.)
- `PEConcat` - Concatenation operation
- `PECallFunction` - Function call

```mermaid
classDiagram
    class PExpr {
        +dump(ostream&)
        +evaluate()
        +get_width()
        +is_signed()
    }
    
    class PENumber {
        +verinum value
    }
    
    class PEIdent {
        +pform_name_t path
    }
    
    class PEBinary {
        +char op
        +PExpr* left
        +PExpr* right
    }
    
    class PEUnary {
        +char op
        +PExpr* expr
    }
    
    class PEConcat {
        +vector<PExpr*> parms
    }
    
    class PECallFunction {
        +pform_name_t name
        +vector<named_pexpr_t> parms
    }
    
    PExpr <|-- PENumber
    PExpr <|-- PEIdent
    PExpr <|-- PEBinary
    PExpr <|-- PEUnary
    PExpr <|-- PEConcat
    PExpr <|-- PECallFunction
```

Sources: [PExpr.h](), [pform.cc:705-742]()

### Statement Handling

Behavioral statements in the P-Form are represented by subclasses of the `Statement` class.

Common statement classes include:

- `PAssign` - Blocking assignment
- `PAssignNB` - Non-blocking assignment
- `PBlock` - Block statement (begin-end, fork-join)
- `PCase` - Case statement
- `PCondit` - If-else statement
- `PDelayStatement` - Delay statement
- `PEventStatement` - Wait statement
- `PForLoop` - For loop statement
- `PForever` - Forever loop statement
- `PRepeat` - Repeat loop statement
- `PWhile` - While loop statement

Each statement class knows how to handle its specific type during elaboration.

```mermaid
classDiagram
    class Statement {
        +dump(ostream&)
        +elaborate(Design*, NetScope*)
        +elaborate_scope(Design*, NetScope*)
        +elaborate_sig(Design*, NetScope*)
    }
    
    class PAssign {
        +PExpr* lval
        +PExpr* rval
    }
    
    class PAssignNB {
        +PExpr* lval
        +PExpr* rval
    }
    
    class PBlock {
        +BL_TYPE type
        +vector<Statement*> list
    }
    
    class PCase {
        +PExpr* expr
        +vector<Case::Item*> items
    }
    
    class PCondit {
        +PExpr* expr
        +Statement* if_statement
        +Statement* else_statement
    }
    
    Statement <|-- PAssign
    Statement <|-- PAssignNB
    Statement <|-- PBlock
    Statement <|-- PCase
    Statement <|-- PCondit
    Statement <|-- PDelayStatement
    Statement <|-- PEventStatement
    Statement <|-- PForLoop
    Statement <|-- PForever
    Statement <|-- PRepeat
    Statement <|-- PWhile
```

Sources: [Statement.h:77-106](), [Statement.cc:1-32]()

## Name Handling and Scoping

The P-Form has a sophisticated mechanism for handling names and scopes.

### Name Components

Names in Verilog can be simple identifiers or hierarchical paths. The P-Form represents names using several structures:

- `name_component_t` - A single name component with optional array indices
- `pform_name_t` - A list of name components forming a hierarchical path
- `index_component_t` - An array or bit select index

```mermaid
classDiagram
    class name_component_t {
        +perm_string name
        +list<index_component_t> index
    }
    
    class pform_name_t {
        +list<name_component_t>
    }
    
    class index_component_t {
        +ctype_t sel
        +PExpr* msb
        +PExpr* lsb
    }
    
    pform_name_t o-- name_component_t : contains
    name_component_t o-- index_component_t : contains
```

Sources: [pform_types.h:115-137]()

### Lexical Scopes

The P-Form maintains a lexical scope tree to represent the nesting of modules, tasks, functions, and begin-end blocks. Each scope can contain:

- Local symbols (wires, variables, parameters)
- Child scopes (tasks, functions, begin-end blocks)
- Type declarations (typedefs, enumerations)
- Import statements

The lexical scope is crucial for name resolution during elaboration.

```mermaid
flowchart TD
    A["Module\nScope"] --> B["Task\nScope"]
    A --> C["Function\nScope"]
    A --> D["Begin-End\nBlock Scope"]
    B --> E["Nested\nBlock Scope"]
    
    subgraph "Module Contents"
        F["Wires/Variables"]
        G["Parameters"]
        H["Tasks/Functions"]
        I["Types"]
    end
    
    A --- F
    A --- G
    A --- H
    A --- I
    
    style A fill:#f9f9f9,stroke:#666
    style B fill:#f9f9f9,stroke:#666
    style C fill:#f9f9f9,stroke:#666
    style D fill:#f9f9f9,stroke:#666
    style E fill:#f9f9f9,stroke:#666
    style F fill:#f9f9f9,stroke:#666
    style G fill:#f9f9f9,stroke:#666
    style H fill:#f9f9f9,stroke:#666
    style I fill:#f9f9f9,stroke:#666
```

Sources: [pform.cc:400-428](), [pform.cc:576-607]()

## Types Handling

The P-Form includes a sophisticated type system to represent Verilog and SystemVerilog data types.

### Base Types

Basic Verilog types include:

- `vector_type_t` - Bit vectors (e.g., `wire [7:0]`)
- `real_type_t` - Real numbers
- `atom_type_t` - Integer, time, etc.

### Complex Types

SystemVerilog extends the type system with:

- `struct_type_t` - Structure types
- `enum_type_t` - Enumeration types
- `class_type_t` - Class types
- `parray_type_t` - Packed arrays
- `uarray_type_t` - Unpacked arrays

```mermaid
classDiagram
    class data_type_t {
        +pform_dump(ostream&, unsigned)
        +debug_dump(ostream&)
        +elaborate_type(Design*, NetScope*)
    }
    
    class vector_type_t {
        +base_type_t base_type
        +bool signed_flag
        +list<pform_range_t> *pdims
    }
    
    class real_type_t {
        +type_code_t type_code_
    }
    
    class atom_type_t {
        +type_code type_code
        +bool signed_flag
    }
    
    class struct_type_t {
        +bool packed_flag
        +list<struct_member_t*> *members
    }
    
    class enum_type_t {
        +data_type_t *base_type
        +list<named_pexpr_t> *names
    }
    
    data_type_t <|-- vector_type_t
    data_type_t <|-- real_type_t
    data_type_t <|-- atom_type_t
    data_type_t <|-- struct_type_t
    data_type_t <|-- enum_type_t
    data_type_t <|-- class_type_t
    data_type_t <|-- parray_type_t
    data_type_t <|-- uarray_type_t
```

Sources: [pform_types.h:347-476](), [pform_types.cc:1-60]()

## Debugging and Dumping

The P-Form includes extensive debugging facilities to help with development and troubleshooting.

Each P-Form class includes a `dump` method that outputs its contents in a human-readable format. The `pform_dump` function can be called to dump an entire module's P-Form structure.

```mermaid
flowchart LR
    A["P-Form Object"] --> B["dump() Method"]
    B --> C["Human-Readable\nOutput"]
    
    D["Complete Module"] --> E["pform_dump()"]
    E --> F["Hierarchical\nDump"]
    
    style A fill:#f9f9f9,stroke:#666
    style B fill:#f9f9f9,stroke:#666
    style C fill:#f9f9f9,stroke:#666
    style D fill:#f9f9f9,stroke:#666
    style E fill:#f9f9f9,stroke:#666
    style F fill:#f9f9f9,stroke:#666
```

Sources: [pform_dump.cc:1-60](), [pform_dump.cc:209-321]()

## Integration with Elaboration

The P-Form is the starting point for elaboration, which converts the parsed representation into a netlist for simulation or synthesis. Each P-Form class includes methods to facilitate this conversion:

- `elaborate` - Elaborates the object into a netlist element
- `elaborate_scope` - Creates scopes during elaboration
- `elaborate_sig` - Elaborates signal declarations

These methods are called by the elaboration phase to transform the P-Form into the netlist representation.

```mermaid
flowchart LR
    subgraph "P-Form"
        A["Module"] --> B["elaborate_sig()"]
        A --> C["elaborate_scope()"]
        A --> D["elaborate()"]
        
        E["PWire"] --> F["elaborate_sig()"]
        G["PExpr"] --> H["elaborate_expr()"]
        I["Statement"] --> J["elaborate()"]
    end
    
    subgraph "Netlist"
        K["NetScope"]
        L["NetNet"]
        M["NetExpr"]
        N["NetProc"]
    end
    
    B --> L
    C --> K
    D --> K
    F --> L
    H --> M
    J --> N
    
    style A fill:#f9f9f9,stroke:#666
    style B fill:#f9f9f9,stroke:#666
    style C fill:#f9f9f9,stroke:#666
    style D fill:#f9f9f9,stroke:#666
    style E fill:#f9f9f9,stroke:#666
    style F fill:#f9f9f9,stroke:#666
    style G fill:#f9f9f9,stroke:#666
    style H fill:#f9f9f9,stroke:#666
    style I fill:#f9f9f9,stroke:#666
    style J fill:#f9f9f9,stroke:#666
    style K fill:#f9f9f9,stroke:#666
    style L fill:#f9f9f9,stroke:#666
    style M fill:#f9f9f9,stroke:#666
    style N fill:#f9f9f9,stroke:#666
```

Sources: [elab_scope.cc:61-89](), [elab_sig.cc:89-142]()

## Summary

The Frontend: Parser and P-Form system in Icarus Verilog provides a robust foundation for the compiler's operation. It reads Verilog source code, analyzes its structure according to the language grammar, and builds a rich intermediate representation that captures all aspects of the design.

The P-Form provides a comprehensive representation of Verilog designs, supporting both traditional Verilog features and SystemVerilog extensions. This representation is then used by the elaboration phase to create a netlist that can be simulated or synthesized.

The modular design of the frontend, with clear separation between lexical analysis, parsing, and P-Form construction, facilitates maintenance and extension of the compiler to support new language features.

Sources: [parse.y](), [pform.cc](), [pform.h]()

---

# Page: Middle-end: Elaboration and Netlist

# Middle-end: Elaboration and Netlist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PExpr.cc](PExpr.cc)
- [PExpr.h](PExpr.h)
- [design_dump.cc](design_dump.cc)
- [elab_expr.cc](elab_expr.cc)
- [elab_lval.cc](elab_lval.cc)
- [elab_net.cc](elab_net.cc)
- [elaborate.cc](elaborate.cc)
- [expr_synth.cc](expr_synth.cc)
- [ivl.def](ivl.def)
- [ivl_target.h](ivl_target.h)
- [netlist.cc](netlist.cc)
- [netlist.h](netlist.h)
- [netmisc.cc](netmisc.cc)
- [netmisc.h](netmisc.h)
- [symbol_search.cc](symbol_search.cc)
- [t-dll-api.cc](t-dll-api.cc)
- [t-dll-proc.cc](t-dll-proc.cc)
- [t-dll.cc](t-dll.cc)
- [t-dll.h](t-dll.h)
- [tgt-stub/stub.c](tgt-stub/stub.c)
- [tgt-vvp/vvp_scope.c](tgt-vvp/vvp_scope.c)

</details>



## Purpose and Scope

This document describes the middle-end phase of the Icarus Verilog compiler, which sits between the frontend parser and the backend code generation. The middle-end consists of two main processes:

1. **Elaboration** - Transforms the parsed abstract syntax tree (P-Form) into a flattened netlist representation
2. **Netlist Construction** - Builds a comprehensive interconnected data structure that represents the design

The middle-end is responsible for resolving hierarchical references, calculating expression widths, connecting module instances, and creating a complete representation of the design that can be used by backend code generators.

For information about the frontend parsing phase that generates the P-Form, see [Frontend: Parser and P-Form](#2.1). For details about optimization passes applied to the netlist, see [Optimization Passes](#2.3).

## Elaboration Process Overview

Elaboration converts the hierarchical design described in the Verilog source into a flattened representation where every object is fully defined with concrete types, sizes, and connections. This process resembles what happens in actual hardware, where module instantiations create physical copies of circuitry.

```mermaid
flowchart TD
    subgraph "Input"
        A["P-Form Description"]
    end
    
    subgraph "Elaboration Process"
        B["Scope Elaboration"]
        C["Parameter Processing"]
        D["Signal Elaboration"]
        E["Expression Elaboration"]
        F["Module Instance Elaboration"]
        G["Gate Elaboration"]
        H["Continuous Assignment Elaboration"]
        
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G --> H
    end
    
    subgraph "Output"
        I["Flattened Netlist"]
    end
    
    A --> B
    H --> I
```

Sources: [elaborate.cc:1-70](), [elab_expr.cc:1-50](), [elab_net.cc:1-50]()

### Key Elaboration Steps

1. **Scope Elaboration**: Creates a hierarchy of `NetScope` objects that represent modules, functions, tasks, and other namespace constructs.

2. **Parameter Elaboration**: Resolves parameter values, including defparam statements and module parameter overrides.

3. **Signal Elaboration**: Creates `NetNet` objects for all signals (wires, regs, etc.) with their proper sizes and types.

4. **Expression Elaboration**: Converts P-Form expressions (`PExpr`) into netlist expressions (`NetExpr`), calculating widths and types.

5. **Module Instance Elaboration**: Processes module instantiations, creates the necessary netlist objects, and connects ports.

6. **Gate Elaboration**: Elaborates primitive gates and user-defined primitives into the netlist.

7. **Continuous Assignment Elaboration**: Processes continuous assignments, connecting drivers to nets.

## Core Netlist Data Structures

The netlist is built using several key C++ classes that form a comprehensive representation of the design. These classes work together to represent both the design hierarchy and the interconnections between different elements.

```mermaid
classDiagram
    class LineInfo {
        +get_fileline() : const char*
    }
    
    class NetPins {
        +pin_count() : unsigned
        +pin(unsigned) : Link&
        +set_default_dir(Link::DIR) : void
    }
    
    class NetObj {
        +scope() : NetScope*
        +name() : perm_string
        +rise_time() : const NetExpr*
        +fall_time() : const NetExpr*
        +decay_time() : const NetExpr*
    }
    
    class NetNode {
        +emit_node() : bool
        +dump_node() : void
    }
    
    class NetNet {
        +type() : Type
        +port_type() : PortType
        +data_type() : ivl_variable_type_t
        +get_signed() : bool
        +vector_width() : unsigned long
    }
    
    class Nexus {
        +first_nlink() : Link*
        +count_io() : void
        +has_floating_input() : bool
        +drivers_present() : bool
    }
    
    class Link {
        +set_dir(DIR) : void
        +get_dir() : DIR
        +nexus() : Nexus*
        +is_linked() : bool
    }
    
    class Design {
        +elaborate() : void
        +find_scope() : NetScope*
        +find_signal() : NetNet*
    }
    
    LineInfo <|-- NetPins
    NetPins <|-- NetObj
    NetObj <|-- NetNode
    NetObj <|-- NetNet
    
    NetPins *-- Link : "pins"
    Link o-- Nexus : "connections"
    Design o-- NetNode : "nodes"
    Design o-- NetScope : "root_scopes"
    NetScope o-- NetScope : "children"
    NetScope o-- NetNet : "signals"
```

Sources: [netlist.h:100-300](), [netlist.cc:100-200]()

### Key Classes

1. **NetScope**: Represents a scope in the design hierarchy (module, function, task, etc.)

2. **NetNet**: Represents a signal in the design (wire, reg, logic, etc.), with its type, width, and connections

3. **NetNode**: Base class for all structural elements like gates, instances, and other processing elements

4. **Nexus**: Represents a connection point in the design, where multiple pins can be connected

5. **Link**: Represents a pin on a device (NetNode or NetNet) and its connection to a Nexus

6. **Design**: Contains the entire elaborated design, including all scopes, nodes, and signals

## Elaboration Implementation

### Signal Elaboration

Signals (like wires and registers) are elaborated into `NetNet` objects. Their data types, dimensions, and other properties are determined and stored in the netlist.

```mermaid
flowchart TD
    A["PWire (P-Form)"] --> B["Elaborate Signal"]
    B --> C{"Signal Type?"}
    C -->|"reg/logic"| D["Create NetNet with REG type"]
    C -->|"wire"| E["Create NetNet with WIRE type"]
    C -->|"supply0/1"| F["Create NetNet with SUPPLY type"]
    
    D --> G["Calculate Signal Width"]
    E --> G
    F --> G
    
    G --> H["Create Vector Type"]
    H --> I["Set Signal Properties"]
    I --> J["Add Signal to Scope"]
```

Sources: [netlist.h:638-680](), [netlist.cc:493-570](), [elab_net.cc:45-100]()

### NetNet Types and Properties

The `NetNet` class represents all signals in the design and supports various types and properties:

| Type | Description | Direction | Common Use Cases |
|------|-------------|-----------|------------------|
| WIRE | Basic wire | PASSIVE | Connecting elements, structural nets |
| REG | Register | OUTPUT | Procedural assignments, state storage |
| SUPPLY0 | Constant 0 | OUTPUT | Ground connections |
| SUPPLY1 | Constant 1 | OUTPUT | Power connections |
| TRI | Tri-state wire | PASSIVE | Bi-directional interfaces |
| TRI0 | Pulls to 0 when undriven | OUTPUT | Pull-down resistors |
| TRI1 | Pulls to 1 when undriven | OUTPUT | Pull-up resistors |
| UNRESOLVED_WIRE | Wire with one driver only | PASSIVE | System Verilog nets |

Sources: [netlist.h:668-673](), [netlist.cc:493-520]()

### Expression Elaboration

Expression elaboration is a critical part of the middle-end. It involves converting P-Form expressions into netlist expressions, calculating widths, and determining sign properties.

```mermaid
flowchart TD
    A["PExpr (P-Form Expression)"] --> B["elaborate_expr()"]
    B --> C["Test Expression Width"]
    C --> D["Determine Expression Type"]
    D --> E{"Expression Kind?"}
    
    E -->|"Binary"| F["Elaborate Binary Op"]
    E -->|"Unary"| G["Elaborate Unary Op"]
    E -->|"Constant"| H["Create NetEConst"]
    E -->|"Signal"| I["Create NetESignal"]
    E -->|"Other"| J["Elaborate Other"]
    
    F --> K["Create NetExpr"]
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Return NetExpr"]
```

Sources: [elab_expr.cc:93-178](), [PExpr.h:142-155]()

### Expression Width Calculation

Width calculation is an important aspect of expression elaboration. The compiler must determine the width of expressions to ensure correct behavior.

```mermaid
flowchart TD
    A["PExpr::test_width()"] --> B{"Expression Type?"}
    
    B -->|"Binary Op"| C["PEBinary::test_width()"]
    B -->|"Concat"| D["PEConcat::test_width()"]
    B -->|"Constant"| E["PENumber::test_width()"]
    B -->|"Signal"| F["PEIdent::test_width()"]
    
    C --> G["Calculate Left Operand Width"]
    G --> H["Calculate Right Operand Width"]
    H --> I["Determine Result Width"]
    
    D --> J["Calculate Width of Each Item"]
    J --> K["Sum Item Widths"]
    
    E --> L["Set Width from Constant Value"]
    
    F --> M["Get Width from Signal Declaration"]
    
    I --> N["Return Expression Width"]
    K --> N
    L --> N
    M --> N
```

Sources: [elab_expr.cc:46-193](), [PExpr.h:127-143]()

## Elaborating Module Instances

Module instantiation involves creating a copy of the module's internals and connecting ports according to the instantiation parameters.

```mermaid
flowchart TD
    A["PGModule::elaborate()"] --> B["Create New Scope"]
    B --> C["Process Parameters"]
    C --> D["Elaborate Signals"]
    D --> E["Connect Ports"]
    E --> F["Elaborate Module Contents"]
    F --> G["Return Elaborated Module"]
    
    E --> E1["Map Port Connections"]
    E1 --> E2["Check Port Types"]
    E2 --> E3["Handle Width Mismatches"]
    E3 --> E4["Create Port Connections"]
```

Sources: [elaborate.cc:1037-1127]()

## Continuous Assignment Elaboration

Continuous assignments (assign statements) are elaborated to connect drivers to nets.

```mermaid
flowchart TD
    A["PGAssign::elaborate()"] --> B["Elaborate LHS"]
    B --> C["Elaborate RHS"]
    C --> D["Check Type and Width Compatibility"]
    D --> E["Create Driver for RHS"]
    E --> F["Connect Driver to LHS"]
    
    D -->|"Width Mismatch"| G["Add Part Select or Padding"]
    G --> E
```

Sources: [elaborate.cc:113-252]()

## Nexus and Connectivity

The `Nexus` and `Link` classes form the connectivity mechanism in the netlist. Each `NetPins` object (which is the base class for `NetNet` and `NetNode`) has a set of pins that can connect to other pins.

```mermaid
flowchart TD
    A["NetNet A"] -- "pin(0)" --> B["Link"]
    C["NetNode (Gate)"] -- "pin(0)" --> D["Link"]
    
    B --> E["Nexus"]
    D --> E
    
    E -- "first_nlink()" --> B
    B -- "next_nlink()" --> D
    D -- "next_nlink()" --> F["..."]
```

Sources: [netlist.h:109-206](), [netlist.cc:94-146]()

### Linking Process

When two pins (represented by `Link` objects) are connected, they share the same `Nexus`. The `Nexus` maintains a circular linked list of all the `Link` objects connected to it.

```mermaid
flowchart TD
    subgraph "Before Connection"
        A1["NetNet A"] --"pin(0)"--> B1["Link"]
        B1 --> C1["Nexus 1"]
        
        D1["NetNode"] --"pin(0)"--> E1["Link"]
        E1 --> F1["Nexus 2"]
    end
    
    subgraph "After Connection"
        A2["NetNet A"] --"pin(0)"--> B2["Link"]
        D2["NetNode"] --"pin(0)"--> E2["Link"]
        
        B2 --> C2["Shared Nexus"]
        E2 --> C2
        
        C2 --"first_nlink()"--> B2
        B2 --"next_nlink()"--> E2
        E2 --"next_nlink()"--> B2
    end
```

Sources: [netlist.h:360-440]()

## Design Class

The `Design` class is the top-level container for the entire elaborated design. It holds all the root scopes, nodes, and other elements that make up the design.

```mermaid
flowchart TD
    A["Design"] --> B["Root Scopes"]
    A --> C["Nodes"]
    A --> D["Processes"]
    A --> E["Constants"]
    
    B --> F["Module Scopes"]
    B --> G["Package Scopes"]
    
    F --> H["Child Scopes"]
    F --> I["Signals"]
    F --> J["Parameters"]
```

Sources: [netlist.h:56-64](), [t-dll.h:50-55]()

## Summary

The middle-end of Icarus Verilog transforms the parsed Verilog code into a flattened netlist representation. This involves:

1. Elaborating the design hierarchy into interconnected `NetScope`, `NetNet`, and `NetNode` objects
2. Calculating expression widths and types for all expressions
3. Connecting modules and their ports
4. Creating a comprehensive netlist that represents the design structure

The resulting netlist is then passed to the backend for code generation or simulation.

---

# Page: Optimization Passes

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cprop.cc](cprop.cc)
- [dup_expr.cc](dup_expr.cc)
- [eval_tree.cc](eval_tree.cc)
- [link_const.cc](link_const.cc)
- [net_expr.cc](net_expr.cc)
- [net_func_eval.cc](net_func_eval.cc)
- [net_link.cc](net_link.cc)
- [net_nex_output.cc](net_nex_output.cc)
- [syn-rules.y](syn-rules.y)
- [synth2.cc](synth2.cc)
- [t-dll-expr.cc](t-dll-expr.cc)
- [verinum.cc](verinum.cc)
- [verinum.h](verinum.h)

</details>



This page documents the optimization passes in Icarus Verilog that transform and improve the netlist representation after elaboration and before code generation. These optimizations help reduce the complexity of the generated code and improve simulation performance.

The optimization passes operate on the netlist representation of the design, which is created during the elaboration phase (see [Middle-end: Elaboration and Netlist](#2.2)). They manipulate the netlist to simplify expressions, propagate constants, and perform other transformations that preserve the functionality while improving efficiency.

## Overview of Optimization Passes

Icarus Verilog employs several optimization passes that work together to produce an optimized netlist. The main passes include:

1. **Constant Propagation** - Identifies constant values in the design and propagates them through the netlist
2. **Expression Evaluation** - Evaluates expressions at compile time when possible
3. **Synthesis Optimizations** - Transforms the netlist to improve synthesis results

```mermaid
flowchart TD
    A["Elaborated Netlist"] --> B["Constant Propagation\ncprop.cc"]
    B --> C["Expression Evaluation\neval_tree.cc"]
    C --> D["Synthesis Optimizations\nsynth2.cc"]
    D --> E["Optimized Netlist"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [cprop.cc:447-470](), [eval_tree.cc:34-37](), [synth2.cc:77-75]()

## Constant Propagation

The constant propagation pass identifies nodes in the netlist that represent constant values and replaces them with their actual values. This simplifies the netlist by removing unnecessary nodes and connections.

### Constant Propagation Process

The constant propagation pass is implemented in the `cprop` function in `cprop.cc`. It operates by iteratively scanning the design for optimization opportunities until no more optimizations can be performed.

```mermaid
flowchart TD
    A["Start Constant Propagation"] --> B["Create cprop_functor"]
    B --> C["Apply functor to design"]
    C --> D{"Optimizations\nfound?"}
    D -- "Yes" --> C
    D -- "No" --> E["Remove dangling constants\n(cprop_dc_functor)"]
    E --> F["End Constant Propagation"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [cprop.cc:447-470]()

### Constant Propagation Functor

The `cprop_functor` class implements the visitor pattern to traverse the netlist and apply constant propagation optimizations to different node types.

```mermaid
classDiagram
    class cprop_functor {
        +unsigned count
        +void signal(Design*, NetNet*)
        +void lpm_add_sub(Design*, NetAddSub*)
        +void lpm_compare(Design*, const NetCompare*)
        +void lpm_concat(Design*, NetConcat*)
        +void lpm_ff(Design*, NetFF*)
        +void lpm_logic(Design*, NetLogic*)
        +void lpm_mux(Design*, NetMux*)
        +void lpm_part_select(Design*, NetPartSelect*)
    }
    
    class functor_t {
        <<abstract>>
    }
    
    functor_t <|-- cprop_functor
```

Sources: [cprop.cc:40-54]()

The `cprop_functor` handles different netlist elements:

- **Concatenations** - Evaluates constant concatenations and replaces them with a single constant
- **Flip-Flops** - Removes unused flip-flops and optimizes redundant ones
- **Multiplexers** - Simplifies multiplexers with constant selects
- **Part Selects** - Combines multiple part selects into efficient concatenations

Sources: [cprop.cc:82-348]()

### Dangling Constant Cleanup

After the main constant propagation pass, a second functor called `cprop_dc_functor` is applied to clean up any dangling constants left in the netlist. This ensures that no unused constants remain in the final netlist.

Sources: [cprop.cc:356-444]()

## Expression Evaluation

The expression evaluation system evaluates expressions at compile time when possible. This is used both for constant propagation and for evaluating expressions in generate blocks, parameter assignments, and other contexts.

### Expression Tree Evaluation

The expression tree evaluation is implemented through the `eval_tree` method that's present in various expression classes. The base implementation is in the `NetExpr` class, with specific implementations for different expression types.

```mermaid
classDiagram
    class NetExpr {
        +eval_tree() : NetExpr*
    }
    
    class NetEBinary {
        +eval_tree() : NetExpr*
        +eval_arguments_(const NetExpr*, const NetExpr*) : NetExpr*
    }
    
    class NetEBAdd {
        +eval_tree() : NetExpr*
        +eval_arguments_(const NetExpr*, const NetExpr*) : NetExpr*
        +eval_tree_real_(const NetExpr*, const NetExpr*) : NetECReal*
    }
    
    class NetEBComp {
        +eval_arguments_(const NetExpr*, const NetExpr*) : NetEConst*
        +eval_less_(const NetExpr*, const NetExpr*) : NetEConst*
        +eval_leeq_(const NetExpr*, const NetExpr*) : NetEConst*
    }
    
    class NetEConcat {
        +eval_tree() : NetEConst*
        +eval_arguments_(const vector<NetExpr*>&, unsigned) : NetEConst*
    }
    
    NetExpr <|-- NetEBinary
    NetEBinary <|-- NetEBAdd
    NetEBinary <|-- NetEBComp
    NetExpr <|-- NetEConcat
```

Sources: [eval_tree.cc:34-1240]()

The key expression evaluation methods include:

- **NetExpr::eval_tree()** - Base method that returns 0 by default
- **NetEBinary::eval_tree()** - Evaluates binary expressions by evaluating operands and combining results
- **NetEConcat::eval_tree()** - Evaluates concatenations by evaluating each component and combining them

Sources: [eval_tree.cc:34-37](), [eval_tree.cc:94-198](), [eval_tree.cc:1099-1192]()

### Binary Expression Evaluation

Binary expressions (like addition, multiplication, comparison) are evaluated by:
1. Evaluating both operands
2. Checking if both operands are constants
3. Performing the operation and returning a new constant

For example, addition is evaluated by `NetEBAdd::eval_arguments_`:

```
if (expr_type() == IVL_VT_REAL)
    return eval_tree_real_(l, r);

const NetEConst*lc = dynamic_cast<const NetEConst*>(l);
const NetEConst*rc = dynamic_cast<const NetEConst*>(r);

if (lc != 0 && rc != 0) {
    verinum lval = lc->value();
    verinum rval = rc->value();
    
    verinum val;
    switch (op_) {
        case '+':
          val = cast_to_width(lval + rval, wid);
          break;
        case '-':
          val = cast_to_width(lval - rval, wid);
          break;
        default:
          return 0;
    }
    
    NetEConst *res = new NetEConst(val);
    return res;
}
```

Sources: [eval_tree.cc:199-240]()

### Number Handling

The `verinum` class provides the functionality for handling Verilog numbers and performing operations on them. This is essential for constant propagation and expression evaluation.

Key operations implemented for `verinum` include:
- Arithmetic operations (+, -, *, /, %)
- Bitwise operations (|, &, ^, ~)
- Comparison operations (==, !=, <, >, <=, >=)
- Shift operations (<<, >>)

Sources: [verinum.cc:47-896](), [verinum.h:37-188]()

## Synthesis Optimizations

Synthesis optimizations focus on transforming the netlist to improve synthesis results, particularly for FPGA and ASIC targets.

### Enables and Bitmasks

A key part of synthesis optimization is the handling of enables and bitmasks for conditional assignments. These optimizations help generate more efficient hardware by:

1. Identifying when all bits of a signal are driven
2. Using enables to avoid inferring latches when possible
3. Combining part selects into more efficient structures

```mermaid
flowchart TD
    A["Conditional Statement"] --> B{"All bits\ndriven?"}
    B -- "Yes" --> C["Use Enable Signal"]
    B -- "No" --> D{"Synthesis\nContext?"}
    D -- "Async" --> E["Error: Bit-level\nlatch enable needed"]
    D -- "Sync" --> F["Use FF outputs\nfor undriven bits"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [synth2.cc:31-75](), [synth2.cc:241-292]()

### Asynchronous Block Synthesis

The `synth_async` methods in various process classes implement synthesis of asynchronous blocks. They analyze conditional statements to determine which signals need enables and which bits are driven in all conditions.

Key components involved:
- **synth_async_block_substatement_** - Processes individual statements in a block
- **merge_sequential_enables** - Combines enables from sequential statements
- **merge_sequential_masks** - Combines bitmasks from sequential statements
- **merge_parallel_masks** - Combines bitmasks from parallel (alternative) statements
- **all_bits_driven** - Checks if all bits in a signal are driven

Sources: [synth2.cc:534-619](), [synth2.cc:167-239]()

### Assignment Synthesis

The `NetAssignBase::synth_async` method synthesizes assignments by:
1. Handling concatenations on the left-hand side
2. Synthesizing the right-hand side expression
3. Connecting the result to the left-hand side
4. Updating enables and bitmasks appropriately

Sources: [synth2.cc:309-532]()

## Function Evaluation

Function evaluation allows compile-time evaluation of user-defined Verilog functions. This is particularly important for parameter calculations and generate blocks.

```mermaid
flowchart TD
    A["NetFuncDef::evaluate_function"] --> B["Create context map"]
    B --> C["Load input ports"]
    C --> D["Find local variables"]
    D --> E["Execute initialization"]
    E --> F["Execute function body"]
    F --> G["Extract result"]
    G --> H["Clean up context"]
    
    classDef default stroke:#333,stroke-width:1px;
```

The function evaluation process:
1. Creates a context map for variables
2. Loads input ports with argument values
3. Collects local variable definitions
4. Executes the function body
5. Returns the function result

Sources: [net_func_eval.cc:58-162](), [net_func_eval.cc:164-598]()

## Integration in the Compilation Pipeline

The optimization passes are integrated into the overall compilation pipeline as shown below:

```mermaid
flowchart TD
    A["Parser"] --> B["P-Form"]
    B --> C["Elaboration"]
    C --> D["Netlist"]
    D --> E["Optimization Passes"]
    E --> F["Code Generation"]
    
    subgraph "Optimization Passes"
        E1["Constant Propagation"]
        E2["Expression Evaluation"]
        E3["Synthesis Optimizations"]
    end
    
    E1 --> E2 --> E3
    
    classDef default stroke:#333,stroke-width:1px;
```

The optimization passes work together to transform the netlist into a more efficient representation:

1. **Constant Propagation** identifies and propagates constants through the netlist
2. **Expression Evaluation** evaluates complex expressions at compile time
3. **Synthesis Optimizations** transform the netlist to improve synthesis results

These optimizations help produce more efficient simulations and synthesis results by simplifying the netlist and reducing the amount of work needed at runtime.

Sources: [cprop.cc:447-470](), [eval_tree.cc:34-37](), [synth2.cc:77-75]()

---

# Page: Backend: Code Generation

# Backend: Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emit.cc](emit.cc)
- [target.cc](target.cc)
- [target.h](target.h)

</details>



## Overview

The Backend Code Generation system in Icarus Verilog is responsible for transforming the optimized netlist representation into different target code formats. It's the final stage of the compilation pipeline that follows the optimization passes described in [Optimization Passes](#2.3). This subsystem implements the "visitor pattern" to traverse the netlist and emit appropriate code for each element according to the selected target format.

The backend is designed with a pluggable architecture that allows different code generators to be implemented for various targets while sharing the same netlist traversal mechanism.

Sources: [target.h:22-59](), [emit.cc:24-37]()

## Target Interface Architecture

The code generation backend is built around the abstract `target_t` interface that defines methods for handling every type of element in the netlist. This interface acts as a bridge between the generic netlist representation and specific output formats.

```mermaid
classDiagram
    class target_t {
        <<abstract>>
        +int errors
        +bool start_design(const Design*)
        +void scope(const NetScope*)
        +void signal(const NetNet*)
        +void logic(const NetLogic*)
        +bool process(const NetProcTop*)
        +bool net_const(const NetConst*)
        +int end_design(const Design*)
        +Many other methods...
    }
    
    class VVP_Target {
        +Implements target_t for VVP format
    }
    
    class VHDL_Target {
        +Implements target_t for VHDL format
    }
    
    class Verilog95_Target {
        +Implements target_t for Verilog-95
    }
    
    target_t <|-- VVP_Target
    target_t <|-- VHDL_Target
    target_t <|-- Verilog95_Target
    
    class target {
        +const char* name
        +target_t* meth
    }
    
    target o-- target_t : contains
```

The `target_t` interface declares over 80 virtual methods, each responsible for handling a specific type of netlist element. Target implementations override these methods to generate appropriate code for their output format. The main categories of methods include:

1. **Design structure handling** - methods like `scope()`, `signal()`, and `event()`
2. **Logic element handling** - methods like `logic()`, `lpm_add_sub()`, and `lpm_mux()`
3. **Process handling** - methods like `process()`, `proc_assign()`, and `proc_case()`
4. **Expression handling** - handled through the `expr_scan_t` interface

Any method not implemented by a target will cause a warning or error message to be emitted, indicating the target doesn't support that feature.

Sources: [target.h:46-158]()

## Emission Process

The design emission process is initiated by the `Design::emit()` method, which traverses the entire design hierarchy and calls the appropriate methods on the target implementation.

```mermaid
flowchart TD
    A["Design::emit(target_t*)"] --> B["target_t::start_design()"]
    B --> C["Emit Package Scopes"]
    C --> D["Emit Root Scopes"]
    D --> E["Emit Nodes (Gates/Logic)"]
    E --> F["Emit Branches"]
    F --> G["Emit Task/Function Definitions"]
    G --> H["Emit Processes"]
    H --> I["target_t::end_design()"]
    
    subgraph "Scope Emission"
        C1["NetScope::emit_scope()"] --> C2["target_t::scope()"]
        C2 --> C3["Emit Events"]
        C3 --> C4["Emit Classes"]
        C4 --> C5["Emit Enumerations"]
        C5 --> C6["Emit Child Scopes"]
        C6 --> C7["Emit Signals"]
        C7 --> C8["Emit Signal Paths"]
    end
    
    C --> C1
    D --> C1
```

The emission process follows these key steps:

1. The design emission begins with the target's `start_design()` method
2. Package scopes are emitted first
3. All root scopes are emitted, which recursively emit their child scopes
4. All nodes (gates, modules, primitives) are emitted
5. Branches (for analog simulation) are emitted
6. Task and function definitions are emitted
7. All processes (procedural blocks) are emitted
8. The target's `end_design()` method is called

This traversal ensures that all elements of the design are processed in a consistent order, allowing target implementations to generate coherent output files.

Sources: [emit.cc:547-620]()

## Node Emission Mechanism

Each node in the netlist has an `emit_node()` method that delegates to the appropriate target method. This forms a double-dispatch pattern where nodes know which target method to call, and targets know how to generate code for each node type.

```mermaid
sequenceDiagram
    participant Design as "Design"
    participant Node as "NetNode"
    participant Target as "target_t"
    
    Design->>Design: emit()
    Design->>Node: emit_node(target)
    Node->>Target: node-specific method (e.g., lpm_add_sub())
    Target-->>Node: return success/failure
    Node-->>Design: return success/failure
```

For example, a `NetAddSub` node's `emit_node()` method calls the target's `lpm_add_sub()` method, while a `NetLogic` node calls the target's `logic()` method. This mechanism allows each node type to be handled appropriately by each target implementation.

Some key examples:

- Logic gates call `target->logic(this)`
- Flip-flops call `target->lpm_ff(this)`
- Multiplexers call `target->lpm_mux(this)`
- Constant values call `target->net_const(this)`

Sources: [emit.cc:38-206]()

## Procedural Block Emission

Procedural blocks (like always blocks, initial blocks) are handled through a similar mechanism. Each process type has an `emit_proc()` method that delegates to the appropriate target method.

```mermaid
classDiagram
    class NetProc {
        <<abstract>>
        +virtual bool emit_proc(target_t*)
    }
    
    class NetAssign {
        +bool emit_proc(target_t*)
    }
    
    class NetBlock {
        +bool emit_proc(target_t*)
        +void emit_recurse(target_t*)
    }
    
    class NetCase {
        +bool emit_proc(target_t*)
    }
    
    class NetCondit {
        +bool emit_proc(target_t*)
        +bool emit_recurse_if(target_t*)
        +bool emit_recurse_else(target_t*)
    }
    
    NetProc <|-- NetAssign
    NetProc <|-- NetBlock
    NetProc <|-- NetCase
    NetProc <|-- NetCondit
```

Procedural statements are traversed recursively, with parent statements (like blocks and conditional statements) emitting their child statements. For example:

- Block statements (`begin/end`) recursively emit their contained statements
- Conditional statements (`if/else`) emit their condition expression and both branches
- Loop statements emit their body statement(s) and control expressions

This ensures that all procedural code is emitted in the correct structural order.

Sources: [emit.cc:218-448]()

## Expression Handling

Expressions within statements and node parameters are handled through the `expr_scan_t` interface, which provides methods for each expression type. Targets can implement this interface to generate code for expressions.

```mermaid
classDiagram
    class expr_scan_t {
        <<abstract>>
        +virtual void expr_const(const NetEConst*)
        +virtual void expr_signal(const NetESignal*)
        +virtual void expr_binary(const NetEBinary*)
        +virtual void expr_unary(const NetEUnary*)
        +Many other methods...
    }
    
    class NetExpr {
        <<abstract>>
        +virtual void expr_scan(expr_scan_t*)
    }
    
    class NetEConst {
        +void expr_scan(expr_scan_t*)
    }
    
    class NetESignal {
        +void expr_scan(expr_scan_t*)
    }
    
    class NetEBinary {
        +void expr_scan(expr_scan_t*)
    }
    
    NetExpr <|-- NetEConst
    NetExpr <|-- NetESignal
    NetExpr <|-- NetEBinary
```

Expression emission follows a similar pattern to node emission, where each expression type knows which expression scan method to call. This allows targets to handle different expression types appropriately.

Common expression types handled include:
- Constants (`expr_const`)
- Signals (`expr_signal`)
- Binary operations (`expr_binary`)
- Unary operations (`expr_unary`)
- Concatenations (`expr_concat`)
- Part selects (`expr_select`)

Sources: [emit.cc:622-745](), [target.h:160-186]()

## Default Target Implementation

The base `target_t` class provides default implementations for all methods that simply output error messages when called. This enables target implementations to override only the methods they need and get appropriate error messages for unsupported features.

For example, if a target doesn't implement support for continuous assignments (BUFZ gates), the default `bufz()` method will be called, which outputs an error message indicating the feature isn't supported.

Sources: [target.cc:33-619]()

## Target Registration and Selection

Targets are registered with the compiler using the `target` structure, which associates a name with a `target_t` implementation. The compiler selects a target based on command-line options and loads the appropriate target implementation.

```mermaid
flowchart LR
    A["Command Line\n-t target_name"] --> B["Load Target"]
    B --> C["Create target_t\nimplementation"]
    C --> D["Design::emit(target)"]
    D --> E["Target-specific\ncode generation"]
```

Each target module typically provides a `target_design` function that creates an instance of its `target_t` implementation and an initialization function that registers the target with the compiler.

Sources: [target.h:37-40]()

## Conclusion

The Backend Code Generation system in Icarus Verilog provides a flexible architecture for generating different output formats from the same netlist representation. Through the `target_t` interface and visitor pattern, it allows for new targets to be added without changing the core compiler code. The emission process traverses the design in a structured manner, calling appropriate methods on the target implementation to generate code for each element.

For more information about specific target implementations, see [Target-Specific Code Generators](#4).

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aclocal.m4](aclocal.m4)
- [tgt-vvp/draw_vpi.c](tgt-vvp/draw_vpi.c)
- [tgt-vvp/eval_expr.c](tgt-vvp/eval_expr.c)
- [tgt-vvp/eval_real.c](tgt-vvp/eval_real.c)
- [tgt-vvp/eval_vec4.c](tgt-vvp/eval_vec4.c)
- [tgt-vvp/stmt_assign.c](tgt-vvp/stmt_assign.c)
- [tgt-vvp/vvp_config.h.in](tgt-vvp/vvp_config.h.in)
- [tgt-vvp/vvp_priv.h](tgt-vvp/vvp_priv.h)
- [tgt-vvp/vvp_process.c](tgt-vvp/vvp_process.c)
- [vvp/arith.cc](vvp/arith.cc)
- [vvp/arith.h](vvp/arith.h)
- [vvp/array.cc](vvp/array.cc)
- [vvp/array.h](vvp/array.h)
- [vvp/codes.h](vvp/codes.h)
- [vvp/compile.cc](vvp/compile.cc)
- [vvp/compile.h](vvp/compile.h)
- [vvp/config.h.in](vvp/config.h.in)
- [vvp/event.cc](vvp/event.cc)
- [vvp/event.h](vvp/event.h)
- [vvp/lexor.lex](vvp/lexor.lex)
- [vvp/main.cc](vvp/main.cc)
- [vvp/parse.y](vvp/parse.y)
- [vvp/permaheap.cc](vvp/permaheap.cc)
- [vvp/permaheap.h](vvp/permaheap.h)
- [vvp/sfunc.cc](vvp/sfunc.cc)
- [vvp/statistics.cc](vvp/statistics.cc)
- [vvp/statistics.h](vvp/statistics.h)
- [vvp/stop.cc](vvp/stop.cc)
- [vvp/vpi_callback.cc](vvp/vpi_callback.cc)
- [vvp/vpi_const.cc](vvp/vpi_const.cc)
- [vvp/vpi_event.cc](vvp/vpi_event.cc)
- [vvp/vpi_priv.cc](vvp/vpi_priv.cc)
- [vvp/vpi_priv.h](vvp/vpi_priv.h)
- [vvp/vpi_real.cc](vvp/vpi_real.cc)
- [vvp/vpi_scope.cc](vvp/vpi_scope.cc)
- [vvp/vpi_signal.cc](vvp/vpi_signal.cc)
- [vvp/vpi_tasks.cc](vvp/vpi_tasks.cc)
- [vvp/vpi_time.cc](vvp/vpi_time.cc)
- [vvp/vpi_vthr_vector.cc](vvp/vpi_vthr_vector.cc)
- [vvp/vthread.cc](vvp/vthread.cc)
- [vvp/vvp_net.cc](vvp/vvp_net.cc)
- [vvp/vvp_net.h](vvp/vvp_net.h)
- [vvp/vvp_net_sig.cc](vvp/vvp_net_sig.cc)
- [vvp/vvp_net_sig.h](vvp/vvp_net_sig.h)
- [vvp/words.cc](vvp/words.cc)

</details>



The Icarus Verilog Runtime System is the core simulation engine responsible for executing compiled Verilog designs. It implements the event-driven simulation model of Verilog, handling thread scheduling, signal propagation, and time advancement to accurately simulate digital circuits behavior.

## Architecture Overview

The runtime system executes code in the VVP (Verilog VPI Plus) format, which is an intermediate representation generated by the Icarus Verilog compiler. Its major components include:

```mermaid
flowchart TB
    subgraph "Runtime System"
        TS["Thread System\n(vthread.cc)"] --> OS["Opcode Execution\n(codes.h)"]
        OS --> VS["Value System\n(vvp_net.h)"]
        VS --> NS["Network System\n(vvp_net.cc)"]
        TS <--> ES["Event System\n(schedule.cc)"]
        VPII["VPI Interface\n(vpi_priv.h)"] <--> TS
        VPII <--> NS
        ES --> TS
    end
    
    subgraph "External"
        VPIM["VPI Modules\n(sys_display.c, etc.)"] <--> VPII
        UI["User Interface"] <--> VPIM
    end
    
    CC["Compiled Code\n(.vvp files)"] --> OS
```

The main components of the runtime system are:

1. **Thread System**: Executes procedural code from initial and always blocks
2. **Network System**: Simulates the interconnected components and signals
3. **VPI Interface**: Provides standardized access to simulation objects
4. **Event System**: Manages time advancement and event processing
5. **Value System**: Implements Verilog's 4-state logic and data types

For information about the compilation process that generates VVP code, see [Backend: Code Generation](#2.4).
For details about the VPI interface implementation, see [VPI Interface](#3.2).

Sources:
- [vvp/vthread.cc]()
- [vvp/compile.cc]()
- [vvp/vvp_net.cc]()
- [vvp/vpi_priv.h]()

## Thread Execution Model

The thread system forms the backbone of the runtime, executing procedural code within a design.

### Thread Structure

Threads are represented by the `vthread_s` structure which contains:

```mermaid
classDiagram
    class vthread_s {
        +vvp_code_t pc
        +flags[512]: vvp_bit4_t
        +words[16]: int64_t/uint64_t
        +stack_vec4_: vector~vvp_vector4_t~
        +stack_real_: vector~double~
        +stack_str_: vector~string~
        +stack_obj_[32]: vvp_object_t
        +parent: vthread_s*
        +children: set~vthread_s*~
        +detached_children: set~vthread_s*~
        +parent_scope: __vpiScope*
        +wt_context, rd_context: vvp_context_t
        +i_am_joining: unsigned
        +i_have_ended: unsigned
        +is_scheduled: unsigned
    }

    vthread_s "1" -- "0..1" vthread_s: parent
    vthread_s "1" -- "*" vthread_s: children
    vthread_s "1" -- "1" __vpiScope: parent_scope
```

Key components include:
- **Program counter** (`pc`): Points to the current instruction
- **Flag registers**: 512 flags for conditional execution
- **Word registers**: 16 integer registers for temporary values
- **Value stacks**: Separate stacks for different value types (vectors, reals, strings, objects)
- **Thread relationships**: Parent/child links for fork/join operations
- **Execution state flags**: Track if a thread is joining, ended, scheduled, etc.

Sources:
- [vvp/vthread.cc:91-314]()

### Thread Lifecycle

The thread lifecycle is managed by several key functions:

- `vthread_new`: Creates a new thread with a starting program counter and scope
- `vthread_run`: Executes a thread until it pauses
- `vthread_schedule_list`: Schedules threads for execution
- `vthread_delete`: Cleans up thread resources

When a thread executes, it processes opcodes in a loop until it encounters an instruction that causes it to pause:

```c
for (;;) {
    vvp_code_t cp = thr->pc;
    thr->pc += 1;
    bool rc = (cp->opcode)(thr, cp);
    if (rc == false)
        break;
}
```

Each opcode function returns `true` to continue execution or `false` to pause the thread.

```mermaid
stateDiagram-v2
    [*] --> Created: vthread_new()
    Created --> Scheduled: schedule_vthread()
    Scheduled --> Running: vthread_run()
    Running --> Paused: %wait, %delay, etc.
    Running --> Joined: %join
    Running --> Ended: %end
    Paused --> Scheduled: event occurs
    Joined --> Scheduled: child completes
    Ended --> [*]: vthread_delete()

    note right of Running
      Execute instructions
      until return false
    end note
```

Sources:
- [vvp/vthread.cc:692-724]() - vthread_new
- [vvp/vthread.cc:860-886]() - vthread_run
- [vvp/vthread.cc:827-834]() - vthread_mark_scheduled
- [vvp/vthread.cc:821-825]() - vthread_delete

## Opcode System

The VVP runtime uses opcodes to represent operations. These are executed by the thread system to simulate Verilog behavior.

### Opcode Structure

An opcode is defined by a function pointer type:

```c
typedef bool (*vvp_code_fun)(vthread_t thr, vvp_code_t code);
```

The opcode table maps mnemonic names to implementation functions, with each opcode having its associated function in vthread.cc.

### Opcode Categories

VVP supports a comprehensive set of opcodes organized into functional categories:

| Category | Examples | Purpose |
|----------|----------|---------|
| Arithmetic | %add, %sub, %mul | Mathematical operations |
| Logical | %and, %or, %xor | Bitwise operations |
| Comparison | %cmp/e, %cmp/s | Value comparisons |
| Control | %jmp, %fork, %join | Thread control |
| Assignment | %assign/vec4 | Value assignment |
| Event | %wait, %event | Event handling |
| Memory | %load, %store | Memory access |

For example, the `%add` instruction pops two values from the stack, adds them, and pushes the result back to the stack.

Sources:
- [vvp/codes.h:27]() - opcode function type definition
- [vvp/compile.cc:87-321]() - opcode table
- [vvp/vthread.cc:1032-1043]() - %add implementation

## Value Representation System

The runtime uses several types to represent Verilog values with their full semantics.

### Four-Value Logic

The fundamental type is `vvp_bit4_t`, an enumeration with four values:

```c
enum vvp_bit4_t {
    BIT4_0 = 0,  // Logic 0
    BIT4_1 = 1,  // Logic 1
    BIT4_X = 3,  // Unknown
    BIT4_Z = 2   // High impedance
};
```

Operations on these values (AND, OR, XOR, etc.) follow Verilog's four-value logic rules.

### Vector Values

For multi-bit values, the runtime uses `vvp_vector4_t`, which implements:
- Vector construction and resizing
- Bit access and manipulation
- Arithmetic operations
- Logical operations
- Comparison operations

### Other Value Types

The runtime also supports:
- Real values (`double`): For Verilog real numbers
- String values (`std::string`): For string manipulation
- Object values (`vvp_object_t`): For user-defined types

Sources:
- [vvp/vvp_net.h:134-139]() - vvp_bit4_t definition
- [vvp/vvp_net.cc:478-544]() - bit operations
- [vvp/vvp_net.h:240-593]() - vvp_vector4_t definition

## Network System

The runtime uses a network of interconnected components to represent the structure of the circuit being simulated.

```mermaid
classDiagram
    class vvp_net_t {
        +vvp_net_ptr_t out_
        +vvp_net_ptr_t port[4]
        +vvp_net_fun_t* fun
        +vvp_net_fil_t* fil
        +link(vvp_net_ptr_t)
        +unlink(vvp_net_ptr_t)
    }
    
    class vvp_net_fun_t {
        <<abstract>>
        +recv_vec4(vvp_net_ptr_t, const vvp_vector4_t&)
        +recv_real(vvp_net_ptr_t, double)
        +recv_string(vvp_net_ptr_t, const string&)
    }
    
    class vvp_net_fil_t {
        <<abstract>>
        +filter_vec4(const vvp_vector4_t&, vvp_vector4_t&)
        +filter_real(double&)
        +filter_string(const string&)
    }
    
    vvp_net_t "1" -- "0..1" vvp_net_fun_t: has functor
    vvp_net_t "1" -- "0..1" vvp_net_fil_t: has filter
    vvp_net_t "1" -- "*" vvp_net_t: connects to
```

### Nets and Connections

The central element is `vvp_net_t`, which represents a net with connections to other nets. Nets connect through ports, forming the network that carries signals during simulation.

### Functors

Functors (`vvp_net_fun_t`) implement circuit behaviors:
- Logic gates (AND, OR, XOR, etc.)
- Arithmetic elements
- Memory elements (registers, flip-flops)
- Sequential elements (always blocks)

When a net receives a signal, it passes the signal to its functor, which processes it and may send signals to other nets.

### Filters

Filters (`vvp_net_fil_t`) modify signals passing through a net:
- Forcing values (for the Verilog force statement)
- Signal strength handling
- Multi-driver resolution

Sources:
- [vvp/vvp_net.h:50-52]() - vvp_net_t declaration
- [vvp/vvp_net.cc:67-269]() - vvp_net_t implementation

## VPI Interface

The VPI (Verilog Procedural Interface) provides a standardized way for external code to interact with the simulation.

```mermaid
classDiagram
    class __vpiHandle {
        <<abstract>>
        +get_type_code(): int
        +vpi_get(int): int
        +vpi_get_str(int): char*
        +vpi_get_value(p_vpi_value)
        +vpi_put_value(p_vpi_value, int): vpiHandle
    }
    
    class __vpiSignal {
        +within.scope: __vpiScope*
        +id.name: const char*
        +msb, lsb: __vpiDecConst
        +signed_flag: unsigned
        +node: vvp_net_t*
    }
    
    class __vpiScope {
        +scope: __vpiScope*
        +threads: set<vthread_t>
        +time_units: int
        +time_precision: int
    }
    
    class __vpiCallback {
        +cb_data: t_cb_data
        +next: __vpiCallback*
    }
    
    __vpiHandle <|-- __vpiSignal
    __vpiHandle <|-- __vpiScope
    __vpiHandle <|-- __vpiCallback
    __vpiSignal "1" -- "1" vvp_net_t: node
    __vpiScope "1" -- "*" vthread_t: threads
```

### VPI Handle Architecture

VPI objects are represented by handles derived from `__vpiHandle`. Each type of handle implements the VPI interface methods appropriate for its type:

- `__vpiSignal`: Represents Verilog nets and registers
- `__vpiScope`: Represents Verilog modules, tasks, and functions
- `__vpiCallback`: Represents registered callbacks
- And many others for different object types

### VPI Functions

The VPI functions defined in the IEEE standard are implemented in various files:
- `vpi_get`: Retrieves integer properties
- `vpi_get_str`: Retrieves string properties
- `vpi_get_value`: Retrieves object values
- `vpi_put_value`: Sets object values
- `vpi_register_cb`: Registers callbacks

These functions allow external code (like PLI applications) to interact with the simulation.

Sources:
- [vvp/vpi_priv.h:119-143]() - __vpiHandle definition
- [vvp/vpi_signal.cc]() - signal handling
- [vvp/vpi_callback.cc]() - callback implementation

## Event and Scheduling System

The runtime system implements Verilog's event-driven simulation model through its scheduling subsystem.

### Event Propagation

When a signal changes value, the change propagates through the network:
1. A driver assigns a new value to a net
2. The net's filter processes the value
3. The net's functor processes the value
4. The functor may send values to other nets
5. Value changes may trigger events, activating waiting threads

### Time Advancement

The scheduler manages simulation time:

```mermaid
flowchart TB
    Start --> CEA["Process all\ncurrent events"]
    CEA --> |"Thread executes\n%assign with delay"| SD["Schedule\ndelayed assignment"]
    CEA --> |"Thread executes\n%wait"| SW["Suspend thread,\nwait for event"]
    SD --> NFE["Find next\nfuture event"]
    SW --> NFE
    CEA --> |"No more\ncurrent events"| NFE
    NFE --> |"Future events\nexist"| AT["Advance time\nto next event"]
    NFE --> |"No future\nevents"| End
    AT --> CEA
```

1. Process all events at the current time
2. Find the earliest future event
3. Advance time to that event
4. Resume processing events

### Callback Mechanism

The VPI callback system allows external code to register callbacks for various events:
- Value changes
- Time changes
- Simulation start/end
- And others

These callbacks enable integration with user interfaces, waveform viewers, and other tools.

Sources:
- [vvp/schedule.cc]() - scheduler implementation
- [vvp/vpi_callback.cc]() - VPI callback system

## Automatic Variables and Contexts

The runtime supports automatic variables in Verilog tasks and functions through its context management system.

### Context Structure

A context (`vvp_context_t`) is a collection of variable instances for a specific invocation:

```c
typedef void**vvp_context_t;
```

Contexts are allocated with `vthread_alloc_context` and freed with `vthread_free_context`.

### Context Management

When a thread enters a function or task with automatic variables:
1. A new context is allocated
2. Variables are initialized in the context
3. When the thread exits, the context is freed or cached for reuse

This enables proper recursion and concurrent execution of tasks and functions.

Sources:
- [vvp/vvp_net.h:66-105]() - context definitions
- [vvp/vthread.cc:624-645]() - vthread_alloc_context
- [vvp/vthread.cc:652-670]() - vthread_free_context

## Conclusion

The Icarus Verilog Runtime System provides a complete environment for simulating Verilog designs. Its thread-based execution model, opcode system, network components, and VPI interface work together to efficiently implement Verilog's simulation semantics.

For more detailed information about specific components, see:
- [VVP Runtime Engine](#3.1)
- [VPI Interface](#3.2)
- [VPI System Tasks](#3.3)

Sources:
- [vvp/vthread.cc](): Thread execution engine
- [vvp/codes.h](): Opcode definitions
- [vvp/vvp_net.h]() and [vvp/vvp_net.cc](): Network components
- [vvp/vpi_priv.h]() and [vvp/vpi_signal.cc](): VPI interface

---

# Page: VVP Runtime Engine

# VVP Runtime Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tgt-vvp/draw_vpi.c](tgt-vvp/draw_vpi.c)
- [tgt-vvp/eval_expr.c](tgt-vvp/eval_expr.c)
- [tgt-vvp/eval_real.c](tgt-vvp/eval_real.c)
- [tgt-vvp/eval_vec4.c](tgt-vvp/eval_vec4.c)
- [tgt-vvp/stmt_assign.c](tgt-vvp/stmt_assign.c)
- [tgt-vvp/vvp_priv.h](tgt-vvp/vvp_priv.h)
- [tgt-vvp/vvp_process.c](tgt-vvp/vvp_process.c)
- [vvp/arith.cc](vvp/arith.cc)
- [vvp/arith.h](vvp/arith.h)
- [vvp/codes.h](vvp/codes.h)
- [vvp/compile.cc](vvp/compile.cc)
- [vvp/compile.h](vvp/compile.h)
- [vvp/lexor.lex](vvp/lexor.lex)
- [vvp/parse.y](vvp/parse.y)
- [vvp/vthread.cc](vvp/vthread.cc)
- [vvp/vvp_net.cc](vvp/vvp_net.cc)
- [vvp/vvp_net.h](vvp/vvp_net.h)
- [vvp/vvp_net_sig.cc](vvp/vvp_net_sig.cc)
- [vvp/vvp_net_sig.h](vvp/vvp_net_sig.h)

</details>



The VVP Runtime Engine is the simulation execution environment for compiled Verilog code in Icarus Verilog. It handles the execution of compiled VVP instructions, thread scheduling, value propagation, event handling, and system task execution. This document focuses on the internal architecture and operation of the runtime engine. For information about the compilation process that generates VVP code, see [Compilation Pipeline](#2). For details about the VPI interface that allows the runtime engine to interact with external code, see [VPI Interface](#3.2).

## Runtime Architecture Overview

The VVP Runtime Engine implements a multi-threaded, event-driven simulation model. The core components include:

```mermaid
classDiagram
    class vthread_s {
        +vvp_code_t pc
        +vvp_bit4_t flags[]
        +words[]
        +stack_vec4_
        +stack_real_
        +stack_str_
        +stack_obj_
        +execute()
    }
    
    class vvp_net_t {
        +vvp_net_ptr_t port[4]
        +vvp_net_fun_t* fun
        +vvp_net_fil_t* fil
        +link()
        +send_vec4()
    }
    
    class vvp_code_s {
        +vvp_code_fun opcode
        +uint32_t number
        +uint32_t bit_idx[2]
        +vvp_code_t cptr
        +vvp_code_t cptr2
        +void* net
    }
    
    class schedule_t {
        +event_queue
        +schedule_vthread()
        +run_scheduler()
    }
    
    vthread_s --> vvp_code_s: executes
    vthread_s --> vvp_net_t: interacts with
    schedule_t --> vthread_s: schedules
    vvp_net_t --> vvp_net_t: connects to
```

The runtime engine executes VVP code in threads (`vthread_s`), which interact with a network of interconnected nodes (`vvp_net_t`). The scheduler manages when threads execute based on events and delays.

Sources: [vvp/vthread.cc:54-314](). [vvp/vvp_net.cc:46-94](). [vvp/vthread.cc:859-886]().

## Thread Model

Threads in the VVP runtime are represented by the `vthread_s` structure, which maintains the state of a single thread of execution.

```mermaid
classDiagram
    class vthread_s {
        +vvp_code_t pc
        +flags[512]
        +words[16]
        +stack_vec4_
        +stack_real_
        +stack_str_
        +stack_obj_size_
        +parent
        +children
        +detached_children
        +parent_scope
        +wait_next
        +i_am_joining
        +i_am_detached
        +i_have_ended
        +wt_context
        +rd_context
    }

    class Thread_Execution {
        +vthread_run()
        +vthread_schedule_list()
        +vvp_send_vec4()
    }

    class Thread_Management {
        +vthread_new()
        +vthread_delete()
        +vthread_mark_scheduled()
    }

    Thread_Execution --> vthread_s: operates on
    Thread_Management --> vthread_s: creates/deletes
    vthread_s --> vthread_s: parent/child relationship
```

### Thread Components

Each thread contains:

- **Program Counter (`pc`)**: Points to the next instruction to execute
- **Flags**: Array of 512 4-value bits for condition codes and control flags
- **Word Registers**: Array of 16 64-bit registers for temporary calculations
- **Value Stacks**:
  - `stack_vec4_`: Stack of bit vectors (digital values)
  - `stack_real_`: Stack of real numbers (for analog values)
  - `stack_str_`: Stack of strings (for string manipulation)
  - `stack_obj_`: Stack of objects (for complex data structures)
- **Thread Relationships**:
  - `parent`: Pointer to the parent thread
  - `children`: Set of child threads created by this thread
  - `detached_children`: Set of detached child threads
- **Context Information**:
  - `wt_context`: Write context for automatic variables
  - `rd_context`: Read context for automatic variables

Sources: [vvp/vthread.cc:91-314](). [vvp/vthread.cc:692-824]().

### Thread Execution

The thread execution process follows this flow:

```mermaid
flowchart TD
    A["Schedule Thread"] --> B["vthread_run()"]
    B --> C["Fetch Instruction"]
    C --> D["Execute Opcode"]
    D --> E{Return Value?}
    E -- "true" --> C
    E -- "false" --> F["Thread Paused"]
    F --> G["Run Next Thread"]
    G --> B
```

1. A thread is scheduled to run by the scheduler
2. The `vthread_run()` function takes control of thread execution
3. Instructions are fetched from the program counter
4. The opcode function is called with the thread and instruction as arguments
5. If the opcode returns `true`, execution continues with the next instruction
6. If the opcode returns `false`, the thread is paused, and control returns to the scheduler

Sources: [vvp/vthread.cc:860-886](). [vvp/vthread.cc:904-912]().

### Thread Creation and Management

Threads are created using `vthread_new()`, which allocates and initializes a new thread structure. Thread relationships (parent-child) are managed during fork/join operations:

- **Fork**: Creates a new child thread using `vthread_new()`
- **Join**: Waits for a child thread to complete
- **End**: Marks a thread as completed and optionally schedules its parent

Sources: [vvp/vthread.cc:692-725](). [vvp/vthread.cc:768-818]().

## Value Representation

VVP uses several data types to represent values in a simulation:

### Bit Values and Vectors

- **`vvp_bit4_t`**: 4-value bits (0, 1, X, Z) used in digital simulation
- **`vvp_vector4_t`**: Vectors of 4-value bits representing multi-bit signals
- **`vvp_vector8_t`**: 8-value representation (adds strength information)

The 4-value system encodes as:
- `BIT4_0` = 0 (logic 0)
- `BIT4_1` = 1 (logic 1)
- `BIT4_X` = 3 (unknown)
- `BIT4_Z` = 2 (high impedance)

Vector values are stored in thread stacks and can be pushed/popped using methods like `push_vec4()` and `pop_vec4()`.

Sources: [vvp/vvp_net.h:134-139](). [vvp/vvp_net.h:240-379](). [vvp/vthread.cc:117-154]().

### Other Value Types

- **Reals**: Floating-point values stored as doubles
- **Strings**: Text values stored as C++ strings
- **Objects**: Complex data structures (arrays, class instances)

Each of these types has dedicated stack operations in the thread structure:
- `push_real()`, `pop_real()`, etc. for reals
- `push_str()`, `pop_str()`, etc. for strings
- Object operations via the `stack_obj_` array

Sources: [vvp/vthread.cc:158-228](). [vvp/vthread.cc:231-264]().

## Network Architecture

The VVP network models interconnections between components in the simulated design:

```mermaid
flowchart LR
    Net1["vvp_net_t"] -->|"port[0]"| Net2["vvp_net_t"]
    Net1 -->|"port[1]"| Net3["vvp_net_t"]
    Net1 -->|"port[2]"| Net4["vvp_net_t"]
    Net1 -->|"port[3]"| Net5["vvp_net_t"]
    
    subgraph "Node Detail"
        direction TB
        NodeA["vvp_net_t"] --- FunctorA["vvp_net_fun_t\n(functor)"]
        NodeA --- FilterA["vvp_net_fil_t\n(filter)"]
    end
```

### Network Components

- **`vvp_net_t`**: Represents a node in the network with:
  - Up to four output ports connecting to other nodes
  - An optional functor that processes inputs
  - An optional filter that modifies outputs
  
- **`vvp_net_fun_t`**: Base class for functors, which implement the behavior of network nodes by processing input values and generating output values
  
- **`vvp_net_fil_t`**: Base class for filters, which modify values as they pass through network nodes

Sources: [vvp/vvp_net.h:50-52](). [vvp/vvp_net.cc:192-269](). [vvp/vvp_net_sig.h:40-46]().

### Value Propagation

Values propagate through the network via the following sequence:

1. A node's functor receives a value (via `recv_vec4()` or similar methods)
2. The functor processes the value and may generate an output
3. The output passes through any filter attached to the node
4. The filtered value is sent to all connected nodes using `send_vec4()`
5. The process repeats for each connected node

Sources: [vvp/vvp_net.cc:589-641](). [vvp/vvp_net_sig.cc:47-108]().

## Instruction Set

The VVP runtime uses a rich instruction set to implement Verilog behavior. Each instruction (opcode) is implemented as a function that operates on a thread.

### Instruction Structure

Instructions are represented by the `vvp_code_s` structure, which contains:
- Function pointer to the opcode implementation
- Numeric parameters (`number`, `bit_idx`)
- Pointers to other code locations (`cptr`, `cptr2`)
- Pointer to a network node or other data (`net`)

Sources: [vvp/codes.h:27](). [vvp/compile.cc:55-77]().

### Instruction Categories

The VVP instruction set includes operations for:

1. **Arithmetic and Logic**
   - Addition (`%add`, `%addi`, `%add/wr`)
   - Multiplication (`%mul`, `%muli`, `%mul/wr`)
   - Logic operations (`%and`, `%or`, `%xor`, etc.)

2. **Memory Operations**
   - Load (`%load/vec4`, `%load/real`, etc.)
   - Store (`%store/vec4`, `%store/real`, etc.)
   - Array access (`%load/vec4a`, `%store/vec4a`)

3. **Control Flow**
   - Jump (`%jmp`)
   - Conditional jumps (`%jmp0`, `%jmp1`, etc.)
   - Function calls (`%callf/vec4`, `%callf/real`, etc.)

4. **Thread Operations**
   - Fork (`%fork`)
   - Join (`%join`)
   - End (`%end`)
   - Wait (`%wait`)

5. **Assignment**
   - Blocking (`%set/vec4`)
   - Non-blocking (`%assign/vec4`, `%assign/wr`, etc.)

6. **Event Handling**
   - Event control (`%evctl`, `%evctlc`, etc.)
   - Event triggering (`%event`)

Sources: [vvp/codes.h:34-314](). [vvp/compile.cc:87-321](). [vvp/vthread.cc:935-7394]().

### Instruction Execution Example

Here's an example of a simple instruction execution flow for the addition operation:

```mermaid
sequenceDiagram
    participant Thread as vthread_s
    participant Opcode as of_ADD()
    participant Stack as Stack Operations
    
    Thread->>Opcode: Call with thread and instruction
    Opcode->>Stack: pop_vec4() for right operand
    Stack-->>Opcode: Return right operand
    Opcode->>Stack: peek_vec4() for left operand
    Stack-->>Opcode: Return reference to left operand
    Opcode->>Stack: Modify left operand (l.add(r))
    Opcode-->>Thread: Return true to continue
```

Sources: [vvp/vthread.cc:1032-1043]().

## Context and Scope Management

VVP handles hierarchical scopes and automatic variables through a context mechanism.

### Context Structure

A context (`vvp_context_t`) is essentially an array of pointers to instance-specific data for automatic variables within a scope. The structure includes:
- Pointers to automatic variables
- Links to other contexts (for nesting and stacking)

Sources: [vvp/vvp_net.h:60-105](). [vvp/vthread.cc:624-645]().

### Context Operations

The main operations on contexts include:
- **Allocation**: Creating a new context when entering a scope
- **Stacking**: Maintaining a stack of contexts for nested scope access
- **Freeing**: Releasing a context when a scope is exited

```mermaid
flowchart TD
    A["Enter Scope"] --> B["vthread_alloc_context()"]
    B --> C["Set as Current Context"]
    C --> D["Execute in Scope"]
    D --> E["Exit Scope"]
    E --> F["vthread_free_context()"]
    
    G["Parent Context"] -.-> B
    B -.-> G
```

Sources: [vvp/vthread.cc:624-670](). [vvp/vvp_net.h:66-105]().

## Scheduler and Event Handling

The VVP runtime uses an event-driven scheduler to manage thread execution and timing.

### Scheduler Operation

The scheduler maintains event queues for:
- Immediate events (current simulation time)
- Future events (scheduled at specific times)
- Non-blocking assignments
- Thread resumption

Threads are scheduled in response to:
- Time advancement
- Signal value changes
- Event triggers
- Thread synchronization (forks and joins)

Sources: [vvp/schedule.cc](). [vvp/vthread.cc:904-912]().

### Event Types

Events in the VVP runtime include:
- **Edge-triggered events**: Generated when signals change values
- **Named events**: Explicit events that can be triggered in the design
- **Delay events**: Generated after a specified time delay
- **Thread events**: Related to thread scheduling and synchronization

Events cause threads to be scheduled for execution, propagating activity through the simulation.

Sources: [vvp/event.h](). [vvp/vthread.cc:904-912]().

## Summary

The VVP Runtime Engine is a sophisticated virtual machine designed to efficiently execute compiled Verilog designs. Its thread-based architecture, event-driven scheduling, and network-oriented value propagation provide a versatile platform for hardware simulation.

Key aspects of the runtime include:
- Thread-based execution model for simulating concurrent processes
- Rich instruction set tailored for hardware description semantics
- Network architecture for modeling signal connections
- Event-driven scheduling for accurate timing simulation
- Context mechanism for hierarchical scope management

This architecture enables the efficient simulation of complex digital designs while maintaining the semantic richness of the Verilog language.

Sources: [vvp/vthread.cc](). [vvp/vvp_net.cc](). [vvp/compile.cc](). [vvp/codes.h]().

---

# Page: VPI Interface

# VPI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vvp/array.cc](vvp/array.cc)
- [vvp/array.h](vvp/array.h)
- [vvp/event.cc](vvp/event.cc)
- [vvp/event.h](vvp/event.h)
- [vvp/vpi_callback.cc](vvp/vpi_callback.cc)
- [vvp/vpi_const.cc](vvp/vpi_const.cc)
- [vvp/vpi_event.cc](vvp/vpi_event.cc)
- [vvp/vpi_priv.cc](vvp/vpi_priv.cc)
- [vvp/vpi_priv.h](vvp/vpi_priv.h)
- [vvp/vpi_real.cc](vvp/vpi_real.cc)
- [vvp/vpi_scope.cc](vvp/vpi_scope.cc)
- [vvp/vpi_signal.cc](vvp/vpi_signal.cc)
- [vvp/vpi_tasks.cc](vvp/vpi_tasks.cc)
- [vvp/vpi_time.cc](vvp/vpi_time.cc)
- [vvp/vpi_vthr_vector.cc](vvp/vpi_vthr_vector.cc)
- [vvp/words.cc](vvp/words.cc)

</details>



This page explains the Verilog Procedural Interface (VPI) implementation in Icarus Verilog. The VPI provides a standard API for accessing and manipulating simulation objects, registering callbacks for simulation events, and extending the simulator with user-defined system tasks and functions. For information about specific built-in VPI system tasks and functions, see [VPI System Tasks](#3.3).

## Overview

The VPI Interface in Icarus Verilog provides a bridge between the simulation engine and external code, allowing access to objects within the simulation and control over simulation execution. This implementation follows the IEEE 1364 standard for VPI.

```mermaid
flowchart TD
    EAPI["External Application /\nVPI Module"] -- "vpi_*() calls" --> VPI["VPI Interface"]
    VPI --> Sim["VVP Simulation Engine"]
    
    Sim -- "Callbacks" --> VPI
    VPI -- "Callbacks / Results" --> EAPI
    
    subgraph "VPI Interface Components"
        Handles["VPI Handles"]
        Values["Value Access"]
        Callbacks["Callback System"]
        SysTf["System Tasks/Functions"]
        Time["Time Management"]
    end
```

Sources: [vvp/vpi_priv.h:46-51](). [vvp/vpi_priv.cc:40-41]()

## Core VPI Handle System

The VPI interface is structured around handles that reference simulation objects. All VPI handles derive from the `__vpiHandle` base class, which defines the interface for accessing properties and values of simulation objects.

```mermaid
classDiagram
    class __vpiHandle {
        <<abstract>>
        +get_type_code()
        +vpi_get(code)
        +vpi_get_str(code)
        +vpi_get_value(val)
        +vpi_put_value(val, flags)
        +vpi_handle(code)
        +vpi_iterate(code)
        +free_object_fun()
    }
    
    __vpiHandle <|-- __vpiSignal
    __vpiHandle <|-- __vpiRealVar
    __vpiHandle <|-- __vpiScope
    __vpiHandle <|-- __vpiCallback
    __vpiHandle <|-- __vpiNamedEvent
    __vpiHandle <|-- __vpiUserSystf
    __vpiHandle <|-- __vpiSysTaskCall
    
    class __vpiSignal {
        +msb, lsb
        +node
        +signed_flag
    }
    
    class __vpiScope {
        +name_
        +tname_
        +is_automatic_
        +time_units
        +time_precision
    }
    
    class __vpiCallback {
        +next
        +cb_data
    }
    
    class __vpiNamedEvent {
        +name_
        +scope_
        +callbacks_
        +funct
    }
    
    class __vpiUserSystf {
        +info
        +is_user_defn
    }
    
    class __vpiSysTaskCall {
        +scope
        +defn
        +nargs
        +args
    }
```

Sources: [vvp/vpi_priv.h:119-143](), [vvp/vpi_priv.cc:64-92]()

Each handle type implements the methods needed to access its properties and values:

1. `get_type_code()`: Returns the VPI type code for the object
2. `vpi_get()`: Retrieves integer properties
3. `vpi_get_str()`: Retrieves string properties
4. `vpi_get_value()`: Gets the value of the object
5. `vpi_put_value()`: Sets the value of the object
6. `vpi_handle()`: Gets related handles
7. `vpi_iterate()`: Iterates over related objects

Sources: [vvp/vpi_priv.h:126-142](), [vvp/vpi_priv.cc:67-92]()

## VPI Access Mode

The VPI interface operates in different modes depending on the context of the call:

```mermaid
flowchart LR
    subgraph "VPI Mode States"
        direction TB
        NONE["VPI_MODE_NONE"]
        REGISTER["VPI_MODE_REGISTER"]
        COMPILE["VPI_MODE_COMPILETF"]
        CALL["VPI_MODE_CALLTF"]
        RWSYNC["VPI_MODE_RWSYNC"]
        ROSYNC["VPI_MODE_ROSYNC"]
    end
    
    EXEC["System Task/Func\nExecution"] --> CALL
    REG["Module Registration"] --> REGISTER
    COMP["Compilation\nChecking"] --> COMPILE
    SCH["Scheduler\nSync Points"] --> RWSYNC
    SCH --> ROSYNC
    
    CALL --> NONE
    REGISTER --> NONE
    COMPILE --> NONE
    RWSYNC --> NONE
    ROSYNC --> NONE
```

The current mode is stored in `vpi_mode_flag` and controls what operations are allowed.

Sources: [vvp/vpi_priv.h:99-112](), [vvp/vpi_priv.cc:40]()

## Handle Types and Usage

### Signal Handles

Signal handles (`__vpiSignal`) represent nets, registers, and other variables in the design. They provide access to the underlying value and properties.

Key operations:
- Getting/setting values through `vpi_get_value()` and `vpi_put_value()`
- Accessing properties like size, type, and direction
- Accessing bit selects and part selects

Sources: [vvp/vpi_signal.cc:543-608](), [vvp/vpi_priv.h:353-396]()

### Real Variables

Real variables (`__vpiRealVar`) represent real-valued variables in the design. They provide access to the value and properties specific to real values.

Sources: [vvp/vpi_real.cc:33-79](), [vvp/vpi_priv.h:663-687]()

### Scopes

Scope handles (`__vpiScope`) represent modules, tasks, functions, and other scopes in the design. They provide access to objects contained within the scope.

Sources: [vvp/vpi_scope.cc:179-254](), [vvp/vpi_priv.h:255-307]()

### Named Events

Named event handles (`__vpiNamedEvent`) represent event objects in the design. They allow triggering events and registering callbacks.

Sources: [vvp/vpi_event.cc:28-98](), [vvp/vpi_priv.h:618-647]()

### System Tasks and Functions

System task/function handles represent built-in and user-defined system tasks and functions. These handles come in two forms:
- `__vpiUserSystf`: Represents the definition of a system task/function
- `__vpiSysTaskCall`: Represents a specific instance or call to a system task/function

Sources: [vvp/vpi_tasks.cc:41-160](), [vvp/vpi_priv.h:909-946]()

## Value Access and Representation

The VPI interface provides mechanisms to read and write values to simulation objects. Values are represented in different formats depending on the type of object and the requested format.

### Value Formats

VPI supports several value formats, including:
- Binary (vpiBinStrVal)
- Octal (vpiOctStrVal)
- Decimal (vpiDecStrVal)
- Hexadecimal (vpiHexStrVal)
- Integer (vpiIntVal)
- Real (vpiRealVal)
- String (vpiStringVal)
- Vector (vpiVectorVal)
- Strength (vpiStrengthVal)

Sources: [vvp/vpi_signal.cc:158-491](), [vvp/vpi_priv.cc:687-821]()

### Getting Values

When getting a value from a simulation object, the `vpi_get_value()` function is called, which eventually delegates to the object's `vpi_get_value()` method. This method fills in the value structure according to the requested format.

```mermaid
sequenceDiagram
    participant App as "VPI Application"
    participant API as "VPI API"
    participant Obj as "VPI Handle Object"
    participant Sim as "Simulation State"
    
    App->>API: vpi_get_value(handle, &value)
    API->>Obj: handle->vpi_get_value(&value)
    Obj->>Sim: Fetch current value
    Sim-->>Obj: Raw simulation value
    Obj->>Obj: Format value according to value.format
    Obj-->>API: Formatted value
    API-->>App: Value in requested format
```

Sources: [vvp/vpi_signal.cc:840-910](), [vvp/vpi_priv.cc:687-821]()

### Setting Values

When setting a value, the `vpi_put_value()` function is called, which delegates to the object's `vpi_put_value()` method. This method converts the provided value to the internal format and updates the simulation state.

```mermaid
sequenceDiagram
    participant App as "VPI Application"
    participant API as "VPI API"
    participant Obj as "VPI Handle Object"
    participant Sim as "Simulation State"
    
    App->>API: vpi_put_value(handle, &value, flags)
    API->>Obj: handle->vpi_put_value(&value, flags)
    Obj->>Obj: Convert value to internal format
    Obj->>Sim: Update simulation state
    Sim-->>Obj: Confirmation
    Obj-->>API: Return handle
    API-->>App: Return value handle
```

Sources: [vvp/vpi_signal.cc:919-987](), [vvp/vpi_priv.cc:874-934]()

## Callback System

The VPI callback system allows registering functions to be called when specific events occur during simulation. Callbacks are represented by the `__vpiCallback` class.

### Types of Callbacks

VPI supports several types of callbacks, including:
- Value change callbacks (when a signal changes value)
- Time callbacks (at specific simulation times)
- Simulation phase callbacks (start/end of simulation, etc.)

Sources: [vvp/vpi_callback.cc:197-403](), [vvp/vpi_priv.h:189-217]()

### Value Change Callbacks

Value change callbacks are triggered when a signal's value changes:

```mermaid
flowchart TD
    App["VPI Application"] -- "vpi_register_cb" --> Create["Create Callback\nObject"]
    Create --> Attach["Attach to Signal"]
    Attach --> Wait["Wait for\nValue Change"]
    Wait --> Execute["Execute\nCallback Function"]
    Execute --> App
    
    Signal["Signal Object"] -- "Value Change" --> Wait
```

Sources: [vvp/vpi_callback.cc:316-396](), [vvp/vpi_priv.h:194-217]()

### Time-Based Callbacks

Time-based callbacks are scheduled to execute at specific simulation times:

```mermaid
flowchart TD
    App["VPI Application"] -- "vpi_register_cb" --> Create["Create Callback\nObject"]
    Create --> Schedule["Schedule at\nSpecified Time"]
    Schedule --> Wait["Wait for\nTime to Arrive"]
    Wait --> Execute["Execute\nCallback Function"]
    Execute --> App
    
    Scheduler["Simulation\nScheduler"] -- "Time Advance" --> Wait
```

Sources: [vvp/vpi_callback.cc:470-541](), [vvp/vpi_callback.cc:398-427]()

## System Tasks and Functions

VPI allows defining and invoking system tasks and functions that extend the simulator's capabilities.

### Built-in System Tasks/Functions

Icarus Verilog includes many built-in system tasks and functions, such as:
- Display tasks (`$display`, `$write`, etc.)
- File I/O tasks (`$fopen`, `$fclose`, etc.)
- Simulation control tasks (`$finish`, `$stop`, etc.)
- Value access functions (`$time`, `$realtime`, etc.)

Sources: [vvp/vpi_tasks.cc:727-790]()

### User-Defined System Tasks/Functions

VPI allows registering user-defined system tasks and functions through loaded modules:

```mermaid
flowchart TD
    VPIModule["VPI Module"] -- "vpi_register_systf" --> Register["Register System\nTask/Function"]
    Register --> Store["Store in\nRegistry"]
    
    Parser["Verilog Parser"] -- "Encounters\nsystf call" --> Lookup["Look up in\nRegistry"]
    Lookup --> Create["Create Call\nHandle"]
    Create --> Compile["Call compiletf\nFunction"]
    
    Simulation["Simulation\nExecution"] -- "Encounters\nsystf call" --> CallTF["Call calltf\nFunction"]
```

Sources: [vvp/vpi_tasks.cc:636-757](), [vvp/vpi_priv.h:909-946]()

## Time Management

VPI provides access to simulation time and manages time-related operations.

### Time Representation

Simulation time is represented internally as a 64-bit integer (`vvp_time64_t`). The VPI interface provides access to this time through various functions and formats.

Sources: [vvp/vpi_time.cc:42-97](), [vvp/vpi_priv.cc:585-602]()

### Time Precision and Scaling

Different modules and scopes can have different time units and precisions. The VPI interface provides functions to convert between these time scales.

```mermaid
flowchart LR
    SimTime["Simulation Time\n(base precision)"] -- "Scale up" --> ModuleTime["Module Time\n(module precision)"]
    ModuleTime -- "Scale down" --> SimTime
    
    SimTime -- "vpip_time_to_scaled_real" --> RealTime["Real Time\n(scaled floating point)"]
    RealTime -- "vpip_scaled_real_to_time64" --> SimTime
```

Sources: [vvp/vpi_time.cc:56-95](), [vvp/vpi_priv.cc:545-577]()

## Integration with VVP Runtime

The VPI interface integrates with the VVP runtime system to provide access to simulation objects and control over simulation execution.

### Net and Signal Integration

VPI signal handles (`__vpiSignal`) are connected to VVP nets and functors through the `node` member. This allows reading and writing values to the simulation.

Sources: [vvp/vpi_signal.cc:919-987](), [vvp/vpi_priv.h:381-387]()

### Event and Callback Integration

VPI callbacks are integrated with the VVP scheduler to be executed at appropriate times. Value change callbacks are connected to the signal's filter to detect changes.

Sources: [vvp/vpi_callback.cc:470-541](), [vvp/vpi_event.cc:113-137]()

### Module Loading

VPI modules are loaded dynamically and given the opportunity to register system tasks/functions and other extensions.

Sources: [vvp/vpi_tasks.cc:636-697](), [vvp/vpi_priv.h:1025-1029]()

## Summary

The VPI Interface in Icarus Verilog provides a standard-compliant implementation of the Verilog Procedural Interface, allowing external applications to access and control the simulation. It is implemented as a hierarchy of handle types that represent various simulation objects, with methods for accessing their properties and values. The callback system allows registering functions to be called in response to simulation events, and the system task/function mechanism allows extending the simulator with new functionality.

---

# Page: VPI System Tasks

# VPI System Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vpi/sys_display.c](vpi/sys_display.c)
- [vpi/sys_fileio.c](vpi/sys_fileio.c)
- [vpi/sys_fst.c](vpi/sys_fst.c)
- [vpi/sys_lxt.c](vpi/sys_lxt.c)
- [vpi/sys_lxt2.c](vpi/sys_lxt2.c)
- [vpi/sys_priv.c](vpi/sys_priv.c)
- [vpi/sys_priv.h](vpi/sys_priv.h)
- [vpi/sys_readmem.c](vpi/sys_readmem.c)
- [vpi/sys_scanf.c](vpi/sys_scanf.c)
- [vpi/sys_time.c](vpi/sys_time.c)
- [vpi/sys_vcd.c](vpi/sys_vcd.c)
- [vpi/sys_vcdoff.c](vpi/sys_vcdoff.c)
- [vpi/vams_simparam.c](vpi/vams_simparam.c)
- [vpi/vcd_priv.c](vpi/vcd_priv.c)
- [vpi/vcd_priv.h](vpi/vcd_priv.h)
- [vpi/vcd_priv2.cc](vpi/vcd_priv2.cc)

</details>



This page documents the built-in system tasks and functions (VPI System Tasks) available in Icarus Verilog during simulation. These capabilities allow Verilog code to interact with the host environment, perform I/O operations, control simulation behavior, and display information.

For information about how VPI is implemented internally, see [VPI Interface](#3.2).

## Architecture Overview

VPI System Tasks in Icarus Verilog are implemented through a standard registration and callback mechanism. When a VPI system task is called in Verilog code, the simulator locates the registered implementation and executes the appropriate C function.

```mermaid
flowchart TD
    A["Verilog Source Code<br>($display, $fopen, etc)"] --> B["Parser"]
    B --> C["Elaboration"]
    C --> D["VVP Runtime"]
    
    E["VPI System Tasks<br>Registration"] --> F["VPI System<br>Task Table"]
    F --> D
    
    D --> G["System Task Execution"]
    
    G --> H1["Display<br>(sys_display.c)"]
    G --> H2["File I/O<br>(sys_fileio.c)"]
    G --> H3["VCD Dump<br>(sys_vcd.c)"]
    G --> H4["Time<br>(sys_time.c)"]
    G --> H5["Memory<br>(sys_readmem.c)"]
    G --> H6["Other<br>System Tasks"]
```

Sources: [vpi/sys_display.c:1-25](). [vpi/sys_vcd.c:19-54](). [vpi/sys_fileio.c:19-33](). [vpi/sys_time.c:18-26]().

## System Task Registration Process

Each VPI system task is registered with the VPI system using a common pattern that defines its name, type, behavior, and argument handling.

```mermaid
flowchart LR
    A["Registration<br>Function"] --> B["vpi_register_systf"]
    
    B --> C["tf_data structure"]
    
    C --> D1["type (vpiSysTask/vpiSysFunc)"]
    C --> D2["tfname ($display, $fopen, etc.)"]
    C --> D3["calltf (implementation function)"]
    C --> D4["compiletf (argument validation)"]
    C --> D5["sizetf (return size)"]
    
    B --> E["Return VPI Handle"]
    E --> F["Make System Defined<br>vpip_make_systf_system_defined()"]
```

Sources: [vpi/sys_vcd.c:886-966](). [vpi/sys_fileio.c:468-531](). [vpi/sys_display.c:2284-2322]().

## Display and Formatting System Tasks

Icarus Verilog implements a comprehensive set of display and formatting system tasks for printing values, creating strings, and monitoring value changes.

### Supported Display System Tasks

| System Task | Description |
|-------------|-------------|
| `$display`, `$displayb`, `$displayo`, `$displayh` | Print formatted text with newline |
| `$write`, `$writeb`, `$writeo`, `$writeh` | Print formatted text without newline |
| `$strobe`, `$strobeb`, `$strobeo`, `$strobeh` | Print at end of time step with newline |
| `$monitor`, `$monitorb`, `$monitoro`, `$monitorh` | Print when monitored variables change |
| `$sformat`, `$sformatf` | Format into a string variable |
| `$fdisplay`, `$fwrite`, `$fstrobe` | File-based display functions |

Sources: [vpi/sys_display.c:2284-2322]().

### Format Specifiers

Display tasks support various format specifiers to control how values are printed:

| Specifier | Description |
|-----------|-------------|
| `%b` | Binary format |
| `%d` | Decimal format |
| `%h` or `%x` | Hexadecimal format |
| `%o` | Octal format |
| `%c` | Character format |
| `%s` | String format |
| `%e`, `%f`, `%g` | Real number formats |
| `%t` | Time format (uses current timescale) |
| `%m` | Hierarchical module name |
| `%v` | Net signal strength |
| `%z` | Packed 4-state value |

Sources: [vpi/sys_display.c:313-883]().

## File I/O System Tasks

Icarus Verilog provides system tasks for file operations, allowing Verilog code to read from and write to files.

### File Handling System Tasks

| System Task | Description |
|-------------|-------------|
| `$fopen` | Open a file and return a file descriptor |
| `$fopenr`, `$fopenw`, `$fopena` | Open a file for reading, writing, or appending |
| `$fclose` | Close an open file |
| `$fflush` | Flush file buffers |
| `$fdisplay`, `$fwrite`, `$fstrobe` | Write formatted text to a file |
| `$fgetc` | Read a character from a file |
| `$fgets` | Read a line from a file |
| `$fscanf` | Read formatted data from a file |
| `$fread` | Read binary data from a file |
| `$fseek` | Set file position |
| `$ftell` | Get current file position |
| `$rewind` | Rewind file to beginning |
| `$ungetc` | Push a character back to input stream |

Sources: [vpi/sys_fileio.c:33-125](). [vpi/sys_fileio.c:210-254](). [vpi/sys_fileio.c:284-468](). [vpi/sys_fileio.c:469-631]().

## Value Change Dump System Tasks

Icarus Verilog supports multiple waveform dump formats via system tasks. These allow simulation waveforms to be saved for later viewing.

### VCD (Value Change Dump) System Tasks

| System Task | Description |
|-------------|-------------|
| `$dumpfile` | Specify the VCD output file |
| `$dumpvars` | Specify which variables to dump |
| `$dumpall` | Dump values of all variables |
| `$dumpon` | Enable dumping |
| `$dumpoff` | Disable dumping |
| `$dumpflush` | Flush the dump file |
| `$dumplimit` | Set the file size limit |

Sources: [vpi/sys_vcd.c:319-347](). [vpi/sys_vcd.c:784-883]().

### Other Dump Formats

Icarus Verilog also supports other dump formats with similar system tasks:

- LXT format: `$lxtdumpfile`, `$lxtdumpvars`, etc.
- LXT2 format: `$lxt2dumpfile`, `$lxt2dumpvars`, etc. 
- FST format: `$fstdumpfile`, `$fstdumpvars`, etc.

Sources: [vpi/sys_lxt.c:319-347](). [vpi/sys_lxt2.c:384-413](). [vpi/sys_fst.c:260-286]().

## Time-Related System Tasks

Icarus Verilog includes system tasks and functions for accessing and formatting simulation time.

### Time System Tasks

| System Task | Description |
|-------------|-------------|
| `$time` | Returns simulation time as a 64-bit integer |
| `$stime` | Returns simulation time as a 32-bit integer |
| `$realtime` | Returns simulation time as a real number |
| `$timeformat` | Sets time unit, precision, suffix and width for %t format |
| `$simtime` | Returns simulation time in simulator precision |

Sources: [vpi/sys_time.c:25-108](). [vpi/sys_time.c:110-222]().

## Memory Access System Tasks

These system tasks provide facilities for reading from and writing to memories from external files.

### Memory System Tasks

| System Task | Description |
|-------------|-------------|
| `$readmemb` | Read binary data into memory |
| `$readmemh` | Read hex data into memory |
| `$writememb` | Write memory contents as binary to a file |
| `$writememh` | Write memory contents as hex to a file |

Sources: [vpi/sys_readmem.c:197-270](). [vpi/sys_readmem.c:272-450](). [vpi/sys_readmem.c:691-892]().

## Scanning and Parsing System Tasks

Icarus Verilog implements system tasks for parsing formatted input from strings and files.

### Scanning System Tasks

| System Task | Description |
|-------------|-------------|
| `$sscanf` | Scan a string for formatted input |
| `$fscanf` | Scan a file for formatted input |

Sources: [vpi/sys_scanf.c:1600-1790](). [vpi/sys_scanf.c:1791-1880]().

## Implementation Details

VPI system tasks are implemented through a combination of compile-time validation and runtime execution functions:

```mermaid
flowchart TD
    A["Verilog Code<br>$display(\"Value=%d\", a);"] --> B["Compile Time<br>Call compiletf()"]
    B --> C["Runtime<br>Call calltf()"]
    
    C --> D["Process Format String"]
    D --> E["Process Arguments"]
    E --> F["Emit Results"]
    
    G["VPI Callbacks"] --> H["Value Changes"]
    H --> I["Monitored Variables"]
    I --> C
```

Sources: [vpi/sys_display.c:946-1063](). [vpi/sys_vcd.c:167-219](). [vpi/sys_priv.c:106-133]().

### Task Registration Structure

Each system task is registered using a common structure:

```
s_vpi_systf_data tf_data;
tf_data.type      = vpiSysTask;  // or vpiSysFunc
tf_data.tfname    = "$display";  // Name in Verilog code
tf_data.calltf    = sys_display_calltf;
tf_data.compiletf = sys_display_compiletf;
tf_data.sizetf    = 0;  // Only for functions
tf_data.user_data = "$display";
vpiHandle res = vpi_register_systf(&tf_data);
vpip_make_systf_system_defined(res);
```

Sources: [vpi/sys_display.c:2284-2322](). [vpi/sys_vcd.c:903-964]().

### Error Handling

System tasks use standardized error reporting through `vpi_printf()` and can terminate simulation with `vpi_control(vpiFinish, 1)` when encountering fatal errors.

### Argument Processing

Most system tasks follow a common pattern for retrieving and validating arguments:

1. Get the system task call handle with `vpi_handle(vpiSysTfCall, 0)`
2. Get an iterator for the arguments with `vpi_iterate(vpiArgument, callh)`
3. Scan through arguments with `vpi_scan(argv)`
4. Get argument values with `vpi_get_value(arg, &value)`

Sources: [vpi/sys_display.c:946-1063](). [vpi/sys_fileio.c:76-176]().

## Usage Examples

Here are some common usage examples of VPI system tasks:

### Display and Monitoring
```verilog
// Basic display
$display("Value of a = %h, b = %b", a, b);

// Monitoring changes
$monitor($time, " a = %h, b = %b", a, b);

// Creating a string
$sformat(str, "Value at %t: %h", $time, value);
```

### File Operations
```verilog
// Open a file for writing
fd = $fopen("output.txt", "w");

// Write to the file
$fdisplay(fd, "Simulation results at time %t", $time);

// Close the file
$fclose(fd);
```

### VCD Dumping
```verilog
// Start a VCD dump
$dumpfile("dump.vcd");
$dumpvars(0, top_module);  // Dump all variables

// Control dumping
$dumpon;  // Enable dumping
$dumpoff; // Disable dumping
```

### Reading Memory
```verilog
// Read hex data into memory
$readmemh("memory.hex", memory);

// Read binary data with address range
$readmemb("memory.bin", memory, 100, 200);
```

## Summary

Icarus Verilog implements a comprehensive set of VPI system tasks that provide essential functionality for simulation, debugging, and interacting with the host environment. These tasks follow a consistent implementation pattern and are registered with the VPI system at startup.

The most commonly used categories include display tasks, file I/O, value change dumping, time functions, and memory access tasks. Each category follows similar patterns but with specialized behaviors for their specific purposes.

---

# Page: Target-Specific Code Generators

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

# Page: VVP Code Generator

# VVP Code Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tgt-vvp/draw_vpi.c](tgt-vvp/draw_vpi.c)
- [tgt-vvp/eval_expr.c](tgt-vvp/eval_expr.c)
- [tgt-vvp/eval_real.c](tgt-vvp/eval_real.c)
- [tgt-vvp/eval_vec4.c](tgt-vvp/eval_vec4.c)
- [tgt-vvp/stmt_assign.c](tgt-vvp/stmt_assign.c)
- [tgt-vvp/vvp_priv.h](tgt-vvp/vvp_priv.h)
- [tgt-vvp/vvp_process.c](tgt-vvp/vvp_process.c)
- [vvp/arith.cc](vvp/arith.cc)
- [vvp/arith.h](vvp/arith.h)
- [vvp/codes.h](vvp/codes.h)
- [vvp/compile.cc](vvp/compile.cc)
- [vvp/compile.h](vvp/compile.h)
- [vvp/lexor.lex](vvp/lexor.lex)
- [vvp/parse.y](vvp/parse.y)
- [vvp/vthread.cc](vvp/vthread.cc)
- [vvp/vvp_net.cc](vvp/vvp_net.cc)
- [vvp/vvp_net.h](vvp/vvp_net.h)
- [vvp/vvp_net_sig.cc](vvp/vvp_net_sig.cc)
- [vvp/vvp_net_sig.h](vvp/vvp_net_sig.h)

</details>



The VVP Code Generator is a critical backend component of the Icarus Verilog compiler that transforms the elaborated netlist representation into VVP assembly code. This assembly code serves as the executable format for the VVP runtime, which is the simulation engine of Icarus Verilog. This document explains the architecture, instruction generation process, and key components of the VVP code generation system.

For information about the VVP runtime execution environment, see [VVP Runtime Engine](#3.1).

## Overall Architecture

The VVP Code Generator is implemented primarily in the `tgt-vvp` directory, which contains the target-specific code generation logic. It works as the final stage in the compilation pipeline, taking the fully elaborated netlist and producing VVP assembly instructions that can be executed by the VVP interpreter.

```mermaid
flowchart TB
    subgraph "VVP Code Generator"
        direction TB
        eval["Expression Evaluation<br>eval_expr.c, eval_vec4.c, eval_real.c"]
        statements["Statement Processing<br>stmt_assign.c, vvp_process.c"]
        draw["Code Emission<br>draw_vpi.c"]
        opcode["Opcode Management<br>compile.cc"]
        
        eval --> statements
        statements --> draw
        opcode -.-> draw
    end
    
    netlist["Elaborated Netlist"] --> eval
    draw --> vvpcode["VVP Assembly Code"]
    vvpcode --> runtime["VVP Runtime<br>vthread.cc, vvp_net.cc"]
```

Sources: [tgt-vvp/eval_expr.c:19-28](), [tgt-vvp/eval_vec4.c:20-29](), [tgt-vvp/eval_real.c:20-29](), [tgt-vvp/stmt_assign.c:20-25](), [tgt-vvp/vvp_process.c:20-25](), [tgt-vvp/draw_vpi.c:20-25](), [vvp/compile.cc:20-46]()

## VVP Instruction Set

The VVP instruction set is a stack-based virtual machine language designed specifically for efficient simulation of Verilog designs. Instructions operate on several key data types:

1. 4-value vectors (`vec4`) - representing Verilog's four-state logic (`0`, `1`, `X`, `Z`)
2. Real values (`real`) - representing Verilog real numbers
3. Strings (`str`) - representing Verilog strings
4. Objects (`obj`) - representing more complex data types

### Instruction Format

A typical VVP instruction follows this format:
```
%opcode [operand1], [operand2], [operand3];
```

For example:
```
%add;              # Add two values from the stack
%load/vec4 v12_0;  # Load vector from signal v12_0
%assign/vec4 v14_0, 0;  # Assign with 0 delay
```

The instruction set is defined in the opcode table in `compile.cc`:

```mermaid
classDiagram
    class opcode_table_s {
        +const char* mnemonic
        +vvp_code_fun opcode
        +unsigned argc
        +enum operand_e argt[OPERAND_MAX]
    }
    
    class operand_e {
        <<enumeration>>
        OA_NONE
        OA_NUMBER
        OA_ARR_PTR
        OA_BIT1
        OA_BIT2
        OA_CODE_PTR
        OA_CODE_PTR2
        OA_FUNC_PTR
        OA_FUNC_PTR2
        OA_VPI_PTR
        OA_STRING
    }
    
    opcode_table_s --> operand_e : uses
```

Sources: [vvp/compile.cc:55-77](), [vvp/compile.cc:87-322]()

## Core Components

### 1. Expression Evaluation

Expression evaluation is a fundamental part of the code generator. It transforms Verilog expressions into sequences of VVP instructions that, when executed, produce the correct result.

```mermaid
flowchart TD
    expr["Verilog Expression"]
    vecE["Vector Expression<br>eval_vec4.c"]
    realE["Real Expression<br>eval_real.c"]
    bitE["Bit Expression<br>eval_expr.c"]
    vecI["Vector Instructions"]
    realI["Real Instructions"]
    bitI["Bit Instructions"]
    
    expr --> type{Expression Type}
    type -->|Vector| vecE
    type -->|Real| realE
    type -->|Bit| bitE
    vecE --> vecI
    realE --> realI
    bitE --> bitI
```

The expression evaluation functions handle different types of expressions:

- `draw_eval_vec4`: Vector (multi-bit) expressions
- `draw_eval_real`: Real (floating-point) expressions
- `draw_eval_expr_into_integer`: Evaluates expressions and puts the result in an index register

Sources: [tgt-vvp/eval_vec4.c:30-40](), [tgt-vvp/eval_real.c:54-56](), [tgt-vvp/eval_expr.c:199-209]()

### 2. Statement Processing

Statement processing handles various Verilog statements, including assignments, conditional statements, loops, and procedural blocks. The `vvp_process.c` and `stmt_assign.c` files implement this functionality.

Blocking assignments are handled by `show_stmt_assign` while non-blocking assignments use `show_stmt_assign_nb`. Different code generation strategies are used depending on the complexity of the assignment:

```mermaid
flowchart TD
    assign["Assignment Statement"]
    simple["Simple Signal Assignment"]
    part["Part Select Assignment"]
    array["Array Word Assignment"]
    
    assign --> type{Assignment Type}
    type -->|Simple| simple
    type -->|Part Select| part
    type -->|Array Word| array
    
    simple --> vec4["assign/vec4"]
    part --> vec4_off["assign/vec4/off"]
    array --> vec4_a["assign/vec4/a"]
```

For example, a non-blocking assignment to a simple signal generates code like:
```
%load/vec4 v0x7f_0;  # Load source value
%assign/vec4 v0x8a_0, 10;  # Assign with 10 time unit delay
```

Sources: [tgt-vvp/stmt_assign.c:216-219](), [tgt-vvp/stmt_assign.c:470-579](), [tgt-vvp/vvp_process.c:216-219]()

### 3. Process Implementation

Processes such as `always` and `initial` blocks are implemented using thread objects in VVP. The `vvp_process.c` file handles the conversion of these blocks into VVP code:

```mermaid
classDiagram
    class vvp_code_s {
        +vvp_code_fun opcode
        +unsigned number
        +unsigned bit_idx[4]
        +vvp_net_t* net
        +vvp_code_t cptr
        +vvp_code_t cptr2
        +vpiHandle vpi
        +array_t array
        +const char* text
        +vvp_scope_t scope
    }
    
    class vthread_s {
        +vvp_code_t pc
        +vvp_bit4_t flags[FLAGS_COUNT]
        +words[WORDS_COUNT]
        +stack_vec4_
        +stack_real_
        +stack_str_
        +set<struct vthread_s*> children
        +boolean i_am_joining
        +boolean i_have_ended
    }
    
    vthread_s --> vvp_code_s : executes
```

Sources: [vvp/vthread.cc:91-314](), [tgt-vvp/vvp_process.c:26-36]()

## Code Generation Strategy

The VVP Code Generator uses a stack-based approach for evaluating expressions and implementing control structures. Values are pushed onto stacks (separate stacks for vec4, real, string, and object types), manipulated, and then popped when needed.

For example, to evaluate the expression `a + b`:

1. Push the value of `a` onto the stack
2. Push the value of `b` onto the stack
3. Execute the `%add` instruction, which pops both values, adds them, and pushes the result

Control structures like `if-else` statements, loops, and case statements are implemented using conditional jumps:

```mermaid
flowchart TD
    eval["Evaluate Condition"]
    test{Test Result}
    true["True Branch Code"]
    false["False Branch Code"]
    continue["Continue Execution"]
    
    eval --> test
    test -->|"1"| true
    test -->|"0"| false
    true --> continue
    false --> continue
```

In VVP, this might be implemented as:
```
%<evaluate condition>;  # Pushes 0 or 1 onto flag bit
%jmp/0 t_false, 4;      # Jump to t_false if bit 4 is 0
<true branch code>;
%jmp t_end;             # Jump to end after true branch
t_false ;               # Label for false branch
<false branch code>;
t_end ;                 # End of if-else
```

Sources: [tgt-vvp/vvp_process.c:626-641](), [vvp/compile.cc:194-198]()

## Integration with Runtime System

The generated VVP code is designed to be executed by the VVP runtime system, which consists of a virtual processor (`vthread.cc`) and a network of functors (`vvp_net.cc`).

Each instruction in the VVP code corresponds to a function in the runtime, as defined in the `opcode_table` in `compile.cc`. For example, the `%add` instruction corresponds to the `of_ADD` function in `vthread.cc`.

```mermaid
flowchart TB
    subgraph "VVP Code Generation"
        code["VVP Code<br>%add;<br>%assign/vec4 v1_0, 10;"]
    end
    
    subgraph "VVP Runtime"
        thread["Thread Execution<br>vthread_run()"]
        funcs["Instruction Handlers<br>of_ADD()<br>of_ASSIGN_VEC4()"]
        schedule["Scheduler<br>schedule_assign_vector()"]
    end
    
    code --> thread
    thread --> funcs
    funcs --> schedule
```

The operation functions are defined in `vthread.cc` and are called by the runtime when executing VVP code. These functions manipulate the thread state (stacks, flags, etc.) and interact with the functor network when necessary.

Sources: [vvp/vthread.cc:860-886](), [vvp/codes.h:34-305](), [vvp/compile.cc:87-322]()

## Example Code Generation Flow

Let's follow the flow of code generation for a simple non-blocking assignment statement:

```verilog
a <= b + c;
```

1. The expression `b + c` is evaluated using `draw_eval_vec4`, which pushes the values of `b` and `c` onto the stack and executes the `%add` instruction.
2. The result is on top of the stack.
3. `show_stmt_assign_nb` generates a non-blocking assignment instruction, which includes the target signal `a` and possibly a delay.
4. The resulting VVP code might look like:
   ```
   %load/vec4 v_b_0;  # Load b
   %load/vec4 v_c_0;  # Load c
   %add;              # Add b and c
   %assign/vec4 v_a_0, 0;  # Assign to a with no delay
   ```

Sources: [tgt-vvp/eval_vec4.c:44-269](), [tgt-vvp/stmt_assign.c:470-579]()

## Conclusion

The VVP Code Generator is a crucial component of Icarus Verilog that converts the intermediate netlist representation into executable VVP code. It uses a stack-based approach for expression evaluation and implements control structures using jumps and labels. The generated code is then executed by the VVP runtime system, which consists of threads and a network of functors.

Understanding the VVP Code Generator provides insight into how Verilog constructs are translated into executable code and how the simulation process works in Icarus Verilog.

---

# Page: VHDL Code Generator

# VHDL Code Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

The VHDL Code Generator is a backend target for Icarus Verilog that translates Verilog HDL designs into equivalent VHDL code. This component enables interoperability between Verilog and VHDL-based design environments, allowing Verilog designs to be used in VHDL-only tools or integrated into VHDL-centric workflows.

This document covers the architecture and operation of the VHDL code generator component, including how it translates various Verilog constructs to their VHDL equivalents. For information about other code generators in Icarus Verilog, see [VVP Code Generator](#4.1) and [Verilog-95 Code Generator](#4.3).

## Architecture Overview

The VHDL Code Generator is structured as a target module that processes the elaborated Verilog design hierarchy and transforms it into VHDL syntax elements. The generator uses a two-pass approach: first building the VHDL entity hierarchy, then generating the detailed implementation.

```mermaid
flowchart TB
    subgraph "Input"
        A["Elaborated Verilog Design"]
    end
    
    subgraph "VHDL Code Generator"
        B["Entity Hierarchy Generation"]
        C["Signal Declaration"]
        D["Process Generation"]
        E["Expression Translation"]
        F["Statement Translation"]
    end
    
    subgraph "Output"
        G["VHDL Entity/Architecture Pairs"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    
    classDef main fill:#f6f6f6,stroke:#333,stroke-width:1px;
    class B,C,D,E,F main;
```

Sources: [tgt-vhdl/vhdl.cc:97-112](tgt-vhdl/vhdl.cc:97-112), [tgt-vhdl/scope.cc:979-1157](tgt-vhdl/scope.cc:979-1157)

## Core Translation Process

The translation process involves several key steps:

1. **Skeleton Entity Creation**: Generate empty VHDL entities for each unique Verilog module
2. **Signal Declaration**: Declare all signals in the design
3. **Logic and LPM Generation**: Translate all primitive logic gates and library-parameterized modules
4. **Process Generation**: Translate Verilog processes (initial and always blocks)
5. **Entity Emission**: Output the complete VHDL code

```mermaid
sequenceDiagram
    participant D as "IVL Design"
    participant G as "VHDL Generator"
    participant E as "Entity/Arch Storage"
    participant O as "Output File"
    
    D->>G: target_design()
    G->>G: draw_skeleton_scope()
    Note over G: Create empty entities
    G->>E: remember_entity()
    G->>G: draw_all_signals()
    Note over G: Declare signals
    G->>G: draw_functions()
    Note over G: Process functions/tasks
    G->>G: draw_constant_drivers()
    Note over G: Process nexus connections
    G->>G: draw_all_logic_and_lpm()
    Note over G: Translate logic gates
    G->>G: ivl_design_process()
    Note over G: Process Verilog processes
    G->>E: emit_all_entities()
    E->>O: Output VHDL code
```

Sources: [tgt-vhdl/vhdl.cc:98-131](tgt-vhdl/vhdl.cc:98-131), [tgt-vhdl/scope.cc:979-1157](tgt-vhdl/scope.cc:979-1157)

## VHDL Syntax Representation

The generator creates an abstract syntax tree (AST) of VHDL language elements that are later emitted as text. This allows complex transformations and optimizations before code generation.

### Key VHDL Classes

```mermaid
classDiagram
    class vhdl_element {
        +emit(ostream&, int)
        +set_comment(string)
        #emit_comment(ostream&, int, bool)
    }
    
    class vhdl_expr {
        +cast(vhdl_type*)
        +resize(int)
        +find_vars(vhdl_var_set_t&)
    }
    
    class vhdl_decl {
        +get_name()
        +get_type()
        +is_readable()
        +ensure_readable()
    }
    
    class vhdl_type {
        +get_name()
        +get_width()
        +get_string()
    }
    
    class vhdl_scope {
        +add_decl(vhdl_decl*)
        +get_decl(string)
        +have_declared(string)
    }
    
    class vhdl_entity {
        +add_port(vhdl_port_decl*)
        +get_arch()
        +get_scope()
    }
    
    class vhdl_arch {
        +add_stmt(vhdl_conc_stmt*)
        +get_scope()
    }
    
    vhdl_element <|-- vhdl_expr
    vhdl_element <|-- vhdl_decl
    vhdl_element <|-- vhdl_type
    vhdl_element <|-- vhdl_entity
    vhdl_element <|-- vhdl_arch
    
    vhdl_entity "1" -- "1" vhdl_arch: contains
    vhdl_entity "1" -- "1" vhdl_scope: has ports
    vhdl_arch "1" -- "1" vhdl_scope: has declarations
    vhdl_decl "1" -- "1" vhdl_type: has type
```

Sources: [tgt-vhdl/vhdl_element.hh:27-67](tgt-vhdl/vhdl_element.hh:27-67), [tgt-vhdl/vhdl_syntax.hh:37-836](tgt-vhdl/vhdl_syntax.hh:37-836)

## Type System Mapping

The VHDL Code Generator maps Verilog types to appropriate VHDL types. Since VHDL has a stronger type system, careful handling is needed for conversions.

| Verilog Type | VHDL Type | Notes |
|--------------|-----------|-------|
| 1-bit wire/reg | std_logic | Basic single bit type |
| Multi-bit vector | std_logic_vector | For untyped vectors |
| Signed vector | signed | For explicitly signed values |
| Unsigned vector | unsigned | For explicitly unsigned values |
| Integer | integer | For integer values |
| Real | real | Supported with limitations |
| Array | Custom array type | Each array gets its own type declaration |

The code generator creates functions for type casting and conversion as needed to maintain correct semantics.

Sources: [tgt-vhdl/vhdl_type.cc:27-193](tgt-vhdl/vhdl_type.cc:27-193), [tgt-vhdl/cast.cc:31-237](tgt-vhdl/cast.cc:31-237)

## Translating Verilog to VHDL

### Module to Entity/Architecture Translation

Verilog modules are translated to VHDL entity-architecture pairs:

```mermaid
flowchart LR
    subgraph "Verilog"
        VM["module name(...); 
            // module body 
            endmodule"]
    end
    
    subgraph "VHDL"
        VE["entity name is
            port(...);
            end entity;"]
        
        VA["architecture arch_name of name is
            -- declarations
            begin
            -- statements
            end architecture;"]
    end
    
    VM --> VE
    VM --> VA
    
    VE --- VA
```

Sources: [tgt-vhdl/scope.cc:914-968](tgt-vhdl/scope.cc:914-968), [tgt-vhdl/vhdl_syntax.cc:114-204](tgt-vhdl/vhdl_syntax.cc:114-204)

### Signal Handling

Verilog signals are translated to VHDL signals with appropriate name adjustments to conform to VHDL naming rules.

```mermaid
flowchart LR
    subgraph "Verilog"
        VW["wire [7:0] data;"]
        VR["reg [15:0] counter;"]
        VP["input clk;
            output [7:0] result;"]
    end
    
    subgraph "VHDL"
        HW["signal data : std_logic_vector(7 downto 0);"]
        HR["signal counter : std_logic_vector(15 downto 0);"]
        HP["clk : in std_logic;
            result : out std_logic_vector(7 downto 0);"]
    end
    
    VW --> HW
    VR --> HR
    VP --> HP
```

Sources: [tgt-vhdl/scope.cc:533-638](tgt-vhdl/scope.cc:533-638), [tgt-vhdl/scope.cc:453-477](tgt-vhdl/scope.cc:453-477)

### Process Translation

Verilog initial and always blocks are translated to VHDL processes:

| Verilog | VHDL |
|---------|------|
| `initial begin ... end` | `process is begin ... wait; end process;` |
| `always @(posedge clk) begin ... end` | `process (clk) is begin if rising_edge(clk) then ... end if; end process;` |
| `always @(*) begin ... end` | `process (all signals) is begin ... end process;` |

For edge-sensitive processes, the generator attempts to identify common patterns (like flip-flops with asynchronous reset) to produce idiomatic VHDL.

Sources: [tgt-vhdl/process.cc:20-128](tgt-vhdl/process.cc:20-128), [tgt-vhdl/stmt.cc:728-850](tgt-vhdl/stmt.cc:728-850)

### Expression Translation

Expressions are translated by recursively building VHDL expression trees:

```mermaid
flowchart TD
    subgraph "Verilog Expression"
        VE["a + b * (c | d)"]
    end
    
    subgraph "VHDL AST"
        HE["vhdl_binop_expr(+)"]
        HA["vhdl_var_ref(a)"]
        HMB["vhdl_binop_expr(*)"]
        HB["vhdl_var_ref(b)"]
        HOR["vhdl_binop_expr(or)"]
        HC["vhdl_var_ref(c)"]
        HD["vhdl_var_ref(d)"]
        
        HE --> HA
        HE --> HMB
        HMB --> HB
        HMB --> HOR
        HOR --> HC
        HOR --> HD
    end
    
    VE --> HE
```

The generator handles operator semantics differences between Verilog and VHDL, such as different precedence rules and different behaviors for sign extension.

Sources: [tgt-vhdl/expr.cc:68-646](tgt-vhdl/expr.cc:68-646)

### Logic Gate Translation

Primitive logic gates in Verilog are translated to concurrent signal assignments in VHDL:

```
// Verilog
and g1(out, in1, in2);

-- VHDL
out <= in1 and in2;
```

For more complex primitive gates or user-defined primitives (UDPs), the generator creates the appropriate VHDL representation using concurrent statements or processes.

Sources: [tgt-vhdl/logic.cc:33-298](tgt-vhdl/logic.cc:33-298)

## Nexus Handling

The code generator includes sophisticated handling of the "nexus" - the Icarus Verilog internal representation of electrical connections between signals. This is crucial for correctly modeling connectivity in the generated VHDL code.

```mermaid
flowchart TD
    subgraph "Verilog Design"
        V1["Signal A"]
        V2["Signal B"]
        V3["Signal C"]
        
        V1 --- V2
        V1 --- V3
    end
    
    subgraph "Icarus Representation"
        N["Nexus"]
        
        V1 --> N
        V2 --> N
        V3 --> N
    end
    
    subgraph "VHDL Translation"
        H1["Signal A"]
        H2["Signal B"]
        H3["Signal C"]
        
        H1 -- "A <= B;" --> H2
        H1 -- "C <= A;" --> H3
    end
    
    N --> H1
    N --> H2
    N --> H3
```

The generator analyzes each nexus to determine the appropriate connection semantics in VHDL, including handling tri-state logic and multiple drivers.

Sources: [tgt-vhdl/scope.cc:32-323](tgt-vhdl/scope.cc:32-323)

## State Management

The VHDL Code Generator maintains global state to track the translation process, including:

1. Entity mapping: Correlates Verilog modules to VHDL entities
2. Signal mapping: Tracks renamed signals and their scopes
3. Active entity: References the entity currently being generated

This state management allows for complex cross-references within the generated VHDL code.

Sources: [tgt-vhdl/state.cc:51-205](tgt-vhdl/state.cc:51-205)

## Special Considerations and Limitations

### Type Conversions

VHDL's stronger type system necessitates explicit conversions that aren't present in Verilog. The generator inserts appropriate casts and conversions to maintain correct semantics.

### System Tasks

The VHDL Code Generator translates common Verilog system tasks to VHDL equivalents:

| Verilog | VHDL |
|---------|------|
| `$display` | `report` statements |
| `$finish` | `assert false report "..." severity failure` |
| `$time` | Time-related functions |

Some system tasks have no direct VHDL equivalent and are translated with custom support functions.

Sources: [tgt-vhdl/stmt.cc:50-191](tgt-vhdl/stmt.cc:50-191)

### Support Functions

For Verilog constructs with no direct VHDL equivalent, the generator creates support functions:

```vhdl
function Reduce_OR(X : std_logic_vector) return std_logic is
  variable R : std_logic := '0';
begin
  for I in X'Range loop
    R := X(I) or R;
  end loop;
  return R;
end function;
```

These functions ensure semantic equivalence between the original Verilog and generated VHDL.

Sources: [tgt-vhdl/support.cc:35-179](tgt-vhdl/support.cc:35-179)

### Command-Line Options

The VHDL Code Generator supports various command-line options to control its behavior:

| Option | Description |
|--------|-------------|
| `-pdepth=N` | Controls how much of the design hierarchy to emit (N=0 means all) |
| `-pdebug=1` | Enables debug messages |
| `-puse-vhpi-finish=1` | Uses VHPI interface for $finish |

These options provide flexibility for different use cases and design flows.

Sources: [tgt-vhdl/vhdl.cc:54-60](tgt-vhdl/vhdl.cc:54-60), [tgt-vhdl/vhdl.cc:127-128](tgt-vhdl/vhdl.cc:127-128)

## Summary

The VHDL Code Generator provides a robust translation from Verilog to VHDL, enabling interoperability between the two hardware description languages. It handles the differences in type systems, semantics, and syntax to produce functional VHDL code that maintains the semantics of the original Verilog design.

---

# Page: Verilog-95 Code Generator

# Verilog-95 Code Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libveriuser/a_initialize.c](libveriuser/a_initialize.c)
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



The Verilog-95 Code Generator is a backend component of Icarus Verilog that translates modern Verilog designs into IEEE 1364-1995 compliant Verilog code. This module allows designers to convert designs using newer Verilog features into a more widely compatible format that works with older tools that only support the Verilog-95 standard.

For information about other code generators in Icarus Verilog, see the [VVP Code Generator](#4.1) page or the [VHDL Code Generator](#4.2) page.

## Architecture Overview

The Verilog-95 Code Generator is part of the backend stage of the Icarus Verilog compilation pipeline. It works by taking the optimized netlist generated by the middle-end and transforming it into IEEE 1364-1995 compliant Verilog code.

```mermaid
flowchart TD
    A["Optimized Netlist"] --> B["Verilog-95 Code Generator (tgt-vlog95)"]
    B --> C["IEEE 1364-1995 Compliant Verilog Code"]
    
    subgraph "Code Generator Components"
        D1["Target Interface (vlog95.c)"]
        D2["Scopes and Modules (scope.c)"]
        D3["Expressions (expr.c)"]
        D4["Statements (stmt.c)"]
        D5["LPM and Logic (logic_lpm.c)"]
        D6["Events (event.c)"]
        D7["User Defined Primitives (udp.c)"]
        D8["Utilities (misc.c, numbers.c)"]
    end
    
    B --- D1
    D1 --- D2
    D1 --- D3
    D1 --- D4
    D1 --- D5
    D1 --- D6
    D1 --- D7
    D1 --- D8
```

Sources: [tgt-vlog95/vlog95.c](), [tgt-vlog95/vlog95_priv.h]()

## Main Components

The Verilog-95 Code Generator is organized into several key components, each responsible for handling different aspects of the translation process:

| Component | File | Responsibility |
|-----------|------|----------------|
| Target Interface | vlog95.c | Main entry point that initializes the code generator and orchestrates the translation process |
| Scopes and Modules | scope.c | Handles module definitions, tasks, functions, and other scope-related constructs |
| Expressions | expr.c | Translates expressions to Verilog-95 compatible format |
| Statements | stmt.c | Converts statement constructs (if, case, loops, etc.) to Verilog-95 |
| LPM and Logic | logic_lpm.c | Translates Library of Parameterized Modules and logic gates |
| Events | event.c | Handles event-based constructs (like `@` event controls) |
| User Defined Primitives | udp.c | Processes user-defined primitives |
| Utilities | misc.c, numbers.c | Provides support functions for delay scaling, number formatting, etc. |

Sources: [tgt-vlog95/vlog95.c](), [tgt-vlog95/scope.c](), [tgt-vlog95/expr.c](), [tgt-vlog95/stmt.c](), [tgt-vlog95/logic_lpm.c](), [tgt-vlog95/event.c](), [tgt-vlog95/udp.c](), [tgt-vlog95/misc.c](), [tgt-vlog95/numbers.c]()

## Translation Process

```mermaid
flowchart TB
    A["Input Netlist"] --> B["Parse Design"]
    B --> C["Generate Module Declarations"]
    C --> D["Emit Scope Variables"]
    D --> E["Process Module Contents"]
    E --> F["Emit Processes (Initial/Always)"]
    F --> G["Emit Logic & LPM Elements"]
    G --> H["Emit UDP Definitions"]
    H --> I["Final IEEE 1364-1995 Verilog Code"]
    
    subgraph "Module Contents (scope.c)"
        D1["Parameters"]
        D2["Signals & Nets"]
        D3["Named Events"]
        D4["Constants"]
    end
    
    D --- D1
    D --- D2
    D --- D3
    D --- D4
    
    subgraph "Element Translation"
        E1["Expressions (expr.c)"]
        E2["Statements (stmt.c)"]
        E3["Logic Gates (logic_lpm.c)"]
        E4["Assignments & Events"]
    end
    
    E --- E1
    E --- E2
    E --- E3
    E --- E4
```

Sources: [tgt-vlog95/vlog95.c:59-254](), [tgt-vlog95/scope.c:318-394]()

The translation process follows these steps:

1. **Initialization**: The target interface initializes the code generator, sets up the output file, and retrieves configuration parameters.
2. **Root Scope Discovery**: The code generator extracts all root modules and other top-level constructs.
3. **Module Translation**: Each module, task, function, and other scope is processed.
4. **Scope Variable Emission**: Within each scope, variables (parameters, signals, nets, events) are emitted.
5. **Process Translation**: Behavioral processes (initial and always blocks) are translated.
6. **Structural Element Translation**: Logic gates, LPM elements, and continuous assignments are translated.
7. **UDP Collection and Emission**: User-defined primitives are collected and emitted at the end.
8. **Final Output**: The generated IEEE 1364-1995 compliant Verilog code is finalized.

Sources: [tgt-vlog95/vlog95.c:184-226](), [tgt-vlog95/scope.c:324-394]()

## Key Translation Challenges

### Signed Data Types

Verilog-95 doesn't support the `signed` data type attribute that was introduced in later standards. The code generator handles this in two ways:

1. **Default mode**: The code generator removes `signed` attributes and adjusts expressions to maintain behavioral equivalence.
2. **Extended mode**: When the `allowsigned` flag is enabled, the generator includes `signed` attributes in the output, producing code that isn't strictly Verilog-95 compliant but works with tools that support this extension.

```mermaid
flowchart LR
    A["Expression"] --> B{"Signed?"}
    B -- "Yes" --> C{"Allow Signed?"}
    C -- "Yes" --> D["Emit with signed keyword"]
    C -- "No" --> E["Remove signed attribute and adjust expression"]
    B -- "No" --> F["Emit unchanged"]
```

Sources: [tgt-vlog95/expr.c:125-140](), [tgt-vlog95/scope.c:43-59](), [tgt-vlog95/vlog95.c:135-160]()

### SystemVerilog Constructs

The code generator transforms SystemVerilog constructs to their Verilog-95 equivalents where possible:

1. **always_comb/always_latch**: Converted to standard `always` blocks with appropriate event triggers
2. **Logic type**: Converted to `reg` or `wire` as appropriate
3. **Enhanced expressions**: Broken down into simpler Verilog-95 compatible expressions

Sources: [tgt-vlog95/event.c:24-110](), [tgt-vlog95/scope.c:129-157]()

### Complex Expressions

Modern Verilog allows more complex expressions than Verilog-95. The code generator decomposes these into simpler forms:

1. **Arithmetic operations**: Complex operations are broken down into simpler steps
2. **Bit selection and concatenation**: Complex selects are converted to simpler forms
3. **Conditional operators**: May be expanded into equivalent if-else constructs

Sources: [tgt-vlog95/expr.c:382-608](), [tgt-vlog95/logic_lpm.c:777-815]()

## Configuration and Usage

The Verilog-95 Code Generator can be configured with several options:

| Option | Description |
|--------|-------------|
| `-o <filename>` | Specifies the output filename |
| `-pspacing=<n>` | Sets indentation spacing (default is 2) |
| `-pfileline=<1/0>` | Controls whether file and line information is included in comments |
| `-pallowsigned=<1/0>` | Enables or disables the inclusion of `signed` attributes |

To use the Verilog-95 Code Generator with Icarus Verilog:

```
iverilog -tvlog95 [options] <input_files>
```

Or:

```
iverilog -o <design>.vlog95 -tvlog95 [options] <input_files>
```

Sources: [tgt-vlog95/vlog95.c:74-160]()

## Translation Examples

The following table shows examples of how modern Verilog constructs are translated to Verilog-95:

| Modern Verilog | Verilog-95 Translation |
|----------------|------------------------|
| `logic [7:0] data;` | `reg [7:0] data;` |
| `always_comb begin ... end` | `always @(a or b or ...) begin ... end` |
| `int counter;` | `integer counter;` |
| `var = $signed(expr);` | Complex expression adjustment or error if not allowed |
| `var = a >>> 2;` | Translation to equivalent shift and sign handling or error if not allowed |
| `var = 8'sb10101010;` | `var = -86;` or `var = 8'b10101010;` depending on context |

Sources: [tgt-vlog95/scope.c:127-157](), [tgt-vlog95/expr.c:517-530](), [tgt-vlog95/numbers.c:129-177]()

## Limitations

The Verilog-95 Code Generator has several limitations:

1. **SystemVerilog features**: Many SystemVerilog features have no direct equivalent in Verilog-95 and cannot be translated.
2. **Complex signed operations**: Some complex signed operations cannot be accurately represented in Verilog-95.
3. **Arrays**: Multi-dimensional arrays and dynamic arrays are not supported in Verilog-95.
4. **Classes and interfaces**: These object-oriented constructs from SystemVerilog have no Verilog-95 equivalent.
5. **Generate blocks**: These have no direct equivalent in Verilog-95.

When the code generator encounters unsupported constructs, it will emit error messages and may produce invalid or incomplete output.

Sources: [tgt-vlog95/scope.c:86-117](), [tgt-vlog95/expr.c:543-547](), [tgt-vlog95/stmt.c:463-467]()

## Internal Data Flow

```mermaid
flowchart TD
    A["ivl_design_t (design)"] --> B["target_design() Entry Point"]
    B --> C["ivl_design_roots()"]
    C --> D["emit_scope() for Each Root"]
    D --> E["emit_scope_variables()"]
    E --> F["emit_process()"]
    F --> G["emit_stmt()"]
    G --> H["emit_expr()"]
    
    subgraph "Expression Translation"
        H1["Binary Expressions"]
        H2["Unary Expressions"]
        H3["Signals & Constants"]
        H4["Concatenations"]
        H5["Selects"]
    end
    
    H --> H1
    H --> H2
    H --> H3
    H --> H4
    H --> H5
    
    subgraph "Statement Translation"
        G1["Assignments"]
        G2["Conditional Statements"]
        G3["Case Statements"]
        G4["Loops"]
        G5["Delay & Event Controls"]
    end
    
    G --> G1
    G --> G2
    G --> G3
    G --> G4
    G --> G5
```

Sources: [tgt-vlog95/vlog95.c:59-254](), [tgt-vlog95/expr.c:82-608](), [tgt-vlog95/stmt.c:43-550]()

## Error Handling

The code generator uses a global error counter (`vlog_errors`) to track errors during the translation process. When an error occurs:

1. An error message is printed to standard error with file and line information
2. The error counter is incremented
3. The code generator attempts to continue processing when possible
4. If errors occurred during translation, a note is added to the output file indicating the number of errors

If the error is critical, the code generator will insert placeholder text like `<invalid>` or `<missing>` in the output file, making it intentionally invalid to prevent accidental use of incorrect code.

Sources: [tgt-vlog95/vlog95.c:229-246](), [tgt-vlog95/vlog95_priv.h:40]()

---

# Page: VHDL Support

# VHDL Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vhdlpp/architec.cc](vhdlpp/architec.cc)
- [vhdlpp/architec.h](vhdlpp/architec.h)
- [vhdlpp/architec_elaborate.cc](vhdlpp/architec_elaborate.cc)
- [vhdlpp/architec_emit.cc](vhdlpp/architec_emit.cc)
- [vhdlpp/debug.cc](vhdlpp/debug.cc)
- [vhdlpp/expression.cc](vhdlpp/expression.cc)
- [vhdlpp/expression.h](vhdlpp/expression.h)
- [vhdlpp/expression_debug.cc](vhdlpp/expression_debug.cc)
- [vhdlpp/expression_elaborate.cc](vhdlpp/expression_elaborate.cc)
- [vhdlpp/expression_emit.cc](vhdlpp/expression_emit.cc)
- [vhdlpp/expression_evaluate.cc](vhdlpp/expression_evaluate.cc)
- [vhdlpp/expression_stream.cc](vhdlpp/expression_stream.cc)
- [vhdlpp/library.cc](vhdlpp/library.cc)
- [vhdlpp/package.cc](vhdlpp/package.cc)
- [vhdlpp/package.h](vhdlpp/package.h)
- [vhdlpp/package_emit.cc](vhdlpp/package_emit.cc)
- [vhdlpp/parse.y](vhdlpp/parse.y)
- [vhdlpp/parse_misc.cc](vhdlpp/parse_misc.cc)
- [vhdlpp/parse_misc.h](vhdlpp/parse_misc.h)
- [vhdlpp/scope.cc](vhdlpp/scope.cc)
- [vhdlpp/scope.h](vhdlpp/scope.h)
- [vhdlpp/vtype.cc](vhdlpp/vtype.cc)
- [vhdlpp/vtype.h](vhdlpp/vtype.h)
- [vhdlpp/vtype_emit.cc](vhdlpp/vtype_emit.cc)
- [vhdlpp/vtype_stream.cc](vhdlpp/vtype_stream.cc)

</details>



This document describes the VHDL support in Icarus Verilog. Icarus Verilog includes a VHDL preprocessor and parser system that allows it to process VHDL source code alongside Verilog. This enables simulation of mixed-language designs where some modules are written in VHDL and others in Verilog.

## VHDL Compilation Flow

The VHDL support in Icarus Verilog follows a multi-stage compilation process that transforms VHDL source code into a form that can be processed by the Icarus Verilog simulation engine.

```mermaid
flowchart LR
    A["VHDL Source"] --> B["Parser\n(parse.y)"]
    B --> C["Parse Tree\n(Expressions, Entities, etc.)"]
    C --> D["Elaboration\n(Type Resolution, Semantic Checks)"]
    D --> E["Verilog Code Emission"]
    E --> F["Integration with Verilog Compilation"]
```

The VHDL code first passes through the VHDL parser, which creates a parse tree representing the VHDL constructs. This parse tree is then elaborated to resolve types and check semantics. Finally, the elaborated VHDL is converted to equivalent Verilog code, which is then processed by the Icarus Verilog compiler alongside any native Verilog code in the design.

Sources: [vhdlpp/parse.y:1-210](), [vhdlpp/expression_elaborate.cc:1-50](), [vhdlpp/expression_emit.cc:1-40]()

## VHDL Parser

The VHDL parser is implemented using Bison/Yacc and is defined in `parse.y`. It recognizes VHDL syntax and builds up expressions, entities, architectures, and other VHDL constructs into an internal representation.

The parser processes VHDL language constructs including:

| VHDL Construct | Description | Implementation |
|----------------|-------------|----------------|
| Entity Declarations | Defines module interfaces | Entity and InterfacePort classes |
| Architecture Bodies | Implements entity functionality | Architecture class |
| Processes | Sequential behavior | ProcessStatement class |
| Concurrent Statements | Parallel behavior | Various Statement classes |
| Type Declarations | Custom data types | VType hierarchy |
| Package Declarations | Shared definitions | Package class |

The parser maintains a current scope context to track declarations and bindings within the VHDL code structure.

```mermaid
flowchart TD
    A["VHDL Source"] --> B["Lexical Analysis\n(identify tokens)"]
    B --> C["Syntactic Analysis\n(build parse tree)"]
    C --> D["Named Entity Resolution\n(scoping)"]
    D --> E["Create Expression Trees"]
    E --> F["Create Architectural Elements"]
```

Sources: [vhdlpp/parse.y:72-143](), [vhdlpp/parse.y:394-447]()

## Expression System

VHDL expressions are represented by a comprehensive class hierarchy rooted at the `Expression` class. This hierarchy captures the full range of VHDL expressions from simple literals to complex function calls and aggregates.

```mermaid
classDiagram
    class Expression {
        <<abstract>>
        +elaborate_expr()
        +emit()
        +evaluate()
        +probe_type()
    }
    
    Expression <|-- ExpUnary
    Expression <|-- ExpBinary
    Expression <|-- ExpName
    Expression <|-- ExpAggregate
    Expression <|-- ExpFunc
    Expression <|-- ExpInteger
    Expression <|-- ExpReal
    Expression <|-- ExpAttribute
    Expression <|-- ExpConditional
    
    ExpUnary <|-- ExpUAbs
    ExpUnary <|-- ExpUNot
    ExpUnary <|-- ExpEdge
    
    ExpBinary <|-- ExpArithmetic
    ExpBinary <|-- ExpLogical
    ExpBinary <|-- ExpRelation
    
    ExpAttribute <|-- ExpObjAttribute
    ExpAttribute <|-- ExpTypeAttribute

    class ExpBinary {
        +operand1_: Expression*
        +operand2_: Expression*
    }
    
    class ExpName {
        +name_: perm_string
        +indices_: list<Expression*>*
    }
    
    class ExpAggregate {
        +elements_: vector<element_t*>
        +aggregate_: vector<choice_element>
    }
```

Key aspects of the expression system:

1. **Elaboration**: Each expression can elaborate itself in a given context to resolve types and check semantics
2. **Emission**: Each expression can emit Verilog code equivalent to the VHDL expression
3. **Evaluation**: Constant expressions can be evaluated at compile time
4. **Type Probing**: Expressions can determine their result type in a given context

Sources: [vhdlpp/expression.h:72-164](), [vhdlpp/expression_elaborate.cc:38-213](), [vhdlpp/expression_emit.cc:65-104]()

## Type System

The VHDL type system is implemented through a hierarchy of classes derived from the `VType` base class. This system represents the rich type system of VHDL, including primitive types, arrays, records, and enumerations.

```mermaid
classDiagram
    class VType {
        <<abstract>>
        +clone(): VType*
        +elaborate()
        +emit_def()
        +type_match()
        +write_to_stream()
    }
    
    VType <|-- VTypePrimitive
    VType <|-- VTypeArray
    VType <|-- VTypeRecord
    VType <|-- VTypeEnum
    VType <|-- VTypeRange
    VType <|-- VTypeDef
    
    VTypeRange <|-- VTypeRangeConst
    VTypeRange <|-- VTypeRangeExpr
    
    VTypeDef <|-- VSubTypeDef
    
    class VTypePrimitive {
        +enum type_t {BIT, INTEGER, NATURAL, REAL, STDLOGIC, TIME}
        +type_: type_t
    }
    
    class VTypeArray {
        +etype_: const VType*
        +ranges_: vector<range_t>
        +element_type()
    }
    
    class VTypeRecord {
        +elements_: vector<element_t*>
        +element_by_name()
    }
    
    class VTypeDef {
        +name_: perm_string
        +type_: const VType*
    }
```

The type system handles:

- **Primitive Types**: Basic types like BIT, INTEGER, REAL, etc.
- **Array Types**: Multi-dimensional arrays with range specifications
- **Record Types**: Composite types with named fields
- **Enumeration Types**: User-defined enumerated values
- **Type Definitions**: Named type declarations and subtypes
- **Range Types**: Types with specific range constraints

Types are used throughout the compilation process to check semantics, determine expression results, and generate appropriate Verilog code.

Sources: [vhdlpp/vtype.h:48-437](), [vhdlpp/vtype.cc:30-407](), [vhdlpp/vtype_emit.cc:33-292]()

## Architecture and Entity System

VHDL architectures and entities are represented by dedicated classes that capture the structure and behavior of VHDL designs.

```mermaid
classDiagram
    class Entity {
        +name_: perm_string
        +ports_: vector<InterfacePort*>
        +generics_: vector<InterfacePort*>
        +find_port()
        +find_generic()
    }
    
    class Architecture {
        +name_: perm_string
        +statements_: list<Statement*>
        +elaborate()
        +emit()
    }
    
    Architecture o-- "0..*" Statement
    
    class Statement {
        <<abstract>>
        +elaborate()
        +emit()
    }
    
    Statement <|-- ComponentInstantiation
    Statement <|-- ProcessStatement
    Statement <|-- SignalAssignment
    Statement <|-- GenerateStatement
    Statement <|-- ConcurrentAssignment
    
    GenerateStatement <|-- ForGenerate
    GenerateStatement <|-- IfGenerate
    
    class ProcessStatement {
        +sensitivity_list_: list<Expression*>*
        +statements_: list<SequentialStmt*>
    }
    
    class ComponentInstantiation {
        +iname_: perm_string
        +cname_: perm_string
        +port_map_: map<perm_string, Expression*>
        +generic_map_: map<perm_string, Expression*>
    }
```

The architecture and entity system represents the structural and behavioral aspects of VHDL designs:

1. **Entities** define module interfaces with ports and generics
2. **Architectures** implement entity functionality with concurrent statements
3. **Component Instantiations** instantiate entities within architectures
4. **Processes** define sequential behavior with sensitivity lists
5. **Generate Statements** create parameterized designs with conditional and iterative constructs

Sources: [vhdlpp/architec.h:39-200](), [vhdlpp/architec_elaborate.cc:30-164](), [vhdlpp/architec_emit.cc:33-97]()

## Library Support

The VHDL support includes a library system that handles package declarations, library clauses, and use clauses. This system allows VHDL code to import definitions from libraries such as the IEEE library.

```mermaid
flowchart TD
    A["library IEEE;
use IEEE.std_logic_1164.all;"] --> B["Library Search Path"]
    B --> C["Locate Library"]
    C --> D["Load Package"]
    D --> E["Import Declarations into Scope"]
```

Key features of the library system:

1. **Library Search Path**: Directories to search for libraries
2. **Library Clauses**: Declaring which libraries to use
3. **Use Clauses**: Importing specific packages from libraries
4. **Package Declarations**: User-defined packages
5. **Standard Libraries**: Built-in support for IEEE and STD libraries

The library system helps manage the scoping of declarations across VHDL compilation units and provides access to standard VHDL libraries like IEEE.std_logic_1164.

Sources: [vhdlpp/library.cc:40-146](), [vhdlpp/scope.h:51-110](), [vhdlpp/scope.cc:40-75]()

## Supported VHDL Constructs

The VHDL support in Icarus Verilog includes a substantial subset of the VHDL language. The table below outlines the main supported constructs:

| Category | Supported Constructs | Notes |
|----------|----------------------|-------|
| **Design Units** | Entity, Architecture, Package | Basic design structuring |
| **Types** | Bit, Integer, Natural, Real, StdLogic, Time | Primary primitive types |
| **Composite Types** | Arrays, Records, Enumerations | Complex data structures |
| **Objects** | Signal, Variable, Constant | State and value representation |
| **Expressions** | Arithmetic, Logical, Relational, Concatenation | Expression handling |
| **Statements** | Process, Assignment, If, Case, Loop | Behavioral descriptions |
| **Concurrent Statements** | Process, Component Instantiation, Generate | Parallel constructs |
| **Libraries** | IEEE, STD | Standard VHDL libraries |

The implementation focuses on constructs needed for simulation and does not necessarily support the full VHDL language specification. For comprehensive VHDL support, dedicated VHDL simulators may be more appropriate.

Sources: [vhdlpp/parse.y:274-310](), [vhdlpp/vtype.h:158-183](), [vhdlpp/library.cc:113-115]()

## Integration with Verilog

The VHDL support in Icarus Verilog is designed to integrate with the existing Verilog compilation and simulation infrastructure. VHDL code is translated to Verilog, allowing mixed-language designs to be simulated together.

```mermaid
flowchart LR
    subgraph "VHDL Flow"
        A["VHDL Source"] --> B["VHDL Parser"]
        B --> C["Elaboration"]
        C --> D["Verilog Emission"]
    end
    
    subgraph "Verilog Flow"
        E["Verilog Source"] --> F["Verilog Parser"]
        F --> G["Netlist"]
    end
    
    D --> G
    G --> H["VVP Runtime"]
```

The integration provides several benefits:

1. **Mixed-Language Simulation**: Simulate designs with both VHDL and Verilog components
2. **Unified Simulation Environment**: Use the same simulator for both languages
3. **Leverage Existing Tools**: Utilize Icarus Verilog's established simulation infrastructure
4. **Consistency**: Same simulation semantics across languages

The integration is implemented by translating VHDL constructs to their Verilog equivalents rather than maintaining separate compilation paths.

Sources: [vhdlpp/expression_emit.cc:65-104](), [vhdlpp/architec_emit.cc:57-97]()

## Limitations

The VHDL support in Icarus Verilog has some limitations compared to dedicated VHDL simulators:

1. **VHDL Standard Compliance**: May not support all features of recent VHDL standards
2. **Performance**: Translation to Verilog may introduce overhead
3. **Complex VHDL Constructs**: Some advanced VHDL features may have limited support
4. **Tool Integration**: Limited integration with VHDL-specific tools and workflows

The implementation focuses on providing practical VHDL support for mixed-language simulation rather than full VHDL language compliance.

Sources: [vhdlpp/parse.y:397-453](), [vhdlpp/expression_elaborate.cc:335-338]()

---

# Page: Utility Systems

# Utility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.in](Makefile.in)
- [aclocal.m4](aclocal.m4)
- [cadpli/Makefile.in](cadpli/Makefile.in)
- [compiler.h](compiler.h)
- [driver-vpi/Makefile.in](driver-vpi/Makefile.in)
- [driver/Makefile.in](driver/Makefile.in)
- [driver/cflexor.lex](driver/cflexor.lex)
- [driver/cfparse.y](driver/cfparse.y)
- [driver/cfparse_misc.h](driver/cfparse_misc.h)
- [driver/globals.h](driver/globals.h)
- [driver/main.c](driver/main.c)
- [ivlpp/Makefile.in](ivlpp/Makefile.in)
- [libveriuser/Makefile.in](libveriuser/Makefile.in)
- [load_module.cc](load_module.cc)
- [main.cc](main.cc)
- [tgt-fpga/Makefile.in](tgt-fpga/Makefile.in)
- [tgt-null/Makefile.in](tgt-null/Makefile.in)
- [tgt-pal/Makefile.in](tgt-pal/Makefile.in)
- [tgt-stub/Makefile.in](tgt-stub/Makefile.in)
- [tgt-verilog/Makefile.in](tgt-verilog/Makefile.in)
- [tgt-vhdl/Makefile.in](tgt-vhdl/Makefile.in)
- [tgt-vvp/Makefile.in](tgt-vvp/Makefile.in)
- [tgt-vvp/vvp_config.h.in](tgt-vvp/vvp_config.h.in)
- [vpi/Makefile.in](vpi/Makefile.in)
- [vvp/Makefile.in](vvp/Makefile.in)
- [vvp/config.h.in](vvp/config.h.in)
- [vvp/main.cc](vvp/main.cc)
- [vvp/permaheap.cc](vvp/permaheap.cc)
- [vvp/permaheap.h](vvp/permaheap.h)
- [vvp/sfunc.cc](vvp/sfunc.cc)
- [vvp/statistics.cc](vvp/statistics.cc)
- [vvp/statistics.h](vvp/statistics.h)
- [vvp/stop.cc](vvp/stop.cc)

</details>



## Overview and Purpose

The Utility Systems in Icarus Verilog comprise the supporting infrastructure that enables the compiler and simulator to function. This includes the build system for compiling and installing Icarus Verilog itself, command-line interfaces for invoking tools, runtime utilities, and testing frameworks. This page focuses on these essential supporting subsystems rather than core compiler functionality.

For information about the compilation pipeline, see [Compilation Pipeline](#2). For details about runtime systems, see [Runtime System](#3).

## Build System Architecture

The Icarus Verilog build system uses GNU Autotools to provide a flexible, cross-platform build system that can adapt to different environments.

### Build System Diagram

```mermaid
flowchart TD
    A["configure.ac"] --> B["configure script"]
    C["aclocal.m4"] --> B
    B --> D["Makefile"]
    E["Makefile.in"] --> D
    D --> F["make all"]
    F --> G1["ivl compiler"]
    F --> G2["vvp runtime"]
    F --> G3["vpi modules"]
    F --> G4["driver programs"]
    D --> H["make install"]
    H --> I1["$(bindir)/iverilog"]
    H --> I2["$(bindir)/vvp"]
    H --> I3["$(libdir)/ivl/..."]
    H --> I4["$(includedir)/iverilog/..."]
```

Sources: [Makefile.in:1-395](), [aclocal.m4:1-252]()

### Key Build Targets

| Target | Description |
|--------|-------------|
| `all` | Builds the entire system, including compiler, runtime, and modules |
| `check` | Runs tests to verify correct compilation |
| `install` | Installs the compiled binaries and support files |
| `clean` | Removes generated files |
| `distclean` | Completely cleans the directory to distribution state |
| `cppcheck` | Runs static analysis on the code |

Sources: [Makefile.in:127-128](), [Makefile.in:140-156](), [Makefile.in:159-176](), [Makefile.in:336-391]()

### Installation Structure

The installation process places files in a standard directory structure:

```mermaid
flowchart TD
    A["$(prefix)"] --> B["$(bindir)"]
    A --> C["$(libdir)"]
    A --> D["$(includedir)"]
    A --> E["$(mandir)"]
    B --> F["iverilog\niverilog-vpi\nvvp"]
    C --> G["ivl$(suffix)/"]
    G --> H1["*.tgt\nTarget modules"]
    G --> H2["*.conf\nConfiguration files"]
    G --> H3["*.vpi\nVPI modules"]
    G --> H4["ivlpp, etc.\nSupport tools"]
    D --> I["iverilog$(suffix)/"]
    I --> J1["vpi_user.h"]
    I --> J2["acc_user.h"]
    I --> J3["ivl_target.h"]
    E --> K["man1/"]
    K --> L1["iverilog.1"]
    K --> L2["vvp.1"]
    K --> L3["iverilog-vpi.1"]
```

Sources: [Makefile.in:32-67](), [Makefile.in:339-377]()

### Cross-Platform Support

The build system has specialized handling for different platforms:

| Platform Feature | Implementation | 
|------------------|---------------|
| Windows/MinGW support | Uses specific linking and path handling |
| Path separators | Automatically detects and uses appropriate path separator (`/` or `\`) |
| Dynamic libraries | Platform-specific compilation flags for shared libraries |
| Position Independent Code | PIC flags appropriate for the platform |
| Symbol name handling | Handles leading/trailing underscores in symbols |

Sources: [aclocal.m4:65-87](), [aclocal.m4:109-142](), [aclocal.m4:148-173](), [driver/main.c:100-106]()

## Command-line Interfaces

Icarus Verilog provides several command-line tools to drive the compilation and simulation process.

### Command Flow Diagram

```mermaid
flowchart TD
    A["User Input\niverilog [options] file.v"] --> B["driver/main.c\nCommand-line parsing"]
    B --> C["ivlpp\nPreprocessor"]
    C --> D["ivl\nCompiler"]
    D --> E["Target Code Generator\n(e.g., vvp.tgt)"]
    E --> F["Output File\n(e.g., a.out)"]
    G["User Input\nvvp [options] a.out"] --> H["vvp/main.cc\nCommand-line parsing"]
    H --> I["vvp runtime\nLoad and execute simulation"]
    I --> J["Load VPI modules"]
    I --> K["Execute simulation"]
    I --> L["Interactive debugger\n(if -s flag used)"]
```

Sources: [driver/main.c:103-524](), [vvp/main.cc:50-148](), [main.cc:910-989]()

### Main Driver (iverilog)

The `iverilog` command provides the primary interface for compiling Verilog code.

Key functions:
- Parses command-line options
- Reads configuration files
- Sets up and runs the preprocessor (ivlpp)
- Invokes the compiler (ivl)
- Manages temporary files and configuration

Sources: [driver/main.c:356-418](), [driver/main.c:425-523]()

### VVP Runtime

The `vvp` command executes compiled simulations:

Key functions:
- Loads VPI modules
- Executes the compiled code
- Provides interactive debugging
- Collects and reports statistics

The VVP runtime also provides an interactive debugging interface when invoked with the `-s` flag or when a `$stop` statement is encountered.

Sources: [vvp/main.cc:50-148](), [vvp/stop.cc:73-865]()

### Command-line Options

The main `iverilog` command supports extensive options:

| Option | Description |
|--------|-------------|
| `-B base` | Set library directory base path |
| `-c file` | Read commands from file |
| `-D macro[=defn]` | Define preprocessor macro |
| `-g spec` | Set language generation (e.g., 2001, 2005) |
| `-I dir` | Add directory to include path |
| `-m module` | Load VPI module |
| `-o file` | Set output file name (default: a.out) |
| `-s topmod` | Specify top-level module |
| `-t target` | Set target code type (default: vvp) |
| `-v` | Enable verbose output |
| `-V` | Show version information |

Sources: [driver/main.c:40-48](), [driver/main.c:942-978]()

## VPI Module System

VPI (Verilog Procedural Interface) modules extend the simulator with additional functionality.

### VPI Module Loading

```mermaid
flowchart TD
    A["vvp command\nvvp -m module file.vvp"] --> B["vvp/main.cc\nProcess -m options"]
    B --> C["vpip_load_module()"]
    C --> D["Search module paths"]
    D --> E{"Module found?"}
    E -->|"Yes"| F["dlopen()\nLoad shared library"]
    E -->|"No"| G["Error: module not found"]
    F --> H["Find entry point\n(PLI_VEXTERN functions)"]
    H --> I["Register VPI routines"]
    I --> J["Module loaded and initialized"]
```

Sources: [vvp/main.cc:87-88](), [vvp/main.cc:144-145](), [load_module.cc:1-150](), [driver/main.c:947-994]()

### VPI Module Management

The system provides several mechanisms for managing VPI modules:

- **Module Search Path**: The `-M` option adds directories to the module search path
- **Environment Variable**: The `IVERILOG_VPI_MODULE_PATH` environment variable sets additional search paths
- **Pre-loading**: Modules can be loaded at compile time with the `-m` option to `iverilog`
- **Runtime Loading**: Modules can be loaded at runtime with the `-m` option to `vvp`

Sources: [driver/main.c:879-915](), [driver/main.c:932-997](), [main.cc:126-142]()

### iverilog-vpi Tool

The `iverilog-vpi` tool simplifies building custom VPI modules:

- Handles compilation flags and include paths
- Links against required libraries
- Creates proper shared libraries for the platform

Sources: [driver-vpi/Makefile.in:1-116](), [Makefile.in:231-244]()

## Runtime Utilities

### Interactive Debugger

The VVP runtime includes a built-in interactive debugger with the following commands:

| Command | Description |
|---------|-------------|
| `cont` | Continue execution |
| `step` | Execute one event |
| `finish` | End the simulation |
| `help` | Display help text |
| `list` | List items in current scope |
| `push` | Descend into a named scope |
| `pop` | Go up one scope level |
| `time` | Show current simulation time |
| `trace` | Control statement tracing |
| `where` | Show current scope stack |
| `<$system_task>` | Call a system task/function |

The debugger activates automatically when a `$stop` statement is encountered or when the `-s` flag is used.

Sources: [vvp/stop.cc:435-469](), [vvp/stop.cc:74-210](), [vvp/stop.cc:73-865]()

### Version System

Icarus Verilog maintains version information:

- `VERSION` from `version_base.h` provides the base version
- `VERSION_TAG` from `version_tag.h` adds Git commit information
- All tools can display version information with the `-V` flag

The version tag is created automatically from Git information at build time.

Sources: [Makefile.in:289-307](), [main.cc:20-22](), [vvp/main.cc:20-22](), [driver/main.c:20-22]()

### Statistics Collection

The VVP runtime can collect performance statistics:

- Memory usage
- Event counts
- Execution time

Statistics can be displayed at the end of simulation or queried through VPI functions.

Sources: [vvp/statistics.h:1-78](), [vvp/statistics.cc:1-39]()

## Configuration and Environment

### Configuration Files

Icarus Verilog uses several types of configuration files:

1. **Command files**: Specified with `-c` or `-f` options, containing command-line arguments
2. **Target configuration files**: Define how target modules are used
3. **System configuration**: Used internally by the compiler

The command file format supports:
- Command-line options
- File lists
- Environment variable substitution
- Comments (C/C++ style)

Sources: [driver/cfparse.y:1-247](), [driver/cflexor.lex:66-385]()

### Environment Variables

The system recognizes several environment variables:

| Variable | Purpose |
|----------|---------|
| `IVERILOG_VPI_MODULE_PATH` | Additional paths for VPI modules |
| `IVERILOG_ICONFIG` | Override internal configuration file |
| `TMP`/`TMPDIR`/`TEMP` | Directory for temporary files |
| `IVL_WAIT_FOR_DEBUGGER` | Pause at startup for attaching a debugger |
| `IVL_ROOT` | Root directory for Icarus installation |

Sources: [driver/main.c:892-914](), [driver/main.c:283-321](), [driver/main.c:1109-1112]()

## Summary

The Utility Systems in Icarus Verilog provide the infrastructure that enables the compiler and simulator to operate effectively across different platforms. These systems include the build system, command-line interfaces, VPI module loading mechanism, and runtime utilities that make Icarus Verilog a complete Verilog development environment.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.in](Makefile.in)
- [aclocal.m4](aclocal.m4)
- [cadpli/Makefile.in](cadpli/Makefile.in)
- [driver-vpi/Makefile.in](driver-vpi/Makefile.in)
- [driver/Makefile.in](driver/Makefile.in)
- [ivlpp/Makefile.in](ivlpp/Makefile.in)
- [libveriuser/Makefile.in](libveriuser/Makefile.in)
- [tgt-fpga/Makefile.in](tgt-fpga/Makefile.in)
- [tgt-null/Makefile.in](tgt-null/Makefile.in)
- [tgt-pal/Makefile.in](tgt-pal/Makefile.in)
- [tgt-stub/Makefile.in](tgt-stub/Makefile.in)
- [tgt-verilog/Makefile.in](tgt-verilog/Makefile.in)
- [tgt-vhdl/Makefile.in](tgt-vhdl/Makefile.in)
- [tgt-vvp/Makefile.in](tgt-vvp/Makefile.in)
- [tgt-vvp/vvp_config.h.in](tgt-vvp/vvp_config.h.in)
- [vpi/Makefile.in](vpi/Makefile.in)
- [vvp/Makefile.in](vvp/Makefile.in)
- [vvp/config.h.in](vvp/config.h.in)
- [vvp/main.cc](vvp/main.cc)
- [vvp/permaheap.cc](vvp/permaheap.cc)
- [vvp/permaheap.h](vvp/permaheap.h)
- [vvp/sfunc.cc](vvp/sfunc.cc)
- [vvp/statistics.cc](vvp/statistics.cc)
- [vvp/statistics.h](vvp/statistics.h)
- [vvp/stop.cc](vvp/stop.cc)

</details>



This document covers the build and installation system of Icarus Verilog, describing how the codebase is compiled, built, and installed on various platforms. It explains the configuration process, build tools, key makefiles, installation targets, and cross-platform considerations.

## Overview

Icarus Verilog uses a traditional autotools-based build system. The project uses `configure` scripts and makefiles to manage the compilation and installation process. The build system:

1. Configures the build environment based on the target platform
2. Compiles the main Icarus Verilog components
3. Handles installation to the appropriate directories
4. Provides targets for testing and cleaning

Sources: [Makefile.in:17-50]()

## Build Architecture

The Icarus Verilog build architecture consists of a main build system that orchestrates the compilation of multiple components. Each component has its own makefile and can be built somewhat independently, but the top-level makefile coordinates the overall process.

```mermaid
flowchart TD
    subgraph "Configuration Layer"
        A["configure script"] --> B["config.status"]
        B --> C1["Main Makefile"]
        B --> C2["Component Makefiles"]
        A --> D["config.h"]
        A --> E["_pli_types.h"]
    end
    
    subgraph "Build Layer"
        C1 --> F["Main Build Process"]
        F --> G1["ivl compiler"]
        F --> G2["VPI modules"]
        C2 --> G1
        C2 --> G2
        F --> G3["VVP runtime"]
        C2 --> G3
    end
    
    subgraph "Installation Layer"
        G1 --> I["Install Binaries/Libraries"]
        G2 --> I
        G3 --> I
        I --> J1["bindir"]
        I --> J2["libdir/ivl"]
        I --> J3["includedir"]
        I --> J4["mandir"]
    end
```

The Icarus Verilog project is organized into several subdirectories, each containing a component of the system:

| Component | Purpose |
|-----------|---------|
| ivlpp | Verilog preprocessor |
| vvp | VVP simulation runtime engine |
| vpi | VPI modules and interface |
| libveriuser | Compatibility library for PLI applications |
| tgt-vvp | VVP code generator (primary backend) |
| tgt-vhdl | VHDL code generator |
| tgt-vlog95 | Verilog-95 code generator |
| driver | Main iverilog driver program |
| cadpli | CAD system compatibility layer |
| tgt-null, tgt-stub | Minimal target modules |

Sources: [Makefile.in:40-41]()

## Build Configuration Process

The build configuration process uses autotools to detect system capabilities and set up the build environment accordingly.

```mermaid
flowchart LR
    A["configure.ac"] --> B["autoconf"]
    B --> C["configure script"]
    D["aclocal.m4"] --> B
    E["*.in files"] --> F["config.status"]
    C --> F
    F --> G1["Makefile"]
    F --> G2["config.h"]
    F --> G3["_pli_types.h"]
    G1 --> H["make"]
```

The configuration process starts by running the `configure` script, which detects system capabilities and creates several configuration files:

1. Creates `Makefile` files from corresponding `Makefile.in` templates
2. Creates configuration headers (`config.h`) for platform-specific settings
3. Checks for required tools and libraries
4. Sets installation paths

The `configure` script accepts several common options:

- `--prefix=DIR`: Set installation prefix (default: `/usr/local`)
- `--enable-suffix[=SUFFIX]`: Add suffix to installed command names
- Platform-specific options for cross-compilation

Sources: [Makefile.in:192-213](), [aclocal.m4:2-20]()

## Version Information

The build system manages version information through the `version_tag.h` file. This file is generated from either:

1. Git describe information (if building from a Git repository)
2. A `release_tag.h` file (if building from a release tarball)
3. Empty version tag if neither is available

This information is used in various components to display version information to users.

Sources: [Makefile.in:288-307]()

## Build Targets

The main makefile provides several targets for building and managing the project:

| Target | Description |
|--------|-------------|
| `all` | Build all components (default target) |
| `check` | Run basic tests to verify the build |
| `clean` | Remove build artifacts |
| `distclean` | Remove all generated files including Makefiles |
| `install` | Install the compiled programs and libraries |
| `uninstall` | Remove installed files |
| `version` | Force regeneration of version information |
| `cppcheck` | Run static analysis on the code (if cppcheck is available) |

Sources: [Makefile.in:127-190]()

## Component Dependencies

The components of Icarus Verilog have dependencies on each other, which the build system manages.

```mermaid
flowchart TD
    A["ivl (main compiler)"] --> B["libivl.a"]
    C["ivlpp (preprocessor)"] --> A
    D["tgt-*.tgt (backends)"] --> B
    E["vvp (runtime)"] --> F["libvpi.a"]
    G["vpi modules"] --> F
    H["driver"] --> A
```

The build system uses proper dependency tracking to ensure components are built in the correct order.

Sources: [Makefile.in:102-125](), [vvp/Makefile.in:87-166](), [vpi/Makefile.in:88-144]()

## Compilation Process

The compilation process takes place in several steps:

1. The main `ivl` compiler is built
2. Target modules (code generators) are built
3. The VVP runtime is built
4. VPI modules are built
5. Driver programs are built

Each component's makefile handles the compilation of specific source files into object files and then links them into the final executables or libraries.

The build system uses automatic dependency generation to track header file dependencies, ensuring that files are rebuilt when their dependencies change.

Sources: [Makefile.in:249-251](), [vvp/Makefile.in:168-170](), [vpi/Makefile.in:120-126]()

## Installation Process

The installation process is handled by the `install` target, which:

1. Creates necessary directories
2. Installs binaries in `$(bindir)`
3. Installs libraries and modules in `$(libdir)/ivl$(suffix)`
4. Installs header files in `$(includedir)/iverilog$(suffix)`
5. Installs documentation (man pages and possibly PDF)

```mermaid
flowchart TD
    A["make install"] --> B["installdirs"]
    A --> C["installfiles"]
    A --> D["INSTALL_DOC"]
    C --> E["Install binaries"]
    C --> F["Install libraries"]
    C --> G["Install headers"]
    D --> H1["installman"]
    D --> H2["installpdf"]
    B --> I["Create directory structure"]
```

The installation directories are customizable through configure options:

- `--prefix=DIR`: Base installation directory (default: `/usr/local`)
- `--bindir=DIR`: Directory for executable programs
- `--libdir=DIR`: Directory for libraries
- `--includedir=DIR`: Directory for header files
- `--mandir=DIR`: Directory for man pages

The build system also supports installation with a suffix, allowing multiple versions to coexist.

Sources: [Makefile.in:336-391](), [vvp/Makefile.in:234-260](), [vpi/Makefile.in:189-221]()

## Cross-Platform Considerations

The build system includes several adaptations for different operating systems:

### Windows (MinGW/Cygwin)

- Builds Windows-compatible executables with `.exe` extension
- Uses dynamic linking with custom export libraries
- Provides special handling for filename case sensitivity
- Includes additional DLL installation for dependencies

```mermaid
flowchart TD
    subgraph "Windows-specific Build"
        A["MinGW detection"] --> B{"WIN32=yes?"}
        B -->|Yes| C["Windows build process"]
        B -->|No| D["Standard build process"]
        C --> E1["Create .exe files"]
        C --> E2["Create export libraries"]
        C --> E3["Use Windows paths"]
    end
```

Sources: [Makefile.in:132-136](), [Makefile.in:215-228](), [aclocal.m4:66-87]()

### Unix Systems

- Uses standard Unix installation paths
- Handles different shared library formats per platform
- Adapts to system-specific compiler and linker flags

### Special Flags by Platform

The build system includes several platform-specific flags and options:

- `-fPIC` for position-independent code on supported platforms
- `--shared` or equivalents for creating shared libraries
- `-rdynamic` for exporting symbols to loadable modules

Sources: [aclocal.m4:109-142](), [aclocal.m4:144-174](), [aclocal.m4:176-221]()

## Component-Specific Build Details

### VVP Runtime (vvp)

The VVP runtime is a key component with special build considerations:

- Can be built as a shared library (`libvvp`)
- Exports symbols for VPI module use
- Special handling for Windows to create DLL export information

Sources: [vvp/Makefile.in:134-166]()

### VPI Modules (vpi)

The VPI modules are built as shared libraries that plug into the VVP runtime:

- Uses a common `libvpi.a` static library for shared code
- Each module (system.vpi, va_math.vpi, etc.) is built as a separate shared object
- Specialized handling for Windows DLLs

Sources: [vpi/Makefile.in:142-182]()

## Adding New Components

To add a new component to the build system:

1. Create a directory with appropriate source files
2. Add a `Makefile.in` template based on existing components
3. Add the component to the `SUBDIRS` variable in the top-level `Makefile.in`
4. Update the `configure.ac` script if necessary to add configuration for the new component

Sources: [Makefile.in:40-41]()

## Testing the Build

The build system includes a basic testing process through the `check` target:

1. Builds all components
2. Compiles a simple "Hello, World" Verilog program
3. Runs the program to verify basic functionality
4. Component-specific tests in subdirectories may also be run

Sources: [Makefile.in:138-156]()

## Conclusion

The Icarus Verilog build system provides a flexible framework for compiling, testing, and installing the various components of the project. It handles platform-specific adaptations while maintaining a consistent build interface across systems. The modular design allows for easy extension with new components and targets.

---

# Page: Command-line Interface

# Command-line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compiler.h](compiler.h)
- [driver/cflexor.lex](driver/cflexor.lex)
- [driver/cfparse.y](driver/cfparse.y)
- [driver/cfparse_misc.h](driver/cfparse_misc.h)
- [driver/globals.h](driver/globals.h)
- [driver/iverilog.man.in](driver/iverilog.man.in)
- [driver/main.c](driver/main.c)
- [iverilog-vpi.man.in](iverilog-vpi.man.in)
- [load_module.cc](load_module.cc)
- [main.cc](main.cc)
- [msys2/PKGBUILD](msys2/PKGBUILD)
- [scripts/MAKE_RELEASE.sh](scripts/MAKE_RELEASE.sh)
- [scripts/MAKE_SNAPSHOT.sh](scripts/MAKE_SNAPSHOT.sh)
- [verilog.spec](verilog.spec)
- [version.c](version.c)
- [version_base.h](version_base.h)
- [vvp/vvp.man.in](vvp/vvp.man.in)

</details>



This document describes the primary command-line tools provided by Icarus Verilog, their options, and typical usage patterns. The main programs are `iverilog` (the compiler) and `vvp` (the runtime simulator), although additional utility programs are also included with the distribution.

## Overview of Icarus Verilog Command-line Tools

Icarus Verilog uses a compiler-simulator approach to Verilog simulation:

1. The `iverilog` compiler translates Verilog source code into an intermediate representation
2. The `vvp` runtime engine executes the intermediate representation to perform the simulation

```mermaid
flowchart LR
    subgraph "Compilation (iverilog)"
        V["Verilog Source Files"] --> P["Preprocessor (ivlpp)"]
        P --> C["Compiler (ivl)"]
        C --> O["Output File (.vvp)"]
    end
    
    subgraph "Simulation (vvp)"
        O --> E["VVP Runtime"]
        E --> R["Simulation Results"]
    end
    
    PLI["VPI Modules"] --> E
```

Sources: [driver/main.c:1-200](), [vvp/vvp.man.in:10-16]()

## The iverilog Compiler

The `iverilog` command is the main compiler driver that coordinates the various components of Icarus Verilog to translate Verilog source code into executable simulation code or other target formats.

### Basic Syntax

```
iverilog [options] source_file(s)
```

The `iverilog` command accepts one or more source files and various options that control the compilation process.

Sources: [driver/main.c:40-49]()

### Command-line Processing Flow

```mermaid
flowchart TD
    Start["iverilog command"] --> ParseOptions["Parse Command-line Options"]
    ParseOptions --> ProcessCmdFiles["Process Command Files"]
    ProcessCmdFiles --> CreateTempFiles["Create Temporary Files"]
    CreateTempFiles --> Preprocess["Run Preprocessor (ivlpp)"]
    Preprocess --> CompileIVL["Run Compiler (ivl)"]
    CompileIVL --> CleanUp["Clean Up Temporary Files"]
    CleanUp --> End["Exit"]
```

Sources: [driver/main.c:1103-1160](), [driver/main.c:1172-1315](), [driver/main.c:419-523]()

### Common Options

| Option | Description |
|--------|-------------|
| `-o filename` | Set the output file name (default: a.out) |
| `-c file` or `-f file` | Read command options from file |
| `-t target` | Set the target format (default: vvp) |
| `-s topmodule` | Specify the top-level module to simulate |
| `-I includedir` | Add a directory to include file search path |
| `-D macro[=defn]` | Define a preprocessor macro |
| `-v` | Enable verbose output |
| `-g2005`, `-g2012`, etc. | Specify Verilog language generation |

Sources: [driver/main.c:40-49](), [driver/iverilog.man.in:22-115]()

### Language Generation Options

The `-g` flags control which Verilog language standard to follow:

| Option | Description |
|--------|-------------|
| `-g1995` | IEEE1364-1995 |
| `-g2001` | IEEE1364-2001 |
| `-g2005` | IEEE1364-2005 (default) |
| `-g2005-sv` | IEEE1800-2005 (SystemVerilog) |
| `-g2009` | IEEE1800-2009 (SystemVerilog) |
| `-g2012` | IEEE1800-2012 (SystemVerilog) |

Additional `-g` options control specific language features:

| Option | Description |
|--------|-------------|
| `-gspecify` / `-gno-specify` | Enable/disable specify blocks |
| `-gverilog-ams` / `-gno-verilog-ams` | Enable/disable Verilog-AMS support |
| `-gassertions` / `-gno-assertions` | Enable/disable SystemVerilog assertions |
| `-gstd-include` / `-gno-std-include` | Enable/disable standard include search path |

Sources: [driver/main.c:707-816](), [driver/iverilog.man.in:66-169]()

### Warning Control Options

The `-W` flag enables different categories of warnings:

| Option | Description |
|--------|-------------|
| `-Wall` | Enable all common warnings |
| `-Wanachronisms` | Warn about deprecated features |
| `-Wimplicit` | Warn about implicit declarations |
| `-Wportbind` | Warn about unconnected module ports |
| `-Wtimescale` | Warn about inconsistent timescale use |
| `-Wselect-range` | Warn about out-of-range bit selections |
| `-Winfloop` | Warn about potential infinite loops |

Sources: [driver/main.c:526-644](), [driver/iverilog.man.in:347-426]()

### Library and Module Options

| Option | Description |
|--------|-------------|
| `-y libdir` | Add directory to module search path |
| `-l file` | Add file as a library file |
| `-m module` | Add VPI module to simulation |
| `-L path` | Add directory to VPI module search path |
| `-Y suffix` | Add suffix to library file name search |

Sources: [driver/main.c:646-665](), [driver/iverilog.man.in:175-222]()

### Target Selection and Configuration

The `-t` option selects the output format. Available targets include:

| Target | Description |
|--------|-------------|
| `vvp` | VVP simulation (default) |
| `null` | Syntax checking only |
| `vhdl` | VHDL translation |
| `vlog95` | Verilog-95 translation |
| `pcb` | PCB netlister |
| `blif` | BLIF netlist format |

Target-specific configuration is handled with the `-p` option:

```
iverilog -t vvp -pfileline=1 source.v
```

Sources: [driver/iverilog.man.in:323-347]()

## Command Files

Command files allow specifying options and source files in a text file rather than on the command line. This is especially useful for complex projects with many files and options.

To use a command file:

```
iverilog -c command_file.txt
```

or 

```
iverilog -f command_file.txt
```

Command file syntax:

```
# Comment line
+define+MACRO=value
+incdir+/path/to/includes
/path/to/source1.v
/path/to/source2.v
```

Additional special commands:

```
+libdir+/path/to/library
+libext+.v+.sv
+parameter+NAME=value
+timescale+1ns/1ps
```

```mermaid
flowchart TD
    Main["iverilog main()"] --> ParseArgs["Parse command line"]
    ParseArgs --> CheckCmdFile{"Command file option?"}
    CheckCmdFile -- Yes --> AddCmdFile["add_cmd_file()"]
    AddCmdFile --> OpenFile["Open and Parse Command File"]
    OpenFile --> ProcessArgs["Process Arguments"]
    CheckCmdFile -- No --> ProcessArgs
    ProcessArgs --> NextFile{"More command files?"}
    NextFile -- Yes --> GetCmdFile["get_cmd_file()"]
    GetCmdFile --> OpenFile
    NextFile -- No --> Continue["Continue compilation"]
```

Sources: [driver/main.c:207-237](), [driver/cflexor.lex:67-207](), [driver/cfparse.y:67-268]()

## The vvp Runtime Simulator

The `vvp` command executes the compiled Verilog simulation code generated by the `iverilog` compiler.

### Basic Syntax

```
vvp [options] input_file [extended_args]
```

Where `input_file` is the output file from the `iverilog` compiler (typically with a `.vvp` extension).

Sources: [vvp/vvp.man.in:6-8]()

### Common Options

| Option | Description |
|--------|-------------|
| `-l logfile` | Specify a log file for output |
| `-m module` | Load a VPI module |
| `-M path` | Add directory to VPI module search path |
| `-v` | Enable verbose output |
| `-n` | Make $stop behave like $finish |
| `-s` | Stop at start of simulation |

Sources: [vvp/vvp.man.in:17-72]()

### Extended Arguments

Extended arguments are passed after the input file and are available to the Verilog code through the `$test$plusargs` and `$value$plusargs` system functions:

```
vvp my_sim.vvp +TESTCASE=5 +WAVES
```

Special extended arguments:

| Argument | Description |
|----------|-------------|
| `-vcd` | Use VCD format for waveform dumps |
| `-lxt`, `-lxt2` | Use LXT/LXT2 format for waveform dumps |
| `-fst` | Use FST format for waveform dumps (compact) |
| `-none` | Disable waveform dumping |

Sources: [vvp/vvp.man.in:74-161]()

## Environment Variables

Several environment variables affect the behavior of Icarus Verilog tools:

| Variable | Description |
|----------|-------------|
| `IVERILOG_DUMPER` | Default waveform format (vcd, lxt, lxt2, fst, none) |
| `IVERILOG_VPI_MODULE_PATH` | Additional paths for VPI modules |
| `IVERILOG_ICONFIG` | Path to save internal configuration for debugging |
| `TMP` or `TMPDIR` | Directory for temporary files |

Sources: [driver/main.c:283-301](), [vvp/vvp.man.in:162-181]()

## Command-line Interface Implementation

```mermaid
classDiagram
    class "main()" {
        +process_command_line()
        +create_temp_files()
        +t_preprocess_only()
        +t_compile()
    }
    
    class "Configuration" {
        +read_iconfig_file()
        +process_generation_flag()
        +process_warning_switch()
        +process_library_switch()
    }
    
    class "VPI_Handling" {
        +add_vpi_module()
        +add_vpi_module_path()
        +probe_for_vpi_module()
    }
    
    class "Temp_Files" {
        +source_path
        +defines_path
        +iconfig_path
        +compiled_defines_path
    }
    
    "main()" -- "Configuration" : uses
    "main()" -- "Temp_Files" : creates/manages
    "main()" -- "VPI_Handling" : uses
```

Sources: [driver/main.c:1103-1336](), [driver/main.c:607-965]()

## Complete Compilation Flow

The command-line options map directly to the internal compiler flow:

```mermaid
flowchart TB
    subgraph "Command Line Processing"
        options["Command-line Options"] --> PreprocessorOpts["Preprocessor Options\n-D, -I"]
        options --> CompilerOpts["Compiler Options\n-g, -W, -t, -s"]
        options --> TargetOpts["Target Options\n-p"]
    end
    
    subgraph "Compilation Flow"
        PreprocessorOpts --> Preprocessor["Preprocessor (ivlpp)"]
        CompilerOpts --> Parser["Parser"]
        CompilerOpts --> Elaboration["Elaboration"]
        CompilerOpts --> Optimization["Optimization"]
        TargetOpts --> CodeGen["Code Generation"]
        
        Preprocessor --> Parser
        Parser --> Elaboration
        Elaboration --> Optimization
        Optimization --> CodeGen
    end
    
    subgraph "Output"
        CodeGen --> OutputFile["Output File (-o)"]
    end
```

Sources: [driver/main.c:419-523](), [main.cc:906-1067]()

## Example Usage Patterns

### Basic Compilation and Simulation

```bash
# Compile a Verilog file to VVP format
iverilog -o my_design.vvp my_design.v

# Run the simulation
vvp my_design.vvp
```

### Using Test Benches

```bash
# Compile a test bench and design
iverilog -o testbench.vvp testbench.v design.v

# Run with extended arguments
vvp testbench.vvp +TEST_CASE=42
```

### Multiple Files and Libraries

```bash
# Compile a design with multiple files
iverilog -o design.vvp -y lib_dir top.v module1.v module2.v

# Using a command file
iverilog -c design.cmd -o design.vvp
```

### Debugging and Waveform Dump

```bash
# Enable debugging info in the output
iverilog -o debug.vvp -pfileline=1 design.v

# Run and dump waveforms to FST format (more compact)
vvp debug.vvp -fst
```

### Language Standards and Warnings

```bash
# Use SystemVerilog with all warnings
iverilog -g2012 -Wall -o sv_design.vvp design.sv

# Strict IEEE1364-2005 compliance
iverilog -g2005 -gno-icarus-misc -o std_design.vvp design.v
```

Sources: [driver/iverilog.man.in:22-306](), [vvp/vvp.man.in:17-72]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivtest/gold/br_gh1182.gold](ivtest/gold/br_gh1182.gold)
- [ivtest/gold/pr2590274-fsv.gold](ivtest/gold/pr2590274-fsv.gold)
- [ivtest/ivltests/br_gh1182.v](ivtest/ivltests/br_gh1182.v)
- [ivtest/ivltests/localparam_implicit.v](ivtest/ivltests/localparam_implicit.v)
- [ivtest/ivltests/localparam_implicit2.v](ivtest/ivltests/localparam_implicit2.v)
- [ivtest/ivltests/sv_class_prop_shadow1.v](ivtest/ivltests/sv_class_prop_shadow1.v)
- [ivtest/ivltests/sv_class_prop_shadow2.v](ivtest/ivltests/sv_class_prop_shadow2.v)
- [ivtest/ivltests/sv_class_static_prop4.v](ivtest/ivltests/sv_class_static_prop4.v)
- [ivtest/ivltests/sv_ps_array_cassign.v](ivtest/ivltests/sv_ps_array_cassign.v)
- [ivtest/ivltests/sv_string8.v](ivtest/ivltests/sv_string8.v)
- [ivtest/ivltests/sv_string9.v](ivtest/ivltests/sv_string9.v)
- [ivtest/regress-fsv.list](ivtest/regress-fsv.list)
- [ivtest/regress-sv.list](ivtest/regress-sv.list)
- [ivtest/regress-vlg.list](ivtest/regress-vlg.list)
- [ivtest/regress-vlog95.list](ivtest/regress-vlog95.list)

</details>



This document describes the regression testing system used in Icarus Verilog for validating compiler and simulator functionality. The testing framework provides a structured way to organize, execute, and validate tests across different Verilog language standards and features.

## Overview

The Icarus Verilog testing framework consists of a collection of test lists organized by language standard, individual test files, and gold files for expected output validation. The framework is designed to test a variety of functionality, from basic language features to complex behaviors, across different compilation targets and execution modes.

```mermaid
flowchart TD
    subgraph "Test Organization"
        TL["Test Lists"] --> SV["System Verilog\n(regress-sv.list)"]
        TL --> V95["Verilog-95\n(regress-vlog95.list)"] 
        TL --> VLG["Standard Verilog\n(regress-vlg.list)"]
        TL --> FSV["Forced SystemVerilog\n(regress-fsv.list)"]
    end

    subgraph "Test Types"
        TT["Test Categories"] --> Normal["Normal\n(successful execution)"]
        TT --> CO["CO\n(compile only)"]
        TT --> CN["CN\n(compile null)"]
        TT --> CE["CE\n(compile errors expected)"]
        TT --> RE["RE\n(runtime errors expected)"]
        TT --> EF["EF\n(expected failure)"]
        TT --> TE["TE\n(translation error expected)"]
        TT --> NI["NI\n(not implemented)"]
    end

    subgraph "Validation Methods"
        VM["Output Validation"] --> GF["Gold File\nComparison"]
        VM --> DF["Diff File\nComparison"]
        VM --> UO["Unordered\nComparison"]
    end

    Test["Test Execution"] --> TestFiles["Individual\nTest Files"]
    Test --> TL
    Test --> VM
```

Sources: [ivtest/regress-sv.list:22-68](), [ivtest/regress-vlog95.list:22-68](), [ivtest/regress-vlg.list:22-68](), [ivtest/regress-fsv.list:22-68]()

## Test List Format

Each test list file follows a specific format to define test parameters. The basic format is:

```
testname    testtype    directory    [optional arguments]
```

Here's a breakdown of each field:

| Field | Description |
|-------|-------------|
| testname | The Verilog file name without extension (e.g., "always_comb" for "always_comb.v") |
| testtype | The type of test (normal, CO, CN, CE, RE, EF, TE, NI) |
| directory | Where the test file is located (typically "ivltests") |
| optional arguments | Additional parameters like module name, gold file, or diff comparison instructions |

Sources: [ivtest/regress-sv.list:22-68](), [ivtest/regress-vlog95.list:22-68](), [ivtest/regress-vlg.list:22-68]()

### Test Types

The testing framework supports several test types to validate different aspects of the compiler and simulator:

| Test Type | Description |
|-----------|-------------|
| normal | Normal test execution - should compile and run, producing at least one line with "PASSED" |
| CO | Compile Only - compile the file to the default output type |
| CN | Compile Null - compile with the null target (similar to CO) |
| CE | Compile with Errors - test expects compilation errors (checking illegal syntax) |
| RE | Runtime with Errors - test expects runtime errors |
| EF | Expected Fail - test is expected to fail (primarily for older Icarus versions) |
| TE | Translation Error - test expects the translated code to fail (vlog95 checker only) |
| NI | Not Implemented - for version-specific tests that aren't supported |

Sources: [ivtest/regress-sv.list:28-49](), [ivtest/regress-vlog95.list:28-49](), [ivtest/regress-vlg.list:28-49]()

### Optional Arguments

Tests can include additional arguments to specify:

1. The top-level module name
2. Gold file comparison: `gold=filename`
3. Unordered gold file comparison: `unordered=filename`
4. File comparison: `diff=filename1:filename2:skip_ln`

When a module name is provided, you can add gold or diff commands as a fifth argument.

Sources: [ivtest/regress-sv.list:53-67](), [ivtest/regress-vlog95.list:53-67](), [ivtest/regress-vlg.list:53-67]()

## Test Execution Flow

The execution process for tests follows a consistent pattern based on the test type.

```mermaid
flowchart TB
    Start["Test Runner"] --> ReadList["Read Test List"]
    ReadList --> ParseLine["Parse Test Entry"]
    ParseLine --> GetTestType["Determine Test Type"]
    
    GetTestType --> |"normal"| CompileNormal["Compile Test"]
    GetTestType --> |"CO/CN"| CompileOnly["Compile Test\nNo Execution"]
    GetTestType --> |"CE"| CompileExpectError["Compile\nExpect Errors"]
    GetTestType --> |"RE"| RunExpectError["Run\nExpect Errors"]
    GetTestType --> |"EF"| ExpectFail["Run\nExpect Failure"]
    GetTestType --> |"TE"| TranslateExpectError["Translate\nExpect Errors"]
    GetTestType --> |"NI"| SkipTest["Skip Test\n(Not Implemented)"]

    CompileNormal --> RunTest["Run Test"]
    RunTest --> CheckOutput["Check Output"]
    
    CompileOnly --> CheckCompile["Check Compilation"]
    CompileExpectError --> VerifyError["Verify Expected Errors"]
    RunExpectError --> VerifyRunError["Verify Runtime Errors"]
    ExpectFail --> VerifyFail["Verify Expected Failure"]
    TranslateExpectError --> VerifyTransError["Verify Translation Errors"]
    
    CheckOutput --> |"gold="| CompareGold["Compare\nwith Gold File"]
    CheckOutput --> |"unordered="| CompareUnordered["Compare with\nUnordered Gold"]
    CheckOutput --> |"diff="| CompareDiff["Compare\nFiles"]
    CheckOutput --> |"PASSED in output"| PassedOutput["Verify PASSED\nin Output"]
    
    CompareGold --> TestResult["Record Test Result"]
    CompareUnordered --> TestResult
    CompareDiff --> TestResult
    PassedOutput --> TestResult
    
    CheckCompile --> TestResult
    VerifyError --> TestResult
    VerifyRunError --> TestResult
    VerifyFail --> TestResult
    VerifyTransError --> TestResult
    SkipTest --> TestResult
```

Sources: [ivtest/regress-sv.list:28-49](), [ivtest/regress-vlg.list:28-49]()

## Gold File Validation

Many tests use gold files to validate their output. A gold file contains the expected output from a test, and the testing framework compares the actual output against this expected output.

There are three ways to compare outputs:

1. **Gold file comparison**: `gold=filename` - Direct comparison with expected output
2. **Unordered comparison**: `unordered=filename` - Compare allowing lines in any order
3. **File comparison**: `diff=filename1:filename2:skip_ln` - Compare two files, optionally skipping initial lines

Example of a gold file:
```
./ivltests/br_gh1182.v:3: error: Variable declaration in unnamed block requires SystemVerilog.
./ivltests/br_gh1182.v:4: error: Variable declaration in unnamed block requires SystemVerilog.
./ivltests/br_gh1182.v:8: error: Variable declaration in unnamed block requires SystemVerilog.
```

Sources: [ivtest/gold/br_gh1182.gold:1-4](), [ivtest/regress-sv.list:58-62]()

## Test Lists

The testing framework includes several test lists organized by language standard:

1. **regress-sv.list**: Tests for SystemVerilog (1800-2012)
2. **regress-vlog95.list**: Tests for Verilog-95 target
3. **regress-vlg.list**: Tests for standard Verilog (1364-2005)
4. **regress-fsv.list**: Tests that use forced SystemVerilog mode

These lists contain hundreds of tests covering various language features, edge cases, and potential bugs.

Sources: [ivtest/regress-sv.list:1-3](), [ivtest/regress-vlog95.list:1-3](), [ivtest/regress-vlg.list:1-3](), [ivtest/regress-fsv.list:1-3]()

## Test File Structure

Test files are typically self-contained Verilog or SystemVerilog modules that verify a specific feature or behavior. They generally follow a pattern of:

1. Setting up a test scenario
2. Executing the test
3. Validating the results
4. Outputting "PASSED" if successful, or an error message if not

```mermaid
classDiagram
    class "Test File" {
        + Module Definition
        + Test Setup
        + Test Execution
        + Result Validation
        + Pass/Fail Output
    }
    
    class "Validation Methods" {
        + Self-checking ($display)
        + Output Comparison (gold)
        + VCD/File Comparison (diff)
    }
    
    class "Test Categories" {
        + Language Features
        + Compiler Edge Cases
        + Simulation Behaviors
        + Bug Regression Tests
    }
    
    "Test File" --> "Validation Methods"
    "Test File" --> "Test Categories"
```

Example of a simple test structure:

```verilog
module test;
  // Test setup
  reg [7:0] data;
  
  // Test execution
  initial begin
    data = 8'hA5;
    
    // Result validation
    if (data === 8'hA5) begin
      $display("PASSED");
    end else begin
      $display("FAILED");
    end
  end
endmodule
```

Sources: [ivtest/ivltests/localparam_implicit.v:1-31](), [ivtest/ivltests/br_gh1182.v:1-12](), [ivtest/ivltests/sv_string8.v:3-43]()

## Test Case Examples

The testing framework includes various types of test cases:

### 1. Basic Feature Tests

These verify that basic Verilog and SystemVerilog features work correctly.

Example: Testing the `localparam` behavior in parameter lists
Sources: [ivtest/ivltests/localparam_implicit.v:1-31]()

### 2. Error Detection Tests

These verify that the compiler correctly identifies and reports errors.

Example: Detecting variable declarations in unnamed blocks (only allowed in SystemVerilog)
Sources: [ivtest/ivltests/br_gh1182.v:1-12](), [ivtest/gold/br_gh1182.gold:1-4]()

### 3. SystemVerilog Feature Tests

These verify SystemVerilog-specific features.

Examples:
- Class property shadowing: [ivtest/ivltests/sv_class_prop_shadow1.v:1-26](), [ivtest/ivltests/sv_class_prop_shadow2.v:1-29]()
- String handling: [ivtest/ivltests/sv_string8.v:1-44](), [ivtest/ivltests/sv_string9.v:1-34]()
- Static class properties: [ivtest/ivltests/sv_class_static_prop4.v:1-46]()

## Adding New Tests

To add a new test to the framework:

1. Create a Verilog test file that validates a specific feature or fixes a specific bug
2. Place the file in the appropriate directory (typically `ivltests/`)
3. Add an entry to the appropriate test list file
4. If using gold file validation, create a gold file with the expected output

Test entry format example:
```
my_new_test    normal    ivltests    gold=my_new_test.gold
```

For tests that expect errors:
```
my_error_test    CE    ivltests    gold=my_error_test.gold
```

Sources: [ivtest/regress-sv.list:70-74](), [ivtest/regress-vlog95.list:70-76]()

## Conclusion

The Icarus Verilog testing framework provides a comprehensive and flexible system for validating the correctness of the compiler and simulator. It supports different test types, validation methods, and language standards, making it a powerful tool for ensuring the quality and reliability of the Icarus Verilog implementation.

---

# Page: Expression Evaluation

# Expression Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dup_expr.cc](dup_expr.cc)
- [eval_tree.cc](eval_tree.cc)
- [net_expr.cc](net_expr.cc)
- [net_func_eval.cc](net_func_eval.cc)
- [t-dll-expr.cc](t-dll-expr.cc)
- [verinum.cc](verinum.cc)
- [verinum.h](verinum.h)

</details>



## Purpose and Scope

This page documents the expression evaluation system in Icarus Verilog, which is responsible for evaluating Verilog expressions both during compilation (for constant propagation and optimization) and during simulation. The system handles all types of expressions including constants, arithmetic operations, comparisons, ternary operations, concatenations, and function calls.

This document focuses specifically on the internal mechanisms for expression evaluation. For information about elaboration of expressions into the netlist, see [Middle-end: Elaboration and Netlist](#2.2).

## Expression Evaluation Overview

Expression evaluation in Icarus Verilog serves two key purposes:

1. **Compile-time constant folding**: Expressions with constant operands are evaluated during compilation to simplify the netlist.
2. **Function evaluation**: User-defined functions can be evaluated during compilation to compute constant results.

```mermaid
flowchart TD
    subgraph "Compile-Time Evaluation"
        A["NetExpr::eval_tree()"] --> B["Constant Folding"]
        B --> C["Optimized Netlist"]
    end
    
    subgraph "Function Evaluation"
        D["NetFuncDef::evaluate_function()"] --> E["Context Creation"]
        E --> F["Statement Execution"]
        F --> G["Result Extraction"]
    end
    
    subgraph "Runtime Simulation"
        H["VVP Runtime"] --> I["Expression Execution"]
    end
```

Sources: [eval_tree.cc:34-37](), [net_func_eval.cc:58-162]()

## Expression Class Hierarchy

Expressions in Icarus Verilog are represented by a hierarchy of classes derived from `NetExpr`, each handling different types of expressions.

```mermaid
classDiagram
    class NetExpr {
        +unsigned width_
        +bool signed_flag_
        +ivl_type_t net_type_
        +eval_tree()
        +dup_expr()
        +expr_width()
        +has_sign()
    }
    
    NetExpr <|-- NetEConst
    NetExpr <|-- NetECReal
    NetExpr <|-- NetESelect
    NetExpr <|-- NetETernary
    NetExpr <|-- NetEBinary
    NetExpr <|-- NetEUnary
    NetExpr <|-- NetESignal
    NetExpr <|-- NetEConcat
    NetExpr <|-- NetESFunc
    NetExpr <|-- NetEUFunc
    
    NetEBinary <|-- NetEBAdd
    NetEBinary <|-- NetEBBits
    NetEBinary <|-- NetEBComp
    NetEBinary <|-- NetEBDiv
    NetEBinary <|-- NetEBLogic
    NetEBinary <|-- NetEBMult
    NetEBinary <|-- NetEBPow
    NetEBinary <|-- NetEBShift
    
    class NetEConst {
        +verinum value_
    }
    
    class NetECReal {
        +verireal value_
    }
    
    class NetEBinary {
        +char op_
        +NetExpr* left_
        +NetExpr* right_
    }
```

Sources: [net_expr.cc:33-556](), [dup_expr.cc:29-327]()

## The Value System

Values in Icarus Verilog are primarily represented by the `verinum` class, which handles 4-state logic values (0, 1, x, z).

```mermaid
classDiagram
    class verinum {
        +enum V {V0, V1, Vx, Vz}
        +V* bits_
        +unsigned nbits_
        +bool has_len_
        +bool has_sign_
        +V get(unsigned idx)
        +V set(unsigned idx, V val)
        +bool is_defined()
        +unsigned as_unsigned()
        +signed long as_long()
        +double as_double()
        +string as_string()
    }
```

The `verinum` class provides:

- 4-state logic value storage (0, 1, x, z)
- Numeric conversions (to/from integers, reals, strings)
- Arithmetic and logical operations
- Size manipulation (padding, casting, trimming)

Sources: [verinum.h:37-178](), [verinum.cc:49-578]()

## Constant Expression Evaluation

The `eval_tree()` method is the central mechanism for constant folding during compilation. Each expression type implements its own version of this method:

```mermaid
flowchart TD
    A["NetExpr::eval_tree()"] --> B{"Expression Type?"}
    B -->|"NetEBinary"| C["Evaluate operands"]
    C --> D["Perform operation"]
    D --> E["Return result"]
    
    B -->|"NetEConst"| F["Return self"]
    
    B -->|"NetETernary"| G["Evaluate condition"]
    G -->|"true"| H["Evaluate true branch"]
    G -->|"false"| I["Evaluate false branch"]
    G -->|"x/z"| J["Merge branches"]
    
    B -->|"NetEUnary"| K["Evaluate operand"]
    K --> L["Apply operation"]
    
    B -->|"NetEConcat"| M["Evaluate each part"]
    M --> N["Concatenate results"]
```

The `eval_tree()` method:

1. Recursively evaluates operands where applicable
2. Performs the operation if all operands are constants
3. Returns a new constant expression with the result, or null if evaluation is not possible

Sources: [eval_tree.cc:34-1337]()

### Binary Operation Evaluation

Binary operations (arithmetic, logical, comparison) are evaluated by:

1. Evaluating the left and right operands
2. If both operands evaluate to constants, computing the result
3. Returning a new constant expression or null if evaluation is not possible

For example, addition (`NetEBAdd`) is evaluated as:

```
NetExpr* NetEBAdd::eval_tree()
{
    eval_expr(left_);
    eval_expr(right_);

    // First try to elaborate the expression completely.
    NetExpr*res = eval_arguments_(left_,right_);
    if (res != 0) return res;

    // If the expression type is real, then do not attempt the
    // following alternative processing.
    if (expr_type() == IVL_VT_REAL)
        return 0;

    // Try to optimize by combining constant values
    // ...
}
```

Sources: [eval_tree.cc:94-240]()

### Comparison Operation Evaluation

Comparison operations (equal, not equal, greater than, etc.) are handled by the `NetEBComp` class, with special care taken for:

- Signed vs. unsigned comparisons
- Equality vs. case equality
- Real number comparisons
- Handling of x and z values

For example, equality comparison:

```
NetEConst* NetEBComp::eval_eqeq_(bool ne_flag, const NetExpr*le, const NetExpr*re) const
{
    if (le->expr_type() == IVL_VT_REAL ||
        re->expr_type() == IVL_VT_REAL)
        return eval_eqeq_real_(ne_flag, le, re);

    const NetEConst*lc = dynamic_cast<const NetEConst*>(le);
    const NetEConst*rc = dynamic_cast<const NetEConst*>(re);
    if (lc == 0 || rc == 0) return 0;

    const verinum&lv = lc->value();
    const verinum&rv = rc->value();

    // ... equality comparison logic ...
}
```

Sources: [eval_tree.cc:535-691]()

### Ternary Operation Evaluation

The ternary conditional operator (`cond ? true_expr : false_expr`) is evaluated by:

1. Evaluating the condition expression
2. If the condition is constant 1, evaluating and returning the true expression
3. If the condition is constant 0, evaluating and returning the false expression
4. If the condition is x/z, attempting to merge the true and false expressions

Sources: [eval_tree.cc:1242-1582]()

## Function Expression Evaluation

The function evaluation system executes user-defined functions during compilation to produce constant results. This is handled by `NetFuncDef::evaluate_function()`.

```mermaid
flowchart TD
    A["NetFuncDef::evaluate_function()"] --> B["Create context map"]
    B --> C["Load input arguments"]
    C --> D["Find local variables"]
    D --> E["Initialize variables"]
    E --> F["Execute function body"]
    F --> G["Extract result"]
    G --> H["Clean up context"]
```

The function evaluation process:

1. Creates a context map to store variable values
2. Loads function arguments into the context
3. Identifies local variables within the function scope
4. Executes variable initializations
5. Executes the function body statement by statement
6. Extracts the function result (named after the function)
7. Cleans up the context

Sources: [net_func_eval.cc:58-162]()

### Statement Execution

Function statements are executed by calling their `evaluate_function()` methods, which interpret the statement semantics within the given context. Different statement types have specialized execution logic:

- **Assignments**: Update variable values in the context
- **Conditionals**: Evaluate the condition and execute the appropriate branch
- **Loops**: Repeatedly execute the body until the condition is false
- **Blocks**: Execute statements in sequence, potentially with a local scope
- **Case statements**: Evaluate the expression and match it against case items

Sources: [net_func_eval.cc:439-1042]()

## Expression Evaluation During Simulation

During simulation, expression evaluation is performed by the VVP runtime engine rather than the NetExpr classes. The compiled expressions are translated into VVP instructions which are then executed by the runtime.

```mermaid
flowchart TD
    A["Compiled Expression"] --> B["VVP Code Generation"]
    B --> C["VVP Instructions"]
    C --> D["VVP Runtime Execution"]
    D --> E["Expression Result"]
```

The `t-dll-expr.cc` file handles translation of NetExpr objects into a format usable by the VVP runtime.

Sources: [t-dll-expr.cc:39-706]()

## Expression Types and Their Evaluation

The table below summarizes the main expression types and their evaluation approaches:

| Expression Type | Class | Evaluation Method |
|----------------|-------|-------------------|
| Constant | NetEConst | Returns self |
| Real Constant | NetECReal | Returns self |
| Addition/Subtraction | NetEBAdd | Adds/subtracts operand values |
| Multiplication | NetEBMult | Multiplies operand values |
| Division/Modulo | NetEBDiv | Divides operand values or computes remainder |
| Bitwise Operations | NetEBBits | Performs AND, OR, XOR operations |
| Comparison | NetEBComp | Compares values with equality or relational operators |
| Shifts | NetEBShift | Performs left or right shifts |
| Logical Operations | NetEBLogic | Performs && || operations with short-circuit |
| Concatenation | NetEConcat | Joins bit values from operands |
| Selection | NetESelect | Extracts bit slice from operand |
| Ternary | NetETernary | Selects between branches based on condition |
| Signal | NetESignal | References a net value |
| System Function | NetESFunc | Calls a system function |
| User Function | NetEUFunc | Calls a user-defined function |

Sources: [eval_tree.cc:34-1337](), [net_expr.cc:33-556]()

## Optimizations in Expression Evaluation

The expression evaluation system incorporates several optimizations:

1. **Short-circuit evaluation**: For logical operations, if the left operand determines the result, the right operand is not evaluated
2. **Constant propagation**: Expressions with constant operands are evaluated at compile time
3. **Expression simplification**: Complex expressions with constant sub-expressions are simplified
4. **Pattern-based optimizations**: Specific patterns like `(a + 2) - 1` are recognized and optimized to `a + 1`

For example, in addition/subtraction, there's specific optimization for expressions like `(a + b) + c` → `a + (b + c)`:

```
// The expression has not evaluated to a constant. Let's still
// try to optimize by trying to combine a right constant value
// with the right constant value of a sub-expression add. For
// example, the expression (a + 2) - 1 can be rewritten as a + 1.

NetEBAdd*se = dynamic_cast<NetEBAdd*>(left_);
NetEConst*lc = se? dynamic_cast<NetEConst*>(se->right_) : NULL;
NetEConst*rc = dynamic_cast<NetEConst*>(right_);

if (lc != 0 && rc != 0) {
    // ... optimization logic ...
}
```

Sources: [eval_tree.cc:150-197]()

## Value Handling and Type Conversions

The evaluation system handles type conversions between different value types:

- Integer to real
- Real to integer
- Signed to unsigned
- Different bit widths
- Handling of x and z values

For example, when evaluating real arithmetic, the `get_real_arguments()` function extracts real values from expressions:

```
static bool get_real_arguments(const NetExpr*le, const NetExpr*re,
                               double&lval, double&rval)
{
    verireal val;

    if (!get_real_arg_(le, val)) return false;
    lval = val.as_double();

    if (!get_real_arg_(re, val)) return false;
    rval = val.as_double();

    return true;
}
```

Sources: [eval_tree.cc:80-91](), [verinum.cc:459-554]()

## Debug Support

The expression evaluation system includes debug support to trace the evaluation process:

```
static void eval_debug(const NetExpr*expr, NetExpr*res, bool is_real)
{
    if (res != 0) {
        res->set_line(*expr);
        if (debug_eval_tree) {
            cerr << expr->get_fileline() << ": debug: Evaluated";
            if (is_real) cerr << " (real)";
            cerr << ": " << *expr << " --> " << *res << endl;
        }
    }
}
```

When `debug_eval_tree` is enabled, the system prints detailed information about each evaluation step.

Sources: [eval_tree.cc:39-49]()