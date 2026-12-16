# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [pngs/Screenshot1.png](pngs/Screenshot1.png)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

`x64dbg_ext` is a Rust dynamic library plugin (`ext.dp64`) designed to extend `x64dbg` with advanced debugging capabilities inspired by modern debugging frameworks like GEF and `pwndbg` [README.md:1-6](). It introduces recursive memory dereferencing (telescope), CPU emulation via Unicorn to trace execution paths, and comprehensive context printing (`[README.md:1-19]`). 

As a parent page, this document provides a high-level architectural summary of the plugin. Detailed instructions and reference materials are maintained in the child pages:
- For build and installation instructions, see [Getting Started: Build and Install](#1.1).
- For command usage and syntax details, see [User Commands Reference](#1.2).

---

## Architectural Overview

The plugin operates as an FFI bridge between Rust and the native x64dbg SDK (`x64dbg_sdk_sys`). During initialization (`pluginit`) and setup (`plugsetup`), it registers custom debugger commands and callbacks (`[src/lib.rs:21-52]()`). When executed, these commands invoke specialized analysis engines built on top of robust third-party crates like `iced-x86` for disassembly and `unicorn-engine` for CPU emulation (`[Cargo.toml:12-13]()`).

### System Architecture

```mermaid
graph TD
    subgraph "x64dbg Environment"
        A["x64dbg GUI / Core"] -->|Loads| B["ext.dp64 (x64dbg_ext.dll)"]
    end

    subgraph "Plugin Entry & Lifecycle"
        B --> C["pluginit / plugsetup [src/lib.rs:21-34]()"]
        C -->|Registers Commands| D["cb_telescope / cb_unicorn / cb_context [src/lib.rs:35-45]()"]
        C -->|Registers Callbacks| E["cb_stepped [src/lib.rs:47-51]()"]
    end

    subgraph "Analysis Engines"
        D -->|Telescope Engine| F["Recursive Memory Dereferencing [src/lib.rs:96]()"]
        D -->|Unicorn Engine| G["CPU Emulation & Tracing [src/lib.rs:131]()"]
        E -->|Context Engine| H["print_context [src/lib.rs:55]()"]
    end

    Sources: [src/lib.rs:21-55]() [Cargo.toml:12-13]()
```

---

## Command Registration and Control Flow

The plugin translates native x64dbg command invocations into Rust function handlers via the FFI layer. The main command dispatcher parses argument vectors (`argc`, `argsv`) and routes them to the appropriate subsystem:
- `telescope` / `tele`: Recursively resolves pointers, symbols, modules, and strings.
- `unicorn` / `uni`: Emulates code execution from a given address.
- `context` / `ctx`: Prints a unified view comprising register states, stack telescope output, and emulated instruction traces.

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Concept"
        NL1["Plugin Initialization"]
        NL2["Telescope Command"]
        NL3["Unicorn Emulation"]
        NL4["Step Callback"]
    end

    subgraph "Code Entity Space"
        CE1["pluginit() [src/lib.rs:21]()"]
        CE2["cb_telescope() [src/lib.rs:58]()"]
        CE3["cb_unicorn() [src/lib.rs:100]()"]
        CE4["cb_stepped() [src/lib.rs:54]()"]
    end

    NL1 ==> CE1
    NL2 ==> CE2
    NL3 ==> CE3
    NL4 ==> CE4

    Sources: [src/lib.rs:21-100]()
```

---

## Child Pages

- [Getting Started: Build and Install](#1.1) — Details the Rust toolchain requirements (`1.64+`), `LIBCLANG_PATH` configuration for `bindgen`, release builds, and the `PluginDevHelper` symbolic link workflow (`[README.md:24-47]()`).
- [User Commands Reference](#1.2) — Documents argument parsing, command usage, and HTML log window output for `telescope`, `unicorn`, and `context` (`[README.md:12-22]`, `[src/lib.rs:58-138]()`).

Sources: [README.md:1-47]() [src/lib.rs:21-138]()

---

# Page: Getting Started: Build and Install

# Getting Started: Build and Install

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



## Purpose and Scope
This document details the build prerequisites, compilation steps, installation procedures, and hot-reload development workflows for `x64dbg_ext`. The plugin is implemented as a Rust dynamic library (`dylib`) that extends x64dbg with advanced inspection capabilities like recursive memory telescope, Unicorn-based emulation, and context displays [README.md:1-5, Cargo.toml:6-7]().

---

## Prerequisites and Toolchain Setup
Building `x64dbg_ext` requires a modern Rust toolchain and LLVM's `libclang` to support `bindgen` bindings generation used by the x64dbg SDK integration layer.

* **Rust Toolchain:** Version 1.64.0 or a contemporary beta release is required. Toolchains can be managed via `rustup` [README.md:26]().
* **LLVM/Clang:** `libclang` must be installed on the host system, and the environment variable `LIBCLANG_PATH` must point to its `bin` directory [README.md:28-31]().

```mermaid
graph TD
    A["HostEnvironment"] -->|InstallRustup| B["RustBetaToolchain"]
    A -->|InstallLLVM| C["LLVMClangBin"]
    C -->|SetEnvVar| D["LIBCLANG_PATH"]
    B -->|BuildDependency| E["CargoBuildRelease"]
    D -->|BindgenProcessing| E
```
Sources: [README.md:26-33](), [Cargo.toml:11-14]()

---

## Compilation
The package is configured in `Cargo.toml` with `crate-type = ["dylib"]` to output a shared library compatible with the x64dbg plugin architecture [Cargo.toml:6-7](). 

To build an optimized release binary of the plugin (`x64dbg_ext.dll`), execute the following commands in the repository root [README.md:32]():

```bash
set LIBCLANG_PATH=C:\Program Files\LLVM\bin
rustup run beta cargo build --release
```

Sources: [README.md:24-33](), [Cargo.toml:1-14]()

---

## Installation
Once compilation completes successfully, the resulting dynamic library must be transferred to the target x64dbg installation directory [README.md:8-10]().

1. Locate the compiled artifact at `target/release/x64dbg_ext.dll`.
2. Copy the file into the x64dbg `plugins` directory.
3. Rename the file from `x64dbg_ext.dll` to `ext.dp64` so that the x64dbg debugger recognizes it as a valid 64-bit plugin [README.md:10]().

Sources: [README.md:8-10]()

---

## Development and Hot-Reload Workflow
For active development, copying files manually after every compilation step is inefficient. The repository supports a hot-reload workflow utilizing NTFS symbolic links (`mklink`) combined with [PluginDevHelper](https://github.com/x64dbg/PluginDevHelper) utilities (`PluginDevServer.exe` and `PluginDevBuildTool.exe`) [README.md:35-46]().

```mermaid
graph TD
    A["PluginDevServerExe"] -->|Monitors| B["X64DbgPluginsExtDp64"]
    B -->|NtfsSymbolicLink| C["TargetReleaseX64dbgExtDll"]
    D["PluginDevBuildToolUnload"] -->|UnloadsPlugin| E["X64DbgProcess"]
    F["CargoBuildRelease"] -->|UpdatesBinary| C
    G["PluginDevBuildToolReload"] -->|ReloadsPlugin| E
```

### Setup and Execution Steps
1. Build and configure the `PluginDevHelper` utility suite [README.md:37]().
2. Establish an NTFS symbolic link pointing the x64dbg plugin directory to the local cargo build target [README.md:40]():
   ```cmd
   mklink target\release\x64dbg_ext.dll <x64dbg plugins>\ext.dp64
   ```
3. Start the development server process [README.md:41]():
   ```cmd
   PluginDevServer.exe
   ```
4. To update the plugin during an active debugging session, execute the unload-build-reload sequence [README.md:43-45]():
   ```cmd
   PluginDevBuildTool.exe unload <x64dbg plugins>\ext.dp64
   cargo build --release
   PluginDevBuildTool.exe reload <x64dbg plugins>\ext.dp64
   ```

Sources: [README.md:35-46]()

---

# Page: User Commands Reference

# User Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pngs/Screenshot1.png](pngs/Screenshot1.png)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This section documents the user-facing commands exposed by the `x64dbg_ext` plugin through the x64dbg command line interface. The plugin parses and routes commands inside `src/lib.rs`, mapping user inputs to underlying execution engines such as recursive memory dereferencing (`telescope`), Unicorn-backed emulation (`unicorn`), and integrated context inspection (`context`). 

---

## Command Registration and Routing Lifecycle

During plugin initialization (`plugsetup`), `x64dbg_ext` registers command aliases with x64dbg using `_plugin_registercommand` [src/lib.rs:34-45](). Each command registers both a full name and a shorthand alias (e.g., `telescope` and `tele`). When a user enters a command in x64dbg, the registered C-compatible callback functions (`cb_telescope`, `cb_unicorn`, and `cb_context`) parse the argument vector (`argsv`) and invoke the corresponding Rust engine logic.

```mermaid
graph TD
    UserCommand["User CLI Input"] --> RegCheck{"Command Router"}
    RegCheck -->|"telescope / tele"| CB_Tele["cb_telescope src/lib.rs:58"]
    RegCheck -->|"unicorn / uni"| CB_Uni["cb_unicorn src/lib.rs:100"]
    RegCheck -->|"context / ctx"| CB_Ctx["cb_context src/lib.rs:135"]
    
    CB_Tele --> ParseTele["common::c_char_to_val"] --> RunTele["telescope::telescope"]
    CB_Uni --> ParseUni["common::c_char_to_val"] --> RunUni["unicorn::unicorn"]
    CB_Ctx --> RunCtx["common::print_context"]
```
*Figure 1.2.1: Command routing data flow from user CLI input to engine functions.*

Sources: `src/lib.rs:34-52`, `src/lib.rs:58-138`

---

## Telescope Command (`telescope` / `tele`)

The `telescope` command (and its alias `tele`) performs recursive symbolic memory dereferencing starting from a given target address.

### Usage and Syntax
```text
telescope {address}[,size in hex][,recursion count]
tele {address}[,size in hex][,recursion count]
```

### Argument Parsing Implementation
The `cb_telescope` function parses up to three arguments:
1. **`address`** (mandatory): Evaluated using `common::c_char_to_val` [src/lib.rs:73](). If the address resolves to `0`, execution aborts with an `"Invalid address"` log message [src/lib.rs:74-77]().
2. **`size`** (optional): Specifies the number of entries to display. Defaults to `0x10` if omitted or unparsed [src/lib.rs:78-84]().
3. **`recursion_count`** (optional): Specifies pointer chasing depth. Defaults to `8` if omitted [src/lib.rs:85-91]().

Once parsed, it invokes `telescope::telescope(addr, sz, recursion_count)` [src/lib.rs:96](). If fewer than two arguments are provided, usage instructions are printed to the x64dbg log [src/lib.rs:62-68]().

Sources: `src/lib.rs:58-98`

---

## Unicorn Command (`unicorn` / `uni`)

The `unicorn` command (and alias `uni`) executes Unicorn CPU emulation starting at a specified address and trace block size.

### Usage and Syntax
```text
unicorn {address},[size]
uni {address},[size]
```

### Argument Parsing Implementation
The `cb_unicorn` function processes incoming parameters:
1. **`address`** (mandatory): Extracted via `common::c_char_to_val` [src/lib.rs:115](). Aborts if `addr == 0` [src/lib.rs:116-119]().
2. **`size`** (optional): Line count or region size for emulation. Defaults to `0x10` [src/lib.rs:120-126]().

It then delegates execution to `unicorn::unicorn(addr, sz)` [src/lib.rs:131](). If argument count is below 2, usage text is written to the log console [src/lib.rs:104-110]().

Sources: `src/lib.rs:100-133`

---

## Context Command (`context` / `ctx`)

The `context` command (and alias `ctx`) renders a consolidated debugging view inside the x64dbg log window, substituting the default linear disassembly view with an emulated execution trace (`unicorn`) and a telescope dereference view of the stack pointer [README.md:18]().

### Usage and Syntax
```text
context
ctx
```

### Execution Flow
The `cb_context` handler takes no arguments and directly invokes `common::print_context()` [src/lib.rs:135-138](). Additionally, the `CBTYPE_CB_STEPPED` debugger callback registers `cb_stepped` during `plugsetup`, which automatically triggers `common::print_context()` upon every single-step event (`CBTYPE_CB_STEPPED`) [src/lib.rs:47-56]().

Sources: `src/lib.rs:43-56`, `src/lib.rs:135-138`

---

## Log Output and HTML Rendering Interface

The plugin renders complex outputs (such as color-coded memory references, hyperlinks, and instruction traces) directly into x64dbg's log tab using HTML formatting [README.md:51](). 

### Visual Overview
The composite output of the `context` command combines register states, emulated instruction sequences, and stack telescope dumps into the log panel:

```text
+------------------------------------------------------------------+
| x64dbg Log Window (HTML Mode)                                    |
+------------------------------------------------------------------+
| Registers: RAX=... RBX=... RSP=... RIP=...                       |
| Emulated Instructions (Unicorn Engine):                          |
|   0x00007FF7... | mov rcx, [rsp+8] | RAX=0000...                 |
| Stack Telescope:                                                 |
|   0x00000033... -> 0x00007FFB... (ntdll.LdrInitializeThunk)      |
+------------------------------------------------------------------+
```

As captured in `pngs/Screenshot1.png`, the UI layout leverages x64dbg's built-in HTML parsing features within the Log window to present rich, interactive debugging traces [README.md:20-22, README.md:51]().

Sources: `README.md:18-22`, `README.md:51()`, `pngs/Screenshot1.png`

---

# Page: Plugin Core

# Plugin Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common.rs](src/common.rs)
- [src/lib.rs](src/lib.rs)

</details>



This page provides a high-level overview of the `x64dbg_ext` plugin lifecycle, shared infrastructure, FFI integration, and utility systems. The plugin acts as a native dynamic library (`ext.dp64`) loaded by x64dbg, bridging core debugger events into Rust data structures and custom HTML output tabs.

For deeper technical implementations, refer to the child pages:
- Plugin Lifecycle and Command Registration: See [#2.1]()
- x64dbg SDK FFI Wrapper: See [#2.2]()
- Common Utilities and Logging: See [#2.3]()
- Color and HTML Output Rendering: See [#2.4]()

---

## 2.1 Plugin Lifecycle and Command Registration

The plugin core exports standard C-compatible entry points required by the x64dbg plugin architecture [src/lib.rs:20-52](). During initialization (`pluginit`), the plugin sets up metadata, configures SDK version requirements, and initializes global state and color themes [src/lib.rs:21-31](). 

During setup (`plugsetup`), user commands such as `telescope` (aliased to `tele`), `unicorn` (`uni`), and `context` (`ctx`) are registered with the debugger instance using `_plugin_registercommand` [src/lib.rs:34-45](). Additionally, step callbacks (`CBTYPE_CB_STEPPED`) are hooked to automatically trigger register and stack context updates upon single-stepping [src/lib.rs:47-56]().

### Title: Plugin Lifecycle Flow
```mermaid
graph TD
    A[PluginLoad] --> B[pluginit]
    B -->|Configure SDK & Init Colors| C[plugsetup]
    C -->|Register Commands tele/uni/ctx| D[CommandExecution]
    C -->|Register CBTYPE_CB_STEPPED| E[cb_stepped]
    E -->|Invoke print_context| F[OutputHtmlLog]
    G[Unload] --> H[plugstop]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/lib.rs:20-142]()*

For detailed information on plugin exports, `PLUGIN_HANDLE` management, and callback handling, see [Plugin Lifecycle and Command Registration](#2.1).

---

## 2.2 x64dbg SDK FFI Wrapper

Interfacing with the underlying x64dbg debugger requires raw Foreign Function Interface (FFI) bindings generated via `x64dbg_sdk_sys` [src/common.rs:10](). To maintain memory safety and clean idioms throughout the codebase, safe Rust abstractions wrap raw SDK functions such as `DbgEval`, `DbgMemRead`, `DbgGetRegDumpEx`, and setting lookups.

These wrappers isolate unsafe pointer arithmetic and raw C string conversions, exposing clean Rust primitives, tuples, and structs to the telescope, emulation, and UI rendering layers.

### Title: FFI Wrapper Integration Architecture
```mermaid
graph TD
    subcode[Rust Ext Code] --> uw[unsafe_wrapper.rs]
    uw --> sys[x64dbg_sdk_sys Bindgen]
    sys --> dbg[x64dbg Core SDK APIs]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/common.rs:1-15](), [src/lib.rs:12-15]()*

For detailed descriptions of safe wrappers over evaluation, memory reading, register dumps, and logging exports, see [x64dbg SDK FFI Wrapper](#2.2).

---

## 2.3 Common Utilities and Logging

Shared infrastructure includes logging macros (`logprintln!`, `logprint!`, `lograw!`, and `dbs!`) that route formatted output directly to x64dbg's HTML log window [src/common.rs:16-42](). 

Helper routines parse hexadecimal inputs or evaluate dynamic expressions via `from_hex_or_eval` [src/common.rs:50-64](). Context printing utilities (`print_regs`, `print_stack`, `print_emu`, and `print_context`) aggregate register states, emulated blocks, and stack dereferences into a cohesive debugging view [src/common.rs:71-139](), while `get_label` resolves symbol information relative to a given address [src/common.rs:141-154]().

### Title: Utility and Logging Subsystems
```mermaid
graph TD
    sub[common.rs Utilities] --> mac[logprintln / lograw macros]
    sub --> hex[from_hex_or_eval]
    sub --> ctx[print_context]
    ctx --> pr[print_regs]
    ctx --> ps[print_stack]
    ctx --> pe[print_emu]
    sub --> lbl[get_label]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/common.rs:16-154]()*

For complete details on macro definitions, string helpers, and formatting utilities, see [Common Utilities and Logging](#2.3).

---

## 2.4 Color and HTML Output Rendering

The plugin leverages custom color settings retrieved from x64dbg's configuration interface (`CustomColorN`) to style its HTML log output [src/colors.rs](). Global color tables (`COLORS_CUSTOM`, `COLORS_COMMENT`) manage theme consistency.

The HTML anchor helper function `a()` formats text tags embedded with `x64dbg://` custom protocol links, enabling interactive navigation directly inside the debugger's log view.

### Title: Color and HTML Rendering Pipeline
```mermaid
graph TD
    cfg[x64dbg CustomColorN Settings] --> init[colors::init_colors]
    init --> globals[COLORS_CUSTOM / COLORS_COMMENT]
    globals --> helper[colors::a HTML Anchor Helper]
    helper --> output[x64dbg HTML Log Window]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/colors.rs](), [src/common.rs:96-101]*

For information on custom color mapping and HTML anchor generation, see [Color and HTML Output Rendering](#2.4).

---

# Page: Plugin Lifecycle and Command Registration

# Plugin Lifecycle and Command Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This page documents the core plugin lifecycle and command registration mechanisms of the `x64dbg_ext` library (`ext.dp64`). It details the FFI entry points exported to the x64dbg debugger (`pluginit`, `plugsetup`, and `plugstop`), management of the global `PLUGIN_HANDLE`, command routing via `_plugin_registercommand`, and event callback integration via `_plugin_registercallback` for debugger stepping events.

---

## Plugin FFI Export Lifecycle

The plugin exposes standard C-compatible FFI functions expected by x64dbg's plugin loader. These exports manage initialization, configuration setup, and cleanup when the plugin is loaded or unloaded.

### `pluginit`
The `pluginit` function is called immediately after the DLL is loaded by x64dbg. It receives a mutable pointer to `PLUG_INITSTRUCT`, where it sets the plugin version, SDK version, and copies the plugin name string (`src/lib.rs:20-31]`). It also initializes the color configuration subsystem (`src/lib.rs:27-28]`) and logs a successful initialization message (`src/lib.rs:29]`).

### `plugsetup`
The `plugsetup` function is invoked after initialization when the debugger is ready to register user commands and event callbacks (`src/lib.rs:34-52]`). It registers all user-facing command aliases for telescope, unicorn emulation, and context printing, and hooks into debugger stepping notifications (`src/lib.rs:35-51]`).

### `plugstop`
The `plugstop` function is exported with the `stdcall` calling convention (`pub extern "stdcall" fn plugstop() -> bool`) to handle plugin unloading and cleanup procedures (`src/lib.rs:140-142]`).

```mermaid
title "Plugin Lifecycle FFI Flow"
graph TD
    A["x64dbg Loader"] -->|Calls FFI| B["pluginit(init: *mut PLUG_INITSTRUCT)"]
    B -->|Sets version & name| C["colors::init_colors()"]
    C -->|Stores handle| D["PLUGIN_HANDLE"]
    A -->|Ready State| E["plugsetup(setup_struct: *const PLUG_SETUPSTRUCT)"]
    E -->|Registers commands| F["_plugin_registercommand()"]
    E -->|Registers callbacks| G["_plugin_registercallback()"]
    A -->|Unload DLL| H["plugstop()"]

    subtype A,B,C,D,E,F,G,H safe
