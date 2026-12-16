<!-- source: DeepWiki mcp.deepwiki.com · repo nadavshemesh/silver-reversing-sct · page 4 Game Semantics Layer · fetched 2026-11-16 -->

# Game Semantics Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog/gamevar_refs/0.md](docs/catalog/gamevar_refs/0.md)
- [docs/catalog/gamevar_refs/1.md](docs/catalog/gamevar_refs/1.md)
- [docs/catalog/gamevar_refs/3.md](docs/catalog/gamevar_refs/3.md)
- [docs/catalog/gamevar_refs/4.md](docs/catalog/gamevar_refs/4.md)
- [docs/catalog/gamevars.md](docs/catalog/gamevars.md)
- [sct/game/gamefunc.c](sct/game/gamefunc.c)
- [sct/game/gamefunc.h](sct/game/gamefunc.h)
- [sct/game/gamevar.c](sct/game/gamevar.c)

</details>



The Game Semantics Layer is responsible for translating raw numeric IDs, memory offsets, and bytecode tokens from Silver's (1999) binary scripts into meaningful human-readable identifiers. Without this layer, decompiled scripts would consist entirely of anonymous `func_0xNN` calls and unindexed numeric memory addresses. This layer initializes global registries for game functions, variable structures, enemy generator patterns, and asset catalogs, enabling both the decompiler and compiler to map between binary data and domain-specific names.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TSCT["".tsct Source Code""]
        CAT[""docs/catalog/gamevars.md""]
        FUNC_CAT[""functions.md Catalogs""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        GV[""game_var struct sct/game/gamevar.h""]
        GF[""game_fun struct sct/game/gamefunc.h""]
        INIT_F[""init_game_functions() sct/game/gamefunc.c""]
        INIT_V[""init_game_vars() sct/game/gamevar.c""]
        EGS[""enemy_gen_script sct/game/gamefunc.h""]
    end

    TSCT --> INIT_F
    TSCT --> INIT_V
    CAT --> GV
    FUNC_CAT --> GF
    INIT_F --> GF
    INIT_V --> GV
    INIT_F --> EGS
```
*Sources: [sct/game/gamefunc.h:11-58](), [sct/game/gamevar.c:3-15](), [docs/catalog/gamevars.md:1-12]() *

For details on each sub-topic, refer to the following child pages:
- [Game Functions Registry](#4.1)
- [Game Variables and Memory Offsets](#4.2)
- [Enemy Generator Scripts](#4.3)
- [Asset Catalogs (items, enemies, characters, levels, sound, 3D FX)](#4.4)

---

## 4.1 Game Functions Registry

The Game Functions Registry translates raw function identifiers into descriptive names, argument counts, and typing rules. It is initialized via `init_game_functions()` which populates an array of `game_fun` structures [sct/game/gamefunc.h:50-58](). Each entry holds metadata including the function ID, parameter count, description, default name, forced argument types (`forced_type`), and catalog references (`catalog_ref`).

Additionally, the registry manages variable hint names (`var_hint_name`) and maps out catalog-backed parameters to help maintain clean signatures in `.tsct` output files.

For details, see [Game Functions Registry](#4.1).

*Sources: [sct/game/gamefunc.h:39-58](), [sct/game/gamefunc.c:8-9]() *

---

## 4.2 Game Variables and Memory Offsets

Game variables represent direct pointers or values within Silver's engine memory space. The `game_var` structure [sct/game/gamevar.c:3-15]() tracks these bindings using triple-offset addressing (`first_offset`, `second_offset`, `third_offset`) alongside byte lengths and identifiers. Helper functions like `init_game_vars()` populate the master array with engine properties such as `CURRENT_LEVEL`, `CURRENT_SCENE`, and `HP` [sct/game/gamevar.c:53-123]().

This subsystem is heavily cross-referenced by markdown documentation catalogs under `docs/catalog/gamevars.md` and individual variable reference pages [docs/catalog/gamevars.md:11-133](), which track every usage site across the script corpus.

For details, see [Game Variables and Memory Offsets](#4.2).

*Sources: [sct/game/gamevar.c:3-123](), [docs/catalog/gamevars.md:11-133]() *

---

## 4.3 Enemy Generator Scripts

Enemy generators manage encounter spawns, waves, drop tables, and positioning within level rooms. The toolchain parses raw data objects into structured `enemy_gen_script` instances [sct/game/gamefunc.h:18-37]() using pattern-matching engines such as `enemy_gen_identify_cp()` [sct/game/gamefunc.c:72-119]() and predefined code patterns like `create_door_cp()` and `create_wave_threshold_cp()` [sct/game/gamefunc.c:144-198]().

During decompilation, these structures are evaluated to reconstruct encounter logic (waves, drop items, and delays) and inject descriptive interpretation comments directly into the generated `.tsct` files.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TSCT_FILE["".tsct Encounter Code""]
        COMMENTS[""Generated Interpretation Comments""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DATA_OBJ[""data_obj structure""]
        EGS_STRUCT[""enemy_gen_script struct sct/game/gamefunc.h""]
        CP_MATCH[""enemy_gen_identify_cp() sct/game/gamefunc.c""]
        PATTERNS[""enemy_gen_code_patterns sct/game/gamefunc.c""]
    end

    DATA_OBJ --> CP_MATCH
    PATTERNS --> CP_MATCH
    CP_MATCH --> EGS_STRUCT
    EGS_STRUCT --> COMMENTS
    COMMENTS --> TSCT_FILE
```
*Sources: [sct/game/gamefunc.h:18-37](), [sct/game/gamefunc.c:72-119](), [sct/game/gamefunc.c:144-198]() *

For details, see [Enemy Generator Scripts](#4.3).

*Sources: [sct/game/gamefunc.h:18-37](), [sct/game/gamefunc.c:72-198]() *

---

## 4.4 Asset Catalogs (items, enemies, characters, levels, sound, 3D FX)

Asset catalogs provide the definitive mapping between numeric identifiers and human-readable names for game entities such as items, enemies, characters, levels, sound events, and 3D visual effects. Maintained primarily as markdown documentation files under `docs/catalog`, these catalogs are utilized by the decompiler converter logic to substitute raw integers with named symbols during script generation.

For details, see [Asset Catalogs (items, enemies, characters, levels, sound, 3D FX)](#4.4).

*Sources: [sct/game/gamefunc.h:11-16]() *

---

