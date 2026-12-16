# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CREDITS.TXT](CREDITS.TXT)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [bindings/README](bindings/README)
- [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj](bindings/dotnet/UnicornEngine/UnicornEngine.fsproj)
- [bindings/dotnet/UnicornSamples/UnicornSamples.csproj](bindings/dotnet/UnicornSamples/UnicornSamples.csproj)
- [bindings/java/pom.xml](bindings/java/pom.xml)
- [bindings/ruby/Makefile](bindings/ruby/Makefile)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb)
- [build.zig.zon](build.zig.zon)
- [docs/COMPILE.md](docs/COMPILE.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/README.md](docs/README.md)
- [qemu/include/qemu/log.h](qemu/include/qemu/log.h)
- [qemu/target/i386/fpu_helper.c](qemu/target/i386/fpu_helper.c)

</details>



This page provides an introduction to Unicorn Engine, a lightweight multi-architecture CPU emulator framework based on QEMU. Here you'll learn how to install Unicorn, understand its basic concepts, and run your first emulation examples. For information about the architecture of Unicorn, see [Architecture Overview](#1.2).

## Installation

Unicorn Engine can be installed using various methods depending on your operating system and programming language of choice.

### Using Package Managers

For Python users (the most common approach):

```bash
pip install unicorn
```

For other platforms:
- **macOS**: `brew install unicorn`
- **Debian/Ubuntu**: `apt-get install unicorn`

### Building from Source

Unicorn 2 uses `cmake` as its primary build system [CMakeLists.txt:1-4]().

**Native build on Linux/macOS:**
```bash
mkdir build; cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make
sudo make install
```
Sources: [docs/COMPILE.md:27-31]()

**Native build on Windows (MSVC):**
Requires Visual Studio >= 16.8 [docs/COMPILE.md:37]().
```bash
mkdir build; cd build
cmake .. -G "NMake Makefiles" -DCMAKE_BUILD_TYPE=Release
nmake
```
Sources: [docs/COMPILE.md:41-44]()

For more detailed installation instructions, including Android NDK and Cross-compilation, refer to [Building from Source](#5.1).

Sources: [docs/README.md:3-6](), [README.md:37](), [docs/COMPILE.md:1-147]()

## Emulation Workflow

The standard workflow for using Unicorn Engine follows these steps:

```mermaid
flowchart TD
    A["Initialize emulator\nuc_open()"] --> B["Map memory\nuc_mem_map()"]
    B --> C["Write code to memory\nuc_mem_write()"]
    C --> D["Set registers\nuc_reg_write()"]
    D --> E["Set hooks (optional)\nuc_hook_add()"]
    E --> F["Start emulation\nuc_emu_start()"]
    F --> G["Read results\nuc_reg_read()"]
    G --> H["Clean up\nuc_close()"]
```

Sources: [samples/sample_x86.c:284-350](), [samples/sample_arm64.c:92-144]()

## Basic API Overview

The Unicorn API consists of the following key components:

```mermaid
classDiagram
    class uc_engine {
        <<opaque pointer>>
        "Defined in include/unicorn/unicorn.h"
    }
    
    class Unicorn_API {
        +Initialization: uc_open(), uc_close()
        +Memory: uc_mem_map(), uc_mem_write(), uc_mem_read()
        +Registers: uc_reg_write(), uc_reg_read()
        +Emulation: uc_emu_start(), uc_emu_stop()
        +Hooks: uc_hook_add(), uc_hook_del()
        +Context: uc_context_alloc(), uc_context_save(), uc_context_restore(), uc_context_free()
    }
    
    Unicorn_API --> uc_engine : "operates on"
```

Sources: [samples/sample_x86.c:248-350](), [samples/sample_arm.c:42-96](), [CREDITS.TXT:80]()

### Key Data Types

| Data Type | Description |
|-----------|-------------|
| `uc_engine*` | Opaque pointer to the Unicorn emulator instance |
| `uc_hook` | Handle for a registered hook |
| `uc_err` | Error code returned by Unicorn API functions |
| `uc_arch` | CPU architecture enum (e.g., `UC_ARCH_X86`, `UC_ARCH_ARM`) |
| `uc_mode` | CPU mode enum (e.g., `UC_MODE_32`, `UC_MODE_64`) |

Sources: [samples/sample_x86.c:285-286](), [samples/sample_arm64.c:94-95]()

## Basic Usage Example

The following example demonstrates how to emulate a simple x86 code snippet.

### Step 1: Initialize the Emulator

```c
uc_engine *uc;
uc_err err;

// Initialize emulator in X86-32bit mode
err = uc_open(UC_ARCH_X86, UC_MODE_32, &uc);
if (err) {
    printf("Failed on uc_open() with error returned: %u\n", err);
    return;
}
```

### Step 2: Map Memory

```c
// Map 2MB memory for this emulation
uc_mem_map(uc, ADDRESS, 2 * 1024 * 1024, UC_PROT_ALL);
```

### Step 3: Write Code to Memory

```c
// Code to be emulated (INC ecx; DEC edx)
unsigned char X86_CODE32[] = "\x41\x4a";

// Write machine code to be emulated to memory
uc_mem_write(uc, ADDRESS, X86_CODE32, sizeof(X86_CODE32) - 1);
```

### Step 4: Initialize Registers

```c
int r_ecx = 0x1234; // Initial ECX value
int r_edx = 0x7890; // Initial EDX value

// Initialize registers
uc_reg_write(uc, UC_X86_REG_ECX, &r_ecx);
uc_reg_write(uc, UC_X86_REG_EDX, &r_edx);
```

### Step 5: Start Emulation

```c
// Start emulation (from ADDRESS, until the end of the code)
err = uc_emu_start(uc, ADDRESS, ADDRESS + sizeof(X86_CODE32) - 1, 0, 0);
if (err) {
    printf("Failed on uc_emu_start() with error: %u\n", err);
    return;
}
```

### Step 6: Read Results

```c
// Read registers after emulation
uc_reg_read(uc, UC_X86_REG_ECX, &r_ecx);
uc_reg_read(uc, UC_X86_REG_EDX, &r_edx);

printf("ECX = 0x%x\n", r_ecx); // Should be 0x1235
printf("EDX = 0x%x\n", r_edx); // Should be 0x788f
```

### Step 7: Clean Up

```c
// Clean up resources
uc_close(uc);
```

Sources: [samples/sample_x86.c:284-350]()

## Using Hooks

Hooks allow you to monitor and intercept various events during emulation. Note that in Unicorn 2, if you return `true` in a memory error hook (e.g., `UC_HOOK_MEM_READ_UNMAPPED`), you **must** map the invalid memory before returning to continue execution [docs/FAQ.md:76-82]().

### Types of Hooks

| Hook Type | Description |
|-----------|-------------|
| `UC_HOOK_CODE` | Called for every instruction executed |
| `UC_HOOK_BLOCK` | Called when entering a new code block (Lower overhead than `UC_HOOK_CODE`) |
| `UC_HOOK_MEM_READ` | Called when memory is read |
| `UC_HOOK_MEM_WRITE` | Called when memory is written |
| `UC_HOOK_MEM_FETCH` | Called when code is fetched from memory |
| `UC_HOOK_MEM_READ_UNMAPPED` | Called on invalid memory read |
| `UC_HOOK_MEM_WRITE_UNMAPPED` | Called on invalid memory write |
| `UC_HOOK_INTR` | Called on interrupt |

Sources: [samples/sample_x86.c:65-80](), [docs/FAQ.md:8-9]()

## Memory Management

Unicorn 2 handles self-modifying code automatically [docs/FAQ.md:102](). However, if you modify code from *outside* the emulation (via `uc_mem_write`) and want it to take effect immediately, you may need to call `uc_ctl_remove_cache` [docs/FAQ.md:100-104]().

### Memory Functions

| Function | Description |
|----------|-------------|
| `uc_mem_map` | Map a range of memory with specified permissions |
| `uc_mem_map_ptr` | Map memory using an existing buffer |
| `uc_mem_unmap` | Unmap a previously mapped memory region |
| `uc_mem_protect` | Change memory permissions |
| `uc_mem_read` | Read data from memory |
| `uc_mem_write` | Write data to memory |

Sources: [samples/sample_x86.c:306-347](), [docs/FAQ.md:100-104]()

## Multi-Architecture Support

Unicorn supports a wide range of architectures, selectable via `uc_open`.

| Architecture | Constant | Support Level |
|--------------|----------|---------------|
| x86 (16/32/64) | `UC_ARCH_X86` | Full |
| ARM | `UC_ARCH_ARM` | Full (inc. Thumb) |
| ARM64 | `UC_ARCH_ARM64`| Full |
| MIPS | `UC_ARCH_MIPS` | Full |
| RISC-V | `UC_ARCH_RISCV`| Full |
| PowerPC | `UC_ARCH_PPC`  | Full |
| SPARC | `UC_ARCH_SPARC`| Full |
| S390X | `UC_ARCH_S390X`| Full |
| M68K | `UC_ARCH_M68K` | Full |
| TriCore | `UC_ARCH_TRICORE`| Full |

Sources: [README.md:18](), [CMakeLists.txt:89](), [Cargo.toml:84-94]()

## Language Bindings

Unicorn provides a robust set of bindings. The constants for these bindings are often synchronized using `const_generator.py` [bindings/ruby/Makefile:11]().

| Language | Path in Repository |
|----------|-------------------|
| Python | `bindings/python` |
| Rust | `bindings/rust` |
| Go | `bindings/go` |
| .NET (F#/C#) | `bindings/dotnet` |
| Java | `bindings/java` |
| Ruby | `bindings/ruby` |
| Zig | `bindings/zig` |

Sources: [bindings/README:1-13](), [Cargo.toml:2-16](), [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:1-10]()

## Next Steps

1. **Check the FAQ**: Read [docs/FAQ.md]() for common issues like PC synchronization and "Invalid Instruction" errors [docs/FAQ.md:10-67]().
2. **Explore Samples**: See `samples/` for architecture-specific implementation details.
3. **Architecture Overview**: Proceed to [Architecture Overview](#1.2) to understand the TCG and QEMU integration.

Sources: [docs/FAQ.md:1-118](), [README.md:41-43]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS.TXT](CREDITS.TXT)
- [README.md](README.md)
- [bindings/README](bindings/README)
- [docs/README.md](docs/README.md)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/aarch64.h](qemu/aarch64.h)
- [qemu/accel/tcg/translate-all.c](qemu/accel/tcg/translate-all.c)
- [qemu/arm.h](qemu/arm.h)
- [qemu/configure](qemu/configure)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/tcg/tcg-apple-jit.h](qemu/include/tcg/tcg-apple-jit.h)
- [qemu/m68k.h](qemu/m68k.h)
- [qemu/mips.h](qemu/mips.h)
- [qemu/mips64.h](qemu/mips64.h)
- [qemu/mips64el.h](qemu/mips64el.h)
- [qemu/mipsel.h](qemu/mipsel.h)
- [qemu/softmmu/cpus.c](qemu/softmmu/cpus.c)
- [qemu/sparc.h](qemu/sparc.h)
- [qemu/sparc64.h](qemu/sparc64.h)
- [qemu/target/i386/fpu_helper.c](qemu/target/i386/fpu_helper.c)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [qemu/x86_64.h](qemu/x86_64.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This document provides a detailed overview of the internal architecture of Unicorn Engine, explaining how its major components interact to enable CPU emulation across multiple architectures. It covers the core engine design, execution flow, and key subsystems that power Unicorn.

## Core Components and Structure

Unicorn Engine is built on the foundation of QEMU's CPU emulation capabilities but provides a cleaner, more focused API. The engine's architecture consists of several interconnected components working together to provide seamless CPU emulation.

```mermaid
graph TB
    subgraph "Core Components"
        UC["uc_struct<br>(Core Engine)"]
        UCPriv["Internal Structures<br>(uc_priv.h)"]
        QEMU["QEMU Components"]
        TCG["Tiny Code Generator"]
        MemMgmt["Memory Management"]
        Hooks["Hook System"]
    end
    
    subgraph "Architecture Support"
        X86["x86/x86_64"]
        ARM["ARM/ARM64"]
        MIPS["MIPS"]
        PPC["PowerPC"]
        RISCV["RISC-V"]
        Others["Other Architectures<br>(SPARC, M68K, S390X, TriCore)"]
    end
    
    UC --> UCPriv
    UC --> QEMU
    UC --> MemMgmt
    UC --> Hooks
    
    QEMU --> TCG
    
    UC --> X86
    UC --> ARM
    UC --> MIPS
    UC --> PPC
    UC --> RISCV
    UC --> Others
```

Sources: [uc_priv.h:160-310](), [uc.c:19-33]()

### Central Structure: uc_struct

The `uc_struct` (aliased as `uc_engine`) serves as the central data structure for the entire emulation engine. It is defined in `uc_priv.h` and contains:

- CPU state and architecture-specific information (`CPUState *cpu`) [uc_priv.h:268-268]().
- Memory mappings and address spaces (`AddressSpace address_space_memory`) [uc_priv.h:284-284]().
- Hooks and callback registrations stored in linked lists (`struct list hooks[UC_HOOK_MAX]`) [uc_priv.h:312-312]().
- Translation block cache and TLB configuration function pointers [uc_priv.h:146-153]().
- JIT state management for platforms like Apple Silicon [uc.c:40-64]().

This structure is created when `uc_open` is called and is passed to most internal functions to maintain emulation context [uc.c:247-252]().

Sources: [include/unicorn/unicorn.h:24-25](), [uc_priv.h:266-426](), [uc.c:42-64]()

## Public API Design

Unicorn provides a clean and consistent API that abstracts the complexity of CPU emulation. The API is designed around an opaque `uc_engine` pointer (which is actually a `uc_struct` internally) that is manipulated through API functions.

```mermaid
classDiagram
    class uc_engine {
        <<opaque pointer to uc_struct>>
    }
    
    class Unicorn_API {
        +uc_open(arch, mode, uc_engine**) uc_err
        +uc_close(uc_engine*) uc_err
        +uc_mem_map(address, size, perms) uc_err
        +uc_mem_write(address, bytes, size) uc_err
        +uc_mem_read(address, bytes, size) uc_err
        +uc_reg_write(regid, value) uc_err
        +uc_reg_read(regid, value) uc_err
        +uc_emu_start(begin, until, timeout, count) uc_err
        +uc_emu_stop() uc_err
        +uc_hook_add(hook_type, callback, ...) uc_err
        +uc_hook_del(hook) uc_err
        +uc_ctl(control_type, ...) uc_err
    }
    
    uc_engine <-- Unicorn_API : "manipulates"
```

Sources: [include/unicorn/unicorn.h:24-26](), [include/unicorn/unicorn.h:98-110](), [include/unicorn/unicorn.h:164-196]()

## Memory Subsystem

Unicorn's memory system manages all memory operations during emulation. It uses a core-and-shell model where the shell (Unicorn API) interfaces with the core (QEMU's SoftMMU and MemoryRegion system).

1. **Memory Mapping**: `uc_mem_map` [tests/unit/test_mem.c:8-8]() creates memory regions.
2. **Memory Access**: `uc_mem_read`/`uc_mem_write` [tests/unit/test_mem.c:53-56]() perform physical or virtual memory I/O.
3. **Internal Translation**: Unicorn uses `address_space_translate` to resolve addresses [qemu/unicorn_common.h:175-185]().

Memory is organized into regions, each represented by a `MemoryRegion` structure. A multi-level page table (`l1_map`) is used for efficient address translation [qemu/accel/tcg/translate-all.c:167-185]().

```mermaid
graph TB
    subgraph "Memory Organization"
        AddressSpace["AddressSpace (uc->address_space_memory)"]
        MemRegion["MemoryRegion"]
        PageTable["Page Tables (v_l1_size)"]
        TLB["Translation Lookaside Buffer"]
    end
    
    subgraph "Memory Operations"
        MapMem["uc_mem_map()"]
        WriteMem["uc_mem_write() / cpu_physical_mem_write()"]
        ReadMem["uc_mem_read() / cpu_physical_mem_read()"]
        ProtectMem["uc_mem_protect() / memory_region_set_readonly()"]
    end
    
    MapMem --> AddressSpace
    WriteMem --> MemRegion
    ReadMem --> MemRegion
    ProtectMem --> MemRegion
    
    AddressSpace --> MemRegion
    MemRegion --> PageTable
    PageTable --> TLB
```

Sources: [qemu/unicorn_common.h:20-30](), [qemu/unicorn_common.h:175-185](), [qemu/accel/tcg/translate-all.c:167-185]()

## Emulation Execution Flow

When `uc_emu_start` is called, the engine prepares the CPU state and enters the TCG execution loop.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "Unicorn API (uc.c)"
    participant Core as "uc_struct Core"
    participant CPU as "CPUState"
    participant TCG as "TCG (translate-all.c)"
    
    App->>API: uc_open(arch, mode, &uc)
    API->>Core: uc_init_engine()
    
    App->>API: uc_emu_start(begin, until, ...)
    activate API
    API->>Core: uc->vm_start(uc)
    Core->>CPU: cpu_exec()
    
    loop TCG Loop
        CPU->>TCG: tb_find() / tb_gen_code()
        TCG-->>CPU: TranslationBlock (Host Code)
        CPU->>CPU: cpu_loop_exec_tb()
        
        alt Hook Trigger
            CPU->>API: helper_uc_tracecode
            API->>App: User Callback
        end
    end
    
    API-->>App: uc_err
    deactivate API
```

Sources: [uc.c:247-255](), [qemu/unicorn_common.h:13-14](), [qemu/unicorn_common.h:194-196]()

## Code Translation and Execution (TCG)

At the heart of Unicorn is the Tiny Code Generator (TCG). It translates guest instructions into an intermediate representation (IR) and then into host machine code.

- **TranslationBlock (TB)**: The unit of translation, representing a basic block of guest code [qemu/accel/tcg/translate-all.c:131-135]().
- **TB Cache**: Unicorn manages a cache of these blocks to avoid re-translation [tests/unit/test_ctl.c:145-176]().
- **JIT Protection**: On ARM64 Apple systems, Unicorn manages JIT write protection using `jit_write_protect` [uc.c:38-64]().

Sources: [qemu/accel/tcg/translate-all.c:131-141](), [uc.c:50-64](), [tests/unit/test_ctl.c:145-176]()

## Hook System

The hook system allows callbacks to be registered for various events. Hooks are managed via the `hook` structure [uc_priv.h:160-173]().

- **Types**: Supported hooks include `UC_HOOK_CODE`, `UC_HOOK_MEM_READ`, `UC_HOOK_INTR`, etc [include/unicorn/unicorn.h:199-230]().
- **Storage**: Hooks are stored in `uc->hooks` and specific `hooked_regions` hash tables [uc_priv.h:172-172]().
- **Invalidation**: When memory permissions change, Unicorn invalidates the corresponding Translation Blocks via `uc_invalidate_tb` to ensure hooks are correctly re-inserted into generated code [uc.c:94-100]().

Sources: [uc_priv.h:160-173](), [uc.c:76-112](), [include/unicorn/unicorn.h:199-230]()

## Architecture-Specific Components

Unicorn supports multiple CPU architectures by namespacing QEMU symbols. Each architecture has a specific header (e.g., `qemu/mips64.h`) that defines postfixes for internal functions like `reg_read`, `reg_write`, and `uc_init` [qemu/mips64.h:4-11]().

```mermaid
graph LR
    subgraph "Architecture Interface (uc_priv.h)"
        RegRead["reg_read_t"]
        RegWrite["reg_write_t"]
        UCInit["uc_init_engine"]
    end
    
    subgraph "Implementations"
        X86["X86 (qemu/target/i386/unicorn.h)"]
        ARM["ARM (qemu/target/arm/unicorn.h)"]
        MIPS["MIPS (qemu/target/mips/unicorn.h)"]
    end
    
    RegRead --> X86
    RegWrite --> ARM
    UCInit --> MIPS
```

Sources: [uc.c:19-28](), [qemu/mips64.h:1-13](), [uc_priv.h:65-75]()

## Control Interface (uc_ctl)

The `uc_ctl` API provides advanced engine configuration [tests/unit/test_ctl.c:82-90]().

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Page Size** | Modify the guest page size at runtime | `uc_ctl_set_page_size` [tests/unit/test_ctl.c:189-189]() |
| **TB Cache** | Request or remove specific code caches | `uc_ctl_request_cache` [tests/unit/test_ctl.c:159-159]() |
| **CPU Model** | Select specific CPU variants (e.g., Cortex-M7) | `uc_ctl_set_cpu_model` [tests/unit/test_ctl.c:234-234]() |
| **Exits** | Enable multiple exit points for emulation | `uc_ctl_exits_enable` [tests/unit/test_ctl.c:108-108]() |

Sources: [tests/unit/test_ctl.c:87-90](), [tests/unit/test_ctl.c:108-110](), [tests/unit/test_ctl.c:189-191]()

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/m68k.h](include/unicorn/m68k.h)
- [include/unicorn/platform.h](include/unicorn/platform.h)
- [include/unicorn/sparc.h](include/unicorn/sparc.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [include/unicorn/x86.h](include/unicorn/x86.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/qemu/compiler.h](qemu/include/qemu/compiler.h)
- [qemu/include/qemu/host-utils.h](qemu/include/qemu/host-utils.h)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



The Core API provides the foundation of Unicorn Engine, offering essential functions for emulating CPU architectures. It serves as the base for all language bindings and higher-level functionality. This document covers initialization, memory management, register access, emulation control, hooks, and context management.

For information on specific architecture support, see [Architecture Support](#3).

## API Design Overview

The Unicorn Core API centers around the `uc_engine` opaque type that represents an emulator instance. All operations are performed on this instance, with a typical usage pattern that involves initialization, configuration, emulation, and cleanup.

```mermaid
flowchart TB
    subgraph "Unicorn Engine API"
        Init["Initialization<br>(uc_open)"] --> Config["Configuration<br>(Memory/Registers)"]
        Config --> Hook["Hook Registration<br>(Optional)"]
        Hook --> Emulate["Emulation<br>(uc_emu_start)"]
        Emulate --> |"Error/Stop"| HandleEvent["Handle Event"]
        HandleEvent --> |"Continue"| Emulate
        HandleEvent --> |"Finished"| Cleanup["Cleanup<br>(uc_close)"]
        Emulate --> |"Complete"| Cleanup
    end
```

### API Component Structure

The Core API is organized into several functional groups:

| Category | Purpose | Key Functions |
|----------|---------|---------------|
| Initialization | Create and clean up emulator instances | `uc_open`, `uc_close` |
| Memory Management | Map, unmap, and modify memory regions | `uc_mem_map`, `uc_mem_write` |
| Register Access | Read and write CPU registers | `uc_reg_read`, `uc_reg_write` |
| Emulation Control | Start and stop emulation | `uc_emu_start`, `uc_emu_stop` |
| Hook System | Monitor and intercept events | `uc_hook_add`, `uc_hook_del` |
| Context Management | Save and restore CPU state | `uc_context_save`, `uc_context_restore` |
| Control Interface | Fine-grained control of engine | `uc_ctl` |

Sources: [include/unicorn/unicorn.h:24-110](), [uc.c:114-195]()

## Initialization and Configuration

### Creating an Emulator Instance

To use Unicorn, you first need to initialize an emulator instance with the `uc_open` function, specifying the architecture and mode:

```c
uc_err uc_open(uc_arch arch, uc_mode mode, uc_engine **uc);
```

Example architecture and mode combinations:
- x86 32-bit: `UC_ARCH_X86, UC_MODE_32` [include/unicorn/unicorn.h:102-141]()
- ARM Thumb: `UC_ARCH_ARM, UC_MODE_THUMB` [include/unicorn/unicorn.h:99-119]()
- MIPS 64-bit: `UC_ARCH_MIPS, UC_MODE_MIPS64` [include/unicorn/unicorn.h:101-138]()

When done, resources must be released with `uc_close`.

For details, see [Initialization and Configuration](#2.1).

Sources: [uc.c:310-494](), [uc.c:497-572]()

### Version Information

To check the Unicorn API version:

```c
unsigned int uc_version(unsigned int *major, unsigned int *minor);
```

The function returns the combined version number and optionally fills in the major and minor values.

Sources: [include/unicorn/unicorn.h:72-89](), [uc.c:115-124]()

### Error Handling

All API functions return an error code of type `uc_err`. Get a human-readable error message with `uc_strerror`. To get the last error from an engine instance, use `uc_errno`.

Sources: [uc.c:139-195](), [include/unicorn/unicorn.h:164-196]()

## Memory Management

Memory must be explicitly mapped before being used in emulation.

### Mapping Memory

To allocate and map a new memory region, use `uc_mem_map`. To map your existing memory buffer, use `uc_mem_map_ptr`.

Parameters:
- `address`: Starting address (must be aligned to page size) [qemu/unicorn_common.h:156-160]()
- `size`: Size of the region (must be multiple of page size)
- `perms`: Memory permissions (e.g., `UC_PROT_READ`, `UC_PROT_WRITE`, `UC_PROT_EXEC`).

For details, see [Memory Management](#2.2).

Sources: [uc.c:1229-1281](), [uc.c:1284-1305](), [tests/unit/test_mem.c:3-25]()

### Memory Access

Read from and write to emulated memory using `uc_mem_read` and `uc_mem_write`. These operations bypass guest CPU permissions and interact directly with the physical memory layer.

Sources: [uc.c:777-886](), [qemu/unicorn_common.h:20-30]()

## Register Access

### Basic Register Operations

Read from and write to CPU registers using `uc_reg_read` and `uc_reg_write`. The `regid` is architecture-specific (e.g., `UC_X86_REG_EAX` in `include/unicorn/x86.h`).

For details, see [Register Access](#2.3).

Sources: [uc.c:684-713](), [include/unicorn/x86.h:89-281]()

### Batch Register Operations

For efficiency when working with multiple registers, use `uc_reg_read_batch` and `uc_reg_write_batch`. These functions operate on multiple registers in a single call, avoiding repeated overhead.

Sources: [uc.c:575-627]()

## Emulation Control

### Starting and Stopping Emulation

Start emulating code with `uc_emu_start`. This enters the main TCG execution loop. Emulation can be stopped from a callback using `uc_emu_stop`.

For details, see [Emulation Control](#2.4).

Sources: [uc.c:952-1140](), [tests/unit/test_ctl.c:128-139]()

### Control Flow Diagram

```mermaid
sequenceDiagram
    participant App as Application
    participant UC as uc_engine (uc.c)
    participant TCG as TCG Loop (qemu/unicorn_common.h)
    
    App->>UC: uc_open(arch, mode, &uc)
    App->>UC: uc_mem_map(uc, addr, size, perms)
    App->>UC: uc_emu_start(uc, begin, until, timeout, count)
    activate UC
    UC->>TCG: vm_start(uc)
    loop Emulation
        TCG->>TCG: tcg_exec_init()
        TCG->>TCG: Execute TB (Translation Block)
    end
    TCG-->>UC: Stop condition/Error
    deactivate UC
    UC-->>App: uc_err result
    App->>UC: uc_close(uc)
```

Sources: [uc.c:952-1140](), [qemu/unicorn_common.h:13-17](), [qemu/unicorn_common.h:188-215]()

## Hook System

Hooks allow you to intercept and handle various events during emulation, such as instruction execution or memory access.

### Adding Hooks

```c
uc_err uc_hook_add(uc_engine *uc, uc_hook *hook, int type, void *callback, void *user_data, uint64_t begin, uint64_t end, ...);
```

For details, see [Hook System](#2.5).

Sources: [include/unicorn/unicorn.h:347-393](), [uc.c:1185-1226]()

### Hook Types

| Hook Type | Description |
|-----------|-------------|
| `UC_HOOK_CODE` | Instruction execution |
| `UC_HOOK_BLOCK` | Basic block entry |
| `UC_HOOK_MEM_READ` | Memory read access |
| `UC_HOOK_INTR` | CPU interrupts/exceptions |

Sources: [include/unicorn/unicorn.h:199-467](), [tests/unit/test_x86.c:181-208]()

## Context Management

Unicorn allows saving and restoring CPU state (registers and internal CPU flags) using `uc_context` objects.

For details, see [Context Management](#2.6).

Sources: [uc.c:630-681](), [include/uc_priv.h:70-73]()

## Control Interface (uc_ctl)

The `uc_ctl` API provides advanced engine control, including TCG buffer management and CPU model selection.

For details, see [Control Interface (uc_ctl)](#2.7).

Sources: [tests/unit/test_ctl.c:76-85](), [samples/sample_ctl.c:26-74]()

### uc_ctl Data Association

```mermaid
flowchart LR
    subgraph "uc_ctl Interface"
        CTL["uc_ctl()"]
        SetModel["uc_ctl_set_cpu_model()"]
        GetPage["uc_ctl_get_page_size()"]
    end

    subgraph "Core Entity Space (uc_struct)"
        UC["uc_engine (uc_struct)"]
        TP["target_page_size"]
        CPU["cpu->cpu_model_str"]
    end

    CTL --> UC
    SetModel --> CPU
    GetPage --> TP
```

Sources: [include/unicorn/unicorn.h:24-25](), [include/uc_priv.h:122-140](), [qemu/unicorn_common.h:156-160]()

---

# Page: Initialization and Configuration

# Initialization and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/dotnet/UnicornEngine/Const/Common.fs](bindings/dotnet/UnicornEngine/Const/Common.fs)
- [bindings/go/unicorn/unicorn_const.go](bindings/go/unicorn/unicorn_const.go)
- [bindings/java/src/main/java/unicorn/UnicornConst.java](bindings/java/src/main/java/unicorn/UnicornConst.java)
- [bindings/pascal/unicorn/UnicornConst.pas](bindings/pascal/unicorn/UnicornConst.pas)
- [bindings/python/unicorn/unicorn_const.py](bindings/python/unicorn/unicorn_const.py)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb)
- [bindings/zig/unicorn/sparc_const.zig](bindings/zig/unicorn/sparc_const.zig)
- [bindings/zig/unicorn/unicorn_const.zig](bindings/zig/unicorn/unicorn_const.zig)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This page documents how to initialize the Unicorn Engine and configure its behavior through the core API. It covers the process of setting up and tearing down engine instances, as well as various configuration options available through the control interface. For information about memory management, see [Memory Management](#2.2).

## Initialization Process

The initialization process in Unicorn Engine involves creating an engine instance, setting up internal structures, and preparing the engine for emulation. This is primarily accomplished through the `uc_open()` function.

### Initialization Lifecycle
The following diagram illustrates the flow from application start to engine readiness and subsequent teardown.

**Diagram: Unicorn Initialization Flow**
```mermaid
flowchart TD
    Start["Application Start"] --> UCOpen["uc_open(arch, mode, &uc)"]
    UCOpen --> CreateStruct["Allocate uc_struct"]
    CreateStruct --> SetArch["Set uc->arch & uc->mode"]
    SetArch --> InitArchSpecific["Initialize architecture-specific components"]
    InitArchSpecific --> InitDefaultCallbacks["Set default callbacks"]
    InitDefaultCallbacks --> ReturnHandle["Return handle to application"]
    ReturnHandle --> Ready["Engine ready for use"]
    
    Ready --> MemMap["uc_mem_map()\nMap memory regions"]
    Ready --> MemWrite["uc_mem_write()\nWrite code/data"]
    Ready --> RegWrite["uc_reg_write()\nSet registers"]
    Ready --> HookAdd["uc_hook_add()\nAdd hooks"]
    
    MemMap --> EmuStart["uc_emu_start()\nStart emulation"]
    MemWrite --> EmuStart
    RegWrite --> EmuStart
    HookAdd --> EmuStart
    
    EmuStart --> UCClose["uc_close()\nCleanup"]
```
Sources: [uc.c:310-494](), [include/unicorn/unicorn.h:696-736](), [tests/unit/test_x86.c:1-76]()

### Opening a Unicorn Instance

The `uc_open()` function is the entry point for using Unicorn Engine:

```c
uc_err uc_open(uc_arch arch, uc_mode mode, uc_engine **result);
```

This function creates and initializes a new Unicorn engine instance with the specified architecture and mode. The engine supports a wide range of architectures including ARM, ARM64, MIPS, X86, PPC, SPARC, M68K, RISCV, S390X, and TriCore [include/unicorn/unicorn.h:98-110]().

Parameters:
- `arch`: Target architecture (e.g., `UC_ARCH_X86`, `UC_ARCH_ARM`) [include/unicorn/unicorn.h:98-110]()
- `mode`: Target hardware mode (e.g., `UC_MODE_32`, `UC_MODE_64`, `UC_MODE_THUMB`) [include/unicorn/unicorn.h:113-160]()
- `result`: Pointer to a handle that will receive the created engine instance [include/unicorn/unicorn.h:719-720]()

Return value:
- `UC_ERR_OK` on success
- Error code on failure (e.g., `UC_ERR_ARCH`, `UC_ERR_MODE`, `UC_ERR_NOMEM`) [include/unicorn/unicorn.h:164-196]()

Sources: [uc.c:310-494](), [include/unicorn/unicorn.h:719-720](), [tests/unit/test_x86.c:42-42]()

### Internal Initialization

When `uc_open()` is called, a `uc_struct` is allocated and basic fields are initialized. However, the heavy engine initialization is deferred until the first API call that requires the engine (like `uc_emu_start`). This is handled by the `UC_INIT` macro [uc.c:247-254]().

**Diagram: Deferred Engine Initialization (Code Entity Space)**
```mermaid
flowchart TD
    APICall["Unicorn API Call"] --> UCInit["UC_INIT macro"]
    UCInit -- "if !uc->init_done" --> InitEngine["uc_init_engine()"]
    InitEngine --> MachineInit["machine_initialize()"]
    MachineInit --> InitTLB["uc_set_tlb()"]
    InitTLB --> InitFPU["uc->softfloat_initialize()"]
    InitFPU --> ResetRegs["uc->reg_reset()"]
    ResetRegs --> SetupContext["context_reg_rw_t setup"]
    SetupContext --> InitDone["Set uc->init_done = true"]
    InitDone --> APIOperation["Perform API operation"]
    
    UCInit -- "if already initialized" --> APIOperation
```
Sources: [uc.c:247-307](), [include/uc_priv.h:70-75](), [qemu/unicorn_common.h:162-173]()

### Closing a Unicorn Instance

When you're done with the emulation, it's important to free all resources by calling `uc_close()`:

```c
uc_err uc_close(uc_engine *uc);
```

This function releases all resources associated with the Unicorn engine instance, including mapped memory, hooks, and internal TCG structures [qemu/unicorn_common.h:98-154](). It specifically calls `release_common` to destroy address spaces, flush TLBs, and free the JIT code buffer [qemu/unicorn_common.h:132-140]().

Sources: [uc.c:497-572](), [include/unicorn/unicorn.h:734-736](), [qemu/unicorn_common.h:98-154]()

## Configuration with uc_ctl

Unicorn provides a control interface called `uc_ctl()` which serves as a centralized mechanism for configuring engine behavior.

### uc_ctl API and Control Types

The `uc_ctl()` function is the core API for configuring Unicorn:

```c
uc_err uc_ctl(uc_engine *uc, uc_control_type control, ...);
```

**Diagram: Control Interface Entity Mapping**
```mermaid
classDiagram
    class uc_engine {
        +uc_ctl(uc_control_type control, ...)
    }
    
    class uc_control_type {
        <<enumeration>>
        UC_CTL_UC_MODE
        UC_CTL_UC_PAGE_SIZE
        UC_CTL_UC_ARCH
        UC_CTL_UC_TIMEOUT
        UC_CTL_UC_USE_EXITS
        UC_CTL_CPU_MODEL
        UC_CTL_TB_REQUEST_CACHE
        UC_CTL_TB_FLUSH
        UC_CTL_TLB_TYPE
    }
    
    uc_engine --> uc_control_type : "dispatches"
```
Sources: [include/unicorn/unicorn.h:531-593](), [bindings/python/unicorn/unicorn_const.py:133-149]()

### Common Configuration Options

#### CPU Model Configuration
You can set specific CPU models (e.g., `UC_CPU_ARM_CORTEX_M7`) for more accurate emulation using `uc_ctl_set_cpu_model()` [tests/unit/test_ctl.c:233-233]().

#### Page Size Configuration
The default page size is typically 4096 bytes [tests/unit/test_ctl.c:89-89](). It can be adjusted using `uc_ctl_set_page_size()` before memory is mapped [tests/unit/test_ctl.c:189-189]().

#### Multiple Exit Points
Unicorn allows specifying multiple exit points. When enabled, the engine will stop emulation if the program counter reaches any of the specified addresses [tests/unit/test_ctl.c:108-109]().

| Feature | Control Constant | Helper Macro |
| :--- | :--- | :--- |
| Enable Exits | `UC_CTL_UC_USE_EXITS` | `uc_ctl_exits_enable(uc)` |
| Set Exits | `UC_CTL_UC_EXITS` | `uc_ctl_set_exits(uc, exits, count)` |
| CPU Model | `UC_CTL_CPU_MODEL` | `uc_ctl_set_cpu_model(uc, model)` |
| TB Flush | `UC_CTL_TB_FLUSH` | `uc_ctl_flush_tb(uc)` |

Sources: [include/unicorn/unicorn.h:596-675](), [samples/sample_ctl.c:82-177]()

## Error Handling

All initialization and configuration functions return `uc_err` codes. The function `uc_strerror()` can be used to convert these codes into human-readable strings [uc.c:145-195]().

Common initialization errors:
- `UC_ERR_ARCH`: Invalid/unsupported architecture [uc.c:154-155]()
- `UC_ERR_MODE`: Invalid/unsupported mode [uc.c:158-159]()
- `UC_ERR_NOMEM`: No memory available for `uc_struct` allocation [uc.c:152-153]()
- `UC_ERR_VERSION`: Version mismatch between core and bindings [uc.c:160-161]()

Sources: [uc.c:139-195](), [include/unicorn/unicorn.h:164-196]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/qemu.h](include/qemu.h)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/accel/tcg/cputlb.c](qemu/accel/tcg/cputlb.c)
- [qemu/exec.c](qemu/exec.c)
- [qemu/include/exec/cpu-defs.h](qemu/include/exec/cpu-defs.h)
- [qemu/include/exec/exec-all.h](qemu/include/exec/exec-all.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This page documents the memory management subsystem in Unicorn Engine, covering how memory regions are created, accessed, and controlled during emulation. Memory management is a fundamental aspect of Unicorn that enables users to define memory spaces for emulated code. For deeper implementation details, see [Memory Management Internals](#7.3).

## Memory Mapping Architecture

The memory management system in Unicorn provides a flexible interface for allocating and controlling memory regions accessible to the emulated CPU. It includes APIs for mapping memory, controlling permissions, and handling memory access events.

```mermaid
graph TB
    User["User Application"]
    MemAPI["Memory Management API"]
    MemRegion["Memory Regions"]
    AddressSpace["AddressSpace"]
    MemoryRegions["MemoryRegion structs"]
    
    User -->|"calls"| MemAPI
    MemAPI -->|"manages"| MemRegion
    MemRegion -->|"tracked in"| MemoryRegions
    MemoryRegions -->|"organized in"| AddressSpace
    
    subgraph "Memory API Functions"
        MemMap["uc_mem_map()"]
        MemMapPtr["uc_mem_map_ptr()"]
        MemUnmap["uc_mem_unmap()"]
        MemProtect["uc_mem_protect()"]
        MemRead["uc_mem_read()"]
        MemWrite["uc_mem_write()"]
        MMIOMap["uc_mmio_map()"]
    end
    
    MemAPI --> MemMap
    MemAPI --> MemMapPtr
    MemAPI --> MemUnmap
    MemAPI --> MemProtect
    MemAPI --> MemRead
    MemAPI --> MemWrite
    MemAPI --> MMIOMap
```

Sources: [uc.c:1266-1328](), [uc.c:777-886](), [include/unicorn/unicorn.h:472-476]()

## Memory Mapping Process

Unicorn uses several key data structures to manage memory:

1. `mapped_blocks`: An array of pointers to `MemoryRegion` structures in the `uc_struct`.
2. `MemoryRegion`: Represents a contiguous region of memory with specific permissions.
3. `AddressSpace`: Organizes memory regions into a coherent address space.

```mermaid
flowchart TD
    Start["uc_mem_map() / uc_mem_map_ptr()"]
    ValidateParams["mem_map_check()<br>- Validate size > 0<br>- Check address alignment<br>- Verify size alignment<br>- Check permissions<br>- Verify no overlap"]
    CheckOverlap["memory_overlap()<br>Binary search in mapped_blocks"]
    CreateRegion["mem_map()<br>Create MemoryRegion"]
    AddToBlocks["Add to mapped_blocks array"]
    End["Return UC_ERR_OK"]
    Error["Return error code"]
    
    Start --> ValidateParams
    ValidateParams -->|"Invalid parameters"| Error
    ValidateParams -->|"Valid parameters"| CreateRegion
    CreateRegion --> AddToBlocks
    AddToBlocks --> End
    
    subgraph "Validation checks"
        SizeCheck["size != 0"]
        AddrWrap["address + size - 1 >= address"]
        Align["address & page_align == 0"]
        SizeAlign["size & page_align == 0"]
        PermCheck["perms only has UC_PROT_* bits"]
        NoOverlap["!memory_overlap()"]
    end
    
    ValidateParams --> SizeCheck
    ValidateParams --> AddrWrap
    ValidateParams --> Align
    ValidateParams --> SizeAlign
    ValidateParams --> PermCheck
    ValidateParams --> NoOverlap
```

Sources: [uc.c:1176-1263](), [uc.c:745-754](), [uc_priv.h:188-212]()

### Memory Mapping Requirements

When mapping memory in Unicorn, the following requirements must be met:

1. **Address alignment**: Memory addresses must be aligned to page boundaries (typically 4KB).
2. **Size alignment**: Memory sizes must be multiples of the page size.
3. **No overlapping**: Memory regions must not overlap with existing mappings.
4. **Valid permissions**: Memory permissions must be valid combinations of `UC_PROT_*` flags.

The `mem_map_check` function performs these validations before proceeding with memory mapping [uc.c:1229-1263]().

### Region Splitting and Unmapping

Unicorn supports splitting existing memory regions. For example, if a large block is mapped and a portion in the middle is unmapped using `uc_mem_unmap`, Unicorn internally splits the original `MemoryRegion` into two smaller ones [tests/unit/test_mem.c:63-75](). This ensures memory management remains consistent even with complex allocation patterns.

Sources: [uc.c:1229-1263](), [tests/unit/test_mem.c:63-75]()

## Memory Access Flow

Memory access in Unicorn occurs through `uc_mem_read`, `uc_mem_write`, and `uc_vmem_read/write` functions. While `uc_mem_read` performs physical-like access, virtual memory variants handle translation via the MMU/TLB.

```mermaid
flowchart TD
    Start["uc_mem_read() / uc_mem_write()"]
    CheckMapped["check_mem_area()<br>Check if all requested<br>memory is mapped"]
    MemAccess["Process memory access<br>region by region"]
    FindRegion["memory_mapping()<br>Find memory region for address"]
    GetLength["memory_region_len()<br>Calculate length within region"]
    CheckPerms["Check memory permissions<br>(for writes)"]
    Access["Read/write memory"]
    Error["Return error code"]
    End["Return UC_ERR_OK"]
    
    Start --> CheckMapped
    CheckMapped -->|"Not fully mapped"| Error
    CheckMapped -->|"Fully mapped"| MemAccess
    MemAccess --> FindRegion
    FindRegion --> GetLength
    GetLength --> CheckPerms
    CheckPerms -->|"Permission denied<br>(UC_ERR_WRITE_PROT)"| Error
    CheckPerms -->|"Permission granted"| Access
    Access --> End
```

Sources: [uc.c:758-886](), [qemu/unicorn_common.h:32-64]()

### Memory Read and Write

The `uc_mem_read` function validates that the requested memory range is fully mapped using `check_mem_area` [uc.c:777-819](). It then iterates through overlapping `MemoryRegion` objects, reading data from each. `uc_mem_write` follows a similar flow but includes permission checks to ensure the `UC_PROT_WRITE` flag is present [uc.c:821-886]().

For virtual memory access, `uc_vmem_read` and `uc_vmem_write` (implemented via `cpu_virtual_mem_read` in [qemu/unicorn_common.h:32-64]()) check the TLB and may trigger page table walks or memory hooks if the access violates permissions or target unmapped space.

Sources: [uc.c:777-886](), [qemu/unicorn_common.h:32-64]()

## Memory Permissions

Unicorn provides permission flags defined in `include/unicorn/unicorn.h` that control operations on memory regions:

| Permission | Value | Description |
|------------|-------|-------------|
| `UC_PROT_NONE` | 0 | No access |
| `UC_PROT_READ` | 1 | Allow read access |
| `UC_PROT_WRITE` | 2 | Allow write access |
| `UC_PROT_EXEC` | 4 | Allow execution |
| `UC_PROT_ALL` | 7 | Allow all access |

Permissions can be updated at runtime using `uc_mem_protect` [uc.c:845-852](). If the engine is running on Apple Silicon, Unicorn handles JIT write protection via `save_jit_state` and `restore_jit_state` to ensure the TCG buffer remains executable/writable as needed [uc.c:38-74]().

Sources: [include/unicorn/unicorn.h:444-451](), [uc.c:38-74](), [uc.c:845-852]()

## Memory-Mapped I/O (MMIO)

MMIO allows users to map a range of guest addresses to host-side callbacks. This is registered via `uc_mmio_map` [uc.c:1308-1328]().

```mermaid
sequenceDiagram
    participant App as Application
    participant UC as Unicorn Engine
    participant MMIO as MemoryRegion (IO)
    participant CB as mmio_cbs (User Callbacks)
    
    App->>UC: uc_mmio_map(address, size, read_cb, write_cb, ...)
    UC->>MMIO: memory_map_io()
    UC->>CB: Store callbacks in mmio_cbs struct
    
    Note over App,CB: Access during Emulation
    UC->>MMIO: Guest Instruction Access
    MMIO->>CB: Invoke read/write via MemoryRegionOps
    CB-->>App: User Callback execution
```

Sources: [uc.c:1308-1328](), [uc_priv.h:54-60](), [qemu/include/exec/memory.h:123-186]()

## Software TLB (Translation Lookaside Buffer)

Unicorn leverages QEMU's softmmu TLB for fast address translation. The TLB is managed per MMU mode [qemu/accel/tcg/cputlb.c:130-167]().

- **Dynamic Resizing**: The TLB size is adjusted based on usage rates to balance miss-rate and flush-latency [qemu/accel/tcg/cputlb.c:130-167]().
- **Flushing**: When memory protections or mappings change, the TLB must be flushed to ensure consistency. This is handled via `uc_tcg_flush_tlb` [qemu/unicorn_common.h:205]().
- **TLB Modes**: Unicorn supports `UC_TLB_CPU` (standard) and `UC_TLB_VIRTUAL` (intercepted) modes, configurable via `uc_ctl` [qemu/unicorn_common.h:162-173]().

Sources: [qemu/accel/tcg/cputlb.c:130-167](), [qemu/unicorn_common.h:162-173](), [qemu/include/exec/cpu-defs.h:150-182]()

## Memory-Related Control (uc_ctl)

Advanced memory operations are available via `uc_ctl`:
- **Page Size**: Query or modify the engine's page size (e.g., `UC_CTL_UC_PAGE_SIZE`) [tests/unit/test_ctl.c:89]().
- **Timeout**: Set emulation timeouts [tests/unit/test_ctl.c:90]().
- **TB Cache**: Manually request or remove translation blocks from the cache to optimize performance [tests/unit/test_ctl.c:145-176]().

Sources: [tests/unit/test_ctl.c:89-176](), [samples/sample_ctl.c:63-71]()

---

# Page: Register Access

# Register Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/dotnet/UnicornEngine/Const/Common.fs](bindings/dotnet/UnicornEngine/Const/Common.fs)
- [bindings/go/unicorn/unicorn_const.go](bindings/go/unicorn/unicorn_const.go)
- [bindings/java/src/main/java/unicorn/UnicornConst.java](bindings/java/src/main/java/unicorn/UnicornConst.java)
- [bindings/pascal/unicorn/UnicornConst.pas](bindings/pascal/unicorn/UnicornConst.pas)
- [bindings/python/unicorn/unicorn_const.py](bindings/python/unicorn/unicorn_const.py)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb)
- [bindings/zig/unicorn/sparc_const.zig](bindings/zig/unicorn/sparc_const.zig)
- [bindings/zig/unicorn/unicorn_const.zig](bindings/zig/unicorn/unicorn_const.zig)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/arm.h](include/unicorn/arm.h)
- [include/unicorn/arm64.h](include/unicorn/arm64.h)
- [include/unicorn/m68k.h](include/unicorn/m68k.h)
- [include/unicorn/platform.h](include/unicorn/platform.h)
- [include/unicorn/sparc.h](include/unicorn/sparc.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [include/unicorn/x86.h](include/unicorn/x86.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/qemu/compiler.h](qemu/include/qemu/compiler.h)
- [qemu/include/qemu/host-utils.h](qemu/include/qemu/host-utils.h)
- [qemu/target/arm/unicorn_aarch64.c](qemu/target/arm/unicorn_aarch64.c)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This document explains how to interact with CPU registers in Unicorn Engine, covering the register access API, architecture-specific registers, and usage patterns. For memory-related operations, see [Memory Management](2.2), and for information about saving and restoring the complete CPU context (including registers), see [Context Management](2.6).

## Register Access API

Unicorn provides several API functions to read and write CPU registers. These operations are essential for initializing the CPU state before emulation, examining results after emulation, and modifying CPU state during emulation via hooks.

### Core API Functions

The register access API is divided into single-register operations, batch operations for performance, and extended variants that provide size information.

```mermaid
flowchart TD
    subgraph "Register Access API"
        single["Single Register Operations"]
        batch["Batch Register Operations"]
        extended["Extended Register Functions"]
        
        single --> read["uc_reg_read()"]
        single --> write["uc_reg_write()"]
        
        batch --> read_batch["uc_reg_read_batch()"]
        batch --> write_batch["uc_reg_write_batch()"]
        
        extended --> read2["uc_reg_read2()"]
        extended --> write2["uc_reg_write2()"]
    end
```

Sources: [uc.c:575-743](), [include/unicorn/unicorn.h:786-813]()

#### Single Register Operations

The basic API functions for register access:

```c
// Read a single register value
uc_err uc_reg_read(uc_engine *uc, int regid, void *value);

// Write a value to a single register
uc_err uc_reg_write(uc_engine *uc, int regid, const void *value);
```

The `regid` parameter is architecture-specific and defined in the corresponding architecture header (e.g., `x86.h`, `arm.h`). The `value` parameter is a pointer to where the value will be stored (for reading) or from where the value will be taken (for writing).

Sources: [uc.c:683-713](), [include/unicorn/unicorn.h:786-807]()

#### Batch Register Operations

For improved performance when reading or writing multiple registers, Unicorn provides batch operations:

```c
// Read multiple registers at once
uc_err uc_reg_read_batch(uc_engine *uc, int *regs, void **vals, int count);

// Write multiple registers at once
uc_err uc_reg_write_batch(uc_engine *uc, int *regs, void *const *vals, int count);
```

These functions accept arrays of register IDs and corresponding value pointers, along with a count of how many registers to process.

Sources: [uc.c:575-627](), [include/unicorn/unicorn.h:809-813]()

#### Extended Register Functions

Unicorn also provides extended versions of the register functions that allow specifying the size of the register:

```c
// Read a register with explicit size information
uc_err uc_reg_read2(uc_engine *uc, int regid, void *value, size_t *size);

// Write to a register with explicit size information
uc_err uc_reg_write2(uc_engine *uc, int regid, const void *value, size_t *size);
```

The `size` parameter is updated with the actual size of the register after the operation. If the provided buffer is too small, `UC_ERR_OVERFLOW` is returned [uc.c:723-725]().

There are also batch versions with size information:

```c
uc_err uc_reg_read_batch2(uc_engine *uc, int *regs, void *const *vals, size_t *sizes, int count);

uc_err uc_reg_write_batch2(uc_engine *uc, int *regs, const void *const *vals, size_t *sizes, int count);
```

Sources: [uc.c:716-743](), [uc.c:629-681](), [include/unicorn/unicorn.h:195-195]()

## Register Identification

Each architecture has its own set of registers, identified by unique constants defined in architecture-specific header files.

```mermaid
classDiagram
    class uc_engine {
        +reg_read_t read
        +reg_write_t write
        +uc_err errnum
    }
    class uc_struct {
        <<uc_priv.h>>
    }
    uc_engine --|> uc_struct
    
    class ArchitectureRegisters {
        <<enumeration>>
        UC_X86_REG_EAX
        UC_X86_REG_RIP
        UC_ARM_REG_R0
        UC_MIPS_REG_PC
    }
    
    uc_engine ..> ArchitectureRegisters : "maps IDs via reg_read/write callbacks"
```

Sources: [include/uc_priv.h:65-74](), [include/unicorn/x86.h:89-327](), [include/unicorn/unicorn.h:786-813]()

### x86/x86_64 Registers

For x86 and x86_64 architectures, register IDs are defined in `x86.h`. Some common registers include:

| Register ID | Description | Architecture Mode |
|-------------|-------------|------------------|
| `UC_X86_REG_EAX` | 32-bit General Purpose Register | 32-bit |
| `UC_X86_REG_EBX` | 32-bit General Purpose Register | 32-bit |
| `UC_X86_REG_RAX` | 64-bit General Purpose Register | 64-bit |
| `UC_X86_REG_RIP` | 64-bit Instruction Pointer | 64-bit |
| `UC_X86_REG_EFLAGS` | 32-bit Flags Register | 32-bit |
| `UC_X86_REG_XMM0` | 128-bit SIMD Register | SSE |
| `UC_X86_REG_YMM0` | 256-bit SIMD Register | AVX |

Sources: [include/unicorn/x86.h:89-327]()

### Other Architecture Registers

Other architectures have their own sets of register IDs defined in their respective header files:

- **ARM/ARM64**: `arm.h`, `arm64.h`
- **MIPS**: `mips.h`
- **SPARC**: `sparc.h`
- **PowerPC**: `ppc.h`
- **RISC-V**: `riscv.h`
- **M68K**: `m68k.h`
- **S390X**: `s390x.h`
- **TriCore**: `tricore.h`

Sources: [include/unicorn/unicorn.h:29-38]()

## Register Access Workflow

### Internal Implementation

The following diagram shows the data flow from a user API call to the internal QEMU-based CPU environment.

```mermaid
flowchart LR
    subgraph "API Layer"
        api["uc_reg_read()"]
    end
    subgraph "Unicorn Core"
        uc["uc_struct"]
        init["UC_INIT(uc)"]
        dispatch["uc->reg_read() callback"]
    end
    subgraph "Architecture Logic"
        qemu["QEMU Env/CPUState"]
    end

    api --> init
    init --> dispatch
    dispatch --> qemu
```

Sources: [uc.c:683-713](), [include/uc_priv.h:65-74]()

Internally, register access in Unicorn follows these steps:

1. The API function (`uc_reg_read`/`uc_reg_write`) is called.
2. The engine is initialized if needed using the `UC_INIT` macro [uc.c:247-253]().
3. The architecture-specific callback function (`uc->reg_read`/`uc->reg_write`) is invoked [uc.c:695-696]().
4. For write operations, special handling is performed if the PC (Program Counter) register is modified. This sets the `setpc` flag, which triggers `uc->quit_request = true` to flush the translation blocks [uc.c:705-709]().
5. JIT state is managed via `save_jit_state` and `restore_jit_state` on supported platforms (like Apple Silicon) [uc.c:38-74]().

### Special Considerations

#### Program Counter Register

When writing to the PC register (e.g., `UC_X86_REG_EIP` or `UC_ARM_REG_PC`), Unicorn must flush the translation blocks to ensure execution continues from the new address.

```c
if (setpc) {
    // force to quit execution and flush TB
    uc->quit_request = true;
    uc->uc_invalidate_tb(uc, uc->target_pc, 1); // Internal mechanism
}
```

Sources: [uc.c:705-709](), [include/uc_priv.h:149-150]()

#### Register Size and Overflows

Unicorn checks if the provided buffer is large enough for the requested register. If the buffer is insufficient, the API returns `UC_ERR_OVERFLOW` [include/unicorn/unicorn.h:195-195]().

## Architecture-specific Structures

Some architectures have registers with complex structures that require special handling.

### x86 MSR (Model-Specific Registers)

MSRs are accessed using the `UC_X86_REG_MSR` ID and the `uc_x86_msr` structure:

```c
typedef struct uc_x86_msr {
    uint32_t rid;   // MSR id
    uint64_t value; // MSR value
} uc_x86_msr;
```

Sources: [include/unicorn/x86.h:71-74]()

### x86 MMR (Memory-Management Registers)

For registers like `GDTR` or `IDTR`, Unicorn uses the `uc_x86_mmr` structure:

```c
typedef struct uc_x86_mmr {
    uint16_t selector; /* not used by GDTR and IDTR */
    uint64_t base;     /* handle 32 or 64 bit CPUs */
    uint32_t limit;
    uint32_t flags;    /* not used by GDTR and IDTR */
} uc_x86_mmr;
```

Sources: [include/unicorn/x86.h:62-67]()

## Examples

### Reading and Writing (x86)

```c
uc_engine *uc;
uint32_t r_eax = 0x1234;
uint32_t r_eip;

// Write to EAX
uc_reg_write(uc, UC_X86_REG_EAX, &r_eax);

// Read from EIP
uc_reg_read(uc, UC_X86_REG_EIP, &r_eip);
```

Sources: [tests/unit/test_x86.c:49-60](), [tests/unit/test_x86.c:122-122]()

### Batch Write (ARM Cortex-M)

In ARM Cortex-M, one might switch between Main Stack Pointer (MSP) and Process Stack Pointer (PSP) by writing to the `CONTROL` register.

```c
int r_control = 0b10; 
int r_msp = 0x1000;
int regs[] = {UC_ARM_REG_CONTROL, UC_ARM_REG_R13};
void *vals[] = {&r_control, &r_msp};

uc_reg_write_batch(uc, regs, vals, 2);
```

Sources: [tests/unit/test_ctl.c:232-243](), [uc.c:603-627]()

### Summary Table: API Error Codes

| Error Code | Meaning |
|------------|---------|
| `UC_ERR_OK` | Success |
| `UC_ERR_HANDLE` | Invalid `uc_engine` handle |
| `UC_ERR_ARG` | Invalid register ID or argument |
| `UC_ERR_OVERFLOW` | Provided buffer is too small |

Sources: [include/unicorn/unicorn.h:164-196]()

---

# Page: Emulation Control

# Emulation Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/accel/tcg/translate-all.c](qemu/accel/tcg/translate-all.c)
- [qemu/configure](qemu/configure)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/tcg/tcg-apple-jit.h](qemu/include/tcg/tcg-apple-jit.h)
- [qemu/softmmu/cpus.c](qemu/softmmu/cpus.c)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This page documents the APIs and mechanisms for starting, stopping, and controlling the execution of emulated code in Unicorn Engine. It covers the core emulation functions, execution flow control, timeout handling, and advanced control mechanisms.

## Overview of Emulation Control

Unicorn provides a set of functions that allow users to precisely control how emulation runs. The primary functions for emulation control are `uc_emu_start()` and `uc_emu_stop()`, which begin and terminate emulation respectively. Advanced control is provided through the `uc_ctl()` interface.

### Emulation Control Architecture

The following diagram maps the high-level control concepts to the specific code entities in the Unicorn core.

```mermaid
flowchart TD
    subgraph "Public API (unicorn.h)"
        UC_START["uc_emu_start()"]
        UC_STOP["uc_emu_stop()"]
        UC_CTL["uc_ctl()"]
    end
    
    subgraph "Core Engine (uc.c / uc_priv.h)"
        ENGINE_STRUCT["struct uc_struct"]
        EXIT_REQ["uc->exit_request"]
        STOP_REQ["uc->stop_request"]
        NESTED["uc->nested_level"]
    end
    
    subgraph "QEMU Backend (cpus.c)"
        TCG_EXEC["tcg_cpu_exec()"]
        VM_START["vm_start()"]
        RESUME["resume_all_vcpus()"]
    end
    
    UC_START --> NESTED
    UC_START --> VM_START
    VM_START --> RESUME
    RESUME --> TCG_EXEC
    UC_STOP --> STOP_REQ
    UC_CTL --> ENGINE_STRUCT
    TCG_EXEC -.-> |"Checks"| EXIT_REQ
```

Sources: [uc.c:952-1130](), [uc.c:1132-1140](), [qemu/softmmu/cpus.c:84-143](), [qemu/softmmu/cpus.c:206-231]()

## Starting Emulation

The core function for starting emulation is `uc_emu_start()`. This function begins executing code from a specified address until an end address, timeout, or other stop condition is reached.

### Function Signature
[include/unicorn/unicorn.h:444-455]()
```c
UNICORN_EXPORT
uc_err uc_emu_start(uc_engine *uc, uint64_t begin, uint64_t until, uint64_t timeout, size_t count);
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `uc` | Unicorn engine handle obtained from `uc_open()` |
| `begin` | Memory address where emulation starts |
| `until` | Memory address where emulation stops (inclusive) |
| `timeout` | Duration to emulate in microseconds (0 for unlimited). See `UC_SECOND_SCALE`. |
| `count` | Number of instructions to emulate (0 for unlimited) |

### Internal Flow and JIT State
On platforms like Apple Silicon (ARM64), Unicorn must manage JIT write protection. Before execution begins, `save_jit_state` is called to ensure the thread has the correct permissions to execute the generated code.

```mermaid
sequenceDiagram
    participant App as Application
    participant UC as uc.c
    participant JIT as tcg-apple-jit.h
    participant QEMU as cpus.c
    
    App->>UC: uc_emu_start(begin, until, timeout, count)
    UC->>JIT: save_jit_state(uc)
    Note over JIT: Manages pthread_jit_write_protect
    UC->>UC: uc_reg_write(PC, begin)
    UC->>QEMU: vm_start(uc)
    QEMU->>QEMU: tcg_cpu_exec(uc)
    loop Translation & Execution
        QEMU->>QEMU: cpu_exec()
    end
    QEMU-->>UC: finish
    UC->>JIT: restore_jit_state(uc)
    UC-->>App: uc_err
```

Sources: [uc.c:40-74](), [uc.c:952-1130](), [qemu/include/tcg/tcg-apple-jit.h:110-132]()

### Error Handling
If emulation fails, `uc_emu_start` returns specific error codes. Common ones include:
- `UC_ERR_READ_UNMAPPED`: Accessing memory not mapped via `uc_mem_map`.
- `UC_ERR_INSN_INVALID`: CPU encountered an instruction it cannot decode.
- `UC_ERR_EXCEPTION`: Unhandled CPU exception (e.g., divide by zero).

Sources: [include/unicorn/unicorn.h:164-196](), [uc.c:144-195]()

## Stopping Emulation

The function `uc_emu_stop()` allows programmatically stopping emulation. It is frequently called from within a hook callback.

### Function Signature
[include/unicorn/unicorn.h:464-471]()
```c
UNICORN_EXPORT
uc_err uc_emu_stop(uc_engine *uc);
```

### Mechanism
Calling `uc_emu_stop` sets `uc->stop_request = true`. The main execution loop in `tcg_cpu_exec` checks this flag and `uc->exit_request`. If set, it breaks out of the loop and returns to the caller of `uc_emu_start`.

Sources: [uc.c:1132-1140](), [qemu/softmmu/cpus.c:89-113]()

## Execution Control Mechanisms

### Timeouts
The `timeout` parameter uses `UC_SECOND_SCALE` (1,000,000) to define microsecond units. Internally, Unicorn uses a timer thread (on non-Windows) or a waitable timer (on Windows) to trigger an exit request once the duration expires.

Sources: [include/unicorn/unicorn.h:91-93](), [uc.c:888-910]()

### Instruction Counting
When `count` is non-zero, Unicorn enables the internal instruction counter. This is integrated with QEMU's `icount` mechanism or handled via a `UC_HOOK_CODE` internal hook that calls `uc_emu_stop` once the limit is reached.

Sources: [uc.c:919-930](), [uc.c:1068-1092](), [qemu/softmmu/cpus.c:35-44]()

### Multiple Exit Points
Using `uc_ctl`, users can define multiple addresses that trigger an emulation stop. This is more flexible than the single `until` parameter in `uc_emu_start`.

- `uc_ctl_exits_enable(uc)`: Enables the multi-exit system.
- `uc_ctl_set_exits(uc, exits, count)`: Provides an array of addresses.

When enabled, Unicorn invalidates the Translation Blocks (TBs) at these addresses and replaces them with code that forces an exit from the JIT loop.

Sources: [uc.c:1186-1215](), [qemu/softmmu/cpus.c:186-204](), [tests/unit/test_ctl.c:102-126]()

## Advanced Control with uc_ctl

The `uc_ctl` API provides deep access to the engine's internal configuration.

### TB Cache and Performance
Translation Blocks are the units of cached JIT code. Users can manually manage these for performance or to handle self-modifying code.

| Function | Purpose |
|----------|---------|
| `uc_ctl_flush_tb` | Clears all cached code. |
| `uc_ctl_request_cache` | Forces the engine to pre-translate a specific address. |
| `uc_ctl_remove_cache` | Evicts code in a specific range from the JIT cache. |

Sources: [include/unicorn/unicorn.h:659-667](), [tests/unit/test_ctl.c:145-176]()

### TLB and Page Size
The Software TLB (Translation Lookaside Buffer) maps guest virtual addresses to host addresses.
- `uc_ctl_set_page_size`: Changes the alignment and granularity of memory operations. This must be done before any memory is mapped.
- `uc_ctl_tlb_mode`: Switches between `UC_TLB_VIRTUAL` (standard) and `UC_TLB_CPU` (arch-specific MMU).

Sources: [qemu/unicorn_common.h:162-173](), [tests/unit/test_ctl.c:180-199](), [qemu/accel/tcg/translate-all.c:167-185]()

## Code Entity Map

| Concept | Code Entity | File |
|---------|-------------|------|
| Execution Loop | `tcg_cpu_exec` | [qemu/softmmu/cpus.c:84]() |
| PC Synchronization | `cpu_get_pc` / `uc_get_pc_t` | [include/uc_priv.h:102]() |
| Stop Flag | `uc->stop_request` | [include/uc_priv.h:351]() |
| Exit Flag | `uc->exit_request` | [include/uc_priv.h:352]() |
| JIT Protection | `jit_write_protect` | [qemu/include/tcg/tcg-apple-jit.h:110]() |
| TB Invalidation | `uc_invalidate_tb` | [include/uc_priv.h:149]() |

Sources: [include/uc_priv.h:1-400](), [qemu/softmmu/cpus.c:1-150]()

---

# Page: Hook System

# Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bindings/dotnet/UnicornEngine/Const/Common.fs](bindings/dotnet/UnicornEngine/Const/Common.fs)
- [bindings/go/unicorn/unicorn_const.go](bindings/go/unicorn/unicorn_const.go)
- [bindings/java/src/main/java/unicorn/UnicornConst.java](bindings/java/src/main/java/unicorn/UnicornConst.java)
- [bindings/pascal/unicorn/UnicornConst.pas](bindings/pascal/unicorn/UnicornConst.pas)
- [bindings/python/unicorn/unicorn_const.py](bindings/python/unicorn/unicorn_const.py)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb)
- [bindings/zig/unicorn/sparc_const.zig](bindings/zig/unicorn/sparc_const.zig)
- [bindings/zig/unicorn/unicorn_const.zig](bindings/zig/unicorn/unicorn_const.zig)
- [docs/COMPILE.md](docs/COMPILE.md)
- [docs/FAQ.md](docs/FAQ.md)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/qemu/log.h](qemu/include/qemu/log.h)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/Makefile](samples/Makefile)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/regress/Makefile](tests/regress/Makefile)
- [tests/regress/map_crash.c](tests/regress/map_crash.c)
- [tests/regress/map_write.c](tests/regress/map_write.c)
- [tests/regress/rw_hookstack.c](tests/regress/rw_hookstack.c)
- [tests/regress/sigill.c](tests/regress/sigill.c)
- [tests/regress/sigill2.c](tests/regress/sigill2.c)
- [tests/regress/sysenter_hook_x86.c](tests/regress/sysenter_hook_x86.c)
- [tests/regress/x86_vex](tests/regress/x86_vex)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



The Hook System is a core component of the Unicorn Engine that allows users to register callback functions for various events occurring during CPU emulation. These hooks enable monitoring and intercepting execution, memory access, and other events, making them essential for debugging, instrumentation, and dynamic analysis.

## Hook Types Overview

```mermaid
graph TD
    subgraph "Hook System Categories"
        HookSystem["Hook System"]
        
        CodeHooks["Code Execution Hooks"]
        MemHooks["Memory Access Hooks"]
        IntrHooks["Interrupt/Syscall Hooks"]
        InsnHooks["Instruction-Specific Hooks"]
        EdgeHooks["Edge Generation Hooks"]
        TlbHooks["TLB Fill Hooks"]
        TCGHooks["TCG Opcode Hooks"]
        
        HookSystem --> CodeHooks
        HookSystem --> MemHooks
        HookSystem --> IntrHooks
        HookSystem --> InsnHooks
        HookSystem --> EdgeHooks
        HookSystem --> TlbHooks
        HookSystem --> TCGHooks
    end
    
    subgraph "Code Execution"
        CodeHooks --> UC_HOOK_CODE["UC_HOOK_CODE<br>Any instruction"]
        CodeHooks --> UC_HOOK_BLOCK["UC_HOOK_BLOCK<br>Basic blocks"]
    end
    
    subgraph "Memory Access"
        MemHooks --> ValidMem["Valid Memory Access<br>UC_HOOK_MEM_READ<br>UC_HOOK_MEM_WRITE<br>UC_HOOK_MEM_FETCH"]
        MemHooks --> InvalidMem["Invalid Memory Access<br>UC_HOOK_MEM_*_UNMAPPED<br>UC_HOOK_MEM_*_PROT"]
        MemHooks --> AfterMem["After Access<br>UC_HOOK_MEM_READ_AFTER"]
    end
    
    subgraph "Specific Events"
        IntrHooks --> UC_HOOK_INTR["UC_HOOK_INTR<br>Interrupts/Syscalls"]
        InsnHooks --> UC_HOOK_INSN["UC_HOOK_INSN<br>Specific instructions"]
        EdgeHooks --> UC_HOOK_EDGE_GENERATED["UC_HOOK_EDGE_GENERATED<br>Translation block edges"]
        TlbHooks --> UC_HOOK_TLB_FILL["UC_HOOK_TLB_FILL<br>TLB miss handling"]
        TCGHooks --> UC_HOOK_TCG_OPCODE["UC_HOOK_TCG_OPCODE<br>TCG opcodes"]
    end
```

Sources: [include/unicorn/unicorn.h:346-392](), [bindings/python/unicorn/unicorn_const.py:95-112](), [bindings/go/unicorn/unicorn_const.go:97-114]()

## Hook Structure and Lifecycle

The hook system is implemented using a set of linked lists for each hook type and a dedicated mechanism for hook lifecycle management.

```mermaid
classDiagram
    class uc_struct {
        +struct list hook[UC_HOOK_MAX]
        +struct list hooks_to_del
        +int hooks_count[UC_HOOK_MAX]
        +bool hook_insert
        +uc_invalidate_tb_t uc_invalidate_tb
    }
    
    class hook {
        +int type
        +int insn
        +int refs
        +int op
        +int op_flags
        +bool to_delete
        +uint64_t begin
        +uint64_t end
        +void* callback
        +void* user_data
        +GHashTable* hooked_regions
    }
    
    class list {
        +list_item* head
        +list_item* tail
    }
    
    class list_item {
        +void* data
        +list_item* next
    }
    
    class HookedRegion {
        +uint64_t start
        +uint64_t length
    }
    
    uc_struct "1" --> "*" list : hook_arrays
    list "1" --> "*" list_item : entries
    list_item --> hook : data_ptr
    hook "1" --> "*" HookedRegion : tracks_in_hash
```

Sources: [include/uc_priv.h:160-173](), [include/uc_priv.h:459-462](), [uc.c:76-112]()

### Internal Hook Management

Unicorn organizes hooks into arrays of linked lists. Key implementation details:

1. **Hook Creation**: When adding a hook with `uc_hook_add()`, a new `struct hook` is allocated and inserted into the appropriate list via `hook_insert` or `hook_append` [uc.c:76-92]().
2. **Reference Counting**: Hooks use an internal `refs` counter [include/uc_priv.h:163](). This allows a single hook structure to be referenced by multiple lists if it handles multiple event types.
3. **Delayed Deletion**: When a hook is removed with `uc_hook_del()`, it is marked as `to_delete` [include/uc_priv.h:166]() and moved to the `hooks_to_del` list. The actual cleanup is performed by `clear_deleted_hooks` [uc.c:34]().
4. **Region Tracking**: Each hook tracks the memory regions it instruments via `hooked_regions` (a `GHashTable`) [include/uc_priv.h:172](). This is used to invalidate Translation Blocks (TBs) when a hook is modified [uc.c:94-100]().

Sources: [uc.c:76-112](), [include/uc_priv.h:160-173]()

## Hook Registration API

### Adding Hooks

The main function to register a hook is `uc_hook_add()` [uc.c:1672]():

```c
uc_err uc_hook_add(uc_engine *uc, uc_hook *hh, int type, void *callback,
                   void *user_data, uint64_t begin, uint64_t end, ...);
```

Parameters:
- `uc`: Unicorn engine instance.
- `hh`: Pointer to store the returned `uc_hook` handle (which is a `size_t` [include/unicorn/unicorn.h:27]()).
- `type`: Hook type bitmask (e.g., `UC_HOOK_CODE | UC_HOOK_BLOCK`).
- `callback`: The C function pointer to invoke.
- `user_data`: Opaque pointer passed back to the callback.
- `begin`, `end`: Address range to hook. If `begin > end`, the hook is global.

Sources: [uc.c:1672-1852](), [include/unicorn/unicorn.h:27]()

### Removing Hooks

```c
uc_err uc_hook_del(uc_engine *uc, uc_hook hh);
```

This function identifies the hook by its handle and prepares it for destruction [uc.c:1854-1889]().

## Callback Function Types

Different hook types require different callback signatures defined in `unicorn.h`:

| Hook Type | Typedef / Signature | Description |
|-----------|-------------------|-------------|
| `UC_HOOK_CODE` / `BLOCK` | `uc_cb_hookcode_t` | `void (*)(uc_engine *uc, uint64_t address, uint32_t size, void *user_data)` [include/unicorn/unicorn.h:206]() |
| `UC_HOOK_MEM_*` (Valid) | `uc_cb_hookmem_t` | `void (*)(uc_engine *uc, uc_mem_type type, uint64_t address, int size, int64_t value, void *user_data)` [include/unicorn/unicorn.h:245]() |
| `UC_HOOK_MEM_*` (Invalid) | `uc_cb_eventmem_t` | `bool (*)(uc_engine *uc, uc_mem_type type, uint64_t address, int size, int64_t value, void *user_data)` [include/unicorn/unicorn.h:225]() |
| `UC_HOOK_INTR` | `uc_cb_hookintr_t` | `void (*)(uc_engine *uc, uint32_t intno, void *user_data)` [include/unicorn/unicorn.h:215]() |
| `UC_HOOK_INSN` | Instruction Specific | Signature depends on the instruction (e.g., `IN/OUT` on x86) [include/unicorn/unicorn.h:265-304]() |

Sources: [include/unicorn/unicorn.h:199-304]()

## Examples

### 1. Code Execution Hook
Traces every instruction executed within a specific range.
```c
static void hook_code(uc_engine *uc, uint64_t address, uint32_t size, void *user_data) {
    // address is the current PC
}
uc_hook_add(uc, &hh, UC_HOOK_CODE, hook_code, NULL, 0x1000, 0x2000);
```

### 2. Invalid Memory Access Hook
Intercepts unmapped memory access to map memory dynamically.
```c
static bool hook_unmapped(uc_engine *uc, uc_mem_type type, uint64_t address, int size, int64_t value, void *user_data) {
    if (type == UC_MEM_READ_UNMAPPED) {
        uc_mem_map(uc, address & ~0xfff, 0x1000, UC_PROT_ALL);
        return true; // Continue emulation
    }
    return false; // Stop emulation
}
```
Sources: [tests/unit/test_x86.c:193-210](), [tests/unit/test_x86.c:113-124]()

## Hook System Internals

### Hook Execution Flow

```mermaid
sequenceDiagram
    participant CPU as "QEMU CPU Loop"
    participant TCG as "TCG Helper"
    participant UC as "uc_struct"
    participant CB as "User Callback"
    
    CPU->>TCG: Executes generated code
    Note over TCG: TCG code includes calls to<br/>Unicorn helpers if hooks exist
    TCG->>UC: Trigger Hook Event
    UC->>UC: Iterate list_item in hook[type]
    UC->>CB: Invoke callback(uc, addr, size, user_data)
    CB-->>UC: Return (optional bool)
    UC-->>TCG: Resume or Stop
    TCG-->>CPU: Continue execution
```

Sources: [uc.c:76-112](), [qemu/unicorn_common.h:188-215]()

### Hook Deletion Flow

Hooks are not deleted immediately to avoid use-after-free during the emulation loop.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "uc_hook_del()"
    participant UC as "uc_struct"
    
    App->>API: Request deletion of handle hh
    API->>UC: Set hook->to_delete = true
    API->>UC: Append hook to hooks_to_del list
    Note over UC: Emulation continues...
    Note over UC: Emulation stops or hits boundary
    UC->>UC: clear_deleted_hooks()
    UC->>UC: Remove from active lists
    UC->>UC: Decrement refs
    opt refs == 0
        UC->>UC: free(hook)
    end
```

Sources: [uc.c:102-112](), [uc.c:34](), [include/uc_priv.h:166]()

## Best Practices

1. **Address Range Specification**: Always specify `begin` and `end` if possible. Global hooks (`begin > end`) incur a higher performance penalty as they must be checked for every instruction/event [uc.c:1672]().
2. **Recursive Emulation**: Unicorn supports nested emulation (up to 64 levels) [include/uc_priv.h:17](). You can call `uc_emu_start` inside a hook, but ensure you manage JIT state correctly via `save_jit_state` [uc.c:40-74]().
3. **Instruction Hooks**: Architecture-specific instruction hooks (like `UC_X86_INS_IN`) require passing the instruction ID as the final argument to `uc_hook_add` [tests/unit/test_x86.c:134-135]().
4. **Memory Hook Return Values**: For `UC_HOOK_MEM_INVALID` hooks, returning `true` allows the engine to retry the access (useful for demand paging), while `false` stops emulation with an error [include/unicorn/unicorn.h:225]().

Sources: [uc.c:40-74](), [include/uc_priv.h:17](), [include/unicorn/unicorn.h:225]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/unicorn/context.go](bindings/go/unicorn/context.go)
- [bindings/go/unicorn/context_test.go](bindings/go/unicorn/context_test.go)
- [bindings/haskell/src/Unicorn/Internal/Hook.chs](bindings/haskell/src/Unicorn/Internal/Hook.chs)
- [bindings/haskell/src/Unicorn/Internal/Unicorn.chs](bindings/haskell/src/Unicorn/Internal/Unicorn.chs)
- [bindings/haskell/src/cbits/unicorn_wrapper.c](bindings/haskell/src/cbits/unicorn_wrapper.c)
- [bindings/haskell/src/include/unicorn_wrapper.h](bindings/haskell/src/include/unicorn_wrapper.h)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/target/arm/arm_ldst.h](qemu/target/arm/arm_ldst.h)
- [qemu/target/arm/cpu.h](qemu/target/arm/cpu.h)
- [qemu/target/arm/helper.c](qemu/target/arm/helper.c)
- [qemu/target/arm/unicorn_arm.c](qemu/target/arm/unicorn_arm.c)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_arm.c](tests/unit/test_arm.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This document covers the Context Management API in Unicorn Engine, which allows saving and restoring CPU and memory state during emulation. This capability enables creating checkpoints, exploring different execution paths, and implementing debugging functionality in applications using Unicorn.

For information about memory management in general, see [Memory Management](#2.2). For information about emulation control flow, see [Emulation Control](#2.4).

## Overview of Context Management

Context Management provides a mechanism to capture the state of the CPU at a specific point during emulation and later restore that state. In Unicorn, a "context" primarily encapsulates the register state and CPU-specific environmental variables.

```mermaid
flowchart TD
    subgraph "Context Management Flow"
        A["uc_context_alloc()"] --> B["uc_context_save()"]
        B --> C["uc_context_restore()"]
        C --> B
        C --> D["uc_context_free()"]
    end

    subgraph "Application Logic"
        E["Emulation Start"] --> A
        C --> F["Continue Emulation"]
        C --> G["Try Alternative Path"]
    end
```

Sources: [include/unicorn/unicorn.h:681-715](), [uc.c:425-450]()

## Context API

The Context Management API consists of four primary functions defined in the core engine.

| Function | Description |
|----------|-------------|
| `uc_context_alloc()` | Allocates memory for a new context object based on the current architecture. |
| `uc_context_save()` | Captures the current state of the CPU into the provided context. |
| `uc_context_restore()` | Restores the CPU state from a previously saved context. |
| `uc_context_free()` | Releases the memory used by a context object. |

### Implementation Entities

The engine handle `uc_struct` (aliased as `uc_engine`) contains pointers to architecture-specific register read/write functions used during context operations.

```mermaid
classDiagram
    class uc_struct {
        +CPUState* cpu
        +reg_read_t reg_read
        +reg_write_t reg_write
        +uc_err errnum
    }
    class uc_context {
        +char data[]
    }
    uc_struct ..> uc_context : saves to / restores from
```

Sources: [include/uc_priv.h:258-300](), [uc.c:425-450]()

## Implementation Detail: `uc_context_save` and `uc_context_restore`

When `uc_context_save` is called, the engine iterates through the registers defined for the specific architecture and copies their values into the `uc_context` buffer. Conversely, `uc_context_restore` writes these values back into the QEMU CPU state.

### Code Entity Mapping

| System Name | Code Entity | File Location |
|-------------|-------------|---------------|
| Save Function | `uc_context_save` | [uc.c:441-446]() |
| Restore Function | `uc_context_restore` | [uc.c:448-453]() |
| Allocation | `uc_context_alloc` | [uc.c:425-434]() |
| Deallocation | `uc_context_free` | [uc.c:436-439]() |
| Internal Context Structure | `struct uc_context` | [uc.c:420-423]() |

```mermaid
sequenceDiagram
    participant App as Application
    participant UC as uc.c (Core)
    participant Arch as unicorn_arm.c / unicorn_x86.c

    App->>UC: uc_context_alloc(uc, &ctx)
    UC->>Arch: (Determines arch size)
    UC-->>App: returns ctx pointer
    App->>UC: uc_context_save(uc, ctx)
    UC->>Arch: reg_read(env, ...) for all regs
    Arch-->>UC: register data
    UC->>UC: memcpy data to ctx->data
    Note over App, UC: Emulation runs...
    App->>UC: uc_context_restore(uc, ctx)
    UC->>Arch: reg_write(env, ...) for all regs
```

Sources: [uc.c:425-453](), [qemu/target/arm/unicorn_arm.c:212-300]()

## Architecture Specifics

Context management is heavily dependent on the architecture initialized during `uc_open`. For instance, in ARM, the context includes core registers (R0-R15), CPSR, and floating-point registers (Q0-Q15/D0-D31).

### ARM Context Example
In ARM, the `reg_read` function in `qemu/target/arm/unicorn_arm.c` handles the logic for extracting values from the `CPUARMState` structure:
- **Core Registers:** Accessed via `env->regs[regid - UC_ARM_REG_R0]` [qemu/target/arm/unicorn_arm.c:218-221]().
- **PC/Thumb Mode:** The PC is retrieved via `arm_get_pc` which combines the address and the thumb bit [qemu/target/arm/unicorn_arm.c:25-29]().

Sources: [qemu/target/arm/unicorn_arm.c:18-29](), [qemu/target/arm/unicorn_arm.c:212-250]()

## Snapshots and Memory State

While `uc_context` focuses on CPU registers, Unicorn also implements a snapshot mechanism for internal state management, particularly for JIT/TCG consistency.

### JIT State Management
On platforms like Apple Silicon, Unicorn manages JIT write protection during state transitions using `save_jit_state` and `restore_jit_state`. This ensures that the engine can safely modify or execute code in the TCG buffer when switching contexts or starting emulation.

```mermaid
flowchart LR
    A["uc_emu_start"] --> B["save_jit_state"]
    B --> C["jit_write_protect(false)"]
    C --> D["Execute Guest Code"]
    D --> E["restore_jit_state"]
    E --> F["jit_write_protect(true)"]
```

Sources: [uc.c:38-74](), [uc.c:247-255]()

## Usage Example (C API)

The following example demonstrates saving a context before an operation and restoring it to undo changes.

```c
uc_context *context;
uint32_t r0 = 0x1234;

// 1. Allocate context
uc_context_alloc(uc, &context);

// 2. Save current state
uc_context_save(uc, context);

// 3. Modify state and run
r0 = 0xdeadbeef;
uc_reg_write(uc, UC_ARM_REG_R0, &r0);
uc_emu_start(uc, ADDRESS, ADDRESS + 4, 0, 0);

// 4. Restore original state
uc_context_restore(uc, context);

// 5. Clean up
uc_context_free(context);
```

Sources: [tests/unit/test_x86.c:42-81](), [include/unicorn/unicorn.h:681-715]()

## Performance Considerations

- **Register-only Contexts:** The standard `uc_context` is lightweight as it only copies register blocks. It does not perform deep copies of memory mappings.
- **Memory Consistency:** Restoring a context does **not** automatically revert changes made to memory via `uc_mem_write` or guest store instructions. Users must manually manage memory snapshots if memory state restoration is required.
- **TCG Invalidation:** Restoring a context that changes the Program Counter (PC) or processor mode (e.g., ARM to Thumb) may trigger a TLB flush or TB invalidation to maintain translation consistency.

Sources: [uc.c:94-100](), [uc.c:840-860](), [qemu/unicorn_common.h:145-150]()

---

# Page: Control Interface (uc_ctl)

# Control Interface (uc_ctl)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/dotnet/UnicornEngine/Const/Common.fs](bindings/dotnet/UnicornEngine/Const/Common.fs)
- [bindings/go/unicorn/unicorn_const.go](bindings/go/unicorn/unicorn_const.go)
- [bindings/java/src/main/java/unicorn/UnicornConst.java](bindings/java/src/main/java/unicorn/UnicornConst.java)
- [bindings/pascal/unicorn/UnicornConst.pas](bindings/pascal/unicorn/UnicornConst.pas)
- [bindings/python/unicorn/unicorn_const.py](bindings/python/unicorn/unicorn_const.py)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb)
- [bindings/zig/unicorn/sparc_const.zig](bindings/zig/unicorn/sparc_const.zig)
- [bindings/zig/unicorn/unicorn_const.zig](bindings/zig/unicorn/unicorn_const.zig)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



The Control Interface (`uc_ctl`) is a powerful API introduced in Unicorn 2.x that provides fine-grained control over various aspects of the Unicorn Engine. This interface serves as a unified mechanism for querying and modifying engine properties, managing CPU models, controlling translation blocks (TB), managing TLB implementations, and configuring emulation behavior.

## Overview

The `uc_ctl` interface follows a design pattern similar to Linux's `ioctl` system call, providing a single entry point for numerous control operations. This approach allows for extending functionality without changing the core API.

```mermaid
classDiagram
    class uc_ctl {
        +uc_ctl(uc_engine *uc, uc_control_type control, ...) uc_err
    }
    
    class uc_control_type {
        <<enumeration>>
        +UC_CTL_UC_MODE
        +UC_CTL_UC_PAGE_SIZE
        +UC_CTL_UC_ARCH
        +UC_CTL_UC_TIMEOUT
        +UC_CTL_UC_USE_EXITS
        +UC_CTL_UC_EXITS_CNT
        +UC_CTL_UC_EXITS
        +UC_CTL_CPU_MODEL
        +UC_CTL_TB_REQUEST_CACHE
        +UC_CTL_TB_REMOVE_CACHE
        +UC_CTL_TB_FLUSH
        +UC_CTL_TLB_FLUSH
        +UC_CTL_TLB_TYPE
        +UC_CTL_TCG_BUFFER_SIZE
        +UC_CTL_CONTEXT_MODE
    }
    
    uc_ctl --> uc_control_type : "uses"
```

Sources: [include/unicorn/unicorn.h:531-593](), [include/unicorn/unicorn.h:762-764]()

## Control Types Structure

The `uc_control_type` encodes multiple pieces of information in a 32-bit value, including the direction of data flow (read/write) and the number of arguments.

```mermaid
graph TD
    subgraph "uc_control_type encoding"
        A["R/W (bits 30-31)"] --- B["NR (bits 26-29)"] --- C["Reserved (bits 16-25)"] --- D["Type (bits 0-15)"]
    end

    A --> A1["UC_CTL_IO_NONE (0)"]
    A --> A2["UC_CTL_IO_WRITE (1)"]
    A --> A3["UC_CTL_IO_READ (2)"]
    A --> A4["UC_CTL_IO_READ_WRITE (3)"]
    
    D --> D1["Actual control type"]
```

Sources: [include/unicorn/unicorn.h:490-500](), [include/unicorn/unicorn.h:504-518]()

## Helper Macros

To simplify usage, Unicorn provides helper macros that wrap `uc_ctl` calls into more readable function-like interfaces. These are defined in the public header and used extensively in samples and tests.

| Macro | Description | Implementation |
|-------|-------------|----------------|
| `uc_ctl_get_mode` | Get current engine mode | `uc_ctl(uc, UC_CTL_READ(UC_CTL_UC_MODE, 1), mode)` |
| `uc_ctl_get_page_size` | Get current page size | `uc_ctl(uc, UC_CTL_READ(UC_CTL_UC_PAGE_SIZE, 1), page_size)` |
| `uc_ctl_set_page_size` | Set page size | `uc_ctl(uc, UC_CTL_WRITE(UC_CTL_UC_PAGE_SIZE, 1), page_size)` |
| `uc_ctl_exits_enable` | Enable multiple exits | `uc_ctl(uc, UC_CTL_WRITE(UC_CTL_UC_USE_EXITS, 1), true)` |
| `uc_ctl_set_cpu_model` | Set CPU model | `uc_ctl(uc, UC_CTL_WRITE(UC_CTL_CPU_MODEL, 1), model)` |

Sources: [include/unicorn/unicorn.h:638-675](), [samples/sample_ctl.c:45-67]()

## Key Features

### Multiple Exits Mechanism

The multiple exits mechanism allows emulation to stop at specified addresses without requiring a separate hook for every exit point. This is particularly useful for shellcode analysis or handling multiple return points in a function.

```mermaid
sequenceDiagram
    participant App as Application
    participant UC as Unicorn Engine (uc.c)
    participant Emulation as Emulation Loop (qemu)
    
    App->>UC: uc_ctl_exits_enable(uc)
    App->>UC: uc_ctl_set_exits(uc, exits, count)
    App->>UC: uc_emu_start(uc, start_addr, 0, ...)
    
    activate Emulation
    
    Note over Emulation: Execute TranslationBlocks
    
    loop For each executed instruction
        Emulation->>UC: Check if PC matches any exit in uc->exits
        alt PC matches exit
            UC-->>App: Return UC_ERR_OK
        end
    end
    
    deactivate Emulation
```

Sources: [include/unicorn/unicorn.h:597-636](), [tests/unit/test_ctl.c:92-126](), [samples/sample_ctl.c:82-177]()

### Translation Block (TB) Cache Management

The control interface provides functions to manage the translation block cache. Users can manually request the generation of a TB (pre-caching), remove specific blocks, or flush the entire cache.

```mermaid
graph TD
    subgraph "TB Cache Management"
        A["Application"] --> B["uc_ctl_request_cache"]
        A --> C["uc_ctl_remove_cache"]
        A --> D["uc_ctl_flush_tb"]
        
        B --> E["TCG code_gen_buffer"]
        C --> E
        D --> E
    end
    
    E --> F["JIT Execution"]
```

Sources: [include/unicorn/unicorn.h:569-576](), [tests/unit/test_ctl.c:145-176](), [samples/sample_ctl.c:196-273]()

## Common Use Cases

### Setting CPU Model
Changing the CPU model allows enabling specific instruction sets (like AVX for x86) or features (like different Cortex-M profiles for ARM).

```c
// Example: Switching to Cortex-M7 for ARM
OK(uc_open(UC_ARCH_ARM, UC_MODE_THUMB, &uc));
OK(uc_ctl_set_cpu_model(uc, UC_CPU_ARM_CORTEX_M7));
```
Sources: [tests/unit/test_ctl.c:227-234]()

### TLB Management
Unicorn allows switching between different TLB (Translation Lookaside Buffer) modes. `UC_TLB_VIRTUAL` uses Unicorn's internal mapping logic, while `UC_TLB_CPU` relies on the emulated CPU's native TLB logic.

```c
// Set TLB type and flush to ensure consistency
OK(uc_ctl_set_tlb_mode(uc, UC_TLB_VIRTUAL));
OK(uc_ctl_flush_tlb(uc));
```
Sources: [tests/unit/test_ctl.c:340-379](), [qemu/unicorn_common.h:162-173]()

## Implementation Details

The `uc_ctl` function is implemented in `uc.c`. It acts as a dispatcher that updates the internal `uc_struct` or calls into QEMU-specific subsystems like TCG.

### Internal Data Flow
When `uc_ctl` is called with `UC_CTL_UC_PAGE_SIZE`, it updates `uc->target_page_size`. If called with `UC_CTL_TB_FLUSH`, it triggers `uc->tcg_flush_tlb(uc)`.

```mermaid
graph LR
    subgraph "uc.c Dispatcher"
        CTL["uc_ctl()"] --> PAGE["Update uc->target_page_size"]
        CTL --> TCG["Update uc->tcg_ctx.code_gen_buffer_size"]
        CTL --> EXITS["Populate uc->exits array"]
        CTL --> CPU["Call uc_init_cpu() with new model"]
    end
    
    subgraph "uc_priv.h / uc_struct"
        UC["uc_engine handle"]
    end
    
    PAGE --> UC
    EXITS --> UC
    TCG --> UC
```

Sources: [uc.c:1-100](), [include/uc_priv.h:145-159](), [qemu/unicorn_common.h:188-215]()

## Performance Considerations

1.  **TB Cache**: Manually pre-caching blocks using `UC_CTL_TB_REQUEST_CACHE` can eliminate JIT compilation pauses during time-critical emulation.
2.  **TCG Buffer Size**: For very large binaries, increasing the TCG buffer size via `UC_CTL_TCG_BUFFER_SIZE` prevents frequent cache flushes.
3.  **Page Size**: Modifying page size via `UC_CTL_UC_PAGE_SIZE` must be done before memory is mapped. Smaller page sizes increase granularity but can increase the overhead of the internal memory tree.

Sources: [tests/unit/test_ctl.c:141-176](), [include/unicorn/unicorn.h:584-586]()

## Error Handling

`uc_ctl` returns `UC_ERR_ARG` if an invalid control type or invalid argument (such as a null pointer for a read operation) is provided. It returns `UC_ERR_NOMEM` if allocating internal structures (like the exits list) fails.

Sources: [include/unicorn/unicorn.h:164-196](), [uc.c:139-195]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qemu/aarch64.h](qemu/aarch64.h)
- [qemu/arm.h](qemu/arm.h)
- [qemu/m68k.h](qemu/m68k.h)
- [qemu/mips.h](qemu/mips.h)
- [qemu/mips64.h](qemu/mips64.h)
- [qemu/mips64el.h](qemu/mips64el.h)
- [qemu/mipsel.h](qemu/mipsel.h)
- [qemu/sparc.h](qemu/sparc.h)
- [qemu/sparc64.h](qemu/sparc64.h)
- [qemu/target/arm/cpu.c](qemu/target/arm/cpu.c)
- [qemu/target/arm/cpu64.c](qemu/target/arm/cpu64.c)
- [qemu/target/i386/cpu.c](qemu/target/i386/cpu.c)
- [qemu/target/m68k/cpu.c](qemu/target/m68k/cpu.c)
- [qemu/target/mips/cpu.c](qemu/target/mips/cpu.c)
- [qemu/target/ppc/translate_init.inc.c](qemu/target/ppc/translate_init.inc.c)
- [qemu/target/riscv/cpu.c](qemu/target/riscv/cpu.c)
- [qemu/target/s390x/cpu.c](qemu/target/s390x/cpu.c)
- [qemu/target/sparc/cpu.c](qemu/target/sparc/cpu.c)
- [qemu/target/sparc/cpu.h](qemu/target/sparc/cpu.h)
- [qemu/target/tricore/cpu.c](qemu/target/tricore/cpu.c)
- [qemu/x86_64.h](qemu/x86_64.h)
- [tests/regress/mips64.py](tests/regress/mips64.py)

</details>



This page provides an overview of the CPU architectures supported by Unicorn Engine, explaining how they are implemented and how to use different architectures in your emulation tasks. For information about specific architecture interfaces, see the respective architecture-specific pages.

## Supported Architectures

Unicorn Engine supports a wide range of CPU architectures through its modular design, allowing you to emulate various hardware platforms.

```mermaid
graph TB
    subgraph "Unicorn Core"
        UnicornAPI["Unicorn API"]
        MemMgmt["Memory Management"]
        EmuCtrl["Emulation Control"]
        HookSys["Hook System"]
    end
    
    subgraph "Architecture Implementation"
        ARM["ARM/ARM64<br>(target/arm/cpu.c)"]
        X86["x86/x86_64<br>(target/i386/cpu.c)"]
        MIPS["MIPS<br>(target/mips/cpu.c)"]
        RISCV["RISC-V<br>(target/riscv/cpu.c)"]
        PPC["PowerPC<br>(target/ppc/translate_init.inc.c)"]
        SPARC["SPARC<br>(target/sparc/cpu.c)"]
        M68K["M68K<br>(target/m68k/cpu.c)"]
        TRICORE["TriCore<br>(target/tricore/cpu.c)"]
        S390X["S390X<br>(target/s390x/cpu.c)"]
    end
    
    UnicornAPI --> ARM
    UnicornAPI --> X86
    UnicornAPI --> MIPS
    UnicornAPI --> RISCV
    UnicornAPI --> PPC
    UnicornAPI --> SPARC
    UnicornAPI --> M68K
    UnicornAPI --> TRICORE
    UnicornAPI --> S390X
```

Sources: [qemu/target/arm/cpu.c:21-41](), [qemu/target/i386/cpu.c:1-50](), [qemu/target/mips/cpu.c:1-50](), [qemu/target/riscv/cpu.c:1-40](), [qemu/target/ppc/translate_init.inc.c:1-30](), [qemu/target/sparc/cpu.c:1-30](), [qemu/target/m68k/cpu.c:1-20](), [qemu/target/tricore/cpu.c:1-30](), [qemu/target/s390x/cpu.c:1-20]()

The following table summarizes the key characteristics of each supported architecture family:

| Architecture | Word Size | Endianness | Mode Constants | Child Page |
|--------------|-----------|------------|----------------|------------|
| x86 / x86_64 | 16/32/64-bit | Little | `UC_MODE_16`, `UC_MODE_32`, `UC_MODE_64` | [x86/x86_64 Architecture](#3.1) |
| ARM / ARM64 | 32/64-bit | Little/Big | `UC_MODE_ARM`, `UC_MODE_THUMB`, `UC_MODE_MCLASS` | [ARM/ARM64 Architecture](#3.2) |
| MIPS | 32/64-bit | Little/Big | `UC_MODE_MIPS32`, `UC_MODE_MIPS64` | [MIPS Architecture](#3.3) |
| Other (RISC-V, PPC, etc.) | Varies | Varies | `UC_MODE_RISCV32`, `UC_MODE_PPC64`, etc. | [Other Architectures](#3.4) |

Sources: [qemu/arm.h:11-16](), [qemu/x86_64.h:11-16](), [qemu/mips.h:11-16](), [qemu/m68k.h:11-16]()

## Architecture Implementation Pattern

Each architecture in Unicorn Engine follows a common implementation pattern. Unicorn uses an "Autogen" header system to map generic engine functions to architecture-specific implementations via the `UNICORN_ARCH_POSTFIX` macro.

```mermaid
graph LR
    subgraph "Symbol Mapping (Autogen)"
        UC_INIT["uc_init"] -- "Maps to" --> UC_INIT_ARCH["uc_init_x86_64"]
        REG_READ["reg_read"] -- "Maps to" --> REG_READ_ARCH["reg_read_arm"]
        REG_WRITE["reg_write"] -- "Maps to" --> REG_WRITE_ARCH["reg_write_mips"]
    end

    subgraph "Target Entities"
        UC_INIT_ARCH --> CPU_STATE["CPUState / CPUPPCState"]
        REG_READ_ARCH --> ENV["CPUArchState (env)"]
    end
```

Sources: [qemu/x86_64.h:5-11](), [qemu/arm.h:5-11](), [qemu/mips64.h:5-11](), [qemu/target/arm/cpu.c:31-41]()

Key components of each architecture implementation:

1. **CPU Initialization**: Logic found in `<arch>_cpu_reset` functions initializes the `env` structure. [qemu/target/arm/cpu.c:150-160]()
2. **Program Counter Management**: Handled by `<arch>_cpu_set_pc`. [qemu/target/arm/cpu.c:29-41]()
3. **Register Operations**: `reg_read` and `reg_write` macros map to target-specific accessors that manipulate the `env` state. [qemu/aarch64.h:9-10]()

## CPU Model Selection

Most architectures support multiple CPU models. You can select a specific CPU model using `uc_ctl_set_cpu_model()`. This influences feature flags like `ARM_FEATURE_V8` or `ARM_FEATURE_M`.

Example of CPU feature checking in ARM:
```c
if (arm_feature(env, ARM_FEATURE_AARCH64)) {
    env->aarch64 = 1;
    // ...
}
```
Sources: [qemu/target/arm/cpu.c:176-188](), [qemu/target/ppc/translate_init.inc.c:23-28]()

## Summary of Architectures

### x86/x86_64 Architecture
Supports 16, 32, and 64-bit modes. Includes complex features like segmentation, MSRs, and advanced instruction sets (AVX/SSE).
For details, see [x86/x86_64 Architecture](#3.1).
Sources: [qemu/x86_64.h:1-25]()

### ARM/ARM64 Architecture
Covers AArch32 (ARM/Thumb/Cortex-M) and AArch64. Includes VFP/Neon and system control coprocessors (CP15).
For details, see [ARM/ARM64 Architecture](#3.2).
Sources: [qemu/arm.h:1-25](), [qemu/target/arm/cpu.c:195-210]()

### MIPS Architecture
Supports MIPS32 and MIPS64 with both Little-Endian (`mipsel`) and Big-Endian (`mips`) variants.
For details, see [MIPS Architecture](#3.3).
Sources: [qemu/mips.h:1-10](), [qemu/mipsel.h:1-10](), [qemu/mips64el.h:1-10]()

### Other Architectures
Unicorn also provides support for:
- **PowerPC**: 32/64-bit variants with Special Purpose Registers (SPR). [qemu/target/ppc/translate_init.inc.c:44-65]()
- **SPARC**: SPARC32 and SPARC64. [qemu/sparc64.h:1-10]()
- **RISC-V**: RV32 and RV64. [qemu/target/riscv/cpu.c:1-20]()
- **M68K, S390X, TriCore**: Specialized architectures for embedded and mainframe emulation. [qemu/m68k.h:1-10](), [qemu/target/s390x/cpu.c:1-10]()

For details, see [Other Architectures](#3.4).

---

# Page: x86/x86_64 Architecture

# x86/x86_64 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/unicorn/m68k.h](include/unicorn/m68k.h)
- [include/unicorn/platform.h](include/unicorn/platform.h)
- [include/unicorn/ppc.h](include/unicorn/ppc.h)
- [include/unicorn/sparc.h](include/unicorn/sparc.h)
- [include/unicorn/x86.h](include/unicorn/x86.h)
- [qemu/accel/tcg/translator.c](qemu/accel/tcg/translator.c)
- [qemu/include/exec/ioport.h](qemu/include/exec/ioport.h)
- [qemu/include/qemu/compiler.h](qemu/include/qemu/compiler.h)
- [qemu/include/qemu/host-utils.h](qemu/include/qemu/host-utils.h)
- [qemu/softmmu/ioport.c](qemu/softmmu/ioport.c)
- [qemu/softmmu/unicorn_vtlb.c](qemu/softmmu/unicorn_vtlb.c)
- [qemu/target/arm/op_helper.c](qemu/target/arm/op_helper.c)
- [qemu/target/arm/translate-a64.c](qemu/target/arm/translate-a64.c)
- [qemu/target/arm/translate.c](qemu/target/arm/translate.c)
- [qemu/target/i386/cpu.h](qemu/target/i386/cpu.h)
- [qemu/target/i386/misc_helper.c](qemu/target/i386/misc_helper.c)
- [qemu/target/i386/seg_helper.c](qemu/target/i386/seg_helper.c)
- [qemu/target/i386/translate.c](qemu/target/i386/translate.c)
- [qemu/target/i386/unicorn.c](qemu/target/i386/unicorn.c)
- [qemu/target/m68k/translate.c](qemu/target/m68k/translate.c)
- [qemu/target/m68k/unicorn.c](qemu/target/m68k/unicorn.c)
- [qemu/target/mips/translate.c](qemu/target/mips/translate.c)
- [qemu/target/ppc/cpu.h](qemu/target/ppc/cpu.h)
- [qemu/target/ppc/translate.c](qemu/target/ppc/translate.c)
- [qemu/target/ppc/unicorn.c](qemu/target/ppc/unicorn.c)
- [qemu/target/riscv/translate.c](qemu/target/riscv/translate.c)
- [qemu/target/riscv/unicorn.c](qemu/target/riscv/unicorn.c)
- [qemu/target/sparc/translate.c](qemu/target/sparc/translate.c)
- [qemu/target/tricore/unicorn.c](qemu/target/tricore/unicorn.c)
- [tests/unit/test_ppc.c](tests/unit/test_ppc.c)

</details>



This page documents the x86 and x86_64 architecture support in Unicorn Engine, covering register systems, execution modes, CPU models, and special features like CPUID and MSR handling.

## Architecture Overview

Unicorn supports both 32-bit (x86) and 64-bit (x86_64) architecture emulation, leveraging QEMU's TCG (Tiny Code Generator) for instruction translation. The emulation implements the standard x86 instruction set along with modern extensions like MMX, SSE, AVX, and AVX-512.

```mermaid
graph TD
    subgraph "x86/x86_64 Emulation Components"
        RegSystem["Register System"]
        ExecMode["Execution Modes<br>16/32/64-bit"]
        CPUModel["CPU Models"]
        Extensions["Instruction Extensions<br>MMX/SSE/AVX/AVX-512"]
        MMR["Memory Management Registers<br>GDTR/LDTR/IDTR/TR"]
        MSR["Model-Specific Registers"]
    end

    RegSystem --> GenRegs["General Purpose Registers<br>EAX/RAX, EBX/RBX, etc."]
    RegSystem --> SegRegs["Segment Registers<br>CS, DS, ES, FS, GS, SS"]
    RegSystem --> CtrlRegs["Control Registers<br>CR0-CR8"]
    RegSystem --> DbgRegs["Debug Registers<br>DR0-DR7"]
    RegSystem --> FPRegs["Floating Point Registers<br>FP0-FP7, XMM, YMM, ZMM"]
    RegSystem --> FlagRegs["Flag Registers<br>EFLAGS/RFLAGS"]
    
    CPUModel --> Intel["Intel CPUs<br>UC_CPU_X86_PENTIUM<br>UC_CPU_X86_CORE2DUO<br>UC_CPU_X86_SKYLAKE_CLIENT"]
    CPUModel --> AMD["AMD CPUs<br>UC_CPU_X86_PHENOM<br>UC_CPU_X86_EPYC"]
```

Sources: [qemu/target/i386/unicorn.c:1-100](), [include/unicorn/x86.h:17-58]()

## Execution Modes

Unicorn Engine supports three primary execution modes for x86/x86_64, which significantly impact how the `uc_engine` handles register initialization and program counter calculations.

| Mode | Description | Architecture Flag | Implementation Details |
|------|-------------|-------------------|------------------------|
| 16-bit | Real mode/16-bit | `UC_MODE_16` | PC calculated as `CS.selector * 16 + EIP`. `CR0` is initialized to 0. |
| 32-bit | Protected mode | `UC_MODE_32` | `HF_CS32_MASK` and `HF_SS32_MASK` flags set. `CR0_PE_MASK` enabled. |
| 64-bit | Long mode | `UC_MODE_64` | `HF_LMA_MASK` and `MSR_EFER_LMA` set. `CPUID_EXT2_LM` feature enabled. |

### PC Calculation Logic
In `qemu/target/i386/unicorn.c`, the functions `x86_set_pc` and `x86_get_pc` handle the translation between linear addresses and the internal `EIP` register based on the current mode.

```mermaid
graph LR
    subgraph "PC Handling Space"
        API["uc_reg_read(UC_X86_REG_PC)"]
        SET["uc_reg_write(UC_X86_REG_PC)"]
    end

    subgraph "Code Entity Space"
        FUNC_GET["x86_get_pc"]
        FUNC_SET["x86_set_pc"]
        ENV["CPUX86State->eip"]
        CS["CPUX86State->segs[R_CS]"]
    end

    API --> FUNC_GET
    SET --> FUNC_SET
    FUNC_GET --> |"if UC_MODE_16"| CS
    FUNC_GET --> ENV
    FUNC_SET --> ENV
```

Sources: [qemu/target/i386/unicorn.c:27-44](), [qemu/target/i386/unicorn.c:139-172]()

## Register System

The x86 architecture implementation provides exhaustive access to the CPU state through the `uc_reg_read` and `uc_reg_write` APIs.

### Memory Management Registers (MMR)
Unicorn allows direct manipulation of system tables via the `uc_x86_mmr` structure. This is critical for emulating OS-level code that relies on the GDT or IDT.

```c
typedef struct uc_x86_mmr {
    uint16_t selector; /* not used by GDTR and IDTR */
    uint64_t base;     /* handle 32 or 64 bit CPUs */
    uint32_t limit;
    uint32_t flags;    /* not used by GDTR and IDTR */
} uc_x86_mmr;
```

These are accessed using `UC_X86_REG_GDTR`, `UC_X86_REG_IDTR`, `UC_X86_REG_LDTR`, and `UC_X86_REG_TR`.

Sources: [include/unicorn/x86.h:62-67](), [qemu/target/i386/unicorn.c:562-585]()

### Model-Specific Registers (MSR)
MSRs are handled via a specialized interface in Unicorn to bridge the gap between QEMU's internal `helper_rdmsr`/`helper_wrmsr` and the Unicorn API.

```mermaid
sequenceDiagram
    participant API as uc_reg_read(UC_X86_REG_MSR)
    participant UC as x86_msr_read
    participant ENV as CPUX86State
    participant QEMU as helper_rdmsr

    API->>UC: Pass uc_x86_msr struct
    UC->>ENV: Save original EAX, ECX, EDX
    UC->>ENV: Set ECX = msr->rid
    UC->>QEMU: Call QEMU internal helper
    QEMU->>ENV: Populate EAX:EDX with MSR value
    UC->>API: Copy EAX:EDX to msr->value
    UC->>ENV: Restore original registers
```

Sources: [include/unicorn/x86.h:71-74](), [qemu/target/i386/unicorn.c:196-235]()

### Floating Point and SIMD
Unicorn supports the full range of x86 vector registers. The `reg_reset` function in `qemu/target/i386/unicorn.c` ensures these are zeroed during engine initialization.
- **FPU**: `env->fpregs` (ST0-ST7).
- **SSE/AVX**: `env->xmm_regs`, `env->ymmh_regs`.
- **AVX-512**: `env->opmask_regs`, `env->zmmh_regs`, and `env->hi16_zmm_regs` (for x86_64).

Sources: [qemu/target/i386/unicorn.c:85-134](), [include/unicorn/x86.h:152-287]()

## CPU Models

Unicorn supports a vast array of CPU models, defined in `uc_cpu_x86`. Selecting a model via `uc_ctl` or during `uc_open` influences the features available in the `env->features` bitmap, which in turn affects instruction decoding in `qemu/target/i386/translate.c`.

| Manufacturer | Notable Models |
|--------------|----------------|
| **Intel** | `UC_CPU_X86_486`, `UC_CPU_X86_PENTIUM3`, `UC_CPU_X86_CORE2DUO`, `UC_CPU_X86_SKYLAKE_SERVER`, `UC_CPU_X86_ICELAKE_CLIENT` |
| **AMD** | `UC_CPU_X86_ATHLON`, `UC_CPU_X86_PHENOM`, `UC_CPU_X86_OPTERON_G1-G5`, `UC_CPU_X86_EPYC_ROME` |
| **QEMU** | `UC_CPU_X86_QEMU32`, `UC_CPU_X86_QEMU64` |

Sources: [include/unicorn/x86.h:17-58](), [qemu/target/i386/unicorn.c:65]()

## Special Instructions and Hooks

### CPUID Interception
The `CPUID` instruction is handled in `qemu/target/i386/misc_helper.c`. Unicorn inserts a hook check before the standard QEMU `cpu_x86_cpuid` logic. If a `UC_HOOK_INSN` for `UC_X86_INS_CPUID` is registered, the callback can override the results or skip the instruction entirely.

Sources: [qemu/target/i386/misc_helper.c:106-148](), [include/unicorn/x86.h:80-86]()

### Segmentation Helpers
For 16-bit mode and protected mode transitions, Unicorn uses `load_seg_16_helper` and `cpu_x86_load_seg_cache` to manually update the hidden segment cache (base, limit, and flags) which TCG uses for address translation.

Sources: [qemu/target/i386/unicorn.c:15-19](), [qemu/target/i386/unicorn.c:147-155]()

### I/O Port Emulation
Instructions like `IN` and `OUT` are routed through TCG helpers `helper_inb/w/l` and `helper_outb/w/l`. These call back into Unicorn's core I/O handling logic, which triggers `UC_HOOK_INSN` for I/O if registered.

Sources: [qemu/target/i386/misc_helper.c:30-94]()

---

# Page: ARM/ARM64 Architecture

# ARM/ARM64 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/unicorn/arm.h](include/unicorn/arm.h)
- [include/unicorn/arm64.h](include/unicorn/arm64.h)
- [qemu/softmmu/memory.c](qemu/softmmu/memory.c)
- [qemu/target/arm/arm_ldst.h](qemu/target/arm/arm_ldst.h)
- [qemu/target/arm/cpu.c](qemu/target/arm/cpu.c)
- [qemu/target/arm/cpu.h](qemu/target/arm/cpu.h)
- [qemu/target/arm/cpu64.c](qemu/target/arm/cpu64.c)
- [qemu/target/arm/helper.c](qemu/target/arm/helper.c)
- [qemu/target/arm/unicorn_aarch64.c](qemu/target/arm/unicorn_aarch64.c)
- [qemu/target/arm/unicorn_arm.c](qemu/target/arm/unicorn_arm.c)
- [qemu/target/i386/cpu.c](qemu/target/i386/cpu.c)
- [qemu/target/m68k/cpu.c](qemu/target/m68k/cpu.c)
- [qemu/target/mips/cpu.c](qemu/target/mips/cpu.c)
- [qemu/target/ppc/translate_init.inc.c](qemu/target/ppc/translate_init.inc.c)
- [qemu/target/riscv/cpu.c](qemu/target/riscv/cpu.c)
- [qemu/target/s390x/cpu.c](qemu/target/s390x/cpu.c)
- [qemu/target/sparc/cpu.c](qemu/target/sparc/cpu.c)
- [qemu/target/sparc/cpu.h](qemu/target/sparc/cpu.h)
- [qemu/target/tricore/cpu.c](qemu/target/tricore/cpu.c)
- [tests/regress/mips64.py](tests/regress/mips64.py)
- [tests/unit/test_arm.c](tests/unit/test_arm.c)
- [tests/unit/test_arm64.c](tests/unit/test_arm64.c)
- [tests/unit/test_riscv.c](tests/unit/test_riscv.c)

</details>



This document provides a technical overview of ARM and ARM64 architecture support in Unicorn Engine. It covers implementation details, supported features, and explains how ARM/ARM64 CPU emulation is implemented within the codebase. For general usage of these architectures with Unicorn Engine's API, see [Core API]().

## Architecture Overview

Unicorn Engine supports both 32-bit ARM (ARMv7 and earlier) and 64-bit ARM (ARMv8 and later, also known as AArch64 or ARM64) architectures. The implementation is based on QEMU's ARM translation code, with modifications to support Unicorn's emulation model.

```mermaid
flowchart TD
    subgraph "ARM Architecture Support"
        ARM["ARM (32-bit)"]
        ARM64["ARM64 (64-bit)"]
        
        ARM --> THUMB["Thumb Mode"]
        ARM --> THUMB2["Thumb-2 Mode"]
        ARM --> ARM_MODE["ARM Mode"]
        
        ARM64 --> A64["A64 Instruction Set"]
        
        THUMB -.- MClass["Cortex-M Profile"]
        THUMB2 -.- AClass["Cortex-A Profile"]
        ARM_MODE -.- AClass
        ARM_MODE -.- RClass["Cortex-R Profile"]
        
        A64 -.- ARM64_CPU["Cortex-A5x/A7x"]
    end
    
    subgraph "Execution Modes"
        USER["User Mode"]
        SVC["Supervisor Mode"]
        ABT["Abort Mode"]
        UND["Undefined Mode"]
        IRQ["IRQ Mode"]
        FIQ["FIQ Mode"]
        MON["Monitor Mode"]
        HYP["Hypervisor Mode"]
        
        ARM --> USER
        ARM --> SVC
        ARM --> ABT
        ARM --> UND
        ARM --> IRQ
        ARM --> FIQ
        ARM --> MON
        ARM --> HYP
        
        ARM64 --> EL0["Exception Level 0"]
        ARM64 --> EL1["Exception Level 1"]
        ARM64 --> EL2["Exception Level 2"]
        ARM64 --> EL3["Exception Level 3"]
    end
```

Sources: [qemu/target/arm/cpu.h:1-100](), [qemu/target/arm/cpu.c:150-202]()

## CPU Models and Features

Unicorn Engine supports multiple ARM and ARM64 CPU models, each with specific features. The CPU model can be set after initialization using the `uc_ctl_set_cpu_model()` function.

### Supported ARM CPU Models

| Constant | Description |
|----------|-------------|
| `UC_CPU_ARM_926` | ARM926EJ-S |
| `UC_CPU_ARM_CORTEX_M0` | Cortex-M0 |
| `UC_CPU_ARM_CORTEX_M3` | Cortex-M3 |
| `UC_CPU_ARM_CORTEX_M4` | Cortex-M4 |
| `UC_CPU_ARM_CORTEX_M7` | Cortex-M7 |
| `UC_CPU_ARM_CORTEX_A8` | Cortex-A8 |
| `UC_CPU_ARM_CORTEX_A15` | Cortex-A15 |
| `UC_CPU_ARM_MAX` | Maximum CPU model value |

### Supported ARM64 CPU Models

| Constant | Description |
|----------|-------------|
| `UC_CPU_ARM64_A57` | Cortex-A57 |
| `UC_CPU_ARM64_A53` | Cortex-A53 |
| `UC_CPU_ARM64_A72` | Cortex-A72 |
| `UC_CPU_ARM64_MAX` | Maximum CPU model value (includes all features) |

Sources: [include/unicorn/arm.h:19-56](), [include/unicorn/arm64.h:19-26]()

## Instruction Set Translation

Unicorn translates ARM and ARM64 instructions to an intermediate representation (TCG ops) for execution.

### ARM/ARM64 Translation Logic
The translation logic is split between 32-bit and 64-bit components. For 32-bit ARM, the `thumb` flag in the `CPUARMState` structure determines whether the decoder treats bytes as ARM or Thumb instructions [qemu/target/arm/unicorn_arm.c:18-23]().

```mermaid
flowchart TD
    subgraph "ARM/ARM64 Translation Logic"
        direction LR
        UC["uc_engine"] --> CPU["ARMCPU"]
        CPU --> ENV["CPUARMState"]
        ENV --> PC_VAL["pc / regs[15]"]
        ENV --> THUMB_BIT["thumb (bool)"]
        
        THUMB_BIT --> |"1"| T_DEC["Thumb Decoder"]
        THUMB_BIT --> |"0"| A_DEC["ARM Decoder"]
    end
    
    subgraph "Code Entities"
        CPU_INIT["cpu_arm_init"]
        A64_INIT["cpu_aarch64_init"]
        SET_PC["arm_set_pc / arm64_set_pc"]
    end
    
    CPU_INIT -.-> CPU
    A64_INIT -.-> CPU
    SET_PC -.-> ENV
```

Sources: [qemu/target/arm/unicorn_arm.c:18-30](), [qemu/target/arm/unicorn_aarch64.c:16-24]()

## Register Organization

### ARM (32-bit) Registers
ARM mode provides 16 general-purpose registers (`regs[0-15]`). In Unicorn, these are mapped to `UC_ARM_REG_R0` through `UC_ARM_REG_PC` [include/unicorn/arm.h:139-151]().
- **R13**: Stack Pointer (SP)
- **R14**: Link Register (LR)
- **R15**: Program Counter (PC). In 32-bit mode, the PC is handled specifically to account for the Thumb bit [qemu/target/arm/unicorn_arm.c:20-22]().

### ARM64 (64-bit) Registers
- **X0-X30**: 64-bit general-purpose registers [include/unicorn/arm64.h:241-270]().
- **V0-V31**: 128-bit vector registers [include/unicorn/arm64.h:271-302]().
- **SP**: 64-bit stack pointer (stored in `env->sp_el`) [qemu/target/arm/unicorn_aarch64.c:181-183]().

Sources: [qemu/target/arm/unicorn_arm.c:211-240](), [qemu/target/arm/unicorn_aarch64.c:142-194]()

## M-Profile (Cortex-M) and Thumb Mode

Unicorn provides deep support for Cortex-M profiles. This includes specialized handling of the `XPSR` (Program Status Register) and system control registers via helpers like `v7m_mrs_xpsr` [qemu/target/arm/unicorn_arm.c:112-132]().

### Thumb Transitions
Transitions are handled by the PC alignment. Setting the LSB of the address passed to `uc_emu_start` or `uc_reg_write(PC)` triggers Thumb mode [tests/unit/test_arm.c:47](). Internally, `arm_set_pc` strips the LSB for `regs[15]` and sets `env->thumb = address & 1` [qemu/target/arm/unicorn_arm.c:21-22]().

Sources: [qemu/target/arm/unicorn_arm.c:18-29](), [tests/unit/test_arm.c:203-220]()

## Coprocessor and System Registers

### ARM Coprocessor Access
Coprocessor registers are accessed via the `uc_arm_cp_reg` structure [include/unicorn/arm.h:60-69](). Unicorn uses `read_raw_cp_reg` and `write_raw_cp_reg` to interact with QEMU's internal coprocessor hash table (`cpu->cp_regs`) [qemu/target/arm/unicorn_arm.c:159-209]().

### ARM64 System Registers
System registers (like `SCTLR_EL1` or `TPIDR_EL0`) are accessed using `uc_arm64_cp_reg` [include/unicorn/arm64.h:30-37](). The engine uses `ENCODE_AA64_CP_REG` to look up the correct register info [qemu/target/arm/unicorn_aarch64.c:99-139]().

Sources: [qemu/target/arm/unicorn_arm.c:159-209](), [qemu/target/arm/unicorn_aarch64.c:99-139]()

## Context Serialization

Context saving and restoring for ARM/ARM64 involves capturing the `CPUARMState`. 
- **ARM**: Includes `regs[16]`, `cpsr`, and VFP state (`vfp.zregs`).
- **ARM64**: Includes `xregs[31]`, `pc`, `pstate`, and the full SIMD/FP state.

Unicorn also flushes the TLB during major state changes to ensure memory consistency [qemu/softmmu/memory.c:58-60]().

```mermaid
flowchart TD
    subgraph "State Serialization"
        direction TB
        SAVE["uc_context_save"] --> CAPTURE["Capture CPUARMState"]
        CAPTURE --> REGS["General Purpose Regs"]
        CAPTURE --> SYS["System/CP Regs"]
        CAPTURE --> VFP["VFP/Neon State"]
        
        RESTORE["uc_context_restore"] --> APPLY["Apply to CPUARMState"]
        APPLY --> TLB["tlb_flush"]
    end
```

Sources: [qemu/target/arm/unicorn_arm.c:31-94](), [qemu/softmmu/memory.c:45-63]()

## Usage Examples

### ARM Thumb Subtraction
```c
uc_engine *uc;
char code[] = "\x83\xb0"; // sub sp, #0xc
int r_sp = 0x1234;

uc_open(UC_ARCH_ARM, UC_MODE_THUMB, &uc);
uc_reg_write(uc, UC_ARM_REG_SP, &r_sp);
// PC LSB set to 1 for Thumb
uc_emu_start(uc, code_start | 1, code_start + sizeof(code), 0, 0);
```
Sources: [tests/unit/test_arm.c:37-53]()

### ARM64 System Register Read (SCTLR_EL1)
```c
uc_arm64_cp_reg reg;
reg.crn = 1; reg.crm = 0; reg.op0 = 0b11; reg.op1 = 0; reg.op2 = 0;
uc_reg_read(uc, UC_ARM64_REG_CP_REG, &reg);
// reg.val now contains SCTLR_EL1 value
```
Sources: [tests/unit/test_arm64.c:146-165]()

---

# Page: MIPS Architecture

# MIPS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/unicorn/mips.h](include/unicorn/mips.h)
- [qemu/accel/tcg/translator.c](qemu/accel/tcg/translator.c)
- [qemu/target/arm/translate-a64.c](qemu/target/arm/translate-a64.c)
- [qemu/target/arm/translate.c](qemu/target/arm/translate.c)
- [qemu/target/i386/translate.c](qemu/target/i386/translate.c)
- [qemu/target/m68k/translate.c](qemu/target/m68k/translate.c)
- [qemu/target/mips/translate.c](qemu/target/mips/translate.c)
- [qemu/target/mips/unicorn.c](qemu/target/mips/unicorn.c)
- [qemu/target/ppc/translate.c](qemu/target/ppc/translate.c)
- [qemu/target/riscv/translate.c](qemu/target/riscv/translate.c)
- [qemu/target/sparc/translate.c](qemu/target/sparc/translate.c)
- [tests/regress/emu_stop_in_hook_overrun.c](tests/regress/emu_stop_in_hook_overrun.c)
- [tests/regress/mips_branch_likely_issue.c](tests/regress/mips_branch_likely_issue.c)
- [tests/regress/mips_delay_slot_code_hook.c](tests/regress/mips_delay_slot_code_hook.c)
- [tests/regress/threaded_emu_start.c](tests/regress/threaded_emu_start.c)
- [tests/unit/test_mips.c](tests/unit/test_mips.c)

</details>



This page documents the MIPS architecture support in Unicorn Engine. It covers the implementation details, register set, initialization modes, and special architectural considerations for MIPS emulation, including MIPS32/64, endianness variants, delay slots, and branch likely instructions.

## Overview

The Unicorn Engine provides comprehensive emulation support for the MIPS architecture with the following features:

- Support for both 32-bit (MIPS32) and 64-bit (MIPS64) instruction sets.
- Big Endian and Little Endian modes.
- Multiple CPU models from different MIPS families.
- Complete register sets including general-purpose, floating-point, and CP0 registers.
- Architectural features like branch delay slots and Branch Likely instructions.

## MIPS Architecture in Unicorn

### Register Structure

The MIPS architecture provides a set of general-purpose registers (GPR) and special-purpose registers that are accessible through the Unicorn API. Internally, these map to the `CPUMIPSState` structure.

```mermaid
graph TB
    subgraph "Natural Language Space"
        GPR_NL["General Purpose Registers (r0-r31)"]
        PC_NL["Program Counter"]
        HI_LO_NL["HI/LO Registers"]
        CP0_NL["System Control (CP0)"]
        FPU_NL["Floating Point Registers"]
    end

    subgraph "Code Entity Space (qemu/target/mips/)"
        ENV["CPUMIPSState"]
        GPR_CODE["active_tc.gpr[32]"]
        PC_CODE["active_tc.PC"]
        HILO_CODE["active_tc.HI[0], active_tc.LO[0]"]
        CP0_CODE["CP0_Status, CP0_Config3, etc."]
        FPR_CODE["active_fpu.fpr[32]"]
    end

    GPR_NL --> GPR_CODE
    PC_NL --> PC_CODE
    HI_LO_NL --> HILO_CODE
    CP0_NL --> CP0_CODE
    FPU_NL --> FPR_CODE
    GPR_CODE -- "Part of" --> ENV
    PC_CODE -- "Part of" --> ENV
```

Sources: [include/unicorn/mips.h:64-274](), [qemu/target/mips/unicorn.c:70-151](), [qemu/target/mips/unicorn.c:161-227]()

### Emulation Flow and Initialization

The typical flow for MIPS emulation in Unicorn follows the standard `uc_open` to `uc_emu_start` pattern. The MIPS initialization logic is handled in `qemu/target/mips/unicorn.c`.

```mermaid
graph TD
    subgraph "Initialization Sequence"
        UC_OPEN["uc_open(UC_ARCH_MIPS, mode)"]
        MIPS_INIT["cpu_mips_init(uc)"]
        TCG_INIT["mips_tcg_init(uc)"]
        REG_RESET["reg_reset(uc)"]
    end

    subgraph "Execution"
        EMU_START["uc_emu_start(...)"]
        TRANSLATE["mips_tr_translate_insn(...)"]
        DISAS["DisasContext"]
    end

    UC_OPEN --> MIPS_INIT
    MIPS_INIT --> TCG_INIT
    TCG_INIT --> REG_RESET
    EMU_START --> TRANSLATE
    TRANSLATE --> DISAS
```

Sources: [qemu/target/mips/unicorn.c:18-29](), [qemu/target/mips/unicorn.c:59-67](), [tests/unit/test_mips.c:6-12]()

## CPU Models

Unicorn supports a variety of MIPS CPU models specified via `uc_ctl` or during initialization.

### MIPS32 CPU Models
Supported models include `UC_CPU_MIPS32_4KC`, `UC_CPU_MIPS32_24KC`, and `UC_CPU_MIPS32_P5600`.
Sources: [include/unicorn/mips.h:23-42]()

### MIPS64 CPU Models
Supported models include `UC_CPU_MIPS64_R4000`, `UC_CPU_MIPS64_I6400`, and `UC_CPU_MIPS64_LOONGSON_2E`.
Sources: [include/unicorn/mips.h:45-61]()

## Initialization and Modes

MIPS-specific modes control the width of the registers and the byte order of the engine.

- `UC_MODE_MIPS32`: 32-bit registers (`mipsreg_t` is `uint32_t`).
- `UC_MODE_MIPS64`: 64-bit registers (`mipsreg_t` is `uint64_t`).
- `UC_MODE_BIG_ENDIAN`: Big Endian byte order.
- `UC_MODE_LITTLE_ENDIAN`: Little Endian byte order.

Sources: [qemu/target/mips/unicorn.c:12-16](), [tests/unit/test_mips.c:20-21](), [tests/unit/test_mips.c:39-40]()

## Special Architectural Considerations

### Branch Delay Slots

MIPS utilizes a branch delay slot, where the instruction immediately following a branch or jump is executed regardless of whether the branch is taken.

| Behavior | Description |
|---|---|
| **Instruction Stepping** | Executing a branch with `count=1` in `uc_emu_start` will actually execute two instructions (branch + delay slot). |
| **PC Update** | The branch is not considered "committed" until the delay slot instruction completes. |
| **Hooking** | `UC_HOOK_CODE` triggers for both the branch and the delay slot instruction. |

Sources: [tests/unit/test_mips.c:52-76](), [tests/unit/test_mips.c:78-98](), [tests/regress/mips_delay_slot_code_hook.c:35-57]()

### Branch Likely Instructions

MIPS "Likely" branches (e.g., `BNEL`, `BEQL`) have a unique delay slot behavior: the instruction in the delay slot is **annulled** (not executed) if the branch is **not taken**.

```c
// Example: bnel $v1, $v0, target
// If $v1 == $v0 (Branch NOT taken), the next instruction (delay slot) is skipped.
// If $v1 != $v0 (Branch taken), the next instruction is executed.
```

Sources: [qemu/target/mips/translate.c:69-74](), [tests/regress/mips_branch_likely_issue.c:31-45]()

### MIPS16e Support

Unicorn supports MIPS16e (compressed instruction set). The mode is toggled by the lowest bit of the PC.
- If `address & 1` is true, `MIPS_HFLAG_M16` is set in `hflags`.
- The actual execution address is `address & ~1`.

Sources: [qemu/target/mips/unicorn.c:20-35](), [tests/unit/test_mips.c:165-184]()

### Memory Regions (KSEG)

In MIPS, memory is often divided into segments (KSEG0, KSEG1, etc.). While Unicorn primarily operates on a flat physical memory model via `uc_mem_map`, users must be aware that guest code using kernel-space addresses (e.g., `0x80000000`) requires appropriate mapping or MMU configuration.

Sources: [qemu/target/mips/unicorn.c:42-57](), [tests/unit/test_mips.c:132-163]()

## Register Access Mapping

The following table describes how Unicorn register IDs map to the internal QEMU `CPUMIPSState`.

| Unicorn ID | Internal Field | Notes |
|---|---|---|
| `UC_MIPS_REG_0` - `UC_MIPS_REG_31` | `env->active_tc.gpr[n]` | General Purpose |
| `UC_MIPS_REG_PC` | `env->active_tc.PC` | Program Counter |
| `UC_MIPS_REG_HI` / `UC_MIPS_REG_LO` | `env->active_tc.HI[0]` / `LO[0]` | Multi-reg results |
| `UC_MIPS_REG_CP0_STATUS` | `env->CP0_Status` | Requires `compute_hflags` on write |
| `UC_MIPS_REG_F0` - `UC_MIPS_REG_F31` | `env->active_fpu.fpr[n].d` | 64-bit Floating Point |

Sources: [qemu/target/mips/unicorn.c:70-151](), [qemu/target/mips/unicorn.c:158-227]()

---

# Page: Other Architectures

# Other Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/dotnet/UnicornEngine/Const/Riscv.fs](bindings/dotnet/UnicornEngine/Const/Riscv.fs)
- [bindings/go/unicorn/riscv_const.go](bindings/go/unicorn/riscv_const.go)
- [bindings/java/src/main/java/unicorn/RiscvConst.java](bindings/java/src/main/java/unicorn/RiscvConst.java)
- [bindings/pascal/unicorn/RiscvConst.pas](bindings/pascal/unicorn/RiscvConst.pas)
- [bindings/python/unicorn/riscv_const.py](bindings/python/unicorn/riscv_const.py)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/riscv_const.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/riscv_const.rb)
- [bindings/zig/unicorn/riscv_const.zig](bindings/zig/unicorn/riscv_const.zig)
- [include/unicorn/ppc.h](include/unicorn/ppc.h)
- [include/unicorn/riscv.h](include/unicorn/riscv.h)
- [include/unicorn/s390x.h](include/unicorn/s390x.h)
- [qemu/ppc.h](qemu/ppc.h)
- [qemu/ppc64.h](qemu/ppc64.h)
- [qemu/riscv32.h](qemu/riscv32.h)
- [qemu/riscv64.h](qemu/riscv64.h)
- [qemu/s390x.h](qemu/s390x.h)
- [qemu/target/i386/cpu.h](qemu/target/i386/cpu.h)
- [qemu/target/i386/unicorn.c](qemu/target/i386/unicorn.c)
- [qemu/target/m68k/cpu.h](qemu/target/m68k/cpu.h)
- [qemu/target/m68k/helper.c](qemu/target/m68k/helper.c)
- [qemu/target/m68k/unicorn.c](qemu/target/m68k/unicorn.c)
- [qemu/target/ppc/cpu.h](qemu/target/ppc/cpu.h)
- [qemu/target/ppc/unicorn.c](qemu/target/ppc/unicorn.c)
- [qemu/target/riscv/unicorn.c](qemu/target/riscv/unicorn.c)
- [qemu/target/s390x/unicorn.c](qemu/target/s390x/unicorn.c)
- [qemu/target/sparc/unicorn.c](qemu/target/sparc/unicorn.c)
- [qemu/target/sparc/unicorn64.c](qemu/target/sparc/unicorn64.c)
- [qemu/target/tricore/unicorn.c](qemu/target/tricore/unicorn.c)
- [symbols.sh](symbols.sh)
- [tests/unit/test_m68k.c](tests/unit/test_m68k.c)
- [tests/unit/test_ppc.c](tests/unit/test_ppc.c)

</details>



This document covers the additional CPU architectures supported by Unicorn Engine beyond the primary x86/x86_64 and ARM/ARM64 architectures. For information about x86 architecture, see [x86/x86_64 Architecture](#3.1). For information about ARM architecture, see [ARM/ARM64 Architecture](#3.2). For MIPS architecture, see [MIPS Architecture](#3.3).

## Architecture Support Overview

Unicorn Engine supports multiple architectures beyond the primary ones. This includes RISC-V, PowerPC, SPARC, M68K (Motorola 68000), TriCore, and S390X. Each architecture implementation follows a similar pattern, providing architecture-specific CPU initialization, register handling, and emulation capabilities.

```mermaid
graph TB
    subgraph "Unicorn_Core_Architecture"
        UC["uc_struct"]
        QEMUCore["QEMU TCG Core"]
        UC --> QEMUCore
    end
    
    subgraph "Architecture_Support_Implementation"
        RISCV["RISC-V<br>qemu/target/riscv/unicorn.c"]
        PPC["PowerPC<br>qemu/target/ppc/unicorn.c"]
        SPARC["SPARC<br>qemu/target/sparc/unicorn.c"]
        M68K["M68K<br>qemu/target/m68k/unicorn.c"]
        TRICORE["TriCore<br>qemu/target/tricore/unicorn.c"]
        S390X["S390X<br>qemu/target/s390x/unicorn.c"]
    end
    
    UC -.-> RISCV
    UC -.-> PPC
    UC -.-> SPARC
    UC -.-> M68K
    UC -.-> TRICORE
    UC -.-> S390X
    
    subgraph "API_Interface"
        ARCH_API["reg_read / reg_write<br>Architecture-specific IDs"]
    end
    
    RISCV --> ARCH_API
    PPC --> ARCH_API
    SPARC --> ARCH_API
    M68K --> ARCH_API
    TRICORE --> ARCH_API
    S390X --> ARCH_API
```

Sources: [qemu/target/riscv/unicorn.c:5-11](), [qemu/target/ppc/unicorn.c:1-11](), [qemu/target/sparc/unicorn.c:1-9](), [qemu/target/m68k/unicorn.c:1-9](), [qemu/target/tricore/unicorn.c:1-16](), [qemu/target/s390x/unicorn.c:1-8]()

## Common Architecture Implementation Pattern

Each architecture in Unicorn Engine follows a similar implementation pattern, with architecture-specific variations. This pattern is defined by the `uc_struct` function pointers that are populated during `uc_init`.

```mermaid
flowchart TD
    A["CPU Initialization<br>cpus_init()"] --> B["Architecture Context Setup"]
    B --> C1["Register Map Definition"]
    B --> C2["Memory TLB Allocation"]
    B --> C3["TCG Helper Registration"]
    
    D["uc_struct Interface"] --> D1["set_pc()"]
    D --> D2["get_pc()"]
    D --> D3["release()"]
    D --> D4["reg_reset()"]
    
    E["Register Access"] --> E1["reg_read()"]
    E --> E2["reg_write()"]
    
    F["Interrupt Control"] --> F1["stop_interrupt()"]
```

Sources: [qemu/target/s390x/unicorn.c:158-169](), [qemu/target/sparc/unicorn.c:156-168](), [qemu/target/m68k/unicorn.c:308-318]()

### Key Components

1.  **CPU Initialization Function**: Each architecture provides its own CPU initialization function (e.g., `cpu_riscv_init()`, `cpu_s390_init()`) that sets up the `CPUArchState` [qemu/target/riscv/unicorn.c:49](), [qemu/target/s390x/unicorn.c:11]().
2.  **PC Management**: Functions to get and set the Program Counter (`pc`) for the specific architecture, such as `s390_set_pc` which targets `psw.addr` [qemu/target/s390x/unicorn.c:13-16]().
3.  **Register Access**: Implementation of `reg_read()` and `reg_write()` functions to access architecture-specific registers using `CHECK_REG_TYPE` macros [qemu/target/ppc/unicorn.c:150-152]().
4.  **Resource Cleanup**: An `arch_release` function (e.g., `ppc_release`) that frees TCG contexts and architecture-specific structures like `CPUTLBDesc` [qemu/target/ppc/unicorn.c:92-109]().

## RISC-V Architecture

RISC-V support in Unicorn covers both 32-bit and 64-bit modes, leveraging a sophisticated CSR (Control and Status Register) mapping system.

### RISC-V Registers and CSRs

Unicorn implements a mapping table `csrno_map` to translate Unicorn register IDs to internal QEMU CSR numbers [qemu/target/riscv/unicorn.c:13-46]().

| Register Group | Code Entity | Description |
| :--- | :--- | :--- |
| Integer | `env->gpr[0-31]` | Base integer registers [qemu/target/riscv/unicorn.c:146-153]() |
| Floating Point | `env->fpr[0-31]` | F/D extension registers [qemu/target/riscv/unicorn.c:154-157]() |
| Privilege Mode | `env->priv` | Virtual register for PRV_U, PRV_S, PRV_M [qemu/target/riscv/unicorn.c:82-109]() |
| CSRs | `riscv_csrrw()` | Access via CSR mapping table [qemu/target/riscv/unicorn.c:158-162]() |

### Privilege Mode Handling
The RISC-V implementation includes dedicated logic for reading and writing privilege modes, including virtualization bits ("v" bit) for VS or VU modes [qemu/target/riscv/unicorn.c:103-107]().

Sources: [qemu/target/riscv/unicorn.c:13-169](), [include/unicorn/riscv.h]()

## PowerPC Architecture

Unicorn supports PowerPC with a focus on stable register state management, particularly for the Machine State Register (MSR).

### Machine State Register (MSR) Logic
A critical component of the PPC implementation is `uc_ppc_store_msr`, which allows writing the MSR without triggering standard QEMU exceptions that might interrupt the Unicorn emulation flow [qemu/target/ppc/unicorn.c:22-78](). It specifically handles:
*   HV (Hypervisor) bit protection [qemu/target/ppc/unicorn.c:32-35]().
*   Instruction/Data Relocation bits (IR/DR) [qemu/target/ppc/unicorn.c:36-39]().
*   Exception prefixing for PowerPC 601 [qemu/target/ppc/unicorn.c:49-52]().

### PowerPC Register Access
The `reg_read` implementation for PPC handles GPRs, FPRs (via `vsr` unions), and Condition Register fields (`crf`) [qemu/target/ppc/unicorn.c:156-164]().

Sources: [qemu/target/ppc/unicorn.c:22-205](), [qemu/target/ppc/cpu.h]()

## SPARC Architecture

SPARC support includes both 32-bit and 64-bit variants, implementing the unique SPARC register window mechanism.

### Register Windows
Unicorn provides access to the SPARC register windows by mapping IDs to `env->regwptr`.
*   **Output Registers**: `env->regwptr[0-7]` [qemu/target/sparc/unicorn.c:74-76]().
*   **Local Registers**: `env->regwptr[8-15]` [qemu/target/sparc/unicorn.c:77-79]().
*   **Input Registers**: `env->regwptr[16-23]` [qemu/target/sparc/unicorn.c:80-82]().

### Trap Control
The SPARC engine uses `sparc_stop_interrupt` to determine if certain traps (like `TT_ILL_INSN`) should halt the emulator [qemu/target/sparc/unicorn.c:11-19]().

Sources: [qemu/target/sparc/unicorn.c:11-142](), [qemu/target/sparc/unicorn64.c]()

## M68K Architecture

The M68K implementation provides a clean interface to the Motorola 68000 series registers and Control Registers (CR).

### M68K Register Mapping
| Unicorn ID | Code Entity | Description |
| :--- | :--- | :--- |
| `UC_M68K_REG_D0-D7` | `env->dregs` | Data registers [qemu/target/m68k/unicorn.c:62-64]() |
| `UC_M68K_REG_A0-A7` | `env->aregs` | Address registers [qemu/target/m68k/unicorn.c:59-61]() |
| `UC_M68K_REG_SR` | `cpu_m68k_get_sr` | Status Register [qemu/target/m68k/unicorn.c:73-77]() |
| `UC_M68K_REG_CR_USP` | `env->sp[M68K_USP]` | User Stack Pointer [qemu/target/m68k/unicorn.c:102-105]() |

The `reg_write` logic for `UC_M68K_REG_CR_CACR` (Cache Control Register) includes feature-specific masks for M68020 through M68060 [qemu/target/m68k/unicorn.c:175-186]().

Sources: [qemu/target/m68k/unicorn.c:53-214](), [qemu/target/m68k/cpu.h]()

## S390X Architecture

S390X support handles the complex Program Status Word (PSW) and Access Registers characteristic of IBM mainframes.

### PSW Management
In S390X, the PC is part of the PSW. Unicorn provides `s390_get_pc` which specifically returns `psw.addr` [qemu/target/s390x/unicorn.c:18-21](). Writing to `UC_S390X_REG_PSWM` updates the condition code (`cc_op`) based on the mask [qemu/target/s390x/unicorn.c:135-139]().

### S390X Register Sets
*   **General Purpose**: `env->regs[0-15]` [qemu/target/s390x/unicorn.c:63-65]().
*   **Access Registers**: `env->aregs[0-15]` [qemu/target/s390x/unicorn.c:66-68]().
*   **Control Registers**: `env->cregs[0-15]` [qemu/target/s390x/unicorn.c:75-77]().
*   **Floating Point**: `env->vregs` (handling both high and low parts) [qemu/target/s390x/unicorn.c:69-74]().

Sources: [qemu/target/s390x/unicorn.c:57-144](), [qemu/s390x.h]()

## TriCore Architecture

TriCore support maps the unique Address (A) and Data (D) register files of the Infineon architecture.

### Register Access
TriCore registers are split into:
*   **Address Registers**: `env->gpr_a` [qemu/target/tricore/unicorn.c:49-54]().
*   **Data Registers**: `env->gpr_d` [qemu/target/tricore/unicorn.c:55-57]().
*   **System Registers**: Including `PCXI`, `PSW`, `SYSCON`, and `CPU_ID` [qemu/target/tricore/unicorn.c:74-109]().

The stack pointer is typically mapped to `A10` and the link register to `A11` [qemu/target/tricore/unicorn.c:61-69]().

Sources: [qemu/target/tricore/unicorn.c:43-139](), [include/unicorn/unicorn.h]()

## Implementation Detail: Symbol Namespacing

To support multiple architectures in a single binary, Unicorn uses a postfix system (e.g., `_s390x`, `_ppc64`) for common QEMU symbols. This is managed via autogenerated headers.

```mermaid
classDiagram
    class Symbols {
        reg_read_s390x
        reg_write_s390x
        uc_init_s390x
        reg_read_ppc64
        reg_write_ppc64
        uc_init_ppc64
    }
    class S390X_Header {
        #define reg_read reg_read_s390x
    }
    class PPC64_Header {
        #define reg_read reg_read_ppc64
    }
    S390X_Header --> Symbols
    PPC64_Header --> Symbols
```

Sources: [qemu/s390x.h:9-11](), [qemu/ppc64.h:9-11](), [symbols.sh:9-11]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Cargo.toml](Cargo.toml)
- [bindings/Makefile](bindings/Makefile)
- [bindings/const_generator.py](bindings/const_generator.py)
- [bindings/dotnet/UnicornEngine/Const/Common.fs](bindings/dotnet/UnicornEngine/Const/Common.fs)
- [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj](bindings/dotnet/UnicornEngine/UnicornEngine.fsproj)
- [bindings/dotnet/UnicornSamples/UnicornSamples.csproj](bindings/dotnet/UnicornSamples/UnicornSamples.csproj)
- [bindings/go/Makefile](bindings/go/Makefile)
- [bindings/go/unicorn/unicorn_const.go](bindings/go/unicorn/unicorn_const.go)
- [bindings/haskell/README.TXT](bindings/haskell/README.TXT)
- [bindings/haskell/Setup.hs](bindings/haskell/Setup.hs)
- [bindings/haskell/samples/SampleArm.hs](bindings/haskell/samples/SampleArm.hs)
- [bindings/haskell/samples/SampleArm64.hs](bindings/haskell/samples/SampleArm64.hs)
- [bindings/haskell/samples/SampleM68k.hs](bindings/haskell/samples/SampleM68k.hs)
- [bindings/haskell/samples/SampleMips.hs](bindings/haskell/samples/SampleMips.hs)
- [bindings/haskell/samples/SampleSparc.hs](bindings/haskell/samples/SampleSparc.hs)
- [bindings/java/pom.xml](bindings/java/pom.xml)
- [bindings/java/src/main/java/unicorn/UnicornConst.java](bindings/java/src/main/java/unicorn/UnicornConst.java)
- [bindings/pascal/unicorn/UnicornConst.pas](bindings/pascal/unicorn/UnicornConst.pas)
- [bindings/python/Makefile](bindings/python/Makefile)
- [bindings/python/unicorn/unicorn_const.py](bindings/python/unicorn/unicorn_const.py)
- [bindings/ruby/Makefile](bindings/ruby/Makefile)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb)
- [bindings/zig/unicorn/sparc_const.zig](bindings/zig/unicorn/sparc_const.zig)
- [bindings/zig/unicorn/unicorn_const.zig](bindings/zig/unicorn/unicorn_const.zig)
- [build.zig.zon](build.zig.zon)

</details>



This document provides an overview of the language bindings available for Unicorn Engine, explaining the system for synchronizing constants and the high-level architecture of the various wrappers. For details on the underlying C API, see [Core API](#2).

## Overview

Unicorn Engine is designed with a core-and-shell model where the primary logic resides in a native C library. To enable developers to use Unicorn in their preferred environments, the project maintains several language bindings. These bindings wrap the native `libunicorn` and provide idiomatic interfaces for CPU emulation.

```mermaid
flowchart TD
    subgraph "Core C Library"
        UnicornCore["libunicorn (C)"]
    end
    
    subgraph "Language Bindings"
        Python["Python Binding"]
        Go["Go Binding"]
        Rust["Rust Binding"]
        Java["Java Binding"]
        Ruby["Ruby Binding"]
        DotNet[".NET Binding"]
        Pascal["Pascal Binding"]
        Zig["Zig Binding"]
    end
    
    UnicornCore --> Python
    UnicornCore --> Go
    UnicornCore --> Rust
    UnicornCore --> Java
    UnicornCore --> Ruby
    UnicornCore --> DotNet
    UnicornCore --> Pascal
    UnicornCore --> Zig
```

Sources: [CMakeLists.txt:72-89](), [bindings/Makefile:22-29]()

## Constant Generation System

To ensure consistency across all languages, Unicorn uses a centralized constant generation system. The script `const_generator.py` parses the C header files in `include/unicorn/` and generates language-specific source files containing architecture IDs, error codes, hook types, and register definitions.

### const_generator.py
This script uses a template-based approach to generate constants for Python, Ruby, Go, Java, .NET, Pascal, and Zig. It reads from headers such as `unicorn.h`, `arm.h`, and `x86.h` [bindings/const_generator.py:7-10]().

| Language | Output File Pattern | Example Source |
| :--- | :--- | :--- |
| **Python** | `python/unicorn/%s_const.py` | [bindings/python/unicorn/unicorn_const.py:1-22]() |
| **Go** | `go/unicorn/%s_const.go` | [bindings/go/unicorn/unicorn_const.go:1-24]() |
| **Rust** | Handled via `bindgen` in `build.rs` | [Cargo.toml:74-75]() |
| **Ruby** | `ruby/unicorn_gem/lib/unicorn_engine/%s_const.rb` | [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb:1-24]() |
| **.NET** | `dotnet/UnicornEngine/Const/%s.fs` | [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:26-36]() |
| **Pascal** | `pascal/unicorn/%sConst.pas` | [bindings/pascal/unicorn/UnicornConst.pas:1-27]() |

### Code Entity Mapping
The following diagram illustrates how the `const_generator.py` script bridges the gap between the C source and various language-specific entities.

```mermaid
flowchart LR
    subgraph "C Source (include/unicorn/)"
        H_Common["unicorn.h"]
        H_Arch["x86.h, arm.h, etc."]
    end

    subgraph "Generator Script"
        Gen["const_generator.py"]
    end

    subgraph "Generated Entities"
        PyConst["UC_ARCH_X86 (Python)"]
        GoConst["ARCH_X86 (Go)"]
        PasConst["UC_ARCH_X86 (Pascal)"]
        ZigConst["x86Const (Zig)"]
    end

    H_Common --> Gen
    H_Arch --> Gen
    Gen --> PyConst
    Gen --> GoConst
    Gen --> PasConst
    Gen --> ZigConst
```

Sources: [bindings/const_generator.py:11-152](), [bindings/Makefile:22-29]()

## Python Bindings

The Python binding is the most mature wrapper. It provides the `Uc` class to manage the emulator lifecycle and `UcError` for exception handling. It supports both Python 2 and Python 3 and uses a `setup.py` script that can either find a pre-installed `libunicorn` or build it from source during installation.

For details, see [Python Bindings](#4.1).

Sources: [bindings/python/Makefile:8-16](), [bindings/python/unicorn/unicorn_const.py:1-10]()

## Rust Bindings

The Rust ecosystem for Unicorn consists of two main components:
1. **`unicorn-engine-sys`**: A low-level FFI crate that uses `bindgen` to generate bindings directly from C headers [Cargo.toml:33-51]().
2. **`unicorn-engine`**: A high-level, safe wrapper that provides a more ergonomic Rust API [Cargo.toml:1-3]().

For details, see [Rust Bindings](#4.2).

Sources: [Cargo.toml:68-80]()

## Go Bindings

The Go bindings use CGo to bridge the Go runtime with the C library. The constants are generated into `unicorn_const.go`, and the core logic is encapsulated in the `unicorn` package.

For details, see [Go Bindings](#4.3).

Sources: [bindings/go/unicorn/unicorn_const.go:1-53](), [bindings/Makefile:24-24]()

## Other Bindings

Unicorn supports a wide variety of other environments:
* **.NET**: F# and C# bindings are available, primarily using F# for the core logic and constant definitions [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:1-14]().
* **Java**: Uses JNI and includes a Maven-based build system (`pom.xml`).
* **Ruby**: Distributed as the `unicorn-engine` gem [bindings/ruby/Makefile:6-8]().
* **Haskell, Pascal, Zig, and VB6**: Various levels of community-maintained bindings located in the `bindings/` directory.

For details, see [Other Bindings](#4.5).

Sources: [bindings/const_generator.py:72-152](), [bindings/Makefile:25-29]()

## Binding Interaction Flow

The following sequence demonstrates how a language binding (like Python or Go) interacts with the C Core during a typical emulation session.

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Bind as "Language Binding"
    participant Core as "uc.c (C Core)"

    User->>Bind: New Engine(UC_ARCH_X86, UC_MODE_64)
    Bind->>Core: uc_open()
    Core-->>Bind: uc_engine* handle
    Bind-->>User: Engine Object

    User->>Bind: mem_map(0x1000, 0x1000)
    Bind->>Core: uc_mem_map(handle, 0x1000, 0x1000, UC_PROT_ALL)
    
    User->>Bind: reg_write(UC_X86_REG_RAX, 100)
    Bind->>Core: uc_reg_write(handle, UC_X86_REG_RAX, &val)

    User->>Bind: emu_start(0x1000, 0x2000)
    Bind->>Core: uc_emu_start(handle, 0x1000, 0x2000, 0, 0)
    
    Note over Core: TCG execution...

    Core-->>Bind: UC_ERR_OK
    Bind-->>User: Success
```

Sources: [bindings/python/unicorn/unicorn_const.py:12-51](), [bindings/go/unicorn/unicorn_const.go:14-52]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/dotnet/UnicornEngine/Const/Common.fs](bindings/dotnet/UnicornEngine/Const/Common.fs)
- [bindings/go/unicorn/unicorn_const.go](bindings/go/unicorn/unicorn_const.go)
- [bindings/java/src/main/java/unicorn/UnicornConst.java](bindings/java/src/main/java/unicorn/UnicornConst.java)
- [bindings/pascal/unicorn/UnicornConst.pas](bindings/pascal/unicorn/UnicornConst.pas)
- [bindings/python/README.md](bindings/python/README.md)
- [bindings/python/setup.py](bindings/python/setup.py)
- [bindings/python/tests/test_arm64.py](bindings/python/tests/test_arm64.py)
- [bindings/python/tests/test_ctl.py](bindings/python/tests/test_ctl.py)
- [bindings/python/tests/test_network_auditing.py](bindings/python/tests/test_network_auditing.py)
- [bindings/python/tests/test_x86.py](bindings/python/tests/test_x86.py)
- [bindings/python/unicorn/__init__.py](bindings/python/unicorn/__init__.py)
- [bindings/python/unicorn/unicorn.py](bindings/python/unicorn/unicorn.py)
- [bindings/python/unicorn/unicorn_const.py](bindings/python/unicorn/unicorn_const.py)
- [bindings/python/unicorn/unicorn_py2.py](bindings/python/unicorn/unicorn_py2.py)
- [bindings/python/unicorn/unicorn_py3/arch/__init__.py](bindings/python/unicorn/unicorn_py3/arch/__init__.py)
- [bindings/python/unicorn/unicorn_py3/arch/arm.py](bindings/python/unicorn/unicorn_py3/arch/arm.py)
- [bindings/python/unicorn/unicorn_py3/arch/arm64.py](bindings/python/unicorn/unicorn_py3/arch/arm64.py)
- [bindings/python/unicorn/unicorn_py3/arch/intel.py](bindings/python/unicorn/unicorn_py3/arch/intel.py)
- [bindings/python/unicorn/unicorn_py3/arch/types.py](bindings/python/unicorn/unicorn_py3/arch/types.py)
- [bindings/python/unicorn/unicorn_py3/unicorn.py](bindings/python/unicorn/unicorn_py3/unicorn.py)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb)
- [bindings/zig/unicorn/sparc_const.zig](bindings/zig/unicorn/sparc_const.zig)
- [bindings/zig/unicorn/unicorn_const.zig](bindings/zig/unicorn/unicorn_const.zig)
- [tests/regress/arm_memcpy_neon.py](tests/regress/arm_memcpy_neon.py)
- [tests/regress/test_old_ctl.py](tests/regress/test_old_ctl.py)

</details>



The Unicorn Engine Python bindings provide a comprehensive Python interface to the Unicorn CPU emulator framework. This document describes how to use the Python API, its architecture, and key components. These bindings make it possible to use all of Unicorn's functionality through idiomatic Python code.

## Installation and Build System

The Python bindings use a `setup.py` script that manages both the Python package and the underlying native C library.

### Setup.py Build Process

The `setup.py` script is designed to handle cross-platform builds and can either use prebuilt binaries or compile the Unicorn engine from source.

- **Prebuilt Support**: It checks the `prebuilt` directory for `libunicorn.so.2`, `unicorn.dll`, or `libunicorn.2.dylib` depending on the platform [bindings/python/setup.py:92-97]().
- **Source Build**: If no prebuilt library is found, it uses `cmake` to build the engine. It supports both Unix-like systems (via `make`) and Windows (via `msbuild`) [bindings/python/setup.py:100-129]().
- **Custom Commands**: It defines `CustomBuild` and `CustomSDist` classes to ensure the C library is built and header files are bundled during the installation or source distribution creation [bindings/python/setup.py:132-153]().

### Python 2/3 Compatibility

Unicorn maintains compatibility for both major Python versions through a selector in the main module.

```python
if _sys.version_info.major == 2:
    from .unicorn_py2 import *
else:
    from .unicorn_py3 import *
```

Sources: [bindings/python/unicorn/unicorn.py:11-14](), [bindings/python/unicorn/unicorn_py2.py:1-20](), [bindings/python/unicorn/unicorn_py3/unicorn.py:1-5]()

## Architecture Overview

The Python bindings consist of several components that work together to provide a Pythonic interface to the native Unicorn library.

### Python Bindings Structure

```mermaid
flowchart TD
    subgraph "Python_Application"
        PyApp["User Code"]
    end

    subgraph "Python_Binding_Layer"
        PyMain["unicorn/unicorn.py\nVersion selector"]
        PyImpl["unicorn_py3/unicorn.py\nCore Implementation"]
        UcClass["class Uc\nBase emulation class"]
        ArchModules["arch/intel.py\narch/arm64.py\nArchitecture Helpers"]
        Constants["unicorn_const.py\nAuto-generated constants"]
    end

    subgraph "Native_Library_Space"
        DLL["libunicorn.so.2\n(Native C Library)"]
        UC_C["uc.c\n(Core API Implementation)"]
    end

    PyApp --> PyMain
    PyMain --> PyImpl
    PyImpl --> UcClass
    UcClass --> ArchModules
    PyImpl --> Constants
    UcClass -- "ctypes.cdll.LoadLibrary" --> DLL
    DLL -.-> UC_C
```

Sources: [bindings/python/unicorn/unicorn.py:1-14](), [bindings/python/unicorn/__init__.py:1-5](), [bindings/python/unicorn/unicorn_py3/unicorn.py:64-159]()

### Class Hierarchy and Architecture Helpers

The `Uc` class is the base, but for specific architectures, the engine instantiates specialized subclasses that provide helpers for complex registers like MSRs or Coprocessors.

```mermaid
classDiagram
    class RegStateManager {
        +reg_read(reg_id)
        +reg_write(reg_id, value)
    }
    
    class Uc {
        -_uch: uc_engine
        +emu_start(begin, until)
        +mem_map(address, size)
        +hook_add(htype, callback)
    }
    
    class UcIntel {
        +msr_read(msr_id)
        +msr_write(msr_id, value)
    }
    
    class UcAArch64 {
        +cpr_read(op0, op1, ...)
        +cpr_write(op0, op1, ...)
    }
    
    RegStateManager <|-- Uc
    Uc <|-- UcIntel
    Uc <|-- UcAArch64
```

Sources: [bindings/python/unicorn/unicorn_py3/unicorn.py:628-683](), [bindings/python/unicorn/unicorn_py3/arch/intel.py:63-65](), [bindings/python/unicorn/unicorn_py3/arch/arm64.py:49-51]()

## Core Components

### Library Loading

The bindings dynamically load the Unicorn native library using `ctypes`. It searches in a specific order:
1. `LIBUNICORN_PATH` environment variable.
2. The `lib` folder within the `unicorn` package.
3. System paths like `/usr/local/lib` or `/usr/lib64`.
4. Windows-specific dependency loading for `libwinpthread-1.dll` and `libgcc_s` [bindings/python/unicorn/unicorn_py3/unicorn.py:73-91]().

Sources: [bindings/python/unicorn/unicorn_py3/unicorn.py:64-159]()

### The Uc Class

The `Uc` class (and its subclasses) manages the `uc_engine` handle. Initialization involves calling `uc_open` via ctypes [bindings/python/unicorn/unicorn_py3/unicorn.py:643]().

```python
# Initialize the emulator for x86-64 architecture
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64
uc = Uc(UC_ARCH_X86, UC_MODE_64)
```

Sources: [bindings/python/unicorn/unicorn_py3/unicorn.py:628-683]()

### Error Handling

Native errors are caught and raised as `UcError` exceptions. The class maps `uc_errno` to human-readable strings using `uc_strerror` [bindings/python/unicorn/unicorn_py3/unicorn.py:265-277]().

Sources: [bindings/python/unicorn/unicorn_py3/unicorn.py:214](), [bindings/python/unicorn/unicorn_py3/unicorn.py:265-277]()

## Basic Usage

### Emulation Control

- `emu_start(begin, until, timeout=0, count=0)`: Triggers `uc_emu_start` [bindings/python/unicorn/unicorn_py3/unicorn.py:748-770]().
- `emu_stop()`: Triggers `uc_emu_stop` [bindings/python/unicorn/unicorn_py3/unicorn.py:772-781]().

### Memory Management

- `mem_map(address, size, perms=UC_PROT_ALL)`: Maps memory via `uc_mem_map` [bindings/python/unicorn/unicorn_py3/unicorn.py:819-831]().
- `mem_write(address, data)`: Writes bytes to guest memory [bindings/python/unicorn/unicorn_py3/unicorn.py:859-870]().
- `mem_read(address, size)`: Returns a `bytearray` of guest memory [bindings/python/unicorn/unicorn_py3/unicorn.py:872-885]().

### Register Access

The `reg_read` and `reg_write` methods handle both simple integer registers and complex structured registers (like x86 GDTR or ARM64 CP regs) by checking the register ID against architecture-specific ranges [bindings/python/unicorn/unicorn_py3/unicorn.py:507-575]().

Sources: [bindings/python/unicorn/unicorn_py3/arch/intel.py:133-146](), [bindings/python/unicorn/unicorn_py3/arch/arm64.py:91-102]()

## Architecture-Specific Features

### Intel x86/x86_64 (UcIntel)

- **MSR Access**: `msr_read(msr_id)` and `msr_write(msr_id, value)` [bindings/python/unicorn/unicorn_py3/arch/intel.py:148-167]().
- **Special Hooks**: Provides specific handling for `UC_X86_INS_IN`, `OUT`, `SYSCALL`, and `CPUID` [bindings/python/unicorn/unicorn_py3/arch/intel.py:115-121]().

### ARM64 (UcAArch64)

- **System Registers**: `cpr_read` and `cpr_write` allow access to coprocessor/system registers using `op0`, `op1`, `crn`, `crm`, and `op2` parameters [bindings/python/unicorn/unicorn_py3/arch/arm64.py:107-146]().
- **Structured Types**: Uses `UcRegCP64` to represent the complex bitfields of ARM64 system registers [bindings/python/unicorn/unicorn_py3/arch/arm64.py:22-33]().

## Register Types

Complex registers are represented as `ctypes.Structure` subclasses that can be converted to/from Python tuples.

| Register Type | Implementation | Purpose |
|---------------|----------------|---------|
| `UcReg128` | `ctypes.Structure` | SIMD/Vector registers (XMM, Q) [bindings/python/unicorn/unicorn_py3/arch/types.py:88-92]() |
| `UcRegMMR` | `class UcRegMMR` | x86 IDTR/GDTR (base, limit, selector) [bindings/python/unicorn/unicorn_py3/arch/intel.py:27-36]() |
| `UcRegMSR` | `class UcRegMSR` | x86 Model Specific Registers [bindings/python/unicorn/unicorn_py3/arch/intel.py:39-46]() |
| `UcRegCP64` | `class UcRegCP64` | ARM64 System Registers [bindings/python/unicorn/unicorn_py3/arch/arm64.py:22-33]() |

Sources: [bindings/python/unicorn/unicorn_py3/arch/types.py:88-106](), [bindings/python/unicorn/unicorn_py3/arch/intel.py:27-61](), [bindings/python/unicorn/unicorn_py3/arch/arm64.py:22-46]()

## Constants System

Constants (like `UC_ARCH_X86` or `UC_ERR_OK`) are auto-generated from the main header files and stored in `unicorn_const.py`. Similar files exist for every architecture (e.g., `x86_const.py`).

Sources: [bindings/python/unicorn/unicorn_const.py:1-22](), [bindings/python/unicorn/__init__.py:2-3]()

---

# Page: Rust Bindings

# Rust Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Cargo.toml](Cargo.toml)
- [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj](bindings/dotnet/UnicornEngine/UnicornEngine.fsproj)
- [bindings/dotnet/UnicornSamples/UnicornSamples.csproj](bindings/dotnet/UnicornSamples/UnicornSamples.csproj)
- [bindings/java/pom.xml](bindings/java/pom.xml)
- [bindings/ruby/Makefile](bindings/ruby/Makefile)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb)
- [bindings/rust/sys/README.md](bindings/rust/sys/README.md)
- [bindings/rust/sys/src/bindings.rs](bindings/rust/sys/src/bindings.rs)
- [bindings/rust/sys/src/lib.rs](bindings/rust/sys/src/lib.rs)
- [bindings/rust/unicorn-engine/COPYING](bindings/rust/unicorn-engine/COPYING)
- [bindings/rust/unicorn-engine/Cargo.toml](bindings/rust/unicorn-engine/Cargo.toml)
- [bindings/rust/unicorn-engine/README.md](bindings/rust/unicorn-engine/README.md)
- [bindings/rust/unicorn-engine/src/ffi.rs](bindings/rust/unicorn-engine/src/ffi.rs)
- [bindings/rust/unicorn-engine/src/hook.rs](bindings/rust/unicorn-engine/src/hook.rs)
- [bindings/rust/unicorn-engine/src/lib.rs](bindings/rust/unicorn-engine/src/lib.rs)
- [bindings/rust/unicorn-engine/src/tests/arm.rs](bindings/rust/unicorn-engine/src/tests/arm.rs)
- [bindings/rust/unicorn-engine/src/tests/arm64.rs](bindings/rust/unicorn-engine/src/tests/arm64.rs)
- [bindings/rust/unicorn-engine/src/tests/ctl.rs](bindings/rust/unicorn-engine/src/tests/ctl.rs)
- [bindings/rust/unicorn-engine/src/tests/m68k.rs](bindings/rust/unicorn-engine/src/tests/m68k.rs)
- [build.rs](build.rs)
- [build.zig.zon](build.zig.zon)

</details>



This document details the Rust bindings for the Unicorn Engine, providing a safe and idiomatic Rust interface to the Unicorn CPU emulator framework. The project provides two main crates: `unicorn-engine-sys` for raw FFI and `unicorn-engine` for a high-level, ergonomic wrapper.

## Overview

The Rust bindings are organized into a workspace containing the low-level system crate and the high-level engine crate [Cargo.toml:1-5](). These bindings allow Rust developers to use the full capabilities of Unicorn Engine while taking advantage of Rust's safety features and expressive type system.

### Crate Structure

| Crate | Purpose | Path |
|-------|---------|------|
| `unicorn-engine-sys` | Low-level FFI bindings to the C library | `bindings/rust/sys` |
| `unicorn-engine` | High-level, safe wrapper with utility functions | `bindings/rust/unicorn-engine` |

```mermaid
graph TD
    subgraph "Rust Ecosystem"
        App["Rust Application"]
        UE["unicorn-engine<br/>(High-level API)"]
        UES["unicorn-engine-sys<br/>(FFI Layer)"]
    end
    
    subgraph "Unicorn Core (C)"
        UC["libunicorn"]
        QEMU["QEMU TCG"]
    end
    
    App --> UE
    UE --> UES
    UES --> UC
    UC --> QEMU
```

Sources: [Cargo.toml:33-70](), [bindings/rust/sys/README.md:1-11]()

## unicorn-engine-sys (FFI Layer)

The `unicorn-engine-sys` crate provides the raw bridge to the Unicorn C library. It is a `no-std` compatible crate [Cargo.toml:42]() that exposes C functions, types, and constants.

### FFI Generation
The crate uses `bindgen` in its `build.rs` to generate bindings from the Unicorn headers [Cargo.toml:75](). The generated code is included in the library via the `bindings` module [bindings/rust/sys/src/bindings.rs:1]().

### Error Handling in FFI
The crate extends the raw `uc_error` enum with idiomatic Rust methods to facilitate chaining and conversion:
* `and_then<U, F>`: Calls a closure if the error is `OK` [bindings/rust/sys/src/lib.rs:8-10]().
* `and<U>`: Returns a result if the error is `OK` [bindings/rust/sys/src/lib.rs:16-18]().
* `Display` implementation: Uses `uc_strerror` to provide human-readable error messages [bindings/rust/sys/src/lib.rs:31-37]().

### Architecture and Mode Mapping
The FFI layer provides `TryFrom` implementations to convert raw integers into typed `Arch` and `Mode` enums, ensuring safety when interacting with dynamic values [bindings/rust/sys/src/lib.rs:41-97]().

Sources: [bindings/rust/sys/src/lib.rs:1-124](), [Cargo.toml:74-80]()

## Installation and Cargo Integration

The Rust bindings are highly configurable via Cargo features, allowing users to include support only for the architectures they need.

### Feature Flags
By default, the `arch_all` feature is enabled [Cargo.toml:82]().

| Feature | Description |
|---------|-------------|
| `arch_x86` | x86 and x86_64 support |
| `arch_arm` | ARM support |
| `arch_aarch64` | ARM64 support (depends on `arch_arm`) |
| `arch_riscv` | RISC-V support |
| `arch_mips` | MIPS support |
| `arch_sparc` | SPARC support |
| `arch_m68k` | M68K support |
| `arch_ppc` | PowerPC support |
| `arch_s390x` | S390X support |
| `arch_tricore` | TriCore support |
| `dynamic_linkage` | Links against a system-installed `libunicorn` instead of building from source |

Sources: [Cargo.toml:81-105]()

## Core API Usage

The high-level `Unicorn` struct manages the lifecycle of the emulation engine.

### Initialization and Memory
Emulation starts by opening an engine instance and mapping memory.

```mermaid
sequenceDiagram
    participant R as Rust Code
    participant S as unicorn-engine-sys
    participant C as C Library (uc.c)
    
    R->>S: uc_open(Arch, Mode, &handle)
    S->>C: uc_open(...)
    C-->>R: Handle (Pointer)
    R->>S: uc_mem_map(handle, addr, size, prot)
    S->>C: uc_mem_map(...)
    R->>S: uc_emu_start(handle, begin, end, timeout, count)
    S->>C: uc_emu_start(...)
```

### Example: ARM Emulation
A typical usage pattern involves writing code to memory, setting registers, and starting the engine:

```rust
// Simplified logic based on tests/arm.rs
let mut uc = Unicorn::new(Arch::ARM, Mode::ARM).unwrap();
uc.mem_map(CODE_START, 0x1000, Permission::ALL).unwrap();
uc.mem_write(CODE_START, b"\x00\xf0\x20\xe3").unwrap(); // nop
uc.reg_write(RegisterARM::R0, 0x1234).unwrap();
uc.emu_start(CODE_START, CODE_START + 4, 0, 0).unwrap();
```

Sources: [bindings/rust/unicorn-engine/src/tests/arm.rs:5-21](), [bindings/rust/sys/README.md:7-49]()

## Hook System

The Rust bindings provide a safe wrapper for Unicorn's callback system. Hooks are managed via methods on the `Unicorn` struct.

### Supported Hook Types
The `HookType` bitflags in the FFI layer allow for complex event monitoring:
* `MEM_READ`, `MEM_WRITE`, `MEM_FETCH` [bindings/rust/sys/src/lib.rs:106]().
* `MEM_UNMAPPED` (combination of read/write/fetch unmapped) [bindings/rust/sys/src/lib.rs:100-101]().
* `MEM_INVALID` (combination of unmapped and protection violations) [bindings/rust/sys/src/lib.rs:114-115]().

### Hook Callbacks
The Rust wrapper handles the conversion of Rust closures into C-compatible function pointers. For example, a code hook can be added to track execution:

```rust
uc.add_code_hook(CODE_START, CODE_START + len, |uc, addr, size| {
    let count = uc.get_data_mut();
    *count += 1;
}).unwrap();
```

Sources: [bindings/rust/unicorn-engine/src/tests/arm.rs:169-172](), [bindings/rust/sys/src/lib.rs:99-118]()

## Architecture Specifics

The bindings include specialized structs for architecture-specific registers and control operations.

### ARM CP Registers
The `RegisterARMCP` and `RegisterARM64CP` structs provide a builder pattern for accessing Coprocessor registers [bindings/rust/sys/src/lib.rs:132-231]().

| Field | Description |
|-------|-------------|
| `cp` | Coprocessor ID |
| `crn` | CRn register |
| `crm` | CRm register |
| `opc1` / `opc2` | Opcode constants |
| `val` | Register value |

### X86 Control
X86 emulation supports specific modes like `MODE_16`, `MODE_32`, and `MODE_64` [bindings/rust/sys/src/lib.rs:83-85](). It also includes support for specialized hooks like `IN`/`OUT` instructions and `SYSCALL` [bindings/rust/sys/src/lib.rs:120-124]().

Sources: [bindings/rust/sys/src/lib.rs:62-97](), [bindings/rust/sys/src/lib.rs:126-231]()

---

# Page: Go Bindings

# Go Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/unicorn/cgo.go](bindings/go/unicorn/cgo.go)
- [bindings/go/unicorn/cgo_dynamic.go](bindings/go/unicorn/cgo_dynamic.go)
- [bindings/go/unicorn/cgo_static.go](bindings/go/unicorn/cgo_static.go)
- [bindings/go/unicorn/hook.c](bindings/go/unicorn/hook.c)
- [bindings/go/unicorn/hook.go](bindings/go/unicorn/hook.go)
- [bindings/go/unicorn/hook.h](bindings/go/unicorn/hook.h)
- [bindings/go/unicorn/uc.c](bindings/go/unicorn/uc.c)
- [bindings/go/unicorn/uc.h](bindings/go/unicorn/uc.h)
- [bindings/go/unicorn/unicorn.go](bindings/go/unicorn/unicorn.go)
- [bindings/go/unicorn/unicorn_test.go](bindings/go/unicorn/unicorn_test.go)
- [bindings/go/unicorn/x86.go](bindings/go/unicorn/x86.go)
- [bindings/go/unicorn/x86_test.go](bindings/go/unicorn/x86_test.go)
- [cmake/bundle_static.cmake](cmake/bundle_static.cmake)

</details>



This page documents the Go language bindings for Unicorn Engine. These bindings provide a complete interface to the Unicorn CPU emulator from Go programs, allowing developers to leverage Unicorn's powerful CPU emulation capabilities with Go's memory safety and concurrency features.

## Overview

The Go bindings for Unicorn Engine consist of a set of Go packages that wrap the native C API, providing idiomatic Go interfaces and error handling. The bindings provide access to all core Unicorn functionality, including:

- CPU emulation control
- Memory management
- Register access
- Hooking mechanisms for various events (code execution, memory access, interrupts, etc.)
- Architecture-specific features

### Architecture Bridge

The following diagram maps the high-level Go components to their underlying C entities and bridge files.

```mermaid
graph TB
    subgraph "Go Language Space"
        GoAPI["Unicorn Interface<br>(unicorn.go)"]
        GoHooks["Hook System<br>(hook.go)"]
        GoArch["X86 Extensions<br>(x86.go)"]
        HookMap["fastHookMap<br>(hook.go)"]
    end
    
    subgraph "C-Go Bridge (CGo)"
        CBridge["uc_reg_read_batch_helper<br>(uc.c)"]
        HookBridge["hookCode_cgo<br>(hook.c)"]
        ExportH["_cgo_export.h"]
    end
    
    subgraph "Unicorn C Core"
        UcCore["uc_engine handle"]
        UcHook["uc_hook_add"]
    end
    
    GoAPI --> CBridge
    GoHooks --> HookBridge
    GoArch --> CBridge
    HookBridge --> ExportH
    ExportH --> GoHooks
    CBridge --> UcCore
    HookBridge --> UcHook
    GoHooks --> HookMap
```

Sources: [bindings/go/unicorn/unicorn.go:1-63](), [bindings/go/unicorn/hook.go:1-25](), [bindings/go/unicorn/uc.c:1-30](), [bindings/go/unicorn/hook.c:1-47]()

## Installation

To use the Go bindings, you need to have the Unicorn Engine library installed on your system. The bindings support both dynamic and static linking:

- **Dynamic Linking**: Default behavior, requires `libunicorn` to be in the library path. [bindings/go/unicorn/cgo_dynamic.go:1-7]()
- **Static Linking**: Enabled via `-tags static`, bundles the static library. [bindings/go/unicorn/cgo_static.go:1-7]()

The Go package can be imported from:
`github.com/unicorn-engine/unicorn/bindings/go/unicorn`

Sources: [bindings/go/unicorn/cgo_dynamic.go:1-7](), [bindings/go/unicorn/cgo_static.go:1-7](), [bindings/go/unicorn/cgo.go:1-5]()

## Key Components

### Unicorn Interface

The central component is the `Unicorn` interface, which defines the contract for interacting with the emulator. [bindings/go/unicorn/unicorn.go:33-63]()

```mermaid
classDiagram
    class Unicorn {
        <<interface>>
        +MemMap(addr, size uint64) error
        +MemMapPtr(addr, size uint64, prot int, ptr unsafe.Pointer) error
        +MemRegions() ([]*MemRegion, error)
        +RegRead(reg int) (uint64, error)
        +RegReadBatch(regs []int) ([]uint64, error)
        +RegWriteBatch(regs []int, vals []uint64) error
        +Start(begin, until uint64) error
        +HookAdd(htype int, cb interface{}, begin, end uint64, extra ...int) (Hook, error)
        +ContextSave(reuse Context) (Context, error)
        +Handle() *C.uc_engine
    }
    class uc {
        -handle *C.uc_engine
        -hooks map[Hook]uintptr
        -final sync.Once
    }
    Unicorn <|.. uc
```

Sources: [bindings/go/unicorn/unicorn.go:33-69]()

### Implementation (uc struct)

The `uc` struct implements the `Unicorn` interface and maintains the underlying C pointer to `uc_engine`. [bindings/go/unicorn/unicorn.go:65-69]()

- **Initialization**: `NewUnicorn` calls `uc_open` and sets a Go finalizer for automatic cleanup. [bindings/go/unicorn/unicorn.go:81-93]()
- **Cleanup**: The `Close` method uses `sync.Once` to safely release C resources and unregister hooks. [bindings/go/unicorn/unicorn.go:95-107]()

### Error Handling

Errors are handled via the `UcError` type, which translates C error codes into human-readable strings using `uc_strerror`. [bindings/go/unicorn/unicorn.go:15-26]()

## Memory Management

The bindings provide methods to manipulate the guest address space:

| Method | Implementation | Description |
|--------|----------------|-------------|
| `MemMap` | `uc_mem_map` | Maps memory with `PROT_ALL`. [bindings/go/unicorn/unicorn.go:209-211]() |
| `MemMapPtr` | `uc_mem_map_ptr` | Maps guest memory to a host pointer. [bindings/go/unicorn/unicorn.go:213-215]() |
| `MemRegions` | `uc_mem_regions` | Returns a slice of `MemRegion` structs. [bindings/go/unicorn/unicorn.go:166-184]() |
| `MemReadInto`| `uc_mem_read` | Reads data into an existing byte slice. [bindings/go/unicorn/unicorn.go:193-198]() |
| `MemWrite` | `uc_mem_write` | Writes a byte slice to guest memory. [bindings/go/unicorn/unicorn.go:186-191]() |

Sources: [bindings/go/unicorn/unicorn.go:166-223]()

## Register Access

Registers can be accessed individually or in batches. Batch operations use C helper functions to manage pointer arrays across the FFI boundary. [bindings/go/unicorn/uc.c:5-25]()

- **Batch Read**: `RegReadBatch` uses `uc_reg_read_batch_helper`. [bindings/go/unicorn/unicorn.go:151-164]()
- **Batch Write**: `RegWriteBatch` uses `uc_reg_write_batch_helper`. [bindings/go/unicorn/unicorn.go:134-149]()

### X86 Specifics
The `x86.go` file provides support for X86-specific registers like MSRs and MMRs (GDTR, IDTR, etc.). [bindings/go/unicorn/x86.go:1-55]()

Sources: [bindings/go/unicorn/unicorn.go:122-164](), [bindings/go/unicorn/x86.go:11-54](), [bindings/go/unicorn/uc.c:5-25]()

## Hook System

The hook system bridges C callbacks to Go functions using a lookup table (`fastHookMap`) and exported CGo functions. [bindings/go/unicorn/hook.go:22-57]()

### Hook Execution Flow

```mermaid
sequenceDiagram
    participant Core as "Unicorn C Core"
    participant CBridge as "hookCode_cgo (hook.c)"
    participant GoExport as "hookCode (hook.go)"
    participant Map as "hookMap (fastHookMap)"
    participant App as "User Go Callback"

    Core->>CBridge: Execute Callback (addr, size, user_data)
    CBridge->>GoExport: Call Exported Go Func
    GoExport->>Map: get(user_data)
    Map-->>GoExport: return *HookData
    GoExport->>App: Invoke Callback(Uc, addr, size)
```

Sources: [bindings/go/unicorn/hook.go:59-63](), [bindings/go/unicorn/hook.c:16-18](), [bindings/go/unicorn/hook.go:43-49]()

### Adding Hooks
`HookAdd` translates Go constants (like `HOOK_CODE` or `HOOK_MEM_READ`) into C hook types and selects the appropriate C bridge function. [bindings/go/unicorn/hook.go:107-153]()

- **Instruction Hooks**: Specifically handles X86 instructions like `SYSCALL` or `IN/OUT` using `uc_hook_add_insn`. [bindings/go/unicorn/hook.go:118-132]()
- **Callback Storage**: The Go callback and the `Unicorn` instance are wrapped in a `HookData` struct and stored in `hookMap`. [bindings/go/unicorn/hook.go:15-18](), [bindings/go/unicorn/hook.go:143-144]()

Sources: [bindings/go/unicorn/hook.go:107-153](), [bindings/go/unicorn/hook.c:8-14]()

## Performance and Thread Safety

- **CGo Overhead**: Frequent small operations (like single register reads in a loop) incur CGo transition costs. Batch operations are recommended. [bindings/go/unicorn/x86_test.go:162-185]()
- **Thread Safety**: The `uc` handle is not thread-safe. Concurrent access must be managed by the caller. The `sync.Once` in the `uc` struct protects against double-closing the handle. [bindings/go/unicorn/unicorn.go:67](), [bindings/go/unicorn/unicorn.go:96-105]()
- **Finalizers**: Go finalizers are used to call `Close()`, but explicit closing is recommended for deterministic resource release. [bindings/go/unicorn/unicorn.go:91]()

Sources: [bindings/go/unicorn/unicorn.go:65-107](), [bindings/go/unicorn/x86_test.go:162-185]()

---

# Page: Other Bindings

# Other Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Cargo.toml](Cargo.toml)
- [bindings/dotnet/UnicornEngine/Binding/IBinding.fs](bindings/dotnet/UnicornEngine/Binding/IBinding.fs)
- [bindings/dotnet/UnicornEngine/Binding/NativeBinding.fs](bindings/dotnet/UnicornEngine/Binding/NativeBinding.fs)
- [bindings/dotnet/UnicornEngine/InternalHooks.fs](bindings/dotnet/UnicornEngine/InternalHooks.fs)
- [bindings/dotnet/UnicornEngine/Unicorn.fs](bindings/dotnet/UnicornEngine/Unicorn.fs)
- [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj](bindings/dotnet/UnicornEngine/UnicornEngine.fsproj)
- [bindings/dotnet/UnicornEngine/WinNativeImport.fs](bindings/dotnet/UnicornEngine/WinNativeImport.fs)
- [bindings/dotnet/UnicornSamples/UnicornSamples.csproj](bindings/dotnet/UnicornSamples/UnicornSamples.csproj)
- [bindings/haskell/.gitignore](bindings/haskell/.gitignore)
- [bindings/haskell/samples/SampleBatchReg.hs](bindings/haskell/samples/SampleBatchReg.hs)
- [bindings/haskell/samples/SampleX86.hs](bindings/haskell/samples/SampleX86.hs)
- [bindings/haskell/src/Unicorn.hs](bindings/haskell/src/Unicorn.hs)
- [bindings/haskell/src/Unicorn/Hook.hs](bindings/haskell/src/Unicorn/Hook.hs)
- [bindings/haskell/src/Unicorn/Internal/Core.chs](bindings/haskell/src/Unicorn/Internal/Core.chs)
- [bindings/haskell/unicorn.cabal](bindings/haskell/unicorn.cabal)
- [bindings/java/pom.xml](bindings/java/pom.xml)
- [bindings/java/unicorn_Unicorn.c](bindings/java/unicorn_Unicorn.c)
- [bindings/pascal/unicorn/Unicorn_dyn.pas](bindings/pascal/unicorn/Unicorn_dyn.pas)
- [bindings/ruby/Makefile](bindings/ruby/Makefile)
- [bindings/ruby/README.md](bindings/ruby/README.md)
- [bindings/ruby/sample_x86.rb](bindings/ruby/sample_x86.rb)
- [bindings/ruby/unicorn_gem/Gemfile](bindings/ruby/unicorn_gem/Gemfile)
- [bindings/ruby/unicorn_gem/Rakefile](bindings/ruby/unicorn_gem/Rakefile)
- [bindings/ruby/unicorn_gem/ext/types.h](bindings/ruby/unicorn_gem/ext/types.h)
- [bindings/ruby/unicorn_gem/ext/unicorn.c](bindings/ruby/unicorn_gem/ext/unicorn.c)
- [bindings/ruby/unicorn_gem/ext/unicorn.h](bindings/ruby/unicorn_gem/ext/unicorn.h)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb)
- [bindings/vb6/Apache_2.0_License.txt](bindings/vb6/Apache_2.0_License.txt)
- [bindings/vb6/Form1.frm](bindings/vb6/Form1.frm)
- [bindings/vb6/Project1.vbp](bindings/vb6/Project1.vbp)
- [bindings/vb6/README.txt](bindings/vb6/README.txt)
- [bindings/vb6/main.cpp](bindings/vb6/main.cpp)
- [bindings/vb6/ucIntel32.cls](bindings/vb6/ucIntel32.cls)
- [bindings/vb6/uc_def.bas](bindings/vb6/uc_def.bas)
- [bindings/vb6/ucvbshim.vcproj](bindings/vb6/ucvbshim.vcproj)
- [bindings/zig/README.md](bindings/zig/README.md)
- [bindings/zig/sample/sample_riscv_zig.zig](bindings/zig/sample/sample_riscv_zig.zig)
- [bindings/zig/tools/zigcc.cmd](bindings/zig/tools/zigcc.cmd)
- [bindings/zig/tools/zigcc.sh](bindings/zig/tools/zigcc.sh)
- [bindings/zig/unicorn/arm64_const.zig](bindings/zig/unicorn/arm64_const.zig)
- [bindings/zig/unicorn/mips_const.zig](bindings/zig/unicorn/mips_const.zig)
- [bindings/zig/unicorn/ppc_const.zig](bindings/zig/unicorn/ppc_const.zig)
- [bindings/zig/unicorn/unicorn.zig](bindings/zig/unicorn/unicorn.zig)
- [build.zig](build.zig)
- [build.zig.zon](build.zig.zon)

</details>



This page documents the additional language bindings available for Unicorn Engine beyond the primary bindings of Python, Rust, and Go. These additional bindings enable developers to use Unicorn's CPU emulation capabilities from a wide variety of programming languages, including .NET (F#/C#), Java (JNI), Ruby, Haskell, Pascal, Zig, and VB6.

## Official and Community Bindings

Unicorn Engine includes several language bindings directly in its repository. Each binding typically consists of a native wrapper around the C library and a set of generated constants.

| Language | Location | FFI Approach | Build System |
|----------|----------|--------------|--------------|
| **.NET (F#/C#)** | `bindings/dotnet` | P/Invoke | MSBuild / dotnet CLI |
| **Java** | `bindings/java` | JNI (C wrapper) | Maven + Make |
| **Ruby** | `bindings/ruby` | C Extension | Rake / RubyGems |
| **Haskell** | `bindings/haskell` | C2HS / FFI | Cabal |
| **Pascal** | `bindings/pascal` | Dynamic Linking | FreePascal/Delphi |
| **Zig** | `bindings/zig` | Native C Import | Zig Build System |
| **VB6** | `bindings/vb6` | C Shim DLL | MSVC (Shim) / VB6 IDE |

Sources: [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:1-45](), [bindings/java/pom.xml:45-96](), [bindings/ruby/Makefile:1-12](), [bindings/haskell/unicorn.cabal:1-50](), [bindings/zig/unicorn/unicorn.zig:1-50]()

## Binding Architecture and Data Flow

Most bindings follow a "Core-and-Shell" model where the language-specific "Shell" communicates with the "Core" C library.

### Data Flow Diagram: Native to Managed Space
The following diagram illustrates how a managed binding (like Java or .NET) interacts with the underlying `uc_engine` handle and handles callbacks.

```mermaid
flowchart TD
    subgraph "Managed Space (e.g. Java/JVM)"
        JObj["unicorn.Unicorn Object"]
        JHook["Hook Callback (Java Method)"]
        JNI_Call["JNI / PInvoke Call"]
    end

    subgraph "Bridge Layer (C wrapper)"
        C_Wrap["unicorn_Unicorn.c / WinNativeImport.fs"]
        H_Wrap["hook_wrapper struct"]
    end

    subgraph "Native Space (libunicorn)"
        UC_Core["uc_engine (uc_struct)"]
        UC_Hook["uc_hook_add()"]
    end

    JObj -- "uc_open" --> JNI_Call
    JNI_Call -- "Initializes" --> UC_Core
    JHook -- "Registers" --> H_Wrap
    H_Wrap -- "uc_cb_*" --> UC_Hook
    UC_Core -- "Triggers Event" --> UC_Hook
    UC_Hook -- "Executes Trampoline" --> H_Wrap
    H_Wrap -- "CallVoidMethod / Invoke" --> JHook
```
Sources: [bindings/java/unicorn_Unicorn.c:145-165](), [bindings/dotnet/UnicornEngine/Unicorn.fs:151-165](), [bindings/java/unicorn_Unicorn.c:36-40]()

## Implementation Details by Language

### Java (JNI)
The Java binding uses a specialized C wrapper `bindings/java/unicorn_Unicorn.c` to bridge the JVM and Unicorn.
- **Initialization**: `JNI_OnLoad` caches the `JavaVM` pointer to allow hooks to attach threads [bindings/java/unicorn_Unicorn.c:36-40]().
- **Error Handling**: `throwUnicornException` converts `uc_err` codes into Java `UnicornException` objects using `uc_strerror` [bindings/java/unicorn_Unicorn.c:42-47]().
- **Hooks**: A `hook_wrapper` struct stores the Java object and method IDs. Native C callbacks (e.g., `cb_hookintr`) attach to the JVM, call the Java method, and check for exceptions via `hookErrorCheck` [bindings/java/unicorn_Unicorn.c:145-177]().

### .NET (F# / C#)
The .NET binding is primarily written in F# but is consumable by any .NET language (C#, VB.NET).
- **Native Import**: `WinNativeImport.fs` defines the `DllImport` signatures for the C API.
- **Abstraction**: The `Unicorn` class [bindings/dotnet/UnicornEngine/Unicorn.fs:22-33]() manages the native `_eng` handle and maintains lists of managed delegates (e.g., `_codeHooks`, `_memReadHooks`) to prevent them from being garbage collected.
- **Safety**: On Windows, it includes a check for Control Flow Guard (CFG) via `WinNativeImport.CheckCFG()` [bindings/dotnet/UnicornEngine/Unicorn.fs:75-76]().

### Ruby
Ruby uses a native C extension located in `bindings/ruby/unicorn_gem/ext/unicorn.c`.
- **Class Mapping**: Defines `UnicornEngine::Uc` and `UnicornEngine::UcError` [bindings/ruby/unicorn_gem/ext/unicorn.c:34-41]().
- **Memory Management**: Uses `Data_Wrap_Struct` to wrap the `uc_engine` pointer and ensures `uc_close` is called during Ruby garbage collection [bindings/ruby/unicorn_gem/ext/unicorn.c:68]().
- **Register Access**: `m_uc_reg_read` handles architecture-specific types, such as X86 floating point registers (`uc_x86_float80`) and ARM64 Neon registers [bindings/ruby/unicorn_gem/ext/unicorn.c:110-189]().

### Zig
Zig provides a more modern integration by leveraging its ability to import C headers directly.
- **Build Integration**: The `build.zig` and `build.zig.zon` files allow Unicorn to be used as a Zig package [build.zig.zon:1-8]().
- **Architectures**: Constants are organized into architecture-specific files like `bindings/zig/unicorn/arm64_const.zig` and `bindings/zig/unicorn/mips_const.zig`.

## Constant Generation System

To maintain consistency across all languages, Unicorn uses a centralized constant generator.

```mermaid
flowchart LR
    Header["include/unicorn/*.h"]
    Gen["const_generator.py"]
    
    Header --> Gen
    Gen -- "ruby" --> RConst["unicorn_const.rb"]
    Gen -- "java" --> JConst["UnicornConst.java"]
    Gen -- "dotnet" --> DConst["X86.fs, Arm.fs, etc."]
    Gen -- "zig" --> ZConst["x86_const.zig"]
```
Sources: [bindings/ruby/Makefile:10-12](), [bindings/java/pom.xml:51-65](), [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:26-36]()

## Build Systems and Package Distribution

| Language | Build Tool | Output |
|----------|------------|--------|
| **Java** | Maven | `unicorn-2.1.4.jar` [bindings/java/pom.xml:7-9]() |
| **Ruby** | Rake | `unicorn-engine-2.1.4.gem` [bindings/ruby/Makefile:7-8]() |
| **.NET** | dotnet | `UnicornEngine.Unicorn.nupkg` [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:4-9]() |
| **Zig** | zig build | Static/Shared Lib [CMakeLists.txt:23-26]() |

### Cross-Language Usage Pattern
Regardless of the language, the usage pattern remains consistent with the C API:
1. **Initialize**: Call `uc_open` (or constructor).
2. **Map**: `uc_mem_map` to define memory regions.
3. **Write**: `uc_mem_write` to load code.
4. **Setup**: `uc_reg_write` to initialize state.
5. **Run**: `uc_emu_start`.
6. **Cleanup**: `uc_close` (often handled by destructors/finalizers).

Sources: [bindings/ruby/unicorn_gem/ext/unicorn.c:60-73](), [bindings/dotnet/UnicornEngine/Unicorn.fs:91-133](), [bindings/haskell/src/Unicorn.hs:79-136]()

---

# Page: Building and Distribution

# Building and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Crate-publishing.yml](.github/workflows/Crate-publishing.yml)
- [.github/workflows/Nuget-publishing.yml](.github/workflows/Nuget-publishing.yml)
- [.github/workflows/build-uc2.yml](.github/workflows/build-uc2.yml)
- [.github/workflows/build-wheels-publish.yml](.github/workflows/build-wheels-publish.yml)
- [.github/workflows/prerelease.yml](.github/workflows/prerelease.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/zigbuild.yml](.github/workflows/zigbuild.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Cargo.toml](Cargo.toml)
- [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj](bindings/dotnet/UnicornEngine/UnicornEngine.fsproj)
- [bindings/dotnet/UnicornSamples/UnicornSamples.csproj](bindings/dotnet/UnicornSamples/UnicornSamples.csproj)
- [bindings/java/pom.xml](bindings/java/pom.xml)
- [bindings/python/pyproject.toml](bindings/python/pyproject.toml)
- [bindings/ruby/Makefile](bindings/ruby/Makefile)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb)
- [build.zig.zon](build.zig.zon)

</details>



This document provides an overview of the Unicorn Engine build system and its distribution mechanisms. It covers how to build Unicorn Engine from source across different platforms, the continuous integration pipeline, and the various distribution channels available. For detailed instructions on using the built libraries, see [Getting Started](#1.1).

## Build System Overview

Unicorn Engine uses CMake as its primary build system, supporting a wide range of platforms and architectures. The build system generates both static and shared libraries that can be used in applications or distributed through various package managers.

```mermaid
flowchart TB
    subgraph "Build System Components"
        CMakeLists["CMakeLists.txt<br>Primary Build Definition"]
        BundleStatic["cmake/bundle_static.cmake<br>Static Archive Helper"]
        ZigBuild["build.zig<br>Zig Build Support"]
    end

    subgraph "Build Targets"
        LibUnicorn["libunicorn<br>Core Library"]
        Tests["Tests<br>Verification"]
        Samples["Sample Code<br>Examples"]
        Bindings["Language Bindings<br>API Integration"]
    end

    subgraph "Distribution Channels"
        PyPI["Python Packages<br>PyPI (cibuildwheel)"]
        Crates["Rust Crates<br>crates.io"]
        NuGet[".NET Packages<br>NuGet"]
        GithubRel["Binary Releases<br>GitHub Actions"]
    end

    CMakeLists --> LibUnicorn
    CMakeLists --> Tests
    CMakeLists --> Samples
    CMakeLists --> Bindings
    
    LibUnicorn --> PyPI
    LibUnicorn --> Crates
    LibUnicorn --> NuGet
    LibUnicorn --> GithubRel
```

Sources: [CMakeLists.txt:1-90](), [.github/workflows/build-uc2.yml:1-35]()

## Supported Platforms and Architectures

Unicorn Engine supports a wide variety of platforms and architectures, ensuring broad compatibility for different use cases. The engine can be configured to include specific architectures using the `UNICORN_ARCH` option [CMakeLists.txt:89-95]().

| Platform | Architectures | Compilers | Build Types |
|----------|---------------|-----------|-------------|
| Windows  | x86, x64      | MSVC, MinGW | Static, Shared |
| Linux    | x86, x64, aarch64, ppc64le, s390x | GCC, Clang | Static, Shared |
| macOS    | x86_64, arm64 | Clang (Universal) | Static, Shared |
| Alpine Linux | x86, x64, aarch64, ppc64le | GCC | Static, Shared |
| Android  | x86_64, arm64 | NDK       | Shared     |

Sources: [.github/workflows/build-uc2.yml:36-127](), [.github/workflows/build-uc2.yml:256-301](), [CMakeLists.txt:33-49]()

## Building from Source

For detailed, platform-specific instructions, see [Building from Source](#5.1).

### Prerequisites

Before building Unicorn Engine, ensure you have the following dependencies installed:
- CMake (3.15 or later is required for MSVC support [CMakeLists.txt:65-67]())
- A C compiler (GCC, Clang, or MSVC)
- Python 3 (for constant generation and certain build scripts)

### Using CMake (Recommended)

The CMake build system is the primary approach for building Unicorn Engine. It handles architecture selection and platform-specific quirks like MSVC runtime library settings [CMakeLists.txt:148-166]().

```mermaid
flowchart TB
    subgraph "CMake Configuration Logic"
        MSVC_Logic["MSVC Runtime<br>CMAKE_MSVC_RUNTIME_LIBRARY"]
        Arch_Select["Architecture Selection<br>UNICORN_ARCH"]
        OSX_Arch["macOS Universal Binary<br>CMAKE_OSX_ARCHITECTURES"]
    end

    subgraph "Build Process"
        Configure["cmake -S . -B build"]
        Build["cmake --build build"]
        Install["cmake --install build"]
    end

    MSVC_Logic --> Configure
    Arch_Select --> Configure
    OSX_Arch --> Configure
    Configure --> Build
    Build --> Install
```

Sources: [CMakeLists.txt:10-49](), [CMakeLists.txt:89-95](), [.github/workflows/build-uc2.yml:161-170]()

#### Common Build Commands

```bash
# Configure for shared library
cmake -S . -B build -DBUILD_SHARED_LIBS=ON

# Configure for specific architectures
cmake -S . -B build -DUNICORN_ARCH="x86;arm;aarch64"

# Build and Install
cmake --build build --config Release
cmake --install build --prefix /usr/local
```

Sources: [CMakeLists.txt:83-89](), [.github/workflows/build-uc2.yml:161-170]()

## CI/CD Pipeline

Unicorn Engine utilizes GitHub Actions for its CI/CD pipeline, ensuring stability across its massive architecture matrix. For details, see [CI/CD Pipeline](#5.2).

The pipeline covers:
- **Matrix Builds**: Running builds for MSVC, MinGW, GCC, and Clang across Windows, Linux, and macOS [.github/workflows/build-uc2.yml:39-127]().
- **Automated Testing**: Executing `ctest` for the C core and `unittest` for Python regressions [.github/workflows/build-uc2.yml:170](), [.github/workflows/build-wheels-publish.yml:121]().
- **Artifact Management**: Packaging pre-built binaries as `.7z` archives for releases [.github/workflows/build-uc2.yml:50-122]().

Sources: [.github/workflows/build-uc2.yml:1-127](), [.github/workflows/release.yml:8-53]()

## Package Distribution

Unicorn is distributed through several official package managers. For details, see [Package Distribution](#5.3).

### Distribution Channels

| Channel | Target Language | Mechanism |
|---------|-----------------|-----------|
| **PyPI** | Python | Uses `cibuildwheel` to produce manylinux, musllinux, Windows, and macOS wheels [.github/workflows/build-wheels-publish.yml:43-60](). |
| **NuGet** | .NET (C#/F#) | Packages native runtimes for multiple OS/Arch combinations into a single `.nupkg` [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:47-49](). |
| **Crates.io** | Rust | Managed via `unicorn-engine-sys` (FFI) and `unicorn-engine` (High-level) crates [.github/workflows/Crate-publishing.yml:59-64](). |
| **GitHub** | C/C++ | Binary assets attached to releases via automated workflows [.github/workflows/release.yml:46-53](). |

Sources: [.github/workflows/build-wheels-publish.yml:1-181](), [.github/workflows/Nuget-publishing.yml:1-140](), [Cargo.toml:33-51]()

### Language Binding Versioning
Version information is synchronized across the project, often referencing the core version (e.g., 2.1.4 or 2.1.5).
- **Rust**: [Cargo.toml:7]()
- **Python**: [bindings/python/pyproject.toml:7]()
- **.NET**: [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:9]()
- **Ruby**: [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb]()

Sources: [Cargo.toml:7](), [bindings/python/pyproject.toml:7](), [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:9]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Cargo.toml](Cargo.toml)
- [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj](bindings/dotnet/UnicornEngine/UnicornEngine.fsproj)
- [bindings/dotnet/UnicornSamples/UnicornSamples.csproj](bindings/dotnet/UnicornSamples/UnicornSamples.csproj)
- [bindings/java/pom.xml](bindings/java/pom.xml)
- [bindings/ruby/Makefile](bindings/ruby/Makefile)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb)
- [build.zig.zon](build.zig.zon)
- [docs/COMPILE.md](docs/COMPILE.md)
- [docs/FAQ.md](docs/FAQ.md)
- [glib_compat/glib_compat.c](glib_compat/glib_compat.c)
- [qemu/accel/tcg/translate-all.c](qemu/accel/tcg/translate-all.c)
- [qemu/configure](qemu/configure)
- [qemu/include/qemu/log.h](qemu/include/qemu/log.h)
- [qemu/include/tcg/tcg-apple-jit.h](qemu/include/tcg/tcg-apple-jit.h)
- [qemu/softmmu/cpus.c](qemu/softmmu/cpus.c)

</details>



This document provides detailed instructions for building Unicorn Engine 2 from its source code across various platforms. Building from source allows for full customization of architecture support and access to advanced features via CMake options.

## Build System Overview

Unicorn Engine uses **CMake** as its primary build system. It manages the complex task of compiling the core engine, which is a heavily modified and namespaced version of QEMU, alongside compatibility layers for different platforms.

### Build Architecture and Data Flow

The following diagram illustrates how CMake orchestrates the build process, from configuration to the generation of the final library.

**Title: Unicorn Build Orchestration**
```mermaid
graph TD
    subgraph "Configuration Space"
        CM["CMakeLists.txt"]
        OPT["Build Options<br/>UNICORN_ARCH<br/>BUILD_SHARED_LIBS<br/>UNICORN_LOGGING"]
    end

    subgraph "Support Layers"
        MSVC["msvc/ directory<br/>(Visual Studio Compat)"]
        GLIB["glib_compat/ directory<br/>(Glib minimal implementation)"]
    end

    subgraph "Core Components"
        QEMU["qemu/ core<br/>(TCG, SoftMMU)"]
        UC_C["uc.c<br/>(Public API implementation)"]
    end

    subgraph "Output Artifacts"
        STATIC["libunicorn.a / unicorn.lib"]
        SHARED["libunicorn.so / unicorn.dll"]
    end

    CM --> OPT
    OPT --> MSVC
    OPT --> GLIB
    MSVC --> QEMU
    GLIB --> QEMU
    QEMU --> UC_C
    UC_C --> STATIC
    UC_C --> SHARED
```
Sources: [CMakeLists.txt:60-113](), [CMakeLists.txt:132-140]()

## Prerequisites

- **CMake**: Version 3.15 or greater is required for MSVC builds [CMakeLists.txt:65-67](). Version 3.5+ is sufficient for other platforms [CMakeLists.txt:4-5]().
- **C Compiler**: A C11-compliant compiler is required [CMakeLists.txt:70-71]().
- **Python**: Required for generating constants if you plan to build bindings [bindings/ruby/Makefile:11]().

## Build Configuration Options

Unicorn offers several `option()` and `set()` variables to customize the build. These are passed to CMake via `-D<OPTION>=<VALUE>`.

| Option | Description | Default |
| :--- | :--- | :--- |
| `UNICORN_ARCH` | Semicolon-separated list of enabled architectures. Supported: `x86`, `arm`, `aarch64`, `riscv`, `mips`, `sparc`, `m68k`, `ppc`, `s390x`, `tricore`. | All enabled [CMakeLists.txt:89]() |
| `BUILD_SHARED_LIBS` | Build a shared library instead of a static one. | `ON` (top-level) [CMakeLists.txt:83]() |
| `UNICORN_LOGGING` | Enable QEMU-style logging facility. Adds `-DUNICORN_LOGGING`. | `OFF` [CMakeLists.txt:86]() |
| `UNICORN_TRACER` | Enable execution tracing. | `OFF` [CMakeLists.txt:90]() |
| `UNICORN_BUILD_TESTS` | Build unit tests located in `tests/`. | `ON` (top-level) [CMakeLists.txt:87]() |

Sources: [CMakeLists.txt:83-90]()

## Platform-Specific Instructions

### Linux and macOS

For Linux and macOS (including Apple Silicon), the standard CMake workflow is used.

```bash
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j$(nproc)
```

**macOS Architecture Handling:**
On macOS, Unicorn automatically attempts to build universal binaries if `ARCHFLAGS` is set or defaults to `x86_64;arm64` [CMakeLists.txt:35-49]().

### Windows (MSVC)

Unicorn includes a specialized compatibility layer in the `msvc/` directory to allow the QEMU-based core (which typically requires GCC/Clang) to compile with Microsoft Visual C++ [CMakeLists.txt:97-100]().

**Building with NMake:**
```cmd
mkdir build && cd build
cmake .. -G "NMake Makefiles" -DCMAKE_BUILD_TYPE=Release
nmake
```

**Key MSVC Defines:**
The build system applies several flags to handle MSVC idiosyncrasies, such as `-Dinline=__inline` and `-D_CRT_SECURE_NO_WARNINGS` [CMakeLists.txt:132-136]().

### Android (NDK)

Unicorn supports cross-compilation for Android using the NDK toolchain.

```bash
mkdir build && cd build
cmake .. -DCMAKE_TOOLCHAIN_FILE=$NDK/build/cmake/android.toolchain.cmake \
         -DANDROID_ABI=arm64-v8a \
         -DANDROID_NATIVE_API_LEVEL=21
make
```
Sources: [docs/COMPILE.md:55-72]()

## Internal Support Layers

To facilitate cross-platform builds, Unicorn implements two critical internal layers:

### 1. glib_compat
QEMU heavily depends on the GLib library. To keep Unicorn lightweight and easy to distribute, it includes `glib_compat/`, which provides a minimal implementation of the required GLib APIs (e.g., `GTree`, `GList`, `GString`) [CMakeLists.txt:108]().

### 2. MSVC Support Layer
Located in `msvc/`, this layer provides headers and shims for POSIX features missing in the Windows environment, enabling the core `qemu/` logic to function [CMakeLists.txt:98-100]().

**Title: Internal Dependency Mapping**
```mermaid
classDiagram
    class uc_engine {
        <<struct>>
        +uc_open()
        +uc_emu_start()
    }
    class QEMU_Core {
        +cpu_exec()
        +tcg_gen_code()
    }
    class glib_compat {
        +g_tree_new()
        +g_list_append()
    }
    class msvc_compat {
        +dirent.h
        +unistd.h shims
    }

    uc_engine --> QEMU_Core : Invokes
    QEMU_Core --> glib_compat : Uses for data structures
    QEMU_Core --> msvc_compat : Uses on Windows
```
Sources: [CMakeLists.txt:107-113](), [qemu/softmmu/cpus.c:84-143]()

## Building Language Bindings

Bindings are typically built after the core C library is compiled.

- **Python**: Uses `setuptools`. It can trigger a CMake build of the core library automatically [bindings/python/setup.py:77-129]().
- **Rust**: Uses `Cargo`. The `unicorn-engine-sys` crate includes a `build.rs` that invokes CMake to build the C core [Cargo.toml:74-79]().
- **Ruby**: Uses a `Makefile` that first runs `const_generator.py` to sync API constants [bindings/ruby/Makefile:1-11]().

Sources: [Cargo.toml:1-17](), [bindings/ruby/Makefile:1-12]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Crate-publishing.yml](.github/workflows/Crate-publishing.yml)
- [.github/workflows/Nuget-publishing.yml](.github/workflows/Nuget-publishing.yml)
- [.github/workflows/build-uc2.yml](.github/workflows/build-uc2.yml)
- [.github/workflows/build-wheels-publish.yml](.github/workflows/build-wheels-publish.yml)
- [.github/workflows/prerelease.yml](.github/workflows/prerelease.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/zigbuild.yml](.github/workflows/zigbuild.yml)
- [bindings/python/pyproject.toml](bindings/python/pyproject.toml)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline used by the Unicorn Engine project. It covers the build workflows, testing processes, and distribution mechanisms that ensure quality and availability of Unicorn Engine across multiple platforms and programming languages.

For information about building Unicorn from source manually, see [Building from Source](5.1). For details about package distribution, see [Package Distribution](5.3).

## Overview

The Unicorn Engine CI/CD pipeline is implemented using GitHub Actions workflows that handle:

1.  **Building** Unicorn Engine for multiple platforms and architectures.
2.  **Testing** functionality via automated unit and regression tests.
3.  **Publishing** distribution packages (Wheels, NuGet, Crates) for various language bindings.
4.  **Releasing** compiled binaries as GitHub Release assets.

The pipeline ensures compatibility across Windows, macOS, Linux (glibc/musl), and Android.

### CI/CD Workflow Data Flow

```mermaid
flowchart TD
    subgraph "CI/CD Triggers"
        Push["Code Push"]
        PR["Pull Request"]
        Manual["Workflow Dispatch\n(inputs.buildType)"]
        TagRelease["Tag Release\n(refs/tags)"]
    end

    subgraph "Core Build Workflows"
        MainBuild["build-uc2.yml\n(Main Matrix)"]
        ZigBuild["zigbuild.yml\n(Zig/CMake Integration)"]
    end

    subgraph "Distribution Workflows"
        PyDist["build-wheels-publish.yml\n(cibuildwheel)"]
        NugetDist["Nuget-publishing.yml\n(MSVC Shared)"]
        CrateDist["Crate-publishing.yml\n(Cargo Publish)"]
    end

    subgraph "Release Management"
        ReleaseDist["release.yml\n(Upload Assets)"]
    end

    Push --> MainBuild
    PR --> MainBuild
    Manual --> MainBuild
    TagRelease --> MainBuild
    
    Push --> PyDist
    Push --> NugetDist
    Push --> CrateDist
    
    TagRelease --> PyDist
    TagRelease --> NugetDist
    TagRelease --> CrateDist
    TagRelease --> ReleaseDist
    
    MainBuild -- "Artifacts" --> ReleaseDist
```

Sources: [.github/workflows/build-uc2.yml:7-30](), [.github/workflows/Nuget-publishing.yml:8-20](), [.github/workflows/Crate-publishing.yml:7-19](), [.github/workflows/build-wheels-publish.yml:8-30](), [.github/workflows/release.yml:1-2]()

## Build Matrix Strategy

The CI/CD pipeline uses an extensive matrix strategy to validate the engine across disparate toolchains.

### MSVC vs MinGW (Windows)
Windows builds are split between Microsoft Visual C++ (MSVC) and Minimalist GNU for Windows (MinGW). 
- **MSVC**: Uses `Visual Studio 17 2022` generator and `msvc-dev-cmd` to set up the environment [.github/workflows/build-uc2.yml:95-105](). It builds both `x64` and `x86` architectures [.github/workflows/build-uc2.yml:91-101]().
- **MinGW**: Uses `msys2/setup-msys2` to install `mingw-w64-cmake` and `ninja` [.github/workflows/build-uc2.yml:133-138](). It specifically handles `MINGW32` by setting `-D__USE_MINGW_ANSI_STDIO=1` to ensure C99 compliance [.github/workflows/build-uc2.yml:204-205]().

### Artifact Lifecycle
Builds generate artifacts that are compressed using `7z` [.github/workflows/build-uc2.yml:51]() and uploaded via `actions/upload-artifact@v4` [.github/workflows/build-uc2.yml:135-140](). These artifacts include the compiled library (shared or static) and test binaries.

| Platform | Arch | Compiler | Tooling |
| :--- | :--- | :--- | :--- |
| Windows | x64, x86 | MSVC | CMake, Ninja, MSBuild |
| Windows | x64, i686 | MinGW | MSYS2, GCC, Ninja |
| macOS | x64, arm64 | AppleClang | CMake, Ninja |
| Linux | x64, aarch64, ppc64le | GCC | CMake, Ninja |
| Android | x86_64 | NDK | CMake, Emulator |

Sources: [.github/workflows/build-uc2.yml:43-126](), [.github/workflows/Nuget-publishing.yml:42-63]()

## Main Build Workflow Implementation

The `build-uc2.yml` workflow manages the core compilation logic. It uses a `BUILD_TYPE` environment variable that defaults to `Release` for tags and `Debug` for standard pushes [.github/workflows/build-uc2.yml:33]().

### Build Step Logic
```mermaid
flowchart LR
    subgraph "Step Execution"
        Setup["setup-msys2 / msvc-dev-cmd"]
        Config["cmake -S . -B build\n-DBUILD_SHARED_LIBS=..."]
        Build["cmake --build build"]
        Install["cmake --install build --strip"]
        Test["ctest -VV"]
    end

    Setup --> Config
    Config --> Build
    Build --> Install
    Install --> Test
```

For Windows MSVC 32-bit builds, the pipeline explicitly sets the architecture using `-A "win32"` during the configuration phase [.github/workflows/build-uc2.yml:190]().

Sources: [.github/workflows/build-uc2.yml:153-172](), [.github/workflows/build-uc2.yml:180-199]()

## Language-Specific Pipelines

### Python (cibuildwheel)
The Python pipeline uses `pypa/cibuildwheel` to build wheels for a massive matrix including `manylinux`, `musllinux`, `macos`, and `windows` [.github/workflows/build-wheels-publish.yml:112](). 

- **Python 2.7 Support**: A unique "hack" is implemented where `cp37` wheels are re-tagged with the `py2` tag using `wheel tags` to maintain legacy support [.github/workflows/build-wheels-publish.yml:129-135]().
- **Testing**: After building, wheels are installed and tested using `python -m unittest discover -v {project}/tests/regress "*.py"` [.github/workflows/build-wheels-publish.yml:121]().

### NuGet (.NET)
The NuGet workflow focuses on `MSVC` shared builds [.github/workflows/Nuget-publishing.yml:45-59](). It uses `-DCMAKE_C_FLAGS="//MT"` to statically link the C runtime library, ensuring the resulting DLLs have minimal dependencies [.github/workflows/Nuget-publishing.yml:91]().

### Rust (Crates.io)
The Rust pipeline manages two crates: `unicorn-engine-sys` (the FFI layer) and `unicorn-engine` (the high-level wrapper). It runs `cargo test` on Windows, Ubuntu, and macOS [.github/workflows/Crate-publishing.yml:32-35](). Publishing is restricted to tags that do not start with `v` to match the project's internal versioning scheme [.github/workflows/Crate-publishing.yml:60]().

Sources: [.github/workflows/build-wheels-publish.yml:46-60](), [.github/workflows/Nuget-publishing.yml:89-121](), [.github/workflows/Crate-publishing.yml:54-65]()

## Android Testing and Emulation

The pipeline includes a specialized job for Android testing (within `build-uc2.yml`). 
- **Environment**: Uses the Android NDK and `reactivecircus/android-emulator-runner`.
- **Testing**: It boots an Android emulator, pushes the compiled `unicorn_test` binary to `/data/local/tmp`, and executes it via `adb shell` [.github/workflows/build-uc2.yml:465-474]().

## Release Process

When a release is triggered, the `release.yml` workflow:
1. Creates a draft release via `actions/create-release@v1` [.github/workflows/release.yml:20]().
2. Downloads artifacts previously generated by the `build-uc2.yml` workflow using `dawidd6/action-download-artifact` [.github/workflows/release.yml:33-36]().
3. Uploads these assets to the release page [.github/workflows/release.yml:46-53]().

Sources: [.github/workflows/release.yml:11-53](), [.github/workflows/prerelease.yml:11-53]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Crate-publishing.yml](.github/workflows/Crate-publishing.yml)
- [.github/workflows/Nuget-publishing.yml](.github/workflows/Nuget-publishing.yml)
- [.github/workflows/build-uc2.yml](.github/workflows/build-uc2.yml)
- [.github/workflows/build-wheels-publish.yml](.github/workflows/build-wheels-publish.yml)
- [.github/workflows/prerelease.yml](.github/workflows/prerelease.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/zigbuild.yml](.github/workflows/zigbuild.yml)
- [bindings/go/unicorn/cgo.go](bindings/go/unicorn/cgo.go)
- [bindings/go/unicorn/cgo_dynamic.go](bindings/go/unicorn/cgo_dynamic.go)
- [bindings/go/unicorn/cgo_static.go](bindings/go/unicorn/cgo_static.go)
- [bindings/python/pyproject.toml](bindings/python/pyproject.toml)
- [bindings/python/setup.py](bindings/python/setup.py)
- [bindings/python/unicorn/__init__.py](bindings/python/unicorn/__init__.py)
- [bindings/python/unicorn/unicorn.py](bindings/python/unicorn/unicorn.py)
- [cmake/bundle_static.cmake](cmake/bundle_static.cmake)

</details>



This page documents how Unicorn Engine is packaged and distributed through various package managers. It covers the package formats, distribution channels, CI/CD pipelines for automated publishing, and how to access Unicorn Engine from different ecosystems. For information about building Unicorn from source, see [Building from Source](5.1).

## Overview of Distribution Methods

Unicorn Engine is distributed through several official package managers to support multiple programming language ecosystems:

- **Python**: Distributed via PyPI (Python Package Index) using `cibuildwheel`.
- **Rust**: Distributed via Crates.io (`unicorn-engine` and `unicorn-engine-sys`).
- **.NET**: Distributed via NuGet (`UnicornEngine.Unicorn`).
- **Source/Binary Releases**: Distributed via GitHub Releases.

These distribution methods are supported by a comprehensive CI/CD pipeline that automates building, testing, and publishing.

Sources: [.github/workflows/build-wheels-publish.yml:1-30](), [.github/workflows/Nuget-publishing.yml:1-20](), [.github/workflows/Crate-publishing.yml:1-19]()

## Distribution Architecture

The diagram below shows the relationship between the core Unicorn library and its language-specific distribution packages:

```mermaid
flowchart TB
    subgraph "Core C Library"
        UC["Unicorn Engine Core (uc.c)"]
    end
    
    subgraph "Language Bindings"
        PY["Python Bindings<br>bindings/python/"]
        RS["Rust Bindings<br>bindings/rust/"]
        NET[".NET Bindings<br>bindings/dotnet/"]
        OTH["Other Bindings (Go, Java, etc)"]
    end
    
    subgraph "Package Managers"
        PYPI["PyPI (unicorn-engine)"]
        CRATES["Crates.io (unicorn-engine)"]
        NUGET["NuGet (UnicornEngine.Unicorn)"]
        GH["GitHub Releases"]
    end
    
    UC --> PY
    UC --> RS
    UC --> NET
    UC --> OTH
    
    PY --> PYPI
    RS --> CRATES
    NET --> NUGET
    UC --> GH
```

Sources: [bindings/python/setup.py:149-153](), [.github/workflows/Crate-publishing.yml:59-64](), [.github/workflows/Nuget-publishing.yml:1-2]()

## CI/CD Pipeline for Distribution

Unicorn Engine uses GitHub Actions to automate the build and distribution process. The following diagram illustrates the CI/CD pipeline for package distribution:

```mermaid
flowchart TB
    GIT["Git Repository<br>unicorn-engine/unicorn"] --> |"push/tag"| CI["CI Build Workflow<br>build-uc2.yml"]
    
    CI --> ARTIFACTS["Build Artifacts<br>(Libraries for multiple platforms)"]
    
    ARTIFACTS --> |"Tagged release<br>or manual trigger"| PY_DIST["Python Wheel Builder<br>build-wheels-publish.yml"]
    ARTIFACTS --> |"Tagged release<br>or manual trigger"| NUGET_DIST["NuGet Package Builder<br>Nuget-publishing.yml"]
    ARTIFACTS --> |"Tagged release<br>or manual trigger"| RUST_DIST["Rust Crate Builder<br>Crate-publishing.yml"]
    ARTIFACTS --> |"Manual trigger"| GH_REL["GitHub Release Builder<br>release.yml"]

    PY_DIST --> PYPI["PyPI<br>unicorn-engine package"]
    NUGET_DIST --> NUGET["NuGet<br>UnicornEngine.Unicorn package"]
    RUST_DIST --> CRATES["Crates.io<br>unicorn-rs crate"]
    GH_REL --> GH["GitHub Releases<br>Binary distributions"]
```

Sources: [.github/workflows/build-uc2.yml:1-35](), [.github/workflows/build-wheels-publish.yml:1-35](), [.github/workflows/Nuget-publishing.yml:1-34](), [.github/workflows/Crate-publishing.yml:1-24](), [.github/workflows/release.yml:1-9]()

## Python Package Distribution (PyPI)

The Python bindings are the primary distribution for end-users. They are managed via `setup.py` and `pyproject.toml`.

### Package Structure and Build Logic

The Python package uses a custom build process in `setup.py` to ensure the native library is available.

- **`CustomBuild`**: Overrides `build_py` to call `build_libraries()` if `LIBUNICORN_PATH` is not set [bindings/python/setup.py:139-146]().
- **`build_libraries()`**: Triggers a CMake build of the core engine. It checks for prebuilt libraries in a `prebuilt/` directory first [bindings/python/setup.py:78-97]().
- **`copy_sources()`**: Used during source distribution (`sdist`) to bundle the entire Unicorn C source tree into the Python package so it can be compiled on the fly by the user [bindings/python/setup.py:40-75]().

### Automated Wheel Building

The `build-wheels-publish.yml` workflow uses `cibuildwheel` to generate binary wheels for a massive matrix of platforms:
- **Linux**: `manylinux` and `musllinux` for `x86_64`, `i686`, and `aarch64` [.github/workflows/build-wheels-publish.yml:45-56]().
- **macOS**: `x86_64` (macOS 13) and `arm64` (macOS 14) [.github/workflows/build-wheels-publish.yml:57-58]().
- **Windows**: `AMD64` and `x86` using MSVC [.github/workflows/build-wheels-publish.yml:59-60]().

The workflow also includes a "hack" to re-tag Python 3.7 wheels for Python 2.7 compatibility [.github/workflows/build-wheels-publish.yml:129-135]().

Sources: [bindings/python/setup.py:1-153](), [.github/workflows/build-wheels-publish.yml:37-61](), [bindings/python/pyproject.toml:1-30]()

## .NET Package Distribution (NuGet)

The NuGet distribution focuses on providing a single package containing native binaries for major operating systems.

### Build and Packaging

The `Nuget-publishing.yml` workflow builds Unicorn using MSVC on Windows (32-bit and 64-bit) with static CRT (`/MT`) to minimize dependencies [.github/workflows/Nuget-publishing.yml:35-126](). It also builds on Ubuntu and macOS to gather the necessary `.so` and `.dylib` files [.github/workflows/Nuget-publishing.yml:142-237]().

Sources: [.github/workflows/Nuget-publishing.yml:1-237]()

## Rust Package Distribution (Crates.io)

Unicorn provides two crates: `unicorn-engine-sys` (low-level FFI) and `unicorn-engine` (high-level wrapper).

The `Crate-publishing.yml` workflow automates the publication to Crates.io when a tag is pushed. It verifies the build across Windows, Ubuntu, and macOS before publishing [.github/workflows/Crate-publishing.yml:25-58]().

Sources: [.github/workflows/Crate-publishing.yml:59-64]()

## Release Asset Management

For users not using a package manager, Unicorn provides standalone artifacts via GitHub Releases.

```mermaid
flowchart LR
    subgraph "Release Assets"
        WIN_BIN["windows-msvc-shared.7z"]
        WIN_STATIC["windows-msvc-static.7z"]
        LINUX_BIN["ubuntu-cmake-shared.7z"]
        MACOS_BIN["macos-cmake-shared.7z"]
    end
    
    BUILD_UC2["build-uc2.yml"] --> |"Produces"| WIN_BIN
    BUILD_UC2 --> |"Produces"| WIN_STATIC
    RELEASE_WF["release.yml"] --> |"Downloads from CI"| WIN_BIN
    RELEASE_WF --> |"Uploads to GH"| GH_REL["GitHub Release Page"]
```

The `release.yml` and `prerelease.yml` workflows download artifacts produced by the main `build-uc2.yml` workflow and attach them to a new GitHub Release [.github/workflows/release.yml:33-53](), [.github/workflows/prerelease.yml:33-53]().

Sources: [.github/workflows/build-uc2.yml:36-126](), [.github/workflows/release.yml:1-53]()

## Version Management

Version information is synchronized across bindings via `unicorn_const.py`, which is typically generated from the core C headers. In Python, the version is exposed through the `__version__` string [bindings/python/unicorn/unicorn.py:9](), derived from `UC_VERSION_MAJOR`, `MINOR`, and `PATCH` [bindings/python/unicorn/unicorn.py:3-7]().

Sources: [bindings/python/unicorn/unicorn.py:1-15](), [bindings/python/unicorn/__init__.py:1-5]()

---

# Page: Testing and Examples

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/Testing.md](docs/Testing.md)
- [samples/Makefile](samples/Makefile)
- [tests/README.md](tests/README.md)
- [tests/regress/Makefile](tests/regress/Makefile)
- [tests/regress/map_crash.c](tests/regress/map_crash.c)
- [tests/regress/map_write.c](tests/regress/map_write.c)
- [tests/regress/rw_hookstack.c](tests/regress/rw_hookstack.c)
- [tests/regress/sigill.c](tests/regress/sigill.c)
- [tests/regress/sigill2.c](tests/regress/sigill2.c)
- [tests/regress/sysenter_hook_x86.c](tests/regress/sysenter_hook_x86.c)
- [tests/regress/x86_vex](tests/regress/x86_vex)

</details>



This page documents the testing infrastructure and example code available in the Unicorn Engine project. It covers the organization of unit tests, sample code examples, and how these components can be used to understand Unicorn's capabilities and verify its functionality.

For information about the API itself, see [Core API](#2), and for development guidelines and contribution processes, see [Development and Contributing](#8).

## Testing Architecture

The Unicorn Engine employs a multi-layered testing strategy to ensure stability across supported architectures. The testing infrastructure consists of C-based unit tests, regression tests in multiple languages, and fuzzing drivers.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        UnitTests["Unit Tests (tests/unit/)"]
        RegressTests["Regression Tests (tests/regress/)"]
        Fuzzing["Fuzzing (tests/fuzz/)"]
        Samples["Sample Code (samples/)"]
    end
    
    subgraph "Test Execution"
        C_Runner["C/C++ Runner"]
        Py_Runner["Python Runner"]
        OSS_Fuzz["OSS-Fuzz Infrastructure"]
    end
    
    UnitTests --> C_Runner
    RegressTests --> C_Runner
    RegressTests --> Py_Runner
    Fuzzing --> OSS_Fuzz
    Samples --> C_Runner
```

Sources: [docs/Testing.md:1-9](), [tests/regress/Makefile:1-24](), [samples/Makefile:1-100]()

## Unit Tests
*For details, see [Unit Tests](#6.1)*

Unicorn 2 introduced a formal C unit testing framework located in `tests/unit/`. These tests focus on verifying the core engine and specific architecture behaviors using a lightweight framework defined in `unicorn_test.h`.

### Unit Test Structure
Each architecture has its own test suite (e.g., `test_arm.c`, `test_x86.c`). A typical test initializes the engine, maps memory, writes instructions, and validates register states using macros like `TEST_CHECK()` and `OK()`.

Sources: [docs/Testing.md:5-5](), [tests/unit/test_arm.c:15-34](), [tests/unit/test_arm64.c:20-57]()

## Sample Code
*For details, see [Sample Code](#6.2)*

The `samples/` directory contains practical demonstrations of Unicorn's features. These serve as a primary reference for developers learning how to integrate the engine into their own projects.

### Sample Organization
Samples are categorized by architecture and specific feature sets:
- **Architecture Samples**: `sample_x86.c`, `sample_arm.c`, `sample_mips.c`, etc., showing basic setup for each CPU.
- **Feature Demos**: `mem_apis.c` for memory management and `shellcode.c` for practical execution of arbitrary payloads.

```mermaid
flowchart LR
    subgraph "samples/ Directory"
        direction TB
        X86["sample_x86.c"]
        ARM["sample_arm.c"]
        MMU["sample_mmu.c"]
        MEM["mem_apis.c"]
        BATCH["sample_batch_reg.c"]
    end

    subgraph "Code Entities"
        uc_open["uc_open()"]
        uc_mem_map["uc_mem_map()"]
        uc_reg_write["uc_reg_write()"]
        uc_emu_start["uc_emu_start()"]
    end

    X86 -.-> uc_open
    MEM -.-> uc_mem_map
    BATCH -.-> uc_reg_write
    ARM -.-> uc_emu_start
```

Sources: [samples/Makefile:64-96](), [samples/sample_x86.c:1-650](), [samples/mem_apis.c:1-270]()

## Regression Tests and Fuzzing
*For details, see [Regression Tests and Fuzzing](#6.3)*

### Regression Tests
The `tests/regress/` directory contains tests designed to prevent the reintroduction of previously fixed bugs. These tests often target specific edge cases found in real-world usage, such as `map_crash.c` or `rw_hookstack.c`.

| Test File | Purpose |
|-----------|---------|
| `map_crash.c` | Verifies memory mapping stability [tests/regress/map_crash.c:1-32]() |
| `rw_hookstack.c` | Tests memory read/write hooks on stack memory [tests/regress/rw_hookstack.c:12-33]() |
| `sigill.c` | Verifies handling of illegal instructions [tests/regress/sigill.c:9-17]() |
| `sysenter_hook_x86.c` | Specifically tests x86 `SYSENTER` instruction hooking [tests/regress/sysenter_hook_x86.c:11-14]() |

### Fuzzing
Unicorn integrates with **OSS-Fuzz** to perform continuous automated testing. The drivers in `tests/fuzz/` provide multi-architecture fuzzing targets that feed random data into the emulator to identify crashes or hangs.

```mermaid
flowchart TD
    subgraph "Fuzzing Loop"
        Fuzzer["Fuzzer (LibFuzzer/AFL)"]
        Driver["Fuzz Driver (tests/fuzz/)"]
        Target["uc_emu_start()"]
    end
    
    Fuzzer -- "Mutated Input" --> Driver
    Driver -- "uc_mem_write" --> Target
    Target -- "Crash/Timeout" --> Fuzzer
```

Sources: [docs/Testing.md:8-8](), [tests/regress/rw_hookstack.c:78-78](), [tests/regress/sysenter_hook_x86.c:39-42]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/mips.h](include/unicorn/mips.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/softmmu/memory.c](qemu/softmmu/memory.c)
- [qemu/target/arm/arm_ldst.h](qemu/target/arm/arm_ldst.h)
- [qemu/target/arm/cpu.h](qemu/target/arm/cpu.h)
- [qemu/target/arm/helper.c](qemu/target/arm/helper.c)
- [qemu/target/arm/unicorn_arm.c](qemu/target/arm/unicorn_arm.c)
- [qemu/target/mips/unicorn.c](qemu/target/mips/unicorn.c)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_arm.c](tests/unit/test_arm.c)
- [tests/unit/test_arm64.c](tests/unit/test_arm64.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_mips.c](tests/unit/test_mips.c)
- [tests/unit/test_riscv.c](tests/unit/test_riscv.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [tests/unit/unicorn_test.h](tests/unit/unicorn_test.h)
- [uc.c](uc.c)

</details>



This page documents the unit testing framework used in Unicorn Engine, explaining how tests are organized, structured, and executed. It covers the architecture-specific test suites and common testing patterns used to validate the emulation features.

## Overview

Unicorn Engine uses a comprehensive unit testing system to verify correctness of emulation across different CPU architectures. The unit tests validate core functionality such as:

- Instruction emulation
- Memory access and mapping
- Register operations
- Hook systems
- CPU state management
- Architecture-specific features

The tests are organized by CPU architecture, with dedicated test files for x86, ARM, ARM64, RISC-V, MIPS, and other supported architectures.

## Testing Framework Architecture

The testing system uses a lightweight testing framework based on `acutest.h` with a simple registration mechanism and a set of common macros for test assertions.

### Test Entity Space Mapping

The following diagram maps the logical testing components to their physical code entities within the `tests/unit/` directory.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Framework["Test Framework Core"]
        Suite["Architecture Test Suites"]
        Helper["Common Setup Helpers"]
        Runner["Test Execution"]
    end

    subgraph "Code Entity Space"
        Framework --- H_UNIT["tests/unit/unicorn_test.h"]
        Suite --- C_X86["tests/unit/test_x86.c"]
        Suite --- C_ARM["tests/unit/test_arm.c"]
        Suite --- C_ARM64["tests/unit/test_arm64.c"]
        Suite --- C_RISCV["tests/unit/test_riscv.c"]
        Suite --- C_MEM["tests/unit/test_mem.c"]
        Suite --- C_CTL["tests/unit/test_ctl.c"]
        Helper --- FN_SETUP["uc_common_setup()"]
        Helper --- FN_QT["QuickTest_run()"]
        Runner --- MACRO_OK["OK() macro"]
        Runner --- MACRO_CHECK["TEST_CHECK() macro"]
    end
```

Sources: [tests/unit/test_x86.c:1-17](), [tests/unit/test_arm.c:1-13](), [tests/unit/test_ctl.c:68-74](), [tests/unit/test_mem.c:1-25]()

### Common Macros and Helpers

The testing framework provides several helper macros for test assertions defined in `unicorn_test.h`:

- `OK()` - Validates that a Unicorn API call returns `UC_ERR_OK`. [tests/unit/test_x86.c:14-16]()
- `TEST_CHECK()` - Validates that a condition is true (provided by `acutest.h`). [tests/unit/test_x86.c:123-124]()
- `uc_assert_err()` - Validates that a Unicorn API call returns a specific error code. [tests/unit/test_mem.c:11-12]()

## Test Case Structure

A typical test case in the Unicorn Engine follows a standard lifecycle: initialization, mapping, execution, and validation.

### The QuickTest Pattern (x86)
For x86, a specialized `QuickTest` structure is used to rapidly define instruction tests by specifying input registers, code, and expected output registers.

```mermaid
sequenceDiagram
    participant T as QuickTest_run
    participant U as uc_open
    participant M as uc_mem_map/write
    participant R as uc_reg_write
    participant E as uc_emu_start
    participant V as uc_reg_read/TEST_CHECK

    T->>U: Initialize (UC_ARCH_X86, mode)
    T->>M: Map 1MB at MEM_BASE
    T->>M: Write code to MEM_TEXT
    T->>R: Setup Stack (ESP/RSP)
    T->>R: Load in_regs[] values
    T->>E: Start Emulation
    T->>V: Read out_regs[]
    T->>V: Compare with expected values
```

Sources: [tests/unit/test_x86.c:27-81]()

### Common Setup Pattern
Most architecture tests use `uc_common_setup` to handle boilerplate code:

1. **Initialization**: Call `uc_open` with target `uc_arch` and `uc_mode`. [tests/unit/test_arm.c:9]()
2. **CPU Selection**: Set specific models via `uc_ctl_set_cpu_model` (e.g., `UC_CPU_ARM_CORTEX_A15`). [tests/unit/test_arm.c:10]()
3. **Memory Setup**: Map a region using `uc_mem_map` and load shellcode via `uc_mem_write`. [tests/unit/test_arm.c:11-12]()

## Architecture-Specific Test Suites

### x86 Tests (`test_x86.c`)
Focuses on complex instruction behaviors and segment/register interactions.
- **Instruction Hooks**: Tests `UC_HOOK_INSN` for specific opcodes like `IN` and `OUT`. [tests/unit/test_x86.c:126-179]()
- **Memory Hooks**: Validates `UC_HOOK_MEM_READ_UNMAPPED` and callback behaviors. [tests/unit/test_x86.c:193-210]()

### ARM/ARM64 Tests (`test_arm.c`, `test_arm64.c`)
- **Mode Switching**: Verifies transitions between ARM and Thumb modes. [tests/unit/test_arm.c:37-53]()
- **IT Blocks**: Tests conditional execution in Thumb-2 via `test_arm_thumb_ite`. [tests/unit/test_arm.c:143-201]()
- **System Registers**: Tests ARM64 `MRS`/`MSR` instruction hooks and CP register access. [tests/unit/test_arm64.c:146-201]()
- **Code Patching**: Verifies cache invalidation requirements after modifying code in memory using `uc_ctl_remove_cache`. [tests/unit/test_arm64.c:89-119]()

### RISC-V Tests (`test_riscv.c`)
- **Variants**: Covers both `UC_MODE_RISCV32` and `UC_MODE_RISCV64`. [tests/unit/test_riscv.c:14-56]()
- **Floating Point**: Validates `fmv.d` and other FPU operations. [tests/unit/test_riscv.c:220-245]()

### MIPS Tests (`test_mips.c`)
- **Delay Slots**: Crucial tests for MIPS branch delay slot behavior, ensuring instructions in slots are executed even when stopping at a branch. [tests/unit/test_mips.c:52-130]()
- **Coprocessor 0**: Tests status register modifications to enable DSP extensions. [tests/unit/test_mips.c:132-163]()

## Specialized Testing Modules

### Memory Management (`test_mem.c`)
Dedicated to testing the core memory engine (found in `qemu/softmmu/memory.c`).
- **Region Splitting**: Tests `uc_mem_unmap` on partial segments. [tests/unit/test_mem.c:63-75]()
- **MMIO**: Validates callback-based memory-mapped I/O. [tests/unit/test_mem.c:77-119]()
- **Protection**: Verifies `uc_mem_protect` enforcement (Read/Write/Exec). [tests/unit/test_mem.c:38-61]()

### Control API (`test_ctl.c`)
Validates the `uc_ctl` interface for advanced engine configuration.
- **Exits**: Tests the ability to set multiple exit addresses via `uc_ctl_set_exits`. [tests/unit/test_ctl.c:92-126]()
- **Cache Management**: Tests JIT/TCG cache performance and manual eviction. [tests/unit/test_ctl.c:145-176]()
- **Page Size**: Verifies dynamic page size configuration for ARM/ARM64. [tests/unit/test_ctl.c:179-222]()

## Execution and Registration

Tests are registered in a `TEST_LIST` array at the end of each test file.

| Architecture | Test File | Key Macro/Struct |
| :--- | :--- | :--- |
| **x86** | `tests/unit/test_x86.c` | `QuickTest` |
| **ARM** | `tests/unit/test_arm.c` | `uc_common_setup` |
| **Memory** | `tests/unit/test_mem.c` | `uc_assert_err` |
| **Control** | `tests/unit/test_ctl.c` | `GEN_SIMPLE_READ_TEST` |

Sources: [tests/unit/test_x86.c:27]() , [tests/unit/test_ctl.c:76]() , [tests/unit/test_arm.c:6]()

---

# Page: Sample Code

# Sample Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [samples/Makefile](samples/Makefile)
- [samples/mem_apis.c](samples/mem_apis.c)
- [samples/sample_arm.c](samples/sample_arm.c)
- [samples/sample_arm64.c](samples/sample_arm64.c)
- [samples/sample_batch_reg.c](samples/sample_batch_reg.c)
- [samples/sample_m68k.c](samples/sample_m68k.c)
- [samples/sample_mips.c](samples/sample_mips.c)
- [samples/sample_sparc.c](samples/sample_sparc.c)
- [samples/sample_x86.c](samples/sample_x86.c)
- [samples/sample_x86_32_gdt_and_seg_regs.c](samples/sample_x86_32_gdt_and_seg_regs.c)
- [samples/shellcode.c](samples/shellcode.c)
- [tests/regress/Makefile](tests/regress/Makefile)
- [tests/regress/map_crash.c](tests/regress/map_crash.c)
- [tests/regress/map_write.c](tests/regress/map_write.c)
- [tests/regress/rw_hookstack.c](tests/regress/rw_hookstack.c)
- [tests/regress/sigill.c](tests/regress/sigill.c)
- [tests/regress/sigill2.c](tests/regress/sigill2.c)
- [tests/regress/sysenter_hook_x86.c](tests/regress/sysenter_hook_x86.c)
- [tests/regress/x86_vex](tests/regress/x86_vex)

</details>



This page provides an overview and explanation of the sample code included with the Unicorn Engine to demonstrate its practical usage. These examples showcase how to initialize the emulator, execute code, use hooks for monitoring execution, manipulate memory, access registers, and other key features across various CPU architectures.

For information about unit tests within the project, see [Unit Tests](6.1).

## Overview of Sample Structure

Unicorn Engine includes sample code for all supported architectures, with each sample following a similar pattern:

1.  Initialize the emulator with architecture and mode specifications.
2.  Map memory for code and data.
3.  Write machine code to emulated memory.
4.  Set up registers with initial values.
5.  Add hooks for monitoring execution.
6.  Start emulation.
7.  Read register values and other state after emulation.
8.  Clean up resources.

### Sample Code Files Organization

```mermaid
graph TD
    subgraph "Architecture-Specific Samples"
        A["sample_x86.c"] --> X["X86/X86_64 Emulation"]
        B["sample_arm.c"] --> Y["ARM Emulation"]
        C["sample_arm64.c"] --> Z["ARM64 Emulation"]
        D["sample_sparc.c"] --> S["SPARC Emulation"]
        E["sample_mips.c"] --> M["MIPS Emulation"]
        F["sample_m68k.c"] --> G["M68K Emulation"]
    end
    
    subgraph "Feature-Specific Samples"
        mem["mem_apis.c"] --> MF["Memory Management Features"]
        shell["shellcode.c"] --> SF["Syscall Tracing and Shellcode Emulation"]
        mmu["sample_mmu.c"] --> MMUF["MMU and Page Table Demos"]
        batch["sample_batch_reg.c"] --> BR["Batch Register API"]
    end
```

Sources: [samples/sample_x86.c](), [samples/sample_arm.c](), [samples/sample_arm64.c](), [samples/sample_sparc.c](), [samples/sample_mips.c](), [samples/sample_m68k.c](), [samples/mem_apis.c](), [samples/shellcode.c](), [samples/Makefile:82-95]()

## Common Code Structure

Most of the samples follow a similar structural flow, which represents the typical usage pattern of the Unicorn Engine:

```mermaid
sequenceDiagram
    participant App as "Application (C/Python)"
    participant UC as "uc_engine handle"
    participant Mem as "Memory Subsystem"
    participant Exec as "uc_emu_start"
    participant Hook as "Hook Callback"
    
    App->>UC: uc_open(arch, mode, &uc)
    UC-->>App: Return uc_err
    
    App->>Mem: uc_mem_map(address, size, perms)
    App->>Mem: uc_mem_write(address, code, size)
    
    App->>UC: uc_reg_write(UC_ARCH_REG_ID, &val)
    
    App->>Hook: uc_hook_add(UC_HOOK_TYPE, callback, user_data)
    
    App->>Exec: uc_emu_start(begin, end, timeout, count)
    
    loop TCG Execution
        Exec->>Mem: Fetch Instruction
        Exec->>Exec: Execute
        
        alt Hook triggered
            Exec->>Hook: Trigger callback
            Hook-->>App: Execute user logic
        end
    end
    
    Exec-->>App: Emulation finished
    
    App->>UC: uc_reg_read(UC_ARCH_REG_ID, &val)
    
    App->>UC: uc_close(uc)
```

Sources: [samples/sample_x86.c:282-350](), [samples/sample_arm.c:42-96](), [samples/sample_arm64.c:92-144]()

## X86/X86_64 Sample Code

The `sample_x86.c` file contains comprehensive examples, demonstrating many features through various test functions.

### Basic X86 Emulation

The `test_i386()` function demonstrates basic x86 emulation:
*   **Engine initialization**: [samples/sample_x86.c:298-303]()
*   **Memory mapping**: Maps 2MB at `ADDRESS` (0x1000000) [samples/sample_x86.c:306]()
*   **Register setup**: Sets `EAX`, `EBX`, `ECX`, `EDX` [samples/sample_x86.c:314-318]()
*   **Hooks**: Adds `UC_HOOK_BLOCK` and `UC_HOOK_CODE` [samples/sample_x86.c:321-324]()
*   **Execution**: Runs `X86_CODE32` [samples/sample_x86.c:327-331]()

### Segmentation and GDT

The `sample_x86_32_gdt_and_seg_regs.c` file demonstrates advanced x86 system programming:
*   **GDT Setup**: Defines a `SegmentDescriptor` struct and initializes it for code, data, and FS segments [samples/sample_x86_32_gdt_and_seg_regs.c:28-63](), [samples/sample_x86_32_gdt_and_seg_regs.c:206-210]()
*   **GDTR**: Configures the `uc_x86_mmr` (Memory Management Register) for the GDTR [samples/sample_x86_32_gdt_and_seg_regs.c:203-204]()
*   **Segment Registers**: Writes selectors to `CS`, `SS`, `DS`, `ES`, `FS` [samples/sample_x86_32_gdt_and_seg_regs.c:223-228]()

## ARM and ARM64 Sample Code

### ARM 32-bit and Thumb

*   **ARM Mode**: Basic emulation using `UC_MODE_ARM` [samples/sample_arm.c:56]()
*   **Thumb Mode**: Emulation using `UC_MODE_THUMB`. Note that the start address must have the LSB set (`ADDRESS | 1`) to signal Thumb mode to the engine [samples/sample_arm.c:109](), [samples/sample_arm.c:134]()
*   **IT Blocks**: Demonstrates Thumb conditional execution (IT blocks) [samples/sample_arm.c:315-391]()

### ARM64 (AArch64)

*   **PAC and High Memory**: Demonstrates fetching data from high addresses (e.g., `0x10000000000000`) [samples/sample_arm64.c:48-52]()
*   **Coprocessor Registers**: Reading system registers like `SCTLR_EL1` by defining `uc_arm64_cp_reg` parameters [samples/sample_arm64.c:200-236]()

## Memory API Demos (`mem_apis.c`)

This sample demonstrates fine-grained memory control:
*   **NX (No-Execute)**: Shows how emulation fails when fetching from memory without `UC_PROT_EXEC` [samples/mem_apis.c:120-194]()
*   **Dynamic Protection**: Using `uc_mem_protect` inside a hook to change permissions mid-execution [samples/mem_apis.c:56-62]()
*   **Unmapping**: Using `uc_mem_unmap` to remove memory regions [samples/mem_apis.c:64-70]()

## Shellcode and Syscalls (`shellcode.c`)

This sample demonstrates how to handle software interrupts/syscalls:
*   **Hook Interrupts**: Uses `UC_HOOK_INTR` to catch `int 0x80` [samples/shellcode.c:129]()
*   **Syscall Dispatch**: The `hook_intr` callback reads `EAX` to determine the syscall number (e.g., `sys_exit`=1, `sys_write`=4) [samples/shellcode.c:63-92]()
*   **Memory Inspection**: Reads the buffer content from the guest memory during a `sys_write` call [samples/shellcode.c:81-85]()

## Batch Register API (`sample_batch_reg.c`)

For performance-critical applications, Unicorn provides a batch API to read/write multiple registers in a single call:
*   **Batch Write**: Uses `uc_reg_write_batch` with arrays of IDs and value pointers [samples/sample_batch_reg.c:54]()
*   **Batch Read**: Uses `uc_reg_read_batch` to retrieve multiple register states at once [samples/sample_batch_reg.c:78]()

## Summary of Callback Patterns

```mermaid
graph LR
    subgraph "Callback Functions"
        CB_CODE["hook_code"]
        CB_MEM["hook_mem_invalid"]
        CB_INTR["hook_intr"]
    end

    subgraph "Engine Events"
        EV_CODE["Instruction Execution"]
        EV_MEM["Unmapped Access"]
        EV_INTR["Software Interrupt"]
    end

    EV_CODE -- "UC_HOOK_CODE" --> CB_CODE
    EV_MEM -- "UC_HOOK_MEM_INVALID" --> CB_MEM
    EV_INTR -- "UC_HOOK_INTR" --> CB_INTR

    CB_CODE -- "uc_reg_read" --> State["Analyze State"]
    CB_MEM -- "uc_mem_map" --> Fix["Fixup Memory"]
    CB_INTR -- "uc_emu_stop" --> Stop["Terminate"]
```

Sources: [samples/sample_x86.c:66-80](), [samples/sample_x86.c:100-116](), [samples/shellcode.c:50-93]()

## Error Handling Pattern

Most samples follow a consistent error handling pattern using `uc_strerror` to provide human-readable feedback:

```c
err = uc_emu_start(uc, ADDRESS, ADDRESS + size, 0, 0);
if (err) {
    printf("Failed on uc_emu_start() with error returned %u: %s\n", 
           err, uc_strerror(err));
}
```

Sources: [samples/sample_x86.c:327-334](), [samples/shellcode.c:138-141]()

---

# Page: Regression Tests and Fuzzing

# Regression Tests and Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [samples/Makefile](samples/Makefile)
- [tests/fuzz/Makefile](tests/fuzz/Makefile)
- [tests/fuzz/dlcorpus.sh](tests/fuzz/dlcorpus.sh)
- [tests/fuzz/onedir.c](tests/fuzz/onedir.c)
- [tests/regress/00opcode_uc_crash.c](tests/regress/00opcode_uc_crash.c)
- [tests/regress/Makefile](tests/regress/Makefile)
- [tests/regress/arm_movr12_hang.py](tests/regress/arm_movr12_hang.py)
- [tests/regress/block_test.c](tests/regress/block_test.c)
- [tests/regress/core_ctl.py](tests/regress/core_ctl.py)
- [tests/regress/eflags_nosync.c](tests/regress/eflags_nosync.c)
- [tests/regress/emu_clear_errors.c](tests/regress/emu_clear_errors.c)
- [tests/regress/emu_stop_in_hook_overrun.c](tests/regress/emu_stop_in_hook_overrun.c)
- [tests/regress/hook_extrainvoke.c](tests/regress/hook_extrainvoke.c)
- [tests/regress/init.py](tests/regress/init.py)
- [tests/regress/invalid_read_in_cpu_tb_exec.c](tests/regress/invalid_read_in_cpu_tb_exec.c)
- [tests/regress/map_crash.c](tests/regress/map_crash.c)
- [tests/regress/map_write.c](tests/regress/map_write.c)
- [tests/regress/mips_branch_likely_issue.c](tests/regress/mips_branch_likely_issue.c)
- [tests/regress/mips_delay_slot_code_hook.c](tests/regress/mips_delay_slot_code_hook.c)
- [tests/regress/nr_mem_test.c](tests/regress/nr_mem_test.c)
- [tests/regress/potential_memory_leak.py](tests/regress/potential_memory_leak.py)
- [tests/regress/rep_movsb.c](tests/regress/rep_movsb.c)
- [tests/regress/ro_mem_test.c](tests/regress/ro_mem_test.c)
- [tests/regress/rw_hookstack.c](tests/regress/rw_hookstack.c)
- [tests/regress/sigill.c](tests/regress/sigill.c)
- [tests/regress/sigill2.c](tests/regress/sigill2.c)
- [tests/regress/sysenter_hook_x86.c](tests/regress/sysenter_hook_x86.c)
- [tests/regress/threaded_emu_start.c](tests/regress/threaded_emu_start.c)
- [tests/regress/timeout_segfault.c](tests/regress/timeout_segfault.c)
- [tests/regress/translator_buffer.py](tests/regress/translator_buffer.py)
- [tests/regress/x86_vex](tests/regress/x86_vex)

</details>



The Unicorn Engine maintains a robust testing infrastructure designed to ensure architectural correctness and prevent regressions during the integration of QEMU updates or internal API changes. This infrastructure is divided into two primary components: the regression test suite (supporting both C and Python) and a fuzzing framework integrated with OSS-Fuzz.

## Regression Test Suite

The regression suite, located in `tests/regress/`, consists of targeted tests that reproduce specific historical bugs or verify complex architectural behaviors (e.g., MIPS delay slots, X86 segmentation, or multi-threaded engine initialization).

### C Regression Tests
C-based regression tests are standalone executables that link against `libunicorn`. They are typically used for low-level behavior verification, such as memory mapping edge cases or signal handling.

*   **Build System**: The `tests/regress/Makefile` manages the compilation of all `.c` files in the directory. It includes the Unicorn headers [tests/regress/Makefile:1]() and links against the main library using `-lunicorn` [tests/regress/Makefile:3]().
*   **Execution**: Tests can be run individually or via `make test` [tests/regress/Makefile:18]().

#### Key Test Examples
| Test File | Purpose |
|:---|:---|
| `mips_delay_slot_code_hook.c` | Verifies that `UC_HOOK_CODE` is correctly triggered for instructions residing in MIPS branch delay slots [tests/regress/mips_delay_slot_code_hook.c:1-10](). |
| `threaded_emu_start.c` | Ensures that `uc_open` and `uc_emu_start` can be called from different threads, testing the engine's global mutex handling [tests/regress/threaded_emu_start.c:1-15](). |
| `emu_stop_in_hook_overrun.c` | Checks if `uc_emu_stop()` correctly halts execution at the current instruction without "overrunning" to the next one [tests/regress/emu_stop_in_hook_overrun.c:1-4](). |
| `invalid_read_in_cpu_tb_exec.c` | Tests stability when an invalid memory read occurs during the execution of a TranslationBlock [tests/regress/invalid_read_in_cpu_tb_exec.c:7-11](). |

### Python Regression Tests
Python tests leverage the `unicorn` bindings and the standard `unittest` framework. These are often used for higher-level API testing and verifying the `uc_ctl` interface.

*   **Integration**: Tests typically import `regress` (from `tests/regress/regress.py`) and `unicorn` [tests/regress/translator_buffer.py:3-7]().
*   **Example: `translator_buffer.py`**: This test verifies the management of the TCG (Tiny Code Generator) buffer. It uses `mu.ctl_set_tcg_buffer_size(1 * 1024 * 1024)` to configure the JIT cache and then executes code across varying memory ranges to stress the JIT [tests/regress/translator_buffer.py:21-90]().

### Data Flow: C Regression Test Execution
The following diagram illustrates how a typical C regression test interacts with the Unicorn Core.

**Regression Test Lifecycle**
```mermaid
graph TD
    subgraph "Test_Space (tests/regress/)"
        A["main()"] --> B["uc_open()"]
        B --> C["uc_mem_map()"]
        C --> D["uc_hook_add()"]
        D --> E["uc_emu_start()"]
    end

    subgraph "Core_Engine (uc.c)"
        E --> F["Core Emulation Loop"]
        F --> G["Instruction Hook Callback"]
    end

    G --> H["Test Hook Function"]
    H -- "Check State" --> I{"Pass/Fail"}
```
**Sources:** [tests/regress/mips_delay_slot_code_hook.c:60-123](), [tests/regress/rw_hookstack.c:35-106]()

---

## Fuzzing Framework

Unicorn utilizes fuzzing to discover crashes, hangs, and memory leaks that are difficult to find via manual testing. The engine is integrated into **OSS-Fuzz**, Google's continuous fuzzing service.

### Multi-Architecture Fuzz Drivers
The fuzzing infrastructure is located in `tests/fuzz/`. Unlike standard tests, fuzzers take a stream of "random" data as input and map it to Unicorn API calls or guest machine code.

*   **OSS-Fuzz Integration**: The `Makefile` in `tests/fuzz/` provides targets for building fuzzing binaries compatible with LLVM's `libFuzzer` [tests/fuzz/Makefile:1-24]().
*   **Target Drivers**: Fuzzers are designed to target specific components:
    *   **Instruction Fuzzing**: Feeding random bytes into `uc_emu_start` to find decoding vulnerabilities.
    *   **API Fuzzing**: Randomly calling `uc_mem_map`, `uc_reg_write`, and `uc_hook_add` to find state-machine inconsistencies.

### Fuzzing Implementation Details
The fuzzers utilize a "one-directory" approach for corpus management, where the `onedir.c` utility helps in processing large sets of input files during local fuzzing sessions.

**Fuzzing Data Flow**
```mermaid
graph LR
    subgraph "Fuzzer_Input"
        Input["Raw Byte Stream"]
    end

    subgraph "Fuzz_Driver (tests/fuzz/)"
        Driver["LLVMFuzzerTestOneInput()"]
        Parser["Arch/Mode Parser"]
    end

    subgraph "Unicorn_API"
        UC["uc_open"]
        MEM["uc_mem_map"]
        EMU["uc_emu_start"]
    end

    Input --> Driver
    Driver --> Parser
    Parser --> UC
    Parser --> MEM
    Driver --> EMU
```
**Sources:** [tests/fuzz/Makefile:1-10](), [tests/fuzz/onedir.c:1-5]()

---

## Comparison of Testing Approaches

| Feature | Unit Tests (`tests/unit`) | Regression Tests (`tests/regress`) | Fuzzing (`tests/fuzz`) |
|:---|:---|:---|:---|
| **Scope** | Internal functions/components | Reported bugs and API behavior | Edge cases and security |
| **Input** | Hardcoded values | Specific code blobs/sequences | Randomized byte streams |
| **Language** | C (cmocka) | C and Python | C / C++ |
| **Goal** | Component correctness | Stability over time | Robustness and crash-proofing |

**Sources:** [tests/regress/Makefile:1-24](), [samples/Makefile:61-95](), [tests/regress/translator_buffer.py:11-32]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msvc/config-host.h](msvc/config-host.h)
- [qemu/accel/tcg/translate-all.c](qemu/accel/tcg/translate-all.c)
- [qemu/configure](qemu/configure)
- [qemu/fpu/softfloat.c](qemu/fpu/softfloat.c)
- [qemu/include/fpu/softfloat.h](qemu/include/fpu/softfloat.h)
- [qemu/include/tcg/tcg-apple-jit.h](qemu/include/tcg/tcg-apple-jit.h)
- [qemu/include/tcg/tcg.h](qemu/include/tcg/tcg.h)
- [qemu/softmmu/cpus.c](qemu/softmmu/cpus.c)
- [qemu/tcg/optimize.c](qemu/tcg/optimize.c)
- [qemu/tcg/tcg.c](qemu/tcg/tcg.c)
- [samples/sample_all.sh](samples/sample_all.sh)
- [samples/sample_mmu.c](samples/sample_mmu.c)

</details>



This page covers advanced aspects of Unicorn Engine intended for power users and developers who need deeper understanding of the internal workings. The topics include QEMU integration, TCG (Tiny Code Generator), memory management internals, advanced control interfaces, and performance optimization techniques.

## QEMU Integration

Unicorn Engine is built on top of modified QEMU components, specifically using QEMU's CPU emulation capabilities without the full system device emulation. 

### Architecture Overview

Unicorn reuses QEMU's code translation and execution engines while providing a streamlined API focused on CPU emulation. It utilizes a namespacing system (e.g., `UNICORN_ARCH_POSTFIX`) to allow multiple architectures to coexist in the same binary.

```mermaid
flowchart TB
    subgraph "Unicorn Engine Layer"
        UC["uc_engine Handle<br>(uc_struct)"]
        UCH["Hook System<br>(struct list_head)"]
        UCM["Memory Management<br>(MemoryRegion)"]
    end
    
    subgraph "QEMU Core Components"
        TCG["TCG<br>(Tiny Code Generator)"]
        QCPU["CPUState / CPUArchState"]
        TLB["CPUTLB<br>(cputlb.c)"]
        MEM["SoftMMU<br>(AddressSpace)"]
    end
    
    UC --> UCH
    UC --> UCM
    UC --> QCPU
    
    QCPU --> TCG
    UCM --> MEM
    TCG --> TLB
```

Sources: [qemu/accel/tcg/translate-all.c:37-39](). [qemu/softmmu/cpus.c:32-34](). [qemu/include/tcg/tcg.h:28-35]().

### Core Integration Points

The main components from QEMU that Unicorn utilizes:

1. **TCG**: Translates guest architecture instructions to host architecture code.
2. **CPU Models**: Architecture-specific CPU implementations defined in `target/`.
3. **SoftMMU**: The software memory management unit that handles `MemoryRegion` and `FlatView`.
4. **CPUTLB**: The software Translation Lookaside Buffer used for fast virtual-to-physical address translation.

For details, see [QEMU Integration](#7.1).

Sources: [qemu/accel/tcg/translate-all.c:26-32](). [qemu/softmmu/cpus.c:151-162]().

## TCG (Tiny Code Generator)

The Tiny Code Generator (TCG) is the JIT engine of Unicorn, responsible for translating guest instructions into host-native code.

### Translation Block Lifecycle

Guest code is translated in chunks called `TranslationBlock` (TB). These are cached in a `code_gen_buffer` to avoid re-translation.

```mermaid
stateDiagram-v2
    [*] --> GuestCode: uc_emu_start()
    GuestCode --> TCG_Frontend: Translate to IR
    TCG_Frontend --> TCG_Optimizer: Optimize Ops
    TCG_Optimizer --> TCG_Backend: Generate Host Code
    TCG_Backend --> TB_Cache: Store in code_gen_buffer
    TB_Cache --> HostExecution: Execute TB
    HostExecution --> [*]: Branch/Exit
```

Sources: [qemu/tcg/tcg.c:26-27](). [qemu/tcg/optimize.c:25-28](). [qemu/accel/tcg/translate-all.c:78-85]().

### JIT Protections (Apple Silicon)

On Apple Silicon (macOS/iOS), JIT memory requires special handling. Unicorn manages `pthread_jit_write_protect_np` transitions via `JIT_CALLBACK_GUARD` to ensure the `code_gen_buffer` is writable during translation and executable during emulation.

Sources: [qemu/include/tcg/tcg-apple-jit.h:110-132](). [qemu/include/tcg/tcg.h:35-35]().

For details, see [TCG (Tiny Code Generator)](#7.2).

## Memory Management Internals

Unicorn's memory management system is built on QEMU's `AddressSpace` and `MemoryRegion` structures, adapted for library usage.

### TLB and Address Translation

The software TLB (`cputlb.c`) is used to speed up memory access. When a guest instruction accesses memory, the engine checks the TLB; on a miss, it triggers a page table walk or a memory hook.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Memory Region** | `MemoryRegion` | Represents a chunk of RAM or MMIO |
| **Address Space** | `AddressSpace` | Container for the guest memory map |
| **TLB** | `CPUTLB` | Cache for address translations |
| **Page Desc** | `PageDesc` | Tracks TBs associated with physical pages |

Sources: [qemu/accel/tcg/translate-all.c:78-85](). [qemu/include/tcg/tcg.h:29-30]().

For details, see [Memory Management Internals](#7.3).

## Performance Optimization

Optimizing Unicorn involves balancing hook granularity, cache sizes, and synchronization behavior.

### Hook Overhead

Using `UC_HOOK_CODE` triggers a callback for every instruction, which significantly slows down emulation compared to `UC_HOOK_BLOCK`. 

### TB Cache Tuning

The `uc_ctl` interface allows users to tune the TCG buffer size and flush the TLB. Flushing the TLB is often necessary when manually modifying page tables in architectures like x86 to ensure the hardware-level emulation stays in sync with guest state.

```c
// Example of flushing TLB for performance/correctness
uc_ctl_flush_tlb(uc);
```

Sources: [qemu/softmmu/cpus.c:221-228](). [samples/sample_mmu.c:164-164](). [samples/sample_mmu.c:221-225]().

### Execution Control

Emulation runs in a loop inside `tcg_cpu_exec`, which calls `cpu_exec`. Efficiently stopping or exiting this loop using `uc_emu_stop` or `uc->exit_request` is key to performance in high-frequency calling scenarios.

Sources: [qemu/softmmu/cpus.c:84-143](). [qemu/softmmu/cpus.c:175-182]().

For details, see [Performance Optimization](#7.4).

---

# Page: QEMU Integration

# QEMU Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/qemu.h](include/qemu.h)
- [qemu/aarch64.h](qemu/aarch64.h)
- [qemu/accel/tcg/translate-all.c](qemu/accel/tcg/translate-all.c)
- [qemu/arm.h](qemu/arm.h)
- [qemu/configure](qemu/configure)
- [qemu/exec.c](qemu/exec.c)
- [qemu/include/tcg/tcg-apple-jit.h](qemu/include/tcg/tcg-apple-jit.h)
- [qemu/m68k.h](qemu/m68k.h)
- [qemu/mips.h](qemu/mips.h)
- [qemu/mips64.h](qemu/mips64.h)
- [qemu/mips64el.h](qemu/mips64el.h)
- [qemu/mipsel.h](qemu/mipsel.h)
- [qemu/ppc.h](qemu/ppc.h)
- [qemu/ppc64.h](qemu/ppc64.h)
- [qemu/riscv32.h](qemu/riscv32.h)
- [qemu/riscv64.h](qemu/riscv64.h)
- [qemu/s390x.h](qemu/s390x.h)
- [qemu/softmmu/cpus.c](qemu/softmmu/cpus.c)
- [qemu/sparc.h](qemu/sparc.h)
- [qemu/sparc64.h](qemu/sparc64.h)
- [qemu/x86_64.h](qemu/x86_64.h)
- [symbols.sh](symbols.sh)

</details>



Unicorn Engine is a lightweight multi-platform, multi-architecture CPU emulator framework based on QEMU. This page details how Unicorn leverages and integrates with QEMU's core components, including the symbol namespacing system, architecture-specific header generation, and the adaptation of the softmmu library model for standalone emulation.

## Symbol Namespacing (UNICORN_ARCH_POSTFIX)

To support multiple architectures within a single binary without symbol collisions, Unicorn employs a sophisticated namespacing system. Every QEMU function or global variable used by Unicorn is postfixed with an architecture-specific identifier (e.g., `_x86_64`, `_arm`, `_mips`).

This is managed via autogenerated header files (e.g., `qemu/x86_64.h`, `qemu/arm.h`) that use C preprocessor `#define` directives to alias standard QEMU symbols to their postfixed versions.

```mermaid
flowchart TD
    subgraph "Namespacing Logic"
        Header["qemu/arch_name.h"]
        Postfix["#define UNICORN_ARCH_POSTFIX _arch"]
        Alias["#define qemu_init_vcpu qemu_init_vcpu_arch"]
    end

    subgraph "Compilation Unit"
        Source["qemu/accel/tcg/translate-all.c"]
        Include["#include 'cpu.h'"]
    end

    Header --> Postfix
    Postfix --> Alias
    Alias --> Source
    Include --> Source
```

| Architecture | Postfix | Example Header |
| :--- | :--- | :--- |
| x86_64 | `_x86_64` | [qemu/x86_64.h:5-5]() |
| ARM | `_arm` | [qemu/arm.h:5-5]() |
| MIPS64 | `_mips64` | [qemu/mips64.h:5-5]() |
| RISC-V 64 | `_riscv64` | [qemu/riscv64.h:5-5]() |

Sources: [qemu/x86_64.h:1-10](), [qemu/arm.h:1-10](), [qemu/mips64.h:1-10](), [qemu/mips.h:1-10]()

## SoftMMU Library Model

Unicorn utilizes QEMU's "softmmu" (Software Memory Management Unit) implementation to provide flexible memory mapping and permission control. In full QEMU, softmmu handles complex system-level tasks like hardware I/O and page table walking. Unicorn adapts this into a library model where the user has direct control over the address space.

### Memory Hierarchy and Data Flow

Unicorn's memory management is anchored in the `uc_struct` (the engine handle), which maintains the state required for QEMU's memory subsystem, such as the L1/L2 page tables for the software TLB.

```mermaid
flowchart LR
    subgraph "Unicorn Engine (uc_struct)"
        L1["v_l1_size / v_l1_shift"]
        L2["v_l2_levels"]
    end

    subgraph "QEMU Memory Subsystem"
        TLB["CPUTLB (cputlb.c)"]
        PD["PageDesc (translate-all.c)"]
        RAM["RAMBlock (exec.c)"]
    end

    L1 --> TLB
    L2 --> TLB
    TLB --> PD
    PD --> RAM
```

The function `page_table_config_init` calculates the necessary shifts and levels for the software page tables based on the `TARGET_PAGE_BITS` of the guest architecture.

Sources: [qemu/accel/tcg/translate-all.c:167-185](), [qemu/accel/tcg/translate-all.c:78-85]()

## TCG Integration and Translation Blocks

The core of the integration is the Tiny Code Generator (TCG). Unicorn wraps QEMU's execution loop, where guest instructions are grouped into `TranslationBlock` (TB) structures.

### The Translation Process

1. **Look-up**: When the PC moves to a new address, Unicorn checks the TB cache.
2. **Translation**: If not found, TCG translates a block of guest instructions into host-native code.
3. **Execution**: The host code is executed within the `code_gen_buffer`.

```mermaid
sequenceDiagram
    participant UC as "uc_engine"
    participant TA as "translate-all.c"
    participant TCG as "TCG Optimizer/Emitter"
    participant Mem as "Memory Subsystem"

    UC->>TA: tb_gen_code(cpu, pc, ...)
    TA->>TCG: tcg_gen_code(s, tb)
    TCG->>Mem: Check for Self-Modifying Code (SMC)
    Mem-->>TA: page_collection_lock()
    TA-->>UC: Return TranslationBlock*
```

The `PageDesc` structure tracks which `TranslationBlock` objects intersect with specific RAM pages to handle self-modifying code via `tb_invalidate_phys_range`.

Sources: [qemu/accel/tcg/translate-all.c:78-85](), [qemu/accel/tcg/translate-all.c:132-142](), [qemu/accel/tcg/translate-all.c:100-129]()

## Register and State Synchronization

Unicorn provides a bridge between its public API (`uc_reg_read`/`uc_reg_write`) and QEMU's internal `CPUState` (often referred to as `env` in QEMU code).

Each architecture-specific implementation (e.g., `qemu/target/i386/unicorn.c`) defines how Unicorn register IDs map to the fields in the QEMU CPU structure.

| Code Entity | Role | Location |
| :--- | :--- | :--- |
| `reg_read` | Maps QEMU `env` fields to Unicorn output | [qemu/x86_64.h:9-9]() |
| `reg_write` | Updates QEMU `env` fields from Unicorn input | [qemu/x86_64.h:10-10]() |
| `qemu_init_vcpu` | Initializes the QEMU CPU instance for Unicorn | [qemu/x86_64.h:52-52]() |
| `uc_struct` | The primary container for the QEMU state | [qemu/accel/tcg/translate-all.c:37-37]() |

Sources: [qemu/x86_64.h:7-13](), [qemu/arm.h:7-13](), [qemu/accel/tcg/translate-all.c:167-170]()

## Build System Integration

Unicorn uses a modified QEMU `configure` script and a custom build process to strip away system-emulation components (like VGA, IDE, or NICs) and compile only the TCG and CPU cores.

- **TCG Focus**: The build is forced with `tcg="yes"` and `softmmu="yes"`, but hardware accelerators (KVM/HAXM) are typically disabled.
- **Library Generation**: Instead of an executable, the process results in architecture-specific objects that are linked into `libunicorn`.

Sources: [qemu/configure:240-261](), [qemu/configure:179-191]()

## Conclusion

The integration with QEMU is not a simple "wrap," but a deep structural adaptation. By utilizing `UNICORN_ARCH_POSTFIX` for namespacing and modifying the `softmmu` and `TCG` layers to operate as a library, Unicorn achieves high-performance CPU emulation while maintaining a clean, thread-safe API for developers.

---

# Page: TCG (Tiny Code Generator)

# TCG (Tiny Code Generator)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msvc/config-host.h](msvc/config-host.h)
- [qemu/accel/tcg/cpu-exec-common.c](qemu/accel/tcg/cpu-exec-common.c)
- [qemu/accel/tcg/cpu-exec.c](qemu/accel/tcg/cpu-exec.c)
- [qemu/accel/tcg/translate-all.c](qemu/accel/tcg/translate-all.c)
- [qemu/accel/tcg/translator.c](qemu/accel/tcg/translator.c)
- [qemu/configure](qemu/configure)
- [qemu/fpu/softfloat.c](qemu/fpu/softfloat.c)
- [qemu/include/exec/gen-icount.h](qemu/include/exec/gen-icount.h)
- [qemu/include/fpu/softfloat.h](qemu/include/fpu/softfloat.h)
- [qemu/include/tcg/tcg-apple-jit.h](qemu/include/tcg/tcg-apple-jit.h)
- [qemu/include/tcg/tcg.h](qemu/include/tcg/tcg.h)
- [qemu/softmmu/cpus.c](qemu/softmmu/cpus.c)
- [qemu/target/arm/translate-a64.c](qemu/target/arm/translate-a64.c)
- [qemu/target/arm/translate.c](qemu/target/arm/translate.c)
- [qemu/target/i386/translate.c](qemu/target/i386/translate.c)
- [qemu/target/m68k/translate.c](qemu/target/m68k/translate.c)
- [qemu/target/mips/helper.c](qemu/target/mips/helper.c)
- [qemu/target/mips/op_helper.c](qemu/target/mips/op_helper.c)
- [qemu/target/mips/translate.c](qemu/target/mips/translate.c)
- [qemu/target/ppc/fpu_helper.c](qemu/target/ppc/fpu_helper.c)
- [qemu/target/ppc/translate.c](qemu/target/ppc/translate.c)
- [qemu/target/riscv/translate.c](qemu/target/riscv/translate.c)
- [qemu/target/sparc/translate.c](qemu/target/sparc/translate.c)
- [qemu/tcg/aarch64/tcg-target.inc.c](qemu/tcg/aarch64/tcg-target.inc.c)
- [qemu/tcg/i386/tcg-target.inc.c](qemu/tcg/i386/tcg-target.inc.c)
- [qemu/tcg/optimize.c](qemu/tcg/optimize.c)
- [qemu/tcg/ppc/tcg-target.inc.c](qemu/tcg/ppc/tcg-target.inc.c)
- [qemu/tcg/tcg-op.c](qemu/tcg/tcg-op.c)
- [qemu/tcg/tcg.c](qemu/tcg/tcg.c)
- [samples/sample_all.sh](samples/sample_all.sh)
- [samples/sample_mmu.c](samples/sample_mmu.c)
- [tests/regress/invalid_insn.py](tests/regress/invalid_insn.py)
- [tests/regress/tcg_liveness_analysis_bug_issue-287.py](tests/regress/tcg_liveness_analysis_bug_issue-287.py)
- [tests/regress/x86_gdt.py](tests/regress/x86_gdt.py)

</details>



TCG is the core translation mechanism in Unicorn Engine that converts guest architecture instructions (such as x86, ARM, MIPS) into executable code for the host machine. It serves as a portable intermediate representation layer that enables cross-architecture emulation. TCG is derived from QEMU's translation system and has been adapted for Unicorn's specific use cases.

For information about memory management infrastructure, see [Memory Management Internals](#7.3).

## Purpose and Overview

The Tiny Code Generator serves several critical functions within Unicorn Engine:

1.  Provides an architecture-independent intermediate representation of guest CPU instructions.
2.  Translates guest code to executable host code at runtime (dynamic binary translation).
3.  Optimizes generated code for better performance using liveness analysis and constant folding.
4.  Manages allocation, reuse, and cleanup of translated code blocks via the `code_gen_buffer`.
5.  Handles architecture-specific details while maintaining a unified translation framework.

TCG enables Unicorn to emulate different CPU architectures efficiently without requiring a separate implementation for each guest-host architecture combination.

Sources:
- [qemu/tcg/tcg.c:1-45]()
- [qemu/include/tcg/tcg.h:1-30]()
- [qemu/tcg/tcg.c:26-27]()

## Architecture and Components

```mermaid
flowchart TD
    subgraph "Translation Process"
        GuestCode["Guest Code"]
        TCGOps["TCG Operations (TCGOp)"]
        OptTCGOps["Optimized TCG Operations"]
        HostCode["Host Machine Code"]
        
        GuestCode -->|"Arch Translator (e.g. gen_intermediate_code)"| TCGOps
        TCGOps -->|"TCG Optimizer (tcg_optimize)"| OptTCGOps
        OptTCGOps -->|"TCG Backend (tcg_reg_alloc_build_ops)"| HostCode
    end
    
    subgraph "Core Entities (Code Space)"
        TCGContext["TCGContext (tcg_ctx)"]
        TCGTemp["TCGTemp (Temporaries)"]
        TCGPool["TCGPool (Memory Pools)"]
        TBContext["TBContext (tb_ctx)"]
    end
    
    subgraph "Memory Management"
        CodeGenBuffer["code_gen_buffer"]
        TCGRegions["tcg_region_init"]
    end
    
    GuestCode -.-> TCGContext
    TCGContext --- TCGTemp
    TCGContext --- TCGPool
    TCGContext --- TBContext
    TCGContext --- CodeGenBuffer
    CodeGenBuffer --- TCGRegions
```

TCG consists of several core components that work together to handle the translation process:

### TCGContext (`TCGContext`)
The central data structure that holds all TCG state [qemu/include/tcg/tcg.h:493-523](). It contains:
-   Operations (`TCGOp`) and temporary variables (`TCGTemp`).
-   The JIT code generation buffer (`code_gen_buffer`).
-   Translation block context (`TBContext`) for lookup.
-   Register allocation information and host-specific backend state.

### Translation Blocks (`TranslationBlock`)
A `TranslationBlock` (TB) represents a continuous sequence of guest instructions translated to host code [qemu/accel/tcg/translate-all.c:78-85]().
-   **Lookup**: TBs are indexed in a physical hash table (`tb_ctx.htable`) for fast retrieval [qemu/accel/tcg/cpu-exec.c:178-200]().
-   **Chaining**: TBs can be linked together (`tb_add_jump`) to avoid returning to the main loop [qemu/accel/tcg/cpu-exec.c:213-230]().

### TCG Operations and Temporaries
-   **TCGOp**: Architecture-neutral intermediate instructions [qemu/include/tcg/tcg.h:212-217]().
-   **TCGTemp**: Variables representing guest registers or transient values [qemu/tcg/tcg.c:723-798]().

Sources:
- [qemu/include/tcg/tcg.h:493-523]()
- [qemu/accel/tcg/translate-all.c:78-85]()
- [qemu/accel/tcg/cpu-exec.c:178-200]()

## Translation Block Lifecycle

```mermaid
sequenceDiagram
    participant CPU as cpu_exec (cpu-exec.c)
    participant Cache as tb_htable_lookup
    participant Gen as tb_gen_code (translate-all.c)
    participant TCG as TCG Backend (tcg.c)

    CPU->>Cache: Request TB for current PC
    alt TB Found
        Cache-->>CPU: Return TranslationBlock*
    else TB Not Found
        CPU->>Gen: tb_gen_code()
        Gen->>Gen: Architecture Translator (e.g. i386/translate.c)
        Gen->>TCG: tcg_gen_code()
        TCG->>TCG: Optimization & Reg Allocation
        TCG-->>Gen: Host Binary in code_gen_buffer
        Gen->>Cache: Insert into tb_ctx.htable
        Gen-->>CPU: Return new TranslationBlock*
    end
    CPU->>CPU: cpu_tb_exec() (Execute Host Code)
```

The execution loop in `cpu_exec` [qemu/softmmu/cpus.c:97-98]() repeatedly looks up or generates TBs. If a TB is not cached, `tb_gen_code` is called [qemu/accel/tcg/translate-all.c:1134-1150](). This function invokes the target-specific `gen_intermediate_code` and then the TCG backend `tcg_gen_code` [qemu/tcg/tcg.c:803-876]().

Sources:
- [qemu/accel/tcg/translate-all.c:1134-1150]()
- [qemu/accel/tcg/cpu-exec.c:178-200]()
- [qemu/softmmu/cpus.c:84-143]()

## Memory Management and Apple Silicon JIT

### Code Generation Buffer
Translated host code is stored in the `code_gen_buffer`. TCG manages this buffer using "Regions" to support multi-threading and overflow protection [qemu/softmmu/cpus.c:159-160](). The `tcg_region_init` function partitions the buffer [qemu/tcg/tcg.c:494-549]().

### Apple Silicon (M1/M2) Write Protection
On Apple Silicon, memory cannot be simultaneously Writable and Executable. Unicorn implements `pthread_jit_write_protect_np` to toggle permissions [qemu/include/tcg/tcg-apple-jit.h:110-113]().

-   **Write Mode**: Enabled during `tcg_gen_code` when writing new host instructions.
-   **Execute Mode**: Enabled during `cpu_tb_exec` when running guest code.
-   **Guard**: The `JIT_CALLBACK_GUARD` macro ensures permissions are restored after hooks or callbacks that might trigger JIT activity [qemu/include/tcg/tcg-apple-jit.h:115-121]().

Sources:
- [qemu/include/tcg/tcg-apple-jit.h:33-155]()
- [qemu/accel/tcg/cpu-exec.c:59-64]()
- [qemu/tcg/tcg.c:494-549]()

## Optimization Passes

TCG improves performance via `tcg_optimize` [qemu/tcg/optimize.c:1-90](). Key optimizations include:
1.  **Constant Folding**: Pre-calculating results of operations with constant operands.
2.  **Liveness Analysis**: Determining which `TCGTemp` variables are no longer needed to free up host registers [qemu/tcg/tcg.c:26-27]().
3.  **Copy Propagation**: Eliminating redundant move instructions.

Sources:
- [qemu/tcg/optimize.c:26-90]()
- [qemu/tcg/tcg.c:1500-1550]()

## Architecture Integration

Each architecture implements a `translate.c` file that maps guest opcodes to TCG primitives:
-   **x86**: Uses `DisasContext` to track segment overrides and prefix states [qemu/target/i386/translate.c:123-190]().
-   **ARM**: Handles A32/T32/A64 transitions and Neon SIMD via TCG global temporaries like `cpu_R` [qemu/target/arm/translate.c:66-87]().
-   **MIPS**: Manages delay slots and complex branch logic [qemu/target/mips/translate.c:39-164]().

These translators use `tcg_gen_*` functions (defined in `tcg-op.c`) to build the IR [qemu/tcg/tcg-op.c:1-100]().

Sources:
- [qemu/target/i386/translate.c:123-190]()
- [qemu/target/arm/translate.c:66-87]()
- [qemu/target/mips/translate.c:39-164]()
- [qemu/target/arm/translate-a64.c:83-99]()

## Page Table and Translation Cache
TCG uses a multi-level page table structure (`PageDesc`) to track which TBs reside in which guest memory pages [qemu/accel/tcg/translate-all.c:78-85]().
-   **L1/L2 Maps**: Configured during initialization to match guest address space bits [qemu/accel/tcg/translate-all.c:167-185]().
-   **Invalidation**: When guest memory is modified (Self-Modifying Code), `tb_phys_invalidate` is called to remove stale TBs from the cache [qemu/accel/tcg/cpu-exec.c:135-136]().

Sources:
- [qemu/accel/tcg/translate-all.c:78-104]()
- [qemu/accel/tcg/translate-all.c:167-185]()
- [qemu/accel/tcg/cpu-exec.c:131-138]()

---

# Page: Memory Management Internals

# Memory Management Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/accel/tcg/cputlb.c](qemu/accel/tcg/cputlb.c)
- [qemu/include/exec/cpu-defs.h](qemu/include/exec/cpu-defs.h)
- [qemu/include/exec/exec-all.h](qemu/include/exec/exec-all.h)
- [qemu/include/exec/ioport.h](qemu/include/exec/ioport.h)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/exec/ram_addr.h](qemu/include/exec/ram_addr.h)
- [qemu/include/qemu/bitmap.h](qemu/include/qemu/bitmap.h)
- [qemu/softmmu/ioport.c](qemu/softmmu/ioport.c)
- [qemu/softmmu/memory.c](qemu/softmmu/memory.c)
- [qemu/softmmu/unicorn_vtlb.c](qemu/softmmu/unicorn_vtlb.c)
- [qemu/target/arm/op_helper.c](qemu/target/arm/op_helper.c)
- [qemu/target/i386/misc_helper.c](qemu/target/i386/misc_helper.c)
- [qemu/target/i386/seg_helper.c](qemu/target/i386/seg_helper.c)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [qemu/util/bitmap.c](qemu/util/bitmap.c)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_arm64.c](tests/unit/test_arm64.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_riscv.c](tests/unit/test_riscv.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This document provides a detailed exploration of Unicorn Engine's memory management system, covering how memory is represented, mapped, accessed, and protected during emulation.

## Overview of Memory Management Architecture

Unicorn Engine's memory management is derived from QEMU but adapted for the specific needs of CPU emulation. The system provides capabilities for mapping memory regions, controlling memory permissions, handling memory access during emulation, and supporting special memory types like memory-mapped I/O (MMIO).

```mermaid
graph TB
    subgraph "Memory Architecture Components"
        AddressSpace["AddressSpace"] --> MemoryRegion["Memory Regions"]
        MemoryRegion --> RAMBlock["RAM Blocks"]
        AddressSpace --> FlatView["Flat View"]
        FlatView --> FlatRange["Flat Ranges"]
        
        TLB["Translation Lookaside Buffer (TLB)"] --> MemoryRegion
        
        User["User Application"] --> |"uc_mem_map()"| MemoryMgmt["Memory Management API"]
        MemoryMgmt["uc.c: uc_mem_map"] --> MemoryRegion
    end
```

Sources: [uc.c:1150-1305](), [qemu/softmmu/memory.c:45-63](), [include/uc_priv.h:267-426]()

## Memory Model

### Core Components

Unicorn employs a hierarchical memory model with several key components:

1.  **Memory Regions (`MemoryRegion`)**: Represent contiguous areas of memory with specific permissions and attributes. Defined in [qemu/include/exec/memory.h:195-376]().
2.  **Address Spaces (`AddressSpace`)**: Collections of memory regions forming a complete address space.
3.  **Mapped Blocks**: An optimized list of memory regions maintained in the `uc_struct` for quick lookup.
4.  **FlatView**: A flattened representation of the `AddressSpace` used for fast address translation.
5.  **TLB (Translation Lookaside Buffer)**: Software cache for guest virtual to host physical address translations.

In the `uc_struct` object, the main memory-related fields include:

```mermaid
classDiagram
    class uc_struct {
        +MemoryRegion* system_memory
        +AddressSpace address_space_memory
        +MemoryRegion** mapped_blocks
        +uint32_t mapped_block_count
        +uint32_t target_page_size
        +uc_read_mem_t read_mem
        +uc_write_mem_t write_mem
    }
    
    class MemoryRegion {
        +uint64_t addr
        +Int128 size
        +uint32_t perms
        +RAMBlock* ram_block
        +MemoryRegionOps* ops
    }
    
    class AddressSpace {
        +MemoryRegion* root
        +FlatView* current_map
    }
    
    uc_struct --> MemoryRegion : system_memory
    uc_struct --> AddressSpace : address_space_memory
    AddressSpace --> MemoryRegion : root
```

Sources: [include/uc_priv.h:267-426](), [qemu/include/exec/memory.h:195-376](), [qemu/softmmu/memory.c:188-215]()

### Memory Regions

Memory regions represent contiguous areas of emulated memory. They are initialized via `memory_region_init_ram` for standard memory [qemu/softmmu/memory.c:49]() or `memory_region_init_io` for MMIO [qemu/softmmu/memory.c:180]().

## Memory Mapping Process

When mapping memory in Unicorn, the engine validates alignment and overlaps before creating the underlying QEMU-style structures.

1.  **Alignment Check**: Unicorn enforces that memory mappings are aligned to the `target_page_size` [uc.c:1200-1210]().
2.  **Overlap Detection**: The `memory_overlap` function [uc.c:1175-1194]() uses binary search via `bsearch_mapped_blocks` [uc.c:1150-1173]() to ensure new mappings do not conflict with existing ones.
3.  **RAM Allocation**: For standard maps, `memory_map` allocates a `MemoryRegion` and initializes a `RAMBlock` [qemu/softmmu/memory.c:45-63]().
4.  **Pointer Mapping**: `uc_mem_map_ptr` allows mapping host-allocated memory directly using `memory_region_init_ram_ptr` [qemu/softmmu/memory.c:65-84]().

Sources: [uc.c:1150-1263](), [qemu/softmmu/memory.c:45-84]()

## Memory Access Mechanisms

Memory access occurs through the `AddressSpace` abstraction.

### Direct API Access
`uc_mem_read` and `uc_mem_write` use `address_space_read` and `address_space_write` (wrapped as `uc->read_mem` and `uc->write_mem`). These functions translate guest addresses into host pointers using the `FlatView` [qemu/unicorn_common.h:18-30]().

### Software TLB (cputlb.c)
During emulation, the TCG (Tiny Code Generator) generates code that interacts with the software TLB.
-   **TLB Resize**: The TLB dynamically resizes based on usage rates in `tlb_mmu_resize_locked` [qemu/accel/tcg/cputlb.c:130-197]().
-   **TLB Flush**: Changes to memory mappings or permissions trigger `tlb_flush` [qemu/softmmu/memory.c:59]() to invalidate stale translations.

Sources: [qemu/accel/tcg/cputlb.c:130-197](), [qemu/unicorn_common.h:18-30](), [qemu/softmmu/memory.c:58-60]()

## Memory Permissions and Protection

Unicorn maps its permissions (`UC_PROT_READ`, `UC_PROT_WRITE`, `UC_PROT_EXEC`) to internal `MemoryRegion` flags.

-   **Protection Changes**: `uc_mem_protect` updates the `perms` field of a `MemoryRegion`. If a region becomes read-only, `memory_region_set_readonly` is called [qemu/softmmu/memory.c:202]().
-   **Enforcement**: During emulation, the TLB stores access bits. If a guest instruction violates these (e.g., writing to a region without `UC_PROT_WRITE`), the hardware-specific `tlb_fill` handler is triggered, which in Unicorn is typically `unicorn_fill_tlb` [qemu/unicorn_common.h:15-17]().

Sources: [uc.c:1350-1400](), [qemu/softmmu/memory.c:202](), [qemu/unicorn_common.h:162-173]()

## Memory-Mapped I/O (MMIO)

MMIO allows redirection of memory accesses to user-defined C callbacks.

```mermaid
sequenceDiagram
    participant Guest as Guest Instruction
    participant TLB as Software TLB
    participant MR as MemoryRegion (MMIO)
    participant Wrapper as mmio_read_wrapper
    participant User as User Callback

    Guest->>TLB: Load Address 0x4000
    TLB-->>Guest: TLB Miss / MMIO Region
    Guest->>MR: Access Address 0x4000
    MR->>Wrapper: memory_region_dispatch_read
    Wrapper->>User: cbs->read(uc, addr, size, ...)
    User-->>Wrapper: return 0xDEADBEEF
    Wrapper-->>Guest: return 0xDEADBEEF
```

-   **Registration**: `uc_mmio_map` registers `mmio_read_wrapper` and `mmio_write_wrapper` as the `MemoryRegionOps` for the region [qemu/softmmu/memory.c:160-198]().
-   **Dispatch**: Accesses to these regions bypass the standard RAM path and invoke the wrappers, which then call the user's `uc_cb_mmio_read_t` or `uc_cb_mmio_write_t` [qemu/softmmu/memory.c:131-153]().

Sources: [qemu/softmmu/memory.c:131-198](), [include/uc_priv.h:54-60]()

## Region Splitting and COW

### Memory COW (Copy-on-Write)
Unicorn implements a basic `memory_cow` function used during snapshotting or complex remapping. It copies the contents of an existing `RAMBlock` into a new one [qemu/softmmu/memory.c:97-129]().

### Region Splitting
When `uc_mem_unmap` or `uc_mem_protect` is called on a sub-range of an existing mapping, Unicorn must split the `MemoryRegion`. This is handled by removing the old region and re-mapping the remaining parts. The `memory_region_filter_subregions` function helps manage the lifecycle of subregions during these operations [qemu/softmmu/memory.c:208-227]().

Sources: [qemu/softmmu/memory.c:97-129](), [qemu/softmmu/memory.c:208-227](), [tests/unit/test_mem.c:63-119]()

## Internal Lookup: bsearch_mapped_blocks

For API-level operations (like `uc_mem_read`), Unicorn finds the relevant `MemoryRegion` using a binary search over the `mapped_blocks` array.

```c
static int bsearch_mapped_blocks(const uc_engine *uc, uint64_t address)
{
    int left, right, mid;
    MemoryRegion *mapping;

    left = 0;
    right = uc->mapped_block_count;

    while (left < right) {
        mid = left + (right - left) / 2;
        mapping = uc->mapped_blocks[mid];
        
        if (mapping->end - 1 < address) {
            left = mid + 1;
        } else if (mapping->addr > address) {
            right = mid;
        } else {
            return mid;
        }
    }
    return left;
}
```

Sources: [uc.c:1150-1173]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/COMPILE.md](docs/COMPILE.md)
- [docs/FAQ.md](docs/FAQ.md)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [qemu/accel/tcg/translate-all.c](qemu/accel/tcg/translate-all.c)
- [qemu/configure](qemu/configure)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/qemu/log.h](qemu/include/qemu/log.h)
- [qemu/include/tcg/tcg-apple-jit.h](qemu/include/tcg/tcg-apple-jit.h)
- [qemu/softmmu/cpus.c](qemu/softmmu/cpus.c)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This page provides guidance on optimizing Unicorn Engine for maximum performance. It covers hook overhead tradeoffs, Translation Block (TB) cache tuning via `uc_ctl`, PC synchronization behavior, and internal TCG optimizations.

## Overview of Performance Factors

Unicorn's performance is primarily governed by the interaction between the guest code translation and the instrumentation hooks provided by the user.

### Natural Language to Code Entity Mapping: Performance Components

The following diagram maps high-level performance concepts to their corresponding implementation entities in the Unicorn codebase.

```mermaid
graph TD
    subgraph "Instrumentation Overhead"
        CODE_HOOK["UC_HOOK_CODE"]
        BLOCK_HOOK["UC_HOOK_BLOCK"]
        MEM_HOOK["UC_HOOK_MEM_*"]
    end

    subgraph "Engine Core"
        UC_STRUCT["uc_struct (uc_priv.h)"]
        TCG_CTX["TCGContext (tcg.h)"]
        TB_CACHE["tb_ctx.htable (qht.h)"]
    end

    subgraph "Control Interface"
        UC_CTL["uc_ctl (uc.c)"]
        TB_INVALIDATE["uc_invalidate_tb (uc_priv.h)"]
    end

    CODE_HOOK -->|Instruments| TCG_CTX
    BLOCK_HOOK -->|Instruments| TCG_CTX
    UC_CTL -->|Configures| UC_STRUCT
    UC_CTL -->|Manages| TB_CACHE
    TB_INVALIDATE -->|Flushes| TB_CACHE
```
Sources: [include/uc_priv.h:160-173](), [uc.c:94-100](), [qemu/unicorn_common.h:130-140]()

## Hook Overhead and Tradeoffs

Hooks are the most common source of performance degradation in Unicorn. Every hook requires the TCG to insert "helper" function calls into the generated host code.

### UC_HOOK_BLOCK vs UC_HOOK_CODE

*   **`UC_HOOK_CODE`**: Instruments every single instruction. This causes massive overhead because the CPU must exit the optimized execution loop and call back into the host environment for every instruction [include/unicorn/unicorn.h:199-205]().
*   **`UC_HOOK_BLOCK`**: Instruments only the start of basic blocks. Since a basic block typically contains multiple instructions, this is significantly faster than instruction-level tracing [docs/FAQ.md:8-9]().

### PC Synchronization Behavior

Updating the Program Counter (PC) is a high-overhead operation. In older versions of Unicorn, the PC was only synchronized at specific boundaries to maintain speed.
*   **Pre-2.1.4**: PC was synced at basic block boundaries unless a `UC_HOOK_CODE` or `UC_HOOK_MEM_*` hook was present [docs/FAQ.md:13-30]().
*   **Post-2.1.4**: The engine aims to maintain a valid PC at all times, reducing the need for manual synchronization but requiring efficient internal handling [docs/FAQ.md:43-47]().

Sources: [docs/FAQ.md:1-10](), [docs/FAQ.md:13-47]()

## TB Cache Tuning via uc_ctl

Unicorn translates guest code into Translation Blocks (TBs) and caches them in a hash table (`tb_ctx.htable`) [qemu/unicorn_common.h:140]().

### Cache Management Operations

The `uc_ctl` interface allows fine-grained control over the TB cache to optimize for specific workloads.

| Function | Code Entity | Purpose |
| :--- | :--- | :--- |
| `uc_ctl_request_cache` | `uc_gen_tb_t` | Pre-translates and caches a block at a specific address [uc.c:4523-4530](), [tests/unit/test_ctl.c:159-160](). |
| `uc_ctl_remove_cache` | `uc_invalidate_tb_t` | Evicts TBs from a range. Essential for Self-Modifying Code (SMC) [uc.c:4532-4540](), [docs/FAQ.md:104-107](). |
| `uc_ctl_exits_enable` | `uc->use_exits` | Allows defining multiple exit points, preventing the engine from executing past desired boundaries [tests/unit/test_ctl.c:108-109](). |

### Performance Impact of Caching

Caching significantly reduces execution time by avoiding re-translation. In synthetic tests, cached execution is measurably faster than "standard" execution where TBs are generated on-the-fly [tests/unit/test_ctl.c:172-173]().

Sources: [uc.c:4520-4550](), [tests/unit/test_ctl.c:145-176](), [docs/FAQ.md:98-108]()

## Memory System Performance

### Page Size Configuration

The default page size is typically 4KB [tests/unit/test_ctl.c:89](). However, for architectures like ARM64, increasing the page size (e.g., to 16KB) can reduce TLB pressure and mapping overhead [tests/unit/test_ctl.c:212-214]().

### JIT Write Protection (Apple Silicon)

On Apple Silicon (`__aarch64__` and `HAVE_PTHREAD_JIT_PROTECT`), Unicorn must toggle memory permissions between "Write" and "Execute" for the JIT buffer [uc.c:38-48](). This is handled via `jit_write_protect` [qemu/include/tcg/tcg-apple-jit.h:110-113]().
*   To minimize overhead, Unicorn uses a `nested` counter to avoid redundant permission changes during recursive calls [uc.c:42-64]().

Sources: [uc.c:38-74](), [qemu/include/tcg/tcg-apple-jit.h:107-131](), [tests/unit/test_ctl.c:181-222]()

## Execution Flow and Data Path

The following diagram illustrates the data flow during an optimized emulation start, highlighting where performance-critical checks occur.

```mermaid
sequenceDiagram
    participant API as "uc_emu_start"
    participant JIT as "save_jit_state (uc.c)"
    participant TCG as "tcg_exec_init (unicorn_common.h)"
    participant CACHE as "TB Cache (qht.h)"
    participant EXEC as "CPU Exec Loop"

    API->>JIT: Protect JIT Buffer (Apple Silicon)
    API->>TCG: Check/Init TCG Context
    LOOP Translation/Execution
        TCG->>CACHE: Lookup PC in htable
        ALT Cache Hit
            CACHE-->>EXEC: Return existing TB
        ELSE Cache Miss
            TCG->>TCG: Translate Guest -> Host
            TCG->>CACHE: Store new TB
        END
        EXEC->>EXEC: Execute Host Code
    END
    API->>JIT: Restore JIT State
```
Sources: [uc.c:40-64](), [uc.c:247-255](), [qemu/unicorn_common.h:13-17](), [qemu/unicorn_common.h:136-140]()

## Performance Best Practices Summary

1.  **Prefer `UC_HOOK_BLOCK`**: Use block hooks for coarse-grained logic to avoid the 10x-100x slowdown of instruction-level hooks [docs/FAQ.md:8-9]().
2.  **Manage TB Cache**: If your guest code modifies itself or you inject new code at runtime, use `uc_ctl_remove_cache` to ensure the JIT sees the changes [docs/FAQ.md:104-107]().
3.  **Batch Memory Mappings**: Map large chunks of memory at once using `uc_mem_map` to reduce the internal `MemoryRegion` linked-list traversal time [include/unicorn/unicorn.h:180-185]().
4.  **Optimize Register Access**: Use `uc_reg_read_batch` and `uc_reg_write_batch` to minimize the overhead of transitioning between the host and the internal QEMU `env` state [include/unicorn/unicorn.h:195-196]().

Sources: [docs/FAQ.md:1-10](), [uc.c:4520-4550](), [include/unicorn/unicorn.h:162-196]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS.TXT](CREDITS.TXT)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [bindings/README](bindings/README)
- [docs/README.md](docs/README.md)
- [qemu/target/i386/fpu_helper.c](qemu/target/i386/fpu_helper.c)

</details>



This page provides high-level information for developers interested in contributing to the Unicorn Engine project. It covers the organization of the project, how to interact with the community, and the general workflow for submitting improvements.

For deep technical details, please refer to the child pages:
- [Codebase Structure](#8.1) — Detailed walkthrough of directories and component relationships.
- [Contributing Guidelines](#8.2) — Specific instructions on coding standards, adding architectures, and testing.

## Overview of Development

Unicorn is a community-driven project that welcomes contributions ranging from core engine optimizations to new language bindings. The project is implemented in pure C and leverages a modified version of QEMU's Tiny Code Generator (TCG) for high-performance emulation.

### Key Developers and Contributors
The project is maintained by a core team and a large group of community contributors.
- **Key Developers**: Nguyen Anh Quynh, Dang Hoang Vu, Huitao Chen, Ziqiao Kong, and KaiJern Lau [CREDITS.TXT:4-11]().
- **Security Reporting**: Vulnerabilities should be reported to the maintainers at `aquynh -at- gmail.com` or `mio -at- lazym.io` [SECURITY.md:1-4]().

## Codebase Organization

The repository is structured to separate the core emulation logic, architecture-specific code (derived from QEMU), and the various language wrappers.

```mermaid
graph TD
    subgraph "Unicorn Repository Root"
        Root["/"]
        UC_C["uc.c / include/"]
        QEMU["qemu/"]
        BIND["bindings/"]
        TEST["tests/"]
    end

    subgraph "Core Entity Space"
        UC_API["uc_open() / uc_emu_start()"]
        TCG["TCG (Tiny Code Generator)"]
        G_COMPAT["glib_compat/"]
    end

    UC_C -->|"Implements"| UC_API
    QEMU -->|"Provides"| TCG
    Root --> G_COMPAT
    Root --> BIND
    Root --> TEST

    style UC_API stroke-dasharray: 5 5
    style TCG stroke-dasharray: 5 5
```
Sources: [README.md:18-24](), [CREDITS.TXT:75-76]()

For a detailed breakdown of the file system and how the components interact, see [Codebase Structure](#8.1).

## Contribution Workflow

Unicorn follows a standard GitHub-based workflow. Contributors are encouraged to pick up tasks from the issue tracker or address items in the project milestones [README.md:53-58]().

### Submitting Changes
- **Target Branch**: All pull requests must be sent to the `dev` branch [README.md:60]().
- **Process**:
    1. Fork the repository.
    2. Implement changes (ensure C code follows existing style).
    3. Update constants using `const_generator.py` if adding new registers or instructions.
    4. Submit a Pull Request to the `dev` branch.

### Language Bindings
Unicorn supports a wide array of languages. While some are maintained in the main repository, others are external community projects.
- **Internal Bindings**: Python, Java, Go, and .NET [bindings/README:1-2]().
- **External Bindings**: Rust, Perl, Ruby, Haskell, Lua, and more [bindings/README:14-39]().

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Dev["Developer"]
        Idea["New Feature / Bug Fix"]
    end

    subgraph "Code Entity Space"
        PR["Pull Request (dev branch)"]
        CG["const_generator.py"]
        UCTests["tests/unit/"]
    end

    Dev --> Idea
    Idea --> PR
    PR --> CG
    PR --> UCTests
```
Sources: [README.md:53-60](), [bindings/README:1-13]()

For specific technical requirements and step-by-step guides on adding features, see [Contributing Guidelines](#8.2).

## Communication and Support

Developers can engage with the community through several channels:
- **Telegram**: Join the [official group](https://t.me/+lnNl0fPpyCYzZmVh) for instant feedback [README.md:51]().
- **Mailing List/Twitter**: Alternative contact methods for general questions [README.md:45-48]().
- **Documentation**: Always consult [docs/README.md]() and [docs/FAQ.md]() before raising issues [README.md:41-43]().

Sources: [README.md:41-51]()

---

# Page: Codebase Structure

# Codebase Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Cargo.toml](Cargo.toml)
- [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj](bindings/dotnet/UnicornEngine/UnicornEngine.fsproj)
- [bindings/dotnet/UnicornSamples/UnicornSamples.csproj](bindings/dotnet/UnicornSamples/UnicornSamples.csproj)
- [bindings/java/pom.xml](bindings/java/pom.xml)
- [bindings/ruby/Makefile](bindings/ruby/Makefile)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb)
- [build.zig.zon](build.zig.zon)
- [glib_compat/glib_compat.c](glib_compat/glib_compat.c)
- [include/list.h](include/list.h)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [list.c](list.c)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/qemu-common.h](qemu/include/qemu-common.h)
- [qemu/include/qemu/thread-posix.h](qemu/include/qemu/thread-posix.h)
- [qemu/include/qemu/thread-win32.h](qemu/include/qemu/thread-win32.h)
- [qemu/include/qemu/thread.h](qemu/include/qemu/thread.h)
- [qemu/include/sysemu/cpus.h](qemu/include/sysemu/cpus.h)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [qemu/util/oslib-posix.c](qemu/util/oslib-posix.c)
- [qemu/util/qemu-thread-posix.c](qemu/util/qemu-thread-posix.c)
- [qemu/util/qemu-thread-win32.c](qemu/util/qemu-thread-win32.c)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This document provides an overview of the Unicorn Engine's codebase organization. It covers the core architecture, key components, directory structure, and the relationships between different parts of the codebase. This guide is intended for developers who want to understand the internals of Unicorn Engine or contribute to the project.

## Directory and Repository Structure

The Unicorn Engine repository is organized into several key directories, each serving a specific purpose in the overall architecture.

```mermaid
graph TD
    Root["unicorn-engine/unicorn<br>Repository Root"]
    Core["Core Files<br>uc.c, list.c"]
    Include["include/<br>Public Headers"]
    QEMU["qemu/<br>Modified QEMU Code"]
    Bindings["bindings/<br>Language Bindings"]
    Samples["samples/<br>Sample Code"]
    Tests["tests/<br>Test Suite"]
    MSVC["msvc/<br>Windows Build Support"]
    GlibCompat["glib_compat/<br>GLib Portability Layer"]

    Root --> Core
    Root --> Include
    Root --> QEMU
    Root --> Bindings
    Root --> Samples
    Root --> Tests
    Root --> MSVC
    Root --> GlibCompat

    Include --> IncludeUnicorn["include/unicorn/<br>API Headers"]
    QEMU --> Target["qemu/target/<br>Architecture-specific Code"]
    QEMU --> TCG["qemu/tcg/<br>Tiny Code Generator"]
    QEMU --> IncludeQemu["qemu/include/<br>Internal QEMU Headers"]
    
    Bindings --> Python["Python"]
    Bindings --> Go["Go"]
    Bindings --> Java["Java"]
    Bindings --> DotNet[".NET"]
    Bindings --> Rust["Rust"]
    
    Tests --> Unit["tests/unit/<br>Unit Tests"]
    Tests --> Regress["tests/regress/<br>Regression Tests"]
    Tests --> Fuzz["tests/fuzz/<br>Fuzzing Drivers"]
```

Sources: [uc.c:1-33](), [include/unicorn/unicorn.h:24-38](), [CMakeLists.txt:107-113](), [Cargo.toml:53-66]()

### Key Directories

| Directory | Purpose |
|-----------|---------|
| `uc.c` | The primary entry point for the Unicorn API implementation. |
| `include/unicorn/` | Public API headers (e.g., `unicorn.h`, `x86.h`, `arm.h`). |
| `qemu/` | Modified QEMU source tree providing the emulation backend. |
| `qemu/target/` | Emulation logic for specific CPUs (x86, ARM, MIPS, etc.). |
| `qemu/tcg/` | Tiny Code Generator (JIT) implementation for various host architectures. |
| `bindings/` | Foreign Function Interface (FFI) wrappers for multiple languages. |
| `glib_compat/` | Lightweight implementation of GLib functions required by QEMU. |
| `msvc/` | Header shims and project files for building with Microsoft Visual C++. |
| `tests/unit/` | C-based unit tests using the `acutest` framework. |

Sources: [uc.c:5-33](), [CMakeLists.txt:89-113](), [include/unicorn/unicorn.h:29-38]()

## Core Architecture

Unicorn Engine is based on QEMU's CPU emulation capabilities but provides a simplified API focused purely on CPU and memory emulation. The core architecture consists of several key components working together.

```mermaid
graph TB
    subgraph "Unicorn API Layer (uc.c)"
        API["Public API<br>(unicorn.h)"]
        Init["uc_open()/uc_close()"]
        MemOps["Memory Operations<br>uc_mem_map/read/write"]
        RegOps["Register Operations<br>uc_reg_read/write"]
        Emulation["Emulation Control<br>uc_emu_start/stop"]
        Hooks["Hook System<br>uc_hook_add/del"]
        Control["Control Interface<br>uc_ctl()"]
    end
    
    subgraph "Engine Internal State (uc_priv.h)"
        UCStruct["uc_struct<br>(Engine Instance)"]
        CPUState["CPUState *cpu"]
        HookMgmt["struct list hook[UC_HOOK_MAX]"]
    end
    
    subgraph "QEMU Backend (qemu/)"
        TCG["TCGContext *tcg_ctx"]
        AS["AddressSpace memory"]
        SoftMMU["cputlb.c / memory.c"]
    end
    
    API --> |Initializes| UCStruct
    Init --> |Calls| TargetInit["uc_init_engine()"]
    MemOps --> |Interfaces| AS
    RegOps --> |Accesses| CPUState
    Emulation --> |Triggers| TCG
    Hooks --> |Appends to| HookMgmt
    Control --> |Modifies| UCStruct
    
    UCStruct --> CPUState
    UCStruct --> TCG
    UCStruct --> AS
```

Sources: [uc.c:139-245](), [uc_priv.h:266-426](), [qemu/unicorn_common.h:188-215]()

## The uc_struct: Core Engine State

The heart of Unicorn Engine is the `uc_struct`, which represents an instance of the emulator. This opaque structure is exposed to users as `uc_engine*` but contains all the internal state and configuration.

```mermaid
classDiagram
    class uc_struct {
        +uc_arch arch
        +uc_mode mode
        +uc_err errnum
        +CPUState* cpu
        +TCGContext* tcg_ctx
        +AddressSpace address_space_memory
        +MemoryRegion* system_memory
        +struct list hook[UC_HOOK_MAX]
        +uint64_t timeout
        +bool stop_request
        +uc_invalidate_tb_t uc_invalidate_tb
    }
```

Sources: [uc_priv.h:266-426](), [include/unicorn/unicorn.h:24-25]()

### Key Components in uc_struct

| Component | Purpose |
|-----------|---------|
| `arch`, `mode` | Defines the guest architecture (e.g., `UC_ARCH_X86`) and mode (e.g., `UC_MODE_64`). |
| `cpu` | Pointer to the QEMU `CPUState`, holding guest registers and execution status. |
| `tcg_ctx` | The Tiny Code Generator context for JIT translation. |
| `address_space_memory` | The root QEMU `AddressSpace` for guest physical memory. |
| `hook[]` | An array of linked lists (`struct list`) storing registered callbacks for various events. |
| `uc_invalidate_tb` | Function pointer to invalidate translated blocks when memory changes. |

Sources: [uc_priv.h:266-426](), [uc.c:99-100]()

## Hook System Architecture

The hook system allows users to monitor and intercept various events during emulation. Hooks are stored in the `uc_struct` and triggered by the backend during execution.

```mermaid
graph TD
    subgraph "Hook Structure (uc_priv.h)"
        HK["struct hook"]
        HK_TYPE["type: UC_HOOK_*"]
        HK_ADDR["begin / end range"]
        HK_CB["callback function"]
        HK_REGIONS["hooked_regions (GHashTable)"]
    end
    
    subgraph "Trigger Points"
        CODE_EXEC["TCG Code Generation"]
        MEM_ACCESS["SoftMMU (cputlb.c)"]
        INTR_EVENT["CPU Interrupts"]
    end
    
    HK_TYPE --> |"UC_HOOK_CODE"| CODE_EXEC
    HK_TYPE --> |"UC_HOOK_MEM_READ"| MEM_ACCESS
    HK_TYPE --> |"UC_HOOK_INTR"| INTR_EVENT
```

Sources: [uc_priv.h:160-173](), [uc.c:76-92](), [include/unicorn/unicorn.h:199-213]()

### Hook Management Functions
*   `hook_insert` / `hook_append`: Internal functions to add a `struct hook` to the engine's lists. [uc.c:76-92]()
*   `hook_delete`: Manages the reference count and destruction of hook objects. [uc.c:102-112]()
*   `clear_deleted_hooks`: Cleans up hooks marked for deletion after an emulation cycle. [uc.c:34]()

## Memory Management System

Unicorn wraps QEMU's complex memory hierarchy into a flat mapping model while retaining support for advanced features like MMIO.

| Function | Internal Implementation |
|-----------|-------------------|
| `uc_mem_map` | Allocates `MemoryRegion` and adds it to `system_memory`. [uc.c:1264-1281]() |
| `uc_mem_protect` | Modifies `MemoryRegion` permissions (Read/Write/Exec). [uc.c:1328]() |
| `uc_mmio_map` | Maps a region with custom `read`/`write` callbacks. [uc.c:1305]() |
| `uc_mem_read` / `uc_mem_write` | Proxies to `cpu_physical_memory_rw`. [qemu/unicorn_common.h:20-30]() |

Sources: [uc.c:1264-1328](), [qemu/unicorn_common.h:188-215]()

## Architecture-Specific Implementation

Each architecture (x86, ARM, etc.) provides a `unicorn.h` header and implementation that bridges Unicorn's generic API to QEMU's target-specific internals.

```mermaid
graph LR
    UC_C["uc.c (Generic)"]
    
    subgraph "Target Bridges"
        X86_U["qemu/target/i386/unicorn.h"]
        ARM_U["qemu/target/arm/unicorn.h"]
        MIPS_U["qemu/target/mips/unicorn.h"]
    end
    
    UC_C --> X86_U
    UC_C --> ARM_U
    UC_C --> MIPS_U
```

Sources: [uc.c:19-28](), [include/unicorn/unicorn.h:29-38]()

### Key Architecture Files
*   **x86**: `qemu/target/i386/unicorn.h` [uc.c:21]()
*   **ARM**: `qemu/target/arm/unicorn.h` [uc.c:22]()
*   **MIPS**: `qemu/target/mips/unicorn.h` [uc.c:23]()
*   **RISC-V**: `qemu/target/riscv/unicorn.h` [uc.c:26]()

## Control Interface (uc_ctl)

The `uc_ctl` API provides a unified way to query or modify engine parameters that are not covered by standard memory/register APIs.

*   **Page Size**: `UC_CTL_UC_PAGE_SIZE` allows changing the alignment requirement (default 4KB). [tests/unit/test_ctl.c:89]()
*   **CPU Model**: `UC_CTL_CPU_MODEL` selects specific CPU subtypes (e.g., Cortex-M7). [tests/unit/test_ctl.c:234]()
*   **TB Cache**: `UC_CTL_TB_REQUEST_CACHE` manages the JIT translation block lifecycle. [tests/unit/test_ctl.c:159]()
*   **Exits**: `UC_CTL_UC_EXITS` configures multiple exit points for emulation. [tests/unit/test_ctl.c:109]()

Sources: [include/unicorn/unicorn.h:531-593](), [tests/unit/test_ctl.c:87-110]()

## Language Bindings Architecture

Unicorn uses a `const_generator.py` script to ensure that architecture constants (registers, instructions, errors) are synchronized across all supported languages.

```mermaid
graph TD
    SCR["const_generator.py"]
    HDR["include/unicorn/*.h"]
    
    subgraph "Generated Bindings"
        PY["bindings/python/unicorn/unicorn_const.py"]
        RS["bindings/rust/unicorn-engine/src/unicorn_const.rs"]
        GO["bindings/go/unicorn/unicorn_const.go"]
    end
    
    HDR --> SCR
    SCR --> PY
    SCR --> RS
    SCR --> GO
```

Sources: [bindings/ruby/Makefile:10-11](), [Cargo.toml:1-17](), [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:26-36]()

## Build System

Unicorn uses **CMake** as its primary build system.

*   **Architecture Selection**: Controlled via the `UNICORN_ARCH` cache string in CMake. [CMakeLists.txt:89]()
*   **Apple Silicon Support**: Handles JIT write protection via `tcg-apple-jit.h` and `jit_write_protect`. [uc.c:30, 38-74]()
*   **MSVC Support**: Uses shims in the `msvc/` directory to provide C99/POSIX compatibility for Windows. [CMakeLists.txt:97-105]()

Sources: [CMakeLists.txt:83-105](), [uc.c:38-74]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [bindings/Makefile](bindings/Makefile)
- [bindings/const_generator.py](bindings/const_generator.py)
- [bindings/go/Makefile](bindings/go/Makefile)
- [bindings/haskell/README.TXT](bindings/haskell/README.TXT)
- [bindings/haskell/Setup.hs](bindings/haskell/Setup.hs)
- [bindings/haskell/samples/SampleArm.hs](bindings/haskell/samples/SampleArm.hs)
- [bindings/haskell/samples/SampleArm64.hs](bindings/haskell/samples/SampleArm64.hs)
- [bindings/haskell/samples/SampleM68k.hs](bindings/haskell/samples/SampleM68k.hs)
- [bindings/haskell/samples/SampleMips.hs](bindings/haskell/samples/SampleMips.hs)
- [bindings/haskell/samples/SampleSparc.hs](bindings/haskell/samples/SampleSparc.hs)
- [bindings/python/Makefile](bindings/python/Makefile)
- [docs/Testing.md](docs/Testing.md)
- [tests/README.md](tests/README.md)

</details>



This document provides technical guidelines for contributing to the Unicorn Engine project. It outlines the process for adding architecture support, updating constants across language bindings, writing tests, and reporting security vulnerabilities.

## Adding New Architecture Support

Adding a new architecture to Unicorn requires modifying both the core engine (based on QEMU) and the public headers. 

1.  **Core Implementation**: Integrate the architecture into the `qemu/` directory and ensure it is properly namespaced using the `UNICORN_ARCH_POSTFIX` system to avoid symbol collisions.
2.  **Public Header**: Add the architecture-specific register and mode constants in a new header file under `include/unicorn/` (e.g., `include/unicorn/myarch.h`).
3.  **Constant Generation**: Update the `bindings/const_generator.py` script to include the new header so that constants are propagated to all supported language bindings [bindings/const_generator.py:9-10]().

Sources: [bindings/const_generator.py:7-10](), [bindings/const_generator.py:158-162]()

## Updating Language Bindings (const_generator.py)

Unicorn uses a centralized system to ensure that constants (registers, errors, modes) remain synchronized across all language bindings.

### Data Flow for Constants

The `const_generator.py` script parses C header files in `include/unicorn/` and generates source files for Python, Go, Java, Ruby, .NET, Pascal, and Zig.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["C Header Definitions"]
        Process["Constant Generation Script"]
        Output["Language-Specific Constants"]
    end

    subgraph "Code Entity Space"
        Headers["include/unicorn/*.h"]
        Generator["bindings/const_generator.py"]
        PyConst["bindings/python/unicorn/*_const.py"]
        GoConst["bindings/go/unicorn/*_const.go"]
        JavaConst["bindings/java/src/main/java/unicorn/*Const.java"]

        Headers -->|Parsed by| Generator
        Generator -->|Writes to| PyConst
        Generator -->|Writes to| GoConst
        Generator -->|Writes to| JavaConst
    end
```

### Key Functions and Templates
- **`template`**: A dictionary containing formatting rules for each language, including `header`, `footer`, and `line_format` [bindings/const_generator.py:11-152]().
- **`gen(lang)`**: The main entry point that reads headers and applies the templates to generate the `.tmp` files [bindings/const_generator.py:157-164]().
- **`MARKUP`**: The string `//>` is used in headers to indicate comments that should be preserved in the generated binding files [bindings/const_generator.py:155-155](), [bindings/const_generator.py:188-190]().

### Usage
To update all bindings after changing a header:
```bash
cd bindings
make build
```
This triggers the `gen_const` target in subdirectories or calls `const_generator.py` directly for specific languages [bindings/Makefile:22-29]().

Sources: [bindings/const_generator.py:11-152](), [bindings/Makefile:22-29](), [bindings/python/Makefile:5-6]()

## Testing Requirements

Contributors are expected to provide tests for new features or bug fixes. Unicorn employs several testing tiers.

| Tier | Directory | Description |
| :--- | :--- | :--- |
| **Unit Tests** | `tests/unit/` | C-based unit tests using `unicorn_test.h`. The primary location for new tests [docs/Testing.md:5-13](). |
| **Regression** | `tests/regress/` | Tests in Python and C to prevent recurrence of past bugs [docs/Testing.md:6-6](). |
| **Fuzzing** | `tests/fuzz/` | Multi-architecture fuzz drivers integrated with OSS-Fuzz [docs/Testing.md:8-8](). |
| **Binding Tests** | `bindings/` | Language-specific tests (e.g., `go test` for Go bindings) [bindings/go/Makefile:11-12](). |

### Sample Validation
The `bindings/Makefile` includes a `test` target that compares the output of C samples against their Python counterparts to ensure binding parity [bindings/Makefile:35-47]().

```mermaid
sequenceDiagram
    participant C as samples/*.c
    participant P as bindings/python/*.py
    participant M as bindings/Makefile
    M->>C: Compile and Run (ENV_VARS)
    C-->>M: Output C.txt
    M->>P: Run Python Script
    P-->>M: Output Py.txt
    M->>M: diff -u C.txt Py.txt
```

Sources: [docs/Testing.md:1-13](), [bindings/Makefile:35-47](), [bindings/go/Makefile:11-12]()

## Security Reporting

Security vulnerabilities should be reported privately to the maintainers rather than through public GitHub issues.

**Contact Points:**
- Nguyen Anh Quynh: `aquynh -at- gmail.com` [SECURITY.md:1-1]()
- `mio -at- lazym.io` [SECURITY.md:3-3]()

Sources: [SECURITY.md:1-4]()

## Language-Specific Guidelines

### Haskell Bindings
Haskell contributions require the `c2hs` tool. To build and test:
1. Install core engine: `sudo ./make.sh install` [bindings/haskell/README.TXT:9-11]().
2. Build binding: `cabal install` [bindings/haskell/README.TXT:17-17]().
3. Run samples: `ghc --make samples/SampleArm.hs` [bindings/haskell/README.TXT:31-31]().

### Python Bindings
Python contributions must maintain compatibility with the `setup.py` build system. Use `make sdist` or `make bdist` to test package generation [bindings/python/Makefile:29-54]().

Sources: [bindings/haskell/README.TXT:1-32](), [bindings/python/Makefile:1-85]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/dotnet/UnicornEngine/Const/Common.fs](bindings/dotnet/UnicornEngine/Const/Common.fs)
- [bindings/go/unicorn/unicorn_const.go](bindings/go/unicorn/unicorn_const.go)
- [bindings/java/src/main/java/unicorn/UnicornConst.java](bindings/java/src/main/java/unicorn/UnicornConst.java)
- [bindings/pascal/unicorn/UnicornConst.pas](bindings/pascal/unicorn/UnicornConst.pas)
- [bindings/python/unicorn/unicorn_const.py](bindings/python/unicorn/unicorn_const.py)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb)
- [bindings/zig/unicorn/sparc_const.zig](bindings/zig/unicorn/sparc_const.zig)
- [bindings/zig/unicorn/unicorn_const.zig](bindings/zig/unicorn/unicorn_const.zig)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [msvc/config-host.h](msvc/config-host.h)
- [qemu/aarch64.h](qemu/aarch64.h)
- [qemu/accel/tcg/translate-all.c](qemu/accel/tcg/translate-all.c)
- [qemu/arm.h](qemu/arm.h)
- [qemu/configure](qemu/configure)
- [qemu/fpu/softfloat.c](qemu/fpu/softfloat.c)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/fpu/softfloat.h](qemu/include/fpu/softfloat.h)
- [qemu/include/tcg/tcg-apple-jit.h](qemu/include/tcg/tcg-apple-jit.h)
- [qemu/include/tcg/tcg.h](qemu/include/tcg/tcg.h)
- [qemu/m68k.h](qemu/m68k.h)
- [qemu/mips.h](qemu/mips.h)
- [qemu/mips64.h](qemu/mips64.h)
- [qemu/mips64el.h](qemu/mips64el.h)
- [qemu/mipsel.h](qemu/mipsel.h)
- [qemu/softmmu/cpus.c](qemu/softmmu/cpus.c)
- [qemu/sparc.h](qemu/sparc.h)
- [qemu/sparc64.h](qemu/sparc64.h)
- [qemu/target/arm/arm_ldst.h](qemu/target/arm/arm_ldst.h)
- [qemu/target/arm/cpu.h](qemu/target/arm/cpu.h)
- [qemu/target/arm/helper.c](qemu/target/arm/helper.c)
- [qemu/target/arm/unicorn_arm.c](qemu/target/arm/unicorn_arm.c)
- [qemu/tcg/optimize.c](qemu/tcg/optimize.c)
- [qemu/tcg/tcg.c](qemu/tcg/tcg.c)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [qemu/x86_64.h](qemu/x86_64.h)
- [samples/sample_all.sh](samples/sample_all.sh)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [samples/sample_mmu.c](samples/sample_mmu.c)
- [tests/unit/test_arm.c](tests/unit/test_arm.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Unicorn Engine. It serves as a technical reference for engineers to understand the mapping between abstract emulation concepts and their concrete implementations in the source code.

## Core Engine Terms

### uc_engine
The primary handle for a Unicorn emulator instance. It is an opaque pointer to a `struct uc_struct` which maintains the entire state of the emulation, including the virtual CPU, memory maps, hooks, and architecture-specific configurations.
*   **Definition**: [include/unicorn/unicorn.h:24-25]()
*   **Implementation**: `struct uc_struct` is defined in [include/uc_priv.h:243-392]()

### TCG (Tiny Code Generator)
The JIT (Just-In-Time) compilation backend inherited and modified from QEMU. It translates guest machine instructions (e.g., x86, ARM) into host machine instructions.
*   **Core Implementation**: [qemu/tcg/tcg.c:1-24]()
*   **Optimization Layer**: [qemu/tcg/optimize.c:1-20]()
*   **Buffer Management**: Controlled via `uc_ctl` with `UC_CTL_TCG_BUFFER_SIZE` [include/unicorn/unicorn.h:873-874]()

### Translation Block (TB)
A basic block of guest code translated by TCG as a single unit. TBs are cached to improve performance.
*   **Definition**: `struct TranslationBlock` [qemu/include/exec/exec-all.h]() (referenced in [include/uc_priv.h:51]())
*   **Lifecycle**: Managed in [qemu/accel/tcg/translate-all.c:1-32]()
*   **Invalidation**: Handled by `uc_invalidate_tb` [uc.c:94-100]()

### Hook (uc_hook)
A mechanism to intercept and monitor emulation events (memory R/W, code execution, interrupts). Hooks are stored in linked lists within the `uc_engine` and triggered during the TCG execution loop.
*   **Data Structure**: `struct hook` [include/uc_priv.h:160-173]()
*   **Management**: Functions `hook_insert`, `hook_append`, and `hook_delete` [uc.c:76-112]()

---

## Memory Management Jargon

### SoftMMU
A software-implemented Memory Management Unit. Unicorn uses this to simulate complex memory behaviors (permissions, TLB, MMIO) without requiring hardware-level virtualization.
*   **TLB Flushing**: `uc_tcg_flush_tlb` [include/uc_priv.h:145-146]()
*   **Implementation**: Core logic resides in [qemu/accel/tcg/cputlb.c]() (referenced via `uc->uc_tcg_flush_tlb` in [include/uc_priv.h:145-146]())

### MMIO (Memory Mapped I/O)
Memory regions that, when accessed, trigger user-defined C callbacks instead of reading/writing to a raw buffer.
*   **Mapping API**: `uc_mmio_map` [uc.c:744-754]()
*   **Callback Structure**: `mmio_cbs` [include/uc_priv.h:54-60]()

### FlatView / AddressSpace
Internal QEMU structures used to represent the memory hierarchy. A `FlatView` is a "flattened" representation of all `MemoryRegion`s visible to the CPU.
*   **Internal References**: [include/uc_priv.h:117-119]()
*   **Memory Mapping**: `uc_mem_map` eventually updates these structures [uc.c:643-653]()

---

## Domain Concepts and Flow

### Natural Language to Code Entity Mapping

The following diagram bridges high-level emulation requests to the internal function pointers maintained in `uc_priv.h`.

**Emulation Control Flow**
```mermaid
graph TD
    "User Application" -- "uc_emu_start()" --> A["uc.c: uc_emu_start()"]
    A -- "Setup JIT State" --> B["uc.c: save_jit_state()"]
    B -- "Execute Loop" --> C["qemu/softmmu/cpus.c: tcg_cpu_exec()"]
    C -- "Lookup TB" --> D["qemu/accel/tcg/cpu-exec.c: tb_find()"]
    D -- "Not Found?" --> E["qemu/accel/tcg/translate-all.c: tb_gen_code()"]
    E -- "JIT Compile" --> F["qemu/tcg/tcg.c: tcg_gen_code()"]
    F -- "Run Native Code" --> G["Host CPU Execution"]
    G -- "Memory Access Hook?" --> H["uc.c: hook_mem_read/write"]
```
*Sources: [uc.c:40-48](), [uc.c:543-550](), [include/uc_priv.h:149-154]()*

**Memory Mapping Hierarchy**
```mermaid
graph LR
    subgraph "Public API Space"
        API["uc_mem_map()"]
    end

    subgraph "Internal Engine Space (uc_struct)"
        UC["uc_engine (uc_priv.h)"]
        UC_MAP["uc->uc_memory_map"]
    end

    subgraph "QEMU Backend Space"
        MR["MemoryRegion (memory.h)"]
        AS["AddressSpace"]
        FV["FlatView"]
    end

    API --> UC_MAP
    UC_MAP --> MR
    MR --> AS
    AS --> FV
```
*Sources: [uc.c:643-653](), [include/uc_priv.h:104-113](), [include/uc_priv.h:117-119]()*

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **PC** | Program Counter | The register holding the address of the current instruction. | `uc_get_pc_t` [include/uc_priv.h:102]() |
| **TB** | Translation Block | A sequence of instructions translated by the JIT. | `struct TranslationBlock` [include/uc_priv.h:51]() |
| **TLB** | Translation Lookaside Buffer | A cache used to speed up virtual-to-physical address translation. | `uc_tcg_flush_tlb` [include/uc_priv.h:146]() |
| **MMIO** | Memory Mapped I/O | I/O operations performed via memory access. | `uc_memory_map_io_t` [include/uc_priv.h:124-130]() |
| **COW** | Copy On Write | Optimization where memory is shared until modified. | `uc_mem_cow_t` [include/uc_priv.h:89-91]() |
| **LEB128** | Little Endian Base 128 | Variable-length code compression used in TB metadata. | `encode_sleb128` [qemu/accel/tcg/translate-all.c:189-205]() |

---

## Internal Control Macros

### UC_INIT
A macro used to ensure the engine is initialized before performing operations. It handles JIT state protection for Apple Silicon (M1/M2).
*   **Definition**: [uc.c:247-251]()
*   **JIT Protection**: `save_jit_state` [uc.c:40-48]()

### UNICORN_EXPORT
A macro used to define the visibility of API functions for shared libraries (DLLs on Windows, SO on Linux).
*   **Definition**: [include/unicorn/unicorn.h:46-60]()

### UNICORN_ARCH_POSTFIX
Used during the build process to namespace QEMU symbols to avoid collisions between different architecture backends.
*   **Logic**: Handled in the build system and referenced in [qemu/unicorn_common.h]() (referenced in [uc.c:19-28]())

---
**Sources:**
*   [uc.c:1-251]()
*   [include/unicorn/unicorn.h:1-196]()
*   [include/uc_priv.h:1-173]()
*   [qemu/accel/tcg/translate-all.c:1-205]()
*   [qemu/tcg/tcg.c:1-156]()