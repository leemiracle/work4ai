<!-- source: DeepWiki mcp.deepwiki.com · repo michalmalik/linux-re-101 · page 4 Fundamentals (101) · fetched 2026-11-16 -->

# Fundamentals (101)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the foundational knowledge and practical skills required for Linux reverse engineering beginners. It focuses on hands-on learning resources that teach assembly language basics, ELF binary structure analysis, system call mechanics, and program execution fundamentals across multiple architectures (x86, x86-64, ARM, MIPS).

For quick reference materials during analysis work, see [Quick Reference Materials](#2). For essential theoretical background, see [Essential Readings](#3). For advanced linking and loading concepts, see [Advanced Topics (201)](#5).

## Architecture-Specific Assembly Foundations

The fundamentals begin with understanding assembly language across the primary Linux architectures. Each architecture has distinct instruction sets, calling conventions, and register usage patterns that affect reverse engineering approaches.

### Architecture Overview

```mermaid
graph TB
    subgraph "Assembly Language Foundation"
        A["x86 Assembly"<br/>"32-bit Intel"]
        B["x86-64 Assembly"<br/>"64-bit AMD64"]
        C["ARM Assembly"<br/>"32-bit RISC"]
        D["MIPS Assembly"<br/>"32/64-bit RISC"]
    end
    
    subgraph "Calling Conventions"
        E["x86 cdecl"<br/>"Stack-based parameters"]
        F["x86-64 SysV ABI"<br/>"Register-based parameters"]
        G["ARM AAPCS"<br/>"Register allocation"]
        H["MIPS O32/N32/N64"<br/>"Register conventions"]
    end
    
    subgraph "System Interface"
        I["int 0x80"<br/>"x86 syscall"]
        J["syscall instruction"<br/>"x86-64 syscall"]
        K["svc #0"<br/>"ARM syscall"]
        L["syscall instruction"<br/>"MIPS syscall"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
```

**Sources:** [README.md:36-41]()

### Register Usage Patterns

| Architecture | General Purpose | Stack Pointer | Return Value | System Call |
|--------------|----------------|---------------|-------------|-------------|
| x86 | `eax`, `ebx`, `ecx`, `edx` | `esp` | `eax` | `eax` (number) |
| x86-64 | `rax`, `rbx`, `rcx`, `rdx`, `rsi`, `rdi` | `rsp` | `rax` | `rax` (number) |
| ARM | `r0-r12` | `sp` (r13) | `r0` | `r7` (number) |
| MIPS | `$t0-$t9`, `$s0-$s7` | `$sp` | `$v0` | `$v0` (number) |

**Sources:** [README.md:12-15]()

## ELF Binary Structure Analysis

Understanding ELF (Executable and Linkable Format) structure is fundamental to Linux reverse engineering. The format defines how executables, shared libraries, and object files are organized.

### ELF Header and Program Structure

```mermaid
graph TD
    subgraph "ELF File Structure"
        A["ELF Header"<br/>"e_ident, e_entry, e_phoff"]
        B["Program Header Table"<br/>"PT_LOAD, PT_DYNAMIC, PT_INTERP"]
        C["Section Header Table"<br/>".text, .data, .bss, .symtab"]
        D["String Tables"<br/>".strtab, .dynstr"]
    end
    
    subgraph "Memory Layout"
        E["Text Segment"<br/>"Executable code"]
        F["Data Segment"<br/>"Initialized data"]
        G["BSS Segment"<br/>"Uninitialized data"]
        H["Stack"<br/>"Runtime stack"]
    end
    
    subgraph "Dynamic Linking"
        I["PLT"<br/>"Procedure Linkage Table"]
        J["GOT"<br/>"Global Offset Table"]
        K["Dynamic Symbol Table"<br/>".dynsym"]
    end
    
    A --> B
    B --> C
    B --> E
    B --> F
    B --> G
    
    C --> I
    C --> J
    C --> K
    
    E --> H
```

**Sources:** [README.md:42-45]()

### Key ELF Analysis Resources

The fundamental ELF dissection process involves:

1. **Header Analysis**: Understanding `e_entry` (entry point), `e_phoff` (program header offset), and `e_machine` (architecture)
2. **Program Headers**: Analyzing `PT_LOAD` segments for memory mapping, `PT_INTERP` for dynamic linker path
3. **Section Analysis**: Examining `.text` for code, `.rodata` for constants, `.got.plt` for dynamic imports
4. **Symbol Resolution**: Understanding symbol tables and dynamic linking mechanisms

**Sources:** [README.md:9], [README.md:42-43]()

## System Call Interface Mechanics

System calls provide the interface between user space programs and the kernel. Understanding their anatomy is crucial for reverse engineering program behavior.

### System Call Execution Flow

```mermaid
sequenceDiagram
    participant U as "User Program"
    participant L as "libc wrapper"
    participant K as "Kernel"
    participant S as "System Call Handler"
    
    U->>L: "Function call (e.g., write())"
    L->>L: "Set syscall number in register"
    L->>K: "Trigger syscall instruction"
    K->>S: "Dispatch to handler"
    S->>S: "Execute kernel function"
    S->>K: "Return result"
    K->>L: "Return to user space"
    L->>U: "Return value"
```

**Sources:** [README.md:46-48]()

### Architecture-Specific System Call Mechanisms

| Architecture | Instruction | Number Register | Parameters | Return |
|--------------|-------------|----------------|------------|--------|
| x86 | `int 0x80` | `eax` | `ebx`, `ecx`, `edx`, `esi`, `edi`, `ebp` | `eax` |
| x86-64 | `syscall` | `rax` | `rdi`, `rsi`, `rdx`, `r10`, `r8`, `r9` | `rax` |
| ARM | `svc #0` | `r7` | `r0`, `r1`, `r2`, `r3`, `r4`, `r5` | `r0` |
| MIPS | `syscall` | `$v0` | `$a0`, `$a1`, `$a2`, `$a3`, `$t0`, `$t1` | `$v0` |

**Sources:** [README.md:8], [README.md:46]()

## Program Startup and Execution Process

Understanding how Linux programs start execution is essential for reverse engineering, especially when dealing with packed or obfuscated binaries.

### Linux Program Startup Sequence

```mermaid
graph TD
    subgraph "Kernel Load Process"
        A["execve() system call"]
        B["ELF loader in kernel"]
        C["Memory mapping setup"]
        D["Stack initialization"]
    end
    
    subgraph "Dynamic Linker Phase"
        E["ld-linux.so execution"]
        F["Dependency resolution"]
        G["Symbol relocation"]
        H["PLT/GOT setup"]
    end
    
    subgraph "Program Initialization"
        I["Auxiliary vector setup"]
        J["Environment setup"]
        K["Stack frame preparation"]
        L["Jump to main()"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

**Sources:** [README.md:49-57]()

### Stack Layout at Program Start

The initial stack contains crucial information for program execution:

| Stack Content | Description | Location |
|---------------|-------------|----------|
| `argc` | Argument count | Top of stack |
| `argv[]` | Argument pointers | After argc |
| `envp[]` | Environment pointers | After argv |
| `auxv[]` | Auxiliary vectors | After envp |
| String data | Actual strings | Bottom |

**Sources:** [README.md:49], [README.md:54]()

### Key Startup Components

1. **ld-linux.so**: The dynamic linker (`/lib64/ld-linux-x86-64.so.2` on x86-64)
2. **Auxiliary Vectors**: Kernel-provided information (AT_ENTRY, AT_PHDR, AT_BASE)
3. **linux-gate.so.1**: Virtual DSO for system call optimization
4. **Process States**: Understanding TASK_RUNNING, TASK_INTERRUPTIBLE, etc.

**Sources:** [README.md:55-57]()

## Practical Learning Approach

### Recommended Learning Sequence

1. **Assembly Fundamentals**: Start with target architecture assembly basics
2. **ELF Dissection**: Analyze simple "hello world" binaries with hex editors and tools
3. **System Call Tracing**: Use `strace` to observe program behavior
4. **Startup Analysis**: Debug program initialization with `gdb`
5. **Stack Analysis**: Examine stack layout and calling conventions

### Essential Analysis Tools

```mermaid
graph LR
    subgraph "Static Analysis"
        A["readelf"<br/>"ELF structure analysis"]
        B["objdump"<br/>"Disassembly and sections"]
        C["hexdump"<br/>"Raw binary inspection"]
    end
    
    subgraph "Dynamic Analysis"
        D["gdb"<br/>"Interactive debugging"]
        E["strace"<br/>"System call tracing"]
        F["ltrace"<br/>"Library call tracing"]
    end
    
    subgraph "Advanced Tools"
        G["radare2"<br/>"Comprehensive analysis"]
        H["IDA Pro"<br/>"Professional disassembler"]
        I["Ghidra"<br/>"NSA reverse engineering"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> G
    E --> G
    F --> G
```

**Sources:** [README.md:42-57]()

The fundamentals provide the foundation for more advanced topics including dynamic linking internals, binary protection mechanisms, and exploitation techniques covered in subsequent sections.

**Sources:** [README.md:34-57]()

---

