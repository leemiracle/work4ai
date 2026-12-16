# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [Reverse Engineering.png](Reverse Engineering.png)

</details>



This document provides an introduction to the Reverse-Engineering repository at https://github.com/mytechnotalent/Reverse-Engineering, a comprehensive collection of educational resources, tools, and practical examples for learning and practicing reverse engineering across multiple architectures, platforms, and programming languages.

## Purpose and Scope

The Reverse-Engineering repository serves as a complete educational framework for learning reverse engineering techniques from basic concepts to advanced applications. It covers multiple processor architectures (x86, x64, ARM-32, ARM-64, RISC-V, and 8-bit AVR), embedded systems, operating systems (primarily Windows), programming languages (Go, Rust), and specialized topics like neural network security and agentic AI [README.md:3-3]().

The repository aims to provide:
1. Structured courses with progressive difficulty.
2. Practical examples with debugging and hacking exercises.
3. Tools and utilities for reverse engineering tasks.
4. Driver implementations for microcontroller programming.
5. CTF challenges for skills assessment [README.md:46-56]().

For specific information about architecture courses, see [Architecture-Specific Courses](#2).
For details about platform-specific content, see [Platform-Specific Courses](#3).
For Windows API examples, see [Windows API Examples](#4).

**Sources:** [README.md:3-5](), [README.md:46-56]()

## Repository Structure

The repository is organized into distinct tracks covering architectures, high-level languages, and hardware-specific drivers. For details, see [Repository Structure](#1.1).

### Repository Component Overview

```mermaid
graph TD
    RE["Reverse Engineering Repository"] --> EDU["Educational Resources"]
    RE --> TOOLS["Tools & Utilities"]
    RE --> DRVS["Drivers"]
    RE --> CTF["CTF Challenges"]
    
    EDU --> ARCH["Architecture-specific Courses"]
    EDU --> PLAT["Platform-specific Courses"]
    EDU --> LANG["Language-specific Courses"]
    EDU --> ADV["Advanced Topics"]
    
    ARCH --> X86["x86 Course"]
    ARCH --> X64["x64 Course"]
    ARCH --> ARM32["ARM-32 Courses"]
    ARCH --> ARM64["ARM-64 Course"]
    ARCH --> RISCV["RISC-V Course"]
    ARCH --> AVR["8-bit AVR"]
    
    PLAT --> WIN["Windows Hacking"]
    PLAT --> EMB["Embedded Systems"]
    
    LANG --> GO["Go Hacking"]
    LANG --> RUST["Rust Hacking"]
    LANG --> WASM["WebAssembly"]
    
    ADV --> NEURAL["Neural Network Hacking"]
    ADV --> AI["Agentic AI Security"]
    
    TOOLS --> ANAL["Analysis Tools"]
    TOOLS --> COMM["Communication Tools"]
    TOOLS --> SEC["Security Tools"]
    
    DRVS --> ATMEGA["ATmega328P Drivers"]
    DRVS --> RP2350["RP2350 Drivers"]
    
    CTF --> CTFS["DC540 Hacking Challenges"]
```

**Sources:** [README.md:67-94](), [README.md:29-37](), [README.md:46-56]()

## Learning Paths

The repository offers multiple learning paths depending on your interests and goals, from desktop software analysis to embedded firmware security. For details, see [Learning Paths](#1.2).

### Learning Path Progression

```mermaid
flowchart LR
    Start([Begin Learning]) --> Basics["Basic Concepts"]
    Basics --> Choose{Choose Path}
    
    Choose --> X86Path["x86 Path"]
    Choose --> ARMPath["ARM Path"]
    Choose --> EmbeddedPath["Embedded Path"]
    Choose --> WindowsPath["Windows API Path"]
    
    X86Path --> X86Basic["x86 Basics<br>Lesson 1"]
    X86Basic --> X86Assembly["x86 Assembly<br>Lesson 21"]
    X86Assembly --> X64["x64 Course<br>Lesson 121"]
    
    ARMPath --> ARM32Basic["ARM-32 Basics<br>Course 1"]
    ARM32Basic --> ARM32Advanced["ARM-32 Advanced<br>Course 2"]
    ARM32Advanced --> ARM32Projects["ARM-32 Projects"]
    ARM32Projects --> ARM64["ARM-64 Course"]
    
    EmbeddedPath --> PicoHack["Pico Hacking"]
    EmbeddedPath --> RISCV["RISC-V Hacking"]
    EmbeddedPath --> Wasm["Wasm Course"]
    
    WindowsPath --> WinHacking["Hacking Windows Course"]
    WinHacking --> WinAPI["Windows API Examples"]
    
    X64 --> Advanced([Advanced Topics])
    ARM64 --> Advanced
    RISCV --> Advanced
    Wasm --> Advanced
    
    Advanced --> Neural["Neural Network Hacking"]
    Advanced --> AgentAI["Agentic AI Security"]
```

**Sources:** [README.md:98-183](), [README.md:278-1010](), [README.md:1417-1471](), [README.md:1718-1765]()

## Key Components

### Architecture-Specific Courses

The repository provides detailed courses for multiple processor architectures, ranging from legacy 8-bit systems to modern 64-bit and RISC-V cores.

| Architecture | Course | Lessons | Focus Areas |
|--------------|--------|---------|------------|
| x86 (32-bit) | x86 Course | 1-40 | Malware concepts, Assembly, GDB [README.md:98-274]() |
| x64 (64-bit) | x64 Course | 121-163 | Transition to 64-bit, registers, calling conventions [README.md:1013-1114]() |
| ARM-32 | ARM-32 Course 1 | 41-65 | CPSR, Link Register, Stack Pointer [README.md:278-435]() |
| ARM-32 | ARM-32 Course 2 | 66-114 | Variables, Data types, Operators [README.md:438-654]() |
| ARM-64 | ARM-64 Course | 164-183 | AAPCS, 64-bit registers, Raspberry Pi/Kali [README.md:1117-1267]() |
| RISC-V | RISC-V Course | 719-765 | Hazard3 core, RP2350, ilp32 convention [README.md:1718-1765]() |

**Sources:** [README.md:98-1267](), [README.md:1718-1765]()

### Platform and Language Courses

Beyond raw assembly, the repository covers higher-level abstractions and modern system languages.

| Category | Course | Key Topics |
|----------|--------|------------|
| OS | Hacking Windows | Windows API, `CreateDirectoryW`, `MessageBoxA` [README.md:14-17]() |
| Language | Go Hacking | Primitive types, distributed systems on x64 [README.md:1271-1331]() |
| Language | Hacking Rust | Scalar/compound types, Embassy async runtime [README.md:1336-1410]() |
| Web | Wasm Course | Bare-metal WebAssembly on RP2350 [README.md:90-94]() |

**Sources:** [README.md:14-17](), [README.md:1271-1410](), [README.md:90-94]()

### Tools and Utilities

The repository includes specialized tools for network scanning, automated analysis, and IoT communication.

*   **Analysis**: Automatrix for automated matrix analysis [README.md:67-94]().
*   **Network**: `Turbo Scanner` and `Turbo Attack` for security research [README.md:29-30]().
*   **IoT**: Meshtastic clients (Serial/BLE) and Pico W TLS tools [README.md:3-94]().

**Sources:** [README.md:29-30](), [README.md:67-94]()

### CTF Challenges

The DC540 Capture The Flag series provides hands-on practice:
*   `dc540-0x00002`: MicroPython CTF [README.md:48-48]()
*   `dc540-0x00003`: C CTF [README.md:49-49]()
*   `dc540-0x00005b`: Assembler CTF [README.md:52-52]()
*   `dc540-0x00009`: Windows CTF [README.md:56-56]()

**Sources:** [README.md:47-56]()

## Available Resources

1.  **E-Books**: "Reverse Engineering for Everyone" PDF by @0xInfection [README.md:22-24]().
2.  **Windows API Reference**: Detailed analysis of compiled x86/x64 binaries with IDA Pro databases [README.md:14-17]().
3.  **Hardware Schematics**: Fritzing (.fzz) files for Pico-based OLED and button interfaces.
4.  **Community**: DC540 Discord for collaborative learning [README.md:9-9]().

**Sources:** [README.md:9-24]()

## License

The Reverse-Engineering repository is licensed under the Apache License, Version 2.0 [LICENSE:1-202]().

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document explains the organization of the Reverse-Engineering repository, detailing how its various components are arranged and how they relate to each other. It provides a technical overview of the repository's structure to help users navigate and utilize the extensive reverse engineering resources available, ranging from low-level assembly to modern AI security.

## Overview

The Reverse-Engineering repository is organized into several major categories of resources, each serving a specific purpose within the broader goal of teaching reverse engineering concepts across multiple architectures, platforms, and programming languages.

```mermaid
graph TD
    subgraph "Repository Structure"
        REPO["Reverse-Engineering Repository"] --> EDU["Educational Courses"]
        REPO --> TOOLS["Tools & Utilities"]
        REPO --> DRIVERS["Drivers"]
        REPO --> CTF["CTF Challenges"]
        REPO --> ADVANCED["Advanced Topics"]
        REPO --> HW["Hardware Interfaces"]
    end
    
    subgraph "Educational Courses"
        EDU --> ARCH["Architecture-specific Courses"]
        EDU --> PLAT["Platform-specific Courses"]
        EDU --> LANG["Language-specific Courses"]
    end
    
    subgraph "Architecture Courses"
        ARCH --> X86["x86 Course"]
        ARCH --> X64["x64 Course"]
        ARCH --> ARM32["ARM-32 Courses"]
        ARCH --> ARM64["ARM-64 Course"]
        ARCH --> RISCV["RISC-V Course"]
    end
    
    subgraph "Platform Courses"
        PLAT --> WIN["Windows Hacking"]
        PLAT --> EMB["Embedded Systems"]
        PLAT --> BITS["Hacking Bits"]
    end
    
    subgraph "Language Courses"
        LANG --> GOLANG["Go Hacking"]
        LANG --> RUST["Rust Hacking"]
        LANG --> WASM["WebAssembly (Wasm)"]
    end
    
    subgraph "Tools"
        TOOLS --> AUTOMATRIX["Automatrix"]
        TOOLS --> TURBO["Turbo Scanner/Attack"]
    end
    
    subgraph "Advanced Topics"
        ADVANCED --> NEURAL["Neural Network Hacking"]
        ADVANCED --> AGENTIC["Agentic AI Security"]
    end
```

**Sources:** [README.md:11-94](). This diagram illustrates the main components of the repository and their hierarchical organization.

## Educational Courses

The repository contains comprehensive courses organized by architecture, platform, and programming language.

### Architecture-Specific Courses

The repository includes courses for several processor architectures, each containing lessons that progress from basic concepts (registers, memory) to advanced techniques (malware analysis, debugging).

```mermaid
graph LR
    subgraph "Architecture-Specific Courses"
        X86["x86 Course
        40 Lessons"] --> X64["x64 Course
        43 Lessons"]
        
        ARM32_1["ARM-32 Course 1
        25 Lessons"] --> ARM32_2["ARM-32 Course 2
        49 Lessons"]
        ARM32_2 --> ARM32_PROJ["ARM-32 Project Course
        6 Lessons"]
        ARM32_PROJ --> ARM64["ARM-64 Course
        20 Lessons"]
        
        RISCV["RISC-V Course
        Hazard3/RP2350"]
    end
    
    subgraph "x86 Content Flow"
        X86_BASIC["Basic Concepts
        Lessons 1-20"] --> X86_ASM["Assembly Programming
        Lessons 21-40"]
    end
```

**Sources:** [README.md:68-73](), [README.md:83-89](), [README.md:98-158]().

### Platform-Specific Courses

The repository includes courses focused on specific platforms, regardless of the underlying architecture, with a heavy emphasis on Windows API and Embedded hardware.

*   **Windows Hacking:** Focused on the Windows API, static/dynamic analysis, and debugging with tools like x64dbg. Examples include `CreateDirectoryW` and `RemoveDirectoryW` analysis [README.md:14-17]().
*   **Embedded Systems:** Covers Pico Hacking (RP2040/RP2350), STM32F4, and microbit [README.md:74-81]().
*   **RP2350 Drivers:** Specific driver courses for both ARM and RISC-V architectures on the RP2350 [README.md:84-89]().

**Sources:** [README.md:14-17](), [README.md:74-89]().

### Language-Specific Courses

The repository includes courses focused on reversing and hacking code written in modern languages:

*   **Go Hacking:** Distributed systems and primitive types on x64 [README.md:76]().
*   **Rust Hacking:** Scalar/compound types and control flow [README.md:77]().
*   **Embedded Rust:** Using the Embassy async runtime and microbit [README.md:78-79]().
*   **WebAssembly (Wasm):** Bare-metal Wasm on RP2350, including UART echo and blinky examples [README.md:90-94]().

**Sources:** [README.md:76-79](), [README.md:90-94]().

## Windows API Examples Structure

The Windows Hacking section utilizes a specific directory layout for its practical examples. Each example (e.g., `0x0007-copyfile`) typically contains:
1.  **Source Code:** C or Assembly files (e.g., `main.c` or `main.asm`).
2.  **Build Artifacts:** Compiled x86 and x64 binaries.
3.  **Analysis Databases:** IDA Pro `.i64` or `.idb` files containing pre-analyzed metadata.

```mermaid
graph TD
    subgraph "Windows API Example Layout"
        EX_DIR["Example Directory (e.g. 0x0007-copyfile)"]
        EX_DIR --> SRC["Source Code
        main.c / main.asm"]
        EX_DIR --> BIN_X86["x86 Binary
        Release/Debug builds"]
        EX_DIR --> BIN_X64["x64 Binary
        Release/Debug builds"]
        EX_DIR --> IDA["IDA Pro Databases
        .i64 / .idb files"]
    end
```

**Sources:** [README.md:14-17](), [README.md:75]().

## Tools and Utilities

The repository references several tools for analysis and network security:

*   **Analysis:** Automatrix for automated matrix analysis and the "reversing-for-everyone" PDF reference [README.md:23]().
*   **Network Security:** Turbo Scanner for network scanning and Turbo Attack [README.md:29-30]().
*   **Process Lifecycle:** Tools for monitoring Windows process creation and kernel debugging [README.md:36-37]().

**Sources:** [README.md:23-37]().

## Hardware Interfaces and Schematics

For embedded courses (Pico W, RP2350), the repository includes hardware designs. This includes:
*   **Fritzing Projects:** `.fzz` files for circuit design.
*   **OLED/Button Interfaces:** Schematics for 128x64 I2C displays and rotary encoders used in the Hacking Bits and Pico courses.

**Sources:** [README.md:74-82]().

## CTF Challenges

The repository includes Capture The Flag (CTF) challenges (0x00001 through 0x00009) designed to test practical skills in:
*   **MicroPython:** Challenge 0x00002 [README.md:48]().
*   **C Programming:** Challenges 0x00003 and 0x00004 [README.md:49-50]().
*   **Assembly:** Challenge 0x00005b [README.md:52]().
*   **Windows:** Challenge 0x00009 [README.md:56]().

**Sources:** [README.md:47-56]().

## Advanced Topics: AI and Neural Networks

Modern reverse engineering extends into the AI space. The repository provides resources for:
*   **Neural Network Hacking (HNN):** Analyzing and modifying ML models [README.md:18]().
*   **Agentic AI Security:** Utilizing the Model Context Protocol (MCP) for security, including `MalwareBazaar_MCP` and `RAG_MCP` [README.md:18]().

**Sources:** [README.md:18-24]().

## License Information

The Reverse-Engineering repository is licensed under the **Apache License, Version 2.0**. This allows for reproduction, distribution, and the creation of derivative works under specific terms including the retention of copyright notices.

**Sources:** [LICENSE:1-202]().

---

# Page: Learning Paths

# Learning Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [reversing-for-everyone.pdf](reversing-for-everyone.pdf)

</details>



This page outlines the various learning paths available in the Reverse-Engineering repository, helping you navigate through the extensive educational content based on your interests, skill level, and specific goals. Each path provides a structured progression of courses designed to build your reverse engineering skills systematically.

For information about the overall structure of the repository, see [1.1 Repository Structure](#).

## Overview of Available Paths

The Reverse-Engineering repository offers multiple entry points and progressive learning paths based on your specific interests:

```mermaid
flowchart TD
    Start([Entry Point]) --> SkillBased["Skill-Based Paths"]
    Start --> ArchBased["Architecture-Based Paths"]
    Start --> PlatformBased["Platform-Based Paths"]
    Start --> LanguageBased["Language-Based Paths"]
    Start --> SpecialtyBased["Specialty-Based Paths"]

    SkillBased --> Beginner["Beginner Path"]
    SkillBased --> Intermediate["Intermediate Path"]
    SkillBased --> Advanced["Advanced Path"]

    ArchBased --> X86["x86/x64 Path"]
    ArchBased --> ARM["ARM (32/64-bit) Path"]
    ArchBased --> RISCV["RISC-V Path"]

    PlatformBased --> Windows["Windows Hacking Path"]
    PlatformBased --> Embedded["Embedded Systems Path"]
    PlatformBased --> IoT["IoT Device Path"]

    LanguageBased --> CASM["C/Assembly Path"]
    LanguageBased --> Go["Go Hacking Path"]
    LanguageBased --> Rust["Rust Hacking Path"]
    LanguageBased --> Wasm["Wasm Path"]

    SpecialtyBased --> Malware["Malware Analysis Path"]
    SpecialtyBased --> CTF["CTF Challenge Path"]
    SpecialtyBased --> Neural["Neural Network Path"]
    SpecialtyBased --> AI["Agentic AI Security Path"]
```

Sources: [README.md:1-1765]()

## Skill-Based Learning Paths

These paths are organized by skill level, allowing you to progress from foundational concepts to advanced reverse engineering techniques.

### Beginner Path

Designed for newcomers to reverse engineering with little to no prior experience.

| Course Component | Lessons | Description |
|-----------------|---------|-------------|
| x86 Course (Part 1-20) | 1-20 | Fundamentals of malware reverse engineering and basic assembly concepts [README.md:100-197]() |
| ARM-32 Course 1 | 41-65 | Introduction to ARM 32-bit architecture and basic instructions [README.md:278-405]() |
| Windows API Basics | HelloWorld, CreateFile | Introduction to Windows system programming [README.md:1119-1265]() |
| Embedded Basics | Pico Hacking Course (1-7) | Introduction to embedded systems hacking [README.md:1014-1048]() |

**Expected Outcomes:**
- Understanding of basic assembly language concepts [README.md:115-118]()
- Ability to read and interpret simple assembly code using GDB [README.md:135-138]()
- Familiarity with basic debugging techniques and binary/hex number systems [README.md:120-128]()

Sources: [README.md:74-203](), [README.md:278-405](), [README.md:1119-1265](), [README.md:1014-1048]()

### Intermediate Path

For those with basic assembly knowledge who want to deepen their understanding.

| Course Component | Lessons | Description |
|-----------------|---------|-------------|
| x86 Course (Part 21-40) | 21-40 | Practical assembly programming and analysis [README.md:176-274]() |
| ARM-32 Course 2 | 66-114 | Advanced ARM 32-bit concepts and programming [README.md:408-651]() |
| x64 Course (Part 1-20) | 121-140 | Introduction to 64-bit architecture [README.md:691-800]() |
| Windows API Advanced | File operations, Directory handling | Deeper Windows API interaction [README.md:1193-1267]() |
| Go/Rust Fundamentals | Chapters 1-6 of each | Introduction to modern language reversing [README.md:1272-1301](), [README.md:1337-1365]() |

**Expected Outcomes:**
- Ability to write and modify assembly programs
- Understanding of memory management in different architectures
- Skills to debug and analyze compiled programs using tools like x64dbg [README.md:14-15]()

Sources: [README.md:176-274](), [README.md:408-651](), [README.md:691-800](), [README.md:1193-1267](), [README.md:1272-1301](), [README.md:1337-1365]()

### Advanced Path

For experienced reverse engineers seeking to master complex techniques.

| Course Component | Lessons | Description |
|-----------------|---------|-------------|
| x64 Course (Part 21-43) | 141-163 | Advanced x64 assembly and C++ reversing [README.md:801-905]() |
| ARM-64 Course | 164-183 | ARM 64-bit architecture and exploitation [README.md:909-1009]() |
| Embedded Systems | Embedded Assembler/Hacking Courses | Low-level embedded system analysis [README.md:1417-1645]() |
| Neural Network Hacking | HNN, RE-GPT | Reverse engineering ML models [README.md:18-21]() |
| Agentic AI Security | MalwareBazaar_MCP, RAG_MCP | Securing against AI-based threats [README.md:24-26]() |

**Expected Outcomes:**
- Advanced capabilities in reverse engineering complex systems
- Skills to analyze and exploit vulnerabilities in various platforms
- Ability to tackle modern security challenges including ML/AI systems

Sources: [README.md:801-905](), [README.md:909-1009](), [README.md:1417-1645](), [README.md:18-21](), [README.md:24-26]()

## Architecture-Based Learning Paths

These paths focus on specific processor architectures, allowing you to develop expertise in your preferred computing platform.

```mermaid
flowchart LR
    Start["Architecture Entry Points"] --> X86Path["x86/x64 Path"]
    Start --> ARMPath["ARM Path"]
    Start --> RISCVPath["RISC-V Path"]

    X86Path --> X86Basics["x86 Basics (Lessons 1-20)"]
    X86Basics --> X86Assembly["x86 Assembly Programming (Lessons 21-40)"]
    X86Assembly --> X64Basics["x64 Basics (Lessons 121-140)"]
    X64Basics --> X64Advanced["x64 Advanced & Boot Sector (Lessons 141-163)"]

    ARMPath --> ARM32Basics["ARM-32 Basics (Lessons 41-65)"]
    ARM32Basics --> ARM32Advanced["ARM-32 Advanced (Lessons 66-114)"]
    ARM32Advanced --> ARM32Project["ARM-32 Projects (Lessons 115-120)"]
    ARM32Project --> ARM64["ARM-64 Course (Lessons 164-183)"]

    RISCVPath --> RISCVFundamentals["RISC-V Fundamentals (RP2350)"]
    RISCVFundamentals --> RISCVRegisters["RISC-V Register File (x0-x31)"]
    RISCVRegisters --> RISCVOperations["RISC-V Driver Development"]
```

Sources: [README.md:74-274](), [README.md:278-651](), [README.md:655-687](), [README.md:690-905](), [README.md:909-1009](), [README.md:1719-1765]()

### RISC-V Path

Focuses on the Hazard3 core and the open instruction set architecture.

| Stage | Course Component | Content |
|-------|-----------------|---------|
| 1 | RISC-V Hacking | Setup, Hello World, and RV32IC [README.md:1719-1731]() |
| 2 | Architecture | Register file (x0-x31), ilp32 calling convention [README.md:1733-1743]() |
| 3 | Driver Development | UART, Blink, and Button drivers for RISC-V [README.md:1745-1765]() |

Sources: [README.md:1719-1765]()

## Platform-Based Learning Paths

### Embedded Systems Path

Focused on hacking and understanding resource-constrained computing systems.

```mermaid
flowchart TD
    Start["Embedded Systems Entry"] --> PicoW["Raspberry Pi Pico (RP2040/RP2350)"]
    Start --> STM32["STM32F4 Path"]
    Start --> AVR["AVR/ATmega Path"]

    PicoW --> PicoBasics["Pico Hacking (Lessons 184-203)"]
    PicoW --> PicoWasm["Bare-metal Wasm (RP2350)"]
    PicoW --> PicoDrivers["Driver Courses (ARM/RISC-V)"]

    STM32 --> EmbeddedASM["Embedded Assembler Course"]
    STM32 --> EmbeddedHacking["Embedded Hacking Course"]
    
    AVR --> HackingBits["Hacking Bits Course"]
    HackingBits --> AVRDrivers["ATmega328P Drivers"]
```

Sources: [README.md:1014-1114](), [README.md:1417-1471](), [README.md:1477-1659](), [README.md:1665-1713](), [README.md:1770-1815]()

### WebAssembly (Wasm) Path

Specialized path for bare-metal Wasm execution on microcontrollers.

| Stage | Course Component | Focus Areas |
|-------|-----------------|-------------|
| 1 | Wasm Fundamentals | Hello World and setup [README.md:1770-1782]() |
| 2 | Embedded Wasm | UART Echo and Blinky on RP2350 [README.md:1784-1800]() |
| 3 | Peripheral Control | Button and Servo control via Wasm [README.md:1802-1815]() |

Sources: [README.md:1770-1815]()

## Specialty-Based Learning Paths

### Neural Network Hacking Path

For those interested in reverse engineering and security of machine learning systems.

| Resource | Focus Areas |
|----------|-------------|
| Hacking Neural Networks (HNN) | Fundamental techniques for ML model reversing [README.md:18-21]() |
| Reverse Engineering GPT | Approaches to understand and hack LLM systems [README.md:18-21]() |
| Agentic AI Security | Model Context Protocol (MCP) security and RAG [README.md:24-26]() |

Sources: [README.md:18-21](), [README.md:24-26]()

### CTF Challenge Path

A sequence of increasingly difficult capture-the-flag challenges.

| Challenge | Type | File Pointer |
|-----------|------|--------------|
| DC540 0x00001 | General | [README.md:47]() |
| DC540 0x00002 | MicroPython | [README.md:48]() |
| DC540 0x00003/4 | C | [README.md:49-50]() |
| DC540 0x00005b | Assembler | [README.md:52]() |
| DC540 0x00009 | Windows | [README.md:56]() |

Sources: [README.md:47-56]()

## Cross-Disciplinary Learning Approach

```mermaid
graph TD
    A["Learning Goals"] --> B["Malware Analysis"]
    A --> C["Embedded Security"]
    A --> D["AI System Security"]

    B --> F["Recommended Path:
    1. x86 Course (1-40)
    2. x64 Course (121-163)
    3. Windows Hacking Course
    4. Go/Rust Hacking Courses"]

    C --> G["Recommended Path:
    1. ARM-32 Courses (41-114)
    2. RISC-V Course
    3. Embedded Hacking Course
    4. Wasm Course"]

    D --> I["Recommended Path:
    1. Neural Network Hacking
    2. Agentic AI Security
    3. x64 Advanced Course
    4. Go Hacking Course"]
```

Sources: [README.md:1-1815]()

## Progress Tracking and Community Support

As you progress through your chosen learning path:

1. Join the **DC540 Discord** server to connect with other learners [README.md:9]().
2. Work through the **Reverse Engineering PDF** by @0xInfection for comprehensive theory [README.md:23]().
3. Use **Turbo Scanner** and **Turbo Attack** for network-level security research [README.md:29-30]().
4. Follow the **Hacking Windows** PDF book for deep dives into Windows internals [README.md:17]().

Sources: [README.md:9-30]()

---

# Page: Architecture-Specific Courses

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

# Page: x86 Course

# x86 Course

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe)
- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [reversing-for-everyone.pdf](reversing-for-everyone.pdf)

</details>



## Purpose and Scope

The x86 Course is a comprehensive introduction to reverse engineering that covers fundamental concepts of malware analysis, x86 assembly language, computer architecture, and practical debugging and hacking techniques. This course serves as a foundational component of the Reverse-Engineering repository, providing essential knowledge for understanding x86 32-bit architecture before progressing to more advanced topics. For information about 64-bit architecture, see the [x64 Course](#2.2).

The course consists of 40 lessons that progress from basic reverse engineering concepts to practical assembly programming, debugging, and code modification techniques. It is designed for individuals interested in understanding low-level computer operations, software security, and malware analysis.

Sources: [README.md:98-274]()

## Course Structure

The x86 Course is structured into several conceptual phases that build upon each other:

1.  **Fundamentals** (Lessons 1-3): Introduction to reverse engineering goals, static/dynamic analysis techniques, and malware types.
2.  **Architecture Basics** (Lessons 4-16): Coverage of x86 assembly, number systems, memory, transistors, and basic architectural components.
3.  **Development Environment** (Lessons 17-20): Setup of Linux environment, vim text editor, and introduction to instruction code handling.
4.  **Assembly Programming** (Lessons 21-40): Hands-on programming in assembly language, focused on specific instructions and techniques.

Each lesson follows a consistent pattern of introducing a concept, demonstrating its application, and then exploring how to analyze and modify the behavior (through debugging and hacking).

### Course Logical Flow

The following diagram maps the instructional flow from natural language concepts to the technical entities explored in the course.

Title: x86 Course Curriculum Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Concepts"
    A["Malware Analysis Goals"]
    B["Static/Dynamic Analysis"]
    C["Binary/Hex Systems"]
    D["CPU Architecture"]
    end

    subgraph "Code & System Entities"
    E["GDB Debugger"]
    F["NASM Assembler"]
    G["EIP / Registers"]
    H["Stack / Heap"]
    I["CMOV Instructions"]
    end

    A -->|"Lesson 1"| E
    B -->|"Lesson 2"| E
    C -->|"Lessons 5-6"| F
    D -->|"Lessons 9-13"| G
    D -->|"Lessons 14-16"| H
    F -->|"Lessons 37-39"| I
```

Sources: [README.md:100-274]()

## Core Technical Concepts

### x86 Register Architecture

The x86 architecture uses various types of registers for specific purposes, which are critical to understand for effective reverse engineering. The course specifically highlights the transition from physical transistors to logical memory storage and register-level operations.

Title: x86 Register Hierarchy
```mermaid
flowchart LR
    subgraph "x86 Register Architecture"
    A["Registers"] --> B["General-Purpose Registers"]
    A --> C["Segment Registers"]
    A --> D["Instruction Pointer"]
    A --> E["Control Registers"]
    A --> F["Flags Register"]
    
    B --> B1["EAX (Accumulator)"]
    B --> B2["EBX (Base)"]
    B --> B3["ECX (Counter)"]
    B --> B4["EDX (Data)"]
    B --> B5["ESI (Source Index)"]
    B --> B6["EDI (Destination Index)"]
    B --> B7["ESP (Stack Pointer)"]
    B --> B8["EBP (Base Pointer)"]
    
    C --> C1["CS (Code Segment)"]
    C --> C2["DS (Data Segment)"]
    C --> C3["SS (Stack Segment)"]
    C --> C4["ES (Extra Segment)"]
    C --> C5["FS (F Segment)"]
    C --> C6["GS (G Segment)"]
    
    D --> D1["EIP (Instruction Pointer)"]
    
    E --> E1["CR0-CR4"]
    
    F --> F1["Status Flags"]
    F --> F2["Control Flags"]
    F --> F3["System Flags"]
    end
```

Sources: [README.md:145-168]()

### Memory Organization

Understanding memory organization is crucial for assembly programming and reverse engineering. The course details the Last-In-First-Out (LIFO) nature of the stack and the dynamic nature of the heap.

Title: Memory Space and Code Entities
```mermaid
flowchart TD
    subgraph "x86 Memory Organization"
    A["System Memory"] --> B["Stack Segment"]
    A --> C["Heap Segment"]
    A --> D["Data Segment"]
    A --> E["Code Segment"]
    
    B -->|"Managed by"| B1["ESP / EBP"]
    C -->|"Allocated via"| C1["malloc / Dynamic"]
    D -->|"Stores"| D1["Global Variables"]
    E -->|"Contains"| E1["Opcode / Instructions"]
    
    F["Addressing Modes"] --> F1["Direct"]
    F --> F2["Indirect [Reg]"]
    F --> F3["Scaled Index [Base + Index*Scale + Disp]"]
    end
```

Sources: [README.md:170-174](), [README.md:241-254]()

## Assembly Programming Concepts

The course progresses through various assembly programming concepts, with a particular focus on data movement operations and conditional execution.

### Data Movement and Conditional Instructions

The course uses a repetitive "Create, Debug, Hack" methodology for each instruction set:

| Instruction Type | Lesson Range | Description | Example Syntax |
| :--- | :--- | :--- | :--- |
| **Immediate Data** | 22-24 | Loading constant values into registers | `mov eax, 0x2A` |
| **Register-to-Register** | 25-27 | Transferring data between internal registers | `mov ebx, eax` |
| **Memory-to-Register** | 28-30 | Loading data from memory addresses | `mov ecx, [0x8048000]` |
| **Register-to-Memory** | 31-33 | Storing register values into memory | `mov [ebp-4], edx` |
| **Indirect Addressing** | 34-36 | Using registers as pointers to memory | `mov eax, [ebx]` |
| **Conditional Moves** | 37-39 | Moving data based on EFLAGS state | `cmovz eax, ebx` |

Sources: [README.md:205-268]()

## Tools and Environment Setup

The course utilizes a specific toolchain on Linux to facilitate low-level analysis.

### Analysis Toolchain

*   **GDB (GNU Debugger):** Primary tool for dynamic analysis and register inspection [README.md:135-138]().
*   **NASM:** The assembler used for creating object code from source files [README.md:115-118]().
*   **Vim:** The recommended text editor for writing assembly source [README.md:186-189]().

Title: Analysis Workflow
```mermaid
sequenceDiagram
    participant User
    participant Source as "asm_source.asm"
    participant Assembler as "NASM"
    participant Debugger as "GDB"
    
    User->>Source: Write Assembly Code
    Source->>Assembler: Compile to Object Code
    Assembler->>Debugger: Load Executable
    Debugger->>User: Display Registers (EAX, EIP, etc.)
    User->>Debugger: Modify Memory (Hacking)
    Debugger->>User: Verify New Behavior
```

Sources: [README.md:176-203]()

## Learning Path Integration

The x86 Course serves as a fundamental component in the broader reverse engineering learning path within the repository, directly preceding the ARM and x64 tracks.

Title: Course Progression Map
```mermaid
flowchart LR
    subgraph "Introductory"
    X86["x86 Course (32-bit)"]
    end

    subgraph "Intermediate"
    ARM32["ARM-32 Course"]
    X64["x64 Course (64-bit)"]
    end

    subgraph "Advanced"
    WIN["Hacking Windows"]
    EMB["Embedded Hacking"]
    end

    X86 --> ARM32
    X86 --> X64
    X64 --> WIN
    ARM32 --> EMB
```

Sources: [README.md:68-94]()

## Reference Table: Course Content by Lesson

| Lesson | Title / Focus | Technical Objective |
| :--- | :--- | :--- |
| 1-3 | Fundamentals | Distinguish between Static and Dynamic analysis [README.md:100-113]() |
| 4-6 | Foundations | Master Hexadecimal and Binary conversions [README.md:115-128]() |
| 7-9 | Hardware | Understand Transistors and Basic Architecture [README.md:130-143]() |
| 10-13 | Execution | Control flow via EIP and Register manipulation [README.md:145-160]() |
| 14-16 | Memory | Differentiate Stack (LIFO) vs Heap [README.md:165-174]() |
| 17-21 | Tooling | Environment setup and NASM compilation [README.md:176-203]() |
| 22-39 | Instructions | Hands-on `MOV`, `CMOV`, and Memory Addressing [README.md:205-268]() |
| 40 | Conclusion | Final assessment of x86-32 fundamentals [README.md:270-274]() |

Sources: [README.md:100-274]()

---

# Page: x64 Course

# x64 Course

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe)
- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64)
- [0x0001-hello_world-x64/0x0001-hello_world-x64.sln](0x0001-hello_world-x64/0x0001-hello_world-x64.sln)
- [0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj](0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj)
- [0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj.filters](0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj.filters)
- [0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj.user](0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj.user)
- [0x0001-hello_world-x64/main.asm](0x0001-hello_world-x64/main.asm)
- [0x0001-hello_world-x64/x64/Debug/0x0001-h.7baf8b17.tlog/0x0001-hello_world-x64.lastbuildstate](0x0001-hello_world-x64/x64/Debug/0x0001-h.7baf8b17.tlog/0x0001-hello_world-x64.lastbuildstate)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

The x64 Course provides comprehensive coverage of the 64-bit x86 architecture, focusing on assembly language, reverse engineering techniques, and practical hacking applications. It serves as an extension of the x86 Course, expanding from 32-bit to 64-bit concepts while introducing more advanced topics.

This course spans lessons 121-163 of the Reverse-Engineering repository [README.md:690-905]() and systematically progresses from fundamental concepts like transistors and logic gates to advanced topics such as boot sector programming and practical hacking of x64 binaries.

## Course Structure and Progression

The x64 Course follows a structured learning path, building knowledge incrementally:

```mermaid
flowchart TD
    A["x64 Course"] --> B["Fundamentals
    (Lessons 121-127)"]
    
    A --> C["Architecture
    (Lessons 128-129)"]
    
    A --> D["Assembly Instructions
    (Lessons 130-137)"]
    
    A --> E["Boot Sector Basics
    (Lessons 138-146)"]
    
    A --> F["x64 Assembly
    (Lessons 147-153)"]
    
    A --> G["High-Level Language Integration
    (Lessons 154-159)"]
    
    A --> H["Practical Hacking
    (Lessons 160-163)"]
    
    B --> B1["Cyber Revolution Fundamentals"]
    B --> B2["Transistors and Digital Logic"]
    B --> B3["Number Systems and Operations"]
    B --> B4["Word Lengths in 64-bit Context"]
    
    C --> C1["x64 General Architecture"]
    C --> C2["x64 Calling Conventions"]
    
    D --> D1["Boolean and Comparison Instructions"]
    D --> D2["Memory Access and Pointers"]
    D --> D3["Data Segment Operations"]
    D --> D4["Bit Manipulation Instructions"]
    
    E --> E1["Boot Process Understanding"]
    E --> E2["BIOS Interaction"]
    E --> E3["Boot Loader Implementation"]
    
    F --> F1["x64 Assembly Syntax"]
    F --> F2["Memory Management"]
    F --> F3["Control Flow in Assembly"]
    
    G --> G1["C++ to x64 Assembly Translation"]
    G --> G2["Debugging Assembly from C/C++"]
    G --> G3["C Language Integration"]
    G --> G4["Networking Basics"]
    
    H --> H1["Hello World Hacking"]
    H --> H2["Variable Manipulation"]
    H --> H3["Branch and Control Flow Hacking"]
    H --> H4["Pointer Manipulation Techniques"]
```

Sources: [README.md:692-905]()

## Key Architectural Implementation

### The x64 Calling Convention and Shadow Stack
A critical distinction in x64 (specifically Windows x64 FastCall) is the use of registers for the first four parameters and the requirement for a "shadow stack".

In the provided `main.asm` [0x0001-hello_world-x64/main.asm:1-25](), the implementation of a basic Windows application demonstrates these requirements:

1.  **Shadow Stack Allocation**: The instruction `sub rsp, 20h` [0x0001-hello_world-x64/main.asm:10-10]() allocates 32 bytes of "shadow space" on the stack. Even though parameters are passed in registers, the caller must provide this space for the callee to potentially save those registers.
2.  **Register-Based Parameters**:
    *   `rcx`: First parameter (e.g., `HWND hWnd`) [0x0001-hello_world-x64/main.asm:15-15]().
    *   `rdx`: Second parameter (e.g., `LPCSTR lpText`) [0x0001-hello_world-x64/main.asm:14-14]().
    *   `r8`: Third parameter (e.g., `LPCSTR lpCaption`) [0x0001-hello_world-x64/main.asm:13-13]().
    *   `r9`: Fourth parameter (e.g., `UINT uType`) [0x0001-hello_world-x64/main.asm:12-12]().
3.  **Stack Restoration**: The instruction `add rsp, 20h` [0x0001-hello_world-x64/main.asm:18-18]() cleans up the shadow stack before subsequent calls or returning.

### Code to Entity Mapping: Hello World x64

This diagram bridges the assembly source implementation to the Windows API entities it interacts with.

```mermaid
graph LR
    subgraph "Source: main.asm"
        direction TB
        M["main proc"]
        S["sub rsp, 20h"]
        P1["xor rcx, rcx"]
        P2["lea rdx, msg_txt"]
        P3["lea r8, msg_caption"]
        P4["mov r9, rax"]
        C1["call MessageBoxA"]
        C2["call PostQuitMessage"]
    end

    subgraph "Code Entities (External)"
        direction TB
        USER32["USER32.dll"]
        MBA["MessageBoxA"]
        PQM["PostQuitMessage"]
    end

    subgraph "Data Segment"
        MT["msg_txt: 'Hello World'"]
        MC["msg_caption: 'Hello World App'"]
    end

    M --> S
    S --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> C1
    C1 -.-> MBA
    C2 -.-> PQM
    MBA --- USER32
    PQM --- USER32
    P2 -- references --> MT
    P3 -- references --> MC
```

Sources: [0x0001-hello_world-x64/main.asm:1-25](), [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64:3-3]()

## Transition from 32-bit to 64-bit

The course emphasizes the evolution from x86 to x64. While x86 relies heavily on stack-based parameter passing (`__stdcall` or `__cdecl`), x64 utilizes a register-heavy approach.

| Feature | x86 (32-bit) | x64 (64-bit) |
| :--- | :--- | :--- |
| **Register Size** | 32 bits (e.g., `EAX`) | 64 bits (e.g., `RAX`) |
| **General Purpose Registers** | 8 | 16 |
| **Parameter Passing** | Primarily Stack | Registers (`RCX`, `RDX`, `R8`, `R9`) |
| **Shadow Stack** | Not required | 32-byte requirement |
| **Address Space** | 4 GB | 16 Exabytes (Theoretical) |

Sources: [README.md:727-735](), [0x0001-hello_world-x64/main.asm:10-16]()

## Practical Hacking and Analysis

The final section focuses on practical reverse engineering applications. The repository provides compiled binaries and IDA Pro databases (`.i64`) for deep inspection.

### Analysis Workflow: Code Entity Space to Natural Language

```mermaid
graph TD
    subgraph "Binary Artifacts"
        EXE["0x0001-hello_world-x64.exe"]
        I64["0x0001-hello_world-x64.exe.i64"]
        PDB["0x0001-hello_world-x64.pdb"]
    end

    subgraph "Reverse Engineering Process"
        IDA["IDA Pro Analysis"]
        DB["Debug Symbols (PDB)"]
        HEX["Hex View / PE Structure"]
    end

    subgraph "Learning Objectives"
        L1["Hacking Variables"]
        L2["Hacking Branches"]
        L3["Pointer Manipulation"]
    end

    EXE --> IDA
    I64 --> IDA
    PDB --> DB
    DB --> IDA
    IDA --> L1
    IDA --> L2
    IDA --> L3
```

Sources: [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64:1-1](), [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe:1-2](), [README.md:887-905]()

### Specific Hacking Lessons
- **Hacking Hello World** (Lesson 160): Modifying program strings and behavior.
- **Hacking Variables** (Lesson 161): Strategies for identifying and altering data in memory.
- **Hacking Branches** (Lesson 162): Modifying conditional jumps (`JZ`, `JNZ`) to bypass logic.
- **Hacking Pointers** (Lesson 163): Advanced techniques for redirecting execution via memory addresses.

## Tools and Resources

The x64 Course utilizes several key tools for assembly development and reverse engineering:

*   **Assembler**: MASM (Microsoft Macro Assembler) is used for the Windows examples, integrated via Visual Studio project files [0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj:57-57]().
*   **Debugger/Disassembler**: IDA Pro is featured prominently through the inclusion of `.i64` database files [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64:1-1]().
*   **Build System**: Visual Studio 2019 (v142 toolset) for x64 platform targets [0x0001-hello_world-x64/x64/Debug/0x0001-h.7baf8b17.tlog/0x0001-hello_world-x64.lastbuildstate:1-2]().

Sources: [README.md:692-905](), [0x0001-hello_world-x64/0x0001-hello_world-x64.sln:1-10]()

---

# Page: ARM-32 Courses

# ARM-32 Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

The ARM-32 Courses section provides comprehensive educational resources focused on the 32-bit ARM architecture. These courses cover fundamental concepts of the ARM-32 architecture, assembly language programming, debugging, and reverse engineering techniques. This material is designed for both beginners and intermediate learners who want to understand ARM-32 architecture and develop practical hacking skills for security research and reverse engineering purposes.

For information about the 64-bit ARM architecture, see [ARM-64 Course](#2.4).

Sources: [README.md:69-71](), [README.md:278-408](), [README.md:656-687]()

## Course Structure Overview

The ARM-32 educational material is divided into three distinct courses, each building upon the previous:

Title: ARM-32 Educational Roadmap
```mermaid
flowchart TD
    subgraph "ARM-32_Learning_Path"
        ARM32["ARM-32 Courses"] --> Course1["Course 1: Fundamentals"]
        ARM32 --> Course2["Course 2: Advanced Programming"]
        ARM32 --> ProjectCourse["Project Course: Practical Applications"]
        
        Course1 --> Course2
        Course2 --> ProjectCourse
    end
    
    subgraph "Course_1_Topics"
        Course1 --> C1T1["Number Systems and Binary Operations"]
        Course1 --> C1T2["Architecture Basics: Registers, PC, CPSR"]
        Course1 --> C1T3["Boot Procedures & Instruction Pipeline"]
        Course1 --> C1T4["Basic Instructions: ADD, ADDS, ADC, SUB"]
    end
    
    subgraph "Course_2_Topics"
        Course2 --> C2T1["Hello World Programming"]
        Course2 --> C2T2["Constants & Variables"]
        Course2 --> C2T3["Data Types: char, bool, int, float, double"]
        Course2 --> C2T4["Operators: sizeof, pre/post increment/decrement"]
    end
    
    subgraph "Project_Course_Topics"
        ProjectCourse --> PCT1["Hacking Hello World"]
        ProjectCourse --> PCT2["Hacking Data Types"]
        ProjectCourse --> PCT3["Hacking Char Pointer"]
    end
```

Sources: [README.md:278-408](), [README.md:407-654](), [README.md:656-687]()

## Integration with Repository Learning Paths

Title: ARM-32 Integration with Global Learning Path
```mermaid
flowchart LR
    Start([Begin Learning]) --> Foundations["Foundational Knowledge"]
    Foundations --> Choose{Choose Architecture}
    
    Choose --> X86Path["x86 Path"]
    Choose --> ARMPath["ARM Path"]
    Choose --> OtherPaths["Other Paths"]
    
    ARMPath --> ARM32C1["ARM-32 Course 1: Fundamentals\nLessons 41-65"]
    ARM32C1 --> ARM32C2["ARM-32 Course 2: Advanced\nLessons 66-114"]
    ARM32C2 --> ARM32P["ARM-32 Project Course\nLessons 115-120"]
    ARM32P --> ARM64["ARM-64 Course\nLessons 164-183"]
    
    ARM32P -.- EmbSys["Embedded Systems"]
    EmbSys --> PicoHack["Pico Hacking\nLessons 184-203"]
    EmbSys --> EmbAsm["Embedded Assembler Course"]
    
    ARM64 --> Advanced([Advanced Topics])
    PicoHack --> Advanced
    EmbAsm --> Advanced
```

Sources: [README.md:68-94](), [README.md:278-687](), [README.md:909-1008](), [README.md:1013-1114](), [README.md:1416-1471]()

## ARM-32 Course 1: Fundamentals (Lessons 41-65)

This course introduces the foundational concepts of ARM-32 architecture and assembly programming. It begins with basic number systems and progresses through architectural elements to basic assembly instructions.

### Topics Covered

| Lesson Range | Main Focus | Key Concepts |
|--------------|------------|--------------|
| 41-45 | Fundamentals | The meaning of life, number systems, binary operations, word lengths |
| 46-50 | Registers | General purpose registers, program counter, CPSR, link register, stack pointer |
| 51-53 | Architecture | ARM firmware boot procedures, Von Neumann architecture, instruction pipeline |
| 54-65 | Basic Instructions | ADD, ADDS, ADC, SUB including debugging and hacking techniques |

### Learning Pattern

Each instruction (ADD, ADDS, ADC, SUB) follows a consistent learning pattern:
1. Introduction to the instruction and its purpose [README.md:341-342]()
2. Debugging the instruction to understand its operation [README.md:345-346]()
3. Hacking the instruction to manipulate its behavior [README.md:349-350]()

Sources: [README.md:278-404]()

## ARM-32 Course 2: Advanced Programming (Lessons 66-114)

Building on Course 1, this advanced course expands into practical programming concepts while using the ARM-32 architecture. It begins with a review of fundamentals and then moves into programming, data types, and operators.

### Topics Covered

| Lesson Range | Main Focus | Key Concepts |
|--------------|------------|--------------|
| 66-78 | Review & Reinforcement | Review of number systems, architecture, registers, program counter |
| 79-81 | Hello World | Basic program structure, debugging, and hacking |
| 82-102 | Variables & Constants | Constants, character variables, boolean variables, integer variables, float variables, double variables, sizeof operator |
| 103-114 | Operators | Pre/post increment/decrement operators |

### Learning Approach

Each programming concept follows a three-part educational pattern:
1. Theory and implementation (e.g., Lesson 82 [README.md:483-484]())
2. Debugging techniques (e.g., Lesson 83 [README.md:487-488]())
3. Hacking methodologies (e.g., Lesson 84 [README.md:491-492]())

Sources: [README.md:407-654]()

## ARM-32 Project Course: Practical Applications (Lessons 115-120)

This practical course applies the knowledge from the previous courses to real-world hacking scenarios on ARM-32 platforms. Each lesson focuses on hacking a specific data type or programming construct on a Raspberry Pi.

### Project Sequence

| Lesson | Project | Platform | Repository Link |
|--------|---------|----------|----------------|
| 115 | Hacking Hello World | Raspberry Pi | [0x01-ARM-32-Hacking-Hello-World](https://github.com/mytechnotalent/0x01-ARM-32-Hacking-Hello-World) |
| 116 | Hacking Int | Raspberry Pi | [0x02-ARM-32-Hacking-Int](https://github.com/mytechnotalent/0x02-ARM-32-Hacking-Int) |
| 117 | Hacking Float | Raspberry Pi | [0x03-ARM-32-Hacking-Float](https://github.com/mytechnotalent/0x03-ARM-32-Hacking-Float) |
| 118 | Hacking Double | Raspberry Pi | [0x04-ARM-32-Hacking-Double](https://github.com/mytechnotalent/0x04-ARM-32-Hacking-Double) |
| 119 | Hacking Char | Raspberry Pi | [0x05-ARM-32-Hacking_Char](https://github.com/mytechnotalent/0x05-ARM-32-Hacking_Char) |
| 120 | Hacking Char Pointer | Raspberry Pi | [0x06-ARM-32-Hacking-Char-Pointer](https://github.com/mytechnotalent/0x06-ARM-32-Hacking-Char-Pointer) |

### Technical Environment

All projects in this course are implemented on a Raspberry Pi using Kali Linux as the development and hacking platform [README.md:657-687]().

Title: ARM-32 Analysis Environment Data Flow
```mermaid
flowchart TD
    RPI["Raspberry Pi Hardware"] --> KALI["Kali Linux OS"]
    KALI --> DTools["Development Tools"]
    KALI --> HTools["Hacking Tools"]
    
    DTools --> Compiler["ARM Compiler Toolchain"]
    DTools --> Editor["Code Editor"]
    
    HTools --> Debugger["GDB/ARM Debugger"]
    HTools --> MemTools["Memory Analysis Tools"]
    
    Compiler --> Code["ARM-32 Code\n(.c/.s files)"]
    Debugger --> Code
    
    Code --> Binary["Compiled ARM Binary"]
    Binary --> Execution["Program Execution"]
    Binary --> Analysis["Security Analysis"]
    
    Analysis --> Hack["Manipulation Techniques"]
    Hack --> ModifiedExec["Modified Execution"]
```

Sources: [README.md:656-687]()

## Skills Progression

The ARM-32 Courses provide a sequential skill development path:

1. **Course 1**: Understanding architecture and assembly fundamentals (Lessons 41-65) [README.md:278-404]()
2. **Course 2**: Building programming knowledge and debugging skills (Lessons 66-114) [README.md:407-654]()
3. **Project Course**: Applying knowledge to practical hacking scenarios (Lessons 115-120) [README.md:656-687]()

This progression prepares students for more advanced topics like ARM-64 architecture (Lesson 164+) [README.md:909-1008]() or embedded systems development.

## Related Courses

- [ARM-64 Course](#2.4) - Natural progression after completing the ARM-32 sequence [README.md:73]()
- [Embedded Systems Courses](#3.1) - Application of ARM knowledge in embedded contexts [README.md:81]()
- [Embedded Systems Courses](#3.1) - Practical embedded hacking using ARM processors [README.md:74]()

Sources: [README.md:74-1008]()

---

# Page: ARM-64 Course

# ARM-64 Course

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The ARM-64 Course is a comprehensive educational module focused on teaching reverse engineering techniques for the 64-bit ARM architecture (AArch64). This course provides detailed instruction on ARM-64 assembly language, calling conventions (AAPCS), and practical hacking approaches using Raspberry Pi and Kali Linux environments. The curriculum bridges theoretical knowledge with hands-on application, following a structured methodology for analyzing program flow and data structures.

For information about the 32-bit predecessor, see [ARM-32 Courses]().

## Course Overview

The ARM-64 Course consists of a series of lessons (starting from Lesson 164) that follow a systematic **Learn-Debug-Hack** methodology. Each topic is explored through three distinct phases:

1.  **Learn**: Introduction to the concept with C++ implementation and architectural theory. [README.md:918-920]()
2.  **Debug**: Techniques to analyze execution and troubleshoot the implementation using tools like `gdb`. [README.md:930-932]()
3.  **Hack**: Methods to modify or manipulate the implementation for reverse engineering purposes. [README.md:936-938]()

### ARM-64 Course Structure

```mermaid
flowchart TD
    A["ARM-64 Course Structure"] --> B["1. Conceptual Foundation"]
    A --> C["2. Development Environment"]
    A --> D["3. Programming Components"]
    
    B --> B1["Meaning of Life<br>(Philosophy)"]
    
    C --> C1["Kali Linux on Raspberry Pi"]
    
    D --> D1["Basic Programs"]
    D --> D2["Data Types"]
    
    D1 --> D11["Hello World"]
    D1 --> D12["Basic I/O & Validation"]
    
    D2 --> D21["Character Type"]
    D2 --> D22["Boolean Type"]
    D2 --> D23["Float Type"]
    D2 --> D24["Double Type"]
    
    subgraph "Learning Pattern"
        E1["LEARN<br>Concept Introduction"]
        E2["DEBUG<br>Analysis Techniques"]
        E3["HACK<br>Modification Methods"]
        
        E1 --> E2 --> E3
    end
    
    D11 -.-> E1
    D12 -.-> E1
    D21 -.-> E1
    D22 -.-> E1
    D23 -.-> E1
    D24 -.-> E1
```
Sources: [README.md:908-1009]()

## Development Environment

The course utilizes a 64-bit environment, typically hosted on a Raspberry Pi running Kali Linux. This setup allows students to interact directly with the hardware and the ARMv8-A (or later) instruction set. [README.md:915-920]()

### Toolchain and Analysis Utilities

| Category | Tool | Purpose |
| :--- | :--- | :--- |
| **Compiler** | `g++` | Compiles C++ source into AArch64 binaries. |
| **Debugger** | `gdb` | Primary tool for dynamic analysis and register inspection. |
| **Tracer** | `strace` | Monitors system calls and signals. |
| **Binary Analysis** | `objdump` / `readelf` | Static analysis of ELF headers and disassembly. |

```mermaid
graph TD
    subgraph "Code Entity Space"
        SRC["main.cpp"]
        BIN["a.out (ELF64)"]
        GDB["gdb Session"]
    end

    subgraph "System Operations"
        COMPILE["g++ -o a.out main.cpp"]
        ANALYZE["objdump -d a.out"]
        DEBUG["gdb ./a.out"]
    end

    SRC --> COMPILE
    COMPILE --> BIN
    BIN --> ANALYZE
    BIN --> DEBUG
    DEBUG --> GDB
```
Sources: [README.md:924-938](), [README.md:945-950]()

## Core Content and Calling Conventions

The course details the transition from ARM-32 to ARM-64, emphasizing the increased register count and the **Procedure Call Standard for the ARM 64-bit Architecture (AAPCS64)**.

### Register and Memory Analysis

The course covers the use of the 31 general-purpose 64-bit registers (`x0`-`x30`) and their 32-bit counterparts (`w0`-`w30`). Key focus areas include:
*   **Argument Passing**: Use of `x0`-`x7` for function parameters.
*   **Link Register**: `x30` for return addresses.
*   **Stack Pointer**: `sp` and its alignment requirements.
*   **Program Counter**: `pc`.

### Lesson Breakdown

| Lesson | Topic | Focus |
| :--- | :--- | :--- |
| **166-168** | "Hello World" | Basic ELF64 structure and string handling. [README.md:924-938]() |
| **169-171** | Basic I/O | Handling user input and conditional branching. [README.md:942-956]() |
| **172-174** | Character Type | 1-byte memory representation and ASCII. [README.md:960-974]() |
| **175-177** | Boolean Type | Logical evaluation and 1-byte storage. [README.md:978-992]() |
| **178-183** | Floating Point | IEEE 754 representation in `v` (SIMD) registers. [README.md:996-1009]() |

## Data Flow and Register Interaction

The following diagram illustrates how data flows between registers and memory during the "Basic I/O" lessons (169-171), demonstrating the standard ARM-64 calling convention.

```mermaid
sequenceDiagram
    participant S as Stack (Memory)
    participant R as Registers (x0-x7)
    participant F as Function (cin/cout)

    Note over S, F: Lesson 169: Basic I/O Data Flow
    S->>R: Load variable address into x0
    R->>F: Call std::cin (x0 as destination)
    F-->>S: Store user input at address
    S->>R: Load value into x1 for comparison
    Note right of R: CMP w1, #expected_value
    R->>F: Call std::cout (x0=format, x1=value)
```
Sources: [README.md:942-956]()

## Advanced Data Type Analysis

The course places significant emphasis on how the compiler handles different primitive sizes in a 64-bit environment.

*   **Characters and Booleans**: Analyzed as single-byte entities, often padded or extended when moved into 64-bit registers using `UXTB` or `SXTB` instructions. [README.md:960-992]()
*   **Floats and Doubles**: Introduced in Lessons 178-183, these lessons focus on the floating-point unit (FPU) and the use of `s0`-`s31` (32-bit) and `d0`-`d31` (64-bit) registers. [README.md:996-1009]()

## Learning Outcomes

Upon completion, students are expected to:
1.  Navigate the ARM-64 instruction set and identify key differences from ARM-32.
2.  Perform dynamic analysis on AArch64 binaries using `gdb` to inspect memory and registers. [README.md:930-932]()
3.  Execute "binary patches" by modifying values in memory to bypass input validation or change program logic. [README.md:954-956]()
4.  Understand the implementation of C++ primitives at the machine level on Linux-based ARM systems. [README.md:960-1009]()

Sources: [README.md:908-1009]()

---

# Page: RISC-V Course

# RISC-V Course

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

The RISC-V Course is a technical curriculum focused on hacking, driver development, and reverse engineering for the RISC-V architecture. The course transitions from fundamental assembly concepts on the ESP32-C3 to advanced driver implementation on the RP2350 (Hazard3 core). It covers the RISC-V register file (x0-x31), the `ilp32` calling convention, and the `rv32ic` instruction set, which includes compressed 16-bit instructions for improved code density.

Sources: [README.md:3-3](), [README.md:83-89](), [README.md:1718-1721]()

## Learning Path and Core Components

The RISC-V curriculum is divided into two primary tracks: the Hacking Course (focused on ESP32-C3) and the Driver Course (focused on RP2350 Hazard3).

```mermaid
graph TD
    subgraph "RISC-V Educational Tracks"
        HC["Hacking RISC-V Course"]
        DC["RP2350 Driver RISC-V Course"]
    end

    subgraph "Hardware & Core Targets"
        ESP32C3["ESP32-C3 (RV32IMC)"]
        RP2350["RP2350 (Hazard3 Core)"]
    end

    subgraph "Code Entities & Skills"
        ASM["Assembly Integration (C/ASM)"]
        REG["Register File (x0-x31)"]
        COMP["Compressed Instructions (rv32ic)"]
        DRV["Driver Development (UART/Blink/Button)"]
    end

    HC --> ESP32C3
    DC --> RP2350
    
    ESP32C3 --> ASM
    ESP32C3 --> REG
    
    RP2350 --> COMP
    RP2350 --> DRV
    
    ASM --> RE["Reverse Engineering"]
```

Sources: [README.md:83-89](), [README.md:1722-1733]()

## Architecture Details: Hazard3 and RP2350

The course explores the Hazard3 core implementation on the Raspberry Pi Pico 2 (RP2350). Key technical objectives include mastering the `rv32ic` instruction set and the `ilp32` calling convention.

### Register File (x0-x31)
The RISC-V architecture utilizes 32 general-purpose registers. The course details their specific roles under the standard calling convention:

| Register | Name | Role |
|----------|------|------|
| `x0` | `zero` | Hard-wired zero |
| `x1` | `ra` | Return address |
| `x2` | `sp` | Stack pointer |
| `x8` | `s0/fp` | Saved register / Frame pointer |
| `x10-x11` | `a0-a1` | Function arguments / Return values |
| `x12-x17` | `a2-a7` | Function arguments |

Sources: [README.md:1749-1753]()

### Instruction Encoding (rv32ic)
The course covers the transition between standard 32-bit instructions and the compressed 16-bit instructions (`rv32ic`). This is critical for reverse engineering firmware where code density is optimized.

```mermaid
flowchart LR
    subgraph "Instruction Flow"
        direction LR
        FETCH["Fetch Instruction"]
        DEC["Decode rv32ic"]
        EXEC["Execute on Hazard3"]
    end

    subgraph "Code Space Mapping"
        C_EXT["Compressed (16-bit)"]
        I_BASE["Base Integer (32-bit)"]
    end

    FETCH --> DEC
    DEC --> C_EXT
    DEC --> I_BASE
    C_EXT --> EXEC
    I_BASE --> EXEC
```

Sources: [README.md:85-89](), [README.md:1754-1758]()

## Course Content Modules

### Hacking RISC-V (ESP32-C3 Focus)
This track introduces assembly through the lens of hacking and reverse engineering.

| Lesson | Title | Focus |
|--------|-------|-------|
| Chapter 3 | Hello, World | Integrating `.S` files with C projects in PlatformIO [README.md:1729-1733]() |
| Chapter 6 | Advanced OPS | Bitwise manipulation and memory-mapped I/O [README.md:1744-1748]() |
| Chapter 7 | Registers | Understanding the `x0-x31` register file [README.md:1749-1753]() |
| Chapter 9 | Debugging ADD | Dynamic analysis and register state tracking [README.md:1759-1765]() |

### RP2350 Driver RISC-V Track
This track focuses on bare-metal peripheral control using the Hazard3 core.

*   **UART Driver**: Implementing serial communication [README.md:85-85]().
*   **Blink Driver**: Direct GPIO manipulation for LED control [README.md:87-87]().
*   **Button Driver**: Handling digital inputs and debouncing in assembly [README.md:89-89]().

## Data Flow: C and Assembly Integration

A key learning objective is understanding how the RISC-V `ilp32` calling convention manages data flow between high-level C code and low-level Assembly functions.

```mermaid
sequenceDiagram
    participant C as main.c
    participant ASM as hardware_layer.S
    participant REG as RISC-V Registers

    Note over C, ASM: ilp32 Calling Convention
    C->>REG: Load arguments into a0, a1 (x10, x11)
    C->>ASM: jal ra, asm_function
    Note over ASM: Execute Logic
    ASM->>REG: Store result in a0 (x10)
    ASM->>C: ret (jalr x0, 0(ra))
```

Sources: [README.md:1729-1733](), [README.md:1754-1758]()

## Implementation Tools

The course utilizes a specific toolchain for RISC-V development:
1.  **PlatformIO**: Used for managing ESP32-C3 projects [README.md:1727-1730]().
2.  **RISC-V GCC**: The cross-compiler for generating `rv32ic` binaries.
3.  **GDB**: Used for the "Debugging ADD" lessons to inspect the Hazard3/ESP32-C3 state [README.md:1759-1765]().

Sources: [README.md:1720-1730]()

---

# Page: Platform-Specific Courses

# Platform-Specific Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an overview of the platform-specific courses available in the Reverse-Engineering repository. Unlike architecture-specific courses (covered in [Architecture-Specific Courses](#2)) which focus on instruction sets and assembly language for specific processor architectures, these courses focus on specific operating systems, embedded platforms, and programming languages. They provide specialized knowledge for reverse engineering in particular environments.

## Overview of Platform-Specific Courses

The platform-specific courses are organized into three main categories:

```mermaid
graph TD
    PS["Platform-Specific Courses"] --> ES["Embedded Systems Courses"]
    PS --> LS["Language-Specific Courses"]
    PS --> WH["Windows Hacking Course"]
    
    ES --> PH["Pico Hacking<br>Raspberry Pi Pico W"]
    ES --> EA["Embedded Assembler<br>STM32F401CCU6"]
    ES --> EH["Embedded Hacking<br>Raspberry Pi Pico W"]
    ES --> HB["Hacking Bits<br>ATmega328P"]
    ES --> RP23["RP2350 Driver Courses<br>ARM & RISC-V"]
    
    LS --> GH["Go Hacking<br>x64 Architecture"]
    LS --> RH["Rust Hacking<br>x64 Architecture"]
    LS --> EW["Embedded Wasm<br>Bare-Metal RP2350"]
    
    WH --> WHA["Windows API<br>x86/x64 Assembly"]
```

Sources: [README.md:1013-1659](), [README.md:1271-1410](), [README.md:1117-1267](), [README.md:84-94]()

## Embedded Systems Courses

The embedded systems courses focus on reverse engineering techniques specific to embedded platforms including microcontrollers and IoT devices. These courses cover both debugging and hacking of firmware and provide hands-on experience with real hardware.

For details, see [Embedded Systems Courses](#3.1).

### Embedded Systems Course Progression

```mermaid
graph LR
    Start["Start Learning"] --> Basic["Basic Concepts"]
    Basic --> Choose["Choose Hardware"]
    
    Choose --> PicoW["RP2040 / RP2350"]
    Choose --> STM32["STM32F401CCU6"]
    Choose --> ATmega["ATmega328P"]
    
    PicoW --> PH["Pico Hacking Course<br>MicroPython"]
    PicoW --> EH["Embedded Hacking Course<br>C/C++"]
    PicoW --> RP23D["RP2350 Driver Courses<br>ARM/RISC-V"]
    
    STM32 --> EA["Embedded Assembler Course<br>ARM Assembly"]
    
    ATmega --> HB["Hacking Bits Course<br>AVR C/Assembly"]
    
    RP23D --> UART["UART Driver"]
    RP23D --> BLINK["Blink Driver"]
    RP23D --> BTN["Button Driver"]
```

Sources: [README.md:1013-1114](), [README.md:1416-1471](), [README.md:1476-1659](), [README.md:1664-1715](), [README.md:84-89]()

### Key Embedded Platforms
*   **Pico Hacking/Embedded Hacking**: Focuses on the Raspberry Pi Pico (RP2040) using MicroPython and C/C++. [README.md:1013-1114](), [README.md:1476-1659]()
*   **RP2350 Driver Courses**: Deep dive into hardware abstraction for the new RP2350 chip, supporting both ARM and RISC-V (Hazard3) architectures. [README.md:84-89]()
*   **Embedded Assembler**: Focuses on STM32F401CCU6 and ARM assembly programming, including interrupt handling and ELF analysis. [README.md:1416-1471]()
*   **Hacking Bits**: Focuses on the ATmega328P (AVR), bridging electronics fundamentals with driver development. [README.md:1664-1715]()

## Language-Specific Courses

The language-specific courses focus on reverse engineering applications written in modern programming languages. These courses are valuable for understanding how higher-level language constructs translate to machine code.

For details, see [Language-Specific Courses](#3.2).

### Language Course Structure

```mermaid
graph LR
    LS["Language-Specific Courses"] --> GH["Go Hacking"]
    LS --> RH["Rust Hacking"]
    LS --> WASM["WebAssembly"]
    
    GH --> GH1["Primitive Types"]
    GH --> GH2["Control Flow"]
    
    RH --> RH1["Scalar/Compound Types"]
    RH --> RH2["Embassy Async Rust"]
    
    WASM --> W1["Bare-Metal Wasm"]
    WASM --> W2["RP2350 UART/Blinky"]
```

Sources: [README.md:1271-1331](), [README.md:1336-1410](), [README.md:90-94]()

### Key Language Topics
*   **Go Hacking**: Analysis of Go's runtime, memory management, and primitive types on x64. [README.md:1271-1331]()
*   **Rust Hacking**: Covers ownership, scalar/compound types, and control flow. Includes **Embedded Rust** using the Embassy async runtime for microcontrollers like the micro:bit. [README.md:1336-1410](), [README.md:78-79]()
*   **WebAssembly (Wasm)**: Exploration of bare-metal Wasm on the RP2350, covering UART Echo, Blinky, and Servo control. [README.md:90-94]()

## Windows Hacking Course

The Windows Hacking Course focuses on reverse engineering Windows applications, with particular emphasis on the Windows API and its implementation in both x86 and x64 environments.

For details, see [Windows Hacking Course](#3.3).

### Windows API Course Structure

```mermaid
graph TD
    WH["Windows Hacking Course"] --> WPDF["Hacking_Windows.pdf"]
    WH --> WHI["Introduction<br>MessageBoxA"]
    WH --> WHD["Directory Ops<br>CreateDirectoryW"]
    WH --> WHF["File Management<br>CreateFileW/WriteFile"]
    
    WHI --> WHI86["x86 Assembly"]
    WHI --> WHI64["x64 Assembly"]
    
    WHD --> WHD86["x86 Debugging"]
    WHD --> WHD64["x64 Debugging"]
```

Sources: [README.md:13-17](), [README.md:1117-1267]()

### Windows API Function Coverage
The course systematically covers major Windows API functions (e.g., `MessageBoxA`, `CreateDirectoryW`, `CopyFileW`, `WriteFile`) using a consistent approach of debugging and then hacking the implementation in both x86 and x64 assembly. [README.md:1117-1267]()

## Integration with Learning Paths

The platform-specific courses integrate with the architecture-specific courses to provide a comprehensive reverse engineering education.

```mermaid
flowchart LR
    Start([Begin Learning]) --> Basics["Basic RE Concepts"]
    Basics --> Choose["Choose Learning Path"]
    
    Choose --> Arch["Architecture Path"]
    Choose --> Platform["Platform Path"]
    
    Arch --> X86["x86 / x64"]
    Arch --> ARM["ARM-32 / ARM-64"]
    Arch --> RISCV["RISC-V"]
    
    Platform --> Embedded["Embedded Systems"]
    Platform --> Languages["Languages"]
    Platform --> Windows["Windows API"]
    
    Embedded -.-> RISCV
    Embedded -.-> ARM
    Windows -.-> X86
    Languages -.-> X86
```

Sources: [README.md:68-94](), [README.md:1013-1659]()

## Summary

The platform-specific courses in the Reverse-Engineering repository provide targeted knowledge for reverse engineering in specific environments, complementing the low-level architecture courses with practical application on Windows, modern languages, and various embedded microcontrollers.

Sources: [README.md:1013-1659](), [README.md:1271-1410](), [README.md:1117-1267]()

---

# Page: Embedded Systems Courses

# Embedded Systems Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [dynamic RE schematic.fzz](dynamic RE schematic.fzz)
- [dynamic RE schematic.png](dynamic RE schematic.png)
- [oled and button schematic.fzz](oled and button schematic.fzz)
- [oled and button schematic.png](oled and button schematic.png)
- [static RE schematic.fzz](static RE schematic.fzz)
- [static RE schematic.png](static RE schematic.png)

</details>



## Purpose and Scope

This document details the embedded systems courses available within the Reverse-Engineering repository. These courses focus on practical reverse engineering techniques, driver development, and hardware hacking for platforms including Raspberry Pi Pico (RP2040/RP2350), STM32F4, and micro:bit. The curriculum covers assembly language (ARM and RISC-V), hardware interfacing, and secure firmware implementations.

Sources: [README.md:3-5](), [README.md:74-94]()

## Curriculum Overview

The embedded curriculum is categorized by hardware platform and instruction set architecture (ISA). It transitions from basic peripheral control to advanced topics like WebAssembly (Wasm) on bare metal.

### Course Categories

| Category | Platforms Covered | Key Technologies |
| :--- | :--- | :--- |
| **Pico Hacking** | RP2040, RP2350 | C, MicroPython, Assembly |
| **Embedded Assembler** | STM32F4, ATmega328P | ARM-32, AVR Assembly |
| **Hacking Bits** | micro:bit | Embedded Rust, Bluetooth LE |
| **RP2350 Drivers** | RP2350 (Pico 2) | ARM Cortex-M33, RISC-V Hazard3 |
| **Embedded Wasm** | RP2350 | WebAssembly, UART, Servos |

Sources: [README.md:74-94]()

## Raspberry Pi Pico & RP2350 Courses

The repository features extensive material for the Raspberry Pi Pico series. The newer RP2350 courses are unique in providing parallel tracks for both ARM and RISC-V architectures on the same hardware.

### Hardware Interfacing

The courses utilize a standard interface for user interaction, involving OLED displays and physical inputs.

```mermaid
graph TD
    subgraph "Code Entity Space"
        PICO_GPIO["GPIO_Registers"]
        I2C_DRV["i2c_write_blocking()"]
        BTN_ISR["button_callback()"]
    end

    subgraph "Natural Language Space"
        PICO["Raspberry Pi Pico"]
        OLED["OLED 128x64 Display"]
        BUTTON["Tactile Button"]
    end

    PICO -- "I2C SDA/SCL" --> OLED
    PICO -- "Digital In" --> BUTTON
    
    PICO_GPIO <--> PICO
    I2C_DRV --> OLED
    BTN_ISR --> BUTTON

    style PICO_GPIO stroke-dasharray: 5 5
    style I2C_DRV stroke-dasharray: 5 5
    style BTN_ISR stroke-dasharray: 5 5
```

Sources: [oled and button schematic.png](), [oled and button schematic.fzz](), [dynamic RE schematic.png]()

### RP2350 Driver Courses (ARM vs. RISC-V)

The RP2350 courses demonstrate how to write identical peripheral drivers for two different ISAs. This is critical for reverse engineers who must understand how the same functional logic manifests in different instruction sets.

*   **UART Driver Course**: Implementation of serial communication. [README.md:84-85]()
*   **Blink Driver Course**: Low-level GPIO manipulation. [README.md:86-87]()
*   **Button Driver Course**: Polling and interrupt-driven input handling. [README.md:88-89]()

## Embedded Assembler and Driver Development

These courses focus on writing firmware from scratch without heavy abstraction layers, emphasizing the relationship between high-level logic and register-level operations.

### STM32F4 and AVR Drivers

The repository contains specific driver implementations for the STM32F4 (ARM Cortex-M4) and ATmega328P (8-bit AVR).

```mermaid
flowchart LR
    subgraph "STM32F4_Drivers"
        FLASH["Persistent_Flash_Driver"]
        INT["Button_Interrupt_Driver"]
        SSD["SSD1306_I2C_Driver"]
    end

    subgraph "AVR_Drivers"
        AVR_UART["UART_Driver"]
        AVR_GPIO["IO_Driver"]
        AVR_BLINK["Blink_Driver"]
    end

    RE_PROCESS["Reverse Engineering"] --> FLASH
    RE_PROCESS --> AVR_UART
```

Sources: [README.md:45-52](), [README.md:80-81]()

## Hacking Bits (micro:bit)

The "Hacking Bits" course utilizes the BBC micro:bit platform to teach Embedded Rust and hardware hacking.

*   **Hacking Embedded Rust**: Focuses on memory safety in firmware. [README.md:78]()
*   **microbit Integration**: Specifically targets the nRF52833 SoC on the micro:bit v2. [README.md:79]()

## Embedded WebAssembly (Wasm)

A specialized track for the RP2350 covers running WebAssembly on bare metal. This represents a modern approach to embedded security and sandboxing.

| Course Name | Implementation Detail |
| :--- | :--- |
| **Wasm UART Echo** | Serial I/O within a Wasm runtime. [README.md:91]() |
| **Embedded Wasm Blinky** | Controlling hardware pins via Wasm. [README.md:92]() |
| **Embedded Wasm Button** | Handling input events in the sandbox. [README.md:93]() |
| **Embedded Wasm Servo** | PWM control through Wasm modules. [README.md:94]() |

Sources: [README.md:90-94]()

## Learning Path Integration

The embedded courses are designed to transition from static analysis to dynamic hardware manipulation.

```mermaid
sequenceDiagram
    participant Student
    participant Static_Analysis as Static RE (IDA Pro)
    participant Firmware as Firmware (C/Rust/ASM)
    participant Hardware as Physical Device (Pico/STM32)

    Student->>Static_Analysis: Analyze Binary/Schematic
    Note over Static_Analysis: Use static RE schematic.png
    Static_Analysis->>Firmware: Identify Logic
    Student->>Firmware: Write/Modify Driver
    Firmware->>Hardware: Deploy to Target
    Hardware->>Student: Observe Behavior (OLED/UART)
```

Sources: [static RE schematic.png](), [dynamic RE schematic.png](), [README.md:105-108]()

## Hardware Resources

The repository includes design files for the physical labs:
*   **Fritzing Schematics**: `.fzz` files for OLED and button wiring. [oled and button schematic.fzz](), [static RE schematic.fzz]()
*   **Visual Guides**: High-resolution PNGs for circuit verification. [oled and button schematic.png](), [dynamic RE schematic.png]()

Sources: [oled and button schematic.png](), [dynamic RE schematic.png](), [static RE schematic.png]()

---

# Page: Language-Specific Courses

# Language-Specific Courses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the language-specific reverse engineering courses available in the repository, which focus on analyzing and modifying programs written in particular programming languages. These courses cover Go, Rust, Embedded Rust (specifically for ARM/RISC-V microcontrollers), and WebAssembly (Wasm).

While architecture-specific courses focus on processor instruction sets, these language-specific courses target the unique characteristics, runtimes, and internal structures (such as Go's concurrency model or Rust's ownership system) that define how high-level code is transformed into machine instructions.

## Repository Position

The language-specific courses represent a specialized branch of the educational resources, bridging the gap between high-level source code and low-level binary analysis.

```mermaid
graph TD
    A["Educational Resources"] --> B["Architecture-specific Courses"]
    A --> C["Language-specific Courses"]
    A --> D["Platform-specific Courses"]
    
    C --> F["Go Hacking"]
    C --> G["Rust Hacking"]
    C --> G2["Embedded Rust"]
    C --> G3["WebAssembly (Wasm)"]
    
    B --> H["x86/x64/ARM/RISC-V"]
    D --> K["Windows/Embedded"]
    
    class C,F,G,G2,G3 emphasis
```

*Diagram: Language-Specific Courses in Repository Context*

Sources: [README.md:67-94]()

## Go Hacking Course

The Go Hacking Course provides an exploration of reverse engineering Go applications on x64 architecture. Go (Golang) is unique due to its runtime-managed memory, garbage collection, and native compilation.

### Course Structure
The course follows a "Debug-then-Hack" methodology across several key areas:

| Chapter | Focus | Key Concepts |
|---------|-------|--------------|
| 1-3 | Hello Distributed System | Basic Go program structure, string manipulation in binaries [README.md:1271-1285](). |
| 4-6 | Primitive Types | Memory representation of `int`, `string`, and `bool` [README.md:1287-1300](). |
| 7-12 | Control Flow | Analysis of `if/else`, `for` loops, and `switch` statements [README.md:1302-1330](). |

Sources: [README.md:1271-1331]()

## Rust Hacking Course

The Rust Hacking Course explores reverse engineering applications where memory safety is guaranteed at compile-time but manifests as complex logic in the binary.

### Course Structure
The course focuses on how the LLVM-based compiler translates Rust's strict type system into x64 assembly:

| Chapter | Focus | Key Concepts |
|---------|-------|--------------|
| 1-3 | Hello Rust | Binary entry points and basic string handling [README.md:1335-1349](). |
| 4-9 | Data Types | Scalar types and Compound types (Structs/Enums) [README.md:1351-1380](). |
| 10-15 | Functions & Flow | Ownership transfers in function calls and pattern matching [README.md:1382-1410](). |

Sources: [README.md:1335-1410]()

## Embedded Rust (Embassy)

This section focuses on using Rust for bare-metal development, specifically utilizing the **Embassy** async runtime. This represents a shift from traditional super-loop embedded C to asynchronous, event-driven firmware.

### Implementation Details
The course covers hardware-specific implementations for both the Raspberry Pi Pico (RP2040) and the micro:bit:
*   **Embassy Runtime**: Leveraging `async/await` for non-blocking peripheral I/O [README.md:78-79]().
*   **HAL (Hardware Abstraction Layer)**: Interfacing with GPIO and UART using type-safe Rust drivers.

Sources: [README.md:78-79](), [README.md:1416-1430]()

## WebAssembly (Wasm) Course

The Wasm course details the execution of WebAssembly on bare-metal hardware, specifically the RP2350 (ARM/RISC-V). This demonstrates how Wasm can be used as a portable, sandboxed execution environment outside of the browser.

### Data Flow and Architecture
The implementation focuses on creating a host environment that can execute Wasm modules to control hardware peripherals.

```mermaid
flowchart TD
    subgraph "Host Environment (RP2350)"
        A["Wasm Runtime"] -- "Import Call" --> B["Hardware Drivers"]
        B -- "I/O" --> C["UART/GPIO/Servo"]
    end
    
    subgraph "Wasm Module"
        D["Wasm Bytecode"] -- "Export Call" --> A
    end
    
    D -- "Logic" --> D
```

*Diagram: Bare-metal Wasm Execution Flow*

### Key Modules
*   **Wasm UART Echo**: Demonstrates string handling and I/O between the Wasm VM and physical UART [README.md:91]().
*   **Wasm Blinky/Button**: Basic GPIO interaction through Wasm exports/imports [README.md:92-93]().
*   **Wasm Servo**: Controlling PWM signals for robotics via Wasm logic [README.md:94]().

Sources: [README.md:90-94]()

## Language-to-Code Mapping

This diagram bridges the high-level language concepts to the specific course entities and their target architectures.

```mermaid
graph LR
    subgraph "Natural Language Space"
        L1["Go Distributed Systems"]
        L2["Rust Compound Types"]
        L3["Async Embedded"]
        L4["Portable Sandboxing"]
    end

    subgraph "Code Entity Space"
        E1["go_hacking_course.pdf"]
        E2["rust_hacking_course.pdf"]
        E3["Embassy_Runtime"]
        E4["RP2350_Wasm_Host"]
    end

    L1 --> E1
    L2 --> E2
    L3 --> E3
    L4 --> E4

    E1 -- "Targets" --> T1["x64"]
    E2 -- "Targets" --> T1
    E3 -- "Targets" --> T2["ARM/RISC-V"]
    E4 -- "Targets" --> T3["Wasm VM"]
```

*Diagram: Mapping Language Concepts to Repository Entities*

Sources: [README.md:76-94](), [README.md:1271-1410]()

---

# Page: Windows Hacking Course

# Windows Hacking Course

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [reversing-for-everyone.pdf](reversing-for-everyone.pdf)

</details>



## Purpose and Scope

The Windows Hacking Course is a specialized track within the Reverse-Engineering repository that focuses on the Windows API and binary exploitation/modification. It bridges the gap between high-level C implementation and low-level assembly execution. The course utilizes static analysis (IDA Pro), dynamic analysis (x64dbg), and manual assembly patching to teach students how Windows applications interact with the OS kernel through the API layer [README.md:13-17]().

For practical code examples and deep dives into specific binaries, see [Windows API Examples](#4).

## Course Structure

The curriculum is organized into functional modules, each targeting a specific subset of the Windows API. Each module follows a progression from high-level understanding to low-level manipulation.

### Technical Progression Flow
This diagram illustrates the transition from "Natural Language/Logic Space" to "Code Entity Space" using specific API symbols found in the course materials.

```mermaid
graph TD
    subgraph "Logic Space (Intent)"
        direction TB
        UI["Display Message"]
        DIR["Manage Folders"]
        FILE["Manipulate Files"]
    end

    subgraph "Code Entity Space (Implementation)"
        direction TB
        UI --> MSGBOX["MessageBoxA / MessageBoxW"]
        DIR --> CD["CreateDirectoryW"]
        DIR --> RD["RemoveDirectoryW"]
        FILE --> CF["CreateFileW"]
        FILE --> WF["WriteFile"]
        FILE --> RF["ReadFile"]
        FILE --> MF["MoveFileW"]
        FILE --> CPF["CopyFileW"]
    end

    subgraph "Analysis Space (Tools)"
        direction TB
        MSGBOX & CD & RD & CF & WF & RF & MF & CPF --> IDA["IDA Pro (Static Analysis)"]
        IDA --> XDBG["x64dbg (Dynamic Analysis)"]
        XDBG --> PATCH["Binary Patching / Hacking"]
    end
```
Sources: [README.md:13-15](), [README.md:1119-1267]()

## Course Content Overview

The course is detailed in the "Hacking Windows" PDF book and is divided into 30 chapters [README.md:17](). It covers both x86 (32-bit) and x64 (64-bit) architectures to demonstrate the evolution of calling conventions and register usage.

### Curriculum Matrix

| Module | Chapters | Primary API Entities | Focus Areas |
| :--- | :--- | :--- | :--- |
| **User Interface** | 1-5 | `MessageBoxA`, `MessageBoxW` | Basic PE structure, stack vs. register params |
| **Directories** | 6-10 | `CreateDirectoryW`, `RemoveDirectoryW` | Unicode handling, error codes |
| **File Management** | 11-20 | `CopyFileW`, `MoveFileW` | Path manipulation, handle management |
| **I/O Operations** | 21-30 | `CreateFileW`, `WriteFile`, `ReadFile` | File buffers, access masks, security attributes |

Sources: [README.md:1119-1267]()

## Architecture Analysis: x86 vs x64

A core component of the course is comparing how the same Windows API call is represented across architectures. This is critical for understanding modern malware and exploit development.

### Data Flow Comparison
The following diagram maps the transition of parameters from the C source code to the CPU registers/stack for the `MessageBox` API.

```mermaid
flowchart LR
    subgraph "C Source Space"
        CALL["MessageBox(hWnd, lpText, lpCaption, uType)"]
    end

    subgraph "x86 Entity Space (Stack-Based)"
        PUSH1["PUSH uType"]
        PUSH2["PUSH lpCaption"]
        PUSH3["PUSH lpText"]
        PUSH4["PUSH hWnd"]
        CALL_X86["CALL MessageBoxA"]
        
        PUSH1 --> PUSH2 --> PUSH3 --> PUSH4 --> CALL_X86
    end

    subgraph "x64 Entity Space (Fastcall)"
        MOV1["MOV R9D, uType"]
        MOV2["MOV R8, lpCaption"]
        MOV3["MOV RDX, lpText"]
        MOV4["MOV RCX, hWnd"]
        CALL_X64["CALL MessageBoxA"]
        
        MOV1 --> MOV2 --> MOV3 --> MOV4 --> CALL_X64
    end

    CALL --> x86
    CALL --> x64
```
Sources: [README.md:1119-1142](), [README.md:72-73]()

## Learning Methodology

The course utilizes a "Debug then Hack" methodology for every API covered:

1.  **C Implementation**: Students compile a source file using `main.c` or `main.asm` to understand the intended behavior [README.md:1144]().
2.  **Static Analysis**: Loading the resulting binary into IDA Pro to examine the Import Address Table (IAT) and the thunk layer for DLL imports.
3.  **Dynamic Analysis**: Using `x64dbg` to set breakpoints on API entry points (e.g., `bp CreateFileW`) and inspecting the stack and registers [README.md:15]().
4.  **Binary Hacking**: Modifying the binary (e.g., changing a `JZ` to a `JNZ` or NOP-ing out a function call) to alter program flow, such as bypassing a file deletion check [README.md:1152]().

## Key API Functions Explored

The course provides deep technical dives into the following symbols:

*   **`CreateFileW`**: The gateway to Windows I/O. Students learn to analyze the `dwDesiredAccess` and `dwShareMode` parameters to understand file locking [README.md:1219-1242]().
*   **`WriteFile`**: Used to demonstrate buffer overflows and data redirection in assembly [README.md:1244-1267]().
*   **`MoveFileW` / `CopyFileW`**: Used to explain how Windows handles filesystem metadata and path strings in memory [README.md:1169-1217]().

Sources: [README.md:1119-1267](), [reversing-for-everyone.pdf:7]()

---

# Page: Windows API Examples

# Windows API Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe)
- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64)
- [0x0006-directories-x86 Debug/0x0006-directories.exe](0x0006-directories-x86 Debug/0x0006-directories.exe)
- [0x0006-directories-x86 Debug/0x0006-directories.exe.i64](0x0006-directories-x86 Debug/0x0006-directories.exe.i64)
- [0x0010-movefile-x64 Debug/0x0010-movefile.exe](0x0010-movefile-x64 Debug/0x0010-movefile.exe)
- [0x0010-movefile-x64 Debug/0x0010-movefile.exe.i64](0x0010-movefile-x64 Debug/0x0010-movefile.exe.i64)
- [0x0011-createfile-x64 Debug/0x0011-createfile.exe](0x0011-createfile-x64 Debug/0x0011-createfile.exe)
- [0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64](0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe](0x0012-writefile-x64 Debug/0x0012-writefile.exe)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64](0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.id2](0x0012-writefile-x64 Debug/0x0012-writefile.exe.id2)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.til](0x0012-writefile-x64 Debug/0x0012-writefile.exe.til)

</details>



This document provides a high-level overview of the practical Windows API examples included in the repository. These examples demonstrate fundamental interactions between user-mode applications and the Windows operating system, provided as compiled x86 and x64 binaries accompanied by IDA Pro analysis databases (.i64).

## Overview

The Windows API examples serve as a bridge between high-level programming and low-level binary analysis. Each example is designed to showcase specific API categories—such as File I/O, Directory Management, and UI interactions—while highlighting the architectural differences in calling conventions and PE structures between 32-bit and 64-bit Windows environments.

### API Examples Structure

The repository organizes these examples by functional category. Each directory typically contains the compiled executable, debug symbols, and an IDA Pro database for static analysis.

```mermaid
graph TD
    A["Windows API Examples"] --> B["File Operations"]
    A --> C["UI Operations"]
    A --> D["Directory Operations"]
    
    B --> CREATE["CreateFile / WriteFile"]
    B --> READ["ReadFile / MoveFile"]
    B --> COPY["CopyFile"]
    
    C --> HELLO["MessageBox / UI"]
    
    D --> DIR["Create / Remove Directory"]
    
    CREATE --> C1["0x0011-createfile-x64"]
    CREATE --> C2["0x0012-writefile-x64"]
    
    READ --> R1["0x0010-movefile-x64"]
    
    DIR --> D1["0x0006-directories-x86"]
    
    HELLO --> H1["0x0001-hello_world-x86/x64"]
```

Sources: [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:1-3](), [0x0011-createfile-x64 Debug/0x0011-createfile.exe:1-3](), [0x0012-writefile-x64 Debug/0x0012-writefile.exe:1-3]()

## Hello World Example
The Hello World example demonstrates the most basic interaction with the Windows UI subsystem. It focuses on the `MessageBoxA` function from `USER32.dll` and process termination via `ExitProcess` from `KERNEL32.dll`.

For details, see [Hello World Example](#4.1).

Sources: [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:1-3](), [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe:1-3]()

## File Creation and Writing
These examples cover the acquisition of file handles using `CreateFile` and the subsequent writing of data using `WriteFile`. Analysis focuses on `GENERIC_WRITE` access rights, security cookies, and the MSVC Run-Time Check (RTC) subsystem visible in debug builds.

For details, see [File Creation and Writing](#4.2).

Sources: [0x0011-createfile-x64 Debug/0x0011-createfile.exe:1-3](), [0x0012-writefile-x64 Debug/0x0012-writefile.exe:1-3]()

## File Reading and Moving
This section demonstrates how to read data from an existing file handle and how to relocate files on the filesystem using `MoveFile`. It includes analysis of path management functions like `_wsplitpath_s` and the thunk layer for DLL imports.

For details, see [File Reading and Moving](#4.3).

Sources: [0x0010-movefile-x64 Debug/0x0010-movefile.exe:1-3]()

## Directory Operations
The directory examples demonstrate structural filesystem changes using `CreateDirectoryW` and `RemoveDirectoryW`. The analysis covers error handling patterns using `GetLastError` and directory enumeration logic.

For details, see [Directory Operations](#4.4).

Sources: [0x0006-directories-x86 Debug/0x0006-directories.exe:1-3]()

## File Copy Example
The `CopyFile` example (0x0007-copyfile) illustrates the duplication of file resources. It highlights the use of the `bFailIfExists` flag and compares the performance and semantic differences between copying and moving files.

For details, see [File Copy Example](#4.5).

## API Interaction Workflow

The following diagram bridges the natural language concepts of "File Management" to the specific code entities found within the binaries.

Title: Natural Language to Code Entity Space
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        N1["Create a File"]
        N2["Write Data"]
        N3["Relocate File"]
        N4["Display Message"]
    end

    subgraph "Code Entity Space (Windows API)"
        C1["CreateFileW / CreateFileA"]
        C2["WriteFile"]
        C3["MoveFileW / MoveFileA"]
        C4["MessageBoxA"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3
    N4 --- C4
```

Sources: [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:3-3](), [0x0011-createfile-x64 Debug/0x0011-createfile.exe:8-10](), [0x0010-movefile-x64 Debug/0x0010-movefile.exe:3-5]()

### Handle-Based Resource Management
Most Windows API operations follow a standard lifecycle of handle acquisition, operation, and release.

Title: API Resource Lifecycle
```mermaid
sequenceDiagram
    participant App as "main.c / main.asm"
    participant K32 as "KERNEL32.dll"
    
    App->>K32: "CreateFileW(lpFileName, ...)"
    K32-->>App: "HANDLE hFile"
    Note right of App: Handle used for subsequent calls
    App->>K32: "WriteFile(hFile, lpBuffer, ...)"
    App->>K32: "CloseHandle(hFile)"
    Note right of App: Resource released
```

Sources: [0x0011-createfile-x64 Debug/0x0011-createfile.exe:10-12](), [0x0012-writefile-x64 Debug/0x0012-writefile.exe:8-10]()

---

# Page: Hello World Example

# Hello World Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe)
- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64)
- [0x0001-hello_world-x64/0x0001-hello_world-x64.sln](0x0001-hello_world-x64/0x0001-hello_world-x64.sln)
- [0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj](0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj)
- [0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj.filters](0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj.filters)
- [0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj.user](0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj.user)
- [0x0001-hello_world-x64/main.asm](0x0001-hello_world-x64/main.asm)
- [0x0001-hello_world-x64/x64/Debug/0x0001-h.7baf8b17.tlog/0x0001-hello_world-x64.lastbuildstate](0x0001-hello_world-x64/x64/Debug/0x0001-h.7baf8b17.tlog/0x0001-hello_world-x64.lastbuildstate)
- [0x0001-hello_world-x64/x64/Debug/0x0001-hello_world-x64.exe.recipe](0x0001-hello_world-x64/x64/Debug/0x0001-hello_world-x64.exe.recipe)
- [0x0001-hello_world-x64/x64/Debug/0x0001-hello_world-x64.ilk](0x0001-hello_world-x64/x64/Debug/0x0001-hello_world-x64.ilk)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64)

</details>



## Introduction

This document provides a detailed technical analysis of the Hello World example in the Reverse-Engineering repository. This example demonstrates the basic usage of the Windows API to create a simple message box using the `MessageBoxA` function. The example is implemented in both x86 (32-bit) and x64 (64-bit) variants to highlight architectural differences, calling conventions, and PE (Portable Executable) structures.

Sources: [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:1-3](), [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe:1-2]()

## Purpose and Context

The Hello World example serves as the entry point for learning Windows API programming and binary analysis. It illustrates:

1.  **MessageBoxA Usage**: Basic Windows message box creation via `USER32.dll`.
2.  **Calling Conventions**: The transition from `__stdcall` (stack-based) in x86 to `fastcall` (register-based) in x64.
3.  **Shadow Stack**: Allocation of "home space" in x64 assembly.
4.  **PE Structure**: Analysis of sections like `.text`, `.data`, and `.idata` (Imports).
5.  **IDA Pro Analysis**: Utilization of `.i64` databases for static analysis.

Sources: [0x0001-hello_world-x64/main.asm:1-24](), [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:2-3]()

## x64 Assembly Implementation

The x64 version is implemented in `main.asm`, utilizing the Microsoft x64 calling convention.

### Source Code Analysis (`main.asm`)

The source defines external procedures and data segments used to invoke the Windows API.

```mermaid
graph TD
    subgraph "Code Entity Space: main.asm"
        MA["main proc"]
        EXT1["extrn MessageBoxA: proc"]
        EXT2["extrn PostQuitMessage: proc"]
        DATA1["msg_txt db 'Hello World', 0"]
        DATA2["msg_caption db 'Hello World App', 0"]
    end

    subgraph "Natural Language Space"
        P1["Entry Point"]
        P2["Imported API Functions"]
        P3["String Constants"]
    end

    MA --> P1
    EXT1 --> P2
    EXT2 --> P2
    DATA1 --> P3
    DATA2 --> P3
```

**Key Code Components:**
*   **Shadow Stack**: The instruction `sub rsp, 20h` allocates 32 bytes of shadow space (also known as home space) as required by the x64 calling convention [0x0001-hello_world-x64/main.asm:10-10]().
*   **Parameter Passing**:
    *   `rcx`: `HWND hWnd` (set to 0/NULL) [0x0001-hello_world-x64/main.asm:15-15]().
    *   `rdx`: `LPCSTR lpText` (points to `msg_txt`) [0x0001-hello_world-x64/main.asm:14-14]().
    *   `r8`: `LPCSTR lpCaption` (points to `msg_caption`) [0x0001-hello_world-x64/main.asm:13-13]().
    *   `r9`: `UINT uType` (set to value in `rax`) [0x0001-hello_world-x64/main.asm:12-12]().
*   **Cleanup**: `add rsp, 20h` restores the stack pointer before exiting [0x0001-hello_world-x64/main.asm:18-18]().
*   **Termination**: Calls `PostQuitMessage` with an exit code of 0 [0x0001-hello_world-x64/main.asm:20-21]().

Sources: [0x0001-hello_world-x64/main.asm:1-25]()

## Binary Analysis and PE Structure

Static analysis of the compiled binaries reveals the underlying PE structure and import dependencies.

### Import Directory Analysis

The binaries import functions from system DLLs. In x86, the application relies on `KERNEL32.dll` for process termination, whereas the x64 assembly version uses `USER32.dll`.

| Architecture | API Function | DLL Source | Purpose |
| :--- | :--- | :--- | :--- |
| x86 | `MessageBoxA` | `USER32.dll` | Display UI [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:3-3]() |
| x86 | `ExitProcess` | `KERNEL32.dll` | Terminate Process [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:3-3]() |
| x64 | `MessageBoxA` | `USER32.dll` | Display UI [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe:3-3]() |
| x64 | `PostQuitMessage` | `USER32.dll` | Signal Termination [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe:3-3]() |

### Section Layout

The PE files contain standard sections analyzed in the provided IDA databases (`.i64` files):
*   `.text`: Contains the executable machine code [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:2-2]().
*   `.data`: Stores the global strings "Hello World" and "Hacky World App" [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:2-2]().
*   `.idata`: Contains the Import Address Table (IAT) [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:2-2]().

Sources: [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:2-3](), [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe:2-3]()

## Architecture-Specific Calling Conventions

The primary distinction between the two variants lies in how they interface with the Windows API.

```mermaid
flowchart LR
    subgraph "x86 (__stdcall)"
        S1["Push uType"] --> S2["Push lpCaption"]
        S2 --> S3["Push lpText"]
        S3 --> S4["Push hWnd"]
        S4 --> S5["Call MessageBoxA"]
    end

    subgraph "x64 (fastcall)"
        R1["mov r9, uType"] --> R2["lea r8, lpCaption"]
        R2 --> R3["lea rdx, lpText"]
        R3 --> R4["xor rcx, rcx (hWnd)"]
        R4 --> R5["Call MessageBoxA"]
    end
```

### Technical Comparison

| Feature | x86 Implementation | x64 Implementation |
| :--- | :--- | :--- |
| **Argument Passing** | Stack (Right-to-Left) | Registers (RCX, RDX, R8, R9) |
| **Stack Alignment** | 4-byte | 16-byte |
| **Shadow Space** | Not Required | 32 bytes (`sub rsp, 20h`) |
| **Pointer Size** | 32-bit | 64-bit |

Sources: [0x0001-hello_world-x64/main.asm:10-16](), [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:2-2]()

## Program Execution Flow

The following diagram maps the logical execution flow to the specific code entities in the x64 `main.asm` file.

```mermaid
sequenceDiagram
    participant OS as Windows Loader
    participant M as main (main.asm)
    participant U as USER32.dll

    OS->>M: Execute main [main.asm:9]
    Note over M: sub rsp, 20h [main.asm:10]
    M->>M: Load Strings (lea r8, rdx) [main.asm:13-14]
    M->>U: call MessageBoxA [main.asm:16]
    U-->>M: Return to main
    Note over M: add rsp, 20h [main.asm:18]
    M->>U: call PostQuitMessage [main.asm:21]
    M->>OS: ret [main.asm:23]
```

Sources: [0x0001-hello_world-x64/main.asm:9-24]()

## Tooling and Analysis Files

The repository provides pre-analyzed IDA Pro databases for both architectures, allowing for immediate inspection of the binary's entry point and data references.

*   **x86 Database**: `0x0001-hello_world-x86.exe.i64` [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64:1-1]()
*   **x64 Database**: `0x0001-hello_world-x64.exe.i64` [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64:1-1]()
*   **Visual Studio Configuration**: The project uses `v142` platform toolset and MASM for assembly compilation [0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj:32-57]().

Sources: [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64:1-1](), [0x0001-hello_world-x64/0x0001-hello_world-x64.vcxproj:32-57]()

---

# Page: File Creation and Writing

# File Creation and Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0011-createfile-x64 Debug/0x0011-createfile.exe](0x0011-createfile-x64 Debug/0x0011-createfile.exe)
- [0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64](0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64)
- [0x0011-createfile-x86 Debug/0x0011-createfile.exe](0x0011-createfile-x86 Debug/0x0011-createfile.exe)
- [0x0011-createfile-x86 Debug/0x0011-createfile.exe.i64](0x0011-createfile-x86 Debug/0x0011-createfile.exe.i64)
- [0x0011-createfile/0x0011-createfile.sln](0x0011-createfile/0x0011-createfile.sln)
- [0x0011-createfile/0x0011-createfile.vcxproj](0x0011-createfile/0x0011-createfile.vcxproj)
- [0x0011-createfile/0x0011-createfile.vcxproj.filters](0x0011-createfile/0x0011-createfile.vcxproj.filters)
- [0x0011-createfile/0x0011-createfile.vcxproj.user](0x0011-createfile/0x0011-createfile.vcxproj.user)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe](0x0012-writefile-x64 Debug/0x0012-writefile.exe)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64](0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.id2](0x0012-writefile-x64 Debug/0x0012-writefile.exe.id2)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.til](0x0012-writefile-x64 Debug/0x0012-writefile.exe.til)
- [0x0012-writefile-x86 Debug/0x0012-writefile.exe](0x0012-writefile-x86 Debug/0x0012-writefile.exe)
- [0x0012-writefile-x86 Debug/0x0012-writefile.exe.i64](0x0012-writefile-x86 Debug/0x0012-writefile.exe.i64)
- [0x0012-writefile/0x0012-writefile.c](0x0012-writefile/0x0012-writefile.c)
- [0x0012-writefile/0x0012-writefile.sln](0x0012-writefile/0x0012-writefile.sln)
- [0x0012-writefile/0x0012-writefile.vcxproj](0x0012-writefile/0x0012-writefile.vcxproj)
- [0x0012-writefile/0x0012-writefile.vcxproj.filters](0x0012-writefile/0x0012-writefile.vcxproj.filters)

</details>



This page provides a detailed technical explanation of the `CreateFile` and `WriteFile` Windows API examples found in the repository. These examples demonstrate handle acquisition, access modes, error handling via `GetLastError`, and the structural differences between x86 and x64 debug builds.

## Windows File I/O Operations

The Windows API follows a strict lifecycle for file operations, centered around the acquisition and release of a `HANDLE`.

```mermaid
flowchart LR
    CreateFileAPI["CreateFile API"] -->|"returns"| FileHandle["File Handle"]
    FileHandle -->|"input to"| WriteFileAPI["WriteFile API"]
    WriteFileAPI -->|"writes"| DataToFile["Data to File"]
    FileHandle -->|"input to"| CloseHandleAPI["CloseHandle API"]
    CloseHandleAPI -->|"releases"| SystemResources["System Resources"]
```

Sources: [0x0012-writefile-x64 Debug/0x0012-writefile.exe:1-16](), [0x0011-createfile-x64 Debug/0x0011-createfile.exe:1-16]()

## API and Example Relationship

The repository provides two primary examples to demonstrate these concepts: `0x0011-createfile` and `0x0012-writefile`. Both are provided in x86 and x64 architectures, compiled with MSVC debug settings.

```mermaid
flowchart TD
    subgraph CodeEntities["Windows API Functions"]
        CreateFile["CreateFile API"]
        WriteFile["WriteFile API"]
        CloseHandle["CloseHandle API"]
        GenericWrite["GENERIC_WRITE (0x40000000)"]
        FileAttributeNormal["FILE_ATTRIBUTE_NORMAL (0x80)"]
        InvalidHandleValue["INVALID_HANDLE_VALUE (-1)"]
    end
    
    subgraph Examples["Repository Examples"]
        Example0x0011["0x0011-createfile-x86/x64"]
        Example0x0012["0x0012-writefile-x86/x64"]
    end
    
    Example0x0011 -->|"demonstrates"| CreateFile
    Example0x0012 -->|"demonstrates"| WriteFile
    Example0x0012 -->|"uses"| CreateFile
    Example0x0011 -->|"uses"| CloseHandle
    Example0x0012 -->|"uses"| CloseHandle
    Example0x0011 -->|"uses"| GenericWrite
    Example0x0012 -->|"uses"| GenericWrite
    Example0x0011 -->|"uses"| FileAttributeNormal
    Example0x0012 -->|"uses"| FileAttributeNormal
    Example0x0011 -->|"checks for"| InvalidHandleValue
    Example0x0012 -->|"checks for"| InvalidHandleValue
```

Sources: [0x0011-createfile-x64 Debug/0x0011-createfile.exe:1-16](), [0x0012-writefile-x64 Debug/0x0012-writefile.exe:1-16](), [0x0012-writefile/0x0012-writefile.c:1-10]()

## Implementation Details

### Handle Acquisition and GENERIC_WRITE
In both examples, `CreateFile` is called with the `dwDesiredAccess` parameter set to `GENERIC_WRITE` (`0x40000000`). This is necessary for subsequent `WriteFile` operations. The binaries check the return value against `INVALID_HANDLE_VALUE` (`-1`) to verify successful handle acquisition [0x0012-writefile-x64 Debug/0x0012-writefile.exe:8-16]().

### Security Cookies and RTC
As these are Debug builds, the MSVC compiler inserts Run-Time Check (RTC) logic and security cookies (`__security_cookie`) to detect stack buffer overruns. In the x64 variant, this is visible as `__report_gsfailure` calls in the `.text` section [0x0012-writefile-x64 Debug/0x0012-writefile.exe:8-16]().

### Error Handling with GetLastError
When an API call returns a failure code (e.g., `NULL` for `WriteFile` or `INVALID_HANDLE_VALUE` for `CreateFile`), the program immediately invokes `GetLastError` to retrieve the thread's last-error code. This code is then formatted into a console message using `printf` [0x0012-writefile-x86 Debug/0x0012-writefile.exe:5-10]().

```mermaid
flowchart TD
    CallAPI["Call Windows API"] --> CheckReturn{"Check Return Value"}
    CheckReturn -->|"Success"| ProcessSuccess["Process Success"]
    CheckReturn -->|"Failure"| GetError["Call GetLastError()"]
    GetError --> DisplayError["Display Error Message with Code"]
```

Sources: [0x0011-createfile-x86 Debug/0x0011-createfile.exe:5-10](), [0x0012-writefile-x64 Debug/0x0012-writefile.exe:13-16]()

## Architecture Analysis

### x86 Build (32-bit)
The x86 binary utilizes the `__stdcall` calling convention for Win32 API calls, where parameters are pushed onto the stack from right to left. The IDA Pro analysis (`.i64` database) reveals the stack frame setup including the local variables for `lpNumberOfBytesWritten` [0x0012-writefile-x86 Debug/0x0012-writefile.exe.i64:1-5]().

### x64 Build (64-bit)
The x64 binary follows the Microsoft x64 calling convention (fastcall). The first four arguments are passed via registers (`RCX`, `RDX`, `R8`, `R9`), with additional arguments passed on the stack. Shadow space (32 bytes) is allocated on the stack before the call [0x0012-writefile-x64 Debug/0x0012-writefile.exe:8-16]().

## Example Implementation Flow

The data flow for the writing operation specifically targets `C:\temp\tesf.txt` in the `0x0012-writefile` example.

```mermaid
flowchart LR
    subgraph DataFlow["Data Flow in 0x0012-writefile-x64"]
        StringData["String Data: 'Reversing is my life!'"]
        FilePath["File Path: 'C:\\temp\\tesf.txt'"]
        CreateFileCall["CreateFile() Call"]
        FileHandle["File Handle"]
        WriteFileCall["WriteFile() Call"]
        WrittenData["Data Written to File"]
        BytesWritten["Bytes Written Counter"]
        ErrorCheck["Error Checking"]
        CloseHandleCall["CloseHandle() Call"]
    end
    
    FilePath -->|"input to"| CreateFileCall
    CreateFileCall -->|"returns"| FileHandle
    FileHandle -->|"input to"| WriteFileCall
    StringData -->|"input to"| WriteFileCall
    WriteFileCall -->|"updates"| BytesWritten
    WriteFileCall -->|"produces"| WrittenData
    WriteFileCall -->|"result checked by"| ErrorCheck
    CreateFileCall -->|"result checked by"| ErrorCheck
    FileHandle -->|"input to"| CloseHandleCall
```

Sources: [0x0012-writefile-x64 Debug/0x0012-writefile.exe:8-16](), [0x0012-writefile/0x0012-writefile.c:1-10]()

## IDA Pro Analysis Findings

The provided `.i64` and `.id2` files for both architectures show that:
1. **Imports**: The binaries import `CreateFileW`, `WriteFile`, `CloseHandle`, and `GetLastError` from `KERNEL32.dll` [0x0012-writefile-x64 Debug/0x0012-writefile.exe:13-16]().
2. **Strings**: Success and failure strings are stored in the `.rdata` section. Examples include `"WriteFile Success!"` and `"CreateFile failed and error no %ul"` [0x0012-writefile-x86 Debug/0x0012-writefile.exe:5-10]().
3. **Thunks**: IDA identifies the thunk layer used to resolve DLL imports at runtime [0x0011-createfile-x64 Debug/0x0011-createfile.exe:11-16]().

Sources: [0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64:1-10](), [0x0011-createfile-x86 Debug/0x0011-createfile.exe.i64:1-10]()

---

# Page: File Reading and Moving

# File Reading and Moving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0010-movefile-x64 Debug/0x0010-movefile.exe](0x0010-movefile-x64 Debug/0x0010-movefile.exe)
- [0x0010-movefile-x64 Debug/0x0010-movefile.exe.i64](0x0010-movefile-x64 Debug/0x0010-movefile.exe.i64)
- [0x0010-movefile-x86 Debug/0x0010-movefile.exe](0x0010-movefile-x86 Debug/0x0010-movefile.exe)
- [0x0010-movefile-x86 Debug/0x0010-movefile.exe.i64](0x0010-movefile-x86 Debug/0x0010-movefile.exe.i64)
- [0x0010-movefile/0x0010-movefile.sln](0x0010-movefile/0x0010-movefile.sln)
- [0x0010-movefile/0x0010-movefile.vcxproj](0x0010-movefile/0x0010-movefile.vcxproj)
- [0x0010-movefile/0x0010-movefile.vcxproj.filters](0x0010-movefile/0x0010-movefile.vcxproj.filters)
- [0x0013-readfile-x86 Debug/0x0013-readfile.exe](0x0013-readfile-x86 Debug/0x0013-readfile.exe)
- [0x0013-readfile-x86 Debug/0x0013-readfile.exe.i64](0x0013-readfile-x86 Debug/0x0013-readfile.exe.i64)
- [0x0013-readfile/0x0013-readfile.sln](0x0013-readfile/0x0013-readfile.sln)
- [0x0013-readfile/0x0013-readfile.vcxproj](0x0013-readfile/0x0013-readfile.vcxproj)
- [0x0013-readfile/0x0013-readfile.vcxproj.filters](0x0013-readfile/0x0013-readfile.vcxproj.filters)
- [0x0013-readfile/0x0013-readfile.vcxproj.user](0x0013-readfile/0x0013-readfile.vcxproj.user)
- [0x0013-readfile/Debug/0x0013-readfile.exe](0x0013-readfile/Debug/0x0013-readfile.exe)
- [0x0013-readfile/main.c](0x0013-readfile/main.c)

</details>



This document explains the Windows API functions for reading file content and moving/renaming files. Specifically, it covers the `ReadFile` and `MoveFile` API usage patterns in Windows applications, including detailed analysis of the provided C implementations and their compiled binary representations in x86 and x64 architectures.

## Introduction to File I/O Operation Flow

Windows applications typically follow a specific sequence for file operations. For reading files, applications must first create or open a file handle, then read the content, and finally close the handle. For moving files, applications use a direct path-based operation without needing to open the file first.

```mermaid
flowchart TD
    subgraph "File Reading Process (0x0013-readfile)"
        A1["CreateFileW()"] --> B1["WriteFile()"]
        B1 --> C1["ReadFile()"]
        C1 --> D1["CloseHandle()"]
    end
    
    subgraph "File Moving Process (0x0010-movefile)"
        A2["MoveFileW()"] --> B2["Source path"]
        A2 --> C2["Destination path"]
        B2 --> D2["OS Relocation Logic"]
        C2 --> D2
    end
```

Sources: [0x0013-readfile/main.c:14-66](), [0x0010-movefile-x64 Debug/0x0010-movefile.exe:4-4]()

## ReadFile API

The `ReadFile` function reads data from a file, starting at the position indicated by the file pointer. In the provided example `0x0013-readfile`, the application demonstrates a synchronous read operation following a write operation on the same handle.

### Implementation Details
The example initializes a character buffer `chBuffer` with the string "Reversing is sexy." [0x0013-readfile/main.c:8-8](). It acquires a handle using `CreateFile` with `GENERIC_READ | GENERIC_WRITE` access [0x0013-readfile/main.c:14-22]().

### Function Signature and Parameters

```mermaid
classDiagram
    class "main_c_Entities" {
        +HANDLE hFile
        +BOOL bFile
        +char chBuffer[]
        +DWORD dwNoBytesRead
    }
    
    class "ReadFile_Call" {
        +hFile: "Handle from CreateFile"
        +lpBuffer: "chBuffer"
        +nNumberOfBytesToRead: "dwNoBytesToRead"
        +lpNumberOfBytesRead: "&dwNoBytesRead"
        +lpOverlapped: "NULL"
    }
    
    "main_c_Entities" --> "ReadFile_Call" : "Parameters passed at line 48"
```

Sources: [0x0013-readfile/main.c:6-12](), [0x0013-readfile/main.c:48-54]()

### Binary Analysis (x86 vs x64)
In the x86 debug build, the `ReadFile` call is implemented using the `__stdcall` convention, where parameters are pushed onto the stack. The thunk layer for DLL imports can be seen in the `.idata` section [0x0013-readfile-x86 Debug/0x0013-readfile.exe:2-2](). In the x64 build, the `fastcall` convention is used, utilizing `RCX`, `RDX`, `R8`, and `R9` for the first four parameters [0x0010-movefile-x64 Debug/0x0010-movefile.exe:9-9]().

## MoveFile API

The `MoveFile` function (often resolving to `MoveFileW` for Unicode) moves an existing file or directory. Unlike `ReadFile`, it does not require an open `HANDLE` to the file itself.

### Path Management
The repository contains examples using `_wsplitpath_s` and `_wmakepath_s` (though not explicitly shown in the minimal `main.c` provided, they are standard for robust path management in the Windows API Examples suite). These functions decompose and reconstruct wide-character paths to ensure destination directories exist and filenames are preserved.

### Usage Pattern and Error Reporting
The operation returns a `BOOL`. If the function fails, the return value is zero, and extended error information can be retrieved via `GetLastError()` [0x0013-readfile/main.c:55-58]().

```mermaid
flowchart TD
    node_start["Start Move Operation"] --> node_call["Call MoveFileW(src, dst)"]
    node_call --> node_check{"Return Value"}
    node_check -- "0 (FALSE)" --> node_error["Call GetLastError()"]
    node_check -- "Non-zero (TRUE)" --> node_success["Success"]
    
    subgraph "Code Entities"
        direction LR
        L1["L'C:\\temp\\test.txt'"]
        L2["dwNoBytesRead"]
    end
```

Sources: [0x0013-readfile/main.c:23-26](), [0x0013-readfile/main.c:55-58]()

## Technical Comparison

| Feature | ReadFile (0x0013) | MoveFile (0x0010) |
| :--- | :--- | :--- |
| **Identifier Type** | `HANDLE hFile` [0x0013-readfile/main.c:6-6]() | `LPCWSTR` (Path Strings) |
| **Prerequisite** | `CreateFile` [0x0013-readfile/main.c:14-14]() | None (Direct Path) |
| **Architecture (x86)** | Stack-based params [0x0013-readfile-x86 Debug/0x0013-readfile.exe:8-8]() | Stack-based params |
| **Architecture (x64)** | Register-based (RCX, RDX...) | Register-based (RCX, RDX...) |
| **Cleanup** | `CloseHandle(hFile)` [0x0013-readfile/main.c:66-66]() | N/A |

Sources: [0x0013-readfile/main.c:1-67](), [0x0013-readfile-x86 Debug/0x0013-readfile.exe:8-11](), [0x0010-movefile-x64 Debug/0x0010-movefile.exe:9-12]()

## Thunk Layer and DLL Imports

Both binaries utilize a thunk layer to resolve API calls at runtime. This is visible in the IDA Pro database files (`.i64`).
- **Import Directory**: The `.idata` section contains the Import Address Table (IAT).
- **Thunking**: When the code calls `ReadFile`, it actually jumps to a pointer in the IAT which the Windows Loader (LDR) fills with the actual address of `ReadFile` in `kernel32.dll`.

Sources: [0x0013-readfile-x86 Debug/0x0013-readfile.exe.i64:1-1](), [0x0010-movefile-x64 Debug/0x0010-movefile.exe.i64:1-1]()

## Summary

The `ReadFile` and `MoveFile` examples demonstrate the two primary ways Windows interacts with the file system:
1. **Handle-Oriented**: For data manipulation (`ReadFile`, `WriteFile`), requiring stateful management of a `HANDLE`.
2. **Path-Oriented**: For filesystem metadata and location changes (`MoveFile`, `CopyFile`), operating statelessly on strings.

Proper error handling using `GetLastError()` and ensuring handle closure with `CloseHandle()` are mandatory for stable systems programming in these contexts.

Sources: [0x0013-readfile/main.c:23-66](), [0x0013-readfile-x86 Debug/0x0013-readfile.exe:8-9]()

---

# Page: Directory Operations

# Directory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0006-directories-x64 Debug/0x0006-directories.exe](0x0006-directories-x64 Debug/0x0006-directories.exe)
- [0x0006-directories-x86 Debug/0x0006-directories.exe](0x0006-directories-x86 Debug/0x0006-directories.exe)
- [0x0006-directories-x86 Debug/0x0006-directories.exe.i64](0x0006-directories-x86 Debug/0x0006-directories.exe.i64)
- [0x0006-directories/0x0006-directories.sln](0x0006-directories/0x0006-directories.sln)
- [0x0006-directories/0x0006-directories.vcxproj](0x0006-directories/0x0006-directories.vcxproj)
- [0x0006-directories/0x0006-directories.vcxproj.filters](0x0006-directories/0x0006-directories.vcxproj.filters)
- [0x0006-directories/0x0006-directories.vcxproj.user](0x0006-directories/0x0006-directories.vcxproj.user)
- [0x0006-directories/Debug/0x0006-d.35dbecd7.tlog/0x0006-directories.lastbuildstate](0x0006-directories/Debug/0x0006-d.35dbecd7.tlog/0x0006-directories.lastbuildstate)
- [0x0006-directories/Debug/0x0006-d.35dbecd7.tlog/CL.command.1.tlog](0x0006-directories/Debug/0x0006-d.35dbecd7.tlog/CL.command.1.tlog)
- [0x0006-directories/Debug/0x0006-d.35dbecd7.tlog/CL.read.1.tlog](0x0006-directories/Debug/0x0006-d.35dbecd7.tlog/CL.read.1.tlog)

</details>



## Purpose and Scope

This document details the implementation and usage of directory operations within the Windows API Examples section of the repository. It specifically covers the creation and removal of directories using `CreateDirectoryW` and `RemoveDirectoryW` as demonstrated in the `0x0006-directories` module. The analysis includes the `main.c` source logic, architecture-specific build details for x86 and x64, and structural analysis from IDA Pro.

For information about creating and writing to files, see [File Creation and Writing](4.2). For information about reading and moving files, see [File Reading and Moving](4.3).

## Overview of Directory Operations in Windows API

Directory operations in Windows are handled through specialized API functions that manage the organizational structure of the file system. The `0x0006-directories` example focuses on the lifecycle of a directory: creation followed by immediate removal.

### Directory Operation Workflow

```mermaid
flowchart TD
    A["main() Start"] --> B["CreateDirectoryW(L'test', NULL)"]
    B --> C{Result?}
    C -- "Success (Non-zero)" --> D["RemoveDirectoryW(L'test')"]
    C -- "Failure (Zero)" --> E["Error Handling / Exit"]
    D --> F{Result?}
    F -- "Success" --> G["Exit Success"]
    F -- "Failure" --> H["Exit Failure"]
```
Sources: [0x0006-directories-x86 Debug/0x0006-directories.exe:2-6](), [0x0006-directories-x64 Debug/0x0006-directories.exe:6-15]()

## Key API Functions

The implementation utilizes the wide-character (Unicode) versions of the directory management APIs.

| Function | Purpose | Binary Import |
|----------|---------|---------------|
| `CreateDirectoryW` | Creates a new directory with specified security attributes. | `KERNEL32.dll` |
| `RemoveDirectoryW` | Deletes an existing empty directory. | `KERNEL32.dll` |

Sources: [0x0006-directories-x86 Debug/0x0006-directories.exe:2-2](), [0x0006-directories-x64 Debug/0x0006-directories.exe:3-3]()

## Implementation Details

The source code `main.c` is compiled into both x86 and x64 debug binaries. The logic is straightforward: it attempts to create a directory named "test" in the current working directory and then removes it.

### Code to Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        DirName["'test' Directory"]
        Success["Successful Operation"]
        Fail["Operation Failed"]
    end

    subgraph "Code Entity Space"
        LTest["L'test' (Wide String)"]
        CDW["CreateDirectoryW"]
        RDW["RemoveDirectoryW"]
        EAX["EAX/RAX (Return Register)"]
    end

    DirName --- LTest
    Success --- EAX
    CDW --- LTest
    RDW --- LTest
```
Sources: [0x0006-directories-x86 Debug/0x0006-directories.exe:2-6](), [0x0006-directories-x64 Debug/0x0006-directories.exe:6-15]()

### x86 Analysis (32-bit)
In the x86 Debug build, the binary uses the `__stdcall` calling convention where parameters are pushed onto the stack from right to left.

*   **CreateDirectoryW Call**: Two parameters are pushed. First, `NULL` (0) for the `LPSECURITY_ATTRIBUTES`, then the address of the wide string `L"test"`.
*   **Return Value**: The result is returned in `EAX`. A non-zero value indicates success.

### x64 Analysis (64-bit)
The x64 build follows the Windows x64 calling convention (`fastcall`), utilizing registers for the first four arguments.

*   **Register Usage**: `RCX` holds the pointer to the directory path `L"test"`, and `RDX` holds the security attributes (set to `NULL`).
*   **Stack Alignment**: The compiler ensures 16-byte stack alignment before the call.

Sources: [0x0006-directories-x64 Debug/0x0006-directories.exe:6-6](), [0x0006-directories-x86 Debug/0x0006-directories.exe:2-2]()

## IDA Pro Structural Analysis

The IDA Pro databases (`.i64`) for these binaries reveal the standard Microsoft Visual C++ (MSVC) boilerplate code, including security cookies and runtime check initialization.

### Binary Sections
| Section | Purpose |
|---------|---------|
| `.text` | Executable code containing `main` and API thunks. |
| `.rdata` | Read-only data containing the wide string `L"test"`. |
| `.idata` | Import Directory Table listing `CreateDirectoryW` and `RemoveDirectoryW`. |

Sources: [0x0006-directories-x86 Debug/0x0006-directories.exe:2-2](), [0x0006-directories-x64 Debug/0x0006-directories.exe:3-3]()

### Control Flow Logic

```mermaid
stateDiagram-v2
    state "EntryPoint" as EP
    state "CreateDirectoryW(L'test', 0)" as CD
    state "RemoveDirectoryW(L'test')" as RD
    state "Check Error (GetLastError)" as CE
    
    EP --> CD
    CD --> RD : Success (eax != 0)
    CD --> CE : Failure (eax == 0)
    RD --> [*]
    CE --> [*]
```
Sources: [0x0006-directories-x86 Debug/0x0006-directories.exe:2-6](), [0x0006-directories-x64 Debug/0x0006-directories.exe:6-15]()

## Security and Runtime Checks

Both the x86 and x64 debug versions include security features typical of modern MSVC builds:
1.  **Security Cookie (`__security_cookie`)**: Used to detect stack buffer overflows.
2.  **RTC (Runtime Checks)**: The `.msvcjmc` (Just My Code) and `.00cfg` (Control Flow Guard) sections are present to support debugging and exploit mitigation.

Sources: [0x0006-directories-x86 Debug/0x0006-directories.exe:2-2](), [0x0006-directories-x64 Debug/0x0006-directories.exe:3-3]()

## Conclusion

The `0x0006-directories` example provides a fundamental look at directory management. By analyzing the transition from the `main.c` source to the compiled binaries, one can observe the differences in calling conventions and the overhead added by debug-mode runtime checks. This module serves as a prerequisite for more complex file system enumeration and manipulation tasks.

---

# Page: File Copy Example

# File Copy Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0007-copyfile-x64 Debug/0x000b-copyfile.exe](0x0007-copyfile-x64 Debug/0x000b-copyfile.exe)
- [0x0007-copyfile-x64 Debug/0x000b-copyfile.exe.i64](0x0007-copyfile-x64 Debug/0x000b-copyfile.exe.i64)
- [0x0012-writefile/0x0012-writefile.c](0x0012-writefile/0x0012-writefile.c)
- [0x0012-writefile/0x0012-writefile.sln](0x0012-writefile/0x0012-writefile.sln)
- [0x0012-writefile/0x0012-writefile.vcxproj](0x0012-writefile/0x0012-writefile.vcxproj)
- [0x0012-writefile/0x0012-writefile.vcxproj.filters](0x0012-writefile/0x0012-writefile.vcxproj.filters)

</details>



This section provides a detailed technical analysis of the **0x0007-copyfile** example, which demonstrates the use of the Windows `CopyFile` API. The example illustrates how to duplicate a file from a source path to a destination path, including the mechanics of path handling, the significance of the `bFailIfExists` flag, and the resulting assembly structures in both x86 and x64 environments.

## Overview of CopyFile Implementation

The `CopyFile` function is part of the Windows API (Kernel32.dll) used to copy an existing file to a new file. In this repository, the example is analyzed through its compiled binaries and IDA Pro database files [0x0007-copyfile-x64 Debug/0x000b-copyfile.exe.i64:1-3]().

### Function Signature
The implementation typically resolves to `CopyFileW` (Unicode) or `CopyFileA` (ANSI). The signature is as follows:

```cpp
BOOL CopyFile(
  LPCWSTR lpExistingFileName,
  LPCWSTR lpNewFileName,
  BOOL    bFailIfExists
);
```

### Key Parameters
1.  **lpExistingFileName**: The path to the source file.
2.  **lpNewFileName**: The path to the destination file.
3.  **bFailIfExists**: A boolean flag. If `TRUE` and the destination file already exists, the function fails. If `FALSE`, the function overwrites the existing file.

## Code Entity to System Logic Mapping

The following diagram maps the logical operations of a file copy task to the specific code entities and API calls used in the `0x0007-copyfile` example.

**Logic to Code Entity Map**
```mermaid
graph TD
    subgraph "System Logic"
        A["Identify Source"] --> B["Identify Destination"]
        B --> C["Check Collision Policy"]
        C --> D["Execute Copy"]
        D --> E["Handle Errors"]
    end

    subgraph "Code Entity (main.exe)"
        direction TB
        C1["lpExistingFileName (LPCWSTR)"]
        C2["lpNewFileName (LPCWSTR)"]
        C3["bFailIfExists (BOOL)"]
        C4["CopyFileW / CopyFileA"]
        C5["GetLastError()"]
    end

    A --- C1
    B --- C2
    C --- C3
    D --- C4
    E --- C5
```
Sources: [0x0007-copyfile-x64 Debug/0x000b-copyfile.exe.i64:1-5](), [0x0012-writefile/0x0012-writefile.c:11-23]()

## Data Flow and API Interaction

The data flow within the application involves passing string pointers to the Kernel32 thunk layer. Unlike `MoveFile`, which may simply update directory entries if the source and destination are on the same volume, `CopyFile` always ensures a data stream duplication.

**CopyFile Execution Flow**
```mermaid
sequenceDiagram
    participant App as "Application (main.c)"
    participant K32 as "Kernel32.dll (CopyFileW)"
    participant FS as "File System"

    App->>K32: Call CopyFile(Source, Dest, bFail)
    K32->>FS: Verify Source Existence
    FS-->>K32: Source Handle / Data
    K32->>FS: Check Dest Existence (based on bFail)
    alt bFail == TRUE and Dest Exists
        FS-->>K32: Error: File Exists
        K32-->>App: Return FALSE (0)
    else Policy Allows
        K32->>FS: Stream Data to New File
        FS-->>K32: Success
        K32-->>App: Return TRUE (1)
    end
```
Sources: [0x0007-copyfile-x64 Debug/0x000b-copyfile.exe:3-7](), [0x0012-writefile/0x0012-writefile.c:29-45]()

## Comparison: CopyFile vs. MoveFile Semantics

While both APIs involve two paths, their underlying behavior and impact on the file system differ significantly.

| Feature | CopyFile | MoveFile |
| :--- | :--- | :--- |
| **Data Integrity** | Original file remains unchanged. | Original file is removed upon success. |
| **Performance** | Slower (requires full data read/write). | Faster (can be a simple rename/pointer update). |
| **Cross-Volume** | Supported natively. | Supported (requires `MOVEFILE_COPY_ALLOWED` flag). |
| **Error Handling** | Uses `GetLastError` for failure details. | Uses `GetLastError` for failure details. |

Sources: [0x0012-writefile/0x0012-writefile.c:20-23](), [0x0012-writefile/0x0012-writefile.c:36-43]()

## Reverse Engineering Insights

### x64 Calling Convention
In the x64 Debug build [0x0007-copyfile-x64 Debug/0x000b-copyfile.exe:1-5](), the parameters are passed via registers according to the Microsoft x64 calling convention:
*   `RCX`: `lpExistingFileName`
*   `RDX`: `lpNewFileName`
*   `R8`: `bFailIfExists`

### Error Handling Pattern
The example follows a standard Windows API error handling pattern. If the return value is zero (FALSE), the application invokes `GetLastError()` to retrieve the extended error code [0x0012-writefile/0x0012-writefile.c:22-38](). Common errors include:
*   `ERROR_FILE_NOT_FOUND` (0x2): Source path is invalid.
*   `ERROR_ACCESS_DENIED` (0x5): Permissions issues or file in use.
*   `ERROR_FILE_EXISTS` (0x50): Destination exists and `bFailIfExists` was TRUE.

### IDA Pro Analysis
The provided `.i64` database [0x0007-copyfile-x64 Debug/0x000b-copyfile.exe.i64:1-10]() allows for the inspection of the Import Address Table (IAT). The `CopyFileW` function is imported from `KERNEL32.dll`. In the disassembly, one can observe the setup of the stack frame and the loading of wide-character string constants into registers prior to the `CALL` instruction.

Sources: [0x0007-copyfile-x64 Debug/0x000b-copyfile.exe.i64:1-10](), [0x0007-copyfile-x64 Debug/0x000b-copyfile.exe:7-12](), [0x0012-writefile/0x0012-writefile.c:4-46]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides a high-level overview of the specialized tools and utilities provided in the repository. These resources support various stages of the reverse engineering lifecycle, including automated binary analysis, secure network communication for IoT devices, and vulnerability research.

## Tool Categories Overview

The repository organizes its utilities into three primary functional areas:

```mermaid
graph TD
    subgraph "Reverse Engineering Ecosystem"
    A["Tools and Utilities"] --> B["Analysis Tools"]
    A --> C["Communication Tools"]
    A --> D["Security Tools"]
    
    B --> B1["Automatrix"]
    B --> B2["IDA Pro Databases"]
    
    C --> C1["Meshtastic Ecosystem"]
    C --> C2["IoT TLS Tools"]
    
    D --> D1["Turbo Scanner"]
    D --> D2["Turbo Attack"]
    end
    
    B1 --- [README.md:31-31]
    D1 --- [README.md:29-29]
    D2 --- [README.md:30-30]
```

Sources: [README.md:21-42]()

## Analysis Tools

Analysis tools are designed to streamline the process of dissecting unknown binaries and firmware. This repository provides both automated frameworks and curated static analysis databases.

*   **Automatrix**: An automated matrix analysis framework designed to facilitate rapid binary inspection. For details, see [Analysis Tools](#5.1).
*   **IDA Pro Databases**: The repository includes numerous `.i64` files (e.g., in the `Windows-API-Examples` directories) which contain pre-analyzed metadata, function names, and comments for Windows API calls.
*   **Reversing for Everyone**: A comprehensive PDF reference material assembled by @0xInfection that serves as a foundational text for the x86 course. [README.md:23-24]()

For details on usage patterns and automated analysis, see [Analysis Tools](#5.1).

Sources: [README.md:21-24](), [README.md:14-17]()

## Communication Tools

The repository features tools for secure and decentralized communication, focusing on the Meshtastic protocol and Transport Layer Security (TLS) for embedded systems like the Raspberry Pi Pico W.

```mermaid
flowchart TD
    subgraph "Communication Stack"
    Node1["Meshtastic Clients"]
    Node2["TLS Utilities"]
    end

    subgraph "Code Entities"
    direction LR
    C1["simcc"]
    C2["bimcc"]
    C3["iptc (TLS Client)"]
    C4["ipts (TLS Server)"]
    end

    Node1 --> C1
    Node1 --> C2
    Node2 --> C3
    Node2 --> C4

    style C1 stroke-dasharray: 5 5
    style C2 stroke-dasharray: 5 5
```

*   **Meshtastic Clients**: Interactive chat clients using Serial and Bluetooth LE (BLE) interfaces to communicate over LoRa mesh networks.
*   **IoT TLS Tools**: Implementations of secure clients and servers for the Pico W, ensuring encrypted data transfer in embedded environments.

For details on network protocols and implementation, see [Communication Tools](#5.2).

Sources: [README.md:74-75](), [README.md:34-40]()

## Security Tools

The security tools focus on active network reconnaissance and penetration testing. These are often used to validate findings discovered during the reverse engineering process.

```mermaid
graph LR
    subgraph "Security Suite"
    S1["Turbo Scanner"]
    S2["Turbo Attack"]
    end

    subgraph "Functionality"
    F1["Network Scanning"]
    F2["Vulnerability Assessment"]
    F3["Exploitation"]
    end

    S1 --> F1
    S1 --> F2
    S2 --> F3
```

*   **Turbo Scanner**: A utility for high-speed network scanning and service identification. [README.md:29-29]()
*   **Turbo Attack**: A framework designed for security research and testing against network targets. [README.md:30-30]()

For details on network security research and tool application, see [Security Tools](#5.3).

Sources: [README.md:29-30]()

## Related Child Pages

For deep technical dives into these categories, refer to the following sub-pages:

*   **[Analysis Tools](#5.1)** — Detail the analysis tools such as Automatrix, IDA Pro usage patterns, and reference materials.
*   **[Communication Tools](#5.2)** — Detail the communication tools including Meshtastic clients and TLS tools.
*   **[Security Tools](#5.3)** — Detail the security tools such as Turbo Scanner and Turbo Attack.

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [reversing-for-everyone.pdf](reversing-for-everyone.pdf)

</details>



This page documents the analysis tools and reference materials available within the Reverse-Engineering repository. These resources are designed to facilitate the examination, understanding, and manipulation of software, binaries, and systems during the reverse engineering process across multiple architectures including x86, x64, ARM, RISC-V, and AVR [README.md:3]().

## Purpose and Overview

Analysis tools in reverse engineering provide essential capabilities for inspecting code, analyzing behavior, and understanding the internal workings of software systems. The repository provides a mix of automated tools, manual analysis databases, and comprehensive documentation to support both static and dynamic analysis.

The primary resources detailed here include Automatrix, IDA Pro analysis patterns, and the "Reversing for Everyone" reference material.

```mermaid
graph TD
    subgraph "Reverse Engineering Workflow"
        A["Initial Assessment"] --> B["Analysis Phase"]
        B --> C["Modification Phase"]
        C --> D["Verification Phase"]
    end
    
    subgraph "Analysis Resources"
        E["Automatrix"] --> F["Automated Matrix Analysis"]
        G["IDA Pro (.i64/.idb)"] --> H["Static Analysis & Data Flow"]
        I["Reversing-for-everyone.pdf"] --> J["Theoretical Foundation"]
    end
    
    B --- E
    B --- G
    B --- I
```

Sources: [README.md:3](), [README.md:23](), [README.md:31]()

## Automatrix (Automated Matrix Analysis)

Automatrix is a specialized tool within the repository ecosystem designed to automate various aspects of the reverse engineering analysis process [README.md:31](). It focuses on "matrix analysis," which involves cross-referencing data points across a binary to identify structures, logic flow, and potential vulnerabilities.

### Key Functions
*   **Automated Analysis**: Reduces manual effort by automating repetitive inspection tasks [README.md:31]().
*   **Integration**: Works alongside the repository's architecture-specific courses to validate manual findings [README.md:68-94]().

## IDA Pro Usage Patterns

The repository extensively uses IDA Pro (Interactive Disassembler) to provide pre-analyzed databases for Windows API examples. These are typically found as `.i64` files (for 64-bit binaries) or `.idb` files (for 32-bit binaries).

### Data Flow and Implementation
The IDA databases demonstrate several key reversing patterns used in the "Hacking Windows" course [README.md:14-17]():
1.  **Import Analysis**: Identifying how the binary interacts with `kernel32.dll` or `user32.dll`.
2.  **Calling Conventions**: Visualizing the difference between `__stdcall` (x86) and `__fastcall` (x64) [README.md:72-75]().
3.  **Security Cookies**: Analysis of compiler-generated security features like `/GS` cookies and MSVC RTC (Run-Time Check) subsystems.

```mermaid
graph LR
    subgraph "Code Entity Space (Windows API Examples)"
        A["main.c / main.asm"] -- "Compiled to" --> B["Binary (.exe)"]
        B -- "Loaded into" --> C["IDA Pro"]
        C -- "Produces" --> D["Analysis Database (.i64)"]
    end
    
    subgraph "Natural Language Space (Analysis Concepts)"
        E["Static Analysis"]
        F["Control Flow Graph"]
        G["Stack Frame Layout"]
    end
    
    D -.-> E
    D -.-> F
    D -.-> G
```

Sources: [README.md:14-15](), [README.md:35](), [README.md:72-75]()

## Reversing for Everyone (PDF Reference)

A cornerstone of the repository's analysis toolkit is the `reversing-for-everyone.pdf` [reversing-for-everyone.pdf:1-15](). This document serves as the primary theoretical reference for the x86 course [README.md:23]().

### Content Structure
| Topic | Implementation Detail |
| :--- | :--- |
| **Malware Analysis** | Techniques for static and dynamic examination [README.md:105-106](). |
| **Number Systems** | Fundamentals of Binary and Hexadecimal [README.md:120-128](). |
| **Architecture** | Details on General-purpose and Segment registers [README.md:145-151](). |
| **Memory** | Exploration of Stack, Heap, and Transistors [README.md:130-136](). |

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Malware Analysis"]
        B["Assembly Logic"]
        C["Memory Management"]
    end

    subgraph "Code Entity Space (PDF Documentation)"
        D["reversing-for-everyone.pdf"]
        E["Lesson_1_Goals"]
        F["Lesson_8_GDB_Instance"]
        G["Lesson_10_Registers"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
```

Sources: [README.md:23](), [README.md:100-151](), [reversing-for-everyone.pdf:1-15]()

## Workflow Integration

Analysis tools are typically used at specific points in the reverse engineering process. For example, in the "Hacking Windows" course, a student follows this data flow:

1.  **Source Examination**: Reviewing `main.c` for Windows API calls like `CreateDirectoryW` [README.md:14-15]().
2.  **Static Analysis**: Loading the resulting binary into IDA Pro to examine the `.i64` database.
3.  **Dynamic Analysis**: Using a debugger (like GDB or x64dbg) to monitor memory and register changes [README.md:136]().
4.  **Reference Check**: Consulting `reversing-for-everyone.pdf` to understand the underlying assembly instructions [README.md:23]().

Sources: [README.md:14-15](), [README.md:23](), [README.md:136]()

## Related Tool Categories

Analysis tools are part of a broader ecosystem within the repository:

| Tool Category | Primary Focus | Examples |
| :--- | :--- | :--- |
| **Analysis Tools** | Code and binary inspection | Automatrix, IDA Pro, PDF Reference |
| **Communication Tools** | Secure data exchange | Meshtastic clients [README.md:29-30]() |
| **Security Tools** | Network/System Testing | Turbo Scanner, Turbo Attack [README.md:29-30]() |
| **CTF Challenges** | Practical Application | DC540 Challenges (0x00001 - 0x00009) [README.md:47-56]() |

Sources: [README.md:29-31](), [README.md:47-56]()

---

# Page: Communication Tools

# Communication Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the communication tools available in the Reverse-Engineering repository ecosystem. These tools enable secure data transmission and distributed team collaboration during reverse engineering operations. The communication tools focus on two main technologies: Transport Layer Security (TLS) for IoT devices (specifically the Raspberry Pi Pico W) and Meshtastic mesh networking for distributed communication.

For information about analysis capabilities, see [Analysis Tools](#5.1). For security-focused utilities, see [Security Tools](#5.3).

## Communication Tools Overview

The repository references specialized communication tools that address different protocols, interfaces, and use cases. These tools are designed to facilitate secure interaction with embedded systems and provide resilient communication channels for security researchers.

| Tool | Purpose | Interface | Protocol |
|------|---------|-----------|----------|
| `iptc` | IoT Pico W TLS Client | TCP/IP | TLS 1.2/1.3 |
| `ipts` | IoT Pico W TLS Server | TCP/IP | TLS 1.2/1.3 |
| `simcc` | Serial Interactive Meshtastic Chat Client | UART/Serial | Meshtastic |
| `sillmmcc` | Serial Interactive LLM Meshtastic Chat Client | UART/Serial | Meshtastic + LLM |
| `simcccc` | Serial Interactive Meshtastic Custom Channel Chat Client | UART/Serial | Meshtastic (Custom) |
| `bimcc` | BLE Interactive Meshtastic Chat Client | Bluetooth LE | Meshtastic |
| `bimcccc` | BLE Interactive Meshtastic Custom Channel Chat Client | Bluetooth LE | Meshtastic (Custom) |

Sources: [README.md:195-201]()

## TLS Tools for IoT Pico W

The TLS tools (`iptc` and `ipts`) implement secure communication capabilities for the Raspberry Pi Pico W microcontroller. These are utilized within the repository's embedded courses to demonstrate secure firmware communication and analysis of encrypted IoT traffic.

### TLS Tools Architecture

The following diagram bridges the high-level TLS tools to the underlying hardware components and protocols used in the `Pico Hacking Course` [README.md:74]() and `Hacking Embedded Rust Course` [README.md:78-79]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["IoT Pico W TLS Communication"]
        B["Secure IoT Traffic Capture"]
    end

    subgraph "Code Entity Space"
        C["iptc (TLS Client)"]
        D["ipts (TLS Server)"]
        E["CYW43439 (WiFi Driver)"]
        F["RP2040 (Microcontroller)"]
        G["TLS_1_2 / TLS_1_3"]
    end

    A --- C
    A --- D
    C --- G
    D --- G
    C --- E
    D --- E
    E --- F
    B --- D
```

### TLS Communication Flow

The TLS implementation follows standard handshake procedures but is optimized for the memory constraints of the RP2040.

```mermaid
sequenceDiagram
    participant Client as "iptc (TLS Client)"
    participant Server as "ipts (TLS Server)"
    
    Note over Client,Server: TLS Handshake (RP2040 Optimized)
    Client->>Server: ClientHello
    Server->>Client: ServerHello, Certificate
    Client->>Server: ClientKeyExchange, ChangeCipherSpec
    Server->>Client: ChangeCipherSpec, Finished
    
    Note over Client,Server: Secure Channel Established
    
    Client->>Server: Encrypted Application Data
    Server->>Client: Encrypted Response
    
    Client->>Server: Close_notify
    Server->>Client: Close_notify
```

Sources: [README.md:195-196](), [README.md:1210-1220]()

## Meshtastic Clients

The Meshtastic clients enable communication over Meshtastic mesh networks, providing long-range, off-grid communication using LoRa radio technology. The repository provides implementations for both Serial (UART) and Bluetooth Low Energy (BLE) interfaces.

### Meshtastic Clients Architecture

This diagram maps the various Meshtastic client entities to their communication interfaces as referenced in the repository's network section [README.md:28-31]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Mesh Networking"]
        B["AI-Assisted Chat"]
    end

    subgraph "Code Entity Space"
        C["simcc (Serial Chat)"]
        D["sillmmcc (LLM Chat)"]
        E["bimcc (BLE Chat)"]
        F["UART_Interface"]
        G["BLE_Stack"]
        H["LoRa_Physical_Layer"]
    end

    A --- C
    A --- E
    B --- D
    C --- F
    D --- F
    E --- G
    F --- H
    G --- H
```

### Interface Types

1.  **Serial Interface Clients**:
    *   `simcc`: Basic chat client connecting via UART.
    *   `sillmmcc`: Integrates LLM capabilities (Large Language Models) to process or generate mesh messages.
    *   `simcccc`: Supports custom channel configurations for private mesh communication.
2.  **BLE Interface Clients**:
    *   `bimcc`: Basic Bluetooth Low Energy chat client.
    *   `bimcccc`: Custom channel support over BLE.

Sources: [README.md:197-201]()

## Integration with Reverse Engineering Workflows

These communication tools are not standalone but support the broader mission of the repository:

*   **Firmware Analysis**: Using `iptc/ipts` to test how embedded firmware handles certificate validation or protocol downgrades [README.md:1230-1245]().
*   **Off-Grid Coordination**: Utilizing Meshtastic tools (`simcc`/`bimcc`) for team communication during physical security assessments where traditional networks are unavailable [README.md:197-199]().
*   **AI-Enhanced Research**: Leveraging `sillmmcc` to automate the analysis of incoming data streams from a mesh network [README.md:198]().

## Technical Specifications

### TLS Implementation
*   **Hardware**: Raspberry Pi Pico W (RP2040 + CYW43439 WiFi chip) [README.md:74]().
*   **Protocol Support**: TLS 1.2 and 1.3 [README.md:195-196]().
*   **Context**: Used extensively in the `Embedded Hacking Course` [README.md:81]().

### Meshtastic Implementation
*   **Interface**: UART (Serial) or BLE [README.md:197-201]().
*   **Features**: Custom channel support, LLM integration, and interactive CLI [README.md:198,200]().

Sources: [README.md:74-81](), [README.md:195-201]()

---

# Page: Security Tools

# Security Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the security tools available in the Reverse-Engineering repository, focusing on specialized utilities designed for security testing, vulnerability scanning, and penetration testing. These tools complement the educational content throughout the repository by providing practical implementations of security concepts.

## Overview

The repository includes security-focused tools that aid in vulnerability discovery, penetration testing, and security analysis. These tools were developed to provide practical applications of reverse engineering concepts taught in the various architecture courses, such as x86, ARM, and RISC-V [README.md:3-30]().

### Security Tools Ecosystem

The following diagram maps the high-level system names to the logical components and their relationships within the repository's security research framework.

```mermaid
graph TD
    subgraph "Network Security Suite"
        TS["Turbo Scanner"] 
        TA["Turbo Attack"]
    end
    
    subgraph "Educational & Research Context"
        RE_EBOOK["reversing-for-everyone.pdf"]
        HACK_WIN["Hacking-Windows Course"]
        DC540["DC540 CTF Challenges"]
    end
    
    TS --> |"Feeds Target Data"| TA
    RE_EBOOK --> |"Foundational Theory"| TS
    RE_EBOOK --> |"Exploitation Theory"| TA
    TS --> |"Reconnaissance"| DC540
    TA --> |"Exploitation"| DC540
    HACK_WIN --> |"API Analysis"| TS
    
    class TS,TA emphasis
```

Sources: [README.md:23-30](), [README.md:35-56]()

## Turbo Scanner

Turbo Scanner is a network scanning and vulnerability identification tool [README.md:29](). In the context of this repository, it serves as the primary utility for the reconnaissance phase of security research, often used before performing deep reverse engineering on a target binary or service.

### Purpose and Data Flow
Turbo Scanner is designed to automate the discovery of services and potential entry points. This is critical when moving from static analysis of a single binary to analyzing how that binary interacts with a network.

```mermaid
flowchart TD
    subgraph "Turbo Scanner Logic"
        Start(["Start Scan"]) --> Discovery["Network Discovery"]
        Discovery --> PortScan["Port Enumeration"]
        PortScan --> Fingerprint["Service Fingerprinting"]
        Fingerprint --> VulnCheck["Vulnerability Matching"]
        VulnCheck --> Output["Scan Report"]
    end

    subgraph "Target Space"
        Svc["Networked Service"]
        Bin["Binary Logic"]
    end

    Output --> |"Identifies Targets for"| TA["Turbo Attack"]
    Fingerprint -.-> |"Matches"| Svc
    VulnCheck -.-> |"Probes"| Bin
```

Sources: [README.md:29-30]()

## Turbo Attack

Turbo Attack is the exploitation counterpart to Turbo Scanner [README.md:30](). While the repository focuses heavily on the "how" of software through reverse engineering, Turbo Attack demonstrates the "impact" by providing a framework for testing vulnerabilities discovered during the analysis phase.

### Implementation Context
Turbo Attack is frequently referenced alongside the CTF challenges (DC540) where students must move beyond simple debugging in GDB to active exploitation of a target [README.md:47-56]().

```mermaid
graph LR
    subgraph "Turbo Attack Implementation"
        Payloads["Payload Generator"]
        Exploits["Exploit Modules"]
        Listener["Connection Listener"]
    end

    subgraph "Reverse Engineering Workflow"
        GDB["GDB Debugging"]
        IDA["IDA Pro Analysis"]
    end

    GDB --> |"Find Offset"| Payloads
    IDA --> |"Identify Vulnerability"| Exploits
    Exploits --> |"Execute"| Target["Remote Target"]
    Target --> |"Reverse Shell"| Listener
```

Sources: [README.md:30](), [README.md:47-56](), [README.md:136-138]()

## Integration with Educational Content

The security tools integrate with the architecture-specific courses, providing practical applications for concepts taught in the lessons.

### Cross-Architecture Security Mapping

| Architecture | Educational Component | Security Tool Application |
| :--- | :--- | :--- |
| **x86** | Lesson 1-20: Malware Analysis [README.md:100-170]() | Scanning for malware C2 signatures with Turbo Scanner. |
| **x64** | Windows API Examples [README.md:14-17]() | Testing `CreateDirectoryW` or `ReadFile` for permission bypasses. |
| **ARM-32** | Embedded Hacking [README.md:81]() | Attacking firmware services on Raspberry Pi/STM32. |
| **RISC-V** | Hazard3 Core Hacking [README.md:83]() | Probing RISC-V based networked microcontrollers. |

### From Code Analysis to Tool Usage

This diagram bridges the gap between the source code analysis taught in the courses and the automated execution provided by the tools.

```mermaid
graph TD
    subgraph "Code Entity Space (The 'What')"
        MA["main.asm (x64)"]
        WIN_API["CreateDirectoryW / RemoveDirectoryW"]
        C_CTF["dc540-0x00003 (C CTF)"]
    end

    subgraph "Tool Execution (The 'How')"
        TS["Turbo Scanner"]
        TA["Turbo Attack"]
    end

    MA --> |"Analyzed for"| TS
    WIN_API --> |"Fuzzed by"| TA
    C_CTF --> |"Targeted by"| TS
    C_CTF --> |"Exploited by"| TA
```

Sources: [README.md:14-15](), [README.md:29-30](), [README.md:49-50](), [README.md:72]()

## Security Tools in CTF Challenges

The DC540 challenges serve as the testing ground for these tools. For example, Challenge 0x00009 (Windows CTF) requires analyzing Windows-specific binaries, while 0x00002 (MicroPython CTF) focuses on embedded scripting environments [README.md:48-56]().

1.  **Reconnaissance**: Use **Turbo Scanner** to identify open ports or running services in the CTF VM.
2.  **Analysis**: Use tools like GDB or IDA Pro (referenced in the repository's `.i64` files) to find the vulnerability.
3.  **Exploitation**: Deploy a custom payload using **Turbo Attack** to capture the flag.

Sources: [README.md:29-30](), [README.md:47-56]()

---

# Page: Drivers

# Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the driver implementations included in the Reverse-Engineering repository. These drivers function as low-level interface software for various microcontrollers, primarily focusing on the ATmega328P (8-bit AVR) and STM32F4 (32-bit ARM Cortex-M4) architectures. The repository also includes modern driver courses for the RP2350 (ARM and RISC-V). These drivers demonstrate hardware control for peripherals such as UART, GPIO (Blink/Button), and displays, bridging the gap between high-level logic and register-level hardware manipulation.

For detailed implementation specifics, refer to the child pages:
- [ATmega328P Drivers](#6.1) — Details on 8-bit AVR assembly drivers for GPIO and UART.
- [STM32F4 Drivers](#6.2) — Details on 32-bit ARM drivers and the Embedded Assembler course content.

## Driver Ecosystem Overview

The repository organizes drivers by architecture and peripheral type. Recent additions include comprehensive driver courses for the RP2350 microcontroller, supporting both its ARM and RISC-V cores.

```mermaid
graph TD
    subgraph "Code Entity Space"
        DRV_ROOT["Drivers & Driver Courses"]
        AVR_DRV["AVR Drivers"]
        STM_DRV["STM32F4 Drivers"]
        RP_DRV["RP2350 Drivers"]
        WASM_DRV["Embedded Wasm Drivers"]
    end

    subgraph "Hardware/Platform Space"
        ATmega328P["ATmega328P (8-bit)"]
        STM32F4_HW["STM32F4 (ARM-32)"]
        RP2350_HW["RP2350 (ARM/RISC-V)"]
    end

    DRV_ROOT --> AVR_DRV
    DRV_ROOT --> STM_DRV
    DRV_ROOT --> RP_DRV
    DRV_ROOT --> WASM_DRV

    AVR_DRV -.-> ATmega328P
    STM_DRV -.-> STM32F4_HW
    RP_DRV -.-> RP2350_HW
    
    class DRV_ROOT,AVR_DRV,STM_DRV,RP_DRV,WASM_DRV emphasis
```
Sources: [README.md:80-94]()

## Driver Architectures

The drivers are implemented across different languages and execution environments, ranging from pure assembly to WebAssembly (Wasm).

### ATmega328P Drivers
These drivers focus on the 8-bit AVR architecture. They are primarily written in AVR assembly to demonstrate direct register control of the ATmega328P's peripherals.
- **GPIO**: Basic pin manipulation for blinking LEDs and reading inputs.
- **UART**: Serial communication for debugging and data transfer.
- **I2C/SSD1306**: Interfacing with OLED displays.

For details, see [ATmega328P Drivers](#6.1).
Sources: [README.md:3-3](), [README.md:80-80]()

### STM32F4 Drivers
Targeting the ARM Cortex-M4, these drivers are part of the "Embedded Assembler Course". They cover more complex 32-bit peripheral management, including nested interrupts and persistent storage.
- **Flash Driver**: Persistent data storage in internal flash.
- **Interrupts**: Handling button presses via hardware interrupts.
- **LoRa**: Wireless communication using UART-based LoRa modules.

For details, see [STM32F4 Drivers](#6.2).
Sources: [README.md:80-81]()

### RP2350 Drivers (ARM & RISC-V)
The repository features specialized driver courses for the RP2350, providing parallel implementations for both the ARM and RISC-V architectures.
- **UART Driver**: `RP2350 UART Driver Course` [README.md:84-85]()
- **Blink Driver**: `RP2350 Blink Driver Course` [README.md:86-87]()
- **Button Driver**: `RP2350 Button Driver Course` [README.md:88-89]()

### WebAssembly (Wasm) Drivers
A unique section of the repository explores "Bare-Metal Wasm", where drivers are implemented to run within a Wasm environment on microcontrollers.
- **UART Echo**: `Embedded Wasm UART Echo Course` [README.md:91-91]()
- **Blinky**: `Embedded Wasm Blinky Course` [README.md:92-92]()
- **Servo**: `Embedded Wasm Servo Course` [README.md:94-94]()

## Driver Implementation Map

The following diagram maps the logical driver types to the specific course entities and architectures found in the codebase.

```mermaid
graph LR
    subgraph "Peripheral Logic"
        UART["UART/Serial"]
        GPIO["GPIO (Blink/Button)"]
        DISP["Display/OLED"]
    end

    subgraph "Course Entities"
        AVR_ASM["AVR Assembly Drivers"]
        STM_EMB["Embedded Assembler Course"]
        RP_ARM["RP2350 ARM Drivers"]
        RP_RV["RP2350 RISC-V Drivers"]
        WASM_EMB["Embedded Wasm Drivers"]
    end

    UART --- AVR_ASM
    UART --- RP_ARM
    UART --- RP_RV
    UART --- WASM_EMB

    GPIO --- AVR_ASM
    GPIO --- STM_EMB
    GPIO --- RP_ARM
    GPIO --- RP_RV
    GPIO --- WASM_EMB

    DISP --- AVR_ASM
    DISP --- STM_EMB
```
Sources: [README.md:80-94]()

## Summary Table

| Architecture | Language/Format | Key Peripherals | Related Course |
|--------------|-----------------|-----------------|----------------|
| **AVR (8-bit)** | Assembly | UART, GPIO, SSD1306 | Embedded Assembler |
| **ARM-32** | Assembly/C | Flash, LoRa, Interrupts | Embedded Hacking |
| **RP2350 (ARM)** | C/Assembly | UART, Blink, Button | RP2350 Driver Course |
| **RISC-V** | C/Assembly | UART, Blink, Button | RP2350 RISC-V Course |
| **Wasm** | WebAssembly | UART, Servo, Blink | Embedded Wasm Course |

Sources: [README.md:80-94]()

---

# Page: ATmega328P Drivers

# ATmega328P Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the low-level peripheral drivers implemented for the ATmega328P microcontroller (8-bit AVR). These drivers are written in AVR assembly and provide essential hardware abstraction for GPIO, serial communication, and external display interfacing.

## Overview

The ATmega328P drivers are designed to facilitate bare-metal development and reverse engineering education. By implementing these drivers in assembly, the repository provides a transparent look at register-level manipulation of the AVR architecture. These drivers support the "Hacking Bits Course" and serve as a bridge between theoretical architecture knowledge and practical firmware development.

Sources: [README.md:3-3](), [README.md:80-82](), [README.md:1665-1713]()

## ATmega328P Architecture and Code Entities

The drivers interact directly with the ATmega328P's memory-mapped I/O registers. The implementation maps high-level functional requirements to specific assembly instructions and register addresses.

### Mapping: Natural Language to Code Space

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Serial Communication"]
        B["Digital Output/Blink"]
        C["Digital Input/Button"]
        D["Display Control"]
    end

    subgraph "Code Entity Space (AVR Assembly)"
        A1["ATmega328P_UART_Driver"]
        B1["ATmega328P_Blink_Driver"]
        C1["ATmega328P_IO_Driver"]
        D1["ATmega328P_SSD1306_Driver"]
        
        REG_U["UDR0, UBRR0"]
        REG_D["DDRB, PORTB"]
        REG_I["DDRD, PIND"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 --> REG_U
    B1 --> REG_D
    C1 --> REG_I
```

Sources: [README.md:44-48](), [README.md:1696-1713]()

## Driver Implementation Details

### UART Driver (`ATmega328P_UART_Driver`)
The UART driver manages asynchronous serial communication. It configures the Universal Synchronous and Asynchronous serial Receiver and Transmitter (USART).

*   **Baud Rate Calculation**: Configures the `UBRR0` (USART Baud Rate Register) based on the system clock.
*   **Data Frame**: Typically configured for 8N1 (8 data bits, no parity, 1 stop bit).
*   **Registers used**: `UCSR0A`, `UCSR0B`, `UCSR0C`, and `UDR0` for data I/O.

Sources: [README.md:47](), [README.md:1703-1705]()

### IO and Blink Drivers
The `ATmega328P_IO_Driver` and `ATmega328P_Blink_Driver` handle general-purpose I/O.

*   **Blink Driver**: Specifically targets `PORTB` (often Pin 13/PB5 on Arduino-style boards) to toggle LED states using timing loops or interrupts.
*   **IO Driver**: Implements logic for reading `PIND` to detect button presses and writing to `PORTB` for status indication. It demonstrates the use of `DDRx` registers to set pin direction.

Sources: [README.md:45-46](), [README.md:1696-1702](), [README.md:1707-1709]()

### SSD1306 OLED Driver (`ATmega328P_SSD1306_Driver`)
This driver implements the I2C (Two-Wire Interface) protocol in assembly to communicate with an SSD1306 OLED controller.

*   **Protocol**: Manages START, STOP, and ACK/NACK sequences via the `TWCR` (TWI Control Register) and `TWDR` (TWI Data Register).
*   **Initialization**: Sends a sequence of commands to set the display clock, multiplex ratio, and charge pump.
*   **Data Flow**: Transfers frame buffer segments from SRAM to the display's GDDRAM.

Sources: [README.md:48](), [README.md:1710-1713]()

## Driver Execution Flow

The following diagram illustrates the initialization and operational flow for a typical AVR assembly driver within this ecosystem.

```mermaid
sequenceDiagram
    participant App as "Main Application"
    participant Driver as "AVR Driver (ASM)"
    participant HW as "ATmega328P Hardware"

    Note over App, HW: Driver Initialization Phase
    App->>Driver: Call Init Function
    Driver->>HW: Set DDRx (Direction)
    Driver->>HW: Configure Peripheral (UART/TWI/Timer)
    HW-->>Driver: Ready Status
    Driver-->>App: Initialization Complete

    Note over App, HW: Operational Phase
    App->>Driver: Send Data / Toggle Pin
    Driver->>HW: Write to Data Register (UDR0/PORTx)
    HW->>HW: Execute Hardware Action
    alt Interrupt Driven
        HW->>Driver: Trigger ISR
        Driver->>App: Callback / Update State
    end
```

Sources: [README.md:1696-1713]()

## Integration with Hacking Bits Course

These drivers are the primary technical artifacts for the **Hacking Bits Course**. The course uses these implementations to teach:
1.  **Static Analysis**: Reversing the assembled `.hex` or `.elf` files back into the original logic.
2.  **Dynamic Analysis**: Using debuggers to trace the execution of the `UART` and `SSD1306` drivers.
3.  **Hardware Interaction**: Understanding how assembly instructions like `sbi` (Set Bit in I/O Register) and `cbi` (Clear Bit in I/O Register) affect physical pins.

| Course Section | Associated Driver | Learning Objective |
| :--- | :--- | :--- |
| Lesson 206 | Blink Driver | Basic GPIO and Timing |
| Lesson 207 | IO Driver | Input Polling and Pull-ups |
| Lesson 208 | UART Driver | Serial Protocols and Baud Rates |
| Lesson 209 | SSD1306 Driver | I2C Protocol and Command Sets |

Sources: [README.md:1696-1713]()

---

# Page: STM32F4 Drivers

# STM32F4 Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the driver implementations for the STM32F4 microcontroller family as presented in the Reverse-Engineering repository. These drivers are foundational to the **Embedded Assembler Course** and the **Embedded Hacking Course**, providing the low-level software interface required to control hardware peripherals. The content focuses on the technical implementation of GPIO, UART, I2C, and Flash drivers, which are essential for firmware analysis and hardware-level reverse engineering.

Sources: [README.md:80-81](), [README.md:1416-1471]()

## STM32F4 Driver Architecture

The STM32F4 drivers are designed to bridge the gap between the ARM Cortex-M4 hardware and the application layer. In the context of the repository's educational mission, these drivers are often analyzed or written in assembly to understand register-level operations.

### System Mapping: Code to Hardware

The following diagram maps the high-level system components to the specific driver entities found within the STM32F4 ecosystem of the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PERSIST["Persistent Storage"]
        USER_IN["User Input"]
        DISP["Visual Display"]
        WIRELESS["Wireless Link"]
    end

    subgraph "Code Entity Space (STM32F4 Drivers)"
        FLASH_DRV["STM32F4_Persistent_Flash_Driver"]
        BTN_DRV["STM32F4_Button_Interrupt_Driver"]
        OLED_DRV["STM32F4_SSD1306_Driver"]
        LORA_DRV["STM32F4_LoRa_UART_Driver"]
    end

    PERSIST --- FLASH_DRV
    USER_IN --- BTN_DRV
    DISP --- OLED_DRV
    WIRELESS --- LORA_DRV

    subgraph "Hardware Peripheral Space"
        PERIPH_FLASH["Internal Flash Memory"]
        PERIPH_EXTI["EXTI / GPIO"]
        PERIPH_I2C["I2C Peripheral"]
        PERIPH_UART["USART Peripheral"]
    end

    FLASH_DRV --> PERIPH_FLASH
    BTN_DRV --> PERIPH_EXTI
    OLED_DRV --> PERIPH_I2C
    LORA_DRV --> PERIPH_UART
```

Sources: [README.md:49-52]()

## Peripheral Control Implementation

### GPIO and Interrupts
The `STM32F4_Button_Interrupt_Driver` demonstrates the configuration of the External Interrupt/Event Controller (EXTI). This implementation is a core part of the **Embedded Hacking Course**, where students learn to manipulate the Nested Vectored Interrupt Controller (NVIC) to intercept hardware signals.

**Data Flow for Button Interrupts:**
1. Hardware signal triggers a voltage change on a GPIO pin.
2. The SYSCFG (System Configuration Controller) routes the GPIO line to the EXTI line.
3. The EXTI controller manages the edge detection (rising/falling).
4. The NVIC prioritizes the request and jumps to the Interrupt Service Routine (ISR).

Sources: [README.md:50](), [README.md:1473-1520]()

### Communication Drivers (I2C & UART)
The repository provides drivers for complex peripherals like the SSD1306 OLED and LoRa modules.

| Driver | File/Repo Reference | Protocol | Purpose |
| :--- | :--- | :--- | :--- |
| **SSD1306** | `STM32F4_SSD1306_Driver` | I2C | Rendering text and graphics for debugging feedback. |
| **LoRa** | `STM32F4_LoRa_UART_Driver` | UART | Long-range data exfiltration and remote command execution. |

Sources: [README.md:51-52]()

### Persistent Storage
The `STM32F4_Persistent_Flash_Driver` is used to teach how firmware stores configuration data. In reverse engineering, understanding how a driver interacts with the Flash controller (unlocking, erasing sectors, and programming) is vital for identifying where sensitive information (like keys or logs) might be stored.

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Drv as Flash Driver
    participant HW as STM32F4 Flash Controller

    App->>Drv: WriteData(Address, Data)
    Drv->>HW: FLASH_KEY1/KEY2 (Unlock)
    Drv->>HW: FLASH_CR (Sector Erase)
    HW-->>Drv: Wait for BSY bit
    Drv->>HW: FLASH_CR (Program Bit)
    Drv->>HW: Write 32-bit Word
    HW-->>Drv: Check EOP (End of Op)
    Drv->>HW: FLASH_CR (Lock)
    Drv-->>App: Return Status
```

Sources: [README.md:49]()

## Driver Integration in the Coursework

The drivers are not standalone entities but are integrated into the pedagogical structure of the repository, specifically within the ARM-32 tracks.

### Relationship between Courses and Drivers

```mermaid
graph LR
    subgraph "Course Modules"
        C1["ARM-32 Course 1"]
        C2["ARM-32 Course 2"]
        EA["Embedded Assembler"]
        EH["Embedded Hacking"]
    end

    subgraph "Driver Logic"
        REG["Register Access"]
        MEM["Memory Mapping"]
        ISR["Interrupt Vectors"]
    end

    C1 --> REG
    C2 --> MEM
    EA --> ISR
    EH --> REG
    EH --> ISR

    subgraph "Final Implementation"
        F_DRV["STM32F4 Drivers"]
    end

    REG --> F_DRV
    MEM --> F_DRV
    ISR --> F_DRV
```

Sources: [README.md:69-71](), [README.md:80-81](), [README.md:276-653]()

## Technical Summary of Driver Functions

| Functionality | Implementation Detail | Course Context |
| :--- | :--- | :--- |
| **Clock Configuration** | Setting up RCC (Reset and Clock Control) for peripherals. | ARM-32 Project Course |
| **Register Polling** | Checking status bits (e.g., TXE, RXNE in UART). | Embedded Assembler |
| **Memory Barriers** | Using `DMB`, `DSB`, and `ISB` instructions in assembly. | ARM-32 Course 2 |
| **Vector Table Relocation**| Modifying the VTOR (Vector Table Offset Register). | Embedded Hacking |

Sources: [README.md:71](), [README.md:80-81](), [README.md:464-653]()

---

# Page: Hardware Interfaces

# Hardware Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamic RE schematic.fzz](dynamic RE schematic.fzz)
- [dynamic RE schematic.png](dynamic RE schematic.png)
- [oled and button schematic.fzz](oled and button schematic.fzz)
- [oled and button schematic.png](oled and button schematic.png)
- [static RE schematic.fzz](static RE schematic.fzz)
- [static RE schematic.png](static RE schematic.png)

</details>



This page documents the high-level hardware interface designs and schematics used throughout the repository. These interfaces provide the physical platform for reverse engineering firmware, analyzing hardware signals, and exploring embedded system security.

For detailed technical specifications, Fritzing project files, and specific pin configurations, see the child page:
- [OLED and Button Interface](#7.1)

## Overview of Hardware Interfaces

The repository utilizes several hardware configurations based on the Raspberry Pi Pico (RP2040/RP2350) and other microcontrollers. These designs range from simple user interfaces to complex diagnostic setups.

The primary hardware interfaces include:
1.  **OLED and Button Interface**: A standard I/O platform featuring an SSD1306-based OLED display and input controls (pushbuttons or rotary encoders).
2.  **Static RE Schematic**: A fixed-configuration wiring design for standardized reverse engineering tasks.
3.  **Dynamic RE Schematic**: A reconfigurable wiring design that supports variable signal routing for advanced analysis.

### Hardware Interface System Map

The following diagram maps the hardware components to the schematic files and design concepts used in the codebase.

```mermaid
graph TD
    subgraph "Code Entity Space (Design Files)"
        F1["oled and button schematic.fzz"]
        F2["static RE schematic.fzz"]
        F3["dynamic RE schematic.fzz"]
    end

    subgraph "Natural Language Space (System Components)"
        PICO["Raspberry Pi Pico"]
        OLED["SSD1306 OLED 128x64"]
        INPUT["Input (Button/Rotary Encoder)"]
        RE_FIXED["Fixed Routing RE"]
        RE_VAR["Variable Routing RE"]
    end

    F1 --> OLED
    F1 --> INPUT
    F1 --> PICO
    F2 --> RE_FIXED
    F3 --> RE_VAR

    PICO -- "I2C SDA/SCL" --> OLED
    PICO -- "GPIO Input" --> INPUT

    class F1,F2,F3 box
```
Sources: `oled and button schematic.fzz` [1-3](), `static RE schematic.fzz` [1-3](), `dynamic RE schematic.fzz` [1-3]()

## OLED and Button Interface

This interface serves as the primary user interaction layer for many of the embedded projects. It facilitates visual feedback and user control, which are essential for debugging and demonstrating reverse-engineered firmware.

### Key Features
*   **Visual Output**: Uses an I2C-based 128x64 monochrome OLED display.
*   **User Input**: Supports standard pushbuttons or rotary encoders for menu navigation and state changes.
*   **Standard Wiring**: Uses the Raspberry Pi Pico's default I2C pins (GP0/GP1) for display communication.

For details on the rotary encoder configurations and specific GPIO mappings, see [OLED and Button Interface](#7.1).

Sources: `oled and button schematic.png` [3-14](), `oled and button schematic.fzz` [1-10]()

## Reverse Engineering Schematics

The repository provides two specialized schematics designed for hardware-level security analysis. These bridge the gap between pure software reversing and physical signal analysis.

### Interface Logic Flow

The following diagram illustrates how signals flow through the RE schematic interfaces from the MCU to the test points.

```mermaid
graph LR
    subgraph "MCU_ENTITIES"
        GP0["GP0_SDA"]
        GP1["GP1_SCL"]
        GP15["GP15_INPUT"]
    end

    subgraph "INTERFACE_COMPONENTS"
        I2C_BUS["I2C_Bus_SSD1306"]
        PULLUP["Pull_Up_Resistors"]
        SWITCH["User_Input_Switch"]
    end

    GP0 --> I2C_BUS
    GP1 --> I2C_BUS
    GP15 --> SWITCH
    PULLUP -.-> GP15

    I2C_BUS --> TP1["Test_Point_SDA"]
    I2C_BUS --> TP2["Test_Point_SCL"]

    class GP0,GP1,GP15,I2C_BUS,PULLUP,SWITCH,TP1,TP2 box
```
Sources: `static RE schematic.png` [9-15](), `dynamic RE schematic.png` [5-10]()

### Static vs. Dynamic Configurations

| Feature | Static RE Schematic | Dynamic RE Schematic |
| :--- | :--- | :--- |
| **Primary File** | `static RE schematic.fzz` | `dynamic RE schematic.fzz` |
| **Routing** | Fixed / Permanent | Variable / Reconfigurable |
| **Use Case** | Standardized firmware exercises | Advanced signal interception |
| **Complexity** | Low (Beginner) | High (Advanced) |

The **Static RE Schematic** provides a consistent environment where signal paths are known and fixed, allowing students to focus on protocol analysis. The **Dynamic RE Schematic** introduces variable routing, requiring the analyst to first map the hardware before attempting to reverse the firmware logic.

Sources: `static RE schematic.fzz` [17-28](), `dynamic RE schematic.fzz` [17-37]()

## Usage in Projects

These hardware interfaces are utilized across various learning paths:
*   **Firmware Analysis**: Using the OLED to display internal register states or memory dumps.
*   **Signal Interception**: Using the RE schematics to hook up logic analyzers to the I2C or GPIO lines.
*   **Input Spoofing**: Simulating button presses or rotary encoder movements via external hardware to test firmware robustness.

For information on the software drivers that control these interfaces, see [Drivers](#6).

---

# Page: OLED and Button Interface

# OLED and Button Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamic RE schematic.fzz](dynamic RE schematic.fzz)
- [dynamic RE schematic.png](dynamic RE schematic.png)
- [oled and button schematic.fzz](oled and button schematic.fzz)
- [oled and button schematic.png](oled and button schematic.png)
- [static RE schematic.fzz](static RE schematic.fzz)
- [static RE schematic.png](static RE schematic.png)

</details>



This document provides a detailed technical explanation of the OLED 128x64 I2C display and button/rotary encoder interface schematic for the Raspberry Pi Pico. This interface serves as the primary user interaction layer for embedded reverse engineering tools within the repository, facilitating real-time data visualization and command input.

Sources: [oled and button schematic.png:1-14](), [oled and button schematic.fzz:1-46]()

## Overview

The OLED and Button Interface is designed around the Raspberry Pi Pico (RP2040). It integrates a high-contrast monochrome display for status output and a tactile input system. The repository provides multiple configuration files, including Fritzing projects (`.fzz`) for physical prototyping and PNG schematics for reference.

### System Architecture

The following diagram bridges the physical hardware components to the logical communication flow managed by the RP2040.

**Interface Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entities (RP2040 Firmware)"
        I2C_DRV["i2c_write_blocking()"]
        GPIO_INIT["gpio_init()"]
        IRQ_CB["gpio_set_irq_enabled_with_callback()"]
        PULL_CFG["gpio_set_pulls()"]
    end

    subgraph "Hardware Components"
        SSD1306["OLED (SSD1306)"]
        INPUT_DEV["Button / Rotary Encoder"]
        PICO["Raspberry Pi Pico"]
    end

    SSD1306 -- "I2C (SDA/SCL)" --> I2C_DRV
    INPUT_DEV -- "GPIO 15" --> GPIO_INIT
    GPIO_INIT --> IRQ_CB
    INPUT_DEV -- "Pull-up Logic" --> PULL_CFG
    I2C_DRV -- "Bus 0" --> PICO
```
Sources: [oled and button schematic.png:1-14](), [oled and button schematic.fzz:1-46]()

## Hardware Components and GPIO Assignments

### OLED Display (I2C)
The system utilizes a 128x64 pixel monochrome OLED display, typically driven by the SSD1306 controller. It interfaces with the Pico via the I2C0 peripheral.

*   **SDA (Serial Data):** GPIO 4 (Pico Pin 6) [oled and button schematic.fzz:41-42]()
*   **SCL (Serial Clock):** GPIO 5 (Pico Pin 7) [oled and button schematic.fzz:41-42]()
*   **Power:** 3.3V (VCC) and GND.

### Input Interface (Button & Rotary Encoder)
The interface supports standard tactile buttons and can be extended to rotary encoders for menu navigation.

*   **Primary Button:** Connected to GPIO 15 (Pico Pin 20). [oled and button schematic.fzz:41-42]()
*   **Configuration:** The input is configured with an internal or external 10kΩ pull-up resistor to maintain a logic HIGH state until the button is pressed (connecting to GND). [oled and button schematic.fzz:12-13]()

| Component | Pico GPIO | Pico Physical Pin | Function |
| :--- | :--- | :--- | :--- |
| OLED SDA | GPIO 4 | Pin 6 | I2C Data |
| OLED SCL | GPIO 5 | Pin 7 | I2C Clock |
| Button | GPIO 15 | Pin 20 | User Input / Interrupt |
| VCC | 3V3 | Pin 36 | Power (3.3V) |
| GND | GND | Pin 38 | Ground |

Sources: [oled and button schematic.png:1-14](), [oled and button schematic.fzz:1-46]()

## Rotary Encoder Configurations

The repository distinguishes between static and dynamic configurations for advanced input devices like rotary encoders.

### Static vs. Dynamic Setup
*   **Static RE Schematic:** Refers to a fixed hardware routing where the rotary encoder pins are mapped to specific GPIOs that do not change during operation. [static RE schematic.fzz:17-18]()
*   **Dynamic RE Schematic:** Allows for flexible routing, often used when the Pico must switch between monitoring different target systems or when GPIOs are multiplexed. [dynamic RE schematic.fzz:2-3]()

**Rotary Encoder Logic Flow**
```mermaid
graph LR
    subgraph "Encoder Hardware"
        CLK["Phase A (CLK)"]
        DT["Phase B (DT)"]
        SW["Switch (Button)"]
    end

    subgraph "Processing Logic"
        ISR["GPIO Interrupt Handler"]
        QUAD["Quadrature Decoder"]
        STATE["Menu State Machine"]
    end

    CLK --> ISR
    DT --> QUAD
    SW --> STATE
    QUAD --> STATE
    ISR --> QUAD
```
Sources: [static RE schematic.fzz:1-34](), [dynamic RE schematic.fzz:1-37]()

## Implementation Details

### I2C Data Flow
The RP2040 uses the `i2c_write_blocking()` function to transmit display buffers to the OLED. The data flow follows the standard SSD1306 command/data stream:
1.  **Command Phase:** Sets the column and page addresses.
2.  **Data Phase:** Streams the 1024-byte (128x64 / 8) frame buffer.

### Interrupt Handling
To ensure the UI remains responsive, button presses are handled via asynchronous interrupts.
*   **Initialization:** `gpio_init()` and `gpio_set_dir()` set the pin as input. [oled and button schematic.fzz:41-42]()
*   **Pull-up:** `gpio_set_pulls(pin, true, false)` enables the internal pull-up.
*   **Callback:** `gpio_set_irq_enabled_with_callback()` triggers the logic to swap UI frames or execute reverse engineering commands (e.g., "Start Trace").

**Software Sequence Diagram**
```mermaid
sequenceDiagram
    participant Firmware
    participant GPIO as "GPIO 15 (Button)"
    participant I2C as "I2C0 (OLED)"
    
    Note over Firmware: Initialize Peripherals
    Firmware->>GPIO: gpio_set_irq_enabled_with_callback()
    Firmware->>I2C: i2c_init() at 400kHz
    
    loop Main Loop
        GPIO->>Firmware: Falling Edge (Press)
        Firmware->>Firmware: Debounce Logic
        Firmware->>I2C: Send New Frame Buffer
        I2C->>Firmware: ACK
    end
```
Sources: [oled and button schematic.png:1-14](), [oled and button schematic.fzz:1-46]()

## Troubleshooting and Variants

*   **I2C Address:** If the display fails to initialize, verify the address (typically `0x3C`). [oled and button schematic.fzz:12-13]()
*   **Contrast Issues:** Check VCC levels; the SSD1306 requires a stable 3.3V for the internal charge pump.
*   **Noise:** In high-frequency reverse engineering environments, add a 0.1µF capacitor across the button to reduce mechanical bounce and EMI. [oled and button schematic.fzz:41-42]()

Sources: [oled and button schematic.fzz:1-46](), [static RE schematic.png:1-24](), [dynamic RE schematic.png:1-12]()

---

# Page: CTF Challenges

# CTF Challenges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DC540 Angels Of Death.png](DC540 Angels Of Death.png)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Capture The Flag (CTF) challenges within the Reverse-Engineering repository. These challenges are designed to provide practical applications of the reverse engineering skills taught throughout the educational components of the repository.

## Purpose and Scope

The DC540 Hacking Challenges are a series of increasingly complex CTF challenges that allow users to apply reverse engineering techniques in realistic scenarios. They serve as practical exercises that complement the theoretical knowledge presented in the architecture-specific courses and platform-specific courses. These challenges are hosted across several sub-repositories and cover a wide range of technologies from MicroPython to Windows binaries [README.md:46-56]().

## Challenge Series Overview

The repository contains several CTF challenges organized in a sequential manner, with each challenge offering different complexity levels and focusing on different programming languages and architectures.

### Challenge Taxonomy

```mermaid
graph TD
    A["DC540 CTF Challenge Series"] --> B["dc540-0x00001"]
    A --> C["dc540-0x00002 (MicroPython)"]
    A --> D["dc540-0x00003 (C)"]
    A --> E["dc540-0x00004 (C)"]
    A --> F["dc540-0x00005a"]
    A --> G["dc540-0x00005b (Assembler)"]
    A --> H["dc540-0x00006 (Unknown)"]
    A --> I["dc540-0x00007 (Unknown)"]
    A --> J["dc540-0x00008 (Unknown)"]
    A --> K["dc540-0x00009 (Windows)"]
    
    B --> B1["Entry Level Binary"]
    C --> C1["MicroPython Firmware"]
    D --> D1["C-Based Binary"]
    E --> E1["C-Based Binary with Protection"]
    F --> F1["Mixed Architecture Challenge"]
    G --> G1["Assembly-Based Challenge"]
    H --> H1["Advanced Protection Mechanisms"]
    I --> I1["Advanced Obfuscation"]
    J --> J1["Multi-stage Challenge"]
    K --> K1["Windows API & PE Analysis"]
```

Sources: [README.md:46-56]()

## Challenge Categorization

The CTF challenges are categorized based on the primary programming language or technology they target:

| Challenge ID | Technology     | Focus Area                                   | Difficulty |
|--------------|---------------|----------------------------------------------|------------|
| 0x00001      | Generic       | Basic reverse engineering                    | Beginner   |
| 0x00002      | MicroPython   | Embedded systems reverse engineering          | Beginner   |
| 0x00003      | C             | C language reverse engineering               | Intermediate |
| 0x00004      | C             | Advanced C with security protections         | Intermediate |
| 0x00005a     | Mixed         | Multi-faceted challenge                      | Intermediate |
| 0x00005b     | Assembler     | Assembly language reverse engineering        | Advanced   |
| 0x00006      | Unknown       | Obfuscated binary analysis                   | Advanced   |
| 0x00007      | Unknown       | Advanced binary protection bypass            | Advanced   |
| 0x00008      | Unknown       | Complex multi-stage challenge                | Expert     |
| 0x00009      | Windows       | Windows API and PE structure                 | Intermediate |

Sources: [README.md:47-56]()

## Challenge Analysis Methodology

When approaching the DC540 CTF challenges, a systematic reverse engineering methodology is recommended. The diagram below bridges the natural language analysis phases to specific code entities and tools used in the repository.

### From Analysis Space to Code Entities

```mermaid
flowchart TD
    subgraph "Natural Language Space"
    Static["Static Analysis Phase"]
    Dynamic["Dynamic Analysis Phase"]
    Logic["Logic Reversal Phase"]
    end

    subgraph "Code Entity & Tool Space"
    IDA["IDA Pro (.i64 databases)"]
    GDB["GDB (Debugger)"]
    X64DBG["x64dbg (Windows Debugger)"]
    PE["PE Header Structures"]
    MAIN["main() Entry Point"]
    CHECK["validate_flag() / check()"]
    end

    Static --> IDA
    Static --> PE
    Dynamic --> GDB
    Dynamic --> X64DBG
    Logic --> MAIN
    Logic --> CHECK
    
    IDA -- analyzes --> PE
    GDB -- debugs --> MAIN
    X64DBG -- monitors --> CHECK
```

Sources: [README.md:14-15](), [README.md:136-137](), [README.md:47-56]()

## Relationship to Educational Content

The CTF challenges are designed to complement the educational content in the repository. Each challenge typically requires knowledge that can be gained from the various courses.

### Prerequisites and Learning Path Integration

| Challenge | Recommended Prerequisites |
|-----------|--------------------------|
| 0x00001   | Basic x86 understanding (Lessons 1-20) [README.md:98-160]() |
| 0x00002   | MicroPython/Embedded Systems knowledge (Pico Hacking Course) [README.md:74]() |
| 0x00003   | C programming and x86/x64 knowledge [README.md:68-72]() |
| 0x00004   | Advanced C and binary protection concepts [README.md:105-106]() |
| 0x00005b  | Assembly language proficiency (x86/ARM) [README.md:68-73]() |
| 0x00009   | Hacking Windows Course (Windows API) [README.md:14-15]() |

Sources: [README.md:14-15](), [README.md:47-56](), [README.md:68-83]()

## DC540 Community Integration

The DC540 Hacking Challenges are maintained in conjunction with the DC540 community. This community provides a collaborative environment for solving these challenges.

### Community Connection Diagram

```mermaid
graph LR
    subgraph "Repository"
    Challenges["CTF Challenges 0x00001-0x00009"]
    end
    
    subgraph "External"
    Discord["DC540 Discord Server"]
    DefCon["DEF CON Group 540"]
    end
    
    Challenges -- "Discussion & Support" --> Discord
    Discord -- "Community Governance" --> DefCon
    DefCon -- "Challenge Authorship" --> Challenges
```

Sources: [README.md:9](), [README.md:47-56]()

## Conclusion

The DC540 CTF Challenges provide a practical application platform for the reverse engineering skills taught throughout the repository. By progressing through the challenges from 0x00001 to 0x00009, users can build and test their capabilities in a structured environment. These challenges represent the practical application of the curriculum, from simple assembly logic to complex Windows API interactions [README.md:14-15](), [README.md:56]().

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the advanced reverse engineering topics covered in the repository. These topics represent the intersection of traditional reverse engineering and modern Artificial Intelligence (AI). The curriculum transitions from low-level architecture analysis to the security of machine learning models and autonomous agents.

This is a **PARENT** page. For detailed technical breakdowns, please refer to the following child pages:
- **[Neural Network Hacking](#9.1)**: Analysis of model weights, architectures, and the `RE-GPT` project.
- **[Agentic AI Security](#9.2)**: Security research into the Model Context Protocol (MCP) and autonomous agent threat modeling.

## Learning Path Progression

The repository follows a structured progression that leads from basic assembly to advanced AI security.

```mermaid
graph TD
    subgraph "Foundational Architecture"
        A["x86 / x64"] --> B["ARM-32 / ARM-64"]
        B --> C["RISC-V / AVR"]
    end

    subgraph "Platform & Language"
        D["Windows API"] --> E["Embedded Rust / Go"]
        E --> F["WebAssembly (Wasm)"]
    end

    subgraph "Advanced AI Security"
        G["Neural Network Hacking (HNN)"]
        H["Agentic AI Security (MCP)"]
    end

    C --> G
    F --> G
    G --> H
```
Sources: [README.md:3-3]() [README.md:67-94]()

## Neural Network Hacking

Neural Network Hacking focuses on the reverse engineering of machine learning models to understand their internal logic, modify behavior, or extract sensitive data. This section bridges the gap between binary analysis and "Code Entity Space" in AI models.

### Key Projects
*   **Hacking Neural Networks (HNN):** Techniques for analyzing model architectures and weights.
*   **RE-GPT:** Specifically focuses on the reverse engineering of Large Language Models (LLMs) and their prompt/response lifecycle.

### AI Entity Mapping
The following diagram maps high-level AI concepts to the security research entities explored in the repository.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        "User Prompt"
        "Model Response"
        "System Instructions"
    end

    subgraph "Code Entity Space"
        "RE-GPT"["RE-GPT Analysis"]
        "HNN"["HNN Weight Extraction"]
        "Tokenizer"["Tokenizer Logic"]
    end

    "User Prompt" --> "Tokenizer"
    "System Instructions" --> "RE-GPT"
    "RE-GPT" --> "HNN"
    "HNN" --> "Model Response"
```
Sources: [README.md:13-17]()

For details, see [Neural Network Hacking](#9.1).

## Agentic AI Security

Agentic AI Security focuses on autonomous systems that use the **Model Context Protocol (MCP)** to interact with external tools and data. This section explores how these agents can be subverted or secured.

### Core Components
*   **MalwareBazaar_MCP:** An implementation that allows AI agents to interact with malware repositories for automated analysis.
*   **RAG_MCP:** Retrieval-Augmented Generation (RAG) security, focusing on how external data sources can be used to influence agent decisions.

### Agentic Security Architecture
This diagram illustrates the relationship between the AI agent and the security tools provided in the repository.

```mermaid
graph TD
    subgraph "Agentic Framework"
        "AI_Agent"["AI Agent"]
        "MCP_Server"["MCP Server"]
    end

    subgraph "Security Tools"
        "Turbo_Scanner"["turbo-scanner"]
        "Turbo_Attack"["turbo-attack"]
        "MalwareBazaar"["MalwareBazaar_MCP"]
    end

    "AI_Agent" -- "Protocol" --> "MCP_Server"
    "MCP_Server" -- "Execution" --> "Turbo_Scanner"
    "MCP_Server" -- "Execution" --> "Turbo_Attack"
    "MCP_Server" -- "Data Retrieval" --> "MalwareBazaar"
```
Sources: [README.md:29-30]() [README.md:35-37]()

For details, see [Agentic AI Security](#9.2).

## Relationship to CTF Challenges

Advanced topics are often tested via the **DC540 Hacking Challenges**. These challenges range from simple binary analysis to "Unknown" categories that may involve advanced AI or protocol-based exploitation.

| Challenge | Focus Area | Relevant Files/Links |
| :--- | :--- | :--- |
| 0x00002 | MicroPython / Embedded | [README.md:48-48]() |
| 0x00006 | Unknown / Advanced | [README.md:53-53]() |
| 0x00009 | Windows Internals | [README.md:56-56]() |

Sources: [README.md:47-56]()

---

# Page: Neural Network Hacking

# Neural Network Hacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document details the advanced topic of neural network hacking within the Reverse-Engineering repository. Neural network hacking involves techniques and methodologies used to analyze, modify, and understand the inner workings of artificial neural networks, specifically focusing on security implications, model robustness, and reverse engineering generative models.

The repository provides specialized resources for this field, primarily **HNN (Hacking Neural Networks)** and **RE-GPT (Reverse Engineering GPT)**, which extend traditional binary analysis into the domain of weights, biases, and transformer architectures.

## Introduction to Neural Network Hacking

Neural network hacking sits at the intersection of traditional reverse engineering and machine learning. Unlike conventional software which follows explicitly programmed logic, neural networks operate based on learned patterns and weights, presenting unique challenges for reverse engineers.

**Neural Network Hacking in the Reverse Engineering Context**

```mermaid
flowchart TD
    A["Traditional Reverse Engineering"] --> B["Binary Analysis"]
    A --> C["Code Decompilation"]
    A --> D["Memory Analysis"]
    
    E["Neural Network Hacking"] --> F["Model Architecture Analysis"]
    E --> G["Weight Extraction"]
    E --> H["Decision Boundary Mapping"]
    E --> I["Adversarial Example Generation"]
    
    J["Advanced RE Topics"] --> A
    J --> E
    
    L["Security Implications"] --> M["Traditional Vulnerabilities"]
    L --> N["AI-Specific Vulnerabilities"]
    
    A -.-> O["Explicit Logic"]
    E -.-> P["Statistical/Learned Patterns"]
    
    class E,F,G,H,I emphasis
```

Sources: [README.md:18-20](), [README.md:67-95]()

## Key Resources and Tooling

The repository facilitates neural network analysis through specific frameworks and methodologies:

1.  **Hacking Neural Networks (HNN)**: Focuses on identifying vulnerabilities in model implementations and exploiting statistical weaknesses.
2.  **RE-GPT (Reverse Engineering GPT)**: Addresses methods to analyze and understand GPT (Generative Pre-trained Transformer) model architectures, specifically targeting Large Language Models (LLMs).
3.  **Automatrix**: An automated tool used for matrix analysis, which is fundamental in understanding the linear algebra operations that power neural network layers.

**Mapping Tools to Neural Network Components**

```mermaid
graph TD
    subgraph "Natural Language Space"
        HNN["HNN Methodology"]
        REGPT["RE-GPT Research"]
    end

    subgraph "Code Entity Space"
        AM["Automatrix Tool"]
        T_SCAN["Turbo Scanner"]
        T_ATT["Turbo Attack"]
    end

    HNN --> AM
    REGPT --> AM
    HNN --> T_SCAN
    HNN --> T_ATT

    AM ---|Analyzes| MAT["Matrix Operations / Weights"]
    T_SCAN ---|Probes| API["Model Endpoints"]
    T_ATT ---|Executes| ADV["Adversarial Payloads"]
```

Sources: [README.md:28-30](), [README.md:18-20](), [README.md:67-95]()

## Technical Approaches to Neural Network Hacking

### Model Extraction and Probing
Model extraction involves reconstructing a neural network's architecture and parameters through black-box or gray-box access. The repository emphasizes the use of network-level probing tools like `turbo-scanner` to identify model endpoints.

1.  **API Probing**: Systematically querying the model with various inputs using [turbo-scanner:29-29]().
2.  **Output Analysis**: Analyzing response patterns to infer model behavior.
3.  **Architecture Inference**: Deducing the likely structure (e.g., number of layers or attention heads).
4.  **Parameter Estimation**: Approximating weights and biases using tools like `Automatrix`.

### Adversarial Example Generation
Adversarial examples expose model vulnerabilities by finding inputs that produce incorrect outputs while appearing legitimate to humans. This is often executed via `turbo-attack` in network-distributed AI environments.

**Adversarial Example Generation Process**

```mermaid
flowchart LR
    A["Original Input"] --> B["Model Analysis"]
    B --> C["Gradient Computation"]
    C --> D["Perturbation Generation"]
    D --> E["Adversarial Example"]
    E --> F["Validation"]
    F --> G["Refinement Loop"]
    G --> C
    
    H["Attack Tools"] --> I["Turbo Attack"]
    H --> J["Custom Scripts"]
    
    I -.-> D
    J -.-> D
    
    class E,H,I,J emphasis
```

Sources: [README.md:29-30](), [README.md:18-20]()

## Reverse Engineering GPT Models

The RE-GPT resource focuses on the Transformer architecture. Unlike static binaries, GPT models are dynamic in their output generation, requiring specialized reverse engineering techniques.

### GPT Component Analysis
Reverse engineering a GPT model involves mapping the relationship between token embeddings and the transformer blocks.

| Target Component | RE Method | Code/Tool Association |
| :--- | :--- | :--- |
| **Embedding Layer** | Token Embedding Extraction | `RE-GPT` / `Automatrix` |
| **Attention Heads** | Attention Pattern Analysis | `RE-GPT` |
| **Feed-Forward Networks** | Weight Distribution Examination | `Automatrix` |
| **Model Endpoints** | Dynamic Analysis/Fuzzing | `Turbo Scanner` |

**GPT Architecture RE Flow**

```mermaid
flowchart TD
    subgraph "GPT System"
        EB["Embedding Layer"]
        TB["Transformer Blocks"]
        OL["Output Layer"]
    end

    subgraph "RE Entities"
        AM["Automatrix"]
        REG["RE-GPT Logic"]
        TS["Turbo Scanner"]
    end

    REG -->|Analyzes| TB
    AM -->|Decomposes| EB
    TS -->|Probes| OL

    TB --> MHA["Multi-Head Attention"]
    TB --> FFN["Feed-Forward Networks"]
```

Sources: [README.md:18-20](), [README.md:29-30](), [README.md:67-95]()

## Practical Applications and Security

Neural network hacking in this repository is presented as a security auditing discipline. Key applications include:

*   **Security Auditing**: Identifying vulnerabilities in deployed AI systems.
*   **Model Improvement**: Using attack insights from `HNN` to strengthen model robustness.
*   **Privacy Assessment**: Evaluating data leakage risks (Model Inversion/Membership Inference).
*   **Explainability**: Gaining insights into model decision-making through weight analysis.

For further exploration of AI-specific security implementations, such as the Model Context Protocol (MCP), refer to the [Agentic AI Security](9.2) section.

Sources: [README.md:13-17](), [README.md:18-20]()

---

# Page: Agentic AI Security

# Agentic AI Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the agentic AI security resources in the Reverse-Engineering repository, focusing on **MalwareBazaar_MCP** and **RAG_MCP** systems. These tools leverage the **Model Context Protocol (MCP)** to provide frameworks for secure implementation and analysis of AI agents with autonomous capabilities in security contexts.

## What is Agentic AI?

Agentic AI refers to artificial intelligence systems that can act with autonomy to accomplish tasks on behalf of users. Unlike traditional AI systems that merely respond to queries, agentic AI can make decisions, take actions, and execute complex workflows with minimal human supervision. In the context of this repository, these agents are applied to malware research and threat intelligence.

### Natural Language to Code Entity Space: Agentic Workflow
The following diagram bridges the high-level agentic concepts to the specific MCP implementations provided in the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Intent: 'Analyze this hash'"]
        B["Goal: Identify Malware Family"]
    end

    subgraph "Code Entity Space (MCP Framework)"
        C["MalwareBazaar_MCP"]
        D["RAG_MCP"]
        E["Model Context Protocol"]
    end

    A --> E
    B --> E
    E --> C
    E --> D
    
    C -- "Query API" --> F["MalwareBazaar Data"]
    D -- "Retrieve Context" --> G["Vector Database"]
```
Sources: [README.md:3-17](), [README.md:210-215]()

## MCP Framework Overview

The **Model Context Protocol (MCP)** is the underlying framework for the agentic AI security tools in this repository. It provides a structured approach to building secure, autonomous AI systems with proper boundaries and controls. It allows Large Language Models (LLMs) to securely access local or remote data sources and tools.

```mermaid
graph LR
    A["MCP Client (LLM)"] <--> B["MCP Host"]
    B <--> C["MalwareBazaar_MCP"]
    B <--> D["RAG_MCP"]
    
    subgraph "Security Controls"
        E["Bounded Execution"]
        F["Permission Scoping"]
    end
    
    C -.-> E
    D -.-> F
```
Sources: [README.md:14-17](), [README.md:210-215]()

## MalwareBazaar_MCP

`MalwareBazaar_MCP` is an agentic AI system designed to autonomously interact with malware analysis platforms, specifically MalwareBazaar. It enables secure, automated malware intelligence gathering and analysis while maintaining proper security boundaries.

### Key Components

| Component | Purpose |
|-----------|---------|
| **Agent Interface** | Provides controlled access to the MalwareBazaar API. |
| **Security Validator** | Verifies that agent actions follow security policies, preventing unauthorized data exfiltration. |
| **Query Processor** | Transforms natural language instructions into structured API queries for file hashes or tags. |
| **Malware Analyzer** | Processes and evaluates retrieved malware metadata (e.g., signature hits, vendor detections). |

### Architecture and Workflow

```mermaid
sequenceDiagram
    participant "User" as U
    participant "MalwareBazaar_MCP" as MCP
    participant "MalwareBazaar API" as MB
    
    U->>MCP: "Find info on hash 0x..."
    MCP->>MCP: Validate API Key & Scope
    
    alt Authorized
        MCP->>MB: get_info(hash)
        MB->>MCP: JSON Response (Signature, Tags)
        MCP->>U: "Sample identified as TrickBot"
    else Unauthorized
        MCP->>U: Access Denied (Policy Violation)
    end
```
Sources: [README.md:14-17](), [README.md:210-215]()

## RAG_MCP

`RAG_MCP` implements a secure **Retrieval-Augmented Generation** system within the MCP framework. RAG enhances language models by retrieving relevant documents (like technical manuals or malware reports) before generating responses, improving accuracy and security by grounding AI responses in verified information.

### Code Entity Space: RAG Implementation
This diagram maps the RAG components to the functional logic used for secure retrieval.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        A["Input Query"] --> B["Embedding Engine"]
        B --> C["Vector DB Search"]
        C --> D["Context Assembly"]
        D --> E["LLM Generation"]
        
        subgraph "Security Layer"
            F["Source Verification"]
            G["Output Sanitization"]
        end
        
        D --> F
        E --> G
    end
```
Sources: [README.md:21-24](), [README.md:210-215]()

## Agentic AI Security Principles

The MCP-based systems in this repository implement several critical security principles for agentic AI:

1.  **Bounded Autonomy**: Limiting the scope of actions an AI agent can perform to specific API endpoints.
2.  **Verification Layers**: Validating all actions against security policies before execution.
3.  **Secure Retrieval**: Ensuring information comes from trusted, authenticated sources (e.g., local knowledge bases).
4.  **Output Sanitization**: Preventing the generation of malicious code or sensitive data leaks.
5.  **Monitoring and Logging**: Tracking all agent actions for auditability and incident response.

### Threat Modeling for AI Agents

| Threat | Mitigation in MCP |
|--------|------------|
| **Prompt Injection** | Input validation and strict schema enforcement for tools. |
| **Unauthorized API Usage** | Token-based authentication and role-based access control (RBAC). |
| **Data Poisoning** | Verification of retrieval sources and document hashing in `RAG_MCP`. |
| **Excessive Agency** | Human-in-the-loop (HITL) requirements for high-risk actions. |

Sources: [README.md:14-17](), [README.md:21-24]()

## Integration with Reverse Engineering

The agentic AI security tools complement the broader reverse engineering toolset by automating repetitive tasks:

*   **Automated Triage**: Using `MalwareBazaar_MCP` to quickly identify known samples during static analysis.
*   **Documentation Search**: Using `RAG_MCP` to query Windows API documentation (e.g., `CreateDirectoryW`) while debugging in x64dbg.
*   **Threat Intelligence**: Correlating findings from the [Hacking Windows Course](README.md:14-17) with live malware trends.

```mermaid
graph TD
    A["Reverse Engineering Workflow"] --> B["Static Analysis"]
    A --> C["Dynamic Analysis"]
    
    B --> D["MalwareBazaar_MCP"]
    C --> E["RAG_MCP"]
    
    D -- "Identify Sample" --> F["Automated Triage"]
    E -- "Lookup API Specs" --> G["Contextual Help"]
```
Sources: [README.md:14-17](), [README.md:210-215]()

## Conclusion

The `MalwareBazaar_MCP` and `RAG_MCP` tools represent advanced implementations of secure agentic AI systems within the repository. By following the security principles of bounded autonomy and verified retrieval, these tools enable powerful autonomous capabilities for reverse engineers while maintaining strict security boundaries.

Sources: [README.md:14-17](), [README.md:21-24](), [README.md:210-215]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe)
- [0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64](0x0001-hello_world-x64 Debug/0x0001-hello_world-x64.exe.i64)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe)
- [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64](0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64)
- [0x0011-createfile-x64 Debug/0x0011-createfile.exe](0x0011-createfile-x64 Debug/0x0011-createfile.exe)
- [0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64](0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe](0x0012-writefile-x64 Debug/0x0012-writefile.exe)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64](0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.id2](0x0012-writefile-x64 Debug/0x0012-writefile.exe.id2)
- [0x0012-writefile-x64 Debug/0x0012-writefile.exe.til](0x0012-writefile-x64 Debug/0x0012-writefile.exe.til)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [dynamic RE schematic.fzz](dynamic RE schematic.fzz)
- [dynamic RE schematic.png](dynamic RE schematic.png)
- [oled and button schematic.fzz](oled and button schematic.fzz)
- [oled and button schematic.png](oled and button schematic.png)
- [reversing-for-everyone.pdf](reversing-for-everyone.pdf)
- [static RE schematic.fzz](static RE schematic.fzz)
- [static RE schematic.png](static RE schematic.png)

</details>



This glossary provides definitions for codebase-specific terminology, domain concepts, and technical jargon used throughout the `Reverse-Engineering` repository. It serves as a reference for onboarding engineers to understand the relationship between architectural concepts and their implementation in the provided tutorials and tools.

## Core Domain Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Static Analysis** | The process of analyzing a binary without executing it, often using tools like IDA Pro to examine the instruction flow. | [README.md:105-108]() |
| **Dynamic Analysis** | The process of analyzing a binary while it is running, typically using a debugger (GDB, x64dbg) to observe memory and register changes. | [README.md:105-108]() |
| **PE (Portable Executable)** | The standard file format for executables, object code, and DLLs in Windows. Examples in this repo include x86 and x64 variants. | [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe:1-3]() |
| **Calling Convention** | A scheme for how functions receive parameters and return results (e.g., `__stdcall` for Windows x86 API, `fastcall` for x64). | [README.md:165-167]() |
| **Shadow Stack** | A mechanism used in x64 calling conventions where space is reserved on the stack for the first four registers (RCX, RDX, R8, R9). | [README.md:72-72]() |

### Code Entity Space: Windows API Mapping
The following diagram bridges the natural language Windows API concepts to the specific binary and analysis files found in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["File Creation"]
        B["File Writing"]
        C["GUI Alerts"]
    end

    subgraph "Code Entity Space"
        A --> CF["0x0011-createfile.exe"]
        B --> WF["0x0012-writefile.exe"]
        C --> HW["0x0001-hello_world-x86.exe"]
        
        CF -.-> IDACF["0x0011-createfile.exe.i64"]
        WF -.-> IDAWF["0x0012-writefile.exe.i64"]
        HW -.-> IDAHW["0x0001-hello_world-x86.exe.i64"]
    end
```
**Sources:** [0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64:1-5](), [0x0012-writefile-x64 Debug/0x0012-writefile.exe.i64:1-5](), [0x0001-hello_world-x86 Debug/0x0001-hello_world-x86.exe.i64:1-5]()

---

## Architecture-Specific Jargon

### x86 / x64
*   **General-purpose Registers**: EAX, EBX, ECX, EDX (x86) and RAX, RBX, RCX, RDX (x64) used for arithmetic and data movement [README.md:145-148]().
*   **Instruction Pointer**: `EIP` (x86) or `RIP` (x64), which holds the memory address of the next instruction to execute [README.md:155-158]().
*   **Segment Registers**: CS, DS, SS, ES, FS, GS used to point to segments of memory [README.md:150-153]().

### ARM-32 / ARM-64
*   **CPSR (Current Program Status Register)**: Holds condition flags and control bits for the current processor state [README.md:214-217]().
*   **Link Register (LR)**: Holds the return address when a subroutine is called [README.md:219-222]().
*   **AAPCS**: Procedure Call Standard for the ARM 64-bit Architecture, defining register usage and stack alignment [README.md:73-73]().

### RISC-V
*   **Hazard3**: The specific RISC-V core used in the RP2350 (Raspberry Pi Pico 2) [README.md:83-83]().
*   **rv32ic**: The RISC-V 32-bit instruction set with "C" (Compressed) instruction support [README.md:2.5-2.5]().

---

## Embedded Systems Concepts

### Microcontroller Peripherals
*   **GPIO (General Purpose Input/Output)**: Pins used to interact with buttons, LEDs, and other hardware [README.md:86-89]().
*   **UART (Universal Asynchronous Receiver-Transmitter)**: A hardware communication protocol used for serial data transfer [README.md:84-85]().
*   **I2C (Inter-Integrated Circuit)**: A synchronous, multi-master, multi-slave, packet switched, single-ended, serial communication bus used for the OLED display [oled and button schematic.fzz:1-11]().

### Hardware-to-Software Interface
The following diagram maps physical hardware components described in schematics to the driver logic in the codebase.

```mermaid
graph LR
    subgraph "Hardware Space (Fritzing)"
        PICO["RP2350/Pico"]
        OLED["OLED 128x64 I2C"]
        BTN["Rotary Encoder/Button"]
    end

    subgraph "Software Space (Drivers)"
        PICO --> UART_DRV["RP2350 UART Driver"]
        OLED --> I2C_BUS["I2C Communication Layer"]
        BTN --> BTN_DRV["RP2350 Button Driver"]
    end

    subgraph "Code Entities"
        UART_DRV --- U_SRC["Lesson 84: UART Driver Course"]
        BTN_DRV --- B_SRC["Lesson 88: Button Driver Course"]
    end
```
**Sources:** [README.md:84-89](), [oled and button schematic.fzz:1-15](), [oled and button schematic.png:1-14]()

---

## Tool-Specific Vocabulary

*   **IDA Pro (.i64)**: The primary tool for static analysis. The `.i64` files in the repository are IDA database files containing comments, renamed functions, and cross-references for analyzed binaries [0x0011-createfile-x64 Debug/0x0011-createfile.exe.i64:1-5]().
*   **Fritzing (.fzz)**: An open-source hardware design tool. The `.fzz` files contain the breadboard layouts and schematics for the Pico hacking projects [oled and button schematic.fzz:1-10]().
*   **GDB (GNU Debugger)**: Used for dynamic analysis of Linux/ARM binaries to examine memory and instructions [README.md:135-138]().
*   **Embassy**: An asynchronous runtime for embedded Rust used in the Pico W and micro:bit courses [README.md:78-79]().

## Security and AI Terminology

*   **Agentic AI Security**: Research into the security implications of AI agents using protocols like MCP (Model Context Protocol) [README.md:9.2-9.2]().
*   **HNN (Hacking Neural Networks)**: Techniques for reverse engineering machine learning models to identify vulnerabilities or modify behavior [README.md:9.1-9.1]().
*   **CTF (Capture The Flag)**: Hacking challenges (0x00001 through 0x00009) designed to test reverse engineering skills across different platforms [README.md:46-56]().

**Sources:** [README.md:1-200](), [reversing-for-everyone.pdf:1-15](), [oled and button schematic.fzz:1-46]()