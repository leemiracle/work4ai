<!-- source: DeepWiki mcp.deepwiki.com · repo CharlotteCross1998/awesome-game-decompilations · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `awesome-game-decompilations` repository serves as a comprehensive, curated index of projects dedicated to the reverse engineering of video games. It tracks three primary technical approaches: **Decompilations**, **Recompilations**, and **Disassemblies** [README.md:2](). 

The project does not host game source code directly; rather, it functions as a pointer-based directory, linking users to external GitHub organizations and repositories where the actual engineering work occurs. The index is organized primarily by hardware platform, ranging from 8-bit systems like the NES to modern architectures like the Nintendo Switch and Xbox 360 [README.md:14-104]().

### Core Repository Structure
The following diagram illustrates the relationship between the repository's index structure and the external entities it tracks.

**Index to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (README.md)"
        A["'Consoles' Section"]
        B["'Uncategorised' Section"]
        C["'AI disclosure' Policy"]
    end

    subgraph "Code Entity Space (External Repos)"
        D["pret/pokered"]
        E["zeldaret/oot"]
        F["hedge-dev/UnleashedRecomp"]
        G["vgrichina/battlecity"]
    end

    A -- "Categorized by Platform" --> D
    A -- "Categorized by Platform" --> E
    B -- "Staging Buffer" --> F
    C -- "Applies ⚠️ symbol to" --> G
    C -- "Applies ⚠️ symbol to" --> D-not-really
    
    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
**Sources:** [README.md:4-15](), [README.md:105-106](), [README.md:7-9]()

---

## Repository Purpose & How to Use
The primary mission of this repository is to provide end-users with a central hub to discover reverse-engineered versions of their favorite titles. 

*   **Navigation:** Users are encouraged to use `Ctrl+F` for specific titles or browse the console-specific headers [README.md:5]().
*   **Project Types:** The list differentiates between high-level C/C++ decompilations (e.g., `sm64`), assembly-level disassemblies (common for NES/GB), and modern static recompilations (common for Xbox 360/PowerPC) [README.md:2]().
*   **Status:** Note that the `Table of Contents` and certain `Consoles` headers are currently marked as `(Under construction)` [README.md:12-15]().

For details on technical definitions and navigation strategies, see [Repository Purpose & How to Use](#1.1).

**Sources:** [README.md:1-5](), [README.md:12-15]()

---

## AI Disclosure Policy
The repository maintains a strict transparency policy regarding the use of Artificial Intelligence in code generation. While AI-assisted projects are permitted, they must be explicitly flagged to allow users to make an informed choice [README.md:8]().

*   **The Symbol:** The `⚠️` emoji is prepended to any project known to have used AI tools [README.md:8]().
*   **Flagged Projects:** Current examples include `Battle City` (NES) [README.md:18](), `Body Harvest` (N64) [README.md:46](), `Star Fox Adventures` (GameCube) [README.md:58](), and `The Sims 2` (GameCube) [README.md:59]().

For the full rationale and a list of flagged projects, see [AI Disclosure Policy](#1.2).

**Sources:** [README.md:7-9](), [README.md:18](), [README.md:46](), [README.md:58-59]()

---

## Technical Index Map
The repository acts as a bridge between high-level platform names and the specific GitHub organizations that drive these technical efforts.

**System Architecture to Organization Mapping**
```mermaid
graph LR
    subgraph "Architectures"
        M6502["MOS 6502 (NES)"]
        Z80["LR35902 (GB/GBC)"]
        MIPS["MIPS (N64)"]
        PPC["PowerPC (GC/Wii/360)"]
        ARM["ARM/AArch64 (GBA/DS/Switch)"]
    end

    subgraph "Major Organizations"
        PRET["pret (Pokémon)"]
        ZRET["zeldaret (Zelda)"]
        DOL["doldecomp (GameCube)"]
        RECOMP["Zelda64Recomp / hedge-dev"]
    end

    M6502 --- PRET
    Z80 --- PRET
    MIPS --- ZRET
    MIPS --- RECOMP
    PPC --- DOL
    PPC --- RECOMP
    ARM --- PRET
    ARM --- ZRET
```
**Sources:** [README.md:22-42](), [README.md:44-52](), [README.md:54-61](), [README.md:89-103]()

### Navigation Guide to Wiki Sections
*   **Platform Categories:** Explore projects by hardware, from [Nintendo Handheld Platforms](#2.1) and [Nintendo Home Consoles](#2.2) to [Nintendo Switch & Xbox 360](#2.3).
*   **Key Contributing Organizations:** Learn about the teams like `pret`, `zeldaret`, and `doldecomp` that maintain these projects [Key Contributing Organizations](#3).
*   **Project Type Reference:** Understand the technical differences between [Decompilations](#4.1), [Recompilations](#4.2), and [Disassemblies](#4.3).
*   **The Uncategorised Section:** A look at the 300+ entries currently in the staging area, including major franchises like `Mario Kart` and `Sonic` [The Uncategorised Section](#5).
*   **Contributing:** Guidelines for adding new projects, formatting entries, and the AI audit process [Contributing to the Index](#6).

---

