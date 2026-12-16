<!-- source: DeepWiki mcp.deepwiki.com · repo bobeff/open-source-games · page 4 Commercial Games and Open Source Reimplementations · fetched 2026-11-12 -->

# Commercial Games and Open Source Reimplementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document provides a detailed overview of open-source reimplementations of commercial video games listed in the open-source-games repository. It explains what reimplementations are, why they're important, categorizes different types of reimplementations, and highlights notable examples. For information about original open-source games that are not reimplementations of commercial titles, see [Open Source Game Project Types](#3).

## What Are Open Source Reimplementations?

Open source reimplementations are projects that recreate the engine of a commercial game while typically requiring the original game's data files to function. These projects enable classic games to run on modern platforms with improvements such as higher resolutions, bug fixes, and enhanced features, while preserving the original gameplay experience.

```mermaid
flowchart LR
    subgraph "Commercial Game"
        og["Original Game"]
        ge["Game Engine"]
        ad["Art & Data Files"]
    end
    
    subgraph "Open Source Reimplementation"
        ne["New Engine Code\n(Open Source)"]
        ad2["Original Art & Data Files\n(Still Copyrighted)"]
        mf["Modern Features\n- Cross-platform support\n- Bug fixes\n- HD resolutions\n- Modding support"]
    end
    
    og --> ge
    og --> ad
    ge --->|"Reimplemented"| ne
    ad --->|"Usually Required"| ad2
    ne --> mf
```

Sources: [README.md:3-3](), [README.md:40-43](), [README.md:185-185]()

## Types of Open Source Reimplementations

The repository contains several different types of reimplementations that vary in their approach to recreating commercial games:

### Complete Engine Rewrites

Full reimplementations that rewrite the entire game engine from scratch while maintaining compatibility with the original game's data files.

### Official Source Releases

Commercial games whose source code was later released by the original developers under an open-source license.

### Reverse-Engineered Projects

Projects created through reverse engineering of the original game binaries without access to the original source code.

### Enhanced Ports

Projects that port games to new platforms with enhancements while using portions of the original code.

```mermaid
graph TD
    subgraph "Open Source Game Reimplementations"
        direction LR
        rewrite["Complete Engine Rewrites"]
        official["Official Source Releases"]
        reverse["Reverse-Engineered Projects"]
        enhanced["Enhanced Ports"]
    end
    
    rewrite -->|"Examples"| rewrite_ex["OpenMW\nOpenTTD\nJulius"]
    official -->|"Examples"| official_ex["DOOM\nQuake Series\nCommand & Conquer"]
    reverse -->|"Examples"| reverse_ex["Super Mario 64\nZelda 3\nRE3 (GTA)"]
    enhanced -->|"Examples"| enhanced_ex["DevilutionX\nfheroes2\nVCMI"]
```

Sources: [README.md:31-33](), [README.md:40-43](), [README.md:55-55](), [README.md:71-87](), [README.md:101-103](), [README.md:123-127](), [README.md:169-169](), [README.md:239-239](), [README.md:253-253]()

## Notable Open Source Reimplementations

### Role-Playing Game Reimplementations

The repository includes several significant RPG reimplementations that have large communities and extensive development:

#### OpenMW (The Elder Scrolls III: Morrowind)

OpenMW is a free, open-source engine reimplementation for the 2002 game The Elder Scrolls III: Morrowind. It aims to be a fully playable, open-source implementation of the game engine and functionality.

Key features:
- Cross-platform support (Windows, macOS, Linux)
- Modern graphics renderer
- Improved physics
- Modding capabilities beyond the original engine
- VR support in development

#### Daggerfall Unity (The Elder Scrolls II: Daggerfall)

A recreation of The Elder Scrolls II: Daggerfall in the Unity engine that modernizes the classic RPG while maintaining its gameplay.

#### DevilutionX (Diablo)

A port of Diablo and Hellfire that allows the game to run on modern systems with quality-of-life improvements.

```mermaid
flowchart TD
    subgraph "RPG Reimplementations"
        openmw["OpenMW\n(Morrowind)"]
        dfu["Daggerfall Unity\n(Daggerfall)"]
        dx["DevilutionX\n(Diablo)"]
        exult["Exult\n(Ultima VII)"]
        reone["reone\n(KOTOR)"]
    end
    
    subgraph "Key Components"
        renderer["Rendering Engine"]
        physics["Physics System"]
        scripting["Scripting Engine"]
        audio["Audio System"]
        input["Input Handling"]
        ui["User Interface"]
        mod["Mod Support"]
    end
    
    openmw --> renderer
    openmw --> physics
    openmw --> scripting
    openmw --> audio
    openmw --> input
    openmw --> ui
    openmw --> mod
    
    dfu --> renderer
    dfu --> physics
    dfu --> scripting
    dfu --> audio
    dfu --> input
    dfu --> ui
    dfu --> mod
```

Sources: [README.md:167-167](), [README.md:169-169](), [README.md:183-185]()

### Strategy Game Reimplementations

Strategy games have some of the most successful and complete open-source reimplementations:

#### OpenTTD (Transport Tycoon Deluxe)

