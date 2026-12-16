<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · extra page Race Management · fetched 2026-11-12 -->

# Race Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modes/follow_the_leader.cpp
- src/modes/follow_the_leader.hpp
- src/modes/linear_world.cpp
- src/modes/linear_world.hpp
- src/modes/standard_race.cpp
- src/modes/standard_race.hpp
- src/modes/three_strikes_battle.cpp
- src/modes/three_strikes_battle.hpp
- src/modes/world.cpp
- src/modes/world.hpp
- src/modes/world_with_rank.cpp
- src/modes/world_with_rank.hpp
- src/race/race_manager.cpp
- src/race/race_manager.hpp
- src/states_screens/race_result_gui.cpp
- src/states_screens/race_result_gui.hpp

</details>



This document details the race management system in SuperTuxKart, which is responsible for controlling the race flow, tracking race progress, and handling race completion. It covers how races are initialized, managed during gameplay, and finalized with results. For information about specific race modes and their unique gameplay mechanics, see [Race and Game Modes](#3.2).

## Race Phases and Flow

A race in SuperTuxKart progresses through several well-defined phases, from initialization to results display. Understanding these phases is essential for developers working with race-related code.

```mermaid
stateDiagram-v2
    [*] --> "SETUP_PHASE"
    "SETUP_PHASE" --> "READY_PHASE": Track & karts loaded
    "READY_PHASE" --> "SET_PHASE": "Ready!" displayed
    "SET_PHASE" --> "GO_PHASE": "Set!" displayed
    "GO_PHASE" --> "RACE_PHASE": "Go!" displayed, race starts
    "RACE_PHASE" --> "DELAY_FINISH_PHASE": Race finished conditions met
    "DELAY_FINISH_PHASE" --> "FINISH_PHASE": After delay period
    "FINISH_PHASE" --> "RESULT_DISPLAY_PHASE": Race terminated
    "RESULT_DISPLAY_PHASE" --> [*]: Player exits results
    
    "RACE_PHASE" --> "IN_GAME_MENU": Pause
    "IN_GAME_MENU" --> "RACE_PHASE": Resume
```

Sources:
- [src/modes/world.cpp:340-376]()
- [src/modes/world.cpp:700-724]()
- [src/modes/world.cpp:730-802]()

### Phase Transitions

The phases progress sequentially:

1. **Setup Phase**: World is created, track and karts are loaded
2. **Ready Phase**: "Ready!" displayed in countdown
3. **Set Phase**: "Set!" displayed in countdown
4. **Go Phase**: "Go!" displayed, race starts
   - Kart brakes are released to allow movement
   - Track objects are reset
5. **Race Phase**: Main racing gameplay
6. **Delay Finish Phase**: When race finish criteria are met
7. **Finish Phase**: Race fully terminated
8. **Result Display Phase**: Race results GUI displayed

Phases are managed by the `WorldStatus` class, which the `World` class inherits from. Phases are updated during the game loop.

Sources:
- [src/modes/world.cpp:1015-1018]()
- [src/modes/world_status.hpp:104-113]()

## Race Management Components

The race management system consists of several interacting components:

```mermaid
graph TD
    RaceManager["RaceManager"]
    World["World"]
    WorldStatus["WorldStatus"]
    RaceGUI["RaceGUI"]
    Track["Track"]
    Karts["Karts"]
    
    RaceManager -- "1. creates" --> World
    RaceManager -- "2. configures" --> World
    World -- "inherits from" --> WorldStatus
    World -- "3. creates" --> RaceGUI
    World -- "4. manages" --> Karts
    World -- "5. uses" --> Track
    RaceGUI -- "6. displays status of" --> World
```

Sources:
- [src/race/race_manager.cpp:540-546]()
- [src/modes/world.cpp:155-197]()

### Component Responsibilities

1. **RaceManager** - Central configuration component that:
   - Sets race parameters (number of karts, laps, etc.)
   - Selects tracks and manages grand prix progression
   - Creates the appropriate World object for the race mode
   - Maintains race/player stats across multiple races

2. **World** (and subclasses) - Race execution component that:
   - Manages the physical race environment
   - Handles kart interactions and race logic
   - Updates race state and progress
   - Determines race completion

3. **WorldStatus** - Race state component that:
   - Manages race clock and time
   - Controls phase transitions
   - Tracks started/finished karts

4. **RaceGUI** - Race visualization component that:
   - Displays race information (time, position, etc.)
   - Shows messages to players

Sources:
- [src/race/race_manager.hpp:57-85]()
- [src/modes/world.hpp:70-85]()

## World Class Hierarchy

Different race modes are implemented through a hierarchy of World subclasses:

```mermaid
classDiagram
    class World {
        +init()
        +reset()
        +update()
        +terminateRace()
        +isRaceOver()
    }
    class WorldWithRank {
        +getKartAtPosition()
        +setKartPosition()
        +updateKartRanks()
    }
    class LinearWorld {
        +newLap()
        +getDistanceDownTrackForKart()
        +updateTrackSectors()
    }
    class StandardRace {
        +isRaceOver()
    }
    class ThreeStrikesBattle {
        +kartHit()
    }
    class FollowTheLeaderRace {
        +countdownReachedZero()
    }
    
    World <|-- WorldWithRank
    WorldWithRank <|-- LinearWorld
    LinearWorld <|-- StandardRace
    WorldWithRank <|-- ThreeStrikesBattle
    LinearWorld <|-- FollowTheLeaderRace
```

Sources:
- [src/modes/world.hpp:86-88]()
- [src/modes/world_with_rank.hpp:38-40]()
- [src/modes/linear_world.hpp:35-37]()
- [src/modes/standard_race.hpp:28-29]()
- [src/modes/three_strikes_battle.hpp:36-37]()
- [src/modes/follow_the_leader.hpp:29-30]()

## Race Initialization

The race initialization process follows these steps:

1. `RaceManager::startNew()` is called to begin a new race
2. Race parameters are set (karts, track, mode, etc.)
3. `RaceManager::startNextRace()` creates the appropriate World object
4. `World::init()` initializes the race environment:
   - Loads the track
   - Creates physics for the track
   - Initializes karts at their starting positions
   - Creates the race GUI

Sources:
- [src/race/race_manager.cpp:386-540]()
- [src/race/race_manager.cpp:546-690]()
- [src/modes/world.cpp:155-197]()

### Kart Setup Process

```mermaid
sequenceDiagram
    participant RM as RaceManager
    participant W as World
    participant K as Kart
    
    RM->>RM: startNew()
    RM->>RM: computeRandomKartList()
    RM->>W: createWorld()
    W->>W: init()
    loop for each kart
        W->>W: createKart()
        W->>K: init()
        W->>W: loadAIController() if AI
        W->>W: kartAdded()
    end
    W->>W: resetAllKarts()
```

Sources:
- [src/modes/world.cpp:200-263]()
- [src/modes/world.cpp:459-561]()

## Race Execution

During a race, the `World::update()` method is called every frame to:

1. Update track sectors for karts
2. Update kart positions
3. Update race positions
4. Check for race completion

For linear race modes, this includes:
- Lap counting
- Distance tracking
- Detection of finish line crossing

Sources:
- [src/modes/world.cpp:1006-1014]()
- [src/modes/linear_world.cpp:170-224]()

### Race Position Updates

Kart positions are determined differently based on the race mode:

- **LinearWorld**: Based on distance traveled along track
- **Battle Modes**: Based on lives/scores/time survived

The `updateRacePosition()` method recalculates positions each frame.

Sources:
- [src/modes/linear_world.cpp:225-266]()
- [src/modes/three_strikes_battle.cpp:442-472]()

## Race Termination

### Race Completion Detection

Each race mode implements its own `isRaceOver()` method to determine when a race ends:

- **StandardRace**: When all player karts finish
- **ThreeStrikesBattle**: When only one kart remains
- **FollowTheLeaderRace**: When only one kart (plus leader) remains

Sources:
- [src/modes/standard_race.cpp:36-46]()
- [src/modes/three_strikes_battle.cpp:477-491]()
- [src/modes/follow_the_leader.cpp:207-226]()

### Race Termination Process

When a race is over:

1. Final positions and times are calculated
2. Highscores are updated
3. Achievement data is processed
4. Race GUI is replaced with results GUI

Sources:
- [src/modes/world.cpp:730-802]()

```mermaid
sequenceDiagram
    participant W as World
    participant RG as RaceGUI
    participant RR as RaceResultGUI
    
    W->>W: isRaceOver() returns true
    W->>W: enterRaceOverState()
    W->>W: terminateRace()
    W->>W: updateHighscores()
    W->>W: updateAchievementDataEndRace()
    W->>RG: clearAllMessages()
    W->>RR: getInstance()
    W->>RR: setHighscore() if applicable
    W->>RR: push()
```

Sources:
- [src/modes/world.cpp:730-802]()
- [src/states_screens/race_result_gui.cpp:90-210]()

## Race Results Presentation

The `RaceResultGUI` handles displaying race results to players. It shows:

1. Final race positions
2. Race times
3. Points earned
4. Unlocked features (if any)

The GUI provides different action buttons based on:
- Current race mode (Grand Prix vs single race)
- Network status
- Whether anything was unlocked

Sources:
- [src/states_screens/race_result_gui.cpp:229-362]()

### Result Screen Transitions

```mermaid
graph TD
    RaceEnd["Race End"] --> ResultScreen["Result Screen"]
    ResultScreen --> MainMenu["Main Menu"]
    ResultScreen --> RestartRace["Restart Race"]
    ResultScreen --> NextRace["Next Race in GP"]
    ResultScreen --> UnlockScreen["Feature Unlock Screen"]
    ResultScreen --> SetupNewRace["Race Setup Screen"]
    
    UnlockScreen --> MainMenu
    UnlockScreen --> NextRace
```

Sources:
- [src/states_screens/race_result_gui.cpp:363-650]()

## Kart Finishing Times

When karts finish a race, their finish times are calculated with precision:

- For karts that cross the finish line: Interpolation determines the exact crossing time
- For karts that haven't finished when race ends: Estimated finish times are calculated

In Linear World modes, finish time estimation is based on the kart's average speed and remaining distance.

Sources:
- [src/modes/linear_world.cpp:488-526]()
- [src/modes/world.cpp:732-755]()

## Key Interactions with Other Systems

The race management system interacts with several other systems:

1. **Physics System**: Race management uses physics for kart movement and collisions
2. **Track System**: Provides track layout, checklines, and sectors for race progress tracking
3. **GUI System**: Displays race information and results
4. **Achievement System**: Updates achievements based on race performance
5. **Network System**: Synchronizes race state in multiplayer

Sources:
- [src/modes/world.cpp:195-196]()
- [src/modes/linear_world.cpp:269-297]()
- [src/modes/world.cpp:443-447]()
- [src/modes/world.cpp:777-778]()

## Highscore Management

After race completion, the highscore system is updated if:

- The race is not over a network
- There is at least one real kart (not a ghost)
- The number of laps is at least 1
- High scores are not disabled via command line

The race result GUI will display the highscore rank if the player achieved one.

Sources:
- [src/modes/world.cpp:765-776]()
- [src/states_screens/race_result_gui.cpp:791-797]()

---

