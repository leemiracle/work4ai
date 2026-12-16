# Page: Overview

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

# Page: Core Game Systems

# Core Game Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/0_GameStart.unity
- jyx2/Assets/3DScene/Model/BigMap/Materials/bigmap_zoom_out/water.mat
- jyx2/Assets/3DScene/Model/Common/Water/Materials/JYX2_water_1.mat
- jyx2/Assets/3DScene/Model/Common/Water/Materials/JYX2_water_2.mat
- jyx2/Assets/BuildSource/Lua/main.lua
- jyx2/Assets/Jyx2UI/Res/Decal/decal.battleblock.mat
- jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/RangeLogic.lua
- jyx2/Assets/LuaScripts/Jyx2Configs/Jyx2ConfigMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Utils.lua
- jyx2/Assets/LuaScripts/testLua.lua
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEditor/Sirenix.Serialization.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEditor/Sirenix.Utilities.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEmitAndNoEditor/Sirenix.Serialization.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEmitAndNoEditor/Sirenix.Utilities.dll.meta
- jyx2/Assets/Prefabs/Jyx2UI/GameSettingsPanel.prefab
- jyx2/Assets/Scripts/GameSave/GameRuntimeData.cs
- jyx2/Assets/Scripts/GameSave/RoleInstance.cs
- jyx2/Assets/Scripts/GameSave/SkillInstance.cs
- jyx2/Assets/Scripts/LuaCore/Coroutine_Runner.cs
- jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs
- jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs
- jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs
- jyx2/Assets/Scripts/MOD/ModV2/GameModNative.cs
- jyx2/Assets/XLua/Src/LuaFunction.cs
- jyx2/CreateTeamDebug.txt
- jyx2/ProjectSettings/ProjectSettings.asset
- jyx2/ProjectSettings/QualitySettings.asset
- jyx2/UserSettings/EditorUserSettings.asset

</details>



This document provides a technical overview of the core game systems in Jyx2 (金庸群侠传3D重制版). These foundational components power the game's functionality and provide the framework upon which the gameplay experience is built. For information about user interface systems, see [User Interface](#3), and for modding capabilities, see [Mod System](#4).

## System Architecture Overview

Jyx2 is built with a hybrid architecture combining C# (Unity) for engine functionality with Lua for game logic and scripting. This separation allows for powerful game mechanics while maintaining a flexible, moddable structure.

```mermaid
graph TD
    subgraph "Core Runtime"
        GameRuntimeData["GameRuntimeData"]
        Jyx2LuaBridge["Jyx2LuaBridge"]
        LuaExecutor["LuaExecutor"]
    end
    
    subgraph "Game State"
        CharacterSystem["Character System"]
        WorldState["World State"]
        GameFlags["Game Flags & Triggers"]
        ItemSystem["Item System"]
    end
    
    subgraph "Game Logic"
        LuaScripts["Lua Scripts"]
        EventHandling["Event Handling"]
        BattleLogic["Battle Logic"]
    end
    
    Jyx2LuaBridge <--> LuaExecutor
    LuaExecutor <--> LuaScripts
    Jyx2LuaBridge <--> GameRuntimeData
    
    GameRuntimeData --> CharacterSystem
    GameRuntimeData --> WorldState
    GameRuntimeData --> GameFlags
    GameRuntimeData --> ItemSystem
    
    LuaScripts --> EventHandling
    LuaScripts --> BattleLogic
    
    EventHandling --> Jyx2LuaBridge
    BattleLogic --> Jyx2LuaBridge
```

Sources:
- [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:1-683]()
- [Assets/Scripts/GameSave/GameRuntimeData.cs:1-141]()
- [Assets/Scripts/LuaCore/LuaExecutor.cs:1-65]()
- [Assets/BuildSource/Lua/main.lua:1-50]()

## Lua-C# Bridge

The Lua-C# Bridge serves as the central nervous system of Jyx2, allowing Lua scripts to communicate with the Unity C# codebase. This bridge enables game events, character interactions, and world mechanics to be scripted in Lua while leveraging Unity's rendering and physics capabilities.

```mermaid
graph LR
    subgraph "Lua Side"
        LuaScripts["Lua Scripts"]
        LuaFunctions["Lua Functions"]
    end
    
    subgraph "Bridge Layer"
        Jyx2LuaBridge["Jyx2LuaBridge"]
        LuaExecutor["LuaExecutor"]
        LuaManager["LuaManager"]
    end
    
    subgraph "C# Side"
        GameRuntimeData["GameRuntimeData"]
        UnityComponents["Unity Components"]
        GameSystems["Game Systems"]
    end
    
    LuaScripts --> LuaFunctions
    LuaFunctions --> Jyx2LuaBridge
    Jyx2LuaBridge <--> LuaExecutor
    LuaExecutor <--> LuaManager
    
    Jyx2LuaBridge --> GameRuntimeData
    Jyx2LuaBridge --> UnityComponents
    Jyx2LuaBridge --> GameSystems
```

The `Jyx2LuaBridge` class defines over 100 static methods that can be called from Lua scripts. These methods are categorized into different functional areas:

1. **UI and Interaction**
   - Dialog and message display
   - Player decision handling
   - Information presentation

2. **Scene Management**
   - Scene transitions
   - Camera control
   - Timeline animations

3. **Character Management**
   - Character attributes
   - Skill learning
   - Item usage

4. **Game State**
   - Flag manipulation
   - Event triggers
   - Battle initiation

### Key Components

- **LuaExecutor**: Handles the execution of Lua scripts, providing an asynchronous execution model with UniTask.
- **Jyx2LuaBridge**: Contains static methods that can be called from Lua, with appropriate C# implementations.
- **LuaToCsBridge**: Facilitates data exchange between Lua tables and C# objects.

### Example Function Flow

When a Lua script calls a function like `Talk()`, the call is processed through multiple layers:

1. Lua script calls `Talk(roleId, content, callback)`
2. The XLua system routes this to `Jyx2LuaBridge.Talk()`
3. `Jyx2LuaBridge.Talk()` shows the appropriate UI panel
4. When the player dismisses the dialog, the callback is invoked to continue script execution

Sources:
- [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:50-190]()
- [Assets/Scripts/LuaCore/LuaExecutor.cs:22-65]()
- [Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:1-100]()
- [Assets/BuildSource/Lua/main.lua:37-52]()

## Game State Management

The game state management system, centered around the `GameRuntimeData` class, maintains the complete state of the game world, including characters, items, map conditions, and story progress.

```mermaid
graph TD
    subgraph "GameRuntimeData"
        AllRoles["Character Dictionary"]
        TeamId["Current Team"]
        SubMapData["Sub Map Data"]
        WorldData["World Map Data"]
        Items["Items Inventory"]
        KeyValues["Game Flags"]
        EventCounter["Event Counters"]
    end
    
    subgraph "Save/Load System"
        GameSave["Game Save"]
        GameLoad["Game Load"]
        SaveSummary["Save Summary"]
    end
    
    subgraph "External Access"
        LuaBridge["Lua Bridge"]
        GameLogic["Game Logic"]
        UI["UI Systems"]
    end
    
    GameRuntimeData --> GameSave
    GameLoad --> GameRuntimeData
    GameSave --> SaveSummary
    
    LuaBridge <--> GameRuntimeData
    GameLogic <--> GameRuntimeData
    UI <--> GameRuntimeData
    
    AllRoles --> RoleInstance["RoleInstance"]
```

### Key Features

1. **Singleton Pattern**: `GameRuntimeData` employs a singleton pattern for global access (`Instance` property).

2. **Character Management**: Stores all character instances in the game, with both active team members and NPCs.

3. **Persistent State**: 
   - Game flags (key-value pairs) for quest and story tracking
   - Item inventory
   - Map states and events

4. **Serialization**: 
   - Complete save/load functionality
   - Save summaries for displaying in the load menu
   - MOD compatibility for save files

### Code Structure

The `GameRuntimeData` class contains several important methods and properties:

- **CreateNew()**: Creates a new game state with initial values
- **GameSave()**: Serializes and saves the game state
- **LoadArchive()**: Loads a saved game
- **GetRole() / GetRoleInTeam()**: Access character data
- **JoinRoleToTeam() / LeaveRoleFromTeam()**: Team management functions
- **AddItem() / GetItem()**: Inventory management

### Data Persistence

Game saves are stored in separate files based on the current mod:

```
<ModId>/archive_<index>.dat - Main save data
<ModId>/archive_summary_<index>.dat - Save metadata
```

Sources:
- [Assets/Scripts/GameSave/GameRuntimeData.cs:102-336]()
- [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:666-686]()

## Character System

The character system in Jyx2 is centered around the `RoleInstance` class, which represents both player characters and NPCs with their attributes, abilities, and inventories.

```mermaid
graph TD
    subgraph "RoleInstance"
        BasicAttributes["Basic Attributes"]
        CombatStats["Combat Stats"]
        SpecialAbilities["Special Abilities"]
        InventorySystem["Inventory"]
        SkillSystem["Skills System"]
    end
    
    subgraph "Basic Attributes"
        Name["Name"]
        Sex["Sex"]
        Level["Level"]
        Exp["Experience"]
        IQ["IQ (Aptitude)"]
        Pinde["Ethics"]
        Shengwang["Reputation"]
    end
    
    subgraph "Combat Stats"
        Hp["HP/MaxHP"]
        Mp["MP/MaxMP"]
        Attack["Attack"]
        Defence["Defence"]
        Qinggong["Qinggong"]
        Hurt["Hurt Status"]
        Poison["Poison Status"]
        MpType["Internal Energy Type"]
    end
    
    subgraph "Skill System"
        Wugongs["Martial Arts"]
        SkillInstance["Skill Instances"]
        SkillCastInstance["Combat Skills"]
    end
    
    subgraph "Equipment"
        Weapon["Weapon"]
        Armor["Armor"]
        Xiulianwupin["Training Item"]
    end
    
    RoleInstance --> BasicAttributes
    RoleInstance --> CombatStats
    RoleInstance --> SpecialAbilities
    RoleInstance --> InventorySystem
    RoleInstance --> SkillSystem
    RoleInstance --> Equipment
    
    SkillSystem --> Wugongs
    Wugongs --> SkillInstance
    SkillInstance --> SkillCastInstance
    
    InventorySystem --> Items["Items List"]
```

### Key Features

1. **Rich Attribute System**: Characters have over 25 primary attributes that define capabilities and personality.

2. **Combat Abilities**: Specialized attributes for different weapon types (Quanzhang, Yujian, Shuadao, etc.).

3. **Skill System**: 
   - Characters can learn multiple martial arts skills (Wugongs)
   - Skills have levels and experience points
   - Skills provide combat abilities

4. **Equipment Management**:
   - Weapon and armor slots
   - Equipment affects character attributes
   - Training items for skill development

5. **Dynamic State**:
   - Health and energy tracking
   - Poison and injury status
   - Leveling and experience

### Important Methods

- **LearnMagic()**: Allows a character to learn a new skill
- **LevelUp()**: Handles character level progression and attribute increases
- **AddAttr()**: Generic method to modify any character attribute
- **GetSkillsList()**: Retrieves combat skills including special abilities
- **Recover()**: Restores character status (HP, MP, etc.)

### Character Life Cycle

1. **Creation**: Characters are initialized with base data from configuration tables
2. **Development**: Characters gain experience, learn skills, and acquire equipment
3. **Combat**: Characters use skills and attributes in turn-based battles
4. **Team Management**: Characters can join or leave the player's party

Sources:
- [Assets/Scripts/GameSave/RoleInstance.cs:22-412]()
- [Assets/Scripts/GameSave/SkillInstance.cs:1-5]()
- [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:690-1090]()

## Battle System

The battle system in Jyx2 is a turn-based tactical combat system where characters position themselves on a grid and use skills based on their abilities.

```mermaid
graph TD
    subgraph "Battle Components"
        BattleManager["Battle Manager"]
        BattleModel["Battle Model"]
        AIManager["AI Manager"]
        DamageCaculator["Damage Calculator"]
        RangeLogic["Range Logic"]
    end
    
    subgraph "Battle Flow"
        BattleInit["Battle Initialization"]
        TurnSequence["Turn Sequence"]
        ActionExecution["Action Execution"]
        DamageCalculation["Damage Calculation"]
        BattleEnd["Battle Resolution"]
    end
    
    BattleManager --> BattleModel
    BattleManager --> BattleInit
    BattleManager --> TurnSequence
    
    TurnSequence --> ActionExecution
    ActionExecution --> DamageCalculation
    DamageCalculation --> TurnSequence
    TurnSequence --> BattleEnd
    
    AIManager --> ActionExecution
    DamageCaculator --> DamageCalculation
    RangeLogic --> ActionExecution
```

### Battle Initialization

Battles are initiated through the `TryBattle` function in the Lua-C# bridge, which takes a battle ID and sets up the encounter based on predefined configurations:

1. Load the battle configuration from Lua tables
2. Set up the battle map and positions
3. Determine participating characters (both player team and enemies)
4. Initialize the battle state

### Turn-Based Combat

The battle system operates in turns where:

1. Each character gets an action opportunity based on their initiative
2. Players can move on a grid and use skills with different ranges and effects
3. AI opponents use decision-making logic to determine optimal actions
4. Skills have various effects including damage, healing, status effects, etc.

### AI System

The AI system in `AIManager.lua` handles opponent decision-making through a scoring system:

1. Evaluates potential movements and actions
2. Scores each possible action based on effectiveness
3. Selects the highest-scoring action to execute
4. Can use items, skills, or positioning tactics

### Damage Calculation

The `DamageCaculator` module handles:

1. Calculating damage based on attacker and defender stats
2. Applying skill modifiers and weapon effects
3. Determining critical hits and other special effects
4. Applying status effects like poison

### Battle Resolution

When a battle concludes:

1. Experience is awarded to surviving characters
2. Items may be awarded as loot
3. Story triggers may be activated
4. Characters return to the world map or previous scene

Sources:
- [Assets/LuaScripts/Jyx2Battle/AIManager.lua:1-125]()
- [Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua:1-10]()
- [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:245-260]()

## Game Flags and Event System

The game uses a flag system to track story progress, quest states, and player decisions.

```mermaid
graph TD
    subgraph "Flag System"
        SetFlag["SetFlag/SetFlagInt"]
        GetFlag["GetFlag/GetFlagInt"]
        KeyValues["Key-Value Store"]
        EventCounter["Event Counters"]
    end
    
    subgraph "Event Handling"
        EventTriggers["Event Triggers"]
        LuaScripts["Lua Scripts"]
        ModifyEvent["ModifyEvent"]
    end
    
    subgraph "Game Progression"
        StoryProgression["Story Progression"]
        QuestStatus["Quest Status"]
        CharacterStates["Character States"]
        WorldChanges["World Changes"]
    end
    
    SetFlag --> KeyValues
    KeyValues --> GetFlag
    EventTriggers --> LuaScripts
    LuaScripts --> ModifyEvent
    ModifyEvent --> EventTriggers
    
    KeyValues --> StoryProgression
    KeyValues --> QuestStatus
    KeyValues --> CharacterStates
    KeyValues --> WorldChanges
    
    EventCounter --> StoryProgression
```

### Flag Manipulation

Game flags are stored in the `KeyValues` dictionary in `GameRuntimeData` and can be accessed through Lua:

1. **Setting Flags**:
   - `SetFlag(key, value)`: Sets a string value
   - `SetFlagInt(key, value)`: Sets an integer value

2. **Reading Flags**:
   - `GetFlag(key)`: Retrieves a string value
   - `GetFlagInt(key)`: Retrieves an integer value

### Event System

Events in the game are controlled through:

1. **Event Triggers**: Map-based interaction points that activate scripts
2. **Event Counters**: Track how many times an event has been triggered
3. **Event Modification**: Scripts can modify event behavior dynamically

### Scene and Object Manipulation

The flag system integrates with scene manipulation functions:

1. **Opening Scenes**: `OpenScene()` makes scenes accessible based on story progress
2. **Replacing Objects**: `jyx2_ReplaceSceneObject()` changes scene elements
3. **Moving Characters**: `jyx2_MovePlayer()` repositions characters

Sources:
- [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:666-686]()
- [Assets/Scripts/GameSave/GameRuntimeData.cs:125-138]()
- [Assets/BuildSource/Lua/main.lua:131-134]()
- [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:292-408]()

## Item System

The item system manages all collectible and usable objects in the game, including weapons, armor, consumables, and quest items.

```mermaid
graph TD
    subgraph "Item Management"
        ItemTable["Item Configuration"]
        GameItems["Game Global Items"]
        RoleItems["Character Inventories"]
    end
    
    subgraph "Item Types"
        Weapons["Weapons"]
        Armor["Armor"]
        Consumables["Consumables"]
        QuestItems["Quest Items"]
        Books["Skill Books"]
    end
    
    subgraph "Item Usage"
        AddItem["AddItem Functions"]
        UseItem["UseItem Function"]
        RoleUseItem["RoleUseItem"]
        EquipItem["Equipment Management"]
    end
    
    ItemTable --> Weapons
    ItemTable --> Armor
    ItemTable --> Consumables
    ItemTable --> QuestItems
    ItemTable --> Books
    
    AddItem --> GameItems
    AddItem --> RoleItems
    
    RoleItems --> UseItem
    RoleItems --> RoleUseItem
    RoleItems --> EquipItem
    
    Weapons --> EquipItem
    Armor --> EquipItem
```

### Item Storage

Items are stored in multiple locations:

1. **Global Inventory**: `Items` dictionary in `GameRuntimeData`
2. **Character Inventory**: `Items` list in `RoleInstance`
3. **Shop Inventory**: `ShopItems` in `GameRuntimeData`

### Item Management Functions

Several functions handle item operations:

1. **Adding Items**:
   - `AddItem()`: Adds to global inventory with notification
   - `AddItemWithoutHint()`: Adds silently
   - `NPCGetItem()`: Adds to a specific character's inventory

2. **Using Items**:
   - `UseItem()`: Uses an item from global inventory
   - `RoleUseItem()`: Character-specific item usage

3. **Equipment**:
   - `RoleUseItem()`: Equips items to characters
   - `RoleUnequipItem()`: Removes equipment

### Item Effects

Items can have various effects:

1. **Equipment**: Provides stat bonuses when equipped
2. **Consumables**: Restores health, energy, or removes status effects
3. **Skill Books**: Teaches new skills or improves existing ones
4. **Quest Items**: Used for story progression

Sources:
- [Assets/Scripts/GameSave/RoleInstance.cs:490-550]()
- [Assets/Scripts/GameSave/GameRuntimeData.cs:134-135]()
- [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:752-793]()

## World Interaction System

The world interaction system handles player movement, scene transitions, camera control, and environment interactions.

```mermaid
graph TD
    subgraph "Scene Management"
        SceneTransition["Scene Transitions"]
        SceneModification["Scene Modifications"]
        CameraControl["Camera Control"]
        Lighting["Lighting Effects"]
    end
    
    subgraph "Player Movement"
        PlayerControl["Player Controller"]
        PathFinding["Path Finding"]
        AutoWalk["Auto-walking"]
    end
    
    subgraph "Animation"
        Timeline["Timeline Animations"]
        CharacterAnimation["Character Animations"]
        SpecialEffects["Special Effects"]
    end
    
    subgraph "Interaction"
        NPCInteraction["NPC Interactions"]
        ObjectInteraction["Object Interactions"]
        EventTriggers["Event Triggers"]
    end
    
    SceneTransition --> CameraControl
    SceneTransition --> Lighting
    
    PlayerControl --> PathFinding
    PlayerControl --> AutoWalk
    
    NPCInteraction --> Timeline
    NPCInteraction --> CharacterAnimation
    
    ObjectInteraction --> EventTriggers
    EventTriggers --> Timeline
```

### Scene Management

The system provides functions for:

1. **Scene Transitions**:
   - `OpenScene()`: Makes scenes accessible
   - `DarkScence()/LightScence()`: Fade effects for transitions

2. **Camera Control**:
   - `jyx2_CameraFollow()`: Makes camera follow specific objects
   - `jyx2_CameraFollowPlayer()`: Returns camera to player

3. **Scene Modification**:
   - `jyx2_ReplaceSceneObject()`: Replaces scene objects
   - `jyx2_FixMapObject()`: Repositions objects
   - `ScreenVignette()`: Special screen effects

### Player Movement

Player movement includes:

1. **Manual Control**: Standard movement via input
2. **Auto-walking**: `jyx2_WalkFromTo()` for scripted movement
3. **Teleportation**: `jyx2_MovePlayer()` for instant position changes

### Timeline Animations

The game uses Unity Timeline for cinematic sequences:

1. **Playing Timelines**: `jyx2_PlayTimeline()` and `jyx2_PlayTimelineSimple()`
2. **Controlling Timelines**: `jyx2_StopTimeline()` and `jyx2_SetTimelineSpeed()`
3. **Waiting**: `jyx2_Wait()` for timed pauses

Sources:
- [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:292-408]()
- [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:496-603]()
- [Assets/BuildSource/Lua/main.lua:115-128]()

---

This overview covers the primary game systems that form the foundation of Jyx2. These interconnected systems work together to create the complete gameplay experience, with the Lua-C# bridge serving as the central nervous system connecting game logic to engine capabilities.

---

# Page: Lua-C# Bridge

# Lua-C# Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/0_GameStart.unity
- jyx2/Assets/3DScene/Model/BigMap/Materials/bigmap_zoom_out/water.mat
- jyx2/Assets/3DScene/Model/Common/Water/Materials/JYX2_water_1.mat
- jyx2/Assets/3DScene/Model/Common/Water/Materials/JYX2_water_2.mat
- jyx2/Assets/BuildSource/Lua/main.lua
- jyx2/Assets/Editor/BuildTools.meta
- jyx2/Assets/Editor/BuildTools/Jyx2BuildTool.cs
- jyx2/Assets/Editor/BuildTools/Jyx2BuildTool.cs.meta
- jyx2/Assets/Editor/Jyx2MenuItems.cs
- jyx2/Assets/Jyx2UI/Res/Decal/decal.battleblock.mat
- jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/RangeLogic.lua
- jyx2/Assets/LuaScripts/Jyx2Configs/Jyx2ConfigMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Utils.lua
- jyx2/Assets/LuaScripts/testLua.lua
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEditor/Sirenix.Serialization.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEditor/Sirenix.Utilities.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEmitAndNoEditor/Sirenix.Serialization.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEmitAndNoEditor/Sirenix.Utilities.dll.meta
- jyx2/Assets/Scripts/GameSave/GameRuntimeData.cs
- jyx2/Assets/Scripts/GameSave/RoleInstance.cs
- jyx2/Assets/Scripts/GameSave/SkillInstance.cs
- jyx2/Assets/Scripts/LuaCore/Coroutine_Runner.cs
- jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs
- jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs
- jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs
- jyx2/Assets/Scripts/LuaCore/LuaManager.cs
- jyx2/Assets/XLua/Src/LuaFunction.cs
- jyx2/CreateTeamDebug.txt
- jyx2/ProjectSettings/ProjectSettings.asset
- jyx2/ProjectSettings/QualitySettings.asset
- jyx2/UserSettings/EditorUserSettings.asset

</details>



The Lua-C# Bridge is the central nervous system of the Jyx2 architecture, connecting game logic written in Lua scripts with Unity engine functionality implemented in C#. This bidirectional bridge enables game designers and scripters to implement complex gameplay mechanics, events, and interactions using Lua, while leveraging the full power of Unity's C# environment.

For information about game state management that uses this bridge, see [Game State Management](#2.2).

## Architecture Overview

```mermaid
graph TD
    subgraph "Lua Environment"
        LuaScripts["Lua Scripts (*.lua)"]
        LuaEvents["Event System"]
        LuaGameLogic["Game Logic"]
    end

    subgraph "Bridge Components"
        LuaBridge["Jyx2LuaBridge 
        (C# to Lua Interface)"]
        LuaManager["LuaManager 
        (Environment Management)"]
        LuaExecutor["LuaExecutor 
        (Script Execution)"]
        LuaToCsBridge["LuaToCsBridge 
        (Lua to C# Interface)"]
    end

    subgraph "C# / Unity Environment"
        GameRuntime["GameRuntimeData"]
        BattleSystem["Battle System"]
        UISystem["UI System"]
        SceneSystem["Scene Management"]
        CharacterSystem["Character System"]
    end

    LuaScripts --> LuaEvents
    LuaScripts --> LuaGameLogic
    
    LuaEvents --> LuaBridge
    LuaGameLogic --> LuaBridge
    
    LuaManager --> LuaExecutor
    LuaExecutor --> LuaBridge
    LuaExecutor --> LuaToCsBridge
    
    LuaBridge --> GameRuntime
    LuaBridge --> BattleSystem
    LuaBridge --> UISystem
    LuaBridge --> SceneSystem
    LuaBridge --> CharacterSystem
    
    GameRuntime --> LuaToCsBridge
    BattleSystem --> LuaToCsBridge
    
    LuaToCsBridge --> LuaScripts
```

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:37-686](). [jyx2/Assets/Scripts/LuaCore/LuaManager.cs:34-116](). [jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs:22-53]().

## Bridge Components

### LuaManager

LuaManager initializes and manages the Lua environment, handling the loading of Lua scripts and setting up the necessary loaders for finding Lua files in the game's directory structure.

Key responsibilities:
- Creating and initializing the XLua environment
- Adding Lua script loaders for different paths
- Managing Lua function caching
- Providing utilities for loading and executing Lua code

```mermaid
flowchart TD
    A["Initialize LuaManager"] --> B["Create LuaEnv"]
    B --> C["Add Asset Loaders"]
    C --> D["Load Main Lua Files"]
    D --> E["Preload Mod-specific Lua"]
    
    subgraph "Asset Loaders"
        F["LuaScripts Path"]
        G["BuildSource/Lua Path"]
        H["Mod-specific Paths"]
    end
    
    C --> F
    C --> G
    C --> H
```

Sources: [jyx2/Assets/Scripts/LuaCore/LuaManager.cs:78-116](). [jyx2/Assets/Scripts/LuaCore/LuaManager.cs:119-142]().

### LuaExecutor

LuaExecutor handles the execution of Lua scripts, managing coroutines for asynchronous execution and providing utilities for calling Lua functions from C#.

Key features:
- Asynchronous execution of Lua scripts
- Management of execution state via UniTask
- Support for invoking Lua functions with different parameter counts
- Error handling for Lua execution

```mermaid
sequenceDiagram
    participant CSharp as "C# Code"
    participant Executor as "LuaExecutor"
    participant Manager as "LuaManager"
    participant XLua as "XLua Environment"
    participant Lua as "Lua Script"
    
    CSharp->>Executor: Execute(path)
    Executor->>Manager: LoadLua(path)
    Manager->>Executor: Return lua chunk
    Executor->>Executor: Prepare execution template
    Executor->>XLua: DoString(template)
    XLua->>Lua: Execute script
    Lua->>Lua: Process game logic
    Lua-->>CSharp: Callback via Bridge
    Lua->>Executor: LuaExecFinished
    Executor-->>CSharp: Return result
```

Sources: [jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs:22-104](). [jyx2/Assets/Scripts/LuaCore/Coroutine_Runner.cs:1-5]().

### Jyx2LuaBridge (C# to Lua)

This is the primary interface that exposes C# functionality to Lua scripts. It provides a wide range of functions organized by category:

#### Categories of Exposed Functions

| Category | Description | Example Functions |
|----------|-------------|------------------|
| Interaction & UI | Dialog, menus, and user interface | `Talk()`, `ShowMessage()`, `ShowSelectPanel()` |
| Scene Management | Scene transitions and camera control | `DarkScence()`, `LightScence()`, `jyx2_CameraFollow()` |
| Character System | Character attributes and inventory | `LearnMagic2()`, `AddItem()`, `RoleUseItem()` |
| Event System | Game event and flag management | `SetFlag()`, `GetFlag()`, `jyx2_CheckEventCount()` |
| Battle System | Combat mechanics | `TryBattle()`, `RestFight()` |
| Timeline | Cutscene and animation control | `jyx2_PlayTimeline()`, `jyx2_Wait()` |

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:50-191](). [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:283-437](). [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:691-1090]().

### LuaToCsBridge (Lua to C#)

This component handles the reverse direction, allowing Lua to access C# data structures and functions. It primarily provides:

- Table structures for game data (characters, items, skills, etc.)
- Configuration access from Lua to C#
- Event dispatching from Lua to C# systems

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:21-100](). [jyx2/Assets/BuildSource/Lua/main.lua:20-23]().

## Execution Flow

```mermaid
flowchart LR
    subgraph "Lua Script Execution"
        A["Game Event 
        Triggers"] --> B["Load Lua Script"]
        B --> C["Execute Lua Code"]
        C --> D["Call Bridge Functions"]
    end
    
    subgraph "Bridge Operation"
        D --> E["Jyx2LuaBridge 
        Function Called"]
        E --> F["Process in C#"]
        F --> G["Callback/Continuation"]
    end
    
    subgraph "Unity/C# Operation"
        F --> H["Update Game State"]
        H --> I["Unity Events/Systems"]
        I --> J["Visual/Audio Feedback"]
        J --> G
    end
    
    G --> C
```

Sources: [jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs:56-92](). [jyx2/Assets/BuildSource/Lua/main.lua:36-51]().

## Function Call Patterns

The bridge supports different function call patterns to accommodate various usage scenarios:

### Synchronous Calls

Simple C# function calls that execute immediately and return:

```lua
-- Lua code
AddItem(101, 1)  -- Add 1 item with ID 101
```

These functions are directly exposed from Jyx2LuaBridge and don't require callbacks.

### Asynchronous Calls with Callbacks

Functions that require asynchronous execution, using callbacks for continuation:

```lua
-- Lua code
Talk(5, "Hello traveler!")  -- Role ID 5 says "Hello traveler!"
ShowMessage("You found a treasure!", function()
    AddItem(101, 1)  -- Add 1 item with ID 101 after showing message
end)
```

These are implemented using UniTask in C# and exposed as callback-based functions in Lua.

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:59-79](). [jyx2/Assets/BuildSource/Lua/main.lua:36-51]().

## Bridge Communication Examples

### UI Dialog Example

```mermaid
sequenceDiagram
    participant LuaScript as "Event Script (Lua)"
    participant Bridge as "Jyx2LuaBridge"
    participant UI as "UI System (C#)"
    participant Player as "Player"
    
    LuaScript->>Bridge: Talk(roleId, content)
    Bridge->>UI: ShowUIAsync(ChatUIPanel)
    UI->>Player: Display dialog
    Player->>UI: Click to continue
    UI-->>Bridge: Callback invoked
    Bridge-->>LuaScript: Continue script execution
```

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:59-79](). [jyx2/Assets/BuildSource/Lua/main.lua:36-39]().

### Battle System Example

```mermaid
sequenceDiagram
    participant LuaScript as "Event Script (Lua)"
    participant Bridge as "Jyx2LuaBridge"
    participant Battle as "Battle System (C#)"
    participant Player as "Player"
    
    LuaScript->>Bridge: TryBattle(battleId)
    Bridge->>Bridge: Get battle config
    Bridge->>Battle: Start battle
    Battle->>Player: Play battle sequence
    Player->>Battle: Complete battle
    Battle-->>Bridge: Return battle result
    Bridge-->>LuaScript: Continue with result
```

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:249-260](). [jyx2/Assets/BuildSource/Lua/main.lua:38]().

## Data Exchange Between C# and Lua

### C# to Lua

The bridge exposes various game data to Lua scripts:

1. **Game State**: Current game state, character information, inventory, etc.
2. **Environment Information**: Current map, NPC positions, triggered events
3. **Player Input**: Responses to dialog choices, battle actions

### Lua to C#

Lua scripts can modify the game state through bridge functions:

1. **Game State Updates**: Modify character attributes, add/remove items
2. **Event Progression**: Set flags, trigger events, modify NPCs
3. **Scene Control**: Change scenes, play animations, move characters

Sources: [jyx2/Assets/Scripts/GameSave/GameRuntimeData.cs:46-138](). [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:691-1090]().

## Technical Implementation Details

### XLua Integration

The bridge uses the XLua framework to enable C#-Lua interoperability:

- LuaEnv for executing Lua code
- Function exposure via LuaCallCSharp attribute
- CSharpCallLua for calling Lua from C#

### UniTask Integration

Asynchronous operations are handled using UniTask for clean continuation-based asynchronous programming:

- Functions use `util.async_to_sync` in Lua and UniTask in C#
- This allows for non-blocking execution of operations like dialogs, scene transitions

Sources: [jyx2/Assets/Scripts/LuaCore/LuaManager.cs:83-86](). [jyx2/Assets/BuildSource/Lua/main.lua:37-55]().

## Common Usage Patterns

### Event Scripting (Lua)

```lua
-- Example event script in Lua
Talk(5, "Hello traveler!")
if AskJoin() then  -- Ask if player wants NPC to join
    Join(5)  -- Add character with ID 5 to the team
    AddItem(101, 1)  -- Give the player an item
    ShowMessage("You've gained a new companion!")
else
    ShowMessage("Perhaps another time...")
end
SetFlag("met_character_5", "1")  -- Set an event flag
```

### Bridge Function Implementation (C#)

```csharp
// Example of a bridge function in Jyx2LuaBridge.cs
public static void Talk(int roleId, string content, Action callback)
{
    StoryEngine.BlockPlayerControl = true;
    Jyx2_UIManager.Instance.ShowUIAsync(nameof(ChatUIPanel), ChatType.RoleId, 
        roleId, content, type, new Action(() =>
    {
        StoryEngine.BlockPlayerControl = false;
        callback?.Invoke();
    })).Forget();
}
```

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:59-79](). [jyx2/Assets/BuildSource/Lua/main.lua:36-39]().

## Best Practices

1. **Use Asynchronous Functions Properly**: Always use callbacks for functions that require player interaction or time-based operations.

2. **Error Handling**: Implement proper error handling in both Lua scripts and C# bridge functions.

3. **State Management**: Be careful about game state changes during asynchronous operations.

4. **Function Documentation**: Keep bridge function documentation updated as APIs evolve.

## Extending the Bridge

To add new functionality to the bridge:

1. Add new methods to `Jyx2LuaBridge.cs` with appropriate attributes.
2. Expose them in `main.lua` for easy access from Lua scripts.
3. Consider whether the function needs to be synchronous or asynchronous.
4. Update documentation to reflect new capabilities.

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:42-47](). [jyx2/Assets/BuildSource/Lua/main.lua:58-179]().

## Related Systems

The Lua-C# Bridge interacts with many other systems in the game architecture:

- **Game State Management**: Accessing and modifying game state data
- **UI System**: Displaying dialogs, menus, and other UI elements
- **Character System**: Managing character attributes, inventories, and teams
- **Battle System**: Initiating and handling results from battles
- **Scene System**: Managing scene transitions and camera control

Sources: [jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:46-138](). [jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:21-100]().

---

# Page: Game State Management

# Game State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/0_GameStart.unity
- jyx2/Assets/3DScene/Model/BigMap/Materials/bigmap_zoom_out/water.mat
- jyx2/Assets/3DScene/Model/Common/Water/Materials/JYX2_water_1.mat
- jyx2/Assets/3DScene/Model/Common/Water/Materials/JYX2_water_2.mat
- jyx2/Assets/BuildSource/Lua/main.lua
- [jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs](jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs)
- jyx2/Assets/Jyx2UI/Res/Decal/decal.battleblock.mat
- jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEditor/Sirenix.Serialization.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEditor/Sirenix.Utilities.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEmitAndNoEditor/Sirenix.Serialization.dll.meta
- jyx2/Assets/Plugins/Sirenix/Assemblies/NoEmitAndNoEditor/Sirenix.Utilities.dll.meta
- jyx2/Assets/Prefabs/Player.prefab
- jyx2/Assets/Scripts/GameSave/GameRuntimeData.cs
- jyx2/Assets/Scripts/GameSave/RoleInstance.cs
- jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs
- jyx2/Assets/Scripts/LuaCore/Jyx2LuaBridge.cs
- jyx2/ProjectSettings/ProjectSettings.asset
- jyx2/ProjectSettings/QualitySettings.asset
- jyx2/UserSettings/EditorUserSettings.asset

</details>



## Introduction

This document describes the game state management system in Jyx2 (金庸群侠传3D重制版), which is responsible for maintaining, saving, and loading all runtime game data. This system serves as the core data layer that tracks game state including character attributes, world positions, inventory, quest flags, and more.

The game state management is separate from the Lua-C# Bridge system that handles script execution (see [Lua-C# Bridge](#2.1)) and from the Character System that manages detailed character functionality (see [Character System](#2.3)).

## Core Architecture

The game state management system is built around a central singleton class called `GameRuntimeData`, which maintains all persistent game information through various collections of data. The system includes mechanisms for creating new game states, saving states to disk, and loading them back.

```mermaid
graph TD
    subgraph "Game State Core"
        GRD["GameRuntimeData (Singleton)"]
        GSS["GameSaveSummary"]
    end
    
    subgraph "Game State Components"
        Roles["Character Data (AllRoles)"]
        Team["Team Members (TeamId)"]
        Items["Items Inventory"]
        Flags["Game Flags (KeyValues)"]
        WMSD["WorldMapSaveData"]
        SMSD["SubMapSaveData"]
    end
    
    subgraph "Storage"
        ES3["Easy Save 3 System"]
        SaveFile["Save Files (.dat)"]
        SummaryFile["Summary Files (.dat)"]
    end
    
    subgraph "Access Interfaces"
        Bridge["Jyx2LuaBridge"]
        GameCode["Game Systems"]
    end
    
    GRD --> Roles
    GRD --> Team
    GRD --> Items
    GRD --> Flags
    GRD --> WMSD
    GRD --> SMSD
    
    GRD <--> ES3
    GSS <--> ES3
    ES3 <--> SaveFile
    ES3 <--> SummaryFile
    
    Bridge --> GRD
    GameCode --> GRD
```

Sources: [Assets/Scripts/GameSave/GameRuntimeData.cs:96-336](), [Assets/Scripts/GameSave/WorldMapSaveData.cs:9-35]()

## GameRuntimeData

The `GameRuntimeData` class is the central repository for all game state and implements the Singleton pattern to ensure a single point of access throughout the game.

### Key Properties

```mermaid
classDiagram
    class GameRuntimeData {
        +RuntimeVersion: int
        +AllRoles: Dictionary<int, RoleInstance>
        +TeamId: List<int>
        +SubMapData: SubMapSaveData
        +WorldData: WorldMapSaveData
        +KeyValues: Dictionary<string, string>
        +Items: Dictionary<string, (int, int)>
        +ItemUser: Dictionary<string, int>
        +ShopItems: Dictionary<string, int>
        +EventCounter: Dictionary<string, int>
        +MapPic: Dictionary<string, int>
        +ItemAdded: List<int>
        +CreateNew(): GameRuntimeData
        +GameSave(int): void
        +LoadArchive(int): GameRuntimeData
    }
```

Sources: [Assets/Scripts/GameSave/GameRuntimeData.cs:120-139]()

