<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/goomba · page 7 Development Reference · fetched 2026-11-16 -->

# Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [consts.hpp](consts.hpp)
- [makefile](makefile)
- [tests/idb/mba_challenge.i64](tests/idb/mba_challenge.i64)
- [tests/idb/nonlinear.o.i64](tests/idb/nonlinear.o.i64)

</details>



This page provides technical reference material for developers working on or extending the gooMBA plugin. It covers code organization, build system architecture, development utilities, and key APIs for plugin modification and enhancement.

For information about the plugin's runtime architecture, see [Architecture Overview](#3). For details about specific algorithms and processing systems, see [Expression Processing](#4) and [Formal Verification](#5).

## Code Organization

The gooMBA codebase is organized into several logical modules, each handling specific aspects of MBA deobfuscation functionality.

### Core Module Structure

```mermaid
graph TB
    subgraph "Plugin Core"
        goomba["goomba.cpp<br/>PROC=goomba"]
        config["goomba.cfg<br/>CONFIGS"]
    end
    
    subgraph "Processing Modules"
        optimizer["optimizer.cpp<br/>O7=optimizer"]
        heuristics["heuristics.cpp<br/>O2=heuristics"]
        linear["linear_exprs.cpp<br/>O4=linear_exprs"]
        smt["smt_convert.cpp<br/>O3=smt_convert"]
        parser["msynth_parser.cpp<br/>O5=msynth_parser"]
        equiv["equiv_class.cpp<br/>O8=equiv_class"]
        bitwise["bitwise_expr_lookup_tbl.cpp<br/>O6=bitwise_expr_lookup_tbl"]
    end
    
    subgraph "Utility Modules"
        file["file.cpp<br/>O9=file"]
        utils["file.hpp<br/>create_minsns_file()"]
        oracle["file.hpp<br/>create_oracle_file()"]
    end
    
    subgraph "External Dependencies"
        z3lib["libz3$(DLLEXT)<br/>Z3 SMT Solver"]
        idasdk["IDA SDK Headers<br/>$(I)*.hpp"]
    end
    
    goomba --> optimizer
    goomba --> heuristics
    goomba --> equiv
    
    optimizer --> linear
    optimizer --> smt
    optimizer --> parser
    optimizer --> bitwise
    
    file --> utils
    file --> oracle
    
    smt --> z3lib
    goomba --> idasdk
```

Sources: [makefile:1-14](), [makefile:50-134]()

### Module Dependencies

The build system defines explicit dependencies between modules through the `MAKEDEP` dependency list, ensuring proper compilation order and header inclusion.

```mermaid
graph LR
    subgraph "Core Dependencies"
        goomba_cpp["$(F)goomba$(O)"]
        optimizer_cpp["$(F)optimizer$(O)"]
        equiv_class_cpp["$(F)equiv_class$(O)"]
    end
    
    subgraph "Processing Dependencies"
        linear_exprs["$(F)linear_exprs$(O)"]
        smt_convert["$(F)smt_convert$(O)"]
        heuristics["$(F)heuristics$(O)"]
        msynth_parser["$(F)msynth_parser$(O)"]
    end
    
    subgraph "Utility Dependencies"
        file_cpp["$(F)file$(O)"]
        bitwise_tbl["$(F)bitwise_expr_lookup_tbl$(O)"]
    end
    
    subgraph "External Headers"
        ida_headers["$(I)hexrays.hpp<br/>$(I)ida.hpp<br/>$(I)kernwin.hpp"]
        z3_headers["z3++_no_warn.h"]
        internal_headers["linear_exprs.hpp<br/>smt_convert.hpp<br/>optimizer.hpp"]
    end
    
    goomba_cpp --> optimizer_cpp
    goomba_cpp --> equiv_class_cpp
    optimizer_cpp --> linear_exprs
    optimizer_cpp --> smt_convert
    equiv_class_cpp --> heuristics
    
    linear_exprs --> ida_headers
    smt_convert --> z3_headers
    file_cpp --> internal_headers
```

Sources: [makefile:81-91](), [makefile:117-127](), [makefile:60-70]()

## Build System Architecture

