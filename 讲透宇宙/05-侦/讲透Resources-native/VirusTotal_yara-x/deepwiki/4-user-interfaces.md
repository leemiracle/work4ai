<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · page 4 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capi/include/yara_x.h](capi/include/yara_x.h)
- [capi/src/compiler.rs](capi/src/compiler.rs)
- [capi/src/lib.rs](capi/src/lib.rs)
- [capi/src/scanner.rs](capi/src/scanner.rs)
- [capi/src/tests.rs](capi/src/tests.rs)
- [cli/src/commands/check.rs](cli/src/commands/check.rs)
- [cli/src/commands/compile.rs](cli/src/commands/compile.rs)
- [cli/src/commands/fix.rs](cli/src/commands/fix.rs)
- [cli/src/commands/fmt.rs](cli/src/commands/fmt.rs)
- [cli/src/commands/mod.rs](cli/src/commands/mod.rs)
- [cli/src/commands/scan.rs](cli/src/commands/scan.rs)
- [cli/src/config.rs](cli/src/config.rs)
- [cli/src/help.rs](cli/src/help.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/tests/check.rs](cli/src/tests/check.rs)
- [cli/src/tests/debug.rs](cli/src/tests/debug.rs)
- [cli/src/tests/fmt.rs](cli/src/tests/fmt.rs)
- [cli/src/tests/mod.rs](cli/src/tests/mod.rs)
- [cli/src/tests/scan.rs](cli/src/tests/scan.rs)
- [cli/src/tests/testdata/duplicate_meta.yar](cli/src/tests/testdata/duplicate_meta.yar)
- [cli/src/walk.rs](cli/src/walk.rs)
- [go/compiler.go](go/compiler.go)
- [go/compiler_test.go](go/compiler_test.go)
- [go/example_test.go](go/example_test.go)
- [go/main.go](go/main.go)
- [go/scanner.go](go/scanner.go)
- [go/scanner_test.go](go/scanner_test.go)
- [lib/src/compiler/linters.rs](lib/src/compiler/linters.rs)
- [py/src/lib.rs](py/src/lib.rs)
- [py/tests/test_api.py](py/tests/test_api.py)
- [py/yara_x.pyi](py/yara_x.pyi)
- [site/content/blog/yara-x-just-got-faster/graph.png](site/content/blog/yara-x-just-got-faster/graph.png)
- [site/content/blog/yara-x-just-got-faster/index.md](site/content/blog/yara-x-just-got-faster/index.md)
- [site/content/blog/yara-x-just-got-smarter/index.md](site/content/blog/yara-x-just-got-smarter/index.md)
- [site/content/docs/api/c.md](site/content/docs/api/c.md)
- [site/content/docs/api/python.md](site/content/docs/api/python.md)
- [site/content/docs/cli/_index.md](site/content/docs/cli/_index.md)
- [site/content/docs/cli/commands.md](site/content/docs/cli/commands.md)
- [site/content/docs/cli/config.md](site/content/docs/cli/config.md)
- [site/hugo_stats.json](site/hugo_stats.json)

</details>



This page documents the user-facing interfaces provided by YARA-X, including the command-line interface (CLI), C API, and language bindings for Python, Go, and JavaScript/WASM. These interfaces allow users to interact with the YARA-X engine for scanning files, compiling rules, and performing other operations.