### State Creation

A new game state is created by calling `CreateNew()`, which:

1. Creates a new instance of `GameRuntimeData`
2. Initializes all characters from configuration
3. Adds player character to the team
4. Applies any debug configurations if in editor mode

```
GameRuntimeData.CreateNew() → Initialize core data → Add player to team → Return new runtime
```

Sources: [Assets/Scripts/GameSave/GameRuntimeData.cs:144-227]()

### Save and Load Operations

The game state is saved using the following process:

```mermaid
sequenceDiagram
    participant Game as Game Code
    participant GRD as GameRuntimeData
    participant GSS as GameSaveSummary
    participant ES3 as Easy Save 3
    participant File as Save Files

    Game->>GRD: GameSave(index)
    GRD->>GRD: GenerateSaveSummaryInfo()
    GRD->>GSS: Create summary
    GSS->>ES3: Save summary
    ES3->>File: Write summary file
    GRD->>ES3: Save RuntimeVersion
    GRD->>ES3: Save ModArchiveVersion
    GRD->>ES3: Save GameRuntimeData
    ES3->>File: Write save file
```

Loading follows a reverse process, with additional version checks to ensure compatibility.

Sources: [Assets/Scripts/GameSave/GameRuntimeData.cs:241-308](), [Assets/Scripts/GameSave/GameRuntimeData.cs:310-390]()

## World and Map Data

The game maintains two types of location data:

1. `WorldMapSaveData`: Stores data for the world map, including player position, boat information, and area access flags
2. `SubMapSaveData`: Stores data for specific locations or sub-maps, including current map ID and player position

These classes are relatively simple data containers but essential for maintaining player location and progress.

```mermaid
classDiagram
    class WorldMapSaveData {
        +Vector3 WorldPosition
        +Quaternion WorldRotation
        +Vector3 BoatWorldPos
        +Quaternion BoatRotate
        +int OnBoat
        +int areaMask
    }
    
    class SubMapSaveData {
        +int MapId
        +Vector3 CurrentPos
        +Quaternion CurrentOri
        +SubMapSaveData(int id)
        +SubMapSaveData()
    }
```

Sources: [Assets/Scripts/GameSave/WorldMapSaveData.cs:9-35]()

## Flag System

The flag system is a key-value store that tracks game progress, quest states, and other game-specific flags. It's implemented using the `KeyValues` dictionary in `GameRuntimeData`. The values are stored as strings but can represent different data types.

### Flag Access in Lua Scripts

Lua scripts interact with the flag system through the following methods exposed by the `Jyx2LuaBridge`:

```
SetFlag(string key, string value) - Sets a string flag
GetFlag(string key) - Gets a string flag
SetFlagInt(string key, int value) - Sets an integer flag
GetFlagInt(string key) - Gets an integer flag
```

Each flag is prefixed with a custom prefix to avoid collisions with system flags.

Sources: [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:667-686](), [Assets/BuildSource/Lua/main.lua:131-134]()

## Save File Management

Save files follow a specific naming convention and are organized by mod:

```
[modId]/archive_[index].dat - Game state data
[modId]/archive_summary_[index].dat - Save summary data
```

The `GameSaveSummary` class provides methods to:
1. Generate a human-readable summary of the save
2. Store metadata about the save, including mod information
3. Manage loading and saving of summary information

Sources: [Assets/Scripts/GameSave/GameRuntimeData.cs:24-96](), [Assets/Scripts/GameSave/GameRuntimeData.cs:243-250]()

## Team and Character Management

The `GameRuntimeData` manages the player's team through the `TeamId` list, which contains the IDs of characters currently in the party. The class provides methods to:

1. Add characters to the team
2. Remove characters from the team
3. Check if a character is in the team
4. Get various team statistics

Characters are represented by the `RoleInstance` class, which is covered in detail in the [Character System](#2.3) documentation.

Sources: [Assets/Scripts/GameSave/GameRuntimeData.cs:460-538]()

## Integration with Lua Scripting

Game state management integrates deeply with the Lua scripting system through the `Jyx2LuaBridge` class. This allows game events and scripts to modify the game state through a well-defined API.

The Lua bridge exposes numerous functions for:
- Modifying character attributes
- Managing inventory
- Setting and reading flags
- Changing world state
- Managing the player team

```mermaid
flowchart TD
    subgraph "Lua Script Layer"
        LuaScript["Lua Game Scripts"]
        LuaFunctions["State Management Functions:\n- SetFlag/GetFlag\n- AddItem\n- Join/Leave\n- etc."]
    end
    
    subgraph "Bridge Layer"
        JBridge["Jyx2LuaBridge"]
    end
    
    subgraph "Game State Layer"
        GRD["GameRuntimeData"]
        RI["RoleInstance"]
        WSD["WorldMapSaveData"]
        SMD["SubMapSaveData"]
    end
    
    LuaScript --> LuaFunctions
    LuaFunctions --> JBridge
    JBridge --> GRD
    GRD --> RI
    GRD --> WSD
    GRD --> SMD
```

Sources: [Assets/Scripts/LuaCore/Jyx2LuaBridge.cs:46-47](), [Assets/BuildSource/Lua/main.lua:22-186]()

## Serialization and Deserialization

The game uses Easy Save 3 (ES3) to handle serialization and deserialization of the game state. Custom serializers are implemented for complex types like `WorldMapSaveData`.

The serialization process ensures that:
1. Game state version is checked for compatibility
2. MOD version is verified
3. All required data is properly serialized
4. Summary information is generated and saved separately

Sources: [Assets/Scripts/GameSave/GameRuntimeData.cs:241-390](), [Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs:1-70]()

## Version Management

The game state system includes version management to ensure compatibility between different versions of the game:

1. `RuntimeVersion`: The version of the game state structure itself
2. `ModArchiveVersion`: The version of the current mod's save format

During loading, these versions are checked to ensure compatibility, and appropriate error messages are displayed if a mismatch is detected.

Sources: [Assets/Scripts/GameSave/GameRuntimeData.cs:121-123](), [Assets/Scripts/GameSave/GameRuntimeData.cs:310-332]()

## Performance Considerations

The game state system is designed with several performance considerations:

1. Selective serialization of only necessary data
2. Proper cleanup of unused references
3. Version checking to prevent loading incompatible data
4. Singleton pattern to prevent multiple instances of runtime data

Sources: [Assets/Scripts/GameSave/GameRuntimeData.cs:105-117](), [Assets/Scripts/GameSave/GameRuntimeData.cs:241-308]()

## Technical Summary

The Game State Management system in Jyx2 provides a robust foundation for tracking all persistent game data. Key technical points:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `GameRuntimeData` | Central repository for all game state | Singleton class with collections of game data |
| `RoleInstance` | Character data container | Serializable class with character attributes and methods |
| `WorldMapSaveData` | World map position and state | Simple data container with position and rotation data |
| `SubMapSaveData` | Sub-map data for specific locations | Data container with map ID and player position |
| Flag System | Track game progress and quest states | Key-value dictionary with string and int accessors |
| Save System | Persist game state to disk | Uses Easy Save 3 with custom serializers |
| Lua Integration | Allow scripts to modify game state | Methods exposed through `Jyx2LuaBridge` |

The system's design ensures that all game state can be properly saved, loaded, and accessed by both C# code and Lua scripts, providing a solid foundation for the game's progression and persistence mechanics.

---

# Page: Character System

# Character System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs](jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs)
- jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/RangeLogic.lua
- jyx2/Assets/LuaScripts/Jyx2Configs/Jyx2ConfigMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Utils.lua
- jyx2/Assets/LuaScripts/testLua.lua
- jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab
- jyx2/Assets/Prefabs/Player.prefab
- jyx2/Assets/Scripts/GameSave/SkillInstance.cs
- jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs
- jyx2/Assets/Scripts/LuaCore/Coroutine_Runner.cs
- jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs
- jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs
- jyx2/Assets/XLua/Src/LuaFunction.cs
- jyx2/CreateTeamDebug.txt

</details>



The Character System in Jyx2 (金庸群侠传3D重制版) manages all player and non-player characters in the game, including their attributes, skills, inventory, and battle capabilities. This system serves as the foundation for character progression, combat mechanics, and storytelling elements within the game.

## Overview

The Character System is represented primarily by the `RoleInstance` class, which encapsulates all data and functionality related to game characters. This system bridges game data defined in Lua configuration tables with C# runtime objects through the Lua-C# bridge.

```mermaid
flowchart TD
    subgraph "Character System Architecture"
        RoleInstance["RoleInstance (Character)"]
        Skills["SkillInstance"]
        Items["Items"]
        LuaConfig["Lua Configuration\n(Character Table)"]
        RuntimeBridge["Lua-C# Bridge"]
        
        RoleInstance --> Skills
        RoleInstance --> Items
        LuaConfig --> RuntimeBridge
        RuntimeBridge --> RoleInstance
    end
```

Sources: 
- Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs
- Assets/Scripts/GameSave/SkillInstance.cs

## Character Data Structure

The `RoleInstance` class represents characters with comprehensive attributes covering physical capabilities, martial arts proficiency, inventory, and equipped items. Character data is primarily sourced from Lua configuration tables.

### Core Attributes

Characters in Jyx2 have the following core attributes:

| Category | Attributes |
|----------|------------|
| Basic Info | Id, Name, Sexual (Gender), Pic (Portrait), Pinde (Morality), IQ (Talent) |
| Health & Energy | MaxHp, MaxMp, Hp, Mp, HpInc (Health Growth), Tili (Stamina), Hurt (Injury) |
| Combat Stats | Level, Exp, Attack, Defence, Qinggong (Lightness Skill) |
| Medicine & Poison | Heal, UsePoison, DePoison, AntiPoison, AttackPoison |
| Martial Arts | Quanzhang (Fist), Yujian (Sword), Shuadao (Knife), Qimen (Special Weapons), Anqi (Hidden Weapons) |
| Special Abilities | Zuoyouhubo (Ambidexterity), Wuxuechangshi (Martial Knowledge) |

```mermaid
classDiagram
    class RoleInstance {
        +int Id
        +string Name
        +int Sexual
        +int MaxHp
        +int MaxMp
        +int Level
        +int Exp
        +int MpType
        +int Attack
        +int Defence
        +int Qinggong
        +List~SkillInstance~ Skills
        +List~RoleItem~ Items
        +int Weapon
        +int Armor
        +GetJyx2RoleId()
        +GetWeaponProperty()
        +GetArmorProperty()
        +GetExtraAttack()
        +GetMoveAbility()
        +GetSkillsList()
        +IsRoleInTeam()
    }
```

Sources:
- Assets/LuaScripts/Jyx2Core/LuaToCsBridge.cs:160-227
- jyx2/CreateTeamDebug.txt

## Skills System

Characters can learn and use various martial arts skills (武功), which are represented by the `SkillInstance` class. Each skill has levels that determine its effectiveness.

### Skill Structure

```mermaid
classDiagram
    class SkillInstance {
        +int Key
        +int Level
        +LSkillConfig Data
        +List~LSkillLevel~ LevelInfo
        +string Name
        +GetLevel()
        +GetSkillLevelInfo()
        +GetSkill()
        +GetLevelInfo()
        +CoverType
        +CastSize
        +CoverSize
        +GetDisplay()
        +GetCoolDown()
    }
    
    class LSkillConfig {
        +int Id
        +string Name
        +int DamageType
        +int SkillCoverType
        +int MpCost
        +int Poison
        +List~LSkillLevel~ Levels
        +string DisplayFileName
    }
    
    class LSkillLevel {
        +int Attack
        +int SelectRange
        +int AttackRange
        +int AddMp
        +int KillMp
    }
    
    SkillInstance --> LSkillConfig : Uses
    LSkillConfig --> LSkillLevel : Contains
```

### Skill Types and Coverage

Skills in Jyx2 have different types of coverage areas and damage types:

1. **Coverage Types**:
   - Point (点攻击)
   - Line (线攻击)
   - Cross (十字攻击)
   - Rectangle (面攻击)
   - Rhombus (菱形攻击)

2. **Damage Types**:
   - Regular Attack (普通)
   - Inner Energy Drain (吸内)
   - Poison (用毒)
   - Detoxification (解毒)
   - Healing (医疗)
   - Hidden Weapons (暗器)

Sources:
- Assets/Scripts/GameSave/SkillInstance.cs
- Assets/LuaScripts/Jyx2Battle/BattleInit.lua
- Assets/LuaCore/Jyx2LuaToCsBridge.cs:294-313

## Item and Equipment System

Characters can carry and use various items, including weapons, armor, consumables, and quest items. Items interact with the character's attributes and skills.

### Item Categories

1. **Task Items** (道具): Quest-related items
2. **Equipment** (装备): Weapons and armor
3. **Books** (经书): Skill learning materials
4. **Consumables** (消耗品): Healing items, stat boosters
5. **Hidden Weapons** (暗器): Throwable weapons

### Item Properties

Items can have various effects on character attributes:

```mermaid
classDiagram
    class LItemConfig {
        +int Id
        +string Name
        +string Desc
        +int ItemType
        +int EquipmentType
        +int Skill
        +int AddHp
        +int AddMaxHp
        +int ChangePoisonLevel
        +int AddTili
        +int ChangeMPType
        +int AddMp
        +int AddMaxMp
        +int Attack
        +int Qinggong
        +int Defence
        +bool IsWeapon()
        +bool IsArmor()
        +bool IsBook()
        +bool IsBeingUsedBy()
        +Jyx2ItemType GetItemType()
    }
```

Sources:
- Assets/LuaCore/Jyx2LuaToCsBridge.cs:343-469
- Assets/LuaScripts/Jyx2Battle/AIManager.lua:292-323

## Battle Integration

The Character System integrates deeply with the Battle System, determining how characters perform in combat based on their attributes, skills, and equipment.

### Combat Calculations

```mermaid
flowchart TD
    subgraph "Battle Character Interaction"
        Character["Character (RoleInstance)"]
        Skills["Skills"]
        Items["Items & Equipment"]
        AI["AI Decision Making"]
        DamageCalc["Damage Calculator"]
        
        Character --> Skills
        Character --> Items
        Character --> AI
        AI --> DamageCalc
        Skills --> DamageCalc
        Items --> DamageCalc
        DamageCalc --> FinalResult["Battle Results\n(Damage, Healing, etc.)"]
    end
```

The battle system uses character attributes to calculate:

1. **Attack Power**: Based on character's Attack attribute, weapon, and skill level
2. **Defense**: Based on character's Defence attribute and armor
3. **Skill Effectiveness**: Varies by skill level and character's proficiency in the corresponding martial art
4. **Item Usage**: Characters can use consumables or hidden weapons in battle

Sources:
- Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua
- Assets/LuaScripts/Jyx2Battle/AIManager.lua

### AI Decision Making

For non-player characters, the AI system makes decisions based on character attributes, available skills, and items:

1. **Skill Selection**: Chooses the most effective skill based on current battle conditions
2. **Item Usage**: Decides when to use healing or buff items
3. **Movement**: Determines optimal positioning based on skills and health status
4. **Hidden Weapons**: Calculates when and where to use hidden weapons

Sources:
- Assets/LuaScripts/Jyx2Battle/AIManager.lua:74-291
- Assets/LuaScripts/Jyx2Battle/BattleMgr.lua

## Lua-C# Bridge for Character Data

The Character System relies on a bridge between Lua configuration data and C# runtime objects. This bridge facilitates:

1. Loading character definitions from Lua configuration tables
2. Creating runtime RoleInstance objects in C#
3. Synchronizing character state between Lua scripts and C# code

```mermaid
flowchart LR
    subgraph "Lua Side"
        LuaConfig["Character Config Tables"]
        LuaSkills["Skill Definitions"]
        LuaItems["Item Definitions"]
    end
    
    subgraph "C# Side"
        RoleInstance["RoleInstance"]
        SkillInstance["SkillInstance"]
        GameRuntimeData["Game Runtime Data"]
    end
    
    LuaConfig --> Bridge
    LuaSkills --> Bridge
    LuaItems --> Bridge
    
    Bridge["Jyx2LuaBridge\nLuaToCsBridge"] --> RoleInstance
    Bridge --> SkillInstance
    Bridge --> GameRuntimeData
    
    LuaExecutor["LuaExecutor"] --> Bridge
```

Sources:
- Assets/Scripts/LuaCore/LuaExecutor.cs
- Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs
- Assets/LuaScripts/Jyx2Configs/Jyx2ConfigMgr.lua

## Character Persistence

Character data is persisted through the game's save system:

1. **Player Character**: Position and state saved in WorldMapSaveData
2. **Team Members**: Saved as part of the game's runtime data
3. **Character Progression**: Skills, attributes, and inventory changes are tracked and saved

```mermaid
flowchart TD
    subgraph "Character Persistence"
        Player["Player Character"]
        TeamMembers["Team Members"]
        NPCs["Non-Player Characters"]
        
        Player --> WorldSave["WorldMapSaveData"]
        TeamMembers --> GameRuntime["GameRuntimeData"]
        NPCs --> GameRuntime
        
        WorldSave --> SaveSystem["Save System"]
        GameRuntime --> SaveSystem
    end
```

Sources:
- Assets/Scripts/GameSave/WorldMapSaveData.cs
- Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs

## Integration with Other Game Systems

The Character System integrates with various other systems in the game:

```mermaid
flowchart TD
    CharacterSystem["Character System\n(RoleInstance)"] --> BattleSystem["Battle System"]
    CharacterSystem --> DialogSystem["Dialog System"]
    CharacterSystem --> QuestSystem["Quest System"]
    CharacterSystem --> WorldMapSystem["World Map System"]
    CharacterSystem --> InventorySystem["Inventory System"]
    CharacterSystem --> TeamSystem["Team Management"]
```

1. **Battle System**: Characters participate in turn-based combat
2. **Dialog System**: Character attributes affect dialog options and outcomes
3. **Quest System**: Character progress is tracked through quests
4. **World Map System**: Player character's movement and position
5. **Inventory System**: Management of items carried by characters
6. **Team Management**: Formation of player's team with different characters

Sources:
- Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua
- Assets/LuaScripts/Jyx2Battle/AIManager.lua
- Assets/Prefabs/Player.prefab
- Assets/Mods/SAMPLE/Prefabs/Player.prefab

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/0_MODLoaderScene.unity
- jyx2/Assets/3DScene/Model/Common/Buildings/House/House_11.prefab
- jyx2/Assets/BuildSource/UI/Common/bag-kuang-on.png
- jyx2/Assets/BuildSource/UI/Common/bag-kuang-on.png.meta
- [jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset](jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset)
- jyx2/Assets/Prefabs/Jyx2ItemUI.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/CommonTipsUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/FullSuggestUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab
- jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/RoleItem.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ShopUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SkillUIItem.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SkillUIItem.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab
- jyx2/Assets/Prefabs/StorySelectionItem.prefab
- jyx2/Assets/Resources/RewiredInputManager.prefab
- jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs
- jyx2/Assets/Scripts/UI/LoadingPanel.cs
- jyx2/Assets/Scripts/UI/SelectRolePanel.cs
- jyx2/ProjectSettings/DynamicsManager.asset

</details>



The User Interface (UI) system in Jyx2 provides all the visual interfaces players interact with during gameplay. This document explains the architecture, components, and navigation flow of the UI system, focusing on core UI panels, input handling, and how UI elements connect to game systems. For information about the Battle UI specifically, see [Battle UI](#3.3), and for input handling details, see [Input System](#3.4).

## Overview of UI Architecture

The Jyx2 UI system is built on Unity's Canvas-based UI system, utilizing prefabs for modular UI components. The game employs a hierarchical UI structure with multiple specialized panels that handle different game features.

```mermaid
graph TD
    subgraph "UI System Architecture"
        UISystem["UI System"] --> UICanvas["Main Canvas"]
        UICanvas --> UIManager["UI Manager"]
        UIManager --> PanelManager["Panel Management"]
        UICanvas --> MainUI["Main UI Panel"]
        UICanvas --> BattleUI["Battle UI Panel"]
        UICanvas --> MenuUI["Game Main Menu"]
        UICanvas --> DialogUI["Chat UI Panel"]
        UICanvas --> InventoryUI["Bag UI Panel"]
        UICanvas --> CharacterUI["Xiake UI Panel"]
        UICanvas --> ShopUI["Shop UI Panel"]
        UICanvas --> SelectRoleUI["Select Role Panel"]

        PanelManager --> PanelStack["Panel Stack Management"]
        PanelManager --> PanelFactory["Panel Factory"]
    end

    InputSystem["Input System"] --> UIManager
    GameState["Game State"] --> UIManager
```

Sources: 
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab]()

## UI Panel Hierarchy

The UI system is organized as a collection of specialized panels, each handling specific functionality. Panels are layered to control which UI elements are visible and active at any given time.

```mermaid
graph TD
    subgraph "UI Panel Hierarchy"
        RootCanvas["Root Canvas"] --> GameMainMenuPanel["GameMainMenu Panel"]
        RootCanvas --> GameplaySystems["Gameplay UI Systems"]
        
        GameMainMenuPanel --> StartNewGame["Start New Game"]
        GameMainMenuPanel --> LoadGame["Load Game"]
        GameMainMenuPanel --> Settings["Game Settings"]
        GameMainMenuPanel --> QuitGame["Quit Game"]
        
        GameplaySystems --> MainUIPanel["Main UI Panel\n(HUD)"]
        GameplaySystems --> BagUIPanel["Bag UI Panel\n(Inventory)"]
        GameplaySystems --> XiakeUIPanel["Xiake UI Panel\n(Character Details)"]
        GameplaySystems --> ChatUIPanel["Chat UI Panel\n(Dialogue)"]
        GameplaySystems --> SelectRolePanel["Select Role Panel"]
        GameplaySystems --> BattleUIPanel["Battle UI Panels"]
        
        BattleUIPanel --> BattleMainUIPanel["Battle Main UI"]
        BattleUIPanel --> BattleActionUIPanel["Battle Action UI"]
    end
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab]()

## Key UI Components

### Main Menu System

The `GameMainMenu` prefab implements the main menu interface that players see when starting the game. It provides options for starting a new game, loading a saved game, adjusting settings, and quitting the game.

The menu's navigation is configured to support both keyboard and controller input through Unity's UI navigation system. Each button has defined navigation paths for up, down, left, and right actions.

```mermaid
classDiagram
    class GameMainMenu {
        -StartNewRolePanel m_startNewRolePanel
        -InputNamePanel m_inputNamePanel
        +OpenSettingsPanel()
        +OnNewGameClicked()
        +OnLoadGameClicked()
        +OnQuitGameClicked()
    }
    
    class UIButton {
        -Navigation m_Navigation
        -Colors m_Colors
        -OnClickEvent m_OnClick
    }
    
    GameMainMenu "1" -- "many" UIButton: Contains
```

The main menu includes custom navigation logic that ensures users can navigate between buttons using keyboard arrow keys or controller directional inputs.

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()

### Main UI Panel

The `MainUIPanel` provides the main HUD (Heads-Up Display) during normal gameplay. It displays critical information like the player's name, health, and other status indicators. It also contains system buttons for accessing menus like inventory, character details, and game settings.

```mermaid
graph TD
    subgraph "MainUIPanel Structure"
        MainUI["MainUIPanel"] --> PlayerInfo["Player Info Display"]
        MainUI --> SystemButtons["System Buttons"]
        MainUI --> StatusEffects["Status Effect Display"]
        
        PlayerInfo --> PlayerName["Player Name"]
        PlayerInfo --> PlayerStats["Player Stats"]
        
        SystemButtons --> BagButton["Bag/Inventory Button"]
        SystemButtons --> CharacterButton["Character Button"]
        SystemButtons --> MenuButton["Menu Button"]
    end
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab]()

### Character Selection Panel

The `SelectRolePanel` handles the character selection interface, allowing players to browse and select characters. It uses a grid-based layout to display character options with their portraits and basic information.

The panel uses the `RoleItem` prefab as a template for each character entry in the selection grid. Each `RoleItem` contains a portrait, name, and selection indicators.

```mermaid
classDiagram
    class SelectRolePanel {
        -string m_RoleItemPrefabPath
        +LoadRoles()
        +OnRoleSelected()
    }
    
    class RoleItem {
        -Image m_portrait
        -Text m_nameText
        -GameObject m_selectedIndicator
        +SetRoleData()
        +Select()
        +Deselect()
    }
    
    SelectRolePanel "1" --> "many" RoleItem: Creates and manages
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/RoleItem.prefab]()
- [jyx2/Assets/Scripts/UI/SelectRolePanel.cs]()

### Inventory UI

The `BagUIPanel` manages the player's inventory, displaying items with filtering options. It uses a scrollable grid layout to show item entries, with tabs for filtering by item type.

The panel allows players to view, use, equip, and manage their collected items. Item entries display item icons, names, and quantities.

```mermaid
graph TD
    subgraph "BagUIPanel Structure"
        BagUI["BagUIPanel"] --> FilterTabs["Filter Tabs"]
        BagUI --> ItemGrid["Item Grid"]
        BagUI --> ItemDetail["Item Detail View"]
        
        FilterTabs --> AllItems["All Items"]
        FilterTabs --> Weapons["Weapons"]
        FilterTabs --> Armor["Armor"]
        FilterTabs --> Consumables["Consumables"]
        FilterTabs --> KeyItems["Key Items"]
        
        ItemGrid --> ScrollView["Scrollable Item View"]
        ItemGrid --> ItemEntries["Item Entry Prefabs"]
    end
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab]()

### Chat/Dialogue UI

The `ChatUIPanel` handles in-game dialogues between characters. It displays character portraits, names, and dialogue text, with support for dialogue options when the player needs to make choices.

The panel includes features for showing character expressions, handling branching dialogue, and advancing conversations.

```mermaid
classDiagram
    class ChatUIPanel {
        -Transform m_nameTransform
        -Transform m_portraitTransform
        -Transform m_dialogueTextTransform
        -Transform m_selectionPanel
        +ShowDialogue()
        +ShowOptions()
        +OnOptionSelected()
    }
    
    class StorySelectionItem {
        -Text m_optionText
        +SetOptionData()
        +OnSelected()
    }
    
    ChatUIPanel "1" --> "many" StorySelectionItem: Creates for dialogue choices
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab]()
- [jyx2/Assets/Prefabs/StorySelectionItem.prefab]()

## Input Handling System

The UI system integrates with Rewired for input handling, supporting both keyboard/mouse and controller inputs. Input mapping is defined through the `RewiredInputManager` prefab, which maps physical inputs to logical actions like `UIHorizontal`, `UIVertical`, `UIConfirm`, and `UICancel`.

The input system supports multiple input devices and allows seamless switching between them. UI elements use Unity's built-in navigation system with custom extensions for controller support.

```mermaid
graph TD
    subgraph "Input System Flow"
        Physical["Physical Input Devices"] --> RewiredInput["Rewired Input Manager"]
        RewiredInput --> InputActions["Logical Input Actions"]
        InputActions --> UINavigation["UI Navigation System"]
        
        InputActions --> UIHorizontal["UIHorizontal Action"]
        InputActions --> UIVertical["UIVertical Action"]
        InputActions --> UIConfirm["UIConfirm Action"]
        InputActions --> UICancel["UICancel Action"]
        
        UINavigation --> SelectionHandling["Selection Handling"]
        UINavigation --> FocusManagement["Focus Management"]
        UINavigation --> ButtonActivation["Button Activation"]
    end
```

Input categories are organized into:
- **Default**: Controls for general gameplay
- **UI**: Controls for UI navigation and interaction

The UI navigation system is configured to handle gamepad input smoothly, with explicit mapping of which UI element should be selected when pressing directional buttons.

Sources:
- [jyx2/Assets/Resources/RewiredInputManager.prefab]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset]()

## Panel Management and State Handling

UI panels in Jyx2 follow a stack-based approach to management, where panels can be pushed onto and popped from a stack to handle UI state transitions.

### Panel States and Transitions

Each UI panel can exist in one of several states:
1. **Inactive**: Not visible or interactive
2. **Active**: Visible and interactive, accepting input
3. **Background**: Visible but not interactive, with another panel on top

Panel transitions are managed through a centralized mechanism that ensures proper focus management and input handling during transitions.

```mermaid
stateDiagram-v2
    [*] --> Inactive
    Inactive --> Active: Show/Open Panel
    Active --> Inactive: Hide/Close Panel
    Active --> Background: New Panel Opened
    Background --> Active: Top Panel Closed
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab]()

### Multi-Device Input Support

The UI system provides visual indicators for control schemes based on the active input device. When using a controller, UI elements display appropriate button prompts for the connected device type (Xbox, PlayStation, etc.).

```mermaid
graph TD
    subgraph "Input Device Detection"
        InputDetection["Input Device Detection"] --> DeviceType{"Device Type"}
        DeviceType -->|Keyboard/Mouse| KeyboardPrompts["Keyboard Prompts"]
        DeviceType -->|Xbox Controller| XboxPrompts["Xbox Button Prompts"]
        DeviceType -->|PlayStation Controller| PSPrompts["PlayStation Button Prompts"]
        
        KeyboardPrompts --> UIDisplay["UI Visual Display"]
        XboxPrompts --> UIDisplay
        PSPrompts --> UIDisplay
    end
```

Sources:
- [jyx2/Assets/Resources/RewiredInputManager.prefab]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset]()

## UI Theming and Visual Style

The UI system in Jyx2 uses a consistent visual style across different panels, with themed elements like frames, buttons, and text. The styling leverages Unity's UI components with custom sprites and fonts.

### Font System

Text rendering utilizes custom font assets, with the primary font being "LXGW WenKai" for displaying Chinese characters with appropriate styling. The font is configured for optimal rendering with TextMesh Pro for high-quality text display.

Sources:
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset]()

### Visual Components

Common UI visual elements include:
- **Framed panels**: Used for windows and dialogue boxes
- **Stylized buttons**: With normal, highlighted, and pressed states
- **Character portraits**: For dialogue and character screens
- **Inventory icons**: For representing items
- **Navigation indicators**: Showing selection and focus

## UI Extensibility for Modding

The UI system is designed to support modding, allowing custom UI elements to be added through the mod system. This is achieved through a structured approach to UI asset loading and reference handling.

```mermaid
graph TD
    subgraph "UI Modding Architecture"
        ModSystem["Mod System"] --> UIAssetLoader["UI Asset Loader"]
        UIAssetLoader --> PrefabRegistry["UI Prefab Registry"]
        PrefabRegistry --> UIPanelFactory["UI Panel Factory"]
        UIPanelFactory --> RuntimeUICreation["Runtime UI Creation"]
    end
```

Sources:
- [jyx2/Assets/0_MODLoaderScene.unity]()
- [jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset]()

## UI Prefab Paths and Reference Structure

The UI system relies on a well-defined prefab path structure to load and instantiate UI elements at runtime. Key prefab paths include:

| UI Component | Prefab Path |
|--------------|-------------|
| Game Main Menu | Assets/Prefabs/Jyx2UI/GameMainMenu.prefab |
| Character Selection | Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab |
| Inventory | Assets/Prefabs/Jyx2UI/BagUIPanel.prefab |
| Character Panel | Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab |
| Dialogue UI | Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab |
| Battle UI | Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab |
| Battle Actions | Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab |
| Role Item | Assets/Prefabs/Jyx2UI/RoleItem.prefab |
| Story Selection Item | Assets/Prefabs/StorySelectionItem.prefab |

These prefab paths are referenced in code to instantiate UI components dynamically as needed. The system also supports loading UI assets from mods, allowing for UI customization.

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab:347-347]()
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab:707-707]()
- [jyx2/Assets/Scripts/UI/SelectRolePanel.cs:58-58]()

---

# Page: Main Menu System

# Main Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/0_MODLoaderScene.unity
- jyx2/Assets/3DScene/Model/Common/Buildings/House/House_11.prefab
- [jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset](jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset)
- jyx2/Assets/Prefabs/Jyx2ItemUI.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab
- jyx2/Assets/Prefabs/Jyx2UI/GameSettingsPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab.meta
- jyx2/Assets/Prefabs/StorySelectionItem.prefab
- jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs
- jyx2/Assets/Scripts/MOD/ModV2/GameModNative.cs
- jyx2/Assets/Scripts/UI/LoadingPanel.cs
- jyx2/Assets/Scripts/UI/SelectRolePanel.cs
- jyx2/ProjectSettings/DynamicsManager.asset

</details>



## Purpose and Scope

The Main Menu System serves as the entry point for players interacting with the Jyx2 game. It provides access to core functions including starting new games, loading saved games, adjusting settings, and exiting the application. This document describes the menu's structure, navigation flow, UI components, and integration with other game systems.

This page focuses specifically on the main menu itself; for information about the Character Selection panel, see [Character Selection Panel](#3.2), and for information about game settings, see [Game Settings](#2.2).

## Architecture Overview

The Main Menu is implemented as a Unity prefab with a collection of UI elements and associated scripts. It serves as the initial screen after the MOD loader completes initialization.

```mermaid
graph TD
    subgraph "Main Menu System"
        GMM["GameMainMenu"]
        MainButtons["Main Button Panel"]
        GSP["GameSettingsPanel"]
        SNRP["StartNewRolePanel"]
        INP["InputNamePanel"]
        BG["Background Elements"]
    end

    GMM --> MainButtons
    GMM --> GSP
    GMM --> SNRP
    GMM --> INP
    GMM --> BG

    subgraph "External Systems"
        MS["Mod System"]
        SS["Save System"]
        LS["Loading System"]
    end

    GMM --- MS
    GMM --- SS
    GMM --- LS
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()
- [jyx2/Assets/Scripts/MOD/ModV2/GameModNative.cs]()
- [jyx2/Assets/Scripts/UI/LoadingPanel.cs]()

## UI Components

The Main Menu consists of several key UI components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Title Banner | Displays the game title | TitleImage GameObject with image component |
| Main Button Panel | Contains the primary navigation buttons | Container with Button components |
| New Game Button | Starts a new game | Button with OnClick event |
| Continue Button | Loads existing saved games | Button with OnClick event |
| Settings Button | Opens the settings panel | Button with OnClick event |
| Quit Button | Exits the application | Button with OnClick event |
| Background | Themed visual background | Image components |

Each button is configured with navigation properties to support keyboard/controller input, with custom transitions and colors for different states (normal, highlighted, pressed, selected).

```mermaid
classDiagram
    class GameMainMenu {
        -Button NewGameButton
        -Button ContinueButton
        -Button SettingsButton
        -Button QuitButton
        +OpenSettingsPanel()
        +OnQuitGameClicked()
    }

    class StartNewRolePanel {
        -Text titleText
        -RectTransform propertyRoot
        -RectTransform proItem
    }

    class InputNamePanel {
        -GameObject FirstSelect
    }

    GameMainMenu --> StartNewRolePanel: manages
    GameMainMenu --> InputNamePanel: manages
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab:90-131]()
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab:623-672]()
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab:700-756]()

## UI Navigation Flow

The main menu implements a structured navigation system allowing players to move between UI elements using either mouse, keyboard, or gamepad controls.

```mermaid
graph TD
    subgraph "Navigation Flow"
        ContinueBtn["Continue Game Button"]
        NewGameBtn["New Game Button"]
        SettingsBtn["Game Settings Button"]
        QuitBtn["Quit Game Button"]
    end

    ContinueBtn -->|"Down"| NewGameBtn
    NewGameBtn -->|"Down"| SettingsBtn
    NewGameBtn -->|"Up"| ContinueBtn
    SettingsBtn -->|"Down"| QuitBtn
    SettingsBtn -->|"Up"| NewGameBtn
    QuitBtn -->|"Up"| SettingsBtn

    QuitBtn -->|"OnClick"| QuitGame["Quit Application"]
    SettingsBtn -->|"OnClick"| OpenSettings["Open Settings Panel"]
    NewGameBtn -->|"OnClick"| StartNewGame["Show New Game Panel"]
    ContinueBtn -->|"OnClick"| LoadSavedGame["Load Saved Game"]
```

The navigation is defined through Unity's UI navigation system, with explicit connections between buttons:

- The `m_Navigation` property on each button defines which button is selected when pressing up, down, left, or right
- The `m_OnClick` events define the actions performed when a button is activated

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab:93-108]()
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab:713-728]()

## Panel Management

The Main Menu manages several child panels that are shown or hidden based on user interactions:

1. **Game Settings Panel**: Displays options for adjusting game settings
2. **Start New Role Panel**: Interface for creating a new character
3. **Input Name Panel**: Allows entering a name for a new character

These panels are initially hidden (inactive) and are activated when the corresponding functions are triggered.

```mermaid
stateDiagram-v2
    [*] --> MainMenu
    MainMenu --> SettingsPanel: Settings Button
    MainMenu --> NewGamePanel: New Game Button
    MainMenu --> LoadGamePanel: Continue Button
    MainMenu --> [*]: Quit Button
    
    SettingsPanel --> MainMenu: Back
    NewGamePanel --> InputNamePanel: Create Character
    InputNamePanel --> GameStart: Confirm
    LoadGamePanel --> GameStart: Select Save
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab:866-931]()
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab:1084-1152]()
- [jyx2/Assets/Prefabs/Jyx2UI/GameSettingsPanel.prefab]()

## Integration with Game Systems

The Main Menu integrates with several core game systems:

### Mod System Integration

The main menu is loaded after the mod system initializes. The MOD loader scene (0_MODLoaderScene.unity) starts the game and loads available mods before transitioning to the main menu.

```mermaid
sequenceDiagram
    participant MODLoaderScene
    participant GameModNative
    participant MainMenu
    
    MODLoaderScene->>GameModNative: Initialize()
    GameModNative->>GameModNative: LoadMods()
    GameModNative->>MainMenu: Load Main Menu Scene
    MainMenu->>MainMenu: Initialize UI
```

Sources:
- [jyx2/Assets/0_MODLoaderScene.unity]()
- [jyx2/Assets/Scripts/MOD/ModV2/GameModNative.cs:22-44]()

### Save System Integration

The Continue Game option interacts with the save system to retrieve and load saved game data. The game uses Easy Save 3 for managing save data.

Sources:
- [jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset:15-31]()

### Loading System

The Main Menu utilizes the LoadingPanel system to handle transitions between scenes:

```mermaid
sequenceDiagram
    participant MainMenu
    participant LoadingPanel
    participant SceneManager
    
    MainMenu->>LoadingPanel: Create(scenePath)
    LoadingPanel->>SceneManager: LoadSceneAsync()
    SceneManager-->>LoadingPanel: loading progress
    LoadingPanel->>LoadingPanel: Update loading text
    SceneManager-->>LoadingPanel: loading complete
    LoadingPanel-->>MainMenu: Transition complete
