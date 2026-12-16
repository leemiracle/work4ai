<!-- source: DeepWiki mcp.deepwiki.com · repo steveicarus/iverilog · page 6 Utility Systems · fetched 2026-11-19 -->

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

