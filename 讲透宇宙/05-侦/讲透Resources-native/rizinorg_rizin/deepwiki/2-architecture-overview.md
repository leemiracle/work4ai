<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rizin · page 2 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [binrz/man/rz-sign.1](binrz/man/rz-sign.1)
- [doc/PACKAGERS.md](doc/PACKAGERS.md)
- [librz/bin/bfile.c](librz/bin/bfile.c)
- [librz/bin/bin.c](librz/bin/bin.c)
- [librz/bin/bobj.c](librz/bin/bobj.c)
- [librz/bin/bobj_process.c](librz/bin/bobj_process.c)
- [librz/bin/i/private.h](librz/bin/i/private.h)
- [librz/core/analysis_objc.c](librz/core/analysis_objc.c)
- [librz/core/canalysis.c](librz/core/canalysis.c)
- [librz/core/cbin.c](librz/core/cbin.c)
- [librz/core/cconfig.c](librz/core/cconfig.c)
- [librz/core/cfile.c](librz/core/cfile.c)
- [librz/core/cmd/cmd_analysis.c](librz/core/cmd/cmd_analysis.c)
- [librz/core/cmd/cmd_math.c](librz/core/cmd/cmd_math.c)
- [librz/core/cmd/cmd_open.c](librz/core/cmd/cmd_open.c)
- [librz/core/cmd/cmd_print.c](librz/core/cmd/cmd_print.c)
- [librz/core/cmd/cmd_shell.c](librz/core/cmd/cmd_shell.c)
- [librz/core/cmd_descs/cmd_analysis.yaml](librz/core/cmd_descs/cmd_analysis.yaml)
- [librz/core/cmd_descs/cmd_descs.c](librz/core/cmd_descs/cmd_descs.c)
- [librz/core/cmd_descs/cmd_descs.h](librz/core/cmd_descs/cmd_descs.h)
- [librz/core/cmd_descs/cmd_descs.yaml](librz/core/cmd_descs/cmd_descs.yaml)
- [librz/core/cmd_descs/cmd_math.yaml](librz/core/cmd_descs/cmd_math.yaml)
- [librz/core/cmd_descs/cmd_open.yaml](librz/core/cmd_descs/cmd_open.yaml)
- [librz/core/cmd_descs/cmd_print.yaml](librz/core/cmd_descs/cmd_print.yaml)
- [librz/core/cmd_descs/cmd_shell.yaml](librz/core/cmd_descs/cmd_shell.yaml)
- [librz/core/cmd_descs/meson.build](librz/core/cmd_descs/meson.build)
- [librz/core/core.c](librz/core/core.c)
- [librz/core/core_private.h](librz/core/core_private.h)
- [librz/core/cprint.c](librz/core/cprint.c)
- [librz/core/disasm.c](librz/core/disasm.c)
- [librz/core/meson.build](librz/core/meson.build)
- [librz/core/tui/panels.c](librz/core/tui/panels.c)
- [librz/core/tui/visual.c](librz/core/tui/visual.c)
- [librz/core/tui/vmenus.c](librz/core/tui/vmenus.c)
- [librz/include/meson.build](librz/include/meson.build)
- [librz/include/rz_analysis.h](librz/include/rz_analysis.h)
- [librz/include/rz_bin.h](librz/include/rz_bin.h)
- [librz/include/rz_core.h](librz/include/rz_core.h)
- [librz/include/rz_types.h](librz/include/rz_types.h)
- [librz/include/rz_userconf.h.in](librz/include/rz_userconf.h.in)
- [librz/include/rz_util.h](librz/include/rz_util.h)
- [librz/include/rz_util/rz_sys.h](librz/include/rz_util/rz_sys.h)
- [librz/main/rz-bin.c](librz/main/rz-bin.c)
- [librz/meson.build](librz/meson.build)
- [librz/socket/run.c](librz/socket/run.c)
- [librz/util/meson.build](librz/util/meson.build)
- [librz/util/sys.c](librz/util/sys.c)
- [librz/util/syscmd.c](librz/util/syscmd.c)
- [librz/util/w32-sys.c](librz/util/w32-sys.c)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [subprojects/rizin-shell-parser/corpus/quoted_args.txt](subprojects/rizin-shell-parser/corpus/quoted_args.txt)
- [test/db/analysis/vars](test/db/analysis/vars)
- [test/db/cmd/cmd_0](test/db/cmd/cmd_0)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/cmd/cmd_print](test/db/cmd/cmd_print)
- [test/db/cmd/cmd_system](test/db/cmd/cmd_system)
- [test/db/formats/elf/elf-relro](test/db/formats/elf/elf-relro)
- [test/db/tools/rz_bin](test/db/tools/rz_bin)
- [test/unit/meson.build](test/unit/meson.build)