```

When transitioning from the main menu to a game scene (either new game or loaded game), the LoadingPanel handles displaying a loading screen and managing the scene transition.

Sources:
- [jyx2/Assets/Scripts/UI/LoadingPanel.cs:43-82]()

## User Interface Design

The Main Menu UI is designed with a traditional RPG aesthetic, featuring:

1. A prominent title image
2. Vertically stacked menu buttons
3. Themed decorative elements in the background
4. Consistent styling for buttons and panels

The UI supports both mouse and keyboard/controller input, with visual feedback for button states (normal, highlighted, pressed, selected).

Button elements are styled with custom colors:
- Normal: Default state 
- Highlighted/Selected: Orange-red color (RGB: 0.93, 0.15, 0.09)
- Pressed: Same as highlighted
- Disabled: Grayed out

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab:102-107]()
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab:722-727]()

## Technical Implementation

The Main Menu is primarily implemented through the following components:

1. **GameMainMenu Prefab**: The Unity prefab containing all UI elements and layout
2. **GameMainMenu Component**: The script that handles menu logic and interactions
3. **UI Navigation**: Configuration for keyboard/controller navigation
4. **Panel Management**: Logic for showing/hiding different panels

The implementation follows Unity's UI system conventions, using Canvas, RectTransform, and UI components like Button, Text, and Image.

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/GameSettingsPanel.prefab]()

---

# Page: Character Selection Panel

# Character Selection Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/0_MODLoaderScene.unity
- jyx2/Assets/3DScene/Model/Common/Buildings/House/House_11.prefab
- jyx2/Assets/BuildSource/UI/Common/bag-kuang-on.png
- jyx2/Assets/BuildSource/UI/Common/bag-kuang-on.png.meta
- [jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset](jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset)
- jyx2/Assets/Prefabs/Jyx2ItemUI.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/CommonTipsUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/FullSuggestUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab
- jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/RoleItem.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ShopUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SkillUIItem.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SkillUIItem.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab
- jyx2/Assets/Prefabs/StorySelectionItem.prefab
- jyx2/Assets/Resources/RewiredInputManager.prefab
- jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs
- jyx2/Assets/Scripts/UI/LoadingPanel.cs
- jyx2/Assets/Scripts/UI/SelectRolePanel.cs
- jyx2/ProjectSettings/DynamicsManager.asset

</details>



The Character Selection Panel provides the user interface for selecting character(s) within the Jyx2 (金庸群侠传3D重制版) game. This panel allows players to browse, view, and select characters from their party for various in-game activities such as party formation, skill assignments, or combat preparation. For information about character attributes and statistics, see [Character System](#2.3).

## Overview

The Character Selection Panel serves as an interactive interface that displays available characters with their basic information, allowing players to select characters for specific game actions. The panel dynamically populates with character entries based on the current game state and selection context.

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab]()
- [jyx2/Assets/Scripts/UI/SelectRolePanel.cs]()

## Panel Architecture

```mermaid
classDiagram
    class "SelectRolePanel" {
        +RoleItemPrefabPath: string
        -LoadRoleItems()
        -OnRoleSelected()
        -RefreshPanel()
    }
    class "RoleItem" {
        -RoleID: int
        -RoleImage: Image
        -RoleName: Text
        -SetRole()
        -OnClick()
    }
    "SelectRolePanel" --> "RoleItem" : instantiates

    class "UISystem" {
        +OpenPanel()
        +ClosePanel()
    }
    class "CharacterSystem" {
        +GetRoleInstance()
        +GetAllRoleInstances()
    }
    
    "UISystem" --> "SelectRolePanel" : manages
    "SelectRolePanel" --> "CharacterSystem" : queries data from
```

The Character Selection Panel follows a modular design pattern where the main panel creates and manages multiple role item instances that represent individual characters.

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab]()
- [jyx2/Assets/Scripts/UI/SelectRolePanel.cs]()
- [jyx2/Assets/Prefabs/Jyx2UI/RoleItem.prefab]()

## UI Components

The SelectRolePanel consists of the following key components:

### Panel Layout

```mermaid
graph TD
    subgraph "SelectRolePanel"
        Background["Background"]
        Title["Panel Title"]
        ContentArea["Content Area"]
        RoleGrid["Role Grid Layout"]
        ControlButtons["Control Buttons"]
        NavigationHints["Navigation Hints"]
    end
    
    ContentArea --> RoleGrid
    RoleGrid --> "RoleItem1"["Role Item"]
    RoleGrid --> "RoleItem2"["Role Item"]
    RoleGrid --> "RoleItem3"["Role Item"]
    RoleGrid --> "RoleItemN[...]"["..."]
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab]()

### Role Item Components

Each RoleItem in the grid displays essential character information and provides selection functionality:

| Component | Description |
|-----------|-------------|
| Character Portrait | Visual representation of the character |
| Character Name | Text display of the character's name |
| Selection Indicator | Visual feedback showing if the item is selected |
| Interactive Button | Clickable area that triggers selection |

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/RoleItem.prefab]()

## Functionality and Behavior

The SelectRolePanel implements several key functionalities:

1. **Character Loading**: Dynamically loads and displays characters from the game state
2. **Selection Handling**: Processes user selection and highlights the selected character
3. **Filtering**: Can filter characters based on specific criteria (if applicable)
4. **Navigation**: Supports both mouse/keyboard and controller navigation
5. **Result Delivery**: Returns selection results to the calling system

```mermaid
sequenceDiagram
    participant GameSystem as "Game System"
    participant Panel as "SelectRolePanel"
    participant RoleItem as "RoleItem"
    participant CharSystem as "Character System"
    participant Input as "Input System"
    
    GameSystem->>Panel: Open panel with context
    Panel->>CharSystem: Request character data
    CharSystem-->>Panel: Return character list
    Panel->>RoleItem: Instantiate for each character
    RoleItem->>RoleItem: Configure appearance
    
    loop User Interaction
        Input->>Panel: Navigation input
        Panel->>RoleItem: Update selection highlight
        Input->>RoleItem: Selection input
        RoleItem->>Panel: Report selection
    end
    
    Panel->>GameSystem: Return selected character(s)
    Panel->>Panel: Close panel
```

Sources:
- [jyx2/Assets/Scripts/UI/SelectRolePanel.cs]()
- [jyx2/Assets/Resources/RewiredInputManager.prefab]()

## Input Handling

The panel supports multiple input methods:

### Keyboard and Mouse Input
- Arrow keys for navigation between characters
- Enter/Space for selection
- Escape for cancellation
- Mouse click for direct selection

### Controller Input
- D-pad/analog stick for navigation
- A/Cross button for selection
- B/Circle button for cancellation

The input system is integrated with the Rewired input management system for consistent controls across the game.

Sources:
- [jyx2/Assets/Resources/RewiredInputManager.prefab]()

## Integration with Other Systems

### Character System Integration

The SelectRolePanel retrieves character data from the Character System, which maintains the state of all characters including their attributes, skills, and inventory. The panel uses this data to display character information but does not modify character data directly.

### UI System Integration

As part of the UI System, the SelectRolePanel follows the general UI patterns used throughout the game:

1. It's opened by the UI System when character selection is required
2. It returns results to the calling component through events or callbacks
3. It follows the same visual styling and input conventions as other UI panels

### Game Flow Integration

The panel is used in multiple contexts throughout the game:

1. **Party Formation**: Selecting characters to join the player's active party
2. **Skill Assignment**: Choosing a character to learn or modify skills
3. **Item Usage**: Selecting a character to use or equip an item on
4. **Combat Preparation**: Selecting characters to participate in battle

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab]()

## Technical Implementation

The SelectRolePanel is implemented as a Unity prefab with attached C# scripts:

### Key Script: SelectRolePanel.cs

This script manages the overall panel functionality:

- Loading character data from the game state
- Instantiating RoleItem prefabs for each character
- Handling user input and selection
- Returning selection results to the calling system

It implements proper Unity lifecycle methods (Awake, Start, OnEnable, etc.) and handles panel visibility, input focus, and navigation.

```csharp
// Key functionalities in SelectRolePanel.cs:
// - RoleItemPrefabPath property pointing to the RoleItem prefab
// - Methods to load and display character data
// - Selection handling and result callback methods
// - Input management and navigation logic
```

### Prefab Structure

The SelectRolePanel prefab contains:
- Background elements for visual presentation
- A grid layout for organizing character items
- Navigation and control buttons
- Input handling components

Sources:
- [jyx2/Assets/Scripts/UI/SelectRolePanel.cs]()
- [jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab]()

## Best Practices for Development

When modifying or extending the Character Selection Panel:

1. **Maintain Input Consistency**: Ensure all input handling follows the established patterns used by other UI panels
2. **Respect Screen Space**: The panel should adapt to different screen resolutions and aspect ratios
3. **Performance Considerations**: Instantiate role items efficiently, particularly when dealing with large numbers of characters
4. **Visual Feedback**: Provide clear visual feedback for selection, hovering, and other interaction states
5. **Accessibility**: Ensure the panel is navigable using all supported input methods

---

# Page: Battle UI

# Battle UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/0_MODLoaderScene.unity
- jyx2/Assets/3DScene/Model/Common/Buildings/House/House_11.prefab
- jyx2/Assets/BuildSource/UI/Common/bag-kuang-on.png
- jyx2/Assets/BuildSource/UI/Common/bag-kuang-on.png.meta
- [jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset](jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset)
- jyx2/Assets/Prefabs/Jyx2ItemUI.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/CommonTipsUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/FullSuggestUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab
- jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/RoleItem.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ShopUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SkillUIItem.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SkillUIItem.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab
- jyx2/Assets/Prefabs/StorySelectionItem.prefab
- jyx2/Assets/Resources/RewiredInputManager.prefab
- jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs
- jyx2/Assets/Scripts/UI/LoadingPanel.cs
- jyx2/Assets/Scripts/UI/SelectRolePanel.cs
- jyx2/ProjectSettings/DynamicsManager.asset

</details>



The Battle UI system manages all user interface elements during combat in Jyx2. This documentation details the UI components that players interact with during battle, including action selection, character status displays, and skill interfaces. For information about the underlying battle mechanics and AI, see [Battle System](#5).

## Overview

The Battle UI serves as the primary interface between the player and the battle system. It displays critical information about characters, available actions, and battle state while providing controls for player decision-making during turn-based combat.

```mermaid
graph TD
    BattleUISystem["Battle UI System"] --> BattleMainUI["Battle Main UI Panel"]
    BattleUISystem --> BattleActionUI["Battle Action UI Panel"]
    
    BattleMainUI --> HPBars["Character HP Bars"]
    BattleMainUI --> TurnIndicator["Turn Indicator"]
    BattleMainUI --> StatusIcons["Status Effect Icons"]
    
    BattleActionUI --> SkillSelection["Skill Selection"]
    BattleActionUI --> TargetSelection["Target Selection"]
    BattleActionUI --> MoveSelection["Movement Controls"]
    BattleActionUI --> CancelButton["Cancel Button"]
    
    SkillSelection --> SkillList["Available Skills"]
    SkillSelection --> SkillDescription["Skill Description"]
    
    style BattleUISystem stroke-width:2px
    style BattleMainUI stroke-width:2px
    style BattleActionUI stroke-width:2px
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab]()

## Component Structure

The Battle UI consists of two main panels:

1. **Battle Main UI Panel** - Displays character health, status effects, and turn information
2. **Battle Action UI Panel** - Provides interfaces for selecting actions, skills, and targets

### Battle Main UI Panel

The Battle Main UI Panel contains:

- `BattleHpRoot`: Container for character health bars
- Turn indicators showing the current character's turn
- Status effect icons showing buffs/debuffs

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab:11-41]()

### Battle Action UI Panel

The Battle Action UI Panel contains:

- `Skills`: Container for displaying available skills
- `ControlNotice`: Displays input indicators for keyboard/controller
- Cancel button for reversing selections

```mermaid
flowchart TD
    BattleActionUIPanel["Battle Action UI Panel"] --> Skills["Skills Component"]
    BattleActionUIPanel --> ControlNotice["Control Notice"]
    BattleActionUIPanel --> CancelButton["Cancel Button"]
    
    Skills --> SkillItems["Skill Items"]
    ControlNotice --> InputIndicators["Input Indicators"]
    CancelButton --> CancelText["Cancel Text"]
    
    subgraph "Component Hierarchy"
        SkillItems
        InputIndicators
        CancelText
    end
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab:173-236]()
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab:11-66]()
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab:79-158]()

## Battle UI Interaction Flow

The following diagram illustrates the interaction flow between player inputs and the Battle UI during combat:

```mermaid
sequenceDiagram
    participant Player
    participant BattleUI as "Battle UI"
    participant BattleSystem as "Battle System"
    participant InputSystem as "Input System"
    
    Note over Player,InputSystem: Player's Turn Begins
    
    Player->>InputSystem: Controller/Keyboard Input
    InputSystem->>BattleUI: Process Input
    
    alt Move Selection
        BattleUI->>BattleSystem: Request Movement Options
        BattleSystem->>BattleUI: Return Available Tiles
        BattleUI->>Player: Highlight Movement Range
        Player->>InputSystem: Select Destination
    else Skill Selection
        BattleUI->>BattleSystem: Request Skill List
        BattleSystem->>BattleUI: Return Available Skills
        BattleUI->>Player: Display Skill Options
        Player->>InputSystem: Select Skill
        BattleUI->>BattleSystem: Request Skill Targets
        BattleSystem->>BattleUI: Return Valid Targets
        BattleUI->>Player: Highlight Valid Targets
        Player->>InputSystem: Select Target
    end
    
    BattleUI->>BattleSystem: Execute Action
    BattleSystem->>BattleUI: Update Battle State
    BattleUI->>Player: Show Action Results
    
    Note over Player,InputSystem: Turn Ends
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab]()
- [jyx2/Assets/Resources/RewiredInputManager.prefab:233-311]()

## Input Integration

The Battle UI integrates with the Rewired Input System to handle player interactions across different input devices. The following table shows the key input mappings used during battle:

| Action | UI Action ID | Description | Input Binding |
|--------|-------------|-------------|--------------|
| Move Selection | UIHorizontal/UIVertical | Navigate grid and menus | D-pad/Arrow keys |
| Confirm | UIConfirm | Select action or target | A button/Enter |
| Cancel | UICancel | Cancel selection | B button/Escape |
| Close | UIClose | Close dialog or menu | B button/Escape |

Sources:
- [jyx2/Assets/Resources/RewiredInputManager.prefab:233-311]()

## Skill Selection Interface

The Skill Selection interface is a key component of the Battle Action UI that displays available skills during combat. It is implemented in the `Skills` component of the Battle Action UI Panel.

```mermaid
graph TD
    SkillsComponent["Skills Component"] --> SkillGrid["Skill Grid Layout"]
    SkillsComponent --> SkillDescription["Skill Description"]
    
    SkillGrid --> SkillItem1["Skill Item 1"]
    SkillGrid --> SkillItem2["Skill Item 2"]
    SkillGrid --> SkillItemN["Skill Item N..."]
    
    SkillItem1 --> SkillIcon1["Skill Icon"]
    SkillItem1 --> SkillName1["Skill Name"]
    SkillItem1 --> SkillCost1["MP Cost"]
    
    subgraph "Skill Item Structure"
        SkillIcon1
        SkillName1
        SkillCost1
    end
```

When a player selects a skill, the Battle UI highlights valid targets and displays the skill's area of effect if applicable.

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab:173-236]()

## Cancel Button

The Cancel Button allows players to back out of selections or return to previous menus. It's represented by a UI button with text and is linked to the UICancel input action.

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab:79-158]()

## Control Indicators

The Battle UI includes control indicators that help players understand available inputs, especially when using controllers. These indicators adapt based on the detected input device (keyboard, Xbox controller, PlayStation controller).

```mermaid
graph TD
    ControlNotice["Control Notice Component"] --> KeyboardIndicators["Keyboard Indicators"]
    ControlNotice --> XboxIndicators["Xbox Controller Indicators"]
    ControlNotice --> PS4Indicators["PlayStation Controller Indicators"]
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab:11-66]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset]()

## Integration with Battle System

The Battle UI closely integrates with the core Battle System to display accurate information and enable player decision-making. The following diagram illustrates this integration:

```mermaid
graph LR
    BattleUI["Battle UI"] <--> BattleSystem["Battle System"]
    BattleSystem <--> BattleboxManager["Battlebox Manager"]
    BattleSystem <--> AIManager["AI Manager"]
    
    BattleUI --> BattleMainUI["Battle Main UI Panel"]
    BattleUI --> BattleActionUI["Battle Action UI Panel"]
    
    BattleboxManager --> GridDisplay["Grid Display"]
    BattleboxManager --> MovementRange["Movement Range"]
    BattleboxManager --> TargetRange["Target Range"]
    
    BattleSystem --> GameRuntimeData["Game Runtime Data"]
    GameRuntimeData --> RoleInstances["Character Data"]
    RoleInstances --> SkillInstance["Skill Data"]
```

For more detailed information about the Battle System's internal mechanics, see [Battle System](#5).

Sources:
- Core Architecture Overview diagram
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab]()

## Technical Implementation

The Battle UI uses Unity's Canvas system for rendering and the Rewired input system for handling player interactions. The UI panels are implemented as prefabs that are instantiated when a battle begins.

Key technical aspects:
- Uses Unity's button navigation system for controller support
- Leverages TextMesh Pro for text rendering
- Implements responsive layouts to accommodate different screen sizes
- Uses sprite assets for input device indicators

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab]()
- [jyx2/Assets/Resources/RewiredInputManager.prefab]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset]()

## Summary

The Battle UI system provides players with an intuitive interface for turn-based combat in Jyx2. It displays critical information about characters and available actions while supporting multiple input methods. The system tightly integrates with the core Battle System to provide accurate representation of the game state during combat.

---

# Page: Input System

# Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/BuildSource/UI/Common/bag-kuang-on.png
- jyx2/Assets/BuildSource/UI/Common/bag-kuang-on.png.meta
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset)
- jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/CommonTipsUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/FullSuggestUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/GameSettingsPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/RoleItem.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ShopUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SkillUIItem.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SkillUIItem.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab
- jyx2/Assets/Resources/RewiredInputManager.prefab
- jyx2/Assets/Scripts/MOD/ModV2/GameModNative.cs

</details>



This document describes the input system used in Jyx2 (金庸群侠传3D重制版), which handles player input from various devices including keyboard, mouse, and game controllers. It covers how input is captured, processed, and routed to different game systems.

