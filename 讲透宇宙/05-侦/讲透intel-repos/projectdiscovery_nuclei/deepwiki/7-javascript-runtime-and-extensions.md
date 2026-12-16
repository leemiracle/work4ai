<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 7 JavaScript Runtime and Extensions · fetched 2026-11-19 -->

# JavaScript Runtime and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/advanced/advanced.go](examples/advanced/advanced.go)
- [pkg/js/compiler/compiler.go](pkg/js/compiler/compiler.go)
- [pkg/js/compiler/compiler_test.go](pkg/js/compiler/compiler_test.go)
- [pkg/js/compiler/init.go](pkg/js/compiler/init.go)
- [pkg/js/compiler/non-pool.go](pkg/js/compiler/non-pool.go)
- [pkg/js/compiler/pool.go](pkg/js/compiler/pool.go)
- [pkg/js/compiler/pool_test.go](pkg/js/compiler/pool_test.go)
- [pkg/js/compiler/session.go](pkg/js/compiler/session.go)
- [pkg/js/devtools/scrapefuncs/README.md](pkg/js/devtools/scrapefuncs/README.md)
- [pkg/js/generated/go/libbytes/bytes.go](pkg/js/generated/go/libbytes/bytes.go)
- [pkg/js/generated/go/libfs/fs.go](pkg/js/generated/go/libfs/fs.go)
- [pkg/js/global/helpers.go](pkg/js/global/helpers.go)
- [pkg/js/global/scripts.go](pkg/js/global/scripts.go)
- [pkg/protocols/code/code.go](pkg/protocols/code/code.go)
- [pkg/protocols/code/code_test.go](pkg/protocols/code/code_test.go)
- [pkg/protocols/code/helpers.go](pkg/protocols/code/helpers.go)
- [pkg/protocols/javascript/js.go](pkg/protocols/javascript/js.go)
- [pkg/protocols/protocols.go](pkg/protocols/protocols.go)
- [pkg/templates/fuzz_harness.go](pkg/templates/fuzz_harness.go)
- [pkg/tmplexec/flow/vm.go](pkg/tmplexec/flow/vm.go)

</details>



## Purpose and Scope

This document describes Nuclei's JavaScript integration capabilities, including the JavaScript protocol for template execution, the Goja runtime environment, and the built-in protocol library system (LDAP, SSH, SMB, Kerberos, MySQL, etc.). This page covers the JavaScript protocol (`pkg/protocols/javascript`), the Code protocol (`pkg/protocols/code`), and the underlying `compiler` package that manages the execution lifecycle.

