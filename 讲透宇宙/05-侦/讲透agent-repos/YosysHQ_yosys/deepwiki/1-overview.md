<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/source/code_examples/fifo/fifo.libmap](docs/source/code_examples/fifo/fifo.libmap)
- [docs/source/code_examples/fifo/fifo.ys](docs/source/code_examples/fifo/fifo.ys)
- [docs/source/code_examples/fifo/fifo_map.ys](docs/source/code_examples/fifo/fifo_map.ys)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting_started/example_synth.rst](docs/source/getting_started/example_synth.rst)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [docs/source/getting_started/scripting_intro.rst](docs/source/getting_started/scripting_intro.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.rst](docs/source/introduction.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [docs/source/using_yosys/more_scripting/interactive_investigation.rst](docs/source/using_yosys/more_scripting/interactive_investigation.rst)
- [docs/source/using_yosys/more_scripting/selections.rst](docs/source/using_yosys/more_scripting/selections.rst)
- [docs/source/using_yosys/synthesis/cell_libs.rst](docs/source/using_yosys/synthesis/cell_libs.rst)
- [docs/source/using_yosys/synthesis/extract.rst](docs/source/using_yosys/synthesis/extract.rst)
- [docs/source/using_yosys/synthesis/fsm.rst](docs/source/using_yosys/synthesis/fsm.rst)
- [docs/source/using_yosys/synthesis/memory.rst](docs/source/using_yosys/synthesis/memory.rst)
- [docs/source/using_yosys/synthesis/opt.rst](docs/source/using_yosys/synthesis/opt.rst)
- [docs/source/using_yosys/synthesis/proc.rst](docs/source/using_yosys/synthesis/proc.rst)
- [docs/source/yosys_internals/extending_yosys/extensions.rst](docs/source/yosys_internals/extending_yosys/extensions.rst)
- [docs/source/yosys_internals/flow/control_and_data.rst](docs/source/yosys_internals/flow/control_and_data.rst)
- [docs/source/yosys_internals/flow/overview.rst](docs/source/yosys_internals/flow/overview.rst)
- [docs/source/yosys_internals/flow/verilog_frontend.rst](docs/source/yosys_internals/flow/verilog_frontend.rst)
- [docs/source/yosys_internals/formats/rtlil_rep.rst](docs/source/yosys_internals/formats/rtlil_rep.rst)
- [docs/source/yosys_internals/techmap.rst](docs/source/yosys_internals/techmap.rst)
- [kernel/driver.cc](kernel/driver.cc)
- [kernel/log.cc](kernel/log.cc)
- [kernel/log.h](kernel/log.h)
- [kernel/register.cc](kernel/register.cc)
- [kernel/register.h](kernel/register.h)
- [kernel/yosys.cc](kernel/yosys.cc)
- [kernel/yosys.h](kernel/yosys.h)
- [passes/cmds/design.cc](passes/cmds/design.cc)
- [passes/cmds/logger.cc](passes/cmds/logger.cc)
- [passes/cmds/select.cc](passes/cmds/select.cc)
- [techlibs/common/.gitignore](techlibs/common/.gitignore)
- [techlibs/common/cellhelp.py](techlibs/common/cellhelp.py)
- [techlibs/common/gen_fine_ffs.py](techlibs/common/gen_fine_ffs.py)
- [techlibs/common/simcells.v](techlibs/common/simcells.v)

</details>



Yosys (Yosys Open SYnthesis Suite) is an open-source RTL (Register Transfer Level) synthesis framework that enables the transformation of hardware description language (HDL) code into optimized gate-level netlists for implementation on various hardware targets. This document provides a high-level overview of the Yosys architecture, major components, and workflow.

## Purpose and Scope

Yosys serves as a comprehensive framework for RTL synthesis with extensive support for Verilog-2005 and a modular architecture that can be extended for various application domains [README.md:1-11](). It provides a collection of algorithms implemented as "passes" that can be combined to create custom synthesis flows. This overview introduces the main architectural components and how they interact within the system.

For details about building and installing Yosys, see [Build System](#1.2). For a deeper exploration of specific components, refer to the corresponding sections in [Core Framework](#2) and its subsections.

## Architecture Overview

Yosys is structured as a modular system with several key subsystems working together to transform HDL input into synthesized outputs.

```mermaid
flowchart TD
    HDL["HDL Input Files"] --> Frontend["Frontend Subsystem"]
    
    subgraph Frontend["Frontend Subsystem"]
        Parser["kernel/register.h: Frontend"] --> AST["Abstract Syntax Tree"]
        AST --> RTLIL_Gen["RTLIL Generation"]
    end
    
    Frontend --> RTLIL["RTLIL Representation"]
    
    subgraph RTLIL["RTLIL Representation"]
        Design["kernel/yosys.h: yosys_design"]
        Module["kernel/rtlil.h: Module"]
        Cell["kernel/rtlil.h: Cell"]
        Wire["kernel/rtlil.h: Wire"]
        SigSpec["kernel/rtlil.h: SigSpec"]
    end
    
    RTLIL --> Passes["Pass Subsystem"]
    
    subgraph Passes["Pass Subsystem"]
        Proc["Process Handling"]
        Opt["Optimization"]
        Techmap["Technology Mapping"]
        Synth["Synthesis"]
    end
    
    Passes --> RTLIL
    
    RTLIL --> Backend["Backend Subsystem"]
    
    subgraph Backend["Backend Subsystem"]
        BLIF["BLIF Writer"]
        Verilog["Verilog Writer"]
        JSON["JSON Writer"]
        EDIF["EDIF Writer"]
        CXXRTL["C++ Simulation"]
    end
    
    Backend --> OutputFiles["Output Files"]
```

**Diagram: High-level Yosys Architecture**

Sources: [kernel/yosys.h:40-45](), [kernel/register.h:163-195](), [README.md:1-11]()

### Core Components

Yosys consists of several main components that work together:

1.  **Frontend System** - Parses HDL code (Verilog, SystemVerilog, etc.) and converts it into RTLIL representation [kernel/register.h:163-182]().
2.  **RTLIL (Register Transfer Level Intermediate Language)** - The internal data structure representing designs [kernel/yosys.h:26-27]().
3.  **Pass System** - Modular algorithms that transform the design [kernel/register.h:77-141]().
4.  **Backend System** - Outputs the processed design in various formats [kernel/register.h:184-195]().

```mermaid
classDiagram
    class Design {
        +modules: dict~IdString, Module*~
        +selection_stack: vector~Selection~
        +add(Module*)
        +remove(Module*)
    }
    
    class Module {
        +name: IdString
        +cells: dict~IdString, Cell*~
        +wires: dict~IdString, Wire*~
        +processes: dict~IdString, Process*~
    }
    
    class Cell {
        +name: IdString
        +type: IdString
        +connections: dict~IdString, SigSpec~
    }
    
    class Pass {
        +pass_name: string
        +short_help: string
        +execute(args, design)
    }
    
    class Frontend {
        +frontend_name: string
        +execute(f, filename, args, design)
    }
    
    class Backend {
        +backend_name: string
        +execute(f, filename, args, design)
    }
    
    Design "1" *-- "many" Module : kernel/yosys.h: yosys_design
    Module "1" *-- "many" Cell
    Pass <|-- Frontend : kernel/register.h: Frontend
    Pass <|-- Backend : kernel/register.h: Backend
```

**Diagram: RTLIL Core Data Structures and Pass System**

Sources: [kernel/yosys.h:64-66](), [kernel/register.h:77-195]()

## Workflow

The typical Yosys workflow involves reading HDL files, transforming them through a series of passes, and writing out the results. Users interact with the design via `run_pass`, `run_frontend`, and `run_backend` APIs [kernel/yosys.h:74-76]().

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Frontend System
    participant RTLIL as kernel/yosys.h: yosys_design
    participant Pass as kernel/register.h: Pass
    participant Backend as Backend System
    
    User->>Frontend: run_frontend("input.v", "verilog")
    Frontend->>RTLIL: Parse and convert
    
    User->>Pass: run_pass("hierarchy -top top")
    Pass->>RTLIL: Set hierarchy
    
    User->>Pass: run_pass("proc")
    Pass->>RTLIL: Convert processes to cells
    
    User->>Pass: run_pass("opt")
    Pass->>RTLIL: Optimize design
    
    User->>Backend: run_backend("output.v", "verilog")
    RTLIL->>Backend: Provide design
    Backend->>User: Return output file
```

**Diagram: Typical Yosys Synthesis Flow**

Sources: [README.md:145-175](), [kernel/yosys.h:74-76]()

## Command Structure

Yosys can be used in interactive mode, script mode, or command-line mode. The entry point for these modes is managed in `kernel/driver.cc` [kernel/driver.cc:184-210]().

| Mode | Description | Example |
|------|-------------|---------|
| Interactive | User enters commands one at a time via shell [kernel/yosys.h:77]() | `yosys> read_verilog input.v` |
| Script | Commands are read from a script file | `yosys synth.ys` [README.md:177-185]() |
| Command-line | Commands are specified as arguments via `-p` [kernel/driver.cc:229]() | `yosys -p "synth; write_verilog output.v"` |

Sources: [kernel/driver.cc:184-238](), [kernel/yosys.h:74-77]()

## Pass System

The pass system is the core mechanism for transformations. Each pass is registered in a global registry `pass_register` [kernel/register.cc:41]().

*   **Registration**: Passes are queued and then registered during initialization [kernel/register.cc:72-89]().
*   **Execution**: The `execute` method is called after `pre_execute` sets up timing and logging [kernel/register.cc:114-123]().
*   **Types**: Specific structures exist for `Frontend`, `Backend`, and `ScriptPass` (which executes a sequence of other passes) [kernel/register.h:143-195]().

Sources: [kernel/register.cc:37-134](), [kernel/register.h:77-195]()

## Key Features

-   **Extensive Verilog Support**: Verilog-2005 support and RTLIL intermediate representation [README.md:4-6]().
-   **Modular Architecture**: Extensible C++ codebase with a plugin system [README.md:8-11](), [kernel/yosys.h:91-97]().
-   **Synthesis Algorithms**: Includes passes for FSM extraction, memory mapping, and technology mapping [README.md:195-207]().
-   **Integration**: Optional support for TCL, Python (PyOsys), and ABC logic optimization [Makefile:10-11, 30]().

Sources: [README.md:1-15](), [Makefile:9-40]()

## Environment and Integration

Yosys can be used as a standalone executable, a library (`ENABLE_LIBYOSYS`), or a Python module (`ENABLE_PYOSYS`) [Makefile:24, 30](). It utilizes `yosys_share_dirname` to locate technology libraries and `yosys_abc_executable` for logic optimization [kernel/yosys.h:99-100]().

Sources: [Makefile:24-32](), [kernel/yosys.h:99-100](), [kernel/yosys.cc:109-110]()

## Initialization and Shutdown

The lifecycle of a Yosys process is managed by:
1.  `yosys_setup()`: Initializes the global `IdString` pool, registers passes, and creates the initial `yosys_design` [kernel/yosys.cc:235-265]().
2.  `yosys_shutdown()`: Cleans up the design and de-registers components [kernel/yosys.cc:285-300]().

Sources: [kernel/yosys.cc:235-300](), [kernel/yosys.h:52-58]()

For architectural details, see [Architecture](#1.1). For compilation instructions, see [Build System](#1.2).

---

