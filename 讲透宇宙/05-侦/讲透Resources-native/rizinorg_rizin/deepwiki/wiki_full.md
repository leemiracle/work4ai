# Page: Introduction to Rizin

# Introduction to Rizin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [BUILDING.md](BUILDING.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPERS.md](DEVELOPERS.md)
- [README.md](README.md)
- [binrz/meson.build](binrz/meson.build)
- [doc/avr.md](doc/avr.md)
- [doc/img/rizin.svg](doc/img/rizin.svg)
- [snapcraft.yaml](snapcraft.yaml)

</details>



Rizin is an open-source reverse engineering framework and suite of tools designed for binary analysis, disassembly, debugging, and forensics. Born as a fork of the radare2 project, Rizin focuses on usability, code cleanliness, and feature richness while maintaining powerful analysis capabilities for security researchers, reverse engineers, and binary analysts.

This page introduces the fundamental concepts of Rizin, its architecture, and core capabilities. For detailed information about specific components, please refer to the respective pages in this wiki.

## Core Capabilities

Rizin provides a comprehensive set of features for analyzing binary files:

- **Binary Analysis**: Extracts information from executable formats like ELF, PE, Mach-O, etc.
- **Code Disassembly**: Supports disassembly for numerous architectures
- **Debugging**: Integrated debugging capabilities with support for multiple platforms
- **Forensics**: Disk and memory forensic analysis tools
- **Scripting**: Extensible through Python, Rust, and other languages via rzpipe
- **Graphical Visualization**: Control flow graph visualization
- **Type Analysis**: C-like type system for enhanced analysis

## System Architecture

The architecture of Rizin is modular, composed of various libraries and tools that work together to provide a complete reverse engineering framework.

### High-Level Architecture Overview

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface (rizin)"]
        Tools["Standalone Tools (rz-*)"]
        Scripts["Scripting Interfaces (rzpipe)"]
    end

    subgraph "Core System"
        Core["RzCore - Main Framework Controller"]
        Cmd["RzCmd - Command Processing System"]
        Cons["RzCons - Console Interface"]
        Config["RzConfig - Configuration Management"]
    end

    subgraph "Analysis Subsystems"
        Analysis["RzAnalysis - Code Analysis Engine"]
        Bin["RzBin - Binary Format Parsing"]
        Debug["RzDebug - Debugging Interface"]
        IO["RzIO - Input/Output Abstraction"]
        Flag["RzFlag - Flag/Bookmark System"]
        TypeDB["RzTypeDB - Type System"]
    end

    CLI --> Core
    Tools --> Core
    Scripts --> Core
    
    Core --> Analysis
    Core --> Bin
    Core --> Debug
    Core --> IO
    Core --> Cmd
    Core --> Config
    Core --> Flag
    Core --> Cons
    Core --> TypeDB
```

Sources: [README.md:5-10](), [DEVELOPERS.md:307-310]()

### Command System

The command system forms the backbone of Rizin's user interface, providing a consistent way to interact with all of Rizin's functionality through text commands.

```mermaid
graph TD
    subgraph "Command Execution Flow"
        UserInput["User Input (Text Command)"]
        Parser["Command Parser"]
        Dispatcher["Command Dispatcher"]
        Handler["Command Handler Functions"]
        Output["Result Output"]
    end

    subgraph "Command Organization"
        RootCmd["Root Command Tree"]
        Categories["Command Categories (a*, p*, etc.)"]
        Subcommands["Subcommands"]
    end

    UserInput --> Parser
    Parser --> Dispatcher
    Dispatcher --> RootCmd
    RootCmd --> Categories
    Categories --> Subcommands
    Subcommands --> Handler
    Handler --> Output
```

Sources: [README.md:92-104]()

## Tool Suite

Rizin consists of multiple tools, each designed for specific tasks within the reverse engineering process:

| Tool | Description |
|------|-------------|
| `rizin` | Main interactive console for binary analysis and debugging |
| `rz-bin` | Binary format analysis utility |
| `rz-asm` | Assembler and disassembler |
| `rz-diff` | Binary diffing utility |
| `rz-hash` | Cryptographic hash calculation tool |
| `rz-find` | Binary pattern matching utility |
| `rz-gg` | Shellcode and opcodes generator |
| `rz-run` | Program launcher with custom environment |
| `rz-ax` | Base conversion, calculators, and encoding utilities |
| `rz-sign` | Signature management for function recognition |

Sources: [README.md:92-104](), [binrz/meson.build:4-13]()

## Supported Platforms and Formats

Rizin is designed to be highly portable and support a wide range of targets:

### Operating Systems
- Windows (7 and higher)
- macOS, iOS, iPadOS
- GNU/Linux
- Various BSD flavors (FreeBSD, OpenBSD, NetBSD, DragonflyBSD)
- Android
- QNX
- Solaris/Illumos
- Haiku
- And more...

### Architectures
Rizin supports a vast array of architectures, including but not limited to:

- x86 and x86-64
- ARM and ARM64
- MIPS
- PowerPC
- RISC-V
- AVR
- SPARC
- m68k
- And many more specialized processors

### File Formats
- ELF (Linux, BSD, etc.)
- PE/PE+ (Windows)
- Mach-O/Fat Mach-O (macOS, iOS)
- Java Class
- Dalvik/DEX (Android)
- WebAssembly
- Various game console formats
- And many more binary formats

Sources: [README.md:63-88]()

## Data Flow Architecture

The following diagram shows how data flows through the Rizin system during analysis:

```mermaid
graph LR
    subgraph "Input Sources"
        Binary["Binary File"]
        Process["Live Process"]
        CoreDump["Core Dump"]
        Remote["Remote Target"]
    end

    subgraph "Core Processing"
        IO["RzIO - I/O Subsystem"]
        Binary --> IO
        Process --> IO
        CoreDump --> IO
        Remote --> IO
        
        IO --> BinParsing["Binary Parsing (RzBin)"]
        BinParsing --> Analysis["Code Analysis (RzAnalysis)"]
        
        Analysis --> Disasm["Disassembly"]
        Analysis --> FuncAnalysis["Function Analysis"]
        Analysis --> VarAnalysis["Variable Analysis"]
        Analysis --> TypeAnalysis["Type Analysis"]
    end

    subgraph "Output/Interaction"
        Disasm --> CLI["Command Line Interface"]
        FuncAnalysis --> CLI
        VarAnalysis --> CLI
        TypeAnalysis --> CLI
        
        CLI --> User["User"]
        CLI --> Scripts["Scripting Interfaces"]
    end
```

Sources: [README.md:5-10]()

## Getting Started

To install Rizin, you can use package managers on most platforms or build from source:

### Basic Installation
```bash
# On Debian/Ubuntu-based systems
sudo apt install rizin

# On macOS with Homebrew
brew install rizin

# From source
git clone https://github.com/rizinorg/rizin
cd rizin
meson setup build
meson compile -C build
sudo meson install -C build
```

### Basic Usage Example
```bash
# Open a binary file for analysis
rizin /path/to/binary

# Analyze all functions
[0x00000000]> aa

# List functions
[0x00000000]> afl

# Disassemble main function
[0x00000000]> pdf @main

# Exit rizin
[0x00000000]> q
```

Sources: [BUILDING.md:1-42](), [README.md:15-43]()

## Scripting and Automation

Rizin can be automated and extended through scripting in various languages using the rzpipe API:

```mermaid
graph TD
    subgraph "Scripting Interfaces"
        Python["Python API"]
        Rust["Rust API"]
        NodeJS["Node.js API"]
        Go["Go API"]
        Ruby["Ruby API"]
        OCaml["OCaml API"]
    end

    subgraph "Rizin Core"
        RzPipe["rzpipe - Scripting Interface"]
        Core["Rizin Core"]
    end

    Python --> RzPipe
    Rust --> RzPipe
    NodeJS --> RzPipe
    Go --> RzPipe
    Ruby --> RzPipe
    OCaml --> RzPipe
    
    RzPipe --> Core
```

Sources: [README.md:105-109]()

## Community Resources

Rizin has an active community with several resources for users and developers:

- **Website**: [https://rizin.re/](https://rizin.re/)
- **Book**: [https://book.rizin.re/](https://book.rizin.re/)
- **GitHub**: [https://github.com/rizinorg/rizin](https://github.com/rizinorg/rizin)
- **Mattermost**: [https://im.rizin.re](https://im.rizin.re)
- **Telegram**: [https://t.me/rizinorg](https://t.me/rizinorg)
- **IRC**: [irc.libera.chat:6697](ircs://irc.libera.chat:6697) (#rizin, #rizindev)

Sources: [README.md:111-122]()

## Development and Contribution

Rizin is an open-source project that welcomes contributions. For developers interested in contributing to Rizin, there are specific guidelines and practices to follow:

- Code style guidelines are detailed in the DEVELOPERS.md file
- Contributions can be submitted via pull requests on GitHub
- The project uses meson as its build system
- Automated tests ensure code quality and functionality

For more information on development processes, see [Architecture Overview](#2), [Development](#8), and [Build System](#8.1).

Sources: [CONTRIBUTING.md:1-91](), [DEVELOPERS.md:1-459]()

---

# Page: Architecture Overview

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

# Page: Command System Architecture

# Command System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/core/canalysis.c](librz/core/canalysis.c)
- [librz/core/cconfig.c](librz/core/cconfig.c)
- [librz/core/cmd/cmd.c](librz/core/cmd/cmd.c)
- [librz/core/cmd/cmd_analysis.c](librz/core/cmd/cmd_analysis.c)
- [librz/core/cmd/cmd_api.c](librz/core/cmd/cmd_api.c)
- [librz/core/cmd/cmd_print.c](librz/core/cmd/cmd_print.c)
- [librz/core/cmd_descs/cmd_analysis.yaml](librz/core/cmd_descs/cmd_analysis.yaml)
- [librz/core/cmd_descs/cmd_descs.c](librz/core/cmd_descs/cmd_descs.c)
- [librz/core/cmd_descs/cmd_descs.h](librz/core/cmd_descs/cmd_descs.h)
- [librz/core/cmd_descs/cmd_descs.yaml](librz/core/cmd_descs/cmd_descs.yaml)
- [librz/core/cmd_descs/cmd_descs_generate.py](librz/core/cmd_descs/cmd_descs_generate.py)
- [librz/core/cmd_descs/cmd_print.yaml](librz/core/cmd_descs/cmd_print.yaml)
- [librz/core/cmd_descs/meson.build](librz/core/cmd_descs/meson.build)
- [librz/core/core.c](librz/core/core.c)
- [librz/core/core_private.h](librz/core/core_private.h)
- [librz/core/cprint.c](librz/core/cprint.c)
- [librz/core/disasm.c](librz/core/disasm.c)
- [librz/core/meson.build](librz/core/meson.build)
- [librz/core/tui/panels.c](librz/core/tui/panels.c)
- [librz/core/tui/visual.c](librz/core/tui/visual.c)
- [librz/core/tui/vmenus.c](librz/core/tui/vmenus.c)
- [librz/include/rz_analysis.h](librz/include/rz_analysis.h)
- [librz/include/rz_cmd.h](librz/include/rz_cmd.h)
- [librz/include/rz_core.h](librz/include/rz_core.h)
- [test/db/analysis/vars](test/db/analysis/vars)
- [test/db/cmd/cmd_0](test/db/cmd/cmd_0)
- [test/db/cmd/cmd_print](test/db/cmd/cmd_print)
- [test/unit/test_cmd.c](test/unit/test_cmd.c)

</details>



This document describes the architecture of Rizin's command system, which forms the backbone of user interaction with the framework. It explains how commands are defined, registered, and executed, providing an understanding of the underlying architecture that powers Rizin's command-line interface.

For information about implementing specific commands, see [Command Implementation Guide](#3.1).

## Overview of the Command System

The command system in Rizin is built around a hierarchical tree of command descriptors, which define the commands that users can execute. This architecture enables the creation of complex command structures with subcommands and different execution modes while maintaining a consistent interface.

```mermaid
graph TD
    subgraph "Command System Components"
        RzCmd["RzCmd"]
        RootDesc["Root Command Descriptor"]
        DescTree["Command Descriptor Tree"]
        Parser["Command Parser"]
        Handler["Command Handlers"]
        MacroSystem["Macro System"]
        AliasSystem["Alias System"]
        
        RzCmd --> RootDesc
        RzCmd --> Parser
        RzCmd --> MacroSystem
        RzCmd --> AliasSystem
        RootDesc --> DescTree
        DescTree --> Handler
    end
    
    subgraph "User Interaction"
        UserInput["User Input"]
        Result["Command Result"]
        
        UserInput --> Parser
        Parser --> DescTree
        Handler --> Result
    end
```

The command system begins with the `RzCmd` structure, which maintains the root command descriptor and provides functions for registering, looking up, and executing commands. Commands are organized into a tree structure with parent-child relationships, allowing for nested commands and subcommands.

Sources: [librz/include/rz_cmd.h](), [librz/core/core.c](), [librz/core/cmd_descs/cmd_descs.h]()

## Command Descriptor Architecture

At the heart of the command system are command descriptors, represented by the `RzCmdDesc` structure. These descriptors define the commands, their behavior, arguments, and help information.

```mermaid
graph TD
    subgraph "Command Descriptor Structure"
        RzCmdDesc["RzCmdDesc"]
        RzCmdDescHelp["RzCmdDescHelp"]
        RzCmdDescArg["RzCmdDescArg"]
        RzCmdDescDetail["RzCmdDescDetail"]
        
        RzCmdDesc --> RzCmdDescHelp
        RzCmdDesc --> RzCmdDescArg
        RzCmdDesc --> RzCmdDescDetail
        RzCmdDesc --> HandlerFunc["Handler Function"]
        RzCmdDesc --> ChildrenDescs["Children Descriptors"]
    end
    
    subgraph "Command Types"
        GroupType["GROUP"]
        ArgvType["ARGV"]
        ArgvModesType["ARGV_MODES"]
        OldInputType["OLDINPUT"]
        
        RzCmdDesc --> CommandType["Command Type"]
        CommandType --> GroupType
        CommandType --> ArgvType
        CommandType --> ArgvModesType
        CommandType --> OldInputType
    end
```

### Command Descriptor Types

Rizin supports several types of command descriptors:

1. **GROUP** - A command that serves as a container for other commands
2. **ARGV** - A command that takes space-separated arguments
3. **ARGV_MODES** - A command that has different modes of operation
4. **OLDINPUT** - A legacy command type for backward compatibility

### Command Help Structure

Each command descriptor includes comprehensive help information through the `RzCmdDescHelp` structure:

| Field       | Description                                        |
|-------------|----------------------------------------------------|
| summary     | Brief description of the command                   |
| description | Detailed explanation of the command's functionality|
| args_str    | String representation of command arguments         |
| usage       | Examples showing how to use the command            |
| options     | List of available options for the command          |

Sources: [librz/include/rz_cmd.h:15-186](), [librz/core/cmd_descs/cmd_descs.h:1-65]()

## Command Registration and Lookup

Commands are registered with the command system during initialization. Rizin uses both auto-generated code from YAML definitions and manual registration for core commands and plugins.

```mermaid
graph TD
    subgraph "Command Registration"
        YamlDefs["YAML Command Definitions"]
        CodeGen["Code Generator"]
        GenCode["Generated C Code"]
        CoreCmd["Core Commands"]
        PluginCmd["Plugin Commands"]
        
        YamlDefs --> CodeGen
        CodeGen --> GenCode
        GenCode --> RegisterCommand["Register Command"]
        CoreCmd --> RegisterCommand
        PluginCmd --> RegisterCommand
        RegisterCommand --> CmdTree["Command Tree"]
    end
    
    subgraph "Command Lookup"
        UserCmd["User Command"]
        Parser["Command Parser"]
        Lookup["Descriptor Lookup"]
        
        UserCmd --> Parser
        Parser --> Lookup
        Lookup --> CmdTree
        CmdTree --> FoundDesc["Found Descriptor"]
        FoundDesc --> Handler["Handler Function"]
    end
```

The registration process involves creating a new command descriptor and adding it to the command tree with the appropriate parent-child relationships. This builds the hierarchical command structure that users interact with.

Command lookup traverses this tree to find the appropriate descriptor for a given command string, which is then used to execute the command.

Sources: [librz/core/cmd_descs/cmd_descs.c:1-1205](), [librz/core/core.c:274-354]()

## Command Execution Flow

When a user enters a command, it goes through several processing stages before execution:

```mermaid
sequenceDiagram
    participant User
    participant RzCore as "RzCore"
    participant RzCmd as "RzCmd"
    participant Parser as "Command Parser"
    participant CmdDesc as "Command Descriptor"
    participant Handler as "Command Handler"
    
    User->>RzCore: Input command
    RzCore->>RzCmd: rz_core_cmd()
    RzCmd->>Parser: Parse command
    Parser->>RzCmd: Return parsed arguments
    RzCmd->>CmdDesc: Look up command descriptor
    CmdDesc->>Handler: Call handler function
    Handler->>RzCmd: Return execution status
    RzCmd->>RzCore: Return status
    RzCore->>User: Display result
```

1. The user enters a command string.
2. `rz_core_cmd()` is called to process the command.
3. The command parser separates the command name from its arguments.
4. The command descriptor for the command name is located.
5. The handler function for the descriptor is called with the parsed arguments.
6. The handler executes the command's logic and returns a status.
7. The status is processed, and the result is displayed to the user.

Sources: [librz/core/core.c:446-462](), [librz/core/cmd/cmd.c:5-350]()

## Command Definition System

Rizin uses a YAML-based definition system for most of its commands, which are then processed to generate C code that registers the commands with the system.

```mermaid
graph TD
    subgraph "Command Definition Process"
        YAML["YAML Command Definitions"]
        Parser["Python Script"]
        CCode["Generated C Code"]
        Build["Build Process"]
        Runtime["Runtime Registration"]
        
        YAML --> Parser
        Parser --> CCode
        CCode --> Build
        Build --> Runtime
        Runtime --> CommandTree["Command Tree"]
    end
    
    subgraph "YAML Definition Structure"
        CmdDef["Command Definition"]
        Name["Name"]
        Summary["Summary"]
        Description["Description"]
        Args["Arguments"]
        Handler["Handler"]
        
        CmdDef --> Name
        CmdDef --> Summary
        CmdDef --> Description
        CmdDef --> Args
        CmdDef --> Handler
        CmdDef --> Subcommands["Subcommands"]
    end
```

The YAML files define:
- Command name
- Summary and description
- Arguments and their types
- Handler function name
- Subcommands

This approach provides a declarative way to define commands and ensures consistency in the command handling across the framework.

Sources: [librz/core/cmd_descs/cmd_descs.yaml:1-33](), [librz/core/cmd_descs/cmd_descs_generate.py]()

## Core Command Categories

Rizin organizes commands into logical categories represented by single-letter prefixes:

| Prefix | Category                      | Description                                  |
|--------|-------------------------------|----------------------------------------------|
| a      | Analysis Commands             | Binary analysis and code examination         |
| b      | Block/Byte Commands           | Block size manipulation                      |
| c      | Comparison Commands           | Compare binary data                          |
| d      | Debug Commands                | Debugging and tracing                        |
| e      | Environment Commands          | Configuration variables                      |
| f      | Flag Commands                 | Create and manage flags                      |
| g      | Graph Commands                | Visualization and graphing                   |
| i      | Information Commands          | File and binary information                  |
| o      | Open Commands                 | File opening and mapping                     |
| p      | Print Commands                | Display and format data                      |
| s      | Seek Commands                 | Navigate through the file                    |
| t      | Type Commands                 | Data types and structures                    |
| w      | Write Commands                | Modify binary data                           |
| z      | Plugins and Zignatures        | Signatures and external plugins              |

These categories create a logical organization that makes it easier for users to understand and discover commands.

Sources: [librz/core/cmd_descs/cmd_descs.h](), [librz/core/cmd_descs/cmd_analysis.yaml](), [librz/core/cmd_descs/cmd_print.yaml]()

## Command Processing Components

The command system uses several key components to process and execute commands:

```mermaid
graph TD
    subgraph "Command Processing Components"
        RzCmd["RzCmd"]
        Parser["Command Parser"]
        Tokenizer["Command Tokenizer"]
        ArgParser["Argument Parser"]
        Lookup["Descriptor Lookup"]
        Handler["Command Handler"]
        MacroEngine["Macro Engine"]
        AliasResolver["Alias Resolver"]
        
        RzCmd --> Parser
        Parser --> Tokenizer
        Parser --> ArgParser
        RzCmd --> Lookup
        Lookup --> Handler
        RzCmd --> MacroEngine
        RzCmd --> AliasResolver
        
        AliasResolver --> Parser
        MacroEngine --> Parser
    end
    
    subgraph "Advanced Features"
        CommandIO["Command I/O Redirection"]
        Pipes["Command Pipes"]
        Grep["Command Grep"]
        Loops["Iteration/Loops"]
        
        Parser --> CommandIO
        Parser --> Pipes
        Parser --> Grep
        Parser --> Loops
    end
```

These components work together to provide a rich command-line interface:

1. **Command Parser** - Parses the command string into tokens
2. **Argument Parser** - Processes arguments based on command definitions
3. **Descriptor Lookup** - Finds the appropriate command descriptor
4. **Command Handler** - Executes the command logic
5. **Macro Engine** - Processes and expands command macros
6. **Alias Resolver** - Resolves command aliases to their actual commands

The system also supports advanced features like I/O redirection, command pipes, grep-like filtering, and iterative command execution.

Sources: [librz/core/cmd/cmd.c:1-100](), [librz/core/cmd_api.c]()

## Integration with Core Functionality

The command system is deeply integrated with Rizin's core functionality, providing access to all the framework's capabilities.

```mermaid
graph TD
    subgraph "Command System Integration"
        RzCmd["RzCmd"]
        
        RzCmd --> RzCore["RzCore"]
        
        RzCore --> RzAnalysis["RzAnalysis (Binary Analysis)"]
        RzCore --> RzBin["RzBin (Binary Parsing)"]
        RzCore --> RzIO["RzIO (I/O Subsystem)"]
        RzCore --> RzDebug["RzDebug (Debugging)"]
        RzCore --> RzConfig["RzConfig (Configuration)"]
        RzCore --> RzFlag["RzFlag (Flags/Labels)"]
        RzCore --> RzSearch["RzSearch (Pattern Matching)"]
    end
```

Command handlers receive a pointer to the `RzCore` structure, giving them access to all the major subsystems:

- **Analysis** - Static and dynamic code analysis
- **Binary** - Binary file parsing and information
- **I/O** - File access and memory mapping
- **Debug** - Debugging and runtime analysis
- **Configuration** - Framework settings
- **Flags** - Named memory locations
- **Search** - Pattern matching and searching

This integration ensures that the command system can provide a comprehensive interface to all of Rizin's capabilities.

Sources: [librz/include/rz_core.h:245-354](), [librz/core/core.c:274-354]()

## Command Output and State Management

Rizin's command system includes a flexible output system that supports various output formats:

```mermaid
graph TD
    subgraph "Command Output System"
        Handler["Command Handler"]
        StateOutput["RzCmdStateOutput"]
        
        Handler --> ReturnStatus["Return Status"]
        Handler --> StateOutput
        
        StateOutput --> StandardMode["Standard Output"]
        StateOutput --> JSONMode["JSON Output"]
        StateOutput --> TableMode["Table Output"]
        StateOutput --> RizinMode["Rizin Output"]
        StateOutput --> QuietMode["Quiet Output"]
        StateOutput --> RawMode["Raw Output"]
    end
```

Commands can output data in different formats based on the output mode, providing flexibility for both human users and programmatic interfaces. The `RzCmdStateOutput` structure manages the output state and format, ensuring consistent presentation across commands.

Additionally, command handlers return status codes that indicate success, failure, or other conditions like requests to exit the application.

Sources: [librz/include/rz_cmd.h:17-23](), [librz/core/cmd/cmd.c:300-400]()

## Extensibility through Plugins

The command system is designed to be extensible through plugins, allowing third-party code to add new commands:

```mermaid
graph TD
    subgraph "Core Commands"
        CoreCommands["Built-in Commands"]
        CoreCommands --> CoreRzCmd["RzCmd"]
    end
    
    subgraph "Plugin Commands"
        PluginManager["Plugin Manager"]
        Plugin1["Plugin 1"]
        Plugin2["Plugin 2"]
        PluginN["Plugin N"]
        
        PluginManager --> Plugin1
        PluginManager --> Plugin2
        PluginManager --> PluginN
        
        Plugin1 --> RegisterCmd1["Register Commands"]
        Plugin2 --> RegisterCmd2["Register Commands"]
        PluginN --> RegisterCmdN["Register Commands"]
        
        RegisterCmd1 --> CoreRzCmd
        RegisterCmd2 --> CoreRzCmd
        RegisterCmdN --> CoreRzCmd
    end
```

Plugins can register their own commands with the command system, extending the functionality of Rizin while maintaining a consistent interface. The plugin system uses a standardized API for registering commands, ensuring that plugin commands behave the same way as core commands.

Sources: [librz/core/core.c:416-421](), [librz/core/cplugin.c]()

## Command System Initialization

During core initialization, the command system is set up and commands are registered:

```mermaid
sequenceDiagram
    participant RzCore as "RzCore"
    participant RzCmd as "RzCmd"
    participant CmdDesc as "Command Descriptors"
    participant Plugins as "Plugins"
    
    RzCore->>RzCmd: rz_cmd_new()
    RzCmd->>RzCmd: Initialize structures
    RzCore->>RzCmd: rz_core_cmd_init()
    RzCmd->>CmdDesc: Register root descriptor
    RzCmd->>CmdDesc: Register core commands
    RzCore->>Plugins: Load plugins
    Plugins->>RzCmd: Register plugin commands
```

The initialization process creates the `RzCmd` structure, registers the root command descriptor, and then registers all core commands. After the core commands are registered, plugins are loaded and their commands are registered.

Sources: [librz/core/core.c:431-436](), [librz/core/cmd_descs/cmd_descs.c:1-50]()

## Conclusion

Rizin's command system architecture provides a powerful and flexible way to interact with the framework. The hierarchical command structure, YAML-based command definitions, and integration with core functionality create a comprehensive interface for reverse engineering tasks. The system's extensibility through plugins ensures that it can be adapted to new use cases and requirements.

Understanding the command system architecture is essential for both using Rizin effectively and extending it with new functionality. The command system forms the backbone of the user interface, translating simple text commands into complex operations on binary files and memory.

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/bfile.c](librz/bin/bfile.c)
- [librz/bin/bin.c](librz/bin/bin.c)
- [librz/bin/bobj.c](librz/bin/bobj.c)
- [librz/bin/bobj_process.c](librz/bin/bobj_process.c)
- [librz/bin/i/private.h](librz/bin/i/private.h)
- [librz/core/canalysis.c](librz/core/canalysis.c)
- [librz/core/cbin.c](librz/core/cbin.c)
- [librz/core/cconfig.c](librz/core/cconfig.c)
- [librz/core/cfile.c](librz/core/cfile.c)
- [librz/core/cmd/cmd_analysis.c](librz/core/cmd/cmd_analysis.c)
- [librz/core/cmd/cmd_open.c](librz/core/cmd/cmd_open.c)
- [librz/core/cmd/cmd_print.c](librz/core/cmd/cmd_print.c)
- [librz/core/cmd_descs/cmd_analysis.yaml](librz/core/cmd_descs/cmd_analysis.yaml)
- [librz/core/cmd_descs/cmd_descs.c](librz/core/cmd_descs/cmd_descs.c)
- [librz/core/cmd_descs/cmd_descs.h](librz/core/cmd_descs/cmd_descs.h)
- [librz/core/cmd_descs/cmd_descs.yaml](librz/core/cmd_descs/cmd_descs.yaml)
- [librz/core/cmd_descs/cmd_open.yaml](librz/core/cmd_descs/cmd_open.yaml)
- [librz/core/cmd_descs/cmd_print.yaml](librz/core/cmd_descs/cmd_print.yaml)
- [librz/core/cmd_descs/meson.build](librz/core/cmd_descs/meson.build)
- [librz/core/core.c](librz/core/core.c)
- [librz/core/core_private.h](librz/core/core_private.h)
- [librz/core/cprint.c](librz/core/cprint.c)
- [librz/core/disasm.c](librz/core/disasm.c)
- [librz/core/meson.build](librz/core/meson.build)
- [librz/core/tui/panels.c](librz/core/tui/panels.c)
- [librz/core/tui/visual.c](librz/core/tui/visual.c)
- [librz/core/tui/vmenus.c](librz/core/tui/vmenus.c)
- [librz/debug/dsession.c](librz/debug/dsession.c)
- [librz/include/rz_analysis.h](librz/include/rz_analysis.h)
- [librz/include/rz_bin.h](librz/include/rz_bin.h)
- [librz/include/rz_core.h](librz/include/rz_core.h)
- [librz/include/rz_util/rz_json.h](librz/include/rz_util/rz_json.h)
- [librz/include/rz_util/rz_pj.h](librz/include/rz_util/rz_pj.h)
- [librz/include/rz_util/rz_str.h](librz/include/rz_util/rz_str.h)
- [librz/main/rz-bin.c](librz/main/rz-bin.c)
- [librz/util/json_parser.c](librz/util/json_parser.c)
- [librz/util/pj.c](librz/util/pj.c)
- [librz/util/str.c](librz/util/str.c)
- [test/db/analysis/vars](test/db/analysis/vars)
- [test/db/cmd/cmd_0](test/db/cmd/cmd_0)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/cmd/cmd_print](test/db/cmd/cmd_print)
- [test/db/formats/elf/elf-relro](test/db/formats/elf/elf-relro)
- [test/db/tools/rz_bin](test/db/tools/rz_bin)
- [test/unit/test_json.c](test/unit/test_json.c)
- [test/unit/test_str.c](test/unit/test_str.c)
- [test/unit/test_util.c](test/unit/test_util.c)

</details>



This document provides an overview of the primary data structures that form the backbone of Rizin's core functionality. These structures are responsible for managing the state of the reverse engineering session, handling files, managing commands, and coordinating between various subsystems like analysis, debugging, IO, and binary parsing.

For information about command handling implementation, see [Command System Architecture](#2.1). For details about memory management and IO subsystem, see [IO Subsystem](#5).

## Core Structure Overview

At the heart of Rizin lies the `RzCore` structure, which serves as the central coordinator for all operations within the framework. This structure maintains references to all major subsystems and manages the global state of the reverse engineering session.

```mermaid
classDiagram
    direction TB
    class "RzCore" {
        +RzAnalysis *analysis
        +RzBin *bin
        +RzIO *io
        +RzConfig *config
        +RzCons *cons
        +RzCoreFile *file
        +RzList *files
        +ut64 offset
        +ut32 blocksize
        +ut8 *block
        +RzCmd *rcmd
        +RzDebug *dbg
        +RzFlag *flags
        +RzCoreSeekHistory seek_history
    }
    
    "RzCore" --> "RzAnalysis"
    "RzCore" --> "RzBin" 
    "RzCore" --> "RzIO"
    "RzCore" --> "RzCons"
    "RzCore" --> "RzCoreFile"
    "RzCore" --> "RzCmd"
    "RzCore" --> "RzDebug"
    "RzCore" --> "RzFlag"
```

Sources: [librz/include/rz_core.h:245-354](), [librz/core/core.c:16-26]()

The `RzCore` structure acts as a central hub that connects all the major components of Rizin. It contains pointers to critical subsystems such as analysis, binary parsing, I/O, debugging, and command processing, enabling seamless interaction between these components.

## RzCoreFile: File Management

Rizin uses the `RzCoreFile` structure to represent files opened within the framework. This structure is essential for maintaining file state and associated metadata.

```mermaid
classDiagram
    direction TB
    class "RzCore" {
        +RzCoreFile *file
        +RzList *files
    }
    
    class "RzCoreFile" {
        +RzCore *core
        +int dbg
        +int fd
        +RzPVector binfiles
        +RzPVector extra_files
        +RzPVector maps
    }
    
    class "RzBinFile" {
        +RzBinObject *o
        +ut32 id
    }
    
    class "RzIOMap" {
        +ut64 itv.addr
        +ut64 itv.size
        +int perm
        +void *user
    }
    
    class "RzCoreIOMapInfo" {
        +RzCoreFile *cf
        +int perm_orig
    }
    
    "RzCore" --> "RzCoreFile" : manages
    "RzCoreFile" --> "RzBinFile" : contains
    "RzCoreFile" --> "RzIOMap" : maps
    "RzIOMap" --> "RzCoreIOMapInfo" : user data
```

Sources: [librz/include/rz_core.h:129-153](), [librz/core/cfile.c:1-13]()

The `RzCoreFile` structure creates a bridge between the core and various file-related components, including:

- Binary files (`RzBinFile`) loaded for analysis
- Additional files opened during mapping
- Memory maps (`RzIOMap`) created as a result of loading the file
- File descriptors and debugging flags

Each `RzCoreFile` maintains its own set of memory maps and binary files, allowing Rizin to handle multiple files simultaneously while keeping their contexts separate.

## Navigation and History Management

Rizin provides a sophisticated navigation system through the use of seek history, allowing users to easily move through a binary and return to previously visited locations.

```mermaid
classDiagram
    direction TB
    class "RzCore" {
        +ut64 offset
        +RzCoreSeekHistory seek_history
    }
    
    class "RzCoreSeekHistory" {
        +RzVector undos
        +RzVector redos
        +bool saved_set
        +RzCoreSeekItem saved_item
    }
    
    class "RzCoreSeekItem" {
        +ut64 offset
        +int cursor
        +bool is_current
        +int idx
    }
    
    "RzCore" --> "RzCoreSeekHistory" : contains
    "RzCoreSeekHistory" --> "RzCoreSeekItem" : stores
```

Sources: [librz/include/rz_core.h:119-127](), [librz/include/rz_core.h:238-243](), [librz/core/core.c:464-482]()

The seek history system in Rizin enables:

- Tracking previously visited locations in a file
- Undo/redo navigation through the seek history
- Saving specific positions of interest
- Maintaining cursor position alongside offset information

When a user navigates through a binary, the `RzCoreSeekHistory` structure tracks their movement, storing each location as an `RzCoreSeekItem`. This allows for efficient navigation with undo/redo capabilities, enhancing the user experience during reverse engineering sessions.

## Task Management

Rizin implements a task scheduler to manage concurrent operations, allowing users to run multiple tasks in the background while continuing to interact with the framework.

```mermaid
classDiagram
    direction TB
    class "RzCore" {
        +RzCoreTaskScheduler tasks
    }
    
    class "RzCoreTaskScheduler" {
        +RzCoreTaskContextSwitch ctx_switch
        +RzCoreTaskBreak break_cb
        +int task_id_next
        +RzList *tasks
        +RzList *tasks_queue
        +RzList *oneshot_queue
        +RzCoreTask *current_task
        +RzCoreTask *main_task
        +RzThreadLock *lock
        +int tasks_running
        +bool oneshot_running
    }
    
    class "RzCoreTask" {
        +int id
        +bool state
        +bool transient
        +void *user
    }
    
    "RzCore" --> "RzCoreTaskScheduler" : contains
    "RzCoreTaskScheduler" --> "RzCoreTask" : manages
```

Sources: [librz/include/rz_core.h:202-229](), [librz/core/core.c:5-26]()

The task management system provides:

- Background processing for time-consuming operations
- Context switching between different tasks
- Thread synchronization through locks
- Support for transient and persistent tasks
- One-shot queue for quick execution of tasks

This system allows users to perform multiple operations concurrently, such as analyzing a binary while continuing to explore its contents, significantly improving workflow efficiency.

## Plugin System

Rizin's plugin architecture enables extensibility across the framework, allowing developers to add new functionality without modifying the core codebase.

```mermaid
classDiagram
    direction TB
    class "RzCore" {
        +HtSP *plugins
        +HtSP *plugin_configs
    }
    
    class "RzCorePlugin" {
        +const char *name
        +const char *desc
        +const char *license
        +const char *author
        +const char *version
        +RzCorePluginCallback init
        +RzCorePluginCallback fini
        +RzCorePluginCallback analysis
    }
    
    "RzCore" --> "RzCorePlugin" : loads
```

Sources: [librz/include/rz_core.h:98-109](), [librz/core/core.c:417-420](), [librz/core/meson.build:1-12]()

The plugin system supports:

- Dynamic loading of plugins
- Plugin-specific configurations
- Lifecycle management (initialization and finalization)
- Event callbacks for analysis and other operations
- Plugin dependency resolution

Plugins in Rizin can extend various aspects of the framework, from adding support for new file formats to implementing custom analysis algorithms, making the system highly adaptable to specific use cases.

## Command Processing

At the heart of Rizin's user interface is a sophisticated command processing system that handles user input and dispatches it to the appropriate handlers.

```mermaid
classDiagram
    direction TB
    class "RzCore" {
        +RzCmd *rcmd
        +RzCmdDescriptor root_cmd_descriptor
        +RzList *cmd_descriptors
        +char *cmdqueue
        +char *lastcmd
    }
    
    class "RzCmd" {
        +void *data
        +RzCmdDesc *root_cmd_desc
        +HtSP *ts_symbols_ht
        +RzList *lcmds
    }
    
    class "RzCmdDesc" {
        +char *name
        +RzCmdDescType type
        +RzCmdDescCallback cb
        +RzCmdDescDetail *help_detail
        +RzCmdDescDetailEntry *help_detail_entries
    }
    
    "RzCore" --> "RzCmd" : contains
    "RzCmd" --> "RzCmdDesc" : manages
```

Sources: [librz/include/rz_core.h:263-285](), [librz/core/cmd_descs/cmd_descs.h:1-80](), [librz/core/cmd_descs/cmd_descs.yaml:1-8]()

The command processing system provides:

- Parsing and execution of user commands
- Command history tracking
- Command queuing for batch processing
- Detailed help and documentation for commands
- Support for command aliases and macros

This system forms the primary interface through which users interact with Rizin, whether through the command-line interface or programmatic API calls.

## Autocomplete System

To improve user experience, Rizin implements an autocomplete system that suggests command completions based on context.

```mermaid
classDiagram
    direction TB
    class "RzCore" {
        +RzCoreAutocomplete *autocomplete
        +int autocomplete_type
    }
    
    class "RzCoreAutocomplete" {
        +const char *cmd
        +int length
        +int n_subcmds
        +bool locked
        +int type
        +RzCoreAutocomplete **subcmds
    }
    
    "RzCore" --> "RzCoreAutocomplete" : contains
```

Sources: [librz/include/rz_core.h:166-192](), [librz/core/core.c:493-493]()

The autocomplete system features:

- Context-aware command suggestions
- Hierarchical command structure representation
- Support for different autocomplete types (flags, files, functions, etc.)
- Locking mechanism to prevent unwanted modifications
- Dynamic subcategory completion

This system significantly enhances usability by reducing the cognitive load on users, especially for complex or rarely used commands.

## Integration with Subsystems

The `RzCore` structure serves as the central integration point for all subsystems in Rizin, creating a cohesive framework for reverse engineering.

```mermaid
graph TB
    subgraph "Core System"
        Core["RzCore"]
    end
    
    subgraph "Analysis Subsystem"
        Analysis["RzAnalysis"]
        Functions["Functions"]
        Blocks["Basic Blocks"]
        Vars["Variables"]
        XRefs["Cross-References"]
    end
    
    subgraph "Binary Parsing"
        Bin["RzBin"]
        Sections["Sections"]
        Symbols["Symbols"]
        Imports["Imports"]
        Strings["Strings"]
    end
    
    subgraph "IO Subsystem"
        IO["RzIO"]
        Maps["Memory Maps"]
        Desc["File Descriptors"]
        Cache["IO Cache"]
    end
    
    subgraph "Debug Subsystem"
        Debug["RzDebug"]
        Regs["Registers"]
        Memory["Memory Access"]
        Breakpoints["Breakpoints"]
    end
    
    Core --> Analysis
    Core --> Bin
    Core --> IO
    Core --> Debug
    
    Analysis --> Functions
    Analysis --> Blocks
    Analysis --> Vars
    Analysis --> XRefs
    
    Bin --> Sections
    Bin --> Symbols
    Bin --> Imports
    Bin --> Strings
    
    IO --> Maps
    IO --> Desc
    IO --> Cache
    
    Debug --> Regs
    Debug --> Memory
    Debug --> Breakpoints
```

Sources: [librz/include/rz_core.h:245-354](), [librz/core/core.c:20-20]()

Key integration points include:

- Analysis subsystem for code analysis and function discovery
- Binary parsing for extracting metadata from executables
- I/O subsystem for file and memory access
- Debug subsystem for dynamic analysis and runtime manipulation
- Flags and search for marking and finding patterns
- Console for user interaction and output formatting

This tight integration allows data to flow seamlessly between subsystems, creating a powerful and flexible environment for reverse engineering tasks.

## Memory Management

Rizin implements a block-based approach to memory management, allowing efficient access to binary data during analysis.

```mermaid
classDiagram
    direction TB
    class "RzCore" {
        +ut64 offset
        +ut32 blocksize
        +ut32 blocksize_max
        +ut8 *block
        +bool tmpseek
    }
    
    class "RzCoreFile" {
        +RzPVector maps
    }
    
    class "RzIOMap" {
        +ut64 itv.addr
        +ut64 itv.size
        +int perm
    }
    
    "RzCore" --> "RzCoreFile" : manages
    "RzCoreFile" --> "RzIOMap" : contains
```

Sources: [librz/include/rz_core.h:258-262](), [librz/core/core.c:485-490]()

The memory management system features:

- Block-based access to binary data
- Configurable block size with maximum limits
- Temporary seeking without affecting the global offset
- Memory mapping for efficient address space representation
- Permission management for memory regions

This system provides a balance between performance and memory usage, allowing Rizin to handle large binaries efficiently while maintaining responsive analysis capabilities.

## Event Handling

Rizin uses an event system to manage asynchronous operations and notify components about state changes.

```mermaid
classDiagram
    direction TB
    class "RzCore" {
        +RzEvent *ev
        +bool log_events
    }
    
    class "RzEvent" {
        +RzList *callbacks
        +RzReg *reg
    }
    
    class "RzEventCallback" {
        +int type
        +RzEventCallback cb
        +void *user
    }
    
    "RzCore" --> "RzEvent" : contains
    "RzEvent" --> "RzEventCallback" : manages
```

Sources: [librz/include/rz_core.h:334-337]()

The event system supports:

- Registration of callbacks for specific event types
- Event logging for debugging and troubleshooting
- User-defined event handlers
- Event propagation across subsystems

This system enables loosely coupled components to react to changes in the framework's state, promoting a more modular and maintainable architecture.

## Visual and UI Components

While Rizin is primarily a command-line tool, it includes structures to support visual modes and graphical representations.

```mermaid
classDiagram
    direction TB
    class "RzCore" {
        +void *visual
        +RzList *gadgets
        +bool scr_gadgets
        +bool vmode
    }
    
    class "RzCoreVisual" {
        +ut64 addr
        +int color
        +bool rainbow
        +bool zoom
    }
    
    class "RzCoreGadget" {
        +int x
        +int y
        +int w
        +int h
        +char *cmd
    }
    
    "RzCore" --> "RzCoreVisual" : visual
    "RzCore" --> "RzCoreGadget" : gadgets
```

Sources: [librz/include/rz_core.h:194-200](), [librz/core/tui/visual.c:15-21](), [librz/core/tui/panels.c:1-1]()

The visual and UI components provide:

- Visual mode for navigating binaries
- Gadgets for creating custom visual elements
- Graph visualization for code and data relationships
- Panel interface for multi-view analysis
- Color and formatting options for better visualization

These components enhance the user experience by providing visual representations of complex data structures and relationships, making it easier to understand the binary being analyzed.

## Summary

The core data structures in Rizin form a cohesive framework that enables powerful reverse engineering capabilities. From the central `RzCore` structure to specialized components for task management, file handling, and subsystem integration, these structures work together to create a flexible and extensible environment for binary analysis.

Understanding these core data structures is essential for both users and developers seeking to extend or modify Rizin's functionality, as they form the foundation upon which all other capabilities are built.

Sources: [librz/include/rz_core.h:245-354](), [librz/core/core.c:1-26](), [librz/core/cfile.c:1-13]()

---

# Page: Binary Analysis

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/bfile.c](librz/bin/bfile.c)
- [librz/bin/bin.c](librz/bin/bin.c)
- [librz/bin/bobj.c](librz/bin/bobj.c)
- [librz/bin/bobj_process.c](librz/bin/bobj_process.c)
- [librz/bin/format/elf/elf.c](librz/bin/format/elf/elf.c)
- [librz/bin/format/elf/elf.h](librz/bin/format/elf/elf.h)
- [librz/bin/format/elf/elf_dynamic.c](librz/bin/format/elf/elf_dynamic.c)
- [librz/bin/format/elf/elf_info.c](librz/bin/format/elf/elf_info.c)
- [librz/bin/format/elf/elf_misc.c](librz/bin/format/elf/elf_misc.c)
- [librz/bin/format/elf/elf_notes.c](librz/bin/format/elf/elf_notes.c)
- [librz/bin/format/elf/elf_relocs.c](librz/bin/format/elf/elf_relocs.c)
- [librz/bin/format/elf/elf_sections.c](librz/bin/format/elf/elf_sections.c)
- [librz/bin/format/elf/elf_segments.c](librz/bin/format/elf/elf_segments.c)
- [librz/bin/format/elf/elf_strtab.c](librz/bin/format/elf/elf_strtab.c)
- [librz/bin/format/elf/elf_symbols.c](librz/bin/format/elf/elf_symbols.c)
- [librz/bin/i/private.h](librz/bin/i/private.h)
- [librz/bin/meson.build](librz/bin/meson.build)
- [librz/bin/p/bin_elf.inc](librz/bin/p/bin_elf.inc)
- [librz/core/cbin.c](librz/core/cbin.c)
- [librz/core/cfile.c](librz/core/cfile.c)
- [librz/core/cmd/cmd_open.c](librz/core/cmd/cmd_open.c)
- [librz/core/cmd_descs/cmd_open.yaml](librz/core/cmd_descs/cmd_open.yaml)
- [librz/include/rz_bin.h](librz/include/rz_bin.h)
- [librz/main/rz-bin.c](librz/main/rz-bin.c)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/formats/elf/elf-relarm](test/db/formats/elf/elf-relarm)
- [test/db/formats/elf/elf-relro](test/db/formats/elf/elf-relro)
- [test/db/formats/elf/reloc](test/db/formats/elf/reloc)
- [test/db/tools/rz_bin](test/db/tools/rz_bin)

</details>



## Purpose and Scope

This document provides an overview of Rizin's binary analysis capabilities, which allow the tool to understand, parse, and extract meaningful information from a variety of binary file formats. Binary analysis serves as the foundation for most other features in Rizin, as it provides the necessary context about the target binary including its architecture, symbols, sections, imports, and more.

For information about specific code analysis algorithms, see [Code Analysis](#3.2).

## Architecture of Binary Analysis

The binary analysis subsystem in Rizin is built around several key components that work together to load, parse, and make sense of binary files in various formats.

```mermaid
graph TD
    subgraph "Binary Analysis Components"
        RzBin["RzBin"] --> RzBinPlugin["RzBinPlugin\n(Format Handlers)"]
        RzBin --> RzBinFile["RzBinFile\n(File Container)"]
        RzBin --> RzBinXtrPlugin["RzBinXtrPlugin\n(Extractors)"]
        RzBinFile --> RzBinObject["RzBinObject\n(Parsed Binary)"]
        RzBinObject --> BinaryInfo["Binary Info\n(Arch, OS, etc.)"]
        RzBinObject --> Maps["Maps"]
        RzBinObject --> Sections["Sections"]
        RzBinObject --> Symbols["Symbols"]
        RzBinObject --> Imports["Imports"]
        RzBinObject --> Exports["Exports"] 
        RzBinObject --> Relocs["Relocations"]
        RzBinObject --> Strings["Strings"]
        RzBinObject --> Classes["Classes"]
        RzBinObject --> Resources["Resources"]
        RzBinObject --> Entries["Entry Points"]
        RzBinPlugin --> ELF["ELF Plugin"]
        RzBinPlugin --> PE["PE Plugin"]
        RzBinPlugin --> MachO["Mach-O Plugin"]
        RzBinPlugin --> Others["..."]
    end
```

Sources: [librz/include/rz_bin.h:295-333](), [librz/include/rz_bin.h:368-405](), [librz/bin/bin.c:368-405]()

### Key Components

1. **RzBin**: The main container for binary analysis, managing plugins and providing the API for binary information access.

2. **RzBinFile**: Represents a loaded binary file, maintaining the file descriptor, buffer, and other file-specific information.

3. **RzBinObject**: Contains the parsed binary data and extracted information including sections, symbols, imports, etc.

4. **RzBinPlugin**: Interface implemented by format-specific plugins (ELF, PE, Mach-O, etc.) that handle the parsing of different binary formats.

5. **RzBinXtrPlugin**: Interface for plugins that can extract files from archives or compound formats (like fatmach0).

## Binary Loading Process

When Rizin loads a binary file, it goes through several steps to identify the format, parse the file, and extract useful information.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Core as "RzCore"
    participant Bin as "RzBin"
    participant IO as "RzIO"
    participant Plugin as "RzBinPlugin"
    
    User->>Core: rz_core_file_open_load()
    Core->>IO: Open file
    IO-->>Core: File descriptor
    Core->>Bin: rz_core_bin_load()
    Bin->>Bin: rz_bin_open()
    Bin->>IO: Read file content
    IO-->>Bin: File content
    Bin->>Bin: Detect format
    alt Format detected
        Bin->>Plugin: load_buffer()
        Plugin->>Plugin: Parse binary
        Plugin-->>Bin: Parsed information
    else Format not detected
        Bin->>Bin: Use "any" plugin
    end
    Bin->>Bin: Create RzBinObject
    Bin->>Core: Apply binary info
    Core->>Core: rz_core_bin_apply_all_info()
    Core-->>User: Binary loaded
```

Sources: [librz/core/cfile.c:192-226](), [librz/bin/bin.c:221-234](), [librz/bin/bin.c:258-303]()

### Binary Loading Steps

1. **File Opening**: The file is opened using `rz_core_file_open_load()`, which creates an `RzCoreFile` and prepares for loading.

2. **Format Detection**: Rizin tries to detect the file format by examining its content through various `check_buffer()` methods from available plugins.

3. **Plugin Selection**: Based on the detected format, the appropriate `RzBinPlugin` is selected to handle the parsing.

4. **Information Extraction**: The plugin extracts information from the binary, including architecture, OS, sections, symbols, etc.

5. **Information Application**: The extracted information is applied to the analysis context through functions like `rz_core_bin_apply_all_info()`.

## Binary Information Extraction

Rizin extracts a wide variety of information from binary files, which is then used for analysis, debugging, and visualization.

```mermaid
graph TD
    subgraph "Binary Information Types"
        RzBinObject["RzBinObject"] --- BinaryInfo["RzBinInfo\n(Basic Information)"]
        RzBinObject --- Sections["RzBinSection\n(Code/Data Segments)"]
        RzBinObject --- Symbols["RzBinSymbol\n(Functions/Variables)"]
        RzBinObject --- Imports["RzBinImport\n(External Functions)"]
        RzBinObject --- Exports["Exports"]
        RzBinObject --- Relocs["RzBinReloc\n(Address Relocations)"]
        RzBinObject --- Strings["RzBinString\n(String Constants)"]
        RzBinObject --- Classes["RzBinClass\n(OOP Classes)"]
        RzBinObject --- EntryPoints["RzBinAddr\n(Entry Points)"]
        RzBinObject --- Libraries["Libraries"]
        RzBinObject --- Resources["Resources"]
        RzBinObject --- DwarfInfo["Debug Information"]
    end
    
    subgraph "Information Details"
        BinaryInfo --> Architecture["Architecture"]
        BinaryInfo --> OperatingSystem["Operating System"]
        BinaryInfo --> Bits["Bits (32/64)"]
        BinaryInfo --> Endianness["Endianness"]
        BinaryInfo --> BaseAddress["Base Address"]
        BinaryInfo --> CompilerInfo["Compiler"]
        
        Sections --> SectionName["Name"]
        Sections --> SectionVirtualAddress["Virtual Address"]
        Sections --> SectionPhysicalAddress["Physical Address"]
        Sections --> SectionSize["Size"]
        Sections --> SectionPermissions["Permissions (rwx)"]
        
        Symbols --> SymbolName["Name"]
        Symbols --> SymbolAddress["Address"]
        Symbols --> SymbolType["Type (Function/Object)"]
        Symbols --> SymbolBinding["Binding (Local/Global)"]
        Symbols --> SymbolSize["Size"]
    end
```

Sources: [librz/include/rz_bin.h:245-282](), [librz/include/rz_bin.h:650-679](), [librz/include/rz_bin.h:580-615]()

### Types of Binary Information

1. **Basic Information (RzBinInfo)**: General information about the binary, including architecture, OS, bits, endianness, base address, etc.

2. **Sections (RzBinSection)**: Information about code and data sections in the binary, including address, size, and permissions.

3. **Symbols (RzBinSymbol)**: Function and variable symbols, including name, address, type, and size.

4. **Imports (RzBinImport)**: External functions and libraries imported by the binary.

5. **Relocations (RzBinReloc)**: Address relocations for position-independent code or dynamic linking.

6. **Strings (RzBinString)**: String constants found in the binary.

7. **Classes (RzBinClass)**: Object-oriented classes found in the binary (for languages like C++, Java, etc.).

8. **Entry Points (RzBinAddr)**: Entry points in the binary, including main, init, and fini.

9. **Debug Information**: DWARF or other debug information if available.

## Plugin System

Rizin's binary analysis system is highly extensible through a plugin architecture that allows support for many different binary formats.

```mermaid
graph TD
    subgraph "Binary Plugin System"
        RzBin["RzBin"] --> PluginRegistry["Plugin Registry\n(HtSP *plugins)"]
        PluginRegistry --> PluginInterfaces["Plugin Interfaces"]
        PluginInterfaces --> BinPlugin["RzBinPlugin\n(Binary Formats)"]
        PluginInterfaces --> XtrPlugin["RzBinXtrPlugin\n(Extractors)"]
        
        BinPlugin --> FormatPlugins["Format Plugins"]
        FormatPlugins --> ELF["ELF Plugin"]
        FormatPlugins --> PE["PE Plugin"]
        FormatPlugins --> MachO["Mach-O Plugin"]
        FormatPlugins --> Java["Java Plugin"]
        FormatPlugins --> COFF["COFF Plugin"]
        FormatPlugins --> Dex["DEX Plugin"]
        FormatPlugins --> Wasm["WebAssembly Plugin"]
        FormatPlugins --> Others["...Other Formats"]
        
        XtrPlugin --> ExtractorPlugins["Extractor Plugins"]
        ExtractorPlugins --> FatMachO["Fat Mach-O Extractor"]
        ExtractorPlugins --> OtherExtractors["Other Extractors"]
        
        RzBin --> PluginLifecycle["Plugin Lifecycle"]
        PluginLifecycle --> Registration["Registration\nrz_bin_plugin_add()"]
        PluginLifecycle --> Selection["Selection\nrz_bin_get_binplugin_by_buffer()"]
        PluginLifecycle --> Usage["Usage\nplugin->load_buffer()"]
        PluginLifecycle --> Cleanup["Cleanup\nplugin->destroy()"]
    end
```

Sources: [librz/bin/bin.c:418-471](), [librz/bin/meson.build:1-55](), [librz/include/rz_bin.h:469-518]()

### Plugin Architecture

1. **Plugin Registration**: Plugins are registered with `rz_bin_plugin_add()` during initialization.

2. **Plugin Selection**: When a binary is loaded, Rizin selects the appropriate plugin based on file format detection.

3. **Plugin Interface**: Each plugin implements a standard interface (`RzBinPlugin`) with methods for extracting information from its supported format.

4. **Plugin Methods**: Key methods include:
   - `check_buffer()`: Check if a buffer contains data in the supported format
   - `load_buffer()`: Load and parse a buffer containing binary data
   - `symbols()`, `sections()`, `imports()`, etc.: Extract specific information from the binary

### Supported Formats

Rizin supports a wide range of binary formats through its plugin system, including:

| Format | Description | Plugin |
|--------|-------------|--------|
| ELF | Executable and Linkable Format (Linux/Unix) | bin_elf.c |
| PE | Portable Executable (Windows) | bin_pe.c |
| Mach-O | Mach Object (macOS/iOS) | bin_mach0.c |
| Java Class | Java Bytecode | bin_java.c |
| DEX | Dalvik Executable (Android) | bin_dex.c |
| WebAssembly | WebAssembly Binary Format | bin_wasm.c |
| COFF | Common Object File Format | bin_coff.c |
| TE | Terse Executable (UEFI) | bin_te.c |
| NE | New Executable (16-bit Windows) | bin_ne.c |
| MZ | DOS MZ executable | bin_mz.c |

Sources: [librz/bin/meson.build:1-55]()

## Binary Information Application

Once the binary information is extracted, it's applied to the analysis to provide context for disassembly, debugging, and other operations.

```mermaid
graph TD
    subgraph "Binary Information Application"
        RzCore["RzCore"] --> BinApply["rz_core_bin_apply_all_info()"]
        BinApply --> ApplyConfig["rz_core_bin_apply_config()\n(Architecture, OS, etc.)"]
        BinApply --> ApplyMain["rz_core_bin_apply_main()\n(Entry point)"]
        BinApply --> ApplyDwarf["rz_core_bin_apply_dwarf()\n(Debug info)"]
        BinApply --> ApplyEntries["rz_core_bin_apply_entry()\n(Entries)"]
        BinApply --> ApplyMaps["rz_core_bin_apply_maps()\n(Memory maps)"]
        BinApply --> ApplySections["rz_core_bin_apply_sections()\n(Sections)"]
        BinApply --> ApplyRelocs["rz_core_bin_apply_relocs()\n(Relocations)"]
        BinApply --> ApplyImports["rz_core_bin_apply_imports()\n(Imports)"]
        BinApply --> ApplySymbols["rz_core_bin_apply_symbols()\n(Symbols)"]
        BinApply --> ApplyClasses["rz_core_bin_apply_classes()\n(Classes)"]
        BinApply --> ApplyStrings["rz_core_bin_apply_strings()\n(Strings)"]
        BinApply --> ApplyResources["rz_core_bin_apply_resources()\n(Resources)"]
    end

    subgraph "Analysis Impact"
        ApplyConfig --> SetArch["Set architecture"]
        ApplyConfig --> SetBits["Set bits"]
        ApplyConfig --> SetOS["Set OS"]
        ApplyConfig --> SetEndian["Set endianness"]
        
        ApplySections --> CreateFlags["Create section flags"]
        ApplySections --> SetMetadata["Set section metadata"]
        
        ApplySymbols --> CreateFunctionFlags["Create function flags"]
        ApplySymbols --> AddToAnalysis["Add to analysis"]
        
        ApplyImports --> CreateXrefs["Create cross-references"]
        
        ApplyStrings --> CreateStringFlags["Create string flags"]
        ApplyStrings --> SetStringMetadata["Set string metadata"]
    end
```

Sources: [librz/core/cbin.c:241-318](), [librz/core/cbin.c:511-554](), [librz/core/cbin.c:618-633]()

### Information Application Process

1. **Configuration Application**: Basic information like architecture, bits, and OS is applied to configure the analysis environment.

2. **Section Application**: Sections are mapped into memory and flags are created to mark their boundaries.

3. **Symbol Application**: Symbols are converted to flags and added to the analysis database as functions, variables, etc.

4. **Relocation Application**: Relocations are applied to adjust addresses in position-independent code.

5. **String Application**: Strings are identified and flagged for easy reference.

6. **Entry Point Application**: Entry points are identified and marked, including main, init, and fini functions.

### Integration with Analysis

The binary information feeds directly into the analysis subsystem, providing critical context:

1. **Architecture**: Determines which disassembly plugin to use
2. **Sections**: Defines code and data boundaries
3. **Symbols**: Provides function names and boundaries
4. **Imports**: Shows external dependencies
5. **Relocations**: Adjusts addresses for position-independent code
6. **Strings**: Enhances function analysis with string references

## Command Interface

Rizin provides several commands to interact with the binary analysis system and extract information.

```mermaid
graph LR
    subgraph "Binary Analysis Commands"
        iGroup["i Commands\n(Info)"] --> iBase["i\n(Basic Info)"]
        iGroup --> iE["ie\n(Entry Points)"]
        iGroup --> iI["iI\n(Binary Info)"]
        iGroup --> iS["iS\n(Sections)"]
        iGroup --> is["is\n(Symbols)"]
        iGroup --> ii["ii\n(Imports)"]
        iGroup --> iE["iE\n(Exports)"]
        iGroup --> ir["ir\n(Relocations)"]
        iGroup --> iz["iz\n(Strings)"]
        iGroup --> ic["ic\n(Classes)"]
        iGroup --> iM["iM\n(Main Address)"]
        iGroup --> iL["iL\n(Libraries)"]
        
        oGroup["o Commands\n(Open)"] --> o["o\n(Open File)"]
        oGroup --> ob["ob\n(List Open Files)"]
        oGroup --> oL["oL\n(List Supported Formats)"]
        oGroup --> om["om\n(Memory Maps)"]
    end
```

Sources: [test/db/cmd/cmd_i]()

### Key Commands

| Command | Description | Examples |
|---------|-------------|----------|
| `i` | Show basic information about the loaded binary | `i` |
| `iI` | Show detailed binary information | `iI` |
| `iS` | List sections in the binary | `iS`, `iSj` (JSON format) |
| `is` | List symbols in the binary | `is`, `isj` (JSON format) |
| `ii` | List imports in the binary | `ii`, `iij` (JSON format) |
| `ir` | List relocations in the binary | `ir`, `irj` (JSON format) |
| `iz` | List strings in the binary | `iz`, `izj` (JSON format) |
| `ic` | List classes in the binary (if applicable) | `ic`, `icj` (JSON format) |
| `ie` | List entry points in the binary | `ie`, `iej` (JSON format) |
| `iL` | List libraries in the binary | `iL`, `iLj` (JSON format) |
| `o` | Open a binary file | `o /path/to/binary` |
| `oL` | List supported file formats | `oL` |

## Binary Formats Support

Rizin supports a wide range of binary formats through its plugin system. Each format has a dedicated plugin that implements the `RzBinPlugin` interface.

```mermaid
graph TD
    subgraph "Binary Format Categories"
        Formats["Supported Formats"] --> ExecutableFormats["Executable Formats"]
        Formats --> LibraryFormats["Library Formats"]
        Formats --> ObjectFormats["Object File Formats"]
        Formats --> ArchiveFormats["Archive Formats"]
        Formats --> BytecodeFormats["Bytecode Formats"]
        Formats --> OtherFormats["Other Formats"]
        
        ExecutableFormats --> ELF["ELF\n(Linux/Unix)"]
        ExecutableFormats --> PE["PE\n(Windows)"]
        ExecutableFormats --> MachO["Mach-O\n(macOS/iOS)"]
        ExecutableFormats --> COFF["COFF"]
        ExecutableFormats --> MZ["MZ\n(DOS)"]
        ExecutableFormats --> NE["NE\n(16-bit Windows)"]
        
        LibraryFormats --> DLL["DLL\n(Windows)"]
        LibraryFormats --> SO["SO\n(Linux/Unix)"]
        LibraryFormats --> DYLIB["DYLIB\n(macOS)"]
        
        ObjectFormats --> ELFObject["ELF Object"]
        ObjectFormats --> COFF_OBJ["COFF Object"]
        ObjectFormats --> MachOObject["Mach-O Object"]
        
        BytecodeFormats --> Java["Java Class"]
        BytecodeFormats --> Dex["DEX\n(Android)"]
        BytecodeFormats --> Wasm["WebAssembly"]
        BytecodeFormats --> PYC["Python Bytecode"]
        BytecodeFormats --> LUAC["Lua Bytecode"]
    end
```

Sources: [librz/bin/meson.build:1-55]()

## Binary Analysis Process Flow

The following diagram illustrates the overall process flow of binary analysis in Rizin, from opening a file to applying the extracted information.

```mermaid
flowchart TD
    Start["Start"] --> OpenFile["Open File with RzIO"]
    OpenFile --> CreateBinFile["Create RzBinFile"]
    CreateBinFile --> DetectFormat["Detect Binary Format"]
    DetectFormat --> SelectPlugin["Select RzBinPlugin"]
    SelectPlugin --> LoadBinary["Load Binary with Plugin"]
    LoadBinary --> CreateBinObject["Create RzBinObject"]
    CreateBinObject --> ExtractInfo["Extract Binary Information"]
    
    subgraph "Information Extraction"
        ExtractInfo --> GetBasicInfo["Get Basic Info\n(Arch, OS, Bits)"]
        ExtractInfo --> GetSections["Get Sections"]
        ExtractInfo --> GetSymbols["Get Symbols"]
        ExtractInfo --> GetImports["Get Imports"]
        ExtractInfo --> GetRelocs["Get Relocations"]
        ExtractInfo --> GetStrings["Get Strings"]
        ExtractInfo --> GetEntries["Get Entry Points"]
        ExtractInfo --> GetClasses["Get Classes"]
    end
    
    ExtractInfo --> ApplyInfo["Apply Information to Analysis"]
    
    subgraph "Information Application"
        ApplyInfo --> SetArchBits["Set Architecture and Bits"]
        ApplyInfo --> MapSections["Map Sections to Memory"]
        ApplyInfo --> CreateFlags["Create Flags for Symbols"]
        ApplyInfo --> CreateXrefs["Create Cross-References"]
        ApplyInfo --> ApplyRelocs["Apply Relocations"]
        ApplyInfo --> FlagStrings["Flag Strings"]
    end
    
    ApplyInfo --> ReadyForAnalysis["Ready for Analysis"]
    ReadyForAnalysis --> End["End"]
```

Sources: [librz/core/cfile.c:192-226](), [librz/bin/bin.c:221-234](), [librz/core/cbin.c:241-318]()

## Conclusion

The binary analysis system in Rizin forms the foundation for reverse engineering and analysis operations. By extracting detailed information from binary files of various formats, it provides the necessary context for disassembly, debugging, and other analysis tasks. The plugin-based architecture allows for extensibility and support for a wide range of binary formats, making Rizin a versatile tool for reverse engineering.

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/core/cmd_descs/cmd_type.yaml](librz/core/cmd_descs/cmd_type.yaml)
- [librz/core/ctypes.c](librz/core/ctypes.c)
- [librz/include/rz_type.h](librz/include/rz_type.h)
- [librz/type/base.c](librz/type/base.c)
- [librz/type/format.c](librz/type/format.c)
- [librz/type/function.c](librz/type/function.c)
- [librz/type/helpers.c](librz/type/helpers.c)
- [librz/type/parser/c_cpp_parser.c](librz/type/parser/c_cpp_parser.c)
- [librz/type/parser/types_parser.c](librz/type/parser/types_parser.c)
- [librz/type/parser/types_storage.c](librz/type/parser/types_storage.c)
- [librz/type/path.c](librz/type/path.c)
- [librz/type/serialize_functions.c](librz/type/serialize_functions.c)
- [librz/type/serialize_types.c](librz/type/serialize_types.c)
- [librz/type/type.c](librz/type/type.c)
- [test/db/cmd/cmd_ah](test/db/cmd/cmd_ah)
- [test/db/cmd/cmd_ahi](test/db/cmd/cmd_ahi)
- [test/db/cmd/cmd_tc](test/db/cmd/cmd_tc)
- [test/db/cmd/cmd_to](test/db/cmd/cmd_to)
- [test/db/cmd/types](test/db/cmd/types)
- [test/db/formats/elf/mips](test/db/formats/elf/mips)
- [test/unit/test_type.c](test/unit/test_type.c)

</details>



The Rizin Type System provides a comprehensive framework for defining, parsing, storing, and utilizing data types during binary analysis and reverse engineering. It enables analysts to work with complex data structures, interpret memory layouts correctly, and enhance understanding of binary code through type information.

For information about type-based commands in Rizin, see the [Command System Architecture](#2.1).

## Purpose and Components

The Type System serves several critical functions in the reverse engineering process:

1. **Data Structure Definition**: Define layouts of structs, unions, enums, and other complex data types
2. **Memory Interpretation**: Correctly interpret and display memory values based on their types
3. **Function Analysis**: Associate function arguments and return values with types
4. **Variable Typing**: Assign appropriate types to variables
5. **Type Propagation**: Use type information to enhance static analysis

```mermaid
graph TD
    subgraph "Type System Components"
        TypeDB["RzTypeDB"] --> BaseTypes["Base Types"]
        TypeDB --> Formats["Type Formats"]
        TypeDB --> Callables["Callable Types"]
        TypeDB --> Parser["Type Parser"]
        
        BaseTypes --> Structs["Structures"]
        BaseTypes --> Unions["Unions"]
        BaseTypes --> Enums["Enumerations"]
        BaseTypes --> Typedefs["Typedefs"]
        BaseTypes --> Atomic["Atomic Types"]
        
        Parser --> TreeSitter["Tree-sitter C/C++ Parser"]
    end
    
    subgraph "Analysis Integration"
        TypeDB <--> Analysis["RzAnalysis"]
        Analysis --> TypePropagation["Type Propagation"]
        TypePropagation --> VariableTypes["Variable Types"]
        TypePropagation --> FunctionSigs["Function Signatures"]
        TypePropagation --> StructFields["Structure Fields"]
    end
    
    subgraph "User Interface"
        Commands["Type Commands (t*)"] --> TypeDB
        Printing["Print Commands (p*)"] --> Formats
    end
```

Sources: [librz/include/rz_type.h:31-40](), [librz/type/type.c:13-57]()

## Core Type Abstractions

Rizin's Type System is built around several key abstractions that provide a flexible and powerful type representation:

### RzTypeDB

The central database that manages all type information within Rizin. It maintains collections of base types, callable types, and type formatting information.

### RzBaseType

Represents a concrete type with a known size and memory layout. RzBaseType can be one of several kinds:

| Kind | Description |
|------|-------------|
| STRUCT | A composite type with named members at specific offsets |
| UNION | A composite type with overlapping members |
| ENUM | A set of named integer constants |
| TYPEDEF | An alias for another type |
| ATOMIC | A primitive type (int, char, etc.) |

### RzType

Represents an AST-level type used for parsing complex type expressions. It can represent identifiers, pointers, arrays, and callable types.

### RzCallable

Represents a function type with information about return values and parameters.

```mermaid
graph TD
    subgraph "Type Hierarchy"
        RzTypeDB["RzTypeDB"] --> Types["types (HtSP)"]
        RzTypeDB --> Formats["formats (HtSS)"]
        RzTypeDB --> Callables["callables (HtSP)"]
        
        Types --> BaseType1["RzBaseType (struct)"]
        Types --> BaseType2["RzBaseType (enum)"]
        Types --> BaseType3["RzBaseType (union)"]
        Types --> BaseType4["RzBaseType (typedef)"]
        Types --> BaseType5["RzBaseType (atomic)"]
        
        Callables --> Callable1["RzCallable"]
        
        BaseType1 --> Members["struct_data.members"]
        Members --> Member1["RzTypeStructMember"]
        Members --> Member2["RzTypeStructMember"]
        
        Member1 --> Type1["RzType"]
        Member2 --> Type2["RzType"]
        
        Type1 --> PointerType["pointer.type (RzType)"]
        Type2 --> ArrayType["array.type (RzType)"]
    end
```

Sources: [librz/include/rz_type.h:73-122](), [librz/include/rz_type.h:127-173](), [librz/type/base.c:32-49]()

## Type System Operations

### Initialization and Configuration

The Type System is initialized with target-specific information to ensure that types are correctly interpreted for the target architecture:

```mermaid
graph LR
    subgraph "Target Configuration"
        Arch["CPU Architecture"]
        Bits["Bits (32/64)"]
        OS["Operating System"]
        Endian["Endianness"]
    end
    
    subgraph "Type Loading"
        Arch --> ArchTypes["Architecture-specific Types"]
        Bits --> BitTypes["Bitness-specific Types"]
        OS --> OSTypes["OS-specific Types"]
        
        BaseTypes["Base Atomic Types"] --> TypeDB["RzTypeDB"]
        LibCTypes["C Library Types"] --> TypeDB
        ArchTypes --> TypeDB
        BitTypes --> TypeDB
        OSTypes --> TypeDB
        FunctionTypes["Function Type Definitions"] --> TypeDB
    end
```

Sources: [librz/type/type.c:238-344]()

### Type Definition and Parsing

Types can be defined in several ways:

1. **Pre-defined Type Libraries**: Loaded during initialization
2. **C Header Files**: Parsed using the Tree-sitter C/C++ parser
3. **Manual Definition**: Using the `td` command with C-like syntax

```mermaid
graph TD
    subgraph "Type Definition Sources"
        Headers["C Header Files"]
        Manual["Manual Type Definitions"]
        Libraries["Pre-defined Type Libraries"]
    end
    
    Headers --> Parser["Type Parser"]
    Manual --> Parser
    Libraries --> SDB["SDB Type Files"]
    
    Parser --> TSParser["Tree-sitter C/C++ Parser"]
    TSParser --> ASTWalker["AST Walker"]
    ASTWalker --> RzType["RzType (AST)"]
    RzType --> RzBaseType["RzBaseType (Concrete)"]
    
    SDB --> Deserializer["Type Deserializer"]
    Deserializer --> RzBaseType
    
    RzBaseType --> TypeDB["RzTypeDB"]
```

Sources: [librz/type/parser/types_parser.c:94-127](), [librz/type/parser/c_cpp_parser.c:31-53]()

## Type Formatting

The Type System includes robust formatting capabilities to display typed data in a human-readable form. This is primarily done through print format strings (`pf` commands) that are generated from type definitions.

### Format Generation

For each type, Rizin generates a format string that describes how to interpret and display data of that type:

```mermaid
graph LR
    subgraph "Format Generation"
        RzBaseType["RzBaseType"] --> FormatGenerator["Format Generator"]
        FormatGenerator --> FormatString["pf Format String"]
        
        FormatString --> Formatter["Type Formatter"]
        MemoryData["Memory Data"] --> Formatter
        Formatter --> FormattedOutput["Formatted Output"]
    end
```

Sources: [librz/type/format.c:61-166](), [librz/type/format.c:455-494]()

### Example Format Strings

| Type | Format String |
|------|---------------|
| `struct point { int x; int y; }` | `pf "dd x y"` |
| `struct person { char name[32]; int age; }` | `pf "[32]cd name age"` |
| `struct node { int data; struct node *next; }` | `pf "dp data next"` |

## Command Interface

Rizin provides a rich set of commands for interacting with the Type System, all prefixed with `t`.

### Core Type Commands

| Command | Description |
|---------|-------------|
| `t` | List all types or show format for a type |
| `t-` | Delete a type by name |
| `t-*` | Delete all types |
| `td` | Define new type from C declaration |
| `te` | List enumerations |
| `ts` | List structures |
| `tu` | List unions |
| `tt` | List typedefs |
| `tf` | List function signatures |
| `to` | Load types from C header file |
| `tp` | Apply type to address and print formatted data |

### Example Type Definitions

```
# Define a structure
td "struct point { int x; int y; };"

# Define an enumeration
td "enum color { RED=1, GREEN=2, BLUE=3 };"

# Define a typedef
td "typedef char * string;"

# Define a function signature
td "int strlen(const char *s);"
```

Sources: [librz/core/cmd_descs/cmd_type.yaml:4-292]()

## Type System Integration with Analysis

The Type System is tightly integrated with Rizin's analysis engine, enhancing binary understanding through type information.

### Type Propagation

Types are propagated through the code during analysis:

```mermaid
graph TD
    subgraph "Type Propagation Flow"
        FuncSig["Function Signature"] --> ArgTypes["Argument Types"]
        ArgTypes --> DataFlowAnalysis["Data Flow Analysis"]
        DataFlowAnalysis --> VarTypes["Variable Types"]
        VarTypes --> MemAccess["Memory Access Analysis"]
        MemAccess --> StructFields["Structure Field Access"]
        StructFields --> MoreTypes["Further Type Propagation"]
    end
    
    subgraph "Enhanced Analysis"
        VarTypes --> BetterDisasm["Enhanced Disassembly"]
        StructFields --> BetterDecompilation["Improved Decompilation"]
        TypeInfo["Type Information"] --> MemoryVisualization["Memory Visualization"]
    end
```

Sources: [librz/type/path.c:48-169](), [librz/type/helpers.c:8-39]()

### Structure Offset Analysis

The Type System allows for the recognition of structure field access patterns in assembly code:

```
# Command to apply a type hint for structure access
aht point.x @ 0x1000    # Recognize access to x field of 'point' struct at instruction 0x1000
```

Sources: [test/db/cmd/types:1107-1145]()

## Advanced Type Operations

### Type Path Resolution

The Type System can resolve paths within complex nested data structures:

```mermaid
graph LR
    subgraph "Type Path Resolution"
        Path["struct.field1.array[3].field2"] --> PathParser["Path Parser"]
        PathParser --> StructLookup["Structure Lookup"]
        StructLookup --> FieldLookup["Field Lookup"]
        FieldLookup --> ArrayIndex["Array Indexing"]
        ArrayIndex --> NestedField["Nested Field Lookup"]
        NestedField --> Offset["Field Offset"]
        NestedField --> FieldType["Field Type"]
    end
```

Sources: [librz/type/path.c:177-323]()

### Type Size Calculation

The Type System calculates the size of complex types by recursively traversing their structure:

```mermaid
graph TD
    subgraph "Type Size Calculation"
        TypeSizeCalc["Type Size Calculation"] --> BaseTypeCheck["Check Base Type"]
        BaseTypeCheck -->|Atomic| AtomicSize["Return Atomic Size"]
        BaseTypeCheck -->|Struct| StructSize["Calculate Struct Size"]
        BaseTypeCheck -->|Union| UnionSize["Calculate Union Size"]
        BaseTypeCheck -->|Enum| EnumSize["Return Enum Size"]
        BaseTypeCheck -->|Typedef| TypedefSize["Resolve Typedef"]
        
        StructSize --> StructMembers["Iterate Struct Members"]
        StructMembers --> MemberSize["Calculate Member Size"]
        MemberSize --> Alignment["Apply Alignment"]
        
        UnionSize --> UnionMembers["Iterate Union Members"]
        UnionMembers --> LargestMember["Find Largest Member"]
    end
```

Sources: [librz/type/type.c:662-787]()

## Implementation Details

The Type System is implemented across several key files:

| File | Description |
|------|-------------|
| `librz/include/rz_type.h` | Core type system definitions |
| `librz/type/type.c` | Type database management |
| `librz/type/base.c` | Base type operations |
| `librz/type/format.c` | Type formatting functionality |
| `librz/type/function.c` | Function type handling |
| `librz/type/path.c` | Type path resolution |
| `librz/type/parser/types_parser.c` | Type parsing from C syntax |
| `librz/core/ctypes.c` | Command interface for types |

Sources: [librz/type/type.c:13-198](), [librz/include/rz_type.h:31-232]()

## Type System Use Cases

The Type System enhances reverse engineering in numerous ways:

1. **API Understanding**: Load type definitions for common APIs to automatically label function parameters and return values
2. **Data Structure Analysis**: Define complex data structures to properly interpret program memory
3. **Vulnerability Research**: Identify type-based vulnerabilities by understanding data layouts
4. **Decompilation Enhancement**: Provide type information to improve decompiler output
5. **Memory Forensics**: Define structures for file formats or data structures in memory dumps

```mermaid
graph TD
    subgraph "Binary Analysis Workflow with Types"
        BinLoad["Load Binary"] --> BasicAnalysis["Basic Analysis"]
        BasicAnalysis --> LoadTypes["Load/Define Types"]
        LoadTypes --> EnhancedAnalysis["Enhanced Analysis"]
        EnhancedAnalysis --> TypePropagation["Type Propagation"]
        TypePropagation --> StructuredView["Structured Data View"]
        StructuredView --> DeepAnalysis["Deep Analysis"]
    end
```

Sources: [test/db/cmd/types:1-1446](), [test/db/cmd/cmd_tc:1-199]()

---

# Page: Code Analysis

# Code Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/core/cagraph.c](librz/core/cagraph.c)
- [librz/core/cgraph.c](librz/core/cgraph.c)
- [librz/include/rz_agraph.h](librz/include/rz_agraph.h)
- [librz/include/rz_util/rz_graph_drawable.h](librz/include/rz_util/rz_graph_drawable.h)
- [librz/util/graph_drawable.c](librz/util/graph_drawable.c)
- [test/db/analysis/x86_32](test/db/analysis/x86_32)
- [test/db/analysis/x86_64](test/db/analysis/x86_64)
- [test/db/cmd/cmd_ab](test/db/cmd/cmd_ab)
- [test/db/cmd/cmd_afl](test/db/cmd/cmd_afl)
- [test/db/cmd/cmd_ag](test/db/cmd/cmd_ag)
- [test/db/cmd/cmd_agC](test/db/cmd/cmd_agC)
- [test/db/cmd/cmd_graph](test/db/cmd/cmd_graph)
- [test/db/cmd/cmd_pd](test/db/cmd/cmd_pd)
- [test/db/cmd/cmd_pd2](test/db/cmd/cmd_pd2)
- [test/db/cmd/cmd_pde](test/db/cmd/cmd_pde)
- [test/db/cmd/metadata](test/db/cmd/metadata)
- [test/db/esil/arm_16](test/db/esil/arm_16)
- [test/db/esil/arm_32](test/db/esil/arm_32)
- [test/db/esil/mips_32](test/db/esil/mips_32)
- [test/db/esil/x86_32](test/db/esil/x86_32)
- [test/db/esil/x86_64](test/db/esil/x86_64)
- [test/db/formats/elf/helloworld-gcc-elf](test/db/formats/elf/helloworld-gcc-elf)
- [test/db/io/om](test/db/io/om)
- [test/integration/test_analysis_graph.c](test/integration/test_analysis_graph.c)
- [test/unit/test_agraph.c](test/unit/test_agraph.c)
- [test/unit/test_serialize_analysis.c](test/unit/test_serialize_analysis.c)

</details>



This document provides a comprehensive overview of Rizin's code analysis system, which is responsible for analyzing binary code to extract meaningful information about functions, basic blocks, control flow, and more. Code analysis is a foundational component of Rizin's reverse engineering capabilities, providing the structural understanding necessary for deeper binary exploration.

For information about type systems, see [Type System](#3.1). For emulation capabilities, see [ESIL Emulation](#3.4).

## Architecture Overview

Code analysis in Rizin consists of several integrated components that work together to provide a comprehensive understanding of binary code:

```mermaid
graph TD
    subgraph "Core Analysis Components"
        Disasm["Disassembly Engine"]
        FuncAnalysis["Function Analysis"]
        BBAnalysis["Basic Block Analysis"]
        CFAnalysis["Control Flow Analysis"]
        DFAnalysis["Data Flow Analysis"]
        XRefs["Cross References"]
        VarAnalysis["Variable Analysis"]
    end
    
    subgraph "Supporting Systems"
        ESIL["ESIL Emulation"]
        Types["Type System"]
        Switch["Switch Analysis"]
    end
    
    Disasm --> FuncAnalysis
    FuncAnalysis --> BBAnalysis
    BBAnalysis --> CFAnalysis
    CFAnalysis --> DFAnalysis
    CFAnalysis --> Switch
    FuncAnalysis --> XRefs
    FuncAnalysis --> VarAnalysis
    ESIL --> DFAnalysis
    ESIL --> VarAnalysis
    Types --> VarAnalysis
```

Sources: [test/db/analysis/x86_64:26-36](), [test/db/analysis/x86_32:246-255]()

## Function Analysis

### Function Detection

Rizin uses multiple strategies to identify functions in binary code:

1. **Symbol-based detection**: Uses information from symbol tables
2. **Prelude-based detection**: Identifies common function prologues using the `aap` command
3. **Reference-based detection**: Finds functions based on calls to them (`aar` command)
4. **Recursive analysis**: Follows call instructions to discover more functions

```mermaid
flowchart TD
    start["Binary Data"] --> A["Symbol Detection"]
    start --> B["Function Prelude Detection (aap)"]
    start --> C["Call Reference Detection (aar)"]
    
    A --> collect["Function Collection"]
    B --> collect
    C --> collect
    
    collect --> analyze["Function Analysis (af)"]
    analyze --> basicblocks["Basic Block Analysis (afb)"]
    analyze --> variables["Variable Analysis (afv)"]
    analyze --> callconv["Call Convention Analysis (afc)"]
    analyze --> xrefs["Cross References (ax*)"]
```

### Function Metadata

Rizin collects comprehensive metadata about each function:

| Metadata | Description | Command to View |
|----------|-------------|----------------|
| Address & Size | Base address and total size | `afi` |
| Name | Symbol name or auto-generated | `afl` |
| Basic Blocks | Count and properties of blocks | `afb` |
| Stack Frame | Stack usage and structure | `afi` |
| Variables | Local vars and arguments | `afv` |
| Call Convention | Calling convention used | `afc` |
| References | Cross-references | `axf`, `axt` |
| Complexity | Cyclomatic complexity | `afbi` |

### Function Analysis Commands

| Command | Description | Example |
|---------|-------------|---------|
| `af` | Analyze function at current address | `af @ main` |
| `afl` | List all analyzed functions | `afl~main` |
| `afr` | Analyze functions recursively | `afr` |
| `aaa` | Run all analysis commands | `aaa` |
| `afb` | List basic blocks of a function | `afb @ main` |
| `afv` | List variables in current function | `afv` |
| `afc` | Analyze function call convention | `afc stdcall` |

Sources: [test/db/cmd/cmd_afl:1-10](), [test/db/analysis/x86_64:657-741](), [test/db/analysis/x86_32:246-270]()

## Basic Block Analysis

A basic block is a linear sequence of instructions with no jumps except at the entry and exit points. Rizin performs detailed analysis of basic blocks to understand program structure.

### Basic Block Properties

Each basic block in Rizin contains:

- Address range and size
- Entry and exit instructions
- Jump target (if ending with a jump)
- Fallthrough target (for conditional jumps)
- Contained instructions

### Basic Block Connectivity

Basic blocks form a graph structure within functions:

```mermaid
graph LR
    Entry["Entry Block"] --> A["Block A"]
    A --> B["Block B"]
    A --> C["Block C"]
    B --> D["Exit Block"]
    C --> D
```

### Basic Block Analysis Commands

| Command | Description |
|---------|-------------|
| `afb` | List basic blocks of current function |
| `afbi` | Show detailed information about a basic block |
| `afbc` | Calculate cyclomatic complexity |
| `pdb` | Print disassembly of basic blocks |

Sources: [test/db/analysis/x86_64:282-297](), [test/db/analysis/x86_32:277-310]()

## Control Flow Analysis

Control flow analysis tracks execution paths through code by analyzing jumps, calls, and conditional branches.

### Jump and Call Analysis

Rizin analyzes different types of control flow instructions:
- Direct jumps and calls
- Conditional branches
- Indirect jumps and calls
- Function returns

### Switch Statement Analysis

Rizin can detect and analyze switch statements and jump tables:

```mermaid
flowchart TD
    S["Switch Detection"] --> JT["Jump Table Identification"]
    JT --> Cases["Case Value Extraction"]
    Cases --> Targets["Target Address Mapping"]
    Targets --> CFG["Control Flow Graph Integration"]
```

When Rizin detects a switch statement, it:
1. Identifies the control structure (typically an indirect jump through a register)
2. Locates and parses the jump table
3. Determines case values and their corresponding target addresses
4. Creates appropriate control flow connections

### Control Flow Graph Commands

| Command | Description |
|---------|-------------|
| `ag` | Generate various types of graphs |
| `agc` | Generate control flow graph |
| `agf` | Generate function graph |
| `pdf` | Print disassembly with control flow information |

Sources: [test/db/analysis/x86_64:25-35](), [test/db/analysis/x86_64:98-132](), [test/db/analysis/x86_32:603-622]()

## Variable Analysis

Variable analysis identifies both function arguments and local variables.

### Variable Detection Methods

Rizin identifies variables through:
- Stack access patterns
- Register usage analysis
- Function prologue/epilogue analysis
- ESIL evaluation for tracking values

### Types of Variables

| Type | Description | Storage |
|------|-------------|---------|
| Local Variables | Variables local to the function | Stack or registers |
| Arguments | Input parameters to the function | Registers or stack |
| Global Variables | Variables accessible across functions | Static memory |

### Variable Commands

| Command | Description |
|---------|-------------|
| `afv` | List function variables |
| `afva` | Analyze function variables automatically |
| `afvr` | List register-based arguments |
| `afvs` | List stack-based variables |

Sources: [test/db/analysis/x86_32:175-187](), [test/db/cmd/cmd_pd2:547-570]()

## Cross References (XRefs)

Cross references track relationships between code and data elements:

### Types of Cross References

- **Code-to-code**: Function calls, jumps
- **Code-to-data**: Memory reads/writes
- **Data-to-code**: Function pointers
- **Data-to-data**: Pointers between data structures

```mermaid
graph TD
    subgraph "Code References"
        Call["Function Calls"]
        Jump["Jumps/Branches"]
        Indirect["Indirect Calls"]
    end
    
    subgraph "Data References"
        Read["Memory Reads"]
        Write["Memory Writes"]
        String["String References"]
        Global["Global Variables"]
    end
    
    subgraph "Analysis Commands"
        axt["axt: References To"]
        axf["axf: References From"]
        agx["agx: XRef Graph"]
    end
    
    Call --> axt
    Jump --> axt
    Read --> axt
    Write --> axt
    
    axt --> XRefDB["XRef Database"]
    axf --> XRefDB
    XRefDB --> agx
```

### XRef Commands

| Command | Description |
|---------|-------------|
| `axt` | Find data/code references to an address |
| `axf` | Find data/code references from an address |
| `agx` | Generate cross-reference graph |
| `aga` | Generate data references graph |
| `agc` | Generate code references graph |

Sources: [librz/core/cgraph.c:28-78](), [test/db/analysis/x86_32:79-88]()

## ESIL for Analysis

While [ESIL Emulation](#3.4) is covered in its own section, it's important to understand how ESIL is used within code analysis:

- Track register values across instructions
- Determine the ranges of variables
- Evaluate conditional execution
- Understand memory access patterns
- Detect stack-based variables

### ESIL-Powered Analysis Commands

| Command | Description |
|---------|-------------|
| `aae` | Analyze code to find data references using ESIL |
| `aaef` | Analyze functions to find data references using ESIL |
| `aeb` | Analyze ESIL basic blocks |
| `aes` | Step ESIL execution |

Sources: [test/db/esil/arm_32:1-63](), [test/db/esil/x86_32:1-21]()

## Metadata and Annotations

Code analysis also produces various types of metadata and annotations:

### Types of Metadata

| Type | Description | Command |
|------|-------------|---------|
| Comments | User or automatic comments | `CC` |
| Function names | Names for identified functions | `afn` |
| Data structures | Applied data structures | `Cf` |
| Variable names | Names for identified variables | `afvn` |
| String references | Detected strings in code | `Cs` |

Sources: [test/db/cmd/metadata:37-57](), [test/db/cmd/metadata:97-120]()

## Integration with Other Subsystems

Code analysis interacts closely with:

1. **Binary Analysis** (imports/exports, sections, symbols)
2. **Type System** (applying type information to variables)
3. **Debugger** (using runtime information to enhance static analysis)
4. **Graph Visualization** (displaying control flow and relationships)

```mermaid
graph LR
    subgraph "Core"
        Analysis["Code Analysis"]
    end
    
    subgraph "Inputs"
        Binary["Binary Analysis"]
        Debug["Debugger"]
        Types["Type System"]
    end
    
    subgraph "Outputs"
        Visual["Graph Visualization"]
        Search["Search System"]
        ESIL["ESIL Emulation"]
    end
    
    Binary --"Symbols/Sections"--> Analysis
    Debug --"Runtime Data"--> Analysis
    Types --"Type Information"--> Analysis
    
    Analysis --"Control Flow"--> Visual
    Analysis --"Patterns"--> Search
    Analysis --"Behavior"--> ESIL
```

Sources: [test/integration/test_analysis_graph.c:1-50](), [librz/core/cagraph.c:1-30]()

## Serialization and Persistence

Analysis results can be saved and loaded:

- Save analysis results to project files
- Share analysis metadata between sessions
- Import/export annotations

This is implemented in the serialization system which handles saving and loading analysis data like switch tables, blocks, and function metadata.

Sources: [test/unit/test_serialize_analysis.c:1-67]()

## Command Overview

| Command Category | Description | Example Commands |
|------------------|-------------|-----------------|
| Function Analysis | Analyze and manage functions | `af`, `afl`, `afn` |
| Basic Block Analysis | Analyze basic blocks | `afb`, `afbi` |
| Variable Analysis | Analyze function variables | `afv`, `afva` |
| Cross-Reference Analysis | Analyze code and data references | `axt`, `axf` |
| ESIL Analysis | Use ESIL for deeper analysis | `aae`, `aes` |
| Graph Generation | Create visual representations | `ag`, `agf`, `agc` |
| Metadata Management | Manage analysis annotations | `CC`, `Cs`, `Cf` |

Sources: [test/db/cmd/cmd_pd:1-30](), [test/db/cmd/cmd_afl:1-20]()

---

# Page: Search System

# Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/core/cmd/cmd_search.c](librz/core/cmd/cmd_search.c)
- [librz/core/cmd_descs/cmd_search.yaml](librz/core/cmd_descs/cmd_search.yaml)
- [librz/core/csearch.c](librz/core/csearch.c)
- [librz/include/rz_search.h](librz/include/rz_search.h)
- [librz/include/rz_util/rz_itv.h](librz/include/rz_util/rz_itv.h)
- [librz/search/hash_search.c](librz/search/hash_search.c)
- [librz/search/meson.build](librz/search/meson.build)
- [librz/search/options.c](librz/search/options.c)
- [librz/search/search.c](librz/search/search.c)
- [librz/search/search_internal.h](librz/search/search_internal.h)
- [librz/util/itv.c](librz/util/itv.c)
- [test/db/cmd/basic](test/db/cmd/basic)
- [test/db/cmd/cmd_json](test/db/cmd/cmd_json)
- [test/db/cmd/cmd_search](test/db/cmd/cmd_search)
- [test/db/cmd/cmd_search_crypto](test/db/cmd/cmd_search_crypto)
- [test/db/cmd/cmd_search_hit](test/db/cmd/cmd_search_hit)
- [test/db/cmd/regexp](test/db/cmd/regexp)
- [test/scripts/search-consistency-test.rz](test/scripts/search-consistency-test.rz)
- [test/unit/test_itv.c](test/unit/test_itv.c)

</details>



## Purpose and Scope

The Search System in Rizin provides a powerful framework for finding patterns, strings, values, cryptographic material, and other data within binary files. This page documents both the command-line interface and the underlying API architecture of the search system. The Search System serves as a cornerstone of analysis workflows in Rizin, enabling reverse engineers to locate interesting content within binaries.

For information about the ROP search capabilities (`/R` command), see [ROP Gadget System](#6.8).

## Architecture Overview

The Search System in Rizin is designed around a modular architecture where collections of search patterns can be executed against binary data using various search strategies. The system has evolved over time, with a newer API offering improved flexibility and performance alongside a legacy API maintained for backward compatibility.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["CLI Commands (/x, /z, etc.)"]
        API["Programmatic API"]
    end

    subgraph "Core Search Engine"
        SearchCollection["RzSearchCollection"]
        SearchOptions["RzSearchOpt"]
        SearchExecution["rz_search_on_io()"]
    end

    subgraph "Search Types"
        ByteSearch["Byte Pattern Search"]
        StringSearch["String Search"]
        RegexSearch["Regular Expression Search"]
        CryptoSearch["Cryptographic Material Search"]
        HashSearch["Hash Search"]
        EntropySearch["Entropy Search"]
        ValueSearch["Value Search"]
    end

    CLI --> SearchExecution
    API --> SearchExecution
    SearchCollection --> SearchExecution
    SearchOptions --> SearchExecution
    
    ByteSearch --> SearchCollection
    StringSearch --> SearchCollection
    RegexSearch --> SearchCollection
    CryptoSearch --> SearchCollection
    HashSearch --> SearchCollection
    EntropySearch --> SearchCollection
    ValueSearch --> SearchCollection
    
    SearchExecution --> Results["Search Results (RzList<RzSearchHit>)"]
```

Sources:
- [librz/include/rz_search.h]()
- [librz/search/search_internal.h]()
- [librz/core/cmd/cmd_search.c]()
- [librz/search/search.c]()

## Search Command Interface

The search functionality is primarily accessed through commands beginning with `/` in the Rizin CLI. These commands are described in the YAML definition and implemented in the command handlers.

### Main Search Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/x` | Search for hexadecimal byte pattern | `/x 90909090` (four NOPs) |
| `/z` | Search for strings | `/z hello` (ASCII string) |
| `/a` | Search for assembly instructions | `/a mov eax, 0` |
| `/E` | Search using ESIL expressions | `/E eax,0,==` |
| `/c` | Search for crypto material | `/cm aes256` |
| `/r` | Search for references | `/r 0x8048000` |
| `/v` | Search for values | `/v 4le 0x12345678` |
| `/+` | Construct string with chunks | `/+ /bin/sh` |
| `/p` | Search for patterns | `/p 16` |
| `/m` | Search for magic constants | `/m` |

### Command Options

Most search commands support additional options and modifiers:

| Option | Description |
|--------|-------------|
| `j` | Output in JSON format (e.g., `/xj`) |
| `i` | Case-insensitive search (for string/regex) |
| `l` | List available options/types (e.g., `/atl`) |
| `*` | Output in rizin command format |

Sources:
- [librz/core/cmd_descs/cmd_search.yaml]()
- [librz/core/cmd/cmd_search.c]()

## Search Configuration

Search behavior can be customized through various configuration variables:

```mermaid
graph LR
    subgraph "Search Boundaries"
        SearchFrom["search.from"]
        SearchTo["search.to"]
        SearchIn["search.in"]
    end
    
    subgraph "Search Behavior"
        SearchAlign["search.align"]
        SearchOverlap["search.overlap"]
        SearchInverse["search.inverse"]
        SearchMaxHits["search.maxhits"]
    end
    
    subgraph "String Search"
        SearchStrMin["search.str.min_length"]
        SearchStrMax["search.str.max_length"]
    end
```

| Configuration | Description |
|---------------|-------------|
| `search.from` | Start address for the search |
| `search.to` | End address for the search |
| `search.in` | Where to search (`file`, `io.sections`, `io.maps`, etc.) |
| `search.align` | Align matches to a specific boundary |
| `search.overlap` | Whether to allow overlapping matches |
| `search.inverse` | Invert match results |
| `search.maxhits` | Maximum number of hits to return |
| `search.str.min_length` | Minimum string length for string search |
| `search.str.max_length` | Maximum string length for string search |
| `cmd.hit` | Command to run when a hit is found |

Sources:
- [librz/core/cmd/cmd_search.c:46-47]() - `struct search_parameters`
- [librz/search/options.c]()

## Search Types

### Byte Pattern Search

The byte pattern search is the most fundamental search type, looking for exact byte sequences or masked patterns.

```mermaid
graph TD
    subgraph "Byte Pattern Search"
        Input["Input: /x 9090??90"]
        Preprocessing["Preprocessing (Parse hex, apply mask)"]
        Search["Search through memory"]
        Result["Result: List of matches"]
    end
    
    Input --> Preprocessing
    Preprocessing --> Search
    Search --> Result
```

Example:
```
/x 90 90 ?? 90   # Search for two NOPs, any byte, then another NOP
```

This is implemented using the binary pattern search functionality, which supports masks where certain byte positions can match any value.

Sources:
- [librz/search/search.c:352-440]() - `rz_search_mybinparse_update`
- [librz/core/cmd/cmd_search.c:291-414]() - `_cb_hit`

### String Search

String search looks for text strings in various encodings (ASCII, UTF-8, UTF-16, etc.).

```mermaid
graph TD
    subgraph "String Search"
        Input["Input: /z hello"]
        ParseOptions["Parse options (encoding, case sensitivity)"]
        ScanMemory["Scan memory for strings"]
        Result["Result: List of string matches"]
    end
    
    Input --> ParseOptions
    ParseOptions --> ScanMemory
    ScanMemory --> Result
```

Example:
```
/z hello             # Search for ASCII "hello"
/z hello i           # Case-insensitive search
/z "Hello World" i utf16le  # UTF-16LE string, case-insensitive
```

String searches can be performed with case sensitivity modifiers and support for various encodings.

Sources:
- [librz/search/search.c:79-111]() - `rz_search_strings_update`
- [librz/search/string_search.c]() (inferred from directory listing)
- [librz/core/cmd/cmd_search.c:1036-1167]() - `do_string_search`

### Regular Expression Search

Regex search uses regular expressions for flexible pattern matching.

Example:
```
// [0-9]+            # Search for one or more digits
// "hello.*world"    # Search for "hello" followed by "world"
```

Regular expressions provide powerful pattern matching capabilities beyond simple strings.

Sources:
- [librz/search/regexp.c]() (inferred from directory listing)
- [test/db/cmd/regexp]() - Tests demonstrating regex search functionality

### Assembly Instruction Search

Assembly search looks for specific assembly instruction patterns.

```mermaid
graph TD
    subgraph "Assembly Search"
        Input["Input: /a mov eax, 0"]
        ParseAsm["Parse assembly instruction"]
        Disassemble["Disassemble memory sections"]
        Compare["Compare with target instruction"]
        Result["Result: List of matching instructions"]
    end
    
    Input --> ParseAsm
    ParseAsm --> Disassemble
    Disassemble --> Compare
    Compare --> Result
```

Example:
```
/a mov eax, 0        # Search for "mov eax, 0" instruction
/ad mov;pop          # Search for "mov" followed by "pop"
/aI                  # Search for infinite loop instructions
```

Assembly search disassembles the target binary and looks for instructions matching the specified pattern.

Sources:
- [librz/core/cmd/cmd_search.c:930-1034]() - `do_asm_search`
- [librz/core/cmd/cmd_search.c:744-928]() - `do_analysis_search`

### Cryptographic Material Search

Crypto search looks for cryptographic material like keys, certificates, and other structures.

Example:
```
/cm aes256           # Search for AES-256 keys
/cm rsa              # Search for RSA keys
/cm x509             # Search for X.509 certificates
```

This specialized search can identify cryptographic artifacts within binaries.

Sources:
- [librz/search/cryptographic_search.c]() (inferred from directory listing)
- [test/db/cmd/cmd_search_crypto]() - Tests for cryptographic search

### Value Search

Value search looks for specific numeric values in various formats.

```mermaid
graph TD
    subgraph "Value Search"
        Input["Input: /v 4le 0x12345678"]
        ParseValue["Parse value and format"]
        SearchMemory["Search memory for value"]
        Result["Result: List of value matches"]
    end
    
    Input --> ParseValue
    ParseValue --> SearchMemory
    SearchMemory --> Result
```

Example:
```
/v 4le 0x12345678    # Search for 32-bit LE value 0x12345678
/v 8be 0x0102030405060708  # Search for 64-bit BE value
/v 2a "[0x1000,0x2000]"    # Search for range of 16-bit values
```

Value search can find specific numeric values with control over size and endianness.

Sources:
- [librz/search/value_search.c]() (inferred from directory listing)
- [librz/core/csearch.c:195-242]() - `rz_core_search_values`

## Search API

The search system provides a programmatic API for performing searches from C code:

```mermaid
graph TD
    subgraph "Search API Flow"
        CreateCollection["Create Search Collection"]
        AddPatterns["Add Search Patterns"]
        SetupOptions["Setup Search Options"]
        ExecuteSearch["Execute Search"]
        ProcessResults["Process Results"]
    end
    
    CreateCollection --> AddPatterns
    AddPatterns --> SetupOptions
    SetupOptions --> ExecuteSearch
    ExecuteSearch --> ProcessResults
```

### Core API Functions

| Function | Description |
|----------|-------------|
| `rz_search_opt_new()` | Create new search options |
| `rz_search_find_opt_new()` | Create new find options |
| `rz_search_collection_bytes()` | Create a byte pattern collection |
| `rz_search_collection_strings()` | Create a string collection |
| `rz_search_collection_values()` | Create a value collection |
| `rz_search_on_io()` | Execute search on IO layer |

### Example API Usage

Here's a simplified example of how to use the search API:

```c
// Create byte pattern
RzSearchBytesPattern *pattern = rz_search_bytes_pattern_new(bytes, mask, length, desc, false);

// Create collection and add pattern
RzSearchCollection *collection = rz_search_collection_bytes();
rz_search_collection_bytes_add_pattern(collection, pattern);

// Setup search options
RzSearchOpt *opt = rz_search_opt_new();
rz_search_opt_set_max_hits(opt, 10);

// Execute search
RzList *hits = rz_search_on_io(opt, collection, io, boundaries);

// Process results
RzListIter *iter;
RzSearchHit *hit;
r_list_foreach(hits, iter, hit) {
    // Process each hit
}
```

Sources:
- [librz/include/rz_search.h:210-276]()
- [librz/core/csearch.c:23-95]() - Search setup functions
- [librz/core/csearch.c:126-184]() - `rz_core_search_bytes`

## Search Workflow

The search process follows a general workflow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as Command Interface
    participant Core as Core Search Logic
    participant Collection as Search Collection
    participant IO as IO Layer
    
    User->>CLI: Execute search command
    CLI->>Core: Parse command & setup search
    Core->>Collection: Create collection & add patterns
    Core->>Core: Configure search options
    Core->>IO: Get search boundaries
    Core->>Collection: Execute search on IO
    Collection-->>Core: Return search hits
    Core-->>CLI: Format results
    CLI-->>User: Display results
```

1. **Command Parsing**: The search command is parsed to determine the search type and parameters
2. **Search Setup**: The appropriate search collection and options are configured
3. **Boundary Determination**: The search boundaries are determined based on configuration
4. **Search Execution**: The search is executed across the specified boundaries
5. **Result Processing**: The search hits are processed and displayed to the user

Sources:
- [librz/core/cmd/cmd_search.c]()
- [librz/core/csearch.c]()

## Advanced Features

### Search Boundaries

Search boundaries can be specified using the `search.from`, `search.to`, and `search.in` configuration variables:

```
e search.from=0x1000   # Start search at address 0x1000
e search.to=0x2000     # End search at address 0x2000
e search.in=raw        # Search in the entire file
```

The `search.in` variable can have values like:
- `raw`: Search in the entire file
- `block`: Search in the current block
- `file`: Search in the current file
- `io.maps`: Search in all mapped memory
- `io.maps.x`: Search in executable memory
- `io.maps.w`: Search in writable memory
- `io.maps.r`: Search in readable memory

Sources:
- [librz/core/cmd/cmd_search.c:96]() - Boundaries setup
- [librz/core/csearch.c:48-95]() - `rz_core_setup_io_search_parameters`

### Custom Hit Callbacks

You can specify a command to run when a hit is found using the `cmd.hit` configuration variable:

```
e cmd.hit=px 16        # Show 16 bytes of hex dump at each hit
e cmd.hit=pi 5         # Show 5 disassembled instructions at each hit
```

This enables powerful workflows where you can automatically analyze or modify each search hit.

Sources:
- [librz/core/cmd/cmd_search.c:407-412]() - Hit command handling
- [test/db/cmd/cmd_search_hit]() - Tests for hit callbacks

### Overlapping Search

By default, when a match is found, the search continues from the end of the match. With `search.overlap=true`, the search continues from the byte after the start of the match:

```
e search.overlap=true   # Enable overlapping matches
/x 4141                 # Search for "AA" with overlapping
```

With overlapping enabled, the pattern "AAAA" would produce 3 hits for the pattern "AA" at offsets 0, 1, and 2.

Sources:
- [librz/core/cmd/cmd_search.c:39]() - Overlap in search parameters
- [test/db/cmd/basic]() - Tests demonstrating overlap behavior

## Integration with Rizin Core

The search system is deeply integrated with the Rizin core, with several key points of integration:

1. **Command Interface**: The search commands are implemented in the command system
2. **IO Layer**: Searches operate on the RzIO abstraction for binary access
3. **Configuration**: Search behavior is controlled via the configuration system
4. **Analysis**: Some search types leverage the analysis capabilities
5. **Flags**: Search hits can be automatically flagged

```mermaid
graph TD
    subgraph "Rizin Core"
        Config["Configuration System"]
        IO["IO Layer"]
        Cmd["Command System"]
        Analysis["Analysis Engine"]
        Flags["Flag System"]
    end
    
    subgraph "Search System"
        SearchAPI["Search API"]
        CmdSearch["Search Commands"]
        SearchTypes["Search Implementations"]
    end
    
    Config --> SearchAPI
    IO --> SearchAPI
    CmdSearch --> Cmd
    SearchAPI --> Analysis
    SearchAPI --> Flags
    CmdSearch --> SearchAPI
    SearchTypes --> SearchAPI
```

Sources:
- [librz/core/cmd/cmd_search.c]()
- [librz/core/csearch.c]()

## Search Results Handling

Search results can be processed in various ways:

1. **Standard Output**: Results are printed to the console
2. **JSON Output**: Results can be formatted as JSON (using the `j` option)
3. **Flagging**: Results can be automatically flagged
4. **Command Execution**: Custom commands can be executed for each hit
5. **Programmatic Access**: Results can be accessed programmatically via the API

By default, each hit is displayed with its address, size, and flag name:

```
0x00001234 4 hit.bytes.0   # Hit at address 0x1234, size 4 bytes, flag "hit.bytes.0"
```

Sources:
- [librz/core/cmd/cmd_search.c:291-414]() - Hit callback and formatting
- [test/db/cmd/cmd_json]() - Tests for JSON output

## Performance Considerations

The search system has several features to optimize performance:

1. **Chunk-based Processing**: Data is processed in chunks to manage memory usage
2. **Alignment Options**: The `search.align` option can reduce search space
3. **Boundary Specification**: Limiting search to specific regions improves performance
4. **Early Termination**: The `search.maxhits` option can stop search after a number of hits
5. **Threading**: Some search operations can utilize multiple threads

Sources:
- [librz/search/options.c:32-67]() - Chunk size optimization
- [librz/search/search_internal.h:17-44]() - Chunk size definitions

## Search System Internals

Internally, the search system operates through a collection of specialized searchers implemented in the `librz/search` directory:

```mermaid
graph TD
    subgraph "Search System Components"
        Collection["RzSearchCollection"]
        Options["RzSearchOpt"]
        FindOptions["RzSearchFindOpt"]
        BytesPattern["RzSearchBytesPattern"]
        SearchHit["RzSearchHit"]
    end
    
    subgraph "Search Implementations"
        BytesSearch["Bytes Search"]
        StringSearch["String Search"]
        CryptoSearch["Crypto Search"]
        HashSearch["Hash Search"]
        EntropySearch["Entropy Search"]
        ValueSearch["Value Search"]
        MagicSearch["Magic Search"]
    end
    
    Collection --> BytesSearch
    Collection --> StringSearch
    Collection --> CryptoSearch
    Collection --> HashSearch
    Collection --> EntropySearch
    Collection --> ValueSearch
    Collection --> MagicSearch
    
    BytesPattern --> BytesSearch
    Options --> Collection
    FindOptions --> Options
```

The search system uses a modular architecture where:

1. **Search Collections**: Each collection represents a type of search (bytes, strings, etc.)
2. **Search Options**: Control search behavior (max hits, overlap, etc.)
3. **Find Options**: Control how matches are identified
4. **Search Patterns**: Define what to search for
5. **Search Hits**: Represent matches found during search

Sources:
- [librz/search/search_internal.h]()
- [librz/search/meson.build]() - Search implementation components

## Conclusion

The Search System in Rizin provides a powerful and flexible framework for finding patterns, strings, values, and other data within binary files. It combines a user-friendly command interface with a robust programmatic API, making it suitable for both interactive and automated reverse engineering workflows.

Understanding the Search System is essential for effective use of Rizin, as it forms the foundation for many analysis tasks, from locating strings and code patterns to identifying cryptographic material and potential vulnerabilities.

Sources:
- [librz/include/rz_search.h]()
- [librz/search/search.c]()
- [librz/core/cmd/cmd_search.c]()

---

# Page: ESIL Emulation

# ESIL Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/db/cmd/cmd_pde](test/db/cmd/cmd_pde)
- [test/db/esil/arm_16](test/db/esil/arm_16)
- [test/db/esil/arm_32](test/db/esil/arm_32)
- [test/db/esil/mips_32](test/db/esil/mips_32)
- [test/db/esil/x86_32](test/db/esil/x86_32)
- [test/db/esil/x86_64](test/db/esil/x86_64)
- [test/db/formats/elf/helloworld-gcc-elf](test/db/formats/elf/helloworld-gcc-elf)

</details>



ESIL (Evaluable Strings Intermediate Language) is a stack-based intermediate representation used by rizin for emulating code execution across different architectures. This page documents how ESIL works, its syntax, and how to use it for CPU emulation without actually executing the code on the host system.

For information about the broader code analysis capabilities, see [Code Analysis](#3.2).

## Overview of ESIL

ESIL serves as an intermediate representation that bridges the gap between diverse assembly languages and CPU architectures. It enables architectural-agnostic code analysis and emulation by translating machine code into a unified string-based format that can be evaluated by rizin's emulation engine.

```mermaid
graph TD
    subgraph "Rizin Architecture"
        Analysis["Analysis Engine"] --> ESIL["ESIL Emulation"]
        Debug["Debug Subsystem"] --> ESIL
        Core["RzCore"] --> Analysis
    end
    
    subgraph "ESIL Components"
        Parser["ESIL Parser"]
        VM["ESIL VM"]
        Evaluator["ESIL Evaluator"]
    end
    
    ESIL --> Parser
    Parser --> VM
    VM --> Evaluator
    
    subgraph "Input"
        Binary["Binary Code"]
        Assembly["Assembly Instructions"]
    end
    
    subgraph "Output"
        State["CPU/Memory State"]
        Trace["Execution Trace"]
    end
    
    Binary --> Analysis
    Assembly --> Analysis
    Evaluator --> State
    Evaluator --> Trace
```

Sources: `test/db/esil/arm_32`, `test/db/esil/x86_32`, `test/db/esil/x86_64`

## ESIL Syntax

ESIL expressions are composed of operands and operators that manipulate a virtual stack. The syntax follows a postfix notation (operands first, then operators), making it suitable for stack-based evaluation.

### Basic Components

| Component | Description | Example |
|-----------|-------------|---------|
| Numbers | Literal values | `0x10`, `42` |
| Registers | CPU registers | `eax`, `r0` |
| Memory references | Memory access | `[eax]`, `r0,[4]` | 
| Operators | Operations on operands | `+`, `-`, `*` |
| Control flow | Conditional execution | `?{`, `}` |

### Common ESIL Operators

| Operator | Description | Example ESIL |
|----------|-------------|--------------|
| `+` | Addition | `eax,ebx,+` |
| `-` | Subtraction | `eax,ebx,-` |
| `*` | Multiplication | `eax,ebx,*` |
| `/` | Division | `eax,ebx,/` |
| `&` | Bitwise AND | `eax,ebx,&` |
| `\|` | Bitwise OR | `eax,ebx,\|` |
| `^` | Bitwise XOR | `eax,ebx,^` |
| `~` | Bitwise NOT | `eax,~` |
| `=` | Assignment | `eax,ebx,=` |
| `[N]` | Memory read (N bytes) | `eax,[4]` |
| `=[N]` | Memory write (N bytes) | `eax,ebx,=[4]` |
| `:=` | Flag set | `1,zf,:=` |
| `?{...}` | Conditional | `zf,?{,rip,4,+,rip,=,}` |

Sources: `test/db/esil/x86_32`, `test/db/esil/arm_32`

## ESIL Instruction Examples

Here are some common assembly instructions and their ESIL representations:

| Architecture | Instruction | ESIL |
|--------------|-------------|------|
| x86-64 | `mov rax, 42` | `42,rax,=` |
| x86-64 | `add rax, rbx` | `rbx,rax,+=` |
| x86-64 | `jz 0x1234` | `zf,?{,0x1234,rip,=,}` |
| ARM | `add r0, r1, r2` | `r1,r2,+,r0,=` |
| ARM | `ldr r0, [r1]` | `r1,[4],r0,=` |
| ARM | `str r0, [r1]` | `r0,r1,=[4]` |

Sources: `test/db/esil/arm_32`, `test/db/esil/x86_64`

## ESIL Emulation Workflow

```mermaid
graph TD
    subgraph "Setup Phase"
        Init["aei - Initialize ESIL VM"]
        Memory["aeim - Initialize Memory"]
        PC["aeip - Set Program Counter"]
    end
    
    subgraph "Execution Phase"
        Step["aes - Step One Instruction"]
        StepN["aesn - Step N Instructions"]
        StepUntil["aesu - Step Until Address"]
    end
    
    subgraph "Inspection Phase"
        RegView["ar - View Registers"]
        MemView["px - View Memory"]
        FlagView["ar=f - View Flags"]
    end
    
    Init --> Memory
    Memory --> PC
    PC --> Step
    Step --> StepN
    Step --> StepUntil
    Step --> RegView
    Step --> MemView
    Step --> FlagView
```

Sources: `test/db/esil/x86_32`, `test/db/esil/x86_64`

## ESIL Commands

### Setup Commands

| Command | Description |
|---------|-------------|
| `aei` | Initialize ESIL VM |
| `aeim [addr] [size] [name]` | Initialize memory for ESIL |
| `aeip` | Initialize program counter to current address |
| `ar reg=val` | Set register value |
| `.arf` | Reset all CPU flags |

### Execution Commands

| Command | Description |
|---------|-------------|
| `aes [n]` | Step ESIL (n instructions) |
| `aesu addr` | Step ESIL until specific address |
| `aec [addr]` | Continue until address |
| `aef [addr]` | Emulate function |
| `ae expr` | Evaluate ESIL expression |

### Debugging Commands

| Command | Description |
|---------|-------------|
| `ae??` | Show ESIL help |
| `aek [key[=value]]` | Set/get ESIL VM options |
| `aets+` | Enable ESIL trace |
| `aets-` | Disable ESIL trace |

Sources: `test/db/esil/arm_32`, `test/db/esil/x86_32`

## ESIL Emulation Examples

### Basic Register Manipulation

```
$ aei                # Initialize ESIL VM
$ aeim                # Initialize ESIL memory
$ ar eax=0x1          # Set eax to 1
$ ae eax,+=,5         # Add 5 to eax
$ ar eax              # Show eax value (should be 6)
```

### Memory Operations

```
$ aei
$ aeim 0x10000 0x1000 mem      # Allocate memory at 0x10000
$ ar eax=0x10000              # Point eax to memory
$ ae 0x41414141,eax,=[4]      # Write "AAAA" to [eax]
$ ae eax,[4]                  # Read 4 bytes from [eax]
```

### Emulating Function Execution

```
$ s main                # Seek to main function
$ aei                  # Initialize ESIL VM
$ aeim                 # Initialize memory
$ aeip                 # Set PC to current address
$ aesu 0x10001234      # Run until address
$ ar                   # View registers
```

Sources: `test/db/esil/arm_32`, `test/db/esil/x86_32`, `test/db/cmd/cmd_pde`

## Architecture-Specific ESIL Features

### ARM ESIL Emulation

ESIL supports ARM-specific features like conditional execution, barrel shifter operations, and NEON instructions. The ARM ESIL implementation handles both ARM mode (32-bit) and Thumb mode (16-bit) instructions.

```
$ e asm.arch=arm
$ e asm.bits=32
$ wa "adds r1, r2, r3"
$ aoe           # Output ESIL for current instruction
r2,r3,+,r1,=,0,cf,:=,$z,zf,:=,$s,nf,:=,$o,of,:=,32,$c,pf,:=
```

Sources: `test/db/esil/arm_32`, `test/db/esil/arm_16`

### x86/x86-64 ESIL Emulation

The x86 architecture features extensive ESIL support, including:

* String operations (MOVS, STOS, LODS, etc.)
* Arithmetic with flags (ADC, SBB, etc.)
* MMX/SSE instructions
* System calls

```
$ e asm.arch=x86
$ e asm.bits=64
$ wa "imul rax, rbx"
$ aoe
64,64,rbx,~,64,rax,~,*,>>,rdx,=,rbx,rax,*=,64,64,rax,~,>>,rdx,-,?{,1,1,}{,0,0,},cf,:=,of,:=
```

Sources: `test/db/esil/x86_32`, `test/db/esil/x86_64`

## ESIL Emulation for Program Analysis

ESIL emulation is particularly useful for advanced program analysis:

### Data Flow Analysis

```
$ aei
$ aeim
$ aeip
$ aets+         # Enable ESIL tracing
$ aesu 0x1000   # Run until address
$ aets          # Show trace
```

### Analyzing Conditional Logic

```
$ s branch_instruction
$ aei
$ aeim
$ ar zf=1       # Set zero flag
$ aes           # Step and observe how condition affects execution
$ ar rip        # Check where execution continued
```

### Syscall Emulation

```
$ aei
$ aeim
$ e cmd.esil.intr="echo SYSCALL %d %d"
$ aeip
$ aesu exit_address
```

Sources: `test/db/esil/x86_64`

## Integration with Other Rizin Features

ESIL emulation integrates with other rizin components:

### Visual Mode

The `pde` command performs ESIL-based emulation and shows the effects visually:

```
$ pdeq              # Emulate current function showing registers
$ pde 10            # Emulate 10 instructions
```

Sources: `test/db/cmd/cmd_pde`

### Graphical Analysis

```
$ agf                # Generate control flow graph
$ aesu end_address   # Emulate function to learn possible paths
$ agf                # Compare with original graph
```

## ESIL VM Internals

The ESIL VM consists of several internal components:

```mermaid
graph LR
    subgraph "ESIL VM"
        Stack["ESIL Stack"]
        Parser["ESIL Parser"]
        CPU["CPU State"]
        Memory["Memory"]
        Interrupts["Interrupts Handler"]
    end
    
    subgraph "External Components"
        Core["RzCore"]
        Analysis["Analysis Engine"]
        Debug["Debug Subsystem"]
    end
    
    Core --> Analysis
    Analysis --> Parser
    Parser --> Stack
    Stack --> CPU
    Stack --> Memory
    CPU --> Interrupts
    Memory --> Debug
```

The ESIL VM maintains:

1. A stack for expression evaluation
2. CPU register state
3. Memory state
4. Flags and condition values
5. Interrupt handlers

Sources: `test/db/esil/arm_32`, `test/db/esil/x86_32`

## Troubleshooting and Limitations

### Common Issues

* **Unsupported instructions**: Some complex or rarely used instructions may not have ESIL representation
* **External calls**: Functions outside the current binary require manual emulation or mocking
* **Self-modifying code**: May cause inconsistencies in emulation
* **Floating-point operations**: Limited support in some architectures

### Debugging ESIL

```
$ e esil.debug=true      # Enable ESIL debugging
$ e esil.verbose=true    # Verbose ESIL output
$ aes                    # Step with verbose output
```

Sources: `test/db/esil/x86_32`, `test/db/esil/x86_64`

## Conclusion

ESIL emulation provides a powerful way to analyze code execution without actually running the program. It's particularly useful for:

* Malware analysis
* CTF challenges
* Architecture-independent code analysis
* Vulnerability research
* Analyzing code for embedded systems

By understanding ESIL syntax and commands, you can leverage rizin's emulation capabilities to gain deeper insights into program behavior.

---

# Page: Debug Subsystem

# Debug Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/format/dmp/dmp64.c](librz/bin/format/dmp/dmp64.c)
- [librz/bin/format/dmp/dmp64.h](librz/bin/format/dmp/dmp64.h)
- [librz/bin/format/dmp/dmp_specs.h](librz/bin/format/dmp/dmp_specs.h)
- [librz/bin/format/mdmp/mdmp_windefs.h](librz/bin/format/mdmp/mdmp_windefs.h)
- [librz/bin/p/bin_dmp64.c](librz/bin/p/bin_dmp64.c)
- [librz/bp/bp.c](librz/bp/bp.c)
- [librz/bp/bp_plugin.c](librz/bp/bp_plugin.c)
- [librz/bp/bp_traptrace.c](librz/bp/bp_traptrace.c)
- [librz/bp/bp_watch.c](librz/bp/bp_watch.c)
- [librz/bp/serialize_bp.c](librz/bp/serialize_bp.c)
- [librz/core/cdebug.c](librz/core/cdebug.c)
- [librz/core/cmd/cmd_debug.c](librz/core/cmd/cmd_debug.c)
- [librz/core/cmd_descs/cmd_debug.yaml](librz/core/cmd_descs/cmd_debug.yaml)
- [librz/debug/debug.c](librz/debug/debug.c)
- [librz/debug/dreg.c](librz/debug/dreg.c)
- [librz/debug/p/common_winkd.c](librz/debug/p/common_winkd.c)
- [librz/debug/p/common_winkd.h](librz/debug/p/common_winkd.h)
- [librz/debug/p/debug_dmp.c](librz/debug/p/debug_dmp.c)
- [librz/debug/p/debug_winkd.c](librz/debug/p/debug_winkd.c)
- [librz/debug/p/native/bt/windows-x64.c](librz/debug/p/native/bt/windows-x64.c)
- [librz/debug/p/native/reg/windows-arm.h](librz/debug/p/native/reg/windows-arm.h)
- [librz/debug/serialize_debug.c](librz/debug/serialize_debug.c)
- [librz/debug/trace.c](librz/debug/trace.c)
- [librz/include/rz_bp.h](librz/include/rz_bp.h)
- [librz/include/rz_debug.h](librz/include/rz_debug.h)
- [librz/io/p/io_dmp.c](librz/io/p/io_dmp.c)
- [librz/io/p/io_winkd.c](librz/io/p/io_winkd.c)
- [subprojects/rzwinkd/kd.c](subprojects/rzwinkd/kd.c)
- [subprojects/rzwinkd/kd.h](subprojects/rzwinkd/kd.h)
- [subprojects/rzwinkd/profiles.h](subprojects/rzwinkd/profiles.h)
- [subprojects/rzwinkd/winkd.c](subprojects/rzwinkd/winkd.c)
- [subprojects/rzwinkd/winkd.h](subprojects/rzwinkd/winkd.h)
- [test/db/archos/linux-x64/dbg_bps](test/db/archos/linux-x64/dbg_bps)
- [test/db/archos/linux-x64/dbg_cmdbps](test/db/archos/linux-x64/dbg_cmdbps)
- [test/db/archos/linux-x64/dbg_seginfo](test/db/archos/linux-x64/dbg_seginfo)
- [test/notworking_db/darwin-x64/dbg](test/notworking_db/darwin-x64/dbg)
- [test/unit/test_serialize_debug.c](test/unit/test_serialize_debug.c)

</details>



The Debug Subsystem in Rizin provides a comprehensive framework for debugging native applications and analyzing core dumps. It offers platform-independent debugging capabilities through a plugin-based architecture, handling breakpoints, step execution, register access, memory mapping, and process/thread management.

## Architecture Overview

The debug subsystem is built around a central `RzDebug` structure that orchestrates various debugging components. It uses a plugin-based architecture to support different debugger backends while maintaining a consistent API.

```mermaid
graph TD
    subgraph "Debug Subsystem Architecture"
        RzDebug["RzDebug"] --> RzBreakpoint["RzBreakpoint"]
        RzDebug --> RzDebugPlugin["RzDebugPlugin Interface"]
        RzDebug --> RzReg["RzReg"]
        RzDebug --> RzDebugTrace["RzDebugTrace"]
        RzDebug --> RzDebugMaps["Debug Maps"]
        RzDebug --> RzDebugSession["Debug Session"]
        
        RzBreakpoint --> SwBreakpoints["Software Breakpoints"]
        RzBreakpoint --> HwBreakpoints["Hardware Breakpoints"]
        
        RzDebugPlugin --> NativePlugin["Native Debugger"]
        RzDebugPlugin --> GdbPlugin["GDB Protocol"]
        RzDebugPlugin --> WinKdPlugin["Windows Kernel Debugger"]
        RzDebugPlugin --> DmpPlugin["Memory Dump Analyzer"]
        RzDebugPlugin --> OtherPlugins["Other Backends..."]
        
        RzReg --> RegSync["Register Synchronization"]
        
        RzDebugTrace --> Tracepoints["Tracepoints"]
        RzDebugTrace --> CallTracing["Call Tracing"]
    end
```

Sources: [librz/include/rz_debug.h:240-321](). [librz/debug/debug.c:368-428]()

## Core Components

### RzDebug Structure

The `RzDebug` structure is the central component that holds the current state of the debugging session. It manages:

- The active debugging plugin
- Process and thread information
- Breakpoint management
- Register state
- Tracing functionality
- Memory maps
- Debug sessions

```mermaid
classDiagram
    class RzDebug {
        +char *arch
        +int bits
        +int pid
        +int tid
        +RzList *threads
        +RzBreakpoint *bp
        +RzDebugTrace *trace
        +RzReg *reg
        +RzDebugPlugin *cur
        +RzList *maps
        +RzDebugReason reason
        +RzDebugSession *session
        +bool attach(int pid)
        +bool detach(int pid)
        +bool select(int pid, int tid)
        +int step(int count)
        +int continue_until(ut64 addr)
        +bool reg_sync(int type, int write)
    }
```

Sources: [librz/include/rz_debug.h:240-321]()

### Debug Plugin System

Rizin uses a plugin system to support different debugging backends. Each plugin implements the `RzDebugPlugin` interface:

```mermaid
classDiagram
    class RzDebugPlugin {
        +const char *name
        +const char *license
        +const char *author
        +const char *version
        +ut32 bits
        +const char *arch
        +bool init(RzDebug *dbg, void **user)
        +bool attach(RzDebug *dbg, int pid)
        +bool detach(RzDebug *dbg, int pid)
        +bool step(RzDebug *dbg)
        +bool step_over(RzDebug *dbg)
        +int cont(RzDebug *dbg, int pid, int tid, int sig)
        +RzDebugReasonType wait(RzDebug *dbg, int pid)
        +RzList *threads(RzDebug *dbg, int pid)
        +RzList *pids(RzDebug *dbg, int pid)
        +RzList *map_get(RzDebug *dbg)
        +int reg_read(RzDebug *dbg, int type, ut8 *buf, int size)
        +int reg_write(RzDebug *dbg, int type, const ut8 *buf, int size)
    }
```

Rizin includes several debug plugins, including:

| Plugin Name | Description |
|-------------|-------------|
| native      | Native OS debugging (ptrace, Windows Debug API) |
| gdb         | GDB remote protocol |
| winkd       | Windows kernel debugging |
| dmp         | Windows memory dump analyzer |
| esil        | Emulation-based debugging (ESIL VM) |
| qnx         | QNX debugging |
| rap         | Remote Rizin debugging |
| bochs       | Bochs emulator debugging |

Sources: [librz/include/rz_debug.h:355-399](), [librz/debug/p/debug_winkd.c:433-454]()

### Breakpoint System

The breakpoint system is managed through the `RzBreakpoint` structure. It handles:

- Software breakpoints (code modification)
- Hardware breakpoints (debug registers)
- Conditional breakpoints
- Tracing breakpoints
- Breakpoint plugins for platform-specific implementations

```mermaid
graph TD
    subgraph "Breakpoint System"
        RzBreakpoint["RzBreakpoint"] --> BPs["Breakpoint List"]
        RzBreakpoint --> BpPlugins["BP Plugins"]
        RzBreakpoint --> BpIdx["BP Index"]
        
        BPs --> SwBp["Software BP"]
        BPs --> HwBp["Hardware BP"]
        BPs --> CondBp["Conditional BP"]
        
        BpPlugins --> x86Bp["x86 BP Plugin"]
        BpPlugins --> ArmBp["ARM BP Plugin"]
        
        SwBp --> OrigBytes["Original Bytes"]
        SwBp --> BpBytes["BP Instruction"]
        
        HwBp --> HwRegs["Hardware Debug Registers"]
    end
```

Sources: [librz/include/rz_bp.h:42-67](), [librz/bp/bp.c:279-360]()

### Register Management

Register management is handled through the `RzReg` component. The debug subsystem provides functions to:

- Synchronize registers between the target and Rizin
- Read and write register values
- Update register profiles based on the architecture

```c
RZ_API int rz_debug_reg_sync(RzDebug *dbg, int type, int write) {
    // Synchronizes registers between the target and Rizin
    // type: register type (GPR, FPU, etc.)
    // write: true to write to target, false to read from target
}

RZ_API ut64 rz_debug_reg_get(RzDebug *dbg, const char *name) {
    // Gets the value of a register by name
}

RZ_API int rz_debug_reg_set(RzDebug *dbg, const char *name, ut64 num) {
    // Sets the value of a register by name
}
```

Sources: [librz/debug/dreg.c:9-37]()

### Memory Maps

The debug subsystem provides functions to retrieve and manage memory maps from the target process:

```mermaid
graph TD
    subgraph "Memory Maps System"
        RzDebug["RzDebug"] --> Maps["RzList *maps"]
        Maps --> MapItems["RzDebugMap Items"]
        
        MapItems --> MapAddr["Map Address"]
        MapItems --> MapSize["Map Size"]
        MapItems --> MapPerms["Map Permissions"]
        MapItems --> MapName["Map Name/Path"]
        
        RzDebug --> MapSync["rz_debug_map_sync()"]
        RzDebug --> MapGet["rz_debug_map_get()"]
        RzDebug --> MapList["rz_debug_map_list()"]
        RzDebug --> ModulesList["rz_debug_modules_list()"]
    end
```

Sources: [librz/include/rz_debug.h:138-148](), [librz/debug/debug.c:1958-2032]()

## Debug Workflow

### Initialization and Attaching

The debugging process typically starts with initializing the debug subsystem and attaching to a target:

```c
// Initialize the debug subsystem
RzDebug *dbg = rz_debug_new();

// Select a debug plugin
rz_debug_use(dbg, "native");  // Use native debugger

// Attach to a process
rz_debug_attach(dbg, pid);

// Select process and thread
rz_debug_select(dbg, pid, tid);
```

Sources: [librz/debug/debug.c:368-397]()

### Breakpoint Handling

The debug subsystem has a sophisticated breakpoint handling system:

```mermaid
sequenceDiagram
    participant User
    participant Core
    participant Debug as RzDebug
    participant BP as RzBreakpoint
    participant Target

    User->>Core: Add Breakpoint Command (db)
    Core->>Debug: rz_debug_bp_add()
    Debug->>BP: rz_bp_add_sw() / rz_bp_add_hw()
    BP->>Target: Set Breakpoint
    Note over BP,Target: For SW BP: Replace instruction with trap
    Note over BP,Target: For HW BP: Set debug register

    User->>Core: Continue (dc)
    Core->>Debug: rz_debug_continue()
    Debug->>Target: Continue Execution
    Target-->>Debug: Hit Breakpoint
    Debug-->>Core: Return Reason (BREAKPOINT)
    Core-->>User: Show State
```

Sources: [librz/debug/debug.c:65-198](), [librz/bp/bp.c:279-360]()

### Step Execution

The debug subsystem supports various stepping mechanisms:

```mermaid
graph TD
    subgraph "Stepping Mechanisms"
        rz_debug_step["rz_debug_step()"] --> StepNormal["Step Single Instruction"]
        rz_debug_step_over["rz_debug_step_over()"] --> StepOver["Step Over Call Instructions"]
        rz_debug_continue_until["rz_debug_continue_until()"] --> StepUntil["Continue Until Address"]
        rz_debug_continue_until_nontraced["rz_debug_continue_until_nontraced()"] --> StepUntilNontraced["Continue Until Non-Traced Region"]
        rz_debug_continue_syscall["rz_debug_continue_syscall()"] --> StepUntilSyscall["Continue Until Syscall"]
    end
```

Sources: [librz/core/cdebug.c:57-80](), [librz/core/cdebug.c:202-214]()

## Platform-Specific Debugging

### Windows Kernel Debugging (winkd)

Rizin supports Windows kernel debugging through the `winkd` plugin that communicates with Windows using the KD (Kernel Debugger) protocol:

```mermaid
graph TD
    subgraph "Windows Kernel Debugging"
        WinKD["winkd plugin"] --> KDProto["KD Protocol"]
        KDProto --> Transport["Transport Layer (Serial/Pipe/Network)"]
        Transport --> WindowsTarget["Windows Target"]
        
        WinKD --> KDCtx["KdCtx Structure"]
        KDCtx --> WindCtx["WindCtx (Context)"]
        WindCtx --> ProcList["Process List"]
        WindCtx --> ThreadList["Thread List"]
        WindCtx --> MemMaps["Memory Maps"]
        WindCtx --> Modules["Loaded Modules"]
    end
```

Sources: [librz/debug/p/debug_winkd.c:15-455](), [subprojects/rzwinkd/winkd.c:1-988]()

### Memory Dump Analysis (dmp)

Rizin can analyze Windows memory dumps through the `dmp` plugin:

```mermaid
graph TD
    subgraph "Memory Dump Analysis"
        DmpPlugin["dmp plugin"] --> DmpCtx["DmpCtx Structure"]
        DmpCtx --> WindCtx["WindCtx (Context)"]
        DmpCtx --> DumpHeader["Dump Header"]
        DmpCtx --> TriageData["Triage Data"]
        DmpCtx --> MemoryData["Memory Data"]
        DmpCtx --> KernelData["Kernel Info"]
        
        DmpPlugin --> ModuleList["Module List"]
        DmpPlugin --> ProcessList["Process List"]
        DmpPlugin --> ThreadList["Thread List"]
    end
```

Sources: [librz/debug/p/debug_dmp.c:15-455](), [librz/bin/format/dmp/dmp64.c:1-50]()

## Command Interface

The debug subsystem exposes functionality through a comprehensive command set:

| Command | Description | Example |
|---------|-------------|---------|
| `db` | Manage breakpoints | `db 0x1234` |
| `dc` | Continue execution | `dc` |
| `ds` | Step execution | `ds` |
| `dso` | Step over | `dso` |
| `dt` | Manage traces | `dt` |
| `dm` | Show memory maps | `dm` |
| `drr` | Show registers | `drr` |
| `dp` | Show processes | `dp` |
| `dpt` | Show threads | `dpt` |
| `dx` | Send commands to debugger | `dx !io` |

```mermaid
graph TD
    subgraph "Debug Commands"
        DbCmd["db (Breakpoints)"] --> DbAdd["db (Add BP)"]
        DbCmd --> DbList["dbl (List BPs)"]
        DbCmd --> DbDel["db- (Delete BP)"]
        DbCmd --> DbEnable["dbe (Enable BP)"]
        
        DcCmd["dc (Continue)"] --> DcPlain["dc (Continue)"]
        DcCmd --> DcUntil["dcu (Continue Until)"]
        DcCmd --> DcSyscall["dcs (Continue Until Syscall)"]
        
        DsCmd["ds (Step)"] --> DsStep["ds (Step)"]
        DsCmd --> DsOver["dso (Step Over)"]
        DsCmd --> DsEsil["dse (Step ESIL)"]
        
        DmCmd["dm (Memory)"] --> DmList["dm (List Maps)"]
        DmCmd --> DmModules["dmm (List Modules)"]
        
        DrCmd["dr (Registers)"] --> DrShow["dr (Show Regs)"]
        DrCmd --> DrSet["dr name=value (Set Reg)"]
        DrCmd --> DrProfile["drp (Reg Profile)"]
        
        DpCmd["dp (Process)"] --> DpList["dp (List Processes)"]
        DpCmd --> DpSelect["dp pid (Select Process)"]
        DpCmd --> DpThread["dpt (List Threads)"]
    end
```

Sources: [librz/core/cmd/cmd_debug.c:1-150](), [librz/core/cmd_descs/cmd_debug.yaml:1-250]()

## Debug Reason Types

When debugging, the subsystem reports different reasons for why execution has stopped:

| Reason Type | Description |
|-------------|-------------|
| `NONE` | No specific reason |
| `SIGNAL` | Received a signal |
| `SEGFAULT` | Segmentation fault |
| `BREAKPOINT` | Hit a breakpoint |
| `TRACEPOINT` | Hit a tracepoint |
| `STEP` | Stepped instruction |
| `ABORT` | Process aborted |
| `NEW_LIB` | New library loaded |
| `NEW_TID` | New thread created |
| `NEW_PID` | New process created |
| `EXIT_PID` | Process exited |
| `EXIT_TID` | Thread exited |
| `TRAP` | Trap exception |

Sources: [librz/include/rz_debug.h:90-118]()

## API Usage Examples

### Basic Debugging Session

```c
// Initialize debug subsystem
RzDebug *dbg = rz_debug_new();
rz_debug_use(dbg, "native");  // Use native debugger

// Attach to process
rz_debug_attach(dbg, pid);

// Set breakpoint
rz_debug_bp_add(dbg, addr, 1, false, false, 0, NULL, 0);

// Continue execution
rz_debug_continue(dbg);

// When breakpoint is hit, read registers
rz_debug_reg_sync(dbg, RZ_REG_TYPE_GPR, false);
ut64 pc = rz_debug_reg_get(dbg, "PC");

// Step one instruction
rz_debug_step(dbg, 1);

// Detach and cleanup
rz_debug_detach(dbg, pid);
rz_debug_free(dbg);
```

Sources: [librz/debug/debug.c:451-468](), [librz/debug/debug.c:368-397]()

### Memory and Module Information

```c
// Get memory maps
RzList *maps = rz_debug_map_list(dbg, false);
RzListIter *iter;
RzDebugMap *map;
rz_list_foreach (maps, iter, map) {
    printf("0x%08"PFMT64x" - 0x%08"PFMT64x" %s\n", 
           map->addr, map->addr_end, map->name);
}

// Get loaded modules
RzList *modules = rz_debug_modules_list(dbg);
rz_list_foreach (modules, iter, map) {
    printf("Module: %s at 0x%08"PFMT64x"\n", map->name, map->addr);
}
```

Sources: [librz/debug/p/debug_winkd.c:358-384](), [librz/core/cmd/cmd_debug.c:596-630]()

## Debug Sessions and Snapshots

Rizin supports debug sessions for saving and restoring the state of a debugging session:

```mermaid
graph TD
    subgraph "Debug Session Management"
        Session["RzDebugSession"] --> Checkpoints["Checkpoints"]
        Session --> Memory["Memory Changes"]
        Session --> Registers["Register Changes"]
        
        Checkpoints --> RegisterArena["Register Arenas"]
        Checkpoints --> MemorySnaps["Memory Snapshots"]
        
        Commands --> SessionSave["Session Save"]
        Commands --> SessionRestore["Session Restore"]
        Commands --> SessionList["Session List"]
    end
```

Sources: [librz/include/rz_debug.h:191-200]()

## Limitations and Considerations

- Platform-specific features may not be available on all debug backends
- Hardware breakpoints are limited in number (typically 4 on x86)
- Some operations may require elevated privileges (e.g., kernel debugging)
- Performance can vary based on the selected debug backend
- Remote debugging may have higher latency

Sources: [librz/debug/debug.c:1832-1850]()

---

# Page: Windows Kernel Debugging

# Windows Kernel Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/format/dmp/dmp64.c](librz/bin/format/dmp/dmp64.c)
- [librz/bin/format/dmp/dmp64.h](librz/bin/format/dmp/dmp64.h)
- [librz/bin/format/dmp/dmp_specs.h](librz/bin/format/dmp/dmp_specs.h)
- [librz/bin/format/mdmp/mdmp_windefs.h](librz/bin/format/mdmp/mdmp_windefs.h)
- [librz/bin/p/bin_dmp64.c](librz/bin/p/bin_dmp64.c)
- [librz/debug/p/common_winkd.c](librz/debug/p/common_winkd.c)
- [librz/debug/p/common_winkd.h](librz/debug/p/common_winkd.h)
- [librz/debug/p/debug_dmp.c](librz/debug/p/debug_dmp.c)
- [librz/debug/p/debug_winkd.c](librz/debug/p/debug_winkd.c)
- [librz/debug/p/native/bt/windows-x64.c](librz/debug/p/native/bt/windows-x64.c)
- [librz/debug/p/native/reg/windows-arm.h](librz/debug/p/native/reg/windows-arm.h)
- [librz/io/p/io_dmp.c](librz/io/p/io_dmp.c)
- [librz/io/p/io_winkd.c](librz/io/p/io_winkd.c)
- [subprojects/rzwinkd/kd.c](subprojects/rzwinkd/kd.c)
- [subprojects/rzwinkd/kd.h](subprojects/rzwinkd/kd.h)
- [subprojects/rzwinkd/profiles.h](subprojects/rzwinkd/profiles.h)
- [subprojects/rzwinkd/winkd.c](subprojects/rzwinkd/winkd.c)
- [subprojects/rzwinkd/winkd.h](subprojects/rzwinkd/winkd.h)

</details>



This page documents Rizin's capabilities for debugging Windows kernel targets through two main approaches: live kernel debugging with the Windows Kernel Debugger (WinKD) protocol and analysis of Windows kernel crash dumps (DMP files). These features allow reverse engineers and security researchers to analyze Windows kernel code, drivers, and crash scenarios.

For user-mode Windows debugging, see the [Windows User-Mode Debugging](#4.2) page.

## Overview

Rizin provides two primary methods for Windows kernel debugging:

1. **Live Kernel Debugging** - Using the KD (Kernel Debugger) protocol to connect to a Windows machine configured for kernel debugging
2. **Crash Dump Analysis** - Loading and analyzing Windows memory dumps (.dmp files) generated during system crashes

The following diagram illustrates the high-level architecture of Rizin's Windows kernel debugging capabilities:

```mermaid
graph TD
    subgraph "Windows Target Machine"
        WinKernel["Windows Kernel"]
        KdComponent["KD Component"]
    end

    subgraph "Rizin"
        RzCore["RzCore"]
        RzDebug["RzDebug"]
        
        subgraph "Kernel Debug Plugins"
            WinKDPlugin["debug_winkd Plugin"]
            DMPPlugin["debug_dmp Plugin"]
        end
        
        subgraph "I/O Plugins"
            WinKDIO["io_winkd Plugin"]
            DMPIO["io_dmp Plugin"]
        end
        
        subgraph "Supporting Libraries"
            RzWinKD["rzwinkd Library"]
            KDProtocol["KD Protocol Implementation"]
            DMPHandling["DMP Format Handlers"]
        end
    end

    SerialCom["Serial/Pipe Connection"]
    DumpFile["Crash Dump (.dmp) File"]

    WinKernel --- KdComponent
    KdComponent --- SerialCom
    SerialCom --- WinKDIO
    DumpFile --- DMPIO
    
    WinKDIO --- RzWinKD
    DMPIO --- DMPHandling
    
    RzWinKD --- KDProtocol
    
    WinKDPlugin --- RzWinKD
    DMPPlugin --- DMPHandling
    
    WinKDPlugin --- RzDebug
    DMPPlugin --- RzDebug
    
    RzDebug --- RzCore
```

Sources:
- [subprojects/rzwinkd/winkd.c](subprojects/rzwinkd/winkd.c)
- [librz/debug/p/debug_winkd.c](librz/debug/p/debug_winkd.c)
- [librz/debug/p/debug_dmp.c](librz/debug/p/debug_dmp.c)
- [librz/io/p/io_winkd.c](librz/io/p/io_winkd.c)
- [librz/io/p/io_dmp.c](librz/io/p/io_dmp.c)

## KD Protocol and Communication

Windows Kernel Debugging uses a specialized protocol called KD (Kernel Debugger) protocol for communication between the debugger and the target system. Rizin implements this protocol in the `rzwinkd` library.

### KD Packet Types

The KD protocol uses a structured packet format for communication:

```mermaid
graph TD
    subgraph "KD Packet Structure"
        Leader["Leader (4 bytes)"]
        Type["Type (2 bytes)"]
        Length["Length (2 bytes)"]
        Id["ID (4 bytes)"]
        Checksum["Checksum (4 bytes)"]
        Data["Data Payload (variable)"]
    end

    Leader --> Type
    Type --> Length
    Length --> Id
    Id --> Checksum
    Checksum --> Data
```

The main packet types include:

| Packet Type | Value | Description |
|-------------|-------|-------------|
| UNUSED | 0 | Unused packet |
| STATE_CHANGE32 | 1 | 32-bit state change notification |
| STATE_MANIPULATE | 2 | Manipulation commands (read/write memory, etc.) |
| DEBUG_IO | 3 | Debug I/O operations |
| ACKNOWLEDGE | 4 | Acknowledge packet |
| RESEND | 5 | Request to resend packet |
| RESET | 6 | Reset notification |
| STATE_CHANGE64 | 7 | 64-bit state change notification |
| POLL_BREAKIN | 8 | Poll break-in |
| TRACE_IO | 9 | Trace I/O |
| CONTROL_REQUEST | 10 | Control request |
| FILE_IO | 11 | File I/O operations |

Sources:
- [subprojects/rzwinkd/kd.h:17-31](subprojects/rzwinkd/kd.h:17-31)
- [subprojects/rzwinkd/kd.c:25-39](subprojects/rzwinkd/kd.c:25-39)
- [subprojects/rzwinkd/kd.c:41-78](subprojects/rzwinkd/kd.c:41-78)

### Connection Methods

Rizin supports two connection methods for live kernel debugging:

1. **Serial/Named Pipe** - Traditional kernel debugging through serial port or named pipe
2. **Network (KDNet)** - Network-based kernel debugging

```mermaid
graph LR
    subgraph "Connection Methods"
        SerialPipe["Serial/Named Pipe"]
        Network["Network (KDNet)"]
    end

    subgraph "Rizin"
        IO["I/O Subsystem"]
        Transport["Transport Layer"]
        KD["KD Protocol"]
    end

    SerialPipe --> |"iob_pipe"| Transport
    Network --> |"iob_net"| Transport
    Transport --> KD
    KD --> IO
```

The connection URI format is:
- For Pipe: `winkd://\\.\pipe\com_X` (Windows) or `winkd:///tmp/windbg.pipe` (Linux)
- For Network: `winkd://host:port:key`

Sources:
- [librz/io/p/io_winkd.c:52-107](librz/io/p/io_winkd.c:52-107)
- [subprojects/rzwinkd/kd.c:80-145](subprojects/rzwinkd/kd.c:80-145)

## Windows Crash Dump Analysis

Windows kernel crash dumps (.dmp files) can be analyzed using Rizin's DMP plugin. The plugin supports various dump types including full memory dumps, kernel memory dumps, and triage dumps.

### DMP File Format

Windows crash dumps follow a structured format that includes:

1. Header information with system details
2. Physical memory runs or bitmap of present pages
3. Context records (CPU registers at time of crash)
4. Various system information

```mermaid
graph TD
    subgraph "DMP File Structure"
        Header["File Header"]
        MemoryDesc["Memory Descriptor"]
        Context["Context Record"]
        Exception["Exception Information"]
        KernelData["Kernel Data"]
        MemoryData["Memory Data/Pages"]
    end

    Header --> MemoryDesc
    Header --> Context
    Header --> Exception
    Header --> KernelData
    MemoryDesc --> MemoryData
```

Rizin supports several dump types:

| Type ID | Name | Description |
|---------|------|-------------|
| 0 | UNKNOWN | Unknown dump type |
| 1 | FULL | Full memory dump |
| 2 | SUMMARY | Summary dump |
| 3 | HEADER | Header-only dump |
| 4 | TRIAGE | Triage dump (minimal) |
| 5 | BITMAPFULL | Full dump with bitmap |
| 6 | BITMAPKERNEL | Kernel dump with bitmap |
| 7 | AUTOMATIC | Automatic dump |

Sources:
- [librz/bin/format/dmp/dmp_specs.h:16-23](librz/bin/format/dmp/dmp_specs.h:16-23)
- [librz/bin/format/dmp/dmp64.c:120-173](librz/bin/format/dmp/dmp64.c:120-173)
- [librz/bin/p/bin_dmp64.c:22-81](librz/bin/p/bin_dmp64.c:22-81)

### Loading and Analyzing Dump Files

The DMP plugin allows Rizin to load crash dumps for analysis using the `dmp://` URI format. The process involves:

1. Parsing the DMP header and system information
2. Loading memory pages described in the dump
3. Setting up the debug context based on CPU state at crash time
4. Downloading and loading PDB symbols for kernel modules

```mermaid
graph TD
    LoadDmp["Load DMP File"]
    ParseHeader["Parse DMP Header"]
    LoadMemory["Load Memory Pages"]
    SetupContext["Setup CPU Context"]
    FindKernel["Find Kernel Modules"]
    DownloadSymbols["Download PDB Symbols"]
    ReadyDebug["Ready for Debugging"]

    LoadDmp --> ParseHeader
    ParseHeader --> LoadMemory
    LoadMemory --> SetupContext
    SetupContext --> FindKernel
    FindKernel --> DownloadSymbols
    DownloadSymbols --> ReadyDebug
```

Sources:
- [librz/debug/p/debug_dmp.c:15-230](librz/debug/p/debug_dmp.c:15-230)
- [librz/io/p/io_dmp.c:10-184](librz/io/p/io_dmp.c:10-184)

## Live Kernel Debugging

Rizin's WinKD plugin enables live kernel debugging by connecting to a Windows system with kernel debugging enabled.

### Setting Up Kernel Debugging

To use live kernel debugging:

1. Configure the target Windows system for kernel debugging
   - Enable debugging via `bcdedit /debug on`
   - Set the debugging transport: `bcdedit /dbgsettings serial debugport:n baudrate:115200`
   - Or for network: `bcdedit /dbgsettings net hostip:w.x.y.z port:50000 key:1.2.3.4`

2. Connect Rizin to the target:
   ```
   rizin -d winkd://\\.\pipe\com1    # for local pipe
   rizin -d winkd://192.168.1.100:50000:1.2.3.4    # for network
   ```

3. Synchronize with the target:
   - Rizin will automatically attempt to synchronize with the target
   - You can verify version information and OS details

Sources:
- [librz/debug/p/debug_winkd.c:155-225](librz/debug/p/debug_winkd.c:155-225)
- [subprojects/rzwinkd/winkd.c:1085-1159](subprojects/rzwinkd/winkd.c:1085-1159)

### Debugging Commands and Features

Once connected, Rizin provides several kernel-specific debugging features:

| Command | Description |
|---------|-------------|
| `dp` | List processes |
| `dpt` | List threads |
| `dm` | List memory maps |
| `dmp` | List modules |
| `dr` | Read registers |
| `db` | Set breakpoints |
| `dc` | Continue execution |
| `dbt` | Show backtrace |

The WinKD plugin supports various debugging operations:

- Reading and writing memory (virtual and physical)
- Setting hardware and software breakpoints
- Process and thread inspection
- Loading symbols via PDB files
- Backtrace generation

```mermaid
graph TD
    subgraph "Kernel Debugging Operations"
        Memory["Memory Operations"]
        Breakpoints["Breakpoint Management"]
        ThreadOps["Thread Management"]
        ProcOps["Process Management"]
        Continue["Execution Control"]
        Registers["Register Access"]
    end

    subgraph "Rizin WinKD Implementation"
        KdRead["winkd_read_at"]
        KdWrite["winkd_write_at"]
        KdBkpt["winkd_bkpt"]
        KdCont["winkd_continue"]
        KdRegs["winkd_read/write_reg"]
        KdProc["winkd_list_process"]
        KdThread["winkd_list_threads"]
    end

    Memory --> KdRead
    Memory --> KdWrite
    Breakpoints --> KdBkpt
    Continue --> KdCont
    Registers --> KdRegs
    ProcOps --> KdProc
    ThreadOps --> KdThread
```

Sources:
- [librz/debug/p/debug_winkd.c:269-356](librz/debug/p/debug_winkd.c:269-356)
- [librz/debug/p/debug_winkd.c:389-431](librz/debug/p/debug_winkd.c:389-431)
- [subprojects/rzwinkd/winkd.c:476-566](subprojects/rzwinkd/winkd.c:476-566)

## Internal Architecture

Rizin's Windows kernel debugging capabilities are built with a layered architecture:

```mermaid
graph TD
    subgraph "Rizin Core"
        Core["RzCore"]
        Analysis["RzAnalysis"]
        Debug["RzDebug"]
        IO["RzIO"]
        Bin["RzBin"]
    end

    subgraph "Debug Plugins"
        WinKDPlugin["debug_winkd Plugin"]
        DMPPlugin["debug_dmp Plugin"]
    end

    subgraph "IO Plugins"
        WinKDIO["io_winkd Plugin"]
        DMPIO["io_dmp Plugin"]
    end

    subgraph "WINKD Library"
        KDCtx["KdCtx (Context)"]
        WindCtx["WindCtx (Windows Context)"]
        KDProtocol["KD Protocol Implementation"]
        Transport["Transport Interface"]
    end

    subgraph "DMP Handling"
        DMP64["DMP64 Parser"]
        DMPCtx["DMP Context"]
        DMPMem["DMP Memory Manager"]
    end

    Core --> Debug
    Core --> IO
    Core --> Bin
    Core --> Analysis

    Debug --> WinKDPlugin
    Debug --> DMPPlugin

    IO --> WinKDIO
    IO --> DMPIO

    WinKDPlugin --> WinKDIO
    WinKDIO --> KDCtx

    DMPPlugin --> DMPIO
    DMPIO --> DMPCtx

    KDCtx --> WindCtx
    KDCtx --> KDProtocol
    KDProtocol --> Transport

    DMPCtx --> WindCtx
    DMPCtx --> DMP64
    DMP64 --> DMPMem
```

### Key Data Structures

The main data structures that support Windows kernel debugging:

#### WindCtx (Wind Context)

Stores the Windows-specific debugging context:

```c
typedef struct _WindCtx {
    Profile *profile;           // System profile with offsets
    WindReadAt *read_at_physical;      // Function to read physical memory
    WindReadAt *read_at_kernel_virtual;  // Function to read kernel virtual memory
    WindWriteAt *write_at_physical;     // Function to write physical memory
    void *user;                 // User data
    ut64 KdDebuggerDataBlock;   // KDBG data block address
    ut64 PsLoadedModuleList;    // Loaded modules list
    ut64 PsActiveProcessHead;   // Active process list
    bool is_64bit;              // Is 64-bit system
    bool is_pae;                // Has PAE enabled
    bool is_arm;                // Is ARM architecture
    WindProc target;            // Current target process
    WindThread target_thread;   // Current target thread
} WindCtx;
```

#### KdCtx (KD Context)

Manages the KD protocol state:

```c
typedef struct _KdCtx {
    WindCtx windctx;            // Windows context
    io_desc_t *desc;            // I/O descriptor
    ut32 seq_id;                // Sequence ID for packets
    ut32 last_received_id;      // Last received packet ID
    int syncd;                  // Synchronized flag
    int cpu_count;              // CPU count
    int cpu;                    // Current CPU
    RzList *plist_cache;        // Process list cache
    RzList *tlist_cache;        // Thread list cache
    RzThreadLock *dontmix;      // Thread synchronization
    WindModule kernel_module;   // Kernel module info
    ut8 *context_cache;         // Context cache
    int context_cache_size;     // Context cache size
    bool context_cache_valid;   // Context cache validity
    bool breaked;               // Break state
} KdCtx;
```

#### DmpCtx (DMP Context)

Manages DMP file debugging state:

```c
typedef struct _DmpCtx {
    WindCtx windctx;            // Windows context
    ut32 type;                  // DMP file type
    ut64 target;                // Target type 
    ut64 kernelDirectoryTable;  // Kernel page directory
    RzIODesc *backend;          // I/O backend
    RzVector KiProcessorBlock;  // Processor block addresses
    ut32 kprcb_context_offset;  // Context offset in KPRCB
    ut32 kthread_switch_frame_offset; // Switch frame offset
    ut32 kthread_process_offset; // Process offset in KTHREAD
    ut8 *context;               // Context data
    size_t context_sz;          // Context size
    void *bf;                   // Binary file
} DmpCtx;
```

Sources:
- [subprojects/rzwinkd/winkd.h:79-93](subprojects/rzwinkd/winkd.h:79-93)
- [subprojects/rzwinkd/winkd.h:95-111](subprojects/rzwinkd/winkd.h:95-111)
- [subprojects/rzwinkd/winkd.h:118-131](subprojects/rzwinkd/winkd.h:118-131)

### Windows Version Profiles

Rizin maintains a database of Windows kernel structure offsets for different Windows versions. These profiles are essential because the structure layouts can change between Windows versions.

The profiles define offsets for key structures like:
- EPROCESS (Process object)
- ETHREAD (Thread object)
- PEB (Process Environment Block)

```mermaid
graph TD
    subgraph "Profile Selection"
        GetVersion["Get Windows Version"]
        GetServicePack["Get Service Pack"]
        GetArchitecture["Get Architecture"]
        ProfileTable["Profile Table"]
        SelectedProfile["Selected Profile"]
    end

    GetVersion --> ProfileTable
    GetServicePack --> ProfileTable
    GetArchitecture --> ProfileTable
    ProfileTable --> SelectedProfile

    subgraph "Profile Usage"
        Offsets["Structure Offsets"]
        ReadProcess["Read Process Info"]
        ReadThread["Read Thread Info"]
        WalkVad["Walk VAD Tree"]
    end

    SelectedProfile --> Offsets
    Offsets --> ReadProcess
    Offsets --> ReadThread
    Offsets --> WalkVad
```

Supported Windows versions include:
- Windows XP (SP2, SP3)
- Windows 7 (SP0, SP1)
- Windows 8/8.1
- Windows 10 (various versions)
- Windows 11
- Windows Server 2003, Vista

Sources:
- [subprojects/rzwinkd/profiles.h:4-230](subprojects/rzwinkd/profiles.h:4-230)
- [subprojects/rzwinkd/winkd.c:59-79](subprojects/rzwinkd/winkd.c:59-79)

## PDB Symbol Integration

A critical aspect of Windows kernel debugging is loading symbol information through PDB files. Rizin can automatically download and use PDB files from Microsoft's symbol servers.

```mermaid
graph TD
    subgraph "Symbol Resolution Process"
        FindModule["Find Kernel Module"]
        GetTimestamp["Get Module Timestamp/Size"]
        DownloadPDB["Download PDB"]
        LoadSymbols["Load Symbols"]
        BuildProfile["Build Dynamic Profile"]
    end

    FindModule --> GetTimestamp
    GetTimestamp --> DownloadPDB
    DownloadPDB --> LoadSymbols
    LoadSymbols --> BuildProfile

    subgraph "Symbol Usage"
        SymbolNames["Symbol Names"]
        TypeInfo["Type Information"]
        OffsetInfo["Structure Offsets"]
        Addresses["Function Addresses"]
    end

    BuildProfile --> SymbolNames
    BuildProfile --> TypeInfo
    BuildProfile --> OffsetInfo
    BuildProfile --> Addresses
```

The PDB integration enables:
- Automatic download of symbols for ntoskrnl.exe and other kernel modules
- Structure offset calculation for Windows-specific structures
- Type information for variables and function parameters
- Improved function recognition and naming

Sources:
- [librz/debug/p/debug_winkd.c:182-211](librz/debug/p/debug_winkd.c:182-211)
- [librz/debug/p/common_winkd.c:7-117](librz/debug/p/common_winkd.c:7-117)

## Memory Translation and Access

Windows kernel debugging requires translation between different address spaces:

1. **Physical Memory** - Raw physical memory addresses
2. **Kernel Virtual Memory** - Kernel-space virtual addresses
3. **User Virtual Memory** - Process-specific virtual addresses

Rizin implements the page table walking algorithm to translate between these address spaces:

```mermaid
graph TD
    VA["Virtual Address"] --> CR3["Page Directory Base (CR3)"]
    
    subgraph "Address Translation"
        CR3 --> PML4["PML4 Entry (64-bit only)"]
        PML4 --> PDPT["Page Directory Pointer Table"]
        PDPT --> PD["Page Directory"]
        PD --> PT["Page Table"]
        PT --> PA["Physical Address"]
        
        PD -->|"Large Page"| PA
        PDPT -->|"Huge Page"| PA
    end
    
    PA --> Memory["Physical Memory"]
    Memory --> Data["Data"]
```

The virtual address translation implementation varies based on:
- Architecture (x86, x64, ARM, ARM64)
- Paging mode (with or without PAE)
- Page size (4KB, 2MB, 1GB)

Sources:
- [subprojects/rzwinkd/winkd.c:858-959](subprojects/rzwinkd/winkd.c:858-959)
- [subprojects/rzwinkd/winkd.c:568-603](subprojects/rzwinkd/winkd.c:568-603)

## Practical Usage Examples

### Working with Live Kernel Debugging

1. Connect to a kernel debugger:
   ```
   rizin -d winkd://COM1
   ```

2. Wait for synchronization and get kernel info:
   ```
   [0x00000000]> i~kernel
   kernel.base=0xfffff80640000000
   kernel.file=\SystemRoot\system32\ntoskrnl.exe
   ```

3. List processes and switch to a process:
   ```
   [0x00000000]> dp
   pid  uid  status  thread  name
   4    0    s       true    System
   324  0    s       true    svchost.exe
   680  0    s       true    csrss.exe
   
   [0x00000000]> dps 680
   ```

4. List modules and set breakpoints:
   ```
   [0x00000000]> dmp
   0xfffff80640000000 - 0xfffff80640c1c000 \SystemRoot\system32\ntoskrnl.exe
   0xfffff88000ca0000 - 0xfffff88000d0b000 \SystemRoot\system32\drivers\ACPI.sys
   
   [0x00000000]> db nt!ExAllocatePoolWithTag
   ```

5. Continue execution and examine crash:
   ```
   [0x00000000]> dc
   hit breakpoint at: nt!ExAllocatePoolWithTag
   [0xfffff806403a8db0]> dr
   rax = 0x0000000000000000
   rbx = 0xffffd10f44e13b70
   ```

### Analyzing Crash Dumps

1. Load a crash dump file:
   ```
   rizin -d dmp://memory.dmp
   ```

2. View crash information:
   ```
   [0x00000000]> i~bugcheck
   bugcheck=0x0000001e (KMODE_EXCEPTION_NOT_HANDLED)
   bugcheck.arg1=0xffffffffc0000005
   bugcheck.arg2=0xfffff8034db38e7e
   ```

3. Examine the exception context:
   ```
   [0x00000000]> dr
   rax = 0x0000000000000000
   rbx = 0xffffd00654763b70
   rcx = 0x0000000000000000
   rdx = 0x0000000000000000
   rip = 0xfffff8034db38e7e
   ```

4. List loaded modules and analyze the crashing module:
   ```
   [0x00000000]> dmp~bad
   0xfffff880143b1000 - 0xfffff880143d0000 \SystemRoot\system32\drivers\BadDriver.sys
   
   [0x00000000]> aa @ 0xfffff880143b1000
   [0x00000000]> afl @ 0xfffff880143b1000
   ```

5. View the backtrace from the crash:
   ```
   [0x00000000]> dbt
   0  0xfffff8034db38e7e    rip nt!KeBugCheckEx+0x1e
   1  0xfffff880143c2f45    rbp BadDriver!BadFunction+0x45
   2  0xfffff8034dbd4650    r14 nt!IofCallDriver+0x50
   ```

Sources:
- [librz/debug/p/debug_winkd.c:47-120](librz/debug/p/debug_winkd.c:47-120)
- [librz/debug/p/debug_winkd.c:249-263](librz/debug/p/debug_winkd.c:249-263)
- [librz/debug/p/debug_dmp.c:389-401](librz/debug/p/debug_dmp.c:389-401)

## Limitations and Known Issues

1. **Arch Support** - Primarily focused on x86 and x64 architectures, with limited ARM/ARM64 support

2. **Windows Version Compatibility** - May require profile updates for new Windows versions

3. **Symbol Resolution** - Dependent on availability of symbols from Microsoft's symbol servers

4. **KD Protocol Limitations** - Some advanced KD features might not be fully implemented

5. **Memory Access** - Full memory access depends on the type of dump or debugging session

6. **Performance** - Memory translation can be slow for complex virtual address spaces

Sources:
- [librz/debug/p/debug_winkd.c:433-454](librz/debug/p/debug_winkd.c:433-454)
- [librz/debug/p/debug_dmp.c:14-207](librz/debug/p/debug_dmp.c:14-207)

## Conclusion

Rizin's Windows kernel debugging capabilities provide powerful tools for analyzing Windows kernel code, drivers, and crash dumps. Through the implementation of the KD protocol and DMP file format parsers, Rizin enables both live debugging and post-mortem analysis of Windows kernel issues.

The combination of PDB symbol integration, memory translation, and specialized data structure handling makes Rizin a comprehensive environment for Windows kernel analysis.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/cons/canvas_line.c](librz/cons/canvas_line.c)
- [librz/cons/cons.c](librz/cons/cons.c)
- [librz/cons/cutf8.c](librz/cons/cutf8.c)
- [librz/cons/dietline.c](librz/cons/dietline.c)
- [librz/cons/grep.c](librz/cons/grep.c)
- [librz/cons/hud.c](librz/cons/hud.c)
- [librz/cons/input.c](librz/cons/input.c)
- [librz/cons/line.c](librz/cons/line.c)
- [librz/core/agraph.c](librz/core/agraph.c)
- [librz/core/cmd/cmd_interactive.c](librz/core/cmd/cmd_interactive.c)
- [librz/core/cmd/cmd_interactive_panel.c](librz/core/cmd/cmd_interactive_panel.c)
- [librz/core/cmd/cmd_magic.c](librz/core/cmd/cmd_magic.c)
- [librz/core/cmd_descs/cmd_interactive.yaml](librz/core/cmd_descs/cmd_interactive.yaml)
- [librz/core/cmd_descs/cmd_interactive_panel.yaml](librz/core/cmd_descs/cmd_interactive_panel.yaml)
- [librz/include/rz_cons.h](librz/include/rz_cons.h)
- [librz/util/str_trim.c](librz/util/str_trim.c)
- [test/db/cmd/cmd_interactive_modes](test/db/cmd/cmd_interactive_modes)
- [test/db/cmd/cmd_visual](test/db/cmd/cmd_visual)
- [test/db/cmd/feat_grep](test/db/cmd/feat_grep)
- [test/unit/test_cons.c](test/unit/test_cons.c)

</details>



The Rizin User Interface system provides various interactive modes for analyzing binaries, including console-based interfaces, visual modes, and graph visualization. This page documents the core UI components and how they work together. For information about specific commands available in the visual modes, see [Console Interface](#5.1) and [Graph Visualization](#5.2).

## Console Architecture

The Rizin console system provides a foundation for all text-based interactions. It handles terminal management, input/output operations, color rendering, and manages visual modes.

```mermaid
flowchart TD
    subgraph "Console System"
        RzCons["RzCons Singleton"]
        RzConsContext["RzConsContext"]
        RzConsCanvas["RzConsCanvas"]
        RzConsGrep["RzConsGrep"]
        RzConsBuffer["Console Buffer"]
        
        RzCons --> RzConsContext
        RzCons --> RzConsCanvas
        RzConsContext --> RzConsGrep
        RzConsContext --> RzConsBuffer
    end
    
    subgraph "Line Editing"
        RzLine["RzLine"]
        RzLineBuffer["RzLineBuffer"]
        RzLineCompletion["Tab Completion"]
        RzLineHistory["Command History"]
        RzLineNSCompletion["Namespace Completion"]
        
        RzLine --> RzLineBuffer
        RzLine --> RzLineCompletion
        RzLine --> RzLineHistory
        RzLine --> RzLineNSCompletion
    end
    
    subgraph "Input/Output"
        InputHandling["Input Handling"]
        OutputFormat["Output Formatting"]
        ColorSystem["Color System"]
        Grep["Grep/Filter"]
        
        InputHandling --> RzCons
        RzCons --> OutputFormat
        OutputFormat --> ColorSystem
        OutputFormat --> Grep
    end
    
    RzCons --> RzLine
```

Sources: [librz/cons/cons.c:583-662](). [librz/cons/rz_cons.h:518-593]().

## Console Subsystem

The console subsystem is implemented through a singleton pattern with the `RzCons` structure, accessible via `rz_cons_singleton()`. It manages terminal state, handles input and output, provides color support, and enables screen control.

### Core Components

```mermaid
classDiagram
    class RzCons {
        +context: RzConsContext*
        +input: RzConsInputContext*
        +lines: int
        +rows: int
        +columns: int
        +break_lines: bool
        +mouse: int
        +vtmode: RzVirtTermMode
        +line: RzLine*
        +enable_highlight: bool
        +echo: bool
        +newline: bool
        +flush: bool
        +use_utf8: bool
        +grep_color: bool
    }
    
    class RzConsContext {
        +grep: RzConsGrep
        +buffer: char*
        +buffer_len: size_t
        +buffer_sz: size_t
        +color_mode: int
        +cpal: RzConsPalette
        +pal: RzConsPrintablePalette
        +breaked: bool
        +cmd_depth: int
        +is_interactive: bool
    }
    
    class RzConsCanvas {
        +w: int
        +h: int
        +x: int
        +y: int
        +b: char**
        +attrs: HtUP*
        +color: int
        +linemode: int
    }
    
    RzCons --> "1" RzConsContext : contains
    RzCons --> "1" RzLine : contains
    RzCons ..> RzConsCanvas : creates
```

Sources: [librz/cons/cons.c:19-23](). [librz/include/rz_cons.h:470-592]().

### Terminal I/O

The console system abstracts terminal input/output operations, providing:

1. Output functions:
   - `rz_cons_print()` - Print text
   - `rz_cons_printf()` - Formatted print
   - `rz_cons_flush()` - Flush output buffer

2. Input functions:
   - `rz_cons_readchar()` - Read a single character
   - `rz_cons_any_key()` - Wait for any key press
   - `rz_cons_arrow_to_hjkl()` - Convert arrow keys to vi-like movement keys

3. Screen control:
   - `rz_cons_clear()` - Clear screen
   - `rz_cons_gotoxy()` - Move cursor to position
   - `rz_cons_show_cursor()` - Toggle cursor visibility

Sources: [librz/cons/cons.c:150-181](). [librz/cons/input.c:14-314]().

## Line Editing

The line editing functionality is provided by "dietline", a lightweight alternative to GNU readline. It handles command input, history navigation, command completion, and keyboard shortcuts.

```mermaid
flowchart LR
    subgraph "RzLine System"
        RzLine["RzLine"]
        RzLineBuffer["Buffer"]
        History["History Management"]
        Completion["Tab Completion"]
        UndoRedo["Undo/Redo"]
        Clipboard["Clipboard"]
        KeyHandler["Key Handler"]
        
        RzLine --> RzLineBuffer
        RzLine --> History
        RzLine --> Completion
        RzLine --> UndoRedo
        RzLine --> Clipboard
        RzLine --> KeyHandler
    end
    
    subgraph "Key Functions"
        MoveCursor["Cursor Movement"]
        EditCommands["Edit Commands"]
        HistoryNav["History Navigation"]
        CompletionTrigger["Completion Trigger"]
        
        KeyHandler --> MoveCursor
        KeyHandler --> EditCommands
        KeyHandler --> HistoryNav
        KeyHandler --> CompletionTrigger
    end
    
    CompletionTrigger --> Completion
    HistoryNav --> History
```

Sources: [librz/cons/dietline.c:31-116](). [librz/cons/line.c:22-54]().

### Command History

The line editing system maintains command history, allowing users to navigate previous commands with up/down keys. History can be saved to and loaded from files.

Key functions:
- `rz_line_hist_add()` - Add a command to history
- `rz_line_hist_up()` - Navigate to previous command
- `rz_line_hist_down()` - Navigate to next command
- `rz_line_hist_save()` - Save history to file
- `rz_line_hist_load()` - Load history from file

Sources: [librz/cons/dietline.c:584-712]().

### Tab Completion

Tab completion helps users by suggesting command completions. It supports:

1. Command completion
2. File path completion
3. Flag name completion
4. Custom completions for specific contexts

The completion system uses two approaches:
- Classic completion (`RzLineCompletion`)
- Namespace-aware completion (`RzLineNSCompletion`)

Sources: [librz/cons/dietline.c:714-276](). [librz/cons/line.c:77-116]().

## Visual Modes

Rizin offers multiple visual modes for interaction:

1. Standard Visual Mode (`V`) - Scrollable disassembly view with multiple visualization options
2. Panel Mode (`v`) - Split screen with multiple views
3. Graph Mode (`VV`) - Function graphs visualization

```mermaid
flowchart TD
    subgraph "Visual Modes"
        V["Standard Visual (V)"]
        v["Panel Mode (v)"]
        VV["Graph Mode (VV)"]
    end
    
    subgraph "Visual Mode Features"
        Disasm["Disassembly View"]
        Hex["Hex View"]
        Debug["Debug View"]
        Graph["Graph View"]
        Config["Configuration Editor"]
    end
    
    V --> Disasm
    V --> Hex
    V --> Debug
    V --> Config
    
    v --> MultiPanel["Multiple Panels"]
    MultiPanel --> Disasm
    MultiPanel --> Hex
    MultiPanel --> Debug
    MultiPanel --> Graph
    
    VV --> FunctionGraph["Function Graph"]
    
    subgraph "Input Handling"
        KeyNavigation["Keyboard Navigation"]
        MouseHandling["Mouse Events"]
        Commands["Command Execution"]
    end
    
    V --> KeyNavigation
    v --> KeyNavigation
    VV --> KeyNavigation
    V --> MouseHandling
    v --> MouseHandling
    VV --> MouseHandling
    V --> Commands
    v --> Commands
    VV --> Commands
```

Sources: [librz/core/cmd/cmd_interactive.c:12-56](). [librz/core/cmd_descs/cmd_interactive.yaml:1-56]().

### Visual Commands

The visual modes support various commands for navigation and interaction. These commands are registered through the command system but handled differently in visual mode.

Common key bindings:
- `hjkl` - Move around (vi-like navigation)
- `p/P` - Cycle through different print modes
- `V` - Function graph view
- `!` - Enter panel mode
- `q` - Quit visual mode

Sources: [librz/core/cmd_descs/cmd_interactive.yaml:3-77](). [test/db/cmd/cmd_visual:1-77]().

## Graph Visualization

The graph visualization system renders function graphs using ASCII/Unicode characters in the terminal.

```mermaid
flowchart TD
    subgraph "Graph System Components"
        RzAGraph["RzAGraph"]
        RzANode["RzANode"]
        RzGraphNode["RzGraphNode"]
        RzConsCanvas["RzConsCanvas"]
        Layouts["Layout Algorithms"]
    end
    
    RzAGraph --> RzANode
    RzANode --> RzGraphNode
    RzAGraph --> RzConsCanvas
    RzAGraph --> Layouts
    
    subgraph "Layout Process"
        RemoveCycles["Remove Cycles"]
        AssignLayers["Assign Layers"]
        MinimizeCrossings["Minimize Crossings"]
        PlaceDummies["Place Dummy Nodes"]
        PlaceNodes["Place Nodes"]
    end
    
    Layouts --> RemoveCycles
    RemoveCycles --> AssignLayers
    AssignLayers --> MinimizeCrossings
    MinimizeCrossings --> PlaceDummies
    PlaceDummies --> PlaceNodes
    
    subgraph "Rendering"
        DrawNodes["Draw Nodes"]
        DrawEdges["Draw Edges"]
        DrawLabels["Draw Labels"]
    end
    
    RzConsCanvas --> DrawNodes
    RzConsCanvas --> DrawEdges
    RzConsCanvas --> DrawLabels
```

Sources: [librz/core/agraph.c:60-129](). [librz/core/agraph.c:637-810]().

### Canvas System

The canvas system provides a virtual drawing surface for graph visualization:

```mermaid
classDiagram
    class RzConsCanvas {
        +w: int
        +h: int
        +x: int
        +y: int
        +b: char**
        +attrs: HtUP*
        +color: int
        +linemode: int
    }
    
    class RzCanvasLineStyle {
        +color: int
        +symbol: int
        +dot_style: int
    }
    
    RzConsCanvas --> RzCanvasLineStyle : uses
    
    class CanvasMethods {
        +rz_cons_canvas_new()
        +rz_cons_canvas_free()
        +rz_cons_canvas_write()
        +rz_cons_canvas_line()
        +rz_cons_canvas_box()
        +rz_cons_canvas_gotoxy()
        +rz_cons_canvas_fill()
    }
    
    CanvasMethods --> RzConsCanvas : operates_on
```

Key functions for canvas manipulation:
- `rz_cons_canvas_new()` - Create a new canvas
- `rz_cons_canvas_write()` - Write text to canvas
- `rz_cons_canvas_line()` - Draw a line on canvas
- `rz_cons_canvas_box()` - Draw a box on canvas

Sources: [librz/include/rz_cons.h:354-369](). [librz/core/agraph.c:103-106]().

## Input Handling

Rizin's input handling system processes keyboard and mouse input, supports escape sequences, and translates control keys.

### Keyboard Input

The keyboard input system handles:
1. Regular character input
2. Function keys and special keys
3. Escape sequences
4. Control key combinations

Key functions:
- `rz_cons_readchar()` - Read a single character
- `rz_cons_arrow_to_hjkl()` - Translate arrow keys to vi-like keys
- `rz_cons_controlz()` - Handle Ctrl+Z

Sources: [librz/cons/input.c:14-314]().

### Mouse Support

Rizin supports mouse input for clicking, scrolling, and selection:

```mermaid
flowchart TD
    subgraph "Mouse Events"
        MouseClick["Click Events"]
        MouseScroll["Scroll Events"]
        MouseDrag["Drag Events"]
    end
    
    subgraph "Mouse Processing"
        ParseEvent["Parse Event"]
        SetClick["Set Click Position"]
        TriggerAction["Trigger Action"]
    end
    
    MouseEvents["Mouse Input"] --> ParseEvent
    ParseEvent --> MouseClick
    ParseEvent --> MouseScroll
    ParseEvent --> MouseDrag
    
    MouseClick --> SetClick
    MouseScroll --> SetClick
    MouseDrag --> SetClick
    
    SetClick --> TriggerAction
```

The mouse system supports:
- Left/right clicks
- Wheel scrolling
- Click and drag
- Position tracking

Sources: [librz/cons/input.c:30-71](). [librz/include/rz_cons.h:505-516]().

## Output Processing

Rizin provides powerful output processing features including filtering (grep-like functionality), formatting, and coloring.

### Grep-like Filtering

The grep system allows filtering command output using syntax similar to Unix grep:

```mermaid
flowchart TD
    subgraph "Grep Features"
        BasicGrep["Pattern Matching"]
        LineSelect["Line Selection"]
        ColumnSelect["Column Selection"]
        Count["Count Matches"]
        Negate["Negate Matches"]
        Sort["Sort Output"]
    end
    
    CommandOutput["Command Output"] --> ParseGrepExpr["Parse Grep Expression"]
    ParseGrepExpr --> FilterOutput["Filter Output"]
    FilterOutput --> DisplayResult["Display Result"]
    
    ParseGrepExpr --> BasicGrep
    ParseGrepExpr --> LineSelect
    ParseGrepExpr --> ColumnSelect
    ParseGrepExpr --> Count
    ParseGrepExpr --> Negate
    ParseGrepExpr --> Sort
```

Grep syntax examples:
- `~pattern` - Show lines matching pattern
- `~!pattern` - Show lines not matching pattern
- `~[n]` - Show nth column
- `~:n` - Show only line n
- `~..` - Less-like pager
- `~?` - Count matching lines

Sources: [librz/cons/grep.c:71-349](). [test/db/cmd/feat_grep:1-50]().

### Color System

Rizin provides color support for syntax highlighting and UI elements:

```mermaid
classDiagram
    class RzColor {
        +attr: ut8
        +r: ut8
        +g: ut8
        +b: ut8
        +r2: ut8
        +g2: ut8
        +b2: ut8
        +id16: st8
    }
    
    class RzConsPalette {
        +comment: RzColor
        +userdefined: RzColor
        +reg: RzColor
        +num: RzColor
        +call: RzColor
        +jump: RzColor
        +offset: RzColor
        +graph_box: RzColor
        +graph_true: RzColor
        +graph_false: RzColor
        +...many more colors
    }
    
    class ColorModes {
        +COLOR_MODE_DISABLED
        +COLOR_MODE_16
        +COLOR_MODE_256
        +COLOR_MODE_16M
    }
    
    RzConsPalette --> "many" RzColor : contains
    RzConsContext --> "1" RzConsPalette : contains
    RzConsContext --> "1" ColorModes : uses
```

The color system supports:
- 16-color mode
- 256-color mode
- True color (16M colors)
- Background colors
- Bold, italic, underline attributes

Sources: [librz/include/rz_cons.h:182-269](). [librz/cons/cons.c:183-215]().

## Configuration Options

Rizin's UI can be customized through various configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `scr.color` | Enable/disable colors | true |
| `scr.interactive` | Interactive mode | true |
| `scr.prompt` | Show prompt | true |
| `scr.utf8` | Use UTF-8 characters | true |
| `scr.utf8.curvy` | Use curved corners | false |
| `scr.wheel` | Mouse wheel support | true |
| `scr.pager` | External pager program | "" |
| `scr.rows` | Terminal rows | auto |
| `scr.columns` | Terminal columns | auto |
| `scr.html` | HTML output | false |

Sources: [librz/cons/cons.c:593-662](). [test/unit/test_cons.c:6-122]().

## Visual Mode Navigation

Both standard visual mode and panel mode share common navigation controls:

| Key | Function |
|-----|----------|
| `hjkl` | Move left, down, up, right |
| `HJKL` | Move faster or select in cursor mode |
| `0` | Go to beginning of current function |
| `g` | Go to specified address |
| `G` | Go to end of file |
| `p/P` | Rotate through print modes |
| `/` | Search |
| `n/N` | Go to next/previous search hit |
| `Tab` | Follow jump/call |
| `q` | Quit visual mode |

Sources: [test/db/cmd/cmd_visual:37-77](). [librz/core/cmd_descs/cmd_interactive.yaml:19-56]().

## Integration with Core

The UI subsystem integrates with the core functionality of Rizin:

```mermaid
flowchart TB
    subgraph "UI Components"
        Console["Console (RzCons)"]
        Line["Line Editing (RzLine)"]
        Canvas["Canvas (RzConsCanvas)"]
        Visual["Visual Modes"]
    end
    
    subgraph "Core Components"
        Core["Core (RzCore)"]
        Command["Command System"]
        Analysis["Analysis"]
        IO["IO System"]
    end
    
    Console --> Core
    Line --> Command
    Visual --> Analysis
    Canvas --> Analysis
    Core --> Console
    Command --> Console
    Analysis --> Visual
```

The core passes visual commands to the UI subsystem, which interacts with the current analysis data and renders it appropriately.

Sources: [librz/core/cmd/cmd_interactive.c:12-24](). [librz/core/cmd/cmd_interactive_panel.c:12-28]().

---

# Page: Console Interface

# Console Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/cons/canvas_line.c](librz/cons/canvas_line.c)
- [librz/cons/cons.c](librz/cons/cons.c)
- [librz/cons/cutf8.c](librz/cons/cutf8.c)
- [librz/cons/dietline.c](librz/cons/dietline.c)
- [librz/cons/grep.c](librz/cons/grep.c)
- [librz/cons/hud.c](librz/cons/hud.c)
- [librz/cons/input.c](librz/cons/input.c)
- [librz/cons/line.c](librz/cons/line.c)
- [librz/core/cmd/cmd_magic.c](librz/core/cmd/cmd_magic.c)
- [librz/include/rz_cons.h](librz/include/rz_cons.h)
- [librz/util/str_trim.c](librz/util/str_trim.c)
- [test/db/cmd/cmd_interactive_modes](test/db/cmd/cmd_interactive_modes)
- [test/db/cmd/feat_grep](test/db/cmd/feat_grep)
- [test/unit/test_cons.c](test/unit/test_cons.c)

</details>



The Console Interface in Rizin provides a powerful text-based user interaction layer for the reverse engineering framework. It manages input/output operations, command handling, terminal capabilities, text formatting, and visual interactions, serving as the primary interface between users and Rizin's core functionality.

This page covers the architecture and features of the console subsystem, including its input/output handling, text formatting, ANSI color support, autocompletion, and special interactive modes. For information about the Graph Visualization interface, see [Graph Visualization](#5.2).

## Architecture Overview

The console subsystem is designed with several key components that work together to provide a comprehensive terminal interface.

```mermaid
graph TD
    subgraph "User Interaction"
        User["User Input"] --> Terminal["Terminal"]
        Terminal --> ConsoleOutput["Console Output"]
    end

    subgraph "Console Subsystem"
        RzCons["RzCons\nMain Console Singleton"] --> RzConsContext["RzConsContext\nConsole State"]
        RzCons --> InputHandling["Input Handling"]
        RzCons --> OutputFormatting["Output Formatting"]
        RzCons --> ColorSupport["Color Support"]
        RzCons --> VisualMode["Visual Support"]
        
        InputHandling --> RzLine["RzLine\nLine Editing"]
        InputHandling --> History["Command History"]
        InputHandling --> Completion["Autocompletion"]
        
        OutputFormatting --> Grep["Grep Functionality"]
        OutputFormatting --> Paging["Paging/Less"]
        OutputFormatting --> Canvas["RzConsCanvas\nCanvas Drawing"]
    end

    subgraph "Core Functionality"
        CoreCommands["Command Processing"] --> RzCons
        RzCons --> CoreSystem["Core System"]
    end
```

Sources: [librz/include/rz_cons.h:518-593](), [librz/cons/cons.c:20-23](), [librz/cons/cons.c:300-303]()

The console subsystem is built around a singleton instance (`RzCons`) that manages all console operations and maintains the current state through multiple context objects.

### Data Structures

#### RzCons Structure

The main console structure (`RzCons`) contains the state and configuration of the console interface:

```mermaid
classDiagram
    class RzCons {
        RzConsContext *context
        RzConsInputContext *input
        bool is_html
        int lines
        int rows
        int columns
        int echo
        FILE *fdin
        int fdout
        bool break_lines
        RzConsEvent event_resize
        RzConsBreakCallback cb_break
        RzConsClickCallback cb_click
        bool mouse
        struct rz_line_t *line
        int refcnt
        char *pager
        ut64 timeout
    }

    class RzConsContext {
        RzConsGrep grep
        RzStack *cons_stack
        char *buffer
        size_t buffer_len
        size_t buffer_sz
        bool breaked
        int color_mode
        RzConsPalette cpal
        RzConsPrintablePalette pal
    }

    class RzLine {
        RzLineBuffer buffer
        char *prompt
        RzLineHistory history
        RzLineNSCompletion ns_completion
        RzLineCompletion completion
        RzVector *undo_vec
    }

    RzCons --> RzConsContext : context
    RzCons --> RzLine : line
```

Sources: [librz/include/rz_cons.h:518-593](), [librz/include/rz_cons.h:469-501](), [librz/cons/line.c:22-41]()

## Input Handling

The console subsystem manages input through several mechanisms:

1. Character-level input using `rz_cons_readchar()`
2. Line editing through the `RzLine` system
3. Key bindings and special key handling
4. Command history management

### Input Reading Pipeline

```mermaid
flowchart TD
    A["User Input"] --> B["Terminal/Console"]
    B --> C["rz_cons_readchar()"]
    C --> D{"Special Key?"}
    D -->|Yes| E["Process Special Key"]
    D -->|No| F["Add to Input Buffer"]
    
    E --> G["Arrow Key\nHandling"]
    E --> H["Function Key\nHandling"]
    E --> I["Mouse Event\nHandling"]
    
    F --> J["Line Buffer"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Command Processing"]
    J --> L["Line Editing"]
    
    L --> M["History Navigation"]
    L --> N["Autocompletion"]
    L --> O["Cursor Movement"]
    L --> P["Cut/Paste Operations"]
```

Sources: [librz/cons/input.c:611-656](), [librz/cons/dietline.c:407-420]()

### Line Editing

The line editing functionality is provided through the "dietline" subsystem - a lightweight implementation similar to GNU readline. It offers:

- Command history navigation (up/down arrows)
- Cursor movement (left/right arrows)
- Text insertion/deletion
- Cut/paste operations
- Undo/redo support
- Word-based movement and editing

Sources: [librz/cons/dietline.c:407-420](), [librz/cons/line.c:22-41]()

### Key Binding and Special Keys

The console interprets special keys and converts them to internal representations:

| Key Combination | Internal Mapping | Function |
|-----------------|------------------|----------|
| Arrow Up        | 'k'              | Move up/previous history |
| Arrow Down      | 'j'              | Move down/next history |
| Arrow Left      | 'h'              | Move cursor left |
| Arrow Right     | 'l'              | Move cursor right |
| Ctrl+C          | Signal handling  | Break/interrupt |
| F1-F12          | 0xf1-0xfc        | Function keys |
| Ctrl+L          | Screen clear     | Clear screen |
| Tab             | Autocompletion   | Trigger autocompletion |

Sources: [librz/cons/input.c:73-314](), [librz/include/rz_cons.h:599-613]()

### Command History

The console maintains a history of commands that can be navigated with arrow keys:

```mermaid
flowchart TD
    A["Command Input"] --> B["Execute Command"]
    B --> C["Add to History"]
    C --> D["Save to History File"]
    
    E["Up Arrow"] --> F["Navigate to Previous Command"]
    G["Down Arrow"] --> H["Navigate to Next Command"]
    
    I["rz_line_hist_load()"] --> J["Load History from File"]
    K["rz_line_hist_save()"] --> L["Save History to File"]
```

Sources: [librz/cons/dietline.c:395-406](), [librz/cons/dietline.c:487-553](), [librz/cons/dietline.c:652-706]()

## Output Formatting

The console provides rich text formatting capabilities:

### ANSI Color Support

Rizin supports various levels of color output:

1. No colors (COLOR_MODE_DISABLED)
2. 16-color mode (COLOR_MODE_16)
3. 256-color mode (COLOR_MODE_256)
4. 16M-color mode (COLOR_MODE_16M)

The color system is based on ANSI escape sequences and includes:

- Foreground colors
- Background colors
- Text attributes (bold, underline, italic)
- Color palettes for syntax highlighting

Sources: [librz/include/rz_cons.h:445-450](), [librz/include/rz_cons.h:626-676]()

### UTF-8 Support

The console provides UTF-8 support for displaying international characters and special symbols:

- UTF-8 detection based on environment variables
- Box-drawing characters for visual displays
- Support for emoji and other Unicode symbols

Sources: [librz/cons/cutf8.c:192-244](), [librz/include/rz_cons.h:405-436]()

### Output Buffer Management

```mermaid
flowchart TD
    A["rz_cons_printf()"] --> B["Format String"]
    B --> C["Add to Buffer"]
    C --> D{"Buffer Full?"}
    D -->|Yes| E["Resize Buffer"]
    E --> F["Continue Adding"]
    D -->|No| F
    
    G["rz_cons_flush()"] --> H["Process Buffer"]
    H --> I["Apply Grep"]
    I --> J["Apply Filters"]
    J --> K["Output to Terminal"]
    
    L["rz_cons_filter()"] --> M["Apply HTML Filter"]
    L --> N["Apply Grep Filter"]
```

Sources: [librz/cons/cons.c:957-958](), [librz/cons/cons.c:691-724](), [librz/cons/cons.c:849-870]()

## Grep and Filtering

The console provides powerful grep-like functionality for filtering command output:

### Grep Syntax

The grep functionality is activated with the `~` character in commands and supports various modifiers:

| Syntax | Description |
|--------|-------------|
| `~string` | Basic grep, show lines containing "string" |
| `~!string` | Negative grep, show lines not containing "string" |
| `~[n]` | Show only column n |
| `~[n-m]` | Show columns n through m |
| `~:n` | Show only line n |
| `~:n..m` | Show lines n through m |
| `~..` | Internal less pager |
| `~...` | Internal HUD mode |
| `~{}` | JSON indentation |
| `~?` | Count matching lines |

Sources: [librz/cons/grep.c:23-63](), [librz/cons/grep.c:71-349]()

### Grep Processing Pipeline

```mermaid
flowchart TD
    A["Command Output"] --> B["Parse Grep Expression"]
    B --> C{"Has Grep?"}
    C -->|Yes| D["Apply Grep Filters"]
    C -->|No| G
    
    D --> E{"Multiple Greps?"}
    E -->|Yes| F["Apply Multiple Filters"]
    E -->|No| G["Final Output"]
    
    F --> G
    
    H["Column Selection"] --> D
    I["Line Selection"] --> D
    J["Invert Match"] --> D
    K["Count Only"] --> D
```

Sources: [librz/cons/grep.c:481-582](), [librz/cons/grep.c:65-67]()

## Interactive Features

### Autocompletion

The console provides intelligent autocompletion for commands:

```mermaid
flowchart TD
    A["User Input"] --> B["Tab Key Press"]
    B --> C["Line Completion System"]
    C --> D{"Multiple Matches?"}
    D -->|Yes| E["Show Selection Widget"]
    D -->|No| F["Insert Completion"]
    
    E --> G["User Selection"]
    G --> F
    
    H["Command Database"] --> C
    I["File System"] --> C
    J["Context-Specific Items"] --> C
```

Sources: [librz/cons/dietline.c:851-877](), [librz/cons/line.c:131-184]()

### Selection Widget

The selection widget provides an interactive way to select from multiple options:

```mermaid
flowchart TD
    A["Multiple Completion Options"] --> B["Create Selection Widget"]
    B --> C["Draw Options"]
    C --> D["Handle Navigation"]
    D --> E{"Option Selected?"}
    E -->|Yes| F["Insert Selected Option"]
    E -->|No| D
    
    G["Arrow Up/Down"] --> D
    H["Enter Key"] --> E
```

Sources: [librz/cons/dietline.c:714-830]()

### HUD Mode

The Heads-Up Display (HUD) mode provides an interactive way to filter and select from a list of options:

```mermaid
flowchart TD
    A["Command Output"] --> B["Split into Lines"]
    B --> C["Create HUD"]
    C --> D["Display Filtered Lines"]
    D --> E["User Input"]
    E --> F{"Filter Input?"}
    F -->|Yes| G["Update Filter"]
    G --> D
    F -->|No| H{"Navigation?"}
    H -->|Yes| I["Move Selection"]
    I --> D
    H -->|No| J{"Selection?"}
    J -->|Yes| K["Return Selected Item"]
    J -->|No| E
```

Sources: [librz/cons/hud.c:22-57](), [librz/cons/hud.c:112-312]()

## Platform-Specific Behaviors

The console adapts its behavior based on the operating system:

### Windows vs. Unix Differences

| Feature | Windows Implementation | Unix Implementation |
|---------|------------------------|---------------------|
| Terminal input | Uses Windows Console API | Uses POSIX termios |
| Color support | ConHost/Windows Terminal | ANSI escape sequences |
| Control handling | SetConsoleCtrlHandler | Signal handling |
| UTF-8 support | Code page 65001 | Native locale |
| Virtual Terminal | Optional (based on Windows version) | Always enabled |

Sources: [librz/cons/input.c:381-550](), [librz/cons/cons.c:593-662](), [librz/include/rz_cons.h:452-456]()

## Console Buffering and State Management

The console maintains its state using a stack-based system for context switching:

```mermaid
flowchart TD
    A["rz_cons_push()"] --> B["Save Current Context"]
    B --> C["Create New Context"]
    
    D["rz_cons_pop()"] --> E["Restore Previous Context"]
    
    F["Context Stack"] --> B
    E --> F
    
    G["rz_cons_context_load()"] --> H["Switch Active Context"]
    H --> I["Change Console Behavior"]
```

This buffering system allows for:
- Capturing command output
- Redirecting output
- Temporarily changing console settings
- Supporting multiple simultaneous operations

Sources: [librz/cons/cons.c:873-899](), [librz/cons/cons.c:901-928]()

## Signal Handling and Break Management

The console provides mechanisms to handle interrupts (like Ctrl+C):

```mermaid
flowchart TD
    A["User Input (Ctrl+C)"] --> B["Signal Handler"]
    B --> C["Set Breaked Flag"]
    
    D["rz_cons_is_breaked()"] --> E{"Check Break State"}
    E -->|Yes| F["Stop Current Operation"]
    E -->|No| G["Continue Operation"]
    
    H["rz_cons_break_push()"] --> I["Register Break Handler"]
    J["rz_cons_break_pop()"] --> K["Remove Break Handler"]
```

Sources: [librz/cons/cons.c:307-385](), [librz/cons/cons.c:147-149]()

## Summary

The Console Interface in Rizin provides a comprehensive layer for interacting with the reverse engineering framework through terminal-based user interfaces. It handles input/output operations, command processing, text formatting, and various interactive features while abstracting platform-specific behaviors.

Key features include:
- Rich text formatting with ANSI colors
- Line editing with history and autocompletion
- Powerful grep-like filtering
- Interactive modes (HUD, visual)
- Cross-platform compatibility

The modular design allows components to work together while maintaining separation of concerns, making the system extensible and maintainable.

---

# Page: Graph Visualization

# Graph Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/core/agraph.c](librz/core/agraph.c)
- [librz/core/cmd/cmd_interactive.c](librz/core/cmd/cmd_interactive.c)
- [librz/core/cmd/cmd_interactive_panel.c](librz/core/cmd/cmd_interactive_panel.c)
- [librz/core/cmd_descs/cmd_interactive.yaml](librz/core/cmd_descs/cmd_interactive.yaml)
- [librz/core/cmd_descs/cmd_interactive_panel.yaml](librz/core/cmd_descs/cmd_interactive_panel.yaml)
- [test/db/cmd/cmd_visual](test/db/cmd/cmd_visual)

</details>



This page documents Rizin's graph visualization system, which provides interactive graphical representations of code structures such as function control flow, call graphs, and data relationships. Graph visualization is a core feature for reverse engineering, making it easier to understand program logic and flow at a glance. For information about the console interface, see [Console Interface](#5.1).

## Overview

Rizin's graph visualization system allows users to generate, display, and interact with various types of graphs. The main component of this system is the ASCII art graph renderer, which displays graphs in the terminal using ASCII characters. This enables visualization without requiring a graphical interface, making it useful for remote connections and resource-constrained environments.

Key features of Rizin's graph visualization include:

- Interactive navigation of function control flow graphs
- Multiple layout algorithms for optimal graph rendering
- Various display modes (normal, mini, offset, comments)
- Customizable appearance and behavior
- Color-coded nodes and edges
- Keyboard and mouse-based interaction

Sources: [librz/core/agraph.c:5-11](), [librz/core/cmd_descs/cmd_interactive.yaml:49-52]()

## Graph Types

Rizin supports several types of graphs, each serving different analytical purposes:

| Graph Type | Command | Description |
|------------|---------|-------------|
| Function Flow Graph | `VV` or `V V` | Visualizes the control flow of the current function |
| Call Graph | `agc` | Shows function calls (caller-callee relationships) |
| Import/Export Graph | `agi` | Displays imports and exports relationships |
| References Graph | `agr` | Shows references to/from the current function |

The most commonly used is the Function Flow Graph, which is accessed through the `VV` command in the interactive mode.

Sources: [librz/core/cmd_interactive.c:42-44](), [librz/core/cmd_descs/cmd_interactive.yaml:49-52]()

## Architecture

The graph visualization system is built on several components that work together to generate and display graphs.

```mermaid
flowchart TD
    subgraph "User Interface"
        VisualMode["Visual Mode (V)"]
        GraphCmd["Graph Command (V V)"]
    end

    subgraph "Graph Engine"
        RzAGraph["RzAGraph\nMain Graph Structure"]
        RzANode["RzANode\nGraph Node"]
        AEdge["AEdge\nGraph Edge"]
        LayoutEngine["Layout Engine"]
        RenderEngine["Render Engine"]
    end

    subgraph "Core Components"
        RzCore["RzCore"]
        RzAnalysis["RzAnalysis"]
        RzCons["RzCons\nConsole"]
        RzCanvas["RzCanvas\nDrawing API"]
    end

    VisualMode --> GraphCmd
    GraphCmd --> RzAGraph
    
    RzAGraph --> RzANode
    RzAGraph --> AEdge
    RzAGraph --> LayoutEngine
    RzAGraph --> RenderEngine
    
    RenderEngine --> RzCanvas
    RzCanvas --> RzCons
    
    RzAGraph --> RzCore
    RzCore --> RzAnalysis
```

The main components are:

1. **RzAGraph**: The primary data structure that represents the graph and manages its nodes and edges
2. **RzANode**: Represents a node in the graph, containing data about the node's content, position, and appearance
3. **AEdge**: Represents a connection between nodes
4. **Layout Engine**: Implements algorithms to arrange nodes and edges in a visually coherent manner
5. **Render Engine**: Draws the graph on the console using ASCII art

Sources: [librz/core/agraph.c:55-80](), [librz/core/agraph.c:102-106]()

## Data Structures

### RzAGraph

The `RzAGraph` structure is the core of the graph visualization system. It contains:

- The underlying graph structure (`RzGraph`)
- Layout parameters and settings
- Display modes and options
- Navigation state
- References to the core and canvas

### RzANode

Each node in the graph is represented by an `RzANode` structure, which contains:

- Content (title, body)
- Position and dimensions
- Visual attributes
- Layer and position information for layout
- Flags (is_dummy, is_reversed, etc.)

```mermaid
classDiagram
    class RzAGraph {
        RzGraph* graph
        RzCanvas* can
        int layout
        int mode
        bool dummy
        bool show_node_titles
        bool show_node_body
        ...
    }
    
    class RzANode {
        char* title
        char* body
        int x, y
        int w, h
        int layer
        int pos_in_layer
        bool is_dummy
        bool is_reversed
        ...
    }
    
    class AEdge {
        RzANode* from
        RzANode* to
        RzList* x, y
        int is_reversed
    }
    
    RzAGraph --> "1" RzGraph: contains
    RzAGraph --> "0..*" RzANode: contains
    RzAGraph --> "0..*" AEdge: contains
    AEdge --> "1" RzANode: from
    AEdge --> "1" RzANode: to
```

Sources: [librz/core/agraph.c:55-101]()

## Graph Layout Algorithm

Rizin uses a modified version of the Sugiyama algorithm for hierarchical graph layout. This algorithm is particularly well-suited for visualizing control flow in programs. The layout process follows these main steps:

1. **Remove Cycles**: Identify and break cycles in the graph to create a directed acyclic graph (DAG)
2. **Assign Layers**: Organize nodes into horizontal layers
3. **Create Dummy Nodes**: Insert dummy nodes for edges that span multiple layers
4. **Minimize Crossings**: Reorder nodes within layers to reduce edge crossings
5. **Place Nodes**: Determine the final x-coordinates of nodes, balancing aesthetics and edge lengths

```mermaid
flowchart TD
    A["Input Graph"] --> B["Cycle Removal"]
    B --> C["Layer Assignment"]
    C --> D["Dummy Node Creation"]
    D --> E["Crossing Minimization"]
    E --> F["Node Placement"]
    F --> G["Final Layout"]
    
    subgraph "Key Functions"
        B_func["remove_cycles()"]
        C_func["assign_layers()"]
        D_func["create_dummy_nodes()"]
        E_func["minimize_crossings()"]
        F_func["place_dummies()"]
    end
    
    B -.-> B_func
    C -.-> C_func
    D -.-> D_func
    E -.-> E_func
    F -.-> F_func
```

### Cycle Removal

The layout algorithm first identifies and removes cycles in the graph, which is necessary to create a proper layered layout. This is done by identifying "back edges" and inverting their direction.

Sources: [librz/core/agraph.c:571-625]()

### Layer Assignment

Nodes are assigned to layers based on their topological sorting. This ensures that nodes are placed on appropriate levels, where a node's layer number is determined by the longest path from any root node.

Sources: [librz/core/agraph.c:637-673]()

### Dummy Node Creation

For edges that span multiple layers, dummy nodes are inserted to ensure proper routing of edges. This helps maintain the hierarchical structure while allowing for edges that connect nodes in non-adjacent layers.

Sources: [librz/core/agraph.c:683-725]()

### Crossing Minimization

To improve readability, the algorithm tries to minimize edge crossings. This is done through an iterative process of layer-by-layer sweeps, where nodes within each layer are reordered to reduce crossings.

Sources: [librz/core/agraph.c:526-570](), [librz/core/agraph.c:777-810]()

### Node Placement

The final step determines the x-coordinates of nodes, positioning them to balance edge lengths and overall aesthetics. This includes handling dummy nodes and ensuring proper spacing between nodes.

Sources: [librz/core/agraph.c:1220-1256]()

## Display Modes

Rizin's graph visualization supports several display modes to provide different views of the same graph:

| Mode | Description | Setting |
|------|-------------|---------|
| Normal | Standard display with full node content | Default |
| Offset | Shows memory offsets | `is_offset()` |
| Mini | Compact view for large graphs | `is_mini()` |
| Summary | Shows summarized node information | `is_summary()` |
| Comments | Emphasizes comments in nodes | `is_comments()` |

These modes can be cycled through during graph visualization using keyboard shortcuts.

Sources: [librz/core/agraph.c:107-121](), [librz/core/agraph.c:149-161]()

## Node Rendering

Nodes can be rendered in different ways depending on the display mode and context. The main rendering functions are:

- `normal_RzANode_print()`: Renders a node with full content
- `mini_RzANode_print()`: Renders a node in mini format

```mermaid
flowchart TD
    A["RzANode"] --> B{"is_mini?"}
    B -->|"Yes"| C["mini_RzANode_print()"]
    B -->|"No"| D["normal_RzANode_print()"]
    
    C --> E["Render compact node"]
    D --> F["Render full node"]
    
    F --> G{"Display mode?"}
    G -->|"Offset"| H["Show offsets"]
    G -->|"Summary"| I["Show summary"]
    G -->|"Comments"| J["Emphasize comments"]
    G -->|"Normal"| K["Show standard content"]
```

The appearance of nodes is affected by various settings, including node dimensions, border style, and content formatting.

Sources: [librz/core/agraph.c:262-318](), [librz/core/agraph.c:325-410]()

## User Interaction

Graph visualization in Rizin is interactive, allowing users to navigate and manipulate the graph.

### Keyboard Navigation

| Key | Action |
|-----|--------|
| Arrow keys | Move cursor or pan graph |
| Tab | Cycle through nodes |
| g | Jump to a node |
| . | Center view on cursor |
| + / - | Zoom in/out |
| m | Set mark |
| ' | Go to mark |
| Space | Toggle node selection |
| ? | Show help |

### Graph Commands

In addition to the visual graph mode (`VV`), various graph-related commands are available:

- `ag`: Generic graph command
- `agc`: Function callgraph
- `agf`: Basic blocks function graph
- `agr`: References graph

Sources: [librz/core/cmd_interactive.c:42-44](), [test/db/cmd/cmd_visual:23-77]()

## Implementing a Custom Graph

To implement a custom graph visualization in Rizin, you need to:

1. Create an `RzAGraph` structure
2. Add nodes with titles and bodies
3. Connect nodes with edges
4. Apply a layout algorithm
5. Render the graph

This process allows for custom visualizations of data structures, relationships, or analyses.

Sources: [librz/core/agraph.c:190-198]()

## Example: Function Flow Graph

When visualizing a function's control flow graph using the `VV` command, Rizin:

1. Analyzes the function to identify basic blocks
2. Creates a node for each basic block, containing its disassembly
3. Connects nodes based on jump and call relationships
4. Applies the layout algorithm to arrange the blocks
5. Renders the graph with ASCII art

The resulting visualization helps understand the function's logic and control flow at a glance.

```
Example ASCII art graph for a simple function:

          .--------------------------.
          | [0x00005ae0]             |
          | entry0();                |
          | xor ebp, ebp             |
          | mov r9, rdx              |
          | pop rsi                  |
          | mov rdx, rsp             |
          | and rsp, 0xfffffffffffffff0|
          `---------------------------'
                    v
          .--------------------------.
          | [0x00005af0]             |
          | push rax                 |
          | push rsp                 |
          | mov rcx, 0x100c66        |
          | lea r8, [rip + 0x10bef]  |
          | lea rdi, [rip + 0xffffe568]|
          `---------------------------'
                    v
          .--------------------------.
          | [0x00005b10]             |
          | call sym.imp.__libc_start_main|
          `---------------------------'
```

Sources: [test/db/cmd/cmd_visual:226-273]()

## Integration with Analysis

The graph visualization system integrates tightly with Rizin's analysis capabilities:

1. Function detection and analysis provides the structure for control flow graphs
2. Cross-references information is used for generating reference graphs
3. Symbol information enhances node content
4. Type information can be incorporated into node displays

This integration enables rich visual representations based on the results of Rizin's analysis.

Sources: [librz/core/agraph.c:200-201]()

## Limitations and Performance Considerations

While ASCII art graphs are versatile and work in any terminal, they have some limitations:

- Large graphs may become unwieldy and difficult to navigate
- Complex relationships can be harder to visualize clearly
- ASCII rendering has inherent resolution limitations

Performance optimizations in the layout algorithms help handle larger graphs, but for very complex functions, using the mini mode or splitting the analysis may be necessary.

Sources: [librz/core/agraph.c:1256-1377]()

## Conclusion

The graph visualization system in Rizin is a powerful tool for understanding program structure and flow. It combines advanced layout algorithms with interactive ASCII art rendering to provide accessible and informative visualizations for reverse engineering tasks. By mastering the graph visualization commands and navigation, users can significantly enhance their reverse engineering workflow.

---

# Page: Output Formatting

# Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/dbginfo.c](librz/bin/dbginfo.c)
- [librz/core/ccrypto.c](librz/core/ccrypto.c)
- [librz/core/chash.c](librz/core/chash.c)
- [librz/core/cmd/cmd_plugins.c](librz/core/cmd/cmd_plugins.c)
- [librz/core/cmd_descs/cmd_plugins.yaml](librz/core/cmd_descs/cmd_plugins.yaml)
- [librz/include/rz_util/rz_print.h](librz/include/rz_util/rz_print.h)
- [librz/include/rz_util/rz_table.h](librz/include/rz_util/rz_table.h)
- [librz/include/rz_vector.h](librz/include/rz_vector.h)
- [librz/main/rz-ax.c](librz/main/rz-ax.c)
- [librz/util/print.c](librz/util/print.c)
- [librz/util/table.c](librz/util/table.c)
- [librz/util/vector.c](librz/util/vector.c)
- [test/db/cmd/cmd_help](test/db/cmd/cmd_help)
- [test/db/cmd/cmd_px](test/db/cmd/cmd_px)
- [test/db/cmd/cmd_pxw](test/db/cmd/cmd_pxw)
- [test/db/cmd/feat_variables](test/db/cmd/feat_variables)
- [test/db/cmd/tables](test/db/cmd/tables)
- [test/db/formats/firmware](test/db/formats/firmware)
- [test/db/rzil/pic](test/db/rzil/pic)
- [test/db/tools/rz_ax](test/db/tools/rz_ax)
- [test/unit/test_bin_lines.c](test/unit/test_bin_lines.c)
- [test/unit/test_table.c](test/unit/test_table.c)
- [test/unit/test_vector.c](test/unit/test_vector.c)

</details>



This page documents Rizin's output formatting system, which is responsible for displaying data in various formats within the Rizin reverse engineering framework. The system controls how data is presented to users via the console, including hexdumps, tables, JSON, and other formats. For user interface specifics, see [Console Interface](#5.1).

## Overview

The output formatting system in Rizin provides flexible ways to display binary data, analysis results, and other information. It supports multiple output modes, color-coding, alignment options, and various data representation formats.

```mermaid
graph TD
    subgraph "Main Components"
        RzPrint["RzPrint<br>Core printing structure"]
        RzTable["RzTable<br>Table formatting"]
        RzVector["RzVector<br>Dynamic arrays"]
        RzCons["RzCons<br>Console abstraction"]
    end
    
    subgraph "Output Formats"
        Hex["Hexdump formats<br>(px, pxr, pxw, etc.)"]
        Table["Tabular output"]
        JSON["JSON output"]
        CSV["CSV output"]
        Raw["Raw output"]
    end
    
    subgraph "Formatting Options"
        Colors["Colorization"]
        Alignment["Text alignment"]
        Width["Screen width"]
        Flags["Format flags"]
    end
    
    RzPrint --> Hex
    RzPrint --> Raw
    RzTable --> Table
    RzTable --> JSON
    RzTable --> CSV
    RzCons --> Colors
    RzVector --> RzTable
    
    Flags --> RzPrint
    Alignment --> RzTable
    Width --> RzPrint
    Colors --> RzPrint
```

Sources: [librz/util/print.c:1-1087](), [librz/include/rz_util/rz_print.h:1-178]()

## The RzPrint Structure

The core of Rizin's output formatting system is the `RzPrint` structure, which encapsulates all formatting options and functions for displaying data. It provides methods for printing bytes, hexdumps, tables, and more.

```mermaid
classDiagram
    class RzPrint {
        +void *user
        +RzIOBind iob
        +bool pava
        +RzCoreBind coreb
        +const char *cfmt
        +char datefmt[32]
        +int datezone
        +int write()
        +PrintfCallback cb_printf
        +char* cb_color()
        +bool scr_prompt
        +int disasm()
        +int width
        +int limit
        +int bits
        +bool cur_enabled
        +int cur
        +int ocur
        +int cols
        +int flags
        +bool use_comments
        +bool pairs
        +bool resetbg
        +RzPrintZoom *zoom
        +init()
        +fini()
        +set_flags()
        +hexdump()
        +bytes()
        +raw()
    }
    
    class RzPrintFlags {
        RZ_PRINT_FLAGS_COLOR
        RZ_PRINT_FLAGS_CURSOR
        RZ_PRINT_FLAGS_HEADER
        RZ_PRINT_FLAGS_SPARSE
        RZ_PRINT_FLAGS_SEGOFF
        RZ_PRINT_FLAGS_OFFSET
        RZ_PRINT_FLAGS_REFS
        RZ_PRINT_FLAGS_DIFFOUT
        RZ_PRINT_FLAGS_ADDRDEC
        RZ_PRINT_FLAGS_COMMENT
        RZ_PRINT_FLAGS_COMPACT
        RZ_PRINT_FLAGS_NONHEX
        RZ_PRINT_FLAGS_SECSUB
        RZ_PRINT_FLAGS_HDROFF
        RZ_PRINT_FLAGS_STYLE
        RZ_PRINT_FLAGS_NONASCII
        RZ_PRINT_FLAGS_ALIGN
        RZ_PRINT_FLAGS_UNALLOC
    }
    
    RzPrint -- RzPrintFlags
```

Sources: [librz/include/rz_util/rz_print.h:107-178](), [librz/util/print.c:48-88]()

### Initialization and Setup

A new `RzPrint` instance can be created and configured with default settings:

```c
// Create a new RzPrint instance
RzPrint *p = rz_print_new();

// Set formatting options
p->flags |= RZ_PRINT_FLAGS_COLOR; // Enable colors
p->width = 78; // Set display width
p->cols = 16;  // Set number of columns for hexdump

// Free when done
rz_print_free(p);
```

Sources: [librz/util/print.c:48-103]()

## Hexdump Formats

Hexdumps display binary data in hexadecimal representation. Rizin offers several variants of hexdumps through the `px` command family.

```mermaid
graph TD
    subgraph "Hexdump Commands"
        px["px - Regular hexdump"]
        pxr["pxr - References hexdump"]
        pxi["pxi - Inverse hexdump"]
        pxw["pxw - Word hexdump"]
        pxq["pxq - Quad-word hexdump"]
        pxh["pxh - Half-word hexdump"]
        pxb["pxb - Byte hexdump"]
    end
    
    subgraph "Implementation"
        hexdump_str["rz_print_hexdump_str()"]
        rz_print_byte["rz_print_byte()"]
        rz_print_byte_color["rz_print_byte_color()"]
        rz_print_addr["rz_print_addr()"]
    end
    
    px --> hexdump_str
    pxr --> hexdump_str
    pxi --> hexdump_str
    pxw --> hexdump_str
    pxh --> hexdump_str
    pxq --> hexdump_str
    pxb --> hexdump_str
    
    hexdump_str --> rz_print_byte
    hexdump_str --> rz_print_byte_color
    hexdump_str --> rz_print_addr
```

Sources: [librz/util/print.c:532-1087](), [test/db/cmd/cmd_px:1-95]()

### Basic Hexdump

The `rz_print_hexdump_str` function is responsible for generating hexdump strings:

```
- offset -   0 1  2 3  4 5  6 7  8 9  A B  C D  E F  0123456789ABCDEF
0x00000000  9090 9090 9090 9090 9090                 ..........
```

Sources: [librz/util/print.c:543-1087](), [test/db/cmd/cmd_px:89-95]()

### Hexdump Flags

The output of hexdumps can be customized using various flags defined in `RZ_PRINT_FLAGS_*`:

| Flag | Description |
|------|-------------|
| RZ_PRINT_FLAGS_COLOR | Enable colored output |
| RZ_PRINT_FLAGS_HEADER | Show header with column indices |
| RZ_PRINT_FLAGS_OFFSET | Show offset address |
| RZ_PRINT_FLAGS_SPARSE | Skip lines of zeros |
| RZ_PRINT_FLAGS_SEGOFF | Show segment:offset addressing |
| RZ_PRINT_FLAGS_REFS | Show references (pxr) |
| RZ_PRINT_FLAGS_ALIGN | Align to flags |
| RZ_PRINT_FLAGS_UNALLOC | Show unallocated bytes differently |

Sources: [librz/include/rz_util/rz_print.h:15-34](), [librz/util/print.c:550-564]()

## Table Formatting

Rizin includes a powerful table formatting system that handles tabular data with features including alignment, sorting, and multiple output formats.

```mermaid
graph TB
    subgraph "RzTable System"
        RzTable["RzTable<br>Main table structure"]
        RzTableColumn["RzTableColumn<br>Column definition"]
        RzTableRow["RzTableRow<br>Row data"]
        RzPVector["RzPVector<br>Vector for rows"]
    end
    
    subgraph "Table Output Formats"
        fancy["Fancy ASCII tables"]
        simple["Simple text tables"]
        csv["CSV format"]
        json["JSON format"]
    end
    
    RzTable --> RzTableColumn
    RzTable --> RzTableRow
    RzTableRow --> RzPVector
    
    RzTable --> fancy
    RzTable --> simple
    RzTable --> csv
    RzTable --> json
    
    fancy --> rz_table_tofancystring
    simple --> rz_table_tosimplestring
    csv --> rz_table_tocsv
    json --> rz_table_tojson
```

Sources: [librz/util/table.c:1-931](), [librz/include/rz_util/rz_table.h:1-74]()

### Creating Tables

Tables are created using the `RzTable` structure and can be populated with columns and rows:

```c
// Create a new table
RzTable *t = rz_table_new();

// Add columns
rz_table_add_column(t, rz_table_type("string"), "Name", 0);
rz_table_add_column(t, rz_table_type("number"), "Address", 0);
rz_table_add_column(t, rz_table_type("string"), "Description", 0);

// Add rows
rz_table_add_row(t, "main", "0x00001000", "Entry point", NULL);
rz_table_add_row(t, "func_1", "0x00001040", "Helper function", NULL);

// Generate output
char *output = rz_table_tofancystring(t);
printf("%s", output);
free(output);

// Free table when done
rz_table_free(t);
```

Sources: [librz/util/table.c:107-157](), [librz/util/table.c:370-393]()

### Table Output Formats

Tables can be rendered in different formats:

1. **Fancy Format**: Bordered ASCII tables with unicode support
   ```
   .----------------------.
   | Name   | Address     |
   )-----------------------
   | main   | 0x00001000  |
   | func_1 | 0x00001040  |
   `----------------------'
   ```

2. **Simple Format**: Space-separated columns
   ```
   Name   Address    
   -----------------
   main   0x00001000
   func_1 0x00001040
   ```

3. **CSV Format**: Comma-separated values
   ```
   Name,Address
   main,0x00001000
   func_1,0x00001040
   ```

4. **JSON Format**: Structured JSON
   ```json
   [
     {"Name":"main","Address":4096},
     {"Name":"func_1","Address":4160}
   ]
   ```

Sources: [librz/util/table.c:453-709](), [test/db/cmd/tables:1-126]()

## JSON Output

Rizin supports JSON output for many commands, enabling integration with external tools and scripts.

```mermaid
graph TD
    subgraph "JSON Generation"
        cmd["Command Execution"]
        gather["Data Gathering"]
        format["JSON Formatting"]
        output["Output Generation"]
    end
    
    subgraph "JSON Output Types"
        tableJSON["Table JSON<br>rz_table_tojson()"]
        commandJSON["Command JSON"]
        arrayJSON["Array JSON"]
        objectJSON["Object JSON"]
    end
    
    cmd --> gather
    gather --> format
    format --> output
    
    tableJSON --> output
    commandJSON --> output
    arrayJSON --> output
    objectJSON --> output
```

Sources: [librz/util/table.c:670-710](), [test/db/cmd/tables:64-78]()

### JSON Table Example

Tables can be converted to JSON using the `rz_table_tojson` function:

```json
[
  {
    "addr": 6296136,
    "name": "reloc.__gmon_start"
  },
  {
    "addr": 6296168,
    "name": "reloc.std::ostream::operator___int"
  }
]
```

Sources: [test/db/cmd/tables:90-102]()

## Color Formatting

Rizin supports colored output to highlight different elements and make output more readable.

```mermaid
graph LR
    subgraph "Color System"
        RzCons["RzCons<br>Console control"]
        ColorPalette["Color Palette"]
        ANSI["ANSI Color Codes"]
    end
    
    subgraph "Color Applications"
        ByteColors["Byte coloring<br>rz_print_byte_color()"]
        SyntaxHighlight["Syntax highlighting"]
        DisassemblyColors["Disassembly coloring"]
        HexdumpColors["Hexdump coloring"]
    end
    
    RzCons --> ColorPalette
    ColorPalette --> ANSI
    
    ColorPalette --> ByteColors
    ColorPalette --> SyntaxHighlight
    ColorPalette --> DisassemblyColors
    ColorPalette --> HexdumpColors
```

Sources: [librz/util/print.c:250-267](), [librz/util/print.c:1224-1305]()

### Byte Coloring

The `rz_print_byte_color` function determines the appropriate color for a given byte value:

- `0x00` bytes: Green
- `0x7F` bytes: Yellow
- `0xFF` bytes: Red
- Printable ASCII: Magenta
- Other bytes: Default/white

Sources: [librz/util/print.c:250-267]()

## Cursor Support

Rizin's output formatting system supports cursor functionality, allowing users to highlight and select specific parts of the output.

```mermaid
graph TD
    subgraph "Cursor System"
        cur_enabled["Cursor enabled flag"]
        cur["Current cursor position"]
        ocur["Other cursor position"]
    end
    
    subgraph "Cursor Functions"
        rz_print_set_cursor["rz_print_set_cursor()"]
        rz_print_have_cursor["rz_print_have_cursor()"]
        rz_print_cursor_pointer["rz_print_cursor_pointer()"]
    end
    
    cur_enabled --> rz_print_have_cursor
    cur --> rz_print_have_cursor
    ocur --> rz_print_have_cursor
    
    rz_print_set_cursor --> cur_enabled
    rz_print_set_cursor --> cur
    rz_print_set_cursor --> ocur
```

Sources: [librz/util/print.c:110-153]()

## Custom Output Formatting

Rizin allows for customized output through callback functions and format flags.

```mermaid
graph LR
    subgraph "Custom Formatting"
        cb_printf["PrintfCallback cb_printf"]
        cb_color["cb_color function"]
        write["write function"]
    end
    
    subgraph "Output Destinations"
        stdout["Standard output"]
        file["File output"]
        buffer["Memory buffer"]
        custom["Custom destination"]
    end
    
    cb_printf --> stdout
    cb_printf --> file
    cb_printf --> buffer
    cb_printf --> custom
    
    write --> file
    write --> buffer
```

Sources: [librz/util/print.c:26-33](), [librz/include/rz_util/rz_print.h:116-120]()

### Output Callbacks

The `RzPrint` structure includes callback functions that can be customized:

- `cb_printf`: Function for printing formatted text
- `cb_color`: Function for handling colored output
- `write`: Function for writing raw data

Sources: [librz/include/rz_util/rz_print.h:115-120]()

## Integration with Other Systems

The output formatting system integrates with other parts of Rizin, such as the analysis engine, to provide rich, contextual output.

```mermaid
graph TD
    subgraph "Rizin Core Systems"
        RzCore["RzCore<br>Main rizin core"]
        RzAnalysis["RzAnalysis<br>Analysis engine"]
        RzBin["RzBin<br>Binary parsing"]
        RzIO["RzIO<br>I/O subsystem"]
    end
    
    subgraph "Output Systems"
        RzPrint["RzPrint<br>Output formatting"]
        RzCons["RzCons<br>Console interface"]
        RzTable["RzTable<br>Table formatting"]
    end
    
    RzCore --> RzPrint
    RzCore --> RzCons
    
    RzAnalysis --> RzPrint
    RzBin --> RzPrint
    RzIO --> RzPrint
    
    RzPrint --> RzTable
    RzPrint --> RzCons
```

Sources: [librz/include/rz_util/rz_print.h:107-178]()

## Examples

### Basic Hexdump

```
$ px 16
- offset -   0 1  2 3  4 5  6 7  8 9  A B  C D  E F  0123456789ABCDEF
0x00000000  9090 9090 9090 9090 9090 9090 9090 9090  ................
```

Sources: [test/db/cmd/cmd_px:89-95]()

### References Hexdump (pxr)

```
$ pxr4
0x0000000b 0x01010101  .... 16843009
0x0000000f 0x01010101  .... 16843009
```

Sources: [test/db/cmd/cmd_px:32-69]()

### Table with Column Types

```
$ flt:size/cols:size/sort:size/uniq
size 
-----
   0
   1
   2
   3
   4
   6
   8
   9
  13
  16
```

Sources: [test/db/cmd/tables:13-68](), [test/unit/test_table.c:82-115]()

## Conclusion

Rizin's output formatting system provides a flexible and powerful way to display data in various formats. Understanding and utilizing this system allows for more effective reverse engineering and analysis with the Rizin framework.

Sources: [librz/util/print.c](), [librz/include/rz_util/rz_print.h](), [librz/util/table.c](), [librz/include/rz_util/rz_table.h]()

---

# Page: File Format Support

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/bfile.c](librz/bin/bfile.c)
- [librz/bin/bin.c](librz/bin/bin.c)
- [librz/bin/bobj.c](librz/bin/bobj.c)
- [librz/bin/bobj_process.c](librz/bin/bobj_process.c)
- [librz/bin/format/elf/elf.c](librz/bin/format/elf/elf.c)
- [librz/bin/format/elf/elf.h](librz/bin/format/elf/elf.h)
- [librz/bin/format/elf/elf_dynamic.c](librz/bin/format/elf/elf_dynamic.c)
- [librz/bin/format/elf/elf_info.c](librz/bin/format/elf/elf_info.c)
- [librz/bin/format/elf/elf_misc.c](librz/bin/format/elf/elf_misc.c)
- [librz/bin/format/elf/elf_notes.c](librz/bin/format/elf/elf_notes.c)
- [librz/bin/format/elf/elf_relocs.c](librz/bin/format/elf/elf_relocs.c)
- [librz/bin/format/elf/elf_sections.c](librz/bin/format/elf/elf_sections.c)
- [librz/bin/format/elf/elf_segments.c](librz/bin/format/elf/elf_segments.c)
- [librz/bin/format/elf/elf_strtab.c](librz/bin/format/elf/elf_strtab.c)
- [librz/bin/format/elf/elf_symbols.c](librz/bin/format/elf/elf_symbols.c)
- [librz/bin/i/private.h](librz/bin/i/private.h)
- [librz/bin/meson.build](librz/bin/meson.build)
- [librz/bin/p/bin_elf.inc](librz/bin/p/bin_elf.inc)
- [librz/core/cbin.c](librz/core/cbin.c)
- [librz/core/cfile.c](librz/core/cfile.c)
- [librz/core/cmd/cmd_open.c](librz/core/cmd/cmd_open.c)
- [librz/core/cmd_descs/cmd_open.yaml](librz/core/cmd_descs/cmd_open.yaml)
- [librz/include/rz_bin.h](librz/include/rz_bin.h)
- [librz/main/rz-bin.c](librz/main/rz-bin.c)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/formats/elf/elf-relarm](test/db/formats/elf/elf-relarm)
- [test/db/formats/elf/elf-relro](test/db/formats/elf/elf-relro)
- [test/db/formats/elf/reloc](test/db/formats/elf/reloc)
- [test/db/tools/rz_bin](test/db/tools/rz_bin)

</details>



This page provides an overview of the file format support system in Rizin. It explains how Rizin loads, parses, and extracts information from various binary file formats through its plugin-based architecture. For information about memory mapping, see [Maps](#5).

## Overview of Binary Format Support

Rizin supports a wide range of binary file formats through its modular plugin architecture. The binary analysis subsystem (`RzBin`) manages the loading and parsing of binary files, with specialized plugins handling specific file formats.

```mermaid
graph TD
    RzBin["RzBin"] -->|"loads"| RzBinFile["RzBinFile"]
    RzBinFile -->|"parsed as"| RzBinObject["RzBinObject"]
    RzBin -->|"uses"| Plugins["Binary Format Plugins"]
    RzBin -->|"uses"| XtrPlugins["Extractor Plugins"]
    
    Plugins -->|"implements"| ELF["ELF Plugin"]
    Plugins -->|"implements"| PE["PE Plugin"]
    Plugins -->|"implements"| Mach0["Mach-O Plugin"]
    Plugins -->|"implements"| Others["Other Format Plugins"]
    
    XtrPlugins -->|"implements"| FatMach0["Fat Mach-O Extractor"]
    XtrPlugins -->|"implements"| Sep64["SEP64 Extractor"]
    
    RzBinObject -->|"contains"| Sections["Sections"]
    RzBinObject -->|"contains"| Symbols["Symbols"]
    RzBinObject -->|"contains"| Imports["Imports"]
    RzBinObject -->|"contains"| Relocs["Relocations"]
    RzBinObject -->|"contains"| Strings["Strings"]
```

Sources: [librz/bin/bin.c](), [librz/include/rz_bin.h](), [librz/bin/bobj.c]()

## Supported File Formats

Rizin supports a comprehensive list of binary file formats through dedicated plugins. Each format listed below has a specialized plugin that implements the `RzBinPlugin` interface.

### Executable and Binary Formats

| Category | Formats |
|----------|---------|
| Executable | ELF, PE, Mach-O, NE, LE, MZ, XBE, NRO, NSO |
| Object | COFF, OMF |
| Virtual Machines | Java Class, DEX, WASM, Luac |
| Gaming | NES, N64, GameBoy, GameBoy Advance, Nintendo DS, Nintendo 3DS |
| Special | BIOS, Bootimg, MDMP, QNX, Symbol files |
| Archive | FatMach0 (Universal Binary), Sep64 |

Sources: [librz/bin/meson.build:1-55]()

## Binary Format Plugin Architecture

Binary format plugins implement the `RzBinPlugin` interface, which defines methods for loading, checking, and extracting information from binary files.

```mermaid
classDiagram
    class RzBinPlugin {
        +char* name
        +char* desc
        +char* license
        +bool load_buffer(RzBinFile* bf, RzBinObject* obj, RzBuffer* buf, Sdb* sdb)
        +bool check_buffer(RzBuffer* buf)
        +ut64 baddr(RzBinFile* bf)
        +RzPVector* sections(RzBinFile* bf)
        +RzPVector* symbols(RzBinFile* bf)
        +RzPVector* imports(RzBinFile* bf)
        +RzPVector* relocs(RzBinFile* bf)
        +RzPVector* entries(RzBinFile* bf)
        +RzBinInfo* info(RzBinFile* bf)
    }

    class ELFPlugin {
        implements RzBinPlugin
    }

    class PEPlugin {
        implements RzBinPlugin
    }

    class Mach0Plugin {
        implements RzBinPlugin
    }
```

Sources: [librz/include/rz_bin.h:469-518]()

## Binary Loading Process

When a file is opened in Rizin, the binary loading process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant RzCore as "RzCore"
    participant RzBin as "RzBin"
    participant BinPlugins as "Binary Plugins"
    participant XtrPlugins as "Extractor Plugins"
    
    User->>RzCore: Open file
    RzCore->>RzBin: rz_bin_open()
    RzBin->>RzBin: Create RzBinFile
    RzBin->>XtrPlugins: Check for container format
    
    alt File is a container format
        XtrPlugins-->>RzBin: Extract contents
        RzBin->>BinPlugins: Process each extracted file
    else Direct binary format
        RzBin->>BinPlugins: Find matching plugin
        BinPlugins->>BinPlugins: check_buffer()
        BinPlugins->>BinPlugins: load_buffer()
        BinPlugins-->>RzBin: Create RzBinObject
    end
    
    RzBin->>RzBin: Parse sections, symbols, etc.
    RzBin-->>RzCore: Return loaded file info
    RzCore-->>User: Display file information
```

Sources: [librz/bin/bin.c:221-234](), [librz/bin/bin.c:258-303](), [librz/bin/bfile.c:11-61]()

## Address Spaces

Binary files often have multiple address spaces, which Rizin handles through address translation:

```mermaid
graph LR
    File["Binary File"] -->|"paddr (physical)"| FileOffset["File Offset"]
    FileOffset -->|"vaddr (virtual)"| VirtualAddress["Virtual Address"]
    VirtualAddress -->|"+ baddr (base)"| LoadedAddress["Loaded Memory Address"]
```

Key address types:
- **paddr**: Physical address (offset in the file)
- **vaddr**: Virtual address (address in the program's address space)
- **baddr**: Base address (where the program is loaded)

Sources: [librz/bin/bin.c:573-601](), [librz/core/cbin.c:54-62]()

## Binary Information Extraction

Rizin extracts various types of information from binary files:

### Sections and Segments

Sections represent distinct parts of a binary file, like code (.text), data (.data), etc. Segments define how these sections map into memory.

```c
typedef struct rz_bin_section_t {
    char *name;
    ut64 size;
    ut64 vsize;
    ut64 vaddr;
    ut64 paddr;
    ut32 perm;
    // ...
} RzBinSection;
```

Sources: [librz/include/rz_bin.h:592-614](), [librz/core/cbin.c:959-965]()

### Symbols and Imports

Symbols represent functions, variables, and other named entities in a binary. Imports are external symbols that the binary needs to resolve.

```c
typedef struct rz_bin_symbol_t {
    char *name;
    char *dname;  // Demangled name
    ut64 vaddr;
    ut64 paddr;
    ut32 size;
    bool is_imported;
    // ...
} RzBinSymbol;

typedef struct rz_bin_import_t {
    char *name;
    char *libname;
    const char *bind;
    const char *type;
    // ...
} RzBinImport;
```

Sources: [librz/include/rz_bin.h:650-681](), [librz/include/rz_bin.h:681-691]()

### Relocations

Relocations are references that need to be updated when the binary is loaded at a different address than its preferred load address.

```c
typedef struct rz_bin_reloc_t {
    RzBinRelocType type;
    RzBinSymbol *symbol;
    RzBinImport *import;
    ut64 vaddr;
    ut64 paddr;
    ut64 target_vaddr;
    // ...
} RzBinReloc;
```

Sources: [librz/include/rz_bin.h:693-715](), [librz/bin/bobj.c:53-67]()

## Case Study: ELF Format Support

The ELF (Executable and Linkable Format) support in Rizin demonstrates the comprehensive binary analysis capabilities. The ELF plugin handles:

- Header parsing (e_entry, e_phoff, e_shoff, etc.)
- Section table processing
- Symbol table analysis
- Dynamic linking information
- Relocation processing
- Architecture-specific features

The ELF plugin supports both 32-bit and 64-bit variants across multiple architectures.

```mermaid
graph TD
    ELF["ELF File"] --> Header["ELF Header"]
    ELF --> PHT["Program Header Table"]
    ELF --> SHT["Section Header Table"]
    ELF --> SymTab["Symbol Tables"]
    ELF --> RelTab["Relocation Tables"]
    ELF --> DynSec["Dynamic Section"]
    
    Header --> Info["File Information\n(Type, Arch, Entry Point)"]
    PHT --> Segments["Memory Segments\n(LOAD, DYNAMIC, etc.)"]
    SHT --> Sections["File Sections\n(.text, .data, .bss, etc.)"]
    SymTab --> Symbols["Functions and Variables"]
    RelTab --> Relocs["Address Relocations"]
    DynSec --> DynInfo["Dynamic Linking Info\n(NEEDED, SONAME, etc.)"]
```

Sources: [librz/bin/p/bin_elf.inc](), [librz/bin/format/elf/elf.c](), [librz/bin/format/elf/elf_info.c]()

## Working with Binary Files in Rizin

### Command-Line Interface

Rizin provides comprehensive commands for analyzing binary files:

- `i` - Display binary information
- `iI` - Display detailed binary information
- `iS` - List sections
- `is` - List symbols
- `ii` - List imports
- `iE` - List exports
- `ir` - List relocations

Example:

```
$ rizin /bin/ls
[0x00005850]> i
fd       3
file     /bin/ls
size     0x39558
humansz  230.3K
mode     r-x
format   elf64
iorw     false
block    0x100
type     EXEC (Executable file)
arch     x86
baddr    0x0
binsz    233816
bintype  elf
bits     64
```

Sources: [test/db/cmd/cmd_i](), [librz/main/rz-bin.c]()

### Programmatic Access

Rizin's API allows programmatic access to binary information:

```c
// Open a binary file
RzBinFile *bf = rz_bin_open(bin, file, &opt);

// Get information
RzBinInfo *info = rz_bin_get_info(bin);

// Get sections
const RzPVector *sections = rz_bin_object_get_sections(bin->cur->o);

// Get symbols
const RzPVector *symbols = rz_bin_object_get_symbols(bin->cur->o);
```

Sources: [librz/bin/bin.c:221-234](), [librz/core/cfile.c:190-226]()

## Binary Format Plugin Registration

Binary format plugins are registered with Rizin through the plugin system. The plugin registration mechanism ensures that format plugins are available to handle specific file types.

```c
RZ_API bool rz_bin_plugin_add(RzBin *bin, RZ_NONNULL RzBinPlugin *plugin) {
    // Add plugin to the hash table
    ht_sp_insert(bin->plugins, plugin->name, plugin);
    return true;
}
```

Rizin includes a comprehensive list of built-in plugins, and custom plugins can be added through the plugin API.

Sources: [librz/bin/bin.c:418-424](), [librz/bin/meson.build:1-84]()

## Conclusion

Rizin's file format support system provides a robust and extensible framework for analyzing binary files across multiple formats and architectures. The plugin-based architecture allows for easy addition of new formats, and the comprehensive API enables both interactive and programmatic analysis of binary files.

The integration of binary analysis with other Rizin components creates a powerful platform for reverse engineering, vulnerability analysis, and binary exploration.

Sources: [librz/include/rz_bin.h](), [librz/bin/bin.c](), [librz/bin/bobj.c]()

---

# Page: ELF Format

# ELF Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/format/elf/elf.c](librz/bin/format/elf/elf.c)
- [librz/bin/format/elf/elf.h](librz/bin/format/elf/elf.h)
- [librz/bin/format/elf/elf_dynamic.c](librz/bin/format/elf/elf_dynamic.c)
- [librz/bin/format/elf/elf_info.c](librz/bin/format/elf/elf_info.c)
- [librz/bin/format/elf/elf_misc.c](librz/bin/format/elf/elf_misc.c)
- [librz/bin/format/elf/elf_notes.c](librz/bin/format/elf/elf_notes.c)
- [librz/bin/format/elf/elf_relocs.c](librz/bin/format/elf/elf_relocs.c)
- [librz/bin/format/elf/elf_sections.c](librz/bin/format/elf/elf_sections.c)
- [librz/bin/format/elf/elf_segments.c](librz/bin/format/elf/elf_segments.c)
- [librz/bin/format/elf/elf_strtab.c](librz/bin/format/elf/elf_strtab.c)
- [librz/bin/format/elf/elf_symbols.c](librz/bin/format/elf/elf_symbols.c)
- [librz/bin/meson.build](librz/bin/meson.build)
- [librz/bin/p/bin_elf.inc](librz/bin/p/bin_elf.inc)
- [test/db/formats/elf/elf-relarm](test/db/formats/elf/elf-relarm)
- [test/db/formats/elf/reloc](test/db/formats/elf/reloc)

</details>



The Executable and Linkable Format (ELF) is a common standard file format for executables, object code, shared libraries, and core dumps on Unix-like systems. This page details how Rizin handles ELF files, including parsing, analysis, and manipulation capabilities.

For information about specific binary formats supported by Rizin, see [File Format Support](#6).

## ELF File Structure Overview

### ELF File Components

An ELF file consists of several key components:

```mermaid
graph TD
    ELF["ELF File"] --> Header["ELF Header (Ehdr)"]
    ELF --> ProgramHeaders["Program Headers (Phdr)"]
    ELF --> SectionHeaders["Section Headers (Shdr)"]
    ELF --> Data["Data/Content"]
    
    Header --> Metadata["File Metadata"]
    ProgramHeaders --> Segments["Segments"]
    SectionHeaders --> Sections["Sections"]
    
    Segments --> TextSegment["Text Segment"]
    Segments --> DataSegment["Data Segment"]
    
    Sections --> TextSection[".text"]
    Sections --> DataSection[".data"]
    Sections --> BssSection[".bss"]
    Sections --> SymtabSection[".symtab"]
    Sections --> DynsymSection[".dynsym"]
    Sections --> RelSection[".rel.*"]
    Sections --> DynamicSection[".dynamic"]
```

Sources: [librz/bin/format/elf/elf.h:184-219](), [librz/bin/format/elf/elf.c:1-85]()

### ELF Header (Ehdr)

The ELF header is a fixed-size structure at the beginning of the file that provides metadata about the binary:

| Field | Description |
|-------|-------------|
| e_ident | Identification bytes including magic number (0x7F, 'E', 'L', 'F') |
| e_type | Object file type (ET_REL, ET_EXEC, ET_DYN, ET_CORE) |
| e_machine | Target architecture (EM_386, EM_X86_64, EM_ARM, etc.) |
| e_version | ELF specification version |
| e_entry | Memory address of the entry point |
| e_phoff | File offset to the program header table |
| e_shoff | File offset to the section header table |
| e_flags | Processor-specific flags |
| e_ehsize | Size of the ELF header |
| e_phentsize | Size of a program header entry |
| e_phnum | Number of program header entries |
| e_shentsize | Size of a section header entry |
| e_shnum | Number of section header entries |
| e_shstrndx | Section header table index for section names |

Sources: [librz/bin/format/elf/elf_ehdr.c](), [librz/bin/format/elf/elf.c:142-160]()

### Program Headers (Phdr)

Program headers define segments that are loaded into memory at runtime. Each program header contains:

| Field | Description |
|-------|-------------|
| p_type | Segment type (PT_LOAD, PT_DYNAMIC, PT_INTERP, etc.) |
| p_offset | Segment offset in the file |
| p_vaddr | Virtual address in memory |
| p_paddr | Physical address (usually ignored) |
| p_filesz | Size of segment in the file |
| p_memsz | Size of segment in memory |
| p_flags | Segment flags (PF_X, PF_W, PF_R) |
| p_align | Segment alignment |

Common program header types include:

| Type | Description |
|------|-------------|
| PT_LOAD | Loadable segment |
| PT_DYNAMIC | Dynamic linking information |
| PT_INTERP | Interpreter path |
| PT_NOTE | Note information |
| PT_PHDR | Program header table |
| PT_TLS | Thread-local storage |
| PT_GNU_EH_FRAME | Exception handling frame |
| PT_GNU_STACK | Stack executable permissions |
| PT_GNU_RELRO | Read-only after relocation |

Sources: [librz/bin/format/elf/elf_segments.c](), [librz/bin/format/elf/elf.c:105-139]()

### Section Headers (Shdr)

Section headers define logical sections of the binary. Each section header contains:

| Field | Description |
|-------|-------------|
| sh_name | Section name (offset into string table) |
| sh_type | Section type (SHT_PROGBITS, SHT_SYMTAB, etc.) |
| sh_flags | Section flags (SHF_WRITE, SHF_ALLOC, SHF_EXECINSTR, etc.) |
| sh_addr | Virtual address in memory |
| sh_offset | Section offset in the file |
| sh_size | Section size |
| sh_link | Link to another section |
| sh_info | Additional information |
| sh_addralign | Section alignment |
| sh_entsize | Size of entries (for tables) |

Common section types include:

| Type | Description |
|------|-------------|
| SHT_NULL | Inactive section header |
| SHT_PROGBITS | Program-defined contents (.text, .data) |
| SHT_SYMTAB | Symbol table (.symtab) |
| SHT_STRTAB | String table (.strtab, .shstrtab) |
| SHT_RELA | Relocation entries with addends (.rela.*) |
| SHT_HASH | Symbol hash table |
| SHT_DYNAMIC | Dynamic linking information (.dynamic) |
| SHT_NOTE | Note information (.note.*) |
| SHT_NOBITS | Uninitialized data (.bss) |
| SHT_REL | Relocation entries without addends (.rel.*) |
| SHT_DYNSYM | Dynamic symbol table (.dynsym) |

Sources: [librz/bin/format/elf/elf_sections.c](), [librz/bin/format/elf/elf.c:173-187]()

## Rizin's ELF Handling Architecture

### ELFOBJ Structure

Rizin encapsulates ELF binaries in an `ELFOBJ` structure that contains all the parsed components:

```mermaid
classDiagram
    class ELFOBJ {
        +RzBuffer *b
        +RzBuffer *buf_patched
        +bool relocs_patched
        +ut64 reloc_targets_map_base
        +Sdb *kv
        +ut64 size
        +bool big_endian
        +int bits
        +ut64 baddr
        +ut64 boffset
        +Elf_(Ehdr) ehdr
        +RzVector *segments
        +RzVector *sections
        +RzBinElfDtDynamic *dt_dynamic
        +RzBinElfStrtab *dynstr
        +RzBinElfStrtab *shstrtab
        +RzVector *relocs
        +RzVector *notes
        +RzVector *symbols
        +RzVector *imports
    }
```

Sources: [librz/bin/format/elf/elf.h:186-219]()

### ELF Format Component Relationships

The following diagram shows how the `ELFOBJ` structure maps to ELF file components:

```mermaid
graph TD
    ELFOBJ["ELFOBJ"] --> Header["ELF Header (ehdr)"]
    ELFOBJ --> Segments["Program Headers (segments)"]
    ELFOBJ --> Sections["Section Headers (sections)"]
    ELFOBJ --> Symbols["Symbol Table (symbols)"]
    ELFOBJ --> Imports["Import Symbols (imports)"]
    ELFOBJ --> Relocs["Relocations (relocs)"]
    ELFOBJ --> Dynamic["Dynamic Info (dt_dynamic)"]
    ELFOBJ --> DynStr["Dynamic String Table (dynstr)"]
    ELFOBJ --> ShStrTab["Section Header String Table (shstrtab)"]
    ELFOBJ --> Notes["Notes (notes)"]
    
    Header --> H_Fields["e_type, e_machine, e_entry, etc."]
    Segments --> S_Types["PT_LOAD, PT_DYNAMIC, PT_INTERP, etc."]
    Sections --> Sec_Types[".text, .data, .bss, .symtab, etc."]
    Symbols --> Sym_Data["Function and variable symbols"]
    Imports --> Imp_Data["External symbols"]
    Relocs --> Rel_Types["REL and RELA entries"]
    Dynamic --> Dyn_Entries["DT_NEEDED, DT_STRTAB, etc."]
```

Sources: [librz/bin/format/elf/elf.h:186-219](), [librz/bin/format/elf/elf.c:296-333]()

## Loading and Parsing ELF Files

### Loading Process

Rizin's ELF loading process involves these steps:

```mermaid
flowchart TD
    Start["Start"] --> CreateBin["Create ELFOBJ (rz_bin_elf_new_buf)"]
    CreateBin --> InitBuffer["Initialize with file buffer"]
    InitBuffer --> InitEhdr["Parse ELF Header (init_ehdr)"]
    InitEhdr --> CheckRelocatable{"Is relocatable?"}
    
    CheckRelocatable -->|No| InitPhdr["Parse Program Headers (init_phdr)"]
    CheckRelocatable -->|Yes| CheckStatic["Skip program headers"]
    
    InitPhdr --> CheckStatic{"Is static?"}
    CheckStatic -->|No| InitDynamic["Parse Dynamic Section (init_dt_dynamic)"]
    CheckStatic -->|Yes| InitShstrtab["Parse Section String Table (init_shstrtab)"]
    
    InitDynamic --> InitDynstr["Parse Dynamic String Table (init_dynstr)"]
    InitDynstr --> InitSymInfo["Parse Symbol Information (init_symbols_info)"]
    InitSymInfo --> InitShstrtab
    
    InitShstrtab --> InitShdr["Parse Section Headers (init_shdr)"]
    InitShdr --> InitRelocs["Parse Relocations (relocs_new)"]
    InitRelocs --> InitNotes["Parse Notes (notes_new)"]
    InitNotes --> InitSymbols["Parse Symbols (symbols_new)"]
    InitSymbols --> Complete["Return ELFOBJ"]
```

Sources: [librz/bin/format/elf/elf.c:296-337](), [librz/bin/format/elf/elf.c:339-358]()

### Virtual to Physical Address Translation

ELF binaries distinguish between virtual addresses (memory) and physical addresses (file offsets). Rizin provides functions to convert between them:

- `Elf_(rz_bin_elf_p2v)`: Converts a physical address (file offset) to a virtual address
- `Elf_(rz_bin_elf_v2p)`: Converts a virtual address to a physical address (file offset)

These functions handle both relocatable and non-relocatable binaries by traversing the program headers to find the appropriate segment.

Sources: [librz/bin/format/elf/elf.c:400-448]()

## Symbols and Relocations

### Symbol Table

ELF symbol tables (.symtab and .dynsym) contain information about functions and variables. Rizin parses these into `RzBinElfSymbol` structures:

| Field | Description |
|-------|-------------|
| paddr | Physical address in the file |
| vaddr | Virtual address in memory |
| size | Symbol size |
| ordinal | Symbol index |
| bind | Symbol binding (local, global, weak) |
| type | Symbol type (function, object, section) |
| name | Symbol name |

Sources: [librz/bin/format/elf/elf_symbols.c](), [librz/bin/format/elf/elf.h:134-141]()

### Relocation Processing

Relocations specify how to modify addresses when loading a binary. Rizin handles various relocation types and architecture-specific requirements:

```mermaid
flowchart TD
    Start["Start"] --> ReadRelocs["Read Relocation Entries"]
    ReadRelocs --> Loop["For Each Relocation"]
    Loop --> GetType["Get Relocation Type"]
    GetType --> GetInfo["Get Symbol and Addend"]
    GetInfo --> CalcTarget["Calculate Target Address"]
    CalcTarget --> PatchBinary["Patch Binary (in memory)"]
    PatchBinary --> CheckMore{"More relocations?"}
    CheckMore -->|Yes| Loop
    CheckMore -->|No| End["End"]
```

Rizin supports relocations for multiple architectures:
- x86 and x86-64
- ARM and AArch64
- MIPS
- PowerPC
- Hexagon
- and more

Sources: [librz/bin/format/elf/elf_relocs.c](), [librz/bin/p/bin_elf.inc:156-1026]()

## ELF Patching and Manipulation

### Patching Relocations

Rizin can patch relocations in memory, creating a modified version of the binary:

1. Create a copy of the original binary in `buf_patched`
2. For each relocation:
   - Calculate the target address based on relocation type and architecture
   - Patch the corresponding bytes in the binary

This allows analyzing the binary as if it were loaded with relocations applied.

Sources: [librz/bin/p/bin_elf.inc:1027-1313]()

### Architecture-Specific Relocation Handling

Different architectures have unique relocation types and handling requirements:

#### ARM Thumb Mode

ARM binaries can contain both ARM and Thumb code. Rizin detects Thumb mode by examining the least significant bit of function addresses (1 for Thumb, 0 for ARM).

Sources: [librz/bin/format/elf/elf_arm.c]()

#### MIPS Relocations

MIPS binaries have special relocations due to the architecture's characteristics. Rizin handles MIPS-specific relocation types and GOT (Global Offset Table) entries.

Sources: [librz/bin/p/bin_elf.inc:1157-1227]()

#### x86-64 Relocations

x86-64 relocations include various types for absolute and relative addressing:

| Type | Description |
|------|-------------|
| R_X86_64_64 | 64-bit direct address |
| R_X86_64_32 | 32-bit direct address |
| R_X86_64_PC32 | 32-bit PC-relative address |
| R_X86_64_PLT32 | 32-bit PLT entry (PC-relative) |
| R_X86_64_GLOB_DAT | GOT entry |
| R_X86_64_JUMP_SLOT | PLT jump slot |
| R_X86_64_RELATIVE | Base-relative address |

Sources: [librz/bin/p/bin_elf.inc:1245-1313]()

## Special ELF Features

### Dynamic Linking

ELF files can contain dynamic linking information for runtime resolution of symbols. Rizin parses the `.dynamic` section which contains entries like:

| Entry | Description |
|-------|-------------|
| DT_NEEDED | Required shared library |
| DT_HASH | Symbol hash table |
| DT_STRTAB | String table |
| DT_SYMTAB | Symbol table |
| DT_RELA | Relocation table |
| DT_INIT | Initialization function |
| DT_FINI | Termination function |
| DT_SONAME | Shared object name |
| DT_RPATH | Library search path |
| DT_SYMBOLIC | Start search with this object |
| DT_PLTGOT | Procedure Linkage Table/Global Offset Table |

Sources: [librz/bin/format/elf/elf_dynamic.c]()

### Notes

ELF files can contain note sections with architecture-specific or OS-specific information. In core dumps, these notes contain information about the process state.

Rizin parses note sections into `RzBinElfNote` structures, handling:

- NT_PRSTATUS: Process status (registers)
- NT_PRPSINFO: Process info
- NT_AUXV: Auxiliary vector
- NT_FILE: Mapped files

Sources: [librz/bin/format/elf/elf_notes.c]()

### Security Features

Rizin can detect various security features in ELF binaries:

| Feature | Description |
|---------|-------------|
| RELRO | Read-only relocations (partial or full) |
| NX | Non-executable stack and data |
| PIE | Position Independent Executable |
| BIND_NOW | Resolve all symbols at load time |

Sources: [librz/bin/format/elf/elf_info.c:655-667]()

## Conclusion

Rizin provides comprehensive support for the ELF format, including parsing all major components, handling architecture-specific features, and providing relocation patching capabilities. The modular design of the ELF handling code allows for detailed analysis of executables, shared libraries, object files, and core dumps.

Sources: [librz/bin/meson.build:156-193]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/dbginfo.c](librz/bin/dbginfo.c)
- [librz/core/ccrypto.c](librz/core/ccrypto.c)
- [librz/core/chash.c](librz/core/chash.c)
- [librz/core/cmd/cmd_plugins.c](librz/core/cmd/cmd_plugins.c)
- [librz/core/cmd_descs/cmd_plugins.yaml](librz/core/cmd_descs/cmd_plugins.yaml)
- [librz/debug/dsession.c](librz/debug/dsession.c)
- [librz/include/rz_util/rz_json.h](librz/include/rz_util/rz_json.h)
- [librz/include/rz_util/rz_pj.h](librz/include/rz_util/rz_pj.h)
- [librz/include/rz_util/rz_print.h](librz/include/rz_util/rz_print.h)
- [librz/include/rz_util/rz_str.h](librz/include/rz_util/rz_str.h)
- [librz/include/rz_util/rz_table.h](librz/include/rz_util/rz_table.h)
- [librz/include/rz_vector.h](librz/include/rz_vector.h)
- [librz/main/rz-ax.c](librz/main/rz-ax.c)
- [librz/util/json_parser.c](librz/util/json_parser.c)
- [librz/util/pj.c](librz/util/pj.c)
- [librz/util/print.c](librz/util/print.c)
- [librz/util/str.c](librz/util/str.c)
- [librz/util/table.c](librz/util/table.c)
- [librz/util/vector.c](librz/util/vector.c)
- [test/db/cmd/cmd_help](test/db/cmd/cmd_help)
- [test/db/cmd/cmd_px](test/db/cmd/cmd_px)
- [test/db/cmd/cmd_pxw](test/db/cmd/cmd_pxw)
- [test/db/cmd/feat_variables](test/db/cmd/feat_variables)
- [test/db/cmd/tables](test/db/cmd/tables)
- [test/db/formats/firmware](test/db/formats/firmware)
- [test/db/rzil/pic](test/db/rzil/pic)
- [test/db/tools/rz_ax](test/db/tools/rz_ax)
- [test/unit/test_bin_lines.c](test/unit/test_bin_lines.c)
- [test/unit/test_json.c](test/unit/test_json.c)
- [test/unit/test_str.c](test/unit/test_str.c)
- [test/unit/test_table.c](test/unit/test_table.c)
- [test/unit/test_util.c](test/unit/test_util.c)
- [test/unit/test_vector.c](test/unit/test_vector.c)

</details>



This page documents the extensive collection of utility functions provided by Rizin that serve as the foundation for many higher-level operations in the framework. These utilities handle common tasks such as string manipulation, data printing, container management, and other fundamental operations used throughout the codebase.

For information about specialized utilities like those for binary analysis, see [Binary Analysis](#3), or for debugging utilities, see [Debug Subsystem](#4).

## Overview

Rizin's utility functions are primarily located in the `librz/util/` directory and provide reusable functionality that forms the building blocks of the entire framework. These utilities are designed to be efficient, consistent, and provide a common ground for the rest of the codebase.

```mermaid
graph TD
    subgraph "Rizin Core System"
        Core["RzCore"]
        Analysis["RzAnalysis"]
        Bin["RzBin"]
        IO["RzIO"]
        Debug["RzDebug"]
    end

    subgraph "Utility Functions"
        StringUtils["String Utilities"]
        PrintUtils["Print Utilities"]
        DataContainers["Data Containers"]
        JSONUtils["JSON Utilities"]
        MiscUtils["Miscellaneous"]
    end

    Core --> StringUtils
    Core --> PrintUtils
    Core --> DataContainers
    Core --> JSONUtils
    Core --> MiscUtils
    
    Analysis --> StringUtils
    Analysis --> DataContainers
    
    Bin --> StringUtils
    Bin --> DataContainers
    Bin --> JSONUtils
    
    IO --> StringUtils
    IO --> DataContainers
    
    Debug --> StringUtils
    Debug --> PrintUtils
    Debug --> DataContainers
```

Sources: [librz/util/str.c](librz/util/str.c), [librz/util/print.c](librz/util/print.c), [librz/include/rz_vector.h](librz/include/rz_vector.h), [librz/util/table.c](librz/util/table.c)

## String Utilities

String utilities provide a comprehensive set of functions for string manipulation, comparison, conversion, and other string-related operations. These functions are extensively used throughout the codebase for handling textual data.

### Core String Functions

#### String Duplication and Allocation

```mermaid
graph TD
    subgraph "String Allocation Functions"
        rz_str_dup["rz_str_dup()"]
        rz_str_ndup["rz_str_ndup()"]
        rz_str_newlen["rz_str_newlen()"]
        rz_str_newf["rz_str_newf()"]
    end

    rz_str_dup --> "Returns duplicate of string"
    rz_str_ndup --> "Returns duplicate with limited length"
    rz_str_newlen --> "Creates new string with specific length"
    rz_str_newf --> "Creates new formatted string"
```

Sources: [librz/util/str.c:1088-1091](librz/util/str.c:1088-1091), [librz/util/str.c:1066-1078](librz/util/str.c:1066-1078), [librz/util/str.c:921-931](librz/util/str.c:921-931), [librz/util/str.c:947-966](librz/util/str.c:947-966)

* `rz_str_dup()` - Duplicates a string, with NULL handling
* `rz_str_ndup()` - Duplicates a string with a maximum length
* `rz_str_newlen()` - Creates a new string of specified length
* `rz_str_newf()` - Creates a new string using printf-style formatting

#### String Comparison

* `rz_str_cmp()` - Compares strings with NULL pointer handling
* `rz_str_casecmp()` - Case-insensitive string comparison
* `rz_str_ncasecmp()` - Case-insensitive string comparison with length limit
* `rz_str_ccmp()` - Compare strings up to a specific character

Sources: [librz/util/str.c:1034-1048](librz/util/str.c:1034-1048), [librz/util/str.c:125-131](librz/util/str.c:125-131), [librz/util/str.c:133-139](librz/util/str.c:133-139), [librz/util/str.c:991-999](librz/util/str.c:991-999)

#### String Modification

* `rz_str_append()` - Appends a string to another, handling memory allocation
* `rz_str_appendf()` - Appends a formatted string
* `rz_str_prepend()` - Prepends a string to another
* `rz_str_replace()` - Replaces occurrences of a substring
* `rz_str_replace_char()` - Replaces all occurrences of a character
* `rz_str_trim()` - Removes whitespace from beginning and end of a string

Sources: [librz/util/str.c:1135-1152](librz/util/str.c:1135-1152), [librz/util/str.c:1164-1185](librz/util/str.c:1164-1185), [librz/util/str.c:1093-1107](librz/util/str.c:1093-1107), [librz/util/str.c:1203-1251](librz/util/str.c:1203-1251), [librz/util/str.c:173-175](librz/util/str.c:173-175), [librz/util/str.c:162-164](librz/util/str.c:162-164)

### String Parsing and Tokenizing

```mermaid
graph TD
    subgraph "String Parsing"
        rz_str_split["rz_str_split()"]
        rz_str_word_set0["rz_str_word_set0()"]
        rz_str_word_get0["rz_str_word_get0()"]
        rz_str_split_list["rz_str_split_list()"]
    end

    rz_str_split --> "Splits string by delimiter"
    rz_str_word_set0 --> "Tokenizes string in place"
    rz_str_word_get0 --> "Gets nth token from string"
    rz_str_split_list --> "Returns tokens as list"
```

Sources: [librz/util/str.c:410-421](librz/util/str.c:410-421), [librz/util/str.c:427-473](librz/util/str.c:427-473), [librz/util/str.c:602-612](librz/util/str.c:602-612), [librz/include/rz_util/rz_str.h:104-108](librz/include/rz_util/rz_str.h:104-108)

* `rz_str_split()` - Splits a string by a delimiter character
* `rz_str_word_set0()` - Tokenizes a string in place, replacing delimiters with null bytes
* `rz_str_word_get0()` - Gets the n-th token from a tokenized string
* `rz_str_split_list()` - Returns tokens as a list of strings

### String Encoding and Conversion

* `rz_str_case()` - Converts a string to upper or lower case
* `rz_str_escape_utf8()` - Escapes UTF-8 strings
* `rz_str_unescape()` - Unescapes escaped sequences in a string
* `rz_str_utf16_decode()` - Decodes UTF-16 strings to UTF-8
* `rz_str_rwx()` / `rz_str_rwx_i()` - Converts between string permissions and integers

Sources: [librz/util/str.c:345-356](librz/util/str.c:345-356), [librz/include/rz_util/rz_str.h:218](librz/include/rz_util/rz_str.h:218), [librz/util/str.c:1393-1472](librz/util/str.c:1393-1472), [librz/include/rz_util/rz_str.h:226](librz/include/rz_util/rz_str.h:226), [librz/util/str.c:322-333](librz/util/str.c:322-333), [librz/util/str.c:336-341](librz/util/str.c:336-341)

## Print Utilities

The print utilities provide functions for formatted output of data, such as hexadecimal dumps, binary representation, and colorized output. These functions are primarily used for displaying data to the user in a readable format.

### RzPrint Structure

The `RzPrint` structure is a comprehensive printing context that contains configuration, state, and callbacks for various printing operations.

```mermaid
classDiagram
    class RzPrint {
        +void *user
        +RzIOBind iob
        +bool pava
        +RzCoreBind coreb
        +const char *cfmt
        +char datefmt[32]
        +int datezone
        +int width
        +int limit
        +int bits
        +bool cur_enabled
        +int cur
        +int ocur
        +int cols
        +int flags
        +bool bytespace
        +bool pairs
        +bool resetbg
        +RzPrintZoom *zoom
        +PrintfCallback cb_printf
        +char io_unalloc_ch
        +void rz_print_addr(ut64 addr)
        +void rz_print_hexdump(ut64 addr, const ut8 *buf, int len, int base, int step)
        +void rz_print_hexii(ut64 addr, const ut8 *buf, int len, int step)
        +void rz_print_set_cursor(int enable, int ocursor, int cursor)
    }
```

Sources: [librz/include/rz_util/rz_print.h:107-178](librz/include/rz_util/rz_print.h:107-178)

### Hexadecimal Dumping

Rizin provides several functions for generating hexadecimal dumps of binary data:

* `rz_print_hexdump_str()` - Generates a hexadecimal dump as a string
* `rz_print_hexii()` - Generates a more readable hexadecimal dump with ASCII representation
* `rz_print_bytes()` - Prints bytes in a custom format

```mermaid
graph TD
    subgraph "Hexdump Functions"
        rz_print_hexdump_str["rz_print_hexdump_str()"]
        rz_print_hexii["rz_print_hexii()"]
        rz_print_bytes["rz_print_bytes()"]
    end

    rz_print_hexdump_str --> "Generates hex dump string"
    rz_print_hexii --> "Creates readable hex dump"
    rz_print_bytes --> "Prints bytes in custom format"
```

Sources: [librz/util/print.c:543-1087](librz/util/print.c:543-1087), [librz/util/print.c:294-341](librz/util/print.c:294-341), [librz/include/rz_util/rz_print.h:199](librz/include/rz_util/rz_print.h:199)

### Address and Offset Printing

* `rz_print_addr()` - Prints a memory address
* `rz_print_offset()` - Prints an offset with configurable format
* `rz_print_section_str()` - Prints section information for an address

Sources: [librz/util/print.c:459-467](librz/util/print.c:459-467), [librz/include/rz_util/rz_print.h:222-223](librz/include/rz_util/rz_print.h:222-223), [librz/util/print.c:481-487](librz/util/print.c:481-487)

### Cursor and Display Handling

* `rz_print_set_cursor()` - Sets cursor position for visual mode
* `rz_print_cursor_pointer()` - Checks if cursor is at a specific position
* `rz_print_set_screenbounds()` - Sets screen bounds for visual display

Sources: [librz/util/print.c:110-120](librz/util/print.c:110-120), [librz/util/print.c:141-153](librz/util/print.c:141-153), [librz/util/print.c:352-377](librz/util/print.c:352-377)

## Data Containers

Rizin provides several data container types for efficiently organizing and manipulating various kinds of data.

### Vectors

Vectors in Rizin come in two primary forms:

1. `RzVector` - A generic vector for arbitrary-sized elements
2. `RzPVector` - A specialized vector for pointers (void*)

```mermaid
classDiagram
    class RzVector {
        +void *a
        +size_t len
        +size_t capacity
        +size_t elem_size
        +RzVectorFree free
        +void *free_user
        +void rz_vector_init(size_t elem_size, RzVectorFree free, void *free_user)
        +void rz_vector_clear()
        +void *rz_vector_push(void *x)
        +void rz_vector_pop(void *into)
        +void rz_vector_sort(RzVectorComparator cmp, bool reverse, void *user)
    }

    class RzPVector {
        +RzVector v
        +void rz_pvector_init(RzPVectorFree free)
        +void rz_pvector_push(void *x)
        +void *rz_pvector_at(size_t index)
        +void **rz_pvector_contains(const void *x)
    }

    RzPVector *-- RzVector : contains
```

Sources: [librz/include/rz_vector.h:46-106](librz/include/rz_vector.h:46-106), [librz/include/rz_vector.h:56-58](librz/include/rz_vector.h:56-58), [librz/util/vector.c:36-52](librz/util/vector.c:36-52), [librz/util/vector.c:76-83](librz/util/vector.c:76-83)

Key Vector Operations:

* **Initialization**: `rz_vector_init()`, `rz_pvector_init()`
* **Cleanup**: `rz_vector_clear()`, `rz_vector_free()`, `rz_pvector_clear()`, `rz_pvector_free()`
* **Element Access**: `rz_vector_index_ptr()`, `rz_pvector_at()`
* **Modification**: `rz_vector_push()`, `rz_vector_pop()`, `rz_pvector_push()`, `rz_pvector_pop()`
* **Iteration**: `rz_vector_foreach` macro, `rz_pvector_foreach` macro

Sources: [librz/include/rz_vector.h:188-196](librz/include/rz_vector.h:188-196), [librz/include/rz_vector.h:337-346](librz/include/rz_vector.h:337-346), [librz/util/vector.c:154-158](librz/util/vector.c:154-158), [librz/util/vector.c:148-151](librz/util/vector.c:148-151)

### Tables

The `RzTable` structure provides functionality for creating, manipulating, and displaying tabular data.

```mermaid
classDiagram
    class RzTable {
        +RzVector *cols
        +RzVector *rows
        +bool showHeader
        +bool showFancy
        +bool showJSON
        +bool showCSV
        +bool showSum
        +int totalCols
        +void rz_table_add_column(RzTableColumnType *type, const char *name, int maxWidth)
        +void rz_table_add_row(const char *name, ...)
        +void rz_table_add_rowf(const char *fmt, ...)
        +char *rz_table_tofancystring()
        +char *rz_table_tostring()
        +char *rz_table_tocsv()
        +char *rz_table_tojson()
    }

    class RzTableColumn {
        +char *name
        +RzTableColumnType *type
        +int align
        +int width
        +int maxWidth
        +bool forceUppercase
        +int total
    }

    class RzTableRow {
        +RzPVector *items
    }

    RzTable *-- RzTableColumn : contains
    RzTable *-- RzTableRow : contains
```

Sources: [librz/include/rz_util/rz_table.h:40-57](librz/include/rz_util/rz_table.h:40-57), [librz/util/table.c:107-116](librz/util/table.c:107-116), [librz/util/table.c:159-157](librz/util/table.c:159-157), [librz/util/table.c:371-391](librz/util/table.c:371-391)

Key Table Operations:

* **Creation**: `rz_table_new()`
* **Column Management**: `rz_table_add_column()`, `rz_table_set_columnsf()`
* **Row Management**: `rz_table_add_row()`, `rz_table_add_rowf()`
* **Output Formatting**: `rz_table_tostring()`, `rz_table_tofancystring()`, `rz_table_tocsv()`, `rz_table_tojson()`

Sources: [librz/util/table.c:107-116](librz/util/table.c:107-116), [librz/util/table.c:138-157](librz/util/table.c:138-157), [librz/util/table.c:371-391](librz/util/table.c:371-391), [librz/util/table.c:453-515](librz/util/table.c:453-515), [librz/util/table.c:562-576](librz/util/table.c:562-576)

## JSON Utilities

Rizin provides utilities for parsing, manipulating, and generating JSON data.

```mermaid
graph TD
    subgraph "JSON Utilities"
        RzJson["RzJson"]
        RzJsonType["RzJsonType Enum"]
        rz_json_parse["rz_json_parse()"]
        rz_json_free["rz_json_free()"]
        rz_json_get["rz_json_get()"]
    end

    RzJsonType --> "NULL | BOOLEAN | NUMBER | STRING | ARRAY | OBJECT | DUPLICATE"
    RzJson --> "Complex JSON data structure"
    rz_json_parse --> "Parses JSON string"
    rz_json_free --> "Frees JSON structure"
    rz_json_get --> "Retrieves value by key"
```

Sources: [librz/util/json_parser.c](librz/util/json_parser.c)

Additionally, the `RzPJ` API provides a more user-friendly interface for generating JSON output:

* `pj_o()` - Opens a JSON object
* `pj_a()` - Opens a JSON array
* `pj_s()` - Adds a string value
* `pj_n()` - Adds a number value
* `pj_end()` - Closes the current object or array

Sources: [librz/util/pj.c](librz/util/pj.c)

## Miscellaneous Utilities

Rizin provides various other utility functions for common tasks:

### Number Handling

* `rz_num_math()` - Evaluates mathematical expressions
* `rz_num_get()` - Converts string to number
* `rz_num_units()` - Formats numbers with human-readable units

### File System Utilities

* `rz_file_is_directory()` - Checks if a path is a directory
* `rz_file_exists()` - Checks if a file exists
* `rz_file_size()` - Gets the size of a file

### Encoding and Conversion

* `rz_base64_encode()` - Encodes data to Base64
* `rz_base64_decode()` - Decodes Base64 data
* `rz_hex_to_byte()` - Converts hex string to byte
* `rz_hex_from_c()` - Converts C string with hex escapes to bytes

## Utility Function Usage Example

The following diagram illustrates how the utility functions are used in a typical Rizin operation:

```mermaid
sequenceDiagram
    participant User
    participant RzCore as "RzCore"
    participant StringUtils as "String Utilities"
    participant PrintUtils as "Print Utilities"
    participant DataContainers as "Data Containers"
    
    User->>RzCore: Execute "px 32" command
    RzCore->>RzCore: Parse command
    RzCore->>PrintUtils: Call rz_print_hexdump_str()
    PrintUtils->>StringUtils: Format addresses (rz_str_newf)
    PrintUtils->>DataContainers: Store formatted output
    PrintUtils->>RzCore: Return formatted hexdump
    RzCore->>User: Display output
```

This example shows how a simple hexdump command (`px 32`) leverages multiple utility systems to produce the final output.

## Summary

Rizin's utility functions provide a comprehensive foundation for the framework's higher-level operations. They handle common tasks like string manipulation, data printing, container management, and more, enabling consistent behavior and reducing code duplication throughout the codebase.

The modular design of these utilities allows them to be used independently or in combination, providing flexibility for both internal framework needs and external tool development.

Sources: [librz/util/str.c](librz/util/str.c), [librz/util/print.c](librz/util/print.c), [librz/include/rz_vector.h](librz/include/rz_vector.h), [librz/util/vector.c](librz/util/vector.c), [librz/util/table.c](librz/util/table.c), [librz/util/json_parser.c](librz/util/json_parser.c), [librz/util/pj.c](librz/util/pj.c)

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/code-analysis.yml](.github/workflows/code-analysis.yml)
- [.github/workflows/coverity-scan.yml](.github/workflows/coverity-scan.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/muon.yml](.github/workflows/muon.yml)
- [.github/workflows/rzshell-treesitter-tests.yml](.github/workflows/rzshell-treesitter-tests.yml)
- [.github/workflows/tcc.yml](.github/workflows/tcc.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [binrz/man/rz-sign.1](binrz/man/rz-sign.1)
- [doc/PACKAGERS.md](doc/PACKAGERS.md)
- [librz/arch/isa_gnu/arc/arc-dis.c](librz/arch/isa_gnu/arc/arc-dis.c)
- [librz/arch/isa_gnu/arc/arcompact-dis.c](librz/arch/isa_gnu/arc/arcompact-dis.c)
- [librz/core/analysis_objc.c](librz/core/analysis_objc.c)
- [librz/core/cmd/cmd_math.c](librz/core/cmd/cmd_math.c)
- [librz/core/cmd/cmd_shell.c](librz/core/cmd/cmd_shell.c)
- [librz/core/cmd_descs/cmd_math.yaml](librz/core/cmd_descs/cmd_math.yaml)
- [librz/core/cmd_descs/cmd_shell.yaml](librz/core/cmd_descs/cmd_shell.yaml)
- [librz/include/meson.build](librz/include/meson.build)
- [librz/include/rz_types.h](librz/include/rz_types.h)
- [librz/include/rz_userconf.h.in](librz/include/rz_userconf.h.in)
- [librz/include/rz_util.h](librz/include/rz_util.h)
- [librz/include/rz_util/rz_sys.h](librz/include/rz_util/rz_sys.h)
- [librz/meson.build](librz/meson.build)
- [librz/socket/run.c](librz/socket/run.c)
- [librz/util/meson.build](librz/util/meson.build)
- [librz/util/sys.c](librz/util/sys.c)
- [librz/util/syscmd.c](librz/util/syscmd.c)
- [librz/util/w32-sys.c](librz/util/w32-sys.c)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [subprojects/rizin-shell-parser/corpus/quoted_args.txt](subprojects/rizin-shell-parser/corpus/quoted_args.txt)
- [test/db/cmd/cmd_system](test/db/cmd/cmd_system)
- [test/unit/meson.build](test/unit/meson.build)
- [travis-extract-var.sh](travis-extract-var.sh)
- [travis-script](travis-script)

</details>



This page provides an overview of the development process and tools for contributors to the Rizin reverse engineering framework. It covers the development workflow, setup, code organization, and contribution guidelines. For more specific details about building Rizin, refer to [Build System](#8.1), or for testing information, see [Testing Framework](#8.2).

## Environment Setup

Before contributing to Rizin, you'll need to set up your development environment correctly. This includes installing necessary dependencies, cloning the repository, and configuring your build environment.

### Required Dependencies

Rizin has several dependencies needed for development:

- C compiler (GCC or Clang)
- Python 3 (for build scripts and tools)
- Meson build system (0.57.0 or newer)
- Ninja build tool
- Git

Additional dependencies used during development:

- Various linters (clang-format, pylint, etc.)
- PyYAML (for command descriptions generation)
- Other development tools based on your platform

### Repository Setup

```bash
# Clone the repository
git clone https://github.com/rizinorg/rizin.git
cd rizin

# Initialize subprojects (alternative to meson subprojects download)
meson subprojects download
```

### Build Environment

Rizin uses the Meson build system, which provides a convenient way to configure and build the project:

```bash
# Configure the build
meson setup build

# Compile
ninja -C build

# Install locally (optional)
ninja -C build install
```

For development, you may want to use additional configuration options:

```bash
# Development build with debug symbols
meson setup -Dbuildtype=debug build

# Enable address sanitizer
meson setup -Dbuildtype=debugoptimized -Db_sanitize=address build
```

Sources:
- [meson.build:1-43]()
- [meson_options.txt:1-47]()
- [librz/meson.build:1-117]()

## Development Workflow

The Rizin development workflow follows a typical open source contribution model using Git and GitHub.

```mermaid
graph TD
    subgraph "Development Workflow"
        START["Choose Issue to Work On"] --> FORK["Fork Repository"]
        FORK --> BRANCH["Create Feature Branch"]
        BRANCH --> CODE["Write Code"]
        CODE --> TEST["Test Changes"]
        TEST --> COMMIT["Commit Changes"]
        COMMIT --> PR["Create Pull Request"]
        PR --> REVIEW["Code Review"]
        REVIEW --> REVISE["Address Feedback"]
        REVISE --> TEST
        REVIEW --> MERGE["Merge to Main Branch"]
    end
```

### Coding Standards

Rizin follows specific coding standards to maintain consistency throughout the codebase:

1. **Code Formatting**: Uses clang-format for C code formatting
2. **Naming Conventions**:
   - Functions: `rz_[module]_[name]` (e.g., `rz_core_cmd_execute`)
   - Structs/Types: `Rz[Name]` (e.g., `RzCore`, `RzAnalysis`)
   - Avoid abbreviations unless common
3. **Documentation**: Function and structure documentation using C comments
4. **Code Structure**: Clear separation of concerns between modules

The linter workflow ensures code consistency:

```mermaid
graph TD
    subgraph "Code Quality Checks"
        COMMIT["Commit Code"] --> ACTIONS["GitHub Actions"]
        ACTIONS --> CLANG_FORMAT["clang-format Check"]
        ACTIONS --> BINDGEN["bindgen Linter"]
        ACTIONS --> PRETTIER["Prettier (JS files)"]
        ACTIONS --> PYLINT["Python Linting"]
        ACTIONS --> LICENSES["License Compliance"]
        
        CLANG_FORMAT -->|Pass/Fail| RESULTS["CI Results"]
        BINDGEN -->|Pass/Fail| RESULTS
        PRETTIER -->|Pass/Fail| RESULTS
        PYLINT -->|Pass/Fail| RESULTS
        LICENSES -->|Pass/Fail| RESULTS
    end
```

Sources:
- [.github/workflows/linter.yml:1-169]()
- [.github/workflows/code-analysis.yml:1-82]()

## Project Structure

Rizin's codebase is organized into logical modules that correspond to different aspects of the reverse engineering framework:

```mermaid
graph TD
    subgraph "Rizin Project Structure"
        ROOT["Rizin Repository"] --> LIBRZ["librz/ (Core Libraries)"]
        ROOT --> BINRZ["binrz/ (Executables)"]
        ROOT --> TEST["test/ (Test Suite)"]
        ROOT --> DOC["doc/ (Documentation)"]
        ROOT --> SYS["sys/ (Build Scripts)"]
        
        LIBRZ --> CORE["core (Main Engine)"]
        LIBRZ --> IO["io (I/O Subsystem)"]
        LIBRZ --> BIN["bin (Binary Parsing)"]
        LIBRZ --> ANALYSIS["analysis (Code Analysis)"]
        LIBRZ --> DEBUG["debug (Debugger)"]
        LIBRZ --> UTIL["util (Utilities)"]
        LIBRZ --> INCLUDE["include (Headers)"]
        
        BINRZ --> RIZIN["rizin (Main CLI)"]
        BINRZ --> RZBIN["rz-bin (Binary Tool)"]
        BINRZ --> RZTEST["rz-test (Test Runner)"]
        BINRZ --> OTHER_TOOLS["Other Tools"]
    end
```

The `librz/` directory contains the core functionality of Rizin, organized into modules:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| core | Core functionality | Command processing, user interface |
| bin | Binary file parsing | Format handlers (ELF, PE, etc.) |
| analysis | Code analysis | Function detection, data flow analysis |
| io | Input/Output | File access abstraction |
| debug | Debugging | Process control, memory examination |
| util | Utilities | Common data structures, algorithms |
| arch | Architecture | CPU architecture definitions |
| type | Type system | Type management and analysis |

Sources:
- [librz/include/meson.build:1-196]()
- [librz/meson.build:1-117]()

## Build System

Rizin uses Meson as its build system, which provides a flexible and powerful way to configure and build the project across multiple platforms. For detailed information, see the [Build System](#8.1) page. Below is an overview of the build architecture:

```mermaid
graph TD
    subgraph "Build System Architecture"
        SRC["Source Files"] --> MESON["Meson Configuration"]
        MESON_OPTIONS["meson_options.txt"] --> MESON
        WRAP_FILES["Subproject Wrap Files"] --> SUBPROJECTS["Subproject Management"]
        SUBPROJECTS --> MESON
        
        MESON --> NINJA["Ninja Build Tool"]
        NINJA --> COMPILE["Compilation"]
        COMPILE --> LINK["Linking"]
        LINK --> BINARIES["Binaries & Libraries"]
        
        TESTS["Test Definitions"] --> TEST_BUILD["Test Compilation"]
        TEST_BUILD --> TEST_EXEC["Test Execution"]
    end
```

Key build system features:

1. **Cross-Platform Support**: Linux, macOS, Windows, BSD, etc.
2. **Architecture Support**: x86, ARM, MIPS, PowerPC, etc.
3. **Dependency Management**: Both system and bundled libraries
4. **Build Variants**: Debug, release, with/without specific features
5. **Testing Integration**: Unit and integration tests

Sources:
- [meson.build:44-118]()
- [meson_options.txt:1-47]()

## Testing

Rizin has a comprehensive testing framework to ensure code quality and prevent regressions. For detailed information, see the [Testing Framework](#8.2) page.

The test suite includes:

1. **Unit Tests**: Testing individual components
2. **Integration Tests**: Testing interactions between components
3. **Command Tests**: Testing CLI commands and outputs
4. **Architecture Tests**: Testing assembly/disassembly
5. **Fuzz Tests**: Finding bugs through automated input generation

```mermaid
graph TD
    subgraph "Testing Framework"
        BUILD["Build System"] --> UNIT["Unit Tests (meson test)"]
        BUILD --> RZTEST["rz-test Framework"]
        
        RZTEST --> CMD_TESTS["Command Tests"]
        RZTEST --> ASM_TESTS["Assembly Tests"]
        RZTEST --> FUZZ_TESTS["Fuzz Tests"]
        
        UNIT --> RESULTS["Test Results"]
        CMD_TESTS --> RESULTS
        ASM_TESTS --> RESULTS
        FUZZ_TESTS --> RESULTS
        
        RESULTS --> CI["CI Pipeline"]
    end
```

To run tests during development:

```bash
# Run unit tests
ninja -C build test

# Run integration tests
meson test -C build --suite integration

# Run full test suite
cd test
rz-test -L
```

Sources:
- [test/unit/meson.build:1-161]()
- [.github/workflows/ci.yml:47-169]()

## Continuous Integration

Rizin employs a robust continuous integration (CI) pipeline to ensure code quality. For detailed information, see the [CI/CD Pipeline](#8.3) page.

The CI system runs on every pull request and commit to the main branches, performing:

1. **Compilation**: On multiple platforms with different compilers
2. **Testing**: Running the test suite
3. **Static Analysis**: Code quality checks
4. **Coverage Analysis**: Measuring test coverage

Below is an overview of the CI architecture:

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request/Push"] --> CHANGES["Check Changed Files"]
        CHANGES --> BUILD_MATRIX["Build Matrix"]
        
        BUILD_MATRIX --> LINUX_GCC["Linux GCC Build"]
        BUILD_MATRIX --> LINUX_CLANG["Linux Clang Build"]
        BUILD_MATRIX --> MACOS["macOS Build"]
        BUILD_MATRIX --> WINDOWS["Windows Build"]
        BUILD_MATRIX --> STATIC["Static Analysis"]
        BUILD_MATRIX --> SPECIAL["Special Configurations"]
        
        LINUX_GCC --> TESTS["Run Tests"]
        LINUX_CLANG --> TESTS
        MACOS --> TESTS
        WINDOWS --> TESTS
        
        TESTS --> COVERAGE["Code Coverage"]
        TESTS --> ARTIFACT["Build Artifacts"]
        
        COVERAGE --> CODECOV["Upload to Codecov"]
    end
```

Additional CI platforms are used for specific targets:

- **AppVeyor**: Windows-specific testing
- **Travis CI**: Testing on special architectures (PowerPC, ARM, etc.)
- **TinyCC build**: Ensuring compatibility with TCC compiler
- **Coverity Scan**: Advanced static analysis

Sources:
- [.github/workflows/ci.yml:1-343]()
- [.appveyor.yml:1-137]()
- [.travis.yml:1-55]()
- [.github/workflows/tcc.yml:1-105]()
- [.github/workflows/coverity-scan.yml:1-66]()

## Command System Development

Rizin has a well-defined command system that forms the backbone of its user interface. Commands are defined in YAML files and automatically generated into C code.

```mermaid
graph LR
    subgraph "Command System Development"
        YAML["YAML Command Definitions"] --> GENERATOR["Python Generator"]
        GENERATOR --> C_HEADER["C Header Files"]
        GENERATOR --> C_SOURCE["C Source Files"]
        C_HEADER --> BUILD["Build System"]
        C_SOURCE --> BUILD
        BUILD --> RIZIN["Rizin CLI"]
    end
```

To add a new command:

1. Edit the appropriate YAML file in `librz/core/cmd_descs/`
2. Run the generator script or let it run during build
3. Implement the command handler function in the corresponding C file
4. Update documentation if necessary

Sources:
- [librz/core/cmd_descs/cmd_shell.yaml:1-14]()
- [librz/core/cmd_descs/cmd_math.yaml:1-5]()
- [librz/core/cmd/cmd_shell.c:1-75]()
- [librz/core/cmd/cmd_math.c:1-36]()

## System Integration

Rizin provides system integration capabilities for executing shell commands, managing files, and interacting with the operating system. These functionalities are implemented in the `rz_util` module.

Key system integration files:

- `librz/util/sys.c`: Core system functions
- `librz/util/syscmd.c`: Command execution
- `librz/socket/run.c`: Process spawning and management

The system module provides platform-independent APIs for:

1. **Process Management**: Creating and controlling processes
2. **File Operations**: Reading, writing, and managing files
3. **Environment Variables**: Getting and setting environment variables
4. **Terminal Control**: Managing terminal settings
5. **System Information**: Retrieving system details

Sources:
- [librz/util/sys.c:1-150]()
- [librz/util/syscmd.c:1-9]()
- [librz/socket/run.c:1-77]()
- [librz/include/rz_util/rz_sys.h:1-92]()

## Contributing

To contribute to Rizin, follow these steps:

1. **Find an Issue**: Look for open issues on the [GitHub repository](https://github.com/rizinorg/rizin/issues)
2. **Fork & Clone**: Fork the repository and clone it locally
3. **Create a Branch**: Create a feature branch for your changes
4. **Make Changes**: Implement your changes following the coding standards
5. **Test**: Ensure your changes pass all tests
6. **Submit PR**: Create a pull request with a clear description of your changes

Important contribution guidelines:

- Follow the coding style and conventions
- Include tests for new functionality
- Update documentation as needed
- Keep pull requests focused on a single issue
- Respond to feedback from code reviewers

Sources:
- [.gitignore:1-140]()
- [.github/workflows/labeler.yml:1-19]()

## Documentation

Documentation is a crucial part of Rizin development. The project uses several forms of documentation:

1. **Code Comments**: In-line documentation of functions and structures
2. **Man Pages**: Command-line tool documentation
3. **Wiki Pages**: User and developer guides (like this one)
4. **README Files**: High-level overviews

Good documentation practices include:

- Documenting all public APIs
- Keeping documentation up-to-date with code changes
- Using clear and precise language
- Including examples where appropriate
- Documenting both "how" and "why"

Sources:
- [binrz/man/rz-sign.1:1-3]()
- [doc/PACKAGERS.md:1-87]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [binrz/man/rz-sign.1](binrz/man/rz-sign.1)
- [doc/PACKAGERS.md](doc/PACKAGERS.md)
- [librz/core/analysis_objc.c](librz/core/analysis_objc.c)
- [librz/core/cmd/cmd_math.c](librz/core/cmd/cmd_math.c)
- [librz/core/cmd/cmd_shell.c](librz/core/cmd/cmd_shell.c)
- [librz/core/cmd_descs/cmd_math.yaml](librz/core/cmd_descs/cmd_math.yaml)
- [librz/core/cmd_descs/cmd_shell.yaml](librz/core/cmd_descs/cmd_shell.yaml)
- [librz/include/meson.build](librz/include/meson.build)
- [librz/include/rz_types.h](librz/include/rz_types.h)
- [librz/include/rz_userconf.h.in](librz/include/rz_userconf.h.in)
- [librz/include/rz_util.h](librz/include/rz_util.h)
- [librz/include/rz_util/rz_sys.h](librz/include/rz_util/rz_sys.h)
- [librz/meson.build](librz/meson.build)
- [librz/socket/run.c](librz/socket/run.c)
- [librz/util/meson.build](librz/util/meson.build)
- [librz/util/sys.c](librz/util/sys.c)
- [librz/util/syscmd.c](librz/util/syscmd.c)
- [librz/util/w32-sys.c](librz/util/w32-sys.c)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [subprojects/rizin-shell-parser/corpus/quoted_args.txt](subprojects/rizin-shell-parser/corpus/quoted_args.txt)
- [test/db/cmd/cmd_system](test/db/cmd/cmd_system)
- [test/unit/meson.build](test/unit/meson.build)

</details>



This document provides a comprehensive technical overview of Rizin's build system, which is based on the Meson build tool. The build system handles the configuration, compilation, dependency management, testing, and installation of the Rizin reverse engineering framework. For information about building Rizin as a user, refer to the BUILDING.md file in the project repository.

## Overview

Rizin uses Meson as its primary build system, providing a cross-platform solution for building the project across different operating systems and architectures. The build system is responsible for:

1. Defining project metadata and configuration
2. Handling dependencies (system libraries vs bundled versions)
3. Setting compiler flags and platform-specific options
4. Building libraries and executables
5. Running tests
6. Installing the software in the appropriate directories

```mermaid
flowchart TD
    subgraph "Build System Flow"
        A["meson setup"] --> B["Configuration"]
        B --> C["Dependency Resolution"]
        C --> D["Compilation"]
        D --> E["Testing"]
        E --> F["Installation"]
    end
    
    subgraph "Key Files"
        M["meson.build"] --> B
        O["meson_options.txt"] --> B
        L["librz/meson.build"] --> D
        T["test/meson.build"] --> E
    end
```

Sources: [meson.build:1-866](), [meson_options.txt:1-47](), [librz/meson.build:1-118]()

## Core Configuration

The root `meson.build` file defines the project's core configuration:

```mermaid
flowchart TD
    subgraph "Project Configuration"
        A["Project Definition"] --> B["Version: v0.8.0"]
        A --> C["Language: C"]
        A --> D["License: LGPL-3.0-only"]
        A --> E["Meson Version >= 0.57.0"]
    end
    
    subgraph "Build Options"
        F["Default Options"] --> G["buildtype=debugoptimized"]
        F --> H["c_std=c99"]
        F --> I["warning_level=1"]
    end
    
    subgraph "Version Components"
        J["Extract Version"] --> K["Major: 0"]
        J --> L["Minor: 8"] 
        J --> M["Patch: 0"]
        J --> N["Version Number: 8000"]
    end
```

Sources: [meson.build:1-37]()

### Build Options

The build system offers numerous configuration options defined in `meson_options.txt`:

| Category | Options | Description |
|----------|---------|-------------|
| Project | `packager`, `packager_version` | Package maintainer information |
| Runtime | `static_runtime`, `portable` | Runtime behavior configuration |
| Dependencies | `use_sys_*` options | Control system vs bundled libraries |
| Features | `debugger`, `use_gpl` | Feature enablement/disablement |
| Installation | `rizin_*` paths | Installation directories |
| Testing | `enable_tests`, `enable_rz_test` | Testing options |

Sources: [meson_options.txt:1-47](), [meson.build:124-158]()

## Dependency Management

Rizin uses a sophisticated dependency management system that can either use system libraries or fallback to bundled versions (subprojects).

```mermaid
flowchart TD
    A["Dependency Check"] --> B{"System Version Required?"}
    B -->|"Yes (use_sys_X=enabled)"| C{"System Version Found?"}
    B -->|"No (use_sys_X=disabled)"| G["Use Bundled Version"]
    B -->|"Auto (use_sys_X=auto)"| D{"System Version Found?"}
    
    C -->|"Yes"| E["Use System Library"]
    C -->|"No"| F["Error: Required system library not found"]
    
    D -->|"Yes"| E
    D -->|"No"| G
    
    G --> H["Initialize Subproject"]
    H --> I["Build Subproject Library"]
    I --> J["Link with Bundled Library"]
    
    E --> K["Link with System Library"]
```

Key dependencies include:

- Capstone (Disassembly engine)
- PCRE2 (Regular expression library)
- lzma, zlib, lz4 (Compression libraries)
- tree-sitter (Parsing library)
- libzip, xxhash, libzstd, and more

Sources: [meson.build:184-266](), [meson.build:567-645]()

### Subprojects

When using bundled dependencies, Rizin's build system manages them as Meson subprojects:

```mermaid
flowchart LR
    subgraph "Rizin Project"
        A["meson.build"]
    end
    
    subgraph "Subprojects"
        B["capstone-next"]
        C["pcre2"]
        D["zlib"]
        E["tree-sitter"]
        F["xxhash"]
        G["blake3"]
        H["libdemangle"]
        I["lz4"]
        J["softfloat"]
        K["libzip"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
```

Sources: [meson.build:183-307](), [.gitignore:120-139]()

## Building Components

Rizin's components are organized hierarchically, with separate build files for each directory.

```mermaid
flowchart TD
    subgraph "Root Build"
        A["meson.build"]
    end
    
    subgraph "Library Components"
        B["librz/meson.build"] --> BA["librz/util/meson.build"]
        B --> BB["librz/core/meson.build"]
        B --> BC["librz/crypto/meson.build"]
        B --> BD["librz/bin/meson.build"]
        B --> BE["librz/debug/meson.build"]
        B --> BF["librz/io/meson.build"]
        B --> BG["librz/arch/meson.build"]
        B --> BH["...more libraries"]
    end
    
    subgraph "CLI Components"
        C["binrz/meson.build"] --> CA["binrz/rizin/meson.build"]
        C --> CB["binrz/rz-bin/meson.build"]
        C --> CC["binrz/rz-diff/meson.build"]
        C --> CD["...more binaries"]
    end
    
    subgraph "Test Components"
        D["test/meson.build"] --> DA["test/unit/meson.build"]
        D --> DB["test/db/meson.build"]
    end
    
    A --> B
    A --> C
    A --> D
```

Sources: [librz/meson.build:1-118](), [meson.build:749-771]()

### Library Building Process

Each library in Rizin is built following a similar pattern:

1. Define sources and dependencies
2. Configure include directories
3. Build the library
4. Create a dependency object for other components to use
5. Generate pkg-config and cmake files

For example, the `rz_util` library:

```mermaid
flowchart LR
    A["Define Sources"] --> B["Define Dependencies"]
    B --> C["Set Include Directories"]
    C --> D["Build Library"]
    D --> E["Create Dependency Object"]
    E --> F["Generate pkg-config"]
    E --> G["Generate CMake Config"]
```

Sources: [librz/util/meson.build:1-215](), [librz/meson.build:34-102]()

## Installation

The build system handles installation of components to the appropriate directories:

```mermaid
flowchart TD
    subgraph "Installation Directories"
        A["rizin_prefix (--prefix)"] --> B["rizin_bindir (Executables)"]
        A --> C["rizin_libdir (Libraries)"]
        A --> D["rizin_incdir (Headers)"]
        A --> E["rizin_datdir (Data Files)"]
        
        E --> F["rizin_sdb (SDB Files)"]
        E --> G["rizin_wwwroot (Web Files)"]
        E --> H["rizin_sigdb (Signature DB)"]
        E --> I["rizin_themes (Themes)"]
        E --> J["rizin_fortunes (Fortunes)"]
    end
```

Sources: [meson.build:129-158](), [meson.build:786-801]()

## Testing

The build system includes support for comprehensive testing:

```mermaid
flowchart TD
    A["enable_tests Option"] --> B{"Enabled?"}
    B -->|"Yes"| C["Build Test Configuration"]
    C --> D["Build Unit Tests"]
    D --> E["Configure Test Environment"]
    E --> F["Run Tests"]
    
    subgraph "Test Categories"
        G["Unit Tests"]
        H["Integration Tests"]
        I["Command Tests"]
    end
    
    F --> G
    F --> H
    F --> I
```

Sources: [test/unit/meson.build:1-161]()

## Cross-Platform Support

Rizin's build system is designed to work across multiple platforms, with specific handling for different operating systems:

```mermaid
flowchart TD
    A["Platform Detection"] --> B{"Operating System"}
    
    B -->|"Windows"| C["Windows Configuration"]
    B -->|"Linux"| D["Linux Configuration"]
    B -->|"macOS"| E["macOS Configuration"]
    B -->|"BSD"| F["BSD Configuration"]
    
    C --> CP["Windows-specific Paths"]
    C --> CL["Windows Libraries (ws2_32, wininet, psapi)"]
    C --> CC["MSVC Compatibility"]
    
    D --> DP["Linux Paths"]
    D --> DF["Linux Features (ptrace)"]
    
    E --> EA["Apple-specific Code"]
    E --> EB["macOS Frameworks"]
    
    F --> FB["BSD Variants"]
    F --> FC["BSD-specific Features"]
```

Sources: [meson.build:48-81](), [librz/include/rz_types.h:22-147](), [librz/util/sys.c:1-124]()

## Building Rizin with the Build System

### Basic Build Process

1. **Configuration**: `meson setup build`
2. **Compilation**: `ninja -C build`
3. **Installation**: `ninja -C build install`

### Common Options for Packagers

Packagers typically use these options:

```bash
meson setup build \
  --prefix=/usr \
  -Dpackager="Distribution Name" \
  -Dpackager_version="1.0" \
  -Duse_sys_capstone=enabled \
  -Duse_sys_magic=enabled \
  -Dlocal=disabled
```

Sources: [doc/PACKAGERS.md:34-60]()

## Conclusion

Rizin's Meson-based build system provides a flexible, cross-platform solution for building the entire project. It handles dependency management, platform-specific configurations, and provides numerous options for customization. The hierarchical structure allows for modular building of components while maintaining consistent configuration across the project.

The build system is designed to meet the needs of both developers working on Rizin and packagers creating distributable packages for various systems.

Sources: [meson.build:1-866](), [meson_options.txt:1-47](), [doc/PACKAGERS.md:1-155]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binrz/rz-test/load.c](binrz/rz-test/load.c)
- [binrz/rz-test/run.c](binrz/rz-test/run.c)
- [binrz/rz-test/rz-test.c](binrz/rz-test/rz-test.c)
- [binrz/rz-test/rz_test.h](binrz/rz-test/rz_test.h)
- [librz/include/rz_util/rz_log.h](librz/include/rz_util/rz_log.h)
- [librz/include/rz_util/rz_strbuf.h](librz/include/rz_util/rz_strbuf.h)
- [librz/include/rz_util/rz_subprocess.h](librz/include/rz_util/rz_subprocess.h)
- [librz/util/log.c](librz/util/log.c)
- [librz/util/strbuf.c](librz/util/strbuf.c)
- [librz/util/subprocess.c](librz/util/subprocess.c)
- [librz/util/thread.h](librz/util/thread.h)
- [librz/util/thread_cond.c](librz/util/thread_cond.c)
- [librz/util/thread_lock.c](librz/util/thread_lock.c)
- [librz/util/thread_sem.c](librz/util/thread_sem.c)
- [test/README.md](test/README.md)
- [test/db/archos/not-windows-any/cmd_pt](test/db/archos/not-windows-any/cmd_pt)
- [test/db/asm/bf](test/db/asm/bf)
- [test/unit/auxiliary/meson.build](test/unit/auxiliary/meson.build)
- [test/unit/minunit.h](test/unit/minunit.h)
- [test/unit/test_log.c](test/unit/test_log.c)
- [test/unit/test_rz_test.c](test/unit/test_rz_test.c)
- [test/unit/test_strbuf.c](test/unit/test_strbuf.c)
- [test/unit/test_subprocess.c](test/unit/test_subprocess.c)

</details>



This page documents Rizin's comprehensive testing framework, which ensures code quality, correctness, and stability through various test types. The framework includes both the test runner (`rz-test`) and the infrastructure for writing and running tests.

For information about continuous integration, see [CI/CD Pipeline](#8.3).

## Architecture Overview

The Rizin testing framework is built around a modular architecture that supports different test types with a unified interface. The main system is the `rz-test` executable which handles test discovery, execution, and result reporting.

```mermaid
graph TD
    subgraph "Test Runner Infrastructure"
        RzTest["rz-test"] --> TestDB["Test Database"]
        TestDB --> TestWorkers["Worker Threads"]
        TestWorkers --> TestExecution["Test Execution"]
        TestExecution --> ResultReporting["Result Reporting"]
    end

    subgraph "Test Types"
        TestDB --> CmdTests["Command Tests (db/cmd/*)"]
        TestDB --> AsmTests["Assembly Tests (db/asm/*)"]
        TestDB --> JsonTests["JSON Tests (db/json)"]
        TestDB --> FuzzTests["Fuzz Tests"]
        TestDB --> UnitTests["Unit Tests (unit/)"]
    end

    subgraph "Test Execution"
        TestExecution --> SubprocessRunner["Subprocess Runner"]
        SubprocessRunner --> Rizin["rizin process"]
        SubprocessRunner --> RzAsm["rz-asm process"]
        TestExecution --> ResultChecker["Result Checker"]
    end

    subgraph "Result Handling"
        ResultChecker --> Results[("Results Collection")]
        Results --> ResultReporting
        ResultReporting --> InteractiveMode["Interactive Mode"]
    end
```

Sources: [binrz/rz-test/rz-test.c](), [binrz/rz-test/run.c](), [binrz/rz-test/rz_test.h]()

## Test Data Structures

The test framework utilizes several key data structures to represent different test types:

```mermaid
classDiagram
    class RzTest {
        +const char* path
        +RzTestType type
        +union test
    }

    class RzTestType {
        <<enumeration>>
        RZ_TEST_TYPE_CMD
        RZ_TEST_TYPE_ASM
        RZ_TEST_TYPE_JSON
        RZ_TEST_TYPE_FUZZ
    }

    class RzCmdTest {
        +RzCmdTestStringRecord name
        +RzCmdTestStringRecord file
        +RzCmdTestStringRecord args
        +RzCmdTestStringRecord cmds
        +RzCmdTestStringRecord expect
        +RzCmdTestStringRecord expect_err
        +RzCmdTestBoolRecord broken
    }

    class RzAsmTest {
        +ut64 line
        +const char* arch
        +const char* cpu
        +int bits
        +int mode
        +ut64 offset
        +char* disasm
        +ut8* bytes
        +size_t bytes_size
    }

    class RzJsonTest {
        +ut64 line
        +char* cmd
        +bool broken
    }

    class RzFuzzTest {
        +char* file
    }

    class RzTestResultInfo {
        +RzTest* test
        +RzTestResult result
        +bool timeout
        +bool run_failed
        +ut64 time_elapsed
    }

    class RzTestResult {
        <<enumeration>>
        RZ_TEST_RESULT_OK
        RZ_TEST_RESULT_FAILED
        RZ_TEST_RESULT_BROKEN
        RZ_TEST_RESULT_FIXED
    }

    RzTest --> RzTestType
    RzTest --> RzCmdTest : cmd_test
    RzTest --> RzAsmTest : asm_test
    RzTest --> RzJsonTest : json_test
    RzTest --> RzFuzzTest : fuzz_test
    RzTestResultInfo --> RzTest
    RzTestResultInfo --> RzTestResult
```

Sources: [binrz/rz-test/rz_test.h:119-124](), [binrz/rz-test/rz_test.h:126-136](), [binrz/rz-test/rz_test.h:166-171]()

## Test Types

### Command Tests

Command tests verify the behavior of Rizin commands by executing them and comparing the output with expected results. These are stored in the `db/cmd/` directory.

Example command test format:

```
NAME=test_db
FILE=bins/elf/ls
CMDS=<<EOF
pd 4
EOF
EXPECT=<<EOF
        ;-- main:
        ;-- entry0:
        ;-- func.100001174:
        0x100001174      55             Push rbp
        0x100001175      4889e5         Mov  rbp, rsp
        0x100001178      4157           Push r15
EOF
RUN
```

The test format consists of several key-value pairs:

| Key | Purpose |
|-----|---------|
| NAME | Test identifier |
| FILE | Target binary file to analyze |
| ARGS | (Optional) Additional arguments for rizin |
| CMDS | Commands to execute |
| EXPECT | Expected stdout output |
| EXPECT_ERR | (Optional) Expected stderr output |
| BROKEN | (Optional) Flag to mark test as known to fail |
| TIMEOUT | (Optional) Test-specific timeout value |
| REGEXP_FILTER_OUT | (Optional) Apply regex to filter stdout |
| REGEXP_FILTER_ERR | (Optional) Apply regex to filter stderr |
| RUN | End of test marker |

Sources: [test/README.md:118-136](), [binrz/rz-test/load.c:9-183]()

### Assembly Tests

Assembly tests verify both the assembler and disassembler functionality. These tests are specified in files in the `db/asm/` directory, with filenames indicating the architecture, CPU, and bit width being tested.

Example assembly test format:

```
d "ret" c3
a "ret" c3
a "nop" 90 
dB "nopppp" 90 # Disassembly test is broken
```

Format specification:

| Prefix | Meaning |
|--------|---------|
| a | Assembly test (instruction → bytes) |
| d | Disassembly test (bytes → instruction) |
| B | Marks test as broken (expected to fail) |
| E | Use big-endian mode |

Tests can be combined (e.g., `adB` means both assembly and disassembly tests, with disassembly marked as broken). The filename format `arch_cpu_bits` (e.g., `arm_v7_64`) is used to set the architecture parameters.

Sources: [test/README.md:58-112](), [binrz/rz-test/load.c:259-469]()

### JSON Tests

JSON tests verify that Rizin commands produce valid JSON output. These tests are stored in the `db/json` directory and are executed on standard test files.

Example JSON test:
```
pij
```

This simple test executes the `pij` command and verifies that the output is valid JSON.

Sources: [test/README.md:115](), [binrz/rz-test/load.c:471-525]()

### Fuzz Tests

Fuzz tests run default analysis on binaries to detect crashes or unexpected behavior. The framework can automatically discover and process binary files in a specified directory.

Sources: [binrz/rz-test/run.c:470-486]()

### Unit Tests

Unit tests are written in C using the minunit framework. These tests directly interact with the Rizin API, allowing for comprehensive testing of internal functionality. Unit tests are located in the `test/unit/` directory.

Example unit test:

```c
#include <rz_types.h>
#include "minunit.h"

static bool test_my_feature(void) {
    // Test code here
    mu_assert_true(condition, "Test failed message");
    mu_end;
}

static bool all_tests() {
    mu_run_test(test_my_feature);
    return tests_passed != tests_run;
}

mu_main(all_tests)
```

The minunit framework provides various assertion macros:

| Macro | Purpose |
|-------|---------|
| mu_assert_true() | Verifies condition is true |
| mu_assert_false() | Verifies condition is false |
| mu_assert_eq() | Verifies numeric equality |
| mu_assert_streq() | Verifies string equality |
| mu_assert_null() | Verifies pointer is NULL |
| mu_assert_notnull() | Verifies pointer is not NULL |
| mu_assert_ptreq() | Verifies pointer equality |
| mu_assert_memeq() | Verifies memory content equality |

Sources: [test/README.md:182-216](), [test/unit/minunit.h:114-264]()

## Test Execution Process

The test execution process in Rizin involves several stages from loading tests to reporting results:

```mermaid
flowchart TD
    Start["rz-test start"] --> ParseArgs["Parse command line arguments"]
    ParseArgs --> LoadTests["Load tests from specified paths"]
    LoadTests --> CreateWorkers["Create worker threads"]
    CreateWorkers --> DispatchTests["Dispatch tests to worker queue"]
    
    subgraph "Per Worker Thread"
        WorkerStart["Start worker"] --> GetTest["Get test from queue"]
        GetTest --> RunTest["Run test with appropriate runner"]
        RunTest --> CheckResult["Compare actual vs expected output"]
        CheckResult --> StoreResult["Store test result"]
        StoreResult --> NextTest{"More tests?"}
        NextTest -->|Yes| GetTest
        NextTest -->|No| WorkerEnd["End worker"]
    end
    
    DispatchTests --> WaitCompletion["Wait for all tests to complete"]
    WaitCompletion --> PrintResults["Print test results"]
    PrintResults --> InteractiveMode{"Interactive mode?"}
    InteractiveMode -->|Yes| FixFailures["Allow fixing failed tests"]
    InteractiveMode -->|No| Exit["Exit with status code"]
    FixFailures --> Exit
```

The subprocess execution is a critical part of the test framework, as it allows tests to run in isolation:

```mermaid
flowchart TD
    RunTest["Run test"] --> GetRunner["Get appropriate runner for test type"]
    GetRunner --> CreateProc["Create subprocess with rizin/rz-asm"]
    CreateProc --> SetupPipes["Setup stdin/stdout/stderr pipes"]
    SetupPipes --> ExecuteCmd["Execute command in subprocess"]
    ExecuteCmd --> WaitTimeout["Wait with timeout"]
    WaitTimeout --> ReadOutput["Read output from pipes"]
    ReadOutput --> CheckResult["Check against expected output"]
    CheckResult --> ReturnResult["Return test result"]
```

Sources: [binrz/rz-test/rz-test.c:175-609](), [binrz/rz-test/run.c:29-606]()

## Test Runner CLI

The `rz-test` command line interface offers numerous options for controlling test execution:

| Option | Description |
|--------|-------------|
| `-h` | Show help information |
| `-q` | Quiet mode |
| `-V` | Verbose mode |
| `-i` | Interactive mode for fixing failed tests |
| `-y` | Accept all interactive changes automatically |
| `-n` | Dry run (load tests without executing) |
| `-L` | Log mode for CI environments |
| `-F [dir]` | Run fuzz tests on files in the given directory |
| `-j [threads]` | Number of worker threads (default: 8) |
| `-r [rizin]` | Path to rizin executable |
| `-m [rz-asm]` | Path to rz-asm executable |
| `-f [file]` | File to use for JSON tests |
| `-t [seconds]` | Timeout per test (default: 960 seconds) |
| `-o [file]` | Output test results in JSON format |
| `-e [dir]` | Exclude a specific directory from testing |
| `-s [num]` | Number of expected successful tests |
| `-x [num]` | Number of expected failed tests |

You can also specify test categories using syntax like `@unit`, `@json`, etc.

Sources: [binrz/rz-test/rz-test.c:64-107](), [test/README.md:22-33]()

## Testing Workflow

A typical testing workflow involves:

1. Writing or modifying tests in the appropriate directory
2. Running the tests with `rz-test`
3. Fixing failures either manually or using the interactive mode
4. Integrating with CI to ensure continuous quality

### Interactive Test Fixing

When running with the `-i` option, `rz-test` provides an interactive interface for handling test failures:

```mermaid
flowchart TD
    TestFails["Test fails"] --> ShowDiff["Show diff between expected and actual"]
    ShowDiff --> PromptAction["Prompt for action"]
    PromptAction --> Fix["(f)ix: Update expected output"]
    PromptAction --> Ignore["(i)gnore: Skip this failure"]
    PromptAction --> Break["(b)roken: Mark test as broken"]
    PromptAction --> Commands["(c)ommands: Show/edit test commands"]
    PromptAction --> Quit["(q)uit: Exit interactive mode"]
    
    Fix --> UpdateFile["Update test file on disk"]
    Break --> MarkBroken["Set BROKEN=1 in test file"]
    Commands --> EditCommands["Edit test commands"]
    EditCommands --> RerunTest["Rerun test with new commands"]
```

This interactive mode simplifies maintaining tests when legitimate changes are made to Rizin's behavior.

Sources: [binrz/rz-test/rz-test.c:981-1096]()

## Test Result Categories

Test results are categorized into four states:

| Result | Description |
|--------|-------------|
| OK (green) | Test passed as expected |
| FAILED (red) | Test failed unexpectedly (regression) |
| BROKEN (blue) | Test failed as expected (known issue) |
| FIXED (cyan) | Test passed but was marked as broken (fixed issue) |

This categorization helps distinguish between regressions and known issues, making it easier to track progress in fixing bugs.

Sources: [test/README.md:49-56](), [binrz/rz-test/rz-test.c:891-904]()

## Subprocess Management

The testing framework uses a sophisticated subprocess management system to run tests in isolation:

```mermaid
classDiagram
    class RzSubprocess {
        -process_handle
        -stdin_pipe
        -stdout_pipe
        -stderr_pipe
        -return_code
    }
    
    class RzSubprocessOutput {
        +ut8* out
        +int out_len
        +ut8* err
        +int err_len
        +int ret
        +bool timeout
    }
    
    class RzSubprocessWaitReason {
        <<enumeration>>
        RZ_SUBPROCESS_DEAD
        RZ_SUBPROCESS_TIMEDOUT
        RZ_SUBPROCESS_BYTESREAD
    }
    
    RzSubprocess --> RzSubprocessOutput : drain()
    RzSubprocess --> RzSubprocessWaitReason : wait()
```

This system provides:
- Process isolation for reliable testing
- Timeout management to catch hangs
- Standardized input/output handling
- Cross-platform support

Sources: [librz/util/subprocess.c](), [binrz/rz-test/run.c:29-46]()

## Implementing New Tests

Adding new tests to Rizin involves:

1. Determining the appropriate test type (cmd, asm, json, fuzz, unit)
2. Creating test files in the correct directory with proper format
3. Running the tests to verify they work as expected

For unit tests, you'll also need to add them to the appropriate build file (`test/unit/meson.build`).

## Conclusion

Rizin's testing framework provides comprehensive tools for ensuring code quality across different aspects of the system. By combining different test types with a flexible execution engine, it enables developers to maintain stability while evolving the codebase.

Sources: [test/README.md](), [binrz/rz-test/rz_test.h](), [binrz/rz-test/rz-test.c]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/code-analysis.yml](.github/workflows/code-analysis.yml)
- [.github/workflows/coverity-scan.yml](.github/workflows/coverity-scan.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/muon.yml](.github/workflows/muon.yml)
- [.github/workflows/rzshell-treesitter-tests.yml](.github/workflows/rzshell-treesitter-tests.yml)
- [.github/workflows/tcc.yml](.github/workflows/tcc.yml)
- [.travis.yml](.travis.yml)
- [librz/arch/isa_gnu/arc/arc-dis.c](librz/arch/isa_gnu/arc/arc-dis.c)
- [librz/arch/isa_gnu/arc/arcompact-dis.c](librz/arch/isa_gnu/arc/arcompact-dis.c)
- [travis-extract-var.sh](travis-extract-var.sh)
- [travis-script](travis-script)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) pipeline used by the Rizin project. It details the different CI systems, build configurations, testing strategies, and artifact generation processes that ensure Rizin's quality and cross-platform compatibility. For information on how to build Rizin locally, see [Build System](#8.1), and for details on adding or running tests, see [Testing Framework](#8.2).

## Overview of CI Systems

Rizin employs multiple CI systems to ensure comprehensive testing across different platforms and architectures:

```mermaid
flowchart TD
    subgraph "CI Systems"
        GHA["GitHub Actions"]
        AV["AppVeyor"]
        TR["Travis CI"]
    end

    subgraph "Primary Functions"
        B["Building"]
        T["Testing"]
        S["Static Analysis"]
        P["Packaging"]
        R["Release Creation"]
    end

    GHA --> B
    GHA --> T
    GHA --> S
    GHA --> P
    GHA --> R
    
    AV --> B
    AV --> T
    AV --> P
    
    TR --> B
    TR --> T
    
    subgraph "Platforms"
        L["Linux (x86_64)"]
        M["macOS"]
        W["Windows"]
        E["Exotic Architectures\n(ARM, PowerPC, S390X)"]
    end
    
    GHA --> L
    GHA --> M
    AV --> W
    TR --> E
```

Sources: [.github/workflows/ci.yml:1-26](), [.appveyor.yml:1-13](), [.travis.yml:1-19]()

## GitHub Actions Workflow

GitHub Actions serves as the primary CI platform for Rizin. The main workflow is designed to run on different operating systems, compilers, and build configurations.

### Workflow Triggers

The CI pipeline is triggered by:

1. Pushes to important branches (`master`, `dev`, `stable`, `container-*`)
2. Pull requests to these branches
3. Tags matching pattern `v*` (for releases)
4. Scheduled runs (three times weekly)

```mermaid
flowchart TD
    subgraph "Triggers"
        Push["Push to main branches"]
        PR["Pull Request"]
        Tag["Tag (v*)"]
        Schedule["Schedule\n(3 times weekly)"]
    end
    
    subgraph "Check Changes"
        Filter["Path Filter"]
        Changes["Check for code changes"]
    end
    
    subgraph "GitHub Actions Pipeline"
        Matrix["Build Matrix Selection"]
        Build["Build Rizin"]
        Test["Run Tests"]
        Coverage["Generate Coverage"]
        Upload["Upload Artifacts"]
    end
    
    Push --> Filter
    PR --> Filter
    Tag --> Matrix
    Schedule --> Matrix
    
    Filter --> Changes
    Changes -- "Changes detected" --> Matrix
    Changes -- "No changes" --> Skip["Skip build"]
    
    Matrix --> Build
    Build --> Test
    Test --> Coverage
    Coverage --> Upload
```

Sources: [.github/workflows/ci.yml:3-24](), [.github/workflows/ci.yml:26-54]()

### Build Matrix

The GitHub Actions workflow uses a build matrix to test various configurations:

| Configuration | Description |
|---------------|-------------|
| linux-meson-clang-tests | Linux build with Clang and Meson |
| linux-meson-gcc-tests | Linux build with GCC and Meson |
| macos-meson-clang-tests | macOS build with Clang and Meson |
| linux-gcc-tests-asan | Linux build with GCC and Address Sanitizer |
| linux-clang-tests-asan | Linux build with Clang and Address Sanitizer |
| linux-gcc-tests-codecov | Linux build with GCC and code coverage |
| capstone-v4/v5/v6 | Build with different Capstone versions |
| no-gpl-code | Build without GPL code |

Sources: [.github/workflows/ci.yml:54-176]()

### Build and Test Process

```mermaid
flowchart TD
    Checkout["Checkout Code"] --> InstallDeps["Install Dependencies"]
    InstallDeps --> BuildMeson["Meson Build"]
    BuildMeson --> MesonInstall["Install with Meson"]
    MesonInstall --> TestBinaries["Checkout Test Binaries"]
    
    TestBinaries --> UnitTests["Run Unit Tests"]
    UnitTests --> IntegrationTests["Run Integration Tests"]
    IntegrationTests --> UploadResults["Upload Test Results"]
    
    subgraph "Test Types"
        UnitTests
        IntegrationTests
        FuzzTests["Run Fuzz Tests"]
    end
    
    IntegrationTests --> FuzzTests
    FuzzTests --> UploadResults
    
    subgraph "Coverage"
        GenCoverage["Generate Coverage Data"]
        UploadCoverage["Upload to Codecov"]
    end
    
    IntegrationTests --> GenCoverage
    GenCoverage --> UploadCoverage
    UploadCoverage --> UploadResults
```

Sources: [.github/workflows/ci.yml:178-343]()

## Special Build Jobs

In addition to the standard build matrix, the CI workflow includes specialized build jobs targeting different platforms and configurations:

### Platform-Specific Builds

```mermaid
flowchart LR
    subgraph "Platform Builds"
        direction TB
        CentOS["CentOS 7\nLegacy Linux"]
        Debian["Old Debian\n(Wheezy, Jessie, Stretch)"]
        Ubuntu["Ubuntu Debug Tests"]
        Static["Alpine Static Build"]
        OSX["macOS Package"]
        Windows["Windows Builds\n(VS2019, Clang-cl)"]
        Android["Android Builds\n(x86_64, arm, aarch64)"]
    end
    
    subgraph "Compatibility Builds"
        direction TB
        CPP["C++ Header Compatibility"]
        RzPipe["Build rzpipe bindings"]
        Bindgen["Build rz-bindgen"]
        Prefix["Test EXTRA_PREFIX"]
    end
    
    MainCI["Main CI Workflow"] --> Platform["Platform-Specific Builds"]
    MainCI --> Compatibility["Compatibility Builds"]
    
    Platform --> CentOS
    Platform --> Debian
    Platform --> Ubuntu
    Platform --> Static
    Platform --> OSX
    Platform --> Windows
    Platform --> Android
    
    Compatibility --> CPP
    Compatibility --> RzPipe
    Compatibility --> Bindgen
    Compatibility --> Prefix
```

Sources: [.github/workflows/ci.yml:345-461](), [.github/workflows/ci.yml:473-554](), [.github/workflows/ci.yml:556-842]()

### Release Process

The release process generates artifacts for multiple platforms:

1. Source tarballs (`rizin-src.tar.xz`)
2. Static builds (`rizin-static.tar.xz`) 
3. macOS packages (`rizin.pkg`)
4. Windows installers and zip files
5. Android packages

```mermaid
flowchart TD
    Release["Release Trigger\n(tag or manual)"] --> CreateTarball["Create Source Tarball"]
    
    CreateTarball --> TestTarball["Test Tarball Build"]
    
    subgraph "Platform Packages"
        OSXPkg["Build macOS Package"]
        WinBuild["Build Windows Installers"]
        AndroidBuild["Build Android Packages"]
        StaticBuild["Build Static Package"]
    end
    
    TestTarball --> OSXPkg
    TestTarball --> WinBuild
    TestTarball --> AndroidBuild
    TestTarball --> StaticBuild
    
    OSXPkg --> UploadArtifacts["Upload Artifacts"]
    WinBuild --> UploadArtifacts
    AndroidBuild --> UploadArtifacts
    StaticBuild --> UploadArtifacts
    
    UploadArtifacts --> GHRelease["Create GitHub Release"]
```

Sources: [.github/workflows/ci.yml:555-716]()

## AppVeyor CI

AppVeyor is used primarily for Windows builds with different Visual Studio and compiler combinations:

| Builder | Description |
|---------|-------------|
| vs2017_64 | Visual Studio 2017, 64-bit, static build |
| vs2022_64 | Visual Studio 2022, 64-bit, static build |
| vs2017_64_dyn | Visual Studio 2017, 64-bit, dynamic build |
| clang_cl_64_dyn | Clang-CL compiler, 64-bit, dynamic build |

```mermaid
flowchart TD
    subgraph "AppVeyor CI"
        Trigger["Build Trigger"] --> Setup["Environment Setup"]
        Setup --> InstallDeps["Install Dependencies"]
        InstallDeps --> BuildRizin["Build Rizin"]
        BuildRizin --> Package["Package Binaries"]
        Package --> Test["Run Tests"]
        Test --> UploadArtifact["Upload Artifacts"]
    end
    
    subgraph "Build Configurations"
        VS2017["VS2017 (64-bit Static)"]
        VS2022["VS2022 (64-bit Static)"]
        VS2017Dyn["VS2017 (64-bit Dynamic)"]
        ClangCL["Clang-CL (64-bit Dynamic)"]
    end
    
    BuildRizin --> VS2017
    BuildRizin --> VS2022
    BuildRizin --> VS2017Dyn
    BuildRizin --> ClangCL
```

Sources: [.appveyor.yml:15-47](), [.appveyor.yml:74-84]()

## Travis CI

Travis CI is used for building and testing Rizin on special architectures not covered by GitHub Actions:

| Architecture | Description |
|--------------|-------------|
| ppc64le | PowerPC 64-bit Little Endian |
| s390x | IBM System/390 |
| arm64 | ARMv8 64-bit |

```mermaid
flowchart TD
    Trigger["Build Trigger"] --> Setup["Environment Setup"]
    Setup --> InstallDeps["Install Dependencies"]
    InstallDeps --> BuildRizin["Build Rizin with Meson"]
    BuildRizin --> RunTests["Run Tests"]
    
    subgraph "Architecture Matrix"
        PPC["PowerPC (ppc64le)"]
        S390["System Z (s390x)"]
        ARM64["ARM64 (arm64)"]
    end
    
    BuildRizin --> PPC
    BuildRizin --> S390
    BuildRizin --> ARM64
```

Sources: [.travis.yml:10-43](), [travis-script:11-52]()

## Code Analysis Workflows

In addition to building and testing, Rizin's CI pipeline includes several code quality and security scanning workflows:

### Static Analysis and Linting

```mermaid
flowchart LR
    subgraph "Code Quality Checks"
        Linter["Mixed Linter\nand Checks"]
        CodeQL["CodeQL Scanning"]
        Coverity["Coverity Scan"]
    end
    
    subgraph "Linter Checks"
        YAML["YAML Validation"]
        ClangFormat["Clang Format"]
        Bindgen["Bindgen Linter"]
        Prettier["Prettier for JS"]
        Python["Python Linting"]
        License["License Compliance"]
    end
    
    Linter --> YAML
    Linter --> ClangFormat
    Linter --> Bindgen
    Linter --> Prettier
    Linter --> Python
    Linter --> License
    
    subgraph "CodeQL Scans"
        CPP["C/C++ Analysis"]
        JS["JavaScript Analysis"]
        PY["Python Analysis"]
    end
    
    CodeQL --> CPP
    CodeQL --> JS
    CodeQL --> PY
```

Sources: [.github/workflows/linter.yml:1-169](), [.github/workflows/code-analysis.yml:1-81](), [.github/workflows/coverity-scan.yml:1-66]()

## Detailed CI Build Flow

The following diagram shows the detailed flow of a typical CI build job:

```mermaid
flowchart TD
    Trigger["Build Trigger"] --> ChangesCheck{"Check for relevant\nfile changes"}
    ChangesCheck -- "No relevant changes" --> Skip["Skip build"]
    ChangesCheck -- "Changes detected" --> Checkout["Checkout repository"]
    
    Checkout --> Dependencies["Install dependencies"]
    Dependencies --> BuildSetup["Setup build environment"]
    BuildSetup --> BuildRizin["Build Rizin"]
    BuildRizin --> InstallRizin["Install Rizin"]
    
    InstallRizin --> TestBinaries["Checkout test binaries"]
    TestBinaries --> UnitTests["Run unit tests"]
    UnitTests --> IntegrationTests["Run integration tests"]
    
    IntegrationTests --> CoverageBuild{"Is coverage build?"}
    CoverageBuild -- "Yes" --> GenCoverage["Generate coverage data"]
    GenCoverage --> UploadCoverage["Upload to Codecov"]
    CoverageBuild -- "No" --> ArtifactBuild{"Is artifact build?"}
    UploadCoverage --> ArtifactBuild
    
    ArtifactBuild -- "Yes" --> CreateArtifact["Create build artifact"]
    ArtifactBuild -- "No" --> UploadResults["Upload test results"]
    CreateArtifact --> UploadArtifact["Upload artifact"]
    UploadArtifact --> UploadResults
    
    subgraph "Test Results"
        UploadResults
    end
```

Sources: [.github/workflows/ci.yml:47-344]()

## Integration with Testing Framework

The CI/CD pipeline tightly integrates with Rizin's testing framework to ensure quality:

```mermaid
flowchart TD
    Build["Build Rizin"] --> Meson["Meson Test Suite"]
    Meson --> UnitTests["Run Unit Tests"]
    UnitTests --> RzTest["Run rz-test"]
    
    subgraph "Test Categories"
        DB["DB Tests"]
        Asm["Assembly Tests"]
        Cmd["Command Tests"]
        JSON["JSON Tests"]
        Archos["Architecture/OS Tests"]
        Fuzz["Fuzz Tests"]
    end
    
    RzTest --> DB
    RzTest --> Asm
    RzTest --> Cmd
    RzTest --> JSON
    RzTest --> Archos
    RzTest --> Fuzz
    
    subgraph "Test Results Processing"
        Results["Collect Test Results"]
        Format["Format Results"]
        Upload["Upload as Artifact"]
    end
    
    DB --> Results
    Asm --> Results
    Cmd --> Results
    JSON --> Results
    Archos --> Results
    Fuzz --> Results
    
    Results --> Format
    Format --> Upload
```

Sources: [.github/workflows/ci.yml:277-304](), [.github/workflows/ci.yml:295-300]()

## CI/CD Configuration Structure

The CI/CD configuration files are organized as follows:

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        CI["ci.yml\nMain CI workflow"]
        TCC["tcc.yml\nTinyCC build"]
        Linter["linter.yml\nCode quality checks"]
        CodeAnalysis["code-analysis.yml\nCodeQL scanning"]
        CoverityScan["coverity-scan.yml\nCoverity scan"]
        Muon["muon.yml\nMuon build system"]
        Labeler["labeler.yml\nPR labeler"]
        TreeSitter["rzshell-treesitter-tests.yml\nTree-sitter tests"]
    end
    
    subgraph "Other CI Systems"
        Appveyor["appveyor.yml\nWindows builds"]
        Travis["travis.yml\nSpecial architectures"]
        TravisScript["travis-script\nTravis build script"]
        TravisExtract["travis-extract-var.sh\nEnvironment variable script"]
    end
    
    CI --> TCC
    CI --> Linter
    CI --> CodeAnalysis
    CI --> CoverityScan
    CI --> Muon
    CI --> Labeler
    CI --> TreeSitter
    
    Travis --> TravisScript
    Travis --> TravisExtract
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/tcc.yml](), [.github/workflows/linter.yml](), [.github/workflows/code-analysis.yml](), [.github/workflows/coverity-scan.yml](), [.github/workflows/muon.yml](), [.github/workflows/labeler.yml](), [.github/workflows/rzshell-treesitter-tests.yml](), [.appveyor.yml](), [.travis.yml](), [travis-script](), [travis-extract-var.sh]()

## Pipeline Components and Code Structure

The CI/CD pipeline interacts with several components of the Rizin codebase:

1. **Build System**: Uses Meson to configure and build Rizin
2. **Testing Framework**: Uses rz-test to run tests against the built binaries
3. **Package Generation**: Creates distribution packages for various platforms
4. **Code Analysis**: Integrates with static analysis tools

```mermaid
flowchart LR
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions"]
        AV["AppVeyor"]
        TR["Travis CI"]
    end
    
    subgraph "Build System"
        Meson["Meson Build System"]
        Ninja["Ninja Build Tool"]
        Generator["Code Generator"]
    end
    
    subgraph "Testing Framework"
        RzTest["rz-test Framework"]
        TestBins["Test Binaries"]
        TestCases["Test Cases"]
    end
    
    subgraph "Analysis Tools"
        CodeQL["GitHub CodeQL"]
        Coverity["Coverity Scan"]
        ClangFormat["Clang Format"]
        Linters["Other Linters"]
    end
    
    GHA --> Meson
    AV --> Meson
    TR --> Meson
    
    Meson --> Ninja
    Ninja --> Generator
    
    GHA --> RzTest
    AV --> RzTest
    
    RzTest --> TestBins
    RzTest --> TestCases
    
    GHA --> CodeQL
    GHA --> Coverity
    GHA --> ClangFormat
    GHA --> Linters
```

Sources: [.github/workflows/ci.yml:186-215](), [.github/workflows/ci.yml:245-300]()

## CI/CD Environment Variables

The CI/CD pipeline uses numerous environment variables to control build and test behavior:

| Variable | Purpose |
|----------|---------|
| `CC` | Compiler to use (gcc/clang) |
| `CFLAGS` | C compiler flags |
| `ASAN` | Enable Address Sanitizer |
| `ASAN_OPTIONS` | Address Sanitizer options |
| `RZ_TESTS_DISABLE` | Disable tests (Travis CI) |
| `PATH` | Modified to include installed binaries |
| `LD_LIBRARY_PATH` | Path to find libraries |
| `PKG_CONFIG_PATH` | Path to find pkg-config files |

Sources: [.github/workflows/ci.yml:229-230](), [.github/workflows/ci.yml:262-264](), [travis-script:14-31]()

## Conclusion

Rizin's CI/CD pipeline is a comprehensive system that ensures the codebase remains functional across multiple platforms, architectures, and build configurations. It automates building, testing, analysis, and packaging, which are essential for maintaining software quality in a complex cross-platform project like Rizin. The pipeline is designed to catch issues early in the development process and facilitate the release of stable versions to users.