</details>



This document provides a high-level understanding of Rizin's architecture, its core components, and how they interact with each other. It offers a foundation for understanding how Rizin is structured as a reverse engineering framework.

## Core Architecture

Rizin is designed as a modular, extensible reverse engineering framework, built around a set of core libraries that handle different aspects of the analysis process.

```mermaid
graph TD
    subgraph "Core Libraries"
        RzCore["RzCore"] --> RzAnalysis["RzAnalysis"]
        RzCore --> RzBin["RzBin"]
        RzCore --> RzIO["RzIO"]
        RzCore --> RzDebug["RzDebug"]
        RzCore --> RzCmd["RzCmd"]
        RzCore --> RzConfig["RzConfig"]
        RzCore --> RzFlag["RzFlag"]
        RzCore --> RzCons["RzCons"]
        RzCore --> RzTypeDB["RzTypeDB"]
    end

    subgraph "Interfaces"
        CLI["CLI (rizin)"] --> RzCore
        Scripting["Scripting (rzpipe)"] --> RzCore
        Plugins["Plugins"] --> RzCore
        Visual["Visual Mode"] --> RzCore
    end
```

Sources: [librz/include/rz_core.h:245-354](), [librz/core/core.c]()

### RzCore

At the center of Rizin's architecture is the `RzCore` structure, which holds pointers to all other major subsystems. It coordinates the interaction between components and provides the API that frontends use to access functionality.

Key members of RzCore include:
- `analysis`: RzAnalysis structure for code analysis
- `bin`: RzBin for binary file handling
- `io`: RzIO for input/output operations
- `config`: RzConfig for configuration
- `cmd`: RzCmd for command processing
- `flags`: RzFlag for address labeling
- `cons`: RzCons for console operations

```mermaid
classDiagram
    class RzCore {
        RzAsm *rasm
        RzAnalysis *analysis
        RzBin *bin
        RzIO *io
        RzConfig *config
        RzCmd *rcmd
        RzFlag *flags
        RzCons *cons
        ut64 offset
        RzList *files
        // methods
        rz_core_init()
        rz_core_cmd()
        rz_core_seek()
    }
```

Sources: [librz/include/rz_core.h:245-354](), [librz/core/core.c:245-354]()

## Component Interaction

The diagram below shows how data flows between the main components:

```mermaid
graph LR
    subgraph "Input"
        Binary["Binary File"]
        LiveProcess["Live Process"]
        CoreDump["Core Dump"]
    end

    subgraph "IO Subsystem"
        Binary --> RzIO["RzIO"]
        LiveProcess --> RzIO
        CoreDump --> RzIO
        RzIO --> IOCache["IO Cache"]
        RzIO --> Maps["Memory Maps"]
    end

    subgraph "Binary Analysis"
        RzIO --> RzBin["RzBin"]
        RzBin --> Symbols["Symbols"]
        RzBin --> Sections["Sections"]
        RzBin --> Imports["Imports"]
        RzBin --> Relocs["Relocations"]
    end

    subgraph "Core Analysis"
        RzBin --> RzAnalysis["RzAnalysis"]
        RzAnalysis --> Disassembly["Disassembly"]
        RzAnalysis --> Functions["Function Detection"]
        RzAnalysis --> Variables["Variable Analysis"]
        RzAnalysis --> XRefs["Cross-References"]
        RzAnalysis --> TypeAnalysis["Type Inference"]
        RzAnalysis --> ESIL["ESIL Emulation"]
    end

    subgraph "Output"
        RzAnalysis --> RzCore["RzCore"]
        RzCore --> CLI["Command Line"]
        RzCore --> Visual["Visual Mode"]
        RzCore --> Graph["Graph View"]
    end
```