For information about protocol handlers in general, see [Protocol Handlers](#4). For details on template structure and syntax, see [Template Structure and Syntax](#3.1).

---

## Architecture Overview

Nuclei's JavaScript runtime provides two distinct protocol execution mechanisms: the **JavaScript Protocol** for pure ECMAScript 5.1 execution via Goja, and the **Code Protocol** for multi-language script execution via Gozero (which may include JavaScript as one of its engines). Both leverage a shared runtime pooling infrastructure and protocol library ecosystem.

### High-Level Component Relationships

```mermaid
graph TB
    subgraph "Protocol Implementations"
        JSRequest["javascript.Request"]
        CodeRequest["code.Request"]
    end
    
    subgraph "Compilation Layer"
        Compiler["compiler.Compiler"]
        SourceAutoMode["SourceAutoMode()"]
        SourceIIFEMode["SourceIIFEMode()"]
        GojaProgram["*goja.Program"]
    end
    
    subgraph "Runtime Pooling"
        SyncPool["sync.Pool (gojapool)"]
        SizedPool["pooljsc (AdaptiveWaitGroup)"]
        PoolingConcurrency["PoolingJsVmConcurrency"]
    end
    
    subgraph "Execution Delegation"
        ExecuteProgram["ExecuteProgram()"]
        PooledExec["executeWithPoolingProgram()"]
        NonPooledExec["executeWithoutPooling()"]
    end
    
    subgraph "Goja Runtime"
        Runtime["*goja.Runtime"]
        RequireRegistry["require.RegisterNativeModule"]
        NativeModules["Native Modules (lib*)"]
    end
    
    subgraph "Protocol Libraries"
        LibLDAP["libldap"]
        LibMySQL["libmysql"]
        LibPostgres["libpostgres"]
        More["20+ more libraries"]
    end
    
    JSRequest --> Compiler
    CodeRequest --> Compiler
    
    Compiler --> SourceAutoMode
    Compiler --> SourceIIFEMode
    SourceAutoMode --> GojaProgram
    SourceIIFEMode --> GojaProgram
    
    GojaProgram --> ExecuteProgram
    ExecuteProgram --> PooledExec
    ExecuteProgram --> NonPooledExec
    
    PooledExec --> SizedPool
    NonPooledExec --> SyncPool
    
    SizedPool --> SyncPool
    SyncPool --> Runtime
    
    PooledExec --> Runtime
    NonPooledExec --> Runtime
    
    Runtime --> RequireRegistry
    RequireRegistry --> NativeModules
    
    NativeModules --> LibLDAP
    NativeModules --> LibMySQL
    NativeModules --> LibPostgres
    NativeModules --> More
    
    PoolingConcurrency -.configures.-> SizedPool
```

**Sources:** [pkg/js/compiler/pool.go:18-111](), [pkg/js/compiler/compiler.go:21-30](), [pkg/js/compiler/compiler.go:163-174]()

---

## Runtime Pooling Architecture

Nuclei uses a two-tier pooling strategy to manage JavaScript runtimes: an unbounded `sync.Pool` (`gojapool`) for recycling `goja.Runtime` objects and an `AdaptiveWaitGroup` (`pooljsc`) for strict concurrency control.

### Dual-Pool Design

The system distinguishes between scripts that use the `Export` or `ExportAs` tokens and those that do not. Scripts with these tokens are eligible for the pooled execution path, which uses a sized workpool to prevent resource exhaustion.

```mermaid
graph TB
    subgraph "Execution Logic"
        ExecuteProgram["ExecuteProgram()"]
        TokenCheck{{"Has Export/ExportAs?"}}
    end

    subgraph "Pooled Path"
        SizedPoolAdd["pooljsc.AddWithContext()"]
        SyncPoolGet1["gojapool.Get()"]
        ExecutePooled["executeWithPoolingProgram()"]
        SizedPoolDone["pooljsc.Done()"]
    end
    
    subgraph "Non-Pooled Path"
        SyncPoolGet2["gojapool.Get()"]
        ExecuteNonPooled["executeWithoutPooling()"]
    end
    
    subgraph "Resources"
        GojaPool["gojapool (sync.Pool)"]
        AdaptiveWG["pooljsc (AdaptiveWaitGroup)"]
    end
    
    ExecuteProgram --> TokenCheck
    
    TokenCheck -->|"Yes"| SizedPoolAdd
    SizedPoolAdd --> AdaptiveWG
    AdaptiveWG --> SyncPoolGet1
    
    TokenCheck -->|"No"| SyncPoolGet2
    
    SyncPoolGet1 --> GojaPool
    SyncPoolGet2 --> GojaPool
    
    GojaPool --> ExecutePooled
    GojaPool --> ExecuteNonPooled
    
    ExecutePooled --> SizedPoolDone
```

**Sources:** [pkg/js/compiler/pool.go:90-94](), [pkg/js/compiler/pool.go:96-111](), [pkg/js/compiler/pool.go:114-165](), [pkg/js/compiler/non-pool.go:18-37]()

### Concurrency Management

| Component | File Reference | Purpose |
|----------|----------------|---------|
| `gojapool` | [pkg/js/compiler/pool.go:90]() | `sync.Pool` that stores and reuses `*goja.Runtime` instances. |
| `pooljsc` | [pkg/js/compiler/pool.go:76]() | `AdaptiveWaitGroup` used to limit the number of concurrent JS VMs. |
| `ephemeraljsc` | [pkg/js/compiler/non-pool.go:12]() | Separate concurrency limiter for non-pooled (legacy) JS execution. |

**Sources:** [pkg/js/compiler/pool.go:76-94](), [pkg/js/compiler/non-pool.go:11-16]()

---

## JavaScript Protocol

The JavaScript Protocol enables execution of ECMAScript code directly within templates. It supports initialization, pre-conditions, and main execution phases.

### Request Structure

The `javascript.Request` struct defines the template fields:

| Field | YAML Key | Description |
|-------|----------|-------------|
| `Init` | `init` | JS code executed after compilation but before target execution [pkg/protocols/javascript/js.go:58](). |
| `PreCondition` | `pre-condition` | Condition evaluated before sending the request [pkg/protocols/javascript/js.go:62](). |
| `Code` | `code` | The main JavaScript logic to execute [pkg/protocols/javascript/js.go:69](). |
| `Args` | `args` | Map of arguments passed into the JS environment [pkg/protocols/javascript/js.go:66](). |

**Sources:** [pkg/protocols/javascript/js.go:45-101]()

### Execution Lifecycle

1. **Compile**: The `Compile` method prepares payloads and compiles the JS code into `goja.Program` [pkg/protocols/javascript/js.go:104-182]().
2. **Init**: If `Init` code exists, it is executed once to prepare payloads or setup [pkg/protocols/javascript/js.go:147-165]().
3. **Execute**: The `ExecuteWithResults` method runs the compiled script against a target, using the pooling system [pkg/protocols/javascript/js.go:275-300]().

---

## Code Protocol (Multi-Engine)

The Code protocol (`pkg/protocols/code`) allows running external scripts (Python, Bash, etc.) using the `gozero` sandbox engine, while still supporting JavaScript pre-conditions.

### Component Relationship

```mermaid
graph LR
    subgraph "code.Request"
        Source["Source (Snippet/File)"]
        Engine["Engine (python3, sh, etc)"]
        PreCond["PreCondition (JS)"]
    end
    
    subgraph "Execution"
        Gozero["gozero.Gozero"]
        JSCompiler["compiler.SourceAutoMode"]
    end
    
    Source --> Gozero
    Engine --> Gozero
    PreCond --> JSCompiler
```

**Sources:** [pkg/protocols/code/code.go:55-83](), [pkg/protocols/code/code.go:86-126](), [pkg/protocols/code/code.go:159-165]()

---

## Protocol Library System

Nuclei provides a robust set of "native" libraries that bridge the Goja runtime to Go's network and system capabilities. These are registered as native modules and can be accessed via `require()`.

### Library Registration

Libraries are imported as blank imports in the compiler pool to trigger their `init()` functions, which register them with the Goja `require` system.

| Category | Example Libraries | Source Reference |
|----------|-------------------|------------------|
| **Databases** | `libmysql`, `libpostgres`, `libmssql`, `libredis`, `liboracle` | [pkg/js/compiler/pool.go:29-36]() |
| **Network/Auth** | `libssh`, `libldap`, `libkerberos`, `libsmb`, `libikev2` | [pkg/js/compiler/pool.go:24-42]() |
| **System** | `libfs`, `libbytes`, `libstructs` | [pkg/js/compiler/pool.go:18-43]() |

**Sources:** [pkg/js/compiler/pool.go:18-47]()

### Global Helpers

Beyond libraries, Nuclei injects global functions into every JS runtime:
- `log(msg)`: Prints debugging information to stdout [pkg/js/global/scripts.go:74-92]().
- `Rand(n)`: Generates random bytes [pkg/js/global/scripts.go:47-58]().
- `isPortOpen(host, port)`: Checks TCP port status using the Nuclei dialer [pkg/js/global/scripts.go:114-143]().
- `ExportAs(key, value)`: Maps a value to the template results [pkg/js/compiler/pool.go:170-185]().

**Sources:** [pkg/js/global/scripts.go:45-143](), [pkg/js/compiler/pool.go:168-185]()

---

## Child Pages

For more detailed information, see:
- [JavaScript Protocol Libraries](#7.1) — Detailed API reference for the 20+ protocol libraries, including networking and filesystem APIs.
- [Writing JavaScript Templates](#7.2) — A practical guide for template authors on how to use protocol functions, handle results, and use the `Export` system.

---

