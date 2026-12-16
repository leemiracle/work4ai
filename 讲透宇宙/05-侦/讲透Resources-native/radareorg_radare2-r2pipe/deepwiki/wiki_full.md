# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [r2pipe.png](r2pipe.png)

</details>



## Purpose and Scope

This document introduces the r2pipe repository, a comprehensive collection of multi-language bindings that provide programmatic access to the radare2 reverse engineering framework. This overview covers the fundamental concepts, communication architectures, and available language implementations. For detailed documentation of specific language bindings, see [Language Implementations](#3). For build system configuration, see [Build System and Development](#4).

## What is r2pipe

r2pipe is a unified API framework that enables programs written in various languages to interact with radare2 through a standardized interface. The core design philosophy centers around the `r_core_cmd_str()` primitive function, which accepts string-based commands and returns string results, typically in JSON format for structured data exchange.

```mermaid
graph TB
    subgraph "Client Applications"
        PY["Python App"]
        JS["JavaScript App"] 
        SWIFT["Swift App"]
        JAVA["Java App"]
        OTHER["Other Language Apps"]
    end
    
    subgraph "r2pipe Layer"
        API["r2pipe API<br/>String Commands → String Results"]
        CORE["r_core_cmd_str()<br/>Core Primitive"]
    end
    
    subgraph "radare2 Core"
        R2["radare2 Framework<br/>Reverse Engineering Tools"]
    end
    
    PY --> API
    JS --> API
    SWIFT --> API
    JAVA --> API
    OTHER --> API
    
    API --> CORE
    CORE --> R2
```

The design prioritizes simplicity and performance over complex native API bindings. Benchmarking revealed that string-based command interfaces with JSON parsing outperform libffi-based native API implementations while significantly reducing complexity in memory management and cross-language integration.

Sources: [README.md:7-21]()

## Communication Backend Architecture

r2pipe supports multiple communication backends to accommodate different deployment scenarios and performance requirements. Each backend provides the same logical interface while using different underlying transport mechanisms.

```mermaid
graph LR
    subgraph "Communication Backends"
        ENV["R2PIPE_IN/R2PIPE_OUT<br/>Environment Variables"]
        SPAWN["Process Spawn<br/>r2 -q0 file"]
        TCP["TCP Connection<br/>tcp://host:port"]
        HTTP["HTTP Queries<br/>http://host:port"]
        RAP["RAP Protocol<br/>radare2 Remote Protocol"]
    end
    
    subgraph "radare2 Instances"
        LOCAL["Local r2 Process<br/>Child Process"]
        REMOTE["Remote r2 Server<br/>Network Service"]
        EMBEDDED["Embedded r2<br/>Same Process"]
    end
    
    ENV --> LOCAL
    SPAWN --> LOCAL
    TCP --> REMOTE
    HTTP --> REMOTE
    RAP --> REMOTE
```

| Backend | Use Case | Connection Method | Performance | Complexity |
|---------|----------|------------------|-------------|------------|
| Environment Variables | r2pipe plugins/extensions | `R2PIPE_IN`/`R2PIPE_OUT` | High | Low |
| Process Spawn | Local analysis scripts | `r2 -q0` subprocess | Medium | Low |
| TCP | Network services | Direct socket connection | Medium | Medium |
| HTTP | Web integration | REST-like queries | Low | Low |
| RAP | Native r2 protocol | Specialized protocol | High | High |

Sources: [README.md:25-29]()

## Language Implementation Matrix

The repository contains implementations across multiple programming languages, each with varying levels of feature completeness and backend support. The feature matrix shows the comprehensive scope of language bindings available.

```mermaid
graph TB
    subgraph "Tier 1: Full-Featured"
        PYTHON["Python<br/>python/r2pipe/"]
        NODEJS["NodeJS<br/>nodejs/r2pipe/"]
        TYPESCRIPT["TypeScript<br/>typescript/"]
    end
    
    subgraph "Tier 2: Platform-Specific"
        SWIFT["Swift<br/>swift/Sources/"]
        JAVA["Java<br/>java/"]
        CSHARP["C#/F#<br/>dotnet/"]
    end
    
    subgraph "Tier 3: Systems Languages" 
        GO["Go<br/>go/"]
        RUST["Rust<br/>rust/"]
        C["C<br/>c/"]
    end
    
    subgraph "Tier 4: Specialized"
        HASKELL["Haskell<br/>haskell/"]
        NEWLISP["newLISP<br/>newlisp/"]
        OTHERS["Ruby, Vala, D, Zig<br/>Additional Bindings"]
    end
```

The feature support matrix demonstrates the breadth of backend compatibility across different language implementations:

| Language | pipe | spawn | async | http | tcp | rap | json | plug | lib | buff |
|----------|------|-------|-------|------|-----|-----|------|------|-----|------|
| Python | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - |
| NodeJS | ✓ | ✓ | ✓ | ✓ | ✓ | - | ✓ | ✓ | - | ✓ |
| Swift | ✓ | ✓ | ✓ | ✓ | - | - | ✓ | - | ✓ | - |
| Java/Groovy | - | ✓ | - | ✓ | - | - | - | - | ✓ | - |
| Go | ✓ | ✓ | - | - | - | - | ✓ | - | - | - |
| Rust | ✓ | ✓ | - | ✓ | ✓ | - | ✓ | - | - | - |
| C | ✓ | ✓ | - | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

Sources: [README.md:54-79]()

## Synchronous and Asynchronous Operation Modes

Most language implementations support both synchronous and asynchronous operation modes to handle different application requirements and enable concurrent interaction with multiple radare2 instances.

```mermaid
graph LR
    subgraph "Operation Modes"
        SYNC["Synchronous Mode<br/>Sequential Execution"]
        ASYNC["Asynchronous Mode<br/>Concurrent Execution"]
    end
    
    subgraph "Use Cases"
        SINGLE["Single Session<br/>Sequential Analysis"]
        MULTI["Multiple Sessions<br/>Parallel Analysis"]
        CALLBACK["Callback Handlers<br/>Event-Driven"]
    end
    
    SYNC --> SINGLE
    ASYNC --> MULTI
    ASYNC --> CALLBACK
```

The asynchronous capabilities enable sophisticated workflows where a single program can manage multiple radare2 sessions simultaneously, each potentially analyzing different files or connecting to different remote instances.

Sources: [README.md:31-37]()

## Integration with radare2 Ecosystem

r2pipe serves as more than just a client library—it enables the creation of radare2 plugins and extensions that can extend the core functionality of the reverse engineering framework.

```mermaid
graph TB
    subgraph "r2pipe Applications"
        SCRIPTS["Analysis Scripts<br/>Automated RE Tasks"]
        PLUGINS["radare2 Plugins<br/>Extended Functionality"]
        TOOLS["Custom Tools<br/>Domain-Specific Analysis"]
    end
    
    subgraph "Plugin Types"
        RASM["RAsm Plugin<br/>Assembler/Disassembler"]
        RIO["RIO Plugin<br/>Read/Write/System Ops"]
        ESIL["ESIL Handler<br/>Emulator Syscalls"]
    end
    
    SCRIPTS --> PLUGINS
    PLUGINS --> RASM
    PLUGINS --> RIO  
    PLUGINS --> ESIL
```

This plugin architecture allows developers to extend radare2's capabilities using their preferred programming language while leveraging the full power of the radare2 core engine.

Sources: [README.md:38-43]()

---

# Page: Core Architecture and Concepts

# Core Architecture and Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



This document explains the fundamental architecture and design principles of r2pipe, focusing on the communication backends, core abstractions, and implementation patterns. The Python implementation serves as the primary reference due to its completeness and maturity. For detailed information about specific language implementations, see [Language Implementations](#3). For practical usage examples, see [Examples and Tutorials](#5).

## Fundamental r2pipe Concept

r2pipe is a communication protocol and library ecosystem that enables programmatic interaction with radare2 instances. The core principle is simple: send string commands to radare2 and receive string responses, with optional JSON parsing for structured data.

The fundamental operation is encapsulated in the `cmd()` method pattern found across all implementations:

```python
r = r2pipe.open("/bin/ls")
result = r.cmd("pd 10")        # Disassemble 10 instructions
json_data = r.cmdj("aoj")      # Analysis info as JSON object
```

**r2pipe Communication Paradigm**
```mermaid
graph TD
    ClientApp["Client Application"] --> R2PipeLib["r2pipe Library"]
    R2PipeLib --> CmdInterface["cmd() / cmdj() Interface"]
    CmdInterface --> Backend["Communication Backend"]
    Backend --> RadareInstance["radare2 Instance"]
    
    RadareInstance --> StringResponse["String Response"]
    StringResponse --> JSONParser["JSON Parser (optional)"]
    JSONParser --> ClientApp
    
    subgraph "Core Operations"
        CmdStr["r_core_cmd_str()"]
        CmdInterface --> CmdStr
    end
```

Sources: [python/r2pipe/__init__.py:18-24](), [python/r2pipe/open_base.py:265-281]()

## Communication Backends Architecture

r2pipe supports multiple communication backends, each optimized for different deployment scenarios. The backend selection is determined by the URI scheme passed to the `open()` function.

**Backend Selection and Routing**
```mermaid
graph TD
    OpenCall["r2pipe.open(uri)"] --> URIParser["URI Parser"]
    
    URIParser --> |"http://"| HTTPBackend["_cmd_http()"]
    URIParser --> |"tcp://"| TCPBackend["_cmd_tcp()"] 
    URIParser --> |"ccall://"| NativeBackend["_cmd_native()"]
    URIParser --> |"#!pipe"| PipeBackend["_cmd_pipe()"]
    URIParser --> |"file path"| ProcessBackend["_cmd_process()"]
    
    HTTPBackend --> HTTPServer["radare2 HTTP Server"]
    TCPBackend --> TCPServer["radare2 TCP Server"]
    NativeBackend --> LibrCore["libr_core.so"]
    PipeBackend --> R2PipeEnv["R2PIPE_IN/OUT env vars"]
    ProcessBackend --> R2Process["radare2 child process"]
    
    subgraph "radare2 Instances"
        HTTPServer
        TCPServer
        LibrCore
        R2PipeEnv
        R2Process
    end
```

Sources: [python/r2pipe/open_sync.py:39-44](), [python/r2pipe/open_sync.py:45-51](), [python/r2pipe/open_base.py:124-166]()

### Backend Implementation Details

| Backend | URI Pattern | Implementation Method | Use Case |
|---------|-------------|----------------------|----------|
| Process | File path | `_cmd_process()` | Local file analysis |
| HTTP | `http://host:port` | `_cmd_http()` | Remote web server |
| TCP | `tcp://host:port` | `_cmd_tcp()` | Remote TCP server |  
| Native | `ccall://file` | `_cmd_native()` | In-process library calls |
| Pipe | `#!pipe` | `_cmd_pipe()` | Parent r2 session |

### Process Backend Implementation

The process backend spawns a radare2 child process and communicates via stdin/stdout pipes:

**Process Communication Flow**
```mermaid
sequenceDiagram
    participant Client as "r2pipe Client"
    participant Process as "radare2 Process"
    participant Stdin as "process.stdin"
    participant Stdout as "process.stdout"
    
    Client->>Process: Popen(["radare2", "-q0", filename])
    Process->>Client: Initial \x00 byte
    
    Client->>Stdin: cmd + "\n" (UTF-8)
    Stdin->>Process: Command string
    Process->>Stdout: Response + \x00
    Stdout->>Client: Read until \x00 terminator
    Client->>Client: Decode UTF-8 response
```

Sources: [python/r2pipe/open_sync.py:68-91](), [python/r2pipe/open_sync.py:123-187]()

### HTTP Backend Implementation

The HTTP backend communicates with radare2's built-in web server using URL-encoded commands:

```python
def _cmd_http(self, cmd):
    quocmd = urllib.parse.quote(cmd)
    response = urlopen("{uri}/{cmd}".format(uri=self.uri, cmd=quocmd))
    return response.read().decode("utf-8", errors="ignore")
```

Sources: [python/r2pipe/open_sync.py:189-196]()

### Native Backend Implementation

The native backend uses ctypes to directly call libr_core functions, bypassing process boundaries:

**Native Library Integration**
```mermaid
graph TD
    R2PipeClient["r2pipe Client"] --> CtypesWrapper["ctypes Wrapper"]
    CtypesWrapper --> LibrCore["libr_core.so"]
    
    subgraph "Native Components"
        RCoreNew["r_core_new()"]
        RCoreCmdStr["r_core_cmd_str()"] 
        RCoreFree["r_core_free()"]
    end
    
    LibrCore --> RCoreNew
    LibrCore --> RCoreCmdStr
    LibrCore --> RCoreFree
    
    CtypesWrapper --> RCoreStruct["RCore Structure"]
    RCoreStruct --> CoreInstance["r2 core instance"]
```

Sources: [python/r2pipe/native.py:113-131](), [python/r2pipe/open_base.py:206-220]()

## Core Design Principles

### Base Class Architecture

All r2pipe implementations inherit from `OpenBase`, which provides the common interface and utility methods:

**Class Hierarchy**
```mermaid
classDiagram
    class OpenBase {
        +cmd(cmd) str
        +cmdj(cmd) dict
        +cmdJ(cmd) object
        +syscmd(cmd) str
        +quit()
        +_cmd(cmd) str*
        -cache dict
        -use_cache bool
    }
    
    class open_sync {
        +_cmd_process(cmd) str
        +_cmd_http(cmd) str  
        +_cmd_tcp(cmd) str
        +_cmd_native(cmd) str
        +_cmd_pipe(cmd) str
        -process Popen
        -conn socket
    }
    
    class open_async {
        +_cmd_process(cmd) coroutine
        +_cmd_http(cmd) coroutine
        +_cmd_tcp(cmd) coroutine
        +wait(task)
        -_loop EventLoop
        -process Process
    }
    
    OpenBase <|-- open_sync
    OpenBase <|-- open_async
```

Sources: [python/r2pipe/open_base.py:99-338](), [python/r2pipe/open_sync.py:30-206](), [python/r2pipe/open_async.py:20-219]()

### Command Execution Pattern

The core command execution follows a consistent pattern across all backends:

1. **Command Preprocessing**: Strip whitespace, replace newlines with semicolons
2. **Backend Selection**: Route to appropriate `_cmd_*()` method  
3. **Transport Layer**: Send command via chosen protocol
4. **Response Processing**: Decode response, handle termination markers
5. **JSON Parsing**: Optional parsing for `cmdj()` methods

```python
def cmd(self, cmd, **kwargs):
    res = self._cmd(cmd, **kwargs)
    if res is None:
        return None
    return res

def cmdj(self, cmd, **kwargs):
    result = self.cmd(cmd, **kwargs)
    if result == "":
        result = "{}"
    try:
        data = json.loads(result)
    except (ValueError, KeyError, TypeError) as e:
        sys.stderr.write("r2pipe.cmdj.Error: %s\n" % (e))
        data = None
    return data
```

Sources: [python/r2pipe/open_base.py:265-298]()

### Environment Detection

r2pipe automatically detects its execution context to choose appropriate backends:

```python
def in_r2():
    """Return whether r2pipe is called from radare2 environment"""
    try:
        a = int(os.environ["R2PIPE_IN"]) 
        b = int(os.environ["R2PIPE_OUT"])
        return a > 0 and b > 0
    except:
        return False
```

Sources: [python/r2pipe/__init__.py:35-44](), [python/r2pipe/open_base.py:49-58]()

## Threading and Concurrency

### Process Backend Synchronization

The process backend implements a mutex-based locking mechanism to prevent command interference in multi-threaded environments:

```python
def _cmd_process(self, cmd):
    import threading
    if not hasattr(self, '_cmd_lock'):
        self._cmd_lock = threading.Lock()
    
    with self._cmd_lock:
        # Command execution with pending buffer management
```

Sources: [python/r2pipe/open_sync.py:124-141]()

### Asynchronous Implementation

The async implementation provides coroutine-based command execution with proper event loop management:

```python  
async def _cmd_process(self, cmd, future, callback):
    cmd = cmd.strip().replace("\n", ";")
    self.process.stdin.write(bytes(cmd + "\n", "utf-8"))
    
    out = []
    while True:
        foo = await self.process.stdout.read(1)
        if foo == b"\x00":
            break
        out.append(foo)
```

Sources: [python/r2pipe/open_async.py:103-144]()

## Error Handling and Robustness

### Process Management

r2pipe implements robust process lifecycle management with proper cleanup:

```python
def quit(self):
    if hasattr(self, "process"):
        for f in [self.process.stdin, self.process.stdout]:
            if f is not None:
                f.close()
        self.process.terminate()
        self.process.wait()
```

Sources: [python/r2pipe/open_base.py:230-249]()

### Response Buffering  

The process backend maintains a pending buffer to handle partial responses and command boundaries:

```python
# Pending buffer management in _cmd_process
old_pending = self.pending
self.pending = b""

if old_pending:
    zro = old_pending.find(b"\x00")
    if zro != -1:
        out += old_pending[0:zro]
        return out.decode("utf-8", errors="ignore")
```

Sources: [python/r2pipe/open_sync.py:132-155]()

---

# Page: Language Implementations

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

# Page: Python Implementation

# Python Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/LICENSE](python/LICENSE)
- [python/MANIFEST.in](python/MANIFEST.in)
- [python/Makefile](python/Makefile)
- [python/README.md](python/README.md)
- [python/TODO](python/TODO)
- [python/examples/batch.py](python/examples/batch.py)
- [python/examples/test2.py](python/examples/test2.py)
- [python/python-wrapper](python/python-wrapper)
- [python/r2pipe/__init__.py](python/r2pipe/__init__.py)
- [python/r2pipe/native.py](python/r2pipe/native.py)
- [python/r2pipe/open_async.py](python/r2pipe/open_async.py)
- [python/r2pipe/open_base.py](python/r2pipe/open_base.py)
- [python/r2pipe/open_sync.py](python/r2pipe/open_sync.py)
- [python/setup.py](python/setup.py)
- [python/test/race.py](python/test/race.py)
- [python/test/race.sh](python/test/race.sh)

</details>



## Purpose and Scope

This document covers the Python implementation of r2pipe, which is the most mature and feature-complete language binding in the r2pipe ecosystem. The Python library provides both synchronous and asynchronous APIs to interact with radare2 instances through multiple communication backends including process spawning, HTTP, TCP, named pipes, and native library calls.

For information about other language implementations, see [Language Implementations](#3). For core r2pipe architecture concepts that apply across all language bindings, see [Core Architecture and Concepts](#2).

## Architecture Overview

The Python r2pipe implementation is organized into a modular architecture with separate components for different communication methods and execution models.

### Module Structure

```mermaid
graph TD
    subgraph "r2pipe Python Package"
        INIT["__init__.py<br/>Public API & Version"]
        BASE["open_base.py<br/>OpenBase Class<br/>Core Functionality"]
        SYNC["open_sync.py<br/>Synchronous Implementation"]
        ASYNC["open_async.py<br/>Asynchronous Implementation"] 
        NATIVE["native.py<br/>C Library Bindings"]
    end
    
    subgraph "Core APIs"
        CMD["cmd() methods<br/>String commands"]
        CMDJ["cmdj() methods<br/>JSON parsing"]
        CMDJ2["cmdJ() methods<br/>Python objects"]
        SYS["syscmd() methods<br/>System commands"]
    end
    
    subgraph "Communication Backends"
        PROC["Process Spawn<br/>_cmd_process()"]
        HTTP["HTTP Server<br/>_cmd_http()"] 
        TCP["TCP Server<br/>_cmd_tcp()"]
        PIPE["Named Pipes<br/>_cmd_pipe()"]
        NAT["Native C Calls<br/>_cmd_native()"]
        RLANG["R2Lang Integration<br/>_cmd_rlang()"]
    end
    
    INIT --> BASE
    SYNC --> BASE
    ASYNC --> BASE
    BASE --> CMD
    BASE --> CMDJ
    BASE --> CMDJ2
    BASE --> SYS
    
    SYNC --> PROC
    SYNC --> HTTP
    SYNC --> TCP
    ASYNC --> PROC
    ASYNC --> HTTP
    ASYNC --> TCP
    BASE --> PIPE
    BASE --> NAT
    BASE --> RLANG
    
    NAT --> NATIVE
```

Sources: [python/r2pipe/__init__.py:1-159](), [python/r2pipe/open_base.py:1-338](), [python/r2pipe/open_sync.py:1-206](), [python/r2pipe/open_async.py:1-219](), [python/r2pipe/native.py:1-139]()

### Class Hierarchy

The implementation uses inheritance to share common functionality while allowing for different execution models:

```mermaid
graph TD
    subgraph "Class Hierarchy"
        OB["OpenBase<br/>Core command methods<br/>Cache management<br/>Backend dispatch"]
        OS["open (sync)<br/>Process/HTTP/TCP backends<br/>Blocking I/O"]
        OA["open (async)<br/>Async/await support<br/>Non-blocking I/O<br/>Context manager"]
    end
    
    subgraph "Backend Methods"
        PROC_S["_cmd_process()<br/>Popen with pipes"]
        HTTP_S["_cmd_http()<br/>urllib requests"]
        TCP_S["_cmd_tcp()<br/>Socket connections"]
        
        PROC_A["_cmd_process()<br/>asyncio subprocess"]
        HTTP_A["_cmd_http()<br/>asyncio connections"]  
        TCP_A["_cmd_tcp()<br/>asyncio streams"]
    end
    
    subgraph "Native Integration"
        RCORE["RCore<br/>ctypes wrapper"]
        WRAP["WrappedRMethod<br/>Dynamic binding"]
    end
    
    OB --> OS
    OB --> OA
    OS --> PROC_S
    OS --> HTTP_S
    OS --> TCP_S
    OA --> PROC_A
    OA --> HTTP_A
    OA --> TCP_A
    
    OB --> RCORE
    RCORE --> WRAP
```

Sources: [python/r2pipe/open_base.py:99-338](), [python/r2pipe/open_sync.py:30-206](), [python/r2pipe/open_async.py:20-219](), [python/r2pipe/native.py:113-139]()

## Communication Backends

The Python implementation supports multiple communication methods for connecting to radare2 instances, each implemented as separate `_cmd_*` methods.

### Backend Implementation Matrix

| Backend | Sync Support | Async Support | Protocol | Use Case |
|---------|-------------|---------------|----------|----------|
| Process Spawn | ✅ `_cmd_process` | ✅ `_cmd_process` | stdin/stdout pipes | Local file analysis |
| HTTP Server | ✅ `_cmd_http` | ✅ `_cmd_http` | HTTP GET requests | Remote web servers |
| TCP Server | ✅ `_cmd_tcp` | ✅ `_cmd_tcp` | Raw TCP sockets | Remote TCP servers |
| Named Pipes | ✅ `_cmd_pipe` | ❌ | R2PIPE_IN/OUT env | r2 script integration |
| Native Calls | ✅ `_cmd_native` | ✅ `_cmd_native` | libr_core ctypes | Direct library access |
| R2Lang | ✅ `_cmd_rlang` | ❌ | r2lang module | r2 plugin context |

### Backend Selection Logic

```mermaid
flowchart TD
    START["r2pipe.open(filename)"]
    
    CHECK_ENV{"Environment<br/>R2PIPE_IN/OUT?"}
    CHECK_RLANG{"r2lang module<br/>available?"}
    CHECK_HTTP{"filename starts with<br/>'http://'?"}
    CHECK_CCALL{"filename starts with<br/>'ccall://'?"}
    CHECK_TCP{"filename starts with<br/>'tcp://'?"}
    CHECK_PIPE{"filename starts with<br/>'#!pipe'?"}
    CHECK_FILE{"filename provided?"}
    
    PIPE["_cmd_pipe()<br/>Named pipes"]
    RLANG["_cmd_rlang()<br/>R2Lang integration"]
    HTTP["_cmd_http()<br/>HTTP requests"]
    NATIVE["_cmd_native()<br/>Native C calls"]
    TCP["_cmd_tcp()<br/>TCP sockets"]
    PROCESS["_cmd_process()<br/>Process spawn"]
    ERROR["Exception:<br/>Invalid configuration"]
    
    START --> CHECK_ENV
    CHECK_ENV -->|Yes| PIPE
    CHECK_ENV -->|No| CHECK_RLANG
    CHECK_RLANG -->|Yes & no filename| RLANG
    CHECK_RLANG -->|No| CHECK_HTTP
    CHECK_HTTP -->|Yes| HTTP
    CHECK_HTTP -->|No| CHECK_CCALL
    CHECK_CCALL -->|Yes| NATIVE
    CHECK_CCALL -->|No| CHECK_TCP
    CHECK_TCP -->|Yes| TCP
    CHECK_TCP -->|No| CHECK_PIPE
    CHECK_PIPE -->|Yes| ERROR
    CHECK_PIPE -->|No| CHECK_FILE
    CHECK_FILE -->|Yes| PROCESS
    CHECK_FILE -->|No| ERROR
```

Sources: [python/r2pipe/open_base.py:104-167](), [python/r2pipe/open_sync.py:35-92](), [python/r2pipe/open_async.py:37-84]()

### Process Communication Implementation

The process backend is the most commonly used method, spawning a local radare2 instance:

```mermaid
sequenceDiagram
    participant Client as "Python Script"
    participant Sync as "open_sync"
    participant R2 as "radare2 process"
    
    Client->>Sync: r2pipe.open("/bin/ls")
    Sync->>R2: Popen(["radare2", "-q0", "/bin/ls"])
    R2-->>Sync: Initial null byte
    Sync->>R2: "?V\n" (version check)
    R2-->>Sync: Version response + null terminator
    
    Client->>Sync: cmd("afl")
    Sync->>R2: "afl\n" via stdin
    R2-->>Sync: Function list via stdout
    Sync-->>Client: Decoded string response
    
    Client->>Sync: quit()
    Sync->>R2: terminate() and wait()
```

Sources: [python/r2pipe/open_sync.py:52-92](), [python/r2pipe/open_sync.py:123-187]()

## API Structure

The Python r2pipe API provides multiple command execution methods with different return types and parsing capabilities.

### Core Command Methods

```mermaid
graph LR
    subgraph "Command API Hierarchy"
        BASE_CMD["cmd(cmd_string)<br/>Raw string output"]
        JSON_CMD["cmdj(cmd_string)<br/>Parsed JSON object"]
        OBJ_CMD["cmdJ(cmd_string)<br/>Python namedtuple"]
        SYS_CMD["syscmd(shell_cmd)<br/>System command"]
        SYS_JSON["syscmdj(shell_cmd)<br/>System + JSON parse"]
    end
    
    subgraph "r2pipe2 API"
        CMD2["cmd2(cmd)<br/>Structured request"]
        CMD2J["cmd2j(cmd)<br/>JSON + trim"]
    end
    
    subgraph "Utility Methods"
        CALL["call(cmd)<br/>Quote and execute"]
        CACHE["use_cache<br/>Response caching"]
        QUIT["quit()<br/>Process cleanup"]
    end
    
    BASE_CMD --> JSON_CMD
    JSON_CMD --> OBJ_CMD
    BASE_CMD --> SYS_CMD
    SYS_CMD --> SYS_JSON
    
    BASE_CMD --> CMD2
    CMD2 --> CMD2J
    
    BASE_CMD --> CALL
```

Sources: [python/r2pipe/open_base.py:262-338]()

### JSON Processing Pipeline

The `cmdj` and `cmdJ` methods provide automatic parsing of radare2's JSON output:

```mermaid
flowchart TD
    INPUT["cmd string input"]
    EXECUTE["self._cmd() execution"]
    CHECK_EMPTY{"Result empty?"}
    JSON_PARSE["json.loads()"]
    ERROR_HANDLE["Exception handling"]
    NAMEDTUPLE["jo2po() conversion"]
    
    INPUT --> EXECUTE
    EXECUTE --> CHECK_EMPTY
    CHECK_EMPTY -->|Yes| JSON_DEFAULT['"{}\"']
    CHECK_EMPTY -->|No| JSON_PARSE
    JSON_DEFAULT --> JSON_PARSE
    JSON_PARSE -->|Success| RETURN_DICT["Return dict/list"]
    JSON_PARSE -->|Exception| ERROR_HANDLE
    ERROR_HANDLE --> RETURN_NULL["Return None"]
    
    RETURN_DICT -->|cmdJ()| NAMEDTUPLE
    NAMEDTUPLE --> RETURN_OBJ["Return namedtuple"]
```

Sources: [python/r2pipe/open_base.py:283-312](), [python/r2pipe/open_base.py:60-69]()

## Native Library Integration

The Python implementation includes direct integration with radare2's C libraries through the `native.py` module.

### Native Binding Architecture

```mermaid
graph TD
    subgraph "Python Native Integration"
        RCORE["RCore class<br/>Python wrapper"]
        WRAP_METHOD["WrappedRMethod<br/>Dynamic C binding"]
        WRAP_API["WrappedApiMethod<br/>Object method wrapper"]
        REG["register() function<br/>Method registration"]
    end
    
    subgraph "C Library Layer"
        LIBR["libr_core library<br/>find_library()"]
        R_CORE_NEW["r_core_new()<br/>Core instantiation"]
        R_CORE_CMD["r_core_cmd_str()<br/>Command execution"]
        R_CORE_FREE["r_core_free()<br/>Memory cleanup"]
    end
    
    subgraph "ctypes Integration"
        CDLL["CDLL/WinDLL<br/>Library loading"]
        ARGTYPES["argtypes setup<br/>Parameter types"]
        RESTYPE["restype setup<br/>Return types"]
    end
    
    RCORE --> WRAP_METHOD
    WRAP_METHOD --> WRAP_API
    REG --> WRAP_METHOD
    
    WRAP_METHOD --> LIBR
    LIBR --> CDLL
    CDLL --> R_CORE_NEW
    CDLL --> R_CORE_CMD
    CDLL --> R_CORE_FREE
    
    WRAP_METHOD --> ARGTYPES
    WRAP_METHOD --> RESTYPE
```

Sources: [python/r2pipe/native.py:113-139](), [python/r2pipe/native.py:47-112](), [python/r2pipe/native.py:20-36]()

### ctypes Method Binding

The native integration uses dynamic method binding to wrap C functions:

| C Function | Python Binding | Purpose |
|------------|----------------|---------|
| `r_core_new` | `RCore.__init__` | Create radare2 core instance |
| `r_core_cmd_str` | `RCore.cmd_str` | Execute command and get string result |
| `r_core_free` | `RCore.free` | Free core resources |
| `find_library("r_core")` | `r2lib()` | Locate radare2 library |

Sources: [python/r2pipe/native.py:119-131]()

## Installation and Packaging

The Python r2pipe package uses standard Python packaging tools and integrates with the broader r2pipe build system.

### Package Structure

```mermaid
graph LR
    subgraph "Package Files"
        SETUP["setup.py<br/>Package metadata"]
        MANIFEST["MANIFEST.in<br/>File inclusion rules"]
        MAKEFILE["Makefile<br/>Build automation"]
        WRAPPER["python-wrapper<br/>Version detection"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI Upload<br/>twine publish"]
        LOCAL["Local Install<br/>pip install -e"]
        SYMLINK["Symlink Install<br/>ln -fs"]
    end
    
    subgraph "Testing"
        PYTEST["pytest runner<br/>Unit tests"]
        COVERAGE["coverage.py<br/>Test coverage"]
        PYLINT["pylint<br/>Code quality"]
    end
    
    SETUP --> PYPI
    SETUP --> LOCAL
    MAKEFILE --> SYMLINK
    MAKEFILE --> PYTEST
    PYTEST --> COVERAGE
    MAKEFILE --> PYLINT
```

Sources: [python/setup.py:1-19](), [python/Makefile:1-49](), [python/MANIFEST.in:1-5](), [python/python-wrapper:1-38]()

### Build Targets

The Makefile provides several build and test targets:

| Target | Command | Purpose |
|--------|---------|---------|
| `all` | `$(PYTHON) setup.py build sdist` | Build source distribution |
| `install` | `$(PYTHON) setup.py install` | System installation |
| `symstall` | `ln -fs $(PWD)/r2pipe` | Development symlink |
| `test` | `testpy2 testpy3 test-examples` | Run all tests |
| `publish` | `twine upload dist/*` | Upload to PyPI |

Sources: [python/Makefile:10-48]()

## Usage Examples and Patterns

### Basic Synchronous Usage

The most common usage pattern involves opening a file, running analysis commands, and extracting information:

```python
import r2pipe

# Open local file
r2 = r2pipe.open("/bin/ls")
r2.cmd('aa')                    # Auto-analyze
functions = r2.cmdj("aflj")     # Get functions as JSON
format_info = r2.cmdj("ij").core.format  # File format
r2.quit()
```

Sources: [python/README.md:20-29]()

### Asynchronous Usage with Context Manager

For Python 3+ applications, the async API provides non-blocking operations:

```python
# Context manager with async
with r2pipe.open("/bin/ls") as r:
    t1 = r.cmd("pi 5", callback=callback)
    t2 = r.cmd("pi 5", callback=callback) 
    t3 = r.cmd("pi 5", callback=callback)
    r.wait([t1, t2, t3])
```

Sources: [python/r2pipe/__init__.py:113-119]()

### Remote Connection Examples

```python
# HTTP server connection
r_http = r2pipe.open("http://127.0.0.1:9090")

# TCP server connection  
r_tcp = r2pipe.open("tcp://127.0.0.1:9080")

# Native library usage
r_native = r2pipe.open("ccall:///bin/ls")
```

Sources: [python/r2pipe/__init__.py:75-91]()

---

# Page: JavaScript/NodeJS Implementation

# JavaScript/NodeJS Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/r2pipe.csproj.nuspec](dotnet/r2pipe.csproj.nuspec)
- [nodejs/r2pipe-promise/index.js](nodejs/r2pipe-promise/index.js)
- [nodejs/r2pipe-promise/package.json](nodejs/r2pipe-promise/package.json)
- [nodejs/r2pipe-promise/r2pipe-promise.d.ts](nodejs/r2pipe-promise/r2pipe-promise.d.ts)
- [nodejs/r2pipe-promise/test-timeout.js](nodejs/r2pipe-promise/test-timeout.js)
- [nodejs/r2pipe-promise/ts/package.json](nodejs/r2pipe-promise/ts/package.json)
- [nodejs/r2pipe-promise/ts/test.js](nodejs/r2pipe-promise/ts/test.js)
- [nodejs/r2pipe-promise/ts/test.ts](nodejs/r2pipe-promise/ts/test.ts)
- [nodejs/r2pipe-promise/ts/tsconfig.json](nodejs/r2pipe-promise/ts/tsconfig.json)
- [nodejs/r2pipe/examples/test-r2io-plugin.js](nodejs/r2pipe/examples/test-r2io-plugin.js)
- [nodejs/r2pipe/examples/test-simple.js](nodejs/r2pipe/examples/test-simple.js)
- [nodejs/r2pipe/index.js](nodejs/r2pipe/index.js)
- [nodejs/r2pipe/package.json](nodejs/r2pipe/package.json)
- [nodejs/r2pipe/r2pipe.d.ts](nodejs/r2pipe/r2pipe.d.ts)
- [nodejs/r2pipe/testsuite/package.json](nodejs/r2pipe/testsuite/package.json)

</details>



This document covers the NodeJS implementation of r2pipe, which provides both callback-based and Promise-based APIs for interacting with radare2 from JavaScript/NodeJS applications. The implementation consists of two npm packages: the core `r2pipe` library and a `r2pipe-promise` wrapper that provides modern async/await support.

For TypeScript-specific implementation details, see [TypeScript Implementation](#3.3). For usage examples and tutorials, see [Examples and Tutorials](#5).

## Package Architecture

The NodeJS implementation is split into two complementary packages that can be used independently or together:

```mermaid
graph TD
    subgraph "NPM Ecosystem"
        NPM["npm registry"]
    end
    
    subgraph "r2pipe Core Package"
        R2CORE["r2pipe@2.8.6<br/>nodejs/r2pipe/"]
        INDEX["index.js<br/>Main Implementation"]
        SYNC["sync.js<br/>Synchronous API"]
        UTIL["util.js<br/>Utility Functions"]
        TYPES1["r2pipe.d.ts<br/>TypeScript Definitions"]
    end
    
    subgraph "Promise Wrapper Package"
        R2PROMISE["r2pipe-promise@1.6.4<br/>nodejs/r2pipe-promise/"]
        PROMINDEX["index.js<br/>Promise Wrapper"]
        TYPES2["r2pipe-promise.d.ts<br/>Promise Types"]
    end
    
    subgraph "Application Layer"
        CBAPP["Callback-based Apps"]
        PROMAPP["Promise/async-await Apps"]
    end
    
    R2CORE --> NPM
    R2PROMISE --> NPM
    R2PROMISE --> R2CORE
    
    CBAPP --> R2CORE
    PROMAPP --> R2PROMISE
    
    INDEX --> SYNC
    INDEX --> UTIL
    PROMINDEX --> INDEX
```

**Sources:** [nodejs/r2pipe/package.json:1-61](), [nodejs/r2pipe-promise/package.json:1-46]()

## Core r2pipe Package

### Connection Methods

The core `r2pipe` package provides multiple connection backends through the `r2node.open()` method, implemented as a flexible argument dispatcher:

```mermaid
graph TD
    subgraph "r2node.open() Entry Points"
        OPEN["r2node.open()"]
        OPENSYNC["r2node.openSync()"]
    end
    
    subgraph "Connection Method Dispatch"
        MODES["modes[arguments.length]<br/>Argument-based dispatch"]
        MODE0["0 args: lpipeSync()"]
        MODE1["1 arg: lpipe() or pipeSync()"]
        MODE2["2 args: pipe() or connect()"]
        MODE3["3 args: extended options"]
    end
    
    subgraph "Backend Implementations"
        PIPE["pipe()<br/>Spawn + stdin/stdout"]
        LPIPE["lpipe()<br/>Environment pipes"]
        CONNECT["connect()<br/>HTTP backend"]
        LAUNCH["launch()<br/>TCP backend"]
        OPENBUFFER["openBuffer()<br/>TCP + buffer"]
    end
    
    subgraph "Internal Command Handlers"
        PIPECMD["pipeCmd()<br/>Process communication"]
        HTTPCMD["httpCmd()<br/>HTTP requests"]
        REMOTECMD["remoteCmd()<br/>TCP sockets"]
        SYSCMD["syscmd()<br/>System commands"]
    end
    
    OPEN --> MODES
    MODES --> MODE0
    MODES --> MODE1  
    MODES --> MODE2
    MODES --> MODE3
    
    MODE0 --> LPIPE
    MODE1 --> PIPE
    MODE1 --> LPIPE
    MODE2 --> PIPE
    MODE2 --> CONNECT
    MODE3 --> LAUNCH
    
    PIPE --> PIPECMD
    CONNECT --> HTTPCMD
    LAUNCH --> REMOTECMD
```

**Sources:** [nodejs/r2pipe/index.js:335-385](), [nodejs/r2pipe/index.js:387-410]()

### Core API Methods

The `r2bind()` function creates the main API object with these primary methods:

| Method | Purpose | JSON Support | Implementation |
|--------|---------|--------------|----------------|
| `cmd(s, cb)` | Execute radare2 command | No | [index.js:208-225]() |
| `cmdj(s, cb)` | Execute command, parse JSON | Yes | [index.js:228-238]() |
| `cmdAt(s, addr, cb)` | Execute command at address | No | [index.js:194-197]() |
| `call(s, cb)` | Call interpreted command | No | [index.js:184-186]() |
| `callj(s, cb)` | Call command, return JSON | Yes | [index.js:187-189]() |
| `callAt(s, addr, cb)` | Call command at address | No | [index.js:190-193]() |
| `syscmd(cmd, opts, cb)` | Execute system command | No | [index.js:241]() |
| `syscmdj(cmd, cb)` | Execute system command, JSON | Yes | [index.js:242]() |
| `quit(cb)` | Terminate r2 instance | No | [index.js:245-253]() |

**Sources:** [nodejs/r2pipe/index.js:157-254]()

### Process Communication Pipeline

The `pipeCmd()` and `pipeCmdOutput()` functions implement a queued communication system with radare2 processes:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Queue as "pipeQueue"
    participant R2 as "radare2 process"
    
    App->>Queue: cmd1 + callback1
    Queue->>R2: write cmd1 + '\n'
    App->>Queue: cmd2 + callback2 (queued)
    App->>Queue: cmd3 + callback3 (queued)
    
    R2-->>Queue: response1 + 0x00
    Queue->>App: callback1(null, response1)
    Queue->>R2: write cmd2 + '\n'
    
    R2-->>Queue: response2 + 0x00  
    Queue->>App: callback2(null, response2)
    Queue->>R2: write cmd3 + '\n'
    
    R2-->>Queue: response3 + 0x00
    Queue->>App: callback3(null, response3)
```

**Sources:** [nodejs/r2pipe/index.js:93-103](), [nodejs/r2pipe/index.js:105-132]()

## Promise Wrapper Package

### Promise Implementation Architecture

The `r2pipe-promise` package wraps the callback-based API with Promises and provides timeout support:

```mermaid
graph TD
    subgraph "Promise Wrapper Classes"
        R2PIPE_CLASS["R2Pipe class"]
        R2PROMISE_FUNC["R2Promise() function"]
        TIMEOUT_ERROR["TimeoutError class"]
    end
    
    subgraph "Promise Management"
        PENDING_REJECTS["pendingRejects Set"]
        TIMER_SYSTEM["setTimeout() timers"]
        PROMISE_TIMEOUT["promise.timeout() method"]
    end
    
    subgraph "Core API Wrapping"
        MAKE_PROMISE["makePromise() factory"]
        R2PROMISE_OBJ["r2promise() wrapper"]
        WRAPPED_METHODS["Promisified methods"]
    end
    
    subgraph "Original r2pipe"
        ORIGINAL_R2["r2pipe callbacks"]
    end
    
    R2PIPE_CLASS --> R2PROMISE_FUNC
    R2PROMISE_FUNC --> PENDING_REJECTS
    R2PROMISE_FUNC --> TIMER_SYSTEM
    R2PROMISE_FUNC --> PROMISE_TIMEOUT
    
    MAKE_PROMISE --> R2PROMISE_FUNC
    R2PROMISE_OBJ --> MAKE_PROMISE
    R2PROMISE_OBJ --> WRAPPED_METHODS
    
    WRAPPED_METHODS --> ORIGINAL_R2
```

**Sources:** [nodejs/r2pipe-promise/index.js:7-11](), [nodejs/r2pipe-promise/index.js:54-111](), [nodejs/r2pipe-promise/index.js:119-134]()

### Promise API Methods

The wrapper provides Promise versions of all core methods with timeout support:

```mermaid
graph LR
    subgraph "Promisified Methods"
        CMD["cmd(s)"]
        CMDJ["cmdj(s)"] 
        CMDAT["cmdAt(s, addr)"]
        CALL["call(s)"]
        CALLJ["callj(s)"]
        CALLAT["callAt(s, addr)"]
        SYSCMD["syscmd(cmd)"]
        SYSCMDJ["syscmdj(cmd)"]
        QUIT["quit()"]
    end
    
    subgraph "Promise Features"
        TIMEOUT["promise.timeout(ms)"]
        ASYNC_AWAIT["async/await support"]
        ERROR_HANDLING["Error propagation"]
    end
    
    CMD --> TIMEOUT
    CMDJ --> TIMEOUT
    CMDAT --> TIMEOUT
    
    TIMEOUT --> ASYNC_AWAIT
    ASYNC_AWAIT --> ERROR_HANDLING
```

**Sources:** [nodejs/r2pipe-promise/index.js:121-133](), [nodejs/r2pipe-promise/r2pipe-promise.d.ts:1-18]()

## Installation and Usage

### Package Installation

Both packages are available via npm with different use cases:

```bash
# Core callback-based API
npm install r2pipe

# Modern Promise-based API  
npm install r2pipe-promise
```

**Sources:** [nodejs/r2pipe/package.json:2](), [nodejs/r2pipe-promise/package.json:2]()

### Basic Usage Patterns

#### Callback-based Usage

The core package uses traditional Node.js callback patterns:

```javascript
// Basic usage with lpipe (no arguments)
r2pipe.open(function (err, r2) {
  if (err) throw err;
  r2.cmd('?e hello world', (err, res) => {
    console.log(res);
    r2.quit();
  });
});
```

**Sources:** [nodejs/r2pipe/examples/test-simple.js:1-9]()

#### Promise-based Usage

The promise wrapper enables modern async/await syntax:

```javascript
const r2promise = require('r2pipe-promise');

async function analyze() {
  const r2 = await r2promise.open('/bin/ls');
  try {
    const res = await r2.cmd('?E Hello World');
    console.log(res);
    const info = await r2.cmdj('ij');
    console.log(info);
  } finally {
    await r2.quit();
  }
}
```

**Sources:** [nodejs/r2pipe-promise/ts/test.ts:4-14]()

### Timeout Support

The Promise wrapper provides timeout functionality for long-running operations:

```javascript
r2.cmd('!sleep 1')
  .timeout(2000)  // 2 second timeout
  .then(result => console.log(result))
  .catch(err => console.error('Timeout or error:', err));
```

**Sources:** [nodejs/r2pipe-promise/test-timeout.js:10-21]()

## TypeScript Support

Both packages include TypeScript definition files for type safety:

### Core Package Types

The main package exports basic TypeScript definitions:

```typescript
export class R2Pipe {
  cmd(string): string;
  cmdj(string): any;
  cmdAt(string, string|number): any;
  // ... additional methods
}
```

**Sources:** [nodejs/r2pipe/r2pipe.d.ts:3-13]()

### Promise Package Types

The Promise wrapper provides more comprehensive type definitions:

```typescript
export declare class R2Pipe {
  static open(target: string, options?: string[]): R2Pipe;
  cmd(command: string): Promise<string>;
  cmdj(command: string): Promise<CommandResponse>;
  // ... with Promise return types
}
```

**Sources:** [nodejs/r2pipe-promise/r2pipe-promise.d.ts:2-14]()

## Build Configuration

Both packages use standard npm configurations with code quality tools:

| Package | Version | Dependencies | Dev Dependencies |
|---------|---------|--------------|------------------|
| r2pipe | 2.8.6 | tern@^0.24.2 | semistandard@^14.2.0 |
| r2pipe-promise | 1.6.4 | r2pipe@^2.8.5 | semistandard@^17.0.0 |

**Sources:** [nodejs/r2pipe/package.json:58-60](), [nodejs/r2pipe-promise/package.json:40-45]()

---

# Page: TypeScript Implementation

# TypeScript Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [typescript/Makefile](typescript/Makefile)
- [typescript/README.md](typescript/README.md)
- [typescript/package-lock.json](typescript/package-lock.json)
- [typescript/package.json](typescript/package.json)
- [typescript/r2pipe/base.ts](typescript/r2pipe/base.ts)
- [typescript/r2pipe/http.ts](typescript/r2pipe/http.ts)
- [typescript/r2pipe/index.ts](typescript/r2pipe/index.ts)
- [typescript/r2pipe/local.ts](typescript/r2pipe/local.ts)
- [typescript/r2pipe/queue.ts](typescript/r2pipe/queue.ts)
- [typescript/r2pipe/spawn.ts](typescript/r2pipe/spawn.ts)
- [typescript/test-http.ts](typescript/test-http.ts)
- [typescript/test-local.ts](typescript/test-local.ts)
- [typescript/test-spawn.ts](typescript/test-spawn.ts)
- [typescript/tsconfig.json](typescript/tsconfig.json)

</details>



This document covers the TypeScript r2pipe implementation, which provides a modern async/await API for communicating with radare2 instances. The TypeScript implementation supports HTTP, process spawn, and local pipe communication backends with full type safety.

For JavaScript/NodeJS callback-based APIs, see [JavaScript/NodeJS Implementation](#3.2). For information about other language bindings, see [Language Implementations](#3).

## Package Configuration and Dependencies

The TypeScript implementation is distributed as the `r2pipe-ts` npm package with the following configuration:

| Property | Value |
|----------|--------|
| Package Name | `r2pipe-ts` |
| Version | `0.2.0` |
| Main Entry | `./dist/index.js` |
| Type Definitions | `./dist/index.d.js` |
| Node.js Requirement | `>=18.0` |
| Module System | CommonJS with ES modules |

### Development Dependencies

The package uses modern TypeScript tooling with ESLint for code quality:

- `typescript: ^5.0.0` - TypeScript compiler
- `@types/node: ^20.11.28` - Node.js type definitions  
- `@typescript-eslint/*` - TypeScript ESLint plugins
- `eslint: ^8.34.0` - Code linting

Sources: [typescript/package.json:1-44]()

## TypeScript Configuration

The build configuration targets modern JavaScript with full ES module compatibility:

```typescript
{
  "compilerOptions": {
    "baseUrl": "r2pipe",
    "moduleResolution": "nodenext", 
    "target": "esnext",
    "module": "nodenext",
    "declaration": true,
    "outDir": "./dist",
    "rootDir": "./r2pipe"
  }
}
```

Sources: [typescript/tsconfig.json:1-23]()

## Core Architecture

### Class Hierarchy and Interface Design

```mermaid
classDiagram
    class R2PipeCmdInterface {
        <<interface>>
        +cmd(command: string) Promise~string~
        +cmdj(command: string) Promise~object~
        +quit() Promise~boolean~
    }
    
    class R2PipeBase {
        <<abstract>>
        +cmd(command: string) Promise~string~*
        +quit() Promise~boolean~*
        +cmdj(command: string) Promise~object~
    }
    
    class R2PipeHttp {
        -baseUrl: string
        -httpCmd(uri: string, cmd: string) Promise~string~
        +cmd(command: string) Promise~string~
        +quit() Promise~boolean~
    }
    
    class R2PipeSpawn {
        -filePath: string
        -r2Path: string
        -r2cb: any
        -pipeSpawn(filePath: string, opts: any) void
        +cmd(command: string) Promise~string~
        +quit() Promise~boolean~
    }
    
    class R2PipeLocal {
        -stream: R2PipeQueue
        +cmd(command: string) Promise~string~
        +quit() Promise~boolean~
    }
    
    class R2PipeQueue {
        -pipeQueue: R2PipeQueueItem[]
        -output: fs.ReadStream
        -input: fs.WriteStream
        +cmd(cmd: string, cb: any) void
        +onData(data: Buffer) void
        +dispose() void
    }
    
    R2PipeCmdInterface <|.. R2PipeBase
    R2PipeBase <|-- R2PipeHttp
    R2PipeBase <|-- R2PipeSpawn  
    R2PipeBase <|-- R2PipeLocal
    R2PipeLocal --> R2PipeQueue
```

The architecture uses an abstract base class `R2PipeBase` implementing the common `R2PipeCmdInterface`, with three concrete backend implementations. The `cmdj()` method is implemented in the base class to parse JSON responses from any backend.

Sources: [typescript/r2pipe/base.ts:1-37](), [typescript/r2pipe/http.ts:7-57](), [typescript/r2pipe/spawn.ts:16-58](), [typescript/r2pipe/local.ts:7-59](), [typescript/r2pipe/queue.ts:19-75]()

### Factory Function and Backend Selection

```mermaid
flowchart TD
    A["open(filePath: string)"] --> B{"filePath === ''"}
    B -->|"true"| C["new R2PipeLocal()"]
    B -->|"false"| D{"filePath.startsWith('http://')"}
    D -->|"true"| E["new R2PipeHttp(filePath)"]
    D -->|"false"| F["new R2PipeSpawn(filePath)"]
    
    C --> G["R2PipeCmdInterface"]
    E --> G
    F --> G
    
    G --> H["cmd()"]
    G --> I["cmdj()"]
    G --> J["quit()"]
```

The `open()` function serves as a factory that automatically selects the appropriate backend implementation based on the input parameter:

- Empty string → `R2PipeLocal` for pipe-based communication
- HTTP URL → `R2PipeHttp` for REST API communication  
- File path → `R2PipeSpawn` for process-based communication

Sources: [typescript/r2pipe/index.ts:8-16]()

## Backend Implementations

### HTTP Backend (R2PipeHttp)

The HTTP backend communicates with a radare2 HTTP server using Node.js built-in `http` module:

```typescript
async cmd(command: string): Promise<string> {
  return this.httpCmd(this.baseUrl, command);
}

private async httpCmd(uri: string, cmd: string): Promise<string> {
  const url = `${uri}/cmd/${cmd}`;
  // HTTP GET request implementation
}
```

**Communication Flow:**
1. Constructs URL: `{baseUrl}/cmd/{command}`
2. Executes HTTP GET request
3. Returns response body as string
4. Handles HTTP errors and status codes

Sources: [typescript/r2pipe/http.ts:24-56]()

### Process Spawn Backend (R2PipeSpawn)

The spawn backend launches a new radare2 process and communicates via stdin/stdout:

```mermaid
sequenceDiagram
    participant Client as "TypeScript Client"
    participant R2PipeSpawn as "R2PipeSpawn"
    participant Process as "radare2 Process"
    
    Client->>R2PipeSpawn: new R2PipeSpawn(filePath)
    R2PipeSpawn->>Process: spawn("radare2", ["-q0", filePath])
    R2PipeSpawn->>R2PipeSpawn: r2bind(child)
    
    Client->>R2PipeSpawn: cmd(command)
    R2PipeSpawn->>Process: stdin.write(command + '\n')
    Process->>R2PipeSpawn: stdout data
    R2PipeSpawn->>Client: Promise<string>
    
    Client->>R2PipeSpawn: quit()
    R2PipeSpawn->>Process: kill('SIGINT')
```

**Key Features:**
- Uses `child_process.spawn()` to launch radare2
- Implements command queuing system with `r2bind()` function
- Handles process lifecycle and cleanup
- Manages asynchronous command/response correlation

The spawn implementation includes a sophisticated queuing system in the `r2bind()` function that manages multiple concurrent commands and ensures responses are matched to the correct requests.

Sources: [typescript/r2pipe/spawn.ts:28-178]()

### Local Pipe Backend (R2PipeLocal)

The local backend communicates through file descriptors when running as an embedded script within radare2:

```typescript
constructor() {
  if (os.platform() === 'win32') {
    // Named pipe on Windows: \\.\pipe\{R2PIPE_PATH}
    const client = net.connect('\\\\.\\pipe\\' + R2PIPE_PATH);
    this.stream = new R2PipeQueue(client, client);
  } else {
    // Unix file descriptors from environment
    const IN = parseInt(process.env.R2PIPE_IN);
    const OUT = parseInt(process.env.R2PIPE_OUT);
    const input = fs.createWriteStream(null, { fd: OUT });
    const output = fs.createReadStream(null, { fd: IN });
    this.stream = new R2PipeQueue(input, output);
  }
}
```

**Platform Handling:**
- **Windows:** Named pipes via `\\.\pipe\{R2PIPE_PATH}`
- **Unix/Linux:** File descriptors from `R2PIPE_IN`/`R2PIPE_OUT` environment variables

**R2PipeQueue Management:**
The queue system handles command serialization and response correlation:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Processing: cmd(command)
    Processing --> Waiting: write(command + '\n')
    Waiting --> Processing: onData(response)
    Processing --> Idle: callback(result)
    Processing --> Processing: queue.length > 1
```

Sources: [typescript/r2pipe/local.ts:10-58](), [typescript/r2pipe/queue.ts:24-75]()

## Usage Examples and Testing

### HTTP Connection Example

```typescript
import * as r2pipe from "r2pipe-ts";

const r2 = await r2pipe.open("http://127.0.0.1:9090");
const result = await r2.cmd("?E Hello TypeScript");
await r2.quit();
```

Sources: [typescript/test-http.ts:10-31]()

### Process Spawn Example

```typescript
const r2 = await r2pipe.open("/bin/ls");
const result = await r2.cmd("?E Hello TypeScript");  
await r2.quit();
```

Sources: [typescript/test-spawn.ts:7-10]()

### Local Pipe Example

```typescript
// Executed from within radare2: r2 -i script.js
const r2 = await r2pipe.open();
const result = await r2.cmd("?E Hello TypeScript");
await r2.quit();
```

Sources: [typescript/test-local.ts:6-11]()

## Build System and Distribution

### Build Configuration

The build system uses TypeScript compiler with Make automation:

```makefile
all:
	tsc
	tsc -d r2pipe/index.ts
	tsc test-spawn.ts
	node test-spawn.js
	tsc test-local.ts
	r2 -q -i test-local.js /bin/ls
```

**Build Process:**
1. Compile TypeScript source to JavaScript in `dist/` directory
2. Generate declaration files (`.d.ts`)
3. Compile and execute test files
4. Validate local pipe functionality within radare2

**Distribution Files:**
The package includes compiled JavaScript and type definitions:
- `dist/base.js` - Base classes and interfaces
- `dist/index.js` - Main entry point  
- `dist/http.js` - HTTP backend
- `dist/spawn.js` - Spawn backend
- `dist/local.js` - Local pipe backend
- `dist/queue.js` - Queue management

Sources: [typescript/Makefile:1-19](), [typescript/package.json:22-32]()

### Runtime Requirements

- **Node.js:** Version 18.0 or higher
- **HTTP Backend:** Requires `--insecure-http-parser` flag for plaintext HTTP
- **Dependencies:** Zero runtime dependencies (only uses Node.js built-ins)

The implementation leverages modern Node.js APIs including ES modules, async/await, and native HTTP client capabilities.

Sources: [typescript/package.json:9-10](), [typescript/README.md:28-28]()

---

# Page: Swift Implementation

# Swift Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Package.swift](Package.swift)
- [swift/.swift-version](swift/.swift-version)
- [swift/Makefile](swift/Makefile)
- [swift/Package.swift](swift/Package.swift)
- [swift/README.md](swift/README.md)
- [swift/Sources/r2pipe/r2pipe.swift](swift/Sources/r2pipe/r2pipe.swift)
- [swift/Sources/r2pipe/r2pipeNative.swift](swift/Sources/r2pipe/r2pipeNative.swift)
- [swift/ccall/main.swift](swift/ccall/main.swift)
- [swift/main.swift](swift/main.swift)

</details>



This document covers the Swift language binding for r2pipe, providing iOS and macOS applications with native access to radare2 functionality. The Swift implementation supports multiple communication backends and offers both synchronous and asynchronous APIs with optional JSON parsing capabilities.

For information about other language bindings, see [Language Implementations](#3). For build system configuration, see [Build System and Development](#4).

## Architecture Overview

The Swift r2pipe implementation is built around a modular architecture that supports multiple communication backends through conditional compilation. The core `R2Pipe` class provides a unified interface while delegating to backend-specific implementations based on the connection URL scheme.

### Communication Backends

```mermaid
graph TB
    subgraph "R2Pipe Class"
        R2PIPE["R2Pipe"]
        MODE["mode: R2PipeChannel"]
    end
    
    subgraph "Backend Implementations"
        HTTP["HTTP Backend<br/>URLSession"]
        NATIVE["Native Backend<br/>R2PipeNative"]
        CCALL["Ccall Backend<br/>r_core binding"]
        ENV["Environment Backend<br/>R2PIPE_IN/OUT"]
    end
    
    subgraph "Communication Channels"
        HTTPURL["http://host/cmd/"]
        SPAWN["/path/to/binary"]
        CCALLURL["#!ccall"]
        PIPEURL["#!pipe"]
    end
    
    R2PIPE --> MODE
    MODE --> HTTP
    MODE --> NATIVE  
    MODE --> CCALL
    MODE --> ENV
    
    HTTPURL --> HTTP
    SPAWN --> NATIVE
    CCALLURL --> CCALL
    PIPEURL --> ENV
```

Sources: [swift/Sources/r2pipe/r2pipe.swift:9-15](), [swift/Sources/r2pipe/r2pipe.swift:44-86]()

### Class Structure

The implementation consists of two main classes that work together to provide r2pipe functionality:

```mermaid
classDiagram
    class R2Pipe {
        +R2PipeChannel mode
        +String path
        +UnsafeMutableRawPointer r2c
        +R2PipeNative r2p
        +init(String url)
        +cmd(String, closure) Bool
        +cmdSync(String) String
        +cmdj(String, closure) Bool
        +cmdjSync(String) NSDictionary
    }
    
    class R2PipeNative {
        -Bool taskNotLaunched
        -Bool initState
        -Stack~Closure~ stack
        -Pipe pipe
        -Pipe pipeIn
        -Process task
        -String bufferedString
        +init(String file)
        +sendCommand(String, closure) Bool
        +sendCommandSync(String) String
    }
    
    class R2PipeChannel {
        <<enumeration>>
        Unknown
        Http
        Native
        Ccall
        Env
    }
    
    R2Pipe --> R2PipeChannel
    R2Pipe --> R2PipeNative
```

Sources: [swift/Sources/r2pipe/r2pipe.swift:35-43](), [swift/Sources/r2pipe/r2pipeNative.swift:20-29](), [swift/Sources/r2pipe/r2pipe.swift:9-15]()

## Backend Implementations

### HTTP Backend

The HTTP backend communicates with radare2 instances running as web servers using `URLSession`. It supports both synchronous and asynchronous operations.

| Feature | Implementation | Method |
|---------|---------------|---------|
| Async HTTP | `URLSession.shared.dataTask` | `cmdHttp` |
| Sync HTTP | `DispatchQueue.main.async` | `cmdHttpSync` |
| URL Encoding | Custom `URLEncodedString()` extension | `ToR2WebURL` |

The HTTP backend automatically encodes commands as URL parameters and handles the response parsing:

```mermaid
sequenceDiagram
    participant APP as "Swift App"
    participant R2PIPE as "R2Pipe"
    participant URLSESSION as "URLSession"
    participant R2WEB as "radare2 HTTP"
    
    APP->>R2PIPE: cmd("pd 10", closure)
    R2PIPE->>R2PIPE: path.ToR2WebURL("pd 10")
    R2PIPE->>URLSESSION: dataTask(urlRequest)
    URLSESSION->>R2WEB: GET /pd%2010
    R2WEB-->>URLSESSION: command output
    URLSESSION-->>R2PIPE: Data response
    R2PIPE->>APP: closure(String?)
```

Sources: [swift/Sources/r2pipe/r2pipe.swift:109-139](), [swift/Sources/r2pipe/r2pipe.swift:17-31]()

### Native/Spawn Backend

The native backend spawns radare2 processes and communicates through pipes. It uses `Process`, `Pipe`, and `NotificationCenter` for asynchronous communication:

```mermaid
graph LR
    subgraph "R2PipeNative Process Management"
        PROCESS["Process<br/>task: radare2 -q0"]
        PIPEIN["pipeIn<br/>Pipe()"]
        PIPEOUT["pipe<br/>Pipe()"]
        STACK["stack<br/>Stack<Closure>"]
    end
    
    subgraph "Notification System"
        OBSERVER["NotificationCenter.default"]
        DATAAVAIL["NSFileHandleDataAvailable"]
        TERMINATE["Process.didTerminateNotification"]
    end
    
    PROCESS --> PIPEIN
    PROCESS --> PIPEOUT
    PIPEOUT --> OBSERVER
    OBSERVER --> DATAAVAIL
    OBSERVER --> TERMINATE
    STACK --> DATAAVAIL
```

The native backend handles command queuing using a stack-based closure system and processes responses by detecting null terminators in the output stream.

Sources: [swift/Sources/r2pipe/r2pipeNative.swift:20-149](), [swift/Sources/r2pipe/r2pipeNative.swift:157-191]()

### Ccall Backend

The ccall backend provides direct integration with radare2's C library through the `r_core` module:

| Operation | C Function | Swift Method |
|-----------|------------|-------------|
| Initialize | `r_core_new()` | Constructor |
| Execute Command | `r_core_cmd_str(r2c, str)` | `cmdCcallSync` |
| Memory Management | Manual `free()` | Commented out |

Sources: [swift/Sources/r2pipe/r2pipe.swift:88-107]()

### Environment Pipe Backend

The environment pipe backend communicates through file descriptors specified in `R2PIPE_IN` and `R2PIPE_OUT` environment variables. This mode is used when running Swift scripts from within radare2:

```mermaid
flowchart TD
    R2["radare2 process"]
    ENV_IN["R2PIPE_IN<br/>file descriptor"]
    ENV_OUT["R2PIPE_OUT<br/>file descriptor"] 
    SWIFT["Swift r2pipe"]
    
    R2 --> ENV_IN
    R2 --> ENV_OUT
    ENV_IN --> SWIFT
    SWIFT --> ENV_OUT
    ENV_OUT --> R2
```

Sources: [swift/Sources/r2pipe/r2pipeNative.swift:34-56]()

## Build Configuration

The Swift implementation uses a sophisticated build system that supports multiple platforms and compilation options through conditional compilation.

### Compilation Flags

| Flag | Purpose | Default | Files Affected |
|------|---------|---------|----------------|
| `USE_SPAWN` | Enable process spawning | 1 | `r2pipeNative.swift` |
| `USE_CCALL` | Enable C library calls | 1 | `r_core` import |
| `USE_NSURL_SESSION` | iOS 9+ HTTP support | 1 | HTTP backend |
| `USE_ENV_PIPE` | Environment pipe support | 1 | Native backend |
| `USE_SWIFTY_JSON` | SwiftyJSON integration | 0 | JSON parsing |

### Platform Targets

The Makefile supports both iOS and macOS compilation with different SDK and architecture settings:

```mermaid
graph TB
    subgraph "Build Targets"
        IOS["iOS Target<br/>arm64-apple-ios9.2"]
        MACOS["macOS Target<br/>x86_64-apple-macosx"]
    end
    
    subgraph "Build Outputs"
        EXECUTABLE["main executable"]
        LIBRARY["libR2Pipe.a"]
        MODULE["R2Pipe.swiftmodule"]
    end
    
    subgraph "Source Files"
        MAIN["main.swift"]
        R2PIPE["r2pipe.swift"]
        NATIVE["r2pipeNative.swift"]
    end
    
    IOS --> EXECUTABLE
    MACOS --> EXECUTABLE
    IOS --> LIBRARY
    MACOS --> LIBRARY
    
    MAIN --> EXECUTABLE
    R2PIPE --> LIBRARY
    NATIVE --> LIBRARY
```

Sources: [swift/Makefile:1-70]()

### Swift Package Manager Integration

The implementation provides Swift Package Manager support through multiple `Package.swift` files:

- Root level: [Package.swift:5-17]() - Defines the library product targeting `swift/Sources`
- Local level: [swift/Package.swift:5-14]() - Local package configuration for development

Both configurations expose the library as `r2pipe` with target name `R2Pipe`.

Sources: [Package.swift:5-17](), [swift/Package.swift:5-14]()

## API Usage Patterns

### Synchronous Operations

The synchronous API blocks until commands complete and returns results directly:

```swift
// From main.swift example
if let r2p = R2Pipe("/bin/ls") {
    if let result = r2p.cmdSync("?V") {
        print("Version: \(result)")
    }
}
```

### Asynchronous Operations

The asynchronous API uses closures for non-blocking command execution:

```swift
// From main.swift example  
r2p.cmd("pd 5 @ entry0") { (result: String?) in
    if let output = result {
        print("Disassembly: \(output)")
    }
}
```

Sources: [swift/main.swift:11-30](), [swift/main.swift:40-60]()

### JSON Support

The implementation provides JSON parsing capabilities through two approaches:

1. **Built-in JSON parsing** using `JSONSerialization`:
   - `cmdjSync()` returns `NSDictionary?`
   - `cmdj()` provides async JSON parsing

2. **SwiftyJSON integration** (optional):
   - Conditional compilation with `USE_SWIFTY_JSON`
   - Enhanced JSON handling capabilities

Sources: [swift/Sources/r2pipe/r2pipe.swift:188-242]()

## Test and Example Code

The implementation includes comprehensive test functions demonstrating each backend:

| Test Function | Backend | Features Demonstrated |
|---------------|---------|----------------------|
| `testSpawn()` | Native | Sync/async process spawning |
| `testHttp()` | HTTP | Remote radare2 connection |
| `testCcall()` | Ccall | Direct C library integration |

The main test program [swift/main.swift:89-116]() provides a complete example of r2pipe usage with proper runloop management for async operations.

Sources: [swift/main.swift:11-38](), [swift/main.swift:40-60](), [swift/main.swift:62-83]()

---

# Page: Java Implementation

# Java Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/Makefile](java/Makefile)
- [java/examples/TestJNI.java](java/examples/TestJNI.java)
- [java/jni/Makefile](java/jni/Makefile)
- [java/jni/r2pipe-jni.c](java/jni/r2pipe-jni.c)
- [java/pom.xml](java/pom.xml)
- [java/src/main/java/org/radare/r2pipe/R2Pipe.java](java/src/main/java/org/radare/r2pipe/R2Pipe.java)
- [java/src/main/java/org/radare/r2pipe/R2PipeJNI.java](java/src/main/java/org/radare/r2pipe/R2PipeJNI.java)

</details>



The Java implementation provides comprehensive r2pipe bindings for the Java ecosystem, supporting multiple communication backends including process spawning, HTTP connectivity, and direct native library integration through JNI. This implementation offers both high-level abstractions and low-level native access to radare2's core functionality.

For information about other JVM-based languages, see the general overview in [Language Implementations](#3).

## Architecture Overview

The Java r2pipe implementation follows a multi-backend architecture with two primary classes providing different access patterns to radare2 functionality.

### Class Architecture

```mermaid
graph TB
    subgraph "Java r2pipe Architecture"
        subgraph "Public API Classes"
            R2Pipe["R2Pipe<br/>Process + HTTP Backend"]
            R2PipeJNI["R2PipeJNI<br/>Native JNI Backend"]
        end
        
        subgraph "Communication Backends"
            ProcessBackend["Process Backend<br/>spawnProcess()"]
            HTTPBackend["HTTP Backend<br/>httpCmd()"]
            JNIBackend["JNI Backend<br/>r2pipeCmd()"]
        end
        
        subgraph "Native Layer"
            JNILibrary["libr2pipe-jni.so/.dylib"]
            LibrCore["libr_core<br/>r_core_new()<br/>r_core_cmd_str()<br/>r_core_free()"]
        end
        
        subgraph "External Dependencies"
            JavaxJSON["javax.json-api<br/>JSON parsing"]
            RadareProcess["radare2 process<br/>-q0 mode"]
            RadareHTTP["radare2 HTTP server"]
        end
    end
    
    R2Pipe --> ProcessBackend
    R2Pipe --> HTTPBackend
    R2PipeJNI --> JNIBackend
    
    ProcessBackend --> RadareProcess
    HTTPBackend --> RadareHTTP
    JNIBackend --> JNILibrary
    
    JNILibrary --> LibrCore
    R2Pipe --> JavaxJSON
    R2PipeJNI --> JavaxJSON
```

Sources: [java/src/main/java/org/radare/r2pipe/R2Pipe.java:1-109](), [java/src/main/java/org/radare/r2pipe/R2PipeJNI.java:1-48](), [java/jni/r2pipe-jni.c:1-50]()

### Backend Communication Flow

```mermaid
sequenceDiagram
    participant App as "Java Application"
    participant R2Pipe as "R2Pipe Class"
    participant R2PipeJNI as "R2PipeJNI Class"
    participant Process as "radare2 Process"
    participant HTTP as "radare2 HTTP"
    participant JNI as "JNI Library"
    participant Core as "libr_core"
    
    Note over App,Core: Process Backend
    App->>R2Pipe: new R2Pipe(file)
    R2Pipe->>Process: Runtime.exec("radare2 -q0 file")
    App->>R2Pipe: cmd("pd 10")
    R2Pipe->>Process: stdin.write("pd 10\n")
    Process->>R2Pipe: stdout response
    R2Pipe->>App: return result
    
    Note over App,Core: HTTP Backend  
    App->>R2Pipe: new R2Pipe(url, true)
    App->>R2Pipe: cmd("pd 10")
    R2Pipe->>HTTP: URL connection + command
    HTTP->>R2Pipe: HTTP response
    R2Pipe->>App: return result
    
    Note over App,Core: JNI Backend
    App->>R2PipeJNI: new R2PipeJNI()
    R2PipeJNI->>JNI: r2pipeNew()
    JNI->>Core: r_core_new()
    Core->>JNI: core pointer
    App->>R2PipeJNI: cmd("pd 10")  
    R2PipeJNI->>JNI: r2pipeCmd(core, "pd 10")
    JNI->>Core: r_core_cmd_str(core, "pd 10")
    Core->>JNI: result string
    R2PipeJNI->>App: return result
```

Sources: [java/src/main/java/org/radare/r2pipe/R2Pipe.java:31-43](), [java/src/main/java/org/radare/r2pipe/R2Pipe.java:54-69](), [java/src/main/java/org/radare/r2pipe/R2PipeJNI.java:21-35](), [java/jni/r2pipe-jni.c:27-42]()

## Core Classes

### R2Pipe Class

The `R2Pipe` class provides the primary interface for Java applications, supporting both process-based and HTTP-based communication with radare2 instances.

| Method | Purpose | Backend Support |
|--------|---------|-----------------|
| `R2Pipe(String file)` | Constructor for process-based connection | Process |
| `R2Pipe(String file, boolean viaHttp)` | Constructor with backend selection | Process/HTTP |
| `R2Pipe(String file, String r2path, boolean viaHTTP)` | Full constructor with custom radare2 path | Process/HTTP |
| `cmd(String command)` | Execute radare2 command, return string | Both |
| `cmdj(String command)` | Execute command, return JSON object | Both |
| `quit()` | Terminate connection | Both |

The class maintains internal state through these key fields:
- `process` - Reference to spawned radare2 process [java/src/main/java/org/radare/r2pipe/R2Pipe.java:16]()
- `stdin`/`stdout` - Communication streams [java/src/main/java/org/radare/r2pipe/R2Pipe.java:17-18]()
- `viaHttp` - Backend selection flag [java/src/main/java/org/radare/r2pipe/R2Pipe.java:14]()
- `r2path` - Custom radare2 executable path [java/src/main/java/org/radare/r2pipe/R2Pipe.java:19]()

Sources: [java/src/main/java/org/radare/r2pipe/R2Pipe.java:13-109]()

### R2PipeJNI Class

The `R2PipeJNI` class provides direct native library access through JNI bindings, offering the highest performance option for Java applications.

| Method | Purpose | Native Function |
|--------|---------|-----------------|
| `R2PipeJNI()` | Default constructor | `r2pipeNew()` |
| `R2PipeJNI(String file)` | Constructor with file loading | `r2pipeNew()` + `cmd("o " + file)` |
| `cmd(String str)` | Execute command | `r2pipeCmd()` |
| `quit()` | Free native resources | `r2pipeFree()` |

The class maintains a single `core` field representing the native radare2 core pointer [java/src/main/java/org/radare/r2pipe/R2PipeJNI.java:19]().

Sources: [java/src/main/java/org/radare/r2pipe/R2PipeJNI.java:6-47]()

## Backend Implementations

### Process Backend

The process backend spawns radare2 as a child process using `Runtime.getRuntime().exec()` with the `-q0` flag for quiet operation and null-terminated responses.

```mermaid
graph LR
    subgraph "Process Communication Protocol"
        JavaApp["Java Application"]
        R2Process["radare2 -q0 file"]
        
        subgraph "Communication Flow"
            StdinWrite["stdin.write(command + \\n)"]
            StdoutRead["stdout.read() until \\0"]
        end
    end
    
    JavaApp -->|"spawnProcess()"| R2Process
    JavaApp -->|"cmd()"| StdinWrite
    StdinWrite --> R2Process
    R2Process --> StdoutRead
    StdoutRead -->|"response"| JavaApp
```

The implementation handles binary-safe communication by reading until null termination [java/src/main/java/org/radare/r2pipe/R2Pipe.java:62-67]().

Sources: [java/src/main/java/org/radare/r2pipe/R2Pipe.java:31-43](), [java/src/main/java/org/radare/r2pipe/R2Pipe.java:54-69]()

### HTTP Backend

The HTTP backend connects to radare2 instances running in HTTP server mode, performing URL encoding and handling responses through Java's `URLConnection` API.

Key implementation details:
- Simple URL encoding with space replacement [java/src/main/java/org/radare/r2pipe/R2Pipe.java:80]()
- Buffered response reading [java/src/main/java/org/radare/r2pipe/R2Pipe.java:83-89]()
- Error handling with console output [java/src/main/java/org/radare/r2pipe/R2Pipe.java:91-93]()

Sources: [java/src/main/java/org/radare/r2pipe/R2Pipe.java:76-95]()

### JNI Backend

The JNI backend provides direct integration with radare2's native libraries through a custom C wrapper that dynamically loads `libr_core`.

```mermaid
graph TB
    subgraph "JNI Architecture"
        subgraph "Java Layer"
            JavaMethods["r2pipeNew()<br/>r2pipeCmd()<br/>r2pipeFree()"]
        end
        
        subgraph "JNI C Layer"
            JNIFunctions["Java_org_radare_r2pipe_R2PipeJNI_r2pipeNew<br/>Java_org_radare_r2pipe_R2PipeJNI_r2pipeCmd<br/>Java_org_radare_r2pipe_R2PipeJNI_r2pipeFree"]
            DynamicLoader["dlopen(/usr/local/lib/libr_core.dylib)<br/>dlsym(r_core_new)<br/>dlsym(r_core_cmd_str)<br/>dlsym(r_core_free)"]
        end
        
        subgraph "Native radare2"
            CoreFunctions["r_core_new()<br/>r_core_cmd_str()<br/>r_core_free()"]
        end
    end
    
    JavaMethods --> JNIFunctions
    JNIFunctions --> DynamicLoader
    DynamicLoader --> CoreFunctions
```

The C implementation uses runtime library loading to avoid compile-time dependencies on radare2 libraries [java/jni/r2pipe-jni.c:12-25]().

Sources: [java/jni/r2pipe-jni.c:1-50](), [java/src/main/java/org/radare/r2pipe/R2PipeJNI.java:15-17]()

## Build System and Dependencies

### Maven Configuration

The project uses Maven as its primary build system with the following key configuration:

| Property | Value | Purpose |
|----------|-------|---------|
| `groupId` | `org.radare` | Maven artifact group |
| `artifactId` | `r2pipe` | Maven artifact name |
| `version` | `1.0.1-SNAPSHOT` | Current development version |
| `source`/`target` | `11` | Java version compatibility |

Dependencies:
- `javax.json-api:1.1.4` - JSON parsing interface [java/pom.xml:34-38]()
- `org.glassfish:javax.json:1.1.4` - JSON implementation [java/pom.xml:39-43]()

Sources: [java/pom.xml:1-66]()

### Traditional Build Support

The project maintains Makefile-based builds alongside Maven for integration with the broader radare2 build system:

- `make all` - Compiles Java sources and builds Maven artifacts [java/Makefile:6-11]()
- `make mvn` - Maven-specific build target [java/Makefile:13-16]()
- `make run` - Execute examples [java/Makefile:18-19]()

Sources: [java/Makefile:1-24]()

### JNI Compilation

JNI components require separate compilation with platform-specific configuration:

- Automatic Java home detection [java/jni/Makefile:5-8]()
- Platform-specific include paths (Darwin/Linux) [java/jni/Makefile:10-14]()
- Dynamic library generation [java/jni/Makefile:21]()
- Header file generation from Java bytecode [java/jni/Makefile:24-25]()

Sources: [java/jni/Makefile:1-31]()

## Usage Patterns

### Basic Process Usage

```java
// Process-based connection
R2Pipe r2 = new R2Pipe("/path/to/binary");
String result = r2.cmd("pd 10");
JsonObject info = r2.cmdj("ij");
r2.quit();
```

### HTTP Connection

```java
// HTTP-based connection
R2Pipe r2 = new R2Pipe("http://localhost:9080/cmd/", true);
String disasm = r2.cmd("pd 20");
```

### Native JNI Usage

```java
// Direct native access
R2PipeJNI r2 = new R2PipeJNI("/bin/ls");
String hexdump = r2.cmd("px 32");
String disasm = r2.cmd("pd 10");
r2.quit();
```

Sources: [java/examples/TestJNI.java:1-16]()

---

# Page: Go Implementation

# Go Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/LICENSE](go/LICENSE)
- [go/Makefile](go/Makefile)
- [go/README.md](go/README.md)
- [go/api.go](go/api.go)
- [go/errside_test.go](go/errside_test.go)
- [go/example/example.go](go/example/example.go)
- [go/go.mod](go/go.mod)
- [go/native.go](go/native.go)
- [go/r2pipe.go](go/r2pipe.go)
- [go/r2pipe_native_test.go](go/r2pipe_native_test.go)
- [go/r2pipe_test.go](go/r2pipe_test.go)

</details>



This document covers the Go r2pipe package implementation, including its architecture, multiple communication backends, CGO integration for native bindings, and error handling patterns. The Go implementation provides both process-based and native library interfaces to radare2, supporting multiple usage scenarios from lightweight scripting to high-performance applications.

For information about other language implementations, see [Language Implementations](#3). For build system configuration, see [Build System and Development](#4).

## Package Overview

The Go r2pipe implementation is organized as a single package that provides multiple communication backends through a unified interface. The core abstraction is the `Pipe` struct which encapsulates different connection methods to radare2.

### Core Architecture

The implementation uses a delegation pattern where the `Pipe` struct contains function pointers (`CmdDelegate`, `CloseDelegate`) that are set based on the chosen backend. This allows the same API surface to work with different underlying communication mechanisms.

```mermaid
graph TD
    subgraph "r2pipe Package Structure"
        Pipe["Pipe struct<br/>(r2pipe.go:50-59)"]
        NewPipe["NewPipe()<br/>(r2pipe.go:71-77)"]
        
        subgraph "Process Backend"
            newPipeCmd["newPipeCmd()<br/>(r2pipe.go:111-127)"]
            newPipeFd["newPipeFd()<br/>(r2pipe.go:79-109)"]
        end
        
        subgraph "Native Backend"
            NewNativePipe["NewNativePipe()<br/>(native.go:127-146)"]
            NativeLoad["NativeLoad()<br/>(native.go:88-114)"]
        end
        
        subgraph "API Backend"
            NewApiPipe["NewApiPipe()<br/>(api.go:31-47)"]
        end
    end
    
    subgraph "External Dependencies"
        radare2_binary["radare2 binary"]
        libr_core["libr_core.so/dylib/dll"]
        r2pipe_env["R2PIPE_IN/OUT env vars"]
    end
    
    NewPipe --> newPipeCmd
    NewPipe --> newPipeFd
    newPipeCmd --> radare2_binary
    newPipeFd --> r2pipe_env
    NewNativePipe --> NativeLoad
    NativeLoad --> libr_core
    NewApiPipe --> libr_core
```

**Sources:** [go/r2pipe.go:50-77](), [go/native.go:88-146](), [go/api.go:31-47]()

### Type System

The package defines several key types that provide the foundation for all operations:

| Type | Purpose | Location |
|------|---------|----------|
| `Pipe` | Main communication interface | [go/r2pipe.go:50-59]() |
| `CmdDelegate` | Function pointer for command execution | [go/r2pipe.go:62]() |
| `CloseDelegate` | Function pointer for cleanup | [go/r2pipe.go:63]() |
| `EventDelegate` | Function pointer for event handling | [go/r2pipe.go:64]() |

**Sources:** [go/r2pipe.go:48-65]()

## Communication Backends

The Go implementation supports three distinct communication backends, each optimized for different use cases.

### Process Spawn Backend

The default backend spawns a radare2 process and communicates through stdin/stdout pipes. This approach provides maximum compatibility and isolation.

```mermaid
graph LR
    subgraph "Go Process"
        GoApp["Go Application"]
        PipeStruct["Pipe struct"]
        stdin_pipe["stdin pipe"]
        stdout_pipe["stdout pipe"]
    end
    
    subgraph "radare2 Process"
        r2_process["radare2 -q0 file"]
        r2_stdin["stdin"]
        r2_stdout["stdout"]
    end
    
    GoApp --> PipeStruct
    PipeStruct --> stdin_pipe
    PipeStruct --> stdout_pipe
    stdin_pipe --> r2_stdin
    r2_stdout --> stdout_pipe
```

The process is started with `exec.Command("radare2", "-q0", file)` where `-q0` enables quiet mode without initial analysis. Communication follows a request-response pattern where commands are terminated with null bytes.

**Sources:** [go/r2pipe.go:111-127]()

### File Descriptor Backend

When running inside radare2 (e.g., via r2pm or scripting), the implementation can use pre-established file descriptors passed through environment variables `R2PIPE_IN` and `R2PIPE_OUT`.

```mermaid
graph TB
    subgraph "radare2 Environment"
        r2_parent["radare2 parent process"]
        r2pipe_in["R2PIPE_IN fd"]
        r2pipe_out["R2PIPE_OUT fd"]
    end
    
    subgraph "Go Script Process"
        go_script["Go Script"]
        pipe_fd["Pipe (fd mode)"]
        stdin_file["os.File (stdin)"]
        stdout_file["os.File (stdout)"]
    end
    
    r2_parent --> r2pipe_in
    r2_parent --> r2pipe_out
    r2pipe_in --> stdin_file
    r2pipe_out --> stdout_file
    go_script --> pipe_fd
    pipe_fd --> stdin_file
    pipe_fd --> stdout_file
```

**Sources:** [go/r2pipe.go:79-109]()

### Native Library Backend

The native backend provides two approaches for direct integration with libr_core: dynamic loading and compile-time linking.

#### Dynamic Loading (native.go)

Uses CGO and `dlopen()` to dynamically load libr_core at runtime, providing flexibility but requiring the library to be available on the system.

```mermaid
graph TB
    subgraph "Go Process Memory"
        go_app["Go Application"]
        native_pipe["Pipe (native mode)"]
        dl_struct["DL struct"]
        function_ptrs["Function Pointers<br/>r_core_new<br/>r_core_free<br/>r_core_cmd_str"]
    end
    
    subgraph "System Libraries"
        libr_core["libr_core.so/dylib/dll"]
        libdl["libdl (dlopen/dlsym)"]
    end
    
    subgraph "CGO Wrapper Functions"
        gor_core_new["gor_core_new()"]
        gor_core_free["gor_core_free()"]
        gor_core_cmd_str["gor_core_cmd_str()"]
    end
    
    go_app --> native_pipe
    native_pipe --> function_ptrs
    function_ptrs --> gor_core_new
    function_ptrs --> gor_core_free
    function_ptrs --> gor_core_cmd_str
    gor_core_new --> libdl
    gor_core_free --> libdl
    gor_core_cmd_str --> libdl
    libdl --> libr_core
    dl_struct --> libdl
```

**Sources:** [go/native.go:88-146]()

#### Compile-time Linking (api.go)

Directly links against libr_core at compile time using CGO directives, providing the best performance but requiring build-time dependencies.

**Sources:** [go/api.go:5-47]()

## Core API Usage Patterns

The package provides a consistent API across all backends, with the main interaction methods being command execution and JSON parsing utilities.

### Basic Command Execution

The fundamental operation is `Cmd(string) (string, error)` which sends a command to radare2 and returns the result:

```go
// Example usage pattern from tests
r2p, err := NewPipe("malloc://256")
if err != nil {
    panic(err)
}
defer r2p.Close()

result, err := r2p.Cmd("pd 10")  // Disassemble 10 instructions
```

**Sources:** [go/r2pipe.go:171-189](), [go/r2pipe_test.go:15-36]()

### JSON Command Variants

The package provides specialized methods for JSON output handling:

| Method | Purpose | Returns |
|--------|---------|---------|
| `Cmdj()` | Parse JSON into interface{} | [go/r2pipe.go:198-204]() |
| `CmdjStruct()` | Unmarshal JSON into struct | [go/r2pipe.go:208-215]() |
| `Cmdjf()` | Format command + parse JSON | [go/r2pipe.go:218-220]() |
| `CmdjfStruct()` | Format command + unmarshal to struct | [go/r2pipe.go:223-225]() |

**Sources:** [go/r2pipe.go:196-225]()

### Error Handling Patterns

The implementation follows Go error handling conventions with explicit error returns. Backend-specific errors are wrapped appropriately:

- Process spawn failures return `exec.Error`
- File descriptor parsing failures return formatted errors with context
- Native library loading failures return descriptive error messages

**Sources:** [go/r2pipe.go:84-95](), [go/native.go:92-96]()

## Advanced Features

### Event Handling

The `On()` method provides asynchronous event monitoring by reading from radare2's stderr stream:

```mermaid
graph LR
    subgraph "Event System"
        On_method["On() method<br/>(r2pipe.go:145-168)"]
        stderr_path["===stderr command"]
        file_monitor["File monitor goroutine"]
        callback["EventDelegate callback"]
    end
    
    subgraph "radare2"
        r2_stderr["stderr stream"]
    end
    
    On_method --> stderr_path
    stderr_path --> r2_stderr
    r2_stderr --> file_monitor
    file_monitor --> callback
```

**Sources:** [go/r2pipe.go:145-168](), [go/errside_test.go:7-28]()

### Resource Management

The package implements proper resource cleanup through the `Close()` and `ForceClose()` methods, with backend-specific cleanup delegates:

- Process backend: Sends "q" command and waits for process termination
- Native backend: Calls `r_core_free()` to release memory
- File descriptor backend: No-op since parent manages resources

**Sources:** [go/r2pipe.go:228-259]()

## Testing and Examples

The package includes comprehensive tests covering all major functionality:

| Test File | Coverage | Key Functions |
|-----------|----------|---------------|
| `r2pipe_test.go` | Basic command execution and JSON parsing | [go/r2pipe_test.go:15-48]() |
| `r2pipe_native_test.go` | Native backend functionality | [go/r2pipe_native_test.go:8-21]() |
| `errside_test.go` | Event handling system | [go/errside_test.go:7-28]() |

A complete usage example is provided in [go/example/example.go:7-22]() demonstrating the typical workflow of opening a file, executing commands, and proper cleanup.

**Sources:** [go/r2pipe_test.go:15-48](), [go/r2pipe_native_test.go:8-21](), [go/errside_test.go:7-28](), [go/example/example.go:7-22]()

---

# Page: Rust Implementation

# Rust Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/README.md](rust/README.md)

</details>



This section documents the Rust implementation of r2pipe, which provides a Rust crate for interacting with the radare2 reverse engineering framework. The Rust implementation is currently in early development stage with basic functionality and several planned features for future releases.

For information about other systems programming language implementations, see [Go Implementation](#3.6) and [Additional Language Bindings](#3.9) for C bindings.

## Current Status and Maturity

The Rust r2pipe crate is positioned as a secondary language binding within the r2pipe ecosystem, currently in early development phase. Unlike the mature Python and NodeJS implementations, the Rust binding provides fundamental connectivity but lacks advanced features like async API support and network connectivity.

```mermaid
graph TD
    subgraph "Rust Implementation Maturity"
        CURRENT["Current Status<br/>🦀 r2pipe.rs"]
        
        subgraph "Available Features"
            BASIC["Basic r2pipe connectivity"]
            DOCS["Documentation available"]
            CI["TravisCI integration"]
            LICENSE["Dual licensing<br/>(Apache 2.0 / MIT)"]
        end
        
        subgraph "Planned Features"
            ASYNC["Async API support"]
            HTTP["HTTP connectivity"]
            FLAGS["Custom r2 start flags"]
            TCP["Plain TCP API"]
            ERROR["Better error handling"]
        end
        
        subgraph "Development Infrastructure"
            TRAVIS["travis-ci.org integration"]
            RUSTDOC["Documentation at<br/>radare.github.io/r2pipe.rs"]
            CARGO["Cargo package management"]
        end
    end
    
    CURRENT --> BASIC
    CURRENT --> DOCS
    CURRENT --> CI
    CURRENT --> LICENSE
    
    BASIC -.-> ASYNC
    BASIC -.-> HTTP
    BASIC -.-> FLAGS
    BASIC -.-> TCP
    BASIC -.-> ERROR
    
    CI --> TRAVIS
    DOCS --> RUSTDOC
    CURRENT --> CARGO
```

**Sources:** [rust/README.md:1-32]()

## Architecture Overview

The Rust implementation follows the standard r2pipe architecture pattern, providing a crate that can communicate with radare2 instances through various backends. The current implementation focuses on basic connectivity with plans for expanded backend support.

```mermaid
graph TB
    subgraph "Rust r2pipe Crate Architecture"
        subgraph "r2pipe_rs_crate" ["r2pipe.rs Crate"]
            CORE_API["Core API"]
            CURRENT_BACKEND["Current Backend<br/>(Process spawn)"]
        end
        
        subgraph "planned_backends" ["Planned Backends"]
            HTTP_BACKEND["HTTP Backend<br/>(In development)"]
            TCP_BACKEND["TCP Backend<br/>(In development)"]
            ASYNC_WRAPPER["Async API Wrapper<br/>(In development)"]
        end
        
        subgraph "External Dependencies"
            RADARE2_PROC["radare2 Process"]
            RADARE2_HTTP["radare2 HTTP Server"]
            RADARE2_TCP["radare2 TCP Server"]
        end
        
        subgraph "Rust Ecosystem Integration"
            CARGO["Cargo Package Manager"]
            RUSTDOC_SYSTEM["Rustdoc Documentation"]
            TRAVIS_CI["TravisCI Build System"]
        end
    end
    
    CORE_API --> CURRENT_BACKEND
    CURRENT_BACKEND --> RADARE2_PROC
    
    CORE_API -.-> HTTP_BACKEND
    CORE_API -.-> TCP_BACKEND
    CORE_API -.-> ASYNC_WRAPPER
    
    HTTP_BACKEND -.-> RADARE2_HTTP
    TCP_BACKEND -.-> RADARE2_TCP
    
    r2pipe_rs_crate --> CARGO
    r2pipe_rs_crate --> RUSTDOC_SYSTEM
    r2pipe_rs_crate --> TRAVIS_CI
```

**Sources:** [rust/README.md:6-17]()

## Development Roadmap and Planned Features

The Rust implementation has a clearly defined roadmap focusing on expanding connectivity options and improving the API design to leverage Rust's strengths in systems programming and async functionality.

| Feature Category | Current Status | Priority | Description |
|------------------|----------------|----------|-------------|
| Async API | Planned | High | Support for async/await patterns |
| HTTP Connectivity | Planned | High | Connect to radare2 HTTP servers |
| Custom Start Flags | Planned | Medium | Configurable r2 spawn parameters |
| TCP API | Planned | Medium | Direct TCP communication |
| Error Handling | Planned | High | Improved error types and handling |

```mermaid
graph LR
    subgraph "Development Timeline"
        CURRENT_STATE["Current State<br/>Basic Process Spawn"]
        
        subgraph "Phase 1 - Core Improvements"
            ASYNC_API["Async API Support"]
            ERROR_HANDLING["Better Error Handling"]
        end
        
        subgraph "Phase 2 - Network Backends"
            HTTP_SUPPORT["HTTP Connectivity"]
            TCP_SUPPORT["Plain TCP API"]
        end
        
        subgraph "Phase 3 - Advanced Features"
            CUSTOM_FLAGS["Custom r2 Start Flags"]
            ADVANCED_ERROR["Advanced Error Types"]
        end
        
        FUTURE_STATE["Mature Implementation"]
    end
    
    CURRENT_STATE --> ASYNC_API
    CURRENT_STATE --> ERROR_HANDLING
    
    ASYNC_API --> HTTP_SUPPORT
    ERROR_HANDLING --> HTTP_SUPPORT
    
    HTTP_SUPPORT --> TCP_SUPPORT
    TCP_SUPPORT --> CUSTOM_FLAGS
    CUSTOM_FLAGS --> ADVANCED_ERROR
    
    ADVANCED_ERROR --> FUTURE_STATE
```

**Sources:** [rust/README.md:11-17]()

## License and Contribution Model

The Rust implementation follows Rust ecosystem standards with dual licensing and clear contribution guidelines that align with both Apache and MIT licensing requirements.

```mermaid
graph TD
    subgraph "Licensing Structure"
        RUST_CRATE["r2pipe.rs Crate"]
        
        subgraph "Dual License Options"
            APACHE["Apache License 2.0<br/>LICENSE-APACHE"]
            MIT["MIT License<br/>LICENSE-MIT"]
        end
        
        subgraph "Contribution Requirements"
            EXPLICIT["Explicit contribution<br/>statement required"]
            DUAL_LICENSE["Dual licensing<br/>without additional terms"]
            APACHE_DEFINED["As defined in<br/>Apache-2.0 license"]
        end
    end
    
    RUST_CRATE --> APACHE
    RUST_CRATE --> MIT
    
    APACHE --> EXPLICIT
    MIT --> EXPLICIT
    EXPLICIT --> DUAL_LICENSE
    EXPLICIT --> APACHE_DEFINED
```

**Sources:** [rust/README.md:19-31]()

## Integration with Build and Testing Infrastructure

The Rust implementation integrates with standard Rust toolchain components and includes continuous integration setup for maintaining code quality.

| Component | Service/Tool | Purpose |
|-----------|-------------|---------|
| Build System | Cargo | Package management and compilation |
| Documentation | rustdoc → radare.github.io/r2pipe.rs | API documentation generation |
| CI/CD | TravisCI | Automated testing and builds |
| Package Registry | crates.io (implied) | Distribution platform |

**Sources:** [rust/README.md:4-8]()

## Relationship to Other r2pipe Implementations

Within the broader r2pipe ecosystem, the Rust implementation occupies a position as a systems programming language binding, complementing other low-level implementations while providing memory safety guarantees.

```mermaid
graph TB
    subgraph "Systems Programming Tier"
        RUST_IMPL["🦀 Rust r2pipe<br/>Early Development<br/>Memory Safe"]
        GO_IMPL["🐹 Go r2pipe<br/>CGO + Native<br/>Mature"]
        C_IMPL["🔧 C r2pipe<br/>libr_socket<br/>Foundation"]
    end
    
    subgraph "High-Level Tier"
        PYTHON_IMPL["🐍 Python<br/>Most Complete"]
        NODEJS_IMPL["🟨 NodeJS<br/>Promise Support"]
        TYPESCRIPT_IMPL["📘 TypeScript<br/>Type Safe"]
    end
    
    subgraph "radare2 Core"
        R2_CORE["radare2 Framework"]
        LIBR_CORE["libr_core"]
    end
    
    RUST_IMPL --> R2_CORE
    GO_IMPL --> LIBR_CORE
    C_IMPL --> LIBR_CORE
    
    PYTHON_IMPL --> R2_CORE
    NODEJS_IMPL --> R2_CORE
    TYPESCRIPT_IMPL --> R2_CORE
    
    RUST_IMPL -.-> GO_IMPL
    RUST_IMPL -.-> C_IMPL
```

**Sources:** [rust/README.md:1-32]()

The Rust implementation represents an important addition to the r2pipe ecosystem, bringing memory safety and systems programming capabilities while maintaining the familiar r2pipe API patterns established by other language bindings.

---

# Page: .NET Implementation

# .NET Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/FormExample/Makefile](dotnet/FormExample/Makefile)
- [dotnet/FormExample/rasm2net.cs](dotnet/FormExample/rasm2net.cs)
- [dotnet/Makefile](dotnet/Makefile)
- [dotnet/r2pipe-portable/Properties/AssemblyInfo.cs](dotnet/r2pipe-portable/Properties/AssemblyInfo.cs)
- [dotnet/r2pipe-portable/r2pipe-portable.csproj](dotnet/r2pipe-portable/r2pipe-portable.csproj)
- [dotnet/r2pipe.sln](dotnet/r2pipe.sln)
- [dotnet/r2pipe/HttpR2Pipe.cs](dotnet/r2pipe/HttpR2Pipe.cs)
- [dotnet/r2pipe/IR2Pipe.cs](dotnet/r2pipe/IR2Pipe.cs)
- [dotnet/r2pipe/Makefile](dotnet/r2pipe/Makefile)
- [dotnet/r2pipe/Program.cs](dotnet/r2pipe/Program.cs)
- [dotnet/r2pipe/QueuedR2Pipe.cs](dotnet/r2pipe/QueuedR2Pipe.cs)
- [dotnet/r2pipe/R2Pipe.cs](dotnet/r2pipe/R2Pipe.cs)
- [dotnet/r2pipe/RlangPipe.cs](dotnet/r2pipe/RlangPipe.cs)
- [dotnet/r2pipe/project.json](dotnet/r2pipe/project.json)
- [dotnet/r2pipe/r2pipe.csproj](dotnet/r2pipe/r2pipe.csproj)

</details>



The .NET implementation provides comprehensive C# bindings for r2pipe, supporting multiple communication backends and both synchronous and asynchronous operations. This implementation includes both a full-featured library and a portable class library version for broader .NET ecosystem compatibility.

For information about other language implementations, see [Language Implementations](#3).

## Overview

The .NET r2pipe implementation consists of several key projects and components:

| Component | Purpose | Target Framework |
|-----------|---------|------------------|
| `r2pipe` | Main library with full backend support | .NET Framework 4.8 |
| `r2pipe-portable` | Portable class library subset | .NET Standard (Profile111) |
| Examples | Demonstration applications | .NET Framework 4.8 |

The implementation supports multiple communication backends, command queuing, and provides both synchronous and asynchronous APIs through a common interface.

Sources: [dotnet/r2pipe.sln:1-40](), [dotnet/r2pipe/r2pipe.csproj:1-72](), [dotnet/r2pipe-portable/r2pipe-portable.csproj:1-67]()

## Architecture

### Class Hierarchy

```mermaid
graph TD
    IR2Pipe["IR2Pipe<br/>(Interface)"] 
    R2Pipe["R2Pipe<br/>(Process Backend)"]
    HttpR2Pipe["HttpR2Pipe<br/>(HTTP Backend)"] 
    RlangPipe["RlangPipe<br/>(Pipes Backend)"]
    DllR2Pipe["DllR2Pipe<br/>(Native Backend)"]
    QueuedR2Pipe["QueuedR2Pipe<br/>(Queuing Wrapper)"]
    
    IR2Pipe --> R2Pipe
    IR2Pipe --> HttpR2Pipe
    IR2Pipe --> RlangPipe
    IR2Pipe --> DllR2Pipe
    
    QueuedR2Pipe --> IR2Pipe
    
    R2Pipe --> Process["System.Diagnostics.Process"]
    HttpR2Pipe --> HttpClient["System.Net.Http.HttpClient"]
    RlangPipe --> NamedPipeClientStream["System.IO.Pipes.NamedPipeClientStream"]
    RlangPipe --> UnixStream["Mono.Unix.UnixStream"]
```

Sources: [dotnet/r2pipe/IR2Pipe.cs:8-30](), [dotnet/r2pipe/R2Pipe.cs:13-149](), [dotnet/r2pipe/HttpR2Pipe.cs:13-78](), [dotnet/r2pipe/RlangPipe.cs:17-156](), [dotnet/r2pipe/QueuedR2Pipe.cs:9-92]()

### Communication Backend Selection

```mermaid
graph LR
    ClientApp["Client Application"]
    
    subgraph "Backend Selection"
        ProcessBackend["new R2Pipe(file)"]
        HttpBackend["new HttpR2Pipe(uri)"]  
        PipeBackend["new RlangPipe()"]
        DllBackend["new DllR2Pipe()"]
    end
    
    subgraph "radare2 Instances"
        R2Process["radare2 -q0 file<br/>(Child Process)"]
        R2Http["radare2 -c=H<br/>(HTTP Server)"]
        R2Env["R2PIPE_IN/OUT<br/>(Environment)"]
        R2Native["libr_core<br/>(Native Library)"]
    end
    
    ClientApp --> ProcessBackend
    ClientApp --> HttpBackend
    ClientApp --> PipeBackend
    ClientApp --> DllBackend
    
    ProcessBackend --> R2Process
    HttpBackend --> R2Http
    PipeBackend --> R2Env
    DllBackend --> R2Native
```

Sources: [dotnet/r2pipe/R2Pipe.cs:52-74](), [dotnet/r2pipe/HttpR2Pipe.cs:29-45](), [dotnet/r2pipe/RlangPipe.cs:30-50]()

## Core Interface and Implementation

### IR2Pipe Interface

The `IR2Pipe` interface defines the contract for all r2pipe implementations:

```csharp
public interface IR2Pipe : IDisposable
{
    string RunCommand(string command);
    Task<string> RunCommandAsync(string command); // .NET 4.5+
}
```

All backend implementations must provide both synchronous and asynchronous command execution methods, with conditional compilation for older .NET Framework versions.

Sources: [dotnet/r2pipe/IR2Pipe.cs:9-30]()

### Process Backend (R2Pipe)

The primary implementation spawns radare2 as a child process and communicates through standard input/output streams:

```mermaid
graph LR
    R2PipeClass["R2Pipe"]
    
    subgraph "Process Management"
        StartInfo["ProcessStartInfo<br/>-q0 file args"]
        Process["System.Diagnostics.Process"]
        StdIn["StandardInput<br/>(StreamWriter)"]
        StdOut["StandardOutput<br/>(StreamReader)"]
    end
    
    subgraph "Methods"
        RunCommand["RunCommand(string)"]
        RunCommandAsync["RunCommandAsync(string)"]
        Dispose["Dispose()<br/>sends 'q!' command"]
    end
    
    R2PipeClass --> StartInfo
    StartInfo --> Process
    Process --> StdIn
    Process --> StdOut
    
    RunCommand --> StdIn
    StdOut --> RunCommand
    RunCommandAsync --> StdIn
    StdOut --> RunCommandAsync
```

Key implementation details:
- Uses `CreateNoWindow = true` and redirected streams for clean process interaction
- Sends initial `q!` command on disposal to properly terminate radare2
- Supports both default radare2 executable and custom executable paths

Sources: [dotnet/r2pipe/R2Pipe.cs:52-149]()

### HTTP Backend (HttpR2Pipe)

The HTTP backend connects to radare2's HTTP server interface:

```mermaid
graph LR
    HttpR2PipeClass["HttpR2Pipe"]
    
    subgraph "HTTP Client"
        HttpClient["System.Net.Http.HttpClient"]
        Uri["System.Uri<br/>(Base URL)"]
    end
    
    subgraph "Methods"
        RunCommand["RunCommand(command)<br/>GET /{command}"]
        RunCommandAsync["RunCommandAsync(command)<br/>GET /{command}"]
    end
    
    HttpR2PipeClass --> HttpClient
    HttpR2PipeClass --> Uri
    RunCommand --> HttpClient
    RunCommandAsync --> HttpClient
    
    HttpClient --> R2HttpServer["radare2 HTTP Server<br/>http://host:port"]
```

The implementation validates that URIs use HTTP/HTTPS schemes and constructs GET requests by appending commands to the base URI.

Sources: [dotnet/r2pipe/HttpR2Pipe.cs:13-78]()

### Named Pipe Backend (RlangPipe)

The `RlangPipe` class implements communication through named pipes on Windows and Unix domain sockets on Unix systems:

```mermaid
graph TD
    RlangPipe["RlangPipe"]
    
    subgraph "Platform Detection"
        WindowsPlatform["Windows<br/>NamedPipeClientStream"]
        UnixPlatform["Unix/MacOS<br/>UnixStream"]
    end
    
    subgraph "Environment Variables"
        R2PIPE_IN["R2PIPE_IN<br/>(Input FD)"]
        R2PIPE_OUT["R2PIPE_OUT<br/>(Output FD)"]
        R2PIPE_PATH["R2PIPE_PATH<br/>(Named Pipe)"]
    end
    
    subgraph "Conditional Compilation"
        MonoCS["#if __MonoCS__"]
        HavePipes["#if HAVE_PIPES"]
    end
    
    RlangPipe --> WindowsPlatform
    RlangPipe --> UnixPlatform
    
    UnixPlatform --> R2PIPE_IN
    UnixPlatform --> R2PIPE_OUT
    WindowsPlatform --> R2PIPE_PATH
    
    MonoCS --> UnixPlatform
    HavePipes --> RlangPipe
```

The implementation uses conditional compilation to support both Mono (Unix) and .NET Framework (Windows) environments, with a fallback stub when pipes are not available.

Sources: [dotnet/r2pipe/RlangPipe.cs:8-156]()

## Command Queuing System

### QueuedR2Pipe

The `QueuedR2Pipe` class provides a queue-based wrapper for batching multiple commands:

```mermaid
graph LR
    QueuedR2Pipe["QueuedR2Pipe<br/>Queue<R2Command>"]
    
    subgraph "Command Queue"
        R2Command1["R2Command<br/>{Command, Callback}"]
        R2Command2["R2Command<br/>{Command, Callback}"]
        R2CommandN["R2Command<br/>{Command, Callback}"]
    end
    
    subgraph "Backend Pipes"
        BackendPipe["IR2Pipe<br/>(Any Implementation)"]
    end
    
    subgraph "Execution Methods"
        ExecuteCommands["ExecuteCommands()<br/>(Synchronous)"]
        ExecuteCommandsAsync["ExecuteCommandsAsync()<br/>(Asynchronous)"]
    end
    
    QueuedR2Pipe --> R2Command1
    QueuedR2Pipe --> R2Command2
    QueuedR2Pipe --> R2CommandN
    
    ExecuteCommands --> BackendPipe
    ExecuteCommandsAsync --> BackendPipe
    
    BackendPipe --> RadareInstance["radare2 Instance"]
```

The queuing system allows applications to batch multiple commands and execute them efficiently, with callback functions to handle individual command results.

Sources: [dotnet/r2pipe/QueuedR2Pipe.cs:9-92](), [dotnet/r2pipe/CmdQueue.cs]()

## Build System and Project Configuration

### Main Project Configuration

The main `r2pipe.csproj` project targets .NET Framework 4.8 with comprehensive feature support:

| Configuration | Key Features |
|---------------|--------------|
| Debug | `HAVE_PIPES` and `DEBUG` symbols defined |
| Release | Optimized build with `HAVE_PIPES` symbol |
| Dependencies | System.Net.Http, Mono.Posix for cross-platform support |
| Signing | Optional strong name signing with key file |

Sources: [dotnet/r2pipe/r2pipe.csproj:20-51]()

### Portable Class Library

The portable version provides a subset of functionality for broader compatibility:

```mermaid
graph TD
    MainProject["r2pipe.csproj<br/>.NET Framework 4.8"]
    PortableProject["r2pipe-portable.csproj<br/>Profile111"]
    
    subgraph "Shared Files (Linked)"
        CmdQueue["CmdQueue.cs"]
        HttpR2Pipe["HttpR2Pipe.cs"]
        IR2Pipe["IR2Pipe.cs"]
        QueuedR2Pipe["QueuedR2Pipe.cs"]
    end
    
    subgraph "Excluded from Portable"
        R2PipeClass["R2Pipe.cs<br/>(Process Backend)"]
        RlangPipeClass["RlangPipe.cs<br/>(Pipes Backend)"]
        DllR2PipeClass["DllR2Pipe.cs<br/>(Native Backend)"]
    end
    
    MainProject --> CmdQueue
    MainProject --> HttpR2Pipe
    MainProject --> IR2Pipe
    MainProject --> QueuedR2Pipe
    MainProject --> R2PipeClass
    MainProject --> RlangPipeClass
    MainProject --> DllR2PipeClass
    
    PortableProject --> CmdQueue
    PortableProject --> HttpR2Pipe
    PortableProject --> IR2Pipe
    PortableProject --> QueuedR2Pipe
```

The portable version uses `PORTABLE` compilation symbol and excludes process-dependent backends to maintain broader platform compatibility.

Sources: [dotnet/r2pipe-portable/r2pipe-portable.csproj:44-58]()

### Build Automation

The Makefile provides build automation and packaging support:

| Target | Purpose |
|--------|---------|
| `all` | Build main library and examples |
| `examples` | Build HttpExample and LocalExample projects |
| `run` | Execute LocalExample with Mono |
| `nuget` | Create NuGet package |
| `clean` | Remove build artifacts |

The build system supports both xbuild (Mono) and MSBuild toolchains with optional assembly signing.

Sources: [dotnet/Makefile:1-48]()

## Examples and Usage Patterns

### Form-based Example Application

The FormExample demonstrates integration in a Windows Forms application:

```mermaid
graph LR
    FormApp["rasm2net.cs<br/>(Windows Forms)"]
    
    subgraph "UI Components"
        ArchCombo["Architecture ComboBox"]
        BitsCombo["Bits ComboBox"]
        InputRTB["Input RichTextBox"]
        OutputRTB["Output RichTextBox"]
    end
    
    subgraph "R2Pipe Integration"
        R2PipeField["IR2Pipe r2"]
        AssembleMethod["assemble() method"]
        DisasmMethod["disasm() method"]
        CmdMethod["Cmd() method"]
    end
    
    FormApp --> ArchCombo
    FormApp --> BitsCombo
    FormApp --> InputRTB
    FormApp --> OutputRTB
    
    AssembleMethod --> R2PipeField
    DisasmMethod --> R2PipeField
    CmdMethod --> R2PipeField
    
    R2PipeField --> R2Process["radare2 -q0 -"]
```

This example shows practical usage patterns including architecture selection, assembly/disassembly operations, and UI integration with r2pipe commands.

Sources: [dotnet/FormExample/rasm2net.cs:1-208]()

The .NET implementation provides a robust, multi-backend r2pipe library suitable for both desktop applications and portable environments, with comprehensive async support and flexible communication options.

---

# Page: Additional Language Bindings

# Additional Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile](c/Makefile)
- [c/README.md](c/README.md)
- [c/test-pipe.c](c/test-pipe.c)
- [c/test-pipe2.c](c/test-pipe2.c)
- [c/test-spawn.c](c/test-spawn.c)
- [dlang/Makefile](dlang/Makefile)
- [dlang/r2pipe.d](dlang/r2pipe.d)
- [dlang/test.d](dlang/test.d)
- [erlang/ORIGIN](erlang/ORIGIN)
- [erlang/src/r2pipe.erl](erlang/src/r2pipe.erl)
- [go/ORIGIN](go/ORIGIN)
- [haskell/.gitignore](haskell/.gitignore)
- [haskell/LICENSE](haskell/LICENSE)
- [haskell/R2Pipe.hs](haskell/R2Pipe.hs)
- [haskell/Setup.hs](haskell/Setup.hs)
- [haskell/example_r2pipe.hs](haskell/example_r2pipe.hs)
- [haskell/r2pipe.cabal](haskell/r2pipe.cabal)
- [newlisp/Makefile](newlisp/Makefile)
- [newlisp/main.lsp](newlisp/main.lsp)
- [newlisp/r2pipe.lsp](newlisp/r2pipe.lsp)
- [newlisp/test-lib.lsp](newlisp/test-lib.lsp)
- [newlisp/test-spawn.lsp](newlisp/test-spawn.lsp)
- [php/poc.php](php/poc.php)
- [ruby/r2pipe.rb](ruby/r2pipe.rb)
- [ruby/test.rb](ruby/test.rb)
- [rust/ORIGIN](rust/ORIGIN)
- [v/Makefile](v/Makefile)
- [v/README.md](v/README.md)
- [v/test.v](v/test.v)
- [v/v.mod](v/v.mod)
- [vala/Makefile](vala/Makefile)
- [vala/README.md](vala/README.md)
- [vala/main.vala](vala/main.vala)
- [vala/r2pipe.pc.acr](vala/r2pipe.pc.acr)
- [vala/r2pipe.vala](vala/r2pipe.vala)
- [zig/Makefile](zig/Makefile)
- [zig/README.md](zig/README.md)
- [zig/build.zig](zig/build.zig)
- [zig/main.zig](zig/main.zig)
- [zig/src/r2pipe.zig](zig/src/r2pipe.zig)
- [zig/test.zig](zig/test.zig)

</details>



This document covers the remaining language implementations in the r2pipe repository that provide specialized, experimental, or proof-of-concept bindings for various programming languages and domains. These implementations complement the primary language bindings documented in pages [3.1](#3.1) through [3.8](#3.8), offering support for academic languages, systems programming languages, and specialized use cases.

The bindings covered here include newLISP, Vala, D, C, Zig, V, Haskell, Ruby, Erlang, and PHP implementations, each with varying levels of maturity and feature completeness.

## Overview of Additional Bindings

The additional language bindings can be categorized into three main groups based on their target domains and implementation completeness:

```mermaid
graph TB
    subgraph "Additional Language Bindings Architecture"
        subgraph "Academic/Research Languages"
            NEWLISP["newLISP<br/>Multiple Contexts<br/>📁 newlisp/"]
            HASKELL["Haskell<br/>Type-Safe Functional<br/>📁 haskell/"]
            ERLANG["Erlang<br/>Actor Model<br/>📁 erlang/"]
        end
        
        subgraph "Systems Programming"
            C_LANG["C<br/>libr_socket Based<br/>📁 c/"]
            VALA["Vala<br/>GLib/GObject<br/>📁 vala/"]
            D_LANG["D<br/>Environment Pipes<br/>📁 dlang/"]
            ZIG["Zig<br/>File Descriptors<br/>📁 zig/"]
        end
        
        subgraph "Proof of Concept"
            V_LANG["V<br/>External Module<br/>📁 v/"]
            RUBY["Ruby<br/>Process+Environment<br/>📁 ruby/"]
            PHP["PHP<br/>Basic PoC<br/>📁 php/"]
        end
    end
    
    subgraph "Communication Backends"
        ENV_PIPES["Environment Pipes<br/>R2PIPE_IN/OUT"]
        PROCESS_SPAWN["Process Spawn<br/>radare2 -q0"]
        HTTP_SERVER["HTTP Server<br/>JSON API"]
        NATIVE_LIBS["Native Libraries<br/>libr_core"]
    end
    
    NEWLISP --> ENV_PIPES
    NEWLISP --> PROCESS_SPAWN  
    NEWLISP --> HTTP_SERVER
    NEWLISP --> NATIVE_LIBS
    
    HASKELL --> ENV_PIPES
    HASKELL --> PROCESS_SPAWN
    HASKELL --> HTTP_SERVER
    
    C_LANG --> NATIVE_LIBS
    VALA --> PROCESS_SPAWN
    D_LANG --> ENV_PIPES
    ZIG --> ENV_PIPES
    
    V_LANG --> NATIVE_LIBS
    RUBY --> ENV_PIPES
    RUBY --> PROCESS_SPAWN
    PHP --> PROCESS_SPAWN
```

Sources: [newlisp/r2pipe.lsp:1-111](), [haskell/R2Pipe.hs:1-48](), [c/README.md:1-32](), [vala/r2pipe.vala:1-193](), [dlang/r2pipe.d:1-44](), [zig/src/r2pipe.zig:1-46](), [ruby/r2pipe.rb:1-69](), [php/poc.php:1-32]()

## Academic and Research Language Bindings

### newLISP Implementation

The newLISP implementation is one of the most feature-complete additional bindings, providing multiple contexts for different communication backends through the `r2pipe.lsp` module.

**Key Features:**
- **Multiple contexts**: `r2pipe`, `r2pipe-http`, `r2pipe-spawn`, and `r2pipe-lib`
- **Full backend support**: Environment pipes, HTTP, process spawning, and native libraries
- **JSON parsing**: Built-in JSON support through `json-parse`
- **Dynamic library loading**: Automatic detection of `libr_core` across platforms

**API Structure:**
- `r2pipe:cmd` and `r2pipe:cmdj` for environment pipe communication
- `r2pipe-http:cmd` for HTTP-based communication  
- `r2pipe-spawn:new` for process spawning with pipe management
- `r2pipe-lib:new` for native library integration

Sources: [newlisp/r2pipe.lsp:1-111](), [newlisp/main.lsp:1-16](), [newlisp/test-spawn.lsp:1-10](), [newlisp/test-lib.lsp:1-11]()

### Haskell Implementation

The Haskell binding provides a type-safe functional interface with strong emphasis on correctness and composability through the `R2Pipe` module.

**Core Types:**
```haskell
data R2Context = HttpCtx String | PipeCtx Handle Handle
```

**Key Functions:**
- `open :: Maybe String -> IO R2Context` - Context creation with automatic backend detection
- `cmd :: R2Context -> String -> IO L.ByteString` - Command execution
- `cmdj :: JSON.FromJSON a => R2Context -> String -> IO (Maybe a)` - JSON command execution

**Backend Support:**
- HTTP communication through `Network.HTTP`
- Process spawning with `System.Process`
- Environment pipe detection via `R2PIPE_IN`/`R2PIPE_OUT`

Sources: [haskell/R2Pipe.hs:1-48](), [haskell/example_r2pipe.hs:1-15](), [haskell/r2pipe.cabal:1-23]()

### Erlang Implementation  

The Erlang binding implements r2pipe using the actor model through the `r2pipe` module with a separate `r2pipe_handler` process.

**Process Architecture:**
- `r2pipe_handler` manages the radare2 subprocess communication
- Asynchronous message passing for command execution
- JSON parsing through the `jsx` library

**API Functions:**
- `init(pipe, File, R2Bin)` - Initialize pipe communication
- `cmd({pipe, _}, Cmd)` - Execute command and return string result
- `cmdj({pipe, _}, Cmd)` - Execute command and parse JSON response

Sources: [erlang/src/r2pipe.erl:1-42]()

## Systems Programming Language Bindings

### C Implementation

The C implementation provides the foundation layer using `libr_socket` directly, offering the most direct access to radare2's native APIs.

```mermaid
graph LR
    subgraph "C r2pipe Architecture"
        APP["C Application"]
        R2PIPE_API["r2pipe_open()<br/>r2pipe_cmd()<br/>r2pipe_close()"]
        LIBR_SOCKET["libr_socket<br/>R2Pipe struct"]
        RADARE2["radare2 process"]
    end
    
    APP --> R2PIPE_API
    R2PIPE_API --> LIBR_SOCKET  
    LIBR_SOCKET --> RADARE2
```

**Core API:**
- `R2Pipe *r2pipe_open(const char *cmd)` - Open connection
- `char *r2pipe_cmd(R2Pipe *r2p, const char *cmd)` - Execute command
- `void r2pipe_close(R2Pipe *r2p)` - Close connection

**Build Requirements:**
- pkg-config integration with `r_socket`
- Compile flags: `$(shell pkg-config --cflags r_socket)`
- Link flags: `$(shell pkg-config --libs r_socket)`

Sources: [c/README.md:1-32](), [c/test-spawn.c:1-24](), [c/test-pipe.c:1-22](), [c/Makefile:1-27]()

### Vala Implementation

The Vala binding provides both synchronous and asynchronous APIs built on GLib/GObject infrastructure through the `R2Pipe` class.

**Class Structure:**
- `R2Pipe(string file)` - Default async constructor
- `R2Pipe.sync(string file)` - Synchronous constructor  
- `R2Pipe.async(string file)` - Explicit async constructor

**Communication Methods:**
- `string? cmd(string cmd, Callback? cb = null)` - Flexible command execution
- `string? cmdSync(string cmd)` - Synchronous command execution
- IOChannel-based pipe management with event watching

**Build System:**
- Integration with pkg-config through `r2pipe.pc`
- Vala compiler with library generation: `valac --library=r2pipe`
- Installation targets for headers, libraries, and VAPI files

Sources: [vala/r2pipe.vala:1-193](), [vala/main.vala:1-24](), [vala/Makefile:1-24](), [vala/r2pipe.pc.acr:1-12]()

### D Language Implementation

The D implementation focuses on environment pipe communication through the `r2pipe` module with direct system call usage.

**Core Features:**
- Environment variable detection: `R2PIPE_IN` and `R2PIPE_OUT`  
- Direct POSIX system calls: `core.sys.posix.unistd.read/write`
- JSON parsing through `std.json.parseJSON`
- Null-terminated response handling

**API Methods:**
- `R2Pipe open()` - Static factory method
- `string cmd(string c)` - Command execution with system calls
- `JSONValue cmdj(string s)` - JSON command execution

Sources: [dlang/r2pipe.d:1-44](), [dlang/test.d:1-11](), [dlang/Makefile:1-4]()

### Zig Implementation

The Zig implementation provides a minimal but functional binding focusing on environment pipe communication through the `R2Pipe` struct.

**Structure Definition:**
```zig
pub const R2Pipe = struct {
    fd_in: i32 = -1,
    fd_out: i32 = -1,
}
```

**Key Functions:**
- `open(file: []const u8) !R2Pipe` - Environment-based initialization
- `cmd(r2: R2Pipe, s: []const u8) ![]const u8` - Direct file descriptor I/O
- Environment variable parsing through `std.process.getEnvMap`

Sources: [zig/src/r2pipe.zig:1-46](), [zig/main.zig:1-22](), [zig/README.md:1-27]()

## Scripting and Proof-of-Concept Bindings

### Ruby Implementation

The Ruby implementation in the `R2Pipe` class provides a clean object-oriented interface supporting both environment pipes and process spawning.

**Backend Detection:**
```ruby
def initialize(file = nil)
  @file = file
  if file.nil?
    fd_in, fd_out = getfds  # Environment pipes
    # ...
  else
    execute file  # Process spawning
  end
end
```

**Core Methods:**
- `cmd(str)` - Execute command and return string result
- `cmdj(str)` - Execute command and parse JSON response  
- `quit` - Clean shutdown with process management

**Features:**
- Automatic backend selection based on constructor parameters
- JSON parsing through Ruby's built-in `JSON` module
- Shell escaping through `Shellwords.shellescape`

Sources: [ruby/r2pipe.rb:1-69](), [ruby/test.rb:1-20]()

### V Language Binding

The V implementation represents a minimal binding that delegates to an external module `radare.r2`.

**Usage Pattern:**
```v  
import radare.r2

c := r2.new()
print(c.cmd('?E Hello'))
c.free()
```

**Key Characteristics:**
- External dependency on `radare.r2` module
- Minimal API surface with `new()`, `cmd()`, and `free()` methods
- Memory management considerations with manual `free()` calls

Sources: [v/test.v:1-10](), [v/v.mod:1-6](), [v/README.md:1-13]()

### PHP Proof of Concept

The PHP implementation provides a basic proof-of-concept using `proc_open` for process communication.

**Process Management:**
```php
$descs = array(
    0 => array("pipe", "r"),  // stdin  
    1 => array("pipe", "w"),  // stdout
    2 => array("pipe", "w")   // stderr
);
$proc = proc_open("radare2 -q0 /bin/ls", $descs, $pipes);
```

**API Functions:**
- `r2cmd($cmd)` - Execute command and return trimmed result
- `r2cmdj($cmd)` - Execute command and decode JSON response

Sources: [php/poc.php:1-32]()

## Feature Comparison Matrix

```mermaid
graph TD
    subgraph "Feature Support Matrix"
        subgraph "Full-Featured"
            NEWLISP_F["newLISP<br/>✅ All Backends<br/>✅ JSON Support<br/>✅ Multiple Contexts<br/>✅ Native Bindings"]
        end
        
        subgraph "Specialized Systems"
            C_F["C<br/>✅ libr_socket<br/>✅ Foundation Layer<br/>⚠️ Manual Memory<br/>✅ Direct Access"]
            
            VALA_F["Vala<br/>✅ Async/Sync<br/>✅ GLib Integration<br/>✅ Build System<br/>✅ Event-Driven"]
            
            HASKELL_F["Haskell<br/>✅ HTTP/Process/Pipes<br/>✅ Type Safety<br/>✅ JSON Parsing<br/>⚠️ Academic Use"]
        end
        
        subgraph "Environment-Only"
            D_F["D<br/>✅ Environment Pipes<br/>✅ JSON Support<br/>✅ System Calls<br/>⚠️ Limited Backend"]
            
            ZIG_F["Zig<br/>✅ Environment Pipes<br/>✅ Error Handling<br/>📋 Spawn Planned<br/>⚠️ Minimal Features"]
            
            RUBY_F["Ruby<br/>✅ Process/Environment<br/>✅ JSON Support<br/>✅ Clean OOP API<br/>⚠️ Limited Testing"]
        end
        
        subgraph "Proof-of-Concept"
            V_F["V<br/>⚠️ External Dependency<br/>📋 Basic API<br/>⚠️ Memory Management<br/>📋 Early Stage"]
            
            PHP_F["PHP<br/>✅ Process Communication<br/>✅ JSON Support<br/>⚠️ Basic PoC<br/>⚠️ No Error Handling"]
            
            ERLANG_F["Erlang<br/>✅ Actor Model<br/>✅ JSON Support<br/>📋 Async Messages<br/>⚠️ Niche Usage"]
        end
    end
```

| Language | Environment Pipes | Process Spawn | HTTP | Native | JSON | Build System |
|----------|-------------------|---------------|------|--------|------|--------------|
| newLISP  | ✅ | ✅ | ✅ | ✅ | ✅ | Basic |
| C        | ❌ | ✅ | ❌ | ✅ | ❌ | pkg-config |
| Vala     | ❌ | ✅ | ❌ | ❌ | ❌ | Advanced |
| Haskell  | ✅ | ✅ | ✅ | ❌ | ✅ | Cabal |
| D        | ✅ | ❌ | ❌ | ❌ | ✅ | Basic |
| Zig      | ✅ | 📋 | ❌ | ❌ | ❌ | Basic |
| Ruby     | ✅ | ✅ | ❌ | ❌ | ✅ | None |
| V        | ❌ | ❌ | ❌ | ✅ | ❌ | v.mod |
| PHP      | ❌ | ✅ | ❌ | ❌ | ✅ | None |
| Erlang   | ❌ | ✅ | ❌ | ❌ | ✅ | None |

Sources: [newlisp/r2pipe.lsp:21-109](), [c/test-spawn.c:11-23](), [vala/r2pipe.vala:111-192](), [haskell/R2Pipe.hs:28-47](), [dlang/r2pipe.d:17-38](), [zig/src/r2pipe.zig:35-45](), [ruby/r2pipe.rb:10-40](), [php/poc.php:10-28]()

## Build and Installation

### Build System Integration

Most additional bindings use simple Makefile-based build systems with varying levels of sophistication:

**Vala (Most Advanced):**
- Integrated with ACR build system via `r2pipe.pc.acr`
- Supports installation/uninstallation targets
- Generates pkg-config files, VAPI files, and static libraries

**C (Foundation):**  
- pkg-config integration with radare2's `r_socket`
- Multiple test targets: `test-pipe`, `test-pipe2`, `test-spawn`
- Automatic dependency detection

**Haskell (Package Manager):**
- Cabal package manager integration through `r2pipe.cabal`
- Dependency management for `HTTP`, `aeson`, `process`, `bytestring`
- Separate library and executable targets

**Minimal Build Systems:**
- D, Zig, V: Basic compilation commands
- Ruby, PHP, Erlang: Script-based with no formal build system

Sources: [vala/Makefile:1-24](), [c/Makefile:1-27](), [haskell/r2pipe.cabal:1-23](), [dlang/Makefile:1-4](), [zig/Makefile:1-4]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.acr](Makefile.acr)
- [autogen.sh](autogen.sh)
- [configure](configure)
- [configure.acr](configure.acr)

</details>



This document covers the build system architecture, configuration process, and development workflows for the radare2-r2pipe multi-language binding repository. The build system is based on ACR (Auto Configuration Replacement) and provides cross-platform compilation support for all language implementations.

For information about testing infrastructure and continuous integration, see [Testing and Quality Assurance](#6). For language-specific build configurations, see [Language Implementations](#3).

## ACR Build System Overview

The radare2-r2pipe repository uses ACR (Auto Configuration Replacement) v2.1.4 as its primary build system. ACR is a lightweight alternative to GNU autotools that generates configuration scripts and makefiles from template files.

### Build System Architecture

```mermaid
graph TD
    subgraph "ACR Template System"
        CONFIGURE_ACR["configure.acr<br/>Main Configuration Template"]
        MAKEFILE_ACR["Makefile.acr<br/>Build Template"]
        AUTOGEN["autogen.sh<br/>Generation Script"]
    end
    
    subgraph "Generated Build Files"
        CONFIGURE_SCRIPT["configure<br/>Generated Configuration Script"]
        MAKEFILE["Makefile<br/>Generated Build File"]
    end
    
    subgraph "ACR Core Functions"
        GUESS_OS["guess_os()<br/>Platform Detection"]
        SPLIT_HOST["split_host()<br/>Target Parsing"]
        PARSE_OPTIONS["parse_options()<br/>Argument Processing"]
        CREATE_ENVIRON["create_environ()<br/>Environment Setup"]
    end
    
    subgraph "Configuration Variables"
        PREFIX_VAR["PREFIX<br/>/usr/local"]
        VPATH_VAR["VPATH<br/>Source Directory"]
        BUILD_HOST_TARGET["BUILD, HOST, TARGET<br/>Platform Triplets"]
        ENVWORDS["ENVWORDS<br/>Substitution Variables"]
    end
    
    AUTOGEN --> CONFIGURE_ACR
    CONFIGURE_ACR --> CONFIGURE_SCRIPT
    MAKEFILE_ACR --> MAKEFILE
    
    CONFIGURE_SCRIPT --> GUESS_OS
    CONFIGURE_SCRIPT --> SPLIT_HOST
    CONFIGURE_SCRIPT --> PARSE_OPTIONS
    CONFIGURE_SCRIPT --> CREATE_ENVIRON
    
    CREATE_ENVIRON --> PREFIX_VAR
    CREATE_ENVIRON --> VPATH_VAR
    CREATE_ENVIRON --> BUILD_HOST_TARGET
    CREATE_ENVIRON --> ENVWORDS
```

Sources: [configure.acr:1-7](), [autogen.sh:1-28](), [configure:63-75](), [configure:88-116](), [configure:194-274]()

### Project Configuration

The build system defines core project metadata and build parameters through ACR templates:

| Configuration Item | Value | Source Location |
|-------------------|--------|-----------------|
| Package Name | `radare2-r2pipe` | [configure.acr:1]() |
| Version | `5.9.0` | [configure.acr:2]() |
| Contact | `pancake <pancake@nopcode.org>` | [configure.acr:3]() |
| Subdirectories | `./Makefile` | [configure.acr:5]() |
| Report Variables | `PREFIX` | [configure.acr:7]() |

Sources: [configure.acr:1-7](), [configure:115]()

## Configuration Process

### Platform Detection and Cross-compilation

The build system supports comprehensive platform detection and cross-compilation through the `guess_os()` function and host/target parsing:

```mermaid
graph TB
    subgraph "Platform Detection Flow"
        START["./configure"]
        DETECT_OS["guess_os()<br/>uname -m, uname -s"]
        WSL_CHECK["WSL Detection<br/>grep Microsoft/WSL"]
        GNU_CHECK["GNU Tools Check<br/>uname --help"]
        CPU_NORM["CPU Normalization<br/>ppc → powerpc"]
    end
    
    subgraph "Host Configuration"
        BUILD_SET["BUILD = guess_os()"]
        HOST_SET["HOST = BUILD (default)"]
        TARGET_SET["TARGET = HOST (default)"]
        CROSSBUILD_FLAG["CROSSBUILD = 0|1"]
    end
    
    subgraph "Directory Structure"
        PREFIX_DEFAULT["PREFIX = /usr/local"]
        BINDIR_VAR["BINDIR = PREFIX/bin"]
        LIBDIR_VAR["LIBDIR = PREFIX/lib"]
        DATADIR_VAR["DATADIR = PREFIX/share"]
        DOCDIR_VAR["DOCDIR = PREFIX/share/doc/radare2-r2pipe"]
    end
    
    START --> DETECT_OS
    DETECT_OS --> WSL_CHECK
    WSL_CHECK --> GNU_CHECK
    GNU_CHECK --> CPU_NORM
    
    CPU_NORM --> BUILD_SET
    BUILD_SET --> HOST_SET
    HOST_SET --> TARGET_SET
    TARGET_SET --> CROSSBUILD_FLAG
    
    CROSSBUILD_FLAG --> PREFIX_DEFAULT
    PREFIX_DEFAULT --> BINDIR_VAR
    PREFIX_DEFAULT --> LIBDIR_VAR
    PREFIX_DEFAULT --> DATADIR_VAR
    PREFIX_DEFAULT --> DOCDIR_VAR
```

Sources: [configure:63-75](), [configure:81-83](), [configure:88-116](), [configure:225-231]()

### Configuration Options

The build system accepts standard GNU autotools-compatible configuration options:

| Option Category | Examples | Function |
|----------------|----------|----------|
| Installation Paths | `--prefix`, `--bindir`, `--libdir` | [parse_options:232-269]() |
| Cross-compilation | `--build`, `--host`, `--target` | [parse_options:225-231]() |
| Help and Version | `--help`, `--version`, `--quiet` | [parse_options:206-214]() |
| System Configuration | `--sysconfdir`, `--localstatedir` | [parse_options:248-257]() |

Sources: [configure:118-165](), [configure:194-274]()

## Template Processing and File Generation

### ACR Template Substitution

The configuration process uses sophisticated template substitution to generate final build files:

```mermaid
graph LR
    subgraph "Template Variables"
        ENVWORDS_LIST["ENVWORDS<br/>288 substitution variables"]
        VAR_VALUES["Variable Values<br/>PREFIX, VPATH, VERSION, etc."]
    end
    
    subgraph "Substitution Engine"
        SED_FLAGS["SEDFLAGS<br/>sed expressions"]
        TEMPLATE_LOOP["Template Processing Loop<br/>for A in ENVWORDS"]
        VAR_ESCAPE["Variable Escaping<br/>comma → \\\,"]
    end
    
    subgraph "File Generation"
        ACR_FILES["*.acr Template Files"]
        TMP_FILES["*.tmp Intermediate Files"]
        FINAL_FILES["Final Build Files"]
    end
    
    subgraph "Conditional Processing"
        MARK_CHECK["##VAR## Markers"]
        AWK_FILTER["AWK Conditional Filter"]
        ZERO_VALUE_HIDE["Hide FALSE (0) Values"]
    end
    
    ENVWORDS_LIST --> TEMPLATE_LOOP
    VAR_VALUES --> VAR_ESCAPE
    VAR_ESCAPE --> SED_FLAGS
    
    ACR_FILES --> TMP_FILES
    SED_FLAGS --> TMP_FILES
    
    TMP_FILES --> MARK_CHECK
    MARK_CHECK --> AWK_FILTER
    AWK_FILTER --> ZERO_VALUE_HIDE
    ZERO_VALUE_HIDE --> FINAL_FILES
```

Sources: [configure:288-289](), [configure:303-314](), [configure:315-344](), [configure:332-341]()

### Build Generation Script

The `autogen.sh` script automates the build system generation process:

```mermaid
graph TD
    subgraph "autogen.sh Workflow"
        START_AUTO["./autogen.sh"]
        CHECK_R2PM["r2pm -h check"]
        INSTALL_ACR["r2pm -i acr"]
        RUN_ACR_R2PM["r2pm -r acr -p"]
        RUN_ACR_DIRECT["acr -p"]
        RUN_CONFIGURE["./configure $*"]
    end
    
    subgraph "ACR Installation Methods"
        R2PM_METHOD["r2pm Package Manager<br/>Preferred Method"]
        DIRECT_METHOD["Direct acr Command<br/>Fallback Method"]
    end
    
    subgraph "Generated Files"
        CONFIGURE_OUT["configure script"]
        MAKEFILE_OUT["Makefile"]
    end
    
    START_AUTO --> CHECK_R2PM
    CHECK_R2PM -->|Success| INSTALL_ACR
    CHECK_R2PM -->|Failure| RUN_ACR_DIRECT
    
    INSTALL_ACR --> RUN_ACR_R2PM
    RUN_ACR_R2PM --> RUN_CONFIGURE
    RUN_ACR_DIRECT --> RUN_CONFIGURE
    
    RUN_ACR_R2PM --> CONFIGURE_OUT
    RUN_ACR_R2PM --> MAKEFILE_OUT
    RUN_ACR_DIRECT --> CONFIGURE_OUT
    RUN_ACR_DIRECT --> MAKEFILE_OUT
    
    R2PM_METHOD --> RUN_ACR_R2PM
    DIRECT_METHOD --> RUN_ACR_DIRECT
```

Sources: [autogen.sh:9-27](), [autogen.sh:1-8]()

## Development Workflow and Distribution

### Multi-language Build Coordination

The top-level Makefile coordinates builds across all language implementations:

```mermaid
graph TB
    subgraph "Build Targets"
        ALL_TARGET["all:<br/>Nothing to do"]
        CLEAN_TARGET["clean:<br/>Language-specific cleanup"]
        DIST_TARGET["dist:<br/>Distribution creation"]
        SYNC_TARGET["sync:<br/>Remote repository sync"]
    end
    
    subgraph "Remote Repositories"
        REMOTE_LIST["REMOTE = ocaml go rust erlang"]
        ORIGIN_FILE["ORIGIN file<br/>Repository source"]
        REMOTE_CLONE["git clone operations"]
    end
    
    subgraph "Distribution Process"
        DISTDIR["DISTDIR = radare2-r2pipe-$(VERSION)"]
        GIT_CLONE["git clone . $(DISTDIR)"]
        RSYNC_MAKE["$(MAKE) -C $(DISTDIR) rsync"]
        TAR_CREATE["tar czvf $(DISTDIR).tar.gz"]
    end
    
    subgraph "Cleanup Operations"
        MAKE_CLEAN["for a in */Makefile; do $(MAKE) -C $$a"]
        NODE_MODULES_CLEAN["rm -rf */node_modules"]
    end
    
    ALL_TARGET --> CLEAN_TARGET
    CLEAN_TARGET --> MAKE_CLEAN
    CLEAN_TARGET --> NODE_MODULES_CLEAN
    
    DIST_TARGET --> DISTDIR
    DISTDIR --> GIT_CLONE
    GIT_CLONE --> RSYNC_MAKE
    RSYNC_MAKE --> TAR_CREATE
    
    SYNC_TARGET --> REMOTE_LIST
    REMOTE_LIST --> ORIGIN_FILE
    ORIGIN_FILE --> REMOTE_CLONE
```

Sources: [Makefile.acr:3-4](), [Makefile.acr:7-12](), [Makefile.acr:14-19](), [Makefile.acr:21-30]()

### Cross-platform Installation Support

The build system provides comprehensive installation directory configuration:

| Directory Variable | Default Value | Configuration Flag |
|-------------------|---------------|-------------------|
| `PREFIX` | `/usr/local` | `--prefix` |
| `BINDIR` | `${SPREFIX}/bin` | `--bindir` |
| `LIBDIR` | `${SPREFIX}/lib` | `--libdir` |
| `INCLUDEDIR` | `${SPREFIX}/include` | `--includedir` |
| `DATADIR` | `${SPREFIX}/share` | `--datadir` |
| `DOCDIR` | `${DATADIR}/doc/radare2-r2pipe` | `--docdir` |
| `MANDIR` | `${DATADIR}/man` | `--mandir` |
| `SYSCONFDIR` | `${SPREFIX}/etc` | `--sysconfdir` |

Sources: [configure:89-103](), [configure:136-155]()

The build system automatically detects installation tools and sets appropriate variables for cross-platform compatibility:

- `INSTALL`: Prefers `ginstall` over `install` when available [configure:104-107]()
- `INSTALL_PROGRAM`, `INSTALL_DATA`, `INSTALL_LIB`: Platform-specific installation modes [configure:108-114]()
- Library path handling: Uses `-Wl,-install_name,` on Darwin, `-Wl,-R` elsewhere [configure:199-203]()

Sources: [configure:104-114](), [configure:199-203]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/010-to-r2.py](python/examples/010-to-r2.py)
- [python/examples/bug.py](python/examples/bug.py)
- [python/examples/libgraph.py](python/examples/libgraph.py)
- [python/examples/ls](python/examples/ls)
- [python/examples/sync/talkto.py](python/examples/sync/talkto.py)
- [python/examples/syscall/int.py](python/examples/syscall/int.py)
- [python/examples/syscall/int.r2](python/examples/syscall/int.r2)
- [python/examples/syscall/int.sh](python/examples/syscall/int.sh)
- [python/examples/test-backends.py](python/examples/test-backends.py)
- [python/examples/test.py](python/examples/test.py)
- [r2core-js/tuto/Makefile](r2core-js/tuto/Makefile)
- [r2core-js/tuto/engine.js](r2core-js/tuto/engine.js)
- [r2core-js/tuto/index.html](r2core-js/tuto/index.html)
- [r2core-js/tuto/index.js](r2core-js/tuto/index.js)
- [r2core-js/tuto/main.html](r2core-js/tuto/main.html)
- [r2core-js/tuto/make.js](r2core-js/tuto/make.js)
- [r2core-js/tuto/package.json](r2core-js/tuto/package.json)
- [r2core-js/tuto/pako.js](r2core-js/tuto/pako.js)
- [r2core-js/tuto/tuto01.yaml](r2core-js/tuto/tuto01.yaml)

</details>



This document covers the practical examples and interactive tutorial systems provided in the r2pipe repository to help users learn and implement r2pipe integration patterns. The examples range from basic usage demonstrations to advanced integration scenarios, while the tutorial system provides an interactive web-based learning environment.

For implementation details of specific language bindings, see the individual language documentation pages ([Python Implementation](#3.1), [JavaScript/NodeJS Implementation](#3.2), etc.). For core architectural concepts, refer to [Core Architecture and Concepts](#2).

## Example Categories and Use Cases

The repository provides examples across multiple categories, each demonstrating different aspects of r2pipe usage:

```mermaid
graph TD
    subgraph "Python Examples"
        A["test.py"] --> B["Basic Usage Testing"]
        C["bug.py"] --> D["Command Verification"]
        E["libgraph.py"] --> F["Dependency Analysis"]
        G["test-backends.py"] --> H["Backend Comparison"]
        I["010-to-r2.py"] --> J["Tool Integration"]
        K["syscall/int.py"] --> L["Runtime Interception"]
    end
    
    subgraph "Tutorial System"
        M["r2core-js/tuto"] --> N["Interactive Learning"]
        O["tuto01.yaml"] --> P["Tutorial Configuration"]
        Q["engine.js"] --> R["Progress Tracking"]
    end
    
    subgraph "Core Concepts"
        S["Basic r2pipe Operations"]
        T["Backend Selection"]
        U["Advanced Integration"]
        V["Real-time Analysis"]
    end
    
    B --> S
    D --> S
    H --> T
    F --> U
    J --> U
    L --> V
    N --> S
    P --> S
    R --> S
```

Sources: [python/examples/test.py:1-24](), [python/examples/bug.py:1-36](), [python/examples/libgraph.py:1-67](), [python/examples/test-backends.py:1-40](), [python/examples/010-to-r2.py:1-51](), [python/examples/syscall/int.py:1-18](), [r2core-js/tuto/tuto01.yaml:1-30](), [r2core-js/tuto/engine.js:1-60]()

## Basic Usage Examples

### Simple r2pipe Operations

The foundational examples demonstrate basic r2pipe patterns:

| Example | Purpose | Key Operations |
|---------|---------|---------------|
| `test.py` | Basic binary analysis | `r2pipe.open()`, `cmd()`, `quit()` |
| `bug.py` | Command verification | Multiple `r2pipe.open()` instances, output validation |

The `test.py` example shows the minimal r2pipe workflow:

```python
# Basic pattern from test.py
r2 = r2pipe.open(curdir + "/ls", ["-2"])
r2.cmd("aa")  # Auto-analysis
pi1 = r2.cmd("pi 1 @e:scr.color=0").strip()
r2.quit()
```

Sources: [python/examples/test.py:7-23](), [python/examples/bug.py:19-35]()

### Backend Testing Framework

The `test-backends.py` example demonstrates r2pipe's multi-backend architecture:

```mermaid
graph LR
    A["test-backends.py"] --> B["Local Process"]
    A --> C["TCP Server"]
    A --> D["HTTP Server"]
    
    B --> E["r2pipe.open('/bin/ls')"]
    C --> F["r2pipe.open('tcp://127.0.0.1:9080')"]
    D --> G["r2pipe.open('http://127.0.0.1:9090')"]
    
    E --> H["Direct Process Communication"]
    F --> I["Network Socket Communication"]
    G --> J["HTTP REST Communication"]
```

The backend testing workflow follows this pattern:
1. **Server Setup**: Launch radare2 instances with network listeners
2. **Backend Testing**: Connect using different r2pipe backends
3. **Command Verification**: Execute identical commands across all backends
4. **Cleanup**: Terminate server processes

Sources: [python/examples/test-backends.py:7-39]()

## Advanced Integration Examples

### Library Dependency Analysis

The `libgraph.py` example demonstrates advanced r2pipe usage for creating dependency graphs:

```python
# Core functions from libgraph.py
def getlibs(lib):
    return r2.syscmdj("rabin2 -lj %s" % (lib))["libs"]

def makeNode(name):
    r2.cmd("agn %s" % (filter(name)))

def makeEdge(f, t):
    r2.cmd("age %s %s" % (filter(f), filter(t)))
```

This example showcases:
- **External Tool Integration**: Using `rabin2` via `syscmdj()`
- **Graph Generation**: Building visual dependency graphs
- **Recursive Analysis**: Traversing dependency trees
- **Output Formatting**: Supporting both ASCII and DOT formats

Sources: [python/examples/libgraph.py:22-62]()

### Tool Integration Framework

The `010-to-r2.py` example bridges 010 Editor templates with radare2:

```python
# Template parsing integration
dom = pfp.parse(data_file=binfile, template_file=template)
rows = dom._pfp__show(include_offset=True)

for line in rows.split("\n"):
    # Convert 010 Editor structures to r2 flags
    flagName = "struct." + filterFlagName(fn)
    print "f " + flagName + " = " + cols[0]
```

This demonstrates:
- **External Parser Integration**: Using `pfp` library for 010 Editor templates
- **Flag Generation**: Converting structures to radare2 flags
- **Batch Processing**: Automated conversion workflows

Sources: [python/examples/010-to-r2.py:25-50]()

## Interactive Web Tutorial System

The r2core-js tutorial provides a comprehensive web-based learning environment:

```mermaid
graph TB
    subgraph "Tutorial Architecture"
        A["main.html"] --> B["User Interface"]
        C["index.js"] --> D["Core Logic"]
        E["tuto01.yaml"] --> F["Tutorial Content"]
        G["engine.js"] --> H["Progress Engine"]
        I["pako.js"] --> J["r2core.js Loading"]
    end
    
    subgraph "User Interaction Flow"
        K["loadR2Core()"] --> L["Decompress r2core.js"]
        L --> M["Initialize WASM Module"]
        M --> N["ready()"]
        N --> O["Setup Event Handlers"]
        O --> P["runCommand()"]
        P --> Q["checkLevel()"]
        Q --> R["winLevel()"]
    end
    
    subgraph "Tutorial Features"
        S["Command Input"]
        T["Output Display"] 
        U["Speech Synthesis"]
        V["Progress Tracking"]
        W["Level Validation"]
    end
    
    B --> S
    D --> T
    D --> U
    H --> V
    H --> W
```

Sources: [r2core-js/tuto/main.html:1-41](), [r2core-js/tuto/index.js:1-169](), [r2core-js/tuto/engine.js:1-60]()

### Tutorial Configuration System

The tutorial system uses YAML configuration for content management:

```yaml
# Tutorial step structure from tuto01.yaml
- title: Welcome to the radare2 web tutorial! Press 'enter' in the input box to open the crackme
  expect:
          input: o crackme
- title: To start we must learn the question mark ('?') Command that will show the list of root commands.
  expect:
          input: ?
```

Tutorial validation supports multiple expectation types:
- **Input Matching**: Exact command input validation
- **Output Matching**: Expected command output verification  
- **Pattern Matching**: Suffix-based input validation (`inputEndsWith`)

The `checkLevel()` function implements validation logic:

```javascript
function checkLevel(inp, out) {
	var e = tutorial[level].expect;
	if (e.input) {
		return inp.trim() == e.input;
	}
	if (e.inputEndsWith) {
		return inp.trim().endsWith(e.inputEndsWith);
	}
	if (e.output) {
		return out.trim() == e.output;
	}
	return false;
}
```

Sources: [r2core-js/tuto/tuto01.yaml:6-30](), [r2core-js/tuto/engine.js:27-41]()

### Web Assembly Integration

The tutorial system loads radare2 as a WebAssembly module:

```javascript
// r2core.js loading and initialization
function loadR2Core() {
    var xhr = new XMLHttpRequest();
    xhr.open('GET', 'r2core.js.gz', true);
    xhr.responseType = 'arraybuffer';
    // Decompress using pako.js
    var res = pako.inflate(myBlob);
    // Execute as JavaScript
    var script = document.createElement('script');
    script.innerText = binaryString;
    document.head.appendChild(script);
}

function ready() {
    // Initialize WASM functions
    r2.cmd = Module.cwrap('r2_asmjs_cmd', 'string', ['number', 'string']);
    r2.openurl = Module.cwrap('r2_asmjs_openurl', 'void', ['number', 'string']);
}
```

This enables:
- **Browser-native radare2**: Full radare2 functionality in web browsers
- **No Server Dependencies**: Completely client-side execution
- **Interactive Learning**: Real-time command execution and feedback

Sources: [r2core-js/tuto/index.js:12-40](), [r2core-js/tuto/index.js:109-118]()

## Runtime Analysis Examples

### Syscall Interception

The syscall examples demonstrate runtime analysis capabilities:

```mermaid
graph LR
    A["int.r2"] --> B["Configure ESIL Environment"]
    B --> C["Load Binary Data"]
    C --> D["Set Interrupt Handler"]
    D --> E["int.py"]
    
    E --> F["Intercept INT 0x80"]
    F --> G["Parse System Call"]
    G --> H["Extract Parameters"]
    H --> I["Generate Output"]
    
    subgraph "Handler Logic"
        J["Exit Syscall (eax=1)"]
        K["Write Syscall (eax=4)"]
        L["INT3 Breakpoint"]
    end
    
    F --> J
    F --> K  
    F --> L
```

The interrupt handler processes different syscall types:

```python
# Syscall processing from int.py
r2p = r2pipe.open()
num = int(sys.argv[1])
if num == 0x80:
    r = r2p.cmdj("arj")  # Get registers as JSON
    if r["eax"] == 1:    # Exit syscall
        print "[SYSCALL EXIT] %d" % (r["ebx"])
    elif r["eax"] == 4:  # Write syscall
        msg = r2p.cmd("psz %d@%d" % (r["edx"], r["ecx"]))
        print "[WRITE SYSCALL] ==> %s" % (msg)
```

The configuration integrates Python handlers with radare2's ESIL emulation:

```
# From int.r2 - ESIL interrupt configuration
e asm.arch=x86
e asm.bits=32
"e cmd.esil.intr=#!pipe python int.py"
aei    # Initialize ESIL
10aes  # Execute 10 ESIL steps
```

Sources: [python/examples/syscall/int.py:5-17](), [python/examples/syscall/int.r2:1-10]()

## Tutorial Development Framework

The tutorial system provides a framework for creating interactive learning experiences:

### Build System Integration

```javascript
// Build process from make.js
const YAML = require('yamljs');
console.log('var tutorial = ' + JSON.stringify(YAML.parseFile('tuto01.yaml'), null, '  ') + ';');
```

The build system:
1. **Content Compilation**: Converts YAML to JavaScript objects
2. **Dependency Management**: Handles external libraries via npm
3. **Asset Processing**: Manages compression and loading of r2core.js

### Extensibility Framework

Tutorial developers can extend the system by:
- **Adding Validation Types**: Extending `checkLevel()` function
- **Custom Content**: Creating new YAML tutorial configurations  
- **Enhanced Interactions**: Adding new command processing logic
- **Visual Enhancements**: Modifying the HTML/CSS interface

Sources: [r2core-js/tuto/make.js:1-3](), [r2core-js/tuto/package.json:6-8](), [r2core-js/tuto/Makefile:1-6]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/.gitignore](python/.gitignore)
- [python/requirements-test.txt](python/requirements-test.txt)
- [python/test/.DS_Store](python/test/.DS_Store)
- [python/test/ls](python/test/ls)
- [python/test/test_integration.py](python/test/test_integration.py)
- [python/test/test_unit.py](python/test/test_unit.py)

</details>



This document covers the testing infrastructure, test categories, and quality assurance practices for the r2pipe multi-language binding repository. It focuses primarily on the most mature testing implementation in the Python binding, while also addressing cross-language testing considerations and continuous integration setup.

For information about the build system configuration, see [Build System and Development](#4).

## Testing Infrastructure Overview

The r2pipe repository implements a multi-tiered testing approach with the Python implementation serving as the reference for testing patterns. The testing infrastructure validates both individual language bindings and cross-platform compatibility of the r2pipe communication protocols.

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        CI[".github/workflows/ci.yml"]
        
        subgraph "Python Tests (Reference)"
            INTEG["test_integration.py<br/>TestR2PipeIntegration"]
            UNIT["test_unit.py<br/>TestR2PipeUnit"]
            REQ["requirements-test.txt<br/>pytest, coverage"]
        end
        
        subgraph "Test Data & Fixtures"
            TESTBIN["test/ls<br/>Mach-O Test Binary"]
            TESTDIR["test/ Directory<br/>Test Resources"]
        end
        
        subgraph "Language-Specific Tests"
            PYTHON_TESTS["Python unittest"]
            OTHER_TESTS["Other Language Tests<br/>(Implementation Specific)"]
        end
        
        subgraph "Communication Backend Testing"
            PROCESS["Process Spawn Tests<br/>r2pipe.open(file)"]
            HTTP["HTTP Backend Tests<br/>http://host:port"]
            CCALL["Native Call Tests<br/>ccall:// scheme"]
            ENV["Environment Tests<br/>R2PIPE_IN/OUT"]
        end
    end
    
    CI --> PYTHON_TESTS
    CI --> OTHER_TESTS
    PYTHON_TESTS --> INTEG
    PYTHON_TESTS --> UNIT
    INTEG --> PROCESS
    INTEG --> HTTP
    INTEG --> CCALL
    UNIT --> ENV
    TESTBIN --> INTEG
    TESTDIR --> INTEG
    REQ --> PYTHON_TESTS
```

**Sources:** [python/test/test_integration.py:1-97](), [python/test/test_unit.py:1-33](), [python/requirements-test.txt:1-3]()

## Test Categories and Implementation

The testing framework is organized into several distinct categories, each validating different aspects of the r2pipe functionality:

### Integration Tests

Integration tests validate end-to-end functionality across different communication backends and usage patterns. The `TestR2PipeIntegration` class provides comprehensive coverage of real-world usage scenarios.

```mermaid
graph LR
    subgraph "TestR2PipeIntegration Methods"
        SETUP["setUp()<br/>Initialize test instances"]
        TEARDOWN["tearDown()<br/>Cleanup resources"]
        
        subgraph "Connection Tests"
            OPEN_SUCCESS["test_open_successfully<br/>Basic file opening"]
            OPEN_FAIL_FILE["test_open_unsuccessfully_file<br/>Invalid file handling"]
            OPEN_FAIL_URL["test_open_unsuccessfully_url<br/>Invalid URL handling"]
            OPEN_PARAMS["test_open_successfully_with_params<br/>Parameter passing"]
        end
        
        subgraph "Command Execution Tests"
            CMD_SUCCESS["test_r2cmd_successfully<br/>Basic command execution"]
            CMD_JSON["test_r2cmd_json_successfully<br/>JSON command parsing"]
            CMD_HELLO["test_r2cmd_hello_* variants<br/>String formatting tests"]
            CMD_NULLBYTE["test_r2cmd_no_nullbyte_bug<br/>Binary data handling"]
        end
        
        subgraph "Backend Tests"
            CCALL_TEST["test_r2ccal_successfully<br/>Native call backend"]
        end
    end
    
    SETUP --> OPEN_SUCCESS
    SETUP --> OPEN_FAIL_FILE
    SETUP --> OPEN_FAIL_URL
    SETUP --> OPEN_PARAMS
    OPEN_SUCCESS --> CMD_SUCCESS
    CMD_SUCCESS --> CMD_JSON
    CMD_JSON --> CCALL_TEST
    CCALL_TEST --> TEARDOWN
```

**Key Test Methods:**
- `test_open_successfully()` - Validates basic file opening with `r2pipe.open('/bin/ls')`
- `test_r2cmd_json_successfully()` - Tests JSON command execution with `cmdj("pij 1")`
- `test_r2ccal_successfully()` - Validates native call backend using `ccall://` scheme
- `test_r2cmd_no_nullbyte_bug()` - Ensures binary data integrity with `prx @r:SP`

**Sources:** [python/test/test_integration.py:7-97]()

### Unit Tests

Unit tests focus on individual components and internal functionality validation through the `TestR2PipeUnit` class:

| Test Method | Purpose | Key Validation |
|-------------|---------|----------------|
| `test_version()` | Version consistency | `r2pipe.version() == r2pipe.VERSION` |
| `test_native_r2lib()` | Native library loading | Platform-specific DLL/CDLL instantiation |
| `test_race_io()` | Concurrency testing | External shell script execution |
| `test_native_rcore()` | Core functionality | `RCore().cmd_str()` execution |

**Sources:** [python/test/test_unit.py:9-33]()

## Communication Backend Testing

The test suite validates all supported r2pipe communication backends through systematic testing:

```mermaid
graph TD
    subgraph "Backend Test Matrix"
        subgraph "Process Communication"
            SPAWN_TEST["File Opening Test<br/>r2pipe.open('test/ls')"]
            SPAWN_PARAMS["Parameter Test<br/>r2pipe.open(file, ['-nn'])"]
            ENV_TEST["Environment Test<br/>R2PIPE_IN/OUT variables"]
        end
        
        subgraph "Network Communication"
            HTTP_TEST["HTTP Backend Test<br/>http://host:port scheme"]
            URL_FAIL["Invalid URL Test<br/>404://notfound handling"]
        end
        
        subgraph "Native Communication"
            CCALL_TEST["Native Call Test<br/>ccall:///path/to/binary"]
            RCORE_TEST["RCore Direct Test<br/>RCore().cmd_str()"]
            LIB_LOAD["Library Loading Test<br/>r2lib() function"]
        end
    end
    
    SPAWN_TEST --> SPAWN_PARAMS
    SPAWN_PARAMS --> ENV_TEST
    HTTP_TEST --> URL_FAIL
    CCALL_TEST --> RCORE_TEST
    RCORE_TEST --> LIB_LOAD
```

**Backend Validation Methods:**
- **Process Spawn:** `setUp()` creates `r2pipe.open(os.path.join(self.curdir, "ls"), ["-2"])`
- **Native Calls:** `test_r2ccal_successfully()` uses `ccall://` scheme with test binary
- **HTTP Communication:** Error handling tests for invalid URLs like `"404://notfound"`
- **Environment Variables:** Tests for `R2PIPE_IN/OUT` pipe communication

**Sources:** [python/test/test_integration.py:14-15](), [python/test/test_integration.py:49-53](), [python/test/test_integration.py:29-31]()

## Test Data and Fixtures

The test suite relies on carefully prepared test data to ensure consistent and reliable testing across different platforms:

### Test Binary Analysis

The primary test fixture is a Mach-O executable located at `python/test/ls` which serves multiple validation purposes:

```mermaid
graph LR
    subgraph "Test Binary: python/test/ls"
        BINARY["Mach-O Executable<br/>test/ls"]
        
        subgraph "Expected Outputs"
            ENTRY["Entry Point Analysis<br/>'push rbp' instruction"]
            HEX["Hexadecimal Output<br/>'0xfeedfacf' magic"]
            JSON_OUT["JSON Structure<br/>pij command output"]
        end
        
        subgraph "Test Validations"
            BASIC_CMD["Basic Command<br/>pi 1 → 'push rbp'"]
            JSON_CMD["JSON Command<br/>pij 1 → dict with 'opcode'"]
            HEX_CMD["Hex Command<br/>pxW 4~:0[1] → '0xfeedfacf'"]
        end
    end
    
    BINARY --> ENTRY
    BINARY --> HEX
    BINARY --> JSON_OUT
    ENTRY --> BASIC_CMD
    HEX --> HEX_CMD
    JSON_OUT --> JSON_CMD
```

**Test Expectations:**
- `pi 1` command returns `"push rbp"` for entry point disassembly
- `pxW 4~:0[1]` returns `"0xfeedfacf"` for Mach-O magic number
- `pij 1` returns JSON array with `{'opcode': 'push rbp'}` structure

**Sources:** [python/test/test_integration.py:34-36](), [python/test/test_integration.py:40-41](), [python/test/test_integration.py:44-47]()

## Test Dependencies and Configuration

The testing infrastructure requires specific dependencies and configuration managed through dedicated files:

### Test Requirements

```
pytest
coverage
```

The `requirements-test.txt` specifies minimal testing dependencies focusing on the `pytest` framework and `coverage` analysis tools.

### Test Environment Setup

```mermaid
graph TD
    subgraph "Test Environment"
        SETUP_CLASS["setUpClass()<br/>Initialize test directory"]
        SETUP_METHOD["setUp()<br/>Create r2pipe instances"]
        TEARDOWN["tearDown()<br/>Cleanup resources"]
        
        subgraph "Test Instances"
            R2_LS["self.r2_ls<br/>File-based instance"]
            R2_DASH["self.r2<br/>Stdin instance"]
        end
        
        subgraph "Resource Management"
            QUIT_LS["self.r2_ls.quit()"]
            QUIT_DASH["self.r2.quit()"]
        end
    end
    
    SETUP_CLASS --> SETUP_METHOD
    SETUP_METHOD --> R2_LS
    SETUP_METHOD --> R2_DASH
    TEARDOWN --> QUIT_LS
    TEARDOWN --> QUIT_DASH
```

**Key Configuration:**
- `setUpClass()` establishes `cls.curdir = os.path.dirname(os.path.realpath(__file__))`
- `setUp()` creates two instances: file-based (`test/ls`) and stdin-based (`"-"`)
- `tearDown()` ensures proper cleanup with `quit()` calls

**Sources:** [python/test/test_integration.py:10-19](), [python/requirements-test.txt:1-3]()

## Quality Assurance Practices

The testing framework implements several quality assurance practices to ensure reliability and maintainability:

### Error Handling Validation

```mermaid
graph LR
    subgraph "Error Handling Tests"
        FILE_ERROR["test_open_unsuccessfully_file<br/>with self.assertRaises(Exception)"]
        URL_ERROR["test_open_unsuccessfully_url<br/>with self.assertRaises(Exception)"]
        
        subgraph "Error Scenarios"
            BAD_FILE["r2pipe.open('/bin/unexistent')"]
            BAD_URL["r2pipe.open('404://notfound')"]
        end
        
        subgraph "Exception Validation"
            ASSERT_RAISES["assertRaises(Exception)<br/>Context Manager"]
        end
    end
    
    FILE_ERROR --> BAD_FILE
    URL_ERROR --> BAD_URL
    BAD_FILE --> ASSERT_RAISES
    BAD_URL --> ASSERT_RAISES
```

### Data Integrity Testing

The test suite includes specific checks for data integrity issues:

- **Null Byte Handling:** `test_r2cmd_no_nullbyte_bug()` validates binary data processing
- **String Formatting:** Multiple `test_r2cmd_hello_*` variants test command parsing edge cases
- **JSON Structure:** `test_r2cmd_json_successfully()` validates response structure integrity

### Platform-Specific Testing

The unit tests include platform-aware validation:

```python
if sys.platform.startswith("win"):
    self.assertIsInstance(lib, ctypes.WinDLL)
else:
    self.assertIsInstance(lib, ctypes.CDLL)
```

**Sources:** [python/test/test_integration.py:25-31](), [python/test/test_integration.py:91-96](), [python/test/test_unit.py:18-23]()