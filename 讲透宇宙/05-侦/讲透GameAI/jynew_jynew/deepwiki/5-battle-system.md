<!-- source: DeepWiki mcp.deepwiki.com · repo jynew/jynew · page 5 Battle System · fetched 2026-11-12 -->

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

