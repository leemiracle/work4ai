<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 3 Gameplay Systems · fetched 2026-11-12 -->

# Gameplay Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/badguy/badguy.cpp
- src/badguy/badguy.hpp
- src/badguy/bouncing_snowball.cpp
- src/badguy/bouncing_snowball.hpp
- src/badguy/dispenser.cpp
- src/badguy/dispenser.hpp
- src/badguy/goldbomb.hpp
- src/badguy/kamikazesnowball.cpp
- src/badguy/kamikazesnowball.hpp
- src/badguy/mole.cpp
- src/badguy/mole.hpp
- src/badguy/mrbomb.cpp
- src/badguy/mrbomb.hpp
- src/badguy/mriceblock.cpp
- src/badguy/mriceblock.hpp
- src/badguy/mrtree.cpp
- src/badguy/mrtree.hpp
- src/badguy/smartball.cpp
- src/badguy/smartball.hpp
- src/badguy/smartblock.hpp
- src/badguy/snail.cpp
- src/badguy/snail.hpp
- src/badguy/stumpy.cpp
- src/badguy/stumpy.hpp
- src/badguy/toad.cpp
- src/badguy/toad.hpp
- src/badguy/walking_badguy.cpp
- src/badguy/walking_badguy.hpp
- src/math/aatriangle.hpp
- src/object/player.cpp
- src/object/player.hpp
- src/supertux/direction.cpp
- src/supertux/direction.hpp
- src/supertux/game_session.cpp
- src/supertux/game_session.hpp
- src/supertux/levelintro.cpp
- src/supertux/levelintro.hpp
- src/supertux/levelset_screen.cpp
- src/supertux/levelset_screen.hpp
- src/supertux/savegame.cpp
- src/supertux/savegame.hpp
- src/supertux/title_screen.cpp
- src/supertux/title_screen.hpp
- src/worldmap/tux.cpp
- src/worldmap/tux.hpp
- src/worldmap/worldmap.cpp
- src/worldmap/worldmap.hpp
- src/worldmap/worldmap_state.cpp
- src/worldmap/worldmap_state.hpp

</details>



