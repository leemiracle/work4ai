<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · extra page Avalon Game Engine · fetched 2026-11-19 -->

# Avalon Game Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/tasks/avalon.yaml](configs/tasks/avalon.yaml)
- [data/avalon/dev.json](data/avalon/dev.json)

</details>



## Purpose and Scope

This document provides detailed technical documentation for the Avalon Game Engine, a core component of the Avalon Task within the AgentBench framework. The Avalon Game Engine is responsible for simulating and managing the state of the Avalon game, a social deduction game where players must deduce who among them belongs to the good or evil side.

For information about how the Avalon Game Engine is used within the broader Avalon Task implementation, see [3.1.2 Avalon Task Implementation]().

## Architecture Overview

The Avalon Game Engine consists of two main classes:
1. `AvalonBasicConfig`: A configuration class that defines game parameters. [src/server/tasks/avalon/engine.py:6-98]()
2. `AvalonGameEnvironment`: The core game environment that handles game state and logic. [src/server/tasks/avalon/engine.py:100-445]()

### Code Entity Relationship
The following diagram bridges the logical game concepts to the Python classes and attributes found in `src/server/tasks/avalon/engine.py`.

```mermaid
classDiagram
    class AvalonBasicConfig {
        +QUEST_PRESET : dict
        +MAX_ROUNDS : int
        +PHASES : list
        +ROLES : list
        +num_players : int
        +num_good : int
        +num_evil : int
        +from_num_players(num_players)
        +from_presets(presets)
    }
    
    class AvalonGameEnvironment {
        +config : AvalonBasicConfig
        +round : int
        +quest : int
        +phase : int
        +turn : int
        +done : bool
        +good_victory : bool
        +quest_leader : int
        +roles : list
        +is_good : list
        +quest_results : list
        +quest_team : list
        +team_votes : list
        +quest_votes : list
        +reset()
        +assign_roles()
        +get_partial_sides(player_id)
        +choose_quest_team(team, leader)
        +gather_team_votes(votes)
        +gather_quest_votes(votes)
        +choose_assassination_target(player, target)
    }
    
    AvalonGameEnvironment o-- AvalonBasicConfig : uses
```
Sources: [src/server/tasks/avalon/engine.py:6-445]()

## Game Mechanics and Phases

The Avalon game follows a specific sequence of phases and operates according to established rules. These phases are defined in `AvalonBasicConfig.PHASES`. [src/server/tasks/avalon/engine.py:45-46]()

```mermaid
stateDiagram-v2
    [*] --> TeamSelection : "Phase 0"
    TeamSelection --> TeamVoting : "choose_quest_team()"
    TeamVoting --> TeamSelection : "Rejected (gather_team_votes)"
    TeamVoting --> QuestVoting : "Approved (gather_team_votes)"
    QuestVoting --> TeamSelection : "Next Quest (gather_quest_votes)"
    QuestVoting --> Assassination : "3 Quests Succeeded"
    Assassination --> [*] : "choose_assassination_target()"
    
    note right of TeamSelection
        Leader selects team members
        for the current quest.
    end note
    
    note right of TeamVoting
        All players vote to 
        approve/reject the team.
    end note
    
    note right of QuestVoting
        Team members vote on
        quest success/failure.
    end note
```
Sources: [src/server/tasks/avalon/engine.py:45-46](), [src/server/tasks/avalon/engine.py:262-445]()

## AvalonBasicConfig Class

The `AvalonBasicConfig` class defines the configuration and rule settings. It maps the number of players to specific game constraints.

### Class Constants
- `QUEST_PRESET`: Defines `num_players_for_quest` and `num_fails_for_quest` based on total player count. [src/server/tasks/avalon/engine.py:10-41]()
- `ROLES`: Maps integer IDs to strings: `0: "Merlin"`, `1: "Percival"`, `2: "Morgana"`, `3: "Mordred"`, `4: "Oberon"`, `5: "Servant"`, `6: "Minion"`, `7: "Assassin"`. [src/server/tasks/avalon/engine.py:47]()

### Initialization
The engine supports dynamic configuration or static presets:
- `from_num_players(num_players)`: Automatically calculates `num_good` and `num_evil` and assigns standard roles. [src/server/tasks/avalon/engine.py:53-84]()
- `from_presets(presets)`: Allows manual override of roles like `merlin`, `percival`, etc. [src/server/tasks/avalon/engine.py:86-98]()

Sources: [src/server/tasks/avalon/engine.py:6-98]()

## AvalonGameEnvironment Class

The `AvalonGameEnvironment` manages the runtime state. It tracks the current `quest` (1-5) and the `turn` (attempts to pick a team within a quest). [src/server/tasks/avalon/engine.py:172-185]()

### Role Assignment Logic
The `assign_roles()` method handles the distribution of identities. [src/server/tasks/avalon/engine.py:190-231]()
1. It identifies the indices of evil players. [src/server/tasks/avalon/engine.py:202]()
2. It assigns special evil roles (Assassin, Morgana, etc.) then fills with Minions. [src/server/tasks/avalon/engine.py:204-215]()
3. It assigns special good roles (Merlin, Percival) then fills with Servants. [src/server/tasks/avalon/engine.py:217-228]()

### Information Asymmetry
The engine enforces "fog of war" via `get_partial_sides(player_id)`. [src/server/tasks/avalon/engine.py:245-256]()
- **Merlin**: Sees all evil players (except Mordred).
- **Evil Players**: See each other (except Oberon).
- **Percival**: Sees Merlin and Morgana as candidates for Merlin.

### Data Flow: Turn Execution
The following diagram illustrates how agent actions flow through the environment methods.

```mermaid
sequenceDiagram
    participant A as Agent (Leader)
    participant E as AvalonGameEnvironment
    participant P as All Players
    
    A->>E: choose_quest_team(team_indices)
    Note over E: Validates team size
    E->>P: Request Team Votes
    P->>E: gather_team_votes(vote_list)
    
    alt Majority Approved
        E->>E: Transition to Phase 2 (Quest Voting)
    else Rejected / 5th Turn
        E->>E: Increment turn, New Leader
    end
```
Sources: [src/server/tasks/avalon/engine.py:274-350]()

## Win Conditions

The engine evaluates win conditions at the end of `gather_quest_votes` and `choose_assassination_target`.

1. **Quest-based Victory**:
   - If `quest_results.count(False) >= 3`, Evil wins immediately. [src/server/tasks/avalon/engine.py:375-377]()
   - If `quest_results.count(True) >= 3`, the game enters the `Assassination` phase (Phase 3). [src/server/tasks/avalon/engine.py:379-381]()

2. **Assassination Phase**:
   - The Assassin calls `choose_assassination_target(target_id)`. [src/server/tasks/avalon/engine.py:429-444]()
   - If `roles[target_id] == 0` (Merlin), `good_victory` is set to `False`. [src/server/tasks/avalon/engine.py:438-440]()
   - Otherwise, `good_victory` is `True`. [src/server/tasks/avalon/engine.py:442-443]()

Sources: [src/server/tasks/avalon/engine.py:375-444]()

## Task Data Integration

The engine is often initialized from external data files (e.g., `data/avalon/dev.json`). These files specify the `num_players`, initial `quest_leader`, and the exact `role_names` to be assigned to ensure reproducible evaluation scenarios. [data/avalon/dev.json:1-102]()

The `AvalonBench` task implementation (see [3.1.2]()) uses these JSON objects to call `AvalonGameEnvironment.from_presets()`. [configs/tasks/avalon.yaml:1-20]()

Sources: [data/avalon/dev.json:1-102](), [configs/tasks/avalon.yaml:1-20]()

---

