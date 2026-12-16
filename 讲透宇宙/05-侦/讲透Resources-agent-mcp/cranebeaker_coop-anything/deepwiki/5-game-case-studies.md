<!-- source: DeepWiki mcp.deepwiki.com · repo cranebeaker/coop-anything · page 5 Game Case Studies · fetched 2026-11-16 -->

# Game Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/deus-ex/README.md](games/deus-ex/README.md)
- [games/dungeon-keeper/README.md](games/dungeon-keeper/README.md)
- [games/fallout-new-vegas/README.md](games/fallout-new-vegas/README.md)
- [games/ocarina-of-time/README.md](games/ocarina-of-time/README.md)
- [templates/game.md](templates/game.md)

</details>



The `games/` directory of the repository contains detailed, empirical case studies for single-player games targeted for cooperative conversion. Each case study follows a standardized template (`templates/game.md`) consisting of a primary `README.md` and accompanying `NOTES.md` to document architectural approaches, known bugs, root causes, reverse-engineering findings, QA frameworks, and implementation paths. 

For a comprehensive layout of templates, see `templates/game.md` [templates/game.md:1-45](). Below is an overview of the four primary technical categories housing these case studies.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Source-Port Co-op"]
        B["Injection Co-op"]
        C["Managed-Runtime Co-op"]
        D["Netcode & Sync Co-op"]
    end

    subgraph "Code Entity Space"
        E["soh/src/overlays/actors/ovl_*"] --> A
        F["KeeperFX archon-coop"] --> A
        G["HX.u / HX.dll"] --> A
        H["xNVSE / fnv-coop"] --> D
    end

    A --> E
    A --> F
    A --> G
    D --> H

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Mapping game case categories to concrete codebases.*
Sources: `games/ocarina-of-time/README.md:1-90]`, `games/dungeon-keeper/README.md:1-43]`, `games/deus-ex/README.md:1-75]`, `games/fallout-new-vegas/README.md:1-67]()

---

## 5.1. Source-Port and Decomp Based Co-op

Source ports and full decompilations provide the highest fidelity and deepest control over game logic, enabling native hooks into engine loops, persistent world flags, and state synchronization. Case studies in this category include *The Legend of Zelda: Ocarina of Time* using Ship of Harkinian and Anchor [games/ocarina-of-time/README.md:1-10](), *Dungeon Keeper* using KeeperFX [games/dungeon-keeper/README.md:1-10](), and *Deus Ex* via the Unreal Engine 1 `HX` framework [games/deus-ex/README.md:1-10]().

For deep architectural breakdowns, root causes, and testing harnesses, see [Source-Port and Decomp Based Co-op](#5.1).

Sources: `games/ocarina-of-time/README.md:1-90]`, `games/dungeon-keeper/README.md:1-43]`, `games/deus-ex/README.md:1-75]()

---

## 5.2. Injection and Hook Based Co-op

When source code is unavailable, co-op implementation relies on binary injection, DLL proxying (such as `dinput8.dll`), and runtime hooking libraries (like MinHook or UE4SS) to intercept function calls, synchronize states, and route network packets. Case studies in this domain span titles across various engines, including *Divinity 2 Developer's Cut*, *Poppy Playtime* (UE4SS), *Far Cry 2*, *Jericho*, *The Witcher 3*, *Nier: Automata*, and *Crysis*.

For binary modification strategies, proxy setups, and memory patching workflows, see [Injection and Hook Based Co-op](#5.2).

Sources: `templates/game.md:1-46]()`

---

## 5.3. Script-Layer and Managed-Runtime Co-op

Games built on extensible runtimes or robust internal scripting languages (such as Lua, C#, or Java) often allow co-op layers to be constructed entirely at the script or managed-runtime layer. Examples include *S.T.A.L.K.E.R.* (`xrMPE`), *Enter the Gungeon* (utilizing BepInEx), *Stacklands*, and *The Doors of Trithius* (using a `javaagent` bytecode manipulation pipeline).

For script injection patterns, mod loader integrations, and managed memory synchronization, see [Script-Layer and Managed-Runtime Co-op](#5.3).

Sources: `templates/game.md:1-46]()`

---

## 5.4. RTS and Shooter Netcode Studies

Real-time strategy games and fast-paced shooters present unique synchronization challenges, requiring specialized netcode architectures such as determinism, lockstep simulation, dedicated server binary mining, or complex quest-state transaction merges. Case studies encompass *World in Conflict*, *Command & Conquer 3*, *Modern Warfare 3*, and *Fallout: New Vegas* (`fnv-coop` sync core interacting with `NV:MP`) [games/fallout-new-vegas/README.md:1-10]().

```mermaid
graph TD
    subgraph "Sync Core Pipeline"
        I["Host Quest Script"] --> J["Effect Capture Transaction"]
        J --> K["fnv-coop Network Channel"]
        K --> L["Guest Apply Engine State"]
    end

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Quest effect capture and transaction flow in `fallout-new-vegas/README.md`.*
Sources: `games/fallout-new-vegas/README.md:25-42]()`

For deep dives into lockstep models, desync detection, and host-authoritative quest engines, see [RTS and Shooter Netcode Studies](#5.4).

Sources: `games/fallout-new-vegas/README.md:1-67]()`

---

