<!-- source: DeepWiki mcp.deepwiki.com · repo PBug90/w3gjs · page 5 Replay Analysis Algorithms · fetched 2026-11-16 -->

# Replay Analysis Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/algorithms.md](docs/algorithms.md)
- [src/W3GReplay.ts](src/W3GReplay.ts)

</details>



## Overview

This document details the key algorithms used in w3gjs for analyzing Warcraft III replay files (`.w3g`). The algorithms focus on identifying replays, determining matchups, detecting winners, and analyzing other replay-specific data. These algorithms serve as the analytical core of the parsing system, transforming raw replay data into meaningful information.

For information about the overall parsing pipeline, see [Parsing Pipeline](#2.1). For details on the data structures used, see [Data Structures](#4).

## Replay Identification Algorithm

The replay identification algorithm generates a unique identifier for each replay file. This is crucial for detecting duplicate replays across different sources.

### Purpose and Requirements

- Generate consistent identifiers regardless of when a player saved the replay
- Produce the same identifier for all participants of the same game
- Be resilient to minor differences in replay files caused by different save times
- Use only data that is guaranteed to be consistent across all versions of a replay

### Implementation

```mermaid
flowchart TD
    A["Start"] --> B["Filter out observer players"]
    B --> C["Sort players by ID"]
    C --> D["Concatenate player names"]
    D --> E["Combine with game random seed and map name"]
    E --> F["Generate SHA-256 hash"]
    F --> G["Return hash as replay ID"]
```

The algorithm works as follows:

1. Filter out all observer players from the player list
2. Sort the remaining players by their ID
3. Concatenate all player names into a single string
4. Combine this string with the game's random seed and map name
5. Generate a SHA-256 hash of the resulting string
6. Use this hash as the unique identifier for the replay

The algorithm is implemented in the `generateID()` method of the `W3GReplay` class:

[src/W3GReplay.ts:382-398]()

Sources: src/W3GReplay.ts, docs/algorithms.md

## Game Type Determination

The game type determination algorithm identifies the format of the game (e.g., 1v1, 2v2, 3v3, FFA).

### Implementation

```mermaid
flowchart TD
    A["Start"] --> B["Create empty team races object"]
    B --> C["For each player not an observer"]
    C --> D["Add player race to team races object"]
    C -->|"All players processed"| E["Map team sizes to string format"]
    E --> F["Join with 'on' separator"]
    F --> G["Store as game type"]
```

The algorithm:

1. Creates a mapping of team IDs to arrays of player races
2. Populates this mapping with race information for all non-observer players
3. Maps each team's size to create an array of team sizes
4. Sorts this array numerically
5. Joins the sorted array with "on" as separator (e.g., "1on1", "2on2")

This algorithm is implemented in the `determineMatchup()` method, specifically in lines 372-375:

[src/W3GReplay.ts:372-375]()

Sources: src/W3GReplay.ts

## Matchup Determination Algorithm

The matchup determination algorithm creates a standardized representation of the racial composition of teams.

### Purpose

- Create a consistent representation of team matchups regardless of player or team order
- Allow for easy identification of game balance scenarios (e.g., Human vs. Orc, Undead+Human vs. Orc+Night Elf)

### Implementation

```mermaid
flowchart TD
    A["Start"] --> B["Create empty team races object"]
    B --> C["For each player not an observer"]
    C --> D["Add player race to team races object"]
    C -->|"All players processed"| E["For each team, sort races alphabetically"]
    E --> F["Sort teams alphabetically"]
    F --> G["Join teams with 'v' separator"]
    G --> H["Store as matchup string"]
```

The algorithm:

1. Builds a mapping of team IDs to arrays of player races
2. For each team, sorts the race identifiers alphabetically
3. Joins the sorted races for each team (e.g., "HU" for Human+Undead)
4. Sorts the team race strings alphabetically
5. Joins the sorted team strings with "v" as separator (e.g., "HUvON")

This ensures that "HOvHU" and "HUvHO" represent the same matchup. The algorithm is implemented in the `determineMatchup()` method, specifically in lines 376-379:

[src/W3GReplay.ts:376-379]()

Sources: src/W3GReplay.ts, docs/algorithms.md

## Winner Detection Algorithm

The winner detection algorithm attempts to determine the winning team in 1v1 games based on leave events.

### Limitations

- Currently only works for 1v1 games
- Relies on leave events and their reasons to determine the winner

### Implementation

```mermaid
flowchart TD
    A["Start"] --> B{"Is game type 1on1?"}
    B -->|"No"| C["Skip winner detection"]
    B -->|"Yes"| D["Process leave events"]
    D --> E{"Is player an observer?"}
    E -->|"Yes"| D
    E -->|"No"| F{"Leave result is '09000000'?"}
    F -->|"Yes"| G["Set winning team to player's team"]
    F -->|"No"| H{"Leave reason is '0c000000'?"}
    H -->|"Yes"| G
    H -->|"No"| I{"Is this the last leave event?"}
    I -->|"Yes"| G
    I -->|"No"| D
    G --> J["Return winning team ID"]
```

The algorithm:

1. Checks if the game is a 1v1 match
2. If so, processes all leave events in order
3. Skips observer leave events
4. If a leave result is "09000000" (victory), sets the player's team as the winning team
5. If a leave reason is "0c000000", sets the player's team as the winning team
6. If processing the last leave event, sets that player's team as the winning team

This algorithm is implemented in the `determineWinningTeam()` method:

[src/W3GReplay.ts:142-165]()

Sources: src/W3GReplay.ts

## Resource Trading Analysis

The resource trading analysis tracks the exchange of resources between players during a game.

### Implementation

```mermaid
flowchart TD
    A["Action block received"] --> B{"Is action ID 0x51?"}
    B -->|"No"| C["Process other action types"]
    B -->|"Yes"| D["Get player by slot ID"]
    D --> E{"Player found?"}
    E -->|"No"| F["Skip processing"]
    E -->|"Yes"| G["Create transfer resource action with player info"]
    G --> H["Call player.handle0x51 with action"]
```

The resource trading analysis:

1. Identifies action blocks with ID 0x51 (resource transfer actions)
2. Maps the slot ID in the action to a player ID
3. Creates a resource transfer action with player information
4. Passes this action to the player's handler for processing

This algorithm is implemented in the `handleActionBlock()` method, specifically the case for action ID 0x51:

[src/W3GReplay.ts:339-350]()

Sources: src/W3GReplay.ts

## Observer Mode Detection

The observer mode detection algorithm determines the observer mode used in the game.

### Implementation

```mermaid
flowchart TD
    A["Start"] --> B{"Referee flag true AND\n(observerMode is 3 or 0)?"}
    B -->|"Yes"| C["Return REFEREES mode"]
    B -->|"No"| D{"observerMode is 2?"}
    D -->|"Yes"| E["Return ON_DEFEAT mode"]
    D -->|"No"| F{"observerMode is 3?"}
    F -->|"Yes"| G["Return FULL mode"]
    F -->|"No"| H["Return NONE mode"]
```

The algorithm:

1. Checks the referee flag and observer mode number
2. Determines the appropriate observer mode enum value:
   - `REFEREES` if referee flag is true and observer mode is 3 or 0
   - `ON_DEFEAT` if observer mode is 2
   - `FULL` if observer mode is 3
   - `NONE` otherwise

This algorithm is implemented in the `getObserverMode()` method:

[src/W3GReplay.ts:421-433]()

Sources: src/W3GReplay.ts

## Integration of Algorithms in the Replay Analysis Process

This diagram shows how the various algorithms fit together in the overall replay analysis process:

```mermaid
flowchart TD
    A["Parse replay file"] --> B["Process game data blocks"]
    B --> C["Process time slots and commands"]
    C --> D["Track player actions, units, buildings"]
    D --> E["Analyze completed replay"]
    
    E --> F["Generate replay ID\ngenerateID()"]
    E --> G["Determine matchup\ndetermineMatchup()"]
    E --> H["Determine winner\ndetermineWinningTeam()"]
    E --> I["Cleanup and finalize"]
    
    F & G & H --> J["Produce final replay analysis output"]
    I --> J
```

The algorithms are integrated into the W3GReplay class and called during the parse process:

[src/W3GReplay.ts:113-140]()

Sources: src/W3GReplay.ts

## Algorithm Performance Considerations

All the replay analysis algorithms are designed to be fast and efficient, with O(n) complexity where n is the number of players or actions. The most computationally intensive operations are:

1. Parsing the entire replay file - O(m) where m is the size of the file
2. Processing action blocks - O(a) where a is the number of actions
3. Generating the replay ID - O(p) where p is the number of players

The overall performance is tracked during parsing:

```typescript
parseTime: Math.round(performance.now() - this.parseStartTime)
```

This value is included in the final parser output and represents the time taken to parse and analyze the replay file.

Sources: src/W3GReplay.ts

## Summary

The w3gjs library implements several key algorithms for analyzing Warcraft III replay files. These algorithms work together to:

1. Generate unique identifiers for replays
2. Determine game types and matchups
3. Detect winners in 1v1 games
4. Analyze resource trading between players
5. Detect observer modes

These algorithms form the analytical backbone of the replay parsing system, transforming raw binary data into meaningful, structured information about games.

---

