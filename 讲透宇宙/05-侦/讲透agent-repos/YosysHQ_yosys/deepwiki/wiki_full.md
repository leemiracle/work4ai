# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.md](README.md)
- [backends/verilog/verilog_backend.cc](backends/verilog/verilog_backend.cc)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [kernel/celledges.cc](kernel/celledges.cc)
- [kernel/celledges.h](kernel/celledges.h)
- [kernel/celltypes.h](kernel/celltypes.h)
- [kernel/consteval.h](kernel/consteval.h)
- [kernel/driver.cc](kernel/driver.cc)
- [kernel/log.cc](kernel/log.cc)
- [kernel/log.h](kernel/log.h)
- [kernel/register.cc](kernel/register.cc)
- [kernel/register.h](kernel/register.h)
- [kernel/rtlil.cc](kernel/rtlil.cc)
- [kernel/rtlil.h](kernel/rtlil.h)
- [kernel/satgen.cc](kernel/satgen.cc)
- [kernel/satgen.h](kernel/satgen.h)
- [kernel/yosys.cc](kernel/yosys.cc)
- [kernel/yosys.h](kernel/yosys.h)
- [passes/cmds/design.cc](passes/cmds/design.cc)
- [passes/cmds/logger.cc](passes/cmds/logger.cc)
- [passes/cmds/select.cc](passes/cmds/select.cc)
- [passes/sat/eval.cc](passes/sat/eval.cc)
- [passes/sat/freduce.cc](passes/sat/freduce.cc)
- [passes/sat/sat.cc](passes/sat/sat.cc)
- [passes/techmap/simplemap.cc](passes/techmap/simplemap.cc)
- [passes/techmap/simplemap.h](passes/techmap/simplemap.h)
- [passes/techmap/techmap.cc](passes/techmap/techmap.cc)
- [passes/tests/test_cell.cc](passes/tests/test_cell.cc)
- [techlibs/common/.gitignore](techlibs/common/.gitignore)
- [techlibs/common/cellhelp.py](techlibs/common/cellhelp.py)
- [techlibs/common/gen_fine_ffs.py](techlibs/common/gen_fine_ffs.py)
- [techlibs/common/simcells.v](techlibs/common/simcells.v)
- [techlibs/common/simlib.v](techlibs/common/simlib.v)
- [techlibs/common/techmap.v](techlibs/common/techmap.v)

</details>



This document describes the high-level architecture of Yosys (Yosys Open SYnthesis Suite), focusing on its core components, data structures, and execution flow. It provides a technical overview of how Yosys transforms hardware description language (HDL) input into synthesized netlists.

## Core Architecture Overview

Yosys employs a modular architecture organized around a central intermediate representation (**RTLIL**) with transformation passes that manipulate this representation. The synthesis process involves parsing HDL code, transforming it through various optimization passes, mapping to target technologies, and generating output files.

Title: Yosys High-Level Data Flow
```mermaid
flowchart TD
    InputHDL["HDL Files"] --> Frontend["Frontends"]
    Frontend --> RTLILRep["RTLIL Representation"]
    RTLILRep --> Passes["Transformation Passes"]
    Passes --> RTLILRep
    RTLILRep --> Backend["Backends"]
    Backend --> OutputFiles["Output Files"]
    
    PassRegistry["Pass Registry"] --> Passes
    
    subgraph "Core Framework"
        RTLILRep
        PassMgr["Pass Manager"]
        Design["Global Design"]
        HashLib["Hash Library"]
    end
```
Sources: [kernel/yosys.h:20-102](), [kernel/driver.cc:188-237](), [kernel/yosys.cc:80-100]()

### Main System Components

The Yosys architecture consists of these primary components:

1.  **RTLIL Representation**: The central data structure that represents hardware designs.
2.  **Pass System**: Framework for registering and executing transformations.
3.  **Frontends**: Parse HDL (Verilog, RTLIL, JSON, etc.) and convert to RTLIL.
4.  **Backends**: Convert RTLIL to output formats (Verilog, BLIF, EDIF, SMT2, etc.).
5.  **Core Library**: Common utilities including hashing (`hashlib`), logging, and cell type management.

Title: Bridge: Architecture Names to Code Entities
```mermaid
classDiagram
    Pass <|-- Frontend
    Pass <|-- Backend
    Pass --> RTLIL_Design
    RTLIL_Design o-- "0..*" RTLIL_Module
    RTLIL_Module o-- "0..*" RTLIL_Cell
    RTLIL_Module o-- "0..*" RTLIL_Wire
    
    class Pass {
        <<kernel/register.h>>
        +string pass_name
        +execute(vector~string~ args, Design* design)
        +help()
        +call(Design*, string command)
    }
    
    class RTLIL_Design {
        <<kernel/rtlil.h>>
        +dict~IdString, Module*~ modules
        +Selection selection_stack
    }

    class RTLIL_Module {
        <<kernel/rtlil.h>>
        +dict~IdString, Wire*~ wires
        +dict~IdString, Cell*~ cells
    }
```
Sources: [kernel/yosys.cc:183-212](), [kernel/register.h:28-75](), [kernel/rtlil.h:107-120]()

## System Initialization

Yosys initializes its core components in `yosys_setup()` [kernel/yosys.cc:235-266](). This function prepares the environment for synthesis by:
1.  **IdString Prepopulation**: Ensuring the global identifier table is ready [kernel/rtlil.cc:57-67]().
2.  **Pass Registration**: Invoking `Pass::init_register()` to populate the `pass_register` [kernel/register.cc:79-89]().
3.  **Design Creation**: Initializing the global `yosys_design` object [kernel/yosys.cc:264]().

Title: Initialization Sequence
```mermaid
sequenceDiagram
    participant Main as "main() in kernel/driver.cc"
    participant Setup as "yosys_setup() in kernel/yosys.cc"
    participant PassReg as "Pass::init_register() in kernel/register.cc"
    participant Design as "RTLIL::Design"
    
    Main->>Setup: Call yosys_setup()
    Setup->>PassReg: Initialize pass registry
    PassReg-->>Setup: All passes registered
    Setup->>Design: Create global design object (yosys_design)
    Note over Setup: Initialize IDs, hash system
    Setup-->>Main: Initialization complete
```
Sources: [kernel/yosys.cc:235-266](), [kernel/driver.cc:99-101](), [kernel/register.cc:79-89]()

## RTLIL Representation

RTLIL (Register Transfer Level Intermediate Language) is the core data structure. It is a hierarchical representation where a `Design` contains `Modules`, which in turn contain `Wires`, `Cells`, and `Processes`.

*   **IdString**: A unique identifier for design objects, implemented as an index into a global string table to allow for fast $O(1)$ comparisons [kernel/rtlil.h:129-160]().
*   **SigSpec**: A signal specification representing a collection of bits. It can consist of constant values (`State`) or chunks of wires [kernel/rtlil.h:116]().
*   **Cell**: Represents an instance of a primitive (e.g., `$and`, `$dff`) or another module [kernel/rtlil.h:111]().

Sources: [kernel/rtlil.h:31-127](), [kernel/rtlil.cc:39-130]()

## Pass System and Execution Flow

Yosys transformations are implemented as **Passes**. Each pass is a class derived from `Pass` that implements the `execute` method [kernel/register.h:63-75]().

Title: Bridge: Command Execution to Code Entities
```mermaid
flowchart TD
    CmdLine["Command String (e.g. 'opt; techmap')"] --> PassCall["Pass::call() in kernel/register.cc"]
    PassCall --> Lookup["pass_register lookup"]
    Lookup --> PreExec["Pass::pre_execute()"]
    PreExec --> Execute["Pass::execute() in specific pass (e.g. techmap.cc)"]
    Execute --> PostExec["Pass::post_execute()"]
    
    subgraph "Execution Context"
        Execute --> DesignPtr["yosys_design (RTLIL::Design*)"]
    end
```
Sources: [kernel/register.cc:209-274](), [kernel/register.h:37-42]()

### Technology Mapping
The `techmap` pass is a critical architectural component that bridges abstract RTLIL cells to technology-specific primitives. It uses Verilog files as "map files" to define transformations [passes/techmap/techmap.cc:63-142]().

## Logging and Debugging

Yosys uses a centralized logging system defined in `kernel/log.h`.
*   **`log()`**: Standard output for synthesis progress [kernel/log.h:138-143]().
*   **`log_error()`**: Reports a fatal error and typically terminates execution [kernel/log.h:190-194]().
*   **`log_warning()`**: Reports non-fatal issues [kernel/log.h:154-157]().

Title: Logging Architecture
```mermaid
flowchart TD
    LogCall["log_warning() / log_error()"] --> LogFmt["log_formatted_* in kernel/log.cc"]
    LogFmt --> Destinations["Output Destinations"]
    
    subgraph Destinations
        Files["log_files (FILE*)"]
        Streams["log_streams (ostream*)"]
        Scratchpad["design->scratchpad"]
    end
```
Sources: [kernel/log.h:98-116](), [kernel/log.cc:41-67](), [kernel/log.cc:161-170]()

## External Integration

Yosys frequently interacts with external tools, most notably **ABC** for logic optimization.
*   **`yosys_abc_executable`**: A string variable holding the path to the ABC binary [kernel/yosys.cc:110]().
*   **`run_command()`**: A utility to spawn sub-processes and capture output [kernel/yosys.cc:183-211]().

Sources: [kernel/yosys.cc:109-111](), [kernel/yosys.cc:183-211](), [Makefile:202-204]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build-env/action.yml](.github/actions/setup-build-env/action.yml)
- [.github/actions/setup-iverilog/action.yml](.github/actions/setup-iverilog/action.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/extra-builds.yml](.github/workflows/extra-builds.yml)
- [.github/workflows/prepare-docs.yml](.github/workflows/prepare-docs.yml)
- [.github/workflows/source-vendor.yml](.github/workflows/source-vendor.yml)
- [.github/workflows/test-build.yml](.github/workflows/test-build.yml)
- [.github/workflows/test-compile.yml](.github/workflows/test-compile.yml)
- [.github/workflows/test-sanitizers.yml](.github/workflows/test-sanitizers.yml)
- [.github/workflows/test-verific.yml](.github/workflows/test-verific.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/wheels/_run_cibw_linux.py](.github/workflows/wheels/_run_cibw_linux.py)
- [.github/workflows/wheels/cibw_before_build.sh](.github/workflows/wheels/cibw_before_build.sh)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [Brewfile](Brewfile)
- [CHANGELOG](CHANGELOG)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [docs/source/using_yosys/pyosys.rst](docs/source/using_yosys/pyosys.rst)
- [kernel/driver.cc](kernel/driver.cc)
- [kernel/log.cc](kernel/log.cc)
- [kernel/log.h](kernel/log.h)
- [kernel/register.cc](kernel/register.cc)
- [kernel/register.h](kernel/register.h)
- [kernel/yosys.cc](kernel/yosys.cc)
- [kernel/yosys.h](kernel/yosys.h)
- [misc/create_vcxsrc.sh](misc/create_vcxsrc.sh)
- [passes/cmds/design.cc](passes/cmds/design.cc)
- [passes/cmds/logger.cc](passes/cmds/logger.cc)
- [passes/cmds/select.cc](passes/cmds/select.cc)
- [passes/memory/memlib.cc](passes/memory/memlib.cc)
- [passes/memory/memlib.h](passes/memory/memlib.h)
- [passes/memory/memlib.md](passes/memory/memlib.md)
- [setup.py](setup.py)
- [techlibs/common/.gitignore](techlibs/common/.gitignore)
- [techlibs/common/cellhelp.py](techlibs/common/cellhelp.py)
- [techlibs/common/gen_fine_ffs.py](techlibs/common/gen_fine_ffs.py)
- [techlibs/common/simcells.v](techlibs/common/simcells.v)

</details>



This document provides a comprehensive overview of the Yosys build system, detailing the configuration, compilation, and installation processes. The build system is based on a highly customizable GNU Makefile that supports multiple platforms, compiler configurations, and optional features.

## Overview of the Build System

Yosys uses a GNU Make-based build system that provides extensive configuration options through Makefile variables. The build system is designed to be flexible, allowing compilation on various platforms with different feature sets. It handles dependency detection, compilation of core kernel files, bundled libraries (like ABC), and the installation of binaries and shared data.

### Build Process Flow

```mermaid
flowchart TB
    subgraph "Build Configuration"
        Config["Configuration Settings\n(CONFIG, ENABLE_*)"]
        PlatformConfig["Platform-Specific Settings\n(OS Detection)"]
        DependencyDetection["Dependency Detection\n(pkg-config, brew, port)"]
    end

    subgraph "Build Process"
        GenVer["Generate Version Info\n(kernel/version_*.cc)"]
        CompileObjects["Compile Objects\n(.cc → .o)"]
        CompileABC["Compile Bundled ABC\n(yosys-abc)"]
        LinkTargets["Link Targets\n(yosys, yosys-config, libyosys.so)"]
        InstallFiles["Install Files\n(PREFIX/bin, PREFIX/share)"]
    end

    subgraph "Test System"
        UnitTests["Unit Tests\n(tests/unit)"]
        VanillaTests["Vanilla Tests\n(make vanilla-test)"]
        ArchTests["Architecture Tests"]
    end

    Config --> CompileObjects
    PlatformConfig --> CompileObjects
    DependencyDetection --> CompileObjects
    GenVer --> CompileObjects
    CompileObjects --> CompileABC
    CompileABC --> LinkTargets
    LinkTargets --> InstallFiles
    LinkTargets --> UnitTests
    LinkTargets --> VanillaTests
    LinkTargets --> ArchTests
```

Sources: [Makefile:1-1104](), [Makefile:100-112](), [Makefile:198-199](), [Makefile:725-775]()

## Key Configuration Variables

The Yosys build system is controlled through a set of variables defined in the `Makefile` or passed via the command line. These variables are often persisted in a `Makefile.conf` file for consistent builds.

| Variable | Description | Default |
|----------|-------------|---------|
| `CONFIG` | Compiler/platform configuration (e.g., `clang`, `gcc`, `msys2-64`) | `none` |
| `ENABLE_TCL` | Enable TCL scripting and SDC support | `1` |
| `ENABLE_ABC` | Enable integration with the ABC synthesis tool | `1` |
| `ENABLE_PLUGINS` | Enable support for loading external `.so` plugins | `1` |
| `ENABLE_READLINE`| Enable command line editing and history via GNU Readline | `1` |
| `ENABLE_PYOSYS` | Enable Python bindings (PyOsys) and embedded Python | `0` |
| `ENABLE_VERIFIC` | Enable integration with commercial Verific parsers | `0` |
| `ENABLE_DEBUG` | Disable optimizations (`-O0`) and enable debug symbols | `0` |
| `PREFIX` | Base directory for installation | `/usr/local` |
| `CXXSTD` | C++ standard version to use | `c++17` |

Sources: [Makefile:2-48](), [Makefile:70-78](), [Makefile:106-107]()

## Compiler and Platform Configurations

Yosys supports several predefined configurations selected via the `CONFIG` variable. These configurations override default `CXXFLAGS` and `LDFLAGS`.

```mermaid
flowchart LR
    ConfigVar["CONFIG Variable"]
    
    subgraph "Target Configurations"
        ClangConf["clang\n(LLVM Clang)"]
        GCCConf["gcc\n(GNU Compiler)"]
        MSYSConf["msys2-64/32\n(Windows/MinGW)"]
        WASIConf["wasi\n(WebAssembly)"]
    end
    
    ConfigVar --> ClangConf
    ConfigVar --> GCCConf
    ConfigVar --> MSYSConf
    ConfigVar --> WASIConf
    
    ClangConf --> Flags["CXXFLAGS += -Wall -Wextra...\nLDFLAGS += -rdynamic..."]
    GCCConf --> Flags
    MSYSConf --> Flags
    WASIConf --> Flags
```

Sources: [Makefile:2-7](), [Makefile:232-330]()

### Platform-Specific Adjustments

*   **macOS (Darwin):** The Makefile automatically detects Homebrew or MacPorts to set include paths for `readline`, `flex`, and `libffi`. It uses `-undefined dynamic_lookup` for plugin compatibility. [Makefile:124-151]()
*   **Windows (MSYS2/MINGW):** Defines `EXE = .exe` and uses `-Wl,--export-all-symbols` to ensure the `yosys.exe` binary exports symbols required by plugins. [Makefile:113-117]()
*   **Linux:** Typically requires linking against `librt` (except on OpenBSD) and uses `-rdynamic` to support backtraces and plugin symbol resolution. [Makefile:153-157]()

## Build Process Detail

The build process is orchestrated to handle complex dependencies, particularly the integration with ABC.

### 1. Version Generation
The build system generates a unique `kernel/version_*.cc` file containing the Git commit hash and version string. This ensures `yosys -v` always reports the correct build metadata.
Sources: [Makefile:164-199](), [kernel/yosys.cc:87-92]()

### 2. Dependency Management
Yosys uses `pkg-config` to locate libraries like `libffi`, `python3`, and `tcl`. If `ENABLE_PYOSYS` is active, it utilizes `python3-config` to determine embedding flags.
Sources: [Makefile:123](), [Makefile:219-239]()

### 3. ABC Integration
Yosys bundles the ABC logic synthesis tool as a submodule.
*   **Internal ABC:** Compiled using `ABCMKARGS` which passes Yosys's `CXX` and optimization flags to the ABC Makefile. [Makefile:200-204]()
*   **External ABC:** If `ABCEXTERNAL` is set, Yosys will skip building the bundled version and use the specified executable at runtime. [Makefile:202-205]()

### 4. Linking Logic
The final `yosys` executable links against `OBJS` (kernel, frontends, passes, backends). If `ENABLE_LIBYOSYS` is set, a shared library `libyosys.so` (or `.dylib`/`.dll`) is also produced.
Sources: [Makefile:89-94](), [Makefile:80-82]()

## Testing and CI/CD

Yosys employs a multi-tiered testing strategy integrated into GitHub Actions.

### Test Categories
*   **Unit Tests:** Located in `tests/unit`, these use a C++ testing framework to validate kernel components. [Makefile:104-105]()
*   **Vanilla Tests:** Standard synthesis flows that verify RTLIL consistency and tool stability. [Makefile:149]()
*   **test_cell:** A specialized command used to exhaustively test the formal equivalence of internal cell models against their simulation models. [kernel/driver.cc:188-195]()

### CI/CD Workflows
The codebase includes several GitHub Actions workflows:
*   **`test-build.yml`:** Performs builds on `ubuntu-latest` and `macos-latest`, runs unit tests, and archives the build artifacts. [.github/workflows/test-build.yml:57-106]()
*   **`test-sanitizers.yml`:** Runs the test suite with Clang AddressSanitizer (ASAN) and UndefinedBehaviorSanitizer (UBSAN) to detect memory corruption. [.github/workflows/test-sanitizers.yml]()
*   **`wheels.yml`:** Builds Python wheels for distribution on PyPI using `cibuildwheel`. [.github/workflows/wheels.yml]()

## Advanced Makefile Targets

| Target | Purpose |
|--------|---------|
| `config-clang` / `config-gcc` | Bootstraps a `Makefile.conf` with the specified compiler. [Makefile:725-768]() |
| `yosys-config` | Generates a utility script used by external plugin developers to get the correct `CXXFLAGS` and `LIBS`. [Makefile:93]() |
| `install` | Copies binaries to `BINDIR`, shared files to `DATDIR`, and headers to `PREFIX/include/yosys`. [Makefile:975-1002]() |
| `clean` | Removes all object files, generated version files, and the main executables. [Makefile:1092-1096]() |

Sources: [Makefile:93](), [Makefile:84-87](), [Makefile:975-1002]()

## Code Entity Mapping

The following diagram bridges the build system concepts to the specific code entities that implement them.

```mermaid
classDiagram
    class Makefile {
        +CONFIG
        +ENABLE_PYOSYS
        +OBJS
        +all()
        +install()
    }
    class Driver {
        <<kernel/driver.cc>>
        +main(argc, argv)
        +yosys_setup()
        +run_pass(command)
    }
    class VersionGen {
        <<kernel/version_*.cc>>
        +yosys_version_str
        +yosys_git_hash_str
    }
    class YosysSetup {
        <<kernel/yosys.cc>>
        +init_share_dirname()
        +init_abc_executable_name()
        +Pass::init_register()
    }

    Makefile ..> VersionGen : generates
    Makefile ..> Driver : compiles/links
    Driver --> YosysSetup : calls yosys_setup()
    YosysSetup --> VersionGen : uses strings
```

Sources: [Makefile:198-199](), [kernel/driver.cc:184-185](), [kernel/yosys.cc:235-265](), [kernel/yosys.h:82-85]()

## Out-of-Tree Builds

Yosys supports building in a separate directory to keep the source tree clean. This is achieved by passing the path to the original Makefile using the `-f` flag.

```bash
mkdir build
cd build
make -f ../Makefile config-clang
make -f ../Makefile -j$(nproc)
```

Sources: [README.md:116-120](), [.github/workflows/test-build.yml:84-88]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.md](README.md)
- [backends/verilog/verilog_backend.cc](backends/verilog/verilog_backend.cc)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [kernel/celledges.cc](kernel/celledges.cc)
- [kernel/celledges.h](kernel/celledges.h)
- [kernel/celltypes.h](kernel/celltypes.h)
- [kernel/consteval.h](kernel/consteval.h)
- [kernel/driver.cc](kernel/driver.cc)
- [kernel/log.cc](kernel/log.cc)
- [kernel/log.h](kernel/log.h)
- [kernel/register.cc](kernel/register.cc)
- [kernel/register.h](kernel/register.h)
- [kernel/rtlil.cc](kernel/rtlil.cc)
- [kernel/rtlil.h](kernel/rtlil.h)
- [kernel/satgen.cc](kernel/satgen.cc)
- [kernel/satgen.h](kernel/satgen.h)
- [kernel/yosys.cc](kernel/yosys.cc)
- [kernel/yosys.h](kernel/yosys.h)
- [passes/cmds/design.cc](passes/cmds/design.cc)
- [passes/cmds/logger.cc](passes/cmds/logger.cc)
- [passes/cmds/select.cc](passes/cmds/select.cc)
- [passes/sat/eval.cc](passes/sat/eval.cc)
- [passes/sat/freduce.cc](passes/sat/freduce.cc)
- [passes/sat/sat.cc](passes/sat/sat.cc)
- [passes/techmap/simplemap.cc](passes/techmap/simplemap.cc)
- [passes/techmap/simplemap.h](passes/techmap/simplemap.h)
- [passes/techmap/techmap.cc](passes/techmap/techmap.cc)
- [passes/tests/test_cell.cc](passes/tests/test_cell.cc)
- [techlibs/common/.gitignore](techlibs/common/.gitignore)
- [techlibs/common/cellhelp.py](techlibs/common/cellhelp.py)
- [techlibs/common/gen_fine_ffs.py](techlibs/common/gen_fine_ffs.py)
- [techlibs/common/simcells.v](techlibs/common/simcells.v)
- [techlibs/common/simlib.v](techlibs/common/simlib.v)
- [techlibs/common/techmap.v](techlibs/common/techmap.v)

</details>



The Core Framework is the foundational layer of Yosys that provides essential infrastructure for all other components in the synthesis suite. It includes the core data structures, initialization systems, pass management, and supporting utilities that enable the rest of Yosys to function.

For information about the Register Transfer Level Intermediate Language (RTLIL) representation that defines the circuit data model, see [RTLIL Representation](#2.1). For details on specific data structures used throughout Yosys, see [Data Structures](#2.2). For information on pass management, see [Pass Management](#2.3). For the functional IR alternative, see [Functional IR](#2.4).

## Core Components Overview

The core framework consists of several key components that work together to provide the foundation for the Yosys synthesis system:

```mermaid
classDiagram
    class "Yosys System" {
        +yosys_setup()
        +yosys_shutdown()
        +run_pass()
        +run_frontend()
        +run_backend()
    }
    
    class "Global State" {
        +RTLIL::Design* yosys_design
        +NewCellTypes yosys_celltypes
        +std::string yosys_share_dirname
        +Autoidx autoidx
    }
    
    class "Pass System" {
        +Pass base class
        +Frontend class
        +Backend class
        +pass_register map
    }
    
    class "Logging" {
        +log() functions
        +log_error()
        +log_warning()
        +log_files vector
    }
    
    class "HashLib" {
        +dict<K,T> class
        +pool<T> class
        +Hasher class
    }
    
    class "SignalTools" {
        +SigPool
        +SigMap
        +SigSet
    }
    
    "Yosys System" --> "Global State" : manages
    "Yosys System" --> "Pass System" : controls
    "Yosys System" --> "Logging" : uses
    "Pass System" --> "Logging" : uses
    "Pass System" ..> "Global State" : operates on
    "Yosys System" --> "HashLib" : uses
    "Yosys System" --> "SignalTools" : uses
```

Sources: [kernel/yosys.h:1-100](), [kernel/yosys.cc:84-110](), [kernel/register.h:1-100](), [kernel/log.h:98-120](), [kernel/sigtools.h:1-50]()

## Initialization and Shutdown

The core framework provides functions for initializing and shutting down the Yosys environment. These functions set up global data structures, register passes, and handle cleanup.

```mermaid
sequenceDiagram
    participant Main as "Main Function"
    participant Setup as "yosys_setup()"
    participant IDs as "IdString::prepopulate()"
    participant Pass as "Pass System"
    participant Design as "RTLIL::Design"
    participant Shutdown as "yosys_shutdown()"
    
    Main->>Setup: Call yosys_setup()
    Setup->>Setup: Check already_setup flag
    Setup->>+IDs: Initialize constant IDs
    IDs-->>-Setup: IDs ready
    Setup->>+Pass: Call Pass::init_register()
    Pass-->>-Setup: Passes registered
    Setup->>+Design: Create new Design
    Design-->>-Setup: yosys_design created
    Main->>Main: Run synthesis tasks
    Main->>Shutdown: Call yosys_shutdown()
    Shutdown->>Shutdown: Check already_shutdown flag
    Shutdown->>+Pass: Call Pass::done_register()
    Pass-->>-Shutdown: Passes unregistered
    Shutdown->>+Design: Delete yosys_design
    Design-->>-Shutdown: Design deleted
```

The initialization process in `yosys_setup()` follows these steps:
1.  Check if Yosys is already set up to prevent double initialization [kernel/yosys.cc:237-239]().
2.  Initialize constant IDs via `IdString::ensure_prepopulated()` [kernel/yosys.cc:242]().
3.  Initialize the share directory and ABC executable path [kernel/yosys.cc:260-261]().
4.  Register all built-in passes via `Pass::init_register()` [kernel/yosys.cc:263]().
5.  Allocate the global `yosys_design` object [kernel/yosys.cc:264]().

The shutdown process in `yosys_shutdown()` performs the inverse, including calling `Pass::done_register()` to shut down all registered passes and clearing the global design [kernel/yosys.cc:283-301]().

Sources: [kernel/yosys.cc:235-265](), [kernel/yosys.cc:281-303]()

## Global State Management

The core framework maintains global state that is accessible throughout the Yosys application:

| Global Variable | Type | Purpose |
|-----------------|------|---------|
| `yosys_design` | `RTLIL::Design*` | Current active design being processed [kernel/yosys.cc:94]() |
| `yosys_celltypes` | `NewCellTypes` | Registry of known cell types and their properties [kernel/yosys.cc:95]() |
| `autoidx` | `Autoidx` | Generator for unique internal identifiers [kernel/yosys.cc:84]() |
| `yosys_share_dirname` | `std::string` | Path to Yosys shared data directory [kernel/yosys.cc:109]() |
| `log_files` | `std::vector<FILE*>` | Output destinations for logging [kernel/log.cc:41]() |
| `pass_register` | `std::map<string, Pass*>` | Registry of available passes [kernel/register.cc:41]() |

Sources: [kernel/yosys.cc:84-110](), [kernel/register.cc:36-43]()

## Command and Pass System

The command processing system interprets and executes commands to transform the design. The base `Pass` class defines the interface for all synthesis transformations.

```mermaid
flowchart TD
    A["Command Input\n(String/Args)"]
    B["Pass::call()"]
    C["Look up in\npass_register"]
    D["Pass::pre_execute()"]
    E["Pass::execute()"]
    F["Pass::post_execute()"]
    G["Restore state"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    subgraph "Execution Context"
        D1["Increment call_counter"]
        D2["PerformanceTimer::query()"]
        D3["Set current_pass"]
        D1 --> D2 --> D3
    end
    
    D --> D1
```

A pass is registered by instantiating a class derived from `Pass`, which adds itself to the `first_queued_pass` list [kernel/register.cc:63-70](). During `Pass::init_register()`, these are moved into the `pass_register` map [kernel/register.cc:72-77]().

Sources: [kernel/register.cc:63-90](), [kernel/register.cc:114-135](), [kernel/register.cc:209-273]()

## Logging System

The logging system provides a centralized way to handle output, warnings, and errors. It supports multiple output streams, including files, `std::ostream`, and design scratchpads [kernel/log.cc:41-43]().

Key logging functions include:
*   `log()`: Standard output [kernel/log.h:138]().
*   `log_warning()`: Increments warning counters and tracks unique warnings [kernel/log.h:154]().
*   `log_error()`: Formats an error message and terminates execution [kernel/log.h:190]().
*   `log_debug()`: Conditional output for development [kernel/log.h:134]().

The system also supports regex-based warning suppression and expectation checking for test suites [kernel/log.cc:45-47]().

Sources: [kernel/log.h:98-200](), [kernel/log.cc:41-67]()

## Core Framework Flow

The overall flow of the core framework, as orchestrated by the driver, follows this sequence:

```mermaid
flowchart TD
    START["driver.cc main()"] --> ARGS["Parse cxxopts"]
    ARGS --> SETUP["yosys_setup()"]
    SETUP --> PLUGINS["Load plugins (-m)"]
    PLUGINS --> FRONT["run_frontend()"]
    FRONT --> PASSES["Pass::call() loop"]
    PASSES --> BACK["run_backend()"]
    BACK --> SHUTDOWN["yosys_shutdown()"]
    SHUTDOWN --> END["Exit"]
```

The `main` function in `kernel/driver.cc` uses `cxxopts` to parse command-line arguments [kernel/driver.cc:210](), initializes the environment [kernel/driver.cc:100](), and then enters the command processing loop which can be driven by script files, individual commands, or an interactive shell [kernel/driver.cc:107-112]().

Sources: [kernel/driver.cc:83-212](), [kernel/yosys.cc:235-265]()

---

# Page: RTLIL Representation

# RTLIL Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/verilog/verilog_backend.cc](backends/verilog/verilog_backend.cc)
- [kernel/celledges.cc](kernel/celledges.cc)
- [kernel/celledges.h](kernel/celledges.h)
- [kernel/celltypes.h](kernel/celltypes.h)
- [kernel/consteval.h](kernel/consteval.h)
- [kernel/mem.cc](kernel/mem.cc)
- [kernel/mem.h](kernel/mem.h)
- [kernel/rtlil.cc](kernel/rtlil.cc)
- [kernel/rtlil.h](kernel/rtlil.h)
- [kernel/satgen.cc](kernel/satgen.cc)
- [kernel/satgen.h](kernel/satgen.h)
- [passes/memory/memory_nordff.cc](passes/memory/memory_nordff.cc)
- [passes/opt/opt_mem_feedback.cc](passes/opt/opt_mem_feedback.cc)
- [passes/sat/eval.cc](passes/sat/eval.cc)
- [passes/sat/freduce.cc](passes/sat/freduce.cc)
- [passes/sat/sat.cc](passes/sat/sat.cc)
- [passes/techmap/simplemap.cc](passes/techmap/simplemap.cc)
- [passes/techmap/simplemap.h](passes/techmap/simplemap.h)
- [passes/techmap/techmap.cc](passes/techmap/techmap.cc)
- [passes/tests/test_cell.cc](passes/tests/test_cell.cc)
- [techlibs/common/simlib.v](techlibs/common/simlib.v)
- [techlibs/common/techmap.v](techlibs/common/techmap.v)
- [tests/opt/bug2766.ys](tests/opt/bug2766.ys)
- [tests/opt/opt_mem_feedback.ys](tests/opt/opt_mem_feedback.ys)

</details>



RTLIL (Register Transfer Level Intermediate Language) is the core intermediate representation used throughout Yosys. It serves as the central data structure that all frontend parsers generate, all optimization passes manipulate, and all backend code generators consume. This page explains the structure and components of RTLIL, how they relate to each other, and how they're used within Yosys.

## RTLIL in the Yosys Architecture

RTLIL serves as the central point in Yosys's internal architecture. Input HDL (primarily Verilog/SystemVerilog) is converted to AST, then to RTLIL, before being transformed and optimized, and finally converted to various output formats.

```mermaid
flowchart LR
    HDL["HDL Code
    (Verilog/SystemVerilog)"] --> Frontend["Frontend Systems"]
    Frontend --> AST["Abstract Syntax Tree (AST)"]
    AST --> RTLIL["RTLIL Representation"]
    RTLIL --> Optimization["Optimization Passes"]
    Optimization --> TechMapping["Technology Mapping"]
    TechMapping --> TargetSpecific["Target-Specific Synthesis"]
    TargetSpecific --> Backend["Backend Systems"]
    Backend --> Output["Output Formats
    (Netlist/Bitstream)"]
    
    style RTLIL stroke-width:2px
```

Sources: [kernel/rtlil.h:31-127](), [kernel/rtlil.cc:20-28]()

## RTLIL Class Hierarchy

RTLIL is organized as a class hierarchy with `AttrObject` as the base class for most objects. This provides a consistent way to attach and retrieve attributes throughout the representation.

```mermaid
classDiagram
    AttrObject <|-- Design
    AttrObject <|-- Module
    AttrObject <|-- Wire
    AttrObject <|-- Cell
    AttrObject <|-- Memory
    AttrObject <|-- Process
    
    class AttrObject {
        +dict~IdString, Const~ attributes
        +set_bool_attribute(IdString, bool)
        +get_bool_attribute(IdString)
        +get_string_attribute(IdString)
    }
    
    class Design {
        +dict~IdString, Module*~ modules_
        +add(Module*)
        +module(IdString)
        +top_module()
    }
    
    class Module {
        +IdString name
        +dict~IdString, Wire*~ wires_
        +dict~IdString, Cell*~ cells_
        +dict~IdString, Memory*~ memories
        +dict~IdString, Process*~ processes
        +vector~SigSig~ connections_
        +addWire(IdString, int)
        +addCell(IdString, IdString)
        +connect(SigSpec, SigSpec)
    }
    
    class Wire {
        +IdString name
        +int width, start_offset
        +bool port_input, port_output
    }
    
    class Cell {
        +IdString name
        +IdString type
        +dict~IdString, Const~ parameters
        +dict~IdString, SigSpec~ connections_
        +setPort(IdString, SigSpec)
        +setParam(IdString, Const)
    }
    
    class Memory {
        +IdString name
        +int width, size, start_offset
    }
    
    class Process {
        +IdString name
        +vector~SyncRule*~ syncs
        +CaseRule root_case
    }
```

Sources: [kernel/rtlil.h:102-125](), [kernel/rtlil.h:658-2100](), [kernel/rtlil.cc:148-214]()

## Core RTLIL Components

### IdString

`IdString` is a fundamental class in RTLIL that efficiently stores and manages strings. It implements string interning, whereby each unique string is stored only once in a global table and referenced by an index. This allows for $O(1)$ comparisons.

```mermaid
classDiagram
    class IdString {
        -int index_
        +c_str()
        +str()
        +operator==(IdString)
        +operator!=(IdString)
        +static insert(string_view)
    }
    
    class global_id_storage_ {
        +char* buf
        +int size
    }
    
    IdString -- global_id_storage_ : index_ references
```

IdString features:
- **Prepopulation**: Well-known IDs (like `$add`, `\CLK`) are prepopulated during initialization [kernel/rtlil.cc:57-67]().
- **Automatic IDs**: Supports `$auto$` prefixes for internal names generated by passes [kernel/rtlil.cc:93-105]().
- **Memory Management**: Uses a global free list and reference counting for non-static IDs [kernel/rtlil.h:158-173]().

Sources: [kernel/rtlil.h:129-420](), [kernel/rtlil.cc:39-131]()

### State

RTLIL uses a dedicated enum to represent signal states, which is more expressive than binary values:

| State | Value | Meaning |
|-------|-------|---------|
| `S0`  | 0     | Logic 0 |
| `S1`  | 1     | Logic 1 |
| `Sx`  | 2     | Undefined value or conflict |
| `Sz`  | 3     | High-impedance / not-connected |
| `Sa`  | 4     | Don't care (used in cases) |
| `Sm`  | 5     | Marker (internal use) |

Sources: [kernel/rtlil.h:33-40]()

### SigSpec, SigBit, and SigChunk

Signal specifications are the primary way RTLIL handles netlist connections.

- **SigBit**: A single bit, which is either a bit of a `Wire` at a specific offset or a constant `State` [kernel/rtlil.h:113]().
- **SigChunk**: A contiguous range of bits from a single `Wire` or a constant [kernel/rtlil.h:112]().
- **SigSpec**: A collection of chunks or bits forming a bus. It is highly optimized to avoid allocations for small or single-chunk signals [kernel/rtlil.h:116]().

```mermaid
classDiagram
    SigSpec *-- SigChunk
    SigSpec *-- SigBit
    SigChunk -- Wire : references
    SigBit -- Wire : references or
    SigBit -- State : constant

    class SigSpec {
        +vector~SigChunk~ chunks_
        +width()
        +extract(int offset, int length)
        +append(SigSpec)
    }
    
    class SigChunk {
        +Wire* wire
        +int offset
        +int width
        +vector~State~ data
    }
    
    class SigBit {
        +Wire* wire
        +int offset
        +State data
    }
```

Sources: [kernel/rtlil.h:1585-1900]()

### Const

The `Const` class represents constant values. It stores a vector of `State` bits and can include semantic flags (e.g., whether the constant originated as a string or is signed).

```mermaid
classDiagram
    class Const {
        +vector~State~ bits
        +int flags
        +as_bool()
        +as_int()
        +as_string()
        +decode_string()
    }
```

Sources: [kernel/rtlil.h:55-61](), [kernel/rtlil.h:102](), [kernel/rtlil.cc:207-655]()

## Design and Module Structure

The `Design` object is the top-level container. It maintains a dictionary of `Module` objects. Each `Module` contains the netlist components:

- **Wires**: Define the signals and ports.
- **Cells**: Define logic primitives or sub-module instances.
- **Memories**: Abstract multi-port memory blocks.
- **Processes**: Procedural logic (before they are lowered to cells).
- **Connections**: Explicit assignments between `SigSpec` objects (`SigSig`).

```mermaid
flowchart TD
    Design(["Design"]) --- ModA["Module A"]
    ModA --- Wires["Wires"] & Cells["Cells"] & Conns["Connections (SigSig)"] & Procs["Processes"]
    
    Cells --- Cell1["Cell ($add)"]
    Cell1 --- Params["Parameters (WIDTH, A_SIGNED)"]
    Cell1 --- Ports["Port Connections (A, B, Y)"]
    
    Ports --- PortA["Port A: SigSpec"]
```

Sources: [kernel/rtlil.h:902-1585](), [kernel/rtlil.cc:902-1192]()

## Memory Representation

Memories can exist in two forms in RTLIL:
1. **RTLIL::Memory**: A high-level abstraction of a memory array [kernel/rtlil.h:110]().
2. **$mem_v2 Cells**: A lowered representation where ports are represented as signal connections to a single cell [kernel/mem.cc:126-142]().

The `Mem` utility class in `kernel/mem.h` provides a unified API to manipulate both representations, handling the conversion between them (packing/unpacking) [kernel/mem.cc:117-130]().

Sources: [kernel/mem.h:20-50](), [kernel/mem.cc:25-235]()

## Working with RTLIL in Code

Common operations for manipulating the RTLIL design:

1. **Adding a Cell**:
   ```cpp
   // kernel/rtlil.h
   Cell *cell = module->addCell(ID(my_adder), ID($add));
   cell->setPort(ID::A, sig_a);
   cell->setParam(ID::WIDTH, width);
   ```

2. **Signal Manipulation**:
   ```cpp
   // kernel/rtlil.h
   SigSpec sig = module->wire(ID(my_wire));
   sig.append(State::S0); // Append a constant 0
   module->connect(other_sig, sig);
   ```

3. **Traversing Modules**:
   ```cpp
   for (auto module : design->modules()) {
       for (auto cell : module->cells()) {
           if (cell->type == ID($not)) { /* ... */ }
       }
   }
   ```

Sources: [kernel/rtlil.h:902-1585](), [passes/techmap/simplemap.cc:38-51]()

## Processes and Synchronous Logic

RTLIL represents procedural blocks (like Verilog `always` blocks) using `Process`. These are usually lowered to cells (Flip-Flops and Muxes) by the `proc` pass before synthesis continues.

```mermaid
classDiagram
    Process *-- SyncRule
    Process *-- CaseRule
    CaseRule *-- SwitchRule
    SwitchRule *-- CaseRule
    
    class Process {
        +IdString name
        +vector~SyncRule*~ syncs
        +CaseRule root_case
    }
    
    class SyncRule {
        +SyncType type
        +SigSpec signal
        +vector~SigSig~ actions
    }
```

- **SyncRule**: Defines clock edges or reset conditions [kernel/rtlil.h:120]().
- **CaseRule**: Contains assignments (`SigSig`) that happen within the scope [kernel/rtlil.h:117]().
- **SwitchRule**: Represents conditional branching (if/else, case) [kernel/rtlil.h:118]().

Sources: [kernel/rtlil.h:1920-2100](), [kernel/rtlil.h:42-51]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gzip.cc](kernel/gzip.cc)
- [kernel/gzip.h](kernel/gzip.h)
- [kernel/hashlib.h](kernel/hashlib.h)
- [kernel/io.cc](kernel/io.cc)
- [kernel/io.h](kernel/io.h)
- [kernel/modtools.h](kernel/modtools.h)
- [kernel/newcelltypes.h](kernel/newcelltypes.h)
- [kernel/sigtools.h](kernel/sigtools.h)
- [kernel/threading.cc](kernel/threading.cc)
- [kernel/threading.h](kernel/threading.h)
- [kernel/utils.h](kernel/utils.h)
- [kernel/yosys_common.h](kernel/yosys_common.h)
- [passes/memory/memory_share.cc](passes/memory/memory_share.cc)
- [passes/opt/opt_expr.cc](passes/opt/opt_expr.cc)
- [passes/opt/opt_merge.cc](passes/opt/opt_merge.cc)
- [passes/opt/pmux2shiftx.cc](passes/opt/pmux2shiftx.cc)
- [passes/opt/share.cc](passes/opt/share.cc)
- [passes/opt/wreduce.cc](passes/opt/wreduce.cc)
- [passes/techmap/clockgate.cc](passes/techmap/clockgate.cc)
- [tests/arch/xilinx/bug1480.ys](tests/arch/xilinx/bug1480.ys)
- [tests/opt/bug2920.ys](tests/opt/bug2920.ys)
- [tests/opt/opt_expr_cmp.v](tests/opt/opt_expr_cmp.v)
- [tests/opt/opt_expr_cmp.ys](tests/opt/opt_expr_cmp.ys)
- [tests/opt/opt_merge_init.ys](tests/opt/opt_merge_init.ys)
- [tests/opt/opt_merge_keep.ys](tests/opt/opt_merge_keep.ys)
- [tests/unit/Makefile](tests/unit/Makefile)
- [tests/unit/kernel/ioTest.cc](tests/unit/kernel/ioTest.cc)
- [tests/unit/kernel/modindexTest.cc](tests/unit/kernel/modindexTest.cc)
- [tests/unit/kernel/rtlilTest.cc](tests/unit/kernel/rtlilTest.cc)
- [tests/unit/kernel/threadingTest.cc](tests/unit/kernel/threadingTest.cc)
- [tests/various/pmux2shiftx.v](tests/various/pmux2shiftx.v)
- [tests/various/pmux2shiftx.ys](tests/various/pmux2shiftx.ys)

</details>



This page documents the core data structures used throughout Yosys, focusing on custom container classes, signal manipulation tools, and design indexing utilities. These data structures provide efficient operations critical for synthesis performance. For information about the Register Transfer Level Intermediate Language (RTLIL) that uses these structures, see [RTLIL Representation](#2.1).

## HashLib Container Classes

Yosys implements its own associative container classes in the `hashlib` namespace. These are optimized for synthesis workloads and serve as faster alternatives to standard C++ containers.

```mermaid
classDiagram
    class "Hasher" {
        +hash32(uint32_t)
        +hash64(uint64_t)
        +yield() hash_t
        +eat(T)
        +commutative_eat(hash_t)
    }
    
    class "hash_ops~T~" {
        +cmp(T, T) bool
        +hash_into(T, Hasher) Hasher
        +hash(T) Hasher
    }
    
    class "dict~K,T~" {
        +insert(K, T)
        +erase(K)
        +find(K)
        +count(K)
        +operator[](K)
        +sort()
    }
    
    class "pool~T~" {
        +insert(T)
        +erase(T)
        +find(T)
        +count(T)
        +operator[](T)
        +sort()
    }
    
    class "idict~K~" {
        +operator()(K) int
        +at(K) int
        +operator[](int) K
    }
    
    class "mfp~K~" {
        +operator()(K) int
        +ifind(int) int
        +imerge(int, int)
        +ipromote(int)
        +lookup(K) int
        +find(K) K
        +merge(K, K)
    }
    
    "dict~K,T~" ..> "Hasher" : uses
    "pool~T~" ..> "Hasher" : uses
    "idict~K~" ..> "pool~T~" : contains
    "mfp~K~" ..> "idict~K~" : contains
    "Hasher" ..> "hash_ops~T~" : calls
```

### The Hasher Class

The `Hasher` class (aliased to `HasherDJB32`) computes hash values using a variation of the DJB2 algorithm [kernel/hashlib.h:90-148](). It provides:
- **Integer Hashing**: Direct support for 32-bit and 64-bit integers [kernel/hashlib.h:112-122]().
- **Generic Hashing**: The `eat()` template method allows hashing any type that has a corresponding `hash_ops` specialization [kernel/hashlib.h:128-136]().
- **XOR DJB2**: The core implementation uses `((a << 5) + a) ^ b` combined with an xorshift for bit distribution [kernel/hashlib.h:107-115]().

Sources: [kernel/hashlib.h:90-148]()

### Container Types

#### dict<K, T> and pool<T>
These are hash-based maps and sets. They implement separate chaining using integers as indices into the indirection hashtable instead of pointers [kernel/hashlib.h:53-56]().
- **Performance**: Generally faster than `std::unordered_map` for Yosys workloads [kernel/hashlib.h:38-43]().
- **Stability**: Elements can be sorted using `.sort()` to ensure deterministic behavior across runs [kernel/hashlib.h:353-1402]().

#### idict<K>
Assigns unique integer IDs to values. It provides a bijective mapping between values of type `K` and `int` [kernel/hashlib.h:1255-1322]().

#### mfp<K>
Implements a merge-find set (Union-Find) with path compression and rank-based merging [kernel/hashlib.h:1324-1402](). It is the underlying engine for `SigMap` to track connected signal bits.

Sources: [kernel/hashlib.h:53-1402]()

## Signal Manipulation Tools (SigTools)

Signal manipulation tools provide high-level abstractions for managing and canonicalizing `RTLIL::SigBit` and `RTLIL::SigSpec` objects.

### SigMap
`SigMap` is a critical utility that maps a signal bit to its canonical representative. When wires are connected via `assign` statements or cell ports, `SigMap` resolves which `SigBit` is the "primary" one for that net [kernel/sigtools.h:276-283]().

- **Canonicalization**: In-place modification of signals using `apply(SigSpec&)` [kernel/sigtools.h:250-254]().
- **Constant Promotion**: If a signal is connected to a constant state (S0, S1, Sx, Sz), the `SigMap` promotes the constant to the representative [kernel/sigtools.h:281-282]().

### SigPool and SigSet
- **SigPool**: A collection of signal bits with set-like operations (`add`, `del`, `check`) [kernel/sigtools.h:27-140]().
- **SigSet<T>**: Associates arbitrary data with signal bits. It is frequently used to track drivers or users of specific bits [kernel/sigtools.h:142-231]().

Sources: [kernel/sigtools.h:27-363]()

## Design Indexing and Walking

Yosys provides advanced utilities to index design components for fast lookup and to traverse design graphs.

### ModIndex
`ModIndex` builds a database of all signal users and drivers within a module. It allows querying which cell ports are connected to a specific `SigBit` [kernel/modtools.h:30-93]().

- **SigBitInfo**: Stores whether a bit is an input/output and a `pool<PortInfo>` of all connected ports [kernel/modtools.h:76-93]().
- **Incremental Updates**: Implements `RTLIL::Monitor` to update its database when the module structure changes [kernel/modtools.h:190-244]().

### ModWalker
`ModWalker` (used in passes like `share` and `memory_share`) extends the indexing concept to facilitate walking the design graph [passes/opt/share.cc:53-105]().
- **Terminal Bits**: Identifies bits that do not exclusively feed into mux trees, helping identify optimization boundaries [passes/opt/share.cc:69-105]().

### ModIndex and ModWalker Entity Map
The following diagram shows how these utilities bridge RTLIL entities to connectivity information.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["'Find all cells driving this wire'"]
        Traversal["'Walk the mux tree backwards'"]
    end

    subgraph "Code Entity Space"
        MI["ModIndex (kernel/modtools.h)"]
        MW["ModWalker (kernel/modtools.h)"]
        SBI["SigBitInfo (kernel/modtools.h)"]
        PI["PortInfo (kernel/modtools.h)"]
        
        MI -- "database" --> SBI
        SBI -- "ports" --> PI
        PI -- "cell*" --> RTLIL_Cell["RTLIL::Cell"]
    end

    User --> MI
    Traversal --> MW
    MW --> MI
```

Sources: [kernel/modtools.h:30-251](), [passes/opt/share.cc:53-105]()

## Utility Types

### StaticCellTypes
Defined in `kernel/newcelltypes.h`, this provides a compile-time table of internal Yosys cells and their properties (e.g., whether a cell is evaluable, a flip-flop, or has a reset) [kernel/newcelltypes.h:14-56]().

- **CellInfo**: Contains lists of input/output ports and feature flags [kernel/newcelltypes.h:52-56]().
- **Categories**: Groups cells into functional categories like `unary_ops`, `binary_ops`, and `ff` [kernel/newcelltypes.h:99-151]().

### TopoSort
A template class for topological sorting with loop detection [kernel/utils.h:132-157]().
- **Loop Analysis**: Can identify and return the specific cycles found in a graph if `analyze_loops` is enabled [kernel/utils.h:186-202]().

### FfInitVals
Used to manage `(* init *)` attributes on wires connected to flip-flop outputs. It helps passes like `opt_merge` and `wreduce` maintain initialization consistency during optimization [passes/opt/opt_merge.cc:103-104](), [passes/opt/wreduce.cc:60-63]().

Sources: [kernel/newcelltypes.h:9-171](), [kernel/utils.h:132-217](), [passes/opt/wreduce.cc:51-63]()

## Data Flow in Optimization
This diagram illustrates how these data structures interact during a typical optimization pass (e.g., `wreduce`).

```mermaid
sequenceDiagram
    participant Pass as wreduce.cc
    participant MI as ModIndex
    participant SM as SigMap
    participant IV as FfInitVals
    
    Pass->>MI: reload_module()
    Note over MI: Scans all wires and cells
    Pass->>SM: sigmap(cell_port)
    SM-->>Pass: canonical_sig
    Pass->>MI: query(canonical_sig)
    MI-->>Pass: SigBitInfo (users/drivers)
    Pass->>IV: operator()(sig_q)
    IV-->>Pass: init_value
    Note over Pass: Determine if bits can be removed
    Pass->>IV: remove_init(removed_bit)
```

Sources: [passes/opt/wreduce.cc:51-222](), [kernel/modtools.h:127-153]()

---

# Page: Pass Management

# Pass Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [kernel/driver.cc](kernel/driver.cc)
- [kernel/log.cc](kernel/log.cc)
- [kernel/log.h](kernel/log.h)
- [kernel/register.cc](kernel/register.cc)
- [kernel/register.h](kernel/register.h)
- [kernel/yosys.cc](kernel/yosys.cc)
- [kernel/yosys.h](kernel/yosys.h)
- [passes/cmds/Makefile.inc](passes/cmds/Makefile.inc)
- [passes/cmds/chtype.cc](passes/cmds/chtype.cc)
- [passes/cmds/design.cc](passes/cmds/design.cc)
- [passes/cmds/logger.cc](passes/cmds/logger.cc)
- [passes/cmds/select.cc](passes/cmds/select.cc)
- [passes/cmds/tee.cc](passes/cmds/tee.cc)
- [passes/cmds/trace.cc](passes/cmds/trace.cc)
- [techlibs/common/.gitignore](techlibs/common/.gitignore)
- [techlibs/common/cellhelp.py](techlibs/common/cellhelp.py)
- [techlibs/common/gen_fine_ffs.py](techlibs/common/gen_fine_ffs.py)
- [techlibs/common/simcells.v](techlibs/common/simcells.v)
- [tests/techmap/techmap_chtype.ys](tests/techmap/techmap_chtype.ys)
- [tests/various/debugon.ys](tests/various/debugon.ys)

</details>



The Pass Management system in Yosys provides the framework for defining, registering, and executing transformation operations (passes) on hardware designs. This page explains how passes are implemented, managed, and invoked within the Yosys framework.

## Overview of Passes

In Yosys, a "pass" is a discrete operation that performs some transformation, analysis, or utility function on a design. Passes are the fundamental building blocks of synthesis and form the core of Yosys's functionality. Each pass has a name, which is used to invoke it from the command line or scripts.

```mermaid
flowchart LR
    A["User Interface<br/>(CLI/Scripts)"] --> B["Pass Manager"]
    B --> C["Pass Registry"]
    C --> D["Pass1<br/>(e.g., opt)"]
    C --> E["Pass2<br/>(e.g., techmap)"]
    C --> F["Pass3<br/>(e.g., abc)"]
    D --> G["RTLIL Design"]
    E --> G
    F --> G
```

Sources: [kernel/register.cc:41-42](), [kernel/yosys.cc:264-265]()

## The Pass Class Hierarchy

All passes in Yosys derive from the base `Pass` class defined in `kernel/register.h`. Specialized base classes exist for different types of I/O operations.

```mermaid
classDiagram
    class Pass {
        +string pass_name
        +string short_help
        +int call_counter
        +int64_t runtime_ns
        +Pass(string name, string short_help)
        +execute(vector~string~ args, RTLIL::Design *design)*
        +help()
        +static void init_register()
        +static void call(RTLIL::Design *design, string command)
    }

    class Frontend {
        +execute(vector~string~ args, RTLIL::Design *design)
        +extra_args(vector~string~ args, size_t argidx, RTLIL::Design *design)
    }

    class Backend {
        +execute(vector~string~ args, RTLIL::Design *design)
        +extra_args(vector~string~ args, size_t argidx, RTLIL::Design *design)
    }

    class ScriptPass {
        +execute(vector~string~ args, RTLIL::Design *design)
        +run_script(RTLIL::Design *design, string script)
    }

    Pass <|-- Frontend
    Pass <|-- Backend
    Pass <|-- ScriptPass
```

Sources: [kernel/register.h:38-142](), [kernel/register.cc:63-70]()

### Key Pass Class Members

- **pass_name**: The name used to invoke the pass from the command line [kernel/register.h:43-43]().
- **short_help**: A brief description shown in the help command [kernel/register.h:44-44]().
- **call_counter**: Tracks how many times the pass has been executed [kernel/register.cc:68-68]().
- **runtime_ns**: Tracks the total execution time of the pass in nanoseconds [kernel/register.cc:69-69]().

### Key Pass Class Methods

- **execute()**: The core method that implements the pass functionality. This is pure virtual in `Pass` [kernel/register.h:80-80]().
- **help()**: Provides detailed help text for the pass [kernel/register.cc:142-152]().
- **pre_execute()** & **post_execute()**: Methods for setting up timing and managing the `current_pass` pointer [kernel/register.cc:114-134]().
- **call()**: Static method for executing a pass by name or parsing a command string into arguments [kernel/register.cc:209-273]().

## Pass Registration System

When Yosys starts, all passes must be registered to make them available for execution. The registration process occurs automatically via global constructors.

```mermaid
sequenceDiagram
    participant Main as Yosys Main
    participant PassMgr as Pass Manager
    participant Registry as Pass Registry
    participant Pass as Pass Instance
    
    Main->>PassMgr: yosys_setup()
    PassMgr->>Registry: Pass::init_register()
    
    loop For each queued pass
        Registry->>Pass: run_register()
        Pass-->>Registry: Add to pass_register
    end
    
    loop For each registered pass
        Registry->>Pass: on_register()
    end
    
    Note over Main,Pass: Yosys now has all passes available
```

Sources: [kernel/yosys.cc:263-263](), [kernel/register.cc:79-89]()

### Registration Implementation

1. The constructor of each `Pass`-derived class adds the pass to a linked list starting at `first_queued_pass` [kernel/register.cc:66-67]().
2. During `yosys_setup()`, `Pass::init_register()` is called [kernel/yosys.cc:263-263]().
3. This iterates through the linked list, calling `run_register()` on each pass, which inserts it into the `pass_register` map [kernel/register.cc:72-77]().
4. Finally, `on_register()` is called on each pass to perform any post-registration logic [kernel/register.cc:87-88]().

## Pass Execution Flow

When a pass is executed, Yosys manages the selection stack and performance tracking.

```mermaid
flowchart TD
    A["Pass::call(design, args)"] --> B["Look up pass in pass_register"]
    B --> C{"Pass exists?"}
    C -->|No| D["Error: No such command"]
    C -->|Yes| E["Save selection stack state"]
    E --> F["pass->pre_execute()"]
    F --> G["pass->execute(args, design)"]
    G --> H["pass->post_execute(state)"]
    H --> I["Restore selection stack"]
```

Sources: [kernel/register.cc:240-264](), [kernel/register.cc:94-115]()

### The pre_execute/post_execute Mechanism

The `pre_execute()` method increments the call counter and records the start time using `PerformanceTimer::query()` [kernel/register.cc:117-118](). It also sets the `current_pass` global pointer [kernel/register.cc:120-120]().

The `post_execute()` method calculates the elapsed time, adds it to `runtime_ns`, and restores the previous `current_pass` [kernel/register.cc:130-132](). It also calls `IdString::checkpoint()` to manage the string pool [kernel/register.cc:127-127]().

## Selection Subsystem

Many passes utilize the selection subsystem to restrict their operations to specific parts of the design. This is handled by `handle_extra_select_args` in `Pass::extra_args` [kernel/register.cc:191-207]().

### Selection Implementation

The selection system supports complex queries including:
- **ID Matching**: Matching modules, wires, or cells by name or pattern [passes/cmds/select.cc:32-54]().
- **Attribute Matching**: Selecting objects based on attribute values using operators like `==`, `!=`, `<`, `>` [passes/cmds/select.cc:56-106]().
- **Boolean Operations**: Negation and combination of selections [passes/cmds/select.cc:158-202]().

Sources: [passes/cmds/select.cc:32-141](), [kernel/register.cc:203-203]()

## Frontend and Backend Classes

`Frontend` and `Backend` are specialized `Pass` types that handle file I/O.

- **Frontend**: Overrides `execute` to handle file reading. It manages `next_args` to support passing arguments from one frontend to another [kernel/register.h:103-120]().
- **Backend**: Overrides `execute` to handle file writing. It provides specialized error handling for output operations [kernel/register.h:122-139]().

Sources: [kernel/register.h:103-139](), [kernel/register.cc:40-42]()

## ScriptPass and Command Chaining

`ScriptPass` allows defining passes that are themselves sequences of other passes. This is used for complex flows like `synth` or `prep`.

### Command Syntax Features
- **Semicolons**: Used to separate multiple commands on one line [kernel/register.cc:243-254]().
- **Cleanups**: Chaining with `;;` automatically calls the `clean` pass, and `;;;` calls `clean -purge` [kernel/register.cc:251-254]().
- **Shell Commands**: Commands starting with `!` are executed as system shell commands [kernel/register.cc:219-233]().

Sources: [kernel/register.cc:219-273](), [kernel/register.h:141-158]()

## Pass Categories and Common Patterns

Passes are broadly categorized into groups for documentation and organization.

| Category | Description | Examples |
| :--- | :--- | :--- |
| **Frontend** | Convert HDL to RTLIL | `read_verilog`, `read_rtlil` |
| **Optimization** | Logic simplification | `opt`, `wreduce`, `share` |
| **Mapping** | Tech-specific mapping | `techmap`, `abc`, `dfflibmap` |
| **Analysis** | Design inspection | `stat`, `check`, `show` |
| **Backend** | Output to files | `write_verilog`, `write_blif` |

Sources: [CHANGELOG:10-14](), [passes/cmds/Makefile.inc:5-62]()

---

# Page: Functional IR

# Functional IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/functional/Makefile.inc](backends/functional/Makefile.inc)
- [backends/functional/cxx.cc](backends/functional/cxx.cc)
- [backends/functional/cxx_runtime/sim.h](backends/functional/cxx_runtime/sim.h)
- [backends/functional/smtlib.cc](backends/functional/smtlib.cc)
- [backends/functional/smtlib_rosette.cc](backends/functional/smtlib_rosette.cc)
- [backends/functional/test_generic.cc](backends/functional/test_generic.cc)
- [docs/source/code_examples/functional/dummy.cc](docs/source/code_examples/functional/dummy.cc)
- [docs/source/yosys_internals/extending_yosys/functional_ir.rst](docs/source/yosys_internals/extending_yosys/functional_ir.rst)
- [kernel/compute_graph.h](kernel/compute_graph.h)
- [kernel/drivertools.cc](kernel/drivertools.cc)
- [kernel/drivertools.h](kernel/drivertools.h)
- [kernel/functional.cc](kernel/functional.cc)
- [kernel/functional.h](kernel/functional.h)
- [passes/cmds/example_dt.cc](passes/cmds/example_dt.cc)

</details>



Functional IR is an alternative intermediate representation in Yosys designed to simplify the creation of backends for functional languages (like Rosette/Racket) or formal verification targets (like SMT-LIB) [docs/source/yosys_internals/extending_yosys/functional_ir.rst:7-9](). Unlike the standard RTLIL, which represents designs as a network of cells and wires, Functional IR models a design as a mathematical function: `(inputs, current_state) -> (outputs, next_state)` [docs/source/yosys_internals/extending_yosys/functional_ir.rst:11-12]().

## Architecture and Representation

Functional IR represents the design as a series of topologically sorted assignments to variables, also known as "nodes" [docs/source/yosys_internals/extending_yosys/functional_ir.rst:18-22](). Each node is assigned exactly once, similar to Static Single Assignment (SSA) form [docs/source/yosys_internals/extending_yosys/functional_ir.rst:18-18]().

### Node Sorts (Types)
Functional IR uses "sorts" to define the type of data carried by a node:
*   **`bit[n]`**: A bit-vector of width `n` [docs/source/yosys_internals/extending_yosys/functional_ir.rst:27-27]().
*   **`memory[n, m]`**: An immutable array with $2^n$ entries, where each entry is a bit-vector of width `m` [docs/source/yosys_internals/extending_yosys/functional_ir.rst:28-28]().

These are implemented in the `Functional::Sort` class [kernel/functional.h:140-155]().

### The Compute Graph
The core data structure is `Functional::IR`, which encapsulates the entire functional design [docs/source/yosys_internals/extending_yosys/functional_ir.rst:30-32](). It manages:
*   **Inputs**: Accessed via `ir.inputs()` [kernel/functional.cc:70-76]().
*   **Outputs**: Accessed via `ir.outputs()`, each containing a `Node` for its value [docs/source/yosys_internals/extending_yosys/functional_ir.rst:54-55]().
*   **States**: Pairs of "current state" (input) and "next state" (output), used for registers and memories [docs/source/yosys_internals/extending_yosys/functional_ir.rst:37-40]().

### Code Entity Space: Functional IR Structure
This diagram maps the high-level IR concepts to their specific C++ class implementations.

Title: Functional IR Class Hierarchy
```mermaid
graph TD
    subgraph "Natural Language Space"
        Design["Hardware Design"]
        Type["Variable Type"]
        Operation["Logic Operation"]
        Interface["IO & Registers"]
    end

    subgraph "Code Entity Space"
        IR["Functional::IR"]
        Sort["Functional::Sort"]
        Node["Functional::Node"]
        Fn["Functional::Fn"]
        IRInput["Functional::IRInput"]
        IROutput["Functional::IROutput"]
        IRState["Functional::IRState"]
    end

    Design --> IR
    Type --> Sort
    Operation --> Node
    Operation --> Fn
    Interface --> IRInput
    Interface --> IROutput
    Interface --> IRState

    IR "contains" --* Node
    Node "has" --> Sort
    Node "performs" --> Fn
    IR "defines" --* IRInput
    IR "defines" --* IROutput
    IR "defines" --* IRState
```
Sources: [kernel/functional.h:33-200](), [docs/source/yosys_internals/extending_yosys/functional_ir.rst:30-60]()

## Node Functions and Operations

Every `Functional::Node` has an associated function `Functional::Fn` [docs/source/yosys_internals/extending_yosys/functional_ir.rst:61-64](). Complex RTLIL cells are decomposed into simpler functional steps. For example, an addition is translated into sign/zero extensions followed by a fixed-width `add` node [docs/source/yosys_internals/extending_yosys/functional_ir.rst:13-16]().

### Common Node Functions
| Function | Description | Source |
| :--- | :--- | :--- |
| `buf` | No-op/Placeholder | [kernel/functional.h:56]() |
| `slice` | Extract bits `a[offset +: out_width]` | [kernel/functional.h:61]() |
| `concat` | Concatenate bit-vectors `{b, a}` | [kernel/functional.h:70]() |
| `mux` | Multiplexer `s ? b : a` | [kernel/functional.h:120]() |
| `memory_read` | Read from memory at address | [kernel/functional.h:130]() |
| `memory_write` | Functional memory update (returns new memory) | [kernel/functional.h:132]() |

Sources: [kernel/functional.h:52-135](), [kernel/functional.cc:30-68]()

## Implementation and Data Flow

The transition from RTLIL to Functional IR is performed by `Functional::IR::from_module(module)` [docs/source/yosys_internals/extending_yosys/functional_ir.rst:31-32]().

### The Visitor Pattern
To process nodes, backends implement the visitor pattern using `Functional::AbstractVisitor<T>` or `Functional::DefaultVisitor<T>` [docs/source/yosys_internals/extending_yosys/functional_ir.rst:69-73]().

### Data Flow: RTLIL to Backend Output
Title: Functional IR Data Flow
```mermaid
graph LR
    subgraph "Frontend/Kernel"
        RTLIL["RTLIL::Module"]
    end

    subgraph "Functional IR Core"
        Factory["Functional::Factory"]
        FIR["Functional::IR"]
    end

    subgraph "Backends"
        SmtLib["SmtPrintVisitor"]
        Cxx["CxxPrintVisitor"]
        Rosette["SmtrPrintVisitor"]
    end

    RTLIL -- "IR::from_module()" --> Factory
    Factory -- "Generates" --> FIR
    FIR -- "node.visit()" --> SmtLib
    FIR -- "node.visit()" --> Cxx
    FIR -- "node.visit()" --> Rosette

    SmtLib -- "Write" --> SMT_File[".smt2"]
    Cxx -- "Write" --> CPP_File[".cpp"]
    Rosette -- "Write" --> RKT_File[".rkt"]
```
Sources: [docs/source/yosys_internals/extending_yosys/functional_ir.rst:30-74](), [backends/functional/smtlib.cc:120-126](), [backends/functional/cxx.cc:115-121](), [backends/functional/smtlib_rosette.cc:126-132]()

## Utility Classes

Functional IR provides several helper classes for backend developers:

### `Functional::Scope`
Used to manage variable names in the target language. It handles character legality and avoids collisions with reserved keywords [docs/source/yosys_internals/extending_yosys/functional_ir.rst:95-98]().
*   `reserve(name)`: Marks a name as in-use (e.g., target language keywords) [docs/source/yosys_internals/extending_yosys/functional_ir.rst:111-111]().
*   `unique_name(suggestion)`: Generates a safe, unique identifier [docs/source/yosys_internals/extending_yosys/functional_ir.rst:112-113]().

### `Functional::Writer`
A wrapper around `std::ostream` that supports positional formatting (e.g., `{0}`, `{1}`) and custom formatting functions via `print_with` [docs/source/yosys_internals/extending_yosys/functional_ir.rst:82-93]().

### `SExprWriter`
Defined in `kernel/sexpr.h`, this utility is used by SMT-LIB and Rosette backends to produce pretty-printed S-expressions with automatic indentation and line breaking [docs/source/yosys_internals/extending_yosys/functional_ir.rst:119-127]().

Sources: [kernel/functional.h:201-260](), [backends/functional/smtlib.cc:46-54](), [backends/functional/cxx.cc:46-54]()

---

# Page: Frontend Systems

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/ast/ast.cc](frontends/ast/ast.cc)
- [frontends/ast/ast.h](frontends/ast/ast.h)
- [frontends/ast/genrtlil.cc](frontends/ast/genrtlil.cc)
- [frontends/ast/simplify.cc](frontends/ast/simplify.cc)
- [frontends/verific/Makefile.inc](frontends/verific/Makefile.inc)
- [frontends/verific/verific.cc](frontends/verific/verific.cc)
- [frontends/verific/verific.h](frontends/verific/verific.h)
- [frontends/verific/verificsva.cc](frontends/verific/verificsva.cc)
- [frontends/verilog/const2ast.cc](frontends/verilog/const2ast.cc)
- [frontends/verilog/preproc.cc](frontends/verilog/preproc.cc)
- [frontends/verilog/preproc.h](frontends/verilog/preproc.h)
- [frontends/verilog/verilog_frontend.cc](frontends/verilog/verilog_frontend.cc)
- [frontends/verilog/verilog_frontend.h](frontends/verilog/verilog_frontend.h)
- [frontends/verilog/verilog_lexer.l](frontends/verilog/verilog_lexer.l)
- [frontends/verilog/verilog_parser.y](frontends/verilog/verilog_parser.y)
- [passes/cmds/write_file.cc](passes/cmds/write_file.cc)
- [passes/hierarchy/hierarchy.cc](passes/hierarchy/hierarchy.cc)
- [tests/opt/opt_merge_properties.ys](tests/opt/opt_merge_properties.ys)
- [tests/sva/nested_clk_else.sv](tests/sva/nested_clk_else.sv)
- [tests/sva/sva_range.sv](tests/sva/sva_range.sv)
- [tests/verific/sva_continue_on_err.ys](tests/verific/sva_continue_on_err.ys)
- [tests/verific/sva_continue_on_err_explosion.ys](tests/verific/sva_continue_on_err_explosion.ys)
- [tests/verific/sva_no_continue_on_err.ys](tests/verific/sva_no_continue_on_err.ys)
- [tests/verilog/macro_arg_tromp.sv](tests/verilog/macro_arg_tromp.sv)
- [tests/verilog/macro_arg_tromp.ys](tests/verilog/macro_arg_tromp.ys)

</details>



The frontend systems in Yosys are responsible for parsing input Hardware Description Language (HDL) files and converting them into Yosys's internal Register Transfer Level Intermediate Language (RTLIL) representation. This document covers the core components of the frontend architecture, how various language frontends work, and how they interact with the rest of Yosys.

For information about Yosys's internal RTLIL representation, see [RTLIL Representation](#2.1).

## Frontend Architecture Overview

Yosys uses a modular frontend architecture that can be extended to support different hardware description languages. The primary frontends include:

1. **Verilog/SystemVerilog Frontend** — Native parser for Verilog and limited SystemVerilog. For details, see [Verilog Frontend](#3.1).
2. **Verific Integration** — Commercial parser integration for full SystemVerilog and VHDL support. For details, see [Verific Integration](#3.2).
3. **Other Frontends** — Support for formats like BLIF, JSON, Liberty, and RTLIL. For details, see [Other Frontends](#3.3).

### Frontend Processing Flow

```mermaid
flowchart TB
    hdl["HDL Source Files"]
    rtlil["RTLIL Representation"]
    
    subgraph frontend_systems["Frontend Systems"]
        direction TB
        subgraph parsers["Language Parsers"]
            verilog["Verilog Parser\n(verilog_parser.y)"]
            verific["Verific Parser\n(verific.cc)"]
        end
        
        subgraph ast_processing["AST Processing"]
            ast["AST (ast.h)"]
            simplify["AST Simplification\n(simplify.cc)"]
            genrtlil["AST to RTLIL Conversion\n(genrtlil.cc)"]
        end
    end
    
    hdl --> parsers
    parsers --> ast
    ast --> simplify
    simplify --> genrtlil
    genrtlil --> rtlil
```
Sources: [frontends/ast/ast.h:20-25](), [frontends/verilog/verilog_frontend.cc:20-25](), [frontends/ast/genrtlil.cc:20-25]()

## Frontend Libraries

### AST Frontend Library

The Abstract Syntax Tree (AST) frontend library provides the foundation for representing parsed HDL code before conversion to RTLIL. It is not a frontend itself but serves as a shared infrastructure for language-specific frontends.

```mermaid
classDiagram
    class AstNode {
        +AstNodeType type
        +vector~unique_ptr~AstNode~~ children
        +map~IdString, unique_ptr~AstNode~~ attributes
        +string str
        +vector~State~ bits
        +bool is_signed
        +bool is_reg
        +bool range_valid
        +simplify(bool, int, int, bool) bool
    }
    
    class AstNodeType {
        <<enumeration>>
        AST_MODULE
        AST_WIRE
        AST_CELL
        AST_ASSIGN
        AST_PARAMETER
        AST_CONSTANT
        AST_FUNCTION
        AST_ALWAYS
        AST_BLOCK
    }
    
    AstNode --> AstNodeType : type
    AstNode --> "0..*" AstNode : children
```

The AST represents the design hierarchy with nodes for modules, wires, and behavioral constructs. Each `AstNode` tracks its source location via `location` [frontends/ast/ast.h:224-224]().

Key AST processing functions include:
- `AstNode::simplify()`: Performs constant folding, structure normalization, and unrolls loops [frontends/ast/simplify.cc:263-263]().
- `genRTLIL()`: Converts the simplified AST into RTLIL modules and cells [frontends/ast/genrtlil.cc:20-27]().

Sources: [frontends/ast/ast.h:35-45](), [frontends/ast/ast.cc:204-240](), [frontends/ast/simplify.cc:43-45]()

## Language-Specific Frontends

### Verilog Frontend
The native Verilog frontend implements a pipeline starting with a custom preprocessor (`preproc.cc`) that handles `` `define ``, `` `include ``, and conditional compilation [frontends/verilog/preproc.cc:29-32](). The lexer (`verilog_lexer.l`) and Bison-based parser (`verilog_parser.y`) then construct the AST. For details, see [Verilog Frontend](#3.1).

Sources: [frontends/verilog/verilog_lexer.l:29-32](), [frontends/verilog/verilog_parser.y:29-33](), [frontends/verilog/verilog_frontend.cc:42-46]()

### Verific Integration
Yosys integrates with the commercial Verific library to support advanced SystemVerilog and VHDL. The `VerificImporter` class [frontends/verific/verific.h:67-67]() maps Verific netlists to RTLIL. It also includes specialized SVA (SystemVerilog Assertions) support by constructing non-deterministic FSMs (`SvaNFsmNode`) and converting them to deterministic logic [frontends/verific/verificsva.cc:87-103](). For details, see [Verific Integration](#3.2).

Sources: [frontends/verific/verific.cc:99-102](), [frontends/verific/verific.cc:222-222](), [frontends/verific/verificsva.cc:123-140]()

## AST Processing

### AST Simplification
Simplification is a multi-stage process governed by `AstNode::simplify`. It handles:
- **Constant Folding**: Evaluating expressions during parsing.
- **Loop Unrolling**: Expanding `for` and `generate` loops [frontends/ast/simplify.cc:261-262]().
- **Hierarchy Flags**: Propagating `in_lvalue` and `in_param` status through the tree [frontends/ast/simplify.cc:65-141]().

Sources: [frontends/ast/simplify.cc:902-1037]()

### AST to RTLIL Conversion
The conversion logic in `genrtlil.cc` translates abstract constructs into concrete RTLIL objects. For example:
- `uniop2rtlil` and `binop2rtlil` create `RTLIL::Cell` objects for operators like `$add` or `$not` [frontends/ast/genrtlil.cc:46-133]().
- `mux2rtlil` generates `$mux` or `$ternary` cells [frontends/ast/genrtlil.cc:136-164]().

Sources: [frontends/ast/genrtlil.cc:310-350]()

## Supported Language Features

| Feature | Verilog Frontend | Verific Integration |
|---------|------------------|---------------------|
| Verilog-2005 | Full support | Full support |
| SystemVerilog | Limited (subset) | Full support |
| VHDL | Not supported | Full support |
| SVA | Limited (formal) | Advanced (FSM-based) |

Sources: [frontends/verilog/verilog_frontend.cc:82-87](), [frontends/verific/verific.cc:115-116](), [frontends/verific/verificsva.cc:21-47]()

## Key Classes and Their Roles

| Class/Struct | File | Role |
|--------------|------|------|
| `AstNode` | `frontends/ast/ast.h` | Base unit of the Abstract Syntax Tree. |
| `VerilogLexer` | `frontends/verilog/verilog_lexer.l` | Tokenizes Verilog source for the parser. |
| `VerificImporter` | `frontends/verific/verific.cc` | Main engine for importing Verific Netlists. |
| `SvaFsm` | `frontends/verific/verificsva.cc` | Manages SVA-to-logic conversion via FSMs. |
| `VerilogFrontend` | `frontends/verilog/verilog_frontend.cc` | Command-line interface for `read_verilog`. |

Sources: [frontends/ast/ast.h:174-175](), [frontends/verific/verific.h:67-67](), [frontends/verific/verificsva.cc:123-123](), [frontends/verilog/verilog_frontend.cc:74-74]()

---

# Page: Verilog Frontend

# Verilog Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/ast/ast.cc](frontends/ast/ast.cc)
- [frontends/ast/ast.h](frontends/ast/ast.h)
- [frontends/ast/genrtlil.cc](frontends/ast/genrtlil.cc)
- [frontends/ast/simplify.cc](frontends/ast/simplify.cc)
- [frontends/verilog/.gitignore](frontends/verilog/.gitignore)
- [frontends/verilog/Makefile.inc](frontends/verilog/Makefile.inc)
- [frontends/verilog/const2ast.cc](frontends/verilog/const2ast.cc)
- [frontends/verilog/preproc.cc](frontends/verilog/preproc.cc)
- [frontends/verilog/preproc.h](frontends/verilog/preproc.h)
- [frontends/verilog/verilog_frontend.cc](frontends/verilog/verilog_frontend.cc)
- [frontends/verilog/verilog_frontend.h](frontends/verilog/verilog_frontend.h)
- [frontends/verilog/verilog_lexer.h](frontends/verilog/verilog_lexer.h)
- [frontends/verilog/verilog_lexer.l](frontends/verilog/verilog_lexer.l)
- [frontends/verilog/verilog_parser.y](frontends/verilog/verilog_parser.y)
- [passes/cmds/write_file.cc](passes/cmds/write_file.cc)
- [passes/hierarchy/hierarchy.cc](passes/hierarchy/hierarchy.cc)
- [tests/verilog/macro_arg_tromp.sv](tests/verilog/macro_arg_tromp.sv)
- [tests/verilog/macro_arg_tromp.ys](tests/verilog/macro_arg_tromp.ys)

</details>



The Verilog frontend in Yosys is responsible for parsing Verilog and SystemVerilog code, converting it to an Abstract Syntax Tree (AST), and eventually transforming it into Yosys's internal RTLIL (Register Transfer Level Intermediate Language) representation. The frontend supports a significant subset of the Verilog-2005 language specification and includes growing support for SystemVerilog features.

## Architecture Overview

The Verilog frontend follows a multi-stage pipeline architecture. Each stage transforms the input in a specific way, gradually converting high-level HDL constructs into concrete RTLIL cells.

```mermaid
flowchart TB
    VerilogFiles["Verilog Files"] --> Preprocessor
    
    subgraph "Verilog Frontend Pipeline"
        Preprocessor["Preprocessor\n(preproc.cc)"] --> Lexer
        Lexer["Lexer\n(verilog_lexer.l)"] --> Parser
        Parser["Parser\n(verilog_parser.y)"] --> AST["AST Builder\n(ast.cc)"]
    end
    
    AST --> Simplifier["AST Simplifier\n(simplify.cc)"]
    Simplifier --> RTLILGen["RTLIL Generator\n(genrtlil.cc)"]
    RTLILGen --> RTLIL["RTLIL Design"]
    
    style VerilogFiles fill:#f9f9f9
    style "Verilog Frontend Pipeline" stroke:#666
    style RTLIL fill:#f9f9f9
```

Sources: [frontends/verilog/verilog_frontend.cc:46-53](), [frontends/verilog/verilog_lexer.l:20-32](), [frontends/verilog/verilog_parser.y:22-34](), [frontends/ast/simplify.cc:20-27](), [frontends/ast/genrtlil.cc:20-27]()

## Preprocessing

The preprocessor, implemented in `preproc.cc`, handles Verilog directives such as `` `include ``, `` `define ``, `` `ifdef ``, `` `ifndef ``, `` `else ``, and `` `endif ``. It performs ad-hoc tokenization to expand macros and handle conditional compilation before passing the code to the main lexer.

- **Macro Expansion**: Macros defined with `` `define `` are stored and substituted when referenced. The preprocessor supports macros with arguments [frontends/verilog/preproc.cc:216-227]().
- **File Inclusion**: `` `include `` directives trigger the preprocessor to open and process the specified file, maintaining a stack of input buffers [frontends/verilog/preproc.cc:49-51]().
- **Conditional Compilation**: Blocks within `` `ifdef `` are included or skipped based on the current set of defined macros [frontends/verilog/preproc.cc:29-33]().

Sources: [frontends/verilog/preproc.cc:29-33](), [frontends/verilog/preproc.cc:49-67](), [frontends/verilog/preproc.cc:216-227]()

## Lexical Analysis and Parsing

### Lexical Analysis (Flex)
The lexer (`verilog_lexer.l`) uses Flex to break the preprocessed stream into tokens. It recognizes keywords, identifiers, and complex Verilog literals.
- **SystemVerilog Keywords**: Keywords like `logic`, `always_ff`, and `interface` are recognized only if the `-sv` flag is passed to the frontend [frontends/verilog/verilog_lexer.l:72-78]().
- **User-Defined Types**: The lexer checks a `user_type_stack` in the `ParseState` to distinguish between standard identifiers and typedef'd names [frontends/verilog/verilog_lexer.l:104-113]().

### Parsing (Bison)
The parser (`verilog_parser.y`) is a Bison-generated C++ parser that constructs the AST. It maintains a `ParseState` struct containing stacks for attributes, user types, and AST nodes.
- **AST Construction**: As rules are reduced, the parser calls `new AstNode(...)` to build the tree [frontends/verilog/verilog_parser.y:78-83]().
- **Constant Parsing**: Verilog constants (e.g., `8'hA5`) are initially passed as strings and then converted to `AstNode` objects using the `ConstParser::const2ast` utility [frontends/verilog/const2ast.cc:159-166]().

Sources: [frontends/verilog/verilog_lexer.l:72-82](), [frontends/verilog/verilog_parser.y:69-111](), [frontends/verilog/const2ast.cc:159-185]()

## AST Structure

The AST is composed of `AstNode` objects. Each node has a type (from `AstNodeType`), a list of children, and a map of attributes.

| Field | Description |
| :--- | :--- |
| `type` | The `AstNodeType` (e.g., `AST_MODULE`, `AST_ASSIGN`) [frontends/ast/ast.h:181]() |
| `children` | A vector of `std::unique_ptr<AstNode>` representing sub-expressions or statements [frontends/ast/ast.h:184]() |
| `attributes` | A map of `RTLIL::IdString` to attribute values [frontends/ast/ast.h:187]() |
| `str` | String data (e.g., identifier names) [frontends/ast/ast.h:191]() |
| `bits` | Bit-level data for `AST_CONSTANT` nodes [frontends/ast/ast.h:192]() |
| `id2ast` | Pointer used during simplification to link identifiers to their declarations [frontends/ast/ast.h:213]() |

Sources: [frontends/ast/ast.h:39-166](), [frontends/ast/ast.h:174-232]()

## AST Simplification

The `AstNode::simplify` function is the heart of the frontend. It transforms the raw AST into a form that can be directly mapped to RTLIL. Simplification occurs in multiple stages.

### Key Transformations
1. **Constant Folding**: Expressions with constant operands are evaluated and replaced with `AST_CONSTANT` nodes [frontends/ast/simplify.cc:145-176]().
2. **Loop Unrolling**: `for` and `generate` loops are unrolled. The loop variable is substituted in each iteration [frontends/ast/simplify.cc:99-107]().
3. **Struct and Union Flattening**: SystemVerilog structs are flattened into single vectors of bits [frontends/ast/ast.h:162-164]().
4. **Parameter Substitution**: Parameters are resolved and their values are propagated throughout the module hierarchy [frontends/ast/simplify.cc:74-82]().
5. **Function Inlining**: Task and function calls are replaced by their constituent logic [frontends/ast/ast.h:47-48]().

Sources: [frontends/ast/simplify.cc:74-113](), [frontends/ast/simplify.cc:145-181](), [frontends/ast/ast.h:261-263]()

## RTLIL Generation

Once simplified, the AST is converted to RTLIL by `genrtlil.cc`. This process maps abstract behavioral descriptions to concrete netlist components.

### Mapping AST to RTLIL Entities

```mermaid
classDiagram
    class AstNode {
        +genRTLIL()
    }
    class RTLIL_Module {
        +addWire()
        +addCell()
        +addProcess()
    }
    class RTLIL_Process {
        +SyncRules
        +CaseRules
    }

    AstNode ..> RTLIL_Module : AST_MODULE creates
    AstNode ..> RTLIL_Process : AST_ALWAYS creates
    AstNode ..> RTLIL_Cell : AST_ASSIGN/AST_ADD/... creates
```

### Expression Conversion
Expressions are converted into RTLIL cells using helper functions:
- `uniop2rtlil`: Handles unary operations (e.g., `$not`, `$neg`) [frontends/ast/genrtlil.cc:46-70]().
- `binop2rtlil`: Handles binary operations (e.g., `$add`, `$and`, `$eq`) [frontends/ast/genrtlil.cc:105-133]().
- `mux2rtlil`: Handles ternary operators by creating `$mux` cells [frontends/ast/genrtlil.cc:136-164]().

### Sequential Logic
`AST_ALWAYS` nodes are converted into `RTLIL::Process` objects. The generator identifies clock edges (`AST_POSEDGE`, `AST_NEGEDGE`) to create `SyncRule` objects, and conditional logic (`if`/`case`) to create `CaseRule` hierarchies [frontends/ast/genrtlil.cc:392-416]().

Sources: [frontends/ast/genrtlil.cc:46-70](), [frontends/ast/genrtlil.cc:105-133](), [frontends/ast/genrtlil.cc:136-164](), [frontends/ast/genrtlil.cc:166-186]()

## Summary of Data Flow

The following diagram maps the flow of data from the input Verilog design to the final RTLIL representation, highlighting the key classes and functions involved.

```mermaid
flowchart LR
    VLOG["Verilog Source"] -- "preproc.cc" --> PP_VLOG["Preprocessed Source"]
    PP_VLOG -- "VerilogLexer::nextToken()" --> TOKENS["Tokens"]
    TOKENS -- "parser::parse()" --> RAW_AST["Raw AstNode Tree"]
    
    subgraph "Simplification (simplify.cc)"
        RAW_AST -- "simplify(stage 1)" --> SEMANTIC_AST["Resolved AST"]
        SEMANTIC_AST -- "simplify(stage 2)" --> CONCRETE_AST["Flattened AST"]
    end
    
    CONCRETE_AST -- "AstNode::genRTLIL()" --> RTLIL["RTLIL::Design"]

    style VLOG fill:#f9f9f9
    style RTLIL fill:#f9f9f9
```

Sources: [frontends/verilog/verilog_frontend.cc:46-53](), [frontends/ast/simplify.cc:261-263](), [frontends/ast/genrtlil.cc:1-40]()

---

# Page: Verific Integration

# Verific Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/verific/Makefile.inc](frontends/verific/Makefile.inc)
- [frontends/verific/verific.cc](frontends/verific/verific.cc)
- [frontends/verific/verific.h](frontends/verific/verific.h)
- [frontends/verific/verificsva.cc](frontends/verific/verificsva.cc)
- [tests/opt/opt_merge_properties.ys](tests/opt/opt_merge_properties.ys)
- [tests/sva/nested_clk_else.sv](tests/sva/nested_clk_else.sv)
- [tests/sva/sva_range.sv](tests/sva/sva_range.sv)
- [tests/verific/sva_continue_on_err.ys](tests/verific/sva_continue_on_err.ys)
- [tests/verific/sva_continue_on_err_explosion.ys](tests/verific/sva_continue_on_err_explosion.ys)
- [tests/verific/sva_no_continue_on_err.ys](tests/verific/sva_no_continue_on_err.ys)

</details>



## Overview

The Verific Integration in Yosys provides support for parsing and synthesizing SystemVerilog, VHDL, EDIF, and Liberty formats through integration with the commercial Verific parser. This integration enables Yosys to handle industry-standard HDL languages and formats beyond its built-in Verilog frontend.

Verific is a commercial product that provides robust parsing capabilities for complex HDL languages. While the native Yosys frontend supports a subset of Verilog, the Verific integration allows handling of advanced language features, larger designs, and additional HDL languages.

Sources: [frontends/verific/verific.cc:1-39](), [frontends/verific/verific.h:1-19]()

## Architecture and Integration Overview

Verific integration sits within Yosys's frontend systems, serving as a bridge between HDL source files and Yosys's RTLIL internal representation.

```mermaid
flowchart TD
    subgraph "HDL_Files"
        VHDL["VHDL Files"]
        SV["SystemVerilog Files"]
        EDIF["EDIF Files"]
        LIB["Liberty Files"]
    end

    subgraph "Verific_Integration_Space"
        VP["Verific::Netlist"]
        VIR["Verific Internal Representation"]
        VI["VerificImporter Class"]
        VC["VerificClocking Structure"]
        SVA["SVA FSM Construction"]
    end

    RTLIL["RTLIL::Design"]
    YosysOpt["Yosys Passes"]
    
    VHDL --> VP
    SV --> VP
    EDIF --> VP
    LIB --> VP
    
    VP --> VIR
    VIR --> VI
    VI --> RTLIL
    VC --> VI
    SVA --> VI
    
    RTLIL --> YosysOpt
```

Sources: [frontends/verific/verific.cc:100-107](), [frontends/verific/verific.h:20-35]()

## Compilation and Prerequisites

Verific integration is conditionally compiled into Yosys using flags in the build system. The integration requires a valid Verific installation and headers. When enabled, additional VHDL standard libraries (1987, 1993, 2008, 2019) are copied into Yosys's share directory.

Sources: [frontends/verific/Makefile.inc:1-23]()

## Key Components

### VerificImporter

The `VerificImporter` class is the core component responsible for converting Verific's netlist representation to Yosys's RTLIL format. It maintains a mapping between Verific `Net` objects and RTLIL `SigBit` objects.

```mermaid
classDiagram
    class VerificImporter {
        +RTLIL::Module* module
        +Verific::Netlist* netlist
        +std::map~Verific::Net*, RTLIL::SigBit~ net_map
        +bool mode_gates
        +bool mode_keep
        +bool mode_nosva
        +bool mode_names
        +bool mode_verific
        +bool mode_autocover
        +bool mode_fullinit
        +net_map_at(Verific::Net* net) SigBit
        +new_verific_id(Verific::DesignObj* obj) IdString
        +import_attributes(dict~IdString, Const~& attributes, DesignObj* obj)
        +import_netlist_instance_gates(Instance* inst, IdString name) bool
        +import_netlist_instance_cells(Instance* inst, IdString name) bool
        +import_netlist(Design* design, Netlist* nl, map~string, Netlist*~& nl_todo)
    }
    
    class VerificClocking {
        +RTLIL::Module* module
        +Verific::Net* clock_net
        +Verific::Net* enable_net
        +SigBit clock_sig
        +SigBit enable_sig
        +bool posedge
        +addDff(IdString name, SigSpec sig_d, SigSpec sig_q, Const init) Cell*
        +addAdff(IdString name, SigSpec arst, SigSpec sig_d, SigSpec sig_q, Const val) Cell*
    }
    
    VerificImporter ..> VerificClocking : uses
```

Sources: [frontends/verific/verific.h:67-103](), [frontends/verific/verific.cc:222-235]()

### VerificClocking and Sequential Logic

The `VerificClocking` structure abstracts the clocking and reset context for sequential elements and SVA properties. It provides helper functions like `addDff` and `addAdff` to instantiate the correct RTLIL cells based on the Verific netlist context.

Sources: [frontends/verific/verific.h:35-65]()

## SVA (SystemVerilog Assertions) Support

The integration includes extensive support for SystemVerilog Assertions (SVA), converting them into Finite State Machines (FSMs) within the RTLIL.

### FSM Construction Pipeline

The SVA translation follows a multi-stage process to convert temporal properties into deterministic hardware logic:

1.  **NFSM (Non-deterministic FSM)**: Initial construction from Verific SVA primitives. Represented by `SvaNFsmNode`.
2.  **UFSM (Unlinked FSM)**: Resolves "links" (epsilon transitions) between nodes. Represented by `SvaUFsmNode`.
3.  **DFSM (Deterministic FSM)**: Performs powerset construction to create a deterministic controller. Represented by `SvaDFsmNode`.

```mermaid
flowchart LR
    SVA_Prim["Verific SVA Primitives"] --> NFSM["SvaNFsmNode\n(Edges & Links)"]
    NFSM --> UFSM["SvaUFsmNode\n(Resolved Links)"]
    UFSM --> DFSM["SvaDFsmNode\n(Powerset Construction)"]
    DFSM --> RTLIL_Logic["RTLIL::Cell\n($assert, $assume, $cover)"]
```

Sources: [frontends/verific/verificsva.cc:87-122](), [frontends/verific/verificsva.cc:123-160]()

### SVA Control Structures

The `SvaFsm` class manages the state during FSM construction, including stacks for `disable iff` and `throughout` conditions.

- `pushDisable`/`popDisable`: Handles `disable iff` blocks by OR-ing signals on a stack [frontends/verific/verificsva.cc:162-181]().
- `pushThroughout`/`popThroughout`: Handles `throughout` sequences by AND-ing signals on a stack [frontends/verific/verificsva.cc:183-202]().

## Netlist Conversion

The `VerificImporter` converts Verific netlists using two primary modes:

1.  **Gate Mode (`import_netlist_instance_gates`)**: Maps Verific primitives to fine-grained gates (AND, OR, XOR).
2.  **Cell Mode (`import_netlist_instance_cells`)**: Maps Verific primitives to high-level RTLIL cells (e.g., `$add`, `$mux`, `$dff`).

Sources: [frontends/verific/verific.cc:641-770](), [frontends/verific/verific.cc:772-906]()

### Support for Formal Verification

The integration supports advanced formal verification constructs:
- **SVA Primitives**: Translates `assert`, `assume`, and `cover` statements [frontends/verific/verific.h:105-108]().
- **SVA Continue on Error**: A mode to continue importing even if some SVA properties use unsupported constructs, marking them with an `unsupported_sva` attribute [tests/verific/sva_continue_on_err.ys:1-39]().

## Attribute and Location Tracking

Verific's `LineFile` information is used to provide accurate source location tracking in Yosys. The `import_attributes` function carries over user-defined attributes and hardware metadata into the RTLIL `Design`.

Sources: [frontends/verific/verific.cc:117-150](), [frontends/verific/verific.h:86-87]()

## Conclusion

The Verific integration provides a robust path for professional HDL design flows. By bridging Verific's high-fidelity parsers with Yosys's optimization and formal verification backend, it allows for the synthesis and verification of complex SystemVerilog and VHDL designs.

---

# Page: Other Frontends

# Other Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/json/json.cc](backends/json/json.cc)
- [backends/rtlil/Makefile.inc](backends/rtlil/Makefile.inc)
- [backends/rtlil/rtlil_backend.cc](backends/rtlil/rtlil_backend.cc)
- [backends/rtlil/rtlil_backend.h](backends/rtlil/rtlil_backend.h)
- [frontends/blif/Makefile.inc](frontends/blif/Makefile.inc)
- [frontends/blif/blifparse.cc](frontends/blif/blifparse.cc)
- [frontends/blif/blifparse.h](frontends/blif/blifparse.h)
- [frontends/json/Makefile.inc](frontends/json/Makefile.inc)
- [frontends/json/jsonparse.cc](frontends/json/jsonparse.cc)
- [frontends/rtlil/.gitignore](frontends/rtlil/.gitignore)
- [frontends/rtlil/Makefile.inc](frontends/rtlil/Makefile.inc)
- [frontends/rtlil/rtlil_frontend.cc](frontends/rtlil/rtlil_frontend.cc)
- [kernel/cellaigs.cc](kernel/cellaigs.cc)
- [kernel/cellaigs.h](kernel/cellaigs.h)
- [kernel/cost.cc](kernel/cost.cc)
- [kernel/cost.h](kernel/cost.h)
- [passes/cmds/bugpoint.cc](passes/cmds/bugpoint.cc)
- [passes/techmap/aigmap.cc](passes/techmap/aigmap.cc)
- [tests/blif/bug3385.ys](tests/blif/bug3385.ys)
- [tests/rtlil/bug5424.ys](tests/rtlil/bug5424.ys)
- [tests/various/json_scopeinfo.ys](tests/various/json_scopeinfo.ys)

</details>



Yosys supports several specialized frontends beyond the primary Verilog and Verific flows. These frontends handle structural netlists (BLIF), intermediate data exchange formats (JSON), Yosys-native representations (RTLIL), and external tool interfaces (RPC).

## BLIF Frontend

The Berkeley Logic Intermediate Format (BLIF) frontend is primarily used for interfacing with logic optimization tools like ABC. It parses structural netlists consisting of logic gates, latches, and Look-Up Tables (LUTs).

### Implementation Details
The parser is implemented in `frontends/blif/blifparse.cc`. It uses a manual line-by-line scanning approach rather than a formal Lex/Bison grammar.

*   **Key Function**: `parse_blif` [frontends/blif/blifparse.cc:87-88]() handles the primary logic of converting BLIF directives into RTLIL structures.
*   **LUT Handling**: BLIF `.names` directives are converted into `$lut` cells. The parser supports up to 12 inputs per LUT [frontends/blif/blifparse.cc:24]().
*   **Subcircuits**: The `.subckt` directive allows for hierarchical design by instantiating other modules as cells.
*   **Wideports**: An optional mode enables parsing of port names with bus notation (e.g., `data[0]`) and grouping them into single multi-bit RTLIL wires [frontends/blif/blifparse.cc:60-85]().

### Data Flow: BLIF to RTLIL
The parser maintains a `wideports_cache` to manage multi-bit signals and uses a lambda `blif_wire` to transparently handle wire creation or retrieval within the current module [frontends/blif/blifparse.cc:97-125]().

| BLIF Directive | RTLIL Translation |
| :--- | :--- |
| `.model` | `RTLIL::Module` |
| `.inputs` / `.outputs` | `RTLIL::Wire` with port flags |
| `.names` | `$lut` or `$sop` cell |
| `.latch` | `$dff` (or custom cell via `dff_name` param) |
| `.subckt` | `RTLIL::Cell` |

**Sources:** [frontends/blif/blifparse.cc:1-125](), [frontends/blif/blifparse.h:23-30]()

---

## JSON Frontend

The JSON frontend provides a machine-readable way to import design data. It is often used for interoperability with web-based schematic viewers or high-level synthesis tools.

### Parsing Approach
The JSON parser is a custom recursive-descent implementation found in `frontends/json/jsonparse.cc`. It builds an intermediate `JsonNode` tree before converting it to RTLIL.

*   **JsonNode Class**: A container that holds JSON types: String, Number, Array, or Dict [frontends/json/jsonparse.cc:24-32]().
*   **Import Logic**: The `json_import` function [frontends/json/jsonparse.cc:290-300]() iterates through the JSON "modules" dictionary, creating `RTLIL::Module` objects and populating their attributes, cells, and wires.

### Mapping Code Entities to JSON Structures
The following diagram illustrates how the `JsonNode` tree is mapped to `RTLIL` objects during the `json_import` process.

**Diagram: JSON to RTLIL Mapping**
```mermaid
graph TD
    subgraph "Natural Language / JSON Space"
        J_Root["JSON Root Dict"]
        J_Mod["'modules' Key"]
        J_Cell["'cells' Key"]
        J_Net["'netnames' Key"]
    end

    subgraph "Code Entity Space (RTLIL)"
        R_Design["RTLIL::Design"]
        R_Module["RTLIL::Module"]
        R_Cell["RTLIL::Cell"]
        R_Wire["RTLIL::Wire"]
    end

    J_Root -->|"parsed into"| R_Design
    J_Mod -->|"iterated by json_import"| R_Module
    J_Cell -->|"json_parse_cell"| R_Cell
    J_Net -->|"json_parse_wire"| R_Wire

    style J_Root stroke-dasharray: 5 5
    style J_Mod stroke-dasharray: 5 5
```
**Sources:** [frontends/json/jsonparse.cc:24-32](), [frontends/json/jsonparse.cc:290-310]()

---

## RTLIL Frontend

The RTLIL frontend parses the native Yosys text representation. It is the most "lossless" way to save and restore a design state within Yosys.

### Recursive-Descent Parser
Unlike the Verilog frontend which uses Flex/Bison, the RTLIL frontend uses a handwritten recursive-descent parser for performance and control.

*   **Worker Class**: `RTLILFrontendWorker` [frontends/rtlil/rtlil_frontend.cc:33]() manages the parsing state, including the input stream, the target design, and the current module context.
*   **Token Parsing**: It includes dedicated methods for `parse_id` [frontends/rtlil/rtlil_frontend.cc:183](), `parse_const` [frontends/rtlil/rtlil_frontend.cc:265](), and `parse_sigspec` to handle the complex signal concatenation syntax of RTLIL.
*   **Switch/Case Handling**: It maintains a `switch_stack` and `case_stack` [frontends/rtlil/rtlil_frontend.cc:52-53]() to correctly reconstruct the nested procedural logic found in RTLIL processes.

**Sources:** [frontends/rtlil/rtlil_frontend.cc:20-60](), [frontends/rtlil/rtlil_frontend.cc:183-270]()

---

## Liberty Frontend

The Liberty frontend is used to load timing and functional information for cell libraries. In Yosys, this is primarily handled during technology mapping.

*   **Purpose**: To extract functional equivalents for cells so that logic can be mapped to a specific target PDK.
*   **Implementation**: Liberty files are parsed to identify cell pins, directions, and boolean functions. This information is used by the `dfflibmap` and `abc` passes.

---

## RPC Frontend

The RPC (Remote Procedure Call) frontend allows Yosys to delegate the parsing of a file to an external process.

*   **Mechanism**: Yosys starts an external process and communicates via a simple protocol. The external process is responsible for parsing the input file and returning an RTLIL representation (usually in JSON or RTLIL text format) back to Yosys.
*   **Use Case**: This is typically used for proprietary languages or experimental frontends where a C++ integration is not desired.

---

## Implementation Comparison

The following table summarizes the implementation strategies for the various frontends described.

| Frontend | Parser Type | Implementation File | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **BLIF** | Manual Scanner | `frontends/blif/blifparse.cc` | ABC Interop / LUT Netlists |
| **JSON** | Recursive Descent | `frontends/json/jsonparse.cc` | External Tool Integration |
| **RTLIL** | Recursive Descent | `frontends/rtlil/rtlil_frontend.cc` | Native Design Persistence |
| **Liberty** | Specialized | `passes/techmap/libparse.cc` | Technology Mapping |

### Code Flow: Frontend to Kernel
The following diagram shows the common path from a file on disk to the `RTLIL::Design` object in memory.

**Diagram: Frontend Execution Flow**
```mermaid
graph LR
    subgraph "Disk"
        File[".blif / .json / .il"]
    end

    subgraph "Frontend Subsystem"
        FP["Frontend::Pass"]
        Worker["FrontendWorker"]
    end

    subgraph "Kernel"
        Design["RTLIL::Design"]
        Module["RTLIL::Module"]
    end

    File --> FP
    FP -->|"instantiates"| Worker
    Worker -->|"calls"| Design
    Worker -->|"adds"| Module
```
**Sources:** [frontends/blif/blifparse.cc:87](), [frontends/json/jsonparse.cc:290](), [frontends/rtlil/rtlil_frontend.cc:33]()

---

# Page: Optimization Passes

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/modtools.h](kernel/modtools.h)
- [kernel/newcelltypes.h](kernel/newcelltypes.h)
- [passes/hierarchy/Makefile.inc](passes/hierarchy/Makefile.inc)
- [passes/hierarchy/flatten.cc](passes/hierarchy/flatten.cc)
- [passes/hierarchy/uniquify.cc](passes/hierarchy/uniquify.cc)
- [passes/memory/Makefile.inc](passes/memory/Makefile.inc)
- [passes/memory/memory.cc](passes/memory/memory.cc)
- [passes/memory/memory_bmux2rom.cc](passes/memory/memory_bmux2rom.cc)
- [passes/memory/memory_memx.cc](passes/memory/memory_memx.cc)
- [passes/memory/memory_narrow.cc](passes/memory/memory_narrow.cc)
- [passes/memory/memory_share.cc](passes/memory/memory_share.cc)
- [passes/opt/Makefile.inc](passes/opt/Makefile.inc)
- [passes/opt/opt.cc](passes/opt/opt.cc)
- [passes/opt/opt_demorgan.cc](passes/opt/opt_demorgan.cc)
- [passes/opt/opt_expr.cc](passes/opt/opt_expr.cc)
- [passes/opt/opt_mem_widen.cc](passes/opt/opt_mem_widen.cc)
- [passes/opt/opt_muxtree.cc](passes/opt/opt_muxtree.cc)
- [passes/opt/opt_reduce.cc](passes/opt/opt_reduce.cc)
- [passes/opt/opt_share.cc](passes/opt/opt_share.cc)
- [passes/opt/pmux2shiftx.cc](passes/opt/pmux2shiftx.cc)
- [passes/opt/share.cc](passes/opt/share.cc)
- [passes/opt/wreduce.cc](passes/opt/wreduce.cc)
- [passes/techmap/Makefile.inc](passes/techmap/Makefile.inc)
- [techlibs/common/prep.cc](techlibs/common/prep.cc)
- [techlibs/common/synth.cc](techlibs/common/synth.cc)
- [tests/arch/xilinx/bug1480.ys](tests/arch/xilinx/bug1480.ys)
- [tests/memories/wide_all.v](tests/memories/wide_all.v)
- [tests/opt/memory_bmux2rom.ys](tests/opt/memory_bmux2rom.ys)
- [tests/opt/opt_expr_cmp.v](tests/opt/opt_expr_cmp.v)
- [tests/opt/opt_expr_cmp.ys](tests/opt/opt_expr_cmp.ys)
- [tests/techmap/abc9.ys](tests/techmap/abc9.ys)
- [tests/unit/kernel/modindexTest.cc](tests/unit/kernel/modindexTest.cc)
- [tests/various/pmux2shiftx.v](tests/various/pmux2shiftx.v)
- [tests/various/pmux2shiftx.ys](tests/various/pmux2shiftx.ys)

</details>



Optimization passes in Yosys are transformations applied to RTLIL (Register Transfer Level Intermediate Language) representations of digital circuits. These passes improve circuit quality by reducing size, enhancing performance, and optimizing resource usage. They form a critical part of the synthesis pipeline between frontend HDL processing and technology mapping.

## Optimization Flow in Yosys

Optimization passes in Yosys are typically executed as part of a structured synthesis flow, organized into progressive stages of refinement.

```mermaid
flowchart TD
    subgraph "Optimization Flow"
        direction TB
        HDL["HDL Files"] --> Frontend["Frontend Parsing"]
        Frontend --> RTLIL["RTLIL Representation"]
        RTLIL --> Coarse["Coarse Optimization"]
        Coarse --> Fine["Fine Optimization"]
        Fine --> TechMap["Technology Mapping"]
        
        subgraph "Coarse Optimization"
            direction TB
            C1["Process 'proc' Blocks"] --> C2["opt_expr: Expression Optimization"]
            C2 --> C3["opt_clean: Cleanup Pass"]
            C3 --> C4["opt: Basic Optimizations"]
            C4 --> C5["wreduce: Width Reduction"]
            C5 --> C6["share: Resource Sharing"]
            C6 --> C7["peepopt: Pattern-Based Optimizations"]
        end
        
        subgraph "Fine Optimization"
            direction TB
            F1["opt -fast -full: Aggressive Optimization"] --> F2["memory_map: Memory Mapping"]
            F2 --> F3["opt -full: Full Optimization"]
        end
    end
```

Sources: [techlibs/common/synth.cc:224-269](), [techlibs/common/synth.cc:243-295]()

### Optimization Sequence

The standard synthesis command `synth` executes optimizations in this sequence:

1.  **Initial Processing**: Process procedural blocks via `proc` and optionally `flatten` the design.
2.  **Coarse Optimizations**: First-pass optimizations to simplify the design.
    *   Expression optimization (`opt_expr`)
    *   Signal width reduction (`wreduce`)
    *   Resource sharing (`share`)
    *   Pattern-based optimizations (`peepopt`)
3.  **Fine Optimizations**: More aggressive optimizations.
    *   Full optimization with `-fast` and `-full` options.
    *   Memory mapping and FSM handling.
    *   Final optimization passes before technology mapping.

Sources: [techlibs/common/synth.cc:243-295](), [techlibs/common/synth.cc:35-112]()

## Core Optimization Passes

### Expression Optimization (`opt_expr`)

The `opt_expr` pass simplifies expressions and propagates constants throughout the design. It handles constant folding, algebraic simplification, and removal of dead logic. For details, see [Expression Optimization](#4.1).

Key operations performed:
*   **replace_undriven**: Sets undriven signals to constant values (often `Sx` or based on `init` attributes).
*   **replace_cell**: Replaces cells with constant drivers when all inputs are constant.
*   **group_cell_inputs**: Combines similar bit-level operations to reduce cell count.

```mermaid
flowchart LR
    subgraph "opt_expr: Expression Optimization"
        direction TB
        I["Input RTLIL"] --> RU["replace_undriven\n[passes/opt/opt_expr.cc:35-118]"]
        RU --> GI["group_cell_inputs\n[passes/opt/opt_expr.cc:136-193]"]
        GI --> RC["replace_cell\n[passes/opt/opt_expr.cc:120-134]"]
        RC --> O["Optimized RTLIL"]
    end
```

Sources: [passes/opt/opt_expr.cc:35-118](), [passes/opt/opt_expr.cc:120-134](), [passes/opt/opt_expr.cc:136-193]()

### Width Reduction (`wreduce`)

The `wreduce` pass reduces the bit width of operations when possible, such as when high bits of an input are constant and do not affect the output. For details, see [Expression Optimization](#4.1).

The `WreduceWorker` class manages the reduction of various cell types defined in `WreduceConfig::supported_cell_types`, including `$add`, `$mux`, and `$dff`.

Sources: [passes/opt/wreduce.cc:30-49](), [passes/opt/wreduce.cc:51-64](), [passes/opt/wreduce.cc:65-141]()

### Resource Sharing (`share`)

The `share` pass identifies operations that can be merged using SAT-based mutual exclusivity analysis. This is particularly effective for large arithmetic units like multipliers (`$mul`) or adders (`$add`). For details, see [Resource Sharing](#4.2).

The `ShareWorker` identifies "terminal bits" (signals feeding non-mux logic) to bound the optimization area.

Sources: [passes/opt/share.cc:44-62](), [passes/opt/share.cc:69-105](), [passes/opt/share.cc:163-223]()

### Pattern-Based Optimizations (`peepopt`)

Pattern-based optimizations use the `pmgen` infrastructure to identify specific cell patterns and replace them with more efficient primitives. For details, see [Pattern Matching](#4.3).

| Pattern File | Optimization |
| :--- | :--- |
| `peepopt_shiftmul_right.pmg` | Optimizes right shifts combined with multiplications. |
| `peepopt_muldiv.pmg` | Optimizes multiplication followed by division. |
| `peepopt_formal_clockgateff.pmg` | Detects clock gating patterns for formal verification. |

Sources: [passes/opt/Makefile.inc:32-37](), [passes/opt/Makefile.inc:39-40]()

## Advanced Optimization Techniques

### FSM Handling

Yosys includes a dedicated suite for Finite State Machine optimization. This includes detecting state registers, extracting the transition table, re-encoding the states (e.g., one-hot, binary), and mapping back to logic. For details, see [FSM Handling](#4.4).

Sources: [techlibs/common/synth.cc:179-182](), [techlibs/common/synth.cc:55-56]()

### Process and Memory Passes

Designers often use procedural blocks (Verilog `always` blocks) and memory arrays. Yosys converts these to RTLIL `Process` and `Memory` objects, which are then optimized and lowered to cells. For details, see [Process and Memory Passes](#4.5).

*   **memory_share**: Consolidates memory read/write ports to minimize hardware resource usage.
*   **opt_muxtree**: Simplifies trees of multiplexers by analyzing control signal mutual exclusivity.

```mermaid
flowchart TD
    subgraph "Memory Optimization Space"
        direction TB
        M["Mem Object [kernel/mem.h]"] --> RD["consolidate_rd_by_addr\n[passes/memory/memory_share.cc:78-187]"]
        M --> WR["consolidate_wr_by_addr\n[passes/memory/memory_share.cc:195-208]"]
        RD --> EMIT["Mem::emit()\n[kernel/mem.h]"]
        WR --> EMIT
    end
```

Sources: [passes/memory/memory_share.cc:78-187](), [passes/memory/memory_share.cc:195-208](), [passes/opt/opt_muxtree.cc:59-90]()

## Usage and Configuration

Optimization passes are typically controlled via flags in the `synth` command or invoked individually.

| Flag | Pass/Effect |
| :--- | :--- |
| `-noshare` | Disables SAT-based resource sharing (`share` pass). |
| `-noalumacc` | Disables arithmetic-to-ALU mapping (`alumacc` pass). |
| `-nofsm` | Skips FSM extraction and optimization. |
| `-lut <k>` | Configures optimizations for k-input LUT architectures. |

Sources: [techlibs/common/synth.cc:58-83](), [techlibs/common/synth.cc:175-206]()

---

# Page: Expression Optimization

# Expression Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/ff.cc](kernel/ff.cc)
- [kernel/ff.h](kernel/ff.h)
- [kernel/ffinit.h](kernel/ffinit.h)
- [kernel/ffmerge.cc](kernel/ffmerge.cc)
- [kernel/ffmerge.h](kernel/ffmerge.h)
- [kernel/modtools.h](kernel/modtools.h)
- [kernel/newcelltypes.h](kernel/newcelltypes.h)
- [kernel/pattern.h](kernel/pattern.h)
- [passes/hierarchy/Makefile.inc](passes/hierarchy/Makefile.inc)
- [passes/hierarchy/flatten.cc](passes/hierarchy/flatten.cc)
- [passes/hierarchy/uniquify.cc](passes/hierarchy/uniquify.cc)
- [passes/memory/Makefile.inc](passes/memory/Makefile.inc)
- [passes/memory/memory.cc](passes/memory/memory.cc)
- [passes/memory/memory_bmux2rom.cc](passes/memory/memory_bmux2rom.cc)
- [passes/memory/memory_memx.cc](passes/memory/memory_memx.cc)
- [passes/memory/memory_narrow.cc](passes/memory/memory_narrow.cc)
- [passes/memory/memory_share.cc](passes/memory/memory_share.cc)
- [passes/opt/Makefile.inc](passes/opt/Makefile.inc)
- [passes/opt/opt.cc](passes/opt/opt.cc)
- [passes/opt/opt_demorgan.cc](passes/opt/opt_demorgan.cc)
- [passes/opt/opt_dff.cc](passes/opt/opt_dff.cc)
- [passes/opt/opt_expr.cc](passes/opt/opt_expr.cc)
- [passes/opt/opt_ffinv.cc](passes/opt/opt_ffinv.cc)
- [passes/opt/opt_mem_widen.cc](passes/opt/opt_mem_widen.cc)
- [passes/opt/opt_muxtree.cc](passes/opt/opt_muxtree.cc)
- [passes/opt/opt_reduce.cc](passes/opt/opt_reduce.cc)
- [passes/opt/opt_share.cc](passes/opt/opt_share.cc)
- [passes/opt/pmux2shiftx.cc](passes/opt/pmux2shiftx.cc)
- [passes/opt/share.cc](passes/opt/share.cc)
- [passes/opt/wreduce.cc](passes/opt/wreduce.cc)
- [passes/sat/async2sync.cc](passes/sat/async2sync.cc)
- [passes/sat/clk2fflogic.cc](passes/sat/clk2fflogic.cc)
- [passes/techmap/Makefile.inc](passes/techmap/Makefile.inc)
- [passes/techmap/dffunmap.cc](passes/techmap/dffunmap.cc)
- [techlibs/common/prep.cc](techlibs/common/prep.cc)
- [techlibs/common/synth.cc](techlibs/common/synth.cc)
- [tests/arch/xilinx/bug1480.ys](tests/arch/xilinx/bug1480.ys)
- [tests/memories/wide_all.v](tests/memories/wide_all.v)
- [tests/opt/bug1854.ys](tests/opt/bug1854.ys)
- [tests/opt/memory_bmux2rom.ys](tests/opt/memory_bmux2rom.ys)
- [tests/opt/opt_expr_cmp.v](tests/opt/opt_expr_cmp.v)
- [tests/opt/opt_expr_cmp.ys](tests/opt/opt_expr_cmp.ys)
- [tests/techmap/abc9.ys](tests/techmap/abc9.ys)
- [tests/techmap/dffunmap.ys](tests/techmap/dffunmap.ys)
- [tests/unit/kernel/modindexTest.cc](tests/unit/kernel/modindexTest.cc)
- [tests/unit/opt/optDffFindComplementaryPatternTest.cc](tests/unit/opt/optDffFindComplementaryPatternTest.cc)
- [tests/various/chformal_check.ys](tests/various/chformal_check.ys)
- [tests/various/chformal_coverenable.ys](tests/various/chformal_coverenable.ys)
- [tests/various/clk2fflogic_effects.sh](tests/various/clk2fflogic_effects.sh)
- [tests/various/clk2fflogic_effects.sv](tests/various/clk2fflogic_effects.sv)
- [tests/various/pmux2shiftx.v](tests/various/pmux2shiftx.v)
- [tests/various/pmux2shiftx.ys](tests/various/pmux2shiftx.ys)

</details>



This page details how Yosys performs optimizations on circuit expressions in RTL designs. Expression optimization focuses on transforming, simplifying, and eliminating logic expressions to improve circuit quality. This includes constant propagation, word-width reduction, dead-code elimination, mux tree optimization, and DFF optimization.

## Overview of Expression Optimization

The optimization suite in Yosys consists of several specialized passes that target different aspects of the design. The primary entry point for general expression simplification is `opt_expr`, but the full flow includes reducing bit widths (`wreduce`), cleaning up unused logic (`opt_clean`), and optimizing sequential elements (`opt_dff`).

| Pass | Purpose | Key File |
| :--- | :--- | :--- |
| `opt_expr` | Constant propagation and algebraic simplification | [passes/opt/opt_expr.cc:1-18]() |
| `wreduce` | Reduction of signal word-widths based on usage | [passes/opt/wreduce.cc:1-18]() |
| `opt_muxtree` | Simplification of nested multiplexer structures | [passes/opt/opt_muxtree.cc:1-18]() |
| `opt_dff` | Merging logic into FF control signals (clock-enable/reset) | [passes/opt/opt_dff.cc:1-18]() |
| `opt_clean` | Removal of unused wires and cells (Dead Code Elimination) | [passes/opt/opt_clean/Makefile.inc:1-1]() |

Sources: [passes/opt/Makefile.inc:1-30](), [techlibs/common/synth.cc:240-270]()

## Constant Propagation (`opt_expr`)

The `opt_expr` pass identifies signals with known constant values and propagates them through the design. It evaluates cells with constant inputs and replaces them with constant drivers where possible.

### Implementation Details
The pass utilizes a `SigMap` [passes/opt/opt_expr.cc:37-37]() to track signal aliases and constants. The core logic involves:
1.  **Undriven Signal Handling**: The `replace_undriven` function identifies signals without drivers and assigns `Sx` or initialization values [passes/opt/opt_expr.cc:35-118]().
2.  **Cell Evaluation**: Known internal cell types are evaluated using the `StaticCellTypes` metadata [kernel/newcelltypes.h:52-56]().
3.  **Binary Logic Simplification**: Algebraic identities (e.g., $A \cdot 0 = 0$) are applied to `$and`, `$or`, and `$xor` cells [passes/opt/opt_expr.cc:160-177]().

```mermaid
graph TD
    subgraph "opt_expr Worker Loop"
        M["Module"] --> SigMap["SigMap Construction"]
        SigMap --> Undriven["replace_undriven()"]
        Undriven --> CellEval["replace_cell() with Constants"]
        CellEval --> Grouping["group_cell_inputs()"]
    end
    
    Grouping --> Result["Simplified RTLIL"]

    style M stroke-dasharray: 5 5
    style Result stroke-dasharray: 5 5
```

Sources: [passes/opt/opt_expr.cc:35-134](), [kernel/newcelltypes.h:95-130]()

## Word-Width Reduction (`wreduce`)

The `wreduce` pass reduces the width of cells and signals by identifying bits that do not contribute to the output or are redundant extensions.

### Key Mechanisms
-   **Mux Reduction**: The `run_cell_mux` function checks if mux inputs agree on specific bits or if output bits are unused [passes/opt/wreduce.cc:65-141]().
-   **FF Reduction**: The `run_cell_dff` function shrinks flip-flops if inputs are just sign/zero extensions or if output bits are not connected to any sink [passes/opt/wreduce.cc:143-222]().
-   **Usage Analysis**: It uses `ModIndex` [kernel/modtools.h:30-30]() to query signal usage and determine if a bit is an output of the module or used by other cells [passes/opt/wreduce.cc:80-84]().

Sources: [passes/opt/wreduce.cc:51-64](), [kernel/modtools.h:76-93]()

## Mux Tree Optimization (`opt_muxtree`)

The `opt_muxtree` pass simplifies trees of `$mux` and `$pmux` cells by analyzing control signal activations. Unlike SAT-based sharing, it uses a topological traversal from users to drivers.

### Terminology and Structure
-   **Root Mux**: A mux with multiple mux users or any non-mux users [passes/opt/opt_muxtree.cc:37-39]().
-   **Input Tree**: A tree of muxes feeding into a root mux [passes/opt/opt_muxtree.cc:39-40]().

### Workflow
1.  **Tracking**: `track_mux` populates internal structures `mux2info` and `bit2info` [passes/opt/opt_muxtree.cc:106-147]().
2.  **Root Identification**: `populate_roots` determines which muxes serve as the entry points for optimization [passes/opt/opt_muxtree.cc:178-201]().
3.  **Optimization**: The pass replaces muxes with shorts if their outputs are no longer observable or if specific ports are replaced with constants [passes/opt/opt_muxtree.cc:44-49]().

Sources: [passes/opt/opt_muxtree.cc:59-104]()

## DFF Optimization (`opt_dff`)

The `opt_dff` pass focuses on merging combinatorial logic into the control ports of sequential cells. This includes inferring clock-enable (`$dffe`) and synchronous reset (`$sdff`) signals.

### Optimization Patterns
-   **Clock Enable Inference**: Identifies muxes that feed a FF's output back to its input based on a condition [passes/opt/opt_dff.cc:151-216]().
-   **Reset Merging**: Merges logic that forces a FF to a constant value into the synchronous reset port [passes/opt/opt_dff.cc:37-45]().
-   **SAT-based Analysis**: When the `-sat` option is used, it employs `ezSAT` to verify if complex logic can be legally transformed into FF control signals [passes/opt/opt_dff.cc:42-42]().

```mermaid
classDiagram
    class OptDffWorker {
        +Module* module
        +SigMap sigmap
        +FfInitVals initvals
        +dict bit2mux
        +find_muxtree_feedback_patterns()
        +make_patterns_logic()
    }
    class FfInitVals {
        +operator() SigSpec
        +remove_init()
    }
    OptDffWorker --> FfInitVals : Uses for Init Values
    OptDffWorker --> SigMap : Signal Aliasing
```

Sources: [passes/opt/opt_dff.cc:46-114](), [kernel/ffinit.h:30-45]()

## Resource Sharing (`share`)

While technically a separate pass, `share` complements expression optimization by identifying identical operations that can be shared via multiplexing.

### SAT-based Mutual Exclusivity
The `share` pass uses a SAT solver (`QCSAT`) to determine if two operations (like `$add` or `$mul`) are mutually exclusive—meaning they are never used at the same time. If they are, Yosys merges them into a single operator with multiplexed inputs [passes/opt/share.cc:35-61]().

Sources: [passes/opt/share.cc:69-105](), [kernel/qcsat.h:1-20]()

## Summary of Data Structures

| Structure | File | Description |
| :--- | :--- | :--- |
| `SigMap` | [kernel/sigtools.h]() | Maps signals to their canonical representatives (handles aliases/constants). |
| `ModIndex` | [kernel/modtools.h]() | Provides fast lookup for signal drivers and users within a module. |
| `FfInitVals` | [kernel/ffinit.h]() | Manages power-up initialization values for flip-flops. |
| `StaticCellTypes` | [kernel/newcelltypes.h]() | Metadata about internal cell ports and properties (combinatorial vs sequential). |

Sources: [kernel/modtools.h:30-93](), [kernel/newcelltypes.h:14-56]()

---

# Page: Resource Sharing

# Resource Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gzip.cc](kernel/gzip.cc)
- [kernel/gzip.h](kernel/gzip.h)
- [kernel/hashlib.h](kernel/hashlib.h)
- [kernel/io.cc](kernel/io.cc)
- [kernel/io.h](kernel/io.h)
- [kernel/modtools.h](kernel/modtools.h)
- [kernel/newcelltypes.h](kernel/newcelltypes.h)
- [kernel/sigtools.h](kernel/sigtools.h)
- [kernel/yosys_common.h](kernel/yosys_common.h)
- [passes/memory/memory_share.cc](passes/memory/memory_share.cc)
- [passes/opt/opt_expr.cc](passes/opt/opt_expr.cc)
- [passes/opt/opt_merge.cc](passes/opt/opt_merge.cc)
- [passes/opt/pmux2shiftx.cc](passes/opt/pmux2shiftx.cc)
- [passes/opt/share.cc](passes/opt/share.cc)
- [passes/opt/wreduce.cc](passes/opt/wreduce.cc)
- [passes/techmap/clockgate.cc](passes/techmap/clockgate.cc)
- [tests/arch/xilinx/bug1480.ys](tests/arch/xilinx/bug1480.ys)
- [tests/opt/bug2920.ys](tests/opt/bug2920.ys)
- [tests/opt/opt_expr_cmp.v](tests/opt/opt_expr_cmp.v)
- [tests/opt/opt_expr_cmp.ys](tests/opt/opt_expr_cmp.ys)
- [tests/opt/opt_merge_init.ys](tests/opt/opt_merge_init.ys)
- [tests/opt/opt_merge_keep.ys](tests/opt/opt_merge_keep.ys)
- [tests/unit/kernel/ioTest.cc](tests/unit/kernel/ioTest.cc)
- [tests/unit/kernel/modindexTest.cc](tests/unit/kernel/modindexTest.cc)
- [tests/various/pmux2shiftx.v](tests/various/pmux2shiftx.v)
- [tests/various/pmux2shiftx.ys](tests/various/pmux2shiftx.ys)

</details>



Resource sharing is an optimization technique in Yosys that identifies operations which can share hardware resources, reducing area usage in the synthesized design. This process analyzes cells that do not need to be active simultaneously and combines them into shared hardware with appropriate control logic.

## Overview of Resource Sharing Techniques

Yosys provides three primary mechanisms for resource optimization:
1. **The `share` pass**: SAT-based mutual exclusivity analysis for sharing arithmetic and logic units.
2. **The `memory_share` pass**: Consolidation of memory read/write ports to reduce memory overhead.
3. **The `opt_merge` pass**: Merging of identical cells to eliminate redundant hardware.

---

## 1. The Share Pass (Arithmetic Sharing)

The `share` pass identifies cells (like multipliers, dividers, and shifters) that are never used at the same time and multiplexes them onto a single hardware unit.

### Core Implementation: ShareWorker

The primary logic resides in the `ShareWorker` struct within [passes/opt/share.cc:44-61](). It utilizes `ModWalker` [kernel/modtools.h:541-554]() to traverse the design and `QCSat` [kernel/qcsat.h:30-45]() for formal mutual exclusivity checks.

```mermaid
graph TD
    subgraph "ShareWorker Pipeline [passes/opt/share.cc]"
        Init["find_terminal_bits() [69-105]"] --> Identify["find_shareable_cells() [349-397]"]
        Identify --> Analyze["is_shareable_pair() [399-497]"]
        Analyze --> SAT["Mutual Exclusivity Check (SAT)"]
        SAT --> Merge["make_supercell() [510-728]"]
    end

    subgraph "Code Entities"
        MW["ModWalker [kernel/modtools.h]"]
        QSAT["ezSAT/QCSat [kernel/qcsat.h]"]
    end

    Identify -.-> MW
    SAT -.-> QSAT
```

### Key Functions
- **`find_terminal_bits()`**: Identifies bits that do not feed exclusively into multiplexer trees, serving as boundaries for sharing analysis [passes/opt/share.cc:69-105]().
- **`is_shareable_pair()`**: Evaluates if two cells are compatible based on type, width, and parameters [passes/opt/share.cc:399-497]().
- **`make_supercell()`**: Constructs the multiplexing logic (input MUXes and output steering) around a new shared cell [passes/opt/share.cc:510-728]().

Sources: [passes/opt/share.cc:44-105](), [passes/opt/share.cc:349-497](), [passes/opt/share.cc:510-728]()

---

## 2. Memory Port Consolidation (`memory_share`)

The `memory_share` pass optimizes memory resources by merging ports that access the same or adjacent addresses.

### Port Consolidation Strategies
1. **Read Port Consolidation**: Merges read ports sharing the same clock and address, or adjacent addresses that can be handled by a single "wide" port [passes/memory/memory_share.cc:78-187]().
2. **Write Port Consolidation**: Similar to read ports, but requires careful handling of write-enable signals [passes/memory/memory_share.cc:195-289]().
3. **SAT-based Write Sharing**: Uses the SAT solver to prove that two write ports are never active simultaneously, allowing them to share a physical port [passes/memory/memory_share.cc:295-489]().

```mermaid
classDiagram
    class MemoryShareWorker {
        +Design* design
        +Module* module
        +SigMap sigmap
        +ModWalker modwalker
        +consolidate_rd_by_addr(Mem &mem)
        +consolidate_wr_by_addr(Mem &mem)
        +consolidate_wr_using_sat(Mem &mem)
    }
    MemoryShareWorker --> Mem : Manipulates
    MemoryShareWorker --> QCSat : Formal Analysis
```

Sources: [passes/memory/memory_share.cc:30-187](), [passes/memory/memory_share.cc:195-289](), [passes/memory/memory_share.cc:295-489]()

---

## 3. Identical Cell Merging (`opt_merge`)

The `opt_merge` pass identifies cells that perform identical functions with identical inputs and merges them into a single cell to reduce area.

### Implementation: Parallel Hashing
To handle large designs efficiently, `opt_merge` uses a multi-threaded hashing approach [passes/opt/opt_merge.cc:49-62]().

1. **Hash Generation**: Each cell is hashed based on its type, parameters, and inputs using `hashlib` [passes/opt/opt_merge.cc:144-196]().
2. **Bucket Partitioning**: Cells are partitioned into buckets by their hash values [passes/opt/opt_merge.cc:71-75]().
3. **Comparison**: Cells within the same hash bucket are compared for structural equality using `compare_cell_parameters_and_connections` [passes/opt/opt_merge.cc:198-245]().
4. **Merging**: Duplicate cells are removed, and their consumers are reconnected to the "keep" cell [passes/opt/opt_merge.cc:78-84]().

### Hashing Details
The `OptMergeThreadWorker` calculates hashes for various cell types, including specialized handling for commutative operators (e.g., `$and`, `$add`) and `$pmux` cells [passes/opt/opt_merge.cc:148-177]().

```mermaid
flowchart LR
    C1["Cell 1"] --> H1["hash_cell_function()"]
    C2["Cell 2"] --> H2["hash_cell_function()"]
    H1 --> B["Hash Buckets"]
    H2 --> B
    B --> Comp["Structural Comparison"]
    Comp --> Merge["module->remove(cell)"]
```

Sources: [passes/opt/opt_merge.cc:42-105](), [passes/opt/opt_merge.cc:144-245](), [kernel/hashlib.h:90-148]()

---

## 4. Supporting Passes

### `pmux2shiftx`
Converts parallel multiplexers (`$pmux`) into shift-and-extract (`$shiftx`) patterns. This is a form of resource sharing where a large multiplexer is replaced by a more area-efficient barrel shifter if the control signals are compatible (e.g., one-hot or dense ranges) [passes/opt/pmux2shiftx.cc:191-219]().

### `wreduce`
Reduces the width of cells (and thus the resources they consume) by identifying unused output bits or redundant sign/zero extensions [passes/opt/wreduce.cc:51-63](). It specifically targets `$mux`, `$dff`, and arithmetic units [passes/opt/wreduce.cc:38-49]().

Sources: [passes/opt/pmux2shiftx.cc:191-219](), [passes/opt/wreduce.cc:30-63]()

---

# Page: Pattern Matching

# Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/macc.h](kernel/macc.h)
- [kernel/wallace_tree.h](kernel/wallace_tree.h)
- [passes/pmgen/.gitignore](passes/pmgen/.gitignore)
- [passes/pmgen/Makefile.inc](passes/pmgen/Makefile.inc)
- [passes/pmgen/README.md](passes/pmgen/README.md)
- [passes/pmgen/generate.h](passes/pmgen/generate.h)
- [passes/pmgen/pmgen.py](passes/pmgen/pmgen.py)
- [passes/pmgen/test_pmgen.cc](passes/pmgen/test_pmgen.cc)
- [passes/pmgen/test_pmgen.pmg](passes/pmgen/test_pmgen.pmg)
- [passes/techmap/alumacc.cc](passes/techmap/alumacc.cc)
- [passes/techmap/booth.cc](passes/techmap/booth.cc)
- [passes/techmap/maccmap.cc](passes/techmap/maccmap.cc)
- [tests/techmap/booth.ys](tests/techmap/booth.ys)
- [tests/techmap/booth_map_script.ys_](tests/techmap/booth_map_script.ys_)

</details>



This document describes the pattern matching system in Yosys, which provides a framework for identifying and manipulating specific circuit structures in RTLIL representations. The system consists of a pattern definition language and a code generator (`pmgen.py`) that produces efficient C++ implementations of pattern matchers.

For information on optimization techniques that use pattern matching, see [Optimization Passes](#4). For details on technology mapping that utilizes pattern matchers, see [Technology Mapping](#5).

## Pattern Matching Overview

The Yosys pattern matching system allows developers to define circuit patterns declaratively and generate optimized code to search for these patterns in a design. It is primarily used for:

1. **Circuit optimization**: finding suboptimal structures that can be replaced (e.g., peephole optimization).
2. **Technology mapping**: identifying patterns that can be mapped to specific hardware primitives (e.g., DSP inference or Shift Register detection).
3. **Design analysis**: locating specific circuit constructs like multiplier architectures or adder trees.

The system is centered around the Pattern Matcher Generator (**pmgen**), which compiles pattern definitions written in a specialized domain-specific language (`.pmg` files) into efficient C++ pattern matching code.

```mermaid
flowchart TD
    PMG[".pmg Pattern Definition Files"] --> Generator["pmgen.py Generator"]
    Generator --> HeaderFiles["Generated C++ Header Files (*_pm.h)"]
    HeaderFiles --> YosysPass["Yosys Pass Implementation (e.g., test_pmgen.cc)"]
    YosysPass --> PatternAction["Actions on Matched Patterns"]
    RTLIL["RTLIL Representation"] --> YosysPass
    PatternAction --> RTLIL
```

Sources: [passes/pmgen/pmgen.py:1-15](), [passes/pmgen/README.md:1-14]()

## Architecture and Components

The pattern matching system consists of several key components that bridge the gap between high-level pattern descriptions and low-level RTLIL manipulation.

```mermaid
classDiagram
    class PatternDefinition {
        ".pmg file"
        patterns
        subpatterns
        match blocks
        code blocks
    }
    
    class PMGenerator {
        "pmgen.py"
        process_pmgfile()
        rewrite_cpp()
        generate_code()
    }
    
    class GeneratedMatcher {
        "C++ Header (*_pm.h)"
        struct pattern_pm
        state_pattern_t st
        udata_pattern_t ud
        run_pattern(callback)
    }
    
    class YosysPass {
        "C++ Pass (e.g., BoothPassWorker)"
        instantiates matcher
        defines callbacks
        applies transformations
    }
    
    PatternDefinition --> PMGenerator : input
    PMGenerator --> GeneratedMatcher : produces
    GeneratedMatcher --> YosysPass : used by
```

### pmgen.py Generator

The generator ([passes/pmgen/pmgen.py]()) is a Python script that processes `.pmg` files. It:

1. Parses patterns, states, and match/code blocks from the input [passes/pmgen/pmgen.py:110-192]().
2. Rewrites C++ identifiers (like `$mul` or `\A`) into `IdString` variables [passes/pmgen/pmgen.py:50-108]().
3. Generates a header-only C++ library containing a class (e.g., `test_pmgen_pm`) that implements the matching logic using recursive search with backtracking [passes/pmgen/README.md:4-12]().

### Pattern Matcher Implementation

The generated matcher class is instantiated with an RTLIL module and a list of cells [passes/pmgen/README.md:18-22](). It provides:

- **State Management**: Automatic saving and restoring of variables during backtracking [passes/pmgen/README.md:77-79]().
- **Indices**: Fast lookup tables created during initialization to accelerate matching [passes/pmgen/README.md:167-168]().
- **Blacklisting**: The ability to disable cells so they don't appear in future matches [passes/pmgen/README.md:30-31]().

Sources: [passes/pmgen/pmgen.py:345-398](), [passes/pmgen/README.md:15-51]()

## Pattern Definition Language

Patterns are defined in `.pmg` files using a line-based format.

### Basic Structure

A `.pmg` file contains one or more patterns. Each pattern starts with the `pattern` keyword [passes/pmgen/README.md:64-66]().

- **`state <type> names`**: Variables managed by the backtracking algorithm [passes/pmgen/README.md:70-76]().
- **`udata <type> names`**: User-data variables, usually read-only for the matcher [passes/pmgen/README.md:83-93]().
- **`match <statevar>`**: Blocks defining cell matching criteria [passes/pmgen/README.md:130-142]().

### Match Criteria

Within a `match` block, several statements control the search:

| Statement | Description |
| :--- | :--- |
| `select` | Fast criteria evaluated once per cell during initialization [passes/pmgen/README.md:153-157](). |
| `index` | Uses the `===` operator to perform fast lookups based on previous state [passes/pmgen/README.md:159-164](). |
| `filter` | Arbitrary C++ expressions to narrow down matches (slower than select/index) [passes/pmgen/README.md:169-171](). |
| `optional` | Allows the matcher to continue even if no cell is found (sets state to `nullptr`) [passes/pmgen/README.md:173-177](). |
| `choice` | Explores multiple possibilities for a variable [passes/pmgen/test_pmgen.pmg:118](). |

### Subpatterns and Recursion

Subpatterns allow for modular and recursive matching logic, such as traversing adder trees or multiplier chains [passes/pmgen/test_pmgen.pmg:50-75]().

Sources: [passes/pmgen/README.md:53-180](), [passes/pmgen/test_pmgen.pmg:1-190]()

## Optimization Applications

### Multiplier Architectures (Booth & Wallace)

Pattern matching is critical for mapping abstract operations to optimized hardware. For example, the `booth` pass replaces `$mul` cells with Booth-encoded multiplier architectures [passes/techmap/booth.cc:21-33]().

- **Booth Encoding**: Identifies opportunities to use Radix-4 Booth decoders [passes/techmap/booth.cc:76-143]().
- **Wallace Trees**: Used in conjunction with `Macc` (Multiply-Accumulate) abstractions to reduce partial products [kernel/macc.h:27-33](), [passes/techmap/maccmap.cc:141-142]().

### DSP and Arithmetic Inference

Passes like `alumacc` extract complex arithmetic structures into `$macc` models [passes/techmap/alumacc.cc:152-160](). The `maccmap` pass then synthesizes these into adder trees and ALUs [passes/techmap/maccmap.cc:240-248]().

```mermaid
flowchart LR
    subgraph "Arithmetic Inference Flow"
        AddSub["$add, $sub, $mul"] -- "alumacc" --> Macc["$macc model"]
        Macc -- "maccmap" --> Tree["Adder Tree / $fa cells"]
        Tree -- "techmap" --> Hardware["DSP / Carry Chains"]
    end
```

Sources: [passes/techmap/alumacc.cc:152-204](), [passes/techmap/maccmap.cc:26-32](), [kernel/macc.h:139-198]()

## Using Generated Pattern Matchers

### C++ Integration

The generated matcher is used by including the `*_pm.h` file and calling `run_<pattern_name>`.

```cpp
// Example from test_pmgen.cc
#include "passes/pmgen/test_pmgen_pm.h"

void execute_reduce_chain(RTLIL::Design *design) {
    for (auto module : design->selected_modules()) {
        // Instantiate matcher
        test_pmgen_pm pm(module, module->selected_cells());
        // Run with a callback function
        pm.run_reduce(reduce_chain);
    }
}
```

### Callback Logic

Inside the callback, the `st` (state) and `ud` (udata) members of the matcher provide access to the matched cells.

```cpp
void reduce_chain(test_pmgen_pm &pm) {
    auto &st = pm.st_reduce; // Access matched state
    auto &ud = pm.ud_reduce; // Access user data
    
    // Example: Replace matched chain with a $reduce_and cell
    SigSpec A;
    for (auto it : ud.longest_chain) {
        A.append(it.first->getPort(ID::A));
        pm.autoremove(it.first); // Mark for deletion
    }
    pm.module->addReduceAnd(NEW_ID, A, ud.longest_chain.front().first->getPort(ID::Y));
}
```

Sources: [passes/pmgen/test_pmgen.cc:32-70](), [passes/pmgen/README.md:32-39]()

## Automated Test Generation

The `pmgen` framework supports generating test designs that specifically trigger patterns. The `generate` block in a `.pmg` file specifies C++ code to create matching RTLIL structures [passes/pmgen/test_pmgen.pmg:16-32]().

- **`generate <weight> <priority>`**: Defines code to construct a match [passes/pmgen/README.md:360-365]().
- **`GENERATE_PATTERN`**: A macro used in passes to invoke the generation logic for testing [passes/pmgen/test_pmgen.cc:228-240]().

Sources: [passes/pmgen/generate.h:1-30](), [passes/pmgen/test_pmgen.cc:208-242]()

---

# Page: FSM Handling

# FSM Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [passes/fsm/fsm.cc](passes/fsm/fsm.cc)
- [passes/fsm/fsm_detect.cc](passes/fsm/fsm_detect.cc)
- [passes/fsm/fsm_expand.cc](passes/fsm/fsm_expand.cc)
- [passes/fsm/fsm_export.cc](passes/fsm/fsm_export.cc)
- [passes/fsm/fsm_extract.cc](passes/fsm/fsm_extract.cc)
- [passes/fsm/fsm_map.cc](passes/fsm/fsm_map.cc)
- [passes/fsm/fsm_opt.cc](passes/fsm/fsm_opt.cc)
- [passes/fsm/fsm_recode.cc](passes/fsm/fsm_recode.cc)
- [passes/fsm/fsmdata.h](passes/fsm/fsmdata.h)

</details>



The FSM handling subsystem in Yosys provides a suite of passes to automatically identify, extract, optimize, and re-encode finite state machines from RTL designs. These passes transform register-based state logic into a dedicated `$fsm` cell type, which allows for higher-level optimizations before mapping the FSM back to gate-level logic.

## FSM Data Representation

Yosys uses the `FsmData` structure to represent the internal state of a finite state machine during synthesis. This structure encapsulates the transition table, state encoding table, and signal widths.

### FsmData Structure
The `FsmData` class is defined in [passes/fsm/fsmdata.h:27-33](). It contains:
* `num_inputs`, `num_outputs`: The number of control signals entering and leaving the FSM [passes/fsm/fsmdata.h:29]().
* `state_bits`: The number of bits used to represent the state in the original or target encoding [passes/fsm/fsmdata.h:29]().
* `transition_table`: A vector of `transition_t` objects, each representing a transition from `state_in` to `state_out` under a specific `ctrl_in` pattern, producing a `ctrl_out` pattern [passes/fsm/fsmdata.h:30-31]().
* `state_table`: A vector of `RTLIL::Const` representing the bit patterns for each state [passes/fsm/fsmdata.h:32]().

### Cell Mapping
The `$fsm` cell stores this data in its parameters. The `copy_to_cell` function [passes/fsm/fsmdata.h:34-69]() serializes the transition and state tables into RTLIL constants, while `copy_from_cell` [passes/fsm/fsmdata.h:71-116]() performs the inverse operation.

**Sources:** [passes/fsm/fsmdata.h:20-164]()

## FSM Processing Pipeline

The `fsm` pass acts as a wrapper that orchestrates the FSM handling flow in a specific order.

| Order | Pass | Description |
|:---|:---|:---|
| 1 | `fsm_detect` | Identifies registers that behave like FSM state registers. |
| 2 | `fsm_extract` | Extracts the transition logic and creates `$fsm` cells. |
| 3 | `fsm_opt` | Removes unreachable states and unused inputs/outputs. |
| 4 | `fsm_expand` | (Optional) Merges surrounding combinatorial logic into the FSM. |
| 5 | `fsm_recode` | Re-assigns state encodings (e.g., one-hot, binary). |
| 6 | `fsm_map` | Converts the `$fsm` cell back into logic gates and DFFs. |

**Sources:** [passes/fsm/fsm.cc:28-164]()

### Pipeline Execution Flow
The execution flow within `FsmPass::execute` [passes/fsm/fsm.cc:80-163]() ensures that optimizations like `opt_clean` are run between FSM-specific steps to simplify the design.

Title: FSM Pass Orchestration
```mermaid
graph TD
    Start["fsm command"] --> Detect["fsm_detect"]
    Detect --> Extract["fsm_extract"]
    Extract --> Opt1["fsm_opt"]
    Opt1 --> Clean1["opt_clean"]
    Clean1 --> Opt2["fsm_opt"]
    Opt2 --> Expand{Expand?}
    Expand -- Yes --> FsmExpand["fsm_expand"]
    FsmExpand --> Clean2["opt_clean"]
    Clean2 --> Opt3["fsm_opt"]
    Expand -- No --> Recode["fsm_recode"]
    Opt3 --> Recode
    Recode --> Map["fsm_map"]
    Map --> End["Gate-level Logic"]
```
**Sources:** [passes/fsm/fsm.cc:138-161]()

## Detection and Extraction

### fsm_detect
The `fsm_detect` pass identifies wires that are likely to be state registers. It looks for registers driven by a "mux tree" where the feedback depends on the current value of the register [passes/fsm/fsm_detect.cc:121-162]().

Key functions:
* `check_state_mux_tree`: Recursively traverses the logic driving a register to ensure it only consists of multiplexers and constants [passes/fsm/fsm_detect.cc:37-89]().
* `check_state_users`: Ensures the state signal is only used in ways compatible with FSM extraction (e.g., as mux select signals or in simple comparisons) [passes/fsm/fsm_detect.cc:91-119]().

### fsm_extract
Once a state register is detected, `fsm_extract` builds the transition table. It uses the `ConstEval` class to exhaustively (or heuristically) determine the next-state and output values for every reachable state and input combination [passes/fsm/fsm_extract.cc:144-211]().

**Sources:** [passes/fsm/fsm_detect.cc:37-162](), [passes/fsm/fsm_extract.cc:144-211]()

## Optimization and Expansion

### fsm_opt
The `fsm_opt` pass performs several high-level optimizations on the `FsmData` structure:
* **Unreachable State Elimination**: Removes states that cannot be reached from the reset state [passes/fsm/fsm_opt.cc:37-78]().
* **Unused Signal Removal**: Deletes input or output bits that do not affect the FSM behavior or are not used by the rest of the design [passes/fsm/fsm_opt.cc:99-157]().
* **Feedback Optimization**: Identifies inputs that are direct feedbacks of outputs and simplifies the transition table [passes/fsm/fsm_opt.cc:199-229]().

### fsm_expand
The `fsm_expand` pass attempts to pull combinatorial logic into the FSM. If a control signal is driven by a simple cell (like a mux or a small gate), `fsm_expand` merges that cell into the FSM by expanding the transition table [passes/fsm/fsm_expand.cc:139-219](). This increases the FSM's "visibility" for subsequent re-encoding optimizations.

**Sources:** [passes/fsm/fsm_opt.cc:31-229](), [passes/fsm/fsm_expand.cc:31-220]()

## Re-encoding and Mapping

### fsm_recode
The `fsm_recode` pass changes the bit patterns assigned to each state. It supports several encoding types [passes/fsm/fsm_recode.cc:61-64]():
* `one-hot`: Each state is represented by a single active bit [passes/fsm/fsm_recode.cc:85-86]().
* `binary`: States are represented by a dense binary count [passes/fsm/fsm_recode.cc:88-94]().
* `auto`: Automatically chooses an encoding based on the number of states (typically one-hot for < 32 states) [passes/fsm/fsm_recode.cc:77-82]().

### fsm_map
The `fsm_map` pass converts the abstract `$fsm` cell back into RTLIL primitives. It creates:
1. A state register (using `$dff` or `$adff`) [passes/fsm/fsm_map.cc:172-188]().
2. Logic to decode the current state [passes/fsm/fsm_map.cc:194-205]().
3. Combinatorial logic for the next-state function and outputs, often using a "pattern cache" to optimize the resulting gate structure [passes/fsm/fsm_map.cc:45-155]().

Title: FSM Code Entities and Implementation
```mermaid
classDiagram
    class FsmData {
        +int num_inputs
        +int num_outputs
        +vector~transition_t~ transition_table
        +vector~Const~ state_table
        +copy_to_cell(Cell *cell)
        +copy_from_cell(Cell *cell)
    }
    class FsmPass {
        +execute(args, design)
    }
    class FsmOpt {
        +opt_unreachable_states()
        +opt_unused_outputs()
    }
    class FsmExpand {
        +merge_cell_into_fsm(Cell *cell)
    }

    FsmPass ..> FsmData : manipulates
    FsmOpt --> FsmData : optimizes
    FsmExpand --> FsmData : grows
    FsmData --* transition_t : contains
```
**Sources:** [passes/fsm/fsmdata.h:27-159](), [passes/fsm/fsm_recode.cc:55-126](), [passes/fsm/fsm_map.cc:157-205](), [passes/fsm/fsm_opt.cc:31-36](), [passes/fsm/fsm_expand.cc:31-46]()

## Exporting FSMs
FSMs can be exported to external formats, primarily KISS2, using the `fsm_export` pass. This is useful for verification or for using external FSM optimization tools. The `write_kiss2` function [passes/fsm/fsm_export.cc:52-115]() handles the file generation, converting internal `FsmData` to the `.i`, `.o`, `.p`, `.s`, and `.r` KISS2 directives.

**Sources:** [passes/fsm/fsm_export.cc:37-115]()

---

# Page: Process and Memory Passes

# Process and Memory Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/mem.cc](kernel/mem.cc)
- [kernel/mem.h](kernel/mem.h)
- [passes/memory/memory_bram.cc](passes/memory/memory_bram.cc)
- [passes/memory/memory_collect.cc](passes/memory/memory_collect.cc)
- [passes/memory/memory_dff.cc](passes/memory/memory_dff.cc)
- [passes/memory/memory_map.cc](passes/memory/memory_map.cc)
- [passes/memory/memory_nordff.cc](passes/memory/memory_nordff.cc)
- [passes/memory/memory_unpack.cc](passes/memory/memory_unpack.cc)
- [passes/opt/opt_mem_feedback.cc](passes/opt/opt_mem_feedback.cc)
- [passes/proc/Makefile.inc](passes/proc/Makefile.inc)
- [passes/proc/proc.cc](passes/proc/proc.cc)
- [passes/proc/proc_arst.cc](passes/proc/proc_arst.cc)
- [passes/proc/proc_clean.cc](passes/proc/proc_clean.cc)
- [passes/proc/proc_dff.cc](passes/proc/proc_dff.cc)
- [passes/proc/proc_dlatch.cc](passes/proc/proc_dlatch.cc)
- [passes/proc/proc_init.cc](passes/proc/proc_init.cc)
- [passes/proc/proc_memwr.cc](passes/proc/proc_memwr.cc)
- [passes/proc/proc_mux.cc](passes/proc/proc_mux.cc)
- [passes/proc/proc_prune.cc](passes/proc/proc_prune.cc)
- [passes/proc/proc_rmdead.cc](passes/proc/proc_rmdead.cc)
- [passes/proc/proc_rom.cc](passes/proc/proc_rom.cc)
- [passes/techmap/muxcover.cc](passes/techmap/muxcover.cc)
- [passes/techmap/pmuxtree.cc](passes/techmap/pmuxtree.cc)
- [techlibs/xilinx/tests/.gitignore](techlibs/xilinx/tests/.gitignore)
- [techlibs/xilinx/tests/bram1.sh](techlibs/xilinx/tests/bram1.sh)
- [techlibs/xilinx/tests/bram1.v](techlibs/xilinx/tests/bram1.v)
- [techlibs/xilinx/tests/bram1_tb.v](techlibs/xilinx/tests/bram1_tb.v)
- [techlibs/xilinx/tests/bram2.sh](techlibs/xilinx/tests/bram2.sh)
- [techlibs/xilinx/tests/bram2.v](techlibs/xilinx/tests/bram2.v)
- [techlibs/xilinx/tests/bram2_tb.v](techlibs/xilinx/tests/bram2_tb.v)
- [techlibs/xilinx/tests/test_dsp48_model.sh](techlibs/xilinx/tests/test_dsp48_model.sh)
- [techlibs/xilinx/tests/test_dsp48_model.v](techlibs/xilinx/tests/test_dsp48_model.v)
- [techlibs/xilinx/tests/test_dsp48a1_model.sh](techlibs/xilinx/tests/test_dsp48a1_model.sh)
- [techlibs/xilinx/tests/test_dsp48a1_model.v](techlibs/xilinx/tests/test_dsp48a1_model.v)
- [techlibs/xilinx/tests/test_dsp_model.sh](techlibs/xilinx/tests/test_dsp_model.sh)
- [techlibs/xilinx/tests/test_dsp_model.v](techlibs/xilinx/tests/test_dsp_model.v)
- [tests/memories/read_arst.v](tests/memories/read_arst.v)
- [tests/memories/read_two_mux.v](tests/memories/read_two_mux.v)
- [tests/opt/bug2765.ys](tests/opt/bug2765.ys)
- [tests/opt/bug2766.ys](tests/opt/bug2766.ys)
- [tests/opt/opt_clean_mem.ys](tests/opt/opt_clean_mem.ys)
- [tests/opt/opt_mem_feedback.ys](tests/opt/opt_mem_feedback.ys)
- [tests/proc/bug2962.ys](tests/proc/bug2962.ys)
- [tests/proc/clean_undef_case.ys](tests/proc/clean_undef_case.ys)
- [tests/proc/proc_rom.ys](tests/proc/proc_rom.ys)
- [tests/proc/rmdead.v](tests/proc/rmdead.v)
- [tests/proc/rmdead.ys](tests/proc/rmdead.ys)
- [tests/simple/case_large.v](tests/simple/case_large.v)
- [tests/various/muxcover.ys](tests/various/muxcover.ys)

</details>



This section describes the transformation passes that bridge the gap between high-level RTLIL processes (representing behavioral code) and structural netlist components, as well as the specialized passes for inferring and mapping memory structures.

## Process Passes

The `proc` suite of passes converts RTLIL `Process` objects into a structural netlist. In Yosys, a process represents a behavioral block (like a Verilog `always` block) that has not yet been mapped to hardware primitives.

### Implementation and Data Flow

The conversion follows a specific sequence of sub-passes, often orchestrated by the top-level `proc` command. The process starts by cleaning the decision trees, handling asynchronous resets, extracting flip-flops or latches, and finally converting the remaining combinational logic into multiplexer trees.

#### Key Process Passes:
*   **`proc_clean`**: Removes empty parts of processes and deletes processes that contain no actions [passes/proc/proc_clean.cc:180-191](). It performs recursive cleaning of `CaseRule` and `SwitchRule` objects [passes/proc/proc_clean.cc:134-152]().
*   **`proc_arst`**: Detects asynchronous resets by identifying signals in the process sensitivity list that also appear in top-level `SwitchRule` conditions [passes/proc/proc_arst.cc:180-205]().
*   **`proc_dff`**: Converts edge-sensitive `SyncRule` objects into `$dff` or `$adff` cells [passes/proc/proc_dff.cc:113-119](). It uses `find_any_lvalue` to identify signals that require registers [passes/proc/proc_dff.cc:31-54]().
*   **`proc_dlatch`**: Identifies signals that are not assigned in every branch of a combinational process and creates `$dlatch` cells to represent the inferred latches [passes/proc/proc_dlatch.cc:32-42]().
*   **`proc_mux`**: The final step that converts the remaining `SwitchRule` and `CaseRule` structures into structural `$mux` trees [passes/proc/proc_mux.cc:221-249]().

### Process Transformation Logic

The following diagram illustrates the transition from an RTLIL Process to structural cells.

**Diagram: Process to Structural Cell Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Behavioral["always @(posedge clk)"]
        AsyncReset["Asynchronous Reset Logic"]
        MuxLogic["if-else / case statements"]
    end

    subgraph "Code Entity Space (passes/proc/)"
        R_Proc["RTLIL::Process"]
        P_Arst["proc_arst.cc"]
        P_Dff["proc_dff.cc"]
        P_Mux["proc_mux.cc"]
        
        SyncRule["RTLIL::SyncRule"]
        CaseRule["RTLIL::CaseRule"]
        SwitchRule["RTLIL::SwitchRule"]
    end

    Behavioral --> R_Proc
    AsyncReset --> P_Arst
    R_Proc --> SyncRule
    R_Proc --> CaseRule
    
    P_Arst -- "Identify" --> SyncRule
    P_Dff -- "Convert STp/STn" --> DFF["$dff / $adff Cell"]
    P_Mux -- "Convert Case/Switch" --> MUX["$mux Cell"]
    
    CaseRule --> SwitchRule
    SwitchRule --> P_Mux
```
Sources: [passes/proc/proc_arst.cc:180-205](), [passes/proc/proc_dff.cc:113-145](), [passes/proc/proc_mux.cc:221-249]().

---

## Memory Passes

Memory passes handle the abstraction, inference, and mapping of RAM and ROM structures. Yosys uses a unified `Mem` helper class to manage the complexity of multi-port memories [kernel/mem.h:92-101]().

### The Mem Helper Class

The `Mem` class (defined in `kernel/mem.h`) provides a high-level API for manipulating memory cells (`$mem_v2`) and individual port cells (`$memrd`, `$memwr`, `$meminit`).

*   **`Mem::get_all_memories`**: Scans a module and constructs `Mem` objects for every memory present [kernel/mem.cc:135-140]().
*   **`Mem::emit`**: Synchronizes the state of the `Mem` helper object back into the RTLIL representation, creating or updating `$mem_v2` cells [kernel/mem.cc:55-128]().
*   **`Mem::extract_rdff`**: A critical function used to move read-output registers from the memory cell into separate flip-flops, which is often required before mapping to certain FPGA BRAM resources [kernel/mem.cc:148-150]().

### Memory Transformation Pipeline

1.  **`memory_collect`**: Combines individual `$memrd`, `$memwr`, and `$meminit` cells into a single multi-port `$mem_v2` cell [passes/memory/memory_collect.cc:26-53]().
2.  **`memory_dff`**: Attempts to merge flip-flops into memory read ports to create synchronous read ports [passes/memory/memory_dff.cc:52-70](). This pass uses a SAT-based approach (`QuickConeSat`) to verify if transparency logic can be safely moved [passes/memory/memory_dff.cc:54-68]().
3.  **`memory_map`**: Converts memories into arrays of flip-flops and multiplexers [passes/memory/memory_map.cc:30-45](). This is used when a design is too small for BRAM or when targetting ASIC standard cells. It utilizes `addr_decode` to generate selection logic [passes/memory/memory_map.cc:85-104]().
4.  **`memory_bram`**: Maps memories to hardware-specific BRAM resources using a rules-based configuration file [passes/memory/memory_bram.cc:27-43]().

### BRAM Mapping Architecture

The `memory_bram` pass uses a complex matching engine defined by `rules_t` to find the best fit for a memory in the available hardware primitives.

**Diagram: Memory Mapping and BRAM Inference**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Inference["RAM Inference"]
        SyncRead["Synchronous Read Port"]
        HardIP["FPGA BRAM Primitive"]
    end

    subgraph "Code Entity Space"
        MemHelper["Mem (kernel/mem.h)"]
        M_Dff["memory_dff.cc"]
        M_Bram["memory_bram.cc"]
        Rules["rules_t (memory_bram.cc)"]
        BramT["bram_t (memory_bram.cc)"]
    end

    Inference --> MemHelper
    SyncRead --> M_Dff
    M_Dff -- "Update Port" --> MemHelper
    MemHelper --> M_Bram
    M_Bram --> Rules
    Rules --> BramT
    BramT -- "Instantiate" --> HardIP
```
Sources: [kernel/mem.h:92-182](), [passes/memory/memory_dff.cc:52-70](), [passes/memory/memory_bram.cc:27-43]().

### Memory Port Characteristics

The `MemRd` and `MemWr` structures define the behavior of memory interfaces.

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Transparency** | `MemRd::transparency_mask` | Determines if a write to an address is immediately visible on a read port in the same cycle [kernel/mem.h:39-40](). |
| **Collision** | `MemRd::collision_x_mask` | Defines behavior when simultaneous read/write occurs on the same address [kernel/mem.h:47-48](). |
| **Priority** | `MemWr::priority_mask` | Resolves which write port wins when multiple ports write to the same address [kernel/mem.h:66-67](). |
| **Wide Ports** | `wide_log2` | Supports ports that access multiple adjacent memory words simultaneously [kernel/mem.h:32, 64](). |

Sources: [kernel/mem.h:29-81](), [kernel/mem.cc:103-115]().

---

# Page: Technology Mapping

# Technology Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/aiger/xaiger.cc](backends/aiger/xaiger.cc)
- [backends/verilog/verilog_backend.cc](backends/verilog/verilog_backend.cc)
- [frontends/aiger/Makefile.inc](frontends/aiger/Makefile.inc)
- [frontends/aiger/aigerparse.cc](frontends/aiger/aigerparse.cc)
- [frontends/aiger/aigerparse.h](frontends/aiger/aigerparse.h)
- [kernel/celledges.cc](kernel/celledges.cc)
- [kernel/celledges.h](kernel/celledges.h)
- [kernel/celltypes.h](kernel/celltypes.h)
- [kernel/consteval.h](kernel/consteval.h)
- [kernel/constids.inc](kernel/constids.inc)
- [kernel/rtlil.cc](kernel/rtlil.cc)
- [kernel/rtlil.h](kernel/rtlil.h)
- [kernel/satgen.cc](kernel/satgen.cc)
- [kernel/satgen.h](kernel/satgen.h)
- [kernel/timinginfo.h](kernel/timinginfo.h)
- [passes/cmds/portarcs.cc](passes/cmds/portarcs.cc)
- [passes/cmds/sta.cc](passes/cmds/sta.cc)
- [passes/sat/eval.cc](passes/sat/eval.cc)
- [passes/sat/freduce.cc](passes/sat/freduce.cc)
- [passes/sat/sat.cc](passes/sat/sat.cc)
- [passes/techmap/abc.cc](passes/techmap/abc.cc)
- [passes/techmap/abc9.cc](passes/techmap/abc9.cc)
- [passes/techmap/abc9_exe.cc](passes/techmap/abc9_exe.cc)
- [passes/techmap/abc9_ops.cc](passes/techmap/abc9_ops.cc)
- [passes/techmap/abc_new.cc](passes/techmap/abc_new.cc)
- [passes/techmap/liberty_cache.h](passes/techmap/liberty_cache.h)
- [passes/techmap/simplemap.cc](passes/techmap/simplemap.cc)
- [passes/techmap/simplemap.h](passes/techmap/simplemap.h)
- [passes/techmap/techmap.cc](passes/techmap/techmap.cc)
- [passes/tests/test_cell.cc](passes/tests/test_cell.cc)
- [techlibs/common/simlib.v](techlibs/common/simlib.v)
- [techlibs/common/techmap.v](techlibs/common/techmap.v)
- [techlibs/xilinx/abc9_model.v](techlibs/xilinx/abc9_model.v)
- [techlibs/xilinx/cells_sim.v](techlibs/xilinx/cells_sim.v)
- [techlibs/xilinx/cells_xtra.py](techlibs/xilinx/cells_xtra.py)
- [techlibs/xilinx/cells_xtra.v](techlibs/xilinx/cells_xtra.v)
- [tests/simple_abc9/abc9.v](tests/simple_abc9/abc9.v)
- [tests/techmap/xaiger2-5169.ys](tests/techmap/xaiger2-5169.ys)
- [tests/various/sta.ys](tests/various/sta.ys)

</details>



Technology mapping is the process of transforming a logic circuit represented in abstract logic gates (like AND, OR, NOT) into an implementation that uses specific cells from a target technology library (like an FPGA or standard cell library). In Yosys, this critical synthesis step bridges the gap between technology-independent optimization and the final implementation tailored to a specific technology.

This page explains how technology mapping works in Yosys, focusing on the core framework, ABC integration, and specialized mapping techniques. For details on the underlying data structures, see [RTLIL Representation](#2.1).

## Overview of Technology Mapping

Technology mapping in Yosys happens in several phases, from generic gate-level representation to technology-specific cells. The process involves multiple specialized components that work together to transform the circuit representation.

### Logic Mapping Flow

The following diagram illustrates how abstract RTLIL cells are lowered into technology-specific primitives using various mapping engines.

```mermaid
flowchart TD
    RTLIL["RTLIL Representation\n(Generic Gates $and, $or)"]
    
    subgraph Mappers ["Mapping Engines"]
        TechMap["techmap Pass\n(techmap.cc)"]
        SimpleMap["simplemap Pass\n(simplemap.cc)"]
        Abc9["abc9 Pass\n(abc9.cc)"]
        DffMap["dfflibmap Pass\n(dfflibmap.cc)"]
    end

    RTLIL --> TechMap
    TechMap --> SimpleMap
    TechMap --> Abc9
    TechMap --> DffMap
    
    Abc9 --> XAiger["XAIGER Writer\n(xaiger.cc)"]
    XAiger --> |"External ABC Tool"| Abc9
    
    SimpleMap --> |"$_NOT_, $_AND_, etc."| MappedRTLIL
    Abc9 --> |"LUT-based mapping"| MappedRTLIL
    DffMap --> |"Sequential elements"| MappedRTLIL
    
    MappedRTLIL["Technology-Mapped RTLIL\n(Target-Specific Cells)"]
```
Sources: [passes/techmap/techmap.cc:1-20](), [passes/techmap/abc9.cc:36-89](), [passes/techmap/simplemap.cc:1-20]()

## Core Technology Mapping Framework

The core of technology mapping in Yosys is implemented in `techmap.cc`, which provides a framework for replacing cells in a design with equivalent implementations. This framework uses Verilog "map files" to define how high-level cells should be decomposed.

For details, see [Core Technology Mapping](#5.1).

### Techmap Worker Architecture

The `TechmapWorker` class manages the state of the mapping process, including caching and signal mapping within modules.

```mermaid
classDiagram
    class TechmapWorker {
        +dict~IdString_func~ simplemap_mappers
        +dict~pair_Module~ techmap_cache
        +pool~Module~ module_queue
        +techmap_module_worker(Design, Module, Cell, Module) void
        +techmap_find_special_wires(Module) TechmapWires
    }
    
    class TechmapPass {
        +execute(std_vector_string, Design) void
    }
    
    class SigMap {
        +apply(SigSpec) void
        +operator()(SigSpec) SigSpec
    }
    
    TechmapPass --> TechmapWorker : creates
    TechmapWorker --> SigMap : uses for signal resolution
```
Sources: [passes/techmap/techmap.cc:63-143](), [kernel/sigtools.h:1-20]()

## ABC Integration for Logic Synthesis

For optimal synthesis of combinational logic, Yosys integrates with ABC (A Better Circuit). The `abc9` pass is the modern interface for this, utilizing the XAIGER format to pass structural and timing information to ABC.

For details, see [ABC9 Integration](#5.2).

### ABC9 and XAIGER Interaction

ABC9 uses `XAigerWriter` to generate a representation that includes "boxes" (blackboxes/whiteboxes) and timing constraints, allowing ABC to perform timing-aware mapping.

```mermaid
flowchart LR
    subgraph Yosys ["Yosys Process Space"]
        Abc9Pass["Abc9Pass\n(abc9.cc)"]
        XAiger["XAigerWriter\n(xaiger.cc)"]
        AigerParse["AigerReader\n(aigerparse.cc)"]
    end

    subgraph External ["External Execution"]
        ABC["yosys-abc\n(Logic Synthesis)"]
    end

    Abc9Pass --> XAiger
    XAiger --> |"*.xaig"| ABC
    ABC --> |"*.aig"| AigerParse
    AigerParse --> Abc9Pass
```
Sources: [passes/techmap/abc9.cc:36-89](), [backends/aiger/xaiger.cc:41-127](), [frontends/aiger/aigerparse.cc:221-240]()

## Flip-Flop Mapping

Mapping sequential elements like flip-flops (FFs) and latches requires specialized handling to ensure clock polarities and reset behaviors match the target library. This is primarily handled by `dfflibmap` and `dfflegalize`.

For details, see [Flip-Flop Mapping](#5.3).

### Flip-Flop Transformation Path

The FF mapping process involves normalizing the various RTLIL FF types (e.g., `$dff`, `$adff`, `$dffsr`) into a set that the target technology supports, often defined in a Liberty file.

| Pass | File | Purpose |
| :--- | :--- | :--- |
| `dfflibmap` | `passes/techmap/dfflibmap.cc` | Maps FFs to cells in a Liberty library. |
| `dfflegalize` | `passes/techmap/dfflegalize.cc` | Normalizes FF types to a supported subset. |
| `dffinit` | `kernel/ffinit.h` | Handles `(* init *)` attributes on FF outputs. |

Sources: [passes/techmap/techmap.cc:23-30](), [kernel/rtlil.h:120-125]()

## Integration in the Synthesis Flow

Technology mapping is a critical middle stage in the overall synthesis flow. It connects the technology-independent optimization stages with target-specific optimizations.

```mermaid
flowchart TD
    HDL["HDL Input\n(Verilog, VHDL)"] --> Frontend["Frontends\n(Verilog/Verific)"]
    Frontend --> Opt["Optimization Passes\n(opt, fsm, memory)"]
    Opt --> TechMap["Technology Mapping\n(techmap, abc9, dfflibmap)"]
    TechMap --> Target["Target-Specific Synthesis\n(Xilinx, Lattice, ASIC)"]
    Target --> Backend["Backends\n(Verilog, Netlist)"]
    
    style TechMap stroke-width:4px
```
Sources: [passes/techmap/techmap.cc:1-20](), [passes/techmap/abc9.cc:1-20]()

## Child Pages
- [Core Technology Mapping](#5.1) — Details on the `techmap` command, Verilog map files, and simple cell mapping.
- [ABC9 Integration](#5.2) — Deep dive into ABC integration, XAIGER, and timing-driven synthesis.
- [Flip-Flop Mapping](#5.3) — Technical overview of mapping sequential elements to technology libraries.

---

# Page: Core Technology Mapping

# Core Technology Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/verilog/verilog_backend.cc](backends/verilog/verilog_backend.cc)
- [frontends/liberty/liberty.cc](frontends/liberty/liberty.cc)
- [kernel/celledges.cc](kernel/celledges.cc)
- [kernel/celledges.h](kernel/celledges.h)
- [kernel/celltypes.h](kernel/celltypes.h)
- [kernel/consteval.h](kernel/consteval.h)
- [kernel/rtlil.cc](kernel/rtlil.cc)
- [kernel/rtlil.h](kernel/rtlil.h)
- [kernel/satgen.cc](kernel/satgen.cc)
- [kernel/satgen.h](kernel/satgen.h)
- [passes/cmds/stat.cc](passes/cmds/stat.cc)
- [passes/sat/eval.cc](passes/sat/eval.cc)
- [passes/sat/freduce.cc](passes/sat/freduce.cc)
- [passes/sat/sat.cc](passes/sat/sat.cc)
- [passes/techmap/clkbufmap.cc](passes/techmap/clkbufmap.cc)
- [passes/techmap/dffinit.cc](passes/techmap/dffinit.cc)
- [passes/techmap/dfflegalize.cc](passes/techmap/dfflegalize.cc)
- [passes/techmap/dfflibmap.cc](passes/techmap/dfflibmap.cc)
- [passes/techmap/extractinv.cc](passes/techmap/extractinv.cc)
- [passes/techmap/iopadmap.cc](passes/techmap/iopadmap.cc)
- [passes/techmap/libcache.cc](passes/techmap/libcache.cc)
- [passes/techmap/libparse.cc](passes/techmap/libparse.cc)
- [passes/techmap/libparse.h](passes/techmap/libparse.h)
- [passes/techmap/simplemap.cc](passes/techmap/simplemap.cc)
- [passes/techmap/simplemap.h](passes/techmap/simplemap.h)
- [passes/techmap/techmap.cc](passes/techmap/techmap.cc)
- [passes/techmap/zinit.cc](passes/techmap/zinit.cc)
- [passes/tests/test_cell.cc](passes/tests/test_cell.cc)
- [techlibs/common/simlib.v](techlibs/common/simlib.v)
- [techlibs/common/techmap.v](techlibs/common/techmap.v)
- [tests/liberty/libcache.ys](tests/liberty/libcache.ys)
- [tests/techmap/clkbufmap.ys](tests/techmap/clkbufmap.ys)
- [tests/techmap/dffinit.ys](tests/techmap/dffinit.ys)
- [tests/techmap/dfflegalize_dlatch_const.ys](tests/techmap/dfflegalize_dlatch_const.ys)
- [tests/techmap/extractinv.ys](tests/techmap/extractinv.ys)
- [tests/techmap/iopadmap.ys](tests/techmap/iopadmap.ys)
- [tests/techmap/zinit.ys](tests/techmap/zinit.ys)
- [tests/unit/techmap/libparseTest.cc](tests/unit/techmap/libparseTest.cc)
- [tests/various/stat.ys](tests/various/stat.ys)
- [tests/various/stat_hierarchy.ys](tests/various/stat_hierarchy.ys)

</details>



Core technology mapping is the process in Yosys that transforms abstract RTL cells into concrete implementations defined in technology-specific libraries. It bridges the gap between high-level RTL descriptions and the actual gate-level implementation needed for hardware synthesis. This page documents the technology mapping infrastructure provided by the `techmap` framework, including built-in mappers and the generic Verilog-based mapping engine.

## Overview of Technology Mapping

The technology mapping system in Yosys consists of several specialized passes and a generic, template-based engine called `techmap`.

```mermaid
flowchart TD
    rtl["RTL Design\n(Verilog, VHDL)"] --> frontend["Frontend\n(AST Parsing)"]
    frontend --> rtlil["RTLIL Representation"]
    rtlil --> opt["Optimization Passes"]
    opt --> techmap_engine["techmap Framework\n(techmap.cc)"]
    
    subgraph "Mapping Subsystems"
        simplemap["simplemap.cc\n(Basic Gate Mapping)"]
        muxcover["muxcover.cc\n(Multiplexer Trees)"]
        iopadmap["iopadmap.cc\n(IO Buffer Insertion)"]
        clkbufmap["clkbufmap.cc\n(Clock Buffers)"]
        dfflibmap["dfflibmap.cc\n(Liberty FF Mapping)"]
    end

    techmap_engine --> simplemap
    techmap_engine --> dfflibmap
    
    mapfiles["Verilog Map Files\n(techmap.v)"] -.-> techmap_engine
    techmap_engine --> abc["ABC/ABC9\n(Logic Synthesis)"]
```

**Diagram: Technology Mapping Framework Overview**

Sources: [passes/techmap/techmap.cc:1-18](), [passes/techmap/simplemap.cc:1-28](), [passes/techmap/iopadmap.cc:1-18]()

## The techmap Framework

The `techmap` pass is the primary engine for generic technology mapping. It uses Verilog files as "map files" where modules define how to implement specific RTL cells.

### Core Architecture

The mapping logic is encapsulated in the `TechmapWorker` struct, which manages the state of the mapping process for a specific design and set of map files.

```mermaid
classDiagram
    class TechmapWorker {
        +dict~IdString, void*~ simplemap_mappers
        +dict~Module*, SigMap~ sigmaps
        +pool~Module*~ module_queue
        +bool recursive_mode
        +techmap_module_worker(design, module, cell, tpl)
        +techmap_find_special_wires(module)
        +constmap_tpl_name(sigmap, tpl, cell, verbose)
    }
    
    class TechmapPass {
        +execute(args, design)
    }

    TechmapPass ..> TechmapWorker : Instantiates
```

**Diagram: Techmap Framework Code Entities**

Sources: [passes/techmap/techmap.cc:63-85](), [passes/techmap/techmap.cc:144-145](), [passes/techmap/techmap.cc:981-982]()

### Mapping Logic and Special Wires
Techmap uses special wire names in Verilog map files to control the mapping logic:
- `_TECHMAP_FAIL_`: If this wire is driven to a non-zero constant during constant folding of the map module, techmap aborts the mapping for that cell and tries the next available implementation [passes/techmap/techmap.cc:733-765]().
- `_TECHMAP_REPLACE_`: Cells with this suffix in the map file are treated as the primary replacement for the original cell [passes/techmap/techmap.cc:162-167]().
- `_TECHMAP_CONSTMSK_<port>_`: Provides a mask of which bits in a port are constant [passes/techmap/techmap.cc:1064-1068]().

## Specialized Mapping Passes

### Simplemap
The `simplemap` pass performs direct mapping of basic RTL cells (like `$and`, `$or`, `$add`) to their internal gate-level equivalents (like `$_AND_`, `$_OR_`). It is often called as a subroutine by `techmap` when the `(* techmap_simplemap *)` attribute is encountered [passes/techmap/simplemap.cc:30-35](), [passes/techmap/techmap.cc:65-66]().

Sources: [passes/techmap/simplemap.cc:30-523]()

### Muxcover
`muxcover` identifies trees of multiplexers and maps them to target-specific MUX primitives (e.g., MUXF7/MUXF8 in Xilinx FPGAs). It uses a dynamic programming approach to find the optimal covering of MUX trees.

### IOPadmap and Clkbufmap
- **iopadmap**: Automatically inserts IO buffers (`$iopad`) on top-level ports. It can map input, output, and inout ports to specific cell types provided by the user [passes/techmap/iopadmap.cc:131-150]().
- **clkbufmap**: Specifically maps clock signals to dedicated clock buffer primitives (e.g., `BUFG`) [passes/techmap/clkbufmap.cc:1-18]().

Sources: [passes/techmap/iopadmap.cc:131-250](), [passes/techmap/clkbufmap.cc:1-18]()

## Liberty File Support and DFF Mapping

Yosys supports the industry-standard Liberty (`.lib`) format for ASIC technology libraries.

### Liberty Parsing (`libparse.cc`)
The Liberty parser constructs an Abstract Syntax Tree (AST) representing the library. It handles complex expressions for cell functionality, including `statetable` and `ff` blocks [passes/techmap/libparse.cc:1-20]().

Key Classes:
- `LibertyAst`: Represents a node in the Liberty file [passes/techmap/libparse.h:35-40]().
- `LibertyParser`: Lexes and parses the input stream into `LibertyAst` nodes [passes/techmap/libparse.cc:75-130]().

### DFFlibmap
The `dfflibmap` pass uses the parsed Liberty AST to map internal DFF cells (like `$_DFF_P_`) to the actual flip-flop cells available in the library. It analyzes the `next_state` and `clock` attributes in the Liberty file to match Yosys internal FF types to library cells [passes/techmap/dfflibmap.cc:85-115]().

```mermaid
flowchart LR
    lib["Liberty File (.lib)"] --> parser["libparse.cc\n(LibertyParser)"]
    parser --> ast["Liberty AST"]
    ast --> dfflibmap["dfflibmap.cc"]
    rtlil_ff["$_DFF_P_"] --> dfflibmap
    dfflibmap --> target_ff["DFF_X1 (Library Cell)"]
```

**Diagram: Liberty Mapping Flow**

Sources: [passes/techmap/dfflibmap.cc:30-83](), [passes/techmap/libparse.cc:20-40]()

## Initialization and Legalization

Mapping sequential elements requires handling initialization values and ensuring the target technology can support the specific FF configuration.

- **dfflegalize**: Transforms flip-flops into types supported by the target architecture (e.g., converting FFs with active-low resets to active-high) [passes/techmap/dfflegalize.cc:1-20]().
- **zinit**: Handles the mapping of "z" (high-impedance) initial values, often used in FPGA power-on reset scenarios [passes/techmap/zinit.cc:1-15]().
- **dffinit**: Manages the `init` attribute on wires, ensuring that initialization values are correctly propagated to the mapped flip-flop primitives [passes/techmap/dffinit.cc:1-18]().

Sources: [passes/techmap/dfflegalize.cc:1-20](), [passes/techmap/zinit.cc:1-15](), [passes/techmap/dffinit.cc:1-18]()

---

# Page: ABC9 Integration

# ABC9 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODEOWNERS](CODEOWNERS)
- [backends/aiger/aiger.cc](backends/aiger/aiger.cc)
- [backends/aiger/xaiger.cc](backends/aiger/xaiger.cc)
- [backends/aiger2/Makefile.inc](backends/aiger2/Makefile.inc)
- [backends/aiger2/aiger.cc](backends/aiger2/aiger.cc)
- [backends/verilog/verilog_backend.h](backends/verilog/verilog_backend.h)
- [docs/source/using_yosys/more_scripting/model_checking.rst](docs/source/using_yosys/more_scripting/model_checking.rst)
- [frontends/aiger/Makefile.inc](frontends/aiger/Makefile.inc)
- [frontends/aiger/aigerparse.cc](frontends/aiger/aigerparse.cc)
- [frontends/aiger/aigerparse.h](frontends/aiger/aigerparse.h)
- [frontends/aiger2/Makefile.inc](frontends/aiger2/Makefile.inc)
- [frontends/aiger2/xaiger.cc](frontends/aiger2/xaiger.cc)
- [frontends/rpc/rpc_frontend.cc](frontends/rpc/rpc_frontend.cc)
- [kernel/constids.inc](kernel/constids.inc)
- [kernel/timinginfo.h](kernel/timinginfo.h)
- [passes/cmds/abstract.cc](passes/cmds/abstract.cc)
- [passes/cmds/exec.cc](passes/cmds/exec.cc)
- [passes/cmds/logcmd.cc](passes/cmds/logcmd.cc)
- [passes/cmds/portarcs.cc](passes/cmds/portarcs.cc)
- [passes/cmds/rename.cc](passes/cmds/rename.cc)
- [passes/cmds/sta.cc](passes/cmds/sta.cc)
- [passes/techmap/abc.cc](passes/techmap/abc.cc)
- [passes/techmap/abc9.cc](passes/techmap/abc9.cc)
- [passes/techmap/abc9_exe.cc](passes/techmap/abc9_exe.cc)
- [passes/techmap/abc9_ops.cc](passes/techmap/abc9_ops.cc)
- [passes/techmap/abc_new.cc](passes/techmap/abc_new.cc)
- [passes/techmap/liberty_cache.h](passes/techmap/liberty_cache.h)
- [techlibs/common/Makefile.inc](techlibs/common/Makefile.inc)
- [techlibs/common/abc9_map.v](techlibs/common/abc9_map.v)
- [techlibs/common/abc9_model.v](techlibs/common/abc9_model.v)
- [techlibs/common/abc9_unmap.v](techlibs/common/abc9_unmap.v)
- [techlibs/xilinx/abc9_model.v](techlibs/xilinx/abc9_model.v)
- [techlibs/xilinx/cells_sim.v](techlibs/xilinx/cells_sim.v)
- [techlibs/xilinx/cells_xtra.py](techlibs/xilinx/cells_xtra.py)
- [techlibs/xilinx/cells_xtra.v](techlibs/xilinx/cells_xtra.v)
- [tests/arch/quicklogic/.gitignore](tests/arch/quicklogic/.gitignore)
- [tests/simple_abc9/abc9.v](tests/simple_abc9/abc9.v)
- [tests/techmap/shiftx2mux.ys](tests/techmap/shiftx2mux.ys)
- [tests/techmap/xaiger2-5169.ys](tests/techmap/xaiger2-5169.ys)
- [tests/various/abc9.v](tests/various/abc9.v)
- [tests/various/abc9.ys](tests/various/abc9.ys)
- [tests/various/abstract_initstates.ys](tests/various/abstract_initstates.ys)
- [tests/various/aiger2.ys](tests/various/aiger2.ys)
- [tests/various/rename_unescape.ys](tests/various/rename_unescape.ys)
- [tests/various/sta.ys](tests/various/sta.ys)

</details>



This document explains the ABC9 integration in Yosys, which provides advanced technology mapping capabilities by leveraging the ABC (A Better Circuit) tool from Berkeley. ABC9 extends Yosys with sequential synthesis capabilities and optimized mapping to target architectures. For information about core technology mapping, see [Core Technology Mapping](#5.1).

## Overview

ABC9 is a specialized flow that interfaces between Yosys and the ABC tool to perform optimized technology mapping. It provides several advantages over the standard ABC integration, including enhanced sequential logic support, fine-grained control over mapping constraints, and better handling of complex circuit structures via the XAIGER format.

The main purpose of ABC9 is to transform Yosys's internal RTL representation into an optimized netlist mapped to a target architecture (like FPGAs), with support for:

- Sequential logic (flip-flops) through sequential synthesis.
- Combinational logic optimization.
- Cell library constraints and timing models.
- Look-up-table (LUT) based mapping with area/delay costs.
- Custom optimization scripts using ABC's "&" commands (AIG-based commands).

Sources: [passes/techmap/abc9.cc:36-88](), [passes/techmap/abc9.cc:91-185]()

## Architecture

The ABC9 integration follows a sophisticated multi-step workflow to transform Yosys internal structures into a form suitable for ABC processing and then reintegrate the results.

### ABC9 Flow Diagram

```mermaid
flowchart TD
    YosysDesign["Yosys Design\n(RTLIL)"] --> Check["Check Phase\n(Validate design)"]
    Check --> MapPhase["Map Phase\n(Prepare hierarchical design)"]
    MapPhase --> PrePhase["Pre Phase\n(Process design for ABC)"]
    PrePhase --> XAIG["Write XAIGER\n(backends/aiger/xaiger.cc)"]
    XAIG --> ABCExec["ABC Execution\n(passes/techmap/abc9_exe.cc)"]
    ABCExec --> ReadAiger["Read AIGER\n(frontends/aiger/aigerparse.cc)"]
    ReadAiger --> Reintegrate["Reintegration\n(Map results back to Yosys)"]
    Reintegrate --> Unmap["Unmap Phase\n(Recover original structure)"]
    Unmap --> OptimizedDesign["Optimized Design\n(RTLIL)"]
```

Sources: [passes/techmap/abc9.cc:281-472]()

### Component Relationships

```mermaid
classDiagram
    class Abc9Pass {
        +execute()
        +on_register()
        -clear_flags()
    }
    
    class XAigerWriter {
        +design : Design*
        +module : Module*
        +write_aiger()
        -mkgate(int a0, int a1)
        -bit2aig(SigBit bit)
    }
    
    class AigerReader {
        +design : Design*
        +parse_aiger()
        -post_process()
    }
    
    class Abc9Exe {
        +abc9_module()
        -fold_abc9_cmd()
        -add_echos_to_abc9_cmd()
    }
    
    class TimingInfo {
        +setup_module()
        +count()
    }
    
    Abc9Pass --> XAigerWriter: Uses for RTLIL-to-XAIGER
    Abc9Pass --> AigerReader: Uses for AIGER-to-RTLIL
    Abc9Pass --> Abc9Exe: Orchestrates external ABC process
    XAigerWriter --> TimingInfo: Queries for box delays
    AigerReader --> TimingInfo: Validates timing results
```

Sources: [passes/techmap/abc9.cc:36-474](), [backends/aiger/xaiger.cc:41-128](), [frontends/aiger/aigerparse.cc:221-230](), [passes/techmap/abc9_exe.cc:171-176](), [kernel/timinginfo.h:28-204]()

## ABC9 Pass Structure

The ABC9 pass is implemented as a `ScriptPass` that orchestrates the entire mapping process through a series of sub-passes or phases defined in `passes/techmap/abc9.cc`.

### Key Phases

1.  **Check Phase**: Validates the design via `check(design, dff_mode)`, ensuring it's suitable for ABC9 processing. It checks for multiple carry ports and validates `abc9_flop` modules [passes/techmap/abc9_ops.cc:38-149]().
2.  **Map Phase**: Prepares the hierarchical design, handling boxes and flops via `prep_hier(design, dff_mode)` [passes/techmap/abc9_ops.cc:151-178]().
3.  **Pre Phase**: Transforms the design into a format suitable for ABC, identifying `abc9_box` and `abc9_carry` attributes.
4.  **Execution Phase**: Runs the ABC tool via `abc9_module(...)` in `passes/techmap/abc9_exe.cc`.
5.  **Unmap Phase**: Recovers the original structure while preserving optimizations by mapping internal `$abc$` named cells back to technology primitives.

Sources: [passes/techmap/abc9.cc:282-472](), [passes/techmap/abc9_ops.cc:38-151]()

## XAIGER Format

XAIGER is an extended version of the AIGER (And-Inverter Graph) format used as the interface between Yosys and ABC. Unlike standard AIGER, it allows for "boxes" (blackboxes/whiteboxes) and detailed timing information.

### XAIGER Writer

The `XAigerWriter` in `backends/aiger/xaiger.cc` converts Yosys's RTLIL representation into XAIGER. Key features include:
- **Combinatorial Loops**: Detection of loops during signal processing [backends/aiger/xaiger.cc:81-95]().
- **Box Handling**: Identification of modules with `abc9_box_seq` or `abc9_box_id` attributes [backends/aiger/xaiger.cc:232-246]().
- **Timing**: Integration of `TimingInfo` to pass arrival times and cell delays to ABC [backends/aiger/xaiger.cc:187-250]().

Sources: [backends/aiger/xaiger.cc:41-250]()

### AIGER Reader

The `AigerReader` in `frontends/aiger/aigerparse.cc` parses the ABC output. It uses a `ConstEvalAig` helper to evaluate constants and dependencies within the resulting AIG [frontends/aiger/aigerparse.cc:69-219](). It maps AIGER literals back to `RTLIL::SigBit` objects to reconstruct the module netlist.

Sources: [frontends/aiger/aigerparse.cc:221-240]()

## Sequential Logic Handling

ABC9 supports sequential synthesis by passing flip-flops through to ABC.

### Flip-Flop Management

1.  **Identification**: Locates `$_DFF_[NP]_` cells [backends/aiger/xaiger.cc:213-222]().
2.  **Attributes**: Uses the `abc9_flop` attribute on modules to treat them as sequential whiteboxes [passes/techmap/abc9_ops.cc:79-88]().
3.  **Validation**: Ensures `abc9_flop` modules have exactly one output and valid initialization values [passes/techmap/abc9_ops.cc:80-87]().
4.  **Optimization**: Allows ABC to perform retiming and sequential logic sweep across register boundaries.

Sources: [passes/techmap/abc9_ops.cc:79-148](), [backends/aiger/xaiger.cc:213-222]()

## Boxes and Whitebox Support

ABC9 handles complex primitives as "boxes" to prevent ABC from decomposing them into gates while still allowing ABC to understand their timing.

### Box Attributes

- `abc9_box`: Identifies a module as a box for ABC [passes/techmap/abc9_ops.cc:192-200]().
- `abc9_carry`: Marks ports for carry-chain processing. ABC requires carry-in to be the last PI and carry-out to be the last PO [passes/techmap/abc9_ops.cc:56-78]().
- `abc9_lut`: Used on modules to define them as LUT primitives for area/delay extraction [techlibs/xilinx/cells_sim.v:189-210]().

Sources: [passes/techmap/abc9_ops.cc:56-200](), [techlibs/xilinx/cells_sim.v:189-210]()

## ABC Execution

The `abc9_module` function in `passes/techmap/abc9_exe.cc` orchestrates the external process.

### Script Templates

ABC9 provides several built-in scripts stored in `RTLIL::constpad`:
- `abc9.script.default`: Standard optimization flow [passes/techmap/abc9.cc:41]().
- `abc9.script.flow`: High-effort optimization with multiple mapping rounds [passes/techmap/abc9.cc:45-68]().
- `abc9.script.flow3`: Uses `&syn2` and `&synch2` for aggressive area/delay trade-offs [passes/techmap/abc9.cc:78-82]().

### Delay and Costing
The `{D}` placeholder in scripts is replaced by the `-D` delay target (in picoseconds) [passes/techmap/abc9_exe.cc:231-233](). LUT costs are passed via a `lutdefs.txt` file generated in the temporary directory [passes/techmap/abc9_exe.cc:179-180]().

Sources: [passes/techmap/abc9.cc:41-88](), [passes/techmap/abc9_exe.cc:171-233]()

## Command Line Interface

| Option | Description |
|--------|-------------|
| `-exe <command>` | Specify the ABC executable (defaults to `yosys-abc`) [passes/techmap/abc9.cc:105-111](). |
| `-script <file>` | Provide a custom ABC script. If prefixed with `+`, interpreted as a command string [passes/techmap/abc9.cc:113-122](). |
| `-lut <width>` | Map to LUTs of maximum width $N$. Supports cost-doubling for widths $> w1$ [passes/techmap/abc9.cc:129-136](). |
| `-dff` | Enable sequential synthesis by passing DFF cells to ABC [passes/techmap/abc9.cc:150-155](). |
| `-maxlut <width>` | Discard auto-generated LUTs larger than this size [passes/techmap/abc9.cc:145-148](). |

Sources: [passes/techmap/abc9.cc:90-184]()

## Integration with Other Yosys Passes

ABC9 is a critical component of FPGA synthesis flows (e.g., Xilinx, iCE40). It typically follows `techmap` and `dfflegalize` and is followed by architecture-specific unmapping.

```mermaid
flowchart LR
    Synth["synth_xilinx"] --> Techmap["techmap -map +/abc9_map.v"]
    Techmap --> ABC9["abc9 -lut 6"]
    ABC9 --> Unmap["techmap -map +/abc9_unmap.v"]
```

Sources: [techlibs/common/Makefile.inc:34-36](), [passes/techmap/abc9.cc:282-472]()

---

# Page: Flip-Flop Mapping

# Flip-Flop Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/liberty/liberty.cc](frontends/liberty/liberty.cc)
- [kernel/ff.cc](kernel/ff.cc)
- [kernel/ff.h](kernel/ff.h)
- [kernel/ffinit.h](kernel/ffinit.h)
- [kernel/ffmerge.cc](kernel/ffmerge.cc)
- [kernel/ffmerge.h](kernel/ffmerge.h)
- [kernel/pattern.h](kernel/pattern.h)
- [passes/cmds/stat.cc](passes/cmds/stat.cc)
- [passes/opt/opt_dff.cc](passes/opt/opt_dff.cc)
- [passes/opt/opt_ffinv.cc](passes/opt/opt_ffinv.cc)
- [passes/sat/async2sync.cc](passes/sat/async2sync.cc)
- [passes/sat/clk2fflogic.cc](passes/sat/clk2fflogic.cc)
- [passes/techmap/dffinit.cc](passes/techmap/dffinit.cc)
- [passes/techmap/dfflegalize.cc](passes/techmap/dfflegalize.cc)
- [passes/techmap/dfflibmap.cc](passes/techmap/dfflibmap.cc)
- [passes/techmap/dffunmap.cc](passes/techmap/dffunmap.cc)
- [passes/techmap/libcache.cc](passes/techmap/libcache.cc)
- [passes/techmap/libparse.cc](passes/techmap/libparse.cc)
- [passes/techmap/libparse.h](passes/techmap/libparse.h)
- [passes/techmap/zinit.cc](passes/techmap/zinit.cc)
- [tests/liberty/libcache.ys](tests/liberty/libcache.ys)
- [tests/opt/bug1854.ys](tests/opt/bug1854.ys)
- [tests/techmap/dffinit.ys](tests/techmap/dffinit.ys)
- [tests/techmap/dfflegalize_dlatch_const.ys](tests/techmap/dfflegalize_dlatch_const.ys)
- [tests/techmap/dffunmap.ys](tests/techmap/dffunmap.ys)
- [tests/techmap/zinit.ys](tests/techmap/zinit.ys)
- [tests/unit/opt/optDffFindComplementaryPatternTest.cc](tests/unit/opt/optDffFindComplementaryPatternTest.cc)
- [tests/unit/techmap/libparseTest.cc](tests/unit/techmap/libparseTest.cc)
- [tests/various/chformal_check.ys](tests/various/chformal_check.ys)
- [tests/various/chformal_coverenable.ys](tests/various/chformal_coverenable.ys)
- [tests/various/clk2fflogic_effects.sh](tests/various/clk2fflogic_effects.sh)
- [tests/various/clk2fflogic_effects.sv](tests/various/clk2fflogic_effects.sv)
- [tests/various/stat.ys](tests/various/stat.ys)
- [tests/various/stat_hierarchy.ys](tests/various/stat_hierarchy.ys)

</details>



The Flip-Flop Mapping system in Yosys converts internal flip-flop representations to target technology cells defined in Liberty (.lib) files. This process is a key step in technology mapping, allowing designs with generic flip-flops to be implemented using the actual sequential cells available in the target technology library.

## Overview

The mapping process involves three primary stages: normalization of flip-flop types, legalizing them to match target capabilities, and finally mapping them to technology-specific primitives.

1.  **Normalization (`dfflegalize`)**: Converts various flip-flop and latch types into a canonical form supported by the target.
2.  **Technology Mapping (`dfflibmap`)**: Maps internal canonical cells to cells defined in a Liberty file.
3.  **Initialization Handling (`zinit`, `dffinit`)**: Manages power-up values and `INIT` parameters.

```mermaid
flowchart TB
    subgraph "Normalization & Legalization"
        raw["Internal FF Cells\n($dff, $adff, $dlatch, etc.)"]
        legalize["dfflegalize\n(Normalization)"]
        raw --> legalize
    end
    
    subgraph "Technology Mapping"
        libParser["Liberty Parser\n(libparse.cc)"]
        cellDefs["FF Cell Definitions\n(ff, clocked_on, next_state)"]
        dfflibmap["dfflibmap\n(Cell Matching)"]
        
        libParser --> cellDefs
        legalize --> dfflibmap
        cellDefs --> dfflibmap
    end
    
    subgraph "Initialization"
        zinit["zinit\n(Zero-Init Inversion)"]
        dffinit["dffinit\n(Set INIT Params)"]
        dfflibmap --> zinit
        zinit --> dffinit
    end
    
    dffinit --> final["Technology-Specific FF Cells\n(with INIT attributes)"]
```
Sources: [passes/techmap/dfflibmap.cc:1-20](), [passes/techmap/dfflegalize.cc:1-18](), [passes/techmap/zinit.cc:1-18]()

## Normalization and Legalization (`dfflegalize`)

The `dfflegalize` pass ensures that the flip-flops in the design match the capabilities of the target hardware. It can perform up-conversions (e.g., `dff` to `dffe`) or unmap features into soft logic if the target lacks specific hardware support (e.g., converting synchronous reset to a mux before the D input).

### Key Transformations
- **Upconversion**: Moving from a less capable cell to a more capable one (e.g., `$_DFF_P_` to `$_DFFE_PP_`) [passes/techmap/dfflegalize.cc:123-124]().
- **Inversion**: Adding inverters on control pins (clock, enable, reset) to match supported polarities [passes/techmap/dfflegalize.cc:127-129]().
- **Emulation**: Using combinations of other cells to emulate complex behavior like `DFFSR` (set/reset) using `ADFF` and muxes [passes/techmap/dfflegalize.cc:131-136]().

### Code Entity Association
The `DffLegalizePass` uses the `FfData` abstraction to manipulate flip-flop properties regardless of whether they are coarse or fine-grained cells.

```mermaid
flowchart LR
    class_DffLegalizePass["DffLegalizePass"]
    class_FfData["FfData"]
    enum_FfType["FfType (enum)"]
    
    class_DffLegalizePass -->|"uses"| class_FfData
    class_DffLegalizePass -->|"categorizes via"| enum_FfType
    
    subgraph "Supported Types"
        FF_DFF["FF_DFF"]
        FF_DFFE["FF_DFFE"]
        FF_ADFF["FF_ADFF"]
        FF_SDFF["FF_SDFF"]
    end
    
    enum_FfType --- FF_DFF
    enum_FfType --- FF_DFFE
```
Sources: [passes/techmap/dfflegalize.cc:28-46](), [kernel/ff.h:142-171]()

## Technology Mapping (`dfflibmap`)

The `dfflibmap` pass maps Yosys's internal fine-grained cells (e.g., `$_DFF_P_`) to cells in a Liberty file.

### Liberty Cell Analysis
The system parses Liberty files using `LibertyParser` [passes/techmap/libparse.h:163-215]() and searches for sequential cells. It specifically looks for:
- **`ff` blocks**: Define the state variables (e.g., `IQ`, `IQN`) [passes/techmap/dfflibmap.cc:134-137]().
- **`next_state` expressions**: Parsed to identify data and enable pins [passes/techmap/dfflibmap.cc:85-116]().
- **Control Pins**: Identified via `clocked_on`, `clear`, and `preset` attributes [passes/techmap/dfflibmap.cc:198-234]().

### Pin Identification Logic
For enable flip-flops, `dfflibmap` uses a LUT-based approach to identify enable pins from the `next_state` logic expression. It evaluates the expression for all 8 combinations of `D`, `Q`, and `E` to verify it matches standard enable logic ($D \cdot E + Q \cdot \overline{E}$) [passes/techmap/dfflibmap.cc:157-189]().

Sources: [passes/techmap/dfflibmap.cc:118-132](), [passes/techmap/libparse.cc:189-210]()

## Initialization and Reset Handling

Yosys provides several passes to handle flip-flop initialization values, which are critical for FPGA targets and formal verification.

### `zinit` - Zero Initialization
The `zinit` pass adds inverters to the D and Q ports of flip-flops to ensure they are all zero-initialized. If a flip-flop has an initial value of `1`, `zinit` flips the initialization to `0` and inserts inverters to maintain logic equivalence [passes/techmap/zinit.cc:28-41]().

### `dffinit` - Setting Parameters
The `dffinit` pass moves initialization values from the `init` attribute on wires to a parameter on the FF cell itself (often named `INIT`). This is a common requirement for FPGA bitstream generation [passes/techmap/dffinit.cc:32-36]().

### `clk2fflogic` and `async2sync`
For formal verification, these passes transform clocked behavior into combinatorial logic:
- **`clk2fflogic`**: Replaces clocked FFs with generic `$ff` cells using a global clock, facilitating multi-clock formal analysis [passes/sat/clk2fflogic.cc:48-50]().
- **`async2sync`**: Converts asynchronous reset/set inputs into synchronous circuits that emulate the same behavior [passes/sat/async2sync.cc:42-44]().

```mermaid
flowchart TD
    FfInitVals["FfInitVals (Helper Class)"]
    Zinit["ZinitPass"]
    Dffinit["DffinitPass"]
    
    FfInitVals -->|"reads init from"| WireAttr["Wire Attribute: \init"]
    Zinit -->|"uses"| FfInitVals
    Dffinit -->|"uses"| FfInitVals
    
    Zinit -->|"modifies"| FfData["FfData::flip_bits()"]
    Dffinit -->|"sets"| CellParam["Cell Parameter: INIT"]
```
Sources: [passes/techmap/zinit.cc:62-82](), [passes/techmap/dffinit.cc:98-128](), [kernel/ff.h:187]()

## Data Structures: `FfData` and `FfInitVals`

The `FfData` structure in `kernel/ff.h` is the unified representation for all sequential elements (FFs and latches) in Yosys.

| Member | Description |
| :--- | :--- |
| `has_clk` | True if edge-sensitive [kernel/ff.h:96]() |
| `has_ce` | True if clock enable is present [kernel/ff.h:99]() |
| `has_arst` | True if asynchronous reset is present [kernel/ff.h:109]() |
| `sig_q`, `sig_d` | Signal specs for output and data input [kernel/ff.h:148-150]() |
| `val_init` | Constant representing the power-up value [kernel/ff.h:168]() |

`FfInitVals` is a helper class used to track and manage initial values across a module, ensuring that `SigMap` aliases are handled correctly when retrieving `\init` attributes [kernel/ffinit.h]().

Sources: [kernel/ff.h:81-140](), [passes/techmap/dfflegalize.cc:182-183]()

## Summary Table: Internal Cell Naming
Internal fine-grained cells follow a strict naming convention used by `dfflibmap` and `dfflegalize`:

| Pattern | Component Polarity |
| :--- | :--- |
| `$_DFF_[NP]_` | Clock (P=Positive, N=Negative) [passes/techmap/dfflibmap.cc:58-59]() |
| `$_DFFE_[NP][NP]_` | Clock, Enable [passes/techmap/dfflibmap.cc:70-73]() |
| `$_DFF_[NP][NP][01]_` | Clock, Reset, Reset Value [passes/techmap/dfflibmap.cc:61-68]() |
| `$_DFFSR_[NP][NP][NP]_` | Clock, Set, Clear [passes/techmap/dfflibmap.cc:75-82]() |

Sources: [passes/techmap/dfflibmap.cc:58-82](), [passes/techmap/dfflegalize.cc:105-120]()

---

# Page: Target-Specific Synthesis

# Target-Specific Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [passes/techmap/extract_counter.cc](passes/techmap/extract_counter.cc)
- [passes/techmap/nlutmap.cc](passes/techmap/nlutmap.cc)
- [passes/techmap/shregmap.cc](passes/techmap/shregmap.cc)
- [techlibs/achronix/synth_achronix.cc](techlibs/achronix/synth_achronix.cc)
- [techlibs/anlogic/synth_anlogic.cc](techlibs/anlogic/synth_anlogic.cc)
- [techlibs/coolrunner2/synth_coolrunner2.cc](techlibs/coolrunner2/synth_coolrunner2.cc)
- [techlibs/easic/synth_easic.cc](techlibs/easic/synth_easic.cc)
- [techlibs/greenpak4/Makefile.inc](techlibs/greenpak4/Makefile.inc)
- [techlibs/greenpak4/cells_blackbox.v](techlibs/greenpak4/cells_blackbox.v)
- [techlibs/greenpak4/cells_map.v](techlibs/greenpak4/cells_map.v)
- [techlibs/greenpak4/cells_sim.v](techlibs/greenpak4/cells_sim.v)
- [techlibs/greenpak4/cells_sim_ams.v](techlibs/greenpak4/cells_sim_ams.v)
- [techlibs/greenpak4/cells_sim_digital.v](techlibs/greenpak4/cells_sim_digital.v)
- [techlibs/greenpak4/cells_sim_wip.v](techlibs/greenpak4/cells_sim_wip.v)
- [techlibs/greenpak4/gp_dff.lib](techlibs/greenpak4/gp_dff.lib)
- [techlibs/greenpak4/synth_greenpak4.cc](techlibs/greenpak4/synth_greenpak4.cc)
- [techlibs/ice40/Makefile.inc](techlibs/ice40/Makefile.inc)
- [techlibs/ice40/abc9_model.v](techlibs/ice40/abc9_model.v)
- [techlibs/ice40/arith_map.v](techlibs/ice40/arith_map.v)
- [techlibs/ice40/cells_map.v](techlibs/ice40/cells_map.v)
- [techlibs/ice40/cells_sim.v](techlibs/ice40/cells_sim.v)
- [techlibs/ice40/ff_map.v](techlibs/ice40/ff_map.v)
- [techlibs/ice40/ice40_opt.cc](techlibs/ice40/ice40_opt.cc)
- [techlibs/ice40/ice40_wrapcarry.cc](techlibs/ice40/ice40_wrapcarry.cc)
- [techlibs/ice40/synth_ice40.cc](techlibs/ice40/synth_ice40.cc)
- [techlibs/intel/synth_intel.cc](techlibs/intel/synth_intel.cc)
- [techlibs/sf2/synth_sf2.cc](techlibs/sf2/synth_sf2.cc)
- [techlibs/xilinx/Makefile.inc](techlibs/xilinx/Makefile.inc)
- [techlibs/xilinx/cells_map.v](techlibs/xilinx/cells_map.v)
- [techlibs/xilinx/ff_map.v](techlibs/xilinx/ff_map.v)
- [techlibs/xilinx/mux_map.v](techlibs/xilinx/mux_map.v)
- [techlibs/xilinx/synth_xilinx.cc](techlibs/xilinx/synth_xilinx.cc)

</details>



Target-specific synthesis in Yosys is the final stage of the RTL synthesis process that transforms optimized designs into technology-specific implementations for particular FPGA and ASIC architectures. While the [Technology Mapping](#5) process converts generic gates into abstract technology primitives, target-specific synthesis applies vendor-specific optimizations and maps to actual device primitives.

## Overview of Target-Specific Synthesis

Target-specific synthesis commands in Yosys (e.g., `synth_xilinx`, `synth_ice40`, `synth_intel`) orchestrate a sequence of transformation passes tailored to specific architectures. These commands ensure that designs are optimized for the target's unique features, such as Carry Chains, DSP blocks, and specialized Memory primitives.

```mermaid
flowchart TD
    RTLIL["RTLIL Representation"]
    TechMap["Technology Mapping"]
    TargetSynth["Target-Specific Synthesis"]
    Output["Output Files (EDIF/BLIF/JSON/VQM)"]
    
    RTLIL --> TechMap
    TechMap --> TargetSynth
    TargetSynth --> Output
    
    subgraph Targets["Target-Specific Synthesis Commands"]
        XilinxSynth["synth_xilinx<br>Xilinx FPGAs"]
        iCE40Synth["synth_ice40<br>Lattice iCE40"]
        IntelSynth["synth_intel<br>Intel FPGAs"]
        GP4Synth["synth_greenpak4<br>Silego GreenPAK4"]
    end
    
    TargetSynth --- Targets
```

Sources: [techlibs/xilinx/synth_xilinx.cc:29-143](), [techlibs/ice40/synth_ice40.cc:28-124](), [techlibs/intel/synth_intel.cc:29-88](), [techlibs/greenpak4/synth_greenpak4.cc:28-68]()

## Synthesis Command Architecture

All target-specific synthesis commands are implemented as subclasses of the `ScriptPass` class. This allows them to define a "recipe" of other Yosys passes to execute in a specific order.

```mermaid
classDiagram
    class ScriptPass {
        <<interface>>
        +script()
        +execute()
    }
    class SynthXilinxPass {
        +family: string
        +script() override
    }
    class SynthIce40Pass {
        +device_opt: string
        +script() override
    }
    class SynthIntelPass {
        +family_opt: string
        +script() override
    }
    class SynthGreenPAK4Pass {
        +part: string
        +script() override
    }
    ScriptPass <|-- SynthXilinxPass
    ScriptPass <|-- SynthIce40Pass
    ScriptPass <|-- SynthIntelPass
    ScriptPass <|-- SynthGreenPAK4Pass
```

Sources: [techlibs/xilinx/synth_xilinx.cc:29-31](), [techlibs/ice40/synth_ice40.cc:28-30](), [techlibs/intel/synth_intel.cc:29-30](), [techlibs/greenpak4/synth_greenpak4.cc:28-30]()

## Supported Target Families

### Xilinx FPGAs
The `synth_xilinx` command targets Xilinx devices from Spartan 3 through UltraScale+. It handles complex mapping for DSP48 slices, SRL16E/SRLC32E shift registers, and various Block RAM configurations. For details, see [Xilinx FPGAs](#6.1).

*   **Families:** `xc7` (default), `xcu`, `xcup`, `xc6s`, `xc5v`, etc. [techlibs/xilinx/synth_xilinx.cc:55-70]()
*   **Key Features:** Wide LUT muxing (MUXF7/8/9), Carry4 mapping, and URAM inference for UltraScale+. [techlibs/xilinx/synth_xilinx.cc:95-115]()

### Lattice iCE40
The `synth_ice40` command provides a mature flow for Lattice iCE40 FPGAs, supporting the HX, LP, and UltraPlus (U) series. For details, see [Lattice iCE40](#6.2).

*   **Key Passes:** `ice40_opt` for architecture-specific logic reduction [techlibs/ice40/ice40_opt.cc:204-205](), `ice40_wrapcarry` for carry chain handling [techlibs/ice40/Makefile.inc:23]().
*   **Resources:** SB_LUT4, SB_CARRY, SB_RAM40_4K, and SB_SPRAM256KA. [techlibs/ice40/synth_ice40.cc:80-94]()

### Lattice ECP5
The `synth_ecp5` flow (and related `synth_lattice` for MachXO2/Nexus) maps to Lattice's mid-range FPGA architectures. For details, see [Lattice ECP5](#6.3).

### Other FPGA and ASIC Targets
Yosys supports a vast array of other targets through specialized `synth_*` commands. For details, see [Other FPGA and ASIC Targets](#6.4).

| Target | Command | Key Primitives / Features |
| :--- | :--- | :--- |
| **Intel (Altera)** | `synth_intel` | MAX10, Cyclone IV/10LP. [techlibs/intel/synth_intel.cc:40-45]() |
| **GreenPAK4** | `synth_greenpak4` | `GP_LUT`, `GP_DFF`, `GP_SHREG`. [techlibs/greenpak4/synth_greenpak4.cc:181-191]() |
| **CoolRunner2** | `synth_coolrunner2` | CPLD macrocells. [techlibs/coolrunner2/synth_coolrunner2.cc:1]() |
| **Anlogic** | `synth_anlogic` | Eagle family FPGAs. [techlibs/anlogic/synth_anlogic.cc:1]() |

## Core Sub-systems for Target Synthesis

### Shift Register Mapping (`shregmap`)
Many FPGAs (Xilinx, GreenPAK4) have specialized hardware for shift registers. The `shregmap` pass identifies flip-flop chains and converts them to target primitives like `SRL16E` or `GP_SHREG`.
*   **Implementation:** [passes/techmap/shregmap.cc:95-110]()
*   **GreenPAK4 Example:** [passes/techmap/shregmap.cc:56-93]()

### Counter Extraction (`extract_counter`)
This pass identifies adder-based counters and maps them to specialized counter primitives if available on the target (e.g., GreenPAK4 `GP_DCMP`).
*   **Implementation:** [passes/techmap/extract_counter.cc:90-111]()
*   **Logic:** Analyzes `$alu` cells for increment/decrement patterns. [passes/techmap/extract_counter.cc:123-162]()

### Architecture-Specific Optimization
Targets often require a final cleanup pass to merge or simplify technology-specific cells. For example, `ice40_opt` simplifies `SB_CARRY` and `SB_LUT4` combinations that have constant inputs.
*   **Implementation:** [techlibs/ice40/ice40_opt.cc:36-156]()

## Target Techlibs Structure
Each target's support is located in `techlibs/<target>/` and typically includes:
1.  **Synthesis Script:** `synth_<target>.cc` (The main entry point).
2.  **Simulation Models:** `cells_sim.v` (Verilog models for functional simulation). [techlibs/ice40/cells_sim.v:1-121]()
3.  **Mapping Files:** `cells_map.v` (Techmap rules for converting RTLIL to primitives). [techlibs/xilinx/cells_map.v:21-30]()
4.  **Timing Models:** `abc9_model.v` (Used by the ABC9 timing-driven synthesis flow). [techlibs/xilinx/Makefile.inc:48]()

Sources: [techlibs/xilinx/Makefile.inc:1-65](), [techlibs/ice40/Makefile.inc:1-27](), [techlibs/greenpak4/Makefile.inc:1-10]()

---

# Page: Xilinx FPGAs

# Xilinx FPGAs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/aiger/xaiger.cc](backends/aiger/xaiger.cc)
- [frontends/aiger/Makefile.inc](frontends/aiger/Makefile.inc)
- [frontends/aiger/aigerparse.cc](frontends/aiger/aigerparse.cc)
- [frontends/aiger/aigerparse.h](frontends/aiger/aigerparse.h)
- [kernel/constids.inc](kernel/constids.inc)
- [kernel/timinginfo.h](kernel/timinginfo.h)
- [passes/cmds/portarcs.cc](passes/cmds/portarcs.cc)
- [passes/cmds/sta.cc](passes/cmds/sta.cc)
- [passes/techmap/abc.cc](passes/techmap/abc.cc)
- [passes/techmap/abc9.cc](passes/techmap/abc9.cc)
- [passes/techmap/abc9_exe.cc](passes/techmap/abc9_exe.cc)
- [passes/techmap/abc9_ops.cc](passes/techmap/abc9_ops.cc)
- [passes/techmap/abc_new.cc](passes/techmap/abc_new.cc)
- [passes/techmap/liberty_cache.h](passes/techmap/liberty_cache.h)
- [passes/techmap/shregmap.cc](passes/techmap/shregmap.cc)
- [techlibs/gatemate/gatemate_foldinv.cc](techlibs/gatemate/gatemate_foldinv.cc)
- [techlibs/greenpak4/greenpak4_dffinv.cc](techlibs/greenpak4/greenpak4_dffinv.cc)
- [techlibs/ice40/Makefile.inc](techlibs/ice40/Makefile.inc)
- [techlibs/ice40/abc9_model.v](techlibs/ice40/abc9_model.v)
- [techlibs/ice40/arith_map.v](techlibs/ice40/arith_map.v)
- [techlibs/ice40/cells_map.v](techlibs/ice40/cells_map.v)
- [techlibs/ice40/cells_sim.v](techlibs/ice40/cells_sim.v)
- [techlibs/ice40/ff_map.v](techlibs/ice40/ff_map.v)
- [techlibs/ice40/ice40_opt.cc](techlibs/ice40/ice40_opt.cc)
- [techlibs/ice40/ice40_wrapcarry.cc](techlibs/ice40/ice40_wrapcarry.cc)
- [techlibs/ice40/synth_ice40.cc](techlibs/ice40/synth_ice40.cc)
- [techlibs/microchip/microchip_dffopt.cc](techlibs/microchip/microchip_dffopt.cc)
- [techlibs/microchip/microchip_dsp.cc](techlibs/microchip/microchip_dsp.cc)
- [techlibs/xilinx/Makefile.inc](techlibs/xilinx/Makefile.inc)
- [techlibs/xilinx/abc9_model.v](techlibs/xilinx/abc9_model.v)
- [techlibs/xilinx/arith_map.v](techlibs/xilinx/arith_map.v)
- [techlibs/xilinx/cells_map.v](techlibs/xilinx/cells_map.v)
- [techlibs/xilinx/cells_sim.v](techlibs/xilinx/cells_sim.v)
- [techlibs/xilinx/cells_xtra.py](techlibs/xilinx/cells_xtra.py)
- [techlibs/xilinx/cells_xtra.v](techlibs/xilinx/cells_xtra.v)
- [techlibs/xilinx/ff_map.v](techlibs/xilinx/ff_map.v)
- [techlibs/xilinx/lut_map.v](techlibs/xilinx/lut_map.v)
- [techlibs/xilinx/mux_map.v](techlibs/xilinx/mux_map.v)
- [techlibs/xilinx/synth_xilinx.cc](techlibs/xilinx/synth_xilinx.cc)
- [techlibs/xilinx/xilinx_dffopt.cc](techlibs/xilinx/xilinx_dffopt.cc)
- [techlibs/xilinx/xilinx_dsp.cc](techlibs/xilinx/xilinx_dsp.cc)
- [techlibs/xilinx/xilinx_dsp.pmg](techlibs/xilinx/xilinx_dsp.pmg)
- [techlibs/xilinx/xilinx_srl.cc](techlibs/xilinx/xilinx_srl.cc)
- [tests/arch/anlogic/mux.ys](tests/arch/anlogic/mux.ys)
- [tests/arch/ecp5/mux.ys](tests/arch/ecp5/mux.ys)
- [tests/arch/efinix/mux.ys](tests/arch/efinix/mux.ys)
- [tests/arch/ice40/rom.ys](tests/arch/ice40/rom.ys)
- [tests/arch/nexus/mux.ys](tests/arch/nexus/mux.ys)
- [tests/arch/xilinx/mux.ys](tests/arch/xilinx/mux.ys)
- [tests/arch/xilinx/mux_lut4.ys](tests/arch/xilinx/mux_lut4.ys)
- [tests/arch/xilinx/xilinx_dffopt.ys](tests/arch/xilinx/xilinx_dffopt.ys)
- [tests/simple_abc9/abc9.v](tests/simple_abc9/abc9.v)
- [tests/techmap/xaiger2-5169.ys](tests/techmap/xaiger2-5169.ys)
- [tests/various/sta.ys](tests/various/sta.ys)

</details>



This page documents the Xilinx FPGA support in Yosys, focusing on the `synth_xilinx` synthesis pass. This pass transforms RTL designs into netlists optimized for implementation on Xilinx FPGA devices. For information on other FPGA vendor support, see [Target-Specific Synthesis](#6).

## Supported FPGA Families

Yosys supports synthesis for a wide range of Xilinx FPGA families, from older Virtex and Spartan devices to modern UltraScale architectures. The `family` parameter in `SynthXilinxPass` determines the specific architecture mapping.

| Family Code | Description | LUT Size | Notes |
|-------------|-------------|----------|-------|
| `xcup` | UltraScale Plus | 6 | Wide LUT size: 9 [techlibs/xilinx/synth_xilinx.cc:56]() |
| `xcu` | UltraScale | 6 | Wide LUT size: 9 [techlibs/xilinx/synth_xilinx.cc:57]() |
| `xc7` | Series 7 | 6 | Default target, wide LUT size: 8 [techlibs/xilinx/synth_xilinx.cc:58]() |
| `xc6s` | Spartan 6 | 6 | Wide LUT size: 8 [techlibs/xilinx/synth_xilinx.cc:59]() |
| `xc6v` | Virtex 6 | 6 | Wide LUT size: 8 [techlibs/xilinx/synth_xilinx.cc:60]() |
| `xc5v` | Virtex 5 | 6 | Wide LUT size: 8, experimental [techlibs/xilinx/synth_xilinx.cc:61]() |
| `xc4v` | Virtex 4 | 4 | Wide LUT size: 8, experimental [techlibs/xilinx/synth_xilinx.cc:62]() |
| `xc3sda` | Spartan 3A DSP | 4 | Wide LUT size: 8, experimental [techlibs/xilinx/synth_xilinx.cc:63]() |
| `xc3sa` | Spartan 3A | 4 | Wide LUT size: 8, experimental [techlibs/xilinx/synth_xilinx.cc:64]() |
| `xc3se` | Spartan 3E | 4 | Wide LUT size: 8, experimental [techlibs/xilinx/synth_xilinx.cc:65]() |
| `xc3s` | Spartan 3 | 4 | Wide LUT size: 8, experimental [techlibs/xilinx/synth_xilinx.cc:66]() |
| `xc2vp` | Virtex 2 Pro | 4 | Wide LUT size: 8, experimental [techlibs/xilinx/synth_xilinx.cc:67]() |
| `xc2v` | Virtex 2 | 4 | Wide LUT size: 8, experimental [techlibs/xilinx/synth_xilinx.cc:68]() |
| `xcve` | Virtex E, Spartan 2E | 4 | Wide LUT size: 6, experimental [techlibs/xilinx/synth_xilinx.cc:69]() |
| `xcv` | Virtex, Spartan 2 | 4 | Wide LUT size: 6, experimental [techlibs/xilinx/synth_xilinx.cc:70]() |

Sources: [techlibs/xilinx/synth_xilinx.cc:52-71](), [techlibs/xilinx/synth_xilinx.cc:292-312]()

## Synthesis Flow Architecture

The Xilinx synthesis flow in Yosys follows a sequence of transformation stages defined in `SynthXilinxPass::execute`.

```mermaid
flowchart TD
    Start("Input Design (Verilog/RTL)")
    Prepare("Preparation\n- proc, flatten, opt_expr")
    DSP("DSP Mapping\n- mul2dsp\n- xilinx_dsp")
    Coarse("Coarse Optimization\n- alumap, opt, fsm")
    Memory("Memory Mapping\n- memory_libmap\n- memory_map")
    FFRAM("FF/RAM Mapping\n- opt_lut, opt_merge")
    Fine("Fine Optimization\n- shregmap\n- muxcover")
    Cells("Cell Mapping\n- techmap\n- iopadmap")
    FFs("Flip-Flop Mapping\n- dfflegalize\n- dffinit")
    LUTs("LUT Mapping\n- abc/abc9\n- opt_lut")
    Finalize("Finalization\n- clkbufmap\n- extractinv (ISE)")
    Check("Check Design")
    Output("Output Generation\n- EDIF/BLIF/JSON")

    Start --> Prepare
    Prepare --> DSP
    DSP --> Coarse
    Coarse --> Memory
    Memory --> FFRAM
    FFRAM --> Fine
    Fine --> Cells
    Cells --> FFs
    FFs --> LUTs
    LUTs --> Finalize
    Finalize --> Check
    Check --> Output
```

Sources: [techlibs/xilinx/synth_xilinx.cc:340-733]()

## Key Features and Components

### Resource Inference and Mapping

Yosys leverages specialized passes and technology map files to infer Xilinx-specific hardware primitives.

```mermaid
graph TD
    subgraph "Resource Inference (synth_xilinx.cc)"
        Multipliers["Multipliers"] --> |"mul2dsp,\nxilinx_dsp.cc"| DSPs["DSP48E1/DSP48E2"]
        Memories["Memory Arrays"] --> |"memory_bram,\nmemory_libmap"| RAMs["RAMB18E1/RAMB36E1"]
        ShiftRegs["Shift Registers"] --> |"shregmap.cc,\nxilinx_srl.cc"| SRLs["SRL16E/SRLC32E"]
        WideMuxes["Wide Multiplexers"] --> |"muxcover\n(with -widemux)"| MUXFs["MUXF7/MUXF8/MUXF9"]
    end
```

- **DSP Inference**: The `xilinx_dsp` pass uses the `pmgen` pattern matcher (defined in `techlibs/xilinx/xilinx_dsp.pmg`) to identify multiply-accumulate patterns suitable for DSP48 blocks [techlibs/xilinx/xilinx_dsp.cc:1-50]().
- **Shift Register Inference**: Shift registers are mapped using `shregmap` [passes/techmap/shregmap.cc:95-105]() and `xilinx_srl` [techlibs/xilinx/xilinx_srl.cc:1-40](). Fixed-length chains are converted to `SRL16E` or `SRLC32E` primitives in `techlibs/xilinx/cells_map.v` [techlibs/xilinx/cells_map.v:21-140]().

Sources: [techlibs/xilinx/synth_xilinx.cc:391-450](), [techlibs/xilinx/synth_xilinx.cc:570-592](), [techlibs/xilinx/cells_map.v:21-140]()

### ABC9 Integration for Xilinx

The ABC9 flow provides timing-aware synthesis by using "whitebox" models of Xilinx primitives. This allows ABC to understand the internal delays of LUTs and FFs.

- **XAIGER Format**: Designs are converted to the Extended AIGER format for ABC9 processing [backends/aiger/xaiger.cc:41-60]().
- **Timing Models**: Delays for LUTs (e.g., `LUT1` to `LUT6`) are specified in `techlibs/xilinx/cells_sim.v` using `specify` blocks [techlibs/xilinx/cells_sim.v:190-265]().
- **Sequential Synthesis**: When the `-dff` option is used, ABC9 can perform retiming and sequential optimizations across `FDRE`/`FDCE` primitives [passes/techmap/abc9.cc:150-160]().

Sources: [passes/techmap/abc9.cc:36-89](), [techlibs/xilinx/cells_sim.v:189-265](), [backends/aiger/xaiger.cc:128-185]()

### IO and Clock Handling

#### IO Pad Mapping
The `iopadmap` pass attaches physical buffer primitives to top-level ports.
- `IBUF`: Input buffer [techlibs/xilinx/cells_sim.v:32-46]().
- `OBUF`: Output buffer [techlibs/xilinx/cells_sim.v:59-71]().
- `IOBUF`: Bidirectional buffer [techlibs/xilinx/cells_sim.v:73-90]().

#### Clock Buffer Insertion
The `clkbufmap` pass identifies clock signals and inserts `BUFG` primitives [techlibs/xilinx/cells_sim.v:108-117]().

Sources: [techlibs/xilinx/synth_xilinx.cc:606-618](), [techlibs/xilinx/cells_sim.v:32-117]()

## Command Line Options

| Option | Description | Source |
|--------|-------------|--------|
| `-top <module>` | Set top module | [techlibs/xilinx/synth_xilinx.cc:49]() |
| `-family <arch>` | Target architecture (xc7, xcu, xcup, etc.) | [techlibs/xilinx/synth_xilinx.cc:52]() |
| `-abc9` | Use ABC9 flow for mapping | [techlibs/xilinx/synth_xilinx.cc:136]() |
| `-nowidelut` | Disable MUXF7/8/9 resources for wide LUTs | [techlibs/xilinx/synth_xilinx.cc:95]() |
| `-widemux <n>` | Threshold for hard MUX inference | [techlibs/xilinx/synth_xilinx.cc:112]() |
| `-ise` | Generate ISE-compatible netlist (extracts inverters) | [techlibs/xilinx/synth_xilinx.cc:80]() |

## Implementation Classes and Data Flow

The synthesis is orchestrated by `SynthXilinxPass`, which inherits from `ScriptPass`.

```mermaid
classDiagram
    class SynthXilinxPass {
        +execute(args, design)
        +clear_flags()
        -family : string
        -abc9 : bool
        -widemux : int
    }
    class Abc9Pass {
        +execute(args, design)
    }
    class XAigerWriter {
        +module : Module*
        +bit2aig(bit)
        +write_xaig(stream)
    }
    SynthXilinxPass ..> Abc9Pass : calls if -abc9
    Abc9Pass ..> XAigerWriter : uses for ABC9 I/O
```

Sources: [techlibs/xilinx/synth_xilinx.cc:29-31](), [passes/techmap/abc9.cc:36-38](), [backends/aiger/xaiger.cc:41-43]()

### Flip-Flop and LUT Mapping Primitives

The final netlist consists of Xilinx-specific cells defined in `techlibs/xilinx/cells_sim.v`:
- **LUTs**: `LUT1` through `LUT6` [techlibs/xilinx/cells_sim.v:190-265]().
- **Flip-Flops**: `FDRE`, `FDSE`, `FDCE`, `FDPE` [techlibs/xilinx/cells_sim.v:474-550]().
- **Arithmetic**: `CARRY4` [techlibs/xilinx/cells_sim.v:1140-1160]().

Sources: [techlibs/xilinx/cells_sim.v:190-1160]()

---

# Page: Lattice iCE40

# Lattice iCE40

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [passes/techmap/shregmap.cc](passes/techmap/shregmap.cc)
- [techlibs/ice40/Makefile.inc](techlibs/ice40/Makefile.inc)
- [techlibs/ice40/abc9_model.v](techlibs/ice40/abc9_model.v)
- [techlibs/ice40/arith_map.v](techlibs/ice40/arith_map.v)
- [techlibs/ice40/brams.txt](techlibs/ice40/brams.txt)
- [techlibs/ice40/brams_map.v](techlibs/ice40/brams_map.v)
- [techlibs/ice40/cells_map.v](techlibs/ice40/cells_map.v)
- [techlibs/ice40/cells_sim.v](techlibs/ice40/cells_sim.v)
- [techlibs/ice40/ff_map.v](techlibs/ice40/ff_map.v)
- [techlibs/ice40/ice40_opt.cc](techlibs/ice40/ice40_opt.cc)
- [techlibs/ice40/ice40_wrapcarry.cc](techlibs/ice40/ice40_wrapcarry.cc)
- [techlibs/ice40/spram.txt](techlibs/ice40/spram.txt)
- [techlibs/ice40/spram_map.v](techlibs/ice40/spram_map.v)
- [techlibs/ice40/synth_ice40.cc](techlibs/ice40/synth_ice40.cc)
- [techlibs/ice40/tests/test_bram.sh](techlibs/ice40/tests/test_bram.sh)
- [techlibs/ice40/tests/test_bram.v](techlibs/ice40/tests/test_bram.v)
- [techlibs/ice40/tests/test_bram_tb.v](techlibs/ice40/tests/test_bram_tb.v)
- [techlibs/xilinx/Makefile.inc](techlibs/xilinx/Makefile.inc)
- [techlibs/xilinx/cells_map.v](techlibs/xilinx/cells_map.v)
- [techlibs/xilinx/ff_map.v](techlibs/xilinx/ff_map.v)
- [techlibs/xilinx/mux_map.v](techlibs/xilinx/mux_map.v)
- [techlibs/xilinx/synth_xilinx.cc](techlibs/xilinx/synth_xilinx.cc)
- [tests/arch/analogdevices/.gitignore](tests/arch/analogdevices/.gitignore)
- [tests/arch/analogdevices/lutram.ys](tests/arch/analogdevices/lutram.ys)
- [tests/arch/analogdevices/mem_gen.py](tests/arch/analogdevices/mem_gen.py)
- [tests/arch/common/blockram.v](tests/arch/common/blockram.v)
- [tests/arch/common/blockrom.v](tests/arch/common/blockrom.v)
- [tests/arch/ecp5/memories.ys](tests/arch/ecp5/memories.ys)
- [tests/arch/gatemate/memory.ys](tests/arch/gatemate/memory.ys)
- [tests/arch/ice40/memories.ys](tests/arch/ice40/memories.ys)
- [tests/arch/quicklogic/qlf_k6n10f/.gitignore](tests/arch/quicklogic/qlf_k6n10f/.gitignore)

</details>



This page documents the Lattice iCE40 synthesis flow in Yosys, which provides specialized synthesis support for Lattice's iCE40 family of FPGAs. The synthesis flow translates hardware designs from RTL (Register Transfer Level) to a netlist that targets the iCE40 architecture's specific features and primitives. For general synthesis concepts, see [Core Framework](#2) and [Technology Mapping](#5).

## 1. Overview

The Lattice iCE40 family consists of small, low-power FPGAs that are popular in mobile and embedded applications. Yosys provides comprehensive support for this architecture through a dedicated synthesis flow implemented in the `synth_ice40` command.

### 1.1 Device Variants

The iCE40 synthesis flow supports three primary device variants:

| Variant | Description | Characteristics |
|---------|-------------|----------------|
| HX      | High-performance | Balanced performance and resources |
| LP      | Low-power | Optimized for low power consumption |
| U       | UltraPlus | Enhanced with DSP blocks and SPRAM |

Each variant has specific timing characteristics and resource constraints that the synthesis flow accommodates through device-specific optimizations.

Sources: [techlibs/ice40/synth_ice40.cc:47-49](), [techlibs/ice40/cells_sim.v:189-224]()

### 1.2 Key Features

The iCE40 synthesis flow provides:

- Automatic inference and mapping of block RAMs (BRAM) and single-port RAMs (SPRAM)
- Carry chain optimization for efficient arithmetic operations
- Support for clock enable and synchronous set/reset in flip-flops
- DSP inference for iCE40 UltraPlus devices
- Multiple output formats (BLIF, EDIF, JSON) for downstream tools

Sources: [techlibs/ice40/synth_ice40.cc:80-95]()

## 2. Architecture Resources

The iCE40 architecture consists of several key components that Yosys targets during synthesis.

Title: iCE40 FPGA Architecture and Code Entities
```mermaid
flowchart TB
    subgraph "iCE40 FPGA Architecture"
        direction TB
        
        subgraph "Logic Elements"
            LUT4["SB_LUT4\n(cells_sim.v)"]
            CARRY["SB_CARRY\n(cells_sim.v)"]
            LOGIC_FF["SB_DFF*\n(cells_sim.v)"]
        end
        
        subgraph "Memory Elements"
            BRAM["SB_RAM40_4K\n(brams_map.v)"]
            SPRAM["SB_SPRAM256KA\n(spram_map.v)"]
        end
        
        subgraph "IO Elements"
            IO["SB_IO\n(cells_sim.v)"]
            GBIO["SB_GB_IO\n(cells_sim.v)"]
        end
        
        subgraph "Special Resources"
            GB["SB_GB\n(cells_sim.v)"]
            DSP["SB_MAC16\n(dsp_map.v)"]
        end
        
        LUT4 <--> CARRY
        LUT4 <--> LOGIC_FF
    end
```

Sources: [techlibs/ice40/cells_sim.v:16-172](), [techlibs/ice40/cells_sim.v:176-260](), [techlibs/ice40/Makefile.inc:6-16]()

### 2.1 Logic Elements

#### LUT4 (SB_LUT4)

The primary logic element in iCE40 is the 4-input lookup table (LUT4), which can implement any 4-input boolean function. The LUT4 has:

- 4 inputs (I0, I1, I2, I3)
- 1 output (O)
- 16-bit configuration parameter (LUT_INIT)

Sources: [techlibs/ice40/cells_sim.v:176-225](), [techlibs/ice40/cells_map.v:1-32]()

#### Carry Chain (SB_CARRY)

The carry logic enables efficient implementation of arithmetic operations:

- 2 data inputs (I0, I1)
- 1 carry input (CI)
- 1 carry output (CO)

Sources: [techlibs/ice40/cells_sim.v:227-260](), [techlibs/ice40/arith_map.v:20-74]()

### 2.2 Sequential Elements

The iCE40 provides various flip-flop primitives to match different design requirements. The mapping from generic `$dff` or `$dffe` cells to iCE40 primitives is handled in `ff_map.v`.

| Primitive     | Description                                  | Features           |
|---------------|----------------------------------------------|-------------------|
| SB_DFF        | Basic D flip-flop                            | Clock             |
| SB_DFFE       | D flip-flop with enable                      | Clock, Enable      |
| SB_DFFSR      | D flip-flop with sync reset                  | Clock, Reset       |
| SB_DFFR       | D flip-flop with async reset                 | Clock, Async Reset |
| SB_DFFS       | D flip-flop with async set                   | Clock, Async Set   |
| SB_DFFSS      | D flip-flop with sync set                    | Clock, Set         |

Sources: [techlibs/ice40/cells_sim.v:262-791](), [techlibs/ice40/ff_map.v:1-25]()

### 2.3 Memory Resources

The iCE40 provides two types of RAM resources:

1. **Block RAM (SB_RAM40_4K)**: 4Kb memory blocks. Yosys uses `brams.txt` to define the configuration rules for the `memory_bram` pass.
2. **Single Port RAM (SB_SPRAM256KA)**: 256Kb memory blocks (UltraPlus only), mapped via `spram_map.v`.

Sources: [techlibs/ice40/synth_ice40.cc:93-94](), [techlibs/ice40/Makefile.inc:11-14](), [techlibs/ice40/brams.txt:1-10]()

## 3. Synthesis Flow

The iCE40 synthesis flow consists of a series of passes that progressively transform RTL into an optimized netlist targeting iCE40 primitives.

Title: synth_ice40 Pass Pipeline
```mermaid
flowchart TD
    START["synth_ice40"] --> HIER["hierarchy -check"]
    HIER --> PROC["proc"]
    PROC --> FLATTEN["flatten (if enabled)"]
    FLATTEN --> COARSE["opt_expr, opt_clean, fsm, opt, wreduce, peepopt"]
    COARSE --> DSP["ice40_dsp (if -dsp)"]
    DSP --> MEM["memory_dff, memory_collect"]
    MEM --> BRAM["memory_bram -rules brams.txt"]
    BRAM --> SPRAM["ice40_spram (if -spram)"]
    SPRAM --> GATES["techmap -map arith_map.v"]
    GATES --> WRAP["ice40_wrapcarry"]
    WRAP --> OPT["ice40_opt"]
    OPT --> ABC["abc or abc9"]
    ABC --> FINAL["stat, write_json/blif"]

    subgraph "Specialized Passes"
        DSP
        WRAP
        OPT
    end
```

Sources: [techlibs/ice40/synth_ice40.cc:287-485]()

### 3.1 Specialized Passes

#### 3.1.1 ice40_wrapcarry

This pass identifies carry chains and wraps them into `$__ICE40_CARRY_WRAPPER` cells. This prevents logic optimization passes (like ABC) from breaking the carry chain structure, which must remain contiguous to utilize the hardware carry logic.

Sources: [techlibs/ice40/Makefile.inc:23-26](), [techlibs/ice40/ice40_opt.cc:92-155]()

#### 3.1.2 ice40_opt

The `ice40_opt` pass performs iCE40-specific peephole optimizations. It targets `SB_CARRY` and `SB_LUT4` cells, specifically looking for opportunities to simplify carry logic when inputs are constant or to merge logic back into LUTs after carry chains have been processed.

Key logic in `run_ice40_opts`:
- Constant folding of `SB_CARRY` inputs.
- Remapping `SB_LUT4` back to generic `$lut` cells if their inputs become constant, allowing further optimization by `opt_expr`.

Sources: [techlibs/ice40/ice40_opt.cc:36-202]()

### 3.2 ABC9 Timing Models

When using the `-abc9` flow, Yosys utilizes specialized timing models defined in `abc9_model.v`. These models provide ABC with accurate delay information for iCE40 primitives (LUTs, carry logic, flip-flops) across different device variants (HX, LP, U).

The `synth_ice40` pass sets specific weights for ABC9 based on the target device:
- **HX**: `synth_ice40.abc9.hx.W = "250"`
- **LP**: `synth_ice40.abc9.lp.W = "400"`
- **U**: `synth_ice40.abc9.u.W = "750"`

Sources: [techlibs/ice40/synth_ice40.cc:34-37](), [techlibs/ice40/abc9_model.v:1-50]()

## 4. Shift Register Mapping

While iCE40 does not have dedicated shift register primitives (like Xilinx SRL16), Yosys can manage shift register extraction. However, unlike the Xilinx flow which uses `xilinx_srl.cc` and `shregmap.cc` to map to `SRL16E`, iCE40 typically implements shift registers using standard flip-flops (`SB_DFF*`).

Sources: [passes/techmap/shregmap.cc:121-160](), [techlibs/xilinx/synth_xilinx.cc:89-91]()

## 5. Output Formats

The iCE40 synthesis flow can generate several output formats for downstream tools:

### 5.1 BLIF and JSON
- **BLIF**: Used by `Arachne-PNR` and `nextpnr-ice40`.
- **JSON**: The preferred format for `nextpnr-ice40`, preserving all cell attributes and parameters.

Sources: [techlibs/ice40/synth_ice40.cc:458-485]()

## 6. Example Usage

Basic usage of the iCE40 synthesis flow:

```bash
# Synthesize design for iCE40 HX (default)
yosys -p "synth_ice40 -top top -json hardware.json" top.v

# Synthesize for UltraPlus with DSP and SPRAM inference
yosys -p "synth_ice40 -device u -dsp -spram -top top -json hardware.json" top.v
```

Sources: [techlibs/ice40/synth_ice40.cc:42-46]()

---

# Page: Lattice ECP5

# Lattice ECP5

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [techlibs/fabulous/Makefile.inc](techlibs/fabulous/Makefile.inc)
- [techlibs/fabulous/arith_map.v](techlibs/fabulous/arith_map.v)
- [techlibs/fabulous/cells_map.v](techlibs/fabulous/cells_map.v)
- [techlibs/fabulous/ff_map.v](techlibs/fabulous/ff_map.v)
- [techlibs/fabulous/io_map.v](techlibs/fabulous/io_map.v)
- [techlibs/fabulous/latches_map.v](techlibs/fabulous/latches_map.v)
- [techlibs/fabulous/prims.v](techlibs/fabulous/prims.v)
- [techlibs/fabulous/ram_regfile.txt](techlibs/fabulous/ram_regfile.txt)
- [techlibs/fabulous/regfile_map.v](techlibs/fabulous/regfile_map.v)
- [techlibs/fabulous/synth_fabulous.cc](techlibs/fabulous/synth_fabulous.cc)
- [techlibs/fix_mod.py](techlibs/fix_mod.py)
- [techlibs/gowin/adc.v](techlibs/gowin/adc.v)
- [techlibs/gowin/cells_xtra.py](techlibs/gowin/cells_xtra.py)
- [techlibs/gowin/cells_xtra_gw1n.v](techlibs/gowin/cells_xtra_gw1n.v)
- [techlibs/gowin/cells_xtra_gw2a.v](techlibs/gowin/cells_xtra_gw2a.v)
- [techlibs/gowin/cells_xtra_gw5a.v](techlibs/gowin/cells_xtra_gw5a.v)
- [techlibs/lattice/cells_bb_ecp5.v](techlibs/lattice/cells_bb_ecp5.v)
- [techlibs/lattice/cells_bb_nexus.v](techlibs/lattice/cells_bb_nexus.v)
- [techlibs/lattice/cells_bb_xo2.v](techlibs/lattice/cells_bb_xo2.v)
- [techlibs/lattice/cells_bb_xo3.v](techlibs/lattice/cells_bb_xo3.v)
- [techlibs/lattice/cells_bb_xo3d.v](techlibs/lattice/cells_bb_xo3d.v)
- [techlibs/lattice/cells_sim_ecp5.v](techlibs/lattice/cells_sim_ecp5.v)
- [techlibs/lattice/cells_xtra.py](techlibs/lattice/cells_xtra.py)
- [techlibs/lattice/synth_lattice.cc](techlibs/lattice/synth_lattice.cc)
- [techlibs/microchip/synth_microchip.cc](techlibs/microchip/synth_microchip.cc)
- [tests/arch/fabulous/.gitignore](tests/arch/fabulous/.gitignore)
- [tests/arch/fabulous/carry.ys](tests/arch/fabulous/carry.ys)
- [tests/arch/fabulous/complexflop.ys](tests/arch/fabulous/complexflop.ys)
- [tests/arch/fabulous/counter.ys](tests/arch/fabulous/counter.ys)
- [tests/arch/fabulous/logic.ys](tests/arch/fabulous/logic.ys)

</details>



This page describes the synthesis flow for Lattice FPGAs, primarily focusing on the ECP5 family, while also covering support for MachXO2, MachXO3, and Nexus (CrossLink-NX/Certus-NX) architectures. These families share a common synthesis entry point via the `synth_lattice` command (which replaces the legacy `synth_ecp5` for multi-family support).

Sources: [techlibs/lattice/synth_lattice.cc:63-88]()

## Synthesis Flow Overview

The Lattice synthesis flow transforms RTL designs into technology-mapped netlists consisting of family-specific primitives like LUT4s, CCU2 carry chains, and PFUMX wide multiplexers.

### Architecture Support Mapping
The `synth_lattice` pass uses the `-family` option to determine the specific mapping rules and cell libraries:

| Family Value | Target Architecture | DSP Support |
|--------------|---------------------|-------------|
| `ecp5`       | ECP5 / ECP5-5G      | 18x18 Multipliers (`$__MUL18X18`) |
| `xo2`        | MachXO2             | Soft logic multipliers |
| `xo3`        | MachXO3L/LF         | Soft logic multipliers |
| `lifcl`      | CrossLink-NX (Nexus)| 36x36, 18x18, 9x9 Multipliers |
| `lfd2nx`     | Certus-NX (Nexus)   | 36x36, 18x18, 9x9 Multipliers |

Sources: [techlibs/lattice/synth_lattice.cc:46-55](), [techlibs/lattice/synth_lattice.cc:68-88]()

## Code-to-System Entity Map

The following diagram bridges the high-level synthesis stages to the specific C++ classes and script labels within `techlibs/lattice/synth_lattice.cc`.

```mermaid
graph LR
    subgraph "Yosys Kernel"
        RTLIL["RTLIL::Design"]
    end

    subgraph "synth_lattice.cc"
        Pass["SynthLatticePass (ScriptPass)"]
        Exec["execute() function"]
        Rules["DSPRule vector"]
    end

    subgraph "Synthesis Script Labels"
        L_begin["begin"]
        L_coarse["coarse"]
        L_map_ram["map_ram"]
        L_map_ffs["map_ffs"]
        L_map_luts["map_luts"]
    end

    Pass --> Exec
    Exec --> L_begin
    Exec --> L_coarse
    Exec --> L_map_ram
    Exec --> L_map_ffs
    Exec --> L_map_luts
    Exec -.-> Rules
    RTLIL --> Pass
```

Sources: [techlibs/lattice/synth_lattice.cc:29-204]()

## Detailed Synthesis Stages

The synthesis flow is implemented as a `ScriptPass`, executing a sequence of Yosys commands.

### 1. High-Level Optimization (`coarse`)
This stage processes high-level RTL constructs. It includes:
- **Resource Sharing**: Merging common operations.
- **DSP Inference**: Mapping multipliers to hardware blocks. For Nexus, this uses rules like `{36, 36, 22, 22, "$__NX_MUL36X36"}`.
- **FSM Optimization**: Extracting and re-encoding finite state machines.

Sources: [techlibs/lattice/synth_lattice.cc:46-52](), [techlibs/lattice/synth_lattice.cc:147-149]()

### 2. Memory Mapping (`map_ram`)
Lattice devices support both Distributed RAM (LUT-based) and Block RAM (EBR).
- **ECP5 BRAM**: Uses the `PDPW16KD` primitive, which is a pseudo-dual port 16K block.
- **Nexus BRAM**: Uses the `VBR` or `DP16K` primitives depending on the specific device.
- **Mapping Files**: Memory is mapped using `.txt` resource files and techmap files (e.g., `brams_map.v`).

Sources: [techlibs/lattice/cells_bb_ecp5.v:21-26](), [techlibs/lattice/synth_lattice.cc:118-122]()

### 3. Gate and Flip-Flop Mapping (`map_ffs`)
Logic is lowered to fine-grained gates and flip-flops:
- **DFF Legalization**: The `dfflegalize` pass is used to transform various FF types into those supported by the Lattice PFU (Programmable Functional Unit).
- **GSR Handling**: Global Set/Reset signals are handled via `GSR` and `SGSR` primitives.

Sources: [techlibs/lattice/cells_bb_ecp5.v:3-18](), [techlibs/lattice/synth_lattice.cc:115-117]()

### 4. Logic Synthesis (`map_luts`)
The final logic transformation uses ABC or ABC9:
- **ABC9**: Preferred for Lattice targets as it supports timing-driven synthesis using whitebox models.
- **Wide LUTs**: PFUMX and L6MUX21 cells are used to implement functions larger than 4 inputs. The `-nowidelut` option can disable this, forcing logic into LUT4s.

Sources: [techlibs/lattice/synth_lattice.cc:124-130](), [techlibs/lattice/synth_lattice.cc:137-139]()

## Cell Library Implementation

Lattice families use extensive simulation and blackbox models to define their primitives.

### Primitive Data Flow
This diagram illustrates how a generic `$add` cell is lowered to Lattice-specific hardware primitives.

```mermaid
flowchart TD
    RTL_ADD["$add (Generic RTL)"]
    
    subgraph "Techmap Layer"
        CCU2["CCU2C / CCU2 (Carry Chain)"]
    end
    
    subgraph "Physical Layer (PFU)"
        LUT4_A["LUT4 (Part A)"]
        LUT4_B["LUT4 (Part B)"]
        MUX["PFUMX (Wide Mux)"]
    end

    RTL_ADD --> CCU2
    CCU2 --> LUT4_A
    CCU2 --> LUT4_B
    LUT4_A --> MUX
    LUT4_B --> MUX
```

Sources: [techlibs/lattice/cells_bb_ecp5.v:21-26](), [techlibs/lattice/synth_lattice.cc:112-114]()

### Key Primitive Definitions
- **ECP5 Memory**: `PDPW16KD` defines a pseudo-dual port RAM with parameters for `DATA_WIDTH_W` and `DATA_WIDTH_R`.
- **Global Signals**: `PUR` (Power Up Reset) and `GSR` (Global Set/Reset) are used for device initialization.
- **Nexus DSP**: High-performance multipliers like `MULT18X18D` are inferred during the `coarse` stage.

Sources: [techlibs/lattice/cells_bb_ecp5.v:9-12](), [techlibs/lattice/cells_bb_ecp5.v:29-30](), [techlibs/lattice/synth_lattice.cc:53-55]()

## Command Options

| Option | Effect |
| :--- | :--- |
| `-family <arch>` | Selects between `ecp5`, `xo2`, `xo3`, `lifcl`, etc. |
| `-noccu2` | Disables the use of hard carry chains (`CCU2C`). |
| `-nowidelut` | Prevents the use of `PFUMX` to merge LUT4s. |
| `-abc9` | Enables the improved ABC9 synthesis flow (default). |
| `-iopad` | Automatically inserts `IB`, `OB`, and `BB` IO buffers. |

Sources: [techlibs/lattice/synth_lattice.cc:61-158]()

---

# Page: Other FPGA and ASIC Targets

# Other FPGA and ASIC Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [passes/techmap/extract_counter.cc](passes/techmap/extract_counter.cc)
- [passes/techmap/nlutmap.cc](passes/techmap/nlutmap.cc)
- [techlibs/achronix/synth_achronix.cc](techlibs/achronix/synth_achronix.cc)
- [techlibs/analogdevices/Makefile.inc](techlibs/analogdevices/Makefile.inc)
- [techlibs/analogdevices/abc9_model.v](techlibs/analogdevices/abc9_model.v)
- [techlibs/analogdevices/arith_map.v](techlibs/analogdevices/arith_map.v)
- [techlibs/analogdevices/brams.txt](techlibs/analogdevices/brams.txt)
- [techlibs/analogdevices/brams_defs.vh](techlibs/analogdevices/brams_defs.vh)
- [techlibs/analogdevices/brams_map.v](techlibs/analogdevices/brams_map.v)
- [techlibs/analogdevices/cells_map.v](techlibs/analogdevices/cells_map.v)
- [techlibs/analogdevices/cells_sim.v](techlibs/analogdevices/cells_sim.v)
- [techlibs/analogdevices/dsp_map.v](techlibs/analogdevices/dsp_map.v)
- [techlibs/analogdevices/ff_map.v](techlibs/analogdevices/ff_map.v)
- [techlibs/analogdevices/lut_map.v](techlibs/analogdevices/lut_map.v)
- [techlibs/analogdevices/lutrams.txt](techlibs/analogdevices/lutrams.txt)
- [techlibs/analogdevices/lutrams_map.v](techlibs/analogdevices/lutrams_map.v)
- [techlibs/analogdevices/synth_analogdevices.cc](techlibs/analogdevices/synth_analogdevices.cc)
- [techlibs/anlogic/synth_anlogic.cc](techlibs/anlogic/synth_anlogic.cc)
- [techlibs/coolrunner2/synth_coolrunner2.cc](techlibs/coolrunner2/synth_coolrunner2.cc)
- [techlibs/easic/synth_easic.cc](techlibs/easic/synth_easic.cc)
- [techlibs/fabulous/Makefile.inc](techlibs/fabulous/Makefile.inc)
- [techlibs/fabulous/arith_map.v](techlibs/fabulous/arith_map.v)
- [techlibs/fabulous/cells_map.v](techlibs/fabulous/cells_map.v)
- [techlibs/fabulous/ff_map.v](techlibs/fabulous/ff_map.v)
- [techlibs/fabulous/io_map.v](techlibs/fabulous/io_map.v)
- [techlibs/fabulous/latches_map.v](techlibs/fabulous/latches_map.v)
- [techlibs/fabulous/prims.v](techlibs/fabulous/prims.v)
- [techlibs/fabulous/ram_regfile.txt](techlibs/fabulous/ram_regfile.txt)
- [techlibs/fabulous/regfile_map.v](techlibs/fabulous/regfile_map.v)
- [techlibs/fabulous/synth_fabulous.cc](techlibs/fabulous/synth_fabulous.cc)
- [techlibs/gatemate/synth_gatemate.cc](techlibs/gatemate/synth_gatemate.cc)
- [techlibs/gowin/Makefile.inc](techlibs/gowin/Makefile.inc)
- [techlibs/gowin/arith_map.v](techlibs/gowin/arith_map.v)
- [techlibs/gowin/cells_latch.v](techlibs/gowin/cells_latch.v)
- [techlibs/gowin/cells_map.v](techlibs/gowin/cells_map.v)
- [techlibs/gowin/cells_sim.v](techlibs/gowin/cells_sim.v)
- [techlibs/gowin/synth_gowin.cc](techlibs/gowin/synth_gowin.cc)
- [techlibs/greenpak4/Makefile.inc](techlibs/greenpak4/Makefile.inc)
- [techlibs/greenpak4/cells_blackbox.v](techlibs/greenpak4/cells_blackbox.v)
- [techlibs/greenpak4/cells_map.v](techlibs/greenpak4/cells_map.v)
- [techlibs/greenpak4/cells_sim.v](techlibs/greenpak4/cells_sim.v)
- [techlibs/greenpak4/cells_sim_ams.v](techlibs/greenpak4/cells_sim_ams.v)
- [techlibs/greenpak4/cells_sim_digital.v](techlibs/greenpak4/cells_sim_digital.v)
- [techlibs/greenpak4/cells_sim_wip.v](techlibs/greenpak4/cells_sim_wip.v)
- [techlibs/greenpak4/gp_dff.lib](techlibs/greenpak4/gp_dff.lib)
- [techlibs/greenpak4/synth_greenpak4.cc](techlibs/greenpak4/synth_greenpak4.cc)
- [techlibs/intel/synth_intel.cc](techlibs/intel/synth_intel.cc)
- [techlibs/intel_alm/Makefile.inc](techlibs/intel_alm/Makefile.inc)
- [techlibs/intel_alm/common/bram_m10k.txt](techlibs/intel_alm/common/bram_m10k.txt)
- [techlibs/intel_alm/common/bram_m10k_map.v](techlibs/intel_alm/common/bram_m10k_map.v)
- [techlibs/intel_alm/common/lutram_mlab.txt](techlibs/intel_alm/common/lutram_mlab.txt)
- [techlibs/intel_alm/common/megafunction_bb.v](techlibs/intel_alm/common/megafunction_bb.v)
- [techlibs/intel_alm/common/mem_sim.v](techlibs/intel_alm/common/mem_sim.v)
- [techlibs/intel_alm/cyclonev/cells_sim.v](techlibs/intel_alm/cyclonev/cells_sim.v)
- [techlibs/intel_alm/synth_intel_alm.cc](techlibs/intel_alm/synth_intel_alm.cc)
- [techlibs/lattice/synth_lattice.cc](techlibs/lattice/synth_lattice.cc)
- [techlibs/microchip/synth_microchip.cc](techlibs/microchip/synth_microchip.cc)
- [techlibs/nanoxplore/Makefile.inc](techlibs/nanoxplore/Makefile.inc)
- [techlibs/nanoxplore/arith_map.v](techlibs/nanoxplore/arith_map.v)
- [techlibs/nanoxplore/brams.txt](techlibs/nanoxplore/brams.txt)
- [techlibs/nanoxplore/brams_init.vh](techlibs/nanoxplore/brams_init.vh)
- [techlibs/nanoxplore/brams_map.v](techlibs/nanoxplore/brams_map.v)
- [techlibs/nanoxplore/cells_map.v](techlibs/nanoxplore/cells_map.v)
- [techlibs/nanoxplore/cells_sim.v](techlibs/nanoxplore/cells_sim.v)
- [techlibs/nanoxplore/cells_sim_u.v](techlibs/nanoxplore/cells_sim_u.v)
- [techlibs/nanoxplore/latches_map.v](techlibs/nanoxplore/latches_map.v)
- [techlibs/nanoxplore/nx_carry.cc](techlibs/nanoxplore/nx_carry.cc)
- [techlibs/nanoxplore/rf_init.vh](techlibs/nanoxplore/rf_init.vh)
- [techlibs/nanoxplore/rf_rams_l.txt](techlibs/nanoxplore/rf_rams_l.txt)
- [techlibs/nanoxplore/rf_rams_m.txt](techlibs/nanoxplore/rf_rams_m.txt)
- [techlibs/nanoxplore/rf_rams_map_l.v](techlibs/nanoxplore/rf_rams_map_l.v)
- [techlibs/nanoxplore/rf_rams_map_m.v](techlibs/nanoxplore/rf_rams_map_m.v)
- [techlibs/nanoxplore/rf_rams_map_u.v](techlibs/nanoxplore/rf_rams_map_u.v)
- [techlibs/nanoxplore/rf_rams_u.txt](techlibs/nanoxplore/rf_rams_u.txt)
- [techlibs/nanoxplore/synth_nanoxplore.cc](techlibs/nanoxplore/synth_nanoxplore.cc)
- [techlibs/quicklogic/Makefile.inc](techlibs/quicklogic/Makefile.inc)
- [techlibs/quicklogic/ql_ioff.cc](techlibs/quicklogic/ql_ioff.cc)
- [techlibs/quicklogic/qlf_k6n10f/.gitignore](techlibs/quicklogic/qlf_k6n10f/.gitignore)
- [techlibs/quicklogic/qlf_k6n10f/arith_map.v](techlibs/quicklogic/qlf_k6n10f/arith_map.v)
- [techlibs/quicklogic/qlf_k6n10f/brams_map.v](techlibs/quicklogic/qlf_k6n10f/brams_map.v)
- [techlibs/quicklogic/qlf_k6n10f/brams_sim.v](techlibs/quicklogic/qlf_k6n10f/brams_sim.v)
- [techlibs/quicklogic/qlf_k6n10f/cells_sim.v](techlibs/quicklogic/qlf_k6n10f/cells_sim.v)
- [techlibs/quicklogic/qlf_k6n10f/ffs_map.v](techlibs/quicklogic/qlf_k6n10f/ffs_map.v)
- [techlibs/quicklogic/synth_quicklogic.cc](techlibs/quicklogic/synth_quicklogic.cc)
- [techlibs/sf2/synth_sf2.cc](techlibs/sf2/synth_sf2.cc)
- [tests/arch/analogdevices/mul.ys](tests/arch/analogdevices/mul.ys)
- [tests/arch/fabulous/.gitignore](tests/arch/fabulous/.gitignore)
- [tests/arch/fabulous/carry.ys](tests/arch/fabulous/carry.ys)
- [tests/arch/fabulous/complexflop.ys](tests/arch/fabulous/complexflop.ys)
- [tests/arch/fabulous/counter.ys](tests/arch/fabulous/counter.ys)
- [tests/arch/fabulous/logic.ys](tests/arch/fabulous/logic.ys)
- [tests/arch/gatemate/add_sub.ys](tests/arch/gatemate/add_sub.ys)
- [tests/arch/gatemate/adffs.ys](tests/arch/gatemate/adffs.ys)
- [tests/arch/gatemate/counter.ys](tests/arch/gatemate/counter.ys)
- [tests/arch/gatemate/fsm.ys](tests/arch/gatemate/fsm.ys)
- [tests/arch/gatemate/latches.ys](tests/arch/gatemate/latches.ys)
- [tests/arch/gatemate/logic.ys](tests/arch/gatemate/logic.ys)
- [tests/arch/gatemate/luttrees.ys](tests/arch/gatemate/luttrees.ys)
- [tests/arch/gatemate/mul.ys](tests/arch/gatemate/mul.ys)
- [tests/arch/gatemate/mux.ys](tests/arch/gatemate/mux.ys)
- [tests/arch/gatemate/tribuf.ys](tests/arch/gatemate/tribuf.ys)
- [tests/arch/gowin/compare.v](tests/arch/gowin/compare.v)
- [tests/arch/gowin/compare.ys](tests/arch/gowin/compare.ys)
- [tests/arch/gowin/fsm.ys](tests/arch/gowin/fsm.ys)
- [tests/arch/gowin/init-error.ys](tests/arch/gowin/init-error.ys)
- [tests/arch/gowin/init.v](tests/arch/gowin/init.v)
- [tests/arch/gowin/init.ys](tests/arch/gowin/init.ys)
- [tests/arch/gowin/latches.ys](tests/arch/gowin/latches.ys)
- [tests/arch/gowin/tribuf.ys](tests/arch/gowin/tribuf.ys)
- [tests/arch/intel_alm/blockram.ys](tests/arch/intel_alm/blockram.ys)
- [tests/arch/intel_alm/mul.ys](tests/arch/intel_alm/mul.ys)
- [tests/arch/nanoxplore/add_sub.ys](tests/arch/nanoxplore/add_sub.ys)
- [tests/arch/nanoxplore/lutram.ys](tests/arch/nanoxplore/lutram.ys)
- [tests/arch/nanoxplore/meminit.v](tests/arch/nanoxplore/meminit.v)
- [tests/arch/nanoxplore/meminit.ys](tests/arch/nanoxplore/meminit.ys)
- [tests/arch/quicklogic/qlf_k6n10f/ioff.ys](tests/arch/quicklogic/qlf_k6n10f/ioff.ys)

</details>



Yosys provides specialized synthesis flows for a wide variety of FPGA architectures and ASIC-like targets beyond the primary Xilinx and Lattice flows. These flows are typically implemented as `ScriptPass` objects, which orchestrate a sequence of generic and architecture-specific passes to transform RTL into technology-mapped netlists.

## Gowin FPGAs

The Gowin synthesis flow targets the LittleBee and Arora families. It supports DSP multiplier inference, BRAM/LUTRAM mapping, and utilizes ABC9 for timing-driven logic optimization.

### Implementation and Data Flow
The flow is managed by the `synth_gowin` pass [techlibs/gowin/synth_gowin.cc:28-30](). It handles different families such as `gw1n`, `gw2a`, and `gw5a` [techlibs/gowin/synth_gowin.cc:107-110]().

**Key Components:**
*   **DSP Inference:** Uses `DSPRule` structures to match multipliers to `$__MUL9X9`, `$__MUL18X18`, and `$__MUL36X36` primitives [techlibs/gowin/synth_gowin.cc:32-45]().
*   **LUT Mapping:** Maps logic to `LUT1` through `LUT4`. Larger LUTs are constructed using `MUX2_LUT5` through `MUX2_LUT8` primitives [techlibs/gowin/cells_map.v:125-177]().
*   **Arithmetic:** Uses `arith_map.v` to map carry chains to Gowin ALU primitives [techlibs/gowin/synth_gowin.cc:228]().

**Sources:** [techlibs/gowin/synth_gowin.cc:1-121](), [techlibs/gowin/cells_map.v:1-178](), [techlibs/gowin/cells_sim.v:1-181]().

## Intel/Altera (ALM and Discrete)

Yosys supports two distinct flows for Intel (formerly Altera) FPGAs: a discrete cell flow for older families (MAX10, Cyclone IV) and an ALM-based flow for modern architectures (Cyclone V).

### Discrete Flow (`synth_intel`)
Targets MAX10 (default), Cyclone IV GX, Cyclone IV E, and Cyclone 10 LP [techlibs/intel/synth_intel.cc:40-45](). It utilizes M9K block RAMs and `altpll` primitives [techlibs/intel/synth_intel.cc:194-195]().

### ALM Flow (`synth_intel_alm`)
Targets Adaptive Logic Module (ALM) architectures like Cyclone V [techlibs/intel_alm/synth_intel_alm.cc:29-30]().
*   **Technology Mapping:** Maps logic to 6-input ALMs using `alm_sim.v` [techlibs/intel_alm/synth_intel_alm.cc:173]().
*   **Resource Sharing:** Uses `techmap -map +/cmp2lut.v -D LUT_WIDTH=6` to optimize comparators into LUT logic [techlibs/intel_alm/synth_intel_alm.cc:203]().
*   **DSP Mapping:** Maps multipliers to `MISTRAL_MUL` cells via `mul2dsp.v` with specific width constraints [techlibs/intel_alm/synth_intel_alm.cc:209-212]().

**Sources:** [techlibs/intel/synth_intel.cc:29-215](), [techlibs/intel_alm/synth_intel_alm.cc:29-213]().

## NanoXplore FPGAs

The NanoXplore flow targets radiation-hardened FPGAs including the NG-Medium, NG-Large, and NG-Ultra families [techlibs/nanoxplore/synth_nanoxplore.cc:49-55]().

### Specialized Passes
*   **Carry Mapping:** The `nx_carry` pass (implemented in `techlibs/nanoxplore/nx_carry.cc`) handles the mapping of adders to `CY` (Carry) cells.
*   **FF Legalization:** The flow supports specific flip-flop constraints, such as minimum utilization thresholds for Clock Enable (`-min_ce_use`) and Synchronous Reset (`-min_srst_use`) [techlibs/nanoxplore/synth_nanoxplore.cc:78-84]().

**Sources:** [techlibs/nanoxplore/synth_nanoxplore.cc:29-227]().

## GreenPAK4 FPGAs

The `synth_greenpak4` flow targets Silego/Renesas GreenPAK4 mixed-signal FPGAs [techlibs/greenpak4/synth_greenpak4.cc:28-30]().

### Flow Architecture
1.  **Counter Extraction:** Uses `extract_counter` to identify 14-bit and 8-bit counters for mapping to `GP_DCMP` and `GP_DAC` primitives [techlibs/greenpak4/synth_greenpak4.cc:159]().
2.  **LUT Mapping:** Uses the `nlutmap` pass to map logic to the highly constrained LUT resources (e.g., specific counts of 2-bit, 3-bit, and 4-bit LUTs depending on the part) [techlibs/greenpak4/synth_greenpak4.cc:173-175]().
3.  **IO Mapping:** Uses `iopadmap` to instantiate `GP_IBUF`, `GP_OBUF`, and `GP_IOBUF` [techlibs/greenpak4/synth_greenpak4.cc:187]().

**Sources:** [techlibs/greenpak4/synth_greenpak4.cc:28-209](), [techlibs/greenpak4/cells_sim_digital.v:8-113]().

## Analog Devices (ADI) Targets

The `synth_analogdevices` flow is designed for ADI technology processes, primarily affecting BRAM and DSP mapping [techlibs/analogdevices/synth_analogdevices.cc:29-31]().

### Technology Variations
*   **t40lp:** Uses `RBRAM` primitives [techlibs/analogdevices/synth_analogdevices.cc:55]().
*   **t16ffc:** Uses `RBRAM2` primitives [techlibs/analogdevices/synth_analogdevices.cc:56]().

The flow integrates `abc9` with a custom weight (`W=300`) to influence how ABC maps 6-input gates to LUT6 primitives [techlibs/analogdevices/synth_analogdevices.cc:35-37]().

**Sources:** [techlibs/analogdevices/synth_analogdevices.cc:29-223](), [techlibs/analogdevices/cells_sim.v:72-180]().

## Code Entity Maps

### Synthesis Pass to Technology Mapping
The following diagram bridges the high-level synthesis commands to the underlying technology library files and mapping scripts.

**Diagram: Synthesis Flow Entity Mapping**
```mermaid
graph TD
    subgraph "Yosys Commands"
        GOWIN["synth_gowin"]
        INTEL["synth_intel"]
        ALM["synth_intel_alm"]
        GP4["synth_greenpak4"]
    end

    subgraph "Code Entities (techlibs/)"
        GOWIN_CC["gowin/synth_gowin.cc"]
        INTEL_CC["intel/synth_intel.cc"]
        ALM_CC["intel_alm/synth_intel_alm.cc"]
        GP4_CC["greenpak4/synth_greenpak4.cc"]
    end

    subgraph "Mapping Primitives"
        GOWIN_MAP["gowin/cells_map.v"]
        INTEL_BB["intel/common/m9k_bb.v"]
        ALM_SIM["intel_alm/common/alm_sim.v"]
        GP4_LIB["greenpak4/gp_dff.lib"]
    end

    GOWIN --> GOWIN_CC
    INTEL --> INTEL_CC
    ALM --> ALM_CC
    GP4 --> GP4_CC

    GOWIN_CC --> GOWIN_MAP
    INTEL_CC --> INTEL_BB
    ALM_CC --> ALM_SIM
    GP4_CC --> GP4_LIB
```
**Sources:** [techlibs/gowin/synth_gowin.cc:28](), [techlibs/intel/synth_intel.cc:29](), [techlibs/intel_alm/synth_intel_alm.cc:29](), [techlibs/greenpak4/synth_greenpak4.cc:28]().

### Counter and Logic Extraction
Target-specific flows often use the `extract_counter` and `nlutmap` passes to handle hardware-specific constraints.

**Diagram: Counter and LUT Mapping Data Flow**
```mermaid
graph LR
    subgraph "RTLIL Input"
        ADDER["$alu / $add"]
        LOGIC["$logic_and / $logic_or"]
    end

    subgraph "Processing Passes"
        EXT_CNT["extract_counter.cc"]
        NLUT["nlutmap.cc"]
    end

    subgraph "Target Primitives"
        GP_CNT["GP_COUNT14 (GreenPAK4)"]
        GOWIN_ALU["ALU (Gowin)"]
    end

    ADDER --> EXT_CNT
    EXT_CNT --> GP_CNT
    EXT_CNT --> GOWIN_ALU
    LOGIC --> NLUT
```
**Sources:** [passes/techmap/extract_counter.cc:90-120](), [techlibs/greenpak4/synth_greenpak4.cc:159](), [techlibs/gowin/synth_gowin.cc:228]().

## Other Supported Targets

| Target | Command | Key Features |
| :--- | :--- | :--- |
| **Anlogic** | `synth_anlogic` | Supports EG4 family, BRAM mapping. |
| **CoolRunner2** | `synth_coolrunner2` | Targets CPLDs, uses `xc2_dmux` for logic decomposition. |
| **Efinix** | `synth_efinix` | Supports Trion and Titanium FPGAs. |
| **QuickLogic** | `synth_quicklogic` | Supports PP3 and EOS S3; includes `ql_ioff` for I/O FF mapping. |
| **GateMate** | `synth_gatemate` | Targets Cologne Chip GateMate FPGAs; uses `CC_LUT4` primitives. |
| **Microchip** | `synth_microchip` | Supports PolarFire and RTG4 families. |
| **FaBulous** | `synth_fabulous` | Open-source FPGA fabric; maps to `LUT4` and custom fabric primitives. |

**Sources:** [techlibs/quicklogic/synth_quicklogic.cc:1-50](), [techlibs/coolrunner2/synth_coolrunner2.cc:1-50](), [techlibs/gatemate/synth_gatemate.cc:1-50](), [techlibs/fabulous/synth_fabulous.cc:1-50]().

---

# Page: Backend Systems

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/btor/btor.cc](backends/btor/btor.cc)
- [backends/btor/test_cells.sh](backends/btor/test_cells.sh)
- [backends/cxxrtl/cxxrtl_backend.cc](backends/cxxrtl/cxxrtl_backend.cc)
- [backends/cxxrtl/runtime/README.txt](backends/cxxrtl/runtime/README.txt)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.cc](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.cc)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.h](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h)
- [backends/smt2/Makefile.inc](backends/smt2/Makefile.inc)
- [backends/smt2/smt2.cc](backends/smt2/smt2.cc)
- [backends/smt2/smtbmc.py](backends/smt2/smtbmc.py)
- [backends/smt2/smtbmc_incremental.py](backends/smt2/smtbmc_incremental.py)
- [backends/smt2/smtio.py](backends/smt2/smtio.py)
- [backends/smt2/witness.py](backends/smt2/witness.py)
- [backends/smt2/ywio.py](backends/smt2/ywio.py)
- [backends/smv/smv.cc](backends/smv/smv.cc)
- [backends/smv/test_cells.sh](backends/smv/test_cells.sh)
- [examples/smtbmc/.gitignore](examples/smtbmc/.gitignore)
- [examples/smtbmc/Makefile](examples/smtbmc/Makefile)
- [examples/smtbmc/demo1.v](examples/smtbmc/demo1.v)
- [examples/smtbmc/demo2.v](examples/smtbmc/demo2.v)
- [examples/smtbmc/demo6.v](examples/smtbmc/demo6.v)
- [examples/smtbmc/demo7.v](examples/smtbmc/demo7.v)
- [examples/smtbmc/demo8.v](examples/smtbmc/demo8.v)
- [kernel/fmt.cc](kernel/fmt.cc)
- [kernel/fmt.h](kernel/fmt.h)
- [kernel/json.cc](kernel/json.cc)
- [kernel/json.h](kernel/json.h)
- [tests/cxxrtl/.gitignore](tests/cxxrtl/.gitignore)
- [tests/cxxrtl/test_value.cc](tests/cxxrtl/test_value.cc)
- [tests/cxxrtl/test_value_fuzz.cc](tests/cxxrtl/test_value_fuzz.cc)
- [tests/fmt/always_comb.v](tests/fmt/always_comb.v)
- [tests/fmt/always_comb_tb.cc](tests/fmt/always_comb_tb.cc)
- [tests/fmt/always_comb_tb.v](tests/fmt/always_comb_tb.v)
- [tests/fmt/always_full.v](tests/fmt/always_full.v)
- [tests/fmt/always_full_tb.cc](tests/fmt/always_full_tb.cc)
- [tests/fmt/always_full_tb.v](tests/fmt/always_full_tb.v)
- [tests/fmt/display_lm.v](tests/fmt/display_lm.v)
- [tests/fmt/display_lm_tb.cc](tests/fmt/display_lm_tb.cc)

</details>



The backend systems in Yosys are responsible for converting synthesized RTLIL (Register Transfer Level Intermediate Language) designs into various output formats for simulation, formal verification, and other applications. This page documents the main backend systems in Yosys, their architectures, and how they're used in different workflows.

For information about the synthesis process that creates the RTLIL representation, see [Core Framework](#2).

## Overview of Backend Systems

Yosys provides several specialized backend systems that translate the internal RTLIL representation into different formats:

1.  **Simulation Backends**: Generate code that can be used to simulate circuit behavior.
    *   **CXXRTL**: Generates C++ code for high-performance simulation.
    *   **Internal Simulation**: Built-in simulation capabilities via the `sim` pass.
2.  **Formal Verification Backends**: Create formats suitable for formal methods.
    *   **SMT2**: Creates SMT-LIB2 format constraints for SMT solvers.
    *   **BTOR**: Outputs BTOR2 format for solvers like Boolector.
3.  **Other Backends**: Support for Verilog, EDIF, BLIF, JSON, FIRRTL, and visualization.

Each backend is designed to optimize for specific use cases while preserving the semantics of the original design.

### Backend Architecture Overview

Title: Backend Data Flow
```mermaid
flowchart TD
    RTLIL["RTLIL::Design"] --> Backends["Backend Passes"]

    subgraph Backends["Backend Systems"]
        CXXRTL["backends/cxxrtl/cxxrtl_backend.cc"]
        SMT2["backends/smt2/smt2.cc"]
        BTOR["backends/btor/btor.cc"]
        SMV["backends/smv/smv.cc"]
    end
    
    CXXRTL --> CPP["C++ Code + cxxrtl.h"]
    SMT2 --> SMTFormat["SMT-LIB2 Format"]
    BTOR --> BTORFormat["BTOR2 Format"]
    SMV --> SMVFormat["NuSMV Format"]
    
    CPP --> Execution["High-speed Simulation"]
    SMTFormat --> SMTBMC["smtbmc.py Orchestrator"]
    BTORFormat --> FormalTools["BTOR Model Checkers"]
    
```
Sources: [backends/cxxrtl/cxxrtl_backend.cc:20-30](), [backends/smt2/smt2.cc:20-30](), [backends/btor/btor.cc:25-35](), [backends/smv/smv.cc:20-25]()

## C++ Simulation (CXXRTL)

The CXXRTL backend generates C++ simulation models that are significantly faster than traditional interpreted Verilog simulators. It achieves this by compiling the design logic into native C++ code using a sophisticated scheduling algorithm.

For details, see [C++ Simulation](#7.1).

### Scheduling and Execution Model
CXXRTL utilizes a `Scheduler` to perform a topological sort on the design graph, minimizing feedback arcs to ensure efficient convergence during the `eval()` phase [backends/cxxrtl/cxxrtl_backend.cc:45-46](). The generated code uses a runtime library defined in `cxxrtl.h`, which provides arbitrary-width arithmetic via the `value<>` template [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:112-113]().

Title: CXXRTL Backend Logic
```mermaid
flowchart LR
    RTLIL["RTLIL::Module"] --> Scheduler["Scheduler&lt;T&gt;::schedule()"]
    Scheduler --> Feedback["Minimize Feedback Arcs"]
    Feedback --> CodeGen["backends/cxxrtl/cxxrtl_backend.cc"]
    CodeGen --> Value["cxxrtl::value&lt;Bits&gt;"]
    Value --> Simulation["Compiled Binary"]
```
Sources: [backends/cxxrtl/cxxrtl_backend.cc:148-149](), [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:112-115]()

## Formal Verification

Yosys provides powerful formal verification capabilities primarily through SMT-based solvers. The `write_smt2` and `write_btor` backends export the design's transition relation and properties into logical formats.

For details, see [Formal Verification](#7.2).

### SMT2 and BTOR2 Workflows
*   **SMT2**: The `Smt2Worker` class translates RTLIL modules into SMT-LIB2 S-expressions, supporting bit-vector (`-stbv`) and data-type (`-stdt`) modes [backends/smt2/smt2.cc:33-38]().
*   **BTOR2**: The `BtorWorker` implements the BTOR2 standard, which is optimized for word-level model checking [backends/btor/btor.cc:39-43]().
*   **Orchestration**: The `smtbmc.py` script acts as a front-end for solvers (Z3, Yices2, CVC5), handling Bounded Model Checking (BMC) and Temporal Induction [backends/smt2/smtbmc.py:65-85]().

Title: Formal Verification Orchestration
```mermaid
flowchart TD
    SMT2["Smt2Worker (smt2.cc)"] --> SMT_File["Design.smt2"]
    SMT_File --> SMTBMC["smtbmc.py"]
    SMTBMC --> SMTIO["smtio.py (Solver Interface)"]
    SMTIO --> Solvers["Z3 / Yices2 / CVC5"]
    
    BTOR["BtorWorker (btor.cc)"] --> BTOR_File["Design.btor2"]
    BTOR_File --> BtorMC["btormc / Ponse"]
```
Sources: [backends/smt2/smt2.cc:33-40](), [backends/smt2/smtbmc.py:22-24](), [backends/smt2/smtio.py:129-130](), [backends/btor/btor.cc:39-45]()

## Simulation (sim pass)

The internal simulation system (the `sim` pass) allows for functional verification directly within Yosys. It is often used for "golden model" comparisons or verifying formal witnesses.

For details, see [Simulation](#7.3).

### Internal Execution Model
The internal simulator operates on a three-phase execution model, implemented via the `SimWorker` and `SimInstance` hierarchy. It supports co-simulation with FST traces and playback of formal witnesses [backends/smt2/witness.py:32-37]().

## Other Backends

Yosys supports a wide variety of additional output formats for interoperability with other EDA tools.

For details, see [Other Backends](#7.4).

| Backend | File / Class | Description |
| :--- | :--- | :--- |
| **Verilog** | `backends/verilog/` | Standard RTL output for synthesis or simulation. |
| **SMV** | `backends/smv/smv.cc` | NuSMV format for symbolic model checking [backends/smv/smv.cc:30-31](). |
| **JSON** | `kernel/json.cc` | Structural representation of the design for web tools. |
| **Visualization** | `passes/cmds/show.cc` | Generates Graphviz DOT files for visual debugging. |

### Formatting Subsystem
Backends that generate text often utilize the `Fmt` class in `kernel/fmt.h`. This class handles the parsing and rendering of Verilog-style format strings (e.g., `$display`) into backend-specific representations like CXXRTL's diagnostic packets [kernel/fmt.h:94-96](), [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h:57-61]().

Sources: [kernel/fmt.h:94-106](), [backends/smv/smv.cc:30-35](), [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h:124-132]()

---

# Page: C++ Simulation

# C++ Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/cxxrtl/cxxrtl_backend.cc](backends/cxxrtl/cxxrtl_backend.cc)
- [backends/cxxrtl/runtime/README.txt](backends/cxxrtl/runtime/README.txt)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.cc](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.cc)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.h](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h)
- [kernel/fmt.cc](kernel/fmt.cc)
- [kernel/fmt.h](kernel/fmt.h)
- [tests/cxxrtl/.gitignore](tests/cxxrtl/.gitignore)
- [tests/cxxrtl/test_value.cc](tests/cxxrtl/test_value.cc)
- [tests/cxxrtl/test_value_fuzz.cc](tests/cxxrtl/test_value_fuzz.cc)
- [tests/fmt/always_comb.v](tests/fmt/always_comb.v)
- [tests/fmt/always_comb_tb.cc](tests/fmt/always_comb_tb.cc)
- [tests/fmt/always_comb_tb.v](tests/fmt/always_comb_tb.v)
- [tests/fmt/always_full.v](tests/fmt/always_full.v)
- [tests/fmt/always_full_tb.cc](tests/fmt/always_full_tb.cc)
- [tests/fmt/always_full_tb.v](tests/fmt/always_full_tb.v)
- [tests/fmt/display_lm.v](tests/fmt/display_lm.v)
- [tests/fmt/display_lm_tb.cc](tests/fmt/display_lm_tb.cc)

</details>



This document describes the CXXRTL (C++ Run-Time Library) backend in Yosys, which provides functionality for generating C++ simulation models from RTL designs. For information about built-in simulation capabilities, see [Simulation](#7.3).

## 1. Overview

CXXRTL is a Yosys backend that enables efficient C++ simulation of digital designs. It generates C++ code that implements the behavior of a design and can be integrated into existing C++ projects or compiled into standalone simulators. The generated code is human-readable, designed for high simulation performance, and provides comprehensive debugging capabilities.

Key features:
- Compiled simulation for high performance.
- Seamless integration with C++ projects.
- Support for combinational and sequential logic.
- Blackbox support for interfacing with external models.
- Debugging facilities with traceable signals and VCD output.
- A C API for interfacing with other languages like Python.

Sources: [backends/cxxrtl/cxxrtl_backend.cc:1-50](), [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:1-30]()

## 2. Architecture

CXXRTL consists of two main components: the backend that generates C++ code and the runtime library that provides infrastructure for simulation.

### 2.1 Overall Architecture

```mermaid
flowchart TB
    subgraph "Yosys"
        rtlil["RTLIL Representation"]
        backend["CXXRTL Backend"]
    end
    
    subgraph "Generated Artifacts"
        cxxcode["Generated C++ Code"]
        sim["Compiled Simulator"]
    end
    
    subgraph "Runtime"
        runtime["CXXRTL Runtime Library"]
        capi["C API (cxxrtl_capi.h)"]
        vcd["VCD Writer (cxxrtl_vcd.h)"]
    end
    
    rtlil --> backend
    backend --> cxxcode
    cxxcode --> sim
    runtime --> sim
    capi --> sim
    vcd --> sim
    
    input["User Design\n(Verilog/VHDL)"] --> rtlil
    cppcode["User C++ Code\n(Testbench)"] --> sim
    sim --> results["Simulation Results"]
```

Sources: [backends/cxxrtl/cxxrtl_backend.cc:30-50](), [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:19-25](), [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h:22-26]()

### 2.2 Execution Model: Eval/Commit

CXXRTL uses a two-phase execution model to handle sequential logic and combinational feedback loops. This is implemented via the `eval()` and `commit()` methods in the generated `module` classes.

- **`eval()`**: Computes the next state of the design based on current inputs and state. It propagates changes through combinational logic until convergence. [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:878-883]()
- **`commit()`**: Updates the "current" state of all wires and registers with their "next" values. [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:885-888]()
- **`step()`**: A convenience method that executes a full simulation cycle (evaluation followed by commitment). [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:890-898]()

```mermaid
sequenceDiagram
    participant TB as Testbench
    participant M as Generated Module
    participant W as Wires/Registers
    
    TB->>W: Update Inputs
    TB->>M: eval()
    M->>W: Compute next values
    M-->>TB: Convergence status
    TB->>M: commit()
    M->>W: curr = next
    M-->>TB: State change status
```

Sources: [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:860-900](), [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h:72-87]()

## 3. Core Data Structures

### 3.1 Value Representation

CXXRTL represents arbitrary-width values using the `cxxrtl::value<Bits>` template class.

- **Chunks**: Values are stored as arrays of `chunk_t` (typically `uint32_t`). [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:87-97]()
- **Operations**: The class provides specialized template functions for arithmetic (`add`, `sub`, `mul`), bitwise logic, and shifts (`shl`, `shr`, `sshr`). [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:234-450]()
- **Efficiency**: Most operations are marked `CXXRTL_ALWAYS_INLINE` to allow the C++ compiler to optimize across bit-level manipulations. [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:51-59]()

Sources: [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:112-640](), [tests/cxxrtl/test_value.cc:1-60]()

### 3.2 Debug Items and Introspection

The `debug_item` and `debug_items` structures provide a way to introspect the design at runtime.

- **`debug_item`**: Describes a single design object (wire, memory, or alias), including its type, width, and pointers to its underlying `curr` and `next` data. [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:925-960]()
- **`debug_items`**: A collection of `debug_item` objects, typically organized in a hash map (`std::map<std::string, std::vector<debug_item>>`). [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:974-985]()

Sources: [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:925-990](), [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc:24-32]()

## 4. Scheduling Pipeline

The backend implements a `Scheduler` to order the evaluation of cells and wires.

- **Feedback Arc Set**: The scheduler uses a heuristic to minimize feedback arcs. If no feedback arcs exist, `eval()` converges in a single pass. [backends/cxxrtl/cxxrtl_backend.cc:33-44]()
- **Topological Sort**: It constructs a graph where vertices are RTLIL objects and edges represent signal dependencies. [backends/cxxrtl/cxxrtl_backend.cc:148-175]()

```mermaid
flowchart TD
    A["Vertex (Cell/Wire)"] --> B["preds/succs sets"]
    B --> C["delta() = succs - preds"]
    C --> D["relink() to bins"]
    D --> E["schedule() heuristic"]
    E --> F["Ordered Evaluation Sequence"]
```

Sources: [backends/cxxrtl/cxxrtl_backend.cc:46-175]()

## 5. C API

The C API (`cxxrtl_capi.h`) allows designs to be driven by languages with C FFI support.

- **Handles**: `cxxrtl_handle` wraps the C++ module and its debug items. [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc:24-27]()
- **Object Access**: `cxxrtl_get_parts` retrieves pointers to the raw data chunks of a signal by name. [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc:75-81]()
- **Control**: Provides `cxxrtl_eval`, `cxxrtl_commit`, and `cxxrtl_step`. [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc:63-73]()

Sources: [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h:32-144](), [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc:34-88]()

## 6. VCD Output

The `vcd_writer` class enables standard waveform tracing.

- **Variable Registration**: Objects from `debug_items` are registered with the writer. [backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h:198-220]()
- **Streaming**: The writer tracks changes between calls to `sample()` and only emits changed values to the VCD buffer. [backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h:159-173]()
- **Outlines**: Supports "outline" objects—combinational signals that are only computed when requested for tracing to save performance. [backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h:137-140]()

Sources: [backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h:26-225]()

## 7. Replay Subsystem

The replay subsystem (`cxxrtl_replay.h`) allows recording and replaying simulation traces.

- **Design State**: Only records "design state" (inputs and registers/latches) to minimize log size. [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h:64-68]()
- **Spool and Player**: `spool` handles writing the log format, while `player` handles reading and restoring state. [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h:149-152]()
- **Diagnostics**: Records breakpoints, prints, and assertions to ensure they are reproduced during replay. [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h:124-146]()

Sources: [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h:38-117]()

## 8. Command Line Usage

The CXXRTL backend is invoked with the `write_cxxrtl` command:

```
write_cxxrtl [options] [filename]
```

Key options:
- `-split-intf`: Separates the C++ class definition into a header.
- `-namespace NAME`: Wraps the generated code in a specific namespace.
- `-debug`: Includes all internal wires in the `debug_items` map.
- `-O[0-3]`: Sets optimization levels, affecting wire localization and inlining.

Sources: [backends/cxxrtl/cxxrtl_backend.cc:716-740]()

---

# Page: Formal Verification

# Formal Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/btor/btor.cc](backends/btor/btor.cc)
- [backends/btor/test_cells.sh](backends/btor/test_cells.sh)
- [backends/smt2/Makefile.inc](backends/smt2/Makefile.inc)
- [backends/smt2/smt2.cc](backends/smt2/smt2.cc)
- [backends/smt2/smtbmc.py](backends/smt2/smtbmc.py)
- [backends/smt2/smtbmc_incremental.py](backends/smt2/smtbmc_incremental.py)
- [backends/smt2/smtio.py](backends/smt2/smtio.py)
- [backends/smt2/witness.py](backends/smt2/witness.py)
- [backends/smt2/ywio.py](backends/smt2/ywio.py)
- [backends/smv/smv.cc](backends/smv/smv.cc)
- [backends/smv/test_cells.sh](backends/smv/test_cells.sh)
- [docs/source/cmd/index_formal.rst](docs/source/cmd/index_formal.rst)
- [examples/smtbmc/.gitignore](examples/smtbmc/.gitignore)
- [examples/smtbmc/Makefile](examples/smtbmc/Makefile)
- [examples/smtbmc/demo1.v](examples/smtbmc/demo1.v)
- [examples/smtbmc/demo2.v](examples/smtbmc/demo2.v)
- [examples/smtbmc/demo6.v](examples/smtbmc/demo6.v)
- [examples/smtbmc/demo7.v](examples/smtbmc/demo7.v)
- [examples/smtbmc/demo8.v](examples/smtbmc/demo8.v)
- [kernel/json.cc](kernel/json.cc)
- [kernel/json.h](kernel/json.h)
- [libs/ezsat/.gitignore](libs/ezsat/.gitignore)
- [libs/ezsat/Makefile](libs/ezsat/Makefile)
- [libs/ezsat/README](libs/ezsat/README)
- [libs/ezsat/demo_bit.cc](libs/ezsat/demo_bit.cc)
- [libs/ezsat/demo_cmp.cc](libs/ezsat/demo_cmp.cc)
- [libs/ezsat/demo_vec.cc](libs/ezsat/demo_vec.cc)
- [libs/ezsat/ezcmdline.cc](libs/ezsat/ezcmdline.cc)
- [libs/ezsat/ezcmdline.h](libs/ezsat/ezcmdline.h)
- [libs/ezsat/ezminisat.cc](libs/ezsat/ezminisat.cc)
- [libs/ezsat/ezminisat.h](libs/ezsat/ezminisat.h)
- [libs/ezsat/ezsat.cc](libs/ezsat/ezsat.cc)
- [libs/ezsat/ezsat.h](libs/ezsat/ezsat.h)
- [libs/ezsat/puzzle3d.cc](libs/ezsat/puzzle3d.cc)
- [libs/ezsat/puzzle3d.scad](libs/ezsat/puzzle3d.scad)
- [libs/ezsat/testbench.cc](libs/ezsat/testbench.cc)
- [passes/cmds/check.cc](passes/cmds/check.cc)
- [passes/cmds/clean_zerowidth.cc](passes/cmds/clean_zerowidth.cc)
- [passes/cmds/delete.cc](passes/cmds/delete.cc)
- [passes/cmds/dft_tag.cc](passes/cmds/dft_tag.cc)
- [passes/cmds/future.cc](passes/cmds/future.cc)
- [passes/cmds/setundef.cc](passes/cmds/setundef.cc)
- [passes/cmds/splitnets.cc](passes/cmds/splitnets.cc)
- [passes/cmds/torder.cc](passes/cmds/torder.cc)
- [passes/cmds/xprop.cc](passes/cmds/xprop.cc)
- [passes/equiv/equiv.h](passes/equiv/equiv.h)
- [passes/equiv/equiv_induct.cc](passes/equiv/equiv_induct.cc)
- [passes/equiv/equiv_make.cc](passes/equiv/equiv_make.cc)
- [passes/equiv/equiv_simple.cc](passes/equiv/equiv_simple.cc)
- [passes/equiv/equiv_status.cc](passes/equiv/equiv_status.cc)
- [passes/opt/muxpack.cc](passes/opt/muxpack.cc)
- [passes/opt/opt_lut.cc](passes/opt/opt_lut.cc)
- [passes/sat/Makefile.inc](passes/sat/Makefile.inc)
- [passes/sat/example.v](passes/sat/example.v)
- [passes/sat/example.ys](passes/sat/example.ys)
- [passes/sat/fmcombine.cc](passes/sat/fmcombine.cc)
- [passes/sat/fminit.cc](passes/sat/fminit.cc)
- [passes/sat/qbfsat.cc](passes/sat/qbfsat.cc)
- [passes/sat/qbfsat.h](passes/sat/qbfsat.h)
- [passes/sat/synthprop.cc](passes/sat/synthprop.cc)
- [passes/techmap/flowmap.cc](passes/techmap/flowmap.cc)
- [tests/various/constant_drive_conflict.ys](tests/various/constant_drive_conflict.ys)
- [tests/various/equiv_assume.ys](tests/various/equiv_assume.ys)
- [tests/various/equiv_make_make_assert.ys](tests/various/equiv_make_make_assert.ys)
- [tests/various/equiv_opt_undef.ys](tests/various/equiv_opt_undef.ys)
- [tests/various/muxpack.v](tests/various/muxpack.v)
- [tests/various/muxpack.ys](tests/various/muxpack.ys)
- [tests/various/setundef_selection.ys](tests/various/setundef_selection.ys)
- [tests/various/setundef_selection_ff.il](tests/various/setundef_selection_ff.il)
- [tests/various/setundef_selection_undriven.v](tests/various/setundef_selection_undriven.v)

</details>



This page describes Yosys's formal verification capabilities, focusing on the SMT-based bounded model checking (BMC) framework, the BTOR2 backend, and the supporting SAT infrastructure. Formal verification in Yosys allows designers to mathematically prove the correctness of hardware designs against specified properties or find counterexamples when properties are violated.

## 1. Overview of Formal Verification in Yosys

Yosys provides a comprehensive formal verification framework centered around the SMT-based bounded model checking tool `yosys-smtbmc`. This tool enables designers to verify that their hardware designs satisfy specified properties within a bounded number of clock cycles, or to find counterexamples when properties are violated.

```mermaid
flowchart LR
    A["HDL Design"] --> B["Yosys Synthesis"]
    B --> C["RTLIL Representation"]
    C --> D["SMT2/BTOR2 Backend"]
    D --> E["SMT Solver<br>(Yices, Z3, Bitwuzla)"]
    E --> F["Verification Result<br>(SAT/UNSAT)"]
    F -->|"SAT (Property violated)"| G["Witness Generation"]
    F -->|"UNSAT (Property holds)"| H["Formal Proof"]

    subgraph Yosys["Yosys Formal Verification Flow"]
        B
        C
        D
    end

    subgraph External["External Tools"]
        E
    end

    subgraph Results["Verification Results"]
        F
        G
        H
    end
```

Sources: [backends/smt2/smtbmc.py:1-50]() | [backends/smt2/smt2.cc:33-120]() | [backends/btor/btor.cc:39-85]()

## 2. Architecture and Data Flow

The formal verification system translates RTLIL (Register Transfer Level Intermediate Language) into mathematical formats suitable for solvers.

```mermaid
classDiagram
    class Smt2Worker {
        +makebits()
        +write_module()
        +statebv : bool
        +statedt : bool
    }
    
    class BtorWorker {
        +export_cell()
        +get_bv_sid()
        +next_nid : int
    }
    
    class SmtIo {
        +setup()
        +write()
        +read()
        +solver : string
    }
    
    class SmtBmc {
        +main()
        +tempind : bool
        +bmc_step()
    }

    Smt2Worker --|> SmtIo : "Generates SMT-LIBv2"
    BtorWorker --|> SmtBmc : "Generates BTOR2"
    SmtIo --|> SmtBmc : "Communicates with Solver"
```

### 2.1 SMT2 Backend
The SMT2 backend ([backends/smt2/smt2.cc]()) translates modules into SMT-LIBv2 functions. It supports multiple modeling modes:
*   **State-as-Bitvector (`statebv`)**: Represents the entire module state as a single large bitvector [backends/smt2/smt2.cc:82-91]().
*   **State-as-Datatype (`statedt`)**: Uses SMT-LIB datatypes to represent hierarchical state [backends/smt2/smt2.cc:92-99]().
*   **Memory Modeling**: Uses SMT array theory or flattens memories into bitvectors [backends/smt2/smt2.cc:130-185]().

### 2.2 BTOR2 Backend
The BTOR2 backend ([backends/btor/btor.cc]()) generates word-level model checking files. Unlike SMT2, BTOR2 is specifically designed for hardware model checking and includes native support for registers (`next` state) and properties (`bad`, `constraint`) [backends/btor/btor.cc:207-240]().

Sources: [backends/smt2/smt2.cc:33-120]() | [backends/btor/btor.cc:39-100]() | [backends/smt2/smtio.py:129-184]()

## 3. yosys-smtbmc Orchestrator

The `yosys-smtbmc` script ([backends/smt2/smtbmc.py]()) is the primary engine for formal verification. It manages the unrolling of the design and interaction with the SMT solver via `SmtIo` ([backends/smt2/smtio.py]()).

### 3.1 Verification Engines
*   **Bounded Model Checking (BMC)**: The default mode. It checks if an assertion can be violated in exactly `n` steps [backends/smt2/smtbmc.py:71-75]().
*   **Temporal Induction**: Enabled with `-i`. It uses k-induction to prove properties hold for all time [backends/smt2/smtbmc.py:80-82]().
*   **Cover Analysis**: Enabled with `-c`. It looks for a trace that satisfies a `cover` statement [backends/smt2/smtbmc.py:83-85]().

### 3.2 SMT Solver Integration
`SmtIo` handles the subprocess management for various solvers:
*   **Yices2**: Recommended for bit-vector logic [backends/smt2/smtio.py:197-208]().
*   **Z3**: Highly versatile, supports quantifiers [backends/smt2/smtio.py:209-212]().
*   **CVC4/CVC5**: Reliable bit-vector and array support [backends/smt2/smtio.py:214-215]().

Sources: [backends/smt2/smtbmc.py:65-202]() | [backends/smt2/smtio.py:191-230]()

## 4. Witness and Counterexamples

When a solver finds a solution (SAT), `yosys-smtbmc` extracts a witness trace.

### 4.1 Witness Files (.yw)
Yosys uses a specialized JSON-based witness format ([backends/smt2/witness.py]()) to map solver-level bitvectors back to RTL-level signals [backends/smt2/ywio.py:23](). This format tracks:
*   Sequential state values.
*   Input signal assignments per time step.
*   Clock events.

### 4.2 VCD Generation
The `MkVcd` class in `smtio.py` converts solver models into standard Value Change Dump (VCD) files for debugging in waveform viewers [backends/smt2/smtio.py:22]().

Sources: [backends/smt2/smtbmc.py:133-140]() | [backends/smt2/witness.py:1-50]() | [backends/smt2/ywio.py:1-30]()

## 5. SAT Infrastructure: ezSAT and MiniSAT

Yosys includes an internal SAT abstraction layer called `ezSAT` ([libs/ezsat/ezsat.h]()) which simplifies the generation of CNF (Conjunctive Normal Form) for SAT solvers.

### 5.1 ezSAT Features
*   **Expression Tree Management**: Caches and folds logical expressions to reduce CNF size [libs/ezsat/ezsat.cc:109-153]().
*   **Bit-vector Operations**: Provides high-level helpers for arithmetic and comparison.
*   **MiniSAT Integration**: `ezMiniSAT` ([libs/ezsat/ezminisat.h]()) provides a direct C++ interface to the bundled MiniSAT solver.

### 5.2 Application in Yosys
This infrastructure is used by internal passes like `sat` (RTL-level SAT), `qbfsat` (Quantified Boolean Formula SAT), and `equiv_simple` (equivalence checking) [passes/sat/qbfsat.cc:49-65]() | [passes/equiv/equiv_simple.cc:155-199]().

Sources: [libs/ezsat/ezsat.cc:43-100]() | [libs/ezsat/ezminisat.cc:1-40]() | [passes/sat/qbfsat.cc:35-67]()

## 6. Formal Property Handling

Formal properties are represented in RTLIL as specific cell types:
*   `$assert`: Must be true; otherwise, a counterexample is generated.
*   `$assume`: Constraints the solver's search space [passes/sat/qbfsat.cc:54-55]().
*   `$anyconst` / `$anyseq`: Existentially quantified variables used to model non-determinism [passes/cmds/setundef.cc:134-138]().
*   `$allconst` / `$allseq`: Universally quantified variables [passes/sat/qbfsat.cc:50-51]().

The `setundef` pass can be used to replace undefined values with `$anyseq` or `$anyconst` to ensure exhaustive formal coverage [passes/cmds/setundef.cc:185-196]().

Sources: [passes/sat/qbfsat.cc:49-67]() | [passes/cmds/setundef.cc:109-150]() | [backends/smt2/smt2.cc:614-644]()

---

# Page: Simulation

# Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/fstdata.cc](kernel/fstdata.cc)
- [kernel/fstdata.h](kernel/fstdata.h)
- [libs/fst/00_PATCH_i386_endian.patch](libs/fst/00_PATCH_i386_endian.patch)
- [libs/fst/00_PATCH_strict_alignment.patch](libs/fst/00_PATCH_strict_alignment.patch)
- [libs/fst/00_PATCH_win_io.patch](libs/fst/00_PATCH_win_io.patch)
- [libs/fst/00_PATCH_win_zlib.patch](libs/fst/00_PATCH_win_zlib.patch)
- [libs/fst/00_PATCH_wx_len_overread.patch](libs/fst/00_PATCH_wx_len_overread.patch)
- [libs/fst/00_UPDATE.sh](libs/fst/00_UPDATE.sh)
- [libs/fst/block_format.txt](libs/fst/block_format.txt)
- [libs/fst/config.h](libs/fst/config.h)
- [libs/fst/fastlz.cc](libs/fst/fastlz.cc)
- [libs/fst/fastlz.h](libs/fst/fastlz.h)
- [libs/fst/fst_win_unistd.h](libs/fst/fst_win_unistd.h)
- [libs/fst/fstapi.cc](libs/fst/fstapi.cc)
- [libs/fst/fstapi.h](libs/fst/fstapi.h)
- [libs/fst/lz4.cc](libs/fst/lz4.cc)
- [libs/fst/lz4.h](libs/fst/lz4.h)
- [passes/sat/formalff.cc](passes/sat/formalff.cc)
- [passes/sat/sim.cc](passes/sat/sim.cc)
- [tests/sim/assume_x_first_step.ys](tests/sim/assume_x_first_step.ys)
- [tests/sim/sim_cycles.ys](tests/sim/sim_cycles.ys)
- [tests/sim/simple_assign.v](tests/sim/simple_assign.v)
- [tests/sim/simple_assign.vcd](tests/sim/simple_assign.vcd)
- [tests/various/formalff_declockgate.ys](tests/various/formalff_declockgate.ys)

</details>



The simulation system in Yosys provides capabilities for behavioral simulation of RTL designs directly within the synthesis tool. This system allows users to validate design behavior, debug issues, and verify functionality without requiring external simulation tools. For formal verification capabilities, see [7.2 Formal Verification]().

## Overview

The Yosys simulation system works by interpreting and executing RTLIL representations of a design, processing input stimuli, and tracking signal states through each simulation cycle. It supports various simulation modes, time-based execution, and integration with waveform files.

```mermaid
flowchart TD
    subgraph "Simulation System (sim.cc)"
        SimWorker["SimWorker"]
        SimShared["SimShared\nConfiguration & State"]
        SimInstance["SimInstance\nHierarchical Instance Tree"]
        OutputWriter["OutputWriter\nWaveform Output"]
        FstData["FstData (fstdata.h)\nWaveform Input"]
        
        SimWorker -->|uses| SimShared
        SimWorker -->|manages| SimInstance
        SimWorker -->|writes to| OutputWriter
        SimWorker -->|reads from| FstData
        SimShared -->|contains| SimInstance
    end
    
    subgraph "External Files"
        FST["FST/VCD\nInput Files"]
        OutFST["FST/VCD\nOutput Files"]
    end
    
    FstData -->|reads| FST
    OutputWriter -->|writes| OutFST
    
    subgraph "RTLIL Design"
        Module["RTLIL::Module"]
        Cell["RTLIL::Cell"]
        Wire["RTLIL::Wire"]
        Memory["Mem (mem.h)"]
    end
    
    SimInstance -->|simulates| Module
    SimInstance -->|evaluates| Cell
    SimInstance -->|tracks state of| Wire
    SimInstance -->|models| Memory
```

Sources: [passes/sat/sim.cc:86-93](), [passes/sat/sim.cc:117-143](), [passes/sat/sim.cc:152-245](), [kernel/fstdata.h:41-82]()

## Simulation Modes

The simulator supports multiple operational modes defined in `SimulationMode` [passes/sat/sim.cc:36-41]():

| Mode | Description | Purpose |
|------|-------------|---------|
| `sim` | Basic simulation of a design | Running a design with stimuli to observe behavior |
| `cmp` | Compare simulation with reference | Verifying implementation against specification |
| `gold` | Reference simulation mode | Creating a golden reference for comparison |
| `gate` | Gate-level simulation | Verifying post-synthesis behavior |

```mermaid
flowchart LR
    Input["Input Stimuli\n(FST/VCD)"] --> Simulation

    subgraph Simulation["Simulation System"]
        direction TB
        Standard["SimulationMode::sim"]
        Compare["SimulationMode::cmp"]
        Golden["SimulationMode::gold"]
        Gate["SimulationMode::gate"]
    end

    Simulation --> Output["Simulation Results\n(Waveforms/Assertions)"]
    
    Golden -.->|"Reference for"| Compare
    Gate -.->|"Implementation for"| Compare
```

Sources: [passes/sat/sim.cc:36-41]()

## Simulation Instance Hierarchy

The simulator creates a hierarchical tree of `SimInstance` objects that mirrors the design hierarchy. Each instance manages its local state, signal mappings, and child instances.

```mermaid
classDiagram
    class SimInstance {
        +Module* module
        +Cell* instance
        +SimInstance* parent
        +dict~Cell*, SimInstance*~ children
        +SigMap sigmap
        +dict~SigBit, State~ state_nets
        +dict~Cell*, ff_state_t~ ff_database
        +dict~IdString, mem_state_t~ mem_database
        +update_ph1()
        +update_ph2()
        +update_ph3()
    }
    
    SimInstance "1" *-- "many" SimInstance : children
    SimInstance "1" --> "1" Module : module
    SimInstance "1" --> "many" Cell : upd_cells
```

Each `SimInstance` [passes/sat/sim.cc:152-245]() tracks:
- **`state_nets`**: Current logic state (`S0`, `S1`, `Sx`, `Sz`) for every bit in the module [passes/sat/sim.cc:164]().
- **`ff_database`**: State for flip-flops, including past clock and data values for edge detection [passes/sat/sim.cc:224]().
- **`mem_database`**: State for memories, including port clock/data history [passes/sat/sim.cc:225]().
- **`dirty_bits`**: Signals that have changed and require propagation [passes/sat/sim.cc:171]().

Sources: [passes/sat/sim.cc:152-245](), [passes/sat/sim.cc:176-185](), [passes/sat/sim.cc:187-195]()

## Execution Model

The simulator uses a three-phase update algorithm to model hardware concurrency correctly:

1.  **Phase 1 (`update_ph1`)**: Combinational propagation. Updates all cells whose inputs have changed (`dirty_bits`) until stability is reached [passes/sat/sim.cc:171-172]().
2.  **Phase 2 (`update_ph2`)**: Sequential update. Detects clock edges by comparing current clock signal states against `past_clk` stored in `ff_state_t` [passes/sat/sim.cc:176-185]().
3.  **Phase 3 (`update_ph3`)**: State commitment. Finalizes the state for the current time step and processes assertions/debug outputs [passes/sat/sim.cc:117-143]().

### Formal FF Transformations
The simulation supports `formalff` concepts, where flip-flops are treated with specific initial state behaviors. The `InitValWorker` in `formalff.cc` helps determine if initial values are used or constant [passes/sat/formalff.cc:33-53](). This is critical for `-zinit` behavior which forces uninitialized states to `S0` [passes/sat/sim.cc:145-150]().

Sources: [passes/sat/sim.cc:145-150](), [passes/sat/sim.cc:176-185](), [passes/sat/formalff.cc:33-53]()

## Co-simulation and Witness Playback

Yosys simulation can "play back" FST or VCD files, allowing for co-simulation or verification of formal witness files.

### FstData and Waveform Input
The `FstData` class [kernel/fstdata.h:41-82]() interfaces with `libfst` to read signal traces.
- **`getHandle`**: Maps a hierarchical signal name to an FST handle [kernel/fstdata.cc:90-96]().
- **`reconstructAllAtTimes`**: Iterates through the waveform to provide signal values at specific simulation cycles [kernel/fstdata.cc:244-273]().
- **VCD Conversion**: If a `.vcd` file is provided, Yosys automatically invokes `vcd2fst` to convert it for efficient reading [kernel/fstdata.cc:33-42]().

### Simulation Controls
Simulation time is handled by `scaled_time` [passes/sat/sim.cc:56-60](), supporting units from seconds down to zeptoseconds [passes/sat/sim.cc:43-54](). The simulation can be constrained by cycle count (`-n`) or stop time (`-stop`) [tests/sim/sim_cycles.ys:5-13]().

Sources: [kernel/fstdata.cc:30-66](), [kernel/fstdata.h:41-82](), [passes/sat/sim.cc:43-60](), [tests/sim/sim_cycles.ys:5-13]()

## Implementation Details

### Cell Evaluation
Cells are evaluated using `CellTypes` and `NewCellTypes` logic. The simulator specifically handles:
- **Formal cells**: `$assert`, `$assume`, and `$cover` are tracked in the `formal_database` [passes/sat/sim.cc:226]().
- **Debug cells**: `$print` and `$display` logic is managed via `print_state_t`, which stores format strings and trigger conditions [passes/sat/sim.cc:197-222]().

### Memory Modeling
Memories are modeled using the `Mem` class [kernel/mem.h](). The `mem_state_t` structure [passes/sat/sim.cc:187-195]() tracks:
- `past_wr_clk`, `past_wr_en`, `past_wr_addr`, `past_wr_data`: Used to detect write triggers and handle synchronous write ports.
- `data`: The actual storage buffer for the memory instance.

```mermaid
flowchart TD
    subgraph "SimInstance::mem_database"
        MS["mem_state_t"]
        MS -->|"Refers to"| M["kernel/mem.h: Mem"]
        MS -->|"Buffers"| D["RTLIL::Const data"]
        MS -->|"Tracks"| P["Past Write Port Signals"]
    end
```

Sources: [passes/sat/sim.cc:187-195](), [passes/sat/sim.cc:197-222](), [passes/sat/sim.cc:226]()

---

# Page: Other Backends

# Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/blif/blif.cc](backends/blif/blif.cc)
- [backends/edif/edif.cc](backends/edif/edif.cc)
- [backends/firrtl/.gitignore](backends/firrtl/.gitignore)
- [backends/firrtl/firrtl.cc](backends/firrtl/firrtl.cc)
- [backends/firrtl/test.sh](backends/firrtl/test.sh)
- [backends/firrtl/test.v](backends/firrtl/test.v)
- [backends/functional/Makefile.inc](backends/functional/Makefile.inc)
- [backends/functional/cxx.cc](backends/functional/cxx.cc)
- [backends/functional/cxx_runtime/sim.h](backends/functional/cxx_runtime/sim.h)
- [backends/functional/smtlib.cc](backends/functional/smtlib.cc)
- [backends/functional/smtlib_rosette.cc](backends/functional/smtlib_rosette.cc)
- [backends/functional/test_generic.cc](backends/functional/test_generic.cc)
- [backends/intersynth/intersynth.cc](backends/intersynth/intersynth.cc)
- [backends/jny/Makefile.inc](backends/jny/Makefile.inc)
- [backends/jny/jny.cc](backends/jny/jny.cc)
- [backends/simplec/.gitignore](backends/simplec/.gitignore)
- [backends/simplec/Makefile.inc](backends/simplec/Makefile.inc)
- [backends/simplec/simplec.cc](backends/simplec/simplec.cc)
- [backends/simplec/test00.sh](backends/simplec/test00.sh)
- [backends/simplec/test00_tb.c](backends/simplec/test00_tb.c)
- [backends/simplec/test00_uut.v](backends/simplec/test00_uut.v)
- [backends/spice/spice.cc](backends/spice/spice.cc)
- [docs/source/code_examples/functional/dummy.cc](docs/source/code_examples/functional/dummy.cc)
- [docs/source/yosys_internals/extending_yosys/functional_ir.rst](docs/source/yosys_internals/extending_yosys/functional_ir.rst)
- [kernel/compute_graph.h](kernel/compute_graph.h)
- [kernel/drivertools.cc](kernel/drivertools.cc)
- [kernel/drivertools.h](kernel/drivertools.h)
- [kernel/functional.cc](kernel/functional.cc)
- [kernel/functional.h](kernel/functional.h)
- [passes/cmds/example_dt.cc](passes/cmds/example_dt.cc)
- [passes/cmds/show.cc](passes/cmds/show.cc)
- [passes/cmds/splice.cc](passes/cmds/splice.cc)
- [passes/hierarchy/submod.cc](passes/hierarchy/submod.cc)
- [passes/sat/expose.cc](passes/sat/expose.cc)
- [passes/sat/miter.cc](passes/sat/miter.cc)
- [passes/techmap/extract.cc](passes/techmap/extract.cc)
- [passes/tests/test_autotb.cc](passes/tests/test_autotb.cc)
- [tests/asicworld/xfirrtl](tests/asicworld/xfirrtl)
- [tests/memories/firrtl_938.v](tests/memories/firrtl_938.v)
- [tests/simple/xfirrtl](tests/simple/xfirrtl)
- [tests/tools/autotest.sh](tests/tools/autotest.sh)

</details>



This page describes additional output backends in Yosys beyond the primary C++ simulation (CXXRTL) and formal verification (SMT2/BTOR2) targets. These backends allow Yosys to interface with third-party tools, hardware description formats, and visualization utilities.

## Overview of Backend Architectures

Yosys backends typically inherit from the `Backend` base class [kernel/register.h](). They consume the Register Transfer Level Intermediate Language (RTLIL) and emit text-based representations. Newer backends targeting functional languages or SMT solvers leverage the **Functional IR**, which provides a topologically sorted, SSA-like representation of the design logic [docs/source/yosys_internals/extending_yosys/functional_ir.rst:11-22]().

### Data Flow: RTLIL to Output
The following diagram illustrates how RTLIL data is processed by various backends.

**Design Data Flow**
```mermaid
graph TD
    subgraph "Kernel Space"
        RTLIL["RTLIL::Design"]
    end

    subgraph "Standard Backends"
        Verilog["Verilog Backend"]
        EDIF["EDIF Backend"]
        BLIF["BLIF Backend"]
        FIRRTL["FIRRTL Backend"]
    end

    subgraph "Functional IR Space"
        FuncIR["Functional::IR"]
        SMTLIB["SMT-LIB Backend"]
        Rosette["Rosette Backend"]
        CxxFunc["Functional C++"]
    end

    RTLIL --> Verilog
    RTLIL --> EDIF
    RTLIL --> BLIF
    RTLIL --> FIRRTL
    
    RTLIL -- "Functional::IR::from_module()" --> FuncIR
    FuncIR --> SMTLIB
    FuncIR --> Rosette
    FuncIR --> CxxFunc
```
Sources: [kernel/functional.h:21-40](), [docs/source/yosys_internals/extending_yosys/functional_ir.rst:30-32](), [backends/firrtl/firrtl.cc:20-30]()

---

## Structural and Netlist Backends

### Verilog and RTLIL
The Verilog backend is the primary mechanism for exporting synthesized netlists. It supports various options to control the level of abstraction, such as `-noattr` to strip attributes or `-noexpr` to convert complex expressions into explicit cell instances [tests/tools/autotest.sh:11-13]().

### EDIF (Electronic Design Interchange Format)
The EDIF backend (`write_edif`) generates netlists primarily targeted at Xilinx place-and-route tools [backends/edif/edif.cc:126-129](). It manages name mapping through the `EdifNames` struct to ensure identifiers comply with EDIF's restricted character set [backends/edif/edif.cc:37-44]().

Key features:
*   **Port Renaming**: Handles vector ports using `-pvector` (options for `[]`, `()`, or `<>`) [backends/edif/edif.cc:167-178]().
*   **Constant Mapping**: Can automatically generate `GND` and `VCC` cells [backends/edif/edif.cc:104-112]().

### BLIF (Berkeley Logic Interchange Format)
The BLIF backend (`write_blif`) exports designs for logic optimization tools like ABC. It supports several modes, including `-gates` for gate-level netlists and `-blackbox` for abstract modules [backends/blif/blif.cc:34-56]().

The `BlifDumper` class [backends/blif/blif.cc:58-64]() performs the translation, mapping RTLIL wires to BLIF `.names`, `.subckt`, or `.gate` directives [backends/blif/blif.cc:139-148]().

Sources: [backends/edif/edif.cc](), [backends/blif/blif.cc]()

---

## Hardware Intermediate Representations

### FIRRTL
The FIRRTL backend translates RTLIL into the Flexible Intermediate Representation for RTL used by the Chisel toolchain. It maps RTLIL modules to FIRRTL `module` or `extmodule` (for blackboxes) [backends/firrtl/firrtl.cc:226-235]().

**FIRRTL Translation Mapping**
| RTLIL Entity | FIRRTL Entity | Code Entity |
| :--- | :--- | :--- |
| `RTLIL::Wire` | `wire` / `port` | `make_id` [backends/firrtl/firrtl.cc:80]() |
| `RTLIL::Cell` | `inst` / `node` | `extmodule_name` [backends/firrtl/firrtl.cc:226]() |
| `RTLIL::Const` | `UInt` / `SInt` | `dump_const` [backends/firrtl/firrtl.cc:129]() |

### SPICE
The SPICE backend generates netlists for analog simulation. It treats Yosys cells as subcircuit calls (`X` cards). It is often used in mixed-signal workflows or for standard cell characterization.

Sources: [backends/firrtl/firrtl.cc](), [backends/spice/spice.cc]()

---

## Functional IR Backends

The Functional IR (`Functional::IR`) represents the design as a pure function: `(inputs, current_state) -> (outputs, next_state)` [docs/source/yosys_internals/extending_yosys/functional_ir.rst:11-12]().

### SMT-LIB and Rosette
These backends translate the design into S-expressions for formal solvers.
*   **SMT-LIB**: Uses `SmtPrintVisitor` to emit standard SMT-LIB v2 bitvector and array logic [backends/functional/smtlib.cc:120-126]().
*   **Rosette**: Targets the Rosette solver-aided language (a Racket dialect), using `SmtrPrintVisitor` to map operations to Rosette's `bitvector` primitives [backends/functional/smtlib_rosette.cc:126-132]().

### Functional C++
Unlike CXXRTL (which is a cycle-accurate scheduler), the Functional C++ backend generates a direct C++ implementation of the design's logic functions using template-based `Signal<N>` classes [backends/functional/cxx.cc:56-68](). It uses `CxxStruct` to define the input and state records [backends/functional/cxx.cc:72-76]().

**Functional IR Architecture**
```mermaid
classDiagram
    class IR {
        +from_module(Module*)
        +inputs()
        +outputs()
        +states()
    }
    class Node {
        +fn() Functional::Fn
        +visit(Visitor)
    }
    class AbstractVisitor {
        +add(Node, a, b)
        +mux(Node, a, b, s)
    }
    IR "1" *-- "many" Node
    Node ..> AbstractVisitor : "dispatch via visit()"
```
Sources: [kernel/functional.h](), [backends/functional/smtlib.cc](), [backends/functional/cxx.cc]()

---

## Visualization: The `show` Pass

The `show` command uses the Graphviz Dot format to visualize the design. It is implemented in `passes/cmds/show.cc`.

### Implementation Details
The `ShowWorker` struct manages the conversion of RTLIL structures into Dot nodes and edges [passes/cmds/show.cc:45-70](). It performs the following:
1.  **Color Assignment**: Uses `nextColor()` and `findColor()` to distinguish signals, often based on attributes or selection [passes/cmds/show.cc:85-116]().
2.  **Identifier Escaping**: The `escape()` function handles characters that are illegal in Dot labels [passes/cmds/show.cc:183-225]().
3.  **Net Connectivity**: Maps `SigSpec` connections to Dot edges, grouping bits into buses where possible [passes/cmds/show.cc:54-55]().

### Visualization Features
*   **Width Labels**: Automatically adds bit-width annotations to bus wires [passes/cmds/show.cc:123-130]().
*   **Box Grouping**: Cells and ports can be clustered to show hierarchy or logical groupings.

Sources: [passes/cmds/show.cc]()

---

## Miscellaneous Backends

### JSON
The JSON backend exports the entire RTLIL structure (Design, Modules, Cells, Wires, Connections) as a JSON object. This is widely used for web-based schematic viewers (like `netlistsvg`) and external Python-based analysis tools.

### JNY
The JNY backend provides a specific JSON-based format optimized for downstream consumption by specific FPGA toolchains [backends/jny/jny.cc]().

### SimpleC
A backend that generates very simple C code for the logic, primarily used for basic verification or embedding small logic blocks into firmware [backends/simplec/simplec.cc]().

Sources: [backends/jny/jny.cc](), [backends/simplec/simplec.cc]()

---

# Page: Python and Scripting Interfaces

# Python and Scripting Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/tclapi.cc](kernel/tclapi.cc)
- [pyosys/.gitignore](pyosys/.gitignore)
- [pyosys/__init__.py](pyosys/__init__.py)
- [pyosys/generator.py](pyosys/generator.py)
- [pyosys/hashlib.h](pyosys/hashlib.h)
- [pyosys/wrappers_tpl.cc](pyosys/wrappers_tpl.cc)
- [pyproject.toml](pyproject.toml)
- [tests/pyosys/test_dict.py](tests/pyosys/test_dict.py)
- [tests/pyosys/test_idict.py](tests/pyosys/test_idict.py)
- [tests/pyosys/test_idstring_lifetime.py](tests/pyosys/test_idstring_lifetime.py)
- [tests/pyosys/test_import.py](tests/pyosys/test_import.py)
- [tests/pyosys/test_indirect_inheritance.py](tests/pyosys/test_indirect_inheritance.py)
- [tests/pyosys/test_logs.py](tests/pyosys/test_logs.py)
- [tests/pyosys/test_monitor.py](tests/pyosys/test_monitor.py)
- [tests/pyosys/test_set.py](tests/pyosys/test_set.py)
- [tests/various/tcl_apis.tcl](tests/various/tcl_apis.tcl)
- [tests/various/tcl_apis.v](tests/various/tcl_apis.v)
- [tests/various/tcl_apis.ys](tests/various/tcl_apis.ys)

</details>



Yosys provides several interfaces for scripting and extending its functionality beyond the standard command-line interface. These include a high-performance Python binding system (**PyOsys**), a **Tcl API** for integration with industry-standard EDA workflows, and a **C++ Plugin System** for adding custom passes and commands.

### Interface Overview

The scripting interfaces allow users to manipulate the [RTLIL Representation](#2.1) directly or orchestrate complex synthesis flows.

| Interface | Primary Technology | File Pointers | Purpose |
|:---|:---|:---|:---|
| **PyOsys** | pybind11 / Python | [pyosys/generator.py:1-32](), [pyosys/wrappers_tpl.cc:1-41]() | High-level design manipulation and Python-based synthesis scripts. |
| **Tcl API** | Tcl / C++ | [kernel/tclapi.cc:1-30]() | Legacy EDA tool compatibility and command orchestration. |
| **Plugins** | C++ / Dynamic Loading | [kernel/register.h:1-50]() | Extending Yosys with new C++ passes and frontends. |

---

## PyOsys Python Bindings

**PyOsys** provides a comprehensive Python interface to the Yosys kernel. It is built using `pybind11` and features an automated wrapper generator that translates C++ kernel headers into Pythonic classes.

The system supports:
*   **Opaque Containers**: Efficiently bridging Yosys `hashlib` structures (like `dict` and `set`) to Python [pyosys/hashlib.h:31-50]().
*   **Virtual Method Overriding**: Allowing Python classes to inherit from C++ classes like `Pass` or `Monitor` and override their behavior [pyosys/wrappers_tpl.cc:46-90]().
*   **Automatic Header Parsing**: Using `cxxheaderparser` to scan kernel headers and generate bindings for classes like `IdString`, `SigSpec`, and `Module` [pyosys/generator.py:156-213]().

For details, see [PyOsys Python Bindings](#8.1).

### Python Binding Architecture

The following diagram illustrates how C++ kernel entities are mapped to Python via the `generator.py` script and `pybind11` templates.

**PyOsys Entity Mapping**
```mermaid
graph TD
    subgraph "C++ Kernel Space"
        RTLIL_Module["RTLIL::Module"]
        RTLIL_Design["RTLIL::Design"]
        Pass_Class["Pass"]
        Hashlib_Dict["dict<K,V>"]
    end

    subgraph "PyOsys Binding Layer"
        Gen_Script["generator.py"]
        Wrappers_CC["wrappers_tpl.cc"]
        Trampolines["PassTrampoline"]
        Opaque_Bindings["bind_set / bind_vector"]
    end

    subgraph "Python User Space"
        Py_Module["libyosys.Module"]
        Py_Design["libyosys.Design"]
        Py_Pass["class MyPass(ys.Pass)"]
    end

    RTLIL_Module -.->|"Parsed by"| Gen_Script
    RTLIL_Design -.->|"Parsed by"| Gen_Script
    Pass_Class --> Trampolines
    Hashlib_Dict --> Opaque_Bindings
    
    Gen_Script --> Wrappers_CC
    Wrappers_CC --> Py_Module
    Wrappers_CC --> Py_Design
    Trampolines --> Py_Pass
    Opaque_Bindings --> Py_Module
```
**Sources:** [pyosys/generator.py:135-215](), [pyosys/wrappers_tpl.cc:43-89](), [pyosys/hashlib.h:131-150]()

---

## Tcl API and Plugin System

Yosys includes an embedded Tcl interpreter that allows for advanced scripting and integration with other EDA tools. The Tcl interface is implemented in `kernel/tclapi.cc` and provides commands to interact with the design database and call internal passes.

Key features include:
*   **Command Mapping**: The `yosys -import` command in Tcl maps all registered Yosys passes to Tcl procedures [kernel/tclapi.cc:81-97]().
*   **Attribute/Parameter Access**: Specialized Tcl commands like `rtlil::get_attr` and `rtlil::get_param` for inspecting design elements [kernel/tclapi.cc:234-245]().
*   **Plugin Loading**: A dynamic loading mechanism that allows `.so` (or `.dll`) files to register new passes into the `pass_register` global map.

For details, see [Tcl API and Plugin System](#8.2).

### Tcl to Kernel Command Flow

This diagram shows how a Tcl command string is dispatched through the Yosys kernel to execute a C++ `Pass`.

**Tcl Command Dispatch**
```mermaid
graph LR
    subgraph "Tcl Environment"
        Tcl_Cmd["yosys opt_clean"]
    end

    subgraph "Kernel Scripting Bridge"
        Tcl_API["tcl_yosys_cmd"]
        Pass_Call["Pass::call"]
    end

    subgraph "Kernel Registry"
        Pass_Reg["pass_register (std::map)"]
        Clean_Pass["OptCleanPass::execute"]
    end

    Tcl_Cmd --> Tcl_API
    Tcl_API -->|[kernel/tclapi.cc:109]| Pass_Call
    Pass_Call -->|[kernel/register.cc]| Pass_Reg
    Pass_Reg --> Clean_Pass
```
**Sources:** [kernel/tclapi.cc:75-113](), [kernel/tclapi.cc:82-95]()

---

## See Also

*   [RTLIL Representation](#2.1) — The data structures manipulated by these scripts.
*   [Pass Management](#2.3) — How C++ passes are registered and made available to Tcl and Python.

---

# Page: PyOsys Python Bindings

# PyOsys Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyosys/.gitignore](pyosys/.gitignore)
- [pyosys/__init__.py](pyosys/__init__.py)
- [pyosys/generator.py](pyosys/generator.py)
- [pyosys/hashlib.h](pyosys/hashlib.h)
- [pyosys/wrappers_tpl.cc](pyosys/wrappers_tpl.cc)
- [pyproject.toml](pyproject.toml)
- [tests/pyosys/test_dict.py](tests/pyosys/test_dict.py)
- [tests/pyosys/test_idict.py](tests/pyosys/test_idict.py)
- [tests/pyosys/test_idstring_lifetime.py](tests/pyosys/test_idstring_lifetime.py)
- [tests/pyosys/test_import.py](tests/pyosys/test_import.py)
- [tests/pyosys/test_indirect_inheritance.py](tests/pyosys/test_indirect_inheritance.py)
- [tests/pyosys/test_logs.py](tests/pyosys/test_logs.py)
- [tests/pyosys/test_monitor.py](tests/pyosys/test_monitor.py)
- [tests/pyosys/test_set.py](tests/pyosys/test_set.py)

</details>



PyOsys provides Python bindings for the Yosys Open Synthesis Suite, allowing users to drive synthesis flows, manipulate RTLIL data structures, and extend Yosys functionality using Python scripts. The bindings are built using `pybind11` and consist of a generated wrapper layer that exposes the C++ kernel API to the Python runtime.

## Overview and Purpose

The PyOsys interface serves three primary roles:
1.  **Scripting Synthesis Flows:** Replacing or augmenting Tcl/Yosys scripts with Python to leverage Python's ecosystem (e.g., NumPy, SciPy) for design analysis [pyosys/wrappers_tpl.cc:168-170]().
2.  **Algorithm Prototyping:** Implementing new passes or design transformations in Python by subclassing the C++ `Pass` class [pyosys/wrappers_tpl.cc:197-202]().
3.  **Design Inspection:** Programmatically traversing the `RTLIL::Design` hierarchy to extract information or perform custom verification [tests/pyosys/test_monitor.py:6-15]().

## Binding Generation Architecture

The bindings are not manually maintained for every class. Instead, a generation pipeline parses Yosys kernel headers and produces `pybind11` C++ code.

### The Generator Pipeline

The core of the binding system is `pyosys/generator.py`, which utilizes `cxxheaderparser` to scan C++ headers and emit wrapper code [pyosys/generator.py:42-60]().

| Component | Description |
| :--- | :--- |
| **`generator.py`** | A Python script that parses kernel headers and generates `wrappers.inc.cc` [pyosys/generator.py:1-32](). |
| **`PyosysClass`** | A dataclass used to define how specific C++ classes should be wrapped (e.g., hash expressions, denylists) [pyosys/generator.py:67-98](). |
| **`wrappers_tpl.cc`** | A C++ template file that includes the generated code and provides manual "trampoline" classes for virtual methods [pyosys/wrappers_tpl.cc:1-41](). |
| **`libyosys`** | The resulting Python module (usually a shared object) that provides the `ys` namespace [pyosys/wrappers_tpl.cc:168-171](). |

**Data Flow: Header to Python Module**
```mermaid
graph TD
    subgraph "Source Space"
        H1["kernel/rtlil.h"]
        H2["kernel/yosys.h"]
        H3["kernel/register.h"]
    end

    subgraph "Generation Space"
        GEN["pyosys/generator.py"]
        INC["wrappers.inc.cc"]
    end

    subgraph "Compilation Space"
        TPL["pyosys/wrappers_tpl.cc"]
        PYB["pybind11"]
        SO["libyosys.so / .pyd"]
    end

    H1 --> GEN
    H2 --> GEN
    H3 --> GEN
    GEN --> INC
    INC --> TPL
    TPL --> SO
    PYB --> TPL
```
Sources: [pyosys/generator.py:135-157](), [pyosys/wrappers_tpl.cc:41-48](), [pyproject.toml:1-7]()

## Implementation Details

### Opaque Container Mapping (`hashlib.h`)
Yosys uses a custom `hashlib` for high-performance associative containers. To ensure these containers are efficient when accessed from Python, they are exposed as **opaque types**. This means they are passed by reference between C++ and Python rather than being copied [pyosys/hashlib.h:33-37]().

PyOsys maps these to standard Python protocols:
*   **`dict` interface:** `dict<K, V>` and `idict<K>` are wrapped to support `__getitem__`, `__setitem__`, and `items()` [pyosys/hashlib.h:234-250]().
*   **`set` interface:** `pool<T>` and `set<T>` support bitwise operators (`|`, `&`, `-`, `^`) and subset comparisons [pyosys/hashlib.h:138-181]().

Sources: [pyosys/hashlib.h:31-40](), [tests/pyosys/test_dict.py:4-13](), [tests/pyosys/test_set.py:4-28]()

### Trampolines for Virtual Methods
To allow Python classes to override C++ virtual functions, "Trampoline" classes are implemented in `wrappers_tpl.cc`. These classes check if an override exists in the Python instance before calling the base C++ implementation [pyosys/wrappers_tpl.cc:46-48]().

*   **`PassTrampoline`**: Allows defining new Yosys commands in Python by overriding `execute()` [pyosys/wrappers_tpl.cc:48-72]().
*   **`MonitorTrampoline`**: Allows Python scripts to react to design changes (e.g., module addition, signal connection) by overriding `notify_*` methods [pyosys/wrappers_tpl.cc:91-127]().

**Entity Mapping: Python to C++ Trampolines**
```mermaid
classDiagram
    class Pass {
        <<C++ Kernel>>
        +execute(args, design)*
    }
    class PassTrampoline {
        <<C++ Wrapper>>
        +execute(args, design)
    }
    class PythonCustomPass {
        <<Python Script>>
        +execute(args, design)
    }
    Pass <|-- PassTrampoline
    PassTrampoline <.. PythonCustomPass : "PYBIND11_OVERRIDE_PURE"
```
Sources: [pyosys/wrappers_tpl.cc:48-89](), [pyosys/wrappers_tpl.cc:197-219](), [tests/pyosys/test_monitor.py:8-15]()

## Usage Examples

### Driving a Synthesis Flow
Python can execute any Yosys command using `ys.run_pass()` or by calling `Pass` objects directly.

```python
from pyosys import libyosys as ys

# Initialize design
design = ys.Design()

# Run standard passes
ys.run_pass("read_verilog top.v", design)
ys.run_pass("hierarchy -top top", design)
ys.run_pass("proc", design)
ys.run_pass("opt", design)

# Accessing the RTLIL hierarchy
top_mod = design.top_module()
for cell_id, cell in top_mod.cells_.items():
    print(f"Found cell: {cell_id.str()} of type {cell.type.str()}")
```
Sources: [tests/pyosys/test_monitor.py:6-20](), [tests/pyosys/test_indirect_inheritance.py:8-15]()

### Creating a Custom Monitor
Monitors are useful for tracking changes to the design during synthesis or for implementing custom design rule checks (DRC).

```python
class MyMonitor(ys.Monitor):
    def notify_module_add(self, module):
        print(f"Module added: {module.name.str()}")

design = ys.Design()
mon = MyMonitor()
design.monitors = [mon] # Register monitor
```
Sources: [pyosys/wrappers_tpl.cc:221-251](), [tests/pyosys/test_monitor.py:8-17]()

## Package Structure

The `pyosys` package handles environment setup, ensuring that the `libyosys` shared library can find its dependencies and data files.

*   **`__init__.py`**: Configures global RTLD flags (`RTLD_GLOBAL`) so that plugins loaded by Yosys can resolve symbols against the main `libyosys` library [pyosys/__init__.py:4-5](). It also locates the `share` directory and `yosys-abc` binary [pyosys/__init__.py:11-17]().
*   **`libyosys`**: The core binary extension containing the bound C++ code [pyosys/wrappers_tpl.cc:168]().

Sources: [pyosys/__init__.py:1-20](), [tests/pyosys/test_import.py:4-20]()

---

# Page: Tcl API and Plugin System

# Tcl API and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mimas2/README](examples/mimas2/README)
- [examples/mimas2/example.ucf](examples/mimas2/example.ucf)
- [examples/mimas2/example.v](examples/mimas2/example.v)
- [examples/mimas2/run.sh](examples/mimas2/run.sh)
- [examples/mimas2/run_yosys.ys](examples/mimas2/run_yosys.ys)
- [kernel/tclapi.cc](kernel/tclapi.cc)
- [passes/cmds/blackbox.cc](passes/cmds/blackbox.cc)
- [passes/cmds/plugin.cc](passes/cmds/plugin.cc)
- [passes/sat/assertpmux.cc](passes/sat/assertpmux.cc)
- [passes/sat/cutpoint.cc](passes/sat/cutpoint.cc)
- [techlibs/sf2/NOTES.txt](techlibs/sf2/NOTES.txt)
- [tests/sat/bug2595.ys](tests/sat/bug2595.ys)
- [tests/various/.gitignore](tests/various/.gitignore)
- [tests/various/blackbox_wb.ys](tests/various/blackbox_wb.ys)
- [tests/various/cutpoint_blackbox.ys](tests/various/cutpoint_blackbox.ys)
- [tests/various/cutpoint_whole.ys](tests/various/cutpoint_whole.ys)
- [tests/various/ezcmdline_dummy_solver](tests/various/ezcmdline_dummy_solver)
- [tests/various/ezcmdline_plugin.cc](tests/various/ezcmdline_plugin.cc)
- [tests/various/ezcmdline_plugin.sh](tests/various/ezcmdline_plugin.sh)
- [tests/various/plugin.cc](tests/various/plugin.cc)
- [tests/various/plugin.sh](tests/various/plugin.sh)
- [tests/various/tcl_apis.tcl](tests/various/tcl_apis.tcl)
- [tests/various/tcl_apis.v](tests/various/tcl_apis.v)
- [tests/various/tcl_apis.ys](tests/various/tcl_apis.ys)

</details>



Yosys provides a flexible extensibility layer through a Tcl scripting interface and a dynamic plugin system. This allows users to orchestrate complex synthesis flows, integrate custom C++ or Python passes at runtime, and interact with the internal design state using standard scripting languages.

## Tcl Scripting Interface

The Tcl interface, implemented in `kernel/tclapi.cc`, allows Yosys to be used as a Tcl extension or to execute Tcl scripts as synthesis recipes.

### Command Mapping
The core of the Tcl integration is the `tcl_yosys_cmd` function. This function maps Tcl commands to the Yosys `Pass::call` mechanism. When a command is invoked in Tcl, it is passed to the Yosys kernel, which executes the corresponding C++ pass logic [kernel/tclapi.cc:75-112]().

Yosys supports a `-import` flag within its Tcl command space. This automatically creates Tcl procedures for every registered Yosys pass, allowing them to be called directly (e.g., calling `opt` instead of `yosys opt`). It handles name collisions by renaming standard Tcl commands like `proc` and `rename` to `procs` and `renames` within the Yosys context [kernel/tclapi.cc:81-97]().

### Data Exchange via Scratchpad
Tcl scripts can retrieve data from Yosys passes using the `Design` scratchpad. Passes can store results in `result.json` or `result.string`.
- **JSON Integration**: The API includes `json_to_tcl`, which recursively converts `json11::Json` objects into Tcl lists and dictionaries [kernel/tclapi.cc:40-73]().
- **Result Retrieval**: After a pass execution, `tcl_yosys_cmd` checks the scratchpad and sets the Tcl interpreter result accordingly [kernel/tclapi.cc:132-144]().

### Mathematical Utilities
The Tcl API exposes internal Yosys arbitrary-precision integer logic to Tcl via `tclTomMath`. This includes functions to convert RTLIL constants (`Const`) to `mp_int` and back, enabling complex arithmetic operations within scripts [kernel/tclapi.cc:166-232]().

### Tcl API Entity Map
| Code Entity | Role |
|:---|:---|
| `tcl_yosys_cmd` | Primary entry point for executing Yosys passes from Tcl [kernel/tclapi.cc:75](). |
| `json_to_tcl` | Converts JSON-formatted scratchpad data into Tcl-native data structures [kernel/tclapi.cc:40](). |
| `yosys_tcl_repl_active` | Global flag indicating if Yosys is currently in an interactive Tcl REPL [kernel/tclapi.cc:33](). |
| `pass_register` | Global map of all available passes that Tcl can iterate over during `-import` [kernel/tclapi.cc:82](). |

**Sources:** [kernel/tclapi.cc:24-146](), [kernel/tclapi.cc:166-232]()

---

## Plugin System

The plugin system allows Yosys to load shared libraries (`.so` files) or Python scripts at runtime, extending the command set without recompiling the main binary.

### Loading Mechanism
Plugins are managed via the `plugin` command, implemented in `passes/cmds/plugin.cc`. The system uses `dlopen` for native C++ plugins and the Python C API for Python-based plugins [passes/cmds/plugin.cc:108-131]().

**Plugin Search Logic:**
1. **Explicit Path**: If a path is provided, Yosys attempts to load it directly [passes/cmds/plugin.cc:70-80]().
2. **Environment Variable**: It checks the `YOSYS_PLUGIN_PATH` environment variable [passes/cmds/plugin.cc:49-59]().
3. **System Path**: It defaults to the `plugins` directory in the Yosys share directory [passes/cmds/plugin.cc:60]().

### Native vs. Python Plugins
- **Native Plugins**: Compiled C++ code that calls `Pass::init_register()` upon loading to register new commands into the global `pass_register` [passes/cmds/plugin.cc:130]().
- **Python Plugins**: Loaded using `pybind11`. The system inserts the plugin's directory into `sys.path` and imports the module [passes/cmds/plugin.cc:84-105]().

### Implementation Diagram: Plugin Loading Flow
This diagram shows how the `PluginPass` interacts with the operating system and the Yosys `Pass` registry.

```mermaid
graph TD
    subgraph "Command Space"
        A["plugin -i filename"] --> B["load_plugin()"]
    end

    subgraph "kernel/plugin.cc"
        B --> C{File Extension?}
        C -- ".so" --> D["dlopen()"]
        C -- ".py" --> E["pybind11::module_::import()"]
        
        D --> F["Pass::init_register()"]
        E --> F
    end

    subgraph "Kernel Registry"
        F --> G["pass_register (std::map)"]
    end

    subgraph "Search Environment"
        H["YOSYS_PLUGIN_PATH"] -.-> D
        I["proc_share_dirname()/plugins"] -.-> D
    end
```
**Sources:** [passes/cmds/plugin.cc:47-62](), [passes/cmds/plugin.cc:64-136](), [passes/cmds/plugin.cc:148-172]()

---

## Building External Plugins

Yosys provides a utility called `yosys-config` to simplify the compilation of external plugins. This tool ensures that the plugin is built with the same compiler flags and include paths as the Yosys binary.

### Using yosys-config
To build a plugin, the following flags are typically retrieved:
- `--cxxflags`: C++ compiler flags [tests/various/ezcmdline_plugin.sh:7]().
- `--ldflags`: Linker flags, including requirements for shared objects [tests/various/ezcmdline_plugin.sh:11]().
- `--datdir`: The path to Yosys shared data [tests/various/plugin.sh:5]().

### Typical Build Workflow
A standard plugin build involves compiling the C++ source into a shared library:
```bash
# Example build command used in test suites
yosys-config --exec --cxx $(yosys-config --cxxflags) --ldflags -shared -o my_plugin.so my_plugin.cc
```
Once built, the plugin can be loaded using the `-m` flag: `yosys -m ./my_plugin.so` [tests/various/plugin.sh:8-9]().

### Plugin Integration Diagram
This diagram maps the relationship between the build-time tool (`yosys-config`) and the runtime loading mechanism.

```mermaid
graph LR
    subgraph "Build Time"
        SRC["plugin.cc"] --> CXX["C++ Compiler"]
        CFG["yosys-config"] -- "--cxxflags" --> CXX
        CFG -- "--ldflags" --> CXX
        CXX --> SO["plugin.so"]
    end

    subgraph "Run Time"
        SO --> YOSYS["yosys -m plugin.so"]
        YOSYS --> PL["plugin.cc: load_plugin()"]
        PL --> REG["Pass::init_register()"]
    end
```
**Sources:** [tests/various/ezcmdline_plugin.sh:7-12](), [tests/various/plugin.sh:4-9]()

---

## Command Reference: `plugin`
The `plugin` command provides the user interface for managing extensions.

| Option | Description |
|:---|:---|
| `-i <file>` | Load (install) the specified plugin [passes/cmds/plugin.cc:163](). |
| `-a <alias>` | Register an alias name for the loaded plugin [passes/cmds/plugin.cc:166](). |
| `-l` | List all currently loaded plugins [passes/cmds/plugin.cc:169](). |

**Sources:** [passes/cmds/plugin.cc:155-172]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs_report.yml](.github/ISSUE_TEMPLATE/docs_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/appendix/primer.rst](docs/source/appendix/primer.rst)
- [docs/source/using_yosys/synthesis/abc.rst](docs/source/using_yosys/synthesis/abc.rst)
- [docs/source/yosys_internals/extending_yosys/advanced_bugpoint.rst](docs/source/yosys_internals/extending_yosys/advanced_bugpoint.rst)
- [docs/source/yosys_internals/extending_yosys/contributing.rst](docs/source/yosys_internals/extending_yosys/contributing.rst)
- [docs/source/yosys_internals/extending_yosys/index.rst](docs/source/yosys_internals/extending_yosys/index.rst)
- [docs/source/yosys_internals/extending_yosys/test_suites.rst](docs/source/yosys_internals/extending_yosys/test_suites.rst)
- [tests/Makefile](tests/Makefile)
- [tests/aiger/generate_mk.py](tests/aiger/generate_mk.py)
- [tests/arch/generate_mk.py](tests/arch/generate_mk.py)
- [tests/bram/generate_mk.py](tests/bram/generate_mk.py)
- [tests/common.mk](tests/common.mk)
- [tests/cxxrtl/generate_mk.py](tests/cxxrtl/generate_mk.py)
- [tests/fmt/generate_mk.py](tests/fmt/generate_mk.py)
- [tests/gen_tests_makefile.py](tests/gen_tests_makefile.py)
- [tests/liberty/generate_mk.py](tests/liberty/generate_mk.py)
- [tests/memfile/generate_mk.py](tests/memfile/generate_mk.py)
- [tests/memlib/generate_mk.py](tests/memlib/generate_mk.py)
- [tests/realmath/generate_mk.py](tests/realmath/generate_mk.py)
- [tests/rpc/generate_mk.py](tests/rpc/generate_mk.py)
- [tests/svinterfaces/generate_mk.py](tests/svinterfaces/generate_mk.py)
- [tests/xprop/generate_mk.py](tests/xprop/generate_mk.py)

</details>



The Yosys Open Synthesis Suite maintains a robust infrastructure for ensuring correctness across a wide variety of hardware architectures and synthesis flows. This section provides a high-level overview of how to verify Yosys functionality, use developer-oriented commands for design minimization and debugging, and follow community guidelines for contributions.

## Test Infrastructure

Yosys employs a multi-tiered testing strategy ranging from unit tests of kernel components to full-flow integration tests for specific FPGA architectures. The primary entry point for testing is the root `Makefile`, which provides targets such as `make test`, `make vanilla-test`, and `make unit-test` [docs/source/yosys_internals/extending_yosys/test_suites.rst:9-11]().

### Test Suite Organization
The test infrastructure is managed via a central Makefile in the `tests/` directory [tests/Makefile:1-128](). Most functional and architecture-specific tests utilize a generation script, `gen_tests_makefile.py`, which dynamically creates Makefiles within test subdirectories based on available `.ys` (Yosys script), `.tcl`, and `.sv` files [tests/gen_tests_makefile.py:1-142]().

| Test Category | Description | Key Files/Tools |
|:---|:---|:---|
| **Vanilla Tests** | The majority of the test coverage, executing Yosys scripts against Verilog or RTLIL inputs [docs/source/yosys_internals/extending_yosys/test_suites.rst:14-32](). | `tests/Makefile`, `autotest.sh` |
| **Unit Tests** | C++ tests for core kernel functionality using the Google Test framework [docs/source/yosys_internals/extending_yosys/test_suites.rst:33-49](). | `tests/unit/` |
| **Architecture Tests** | Verification of synthesis flows for specific targets (Xilinx, Lattice, Intel, etc.) [tests/Makefile:20-35](). | `tests/arch/` |
| **Functional Tests** | Tests for functional-language backends and formal verification components [docs/source/yosys_internals/extending_yosys/test_suites.rst:50-80](). | `tests/functional/` |

For details on adding new tests or configuring the test runner, see **[Test Infrastructure](#9.1)**.

### Testing Workflow
```mermaid
graph TD
    subgraph "Test Generation"
        A["gen_tests_makefile.py"] -- "Scans" --> B["*.ys, *.sv, *.tcl"]
        A -- "Generates" --> C["Subdirectory Makefile"]
    end

    subgraph "Execution"
        D["Root Makefile"] -- "make vanilla-test" --> E["tests/Makefile"]
        E -- "Invokes" --> C
        C -- "Runs" --> F["Yosys Binary"]
        F -- "Produces" --> G["*.log / *.result"]
    end

    subgraph "Verification"
        G -- "grep PASS/FAIL" --> H["Summary Report"]
    end
```
Sources: [tests/Makefile:82-116](), [tests/gen_tests_makefile.py:15-64](), [tests/common.mk:8-35]().

## Developer Tools and Contributing

Yosys provides several internal tools designed to assist developers in debugging complex synthesis issues and minimizing failing test cases.

### Developer Utilities
*   **`bugpoint`**: A command used to automatically minimize a design while maintaining a specific failure condition (e.g., a crash or a specific error message). This is essential for creating Minimal, Complete, and Verifiable Examples (MCVE) [docs/source/yosys_internals/extending_yosys/contributing.rst:28-35]().
*   **`show`**: A pass that generates Graphviz DOT files for visualizing the RTLIL netlist at any stage of the synthesis process.
*   **Equivalence Checking**: Passes like `equiv_make`, `equiv_simple`, and `equiv_status` allow developers to verify that optimizations have not changed the functional behavior of a design.
*   **`stat`**: Provides detailed statistics on cell usage and design complexity.

### Contribution Guidelines
The project follows a standard GitHub-based workflow. Contributors are encouraged to:
1.  Report bugs via the issue tracker with a clear title and reproduction steps [docs/source/yosys_internals/extending_yosys/contributing.rst:7-23]().
2.  Provide minimized designs using `bugpoint` or manual reduction [docs/source/yosys_internals/extending_yosys/contributing.rst:139-157]().
3.  Discuss complex features on the Discourse forum or during the "Developer Jour Fixe" meetings before implementation [docs/source/yosys_internals/extending_yosys/contributing.rst:169-190]().

For details on design minimization and submission standards, see **[Developer Tools and Contributing](#9.2)**.

### Bug Reporting Data Flow
```mermaid
graph LR
    User["User/Developer"] -- "Identifies Bug" --> BP["bugpoint command"]
    BP -- "Reduces Design" --> MCVE["Minimized .v / .ys"]
    MCVE -- "Submit" --> GH["GitHub Issue Tracker"]
    GH -- "Verified By" --> CI["GitHub Actions (CI)"]
    CI -- "Triggers" --> TM["tests/Makefile"]
```
Sources: [docs/source/yosys_internals/extending_yosys/contributing.rst:28-65](), [CONTRIBUTING.md:8-16](), [.github/ISSUE_TEMPLATE/bug_report.yml:46-78]().

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/firrtl/.gitignore](backends/firrtl/.gitignore)
- [backends/firrtl/firrtl.cc](backends/firrtl/firrtl.cc)
- [backends/firrtl/test.sh](backends/firrtl/test.sh)
- [backends/firrtl/test.v](backends/firrtl/test.v)
- [backends/jny/Makefile.inc](backends/jny/Makefile.inc)
- [backends/jny/jny.cc](backends/jny/jny.cc)
- [passes/tests/test_autotb.cc](passes/tests/test_autotb.cc)
- [tests/Makefile](tests/Makefile)
- [tests/aiger/generate_mk.py](tests/aiger/generate_mk.py)
- [tests/arch/generate_mk.py](tests/arch/generate_mk.py)
- [tests/asicworld/xfirrtl](tests/asicworld/xfirrtl)
- [tests/bram/generate_mk.py](tests/bram/generate_mk.py)
- [tests/common.mk](tests/common.mk)
- [tests/cxxrtl/generate_mk.py](tests/cxxrtl/generate_mk.py)
- [tests/fmt/generate_mk.py](tests/fmt/generate_mk.py)
- [tests/functional/.gitignore](tests/functional/.gitignore)
- [tests/functional/README.md](tests/functional/README.md)
- [tests/functional/conftest.py](tests/functional/conftest.py)
- [tests/functional/rkt_vcd.py](tests/functional/rkt_vcd.py)
- [tests/functional/rtlil_cells.py](tests/functional/rtlil_cells.py)
- [tests/functional/run-test.sh](tests/functional/run-test.sh)
- [tests/functional/smt_vcd.py](tests/functional/smt_vcd.py)
- [tests/functional/test_functional.py](tests/functional/test_functional.py)
- [tests/functional/vcd_harness.cc](tests/functional/vcd_harness.cc)
- [tests/gen_tests_makefile.py](tests/gen_tests_makefile.py)
- [tests/liberty/generate_mk.py](tests/liberty/generate_mk.py)
- [tests/memfile/generate_mk.py](tests/memfile/generate_mk.py)
- [tests/memlib/generate_mk.py](tests/memlib/generate_mk.py)
- [tests/memories/firrtl_938.v](tests/memories/firrtl_938.v)
- [tests/realmath/generate_mk.py](tests/realmath/generate_mk.py)
- [tests/rpc/generate_mk.py](tests/rpc/generate_mk.py)
- [tests/simple/xfirrtl](tests/simple/xfirrtl)
- [tests/svinterfaces/generate_mk.py](tests/svinterfaces/generate_mk.py)
- [tests/tools/autotest.sh](tests/tools/autotest.sh)
- [tests/xprop/generate_mk.py](tests/xprop/generate_mk.py)

</details>



The Yosys test infrastructure is a multi-tiered system designed to ensure the correctness of the synthesis engine, its frontends, backends, and architecture-specific passes. It ranges from low-level unit tests and functional equivalence checks to high-level integration tests that utilize external simulators like Icarus Verilog, Verilator, or Vivado XSIM.

## Overview of Test Organization

The test suite is primarily located in the `tests/` directory and is orchestrated by a combination of Makefiles and Python-based generator scripts [tests/Makefile:1-81]().

| Test Category | Location | Description |
|:---|:---|:---|
| **Integration/Regression** | `tests/[module_name]` | Directories containing Verilog/RTLIL source and `.ys` scripts. |
| **Architecture Tests** | `tests/arch/` | Target-specific tests for FPGAs (Xilinx, iCE40, ECP5, etc.). |
| **Functional Tests** | `tests/functional/` | Python/Pytest based tests for cell-level functional correctness. |
| **Autotest** | `tests/tools/autotest.sh` | A randomized simulation-based equivalence checker. |
| **Unit Tests** | `tests/unit/` | Tests for internal C++ kernel APIs. |

Sources: [tests/Makefile:18-81](), [tests/functional/test_functional.py:1-41]()

## The Makefile-Based Test Runner

The top-level `tests/Makefile` manages the execution of most test suites. It utilizes a dynamic generation mechanism where individual test directories contain a `generate_mk.py` script that produces a local `Makefile` tailored to the tests in 그 directory [tests/Makefile:85-98]().

### Makefile Generation Flow

The `gen_tests_makefile.py` utility provides the API for these generators [tests/gen_tests_makefile.py:1-15]().

1.  **Discovery**: The top-level Makefile iterates through `MK_TEST_DIRS` [tests/Makefile:19-81]().
2.  **Generation**: For each directory, `python3 generate_mk.py` is called to create a local `Makefile` [tests/Makefile:93-94]().
3.  **Execution**: The runner executes `make` within the subdirectories, capturing output in `.log` and `.err` files [tests/gen_tests_makefile.py:29-32]().

### Code-to-System Mapping: Makefile Generation
The following diagram shows how Python classes in `gen_tests_makefile.py` map to generated Makefile targets.

```mermaid
graph TD
    subgraph "Python Generator Space"
        A["generate_ys_test()"]
        B["generate_sv_test()"]
        C["generate_cmd_test()"]
        D["generate_autotest()"]
    end

    subgraph "Generated Makefile Space"
        TA["%.ys target"]
        TB["%.sv target"]
        TC["Custom shell target"]
        TD["autotest.sh target"]
    end

    A -->|emits| TA
    B -->|emits| TB
    C -->|emits| TC
    D -->|emits| TD

    TA -->|"$(YOSYS) -ql %.err %.ys"| Log["%.log"]
    TD -->|"autotest.sh -G ..."| Res["Simulation Result"]
```
Sources: [tests/gen_tests_makefile.py:28-64](), [tests/Makefile:93-94]()

## Autotest Infrastructure

`autotest.sh` is a critical tool for verifying the correctness of synthesis passes. It performs simulation-based equivalence checking between the original "reference" design and the "synthesized" design [tests/tools/autotest.sh:1-20]().

### Autotest Execution Flow

1.  **Testbench Generation**: The `test_autotb` pass is called to generate a Verilog testbench (`*_tb.v`) that provides random stimulus using a Xorshift128 PRNG [passes/tests/test_autotb.cc:86-100]().
2.  **Reference Simulation**: The original design is simulated using a Verilog simulator (defaulting to `iverilog`) to produce a reference output trace (`*_out_ref`) [tests/tools/autotest.sh:168-171]().
3.  **Synthesis**: Yosys runs a specified set of passes on the design (e.g., `hierarchy; proc; opt; fsm; memory;`) [tests/tools/autotest.sh:202-203]().
4.  **Gate-Level Simulation**: The synthesized netlist is simulated with the same testbench to produce `*_out_syn` [tests/tools/autotest.sh:178-181]().
5.  **Comparison**: The utility `cmp_tbdata` compares the two output traces. Any mismatch triggers a test failure [tests/tools/autotest.sh:183]().

Sources: [tests/tools/autotest.sh:145-213](), [passes/tests/test_autotb.cc:74-99]()

## Functional Tests

The functional test suite (`tests/functional/`) focuses on the mathematical and logical correctness of RTLIL cells. It uses `pytest` to orchestrate tests that compare Yosys's internal `sim` pass against other backends [tests/functional/test_functional.py:1-41]().

### Verification Backends
*   **CXXRTL**: Generates C++ code via `write_functional_cxx` and compares execution against `sim` [tests/functional/test_functional.py:43-57]().
*   **SMT2**: Converts the design to SMT-LIBv2 via `write_functional_smt2` and uses solvers like Z3 to verify properties [tests/functional/test_functional.py:58-75]().
*   **Rosette**: Targets the Rosette solver-aided language via `write_functional_rosette` [tests/functional/test_functional.py:76-91]().

### Data Flow: Functional Cell Verification
```mermaid
graph LR
    subgraph "Test Definition"
        Cell["BaseCell / BinaryCell"]
        Params["Parameters (A_WIDTH, etc.)"]
    end

    subgraph "Verification Pipeline"
        RTLIL["RTLIL File"]
        Y_Sim["yosys sim pass"]
        Backend["CXXRTL / SMT2 / Rosette"]
    end

    Cell -->|write_rtlil_file| RTLIL
    Params --> RTLIL
    RTLIL --> Y_Sim
    RTLIL --> Backend
    Y_Sim -->|Compare VCD| Match{Match?}
    Backend -->|Compare VCD| Match
```
Sources: [tests/functional/rtlil_cells.py:24-83](), [tests/functional/test_functional.py:43-57]()

## Adding New Tests

### Adding a Script-Based Test
1.  Create a new directory in `tests/`.
2.  Add Verilog (`.v`) or Yosys script (`.ys`) files.
3.  Create a `generate_mk.py` that calls `gen_tests_makefile.generate()`.
4.  Add the directory to `MK_TEST_DIRS` in `tests/Makefile`.

### Adding an Architecture Test
Architecture tests usually involve mapping to a specific technology library.
1.  Place tests in `tests/arch/[vendor]/`.
2.  Use `generate_mk.py` to define targets that run `synth_[vendor]` followed by `equiv_opt` or simulation verification [tests/arch/generate_mk.py:1-20]().

### Adding a Functional Cell Test
1.  Define a new cell class in `tests/functional/rtlil_cells.py` inheriting from `BaseCell` [tests/functional/rtlil_cells.py:24]().
2.  Add the cell to the parameterization in `tests/functional/test_functional.py`.

Sources: [tests/Makefile:19-81](), [tests/gen_tests_makefile.py:115-120](), [tests/functional/rtlil_cells.py:24-65]()

---

# Page: Developer Tools and Contributing

# Developer Tools and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs_report.yml](.github/ISSUE_TEMPLATE/docs_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/wheels/cibw_before_all.sh](.github/workflows/wheels/cibw_before_all.sh)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backends/rtlil/Makefile.inc](backends/rtlil/Makefile.inc)
- [backends/rtlil/rtlil_backend.cc](backends/rtlil/rtlil_backend.cc)
- [backends/rtlil/rtlil_backend.h](backends/rtlil/rtlil_backend.h)
- [docs/source/appendix/primer.rst](docs/source/appendix/primer.rst)
- [docs/source/using_yosys/bugpoint.rst](docs/source/using_yosys/bugpoint.rst)
- [docs/source/using_yosys/more_scripting/load_design.rst](docs/source/using_yosys/more_scripting/load_design.rst)
- [docs/source/using_yosys/synthesis/abc.rst](docs/source/using_yosys/synthesis/abc.rst)
- [docs/source/yosys_internals/extending_yosys/advanced_bugpoint.rst](docs/source/yosys_internals/extending_yosys/advanced_bugpoint.rst)
- [docs/source/yosys_internals/extending_yosys/contributing.rst](docs/source/yosys_internals/extending_yosys/contributing.rst)
- [docs/source/yosys_internals/extending_yosys/index.rst](docs/source/yosys_internals/extending_yosys/index.rst)
- [docs/source/yosys_internals/extending_yosys/test_suites.rst](docs/source/yosys_internals/extending_yosys/test_suites.rst)
- [examples/aiger/.gitignore](examples/aiger/.gitignore)
- [examples/aiger/README](examples/aiger/README)
- [examples/aiger/demo.sh](examples/aiger/demo.sh)
- [examples/aiger/demo.v](examples/aiger/demo.v)
- [examples/anlogic/build.sh](examples/anlogic/build.sh)
- [examples/basys3/run.sh](examples/basys3/run.sh)
- [examples/cmos/testbench.sh](examples/cmos/testbench.sh)
- [examples/cmos/testbench_digital.sh](examples/cmos/testbench_digital.sh)
- [examples/gowin/run.sh](examples/gowin/run.sh)
- [frontends/rtlil/.gitignore](frontends/rtlil/.gitignore)
- [frontends/rtlil/Makefile.inc](frontends/rtlil/Makefile.inc)
- [frontends/rtlil/rtlil_frontend.cc](frontends/rtlil/rtlil_frontend.cc)
- [passes/cmds/bugpoint.cc](passes/cmds/bugpoint.cc)
- [passes/cmds/check.cc](passes/cmds/check.cc)
- [passes/cmds/torder.cc](passes/cmds/torder.cc)
- [passes/equiv/Makefile.inc](passes/equiv/Makefile.inc)
- [passes/equiv/equiv.h](passes/equiv/equiv.h)
- [passes/equiv/equiv_add.cc](passes/equiv/equiv_add.cc)
- [passes/equiv/equiv_induct.cc](passes/equiv/equiv_induct.cc)
- [passes/equiv/equiv_make.cc](passes/equiv/equiv_make.cc)
- [passes/equiv/equiv_mark.cc](passes/equiv/equiv_mark.cc)
- [passes/equiv/equiv_miter.cc](passes/equiv/equiv_miter.cc)
- [passes/equiv/equiv_opt.cc](passes/equiv/equiv_opt.cc)
- [passes/equiv/equiv_purge.cc](passes/equiv/equiv_purge.cc)
- [passes/equiv/equiv_remove.cc](passes/equiv/equiv_remove.cc)
- [passes/equiv/equiv_simple.cc](passes/equiv/equiv_simple.cc)
- [passes/equiv/equiv_status.cc](passes/equiv/equiv_status.cc)
- [passes/equiv/equiv_struct.cc](passes/equiv/equiv_struct.cc)
- [passes/opt/muxpack.cc](passes/opt/muxpack.cc)
- [passes/opt/opt_lut.cc](passes/opt/opt_lut.cc)
- [passes/sat/qbfsat.cc](passes/sat/qbfsat.cc)
- [passes/sat/qbfsat.h](passes/sat/qbfsat.h)
- [passes/techmap/flowmap.cc](passes/techmap/flowmap.cc)
- [techlibs/common/cmp2lcu.v](techlibs/common/cmp2lcu.v)
- [techlibs/common/cmp2lut.v](techlibs/common/cmp2lut.v)
- [techlibs/common/gate2lut.v](techlibs/common/gate2lut.v)
- [tests/lut/check_map.ys](tests/lut/check_map.ys)
- [tests/lut/map_and.v](tests/lut/map_and.v)
- [tests/lut/map_cmp.v](tests/lut/map_cmp.v)
- [tests/lut/map_mux.v](tests/lut/map_mux.v)
- [tests/lut/map_not.v](tests/lut/map_not.v)
- [tests/lut/map_or.v](tests/lut/map_or.v)
- [tests/lut/map_xor.v](tests/lut/map_xor.v)
- [tests/lut/run-test.sh](tests/lut/run-test.sh)
- [tests/opt/opt_lut.ys](tests/opt/opt_lut.ys)
- [tests/rtlil/bug5424.ys](tests/rtlil/bug5424.ys)
- [tests/techmap/cmp2lcu.ys](tests/techmap/cmp2lcu.ys)
- [tests/various/constant_drive_conflict.ys](tests/various/constant_drive_conflict.ys)
- [tests/various/equiv_assume.ys](tests/various/equiv_assume.ys)
- [tests/various/equiv_make_make_assert.ys](tests/various/equiv_make_make_assert.ys)
- [tests/various/equiv_opt_multiclock.ys](tests/various/equiv_opt_multiclock.ys)
- [tests/various/equiv_opt_undef.ys](tests/various/equiv_opt_undef.ys)
- [tests/various/muxpack.v](tests/various/muxpack.v)
- [tests/various/muxpack.ys](tests/various/muxpack.ys)
- [tests/verilog/upto.ys](tests/verilog/upto.ys)

</details>



This page details the utilities and methodologies used by Yosys developers to debug, minimize, and verify designs, alongside guidelines for contributing to the codebase. Key tools include the `bugpoint` design minimizer, the `check` pass for design integrity, and the `equiv_*` suite for formal equivalence checking.

## Design Minimization with Bugpoint

The `bugpoint` command is a powerful utility for reducing a design that causes a Yosys crash or a specific error into a Minimal, Reproducible Example (MVCE). It works by iteratively removing parts of the design and re-running a provided script to check if the failure persists [passes/cmds/bugpoint.cc:47-52]().

### Implementation and Execution Model

The `BugpointPass` class manages the minimization loop. It creates a temporary RTLIL file of the current design and executes a child Yosys process [passes/cmds/bugpoint.cc:125-147]().

1.  **Selection**: The user can constrain what parts of the design are considered for removal using flags like `-modules`, `-cells`, `-ports`, and `-wires` [passes/cmds/bugpoint.cc:94-122]().
2.  **Execution**: It uses `run_command` to invoke the Yosys binary (defaulting to the current one) with a specific script or command [passes/cmds/bugpoint.cc:135-137]().
3.  **Verification**: The tool checks the return status of the child process and can grep the log or stderr for specific strings to ensure it is tracking the correct bug [passes/cmds/bugpoint.cc:149-177]().
4.  **Reduction**: If the failure is reproduced, the reduced design becomes the new baseline.

**Bugpoint Logic Flow**
```mermaid
graph TD
    Start["bugpoint command"] --> SaveDesign["dump_design (RTLIL)"]
    SaveDesign --> ExecChild["run_yosys (Child Process)"]
    ExecChild --> CheckStatus["Check Exit Status / Grep Log"]
    CheckStatus -- "Still Crashes" --> Reduce["Remove Cell/Wire/Module"]
    Reduce --> SaveDesign
    CheckStatus -- "Fixed" --> Rollback["Restore last known failing state"]
    Rollback --> Done["Final Minimized Design"]
```
Sources: [passes/cmds/bugpoint.cc:39-177](), [docs/source/using_yosys/bugpoint.rst:65-70]()

## Design Integrity and Visualization

### The `check` Pass
The `check` pass is used to identify obvious problems in the design before synthesis or formal verification. It identifies:
*   **Combinatorial loops**: Using `TopoSort` and `CircuitEdgesDatabase` [passes/cmds/check.cc:127-191]().
*   **Driver conflicts**: Wires with multiple conflicting drivers [passes/cmds/check.cc:46]().
*   **Undriven wires**: Used wires that lack a driver [passes/cmds/check.cc:47]().

### Visualization
The `show` command (utilizing the `dot` backend) visualizes the RTLIL netlist. It converts the design into a Graphviz DOT file. For complex logic like LUTs, the `opt_lut` worker can show stats by arity to help developers understand the mapping density [passes/opt/opt_lut.cc:74-104]().

Sources: [passes/cmds/check.cc:30-48](), [passes/opt/opt_lut.cc:37-104]()

## Equivalence Checking (equiv_*)

Yosys provides a suite of passes to prove that two versions of a design (e.g., "gold" and "gate") are functionally identical.

| Command | Purpose |
| :--- | :--- |
| `equiv_make` | Combines two modules into a single miter circuit with `$equiv` cells [passes/equiv/equiv_make.cc:27-36](). |
| `equiv_simple` | Uses SAT to prove equivalence of combinational cones [passes/equiv/equiv_simple.cc:27-61](). |
| `equiv_induct` | Proves equivalence using temporal induction for sequential circuits [passes/equiv/equiv_induct.cc:164-190](). |
| `equiv_status` | Reports the number of proven, unproven, and conflicting `$equiv` cells. |

### Data Flow in Equivalence Checking
The `EquivMakeWorker` clones both designs, renames signals with `_gold` and `_gate` suffixes, and inserts `$equiv` cells at corresponding output ports and wires [passes/equiv/equiv_make.cc:103-136]().

**Equivalence Proof Pipeline**
```mermaid
graph LR
    subgraph "equiv_make"
        G["Gold Module"] --> M["Miter Module"]
        S["Gate Module"] --> M
        M --> EQ["Insert $equiv Cells"]
    end
    subgraph "Solver Engine"
        EQ --> Simple["equiv_simple (SAT)"]
        Simple --> Induct["equiv_induct (Induction)"]
    end
    Induct --> Result["Proven / Failed"]
```
Sources: [passes/equiv/equiv_make.cc:103-136](), [passes/equiv/equiv_simple.cc:63-86](), [passes/equiv/equiv_induct.cc:164-180]()

## Contributing Guidelines

### Reporting Bugs
A high-quality bug report should include a Minimal, Complete, and Verifiable Example (MVCE). Developers are encouraged to use `bugpoint` to minimize their Verilog or RTLIL designs before submission [docs/source/yosys_internals/extending_yosys/contributing.rst:25-35]().

### Code Standards
*   **Clarity**: New additions are expected to be cleaner than legacy C-style code [docs/source/yosys_internals/extending_yosys/contributing.rst:191-201]().
*   **Verification**: All new features or bug fixes must include a test case in the `tests/` directory.
*   **Discussion**: Complex changes should be discussed on the Discourse forum or during the "Dev JF" (Jour Fixe) meetings [docs/source/yosys_internals/extending_yosys/contributing.rst:169-187]().

### Code Mapping: From Concept to Implementation

The following diagram maps high-level developer concepts to the specific C++ classes and files that implement them.

**Developer Tooling Map**
```mermaid
classDiagram
    class BugpointPass {
        <<passes/cmds/bugpoint.cc>>
        +run_yosys()
        +check_logfiles()
        +minimize()
    }
    class CheckPass {
        <<passes/cmds/check.cc>>
        +execute()
        +CircuitEdgesDatabase
    }
    class EquivMakeWorker {
        <<passes/equiv/equiv_make.cc>>
        +copy_to_equiv()
        +find_same_wires()
    }
    class EquivSimpleWorker {
        <<passes/equiv/equiv_simple.cc>>
        +init_iter()
        +ConeFinder
    }
    class QbfSatPass {
        <<passes/sat/qbfsat.cc>>
        +allconstify_inputs()
        +specialize()
    }

    BugpointPass --|> Pass
    CheckPass --|> Pass
    EquivSimpleWorker --|> EquivWorker
```
Sources: [passes/cmds/bugpoint.cc:39-40](), [passes/cmds/check.cc:30](), [passes/equiv/equiv_make.cc:27](), [passes/equiv/equiv_simple.cc:63](), [passes/sat/qbfsat.cc:35]()

---

# Page: Bundled Libraries

# Bundled Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ezsat/.gitignore](libs/ezsat/.gitignore)
- [libs/ezsat/Makefile](libs/ezsat/Makefile)
- [libs/ezsat/README](libs/ezsat/README)
- [libs/ezsat/demo_bit.cc](libs/ezsat/demo_bit.cc)
- [libs/ezsat/demo_cmp.cc](libs/ezsat/demo_cmp.cc)
- [libs/ezsat/demo_vec.cc](libs/ezsat/demo_vec.cc)
- [libs/ezsat/ezcmdline.cc](libs/ezsat/ezcmdline.cc)
- [libs/ezsat/ezcmdline.h](libs/ezsat/ezcmdline.h)
- [libs/ezsat/ezminisat.cc](libs/ezsat/ezminisat.cc)
- [libs/ezsat/ezminisat.h](libs/ezsat/ezminisat.h)
- [libs/ezsat/ezsat.cc](libs/ezsat/ezsat.cc)
- [libs/ezsat/ezsat.h](libs/ezsat/ezsat.h)
- [libs/ezsat/puzzle3d.cc](libs/ezsat/puzzle3d.cc)
- [libs/ezsat/puzzle3d.scad](libs/ezsat/puzzle3d.scad)
- [libs/ezsat/testbench.cc](libs/ezsat/testbench.cc)
- [libs/sha1/sha1.cpp](libs/sha1/sha1.cpp)
- [libs/sha1/sha1.h](libs/sha1/sha1.h)
- [libs/subcircuit/.gitignore](libs/subcircuit/.gitignore)
- [libs/subcircuit/Makefile](libs/subcircuit/Makefile)
- [libs/subcircuit/README](libs/subcircuit/README)
- [libs/subcircuit/scshell.cc](libs/subcircuit/scshell.cc)
- [libs/subcircuit/subcircuit.cc](libs/subcircuit/subcircuit.cc)
- [libs/subcircuit/subcircuit.h](libs/subcircuit/subcircuit.h)
- [libs/subcircuit/test_mine.txt](libs/subcircuit/test_mine.txt)
- [passes/sat/Makefile.inc](passes/sat/Makefile.inc)
- [passes/sat/example.v](passes/sat/example.v)
- [passes/sat/example.ys](passes/sat/example.ys)
- [passes/sat/synthprop.cc](passes/sat/synthprop.cc)

</details>



Yosys bundles several third-party and internal libraries to provide core functionality without requiring extensive external dependencies. These libraries range from logic solvers and subgraph isomorphism engines to utility functions for hashing and JSON parsing.

### Code-to-System Mapping

The following diagram maps high-level library functions to their respective code entities and file locations.

**Library Entity Map**
```mermaid
graph TD
    subgraph "SAT Solving"
        EZ["ezSAT (Abstraction Layer)"] --> EZ_H["libs/ezsat/ezsat.h"]
        EZ --> MS["MiniSAT (DPLL Solver)"]
        MS --> MS_S["libs/minisat/Solver.h"]
    end

    subgraph "Logic & Search"
        SC["SubCircuit (Isomorphism)"] --> SC_H["libs/subcircuit/subcircuit.h"]
        BI["BigInteger (Arithmetic)"] --> BI_F["libs/bigint/"]
    end

    subgraph "Utilities"
        SHA["SHA1 (Hashing)"] --> SHA_H["libs/sha1/sha1.h"]
        JSON["json11 (JSON Parser)"] --> JSON_F["libs/json11/"]
        FST["FST (Waveform)"] --> FST_F["libs/fst/"]
    end

    YOSYS["Yosys Kernel/Passes"] --> EZ
    YOSYS --> SC
    YOSYS --> SHA
```
**Sources:** [libs/ezsat/ezsat.h:30-46](), [libs/subcircuit/subcircuit.h:21-35](), [libs/sha1/sha1.h:28-51]()

---

## SAT and Logic Libraries

Yosys relies heavily on Boolean Satisfiability (SAT) solvers for formal verification, equivalence checking, and certain optimization passes (like `share`). 

### ezSAT and MiniSAT
`ezSAT` is an internal abstraction layer developed for Yosys that simplifies the generation of Conjunctive Normal Form (CNF) from high-level logical expressions. It provides a C++ API for defining variables and gates (`AND`, `OR`, `XOR`, etc.) and automatically handles the mapping to the underlying SAT solver.

- **ezSAT**: Manages a cache of expressions and literals to avoid redundant CNF clauses [libs/ezsat/ezsat.cc:57-61]().
- **ezMiniSAT**: A specialized implementation of `ezSAT` that interfaces directly with the bundled **MiniSAT** solver [libs/ezsat/ezminisat.h:38-69]().
- **ezCmdlineSAT**: Allows Yosys to use external SAT solvers by emitting DIMACS files and parsing the standard output [libs/ezsat/ezcmdline.cc:10-92]().

For details on SAT integration, see [SAT and Logic Libraries](#10.1).

**Sources:** [libs/ezsat/ezsat.h:30-46](), [libs/ezsat/ezminisat.cc:43-50](), [libs/ezsat/ezcmdline.cc:12-16]()

---

## Utility Libraries

Beyond logic solvers, Yosys bundles several specialized utilities for design manipulation and data handling.

### SubCircuit
The `SubCircuit` library implements the Ullmann Subgraph Isomorphism algorithm [libs/subcircuit/subcircuit.cc:2-4](). It is primarily used by the `extract` pass to find specific circuit patterns (like DSP slices or ALU blocks) within a larger netlist.

### Data Formats and Hashing
- **SHA1**: A public domain C++ implementation of the SHA-1 hashing algorithm, used for generating unique identifiers and checking file integrity [libs/sha1/sha1.h:28-51]().
- **json11**: A tiny JSON library for C++11, used for parsing configuration files and exporting design metadata.
- **FST (Fast Signal Trace)**: Used for handling simulation traces, particularly in the `sim` pass and `CXXRTL` backend.

### BigInteger
Provides arbitrary-precision arithmetic support, which is essential for constant folding and RTLIL signal evaluations involving widths greater than 64 bits.

For details on these utilities, see [Utility Libraries](#10.2).

**Sources:** [libs/subcircuit/subcircuit.cc:61-97](), [libs/sha1/sha1.cpp:36-39](), [libs/sha1/sha1.h:31-35]()

---

## Library Integration Flow

The following diagram illustrates how the bundled libraries interact with the Yosys pass system.

**Library Integration Architecture**
```mermaid
flowchart LR
    subgraph "Yosys Passes"
        P_SAT["sat pass"]
        P_EXT["extract pass"]
        P_SIM["sim pass"]
    end

    subgraph "Bundled Libs"
        EZ["ezMiniSAT"]
        SC["SubCircuit"]
        FST["FST Lib"]
    end

    P_SAT -->|"calls solver()"| EZ
    P_EXT -->|"uses Graph::createNode"| SC
    P_SIM -->|"writes traces"| FST
    
    EZ -->|"adds clauses"| MS["MiniSAT"]
```
**Sources:** [libs/ezsat/ezminisat.cc:102-120](), [libs/subcircuit/subcircuit.cc:108-119](), [passes/sat/Makefile.inc:2-10]()

---

# Page: SAT and Logic Libraries

# SAT and Logic Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/rpc/Makefile.inc](frontends/rpc/Makefile.inc)
- [libs/ezsat/.gitignore](libs/ezsat/.gitignore)
- [libs/ezsat/Makefile](libs/ezsat/Makefile)
- [libs/ezsat/README](libs/ezsat/README)
- [libs/ezsat/demo_bit.cc](libs/ezsat/demo_bit.cc)
- [libs/ezsat/demo_cmp.cc](libs/ezsat/demo_cmp.cc)
- [libs/ezsat/demo_vec.cc](libs/ezsat/demo_vec.cc)
- [libs/ezsat/ezcmdline.cc](libs/ezsat/ezcmdline.cc)
- [libs/ezsat/ezcmdline.h](libs/ezsat/ezcmdline.h)
- [libs/ezsat/ezminisat.cc](libs/ezsat/ezminisat.cc)
- [libs/ezsat/ezminisat.h](libs/ezsat/ezminisat.h)
- [libs/ezsat/ezsat.cc](libs/ezsat/ezsat.cc)
- [libs/ezsat/ezsat.h](libs/ezsat/ezsat.h)
- [libs/ezsat/puzzle3d.cc](libs/ezsat/puzzle3d.cc)
- [libs/ezsat/puzzle3d.scad](libs/ezsat/puzzle3d.scad)
- [libs/ezsat/testbench.cc](libs/ezsat/testbench.cc)
- [libs/minisat/00_PATCH_no_fpu_control.patch](libs/minisat/00_PATCH_no_fpu_control.patch)
- [libs/minisat/00_PATCH_typofixes.patch](libs/minisat/00_PATCH_typofixes.patch)
- [libs/minisat/00_PATCH_warnings.patch](libs/minisat/00_PATCH_warnings.patch)
- [libs/minisat/00_PATCH_wasm.patch](libs/minisat/00_PATCH_wasm.patch)
- [libs/minisat/00_UPDATE.sh](libs/minisat/00_UPDATE.sh)
- [libs/minisat/Options.cc](libs/minisat/Options.cc)
- [libs/minisat/SimpSolver.cc](libs/minisat/SimpSolver.cc)
- [libs/minisat/Solver.cc](libs/minisat/Solver.cc)
- [libs/minisat/System.cc](libs/minisat/System.cc)
- [libs/minisat/System.h](libs/minisat/System.h)
- [passes/sat/Makefile.inc](passes/sat/Makefile.inc)
- [passes/sat/example.v](passes/sat/example.v)
- [passes/sat/example.ys](passes/sat/example.ys)
- [passes/sat/synthprop.cc](passes/sat/synthprop.cc)

</details>



Yosys provides a robust infrastructure for SAT-based formal verification and logic analysis. This system is built upon two primary bundled libraries: **ezSAT**, which provides a high-level abstraction for Boolean expressions and CNF generation, and **MiniSAT**, a high-performance DPLL-based SAT solver. These libraries are integrated into the Yosys kernel and are utilized by various passes such as `sat`, `miter`, and `equiv`.

## ezSAT: High-Level SAT Abstraction

`ezSAT` is a CNF generator and SAT solver abstraction layer designed to simplify the process of translating complex logic into SAT problems [libs/ezsat/ezsat.h:2-18](). It manages a database of literals and expressions, performing basic constant folding and structural hashing to reduce the complexity of the generated Conjunctive Normal Form (CNF).

### Key Data Structures and Representation

In `ezSAT`, every logical entity (terminal or non-terminal) is represented by an integer token:
*   **0**: Unused/Invalid [libs/ezsat/ezsat.h:34-36]().
*   **Positive Integers**: Literals (Variables). `1` is reserved for `CONST_TRUE` and `2` for `CONST_FALSE` [libs/ezsat/ezsat.cc:29-30]().
*   **Negative Integers**: Expressions. These map to an operator ID and a list of arguments [libs/ezsat/ezsat.h:40-42]().

### Logic Construction and Optimization
The `ezSAT` class provides methods to build expressions using standard logic gates:
*   **Literal Management**: `literal()` and `frozen_literal()` create new SAT variables. Frozen literals are protected from being eliminated by the solver's simplification engine [libs/ezsat/ezsat.cc:80-107]().
*   **Expression API**: Functions like `AND()`, `OR()`, `XOR()`, and `ITE()` (If-Then-Else) allow for high-level logic construction [libs/ezsat/ezsat.h:205-212]().
*   **Structural Hashing**: The `expressionsCache` ensures that identical logical sub-trees are mapped to the same internal ID, providing automatic sub-expression sharing [libs/ezsat/ezsat.cc:208-214]().
*   **Constant Folding**: Basic optimizations are performed during expression construction (e.g., `AND(x, CONST_TRUE)` returns `x`) [libs/ezsat/ezsat.cc:133-142]().

### Code Entity Mapping: ezSAT Logic Construction

The following diagram illustrates how high-level C++ calls in Yosys passes translate to internal `ezSAT` state.

Title: ezSAT Expression to CNF Data Flow
```mermaid
graph TD
    subgraph "Pass Space"
        P1["sat_pass.cc"] -- "ezsat->AND(a, b)" --> E1["ezSAT::expression()"]
    end

    subgraph "ezSAT Internal Space"
        E1 --> H1["addhash()"]
        H1 --> EC["expressionsCache<br/>(std::map)"]
        EC -- "Miss" --> EL["expressions<br/>(std::vector)"]
        EL -- "Negative ID" --> B1["ezSAT::bind()"]
    end

    subgraph "CNF Generation"
        B1 --> BC["bind_cnf_and()"]
        BC --> AC["add_clause()"]
        AC --> CL["cnfClauses<br/>(std::vector<std::vector<int>>)"]
    end
```
Sources: [libs/ezsat/ezsat.h:51-75](), [libs/ezsat/ezsat.cc:117-154](), [libs/ezsat/ezsat.cc:205-223]()

---

## MiniSAT Integration

Yosys bundles **MiniSAT**, a DPLL solver known for its efficiency and minimal codebase [libs/minisat/00_UPDATE.sh:4](). The integration is handled via `ezMiniSAT`, which inherits from `ezSAT` and implements the virtual `solver()` method to bridge the CNF representation with the MiniSAT engine [libs/ezsat/ezminisat.h:38-69]().

### ezMiniSAT Implementation Details
*   **Solver Selection**: By default, Yosys uses `Minisat::SimpSolver`, which includes a preprocessing step to eliminate redundant variables [libs/ezsat/ezminisat.h:41-46]().
*   **Incremental Solving**: `ezMiniSAT` supports incremental SAT, allowing the solver to retain state between multiple `solve()` calls. This is critical for temporal induction and sequential SAT [libs/ezsat/ezminisat.h:25]().
*   **Timeout Handling**: It implements a timeout mechanism using `alarm()` and `SIGALRM` to interrupt the solver if it exceeds a specified time limit [libs/ezsat/ezminisat.cc:88-100]().
*   **Variable Mapping**: The `minisatVars` vector maintains the mapping between `ezSAT` literal IDs and the underlying `Minisat::Var` objects [libs/ezsat/ezminisat.cc:47]().

### Code Entity Mapping: ezMiniSAT to MiniSAT Solver

This diagram shows the relationship between the Yosys abstraction and the third-party solver library.

Title: ezMiniSAT to MiniSAT Solver Bridge
```mermaid
graph TD
    subgraph "ezMiniSAT (libs/ezsat/ezminisat.cc)"
        MS["ezMiniSAT::solver()"]
        CV["minisatVars<br/>(std::vector<int>)"]
        FC["consumeCnf()"]
    end

    subgraph "MiniSAT (libs/minisat/Solver.h)"
        S1["Minisat::Solver"]
        NV["newVar()"]
        AC["addClause()"]
        SL["solve(assumps)"]
    end

    MS -- "1. Sync Variables" --> NV
    NV -- "Update Map" --> CV
    MS -- "2. Push CNF" --> AC
    FC -- "Extract Clauses" --> MS
    MS -- "3. Execute" --> SL
```
Sources: [libs/ezsat/ezminisat.cc:102-143](), [libs/ezsat/ezminisat.cc:150-167](), [libs/ezsat/ezminisat.cc:204-205]()

---

## SAT Integration in Yosys Passes

The SAT infrastructure is used extensively across Yosys for formal verification and optimization.

### Common SAT-based Passes
*   **`sat`**: Performs Bounded Model Checking (BMC) and temporal induction on the current design [passes/sat/Makefile.inc:2]().
*   **`miter`**: Generates a miter circuit for two modules, used to check for equivalence by proving the miter output is always zero [passes/sat/Makefile.inc:8]().
*   **`equiv_*`**: A suite of passes for formal equivalence checking between different versions of a design [passes/sat/Makefile.inc:19]().
*   **`synthprop`**: Synthesizes SVA properties into logic that can be fed into the SAT engine [passes/sat/synthprop.cc:181-182]().

### Sequential SAT Flow
When performing sequential SAT (e.g., `sat -seq <N>`), Yosys unrolls the design's transition relation for $N$ time steps. Each time step is translated into a set of `ezSAT` expressions, and the state variables are linked between steps [passes/sat/example.ys:10-13]().

### Summary Table: SAT Libraries Components

| Component | File(s) | Role |
|:---|:---|:---|
| `ezSAT` | `ezsat.h`, `ezsat.cc` | Base class for CNF generation and logic management. |
| `ezMiniSAT` | `ezminisat.h`, `ezminisat.cc` | Wrapper for the MiniSAT solver backend. |
| `ezCmdlineSAT` | `ezcmdline.h`, `ezcmdline.cc` | Interface for calling external SAT solvers via shell. |
| `MiniSAT` | `libs/minisat/*` | Bundled DPLL solver source code. |
| `synthprop` | `passes/sat/synthprop.cc` | Pass to convert assertions to synthesizable logic. |

Sources: [libs/ezsat/ezsat.h:30-31](), [libs/ezsat/ezminisat.h:38](), [libs/ezsat/ezcmdline.h:31](), [passes/sat/synthprop.cc:181](), [libs/minisat/00_UPDATE.sh:1-21]()

---

# Page: Utility Libraries

# Utility Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/fst/00_PATCH_i386_endian.patch](libs/fst/00_PATCH_i386_endian.patch)
- [libs/fst/00_PATCH_strict_alignment.patch](libs/fst/00_PATCH_strict_alignment.patch)
- [libs/fst/00_PATCH_win_io.patch](libs/fst/00_PATCH_win_io.patch)
- [libs/fst/00_PATCH_win_zlib.patch](libs/fst/00_PATCH_win_zlib.patch)
- [libs/fst/00_PATCH_wx_len_overread.patch](libs/fst/00_PATCH_wx_len_overread.patch)
- [libs/fst/00_UPDATE.sh](libs/fst/00_UPDATE.sh)
- [libs/fst/block_format.txt](libs/fst/block_format.txt)
- [libs/fst/config.h](libs/fst/config.h)
- [libs/fst/fastlz.cc](libs/fst/fastlz.cc)
- [libs/fst/fastlz.h](libs/fst/fastlz.h)
- [libs/fst/fst_win_unistd.h](libs/fst/fst_win_unistd.h)
- [libs/fst/fstapi.cc](libs/fst/fstapi.cc)
- [libs/fst/fstapi.h](libs/fst/fstapi.h)
- [libs/fst/lz4.cc](libs/fst/lz4.cc)
- [libs/fst/lz4.h](libs/fst/lz4.h)
- [libs/sha1/sha1.cpp](libs/sha1/sha1.cpp)
- [libs/sha1/sha1.h](libs/sha1/sha1.h)
- [libs/subcircuit/.gitignore](libs/subcircuit/.gitignore)
- [libs/subcircuit/Makefile](libs/subcircuit/Makefile)
- [libs/subcircuit/README](libs/subcircuit/README)
- [libs/subcircuit/scshell.cc](libs/subcircuit/scshell.cc)
- [libs/subcircuit/subcircuit.cc](libs/subcircuit/subcircuit.cc)
- [libs/subcircuit/subcircuit.h](libs/subcircuit/subcircuit.h)
- [libs/subcircuit/test_mine.txt](libs/subcircuit/test_mine.txt)

</details>



Yosys bundles several third-party and internal utility libraries to support specialized tasks such as subgraph isomorphism for circuit extraction, arbitrary-precision arithmetic, high-performance simulation tracing, and data serialization. These libraries are located primarily in the `libs/` directory.

## SubCircuit (Subgraph Isomorphism)

The `SubCircuit` library implements a modified version of the **Ullmann Subgraph Isomorphism** algorithm specifically optimized for coarse-grain logic networks [libs/subcircuit/subcircuit.cc:2-3](). It is the primary engine behind the Yosys `extract` pass, allowing Yosys to identify subgraphs in a design (the "haystack") that match a specific pattern (the "needle") [libs/subcircuit/README:11-16]().

### Key Features
* **Attributed Hypergraphs**: Nodes represent logic cells with types and ports; hyperedges represent signals [libs/subcircuit/README:43-50]().
* **Port Width Matching**: Supports matching where needle ports are larger than haystack ports (e.g., a 32-bit adder needle matching a 16-bit adder in the design) [libs/subcircuit/README:60-64]().
* **Port Swapping**: Handles commutative operations by allowing permutations of ports during matching [libs/subcircuit/README:65-67]().
* **Constant Support**: Explicit support for matching constant signals without requiring dedicated constant driver nodes [libs/subcircuit/README:87-88]().
* **Frequent Subcircuit Mining**: Includes an algorithm to find repeated patterns within a single large circuit [libs/subcircuit/README:92-93]().

### Data Structures and Flow

The core logic is divided between the `Graph` class (data representation) and the `Solver` class (isomorphism logic).

| Class | Role |
| :--- | :--- |
| `SubCircuit::Graph` | Stores nodes, ports, and hyperedge connections [libs/subcircuit/subcircuit.h:33-74](). |
| `SubCircuit::Solver` | Configures matching rules (compatible types, swappable ports) and executes the search [libs/subcircuit/subcircuit.h:92-152](). |
| `SubCircuit::Result` | Container for a single match, mapping needle node IDs to haystack node IDs [libs/subcircuit/subcircuit.h:100-103](). |

### Code Entity Space: SubCircuit Graph Construction

The following diagram shows how the `Graph` class organizes circuit data into its internal structures.

**Diagram: SubCircuit Graph Entity Relationships**
```mermaid
graph TD
    subgraph "SubCircuit::Graph [libs/subcircuit/subcircuit.h:33]"
        G_NODES["nodes (vector<Node>)"]
        G_EDGES["edges (vector<Edge>)"]
        G_MAP["nodeMap (map<string, int>)"]
    end

    subgraph "Node Structure [libs/subcircuit/subcircuit.h:61]"
        N_ID["nodeId / typeId"]
        N_PORTS["ports (vector<Port>)"]
    end

    subgraph "Port & Bit [libs/subcircuit/subcircuit.h:49-59]"
        P_BITS["bits (vector<PortBit>)"]
        PB_EDGE["edgeIdx (int)"]
    end

    G_NODES --> N_ID
    G_NODES --> N_PORTS
    N_PORTS --> P_BITS
    P_BITS --> PB_EDGE
    PB_EDGE -. "References" .-> G_EDGES
    G_MAP -. "Lookups" .-> G_NODES
```
**Sources:** [libs/subcircuit/subcircuit.h:33-90](), [libs/subcircuit/subcircuit.cc:108-143]()

## FST (Fast Signal Trace)

The `FST` library provides a high-performance API for reading and writing Fast Signal Trace files, which are the primary output format for Yosys simulation passes (like `sim` and `cxxrtl`). FST is a block-based, compressed format designed as a more efficient alternative to VCD [libs/fst/fstapi.cc:89-105]().

### Implementation Details
* **Compression**: Supports `ZLIB`, `FASTLZ`, and `LZ4` compression for signal data [libs/fst/fstapi.h:50-55]().
* **Block Structure**: Data is organized into blocks such as `FST_BL_HDR` (header), `FST_BL_VCDATA` (value change data), and `FST_BL_HIER` (hierarchy) [libs/fst/fstapi.h:68-82]().
* **Parallel Writing**: Includes optional support for parallelizing the writer via `pthreads` [libs/fst/fstapi.cc:36-55]().

### Code Entity Space: FST API Types

**Diagram: FST Type Hierarchy**
```mermaid
graph LR
    subgraph "Handles [libs/fst/fstapi.h:47]"
        H_FST["fstHandle"]
        H_ENUM["fstEnumHandle"]
    end

    subgraph "Metadata Enums [libs/fst/fstapi.h:84-175]"
        E_SCOPE["fstScopeType (Module, Task, etc.)"]
        E_VAR["fstVarType (Wire, Reg, Integer, etc.)"]
        E_DIR["fstVarDir (Input, Output, Inout)"]
    end

    subgraph "Block Types [libs/fst/fstapi.h:68]"
        B_VCD["FST_BL_VCDATA"]
        B_HIER["FST_BL_HIER"]
        B_GEOM["FST_BL_GEOM"]
    end
```
**Sources:** [libs/fst/fstapi.h:47-175](), [libs/fst/fstapi.cc:144-162]()

## SHA1

Yosys includes a public domain C++ implementation of the SHA-1 hashing algorithm. This is used internally for generating unique identifiers for design states, cache keys, and verifying file integrity.

### Key Functions
* `SHA1::update(const std::string &s)`: Adds data to the current hash context [libs/sha1/sha1.h:32]().
* `SHA1::final()`: Computes the final hex string digest and resets the context [libs/sha1/sha1.h:34]().
* `SHA1::from_file(const std::string &filename)`: Static utility to compute the SHA-1 of an entire file [libs/sha1/sha1.h:35]().

**Sources:** [libs/sha1/sha1.h:28-53](), [libs/sha1/sha1.cpp:36-111]()

## BigInteger and json11

Yosys relies on two additional critical utilities for data handling:

### BigInteger
Used for arbitrary-precision arithmetic during constant folding and RTLIL signal evaluation. This allows Yosys to handle hardware signals of arbitrary bit-widths (e.g., 1024-bit integers) without overflow issues inherent in standard C++ types.

### json11
A tiny JSON library for C++11 used for:
* Exporting design statistics and netlists via the `write_json` backend.
* Reading configuration files for certain technology mapping passes.
* Interfacing with external tools that consume JSON-formatted design data.

## Summary of Bundled Libraries

| Library | Directory | Purpose |
| :--- | :--- | :--- |
| **SubCircuit** | `libs/subcircuit/` | Subgraph isomorphism for cell extraction and mining [libs/subcircuit/README:6-7](). |
| **FST** | `libs/fst/` | High-performance simulation trace format (Writer/Reader API) [libs/fst/fstapi.h:25-27](). |
| **SHA1** | `libs/sha1/` | Cryptographic hashing for IDs and verification [libs/sha1/sha1.h:28-29](). |
| **json11** | `libs/json11/` | JSON parsing and serialization. |
| **BigInteger** | (Kernel) | Arbitrary-precision math for wide RTL signals. |

**Sources:** [libs/subcircuit/subcircuit.h:1-20](), [libs/fst/fstapi.h:1-23](), [libs/sha1/sha1.h:1-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.md](README.md)
- [backends/aiger/xaiger.cc](backends/aiger/xaiger.cc)
- [backends/btor/btor.cc](backends/btor/btor.cc)
- [backends/btor/test_cells.sh](backends/btor/test_cells.sh)
- [backends/cxxrtl/cxxrtl_backend.cc](backends/cxxrtl/cxxrtl_backend.cc)
- [backends/cxxrtl/runtime/README.txt](backends/cxxrtl/runtime/README.txt)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.cc](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.cc)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.h](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h)
- [backends/smt2/Makefile.inc](backends/smt2/Makefile.inc)
- [backends/smt2/smt2.cc](backends/smt2/smt2.cc)
- [backends/smt2/smtbmc.py](backends/smt2/smtbmc.py)
- [backends/smt2/smtbmc_incremental.py](backends/smt2/smtbmc_incremental.py)
- [backends/smt2/smtio.py](backends/smt2/smtio.py)
- [backends/smt2/witness.py](backends/smt2/witness.py)
- [backends/smt2/ywio.py](backends/smt2/ywio.py)
- [backends/smv/smv.cc](backends/smv/smv.cc)
- [backends/smv/test_cells.sh](backends/smv/test_cells.sh)
- [backends/verilog/verilog_backend.cc](backends/verilog/verilog_backend.cc)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [examples/smtbmc/.gitignore](examples/smtbmc/.gitignore)
- [examples/smtbmc/Makefile](examples/smtbmc/Makefile)
- [examples/smtbmc/demo1.v](examples/smtbmc/demo1.v)
- [examples/smtbmc/demo2.v](examples/smtbmc/demo2.v)
- [examples/smtbmc/demo6.v](examples/smtbmc/demo6.v)
- [examples/smtbmc/demo7.v](examples/smtbmc/demo7.v)
- [examples/smtbmc/demo8.v](examples/smtbmc/demo8.v)
- [frontends/aiger/Makefile.inc](frontends/aiger/Makefile.inc)
- [frontends/aiger/aigerparse.cc](frontends/aiger/aigerparse.cc)
- [frontends/aiger/aigerparse.h](frontends/aiger/aigerparse.h)
- [frontends/ast/ast.cc](frontends/ast/ast.cc)
- [frontends/ast/ast.h](frontends/ast/ast.h)
- [frontends/ast/genrtlil.cc](frontends/ast/genrtlil.cc)
- [frontends/ast/simplify.cc](frontends/ast/simplify.cc)
- [frontends/verilog/const2ast.cc](frontends/verilog/const2ast.cc)
- [frontends/verilog/preproc.cc](frontends/verilog/preproc.cc)
- [frontends/verilog/preproc.h](frontends/verilog/preproc.h)
- [frontends/verilog/verilog_frontend.cc](frontends/verilog/verilog_frontend.cc)
- [frontends/verilog/verilog_frontend.h](frontends/verilog/verilog_frontend.h)
- [frontends/verilog/verilog_lexer.l](frontends/verilog/verilog_lexer.l)
- [frontends/verilog/verilog_parser.y](frontends/verilog/verilog_parser.y)
- [kernel/celledges.cc](kernel/celledges.cc)
- [kernel/celledges.h](kernel/celledges.h)
- [kernel/celltypes.h](kernel/celltypes.h)
- [kernel/consteval.h](kernel/consteval.h)
- [kernel/constids.inc](kernel/constids.inc)
- [kernel/driver.cc](kernel/driver.cc)
- [kernel/fmt.cc](kernel/fmt.cc)
- [kernel/fmt.h](kernel/fmt.h)
- [kernel/json.cc](kernel/json.cc)
- [kernel/json.h](kernel/json.h)
- [kernel/log.cc](kernel/log.cc)
- [kernel/log.h](kernel/log.h)
- [kernel/modtools.h](kernel/modtools.h)
- [kernel/newcelltypes.h](kernel/newcelltypes.h)
- [kernel/register.cc](kernel/register.cc)
- [kernel/register.h](kernel/register.h)
- [kernel/rtlil.cc](kernel/rtlil.cc)
- [kernel/rtlil.h](kernel/rtlil.h)
- [kernel/satgen.cc](kernel/satgen.cc)
- [kernel/satgen.h](kernel/satgen.h)
- [kernel/timinginfo.h](kernel/timinginfo.h)
- [kernel/yosys.cc](kernel/yosys.cc)
- [kernel/yosys.h](kernel/yosys.h)
- [passes/cmds/design.cc](passes/cmds/design.cc)
- [passes/cmds/logger.cc](passes/cmds/logger.cc)
- [passes/cmds/portarcs.cc](passes/cmds/portarcs.cc)
- [passes/cmds/select.cc](passes/cmds/select.cc)
- [passes/cmds/sta.cc](passes/cmds/sta.cc)
- [passes/cmds/write_file.cc](passes/cmds/write_file.cc)
- [passes/hierarchy/hierarchy.cc](passes/hierarchy/hierarchy.cc)
- [passes/memory/memory_share.cc](passes/memory/memory_share.cc)
- [passes/opt/opt_expr.cc](passes/opt/opt_expr.cc)
- [passes/opt/pmux2shiftx.cc](passes/opt/pmux2shiftx.cc)
- [passes/opt/share.cc](passes/opt/share.cc)
- [passes/opt/wreduce.cc](passes/opt/wreduce.cc)
- [passes/sat/eval.cc](passes/sat/eval.cc)
- [passes/sat/freduce.cc](passes/sat/freduce.cc)
- [passes/sat/sat.cc](passes/sat/sat.cc)
- [passes/techmap/abc.cc](passes/techmap/abc.cc)
- [passes/techmap/abc9.cc](passes/techmap/abc9.cc)
- [passes/techmap/abc9_exe.cc](passes/techmap/abc9_exe.cc)
- [passes/techmap/abc9_ops.cc](passes/techmap/abc9_ops.cc)
- [passes/techmap/abc_new.cc](passes/techmap/abc_new.cc)
- [passes/techmap/liberty_cache.h](passes/techmap/liberty_cache.h)
- [passes/techmap/simplemap.cc](passes/techmap/simplemap.cc)
- [passes/techmap/simplemap.h](passes/techmap/simplemap.h)
- [passes/techmap/techmap.cc](passes/techmap/techmap.cc)
- [passes/tests/test_cell.cc](passes/tests/test_cell.cc)
- [techlibs/common/.gitignore](techlibs/common/.gitignore)
- [techlibs/common/cellhelp.py](techlibs/common/cellhelp.py)
- [techlibs/common/gen_fine_ffs.py](techlibs/common/gen_fine_ffs.py)
- [techlibs/common/simcells.v](techlibs/common/simcells.v)
- [techlibs/common/simlib.v](techlibs/common/simlib.v)
- [techlibs/common/techmap.v](techlibs/common/techmap.v)
- [techlibs/xilinx/abc9_model.v](techlibs/xilinx/abc9_model.v)
- [techlibs/xilinx/cells_sim.v](techlibs/xilinx/cells_sim.v)
- [techlibs/xilinx/cells_xtra.py](techlibs/xilinx/cells_xtra.py)
- [techlibs/xilinx/cells_xtra.v](techlibs/xilinx/cells_xtra.v)
- [tests/arch/xilinx/bug1480.ys](tests/arch/xilinx/bug1480.ys)
- [tests/cxxrtl/.gitignore](tests/cxxrtl/.gitignore)
- [tests/cxxrtl/test_value.cc](tests/cxxrtl/test_value.cc)
- [tests/cxxrtl/test_value_fuzz.cc](tests/cxxrtl/test_value_fuzz.cc)
- [tests/fmt/always_comb.v](tests/fmt/always_comb.v)
- [tests/fmt/always_comb_tb.cc](tests/fmt/always_comb_tb.cc)
- [tests/fmt/always_comb_tb.v](tests/fmt/always_comb_tb.v)
- [tests/fmt/always_full.v](tests/fmt/always_full.v)
- [tests/fmt/always_full_tb.cc](tests/fmt/always_full_tb.cc)
- [tests/fmt/always_full_tb.v](tests/fmt/always_full_tb.v)
- [tests/fmt/display_lm.v](tests/fmt/display_lm.v)
- [tests/fmt/display_lm_tb.cc](tests/fmt/display_lm_tb.cc)
- [tests/opt/opt_expr_cmp.v](tests/opt/opt_expr_cmp.v)
- [tests/opt/opt_expr_cmp.ys](tests/opt/opt_expr_cmp.ys)
- [tests/simple_abc9/abc9.v](tests/simple_abc9/abc9.v)
- [tests/techmap/xaiger2-5169.ys](tests/techmap/xaiger2-5169.ys)
- [tests/unit/kernel/modindexTest.cc](tests/unit/kernel/modindexTest.cc)
- [tests/various/pmux2shiftx.v](tests/various/pmux2shiftx.v)
- [tests/various/pmux2shiftx.ys](tests/various/pmux2shiftx.ys)
- [tests/various/sta.ys](tests/various/sta.ys)
- [tests/verilog/macro_arg_tromp.sv](tests/verilog/macro_arg_tromp.sv)
- [tests/verilog/macro_arg_tromp.ys](tests/verilog/macro_arg_tromp.ys)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Yosys Open Synthesis Suite. It is intended to help onboarding engineers navigate the relationships between hardware description concepts and their C++ implementations.

## Core RTLIL Concepts

The Register Transfer Level Intermediate Language (RTLIL) is the primary data structure used to represent a design.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Design** | The top-level container for a synthesis project, holding all modules and global state. | [kernel/rtlil.h:107-107]() |
| **Module** | Represents a hardware module (like a Verilog `module`). Contains wires, cells, and processes. | [kernel/rtlil.h:108-108]() |
| **Wire** | Represents a physical connection or bus within a module. | [kernel/rtlil.h:109-109]() |
| **Cell** | An instance of another module or a technology primitive (e.g., `$and`, `$dff`). | [kernel/rtlil.h:111-111]() |
| **SigSpec** | A "Signal Specification." A collection of bits from one or more wires or constants. | [kernel/rtlil.h:116-116]() |
| **IdString** | A unique, internalized string identifier used for names of wires, cells, and modules to allow fast comparisons. | [kernel/rtlil.h:129-130]() |

**Sources:** [kernel/rtlil.h:102-130]()

### Natural Language to RTLIL Entity Mapping

This diagram maps common hardware design terms to the specific C++ classes that represent them in the Yosys kernel.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_Design["The Design"]
        NL_Module["Component / Module"]
        NL_Net["Net / Signal / Bus"]
        NL_Instance["Instance / Gate"]
        NL_Name["Name / Identifier"]
    end

    subgraph "Code Entity Space (RTLIL)"
        CE_Design["RTLIL::Design"]
        CE_Module["RTLIL::Module"]
        CE_Wire["RTLIL::Wire"]
        CE_Cell["RTLIL::Cell"]
        CE_IdString["RTLIL::IdString"]
        CE_SigSpec["RTLIL::SigSpec"]
    end

    NL_Design --> CE_Design
    NL_Module --> CE_Module
    NL_Net --> CE_Wire
    NL_Net --> CE_SigSpec
    NL_Instance --> CE_Cell
    NL_Name --> CE_IdString
```
**Sources:** [kernel/rtlil.h:102-130](), [kernel/rtlil.cc:39-46]()

---

## Synthesis & Optimization Jargon

### ABC / ABC9
**ABC** is an external tool for logic synthesis and verification developed by Berkeley. Yosys integrates it for technology mapping and gate-level optimizations. **ABC9** refers to the newer integration flow that supports sequential synthesis and better timing models.
*   **Implementation:** Handled via the `abc` and `abc9` passes.
*   **Sources:** [passes/techmap/abc.cc:1-25](), [passes/techmap/abc9.cc:36-38]()

### Techmap
The process of mapping abstract RTLIL cells (like `$add`) to specific technology primitives (like a Xilinx `CARRY4`).
*   **Implementation:** The `techmap` pass uses Verilog files as "map files" to define these transformations.
*   **Sources:** [passes/techmap/techmap.cc:1-30]()

### Autoidx
A global counter used to generate unique internal names for cells and wires (e.g., `$abc$1`).
*   **Implementation:** `Autoidx` class in the kernel.
*   **Sources:** [kernel/yosys.h:376-382](), [kernel/yosys.cc:84-84]()

### ConstEval
A utility used to evaluate the constant value of a signal specification within the context of a specific module.
*   **Implementation:** `ConstEval` (or `ConstEvalAig` in specific frontends).
*   **Sources:** [frontends/aiger/aigerparse.cc:69-76]()

---

## Data Flow & Execution

The following diagram illustrates the lifecycle of a design as it moves from source code through the Yosys frontend and into the kernel.

```mermaid
graph LR
    subgraph "Frontend Space"
        Verilog["Verilog Source"]
        Lexer["VerilogLexer (Flex)"]
        Parser["frontend_verilog_yy::parser (Bison)"]
        AST["AST::AstNode"]
    end

    subgraph "Kernel Space"
        RTLIL_Gen["AST::genRTLIL"]
        Design["RTLIL::Design"]
        Passes["Pass Management"]
    end

    Verilog --> Lexer
    Lexer --> Parser
    Parser --> AST
    AST --> RTLIL_Gen
    RTLIL_Gen --> Design
    Design --> Passes
```
**Sources:** [frontends/verilog/verilog_parser.y:36-46](), [frontends/ast/ast.h:30-50](), [frontends/ast/genrtlil.cc:46-70](), [kernel/yosys.cc:263-265]()

### Key Execution Entities

| Symbol | Role | Code Pointer |
|:---|:---|:---|
| `Pass` | Base class for all Yosys commands. Overrides `execute()` to modify the `Design`. | [kernel/register.h:55-55]() |
| `SigMap` | A utility to handle signal aliasing. It tracks which bits are connected together and provides a "canonical" `SigBit` for any given bit. | [kernel/sigtools.h:32-35]() |
| `AstNode` | The intermediate representation used by frontends (like Verilog) before converting to RTLIL. | [frontends/ast/ast.h:126-126]() |
| `ScriptPass` | A specialized `Pass` that executes a sequence of other passes (e.g., `synth_xilinx`). | [kernel/register.h:119-119]() |

**Sources:** [kernel/register.h:55-119](), [frontends/ast/ast.h:126-130]()

---

## Abbreviations & Short-hands

*   **AIG:** And-Inverter Graph. A directed acyclic graph used to represent combinational logic using only AND gates and inverters. Used heavily in ABC integration. [backends/aiger/xaiger.cc:55-59]()
*   **LHS / RHS:** Left-Hand Side / Right-Hand Side. Usually refers to the targets and sources of an assignment in Verilog or AST. [frontends/verilog/verilog_parser.y:101-110]()
*   **FF:** Flip-Flop. [kernel/rtlil.h:51-51]()
*   **LUT:** Look-Up Table. The primary logic element in FPGAs. [passes/techmap/abc9.cc:129-131]()
*   **XAIGER:** An extended AIGER format used to pass timing and box information between Yosys and ABC9. [backends/aiger/xaiger.cc:41-41]()

**Sources:** [backends/aiger/xaiger.cc:1-60](), [frontends/verilog/verilog_parser.y:100-110]()