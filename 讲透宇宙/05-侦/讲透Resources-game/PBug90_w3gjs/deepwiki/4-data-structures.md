<!-- source: DeepWiki mcp.deepwiki.com · repo PBug90/w3gjs · page 4 Data Structures · fetched 2026-11-16 -->

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/output.json](examples/output.json)
- [src/types.ts](src/types.ts)
- [test/replays/130/__snapshots__/replays.test.ts.snap](test/replays/130/__snapshots__/replays.test.ts.snap)
- [test/replays/132/__snapshots__/replays.test.ts.snap](test/replays/132/__snapshots__/replays.test.ts.snap)

</details>



This document provides a comprehensive overview of the core data structures used in the w3gjs Warcraft 3 replay parser. These structures form the foundation for representing parsed replay data, including player information, actions, game entities, and match statistics. For information about the parsing process itself, see [Parsing Pipeline](#2.1).

## Core Types and Enumerations

The system defines several fundamental types and enumerations that are used throughout the codebase:

### Race Enumeration

```typescript
enum Race {
  Human = "H",
  NightElf = "N",
  Orc = "O",
  Undead = "U",
  Random = "R",
}
```

### Item ID Types

Items in Warcraft 3 can be identified in two different formats, represented by a union type:

```typescript
type ItemID = AlphaNumericItemId | StringEncodedItemId;

interface AlphaNumericItemId {
  type: "alphanumeric";
  value: number[];
}

interface StringEncodedItemId {
  type: "stringencoded";
  value: string;
}
```

Sources: [src/types.ts:4-22]()

## Data Structure Hierarchy

The following diagram illustrates the hierarchical organization of the primary data structures in the w3gjs system:

```mermaid
classDiagram
  class "ParserOutput" {
    id: string
    gamename: string
    randomseed: number
    startSpots: number
    observers: string[]
    players: Player[]
    matchup: string
    creator: string
    type: string
    chat: ChatMessage[]
    map: MapInfo
    buildNumber: number
    version: string
    duration: number
    settings: GameSettings
    winningTeamId: number
  }

  class "Player" {
    id: number
    name: string
    race: Race
    raceDetected: Race
    teamid: number
    color: string
    apm: number
    actions: ActionCount
    units: EntityData
    buildings: EntityData
    items: EntityData
    upgrades: EntityData
    heroes: Hero[]
    groupHotkeys: HotkeyData
    resourceTransfers: ResourceTransfer[]
  }

  class "EntityData" {
    summary: Record~string,number~
    order: EntityOrder[]
  }

  class "EntityOrder" {
    id: string
    ms: number
  }

  class "Hero" {
    id: string
    level: number
    abilities: Record~string,number~
    abilityOrder: AbilityEvent[]
    retrainingHistory: RetrainingEvent[]
  }

  class "GameSettings" {
    observerMode: ObserverMode
    fixedTeams: boolean
    fullSharedUnitControl: boolean
    alwaysVisible: boolean
    hideTerrain: boolean
    mapExplored: boolean
    teamsTogether: boolean
    randomHero: boolean
    randomRaces: boolean
    speed: number
  }

  "ParserOutput" --> "Player" : contains[]
  "ParserOutput" --> "GameSettings" : contains
  "Player" --> "EntityData" : units/buildings/items/upgrades
  "Player" --> "Hero" : contains[]
  "EntityData" --> "EntityOrder" : contains[]
```

Sources: [src/types.ts:23-61](), [examples/output.json]()

## Parser Output Structure

The main result of the parsing process is a `ParserOutput` object, which contains all information extracted from a replay file. This structure is defined in the `ParserOutput` interface:

```typescript
export interface ParserOutput {
  id: string;                   // Unique replay identifier
  gamename: string;             // Game name
  randomseed: number;           // Random seed used for the game
  startSpots: number;           // Number of starting spots on the map
  observers: string[];          // List of observer names
  players: Player[];            // Array of player data
  matchup: string;              // Game matchup (e.g., "HUvNE")
  creator: string;              // Replay creator
  type: string;                 // Game type (e.g., "1on1", "2on2")
  chat: ChatMessage[];          // Array of chat messages
  apm: {
    trackingInterval: number;   // Interval for APM tracking (ms)
  };
  map: {                        // Map information
    path: string;               // Full map path
    file: string;               // Map filename
    checksum: string;           // Map checksum
    checksumSha1: string;       // SHA-1 checksum
  };
  buildNumber: number;          // Game build number
  version: string;              // Game version
  duration: number;             // Game duration in milliseconds
  expansion: boolean;           // Whether the game is from the expansion
  parseTime: number;            // Time taken to parse the replay (ms)
  winningTeamId: number;        // ID of the winning team (-1 if unknown)
  settings: {                   // Game settings
    observerMode: ObserverMode; // Observer mode setting
    fixedTeams: boolean;        // Whether teams are fixed
    fullSharedUnitControl: boolean; // Full shared unit control
    alwaysVisible: boolean;     // Map always visible
    hideTerrain: boolean;       // Hidden terrain
    mapExplored: boolean;       // Map explored
    teamsTogether: boolean;     // Teams together
    randomHero: boolean;        // Random hero
    randomRaces: boolean;       // Random races
    speed: number;              // Game speed
  };
}
```

Here's an example of what a parsed replay looks like:

```json
{
  "id": "d1d3fe001da1f103866ed0730d7a8095d8db5f0fe960ad16d1a39c3e45d6e7e5",
  "gamename": "Laddergame",
  "randomseed": 523333786,
  "startSpots": 4,
  "observers": [],
  "players": [...],  // Array of player objects
  "matchup": "HUvHU",
  "creator": "psl.tft.nl-0",
  "type": "2on2",
  "chat": [...],     // Array of chat messages
  "apm": {
    "trackingInterval": 60000
  },
  "map": {
    "path": "Maps\\w3arena\\w3arena__maelstrom__v2.w3x",
    "file": "w3arena__maelstrom__v2.w3x",
    "checksum": "b4230d1e",
    "checksumSha1": "1f75e2a24fd995a6d7b123bb44d8afae7b5c6222"
  },
  "version": "1.26",
  "buildNumber": 6059,
  "duration": 193850,
  "expansion": true,
  "settings": {
    "referees": false,
    "observerMode": "NONE",
    "fixedTeams": true,
    "fullSharedUnitControl": false,
    "alwaysVisible": false,
    "hideTerrain": false,
    "mapExplored": false,
    "teamsTogether": true,
    "randomHero": false,
    "randomRaces": false,
    "speed": 2
  },
  "parseTime": 148,
  "winningTeamId": -1
}
```

Sources: [src/types.ts:23-61](), [examples/output.json:1-1057]()

## Player Data Structure

The `Player` class stores all information related to a single player in the game. This includes their general information, actions, units, buildings, items, upgrades, and heroes.

```mermaid
classDiagram
  class "Player" {
    id: number
    name: string
    race: Race
    raceDetected: Race
    teamid: number
    color: string
    apm: number
  }

  class "ActionCount" {
    timed: number[]
    assigngroup: number
    rightclick: number
    basic: number
    buildtrain: number
    ability: number
    item: number
    select: number
    removeunit: number
    subgroup: number
    selecthotkey: number
    esc: number
  }

  class "GroupHotkeys" {
    [0-9]: HotkeyData
  }

  class "HotkeyData" {
    assigned: number
    used: number
  }

  class "EntityTracking" {
    summary: Object
    order: EntityOrder[]
  }

  class "ResourceTransfer" {
    gold: number
    lumber: number
    msElapsed: number
    playerId: number
    playerName: string
    slot: number
  }

  "Player" --> "ActionCount" : actions
  "Player" --> "GroupHotkeys" : groupHotkeys
  "Player" --> "EntityTracking" : units
  "Player" --> "EntityTracking" : buildings
  "Player" --> "EntityTracking" : items
  "Player" --> "EntityTracking" : upgrades
  "Player" --> "ResourceTransfer" : resourceTransfers[]
```

Here's an example snippet of a player object from a parsed replay:

```json
{
  "actions": {
    "timed": [216, 338, 259, 42],
    "assigngroup": 14,
    "rightclick": 85,
    "basic": 13,
    "buildtrain": 13,
    "ability": 1,
    "item": 0,
    "select": 58,
    "removeunit": 0,
    "subgroup": 0,
    "selecthotkey": 656,
    "esc": 0
  },
  "groupHotkeys": {
    "0": { "assigned": 0, "used": 0 },
    "1": { "assigned": 4, "used": 62 },
    // ... other hotkeys
  },
  "buildings": {
    "summary": {
      "ugrv": 1,
      "usep": 1,
      "uaod": 1,
      "uzig": 2,
      "utom": 1
    },
    "order": [
      { "id": "ugrv", "ms": 13850 },
      { "id": "usep", "ms": 22100 },
      // ... other buildings
    ]
  },
  "items": {
    "summary": { "rnec": 1 },
    "order": [
      { "id": "rnec", "ms": 169700 }
    ]
  },
  "units": {
    "summary": {
      "uaco": 2,
      "ugho": 1,
      "ucry": 5
    },
    "order": [
      { "id": "uaco", "ms": 4125 },
      // ... other units
    ]
  },
  "color": "#ff0303",
  "heroes": [
    {
      "level": 1,
      "abilities": { "AUdc": 1 },
      "id": "Udea",
      "abilityOrder": [
        { "type": "ability", "time": 169250, "value": "AUdc" }
      ],
      "retrainingHistory": []
    }
  ],
  "name": "Numedynumnum",
  "race": "U",
  "raceDetected": "U",
  "teamid": 0,
  "apm": 265,
  "id": 2,
  "resourceTransfers": []
}
```

Sources: [examples/output.json:7-181](), [test/replays/130/__snapshots__/replays.test.ts.snap:4-598]()

## Entity Tracking Structures

The system uses consistent structures for tracking different types of game entities:

### Entity Summary and Order

All game entities (units, buildings, items, upgrades) use the same tracking pattern:

1. **Summary** - Counts of each entity type using a record/object
2. **Order** - Chronological list of when entities were created or acquired

```typescript
// Example structure for Buildings
buildings: {
  summary: {
    "halt": 1,  // 1 Human Altar
    "hbar": 1,  // 1 Human Barracks
    "hhou": 3   // 3 Human Farms
  },
  order: [
    { id: "halt", ms: 6800 },  // Human Altar at 6.8 seconds
    { id: "hhou", ms: 21950 }, // Human Farm at 21.95 seconds
    { id: "hbar", ms: 23450 }  // Human Barracks at 23.45 seconds
  ]
}
```

Sources: [examples/output.json:65-97](), [test/replays/130/__snapshots__/replays.test.ts.snap:40-135]()

## Hero and Ability Structure

Heroes have a specialized data structure to track their levels, abilities, and retraining history:

```mermaid
classDiagram
  class "Hero" {
    id: string
    level: number
    abilities: Record~string,number~
    abilityOrder: AbilityEvent[]
    retrainingHistory: RetrainingEvent[]
  }

  class "AbilityEvent" {
    time: number
    type: string
    value: string
  }

  class "RetrainingEvent" {
    time: number
    before: Record~string,number~
    after: Record~string,number~
  }

  "Hero" --> "AbilityEvent" : contains[]
  "Hero" --> "RetrainingEvent" : contains[]
```

Example hero structure from a replay:

```json
{
  "level": 4,
  "abilities": {
    "AHad": 2,
    "AHhb": 2
  },
  "id": "Hpal",
  "abilityOrder": [
    {
      "time": 166550,
      "type": "ability",
      "value": "AHhb"
    },
    {
      "time": 226152,
      "type": "ability",
      "value": "AHad"
    },
    {
      "time": 298939,
      "type": "ability",
      "value": "AHhb"
    },
    {
      "time": 592029,
      "type": "ability",
      "value": "AHad"
    }
  ],
  "retrainingHistory": []
}
```

Sources: [test/replays/130/__snapshots__/replays.test.ts.snap:179-236](), [test/replays/132/__snapshots__/replays.test.ts.snap:2217-2242]()

## Action Tracking Structure

The system tracks various types of player actions throughout the game, storing both cumulative counts and a time series:

```mermaid
graph TD
    subgraph "Actions Structure"
        A["actions"] --> B1["timed: number[]"]
        A --> B2["ability: number"]
        A --> B3["assigngroup: number"]
        A --> B4["basic: number"]
        A --> B5["buildtrain: number"]
        A --> B6["esc: number"]
        A --> B7["item: number"]
        A --> B8["removeunit: number"]
        A --> B9["rightclick: number"]
        A --> B10["select: number"]
        A --> B11["selecthotkey: number"]
        A --> B12["subgroup: number"]
    end

    C["Player Object"] --> A
    A --> D["APM Calculation"]
```

Each action type represents different player interactions:
- `rightclick`: Movement commands
- `ability`: Ability usage
- `buildtrain`: Building construction and unit training
- `item`: Item usage
- `select`/`selecthotkey`: Unit selection
- `assigngroup`: Creating control groups
- `timed`: Array of actions per time interval (used for APM calculation)

Sources: [examples/output.json:9-22](), [test/replays/130/__snapshots__/replays.test.ts.snap:5-37]()

## Chat Message Structure

Chat messages in replays are stored with information about the sender, time, and message mode:

```typescript
interface ChatMessage {
  playerName: string;  // Name of the sender
  playerId: number;    // ID of the sender
  message: string;     // Content of the message
  mode: string;        // Message mode (e.g., "All", "Team")
  timeMS: number;      // Time in milliseconds
}
```

Example chat message:

```json
{
  "playerName": "FarFromAnyRoad",
  "playerId": 3,
  "message": "gg",
  "mode": "Team",
  "timeMS": 7700
}
```

Sources: [examples/output.json:719-747]()

## Data Flow Between Structures

This diagram illustrates how data flows between the various structures during the replay parsing process:

```mermaid
flowchart TD
    W3G[".w3g Replay File"] --> Parser["ReplayParser"]
    Parser --> Output["ParserOutput"]
    
    Output --> Meta["Game Metadata\nid, name, version, etc."]
    Output --> MapInfo["Map Information\npath, file, checksums"]
    Output --> Players["Players Array"]
    Output --> GameSettings["Game Settings\nobserverMode, fixedTeams, etc."]
    Output --> Chat["Chat Messages"]
    
    Players --> P1["Player 1"]
    Players --> P2["Player 2"]
    Players --> PN["Player N..."]
    
    P1 --> BasicInfo["Basic Info\nname, race, team, color"]
    P1 --> Actions["Actions\nrightclick, ability, etc."]
    P1 --> Entities["Game Entities\nunits, buildings, items"]
    P1 --> Heroes["Heroes\nlevels, abilities"]
    P1 --> HotKeys["Group Hotkeys\nassigned, used"]
    
    Actions --> APM["APM Calculation"]
    Heroes --> AbilityOrder["Ability Learning Order"]
    Entities --> EntitySummary["Entity Summary\nTotal counts by type"]
    Entities --> EntityOrder["Entity Order\nChronological acquisition"]
```

The complete system provides a comprehensive representation of all meaningful gameplay data from a Warcraft 3 replay, allowing for deep analysis of player performance, strategies, and game statistics.

Sources: [src/types.ts:23-61](), [examples/output.json]()

---

