<!-- source: DeepWiki mcp.deepwiki.com · repo jynew/jynew · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- COMMUNITY_LICENSE_FOR_JYX2/COMMUNITY_LICENSE_FOR_JYX2.md
- COMMUNITY_LICENSE_FOR_JYX2/README.md
- LICENSE
- README.md
- jyx2/Assets/0_GameStart.unity
- jyx2/Assets/3D/COMMUNITY_LICENSE_FOR_JYX2.md
- jyx2/Assets/3DScene/COMMUNITY_LICENSE_FOR_JYX2.md
- jyx2/Assets/3DScene/Model/BigMap/Materials/bigmap_zoom_out/water.mat
- jyx2/Assets/3DScene/Model/Common/Water/Materials/JYX2_water_1.mat
- jyx2/Assets/3DScene/Model/Common/Water/Materials/JYX2_water_2.mat
- jyx2/Assets/BuildSource/COMMUNITY_LICENSE_FOR_JYX2.md
- jyx2/Assets/BuildSource/Lua/main.lua
- jyx2/Assets/BuildSource/head/54.png
- jyx2/Assets/Jyx2UI/Res/Decal/decal.battleblock.mat
- jyx2/Assets/Mods/JYX2/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/JYX2/Maps/GameMaps/74_xiakedao.unity
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEditor/Sirenix.Serialization.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEditor/Sirenix.Utilities.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEmitAndNoEditor/Sirenix.Serialization.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEmitAndNoEditor/Sirenix.Utilities.dll.meta
- jyx2/Assets/Prefabs/Jyx2UI/MessageBox.prefab
- jyx2/Assets/Prefabs/Jyx2UI/MessageBox.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/ModPanelNew.prefab
- jyx2/Assets/Prefabs/LICENSE_FOR_JYX2.txt
- jyx2/Assets/Resources/RELEASE_NOTE_PLATFORM.txt
- jyx2/Assets/Scripts/GameSave/GameRuntimeData.cs
- jyx2/Assets/Scripts/GameSave/RoleInstance.cs
- jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs
- jyx2/Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs
- jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs
- jyx2/Packages/manifest.json
- jyx2/Packages/packages-lock.json
- jyx2/ProjectSettings/PackageManagerSettings.asset
- jyx2/ProjectSettings/ProjectSettings.asset
- jyx2/ProjectSettings/ProjectVersion.txt
- jyx2/ProjectSettings/QualitySettings.asset
- jyx2/UserSettings/EditorUserSettings.asset

</details>



## Purpose and Scope

Jyx2 (金庸群侠传3D重制版) is an open-source武侠 (wuxia) RPG framework designed to pay tribute to the classic game *Jin Yong Qun Xia Zhuan* (金庸群侠传) while providing a platform for modding and secondary development. This document provides a high-level overview of the project's architecture, core systems, and features.

The framework is built using Unity and supports creating complete RPG experiences with turn-based combat, character development, open-world exploration, and extensive modding capabilities. For detailed implementation information about specific systems, please refer to the corresponding wiki pages referenced throughout this document.

Sources: [README.md:26-35]()

## Project Goals

- Recreate the classic *Jin Yong Qun Xia Zhuan* DOS game using modern technology
- Provide a unified platform for developing mods and extensions
- Support community contributions to improve the project
- Serve as a reference for game development learning

The project is free and open-source, supported entirely by volunteer efforts and contributions from the community.

Sources: [README.md:37-42](), [README.md:33-35]()

## System Architecture Overview

Jyx2 employs a modular architecture with several interconnected systems that work together to create a complete RPG framework.

### High-Level Architecture