The build system is implemented through a comprehensive `makefile` that handles cross-platform compilation, Z3 integration, and IDA SDK linking. For details, see [Build System Details](#7.1).

### Build Targets and Variables

| Variable | Purpose | Description |
|----------|---------|-------------|
| `PROC` | Main Target | Set to `goomba` for the primary plugin binary [makefile:1]() |
| `GOALS` | Additional Targets | Includes `$(R)libz3$(DLLEXT)` for Z3 library [makefile:3]() |
| `O2`-`O9` | Object Files | Individual module object file mappings [makefile:4-11]() |
| `CONFIGS` | Configuration | Points to `goomba.cfg` for plugin settings [makefile:13]() |

Sources: [makefile:1-13]()

### Platform-Specific Build Configuration

```mermaid
flowchart TD
    makefile_start["makefile entry point"]
    
    subgraph "Platform Detection"
        check_mac["ifdef __MAC__"]
        check_nt["ifdef __NT__"]
        check_third_party["ifeq $(THIRD_PARTY)"]
    end
    
    subgraph "Z3 Configuration"
        local_z3["Z3_BIN = z3/bin/<br/>Z3_INCLUDE = z3/include/"]
        third_party_z3["Use Hex-Rays Z3 build"]
    end
    
    subgraph "Platform Libraries"
        mac_config["POSTACTION=install_name_tool<br/>-change libz3.dylib @rpath/libz3.dylib"]
        windows_config["STDLIBS += $(Z3_BIN)libz3.lib"]
        unix_config["STDLIBS += -L$(R) -lz3"]
    end
    
    subgraph "Include Paths"
        z3_includes["CC_INCP += $(Z3_INCLUDE) $(Z3_INCLUDE)c++"]
        all_objects["Apply to all O2-O9 objects"]
    end
    
    makefile_start --> check_third_party
    check_third_party -->|empty| local_z3
    check_third_party -->|not empty| third_party_z3
    
    makefile_start --> check_mac
    check_mac -->|true| mac_config
    
    makefile_start --> check_nt
    check_nt -->|true| windows_config
    check_nt -->|false| unix_config
    
    local_z3 --> z3_includes
    third_party_z3 --> z3_includes
    z3_includes --> all_objects
```

Sources: [makefile:16-34](), [makefile:22-26](), [makefile:36-44]()

### Z3 Integration Build Process

The build system handles Z3 integration through a multi-step process that ensures the Z3 library is available for linking.

```mermaid
sequenceDiagram
    participant Make as "makefile"
    participant Z3Src as "Z3 Source"
    participant Z3Bin as "$(Z3_BIN)libz3$(DLLEXT)"
    participant Target as "$(R)libz3$(DLLEXT)"
    participant Objects as "goomba objects"
    
    Make->>Z3Src: Check Z3_BIN and Z3_INCLUDE paths
    Make->>Z3Bin: Locate compiled Z3 library
    Make->>Target: Copy Z3 library to plugin directory
    Note over Make,Target: $(Q)$(CP) $? $@
    
    Make->>Objects: Compile with Z3 include paths
    Note over Make,Objects: CC_INCP += $(Z3_INCLUDE) $(Z3_INCLUDE)c++
    
    Make->>Objects: Link against copied Z3 library
    Note over Make,Objects: $(F)$(PROC)$(O): $(R)libz3$(DLLEXT)
```

Sources: [makefile:47-48](), [makefile:36-44](), [makefile:45]()

## Development Utilities

The codebase includes several utility functions designed for development, testing, and oracle generation workflows. For details, see [File Operations and Utilities](#7.2).

### File Processing Utilities

The `file.hpp` and `file.cpp` modules provide streaming file processing capabilities for handling large datasets without excessive memory usage.

| Function | Purpose | Input | Output |
|----------|---------|-------|---------|
| `create_minsns_file()` | Extract minsn list | `FILE *msynth_in` | `FILE *minsns_out` |
| `create_oracle_file()` | Generate oracle data | `FILE *minsns_in` | `FILE *oracle_out` |

Sources: [file.hpp:14-18]()

### Development Workflow Functions

```mermaid
graph LR
    subgraph "Input Processing"
        msynth_in["msynth_in<br/>FILE* input"]
        progress["REPORT_FREQ = 10000<br/>Progress reporting"]
    end
    
    subgraph "Intermediate Processing"
        minsns_out["minsns_out<br/>FILE* minsn list"]
        fingerprint["Fingerprint generation<br/>create_oracle_file()"]
    end
    
    subgraph "Oracle Generation"
        oracle_out["oracle_out<br/>FILE* serialized oracle"]
        memory_opt["Streaming fashion<br/>Low memory usage"]
    end
    
    msynth_in --> minsns_out
    progress --> minsns_out
    minsns_out --> fingerprint
    fingerprint --> oracle_out
    memory_opt --> oracle_out
```

Sources: [file.hpp:14-18](), [file.hpp:12]()

### Memory Management Strategy

The file processing utilities implement a streaming approach designed to handle large files without consuming excessive memory. This is achieved through:

- **Streaming Processing**: Files are processed in chunks rather than loaded entirely into memory
- **Progress Reporting**: Regular progress updates every `REPORT_FREQ` (10,000) operations [file.hpp:12]()
- **Resource Management**: Proper file handle management for long-running operations

Sources: [file.hpp:12-13]()

## Key Development APIs

### Build System Extension Points

Developers can extend the build system by understanding the key extension points and variables:

| Extension Point | Usage | Example |
|----------------|-------|---------|
| Additional Objects | Add to `O10=`, `O11=`, etc. [makefile:4-11]() | New processing modules |
| Include Paths | Modify `CC_INCP` for specific objects [makefile:36-44]() | External library headers |
| Platform Configs | Add platform-specific sections [makefile:16-34]() | New target platforms |
| Dependencies | Extend `MAKEDEP` lists [makefile:50-134]() | New header dependencies |

Sources: [makefile:4-11](), [makefile:16-34](), [makefile:36-44](), [makefile:50-134]()

### Module Integration Pattern

New modules should follow the established pattern visible in the makefile dependency structure:

```mermaid
graph TD
    subgraph "New Module Integration"
        new_module["$(F)new_module$(O)"]
        new_cpp["new_module.cpp"]
        new_hpp["new_module.hpp"]
    end
    
    subgraph "Required Dependencies"
        ida_deps["$(I)hexrays.hpp<br/>$(I)ida.hpp<br/>$(I)kernwin.hpp"]
        z3_deps["z3++_no_warn.h"]
        internal_deps["smt_convert.hpp<br/>optimizer.hpp"]
    end
    
    subgraph "Build Integration"
        object_var["O10=new_module"]
        include_path["$(F)new_module$(O): CC_INCP += $(Z3_INCLUDE)"]
        dependency_list["$(F)new_module$(O): dependencies"]
    end
    
    new_module --> ida_deps
    new_module --> z3_deps
    new_module --> internal_deps
    new_cpp --> object_var
    new_hpp --> include_path
    object_var --> dependency_list
```

Sources: [makefile:4-11](), [makefile:36-44](), [makefile:50-134]()

This development reference provides the foundation for understanding and extending the gooMBA plugin's architecture, build system, and utility functions.

---

