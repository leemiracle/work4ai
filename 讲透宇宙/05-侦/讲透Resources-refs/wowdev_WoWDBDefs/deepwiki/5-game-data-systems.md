<!-- source: DeepWiki mcp.deepwiki.com · repo wowdev/WoWDBDefs · page 5 Game Data Systems · fetched 2026-11-16 -->

# Game Data Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [definitions/Cfg_Languages.dbd](definitions/Cfg_Languages.dbd)
- [definitions/Cfg_Realms.dbd](definitions/Cfg_Realms.dbd)
- [definitions/Cfg_Regions.dbd](definitions/Cfg_Regions.dbd)
- [definitions/ChrClasses.dbd](definitions/ChrClasses.dbd)
- [definitions/ChrRaces.dbd](definitions/ChrRaces.dbd)
- [definitions/CurrencyTypes.dbd](definitions/CurrencyTypes.dbd)
- [definitions/Difficulty.dbd](definitions/Difficulty.dbd)
- [definitions/GameMode.dbd](definitions/GameMode.dbd)
- [definitions/GarrMission.dbd](definitions/GarrMission.dbd)
- [definitions/GarrMissionReward.dbd](definitions/GarrMissionReward.dbd)
- [definitions/Item.dbd](definitions/Item.dbd)
- [definitions/ItemSparse.dbd](definitions/ItemSparse.dbd)
- [definitions/LFGDungeons.dbd](definitions/LFGDungeons.dbd)
- [definitions/Locale.dbd](definitions/Locale.dbd)
- [definitions/Map.dbd](definitions/Map.dbd)
- [definitions/MapDifficulty.dbd](definitions/MapDifficulty.dbd)
- [definitions/MobileStrings.dbd](definitions/MobileStrings.dbd)
- [definitions/PlayerCondition.dbd](definitions/PlayerCondition.dbd)
- [definitions/QuestSort.dbd](definitions/QuestSort.dbd)
- [definitions/QuestV2.dbd](definitions/QuestV2.dbd)
- [definitions/SpellEffect.dbd](definitions/SpellEffect.dbd)
- [definitions/SpellTooltip.dbd](definitions/SpellTooltip.dbd)
- [definitions/Treasure.dbd](definitions/Treasure.dbd)
- [definitions/UiMap.dbd](definitions/UiMap.dbd)
- [definitions/UiTextureAtlasMember.dbd](definitions/UiTextureAtlasMember.dbd)
- [definitions/VW_MobileSpell.dbd](definitions/VW_MobileSpell.dbd)
- [definitions/Vignette.dbd](definitions/Vignette.dbd)

</details>



This document provides an overview of the major game data systems defined within the WoWDBDefs repository and their interconnections. These systems encompass the fundamental gameplay mechanics, world structure, character progression, and content scaling that power World of Warcraft. Each system is represented by one or more DBD (Database Definition) files that define the structure and relationships of game data.

