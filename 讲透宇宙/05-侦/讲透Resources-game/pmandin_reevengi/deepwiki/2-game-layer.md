<!-- source: DeepWiki mcp.deepwiki.com · repo pmandin/reevengi · page 2 Game Layer · fetched 2026-11-16 -->

# Game Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/g_common/Makefile.am](src/g_common/Makefile.am)
- [src/g_common/game.c](src/g_common/game.c)
- [src/g_common/game.h](src/g_common/game.h)
- [src/g_common/menu.c](src/g_common/menu.c)
- [src/g_common/menu.h](src/g_common/menu.h)
- [src/g_common/room.c](src/g_common/room.c)
- [src/g_common/room.h](src/g_common/room.h)
- [src/g_re2/emd.h](src/g_re2/emd.h)

</details>



## Purpose and Scope

The **Game Layer** forms the core state machine and abstraction layer of `reevengi`, providing generalized interfaces for handling game loops, room assets, camera controls, player entities, collision detection, and script dispatch across different major versions of Resident Evil titles. 

This page provides a high-level overview of how `reevengi` abstracts game titles via the `game_t` and `room_t` structures, and links to detailed child pages covering specific title implementations and asset pipelines.

```mermaid
graph TD
    A["Main Application"] --> B["game_t (src/g_common/game.h)"]
    B --> C["room_t (src/g_common/room.h)"]
    B --> D["player_t (src/g_common/player.h)"]
    B --> E["menu_t (src/g_common/menu.h)"]
    C --> F["Resident Evil 1 (Child 2.2)"]
    C --> G["Resident Evil 2 (Child 2.3)"]
    C --> H["Resident Evil 3 (Child 2.4)"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G,H default;
```

Sources: `src/g_common/game.h:44-93`, `src/g_common/room.h:56-147`

---

## 2.1 Common Game and Room Model

The central runtime abstractions are defined in `src/g_common/game.h` and `src/g_common/room.h`. The `game_t` structure maintains global application states such as the active stage, room, camera indices, loaded font assets, player references, and debugging menus (`src/g_common/game.h:44-93`). Rooms are represented by `room_t`, which abstracts stage-room loading, background rendering, background masks, camera parameters, camswitches, door triggers, item locations, collision geometry, maps, and script execution (`src/g_common/room.h:56-147`).

For detailed information on these core models, stage navigation, scripting dispatch, and entity management, see [Common Game and Room Model](#2.1).

Sources: `src/g_common/game.h:44-93`, `src/g_common/room.h:56-147`

---

## 2.2 Resident Evil 1 Support

Resident Evil 1 support handles both PC and PlayStation (PS1) variants, managing platform-specific file detection and asset loading strategies. RDT (Room Data Table) files are parsed into distinct functional sections including camera geometry (`RVD`), room identification (`RID`), primitives (`PRI`), walkmesh collision (`SCA`), messages (`MSG`), and events (`EVT`), alongside PAK and EMD model containers.

For full technical details on RE1 asset loading and parsing, see [Resident Evil 1 Support](#2.2).

Sources: `src/g_common/game.h:26-31`

---

## 2.3 Resident Evil 2 Support

Resident Evil 2 support encompasses PC demo, full PC game, and PlayStation variants. It handles complex RDT parsing structures, ADT background archives, EMS model containers, and the decoding of in-game message texts and scripts.

For detailed parsing specifications and structure layouts, see [Resident Evil 2 Support](#2.3).

Sources: `src/g_common/game.h:26-31`

---

## 2.4 Resident Evil 3 Support

Resident Evil 3 support manages PC and PS1 versions, utilizing ARD/SLD container formats, raw CD image sector reading capabilities, and specialized RDT/SCA room and collision parsing.

For deeper technical documentation on RE3 data structures, see [Resident Evil 3 Support](#2.4).

Sources: `src/g_common/game.h:26-31`

---

