<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/self-organising-systems · page 8 Cross-Cutting Concepts · fetched 2026-11-24 -->

# Cross-Cutting Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/growing_ca/planaria2_48.png](assets/growing_ca/planaria2_48.png)
- [notebooks/growing_ca.ipynb](notebooks/growing_ca.ipynb)
- [opensource/CONTRIBUTING.md](opensource/CONTRIBUTING.md)
- [self_organising_systems/biomakerca/env_logic.py](self_organising_systems/biomakerca/env_logic.py)
- [self_organising_systems/biomakerca/environments.py](self_organising_systems/biomakerca/environments.py)
- [transformers_learn_icl_by_gd/README.md](transformers_learn_icl_by_gd/README.md)
- [transformers_learn_icl_by_gd/constructed_token_setup.ipynb](transformers_learn_icl_by_gd/constructed_token_setup.ipynb)
- [transformers_learn_icl_by_gd/non_linear_regression.ipynb](transformers_learn_icl_by_gd/non_linear_regression.ipynb)
- [transformers_learn_icl_by_gd/normal_token_construct.ipynb](transformers_learn_icl_by_gd/normal_token_construct.ipynb)

</details>



This page documents design patterns, technical approaches, and infrastructure components that are shared across multiple systems in the repository. These cross-cutting concerns provide consistency and code reuse between the Biomaker CA framework, Neural CA variants, and Transformer ICL experiments. For system-specific details, see [Biomaker CA System](#2), [Neural Cellular Automata Systems](#6), or [Transformer In-Context Learning Research](#7).

## Scope and Organization

This section covers three major cross-cutting patterns:

1. **JAX Performance Optimization** ([8.1](#8.1)): Use of JIT compilation, vectorization, and functional programming patterns
2. **Video Generation and Visualization** ([8.2](#8.2)): Shared utilities for creating videos and rendering visualizations
3. **Training Pool Strategies** ([8.3](#8.3)): Curriculum learning through sample pool management

Each subsection provides detailed analysis of how these patterns are implemented and used across different systems.

## Pattern Distribution Across Systems

The following diagram shows which cross-cutting patterns are used by each major system:

```mermaid
graph TB
    subgraph "Cross-Cutting Patterns"
        JAX["JAX Optimization<br/>jit, vmap, fori_loop"]
        VIDEO["Video Generation<br/>VideoWriter, mediapy"]
        POOL["Pool Strategies<br/>SamplePool, curriculum"]
    end
    
    subgraph "Systems"
        BIOMAKER["Biomaker CA<br/>environments.py<br/>env_logic.py<br/>step_maker.py"]
        GROWING["Growing CA<br/>growing_ca.ipynb<br/>CAModel"]
        TEXTURE["Texture CA<br/>texture_nca_pytorch.ipynb"]
        MNIST["MNIST CA<br/>mnist_ca.ipynb"]
        TRANS["Transformer ICL<br/>transformers_learn_icl_by_gd/"]
    end
    
    JAX --> BIOMAKER
    JAX --> TRANS
    VIDEO --> BIOMAKER
    VIDEO --> GROWING
    VIDEO --> TEXTURE
    VIDEO --> MNIST
    POOL --> GROWING
    POOL --> TEXTURE
    POOL --> MNIST
```

**Distribution of Cross-Cutting Patterns by System**

Sources: [self_organising_systems/biomakerca/environments.py:1-889](), [notebooks/growing_ca.ipynb:1-150](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:1-100]()

## JAX Functional Programming Patterns

JAX is used throughout the repository as a functional alternative to NumPy that enables automatic differentiation and hardware acceleration. The following table summarizes key JAX primitives used across systems:

| JAX Primitive | Purpose | Primary Systems | Key Benefits |
|---------------|---------|-----------------|--------------|
| `jit` | Just-in-time compilation | Biomaker CA, Transformer ICL | 10-100x speedup on loops |
| `vmap` | Vectorized mapping | All systems | Automatic batching |
| `grad` | Automatic differentiation | Neural CA, Transformers | Gradient computation |
| `fori_loop` | Efficient loops | Biomaker CA | JIT-compatible iteration |
| `lax.scan` | Sequential operations | Step simulation | State accumulation |

Sources: [self_organising_systems/biomakerca/environments.py:27-29](), [self_organising_systems/biomakerca/env_logic.py:36-39]()

### Code Entity Mapping: JAX Usage

```mermaid
graph LR
    subgraph "Biomaker CA"
        vmap2["vmap2<br/>utils.py"]
        jit_env["@jit decorated<br/>grab_image_from_env<br/>environments.py:839"]
        vectorize_cell["vectorize_cell_exclusive_f<br/>env_logic.py:233"]
    end
    
    subgraph "Transformer ICL"
        jit_trans["@jit decorated<br/>train_step<br/>train.py"]
        vmap_data["vmap data_creator<br/>constructed_token_setup.ipynb:160"]
        grad_trans["grad(loss_fn)<br/>train.py"]
    end
    
    subgraph "JAX Core"
        JAX_JIT["jax.jit"]
        JAX_VMAP["jax.vmap"]
        JAX_GRAD["jax.grad"]
    end
    
    JAX_JIT --> jit_env
    JAX_JIT --> jit_trans
    JAX_VMAP --> vmap2
    JAX_VMAP --> vmap_data
    JAX_GRAD --> grad_trans
```

**JAX Primitives Mapped to Code Locations**

Sources: [self_organising_systems/biomakerca/environments.py:839-889](), [self_organising_systems/biomakerca/env_logic.py:233-249](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:433-443]()

## Visualization Infrastructure

All systems share common patterns for generating training visualizations and result videos. The core abstraction is a `VideoWriter` class that wraps FFMPEG or moviepy.

### Video Generation Pipeline

```mermaid
graph TD
    subgraph "Data Generation"
        SIM["Simulation/Training<br/>Loop"]
        RENDER["Render Function<br/>grab_image_from_env<br/>to_rgb"]
    end
    
    subgraph "Video Writing"
        VW["VideoWriter<br/>__init__, add, close"]
        FFMPEG["FFMPEG_VideoWriter<br/>moviepy"]
        MEDIAPY["mediapy.VideoWriter<br/>Biomaker CA"]
    end
    
    subgraph "Output"
        MP4["Output .mp4 file"]
        DISPLAY["IPython.display"]
    end
    
    SIM --> RENDER
    RENDER --> VW
    VW --> FFMPEG
    VW --> MEDIAPY
    FFMPEG --> MP4
    MEDIAPY --> MP4
    MP4 --> DISPLAY
```

**Video Generation Pipeline Across Systems**

The typical pattern involves:
1. A simulation or training loop generates state at each timestep
2. A rendering function converts state to RGB images (numpy arrays)
3. A `VideoWriter` accumulates frames and writes to disk
4. Results are displayed in notebooks via `IPython.display`

Sources: [notebooks/growing_ca.ipynb:122-146](), [self_organising_systems/biomakerca/environments.py:839-889]()

### Shared Visualization Functions

| Function | Purpose | Systems | Location |
|----------|---------|---------|----------|
| `grab_image_from_env` | Render environment to RGB | Biomaker CA | [environments.py:839-889]() |
| `to_rgb` | Convert CA state to RGB | Neural CA | [growing_ca.ipynb:204-213]() |
| `zoom` | Upscale images for visibility | All notebooks | [growing_ca.ipynb:117-120]() |
| `tile2d` | Arrange multiple images in grid | Growing CA | [growing_ca.ipynb:105-115]() |

Sources: [self_organising_systems/biomakerca/environments.py:839-889](), [notebooks/growing_ca.ipynb:105-120](), [notebooks/growing_ca.ipynb:204-213]()

## Pool-Based Training Architecture

The `SamplePool` class implements a curriculum learning strategy used across all Neural CA systems. Instead of training from a single initial state, the pool maintains a diverse set of intermediate states.

### SamplePool Implementation Pattern

```mermaid
graph TB
    subgraph "SamplePool Structure"
        POOL["SamplePool<br/>_slot_names, _size<br/>_parent, _parent_idx"]
        SLOTS["Slot Data<br/>x: states<br/>additional attrs"]
    end
    
    subgraph "Operations"
        SAMPLE["sample(n)<br/>Random selection<br/>Creates child pool"]
        COMMIT["commit()<br/>Write back to parent<br/>Update states"]
    end
    
    subgraph "Training Loop"
        INIT["Initialize pool<br/>POOL_SIZE copies"]
        SELECT["Select batch<br/>pool.sample(BATCH_SIZE)"]
        TRAIN["Train on batch<br/>Forward + backward"]
        UPDATE["Update pool<br/>batch.commit()"]
    end
    
    POOL --> SLOTS
    POOL --> SAMPLE
    POOL --> COMMIT
    
    INIT --> SELECT
    SELECT --> TRAIN
    TRAIN --> UPDATE
    UPDATE --> SELECT
```

**SamplePool Training Cycle**

Sources: [notebooks/growing_ca.ipynb:293-313]()

### Pool Strategy Variants

Different systems use `SamplePool` with varying strategies:

**Growing CA**: Basic pool with damage injection
- Pool size: 1024 samples
- Damage: Random circular masks applied to subset of batch
- Selection: Random sampling with loss-based reseeding

```
pool = SamplePool(x=np.repeat(seed[None, ...], POOL_SIZE, 0))
batch = pool.sample(BATCH_SIZE)
# Apply damage to worst-performing samples
if DAMAGE_N:
    damage = 1.0-make_circle_masks(DAMAGE_N, h, w).numpy()[..., None]
    x0[-DAMAGE_N:] *= damage
```

Sources: [notebooks/growing_ca.ipynb:293-313](), [notebooks/growing_ca.ipynb:446-454]()

**Texture CA**: Pool-based with style loss
- Uses pool to maintain diverse texture patterns
- No explicit damage mechanism
- VGG16 perceptual loss guides evolution

**MNIST CA**: Mutating pool strategy
- Pool members undergo random mutations
- Classification loss drives selection pressure
- Robustness to perturbations emerges naturally

Sources: [notebooks/growing_ca.ipynb:289-370]()

## Sparse Computation Strategies

The Biomaker CA system implements sparse computation to handle large environments efficiently. Only active agent cells are processed, reducing computational cost from O(width × height) to O(num_agents).

### Sparse Agent Computation

```mermaid
graph LR
    subgraph "Input"
        ENV_GRID["env.type_grid<br/>[h, w]"]
        PROGRAMS["programs<br/>[max_agents, ...]"]
    end
    
    subgraph "Sparse Selection"
        FLATTEN["Flatten grid<br/>[h*w]"]
        IS_AGENT["is_agent_fn(types)<br/>Boolean mask"]
        SORT["argsort(is_agent)<br/>Agent indices last"]
        SELECT["sparse_idx<br/>[-n_sparse_max:]"]
    end
    
    subgraph "Compute"
        VMAP["vmap(cell_f)<br/>Only on sparse_idx"]
        RESULT["Sparse output<br/>[n_sparse_max, ...]"]
    end
    
    subgraph "Scatter"
        SEGMENT["segment_sum<br/>sparse_idx"]
        RESHAPE["Reshape to<br/>[h, w, ...]"]
    end
    
    ENV_GRID --> FLATTEN
    FLATTEN --> IS_AGENT
    IS_AGENT --> SORT
    SORT --> SELECT
    SELECT --> VMAP
    PROGRAMS --> VMAP
    VMAP --> RESULT
    RESULT --> SEGMENT
    SEGMENT --> RESHAPE
```

**Sparse Computation Pipeline for Agent Operations**

The `compute_sparse_agent_cell_f` function in [env_logic.py:251-297]() implements this pattern:

1. **Identify agents**: Use `is_agent_fn` to create boolean mask
2. **Sort indices**: Place agent indices at end of sorted array via `argsort`
3. **Select sparse subset**: Take last `n_sparse_max` indices
4. **Vectorized compute**: Apply `vmap(cell_f)` only to selected indices
5. **Scatter results**: Use `segment_sum` to place results back into full grid

This approach is critical for performance when simulating environments with thousands of potential cell locations but only hundreds of active agents.

Sources: [self_organising_systems/biomakerca/env_logic.py:251-297]()

## Configuration Management Patterns

Both Biomaker CA and Transformer ICL systems use structured configuration objects to manage hyperparameters and system settings.

### Configuration Object Patterns

| System | Config Class | Key Attributes | Location |
|--------|--------------|----------------|----------|
| Biomaker CA | `EnvConfig` | `agent_state_size`, `struct_integrity_cap`, `spawn_cost` | [environments.py:408-497]() |
| Biomaker CA | `EnvTypeDef` | `types`, `agent_types`, `gravity_mats` | [environments.py:112-225]() |
| Transformer ICL | `config` (dict) | `num_layers`, `num_heads`, `training_steps` | [constructed_token_setup.ipynb:105-157]() |
| Neural CA | Parameters | `CHANNEL_N`, `POOL_SIZE`, `CELL_FIRE_RATE` | [growing_ca.ipynb:158-174]() |

Sources: [self_organising_systems/biomakerca/environments.py:408-497](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:105-157](), [notebooks/growing_ca.ipynb:158-174]()

### EnvConfig Architecture

```mermaid
graph TB
    subgraph "EnvConfig"
        AGENT_STATE["agent_state_size: int<br/>Internal state dimensions"]
        ETD["etd: EnvTypeDef<br/>Cell type definitions"]
        PHYSICS["Physics Parameters<br/>struct_integrity_cap<br/>absorbtion_amounts<br/>dissipation_per_step"]
        COSTS["Operation Costs<br/>spawn_cost<br/>reproduce_cost<br/>specialize_cost"]
        LIMITS["Resource Limits<br/>nutrient_cap<br/>material_nutrient_cap<br/>max_lifetime"]
    end
    
    subgraph "EnvTypeDef"
        TYPES["types: dotdict<br/>VOID, AIR, EARTH,<br/>AGENT_*, etc."]
        MATERIALS["Material Properties<br/>intangible_mats<br/>gravity_mats<br/>structural_mats"]
        COLORS["Visualization<br/>type_color_map"]
    end
    
    ETD --> AGENT_STATE
    TYPES --> MATERIALS
    MATERIALS --> COLORS
```

**Configuration Object Relationships in Biomaker CA**

The `EnvConfig` class encapsulates all environment physics parameters, while `EnvTypeDef` defines the material type system. This separation allows the same set of material types to be used with different physics configurations (e.g., "persistence" vs "pestilence" scenarios with different lifetimes and costs).

Sources: [self_organising_systems/biomakerca/environments.py:112-225](), [self_organising_systems/biomakerca/environments.py:408-497]()

## Functional Programming and Immutability

JAX requires functional, pure functions for JIT compilation. This constraint has shaped the codebase architecture:

### Immutable Data Patterns

**Named Tuples for State**: Environment state is stored in `namedtuple` instances that are immutable:

```python
Environment = namedtuple("Environment", "type_grid state_grid agent_id_grid")
```

To update, create new instances with modified fields:

```python
def update_env_type_grid(env: Environment, type_grid):
    return Environment(type_grid, env.state_grid, env.agent_id_grid)
```

Sources: [self_organising_systems/biomakerca/environments.py:43-64]()

**Operation Tuples**: Agent operations are also immutable named tuples:

```python
ExclusiveOp = namedtuple("ExclusiveOp", "target_op actor_op")
UpdateOp = namedtuple("UpdateOp", "upd_mask upd_type upd_state upd_id")
ParallelOp = namedtuple("ParallelOp", "mask denergy_neigh dstate new_type")
```

This ensures operations can be safely composed and transformed without side effects.

Sources: [self_organising_systems/biomakerca/env_logic.py:64-139]()

### Pure Function Requirements

All functions decorated with `@jit` must be:
- **Deterministic**: Same inputs always produce same outputs
- **Side-effect free**: No global state modification, no I/O
- **Type stable**: Return types must not depend on input values

This explains why random number generation uses explicit `key` parameters passed through function chains rather than global RNG state.

Sources: [self_organising_systems/biomakerca/environments.py:27-29](), [self_organising_systems/biomakerca/env_logic.py:36-39]()

---

