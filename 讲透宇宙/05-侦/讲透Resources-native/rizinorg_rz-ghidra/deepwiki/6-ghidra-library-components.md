<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rz-ghidra · page 6 Ghidra Library Components · fetched 2026-11-16 -->

# Ghidra Library Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ghidra/CMakeLists.txt](ghidra/CMakeLists.txt)

</details>



## Purpose and Scope

This document explains the embedded Ghidra C++ components that provide the core decompilation and Sleigh disassembly functionality within rz-ghidra. It covers the library architecture, source file organization, and build system that compiles these components into static libraries.

For information about how rz-ghidra plugins interact with these libraries, see [Plugin Architecture](#2). For details on Sleigh processor specifications and their usage, see [Processor Specifications](#5.3).

## Ghidra Submodule

The rz-ghidra project embeds Ghidra's C++ decompiler and Sleigh components as a git submodule rather than requiring a full Ghidra installation. The submodule is located at [ghidra/ghidra]() and points to a fork maintained at https://github.com/rizinorg/ghidra.git.

The embedded components include only the essential C++ source files from Ghidra's decompiler feature, not the entire Java-based Ghidra application. This selective embedding keeps the dependency footprint minimal while providing full decompilation and Sleigh capabilities.

**Sources:** [.gitmodules:1-3]()

## Library Architecture

The Ghidra components are organized into four static libraries with a clear dependency hierarchy:

```mermaid
graph TD
    ghidra_base["ghidra_base<br/>Core Types & Services"]
    ghidra_decompiler["ghidra_decompiler<br/>Decompilation Engine"]
    ghidra_sleigh["ghidra_sleigh<br/>Sleigh Processor Engine"]
    ghidra_libdecomp["ghidra_libdecomp<br/>Unified API Wrapper"]
    
    sleighc["sleighc<br/>Sleigh Compiler Executable"]
    
    core_plugin["core_ghidra.so<br/>Plugin"]
    asm_plugin["asm_ghidra.so<br/>Plugin"]
    analysis_plugin["analysis_ghidra.so<br/>Plugin"]
    
    ghidra_base --> ghidra_decompiler
    ghidra_base --> ghidra_sleigh
    ghidra_base --> sleighc
    
    ghidra_decompiler --> ghidra_libdecomp
    ghidra_sleigh --> ghidra_libdecomp
    
    ghidra_libdecomp --> core_plugin
    ghidra_sleigh --> asm_plugin
    ghidra_sleigh --> analysis_plugin
    
    style ghidra_base fill:#e8e8e8
    style ghidra_decompiler fill:#e8e8e8
    style ghidra_sleigh fill:#e8e8e8
    style ghidra_libdecomp fill:#d0d0d0
```

### ghidra_base

The foundational library providing core services used by all other Ghidra components. Built from [SOURCE_BASE_CXX]() at [ghidra/CMakeLists.txt:6-15]().

| Category | Files |
|----------|-------|
| **XML Parsing** | xml.cc (generated from xml.y) |
| **Memory & Addressing** | marshal.cc, space.cc, address.cc |
| **Core Data Types** | float.cc, pcoderaw.cc |
| **Instruction Translation** | translate.cc, opcodes.cc, globalcontext.cc |

The library is compiled with position-independent code (`POSITION_INDEPENDENT_CODE ON`) to support shared library linking. It includes a generated parser from [xml.y]() processed through Bison.

**Sources:** [ghidra/CMakeLists.txt:6-18, 204-206]()

### ghidra_decompiler

The decompilation engine that transforms low-level pcode into high-level C or Java representations. Built from [SOURCE_DECOMPILER_CXX]() at [ghidra/CMakeLists.txt:21-80]().

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **Architecture** | Processor configuration and capabilities | architecture.cc, capability.cc, options.cc |
| **IR Representation** | Pcode operations and varnodes | op.cc, varnode.cc, pcoderaw.cc |
| **Data Flow** | SSA form construction and analysis | flow.cc, heritage.cc, funcdata.cc, funcdata_varnode.cc, funcdata_op.cc |
| **Type System** | Type inference and propagation | type.cc, database.cc, variable.cc, varmap.cc |
| **Control Flow** | Graph construction and structuring | graph.cc, cover.cc, block.cc, blockaction.cc, funcdata_block.cc |
| **Optimization** | Action pipeline and transformations | action.cc, ruleaction.cc, coreaction.cc, transform.cc |
| **Code Generation** | Pretty printing to C/Java | prettyprint.cc, printlanguage.cc, printc.cc, printjava.cc |
| **Emulation** | Symbolic execution support | emulate.cc, emulateutil.cc, memstate.cc, opbehavior.cc |

The engine implements an action-based optimization pipeline where multiple analysis passes refine the intermediate representation progressively.

**Sources:** [ghidra/CMakeLists.txt:20-80, 208-211]()

### ghidra_sleigh

The Sleigh processor specification engine that provides instruction semantics for multiple architectures. Built from [SOURCE_SLEIGH_CXX]() at [ghidra/CMakeLists.txt:101-112]().

| Component | Files | Purpose |
|-----------|-------|---------|
| **Sleigh Architecture** | sleigh_arch.cc | Architecture interface implementation |
| **Instruction Translation** | sleigh.cc | Main translation engine |
| **Semantic Injection** | inject_sleigh.cc | Pcode injection framework |
| **Specification Management** | filemanage.cc | Sleigh file loading |
| **Semantics Processing** | semantics.cc, pcodecompile.cc | Pcode semantic compilation |
| **Pattern Matching** | slghpattern.cc, slghpatexpress.cc | Instruction pattern matching |
| **Symbol Tables** | slghsymbol.cc, context.cc | Sleigh symbol management |
| **Base Implementation** | sleighbase.cc | Core Sleigh functionality |

The library includes parsers generated from [pcodeparse.y]() and [grammar.y]() using Bison.

**Sources:** [ghidra/CMakeLists.txt:100-112, 213-216]()

### ghidra_libdecomp

A unified wrapper library that combines the decompiler and Sleigh engines into a single interface. Built from [SOURCE_LIBDECOMP_CXX]() at [ghidra/CMakeLists.txt:83-84]().

This library links both `ghidra_decompiler` and `ghidra_sleigh` (line 219) and provides the main API surface used by the core_ghidra plugin. It consists primarily of [libdecomp.cc]() which coordinates between the decompilation engine and architecture-specific Sleigh processors.

**Sources:** [ghidra/CMakeLists.txt:83-84, 218-220]()

## Source File Organization

The Ghidra source files are located in the submodule at [ghidra/Ghidra/Features/Decompiler/src/decompile/cpp]() as specified by `SOURCE_DIR` at [ghidra/CMakeLists.txt:139]().

```mermaid
graph TB
    subgraph "ghidra/Ghidra/Features/Decompiler/src/decompile/cpp"
        subgraph "Base Layer"
            xml["xml.y → xml.cc<br/>(generated)"]
            marshal["marshal.cc"]
            space["space.cc"]
            address["address.cc"]
            float["float.cc"]
            translate["translate.cc"]
        end
        
        subgraph "Decompiler Layer"
            architecture["architecture.cc"]
            funcdata["funcdata.cc<br/>funcdata_block.cc<br/>funcdata_varnode.cc<br/>funcdata_op.cc"]
            flow["flow.cc<br/>heritage.cc"]
            action["action.cc<br/>ruleaction.cc<br/>coreaction.cc"]
            print["printc.cc<br/>printjava.cc<br/>prettyprint.cc"]
            type["type.cc<br/>variable.cc<br/>database.cc"]
        end
        
        subgraph "Sleigh Layer"
            sleigh["sleigh.cc<br/>sleigh_arch.cc"]
            patterns["slghpattern.cc<br/>slghpatexpress.cc"]
            semantics["semantics.cc<br/>pcodecompile.cc"]
            parsers["pcodeparse.y → pcodeparse.cc<br/>grammar.y → grammar.cc"]
        end
        
        subgraph "Unified API"
            libdecomp["libdecomp.cc"]
        end
    end
    
    xml --> architecture
    marshal --> architecture
    space --> architecture
    address --> architecture
    
    architecture --> funcdata
    funcdata --> flow
    flow --> action
    action --> print
    architecture --> type
    
    translate --> sleigh
    patterns --> sleigh
    semantics --> sleigh
    parsers --> sleigh
    
    architecture --> libdecomp
    sleigh --> libdecomp
```

**Sources:** [ghidra/CMakeLists.txt:6-112, 139]()

## Build System Overview

The Ghidra components are built through CMake targets defined in [ghidra/CMakeLists.txt](). The build process involves several stages:

### Static Library Compilation

Each library is compiled with specific properties:

```mermaid
graph LR
    sources["Source Files<br/>.cc files"]
    yacc["Parser Specs<br/>.y files"]
    bison["Bison Parser<br/>Generator"]
    generated["Generated<br/>Parsers"]
    compile["C++ Compiler"]
    libs["Static Libraries<br/>.a files"]
    
    sources --> compile
    yacc --> bison
    bison --> generated
    generated --> compile
    compile --> libs
```

| Library | Source Set | Generated Files | Dependencies |
|---------|------------|-----------------|--------------|
| `ghidra_base` | SOURCE_BASE_CXX | xml.cc (from xml.y) | None |
| `ghidra_decompiler` | SOURCE_DECOMPILER_CXX | None | ghidra_base |
| `ghidra_sleigh` | SOURCE_SLEIGH_CXX | pcodeparse.cc, grammar.cc | ghidra_base |
| `ghidra_libdecomp` | SOURCE_LIBDECOMP_CXX | None | ghidra_decompiler, ghidra_sleigh |

All libraries set `POSITION_INDEPENDENT_CODE ON` to enable linking into shared libraries (plugins).

**Sources:** [ghidra/CMakeLists.txt:204-220]()

### Parser Generation

When `GENERATE_PARSERS` is enabled, the build system uses Bison and Flex to generate parsers from specification files:

| Tool | Input | Output | Used By |
|------|-------|--------|---------|
| **Bison** | xml.y | xml.cpp | ghidra_base |
| **Bison** | pcodeparse.y | pcodeparse.cpp | ghidra_sleigh |
| **Bison** | grammar.y | grammar.cpp | ghidra_sleigh |
| **Bison** | slghparse.y | slghparse.cpp | sleighc |
| **Flex** | slghscan.l | slghscan.cpp | sleighc |

The `build_bison` macro at [ghidra/CMakeLists.txt:166-180]() handles parser generation with appropriate prefix settings (e.g., `slghparse` uses prefix `yy`).

When `GENERATE_PARSERS` is disabled, the build uses pre-generated parser files included in the Ghidra submodule at [ghidra/CMakeLists.txt:190-202]().

**Sources:** [ghidra/CMakeLists.txt:159-202]()

### Sleigh Compiler (sleighc)

The Sleigh compiler executable is built from [SLEIGH_COMPILER_SOURCE_CXX]() and links against `ghidra_sleigh`:

```mermaid
graph LR
    slgh_compile["slgh_compile.cc<br/>slgh_compile.hh"]
    slghparse_y["slghparse.y"]
    slghscan_l["slghscan.l"]
    
    bison["Bison"]
    flex["Flex"]
    
    slghparse_cpp["slghparse.cpp"]
    slghscan_cpp["slghscan.cpp"]
    
    ghidra_sleigh["ghidra_sleigh<br/>library"]
    
    compile["C++ Compiler"]
    sleighc["sleighc<br/>executable"]
    
    slgh_compile --> compile
    slghparse_y --> bison
    slghscan_l --> flex
    bison --> slghparse_cpp
    flex --> slghscan_cpp
    slghparse_cpp --> compile
    slghscan_cpp --> compile
    ghidra_sleigh --> compile
    compile --> sleighc
```

The executable is defined at [ghidra/CMakeLists.txt:235-237]() and is essential for compiling processor specifications.

**Sources:** [ghidra/CMakeLists.txt:129-137, 235-237]()

## Sleigh Specification Compilation

When `BUILD_SLASPECS` is enabled, the build system compiles all Sleigh processor specifications into binary `.sla` files:

### Specification File Discovery

The build system locates specification files using glob patterns:

```mermaid
graph TD
    ghidra_processors["ghidra/Ghidra/Processors/<br/>Architecture Directories"]
    
    glob_slaspec["GLOB_RECURSE<br/>*.slaspec"]
    glob_cspec["GLOB_RECURSE<br/>*.cspec"]
    glob_ldefs["GLOB_RECURSE<br/>*.ldefs"]
    glob_pspec["GLOB_RECURSE<br/>*.pspec"]
    
    slaspec_files["SLASPEC_FILES<br/>Processor Semantics"]
    cspec_files["CSPEC_FILES<br/>Compiler Specs"]
    ldefs_files["LDEFS_FILES<br/>Language Definitions"]
    pspec_files["PSPEC_FILES<br/>Processor Specs"]
    
    ghidra_processors --> glob_slaspec
    ghidra_processors --> glob_cspec
    ghidra_processors --> glob_ldefs
    ghidra_processors --> glob_pspec
    
    glob_slaspec --> slaspec_files
    glob_cspec --> cspec_files
    glob_ldefs --> ldefs_files
    glob_pspec --> pspec_files
```

**Sources:** [ghidra/CMakeLists.txt:240-243]()

### Compilation Process

Each `.slaspec` file is compiled into a `.sla` file using `sleighc`:

```mermaid
graph LR
    slaspec["Architecture.slaspec<br/>Sleigh Source"]
    sleighc["sleighc<br/>Compiler"]
    sla["Architecture.sla<br/>Binary Spec"]
    install["RIZIN_INSTALL_PLUGDIR/<br/>rz_ghidra_sleigh/"]
    
    slaspec -->|"compile"| sleighc
    sleighc --> sla
    sla -->|"install"| install
    
    cspec["*.cspec files"]
    ldefs["*.ldefs files"]
    pspec["*.pspec files"]
    
    cspec -->|"copy"| install
    ldefs -->|"copy"| install
    pspec -->|"copy"| install
```

The compilation is defined by a custom command at [ghidra/CMakeLists.txt:251-256]():

```
add_custom_command(OUTPUT "${sla_file}"
    COMMAND sleighc "${slaspec}" "${sla_file}"
    MAIN_DEPENDENCY "${slaspec}"
    WORKING_DIRECTORY "${sleigh_dir}"
    DEPENDS sleighc)
```

All compiled `.sla` files and supporting specification files (`.cspec`, `.ldefs`, `.pspec`) are installed to `${RIZIN_INSTALL_PLUGDIR}/rz_ghidra_sleigh` and the path is set as the default `SLEIGHHOME_DEFAULT` value.

**Sources:** [ghidra/CMakeLists.txt:239-269]()

## Optional Executables

The build system supports two optional executables beyond the core libraries:

### ghidra_decompiler_exec (decompile)

Built when `BUILD_DECOMPILE_EXECUTABLE` is enabled, this produces the standalone `decompile` executable that Ghidra itself uses for command-line decompilation. It links against `ghidra_decompiler` and includes Ghidra-specific interface code from [SOURCE_GHIDRA_CXX]() at [ghidra/CMakeLists.txt:87-97]().

**Sources:** [ghidra/CMakeLists.txt:223-227]()

### ghidra_decompiler_cli (decompile_cli)

Built when `BUILD_DECOMPILE_CLI_EXECUTABLE` is enabled, this produces a command-line interface for testing decompilation. It links against `ghidra_libdecomp` and includes console interface code from [SOURCE_CONSOLE_CXX]() at [ghidra/CMakeLists.txt:119-126]().

**Sources:** [ghidra/CMakeLists.txt:229-233]()

---

