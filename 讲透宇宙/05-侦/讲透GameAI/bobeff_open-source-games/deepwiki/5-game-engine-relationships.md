<!-- source: DeepWiki mcp.deepwiki.com · repo bobeff/open-source-games · page 5 Game Engine Relationships · fetched 2026-11-12 -->

# Game Engine Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document provides a comprehensive overview of the game engines used across the repository's projects and the relationships between games that share common engines. It focuses on identifying engine ecosystems, detailing implementation technologies, and mapping the connections between original commercial games and their open-source reimplementations. For information about specific game project types, see [Open Source Game Project Types](#3).

## Major Open Source Game Engines

Several established open-source game engines are used by multiple projects in the repository. These engines provide complete frameworks for game development that can be leveraged by different projects.

### Engine Ecosystem Overview

```mermaid
graph TD
    subgraph "Major Open Source Engines"
        godot["Godot Engine"]
        bevy["Bevy Engine"]
        spring["Spring RTS Engine"]
        unity["Unity Engine"]
    end
    
    subgraph "Games Using Godot"
        liblast["Liblast"]
        uh_port["Unknown Horizons Port"]
    end
    
    subgraph "Games Using Bevy"
        jumpy["Fish Folk: Jumpy"]
    end
    
    subgraph "Games Using Spring"
        zerok["Zero-K"]
        bar["Beyond All Reason (BAR)"]
    end
    
    subgraph "Games Using Unity"
        dfunity["Daggerfall Unity"]
    end
    
    godot --> liblast
    godot --> uh_port
    bevy --> jumpy
    spring --> zerok
    spring --> bar
    unity --> dfunity
```

Sources: [README.md:77-77](), [README.md:59-59](), [README.md:95-96](), [README.md:119-119](), [README.md:148-148](), [README.md:167-167]()

### Godot Engine Projects

