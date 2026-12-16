<!-- source: DeepWiki mcp.deepwiki.com · repo openai/neural-mmo · page 4 Entity System · fetched 2026-11-13 -->

# Entity System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/entity/__init__.py](forge/blade/entity/__init__.py)
- [forge/blade/entity/entity.py](forge/blade/entity/entity.py)

</details>



The Entity System manages all autonomous agents in Neural MMO, providing the foundational framework for both player characters controlled by AI agents and non-player characters with scripted behaviors. This system defines the common interface and lifecycle management for all entities that can act within the simulation world.

For detailed implementation of the base entity framework, see [Base Entity Framework](#4.1). For player-specific functionality and AI integration, see [Player Characters](#4.2). For NPC behaviors and scripted agents, see [Non-Player Characters](#4.3).

## Entity Hierarchy and Types

The Entity System follows a class-based hierarchy where all agents inherit from a common `Entity` base class. This design ensures consistent behavior patterns while allowing specialization for different agent types.

### Entity Class Structure

```mermaid
classDiagram
    class Entity {
        +pos: tuple
        +alive: bool
        +skills: Skills
        +entityIndex: int
        +health: int
        +lastAttacker: Entity
        +act(world)
        +decide(stimuli)
        +death()
        +registerHit(attacker, dmg)
        +remove(ent)
        +isAlive() bool
        +isPC: bool
    }
    
    class Player {
        +isPC: bool
        +stats: PlayerStats
        +decide(stimuli)
        +act(world)
    }
    
    class NPC {
        +isPC: bool
        +ai_behavior()
        +drop_table()
    }
    
    Entity <|-- Player
    Entity <|-- NPC
    
    Entity --> Skills
    Entity --> DropTable
```

**Sources:** [forge/blade/entity/entity.py:6-38](), [forge/blade/entity/__init__.py:1-3]()

## Core Entity Functionality

All entities share fundamental capabilities managed through the base `Entity` class. These include position tracking, health management, combat interactions, and skill progression.

### Entity Lifecycle and State Management

```mermaid
stateDiagram-v2
    [*] --> Spawned: "Entity.__init__(pos)"
    Spawned --> Active: "Initialize stats and skills"
    Active --> Acting: "act(world) called each tick"
    Acting --> DecisionMaking: "decide(stimuli) for player entities"
    DecisionMaking --> Acting: "Action selected"
    Acting --> TakingDamage: "registerHit(attacker, dmg)"
    TakingDamage --> Active: "health > 0"
    TakingDamage --> Dead: "health <= 0"
    Active --> Dead: "Other death conditions"
    Dead --> Removed: "death() cleanup"
    Removed --> [*]: "remove(ent) from world"
```

The entity lifecycle is managed through several key methods defined in the base class:

- **Initialization**: Entities are created with a position and default state [forge/blade/entity/entity.py:7-14]()
- **Action Processing**: The `act(world)` method is called each simulation tick [forge/blade/entity/entity.py:15-16]()
- **Decision Making**: The `decide(stimuli)` method handles agent decision logic [forge/blade/entity/entity.py:18-19]()
- **Combat Response**: The `registerHit(attacker, dmg)` method processes damage and tracks attackers [forge/blade/entity/entity.py:24-26]()
- **Death Handling**: The `death()` and `remove(ent)` methods manage entity cleanup [forge/blade/entity/entity.py:21-22](), [forge/blade/entity/entity.py:28-31]()

**Sources:** [forge/blade/entity/entity.py:15-33]()

## Integration with Core Systems

The Entity System serves as the primary interface between autonomous agents and the Neural MMO world systems. Entities interact with multiple subsystems to create emergent behaviors.

### Entity System Integration Map

```mermaid
graph TD
    Entity["Entity"] --> Skills["skill.Skills"]
    Entity --> DropTable["droptable system"]
    Entity --> ActionSystem["action system"]
    
    Player["Player"] --> AIDecision["AI Decision Making"]
    Player --> PlayerStats["Player Statistics"]
    
    NPC["NPC"] --> ScriptedAI["Scripted AI Behaviors"]
    NPC --> MobDrops["Mob Drop Tables"]
    
    Environment["Environment/Realm"] --> EntitySpawning["Entity Spawning"]
    Environment --> EntityUpdates["Entity Updates"]
    Environment --> EntityRemoval["Entity Removal"]
    
    EntitySpawning --> Entity
    EntityUpdates --> Entity
    EntityRemoval --> Entity
    
    Entity --> WorldInteraction["World Tile Updates"]
    Entity --> CombatSystem["Combat Resolution"]
    Entity --> ItemSystem["Item Interactions"]
```

### Key Integration Points

**Skills Integration**: Each entity maintains a `Skills` object that tracks progression and capabilities [forge/blade/entity/entity.py:10](). This connects entities to the skill system for stat management and ability unlocking.

**Action System**: Entities interface with the action system through the `act(world)` method, which processes selected actions and applies their effects to the world state.

**Combat System**: The `registerHit(attacker, dmg)` method provides the interface for combat damage application, tracking the last attacker for attribution systems [forge/blade/entity/entity.py:24-26]().

**World State**: Entities maintain their position and can remove themselves from the world grid through the `remove(ent)` method [forge/blade/entity/entity.py:28-31]().

**Sources:** [forge/blade/entity/entity.py:3-4](), [forge/blade/entity/entity.py:10](), [forge/blade/entity/entity.py:24-31]()

## Entity Types and Specialization

The Entity System supports different agent types through inheritance and the `isPC` property, which distinguishes between player characters and non-player characters.

### Player vs NPC Distinction

| Entity Type | `isPC` Value | Purpose | Control Method |
|-------------|-------------|---------|----------------|
| Player Character | `True` | AI-controlled agents for research | Neural networks, external APIs |
| Non-Player Character | `False` | Scripted entities for environment | Built-in AI behaviors |

The base `Entity` class returns `False` for the `isPC` property [forge/blade/entity/entity.py:36-37](), which is overridden in specialized classes to identify entity types.

**Sources:** [forge/blade/entity/entity.py:35-37]()

---