Sources: [librz/core/canalysis.c](), [librz/core/cbin.c](), [librz/core/core.c]()

## Command System Architecture

Rizin's command system is responsible for parsing and executing user commands. It uses a hierarchical structure of command descriptors that define commands, their arguments, and callbacks to handle execution.

```mermaid
graph TD
    subgraph "Command System"
        RzCmd["RzCmd"] --> RootCmdDesc["Root Command Descriptor"]
        RootCmdDesc --> CommandTree["Command Tree"]
        RzCmd --> Parser["Command Parser"]
        Parser --> Tokenizer["Command Tokenizer"]
        Parser --> ArgParser["Argument Parser"]
        RzCmd --> CallbackHandler["Callback Handler"]
    end

    subgraph "Command Definition"
        YAML["YAML Command Definitions"] --> Generator["Command Descriptor Generator"]
        Generator --> GeneratedC["Generated C Code"]
        GeneratedC --> CommandTree
    end

    subgraph "Command Execution"
        UserInput["User Input"] --> Parser
        Parser --> CommandLookup["Command Lookup"]
        CommandLookup --> CommandTree
        CommandLookup --> CallbackExecution["Callback Execution"]
        CallbackExecution --> CommandHandler["Command Handler"]
    end
```

Sources: [librz/core/cmd_descs/cmd_descs.c](), [librz/core/cmd_descs/cmd_descs.h](), [librz/core/cmd_descs/cmd_descs.yaml]()

### Command Descriptor System

Commands in Rizin are defined using a YAML-based system that generates C code for command registration. The generated code creates a tree of command descriptors that define:

- Command name and syntax
- Help information
- Arguments and their types
- Callback functions for execution

This approach allows for consistent command parsing, help generation, and argument validation.

Sources: [librz/core/cmd_descs/cmd_descs.yaml](), [librz/core/cmd_descs/cmd_descs.c]()

## Data Structures

### RzCore Structure

The `RzCore` structure is the central data structure that holds references to all subsystems and state:

```
struct rz_core_t {
    RzAsm *rasm;
    ut8 ptr_alignment_I;
    RzAnalysis *analysis;
    ut8 ptr_alignment_II;
    RzBin *bin;
    ut8 ptr_alignment_III;
    RzIO *io;
    HtSP *plugins;
    RzConfig *config;
    ut64 offset;  // current seek
    ut32 blocksize;
    RzBuffer *yank_buf;
    RzCoreFile *file;
    RzList *files;
    RzNum *num;
    RzLib *lib;
    RzCmd *rcmd;
    RzCmdDescriptor root_cmd_descriptor;
    RzParse *parser;
    RzPrint *print;
    RzLang *lang;
    RzDebug *dbg;
    RzFlag *flags;
    RzSearch *search;
    // ... other fields
}
```

Sources: [librz/include/rz_core.h:245-354]()

### RzAnalysis Structure

The `RzAnalysis` structure manages code analysis, functions, basic blocks, and other analytical information:

```mermaid
classDiagram
    class RzAnalysis {
        RzReg *reg
        RzBin *binb
        RzTypeDB *typedb
        HtUP *esil_cbs
        RzList *fcns
        RzTypeParser *parser
    }
    
    class RzAnalysisFunction {
        char *name
        ut64 addr
        int type
        RzPVector *bbs
        RzPVector *vars
    }
    
    class RzAnalysisBlock {
        ut64 addr
        ut64 size
        ut64 jump
        ut64 fail
        int ninstr
    }
    
    RzAnalysis --> RzAnalysisFunction : maintains
    RzAnalysisFunction --> RzAnalysisBlock : contains
```