For detailed information about specific subsystems, see [Character Systems](#5.1), [World & Navigation Systems](#5.2), [Item & Equipment Systems](#5.3), [Spell & Combat Systems](#5.4), [Content & Progression Systems](#5.5), [Content Scaling & Tuning](#5.6), [UI & Event Systems](#5.7), and [Environmental Systems](#5.8). For information about the underlying DBD file format and tooling, see [DBD File Format](#4) and [Core Tooling](#3).

## System Architecture Overview

The game data systems form a complex interconnected web where each system depends on and references others through foreign key relationships and shared data structures.

### Core System Dependencies

```mermaid
graph TD
    subgraph "Foundation Systems"
        Map["Map.dbd<br/>World Structure"]
        ChrRaces["ChrRaces.dbd<br/>Character Races"]
        ChrClasses["ChrClasses.dbd<br/>Character Classes"]
        PlayerCondition["PlayerCondition.dbd<br/>Conditional Logic"]
    end
    
    subgraph "Content Systems"
        Item["Item.dbd<br/>Basic Items"]
        ItemSparse["ItemSparse.dbd<br/>Item Properties"]
        SpellEffect["SpellEffect.dbd<br/>Spell Effects"]
        LFGDungeons["LFGDungeons.dbd<br/>Group Content"]
        Difficulty["Difficulty.dbd<br/>Content Scaling"]
    end
    
    subgraph "UI & Navigation"
        UiMap["UiMap.dbd<br/>Map Interface"]
        Vignette["Vignette.dbd<br/>Map Points"]
        CurrencyTypes["CurrencyTypes.dbd<br/>Currency System"]
    end
    
    Map --> UiMap
    Map --> LFGDungeons
    Map --> Vignette
    
    ChrRaces --> ChrClasses
    ChrClasses --> Item
    ChrClasses --> SpellEffect
    
    PlayerCondition --> Item
    PlayerCondition --> UiMap
    PlayerCondition --> Vignette
    PlayerCondition --> LFGDungeons
    
    Item --> ItemSparse
    Difficulty --> LFGDungeons
    
    CurrencyTypes --> PlayerCondition
```

Sources: [definitions/Map.dbd:1-58](), [definitions/ChrClasses.dbd:1-68](), [definitions/ChrRaces.dbd:1-85](), [definitions/PlayerCondition.dbd:1-150]()

### Data Flow and Reference Patterns

```mermaid
graph LR
    subgraph "ID Generation"
        AutoID["`$id$ID<32>`<br/>Primary Keys"]
        ForeignKeys["`<TableName::ID>`<br/>Foreign Key References"]
    end
    
    subgraph "Core Tables"
        MapTable["Map Table<br/>ID: 1-2000+"]
        ChrClassesTable["ChrClasses Table<br/>ID: 1-13"]
        ItemTable["Item Table<br/>ID: 1-200000+"]
        SpellTable["Spell Table<br/>ID: 1-400000+"]
    end
    
    subgraph "Dependent Tables"
        UiMapTable["UiMap Table<br/>ParentUiMapID → UiMap::ID"]
        ItemSparseTable["ItemSparse Table<br/>ID → Item::ID"]
        LFGTable["LFGDungeons Table<br/>MapID → Map::ID"]
        PlayerCondTable["PlayerCondition Table<br/>Multiple FK References"]
    end
    
    AutoID --> MapTable
    AutoID --> ChrClassesTable
    AutoID --> ItemTable
    AutoID --> SpellTable
    
    ForeignKeys --> UiMapTable
    ForeignKeys --> ItemSparseTable
    ForeignKeys --> LFGTable
    ForeignKeys --> PlayerCondTable
    
    MapTable --> UiMapTable
    ItemTable --> ItemSparseTable
    MapTable --> LFGTable
    
    ChrClassesTable --> PlayerCondTable
    ItemTable --> PlayerCondTable
    SpellTable --> PlayerCondTable
```

Sources: [definitions/UiMap.dbd:11](), [definitions/ItemSparse.dbd:2](), [definitions/LFGDungeons.dbd:9](), [definitions/PlayerCondition.dbd:26-34]()

## Character Foundation Systems

The character systems form the core identity and capabilities framework for players, defining racial traits, class abilities, and customization options.

### Character Identity Schema

```mermaid
erDiagram
    ChrRaces {
        int ID PK
        int Flags
        int FactionID FK
        int MaleDisplayID FK
        int FemaleDisplayID FK
        string ClientPrefix
        int BaseLanguage FK
        int CreatureType FK
        int CinematicSequenceID FK
        int Alliance
        locstring Name_lang
        int UnalteredVisualRaceID FK
        int DefaultClassID FK
    }
    
    ChrClasses {
        int ID PK
        int DisplayPower FK
        locstring Name_lang
        string Filename
        int SpellClassSet
        int Flags
        int CinematicSequenceID FK
        int DefaultSpec FK
        int CreateScreenFileDataID FK
        int SelectScreenFileDataID FK
        int RolesMask
        int ArmorTypeMask
    }
    
    PlayerCondition {
        int ID PK
        int RaceMask
        int ClassMask
        int Gender
        int MinLevel
        int MaxLevel
        int SkillID FK
        int MinSkill
        int MaxSkill
        int FactionID FK
        int MinReputation
        int MaxReputation
    }
    
    ChrRaces ||--o{ ChrClasses : DefaultClassID
    ChrRaces ||--o{ PlayerCondition : RaceMask
    ChrClasses ||--o{ PlayerCondition : ClassMask
```

Sources: [definitions/ChrRaces.dbd:2-85](), [definitions/ChrClasses.dbd:2-68](), [definitions/PlayerCondition.dbd:2-150]()

## World Structure and Navigation

The world systems define the spatial organization of game content, from cosmic-level organization down to specific zone details and navigation systems.

### Map Hierarchy and Types

```mermaid
graph TD
    subgraph "Map.dbd Structure"
        MapCosmic["Map::InstanceType = 0<br/>Cosmic Level"]
        MapWorld["Map::InstanceType = 0<br/>World Level"]
        MapContinent["Map::InstanceType = 0<br/>Continent Level"]
        MapZone["Map::InstanceType = 0<br/>Zone Level"]
        MapInstance["Map::InstanceType ∈ {1,2,3,4}<br/>Instance Content"]
    end
    
    subgraph "UiMap.dbd UI Layer"
        UiMapCosmic["UiMap::Type = 0<br/>Cosmic"]
        UiMapWorld["UiMap::Type = 1<br/>World"]
        UiMapContinent["UiMap::Type = 2<br/>Continent"]
        UiMapZone["UiMap::Type = 3<br/>Zone"]
        UiMapDungeon["UiMap::Type = 4<br/>Dungeon"]
        UiMapMicro["UiMap::Type = 5<br/>Micro"]
    end
    
    subgraph "Navigation Systems"
        Vignette["Vignette.dbd<br/>Points of Interest"]
        LFGDungeons["LFGDungeons.dbd<br/>Group Content"]
        Difficulty["Difficulty.dbd<br/>Instance Scaling"]
    end
    
    MapCosmic --> MapWorld
    MapWorld --> MapContinent
    MapContinent --> MapZone
    MapZone --> MapInstance
    
    MapCosmic -.-> UiMapCosmic
    MapWorld -.-> UiMapWorld
    MapContinent -.-> UiMapContinent
    MapZone -.-> UiMapZone
    MapInstance -.-> UiMapDungeon
    
    UiMapZone --> Vignette
    MapInstance --> LFGDungeons
    LFGDungeons --> Difficulty
```

Sources: [definitions/Map.dbd:7-8](), [definitions/UiMap.dbd:13](), [definitions/Vignette.dbd:1-16](), [definitions/LFGDungeons.dbd:9-10]()

## Item and Equipment Framework

The item systems define equipment, consumables, and their properties through a two-tier structure separating basic item data from detailed properties.

### Item Data Architecture

```mermaid
graph TB
    subgraph "Item.dbd - Basic Item Data"
        ItemID["ID: Primary Key"]
        ItemClass["ClassID → ItemClass::ClassID"]
        ItemSubclass["SubclassID: Equipment Type"]
        ItemIcon["IconFileDataID → FileData::ID"]
        ItemInventory["InventoryType: Slot Assignment"]
        ItemMaterial["Material → Material::ID"]
    end
    
    subgraph "ItemSparse.dbd - Detailed Properties"
        ItemSparseID["ID → Item::ID (1:1)"]
        ItemDisplay["Display_lang: Item Name"]
        ItemDesc["Description_lang: Tooltip Text"]
        ItemFlags["Flags: Behavioral Flags"]
        ItemLevel["ItemLevel: Power Level"]
        ItemQuality["OverallQualityID: Rarity"]
        ItemStats["StatModifier Arrays"]
        ItemRequirements["Requirement Fields"]
    end
    
    subgraph "Related Systems"
        PlayerCond["PlayerCondition.dbd<br/>ItemLogic & ItemID & ItemCount"]
        ContentTuning["ContentTuning.dbd<br/>Level Scaling"]
        CraftingReagent["ModifiedCraftingReagentItem.dbd<br/>Crafting Integration"]
    end
    
    ItemID --> ItemSparseID
    ItemClass --> ItemSubclass
    ItemSparseID --> PlayerCond
    ItemSparseID --> ContentTuning
    ItemSparseID --> CraftingReagent
    
    ItemRequirements --> PlayerCond
```

Sources: [definitions/Item.dbd:2-26](), [definitions/ItemSparse.dbd:2-93](), [definitions/PlayerCondition.dbd:33-36]()

## Spell and Combat Systems

The spell systems define abilities, their effects, and combat mechanics through a hierarchical structure of spells and their component effects.

### Spell Effect Architecture

```mermaid
graph TD
    subgraph "SpellEffect.dbd Structure"
        SpellEffectID["ID: Primary Key"]
        SpellID["SpellID → Spell::ID"]
        EffectIndex["EffectIndex: Effect Order"]
        Effect["Effect: Effect Type ID"]
        EffectAura["EffectAura: Aura Type"]
        EffectTrigger["EffectTriggerSpell → Spell::ID"]
        EffectTargets["ImplicitTarget: Target Selection"]
        EffectRadius["EffectRadiusIndex → SpellRadius::ID"]
    end
    
    subgraph "Effect Parameters"
        EffectBase["EffectBasePoints: Base Value"]
        EffectDice["EffectDieSides: Random Component"]
        EffectAmplitude["EffectAmplitude: Periodic Effects"]
        EffectPeriod["EffectAuraPeriod: Tick Interval"]
        EffectChain["EffectChainTargets: Chain Effects"]
        EffectMisc["EffectMiscValue: Effect-Specific Data"]
    end
    
    subgraph "Scaling and Tuning"
        EffectCoeff["EffectBonusCoefficient: Stat Scaling"]
        EffectLevel["EffectRealPointsPerLevel: Level Scaling"]
        EffectResource["EffectPointsPerResource: Resource Scaling"]
        PvpMultiplier["PvpMultiplier: PvP Adjustment"]
        DifficultyID["DifficultyID → Difficulty::ID"]
    end
    
    SpellID --> EffectIndex
    EffectIndex --> Effect
    Effect --> EffectAura
    Effect --> EffectTrigger
    
    EffectBase --> EffectCoeff
    EffectCoeff --> EffectLevel
    EffectLevel --> EffectResource
    EffectResource --> PvpMultiplier
    
    DifficultyID --> PvpMultiplier
```

Sources: [definitions/SpellEffect.dbd:1-35]()

## Conditional Logic System

The `PlayerCondition` system serves as the backbone for content gating and dynamic behavior across all game systems.

### PlayerCondition Logic Framework

```mermaid
graph TB
    subgraph "PlayerCondition.dbd - Core Logic Engine"
        ConditionID["ID: Primary Key"]
        Flags["Flags: Behavior Modifiers"]
        
        subgraph "Character Conditions"
            LevelRange["MinLevel/MaxLevel"]
            RaceClass["RaceMask/ClassMask"]
            Gender["Gender/NativeGender"]
            Skills["SkillID/MinSkill/MaxSkill/SkillLogic"]
        end
        
        subgraph "Progression Conditions"
            Reputation["FactionID/MinReputation/MaxReputation"]
            Quests["PrevQuestID/CurrQuestID/QuestLogic"]
            Achievements["Achievement/AchievementLogic"]
            Currency["CurrencyID/CurrencyCount/CurrencyLogic"]
        end
        
        subgraph "Content Conditions"
            Area["AreaID/AreaLogic/Explored"]
            Items["ItemID/ItemCount/ItemLogic"]
            Spells["SpellID/SpellLogic/AuraSpellID"]
            Power["PowerType/PowerTypeComp/PowerTypeValue"]
        end
        
        subgraph "Instance Conditions"
            Party["PartyStatus/LifetimeMaxPVPRank"]
            LFG["LfgStatus/LfgCompare/LfgValue"]
            Phase["PhaseID/PhaseGroupID/PhaseUseFlags"]
            Difficulty["MinAvgItemLevel/MaxAvgItemLevel"]
        end
    end
    
    ConditionID --> LevelRange
    ConditionID --> RaceClass
    ConditionID --> Skills
    ConditionID --> Reputation
    ConditionID --> Quests
    ConditionID --> Achievements
    ConditionID --> Currency
    ConditionID --> Area
    ConditionID --> Items
    ConditionID --> Spells
    ConditionID --> Power
    ConditionID --> Party
    ConditionID --> LFG
    ConditionID --> Phase
    ConditionID --> Difficulty
```

Sources: [definitions/PlayerCondition.dbd:2-150]()

## Content Scaling and Difficulty

The difficulty and content tuning systems manage how content scales across different player levels, group sizes, and challenge levels.

### Difficulty Scaling Matrix

```mermaid
graph TD
    subgraph "Difficulty.dbd Configuration"
        DifficultyID["ID: Primary Key"]
        DiffInstanceType["InstanceType: Content Category"]
        DiffPlayers["MinPlayers/MaxPlayers"]
        DiffFallback["FallbackDifficultyID → Difficulty::ID"]
        DiffToggle["ToggleDifficultyID → Difficulty::ID"]
        DiffFlags["Flags: Behavior Modifiers"]
    end
    
    subgraph "Scaling Curves"
        HealthCurve["GroupSizeHealthCurveID → Curve::ID"]
        DamageCurve["GroupSizeDmgCurveID → Curve::ID"]
        SpellCurve["GroupSizeSpellPointsCurveID → Curve::ID"]
    end
    
    subgraph "Integration Points"
        LFGDifficulty["LFGDungeons::DifficultyID"]
        ItemContext["ItemContext: Reward Context"]
        MapDifficulty["MapDifficulty::DifficultyID"]
        SpellDifficulty["SpellEffect::DifficultyID"]
    end
    
    DifficultyID --> DiffInstanceType
    DiffInstanceType --> DiffPlayers
    DiffPlayers --> HealthCurve
    DiffPlayers --> DamageCurve
    DiffPlayers --> SpellCurve
    
    DifficultyID --> LFGDifficulty
    DifficultyID --> ItemContext
    DifficultyID --> MapDifficulty
    DifficultyID --> SpellDifficulty
```

Sources: [definitions/Difficulty.dbd:1-17](), [definitions/LFGDungeons.dbd:10](), [definitions/SpellEffect.dbd:3]()

## Currency and Economic Systems

The currency system manages various forms of in-game value exchange, from traditional gold to specialized tokens and achievements points.

### Currency Type Structure

```mermaid
graph LR
    subgraph "CurrencyTypes.dbd Schema"
        CurrencyID["ID: Primary Key"]
        CurrencyCategory["CategoryID → CurrencyCategory::ID"]
        CurrencyName["Name_lang: Display Name"]
        CurrencyIcon["InventoryIconFileID → FileData::ID"]
        CurrencyLimits["MaxQty/MaxEarnablePerWeek"]
        CurrencyFlags["Flags: Behavior Flags"]
        CurrencyQuality["Quality: Rarity Tier"]
        CurrencyFaction["FactionID → Faction::ID"]
    end
    
    subgraph "Currency Behavior"
        SpellWeight["SpellWeight/SpellCategory"]
        ScalarFlag["Flags & 8: Divide by 100"]
        WorldState["MaxQtyWorldStateID: Server Sync"]
        XPQuest["XpQuestDifficulty: Experience Conversion"]
        Recharging["RechargingAmountPerCycle/RechargingCycleDurationMS"]
    end
    
    subgraph "Integration Systems"
        PlayerCondCurrency["PlayerCondition::CurrencyID/CurrencyCount/CurrencyLogic"]
        ItemCondition["PlayerCondition::ItemLogic for Currency Items"]
        AwardCondition["AwardConditionID → PlayerCondition::ID"]
    end
    
    CurrencyID --> CurrencyCategory
    CurrencyID --> CurrencyName
    CurrencyID --> CurrencyIcon
    CurrencyID --> CurrencyLimits
    CurrencyID --> CurrencyFlags
    
    CurrencyFlags --> ScalarFlag
    CurrencyLimits --> WorldState
    SpellWeight --> XPQuest
    XPQuest --> Recharging
    
    CurrencyID --> PlayerCondCurrency
    CurrencyID --> ItemCondition
    CurrencyID --> AwardCondition
```

Sources: [definitions/CurrencyTypes.dbd:1-30](), [definitions/PlayerCondition.dbd:53-55]()

## System Integration Patterns

All game data systems integrate through common patterns of foreign key relationships, conditional logic, and shared data structures.

### Cross-System Reference Network

```mermaid
graph TB
    subgraph "Central Hub Tables"
        PC["PlayerCondition.dbd<br/>Universal Gating Logic"]
        Map["Map.dbd<br/>Spatial Foundation"]
        FileData["FileData.dbd<br/>Asset References"]
    end
    
    subgraph "Character Systems"
        ChrRaces["ChrRaces.dbd"]
        ChrClasses["ChrClasses.dbd"]
    end
    
    subgraph "Content Systems"
        Item["Item.dbd"]
        ItemSparse["ItemSparse.dbd"]
        Spell["Spell.dbd"]
        SpellEffect["SpellEffect.dbd"]
    end
    
    subgraph "World Systems"
        UiMap["UiMap.dbd"]
        Vignette["Vignette.dbd"]
        LFGDungeons["LFGDungeons.dbd"]
    end
    
    subgraph "Progression Systems"
        CurrencyTypes["CurrencyTypes.dbd"]
        Achievement["Achievement.dbd"]
        QuestV2["QuestV2.dbd"]
    end
    
    PC --> ChrRaces
    PC --> ChrClasses
    PC --> Item
    PC --> Spell
    PC --> UiMap
    PC --> Vignette
    PC --> LFGDungeons
    PC --> CurrencyTypes
    PC --> Achievement
    PC --> QuestV2
    
    Map --> UiMap
    Map --> LFGDungeons
    Map --> Vignette
    
    FileData --> ChrRaces
    FileData --> ChrClasses
    FileData --> Item
    FileData --> UiMap
    FileData --> CurrencyTypes
    
    Item --> ItemSparse
    Spell --> SpellEffect
```

Sources: [definitions/PlayerCondition.dbd:1-150](), [definitions/Map.dbd:1-58](), [definitions/UiMap.dbd:1-29](), [definitions/Item.dbd:2-26](), [definitions/ItemSparse.dbd:2-93]()

---

