<!-- source: DeepWiki mcp.deepwiki.com · repo steveicarus/iverilog · page 1 Overview · fetched 2026-11-19 -->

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

