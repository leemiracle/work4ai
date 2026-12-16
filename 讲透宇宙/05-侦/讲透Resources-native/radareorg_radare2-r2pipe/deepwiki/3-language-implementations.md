<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-r2pipe · page 3 Language Implementations · fetched 2026-11-16 -->

# Language Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/r2pipe.csproj.nuspec](dotnet/r2pipe.csproj.nuspec)
- [nodejs/r2pipe/examples/test-r2io-plugin.js](nodejs/r2pipe/examples/test-r2io-plugin.js)
- [nodejs/r2pipe/examples/test-simple.js](nodejs/r2pipe/examples/test-simple.js)
- [nodejs/r2pipe/index.js](nodejs/r2pipe/index.js)
- [nodejs/r2pipe/package.json](nodejs/r2pipe/package.json)
- [nodejs/r2pipe/r2pipe.d.ts](nodejs/r2pipe/r2pipe.d.ts)
- [nodejs/r2pipe/testsuite/package.json](nodejs/r2pipe/testsuite/package.json)
- [python/Makefile](python/Makefile)
- [python/examples/test2.py](python/examples/test2.py)
- [python/python-wrapper](python/python-wrapper)
- [python/r2pipe/__init__.py](python/r2pipe/__init__.py)
- [python/r2pipe/native.py](python/r2pipe/native.py)
- [python/r2pipe/open_async.py](python/r2pipe/open_async.py)
- [python/r2pipe/open_base.py](python/r2pipe/open_base.py)
- [python/r2pipe/open_sync.py](python/r2pipe/open_sync.py)
- [python/test/race.py](python/test/race.py)
- [python/test/race.sh](python/test/race.sh)
- [swift/.swift-version](swift/.swift-version)
- [swift/Makefile](swift/Makefile)
- [swift/README.md](swift/README.md)
- [swift/ccall/main.swift](swift/ccall/main.swift)
- [swift/main.swift](swift/main.swift)
- [typescript/Makefile](typescript/Makefile)
- [typescript/README.md](typescript/README.md)
- [typescript/package-lock.json](typescript/package-lock.json)
- [typescript/package.json](typescript/package.json)
- [typescript/test-http.ts](typescript/test-http.ts)
- [typescript/test-local.ts](typescript/test-local.ts)
- [typescript/test-spawn.ts](typescript/test-spawn.ts)
- [typescript/tsconfig.json](typescript/tsconfig.json)

</details>



This page provides a comprehensive overview of all language-specific r2pipe implementations available in the radare2-r2pipe repository. These bindings enable developers to interact with radare2 from their preferred programming language through various communication backends including HTTP, TCP, process spawning, and native library integration.

