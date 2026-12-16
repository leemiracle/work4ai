<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · page 6 Compiler Infrastructure · fetched 2026-11-17 -->

# Compiler Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/analyzer/infinite-loop.cc](gcc/analyzer/infinite-loop.cc)
- [gcc/c-family/c-opts.cc](gcc/c-family/c-opts.cc)
- [gcc/c-family/c.opt](gcc/c-family/c.opt)
- [gcc/common.opt](gcc/common.opt)
- [gcc/config/aarch64/aarch64-cores.def](gcc/config/aarch64/aarch64-cores.def)
- [gcc/config/aarch64/aarch64-cost-tables.h](gcc/config/aarch64/aarch64-cost-tables.h)
- [gcc/config/aarch64/aarch64-tune.md](gcc/config/aarch64/aarch64-tune.md)
- [gcc/config/aarch64/tuning_models/cortexa320.h](gcc/config/aarch64/tuning_models/cortexa320.h)
- [gcc/config/aarch64/tuning_models/hip12.h](gcc/config/aarch64/tuning_models/hip12.h)
- [gcc/config/i386/x-mingw32](gcc/config/i386/x-mingw32)
- [gcc/config/rs6000/aix71.h](gcc/config/rs6000/aix71.h)
- [gcc/config/rs6000/aix72.h](gcc/config/rs6000/aix72.h)
- [gcc/config/rs6000/aix73.h](gcc/config/rs6000/aix73.h)
- [gcc/config/rs6000/darwin.opt](gcc/config/rs6000/darwin.opt)
- [gcc/config/rs6000/mma.md](gcc/config/rs6000/mma.md)
- [gcc/config/rs6000/rs6000-builtin.cc](gcc/config/rs6000/rs6000-builtin.cc)
- [gcc/config/rs6000/rs6000-builtins.def](gcc/config/rs6000/rs6000-builtins.def)
- [gcc/config/rs6000/rs6000-c.cc](gcc/config/rs6000/rs6000-c.cc)
- [gcc/config/rs6000/rs6000-cpus.def](gcc/config/rs6000/rs6000-cpus.def)
- [gcc/config/rs6000/rs6000-gen-builtins.cc](gcc/config/rs6000/rs6000-gen-builtins.cc)
- [gcc/config/rs6000/rs6000-opts.h](gcc/config/rs6000/rs6000-opts.h)
- [gcc/config/rs6000/rs6000-overload.def](gcc/config/rs6000/rs6000-overload.def)
- [gcc/config/rs6000/rs6000-protos.h](gcc/config/rs6000/rs6000-protos.h)
- [gcc/config/rs6000/rs6000-tables.opt](gcc/config/rs6000/rs6000-tables.opt)
- [gcc/config/rs6000/rs6000.cc](gcc/config/rs6000/rs6000.cc)
- [gcc/config/rs6000/rs6000.opt](gcc/config/rs6000/rs6000.opt)
- [gcc/config/rs6000/sync.md](gcc/config/rs6000/sync.md)
- [gcc/config/rs6000/sysv4.opt](gcc/config/rs6000/sysv4.opt)
- [gcc/cp/contracts.cc](gcc/cp/contracts.cc)
- [gcc/cp/contracts.h](gcc/cp/contracts.h)
- [gcc/diagnostic.h](gcc/diagnostic.h)
- [gcc/diagnostics/buffering.h](gcc/diagnostics/buffering.h)
- [gcc/diagnostics/client-data-hooks.h](gcc/diagnostics/client-data-hooks.h)
- [gcc/diagnostics/context.cc](gcc/diagnostics/context.cc)
- [gcc/diagnostics/context.h](gcc/diagnostics/context.h)
- [gcc/diagnostics/html-sink.cc](gcc/diagnostics/html-sink.cc)
- [gcc/diagnostics/kinds.h](gcc/diagnostics/kinds.h)
- [gcc/diagnostics/lazy-paths.cc](gcc/diagnostics/lazy-paths.cc)
- [gcc/diagnostics/logical-locations.h](gcc/diagnostics/logical-locations.h)
- [gcc/diagnostics/macro-unwinding.h](gcc/diagnostics/macro-unwinding.h)
- [gcc/diagnostics/option-classifier.cc](gcc/diagnostics/option-classifier.cc)
- [gcc/diagnostics/option-classifier.h](gcc/diagnostics/option-classifier.h)
- [gcc/diagnostics/option-id-manager.h](gcc/diagnostics/option-id-manager.h)
- [gcc/diagnostics/output-spec.cc](gcc/diagnostics/output-spec.cc)
- [gcc/diagnostics/output-spec.h](gcc/diagnostics/output-spec.h)
- [gcc/diagnostics/physical-location-maker.cc](gcc/diagnostics/physical-location-maker.cc)
- [gcc/diagnostics/physical-location-maker.h](gcc/diagnostics/physical-location-maker.h)
- [gcc/diagnostics/sarif-sink.cc](gcc/diagnostics/sarif-sink.cc)
- [gcc/diagnostics/selftest-logical-locations.cc](gcc/diagnostics/selftest-logical-locations.cc)
- [gcc/diagnostics/selftest-logical-locations.h](gcc/diagnostics/selftest-logical-locations.h)
- [gcc/diagnostics/state-graphs-to-dot.cc](gcc/diagnostics/state-graphs-to-dot.cc)
- [gcc/diagnostics/text-sink.cc](gcc/diagnostics/text-sink.cc)
- [gcc/doc/extend.texi](gcc/doc/extend.texi)
- [gcc/doc/invoke.texi](gcc/doc/invoke.texi)
- [gcc/json-diagnostic.cc](gcc/json-diagnostic.cc)
- [gcc/json-diagnostic.h](gcc/json-diagnostic.h)
- [gcc/libgdiagnostics.cc](gcc/libgdiagnostics.cc)
- [gcc/opts-diagnostic.cc](gcc/opts-diagnostic.cc)
- [gcc/opts-diagnostic.h](gcc/opts-diagnostic.h)
- [gcc/opts.cc](gcc/opts.cc)
- [gcc/pretty-print-markup-json.h](gcc/pretty-print-markup-json.h)
- [gcc/testsuite/g++.dg/analyzer/malloc.C](gcc/testsuite/g++.dg/analyzer/malloc.C)
- [gcc/testsuite/g++.dg/cpp26/cplusplus.C](gcc/testsuite/g++.dg/cpp26/cplusplus.C)
- [gcc/testsuite/g++.dg/cpp29/cplusplus.C](gcc/testsuite/g++.dg/cpp29/cplusplus.C)
- [gcc/testsuite/g++.dg/cpp2a/lambda-uneval30.C](gcc/testsuite/g++.dg/cpp2a/lambda-uneval30.C)
- [gcc/testsuite/gcc.dg/autopar/runtime-auto.c](gcc/testsuite/gcc.dg/autopar/runtime-auto.c)
- [gcc/testsuite/gcc.dg/plugin/location-overflow-test-3.c](gcc/testsuite/gcc.dg/plugin/location-overflow-test-3.c)
- [gcc/testsuite/gcc.dg/sarif-output/ice-pr124014.c](gcc/testsuite/gcc.dg/sarif-output/ice-pr124014.c)
- [gcc/testsuite/gcc.target/powerpc/acmp-tst-32bit.c](gcc/testsuite/gcc.target/powerpc/acmp-tst-32bit.c)
- [gcc/testsuite/gcc.target/powerpc/acmp-tst-indexed.c](gcc/testsuite/gcc.target/powerpc/acmp-tst-indexed.c)
- [gcc/testsuite/gcc.target/powerpc/acmp-tst.c](gcc/testsuite/gcc.target/powerpc/acmp-tst.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-build-dmr.c](gcc/testsuite/gcc.target/powerpc/dmf-build-dmr.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-builtin-1.c](gcc/testsuite/gcc.target/powerpc/dmf-builtin-1.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-builtin-2.c](gcc/testsuite/gcc.target/powerpc/dmf-builtin-2.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-builtin.c](gcc/testsuite/gcc.target/powerpc/dmf-builtin.c)
- [gcc/testsuite/gcc.target/powerpc/future-3.c](gcc/testsuite/gcc.target/powerpc/future-3.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-1.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-1.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-2.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-2.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-3.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-3.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_vect_1.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_vect_1.c)
- [gcc/testsuite/lib/g++-dg.exp](gcc/testsuite/lib/g++-dg.exp)
- [gcc/tree-logical-location.cc](gcc/tree-logical-location.cc)
- [gcc/tree-logical-location.h](gcc/tree-logical-location.h)
- [gcc/tree-parloops.cc](gcc/tree-parloops.cc)