This document provides an overview of the core gameplay mechanics and systems in SuperTux. It covers how the player, enemies, objects, and the game world interact to create the gameplay experience. For information about the rendering system that displays these gameplay elements, see [Rendering System](#4).

## Core Gameplay Components

At the heart of SuperTux are several key components that work together to create the gameplay experience. The following diagram illustrates the relationship between these components:

```mermaid
graph TD
    subgraph "Game Session"
        GameSession["GameSession\n(Level Controller)"]
        Level["Level\n(Container)"]
        Statistics["Statistics\n(Score, Coins, etc.)"]
    end

    subgraph "Game World"
        Sector["Sector\n(Game Objects Container)"]
        Player["Player\n(Tux)"]
        BadGuy["BadGuys\n(Enemies)"]
        Blocks["Blocks\n(Interactive Objects)"]
        Portable["Portable Items"]
        TileMap["TileMap\n(Level Geometry)"]
    end

    subgraph "Worldmap"
        WorldMap["WorldMap\n(Level Selection)"]
        Tux["Tux\n(WorldMap Avatar)"]
        LevelTile["LevelTile\n(Level Entry Points)"]
    end

    GameSession --> Level
    Level --> Sector
    GameSession --> Statistics
    
    Sector --> Player
    Sector --> BadGuy
    Sector --> Blocks
    Sector --> TileMap
    Sector --> Portable
    
    Player --> Portable
    
    WorldMap --> Tux
    WorldMap --> LevelTile
    
    GameSession <--> WorldMap
```

Sources:
- [src/supertux/game_session.cpp:60-170]()
- [src/supertux/sector.cpp:63-170]()
- [src/worldmap/worldmap.cpp:49-170]()
- [src/object/player.cpp:159-271]()

## Player System

The player controls Tux, the main character of the game. Tux has various abilities and states that allow interaction with the game world. For details, see [Player System](#3.1).

### Player States and Movement

The `Player` class handles movement, collision with other objects, and various states like walking, jumping, ducking, swimming, and more. Tux's movement is governed by physics properties like velocity, acceleration, and gravity, defined by constants such as `WALK_ACCELERATION_X`, `MAX_RUN_XM`, and `JUMP_EARLY_APEX_FACTOR` [src/object/player.cpp:73-116]().

```mermaid
stateDiagram-v2
    [*] --> Standing
    
    Standing --> Walking: Press direction key
    Standing --> Jumping: Press jump
    Standing --> Ducking: Press down
    Standing --> Swimming: Enter water
    
    Walking --> Standing: Release direction key
    Walking --> Running: Hold run key
    Walking --> Jumping: Press jump
    Walking --> Sliding: Press down while moving
    
    Running --> Walking: Release run key
    Running --> Jumping: Press jump
    
    Jumping --> Falling: Apex of jump
    Jumping --> Backflipping: Press jump while moving backwards
    
    Falling --> Standing: Hit ground
    
    Ducking --> Standing: Release down
    
    Backflipping --> Falling: Animation complete
    
    Swimming --> Standing: Exit water
    Swimming --> WaterJumping: Press jump in water
    
    WaterJumping --> Swimming: Re-enter water
    WaterJumping --> Falling: Exit water
    
    Sliding --> Standing: Release down or stop moving
```

Sources:
- [src/object/player.cpp:380-956]()
- [src/object/player.hpp:56-116]()
- [src/object/player.cpp:1026-1135]()

### Bonus System

Tux can collect various power-ups or bonuses that grant special abilities:

| Bonus Type | Ability | Action |
|---|---|---|
| `BONUS_NONE` | Basic small Tux | Basic jump |
| `BONUS_GROWUP` | Big Tux | Higher jump |
| `BONUS_FIRE` | Fire Tux | Shoot fireballs |
| `BONUS_ICE` | Ice Tux | Shoot ice blocks |
| `BONUS_AIR` | Air Tux | Float/glide |
| `BONUS_EARTH` | Earth Tux | Stone form |

Tux's bonus state affects collision box size, available actions, and interaction with enemies. The `Player::set_bonus()` and `Player::add_bonus()` methods manage these states [src/object/player.hpp:177-181]().

Sources:
- [src/object/player.cpp:160-208]()
- [src/supertux/player_status.hpp]()

### Player Interaction with the Environment

```mermaid
flowchart LR
    Player["Player"] -- "hit()" --> BonusBlock["BonusBlock"]
    Player -- "collision()" --> BadGuy["BadGuy"]
    Player -- "collision_solid()" --> TileMap["TileMap"]
    Player -- "grab_object()" --> Portable["Portable"]
    
    BonusBlock -- "try_open()" --> Player
    BonusBlock -- "spawn item" --> PowerUp["PowerUp"]
    PowerUp -- "collision()" --> Player
    
    BadGuy -- "kill_fall()" --> BadGuy
    BadGuy -- "kill()" --> Player
```

Sources:
- [src/object/player.cpp:280-332]()
- [src/object/bonus_block.cpp:294-584]()
- [src/badguy/badguy.cpp:452-520]()

## Enemy System

SuperTux features various enemies (BadGuys) with different behaviors and abilities. For details, see [Enemies & BadGuys](#3.2).

### BadGuy Base Class

The `BadGuy` class is the base for all enemies in the game. It handles:
- Common behavior like movement
- Collision with players and other objects
- States (active, inactive, frozen, squished, etc.)
- Reactions to player attacks

```mermaid
classDiagram
    MovingSprite <|-- BadGuy
    BadGuy <|-- WalkingBadGuy
    BadGuy <|-- Dispenser
    WalkingBadGuy <|-- MrIceBlock
    WalkingBadGuy <|-- Snowball
    WalkingBadGuy <|-- MrBomb
    
    class BadGuy {
        -State m_state
        -Direction m_dir
        -bool m_frozen
        -bool m_ignited
        -bool m_on_ground_flag
        +collision(Player&) HitResponse
        +kill_fall() void
        +kill_squished() bool
        +freeze() void
        +unfreeze() void
        +ignite() void
    }
    
    class WalkingBadGuy {
        -float walk_speed
        -bool m_max_drop_height_timer
        +active_update() void
        +collision_solid() void
    }
    
    class Dispenser {
        -std::vector<std::unique_ptr<GameObject>> m_objects
        -float m_cycle
        -bool m_random
        +launch_object() void
        +notify_dead() void
    }
```

Sources:
- [src/badguy/badguy.cpp:50-181]()
- [src/badguy/badguy.cpp:189-387]()
- [src/badguy/dispenser.cpp:34-167]()

### Enemy States

`BadGuy` objects can exist in various states which determine their behavior, such as `STATE_INIT`, `STATE_ACTIVE`, `STATE_SQUISHED`, `STATE_FALLING`, `STATE_BURNING`, and `FROZEN` [src/badguy/badguy.cpp:89-90]().

```mermaid
stateDiagram-v2
    [*] --> STATE_INIT
    
    STATE_INIT --> STATE_INACTIVE
    STATE_INACTIVE --> STATE_ACTIVE: Player proximity
    STATE_ACTIVE --> STATE_INACTIVE: Player far away
    
    STATE_ACTIVE --> STATE_SQUISHED: Player jump on top
    STATE_ACTIVE --> STATE_FALLING: Falls off ledge
    STATE_ACTIVE --> STATE_BURNING: Hit by fireball
    STATE_ACTIVE --> STATE_GEAR: Special death
    
    STATE_SQUISHED --> [*]: Timer expires
    STATE_FALLING --> [*]: Off-screen
    STATE_BURNING --> [*]: Animation done
    STATE_GEAR --> [*]: Timer expires
    
    STATE_ACTIVE --> FROZEN: Hit by iceball
    FROZEN --> STATE_MELTING: Hit by fireball
    STATE_MELTING --> [*]: Animation done
```

Sources:
- [src/badguy/badguy.cpp:745-784]()
- [src/badguy/badguy.cpp:280-363]()

### Enemy Spawning System

Enemies can be spawned by `Dispenser` objects, which act as generators for `BadGuy` instances [src/badguy/dispenser.cpp:17-18]().

- **Dispenser Types**: 
  - Canon: Shoots enemies horizontally
  - Dropper: Drops enemies from above
  - Point: Invisible spawn point
  - Granito: Aesthetic variant

Dispensers can limit the number of simultaneously active `BadGuy` objects they produce and spawn enemies at regular intervals using `m_dispense_timer` [src/badguy/dispenser.cpp:39-40]().

Sources:
- [src/badguy/dispenser.cpp:175-294]()
- [src/badguy/dispenser.hpp:80-118]()

## Object Interaction System

Objects in SuperTux interact through a collision system that handles detection and response. For details, see [Collision System](#3.3) and [Interactive Objects](#3.4).

### Collision System

The collision system is responsible for detecting overlaps between `MovingObject` instances and `Tile` objects, and resolving these interactions.

```mermaid
flowchart TD
    subgraph "Collision Detection"
        CS["CollisionSystem"]
        CO["CollisionObject"]
        CH["CollisionHit"]
    end
    
    subgraph "Collision Response"
        HR["HitResponse\n(ABORT_MOVE, FORCE_MOVE, CONTINUE_MOVE)"]
        MO["MovingObject"]
        P["Player"]
        BG["BadGuy"]
        B["Block"]
    end
    
    CS -- "manages" --> CO
    CO -- "belongs to" --> MO
    CS -- "generates" --> CH
    MO -- "receives" --> CH
    MO -- "returns" --> HR
    
    MO <|-- P
    MO <|-- BG
    MO <|-- B
```

Sources:
- [src/collision/collision_system.cpp]()
- [src/supertux/sector.cpp:522-564]()

### Block System

Blocks are interactive objects that react to player actions.

- **BonusBlock**: Contains items or power-ups that appear when hit
- **Brick**: Can be broken by big Tux or certain enemies
- **InfoBlock**: Displays information when hit

```mermaid
classDiagram
    MovingSprite <|-- Block
    Block <|-- BonusBlock
    Block <|-- Brick
    Block <|-- InfoBlock
    
    class Block {
        -bool m_bouncing
        -bool m_breaking
        -float m_bounce_offset
        +hit(Player&) HitResponse
        +start_bounce() void
        +break_me() void
    }
    
    class BonusBlock {
        -Content m_contents
        -int m_hit_counter
        -std::string m_script
        +try_open(Player*) void
        +raise_growup_bonus() void
    }
    
    class Brick {
        -bool m_breakable
        +try_break(Player*) void
    }
    
    class InfoBlock {
        -std::string m_message
        +show_message() void
    }
```

Sources:
- [src/object/block.cpp:39-210]()
- [src/object/bonus_block.cpp:64-293]()
- [src/object/brick.cpp]()
- [src/object/infoblock.cpp]()

## Level Structure

Levels in SuperTux are organized into sectors, which contain all game objects. For details, see [World & Level Structure](#3.5).

### Sector

A `Sector` is a container for all game objects in a level. It handles:
- Object updates and interactions
- Collision detection
- Camera control
- Music and sound

```mermaid
flowchart TB
    Level["Level"] --> Sector["Sector"]
    
    Sector --> CollisionSystem["CollisionSystem"]
    Sector --> Camera["Camera"]
    Sector --> GameObjects["GameObjects"]
    
    GameObjects --> Player["Player"]
    GameObjects --> BadGuys["BadGuys"]
    GameObjects --> TileMaps["TileMaps"]
    GameObjects --> Objects["Interactive Objects"]
    
    CollisionSystem -- "checks" --> Player
    CollisionSystem -- "checks" --> BadGuys
    CollisionSystem -- "checks" --> TileMaps
    CollisionSystem -- "checks" --> Objects
```

Sources:
- [src/supertux/sector.cpp:63-170]()
- [src/supertux/sector.cpp:197-237]()
- [src/supertux/sector.hpp:77-207]()

### GameSession

The `GameSession` manages the active level and handles:
- Level loading and initialization
- Player respawning via `respawn()` or `respawn_with_fade()` [src/supertux/game_session.hpp:95-100]()
- Transitions between sectors
- End-of-level sequences
- Pause functionality

```mermaid
stateDiagram-v2
    [*] --> Initialize
    
    Initialize --> Active: Level loaded
    Active --> Paused: Press ESC
    Paused --> Active: Press ESC again
    
    Active --> SectorTransition: Enter door/pipe
    SectorTransition --> Active: New sector loaded
    
    Active --> EndSequence: Reach goal
    EndSequence --> [*]: Sequence complete
    
    Active --> PlayerDead: Player dies
    PlayerDead --> Active: Player respawns
    PlayerDead --> [*]: Game over
```

Sources:
- [src/supertux/game_session.cpp:60-180]()
- [src/supertux/game_session.cpp:474-520]()
- [src/supertux/game_session.cpp:558-600]()

## World Navigation

### Worldmap System

The worldmap provides navigation between levels. For details, see [World & Level Structure](#3.5). The `WorldMap` class manages sectors, level tiles, and the player's avatar (`worldmap::Tux`) [src/worldmap/worldmap.hpp:34-36]().

```mermaid
flowchart TD
    WorldMap["WorldMap"] --> WorldMapSectors["WorldMapSectors"]
    WorldMap --> Tux["Tux\n(Player Avatar)"]
    WorldMap --> LevelTiles["LevelTiles\n(Level Entry Points)"]
    WorldMap --> SpecialTiles["SpecialTiles\n(Teleporters, etc.)"]
    WorldMap --> SpriteChanges["SpriteChanges\n(Visual Tile Effects)"]
    
    Tux -- "moves on" --> Path["Path Tiles"]
    Tux -- "enters" --> LevelTiles
    LevelTiles -- "launches" --> GameSession["GameSession"]
    
    GameSession -- "returns to" --> WorldMap
```

Sources:
- [src/worldmap/worldmap.cpp:49-170]()
- [src/worldmap/tux.cpp:42-171]()
- [src/worldmap/worldmap.hpp:33-133]()

## Game Progress and Statistics

SuperTux tracks player progress through various statistics.

- **Coins collected**: Used for extra lives and unlocking special areas
- **Secrets found**: Hidden areas and bonus rooms
- **Enemies defeated**: Track of how many enemies player has defeated
- **Time taken**: How long the player took to complete a level

These statistics are managed by the `Statistics` class and persisted in the `Savegame` [src/supertux/game_session.hpp:199-200]().

```mermaid
flowchart LR
    Player["Player"] -- "collects" --> Coins["Coins"]
    Player -- "finds" --> Secrets["Secrets"]
    Player -- "defeats" --> Badguys["Badguys"]
    
    Coins --> PlayerStatus["PlayerStatus"]
    Secrets --> Statistics["Statistics"]
    Badguys --> Statistics
    
    Statistics -- "tracked in" --> Level["Level"]
    PlayerStatus -- "persisted in" --> Savegame["Savegame"]
    
    Statistics -- "displayed on" --> LevelIntro["LevelIntro"]
    Statistics -- "evaluated for" --> EndSequence["EndSequence"]
```

Sources:
- [src/supertux/statistics.cpp:44-100]()
- [src/supertux/level.cpp:39-112]()
- [src/supertux/levelintro.cpp]()

## Title Screen and Menus

The title screen serves as the entry point to the game and provides access to various game modes.

```mermaid
flowchart TD
    TitleScreen["TitleScreen"] --> MainMenu["Main Menu"]
    TitleScreen --> TitleLevel["Title Level\n(Playable Demo)"]
    
    MainMenu -- "starts" --> WorldMap["World Selection"]
    MainMenu -- "loads" --> SavedGame["Saved Game"]
    MainMenu -- "opens" --> Options["Options Menu"]
    MainMenu -- "opens" --> Addons["Add-ons Menu"]
    
    WorldMap -- "starts" --> GameSession["GameSession"]
    SavedGame -- "loads" --> WorldMap
    
    GameSession -- "returns to" --> WorldMap
    WorldMap -- "returns to" --> MainMenu
```

The `TitleScreen` class manages the display of the title level and transitions to the main menu [src/supertux/title_screen.cpp:49-99](). It can load a custom title level based on the last played world [src/supertux/title_screen.cpp:106-157]().

Sources:
- [src/supertux/title_screen.cpp:48-146]()
- [src/supertux/game_session.cpp:283-326]()

## Conclusion

The gameplay systems in SuperTux work together to create a cohesive platform game experience. The player controls Tux through levels filled with enemies and obstacles, collecting power-ups and coins along the way. The worldmap provides navigation between levels, and the game tracks player progress through statistics.

Each system is designed to be modular and extensible, allowing for the addition of new features and content without major changes to the underlying architecture.

---

