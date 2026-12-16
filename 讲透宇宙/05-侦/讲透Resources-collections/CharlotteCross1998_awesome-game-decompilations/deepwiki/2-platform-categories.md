<!-- source: DeepWiki mcp.deepwiki.com · repo CharlotteCross1998/awesome-game-decompilations · page 2 Platform Categories · fetched 2026-11-16 -->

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

