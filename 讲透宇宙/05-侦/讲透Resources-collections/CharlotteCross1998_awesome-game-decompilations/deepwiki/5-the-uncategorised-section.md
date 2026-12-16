<!-- source: DeepWiki mcp.deepwiki.com · repo CharlotteCross1998/awesome-game-decompilations · page 5 The Uncategorised Section · fetched 2026-11-16 -->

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