```
Sources: [src/lib.rs:20-52](), [src/lib.rs:140-142]()

---

## Global State and `PLUGIN_HANDLE`

The plugin maintains module-level static mutable state to store the unique plugin identifier assigned by x64dbg during initialization (`src/lib.rs:17-18]`). 

* `PLUGIN_HANDLE`: An `i32` value initialized to `0` and populated inside `pluginit` via `(*init).pluginHandle` (`src/lib.rs:17]`, `src/lib.rs:26]`). This handle is required when registering commands and callbacks with the x64dbg SDK (`src/lib.rs:35-51]`).
* `NAME`: A string slice (`&str`) defining the display name of the plugin (`"Dbg expy"`, `src/lib.rs:18]`).

Sources: [src/lib.rs:17-26]()

---

## Command Registration and Dispatch

During `plugsetup`, the plugin maps command strings to internal callback functions using the x64dbg SDK export `_plugin_registercommand` (`src/lib.rs:34-52]`).

### Registered Commands
* **Telescope**: Registered under `telescope` and `tele` aliases, invoking `cb_telescope` (`src/lib.rs:35-37]`). Parses arguments for address, memory size, and recursion count before calling `telescope::telescope` (`src/lib.rs:58-98]`).
* **Unicorn**: Registered under `unicorn` and `uni` aliases, invoking `cb_unicorn` (`src/lib.rs:39-41]`). Parses arguments for address and size before invoking `unicorn::unicorn` (`src/lib.rs:100-133]`).
* **Context**: Registered under `context` and `ctx` aliases, invoking `cb_context` (`src/lib.rs:43-45]`). Triggers register and stack context displays via `common::print_context()` (`src/lib.rs:135-138]`).

```mermaid
title "Command Dispatch Architecture"
graph TD
    U["User Input in x64dbg Console"] -->|Evaluates command| R["_plugin_registercommand()"]
    R -->|Routes 'tele' / 'telescope'| T["cb_telescope(argc, argsv)"]
    R -->|Routes 'uni' / 'unicorn'| V["cb_unicorn(argc, argsv)"]
    R -->|Routes 'ctx' / 'context'| W["cb_context(argc, argsv)"]
    T -->|Extracts args & calls| X["telescope::telescope()"]
    V -->|Extracts args & calls| Y["unicorn::unicorn()"]
    W -->|Calls| Z["common::print_context()"]

    subtype U,R,T,V,W,X,Y,Z code