OpenTTD is a fully functional reimplementation of Transport Tycoon Deluxe with numerous enhancements that far surpass the original game's capabilities.

#### OpenRCT2 (RollerCoaster Tycoon 2)

An open-source reimplementation of RollerCoaster Tycoon 2 that adds features like multiplayer support and user interface improvements.

#### Julius (Caesar III)

An open-source reimplementation of the classic city builder Caesar III that maintains the original game's look and feel while fixing bugs and adding quality-of-life improvements.

#### OpenRA (Command & Conquer series)

OpenRA is a modern reimplementation of several Westwood Studios real-time strategy games, including Command & Conquer, Red Alert, and Dune 2000. It offers updated rendering, modern control schemes, and cross-platform support.

```mermaid
graph TD
    subgraph "Strategy Game Reimplementations"
        openttd["OpenTTD\n(Transport Tycoon Deluxe)"]
        openrct2["OpenRCT2\n(RollerCoaster Tycoon 2)"]
        julius["Julius\n(Caesar III)"]
        openra["OpenRA\n(C&C, Red Alert, Dune 2000)"]
    end
    
    subgraph "Contributions"
        bug["Bug Fixes"]
        multi["Multiplayer Support"]
        ui["UI Improvements"]
        mod["Modding Support"]
        ai["Enhanced AI"]
        res["Higher Resolutions"]
        plat["Cross-Platform"]
        content["Community Content"]
    end
    
    openttd --> bug
    openttd --> multi
    openttd --> ui
    openttd --> mod
    openttd --> ai
    openttd --> res
    openttd --> plat
    openttd --> content
    
    openrct2 --> bug
    openrct2 --> multi
    openrct2 --> ui
    openrct2 --> mod
    openrct2 --> res
    openrct2 --> plat
    
    julius --> bug
    julius --> ui
    julius --> res
    julius --> plat
    
    openra --> bug
    openra --> multi
    openra --> ui
    openra --> mod
    openra --> ai
    openra --> res
    openra --> plat
    openra --> content
```

Sources: [README.md:40-43](), [README.md:55-55](), [README.md:140-142]()

### First-Person Shooter Reimplementations

#### id Software Games

id Software has released the source code for many of their classic games, leading to numerous ports and enhancements:

- DOOM and variants
- Quake series
- Wolfenstein 3D

These official source releases have enabled the games to be ported to virtually every platform while adding modern features.

#### The Dark Mod

A first-person stealth game that began as a total conversion mod for Doom 3 but evolved into a standalone open-source game inspired by the Thief series.

```mermaid
flowchart LR
    subgraph "id Software Source Releases"
        doom["DOOM"]
        doom64["DOOM64-RE"]
        doom3["DOOM 3 BFG"]
        quake["Quake"]
        quake2["Quake 2"]
        quake3["Quake III Arena"]
        wolf3d["Wolfenstein 3D"]
    end
    
    subgraph "Community Projects"
        ports["Ports to New Platforms"]
        mods["Modding Support"]
        multiplayer["Enhanced Multiplayer"]
        graphics["Graphics Improvements"]
        fixes["Bug Fixes"]
        additions["New Game Content"]
    end
    
    doom --> ports
    doom --> mods
    doom --> multiplayer
    doom --> graphics
    doom --> fixes
    doom --> additions
    
    quake --> ports
    quake --> mods
    quake --> multiplayer
    quake --> graphics
    quake --> fixes
```

Sources: [README.md:70-87](), [README.md:79-79]()

## Technical Approaches to Reimplementation

Open-source reimplementations typically use one of these approaches:

| Approach | Description | Examples |
|----------|-------------|----------|
| Clean-Room Engineering | Developers create a new engine without examining the original source code | OpenTTD, OpenMW |
| Reverse Engineering | Analyzing the compiled binaries to understand how the original works | Super Mario 64, Zelda 3 |
| Official Source Base | Starting with officially released source code and improving it | DOOM ports, Quake engines |
| Engine Recreation | Recreating the game logic while requiring original assets | OpenRCT2, Julius |
| Port/Translation | Translating the original code to work on new platforms | DevilutionX |

```mermaid
graph TD
    subgraph "Implementation Approaches"
        clean["Clean-Room Engineering"]
        reverse["Reverse Engineering"]
        official["Official Source Code"]
        recreation["Engine Recreation"]
        port["Port/Translation"]
    end
    
    clean -->|"Uses original game specifications"| clean_spec["- Black box testing\n- Documentation analysis\n- Community knowledge"]
    reverse -->|"Uses original binaries"| reverse_spec["- Disassembly analysis\n- Memory examination\n- Behavior replication"]
    official -->|"Uses released source"| official_spec["- Code cleanup\n- Platform adaptation\n- Feature enhancement"]
    recreation -->|"Uses game assets"| recreation_spec["- Asset loading\n- Game logic recreation\n- API compatibility"]
    port -->|"Uses original code"| port_spec["- Language translation\n- API adaptation\n- Platform-specific fixes"]
```

