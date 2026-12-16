<!-- source: DeepWiki mcp.deepwiki.com · repo CharlotteCross1998/awesome-game-decompilations · page 4 Project Type Reference · fetched 2026-11-16 -->

# Project Type Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical overview of the three primary categories of projects indexed in this repository: **Decompilations**, **Recompilations**, and **Disassemblies**. Understanding these distinctions is essential for navigating the technical goals and outputs of the various community efforts listed.

The index serves as a curated pointer-based collection of these three types [README.md:2-2]().

## Project Type Taxonomy

The following diagram illustrates how these project types relate to the original game binary and the resulting output artifacts.

### Binary Analysis Workflow
```mermaid
graph TD
    subgraph "Binary Space"
        B["Original Game Binary"]
    end

    subgraph "Human-Readable Space"
        D1["Disassembly"]
        D2["Decompilation"]
        R1["Recompilation"]
    end

    B -->|Instruction Decoding| D1
    B -->|Control Flow & Type Recovery| D2
    B -->|Binary Translation| R1

    D1 -->|Target| ASM[".s / .asm (Assembly Source)"]
    D2 -->|Target| C[".c / .cpp (High-level Source)"]
    R1 -->|Target| EXE["Native Executable (Modern OS)"]

    style B stroke-width:2px
    style D2 stroke-width:4px
```
Sources: [README.md:2-2](), [README.md:19-19](), [README.md:52-52](), [README.md:101-101]()

---

## Decompilations
Decompilation is the process of translating a compiled binary back into a high-level programming language, typically C or C++. The primary goal of many projects in this index is a "matching" decompilation, where the source code can be compiled to produce a byte-for-byte identical binary to the original retail release.

Key characteristics include:
*   **Source Language:** Primarily C or C++.
*   **Portability:** High potential for native ports to modern platforms (Windows, Linux, etc.) once the logic is recovered.
*   **Platform Breadth:** Found across almost all consoles, from N64 to Switch.

**Representative Examples:**
*   `oot` (The Legend of Zelda: Ocarina of Time) [README.md:52-52]()
*   `sm64` (Super Mario 64) [README.md:144-144]()
*   `prime` (Metroid Prime) [README.md:214-214]()
*   `devilution` (Diablo) [README.md:196-196]()

For technical details on matching builds and C-family recovery, see [Decompilations](#4.1).

---

## Recompilations
Recompilation (specifically static or dynamic binary translation) involves converting the original game binary into a format that runs natively on modern hardware without traditional emulation. This technique has gained significant traction for architectures like PowerPC (Xbox 360, Wii) and MIPS (N64).

Key characteristics include:
*   **Execution:** Native execution on modern CPUs (x86_64/AArch64).
*   **Speed:** Generally faster than traditional emulation as it avoids the overhead of interpreting instructions at runtime.
*   **Prevalence:** Extremely common in the Xbox 360 section due to the complexity of the Xenon architecture.

**Representative Examples:**
*   `UnleashedRecomp` (Sonic Unleashed) [README.md:101-101]()
*   `Zelda64Recomp` (Majora's Mask Native Port) [README.md:51-51]()
*   `AC6_recomp` (Ace Combat 6) [README.md:90-90]()

For more information on binary translation and the Xbox 360 ecosystem, see [Recompilations](#4.2).

---

## Disassemblies
Disassembly is the process of translating machine code into assembly language. While the resulting code is human-readable, it remains at a low level of abstraction, closely tied to the original hardware's instruction set (e.g., MOS 6502, Z80).

Key characteristics include:
*   **Abstraction:** Low-level; maps directly to CPU instructions.
*   **Platform Focus:** Most common for 8-bit and 16-bit systems where the original games were often written directly in assembly.
*   **Projects:** Dominates the NES, Game Boy, and SNES sections.

**Representative Examples:**
*   `dr-mario-disassembly` (Dr. Mario - NES) [README.md:19-19]()
*   `pokered` (Pokémon Red - Game Boy) [README.md:23-23]()
*   `pokecrystal` (Pokémon Crystal - GBC) [README.md:27-27]()

For details on architecture-specific disassembly projects, see [Disassemblies](#4.3).

---

## Comparison of Project Entities

The following diagram maps specific repository identifiers found in the index to their respective project types and architectural targets.

### Technical Entity Mapping
```mermaid
graph LR
    subgraph "Project Identifiers (Codebase)"
        P1["pokered"]
        P2["sm64"]
        P3["UnleashedRecomp"]
        P4["oot"]
        P5["band3_recomp"]
    end

    subgraph "Technical Categories"
        TypeA["Disassembly"]
        TypeB["Decompilation"]
        TypeC["Recompilation"]
    end

    subgraph "Target Architectures"
        Arch1["LR3309 (Z80-like)"]
        Arch2["MIPS / RISC"]
        Arch3["PowerPC / Xenon"]
    end

    P1 --- TypeA
    P2 --- TypeB
    P4 --- TypeB
    P3 --- TypeC
    P5 --- TypeC

    TypeA --- Arch1
    TypeB --- Arch2
    TypeC --- Arch3
```
Sources: [README.md:23-23](), [README.md:52-52](), [README.md:99-99](), [README.md:101-101](), [README.md:144-144]()

Sources:
* [README.md:2-2]() - Defines the three project types.
* [README.md:19-19]() - Dr. Mario (Disassembly).
* [README.md:23-23]() - Pokémon Red (Disassembly).
* [README.md:27-27]() - Pokémon Crystal (Disassembly).
* [README.md:51-51]() - Zelda64Recomp (Recompilation).
* [README.md:52-52]() - Ocarina of Time (Decompilation).
* [README.md:90-90]() - Ace Combat 6 (Recompilation).
* [README.md:99-99]() - Rock Band 3 (Recompilation).
* [README.md:101-101]() - Sonic Unleashed (Recompilation).
* [README.md:144-144]() - Super Mario 64 (Decompilation).
* [README.md:196-196]() - Diablo (Decompilation).
* [README.md:214-214]() - Metroid Prime (Decompilation).

---