```
Sources: [src/lib.rs:34-138]()

---

## Stepping Callback Integration

The plugin registers for debugger notification events to automatically display processor and stack state changes during single-step debugging (`src/lib.rs:47-51]`).

### `CBTYPE_CB_STEPPED` Callback
Using `_plugin_registercallback`, the plugin binds `CBTYPE_CB_STEPPED` to the internal `cb_stepped` function (`src/lib.rs:47-51]`). Whenever the debugger completes a single-step operation, x64dbg invokes `cb_stepped`, which directly delegates to `common::print_context()` to print updated register states and stack info to the log window (`src/lib.rs:54-56]`).

Sources: [src/lib.rs:47-56]()

---

# Page: x64dbg SDK FFI Wrapper

# x64dbg SDK FFI Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [src/common/unsafe_wrapper.rs](src/common/unsafe_wrapper.rs)

</details>



The scope of this page covers `src/common/unsafe_wrapper.rs`, which provides safe, idiomatic Rust abstractions over the raw foreign function interface (FFI) bindings generated by `x64dbg_sdk_sys` [src/common/unsafe_wrapper.rs:1-157](). It bridges native x64dbg C APIs—such as memory reads, expression evaluation, register dumps, and logging exports—into memory-safe Rust functions that handle buffer allocations, null-termination, and string conversions.

---

## 1. FFI Architecture and Safety Boundaries

The `x64dbg_ext` plugin interacts with the x64dbg debugger core via raw exported C functions. Because these C functions expect raw pointers, fixed-size C buffers, and manual error checking, `src/common/unsafe_wrapper.rs` encapsulates these unsafe calls inside controlled Rust functions. 

The following diagram illustrates how natural debugger concepts map to the underlying FFI code entities:

```mermaid
graph TD
    UserConcept[""Expression Evaluation""] --> FFIEntity1[""DbgEval (x64dbg_sdk_sys)""]
    UserConcept2[""Memory Inspection""] --> FFIEntity2[""DbgMemRead (x64dbg_sdk_sys)""]
    UserConcept3[""Register Context""] --> FFIEntity3[""DbgGetRegDumpEx (x64dbg_sdk_sys)""]
    
    FFIEntity1 --> Wrapper1[""dbg_eval(s: &str)""]
    FFIEntity2 --> Wrapper2[""dbg_mem_read(addr, sz)""]
    FFIEntity3 --> Wrapper3[""dbg_get_regs()""]

    Wrapper1 --> SafeRust[""Safe Rust Plugin Engine""]
    Wrapper2 --> SafeRust
    Wrapper3 --> SafeRust
```

Sources: `[src/common/unsafe_wrapper.rs:47-56]()`, `[src/common/unsafe_wrapper.rs:124-134]`, `[src/common/unsafe_wrapper.rs:136-150]()`

---

## 2. Memory Operations and Expression Evaluation

To inspect target process memory and evaluate expressions (like register arithmetic or symbol lookups), the wrapper implements safe interfaces over `DbgEval` and `DbgMemRead`.

* `dbg_eval(s: &str) -> (bool, usize)`: Converts the input string into a null-terminated `CString` and invokes `DbgEval`. It returns a tuple containing a boolean success flag and the resulting `usize` value [src/common/unsafe_wrapper.rs:47-56]().
* `dbg_mem_read(addr: usize, sz: usize) -> (bool, Vec<u8>)`: Allocates a `Vec<u8>` of size `sz` and passes its mutable pointer to `DbgMemRead`. It returns the success status and the populated buffer [src/common/unsafe_wrapper.rs:124-134]().
* `dbg_mem_read_ptr(addr: usize) -> (bool, usize)`: A specialized pointer-sized wrapper over `DbgMemRead` that reads exactly `sizeof(usize)` bytes from `addr` [src/common/unsafe_wrapper.rs:112-122]().

Sources: `[src/common/unsafe_wrapper.rs:47-56]()`, `[src/common/unsafe_wrapper.rs:112-134]()`

---

## 3. Symbol, String, and Module Resolution

Address introspection requires querying x64dbg for labels, module names, sections, and strings. The wrapper functions manage fixed-size C buffers internally and convert successful C string pointers into owned Rust `String` objects using `CStr::from_ptr` and `to_string_lossy`.

```mermaid
graph TD
    InputAddr[""Target Address (duint)""] --> CallLabel[""dbg_get_label_at""]
    InputAddr --> CallMod[""dbg_get_module_at""]
    InputAddr --> CallStr[""dbg_get_string_at""]
    InputAddr --> CallSec[""dbg_funcs_section_from_addr""]

    CallLabel --> SysLabel[""DbgGetLabelAt""]
    CallMod --> SysMod[""DbgGetModuleAt""]
    CallStr --> SysStr[""DbgGetStringAt""]
    CallSec --> SysSec[""DbgFunctions().SectionFromAddr""]

    SysLabel --> Convert[""CStr::from_ptr & lossy conversion""]
    SysMod --> Convert
    SysStr --> Convert
    SysSec --> Convert

    Convert --> OutputString[""Owned Rust String""]
