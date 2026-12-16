<!-- source: DeepWiki mcp.deepwiki.com · repo mytechnotalent/Reverse-Engineering · page 2 Architecture-Specific Courses · fetched 2026-11-16 -->

# Architecture-Specific Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [reversing-for-everyone.pdf](reversing-for-everyone.pdf)

</details>



## Purpose and Scope

This document provides a high-level overview of the architecture-specific reverse engineering courses available in the repository. These courses are organized by processor architecture, providing systematic instruction in reverse engineering techniques tailored to x86, x64, ARM-32, ARM-64, and RISC-V. 

For platform-specific implementations (e.g., Windows API, Embedded Systems) or language-specific analysis (e.g., Go, Rust), please refer to [Platform-Specific Courses](#3).

## Course Catalog Overview

The repository offers five main architecture-specific course tracks. The progression typically moves from 32-bit fundamentals to 64-bit complexities and specialized RISC architectures.

```mermaid
flowchart TD
    ASC["Architecture-Specific Courses"] --> X86["x86 Course
    (40 Lessons)
    Lessons 1-40"]
    ASC --> X64["x64 Course
    (43 Lessons)
    Lessons 121-163"]
    ASC --> ARM32["ARM-32 Courses"]
    ASC --> ARM64["ARM-64 Course
    (20 Lessons)
    Lessons 164-183"]
    ASC --> RISCV["RISC-V Course
    (9+ Chapters)
    RP2350 Hazard3"]
    
    ARM32 --> ARM32_1["ARM-32 Course 1
    (25 Lessons)
    Lessons 41-65"]
    ARM32 --> ARM32_2["ARM-32 Course 2
    (49 Lessons)
    Lessons 66-114"]
    ARM32 --> ARM32_P["ARM-32 Project
    (6 Lessons)
    Lessons 115-120"]
    
    X86 -.-> X64
    ARM32_1 -.-> ARM32_2
    ARM32_2 -.-> ARM32_P
    ARM32_P -.-> ARM64
```
Sources: [README.md:68-73](), [README.md:83-83](), [README.md:98-158](), [README.md:690-705](), [README.md:1716-1725]()

## Architecture-to-Code Mapping

The following diagram bridges natural language architectural concepts to specific code entities and lesson focuses found within the repository.

```mermaid
graph LR
    subgraph "Natural Language Space"
        RE["Reverse Engineering"]
        MAL["Malware Analysis"]
        DEB["Dynamic Debugging"]
        HW["Hardware Interaction"]
    end

    subgraph "Code Entity Space"
        GDB["GDB Debugger
        (Lesson 8)"]
        WINAPI["CreateDirectoryW
        (Lesson 210)"]
        H3["Hazard3 Core
        (RISC-V)"]
        AAPCS["Calling Convention
        (ARM-64)"]
    end

    RE --> GDB
    MAL --> WINAPI
    DEB --> AAPCS
    HW --> H3
```
Sources: [README.md:13-15](), [README.md:135-138](), [README.md:909-915](), [README.md:1716-1725]()

## Course Summaries

### x86 Course (Lessons 1-40)
The x86 course focuses on the fundamentals of 32-bit Intel architecture. It introduces malware analysis techniques, including static and dynamic analysis, and the use of `GDB` to inspect memory and registers.
*   **Key Focus**: Registers, Flags, Stack/Heap, and Assembly basics.
*   **For details, see [x86 Course](#2.1).**

Sources: [README.md:98-158]()

### x64 Course (Lessons 121-163)
This course details the transition from 32-bit to 64-bit systems. It covers the expanded register set, new calling conventions, and shadow stacks.
*   **Key Focus**: 64-bit pointers, bit manipulation, and boot sector analysis.
*   **For details, see [x64 Course](#2.2).**

Sources: [README.md:690-750]()

### ARM-32 Courses (Lessons 41-120)
The ARM-32 track is split into three sections: Course 1 (Fundamentals), Course 2 (Advanced), and a Project Course. It covers the unique aspects of ARM like the Current Program Status Register (CPSR) and the Link Register (LR).
*   **Key Focus**: Instruction Pipeline, Load/Store architecture, and practical data hacking.
*   **For details, see [ARM-32 Courses](#2.3).**

Sources: [README.md:278-300](), [README.md:407-420](), [README.md:655-660]()

### ARM-64 Course (Lessons 164-183)
Focuses on 64-bit ARM architecture (AArch64) primarily using Raspberry Pi and Kali Linux environments. It explores the Procedure Call Standard (AAPCS).
*   **Key Focus**: 64-bit registers (X0-X30), program flow, and primitive data types.
*   **For details, see [ARM-64 Course](#2.4).**

Sources: [README.md:909-930]()

### RISC-V Course
The RISC-V course is a modern addition focusing on the Hazard3 core found in the RP2350 (Raspberry Pi Pico 2). It introduces the open-source ISA and the `ilp32` calling convention.
*   **Key Focus**: Register file (x0-x31), compressed instructions (`rv32ic`), and memory-mapped I/O.
*   **For details, see [RISC-V Course](#2.5).**

Sources: [README.md:1716-1765]()

## Architectural Comparison

| Feature | x86 | x64 | ARM-32 | ARM-64 | RISC-V |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Bit Width** | 32-bit | 64-bit | 32-bit | 64-bit | 32-bit (RP2350) |
| **Design** | CISC | CISC | RISC | RISC | RISC |
| **Debugger** | GDB | x64dbg / GDB | GDB | GDB | GDB / OpenOCD |
| **Core Entity** | EAX, EBX... | RAX, RBX... | R0-R15 | X0-X30 | x0-x31 |

```mermaid
graph TD
    subgraph "Instruction Mapping"
        X86_ADD["ADD EAX, EBX"] -- "Equivalent" --> ARM_ADD["ADD R0, R0, R1"]
        ARM_ADD -- "Equivalent" --> RV_ADD["add a0, a0, a1"]
    end
```
Sources: [README.md:145-148](), [README.md:295-300](), [README.md:909-915](), [README.md:1755-1765]()

---

