<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/self-organising-systems · page 4 Extensions · fetched 2026-11-24 -->

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/display_utils.py](self_organising_systems/biomakerca/display_utils.py)
- [self_organising_systems/biomakerca/extensions/eruption.py](self_organising_systems/biomakerca/extensions/eruption.py)
- [setup.py](setup.py)

</details>



This page provides an overview of the extension system for the Biomaker CA framework. Extensions add new materials, behaviors, and environmental dynamics to the base simulation system by defining custom material types, cell operations, and environment configurations.

For detailed implementation of the Eruption extension (LAVA and FIRE materials), see [Eruption Extension](#4.1). For information about the base environment system that extensions modify, see [Environment System](#2.1). For the simulation engine that executes extension behaviors, see [Simulation Engine and Step Execution](#2.3).

## Purpose and Scope

Extensions provide a modular way to augment the Biomaker CA system with:
- **New material types** beyond the default set (AIR, EARTH, WATER, AGENT types)
- **Custom cell behaviors** that define how new materials interact with the environment and agents
- **Specialized physics** such as gravity, aging, structural propagation for extension materials
- **Testing utilities** for evaluating agent resilience under extension-specific conditions

The extension architecture enables researchers to introduce environmental challenges (e.g., volcanic eruptions, fires) without modifying core framework code.

## Extension Architecture Overview

### Material Type Extension Pattern

Extensions follow a consistent pattern for adding new materials to the simulation:

```mermaid
graph TD
    BASE["DefaultTypeDef<br/>(base materials)"]
    EXT_MAT["Extension Materials<br/>ERUPTION_MATERIALS"]
    EXT_DEF["Extension TypeDef<br/>EruptionTypeDef"]
    EXT_OPS["Extension Cell Ops<br/>lava_cell_op, fire_cell_op"]
    EXT_FS["Extension excl_fs<br/>make_eruption_excl_fs"]
    STEP["step_env<br/>(simulation engine)"]
    
    BASE -->|"inherits from"| EXT_DEF
    EXT_MAT -->|"defines"| EXT_DEF
    EXT_DEF -->|"configures properties"| EXT_OPS
    EXT_OPS -->|"bundled in"| EXT_FS
    EXT_FS -->|"passed to"| STEP
    
    EXT_DEF -.->|"gravity_mats"| EXT_OPS
    EXT_DEF -.->|"aging_mats"| EXT_OPS
    EXT_DEF -.->|"structural_mats"| EXT_OPS
```

**Material Extension Flow Diagram**

Extensions inherit from base type definitions and augment material lists, color mappings, and material property arrays (gravity, aging, structural integrity propagation).

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:36-75]()

### Extension Integration Points

```mermaid
graph LR
    subgraph "Core System"
        ENV["environments.py<br/>DEFAULT_MATERIALS"]
        ETD["EnvTypeDef<br/>type definitions"]
        LOGIC["env_logic.py<br/>ExclusiveOp system"]
        STEP_M["step_maker.py<br/>step_env function"]
    end
    
    subgraph "Extension Module"
        EXT_MAT["ERUPTION_MATERIALS<br/>DEFAULT + LAVA + FIRE"]
        EXT_ETD["EruptionTypeDef<br/>extends DefaultTypeDef"]
        EXT_OPS["lava_cell_op<br/>fire_cell_op"]
        EXT_FS["make_eruption_excl_fs<br/>returns excl_fs tuple"]
    end
    
    ENV -->|"base list"| EXT_MAT
    ETD -->|"base class"| EXT_ETD
    EXT_ETD -->|"used by"| EXT_OPS
    LOGIC -->|"ExclusiveOp format"| EXT_OPS
    EXT_FS -->|"excl_fs param"| STEP_M
```

**Extension Integration Architecture**

Extensions plug into the simulation engine by providing a custom `excl_fs` tuple to `step_env`, which defines exclusive operations for each material type.

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:237-243](), [self_organising_systems/biomakerca/extensions/eruption.py:246-252]()

## Extension Components

### Material Definitions

Extensions define new material types by augmenting the base material list:

| Extension | Base Materials | Added Materials | Purpose |
|-----------|----------------|-----------------|---------|
| Eruption | DEFAULT_MATERIALS | LAVA, FIRE | Introduce destructive environmental dynamics |

The material list is extended at the module level:

```
ERUPTION_MATERIALS = evm.DEFAULT_MATERIALS + ["LAVA", "FIRE"]
```

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:36]()

### Type Definition Classes

Extensions create subclasses of `DefaultTypeDef` to configure material properties:

```mermaid
classDiagram
    class DefaultTypeDef {
        +materials: list
        +agent_types: array
        +gravity_mats: array
        +aging_mats: array
        +structural_mats: array
        +propagate_structure_mats: array
    }
    
    class EruptionTypeDef {
        +ERUPTION_MATERIALS
        +ERUPTION_TYPE_COLOR_DICT
        +ERUPTION_STRUCTURE_DECAY_MATS_DICT
        +__init__()
    }
    
    DefaultTypeDef <|-- EruptionTypeDef
    
    note for EruptionTypeDef "Adds LAVA to gravity_mats, aging_mats, propagate_structure_mats<br/>Adds FIRE to gravity_mats, aging_mats"
```

**Type Definition Inheritance Structure**

The `EruptionTypeDef` class demonstrates the extension pattern: inherit from `DefaultTypeDef`, pass extended material lists to the parent constructor, then augment material property arrays.

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:46-75]()

### Color and Property Mappings

Extensions define visual appearance and structural properties:

```
ERUPTION_TYPE_COLOR_DICT = dict(
    evm.DEFAULT_TYPE_COLOR_DICT,
    **{"LAVA": jp.array([0.298, 0., 0.075]),  # RGB: 76,0,19
       "FIRE": jp.array([0.812, 0.063, 0.125])})  # RGB: 207,16,32
```

```
ERUPTION_STRUCTURE_DECAY_MATS_DICT = dict(
    evm.DEFAULT_STRUCTURE_DECAY_MATS_DICT,
    **{"LAVA": 1, "FIRE": -1})
```

The structure decay dictionary controls how materials propagate or degrade structural integrity:
- **1**: Material propagates structural integrity to neighbors
- **-1**: Material does not participate in structural calculations

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:37-43]()

### Cell Operation Functions

Extensions implement cell behavior through exclusive operation functions that return `ExclusiveOp` objects:

```mermaid
graph TD
    PERC["Perception<br/>(neigh_type, neigh_state, neigh_id)"]
    CELL_OP["Cell Operation Function<br/>lava_cell_op / fire_cell_op"]
    LOGIC["Decision Logic<br/>aging, movement, spreading"]
    UPD_T["Target UpdateOp<br/>(mask, type, state, id)"]
    UPD_A["Actor UpdateOp<br/>(mask, type, state, id)"]
    EXCL["ExclusiveOp<br/>(target, actor)"]
    
    PERC -->|"input"| CELL_OP
    CELL_OP --> LOGIC
    LOGIC --> UPD_T
    LOGIC --> UPD_A
    UPD_T --> EXCL
    UPD_A --> EXCL
    EXCL -->|"returned to step_env"| STEP_ENV["step_env"]
```

**Cell Operation Function Structure**

Each cell operation function receives perception data, makes decisions based on the material's behavior rules, and returns an `ExclusiveOp` containing updates for the target cell and the actor cell.

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:87-183](), [self_organising_systems/biomakerca/extensions/eruption.py:186-234]()

### Exclusive Function Sets

Extensions bundle cell operations into tuples for the simulation engine:

```mermaid
graph LR
    ETD["etd: EnvTypeDef<br/>(contains type mappings)"]
    MAKER["make_eruption_excl_fs(etd)"]
    TUPLE["excl_fs tuple"]
    
    subgraph "Tuple Contents"
        AIR_T["(etd.types.AIR, air_cell_op)"]
        EARTH_T["(etd.types.EARTH, earth_cell_op)"]
        LAVA_T["(etd.types.LAVA, lava_cell_op)"]
        FIRE_T["(etd.types.FIRE, fire_cell_op)"]
    end
    
    ETD -->|"passed to"| MAKER
    MAKER --> TUPLE
    TUPLE --> AIR_T
    TUPLE --> EARTH_T
    TUPLE --> LAVA_T
    TUPLE --> FIRE_T
    
    TUPLE -->|"excl_fs param"| STEP["step_env(excl_fs=...)"]
```

**Exclusive Function Set Construction**

The `make_eruption_excl_fs` function creates a tuple mapping material types to their cell operation functions. This tuple is passed to `step_env` to override default material behaviors.

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:237-243]()

## Extension Configuration

Extensions typically provide configuration factory functions:

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_eruption_config()` | Create config with EruptionTypeDef | EnvConfig with extension materials |
| `create_eruption_env(h, config)` | Initialize extension environment | Environment with seed placed |

These functions encapsulate the setup required to use extension materials and behaviors.

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:246-264]()

## Dynamic Environment Modification

Extensions may include functions that dynamically modify environments during simulation:

```mermaid
sequenceDiagram
    participant Loop as Simulation Loop
    participant Dyn as add_eruption_lava_f
    participant Upd as update_slice_with_lava
    participant Env as Environment Grids
    participant Step as step_env
    
    loop Each Simulation Step
        Loop->>Dyn: call with (key, env, etd)
        Dyn->>Dyn: calculate lava_perc patterns
        Dyn->>Upd: update left side (wave pattern)
        Upd->>Env: modify type_grid, state_grid, agent_id_grid
        Dyn->>Upd: update right side (frequency pattern)
        Upd->>Env: modify grids
        Dyn->>Loop: return updated env
        Loop->>Step: env, programs, excl_fs
        Step->>Loop: updated env, programs
    end
