<!-- source: DeepWiki mcp.deepwiki.com · repo CharlotteCross1998/awesome-game-decompilations · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides definitions for the technical terminology, project classifications, and domain-specific jargon used within the `awesome-game-decompilations` repository. It serves as a reference for understanding the methodologies employed by various reverse engineering teams listed in this index.

## Project Classification

The repository categorizes projects into three primary technical methodologies based on the transformation of the original binary and the resulting output.

| Term | Definition | Primary Use Case |
| :--- | :--- | :--- |
| **Decompilation** | The process of translating a compiled binary (machine code) back into a high-level programming language, typically C or C++. | Modern architectures (MIPS, PowerPC, ARM) where logic is complex [README.md:1-2](). |
| **Recompilation** | Static or dynamic translation of a binary from one architecture to another (e.g., PowerPC to x86_64) to allow native execution. | High-performance ports for Xbox 360 and N64 [README.md:51,101](). |
| **Disassembly** | The translation of machine code into human-readable assembly language (e.g., 6502 or Z80). | 8-bit and 16-bit systems (NES, Game Boy) [README.md:19,23](). |

### Methodology Data Flow
The following diagram illustrates the conceptual flow from original game media to the project types indexed in this repository.

**Binary Transformation Pipeline**
```mermaid
graph TD
    subgraph "Game Media"
        ROM["Game ROM/ISO"]
    end

    subgraph "Reverse Engineering Process"
        ROM --> DIS["Disassembler (e.g. mips-binutils)"]
        ROM --> DEC["Decompiler (e.g. Ghidra/RetDec)"]
        ROM --> REC["Static Recompiler"]
    end

    subgraph "Project Output Types"
        DIS --> ASM_PROJ["Disassembly Project (.s files)"]
        DEC --> C_PROJ["Decompilation Project (.c/.cpp files)"]
        REC --> NAT_PROJ["Native Recompilation (Executable)"]
    end

    ASM_PROJ -- "Builds to" --> ROM
    C_PROJ -- "Byte-for-byte" --> ROM
```
Sources: [README.md:1-2](), [README.md:19](), [README.md:51](), [README.md:101]()

---

## Domain Concepts & Jargon

### AI Disclosure (⚠️)
A specific policy within this repository to identify projects that utilized Artificial Intelligence (e.g., LLMs) for code generation or logic recovery. These projects are marked with the `⚠️` emoji [README.md:7-9]().
*   **Examples:** `Battle City` [README.md:18](), `Body Harvest` [README.md:46](), `Star Fox Adventures` [README.md:58]().

### Matching Build
A primary goal of many decompilation projects (notably those by `pret` and `zeldaret`). A "matching" build means the source code, when compiled with the original compiler and flags, produces a binary that is bit-for-bit identical to the original retail release [README.md:27,52]().

### Native Port
A project that takes decompiled source code and adapts it to run natively on modern operating systems (Windows, Linux, macOS) without the need for an emulator.
*   **Example:** `The Legend of Zelda: Majora's Mask (Native Port)` [README.md:51]().

### SpaceWorld Demo
Refers to specific pre-release versions of games shown at the Nintendo SpaceWorld trade show, which are often targets for disassembly due to their historical significance.
*   **Example:** `Pokémon Gold (SpaceWorld Demo)` [README.md:22]().

---

## Organizational Abbreviations

The repository frequently references specific reverse engineering organizations that manage multiple sub-projects.

| Abbreviation | Full Name | Focus Areas |
| :--- | :--- | :--- |
| **pret** | Pokémon Reverse Engineering Team | Pokémon titles on GB, GBC, GBA, N64, and DS [README.md:22-41,48-49,66-69](). |
| **zeldaret** | Zelda Reverse Engineering Team | The Legend of Zelda titles across N64, GameCube, Wii, and Switch [README.md:42,50,52,60-61,78,82,86](). |
| **doldecomp** | Dolphin Decompilation | GameCube and Wii titles, often utilizing the `dtk` (Dolphin ToolKit) [README.md:118](). |
| **n64decomp** | N64 Decompilation | Core Nintendo 64 titles like Super Mario 64 and Mario Kart 64 [README.md:116](). |

### Organization to Code Entity Mapping
This diagram bridges the organizational names found in the repository to the specific GitHub repositories and game entities they maintain.

**Organization and Repository Mapping**
```mermaid
graph LR
    subgraph "Organizations"
        PRET["pret"]
        ZRET["zeldaret"]
        DOL["doldecomp"]
    end

    subgraph "Repositories (Code Entities)"
        PRET_R1["pokered"]
        PRET_R2["pokeemerald"]
        PRET_R3["pokediamond"]
        
        ZRET_R1["oot"]
        ZRET_R2["mm"]
        ZRET_R3["tmc"]
        
        DOL_R1["mkdd"]
        DOL_R2["sms"]
    end

    PRET --> PRET_R1
    PRET --> PRET_R2
    PRET --> PRET_R3

    ZRET --> ZRET_R1
    ZRET --> ZRET_R2
    ZRET --> ZRET_R3

    DOL --> DOL_R1
    DOL --> DOL_R2
```
Sources: [README.md:23](), [README.md:36](), [README.md:42](), [README.md:50](), [README.md:52](), [README.md:66](), [README.md:118]()

---

## Technical Symbols

*   **dtk (Dolphin ToolKit):** A toolset used primarily for GameCube and Wii decompilations to handle object file slicing and symbol management. Used by `roeming/mssb-dtk` [README.md:132]() and `bgsamm/pbr-dtk` [README.md:74]().
*   **VC (Virtual Console):** Refers to Nintendo's official emulators for modern consoles. Decompilation of these emulators often happens alongside the games they host.
    *   **Example:** `oot-vc` (Ocarina of Time & Wii Virtual Console N64 Emulator) [README.md:108]().

Sources: [README.md:7-9](), [README.md:18-137]()