Sources: [librz/include/rz_analysis.h](), [librz/core/canalysis.c]()

## Plugin System

Rizin uses a plugin-based architecture to extend its functionality. Various subsystems support plugins:

- Core plugins: Extend core functionality
- Binary plugins: Support different binary formats
- IO plugins: Support different input/output mechanisms
- Analysis plugins: Support different architectures for analysis
- Debug plugins: Support different debugging backends

The plugin system is based on the `RzLib` library, which provides dynamic loading capabilities.

```mermaid
graph TD
    subgraph "Plugin Types"
        CP["Core Plugins"] --> Core["RzCore"]
        BP["Binary Plugins"] --> Bin["RzBin"]
        IP["IO Plugins"] --> IO["RzIO"]
        AP["Analysis Plugins"] --> Analysis["RzAnalysis"]
        DP["Debug Plugins"] --> Debug["RzDebug"]
    end
    
    subgraph "Plugin Registration"
        Plugin["Plugin Structure"] --> Registration["Plugin Registration"]
        Registration --> PluginList["Plugin List"]
        PluginList --> PluginLookup["Plugin Lookup"]
    end
```

Sources: [librz/core/meson.build](), [librz/include/rz_core.h:100-109]()

## Configuration System

Rizin uses a flexible configuration system through `RzConfig` to manage user preferences and runtime settings. Configuration variables control behavior across the framework and can be modified via commands or programmatically.

Key aspects:
- Variables have types (boolean, integer, string)
- Variables can have callbacks for validation and side effects
- Variables can be organized in namespaces

Sources: [librz/core/cconfig.c]()

## Build System

Rizin uses Meson as its build system to manage dependencies, compilation, and installation:

```mermaid
graph TD
    subgraph "Build System Components"
        Sources["Source Files"] --> Meson["Meson Build System"]
        Meson --> Ninja["Ninja Build Tool"]
        YamlDefs["YAML Command Definitions"] --> Generator["Code Generator"]
        Generator --> GeneratedCode["Generated C Code"]
        GeneratedCode --> Meson
        Meson --> Binaries["Compiled Binaries"]
    end
    
    subgraph "External Dependencies"
        Capstone["Capstone"]
        PCRE2["PCRE2"]
        LibMagic["LibMagic"]
        TreeSitter["Tree-Sitter"]
    end
    
    Capstone --> Meson
    PCRE2 --> Meson
    LibMagic --> Meson
    TreeSitter --> Meson
```

Sources: [meson.build]()

## Key Subsystems

### Binary Handling (RzBin)

`RzBin` is responsible for parsing and extracting information from binary files (executables, libraries, etc.). It supports various formats through plugins and provides:

- Section information
- Symbol extraction
- Import/export tables
- Relocation information
- Entry points

Sources: [librz/include/rz_bin.h](), [librz/bin/bin.c](), [librz/core/cbin.c]()

### IO Subsystem (RzIO)

`RzIO` provides a unified interface for accessing various data sources:
- Files
- Memory
- Processes
- Remote targets
- Custom IO plugins

It abstracts away the details of how data is accessed, providing a consistent interface for other components.

Sources: [librz/core/cfile.c]()

### Analysis Engine (RzAnalysis)

`RzAnalysis` is the heart of Rizin's analytical capabilities:
- Disassembly
- Function detection and analysis
- Basic block identification
- Variable analysis
- Type inference
- Cross-reference tracking
- ESIL (Evaluable Strings Intermediate Language) for emulation