```

Sources: `[src/common/unsafe_wrapper.rs:58-105]()`

Key helper functions in this category include:
* `dbg_get_string_at(addr: usize) -> String` [src/common/unsafe_wrapper.rs:58-67]()
* `dbg_get_module_at(addr: usize) -> String` [src/common/unsafe_wrapper.rs:69-78]()
* `dbg_get_label_at(addr: usize, reg: SEGMENTREG) -> String` [src/common/unsafe_wrapper.rs:80-90]()
* `dbg_funcs_section_from_addr(addr: usize) -> String` [src/common/unsafe_wrapper.rs:92-105]()

Sources: `[src/common/unsafe_wrapper.rs:58-105]()`

---

## 4. Register Context and Settings Retrieval

The wrapper handles complex structure initialization for thread and register dumps, ensuring proper memory layouts when interfacing with the C SDK.

* `dbg_get_regs() -> REGDUMP`: Initialized via `std::mem::zeroed()`, this function calls `DbgGetRegDumpEx` with the exact size of the `REGDUMP` struct. If the FFI call fails, it logs a warning via `logprintln!` and returns the zeroed or partially filled struct [src/common/unsafe_wrapper.rs:136-150]().
* `dbg_get_thread_id() -> u32`: Fetches the current active thread ID via `DbgGetThreadId` [src/common/unsafe_wrapper.rs:152-154]().
* `dbg_get_teb_address(id: u32) -> usize`: Queries the Thread Environment Block (TEB) address for a given thread ID using `DbgGetTebAddress` [src/common/unsafe_wrapper.rs:155-157]().
* `brdg_setting_get(section: &str, name: &str) -> String`: Queries x64dbg configuration settings using `BridgeSettingGet` with pre-allocated buffers bounded by `MAX_SETTING_SIZE` [src/common/unsafe_wrapper.rs:29-45]().

Sources: `[src/common/unsafe_wrapper.rs:29-45]`, `[src/common/unsafe_wrapper.rs:136-157]()`

---

## 5. Logging and GUI Utilities

Output generation and log redirection are exposed through safe wrappers that append null-terminators to Rust string slices before invoking x64dbg's logging and GUI routines.

* `plg_logputs(s: &str)`: Appends a null-terminator and invokes `_plugin_logputs` [src/common/unsafe_wrapper.rs:14-17]().
* `plg_logprintf(s: &str)`: Formats and sends string output via `_plugin_logprintf` [src/common/unsafe_wrapper.rs:19-22]().
* `plg_lograw_html(s: &str)`: Sends raw HTML-formatted text to the log tab using `_plugin_lograw_html` [src/common/unsafe_wrapper.rs:24-27]().
* `gui_add_info_line(s: &str)`: Adds an information line to the GUI output using `GuiAddInfoLine` [src/common/unsafe_wrapper.rs:107-110]().

Sources: `[src/common/unsafe_wrapper.rs:14-27]`, `[src/common/unsafe_wrapper.rs:107-110]()`

---

# Page: Common Utilities and Logging

# Common Utilities and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common.rs](src/common.rs)
- [src/common/primitive.rs](src/common/primitive.rs)

</details>



## Purpose and Scope
This leaf wiki page documents the common utilities, logging macros, string primitive helpers, and debug context-printing routines located in `src/common.rs` and `src/common/primitive.rs`. These utilities form the core logging and parsing infrastructure used throughout `x64dbg_ext`, bridging Rust macros to x64dbg's native C FFI logging functions and simplifying address parsing, label lookup, and context rendering (`print_regs`, `print_stack`, `print_emu`, `print_context`).

---

## Logging Macros and C-String Helpers

The plugin defines several convenience macros and helpers to interface with x64dbg's HTML logging facilities and C string conversions.

- `logprintln!`: Formats strings and prints them with a trailing newline via `plg_logputs` [src/common.rs:16-21]().
- `logprint!`: Formats strings and prints them without a trailing newline via `plg_logprintf` [src/common.rs:23-28]().
- `lograw!`: Formats strings and prints raw HTML data to the log window via `plg_lograw_html` [src/common.rs:30-35]().
- `dbs!`: Appends a null-terminator (`\0`) to a string literal and converts it to a raw C-string pointer (`*const c_char`), useful for passing static strings to x64dbg SDK functions [src/common.rs:37-42]().

### Primitive String Helpers
Located in `src/common/primitive.rs`, helpers convert safely between raw pointers and Rust strings:
- `c_char_to_string`: Safely wraps `CStr::from_ptr` to convert a raw C string pointer into an owned `String` [src/common/primitive.rs:4-11]().
- `vec_to_string`: Converts a byte vector into a lossy UTF-8 string [src/common/primitive.rs:13-16]().
- `str_to_vec`: Appends a null terminator to a Rust string slice, preparing it for FFI consumption as a C-style string [src/common/primitive.rs:18-22]().

```
+-----------------------------------+
|            Rust Code              |
+-----------------------------------+
  |               |               |
  | logprintln!   | dbs!          | str_to_vec()
  v               v               v
+-----------------------------------+
|       src/common.rs               |
|  - plg_logputs()                  |
|  - c_char_to_val()                |
+-----------------------------------+
  |
  v
+-----------------------------------+
|      x64dbg SDK FFI               |
+-----------------------------------+
```

*Figure 1: Logging macro and primitive string data flow to FFI.*

Sources: `src/common.rs`, `src/common/primitive.rs`

---

## Address Resolution and Hex Parsing

To accept user inputs that can be specified either as hexadecimal offsets or symbolic expressions, `src/common.rs` provides parsing helpers:

- `from_hex`: Strips optional `0x` prefixes and parses a hexadecimal string slice into a `usize` via `usize::from_str_radix` [src/common.rs:44-48]().
- `from_hex_or_eval`: Attempts to parse a string using `from_hex`. If parsing fails, it falls back to evaluating the expression through `uw::dbg_eval` [src/common.rs:50-64]().
- `c_char_to_val`: Converts a raw `*const c_char` argument into a Rust string and evaluates it to a `usize` address via `from_hex_or_eval` [src/common.rs:66-69]().

```
+-------------------+
|  Input String     |
+-------------------+
          |
          v
  from_hex(s) --> [Success?] --Yes--> [Return usize]
          | No
          v
  uw::dbg_eval(s) --> [Resolved Address]
```

*Figure 2: Address evaluation flow in `from_hex_or_eval`.*

Sources: `src/common.rs`

---

## Label Resolution

The `get_label` function performs backward searching from an address to locate nearby symbolic labels with an offset [src/common.rs:141-154]().

- It scans backwards up to `0x2000` bytes (`addr - i`) calling `uw::dbg_get_label_at` with `SEGMENTREG_SEG_DEFAULT` [src/common.rs:144-145]().
- If a non-empty label is found at an offset (`i != 0`), it appends a hexadecimal offset indicator (e.g., `+010`) to the label name [src/common.rs:146-151]().

Sources: `src/common.rs`

---

## Context and State Rendering

The plugin renders comprehensive debugging contexts to the x64dbg log window by combining register dumps, unicorn emulation, and stack telescope views [src/common.rs:123-139]().

| Function Name | Description | Key Subroutine Calls |
| :--- | :--- | :--- |
| `print_regs` | Fetches register context via `uw::dbg_get_regs()`, iterates over general-purpose registers (`rax` through `rip`), and renders telescope lines for each [src/common.rs:71-103]() | `telescope::telescope_line`, `lograw!` |
| `print_stack` | Evaluates the `rsp` register and runs a 10-line telescope stack dump [src/common.rs:105-112]() | `uw::dbg_eval`, `telescope::telescope` |
| `print_emu` | Evaluates the `rip` register and runs a 15-instruction Unicorn emulation trace [src/common.rs:114-121]() | `uw::dbg_eval`, `unicorn::unicorn` |
| `print_context` | Orchestrates a full debugger context snapshot: registers, emulated instructions, and stack view [src/common.rs:123-139]() | `print_regs`, `print_emu`, `print_stack` |

```
+-------------------------------------------------------+
|                    print_context()                    |
+-------------------------------------------------------+
          |                  |                 |
          v                  v                 v
    print_regs()       print_emu()      print_stack()
          |                  |                 |
          v                  v                 v
   - uw::dbg_get_regs  - uw::dbg_eval("rip")  - uw::dbg_eval("rsp")
   - telescope_line()  - unicorn::unicorn()   - telescope::telescope()
```

*Figure 3: Context rendering hierarchy.*

Sources: `src/common.rs`

---

# Page: Color and HTML Output Rendering

# Color and HTML Output Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/colors.rs](src/colors.rs)

</details>



## Purpose and Scope
This page covers the color management and HTML output rendering implementation located in `[src/colors.rs:1-61]()`. The subsystem interfaces with x64dbg's configuration settings to fetch user-defined theme colors (`CustomColorN`), stores them in global vectors, and provides helper utilities like `a()` to generate styled HTML fragments and interactive `x64dbg://` protocol links for the debugger's log window.

---

## 1. Color Configuration and Globals

The plugin maintains global state to cache x64dbg theme colors upon startup. This avoids repeated FFI bridge calls during high-frequency operations such as memory telescope rendering or command logging.

The global state consists of:
- `COLORS_CUSTOM`: A mutable vector of `String` instances storing specific custom theme colors queried from the debugger settings [src/colors.rs:14-14]().
- `COLORS_COMMENT`: A dedicated `String` storing the color designated for comments [src/colors.rs:15-15]().

### Initialization
The `init_colors` routine retrieves specific color settings from x64dbg via `brdg_setting_get` and populates the global arrays [src/colors.rs:34-47](). It queries standard configuration keys under the `"Colors"` section, such as `"CustomColor2"`, `"CustomColor4"`, through `"CustomColor12"`, and assigns `"CustomColor14"` as the comment color [src/colors.rs:35-46]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["InitializePluginColors"] --> B["QueryDebuggerSettings"]
      B --> C["StoreCustomPalette"]
    end
    subgraph "Code Entity Space"
      D["init_colors()"] --> E["brdg_setting_get()"]
      E --> F["COLORS_CUSTOM"]
      E --> G["COLORS_COMMENT"]
    end
    A --- D
    B --- E
    C --- F
    C --- G
```
Sources: `[src/colors.rs:34-47](), [src/common/unsafe_wrapper.rs:1-1]()`

---

## 2. Color Retrieval Functions

Once initialized, other modules consume the cached color values through accessor functions that return string slices (`&'static str`).

- `get_color(idx: usize)`: Fetches a custom color string by its index. If `idx` exceeds the length of `COLORS_CUSTOM`, it applies a modulo/wrapping fallback calculation using `COLORS_CUSTOM[(COLORS_CUSTOM.len() % idx)]` [src/colors.rs:49-57]().
- `get_color_comment()`: Returns a borrowed string slice of `COLORS_COMMENT` for rendering comments in output logs [src/colors.rs:59-61]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      H["RequestColorByIndex"] --> I["CheckBoundsOrFallback"]
      I --> J["ReturnColorStringSlice"]
    end
    subgraph "Code Entity Space"
      K["get_color(idx:usize)"] --> L["COLORS_CUSTOM.len()"]
      L --> M["COLORS_CUSTOM[idx]"]
    end
    H --- K
    I --- L
    J --- M
```
Sources: `[src/colors.rs:49-57]()`

---

## 3. HTML Output Rendering and Anchors

x64dbg's logging facilities support a subset of HTML markup within the log window. The `a()` helper function constructs HTML anchor tags styled with custom colors and hyperlinks [src/colors.rs:9-12]().

### The `a()` Anchor Helper
The function signature is:
```rust
pub fn a(text: &str, color: &str, href: &str) -> String
```
- Spaces within the `text` parameter are replaced with non-breaking spaces (`&nbsp;`) to preserve formatting in log rows [src/colors.rs:10-10]().
- It returns a formatted HTML string: `<a style="color:{color};" href="{href}">{text}</a>` [src/colors.rs:11-11]().
- Links (`href`) can point to arbitrary URIs or custom `x64dbg://` protocol handlers supported by the debugger interface.

