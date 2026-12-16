<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 13 BGM System · fetched 2026-11-16 -->

# BGM System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.Database/Headers/boss_rush_ex_bgm_table.headers](GBFRDataTools.Database/Headers/boss_rush_ex_bgm_table.headers)
- [GBFRDataTools.Database/Headers/fate_bgm_table.headers](GBFRDataTools.Database/Headers/fate_bgm_table.headers)
- [GBFRDataTools.Database/Headers/quest_bgm_event_list.headers](GBFRDataTools.Database/Headers/quest_bgm_event_list.headers)
- [GBFRDataTools.Database/Headers/quest_bgm_table.headers](GBFRDataTools.Database/Headers/quest_bgm_table.headers)

</details>



The BGM System manages background music selection during quests based on quest type, game events, and state machine triggers. The system uses three specialized database tables to map quest identifiers and game events to BGM track IDs, with different tables activated depending on quest category (fate episodes, normal quests, boss rush). The music selection is controlled by FSM (Finite State Machine) actions that specify a `bgmSetType` parameter to determine which BGM track should play.

For information about the FSM system and how it triggers BGM changes, see [FSM System](#8). For details on quest categories and quest data structures, see [Quest System](#11.2).

## System Overview

The BGM system operates through a two-level lookup mechanism:

1. **Quest-specific BGM tables** map quest identifiers to event list IDs based on quest category
2. **Event list table** (`quest_bgm_event_list`) resolves event list IDs to actual BGM track names

The active BGM table is determined by the quest category field in the quest's `BaseInfo`:
- Category 3: Uses `fate_bgm_table` (fate episodes and character story quests)
- Category 4: Uses `quest_bgm_table` (normal quests)
- Category 4 with boss rush enabled: Uses `boss_rush_ex_bgm_table` (boss rush mode)

**BGM Selection Flow Diagram**

```mermaid
graph TD
    Quest["Quest BaseInfo<br/>(quest category + boss rush flag)"]
    
    Quest -->|"Category 3"| FateTable["fate_bgm_table"]
    Quest -->|"Category 4<br/>(no boss rush)"| QuestTable["quest_bgm_table"]
    Quest -->|"Category 4<br/>(boss rush enabled)"| BossRushTable["boss_rush_ex_bgm_table"]
    
    FateTable --> LookupFate["Lookup by QuestId<br/>(hashed string key)"]
    QuestTable --> LookupQuest["Lookup by QuestId<br/>(hex uint key)"]
    BossRushTable --> LookupBoss["Lookup by QuestId<br/>(hashed string key)"]
    
    LookupFate --> SetType["FSM CallBgm action<br/>provides BgmSetType"]
    LookupQuest --> SetType
    LookupBoss --> SetType
    
    SetType --> Column["Select column:<br/>BgmSetType{N}_EventListId"]
    Column --> EventListId["Get EventListId value"]
    
    EventListId --> EventList["quest_bgm_event_list<br/>lookup by Key"]
    EventList --> BgmId["Get BGMId string<br/>(max 40 chars)"]
    
    BgmId --> PlayBgm["Play BGM track"]
```

Sources: [GBFRDataTools.Database/Headers/quest_bgm_table.headers:1-23](), [GBFRDataTools.Database/Headers/fate_bgm_table.headers:1-17](), [GBFRDataTools.Database/Headers/boss_rush_ex_bgm_table.headers:1-41]()

## BGM Set Types

The `BgmSetType` is an integer parameter passed from FSM `CallBgm` actions that determines which BGM should play. Each BGM table contains multiple columns prefixed with `BgmSetType{N}_EventListId` where `N` is the set type number.

**BgmSetType Values and Usage**

| BgmSetType | Common Usage | Available In |
|-----------|--------------|--------------|
| 0 | Quest lobby/selected BGM | fate_bgm_table, quest_bgm_table |
| 1 | Standard battle BGM | fate_bgm_table, quest_bgm_table |
| 2 | Alternate battle BGM 1 | All tables |
| 3 | Alternate battle BGM 2 | All tables |
| 4 | Boss appear action complete | quest_bgm_table, boss_rush_ex_bgm_table |
| 5 | Intense combat phase | All tables |
| 6 | Time slow effect BGM | All tables |
| 7 | Boss dying phase | quest_bgm_table |
| 8 | Chest collection phase | quest_bgm_table |
| 9 | Quest clear victory BGM | fate_bgm_table, quest_bgm_table |
| 10 | End screen results BGM | quest_bgm_table |
| 11 | Boss appear action | fate_bgm_table, quest_bgm_table, boss_rush_ex_bgm_table |
| 12 | Special event phase | All tables |

**Notes:**
- Set types 2, 3, 5, 6, and 12 are available in all three BGM tables
- Set types 7, 8, and 10 are exclusive to `quest_bgm_table`
- Set type 9 is available in `quest_bgm_table` and `fate_bgm_table`
- The game has hardcoded checks for the special value `BGM_None` which silences music

Sources: [GBFRDataTools.Database/Headers/quest_bgm_table.headers:1-23](), [GBFRDataTools.Database/Headers/fate_bgm_table.headers:1-17](), [GBFRDataTools.Database/Headers/boss_rush_ex_bgm_table.headers:1-41]()

## Quest BGM Table

The `quest_bgm_table` is used for standard quests (category 4) without boss rush mode. This table provides the most comprehensive BGM coverage with dedicated set types for specific game events like boss appearances, time slow effects, and victory sequences.

**Table Structure: quest_bgm_table.tbl**

| Column | Type | Purpose |
|--------|------|---------|
| `Key` | hex_uint | Quest identifier used for lookup |
| `QuestSelectedLobbyBGMIdAndBgmSetTypeId0` | int | Event list ID for lobby/quest selected BGM (set type 0) |
| `BgmSetType1_EventListId` | int | Event list ID for standard battle BGM (set type 1) |
| `BgmSetType2_EventListId` | int | Event list ID for alternate battle BGM 1 (set type 2) |
| `BgmSetType3_EventListId` | int | Event list ID for alternate battle BGM 2 (set type 3) |
| `BossAppearActionBGMIdAndBGMSetTypeId11` | int | Event list ID for boss appearance (set type 11) |
| `BossAppearActionCompleteBGMIdAndBGMSetTypeId4` | int | Event list ID when boss appear action completes (set type 4) |
| `BgmSetType12_EventListId` | int | Event list ID for special event phase (set type 12) |
| `BgmSetType5_EventListId` | int | Event list ID for intense combat (set type 5) |
| `Unk10` | int | Unknown event list ID |
| `Unk11` | int | Unknown event list ID |
| `TimeSlowBGMIdAndBGMSetTypeId6` | int | Event list ID for time slow effect (set type 6) |
| `BossDyingBGMIdAndBGMSetTypeId7` | int | Event list ID for boss dying phase (set type 7) |
| `ChestCollectionBGMIdAndBGMSetTypeId8` | int | Event list ID for chest collection (set type 8) |
| `QuestClearBGMIdAndBGMSetTypeId9` | int | Event list ID for quest clear victory (set type 9) |
| `EndScreenBGMIdAndBGMSetTypeId10` | int | Event list ID for end screen results (set type 10) |

**Quest BGM Table Column Mapping**

```mermaid
graph LR
    subgraph "quest_bgm_table Columns"
        Set0["QuestSelectedLobbyBGMIdAndBgmSetTypeId0<br/>(set type 0)"]
        Set1["BgmSetType1_EventListId<br/>(set type 1)"]
        Set2["BgmSetType2_EventListId<br/>(set type 2)"]
        Set3["BgmSetType3_EventListId<br/>(set type 3)"]
        Set4["BossAppearActionCompleteBGMIdAndBGMSetTypeId4<br/>(set type 4)"]
        Set5["BgmSetType5_EventListId<br/>(set type 5)"]
        Set6["TimeSlowBGMIdAndBGMSetTypeId6<br/>(set type 6)"]
        Set7["BossDyingBGMIdAndBGMSetTypeId7<br/>(set type 7)"]
        Set8["ChestCollectionBGMIdAndBGMSetTypeId8<br/>(set type 8)"]
        Set9["QuestClearBGMIdAndBGMSetTypeId9<br/>(set type 9)"]
        Set10["EndScreenBGMIdAndBGMSetTypeId10<br/>(set type 10)"]
        Set11["BossAppearActionBGMIdAndBGMSetTypeId11<br/>(set type 11)"]
        Set12["BgmSetType12_EventListId<br/>(set type 12)"]
    end
    
    subgraph "FSM CallBgm Action"
        FSM["FSM provides bgmSetType<br/>(integer 0-12)"]
    end
    
    subgraph "Event List Lookup"
        EventList["quest_bgm_event_list<br/>(Key → BGMId)"]
    end
    
    FSM -->|"type = 0"| Set0
    FSM -->|"type = 1"| Set1
    FSM -->|"type = 2"| Set2
    FSM -->|"type = 3"| Set3
    FSM -->|"type = 4"| Set4
    FSM -->|"type = 5"| Set5
    FSM -->|"type = 6"| Set6
    FSM -->|"type = 7"| Set7
    FSM -->|"type = 8"| Set8
    FSM -->|"type = 9"| Set9
    FSM -->|"type = 10"| Set10
    FSM -->|"type = 11"| Set11
    FSM -->|"type = 12"| Set12
    
    Set0 -->|"EventListId"| EventList
    Set1 -->|"EventListId"| EventList
    Set2 -->|"EventListId"| EventList
    Set3 -->|"EventListId"| EventList
    Set4 -->|"EventListId"| EventList
    Set5 -->|"EventListId"| EventList
    Set6 -->|"EventListId"| EventList
    Set7 -->|"EventListId"| EventList
    Set8 -->|"EventListId"| EventList
    Set9 -->|"EventListId"| EventList
    Set10 -->|"EventListId"| EventList
    Set11 -->|"EventListId"| EventList
    Set12 -->|"EventListId"| EventList
```

Sources: [GBFRDataTools.Database/Headers/quest_bgm_table.headers:1-23]()

## Fate BGM Table

The `fate_bgm_table` is used for fate episode quests (category 3). Fate episodes are character-specific story quests, so this table emphasizes narrative BGM transitions rather than boss-specific events.

**Table Structure: fate_bgm_table.tbl**

| Column | Type | Purpose |
|--------|------|---------|
| `Key` | hash_string | Quest identifier (hashed string) used for lookup |
| `BgmSetType0_EventListId` | int | Event list ID for lobby/selected BGM (set type 0) |
| `BgmSetType1_EventListId` | int | Event list ID for standard battle BGM (set type 1) |
| `BgmSetType2_EventListId` | int | Event list ID for alternate battle BGM 1 (set type 2) |
| `BgmSetType3_EventListId` | int | Event list ID for alternate battle BGM 2 (set type 3) |
| `BgmSetType11_EventListId` | int | Event list ID for special event trigger (set type 11) |
| `BgmSetType4_EventListId` | int | Event list ID for combat phase transition (set type 4) |
| `BgmSetType12_EventListId` | int | Event list ID for special event phase (set type 12) |
| `BgmSetType5_EventListId` | int | Event list ID for intense combat (set type 5) |
| `Unk10` | int | Unknown event list ID |
| `Unk11` | int | Unknown event list ID |
| `BgmSetType6_EventListId` | int | Event list ID for time slow effect (set type 6) |
| `BgmSetType9_EventListId` | int | Event list ID for quest clear victory (set type 9) |

**Key Differences from quest_bgm_table:**
- Uses `hash_string` for the key instead of `hex_uint`
- Does not include boss-specific events (set types 7, 8, 10)
- Includes set type 9 for quest clear victory
- Simpler structure focused on narrative pacing

Sources: [GBFRDataTools.Database/Headers/fate_bgm_table.headers:1-17]()

## Boss Rush Ex BGM Table

The `boss_rush_ex_bgm_table` is used for boss rush quests (category 4 with boss rush enabled in `BaseInfo`). This table has the most complex structure with support for multiple event list IDs per set type, allowing for sequential BGM progression through boss waves.

**Table Structure: boss_rush_ex_bgm_table.tbl**

Each set type has 4 event list ID columns, enabling different BGM for each wave/phase of the boss rush:

| Set Type | Column Pattern | Purpose |
|----------|----------------|---------|
| 2 | `BgmSetType2_EventListId1` through `EventListId4` | Alternate battle BGM 1 (4 phases) |
| 3 | `BgmSetType3_EventListId1` through `EventListId4` | Alternate battle BGM 2 (4 phases) |
| 11 | `BgmSetType11_EventListId1` through `EventListId4` | Boss appear action (4 phases) |
| 4 | `BgmSetType4_EventListId1` through `EventListId4` | Boss appear complete (4 phases) |
| 12 | `BgmSetType12_EventListId1` through `EventListId4` | Special event phase (4 phases) |
| 5 | `BgmSetType5_EventListId1` through `EventListId4` | Intense combat (4 phases) |
| 6 | `BgmSetType6_EventListId1` through `EventListId4` | Time slow effect (4 phases) |
| Unknown | `Unk25` through `Unk32` | Unknown purpose (8 columns) |

| Column | Type | Purpose |
|--------|------|---------|
| `Key` | hash_string | Quest identifier (hashed string) used for lookup |

**Boss Rush Sequential BGM Selection**

```mermaid
graph TD
    FSM["FSM CallBgm Action<br/>(bgmSetType)"]
    
    FSM --> CheckType["Check bgmSetType value"]
    
    CheckType --> Type2["Set Type 2"]
    CheckType --> Type3["Set Type 3"]
    CheckType --> Type4["Set Type 4"]
    CheckType --> Type5["Set Type 5"]
    CheckType --> Type6["Set Type 6"]
    CheckType --> Type11["Set Type 11"]
    CheckType --> Type12["Set Type 12"]
    
    Type2 --> Wave2["Determine current wave<br/>(1-4)"]
    Type3 --> Wave3["Determine current wave<br/>(1-4)"]
    Type4 --> Wave4["Determine current wave<br/>(1-4)"]
    Type5 --> Wave5["Determine current wave<br/>(1-4)"]
    Type6 --> Wave6["Determine current wave<br/>(1-4)"]
    Type11 --> Wave11["Determine current wave<br/>(1-4)"]
    Type12 --> Wave12["Determine current wave<br/>(1-4)"]
    
    Wave2 --> Select2["Select EventListId1-4<br/>from BgmSetType2 columns"]
    Wave3 --> Select3["Select EventListId1-4<br/>from BgmSetType3 columns"]
    Wave4 --> Select4["Select EventListId1-4<br/>from BgmSetType4 columns"]
    Wave5 --> Select5["Select EventListId1-4<br/>from BgmSetType5 columns"]
    Wave6 --> Select6["Select EventListId1-4<br/>from BgmSetType6 columns"]
    Wave11 --> Select11["Select EventListId1-4<br/>from BgmSetType11 columns"]
    Wave12 --> Select12["Select EventListId1-4<br/>from BgmSetType12 columns"]
    
    Select2 --> Lookup["quest_bgm_event_list lookup"]
    Select3 --> Lookup
    Select4 --> Lookup
    Select5 --> Lookup
    Select6 --> Lookup
    Select11 --> Lookup
    Select12 --> Lookup
    
    Lookup --> BGM["Play BGM track"]
```

**Example:** If a boss rush quest is on wave 3 and an FSM triggers `CallBgm` with `bgmSetType = 11`, the system retrieves the value from `BgmSetType11_EventListId3`, then looks up the corresponding BGM ID in `quest_bgm_event_list`.

Sources: [GBFRDataTools.Database/Headers/boss_rush_ex_bgm_table.headers:1-41]()

## Event List Lookup Table

The `quest_bgm_event_list` table serves as the final lookup stage, converting event list IDs to actual BGM track identifiers. All three BGM tables reference this table to resolve their event list ID values to playable BGM strings.

**Table Structure: quest_bgm_event_list.tbl**

| Column | Type | Max Length | Purpose |
|--------|------|------------|---------|
| `Key` | uint | - | Event list ID used as lookup key |
| `BGMId` | raw_string | 40 characters | BGM track identifier string |

**Special Values:**
- The game has a hardcoded check for the string `BGM_None`, which stops BGM playback when encountered

**Event List Resolution Flow**

```mermaid
graph LR
    subgraph "BGM Table Lookup"
        QuestId["Quest Identifier"]
        BgmTable["quest_bgm_table /<br/>fate_bgm_table /<br/>boss_rush_ex_bgm_table"]
        SetType["FSM bgmSetType parameter"]
        EventListId["Event List ID value<br/>(integer)"]
    end
    
    subgraph "Event List Resolution"
        EventListTable["quest_bgm_event_list"]
        Key["Key column<br/>(uint)"]
        BGMId["BGMId column<br/>(raw_string, max 40 chars)"]
    end
    
    subgraph "BGM Playback"
        Check["Check for BGM_None<br/>(hardcoded)"]
        Silence["Stop BGM playback"]
        Play["Play BGM track"]
    end
    
    QuestId --> BgmTable
    SetType --> BgmTable
    BgmTable --> EventListId
    
    EventListId -->|"Lookup by Key"| EventListTable
    EventListTable --> Key
    Key --> BGMId
    
    BGMId --> Check
    Check -->|"= BGM_None"| Silence
    Check -->|"other value"| Play
```

**Example Resolution:**
1. Quest `q00001` (category 4, no boss rush) triggers FSM `CallBgm` with `bgmSetType = 2`
2. System looks up quest in `quest_bgm_table` by hex uint key
3. Retrieves value from `BgmSetType2_EventListId` column (e.g., value `1234`)
4. Looks up `Key = 1234` in `quest_bgm_event_list`
5. Retrieves `BGMId` string (e.g., `BGM_Battle_Standard`)
6. Plays BGM track `BGM_Battle_Standard`

Sources: [GBFRDataTools.Database/Headers/quest_bgm_event_list.headers:1-7]()

## FSM Integration

BGM changes are triggered by the `CallBgm` FSM action during quest execution. The FSM system controls when BGM transitions occur based on game state, enemy behavior, and quest events.

**FSM CallBgm Action Parameters:**
- `bgmSetType` (int): Specifies which BGM set type to activate (0-12)
- Context: Quest category determines which BGM table is queried

**Common FSM BGM Trigger Scenarios:**

| Game Event | Typical bgmSetType | FSM Context |
|------------|-------------------|-------------|
| Quest starts / Player enters arena | 1 | Quest initialization node |
| Boss enemy spawns | 11 | Enemy spawn state transition |
| Boss health reaches threshold | 5 | Boss health condition trigger |
| Boss enters dying animation | 7 | Boss death state (quest_bgm_table only) |
| Player triggers time slow ability | 6 | Player action response |
| All enemies defeated | 8 | Victory condition check |
| Quest clear screen | 9 | Quest complete state |
| Results screen displays | 10 | End screen state (quest_bgm_table only) |

**BGM State Machine Integration**

```mermaid
graph TD
    subgraph "FSM Quest Flow"
        QuestStart["Quest Start Node"]
        BattleStart["Battle Start State"]
        BossSpawn["Boss Spawn Transition"]
        BossPhase2["Boss Phase 2<br/>(health threshold)"]
        BossDying["Boss Dying State"]
        Victory["Victory Condition"]
        QuestClear["Quest Clear State"]
        Results["Results Screen State"]
    end
    
    subgraph "CallBgm Actions"
        CallBgm1["CallBgm(bgmSetType=1)<br/>Standard Battle"]
        CallBgm11["CallBgm(bgmSetType=11)<br/>Boss Appear"]
        CallBgm5["CallBgm(bgmSetType=5)<br/>Intense Combat"]
        CallBgm7["CallBgm(bgmSetType=7)<br/>Boss Dying"]
        CallBgm8["CallBgm(bgmSetType=8)<br/>Chest Collection"]
        CallBgm9["CallBgm(bgmSetType=9)<br/>Quest Clear"]
        CallBgm10["CallBgm(bgmSetType=10)<br/>End Screen"]
    end
    
    subgraph "BGM Resolution"
        TableLookup["BGM Table Lookup"]
        EventListLookup["quest_bgm_event_list Lookup"]
        PlayBGM["Play BGM Track"]
    end
    
    QuestStart --> BattleStart
    BattleStart --> CallBgm1
    
    BattleStart --> BossSpawn
    BossSpawn --> CallBgm11
    
    BossSpawn --> BossPhase2
    BossPhase2 --> CallBgm5
    
    BossPhase2 --> BossDying
    BossDying --> CallBgm7
    
    BossDying --> Victory
    Victory --> CallBgm8
    
    Victory --> QuestClear
    QuestClear --> CallBgm9
    
    QuestClear --> Results
    Results --> CallBgm10
    
    CallBgm1 --> TableLookup
    CallBgm11 --> TableLookup
    CallBgm5 --> TableLookup
    CallBgm7 --> TableLookup
    CallBgm8 --> TableLookup
    CallBgm9 --> TableLookup
    CallBgm10 --> TableLookup
    
    TableLookup --> EventListLookup
    EventListLookup --> PlayBGM
```

For detailed information on FSM structure, actions, and conditions, see [FSM System](#8). For quest-specific FSM data, see [Quest System](#11.2).

Sources: [GBFRDataTools.Database/Headers/quest_bgm_table.headers:1-2](), [GBFRDataTools.Database/Headers/fate_bgm_table.headers:1-2](), [GBFRDataTools.Database/Headers/boss_rush_ex_bgm_table.headers:1-2]()

## Database Schema Files

The BGM system database schemas are defined in `.headers` files that specify column names, types, and relationships. These files are used by the Database System to convert between binary `.tbl` files and SQLite format.

**BGM Schema Files:**

| File Path | Purpose | Quest Category |
|-----------|---------|----------------|
| `GBFRDataTools.Database/Headers/quest_bgm_table.headers` | Normal quest BGM mappings | Category 4 (no boss rush) |
| `GBFRDataTools.Database/Headers/fate_bgm_table.headers` | Fate episode BGM mappings | Category 3 |
| `GBFRDataTools.Database/Headers/boss_rush_ex_bgm_table.headers` | Boss rush BGM mappings (multi-phase) | Category 4 (boss rush enabled) |
| `GBFRDataTools.Database/Headers/quest_bgm_event_list.headers` | Event list ID to BGM ID lookup | Referenced by all tables |

For information on how to work with these schema files and convert between `.tbl` and SQLite formats, see [Table Format and Schema](#5.1) and [SQLite Conversion](#5.2).

Sources: [GBFRDataTools.Database/Headers/quest_bgm_table.headers](), [GBFRDataTools.Database/Headers/fate_bgm_table.headers](), [GBFRDataTools.Database/Headers/boss_rush_ex_bgm_table.headers](), [GBFRDataTools.Database/Headers/quest_bgm_event_list.headers]()

---