```mermaid
graph TD
    subgraph "Analysis Components"
        RzAnalysis["RzAnalysis"] --> Disasm["Disassembly"]
        RzAnalysis --> FCN["Function Analysis"]
        RzAnalysis --> BB["Basic Block Analysis"] 
        RzAnalysis --> Var["Variable Analysis"]
        RzAnalysis --> XRef["Cross-References"]
        RzAnalysis --> ESIL["ESIL Emulation"]
        RzAnalysis --> TypeSystem["Type Analysis"]
    end
    
    subgraph "Analysis Data Structures"
        FCN --> Functions["RzAnalysisFunction List"]
        BB --> Blocks["RzAnalysisBlock List"]
        Var --> Variables["RzAnalysisVar List"]
        XRef --> XRefs["RzAnalysisXRef List"]
    end
```

Sources: [librz/include/rz_analysis.h](), [librz/core/canalysis.c](), [librz/core/cmd/cmd_analysis.c]()

### Debug Subsystem (RzDebug)

`RzDebug` provides debugging capabilities:
- Process control (run, stop, step)
- Breakpoint management
- Register and memory access
- Tracing
- Various debugging backends (native, GDB, etc.)

Sources: [librz/core/cmd/cmd_debug.c]()

### Command System (RzCmd)

The command system provides the interface between user commands and core functionality:
- Command parsing
- Command execution
- Command completion
- Help generation
- Command history

Sources: [librz/core/cmd_descs/cmd_descs.c](), [librz/core/cmd_descs/cmd_descs.h]()

### Visual Interface

Rizin provides various visual modes for interaction:
- Traditional command line
- Visual mode with cursor-based navigation
- Graph mode for visualizing control flow
- Panel mode for multi-view interfaces

Sources: [librz/core/tui/visual.c](), [librz/core/disasm.c]()

## Task Subsystem

Rizin implements a task system for background processing and asynchronous operations:

```mermaid
graph TD
    subgraph "Task System"
        TaskScheduler["RzCoreTaskScheduler"] --> TaskList["Tasks List"]
        TaskScheduler --> CurrentTask["Current Task"]
        TaskScheduler --> MainTask["Main Task"]
        TaskScheduler --> ContextSwitch["Context Switch"]
        TaskScheduler --> BreakCB["Break Callback"]
    end
    
    subgraph "Task Operations"
        TaskCreate["Task Creation"] --> TaskList
        TaskRun["Task Running"] --> CurrentTask
        TaskJoin["Task Joining"] --> TaskList
        TaskBreak["Task Breaking"] --> BreakCB
    end
```

Sources: [librz/include/rz_core.h:214-229](), [librz/include/rz_core.h:202-213]()

## Type System

Rizin includes a sophisticated type system for handling C types, structures, and type inference:

```mermaid
graph TD
    subgraph "Type System Components"
        TypeDB["RzTypeDB"] --> BaseTypes["Base Types"]
        TypeDB --> Structs["Structures"]
        TypeDB --> Unions["Unions"]
        TypeDB --> Enums["Enumerations"]
        TypeDB --> Typedefs["Type Definitions"]
        TypeDB --> Functions["Function Signatures"]
    end
    
    subgraph "Type Sources"
        Parser["C Type Parser"] --> TypeDB
        Headers["C Header Files"] --> Parser
        Manual["User Definitions"] --> TypeDB
    end
    
    subgraph "Type Usage"
        TypeDB --> Formatting["Memory Formatting"]
        TypeDB --> Propagation["Type Propagation"]
        Propagation --> VarTypes["Variable Types"]
        Propagation --> ArgTypes["Function Argument Types"]
    end
```

Sources: [librz/core/cbin.c:215-231]()

## Conclusion

The architecture of Rizin provides a flexible and extensible framework for reverse engineering. Its modular design allows for:

1. Component separation with clear interfaces
2. Plugin-based extensibility
3. Multiple user interfaces sharing the same core functionality
4. Powerful analysis capabilities through specialized subsystems

This architecture overview provides a foundation for understanding how Rizin works, which is essential for both users and developers looking to extend or modify the framework.

---

