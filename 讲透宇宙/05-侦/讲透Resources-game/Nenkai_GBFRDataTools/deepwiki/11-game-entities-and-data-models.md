<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 11 Game Entities and Data Models · fetched 2026-11-16 -->

# Game Entities and Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.Entities/Base/DebuffData.cs](GBFRDataTools.Entities/Base/DebuffData.cs)
- [GBFRDataTools.Entities/Converters/GuiImportableCurveConverter.cs](GBFRDataTools.Entities/Converters/GuiImportableCurveConverter.cs)
- [GBFRDataTools.Entities/Enums.cs](GBFRDataTools.Entities/Enums.cs)
- [GBFRDataTools.Entities/Player/ActionInfo.cs](GBFRDataTools.Entities/Player/ActionInfo.cs)
- [GBFRDataTools.Entities/Quest/BaseInfo.cs](GBFRDataTools.Entities/Quest/BaseInfo.cs)
- [GBFRDataTools.FSM/Components/Actions/AI/Enemy/Managarmr/Em7300OverDriveSpeedArtsAction.cs](GBFRDataTools.FSM/Components/Actions/AI/Enemy/Managarmr/Em7300OverDriveSpeedArtsAction.cs)
- [GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/AncientDragon/Em1800StepAction.cs](GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/AncientDragon/Em1800StepAction.cs)
- [GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/Vrazarek/Em1801MagmaEruptionAction.cs](GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/Vrazarek/Em1801MagmaEruptionAction.cs)
- [GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/Vrazarek/Em1801MeteorAction.cs](GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/Vrazarek/Em1801MeteorAction.cs)
- [GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/Vrazarek/Em1801TailAttackAction.cs](GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/Vrazarek/Em1801TailAttackAction.cs)
- [GBFRDataTools.FSM/Components/Actions/AI/PlayerAI/AIBattleAttackAction.cs](GBFRDataTools.FSM/Components/Actions/AI/PlayerAI/AIBattleAttackAction.cs)

</details>



This document describes the game entity data models and enumerations defined in the `GBFRDataTools.Entities` project. These models represent in-game objects, mechanics, and systems including quests, player actions, combat mechanics, and enemies. They serve as strongly-typed C# representations of the game's internal data structures, primarily used for parsing quest definitions, FSM behaviors, and player action parameters.