For detailed documentation of the core r2pipe architecture and communication methods, see [Core Architecture and Concepts](#2). For specific implementation guides, see the individual language sections [3.1](#3.1) through [3.9](#3.9).

## Implementation Maturity Levels

The r2pipe language implementations can be categorized into four maturity tiers based on feature completeness, maintenance status, and production readiness:

```mermaid
graph TB
    subgraph "Tier_1"["🟢 Production Ready"]
        PYTHON["Python<br/>r2pipe/__init__.py<br/>Full feature set"]
        NODEJS["NodeJS<br/>index.js + promise.js<br/>Complete async support"]
        TYPESCRIPT["TypeScript<br/>dist/index.js<br/>Type-safe API"]
    end
    
    subgraph "Tier_2"["🟡 Platform Specific"]
        SWIFT["Swift<br/>Sources/r2pipe/<br/>iOS/macOS focused"]
        JAVA["Java<br/>Maven integration<br/>JNI + Process"]
        DOTNET[".NET<br/>Multiple projects<br/>Portable + Full"]
    end
    
    subgraph "Tier_3"["🔵 Systems Programming"]
        GO["Go<br/>Native + CGO<br/>Error handling"]
        RUST["Rust<br/>Early stage<br/>Async planned"]
        C["C<br/>libr_socket based<br/>Foundation layer"]
    end
    
    subgraph "Tier_4"["🟠 Specialized/Academic"]
        OTHERS["newLISP, Haskell<br/>Ruby, Vala, D<br/>Zig, V<br/>Proof of concept"]
    end
```

**Sources:** [python/r2pipe/__init__.py:1-159](), [nodejs/r2pipe/index.js:1-562](), [typescript/package.json:1-44](), [swift/main.swift:1-117]()

## Communication Backend Support Matrix

Each language implementation supports different communication backends for connecting to radare2 instances:

| Language | Process Spawn | HTTP | TCP | Native/CCCall | Environment Pipes |
|----------|:-------------:|:----:|:---:|:-------------:|:----------------:|
| **Python** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **NodeJS** | ✅ | ✅ | ✅ | ❌ | ✅ |
| **TypeScript** | ✅ | ✅ | ✅ | ❌ | ✅ |
| **Swift** | ✅ | ✅ | ❌ | ✅ | ✅ |
| **Java** | ✅ | ✅ | ❌ | ✅ | ❌ |
| **.NET** | ✅ | ✅ | ❌ | ❌ | ✅ |
| **Go** | ✅ | ✅ | ✅ | ✅ | ❌ |
| **Rust** | 🚧 | 🚧 | 🚧 | ❌ | ❌ |
| **C** | ✅ | ❌ | ❌ | ❌ | ✅ |

**Sources:** [python/r2pipe/open_sync.py:39-91](), [nodejs/r2pipe/index.js:435-496](), [swift/main.swift:9-83]()

## Core Language Implementation Architecture

The following diagram shows how different language implementations map to the core r2pipe communication patterns:

```mermaid
graph TD
    subgraph "Client_Applications"["Client Applications"]
        APP_PY["Python App<br/>import r2pipe<br/>r = r2pipe.open()"]
        APP_JS["NodeJS App<br/>const r2pipe = require('r2pipe')<br/>r2pipe.open()"]
        APP_TS["TypeScript App<br/>import * as r2pipe<br/>await r2pipe.open()"]
        APP_SWIFT["Swift App<br/>R2Pipe('/bin/ls')<br/>r2p.cmd()"]
    end
    
    subgraph "Implementation_Classes"["Core Implementation Classes"]
        OPEN_SYNC["OpenSync<br/>python/open_sync.py<br/>_cmd_process(), _cmd_http()"]
        OPEN_ASYNC["OpenAsync<br/>python/open_async.py<br/>async _cmd_coro()"]
        R2BIND["r2bind()<br/>nodejs/index.js<br/>pipeCmd(), httpCmd()"]
        TS_BASE["R2PipeBase<br/>typescript/base.js<br/>Abstract interface"]
    end
    
    subgraph "Command_Methods"["Command Execution Methods"]
        CMD_STR["cmd() -> string<br/>Raw command output"]
        CMD_JSON["cmdj() -> object<br/>JSON parsed output"]
        CMD_ASYNC["cmd(callback)<br/>Async with callback"]
        CMD_PROMISE["await cmd()<br/>Promise-based async"]
    end
    
    APP_PY --> OPEN_SYNC
    APP_PY --> OPEN_ASYNC
    APP_JS --> R2BIND
    APP_TS --> TS_BASE
    APP_SWIFT --> R2BIND
    
    OPEN_SYNC --> CMD_STR
    OPEN_SYNC --> CMD_JSON
    OPEN_ASYNC --> CMD_ASYNC
    R2BIND --> CMD_ASYNC
    TS_BASE --> CMD_PROMISE
```

**Sources:** [python/r2pipe/open_sync.py:30-206](), [python/r2pipe/open_async.py:20-219](), [nodejs/r2pipe/index.js:157-318](), [typescript/README.md:1-43]()

## Feature Comparison by Implementation

### Python Implementation (Most Complete)

The Python implementation serves as the reference implementation with the most comprehensive feature set:

```mermaid
graph LR
    subgraph "Python_Architecture"["Python r2pipe Architecture"]
        INIT["__init__.py<br/>VERSION = '1.9.4'<br/>open() factory"]
        BASE["open_base.py<br/>OpenBase class<br/>Core methods"]
        SYNC["open_sync.py<br/>Synchronous API<br/>Threading locks"]
        ASYNC["open_async.py<br/>Asynchronous API<br/>asyncio support"]
        NATIVE["native.py<br/>RCore() class<br/>ctypes bindings"]
    end
    
    INIT --> BASE
    BASE --> SYNC
    BASE --> ASYNC
    SYNC --> NATIVE
```

**Key Features:**
- Synchronous and asynchronous APIs via [`open_sync.py`]() and [`open_async.py`]()
- Native library bindings through [`native.py`]() using `ctypes`
- Thread-safe command execution with mutex locks in [`open_sync.py:124-187`]()
- Full backend support: spawn, HTTP, TCP, native, pipes
- JSON parsing with error handling in [`open_base.py:283-312`]()

### NodeJS Implementation (Production Ready)

The NodeJS implementation provides callback-based and Promise-based APIs:

- Main implementation in [`nodejs/r2pipe/index.js`]() with 560+ lines
- Promise wrapper in [`nodejs/r2pipe/promise.js`]() for modern async/await patterns  
- TypeScript definitions in [`nodejs/r2pipe/r2pipe.d.ts`]() for type safety
- Queue-based command processing in [`index.js:93-132`]() for reliable pipe communication
- Version `2.8.6` with active maintenance per [`package.json:3`]()

### TypeScript Implementation (Modern)

Native TypeScript implementation with full type safety:

- Modern ES modules with [`"type": "commonjs"`]() in [`package.json:5`]()
- Async/await throughout with no callback-based legacy code
- Modular architecture with separate files for different backends
- Node.js 18+ requirement for modern networking features per [`package.json:10`]()

**Sources:** [python/r2pipe/__init__.py:26-52](), [python/r2pipe/open_base.py:99-338](), [nodejs/r2pipe/package.json:1-61](), [typescript/package.json:1-44]()

## Language-Specific Implementation Details

### Swift Implementation Features

The Swift implementation includes conditional compilation support for different platforms:

```mermaid
graph TD
    SWIFT_MAIN["main.swift<br/>Test implementations"]
    MAKEFILE["Makefile<br/>Conditional compilation flags"]
    
    subgraph "Compilation_Flags"["Compilation Flags"]
        USE_SPAWN["USE_SPAWN=1<br/>Process spawning"]
        USE_CCALL["USE_CCALL=1<br/>Native C calls"] 
        USE_HTTP["USE_NSURL_SESSION=1<br/>HTTP networking"]
        USE_PIPE["USE_ENV_PIPE=1<br/>Environment pipes"]
    end
    
    MAKEFILE --> USE_SPAWN
    MAKEFILE --> USE_CCALL
    MAKEFILE --> USE_HTTP
    MAKEFILE --> USE_PIPE
    
    USE_SPAWN --> SWIFT_MAIN
    USE_CCALL --> SWIFT_MAIN
    USE_HTTP --> SWIFT_MAIN
```

Platform-specific compilation controlled by [`swift/Makefile:8-39`]() with conditional flags for iOS vs macOS builds.

### Build System Integration

Multiple language implementations integrate with the repository's ACR-based build system:

- Python: [`python/Makefile`]() with setuptools integration and testing
- TypeScript: [`typescript/Makefile:1-20`]() with `tsc` compilation  
- Swift: [`swift/Makefile:1-70`]() with conditional platform builds
- ACR configuration: [`configure.acr`]() for cross-language build coordination

**Sources:** [swift/main.swift:9-117](), [swift/Makefile:8-70](), [python/Makefile:1-48](), [typescript/Makefile:1-20]()

## Development Status and Maintenance

### Active Development
- **Python**: Continuous updates, version `1.9.4`, comprehensive test suite
- **NodeJS**: Version `2.8.6`, active npm publishing, TypeScript definitions
- **TypeScript**: Version `0.2.0`, modern async patterns, Node.js 18+ support

### Platform-Specific Maintenance  
- **Swift**: iOS/macOS focus with conditional compilation
- **.NET**: Multiple project variants (portable + full framework)
- **Java**: Maven integration with JNI bindings

### Early Stage/Experimental
- **Rust**: Planned async features, basic structure in place
- **Go**: CGO integration, native binding support
- **Others**: Proof-of-concept implementations for specialized use cases

The language implementations collectively provide comprehensive coverage across platforms and programming paradigms, with Python serving as the reference implementation and other languages providing platform-specific optimizations and language-native APIs.

**Sources:** [python/r2pipe/__init__.py:33](), [nodejs/r2pipe/package.json:3](), [typescript/package.json:3](), [swift/README.md:1-85]()

---

