# Page: Overview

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

# Page: Repository Purpose & How to Use

# Repository Purpose & How to Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `awesome-game-decompilations` repository serves as a curated, pointer-based index for the preservation and reverse-engineering community. Its primary mission is to catalog high-quality projects that transform legacy game binaries into human-readable or modern-executable formats.

## Scope and Intent

The repository is **not** a code host; it does not store the source code or assets of the games listed. Instead, it functions as a centralized directory pointing to external GitHub repositories where the actual development occurs [README.md:1-2](). 

### Project Classifications
The index tracks three distinct technical approaches to game preservation:

| Project Type | Technical Definition | Primary Architecture |
| :--- | :--- | :--- |
| **Decompilation** | Binary to high-level source (C/C++), often aiming for byte-for-byte matching. | MIPS, PowerPC, ARM |
| **Recompilation** | Static or dynamic translation of binaries for native execution on modern hardware. | PowerPC (Xbox 360) |
| **Disassembly** | Binary to assembly language (textual representation of machine code). | 6502, Z80 (8-bit) |

## Navigation & Discovery Mechanisms

The repository is structured to facilitate both targeted searching and broad discovery of reverse-engineering efforts.

### Search and Browsing Implementation
Users are encouraged to use standard browser search tools (`Ctrl+F`) to find specific titles within the flat Markdown structure [README.md:5-5](). For manual browsing, the data flow follows a hierarchical organization:

1.  **Console Family**: Projects are grouped by their original target hardware (e.g., `## Nintendo 64`).
2.  **Alphabetical Sorting**: Within each console section, projects are listed alphabetically by game title [README.md:5-5]().
3.  **Uncategorised Buffer**: New or pending entries are placed in the `### This section is for works in progress for categorisation` area before being moved to the permanent hierarchy [README.md:105-107]().

### AI Disclosure Labels
The repository enforces a transparency policy regarding the use of Large Language Models (LLMs) in code generation. Projects identified as having AI involvement are marked with the `⚠️` emoji [README.md:8-8]().

**Project Discovery Flow**

"Natural Language Search" -> "Code Entity Indexing"

```mermaid
graph TD
    UserSearch["User Search (Ctrl+F)"] --> MD_Index["README.md Index"]
    MD_Index --> Console_Section["Console Section (e.g., ## Xbox 360)"]
    Console_Section --> Project_Entry["Project Entry (- [Title](URL))"]
    Project_Entry --> External_Repo["External Git Repository"]
    
    subgraph "Internal Metadata"
        AI_Flag["⚠️ AI Disclosure Flag"]
        Uncat_Buffer["Uncategorised Section"]
    end
    
    Project_Entry -.-> AI_Flag
    Uncat_Buffer -.-> Console_Section
```
Sources: [README.md:4-9](), [README.md:105-107]()

## System Architecture Mapping

The repository maps natural language game titles to specific technical implementations. Below is a representation of how various system architectures are associated with key projects in the index.

**System to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Nintendo_Handhelds"
        GB["GameBoy (Z80)"] --> pokered["pret/pokered"]
        GBA["GBA (ARM7TDMI)"] --> tmc["zeldaret/tmc"]
        DS["DS (ARM9/ARM7)"] --> pokediamond["pret/pokediamond"]
    end

    subgraph "Nintendo_Home"
        N64["N64 (MIPS)"] --> sm64["n64decomp/sm64"]
        GC["GameCube (PPC)"] --> tww["zeldaret/tww"]
        Wii["Wii (PPC)"] --> rb3["DarkRTA/rb3"]
    end

    subgraph "Modern_Recomp"
        X360["Xbox 360 (Xenon/PPC)"] --> UnleashedRecomp["hedge-dev/UnleashedRecomp"]
        Switch["Switch (AArch64)"] --> botw["zeldaret/botw"]
    end
```
Sources: [README.md:23-23](), [README.md:42-42](), [README.md:52-52](), [README.md:61-61](), [README.md:66-66](), [README.md:77-77](), [README.md:86-86](), [README.md:101-101]()

## Current State & "Under Construction" Notices

The repository is currently undergoing a structural overhaul to improve navigation. Users should be aware of the following placeholders:

*   **Table of Contents**: The `# Table of Contents` section is currently marked as `(Under construction)` [README.md:11-12]().
*   **Consoles Overview**: The general `# Consoles` landing header is also `(Under construction)` [README.md:14-15]().
*   **Staging Area**: The `## Uncategorised` section contains over 300 entries, including significant franchises like *Mario Kart*, *Mario Party*, and *Sonic*, which are awaiting migration into the formal console hierarchy [README.md:105-137]().

Sources: [README.md:11-15](), [README.md:105-137]()

---

# Page: AI Disclosure Policy

# AI Disclosure Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `awesome-game-decompilations` repository maintains a mandatory transparency policy regarding the use of Artificial Intelligence (AI) in the creation of indexed projects. While the repository serves as a pointer-based index for end users to discover reverse engineering efforts, it enforces a disclosure standard to allow users to make informed decisions about the provenance of the code they interact with [README.md:7-9]().

## Policy Rationale

The repository maintainer has established a clear distinction between personal preference and index utility. Although the maintainer is "no fan of using AI for programming," the primary mission of the repository is to provide a comprehensive resource for end users [README.md:8-8](). Consequently, projects involving AI are permitted for inclusion provided they are clearly flagged.

### Transparency Mechanism
The primary technical implementation of this policy is the mandatory application of the **`⚠️` (Warning)** emoji. This symbol must be prepended to the game title in the Markdown list if the project utilized AI for code generation or logic reconstruction [README.md:8-8]().

## Current Flagged Projects

As of the current index state, several projects across multiple platforms have been identified as having AI involvement. These projects are marked with the disclosure emoji to notify users of their status.

