<!-- source: DeepWiki mcp.deepwiki.com · repo unicorn-engine/unicorn · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS.TXT](CREDITS.TXT)
- [ChangeLog](ChangeLog)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [bindings/README](bindings/README)
- [docs/README.md](docs/README.md)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/target/i386/fpu_helper.c](qemu/target/i386/fpu_helper.c)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



Unicorn Engine is a lightweight, multi-platform, multi-architecture CPU emulator framework based on QEMU. It provides a clean and intuitive programming interface that allows users to emulate machine code from different CPU architectures. This page provides a high-level overview of Unicorn Engine, its key components, and how they interact with each other.

For installation and setup, see [Getting Started](#1.1). For a deeper dive into the system architecture, see [Architecture Overview](#1.2).

## What is Unicorn Engine?

Unicorn Engine is a powerful CPU emulator framework that enables developers to emulate code execution for various processor architectures. Built on a modified version of QEMU, Unicorn focuses on providing a simplified API while maintaining the powerful emulation capabilities of the underlying technology.

Key features of Unicorn Engine include:

- **Multi-architecture support**: ARM, ARM64 (ARMv8), M68K, MIPS, PowerPC, RISCV, SPARC, S390X, TriCore, and x86 (16, 32, 64-bit) [include/unicorn/unicorn.h:98-110]()
- **Clean, simple API**: Architecture-neutral API designed for ease of use [include/unicorn/unicorn.h:206-350]()
- **Multiple language bindings**: Support for Python, Rust, Go, Java, .NET, Ruby, and many other languages [README.md:18-20]()
- **Cross-platform**: Native support for Windows, macOS, Linux, Android, and more [README.md:21]()
- **High performance**: Leverages Just-In-Time (JIT) compilation via QEMU's TCG [README.md:22]()
- **Fine-grained instrumentation**: Hooks for code execution, memory access, and CPU interrupts [include/unicorn/unicorn.h:234-266]()
- **Thread-safety**: Designed to be safe for multi-threaded applications [README.md:24]()

Sources: [README.md:12-25](), [include/unicorn/unicorn.h:98-110](), [CREDITS.TXT:4-11]()

## Core Architecture

Unicorn's architecture consists of several key components that work together to provide CPU emulation capabilities.

### Core Components Overview

```mermaid
flowchart TB
    subgraph "Core Components"
        UCCore["uc_struct\n(uc_priv.h)"]
        UCPriv["uc.c\n(Core Logic)"]
        QEMU["QEMU TCG\n(Translation Engine)"]
        MemoryMgmt["Memory Management\n(qemu/include/exec/memory.h)"]
        Hooks["Hook System\n(struct hook)"]
    end
    
    subgraph "Architecture Support"
        ArchSupport["Architecture-specific\nImplementations"]
        X86["i386/x86_64"]
        ARM["ARM/ARM64"]
        MIPS["MIPS"]
        RISCV["RISC-V"]
        Others["S390X/PPC/SPARC"]
    end
    
    subgraph "Public API"
        API["Unicorn API\n(uc_open, uc_emu_start)"]
    end
    
    UCCore --> UCPriv
    UCPriv --> QEMU
    UCPriv --> MemoryMgmt
    UCPriv --> Hooks
    
    UCPriv --> ArchSupport
    ArchSupport --> X86
    ArchSupport --> ARM
    ArchSupport --> MIPS
    ArchSupport --> RISCV
    ArchSupport --> Others
    
    API --> UCPriv
```

Sources: [uc_priv.h:160-230](), [uc.c:19-32](), [README.md:14-25]()

The core architecture of Unicorn consists of:

1. **Unicorn Core (`uc_struct`)**: The central engine handle that maintains the state of the emulation instance [include/unicorn/unicorn.h:25]().
2. **QEMU Components**: Modified components from QEMU for CPU emulation, memory management, and the **Tiny Code Generator (TCG)** [qemu/unicorn_common.h:5-11]().
3. **Architecture Support**: Implementations for specific CPU families like x86, ARM, and MIPS [uc.c:19-28]().
4. **Hook System**: A flexible mechanism to monitor and intercept events using `struct hook` [uc_priv.h:160-173]().
5. **Public API**: The exported C functions defined in `unicorn.h` [include/unicorn/unicorn.h:46-60]().

## Emulation Process

The emulation process in Unicorn involves several steps, from initialization to execution of code.

```mermaid
sequenceDiagram
    participant User as "Application"
    participant API as "Unicorn API (uc.c)"
    participant Core as "uc_struct"
    participant QEMU as "QEMU TCG Engine"
    
    User->>API: uc_open(arch, mode, &uc)
    API->>Core: Allocate and uc_init_engine
    Core->>QEMU: cpu_exec_init_all()
    
    User->>API: uc_mem_map(addr, size, perm)
    API->>Core: memory_map()
    
    User->>API: uc_reg_write(reg_id, &value)
    API->>Core: reg_write()
    
    User->>API: uc_emu_start(begin, until, timeout, count)
    activate API
    API->>Core: uc->vm_start()
    Core->>QEMU: tcg_qemu_tb_exec()
    
    loop Until completion or interrupt
        QEMU->>QEMU: Translate (TB) and Execute
        
        alt Hook Triggered
            QEMU->>API: helper_uc_trace_code
            API->>User: Invoke user callback
        end
    end
    
    QEMU-->>API: Return status
    API-->>User: Return uc_err
    deactivate API
    
    User->>API: uc_close(uc)
    API->>Core: release_common()
    Core->>QEMU: free_code_gen_buffer()
```

Sources: [uc.c:247-260](), [qemu/unicorn_common.h:188-215](), [tests/unit/test_x86.c:37-81]()

### Code Translation Process

One of the key aspects of Unicorn's performance is its code translation system, which converts guest code into host code.

```mermaid
flowchart LR
    Guest["Guest Instructions"] --> Disas["Disassembler/Translator\n(gen_intermediate_code)"]
    Disas --> TCG_Ops["TCG Ops\n(Intermediate Rep)"]
    TCG_Ops --> Opt["TCG Optimizer"]
    Opt --> Backend["TCG Backend\n(tcg_out_op)"]
    Backend --> Host["Host Machine Code"]
    Host --> Execution["tcg_qemu_tb_exec"]
```

Sources: [qemu/unicorn_common.h:5-14](), [ChangeLog:8-12]()

## Public API

Unicorn provides a clean and intuitive API for controlling the emulation process.

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Initialization** | `uc_open`, `uc_close` | Create and destroy Unicorn instances [uc.c:247](), [qemu/unicorn_common.h:98]() |
| **Memory Management** | `uc_mem_map`, `uc_mem_write`, `uc_mem_read`, `uc_mem_protect` | Manage memory regions [tests/unit/test_mem.c:3-60]() |
| **Register Access** | `uc_reg_read`, `uc_reg_write` | Access CPU registers [tests/unit/test_x86.c:49-67]() |
| **Emulation Control** | `uc_emu_start`, `uc_emu_stop` | Control the execution flow [tests/unit/test_x86.c:62]() |
| **Hooks** | `uc_hook_add`, `uc_hook_del` | Register callbacks for events [uc.c:76-112]() |
| **Context Management** | `uc_context_save`, `uc_context_restore` | Manage CPU state snapshots [CREDITS.TXT:69-80]() |
| **Advanced Control** | `uc_ctl` | Fine-grained engine configuration [tests/unit/test_ctl.c:77-90]() |

Sources: [include/unicorn/unicorn.h:164-196](), [uc.c:115-195](), [samples/sample_ctl.c:26-74]()

## Language Bindings

Unicorn provides bindings for multiple programming languages, allowing developers to use the engine from their preferred environment.

```mermaid
flowchart TD
    UnicornC["libunicorn.so/dylib/dll\n(C API)"]
    
    UnicornC -->|ctypes/CFFI| PyUnicorn["Python Binding\n(bindings/python)"]
    UnicornC -->|FFI| RustUnicorn["Rust Binding\n(unicorn-engine-sys)"]
    UnicornC -->|CGo| GoUnicorn["Go Binding\n(bindings/go)"]
    UnicornC -->|JNI| JavaUnicorn["Java Binding\n(bindings/java)"]
    UnicornC -->|P/Invoke| DotNetUnicorn[".NET Binding\n(bindings/dotnet)"]
    
    Generator["const_generator.py"] --> PyUnicorn
    Generator --> GoUnicorn
    Generator --> JavaUnicorn
```

Sources: [bindings/README:1-13](), [ChangeLog:10-12](), [README.md:18-20]()

The language bindings make Unicorn accessible while maintaining consistent behavior across all platforms. Official and community bindings include Python, Rust, Go, Java, .NET, Ruby, Haskell, Pascal/Delphi, and more.

Sources: [bindings/README:1-39]()

## Use Cases

Unicorn Engine is widely adopted in the security and engineering communities for:

1. **Binary Analysis**: Static and dynamic analysis of opaque binaries.
2. **Malware Research**: Safely emulating malicious shellcode or packers.
3. **Fuzzing**: Integration with tools like AFL (UnicornAFL) for targeted fuzzing.
4. **Reverse Engineering**: Scripting complex CPU state transitions during analysis.
5. **Security Research**: Developing and testing exploits for different architectures.

Sources: [README.md:12-25](), [ChangeLog:16-18]()

---