### Diagnostics and Testing
`print_test_colors()` queries `CustomColorCount` from x64dbg settings, iterates through each configured color, applies the `a()` helper to render a test swatch, and outputs the result to the log window via `lograw!` [src/colors.rs:17-32]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      N["FormatHTMLAnchor"] --> O["EscapeSpacesToNonBreaking"]
      O --> P["ConstructAnchorMarkup"]
    end
    subgraph "Code Entity Space"
      Q["a(text,color,href)"] --> R["text.replace()"]
      R --> S["format!()"]
    end
    N --- Q
    O --- R
    P --- S
```
Sources: `[src/colors.rs:9-12]()`

---

# Page: Analysis Engines

# Analysis Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/telescope.rs](src/telescope.rs)
- [src/unicorn.rs](src/unicorn.rs)

</details>



The analysis engines module of `x64dbg_ext` provides deep introspection and execution capabilities for the debugger. It bridges raw memory and register states with semantic analysis through two primary engines: **Telescope** (recursive memory dereferencing) and **Unicorn** (CPU emulation), both built on top of a shared x86/x64 instruction decoding layer (`iced-x86`).

For details on individual engines and layers, refer to the child pages:
- [Telescope: Recursive Memory Dereferencing](#3.1)
- [Unicorn Emulation Engine](#3.2)
- [Disassembly Layer (iced-x86)](#3.3)

---

## Architecture Overview

```mermaid
graph TD
    UserCommand["UserCommand"] --> TelescopeEngine["TelescopeEngine [src/telescope.rs]"]
    UserCommand --> UnicornEngine["UnicornEngine [src/unicorn.rs]"]
    TelescopeEngine --> TelescopeFunc["telescope() [src/telescope.rs:108-118]"]
    TelescopeFunc --> TelescopeLine["telescope_line() [src/telescope.rs:9-106]"]
    UnicornEngine --> UnicornFunc["unicorn() [src/unicorn.rs:140-375]"]
    UnicornFunc --> FillRegs["fill_regs() [src/unicorn.rs:107-138]"]
    UnicornFunc --> RegMap["iced_reg_to_unicorn() [src/unicorn.rs:20-105]"]
```
Sources: `[src/telescope.rs:9-118]`, `[src/unicorn.rs:20-374]()`

---

## 3.1 Telescope: Recursive Memory Dereferencing

The Telescope engine resolves pointer chains recursively to give analysts immediate visibility into complex data structures, pointers, modules, and strings. Implemented in `src/telescope.rs`, the core entry point `telescope()` [src/telescope.rs:108-118] iterates over a specified range and calls `telescope_line()` [src/telescope.rs:9-106] to format and traverse pointer targets.

Telescope incorporates automatic stop rules: it halts recursion when encountering null pointers, non-pointer data, resolved strings, or `.text` section instructions.

For full implementation details, see [Telescope: Recursive Memory Dereferencing](#3.1).

Sources: `[src/telescope.rs:9-118]()`

---

## 3.2 Unicorn Emulation Engine

The Unicorn emulation engine provides lightweight sandboxed execution of x86-64 instruction sequences directly from the debugger's current context. Implemented in `src/unicorn.rs`, it initializes an X86-64 Unicorn instance [src/unicorn.rs:140-148], maps missing memory lazily using `MEM_UNMAPPED` hooks that fetch pages from x64dbg memory [src/unicorn.rs:149-157], and seeds CPU registers via `fill_regs()` [src/unicorn.rs:107-138] using `iced_reg_to_unicorn()` [src/unicorn.rs:20-105].

For full implementation details, see [Unicorn Emulation Engine](#3.2).

Sources: `[src/unicorn.rs:20-157]()`

---

## 3.3 Disassembly Layer (iced-x86)

Both the Telescope engine (when identifying `.text` sections) and the Unicorn emulation engine rely on a common instruction decoding and formatting layer built around `iced-x86`. This layer abstracts raw binary streams into structured instruction representations, enabling safe analysis and disassembly trace rendering.

For full implementation details, see [Disassembly Layer (iced-x86)](#3.3).

---

# Page: Telescope: Recursive Memory Dereferencing

# Telescope: Recursive Memory Dereferencing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/colors.rs](src/colors.rs)
- [src/telescope.rs](src/telescope.rs)

</details>



## Purpose and Scope
This page details the implementation of the telescope analysis engine within `src/telescope.rs` [src/telescope.rs:1-118](). The telescope component provides recursive memory dereferencing, symbol/module/section/string resolution, stop rules for pointers, and HTML-formatted log generation suitable for viewing inside the x64dbg log window via x64dbg URI schemes.

---

## 1. Entry Points and Recursion Loop (`telescope` & `telescope_line`)

The telescope subsystem is exposed via two primary functions: `telescope()` and `telescope_line()`. 

The iterator function `telescope(addr: usize, size: usize, rcount: u32)` [src/telescope.rs:108-118]() iterates over a sequential block of memory pointers. For each entry index `i` from `0` to `size`, it computes the target address (`addr + i * 8`), initializes an empty `String` buffer, and invokes `telescope_line()` [src/telescope.rs:113-116]().

The core recursive engine `telescope_line(addr: usize, rcount: u32, out: &mut String)` [src/telescope.rs:9-106]() handles a single link in the dereferencing chain. It checks the remaining recursion depth (`rcount`), appends HTML anchors for the address, queries metadata resolvers, checks memory validity, and conditionally recurses to the next pointer value.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["telescope(addr, size, rcount)"] -->|Loops i in size| B["telescope_line(addr + i * 8, rcount, out)"]
    B -->|Check rcount == 0| C{{"rcount == 0?"}}
    C -->|Yes| D["Append ... and Return"]
    C -->|No| E["Format Address & Query Metadata"]
    E -->|Read Memory Pointer| F{{"dbg_mem_read_ptr(addr)"}}
    F -->|Success & Not String/Text| G["telescope_line(ptr, rcount - 1, out)"]
    F -->|Fail or Stop Rule Met| H["Terminate Line & Return"]
    end
```
*Figure 3.1.1: Control flow bridging natural language memory traversal to `telescope()` and `telescope_line()` routines.*

Sources: `src/telescope.rs:9-118`

---

## 2. Symbol, Module, Section, and String Resolution

For every evaluated address, `telescope_line()` [src/telescope.rs:9-106]() gathers descriptive annotations to provide rich debugging context. The resolution pipeline executes the following checks:

1. **Module & Section Resolution**: 
   - `uw::dbg_get_module_at(addr)` [src/telescope.rs:38]() checks if the address falls within a loaded PE module.
   - `uw::dbg_funcs_section_from_addr(addr)` [src/telescope.rs:41]() determines the section name (e.g., `.text`, `.data`). If the section name contains `.text`, the `is_text` flag is set to `true` [src/telescope.rs:44-46]().
   - `common::get_label(addr)` [src/telescope.rs:47]() fetches any associated label.

2. **String Resolution**:
   - `uw::dbg_get_string_at(addr)` [src/telescope.rs:58]() inspects memory at `addr` for null-terminated ASCII/Unicode strings. If found, `is_string` is set to `true` [src/telescope.rs:59-60]().

3. **Fallback Label Resolution**:
   - If no string is present but a label exists, `uw::dbg_get_label_at(addr, SEGMENTREG_SEG_DEFAULT)` [src/telescope.rs:68]() queries the debugger symbol handler directly.

```mermaid
graph TD
    subcode ["Metadata Resolution Pipeline"]
    ADDR["addr: usize"] --> MOD["uw::dbg_get_module_at(addr)"]
    MOD --> SEC["uw::dbg_funcs_section_from_addr(addr)"]
    SEC -->|"Contains .text"| SET_TEXT["is_text = true"]
    ADDR --> STR["uw::dbg_get_string_at(addr)"]
    STR -->|"String found"| SET_STR["is_string = true"]
    STR -->|"Empty"| LBL["uw::dbg_get_label_at(addr)"]
    end
```
*Figure 3.1.2: Metadata resolution data flow inside `telescope_line`.*

Sources: `src/telescope.rs:33-77`, `src/common/unsafe_wrapper.rs`

---

## 3. Recursion Control and Stop Rules

To prevent infinite loops, cyclic references, or dereferencing instructions and raw strings, `telescope_line()` enforces strict termination criteria:

| Stop Rule / Condition | Trigger Criterion | Action Taken | Code Reference |
|-----------------------|-------------------|--------------|----------------|
| Depth Exhaustion | `rcount == 0` | Appends `...` and terminates recursion. | [src/telescope.rs:13-16]() |
| Invalid Memory | `uw::dbg_mem_read_ptr(addr)` returns `r == false` | Terminates without further dereferencing. | [src/telescope.rs:93-96]() |
| String Target | `is_string == true` | Stops dereferencing because the pointer points to a string buffer. | [src/telescope.rs:97-100]() |
| Code Section (.text) | `is_text == true` | Stops dereferencing because the pointer points to executable code. | [src/telescope.rs:101-104]() |

Sources: `src/telescope.rs:13-16`, `src/telescope.rs:93-106`

---

## 4. Output Formatting and HTML Color Integration

The final output string is assembled using HTML formatting primitives defined in `src/colors.rs` [src/colors.rs:9-12](). 

- Addresses are formatted as 16-bit hex strings (`{:016x}`) [src/telescope.rs:27]() and wrapped in interactive x64dbg hyperlinks (`x64dbg://localhost/address64#{:016x}`) [src/telescope.rs:29]() which allow users to click addresses in the log tab to jump directly to them in the CPU view.
- Metadata annotations (modules, sections, labels, strings) are styled using custom theme colors fetched from x64dbg settings via `colors::get_color()` and `colors::get_color_comment()` [src/colors.rs:49-61]().
- Links between dereferenced levels are joined using ` -> ` arrows [src/telescope.rs:23]().

Sources: `src/colors.rs:9-62`, `src/telescope.rs:21-88`

---

# Page: Unicorn Emulation Engine

# Unicorn Emulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/unsafe_wrapper.rs](src/common/unsafe_wrapper.rs)
- [src/unicorn.rs](src/unicorn.rs)

</details>



## Purpose and Scope

