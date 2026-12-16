<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/re-list · page 5 Dynamic Analysis, Emulation and Instrumentation · fetched 2026-11-16 -->

# Dynamic Analysis, Emulation and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of runtime-oriented reverse engineering and binary analysis tools cataloged in `re-list`. Unlike static analysis frameworks or lifters that operate purely on disk representations, dynamic analysis, emulation, and instrumentation tools execute or simulate binary code at runtime to observe behaviors, trace memory accesses, inspect registers, and monitor system interactions. 

As a parent page, this section introduces the core categories of runtime analysis and delegates deep technical specifics to its child pages:
- For Dynamic Binary Instrumentation (DBI) engines, see [Dynamic Binary Instrumentation](#5.1).
- For Whole-System Emulation and Virtual Machine Introspection (VMI) frameworks, see [Whole-System Emulation and Introspection](#5.2).

```mermaid
graph TD
    Root["Dynamic Analysis & Emulation"] --> DBI["Dynamic Binary Instrumentation (#5.1)"]
    Root --> WSE["Whole-System Emulation & VMI (#5.2)"]
    
    DBI --> Cannoli["Cannoli (README.md)"]
    DBI --> DynamoRIO["DynamoRIO (README.md)"]
    
    WSE --> Avatar2["Avatar² (README.md)"]
    WSE --> BitBlaze["BitBlaze (README.md)"]
    WSE --> Cemu["Cemu (README.md)"]
    WSE --> DECAF["DECAF (README.md)"]
    WSE --> IceBox["IceBox (README.md)"]
    WSE --> libvmi["libvmi (README.md)"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [README.md:1-62]()

---

## 5.1 Dynamic Binary Instrumentation

Dynamic Binary Instrumentation (DBI) allows engineers to inject custom analysis code into a running binary application without modifying its on-disk binary image. DBI frameworks dynamically manipulate code blocks in memory just-in-time (JIT), enabling comprehensive instruction tracing, memory profiling, taint tracking, and security monitoring. 

The catalog includes tools that support user-space code manipulation, high-performance tracing, and runtime translation:
- **DynamoRIO**: A runtime code manipulation system supporting code transformations and profiling during execution [README.md:35-35]().
- **Cannoli**: A high-performance tracing engine for `qemu-user` that records program counters and memory operations by exposing locations to inject code directly into the JIT [README.md:23-24]().
- Additional industry-standard frameworks such as Pin, QBDI, and Valgrind are covered extensively in the child page.

For comprehensive architectural details, comparison of JIT mechanisms, and instrumentation APIs, see [Dynamic Binary Instrumentation](#5.1).

```mermaid
graph TD
    App["Target Application"] --> JIT["JIT Code Cache / DBI Engine"]
    JIT --> DynamoRIO["DynamoRIO Runtime System"]
    JIT --> Cannoli["Cannoli QEMU-User Tracing"]
    Cannoli --> Trace["Memory & PC Trace Stream"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [README.md:23-24](), [README.md:35-35]()

---

## 5.2 Whole-System Emulation and Introspection

Whole-system emulation and Virtual Machine Introspection (VMI) abstract complete hardware environments, operating systems, and firmware stacks. By executing binaries within virtualized or emulated hardware (such as QEMU-based platforms), analysts can intercept hardware events, inspect guest physical memory, and monitor kernel or user-space processes stealthily from an external context.

The catalog encompasses several platforms dedicated to system-level emulation, target orchestration, and introspection:
- **Avatar²**: A target orchestration framework focused on the dynamic analysis of embedded device firmware [README.md:11-11]().
- **BitBlaze**: A binary analysis platform featuring a fusion of static analysis, dynamic symbolic execution, whole-system emulation, and binary instrumentation [README.md:21-21]().
- **Cemu**: A lightweight multi-architecture assembly playground and cheap emulator [README.md:25-25]().
- **DECAF**: A binary analysis platform built on top of QEMU designed for dynamic executable code analysis [README.md:31-31]().
- **IceBox**: A virtual machine introspection solution enabling stealthy tracing and debugging of kernel and user processes [README.md:53-53]().
- **libvmi**: A C library with Python bindings for monitoring low-level details of running virtual machines by viewing memory, trapping hardware events, and accessing vCPU registers [README.md:61-61]().

For deeper exploration of hypervisor-based introspection, memory layout analysis, and firmware debugging pipelines, see [Whole-System Emulation and Introspection](#5.2).

| Tool Name | Core Role / Focus Area | Code Reference |
| :--- | :--- | :--- |
| **Avatar²** | Target orchestration for embedded firmware analysis | [README.md:11-11]() |
| **BitBlaze** | Combined static analysis, DSE, and whole-system emulation | [README.md:21-21]() |
| **Cemu** | Lightweight multi-architecture assembly playground | [README.md:25-25]() |
| **DECAF** | QEMU-based dynamic executable code analysis framework | [README.md:31-31]() |
| **IceBox** | Stealthy virtual machine introspection and tracing | [README.md:53-53]() |
| **libvmi** | Low-level VM memory monitoring and vCPU access library | [README.md:61-61]() |

Sources: [README.md:11-11](), [README.md:21-21](), [README.md:25-25](), [README.md:31-31](), [README.md:53-53](), [README.md:61-61]()

---

