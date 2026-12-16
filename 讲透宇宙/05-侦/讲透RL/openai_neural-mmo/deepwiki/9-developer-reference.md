<!-- source: DeepWiki mcp.deepwiki.com · repo openai/neural-mmo · page 9 Developer Reference · fetched 2026-11-13 -->

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/__init__.py](forge/__init__.py)
- [forge/blade/__init__.py](forge/blade/__init__.py)
- [forge/blade/core/__init__.py](forge/blade/core/__init__.py)

</details>



This document provides technical reference information for developers working with or extending the Neural MMO codebase. It covers module organization, key extension points, API patterns, and development guidelines.

For information about running simulations and basic usage, see [Getting Started](#2). For details about specific system components, refer to the individual system documentation pages ([Core Architecture](#3), [Entity System](#4), [Action System](#5), etc.).

## Module Structure and Organization

Neural MMO follows a hierarchical module structure with clear separation of concerns. The codebase is organized into several major subsystems, each with distinct responsibilities.

### Core Module Hierarchy

```mermaid
graph TD
    forge["forge/"] --> blade["blade/"]
    blade --> core["core/"]
    blade --> entity["entity/"]
    blade --> action["action/"]
    blade --> item["item/"]
    blade --> trinity["trinity/"]
    
    core --> env["env.py<br/>Env"]
    core --> map["map.py<br/>Map"]
    core --> realm["realm.py<br/>VecEnvRealm, NativeRealm"]
    core --> tile["tile.py<br/>Tile"]
    core --> config["config.py<br/>Config"]
    
    entity --> entity_base["entity.py<br/>Entity"]
    entity --> player["player.py<br/>Player"]
    entity --> npc["npc.py<br/>NPC"]
    
    action --> action_tree["action_tree.py<br/>ActionTree"]
    action --> action_v2["action_v2.py<br/>ActionV2"]
    action --> move["move.py<br/>Move"]
    action --> attack["attack/<br/>Melee, Range, Mage"]
    
    item --> item_base["item.py<br/>Item"]
    item --> armor["armor.py<br/>Armor"]
    item --> food["food.py<br/>Food"]
    item --> weapon["weapon.py<br/>Weapons"]
    
    trinity --> pantheon["pantheon.py<br/>Pantheon"]
    trinity --> god["god.py<br/>God"]
    trinity --> sword["sword.py<br/>Sword"]
    trinity --> ann["ann.py<br/>ANN"]
```

**Main Module Structure:**
- `forge/` - Root package
- `forge/blade/` - Core simulation components
- `forge/blade/core/` - Environment, world, and orchestration
- `forge/blade/entity/` - Agent and character systems
- `forge/blade/action/` - Action definitions and processing
- `forge/blade/item/` - Item system and economy
- `forge/trinity/` - AI research framework

Sources: [forge/__init__.py:1](), [forge/blade/__init__.py:1](), [forge/blade/core/__init__.py:1-4]()

### Import Patterns and Dependencies

The codebase follows consistent import patterns with core modules exposing their main classes through `__init__.py` files.

**Core Module Exports:**

| Module | Exported Classes | Purpose |
|--------|------------------|---------|
| `forge.blade.core` | `Env`, `Map`, `VecEnvRealm`, `NativeRealm`, `Tile` | Simulation engine components |
| `forge.blade.entity` | `Entity`, `Player`, `NPC` | Agent and character types |
| `forge.blade.action` | `ActionTree`, `ActionV2`, action implementations | Action system |
| `forge.blade.item` | Item types and management | Equipment and economy |
| `forge.trinity` | `Pantheon`, `God`, `Sword`, `ANN` | AI research framework |

Sources: [forge/blade/core/__init__.py:1-4]()

## Key Extension Points

Neural MMO provides several well-defined extension points for customizing and extending functionality.

### Configuration Extension

```mermaid
graph LR
    BaseConfig["Config<br/>(base class)"] --> CustomConfig["Custom Config<br/>(inheritance)"]
    CustomConfig --> parameters["Parameter Overrides<br/>• Map size<br/>• Entity counts<br/>• Game mechanics"]
    CustomConfig --> experiments["Experiment Types<br/>• Law vs Chaos<br/>• Custom scenarios"]
    
    parameters --> env_creation["Environment Creation"]
    experiments --> env_creation
```

**Configuration Extension Points:**
- Inherit from base `Config` class
- Override parameter methods for custom game mechanics
- Define new experiment types with different rule sets
- Customize map generation and entity spawning parameters

Sources: Configuration system analysis from high-level architecture

### Entity Type Extension

```mermaid
graph TD
    Entity["Entity<br/>(base class)"] --> custom_entity["Custom Entity Types"]
    Player["Player<br/>(player agents)"] --> custom_player["Custom Player Variants"]
    NPC["NPC<br/>(scripted agents)"] --> custom_npc["Custom NPC Behaviors"]
    
    custom_entity --> lifecycle["Lifecycle Methods<br/>• spawn()<br/>• update()<br/>• die()"]
    custom_player --> ai_integration["AI Integration<br/>• decision_making()<br/>• action_selection()"]
    custom_npc --> behavior_scripts["Behavior Scripts<br/>• movement_patterns()<br/>• interaction_logic()"]
```

**Entity Extension Points:**
- Inherit from `Entity` base class for new agent types
- Override `Player` class for custom player behaviors
- Extend `NPC` class for new scripted agent types
- Implement custom AI decision-making logic

Sources: Entity system analysis from high-level architecture

### Action System Extension

```mermaid
graph LR
    ActionTree["ActionTree<br/>(action registry)"] --> new_actions["New Action Types"]
    ActionV2["ActionV2<br/>(action interface)"] --> action_impl["Action Implementation<br/>• execute()<br/>• validate()<br/>• effects()"]
    
    new_actions --> registration["Action Registration<br/>• Add to tree<br/>• Define arguments<br/>• Set prerequisites"]
    action_impl --> world_effects["World Effects<br/>• Entity updates<br/>• Environment changes<br/>• Resource consumption"]
```

**Action Extension Points:**
- Add new action types to `ActionTree`
- Implement `ActionV2` interface for custom actions
- Define action arguments and validation logic
- Implement world state modification effects

Sources: Action system analysis from high-level architecture

## API Patterns and Interfaces

Neural MMO implements consistent API patterns across its major systems.

### Dual API Architecture

```mermaid
graph TB
    client["Client Code"] --> api_choice{"API Choice"}
    
    api_choice -->|Research/Custom| native["Native API<br/>forge.blade"]
    api_choice -->|Standard RL| vecenv["VecEnv API<br/>gym interface"]
    
    native --> trinity_integration["Trinity Integration<br/>• Pantheon<br/>• God<br/>• Sword"]
    vecenv --> gym_integration["Gym Integration<br/>• step()<br/>• reset()<br/>• render()"]
    
    trinity_integration --> realm_native["NativeRealm"]
    gym_integration --> realm_vecenv["VecEnvRealm"]
    
    realm_native --> core_simulation["Core Simulation<br/>• Env<br/>• Map<br/>• Entities"]
    realm_vecenv --> core_simulation
```

**API Design Principles:**
- **Native API**: Direct access to all simulation components for research
- **VecEnv API**: Gym-compatible interface for standard RL workflows
- **Realm Pattern**: Orchestration layer that adapts APIs to core simulation
- **Consistent Interfaces**: Common patterns across action, entity, and environment APIs

Sources: API architecture analysis from system diagrams

### Factory Pattern Usage

```mermaid
graph LR
    smith["smith Factory"] --> env_creation["Environment Creation"]
    env_creation --> native_env["Native Environment<br/>• Trinity integration<br/>• Direct control"]
    env_creation --> vecenv_env["VecEnv Environment<br/>• Gym interface<br/>• Standard RL"]
    
    config_input["Configuration"] --> smith
    api_type["API Type"] --> smith
    
    native_env --> simulation["Core Simulation"]
    vecenv_env --> simulation
```

**Factory Pattern Benefits:**
- Consistent environment creation across API types
- Configuration-driven instantiation
- Separation of creation logic from simulation logic
- Support for different execution modes

Sources: Factory pattern analysis from system architecture

## Development Workflow Considerations

### Testing and Debugging

**Key Testing Entry Points:**
- `Forge.py` - Main simulation orchestrator for integration testing
- Individual module tests for unit testing
- Configuration validation for parameter testing
- API compatibility testing across Native and VecEnv interfaces

**Debugging Strategies:**
- Use `experiments.py` for controlled test scenarios
- Leverage built-in statistics and logging systems
- Utilize visualization tools in `figures.py` for analysis
- Monitor entity lifecycle through realm orchestration

### Performance Considerations

**Optimization Points:**
- Tile-based spatial indexing for efficient entity queries
- Batch processing in action execution
- Memory management in entity lifecycle
- Vectorized operations in neural network integration

**Scaling Factors:**
- Map size affects memory usage and spatial queries
- Entity count impacts simulation step performance
- Action complexity influences processing time
- Neural network size affects AI decision speed

Sources: Performance considerations derived from system architecture analysis

### Extension Development Guidelines

**Best Practices:**
1. **Inherit from Base Classes**: Use provided base classes (`Entity`, `ActionV2`, `Config`) for consistency
2. **Follow Module Structure**: Place extensions in appropriate module hierarchy
3. **Implement Required Interfaces**: Ensure compatibility with existing APIs
4. **Test Across API Types**: Verify functionality works with both Native and VecEnv APIs
5. **Document Configuration Changes**: Update configuration schemas for new parameters

**Common Extension Patterns:**
- Configuration inheritance for experiment variants
- Entity subclassing for new agent types
- Action registration for new behaviors
- Hook system usage for item and skill extensions

Sources: Development patterns derived from module structure and extension point analysis