For information about FSM components that use these entities, see [FSM System](#8). For database tables that reference these entities, see [Database System](#5). For save file structures, see [Save File System](#9).

## Project Structure and Purpose

The `GBFRDataTools.Entities` project provides C# class definitions that mirror the game's internal data structures. These entities are used throughout the toolkit for:

1. **Parsing quest definitions** from MessagePack-serialized `.mpack` files
2. **Deserializing player action parameters** from game parameter files
3. **Type-safe FSM component properties** for AI behaviors and quest logic
4. **Providing structured access** to combat mechanics, debuffs, and game rules

The project is organized into namespaces that correspond to game systems:

```mermaid
graph TB
    Entities["GBFRDataTools.Entities<br/>(Root Namespace)"]
    
    Base["Base/<br/>Common data structures<br/>(DebuffData, GuiImportableCurve, etc.)"]
    Quest["Quest/<br/>Quest definitions<br/>(BaseInfo, Condition, RewardInfo, etc.)"]
    Player["Player/<br/>Player action system<br/>(ActionInfo, SupportEffect)"]
    Parameters["Parameters/<br/>Character & Enemy params<br/>(Character-specific data)"]
    Converters["Converters/<br/>JSON serialization helpers<br/>(Custom converters)"]
    
    Enums["Enums.cs<br/>Core enumerations<br/>(eObjIdType, EventType, AssetType)"]
    
    Entities --> Base
    Entities --> Quest
    Entities --> Player
    Entities --> Parameters
    Entities --> Converters
    Entities --> Enums
    
    FSM["GBFRDataTools.FSM<br/>Uses entity definitions"]
    Database["GBFRDataTools.Database<br/>References entity enums"]
    
    Quest -.used by.-> FSM
    Player -.used by.-> FSM
    Enums -.referenced by.-> FSM
    Enums -.referenced by.-> Database
```

**Sources:** [GBFRDataTools.Entities/Enums.cs:1-118](), [GBFRDataTools.Entities/Quest/BaseInfo.cs:1-361](), [GBFRDataTools.Entities/Player/ActionInfo.cs:1-321](), [GBFRDataTools.Entities/Base/DebuffData.cs:1-38]()

## Core Enumerations

Three fundamental enumerations define game-wide identifiers and categorization. These are documented in detail in [Core Enumerations](#11.1).

### eObjIdType - Object ID Type Prefixes

The `eObjIdType` enumeration defines hexadecimal prefixes for different object categories in the game's ID system. Each type occupies a specific range:

| Type | Hex Prefix | Description |
|------|------------|-------------|
| `pl` | 0x10000 | Player characters |
| `em` | 0x20000 | Enemies |
| `wp` | 0x30000 | Weapons |
| `et` | 0x40000 | Etrigan (unknown) |
| `ef` | 0x50000 | Effects |
| `it` | 0x70000 | Items |
| `sc` | 0x90000 | Scene objects |
| `bg` | 0xC0000 | Background objects |
| `bh` | 0xE0000 | Behavior (unknown) |
| `ba` | 0xF0000 | Battle (unknown) |
| `fp` | 0x1000000 | Field props |
| `fe` | 0x1010000 | Field events |
| `fn` | 0x1020000 | Field NPCs |
| `we` | 0x1030000 | Weather effects |
| `wn` | 0x1040000 | Weather nodes |
| `np` | 0x10A0000 | NPCs |
| `tr` | 0x10B0000 | Treasure |
| `bt` | 0x10C0000 | Battle (type 2) |

**Sources:** [GBFRDataTools.Entities/Enums.cs:10-31]()

### EventType - Cutscene Event Categories

The `EventType` enumeration categorizes different types of in-game events and cutscenes:

```mermaid
graph LR
    EventType["EventType Enum"]
    
    None["None = 0<br/>No event"]
    CtEvent["CtEvent = 1<br/>system/event/ct/"]
    CiEvent["CiEvent = 2<br/>system/event/ci/"]
    CwEvent["CwEvent = 3<br/>system/event/cw/"]
    EvEvent["EvEvent = 4<br/>system/event/ev/"]
    CnEvent["CnEvent = 5<br/>system/event/cn/"]
    
    EventType --> None
    EventType --> CtEvent
    EventType --> CiEvent
    EventType --> CwEvent
    EventType --> EvEvent
    EventType --> CnEvent
```

Each event type corresponds to a subdirectory under `system/event/` in the game's file structure.

**Sources:** [GBFRDataTools.Entities/Enums.cs:33-42]()

### AssetType - UI Asset Loading Categories

The `AssetType` enumeration defines 70 distinct UI asset categories used by `ui/table/asset_load_setting.yml`, `ui/table/asset_setup.yml`, and the `LoadAsset` FSM component. These categories control which UI assets are loaded for different game screens (menus, pause screens, battle HUD, etc.).

Key categories include:
- System UI: `Resident`, `System`, `Common`
- Battle UI: `Hud`, `Telop`, `QuestCounter`
- Menu UI: `Pause`, `PauseMain`, `PauseSub`, `PauseTop`
- Shop UI: `Blacksmith`, `Shop`, `Sell`
- Special UI: `Title`, `Prologue`, `Ending`, `GameOver`, `PhotoMode`

**Sources:** [GBFRDataTools.Entities/Enums.cs:44-117]()

## Entity Category Overview

```mermaid
graph TB
    subgraph "Quest System Entities"
        BaseInfo["BaseInfo<br/>Complete quest definition"]
        Condition["Condition<br/>Quest occurrence/success/failure"]
        RewardInfo["RewardInfo<br/>Quest rewards"]
        FsmDataInfo["FsmDataInfo<br/>Quest FSM references"]
    end
    
    subgraph "Player System Entities"
        ActionInfo["ActionInfo<br/>Player action definition<br/>(skills, attacks, combos)"]
        SupportEffect["SupportEffect<br/>Buff/support effects"]
        ActionCategory["ActionCategory enum<br/>AI behavior categories"]
        StraddleFlagBit["StraddleFlagBit enum<br/>Action control flags"]
    end
    
    subgraph "Combat System Entities"
        DebuffData["DebuffData<br/>Status effect definitions"]
        ShotAttackAction["ShotAttackAction<br/>Projectile attacks"]
        HitFlags["Hit flags & reactions<br/>Combat mechanics"]
    end
    
    subgraph "Common Base Types"
        GuiImportableCurve["GuiImportableCurve<T><br/>Animation curves"]
        Converters["Custom JSON converters<br/>Serialization support"]
    end
    
    BaseInfo --> Condition
    BaseInfo --> RewardInfo
    BaseInfo --> FsmDataInfo
    
    ActionInfo --> SupportEffect
    ActionInfo --> ActionCategory
    ActionInfo --> StraddleFlagBit
    
    FSMUsage["FSM Components<br/>Use these entities"]
    
    ActionInfo -.referenced by.-> FSMUsage
    DebuffData -.referenced by.-> FSMUsage
    BaseInfo -.parsed by.-> FSMUsage
```

**Sources:** [GBFRDataTools.Entities/Quest/BaseInfo.cs:15-360](), [GBFRDataTools.Entities/Player/ActionInfo.cs:11-321](), [GBFRDataTools.Entities/Base/DebuffData.cs:12-37]()

### Quest System Entities

The Quest namespace contains entities for defining quest parameters, conditions, and rewards. See [Quest System](#11.2) for detailed documentation.

**Key Classes:**
- `BaseInfo` - Root quest definition containing all quest metadata
- `Condition` - Quest occurrence, order, success, and failure conditions
- `RewardInfo` - Quest reward structure
- `FsmDataInfo` - References to FSM files for quest logic

**Sources:** [GBFRDataTools.Entities/Quest/BaseInfo.cs:15-360]()

### Player Action System Entities

The Player namespace defines the action system for player characters, including skills, combos, and ability mechanics. See [Player Action System](#11.3) for detailed documentation.

**Key Classes:**
- `ActionInfo` - Complete action definition including branching, cooldowns, and motion references
- `SupportEffect` - Buff and support effect data
- `ActionCategory` enum - AI behavior categorization (Damage, Buff, Heal, etc.)
- `StraddleFlagBit` enum - Action control flags for combo system

**Sources:** [GBFRDataTools.Entities/Player/ActionInfo.cs:11-321]()

### Combat System Entities

Combat-related entities define damage calculations, status effects, and hit reactions. See [Combat System](#11.4) for detailed documentation.

**Key Classes:**
- `DebuffData` - Status effect definitions with category, type, duration, and rate

**Sources:** [GBFRDataTools.Entities/Base/DebuffData.cs:12-37]()

## Data Serialization Patterns

Entities use two primary serialization approaches:

### MessagePack Serialization

Quest definitions use MessagePack for compact binary serialization. The `BaseInfo` class demonstrates manual MessagePack reading:

```mermaid
graph LR
    MessagePack["MessagePack Binary<br/>.mpack files"]
    Reader["MessagePackReader"]
    BaseInfo["BaseInfo.Read()<br/>Manual parsing"]
    QuestData["Quest Data Objects"]
    
    MessagePack --> Reader
    Reader --> BaseInfo
    BaseInfo --> QuestData
    
    BaseInfo -.reads.-> Properties["35+ properties<br/>category_, difficultyHash_,<br/>occurrenceList_, etc."]
```

The `Read(ref MessagePackReader reader)` method manually parses MessagePack map structures, reading string keys and converting values to appropriate types. This approach handles version differences and allows custom deserialization logic.

**Example parsing pattern from BaseInfo:**
```csharp
// Reads map header, then iterates over key-value pairs
// Keys follow game convention: propertyName_ with trailing underscore
switch (key)
{
    case "category_":
        Category = uint.Parse(reader.ReadString());
        break;
    case "occurrenceList_":
        int arrayLength = reader.ReadArrayHeader();
        for (int j = 0; j < arrayLength; j++)
        {
            Condition cond = new();
            cond.Read(ref reader);
            OccurenceList.Add(cond);
        }
        break;
}
```

**Sources:** [GBFRDataTools.Entities/Quest/BaseInfo.cs:82-359]()

### JSON Serialization

Player actions, combat data, and most FSM-related entities use JSON serialization with `System.Text.Json` attributes:

```csharp
[JsonPropertyName("category")]
public int Category { get; set; }

[JsonPropertyName("sec")]
public float Sec { get; set; }
```

Custom converters handle complex types like `GuiImportableCurve<T>`, which stores animation curve data:

**Sources:** [GBFRDataTools.Entities/Base/DebuffData.cs:14-32](), [GBFRDataTools.Entities/Converters/GuiImportableCurveConverter.cs:17-131](), [GBFRDataTools.Entities/Player/ActionInfo.cs:13-319]()

## Property Naming Conventions

Game entities follow the game's internal naming convention with trailing underscores:

| C# Property | JSON/MessagePack Key | Purpose |
|-------------|---------------------|---------|
| `Category` | `"category_"` | Quest category ID |
| `DifficultyHash` | `"difficultyHash_"` | Difficulty identifier hash |
| `AbilityTag` | `"abilityTag_"` | Ability identifier string |
| `BranchXAtk` | `"branchXAtk_"` | X button attack branch |
| `IsCharge` | `"isCharge_"` | Boolean charge flag |

This convention is preserved in serialization keys to maintain compatibility with game data formats.

**Sources:** [GBFRDataTools.Entities/Quest/BaseInfo.cs:106-343](), [GBFRDataTools.Entities/Player/ActionInfo.cs:14-304]()

## Usage in FSM Components

FSM action components extensively use entity definitions for type-safe property definitions. Example from `AIBattleAttackAction`:

```mermaid
graph LR
    FSMComponent["AIBattleAttackAction<br/>FSM Action Component"]
    
    Properties["attackType_: AIBattleAttackActionAttackType<br/>timer_: float<br/>isCharge_: bool<br/>isRapid_: bool"]
    
    AILogic["Enemy AI Logic<br/>Uses typed properties"]
    
    FSMComponent --> Properties
    Properties --> AILogic
```

The component uses strongly-typed properties with game naming conventions, making it easy to edit FSM behaviors with compile-time type safety.

**Sources:** [GBFRDataTools.FSM/Components/Actions/AI/PlayerAI/AIBattleAttackAction.cs:17-56](), [GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/Vrazarek/Em1801TailAttackAction.cs:17-32](), [GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/Vrazarek/Em1801MagmaEruptionAction.cs:16-37]()

## Quest ID Calculation

Quest IDs use a bit-packed format combining category, subcategory, and serial number:

```csharp
public uint GetQuestId()
{
    return (Category << 20 | SubCategory << 12 | SerialNumber);
}
```

**Bit Layout:**
```
[31-20: Category (12 bits)] [19-12: SubCategory (8 bits)] [11-0: SerialNumber (12 bits)]
```

This allows up to 4096 categories, 256 subcategories per category, and 4096 quests per subcategory.

**Sources:** [GBFRDataTools.Entities/Quest/BaseInfo.cs:91-94]()

## Component Type Descriptions

Many entity classes include detailed component descriptions using `[Description]` attributes. These descriptions document:

1. **Behavior summaries** - What the component does
2. **Parameter explanations** - What each property controls
3. **Usage notes** - Special cases or requirements

Example from combat action:
```csharp
[Description("""
    Vrazarek Firewyrm will flash red, before performing a spin, 
    whipping the area with his tail. Spawns magma around him, 
    based on the interval specified with "CreateMagmaIntervalTime".
    """)]
```

These descriptions are visible in development tools and provide inline documentation for modders.

**Sources:** [GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/Vrazarek/Em1801MagmaEruptionAction.cs:16-20](), [GBFRDataTools.FSM/Components/Actions/AI/Enemy/Wyrms/Vrazarek/Em1801MeteorAction.cs:16-27](), [GBFRDataTools.Entities/Player/ActionInfo.cs:13-303]()

## Related Systems

The Entities project integrates with:

- **[FSM System](#8)** - FSM components use entity definitions for properties
- **[Database System](#5)** - Database tables reference entity enumerations
- **[Quest System](#11.2)** - BaseInfo and related quest entities
- **[Player Action System](#11.3)** - ActionInfo and combo system
- **[Combat System](#11.4)** - Combat mechanics and status effects

---