For information about UI navigation specifically, see [User Interface](#3).

## 1. Overview

The Jyx2 input system is built on top of Rewired, a third-party input management solution for Unity. The system handles:

- Player movement and camera control in the game world
- UI navigation and interaction
- Context-sensitive input for different game states
- Support for keyboard/mouse and various controllers

The input system defines actions that abstract the physical inputs, creating a layer of separation between the physical controls and the game's response to those controls.

Sources: [jyx2/Assets/Resources/RewiredInputManager.prefab:1-1000]()

## 2. Architecture

The input system architecture consists of several key components that work together to handle player input in different contexts.

```mermaid
flowchart TB
    subgraph "Input Hardware"
        KB["Keyboard"]
        M["Mouse"]
        GC["Game Controllers"]
    end

    subgraph "Rewired System"
        IM["RewiredInputManager"]
        PA["Player Actions"]
        IM --> PA
        MM["Input Mapping"]
        IM --> MM
    end

    subgraph "Game Input Contexts"
        WI["World Input Context"]
        BUI["Battle UI Input"]
        GUI["General UI Input"]
    end

    subgraph "Game Systems"
        PC["Player Controller"]
        BS["Battle System"]
        UI["UI System"]
    end

    KB --> IM
    M --> IM
    GC --> IM

    PA --> WI
    PA --> BUI
    PA --> GUI

    WI --> PC
    BUI --> BS
    GUI --> UI
```

### 2.1 Input Manager

The Rewired Input Manager is the core component responsible for capturing and processing input from various devices. It's configured in the `RewiredInputManager.prefab` and loaded as a resource at runtime.

Key features of the Input Manager:
- Handles multiple input devices including keyboard, mouse, and various controllers
- Manages player definitions and input mapping
- Provides a unified interface for checking input regardless of the input device

Sources: [jyx2/Assets/Resources/RewiredInputManager.prefab:35-47](), [jyx2/Assets/Resources/RewiredInputManager.prefab:48-157]()

### 2.2 Action Definitions

The input system defines various actions that represent player intent rather than specific inputs. This abstraction allows the same action to be triggered by different inputs depending on the device and player preferences.

```mermaid
classDiagram
    class "InputAction" {
        +ID: int
        +Name: string
        +Type: ActionType
        +Description: string
        +Category: ActionCategory
    }

    class "ActionCategory" {
        +Default
        +UI
    }

    class "ActionType" {
        +Axis
        +Button
    }

    "InputAction" --> "ActionCategory"
    "InputAction" --> "ActionType"

    note for "InputAction" "Controls are abstracted into\nactions that represent player intent"
```

The main action categories are:

1. **Default Category**: Actions for gameplay
   - Movement (MoveHorizontal, MoveVertical)
   - Interaction (Interact1, Interact2)
   - System menus (SystemMenu, Xiake, Bag)
   - Camera control (CameraMoveX, CameraMoveY, RotateLeft, RotateRight)

2. **UI Category**: Actions for UI navigation
   - UI navigation (UIHorizontal, UIVertical)
   - UI interaction (UIConfirm, UICancel, UIClose)
   - UI switching (UISwitchLeft, UISwitchRight)
   - Dialog options (UI_Yes, UI_No)

Sources: [jyx2/Assets/Resources/RewiredInputManager.prefab:238-428](), [jyx2/Assets/Resources/RewiredInputManager.prefab:428-445]()

## 3. Input Mapping

The input system maps physical inputs from various devices to the abstract actions defined in the system. This mapping is defined in the Rewired Input Manager and can be customized at runtime.

### 3.1 Default Keyboard Mappings

| Action         | Default Key Mapping            |
|----------------|--------------------------------|
| MoveHorizontal | A/D or Left/Right Arrow Keys   |
| MoveVertical   | W/S or Up/Down Arrow Keys      |
| Interact1      | Space or Enter                 |
| Interact2      | E or Right Control             |
| SystemMenu     | Escape                         |
| Xiake          | X                              |
| Bag            | B                              |
| UIConfirm      | Space or Enter                 |
| UICancel       | Escape                         |

### 3.2 Controller Mappings

The system also supports game controllers like Xbox and PlayStation controllers, with appropriate button mappings configured in the Rewired Input Manager.

```mermaid
flowchart LR
    subgraph "Physical Inputs"
        KB_W["Keyboard W"]
        KB_A["Keyboard A"]
        KB_S["Keyboard S"]
        KB_D["Keyboard D"]
        JS_LS["Joystick Left Stick"]
        KB_Space["Keyboard Space"]
        JS_A["Joystick A/Cross Button"]
    end

    subgraph "Input Actions"
        MV["MoveVertical"]
        MH["MoveHorizontal"]
        INT["Interact1"]
    end

    KB_W --> MV
    KB_S --> MV
    KB_A --> MH
    KB_D --> MH
    JS_LS --> MV
    JS_LS --> MH
    KB_Space --> INT
    JS_A --> INT
```

The system includes visual indicators for controller buttons to help players understand control schemes when using different input devices. These are implemented using sprite assets for Xbox and PlayStation controllers.

Sources: [jyx2/Assets/Resources/RewiredInputManager.prefab:500-640](), [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset:1-18](), [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset:1-20]()

## 4. UI Navigation System

The UI navigation system integrates closely with the input system to enable intuitive navigation through UI elements using both pointer devices (mouse) and directional inputs (keyboard/controller).

### 4.1 Navigation Configuration

Each UI panel has a specifically configured navigation flow that determines how focus moves between UI elements when using directional inputs. This is configured in each UI prefab using Unity's UI navigation settings.

```mermaid
flowchart TB
    subgraph "UI Navigation Components"
        NS["Navigation Settings"]
        NS --> NM["Navigation Mode"]
        NS --> SUP["Select on Up"]
        NS --> SDOWN["Select on Down"]
        NS --> SLEFT["Select on Left"]
        NS --> SRIGHT["Select on Right"]
    end

    subgraph "Navigation Modes"
        AUTO["Automatic"]
        HORIZ["Horizontal"]
        VERT["Vertical"]
        EXPL["Explicit"]
        NONE["None"]
    end

    NM --> AUTO
    NM --> HORIZ
    NM --> VERT
    NM --> EXPL
    NM --> NONE
```

Example of navigation configuration in a button from the XiakeUIPanel:

```
Navigation:
  Mode: Explicit
  SelectOnUp: ButtonExit
  SelectOnDown: ButtonDetoxicate
  SelectOnLeft: null
  SelectOnRight: null
```

Sources: [jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab:93-99](), [jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab:142-149]()

### 4.2 UI Input Context

Different UI panels may have their own input context that determines which actions are active and how they're interpreted. The UI system uses the `UIHorizontal` and `UIVertical` actions from the UI category for navigation, and `UIConfirm` and `UICancel` for interaction.

Example of SelectRolePanel implementing input handling:

```mermaid
sequenceDiagram
    participant Player as Player Input
    participant IM as Input Manager
    participant UI as SelectRolePanel
    participant Nav as UI Navigation System
    
    Player->>IM: Press Direction Key
    IM->>UI: UIHorizontal/UIVertical Action
    UI->>Nav: Calculate Next Selected Element
    Nav->>UI: Update Selected Element
    
    Player->>IM: Press Confirm Button
    IM->>UI: UIConfirm Action
    UI->>UI: Execute Selected Element's Action
```

Sources: [jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab:46-66](), [jyx2/Assets/Prefabs/Jyx2UI/GameSettingsPanel.prefab:142-169]()

## 5. Controller Support

The system provides comprehensive support for controllers, with visual indicators and appropriate button mappings.

### 5.1 Controller Button Indicators

The UI includes visual representations of controller buttons to help players understand which buttons to press for different actions. These are implemented using TextMesh Pro sprite assets.

```mermaid
flowchart LR
    subgraph "Controller Type Detection"
        CT["Controller Type"]
        CT --> XB["Xbox Controller"]
        CT --> PS["PlayStation Controller"]
        CT --> OT["Other Controllers"]
    end
    
    subgraph "Button Sprite Selection"
        XB --> XBS["Xbox Button Sprites"]
        PS --> PSS["PlayStation Button Sprites"]
        OT --> GBS["Generic Button Sprites"]
    end
    
    subgraph "UI Element"
        BS["Button Sprite"]
        BT["Button Text"]
    end
    
    XBS --> BS
    PSS --> BS
    GBS --> BS
```

The game includes dedicated sprite assets for Xbox and PlayStation controller buttons, which are used to display appropriate button prompts based on the detected controller type.

Sources: [jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab:1-50](), [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset:1-18](), [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset:1-20]()

### 5.2 Controller Configuration

The Rewired Input Manager includes extensive configuration for different controller types, with appropriate default mappings for common controllers.

```
Configuration settings:
- Use XInput: true
- Use Steam Controller Support: true
- Platform-specific settings for various controller types
```

Sources: [jyx2/Assets/Resources/RewiredInputManager.prefab:63-71]()

## 6. Integrating with Game Systems

The input system integrates with various game systems to provide appropriate input handling in different contexts.

### 6.1 Player Controller Integration

In the game world, the input system routes movement and interaction inputs to the player controller, allowing the player to navigate the world and interact with objects and NPCs.

### 6.2 Battle System Integration

During battles, the input system switches to a battle-specific context, where inputs are interpreted differently to control unit selection, ability usage, and battle actions.

```mermaid
stateDiagram-v2
    [*] --> WorldExploration
    WorldExploration --> BattleMode: Enter Battle
    BattleMode --> WorldExploration: End Battle
    WorldExploration --> UIMode: Open Menu
    UIMode --> WorldExploration: Close Menu
    
    state WorldExploration {
        [*] --> Movement
        Movement --> Interaction: Press Interact Button
        Interaction --> Movement: Interaction Complete
    }
    
    state BattleMode {
        [*] --> UnitSelection
        UnitSelection --> ActionSelection: Select Unit
        ActionSelection --> TargetSelection: Select Action
        TargetSelection --> UnitSelection: Action Complete
    }
    
    state UIMode {
        [*] --> MenuNavigation
        MenuNavigation --> ItemSelection: Enter Submenu
        ItemSelection --> MenuNavigation: Back Button
    }
```

Each game state has different input requirements and the input system adapts accordingly:

1. **World Exploration**: Movement controls, camera rotation, interaction with NPCs and objects
2. **Battle Mode**: Unit selection, action selection, target selection
3. **UI Mode**: Menu navigation, item selection, dialog choices

Sources: [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab:1-100](), [jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab:1-100]()

## 7. Conclusion

The Jyx2 input system provides a flexible and extensible framework for handling player input across different devices and game contexts. By abstracting physical inputs into logical actions, the system achieves device independence and allows for easy reconfiguration of controls.

Key features of the system:
- Support for keyboard, mouse, and various controllers
- Context-sensitive input handling for different game states
- Integrated UI navigation
- Visual indicators for controller buttons

This design allows the game to provide a consistent and intuitive control scheme regardless of the input device being used.

Sources: [jyx2/Assets/Resources/RewiredInputManager.prefab:1-1134]()

---

# Page: Mod System

# Mod System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- COMMUNITY_LICENSE_FOR_JYX2/COMMUNITY_LICENSE_FOR_JYX2.md
- COMMUNITY_LICENSE_FOR_JYX2/README.md
- LICENSE
- README.md
- jyx2/Assets/3D/COMMUNITY_LICENSE_FOR_JYX2.md
- jyx2/Assets/3DScene/COMMUNITY_LICENSE_FOR_JYX2.md
- jyx2/Assets/BuildSource/COMMUNITY_LICENSE_FOR_JYX2.md
- jyx2/Assets/BuildSource/head/54.png
- jyx2/Assets/Editor/HotfixConfig/HotfixConfigs.cs
- jyx2/Assets/Mods/JYX2/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/JYX2/Maps/GameMaps/74_xiakedao.unity
- jyx2/Assets/Mods/JYX2/ModSetting.asset
- jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua
- jyx2/Assets/Mods/SAMPLE/ModSetting.asset
- jyx2/Assets/Mods/xiastart_roguelike/ModSetting.asset
- jyx2/Assets/Plugins/Android/AndroidManifest.xml
- jyx2/Assets/Plugins/Android/com.meta
- jyx2/Assets/Plugins/Android/com/unity3d.meta
- jyx2/Assets/Plugins/Android/com/unity3d/player.meta
- jyx2/Assets/Plugins/Android/com/unity3d/player/PrivacyActivity.java
- jyx2/Assets/Plugins/Android/com/unity3d/player/PrivacyActivity.java.meta
- jyx2/Assets/Prefabs/Jyx2UI/MessageBox.prefab
- jyx2/Assets/Prefabs/Jyx2UI/MessageBox.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/ModPanelNew.prefab
- jyx2/Assets/Prefabs/LICENSE_FOR_JYX2.txt
- jyx2/Assets/Resources/RELEASE_NOTE_PLATFORM.txt
- jyx2/Assets/Scripts/MOD/MODRootConfig.cs
- jyx2/Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs
- jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs
- jyx2/Packages/manifest.json
- jyx2/Packages/packages-lock.json
- jyx2/ProjectSettings/PackageManagerSettings.asset
- jyx2/ProjectSettings/ProjectVersion.txt

</details>



The Mod System in Jyx2 (金庸群侠传3D重制版) provides a flexible framework for creating, managing, and using game modifications. In this project, all playable content is treated as a mod, including the base game itself. This approach allows for complete customization of game content while maintaining a consistent interface for loading and managing mods from various sources.

For information about creating your own mods, see the [MOD开发者手册](#) which contains detailed tutorials and examples.

## 1. Mod System Architecture

The Mod System is designed with a modular architecture that separates mod configuration, loading, and resource management.

```mermaid
graph TD
    subgraph "Mod System Overview"
        ModSystem["Mod System"] --> ModLoader["Mod Loader"]
        ModSystem --> ModRootConfig["Mod Root Config"]
        ModSystem --> ResLoader["Resource Loader"]
        
        ModLoader --> NativeLoader["Native Mod Loader"]
        ModLoader --> ManualLoader["Manual Installed Loader"]
        ModLoader --> SteamLoader["Steam Workshop Loader"]
        
        ModRootConfig --> ModSettings["Mod Settings"]
        
        ModPanelUI["Mod Panel UI"] --> AddModPanel["Add Mod Panel"]
        ModPanelUI --> ModLoader
        
        ResLoader --> AssetBundles["Asset Bundles"]
        ResLoader --> SceneLoader["Scene Loader"]
        
        RuntimeEnv["Runtime Environment"] --> ResLoader
        RuntimeEnv --> ModLoader
    end
```

Sources: jyx2/Assets/Scripts/MOD/MODRootConfig.cs, jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs

## 2. Mod Configuration (ModRootConfig)

Each mod requires a `ModSetting.asset` file that contains the mod's configuration. This ScriptableObject defines the mod's identity, behavior settings, and other essential properties.

```mermaid
classDiagram
    class MODRootConfig {
        +string ModId
        +bool IsNativeMod
        +string Desc
        +string Version
        +string ModName
        +string ModRootDir
        +string Author
        +string LuaFilePatten
        +int ModArchiveVersion
        +string PlayerName
        +List~string~ PreloadedLua
        +bool EnableSaveBigMapOnly
        +bool EnableKickTeammateBigMapOnly
        +bool AutoBattleOnly
        +float BattleTimeScale
        +bool ShowSkillNameInBattle
        +bool IsConsoleEnable
        +List~Difficulty~ ConsoleDisableDifficulty
        +bool IsPlayUseItemAnimation
        +List~StoryIdNameFix~ StoryIdNameFixes
        +Vector3 CameraOffsetNear
        +Vector3 CameraOffsetFar
        +GameModInfo CreateModInfo()
    }
```

Sources: jyx2/Assets/Scripts/MOD/MODRootConfig.cs, jyx2/Assets/Mods/SAMPLE/ModSetting.asset, jyx2/Assets/Mods/JYX2/ModSetting.asset

### Key Configuration Properties

| Property | Description |
|----------|-------------|
| `ModId` | Unique identifier for the mod (must be globally unique) |
| `IsNativeMod` | Whether the mod is included with the base game package |
| `ModName` | Display name of the mod |
| `ModRootDir` | Root directory for mod files |
| `PreloadedLua` | Lua scripts to load at startup (e.g., hotfixes) |
| `EnableSaveBigMapOnly` | Restricts saving to only the world map |
| `AutoBattleOnly` | Forces all battles to be automated |
| `BattleTimeScale` | Default battle speed |
| `ConsoleDisableDifficulty` | Game difficulties where debug console is disabled |

Sources: jyx2/Assets/Scripts/MOD/MODRootConfig.cs:20-53

## 3. Mod Management UI

The mod management UI allows users to view, select, add, and remove mods. It is implemented in the `ModPanelNew` class.

```mermaid
graph TB
    subgraph "Mod Management UI Flow"
        ModPanelNew["ModPanelNew"] --> ModListView["Mod List View"]
        ModPanelNew --> DetailPanel["Mod Detail Panel"]
        ModPanelNew --> AddModButton["Add Mod Button"]
        ModPanelNew --> LaunchButton["Launch Button"]
        ModPanelNew --> RefreshButton["Refresh Button"]
        
        AddModButton --> AddModPanel["Add Mod Panel"]
        AddModPanel --> FileSelector["File Selector"]
        AddModPanel --> URLInput["URL Input"]
        
        LaunchButton --> RuntimeEnvSetup["Set Current Mod"]
        RuntimeEnvSetup --> LoadMainMenu["Load Main Menu Scene"]
    end
```

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs, jyx2/Assets/Prefabs/Jyx2UI/ModPanelNew.prefab

### Main UI Components

- **Mod List**: Displays all available mods
- **Detail Panel**: Shows selected mod's information and screenshot
- **Control Buttons**:
  - Add: Opens the Add Mod Panel
  - Remove: Deletes the selected mod (only for manually installed mods)
  - Refresh: Reloads the mod list
  - Launch: Starts the game with the selected mod

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:123-142

## 4. Adding Mods

The `AddModPanel` provides multiple ways to add new mods to the game:

```mermaid
flowchart TD
    AddModPanel["Add Mod Panel"] --> URLInput["URL Input"]
    AddModPanel --> FilePickerButton["File Picker Button"]
    AddModPanel --> ClipboardButton["Clipboard Button"]
    
    URLInput --> ValidateURL["Validate URL"]
    ValidateURL --> |"Valid"| DownloadMod["Download Mod Package"]
    ValidateURL --> |"Invalid"| ShowError["Show Error Message"]
    
    FilePickerButton --> SelectFile["Select .zip File"]
    
    ClipboardButton --> PasteURL["Paste URL from Clipboard"]
    
    DownloadMod --> UnzipMod["Unzip Mod Package"]
    SelectFile --> UnzipMod
    
    UnzipMod --> RefreshModList["Refresh Mod List"]
```

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs

### Adding Methods

1. **URL Download**:
   - Enter a direct URL to a .zip mod package
   - The system downloads and extracts the mod automatically
   - Supports download resuming through range requests

2. **Local File**:
   - Select a local .zip file containing the mod
   - The system extracts the mod to the appropriate directory

3. **Clipboard**:
   - Paste a URL from the clipboard
   - Useful for sharing mods through text

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs:138-173

## 5. Mod Loaders

The system uses different loaders to handle mods from various sources. Each loader implements specific logic for discovering and loading mods from its source.

```mermaid
classDiagram
    class GameModLoader {
        <<interface>>
        +Init()
        +LoadMods() UniTask~IEnumerable~GameModBase~~
    }
    
    GameModLoader <|-- GameModNativeLoader
    GameModLoader <|-- GameModEditorLoader
    GameModLoader <|-- GameModManualInstalledLoader
    GameModLoader <|-- GameModSteamWorkshopLoader
    
    class GameModNativeLoader {
        +Init()
        +LoadMods()
    }
    
    class GameModEditorLoader {
        +Init()
        +LoadMods()
    }
    
    class GameModManualInstalledLoader {
        +Init()
        +LoadMods()
    }
    
    class GameModSteamWorkshopLoader {
        +Init()
        +LoadMods()
    }
```

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:42-53

### Loader Types

1. **GameModNativeLoader**:
   - Loads mods bundled with the game installation
   - These mods are marked with `IsNativeMod = true` in their configuration

2. **GameModEditorLoader**:
   - Available only in the Unity Editor
   - Used for testing mods during development

3. **GameModManualInstalledLoader**:
   - Loads mods that have been manually installed
   - Handles mods downloaded through the Add Mod Panel

4. **GameModSteamWorkshopLoader**:
   - Available only on the Steam platform
   - Loads mods subscribed to through the Steam Workshop

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:195-214

## 6. Mod Structure

A typical mod has the following structure:

```mermaid
graph LR
    subgraph "Mod Directory Structure"
        ModRoot["Mod Root"] --> ModSetting["ModSetting.asset"]
        ModRoot --> LuaScripts["Lua Scripts"]
        ModRoot --> Maps["Maps"]
        ModRoot --> Assets["Assets"]
        ModRoot --> Configs["Configs"]
        
        LuaScripts --> Hotfix["hotfix.lua"]
        LuaScripts --> EventScripts["Event Scripts"]
        
        Maps --> GameMaps["Game Maps"]
        Maps --> BattleMaps["Battle Maps"]
        
        Assets --> Models["Models"]
        Assets --> Textures["Textures"]
        Assets --> Audio["Audio"]
        
        Configs --> ExcelFiles["Excel Files"]
        Configs --> LuaTables["Lua Tables"]
    end
```

Sources: jyx2/Assets/Mods/SAMPLE/ModSetting.asset, jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua

### Essential Files

- **ModSetting.asset**: Configuration file defining the mod's properties
- **Lua Scripts**: Game logic and event scripts
  - **hotfix.lua**: Optional script for modifying C# code at runtime
- **Maps**: Unity scenes for game locations and battle maps
- **Assets**: Models, textures, audio, and other resources
- **Configs**: Data tables for items, characters, skills, etc.

Sources: jyx2/Assets/Mods/SAMPLE/ModSetting.asset, jyx2/Assets/Scripts/MOD/MODRootConfig.cs

## 7. Lua Hotfix System

The Lua hotfix system allows mods to modify C# code at runtime, enabling extensive customization without recompiling the game.

```mermaid
sequenceDiagram
    participant ModLoader as "Mod Loader"
    participant LuaVM as "Lua VM"
    participant CSharpCode as "C# Code"
    participant HotfixConfig as "Hotfix Configs"
    
    ModLoader->>LuaVM: Load PreloadedLua scripts
    LuaVM->>LuaVM: Load hotfix.lua
    LuaVM->>HotfixConfig: Check hotfixable classes
    LuaVM->>CSharpCode: Apply util.hotfix_ex patches
    Note over CSharpCode: Original method replaced<br>by Lua implementation
    CSharpCode->>LuaVM: Call original method (optional)
    LuaVM->>CSharpCode: Execute additional Lua logic
```

Sources: jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua, jyx2/Assets/Editor/HotfixConfig/HotfixConfigs.cs

### Hotfixing Methods

To hotfix a C# method, use the `util.hotfix_ex` function in a Lua script:

```lua
-- Example from hotfix.lua
util.hotfix_ex(CS.Jyx2.Jyx2LuaBridge, "Talk", function(a,b,c)
    print("lua hot fix 生效：CS.Jyx2.Jyx2LuaBridge.Talk called!") -- Debug info
    CS.Jyx2.Jyx2LuaBridge.Talk(a,b,c)  -- Call original function
    -- Add custom logic here
end)
```

The `HotfixConfigs.cs` file defines which C# classes can be hotfixed through Lua:

```csharp
[Hotfix]
public static List<Type> by_field = new List<Type>()
{
    typeof(RoleInstance),
    typeof(Jyx2LuaBridge)
};
```

Sources: jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua:44-48, jyx2/Assets/Editor/HotfixConfig/HotfixConfigs.cs:16-21

## 8. Sample Mods

The project includes several sample mods that demonstrate the capabilities of the mod system:

### SAMPLE Mod (渡城残魂传)

A 3-4 hour campaign where players control a character who must solve the mystery of their own death.

Key features:
- Multiple endings
- Various companions
- Over 10 learnable martial arts skills
- Hundreds of different items

Sources: jyx2/Assets/Mods/SAMPLE/ModSetting.asset, README.md:48-57

### Roguelike Mod (无限肉鸽武侠)

A roguelike gameplay demo with automated battles where players focus on building their team between encounters.

Key features:
- Fully automated combat
- Rewards after each battle
- Progressive difficulty
- Permadeath with auto-saving

Sources: jyx2/Assets/Mods/xiastart_roguelike/ModSetting.asset, README.md:65-80

### JYX2 Mod (金庸群侠传3D重制版)

The core game that recreates the classic "金庸群侠传" DOS game in 3D.

Sources: jyx2/Assets/Mods/JYX2/ModSetting.asset, README.md:91-102

## 9. Common Operations

### Switching Between Mods

1. From the mod selection screen, select the desired mod
2. Click the "Launch" button or double-click the mod
3. The game will restart with the selected mod loaded

```csharp
// ModPanelNew.cs (simplified)
void OnLanuch()
{
    Jyx2_UIManager.Instance.CloseAllUI();
    RuntimeEnvSetup.ForceClear();
    var mod = GetCurrentSelectMod();
    if (mod != null)
    {
        RuntimeEnvSetup.SetCurrentMod(mod);
        SceneManager.LoadScene("0_MainMenu");
    }
}
```

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:168-177

### Refreshing the Mod List

Click the "Refresh" button to reload the list of available mods from all sources (native, manual, and Steam Workshop).

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:194-222

### Removing a Mod

Only manually installed mods can be removed. To remove a mod:

1. Select the mod in the list
2. Click the "Remove" button
3. Confirm the deletion when prompted

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:144-165

## 10. License Considerations

When creating mods for Jyx2, it's important to respect the licensing terms:

- The core framework is open-source, allowing for creation of mods
- Some assets are covered by the "金庸群侠传3D重制版社区协议" and may not be used outside this project
- Read the LICENSE and COMMUNITY_LICENSE_FOR_JYX2 files for details

Sources: LICENSE, COMMUNITY_LICENSE_FOR_JYX2/README.md

## Summary

The Mod System in Jyx2 provides a comprehensive framework for creating, managing, and using game modifications. By treating all game content as mods, the system enables maximum flexibility for both developers and players. Whether you're creating a simple mod or a completely new game using the framework, the Mod System provides the tools and structure needed to bring your vision to life.

---

# Page: Mod Management

# Mod Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/Editor/HotfixConfig/HotfixConfigs.cs
- jyx2/Assets/Mods/JYX2/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/JYX2/Maps/GameMaps/74_xiakedao.unity
- jyx2/Assets/Mods/JYX2/ModSetting.asset
- jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua
- jyx2/Assets/Mods/SAMPLE/ModSetting.asset
- jyx2/Assets/Mods/xiastart_roguelike/ModSetting.asset
- jyx2/Assets/Plugins/Android/AndroidManifest.xml
- jyx2/Assets/Plugins/Android/com.meta
- jyx2/Assets/Plugins/Android/com/unity3d.meta
- jyx2/Assets/Plugins/Android/com/unity3d/player.meta
- jyx2/Assets/Plugins/Android/com/unity3d/player/PrivacyActivity.java
- jyx2/Assets/Plugins/Android/com/unity3d/player/PrivacyActivity.java.meta
- jyx2/Assets/Prefabs/Jyx2UI/MessageBox.prefab
- jyx2/Assets/Prefabs/Jyx2UI/MessageBox.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/ModPanelNew.prefab
- jyx2/Assets/Resources/RELEASE_NOTE_PLATFORM.txt
- jyx2/Assets/Scripts/MOD/MODRootConfig.cs
- jyx2/Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs
- jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs
- jyx2/Packages/manifest.json
- jyx2/Packages/packages-lock.json
- jyx2/ProjectSettings/PackageManagerSettings.asset
- jyx2/ProjectSettings/ProjectVersion.txt

</details>



This page documents the Mod Management system in Jyx2, which is responsible for loading, configuring, and switching between different game mods. The system supports multiple mod sources including native mods, manually installed mods, and Steam Workshop mods. For information about mod configuration details and how to create custom mods, see [Mod Configuration](#4.2).

## Overview of the Mod System

In Jyx2, all playable content is structured as mods, which creates a platform-like architecture where even the base game content is packaged as a mod. This approach provides uniform content management and allows players to easily switch between different game experiences.

### Mod System Architecture

```mermaid
graph TD
    subgraph "Mod Management System"
        ModPanelNew["ModPanelNew\n(UI Controller)"]
        ModLoaders["Mod Loaders"]
        AddModPanel["AddModPanel\n(Import Tool)"]
        MODRootConfig["MODRootConfig\n(Configuration)"]
    end
    
    ModPanelNew --> ModLoaders
    ModPanelNew --> AddModPanel
    
    ModLoaders --> NativeLoader["GameModNativeLoader\n(Built-in mods)"]
    ModLoaders --> ManualLoader["GameModManualInstalledLoader\n(User installed mods)"]
    ModLoaders --> SteamLoader["GameModSteamWorkshopLoader\n(Steam Workshop mods)"]
    ModLoaders --> EditorLoader["GameModEditorLoader\n(Editor-only)"]
    
    ModPanelNew --> RuntimeEnvSetup["RuntimeEnvSetup\n(Game Environment)"]
    
    NativeLoader --> NativeMods["Native Mods\n(JYX2, SAMPLE, etc.)"]
    ManualLoader --> ManualMods["Manually Installed Mods"]
    SteamLoader --> SteamMods["Steam Workshop Mods"]
    
    MODRootConfig --> ModSettings["ModSetting Assets"]
```

Sources: [Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:41-53](), [Assets/Scripts/MOD/MODRootConfig.cs:12-53]()

## Mod Sources

Jyx2 supports mods from three main sources:

| Mod Source | Description | Availability |
|------------|-------------|--------------|
| Native Mods | Built-in mods that come with the game | All platforms |
| Manual Installation | Mods installed by manually placing files or importing via URL/ZIP | All platforms |
| Steam Workshop | Mods subscribed to via Steam Workshop | Steam platform only |

Each source is handled by a dedicated loader class that knows how to discover and load mods from that particular source.

Sources: [Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:41-53]()

## Mod Structure and Configuration

Each mod requires a `ModSetting.asset` file that defines its core properties and behavior settings. This Unity ScriptableObject contains essential information about the mod.

### Core Mod Settings

```mermaid
graph TD
    subgraph "MODRootConfig"
        ModId["ModId\n(Unique identifier)"]
        IsNativeMod["IsNativeMod\n(Built-in flag)"]
        ModName["ModName\n(Display name)"]
        Desc["Desc\n(Description)"]
        Author["Author\n(Creator information)"]
        ModRootDir["ModRootDir\n(Base path)"]
        Version["Version\n(Release version)"]
    end
    
    subgraph "Gameplay Settings"
        EnableSaveBigMapOnly["EnableSaveBigMapOnly\n(Save restrictions)"]
        EnableKickTeammateBigMapOnly["EnableKickTeammateBigMapOnly"]
        AutoBattleOnly["AutoBattleOnly\n(Battle mode restriction)"]
        BattleTimeScale["BattleTimeScale\n(Battle speed)"]
        ShowSkillNameInBattle["ShowSkillNameInBattle"]
        IsConsoleEnable["IsConsoleEnable\n(Debug console)"]
    end
    
    subgraph "Content Files"
        PreloadedLua["PreloadedLua\n(Scripts to preload)"]
        LuaFilePatten["LuaFilePatten\n(Script naming convention)"]
        CameraSettings["Camera offset settings"]
    end
    
    MODRootConfig[("MODRootConfig\nScriptableObject")] --> ModId
    MODRootConfig --> IsNativeMod
    MODRootConfig --> ModName
    MODRootConfig --> Desc
    MODRootConfig --> Author
    MODRootConfig --> ModRootDir
    MODRootConfig --> Version
    
    MODRootConfig --> EnableSaveBigMapOnly
    MODRootConfig --> EnableKickTeammateBigMapOnly
    MODRootConfig --> AutoBattleOnly
    MODRootConfig --> BattleTimeScale
    MODRootConfig --> ShowSkillNameInBattle
    MODRootConfig --> IsConsoleEnable
    
    MODRootConfig --> PreloadedLua
    MODRootConfig --> LuaFilePatten
    MODRootConfig --> CameraSettings
```

Sources: [Assets/Scripts/MOD/MODRootConfig.cs:17-78](), [Assets/Mods/SAMPLE/ModSetting.asset:15-110](), [Assets/Mods/JYX2/ModSetting.asset:15-115]()

### Mod Examples in the Codebase

The Jyx2 codebase includes several built-in mods that serve different purposes:

1. **JYX2** - The main game content mod for Jyx2 (金庸群侠传3D重制版)
2. **SAMPLE** - A demonstration mod named "渡城残魂传" showing the framework's capabilities
3. **xiastart_roguelike** - A roguelike gameplay demo mod for developers to reference

Each mod has its own `ModSetting.asset` that configures its specific behavior and properties.

Sources: [Assets/Mods/JYX2/ModSetting.asset:15-115](), [Assets/Mods/SAMPLE/ModSetting.asset:15-110](), [Assets/Mods/xiastart_roguelike/ModSetting.asset:15-121]()

## Mod UI System

The mod management system provides user interfaces for selecting, adding, and removing mods.

### Mod Selection Interface

The main interface for mod management is implemented in `ModPanelNew.cs`. This UI displays all available mods, allows selection, and provides options to add, remove, or launch mods.

```mermaid
sequenceDiagram
    participant User
    participant ModPanelNew as "ModPanelNew\n(Selection UI)"
    participant ModLoaders as "Mod Loaders"
    participant RuntimeEnv as "RuntimeEnvSetup"
    participant MainMenu as "Game Main Menu"
    
    User->>ModPanelNew: Open mod selection
    activate ModPanelNew
    ModPanelNew->>ModLoaders: DoRefresh()
    activate ModLoaders
    ModLoaders-->>ModPanelNew: Return available mods
    deactivate ModLoaders
    ModPanelNew-->>User: Display mod list and details
    
    User->>ModPanelNew: Select a mod
    ModPanelNew->>ModPanelNew: ShowModDetail(mod)
    ModPanelNew-->>User: Display mod information
    
    User->>ModPanelNew: Click Launch
    ModPanelNew->>RuntimeEnv: SetCurrentMod(mod)
    ModPanelNew->>MainMenu: Load main menu scene
    deactivate ModPanelNew
    
    Note over MainMenu: Game starts with selected mod
```

Sources: [Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:16-270](), [Assets/Prefabs/Jyx2UI/ModPanelNew.prefab:1-941]()

### Adding New Mods

The `AddModPanel` UI provides functionality for users to add mods from URLs or local ZIP files.

```mermaid
graph TD
    subgraph "AddModPanel Process"
        Start["User initiates mod addition"]
        InputSource["User provides URL or file path"]
        Validation["Validate URL/path"]
        
        subgraph "Remote URL Path"
            Download["Download mod package"]
            ProgressTracking["Track download progress"]
        end
        
        subgraph "Local File Path"
            LocalFile["Access local zip file"]
        end
        
        Extraction["Extract mod package"]
        Complete["Notify completion"]
        RefreshList["Refresh mod list"]
    end
    
    Start --> InputSource
    InputSource --> Validation
    
    Validation -->|Remote URL| Download
    Download --> ProgressTracking
    ProgressTracking --> Extraction
    
    Validation -->|Local file| LocalFile
    LocalFile --> Extraction
    
    Extraction --> Complete
    Complete --> RefreshList
```

Key features of the AddModPanel:
- Support for both HTTP/HTTPS URLs and local file paths
- Progress tracking for downloads with speed display
- Support for resumable downloads when possible
- Automatic extraction of mod packages

Sources: [Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs:19-444]()

## Mod Loading Process

The mod loading process involves discovering available mods, loading their configurations, and setting up the runtime environment.

```mermaid
sequenceDiagram
    participant ModPanelNew
    participant ModLoaders
    participant FileSystem
    participant RuntimeEnv
    
    ModPanelNew->>ModPanelNew: DoRefresh()
    
    loop For each mod loader
        ModPanelNew->>ModLoaders: LoadMods()
        ModLoaders->>FileSystem: Discover mods
        
        loop For each discovered mod
            ModLoaders->>FileSystem: Load mod configuration
            FileSystem-->>ModLoaders: Return ModSetting data
            ModLoaders->>ModLoaders: Create GameModBase instance
        end
        
        ModLoaders-->>ModPanelNew: Return mod list
    end
    
    ModPanelNew->>ModPanelNew: Update UI with mods
    
    Note over ModPanelNew,RuntimeEnv: When user launches a mod
    
    ModPanelNew->>RuntimeEnv: SetCurrentMod(selectedMod)
    RuntimeEnv->>RuntimeEnv: Initialize mod environment
    RuntimeEnv->>RuntimeEnv: Preload specified Lua scripts
```

Sources: [Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:194-222]()

## Lua Hotfixing System

One of the powerful features of the mod system is the ability to use Lua scripts to modify (hotfix) C# code without recompiling the game. This is achieved through XLua integration.

```mermaid
graph TD
    subgraph "Lua Hotfixing System"
        ModLua["Mod Lua Scripts"]
        PreloadedLua["Preloaded Lua Scripts"]
        HotfixConfig["HotfixConfigs.cs"]
        XLuaBridge["XLua Bridge"]
        GameCode["Game C# Code"]
    end
    
    ModLua -->|"require 'xlua.util'"| XLuaBridge
    PreloadedLua -->|"hotfix.lua"| XLuaBridge
    
    XLuaBridge -->|"util.hotfix_ex()"| GameCode
    HotfixConfig -->|"Marks classes for hotfixing"| GameCode
    
    GameCode --> Jyx2LuaBridge["Jyx2LuaBridge"]
    GameCode --> RoleInstance["RoleInstance"]
    GameCode --> UIComponents["UI Components"]
```

Example hotfix from `hotfix.lua`:
```lua
--修改Talk
util.hotfix_ex(CS.Jyx2.Jyx2LuaBridge, "Talk", function(a,b,c)
    print("lua hot fix 生效：CS.Jyx2.Jyx2LuaBridge.Talk called!") --打印调试信息
    CS.Jyx2.Jyx2LuaBridge.Talk(a,b,c)  --先执行原函数
end)
```

This system allows mods to:
- Modify existing game functionality
- Add new behaviors to existing methods
- Fix bugs without updating the base game
- Create custom gameplay experiences

Sources: [Assets/Mods/SAMPLE/Lua/hotfix.lua:1-74](), [Assets/Editor/HotfixConfig/HotfixConfigs.cs:1-61]()

## Managing Mods

### Adding Mods

Users can add mods through several methods:

1. **URL Import**: Enter a URL pointing to a ZIP file containing the mod
2. **Local File Import**: Select a local ZIP file containing the mod
3. **Steam Workshop**: Subscribe to mods via Steam Workshop (Steam platform only)
4. **Manual Installation**: Manually copy mod files to the mods directory

### Removing Mods

Mods can be removed through:

1. **UI Removal**: Select a manually installed mod and click Remove
2. **Steam Unsubscribe**: Unsubscribe from Steam Workshop mods
3. **Manual Deletion**: Delete mod files from the mods directory

### Mod Directories

The mod files are stored in different locations depending on the platform:

| Platform | Mod Directory |
|----------|---------------|
| Windows | `[Game Installation Path]/mods` |
| Android | `/storage/emulated/0/jynew/mods` |
| Other Platforms | `[Application.persistentDataPath]/mods` |
| Editor | `Application.streamingAssetsPath` |

Sources: [Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs:237-251]()

## Conclusion

The Mod Management system in Jyx2 provides a flexible framework for extending and modifying the game. It supports multiple mod sources, provides user-friendly interfaces for managing mods, and allows for powerful customization through Lua hotfixing.

For developers looking to create mods, understanding this system is essential as it defines how mods are discovered, loaded, and integrated into the game environment.

---

# Page: Mod Configuration

# Mod Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/Editor/HotfixConfig/HotfixConfigs.cs
- jyx2/Assets/Mods/JYX2/ModSetting.asset
- jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/SAMPLE/BuildSource/head/101.png
- jyx2/Assets/Mods/SAMPLE/BuildSource/head/60.png
- jyx2/Assets/Mods/SAMPLE/Lua/0.lua
- jyx2/Assets/Mods/SAMPLE/Lua/102.lua
- jyx2/Assets/Mods/SAMPLE/Lua/2.lua
- jyx2/Assets/Mods/SAMPLE/Lua/32.lua
- jyx2/Assets/Mods/SAMPLE/Lua/32.lua.meta
- jyx2/Assets/Mods/SAMPLE/Lua/33.lua
- jyx2/Assets/Mods/SAMPLE/Lua/33.lua.meta
- jyx2/Assets/Mods/SAMPLE/Lua/618.lua
- jyx2/Assets/Mods/SAMPLE/Lua/619.lua
- jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua
- jyx2/Assets/Mods/SAMPLE/MainMenuBg.prefab
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/00_Battle.unity
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/00_Battle/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle.meta
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle.unity
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle.unity.meta
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle/NavMesh.asset.meta
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/03_Battle.unity
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/04_Battle.unity
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/05_Battle.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/00_mochuanlinju.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/01_moqiaoshanzhuang.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/02_wanzhushuyuan.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/03_chaensi.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/04_zhongmingge.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/06_jiangjunfu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/07_yingsugu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/08_gezilou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/09_niutouling.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/09_niutouling/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/10_binhumaolu.unity
- jyx2/Assets/Mods/SAMPLE/ModSetting.asset
- jyx2/Assets/Mods/SAMPLE/Terrain/05_yilinlou.asset
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12/NavMesh.asset
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12/NavMesh.asset.meta
- jyx2/Assets/Mods/xiastart_roguelike/ModSetting.asset
- jyx2/Assets/Plugins/Android/AndroidManifest.xml
- jyx2/Assets/Plugins/Android/com.meta
- jyx2/Assets/Plugins/Android/com/unity3d.meta
- jyx2/Assets/Plugins/Android/com/unity3d/player.meta
- jyx2/Assets/Plugins/Android/com/unity3d/player/PrivacyActivity.java
- jyx2/Assets/Plugins/Android/com/unity3d/player/PrivacyActivity.java.meta
- jyx2/Assets/Resources/Font/font.ttf
- jyx2/Assets/Scripts/MOD/MODRootConfig.cs

</details>



## Overview

This document details the mod configuration system in the Jyx2 (金庸群侠传3D重制版) framework, focusing on how mods are defined and configured. Mod configuration serves as the central definition of what a mod contains, its behavior, and its integration with the game.

For information about mod installation and management, see [Mod Management](#4.1). For details on how mod assets are loaded, see [Asset Loading System](#4.3).

Sources: [jyx2/Assets/Scripts/MOD/MODRootConfig.cs:1-78]()

## MODRootConfig Core Concepts

The mod system in Jyx2 treats all playable content as mods, including the base game content. Each mod is defined by a `MODRootConfig` ScriptableObject which contains all configuration parameters that define a mod's behavior and content.

```mermaid
classDiagram
    class MODRootConfig {
        +string ModId
        +string ModName
        +string Desc
        +string Version
        +string Author
        +bool IsNativeMod
        +string ModRootDir
        +string LuaFilePatten
        +List~string~ PreloadedLua
        +bool EnableSaveBigMapOnly
        +bool AutoBattleOnly
        +float BattleTimeScale
        +List~StoryIdNameFix~ StoryIdNameFixes
        +GenerateConfigs()
        +CreateModInfo()
    }
    
    class GameModInfo {
        +string Id
        +string Name
        +string Author
        +string Version
        +string Desc
        +string CreateTime
        +string ClientVersion
    }
    
    MODRootConfig --> GameModInfo : Creates
```

The `MODRootConfig` serves as a comprehensive configuration hub that defines all aspects of a mod, from basic identification to gameplay settings and character information.

Sources: [jyx2/Assets/Scripts/MOD/MODRootConfig.cs:12-78]()

## Creating a Mod Configuration

Mod configurations are created as ScriptableObject assets in Unity. They can be created through the Unity editor menu:

```
金庸重制版/MOD/生成根配置文件
```

This creates a new `ModRootConfig` asset that can be configured in the Unity inspector.

```mermaid
graph TD
    A["Create ModRootConfig asset"] --> B["Set basic identification<br>(ModId, ModName, etc.)"]
    B --> C["Configure mod content<br>(ModRootDir, PreloadedLua)"]
    C --> D["Set gameplay settings<br>(BattleTimeScale, SaveSettings)"]
    D --> E["Add character name fixes<br>(StoryIdNameFixes)"]
    E --> F["Generate config tables<br>(GenerateConfigs)"]
```

Sources: [jyx2/Assets/Scripts/MOD/MODRootConfig.cs:17-17](), [jyx2/Assets/Scripts/MOD/MODRootConfig.cs:55-63]()

## Core Configuration Properties

### Identification and Metadata

Each mod must have the following identification properties:

| Property | Description | Example Value |
|----------|-------------|---------------|
| `ModId` | Globally unique identifier | `"SAMPLE"` or `"JYX2"` |
| `ModName` | Display name of the mod | `"渡城残魂传"` |
| `Desc` | Detailed description | *Long text describing the mod* |
| `Version` | Version string | `"1.0"` |
| `Author` | Creator of the mod | `"qige2016"` |
| `IsNativeMod` | Whether mod is shipped with game | `true` or `false` |

The `ModId` is particularly important as it must be unique across all mods. It's used throughout the system to identify and reference the mod.

Sources: [jyx2/Assets/Scripts/MOD/MODRootConfig.cs:20-27](), [jyx2/Assets/Mods/SAMPLE/ModSetting.asset:15-25]()

### Content Location and Structure

These properties define where mod content is located and how it's structured:

| Property | Description | Example Value |
|----------|-------------|---------------|
| `ModRootDir` | Root directory for the mod | `"Assets/Mods/SAMPLE"` |
| `LuaFilePatten` | Pattern for Lua file names | `"{0}"` or `"ka{0}"` |
| `PreloadedLua` | Lua files to load at startup | `["hotfix", "modentry"]` |

The `ModRootDir` points to the root directory where all mod content is stored. The `LuaFilePatten` defines how Lua script files are named, with `{0}` as a placeholder for the script number. `PreloadedLua` lists Lua scripts that should be loaded when the mod starts.

Sources: [jyx2/Assets/Scripts/MOD/MODRootConfig.cs:26-35](), [jyx2/Assets/Mods/SAMPLE/ModSetting.asset:27-32]()

## Gameplay Configuration Options

Mods can significantly alter gameplay behavior through various configuration options:

### Game Flow and Restrictions

| Property | Description | Default |
|----------|-------------|---------|
| `EnableSaveBigMapOnly` | Only allow saving on the big map | `true` |
| `EnableKickTeammateBigMapOnly` | Only allow team changes on the big map | `true` |
| `PlayerName` | Name of the player character | *varies* |

### Battle Settings

| Property | Description | Default |
|----------|-------------|---------|
| `AutoBattleOnly` | Force auto-battle mode | `false` |
| `BattleTimeScale` | Speed multiplier for battles | `1.0f` |
| `ShowSkillNameInBattle` | Show skill names during battle | `false` |
| `IsPlayUseItemAnimation` | Play animations for using items | `true` |

### Debug and Development

| Property | Description | Default |
|----------|-------------|---------|
| `IsConsoleEnable` | Enable the console | `true` |
| `ConsoleDisableDifficulty` | Difficulty levels where console is disabled | List of `Jyx2_GameDifficulty` |

These settings allow mod creators to tailor the gameplay experience to their specific needs, from creating a more streamlined experience with auto-battles to restricting saving to key locations.

Sources: [jyx2/Assets/Scripts/MOD/MODRootConfig.cs:35-44](), [jyx2/Assets/Mods/SAMPLE/ModSetting.asset:30-39]()

## Character and Story Configuration

### Character Name Fixes

The `StoryIdNameFixes` property is a list of ID-to-name mappings that correct character names for dialogue. This is used when character IDs don't strictly correspond to the correct names.

Each entry consists of:
- `Id`: Character ID number
- `Name`: The correct name to display

Example:
```
ID: 100, Name: "莫穿林"
ID: 101, Name: "四蛇儿"
```

### Camera Settings

| Property | Description | Default |
|----------|-------------|---------|
| `CameraOffsetNear` | Near camera position offset | `Vector3.zero` |
| `CameraOffsetFar` | Far camera position offset | `Vector3.zero` |

These settings allow customization of the camera position, with default values of zero indicating to use global settings.

Sources: [jyx2/Assets/Scripts/MOD/MODRootConfig.cs:46-52](), [jyx2/Assets/Mods/SAMPLE/ModSetting.asset:38-107]()

## Example Mod Configurations

The codebase includes several example mod configurations that demonstrate different approaches:

### SAMPLE Mod

The SAMPLE mod, "渡城残魂传", is a showcase mod demonstrating the framework's capabilities. It's configured as a native mod (shipped with the game) and includes:
- Custom story characters
- Preloaded "hotfix" Lua script
- Disabled save restrictions to improve the demo experience
- Console access on certain difficulty levels

### JYX2 Mod

The JYX2 mod, "金庸群侠传3D重制版", is the main game content. It:
- Uses the "ka{0}" Lua file pattern (traditional JYX2 format)
- Preloads the "modentry" Lua script
- Enables save restrictions for a more authentic experience
- Includes extensive character name fixes

### Roguelike Mod

The "xiastart_roguelike" mod, "无限肉鸽武侠DEMO", demonstrates how to create a different game experience:
- Forces auto-battle mode
- Increases battle speed (2x)
- Shows skill names during battle
- Disables the console completely
- Disables item use animations

These examples show how the mod configuration system can be used to create widely different gameplay experiences using the same base engine.

Sources: [jyx2/Assets/Mods/SAMPLE/ModSetting.asset:15-121](), [jyx2/Assets/Mods/JYX2/ModSetting.asset:15-116](), [jyx2/Assets/Mods/xiastart_roguelike/ModSetting.asset:15-122]()

## Mod Configuration Integration

The mod configuration connects several systems in the Jyx2 framework:

```mermaid
graph TD
    A["MODRootConfig"] --> B["Lua System"]
    A --> C["Game Maps"]
    A --> D["Asset Loading"]
    A --> E["Character System"]
    A --> F["Battle System"]
    A --> G["Game Settings"]
    
    B -->|"PreloadedLua"| B1["Hot Fix Scripts"]
    B -->|"LuaFilePatten"| B2["Game Scripts"]
    
    C -->|"ModRootDir"| C1["Unity Scenes"]
    
    E -->|"StoryIdNameFixes"| E1["Character Names"]
    E -->|"PlayerName"| E2["Player Character"]
    
    F -->|"BattleTimeScale"| F1["Battle Speed"]
    F -->|"AutoBattleOnly"| F2["Battle Mode"]
    F -->|"ShowSkillNameInBattle"| F3["Battle UI"]
    
    G -->|"EnableSaveBigMapOnly"| G1["Save System"]
    G -->|"IsConsoleEnable"| G2["Debug Console"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
```

### Config Generation

The `GenerateConfigs()` method exports Excel configuration files to Lua scripts:

```mermaid
graph LR
    A["Excel Config Files"] -->|"GenerateConfigs()"| B["Lua Config Tables"]
    B --> C["Game Runtime"]
```

This allows for data-driven configuration of game elements using a familiar spreadsheet format.

Sources: [jyx2/Assets/Scripts/MOD/MODRootConfig.cs:55-63]()

### Game Mod Info Creation

The `CreateModInfo()` method creates a `GameModInfo` object that contains the essential information about the mod for display in the mod selection UI and for tracking installed mods.

Sources: [jyx2/Assets/Scripts/MOD/MODRootConfig.cs:65-77]()

## Lua Hotfixing and Mods

Mods can include Lua scripts that modify game behavior through the hot-fixing system. The `PreloadedLua` setting specifies scripts to load at startup, which can then use XLua's hotfix capabilities to override C# behavior.

The `hotfix.lua` file in the SAMPLE mod demonstrates how this can be used to modify game functionality:

```lua
-- Modify UI behavior
util.hotfix_ex(CS.GameMainMenu, "OnCreate", function(self)
    print("lua hot fix 生效：CS.GameMainMenu.OnCreate called!")
    self:OnCreate()
end)
```

This capability allows mods to make substantial changes to game behavior without modifying the core C# code.

Sources: [jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua:1-74](), [jyx2/Assets/Editor/HotfixConfig/HotfixConfigs.cs:1-61]()

## Conclusion

The mod configuration system in Jyx2 provides a flexible framework for defining and customizing game content. It allows for extensive customization of gameplay, from minor adjustments to complete overhauls, all through a unified configuration system.

By properly configuring a `MODRootConfig` asset, mod creators can define how their mod integrates with the game, what content it includes, and how it alters the gameplay experience.

---

# Page: Asset Loading System

# Asset Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- jyx2/.gitignore
- jyx2/Assets/Editor/Jyx2MenuItems.cs.meta
- jyx2/Assets/Editor/Rotate_Terrain.cs.meta
- jyx2/Assets/Editor/SceneSwitcher.cs
- jyx2/Assets/Editor/SceneSwitcher.cs.meta
- jyx2/Assets/Editor/ToolbarExtender.meta
- jyx2/Assets/Editor/ToolbarExtender/ToolbarCallback.cs
- jyx2/Assets/Editor/ToolbarExtender/ToolbarCallback.cs.meta
- jyx2/Assets/Editor/ToolbarExtender/ToolbarExtender.cs
- jyx2/Assets/Editor/ToolbarExtender/ToolbarExtender.cs.meta
- jyx2/Assets/Resources/GlobalAssetConfig.asset
- jyx2/Assets/Scripts/ResourceManagement/ResLoader.cs

</details>



## Overview

The Asset Loading System is the central mechanism for loading game resources in Jyx2 (金庸群侠传3D重制版). It provides a unified interface for accessing assets from both the base game and mods, handling the complexity of asset resolution, particularly when multiple mods override the same resources. This system supports both synchronous and asynchronous loading methods, with different pathways for editor development and runtime builds.

For information about mod configuration and creation, see [Mod Configuration](#4.2).

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:15-21]()

## System Architecture

The Asset Loading System is designed with modularity and extensibility in mind, allowing for seamless integration of mod content alongside base game assets.

### Core Components Diagram

```mermaid
graph TD
    A["ResLoader"]
    B["Asset Mappings"]
    C["AssetBundle Cache"]
    D["Editor Asset Loading"]
    E["Runtime Asset Loading"]
    F["Mod System"]
    G["Game Systems"]
    
    A --- B
    A --- C
    A --- D
    A --- E
    F --> A
    A --> G
    
    subgraph "Asset Mappings"
        B1["_assetsMap Dictionary"]
        B2["_scenesMap Dictionary"]
    end
    
    subgraph "AssetBundle Cache"
        C1["_modAssets Dictionary"]
        C2["_modScenes Dictionary"]
    end
    
    B --- B1
    B --- B2
    C --- C1
    C --- C2
```

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:28-40]()

### Asset Resolution Process

```mermaid
sequenceDiagram
    participant G as Game System
    participant R as ResLoader
    participant M as Mod System
    participant A as AssetBundle
    
    G->>R: Request asset by path
    alt Editor Mode
        R->>R: Check mod paths in order (newest first)
        R->>R: Load from AssetDatabase
    else Runtime Mode
        R->>R: Lookup in _assetsMap
        R->>A: Request from correct AssetBundle
        A->>R: Return loaded asset
    end
    R->>G: Return asset to requester
    
    note over R: When a mod is launched
    M->>R: LaunchMod(mod)
    R->>M: Load AssetBundles
    R->>R: Register paths in _assetsMap/_scenesMap
```

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:133-202](), [Assets/Scripts/ResourceManagement/ResLoader.cs:90-121]()

## Core Data Structures

The Asset Loading System maintains several important data structures to track assets and their locations:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `_modAssets` | Dictionary<string, AssetBundle> | Caches AssetBundles for mod assets |
| `_modScenes` | Dictionary<string, AssetBundle> | Caches AssetBundles for mod scenes |
| `_assetsMap` | Dictionary<string, (string,string)> | Maps logical asset paths to (modId, actualPath) pairs |
| `_scenesMap` | Dictionary<string, (string,string)> | Maps logical scene paths to (modId, actualPath) pairs |
| `_modList` | List<string> | Tracks loaded mods in priority order |

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:28-40]()

## Key Processes

### Initialization

The initialization process prepares the Asset Loading System by clearing any previous state and loading the base game assets:

1. Unload any previously loaded AssetBundles
2. Clear all dictionaries and caches
3. Unload unused Unity assets
4. In editor: Setup is minimal as assets are loaded directly
5. In runtime: Load the base assets bundle and map its contents

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:52-87]()

### Mod Asset Registration

When a mod is launched, its assets are registered with the system:

```mermaid
graph TD
    A["LaunchMod(GameModBase mod)"]
    B["Get mod ID"]
    C{"Is Editor Mod?"}
    D["Add to _modList"]
    E["Load Mod AssetBundles"]
    F["Store in _modAssets/_modScenes"]
    G["Map asset paths in _assetsMap/_scenesMap"]
    
    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| E
    E --> F
    F --> G
    
    subgraph "Path Mapping Example"
        H["'assets/mods/modid/texture.png'"]
        I["maps to"]
        J["'assets/texture.png'"]
    end
```

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:90-121]()

### Asset Loading

The system provides both synchronous and asynchronous methods for loading assets:

1. **Asynchronous** (`LoadAsset<T>`, `LoadAssets<T>`, `LoadScene`):
   - Returns a UniTask for awaitable asset loading
   - Supports loading collections of assets with a common prefix

2. **Synchronous** (`LoadAssetSync<T>`):
   - Immediately returns the requested asset
   - Used when async operation is not possible

The appropriate loading path depends on whether the code is running in the Unity Editor or a built game:

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:140-231]()

## Editor vs Runtime Mode

The Asset Loading System has different behaviors depending on whether it's running in the Unity Editor or a built game:

| Feature | Editor Mode | Runtime Mode |
|---------|-------------|--------------|
| Asset Source | Direct from project files | AssetBundles |
| Path Resolution | Checks multiple mod folders in order | Uses pre-built mapping dictionaries |
| Mod Layering | Uses filesystem overlay approach | Uses pre-computed AssetBundle mappings |
| Performance | Slower but more flexible for development | Optimized for runtime performance |
| API | Uses Unity's AssetDatabase | Uses AssetBundle API |

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:233-337]()

## Integration with Other Systems

```mermaid
graph TD
    RL["ResLoader"]
    MS["Mod System"]
    UI["UI System"]
    GS["Game State"]
    TS["Terrain System"]
    BS["Battle System"]
    PS["Player System"]
    
    MS -->|"LaunchMod()"| RL
    RL -->|"LoadAsset()"| UI
    RL -->|"LoadAsset()"| GS
    RL -->|"LoadAsset()"| TS
    RL -->|"LoadAsset()"| BS
    RL -->|"LoadAsset()"| PS
    RL -->|"LoadScene()"| GS
    
    subgraph "Usage Examples"
        UI1["Loading UI Prefabs"]
        GS1["Loading Character Models"]
        TS1["Loading Terrain Textures"]
        BS1["Loading Battle Effects"]
    end
```

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:20-21](), [Assets/Resources/GlobalAssetConfig.asset:15-54]()

## API Reference

### Key Methods

| Method | Purpose | Signature |
|--------|---------|-----------|
| `Init()` | Initialize the asset loading system | `static async UniTask Init()` |
| `LaunchMod()` | Register a mod's assets | `static async UniTask LaunchMod(GameModBase mod)` |
| `LoadAsset<T>()` | Asynchronously load an asset | `static async UniTask<T> LoadAsset<T>(string uri) where T : Object` |
| `LoadAssets<T>()` | Load multiple assets with common prefix | `static async UniTask<List<T>> LoadAssets<T>(string prefix) where T : Object` |
| `LoadAssetSync<T>()` | Synchronously load an asset | `static T LoadAssetSync<T>(string uri) where T : Object` |
| `LoadScene()` | Load a scene | `static async UniTask LoadScene(string path)` |

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:52-231]()

