<!-- source: DeepWiki mcp.deepwiki.com · repo nadavshemesh/silver-reversing-sct · page 5 Decompiled Script Corpus (out/) · fetched 2026-11-16 -->

# Decompiled Script Corpus (out/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog/3d_fx.md](docs/catalog/3d_fx.md)
- [docs/catalog/characters.md](docs/catalog/characters.md)
- [docs/catalog/enemies.md](docs/catalog/enemies.md)
- [docs/catalog/items.md](docs/catalog/items.md)
- [docs/catalog/levels.md](docs/catalog/levels.md)
- [out/atro4.tsct](out/atro4.tsct)
- [out/barrlink.tsct](out/barrlink.tsct)
- [out/boilarea.tsct](out/boilarea.tsct)
- [out/courtyrd.tsct](out/courtyrd.tsct)
- [out/davhouse.tsct](out/davhouse.tsct)
- [out/entrance.tsct](out/entrance.tsct)
- [out/fountain.tsct](out/fountain.tsct)
- [out/gnolib1.tsct](out/gnolib1.tsct)
- [out/gnolib2.tsct](out/gnolib2.tsct)
- [out/gotolift.tsct](out/gotolift.tsct)
- [out/h_intomb.tsct](out/h_intomb.tsct)
- [out/nether.tsct](out/nether.tsct)
- [out/swamp1.tsct](out/swamp1.tsct)
- [out/swamp2.tsct](out/swamp2.tsct)

</details>



The `out/` directory houses the complete set of 461 generated binary (`.sct`) and human-readable assembly (`.tsct`) script artifacts produced by the `silver-reversing-sct` toolchain. These files represent all level control scripts, global definitions, character attributes, item properties, and sound/effect mapping tables extracted from Silver (1999). 

This corpus bridges binary game assets and high-level logic, allowing developers and modders to inspect room behaviors, quest flows, and entity attributes.

```mermaid
graph TD
    subcode["Corpus Artifacts (out/)"]
        Levels["Level Scripts<br/>atro4.tsct, courtyrd.tsct<br/>[docs/catalog/levels.md:10-57]()"]
        Defs["Definition Scripts<br/>weapons.sct, charstat.sct<br/>[docs/catalog/items.md:9-127]()"]
        Mods["Modded Scripts<br/>towngate.tsct<br/>[docs/catalog/levels.md:142-142]()"]
    end
    Catalogs["Asset Catalogs<br/>[docs/catalog/index.md]()"] --> Levels
    Catalogs --> Defs
    Levels --> Artifacts[.sct/.tsct Output]
    Defs --> Artifacts
    Mods --> Artifacts

    style Levels fill:none,stroke:#000,stroke-width:2px
    style Defs fill:none,stroke:#000,stroke-width:2px
    style Mods fill:none,stroke:#000,stroke-width:2px
```

Sources: [docs/catalog/levels.md:10-142](), [docs/catalog/items.md:9-127]()

---

## 5.1. Level and Room Scripts

Level scripts govern individual in-game rooms across Silver's main world zones (such as ATRO, Chains, Deadgate, Gno, and Rain). Each room script defines zone-specific ambiance, enemy spawn conditions via `enemy_gen_script` structures, localized camera parameters, and trigger handlers for puzzles or cutscenes.

Room scripts follow a standardized execution lifecycle defined by core event blocks (`._on_load`, `._infinite_loop`, and `._on_exit`) alongside modular helper routines designated as `._SCRIPT_N` [out/courtyrd.tsct:41-118](), [out/davhouse.tsct:61-161]().

For details, see [Level and Room Scripts](#5.1).

Sources: [docs/catalog/levels.md:10-174](), [out/courtyrd.tsct:41-118](), [out/davhouse.tsct:61-161]()

---

## 5.2. Definition Scripts (weapons, chartemp, charstat, sfxdefs, fxscrdef)

Non-level scripts serve as the foundational database for items, enemies, playable characters, sound sets, and visual effects. Rather than controlling room logic, these files act as data catalogs that back the documentation tables under `docs/catalog/` [docs/catalog/items.md:9-127](), [docs/catalog/enemies.md:9-195](), [docs/catalog/characters.md:9-156]().

- `weapons.sct`: Defines item identifiers, magical attributes, and container mappings [docs/catalog/items.md:9-127]().
- `chartemp.sct`: Catalogues enemy templates, spawn profiles, and classification prefixes (`h`, `f`, `n`) [docs/catalog/enemies.md:9-23]().
- `charstat.sct`: Defines base statistics, handle IDs, and dialog associations for characters [docs/catalog/characters.md:9-26]().

For details, see [Definition Scripts (weapons, chartemp, charstat, sfxdefs, fxscrdef)](#5.2).

Sources: [docs/catalog/items.md:9-127](), [docs/catalog/enemies.md:9-195](), [docs/catalog/characters.md:9-156]()

---

## 5.3. Mods: Easier Bell Password (towngate)

The corpus not only archives original game logic but also supports modding workflows. By decompiling a target binary script like `towngate.sct` into `.tsct`, editors can alter puzzle constraints—such as simplifying complex audio-visual password sequences—and recompile the modified source back into a functional binary asset for the game engine.

```mermaid
flowchart LR
    Original[towngate.sct] -->|Decompile| Source[towngate.tsct]
    Source -->|Edit Logic| Modified[Modified .tsct]
    Modified -->|Compile| Recompiled[towngate.sct]
    Recompiled --> Game[Silver Game Engine]

    style Original fill:none,stroke:#000,stroke-width:2px
    style Source fill:none,stroke:#000,stroke-width:2px
    style Modified fill:none,stroke:#000,stroke-width:2px
    style Recompiled fill:none,stroke:#000,stroke-width:2px
    style Game fill:none,stroke:#000,stroke-width:2px
```

For details, see [Mods: Easier Bell Password (towngate)](#5.3).

Sources: [docs/catalog/levels.md:142-142]()

---

