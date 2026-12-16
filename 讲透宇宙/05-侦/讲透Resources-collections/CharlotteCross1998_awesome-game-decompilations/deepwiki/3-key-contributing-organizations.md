<!-- source: DeepWiki mcp.deepwiki.com · repo CharlotteCross1998/awesome-game-decompilations · page 3 Key Contributing Organizations · fetched 2026-11-16 -->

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