```

**Dynamic Environment Modification Flow**

The `add_eruption_lava_f` function demonstrates how extensions can inject materials dynamically during simulation, creating ongoing environmental challenges for evolving agents.

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:267-300](), [self_organising_systems/biomakerca/extensions/eruption.py:303-335]()

## Testing and Evaluation Utilities

Extensions provide specialized testing functions for evaluating agent resilience:

| Function | Test Type | Difficulty Progression |
|----------|-----------|------------------------|
| `test_freq_lava()` | Frequency-based | Gradually increase lava spawn rate |
| `test_wave_lava()` | Wave-based | Periodic lava waves with increasing intensity |
| `run_eruption_env()` | Combined | Both frequency and wave patterns simultaneously |

These functions:
1. Start with low environmental pressure
2. Incrementally increase challenge difficulty
3. Monitor population survival at each level
4. Generate video output with on-screen difficulty metrics
5. Report the maximum difficulty level survived

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:340-372](), [self_organising_systems/biomakerca/extensions/eruption.py:374-464](), [self_organising_systems/biomakerca/extensions/eruption.py:467-577]()

## Code Entity Mapping

### Key Classes and Functions

```mermaid
graph TD
    subgraph "Type System"
        EMAT["ERUPTION_MATERIALS<br/>list of strings"]
        ECOLOR["ERUPTION_TYPE_COLOR_DICT<br/>dict[str, array]"]
        EDECAY["ERUPTION_STRUCTURE_DECAY_MATS_DICT<br/>dict[str, int]"]
        EETD["EruptionTypeDef<br/>class"]
    end
    
    subgraph "Cell Operations"
        LAVA_OP["lava_cell_op(key, perc, config)<br/>function"]
        FIRE_OP["fire_cell_op(key, perc, config)<br/>function"]
        IS_BURN["is_burnable_fn(t, etd)<br/>helper function"]
    end
    
    subgraph "Environment Setup"
        GET_CFG["get_eruption_config()<br/>function"]
        CREATE_ENV["create_eruption_env(h, config)<br/>function"]
        MAKE_FS["make_eruption_excl_fs(etd)<br/>function"]
    end
    
    subgraph "Dynamic Modification"
        ADD_LAVA["add_eruption_lava_f(key, env, etd)<br/>function"]
        UPD_SLICE["update_slice_with_lava(key, env, r, c, lava_perc, etd)<br/>function"]
    end
    
    subgraph "Testing"
        RUN_ERUPT["run_eruption_env(...)<br/>function"]
        TEST_FREQ["test_freq_lava(...)<br/>function"]
        TEST_WAVE["test_wave_lava(...)<br/>function"]
    end
    
    EMAT --> EETD
    ECOLOR --> EETD
    EDECAY --> EETD
    
    EETD --> LAVA_OP
    EETD --> FIRE_OP
    IS_BURN --> LAVA_OP
    IS_BURN --> FIRE_OP
    
    EETD --> GET_CFG
    GET_CFG --> CREATE_ENV
    EETD --> MAKE_FS
    
    LAVA_OP --> MAKE_FS
    FIRE_OP --> MAKE_FS
    
    ADD_LAVA --> UPD_SLICE
    ADD_LAVA --> RUN_ERUPT
    UPD_SLICE --> TEST_FREQ
    UPD_SLICE --> TEST_WAVE
    
    MAKE_FS --> RUN_ERUPT
    MAKE_FS --> TEST_FREQ
    MAKE_FS --> TEST_WAVE
```

**Extension Code Entity Relationships**

All extension components defined in `eruption.py` and their dependencies.

Sources: [self_organising_systems/biomakerca/extensions/eruption.py]()

## Extension Development Pattern

To create a new extension:

1. **Define materials**: Create a list extending `DEFAULT_MATERIALS`
2. **Create TypeDef subclass**: Inherit from `DefaultTypeDef`, configure material properties
3. **Implement cell operations**: Write functions returning `ExclusiveOp` objects
4. **Bundle operations**: Create a factory function for `excl_fs` tuple
5. **Provide configuration helpers**: Factory functions for configs and environments
6. **(Optional) Add dynamic modifiers**: Functions that inject materials during simulation
7. **(Optional) Create testing utilities**: Functions to evaluate agent performance

This pattern ensures extensions integrate seamlessly with the core simulation engine while maintaining modularity.

Sources: [self_organising_systems/biomakerca/extensions/eruption.py]()

---