For information about the core engine internals, see [Core Engine](#2). For details about the module system, see [Module System](#3).

## Overview of User Interfaces

YARA-X provides several interfaces for users to interact with the system:

1. **Command-Line Interface (CLI)**: The `yr` command-line tool for scanning files, compiling rules, formatting YARA code, and more.
2. **C API**: A C-compatible API that allows integration with C/C++ applications.
3. **Python Bindings**: Python interface for using YARA-X in Python applications.
4. **Go Bindings**: Go interface for using YARA-X in Go applications.
5. **JavaScript/WASM**: WebAssembly-based bindings for browser and Node.js environments.
6. **Language Server**: IDE integration via the Language Server Protocol (LSP).

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface<br/>(yr)"]
        CAPI["C API<br/>(yara_x.h)"]
        PY["Python Bindings<br/>(yara_x module)"]
        GO["Go Bindings<br/>(yara_x package)"]
        JS["JS/WASM Bindings<br/>(@virustotal/yara-x)"]
        LS["Language Server<br/>(yr-ls)"]
    end
    
    subgraph "Core Engine"
        CORE["YARA-X Core Library"]
    end
    
    CLI --> CORE
    CAPI --> CORE
    PY --> CORE
    GO --> CAPI
    JS --> CORE
    LS --> CORE
    
    USER1["Command Line User"] --> CLI
    USER2["C/C++ Application"] --> CAPI
    USER3["Python Application"] --> PY
    USER4["Go Application"] --> GO
    USER5["Web/Node App"] --> JS
    USER6["IDE / VS Code"] --> LS
```

Sources:
- [cli/src/main.rs:1-94]()
- [capi/src/lib.rs:1-89]()
- [go/main.go:1-105]()
- [py/src/lib.rs:1-14]()

## Command-Line Interface

The YARA-X command-line interface is provided through the `yr` command. For details, see [Command-Line Interface](#4.1).

### Main Commands

| Command | Description |
|---------|-------------|
| `scan` | Scan files or directories with YARA rules [cli/src/commands/scan.rs:41-43]() |
| `compile` | Compile YARA rules to binary form [cli/src/commands/compile.rs:1-10]() |
| `check` | Check if YARA source files are syntactically correct [cli/src/commands/check.rs:1-10]() |
| `fmt` | Format YARA source files [cli/src/commands/fmt.rs:1-10]() |
| `dump` | Show data produced by YARA modules for a file [cli/src/commands/dump.rs:1-10]() |
| `fix` | Automatically fix warnings in YARA source [cli/src/commands/fix.rs:1-10]() |

Sources:
- [cli/src/commands/mod.rs:1-20]()
- [cli/src/commands/mod.rs:67-78]()

### Scan Command

The `scan` command is the primary entry point for rule execution. It supports parallel traversal via `ParWalker` and flexible output handling. For details, see [Scan Command](#4.1.1).

```mermaid
flowchart TD
    YR_SCAN["yr scan [cli/src/commands/scan.rs]"]
    WALKER["ParWalker [cli/src/walk.rs]"]
    SCANNER["Scanner [lib/src/scanner/mod.rs]"]
    OUTPUT["OutputHandler [cli/src/commands/scan.rs]"]
    
    YR_SCAN --> WALKER
    WALKER --> SCANNER
    SCANNER --> OUTPUT
    
    subgraph "Output Formats"
        TEXT["OutputFormats::Text"]
        JSON["OutputFormats::Json"]
        NDJSON["OutputFormats::Ndjson"]
    end
    
    OUTPUT --> TEXT
    OUTPUT --> JSON
    OUTPUT --> NDJSON
```

Sources:
- [cli/src/commands/scan.rs:30-38]()
- [cli/src/commands/scan.rs:41-128]()

## C API

The C API provides a way to integrate YARA-X into C/C++ applications. It's defined in the `yara_x.h` header file. For details, see [C API](#4.2).

### Core Opaque Structures

| Structure | Description |
|-----------|-------------|
| `YRX_COMPILER` | Compiles YARA source code [capi/include/yara_x.h:97]() |
| `YRX_RULES` | Represents compiled YARA rules [capi/include/yara_x.h:106]() |
| `YRX_SCANNER` | Scans data with compiled rules [capi/include/yara_x.h:109]() |

```mermaid
classDiagram
    class YRX_COMPILER {
        +yrx_compiler_create()
        +yrx_compiler_add_source()
        +yrx_compiler_build()
    }
    
    class YRX_RULES {
        +yrx_rules_serialize()
        +yrx_rules_deserialize()
        +yrx_rules_destroy()
    }
    
    class YRX_SCANNER {
        +yrx_scanner_create()
        +yrx_scanner_scan()
        +yrx_scanner_set_timeout()
    }
    
    YRX_COMPILER --> YRX_RULES : produces
    YRX_RULES --> YRX_SCANNER : initializes
```

Sources:
- [capi/include/yara_x.h:17-117]()
- [capi/src/lib.rs:218-234]()

## Python Bindings

The Python bindings use `pyo3` to provide a native feel while leveraging the Rust engine. For details, see [Python Bindings](#4.3).

- **Classes**: `Compiler`, `Rules`, `Scanner`, `Formatter`.
- **Features**: Memory pinning for `Rules` objects, Protobuf-to-Python dict conversion for module outputs, and integrated linter support.

Sources:
- [py/src/lib.rs:92-175]()
- [py/src/lib.rs:208-220]()

## Go Bindings

The Go bindings provide a idiomatic interface using CGO. For details, see [Go Bindings](#4.4).

- **Concurrency**: Uses `runtime.LockOSThread` to handle thread-local error states from the C API.
- **Memory**: Uses `runtime.SetFinalizer` for automatic memory management of opaque C pointers.
- **Callbacks**: Implements `cgo.Handle` to pass Go callbacks to the scanning engine.

Sources:
- [go/main.go:123-131]()
- [go/main.go:203-209]()
- [go/compiler.go:13-38]()

## JavaScript/WASM and Language Server

- **JavaScript/WASM**: Provides `@virustotal/yara-x` via `wasm-bindgen`, powering the browser-based playground. For details, see [JavaScript/WASM Bindings and Playground](#4.5).
- **Language Server**: The `yr-ls` tool implements the Language Server Protocol for IDE features like diagnostics, hover, and completion. For details, see [Language Server](#4.6).

Sources:
- [site/hugo_stats.json:1-70]()
- [cli/src/commands/mod.rs:1-20]()

## Common Configuration

The CLI and various interfaces can be configured via `.yara-x.toml`. This file controls formatting, linter rules, and warning suppression.

Sources:
- [cli/src/config.rs:1-40]()
- [cli/src/help.rs:29-35]()

---