Sources: [README.md:31-33](), [README.md:40-43](), [README.md:55-55](), [README.md:71-87](), [README.md:101-103](), [README.md:123-127](), [README.md:169-169]()

## Legal Considerations

Open-source reimplementations operate in a specific legal framework:

1. The engine code is developed as open-source software
2. The original game assets (graphics, sounds, music, levels) remain copyrighted
3. Users typically need to own a legal copy of the original game for its data files
4. Some projects have created free alternative assets to avoid copyright issues

```mermaid
flowchart TD
    subgraph "Legal Structure"
        engine["Game Engine Code"]
        assets["Game Assets"]
        distribution["Distribution Model"]
    end
    
    engine -->|"Open Source"| engine_detail["- Licensed under GPL, MIT, etc.\n- Freely modifiable\n- Community contributions"]
    assets -->|"Typically Copyrighted"| assets_detail["- Original game data required\n- Some projects create free alternatives\n- Not included in repositories"]
    distribution -->|"Common approach"| dist_detail["- Engine code distributed freely\n- Users must supply game data\n- Installation tools help users"]
```

Sources: [README.md:3-3](), [README.md:40-43](), [README.md:55-55]()

## Examples by Genre

### Business and Tycoon Games
- **OpenRCT2** - RollerCoaster Tycoon 2 reimplementation
- **OpenTTD** - Transport Tycoon Deluxe reimplementation

Sources: [README.md:40-43]()

### City-Building Games
- **Akhenaten** - Based on Pharaoh + Cleopatra
- **Julius** - Caesar III reimplementation
- **Unknown Horizons** - Inspired by Anno series

Sources: [README.md:47-59]()

### First-Person Games
- **id Software games** (DOOM, Quake series, Wolfenstein 3D)
- **The Dark Mod** - Thief-inspired stealth game

Sources: [README.md:70-87]()

### Role-Playing Games
- **OpenMW** - The Elder Scrolls III: Morrowind
- **Daggerfall Unity** - The Elder Scrolls II: Daggerfall
- **DevilutionX** - Diablo and Hellfire
- **OpenEnroth** - Might and Magic VI-VIII
- **reone** - Knights of the Old Republic

Sources: [README.md:167-189]()

### Real-Time Strategies
- **OpenRA** - Command & Conquer, Red Alert, and Dune 2000
- **Dune II The Maker** - Dune II
- **FreeSef.net** - The Settlers I
- **OpenAge** - Age of Empires series
- **KeeperFX** - Dungeon Keeper

Sources: [README.md:127-142]()

### Turn-Based Strategies
- **fheroes2** - Heroes of Might and Magic II
- **OpenXcom** - UFO: Enemy Unknown/X-COM series
- **VCMI Project** - Heroes of Might and Magic III

Sources: [README.md:239-253]()

## Benefits of Open Source Reimplementations

Open source reimplementations provide numerous advantages:

| Benefit | Description |
|---------|-------------|
| Preservation | Keeps classic games playable on modern hardware |
| Cross-platform | Enables games to run on Windows, macOS, Linux, mobile, etc. |
| Bug fixes | Fixes long-standing issues in the original games |
| Modding | Provides enhanced modding capabilities |
| Multiplayer | Often adds or improves multiplayer functionality |
| Performance | Optimized for modern hardware |
| Accessibility | Adds features for players with disabilities |
| Community | Creates active development communities |

Sources: [README.md:31-33](), [README.md:40-43](), [README.md:55-55](), [README.md:71-87](), [README.md:140-142](), [README.md:185-185]()

## Key Reimplementation Projects

The following table highlights some of the most notable and complete open-source reimplementations:

| Original Game | Reimplementation | Key Features |
|---------------|-----------------|--------------|
| The Elder Scrolls III: Morrowind | OpenMW | Cross-platform, modern rendering, extended modding |
| RollerCoaster Tycoon 2 | OpenRCT2 | Multiplayer, bug fixes, plugins, improved UI |
| Transport Tycoon Deluxe | OpenTTD | Larger maps, network play, custom AI, new features |
| Command & Conquer series | OpenRA | Modern UI, rebalanced gameplay, modding framework |
| Diablo | DevilutionX | Quality-of-life features, controller support, cross-platform |
| UFO: Enemy Unknown | OpenXcom | Moddability, bug fixes, enhanced AI, improved UI |
| Heroes of Might and Magic III | VCMI | AI improvements, new game features, mods support |
| Caesar III | Julius | Bug fixes, quality-of-life improvements, modern platforms |

Sources: [README.md:40-43](), [README.md:55-55](), [README.md:140-142](), [README.md:169-169](), [README.md:185-185](), [README.md:247-247](), [README.md:253-253]()

## Related Resources

For more information on open-source game reimplementations, the following resources are available:

- [Awesome Game Remakes](https://github.com/radek-sprta/awesome-game-remakes)
- [List of (interesting) FOSS game engine replacement projects](https://forum.openmw.org/viewtopic.php?p=57882)
- [Open Source Game Clones](https://osgameclones.com)

For information about different types of open-source game projects beyond reimplementations, see [Open Source Game Project Types](#3).

Sources: [README.md:255-269]()

---