```mermaid
graph TD
    classDef moduleClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    A["Core Game Logic"] -->|"State Management"| B["Game Runtime Data"]
    A -->|"Script Execution"| C["Lua-C# Bridge"]
    
    C -->|"Exposes Game Functions"| D["Lua Scripts"]
    C -->|"Controls Game Flow"| E["Event System"]
    
    B --> F["Character System"]
    B --> G["Item System"]
    B --> H["Save/Load System"]
    
    I["Mod Management"] --> J["Asset Loading"]
    J -->|"Loads Resources"| A
    J -->|"Loads Maps"| K["World Map System"]
    
    K --> L["Navigation System"]
    K --> M["Player Controller"]
    
    N["Battle System"] --> O["Battle Grid Manager"]
    N --> P["AI System"]
    N --> Q["Skill System"]
    
    R["UI System"] --> S["Main UI"]
    R --> T["Battle UI"]
    R --> U["Character UI"]
    
    A --> K
    A --> N
    A --> R
    
    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S,T,U moduleClass
```

The architecture is built around these key components:

1. **Core Game Logic**: Central system that manages game state and coordinates between different subsystems
2. **Lua-C# Bridge**: Interface between C# game code and Lua scripts that define game behavior
3. **Game Runtime Data**: Maintains the state of the game world, characters, and player progress
4. **Mod Management**: Handles loading and integration of custom content and modifications
5. **World Map System**: Manages player movement, navigation, and scene transitions
6. **Battle System**: Implements turn-based tactical combat on a grid
7. **UI System**: Provides user interfaces for interaction with the game

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs](), [README.md:129-142](), [jyx2/Assets/Scripts/GameSave/GameRuntimeData.cs]()

### System Integration Flow

```mermaid
flowchart TD
    subgraph "Player Interaction"
        Input["Input System"]
        UI["UI System"]
    end
    
    subgraph "Core Game Systems"
        LuaBridge["Jyx2LuaBridge"]
        GameData["GameRuntimeData"]
        EventSystem["Event System"]
    end
    
    subgraph "Game Content"
        Maps["Game Maps"]
        Characters["Character System"]
        Items["Item System"]
        Battle["Battle System"]
    end
    
    subgraph "Modding Framework"
        ModLoader["Mod Loader"]
        AssetLoader["Asset Loading System"]
        LuaScripts["Lua Scripts"]
    end
    
    Input --> UI
    UI --> LuaBridge
    
    LuaBridge <--> GameData
    LuaBridge <--> EventSystem
    
    EventSystem --> Maps
    EventSystem --> Characters
    EventSystem --> Items
    EventSystem --> Battle
    
    ModLoader --> AssetLoader
    ModLoader --> LuaScripts
    
    AssetLoader --> Maps
    AssetLoader --> Characters
    AssetLoader --> Items
    
    LuaScripts --> LuaBridge
```

The flow of execution in the game follows this general pattern:

1. Player input is processed by the Input System and directed to UI elements
2. UI actions trigger functions in the Jyx2LuaBridge
3. The bridge executes the appropriate Lua scripts and updates GameRuntimeData
4. Events are dispatched to relevant subsystems (maps, characters, items, battle)
5. The Mod System provides custom content that integrates with the core game systems

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:42-48](), [jyx2/Assets/Scripts/GameSave/GameRuntimeData.cs:103-117]()

## Core Components

### Lua-C# Bridge (Jyx2LuaBridge)

The Jyx2LuaBridge serves as the critical connection point between Lua scripts and the C# game code. It exposes over 100 functions to Lua scripts, allowing them to control every aspect of the game, from character interactions to battle mechanics.

Key features:
- Execution of Lua scripts in the Unity main thread
- Exposure of C# functions to Lua
- Event dispatching between game systems
- Management of game state transitions

For more detailed information, see [Lua-C# Bridge](#2.1).

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:37-48](), [jyx2/Assets/BuildSource/Lua/main.lua:22-53]()

### Game Runtime Data

The GameRuntimeData class serves as the central state management system for the entire game. It maintains:

- Character data for all roles in the game
- Player team composition
- World map and submap data
- Inventory and item information
- Game flags and counters
- Save/load functionality