This document provides a comprehensive technical breakdown of section 3.2, the Unicorn Emulation Engine, within the `x64dbg_ext` codebase. The Unicorn Emulation Engine enables sandboxed instruction execution within the x64dbg plugin using the Unicorn CPU emulation framework. It covers the instantiation of X86-64 emulation contexts, register seeding from live debugger states, lazy memory mapping via `MEM_UNMAPPED` exception hooks backed by x64dbg's memory reading API, register translation layers (`iced-x86` to Unicorn), and performance/memory resource characteristics.

Sources: [src/unicorn.rs:1-157]()

---

## Unicorn Instance Initialization and Memory Overhead

The emulator instance is initialized as a 64-bit X86 architecture context using `unicorn_engine::Unicorn::new` [src/unicorn.rs:148-148](). 

A notable architectural limitation and performance characteristic of the underlying Unicorn engine bindings is memory consumption: each instantiated `Unicorn` instance allocates approximately 1GB of RAM. Attempting to mitigate this by maintaining a global static instance does not resolve the underlying host memory allocation behavior of the native Unicorn library [src/unicorn.rs:145-147](). Consequently, instances are created on-demand per emulation session.

```mermaid
graph TD
    A["unicorn_command"] --> B["Unicorn::new"]
    B --> C["Arch::X86 Mode::MODE_64"]
    C --> D["Memory Footprint ~1GB"]
```
*Figure 1: Unicorn instance creation flow and resource allocation.*

Sources: [src/unicorn.rs:140-157]()

---

## Register Seeding via `fill_regs`

Before executing instructions in the emulator, the virtual CPU registers must be seeded with the current state from the live debugger session. This is handled by the `fill_regs` function [src/unicorn.rs:107-138]().

`fill_regs` invokes `uw::dbg_get_regs()` [src/unicorn.rs:108-108]() (wrapping `DbgGetRegDumpEx` [src/common/unsafe_wrapper.rs:141-144]()) to retrieve a `REGDUMP` structure containing the thread's current register values. It maps general-purpose registers (RAX, RCX, RDX, RBX, RSP, RBP, RSI, RDI, R8–R15), the instruction pointer (CIP), and flags into their respective Unicorn `RegisterX86` counterparts [src/unicorn.rs:110-128](), writing them sequentially into the `Unicorn` instance using `emu.reg_write()` [src/unicorn.rs:131-131]().

```mermaid
graph TD
    A["fill_regs"] --> B["uw::dbg_get_regs"]
    B --> C["REGDUMP regcontext"]
    C --> D["Iterate vv vector"]
    D --> E["emu.reg_write RegisterX86"]
```
*Figure 2: Register seeding process from debugger context to Unicorn.*

Sources: [src/unicorn.rs:107-138](), [src/common/unsafe_wrapper.rs:136-150]()

---

## Register Translation (`iced_reg_to_unicorn`)

To bridge instruction decoding (`iced-x86`) with emulation and register manipulation, the module provides `iced_reg_to_unicorn` [src/unicorn.rs:20-105](). This function performs a match-statement translation mapping `iced_x86::Register` enums to `unicorn_engine::RegisterX86` variants. It covers standard 8-bit, 16-bit, 32-bit, and 64-bit general-purpose registers as well as segment registers (CS, DS, ES, FS, GS, SS). If an unsupported register is encountered, it logs a warning via `logprintln!` and falls back to `RegisterX86::RAX` [src/unicorn.rs:100-104]().

Sources: [src/unicorn.rs:20-105]()

---

## Lazy Memory Mapping via `MEM_UNMAPPED` Hooks

To avoid pre-mapping the entire target process address space, the emulation engine employs a lazy memory mapping strategy using Unicorn memory hooks. 

An unmapped memory access hook is registered via `emu.add_mem_hook` with the `ucc::HookType::MEM_UNMAPPED` type across the entire 64-bit address space (`0` to `u64::MAX`) [src/unicorn.rs:149-153](). When the emulator attempts to read or execute from an unmapped address, the hook callback intercepts the fault.

```mermaid
graph TD
    A["UnicornEngine"] -->|Access Fault| B["MEM_UNMAPPED Hook"]
    B --> C["page_align"]
    C --> D["uw::dbg_mem_read"]
    D --> E["emu.mem_map"]
    E --> F["Resume Emulation"]
```
*Figure 3: Lazy memory mapping data flow on unmapped access.*

Sources: [src/unicorn.rs:9-17](), [src/unicorn.rs:149-157]()

---

# Page: Disassembly Layer (iced-x86)

# Disassembly Layer (iced-x86)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/disasm.rs](src/common/disasm.rs)

</details>



## Purpose and Scope

The disassembly layer provides instruction decoding and string formatting capabilities for the `x64dbg_ext` plugin. Implemented in `src/common/disasm.rs`, this layer abstracts the high-performance `iced-x86` rust crate [src/common/disasm.rs:1-25](). It exposes simple utility functions—`decode_instr` and `format_instr`—which are leveraged by analysis engines such as the Unicorn emulation engine and telescope memory dereferencer to inspect, analyze, and display x86-64 machine code instructions.

Sources: [src/common/disasm.rs:1-25]()

---

## Core Disassembly Implementation

The core disassembly interface wraps `iced-x86` primitives into straightforward Rust functions that operate on raw byte slices and virtual addresses [src/common/disasm.rs:7-25]().

### `decode_instr`

The `decode_instr` function takes a byte slice (`bytes`) and a virtual address (`addr`), initializes a 64-bit `Decoder`, and decodes a single `Instruction` [src/common/disasm.rs:7-17]().

```rust
pub fn decode_instr(bytes: &[u8], addr: u64) -> Instruction {
    let mut instr = Instruction::default();
    // Setup decoder
    let mut decoder = Decoder::with_ip(64, bytes, addr, DecoderOptions::NONE);
    if !decoder.can_decode() {
        return instr;
    }
    // Decode
    decoder.decode_out(&mut instr);
    instr
}
```
*Cited from [src/common/disasm.rs:7-17]()*

### `format_instr`

The `format_instr` function accepts a decoded `Instruction` reference and returns its Intel syntax assembly string representation using `IntelFormatter` [src/common/disasm.rs:19-25]().

```rust
pub fn format_instr(instr: &Instruction) -> String {
    let mut o = String::new();
    // Format
    let mut formatter = IntelFormatter::new();
    formatter.format(&instr, &mut o);
    o
}
```
*Cited from [src/common/disasm.rs:19-25]()*

Sources: [src/common/disasm.rs:7-25]()

---

## Architecture and Data Flow

The disassembly layer acts as a bridge between raw memory buffers retrieved from x64dbg and high-level analysis components. 