## Usage Considerations

1. **Asset Path Normalization**: All paths are normalized to lowercase and prefixed with "assets/" if not already.

2. **Mod Priority**: When multiple mods provide the same asset, the most recently loaded mod takes precedence.

3. **Editor Integration**: The system automatically detects when running in editor and uses direct asset loading instead of AssetBundles (unless forced via `UseAbInEditor`).

4. **Performance**: For critical gameplay elements, prefer synchronous loading to avoid hitches. For non-critical elements, use asynchronous loading to prevent frame drops.

Sources: [Assets/Scripts/ResourceManagement/ResLoader.cs:25-26](), [Assets/Scripts/ResourceManagement/ResLoader.cs:202-210]()

---

# Page: Battle System

# Battle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/0_MODLoaderScene.unity
- jyx2/Assets/3DScene/Model/Common/Buildings/House/House_11.prefab
- jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/RangeLogic.lua
- jyx2/Assets/LuaScripts/Jyx2Configs/Jyx2ConfigMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Utils.lua
- jyx2/Assets/LuaScripts/testLua.lua
- [jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset](jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset)
- jyx2/Assets/Prefabs/Jyx2ItemUI.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab.meta
- jyx2/Assets/Prefabs/StorySelectionItem.prefab
- jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs
- jyx2/Assets/Scripts/GameSave/SkillInstance.cs
- jyx2/Assets/Scripts/LuaCore/Coroutine_Runner.cs
- jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs
- jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs
- jyx2/Assets/Scripts/UI/LoadingPanel.cs
- jyx2/Assets/Scripts/UI/SelectRolePanel.cs
- jyx2/Assets/XLua/Src/LuaFunction.cs
- jyx2/CreateTeamDebug.txt
- jyx2/ProjectSettings/DynamicsManager.asset

</details>



The Jyx2 Battle System is a turn-based combat system that manages character combat encounters, movement on a grid-based battlefield, skill execution, and AI decision-making. This document details the architecture, components, and mechanics of the battle system.

## 1. Battle System Architecture

The battle system consists of both C# and Lua components. C# handles the core game engine functionality, battle grid visualization, and integration with Unity, while Lua manages the battle logic, AI, damage calculations, and skill effects.

```mermaid
graph TB
    subgraph "Battle System Components"
        BattleManager["BattleManager (C#)"] --> BattleModel["Battle Model"]
        BattleManager --> BattleboxManager["Battlebox Manager (Grid System)"]
        BattleManager <--> LuaBridge["Lua-C# Bridge"]
        
        LuaBridge <--> BattleMgr["Battle Manager (Lua)"]
        BattleMgr --> AIManager["AI Manager"]
        BattleMgr --> DamageCalculator["Damage Calculator"]
        BattleMgr --> RangeLogic["Range Logic"]
        
        BattleManager --> BattleUI["Battle UI"]
        
        subgraph "Battle Data"
            BattleModel --> AliveRoles["Character States"]
            BattleModel --> SkillInstances["Skill Instances"]
            BattleModel --> BattleConfig["Battle Configuration"]
        end
    end
```

Sources:
- [jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/BattleMgr.lua]()
- [jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs]()
- [jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs]()

## 2. Lua-C# Bridge for Battle System

The battle system uses a bridge between Lua and C# to enable game designers to script battle behaviors while leveraging Unity's rendering capabilities. This bridge is crucial for transferring data between the two languages.

```mermaid
sequenceDiagram
    participant CSharp as "C# Code"
    participant Bridge as "Jyx2LuaBridge"
    participant Lua as "Lua Battle Scripts"
    
    CSharp->>Bridge: Initialize Battle
    Bridge->>Lua: Load Battle Configuration
    
    loop Each Turn
        CSharp->>Bridge: Process Turn
        Bridge->>Lua: GetAIResult() for NPCs
        Lua->>Lua: Calculate optimal move
        Lua-->>Bridge: Return AI decision
        Bridge-->>CSharp: Execute AI move
        
        CSharp->>Bridge: Process player action
        Bridge->>Lua: Calculate damage/effects
        Lua->>Lua: Execute DamageCaculator
        Lua-->>Bridge: Return results
        Bridge-->>CSharp: Update game state
    end
    
    CSharp->>Bridge: End Battle
    Bridge->>Lua: Cleanup
```

Sources:
- [jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs]()
- [jyx2/Assets/LuaScripts/Jyx2Utils.lua]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua]()

## 3. Battle Configuration

The battle system uses a configuration-driven approach where battles are defined with various parameters.

```mermaid
classDiagram
    class LBattleConfig {
        +int Id
        +string Name
        +string MapScene
        +int Exp
        +int Music
        +List~int~ TeamMates
        +List~int~ AutoTeamMates
        +List~int~ Enemies
        +List~RoleInstance~ DynamicTeammate
        +List~RoleInstance~ DynamicEnemies
    }
    
    class CsBattleConfig {
        +int Id
        +string Name
        +string MapScene
        +int Exp
        +int Music
        +List~int~ TeamMates
        +List~int~ AutoTeamMates
        +List~int~ Enemies
        +List~RoleInstance~ DynamicTeammate
        +List~RoleInstance~ DynamicEnemies
        +void InitForDynamicData()
    }
    
    LBattleConfig <|-- CsBattleConfig
```

Sources:
- [jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:22-42]()
- [jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:47-99]()

## 4. Battle Grid System

The battle takes place on a grid-based system managed by the BattleboxManager. Each grid cell can contain a character and determines movement and attack ranges.

```mermaid
graph TB
    BattleboxManager["BattleboxManager"] --> BattleBlockData["BattleBlockData (Grid Cells)"]
    BattleboxManager --> RangeCalculation["Range Calculation"]
    
    RangeCalculation --> MovementRange["Movement Range"]
    RangeCalculation --> AttackRange["Attack Range"]
    RangeCalculation --> SkillRange["Skill Range"]
    
    BattleBlockData --> Position["Position (X,Y)"]
    BattleBlockData --> Accessibility["Accessibility"]
    BattleBlockData --> Occupant["Character Occupant"]
```

The grid system supports different types of skill coverage patterns:

| Coverage Type | Description | Usage |
|---------------|-------------|-------|
| POINT | Single target at specific point | Direct attacks |
| LINE | Linear attack in one direction | Piercing attacks |
| CROSS | Cross-shaped attack pattern | Area attacks |
| RECT | Rectangular area attack | Wide area attacks |
| RHOMBUS | Diamond-shaped area attack | Special attacks |

Sources:
- [jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/RangeLogic.lua:10-26]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua:13-19]()

## 5. AI Decision Making

The AI system determines the optimal actions for non-player characters during battle. It evaluates potential moves based on scoring different actions.

```mermaid
flowchart TD
    AIInit["AI Initialization"] --> RefreshRolePos["Refresh Role Positions"]
    RefreshRolePos --> ActionDecision["Action Decision"]
    
    ActionDecision --> EvaluateItems["Evaluate Items"]
    ActionDecision --> EvaluateSkills["Evaluate Skills"]
    ActionDecision --> EvaluateMovement["Evaluate Movement"]
    
    EvaluateItems --> ItemScore["Calculate Item Usage Score"]
    EvaluateSkills --> SkillScore["Calculate Skill Usage Score"]
    EvaluateMovement --> MovementScore["Calculate Movement Score"]
    
    ItemScore --> BestAction["Select Highest Scoring Action"]
    SkillScore --> BestAction
    MovementScore --> BestAction
    
    BestAction --> ExecuteAction["Return AI Result"]
```

The AI decision-making process in `AIManager.lua` follows these steps:

1. Get available actions (items, skills, movement)
2. Calculate a score for each possible action
3. Choose the action with the highest score
4. If no good action is found, move toward the nearest enemy or rest

Sources:
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:74-290]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:292-323]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:325-379]()

## 6. Damage Calculation

Damage calculation is a critical component of the battle system, handling how attacks, skills, and items affect characters.

```mermaid
flowchart TD
    DamageCalculation["Damage Calculation"] --> DamageType["Determine Damage Type"]
    
    DamageType --> NormalAttack["Normal Attack"]
    DamageType --> AbsorbEnergy["Absorb Energy"]
    DamageType --> UsePoison["Use Poison"]
    DamageType --> Detoxification["Detoxification"]
    DamageType --> Medicine["Medicine"]
    DamageType --> HiddenWeapon["Hidden Weapon"]
    
    NormalAttack --> CalculateAttackPower["Calculate Attack Power"]
    CalculateAttackPower --> CalculateDefense["Calculate Defense"]
    CalculateDefense --> CalculateDistance["Apply Distance Modifier"]
    CalculateDistance --> FinalDamage["Calculate Final Damage"]
    
    FinalDamage --> ApplyStatus["Apply Status Effects"]
    ApplyStatus --> ReturnResult["Return Result"]
```

The damage calculation system in `DamageCaculator.lua` supports several types of actions:

| Damage Type | ID | Description |
|-------------|------|-------------|
| Normal Attack | 0 | Standard damage based on attacker's and defender's stats |
| Absorb Energy | 1 | Steals internal energy (Mp) from target |
| Use Poison | 2 | Applies poison status to target |
| Detoxification | 3 | Removes poison from target |
| Medicine | 4 | Heals target |
| Hidden Weapon | 5 | Special ranged attacks with items |

Sources:
- [jyx2/Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua:149-284]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua:30-97]()

## 7. Skills System

Skills are the primary means of attack in the battle system. Each skill has properties like damage type, range, and effects.

```mermaid
classDiagram
    class SkillInstance {
        +int Key
        +int Level
        +LSkillConfig Data
        +List~LSkillLevel~ LevelInfo
        +string Name
        +int GetLevel()
        +LSkillLevel GetSkillLevelInfo()
        +LSkillConfig GetSkill()
        +SkillCoverType CoverType
        +int CastSize
        +int CoverSize
    }
    
    class LSkillConfig {
        +int Id
        +string Name
        +int DamageType
        +int SkillCoverType
        +int MpCost
        +int Poison
        +List~LSkillLevel~ Levels
        +string DisplayFileName
    }
    
    class LSkillLevel {
        +int Attack
        +int SelectRange
        +int AttackRange
        +int AddMp
        +int KillMp
    }
    
    SkillInstance "1" -- "1" LSkillConfig : references
    LSkillConfig "1" -- "n" LSkillLevel : contains
```

Sources:
- [jyx2/Assets/Scripts/GameSave/SkillInstance.cs:22-206]()
- [jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:294-313]()

## 8. Battle Flow

The battle system follows a turn-based flow where each character gets to act according to an initiative order.

```mermaid
stateDiagram-v2
    [*] --> BattleInitialization
    
    BattleInitialization --> TurnStart: Initialize characters, grid, and UI
    
    TurnStart --> PlayerTurn: Player character
    TurnStart --> AITurn: NPC character
    
    PlayerTurn --> ActionSelection: Player selects action
    ActionSelection --> MovementPhase: Movement selected
    ActionSelection --> SkillPhase: Skill selected
    ActionSelection --> ItemPhase: Item selected
    ActionSelection --> RestPhase: Rest selected
    
    AITurn --> AIDecision: AI calculates best move
    AIDecision --> MovementPhase: Movement selected
    AIDecision --> SkillPhase: Skill selected
    AIDecision --> ItemPhase: Item selected
    AIDecision --> RestPhase: Rest selected
    
    MovementPhase --> ActionPhase: After movement
    SkillPhase --> ActionPhase: Execute skill
    ItemPhase --> ActionPhase: Use item
    RestPhase --> TurnEnd: Rest to recover
    
    ActionPhase --> DamageCalculation: If attack
    ActionPhase --> EffectApplication: If skill/item
    
    DamageCalculation --> ResultDisplay
    EffectApplication --> ResultDisplay
    
    ResultDisplay --> TurnEnd
    
    TurnEnd --> BattleEnd: If battle concluded
    TurnEnd --> TurnStart: If battle continues
    
    BattleEnd --> [*]
```

Sources:
- [jyx2/Assets/LuaScripts/Jyx2Battle/BattleMgr.lua:13-21]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:74-290]()

## 9. Battle UI Integration

The battle UI provides visual feedback to the player about the battle state and allows for interaction.

The main components of the battle UI include:
- Character selection panels
- Action selection interface
- Skill targeting indicators
- Damage display
- Movement range visualization
- Turn order display

These UI elements communicate with the battle system through the C# code, which then communicates with the Lua battle logic.

Sources:
- [jyx2/Assets/Scripts/UI/SelectRolePanel.cs]()
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab]()
- [jyx2/Assets/Prefabs/StorySelectionItem.prefab]()

## 10. Technical Implementation Details

### Lua-C# Communication

The battle system heavily relies on communication between Lua scripts and C# code:

1. C# code exposes functionality to Lua via `Jyx2LuaBridge`
2. Lua scripts call these functions to affect the game state
3. Lua scripts implement battle logic, AI decisions, and damage calculations
4. C# code reads results from Lua to update the UI and game state

```mermaid
graph TD
    subgraph "C# Layer"
        LuaExecutor["LuaExecutor"] --> ExecuteLuaAsync["ExecuteLuaAsync()"]
        ExecuteLuaAsync --> CallLua["CallLua()"]
        
        BattleManager["BattleManager"] --> SkillInstance["SkillInstance"]
        BattleManager --> BattleboxManager["BattleboxManager"]
    end
    
    subgraph "Lua Layer"
        LuaConfigMgr["Jyx2ConfigMgr"] --> BattleConfigs["Battle Configs"]
        BattleMgr["BattleMgr"] --> AIManager["AIManager"]
        BattleMgr --> DamageCaculator["DamageCaculator"]
        BattleMgr --> RangeLogic["RangeLogic"]
    end
    
    LuaExecutor <--> LuaConfigMgr
    BattleManager <--> BattleMgr
```

Sources:
- [jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs:56-103]()
- [jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:526-597]()
- [jyx2/Assets/LuaScripts/Jyx2Utils.lua:36-52]()

### Skill Cover Types Implementation

The battle system defines several skill cover types that determine the area affected by a skill:

```
SkillCoverType = {
    POINT = 0,    // Single target at a specific point
    LINE = 1,     // Linear attack in one direction
    CROSS = 2,    // Cross-shaped attack pattern
    RECT = 3,     // Rectangular area attack
    RHOMBUS = 4,  // Diamond-shaped area attack
    INVALID = -1  // Invalid cover type
}
```

The implementation of these cover types is in `RangeLogic.lua` and `SkillInstance.cs`, which calculate the affected grid cells based on the skill's cover type and range parameters.

Sources:
- [jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua:13-19]()
- [jyx2/Assets/Scripts/GameSave/SkillInstance.cs:144-191]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:441-520]()

## Conclusion

The Jyx2 Battle System is a complex, modular system that combines C# and Lua components to create a turn-based combat experience. The system manages battle grid, character actions, AI decision-making, and damage calculations through a well-defined architecture that separates concerns between the two programming languages.

---

# Page: Battle Grid Management

# Battle Grid Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/0_MODLoaderScene.unity
- jyx2/Assets/3DScene/Model/Common/Buildings/House/House_11.prefab
- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/xiastart_roguelike/Lua/init.lua
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12.unity
- jyx2/Assets/Mods/xiastart_roguelike/Maps/GameMaps/0_wumingshangu.unity
- [jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset](jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset)
- jyx2/Assets/Prefabs/Jyx2ItemUI.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab.meta
- jyx2/Assets/Prefabs/StorySelectionItem.prefab
- jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs
- jyx2/Assets/Scripts/UI/LoadingPanel.cs
- jyx2/Assets/Scripts/UI/SelectRolePanel.cs
- jyx2/ProjectSettings/DynamicsManager.asset

</details>



The Battle Grid Management system is responsible for creating, maintaining, and validating the grid-based environment where combat takes place in the Jyx2 game. This subsystem handles the spatial layout of battles, determines valid positioning for characters, and supports pathfinding during combat encounters.

For information about AI decision-making in battles, see [AI and Decision Making](#5.2). For details on skill effects and mechanics, see [Skills and Effects](#5.3).

## Overview and Core Components

The Battle Grid Management system creates a grid of blocks (cells) that define where characters can stand and move during battle. It manages both the data representation and visual display of this grid.

```mermaid
graph TD
    subgraph "Battle Grid Management"
        BBManager["BattleboxManager"]
        BBDataset["BattleboxDataset"]
        BBData["BattleBlockData"]
        VFX["Grid Visualization"]
    end
    
    subgraph "Battle System"
        BattleSystem["Battle System Core"]
        AIManager["AI System"]
        MovementSystem["Character Movement"]
    end
    
    BBManager --> BBDataset
    BBDataset --> BBData
    BBManager --> VFX
    
    BattleSystem --> BBManager
    AIManager --> BBManager
    BBManager --> MovementSystem
```

Sources: [jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs]()

### Key Responsibilities

The Battle Grid Management system is responsible for:

1. **Grid Generation**: Creating a grid of battle blocks based on the terrain/map
2. **Initialization**: Loading and initializing the grid from serialized data
3. **Validation**: Determining valid positions for character movement and actions
4. **Pathfinding**: Supporting movement planning on the grid
5. **Visualization**: Displaying the grid during battle

## Data Model

The data model consists of several key components that define the battle grid structure:

```mermaid
classDiagram
    class BattleboxManager {
        -BattleboxDataset m_Dataset
        -List~BattleBlockData~ _battleBlocks
        +Init()
        +CreateDataset()
        +CheckSize()
        +InitFromData()
        +SaveToData()
        +IsValidBlock(pos)
        +GetNearestBlock(pos)
        +GetRandomValidPosition()
    }
    
    class BattleboxDataset {
        +float BoxLength
        +float BoxWidth
        +float MinX
        +float MinY
        +int XCount
        +int YCount
        +Dictionary~Vector2Int, BattleBlockData~ Blocks
        +GetCount()
        +GetValidCount()
    }
    
    class BattleBlockData {
        +Vector2Int Index
        +Vector3 Position
        +bool Valid
        +float Height
    }
    
    BattleboxManager --> BattleboxDataset : contains
    BattleboxDataset --> BattleBlockData : contains many
```

Sources: [jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs]()

### BattleboxManager

The `BattleboxManager` is the central component that handles all operations related to the battle grid. It maintains references to the dataset, provides methods for initialization and validation, and interfaces with other systems that need to interact with the battle grid.

### BattleboxDataset

The `BattleboxDataset` stores all grid data, including dimensions and block information. It uses a dictionary to map 2D grid coordinates to block data, making lookups efficient.

Key properties include:
- Box dimensions (BoxLength, BoxWidth)
- Grid origin position (MinX, MinY)
- Grid size (XCount, YCount)
- Collection of battle blocks

### BattleBlockData

The `BattleBlockData` class represents a single cell in the battle grid. Each block has:
- An index (grid coordinates)
- A world position
- A validity flag (whether a character can occupy this block)
- A height value (determining the Y-coordinate)

## Grid Generation and Initialization

The battle grid generation process involves several steps to create a usable grid from the scene's terrain:

```mermaid
flowchart TD
    A["BattleboxManager.Init()"] --> B{"Is Dataset\nLoaded?"}
    B -->|"No"| C["InitFromData()"]
    C -->|"Success"| D{"Check Size"}
    C -->|"Failure"| E["CreateDataset()"]
    B -->|"Yes"| D
    D -->|"Mismatch"| E
    D -->|"Match"| F["Grid Ready"]
    E --> F
    
    G["CreateDataset()"] --> H["Calculate Bounds"]
    H --> I["Generate Grid Points"]
    I --> J["Check Valid Positions"]
    J --> K["Create BattleBlockData"]
    K --> L["Generate Dataset"]
```

Sources: [jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs]()

### Initialization Process

1. The manager attempts to load data from the serialized string (`m_BattleboxSerializedData`)
2. If loading fails or the data doesn't match the current scene, a new dataset is created
3. When creating a new dataset:
   - Collider bounds are calculated to determine the grid area
   - Grid points are generated based on the block length (`BattleboxDataset.BlockLength`)
   - Each point is checked for validity (whether it's inside the battle area)
   - Valid blocks are added to the dataset

### Serialization

The grid data is serialized to a Base64 string for storage, which allows the grid configuration to be saved efficiently. This serialization is handled by:

```csharp
public void SaveToData()
{
    byte[] bs;
    using (var memory = new MemoryStream())
    {
        Serializer.Serialize(memory, m_Dataset);
        bs = memory.toArray();
    }
    
    m_BattleboxSerializedData = Convert.ToBase64String(bs);
}
```

## Grid Validation and Pathfinding

The Battle Grid Management system includes methods for determining valid positions on the grid and finding paths between positions.

### Position Validation

The system uses several methods to validate positions:

- `IsValidBlock(Vector3 pos)`: Checks if a world position corresponds to a valid block
- `GetNearestBlock(Vector3 pos)`: Finds the nearest valid block to a given position
- `ColliderContain(Vector3 pos)`: Determines if a position is within the battle area colliders

### Pathfinding

Pathfinding on the grid is handled by calculating paths between blocks:

```mermaid
flowchart LR
    A["Source Block"] --> B["Find Adjacent\nValid Blocks"]
    B --> C["Calculate\nPath Cost"]
    C --> D{"Is Target\nReachable?"}
    D -->|"Yes"| E["Return Path"]
    D -->|"No"| F["Return Null"]
```

The pathfinding algorithm considers:
- Block validity (can a character stand there)
- Movement costs (different terrain might have different costs)
- Distance (prioritizing shorter paths)

## Integration with Battle Systems

The Battle Grid Management system interacts with several other battle-related systems:

| System | Interaction |
|--------|-------------|
| Character Movement | Provides valid positions and paths for movement |
| AI Decision Making | Supplies spatial information for tactical decisions |
| Skills and Effects | Defines areas of effect for skills |
| Battle UI | Enables visual feedback for movement and targeting |

### Example Usage in Battle

During a battle:

1. When a character needs to move, the system:
   - Highlights valid movement destinations
   - Calculates a path when the player selects a destination
   - Validates the final position

2. When targeting abilities or attacks:
   - Determines valid targets based on grid positions
   - Calculates areas of effect for area abilities
   - Provides visual feedback on the grid

## Technical Implementation Details

### Grid Creation and Performance Considerations

The battle grid is created with performance in mind:

- Uses a dictionary-based lookup for grid positions
- Only creates blocks for valid positions
- Caches collider data to minimize physics operations
- Employs spatial optimization for pathfinding

### Visualization Elements

The grid visualization uses Unity's decal system to show:

- Valid movement areas (with configurable color and transparency)
- Selected paths
- Targeted areas

The system controls the visual elements through:

```csharp
// Controls the transparency of battle grid decals
public const float BATTLEBLOCK_DECAL_ALPHA = 0.4f;

// Color for invalid positions
public Color m_InvalidColor = new Color(1,1,1,0.2f);
```

Sources: [jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs]()

## Integration Examples

### Roguelike Battle Integration

The roguelike mod in the codebase demonstrates how the Battle Grid Management system is used:

```lua
-- Generate a dynamic battle with random parameters
function NextBattle()
    -- Create a battle configuration
    local battleConfig = CS.Jyx2.CsBattleConfig()
    
    -- Set random battle map (which will use different grid configurations)
    battleConfig.MapScene = "Jyx2Battle_" .. math.random(0,25)
    
    -- Configure team positions and enemies
    battleConfig.TeamMates = {0}
    battleConfig.Enemies = {}
    
    -- Generate enemies to place on the grid
    GenerateEnemies(level, battleConfig)
    
    -- Start battle with this configuration
    TryBattleWithConfig(battleConfig)
end
```

Sources: [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua]()

## Summary

The Battle Grid Management system provides the spatial foundation for the Jyx2 battle system. It handles grid generation, validation, and pathfinding, enabling tactical positioning and movement during combat. The system is designed to be performant and flexible, supporting both scripted battles and dynamically generated encounters.

---

# Page: AI and Decision Making

# AI and Decision Making

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/RangeLogic.lua
- jyx2/Assets/LuaScripts/Jyx2Configs/Jyx2ConfigMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Utils.lua
- jyx2/Assets/LuaScripts/testLua.lua
- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/xiastart_roguelike/Lua/init.lua
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12.unity
- jyx2/Assets/Mods/xiastart_roguelike/Maps/GameMaps/0_wumingshangu.unity
- jyx2/Assets/Scripts/GameSave/SkillInstance.cs
- jyx2/Assets/Scripts/LuaCore/Coroutine_Runner.cs
- jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs
- jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs
- jyx2/Assets/XLua/Src/LuaFunction.cs
- jyx2/CreateTeamDebug.txt

</details>



## Overview

This document details the AI system used for enemy decision-making in battle encounters within the Jyx2 (金庸群侠传3D重制版) project. The AI system determines how non-player characters select actions, evaluate skill usage, manage items, and navigate the battlefield. For battle grid management details, see [Battle Grid Management](#5.1), and for skill implementation details, see [Skills and Effects](#5.3).

Sources: [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:10-14]()

## Core AI Architecture

The AI decision-making system is predominantly implemented in Lua with C# integration through the Lua-C# bridge. The system follows a utility-based approach, where each possible action is assigned a score, and the AI selects the action with the highest utility score.

```mermaid
graph TD
    subgraph "AI Decision Pipeline"
        GetAIResult["GetAIResult()"] --> EvaluateItems["Evaluate Items"]
        EvaluateItems --> EvaluateSkills["Evaluate Skills"]
        EvaluateSkills --> MoveToEnemy["Move Toward Enemy"]
        MoveToEnemy --> Rest["Rest if Nothing Better"]
        
        EvaluateItems --> |"If good item found"| UseItem["Use Item"]
        EvaluateSkills --> |"If good skill found"| UseSkill["Use Skill"]
        MoveToEnemy --> |"If enemy in range"| MovePosition["Move to Position"]
    end

    subgraph "Core AI Components"
        AIManager["AIManager"] --> RangeLogic["RangeLogic"]
        AIManager --> DamageCalculator["DamageCaculator"]
        AIManager --> BattleModel["BattleModel"]
    end

    GetAIResult --- AIManager
```

Sources: 
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:74-290]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua:10-25]()

## AI Manager Initialization

The AI Manager is initialized at the start of each battle and deinitialized at the end. During initialization, it sets up important references to the damage calculator, range logic system, and battle model.

```mermaid
sequenceDiagram
    participant BattleMgr as "BattleMgr"
    participant AIManager as "AIManager"
    participant RangeLogic as "RangeLogic"
    participant BattleModel as "BattleModel"
    
    BattleMgr->>AIManager: OnBattleStart()
    AIManager->>AIManager: Init()
    AIManager->>RangeLogic: Init()
    AIManager->>BattleModel: GetModel()
    BattleModel-->>AIManager: Return battle state
    
    Note over AIManager: Store alive roles reference
    Note over AIManager: Initialize random seed
    
    BattleMgr->>AIManager: OnBattleEnd()
    AIManager->>AIManager: DeInit()
    AIManager->>RangeLogic: DeInit()
```

Sources: 
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:36-72]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/BattleMgr.lua:13-21]()

## Decision-Making Process

The core AI decision-making happens in the `GetAIResult` function, which uses a priority-based approach:

1. **Item Evaluation**: Check if useful items can be used (healing, poison curing, etc.)
2. **Skill Evaluation**: Evaluate the effectiveness of all available skills
3. **Movement Strategy**: If no actions are selected, move toward the nearest enemy
4. **Fallback**: If no beneficial actions are found, rest in place

Each decision is made by calculating a utility score, allowing the AI to prioritize actions that provide the most benefit.

### Item Usage Logic

```mermaid
flowchart TD
    Start["Start item evaluation"] --> CheckItems["Check available items"]
    CheckItems --> CheckTypeHeal["Is HP low?"]
    CheckTypeHeal --> |"Yes"| ScoreHealingItem["Score healing items"]
    
    CheckItems --> CheckTypeMP["Is MP low?"]
    CheckTypeMP --> |"Yes"| ScoreMANAItem["Score mana items"]
    
    CheckItems --> CheckTypePoison["Is poison high?"]
    CheckTypePoison --> |"Yes"| ScoreDetoxItem["Score detox items"]
    
    ScoreHealingItem --> CompareScores["Compare item scores"]
    ScoreMANAItem --> CompareScores
    ScoreDetoxItem --> CompareScores
    
    CompareScores --> SelectBestItem["Select item with highest score"]
    SelectBestItem --> End["End item evaluation"]
```

Sources: 
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:94-208]()

### Skill Evaluation Process

The AI evaluates skills by considering:

1. **Skill effectiveness**: Damage output, healing potential, etc.
2. **Target positioning**: Optimal targeting to affect most enemies/allies
3. **Resource costs**: MP usage vs. benefit
4. **Distance factors**: Skills have different effectiveness at various ranges

```mermaid
flowchart TD
    Start["Start skill evaluation"] --> GetSkills["Get available skills"]
    GetSkills --> EvaluateRange["Evaluate skill ranges"]
    EvaluateRange --> FindTargetPos["Find optimal cast position"]
    FindTargetPos --> CalculateScore["Calculate skill utility score"]
    CalculateScore --> SkillType{"Skill type?"}
    
    SkillType --> |"Damage"| ScoreDamage["Score based on damage potential"]
    SkillType --> |"Healing"| ScoreHealing["Score based on healing potential"] 
    SkillType --> |"Poison"| ScorePoison["Score based on poison effect"]
    SkillType --> |"Detox"| ScoreDetox["Score based on poison removal"]
    
    ScoreDamage --> CompareScores["Compare with best score so far"]
    ScoreHealing --> CompareScores
    ScorePoison --> CompareScores
    ScoreDetox --> CompareScores
    
    CompareScores --> SelectBestSkill["Select skill with highest score"]
    SelectBestSkill --> End["End skill evaluation"]
```

Sources: 
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:246-291]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:562-814]()

## Position Selection and Movement

A critical part of AI decision-making is determining optimal positions for both movement and skill usage. The AI uses a spatial reasoning system to:

1. Determine the best position to move to
2. Find the optimal targeting position for skills
3. Calculate the expected effect of skills on targets

### Target Position Selection Logic

```mermaid
graph LR
    subgraph "Target Selection"
        GetMoveAndCastPos["GetMoveAndCastPos()"] --> |"Point attack"| FindSingleTarget["Find single best target"]
        GetMoveAndCastPos --> |"Area attack"| FindOptimalAOE["Find optimal AOE position"]
        
        FindSingleTarget --> EvaluateDistances["Evaluate target distances"]
        FindOptimalAOE --> CountTargetsInArea["Count targets in area"]
        
        EvaluateDistances --> ChooseMove["Choose move position"]
        CountTargetsInArea --> ChooseMove
        
        ChooseMove --> ReturnResult["Return move and cast positions"]
    end
```

Sources: 
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:562-729]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/RangeLogic.lua:145-186]()

## Damage Calculation and Skill Evaluation

The AI uses a sophisticated damage calculation system to predict the outcomes of skills and determine the most effective actions. This is done through coordination with the `DamageCaculator` module.

```mermaid
flowchart TD
    subgraph "Skill Result Evaluation"
        GetSkillCastResultScore["GetSkillCastResultScore()"] --> GetCoverBlocks["Get all blocks affected by skill"]
        GetCoverBlocks --> CheckTargetsInArea["Check for targets in area"]
        CheckTargetsInArea --> |"For each target"| CheckTeam["Check if target is valid by team"]
        CheckTeam --> |"Valid target"| GetSkillResult["Get skill result prediction"]
        GetSkillResult --> CalculateScore["Calculate result score"]
        
        CalculateScore --> EvaluateSkillType{"Skill type?"}
        EvaluateSkillType --> |"Damage"| ScoreDamage["Score damage effect"]
        EvaluateSkillType --> |"Healing"| ScoreHealing["Score healing effect"]
        EvaluateSkillType --> |"Poison"| ScorePoison["Score poison effect"] 
        EvaluateSkillType --> |"Detox"| ScoreDetox["Score detox effect"]
        
        ScoreDamage --> CombineScore["Combine scores"]
        ScoreHealing --> CombineScore
        ScorePoison --> CombineScore
        ScoreDetox --> CombineScore
        
        CombineScore --> ReturnFinalScore["Return final skill score"]
    end
```

Sources: 
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:742-814]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua:148-284]()

## AI Data Structures

The AI system relies on several important data structures to make decisions:

### AIResult

A C# object representing the result of AI decision-making, including:
- Move position (X, Y)
- Attack position (X, Y)
- Skill to use
- Item to use
- Whether to rest

### Battle Model

Contains the game state that the AI considers:
- Currently alive roles
- Positions of all characters
- Team information

### Skill Cast Result

Represents the predicted result of using a skill:
- Damage output
- Healing amount
- Poison effects
- MP costs and gains

## AI in the Roguelike Mode

The roguelike mod extends the AI system with additional capabilities, particularly for dynamically generating enemies with appropriate skills and stats.

```mermaid
graph TD
    subgraph "Roguelike Enemy Generation"
        GenerateEnemies["GenerateEnemies()"] --> |"For each enemy"| GenerateRole["GenerateRole()"]
        GenerateRole --> SelectBaseRole["Select base character"]
        SelectBaseRole --> AdjustLevel["Adjust to target level"]
        AdjustLevel --> AddSkills["Add appropriate skills"]
        AddSkills --> ImproveSkills["Improve skill levels"]
        ImproveSkills --> RecoverStats["Recover HP/MP"]
    end
```

Sources:
- [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:74-138]()
- [jyx2/Assets/Mods/xiastart_roguelike/Lua/init.lua:3-14]()

## Integration with Battle System

The AI system integrates closely with the rest of the battle system, with various components communicating to create the final battle experience.

```mermaid
graph TB
    subgraph "Battle System Integration"
        BattleManager["BattleManager (C#)"] --> AIManager["AIManager (Lua)"]
        
        AIManager --> DamageCaculator["DamageCaculator"]
        AIManager --> RangeLogic["RangeLogic"]
        
        BattleManager --> BattleModel["BattleModel"]
        AIManager --> BattleModel
        
        LuaExecutor["LuaExecutor"] --> BattleInit["BattleInit"]
        BattleInit --> AIManager
        BattleInit --> DamageCaculator
        BattleInit --> RangeLogic
    end
```

Sources:
- [jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua:10-25]()
- [jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs:1-198]()

## Performance Considerations

The AI system includes several optimizations to ensure good performance:

1. **Cached Calculations**: Position data and validation checks are cached to avoid redundant calculations
2. **Asynchronous Processing**: Complex calculations are split across frames to avoid performance spikes
3. **Early Termination**: Decision paths with low potential are abandoned early to save computation time
4. **Score-based Prioritization**: Highest-value actions are processed first, allowing for early success

Sources:
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:46-54]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:713-719]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/RangeLogic.lua:44-60]()

## Debugging and Testing

The AI system includes features to aid in debugging and testing:

1. **CreateTeamDebug.txt**: Provides a way to set up test player data for AI testing
2. **Print Statements**: Various debugging information can be enabled via print statements throughout the code
3. **Event Callbacks**: Uses a callback-based approach for better debugging and error isolation

Sources:
- [jyx2/CreateTeamDebug.txt:1-15]()
- [jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua:74-90]()

## Summary

The AI and decision-making system in Jyx2 provides a robust framework for enemy behavior in battles. Its utility-based approach allows for flexible and contextually appropriate decisions that consider the full battle state. The system is tightly integrated with other battle components and provides clear extension points for mods, such as the roguelike mode which demonstrates how to extend the AI behavior.

---

# Page: Skills and Effects

# Skills and Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/Jyx2Tools/Jyx2SkillEditor.unity
- jyx2/Assets/LuaScripts/Jyx2Battle/AIManager.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleInit.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/BattleMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua
- jyx2/Assets/LuaScripts/Jyx2Battle/RangeLogic.lua
- jyx2/Assets/LuaScripts/Jyx2Configs/Jyx2ConfigMgr.lua
- jyx2/Assets/LuaScripts/Jyx2Utils.lua
- jyx2/Assets/LuaScripts/testLua.lua
- jyx2/Assets/Scripts/GameSave/SkillInstance.cs
- jyx2/Assets/Scripts/LuaCore/Coroutine_Runner.cs
- jyx2/Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs
- jyx2/Assets/Scripts/LuaCore/LuaExecutor.cs
- jyx2/Assets/VFX/EffectsPackage/EffectPackage/ArtRes/Effect/Prefabs/Skill-Direct-Red.prefab
- jyx2/Assets/XLua/Src/LuaFunction.cs
- jyx2/CreateTeamDebug.txt

</details>



## Overview

This document details the skill system in Jyx2, covering how skills are defined, implemented, and how they affect gameplay through various effects. The skill system is a core component of the battle mechanics, providing characters with abilities to damage enemies, heal allies, apply status effects, and more.

