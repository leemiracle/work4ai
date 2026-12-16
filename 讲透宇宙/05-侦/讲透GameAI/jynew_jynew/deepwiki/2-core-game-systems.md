<!-- source: DeepWiki mcp.deepwiki.com · repo jynew/jynew · page 2 Core Game Systems · fetched 2026-11-12 -->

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

