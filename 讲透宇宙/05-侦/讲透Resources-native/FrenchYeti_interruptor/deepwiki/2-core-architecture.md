<!-- source: DeepWiki mcp.deepwiki.com · repo FrenchYeti/interruptor · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/AbstractInterruptorFactory.ts](src/common/AbstractInterruptorFactory.ts)
- [src/common/DebugUtils.ts](src/common/DebugUtils.ts)
- [src/common/InterruptorAgent.ts](src/common/InterruptorAgent.ts)
- [src/common/InterruptorException.ts](src/common/InterruptorException.ts)
- [src/common/TypeDef.ts](src/common/TypeDef.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of the `interruptor` core tracing engine architecture. The tracing engine is structured in hierarchical layers: factory classes instantiate tracing agents, agents configure and hook Frida's `Stalker` engine, and declarative syscall tables combined with kernel flags drive argument decoding and formatting. 

For deep technical details, refer to the child pages linked throughout this document.

---

## High-Level Architecture Layering

The interruptor architecture bridges high-level tracing configuration with low-level binary instrumentation using Frida primitives. 

```mermaid
graph TD
    subcode["Code Entity Space"]
        Factory["AbstractInterruptorFactory\nsrc/common/AbstractInterruptorFactory.ts"]
        Agent["InterruptorAgent\nsrc/common/InterruptorAgent.ts"]
        Coverage["CoverageAgent\nsrc/utilities/Coverage.ts"]
        Utils["DebugUtils & Exceptions\nsrc/common/DebugUtils.ts"]
        TypeDef["TypeDef & TypedData\nsrc/common/TypeDef.ts"]
    end

    Factory -->|creates| Agent
    Agent -->|manages| Coverage
    Agent -->|uses| Utils
    Agent -->|uses| TypeDef

    subtext["System Role"]
        FactoryDesc["Architecture Factories"] --> AgentDesc["Tracing Agents & Stalker Hooks"]
        AgentDesc --> FormatDesc["Syscall Tables & Kernel Flags"]
    end

    Sources: [src/common/AbstractInterruptorFactory.ts:1-85](), [src/common/InterruptorAgent.ts:1-285](), [src/common/DebugUtils.ts:1-63]()
```

---

## 2.1. InterruptorAgent Lifecycle

The `InterruptorAgent` class (`[src/common/InterruptorAgent.ts:167-791]()`) manages the core lifecycle of a tracing session. It parses configuration options (`[src/common/InterruptorAgent.ts:275-285]()`), establishes scope filters for modules and syscalls, initializes thread tracking, and coordinates with Frida's `Stalker` engine to intercept execution flows.

Debug utilities in `[src/common/DebugUtils.ts:1-63]()` provide inspection mechanisms for module scopes, syscall policies (`F` enum), and thread backtraces (`[src/common/DebugUtils.ts:54-63]()`).

For detailed configuration parsing, Stalker transformations, thread tracking, and scope filtering policies, see [InterruptorAgent Lifecycle](#2.1).

*Sources: [src/common/InterruptorAgent.ts:1-285](), [src/common/DebugUtils.ts:1-63]()*

---

## 2.2. Factories and Thread Following

Architecture-specific factories inherit from `AbstractInterruptorFactory` (`[src/common/AbstractInterruptorFactory.ts:12-85]()`). They are responsible for instantiating architecture-specific agent tracers (`[src/common/AbstractInterruptorFactory.ts:67-67]()`), defining type structures (`[src/common/AbstractInterruptorFactory.ts:75-84]()`), and assigning distinct terminal colors to threads (`[src/common/AbstractInterruptorFactory.ts:57-65]()`).

For details on configuration cloning, `pthread_create` hooking, agent registries, and multi-thread tracking, see [Factories and Thread Following](#2.2).

*Sources: [src/common/AbstractInterruptorFactory.ts:1-85]()*

---

## 2.3. Type System and Shared Utilities

Data structures and type definitions are shared across agents to decode complex memory layouts and argument types. The type system utilizes `TypeDef` (`[src/common/TypeDef.ts:7-20]`) and `TypedData` to represent structured buffers. Error handling and domain-specific exceptions are centralized in `[src/common/InterruptorException.ts:1-67]()` via `MonitoredError` and `InterruptorGenericException`.

For details on calling conventions, `RichCpuContext`, syscall signatures, and utility helpers, see [Type System and Shared Utilities](#2.3).

*Sources: [src/common/TypeDef.ts:1-20](), [src/common/InterruptorException.ts:1-67]()*

---

## 2.4. Coverage Generation (drcov)

Code coverage is handled via the `CoverageAgent` module (`[src/utilities/Coverage.ts:1-1]`), which integrates directly into `InterruptorAgent`. It captures basic-block execution using Frida Stalker compile events, maps modules, and generates DynamoRIO-compatible `drcov` coverage reports based on configured stop thresholds.

For details on basic-block capture and output formatting, see [Coverage Generation (drcov)](#2.4).

*Sources: [src/common/InterruptorAgent.ts:1-1]()*, `[src/utilities/Coverage.ts]()`

---

## Tracing Execution Flow

```mermaid
graph TD
    UserScript["User Script / Entrypoint\nindex.ts"] -->|calls| Factory["AbstractInterruptorFactory.newAgentTracer\nsrc/common/AbstractInterruptorFactory.ts"]
    Factory -->|instantiates| Agent["InterruptorAgent\nsrc/common/InterruptorAgent.ts"]
    Agent -->|parses options & scope| Scope["Scope Validation\nsrc/common/DebugUtils.ts"]
    Agent -->|hooks Stalker| Stalker["Frida Stalker Engine"]
    Stalker -->|intercepts syscalls| Formatter["Syscall Tables & Kernel APIs"]
    Stalker -->|captures basic blocks| Coverage["CoverageAgent\nsrc/utilities/Coverage.ts"]

    Sources: [src/common/AbstractInterruptorFactory.ts:1-85](), [src/common/InterruptorAgent.ts:1-285](), [src/common/DebugUtils.ts:1-63]()
```

---