The [Godot Engine](https://github.com/godotengine/godot) is a feature-rich, MIT-licensed 2D and 3D game engine that has gained significant adoption in the open-source community.

| Game | Description | Repository |
|------|-------------|------------|
| Liblast | A libre multiplayer FPS game built with Godot 4 engine | [liblast/liblast](https://codeberg.org/liblast/liblast) |
| Unknown Horizons (Godot port) | A port of the 2D realtime strategy simulation game to Godot | [unknown-horizons/godot-port](https://github.com/unknown-horizons/godot-port) |

Sources: [README.md:77-77](), [README.md:59-59]()

### Bevy Engine Projects

[Bevy](https://github.com/bevyengine/bevy) is a data-driven game engine written in Rust, focusing on developer productivity and performance.

| Game | Description | Repository |
|------|-------------|------------|
| Fish Folk: Jumpy | A tactical 2D shooter | [fishfolk/jumpy](https://github.com/fishfolk/jumpy) |

Sources: [README.md:95-96]()

### Spring RTS Engine Projects

The [Spring Engine](https://github.com/spring/spring) is an RTS game engine designed specifically for real-time strategy games with large-scale battles.

| Game | Description | Repository |
|------|-------------|------------|
| Zero-K | RTS game with physical projectiles, smart units and a powerful UI | [ZeroK-RTS/Zero-K](https://github.com/ZeroK-RTS/Zero-K) |
| Beyond All Reason (BAR) | An RTS game focusing on balance and competitive gameplay | [beyond-all-reason/Beyond-All-Reason](https://github.com/beyond-all-reason/Beyond-All-Reason) |

Sources: [README.md:119-119](), [README.md:147-148]()

### Unity Engine Projects

While Unity itself is not open-source, some projects in the repository use Unity as their underlying engine while making their own code open-source.

| Game | Description | Repository |
|------|-------------|------------|
| Daggerfall Unity | An open-source recreation of The Elder Scrolls II: Daggerfall in Unity | [Interkarma/daggerfall-unity](https://github.com/Interkarma/daggerfall-unity) |

Sources: [README.md:167-167]()

## Custom Engine Implementations

Many projects in the repository have developed their own custom engines, either from scratch or as forks of existing technology.

```mermaid
graph TD
    subgraph "Custom Engines"
        openmw["OpenMW Engine"]
        openra["OpenRA Engine"]
        freeciv["Freeciv Engine"]
        wesnoth["Wesnoth Engine"]
        veloren["Veloren Engine"]
        kandria["Trial Engine (Kandria)"]
        permafrost["Permafrost Engine"]
    end
    
    subgraph "Games"
        morrowind_game["The Elder Scrolls III: Morrowind"]
        cnc_games["Command & Conquer Series"]
        ra_games["Red Alert Series"]
        dune_games["Dune 2000"]
        civ_games["Civilization-like Games"]
        fantasy_tbs["Fantasy Turn-Based Strategy"]
        voxel_rpg["Voxel-based RPG"]
        action_rpg["Action RPG"]
        rts_games["Custom RTS Games"]
    end
    
    openmw --> morrowind_game
    openra --> cnc_games
    openra --> ra_games
    openra --> dune_games
    freeciv --> civ_games
    wesnoth --> fantasy_tbs
    veloren --> voxel_rpg
    kandria --> action_rpg
    permafrost --> rts_games
```

Sources: [README.md:185-185](), [README.md:141-141](), [README.md:243-243](), [README.md:249-249](), [README.md:195-195](), [README.md:177-177](), [README.md:143-143]()

### Notable Custom Engines

| Engine | Description | Implementation Language | Games |
|--------|-------------|-------------------------|-------|
| OpenMW | A modern engine reimplementing and extending the Gamebryo engine | C++ | The Elder Scrolls III: Morrowind |
| OpenRA | Engine for Command & Conquer, Red Alert, and Dune 2000 | C# | C&C series, Red Alert series, Dune 2000 |
| Freeciv Engine | Engine for Civilization-like gameplay | C | Freeciv |
| Wesnoth Engine | Turn-based strategy engine | C++ | The Battle for Wesnoth |
| Veloren Engine | Voxel-based multiplayer RPG engine | Rust | Veloren |
| Trial Engine | A Common Lisp game engine | Common Lisp | Kandria |
| Permafrost Engine | RTS game engine | C | RTS games |

Sources: [README.md:185-185](), [README.md:141-141](), [README.md:243-243](), [README.md:249-249](), [README.md:195-195](), [README.md:177-177](), [README.md:143-143]()

## Commercial Game Reimplementations

A significant portion of the repository consists of open-source reimplementations of commercial game engines, allowing the original games to be played on modern platforms with enhancements.

```mermaid
flowchart TD
    subgraph "Original Commercial Games"
        morrowind["The Elder Scrolls III: Morrowind"]
        daggerfall["The Elder Scrolls II: Daggerfall"]
        kotor["Knights of the Old Republic"]
        diablo["Diablo"]
        rct2["RollerCoaster Tycoon 2"]
        ttd["Transport Tycoon Deluxe"]
        caesar3["Caesar III"]
        hmm2["Heroes of Might and Magic II"]
        hmm3["Heroes of Might and Magic III"]
        xcom["X-COM Games"]
        doom["DOOM Series"]
        quake["Quake Series"]
        wolf3d["Wolfenstein 3D"]
        gta3["GTA III"]
        gtavc["GTA Vice City"]
        tr["Tomb Raider"]
    end
    
    subgraph "Open Source Reimplementations"
        openmw_engine["OpenMW"]
        dfunity_engine["Daggerfall Unity"]
        reone_engine["reone"]
        devilutionx["DevilutionX"]
        openrct2["OpenRCT2"]
        openttd["OpenTTD"]
        julius["Julius"]
        fheroes2["fheroes2"]
        vcmi["VCMI"]
        openxcom["OpenXcom"]
        open_doom["DOOM Source Ports"]
        open_quake["Quake Source Ports"]
        open_wolf["Wolf3D Source Ports"]
        openrw["OpenRW"]
        re3["RE3"]
        openlara["OpenLara"]
    end
    
    morrowind --> openmw_engine
    daggerfall --> dfunity_engine
    kotor --> reone_engine
    diablo --> devilutionx
    rct2 --> openrct2
    ttd --> openttd
    caesar3 --> julius
    hmm2 --> fheroes2
    hmm3 --> vcmi
    xcom --> openxcom
    doom --> open_doom
    quake --> open_quake
    wolf3d --> open_wolf
    gta3 --> openrw
    gta3 --> re3
    gtavc --> re3
    tr --> openlara
```

Sources: [README.md:185-185](), [README.md:167-167](), [README.md:189-189](), [README.md:169-169](), [README.md:41-41](), [README.md:43-43](), [README.md:55-55](), [README.md:239-239](), [README.md:253-253](), [README.md:247-247](), [README.md:71-76](), [README.md:81-85](), [README.md:87-87](), [README.md:221-221](), [README.md:225-225](), [README.md:219-219]()

### Elder Scrolls Series Engines

The Elder Scrolls series has several open-source reimplementations that allow the original games to be played on modern platforms with enhancements.

| Original Game | Reimplementation | Description |
|---------------|------------------|-------------|
| The Elder Scrolls III: Morrowind | OpenMW | A modern engine reimplementing and extending the Gamebryo engine |
| The Elder Scrolls II: Daggerfall | Daggerfall Unity | An open-source recreation in the Unity engine |

Sources: [README.md:185-185](), [README.md:167-167]()

### id Software Game Engines

id Software's games have been open-sourced and have spawned numerous source ports and reimplementations.

| Original Game | Reimplementation | Description |
|---------------|------------------|-------------|
| DOOM | Various source ports | Based on id Software's released source code |
| DOOM 64 | DOOM64-RE | Complete reverse engineering |
| Quake series | Various source ports | Based on id Software's released source code |
| Wolfenstein 3D | Wolf3D source ports | Based on id Software's released source code |

Sources: [README.md:71-76](), [README.md:81-85](), [README.md:87-87]()

### Strategy Game Engines

Several strategy game engines have been reimplemented to allow the original games to be played on modern platforms.

| Original Game | Reimplementation | Description |
|---------------|------------------|-------------|
| Transport Tycoon Deluxe | OpenTTD | Open-source simulation game based on TTD |
| RollerCoaster Tycoon 2 | OpenRCT2 | Open-source reimplementation of RCT2 |
| Caesar III | Julius | Open-source reimplementation of Caesar III |
| Heroes of Might and Magic II | fheroes2 | Recreation of the HoMM2 game engine |
| Heroes of Might and Magic III | VCMI | Open-source engine for HoMM3 |
| X-COM games | OpenXcom | Open-source clone of UFO: Enemy Unknown and X-COM: TFTD |

Sources: [README.md:43-43](), [README.md:41-41](), [README.md:55-55](), [README.md:239-239](), [README.md:253-253](), [README.md:247-247]()

## Implementation Technologies

The repository's projects utilize various programming languages and technologies to implement their engines.

```mermaid
graph TD
    subgraph "Programming Languages"
        cpp["C++"]
        c["C"]
        csharp["C#"]
        rust["Rust"]
        lisp["Common Lisp"]
        java["Java"]
        kotlin["Kotlin"]
        js["JavaScript"]
    end
    
    subgraph "Notable Engines"
        openmw["OpenMW"]
        openra["OpenRA"]
        veloren["Veloren"]
        kandria["Kandria"]
        minosoft["Minosoft"]
        micropolisjs["micropolisJS"]
        freeciv["Freeciv"]
        permafrost["Permafrost Engine"]
    end
    
    cpp --> openmw
    csharp --> openra
    rust --> veloren
    lisp --> kandria
    java --> minosoft
    kotlin --> minosoft
    js --> micropolisjs
    c --> freeciv
    c --> permafrost
```

Sources: [README.md:185-185](), [README.md:141-141](), [README.md:195-195](), [README.md:177-177](), [README.md:199-199](), [README.md:57-57](), [README.md:243-243](), [README.md:143-143]()

### Language Distribution

The repository contains games implemented in various programming languages, each with its own characteristics and strengths.

| Language | Notable Projects | Characteristics |
|----------|------------------|-----------------|
| C++ | OpenMW, Wesnoth, OpenXcom | Performance, direct hardware access |
| C# | OpenRA, Daggerfall Unity, Ambermoon.net | Cross-platform via .NET, Unity integration |
| Rust | Veloren | Memory safety, performance, modern language features |
| Common Lisp | Kandria | Dynamic typing, metaprogramming capabilities |
| C | Freeciv, Permafrost Engine | Low-level control, performance |
| JavaScript | micropolisJS | Web platform support |
| Java/Kotlin | Minosoft | Cross-platform, JVM ecosystem |

Sources: [README.md:185-185](), [README.md:141-141](), [README.md:167-167](), [README.md:165-165](), [README.md:195-195](), [README.md:177-177](), [README.md:243-243](), [README.md:143-143](), [README.md:57-57](), [README.md:199-199]()

## Cross-Platform Support

Many of the engines in the repository are designed to be cross-platform, allowing games to run on multiple operating systems.

```mermaid
graph TD
    subgraph "Operating Systems"
        win["Windows"]
        mac["macOS"]
        linux["Linux"]
        android["Android"]
        ios["iOS"]
        web["Web Browsers"]
    end
    
    subgraph "Cross-Platform Engines"
        godot["Godot Engine"]
        bevy["Bevy Engine"]
        openmw["OpenMW"]
        openra["OpenRA"]
        openttd["OpenTTD"]
        freeciv["Freeciv"]
        wesnoth["Battle for Wesnoth"]
        unciv["Unciv"]
    end
    
    godot --> win
    godot --> mac
    godot --> linux
    godot --> android
    godot --> ios
    godot --> web
    
    bevy --> win
    bevy --> mac
    bevy --> linux
    bevy --> web
    
    openmw --> win
    openmw --> mac
    openmw --> linux
    openmw --> android
    
    openra --> win
    openra --> mac
    openra --> linux
    
    openttd --> win
    openttd --> mac
    openttd --> linux
    openttd --> android
    
    freeciv --> win
    freeciv --> mac
    freeciv --> linux
    
    wesnoth --> win
    wesnoth --> mac
    wesnoth --> linux
    
    unciv --> win
    unciv --> mac
    unciv --> linux
    unciv --> android
```

Sources: [README.md:77-77](), [README.md:95-96](), [README.md:185-185](), [README.md:141-141](), [README.md:43-43](), [README.md:243-243](), [README.md:249-249](), [README.md:251-251]()

### Notable Cross-Platform Projects

| Engine/Game | Windows | macOS | Linux | Android | iOS | Web |
|-------------|---------|-------|-------|---------|-----|-----|
| Godot Engine | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Bevy Engine | ✓ | ✓ | ✓ | - | - | ✓ |
| OpenMW | ✓ | ✓ | ✓ | ✓ | - | - |
| OpenRA | ✓ | ✓ | ✓ | - | - | - |
| OpenTTD | ✓ | ✓ | ✓ | ✓ | ✓ | - |
| Freeciv | ✓ | ✓ | ✓ | - | - | ✓ |
| Battle for Wesnoth | ✓ | ✓ | ✓ | - | - | - |
| Unciv | ✓ | ✓ | ✓ | ✓ | - | - |

Sources: [README.md:77-77](), [README.md:95-96](), [README.md:185-185](), [README.md:141-141](), [README.md:43-43](), [README.md:243-243](), [README.md:249-249](), [README.md:251-251]()

## Game Engine Feature Comparison

Different engines in the repository specialize in different types of gameplay and feature sets.

| Engine | 2D Support | 3D Support | Multiplayer | Physics | Scripting | Target Game Types |
|--------|------------|------------|------------|---------|-----------|-------------------|
| Godot | ✓ | ✓ | ✓ | ✓ | GDScript, C# | General purpose |
| Bevy | ✓ | ✓ | ✓ | ✓ | Rust | General purpose |
| Spring RTS | - | ✓ | ✓ | ✓ | Lua | RTS games |
| OpenMW | - | ✓ | - | ✓ | Lua | RPGs |
| OpenRA | ✓ | - | ✓ | Limited | C# | RTS games |
| Freeciv Engine | ✓ | - | ✓ | - | Lua | Turn-based strategy |
| Wesnoth Engine | ✓ | - | ✓ | - | Lua | Turn-based strategy |
| Veloren Engine | - | ✓ (Voxel) | ✓ | ✓ | Lua | Voxel RPG |

Sources: [README.md:77-77](), [README.md:95-96](), [README.md:119-119](), [README.md:148-148](), [README.md:185-185](), [README.md:141-141](), [README.md:243-243](), [README.md:249-249](), [README.md:195-195]()

## Summary

The open-source games repository showcases a diverse ecosystem of game engines, from general-purpose engines like Godot to specialized implementations for specific genres or commercial game reimplementations. These engines vary in their implementation technologies, cross-platform support, and feature sets, providing a rich landscape for open-source game development.

The relationships between games and engines demonstrate several patterns:
1. Commercial games reimplemented with open-source engines to run on modern platforms
2. Original games built on established open-source engines like Godot or Bevy
3. Custom engines developed for specific games or genres
4. Specialized engines shared among multiple games in the same series or genre

This diversity reflects the vibrant and collaborative nature of the open-source game development community.

Sources: [README.md:1-270]()

---

