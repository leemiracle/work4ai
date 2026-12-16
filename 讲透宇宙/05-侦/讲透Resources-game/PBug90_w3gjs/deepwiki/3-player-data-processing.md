<!-- source: DeepWiki mcp.deepwiki.com · repo PBug90/w3gjs · page 3 Player Data Processing · fetched 2026-11-16 -->

# Player Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Player.ts](src/Player.ts)
- [src/W3GReplay.ts](src/W3GReplay.ts)
- [test/schema.json](test/schema.json)

</details>



## Purpose and Scope

This document explains how the w3gjs library processes, tracks, and analyzes player data from Warcraft 3 replay files. The Player Data Processing system is responsible for monitoring all player actions, tracking unit and building construction, maintaining hero and ability information, calculating statistics such as APM (Actions Per Minute), and determining player race and behavior patterns.

For information about the parsing pipeline that feeds data to this system, see [Parsing Pipeline](#2.1). For details on how hero abilities are specifically tracked, see [Hero and Ability System](#3.2).

## Player Data Model Architecture

The Player Data Processing system revolves around the `Player` class, which serves as a data container and processor for all information related to a single player in the game. Each instance is created during replay parsing and continuously updated as game events are processed.

```mermaid
classDiagram
    W3GReplay --> "0..*" Player: creates and updates
    Player --> "0..*" HeroInfo: tracks
    
    class Player {
        +number id
        +string name
        +number teamid
        +string color
        +string race
        +string raceDetected
        +Object units
        +Object buildings
        +Object items
        +Object upgrades
        +HeroInfo[] heroes
        +Object actions
        +Object groupHotkeys
        +Object resourceTransfers
        +number apm
        +handle0x10(itemid, gametime)
        +handle0x11(itemid, gametime)
        +handle0x12(itemid, gametime)
        +handleHeroSkill(actionId, gametime)
        +handleRetraining(gametime)
        +newActionTrackingSegment()
        +detectRaceByActionId(actionId)
        +cleanup()
    }
    
    class HeroInfo {
        +number level
        +Object abilities
        +string id
        +Array retrainingHistory
        +Array abilityOrder
    }
    
    class W3GReplay {
        +Object players
        +handleActionBlock(action, player)
        +processCommandDataBlock(block)
        +handleTimeSlot(block)
    }
```

Sources: [src/Player.ts:37-392](), [src/W3GReplay.ts:70-483]()

## Player Data Flow

The Player Data Processing system follows a specific flow as replay data is parsed and analyzed. The diagram below illustrates how actions from the replay file flow through the system and update various player statistics.

```mermaid
flowchart TB
    subgraph "Input"
        ReplayFile["Replay File (.w3g)"]
    end
    
    subgraph "Parsing"
        RawParser["Raw Replay Data"]
        GameDataParser["Game Data Parser"]
        CommandBlocks["Command Blocks"]
        Actions["Player Actions"]
    end
    
    subgraph "Player Processing"
        PlayerInstance["Player Instance"]
        
        ActionHandlers["Action Handlers\nhandle0x10..0x18"]
        
        subgraph "Tracking Systems"
            UnitTracking["Unit Tracking"]
            BuildingTracking["Building Tracking"]
            ItemTracking["Item Tracking"]
            UpgradeTracking["Upgrade Tracking"]
            HeroTracking["Hero Tracking"]
            APMTracking["APM Tracking"]
            RaceDetection["Race Detection"]
            HotkeyTracking["Hotkey Tracking"]
        end
    end
    
    subgraph "Output"
        PlayerData["Processed Player Data"]
    end
    
    ReplayFile --> RawParser
    RawParser --> GameDataParser
    GameDataParser --> CommandBlocks
    CommandBlocks --> Actions
    
    Actions --> PlayerInstance
    PlayerInstance --> ActionHandlers
    
    ActionHandlers --> UnitTracking
    ActionHandlers --> BuildingTracking
    ActionHandlers --> ItemTracking
    ActionHandlers --> UpgradeTracking
    ActionHandlers --> HeroTracking
    ActionHandlers --> APMTracking
    ActionHandlers --> RaceDetection
    ActionHandlers --> HotkeyTracking
    
    UnitTracking --> PlayerData
    BuildingTracking --> PlayerData
    ItemTracking --> PlayerData
    UpgradeTracking --> PlayerData
    HeroTracking --> PlayerData
    APMTracking --> PlayerData
    RaceDetection --> PlayerData
    HotkeyTracking --> PlayerData
```

Sources: [src/W3GReplay.ts:96-140](), [src/W3GReplay.ts:210-232](), [src/W3GReplay.ts:262-283]()

## Player Instance Creation

Player instances are created early in the parsing process, during the basic replay information handling phase. The W3GReplay class is responsible for creating these instances based on slot records from the replay metadata.

```mermaid
sequenceDiagram
    participant ReplayParser
    participant W3GReplay
    participant Player
    
    ReplayParser->>W3GReplay: basic_replay_information event
    activate W3GReplay
    W3GReplay->>W3GReplay: handleBasicReplayInformation()
    
    loop For each slot in slotRecords
        alt If slot.slotStatus > 1
            W3GReplay->>Player: new Player(id, name, teamid, color, race)
            Player-->>W3GReplay: player instance
            W3GReplay->>W3GReplay: players[slot.playerId] = player
        end
    end
    deactivate W3GReplay
    
    Note over W3GReplay,Player: Players are now ready to receive action data
```

Sources: [src/W3GReplay.ts:167-209]()

## Action Processing

The Player class processes various types of player actions from the replay. Each action type is handled by specialized methods that update the relevant player statistics.

### Action Type Handlers

| Action ID | Handler Method | Purpose |
|-----------|---------------|---------|
| 0x10 | `handle0x10` | Unit/building training, hero abilities |
| 0x11 | `handle0x11` | Generic action handling |
| 0x12 | `handle0x12` | Right-click and basic actions |
| 0x13 | `handle0x13` | Item actions |
| 0x14 | `handle0x14` | Another type of ability action |
| 0x16 | `handle0x16` | Unit selection |
| 0x17 | `handleOther` | Assigning control groups |
| 0x18 | `handleOther` | Using control groups |
| 0x51 | `handle0x51` | Resource transfers |
| 0x6b | N/A | W3MMD actions (stored separately) |

Sources: [src/W3GReplay.ts:284-354](), [src/Player.ts:144-338]()

### Action Flow Example

The diagram below illustrates how a typical player action flows through the system:

```mermaid
flowchart TD
    subgraph "W3GReplay"
        GameDataBlock["processGameDataBlock()"]
        HandleTimeSlot["handleTimeSlot()"]
        ProcessCommand["processCommandDataBlock()"]
        HandleAction["handleActionBlock()"]
    end
    
    subgraph "Player"
        ActionHandler["handle0x10/11/12/etc."]
        
        subgraph "Processing Functions"
            HandleHeroSkill["handleHeroSkill()"]
            HandleStringID["handleStringencodedItemID()"]
            DetectRace["detectRaceByActionId()"]
        end
        
        subgraph "Data Stores"
            Units["units.summary & units.order"]
            Buildings["buildings.summary & buildings.order"]
            Items["items.summary & items.order"]
            Upgrades["upgrades.summary & upgrades.order"]
            Heroes["heroCollector"]
            ActionCounts["actions (counts by type)"]
        end
    end
    
    GameDataBlock --> HandleTimeSlot
    HandleTimeSlot --> ProcessCommand
    ProcessCommand --> HandleAction
    
    HandleAction --> ActionHandler
    
    ActionHandler --> HandleHeroSkill
    ActionHandler --> HandleStringID
    ActionHandler --> DetectRace
    ActionHandler --> ActionCounts
    
    HandleHeroSkill --> Heroes
    HandleStringID --> Units
    HandleStringID --> Buildings
    HandleStringID --> Items
    HandleStringID --> Upgrades
    DetectRace --> Player
```

Sources: [src/W3GReplay.ts:210-283](), [src/Player.ts:167-184](), [src/Player.ts:186-218]()

## Entity Tracking

The Player class maintains detailed tracking of all game entities produced or acquired by the player:

### Entity Tracking Structure

| Entity Type | Storage Structure | Description |
|-------------|------------------|-------------|
| Units | `units.summary` and `units.order` | Tracks the count and creation time of each unit type |
| Buildings | `buildings.summary` and `buildings.order` | Tracks the count and construction time of each building type |
| Items | `items.summary` and `items.order` | Tracks the count and acquisition time of each item type |
| Upgrades | `upgrades.summary` and `upgrades.order` | Tracks the count and research time of each upgrade type |
| Heroes | `heroes` and `heroCollector` | Tracks detailed hero information including abilities and levels |
| Actions | `actions` | Counts of different action types performed by the player |
| Hotkeys | `groupHotkeys` | Tracking of control group assignment and usage |

Sources: [src/Player.ts:37-142](), [test/schema.json:44-393]()

## Hero Tracking

Hero tracking is one of the most complex aspects of player data processing. The system records each hero's abilities as they are learned and handles special cases like hero retraining.

### Hero Data Structure

```mermaid
flowchart LR
    subgraph "Player"
        Heroes["heroes[]"]
        HeroCollector["heroCollector{}"]
    end
    
    subgraph "HeroInfo Structure"
        HeroID["id: string"]
        Level["level: number"]
        Abilities["abilities: {[key: string]: number}"]
        RetrainingHistory["retrainingHistory[]"]
        AbilityOrder["abilityOrder[]"]
    end
    
    subgraph "Ability/Retraining Entry"
        AbilityEntry["type: 'ability'\nvalue: string\ntime: number"]
        RetrainingEntry["type: 'retraining'\ntime: number"]
    end
    
    Heroes --> HeroInfo
    HeroCollector --> HeroInfo
    
    HeroInfo --> HeroID
    HeroInfo --> Level
    HeroInfo --> Abilities
    HeroInfo --> RetrainingHistory
    HeroInfo --> AbilityOrder
    
    AbilityOrder --> AbilityEntry
    AbilityOrder --> RetrainingEntry
```

Sources: [src/Player.ts:17-35](), [src/Player.ts:186-217]()

### Hero and Ability Processing

When a hero ability is detected in the replay, it is processed through the `handleHeroSkill` method. This method:

1. Creates a hero entry if one doesn't exist for that hero type
2. Adds the ability to the hero's ability order list
3. Handles any pending retraining events

At the end of processing, the `determineHeroLevelsAndHandleRetrainings` method is called to:

1. Calculate the final hero levels based on ability points spent
2. Process any retraining events to maintain accurate ability history
3. Format the hero data for final output

Sources: [src/Player.ts:186-217](), [src/Player.ts:340-356]()

## APM Calculation

Actions Per Minute (APM) is an important metric for player skill. The system tracks actions in segments and calculates the overall APM:

```mermaid
flowchart TD
    subgraph "Tracking Process"
        Action["Player Action Received"]
        IncrementCounter["Increment _currentlyTrackedAPM counter"]
        TimeSegmentCheck["Is timeSegmentTracker > playerActionTrackInterval?"]
        NewSegment["newActionTrackingSegment()"]
        ResetSegment["Reset timeSegmentTracker to 0"]
    end
    
    subgraph "APM Calculation"
        CleanupMethod["cleanup() method called"]
        SumActions["Sum all actions in actions.timed array"]
        CalculateAPM["Calculate APM = Sum / (gametime / 60)"]
        SetAPM["Set player.apm property"]
    end
    
    Action --> IncrementCounter
    TimeSegmentCheck --> |Yes| NewSegment
    NewSegment --> ResetSegment
    
    NewSegment --> ActionArray["Add current segment to actions.timed array"]
    ActionArray --> ResetCounter["Reset _currentlyTrackedAPM to 0"]
    
    CleanupMethod --> SumActions
    SumActions --> CalculateAPM
    CalculateAPM --> SetAPM
```

Sources: [src/Player.ts:144-149](), [src/Player.ts:359-368](), [src/W3GReplay.ts:213-222]()

## Race Detection

The system determines a player's race based on their in-game actions, specifically the units and buildings they produce:

```mermaid
flowchart LR
    subgraph "Action Processing"
        ActionID["Action with itemid received"]
        CheckFirstChar["Check first character of itemid.value"]
    end
    
    subgraph "Race Detection"
        FirstCharE["'e' character detected"]
        FirstCharO["'o' character detected"]
        FirstCharH["'h' character detected"]
        FirstCharU["'u' character detected"]
        
        SetNightElf["Set raceDetected = 'N'"]
        SetOrc["Set raceDetected = 'O'"]
        SetHuman["Set raceDetected = 'H'"]
        SetUndead["Set raceDetected = 'U'"]
    end
    
    ActionID --> CheckFirstChar
    
    CheckFirstChar --> |'e'| FirstCharE
    CheckFirstChar --> |'o'| FirstCharO
    CheckFirstChar --> |'h'| FirstCharH
    CheckFirstChar --> |'u'| FirstCharU
    
    FirstCharE --> SetNightElf
    FirstCharO --> SetOrc
    FirstCharH --> SetHuman
    FirstCharU --> SetUndead
```

Sources: [src/Player.ts:151-166](), [src/Player.ts:224-242]()

## Integration with the Replay System

The Player Data Processing system is integrated with the main W3GReplay class, which acts as the coordinator:

```mermaid
sequenceDiagram
    participant W3GReplay
    participant Parser as ReplayParser
    participant Player
    
    W3GReplay->>Parser: Create parser
    Parser-->>W3GReplay: Parser instance
    
    W3GReplay->>Parser: parse(buffer)
    
    Parser->>W3GReplay: basic_replay_information event
    W3GReplay->>W3GReplay: handleBasicReplayInformation()
    W3GReplay->>Player: Create Player instances
    
    Parser->>W3GReplay: gamedatablock events
    
    loop For each block
        W3GReplay->>W3GReplay: processGameDataBlock(block)
        
        alt Block type = TimeSlot (30/31)
            W3GReplay->>W3GReplay: handleTimeSlot(block)
            
            loop For each command in block
                W3GReplay->>W3GReplay: processCommandDataBlock(command)
                
                loop For each action in command
                    W3GReplay->>W3GReplay: handleActionBlock(action, player)
                    W3GReplay->>Player: Call appropriate handler method
                    Player-->>W3GReplay: Update player state
                end
            end
            
        else Block type = ChatMessage (0x20)
            W3GReplay->>W3GReplay: handleChatMessage(block)
        else Block type = LeaveGame (23)
            W3GReplay->>W3GReplay: Store leave event
        end
    end
    
    W3GReplay->>W3GReplay: cleanup()
    W3GReplay->>Player: cleanup()
    Player->>Player: determineHeroLevelsAndHandleRetrainings()
    Player->>Player: Calculate final APM
    
    W3GReplay->>W3GReplay: finalize()
```

Sources: [src/W3GReplay.ts:96-111](), [src/W3GReplay.ts:113-140](), [src/W3GReplay.ts:400-419]()

## Data Export Format

When a replay is fully processed, player data is exported in a structured format. The Player class implements a `toJSON` method that returns a subset of its properties:

```mermaid
flowchart LR
    subgraph "Player Instance"
        PlayerData["Full Player Data"]
    end
    
    subgraph "toJSON Method"
        FilterProperties["Select specific properties"]
    end
    
    subgraph "Output JSON Properties"
        Actions["actions"]
        GroupHotkeys["groupHotkeys"]
        Buildings["buildings"]
        Items["items"]
        Units["units"]
        Upgrades["upgrades"]
        Color["color"]
        Heroes["heroes"]
        Name["name"]
        Race["race"]
        RaceDetected["raceDetected"]
        TeamId["teamid"]
        APM["apm"]
        ID["id"]
        ResourceTransfers["resourceTransfers"]
    end
    
    PlayerData --> FilterProperties
    
    FilterProperties --> Actions
    FilterProperties --> GroupHotkeys
    FilterProperties --> Buildings
    FilterProperties --> Items
    FilterProperties --> Units
    FilterProperties --> Upgrades
    FilterProperties --> Color
    FilterProperties --> Heroes
    FilterProperties --> Name
    FilterProperties --> Race
    FilterProperties --> RaceDetected
    FilterProperties --> TeamId
    FilterProperties --> APM
    FilterProperties --> ID
    FilterProperties --> ResourceTransfers
```

Sources: [src/Player.ts:371-389](), [test/schema.json:41-394]()

## Key Challenges and Special Cases

The Player Data Processing system handles several special cases and challenges:

1. **Hero Retraining**: When a player uses a Tome of Retraining, the system must maintain the history of previous ability choices while tracking new ones.

2. **Race Detection**: The player's race might be different from what's specified in the replay header, as players can use the "Random" option for race selection.

3. **Action Deduplication**: Some actions like unit selection generate multiple events in the replay but should only count once for APM calculations.

4. **Observer Detection**: The system needs to identify observer players who should not be included in game statistics.

Sources: [src/Player.ts:186-222](), [src/W3GReplay.ts:357-362](), [src/Player.ts:297-302]()

## Summary

The Player Data Processing system is a central component of the w3gjs library, responsible for tracking and analyzing all aspects of player behavior in Warcraft 3 replays. It maintains detailed information about units, buildings, heroes, abilities, and player actions, calculating important metrics like APM and determining the player's actual race based on their in-game actions.

The system interfaces with the broader replay parsing pipeline through the W3GReplay class, which creates Player instances and feeds them actions from the parsed replay data. The processed player data forms a significant portion of the library's output, providing valuable insights for replay analysis and statistics.

---