</details>



## Purpose and Scope

This page documents the core infrastructure systems that support all phases of GCC compilation. These systems provide essential services used throughout the compiler: command-line option processing, diagnostic message generation and formatting, and source location tracking. This infrastructure is language-independent and used by all frontends (C, C++, Fortran, Ada, Rust, etc.).

For language-specific details, see the child pages:
- [Command-Line Options and Configuration](#6.1) — Details on option definition, parsing, and the driver.
- [Diagnostics System](#6.2) — Details on error reporting, pretty printing, and output sinks.
- [Source Location Tracking](#6.3) — Details on `location_t` encoding and `line_maps`.

## Architecture Overview

The compiler infrastructure consists of three major subsystems that work together to provide a consistent interface across all stages of the pipeline:

Title: "Compiler Infrastructure Subsystems and Code Entities"
```mermaid
graph TB
    subgraph "Option Processing Namespace"
        OPT_FILES["OptionFiles common.opt"]
        OPTS_CC["opts.cc:decode_cmdline_options"]
        C_OPTS["c-opts.cc:c_common_handle_option"]
        GLOBAL_OPTS["global_options struct"]
    end
    
    subgraph "Diagnostics Namespace"
        DIAG_CTX["diagnostic_context struct"]
        TEXT_SINK["text_sink class"]
        SARIF_SINK["sarif_sink class"]
        HTML_SINK["html_sink class"]
        LANG_ERROR["cp/error.cc"]
    end
    
    subgraph "Location Tracking Namespace"
        LOCATION_T["location_t typedef"]
        LINE_MAPS["line_maps struct"]
        ORDINARY_MAP["line_map_ordinary struct"]
        MACRO_MAP["line_map_macro struct"]
        FILE_CACHE["file_cache class"]
    end
    
    OPT_FILES --> OPTS_CC
    OPTS_CC --> GLOBAL_OPTS
    OPTS_CC --> C_OPTS
    
    DIAG_CTX --> TEXT_SINK
    DIAG_CTX --> SARIF_SINK
    DIAG_CTX --> HTML_SINK
    LANG_ERROR --> DIAG_CTX
    
    LOCATION_T --> LINE_MAPS
    LINE_MAPS --> ORDINARY_MAP
    LINE_MAPS --> MACRO_MAP
    LINE_MAPS --> FILE_CACHE
    
    GLOBAL_OPTS -.configures.-> DIAG_CTX
    LOCATION_T -.provides.-> DIAG_CTX
```

Sources: [gcc/opts.cc:1-100](), [gcc/c-family/c-opts.cc:1-100](), [gcc/diagnostic.h:1-200](), [gcc/input.h:1-100]()

## Command-Line Options and Configuration

GCC uses a declarative approach for option management. Options are defined in `.opt` files (e.g., `common.opt`, `c.opt`) and translated into C code at build time. This system handles parsing, validation, and storage of flags in the `global_options` structure.

The `decode_cmdline_options` function in [gcc/opts.cc:1180-1250]() is the entry point for turning raw `argv` strings into structured `cl_decoded_option` packets. These are then dispatched to handlers like `c_common_handle_option` for language-specific flags.

For details, see [Command-Line Options and Configuration](#6.1).

| Component | File Path | Role |
|-----------|-----------|------|
| Common Options | [gcc/common.opt:1-200]() | General flags like `-O2`, `-g`, `-f*`. |
| C-Family Options | [gcc/c-family/c.opt:1-200]() | C/C++/ObjC specific flags like `-std=c++20`. |
| Tuning Params | [gcc/params.opt:1-100]() | Internal thresholds and limits. |
| Core Parser | [gcc/opts.cc:1-500]() | Logic for matching strings to option IDs. |

Sources: [gcc/common.opt:1-200](), [gcc/c-family/c.opt:1-200](), [gcc/opts.cc:1-500](), [gcc/params.opt:1-100]()

## Diagnostics System

The diagnostics system provides a unified way to report errors, warnings, and notes. It is centered around the `diagnostic_context` structure defined in [gcc/diagnostic.h:160-288](). This system supports rich features like colorized output, fix-it hints, and structured output formats (SARIF/JSON) implemented in files like [gcc/diagnostics/sarif-sink.cc:1-100]().

Language frontends often extend this system. For example, the C++ frontend in [gcc/cp/error.cc:1-500]() provides specialized formatting for template types and constexpr evaluation traces.

For details, see [Diagnostics System](#6.2).

Title: "Diagnostics Sinks and Context Architecture"
```mermaid
graph LR
    subgraph "Output Sinks"
        TS["text_sink<br/>diagnostics/text-sink.cc"]
        SS["sarif_sink<br/>diagnostics/sarif-sink.cc"]
        HS["html_sink<br/>diagnostics/html-sink.cc"]
    end
    
    subgraph "Core API"
        DC["diagnostic_context"]
        RP["rich_location"]
        PP["pretty_printer"]
    end

    DC --> TS
    DC --> SS
    DC --> HS
    RP --> DC
    PP --> DC
```

Sources: [gcc/diagnostic.h:160-288](), [gcc/diagnostics/text-sink.cc:1-100](), [gcc/diagnostics/sarif-sink.cc:1-100](), [gcc/cp/error.cc:1-500]()

## Source Location Tracking

GCC tracks source locations using a highly compressed 32-bit `location_t` type. This value serves as an index into the `line_table` (a `line_maps` structure), which maps these IDs back to physical file paths, line numbers, and column positions.

The system distinguishes between "ordinary" maps (representing physical files) and "macro" maps (representing macro expansions). This allows GCC to print full "expanded from..." backtraces for macro-heavy code. The `file_cache` system in [gcc/input.cc:142-234]() provides efficient random access to source lines for printing context.

For details, see [Source Location Tracking](#6.3).

| Entity | Definition | Purpose |
|--------|------------|---------|
| `location_t` | [gcc/input.h:20-75]() | 32-bit opaque handle for a source point. |
| `line_maps` | [libcpp/include/line-map.h:100-500]() | Global table of all source locations. |
| `rich_location` | [libcpp/include/line-map.h:1504]() | Encapsulates multiple ranges and fix-it hints. |
| `file_cache` | [gcc/input.cc:142-234]() | Buffers source text for diagnostic display. |

Sources: [gcc/input.h:20-75](), [libcpp/include/line-map.h:1-1504](), [gcc/input.cc:142-234]()

## Cross-Cutting Integration

The infrastructure components are tightly coupled. For example, the `diagnostic_context` relies on `location_t` to find source text via the `file_cache`, and the option processing system determines whether specific warnings (defined in `.opt` files) are enabled before the diagnostic system emits them.

Title: "Cross-Cutting Diagnostic and Location Pipeline"
```mermaid
sequenceDiagram
    participant D as Driver/Options (opts.cc)
    participant F as Frontend (c-family/c-opts.cc)
    participant L as LineMaps (line-map.h)
    participant C as FileCache (input.cc)
    participant X as DiagnosticContext (diagnostic.h)

    D->>D: Parse -Wunused (common.opt)
    F->>L: Generate location_t for token
    F->>X: warning_at(loc, OPT_Wunused, "...")
    X->>D: Is OPT_Wunused enabled?
    D-->>X: Yes
    X->>L: expand_location(loc)
    L-->>X: {file, line, col}
    X->>C: get_source_line(file, line)
    C-->>X: "int x; // unused"
    X->>X: Print colorized error to terminal
```

Sources: [gcc/opts.cc:1-100](), [gcc/diagnostic.h:1-200](), [gcc/input.cc:1-200]()

---