For more detailed information, see [Game State Management](#2.2).

Sources: [jyx2/Assets/Scripts/GameSave/GameRuntimeData.cs:102-140]()

### Character System (RoleInstance)

The character system revolves around the RoleInstance class, which represents both player characters and NPCs in the game world. Each character has:

- Basic attributes (attack, defense, etc.)
- Skills and abilities
- Inventory
- Health and energy status
- Experience and leveling mechanics

For more detailed information, see [Character System](#2.3).

Sources: [jyx2/Assets/Scripts/GameSave/RoleInstance.cs:23-74]()

### Mod System

The mod system allows for extensive customization and extension of the base game. Key components include:

- Mod loader for different sources (native, manual, Steam Workshop)
- Resource loading system for mod assets
- Integration with the core game systems
- Support for custom Lua scripts, maps, characters, and items

For more detailed information, see [Mod System](#4).

Sources: [README.md:85-94](), [jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs](), [jyx2/Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs]()

## Sample Mods

The project includes several sample mods to demonstrate its capabilities:

### 1. City Dream Soul Passing (渡城残魂传)

A 3-4 hour RPG experience where players take on the role of "Mo Chuanlin," a martial arts master whose soul has been transported into a beggar's body. Features include:

- Multiple endings
- Various team members to recruit
- Over ten learnable martial arts
- Hundreds of different items

Sources: [README.md:48-57]()

### 2. Infinite Rogue-like Wuxia

A roguelike demo featuring:
- Automatic battles
- Rewards for completing levels
- Team building mechanics
- Increasing difficulty and better rewards
- Permanent death (no save/load)

Sources: [README.md:65-81]()

### 3. Jin Yong Qun Xia Zhuan 3D Remake

A complete recreation of the classic game with:
- Turn-based tactical combat
- Open world exploration
- Character development
- The original storyline and characters

Sources: [README.md:85-91]()

## Technical Implementation

### Development Environment

The project is built on:
- Unity 2020.3.32.f1c1
- Uses xLua for Lua scripting
- Employs UniTask for asynchronous programming
- EasySave3 for game saving
- UGUI for user interfaces
- Default render pipeline with cartoon rendering style

Sources: [README.md:129-142]()

### Game Flow Process

```mermaid
sequenceDiagram
    participant Player
    participant UI as "UI System"
    participant LuaBridge as "Jyx2LuaBridge"
    participant LuaScript as "Lua Scripts"
    participant GameData as "GameRuntimeData"
    participant Systems as "Game Systems"
    
    Player->>UI: Input Action
    UI->>LuaBridge: Call Bridge Function
    LuaBridge->>LuaScript: Execute Script
    LuaScript->>LuaBridge: Call C# Functions
    LuaBridge->>GameData: Update Game State
    LuaBridge->>Systems: Dispatch Events
    Systems-->>GameData: Update Data
    Systems-->>UI: Update Display
    UI-->>Player: Visual Feedback
```

The game follows a script-driven flow where:
1. Player actions trigger UI events
2. UI calls into the Jyx2LuaBridge
3. The bridge executes Lua scripts that define game behavior
4. Scripts use bridge functions to manipulate game state
5. The bridge updates GameRuntimeData and dispatches events
6. Game systems respond to events and update the UI
7. The player receives visual feedback

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:42-48](), [jyx2/Assets/BuildSource/Lua/main.lua:22-56]()

## Getting Started

The project is designed to be accessible for both players and developers:

- For players: The game can be played on PC, MAC, or mobile platforms
- For developers: The codebase is fully open-source and documented
- For modders: A comprehensive modding framework allows for creating custom content

For more information on setting up the development environment, see the project's [Wiki](https://github.com/jynew/jynew/wiki/1.1%E5%87%86%E5%A4%87%E5%BC%80%E5%A7%8B) and [Developer Manual](https://xiastart.feishu.cn/wiki/wikcn2iOszRsrux9WlxEye0OVMc).

Sources: [README.md:147-151]()

## Licensing and Attribution

- The project follows the MIT license with additional [Community License for JYX2](https://github.com/jynew/jynew/tree/main/COMMUNITY_LICENSE_FOR_JYX2)
- Third-party plugins and resources have their own licensing requirements
- Commercial use of the project's assets is not permitted without authorization

Sources: [README.md:153-158]()

## Community and Support

The project is maintained by an active community with:
- Multiple QQ groups for player discussions
- GitHub for issue reporting and contributions
- A dedicated forum for discussions
- Regular updates and bug fixes

Sources: [README.md:182-190]()

---