```mermaid
graph TD
    RawMemory["Raw Byte Slice (&[u8])"] -->|Passed with addr| DecodeFn["decode_instr(bytes, addr)"]
    DecodeFn -->|Uses 64-bit mode| IcedDecoder["iced_x86::Decoder"]
    IcedDecoder -->|Outputs| RawInstruction["iced_x86::Instruction"]
    RawInstruction -->|Passed to| FormatFn["format_instr(&instr)"]
    FormatFn -->|Uses Intel syntax| IntelFmt["iced_x86::IntelFormatter"]
    IntelFmt -->|Produces| AssemblyString["String (Assembly)"]

    sub:CodeEntities["Code Entity Mapping"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Disassembly pipeline showing data flow from raw bytes through `decode_instr` and `format_instr` to formatted assembly strings.*

Sources: [src/common/disasm.rs:7-25]()

---

## Integration with Consumers

Analysis engines within `x64dbg_ext` rely on `src/common/disasm.rs` to understand instruction semantics during execution tracing and memory inspection.

```mermaid
graph TD
    DisasmModule["src/common/disasm.rs"] -->|Provides decode_instr| DecodeAPI["decode_instr()"]
    DisasmModule -->|Provides format_instr| FormatAPI["format_instr()"]
    
    DecodeAPI -->|Decodes instructions for| UnicornEngine["Unicorn Emulation Engine"]
    FormatAPI -->|Formats instructions for| TelescopeEngine["Telescope Dereferencing Engine"]
    
    UnicornEngine -->|Inspects instruction length/flow| EmulationTrace["Execution Trace Output"]
    TelescopeEngine -->|Resolves pointer context| TelescopeDisplay["HTML Log Tab Output"]

    sub:Consumers["Consumer Modules"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Code entity interaction mapping the disassembly layer to its consumers (Unicorn emulation and Telescope engines).*

Sources: [src/common/disasm.rs:1-25]()

---

# Page: Build, CI and Tooling

# Build, CI and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Cargo.toml](Cargo.toml)

</details>



This page provides a high-level overview of the build system, dependency configuration, continuous integration (CI) pipeline, and code style tooling for `x64dbg_ext`. The project relies on standard Rust tooling, native bindings via `bindgen`, and GitHub Actions to automate compilation, packaging, and release workflows.

For detailed technical breakdowns, refer to the child pages:
- [Dependencies and Cargo Configuration](#4.1)
- [GitHub Actions Release Pipeline](#4.2)
- [Code Style and Repository Hygiene](#4.3)

---

## 4.1 Dependencies and Cargo Configuration

The plugin is compiled as a dynamic library (`dylib`) so it can be loaded directly by x64dbg as a plugin binary (`.dp64`) [Cargo.toml:6-7](). Native bindings to the x64dbg SDK are achieved using `x64dbg_sdk_sys`, which is pulled directly from a Git repository [Cargo.toml:9-11](). Additionally, the project integrates `iced-x86` for instruction decoding [Cargo.toml:12](), `unicorn-engine` for CPU emulation [Cargo.toml:13](), and `lazy_static` for global state management [Cargo.toml:14]().

```mermaid
graph TD
    sub "Cargo.toml Dependency Management"
    A["Cargo.toml"] --> B["x64dbg_sdk_sys"]
    A --> C["iced-x86"]
    A --> D["unicorn-engine"]
    A --> E["lazy_static"]
    B --> F["Native x64dbg SDK Bindgen"]
    C --> G["Instruction Disassembly"]
    D --> H["CPU Emulation"]
```
*Sources: [Cargo.toml:1-14]()*

For deep-dive information on crate types, native build chains involving CMake/cc, and dependency pinning, see [Dependencies and Cargo Configuration](#4.1).

---

## 4.2 GitHub Actions Release Pipeline

Continuous integration is handled via GitHub Actions on a `windows-2019` runner environment [.github/workflows/build.yml:1-13](). The pipeline installs a beta Rust toolchain [.github/workflows/build.yml:20-24](), configures the `LIBCLANG_PATH` environment variable for `bindgen` [.github/workflows/build.yml:30](), and executes a release build [.github/workflows/build.yml:31](). Built artifacts are renamed and staged into the expected x64dbg plugin directory layout (`bin/x64/plugins/ext.dp64`) before being zipped and published as a GitHub release [.github/workflows/build.yml:32-55]().

```mermaid
graph TD
    sub "GitHub Actions Workflow"
    J1["windows-2019 Job"] --> T1["Install Beta Rust Toolchain"]
    T1 --> C1["Set LIBCLANG_PATH"]
    C1 --> B1["cargo build --release"]
    B1 --> S1["Stage to bin/x64/plugins/ext.dp64"]
    S1 --> Z1["Compress to zip"]
    Z1 --> R1["action-gh-release"]
```
*Sources: [.github/workflows/build.yml:1-55]()*

For further details regarding caching strategies (`rustcache`), manual environment variables, and artifact publication steps, see [GitHub Actions Release Pipeline](#4.2).

---

## 4.3 Code Style and Repository Hygiene

To maintain a consistent codebase, the project follows strict formatting constraints defined via `rustfmt.toml` (such as a maximum line width of 80 characters). Repository hygiene is maintained by ignoring local build artifacts via `.gitignore` (excluding the `target/` directory) and preserving documentation assets like screenshots under `pngs/`.

For instructions on running `cargo fmt` and maintaining repository cleanliness, see [Code Style and Repository Hygiene](#4.3).

---

# Page: Dependencies and Cargo Configuration

# Dependencies and Cargo Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



## Purpose and Scope
This page details the configuration of `Cargo.toml` and `Cargo.lock` for the `x64dbg_ext` codebase. It covers the dynamic library crate configuration (`dylib`), external dependencies (`x64dbg_sdk_sys`, `iced-x86`, `unicorn-engine`, `lazy_static`), version pinning, and the native build chain (`bindgen`, `cmake`, `cc`, `clang-sys`) necessary to compile and link against the x64dbg C SDK headers.

---

## Crate Configuration and Library Type
The package is configured as a Rust library that compiles directly to a dynamic link library (`.dll`), which is subsequently renamed to `.dp64` to act as an x64dbg plugin. 

In `[Cargo.toml:1-8]`, the package metadata defines the edition as `2021` and explicitly sets the library crate type to `dylib`:

```toml
[package]
name = "x64dbg_ext"
version = "0.1.0"
edition = "2021"

[lib]
crate-type=["dylib"]
```

By specifying `crate-type = ["dylib"]`, Rust instructs the compiler to produce a dynamic library containing exported symbols (such as `pluginit`, `plugsetup`, and `plugstop`) that the x64dbg plugin loader can resolve via dynamic symbol lookup (`GetProcAddress`).

Sources: `[Cargo.toml:1-8]()`

---

## External Dependencies Breakdown
The plugin relies on a mix of specialized registry crates and a customized system binding crate hosted on GitHub. These are defined under the `[dependencies]` block in `[Cargo.toml:9-14]()`:

```toml
[dependencies]
x64dbg_sdk_sys = { git = "https://github.com/expend20/dbg64_plugins", branch = "update-01-09-2022" }
iced-x86 = "1.17.0"
unicorn-engine = "2.0.0"
lazy_static = "1"
```

### 1. `x64dbg_sdk_sys`
* **Source**: Git repository (`https://github.com/expend20/dbg64_plugins`, branch `update-01-09-2022`) `[Cargo.toml:11]()`.
* **Role**: Provides low-level FFI bindings and SDK imports for interacting with x64dbg's debugging API (e.g., memory reads, evaluation, registers, and logging).

### 2. `iced-x86`
* **Version**: `1.17.0` `[Cargo.toml:12]()`
* **Role**: High-performance X86/X64 decoding and formatting library used by both the telescope dereferencer and the unicorn emulation tracking layer.

### 3. `unicorn-engine`
* **Version**: `2.0.0` `[Cargo.toml:13]()`
* **Role**: CPU emulator backend providing hardware-level instruction execution, register manipulation, and memory hook callbacks for the `unicorn` command.

### 4. `lazy_static`
* **Version**: `1` `[Cargo.toml:14]()`
* **Role**: Enables lazy initialization of global mutable/immutable states, such as color configuration tables (`COLORS_CUSTOM`, `COLORS_COMMENT`) and thread-safe caches.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["X64dbgPluginExtension"] --> B["SystemBindings"]
        A --> C["DisassemblyEngine"]
        A --> D["EmulationEngine"]
        A --> E["GlobalStateHelper"]
    end

    subgraph "CodeEntitySpace"
        B --> F["x64dbg_sdk_sys"]
        C --> G["iced-x86"]
        D --> H["unicorn-engine"]
        E --> I["lazy_static"]
    end
```
Sources: `[Cargo.toml:9-14]()`, `[Cargo.lock:160-174]()`

---

## Dependency Version Pinning (`Cargo.lock`)
To ensure repeatable and deterministic builds across local development environments and continuous integration runners, all transitive dependencies are pinned via `Cargo.lock`. 

Key transitives managed in `Cargo.lock` include:
* **Bindgen Infrastructure**: `bindgen` (`0.59.2`), `clang-sys` (`1.3.3`), and `peeking_take_while` `[Cargo.lock:35-55]()`
* **Compilation Tools**: `cc` (`1.0.73`) and `cmake` (`0.1.48`) `[Cargo.lock:64-68](), [Cargo.lock:111-118]()`
* **Utility Parsers**: `nom` (`7.1.1`), `aho-corasick`, and `regex` `[Cargo.lock:219-226]()`

Sources: `[Cargo.lock:1-407]()`

---

## Native Build Chain (`bindgen`, `cmake`, `cc`)
Because `x64dbg_sdk_sys` binds directly against native C/C++ SDK headers provided by x64dbg, Cargo invokes a native compilation toolchain during the build process.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["CargoBuildProcess"] --> T2["CHeaderParsing"]
        T2 --> T3["NativeCompilation"]
    end

    subgraph "CodeEntitySpace"
        T1 --> C1["Cargo.lock"]
        T2 --> C2["bindgen"]
        T2 --> C3["clang-sys"]
        T3 --> C4["cc"]
        T3 --> C5["cmake"]
    end
```

### Build Chain Components
1. **`bindgen` (`0.59.2`)**: Automatically generates Rust FFI bindings from C header files (`[Cargo.lock:35-38]()`).
2. **`clang-sys` (`1.3.3`)**: Provides Rust bindings to libclang, requiring the `LIBCLANG_PATH` environment variable to locate the Clang library during compilation (`[Cargo.lock:85-88]()`).
3. **`cc` (`1.0.73`)**: Compiles native C helper stubs or bridge code required by dependent native packages (`[Cargo.lock:64-67]()`).
4. **`cmake` (`0.1.48`)**: Manages CMake-based builds for any embedded native libraries (such as Unicorn Engine components) (`[Cargo.lock:111-114]()`).

Sources: `[Cargo.lock:35-55]`, `[Cargo.lock:64-68]`, `[Cargo.lock:111-118]`, `[Cargo.lock:85-93]()`

---

# Page: GitHub Actions Release Pipeline

# GitHub Actions Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



The GitHub Actions release pipeline automates the compilation, artifact staging, compression, and publication of the `x64dbg_ext` plugin. Defined within the GitHub Actions workflow configuration, the pipeline targets the Windows environment to build the native Rust dylib, stage it into the expected x64dbg directory layout (`bin/x64/plugins/ext.dp64`), generate release archives, and publish them via GitHub Releases when version tags are pushed [.github/workflows/build.yml:1-55]().

Sources: [.github/workflows/build.yml:1-55]()

## 1. Runner Configuration and Toolchain Provisioning

The workflow is triggered on push and pull request events, skipping redundant builds for pull requests originating from the same repository [.github/workflows/build.yml:3-8](). The execution environment relies on the `windows-2019` runner matrix [.github/workflows/build.yml:9-13]().

The toolchain initialization step disables automatic self-updates for `rustup`, installs the `beta` toolchain using a `minimal` profile, and sets it as the active default [.github/workflows/build.yml:20-25](). Incremental build performance across runs is maintained using the `Swatinem/rust-cache` action [.github/workflows/build.yml:26-26]().

```mermaid
graph TD
    Trigger[""push" / "pull_request""] --> Matrix[""matrix.os: windows-2019" [.github/workflows/build.yml:9-13]""]
    Matrix --> Rustup[""rustup toolchain install beta --profile minimal" [.github/workflows/build.yml:20-25]""]
    Rustup --> Cache[""Swatinem/rust-cache" [.github/workflows/build.yml:26-26]""]
    Cache --> BuildStep[""cargo build --release" [.github/workflows/build.yml:28-34]""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Pipeline Initialization and Toolchain Provisioning Flow.*

Sources: [.github/workflows/build.yml:3-34]()

## 2. Compilation and Artifact Staging

Because the plugin depends on native bindings via `x64dbg_sdk_sys` (which utilizes `bindgen`), the build environment requires an explicit `LIBCLANG_PATH` configuration pointing to the LLVM toolset on the Windows runner [.github/workflows/build.yml:30-30]().

The compilation command executes an optimized release build with all features enabled [.github/workflows/build.yml:31-31](). Following a successful compilation, the resulting dynamic library (`target/release/x64dbg_ext.dll`) is staged into the standard x64dbg plugin directory structure under `bin/x64/plugins/ext.dp64` [.github/workflows/build.yml:32-34]().

```mermaid
graph TD
    EnvSetup[""set LIBCLANG_PATH=C:\Program Files\LLVM\bin" [.github/workflows/build.yml:30-30]""] --> Compile[""cargo build --release --all-features" [.github/workflows/build.yml:31-31]""]
    Compile --> TargetDLL[""target/release/x64dbg_ext.dll" [.github/workflows/build.yml:33-33]""]
    TargetDLL --> Mkdir[""mkdir bin\x64\plugins" [.github/workflows/build.yml:32-32]""]
    Mkdir --> CopyDLL[""copy target\release\x64dbg_ext.dll bin\x64\plugins\ext.dp64" [.github/workflows/build.yml:33-33]""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Native Compilation and Artifact Staging Layout.*

Sources: [.github/workflows/build.yml:28-35]()

## 3. Packaging, Compression, and Release Distribution

Once artifacts are staged in the `bin/` directory, the workflow branches into parallel storage and packaging steps:

1. **Artifact Upload:** Staged files are uploaded to GitHub Actions storage using `actions/upload-artifact` [.github/workflows/build.yml:36-41]().
2. **Compression:** The contents of `bin/` are compressed into a `.zip` archive via `vimtor/action-zip`, named with the repository name and current commit SHA (`${{ github.event.repository.name }}-${{ github.sha }}.zip`) [.github/workflows/build.yml:42-46]().
3. **GitHub Release:** If the pipeline execution was triggered by a Git tag matching `refs/tags/`, the `softprops/action-gh-release` action publishes the compressed archive to GitHub Releases [.github/workflows/build.yml:48-55](). Prerelease flags are automatically evaluated based on whether the tag contains `-pre` or fails to start with `v` [.github/workflows/build.yml:52-52]().

Sources: [.github/workflows/build.yml:36-55]()

---

# Page: Code Style and Repository Hygiene

# Code Style and Repository Hygiene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pngs/Screenshot1.png](pngs/Screenshot1.png)
- [rustfmt.toml](rustfmt.toml)

</details>



## Purpose and Scope

This page details the code style configurations, formatting tools, repository hygiene practices, and documentation assets utilized in the `x64dbg_ext` repository. Maintaining a consistent code style ensures readability across complex FFI boundaries and native debugger interactions, while proper repository hygiene prevents build artifacts from polluting version control.

Sources: [rustfmt.toml:1](), [.gitignore:1-1-2](), [pngs/Screenshot1.png:1-18]()

---

## Code Formatting Configuration (`rustfmt`)

The project enforces a strict Rust code formatting style using `rustfmt`. The formatting rules are configured globally via the `rustfmt.toml` file at the root of the repository [rustfmt.toml:1](). 

To accommodate dense expressions involving FFI calls, SDK bindings, and bitwise manipulations, the maximum line width is explicitly constrained:

```toml
max_width=80
```

Developers are expected to run `cargo fmt` prior to committing changes. The formatting pipeline processes all module files, including the plugin entrypoints, FFI wrappers, and analysis engines, ensuring uniform indentation, brace placement, and argument wrapping.

```mermaid
graph TD
    A["Developer Source Changes"] --> B["cargo fmt"]
    B --> C["rustfmt.toml"]
    C -->|Enforces max_width=80| D["Formatted Source Code"]

    sub-system: Code Entity Space
    style A stroke:#333,stroke-width:2px
    style B stroke:#333,stroke-width:2px
    style C stroke:#333,stroke-width:2px
    style D stroke:#333,stroke-width:2px
```

Sources: [rustfmt.toml:1]()

---

## Repository Hygiene and Build Exclusions (`.gitignore`)

To keep the repository clean and prevent compiled binaries, intermediate build artifacts, and dependency caches from entering version control, the project utilizes a minimal and strict `.gitignore` file [.gitignore:1]().

The primary exclusion targets the Cargo build output directory:

```
target/
```

By excluding the `target/` directory [.gitignore:1-1](), the repository avoids tracking large generated files such as `x64dbg_ext.dll`, intermediate rlibs, and native build artifacts produced by `cargo build --release` or bindgen operations.

```mermaid
graph TD
    A["Cargo Build Process"] --> B["target/ Directory"]
    C[".gitignore"] -->|Excludes| B
    D["Git Repository"] -->|Clean State| E["Tracked Source Files"]

    sub-system: Repository Hygiene
    style A stroke:#333,stroke-width:2px
    style B stroke:#333,stroke-width:2px
    style C stroke:#333,stroke-width:2px
    style D stroke:#333,stroke-width:2px
    style E stroke:#333,stroke-width:2px
```

Sources: [.gitignore:1]()

---

## Documentation Assets (`pngs/`)

Visual documentation, command outputs, and UI integrations are preserved within the `pngs/` directory. These assets serve as visual references for commands such as `telescope`, `unicorn`, and `context` when rendered inside x64dbg log tabs.

- **`pngs/Screenshot1.png`**: Captures the visual rendering of plugin output, color-coded HTML logs, and register states within the x64dbg interface [pngs/Screenshot1.png:1-18]().

These binary assets are tracked intentionally in version control to support wiki pages and release verification documentation without requiring live debugger sessions to regenerate visual proofs.

Sources: [pngs/Screenshot1.png:1-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/common.rs](src/common.rs)
- [src/common/unsafe_wrapper.rs](src/common/unsafe_wrapper.rs)
- [src/telescope.rs](src/telescope.rs)
- [src/unicorn.rs](src/unicorn.rs)

</details>



## Purpose and Scope

This page provides exact technical definitions, architectural meanings, and code pointers for key terms, macros, data structures, and configuration variables used throughout the `x64dbg_ext` codebase. It serves as a centralized reference for developers navigating the plugin's FFI boundary, memory analysis engines, and debugging macros.

---

## Core Architectural and Build Terms

### `ext.dp64`
The distribution filename extension expected by x64dbg for 64-bit plugins. In this repository, the built library `x64dbg_ext.dll` is copied or symlinked as `ext.dp64` into the x64dbg `plugins` directory [README.md:10]().

### `PluginDevHelper`
An external developer utility suite (`PluginDevServer.exe`, `PluginDevBuildTool.exe`) created by the x64dbg ecosystem to support hot-reloading plugins during development without restarting the debugger [README.md:37-46]().

### `bindgen`
A Rust tool used during the build phase to generate foreign function interface (FFI) bindings automatically from C/C++ header files, wrapping the x64dbg SDK into the `x64dbg_sdk_sys` dependency [README.md:28]().

### `LIBCLANG_PATH`
A mandatory environment variable pointing to the LLVM/Clang binary directory (`C:\Program Files\LLVM\bin`), required by `bindgen` to parse C headers during compilation [README.md:28-31]().

```mermaid
graph TD
    A["UserEnvironment:LIBCLANG_PATH"] --> B["BuildTool:bindgen"]
    B --> C["RustCrate:x64dbg_sdk_sys"]
    C --> D["PluginBinary:ext.dp64"]
```
Sources: [README.md:10-31]()

---

## x64dbg SDK Types and FFI Concepts

### `duint`
A type alias imported from `x64dbg_sdk_sys` representing a pointer-sized unsigned integer (64-bit `u64` on x64 platforms), used across SDK function signatures for memory addresses and offsets [src/common/unsafe_wrapper.rs:7]().

### `REGDUMP`
An FFI struct representing the complete CPU register context and flags captured from the debugger via `DbgGetRegDumpEx` [src/common/unsafe_wrapper.rs:11,136-150]().

### `SEGMENTREG_SEG_DEFAULT`
An SDK segment register enum value utilized when querying symbol labels or evaluating addresses at default segment offsets [src/common.rs:14](), [src/common/unsafe_wrapper.rs:80]().

### `CustomColorN`
User-defined color settings retrieved via `BridgeSettingGet` from x64dbg's configuration store to render syntax highlighting and comment colors in HTML log outputs [src/common/unsafe_wrapper.rs:29-45]().

```mermaid
graph TD
    A["FFIType:duint"] --> B["MemoryAddress:usize"]
    C["FFIStruct:REGDUMP"] --> D["Function:src/common/unsafe_wrapper.rs::dbg_get_regs"]
    E["EnumVal:SEGMENTREG_SEG_DEFAULT"] --> F["Function:src/common/unsafe_wrapper.rs::dbg_get_label_at"]
```
Sources: [src/common.rs:14](), [src/common/unsafe_wrapper.rs:7-80]()

---

## Macros and Utility Functions

### `dbs!`
A helper macro that appends a null terminator (`\0`) to a string literal at compile time and casts it to a raw C-style string pointer (`*const c_char`) [src/common.rs:38-42]().

### `lograw!`
A logging macro that wraps `_plugin_lograw_html` to write unformatted or HTML-styled strings directly into the x64dbg log tab without adding automatic newlines [src/common.rs:31-35]().

### `brdg_setting_get`
A wrapper function around x64dbg's `BridgeSettingGet` that queries configuration values from specific sections and setting names [src/common/unsafe_wrapper.rs:29-45]().

```mermaid
graph TD
    A["Macro:dbs!"] --> B["RawPointer:*const_c_char"]
    C["Macro:lograw!"] --> D["Function:src/common/unsafe_wrapper.rs::plg_lograw_html"]
    E["Function:src/common/unsafe_wrapper.rs::brdg_setting_get"] --> F["SDKFunction:BridgeSettingGet"]
```
Sources: [src/common.rs:31-42](), [src/common/unsafe_wrapper.rs:29-45]()

---

## Analysis and Emulation Engines

### `telescope`
A recursive memory dereferencing mechanism that inspects pointer chains, identifies modules, section names (.text), labels, and ASCII/Unicode strings [README.md:3](), [src/telescope.rs:1-118]().

### `MEM_UNMAPPED hook`
A Unicorn engine memory hook (`ucc::HookType::MEM_UNMAPPED`) that intercepts unmapped memory access attempts during emulation, allowing the engine to dynamically pull memory pages from the live debugger session [src/unicorn.rs:149-153]().

### `unicorn`
An emulation subsystem utilizing `unicorn_engine` to trace instructions and propagate register values, serving as an alternative to linear disassembly views [README.md:4](), [src/unicorn.rs:140-153]().

```mermaid
graph TD
    A["Feature:telescope"] --> B["Function:src/telescope.rs::telescope_line"]
    C["Feature:UnicornEmulation"] --> D["Hook:src/unicorn.rs::MEM_UNMAPPED"]
    D --> E["SDKFunction:src/common/unsafe_wrapper.rs::DbgMemRead"]
```
Sources: [README.md:3-4](), [src/telescope.rs:1-118](), [src/unicorn.rs:140-153]()