| Platform | Project Title | Repository Link |
| :--- | :--- | :--- |
| **NES / Famicom** | ⚠️ Battle City | [vgrichina/battlecity](https://github.com/vgrichina/battlecity) |
| **Nintendo 64** | ⚠️ Body Harvest | [jaytheham/body-harvest-decompilation](https://github.com/jaytheham/body-harvest-decompilation) |
| **GameCube** | ⚠️ Star Fox Adventures | [zcanann/SFA-Decomp](https://github.com/zcanann/SFA-Decomp) |
| **GameCube** | ⚠️ The Sims 2 | [natebag/Sims2DECOMP](https://github.com/natebag/Sims2DECOMP) |

**Sources:** [README.md:18-18](), [README.md:46-46](), [README.md:58-59]()

## Implementation Data Flow

The disclosure policy operates as a metadata layer on top of the standard repository entry format. The following diagram illustrates how the AI disclosure status flows from community discussion into the repository's primary index file (`README.md`).

### AI Disclosure Logic Flow
"This diagram shows the transition from Natural Language Space (Discussions) to Code Entity Space (README.md entries)."

```mermaid
graph TD
    subgraph "Natural Language Space (Community)"
        A["Community Discussion (#31)"] -- "Reports AI usage" --> B["Maintainer Review"]
    end

    subgraph "Code Entity Space (README.md)"
        B -- "Validates disclosure" --> C["Entry Modification"]
        C --> D["- [⚠️ Game Title](URL)"]
        
        subgraph "Flagged Nodes"
            E["battlecity"]
            F["body-harvest-decompilation"]
            G["SFA-Decomp"]
            H["Sims2DECOMP"]
        end
        
        D -. "Applies to" .-> E
        D -. "Applies to" .-> F
        D -. "Applies to" .-> G
        D -. "Applies to" .-> H
    end
```

**Sources:** [README.md:7-9](), [README.md:18-18](), [README.md:46-46](), [README.md:58-59]()

## Technical Standards for Contributors

When contributing new projects to the index, contributors must perform an "AI Audit" of the target repository. If a project is found to use AI-assisted tools for generating its source code (e.g., LLM-based decompilation cleaning), the entry must follow the specific Markdown format defined in the disclosure policy.

### Entry Format Comparison

| Type | Markdown Syntax |
| :--- | :--- |
| **Standard Entry** | `- [Game Title](https://github.com/user/repo)` |
| **AI Disclosed Entry** | `- [⚠️ Game Title](https://github.com/user/repo)` |

### AI Disclosure State Machine
"This diagram maps the decision process for applying the ⚠️ emoji to a repository entry."

```mermaid
stateDiagram-v2
    [*] --> Project_Discovery
    Project_Discovery --> AI_Audit: Check repository history/README
    
    state AI_Audit {
        [*] --> Check_Tools
        Check_Tools --> LLM_Usage: "AI/LLM used for code?"
        Check_Tools --> Manual: "Human-only reverse engineering"
    }
    
    LLM_Usage --> Flagged_Entry: "Prepend ⚠️ emoji"
    Manual --> Standard_Entry: "Standard formatting"
    
    Flagged_Entry --> README.md: Update list
    Standard_Entry --> README.md: Update list
    
    README.md --> Discussion_31: Community verification
```

**Sources:** [README.md:7-9](), [README.md:18-18](), [README.md:46-46](), [README.md:58-59]()

## Community Discussion

The specific nuances of this policy, including the threshold for what constitutes "AI involvement," are actively discussed in the repository's community forum. 

*   **Discussion Thread:** [GitHub Discussion #31](https://github.com/CharlotteCross1998/awesome-game-decompilations/discussions/31)

This discussion serves as the authoritative source for policy updates and community-driven reporting of projects that may be missing the required disclosure flag [README.md:9-9]().

---

# Page: Platform Categories

# Platform Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `awesome-game-decompilations` repository organizes projects primarily by their target hardware platform [README.md:5-5](). This categorization spans over four decades of gaming history, from 8-bit MOS 6502-based systems to modern AArch64 and Xenon (PowerPC) architectures.

This page serves as a high-level map of the console hierarchy. Projects are generally moved from the `Uncategorised` staging area [README.md:105-106]() into these formal platform sections once verified.

## Console Hierarchy Overview

The index is currently structured into major hardware families. The following diagram illustrates the relationship between hardware generations and the specific code repositories (entities) that define these categories in the index.

### Hardware to Code Entity Mapping
```mermaid
graph TD
    subgraph "8-bit & 16-bit"
        NES["NES / Famicom"] --> BATTLE["battlecity"]
        NES --> DRMARIO["dr-mario-disassembly"]
        GB["GameBoy / GBC"] --> PRED["pokered"]
        GB --> PCRYSTAL["pokecrystal"]
    end

    subgraph "3D Era (MIPS/PowerPC)"
        N64["Nintendo 64"] --> SM64["sm64"]
        N64 --> OOT["oot"]
        GC["GameCube"] --> AC["ac-decomp"]
        GC --> WW["tww"]
        WII["Wii"] --> SS["ss"]
        WII --> RB3W["rb3 (Wii)"]
    end

    subgraph "Modern & Recomp"
        SWITCH["Nintendo Switch"] --> BOTW["botw"]
        X360["Xbox 360"] --> UNLEASHED["UnleashedRecomp"]
        X360 --> RB3X["band3_recomp (X360)"]
    end

    style NES stroke-dasharray: 5 5
    style N64 stroke-dasharray: 5 5
    style X360 stroke-dasharray: 5 5
```
**Sources:** [README.md:17-104]()

---

## 2.1 Nintendo Handheld Platforms
This category tracks the evolution of Nintendo's portable line. It is heavily dominated by the **pret** (Pokémon Reverse Engineering Team) projects, which utilize assembly-level disassemblies for earlier systems and C-based decompilations for later hardware.

*   **Game Boy / Color:** Features foundational projects like `pokered` [README.md:23-23]() and `pokecrystal` [README.md:27-27]().
*   **Game Boy Advance:** Includes the "pokeemerald" [README.md:36-36]() era and early Zelda projects like `tmc` (The Minish Cap) [README.md:42-42]().
*   **DS / 3DS:** Transitions to complex 3D architectures, including `pokediamond` [README.md:66-66]() and `oot3d` [README.md:82-82]().

For details, see [Nintendo Handheld Platforms](#2.1).

## 2.2 Nintendo Home Consoles
The home console sections cover the transition from MIPS architecture (N64) to PowerPC (GameCube, Wii, Wii U). 

*   **Nintendo 64:** The "gold standard" for matching decompilations, featuring `sm64` and the `zeldaret` projects `oot` and `mm` [README.md:50-52]().
*   **GameCube & Wii:** Focused on the `doldecomp` and `zeldaret` ecosystems, covering titles like `tww` [README.md:61-61]() and `ss` [README.md:78-78]().
*   **Wii U:** Includes modern entries like `New Super Mario Bros. U` [README.md:137-137]().

For details, see [Nintendo Home Consoles](#2.2).

## 2.3 Nintendo Switch & Xbox 360
These sections represent the modern frontier of the index, often involving 64-bit architectures and "Recompilation" techniques.

*   **Nintendo Switch:** Projects targeting AArch64, such as `botw` [README.md:86-86]() and `las-decomp` [README.md:87-87]().
*   **Xbox 360:** Unique for its heavy reliance on static recompilation (`Recomp`) for the Xenon processor. Notable projects include `UnleashedRecomp` [README.md:101-101]() and `band3_recomp` [README.md:99-99]().

For details, see [Nintendo Switch & Xbox 360](#2.3).

---

### Architectural Transitions in the Index
The following diagram maps the technical architectures encountered across the platform categories.

```mermaid
graph LR
    subgraph "6502 / Z80"
        NES_ARCH["NES/GB"]
    end

    subgraph "MIPS / ARM"
        N64_ARCH["N64 (MIPS)"]
        GBA_ARCH["GBA/DS (ARM)"]
    end

    subgraph "PowerPC (PPC)"
        GC_WII_ARCH["GC/Wii/WiiU"]
        X360_ARCH["Xbox 360 (Xenon)"]
    end

    subgraph "AArch64"
        SWITCH_ARCH["Switch"]
    end

    NES_ARCH --> N64_ARCH
    N64_ARCH --> GC_WII_ARCH
    GC_WII_ARCH --> X360_ARCH
    GBA_ARCH --> SWITCH_ARCH
```

**Sources:**
- [README.md:17-19]() (NES 6502)
- [README.md:21-42]() (GB/GBA ARM/Z80)
- [README.md:44-52]() (N64 MIPS)
- [README.md:54-80]() (GC/Wii PPC)
- [README.md:84-87]() (Switch AArch64)
- [README.md:89-103]() (Xbox 360 Xenon/PPC)

---

# Page: Nintendo Handheld Platforms

# Nintendo Handheld Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section covers the technical landscape of Nintendo's handheld decompilation and disassembly projects. These projects span multiple generations of hardware, from the 8-bit MOS 6502-based NES/Famicom and Sharp LR35902-based Game Boy, to the modern ARM-based architectures of the Nintendo DS and 3DS. 

The primary goal of these projects is to recover high-level source code (C/C++) or well-documented assembly that can be reassembled into a byte-for-byte matching binary of the original retail software.

## Platform Architecture Overview

The projects listed in the index are categorized by their target hardware, which dictates the complexity and methodology (Disassembly vs. Decompilation) used by the development teams.

| Platform | Architecture | Primary Project Type | Notable Organizations |
| :--- | :--- | :--- | :--- |
| **NES / Famicom** | MOS 6502 | Disassembly | - |
| **Game Boy / Color** | Sharp LR35902 | Disassembly (pret) | `pret` |
| **Game Boy Advance** | ARM7TDMI | Decompilation | `pret`, `zeldaret` |
| **Nintendo DS** | ARM946E-S / ARM7TDMI | Decompilation | `pret`, `zeldaret`, `mariopartyrd` |
| **Nintendo 3DS** | ARM11 / ARM9 | Decompilation | `zeldaret` |

**Sources:** [README.md:17-82](), [README.md:113-130]()

## Implementation and Data Flow

Handheld decompilations typically follow a structured data flow where the original ROM is processed through tools to generate a buildable source tree. In the case of the `pret` (Pokémon Reverse Engineering Team) projects, this involves a custom toolchain designed to handle the specific memory banking constraints of the Game Boy and GBA.

### Codebase Entity Mapping: Hardware to Software

The following diagram bridges the physical hardware components of Nintendo handhelds to the specific code entities and projects that target them.

**Hardware to Project Mapping**
```mermaid
graph TD
    subgraph "Nintendo Handheld Hardware"
        NES["NES (MOS 6502)"]
        GB["Game Boy (LR35902)"]
        GBA["GBA (ARM7TDMI)"]
        NDS["DS (ARM9/ARM7)"]
        N3DS["3DS (ARM11)"]
    end

    subgraph "Code Entities & Projects"
        DRM["dr-mario-disassembly"]
        POKE_RED["pokered"]
        POKE_EM["pokeemerald"]
        POKE_DIA["pokediamond"]
        OOT3D["oot3d"]
    end

    NES --- DRM
    GB --- POKE_RED
    GBA --- POKE_EM
    NDS --- POKE_DIA
    N3DS --- OOT3D

    style NES stroke-dasharray: 5 5
    style GB stroke-dasharray: 5 5
    style GBA stroke-dasharray: 5 5
```
**Sources:** [README.md:19-23](), [README.md:36-38](), [README.md:66-67](), [README.md:82]()

## NES and Game Boy (8-bit Era)

Projects for these platforms are predominantly **disassemblies**. Due to the nature of 8-bit development, which was almost exclusively written in assembly, these projects focus on labeling memory addresses, identifying routines, and documenting hardware register interactions.

*   **Dr. Mario (NES):** A MOS 6502 disassembly focusing on the logic of the puzzle engine [README.md:19-19]().
*   **Pokémon Red/Yellow/Gold/Crystal:** These projects, managed by `pret`, are the gold standard for Game Boy disassemblies. They provide a fully documented source that can be modified and recompiled into working ROMs [README.md:23-28]().

## Game Boy Advance (32-bit ARM)

The GBA marks the transition to C-based decompilations. Projects like `pokeemerald` and `pokefirered` use the `agbcc` compiler (a modified version of GCC 2.7.2.2) to ensure the generated machine code matches the original binary exactly.

*   **The Legend of Zelda: Minish Cap (`tmc`):** A high-fidelity decompilation under the `zeldaret` umbrella [README.md:42-42]().
*   **Pokémon Mystery Dungeon: Red Rescue Team (`pmd-red`):** A `pret` project targeting the ARM7TDMI architecture [README.md:39-39]().

**GBA Project Structure**
```mermaid
graph LR
    subgraph "Build System"
        ROM["Original ROM"] --> SPLIT["Asset Extraction (tools/gbagfx)"]
        SRC["C Source (src/*.c)"] --> COMP["agbcc (Compiler)"]
        ASM["Assembly (asm/*.s)"] --> AS["as (Assembler)"]
        COMP --> OBJ["Object Files"]
        AS --> OBJ
        OBJ --> LD["Linker (ld)"]
        LD --> TARGET["Matching ROM"]
    end
```
**Sources:** [README.md:36-42]()

## Nintendo DS and 3DS

DS decompilations are more complex due to the dual-processor architecture (ARM9 and ARM7). Projects must account for inter-processor communication (IPC) and separate memory maps for each core.

*   **Pokémon Diamond/HeartGold (`pokediamond`, `pokeheartgold`):** These projects focus on the ARM9 main engine and the overlay system used to manage the limited RAM [README.md:66-67]().
*   **The Legend of Zelda: Phantom Hourglass/Spirit Tracks:** Managed by `zeldaret` and `yanis002`, these projects decompile the 3D rendering and touch-screen input logic [README.md:70-71]().
*   **Ocarina of Time 3D (`oot3d`):** A major 3DS project that decompiles the Grezzo-enhanced version of the N64 classic, handling the modern C++ constructs used in the 3DS version [README.md:82-82]().

### Key DS Projects
| Project | Repository | Key Focus |
| :--- | :--- | :--- |
| **Dragon Quest IX** | `dqix-decomp` | RPG engine and battle logic [README.md:64-64]() |
| **PMD: Explorers of Sky** | `pmd-sky` | Scripting system and dungeon generation [README.md:69-69]() |
| **Mario Party DS** | `mariopartyrd/mariopartyds` | Minigame logic and board state management [README.md:130-130]() |

**Sources:** [README.md:64-71](), [README.md:82](), [README.md:130]()

---

# Page: Nintendo Home Consoles

# Nintendo Home Consoles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers decompilation, recompilation, and disassembly projects for Nintendo's home console lineage, spanning from the Nintendo 64 through the Wii U. These projects typically aim for "matching" builds, where the source code (usually C or C++) compiles into a byte-for-byte identical binary to the original retail release [README.md:1-2]().

## Nintendo 64 (N64)

The Nintendo 64 era is characterized by MIPS-based architecture. Key projects include the landmark `sm64` and `oot` decompilations, which served as the technical foundation for many subsequent N64 and GameCube efforts. Notable projects include the Zelda series (Majora's Mask, Ocarina of Time), Pokémon Stadium entries, and the first Animal Crossing precursor, *Animal Forest* [README.md:44-52]().

### Technical Data Flow: N64 Decompilation
The following diagram illustrates the typical workflow for N64 projects like `oot` or `mm`, where binary assets and MIPS assembly are processed into a C-based build system.

**N64 Build Pipeline Architecture**
```mermaid
graph TD
    subgraph "Input Space"
        ROM["Z64/N64 ROM"]
        LD["Linker Script (spec)"]
    end

    subgraph "Processing Space"
        SPLIT["splat (Disassembler/Asset Extractor)"]
        MIPS["MIPS Assembly (.s files)"]
        C_SRC["C Source Code (.c/.h)"]
    end

    subgraph "Output Space"
        GCC["mips-linux-gnu-gcc"]
        ELF["Target ELF"]
        MATCH["Matching Binary"]
    end

    ROM --> SPLIT
    LD --> SPLIT
    SPLIT --> MIPS
    SPLIT --> C_SRC
    C_SRC --> GCC
    MIPS --> GCC
    GCC --> ELF
    ELF --> MATCH
```
Sources: [README.md:44-52](), [README.md:108-108]()

| Project | Repository / Team | Status / Type |
| :--- | :--- | :--- |
| **Animal Forest** | `zeldaret/af` | Decompilation [README.md:45-45]() |
| **Majora's Mask** | `zeldaret/mm` | Decompilation [README.md:50-50]() |
| **Zelda64Recomp** | `Zelda64Recomp/Zelda64Recomp` | Native Recompilation [README.md:51-51]() |
| **Ocarina of Time** | `zeldaret/oot` | Decompilation [README.md:52-52]() |
| **Pokémon Stadium** | `pret/pokestadium` | Decompilation [README.md:48-48]() |
| **Mario Kart 64** | `n64decomp/mk64` | Decompilation [README.md:116-116]() |

## Nintendo GameCube

GameCube projects (PowerPC architecture) frequently utilize the `dtk` (Decomp Toolkit) and are often managed by the `doldecomp` and `zeldaret` organizations. These projects focus on reconstructing the `.dol` executable and associated Relocatable Modules (`.rel`) [README.md:54-61]().

**GameCube Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        AC["Animal Crossing"]
        TP["Twilight Princess"]
        WW["Wind Waker"]
    end

    subgraph "Code Entity Space"
        AC_REPO["acreteam/ac-decomp"]
        TP_REPO["zeldaret/tp"]
        WW_REPO["zeldaret/tww"]
        DOL["main.dol"]
        REL["StaticModule.rel"]
    end

    AC --> AC_REPO
    TP --> TP_REPO
    WW --> WW_REPO
    AC_REPO --> DOL
    TP_REPO --> REL
```
Sources: [README.md:55-55](), [README.md:60-61]()

## Nintendo Wii

Wii decompilations represent an evolution of GameCube techniques, often sharing the same PowerPC instruction set and toolchains (like the Metrowerks CodeWarrior compiler). Key projects include *Skyward Sword* and *Pokémon Battle Revolution* [README.md:73-80]().

*   **Pokémon Battle Revolution**: Uses `pbr-dtk`, leveraging the modern `dtk` toolchain for object file management [README.md:74-74]().
*   **The Legend of Zelda: Skyward Sword**: Managed by `zeldaret`, focusing on the complex interaction between the game engine and Wii MotionPlus [README.md:78-78]().
*   **Rock Band 3**: A notable third-party decompilation for the platform [README.md:77-77]().

Sources: [README.md:74-78]()

## Nintendo Wii U

Wii U projects are currently categorized within the staging area of the repository. These projects target the Espresso microprocessor (PowerPC 750-based) and the Cafe OS environment [README.md:105-110]().

*   **Captain Toad: Treasure Tracker**: Project `KinokoDecomp-S` targets the Wii U version of the game [README.md:110-110]().
*   **New Super Mario Bros. U**: Part of the broader `NSMB-Decomp` initiative [README.md:137-137]().

## Summary Table of Home Console Projects

| Console | Major Projects | Organizations |
| :--- | :--- | :--- |
| **N64** | SM64, OoT, MM, Mario Kart 64, Pokémon Stadium | `zeldaret`, `n64decomp`, `pret` |
| **GameCube** | Animal Crossing, Wind Waker, Twilight Princess, Pokémon XD | `doldecomp`, `zeldaret`, `TeamOrre` |
| **Wii** | Skyward Sword, Pokémon Battle Revolution, Rock Band 3 | `zeldaret`, `bgsamm` |
| **Wii U** | Captain Toad, New Super Mario Bros. U | `Moddimation`, `NSMB-Decomp` |

Sources: [README.md:44-137]()

---

# Page: Nintendo Switch & Xbox 360

# Nintendo Switch & Xbox 360

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section covers the most modern hardware platforms represented in the `awesome-game-decompilations` index. These platforms represent a significant shift in reverse engineering methodology, moving from the traditional assembly-to-C matching decompilations seen in 8-bit and 16-bit eras toward **Static Recompilation** and **High-Level Language (HLL)** reconstruction for AArch64 and PowerPC architectures.

## Nintendo Switch (AArch64)

Projects for the Nintendo Switch target the **ARMv8-A (AArch64)** architecture. Unlike older Nintendo consoles where projects aim for a bit-perfect `ROM` reconstruction, Switch projects often focus on reconstructing the `nso` (Nintendo Shared Object) binaries into readable C++ code that can be recompiled for the original hardware or used as a base for native PC ports.

### Key Switch Projects
The index tracks several high-profile titles for this platform, primarily driven by the `zeldaret` organization and independent contributors.

| Project Title | Repository Link | Focus |
| :--- | :--- | :--- |
| **Breath of the Wild** | [zeldaret/botw](https://github.com/zeldaret/botw) | Full C++ reconstruction of the `main` executable. |
| **Link's Awakening** | [Owen-Splat/las-decomp](https://github.com/Owen-Splat/las-decomp) | AArch64 decompilation of the 2019 remake. |
| **Lego City Undercover** | [Nintendocustom/Lego-City-Undercover-Decompilation](https://github.com/Nintendocustom/Lego-City-Undercover-Decompilation) | Modern AArch64 reconstruction. |

### Technical Implementation: Switch
Switch decompilation typically involves using tools like **Ghidra** or **IDA Pro** with specialized loaders to handle the `NSO` format. The goal is to produce C++ source that matches the compiler output of the original Nintendo SDK (often Clang-based).

**Sources:**
- [README.md:84-87]()

---

## Xbox 360 (Xenon/PowerPC)

The Xbox 360 section is unique within the repository for its heavy reliance on **Recompilation** (`Recomp`) projects. The Xbox 360 utilizes the **Xenon** processor, a 3-core PowerPC-based architecture. Due to the complexity of the Xenon ISA and the size of modern game executables (often several megabytes of code), the community has shifted toward static recompilation.

### The "Recomp" Phenomenon
Unlike traditional decompilation, which manually translates assembly to C, these projects often use automated or semi-automated tools to translate Xbox 360 PowerPC binaries into C code that can be compiled natively for x86_64. This allows games like *Sonic Unleashed* or *Halo 3* to run on modern PCs with significantly lower overhead than traditional emulation.

### Major Xbox 360 Projects

| Game | Repository | Type |
| :--- | :--- | :--- |
| **Sonic Unleashed** | [hedge-dev/UnleashedRecomp](https://github.com/hedge-dev/UnleashedRecomp) | Static Recompilation |
| **Halo 3 Delta** | [twist84/halo3_cache_release_recomp/](https://github.com/twist84/halo3_cache_release_recomp/) | Cache-based Recompilation |
| **Rock Band 3** | [ihatecompvir/band3_recomp](https://github.com/ihatecompvir/band3_recomp) | PowerPC to C Recompilation |
| **Ace Combat 6** | [sal063/AC6_recomp](https://github.com/sal063/AC6_recomp) | Static Binary Translation |

**Sources:**
- [README.md:89-103]()

---

## Data Flow & Architecture Comparison

The following diagram illustrates the difference in data flow between the Nintendo Switch "Matching Decompilation" approach and the Xbox 360 "Static Recompilation" approach as documented in the repository.

### Logic Flow: Decompilation vs. Recompilation
```mermaid
graph TD
    subgraph "Switch (AArch64 Decomp)"
        A["NSO Binary"] --> B["Disassembler/Decompiler (Ghidra/IDA)"]
        B --> C["Manual C++ Reconstruction"]
        C --> D["Matching Build (Original HW)"]
    end

    subgraph "Xbox 360 (Xenon Recomp)"
        E["XEX Binary (PowerPC)"] --> F["Static Recompiler (Toolchain)"]
        F --> G["Intermediate C Code"]
        G --> H["Native PC Executable (x86_64)"]
    end

    style D stroke-width:2px
    style H stroke-width:2px
```
**Sources:**
- [README.md:84-103]()

---

## Code Entity Space Mapping

This diagram bridges the conceptual "Game Project" to the specific GitHub entities and organizations listed in the index.

### Entity Relationship Diagram
```mermaid
classDiagram
    class "zeldaret" {
        +botw (Switch)
        +oot3d (3DS)
        +tp (GC/Wii)
    }
    class "hedge-dev" {
        +UnleashedRecomp (Xbox 360)
    }
    class "Nintendocustom" {
        +Lego-City-Undercover-Decompilation
    }
    class "Recomp Projects" {
        +AC6_recomp
        +band3_recomp
        +TiP-Recomp
        +reNut
    }

    "zeldaret" --|> "The Legend of Zelda: Breath of The Wild" : [README.md:86]()
    "hedge-dev" --|> "Sonic Unleashed" : [README.md:101]()
    "Nintendocustom" --|> "Lego City Undercover" : [README.md:85]()
    "Recomp Projects" --|> "Xbox 360 Section" : [README.md:89-103]()
```

**Sources:**
- [README.md:85-86]()
- [README.md:89-103]()

---

## Platform Summary Table

| Feature | Nintendo Switch | Xbox 360 |
| :--- | :--- | :--- |
| **Architecture** | ARMv8-A (AArch64) | Xenon (PowerPC) |
| **Primary Method** | Matching Decompilation | Static Recompilation |
| **Key Org** | `zeldaret` | Various (`hedge-dev`, `sal063`) |
| **Common Format** | `.nso` | `.xex` |
| **Notable Project** | `botw` | `UnleashedRecomp` |

**Sources:**
- [README.md:84-103]()

---

# Page: Key Contributing Organizations

# Key Contributing Organizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level overview of the primary engineering teams and GitHub organizations that form the backbone of the game reverse engineering community. These groups are responsible for the majority of the high-fidelity decompilation and disassembly projects indexed in this repository.

The index is largely built upon the foundational work of a few highly specialized teams, most notably **pret** and **zeldaret**, who have established the standards for "matching" decompilations—projects where the generated source code compiles into a byte-for-byte identical binary to the original retail release.

### Organization Hierarchy and Project Flow

The following diagram illustrates how major organizations relate to specific code entities and platforms within the index.

**Major Teams to Code Entity Mapping**
```mermaid
graph TD
    subgraph "pret (Pokémon)"
        A["pret/pokered"] --> B["Game Boy"]
        C["pret/pokeemerald"] --> D["GBA"]
        E["pret/pokediamond"] --> F["NDS"]
    end

    subgraph "zeldaret (Zelda)"
        G["zeldaret/oot"] --> H["N64"]
        I["zeldaret/tww"] --> J["GameCube"]
        K["zeldaret/botw"] --> L["Switch"]
    end

    subgraph "doldecomp (GameCube/Wii)"
        M["doldecomp/mkdd"] --> J
        N["doldecomp/melee"] --> J
    end

    subgraph "n64decomp"
        O["n64decomp/sm64"] --> H
        P["n64decomp/mk64"] --> H
    end
```
Sources: [README.md:23-24](), [README.md:36-41](), [README.md:52-61](), [README.md:66-68](), [README.md:86-86](), [README.md:116-118]()

---

### pret — Pokémon Reverse Engineering Team
The **pret** organization is the single largest contributor to the index by volume of projects. They specialize in both disassemblies for 8-bit systems and full C decompilations for 32-bit handhelds. Their work spans the entire history of the Pokémon franchise from the original Game Boy titles through the Nintendo DS era.

*   **Primary Focus:** Pokémon franchise (Mainline and Spin-offs).
*   **Key Platforms:** Game Boy, Game Boy Color, Game Boy Advance, Nintendo DS, and Nintendo 64.
*   **Notable Repositories:** `pokered`, `pokecrystal`, `pokeemerald`, and `pokediamond`.

For details on their specific projects and methodology, see [pret — Pokémon Reverse Engineering Team](#3.1).

Sources: [README.md:22-32](), [README.md:36-41](), [README.md:48-49](), [README.md:66-69]()

---

### zeldaret, doldecomp & Other Major Teams
While `pret` focuses on Pokémon, several other organizations dominate the landscape for Nintendo's home consoles and other major first-party franchises.

#### zeldaret
Dedicated to *The Legend of Zelda* series, this group maintains some of the most complex decompilation projects in existence, covering titles from the N64 (`oot`, `mm`) to the modern AArch64 architecture of the Nintendo Switch (`botw`).

#### doldecomp
Focuses primarily on the "DOL" executable format used by the Nintendo GameCube and Wii. They host critical projects for the competitive gaming community, such as *Super Smash Bros. Melee* and *Mario Kart: Double Dash!!*.

#### Franchise-Specific Teams
*   **mariopartyrd:** An exhaustive effort to decompile the *Mario Party* series across nearly a decade of releases (titles 1 through 9).
*   **n64decomp:** Responsible for the landmark `sm64` (Super Mario 64) project, which served as a catalyst for the modern decompilation movement.
*   **projectPiki:** Dedicated to the *Pikmin* series on GameCube and Wii.

For details on these teams and their associated repositories, see [zeldaret, doldecomp & Other Major Teams](#3.2).

**Organization and Repository Identification**
| Organization | Primary Namespace | Key Code Entities |
| :--- | :--- | :--- |
| **zeldaret** | `zeldaret/` | `oot`, `mm`, `tp`, `tww`, `botw`, `tmc`, `ss`, `ph` |
| **doldecomp** | `doldecomp/` | `mkdd`, `sms`, `melee`, `brawl`, `ttyd` |
| **mariopartyrd**| `mariopartyrd/` | `marioparty1` through `marioparty9`, `mariopartyds` |
| **n64decomp** | `n64decomp/` | `sm64`, `mk64` |
| **primedecomp** | `primedecomp/` | `prime`, `echoes` |

Sources: [README.md:45-52](), [README.md:60-61](), [README.md:70-71](), [README.md:78-79](), [README.md:82-82](), [README.md:86-86](), [README.md:116-130]()

---

# Page: pret — Pokémon Reverse Engineering Team

# pret — Pokémon Reverse Engineering Team

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Pokémon Reverse Engineering Team (pret) is the single largest contributor to the `awesome-game-decompilations` index, maintaining a vast catalog of projects spanning four generations of Nintendo handheld and home consoles. Their work focuses on byte-for-byte matching decompilations and disassemblies, providing a foundational resource for the Pokémon research and ROM hacking communities [README.md:21-69]().

## Organization Scope and Projects

pret's projects are categorized by the target hardware's architecture, ranging from the Z80-like Sharp LR35902 of the Game Boy to the ARM9/ARM7 dual-core architecture of the Nintendo DS.

### 8-bit Handhelds (Game Boy & Game Boy Color)
The earliest pret projects are primarily disassemblies that have been meticulously commented and structured to allow for bit-perfect reconstruction of the original ROMs.

| Project | Platform | Repository Link |
| :--- | :--- | :--- |
| `pokered` | Game Boy | [pret/pokered](https://github.com/pret/pokered) |
| `pokeyellow` | Game Boy | [pret/pokeyellow](https://github.com/pret/pokeyellow) |
| `pokegold-spaceworld` | Game Boy | [pret/pokegold-spaceworld](https://github.com/pret/pokegold-spaceworld) |
| `pokecrystal` | GBC | [pret/pokecrystal](https://github.com/pret/pokecrystal) |
| `pokegold` | GBC | [pret/pokegold](https://github.com/pret/pokegold) |
| `pokepinball` | GBC | [pret/pokepinball](https://github.com/pret/pokepinball) |
| `poketcg` | GBC | [pret/poketcg](https://github.com/pret/poketcg) |
| `poketcg2` | GBC | [pret/poketcg2](https://github.com/pret/poketcg2) |

**Sources:** [README.md:22-32]()

### 32-bit Handhelds (Game Boy Advance)
The GBA era marked a transition to C-based decompilations. These projects use modern toolchains (like `devkitARM`) to compile C source code into binaries that match the original retail cartridges.

| Project | Repository Link |
| :--- | :--- |
| `pokeemerald` | [pret/pokeemerald](https://github.com/pret/pokeemerald) |
| `pokefirered` | [pret/pokefirered](https://github.com/pret/pokefirered) |
| `pokeruby` | [pret/pokeruby](https://github.com/pret/pokeruby) |
| `pmd-red` | [pret/pmd-red](https://github.com/pret/pmd-red) |
| `pokepinballrs` | [pret/pokepinballrs](https://github.com/pret/pokepinballrs) |

**Sources:** [README.md:36-41]()

### Nintendo DS & N64
pret also maintains significant projects for the Nintendo DS (ARM architecture) and Nintendo 64 (MIPS architecture).

*   **Nintendo 64:** `pokestadium` and `pokestadiumgs` (Stadium 2) [README.md:48-49]().
*   **Nintendo DS:** High-fidelity decompilations of the Generation 4 titles, including `pokediamond`, `pokeheartgold`, `pokeplatinum`, and the spin-off `pmd-sky` (Explorers of Sky) [README.md:66-69]().

---

## Technical Implementation: GBA Decompilation Flow

The pret GBA projects (e.g., `pokeemerald`) serve as the gold standard for C decompilation. The data flow involves separating the game's logic (C code) from its static assets (graphics, audio, and map data).

### Entity Mapping: Logic to Code
This diagram maps high-level game systems to the specific code entities found within the `pokeemerald` and `pokefirered` structures.

**Logic to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Overworld Movement"]
        B["Battle Engine"]
        C["Save Data Management"]
        D["Script Execution"]
    end

    subgraph "Code Entity Space (pret/pokeemerald)"
        A --> E["src/field_player_avatar.c"]
        B --> F["src/battle_main.c"]
        B --> G["src/battle_util.c"]
        C --> H["src/save.c"]
        D --> I["src/script.c"]
        D --> J["asm/macros/event.inc"]
    end
```
**Sources:** [README.md:36-38]()

### Build Process and Asset Integration
The build system relies on `GNU Make` and custom tools (like `gbagfx`) to transform human-readable source and PNG assets into a ROM.

**Data Flow: Source to ROM**
```mermaid
graph LR
    subgraph "Source Assets"
        SRC["C Source (*.c)"]
        ASM["Assembly (*.s)"]
        IMG["Graphics (*.png)"]
        DATA["Data (*.json/*.inc)"]
    end

    subgraph "Build Tools"
        CC["arm-none-eabi-gcc"]
        AS["arm-none-eabi-as"]
        GFX["gbagfx"]
    end

    subgraph "Output"
        OBJ["Object Files (*.o)"]
        ELF["Linked ELF"]
        ROM["Final ROM (*.gba)"]
    end

    SRC --> CC --> OBJ
    ASM --> AS --> OBJ
    IMG --> GFX --> DATA
    DATA --> ASM
    OBJ --> ELF
    ELF --> ROM
```
**Sources:** [README.md:36-41]()

---

## Key Organization Impact

pret's influence on the decompilation community is characterized by:

1.  **Standardization:** Establishing the "matching" requirement, where the compiled output must be bit-for-bit identical to the original retail ROM to prove accuracy.
2.  **Tooling:** Development of shared tools like `binutils` forks and asset extractors that are now used by other organizations such as `zeldaret` and `doldecomp`.
3.  **Documentation:** Extensive header files and symbol naming conventions that have turned opaque binaries into readable documentation of Game Freak's internal development styles.

**Sources:** [README.md:1-2](), [README.md:21-69]()

---

# Page: zeldaret, doldecomp & Other Major Teams

# zeldaret, doldecomp & Other Major Teams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the major collaborative organizations and technical teams that form the backbone of the game decompilation community. These groups, such as **zeldaret**, **doldecomp**, and **mariopartyrd**, are responsible for some of the most complex reverse-engineering efforts in the index, spanning multiple console generations and architectural shifts.

## The zeldaret Organization

The Zelda Reverse Engineering Team (**zeldaret**) is one of the most prolific groups in the scene, maintaining projects that span from the Nintendo 64 to the Nintendo Switch. Their primary objective is creating byte-for-byte matching decompilations in C or C++.

### Project Scope and Architecture
The team manages projects across diverse instruction sets, including MIPS (N64), PowerPC (GameCube/Wii), ARM (GBA/DS), and AArch64 (Switch).

| Project | Platform | Architecture | Repository Link |
| :--- | :--- | :--- | :--- |
| Ocarina of Time | N64 | MIPS | [README.md:52-52]() |
| Majora's Mask | N64 | MIPS | [README.md:50-50]() |
| The Minish Cap | GBA | ARM7TDMI | [README.md:42-42]() |
| Twilight Princess | GC/Wii | PowerPC | [README.md:60-60]() |
| Wind Waker | GameCube | PowerPC | [README.md:61-61]() |
| Skyward Sword | Wii | PowerPC | [README.md:78-78]() |
| Phantom Hourglass| DS | ARM9/ARM7 | [README.md:70-70]() |
| Ocarina of Time 3D| 3DS | ARM11 | [README.md:82-82]() |
| Breath of the Wild| Switch | AArch64 | [README.md:86-86]() |
| Animal Forest | N64 | MIPS | [README.md:45-45]() |

### Data Flow: Virtual Console Integration
A notable technical effort by zeldaret is the `oot-vc` project, which explores the relationship between the original N64 binary and the Wii Virtual Console emulator.

**Diagram: zeldaret N64 to Wii VC Pipeline**
```mermaid
graph LR
    subgraph "N64_Source"
        A["zeldaret/oot"]
    end
    
    subgraph "Wii_Environment"
        B["zeldaret/oot-vc"]
        C["N64_Emulator_Binary"]
    end

    A -- "Matching_Code" --> B
    C -- "Embedded_ROM" --> B
    B -- "Analysis" --> D["Cross-Platform_Consistency"]
```
**Sources:** [README.md:52-52](), [README.md:108-108]()

---

## The doldecomp Organization

The **doldecomp** group focuses primarily on the GameCube and Wii era, specifically targeting the Dolphin emulator's namesake format (`.dol` executables). Their projects are characterized by a heavy reliance on the PowerPC architecture.

### Key Projects
*   **Mario Kart: Double Dash!!**: A major effort to decompile the GameCube's flagship racer [README.md:118-118]().
*   **Super Mario Sunshine**: Decompilation of the core 3D Mario title for GameCube [README.md:144-144]().
*   **Super Smash Bros. Melee/Brawl**: Efforts targeting the competitive Smash community [README.md:154-155]().
*   **Paper Mario: The Thousand-Year Door**: A high-profile RPG decompilation [README.md:142-142]().

### doldecomp-Adjacent Teams
Several teams work closely with or utilize the tooling developed by doldecomp, focusing on third-party titles for the same hardware:
*   **Sonic Team Decomps**: Includes *Sonic Adventure DX* [README.md:213-213]() and *Sonic Riders* [README.md:223-223]().
*   **Gekitou Ninja Taisen**: *Naruto: Gekitou Ninja Taisen! 4* [README.md:175-175]().

**Sources:** [README.md:118-118](), [README.md:142-142](), [README.md:144-144](), [README.md:154-155](), [README.md:175-175](), [README.md:213-213](), [README.md:223-223]()

---

## Specialized Franchise Teams

### mariopartyrd
This team is dedicated to the comprehensive decompilation of the *Mario Party* series. Their work spans the N64, GameCube, Wii, and DS platforms, maintaining a consistent methodology across nearly a decade of game releases.

*   **N64 Era**: Mario Party 1, 2, 3 [README.md:121-123]().
*   **GameCube Era**: Mario Party 4, 5, 6, 7 [README.md:124-127]().
*   **Wii Era**: Mario Party 8, 9 [README.md:128-129]().
*   **Handheld**: Mario Party DS [README.md:130-130]().

### primedecomp
Focused on the *Metroid Prime* series developed by Retro Studios. These projects are technically significant due to the use of a proprietary engine that evolved between the first and second entries.
*   **Metroid Prime**: [README.md:168-168]()
*   **Metroid Prime 2: Echoes**: [README.md:169-169]()

### projectPiki
A dedicated group for the *Pikmin* series, covering both original GameCube releases and their Wii "New Play Control!" ports.
*   **Pikmin 1 & 2 (GC)**: [README.md:178-179]()
*   **Pikmin 1 & 2 (Wii)**: [README.md:180-181]()

**Sources:** [README.md:121-130](), [README.md:168-169](), [README.md:178-181]()

---

## Code Entity Space Mapping

The following diagram maps major organization names to their specific repository entities and target platforms as defined in the index.

**Diagram: Organization to Repository Mapping**
```mermaid
graph TD
    subgraph "Organization_Namespace"
        Z["zeldaret"]
        D["doldecomp"]
        M["mariopartyrd"]
        P["primedecomp"]
    end

    subgraph "Repository_Entities"
        Z1["zeldaret/oot"]
        Z2["zeldaret/mm"]
        Z3["zeldaret/botw"]
        
        D1["doldecomp/mkdd"]
        D2["doldecomp/sms"]
        
        M1["mariopartyrd/marioparty"]
        M2["mariopartyrd/mariopartyds"]
        
        P1["primedecomp/prime"]
    end

    Z --> Z1
    Z --> Z2
    Z --> Z3
    
    D --> D1
    D --> D2
    
    M --> M1
    M --> M2
    
    P --> P1
```
**Sources:** [README.md:50-52](), [README.md:86-86](), [README.md:118-118](), [README.md:121-130](), [README.md:144-144](), [README.md:168-168]()

### Technical Implementation Comparison

| Team | Primary Language | Toolchain Focus | Target Accuracy |
| :--- | :--- | :--- | :--- |
| **zeldaret** | C / C++ | IDO (N64), GCC (Switch) | Byte-for-byte Matching |
| **doldecomp** | C++ | MWCC (Metrowerks CodeWarrior) | Byte-for-byte Matching |
| **n64decomp** | C | IDO 5.3 / 7.1 | Functional & Matching |
| **projectPiki**| C++ | MWCC | Functional Matching |

**Sources:** [README.md:52-52](), [README.md:116-116](), [README.md:118-118](), [README.md:178-178]()

---

# Page: Project Type Reference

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

# Page: Decompilations

# Decompilations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



A **decompilation** in the context of this repository refers to the process of transforming a game's compiled binary executable back into a high-level, human-readable source language (typically C or C++). The primary technical objective of the projects listed here is to achieve a **byte-for-byte matching build**, where the source code, when compiled with the original compiler and flags, produces an identical binary to the one found on the retail media [README.md:1-2]().

## Technical Definition and Scope

Unlike disassemblies, which result in assembly code, or recompilations, which translate binaries for modern hardware, decompilations focus on recovering the original logic and data structures in a way that is portable and modifiable.

### The Matching Build Workflow
The decompilation process generally follows a specific data flow to ensure accuracy:
1.  **Extraction**: Assets and binary data are extracted from the original ROM or disc.
2.  **Disassembly**: The binary is converted to assembly to identify function boundaries.
3.  **Decompilation**: Assembly logic is manually or semi-automatically rewritten in C/C++.
4.  **Verification**: The new source is compiled and compared against the original binary using checksums (e.g., MD5 or SHA1).

### Decompilation Data Flow
The following diagram illustrates the typical architecture of a matching decompilation project, such as those managed by `zeldaret` or `n64decomp`.

**Decompilation Pipeline: Binary to Source**
```mermaid
graph TD
    subgraph "Input Space"
        A["Original ROM/Binary"]
    end

    subgraph "Processing Space"
        B["Splits/LD Scripts"]
        C["Disassembler (mipsutils/capstone)"]
        D["Decompiler (Dolphin/Manually)"]
    end

    subgraph "Code Entity Space"
        E["C/C++ Source Files (.c, .h)"]
        F["Asset Data (.s, .bin)"]
        G["Compiler (IDO/GCC/MWCC)"]
    end

    subgraph "Validation"
        H["Target Binary (build/game.z64)"]
        I["Non-Matching (Diff)"]
        J["Matching (Byte-for-byte)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> G
    F --> G
    G --> H
    H -- "Checksum Comparison" --> I
    H -- "Checksum Comparison" --> J
```
**Sources:** [README.md:1-2](), [README.md:52-53](), [README.md:116-116]()

---

## Prominent Decompilation Projects

The repository indexes several landmark projects that have set the standard for the community. These projects often serve as the foundation for native ports and advanced modding tools.

### Nintendo 64 Standard-Bearers
The N64 era is the most active for high-level C decompilations due to the use of the MIPS architecture and the IDO compiler, which allows for precise matching.

| Project | Repository Link | Organization |
| :--- | :--- | :--- |
| **Super Mario 64** | [n64decomp/sm64](https://github.com/n64decomp/sm64) | n64decomp |
| **Ocarina of Time** | [zeldaret/oot](https://github.com/zeldaret/oot) | zeldaret |
| **Majora's Mask** | [zeldaret/mm](https://github.com/zeldaret/mm) | zeldaret |
| **Paper Mario** | [pmret/papermario](https://github.com/pmret/papermario) | pmret |
| **Mario Kart 64** | [n64decomp/mk64](https://github.com/n64decomp/mk64) | n64decomp |

**Sources:** [README.md:50-52](), [README.md:116-116](), [README.md:144-144]()

### GameCube and Wii (PowerPC)
These projects typically target the Metrowerks CodeWarrior (MWCC) compiler. The `doldecomp` and `primedecomp` organizations are the primary drivers here.

*   **Metroid Prime 1 & 2**: Managed by `primedecomp`, focusing on the complex engine structures of Retro Studios [README.md:149-150]().
*   **The Legend of Zelda: Twilight Princess / Wind Waker**: Large-scale efforts by `zeldaret` to document the Evolution of the Zelda engine on GC/Wii [README.md:60-61]().
*   **Mario Kart: Double Dash!!**: A key project under `doldecomp` [README.md:118-118]().

### Third-Party and PC Classics
Beyond Nintendo platforms, several high-profile third-party games have seen full decompilations, often resulting in "Source Ports" that run natively on modern OSs.

*   **Diablo (Devilution)**: A complete reconstruction of the original source code, enabling the game to run on modern systems with bug fixes [README.md:204-204]().
*   **Castlevania: Symphony of the Night**: The `sotn-decomp` project targets the PlayStation (MIPS) binary [README.md:179-179]().
*   **Crash Team Racing (CTR-ModSDK)**: A decompilation effort for the PS1 classic [README.md:188-188]().

---

## Technical Architecture: Code Entity Mapping

The following diagram bridges the gap between the conceptual game systems and the specific code entities found in major decompilation projects like `sm64` or `oot`.

**System to Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Systems"
        Sys_Actor["Actor/Entity System"]
        Sys_Physics["Physics & Collision"]
        Sys_Audio["Audio Engine"]
    end

    subgraph "Code Entity Space"
        Func_Init["Init Functions (e.g., Player_Init)"]
        Struct_Actor["Actor Struct (e.g., struct Actor)"]
        File_Collision["Collision Headers (e.g., collision.h)"]
        Class_Audio["Audio Driver (e.g., external.c)"]
    end

    Sys_Actor --- Struct_Actor
    Sys_Actor --- Func_Init
    Sys_Physics --- File_Collision
    Sys_Audio --- Class_Audio
```
**Sources:** [README.md:50-52](), [README.md:144-144]()

## AI Involvement in Decompilations
Some projects in the index utilize AI-assisted tools for code generation or pattern matching. These are explicitly marked with the `⚠️` emoji to inform users who may have preferences regarding AI-generated code [README.md:7-9]().

**Examples of AI-involved Decompilations:**
*   **Battle City** (NES) [README.md:18-18]()
*   **Body Harvest** (N64) [README.md:46-46]()
*   **Star Fox Adventures** (GameCube) [README.md:58-58]()
*   **The Sims 2** (GameCube) [README.md:59-59]()

**Sources:** [README.md:7-9](), [README.md:18-18](), [README.md:46-46](), [README.md:58-59]()

---

# Page: Recompilations

# Recompilations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Recompilation represents a modern alternative to traditional emulation and source-level decompilation. Unlike decompilation, which seeks to transform binary data back into human-readable C/C++ code for byte-for-byte matching, recompilation focuses on **binary translation**. This process involves translating the original game's machine code (e.g., PowerPC or MIPS) into code that can execute natively on modern architectures (e.g., x86_64 or AArch64) without the overhead of a full system emulator [README.md:2]().

## Technical Implementation

Recompilation projects typically employ one of two strategies: **Static Binary Translation** or **Dynamic Binary Translation**. 

1.  **Static Translation**: The original executable is analyzed and translated into a new native executable before runtime. This allows for extensive optimization and integration with modern graphics APIs (DirectX 12, Vulkan).
2.  **Dynamic Translation**: Code is translated at runtime, often used in hybrid approaches where performance-critical loops are recompiled while less frequent code paths are interpreted.

### The Xbox 360 Ecosystem
The Xbox 360 (Xenon/PowerPC) section of the repository is the primary hub for this technique [README.md:89-103](). Because the Xbox 360 uses a complex PowerPC architecture, traditional matching decompilation is significantly more difficult than for MIPS-based systems like the N64. Recompilation allows developers to achieve native performance and high-resolution rendering by wrapping the original game logic in a modern runtime.

### Recompilation Logic Flow
The following diagram illustrates how a recompilation project like `Zelda64Recomp` or `UnleashedRecomp` bridges the gap between the original binary and modern hardware.

**Binary Translation and Native Execution Flow**
```mermaid
graph TD
    subgraph "Original Assets"
        A["Original Game Binary (PPC/MIPS)"]
        B["Game Assets (Textures/Models)"]
    end

    subgraph "Recompilation Toolchain"
        C["Static/Dynamic Translator"]
        D["Function Wrapper Layer"]
    end

    subgraph "Native Execution Space"
        E["x86_64 / AArch64 Machine Code"]
        F["Modern Renderer (Vulkan/DX12)"]
        G["Native OS Input/Audio APIs"]
    end

    A --> C
    C --> E
    B --> F
    D --> E
    E --> G
    F --> G
```
Sources: [README.md:51](), [README.md:90](), [README.md:101]()

## Key Recompilation Projects

The repository tracks several high-profile recompilation efforts, particularly those targeting the Xenon (Xbox 360) and MIPS (N64) architectures.

| Project Name | Repository Identifier | Architecture | Focus |
|:---|:---|:---|:---|
| **Sonic Unleashed** | `UnleashedRecomp` | PowerPC (Xenon) | Native PC execution |
| **Zelda: Majora's Mask** | `Zelda64Recomp` | MIPS | Native Port with Enhancements |
| **Ace Combat 6** | `AC6_recomp` | PowerPC (Xenon) | Fires of Liberation PC Port |
| **Rock Band 3** | `band3_recomp` | PowerPC (Xenon) | Xbox 360 version recompilation |
| **Halo 3 Delta** | `halo3_cache_release_recomp` | PowerPC (Xenon) | Cache-based recompilation |

### System Mapping: Code Entities to Platforms
This diagram maps specific recompilation projects to their target architectures and the codebases that facilitate the translation.

**Recompilation Project Architecture Mapping**
```mermaid
graph LR
    subgraph "PowerPC / Xenon (Xbox 360)"
        direction TB
        X1["UnleashedRecomp"]
        X2["AC6_recomp"]
        X3["band3_recomp"]
        X4["re-gh2"]
    end

    subgraph "MIPS (N64)"
        direction TB
        M1["Zelda64Recomp"]
    end

    subgraph "Native Runtimes"
        R1["DirectX 12 / Vulkan"]
        R2["XAudio2 / SDL2"]
    end

    X1 & X2 & X3 & X4 --> R1
    M1 --> R1
    X1 & X4 --> R2
```
Sources: [README.md:51](), [README.md:90](), [README.md:97](), [README.md:99](), [README.md:101]()

## Why Recompilation?

Recompilation is often chosen over traditional decompilation for specific technical reasons:

*   **Architectural Complexity**: The Xbox 360's Xenon processor is a multi-core PowerPC chip. Recompiling the binary instructions directly is often more feasible than manually reconstructing C++ source code that matches the original compiler's output [README.md:89-103]().
*   **Performance**: Unlike emulators (e.g., Xenia or Project64), which must interpret instructions or use JIT (Just-In-Time) compilation every time the game runs, a static recompilation produces a native executable that runs with near-zero overhead [README.md:51]().
*   **Moddability**: Projects like `Zelda64Recomp` allow for the injection of new features (high frame rates, wide-screen support, and ray tracing) by intercepting the translated function calls and redirecting them to modern graphics pipelines [README.md:51]().

## Comparison Table: Decompilation vs. Recompilation

| Feature | Decompilation | Recompilation |
|:---|:---|:---|
| **Primary Goal** | Human-readable source code | Native execution on modern HW |
| **Matching Requirement** | Byte-for-byte matching | Functional equivalence |
| **Common Platforms** | N64, GBA, PS1 | Xbox 360, N64 |
| **Portability** | High (can be compiled for anything) | Medium (depends on translator) |
| **Example** | `sm64`, `oot` | `UnleashedRecomp`, `Zelda64Recomp` |

Sources: [README.md:2](), [README.md:51-52](), [README.md:101](), [README.md:116]()

---

# Page: Disassemblies

# Disassemblies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page defines and explores the "Disassembly" project type within the `awesome-game-decompilations` index. Unlike decompilations, which aim for high-level source code (C/C++), a disassembly focuses on translating binary machine code back into human-readable assembly language.

## Purpose and Scope

Disassembly projects are primarily used for older 8-bit and 16-bit architectures where the mapping between machine code and assembly is nearly 1:1, making high-level decompilation less practical or unnecessary for achieving a "matching" build [README.md:1-2](). These projects serve as the foundation for ROM hacking, bug fixing, and documenting the inner workings of classic titles.

### Key Characteristics
*   **Target Language:** Assembly (e.g., MOS 6502, Z80, LR35902).
*   **Architecture Focus:** Predominantly 8-bit (NES, Game Boy) and 16-bit (SNES) systems.
*   **Build Goal:** Often targets a "matching" binary where the assembled code is byte-for-byte identical to the original retail ROM.

## Technical Implementation and Data Flow

The workflow for a disassembly project involves passing a retail binary through a disassembler (like `mgbdis` for Game Boy or custom scripts for NES) to generate a series of `.asm` or `.s` files. These files are then manually labeled—replacing raw memory addresses with meaningful function and variable names.

### Disassembly Logic Flow

The following diagram illustrates the transformation from a retail binary to a labeled, buildable disassembly project.

**Binary to Assembly Transformation**
```mermaid
graph TD
    subgraph "Input Space"
        A["Retail ROM (.nes, .gb, .sfc)"]
    end

    subgraph "Processing Space"
        B["Disassembler Engine"]
        C["Symbol Mapping (labels.txt)"]
        D["Manual Annotation"]
    end

    subgraph "Code Entity Space"
        E["Main.asm"]
        F["Bank_00.asm"]
        G["Variables.asm"]
    end

    A --> B
    B --> E
    B --> F
    C --> D
    D --> E
    D --> F
    D --> G
```
**Sources:** [README.md:17-33]()

## Architecture Rationale: Why Disassembly?

For systems like the NES (MOS 6502) or Game Boy (LR35902), the original games were almost exclusively written in assembly language. Decompiling these to C often results in "synthetic" code that does not represent the original developer's intent and can be less efficient than the original assembly.

| System | CPU Architecture | Primary Project Type | Example |
| :--- | :--- | :--- | :--- |
| **NES / Famicom** | MOS 6502 | Disassembly | `dr-mario-disassembly` |
| **Game Boy** | Sharp LR35902 | Disassembly | `pokered` |
| **SNES** | Ricoh 5A22 | Disassembly | `donkey-kong-country` |
| **N64 / GCN** | MIPS / PowerPC | Decompilation | `sm64`, `oot` |

**Sources:** [README.md:17-43](), [README.md:111-118]()

## Notable Examples

The index tracks several high-profile disassemblies, particularly within the NES and Game Boy sections.

### NES / Famicom Disassemblies
*   **Dr. Mario:** A comprehensive disassembly of the NES classic [README.md:19]().
*   **Battle City:** Noted for its use of AI in the process, marked with the `⚠️` disclosure [README.md:18]().
*   **Balloon Fight / Donkey Kong:** Foundational NES titles typically preserved via assembly.

### Game Boy & Game Boy Color
The `pret` (Pokémon Reverse Engineering Team) organization is the primary contributor in this space, maintaining disassemblies for the early Pokémon generations.

*   **Pokémon Red/Blue/Yellow:** High-quality disassemblies for the original GB hardware [README.md:23-24]().
*   **Pokémon Gold/Silver/Crystal:** Disassemblies targeting the GBC, including the 1997 SpaceWorld Demo [README.md:22-28]().

### Mapping Systems to Code Entities

The following diagram bridges the "Natural Language" platform names to the specific "Code Entities" (GitHub repositories) found in the index.

**Platform to Repository Mapping**
```mermaid
graph LR
    subgraph "Natural Language (Platforms)"
        NES["NES / Famicom"]
        GB["Game Boy"]
        GBC["Game Boy Color"]
    end

    subgraph "Code Entity Space (Repositories)"
        VGR["vgrichina/battlecity"]
        NOS["Nostaljipi/dr-mario-disassembly"]
        PRED["pret/pokered"]
        PYEL["pret/pokeyellow"]
        PCRY["pret/pokecrystal"]
        PGOL["pret/pokegold"]
    end

    NES --- VGR
    NES --- NOS
    GB --- PRED
    GB --- PYEL
    GBC --- PCRY
    GBC --- PGOL
```
**Sources:** [README.md:17-33]()

## AI Involvement in Disassemblies

As per the repository's transparency policy, disassemblies that utilize AI-assisted tools for labeling or logic reconstruction are disclosed.

*   **Battle City:** [README.md:18]() is the primary example of an AI-disclosed disassembly in the NES section.
*   **Policy:** AI projects are allowed to ensure end-users can find all relevant works, provided they are marked with the `⚠️` emoji [README.md:7-9]().

**Sources:** [README.md:7-9](), [README.md:18]()

---

# Page: The Uncategorised Section

# The Uncategorised Section

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Uncategorised Section** serves as the primary staging buffer for the `awesome-game-decompilations` repository. While the repository aims to organize projects by hardware platform (e.g., [README.md:17-104]()), the sheer volume of active reverse engineering efforts has resulted in a significant backlog of over 300 entries currently residing in this temporary space [README.md:105-107]().

This section is technically a "catch-all" where new submissions are placed before being audited for the AI disclosure policy [README.md:7-9]() and formally moved into the console-specific hierarchy. It contains some of the most high-profile projects in the scene, including the complete works of major organizations like `mariopartyrd`, `projectPiki`, and `doldecomp`.

### Staging Pipeline Logic

The following diagram illustrates how projects move from the Uncategorised buffer into the formal index structure.

**Diagram: Entry Promotion Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["New Project Submission"] --> B["Uncategorised Section"]
    end

    subgraph "Code Entity Space (README.md)"
        B --> C{"AI Audit Check"}
        C -- "Uses AI" --> D["Apply '⚠️' Emoji"]
        C -- "Human Only" --> E["Standard Format"]
        D --> F["Console-Specific Header"]
        E --> F["Console-Specific Header"]
        F --> G["Alphabetical Sorting"]
    end

    style B stroke-width:4px
```
Sources: [README.md:7-9](), [README.md:105-107]()

---

### Nintendo First-Party Franchises
The largest cluster within the Uncategorised section consists of Nintendo's core franchises. These projects are often highly sophisticated decompilations aiming for byte-for-byte matching builds. 

Notable groupings include:
*   **Super Mario & Mario Kart:** Entries spanning from `mk64` [README.md:116]() to modern titles like `smo` (Super Mario Odyssey).
*   **Mario Party:** A nearly complete series run (1–9 and DS) maintained by the `mariopartyrd` organization [README.md:121-130]().
*   **Pikmin & Kirby:** Extensive coverage of the GameCube and Wii eras via `projectPiki` and `doldecomp`.

For a full breakdown of these first-party projects, see **[Mario & Nintendo First-Party Franchise Projects](#5.1)**.

Sources: [README.md:110-140](), [README.md:144-150]()

---

### Third-Party & Multi-Platform Projects
Outside of the Nintendo ecosystem, the Uncategorised section tracks a vast array of PC, PlayStation, and Sega titles. This area is characterized by a mix of traditional decompilations and modern "Recomp" (recompilation) projects that target native execution on modern operating systems.

Key highlights include:
*   **Sonic the Hedgehog:** A massive collection including `sadx`, `sonicriders`, and the `UnleashedRecomp` project [README.md:101]().
*   **Action & Horror:** Foundational series such as *Resident Evil*, *Metal Gear Solid*, and *Castlevania*.
*   **PC Classics:** Projects like `devilution` (Diablo) and various *Tomb Raider* implementations.

For a detailed catalog of these titles, see **[Third-Party & Multi-Platform Projects](#5.2)**.

Sources: [README.md:101](), [README.md:180-210]() (approximate range based on context)

---

### Structural Organization of the Buffer

The buffer is loosely organized by franchise even within the Uncategorised block to facilitate eventual migration. The following table highlights the major organizational entities found in this section.

| Organization / Group | Primary Focus | Key Repository Identifiers |
|:---|:---|:---|
| `mariopartyrd` | Mario Party Series | `marioparty`, `marioparty2` ... `mariopartyds` |
| `doldecomp` | GameCube/Wii | `mkdd`, `sms`, `kar` |
| `projectPiki` | Pikmin Series | `pikmin`, `pikmin2`, `pik1wii` |
| `zeldaret` | Zelda Series | `oot-vc`, `botw`, `tmc` |

**Diagram: Repository Linkage Map**
```mermaid
graph LR
    subgraph "Uncategorised Entities"
        U["README.md:105"] -- "links to" --> MP["mariopartyrd/marioparty"]
        U -- "links to" --> DK["n64decomp/mk64"]
        U -- "links to" --> DD["doldecomp/mkdd"]
        U -- "links to" --> PK["projectPiki/pikmin"]
    end

    MP -- "Staging for" --> C1["Nintendo 64 / GameCube"]
    DK -- "Staging for" --> C1
    DD -- "Staging for" --> C1
    PK -- "Staging for" --> C1
```
Sources: [README.md:116-130](), [README.md:144-147]()

---

# Page: Mario & Nintendo First-Party Franchise Projects

# Mario & Nintendo First-Party Franchise Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section catalogs the dense cluster of Nintendo first-party franchise projects currently residing in the **Uncategorised** section of the repository. While many flagship titles like *Super Mario 64* or *Ocarina of Time* have been moved to their respective console sections, a significant volume of first-party intellectual property—including the complete *Mario Kart* and *Mario Party* lineages—remains in the staging area for further classification.

## The Mario Kart Series
The repository tracks decompilation efforts for every major entry in the *Mario Kart* series across multiple generations, from the Nintendo 64 to the Wii. These projects typically aim for byte-for-byte matching binaries, utilizing the `m2c` or `decomp-toolkit` (dtk) workflows common in the Nintendo reverse engineering community.

| Game Title | Project Link | Key Repository |
|:---|:---|:---|
| Mario Kart 64 | [mk64](https://github.com/n64decomp/mk64) | `n64decomp/mk64` |
| Mario Kart: Super Circuit | [mksc](https://github.com/jellees/mksc) | `jellees/mksc` |
| Mario Kart: Double Dash!! | [mkdd](https://github.com/doldecomp/mkdd) | `doldecomp/mkdd` |
| Mario Kart DS | [mkds-re](https://github.com/XorTroll/mkds-re) | `XorTroll/mkds-re` |
| Mario Kart Wii | [mkw](https://github.com/riidefi/mkw) | `riidefi/mkw` |

### Mario Kart Implementation Flow
The following diagram illustrates the typical data flow for a *Mario Kart* decompilation (specifically targeting the GameCube/Wii era titles like `mkdd` and `mkw`).

**Diagram: Mario Kart Decompilation Pipeline**
```mermaid
graph TD
    subgraph "Binary Analysis"
        "DOL_Binary"["Game.dol / StaticR.rel"]
        "Symbol_Map"["Symbols.txt / Map File"]
    end

    subgraph "Decompilation Tools"
        "DTK"["decomp-toolkit (dtk)"]
        "M2C"["m2c (MIPS/PPC to C)"]
    end

    subgraph "Source Entities"
        "C_Source"["C/C++ Source Files"]
        "Header_Files"["Include/Headers (.h)"]
    end

    "DOL_Binary" --> "DTK"
    "Symbol_Map" --> "DTK"
    "DTK" --> "M2C"
    "M2C" --> "C_Source"
    "C_Source" --> "Header_Files"
    "C_Source" -- "Matching Build" --> "DOL_Binary"
```
**Sources:** [README.md:116-120]()

## The Mario Party Franchise
The `mariopartyrd` organization is responsible for one of the most comprehensive franchise-wide efforts in the index, covering nearly every entry from the original N64 title through the Wii era.

*   **N64 Era:** Includes `marioparty`, `marioparty2`, and `marioparty3` [README.md:121-123]().
*   **GameCube Era:** Includes `marioparty4`, `marioparty5`, `marioparty6`, and `marioparty7` [README.md:124-127]().
*   **Wii & Handheld:** Includes `marioparty8`, `marioparty9`, and `mariopartyds` [README.md:128-130]().

**Sources:** [README.md:121-130]()

## Super Mario & Paper Mario Series
While `sm64` is the foundational project of the N64 section, the Uncategorised section contains the subsequent evolution of the 3D Mario series and the RPG spin-offs.

### 3D Platformers & Modern Titles
*   **Super Mario Sunshine:** `sms` (GameCube) - Managed under the `doldecomp` umbrella [README.md:144]().
*   **Super Mario Galaxy 1 & 2:** `smg` and `smg2` (Wii) [README.md:145-146]().
*   **Modern Switch Titles:** Includes `smo` (Odyssey), `sm3dl` (3D Land), and `sm3dw` (3D World) [README.md:147-149]().

### Paper Mario RPGs
The Paper Mario series is split across several high-profile projects:
*   **Paper Mario (N64):** `papermario` [README.md:140]().
*   **The Thousand-Year Door (GC):** `ttyd` [README.md:141]().
*   **Super Paper Mario (Wii):** `spm` [README.md:142]().

**Sources:** [README.md:140-149]()

## Other First-Party Franchises
Beyond the Mario-branded titles, several other Nintendo franchises are heavily represented in the Uncategorised staging area.

### Pikmin Series
Managed primarily by the `projectPiki` organization, these projects focus on the GameCube and Wii (New Play Control!) versions of the strategy titles.
*   **Pikmin 1 & 2:** `pikmin` and `pikmin2` [README.md:151-152]().
*   **Wii Ports:** `pik1wii` and `pik2wii` [README.md:153-154]().

### Kirby & Donkey Kong
*   **Kirby:** Includes `kirby64` (N64), `kar` (Kirby Air Ride - GC), `key` (Kirby's Epic Yarn - Wii), and `krtdl` (Kirby's Return to Dream Land - Wii) [README.md:156-159]().
*   **Donkey Kong:** Features `dk64` (N64) and the `dkc` (Donkey Kong Country) SNES disassemblies [README.md:161-163]().

### Zelda Staging
While most Zelda projects are categorized, `oot-vc` remains uncategorized as it specifically targets the N64 emulator used in the Wii Virtual Console version of *Ocarina of Time* [README.md:108]().

**Diagram: Entity Relationship - First-Party Decomp Teams**
This diagram bridges the organizational names found in the repository to the specific code projects they maintain.

```mermaid
graph LR
    subgraph "Organizations"
        "doldecomp"["doldecomp"]
        "mariopartyrd"["mariopartyrd"]
        "projectPiki"["projectPiki"]
        "zeldaret"["zeldaret"]
    end

    subgraph "Code Entities"
        "mkdd_repo"["mkdd (Mario Kart)"]
        "sms_repo"["sms (Mario Sunshine)"]
        "mp_repos"["marioparty 1-9"]
        "piki_repos"["pikmin 1-2"]
        "ootvc_repo"["oot-vc (Zelda)"]
    end

    "doldecomp" --> "mkdd_repo"
    "doldecomp" --> "sms_repo"
    "mariopartyrd" --> "mp_repos"
    "projectPiki" --> "piki_repos"
    "zeldaret" --> "ootvc_repo"
```

**Sources:** [README.md:108-163]()

---

# Page: Third-Party & Multi-Platform Projects

# Third-Party & Multi-Platform Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the extensive collection of third-party and multi-platform decompilation, recompilation, and disassembly projects currently housed in the **Uncategorised** section of the index. These projects represent a significant portion of the repository's breadth, covering iconic franchises from Sega, Capcom, Konami, and Activision, spanning architectures from the 8-bit era to modern PowerPC and x86-based systems.

## Overview of Third-Party Ecosystem

The third-party section is characterized by a high concentration of projects targeting the Sony PlayStation (1 and 2), PC (Windows/DOS), and Sega platforms. Unlike first-party Nintendo projects which often share centralized organizations (e.g., `zeldaret`), third-party projects are frequently maintained by independent teams or franchise-specific groups like `hedge-dev` for Sonic titles.

### Sonic the Hedgehog Franchise
The Sonic franchise is one of the most active areas for both traditional decompilation and modern recompilation. The projects cover the transition from 2D sprites to high-fidelity 3D engines.

| Project | Type | Source/Target |
| :--- | :--- | :--- |
| Sonic 06 Demo | Recompilation | [README.md:100-100]() |
| Sonic Unleashed | Recompilation | [README.md:101-101]() |
| Sonic Adventure DX | Decompilation | [README.md:255-255]() |
| Sonic Riders | Decompilation | [README.md:257-257]() |
| Sonic Mania | Decompilation | [README.md:256-256]() |

### Key Third-Party Franchises
The index tracks several other major series that define the third-party landscape:
*   **Castlevania:** Projects focusing on the "Metroidvania" evolution, notably *Symphony of the Night* [README.md:175-175]().
*   **Resident Evil:** Decompilations of early survival horror entries including the original *Resident Evil* [README.md:248-248]() and *Resident Evil 2* [README.md:249-249]().
*   **Metal Gear Solid:** Includes the PC port of the original *Metal Gear Solid* [README.md:223-223]().
*   **Diablo:** The *Devilution* project for the original *Diablo* [README.md:190-190]().

## System Architecture & Data Flow

Third-party projects often require complex handling of proprietary engines (e.g., RenderWare, Hedgehog Engine). The following diagram illustrates the typical data flow for a third-party recompilation project, specifically those found in the Xbox 360 and PC sections.

### Recompilation Pipeline (e.g., UnleashedRecomp)
This diagram maps the transition from original game assets to a native execution environment.

```mermaid
graph TD
    subgraph "Binary Space (Original)"
        A["Game Executable (XEX/ELF)"]
        B["Game Assets (CPK/ARC)"]
    end

    subgraph "Code Entity Space (Recompilation)"
        C["Static Recompiler (hedge-dev/UnleashedRecomp)"]
        D["Function Wrapper (C++)"]
        E["Asset Loader"]
    end

    subgraph "Native Execution"
        F["DirectX/Vulkan Renderer"]
        G["Native Input (XInput)"]
    end

    A --> C
    C --> D
    B --> E
    D --> F
    E --> F
    G --> D
```
**Sources:** [README.md:90-103](), [README.md:101-101]()

## Technical Implementation Details

### Sonic Adventure Series (doldecomp)
The `doldecomp` organization handles several Sonic titles originally for the GameCube. These projects focus on matching the original C++ code to achieve byte-for-byte parity.
*   **Sonic Adventure DX:** [README.md:255-255]()
*   **Sonic Riders:** [README.md:257-257]()

### Multi-Platform PC Decompilations
Several projects in the Uncategorised section target games that were originally released on PC or had significant PC ports. These often utilize the `SDL2` library for cross-platform compatibility.

| Game Title | Project Link | Repository Organization |
| :--- | :--- | :--- |
| Diablo (Devilution) | [Link](https://github.com/diasurgical/devilution) | diasurgical |
| Tomb Raider 1-5 | [Link](https://github.com/LostArtefacts/TRDecomp) | LostArtefacts |
| Metal Gear Solid | [Link](https://github.com/notsans/mgs_pc) | notsans |

**Sources:** [README.md:190-190](), [README.md:273-273](), [README.md:223-223]()

### The Recompilation Movement
The Xbox 360 section highlights a shift toward "Recomp" projects. These do not necessarily aim for human-readable source code but rather for a functional native port.

```mermaid
graph LR
    subgraph "Logic Translation"
        H3D["halo3_cache_release_recomp"] -- "Translates" --> XEN["Xenon/PPC Instructions"]
        AC6["AC6_recomp"] -- "Wraps" --> LIB["System Libraries"]
    end

    subgraph "Platform Targets"
        XEN --> WIN["Windows x64"]
        LIB --> WIN
    end
```
**Sources:** [README.md:90-90](), [README.md:98-98]()

## Project List (Third-Party Highlights)

The following table summarizes high-profile third-party projects within the `Uncategorised` buffer [README.md:105-106]().

| Game | Repository Identifier | Architecture |
| :--- | :--- | :--- |
| **Crash Team Racing** | `CTR-ModSDK` | MIPS (PS1) |
| **Spyro the Dragon** | `Spyro-Decomp` | MIPS (PS1) |
| **Tomb Raider** | `TRDecomp` | x86 (PC) |
| **Grand Theft Auto III** | `re3` | x86 (PC/PS2) |
| **Vice City** | `reVC` | x86 (PC/PS2) |
| **Silent Hill 2** | `sh2-decomp` | x86 (PC) |

**Sources:** [README.md:183-183](), [README.md:261-261](), [README.md:273-273](), [README.md:203-204](), [README.md:253-253]()

## AI Disclosure in Third-Party Projects
In accordance with the repository's transparency policy [README.md:7-9](), certain third-party entries are marked with the `⚠️` emoji to indicate the involvement of AI tools in the decompilation or reconstruction process.

*   **Battle City:** [README.md:18-18]()
*   **The Sims 2:** [README.md:59-59]()

**Sources:** [README.md:7-9](), [README.md:18-18](), [README.md:59-59]()

---

# Page: Contributing to the Index

# Contributing to the Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level guide for contributors wishing to add new projects to the `awesome-game-decompilations` repository. As a curated index, the repository follows strict formatting and organizational rules to ensure that end-users can easily find and identify the status of various decompilation, recompilation, and disassembly efforts.

### Contribution Overview

The lifecycle of a contribution typically follows a standard path: identification of a project, formatting the entry, performing an AI audit, and placing it within the repository structure. Because the repository is currently "Under construction" [README.md:12-15](), new entries are often staged before being moved to their final platform-specific categories.

#### Workflow Diagram: Contribution Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["New Project Identified"] --> B["Format Entry"]
    B --> C["AI Audit Step"]
    end

    subgraph "Code Entity Space (README.md)"
    C --> D["Uncategorised Section"]
    D --> E["Console-Specific Section"]
    E --> F["Alphabetical Sort"]
    end

    style D stroke-dasharray: 5 5
```
Sources: [README.md:1-15](), [README.md:105-106]()

### Standard Entry Format

All entries in the index must follow a specific Markdown list format to maintain consistency. This format includes the game title as a hyperlink to the source repository. If a project has been identified as using AI tools for code generation, it must be prefixed with a specific warning emoji.

For detailed specifications on naming conventions and link requirements, see [Entry Format & Categorization Rules](#6.1).

**Example Entry Structure:**
- `- [Game Title](URL)`
- `- [⚠️ Game Title (AI Assisted)](URL)`

Sources: [README.md:18-19](), [README.md:58-59]()

### Categorization Hierarchy

The repository is organized by target hardware platform (e.g., `## NES / Famicom`, `## Nintendo 64`). Within each platform section, games are listed alphabetically. 

For projects that are new or whose target platform is not yet formally categorized in the main list, the `## Uncategorised` section serves as a staging area. Contributors are encouraged to place new entries here if they are unsure of the final placement.

For details on platform sections and the sorting logic, see [Entry Format & Categorization Rules](#6.1).

#### Mapping Hierarchy to README Sections

```mermaid
graph TD
    ROOT["README.md"] --> C_SEC["## Consoles"]
    C_SEC --> N64["## Nintendo 64"]
    C_SEC --> GCN["## Nintendo Gamecube"]
    ROOT --> UNC["## Uncategorised"]
    
    N64 --> ITEM1["- [Animal Forest](...)"]
    UNC --> ITEM2["- [Captain Toad](...)"]
```
Sources: [README.md:44-62](), [README.md:105-110]()

### AI Disclosure Policy

The repository maintains a mandatory transparency policy regarding the use of Artificial Intelligence in programming. While AI-assisted projects are permitted, they must be clearly disclosed to the end-user using the `⚠️` emoji. 

Contributors must perform a brief audit of the target repository's README or commit history to check for AI involvement. When in doubt, or to report a missing disclosure, contributors should use the dedicated community discussion channel.

For the step-by-step audit process and reporting instructions, see [AI Disclosure Workflow](#6.2).

Sources: [README.md:7-9]()

### Community and Policy Discussions

Technical policy decisions, such as the AI disclosure mandate or major restructuring of the index, are handled via GitHub Discussions. If a contributor is unsure about the validity of a project (e.g., whether it qualifies as a "decompilation" versus a "reimplementation"), they should consult the community before submitting a Pull Request.

- **Policy Discussion:** [GitHub Discussion #31](https://github.com/CharlotteCross1998/awesome-game-decompilations/discussions/31)

Sources: [README.md:9]()

---

# Page: Entry Format & Categorization Rules

# Entry Format & Categorization Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page defines the technical standards for entries within the `awesome-game-decompilations` repository. It covers the Markdown schema, the structural hierarchy of the index, and the operational lifecycle of a project entry from its initial submission to its final placement within the platform-specific hierarchy.

## Entry Format Specification

All project entries must follow a strict Markdown list format to ensure consistency and readability across the index. This format allows for automated parsing and easy manual browsing using standard search tools (e.g., `Ctrl+F`) [README.md:4-5]().

### Standard Entry Schema
The standard format for a project entry is:
`- [⚠️] [Game Title](Project URL)`

| Component | Requirement | Description |
| :--- | :--- | :--- |
| `Bullet` | Mandatory | Must use a hyphen `-` for list consistency. |
| `AI Warning` | Conditional | The `⚠️` emoji must be prepended if the project utilized AI for code generation [README.md:8](). |
| `Game Title` | Mandatory | The official title of the game. For multi-platform or regional variants, include the platform or region in parentheses (e.g., `(Wii)` or `(JP)`) [README.md:37,77](). |
| `Project URL` | Mandatory | A direct link to the source code repository (typically GitHub). |

### Regional and Platform Variants
If a project targets a specific regional version or is a specific port (like a Native Port or Virtual Console version), it must be explicitly labeled in the title:
*   **Regional:** `[Pokémon Emerald (JP)](https://github.com/pret/pokeemerald-jp)` [README.md:37]()
*   **Variant Type:** `[The Legend of Zelda: Majora's Mask (Native Port)](https://github.com/Zelda64Recomp/Zelda64Recomp)` [README.md:51]()
*   **Emulator/Container:** `[Ocarina of Time (& Wii Virtual Console N64 Emulator)](https://github.com/zeldaret/oot-vc)` [README.md:108]()

## Categorization Hierarchy

The repository uses a two-level hierarchy to organize projects.

### 1. Console Section (Level 2 Heading)
Projects are primarily grouped by their original target hardware. These are defined using Markdown `##` headers.
*   **Example:** `## Nintendo 64` [README.md:44]()

### 2. Alphabetical Game List
Within each console section, projects are listed alphabetically by game title [README.md:5]().

### Data Flow: Entry Submission to Categorization
The following diagram illustrates the lifecycle of a new entry as it moves through the `README.md` structure.

**Entry Lifecycle Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSubmission["User finds new project"]
        ReviewProcess["Review for AI usage (Policy #31)"]
    end

    subgraph "Code Entity Space (README.md)"
        UncategorisedBuffer["## Uncategorised (L105)"]
        ConsoleSection["## ConsoleName (L17-L104)"]
        Entry["- [Game](URL)"]
    end

    UserSubmission --> ReviewProcess
    ReviewProcess -->|Initial Add| UncategorisedBuffer
    UncategorisedBuffer -->|Manual Sort| ConsoleSection
    ConsoleSection -->|Alphabetical| Entry
```
Sources: [README.md:5-9](), [README.md:105-106]()

## Handling Cross-Platform Projects

When a game has decompilation projects for multiple platforms, the following rules apply:

1.  **Platform Specificity:** The entry should be placed under the console section corresponding to the version being decompiled.
2.  **Duplicate Titles:** If the same game title appears in multiple sections, the platform name should be appended to the title to avoid confusion.
    *   *Example:* `Rock Band 3 (Wii)` under `## Nintendo Wii` [README.md:77]() and `Rock Band 3 (Xbox 360)` under `## Xbox 360` [README.md:99]().
3.  **Shared Codebases:** If a project decompiles a multi-platform engine or multiple versions simultaneously, it may be listed in both relevant sections or remain in `Uncategorised` until a primary platform is determined.

## The Uncategorised Staging Buffer

The `## Uncategorised` section serves as a high-volume staging area for works in progress that have not yet been sorted into the formal console hierarchy [README.md:105-106]().

*   **Purpose:** Rapidly indexing new projects without immediate architectural overhead.
*   **Sub-categorization:** Within the buffer, projects are loosely grouped by franchise (e.g., Mario, Zelda, Sonic) to facilitate future migration [README.md:110-140]().
*   **Migration Trigger:** Once the `Consoles` section construction is finalized, entries are moved from `Uncategorised` to their respective `## Console` headers [README.md:14-15]().

### Structural Mapping
The following diagram maps the organizational intent to the specific Markdown headers used in the codebase.

**Hierarchy Mapping Diagram**
```mermaid
classDiagram
    class README_md {
        +Section_AI_Disclosure
        +Section_Consoles
        +Section_Uncategorised
    }
    class ConsoleSection {
        +NES_Famicom
        +GameBoy
        +N64
        +Xbox360
    }
    class EntryFormat {
        +String GameTitle
        +URL RepositoryLink
        +Boolean IsAI_Flagged
    }

    README_md "1" -- "1" ConsoleSection : contains
    README_md "1" -- "many" EntryFormat : contains
    ConsoleSection "1" -- "many" EntryFormat : organizes
```
Sources: [README.md:7-15](), [README.md:17-104]()

## Lifecycle and Maintenance Rules

1.  **AI Audit:** Before moving an entry from `Uncategorised` to a console section, contributors must check if the project uses AI for code generation. If so, the `⚠️` emoji must be added [README.md:8]().
2.  **Link Validation:** Periodically, entries in the `README.md` are checked for dead links or repository moves.
3.  **Redundancy Check:** Before adding a new entry to `Uncategorised`, contributors should use `Ctrl+F` to ensure the project is not already listed under a formal console section [README.md:5]().

Sources: [README.md:1-140]()

---

# Page: AI Disclosure Workflow

# AI Disclosure Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **AI Disclosure Workflow** is a mandatory procedural requirement for all contributors and maintainers of the `awesome-game-decompilations` repository. It ensures transparency regarding the use of Large Language Models (LLMs) or other AI-assisted tools in the generation of source code for listed projects [README.md:7-9](). While AI-assisted projects are permitted, they must be explicitly flagged to allow end-users to make informed decisions about the provenance of the code [README.md:8-8]().

## AI Audit Procedure

When adding a new entry or reviewing an existing one, contributors must follow this workflow to determine if the `⚠️` (warning) emoji is required.

### Determination Criteria
A project is considered "AI-involved" if AI tools were used to:
1.  Generate C/C++ code from assembly patterns.
2.  Refactor or clean up decompiled output using LLMs.
3.  Automate the naming of functions or variables based on AI-driven heuristic analysis.

### Implementation Workflow

The following diagram illustrates the logical flow from identifying a project to its categorization in `README.md`.

**AI Disclosure Decision Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
    START["Identify Project to Add"]
    AUDIT["Review Repository Source/Issues/PRs"]
    end

    subgraph "Code Entity Space (README.md)"
    DISCLOSURE_CHECK{"AI Involvement Detected?"}
    FLAG_ENTRY["Prepend '⚠️' to Game Title"]
    STANDARD_ENTRY["Standard Markdown Link"]
    APPEND_LIST["Add to Section (e.g., NES/Famicom)"]
    end

    START --> AUDIT
    AUDIT --> DISCLOSURE_CHECK
    DISCLOSURE_CHECK -- "Yes" --> FLAG_ENTRY
    DISCLOSURE_CHECK -- "No" --> STANDARD_ENTRY
    FLAG_ENTRY --> APPEND_LIST
    STANDARD_ENTRY --> APPEND_LIST
```
**Sources:** [README.md:7-9](), [README.md:105-108]()

## Community Reporting Mechanism

The repository relies on community vigilance to maintain the accuracy of these disclosures. If a project is found to have used AI without the corresponding disclosure, it should be reported via the central discussion thread.

*   **Reporting Channel:** GitHub Discussion [#31](https://github.com/CharlotteCross1998/awesome-game-decompilations/discussions/31).
*   **Data Flow:** Community Member -> Discussion Post -> Maintainer Review -> `README.md` Update.

**Reporting and Update Data Flow**
```mermaid
sequenceDiagram
    participant User as "Community Contributor"
    participant Disc as "GitHub Discussion #31"
    participant Repo as "README.md"
    
    User->>Disc: Post evidence of AI usage (e.g., PR comments, tool usage)
    Note over Disc: Maintainer reviews "Discussion #31"
    Disc->>Repo: Prepend "⚠️" to entry in [Consoles] or [Uncategorised]
```
**Sources:** [README.md:9-9](), [README.md:105-106]()

## Flagged Project Examples

The following projects have been identified as having AI involvement and currently carry the mandatory disclosure flag in the index.

| Console | Project Title | Entry Format in Code |
| :--- | :--- | :--- |
| NES / Famicom | **Battle City** | `- [⚠️ Battle City](https://github.com/vgrichina/battlecity)` |
| Nintendo 64 | **Body Harvest** | `- [⚠️ Body Harvest](https://github.com/jaytheham/body-harvest-decompilation)` |
| GameCube | **Star Fox Adventures** | `- [⚠️ Star Fox Adventures](https://github.com/zcanann/SFA-Decomp)` |
| GameCube | **The Sims 2** | `- [⚠️ The Sims 2](https://github.com/natebag/Sims2DECOMP)` |

**Sources:** [README.md:18-18](), [README.md:46-46](), [README.md:58-59]()

## Technical Implementation in Markdown

To maintain consistency, the `⚠️` emoji must be placed inside the Markdown link brackets, immediately preceding the game title text. This ensures that the warning is part of the clickable anchor text, increasing visibility for end-users [README.md:8-8]().

### Correct Format
`[path/to/README.md:18-18]()`
```markdown
- [⚠️ Battle City](https://github.com/vgrichina/battlecity)
```

### Incorrect Format
```markdown
- ⚠️ [Battle City](https://github.com/vgrichina/battlecity)
```

**Sources:** [README.md:8-8](), [README.md:18-18](), [README.md:46-46]()

---

# Page: Glossary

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