The skill system bridges character attributes and battle outcomes through various effect types, targeting patterns, and damage calculations. For information about the AI decision-making around skills, see [AI and Decision Making](#5.2).

## Skill Data Model

The skill system is built around several key data structures that define different aspects of skills, their levels, and their effects.

```mermaid
classDiagram
    class SkillInstance {
        +int Key
        +int Level
        +LSkillConfig Data
        +List~LSkillLevel~ LevelInfo
        +GetLevel()
        +GetSkillLevelInfo(level)
        +GetSkill(anqi)
        +GetDisplay()
    }

    class LSkillConfig {
        +int Id
        +string Name
        +int DamageType
        +int SkillCoverType
        +int MpCost
        +int Poison
        +List~LSkillLevel~ Levels
        +string DisplayFileName
    }

    class LSkillLevel {
        +int Attack
        +int SelectRange
        +int AttackRange
        +int AddMp
        +int KillMp
    }

    class CsSkillLevel {
        +int Attack
        +int SelectRange
        +int AttackRange
        +int AddMp
        +int KillMp
    }

    class SkillCoverType {
        POINT = 0
        LINE = 1
        CROSS = 2
        RECT = 3
        RHOMBUS = 4
        INVALID = -1
    }

    class DamageType {
        普通 = 0
        吸内 = 1
        用毒 = 2
        解毒 = 3
        医疗 = 4
        暗器 = 5
    }

    SkillInstance --* LSkillConfig : Contains
    SkillInstance --* "List~LSkillLevel~" : Contains
    LSkillConfig --* "List~LSkillLevel~" : Contains
    LSkillLevel <|-- CsSkillLevel : Implements
    SkillInstance --> SkillCoverType : Uses
    LSkillConfig --> DamageType : Uses
```

Sources: [Assets/Scripts/GameSave/SkillInstance.cs:20-206](), [Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:294-313](), [Assets/LuaScripts/Jyx2Battle/BattleInit.lua:12-20]()

### Key Components

1. **SkillInstance**: Represents a skill owned by a character
   - Contains the skill's level and reference to its configuration
   - Handles calculations for skill ranges and effects based on level

2. **LSkillConfig**: Defines the base properties of a skill
   - Includes name, damage type, cover type, MP cost, and poison value
   - Contains a list of level information for each skill level

3. **LSkillLevel**: Defines the properties of a skill at a specific level
   - Includes attack power, selection range, attack range, MP effects

4. **SkillCoverType**: Defines the area of effect pattern of the skill
   - POINT: Affects a single target
   - LINE: Affects targets in a straight line
   - CROSS: Affects targets in a cross pattern
   - RECT: Affects targets in a rectangular area
   - RHOMBUS: Affects targets in a diamond shape

5. **DamageType**: Defines the type of effect the skill produces
   - Normal (0): Standard damage
   - MP Absorption (1): Drains target's internal energy
   - Poison (2): Applies poison effect
   - Detoxification (3): Removes poison
   - Healing (4): Restores health
   - Hidden Weapon (5): Special ranged attack

## Skill Effect System

The skill effect system manages how skills impact targets during battle. It encompasses targeting, damage calculation, and application of effects.

```mermaid
flowchart TD
    A["Skill Execution"] --> B["Target Selection"]
    B --> C{"Damage Type?"}
    C -->|"Normal (0)"| D["Calculate Physical Damage"]
    C -->|"MP Absorption (1)"| E["Calculate MP Damage and Drain"]
    C -->|"Poison (2)"| F["Calculate Poison Effect"]
    C -->|"Detoxification (3)"| G["Calculate Poison Removal"]
    C -->|"Healing (4)"| H["Calculate Healing Amount"]
    C -->|"Hidden Weapon (5)"| I["Calculate Ranged Damage"]
    
    D --> J["Apply Effects to Target"]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J --> K["Visual Effect Display"]
    K --> L["Battle State Update"]
```

Sources: [Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua:149-283]()

### Damage Calculation

The damage calculation system determines the impact of skills on targets based on multiple factors including:

1. **Attacker Attributes**: Attack power, skill level, weapon compatibility
2. **Defender Attributes**: Defense, poison resistance, hurt status
3. **Skill Properties**: Base damage, damage type, poison component
4. **Distance Factors**: Range penalties for distant targets
5. **Team Knowledge**: Team's collective martial arts knowledge affects damage

Different damage types use distinct calculation formulas:

#### Normal Attack Damage

For physical attacks, the formula is:
```
Total Attack = ((Character Attack × 3 + Skill Level Attack) / 2) + 
               Weapon Attack + Armor Attack + Weapon-Skill Bonus + Team Knowledge

Total Defense = Character Defense + Team Knowledge

Damage = (Total Attack - Total Defense × 3) × 2 / 3 + 
          Random(0-19) - Random(0-19)
```

If damage is negative, a fallback formula is used:
```
Damage = Total Attack / 10 + Random(0-3) - Random(0-3)
```

Additionally, distance penalties are applied based on target distance.

Sources: [Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua:157-240]()

#### Special Effect Calculations

Other damage types have specialized calculations:

1. **MP Absorption**: Drains target's internal energy and adds to caster
   ```
   MP Damage = Skill Level MP Damage + Random(-2, 2)
   MP Gain = Skill Level MP Gain + Random(-2, 2)
   ```

2. **Poison Application**: Applies poison effect based on skill and resistance
   ```
   Poison = (Caster Poison Skill - Target Poison Resistance) / 4
   ```

3. **Healing**: Restores health based on caster's healing skill and target's hurt status
   ```
   For Hurt > 75: Heal = Healing Skill × 1/2 + Random(0-4)
   For 50 < Hurt ≤ 75: Heal = Healing Skill × 2/3 + Random(0-4)
   For 25 < Hurt ≤ 50: Heal = Healing Skill × 3/4 + Random(0-4)
   For 0 < Hurt ≤ 25: Heal = Healing Skill × 4/5 + Random(0-4)
   ```

Sources: [Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua:30-137](), [Assets/LuaScripts/Jyx2Battle/DamageCaculator.lua:241-284]()

## Skill Targeting System

Skills affect targets within their area of effect, defined by the skill's cover type and range values.

```mermaid
flowchart TB
    subgraph "Skill Targeting Patterns"
        A["POINT (0)"] --> A1["Single Target"]
        B["LINE (1)"] --> B1["Line of Targets"]
        C["CROSS (2)"] --> C1["Cross-shaped Area"]
        D["RECT (3)"] --> D1["Rectangular Area"]
        E["RHOMBUS (4)"] --> E1["Diamond-shaped Area"]
    end
    
    subgraph "Range Parameters"
        F["SelectRange"] --> F1["Casting Distance"]
        G["AttackRange"] --> G1["Effect Area Size"]
        H["CastSize"] --> H1["Special Calculation for Line/Cross"]
        I["CoverSize"] --> I1["Area Size for All Types"]
    end
    
    J["RangeLogic"] --> K["GetSkillCastBlocks()"]
    K --> L["Valid Targeting Positions"]
    
    L --> M["GetSkillCoverBlocks()"]
    M --> N["Final Affected Positions"]
```

Sources: [Assets/Scripts/GameSave/SkillInstance.cs:144-191](), [Assets/LuaScripts/Jyx2Battle/RangeLogic.lua:146-185]()

### Cover Type Implementation

The skill's cover type determines the pattern of effect:

1. **POINT (0)**: Affects a single target position.
2. **LINE (1)**: Extends in a straight line from the caster's position. The range is determined by the skill's `SelectRange`.
3. **CROSS (2)**: Extends in four directions (up, down, left, right) from the center point. The range is determined by the skill's `SelectRange`.
4. **RECT (3)**: Affects a square area centered on the target position. The size is determined by the skill's `AttackRange`.
5. **RHOMBUS (4)**: Affects a diamond-shaped area centered on the target position. The size is determined by the skill's `AttackRange`.

Range calculations depend on the cover type:
- For LINE and CROSS types, `CastSize` is fixed at 1 or 0, and `CoverSize` uses `SelectRange`
- For other types, `CastSize` uses `SelectRange` and `CoverSize` uses `AttackRange`

Sources: [Assets/Scripts/GameSave/SkillInstance.cs:167-191]()

## AI Skill Selection

The AI evaluates skills based on their potential effect on targets, considering:

1. Distance to potential targets
2. Number of targets affected
3. Expected damage or healing
4. Character's current status (HP, MP, poison level)
5. Skill MP cost vs. character's current MP

For each skill, the AI:
1. Identifies valid casting positions
2. Calculates potential targets affected
3. Estimates the outcome (damage, healing, etc.)
4. Scores each option based on benefit
5. Selects the highest scoring action

Sources: [Assets/LuaScripts/Jyx2Battle/AIManager.lua:562-727](), [Assets/LuaScripts/Jyx2Battle/AIManager.lua:742-813]()

## Skill Visual Effects

Skills have visual effects defined by the `DisplayFileName` property or the skill name if no specific file is provided. The `Jyx2SkillDisplayAsset` system handles loading and displaying the appropriate effect when a skill is used.

```
SkillInstance → GetDisplay() → Jyx2SkillDisplayAsset → Visual Effect
```

Sources: [Assets/Scripts/GameSave/SkillInstance.cs:193-200]()

## Skill Level System

Skills gain power as they level up, with each level providing improved stats:

| Level | Formula | Range (Typical) |
|-------|---------|----------------|
| Level | `Level = RawLevel / 100 + 1` | 1-10 |
| Attack Power | Increases with level | Varies by skill |
| Selection Range | Increases with level | Typically 1-5 |
| Attack Range | Increases with level | Typically 0-3 |
| MP Effects | May increase with level | Varies by skill |

The skill's raw level value is stored as an integer, but the displayed/functional level is calculated as `RawLevel / 100 + 1`. This allows for incremental improvements between major level thresholds.

Sources: [Assets/Scripts/GameSave/SkillInstance.cs:94-112]()

## Integration with Character System

Characters store skills as `SkillInstance` objects with a key (skill ID) and level value. The battle system accesses these skills when determining available actions:

```mermaid
flowchart LR
    A["RoleInstance"] -->|"Contains"| B["Skills List"]
    B -->|"Contains"| C["SkillInstance"]
    C -->|"References"| D["LSkillConfig"]
    D -->|"Contains"| E["Skill Properties"]
    C -->|"Contains"| F["Skill Level"]
    
    G["Battle System"] -->|"Accesses"| A
    G -->|"Uses"| C
    G -->|"Calculates Effects"| H["DamageCaculator"]
    H -->|"Applies"| I["Battle Results"]
```

Sources: [Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:160-227](), [Assets/LuaScripts/Jyx2Battle/AIManager.lua:75-89]()

## Lua-C# Bridge for Skills

Skills are defined in Lua configuration tables but are accessed and manipulated through C# code. The `Jyx2LuaToCsBridge.cs` file provides interfaces and classes to facilitate this communication:

1. `LSkillConfig` interface defines the structure of skill data in Lua
2. `LSkillLevel` interface defines level-specific data
3. `CsSkillLevel` class implements `LSkillLevel` for C# manipulation
4. The bridge loads skill data from Lua into C#-accessible dictionaries

This allows for data-driven skill definitions while leveraging C# for runtime manipulation and performance.

Sources: [Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:294-338](), [Assets/Scripts/LuaCore/Jyx2LuaToCsBridge.cs:532-536]()

## Conclusion

The Jyx2 skill system is a comprehensive framework that manages skill data, targeting, effect calculation, and visual presentation. It bridges character attributes with battle outcomes through a flexible system of damage types, targeting patterns, and level-based progression. The Lua-C# architecture allows for data-driven skill definitions while maintaining performance where needed.

---

# Page: World and Maps

# World and Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_BigMap_2.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_3.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_6.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/Tex_Ground_09.png
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Diffuse.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Diffuse.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Normal.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Normal.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_07_Diffuse.jpg
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Materials/GrassGround_04.mat
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Materials/GrassGround_04.mat.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Textures/Tree_10.png
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Textures/Tree_10.png.meta
- [jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs](jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs)
- jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab
- jyx2/Assets/Prefabs/Player.prefab
- jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs
- jyx2/Assets/Terrain/Terrain_0_0-20210221-192230.asset

</details>



The World and Maps system in Jyx2 manages the game's environments, player navigation, terrain rendering, and world state persistence. This system handles both the main overworld map (referred to as "Big Map") and sub-maps for specific locations, along with the mechanisms for transitioning between them.

For information about the player character implementation, see [Player Character](#6.1).

## World Structure Overview

The Jyx2 world consists of two main components:

1. **Big Map** - The main overworld that players traverse between locations
2. **Sub-Maps** - Specific locations such as towns, dungeons, and interiors

This dual-map system allows for detailed environments in local areas while maintaining a larger explorable world.

### World Map Structure Diagram

```mermaid
graph TD
    BigMap["Main World (Big Map)"] --> TerrainSystem["TerrainData Asset"]
    TerrainSystem --> TerrainLayers["Terrain Layers"]
    TerrainLayers --> Layer1["Layer_BigMap_2.terrainlayer"]
    TerrainLayers --> Layer2["Layer_Bigmap_3.terrainlayer"]
    TerrainLayers --> Layer3["Layer_Bigmap_6.terrainlayer"]
    
    TerrainLayers --> TextureMaps["Texture Maps"]
    TextureMaps --> DiffuseMaps["Diffuse Maps"]
    TextureMaps --> NormalMaps["Normal Maps"]
    TextureMaps --> DisplacementMaps["Displacement Maps"]
    
    BigMap --> SubMaps["Sub Maps"]
    SubMaps --> SubMapData["SubMapSaveData Class"]
    SubMapData --> MapId["MapId (int)"]
    SubMapData --> CurrentPos["CurrentPos (Vector3)"]
    SubMapData --> CurrentOri["CurrentOri (Quaternion)"]
```

Sources:
- `Assets/Terrain/Terrain_0_0-20210221-192230.asset`
- `Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_BigMap_2.terrainlayer`
- `Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_3.terrainlayer`
- `Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_6.terrainlayer`
- `Assets/Scripts/GameSave/WorldMapSaveData.cs`

## Terrain System

The Big Map uses Unity's terrain system with a complex TerrainData asset that defines the shape and appearance of the landscape. This includes:

### Terrain Layers

The world map uses multiple terrain layers to represent different surface types:

| Layer | File | Purpose |
|-------|------|---------|
| Layer_BigMap_2 | `Layer_BigMap_2.terrainlayer` | Primary terrain surfaces with normal and mask maps |
| Layer_Bigmap_3 | `Layer_Bigmap_3.terrainlayer` | Secondary terrain type with custom tiling and normal maps |
| Layer_Bigmap_6 | `Layer_Bigmap_6.terrainlayer` | Special terrain features with smaller tiling (5x5) |

Each terrain layer includes:
- Diffuse texture for base coloring
- Normal map for surface detail
- Optional mask map for metallic/smoothness/displacement properties
- Custom tiling and offset settings

### Vegetation System

The terrain also supports vegetation elements:
- Grass textures (e.g., `GrassGround_04.png`)
- Tree prefabs with custom materials (e.g., `Tree_10.mat`)

These vegetation elements are placed procedurally or manually across the terrain to create a realistic environment.

Sources:
- `Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png`
- `Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat`
- `Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg`

## Navigation System

The player traverses the world using Unity's NavMesh system, which provides pathfinding functionality around obstacles.

### Player Navigation Components

```mermaid
graph TD
    PlayerPrefab["Player Prefab"] --> Components["Core Components"]
    Components --> NavMeshAgent["NavMeshAgent"]
    Components --> CapsuleCollider["CapsuleCollider"]
    Components --> Rigidbody["Rigidbody"]
    
    PlayerPrefab --> Scripts["MonoBehaviour Scripts"]
    Scripts --> PlayerController["PlayerController Script"]
    Scripts --> NavPointerController["NavPointerController Script"]
    Scripts --> MovementController["MovementController Script"]
    
    NavMeshAgent --> NavParams["NavMesh Parameters"]
    NavParams --> Speed["Speed: 7.5"]
    NavParams --> Accel["Acceleration: 500"]
    NavParams --> AngSpeed["Angular Speed: 500"]
    NavParams --> StopDist["Stopping Distance: 0.5"]
    
    MovementController --> MovementState["Movement States"]
    MovementState --> IsRunning["IsRunning Boolean"]
    MovementState --> IsOnBoat["IsOnBoat Boolean"]
    
    MovementController --> Animations["Animation References"]
    Animations --> IdleAnim["_Idle Animation"]
    Animations --> MoveAnim["_Move Animation"]
```

Sources:
- `Assets/Prefabs/Player.prefab`
- `Assets/Mods/SAMPLE/Prefabs/Player.prefab`

### NavMeshAgent Configuration

The NavMeshAgent component is configured with specific parameters to control player movement:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Speed | 7.5 | Base movement speed |
| Acceleration | 500 | Rate of acceleration to maximum speed |
| Angular Speed | 500 | Rotation speed |
| Stopping Distance | 0.5 | Distance from target at which player stops |
| Auto Traversal | True | Automatically traverse OffMeshLinks |
| Auto Braking | False | Whether to decelerate when approaching destination |
| Auto Repath | True | Automatically recalculate path if blocked |
| Height | 2 | Height of the navigation agent |
| Base Offset | 0 | Vertical offset from ground |
| Walkable Mask | 7 | Bitmask defining walkable areas |
| Obstacle Avoidance | 4 | High-quality obstacle avoidance |

### Land and Water Navigation

The game supports both land-based movement and water navigation via boats. When the player boards a boat:

1. The `IsOnBoat` flag in `PlayerController` is set to true
2. The `OnBoat` value in `WorldMapSaveData` is set to 1
3. Player movement parameters may be adjusted for water navigation
4. The boat's position and rotation are tracked separately 

This dual navigation system allows players to explore both land and water areas seamlessly.

Sources:
- `Assets/Prefabs/Player.prefab:94-106`
- `Assets/Scripts/GameSave/WorldMapSaveData.cs:12-17`

## World Data Persistence

The game persists world state information to allow saving and loading game progress. This is managed through two primary data classes.

### WorldMapSaveData

The `WorldMapSaveData` class stores data related to the player's position and state in the Big Map:

```mermaid
graph TD
    WorldSave["World Save System"] --> WorldMapData["WorldMapSaveData Class"]
    WorldMapData --> PlayerPosition["WorldPosition (Vector3)"]
    WorldMapData --> PlayerRotation["WorldRotation (Quaternion)"]
    WorldMapData --> BoatPosition["BoatWorldPos (Vector3)"]
    WorldMapData --> BoatRotation["BoatRotate (Quaternion)"]
    WorldMapData --> OnBoatFlag["OnBoat (int)"]
    WorldMapData --> AreaMaskValue["areaMask (int)"]
    
    WorldSave --> Serialization["ES3 Serialization"]
    Serialization --> WorldDataType["ES3UserType_WorldMapSaveData"]
    WorldDataType --> WriteObj["WriteObject Method"]
    WorldDataType --> ReadObj["ReadObject Method"]
```

Sources:
- `Assets/Scripts/GameSave/WorldMapSaveData.cs:9-18`
- `Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs:15-24`

The `WorldMapSaveData` class contains the following properties:

| Property | Type | Description |
|----------|------|-------------|
| WorldPosition | Vector3 | Player's position on the world map |
| WorldRotation | Quaternion | Player's rotation on the world map |
| BoatWorldPos | Vector3 | Boat's position in the world |
| BoatRotate | Quaternion | Boat's rotation |
| OnBoat | int | Flag indicating if player is on boat (1=true, 0=false) |
| areaMask | int | Bitmask for area traversal permissions |

### SubMapSaveData

The `SubMapSaveData` class stores information about the player's position within specific sub-maps:

```mermaid
graph TD
    SubMapSystem["Sub-Map System"] --> SubMapData["SubMapSaveData Class"]
    SubMapData --> MapID["MapId (int)"]
    SubMapData --> PlayerPosition["CurrentPos (Vector3)"]
    SubMapData --> PlayerOrientation["CurrentOri (Quaternion)"]
    
    SubMapSystem --> Transitions["Map Transitions"]
    Transitions --> EnterSubMap["Enter Sub-Map"]
    Transitions --> ExitToWorldMap["Exit to World Map"]
    
    SubMapSystem --> Persistence["Sub-Map Persistence"]
    Persistence --> SaveState["Save Sub-Map State"]
    Persistence --> LoadState["Load Sub-Map State"]
```

Sources:
- `Assets/Scripts/GameSave/WorldMapSaveData.cs:22-35`

The `SubMapSaveData` class contains:

| Property | Type | Description |
|----------|------|-------------|
| MapId | int | Unique identifier for the sub-map |
| CurrentPos | Vector3 | Player's position within the sub-map |
| CurrentOri | Quaternion | Player's orientation within the sub-map |

### Serialization System

World data is serialized and deserialized using the Easy Save 3 system through a custom type handler: `ES3UserType_WorldMapSaveData`. This handler implements:

- `WriteObject` method to serialize the `WorldMapSaveData` properties
- `ReadObject` method to deserialize and reconstruct the `WorldMapSaveData` instance

Sources:
- `Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs:15-65`

## Map Transition System

The game handles transitions between the Big Map and sub-maps through a system that:

1. Saves the player's current position and orientation in the source map
2. Loads the destination map
3. Places the player at the appropriate position in the destination map

When transitioning from the Big Map to a sub-map:
- The player's Big Map position is saved in `WorldMapSaveData`
- The sub-map is loaded based on its unique ID
- The player is positioned at the designated entry point

When returning to the Big Map:
- The sub-map position is saved in `SubMapSaveData`
- The Big Map is loaded
- The player is positioned at their previous Big Map location

This transition system creates a seamless experience while maintaining distinct environments for different game areas.

## Area Navigation Restrictions

The world map implements area navigation restrictions using the `areaMask` property in `WorldMapSaveData`. This integer value functions as a bitmask that determines which areas of the map the player can access.

As the player progresses through the game, the `areaMask` value may be updated to unlock new areas or restrict access to others, providing a controlled progression through the game world.

Sources:
- `Assets/Scripts/GameSave/WorldMapSaveData.cs:17`

---

# Page: Player Character

# Player Character

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs](jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs)
- jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab
- jyx2/Assets/Prefabs/Player.prefab
- jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs

</details>



## Purpose and Overview

This document details the Player Character system in Jyx2, which handles the player's physical representation in the game world, including movement, navigation, animation, and state persistence. The player character serves as the primary interface between the player and the game world, allowing exploration of both the world map and sub-maps.

For information about the character's attributes, skills, and inventory management, see [Character System](#2.3).

## Player Character Architecture

The player character in Jyx2 is implemented as a prefab with multiple components that work together to provide movement, collision detection, animation, and state management. The system uses Unity's NavMesh for pathfinding and navigation.

```mermaid
classDiagram
    class PlayerGameObject {
        +Transform transform
        +Tag: "Player"
        +Layer: 12
    }
    class NavMeshAgent {
        +Radius: 0.5
        +Speed: 7.5
        +StoppingDistance: 0.5
        +Height: 2
        +ObstacleAvoidanceType: 4
    }
    class CapsuleCollider {
        +Radius: 0.5
        +Height: 1
        +IsTrigger: true
    }
    class Rigidbody {
        +UseGravity: false
        +IsKinematic: false
    }
    class PlayerController {
        +Animator m_Animator
        +bool IsOnBoat
        +HandleMovement()
        +UpdateAnimation()
    }
    class NavigationPointer {
        +GameObject navPointerPrefab
        +ShowNavPointer()
        +HideNavPointer()
    }
    class AnimationController {
        +bool IsRunning
        +AnimationClip _Idle
        +AnimationClip _Move
        +PlayIdleAnimation()
        +PlayMoveAnimation()
    }
    class CharacterModel {
        +Animator _Animator
        +Animancer component
    }
    
    PlayerGameObject *-- NavMeshAgent
    PlayerGameObject *-- CapsuleCollider
    PlayerGameObject *-- Rigidbody
    PlayerGameObject *-- PlayerController
    PlayerGameObject *-- NavigationPointer
    PlayerGameObject *-- AnimationController
    PlayerGameObject *-- CharacterModel
    PlayerController --> CharacterModel: references
    AnimationController --> CharacterModel: controls
```

Sources: [jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab:1-590](), [jyx2/Assets/Prefabs/Player.prefab:1-268]()

## Movement and Navigation System

The player character's movement is managed through Unity's NavMeshAgent component, which provides pathfinding capabilities. The player controller processes input and sets destination points for the NavMeshAgent to navigate to.

```mermaid
sequenceDiagram
    participant Input as "Player Input"
    participant Controller as "Player Controller"
    participant NavAgent as "NavMeshAgent"
    participant Animation as "Animation Controller"
    participant Model as "Character Model"
    
    Input->>Controller: Click/Touch Position
    Controller->>Controller: Calculate Target Position
    Controller->>NavAgent: Set Destination
    NavAgent->>NavAgent: Calculate Path
    loop While Moving
        NavAgent->>Controller: Update Position
        Controller->>Animation: Set IsRunning = true
        Animation->>Model: Play Move Animation
    end
    NavAgent->>Controller: Destination Reached
    Controller->>Animation: Set IsRunning = false
    Animation->>Model: Play Idle Animation
```

The NavMeshAgent is configured with:
- Speed: 7.5 units/second
- Acceleration: 500 units/second²
- Stopping distance: 0.5 units
- Angular speed: 500 degrees/second
- Height: 2 units
- Radius: 0.5 units

Sources: [jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab:41-62](), [jyx2/Assets/Prefabs/Player.prefab:41-62]()

## Animation System

The player character uses Animancer for animation handling, which provides a layer on top of Unity's Animator system for easier animation control. The animation controller manages transitions between idle and movement animations based on the player's state.

The animation controller maintains two primary animation states:
- Idle: Used when the player is stationary
- Move: Used when the player is navigating through the world

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Moving: NavAgent.velocity.magnitude > 0
    Moving --> Idle: NavAgent.velocity.magnitude = 0
    Moving --> BoatIdle: Enter Boat
    BoatIdle --> Moving: Exit Boat
    BoatIdle --> BoatMoving: Boat Moving
    BoatMoving --> BoatIdle: Boat Stopped
```

Sources: [jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab:121-137](), [jyx2/Assets/Prefabs/Player.prefab:121-140]()

## Player State Persistence

The player's state in the world is persisted through the `WorldMapSaveData` class, which stores:
- Player position and rotation
- Boat position and rotation
- Whether the player is on a boat
- Area navigation mask

```mermaid
classDiagram
    class WorldMapSaveData {
        +Vector3 WorldPosition
        +Quaternion WorldRotation
        +Vector3 BoatWorldPos
        +Quaternion BoatRotate
        +int OnBoat
        +int areaMask
    }
    
    class SubMapSaveData {
        +int MapId
        +Vector3 CurrentPos
        +Quaternion CurrentOri
    }
    
    class SaveSystem {
        +SaveWorldMapData()
        +LoadWorldMapData()
        +SaveSubMapData()
        +LoadSubMapData()
    }
    
    SaveSystem --> WorldMapSaveData: creates/loads
    SaveSystem --> SubMapSaveData: creates/loads
```

The system maintains separate save data for the world map and sub-maps. When transitioning between maps, the appropriate data is saved and loaded to maintain player state consistency.

| Data Type | Properties | Purpose |
|-----------|------------|---------|
| `WorldMapSaveData` | WorldPosition, WorldRotation, BoatWorldPos, BoatRotate, OnBoat, areaMask | Stores player state on the world map |
| `SubMapSaveData` | MapId, CurrentPos, CurrentOri | Stores player state in individual sub-maps |

Sources: [jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs:1-36](), [jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs:1-78]()

## Boat Interaction

The player character has the ability to board and navigate using boats. The `IsOnBoat` flag in the player controller determines whether the player is currently on a boat, which affects movement behavior and animation.

When on a boat:
1. The player's position is synced with the boat
2. Different movement parameters may apply
3. Different animations are used
4. The `OnBoat` property in `WorldMapSaveData` is set to 1

This integration allows for seamless transitions between land and water traversal, expanding the player's exploration capabilities.

Sources: [jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab:94-106](), [jyx2/Assets/Prefabs/Player.prefab:94-106](), [jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs:16]()

## Technical Implementation Details

The player character GameObject is configured with:
- Layer 12 assignment for collision filtering
- Tag "Player" for easy reference in scripts
- A trigger collider for interaction detection without physical collision response
- A non-gravity-affected Rigidbody for physics interactions when needed

These configurations facilitate proper interaction with the game world while maintaining responsive controls.

The Player prefab is designed to be easily customizable through different character models. The actual character model is loaded as a child GameObject, allowing for character appearance changes without modifying the core player functionality.

Sources: [jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab:3-25](), [jyx2/Assets/Prefabs/Player.prefab:3-25]()

---

# Page: Terrain System

# Terrain System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_BigMap_2.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_3.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_6.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/Tex_Ground_09.png
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Diffuse.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Diffuse.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Normal.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Normal.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_07_Diffuse.jpg
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Materials/GrassGround_04.mat
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Materials/GrassGround_04.mat.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Textures/Tree_10.png
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Textures/Tree_10.png.meta
- jyx2/Assets/Terrain/Terrain_0_0-20210221-192230.asset

</details>



The Terrain System in Jyx2 is responsible for rendering and managing all landscape environments in the game world. This system handles terrain geometry, texturing, vegetation placement, and integration with navigation systems to create immersive, traversable game environments.

For information about player movement across the terrain, see [Player Character](#6.1), and for pathfinding implementation details, see [Navigation and Pathfinding](#6.3).

Sources: Core Architecture Overview diagram, Game Systems Integration diagram

## System Overview

The Terrain System serves as the foundation of the Jyx2 world environment, providing:

- Height-based terrain geometry rendering
- Multi-layer terrain texturing with blending
- Vegetation placement and rendering (trees, grass, plants)
- Terrain collision data for character movement
- Integration with Unity's built-in terrain system
- Support for the Navigation System via NavMesh generation

```mermaid
graph TD
    WorldMapSystem["World Map System"] --> TerrainSystem["Terrain System"]
    TerrainSystem --> TerrainDataComponent["TerrainData Component"]
    TerrainSystem --> TerrainLayersComponent["TerrainLayers Component"]
    TerrainSystem --> VegetationComponent["Vegetation Component"]
    
    AssetLoader["Asset Loader"] --> TerrainSystem
    TerrainSystem --> NavMesh["Navigation System"]
```

Sources: Core Architecture Overview diagram, Game Systems Integration diagram

## Architecture and Components

The Terrain System is built on Unity's terrain framework but extends it with custom components to meet the specific needs of the Jyx2 game world.

```mermaid
graph TD
    TerrainSystem["Terrain System"] --> TerrainData["TerrainData Asset"]
    TerrainSystem --> TerrainLayers["TerrainLayer Assets"]
    TerrainSystem --> VegetationSystem["Vegetation System"]
    
    TerrainData --> HeightmapData["Heightmap Data"]
    TerrainData --> HolesData["Holes Data"]
    TerrainData --> SplatDatabase["Splat Database"]
    TerrainData --> DetailDatabase["Detail Database"]
    TerrainData --> TreeInstances["Tree Instances"]
    
    TerrainLayers --> DiffuseTextures["Diffuse Textures"]
    TerrainLayers --> NormalMaps["Normal Maps"]
    TerrainLayers --> MaskMaps["Mask Maps"]
    
    VegetationSystem --> Trees["Tree Rendering"]
    VegetationSystem --> DetailPatches["Detail Patches (Grass)"]
```

Sources: jyx2/Assets/Terrain/Terrain_0_0-20210221-192230.asset

### TerrainData Component

The TerrainData component stores all information related to terrain geometry and appearance. In Jyx2, terrain data is stored in Unity TerrainData assets.

Key elements of TerrainData include:

- **Heightmap**: Defines the elevation of the terrain surface
- **Holes**: Areas where the terrain should not be rendered (for caves, water bodies, etc.)
- **Splat Database**: Information for blending terrain textures
- **Detail Database**: Information for rendering small vegetation like grass
- **Tree Instances**: Data for tree placement and properties

Sources: jyx2/Assets/Terrain/Terrain_0_0-20210221-192230.asset

### Terrain Layers Component

Terrain Layers define the visual appearance of the terrain surface. Each layer contains textures and material properties that determine how that part of the terrain looks. Multiple layers are blended together based on splat maps to create varied terrain surfaces.

#### Terrain Layer Structure

```mermaid
graph TD
    TerrainLayer["TerrainLayer"] --> DiffuseTexture["Diffuse Texture"]
    TerrainLayer --> NormalMapTexture["Normal Map Texture"]
    TerrainLayer --> MaskMapTexture["Mask Map Texture"]
    TerrainLayer --> Properties["Material Properties"]
    
    Properties --> Metallic["Metallic Value"]
    Properties --> Smoothness["Smoothness Value"]
    Properties --> NormalScale["Normal Scale"]
    Properties --> TileSize["Tile Size (x,y)"]
    Properties --> TileOffset["Tile Offset (x,y)"]
```

The Jyx2 project uses multiple terrain layers with different characteristics to achieve diverse landscape appearances:

| Layer File | Diffuse Texture | Normal Map | Mask Map | Tile Size | Special Properties |
|------------|-----------------|------------|----------|-----------|-------------------|
| Layer_BigMap_2 | Ground texture | Normal map | Mask map | 15x15 | Metallic: 0.1, NormalScale: 1.5 |
| Layer_Bigmap_3 | Ground texture | Normal map | None | 10x10 | Metallic: 0, NormalScale: 1.5 |
| Layer_Bigmap_6 | Ground texture | Normal map | None | 5x5 | Metallic: 0, NormalScale: 0.7 |

Sources:
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_BigMap_2.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_3.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_6.terrainlayer

### Vegetation Component

The Vegetation Component manages the rendering of plants, trees, and other natural elements on the terrain. It uses instanced rendering techniques to efficiently display large numbers of vegetation objects.

#### Vegetation Structure

```mermaid
graph TD
    VegetationSystem["Vegetation System"] --> Trees["Tree System"]
    VegetationSystem --> DetailSystem["Detail System (Grass/Plants)"]
    
    Trees --> TreePrefabs["Tree Prefabs"]
    Trees --> TreeInstances["Tree Instances"]
    Trees --> TreePrototypes["Tree Prototypes"]
    
    DetailSystem --> DetailPrototypes["Detail Prototypes"]
    DetailSystem --> DetailPatches["Detail Patches"]
    DetailSystem --> DetailBillboardRenderer["Billboard Renderer"]
    DetailSystem --> DetailMeshRenderer["Mesh Renderer"]
    
    TreePrefabs --> TreeMaterials["Tree Materials"]
    DetailPrototypes --> GrassMaterials["Grass Materials"]
```

#### Vegetation Rendering

The system supports:
- Dynamic wind animation for vegetation movement
- Level of Detail (LOD) for performance optimization
- Alpha blending for realistic foliage rendering
- Instanced rendering for performance

##### Tree Materials

Trees use materials like `Tree_10.mat` which implements:
- Alpha-premultiplied blending (`_ALPHAPREMULTIPLY_ON`)
- Custom shader for wind animation (`GlobalWind` property)
- View distance culling for performance (`WorkDistance` property set to 4)

```
Material properties sample (Tree_10.mat):
- _Shader: 4800000, guid: 0c6118b7e7180f0429dd7a1ba0b93ec1
- _EnableInstancingVariants: 1
- _GlobalWind: 0.057
- _Metallic: 0
- _WorkDistance: 4
```

##### Grass Materials

Grass uses materials like `GrassGround_04.mat` which implements:
- Alpha blending (`_ALPHABLEND_ON`)
- Simple shader (Unity Standard)
- Alpha value for transparency (`_Color: {r: 1, g: 1, b: 1, a: 0.8666667}`)

Sources:
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Materials/GrassGround_04.mat
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Textures/Tree_10.png
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png

## Terrain Asset Management

The Terrain System works with the Asset Loader to manage terrain-related resources:

```mermaid
graph TD
    AssetLoader["AssetLoader"] --> TerrainAssets["Terrain Assets"]
    TerrainAssets --> TerrainDataAssets["TerrainData Assets"]
    TerrainAssets --> TextureAssets["Texture Assets"]
    TerrainAssets --> MaterialAssets["Material Assets"]
    
    TerrainSystem["TerrainSystem"] -- "Uses" --> TerrainAssets
    
    ModSystem["Mod System"] --> AssetLoader
```

In Jyx2, terrain assets are handled through the mod system, allowing different mods to provide their own terrain assets. The Asset Loader is responsible for loading these assets based on the active mod configuration.

Sources: Core Architecture Overview diagram, Game Systems Integration diagram

## Integration with Unity Terrain System

The Jyx2 Terrain System extends Unity's built-in terrain system, leveraging its core functionality while adding game-specific features.

```mermaid
graph TD
    UnityTerrain["Unity Terrain Component"] --> TerrainData["TerrainData Asset"]
    UnityTerrain --> TerrainCollider["Terrain Collider Component"]
    UnityTerrain --> TerrainRenderer["Terrain Renderer"]
    
    TerrainSystem["Jyx2 Terrain System"] -- "Extends" --> UnityTerrain
    TerrainSystem -- "Generates" --> NavMesh["Navigation Mesh"]
    
    TerrainData --> Heightmap["Heightmap"]
    TerrainData --> AlphaMap["Alpha Map (Splatmaps)"]
    TerrainData --> DetailMap["Detail Maps"]
    TerrainData --> TreeData["Tree Data"]
```

The Unity Terrain system provides:
- Efficient terrain rendering with LOD support
- Built-in collision detection through TerrainCollider
- Tools for terrain editing in the Unity Editor
- Support for large terrain areas through terrain tiling

Sources: jyx2/Assets/Terrain/Terrain_0_0-20210221-192230.asset

## Terrain Textures

The terrain uses a variety of textures to create realistic ground surfaces:

| Texture Type | Purpose | Example Files |
|--------------|---------|--------------|
| Diffuse Map | Base color of the terrain | vegetation_01_Diffuse.jpg, vegetation_07_Diffuse.jpg |
| Normal Map | Surface detail without adding geometry | vegetation_01_Normal.jpg |
| Mask Map | Controls metallic/smoothness properties | vegetation_01_Displacement.jpg |
| Ground Textures | Base textures for terrain | Tex_Ground_09.png |

These textures are blended together through the terrain's splat system to create varied terrain appearances across the game world.

Sources:
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Diffuse.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Normal.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/Tex_Ground_09.png

## Best Practices

When working with the Terrain System in Jyx2:

1. **Layer Usage**:
   - Use Layer_BigMap_2 (15x15 tiling) for large terrain features
   - Use Layer_Bigmap_3 (10x10 tiling) for medium terrain features
   - Use Layer_Bigmap_6 (5x5 tiling) for detailed/close-up terrain areas

2. **Vegetation Optimization**:
   - Use appropriate LOD settings for trees to maintain performance
   - Balance vegetation density with performance requirements
   - Consider using billboards for distant vegetation

3. **Terrain Resolution**:
   - Match terrain heightmap resolution to the required level of detail
   - Higher resolutions provide more detailed terrain but consume more memory

4. **Texture Management**:
   - Reuse terrain textures when possible to reduce memory usage
   - Use normal maps to add detail without increasing geometry complexity

Sources: Analysis of terrain asset properties and standard Unity terrain practices

## Conclusion

The Terrain System forms the foundation of the Jyx2 game world, providing realistic landscapes for player exploration. Through integration with Unity's terrain system and custom extensions, it efficiently renders varied terrain with vegetation while supporting gameplay through collision and navigation systems.

---

# Page: Navigation and Pathfinding

# Navigation and Pathfinding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_BigMap_2.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_3.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_Bigmap_6.terrainlayer
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/Tex_Ground_09.png
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Diffuse.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Diffuse.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Displacement.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Normal.jpg
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_01_Normal.jpg.meta
- jyx2/Assets/3DScene/Model/Common/Ground/Ground/Textures/vegetation_07_Diffuse.jpg
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Materials/GrassGround_04.mat
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Materials/GrassGround_04.mat.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png
- jyx2/Assets/3DScene/Model/Common/Plant/Grass/Textures/GrassGround_04.png.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Materials/Tree_10.mat.meta
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Textures/Tree_10.png
- jyx2/Assets/3DScene/Model/Common/Plant/Tree/Textures/Tree_10.png.meta
- [jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs](jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs)
- jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab
- jyx2/Assets/Prefabs/Player.prefab
- jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs
- jyx2/Assets/Terrain/Terrain_0_0-20210221-192230.asset

</details>



This document provides a detailed explanation of the navigation and pathfinding system in the Jyx2 codebase. This system is responsible for character movement across the game world, managing valid movement areas, and handling special navigation cases such as boat travel. For information about terrain generation, see [Terrain System](#6.2).

## 1. System Overview

The Jyx2 navigation system leverages Unity's built-in NavMesh technology while adding game-specific functionality for movement control, area restrictions, and special navigation modes. The system handles both world map (open-world) navigation and navigation within smaller sub-maps.

```mermaid
graph TD
    subgraph "Navigation System Components"
        NavMesh["Unity NavMesh"]
        NavAgent["NavMeshAgent Component"]
        PlayerMovement["PlayerMovementController"]
        NavPointer["NavPointerCtrl"]
        AreaMasks["Area Masks"]
        WorldData["WorldMapSaveData"]
    end

    NavMesh --> NavAgent
    NavAgent --> PlayerMovement
    PlayerMovement --> NavPointer
    AreaMasks --> NavAgent
    PlayerMovement --> WorldData
    
    subgraph "Navigation Flow"
        Input["User Input"] --> Destination["Select Destination"]
        Destination --> PathCalculation["Path Calculation"]
        PathCalculation --> Movement["Character Movement"]
        Movement --> Animation["Animation Control"]
    end
```

Sources:
- [jyx2/Assets/Prefabs/Player.prefab:41-62]()
- [jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs:9-35]()

## 2. NavMeshAgent Configuration

The system uses Unity's NavMeshAgent component to handle pathfinding. It is configured with specific parameters to match the game's movement style.

### NavMeshAgent Properties

| Property | Value | Purpose |
|----------|-------|---------|
| Radius | 0.5 | Character collision size |
| Speed | 7.5 | Base movement speed |
| Acceleration | 500 | How quickly character reaches max speed |
| Angular Speed | 500 | Rotation speed |
| Stopping Distance | 0.5 | Distance from target to stop moving |
| Auto Braking | false | Continue moving at full speed until target |
| Height | 2 | Vertical size of character |
| Walkable Mask | 7 | Defines which areas can be traversed |
| Obstacle Avoidance | 4 (High Quality) | Quality of obstacle avoidance |

Sources:
- [jyx2/Assets/Prefabs/Player.prefab:41-62]()
- [jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab:41-62]()

## 3. Player Movement System

The player movement controller manages navigation requests and handles movement specifics like running mode and animation transitions.

```mermaid
classDiagram
    class PlayerController {
        -NavMeshAgent m_Agent
        -Animator m_Animator
        -bool IsRunning
        -bool IsOnBoat
        +Move(Vector3 destination)
        +Stop()
        +SetRunning(bool isRunning)
        +SetBoatMode(bool onBoat)
    }
    
    class NavPointerCtrl {
        -GameObject navPointerPrefab
        +ShowPointer(Vector3 position)
        +HidePointer()
    }
    
    PlayerController --> NavPointerCtrl : uses
    PlayerController --> "Unity.NavMeshAgent" : contains
```

The player controller uses the NavMeshAgent to handle actual pathfinding and movement, while also managing animation states based on movement conditions.

### Key Controller Features

1. **Running Mode**: The player can toggle between walking and running speeds
2. **Animation Transitions**: Seamless transitions between idle and movement animations
3. **Manual Movement Control**: Direct control over player movement in certain contexts
4. **Navigation Visualization**: Visual feedback showing where the player will move

Sources:
- [jyx2/Assets/Prefabs/Player.prefab:94-139]()
- [jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab:94-134]()

## 4. Navigation Pointer

When players select a destination, a navigation pointer system visualizes the target location. This provides important visual feedback for players.

```mermaid
sequenceDiagram
    participant Player
    participant NavPointerCtrl
    participant NavMeshAgent
    
    Player->>NavPointerCtrl: Click on destination
    NavPointerCtrl->>NavPointerCtrl: Instantiate navPointerPrefab
    NavPointerCtrl->>NavMeshAgent: SetDestination(position)
    NavMeshAgent->>NavMeshAgent: CalculatePath()
    NavMeshAgent->>Player: Move to destination
    Player->>NavPointerCtrl: Reached destination
    NavPointerCtrl->>NavPointerCtrl: HidePointer()
```

The navigation pointer is implemented in the NavPointerCtrl component, which is attached to the player controller. It instantiates a visual indicator at the target destination when the player selects a location to move to.

Sources:
- [jyx2/Assets/Prefabs/Player.prefab:107-120]()
- [jyx2/Assets/Mods/SAMPLE/Prefabs/Player.prefab:107-120]()

## 5. Area Navigation Restrictions

The navigation system uses area masks to define where players can and cannot go. These restrictions can change during gameplay based on story progress or player actions.

### Area Mask System

```mermaid
graph LR
    subgraph "Area Types"
        Walkable["Walkable (Default)"]
        Water["Water"]
        Special["Special Areas"]
        NonWalkable["Non-Walkable"]
    end
    
    subgraph "Area Mask Management"
        WorldMapSaveData["WorldMapSaveData.areaMask"]
        NavMeshAgent["NavMeshAgent.areaMask"]
        StoryProgression["Story Progression"]
    end
    
    WorldMapSaveData --> NavMeshAgent
    StoryProgression --> WorldMapSaveData
```

The `areaMask` property in WorldMapSaveData stores which area types the player can traverse. This mask is updated as the player progresses through the story or gains new abilities (like boat travel).

Sources:
- [jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs:9-18]()
- [jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs:23-24]()

## 6. Special Navigation Modes

### 6.1 Boat Travel

The system includes special handling for boat travel, allowing players to navigate across water areas that would normally be inaccessible.

```mermaid
stateDiagram-v2
    [*] --> OnLand
    OnLand --> OnBoat: Board boat
    OnBoat --> OnLand: Disembark
    
    state OnLand {
        [*] --> Walking
        Walking --> Running: Toggle run
        Running --> Walking: Toggle walk
    }
    
    state OnBoat {
        [*] --> BoatMoving
        BoatMoving --> BoatIdle: Reach destination
        BoatIdle --> BoatMoving: Set new destination
    }
```

When the player enters boat mode:
1. The `IsOnBoat` flag is set to true in the player controller
2. The area mask is updated to allow water traversal
3. Movement animations and speeds are adjusted for boat travel
4. The boat's position and rotation are tracked separately in WorldMapSaveData

Sources:
- [jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs:13-16]()
- [jyx2/Assets/Prefabs/Player.prefab:106]()

## 7. Save/Load System Integration

The navigation system's state is saved as part of the game's save system, ensuring that player position, boat status, and navigation permissions persist between play sessions.

### Saved Navigation Data

| Property | Purpose |
|----------|---------|
| WorldPosition | Player's current position |
| WorldRotation | Player's current rotation |
| BoatWorldPos | Position of the player's boat |
| BoatRotate | Rotation of the player's boat |
| OnBoat | Whether player is currently on a boat (0/1) |
| areaMask | Current navigation area permissions |

Sources:
- [jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs:12-17]()
- [jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs:18-24]()

## 8. NavMesh Optimization and Generation

The NavMesh is pre-baked for most of the game's terrain to optimize performance. This occurs in the editor, and the resulting navigation mesh data is included in the game build.

### NavMesh Optimization Considerations:

1. **Terrain Complexity**: More complex terrain requires more detailed NavMesh
2. **Performance Balance**: NavMesh detail is balanced against runtime performance
3. **Area Types**: Different terrain types (grass, water, etc.) are assigned different NavMesh area types
4. **Dynamic Updates**: In some cases, the NavMesh may need to be partially updated at runtime

Sources:
- [jyx2/Assets/Terrain/Terrain_0_0-20210221-192230.asset]()
- [jyx2/Assets/3DScene/Model/Common/Ground/Ground/GroundLayer/Layer_BigMap_2.terrainlayer]()

## 9. Technical Implementation Details

### Code Structure

```mermaid
graph TD
    subgraph "Navigation Core Components"
        NavMeshAgent["Unity NavMeshAgent"]
        PlayerController["PlayerController Script"]
        MovementController["Movement Controller Script"]
        NavPointerCtrl["Navigation Pointer Controller"]
    end
    
    subgraph "Data Components"
        WorldMapSaveData["WorldMapSaveData Class"]
        SubMapSaveData["SubMapSaveData Class"]
    end
    
    subgraph "Runtime Systems"
        GameSaveSystem["Game Save System"]
        InputSystem["Input System"]
        AnimationSystem["Animation System"]
    end
    
    NavMeshAgent --> PlayerController
    PlayerController --> MovementController
    PlayerController --> NavPointerCtrl
    
    MovementController --> WorldMapSaveData: "Updates position/rotation"
    WorldMapSaveData --> GameSaveSystem: "Saves navigation data"
    InputSystem --> PlayerController: "Movement commands"
    MovementController --> AnimationSystem: "Controls animations"
```

Sources:
- [jyx2/Assets/Prefabs/Player.prefab:41-148]()
- [jyx2/Assets/Scripts/GameSave/WorldMapSaveData.cs:9-35]()
- [jyx2/Assets/Easy Save 3/Types/ES3UserType_WorldMapSaveData.cs:15-52]()

## 10. Debug and Development Tools

The system includes several tools to assist with debugging and development of navigation features:

1. **NavMesh Visualization**: Unity's built-in NavMesh visualization tools
2. **Pathfinding Testing**: Development-only tools for testing paths
3. **Area Mask Manipulation**: Tools to test different area masks

These tools help ensure that navigation is working correctly across different game areas and scenarios.

Sources:
- [jyx2/Assets/Prefabs/Player.prefab:41-62]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- jyx2/.gitignore
- jyx2/Assets/Editor/BuildTools.meta
- jyx2/Assets/Editor/BuildTools/Jyx2BuildTool.cs
- jyx2/Assets/Editor/BuildTools/Jyx2BuildTool.cs.meta
- jyx2/Assets/Editor/Jyx2MenuItems.cs
- jyx2/Assets/Editor/Jyx2MenuItems.cs.meta
- jyx2/Assets/Editor/Rotate_Terrain.cs.meta
- jyx2/Assets/Editor/SceneSwitcher.cs
- jyx2/Assets/Editor/SceneSwitcher.cs.meta
- jyx2/Assets/Editor/ToolbarExtender.meta
- jyx2/Assets/Editor/ToolbarExtender/ToolbarCallback.cs
- jyx2/Assets/Editor/ToolbarExtender/ToolbarCallback.cs.meta
- jyx2/Assets/Editor/ToolbarExtender/ToolbarExtender.cs
- jyx2/Assets/Editor/ToolbarExtender/ToolbarExtender.cs.meta
- jyx2/Assets/Resources/GlobalAssetConfig.asset
- jyx2/Assets/Scripts/LuaCore/LuaManager.cs

</details>



## Overview

This page documents the development tools and workflows available for Jyx2 developers. These tools are designed to streamline the development process, improve productivity, and facilitate common tasks within the Unity editor. The main focus is on custom editor extensions, build automation, and workflow optimizations specific to the Jyx2 codebase.

For information about the skill editor tool specifically, see [Skill Editor](#7.2).

## Quick Navigation System

The Jyx2 project implements a comprehensive quick navigation system that allows developers to quickly access important project resources, scenes, and files directly from the Unity Editor menu.

### Menu Navigation

The quick navigation system is implemented through a series of menu items that provide direct access to common development resources.

```mermaid
flowchart TD
    MainMenu["项目快速导航 (Project Quick Navigation)"] --> SceneNav["Scene Navigation"]
    MainMenu --> ScriptNav["Script Navigation"]
    MainMenu --> ResourceNav["Resource Navigation"]
    
    SceneNav --> |"技能编辑器\n(Skill Editor)"| SkillEditorScene["Jyx2SkillEditor.unity"]
    SceneNav --> |"全模型预览\n(All Models Preview)"| AllModelsScene["AllModels.unity"]
    
    ScriptNav --> |"蓝图脚本\n(Graph Scripts)"| EventsGraph["EventsGraph"]
    ScriptNav --> |"Lua脚本"| LuaScripts["Lua Scripts"]
    
    ResourceNav --> CharacterResources["Character Resources"]
    ResourceNav --> |"道具图标\n(Item Icons)"| ItemIcons["Item Icons"]
    ResourceNav --> |"音乐\n(Music)"| Music["Music Files"]
    ResourceNav --> |"音效\n(Sound Effects)"| SoundEffects["Sound Effects"]
    
    CharacterResources --> |"角色头像\n(Character Portraits)"| CharacterHeads["Character Heads"]
    CharacterResources --> |"角色模型\n(Character Models)"| CharacterModels["Character Models"]
    CharacterResources --> |"角色预设\n(Character Prefabs)"| CharacterPrefabs["Character Prefabs"]
    CharacterResources --> |"角色动作\n(Character Animations)"| CharacterAnimations["Character Animations"]
    CharacterResources --> |"角色动作控制器\n(Animation Controllers)"| AnimationControllers["Animation Controllers"]
```

Sources: [Assets/Editor/Jyx2MenuItems.cs:20-100]()

The `Jyx2MenuItems` class provides a set of static methods that navigate directly to specific resources. These menu items are accessible under the "项目快速导航" (Project Quick Navigation) menu in the Unity editor. Each menu item either:

1. Opens a specific scene using `SceneHelper.StartScene()`
2. Selects an asset in the project window using `NavigateToPath()`
3. Opens an external folder using `EditorUtility.RevealInFinder()`

### Scene Switcher

The Scene Switcher extends the Unity toolbar with custom buttons for quick access to commonly used scenes, particularly the main game scene.

```mermaid
classDiagram
    class ToolbarExtender {
        +List~Action~ LeftToolbarGUI
        +List~Action~ RightToolbarGUI
    }
    
    class ToolbarCallback {
        +Action OnToolbarGUI
        -OnUpdate()
        -OnGUI()
    }
    
    class SceneSwitchLeftButton {
        +OnToolbarGUI()
    }
    
    ToolbarCallback --> ToolbarExtender: Provides callbacks
    SceneSwitchLeftButton --> ToolbarExtender: Adds GUI action to LeftToolbarGUI
    
    note for SceneSwitchLeftButton "Adds 'P' button to start\nthe main game scene"
```

Sources: [Assets/Editor/SceneSwitcher.cs:1-43](), [Assets/Editor/ToolbarExtender/ToolbarExtender.cs:9-149](), [Assets/Editor/ToolbarExtender/ToolbarCallback.cs:14-80]()

The Scene Switcher leverages the `ToolbarExtender` framework to add custom buttons to the Unity toolbar. The main feature is a "P" button that immediately starts the main game scene (0_GameStart.unity).

## Build System

The Jyx2 project includes a custom build system to streamline the process of creating builds for different platforms.

### Build Process Flow

```mermaid
flowchart TD
    BuildStart["Start Build"] --> CheckScenes["Check Scenes in Build List"]
    CheckScenes -- "Valid" --> SwitchPlatform["Switch Platform if Needed"]
    CheckScenes -- "Invalid" --> BuildError["Build Error"]
    
    SwitchPlatform --> BuildAssetBundles["Build Asset Bundles"]
    BuildAssetBundles --> SetBuildParams["Set Build Parameters"]
    SetBuildParams --> GenLuaWrap["Generate Lua Wrap Code"]
    GenLuaWrap --> BuildPlayer["Build Player"]
    
    BuildPlayer --> BuildComplete["Build Complete"]
    
    subgraph "Platform Options"
        BuildForWindows["BuildForWindows()"]
        BuildForAndroid["BuildForAndroid()"]
        BuildForiOS["BuildForiOS()"]
    end
    
    BuildForWindows --> BuildStart
    BuildForAndroid --> BuildStart
    BuildForiOS --> BuildStart
```

Sources: [Assets/Editor/BuildTools/Jyx2BuildTool.cs:26-43](), [Assets/Editor/BuildTools/Jyx2BuildTool.cs:50-186]()

The build system is implemented in the `Jyx2BuildTool` class, which provides methods for building the game for different platforms (Windows, Android, iOS). The build process follows these key steps:

1. Check that all scenes in the build list exist
2. Switch to the target platform if necessary
3. Build asset bundles for the target platform
4. Set build parameters (including version number, compilation defines)
5. Generate Lua wrapper code
6. Build the final player executable

### Build Configuration

The build tool supports environment variables to configure the build process:

| Environment Variable | Purpose |
|---------------------|---------|
| CS_DEF_SYMBOL | Define compilation symbols |
| DEVLOPMENT | Enable development mode with debugging |
| IS_MONO | Use Mono scripting backend |
| BUILD_PATH | Specify output path for the build |
| DistributionSign | Enable distribution signing (for mobile) |

Sources: [Assets/Editor/BuildTools/Jyx2BuildTool.cs:252-297]()

## Lua Development Support

The project includes specialized tools for Lua development, which is a crucial part of the Jyx2 game scripting system.

### Hot Reload for Lua

The Lua Manager supports hot reloading of Lua scripts in the editor, which allows developers to modify Lua code without restarting the game.

```mermaid
flowchart TD
    LuaFile["Lua Script File"] --> HotReload{"HOTRELOAD_LUA_IN_EDITOR\nenabled?"}
    HotReload -- "Yes\n(Editor Mode)" --> FileSystemLoad["Load directly from filesystem"]
    HotReload -- "No" --> AssetBundleLoad["Load from Asset Bundle"]
    
    FileSystemLoad --> LuaExecution["Execute Lua Code"]
    AssetBundleLoad --> LuaExecution
    
    subgraph "LuaManager"
        HotReload
        FileSystemLoad
        AssetBundleLoad
        LuaExecution
    end
```

Sources: [Assets/Scripts/LuaCore/LuaManager.cs:31-32](), [Assets/Scripts/LuaCore/LuaManager.cs:214-242]()

The `LuaManager` class has a constant `HOTRELOAD_LUA_IN_EDITOR` (set to `true` by default) that enables direct loading of Lua scripts from the filesystem during editor play mode. This allows for immediate testing of script changes without rebuilding asset bundles.

## Project Structure Management

The project uses standard `.gitignore` files to manage which files are tracked by version control and which are excluded.

### Key Ignored Files

```mermaid
flowchart TD
    GitIgnore["Project .gitignore"] --> GeneratedFiles["Generated Files"]
    GitIgnore --> BuildFiles["Build Files"]
    GitIgnore --> TempFiles["Temporary Files"]
    GitIgnore --> ThirdParty["Third-party Packages"]
    
    GeneratedFiles --> XLuaGen["Assets/XLua/Gen/*"]
    GeneratedFiles --> StreamingAssets["Assets/StreamingAssets/*"]
    
    BuildFiles --> BuildFolders["build/, build_x64/, jyx2Win64Build/"]
    BuildFiles --> ModBuild["ModBuild/"]
    
    TempFiles --> UnityTempFolders["Library/, Temp/, Obj/, Logs/"]
    TempFiles --> DebugFiles["data/Debug/*, data/Cache/*"]
    TempFiles --> WpsTempFiles["~$*"]
    
    ThirdParty --> BrokenVector["Assets/BrokenVector*"]
```

Sources: [.gitignore:1-8](), [jyx2/.gitignore:1-84]()

The project uses a structured approach to version control exclusions, with separate rules for generated files, build outputs, temporary files, and third-party packages that don't need to be tracked.

## Editor Extensions

### Unity Toolbar Extensions

The project extends the Unity toolbar with custom buttons and functionality to improve workflow efficiency.

```mermaid
classDiagram
    class ToolbarExtender {
        +List~Action~ LeftToolbarGUI
        +List~Action~ RightToolbarGUI
        +OnGUI()
    }
    
    class ToolbarCallback {
        +Action OnToolbarGUI
        -OnUpdate()
        -OnGUI()
    }
    
    class CustomEditorTools {
        +SceneSwitchLeftButton
        +Jyx2MenuItems
    }
    
    ToolbarCallback -- ToolbarExtender: Provides toolbar access
    CustomEditorTools -- ToolbarExtender: Registers GUI actions
    
    note for ToolbarExtender "Framework for adding custom\nbuttons to Unity toolbar"
    note for CustomEditorTools "Project-specific toolbar extensions"
```

Sources: [Assets/Editor/ToolbarExtender/ToolbarExtender.cs:9-149](), [Assets/Editor/ToolbarExtender/ToolbarCallback.cs:14-80](), [Assets/Editor/SceneSwitcher.cs:1-43]()

The toolbar extension system consists of:

1. `ToolbarCallback` - Hooks into the Unity editor's toolbar using reflection
2. `ToolbarExtender` - Provides a framework for adding custom GUI elements to the left and right sides of the toolbar
3. Custom implementations like `SceneSwitchLeftButton` that add specific functionality to the toolbar

## Global Asset Configuration

The project includes a `GlobalAssetConfig` asset that centralizes configuration for development, including:

- Starting mod configuration
- Root Lua file references
- Default animation clips
- Default animator controllers
- Camera prefabs and settings
- Cached prefabs for development

Sources: [Assets/Resources/GlobalAssetConfig.asset:1-55]()

## Summary

The development tools in the Jyx2 project create an efficient workflow by providing:

1. Quick navigation to important resources and scenes
2. Streamlined build processes for multiple platforms
3. Lua hot-reloading for faster iteration
4. Custom editor extensions including toolbar modifications
5. Centralized asset configuration

These tools significantly improve developer productivity and maintain consistency across the project's many systems and assets.

---

# Page: Editor Extensions

# Editor Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- jyx2/.gitignore
- jyx2/Assets/Editor/BuildTools.meta
- jyx2/Assets/Editor/BuildTools/Jyx2BuildTool.cs
- jyx2/Assets/Editor/BuildTools/Jyx2BuildTool.cs.meta
- jyx2/Assets/Editor/Jyx2MenuItems.cs
- jyx2/Assets/Editor/Jyx2MenuItems.cs.meta
- jyx2/Assets/Editor/Rotate_Terrain.cs.meta
- jyx2/Assets/Editor/SceneSwitcher.cs
- jyx2/Assets/Editor/SceneSwitcher.cs.meta
- jyx2/Assets/Editor/ToolbarExtender.meta
- jyx2/Assets/Editor/ToolbarExtender/ToolbarCallback.cs
- jyx2/Assets/Editor/ToolbarExtender/ToolbarCallback.cs.meta
- jyx2/Assets/Editor/ToolbarExtender/ToolbarExtender.cs
- jyx2/Assets/Editor/ToolbarExtender/ToolbarExtender.cs.meta
- jyx2/Assets/Resources/GlobalAssetConfig.asset
- jyx2/Assets/Scripts/LuaCore/LuaManager.cs

</details>



## Purpose and Scope

This document covers the Unity editor extensions implemented in the Jyx2 (金庸群侠传3D重制版) project. These extensions enhance developer productivity by providing quick access to important assets, scenes, and tools. The focus is on custom editor menus, toolbar extensions, and utility functions that streamline the development workflow.

For information about the Skill Editor tool specifically, see [Skill Editor](#7.2).

## Overview of Editor Extensions

The Jyx2 codebase includes several Unity editor extensions that make development more efficient:

1. **Quick Navigation Menu** - Custom menu items for navigating to important project assets
2. **Toolbar Extensions** - Additional buttons in the Unity editor toolbar
3. **Scene Switching Utilities** - Helpers for quickly switching between scenes

```mermaid
graph TD
    subgraph "Jyx2 Editor Extensions"
        QN["Quick Navigation Menu Items"]
        TB["Toolbar Extensions"]
        SS["Scene Switcher"]
        BT["Build Tools"]
    end
    
    QN --> |"provides access to"| A["Game Scripts"]
    QN --> |"provides access to"| B["Character Models"]
    QN --> |"provides access to"| C["Game Resources"]
    QN --> |"provides access to"| D["Skill Editor"]
    
    TB --> |"extends"| E["Unity Toolbar"]
    SS --> |"simplifies switching to"| F["Game Scenes"]
    BT --> |"automates"| G["Build Process"]
    
    E --> |"includes"| SS
```

Sources: 
- [Assets/Editor/Jyx2MenuItems.cs:1-101]()
- [Assets/Editor/SceneSwitcher.cs:1-43]()
- [Assets/Editor/ToolbarExtender/ToolbarExtender.cs:1-150]()
- [Assets/Editor/BuildTools/Jyx2BuildTool.cs:1-301]()

## Quick Navigation Menu Items

The project implements a comprehensive set of menu items under "项目快速导航" (Project Quick Navigation) to provide direct access to important project assets and tools.

```mermaid
graph LR
    subgraph "项目快速导航 Menu"
        SkillEditor["技能编辑器"]
        AllModels["全模型预览"]
        subgraph "游戏事件脚本"
            EventsGraph["蓝图脚本"]
            LuaScripts["lua脚本"]
        end
        subgraph "资源"
            RoleHeads["角色头像"]
            RoleModels["角色模型(FBX)"]
            RolePrefabs["角色预设(Prefabs)"]
            RoleAnimations["角色动作(Animation)"]
            AnimControllers["角色动作控制器"]
            ItemIcons["道具图标"]
            Music["音乐"]
            SoundEffects["音效"]
        end
    end
    
    SkillEditor --> |"opens"| SE["Jyx2SkillEditor.unity"]
    AllModels --> |"opens"| AM["AllModels.unity"]
    EventsGraph --> |"navigates to"| EG["EventsGraph README"]
    LuaScripts --> |"reveals"| LS["Lua Scripts Folder"]
    RoleHeads --> |"navigates to"| RH["Character Portraits"]
    RoleModels --> |"navigates to"| RM["3D Models README"]
    RolePrefabs --> |"navigates to"| RP["Character Prefabs"]
    ItemIcons --> |"navigates to"| II["Item Icons"]
    Music --> |"navigates to"| MU["Music Files"]
    SoundEffects --> |"navigates to"| SE2["Sound Effect Files"]
```

These menu items make it easy to navigate to specific assets and documentation within the project. The `Jyx2MenuItems` class implements these menu items using Unity's `MenuItem` attribute.

Key menu items include:

| Menu Item | Function | Target Path |
|-----------|----------|-------------|
| 技能编辑器 (Skill Editor) | Opens the skill editor scene | Assets/Jyx2Tools/Jyx2SkillEditor.unity |
| 全模型预览 (All Models Preview) | Opens the model preview scene | Assets/3D/AllModels.unity |
| 游戏事件脚本/蓝图脚本 (Event Graph Scripts) | Opens the event graph README | Assets/BuildSource/EventsGraph/README.txt |
| 游戏事件脚本/lua脚本 (Lua Scripts) | Opens the Lua scripts folder | data/lua/jygame |
| 资源/角色头像 (Character Portraits) | Navigates to the character portraits | Assets/BuildSource/head/0.png |
| 资源/角色模型(FBX) (Character Models) | Opens the models README | Assets/3D/Jyx2RoleModels/Models/README.txt |
| 资源/角色预设(Prefabs) (Character Prefabs) | Opens the prefabs documentation | Assets/BuildSource/ModelCharacters/角色预设说明.txt |

Sources:
- [Assets/Editor/Jyx2MenuItems.cs:21-91]()

### Navigation Utility Function

The `Jyx2MenuItems` class includes a utility method `NavigateToPath` that handles the actual navigation to assets:

```csharp
public static void NavigateToPath(string path)
{
    UnityEngine.Object obj = AssetDatabase.LoadAssetAtPath(path, typeof(UnityEngine.Object));
    Selection.activeObject = obj;
    EditorGUIUtility.PingObject(obj);
}
```

This function loads the specified asset, sets it as the active selection, and highlights it in the Project window.

Sources:
- [Assets/Editor/Jyx2MenuItems.cs:93-98]()

## Toolbar Extensions

The project extends the Unity editor toolbar using the `ToolbarExtender` framework. This allows adding custom buttons to the left and right sides of the editor toolbar.

```mermaid
flowchart TD
    subgraph "Toolbar Extension System"
        TC["ToolbarCallback"]
        TE["ToolbarExtender"]
        SS["SceneSwitcher"]
    end
    
    TC --> |"provides callback for"| Unity["Unity Editor Toolbar"]
    TE --> |"manages layout for"| Left["Left Side Extensions"]
    TE --> |"manages layout for"| Right["Right Side Extensions"]
    SS --> |"adds button to"| Left
    Left --> |"includes"| PlayButton["'P' Start Play Button"]
    
    PlayButton --> |"calls"| SceneHelper["SceneHelper.StartScene()"]
    SceneHelper --> |"loads"| GameStart["0_GameStart.unity"]
```

The `SceneSwitchLeftButton` class adds a "P" button to the left side of the toolbar. When clicked, this button starts the game by loading the main game scene.

Sources:
- [Assets/Editor/SceneSwitcher.cs:1-43]()
- [Assets/Editor/ToolbarExtender/ToolbarExtender.cs:1-150]()
- [Assets/Editor/ToolbarExtender/ToolbarCallback.cs:1-81]()

### Implementation Details

The toolbar extension system consists of three main components:

1. **ToolbarCallback**: Provides callbacks for the Unity editor toolbar's OnGUI method
2. **ToolbarExtender**: Manages the layout and rendering of left and right toolbar extensions
3. **SceneSwitchLeftButton**: Implements a specific button in the toolbar

The `SceneSwitchLeftButton` class registers its `OnToolbarGUI` method with `ToolbarExtender.LeftToolbarGUI` to add the "P" button to the left side of the toolbar.

Sources:
- [Assets/Editor/ToolbarExtender/ToolbarCallback.cs:14-79]()
- [Assets/Editor/ToolbarExtender/ToolbarExtender.cs:10-148]()
- [Assets/Editor/SceneSwitcher.cs:26-42]()

## Build Tools

The project includes custom build tools to automate the build process for different platforms.

```mermaid
flowchart TD
    subgraph "Jyx2BuildTool"
        Build["BuildPlayer()"]
        SetParams["SetBuildParams()"]
        InternalBuild["InternalBuildPkg()"]
    end
    
    BuildForAndroid["BuildForAndroid()"] --> Build
    BuildForiOS["BuildForiOS()"] --> Build
    BuildForWindows["BuildForWindows()"] --> Build
    
    Build --> |"1. checks scenes"| CheckScenes["CheckScenesInBuildValid()"]
    Build --> |"2. switches platform"| SwitchPlatform["SwitchActiveBuildTarget()"]
    Build --> |"3. builds asset bundles"| BuildAB["BuildAssetBundles()"]
    Build --> |"4. sets parameters"| SetParams
    Build --> |"5. builds package"| InternalBuild
    
    InternalBuild --> |"1. sets output path"| OutputPath["Get BUILD_PATH"]
    InternalBuild --> |"2. gets scenes"| Scenes["Get active scenes"]
    InternalBuild --> |"3. configures options"| Options["Set build options"]
    InternalBuild --> |"4. generates Lua wrappers"| GenLua["Generate Lua wrappers"]
    InternalBuild --> |"5. builds player"| BuildPipeline["BuildPipeline.BuildPlayer()"]
```

The `Jyx2BuildTool` class provides methods for building the game for different platforms:

| Method | Target Platform |
|--------|-----------------|
| BuildForAndroid() | Android |
| BuildForiOS() | iOS |
| BuildForWindows() | Windows (64-bit) |

The build process includes:

1. Checking that all scenes in the build settings are valid
2. Switching to the target platform if necessary
3. Building asset bundles
4. Setting build parameters (version, signing, etc.)
5. Generating Lua wrappers
6. Building the final package

Sources:
- [Assets/Editor/BuildTools/Jyx2BuildTool.cs:26-39]()
- [Assets/Editor/BuildTools/Jyx2BuildTool.cs:50-187]()

### Environment Variables

The build system uses environment variables to configure the build process:

| Environment Variable | Purpose |
|----------------------|---------|
| CS_DEF_SYMBOL | Scripting define symbols to add |
| DEVLOPMENT | Enable development build |
| IS_MONO | Use Mono scripting backend |
| BUILD_PATH | Output path for the build |
| DistributionSign | Whether to use distribution signing |

Sources:
- [Assets/Editor/BuildTools/Jyx2BuildTool.cs:13-20]()
- [Assets/Editor/BuildTools/Jyx2BuildTool.cs:253-297]()

## Integration with Development Workflow

The editor extensions integrate with the development workflow to support both Lua and C# development within the Jyx2 framework.

```mermaid
flowchart LR
    subgraph "Development Workflow"
        QuickNav["Quick Navigation Menu"]
        ToolbarExt["Toolbar Extensions"]
        BuildSystem["Build System"]
    end
    
    subgraph "Lua Development"
        LuaEdit["Edit Lua Scripts"]
        LuaTest["Test Lua Scripts"]
    end
    
    subgraph "C# Development"
        CSharpEdit["Edit C# Code"]
        CSharpTest["Test C# Code"]
    end
    
    QuickNav --> |"provides access to"| LuaEdit
    QuickNav --> |"provides access to"| CSharpEdit
    
    ToolbarExt --> |"enables quick testing with"| PlayButton["'P' Button"]
    PlayButton --> LuaTest
    PlayButton --> CSharpTest
    
    LuaTest --> |"uses"| LuaHotReload["Hot Reload in Editor"]
    BuildSystem --> |"generates"| LuaWrappers["Lua Wrappers"]
    BuildSystem --> |"packages"| FinalBuild["Final Build"]
```

### Lua Hot Reload

The project supports hot reloading of Lua scripts in the editor, which allows for rapid iteration without restarting the game:

```csharp
public const bool HOTRELOAD_LUA_IN_EDITOR = true;
```

When `HOTRELOAD_LUA_IN_EDITOR` is true, the system will load Lua files directly from the filesystem in editor mode, rather than from asset bundles:

```csharp
if (HOTRELOAD_LUA_IN_EDITOR && Application.isEditor)
{
    var curMod = RuntimeEnvSetup.CurrentModConfig.ModId;
    return File.ReadAllBytes($"Assets/Mods/{curMod}/Lua/" + path + ".lua");
}
```

Sources:
- [Assets/Scripts/LuaCore/LuaManager.cs:32]()
- [Assets/Scripts/LuaCore/LuaManager.cs:216-220]()

## Conclusion

The Editor Extensions in Jyx2 provide a comprehensive set of tools to enhance developer productivity. From quick navigation menus to customized toolbar buttons and build automation, these extensions streamline the development process for both C# and Lua programming within the Unity editor.

The system is designed to be extensible, allowing for additional functionality to be added as needed. The integration with Unity's editor API ensures that the extensions work seamlessly with the standard Unity workflow.

---

# Page: Skill Editor

# Skill Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/Jyx2Tools/Jyx2SkillEditor.unity
- jyx2/Assets/VFX/EffectsPackage/EffectPackage/ArtRes/Effect/Prefabs/Skill-Direct-Red.prefab

</details>



## Purpose and Overview

The Skill Editor is a specialized development tool within the Jyx2 framework that enables developers and modders to create, modify, and test character skills in a visual environment. It provides a comprehensive interface for defining skill properties, effects, areas of impact, and testing functionality within a simulated battle environment.

For information about how these skills are used during gameplay, see [Battle System](#5) and [Skills and Effects](#5.3).

## Scene Architecture

The Skill Editor is implemented as a Unity scene that contains several key components that facilitate skill creation and testing:

```mermaid
graph TD
    SkillEditorScene["Skill Editor Scene"] --> BattleboxRoot["BattleboxRoot"]
    SkillEditorScene --> GridSystem["Grid System"]
    SkillEditorScene --> NavMeshSystem["NavMesh System"]
    SkillEditorScene --> EnvironmentElements["Environment Elements"]
    
    BattleboxRoot --> BattleSimulation["Battle Simulation"]
    GridSystem --> PositionCubes["Position Cubes"]
    GridSystem --> AreaVisualization["Area Visualization"]
    NavMeshSystem --> CharacterMovement["Character Movement Simulation"]
    EnvironmentElements --> Trees["Trees"]
    EnvironmentElements --> Vegetation["Vegetation"]
```

Sources: `jyx2/Assets/Jyx2Tools/Jyx2SkillEditor.unity:1306-1326`, `jyx2/Assets/Jyx2Tools/Jyx2SkillEditor.unity:125-126`

## Grid System

The Skill Editor employs a sophisticated grid system that forms the foundation for skill design. This system consists of numerous cube objects arranged in a grid pattern that serves multiple purposes:

1. **Battle Position Visualization**: Represents valid positions for characters in combat
2. **Skill Area Definition**: Allows designers to define and visualize areas of effect
3. **Targeting System**: Enables testing of targeting mechanisms for different skill types

The grid objects are primarily invisible during runtime but provide crucial visual feedback during the skill design process.

Sources: `jyx2/Assets/Jyx2Tools/Jyx2SkillEditor.unity:219-300`, `jyx2/Assets/Jyx2Tools/Jyx2SkillEditor.unity:533-626`, `jyx2/Assets/Jyx2Tools/Jyx2SkillEditor.unity:1006-1075`

## Integration with Game Systems

The Skill Editor is tightly integrated with several core components of the Jyx2 framework:

```mermaid
graph TD
    SkillEditor["Skill Editor"] --> SkillDefinitions["Skill Definitions"]
    SkillEditor --> BattleBoxManager["BattleBoxManager"]
    
    SkillDefinitions --> GameRuntimeData["GameRuntimeData"]
    SkillDefinitions --> LuaConfigTables["Lua Config Tables"]
    
    GameRuntimeData --> RoleInstance["RoleInstance"]
    RoleInstance --> SkillInstance["SkillInstance"]
    
    BattleBoxManager --> BattleSystem["Battle System"]
    BattleSystem --> SkillExecution["Skill Execution"]
    SkillExecution --> EffectCalculation["Effect Calculation"]
    SkillExecution --> AnimationPlayback["Animation Playback"]
```

Sources: Core Architecture Overview diagram, Scripting and Data Flow diagram, Game Systems Integration diagram

## Skill Data Structure

Skills in the Jyx2 system follow a structured data format that defines their behavior and effects. While the exact implementation details aren't directly visible in the scene file, the skill data model likely includes:

| Property | Type | Description |
|----------|------|-------------|
| ID | Integer | Unique identifier for the skill |
| Name | String | Display name of the skill |
| Description | String | Explanation of the skill's effects |
| MP Cost | Integer | Magic points required to use the skill |
| Target Type | Enum | Self, Single, Area, All, etc. |
| Effects | Array | List of effects produced (damage, healing, status, etc.) |
| Range | Integer | Distance the skill can reach |
| Area Pattern | Pattern | Shape of the affected area (line, cone, circle, etc.) |
| Animation | Reference | Visual effects displayed during execution |
| Script | Reference | Optional Lua script for custom behavior |

Sources: Inferred from game context and system diagrams

## Technical Implementation

The Skill Editor's functionality is implemented through C# scripts attached to the scene's GameObjects. The primary script appears to be referenced at line 1967:

```
m_Script: {fileID: 11500000, guid: 6a0ead122ae9aba4b8517dc2810d8009, type: 3}
```

This script likely handles the core editor functionality, including skill property modification, effect configuration, and test simulation.

The scene also utilizes Unity's NavMesh system, which suggests that character movement simulation is an important aspect of skill design and testing:

```
m_NavMeshData: {fileID: 23800000, guid: f9af13ac78a60e843b6c9668326a3e22, type: 2}
```

Sources: `jyx2/Assets/Jyx2Tools/Jyx2SkillEditor.unity:1967-1969`, `jyx2/Assets/Jyx2Tools/Jyx2SkillEditor.unity:125-126`

## Workflow

A typical workflow in the Skill Editor involves several stages:

1. **Skill Selection/Creation**: Choose an existing skill to modify or create a new one
2. **Property Definition**: Set basic properties like name, description, and MP cost
3. **Effect Configuration**: Define what the skill does to targets (damage, healing, status effects)
4. **Area Configuration**: Use the grid system to define the skill's area of effect
5. **Animation Selection**: Choose or create visual effects for the skill
6. **Testing**: Simulate the skill in the battle environment
7. **Finalization**: Save the skill for use in the game

```mermaid
sequenceDiagram
    participant Developer
    participant SkillEditor
    participant GridSystem
    participant BattleSimulation
    participant DataStore
    
    Developer->>SkillEditor: Open editor
    Developer->>SkillEditor: Create/select skill
    Developer->>SkillEditor: Define properties
    Developer->>SkillEditor: Configure effects
    SkillEditor->>GridSystem: Visualize area of effect
    Developer->>SkillEditor: Adjust area settings
    Developer->>BattleSimulation: Test skill
    BattleSimulation->>SkillEditor: Return results
    Developer->>SkillEditor: Make adjustments
    SkillEditor->>DataStore: Save skill definition
```

Sources: Inferred from scene structure and system context

## Best Practices

When working with the Skill Editor, consider these best practices:

1. **Balance**: Carefully balance MP cost, cooldown, and effect potency
2. **Visual Clarity**: Ensure the skill's area of effect is clearly visible and intuitive
3. **Performance**: Be mindful of performance impacts for complex skill effects
4. **Progression**: Design skills that scale appropriately with character progression
5. **Variety**: Create diverse skills that encourage strategic gameplay
6. **Testing**: Test skills thoroughly in different battle scenarios and environments

Sources: General game development principles

## Troubleshooting

Common issues when working with the Skill Editor:

| Issue | Potential Cause | Solution |
|-------|----------------|----------|
| Grid visualization not appearing | Grid system not initialized | Restart the editor or reload the scene |
| Skill effects not applying | Effect parameters incorrectly set | Verify all effect parameters and target settings |
| Battle simulation crashes | Invalid skill configuration | Check for null references or invalid value ranges |
| Changes not persisting | Skill not properly saved | Ensure you save skill definitions after modification |
| Visual effects misaligned | Animation reference issues | Verify animation references and positioning |

Sources: Inferred from typical Unity development issues

This documentation is based on analysis of the Skill Editor scene file and the overall system architecture of Jyx2. Some aspects of the editor's functionality are inferred from context rather than directly observed in the code.

---

# Page: Sample Mods

# Sample Mods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/SAMPLE/BuildSource/head/101.png
- jyx2/Assets/Mods/SAMPLE/BuildSource/head/60.png
- jyx2/Assets/Mods/SAMPLE/Lua/0.lua
- jyx2/Assets/Mods/SAMPLE/Lua/102.lua
- jyx2/Assets/Mods/SAMPLE/Lua/2.lua
- jyx2/Assets/Mods/SAMPLE/Lua/618.lua
- jyx2/Assets/Mods/SAMPLE/Lua/619.lua
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/00_mochuanlinju.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/01_moqiaoshanzhuang.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/02_wanzhushuyuan.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/03_chaensi.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/04_zhongmingge.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/06_jiangjunfu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/07_yingsugu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/08_gezilou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/09_niutouling.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/09_niutouling/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/10_binhumaolu.unity
- jyx2/Assets/Mods/SAMPLE/Terrain/05_yilinlou.asset
- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/xiastart_roguelike/Lua/init.lua
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12.unity
- jyx2/Assets/Mods/xiastart_roguelike/Maps/GameMaps/0_wumingshangu.unity

</details>



The Jyx2 (金庸群侠传3D重制版) project includes sample mods that demonstrate the modding capabilities of the framework. This document provides an overview of the included sample mods, their structure, and key features. For information about creating your own mods, see [Mod Configuration](#4.2).

## Overview of Sample Mods

Jyx2 comes with two main sample mods:

1. **SAMPLE Mod** - A story-driven traditional RPG experience
2. **Roguelike Mod** - A roguelike gameplay variant with procedurally generated battles

These mods demonstrate different approaches to gameplay and show how the modding system can be used to create varied experiences within the same framework.

### Mod Structure Diagram

```mermaid
graph TD
    subgraph "Mods Directory"
        SAMPLE["SAMPLE Mod"]
        Roguelike["xiastart_roguelike Mod"]
    end
    
    SAMPLE --> SAMPLE_Maps["Maps/GameMaps/*.unity"]
    SAMPLE --> SAMPLE_Lua["Lua/*.lua"]
    SAMPLE --> SAMPLE_BuildSource["BuildSource/RELEASE_NOTE.txt"]
    
    Roguelike --> Roguelike_Maps["Maps/GameMaps/0_wumingshangu.unity"]
    Roguelike --> Roguelike_Lua["Lua/wumingshangu.lua"]
    Roguelike --> Roguelike_BattleMaps["Maps/BattlesMaps/Jyx2Battle_*.unity"]
    Roguelike --> Roguelike_BuildSource["BuildSource/RELEASE_NOTE.txt"]
    
    SAMPLE_Maps --> MapScenes["Multiple Game Scenes<br>00_mochuanlinju<br>01_moqiaoshanzhuang<br>etc."]
    SAMPLE_Lua --> LuaScripts["Story & Event Scripts<br>0.lua<br>618.lua<br>619.lua<br>etc."]
    
    Roguelike_Lua --> RoguelikeScript["Battle Generation<br>Enemy Scaling<br>Reward System"]
```

Sources:
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/
- jyx2/Assets/Mods/SAMPLE/Lua/
- jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/xiastart_roguelike/Maps/GameMaps/0_wumingshangu.unity
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12.unity
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua
- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt

## SAMPLE Mod

The SAMPLE mod is a traditional story-based RPG experience that showcases the core gameplay of Jyx2. It serves as a reference implementation for mod creators.

### Map Structure

The SAMPLE mod contains multiple map scenes representing different locations in the game world:

| Map Scene File | Description |
|----------------|-------------|
| 00_mochuanlinju.unity | Mo Chuan Lin Residence |
| 01_moqiaoshanzhuang.unity | Mo Qiao Mountain Manor |
| 02_wanzhushuyuan.unity | Wan Zhu Academy |
| 03_chaensi.unity | Cha En Temple |
| 04_zhongmingge.unity | Zhong Ming Pavilion |
| 05_yilinlou.unity | Yi Lin Tower |
| 06_jiangjunfu.unity | General's Mansion |
| 07_yingsugu.unity | Ying Su Valley |
| 08_gezilou.unity | Ge Zi Tower |
| 09_niutouling.unity | Niu Tou Mountain |
| 10_binhumaolu.unity | Lakeside Path |

Each map contains game objects for:
- Terrain and environmental elements
- Interactive NPCs
- Event triggers
- Navigation meshes for character movement

Sources:
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/00_mochuanlinju.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/01_moqiaoshanzhuang.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/02_wanzhushuyuan.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/03_chaensi.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/04_zhongmingge.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/06_jiangjunfu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/07_yingsugu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/08_gezilou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/09_niutouling.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/10_binhumaolu.unity

### Lua Scripts

The SAMPLE mod includes Lua scripts that control game events, dialogues, and story progression:

```mermaid
graph LR
    subgraph "Event Scripting"
        Start["Game Event Triggered"] --> LuaScript["Lua Script Executed"]
        LuaScript --> DialogEvents["Character Dialogue<br>Talk() function"]
        LuaScript --> BattleEvents["Battle Events<br>TryBattle() function"]
        LuaScript --> SceneManipulation["Scene Manipulation<br>jyx2_ReplaceSceneObject()"]
        LuaScript --> StateManagement["Game State Management<br>ModifyEvent()"]
    end
```

For example, script `0.lua` shows the game's introduction:

[jyx2/Assets/Mods/SAMPLE/Lua/0.lua:1-26]()

This script uses the following key functions:
- `ScreenVignette()` - Controls screen effects
- `Talk()` - Displays character dialogue
- `jyx2_ReplaceSceneObject()` - Manipulates scene objects
- `jyx2_PlayTimelineSimple()` - Plays cinematic sequences

Script `618.lua` demonstrates a more complex battle scenario and choice-driven narrative:

[jyx2/Assets/Mods/SAMPLE/Lua/618.lua:1-53]()

This script showcases:
- Battle initiation with `TryBattle()`
- Scene object manipulation with `jyx2_ReplaceSceneObject()`
- Player choices with `ShowSelectPanel()`
- Game ending handling with cutscenes and menu returns

Sources:
- jyx2/Assets/Mods/SAMPLE/Lua/0.lua
- jyx2/Assets/Mods/SAMPLE/Lua/618.lua
- jyx2/Assets/Mods/SAMPLE/Lua/619.lua

### Development Timeline

The SAMPLE mod has been continuously improved, as shown in its release notes:

| Date | Key Updates |
|------|-------------|
| 2022-12-06 | Fixed connection issues in Ge Zi Tower rooms |
| 2022-12-05 | Fixed path issues, animations, and map bugs |
| 2022-12-03 | Performance optimizations for mobile platforms |
| 2022-10-08 | Added Niu Niu Niu side quest |
| 2022-10-05 | Added Xu Ji side quest |
| 2022-10-01 | Added AI medical system |
| 2022-09-25 | Added sword skills acquisition |
| 2022-09-24 | Added Tong Si Er side quest |
| 2022-09-03 | Added Tao Liu Yi's memories and ending animations |

Sources:
- jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt

## Roguelike Mod

The Roguelike mod demonstrates how to create a completely different gameplay style within the Jyx2 framework, featuring procedurally generated battles and roguelike progression.

### Core Features

The Roguelike mod implements:
- Procedurally generated battles with scaling difficulty
- Dynamic enemy generation based on player level
- A reward system offering items, skill books, or companions
- Automatic saving to prevent save scumming

### Roguelike Gameplay Flow

```mermaid
flowchart TD
    StartGame["Start Game in<br>Nameless Valley"] --> TalkToNPC["Talk to NPC (South Sage)"]
    TalkToNPC --> StartBattle["Start Next Battle"]
    StartBattle --> GenerateEnemies["Generate Random Enemies<br>Based on Level"]
    GenerateEnemies --> BattleScene["Battle Scene"]
    BattleScene --> BattleResult{"Victory?"}
    BattleResult -->|"Yes"| AutoSave["Auto Save Game"]
    BattleResult -->|"No"| GameOver["Game Over"]
    AutoSave --> Rewards["Choose Reward:<br>Equipment, Book,<br>or Companion"]
    Rewards --> LevelUp["Level Increased"]
    LevelUp --> TalkToNPC
```

Sources:
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua
- jyx2/Assets/Mods/xiastart_roguelike/Maps/GameMaps/0_wumingshangu.unity
- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt

### Key Script Function: Enemy Generation

The heart of the Roguelike mod is its enemy generation system:

[jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:75-89]()

The system creates enemies based on the current level:

[jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:93-138]()

Key features of this system:
- Randomly selects character IDs from the base game
- Clones and modifies them to fit the current level
- Scales character stats and skills based on level
- Adds additional skills at higher levels
- Ensures skills don't break animation systems

### Reward System

After each battle, players can choose from one of three rewards:

[jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:253-292]()

Rewards include:
- Equipment items
- Martial arts skill books
- New companion characters (on odd-numbered levels only)

All rewards scale with the player's current level, and the game automatically saves after each reward selection to prevent save scumming.

Sources:
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua

### Development Timeline

The Roguelike mod has been under active development:

| Date | Updates |
|------|---------|
| 2023-01-07 | Removed character-specific skill learning restrictions |
| 2023-01-03 | Fixed unlimited potion consumption bug |
| 2022-12-16 | Fixed battle freeze issues |
| 2022-12-15 | Adjusted difficulty and improved auto-battle speed |
| 2022-12-14 | Fixed package dependencies and gameplay balance |
| 2022-12-08 | Initial development |

Sources:
- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt

## Comparison of Mod Types

The following table compares the key differences between the two sample mods:

| Feature | SAMPLE Mod | Roguelike Mod |
|---------|------------|---------------|
| Gameplay Style | Story-driven traditional RPG | Procedural roguelike |
| Maps | Multiple detailed locations | Single main hub location |
| Progression | Linear narrative with choices | Level-based random battles |
| Content Focus | Character interactions and story | Combat and character building |
| Saving System | Manual saves | Forced auto-saves |
| Replayability | Based on story choices | Procedural content variation |
| Enemy Design | Pre-designed encounters | Dynamically generated |
| Reward System | Story-based | Choice of three rewards after each battle |

## Using Sample Mods as References

These sample mods provide valuable reference material for creating your own mods:

1. **For story-driven mods**: Study the SAMPLE mod's Lua scripts to learn how to:
   - Create character dialogues
   - Implement choice-driven narratives
   - Design battle encounters
   - Manipulate scene objects
   - Create cinematics

2. **For procedural/roguelike mods**: Analyze the Roguelike mod to understand:
   - Dynamic enemy generation
   - Scaling difficulty systems
   - Reward structures
   - Auto-save mechanisms
   - Replayable content design

These mods demonstrate the flexibility of the Jyx2 modding system and provide a solid foundation for creating your own unique gameplay experiences.

---

# Page: SAMPLE Mod

# SAMPLE Mod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/SAMPLE/BuildSource/head/101.png
- jyx2/Assets/Mods/SAMPLE/BuildSource/head/60.png
- jyx2/Assets/Mods/SAMPLE/Lua/0.lua
- jyx2/Assets/Mods/SAMPLE/Lua/102.lua
- jyx2/Assets/Mods/SAMPLE/Lua/2.lua
- jyx2/Assets/Mods/SAMPLE/Lua/32.lua
- jyx2/Assets/Mods/SAMPLE/Lua/32.lua.meta
- jyx2/Assets/Mods/SAMPLE/Lua/33.lua
- jyx2/Assets/Mods/SAMPLE/Lua/33.lua.meta
- jyx2/Assets/Mods/SAMPLE/Lua/618.lua
- jyx2/Assets/Mods/SAMPLE/Lua/619.lua
- jyx2/Assets/Mods/SAMPLE/MainMenuBg.prefab
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/00_Battle.unity
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/00_Battle/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle.meta
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle.unity
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle.unity.meta
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle/NavMesh.asset.meta
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/03_Battle.unity
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/04_Battle.unity
- jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/05_Battle.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/00_mochuanlinju.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/01_moqiaoshanzhuang.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/02_wanzhushuyuan.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/03_chaensi.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/04_zhongmingge.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/06_jiangjunfu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/07_yingsugu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/08_gezilou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/09_niutouling.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/09_niutouling/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/10_binhumaolu.unity
- jyx2/Assets/Mods/SAMPLE/Terrain/05_yilinlou.asset
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12/NavMesh.asset
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12/NavMesh.asset.meta
- jyx2/Assets/Resources/Font/font.ttf

</details>



The SAMPLE Mod serves as the demonstration and baseline mod for the Jyx2 (金庸群侠传3D重制版) project. It provides a complete implementation of a wuxia story with characters, maps, battle scenarios, and scripting examples. This mod is intended to showcase the capabilities of the Jyx2 modding system and serve as a reference for mod creators. For information about creating custom mods, see [Mod Configuration](#4.2).

## 1. Overview

The SAMPLE Mod consists of a complete standalone story implementation featuring a protagonist named 莫穿林 (Mo Chuanlin) as the player character. It includes multiple locations, NPCs, battle scenarios, and story events programmed through Lua scripts.

```mermaid
graph TD
    subgraph "SAMPLE Mod Structure"
        ModRoot["SAMPLE Mod Root"]
        Maps["Maps"]
        Scripts["Lua Scripts"]
        UIAssets["UI Assets"]
        BuildSource["Build Source"]
        
        ModRoot --> Maps
        ModRoot --> Scripts
        ModRoot --> UIAssets
        ModRoot --> BuildSource
        
        Maps --> GameMaps["Game Maps (11 locations)"]
        Maps --> BattleMaps["Battle Maps"]
        
        Scripts --> StoryScripts["Story Scripts"]
        Scripts --> EventScripts["Event Scripts"]
        Scripts --> BattleScripts["Battle Scripts"]
        
        GameMaps --> Locations["Location Scenes (.unity)"]
        BattleMaps --> BattleScenes["Battle Scenes (.unity)"]
    end
```

Sources: `jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt`, `jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/`, `jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/`, `jyx2/Assets/Mods/SAMPLE/Lua/`

## 2. Map System

The SAMPLE Mod includes 11 distinct locations, each implemented as a Unity scene, along with dedicated battle maps. All maps feature NavMesh data for character movement and pathfinding.

### 2.1 Location Maps

| Map ID | Scene Name | Description |
|--------|------------|-------------|
| 00 | mochuanlinju | Mo Chuanlin's Residence - Starting location |
| 01 | moqiaoshanzhuang | Moqiao Mountain Villa |
| 02 | wanzhushuyuan | Wanzhu Academy |
| 03 | chaensi | Chaen Temple |
| 04 | zhongmingge | Zhongming Pavilion |
| 05 | yilinlou | Yilin Building |
| 06 | jiangjunfu | General's Mansion |
| 07 | yingsugu | Yingsu Valley (formerly Poppy Valley) |
| 08 | gezilou | Pigeon Tower |
| 09 | niutouling | Niutou Ridge |
| 10 | binhumaolu | Lakeside Cottage |

Each map contains:
- NavMesh data for navigation
- Trigger volumes for event activation
- NPCs and interactive objects
- Decorative elements and environment

```mermaid
graph TD
    subgraph "SAMPLE Map Structure"
        Map["Unity Scene (.unity)"]
        NavMesh["NavMesh Data"]
        EventTriggers["Event Triggers"]
        NPCs["NPC GameObjects"]
        Environment["Environment Objects"]
        
        Map --> NavMesh
        Map --> EventTriggers
        Map --> NPCs
        Map --> Environment
        
        EventTriggers --> EventPoints["Interaction Points"]
        EventTriggers --> SceneTriggers["Scene Transition Triggers"]
        
        NPCs --> Characters["Character Models"]
        NPCs --> Animations["Animation Controllers"]
        
        Environment --> Terrain["Terrain Data"]
        Environment --> Props["Props and Decorations"]
        Environment --> Lighting["Lighting Settings"]
    end
```

Sources: `jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/00_mochuanlinju.unity`, `jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou.unity`, `jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou/NavMesh.asset`, `jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/06_jiangjunfu.unity`

### 2.2 Battle Maps

The SAMPLE Mod includes dedicated battle maps used when combat is triggered. These maps are designed with a grid-based system for tactical turn-based combat.

| Map ID | Scene Name | Description |
|--------|------------|-------------|
| 00 | Battle | Primary battle arena |
| 01 | Battle | Alternative battle arena |

Sources: `jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/00_Battle.unity`, `jyx2/Assets/Mods/SAMPLE/Maps/BattlesMaps/01_Battle.unity`

## 3. Scripting System

The SAMPLE Mod uses Lua scripts to control story progression, events, dialogues, and battle scenarios. These scripts interact with the core game systems through the Jyx2LuaBridge.

### 3.1 Story Scripts

The SAMPLE Mod's narrative is primarily implemented through numbered Lua scripts that correspond to specific events or triggers. For example:

```mermaid
graph LR
    subgraph "Story Scripting Flow"
        EventTrigger["Event Trigger"] --> ScriptID["Lua Script ID"]
        ScriptID --> LuaScript["Lua Script Execution"]
        LuaScript --> DialogueSequence["Dialogue Sequence"]
        DialogueSequence --> ConditionalBranch["Conditional Branches"]
        ConditionalBranch --> GameStateChanges["Game State Changes"]
        ConditionalBranch --> BattleTrigger["Battle Trigger"]
        BattleTrigger --> BattleResult["Battle Result"]
        BattleResult --> StoryProgression["Story Progression"]
    end
```

The core story starts with script 0.lua, which sets up the protagonist's situation:

```
ScreenVignette(true)
Talk(100, "这……这不是我吗？");
Talk(100, "我为什么可以看到我自己？");
Talk(100, "我……我怎么死了？!");
Talk(100, "那……现在的我又是个啥？");
jyx2_ReplaceSceneObject("", "NPC/四蛇儿", "1");
Talk(101, "你好！");
Talk(100, "吓死我了，你是什么鬼？");
Talk(101, "我确实是鬼，但你可不是被我给吓死的，堂堂莫桥山庄掌门人，不要随便碰瓷。");
```

The script introduces the protagonist awakening to find themselves dead, and introduces character 101 (四蛇儿, "Four Snake"), establishing the supernatural premise of the story.

Sources: `jyx2/Assets/Mods/SAMPLE/Lua/0.lua`, `jyx2/Assets/Mods/SAMPLE/Lua/618.lua`, `jyx2/Assets/Mods/SAMPLE/Lua/619.lua`

### 3.2 Battle Scripts

Battle scripts handle combat encounters, enemy setup, and battle outcomes. A key example is script 618.lua, which involves a major confrontation:

```
Talk(180, "大人，您这招疾风烈焰掌杀伤力真是让在下大开眼界啊。");
Talk(61, "涂涂尔颂，你这招挑拨离间才玩得到位，这几个渡城的高手都被你弄废了，我今天还真是没打过瘾。");
Talk(180, "敌人已全部倒下，听大人指令。");
Talk(61, "屠城！");
jyx2_WalkFromTo(-1, 13);
Talk(0, "谁说全部倒下了？");
if TryBattle(61) == true then goto label0 end;
    Dead();
    do return end;
::label0::
    Talk(61, "没想到渡城还有这种高手，下次再来。");
```

The script showcases:
- Dialogue between NPCs (characters 180 and 61)
- Player character intervention
- Battle trigger with `TryBattle()` function
- Conditional branching based on battle outcome
- Game state changes based on outcome

Sources: `jyx2/Assets/Mods/SAMPLE/Lua/618.lua`

## 4. User Interface

The SAMPLE Mod includes custom UI elements that integrate with the core game UI system.

### 4.1 Main Menu Background

The SAMPLE Mod provides a custom main menu background to establish the mood and setting of the mod:

```mermaid
graph TD
    subgraph "MainMenuBg.prefab"
        Canvas["Canvas Root"] --> Panel["Background Panel"]
        Canvas --> TextPanel["Text Panel"]
        Canvas --> TitleText["Mod Title Text"]
        Panel --> BackgroundImage["Background Image"]
        TextPanel --> DescriptionText["Mod Description"]
    end
```

Sources: `jyx2/Assets/Mods/SAMPLE/MainMenuBg.prefab`

## 5. Content and Story Elements

The SAMPLE Mod includes a complete story with multiple branches and side quests.

### 5.1 Main Storyline

The story revolves around protagonist 莫穿林 (Mo Chuanlin), who discovers he has died and must navigate between the living and spirit worlds. Key story elements include:

- A supernatural premise with the protagonist confronting his own death
- Spirit guide character (四蛇儿, "Four Snake")
- A conflict involving a city under threat
- Final choice between living as 莫穿林 or as 陶六一 (Tao Liuyi)

```mermaid
graph TD
    subgraph "Main Story Flow"
        Start["Protagonist Awakens to Death"]
        Introduction["Four Snake Introduction"]
        Quest["Main Quest Line"]
        Conflict["City Conflict"]
        Battle["Key Battles"]
        Choice["Final Choice"]
        Ending1["莫穿林 Ending"]
        Ending2["陶六一 Ending"]
        
        Start --> Introduction
        Introduction --> Quest
        Quest --> Conflict
        Conflict --> Battle
        Battle --> Choice
        Choice -->|"Choose 莫穿林"| Ending1
        Choice -->|"Choose 陶六一"| Ending2
    end
```

Sources: `jyx2/Assets/Mods/SAMPLE/Lua/0.lua`, `jyx2/Assets/Mods/SAMPLE/Lua/618.lua`

### 5.2 Side Quests

The SAMPLE Mod includes several side quests that expand the world and character development:

| Side Quest | Description |
|------------|-------------|
| 牛妞妞支线 | Niu Niuniu's side story |
| 虚寂支线 | The Void side story |
| 童四二支线 | Tong Si'er's side story |
| AI医疗 | The AI Medical side story |
| 陶六一的记忆 | Tao Liuyi's Memories |

The story appears to culminate in a dramatic choice and ending animations:

```
Talk(101, "重返人间有两种方式。第一种，就是保持你现在的灵魂，以陶六一的身躯继续活下去。");
Talk(0, "那第二种呢？");
Talk(101, "第二种，陶六一的灵魂和肉体都会复活过来，但是你莫穿林的灵魂会彻底消失。");
Talk(101, "没错，换句话说，你能选择的，就是以莫穿林的灵魂活下去，还是以陶六一的灵魂活下去。");

if ShowSelectPanel(0, "请选择以谁的灵魂活下去？", {"莫穿林的灵魂", "陶六一的灵魂"}) == 1 then goto label1 end;
    Talk(0, "以莫穿林的灵魂活下去。");
    PlayMusic(1);
    jyx2_PlayTimelineSimple("[Timeline]6_选择莫穿林的灵魂", false, "", true);
```

Sources: `jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt`, `jyx2/Assets/Mods/SAMPLE/Lua/618.lua`

## 6. Technical Integration

The SAMPLE Mod integrates with the Jyx2 engine through the Mod System architecture. It loads resources through the resource loading system and renders maps using Unity's scene system.

### 6.1 Integration with Mod System

```mermaid
graph TD
    subgraph "SAMPLE Mod Integration"
        ModSystem["Mod Management System"] --> ModLoader["MOD Loader"]
        ModLoader --> SampleModSettings["SAMPLE ModSetting"]
        
        SampleModSettings --> Maps["SAMPLE Game Maps"]
        SampleModSettings --> Scripts["SAMPLE Lua Scripts"]
        SampleModSettings --> Resources["SAMPLE Resources"]
        
        Maps --> UnityScenes["Unity Scene Files"]
        Scripts --> LuaFiles["Lua Script Files"]
        Resources --> UI["UI Prefabs"]
        Resources --> Models["Character Models"]
        Resources --> Animations["Animations"]
        
        GameResLoader["Resource Loader"] --> Maps
        GameResLoader --> Scripts
        GameResLoader --> Resources
        
        LuaBridge["Jyx2 Lua Bridge"] --> Scripts
    end
```

The SAMPLE Mod uses the standard mod integration points provided by the Jyx2 engine:

1. Maps are loaded through the Resource Loader system
2. Scripts are executed through the Lua Bridge 
3. UI elements are integrated through Unity's UI system
4. Character animations and models are loaded through the standard asset loading pipeline

Sources: `jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/`, `jyx2/Assets/Mods/SAMPLE/Lua/`, `jyx2/Assets/Mods/SAMPLE/MainMenuBg.prefab`

### 6.2 Event System

The SAMPLE Mod uses the Jyx2 event system extensively to create interactive experiences. Events are placed in scenes and triggered by player proximity or interaction:

```mermaid
graph LR
    subgraph "Event Triggering System"
        EventObject["Event Game Object"]
        BoxCollider["Box Collider"]
        EventScript["Event Script Component"]
        LuaScriptID["Lua Script ID"]
        EventTrigger["Event Trigger"]
        
        EventObject --> BoxCollider
        EventObject --> EventScript
        EventScript --> LuaScriptID
        BoxCollider --> EventTrigger
        EventTrigger --> LuaScriptID
    end
```

In the game map files, event objects are defined with the `MonoBehaviour` component that links to the event system. For example, in the `jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/06_jiangjunfu.unity` file, event points are setup with specific event IDs that connect to Lua scripts.

Sources: `jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/06_jiangjunfu.unity`

## 7. Development and Updates

The SAMPLE Mod is actively maintained with regular updates and improvements. The release notes show ongoing development with fixes, optimizations, and new content additions over time.

### 7.1 Recent Updates

Recent updates to the SAMPLE Mod include:

- Fix for path connectivity issues in Pigeon Tower
- Fix for Mantuo Valley disciples not letting the player pass
- UI improvements including global loading indicator
- New side stories including Niu Niuniu and Xu Ji storylines
- Optimizations for mobile platforms including reduced graphics settings
- Content adjustments such as changing "Poppy Valley" to "Mantuo Valley"

Sources: `jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt`

## 8. Conclusion

The SAMPLE Mod serves as both a complete game experience and a reference implementation for the Jyx2 modding system. It demonstrates the capabilities of the engine through:

1. A complete story with dialogue, choices, and multiple endings
2. Diverse environments spanning 11 unique locations
3. Battle scenarios with conditional outcomes
4. Character progression and side quests
5. Custom UI elements

Mod developers can use the SAMPLE Mod as a starting point or reference when creating their own content for the Jyx2 platform.

---

# Page: Roguelike Mod

# Roguelike Mod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/xiastart_roguelike/Lua/init.lua
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12.unity
- jyx2/Assets/Mods/xiastart_roguelike/Maps/GameMaps/0_wumingshangu.unity

</details>



The Roguelike Mod is an extension to the Jyx2 (金庸群侠传3D重制版) game that introduces roguelike mechanics into the traditional wuxia RPG framework. This mod features progressive difficulty, procedurally generated battles, permanent consequences through auto-saves, and a reward system that encourages strategic planning.

## Overview

The Roguelike Mod introduces a new location called "Wuming Valley" (无名山谷, "Nameless Valley") where players face increasingly challenging battles with randomized enemies. True to the roguelike genre, this mod incorporates:

- Procedurally generated enemies with scaling difficulty
- Permanent decisions enforced through automatic saving
- Randomized rewards after each successful battle
- Limited team size (maximum 6 characters)
- Auto-battle mechanics to streamline gameplay

Sources: [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:5-14](), [jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt:1-3]()

## Core System Architecture

```mermaid
graph TD
    Player --> WumingValley["Wuming Valley Map"]
    WumingValley --> NPCs["NPC Interactions"]
    NPCs --> Nanxian["Nanxian (南贤) - Battle Initiator"]
    NPCs --> Beichou["Beichou (北丑) - Reward Distributor"]
    Nanxian --> NextBattle["NextBattle() - Battle Setup"]
    NextBattle --> BattleConfig["CsBattleConfig - Battle Parameters"]
    BattleConfig --> GenerateEnemies["GenerateEnemies() - Enemy Creation"]
    GenerateEnemies --> GenerateRole["GenerateRole() - Individual Enemy"]
    NextBattle --> TryBattle["TryBattleWithConfig() - Execute Battle"]
    TryBattle --> Outcome["Battle Outcome"]
    Outcome --> Victory["Victory Path"]
    Outcome --> Defeat["Defeat/Game Over"]
    Victory --> RewardSetup["Generate Random Rewards"]
    RewardSetup --> RandomTeammate["GenerateRandomTeammate()"]
    Victory --> AutoSave["AutoSave() - Permanent Progression"]
    AutoSave --> LevelIncrement["Increment Level Flag"]
```

Sources: [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:36-72](), [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:142-188]()

## Gameplay Loop

The Roguelike Mod centers around a battle-reward cycle:

1. Player interacts with Nanxian (南贤) to initiate a battle
2. System generates a randomized set of enemies based on current level
3. Player engages in an auto-battle with their team (max 6 members)
4. Upon victory, player visits Beichou (北丑) to select one reward
5. Game auto-saves, permanently recording progress
6. Cycle repeats with increasing difficulty

The gameplay is designed for quick progression with automatic battle execution and streamlined skill animations, as implemented in the initialization script.

Sources: [jyx2/Assets/Mods/xiastart_roguelike/Lua/init.lua:4-14](), [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:97-138]()

## Battle Generation System

```mermaid
graph TD
    NextBattle["NextBattle()"] --> CreateBattleConfig["Create CsBattleConfig"]
    CreateBattleConfig --> SetParameters["Set Battle Parameters"]
    SetParameters --> BattleID["battle.Id = 9999"]
    SetParameters --> RandomMap["Random Map Selection \n math.random(0,25)"]
    SetParameters --> ExpCalculation["Exp = 400 * (level+1)"]
    SetParameters --> AddPlayer["Add Player \n TeamMates = {0}"]
    CreateBattleConfig --> GenerateEnemies["GenerateEnemies()"]
    GenerateEnemies --> EnemyCount["Calculate Enemy Count \n min(level/4, 8)"]
    EnemyCount --> EnemyLoop["Loop for Each Enemy"]
    EnemyLoop --> GenerateRole["GenerateRole()"]
    GenerateRole --> RandomCharacter["Select Random Character \n math.random(1,76)"]
    RandomCharacter --> LevelMatch["Match Level to Player"]
    LevelMatch --> AddSkills["Add Skills Based on Level"]
    AddSkills --> SkillLevelUp["Level Up Skills"]
    GenerateRole --> ReturnEnemy["Return Enemy Role"]
    EnemyLoop --> AddToConfig["Add to DynamicEnemies"]
    GenerateEnemies --> ReturnToBattle["Return to NextBattle"]
    NextBattle --> ExecuteBattle["TryBattleWithConfig()"]
```

Sources: [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:74-138]()

The battle generation system dynamically creates opponents through several key functions:

### Enemy Generation

The `GenerateEnemies()` function (lines 74-89) creates a set of enemies based on the current level:
- Number of enemies scales with level (maximum 8 enemies at level 32)
- Each enemy is generated through `GenerateRole()`
- Early levels (below 5) have enemies without items to reduce difficulty

### Individual Enemy Creation

The `GenerateRole()` function (lines 92-138) handles the creation of individual enemies:
1. Selects a random character ID between 1 and 76
2. Clones the character to avoid modifying original data
3. Levels up the character to match current progression
4. Adds skills based on level (one new skill per 10 levels)
5. Increases skill levels proportionally to current progress

## Reward System

After each successful battle, players can select one reward from:
- A random piece of equipment (item IDs 96-123)
- A random skill book (item IDs 39-95)
- A random teammate (only available on odd-numbered levels)

```mermaid
graph TD
    BattleVictory["Battle Victory"] --> TalkToBeichou["Talk to Beichou"]
    TalkToBeichou --> GenerateRewards["Generate Random Rewards"]
    GenerateRewards --> RandomEquipment["Random Equipment \n math.random(96,123)"]
    GenerateRewards --> RandomBook["Random Skill Book \n math.random(39,95)"]
    GenerateRewards --> RandomTeammate["Random Teammate \n GenerateRandomTeammate()"]
    TalkToBeichou --> CheckLevel{"Is Level Odd?"}
    CheckLevel -->|Yes| ThreeOptions["Show 3 Options \n Equipment, Book, Teammate"]
    CheckLevel -->|No| TwoOptions["Show 2 Options \n Equipment, Book"]
    ThreeOptions --> PlayerChoice["Player Selection"]
    TwoOptions --> PlayerChoice
    PlayerChoice --> GiveReward["Grant Selected Reward"]
    GiveReward --> AutoSave["AutoSave()"]
    AutoSave --> UpdateFlags["Update NPC Flags"]
```

Sources: [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:190-296]()

### Teammate Generation

The `GenerateRandomTeammate()` function (lines 190-222) creates potential new team members:
1. Selects a random character ID between 1 and 71
2. Verifies the character isn't already in the team
3. Ensures character level is appropriate (between level-10 and level)
4. Levels up the character to match current progress
5. Enhances the character with bonus HP and MP

## Auto-Save System

A core aspect of the roguelike experience is the permanence of decisions. The mod enforces this through automatic saving:

```lua
function AutoSave()
    CS.LevelMaster.Instance:OnManuelSave(0);
    ShowToast("已自动存档..")
end
```

This function is called after:
- Completing a battle successfully
- Selecting a reward
- Making any significant progression

The save overwrites previous data, preventing players from reloading to undo their choices.

Sources: [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:224-229]()

## NPC Interactions

The mod centers around interactions with two key NPCs in Wuming Valley:

### Nanxian (南贤) - The Southern Sage

Nanxian serves as the battle initiator. Through `TalkNanXian()` function (lines 36-72), he:
- Provides story context about the valley
- Displays current level information
- Initiates the next battle challenge
- Directs players to Beichou for rewards

### Beichou (北丑) - The Northern Jester

Beichou handles the reward distribution through `TalkBeichou()` function (lines 232-297):
- Provides cryptic dialogue establishing his character
- Explains the auto-battle system rules
- Presents reward options after successful battles
- Manages the reward selection interface

## Performance Optimizations

To enhance gameplay experience, the mod includes performance optimizations:

```lua
function SpeedUpAllSkillAssets()
    local allSkillAssets = CS.Jyx2SkillDisplayAsset.All
    for i = 0, allSkillAssets.Count - 1 do
        local skillAsset = allSkillAssets[i]
        skillAsset.duration = skillAsset.duration * 0.2
    end
end
```

This function reduces all skill animation durations to 20% of their original length, significantly accelerating battle pace.

Sources: [jyx2/Assets/Mods/xiastart_roguelike/Lua/init.lua:4-14]()

## Data Flow and State Management

```mermaid
graph LR
    SceneAPI["scene_api"] --> StateFlags["Game State Flags"]
    StateFlags --> LevelFlag["Level Flag \n (Current Progress)"]
    StateFlags --> NanxianFlag["Nanxian Flag \n (Battle Status)"]
    StateFlags --> BeichouFlag["Beichou Flag \n (Reward Status)"]
    StateFlags --> RewardFlags["Reward Flags \n (Items/Characters)"]
    BattleSystem["Battle System"] --> BattleConfig["Battle Configuration"]
    BattleConfig --> DynamicEnemies["Dynamic Enemy Generation"]
    BattleConfig --> RandomBattleMap["Random Battle Map Selection"]
    BattleSystem --> BattleOutcome["Battle Outcome"]
    BattleOutcome --> VictoryPath["Victory Processing"]
    VictoryPath --> RewardGeneration["Random Reward Generation"]
    VictoryPath --> LevelIncrement["Level Increment"]
    VictoryPath --> AutoSave["Game State Persistence"]
```

Sources: [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:142-188](), [jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:232-297]()

The mod uses `scene_api` to manage state through key flags:
- `Level`: Tracks current progression level
- `Nanxian`: Manages conversation state with Nanxian
- `Beichou`: Manages conversation state with Beichou
- `rndItem`, `rndBook`, `rndTeamMate`: Store generated reward options

## Updates and Changelog

Since its initial release, the Roguelike Mod has received several updates:

| Date | Changes |
|------|---------|
| 2023/01/07 | Removed character restrictions for various skill books |
| 2023/01/03 | Fixed unlimited medicine consumption bug |
| 2022/12/16 | Fixed battle freeze issues |
| 2022/12/15 | Adjusted difficulty balance, accelerated auto-battles, updated battle formations |
| 2022/12/14 | Fixed dependency issues, optimized numerical values |
| 2022/12/08 | Initial release |

Sources: [jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt:1-23]()

## Integration with Main Game

The Roguelike Mod integrates with the main Jyx2 game by:
1. Adding a new map (0_wumingshangu.unity) to the game world
2. Using existing battle maps with random selection
3. Leveraging the core character and item systems
4. Utilizing the main game's battle mechanics with customized configurations
5. Employing standard dialogue and event systems

This integration allows the mod to maintain the core gameplay feel while introducing new roguelike mechanics.

Sources: [jyx2/Assets/Mods/xiastart_roguelike/Maps/GameMaps/0_wumingshangu.unity](), [jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12.unity]()