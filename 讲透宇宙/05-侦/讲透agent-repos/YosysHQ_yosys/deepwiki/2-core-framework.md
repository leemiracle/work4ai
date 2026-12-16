<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 2 Core Framework · fetched 2026-11-19 -->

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

