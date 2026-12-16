<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/self-organising-systems · page 2 Biomaker CA System · fetched 2026-11-24 -->

# Biomaker CA System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/agent_logic.py](self_organising_systems/biomakerca/agent_logic.py)
- [self_organising_systems/biomakerca/env_logic.py](self_organising_systems/biomakerca/env_logic.py)
- [self_organising_systems/biomakerca/environments.py](self_organising_systems/biomakerca/environments.py)
- [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb](self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb)
- [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb](self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb)
- [self_organising_systems/biomakerca/mutators.py](self_organising_systems/biomakerca/mutators.py)
- [self_organising_systems/biomakerca/step_maker.py](self_organising_systems/biomakerca/step_maker.py)

</details>



## Purpose and Scope

This document provides an overview of the Biomaker Cellular Automata (CA) framework, the repository's primary system for evolving self-organizing biological agents. The Biomaker CA system simulates multi-cellular organisms that grow, specialize into different cell types (roots, leaves, flowers), compete for resources, and reproduce with heritable variation. The framework enables both within-simulation evolution of agent populations and between-simulation meta-evolution of initial agent programs.

For detailed information about specific subsystems, see:
- Environment configuration and physics: [Environment System](#2.1)
- Agent neural network architecture and decision-making: [Agent Logic and Behavior](#2.2)
- Step execution and operation ordering: [Simulation Engine and Step Execution](#2.3)
- Mutation strategies and reproduction: [Mutation and Evolution](#2.4)
- DNA persistence and transfer between configurations: [DNA Persistence and Transfer](#2.5)

For experimental approaches using this framework, see:
- Automated and interactive evolution experiments: [Evolution Experiments](#3)
- Environmental extensions (LAVA/FIRE materials): [Extensions](#4)

---

## System Overview

The Biomaker CA system simulates biological evolution in a 2D grid-based environment. Agents are multi-cellular organisms composed of specialized cells that can:
- **Grow** by spawning new cells
- **Specialize** into functional types (unspecialized, root, leaf, flower)
- **Absorb nutrients** from environmental materials (earth, air)
- **Share energy** with neighboring cells of the same organism
- **Reproduce** sexually or asexually, passing programs to offspring with mutation

The system operates on a discrete time step loop where physics (gravity, structural integrity), agent decisions (parallel and exclusive operations), and reproduction events are processed in sequence. Agent behavior is governed by neural network "programs" (DNA) that can evolve through in-simulation reproduction or external meta-evolution algorithms like PGPE.

**Core Architecture Overview**

```mermaid
graph TB
    subgraph "Data Layer"
        ENV["Environment<br/>(type_grid, state_grid, agent_id_grid)"]
        CONFIG["EnvConfig<br/>(physics parameters)"]
        ETD["EnvTypeDef<br/>(material definitions)"]
        PROGRAMS["programs: array[n_max, param_size]<br/>(agent DNA)"]
    end
    
    subgraph "Logic Layer"
        AGENT_LOGIC["AgentLogic<br/>(BasicAgentLogic)"]
        MUTATOR["Mutator<br/>(BasicMutator, RandomlyAdaptiveMutator)"]
        CELLS_LOGIC["cells_logic<br/>(air_cell_op, earth_cell_op)"]
    end
    
    subgraph "Execution Layer"
        STEP_ENV["step_env()<br/>(main simulation loop)"]
        ENV_LOGIC["env_logic module<br/>(operation execution)"]
    end
    
    subgraph "Evolution Layer"
        PGPE["PGPE Solver<br/>(evojax)"]
        EVALUATE["evaluate_biome()<br/>(fitness evaluation)"]
        INTERACTIVE["Interactive Selection<br/>(human-in-the-loop)"]
    end
    
    ENV --> STEP_ENV
    CONFIG --> STEP_ENV
    ETD --> CONFIG
    PROGRAMS --> STEP_ENV
    
    AGENT_LOGIC --> STEP_ENV
    MUTATOR --> STEP_ENV
    CELLS_LOGIC --> STEP_ENV
    
    STEP_ENV --> ENV_LOGIC
    
    STEP_ENV --> EVALUATE
    EVALUATE --> PGPE
    EVALUATE --> INTERACTIVE
    PGPE --> PROGRAMS
    INTERACTIVE --> PROGRAMS
```

Sources: [self_organising_systems/biomakerca/environments.py:43-44](), [self_organising_systems/biomakerca/step_maker.py:50-194](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:440-468]()

---

## Key Data Structures

### Environment Representation

The `Environment` namedtuple contains three grids that fully describe the simulation state:

| Grid | Type | Dimensions | Purpose |
|------|------|------------|---------|
| `type_grid` | `uint32` | `[h, w]` | Material/agent type at each position |
| `state_grid` | `float32` | `[h, w, env_state_size]` | Cell internal state (structural integrity, age, nutrients, agent state) |
| `agent_id_grid` | `uint32` | `[h, w]` | Unique organism identifier for agent cells |

The `state_grid` has fixed indexes for universal properties (defined in [self_organising_systems/biomakerca/environments.py:69-77]()):
- `STR_IDX` (0): Structural integrity value
- `AGE_IDX` (1): Age value
- `EN_ST` (2-3): Earth and air nutrients
- `A_INT_STATE_ST` (4+): Agent-specific internal state

**Environment State Structure**

```mermaid
graph LR
    subgraph "type_grid [h,w]"
        T1["VOID=0"]
        T2["AIR=1"]
        T3["EARTH=2"]
        T4["IMMOVABLE=3"]
        T5["AGENT_*=6+"]
    end
    
    subgraph "state_grid [h,w,env_state_size]"
        S0["[0]: structural_integrity"]
        S1["[1]: age"]
        S2["[2]: earth_nutrients"]
        S3["[3]: air_nutrients"]
        S4["[4+]: agent_internal_state"]
    end
    
    subgraph "agent_id_grid [h,w]"
        A1["organism unique ID"]
    end
```

Sources: [self_organising_systems/biomakerca/environments.py:37-64](), [self_organising_systems/biomakerca/environments.py:69-77]()

### Configuration System

`EnvConfig` defines the physics parameters that govern simulation behavior. `EnvTypeDef` defines material types and their properties. Together, these create different evolutionary pressures.

**Key EnvConfig Parameters**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `agent_state_size` | 2 | Size of agent internal memory |
| `struct_integrity_cap` | 200 | Maximum structural support from IMMOVABLE |
| `dissipation_per_step` | `[0.05, 0.05]` | Energy cost per step per specialization |
| `spawn_cost` | `[0.1, 0.1]` | Energy cost to create new cell |
| `reproduce_cost` | `[0.5, 0.5]` | Energy cost to reproduce |
| `max_lifetime` | `1e6` | Maximum agent age before decay |
| `n_reproduce_per_step` | 2 | Max asexual reproduction events per step |

**Pre-configured Environments**

The system provides four standard configurations via `get_env_and_config(ec_id)`:

| ec_id | Characteristics | Evolutionary Pressure |
|-------|-----------------|----------------------|
| `"persistence"` | Low dissipation, expensive spawn/reproduce, long lifetime (10000) | Encourages stable, long-lived organisms |
| `"pestilence"` | Low dissipation, expensive ops, short lifetime (300) | Favors rapid reproduction strategies |
| `"collaboration"` | High dissipation, expensive reproduce, no aging (1e8) | Rewards efficient nutrient sharing |
| `"sideways"` | Nutrients only at edges (left=SUN, right=IMMOVABLE), long lifetime | Forces horizontal growth patterns |

Sources: [self_organising_systems/biomakerca/environments.py:379-497](), [self_organising_systems/biomakerca/environments.py:657-793]()

---

## Material Types and Agent Specializations

### Material Types

Defined in `DEFAULT_MATERIALS` and extended via `EnvTypeDef`:

| Type | ID | Properties | Behavior |
|------|----|-----------|------------|
| `VOID` | 0 | Intangible | Empty space, can be filled |
| `AIR` | 1 | Intangible, propagates air nutrients | Source for leaf agents |
| `EARTH` | 2 | Gravity-affected, propagates earth nutrients | Source for root agents |
| `IMMOVABLE` | 3 | Structural, generates nutrients | Ground layer, provides structural integrity |
| `SUN` | 4 | Generates air nutrients | Top layer light source |
| `OUT_OF_BOUNDS` | 5 | Boundary marker | Perceived at environment edges |

### Agent Specializations

Defined in `DEFAULT_AGENT_TYPES`:

| Type | ID | Absorption | Energy Dissipation | Special Ability |
|------|----|------------|-------------------|----------------|
| `AGENT_UNSPECIALIZED` | 6 | None | 0.5x modifier | Starting cell type |
| `AGENT_ROOT` | 7 | Earth nutrients | 1.0x modifier | Absorbs from EARTH |
| `AGENT_LEAF` | 8 | Air nutrients | 1.0x modifier | Absorbs from AIR |
| `AGENT_FLOWER` | 9 | None | 1.2x modifier | Asexual reproduction |
| `AGENT_FLOWER_SEXUAL` | 10 | None | 1.2x modifier | Sexual reproduction |

**Material Type System**

```mermaid
graph TB
    subgraph "EnvTypeDef"
        TYPES["types: dotdict<br/>(enum of all types)"]
        MATERIALS["materials_list: list[str]"]
        AGENT_TYPES["agent_types: jp.array"]
        
        INTANGIBLE["intangible_mats"]
        GRAVITY["gravity_mats"]
        STRUCTURAL["structural_mats"]
        AGING["aging_mats"]
    end
    
    subgraph "Material Properties"
        VOID_AIR["VOID, AIR<br/>(intangible)"]
        EARTH_AGENTS["EARTH, AGENT_*<br/>(gravity-affected)"]
        AGENTS_ONLY["AGENT_*<br/>(structural, aging)"]
    end
    
    TYPES --> MATERIALS
    TYPES --> AGENT_TYPES
    
    INTANGIBLE --> VOID_AIR
    GRAVITY --> EARTH_AGENTS
    STRUCTURAL --> AGENTS_ONLY
    AGING --> AGENTS_ONLY
```

Sources: [self_organising_systems/biomakerca/environments.py:227-263](), [self_organising_systems/biomakerca/environments.py:112-166](), [self_organising_systems/biomakerca/environments.py:323-378]()

---

## Agent Programs and Neural Architecture

Agent behavior is governed by neural network parameters ("DNA" or "programs") stored as 1D float arrays. Each organism has a unique `agent_id` that indexes into the `programs` array.

### BasicAgentLogic Architecture

The `BasicAgentLogic` class implements the `AgentLogic` interface with two modes:

**Minimal Net** (~hundreds of parameters):
- Simple linear transformations with hand-tuned biases
- Enables organisms to grow and reproduce out-of-the-box
- Suitable for small-world evolution

**Extended Net** (~tens of thousands of parameters):
- 2-layer MLPs with residual connections
- Perceives neighbor types, states, and optionally agent IDs
- Learns complex behaviors through meta-evolution

### Three Operation Types

Agents output three types of interfaces that are validated and executed:

| Operation | Interface | Purpose | Exclusivity |
|-----------|-----------|---------|-------------|
| **Parallel** | `ParallelInterface` | Energy transfer, state changes, specialization | All agents execute simultaneously |
| **Exclusive** | `ExclusiveInterface` | Spawn new cells | Only one action per target cell |
| **Reproduce** | `ReproduceInterface` | Create offspring seeds | Limited by `n_reproduce_per_step` |

**Agent Operation Flow**

```mermaid
graph TB
    PERCEIVE["perceive_neighbors()<br/>PerceivedData: (neigh_type, neigh_state, neigh_id)"]
    
    subgraph "Agent Program Split"
        PROGRAMS["programs[agent_id]"]
        PAR_P["par_params"]
        EXCL_P["excl_params"]
        REPR_P["repr_params"]
    end
    
    subgraph "Operation Functions"
        PAR_F["par_f(key, perc, par_params)<br/>→ ParallelInterface"]
        EXCL_F["excl_f(key, perc, excl_params)<br/>→ ExclusiveInterface"]
        REPR_F["repr_f(key, perc, repr_params)<br/>→ ReproduceInterface"]
    end
    
    subgraph "Validation & Execution"
        PAR_EXEC["env_perform_parallel_update()"]
        EXCL_EXEC["env_perform_exclusive_update()"]
        REPR_EXEC["env_perform_reproduce_update()"]
    end
    
    PERCEIVE --> PAR_F
    PERCEIVE --> EXCL_F
    PERCEIVE --> REPR_F
    
    PROGRAMS --> PAR_P
    PROGRAMS --> EXCL_P
    PROGRAMS --> REPR_P
    
    PAR_P --> PAR_F
    EXCL_P --> EXCL_F
    REPR_P --> REPR_F
    
    PAR_F --> PAR_EXEC
    EXCL_F --> EXCL_EXEC
    REPR_F --> REPR_EXEC
```

Sources: [self_organising_systems/biomakerca/agent_logic.py:38-107](), [self_organising_systems/biomakerca/agent_logic.py:119-228](), [self_organising_systems/biomakerca/env_logic.py:49-176]()

---

## Simulation Step Execution

The `step_env()` function in `step_maker.py` orchestrates a complete simulation step. Operations are ordered to create realistic physics and prevent conflicts.

### Step Execution Order

```mermaid
graph TD
    START["step_env(key, env, config, agent_logic, programs, ...)"]
    
    BALANCE["balance_soil()<br/>(if soil_unbalance_limit > 0)"]
    STRUCT["process_structural_integrity_n_times(env, config, 5)"]
    GRAVITY["env_process_gravity(env, etd)"]
    
    REPRODUCE["env_perform_reproduce_update()<br/>(if do_reproduction=True)"]
    
    PARALLEL["env_perform_parallel_update()<br/>(energy transfer, state changes)"]
    ENERGY["process_energy(env, config)<br/>(material absorption/dissipation)"]
    
    EXCLUSIVE["env_perform_exclusive_update()<br/>(spawn operations)"]
    
    AGE["env_increase_age(env, etd)"]
    
    END["return (env, programs)"]
    
    START --> BALANCE
    BALANCE --> STRUCT
    STRUCT --> GRAVITY
    GRAVITY --> REPRODUCE
    REPRODUCE --> PARALLEL
    PARALLEL --> ENERGY
    ENERGY --> EXCLUSIVE
    EXCLUSIVE --> AGE
    AGE --> END
```

**Key Step Functions**

| Function | Module | Purpose |
|----------|--------|---------|
| `step_env()` | `step_maker.py` | Main orchestration function |
| `perceive_neighbors()` | `env_logic.py:195-227` | Extract 3×3 neighborhood for each cell |
| `env_perform_parallel_update()` | `env_logic.py` | Execute non-competing operations |
| `env_perform_exclusive_update()` | `env_logic.py` | Resolve competing spawn operations |
| `env_perform_reproduce_update()` | `env_logic.py` | Handle reproduction with mutation |
| `process_structural_integrity_n_times()` | `env_logic.py` | Propagate structural support |
| `env_process_gravity()` | `env_logic.py` | Apply falling-sand physics |

Sources: [self_organising_systems/biomakerca/step_maker.py:50-194](), [self_organising_systems/biomakerca/env_logic.py:195-227]()

### Sparse Computation Optimization

For large numbers of agents, the `n_sparse_max` parameter enables budget-limited computation. Only up to `n_sparse_max` agent operations are computed per step, focusing on alive agents:

```python
# Example: limit to 1024 agent operations per step
env, programs = step_env(
    key, env, config, agent_logic, programs,
    n_sparse_max=1024,  # Performance optimization
    do_reproduction=True,
    mutate_programs=True,
    mutator=mutator
)
```

Sources: [self_organising_systems/biomakerca/step_maker.py:72](), [self_organising_systems/biomakerca/env_logic.py:251-296]()

---

## Mutation and Reproduction System

### Mutator Interface

The `Mutator` abstract class defines how agent programs evolve during reproduction:

**Core Methods**

| Method | Purpose | Input/Output |
|--------|---------|--------------|
| `initialize(key, p)` | Add mutation parameters to program | `p` → `p + mutation_params` |
| `split_params(p)` | Separate model params from mutation params | `p` → `(model_p, mutation_p)` |
| `mutate(key, p)` | Apply mutation | `p` → `mutated_p` |

**Provided Implementations**

| Class | Parameters | Behavior |
|-------|-----------|----------|
| `BasicMutator` | `sd`, `change_perc` | Fixed standard deviation, percentage of params changed |
| `RandomlyAdaptiveMutator` | `init_sd`, `change_perc`, `meta_sd_perc` | Per-parameter adaptive standard deviations |

### Sexual Reproduction

The `SexualMutator` interface enables crossover between two parent programs:

**CrossOverSexualMutator**: Uses continuous value noise to generate crossover masks, blending parameters from both parents before applying additional mutation.

```mermaid
graph LR
    subgraph "Asexual Reproduction"
        PARENT1["Parent DNA"]
        MUTATOR1["mutator.mutate()"]
        CHILD1["Child DNA"]
        PARENT1 --> MUTATOR1 --> CHILD1
    end
    
    subgraph "Sexual Reproduction"
        PARENT2A["Parent A DNA"]
        PARENT2B["Parent B DNA"]
        CROSSOVER["CrossOverSexualMutator<br/>(value noise mask)"]
        MUTATOR2["mutator.mutate()"]
        CHILD2["Child DNA"]
        
        PARENT2A --> CROSSOVER
        PARENT2B --> CROSSOVER
        CROSSOVER --> MUTATOR2 --> CHILD2
    end
```

Sources: [self_organising_systems/biomakerca/mutators.py:30-68](), [self_organising_systems/biomakerca/mutators.py:70-166](), [self_organising_systems/biomakerca/mutators.py:170-242]()

### Reproduction Execution

Within `step_env()`, reproduction is configured via flags:

```python
env, programs = step_env(
    key, env, config, agent_logic, programs,
    do_reproduction=True,
    enable_asexual_reproduction=True,
    enable_sexual_reproduction=True,
    does_sex_matter=True,  # Sexual reproduction requires different sexes
    mutate_programs=True,
    mutator=basic_mutator,
    sexual_mutator=crossover_mutator
)
```

The `does_sex_matter` flag enforces that sexual reproduction only occurs between agents with different sex parameters (determined by `agent_logic.get_sex()`).

Sources: [self_organising_systems/biomakerca/step_maker.py:50-74](), [self_organising_systems/biomakerca/step_maker.py:149-174]()

---

## Evolution Frameworks

The Biomaker CA system supports multiple evolution strategies:

### Within-Simulation Evolution

Natural selection occurs automatically when:
1. `mutate_programs=True` in `step_env()`
2. Organisms compete for limited nutrients
3. Reproduction creates heritable variation
4. Population dynamics emerge over thousands of steps

### Meta-Evolution with PGPE

External optimization of initial programs using the PGPE algorithm from EvoJAX:

**Meta-Evolution Loop**

```mermaid
graph TD
    INIT["Initialize PGPE Solver<br/>(pop_size=32)"]
    
    ASK["programs = solver.ask()<br/>(sample population)"]
    
    EVAL["evaluate_biome(key, programs, ...)<br/>(run simulations in parallel)"]
    
    FITNESS["Compute Fitness:<br/>tot_agents_n - extinction_penalty"]
    
    TELL["solver.tell(fitness)<br/>(update distribution)"]
    
    CHECK{Converged?}
    
    BEST["Extract solver.best_params"]
    
    INIT --> ASK
    ASK --> EVAL
    EVAL --> FITNESS
    FITNESS --> TELL
    TELL --> CHECK
    CHECK -->|No| ASK
    CHECK -->|Yes| BEST
```

**Fitness Function Example** (from [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:440-468]()):

```python
@jit
def evaluate_biome(key, st_env, config, agent_logic, mutator, 
                   n_steps, init_program=None, n_max_programs=128):
    # Run simulation for n_steps
    # Count total agents across all steps
    # Detect extinction
    # Return: (tot_agents_n, is_extinct)
    
# Fitness = population size - extinction penalty
fitness = tot_agents_n - num_deaths * death_penalty
```

### Interactive Evolution

Human-in-the-loop selection where users choose promising organisms to continue evolving. Implemented in notebooks by presenting multiple simulations side-by-side and allowing manual selection.

Sources: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:440-522](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:533-553]()

---

## Environment Creation and Utilities

### Standard Environment Creation

```python
# Create environment with configuration
env = evm.create_default_environment(config, h=72, w=288)

# Place initial seed organism
env = evm.place_seed(env, col=144, config=config, aid=0)

# Alternative: multiple seeds
env = evm.create_multiseed_environment(h=72, w=288, config, place_every=30)
```

### Environment Manipulation

| Function | Purpose |
|----------|---------|
| `place_seed(env, col, config, aid)` | Add seed organism at column |
| `set_nutrients_to_materials(env, etd, earth_nut_val, air_nut_val)` | Initialize nutrient levels |
| `slice_environment_from_center(env, new_w)` | Extract vertical slice (for petri dish experiments) |
| `update_env_type_grid(env, type_grid)` | Replace type grid |
| `update_env_state_grid(env, state_grid)` | Replace state grid |
| `update_env_agent_id_grid(env, agent_id_grid)` | Replace agent ID grid |

### Visualization

```python
# Generate RGB image from environment
img = evm.grab_image_from_env(env, config, color_by_id=True)

# Colors encode:
# - Material types (white=VOID, blue=AIR, brown=EARTH, etc.)
# - Nutrient levels (darker = less nutrients)
# - Agent IDs (unique hue per organism)
# - Agent age (darker = older)
```

Sources: [self_organising_systems/biomakerca/environments.py:507-638](), [self_organising_systems/biomakerca/environments.py:839-889]()

---

## Extension System

The Biomaker CA framework is extensible through custom `EnvTypeDef` subclasses that add new materials. The Eruption extension demonstrates this:

**EruptionTypeDef** adds `LAVA` and `FIRE` materials:
- `LAVA`: Destroys agents on contact, spreads downward, decays over time
- `FIRE`: Destroys agents, spreads in all directions, short lifetime

Extensions provide:
1. Custom `EnvTypeDef` subclass with new types
2. Exclusive operation functions for new materials (`lava_cell_op`, `fire_cell_op`)
3. Helper functions for dynamic material injection
4. Pre-configured environments incorporating new materials

**Extension Pattern**

```mermaid
graph TB
    DEFAULT["DefaultTypeDef<br/>(6 materials + 5 agent types)"]
    
    ERUPTION["EruptionTypeDef<br/>(extends DefaultTypeDef)<br/>+LAVA, +FIRE"]
    
    EXCL_FS["make_eruption_excl_fs()<br/>(air, earth, lava, fire ops)"]
    
    CONFIG["get_eruption_config()<br/>(EnvConfig with EruptionTypeDef)"]
    
    ENV["create_eruption_env()<br/>(3-zone environment)"]
    
    DEFAULT --> ERUPTION
    ERUPTION --> CONFIG
    ERUPTION --> EXCL_FS
    CONFIG --> ENV
```

Sources: [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:87-94]()

---

## Usage Patterns

### Basic Simulation Loop

```python
import jax.random as jr
from self_organising_systems.biomakerca import environments as evm
from self_organising_systems.biomakerca.agent_logic import BasicAgentLogic
from self_organising_systems.biomakerca.mutators import RandomlyAdaptiveMutator
from self_organising_systems.biomakerca.step_maker import step_env

# Setup
key = jr.PRNGKey(42)
env_and_config = evm.get_env_and_config("persistence", width_type="landscape", h=72)
env, config = env_and_config

agent_logic = BasicAgentLogic(config, minimal_net=False)
mutator = RandomlyAdaptiveMutator(init_sd=1e-3, change_perc=0.2)

# Initialize programs
N_MAX_PROGRAMS = 128
ku, key = jr.split(key)
programs = vmap(agent_logic.initialize)(jr.split(ku, N_MAX_PROGRAMS))
ku, key = jr.split(key)
programs = vmap(mutator.initialize)(jr.split(ku, N_MAX_PROGRAMS), programs)

# Simulation loop
for step in range(10000):
    ku, key = jr.split(key)
    env, programs = step_env(
        ku, env, config, agent_logic, programs,
        do_reproduction=True,
        mutate_programs=True,
        mutator=mutator
    )
```

### Meta-Evolution with PGPE

```python
from evojax.algo import PGPE
from functools import partial

# Initialize solver
solver = PGPE(
    pop_size=32,
    param_size=init_program.shape[0],
    optimizer='adam',
    center_learning_rate=0.001,
    init_params=init_program,
    init_stdev=0.001
)

# Evolution loop
for generation in range(50):
    programs = solver.ask()  # Sample population
    
    # Evaluate in parallel
    fitness = vmap(partial(evaluate_biome, st_env=env, config=config, ...))(
        jr.split(key, pop_size), init_program=programs
    )
    
    solver.tell(fitness)  # Update distribution
    
print(f"Best fitness: {solver.best_params}")
```

Sources: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:193-208](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:478-522]()

---

## Performance Considerations

### JAX Compilation

All core functions are JIT-compiled for GPU acceleration:
- `step_env()` is marked with `@partial(jit, static_argnames=[...])`
- `evaluate_biome()` should be JIT-compiled for meta-evolution
- Use `vmap()` for parallel program evaluation

### Sparse Computation Budget

For environments with many agents (>1000), set `n_sparse_max`:

```python
# Limit agent operations to 1024 per step
env, programs = step_env(key, env, config, agent_logic, programs,
                         n_sparse_max=1024, ...)
```

### Memory Management

- `N_MAX_PROGRAMS` determines maximum unique organisms
- Once exhausted, new organisms overwrite oldest IDs
- Typical range: 64-256 depending on environment size
- Large programs (~20K params) × 256 organisms ≈ 5MB

Sources: [self_organising_systems/biomakerca/step_maker.py:50-74](), [self_organising_systems/biomakerca/env_logic.py:251-296]()

---

## File Organization

| File | Primary Contents |
|------|-----------------|
| `environments.py` | `Environment`, `EnvConfig`, `EnvTypeDef`, `get_env_and_config()` |
| `env_logic.py` | Operation definitions, execution functions, perception |
| `agent_logic.py` | `AgentLogic` interface, `BasicAgentLogic` implementation |
| `step_maker.py` | `step_env()` orchestration function |
| `mutators.py` | `Mutator`, `SexualMutator`, implementations |
| `cells_logic.py` | Material-specific operations (AIR, EARTH) |
| `utils.py` | `save_dna()`, `load_dna()`, utility functions |
| `display_utils.py` | Visualization helpers |

Sources: Multiple files listed above

---

