<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-r2pipe · page 1 Overview · fetched 2026-11-16 -->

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

