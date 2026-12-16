# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/growing_ca/planaria2_48.png](assets/growing_ca/planaria2_48.png)
- [notebooks/growing_ca.ipynb](notebooks/growing_ca.ipynb)
- [notebooks/texture_nca_pytorch.ipynb](notebooks/texture_nca_pytorch.ipynb)
- [notebooks/texture_nca_tf2.ipynb](notebooks/texture_nca_tf2.ipynb)
- [opensource/CONTRIBUTING.md](opensource/CONTRIBUTING.md)
- [self_organising_systems/biomakerca/env_logic.py](self_organising_systems/biomakerca/env_logic.py)
- [self_organising_systems/biomakerca/environments.py](self_organising_systems/biomakerca/environments.py)
- [transformers_learn_icl_by_gd/README.md](transformers_learn_icl_by_gd/README.md)
- [transformers_learn_icl_by_gd/constructed_token_setup.ipynb](transformers_learn_icl_by_gd/constructed_token_setup.ipynb)
- [transformers_learn_icl_by_gd/non_linear_regression.ipynb](transformers_learn_icl_by_gd/non_linear_regression.ipynb)
- [transformers_learn_icl_by_gd/normal_token_construct.ipynb](transformers_learn_icl_by_gd/normal_token_construct.ipynb)

</details>



This document provides an introduction to the `self-organising-systems` repository, which contains four distinct research systems exploring cellular automata, neural networks, and self-organization. For specific system implementations, see [Biomaker CA System](#2), [Neural Cellular Automata Systems](#6), and [Transformer In-Context Learning Research](#7).

## Purpose and Scope

The repository houses multiple independent research projects unified by themes of self-organization, emergent behavior, and cellular automata. Each system uses different deep learning frameworks (JAX, TensorFlow, PyTorch) optimized for their specific requirements—JAX for efficient simulation in Biomaker CA, TensorFlow for web deployment in Neural CA, and PyTorch for research flexibility in Texture CA.

## Repository Structure

The codebase is organized into four major research systems, each with dedicated source directories and demonstration notebooks:

```mermaid
graph TB
    subgraph Repository["self-organising-systems/"]
        subgraph BiomakerSrc["biomakerca/"]
            EnvPy["environments.py"]
            EnvLogicPy["env_logic.py"]
            AgentLogicPy["agent_logic.py"]
            StepMakerPy["step_maker.py"]
            MutatorsPy["mutators.py"]
        end
        
        subgraph BiomakerNotebooks["notebooks/biomakerca/"]
            SmallWorldsNb["evolving_in_small_worlds.ipynb"]
            E2ENb["e2e_evolution.ipynb"]
            PetriNb["petri_evolution.ipynb"]
            InteractiveNb["interactive_evolution.ipynb"]
            RunConfigNb["run_configuration.ipynb"]
        end
        
        subgraph NeuralCANotebooks["notebooks/"]
            GrowingNb["growing_ca.ipynb"]
            TextureNb["texture_nca_pytorch.ipynb"]
            MNISTNb["mnist_ca.ipynb"]
        end
        
        subgraph TransformerDir["transformers_learn_icl_by_gd/"]
            TransformerSrc["src/transformer.py"]
            ConstructedNb["constructed_token_setup.ipynb"]
            NormalNb["normal_token_construct.ipynb"]
            NonLinearNb["non_linear_regression.ipynb"]
        end
        
        subgraph MuNCADir["μnca/"]
            MuNCAJAX["μnca_jax.ipynb"]
            MuNCAPyTorch["μnca_pytorch.ipynb"]
        end
    end
```

**Sources:** [self_organising_systems/biomakerca/environments.py:1-889](), [notebooks/growing_ca.ipynb:1-150](), [notebooks/texture_nca_pytorch.ipynb:1-207](), [transformers_learn_icl_by_gd/README.md:1-14]()

## Major Research Systems

### Biomaker CA System

The **Biomaker CA** system is the repository's most comprehensive research platform (importance ~30+), implementing evolutionary biology simulations where agents compete for resources, reproduce, and evolve strategies.

**Core Code Entities:**
- `Environment` namedtuple: Stores simulation state across three grids (`type_grid`, `state_grid`, `agent_id_grid`)
- `EnvConfig` class: Defines physics parameters (gravity, structural integrity, energy dissipation)
- `EnvTypeDef` abstract class: Material type definitions, with `DefaultTypeDef` as the standard implementation
- `step_env()` function: Main simulation loop orchestrating environment updates
- `BasicAgentLogic` class: Neural network-based agent decision making
- `BasicMutator` and `RandomlyAdaptiveMutator` classes: Genetic variation mechanisms

**Entry Points:**
- Evolution notebooks in `notebooks/biomakerca/`: [evolving_in_small_worlds.ipynb](), [e2e_evolution.ipynb](), [petri_evolution.ipynb](), [interactive_evolution.ipynb](), [run_configuration.ipynb]()

**Sources:** [self_organising_systems/biomakerca/environments.py:36-65](), [self_organising_systems/biomakerca/env_logic.py:1-50]()

### Neural Cellular Automata Systems

Three independent systems exploring pattern generation, style transfer, and classification using cellular automata with neural update rules:

**Growing CA** - Pattern self-assembly from single seeds
- `CAModel` class: TensorFlow-based CA with perception and update networks
- `SamplePool` class: Maintains diverse training samples for curriculum learning
- Training modes: Growing, Persistent, Regenerating (controlled by `EXPERIMENT_TYPE`)

**Texture Generation CA** - Style transfer without input images
- PyTorch implementation with VGG16-based perceptual loss
- `CA` class: Minimal CA with `perception()` and `forward()` methods
- Sliced Optimal Transport loss (`ot_loss()` function)

**MNIST Classification CA** - Self-classifying cellular automata
- Maintains classification state while cells update
- Pool mutation strategies for robustness

**Sources:** [notebooks/growing_ca.ipynb:158-269](), [notebooks/texture_nca_pytorch.ipynb:294-335]()

### Transformer In-Context Learning Research

Investigates how transformers perform gradient descent during in-context learning on linear regression tasks.

**Core Code Entities:**
- `Transformer` class: Custom transformer implementation in Haiku
- `create_reg_data()` and `create_reg_data_classic_token()`: Data generation functions
- Configuration via `config` object from `src.config`
- Token construction variants: concatenated (specific setup) vs. interleaved (normal setup)

**Entry Points:**
- [constructed_token_setup.ipynb](): Concatenated input-output tokens ($e_i = (x_i, y_i)$)
- [normal_token_construct.ipynb](): Neighboring tokens ($e_{2i} = x_i, e_{2i+1} = y_i$)
- [non_linear_regression.ipynb](): Sine wave regression tasks

**Sources:** [transformers_learn_icl_by_gd/README.md:1-14](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:69-76]()

### μNCA (Minimal NCA)

Simplified implementations serving as starting points for NCA development, available in both JAX and PyTorch with minimal dependencies.

**Sources:** [README.md:1-6]()

## System Technology Mapping

The following diagram maps each research system to its primary framework and key dependencies:

```mermaid
graph LR
    subgraph JAXSystems["JAX-based Systems"]
        BiomakerCA["Biomaker CA<br/>biomakerca/*.py"]
        TransformerICL["Transformer ICL<br/>transformers_learn_icl_by_gd/src/"]
        MuNCAJax["μNCA JAX<br/>μnca/μnca_jax.ipynb"]
    end
    
    subgraph TensorFlowSystems["TensorFlow-based Systems"]
        GrowingCA["Growing CA<br/>growing_ca.ipynb"]
        MNISTCA["MNIST CA<br/>mnist_ca.ipynb"]
    end
    
    subgraph PyTorchSystems["PyTorch-based Systems"]
        TextureCA["Texture CA<br/>texture_nca_pytorch.ipynb"]
        MuNCAPT["μNCA PyTorch<br/>μnca/μnca_pytorch.ipynb"]
    end
    
    JAXCore["jax, jax.numpy as jp"]
    Haiku["dm-haiku"]
    Optax["optax"]
    EvoJAX["evosax/EvoJAX<br/>PGPE algorithm"]
    
    TF2["tensorflow 2.x"]
    TFJS["tensorflow.js"]
    
    Torch["torch"]
    TorchVision["torchvision<br/>VGG16"]
    
    MediaPy["mediapy<br/>Video generation"]
    
    BiomakerCA --> JAXCore
    BiomakerCA --> Haiku
    BiomakerCA --> Optax
    BiomakerCA --> EvoJAX
    BiomakerCA --> MediaPy
    
    TransformerICL --> JAXCore
    TransformerICL --> Haiku
    TransformerICL --> Optax
    
    MuNCAJax --> JAXCore
    
    GrowingCA --> TF2
    GrowingCA --> TFJS
    GrowingCA --> MediaPy
    
    MNISTCA --> TF2
    MNISTCA --> TFJS
    
    TextureCA --> Torch
    TextureCA --> TorchVision
    TextureCA --> MediaPy
    
    MuNCAPT --> Torch
```

**Key Framework Rationales:**
- **JAX** (Biomaker CA): JIT compilation and `vmap` for parallel agent simulation
- **TensorFlow** (Neural CA): TensorFlow.js support for browser deployment
- **PyTorch** (Texture CA): Research flexibility and VGG16 integration

**Sources:** [self_organising_systems/biomakerca/environments.py:27-29](), [notebooks/growing_ca.ipynb:50-73](), [notebooks/texture_nca_pytorch.ipynb:217-222](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:43-56]()

## Core Biomaker CA Code Entry Points

For the primary Biomaker CA system, key classes and functions provide the simulation infrastructure:

```mermaid
graph TD
    EnvConfig["EnvConfig<br/>environments.py:408-497"]
    EnvTypeDef["EnvTypeDef<br/>environments.py:112-225"]
    DefaultTypeDef["DefaultTypeDef<br/>environments.py:323-378"]
    Environment["Environment namedtuple<br/>environments.py:43-44"]
    
    StepEnvFunc["step_env()<br/>step_maker.py"]
    AgentLogic["BasicAgentLogic<br/>agent_logic.py"]
    Mutators["BasicMutator<br/>RandomlyAdaptiveMutator<br/>mutators.py"]
    
    EvaluateBiome["evaluate_biome()<br/>step_maker.py"]
    PGPE["PGPE optimizer<br/>via EvoJAX"]
    
    GetEnvAndConfig["get_env_and_config()<br/>environments.py:657-793"]
    
    EnvTypeDef -.implements.-> DefaultTypeDef
    EnvConfig --> EnvTypeDef
    GetEnvAndConfig --> EnvConfig
    GetEnvAndConfig --> Environment
    
    Environment --> StepEnvFunc
    EnvConfig --> StepEnvFunc
    AgentLogic --> StepEnvFunc
    Mutators --> StepEnvFunc
    
    StepEnvFunc --> EvaluateBiome
    EvaluateBiome --> PGPE
```

**Key Configuration IDs:**
- `"persistence"`: Long lifetime, expensive reproduction, low dissipation
- `"pestilence"`: Short lifetime (300 steps), high operation costs
- `"collaboration"`: No aging, high dissipation, increased structural integrity
- `"sideways"`: Nutrients only at opposite corners, long lifetime

**Sources:** [self_organising_systems/biomakerca/environments.py:408-497](), [self_organising_systems/biomakerca/environments.py:657-793]()

## Data Flow and Artifacts

All systems produce persistent artifacts that enable reproducibility and incremental experimentation:

```mermaid
graph LR
    subgraph Inputs["Input Data"]
        TargetImages["Target Images<br/>emoji, textures, MNIST digits"]
        ConfigIds["Configuration IDs<br/>ec_id strings"]
        DNALibrary["DNA Library<br/>.npy files + metadata.txt"]
    end
    
    subgraph Computation["Computation"]
        BiomakerSim["Biomaker Simulations<br/>step_env() loops"]
        NCATrain["NCA Training<br/>gradient descent"]
        TransformerTrain["Transformer Training<br/>JAX/Haiku"]
    end
    
    subgraph Outputs["Output Artifacts"]
        EvolvedDNA["Evolved DNA<br/>.npy + metadata.txt<br/>save_dna/load_dna"]
        TrainedModels["Trained Models<br/>.weights/.json<br/>TensorFlow/PyTorch checkpoints"]
        Videos["Visualization Videos<br/>.mp4 via mediapy"]
        Metrics["Performance Metrics<br/>JSON/numpy arrays"]
    end
    
    subgraph Analysis["Analysis/Deployment"]
        TFJSDemos["TensorFlow.js Demos<br/>Browser-based"]
        AnalysisNb["Analysis Notebooks<br/>Jupyter"]
    end
    
    TargetImages --> NCATrain
    ConfigIds --> BiomakerSim
    DNALibrary --> BiomakerSim
    
    BiomakerSim --> EvolvedDNA
    BiomakerSim --> Videos
    BiomakerSim --> Metrics
    
    NCATrain --> TrainedModels
    NCATrain --> Videos
    
    TransformerTrain --> TrainedModels
    TransformerTrain --> Metrics
    
    EvolvedDNA --> BiomakerSim
    EvolvedDNA --> AnalysisNb
    
    TrainedModels --> TFJSDemos
    TrainedModels --> AnalysisNb
    
    Videos --> AnalysisNb
    Metrics --> AnalysisNb
```

**Biomaker CA DNA Persistence:**
- `save_dna()`: Serializes agent programs with metadata
- `load_dna()`: Deserializes for continued evolution
- `adapt_dna_to_different_basic_logic()`: Cross-environment transfer

**Neural CA Model Export:**
- TensorFlow models export to JSON + weights for TensorFlow.js
- PyTorch models save via standard checkpoint mechanism

**Sources:** [self_organising_systems/biomakerca/environments.py:1-22](), [notebooks/growing_ca.ipynb:325-344]()

## Navigating This Wiki

The wiki is organized hierarchically to support both learning and reference use cases:

| Section | Purpose | Key Pages |
|---------|---------|-----------|
| [Biomaker CA System](#2) | Complete documentation of the evolutionary biology simulation framework | [Environment System](#2.1), [Agent Logic](#2.2), [Simulation Engine](#2.3), [Mutation](#2.4), [DNA Persistence](#2.5) |
| [Evolution Experiments](#3) | Practical guides to running and configuring evolutionary experiments | [Small Worlds](#3.1), [Meta-Evolution](#3.2), [Petri Dish](#3.3), [Interactive](#3.4), [Configuration Testing](#3.5) |
| [Extensions](#4) | Additional materials and behaviors | [Eruption Extension](#4.1) for LAVA/FIRE |
| [Utilities](#5) | Supporting infrastructure shared across Biomaker CA | Array operations, visualization |
| [Neural CA Systems](#6) | Pattern generation, texture synthesis, classification | [Growing CA](#6.1), [Texture CA](#6.2), [MNIST CA](#6.3), [μNCA](#6.4) |
| [Transformer ICL](#7) | In-context learning research | [Token Construction](#7.1), [Non-Linear Regression](#7.2) |
| [Cross-Cutting Concepts](#8) | Patterns used across systems | [JAX Optimization](#8.1), [Video Generation](#8.2), [Training Pools](#8.3) |
| [Getting Started](#9) | Installation and first experiments | Quick start guide with pointers to key notebooks |

**Quick Navigation Tips:**
- For understanding Biomaker CA architecture: Start with [Environment System](#2.1)
- For running evolutionary experiments: Jump to [Evolution Experiments](#3)
- For Neural CA implementations: See [Neural CA Systems](#6)
- For performance optimization patterns: Consult [Cross-Cutting Concepts](#8)

**Sources:** Table of contents JSON structure provided in task description

---

# Page: Biomaker CA System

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

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/env_logic.py](self_organising_systems/biomakerca/env_logic.py)
- [self_organising_systems/biomakerca/environments.py](self_organising_systems/biomakerca/environments.py)

</details>



## Purpose and Scope

The Environment System defines the physical world in which Biomaker CA agents live, including the grid-based spatial representation, material types, physics rules, and environmental dynamics. This system provides the foundational data structures (`Environment`, `EnvConfig`, `EnvTypeDef`) and physics simulation logic (gravity, structural integrity, energy/nutrient flows) that govern how the world behaves.

For information about how agents interact with environments through operations, see [Agent Logic and Behavior](#2.2). For information about the simulation step execution flow, see [Simulation Engine and Step Execution](#2.3).

**Sources:** [self_organising_systems/biomakerca/environments.py:1-22](), [self_organising_systems/biomakerca/env_logic.py:1-28]()

## Core Data Structures

### Environment Namedtuple

The `Environment` namedtuple is the central data structure representing the complete state of the simulated world at any point in time. It consists of three synchronized grids:

```mermaid
graph LR
    Env["Environment<br/>(namedtuple)"]
    TypeGrid["type_grid<br/>(uint32)<br/>[h, w]"]
    StateGrid["state_grid<br/>(float32)<br/>[h, w, env_state_size]"]
    AgentIDGrid["agent_id_grid<br/>(uint32)<br/>[h, w]"]
    
    Env --> TypeGrid
    Env --> StateGrid
    Env --> AgentIDGrid
    
    TypeGrid --> TypeDesc["Material type ID<br/>VOID, AIR, EARTH,<br/>IMMOVABLE, SUN,<br/>AGENT_*"]
    StateGrid --> StateDesc["State channels:<br/>[0]: structural integrity<br/>[1]: age<br/>[2-3]: earth/air nutrients<br/>[4+]: agent internal state"]
    AgentIDGrid --> IDDesc["Unique program ID<br/>for agent cells<br/>(0 for non-agents)"]
```

| Grid | Type | Shape | Purpose |
|------|------|-------|---------|
| `type_grid` | `uint32` | `[h, w]` | Material type at each position |
| `state_grid` | `float32` | `[h, w, env_state_size]` | Internal state data per cell |
| `agent_id_grid` | `uint32` | `[h, w]` | Program identifier for agent cells |

**Sources:** [self_organising_systems/biomakerca/environments.py:36-44](), [self_organising_systems/biomakerca/environments.py:69-77]()

### State Grid Channels

The `state_grid` has a fixed structure for the first four channels, followed by agent-specific state:

```mermaid
graph TD
    StateGrid["state_grid[:, :, :]"]
    
    StateGrid --> Channel0["[0]: STR_IDX<br/>Structural Integrity"]
    StateGrid --> Channel1["[1]: AGE_IDX<br/>Cell Age"]
    StateGrid --> Channel23["[2-3]: EN_ST<br/>Nutrients"]
    StateGrid --> Channel4Plus["[4+]: A_INT_STATE_ST<br/>Agent Internal State"]
    
    Channel23 --> Earth["[2]: Earth nutrients<br/>(EARTH_NUTRIENT_RPOS=0)"]
    Channel23 --> Air["[3]: Air nutrients<br/>(AIR_NUTRIENT_RPOS=1)"]
```

**Hardcoded Constants:**
- `STR_IDX = 0`: Structural integrity value
- `AGE_IDX = 1`: Age value (for aging materials)
- `EN_ST = 2`: Start index for nutrients
- `A_INT_STATE_ST = 4`: Start index for agent internal state
- `EARTH_NUTRIENT_RPOS = 0`: Relative position for earth nutrients
- `AIR_NUTRIENT_RPOS = 1`: Relative position for air nutrients

**Sources:** [self_organising_systems/biomakerca/environments.py:69-82]()

### Helper Functions

The environment provides immutable update functions:

- `update_env_type_grid(env, type_grid)`: Returns new environment with updated type grid
- `update_env_state_grid(env, state_grid)`: Returns new environment with updated state grid
- `update_env_agent_id_grid(env, agent_id_grid)`: Returns new environment with updated agent ID grid

**Sources:** [self_organising_systems/biomakerca/environments.py:56-64]()

## Environment Configuration (EnvConfig)

The `EnvConfig` class defines the physics parameters that govern environment behavior. All costs and caps are specified as 2-element arrays `[earth_nutrient, air_nutrient]`.

```mermaid
graph TD
    EnvConfig["EnvConfig"]
    
    EnvConfig --> Structure["Structural Physics"]
    EnvConfig --> Energy["Energy System"]
    EnvConfig --> Reproduction["Reproduction Rules"]
    EnvConfig --> Limits["Caps and Limits"]
    
    Structure --> StructIntegrityCap["struct_integrity_cap<br/>Default: 200"]
    
    Energy --> AbsorbtionAmounts["absorbtion_amounts<br/>[earth, air]<br/>Default: [0.25, 0.25]"]
    Energy --> DissipationPerStep["dissipation_per_step<br/>[earth, air]<br/>Default: [0.05, 0.05]"]
    
    Reproduction --> SpawnCost["spawn_cost<br/>Default: [0.1, 0.1]"]
    Reproduction --> ReproduceCost["reproduce_cost<br/>Default: [0.5, 0.5]"]
    Reproduction --> SpecializeCost["specialize_cost<br/>Default: [0.02, 0.02]"]
    Reproduction --> ReproduceDistance["reproduce_min_dist: 5<br/>reproduce_max_dist: 15"]
    Reproduction --> ReproducePerStep["n_reproduce_per_step: 2<br/>n_sexual_reproduce_per_step: 2"]
    
    Limits --> NutrientCap["nutrient_cap<br/>For agents<br/>Default: [10, 10]"]
    Limits --> MaterialNutrientCap["material_nutrient_cap<br/>For materials<br/>Default: [10, 10]"]
    Limits --> MaxLifetime["max_lifetime<br/>Default: 1e6"]
    Limits --> SoilUnbalanceLimit["soil_unbalance_limit<br/>Default: 0 (disabled)"]
```

### Key Configuration Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `agent_state_size` | `int` | Size of agent internal state (default: 2) |
| `etd` | `EnvTypeDef` | Type definition for materials and agents |
| `env_state_size` | `int` | Total state size: `4 + agent_state_size` |
| `struct_integrity_cap` | `float` | Maximum structural integrity propagated by IMMOVABLE |
| `absorbtion_amounts` | `array[2]` | Nutrients absorbed per step by specialized agents |
| `dissipation_per_step` | `array[2]` | Nutrients dissipated by agents per step |
| `spawn_cost` | `array[2]` | Cost for exclusive Spawn operation |
| `reproduce_cost` | `array[2]` | Cost for Reproduce operation |
| `specialize_cost` | `array[2]` | Cost for changing specialization |
| `nutrient_cap` | `array[2]` | Maximum nutrients for agents |
| `material_nutrient_cap` | `array[2]` | Maximum nutrients for materials |
| `max_lifetime` | `int` | Maximum age before linear energy loss begins |
| `soil_unbalance_limit` | `float` | Threshold for soil balancing (0 = disabled) |

**Sources:** [self_organising_systems/biomakerca/environments.py:379-496]()

## Environment Type Definitions (EnvTypeDef)

The `EnvTypeDef` abstract base class defines material types and their properties. The `DefaultTypeDef` implementation provides the standard material set.

### Material and Agent Types

```mermaid
graph TD
    EnvTypeDef["EnvTypeDef<br/>(Abstract Base Class)"]
    
    EnvTypeDef --> Types["types (dotdict)<br/>Enum of all cell types"]
    EnvTypeDef --> Properties["Material Properties<br/>(jp.array)"]
    EnvTypeDef --> Colors["type_color_map<br/>Visualization colors"]
    
    Types --> Materials["Materials<br/>(materials_list)"]
    Types --> Agents["Agent Types<br/>(agent_types array)"]
    
    Materials --> M1["VOID: Empty space"]
    Materials --> M2["AIR: Propagates air nutrients"]
    Materials --> M3["EARTH: Propagates earth nutrients"]
    Materials --> M4["IMMOVABLE: Generates structure"]
    Materials --> M5["SUN: Generates air nutrients"]
    Materials --> M6["OUT_OF_BOUNDS: Padding"]
    
    Agents --> A1["AGENT_UNSPECIALIZED"]
    Agents --> A2["AGENT_ROOT: Absorbs earth"]
    Agents --> A3["AGENT_LEAF: Absorbs air"]
    Agents --> A4["AGENT_FLOWER: Asexual reproduction"]
    Agents --> A5["AGENT_FLOWER_SEXUAL: Sexual reproduction"]
    
    Properties --> P1["intangible_mats"]
    Properties --> P2["gravity_mats"]
    Properties --> P3["structural_mats"]
    Properties --> P4["propagate_structure_mats"]
    Properties --> P5["agent_spawnable_mats"]
    Properties --> P6["aging_mats"]
    Properties --> P7["structure_decay_mats"]
    Properties --> P8["propagate_air_nutrients_mats"]
    Properties --> P9["dissipation_rate_per_spec"]
```

### Default Material Properties

| Property | Materials | Purpose |
|----------|-----------|---------|
| `intangible_mats` | VOID, AIR | Can be passed through by gravity |
| `gravity_mats` | EARTH, all agents | Subject to gravity |
| `structural_mats` | All agents | Can resist gravity if structural integrity > 0 |
| `propagate_structure_mats` | EARTH, IMMOVABLE, agents | Propagate structural integrity |
| `agent_spawnable_mats` | VOID, AIR, EARTH | Can be replaced by Spawn operations |
| `aging_mats` | All agents | Age increases each step |
| `propagate_air_nutrients_mats` | AIR | Diffuse air nutrients |

**Structure Decay Values** (per step):
- VOID/AIR/SUN: -1 (not structural)
- EARTH: 1
- IMMOVABLE: 0 (no decay)
- All agents: 5

**Dissipation Rate Modifiers** (multipliers for base dissipation):
- AGENT_UNSPECIALIZED: [0.5, 0.5]
- AGENT_ROOT/LEAF: [1.0, 1.0]
- AGENT_FLOWER/FLOWER_SEXUAL: [1.2, 1.2]

**Sources:** [self_organising_systems/biomakerca/environments.py:112-225](), [self_organising_systems/biomakerca/environments.py:227-305](), [self_organising_systems/biomakerca/environments.py:323-377]()

### Key EnvTypeDef Methods

```mermaid
graph LR
    Methods["EnvTypeDef Methods"]
    
    Methods --> GetSpecIdx["get_agent_specialization_idx()<br/>env_type → spec_idx"]
    Methods --> GetAgentType["get_agent_type_from_spec_idx()<br/>spec_idx → env_type"]
    Methods --> IsAgent["is_agent_fn()<br/>Check if cell is agent"]
    
    GetSpecIdx --> Impl1["spec_idx = env_type - len(materials_list)"]
    GetAgentType --> Impl2["env_type = len(materials_list) + spec_idx"]
    IsAgent --> Impl3["arrayContains(agent_types, env_type)"]
```

**Sources:** [self_organising_systems/biomakerca/environments.py:194-224]()

## Physics Simulation

The Environment System implements several physics subsystems that run each simulation step.

### Gravity

```mermaid
graph TD
    Gravity["env_process_gravity()"]
    
    Gravity --> Scan["Scan from bottom to top<br/>(h-2 to 0)"]
    Scan --> LineGravity["_line_gravity()<br/>per row"]
    
    LineGravity --> Check1["is_gravity_mat?<br/>(EARTH or agent)"]
    LineGravity --> Check2["is_down_intangible?<br/>(VOID or AIR)"]
    LineGravity --> Check3["is_crumbling?<br/>(str_integrity ≤ 0<br/>OR not structural)"]
    
    Check1 --> SwapMask["swap_mask = all checks"]
    Check2 --> SwapMask
    Check3 --> SwapMask
    
    SwapMask --> Swap["Swap current cell<br/>with cell below"]
```

Gravity causes materials in `gravity_mats` to fall if:
1. They are on top of `intangible_mats` (VOID or AIR)
2. Either they are non-structural (e.g., EARTH) OR their structural integrity ≤ 0

**Sources:** [self_organising_systems/biomakerca/env_logic.py:1388-1446]()

### Structural Integrity

```mermaid
graph TD
    StructIntegrity["process_structural_integrity()"]
    
    StructIntegrity --> Immovable["IMMOVABLE cells<br/>Set to struct_integrity_cap"]
    StructIntegrity --> Propagate["propagate_structure_mats<br/>Get max neighbor integrity"]
    
    Propagate --> Decay["Subtract structure_decay_mats[type]"]
    Decay --> Clip["Clip to [0, ∞)"]
    
    Clip --> Update["Update state_grid[:,:,STR_IDX]"]
    
    Note["Recommendation:<br/>Run multiple times per step<br/>via process_structural_integrity_n_times()"]
    
    StructIntegrity -.-> Note
```

**Process:**
1. IMMOVABLE materials generate structural integrity at `struct_integrity_cap`
2. Materials in `propagate_structure_mats` propagate integrity via max-pooling (3×3 neighborhood)
3. Each material subtracts its `structure_decay_mats` value
4. Result is clipped to [0, ∞)

**Sources:** [self_organising_systems/biomakerca/env_logic.py:1449-1507]()

### Energy/Nutrient System

The energy system implements nutrient generation, diffusion, absorption, and dissipation.

```mermaid
graph TD
    Energy["process_energy()"]
    
    Energy --> Gen["1. Nutrient Generation"]
    Energy --> Diff["2. Nutrient Diffusion"]
    Energy --> Absorb["3. Nutrient Absorption"]
    Energy --> Dissip["4. Energy Dissipation"]
    Energy --> Kill["5. Kill Energy-less Agents"]
    
    Gen --> GenEarth["IMMOVABLE → Earth nutrients<br/>(if immutable_creates_nutrients)"]
    Gen --> GenAir["SUN → Air nutrients"]
    
    Diff --> DiffEarth["EARTH cells diffuse<br/>earth nutrients<br/>Rate: 0.1"]
    Diff --> DiffAir["AIR cells diffuse<br/>air nutrients<br/>Rate: 0.1"]
    
    Absorb --> AbsorbEarth["AGENT_ROOT extracts<br/>earth from EARTH neighbors"]
    Absorb --> AbsorbAir["AGENT_LEAF extracts<br/>air from AIR neighbors"]
    Absorb --> Distribute["Distribute proportionally<br/>if multiple agents ask"]
    
    Dissip --> DissipBase["dissipation_per_step *<br/>dissipation_rate_per_spec"]
    Dissip --> DissipAge["Linear loss if age > max_lifetime/2"]
    
    Kill --> KillCheck["Energy == 0 in either channel?"]
    Kill --> Replace["Replace with EARTH/AIR/VOID<br/>based on remaining nutrients"]
```

**Nutrient Generation:**
- IMMOVABLE creates earth nutrients at `material_nutrient_cap[0]` (if `immutable_creates_nutrients`)
- SUN creates air nutrients at `material_nutrient_cap[1]`

**Nutrient Diffusion:**
- EARTH and AIR materials diffuse nutrients to neighbors at 10% per step
- Diffusion uses 3×3 neighborhood convolution

**Nutrient Absorption:**
- AGENT_ROOT can absorb `absorbtion_amounts[0]` earth nutrients per step from EARTH neighbors
- AGENT_LEAF can absorb `absorbtion_amounts[1]` air nutrients per step from AIR neighbors
- If multiple agents request from the same cell, nutrients are distributed proportionally

**Energy Dissipation:**
- Base dissipation: `dissipation_per_step * dissipation_rate_per_spec[specialization]`
- Aging penalty: Linear energy loss from age `max_lifetime/2` to `max_lifetime` (reaches 100% loss at max age)

**Death:**
- Agents with 0 energy in any nutrient channel die
- Converted to EARTH (if air nutrients remain), AIR (if earth nutrients remain), or VOID (if both depleted)

**Sources:** [self_organising_systems/biomakerca/env_logic.py:1519-1684]()

### Aging

```mermaid
graph LR
    Aging["env_increase_age()"]
    
    Aging --> Check["is_aging_mat?"]
    Check --> Increment["age += 1<br/>for aging materials"]
    
    Note["Aging materials:<br/>All agent types"]
    Check -.-> Note
```

Increments the age channel (`state_grid[:,:,AGE_IDX]`) by 1 for all materials in `aging_mats` (all agent types).

**Sources:** [self_organising_systems/biomakerca/env_logic.py:1687-1694]()

### Soil Balancing

```mermaid
graph TD
    Balance["balance_soil()"]
    
    Balance --> FindBoundary["Find earth/air boundary<br/>per column"]
    Balance --> CheckHigh["Boundary too high?<br/>(> h * (1 - unbalance_limit))"]
    Balance --> CheckLow["Boundary too low?<br/>(< h * unbalance_limit)"]
    
    CheckHigh --> CreateEarth["Convert AIR → EARTH<br/>at boundary<br/>(5% probability)"]
    CheckLow --> CreateAir["Convert EARTH → AIR<br/>below boundary<br/>(5% probability)"]
```

Maintains soil balance when `soil_unbalance_limit > 0`:
- Finds the boundary between (EARTH|IMMOVABLE) and (AIR|SUN) in each column
- If boundary is too high (> `h * (1 - soil_unbalance_limit)`), converts AIR to EARTH with 5% probability
- If boundary is too low (< `h * soil_unbalance_limit`), converts EARTH to AIR with 5% probability

**Sources:** [self_organising_systems/biomakerca/env_logic.py:1696-1776]()

## Environment Creation and Manipulation

### Core Creation Functions

```mermaid
graph TD
    Creation["Environment Creation"]
    
    Creation --> Empty["create_enviroment_filled_with_type()"]
    Creation --> Default["create_default_environment()"]
    Creation --> MultiSeed["create_multiseed_environment()"]
    
    Default --> DefaultStructure["Top: SUN row<br/>Middle: AIR<br/>Bottom half: EARTH<br/>Bottom: IMMOVABLE row"]
    Default --> InitNutrients["Initialize nutrients:<br/>init_nutrient_perc * material_nutrient_cap"]
    
    MultiSeed --> PlaceSeedLoop["Place seeds at intervals:<br/>place_seed() every<br/>place_every columns"]
```

**Functions:**

| Function | Purpose |
|----------|---------|
| `make_empty_grid_type(config)` | Create empty type grid `[w, h]` |
| `make_empty_grid_state(config)` | Create empty state grid `[w, h, env_state_size]` |
| `make_empty_grid_agent_id(config)` | Create empty agent ID grid `[w, h]` |
| `create_enviroment_filled_with_type(config, h, w, env_type)` | Create environment filled with single type |
| `create_default_environment(config, h, w, with_earth, init_nutrient_perc)` | Create standard environment with layers |
| `create_multiseed_environment(h, w, config, with_earth, init_nutrient_perc, place_every)` | Create environment with multiple seeds |

**Sources:** [self_organising_systems/biomakerca/environments.py:47-64](), [self_organising_systems/biomakerca/environments.py:593-637]()

### Placing Seeds

```mermaid
graph TD
    PlaceSeed["place_seed()"]
    
    PlaceSeed --> FindRow["Find fertile soil:<br/>EARTH with AIR above"]
    PlaceSeed --> Calculate["Calculate init nutrients:<br/>dissipation_per_step * 4 +<br/>specialize_cost"]
    PlaceSeed --> Place["Place 2 AGENT_UNSPECIALIZED cells:<br/>[row] = leaf<br/>[row+1] = root"]
    PlaceSeed --> SetState["Set nutrients and agent_id"]
```

The `place_seed()` function creates a two-cell seed (unspecialized agents):
1. Finds fertile soil: EARTH cell with AIR above it (or uses `row_optional`)
2. Calculates initial nutrients (default: `dissipation_per_step * 4 + specialize_cost`)
3. Places two `AGENT_UNSPECIALIZED` cells vertically
4. Sets their nutrients and `agent_id`

**Sources:** [self_organising_systems/biomakerca/environments.py:515-572]()

### Pre-configured Environments

The `get_env_and_config(ec_id, width_type, h, etd)` function provides pre-configured environment and config pairs:

```mermaid
graph TD
    GetEnv["get_env_and_config()"]
    
    GetEnv --> Persistence["'persistence'<br/>Long lifetime (10000)<br/>Expensive ops<br/>Low dissipation (0.01)"]
    GetEnv --> Pestilence["'pestilence'<br/>Short lifetime (300)<br/>Expensive ops<br/>Low dissipation (0.01)"]
    GetEnv --> Collaboration["'collaboration'<br/>No aging (1e8)<br/>High dissipation (0.05)<br/>High struct cap (300)"]
    GetEnv --> Sideways["'sideways'<br/>Nutrients only on sides<br/>SUN on top-left<br/>IMMOVABLE on bottom-right<br/>High struct cap (400)"]
```

**Width Types:**
- `'wide'`: `w = 4 * h` (default, for long timelines)
- `'landscape'`: `w = 1.778 * h` (16:9 ratio)
- `'square'`: `w = h` (1:1 ratio)
- `'petri'`: `w = h // 2` (1:2 ratio)

**Environment ID Configurations:**

| ec_id | max_lifetime | spawn_cost | reproduce_cost | dissipation | Special Features |
|-------|-------------|------------|----------------|-------------|------------------|
| `persistence` | 10000 | [0.75, 0.75] | [1.0, 1.0] | [0.01, 0.01] | Standard configuration |
| `pestilence` | 300 | [0.75, 0.75] | [1.0, 1.0] | [0.01, 0.01] | Short-lived agents |
| `collaboration` | 1e8 | [0.25, 0.25] | [1.0, 1.0] | [0.05, 0.05] | No aging, high structure cap (300) |
| `sideways` | 10000 | [0.75, 0.75] | [1.0, 1.0] | [0.01, 0.01] | Nutrients only on sides, high structure cap (400) |

**Sources:** [self_organising_systems/biomakerca/environments.py:639-792]()

### Utility Functions

```mermaid
graph LR
    Utils["Utility Functions"]
    
    Utils --> SetNutrients["set_nutrients_to_materials()<br/>Set EARTH/AIR nutrient values"]
    Utils --> AddAgent["add_agent_to_env()<br/>Add single agent at position"]
    Utils --> Slice["slice_environment_from_center()<br/>Extract vertical slice"]
```

**Functions:**

| Function | Purpose |
|----------|---------|
| `set_nutrients_to_materials(env, etd, earth_nut_val, air_nut_val)` | Set nutrient values for all EARTH and AIR cells |
| `add_agent_to_env(env, x, y, init_nutrients, aid, init_spec)` | Add a single agent at specific position |
| `slice_environment_from_center(env, new_w)` | Extract vertical slice centered on original center |
| `infer_width(h, width_type)` | Convert width_type string to integer width |

**Sources:** [self_organising_systems/biomakerca/environments.py:507-572](), [self_organising_systems/biomakerca/environments.py:575-591](), [self_organising_systems/biomakerca/environments.py:795-808]()

## Perception System

Agents and materials perceive their local neighborhood through the `PerceivedData` structure:

```mermaid
graph TD
    Perceive["perceive_neighbors()"]
    
    Perceive --> Conv["3x3 convolution patches<br/>on all grids"]
    
    Conv --> NeighType["neigh_type: [h, w, 9]<br/>Type of each neighbor"]
    Conv --> NeighState["neigh_state: [h, w, 9, env_state_size]<br/>State of each neighbor"]
    Conv --> NeighID["neigh_id: [h, w, 9]<br/>Agent ID of each neighbor"]
    
    NeighType --> Padding["OUT_OF_BOUNDS padding<br/>for type_grid edges"]
    NeighState --> Same["SAME padding<br/>for state_grid"]
    NeighID --> Same2["SAME padding<br/>for agent_id_grid"]
```

**PerceivedData Structure:**
- `neigh_type`: [h, w, 9] array of neighbor types (with OUT_OF_BOUNDS for edges)
- `neigh_state`: [h, w, 9, env_state_size] array of neighbor states
- `neigh_id`: [h, w, 9] array of neighbor agent IDs

**Neighbor Indexing (3×3 grid):**
```
0 1 2
3 4 5
6 7 8
```
Index 4 is the center cell (self).

**Sources:** [self_organising_systems/biomakerca/env_logic.py:181-227]()

## Visualization

### Image Generation

```mermaid
graph TD
    Visualize["grab_image_from_env()"]
    
    Visualize --> MapType["Map types to base colors<br/>from type_color_map"]
    Visualize --> ModEarth["Modify EARTH color<br/>by nutrient level (0.3-1.0)"]
    Visualize --> ModAir["Modify AIR color<br/>by nutrient level (0.3-1.0)"]
    Visualize --> ColorID["Optionally blend agent colors<br/>with unique per-ID hue"]
    Visualize --> DecayAge["Decay agent colors<br/>by age (0.3-1.0)"]
    
    ColorID --> HSL["HSL color from agent_id:<br/>hue = (id * 41 / 137) % 1.0<br/>saturation = 0.5<br/>lightness = 0.5"]
```

**Function:** `grab_image_from_env(env, config, color_by_id=True, id_color_intensity=0.15)`

**Coloring Logic:**
1. Base color from `type_color_map[type]`
2. EARTH/AIR: Color intensity scales with nutrient level (30%-100%)
3. Agents (if `color_by_id=True`): Blend with unique hue based on `agent_id`
   - Hue: `(agent_id * 41 / 137) % 1.0`
   - Blend factor: `id_color_intensity` (default 15%)
4. Agents: Color fades with age (30%-100% based on `age / max_lifetime`)

**Output:** RGB image as float array in [0, 1] range

**Sources:** [self_organising_systems/biomakerca/environments.py:810-888]()

### Helper Functions

```mermaid
graph LR
    Helpers["Color Helper Functions"]
    
    Helpers --> HSLtoRGB["hsl_to_rgb(h, s, l)<br/>Convert HSL to RGB"]
    Helpers --> HueToRGB["hue_to_rgb(p, q, t)<br/>HSL component conversion"]
```

**Sources:** [self_organising_systems/biomakerca/environments.py:812-836]()

## Integration with Other Systems

```mermaid
graph TD
    EnvSystem["Environment System<br/>(environments.py, env_logic.py)"]
    
    EnvSystem --> AgentLogic["Agent Logic System<br/>agent_logic.py"]
    EnvSystem --> StepMaker["Simulation Engine<br/>step_maker.py"]
    EnvSystem --> Mutators["Mutation System<br/>mutators.py"]
    
    AgentLogic --> OpInterfaces["Provides: ExclusiveInterface<br/>ParallelInterface<br/>ReproduceInterface"]
    StepMaker --> StepEnv["Uses: env_perform_*_update()<br/>env_process_gravity()<br/>process_energy()"]
    Mutators --> DNA["Uses: EnvConfig, EnvTypeDef<br/>for DNA adaptation"]
    
    EnvSystem -.->|"Data structures"| Data["Environment<br/>EnvConfig<br/>EnvTypeDef"]
    EnvSystem -.->|"Physics"| Physics["Gravity<br/>Structure<br/>Energy<br/>Aging"]
    EnvSystem -.->|"Operations"| Ops["ExclusiveOp<br/>ParallelOp<br/>ReproduceOp"]
```

The Environment System provides:
- **To Agent Logic:** `PerceivedData` for agent decision-making; interface conversion functions
- **To Simulation Engine:** Physics functions (`env_process_gravity`, `process_energy`, etc.)
- **To Mutation System:** `EnvConfig` and `EnvTypeDef` for DNA adaptation across environments

**Sources:** [self_organising_systems/biomakerca/environments.py:1-889](), [self_organising_systems/biomakerca/env_logic.py:1-1776]()

---

# Page: Agent Logic and Behavior

# Agent Logic and Behavior

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/agent_logic.py](self_organising_systems/biomakerca/agent_logic.py)
- [self_organising_systems/biomakerca/mutators.py](self_organising_systems/biomakerca/mutators.py)
- [self_organising_systems/biomakerca/step_maker.py](self_organising_systems/biomakerca/step_maker.py)

</details>



## Purpose and Scope

This document describes the agent decision-making system in the Biomaker CA framework. It covers the `AgentLogic` interface, the `BasicAgentLogic` implementation, how agents perceive their local environment, and how they make decisions about energy distribution, spawning, specialization, and reproduction. For information about the environment structure and physics that agents operate within, see [Environment System](#2.1). For details on how agent logic integrates into the simulation step, see [Simulation Engine and Step Execution](#2.3). For information about how agent programs mutate during reproduction, see [Mutation and Evolution](#2.4).

---

## AgentLogic Interface

The `AgentLogic` abstract class [agent_logic.py:38-107]() defines the interface that all agent decision-making systems must implement. This interface separates agent intelligence from the simulation engine, enabling different agent architectures to be plugged into the same environment.

```mermaid
graph TD
    subgraph "AgentLogic Interface"
        AL["AgentLogic<br/>(Abstract Base Class)"]
        
        INIT["initialize(key)<br/>→ AgentProgramType"]
        SPLIT["split_params_f(params)<br/>→ (par, excl, repr)"]
        PARF["par_f(key, perc, params)<br/>→ ParallelInterface"]
        EXCLF["excl_f(key, perc, params)<br/>→ ExclusiveInterface"]
        REPRF["repr_f(key, perc, params)<br/>→ ReproduceInterface"]
        GETSEX["get_sex(params)<br/>→ int32"]
        
        AL --> INIT
        AL --> SPLIT
        AL --> PARF
        AL --> EXCLF
        AL --> REPRF
        AL --> GETSEX
    end
    
    subgraph "Implementation"
        BAL["BasicAgentLogic"]
    end
    
    AL -.->|"implements"| BAL
```

**Required Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `initialize(key)` | Generate initial agent program parameters | One-dimensional array of floats |
| `split_params_f(params)` | Split program into parallel, exclusive, and reproduce parameters | Tuple of three parameter arrays |
| `par_f(key, perc, params)` | Compute parallel operations (energy sharing, state updates, specialization) | `ParallelInterface` |
| `excl_f(key, perc, params)` | Compute exclusive operations (spawning new cells) | `ExclusiveInterface` |
| `repr_f(key, perc, params)` | Compute reproduction operations (creating offspring) | `ReproduceInterface` |
| `get_sex(params)` | Extract sex identifier for sexual reproduction | Integer (0 or 1) |

Sources: [agent_logic.py:38-107]()

---

## Agent Perception

Agents perceive their local 3×3 neighborhood through a `PerceivedData` tuple containing three arrays [agent_logic.py:638-642]():

```mermaid
graph LR
    subgraph "3x3 Neighborhood Grid"
        G0["(0,0)<br/>top-left"]
        G1["(1,0)<br/>top"]
        G2["(2,0)<br/>top-right"]
        G3["(0,1)<br/>left"]
        G4["(1,1)<br/>SELF"]
        G5["(2,1)<br/>right"]
        G6["(0,2)<br/>bottom-left"]
        G7["(1,2)<br/>bottom"]
        G8["(2,2)<br/>bottom-right"]
    end
    
    subgraph "PerceivedData Structure"
        NT["neigh_type[9]<br/>Cell type IDs"]
        NS["neigh_state[9, env_state_size]<br/>Energy, structural integrity, etc."]
        NID["neigh_id[9]<br/>Agent IDs"]
    end
    
    G4 -.->|"Index 4<br/>always self"| NT
    G4 -.->|"Index 4<br/>always self"| NS
    G4 -.->|"Index 4<br/>always self"| NID
```

**Perception Components:**

1. **`neigh_type`** [agent_logic.py:641](): Array of 9 cell type identifiers (e.g., `EARTH`, `AIR`, `AGENT_ROOT`, `AGENT_LEAF`)
2. **`neigh_state`** [agent_logic.py:639](): Array of shape `[9, env_state_size]` containing:
   - Energy levels (earth nutrient, air nutrient)
   - Structural integrity
   - Agent internal state (if applicable)
   - Age
3. **`neigh_id`** [agent_logic.py:642](): Array of 9 agent IDs for identifying which organism each cell belongs to

The center cell (index 4) always represents the agent itself [agent_logic.py:640]().

Sources: [agent_logic.py:28-33](), [agent_logic.py:638-642]()

---

## Agent Operations

Agents perform three types of operations during each simulation step, executed in a specific order:

```mermaid
graph TD
    START["Simulation Step Start"]
    
    subgraph "1. Parallel Operations"
        PAR["par_f executed for all agents"]
        DENERGY["denergy_neigh:<br/>Energy distribution to neighbors"]
        DSTATE["dstate:<br/>Internal state updates"]
        SPEC["new_spec_logit:<br/>Specialization changes"]
    end
    
    subgraph "2. Exclusive Operations"
        EXCL["excl_f executed for competing agents"]
        SPAWN["Spawn new cells<br/>(one winner per location)"]
    end
    
    subgraph "3. Reproduce Operations"
        REPR["repr_f executed for flowers"]
        ASEX["Asexual reproduction<br/>(create seed)"]
        SEX["Sexual reproduction<br/>(combine two flowers)"]
    end
    
    START --> PAR
    PAR --> DENERGY
    PAR --> DSTATE
    PAR --> SPEC
    DENERGY --> EXCL
    DSTATE --> EXCL
    SPEC --> EXCL
    EXCL --> SPAWN
    SPAWN --> REPR
    REPR --> ASEX
    REPR --> SEX
```

| Operation Type | Execution | Purpose |
|----------------|-----------|---------|
| **Parallel** | All agents simultaneously | Energy sharing, internal state updates, specialization changes |
| **Exclusive** | Competition resolved per location | Spawning new cells into empty neighbors |
| **Reproduce** | Flowers only | Creating offspring organisms with mutation |

Sources: [agent_logic.py:64-95](), [step_maker.py:176-189]()

---

## BasicAgentLogic Implementation

`BasicAgentLogic` is the primary implementation of the `AgentLogic` interface [agent_logic.py:119-799](). It uses neural networks to process perceptual inputs and make decisions.

### Configuration Modes

`BasicAgentLogic` has two operational modes controlled by the `minimal_net` parameter:

| Mode | Parameters | Description |
|------|------------|-------------|
| **Minimal Network** (`minimal_net=True`) | Low hundreds | Simple hand-coded rules, deterministic behavior |
| **Full Network** (`minimal_net=False`) | Low tens of thousands | Neural networks with learnable residuals on top of minimal rules |

When `minimal_net=False`, the agent uses the minimal network's outputs as a baseline and adds learned residuals computed by 2-layer neural networks [agent_logic.py:132-134]().

Sources: [agent_logic.py:119-172]()

### Constructor Parameters

```python
BasicAgentLogic(
    config: EnvConfig,
    perceive_ids=True,           # Whether agents perceive and respect agent IDs
    minimal_net=False,           # Use simple rules vs. neural networks
    make_asexual_flowers_likely=True,   # Initialize for asexual reproduction
    make_sexual_flowers_likely=True,    # Initialize for sexual reproduction
    sex_sensitivity=1000.0,      # Sensitivity for sex detection
    init_noise=None              # Noise level for weight initialization
)
```

Sources: [agent_logic.py:144-172]()

---

## Parallel Operations (par_f)

The `par_f` method returns a `ParallelInterface` containing three outputs [agent_logic.py:623-664]():

```mermaid
graph TD
    subgraph "Inputs"
        PERC["PerceivedData<br/>(neigh_type, neigh_state, neigh_id)"]
        PARAMS["par_params<br/>(dsm, nsl, denm params)"]
    end
    
    subgraph "Processing"
        NORM["normalize_state()<br/>Scale energy and structural integrity"]
        AVG["get_avg_neigh_types()<br/>One-hot average of 8 neighbors"]
        SPEC["Get specialization index<br/>from self type"]
    end
    
    subgraph "Sub-Networks"
        DSM["dsm_f()<br/>Internal State Update"]
        NSL["nsl_f()<br/>Specialization Logits"]
        DENM["denm_f()<br/>Energy Distribution"]
    end
    
    subgraph "Outputs"
        OUT["ParallelInterface"]
        DSTATE["dstate:<br/>Change to internal state"]
        NEWSPEC["new_spec_logit:<br/>Logits for new specialization"]
        DENERGY["denergy_neigh[9,2]:<br/>Energy to give each neighbor"]
    end
    
    PERC --> NORM
    PARAMS --> DSM
    PARAMS --> NSL
    PARAMS --> DENM
    NORM --> DSM
    NORM --> NSL
    NORM --> DENM
    AVG --> DSM
    AVG --> NSL
    SPEC --> DSM
    SPEC --> NSL
    SPEC --> DENM
    
    DSM --> DSTATE
    NSL --> NEWSPEC
    DENM --> DENERGY
    
    DSTATE --> OUT
    NEWSPEC --> OUT
    DENERGY --> OUT
```

Sources: [agent_logic.py:623-664]()

### Internal State Update (dsm_f)

Controls changes to the agent's internal state vector [agent_logic.py:269-280]().

**Minimal Network**: Always returns zero (no internal state modification) [agent_logic.py:270-271]().

**Full Network**: 2-layer neural network with architecture:
- **Input**: `[n_types + env_state_size]` - average neighbor types concatenated with self state
- **Hidden**: 32 units with ReLU activation
- **Output**: `[agent_state_size]` - state delta clipped to prevent explosion [agent_logic.py:277-279]()

Sources: [agent_logic.py:245-280]()

### Specialization Change (nsl_f)

Determines logits for changing cell specialization (e.g., from `AGENT_UNSPECIALIZED` to `AGENT_ROOT` or `AGENT_LEAF`) [agent_logic.py:364-376]().

**Hand-coded Rules** [agent_logic.py:291-342]():
- Earth contact encourages `AGENT_ROOT` specialization
- Air contact encourages `AGENT_LEAF` specialization
- Leaf + air presence encourages flower formation
- Flowers never change specialization

**Full Network Addition**: Adds learned residuals from a 2-layer network [agent_logic.py:372-376]():
- **Input**: `[n_types + env_state_size]`
- **Hidden**: 32 units
- **Output**: `[n_spec]` logits added to hand-coded baseline

Sources: [agent_logic.py:282-376]()

### Energy Distribution (denm_f)

Computes how much energy to distribute to each of the 9 neighbors [agent_logic.py:430-489]().

```mermaid
graph TD
    subgraph "Energy Distribution Logic"
        KEEP["keep_en:<br/>Reserve energy for survival<br/>dissipation + spawn costs"]
        AVAIL["Available energy:<br/>(self_en - keep_en).clip(0)"]
        LOGITS["Compute logits<br/>for each neighbor"]
        FILTER1["Filter out<br/>non-agent neighbors"]
        FILTER2["Filter out<br/>different agent IDs<br/>(if perceive_ids=True)"]
        PERC["Convert to percentages<br/>(normalize logits)"]
        DIST["Multiply by available energy"]
    end
    
    KEEP --> AVAIL
    AVAIL --> DIST
    LOGITS --> FILTER1
    FILTER1 --> FILTER2
    FILTER2 --> PERC
    PERC --> DIST
```

**Hand-coded Distribution** [agent_logic.py:401-406]():
- Roots: Give earth nutrient downward and sideways
- Leaves: Give air nutrient upward and sideways
- Don't give energy to non-agent cells
- If `perceive_ids=True`, only share energy with same organism [agent_logic.py:484-487]()

**Full Network Addition**: Computes individual logits for each neighbor based on their state and specialization [agent_logic.py:459-466]().

Sources: [agent_logic.py:378-489]()

---

## Exclusive Operations (excl_f)

The `excl_f` method handles spawning new cells into adjacent empty locations [agent_logic.py:666-775]().

```mermaid
graph TD
    subgraph "Spawn Decision"
        CHECK1["Check energy ><br/>min_en_for_spawn"]
        CHECK2["Check neighbor density<br/>via sigmoid probability"]
        CHECK3["Random roll<br/>gumbel-max sampling"]
        MASK["sp_m: Spawn mask<br/>(0 or 1)"]
    end
    
    subgraph "Spawn Details"
        IDX["sp_idx:<br/>Target neighbor index (0-8)"]
        ENPERC["en_perc:<br/>Energy % to give child (0.5)"]
        CHILD["child_state:<br/>Initial internal state"]
        DSELF["dstate_self:<br/>Self state change"]
    end
    
    subgraph "Output"
        EXCL["ExclusiveInterface"]
    end
    
    CHECK1 --> MASK
    CHECK2 --> MASK
    CHECK3 --> IDX
    MASK --> EXCL
    IDX --> EXCL
    ENPERC --> EXCL
    CHILD --> EXCL
    DSELF --> EXCL
```

### Spawn Conditions

Spawning requires [agent_logic.py:705-719]():

1. **Sufficient Energy**: Normalized energy ≥ `min_en_for_spawn` (defaults to ~dissipation×4 + spawn_cost + specialize_cost×2)
2. **Low Neighbor Density**: Sigmoid probability based on number of agent neighbors (encourages growth, not overcrowding)
3. **Empty Target**: Target location must not already contain an agent

### Spawn Target Selection

The target neighbor is selected via **Gumbel-max sampling** over 9 logits [agent_logic.py:757-759]():

**Hand-coded Logits** [agent_logic.py:513-530]():
- Unspecialized cells: Spawn anywhere except self
- Roots: Prefer downward directions
- Leaves: Prefer upward directions
- Flowers: Spawn anywhere (for seed dispersal)

**Full Network Addition**: Adds directional awareness via `dx, dy` state gradients [agent_logic.py:735-747]().

Sources: [agent_logic.py:491-775]()

---

## Reproduction Operations (repr_f)

The `repr_f` method determines whether a flower should reproduce [agent_logic.py:777-798]().

```mermaid
graph TD
    TYPE{"Cell Type?"}
    ASEX["AGENT_FLOWER<br/>(Asexual)"]
    SEX["AGENT_FLOWER_SEXUAL<br/>(Sexual)"]
    OTHER["Other"]
    
    CHECKA["Energy ><br/>min_repr_en?"]
    CHECKS["Energy ><br/>min_repr_en_sex?"]
    
    YESA["Return logit > 0"]
    YESS["Return logit > 0"]
    NO["Return logit = 0"]
    
    TYPE --> ASEX
    TYPE --> SEX
    TYPE --> OTHER
    ASEX --> CHECKA
    SEX --> CHECKS
    OTHER --> NO
    CHECKA -->|Yes| YESA
    CHECKA -->|No| NO
    CHECKS -->|Yes| YESS
    CHECKS -->|No| NO
```

**Energy Requirements** [agent_logic.py:569-574]():
- **Asexual**: `min_repr_en` = reproduce_cost + dissipation×4 + specialize_cost×2
- **Sexual**: `min_repr_en_sex` = `min_repr_en / 2` (energy is combined from two parents)

**Output**: `ReproduceInterface` with a single logit value:
- `> 0`: Reproduction triggered
- `≤ 0`: No reproduction

Sources: [agent_logic.py:560-798]()

---

## Neural Network Architecture

When `minimal_net=False`, `BasicAgentLogic` uses multiple 2-layer neural networks, one set per agent specialization type:

```mermaid
graph TD
    subgraph "Network Architecture (per specialization)"
        IN["Input Layer<br/>(varies by operation)"]
        H1["Hidden Layer<br/>32 units<br/>ReLU activation"]
        OUT["Output Layer<br/>(varies by operation)"]
        
        IN -->|"W0[n_spec, in, 32]<br/>+ b0[n_spec, 32]"| H1
        H1 -->|"W1[n_spec, 32, out]<br/>+ b1[n_spec, out]"| OUT
    end
    
    subgraph "Parameter Structure"
        W0["dw0: glorot_normal init"]
        B0["db0: zeros"]
        W1["dw1: zeros or init_noise"]
        B1["db1: zeros"]
    end
    
    W0 --> IN
    B0 --> IN
    W1 --> H1
    B1 --> H1
```

### Network Specifications by Operation

| Operation | Input Dimension | Output Dimension |
|-----------|-----------------|------------------|
| **dsm_f** (state update) | `n_types + env_state_size` | `agent_state_size` |
| **nsl_f** (specialization) | `n_types + env_state_size` | `n_spec` |
| **denm_f** (energy, per neighbor) | `n_spec + 2×env_state_size` | 2 (earth, air nutrients) |
| **excl_f** (spawn) | `n_types + 3×env_state_size` | `9 + 2×agent_state_size` |

**Weight Initialization** [agent_logic.py:240-243]():
- **First layer** (`dw0`): Glorot normal initialization
- **Second layer** (`dw1`): 
  - If `init_noise=None`: Zeros (outputs match minimal network exactly)
  - If `init_noise` specified: Glorot normal × `init_noise` (learned behavior from start)

Sources: [agent_logic.py:245-558]()

---

## Parameter Structure and Initialization

Agent programs are stored as flat 1D arrays and split into functional components:

```mermaid
graph LR
    subgraph "Full Program Structure"
        PROG["programs[agent_id]"]
        
        PAR["Parallel Params<br/>(dsm + nsl + denm)"]
        EXCL["Exclusive Params<br/>(spawn logic)"]
        REPR["Reproduce Params<br/>(min energy + sex)"]
        
        PROG --> PAR
        PROG --> EXCL
        PROG --> REPR
    end
    
    subgraph "Parallel Breakdown"
        DSM["dsm_params<br/>(state update network)"]
        NSL["nsl_params<br/>(specialization network)"]
        DENM["denm_params<br/>(energy distribution)"]
        
        PAR --> DSM
        PAR --> NSL
        PAR --> DENM
    end
```

### Parameter Counts

Typical parameter counts for `BasicAgentLogic` [agent_logic.py:176-218]():

**Minimal Network** (`minimal_net=True`):
- dsm: 0 parameters
- nsl: ~hundreds
- denm: ~hundreds
- excl: ~hundreds
- repr: ~3
- **Total**: Low hundreds

**Full Network** (`minimal_net=False`):
- dsm: Thousands (2-layer network per specialization)
- nsl: Thousands (hand-coded + 2-layer network)
- denm: Thousands (hand-coded + per-neighbor network)
- excl: Thousands (hand-coded + 2-layer network)
- repr: ~3
- **Total**: Low tens of thousands

### Initialization Method

The `initialize` method creates initial parameters [agent_logic.py:586-600]():

1. Initialize each sub-component separately (dsm, nsl, denm, excl, repr)
2. Flatten all parameter trees to 1D arrays
3. Concatenate into single program vector
4. Return flat array ready for use or mutation

Sources: [agent_logic.py:176-218](), [agent_logic.py:586-600]()

---

## Sex Determination

Agent sex is encoded in the reproduction parameters [agent_logic.py:577-578]():

```python
sex_p = (0.5 + sex_male) / sex_sensitivity  # Stored in program
sex = floor(sex_p * sex_sensitivity)  # Extracted sex (0 or 1)
```

The `sex_sensitivity` parameter (default 1000.0) allows sex to be detected even after mutations perturb `sex_p` [agent_logic.py:141]().

**Usage**: During sexual reproduction, only agents with different sex values can mate [step_maker.py:66]().

Sources: [agent_logic.py:567-584]()

---

## DNA Adaptation Across Environments

The `adapt_dna_to_different_basic_logic` function enables transferring evolved agent programs between environments with different configurations [agent_logic.py:801-896]():

```mermaid
graph TD
    subgraph "DNA Adaptation Process"
        OLD["Old DNA<br/>(trained in env A)"]
        SPLIT["Split into<br/>(par, excl, repr)"]
        
        subgraph "Parallel Adaptation"
            DSM_OLD["dsm params"]
            NSL_OLD["nsl params"]
            DENM_OLD["denm params (unchanged)"]
            
            DSM_NEW["Add material connections<br/>w/ zero weights"]
            NSL_NEW["Add material connections<br/>w/ zero weights"]
        end
        
        subgraph "Exclusive Adaptation"
            EXCL_OLD["excl params"]
            EXCL_NEW["Add material connections<br/>w/ zero weights"]
        end
        
        REPR_UNCHANGED["repr params<br/>(unchanged)"]
        
        REJOIN["Concatenate all<br/>back to 1D array"]
        NEW["New DNA<br/>(compatible with env B)"]
    end
    
    OLD --> SPLIT
    SPLIT --> DSM_OLD
    SPLIT --> NSL_OLD
    SPLIT --> DENM_OLD
    SPLIT --> EXCL_OLD
    SPLIT --> REPR_UNCHANGED
    
    DSM_OLD --> DSM_NEW
    NSL_OLD --> NSL_NEW
    
    DSM_NEW --> REJOIN
    NSL_NEW --> REJOIN
    DENM_OLD --> REJOIN
    EXCL_NEW --> REJOIN
    REPR_UNCHANGED --> REJOIN
    
    REJOIN --> NEW
```

**Current Implementation** [agent_logic.py:813-835]():
- Supports adding new material types (e.g., `LAVA`, `FIRE`)
- Adds zero-weight connections for new materials in network inputs
- Preserves existing agent specialization and state dimensions
- Does not yet support removing materials or changing dimensions

**Use Case**: Evolve agents in a simple environment, then test them in environments with additional hazards (e.g., eruption extension) [agent_logic.py:803-808]().

Sources: [agent_logic.py:801-896]()

---

## Integration with Simulation

Agent logic integrates into the simulation through `step_env` [step_maker.py:56-194]():

```mermaid
graph TD
    START["step_env called"]
    
    SPLIT["agent_logic.split_params_f(programs)<br/>→ (par_programs, excl_programs, repr_programs)"]
    
    REPR["Reproduction Phase<br/>agent_logic.repr_f called<br/>for each flower"]
    
    PAR["Parallel Phase<br/>agent_logic.par_f called<br/>for each agent"]
    
    EXCL["Exclusive Phase<br/>agent_logic.excl_f called<br/>for competing agents"]
    
    START --> SPLIT
    SPLIT --> REPR
    REPR --> PAR
    PAR --> EXCL
```

The simulation engine:
1. Splits programs using `split_params_f` [step_maker.py:135-136]()
2. Calls `repr_f` for reproduction operations [step_maker.py:149-173]()
3. Calls `par_f` for parallel operations [step_maker.py:177-178]()
4. Calls `excl_f` for exclusive operations [step_maker.py:185-186]()

Sources: [step_maker.py:56-194]()

---

# Page: Simulation Engine and Step Execution

# Simulation Engine and Step Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/agent_logic.py](self_organising_systems/biomakerca/agent_logic.py)
- [self_organising_systems/biomakerca/env_logic.py](self_organising_systems/biomakerca/env_logic.py)
- [self_organising_systems/biomakerca/environments.py](self_organising_systems/biomakerca/environments.py)
- [self_organising_systems/biomakerca/mutators.py](self_organising_systems/biomakerca/mutators.py)
- [self_organising_systems/biomakerca/step_maker.py](self_organising_systems/biomakerca/step_maker.py)

</details>



This page documents the core simulation engine of the Biomaker CA system, specifically the `step_env` function and how simulation steps are executed. For information about the environment structure and physics parameters, see [Environment System](#2.1). For details about agent decision-making, see [Agent Logic and Behavior](#2.2). For reproduction with mutation mechanisms, see [Mutation and Evolution](#2.4).

## Purpose and Scope

The simulation engine orchestrates all operations in the Biomaker CA system during each time step. It integrates environment physics (gravity, structural integrity, energy), material behaviors (air spreading, earth falling), and agent operations (spawning, energy transfer, specialization, reproduction). The engine executes these operations in a specific order to maintain consistent physics and resolve conflicts between competing actions.

Sources: [self_organising_systems/biomakerca/step_maker.py:1-194]()

## The step_env Function

The primary entry point for simulation execution is `step_env` in `step_maker.py`. This function is JIT-compiled for performance and accepts multiple configuration options to control simulation behavior.

**Key Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `key` | KeyType | JAX random number generator |
| `env` | Environment | Current environment state (type_grid, state_grid, agent_id_grid) |
| `config` | EnvConfig | Physics parameters and environment configuration |
| `agent_logic` | AgentLogic | Agent decision-making architecture |
| `programs` | AgentProgramType | Agent neural network parameters (one per agent_id) |
| `excl_fs` | Iterable | Material exclusive operations (defaults to air/earth logic) |
| `do_reproduction` | bool | Enable/disable reproduction |
| `mutate_programs` | bool | Whether reproduction includes mutation |
| `n_sparse_max` | int\|None | Budget for agent operations (sparse computation) |
| `return_metrics` | bool | Return reproduction metrics |

Sources: [self_organising_systems/biomakerca/step_maker.py:51-124]()

## Simulation Step Execution Order

```mermaid
graph TD
    START["step_env() called"]
    
    SOIL["1. balance_soil()<br/>(if soil_unbalance_limit > 0)"]
    STRUCT["2. process_structural_integrity_n_times()<br/>(5 iterations)"]
    GRAV["3. env_process_gravity()"]
    REPR["4. Reproduction Phase<br/>(if do_reproduction=True)"]
    PAR["5. env_perform_parallel_update()"]
    ENERGY["6. process_energy()"]
    EXCL["7. env_perform_exclusive_update()"]
    AGE["8. env_increase_age()"]
    
    END["Return updated env<br/>(and programs if mutating)"]
    
    START --> SOIL
    SOIL --> STRUCT
    STRUCT --> GRAV
    GRAV --> REPR
    REPR --> PAR
    PAR --> ENERGY
    ENERGY --> EXCL
    EXCL --> AGE
    AGE --> END
    
    REPR --> REPR_INTERCEPT["intercept_reproduce_ops()<br/>(petri dish mode)"]
    REPR --> REPR_FULL["env_perform_reproduce_update()<br/>(full reproduction)"]
    
    REPR_INTERCEPT --> PAR
    REPR_FULL --> PAR
```

**Execution Order Details:**

1. **Soil Balancing** [step_maker.py:138-140](): Optional rebalancing of earth/air proportions per vertical slice
2. **Structural Integrity** [step_maker.py:143](): Propagates structural values from IMMOVABLE cells through structures
3. **Gravity** [step_maker.py:145](): Processes falling of gravity-affected materials
4. **Reproduction** [step_maker.py:148-173](): Flowers create seeds with potential mutation
5. **Parallel Operations** [step_maker.py:176-178](): Agents transfer energy and change states
6. **Energy Processing** [step_maker.py:181](): Materials generate/consume nutrients
7. **Exclusive Operations** [step_maker.py:184-186](): Agents spawn, materials spread
8. **Aging** [step_maker.py:189](): Increment age for aging materials

Sources: [self_organising_systems/biomakerca/step_maker.py:138-189](), [self_organising_systems/biomakerca/env_logic.py:1-50]()

## Operation Types and Processing

### Exclusive Operations

Exclusive operations are **competitive** - only one operation per target cell can succeed. When multiple cells attempt to act on the same target, one is chosen randomly.

```mermaid
graph LR
    subgraph "Agent Exclusive Operations"
        AGENT_EXCL["agent_logic.excl_f()"]
        SPAWN["SpawnOpData<br/>- target index<br/>- energy percentage<br/>- child state"]
        EXCL_INT["ExclusiveInterface<br/>- switch (on/off)<br/>- spawn_op_data"]
    end
    
    subgraph "Material Exclusive Operations"
        AIR_OP["air_cell_op<br/>(spread to VOID)"]
        EARTH_OP["earth_cell_op<br/>(falling sand)"]
    end
    
    subgraph "Processing"
        AGGREGATE["execute_and_aggregate_exclusive_ops()<br/>Collect all proposals"]
        DECIDE["env_exclusive_decision()<br/>Choose one per target"]
        EXTRACT["extract_patches_that_target_cell()<br/>Get all ops targeting each cell"]
        RANDOM["_cell_choose_random_action()<br/>Random selection"]
        UPDATE["Update Environment<br/>Actor then Target"]
    end
    
    AGENT_EXCL --> EXCL_INT
    EXCL_INT --> AGGREGATE
    AIR_OP --> AGGREGATE
    EARTH_OP --> AGGREGATE
    
    AGGREGATE --> DECIDE
    DECIDE --> EXTRACT
    EXTRACT --> RANDOM
    RANDOM --> UPDATE
```

**Exclusive Operation Flow:**

1. **Collection** [env_logic.py:443-487](): Each cell generates an `ExclusiveOp` containing:
   - `target_op`: Updates for the 9 neighboring cells (including self)
   - `actor_op`: Updates for self when acting on each neighbor

2. **Aggregation**: All `ExclusiveOp` objects are summed per cell (only one will be non-zero per target)

3. **Decision** [env_logic.py:505-622](): For each cell as target:
   - Extract all neighbor proposals targeting this cell [env_logic.py:512-553]()
   - Choose one randomly [env_logic.py:490-502]()
   - Apply actor update first, then target update [env_logic.py:608-620]()

**Agent Spawn Operation:**

Agents use the `ExclusiveInterface` to propose spawning new cells. The interface is converted to `ExclusiveOp` with validation:
- Energy requirement check (spawn_cost + dissipation buffer) [env_logic.py:347-351]()
- Target must be spawnable material [env_logic.py:349-351]()
- Energy is split between parent and child [env_logic.py:357-398]()

Sources: [self_organising_systems/biomakerca/env_logic.py:56-404](), [self_organising_systems/biomakerca/env_logic.py:443-662]()

### Parallel Operations

Parallel operations execute **simultaneously** for all agents without conflict. Multiple agents can perform these operations at the same time.

```mermaid
graph TD
    subgraph "Agent Parallel Operations"
        PAR_F["agent_logic.par_f()"]
        DENERGY["denergy_neigh[9,2]<br/>Energy to give each neighbor"]
        DSTATE["dstate[agent_state_size]<br/>Internal state change"]
        SPEC["new_spec_logit[n_spec]<br/>Specialization change"]
    end
    
    subgraph "Interface and Validation"
        PAR_INT["ParallelInterface<br/>(denergy_neigh, dstate, new_spec_logit)"]
        CONVERT["_convert_to_parallel_op()<br/>Validate and sanitize"]
        PAR_OP["ParallelOp<br/>(mask, denergy_neigh, dstate, new_type)"]
    end
    
    subgraph "Processing"
        COMPUTE["Compute for all agents<br/>(vectorized or sparse)"]
        MAP["map_to_neigh()<br/>Aggregate energy from all sources"]
        CAP["Apply nutrient caps<br/>(agent vs material)"]
        UPDATE_STATE["Update state_grid<br/>Apply energy + state changes"]
        UPDATE_TYPE["Update type_grid<br/>Apply specialization changes"]
    end
    
    PAR_F --> PAR_INT
    PAR_INT --> CONVERT
    CONVERT --> PAR_OP
    PAR_OP --> COMPUTE
    COMPUTE --> MAP
    MAP --> CAP
    CAP --> UPDATE_STATE
    UPDATE_STATE --> UPDATE_TYPE
```

**Parallel Operation Processing:**

1. **Energy Transfer** [env_logic.py:686-699]():
   - Agents decide how much energy to give to each neighbor
   - Only agents receive energy (non-agents filtered)
   - If `perceive_ids=True`, only same-ID agents receive energy [agent_logic.py:484-487]()
   - Energy is capped to available amount

2. **Specialization Change** [env_logic.py:700-714]():
   - Agent selects new specialization via logits
   - Change costs `specialize_cost` energy
   - If insufficient energy, change is rejected

3. **State Updates** [env_logic.py:808-818]():
   - Energy changes mapped from all neighbors and summed
   - Different caps for agents (`nutrient_cap`) vs materials (`material_nutrient_cap`)
   - Internal states updated (if not minimal_net)

Sources: [self_organising_systems/biomakerca/env_logic.py:664-825](), [self_organising_systems/biomakerca/agent_logic.py:623-664]()

### Reproduction Operations

Reproduction operations create new seeds with optional mutation. Unlike spawn, reproduction is **capped per step** by `n_reproduce_per_step` and `n_sexual_reproduce_per_step`.

```mermaid
graph TD
    subgraph "Reproduction Request"
        FLOWER["Flower agent<br/>(AGENT_FLOWER or AGENT_FLOWER_SEXUAL)"]
        REPR_F["agent_logic.repr_f()"]
        REPR_INT["ReproduceInterface<br/>mask_logit (>0 to reproduce)"]
    end
    
    subgraph "Operation Creation"
        CONVERT["_convert_to_reproduce_op()"]
        CHECK_ENERGY["Check energy >= reproduce_cost"]
        CHECK_TYPE["Check is flower type"]
        REPR_OP["ReproduceOp<br/>(mask, pos, stored_en, aid, is_sexual)"]
    end
    
    subgraph "Selection and Placement"
        SPARSE["Compute sparsely<br/>(only for flower agents)"]
        SELECT_ASEX["Select up to n_reproduce_per_step<br/>asexual ops"]
        SELECT_SEX["Select up to n_sexual_reproduce_per_step*2<br/>sexual ops (pairs)"]
        FERTILE["find_fertile_soil()<br/>Find earth with air above"]
        PLACE["place_seed()<br/>Create 2-cell seed"]
    end
    
    subgraph "Mutation (if enabled)"
        ASEX_MUT["mutator.mutate()<br/>Vary parameters"]
        SEX_MUT["sexual_mutator.mutate()<br/>Crossover + variation"]
        NEW_ID["Assign new agent_id"]
    end
    
    FLOWER --> REPR_F
    REPR_F --> REPR_INT
    REPR_INT --> CONVERT
    CONVERT --> CHECK_ENERGY
    CHECK_ENERGY --> CHECK_TYPE
    CHECK_TYPE --> REPR_OP
    
    REPR_OP --> SPARSE
    SPARSE --> SELECT_ASEX
    SPARSE --> SELECT_SEX
    
    SELECT_ASEX --> FERTILE
    SELECT_SEX --> FERTILE
    FERTILE --> PLACE
    
    SELECT_ASEX --> ASEX_MUT
    SELECT_SEX --> SEX_MUT
    ASEX_MUT --> NEW_ID
    SEX_MUT --> NEW_ID
    NEW_ID --> PLACE
```

**Reproduction Flow:**

1. **Operation Generation** [env_logic.py:837-876]():
   - Flower agents output `ReproduceInterface` with mask_logit
   - Converted to `ReproduceOp` if energy sufficient and correct flower type
   - Energy stored in op (minus `reproduce_cost`)
   - Sexual flowers cost only 50% of energy (pairs combine)

2. **Selection** [env_logic.py:957-1048]():
   - All reproduction ops collected
   - Up to `n_reproduce_per_step` asexual ops selected randomly
   - Up to `n_sexual_reproduce_per_step*2` sexual ops selected and paired
   - Sexual pairing requires matching or different sex based on `does_sex_matter`

3. **Seed Placement** [env_logic.py:921-944]():
   - Find fertile soil (earth with air above) within distance range
   - Random column selected from valid range
   - 2-cell seed placed: top cell (leaf), bottom cell (root)

4. **Mutation** [step_maker.py:159-166]():
   - If `mutate_programs=True`, parameters varied using `Mutator`
   - Asexual: `mutator.mutate(key, parent_program)`
   - Sexual: `sexual_mutator.mutate(key, parent1_program, parent2_program)`
   - New agent_id assigned to child

Sources: [self_organising_systems/biomakerca/env_logic.py:828-1048](), [step_maker.py:148-173](), [self_organising_systems/biomakerca/mutators.py:30-242]()

## Sparse Computation Optimization

To handle large environments efficiently, the engine supports **sparse computation** where agent operations are only computed for actual agent cells rather than all cells in the grid.

```mermaid
graph TD
    subgraph "Dense Computation (n_sparse_max=None)"
        DENSE_PERC["perceive_neighbors()<br/>All cells [h,w,9,...]"]
        DENSE_VMAP["vectorize_agent_cell_f()<br/>vmap2 over entire grid"]
        DENSE_OP["Agent operations<br/>Computed for all [h,w] cells"]
    end
    
    subgraph "Sparse Computation (n_sparse_max=int)"
        SPARSE_MASK["is_agent_fn(env.type_grid.flatten())<br/>Boolean mask of agent cells"]
        SPARSE_SORT["argsort(is_agent_flat)<br/>Sort: non-agents left, agents right"]
        SPARSE_IDX["sparse_idx = sorted_idx[-n_sparse_max:]<br/>Select up to n_sparse_max agents"]
        SPARSE_PERC["Extract perception for sparse_idx"]
        SPARSE_VMAP["vmap over sparse cells only"]
        SPARSE_OP["Agent operations<br/>Computed for ~n_agents cells"]
        SPARSE_SCATTER["segment_sum to scatter results<br/>Back to [h,w] shape"]
    end
    
    subgraph "Performance Impact"
        PERF["O(h*w) → O(min(n_agents, n_sparse_max))<br/>Significant speedup when n_agents << h*w"]
    end
    
    DENSE_PERC --> DENSE_VMAP
    DENSE_VMAP --> DENSE_OP
    
    SPARSE_MASK --> SPARSE_SORT
    SPARSE_SORT --> SPARSE_IDX
    SPARSE_IDX --> SPARSE_PERC
    SPARSE_PERC --> SPARSE_VMAP
    SPARSE_VMAP --> SPARSE_OP
    SPARSE_OP --> SPARSE_SCATTER
    
    DENSE_OP --> PERF
    SPARSE_SCATTER --> PERF
```

**Sparse Computation Implementation:**

The `compute_sparse_agent_cell_f` function [env_logic.py:251-296]() enables selective computation:

1. **Masking** [env_logic.py:273](): Identify which cells are agents using `etd.is_agent_fn()`

2. **Selection** [env_logic.py:275-276](): 
   - Sort cells by agent status (non-agents first, agents last)
   - Select up to `n_sparse_max` agent cells from the end

3. **Sparse Computation** [env_logic.py:279-288]():
   - Extract perception data only for selected cells
   - Vectorize agent function over sparse subset
   - Compute operations only for these cells

4. **Scattering** [env_logic.py:291-295]():
   - Use `jax.ops.segment_sum` to place results back in full grid
   - Reshape to `[h, w, ...]` format

**When to Use Sparse Computation:**

| Scenario | Recommendation |
|----------|---------------|
| Dense agent populations (>50% of grid) | `n_sparse_max=None` (dense) |
| Sparse populations (<10% of grid) | Set `n_sparse_max` to expected max agents |
| Unknown/variable populations | Set `n_sparse_max` conservatively high |
| Small grids (<100x100) | Dense usually sufficient |

**Limitation:** If more agents exist than `n_sparse_max`, only a subset will execute operations that step. The selection is deterministic (rightmost in sorted order) but not random.

Sources: [self_organising_systems/biomakerca/env_logic.py:251-296](), [step_maker.py:72](), [step_maker.py:118]()

## Integration Architecture

The simulation engine integrates multiple subsystems through clean interfaces:

```mermaid
graph TB
    subgraph "Core Function"
        STEP["step_env()<br/>Orchestrates execution"]
    end
    
    subgraph "Environment System"
        ENV["Environment<br/>(type_grid, state_grid, agent_id_grid)"]
        CONFIG["EnvConfig<br/>(physics parameters)"]
        ETD["EnvTypeDef<br/>(material properties)"]
    end
    
    subgraph "Agent System"
        LOGIC["AgentLogic<br/>(par_f, excl_f, repr_f)"]
        PROGRAMS["programs[n_agents, n_params]<br/>(neural network weights)"]
    end
    
    subgraph "Material System"
        AIR_F["air_cell_op<br/>(AIR spreads to VOID)"]
        EARTH_F["earth_cell_op<br/>(EARTH falls)"]
        CUSTOM_F["Custom material ops"]
    end
    
    subgraph "Mutation System"
        MUT["Mutator<br/>(asexual variation)"]
        SEXMUT["SexualMutator<br/>(crossover + variation)"]
    end
    
    subgraph "Environment Physics"
        GRAVITY["env_process_gravity()"]
        STRUCT["process_structural_integrity_n_times()"]
        ENERGY_PROC["process_energy()"]
        AGE_PROC["env_increase_age()"]
    end
    
    subgraph "Operation Executors"
        EXCL_EXEC["env_perform_exclusive_update()"]
        PAR_EXEC["env_perform_parallel_update()"]
        REPR_EXEC["env_perform_reproduce_update()"]
    end
    
    STEP --> ENV
    STEP --> CONFIG
    STEP --> LOGIC
    STEP --> PROGRAMS
    
    CONFIG --> ETD
    
    STEP --> AIR_F
    STEP --> EARTH_F
    STEP --> CUSTOM_F
    
    STEP --> MUT
    STEP --> SEXMUT
    
    STEP --> GRAVITY
    STEP --> STRUCT
    STEP --> ENERGY_PROC
    STEP --> AGE_PROC
    
    STEP --> EXCL_EXEC
    STEP --> PAR_EXEC
    STEP --> REPR_EXEC
    
    LOGIC --> EXCL_EXEC
    LOGIC --> PAR_EXEC
    LOGIC --> REPR_EXEC
    
    PROGRAMS --> EXCL_EXEC
    PROGRAMS --> PAR_EXEC
    PROGRAMS --> REPR_EXEC
    
    MUT --> REPR_EXEC
    SEXMUT --> REPR_EXEC
    
    AIR_F --> EXCL_EXEC
    EARTH_F --> EXCL_EXEC
    CUSTOM_F --> EXCL_EXEC
    
    ETD --> GRAVITY
    ETD --> STRUCT
    ETD --> ENERGY_PROC
    ETD --> AGE_PROC
    ETD --> EXCL_EXEC
    ETD --> PAR_EXEC
    ETD --> REPR_EXEC
    
    EXCL_EXEC --> ENV
    PAR_EXEC --> ENV
    REPR_EXEC --> ENV
    GRAVITY --> ENV
    STRUCT --> ENV
    ENERGY_PROC --> ENV
    AGE_PROC --> ENV
```

**Component Interactions:**

1. **Environment → Physics**: Environment state fed to physics functions which return modified state
2. **AgentLogic → Operations**: Agent logic produces interfaces that operation executors convert to ops
3. **Programs → AgentLogic**: Neural network parameters passed to logic functions to determine actions
4. **EnvTypeDef → All**: Material properties used throughout for type checking and filtering
5. **Mutators → Reproduction**: Parameter variation applied during seed creation

**Data Flow Pattern:**

```
Input: (key, env, config, agent_logic, programs)
  ↓
Physics updates (gravity, structure)
  ↓
Agent operations (reproduce, parallel, exclusive)
  ↓
Material operations (exclusive)
  ↓
Environment updates (energy, aging)
  ↓
Output: (updated_env, updated_programs?)
```

Sources: [self_organising_systems/biomakerca/step_maker.py:56-194](), [self_organising_systems/biomakerca/env_logic.py:625-825]()

## Performance Considerations

**JIT Compilation:**

The `step_env` function is decorated with `@partial(jit, static_argnames=[...])` [step_maker.py:51-55](), enabling JAX to compile it to optimized XLA code. Static arguments like `config`, `agent_logic`, and boolean flags are known at compile time.

**Memory Layout:**

- Environment grids are contiguous arrays for cache efficiency
- Operations use batch processing (`vmap2`) over spatial dimensions
- Sparse computation reduces memory access for agent operations

**Computational Complexity:**

| Operation | Dense | Sparse |
|-----------|-------|--------|
| Parallel ops | O(h×w) | O(min(n_agents, n_sparse_max)) |
| Exclusive ops | O(h×w) | O(min(n_agents, n_sparse_max)) |
| Reproduction ops | O(h×w) | O(min(n_agents, n_sparse_max)) |
| Gravity | O(h×w) | O(h×w) |
| Energy processing | O(h×w) | O(h×w) |

**Typical Usage Pattern:**

```python
# Dense computation (small environments or high agent density)
env = step_env(key, env, config, agent_logic, programs)

# Sparse computation (large environments, sparse agents)
env = step_env(key, env, config, agent_logic, programs, 
               n_sparse_max=2000)

# With mutation and reproduction
env, programs = step_env(
    key, env, config, agent_logic, programs,
    do_reproduction=True,
    mutate_programs=True,
    mutator=mutator,
    sexual_mutator=sexual_mutator,
    enable_asexual_reproduction=True,
    enable_sexual_reproduction=True
)
```

Sources: [self_organising_systems/biomakerca/step_maker.py:51-194](), [self_organising_systems/biomakerca/env_logic.py:251-296]()

---

# Page: Mutation and Evolution

# Mutation and Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/agent_logic.py](self_organising_systems/biomakerca/agent_logic.py)
- [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb](self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb)
- [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb](self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb)
- [self_organising_systems/biomakerca/mutators.py](self_organising_systems/biomakerca/mutators.py)
- [self_organising_systems/biomakerca/step_maker.py](self_organising_systems/biomakerca/step_maker.py)

</details>



## Purpose and Scope

This page documents the mutation and evolution mechanisms in the Biomaker CA system. It covers how agent programs evolve through asexual and sexual reproduction, the mutator classes that control genetic variation, and the DNA structure that enables evolutionary adaptation.

For information about the simulation engine that applies these mutations during reproduction, see [Simulation Engine and Step Execution](#2.3). For details on DNA persistence and transfer between environments, see [DNA Persistence and Transfer](#2.5).

---

## Mutation System Architecture

The Biomaker CA system implements a modular mutation architecture that separates asexual and sexual reproduction strategies. All mutators operate on one-dimensional parameter arrays representing agent programs ("DNA").

```mermaid
graph TB
    subgraph "Asexual Mutation"
        Mutator["Mutator (ABC)<br/>mutators.py:30-68"]
        BasicMutator["BasicMutator<br/>mutators.py:70-101"]
        RandomlyAdaptiveMutator["RandomlyAdaptiveMutator<br/>mutators.py:103-165"]
        
        Mutator --> BasicMutator
        Mutator --> RandomlyAdaptiveMutator
    end
    
    subgraph "Sexual Reproduction"
        SexualMutator["SexualMutator (ABC)<br/>mutators.py:170-198"]
        CrossOverSexualMutator["CrossOverSexualMutator<br/>mutators.py:218-242"]
        
        SexualMutator --> CrossOverSexualMutator
        CrossOverSexualMutator -.uses.-> Mutator
    end
    
    subgraph "Core Methods"
        Init["initialize(key, p)<br/>Append mutation params"]
        Split["split_params(p)<br/>Separate DNA from mutation params"]
        Mutate["mutate(key, p)<br/>Apply mutation"]
    end
    
    Mutator --> Init
    Mutator --> Split
    Mutator --> Mutate
    
    subgraph "Integration Point"
        StepEnv["step_env()<br/>step_maker.py:56-194"]
        Reproduction["env_perform_reproduce_update()<br/>env_logic.py"]
    end
    
    StepEnv --> Reproduction
    Reproduction -.calls.-> Mutate
```

**Sources:** [self_organising_systems/biomakerca/mutators.py:1-242](), [self_organising_systems/biomakerca/step_maker.py:56-194]()

---

## Asexual Mutation

Asexual mutators inherit from the `Mutator` abstract base class and implement three core methods:

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `initialize(key, p)` | Append mutation parameters to agent DNA | Agent parameters (1D array) | DNA + mutation parameters (1D array) |
| `split_params(p)` | Separate DNA from mutation parameters | Full program (1D array) | (agent_params, mutation_params) |
| `mutate(key, p)` | Apply genetic variation | Full program (1D array) | Mutated program (1D array) |

### BasicMutator

`BasicMutator` applies constant Gaussian noise to parameters. It is the simplest mutator and adds no additional parameters to the DNA.

**Key Attributes:**
- `sd`: Standard deviation of mutation (constant across all parameters)
- `change_perc`: Fraction of parameters mutated each generation

**Implementation:**
```
mutate(key, p):
  dp = normal(key, shape) * sd * (uniform(key, shape) < change_perc)
  return p + dp
```

The mutation mask ensures only `change_perc` fraction of parameters change per generation, providing sparse mutation that prevents catastrophic drift.

**Sources:** [self_organising_systems/biomakerca/mutators.py:70-101]()

### RandomlyAdaptiveMutator

`RandomlyAdaptiveMutator` maintains a per-parameter standard deviation that co-evolves with the agent program. This allows the mutation rate to adapt to the evolutionary landscape.

**Key Attributes:**
- `init_sd`: Initial standard deviation for all parameters
- `change_perc`: Fraction of parameters mutated (can be `None` for all)
- `meta_sd_perc`: Standard deviation for mutating the `sd` values (default: 0.1)
- `min_sd`, `max_sd`: Bounds on standard deviation values

**DNA Structure:**

The mutator interleaves agent parameters with their corresponding standard deviations:
```
[param_0, sd_0, param_1, sd_1, ..., param_n, sd_n]
```

This is achieved through `join_params()` and `split_params()`:

[self_organising_systems/biomakerca/mutators.py:130-142]()

**Mutation Algorithm:**

1. Extract parameters `mu` and standard deviations `sd`
2. Mutate parameters: `dmu = truncated_normal(-3, 3) * sd`
3. Mutate standard deviations: `dsd = truncated_normal(-3, 3) * sd * meta_sd_perc`
4. Apply change mask if `change_perc` is set
5. Clip `sd` to `[min_sd, max_sd]` bounds

The use of `truncated_normal` ensures mutations stay within reasonable bounds (±3 standard deviations).

**Sources:** [self_organising_systems/biomakerca/mutators.py:103-165]()

---

## Comparison of Asexual Mutators

| Feature | BasicMutator | RandomlyAdaptiveMutator |
|---------|-------------|-------------------------|
| DNA Size | No overhead | 2x agent parameters |
| Mutation Rate | Fixed `sd` | Per-parameter adaptive `sd` |
| Parameter Initialization | Direct copy | Interleaved with `init_sd` values |
| Adaptability | None | Standard deviations evolve |
| Computational Cost | Lower | Higher (2x parameters) |
| Typical `sd` Values | `1e-2` (minimal), `1e-3` (extended) | `init_sd=1e-3`, evolves in `[1e-5, 1e1]` |
| Use Case | Simple experiments, minimal nets | Complex evolution, adaptive landscapes |

**Sources:** [self_organising_systems/biomakerca/mutators.py:70-165](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:169-172]()

---

## Sexual Reproduction

Sexual reproduction combines genetic material from two parent programs. The `SexualMutator` abstract class defines the interface, while specific implementations determine the recombination strategy.

### CrossOverSexualMutator

`CrossOverSexualMutator` implements classic genetic crossover using continuous value noise to create a recombination mask.

```mermaid
graph LR
    subgraph "Parent Programs"
        P1["Parent 1<br/>[p0, p1, p2, ..., pn]"]
        P2["Parent 2<br/>[q0, q1, q2, ..., qn]"]
    end
    
    subgraph "Crossover Process"
        ValueNoise["valuenoise1d()<br/>mutators.py:201-216"]
        Mask["XO Mask<br/>[True, False, True, ...]"]
        Combine["Child = mask*P1 + (1-mask)*P2"]
    end
    
    subgraph "Post-Processing"
        AsexualMut["Asexual Mutation<br/>mutator.mutate()"]
        Child["Child Program<br/>Final DNA"]
    end
    
    P1 --> Combine
    P2 --> Combine
    ValueNoise --> Mask
    Mask --> Combine
    Combine --> AsexualMut
    AsexualMut --> Child
```

**Crossover Algorithm:**

1. Generate continuous noise mask using `valuenoise1d()` with configurable frequency
2. Create boolean mask where noise > 0
3. Combine parents: `child = mask * p1 + (1 - mask) * p2`
4. Apply asexual mutation via the embedded `mutator`

**Value Noise Generation:**

The `valuenoise1d()` function creates smooth, continuous transitions between parent DNAs:

[self_organising_systems/biomakerca/mutators.py:201-216]()

Key parameters:
- `f`: Number of frequencies (default: 16)
- `n`: Length of DNA
- `interpolation`: "linear" or "cubic"

This produces contiguous blocks of genetic material from each parent, avoiding excessive fragmentation.

**Sources:** [self_organising_systems/biomakerca/mutators.py:218-242](), [self_organising_systems/biomakerca/mutators.py:201-216]()

---

## Sex Determination

Sexual reproduction requires a mechanism to distinguish compatible mates. The system implements a simple sex encoding in the DNA.

**Sex Parameter:**

Each agent program contains a sex parameter encoded as: `sex_p = (0.5 + sex_m) / sex_sensitivity`

Where:
- `sex_m ∈ {0.0, 1.0}` (random initialization)
- `sex_sensitivity` = 1000.0 (default)

**Sex Extraction:**

The `get_sex()` method recovers the discrete sex value:

[self_organising_systems/biomakerca/agent_logic.py:581-584]()

This produces `sex ∈ {0, 1}` and allows the reproduction system to enforce sex-based pairing when `does_sex_matter=True`.

**Sources:** [self_organising_systems/biomakerca/agent_logic.py:560-584]()

---

## Reproduction Integration

Mutations are applied during the reproduction phase of `step_env()`. The system supports flexible configuration of reproduction modes.

```mermaid
graph TB
    StepEnv["step_env()<br/>step_maker.py:56"]
    
    subgraph "Reproduction Flags"
        DoRepro["do_reproduction"]
        EnableAsex["enable_asexual_reproduction"]
        EnableSex["enable_sexual_reproduction"]
        MutateFlag["mutate_programs"]
        SexMatters["does_sex_matter"]
    end
    
    subgraph "Mutation Path"
        CheckMutate{"mutate_programs?"}
        SplitParams["mutator.split_params()<br/>Extract agent params"]
        ReproUpdate["env_perform_reproduce_update()<br/>Apply mutations"]
        MutateAsex["mutator.mutate()"]
        MutateSex["sexual_mutator.mutate()"]
    end
    
    subgraph "Output"
        UpdatedEnv["Updated Environment"]
        UpdatedPrograms["Updated Programs<br/>(if mutate_programs)"]
    end
    
    StepEnv --> DoRepro
    DoRepro --> CheckMutate
    CheckMutate -->|Yes| SplitParams
    CheckMutate -->|No| ReproUpdate
    SplitParams --> ReproUpdate
    ReproUpdate --> MutateAsex
    ReproUpdate --> MutateSex
    MutateAsex --> UpdatedPrograms
    MutateSex --> UpdatedPrograms
    ReproUpdate --> UpdatedEnv
```

### Reproduction Configuration

**Key Parameters in `step_env()`:**

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `do_reproduction` | bool | True | Enable/disable reproduction |
| `enable_asexual_reproduction` | bool | True | Allow asexual reproduction |
| `enable_sexual_reproduction` | bool | False | Allow sexual reproduction |
| `does_sex_matter` | bool | True | Enforce sex compatibility for sexual reproduction |
| `mutate_programs` | bool | False | Apply mutations during reproduction |
| `mutator` | Mutator | None | Asexual mutator instance (required if mutate_programs=True) |
| `sexual_mutator` | SexualMutator | None | Sexual mutator instance (required if sexual reproduction enabled) |

**Critical Note:** When `mutate_programs=False`, offspring have identical `agent_id` to parents. This causes nutrient sharing between parent and child if `perceive_ids=True` in `BasicAgentLogic`.

**Sources:** [self_organising_systems/biomakerca/step_maker.py:51-194]()

### Mutation Application Flow

When `mutate_programs=True`, the mutation flow is:

1. **Parameter Extraction:** `mutator.split_params(programs)` separates agent parameters from mutation parameters

2. **Reproduction Trigger:** `agent_logic.repr_f()` determines which flowers reproduce

3. **Mate Selection:** (If sexual) Find compatible mate based on sex and proximity

4. **Mutation Application:**
   - Asexual: `mutator.mutate(key, parent_program)`
   - Sexual: `sexual_mutator.mutate(key, parent1_program, parent2_program)`

5. **ID Assignment:** New `agent_id` assigned to offspring

6. **Program Update:** `programs` array updated with new offspring DNA

**Sources:** [self_organising_systems/biomakerca/step_maker.py:159-173]()

---

## DNA Structure and Initialization

Agent programs are flat 1D arrays composed of multiple sub-networks concatenated together.

### DNA Composition

```mermaid
graph LR
    subgraph "Agent Logic Parameters"
        DSM["Delta State Model<br/>dsm_num_params"]
        NSL["New Specialization Logit<br/>nsl_num_params"]
        DENM["Delta Energy Neighbor<br/>denm_num_params"]
        EXCL["Exclusive Operations<br/>excl_num_params"]
        REPR["Reproduce Logic<br/>repr_num_params"]
    end
    
    subgraph "Mutator Parameters"
        MutParam["Mutation Params<br/>(if RandomlyAdaptiveMutator)"]
    end
    
    DNA["Complete DNA<br/>1D Array"]
    
    DSM --> DNA
    NSL --> DNA
    DENM --> DNA
    EXCL --> DNA
    REPR --> DNA
    DNA --> MutParam
```

### Initialization Process

**Agent Logic Initialization:**

[self_organising_systems/biomakerca/agent_logic.py:586-600]()

This creates a flat array by:
1. Initializing each sub-network separately
2. Flattening all parameters
3. Concatenating into single array

**Mutator Enhancement:**

```python
# Initialize agent program
program = agent_logic.initialize(key)

# Add mutation parameters
program = mutator.initialize(key, program)

# Result: program contains both agent params and mutation params
```

**Typical DNA Sizes:**

| Configuration | Agent Params | With BasicMutator | With RandomlyAdaptiveMutator |
|---------------|--------------|-------------------|------------------------------|
| Minimal Network | ~300 | ~300 | ~600 |
| Extended Network | ~15,000 | ~15,000 | ~30,000 |

**Sources:** [self_organising_systems/biomakerca/agent_logic.py:586-600](), [self_organising_systems/biomakerca/mutators.py:83-89](), [self_organising_systems/biomakerca/mutators.py:133-136]()

---

## Cross-Environment DNA Adaptation

When transferring evolved DNA to environments with different material types, the program must be adapted to handle the new perception space.

### Adaptation Function

The `adapt_dna_to_different_basic_logic()` function converts DNA between `BasicAgentLogic` configurations:

[self_organising_systems/biomakerca/agent_logic.py:801-896]()

**Supported Adaptations:**

Currently implemented:
- Adding new material types (e.g., LAVA, FIRE in eruption extension)
- Preserving agent specialization count
- Preserving agent internal state size

Not yet implemented:
- Reducing material types
- Changing agent specialization types
- Changing state sizes

### Adaptation Process

```mermaid
graph TB
    subgraph "Input"
        OldDNA["Old DNA<br/>Trained in Environment A"]
        OldLogic["Old BasicAgentLogic<br/>n_types = T"]
        NewLogic["New BasicAgentLogic<br/>n_types = T + dT"]
    end
    
    subgraph "Adaptation Steps"
        Split["Split DNA into<br/>par/excl/repr programs"]
        
        subgraph "Parallel Program"
            DSMAdapt["DSM: Add zero columns<br/>for new materials"]
            NSLAdapt["NSL: Add zero columns<br/>for new materials"]
            DENMAdapt["DENM: Unchanged<br/>(specialization-based)"]
        end
        
        subgraph "Exclusive Program"
            EXCLAdapt["EXCL: Add zero columns<br/>for new materials"]
        end
        
        REPRAdapt["REPR: Unchanged"]
        
        Concat["Concatenate adapted<br/>sub-programs"]
    end
    
    subgraph "Output"
        NewDNA["Adapted DNA<br/>Compatible with Environment B"]
    end
    
    OldDNA --> Split
    Split --> DSMAdapt
    Split --> NSLAdapt
    Split --> DENMAdapt
    Split --> EXCLAdapt
    Split --> REPRAdapt
    
    DSMAdapt --> Concat
    NSLAdapt --> Concat
    DENMAdapt --> Concat
    EXCLAdapt --> Concat
    REPRAdapt --> Concat
    
    Concat --> NewDNA
```

**Example Adaptation:**

```python
# Load DNA trained in "persistence" environment
old_dna = load_dna('persistence_evolved.npy')

# Create old and new configurations
old_config = get_env_and_config("persistence")[1]
new_config = get_eruption_config()  # Has LAVA, FIRE types

old_logic = BasicAgentLogic(old_config)
new_logic = BasicAgentLogic(new_config)

# Adapt DNA
adapted_dna = adapt_dna_to_different_basic_logic(
    old_dna, old_logic, new_logic)
```

The adapted DNA will have zero-initialized weights for new material perceptions, allowing the agent to function in the new environment while retaining its evolved behaviors.

**Sources:** [self_organising_systems/biomakerca/agent_logic.py:801-896](), [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:148-171]()

---

## Evolution Experiments

The mutation system is used in several evolution experiments throughout the codebase:

### Meta-Evolution with PGPE

In meta-evolution experiments, the outer loop evolves initial DNA using PGPE, while inner simulations use asexual mutation:

[self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:478-522]()

Key components:
- Population of initial programs sampled from PGPE
- Each program evaluated in simulation with `mutate_programs=True`
- Fitness based on total agent population over time
- Extinction penalty applied

### Interactive Evolution

Interactive evolution allows human selection with mutation:

```python
# User selects a program
selected_program = programs[user_choice]

# Mutate for next generation
ku, key = jr.split(key)
mutated_program = mutator.mutate(ku, selected_program)
```

This creates evolutionary lineages through human-guided selection pressure.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:409-522](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb]()

---

# Page: DNA Persistence and Transfer

# DNA Persistence and Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/cells_logic.py](self_organising_systems/biomakerca/cells_logic.py)
- [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb](self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb)
- [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb](self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb)
- [self_organising_systems/biomakerca/utils.py](self_organising_systems/biomakerca/utils.py)

</details>



## Purpose and Scope

This document describes the DNA persistence and transfer system in Biomaker CA, which enables saving, loading, and adapting agent programs (DNA) across different environments and configurations. This system is essential for:

- Preserving evolved agent behaviors for later use
- Sharing successful agent programs between experiments
- Transferring programs evolved in one environment to different environments (e.g., from persistence to eruption configurations)
- Building a library of reusable DNA templates

For information about how DNA is evolved through mutation, see [Mutation and Evolution](#2.4). For information about the structure and initialization of agent programs, see [Agent Logic and Behavior](#2.2).

---

## System Architecture

The DNA persistence system consists of three main components: file storage, metadata management, and cross-environment adaptation.

```mermaid
graph TB
    subgraph "DNA Creation"
        EVOLVE["Evolution Process<br/>(PGPE, Interactive)"]
        EXTRACT["Program Extraction<br/>from running simulation"]
        INIT["Fresh Initialization<br/>agent_logic.initialize()"]
    end
    
    subgraph "DNA Persistence Layer"
        SAVE["save_dna()<br/>utils.py"]
        LOAD["load_dna()<br/>utils.py"]
        ADAPT["adapt_dna_to_different_basic_logic()<br/>agent_logic.py"]
    end
    
    subgraph "Storage"
        NPY["DNA Array<br/>.npy file<br/>(neural network weights)"]
        METADATA["Metadata<br/>.txt file<br/>(config, logic, mutator)"]
        DNALIB["dnalib/<br/>Pre-packaged DNA files"]
    end
    
    subgraph "DNA Usage"
        NEWENV["New Environment"]
        NEWSIM["New Simulation"]
        EVAL["Evaluation/Testing"]
    end
    
    EVOLVE --> SAVE
    EXTRACT --> SAVE
    INIT --> SAVE
    
    SAVE --> NPY
    SAVE --> METADATA
    
    NPY --> LOAD
    DNALIB --> LOAD
    
    LOAD --> ADAPT
    ADAPT --> NEWENV
    LOAD --> NEWSIM
    
    NEWENV --> EVAL
    NEWSIM --> EVAL
    
    style SAVE fill:#f9f9f9
    style LOAD fill:#f9f9f9
    style ADAPT fill:#f9f9f9
```

**Sources:** [self_organising_systems/biomakerca/utils.py:71-145](), [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:96-102](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:76-77]()

---

## DNA File Format

DNA is stored as a pair of files with the same base name but different extensions:

| File Type | Extension | Content | Format |
|-----------|-----------|---------|--------|
| **DNA Data** | `.npy` | Neural network weights and mutator parameters as a flat array | NumPy binary format (no pickle allowed for security) |
| **Metadata** | `.txt` | Configuration details, agent logic description, mutator settings | Plain text, human-readable |

### File Naming Convention

Files are named using the pattern: `{configuration_name}_{timestamp_ns}.{ext}`

Example: `persistence_1697720583799231923.npy`

This naming ensures:
- **Traceability**: The configuration name indicates the origin environment
- **Uniqueness**: The nanosecond timestamp prevents collisions
- **Chronological ordering**: Files sort naturally by creation time

**Sources:** [self_organising_systems/biomakerca/utils.py:103-104]()

---

## DNA Array Structure

The DNA array contains all parameters needed to instantiate an agent program:

```mermaid
graph LR
    DNA["DNA Array<br/>(flat 1D array)"]
    
    subgraph "Array Segments"
        NEURAL["Neural Network Weights<br/>MLP layers for agent brain"]
        MUTATOR["Mutator Parameters<br/>(if using adaptive mutator)"]
    end
    
    DNA --> NEURAL
    DNA --> MUTATOR
    
    NEURAL --> DECISION["Agent Decision Making"]
    MUTATOR --> REPRO["Reproduction & Mutation"]
```

The exact size and structure depend on:
- **Agent Logic Type**: Minimal vs Extended network architecture
- **Mutator Type**: BasicMutator (no extra params) vs RandomlyAdaptiveMutator (adds adaptive parameters)

| Component | Source | Typical Size |
|-----------|--------|--------------|
| Neural network weights | `BasicAgentLogic.initialize()` | Varies by `minimal_net` setting |
| Mutator parameters | `mutator.initialize()` | 0 (BasicMutator) or additional params (RandomlyAdaptiveMutator) |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:486-490]()

---

## Saving DNA: `save_dna()`

The `save_dna` function persists a DNA array along with its complete metadata.

### Function Signature

```python
def save_dna(dna, configuration_name, config, agent_logic, mutator, 
             env_h=None, env_w=None, author="anonymous", notes="", 
             out_dir="./") -> str
```

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `dna` | `jax.numpy.ndarray` | The DNA array to save (must be a JAX/NumPy array) |
| `configuration_name` | `str` | Prefix for the filename (e.g., "persistence", "eruption") |
| `config` | `EnvConfig` | The environment configuration used with this DNA |
| `agent_logic` | `BasicAgentLogic` | The agent logic instance that interprets this DNA |
| `mutator` | `Mutator` | The mutator used (BasicMutator or RandomlyAdaptiveMutator) |

### Optional Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `env_h` | `None` | Record the environment height used during evolution |
| `env_w` | `None` | Record the environment width used during evolution |
| `author` | `"anonymous"` | Attribution metadata |
| `notes` | `""` | Free-form notes about the DNA (e.g., fitness achieved, special properties) |
| `out_dir` | `"./"` | Directory where files will be written |

### Metadata Content

The `.txt` file contains:

```mermaid
graph TD
    METADATA["metadata.txt"]
    
    METADATA --> IDENTIFIER["DNA identifier<br/>(filename)"]
    METADATA --> CONFIG["EnvConfig string<br/>(etd, physics params)"]
    METADATA --> LOGIC["BasicAgentLogic string<br/>(minimal_net setting)"]
    METADATA --> MUTATOR["Mutator string<br/>(type and parameters)"]
    METADATA --> OPTIONAL["Optional fields:<br/>env_h, env_w, author, notes"]
```

### Example Usage

```python
# After evolution completes
best_dna = solver.best_params
save_dna(
    best_dna, 
    "persistence",
    config=config,
    agent_logic=agent_logic,
    mutator=mutator,
    env_h=16,
    env_w=72,
    author="research_team",
    notes="Evolved for 30 generations in small world, fitness=45000"
)
# Returns: "./persistence_1697720583799231923"
```

**Sources:** [self_organising_systems/biomakerca/utils.py:71-122](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:76]()

---

## Loading DNA: `load_dna()`

The `load_dna` function retrieves a DNA array from storage.

### Function Signature

```python
def load_dna(file, load_from_this_package=True) -> jax.numpy.ndarray
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `file` | `str` | - | Filename (with or without `.npy` extension) |
| `load_from_this_package` | `bool` | `True` | If True, load from built-in dnalib; if False, load from filesystem |

### Load Sources

```mermaid
graph LR
    LOAD["load_dna()"]
    
    LOAD -->|"load_from_this_package=True"| DNALIB["biomakerca/dnalib/<br/>Built-in DNA files"]
    LOAD -->|"load_from_this_package=False"| FS["File System<br/>Custom path"]
    
    DNALIB --> DNA["DNA Array"]
    FS --> DNA
```

### Security Feature

The function explicitly disallows pickle for security reasons:

```python
jp.load(fstream, allow_pickle=False)
```

This prevents arbitrary code execution from untrusted DNA files.

### Example Usage

```python
# Load from built-in dnalib
tiny_dna = load_dna('persistence_1697720583799231923.npy')

# Load from custom path
custom_dna = load_dna('/path/to/my_dna.npy', load_from_this_package=False)
```

**Sources:** [self_organising_systems/biomakerca/utils.py:125-144](), [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:102]()

---

## Cross-Environment DNA Adaptation

DNA evolved in one environment configuration often needs to be adapted when transferred to a different configuration with additional material types or different physics parameters.

### Adaptation Function: `adapt_dna_to_different_basic_logic()`

```mermaid
graph TB
    OLD_DNA["Original DNA<br/>(e.g., persistence config)"]
    OLD_LOGIC["Original BasicAgentLogic<br/>(e.g., 8 material types)"]
    NEW_LOGIC["New BasicAgentLogic<br/>(e.g., 10 material types with LAVA/FIRE)"]
    
    OLD_DNA --> ADAPT["adapt_dna_to_different_basic_logic()"]
    OLD_LOGIC --> ADAPT
    NEW_LOGIC --> ADAPT
    
    ADAPT --> EXTRACT["Extract neural weights<br/>from old DNA"]
    EXTRACT --> EXPAND["Expand input perception layer<br/>to handle new material types"]
    EXPAND --> REPACK["Repack with mutator params<br/>(if present)"]
    REPACK --> NEW_DNA["Adapted DNA<br/>(compatible with new config)"]
    
    style ADAPT fill:#f9f9f9
```

### Use Case: Persistence → Eruption Transfer

The most common use case is transferring DNA from a standard configuration (e.g., persistence with 8 material types) to the eruption configuration (which adds LAVA and FIRE materials):

| Original Environment | Target Environment | Adaptation Required |
|---------------------|-------------------|---------------------|
| Persistence (8 types) | Eruption (10 types: +LAVA, +FIRE) | Yes - expand perception layer |
| Small world (h=16) | Large world (h=72) | No - DNA is resolution-independent |
| BasicMutator | RandomlyAdaptiveMutator | Yes - add mutator parameters |

### Adaptation Example

```python
# Load DNA evolved in persistence environment
old_env_and_config = evm.get_env_and_config(
    "persistence", width_type="landscape", h=16)
old_config = old_env_and_config[1]
old_logic = BasicAgentLogic(old_config, minimal_net=False)

# Load pre-evolved DNA
tiny_dna = load_dna('persistence_1697720583799231923.npy')

# Create new logic for eruption environment (with LAVA/FIRE)
new_config = get_eruption_config()
new_logic = BasicAgentLogic(new_config, minimal_net=False)

# Adapt the DNA
updated_dna = adapt_dna_to_different_basic_logic(
    tiny_dna, old_logic, new_logic)

# Now ready to use in eruption environment
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:78](), [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:164-171]()

### What Gets Adapted

The adaptation process modifies:

1. **Perception Input Layers**: Expanded to handle additional material types in the perception field
2. **Network Dimensions**: Adjusted if the environment type definition changes
3. **Parameter Packing**: Restructured if mutator type changes

The adaptation does **not** modify:
- Core behavioral weights (learned strategies are preserved)
- Hidden layer representations
- Output layer strategies

---

## The dnalib System

The `dnalib` directory contains curated, pre-evolved DNA files that can be used as starting points or for demonstrations.

### dnalib Structure

```mermaid
graph TD
    BIOMAKERCA["biomakerca/"]
    BIOMAKERCA --> DNALIB["dnalib/"]
    
    DNALIB --> DNA1["persistence_*.npy<br/>persistence_*.txt"]
    DNALIB --> DNA2["eruption_*.npy<br/>eruption_*.txt"]
    DNALIB --> DNA3["other configurations..."]
    
    DNA1 --> META1["Metadata: config, logic, mutator"]
    DNA2 --> META2["Metadata: config, logic, mutator"]
```

### Accessing dnalib DNA

The `load_dna()` function uses Python's `pkg_resources` module to access dnalib files:

```python
resource_package = "self_organising_systems"
resource_path = '/'.join(("biomakerca", "dnalib", file))
fstream = pkg_resources.resource_stream(resource_package, resource_path)
```

This allows DNA files to be bundled with the package installation and accessed from anywhere.

### Common dnalib Files

| File | Description |
|------|-------------|
| `persistence_1697720583799231923.npy` | DNA evolved for persistence configuration in small worlds (h=16) |

**Sources:** [self_organising_systems/biomakerca/utils.py:138-142](), [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:102]()

---

## Common Usage Patterns

### Pattern 1: Save After Meta-Evolution

```mermaid
sequenceDiagram
    participant EXP as Experiment
    participant PGPE as PGPE Solver
    participant SAVE as save_dna()
    participant DISK as File System
    
    EXP->>PGPE: Run evolution for N generations
    PGPE->>EXP: Return best_params
    EXP->>SAVE: save_dna(best_params, config, ...)
    SAVE->>DISK: Write .npy file
    SAVE->>DISK: Write .txt metadata
    SAVE->>EXP: Return file identifier
```

Used in evolution notebooks after completing PGPE optimization:

```python
# After evolution completes
best_dna = solver.best_params
file_id = save_dna(
    best_dna,
    "persistence", 
    config, 
    agent_logic, 
    mutator,
    notes="Fitness: %.2f" % max_fitness
)
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:582]()

---

### Pattern 2: Load and Test in New Environment

```mermaid
sequenceDiagram
    participant LOAD as load_dna()
    participant ADAPT as adapt_dna_to_different_basic_logic()
    participant MUTATOR as Mutator
    participant SIM as Simulation
    
    LOAD->>LOAD: Load DNA from dnalib
    LOAD->>ADAPT: Pass to adaptation
    ADAPT->>ADAPT: Expand for new materials
    ADAPT->>MUTATOR: Initialize mutator params
    MUTATOR->>SIM: Create N_MAX_PROGRAMS copies
    SIM->>SIM: Run simulation with mutation
```

Used to test evolved DNA in new scenarios:

```python
# Load pre-evolved DNA
tiny_dna = load_dna('persistence_1697720583799231923.npy')

# Adapt to new environment (if needed)
updated_dna = adapt_dna_to_different_basic_logic(
    tiny_dna, old_logic, new_logic)

# Initialize mutator for this DNA
mutator = RandomlyAdaptiveMutator(init_sd=1e-3, change_perc=0.2)
ku, key = jr.split(key)
init_dna = mutator.initialize(ku, updated_dna)

# Create program pool
N_MAX_PROGRAMS = 256
programs = jp.repeat(init_dna[None, :], N_MAX_PROGRAMS, axis=0)

# Run simulation
env, programs = run_eruption_env(
    key, config, programs, env, agent_logic, mutator, n_steps=50000)
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:164-171](), [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:454-465]()

---

### Pattern 3: Extract DNA from Live Simulation

Extract surviving programs from a running simulation for later use:

```python
def extract_alive_agents_sorted(env, programs):
    """Extract living agent programs from environment."""
    aid_flat = env.agent_id_grid.flatten()
    is_agent_flat = config.etd.is_agent_fn(env.type_grid).flatten()
    n_alive_per_id = jax.ops.segment_sum(
        is_agent_flat, aid_flat, num_segments=programs.shape[0])
    
    alive_mask = n_alive_per_id > 0
    alive_programs = programs[alive_mask]
    return alive_programs

# Extract and save
alive_programs = extract_alive_agents_sorted(env, programs)
for i, program in enumerate(alive_programs):
    save_dna(program, f"survivor_{i}", config, agent_logic, mutator,
             notes=f"Survived eruption test")
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:625-646]()

---

### Pattern 4: Batch Testing Different DNAs

```mermaid
graph LR
    DNALIB["dnalib/ directory"]
    
    DNALIB --> DNA1["DNA 1"]
    DNALIB --> DNA2["DNA 2"]
    DNALIB --> DNA3["DNA N"]
    
    DNA1 --> TEST["test_freq_lava()<br/>test_wave_lava()"]
    DNA2 --> TEST
    DNA3 --> TEST
    
    TEST --> RESULTS["Performance Metrics"]
```

Test multiple DNA variants against challenging scenarios:

```python
# Test leftmost survivor
dna_test = alive_programs[0]
key, ku = jr.split(key)
test_freq_lava(ku, test_env, config, dna_test, agent_logic, mutator)
key, ku = jr.split(key)
test_wave_lava(ku, test_env, config, dna_test, agent_logic, mutator)

# Test rightmost survivor
dna_test = alive_programs[-1]
key, ku = jr.split(key)
test_freq_lava(ku, test_env, config, dna_test, agent_logic, mutator)
key, ku = jr.split(key)
test_wave_lava(ku, test_env, config, dna_test, agent_logic, mutator)
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:657-690]()

---

## Implementation Details

### Security Considerations

The DNA persistence system implements several security measures:

| Measure | Implementation | Purpose |
|---------|----------------|---------|
| No pickle | `allow_pickle=False` in `jp.load()` | Prevent arbitrary code execution from malicious files |
| Binary format | NumPy `.npy` format | Standard, well-tested serialization |
| Metadata separation | Configuration in `.txt`, data in `.npy` | Human-readable config without execution risk |

### Performance Considerations

| Aspect | Implementation | Impact |
|--------|----------------|---------|
| File size | Flat array of float32/float64 values | Typically 10-100 KB per DNA file |
| Load time | Direct memory mapping via NumPy | ~1ms for typical DNA files |
| Storage | Two files per DNA (data + metadata) | Minimal overhead, maximum clarity |

**Sources:** [self_organising_systems/biomakerca/utils.py:107](), [self_organising_systems/biomakerca/utils.py:142-144]()

---

## Best Practices

### When Saving DNA

1. **Use descriptive configuration names**: Clearly indicate the source environment (e.g., "persistence_small", "eruption_test")
2. **Include environment dimensions**: Specify `env_h` and `env_w` for reproducibility
3. **Document fitness/performance**: Use the `notes` field to record achieved fitness, generation count, or special properties
4. **Save metadata objects**: Keep references to `config`, `agent_logic`, and `mutator` used during evolution

### When Loading DNA

1. **Check compatibility**: Verify the loaded DNA is compatible with your target environment's `BasicAgentLogic`
2. **Use adaptation when needed**: Call `adapt_dna_to_different_basic_logic()` if material types differ
3. **Reinitialize mutator params**: If switching mutator types, reinitialize mutator-specific parameters
4. **Test before large experiments**: Quick validation runs can catch compatibility issues early

### DNA File Management

1. **Organize by configuration**: Group DNA files by source environment type
2. **Version metadata**: Include generation number or timestamp in notes
3. **Curate dnalib carefully**: Only add well-tested, high-performing DNA to the package's dnalib
4. **Keep metadata files**: The `.txt` files are essential for understanding DNA provenance

**Sources:** [self_organising_systems/biomakerca/utils.py:71-122]()

---

# Page: Evolution Experiments

# Evolution Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb](self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb)
- [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb](self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb)
- [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb](self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb)
- [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb](self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb)

</details>



This page documents the experimental frameworks for evolving agent programs in the Biomaker CA system. These experiments implement meta-evolution—optimization of the initial agent program parameters (DNA) that define organism behavior before within-simulation evolution begins.

For information about the core simulation engine that these experiments use, see [Simulation Engine and Step Execution](#2.3). For details about the mutation systems that operate during evolution, see [Mutation and Evolution](#2.4). For details about DNA file handling, see [DNA Persistence and Transfer](#2.5).

## Purpose and Scope

Evolution experiments in Biomaker CA optimize agent programs through three primary approaches:

1. **Automated Meta-Evolution**: Using PGPE (Parameter-exploring Policy Gradients) to optimize DNA parameters
2. **Interactive Evolution**: Human-in-the-loop selection of promising organisms
3. **Configuration Testing**: Statistical evaluation of DNA performance across environments

These experiments operate at a different level than within-simulation evolution. They optimize the *starting conditions* (initial DNA) for entire simulation runs, while within-simulation evolution modifies organism DNA through reproduction and mutation.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:9-13](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:9-13](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:9-15]()

## Evolution Approaches Overview

```mermaid
graph TB
    subgraph "Meta-Evolution Objectives"
        OBJ1["Population Sustainability<br/>(total agents over time)"]
        OBJ2["Extinction Avoidance<br/>(survival penalty)"]
        OBJ3["Reproduction Success<br/>(successful spawns)"]
        OBJ4["Human Preference<br/>(aesthetic/behavioral)"]
    end
    
    subgraph "Automated Evolution"
        PGPE["PGPE Solver<br/>evojax.algo.PGPE"]
        EVAL["evaluate_biome()<br/>Fitness evaluation function"]
        FITNESS["Fitness Calculation<br/>tot_agents - death_penalty"]
    end
    
    subgraph "Interactive Evolution"
        PARALLEL["Parallel Candidate<br/>Evaluation (N=8)"]
        USER["Human Selection<br/>ipywidgets buttons"]
        MUTATE["Mutation of Selected<br/>mutator.mutate()"]
    end
    
    subgraph "Configuration Testing"
        VMAP["Vectorized Evaluation<br/>vmap(evaluate_biome)"]
        STATS["Statistical Analysis<br/>mean/std of metrics"]
        VIDEO["Video Generation<br/>mediapy.VideoWriter"]
    end
    
    OBJ1 --> EVAL
    OBJ2 --> EVAL
    OBJ3 --> EVAL
    OBJ4 --> USER
    
    PGPE --> EVAL
    EVAL --> FITNESS
    FITNESS --> PGPE
    
    PARALLEL --> USER
    USER --> MUTATE
    MUTATE --> PARALLEL
    
    VMAP --> STATS
    VMAP --> VIDEO
```

**Diagram: Evolution Experiment Architecture**

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:140-236](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:144-307](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:409-522]()

## Core Evaluation Function

All evolution experiments rely on `evaluate_biome()`, a JIT-compiled function that simulates a complete biome lifecycle and returns fitness metrics.

### Function Signature and Implementation

```python
@partial(jit, static_argnames=["config", "agent_logic", "mutator", "n_steps", "n_max_programs"])
def evaluate_biome(key, st_env, config, agent_logic, mutator, n_steps,
                   init_program=None, n_max_programs=128)
```

**Key characteristics:**
- **JIT-compiled** for performance: all arguments except `key`, `st_env`, and `init_program` are static
- **Accumulates population metrics** over the entire simulation duration
- **Returns two values**: `(tot_agents_n, is_extinct)`
- Uses `jax.lax.fori_loop` for efficient iteration

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:150-181](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:436-467]()

### Evaluation Loop Structure

```mermaid
graph LR
    subgraph "evaluate_biome Body Loop"
        INIT["Initialize Programs<br/>agent_logic.initialize<br/>or use init_program"]
        LOOP["fori_loop(0, n_steps)"]
        BODY["body_f(i, carry)"]
        STEP["step_env()<br/>Simulate one step"]
        COUNT["count_agents_f()<br/>Sum agent population"]
        ACCUM["Accumulate tot_agents_n"]
        CHECK["Check extinction<br/>count == 0"]
    end
    
    INIT --> LOOP
    LOOP --> BODY
    BODY --> STEP
    STEP --> COUNT
    COUNT --> ACCUM
    ACCUM --> BODY
    LOOP --> CHECK
```

**Diagram: evaluate_biome Execution Flow**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `key` | `PRNGKey` | Random number generation seed |
| `st_env` | `EnvState` | Starting environment state |
| `config` | `EnvConfig` | Environment configuration |
| `agent_logic` | `AgentLogic` | Neural network architecture |
| `mutator` | `Mutator` | Mutation strategy |
| `n_steps` | `int` | Number of simulation steps |
| `init_program` | `Array` | Initial DNA (optional) |
| `n_max_programs` | `int` | Maximum unique organisms |

**Returns:**
- `tot_agents_n`: Cumulative agent count across all steps
- `is_extinct`: Binary flag indicating population extinction

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:154-181](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:358-385]()

## Automated Meta-Evolution with PGPE

PGPE (Parameter-exploring Policy Gradients) is an evolutionary strategy from the EvoJAX library that optimizes DNA parameters by sampling from a Gaussian distribution and updating based on fitness.

### PGPE Solver Configuration

```python
from evojax.algo import PGPE

solver = PGPE(
    pop_size=32,                      # Population size per generation
    param_size=init_program.shape[0], # DNA dimensionality
    optimizer='adam',                 # Gradient optimizer
    center_learning_rate=0.001,       # Mean update rate
    stdev_learning_rate=0.001,        # Variance update rate
    stdev_max_change=0.002,           # Maximum variance change
    seed=ku[0],                       # Random seed
    init_params=init_program,         # Initial DNA mean
    init_stdev=0.001,                 # Initial variance
)
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:192-219](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:478-505]()

### Fitness Function Design

The fitness function combines multiple objectives:

```python
death_penalty = 1e6 * n_steps // 1000

def v_fitness_f(key, v_params):
    tot_agents_n, num_deaths = vmap(partial(
        evaluate_biome, st_env=st_env, config=config, agent_logic=agent_logic,
        mutator=mutator, n_steps=n_steps, n_max_programs=n_max_programs))(
            jr.split(key, pop_size), init_program=v_params)
    fitness = tot_agents_n - num_deaths * death_penalty
    return fitness
```

**Fitness components:**
1. **Population size**: Total agent count across all timesteps (`tot_agents_n`)
2. **Extinction penalty**: Large negative value if population dies out (`death_penalty`)
3. **Scale**: Death penalty is scaled by simulation length to maintain consistent pressure

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:221-232](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:507-518]()

### Evolution Training Loop

```mermaid
graph TD
    START["Initialize PGPE solver<br/>with random DNA"]
    ASK["solver.ask()<br/>Sample pop_size candidates"]
    EVAL["v_fitness_f()<br/>Evaluate all candidates<br/>in parallel (vmap)"]
    TELL["solver.tell(fitness)<br/>Update distribution"]
    LOG["Log mean/max fitness<br/>Plot progress"]
    CHECK{Converged?}
    EXTRACT["solver.best_params<br/>Extract best DNA"]
    
    START --> ASK
    ASK --> EVAL
    EVAL --> TELL
    TELL --> LOG
    LOG --> CHECK
    CHECK -->|No| ASK
    CHECK -->|Yes| EXTRACT
```

**Diagram: PGPE Training Loop**

**Training parameters commonly used:**
- **Generations**: 30-100 iterations
- **Population size**: 32-64 candidates per generation
- **Evaluation steps**: 1,000-15,000 simulation steps
- **Reduced program count**: 64 programs during evaluation (vs 128 during final runs) for speed

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:239-266](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:532-552]()

### Result Evaluation and Visualization

After training, the best DNA is evaluated statistically:

```python
n_reps = 16
b_tot_agents_n, b_is_extinct = jit(vmap(partial(
    evaluate_biome, st_env=st_env, config=config, agent_logic=agent_logic,
    mutator=mutator, n_steps=n_steps, init_program=solver.best_params)))(
        jr.split(ku, n_reps))
```

Video generation with adaptive frame rates:

```python
programs = jp.repeat(solver.best_params[None,:], N_MAX_PROGRAMS, axis=0)

when_to_double_speed = [100, 200, 300, 400, 500]  # Frame numbers
steps_per_frame = 2  # Initial speed

# Video loop dynamically adjusts steps_per_frame
for i in tqdm.trange(n_frames):
    if i in when_to_double_speed:
        steps_per_frame *= 2
    for j in range(steps_per_frame):
        env, programs = step_env(...)
    video.add_image(make_frame(env, step, steps_per_frame))
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:279-296](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:312-373]()

## Interactive Evolution

Interactive evolution replaces automated fitness functions with human aesthetic or behavioral preferences.

### Candidate Generation and Display

```mermaid
graph TB
    subgraph "Initialization"
        INIT["Initialize N_CANDIDATES<br/>random programs<br/>N=8 typical"]
        VENV["Create vectorized<br/>environment states<br/>tree_map with repeat"]
    end
    
    subgraph "Evaluation Phase"
        VSTEP["v_step_env()<br/>Parallel simulation<br/>vmap over candidates"]
        VGRAB["v_grab_images()<br/>Extract video frames<br/>for all candidates"]
        MOSAIC["compose_mosaic()<br/>Tile images in grid<br/>with reproduction counts"]
        SHOW["media.show_video()<br/>Display candidate grid"]
    end
    
    subgraph "Selection Phase"
        BUTTONS["ipywidgets buttons<br/>One per candidate"]
        WAIT["yield_for_change()<br/>Wait for user click"]
        SELECT["Extract chosen_idx<br/>from button.description"]
    end
    
    subgraph "Mutation Phase"
        EXTRACT["Get chosen_program<br/>programs[chosen_idx]"]
        VMUTATE["vmap(mutator.mutate)<br/>Create N new variants"]
        REPEAT["Repeat from<br/>Evaluation Phase"]
    end
    
    INIT --> VENV
    VENV --> VSTEP
    VSTEP --> VGRAB
    VGRAB --> MOSAIC
    MOSAIC --> SHOW
    SHOW --> BUTTONS
    BUTTONS --> WAIT
    WAIT --> SELECT
    SELECT --> EXTRACT
    EXTRACT --> VMUTATE
    VMUTATE --> VSTEP
```

**Diagram: Interactive Evolution Workflow**

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:149-307]()

### Vectorized Environment Execution

The interactive system evaluates multiple candidates in parallel:

```python
# Create vectorized starting environments
v_st_env = tree_map(lambda x: jp.repeat(x[None,:], N_CANDIDATES, axis=0), st_env)

# Vectorized step function
@jit
def v_step_env(key, v_env, programs):
    return vmap(partial(
        step_env, config=config, agent_logic=agent_logic, do_reproduction=True,
        mutate_programs=False, intercept_reproduction=True,
        min_repr_energy_requirement=min_repr_energy_requirement))(
            jr.split(key, N_CANDIDATES), v_env, programs=programs[:,None])
```

**Key features:**
- Uses `tree_map` to replicate environment state for each candidate
- Programs have shape `[N_CANDIDATES, param_size]`
- Returns `[N_CANDIDATES]` reproduction counts for fitness display

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:196-218]()

### User Interface Implementation

```python
# Create UI buttons
button_list = []
for i in range(0, N_CANDIDATES):
    button = widgets.Button(description="agent %d" % (i+1))
    button_list.append(button)

buttons = widgets.VBox([
    widgets.HBox(button_list[:N_CANDIDATES//2]),
    widgets.HBox(button_list[N_CANDIDATES//2:])])

# Generator-based event handling
@yield_for_change(button_list, 'description')
def f():
    while True:
        # Run simulation and display video
        # ...
        x = yield  # Wait for button click
        chosen_idx = int(x.description.split(" ")[-1])-1
        chosen_program = programs[chosen_idx]
        # Mutate and continue
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:245-307]()

### Mosaic Visualization

Candidates are displayed in a grid with metadata:

```python
def compose_mosaic(v_imgs, v_tot_n_successful_repr, selected_idx=None):
    v_pad_imgs = np.pad(v_imgs, ((0,0), (1,1), (1,1), (0,0)), 
                        mode="constant", constant_values=1.)
    wrt_imgs = []
    for i,(pad_img, n_repr) in enumerate(zip(v_pad_imgs, v_tot_n_successful_repr)):
        if i == selected_idx:
            # Green border for selected candidate
            clr = np.array([0., 1., 0.])
            pad_img[0,:] = clr
            pad_img[-1,:] = clr
            pad_img[:,0] = clr
            pad_img[:,-1] = clr
        wrt_imgs.append(pad_text(zoom(pad_img, 3), "N repr: %d" % n_repr))
    return tile2d(wrt_imgs, w=N_CANDIDATES//2)
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:220-235]()

## Configuration Testing and Statistical Analysis

Configuration testing evaluates evolved or pre-existing DNA across multiple random seeds to measure robustness.

### Vectorized Batch Evaluation

```python
n_reps = 16
key = jr.PRNGKey(123)

b_tot_agents_n, b_is_extinct = jit(vmap(partial(
    evaluate_biome, st_env=st_env, config=config, agent_logic=agent_logic,
    mutator=mutator, n_steps=n_steps, init_program=solver.best_params)))(
        jr.split(key, n_reps))

print("Total number of agents", b_tot_agents_n.mean(), b_tot_agents_n.std())
print("Extinction events", b_is_extinct.mean(), b_is_extinct.std())
```

**Metrics collected:**
- **Mean population**: Average `tot_agents_n` across replicates
- **Population variance**: Standard deviation of `tot_agents_n`
- **Extinction rate**: Proportion of runs that go extinct
- **Runtime**: Time required for batch evaluation

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:286-296](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:396-412]()

### Video Generation with Adaptive Speed

All experiment notebooks include video generation utilities:

```python
def visualize_run(key, programs, agent_logic, mutator, st_env, config, n_steps,
                  init_steps_per_frame=2,
                  when_to_double_speed=[100, 500, 1000, 2000, 5000],
                  fps=20,
                  zoom_sz=40):
    env = st_env
    steps_per_frame = init_steps_per_frame
    
    with media.VideoWriter(out_file, shape=frame.shape[:2], fps=fps, crf=18) as video:
        for i in tqdm.trange(n_steps):
            if i in when_to_double_speed:
                steps_per_frame *= 2
            
            key, ku = jr.split(key)
            env, programs = step_env(ku, env, config, agent_logic, programs, 
                                     do_reproduction=True, mutate_programs=True, 
                                     mutator=mutator)
            
            if i % steps_per_frame == 0:
                video.add_image(make_frame(env))
```

**Video parameters:**

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `init_steps_per_frame` | 2-4 | Initial simulation speed |
| `when_to_double_speed` | `[100, 500, 1000, ...]` | Frame numbers to double speed |
| `fps` | 20 | Video playback rate |
| `zoom_sz` | 4-40 | Pixel replication factor |
| `crf` | 18 | Video compression quality |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:109-137](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:312-373]()

## Cross-Environment DNA Transfer

Evolved DNA can be adapted to different environment configurations:

```python
from self_organising_systems.biomakerca.agent_logic import adapt_dna_to_different_basic_logic

# Original environment
old_env_and_config = evm.get_env_and_config("persistence", width_type="landscape", h=16)
old_config = old_env_and_config[1]
old_logic = BasicAgentLogic(old_config, minimal_net=False)

# New environment (e.g., with eruption extension)
new_config = get_eruption_config()
new_logic = BasicAgentLogic(new_config, minimal_net=False)

# Adapt DNA to new environment
updated_dna = adapt_dna_to_different_basic_logic(tiny_dna, old_logic, new_logic)
```

This function handles:
- **Environment type changes**: Adding/removing material types (e.g., LAVA, FIRE)
- **Perception size differences**: Different state vector dimensionality
- **Network architecture**: Adjusting weight matrices for new input/output sizes

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:146-172]()

## Small Worlds Evolution

The Small Worlds experiment evolves organisms in constrained environments (h=16) and tests generalization:

### Environment Scaling

```python
ec_id = "persistence"
env_width_type = "landscape"
h = 16  # Small world height (vs standard 72)

env_and_config = evm.get_env_and_config(ec_id, width_type=env_width_type, h=h)
st_env, config = env_and_config
```

**Experiment phases:**
1. **Evolution in small worlds**: Train with h=16 landscapes
2. **Testing at original scale**: Evaluate with h=72
3. **Widening experiments**: Test with w*4 landscape width
4. **Cross-environment transfer**: Adapt to eruption configuration

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:150-173](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1010-1033]()

### Comparison of Multiple Configurations

```python
agent_logics = [
    BasicAgentLogic(config, minimal_net=True),
    BasicAgentLogic(config, minimal_net=False),
    BasicAgentLogic(config, minimal_net=True),
    BasicAgentLogic(config, minimal_net=False)
]

mutators = [
    BasicMutator(sd=1e-2, change_perc=0.2),
    BasicMutator(sd=1e-3, change_perc=0.2),
    RandomlyAdaptiveMutator(init_sd=1e-3, change_perc=0.2),
    RandomlyAdaptiveMutator(init_sd=1e-3, change_perc=0.2),
]

# Run all configurations in parallel, tiled video output
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:217-302]()

## Petri Dish Evolution

Petri dish experiments optimize for controlled population sizes:

### Target-Based Fitness

```python
n_agent_target = 50  # Desired population size
min_repr_energy_requirement = (config.dissipation_per_step * 4) + config.specialize_cost * 2

def fitness_f(key, program):
    def body_f(i, carry):
        key, env, fit = carry
        new_env, n_successful_repr = step_env(
            keyused, env, config, agent_logic, program[None,:], 
            do_reproduction=True, mutate_programs=False, 
            intercept_reproduction=True,
            min_repr_energy_requirement=min_repr_energy_requirement)
        
        n_agent_fit = -jp.abs(n_agent_target - count_agents_f(new_env, config.etd))
        repr_fit = n_successful_repr * n_agent_target * 4
        
        fit = fit + n_agent_fit + repr_fit
        return key, new_env, fit
```

**Fitness components:**
1. **Population distance**: Negative absolute difference from target (`-|target - actual|`)
2. **Reproduction bonus**: Reward successful spawns (scaled by target * 4)
3. **No mutation**: Programs remain static (`mutate_programs=False`)

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1157-1233]()

## Key Code Entities Reference

```mermaid
graph TB
    subgraph "Evolution Loop Functions"
        EVAL["evaluate_biome()<br/>e2e_evolution.ipynb:154"]
        VFIT["v_fitness_f()<br/>e2e_evolution.ipynb:224"]
        COUNT["count_agents_f()<br/>e2e_evolution.ipynb:151"]
    end
    
    subgraph "PGPE Integration"
        PGPE_IMPORT["evojax.algo.PGPE"]
        ASK["solver.ask()"]
        TELL["solver.tell(fitness)"]
        BEST["solver.best_params"]
    end
    
    subgraph "Interactive Evolution"
        VSTEP["v_step_env()<br/>interactive_evolution.ipynb:213"]
        MOSAIC["compose_mosaic()<br/>interactive_evolution.ipynb:220"]
        YIELD["yield_for_change()<br/>interactive_evolution.ipynb:175"]
    end
    
    subgraph "Visualization"
        VIZRUN["visualize_run()<br/>evolving_in_small_worlds.ipynb:109"]
        MAKEFRAME["make_frame()"]
        VIDEOWRITER["mediapy.VideoWriter"]
    end
    
    subgraph "DNA Operations"
        ADAPT["adapt_dna_to_different_basic_logic<br/>agent_logic.py"]
        SAVE["save_dna()<br/>utils.py"]
        LOAD["load_dna()<br/>utils.py"]
    end
    
    EVAL --> VFIT
    COUNT --> EVAL
    
    VFIT --> PGPE_IMPORT
    PGPE_IMPORT --> ASK
    ASK --> TELL
    TELL --> BEST
    
    VSTEP --> MOSAIC
    MOSAIC --> YIELD
    
    VIZRUN --> MAKEFRAME
    MAKEFRAME --> VIDEOWRITER
    
    ADAPT --> SAVE
    LOAD --> ADAPT
```

**Diagram: Key Functions and Their Relationships**

### Function Summary Table

| Function | Location | Parameters | Returns | Purpose |
|----------|----------|------------|---------|---------|
| `evaluate_biome` | All notebooks | `key, st_env, config, agent_logic, mutator, n_steps, init_program, n_max_programs` | `(tot_agents_n, is_extinct)` | Simulate and evaluate fitness |
| `v_fitness_f` | PGPE notebooks | `key, v_params` | `fitness` array | Vectorized fitness for population |
| `count_agents_f` | All notebooks | `env, etd` | `int` | Count living agents |
| `v_step_env` | interactive_evolution | `key, v_env, programs` | `(v_env, v_n_repr)` | Parallel candidate simulation |
| `compose_mosaic` | interactive_evolution | `v_imgs, v_tot_n_successful_repr, selected_idx` | `image` | Tile candidate grid |
| `visualize_run` | evolving_in_small_worlds | `key, programs, agent_logic, mutator, st_env, config, n_steps, ...` | None (saves video) | Generate evolution video |
| `adapt_dna_to_different_basic_logic` | agent_logic.py | `dna, old_logic, new_logic` | `adapted_dna` | Transfer DNA between configs |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:150-181](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:204-235](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:109-137](), [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:169-171]()

## Experimental Parameters

### Common Configuration Values

| Parameter | Typical Range | Purpose | Location |
|-----------|---------------|---------|----------|
| `N_MAX_PROGRAMS` | 64-256 | Maximum unique organisms | All notebooks |
| `pop_size` | 32-64 | PGPE population size | PGPE notebooks |
| `n_steps` | 1000-15000 | Evaluation duration | All notebooks |
| `death_penalty` | `1e6 * n_steps // 1000` | Extinction cost | PGPE notebooks |
| `center_learning_rate` | 0.001 | PGPE mean update rate | PGPE notebooks |
| `stdev_learning_rate` | 0.001 | PGPE variance update rate | PGPE notebooks |
| `init_stdev` | 0.001 | Initial parameter variance | PGPE notebooks |
| `n_reps` | 16 | Statistical evaluation runs | All notebooks |
| `N_CANDIDATES` | 8 | Interactive evolution options | interactive_evolution |
| `fps` | 20 | Video frame rate | All notebooks |
| `zoom_sz` | 4-40 | Pixel magnification | All notebooks |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:192-235](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:161-173](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:478-505]()

### Environment Size Configurations

| Name | Typical Height | Width Calculation | Use Case |
|------|----------------|-------------------|----------|
| `petri` | 72 | Fixed (circular) | Controlled experiments |
| `landscape` | 72 | `h * 16 / 9` | Standard evolution |
| `small_landscape` | 16-36 | `h * 16 / 9` | Fast iteration |
| `wide` | 72 | `h * 2` | Spatial experiments |
| Custom | Variable | Explicit value | Cross-environment tests |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:157-164](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:125-127]()

## Workflow Summary

```mermaid
graph LR
    subgraph "Setup"
        CONFIG["Select ec_id<br/>('persistence', 'pestilence', etc)"]
        LOGIC["Initialize BasicAgentLogic<br/>(minimal or extended)"]
        MUT["Initialize Mutator<br/>(BasicMutator or RandomlyAdaptiveMutator)"]
    end
    
    subgraph "Evolution"
        AUTO["Automated PGPE<br/>30-100 generations"]
        INTER["Interactive Selection<br/>User-driven"]
    end
    
    subgraph "Evaluation"
        STAT["Statistical Testing<br/>vmap(evaluate_biome)"]
        VID["Video Generation<br/>visualize_run()"]
        SAVE["Save DNA<br/>save_dna()"]
    end
    
    subgraph "Transfer"
        ADAPT["Adapt to New Config<br/>adapt_dna_to_different_basic_logic"]
        RETEST["Re-evaluate<br/>in new environment"]
    end
    
    CONFIG --> LOGIC
    LOGIC --> MUT
    MUT --> AUTO
    MUT --> INTER
    AUTO --> STAT
    INTER --> STAT
    STAT --> VID
    VID --> SAVE
    SAVE --> ADAPT
    ADAPT --> RETEST
```

**Diagram: Typical Experiment Workflow**

**Sources:** All referenced notebooks demonstrate variations of this workflow

---

# Page: Small Worlds Evolution

# Small Worlds Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb](self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb)
- [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb](self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb)

</details>



## Purpose and Scope

This page documents the Small Worlds Evolution experimental approach demonstrated in [evolving_in_small_worlds.ipynb](). This notebook explores PGPE-based meta-evolution of agent programs in constrained "small world" environments with reduced spatial dimensions (height=16 instead of the standard height=72). The approach tests whether organisms can evolve to be viable in extremely limited spaces and subsequently transfer their learned behaviors to larger environments.

For information about other evolution approaches, see [End-to-End Meta-Evolution](#3.2), [Petri Dish Evolution](#3.3), and [Interactive Evolution](#3.4). For details on DNA persistence and cross-environment transfer, see [DNA Persistence and Transfer](#2.5).

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1-31]()

## Overview

Small Worlds Evolution addresses the challenge of evolving stable biomes in spatially constrained environments. The notebook uses the `persistence` configuration by default but supports experimentation with other environment types. The key innovation is evolving programs in environments with height=16 (versus the standard 72), creating extreme spatial pressure that encourages compact, efficient organism designs.

The approach uses PGPE (Policy Gradients with Parameter-based Exploration) from the EvoJAX library to perform meta-evolution of initial agent programs. Unlike within-simulation evolution where organisms mutate and reproduce, meta-evolution optimizes the starting DNA that all organisms share before they begin mutating within the simulation.

```mermaid
graph TD
    subgraph "Small World Constraints"
        SMALLENV["Small Environment<br/>h=16, w=landscape ratio"]
        SPATIAL["Spatial Pressure<br/>Limited vertical space"]
        RESOURCE["Resource Constraints<br/>Less total available space"]
    end
    
    subgraph "Meta-Evolution Process"
        PGPE["PGPE Solver<br/>Population-based optimization"]
        FITNESS["evaluate_biome<br/>Fitness evaluation function"]
        DNA["Evolved DNA<br/>Optimized initial programs"]
    end
    
    subgraph "Validation"
        WIDEN["Test in Wider Environments<br/>w*4 expansion"]
        ERUPTION["Test in Eruption Config<br/>LAVA/FIRE materials"]
        TRANSFER["adapt_dna_to_different_basic_logic"]
    end
    
    SMALLENV --> SPATIAL
    SMALLENV --> RESOURCE
    SPATIAL --> FITNESS
    RESOURCE --> FITNESS
    
    PGPE --> FITNESS
    FITNESS --> DNA
    
    DNA --> WIDEN
    DNA --> ERUPTION
    ERUPTION --> TRANSFER
```

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:8-31](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:150-173]()

## Environment Configuration

The notebook provides flexible environment configuration with specific focus on small spatial dimensions:

| Parameter | Small Worlds Value | Standard Value | Purpose |
|-----------|-------------------|----------------|---------|
| `h` (height) | 16 | 72 | Vertical dimension constraint |
| `env_width_type` | "landscape" | "landscape" | Maintains aspect ratio |
| `ec_id` | "persistence" | varies | Configuration identifier |
| `N_MAX_PROGRAMS` | 128 | 128-256 | Maximum unique organisms |

The environment setup uses `evm.get_env_and_config()` to create environments with the specified dimensions. The landscape width type automatically calculates width based on height to maintain a 16:9 aspect ratio.

```mermaid
graph LR
    subgraph "Configuration Selection"
        ECID["ec_id='persistence'"]
        WIDTH["env_width_type='landscape'"]
        HEIGHT["h=16"]
    end
    
    subgraph "get_env_and_config"
        CREATE["evm.get_env_and_config"]
        STENV["st_env<br/>Environment state"]
        CONFIG["config<br/>EnvConfig object"]
    end
    
    subgraph "Agent Setup"
        LOGIC["BasicAgentLogic<br/>minimal_net or extended"]
        MUTATOR["BasicMutator or<br/>RandomlyAdaptiveMutator"]
    end
    
    ECID --> CREATE
    WIDTH --> CREATE
    HEIGHT --> CREATE
    
    CREATE --> STENV
    CREATE --> CONFIG
    
    CONFIG --> LOGIC
    CONFIG --> MUTATOR
```

The agent logic configuration allows choosing between:
- **minimal_net**: Smaller neural network (fewer parameters)
- **extended**: Larger neural network (more expressive)

The mutator configuration allows choosing between:
- **BasicMutator**: Fixed standard deviation (sd=1e-2 or 1e-3)
- **RandomlyAdaptiveMutator**: Adaptive standard deviation starting at init_sd=1e-3

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:150-173](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:324-331]()

## PGPE Meta-Evolution Algorithm

The notebook uses PGPE (Policy Gradients with Parameter-based Exploration) from EvoJAX to optimize initial agent programs. PGPE maintains a Gaussian distribution over program parameters and evolves the distribution's mean and standard deviation rather than individual programs.

### PGPE Solver Configuration

The PGPE solver is initialized with specific hyperparameters:

```
PGPE(
    pop_size=32,                    # Population size for evaluation
    param_size=init_program.shape[0], # Flattened program parameters
    optimizer='adam',               # Adam optimizer for distribution updates
    center_learning_rate=0.001,    # Learning rate for mean
    stdev_learning_rate=0.001,     # Learning rate for std dev
    stdev_max_change=0.002,        # Maximum std dev change per step
    init_stdev=0.001,              # Initial standard deviation
)
```

```mermaid
graph TD
    subgraph "PGPE Initialization"
        INITPROG["agent_logic.initialize<br/>Random initial program"]
        MUTINIT["mutator.initialize<br/>Add mutator parameters"]
        SOLVER["PGPE solver<br/>pop_size=32"]
    end
    
    subgraph "Evolution Loop (30 iterations)"
        ASK["solver.ask()<br/>Sample pop_size programs"]
        EVAL["v_fitness_f<br/>Vectorized evaluation"]
        TELL["solver.tell(fitness)<br/>Update distribution"]
    end
    
    subgraph "Fitness Computation"
        VMAP["vmap(evaluate_biome)<br/>Parallel evaluation"]
        SIMRUN["Run n_steps simulation<br/>Track total agents"]
        EXTINCTION["Check extinction<br/>Apply death penalty"]
    end
    
    INITPROG --> MUTINIT
    MUTINIT --> SOLVER
    SOLVER --> ASK
    
    ASK --> EVAL
    EVAL --> VMAP
    VMAP --> SIMRUN
    SIMRUN --> EXTINCTION
    EXTINCTION --> TELL
    TELL --> ASK
```

The evolution loop runs for a configurable number of iterations (typically 30), with each iteration:
1. **Ask**: Sample `pop_size` (32) candidate programs from current distribution
2. **Evaluate**: Run each program through `evaluate_biome` in parallel
3. **Tell**: Update distribution parameters based on fitness values

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:478-522](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:532-552]()

## Fitness Evaluation System

The core fitness evaluation is performed by the `evaluate_biome` function, which is JIT-compiled for performance and runs a complete simulation to assess program viability.

### evaluate_biome Function

```mermaid
graph TD
    subgraph "Function Signature"
        KEY["key: PRNGKey"]
        STENV["st_env: Environment"]
        CONFIG["config: EnvConfig"]
        LOGIC["agent_logic: BasicAgentLogic"]
        MUTATOR["mutator: Mutator"]
        NSTEPS["n_steps: int (5000-15000)"]
        INITPROG["init_program: Optional array"]
    end
    
    subgraph "Program Initialization"
        CHECK{"init_program<br/>provided?"}
        RANDOM["vmap(agent_logic.initialize)<br/>Random programs"]
        REPEAT["jp.repeat(init_program)<br/>Replicate n_max_programs times"]
    end
    
    subgraph "Simulation Loop (fori_loop)"
        STEP["step_env<br/>do_reproduction=True<br/>mutate_programs=True"]
        COUNT["count_agents_f<br/>etd.is_agent_fn"]
        ACCUMULATE["tot_agents_n += count"]
    end
    
    subgraph "Return Values"
        TOTAGENTS["tot_agents_n<br/>Sum of agent counts"]
        EXTINCT["is_extinct<br/>Final population == 0"]
    end
    
    KEY --> CHECK
    STENV --> CHECK
    CONFIG --> CHECK
    NSTEPS --> STEP
    
    CHECK -->|No| RANDOM
    CHECK -->|Yes| REPEAT
    RANDOM --> STEP
    REPEAT --> STEP
    
    STEP --> COUNT
    COUNT --> ACCUMULATE
    ACCUMULATE --> STEP
    
    ACCUMULATE --> TOTAGENTS
    COUNT --> EXTINCT
```

### Fitness Calculation

The fitness function combines two components:

```
fitness = tot_agents_n - num_deaths * death_penalty
```

Where:
- `tot_agents_n`: Sum of agent counts across all simulation steps
- `num_deaths`: Binary indicator (1 if extinct, 0 otherwise) 
- `death_penalty`: Large penalty value (`1e6 * n_steps / 1000`)

This formulation strongly penalizes extinction while rewarding sustained population levels. The death penalty scales with simulation length to maintain consistent selective pressure.

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:436-468](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:508-518]()

## Evolution Workflow

The complete meta-evolution workflow involves multiple stages with different simulation lengths:

### Standard Evolution Pipeline

```mermaid
graph TD
    subgraph "Stage 1: 5000 Steps"
        INIT5K["Initialize PGPE<br/>n_steps=5000"]
        EVOLVE5K["Run 30 iterations<br/>death_penalty=5e6"]
        BEST5K["solver.best_params<br/>Best evolved program"]
    end
    
    subgraph "Stage 2: 10000 Steps"
        INIT10K["Re-initialize PGPE<br/>n_steps=10000"]
        EVOLVE10K["Run 30 iterations<br/>death_penalty=10e6"]
        BEST10K["solver.best_params<br/>Longer-term stability"]
    end
    
    subgraph "Stage 3: 15000 Steps"
        INIT15K["Re-initialize PGPE<br/>n_steps=15000"]
        EVOLVE15K["Run 30 iterations<br/>death_penalty=15e6"]
        BEST15K["solver.best_params<br/>Maximum stability"]
    end
    
    subgraph "Visualization"
        VIS["visualize_run<br/>Generate video.mp4"]
        ZOOM["zoom_sz=40<br/>Upscale for visibility"]
        ADAPTIVE["Adaptive frame rate<br/>Double speed at milestones"]
    end
    
    INIT5K --> EVOLVE5K
    EVOLVE5K --> BEST5K
    BEST5K --> INIT10K
    
    INIT10K --> EVOLVE10K
    EVOLVE10K --> BEST10K
    BEST10K --> INIT15K
    
    INIT15K --> EVOLVE15K
    EVOLVE15K --> BEST15K
    
    BEST15K --> VIS
    VIS --> ZOOM
    ZOOM --> ADAPTIVE
```

The progressive increase in simulation length (5000 → 10000 → 15000 steps) allows evolution to first find viable solutions quickly, then refine them for longer-term stability. Each stage can be run independently, though later stages benefit from starting with programs pre-adapted to shorter simulations.

### Adaptive Video Generation

The `visualize_run` function creates videos with dynamically adjusting playback speed:

| Step Range | Steps Per Frame | Effective Speed |
|------------|-----------------|-----------------|
| 0-100 | 2 | 1x |
| 100-500 | 4 | 2x |
| 500-1000 | 8 | 4x |
| 1000-2000 | 16 | 8x |
| 2000-5000 | 32 | 16x |
| 5000+ | 64 | 32x |

This adaptive speed allows viewers to observe early critical dynamics in detail while compressing later stable periods.

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:409-553](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:109-137](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:587-627]()

## Testing in Expanded Environments

A key validation test is transferring evolved DNA from small worlds (h=16) to wider environments (w×4) to assess generalization:

```mermaid
graph LR
    subgraph "Training Environment"
        SMALL["h=16<br/>w=landscape(16)<br/>Constrained space"]
        EVOLVE["PGPE Evolution<br/>30 iterations"]
        DNA["solver.best_params<br/>Evolved DNA"]
    end
    
    subgraph "Test Environment"
        WIDE["h=16<br/>w=landscape(16)*4<br/>4x width"]
        LONGRUN["n_steps=30000-50000<br/>Extended simulation"]
        OBSERVE["Assess stability<br/>and adaptation"]
    end
    
    SMALL --> EVOLVE
    EVOLVE --> DNA
    DNA --> WIDE
    WIDE --> LONGRUN
    LONGRUN --> OBSERVE
```

The test uses the same evolved program but distributes organisms across a much wider horizontal space. This tests whether evolved behaviors are:
- **Spatially agnostic**: Don't rely on specific world dimensions
- **Robust**: Can maintain populations despite changed resource distribution
- **Scalable**: Population dynamics remain stable at larger scales

The notebook demonstrates this test at [lines 1016-1033]() for the 5000-step evolution and [lines 1447-1474]() for the petri dish evolution variant.

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1005-1034](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1442-1474]()

## Petri Dish Evolution Variant

The notebook includes an alternative evolution approach using a petri dish setup with different fitness criteria:

### Fitness Function Differences

| Aspect | Standard Evolution | Petri Dish Evolution |
|--------|-------------------|----------------------|
| Reproduction | Enabled with mutation | Enabled without mutation |
| Fitness target | Maximize population over time | Target specific population size |
| Penalty | Death penalty for extinction | Deviation from target size |
| Evaluation | `evaluate_biome` with accumulation | Custom `fitness_f` with per-step tracking |

### Petri Dish Fitness Function

```
n_agent_fit = -abs(n_agent_target - count_agents_f(env))
repr_fit = n_successful_repr * n_agent_target * 4
fitness = (n_agent_fit + repr_fit) / n_steps
```

Key components:
- `n_agent_fit`: Negative absolute difference from target (typically 50 agents)
- `repr_fit`: Reward for successful reproduction attempts
- `min_repr_energy_requirement`: Energy threshold for reproduction

```mermaid
graph TD
    subgraph "Petri Evolution Configuration"
        TARGET["n_agent_target=50<br/>Desired population size"]
        MINREPR["min_repr_energy_requirement<br/>dissipation*4 + specialize_cost*2"]
        INTERCEPT["intercept_reproduction=True<br/>Track reproduction attempts"]
    end
    
    subgraph "Step Execution"
        STEPENV["step_env<br/>mutate_programs=False"]
        NSUCC["n_successful_repr<br/>Count successful reproductions"]
        NAGENTS["count_agents_f<br/>Current agent count"]
    end
    
    subgraph "Fitness Components"
        AGENTFIT["n_agent_fit<br/>-|target - actual|"]
        REPRFIT["repr_fit<br/>n_successful_repr * target * 4"]
        TOTALFIT["fitness<br/>(agent_fit + repr_fit) / n_steps"]
    end
    
    TARGET --> STEPENV
    MINREPR --> STEPENV
    INTERCEPT --> STEPENV
    
    STEPENV --> NSUCC
    STEPENV --> NAGENTS
    
    NSUCC --> REPRFIT
    NAGENTS --> AGENTFIT
    AGENTFIT --> TOTALFIT
    REPRFIT --> TOTALFIT
```

The petri dish approach trains programs to maintain steady-state populations at a specific size, then tests whether this translates to larger, more complex environments. The `visualize_petri_run` function at [lines 1053-1085]() demonstrates this approach without mutation, focusing purely on the program's ability to self-regulate population.

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1042-1145](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1157-1234]()

## Cross-Environment DNA Adaptation

The notebook demonstrates transferring evolved DNA to the eruption configuration, which adds LAVA and FIRE materials not present during training:

```mermaid
graph TD
    subgraph "Source DNA"
        PERSIST["persistence config<br/>h=16, landscape width"]
        SMALLDNA["Evolved DNA<br/>solver.best_params"]
        OLDLOGIC["BasicAgentLogic(old_config)<br/>Original env types"]
    end
    
    subgraph "Target Configuration"
        ERUPTION["eruption config<br/>get_eruption_config()"]
        ETD["EruptionTypeDef<br/>+LAVA, +FIRE types"]
        NEWLOGIC["BasicAgentLogic(eruption_config)<br/>Extended env types"]
    end
    
    subgraph "Adaptation"
        ADAPT["adapt_dna_to_different_basic_logic<br/>(dna, old_logic, new_logic)"]
        UPDATED["updated_dna<br/>Compatible with eruption"]
    end
    
    subgraph "Testing"
        TESTFREQ["test_freq_lava<br/>Periodic lava injection"]
        TESTWAVE["test_wave_lava<br/>Large lava waves"]
        SURVIVE["Assess survival"]
    end
    
    PERSIST --> SMALLDNA
    SMALLDNA --> OLDLOGIC
    
    ERUPTION --> ETD
    ETD --> NEWLOGIC
    
    OLDLOGIC --> ADAPT
    NEWLOGIC --> ADAPT
    SMALLDNA --> ADAPT
    
    ADAPT --> UPDATED
    UPDATED --> TESTFREQ
    UPDATED --> TESTWAVE
    TESTFREQ --> SURVIVE
    TESTWAVE --> SURVIVE
```

The `adapt_dna_to_different_basic_logic` function handles the neural network weight adaptation when the input perception vector changes size due to additional environment types. This is demonstrated in the eruption example notebook at [lines 150-172](), showing that DNA trained in simple environments can be tested against environmental catastrophes like lava eruptions.

The adaptation process:
1. Loads pre-trained DNA from persistence configuration
2. Creates agent logic instances for both old and new configurations
3. Calls `adapt_dna_to_different_basic_logic` to resize/adapt parameters
4. Initializes mutator parameters on the adapted DNA
5. Tests in eruption scenarios with `test_freq_lava` and `test_wave_lava`

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:146-173](), [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:193-217]()

## DNA Persistence

Evolved programs can be saved and loaded for future use or sharing:

### Saving DNA

```python
save_dna(
    dna,              # Evolved program parameters
    ec_id,            # Environment configuration ID
    config,           # EnvConfig object
    agent_logic,      # AgentLogic instance
    mutator,          # Mutator instance
    env_h=h,          # Environment height
    env_w=w,          # Environment width
    author=author,    # Attribution
    notes=notes,      # Description
    out_dir="./"      # Output directory
)
```

This creates two files:
- `{config_id}_{timestamp}.npy`: Binary NumPy array of parameters
- `{config_id}_{timestamp}.txt`: Metadata text file

### Loading DNA

```python
dna = load_dna(
    file_path,                    # Path to .npy file
    load_from_this_package=False  # Use bundled DNA or external file
)
```

The notebook demonstrates saving evolved DNA at [lines 1486-1499]() with notes documenting the training procedure, and loading at [lines 1524-1537]() for testing in different configurations.

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1482-1512](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1520-1568]()

## Performance Considerations

The notebook includes several performance optimizations for meta-evolution:

| Optimization | Implementation | Impact |
|--------------|----------------|--------|
| JIT compilation | `@jit` on `evaluate_biome`, `fitness_f`, `v_fitness_f` | 10-100x speedup |
| Vectorization | `vmap` for parallel program evaluation | Scales with pop_size |
| `fori_loop` | `jax.lax.fori_loop` instead of Python loops | Enables XLA fusion |
| Reduced programs | `n_max_programs=64` during evolution vs 128 in testing | Faster fitness evaluation |
| Static arguments | `static_argnames` in `@partial(jit, ...)` | Better compilation caching |

The vectorized fitness function `v_fitness_f` evaluates all 32 population members in parallel using `vmap`, making efficient use of GPU resources. The JIT compilation with `static_argnames=["config", "agent_logic", "mutator", "n_steps", "n_max_programs"]` at [lines 440, 666, 852]() allows JAX to specialize the compiled code for specific configurations.

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:440-468](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:510-518](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1206-1234]()

## Key Code Entities Reference

| Entity | Location | Purpose |
|--------|----------|---------|
| `evaluate_biome` | [lines 440-468]() | JIT-compiled fitness evaluation function |
| `visualize_run` | [lines 109-137]() | Adaptive-speed video generation |
| `visualize_petri_run` | [lines 1053-1085]() | Petri dish video with interception |
| `v_fitness_f` | [lines 510-518]() | Vectorized fitness computation |
| `count_agents_f` | [lines 437-438]() | Count living agents using `etd.is_agent_fn` |
| `PGPE` (EvoJAX) | [lines 478, 704, 889]() | Policy gradients solver |
| `solver.ask()` | [lines 535]() | Sample candidate programs |
| `solver.tell()` | [lines 540]() | Update distribution with fitness |
| `solver.best_params` | [lines 582]() | Best evolved program |
| `adapt_dna_to_different_basic_logic` | eruption_example.ipynb | Cross-config DNA adaptation |

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:436-522](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:109-137](), [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:169-171]()

---

# Page: End-to-End Meta-Evolution

# End-to-End Meta-Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb](self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb)

</details>



## Purpose and Scope

This document describes the end-to-end meta-evolution pipeline implemented in [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb](). This notebook demonstrates a complete workflow for evolving agent programs using the PGPE (Policy Gradient Parameter Exploration) algorithm from the EvoJAX library. The meta-evolution process optimizes initial agent programs to maximize population sustainability over extended simulation periods.

For meta-evolution in small worlds environments with cross-environment adaptation, see [Small Worlds Evolution](#3.1). For evolution in constrained petri dish environments, see [Petri Dish Evolution](#3.3). For human-in-the-loop evolution, see [Interactive Evolution](#3.4).

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:9-13]()

---

## Pipeline Overview

The end-to-end meta-evolution pipeline consists of four major stages: configuration setup, fitness evaluation, PGPE optimization, and result analysis. The pipeline operates at the meta-level, evolving the initial program parameters that seed each simulation, rather than evolving individual agents within a single simulation.

```mermaid
graph TB
    Setup["Configuration Setup"]
    Eval["Fitness Evaluation<br/>(evaluate_biome)"]
    PGPE["PGPE Meta-Evolution<br/>(EvoJAX Solver)"]
    Analysis["Result Analysis"]
    
    Setup -->|"ec_id, agent_logic,<br/>mutator"| Eval
    Eval -->|"fitness function"| PGPE
    PGPE -->|"evolved programs"| Eval
    PGPE -->|"best_params"| Analysis
    
    subgraph "evaluate_biome Function"
        Init["Initialize programs"]
        Sim["Run n_steps simulation<br/>(step_env loop)"]
        Count["Count total agents"]
        Check["Check extinction"]
        
        Init --> Sim
        Sim --> Count
        Sim --> Check
        Count --> Fitness["Return fitness"]
        Check --> Fitness
    end
    
    Eval -.-> Init
    
    subgraph "PGPE Loop (30 iterations)"
        Ask["solver.ask()<br/>Sample population"]
        Fit["v_fitness_f()<br/>Evaluate all programs"]
        Tell["solver.tell()<br/>Update distribution"]
        
        Ask --> Fit
        Fit --> Tell
        Tell --> Ask
    end
    
    PGPE -.-> Ask
```

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:140-267]()

---

## Configuration and Initialization

The meta-evolution process begins by selecting an environment configuration, agent logic, and mutator strategy. These selections define the evolutionary landscape and constraints.

### Environment and Agent Configuration

The notebook supports multiple predefined configurations and agent architectures:

| Configuration | Description | Purpose |
|--------------|-------------|---------|
| `ec_id` | Environment configuration identifier ('persistence', 'pestilence', 'collaboration', 'sideways') | Defines the ecological constraints and available materials |
| `env_width_type` | Environment dimensions ('wide', 'landscape', 'square', 'petri') | Controls spatial constraints |
| `agent_model` | Neural network architecture ('minimal', 'extended') | Determines agent decision-making capacity |
| `mutator_type` | Mutation strategy ('basic', 'randomly_adaptive') | Controls genetic variation mechanism |

```mermaid
graph LR
    Config["evm.get_env_and_config()"]
    Logic["BasicAgentLogic"]
    Mut["Mutator"]
    Init["Initial Program"]
    
    Config -->|"st_env, config"| Setup["Setup Complete"]
    Logic -->|"agent_logic"| Setup
    Mut -->|"mutator"| Setup
    
    Setup --> InitProg["agent_logic.initialize()<br/>mutator.initialize()"]
    InitProg --> Init
    
    Init --> PGPE["PGPE Solver<br/>(pop_size=32)"]
```

The initialization creates an initial program that serves as the center of the PGPE distribution:

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:112-132](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:200-219]()

---

## Fitness Evaluation with evaluate_biome

The `evaluate_biome` function is the core fitness evaluator that assesses how well a given initial program leads to sustainable populations.

### Function Signature and Structure

```mermaid
graph TD
    Input["Inputs:<br/>key, st_env, config,<br/>agent_logic, mutator,<br/>n_steps, init_program"]
    
    InitProgs["Initialize n_max_programs<br/>copies of init_program"]
    
    Loop["jax.lax.fori_loop<br/>(n_steps iterations)"]
    
    subgraph "Loop Body (body_f)"
        StepEnv["step_env()<br/>with reproduction<br/>and mutation"]
        CountAgents["count_agents_f()<br/>Sum is_agent_fn()"]
        Accumulate["tot_agents_n += count"]
    end
    
    CheckExtinct["Check if extinct:<br/>count_agents_f() == 0"]
    
    Return["Return:<br/>tot_agents_n,<br/>is_extinct"]
    
    Input --> InitProgs
    InitProgs --> Loop
    Loop --> StepEnv
    StepEnv --> CountAgents
    CountAgents --> Accumulate
    Accumulate --> StepEnv
    Loop --> CheckExtinct
    CheckExtinct --> Return
```

The function is JIT-compiled and vmapped for efficient parallel evaluation across multiple programs:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `key` | PRNGKey | Random number generation |
| `st_env` | Environment | Starting environment state |
| `config` | EnvConfig | Environment configuration |
| `agent_logic` | BasicAgentLogic | Agent decision-making logic |
| `mutator` | Mutator | Genetic mutation strategy |
| `n_steps` | int | Number of simulation steps (typically 1000) |
| `init_program` | Array | Initial program parameters |
| `n_max_programs` | int | Maximum unique programs (typically 64-128) |

**Return Values**:
- `tot_agents_n`: Cumulative count of agents across all steps
- `is_extinct`: Binary flag indicating whether population died out (0 or 1)

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:151-182]()

---

## PGPE Meta-Evolution Algorithm

The meta-evolution uses the PGPE (Policy Gradient Parameter Exploration) algorithm from EvoJAX, which maintains a Gaussian distribution over program parameters and iteratively updates this distribution to maximize expected fitness.

### PGPE Solver Configuration

```mermaid
graph TB
    InitParams["init_program<br/>(from agent_logic.initialize)"]
    
    Solver["PGPE Solver<br/>evojax.algo.PGPE"]
    
    subgraph "PGPE Parameters"
        PopSize["pop_size: 32"]
        ParamSize["param_size:<br/>init_program.shape[0]"]
        Opt["optimizer: 'adam'"]
        CLR["center_learning_rate: 0.001"]
        SLR["stdev_learning_rate: 0.001"]
        SMC["stdev_max_change: 0.002"]
        InitStd["init_stdev: 0.001"]
    end
    
    InitParams --> Solver
    PopSize --> Solver
    ParamSize --> Solver
    Opt --> Solver
    CLR --> Solver
    SLR --> Solver
    SMC --> Solver
    InitStd --> Solver
    
    Solver --> Ask["solver.ask()<br/>Sample 32 programs"]
    Ask --> Eval["v_fitness_f()<br/>Evaluate population"]
    Eval --> Tell["solver.tell(fitness)<br/>Update distribution"]
    Tell --> Ask
```

### Fitness Function with Extinction Penalty

The fitness function combines population sustainability with extinction avoidance:

```
fitness = tot_agents_n - num_deaths * death_penalty
```

Where:
- `tot_agents_n`: Cumulative agent count across all simulation steps
- `num_deaths`: Number of simulations (out of `pop_size`) that went extinct
- `death_penalty`: Large constant (1e6) to strongly penalize extinction

This formulation heavily penalizes programs that lead to extinction, ensuring the evolved programs produce robust, sustainable populations.

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:192-236]()

---

## Evolution Loop and Optimization

The meta-evolution runs for a fixed number of iterations (typically 30), with each iteration performing a complete generation of PGPE optimization.

### Evolution Process

```mermaid
stateDiagram-v2
    [*] --> Sample
    Sample: solver.ask()<br/>Generate pop_size programs
    
    Sample --> Evaluate
    Evaluate: v_fitness_f()<br/>Parallel evaluation via vmap
    
    Evaluate --> Update
    Update: solver.tell(fitness)<br/>Update PGPE distribution
    
    Update --> Log
    Log: Record mean & max fitness
    
    Log --> CheckDone
    CheckDone: Iteration < 30?
    
    CheckDone --> Sample: Yes
    CheckDone --> [*]: No
```

### Parallel Fitness Evaluation

The `v_fitness_f` function evaluates all `pop_size` programs in parallel using JAX's `vmap`:

```mermaid
graph LR
    Key["PRNG Key"]
    Params["v_params<br/>(pop_size programs)"]
    
    Key --> Split["jr.split(key, pop_size)"]
    Split --> Keys["pop_size keys"]
    
    subgraph "vmap(evaluate_biome)"
        Keys --> E1["evaluate_biome<br/>(program 0)"]
        Keys --> E2["evaluate_biome<br/>(program 1)"]
        Keys --> E3["..."]
        Keys --> E32["evaluate_biome<br/>(program 31)"]
    end
    
    Params --> E1
    Params --> E2
    Params --> E3
    Params --> E32
    
    E1 --> Fit["fitness array<br/>(pop_size,)"]
    E2 --> Fit
    E3 --> Fit
    E32 --> Fit
```

Each `evaluate_biome` call runs a complete simulation with the given initial program, accumulating agents and checking for extinction. The parallel evaluation is JIT-compiled for maximum performance.

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:224-267]()

---

## Result Evaluation and Validation

After meta-evolution completes, the best evolved program is evaluated across multiple independent simulations to assess stability and reproducibility.

### Multi-Run Validation

The notebook performs `n_reps` (typically 16) independent evaluations of `solver.best_params`:

| Metric | Purpose | Calculation |
|--------|---------|-------------|
| `b_tot_agents_n` | Population sustainability | Mean and std of total agent counts |
| `b_is_extinct` | Extinction rate | Mean and std of extinction events |

```mermaid
graph TD
    BestParams["solver.best_params<br/>(evolved program)"]
    
    Keys["jr.split(ku, n_reps)<br/>16 independent keys"]
    
    VMap["vmap(evaluate_biome)<br/>Parallel evaluation"]
    
    BestParams --> VMap
    Keys --> VMap
    
    VMap --> Results["b_tot_agents_n:<br/>[tot_agents for each rep]<br/>b_is_extinct:<br/>[0 or 1 for each rep]"]
    
    Results --> Stats["Compute statistics:<br/>mean, std"]
    
    Stats --> Analysis["Assess:<br/>- Average population size<br/>- Extinction frequency<br/>- Consistency across runs"]
```

**Performance Metrics**:
- **Mean total agents**: Indicates average population sustainability
- **Std total agents**: Measures consistency across runs
- **Extinction rate**: Fraction of runs that died out (ideally 0.0)

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:286-297]()

---

## Video Generation of Evolved Behavior

The final stage generates a video visualization of the evolved program in action, using adaptive frame rates to efficiently capture long simulations.

### Video Configuration

```mermaid
graph LR
    Setup["Video Setup"]
    
    subgraph "Configuration Parameters"
        Frames["n_frames: 500"]
        Speed["steps_per_frame: 2<br/>(doubles at frames 100,200,300,400,500)"]
        FPS["fps: 20"]
        Zoom["zoom_sz: 4"]
    end
    
    Setup --> Frames
    Setup --> Speed
    Setup --> FPS
    Setup --> Zoom
    
    Frames --> Loop["Frame Generation Loop"]
    Speed --> Loop
    
    subgraph "Frame Generation"
        CheckSpeed["Check if frame in<br/>when_to_double_speed"]
        SimSteps["Run steps_per_frame<br/>iterations of step_env"]
        Render["make_frame()<br/>zoom + pad_text"]
        Write["video.add_image()"]
    end
    
    Loop --> CheckSpeed
    CheckSpeed --> SimSteps
    SimSteps --> Render
    Render --> Write
    Write --> Loop
```

### Adaptive Speed Mechanism

The video uses adaptive frame rates to efficiently show long-term evolution:

| Frame Range | steps_per_frame | Total Steps in Range | Purpose |
|-------------|-----------------|----------------------|---------|
| 0-99 | 2 | 200 | Show initial establishment |
| 100-199 | 4 | 400 | Early evolution |
| 200-299 | 8 | 800 | Mid-term dynamics |
| 300-399 | 16 | 1,600 | Long-term stability |
| 400-500 | 32 | 3,200 | Late-stage behavior |

Total steps captured: ~6,200 steps in 500 frames at 20 fps (25 seconds of video).

### Frame Generation Process

Each frame includes:
1. **Environment rendering**: `evm.grab_image_from_env(env, config)` - Converts environment grids to RGB
2. **Zoom application**: `zoom(image, zoom_sz)` - Upscales for visibility (4x by default)
3. **Text overlay**: `pad_text(image, text)` - Adds step count and current speed

The simulation uses `N_MAX_PROGRAMS=128` to allow substantial genetic diversity during the recording.

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:311-374]()

---

## Key Technical Implementation Details

### JIT Compilation and Parallelization

The meta-evolution pipeline leverages JAX's compilation and parallelization features extensively:

```mermaid
graph TB
    EvalBiome["@jit evaluate_biome<br/>Single program evaluation"]
    
    VFitness["@jit v_fitness_f<br/>Population evaluation"]
    
    VMap["vmap(evaluate_biome)<br/>Parallel across pop_size"]
    
    Fori["jax.lax.fori_loop<br/>Efficient iteration"]
    
    EvalBiome -->|"JIT compiled once"| Cached1["Cached machine code"]
    VFitness -->|"JIT compiled once"| Cached2["Cached machine code"]
    
    Cached1 --> VMap
    VMap --> VFitness
    
    EvalBiome -.->|"uses internally"| Fori
```

### Computational Efficiency

| Optimization | Technique | Benefit |
|--------------|-----------|---------|
| JIT compilation | `@jit` decorator on `evaluate_biome` and `v_fitness_f` | ~10-100x speedup vs pure Python |
| Parallel evaluation | `vmap` over population | Evaluate 32 programs simultaneously on GPU |
| Efficient loops | `jax.lax.fori_loop` instead of Python loops | Compiled to fast XLA operations |
| Static arguments | `static_argnames` in JIT | Allows compilation with varying configs |

### Hyperparameter Considerations

The notebook uses specific hyperparameter values that balance exploration and exploitation:

- **Population size (32)**: Sufficient for PGPE to estimate gradients while maintaining computational efficiency
- **Learning rates (0.001)**: Conservative rates prevent overshooting in the high-dimensional parameter space
- **Death penalty (1e6)**: Makes extinction extremely costly compared to population size (~10^3-10^4)
- **n_steps (1000)**: Long enough to observe sustainable populations vs. crashes

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:154-182](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:207-233]()

---

## Relationship to Other Evolution Methods

The end-to-end meta-evolution approach differs from other evolution methods in the repository:

| Method | Optimization Target | Selection Mechanism | Use Case |
|--------|---------------------|---------------------|----------|
| **End-to-End Meta-Evolution** | Initial program parameters | PGPE gradient estimation | Automated optimization for sustainability |
| [Small Worlds Evolution](#3.1) | Cross-environment robustness | PGPE with environment transfer | Training in simple environments, testing in complex ones |
| [Petri Dish Evolution](#3.3) | Constrained environment performance | PGPE with dual environments | Training in petri, evaluating in landscape |
| [Interactive Evolution](#3.4) | Aesthetic/behavioral preferences | Human selection | Exploring interesting behaviors |

The PGPE-based methods (including this one) operate at the meta-level, evolving the starting point for each simulation. In contrast, within each simulation, agents evolve through reproduction with mutation as defined by the `Mutator` system (see [Mutation and Evolution](#2.4)).

**Sources**: [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:1-414]()

---

# Page: Petri Dish Evolution

# Petri Dish Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb](self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb)

</details>



## Purpose and Scope

This document describes the Petri Dish Evolution experiment, which trains agent programs using PGPE (Parameter-exploring Policy Gradients) meta-evolution in small, constrained "petri" environments, then evaluates the evolved programs in larger "landscape" environments. This approach allows agents to learn basic survival and reproduction strategies in a simplified setting before being tested in more complex scenarios.

For information about other evolution approaches, see:
- End-to-End Meta-Evolution ([#3.2](#3.2)) - PGPE evolution with full environment evaluation
- Interactive Evolution ([#3.4](#3.4)) - human-guided selection
- Small Worlds Evolution ([#3.1](#3.1)) - cross-environment adaptation

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:1-27]()

## Overview

Petri Dish Evolution implements a two-stage training and evaluation pipeline:

1. **Training Stage**: Meta-evolve agent programs in small "petri" environments using PGPE, optimizing for a balance between population maintenance and successful reproduction
2. **Evaluation Stage**: Test evolved programs in larger "landscape" environments to assess generalization

This approach reduces computational cost during evolution while producing agents capable of performing in more complex environments.

```mermaid
graph TD
    subgraph "Training: Petri Environment"
        INIT["Initialize PGPE Solver<br/>init_program, pop_size=64"]
        SAMPLE["Sample Population<br/>solver.ask()"]
        FITNESS["Evaluate Fitness<br/>fitness_f() in petri"]
        UPDATE["Update Distribution<br/>solver.tell(fitness)"]
        
        INIT --> SAMPLE
        SAMPLE --> FITNESS
        FITNESS --> UPDATE
        UPDATE --> SAMPLE
    end
    
    subgraph "Evaluation: Landscape Environment"
        BEST["Extract Best Program<br/>solver.best_params"]
        EVAL["Statistical Evaluation<br/>evaluate_biome()"]
        VIDEO["Video Generation<br/>mediapy.VideoWriter"]
        
        BEST --> EVAL
        BEST --> VIDEO
    end
    
    UPDATE --> BEST
    
    FITNESS -.->|"Fitness Components:<br/>population size + reproduction"| FITNESS
    
    style INIT fill:#f9f9f9
    style BEST fill:#f9f9f9
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:144-218](), [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:337-407]()

## Training Environment Configuration

The training stage uses "petri" width type environments, which are smaller and more constrained than standard "landscape" environments. This is specified via the `width_type` parameter when loading configurations.

| Parameter | Training Value | Evaluation Value | Purpose |
|-----------|---------------|------------------|---------|
| `env_width_type` | `"petri"` | `"landscape"` | Environment size |
| `n_steps` | `config.max_lifetime` | 1000 | Simulation duration |
| `do_reproduction` | `True` | `True` | Enable reproduction |
| `mutate_programs` | `False` | `True` | Program mutation |
| `intercept_reproduction` | `True` | `False` | Count without executing |

The training environment is obtained using:

```python
env_and_config = evm.get_env_and_config(ec_id, width_type="petri")
st_env, config = env_and_config
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:124-136]()

## PGPE Meta-Evolution Solver

The experiment uses the PGPE (Parameter-exploring Policy Gradients) algorithm from EvoJAX to optimize agent programs. PGPE maintains a Gaussian distribution over program parameters and evolves this distribution based on fitness evaluations.

### Solver Configuration

```mermaid
graph LR
    subgraph "PGPE Initialization"
        PARAMS["init_program<br/>from agent_logic.initialize()"]
        SOLVER["PGPE Solver"]
        
        PARAMS --> SOLVER
    end
    
    subgraph "Hyperparameters"
        POP["pop_size: 64"]
        LR["learning_rate: 0.001"]
        STD["init_stdev: 0.001"]
        MAXC["stdev_max_change: 0.002"]
        
        POP --> SOLVER
        LR --> SOLVER
        STD --> SOLVER
        MAXC --> SOLVER
    end
    
    subgraph "Optimization Loop"
        ASK["solver.ask()<br/>Sample population"]
        FIT["Evaluate fitness<br/>v_fitness_f()"]
        TELL["solver.tell(fitness)<br/>Update distribution"]
        
        SOLVER --> ASK
        ASK --> FIT
        FIT --> TELL
        TELL --> ASK
    end
```

The solver is initialized at [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:174-186]():

- **Population size**: 64 candidate programs per generation
- **Optimizer**: Adam with learning rate 0.001 for both center and standard deviation
- **Initial standard deviation**: 0.001 for parameter perturbations
- **Maximum standard deviation change**: 0.002 per generation

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:155-186](), [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:228-248]()

## Fitness Function Design

The fitness function balances two competing objectives: maintaining a target population size and maximizing successful reproductions.

```mermaid
graph TD
    subgraph "Fitness Computation"
        START["Start: env, program"]
        LOOP["Simulation Loop<br/>n_steps iterations"]
        
        START --> LOOP
    end
    
    subgraph "Per-Step Calculations"
        STEP["step_env()<br/>intercept_reproduction=True<br/>mutate_programs=False"]
        COUNT["Count Agents<br/>is_agent_fn().sum()"]
        
        LOOP --> STEP
        STEP --> COUNT
    end
    
    subgraph "Fitness Components"
        POP_FIT["n_agent_fit =<br/>-|n_agent_target - actual|<br/>target = 50"]
        REPR_FIT["repr_fit =<br/>n_successful_repr × target × 2"]
        TOTAL["Total Fitness<br/>sum(n_agent_fit + repr_fit) / n_steps"]
        
        COUNT --> POP_FIT
        STEP -.->|"n_successful_repr"| REPR_FIT
        POP_FIT --> TOTAL
        REPR_FIT --> TOTAL
    end
```

### Fitness Components

1. **Population Fitness** (`n_agent_fit`): Penalizes deviation from target population
   - Target: 50 agents (`n_agent_target`)
   - Penalty: `-|target - actual_count|`
   - Encourages stable population maintenance

2. **Reproduction Fitness** (`repr_fit`): Rewards successful reproduction attempts
   - Reward: `n_successful_repr * n_agent_target * 2`
   - Each successful reproduction worth 100 fitness points
   - Encourages reproductive capability

3. **Successful Reproduction Criteria**:
   - Energy threshold: `min_repr_energy_requirement`
   - Calculated as: `(config.dissipation_per_step * 4) + config.specialize_cost * 2`
   - Ensures only viable reproductions count

The fitness function is defined at [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:190-210]() and vectorized across the population at [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:212-214]().

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:155-218]()

## Training Pipeline Execution

The meta-evolution loop runs for 50 generations, repeatedly sampling, evaluating, and updating the program distribution.

### Evolution Loop Structure

```mermaid
graph LR
    subgraph "Iteration N"
        ASK["solver.ask()<br/>Sample 64 programs"]
        EVAL["v_fitness_f(programs)<br/>Parallel evaluation"]
        TELL["solver.tell(fitness)<br/>Update PGPE"]
        LOG["Log Metrics<br/>mean_fit, max_fit"]
        
        ASK --> EVAL
        EVAL --> TELL
        TELL --> LOG
    end
    
    subgraph "Progress Tracking"
        LOGS["mean_fit_log[]<br/>max_fit_log[]"]
        PLOT["Matplotlib Plot<br/>Every 10 iterations"]
        
        LOG --> LOGS
        LOGS --> PLOT
    end
    
    LOG -.-> ASK
```

### Key Implementation Details

- **Parallelization**: All 64 programs evaluated simultaneously using `vmap`
- **Progress monitoring**: Fitness statistics printed each generation
- **Visualization**: Plots updated every 10 generations using `clear_output()`
- **Iteration count**: 50 generations (configurable in the loop at line 229)

The training loop is implemented at [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:228-248]().

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:228-248]()

## Evaluation in Landscape Environments

After training, the best evolved program is evaluated in larger "landscape" environments to assess generalization. The `evaluate_biome` function provides statistical evaluation across multiple replications.

### evaluate_biome Function

This function simulates a biome with mutation enabled and tracks agent population over time.

```mermaid
graph TD
    subgraph "Function Signature"
        ARGS["Arguments:<br/>key, st_env, config<br/>agent_logic, mutator<br/>n_steps, init_program"]
    end
    
    subgraph "Initialization"
        INIT_CHECK{"init_program<br/>provided?"}
        RANDOM["Random initialization<br/>vmap(agent_logic.initialize)"]
        PROVIDED["Use provided program<br/>jp.repeat()"]
        ADD_MUT["Add mutator params<br/>vmap(mutator.initialize)"]
        
        INIT_CHECK -->|No| RANDOM
        INIT_CHECK -->|Yes| PROVIDED
        RANDOM --> ADD_MUT
        PROVIDED --> ADD_MUT
    end
    
    subgraph "Simulation Loop"
        BODY["body_f() per step"]
        STEP_E["step_env()<br/>reproduction=True<br/>mutation=True"]
        COUNT["Count agents<br/>tot_agents_n += count"]
        
        BODY --> STEP_E
        STEP_E --> COUNT
    end
    
    subgraph "Output Metrics"
        TOTAL["tot_agents_n<br/>Sum across all steps"]
        EXTINCT["is_extinct<br/>Final agent count == 0"]
        
        COUNT --> TOTAL
        COUNT --> EXTINCT
    end
    
    ARGS --> INIT_CHECK
    ADD_MUT --> BODY
```

The function is defined at [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:351-378]() and executed with vectorization at [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:389-405]().

### Evaluation Metrics

| Metric | Description | Calculation |
|--------|-------------|-------------|
| `tot_agents_n` | Total agent-steps | Sum of agent count across all timesteps |
| `is_extinct` | Extinction occurred | 1 if final agent count is 0, else 0 |
| Mean values | Average across replications | `b_tot_agents_n.mean()` |
| Standard deviation | Variability | `b_tot_agents_n.std()` |

The evaluation runs with:
- **Replications**: 16 independent runs (`n_reps=16`)
- **Duration**: 1000 steps (`eval_n_steps=1000`)
- **Environment**: Landscape width type (larger than training)
- **Mutation**: Enabled (unlike training)

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:351-405]()

## Video Generation and Comparison

The notebook generates two types of videos to visualize evolved behavior.

### Before/After Comparison in Petri Environment

This visualization compares the initial random program with the evolved program in the same petri environment.

```mermaid
graph LR
    subgraph "Setup"
        INIT_P["Initial Program<br/>agent_logic.initialize()"]
        BEST_P["Best Program<br/>solver.best_params"]
        DUP["Duplicate programs<br/>jp.repeat(N_MAX_PROGRAMS)"]
        
        INIT_P --> DUP
        BEST_P --> DUP
    end
    
    subgraph "Side-by-Side Simulation"
        ENV1["Environment 1<br/>Initial program"]
        ENV2["Environment 2<br/>Evolved program"]
        STEP_BOTH["step_env() for both<br/>intercept_reproduction=True"]
        
        DUP --> ENV1
        DUP --> ENV2
        ENV1 --> STEP_BOTH
        ENV2 --> STEP_BOTH
    end
    
    subgraph "Video Creation"
        TILE["tile2d([env1, env2])<br/>Side-by-side layout"]
        ZOOM["zoom(image, zoom_sz=4)"]
        PAD["pad_text()<br/>Add step counter"]
        WRITE["VideoWriter<br/>fps=20"]
        
        STEP_BOTH --> TILE
        TILE --> ZOOM
        ZOOM --> PAD
        PAD --> WRITE
    end
```

Key parameters for comparison video [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:268-328]():
- Both simulations use the same random seed for fair comparison
- `intercept_reproduction=True` prevents actual reproduction
- `mutate_programs=False` keeps programs constant
- Video shows `config.max_lifetime - 100` frames

### Evolved Behavior in Landscape Environment

This visualization shows the evolved program's behavior in the evaluation environment.

Parameters at [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:427-491]():
- **Frames**: 500 (configurable at `n_frames`)
- **Speed doubling**: Frames [100, 200, 300, 400, 500] (`when_to_double_speed`)
- **Initial speed**: 2 steps per frame (`steps_per_frame`)
- **FPS**: 20
- **Zoom**: 4x (`zoom_sz`)

The evolved program is loaded with mutator parameters initialized via `vmap(mutator.initialize)`, enabling evolutionary dynamics during the video.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:256-328](), [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:420-491]()

## Configuration Options

The notebook provides multiple configuration choices that affect training and evaluation.

### Environment Configuration (`ec_id`)

Available configurations at [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:124]():

| `ec_id` | Description | Characteristics |
|---------|-------------|-----------------|
| `"persistence"` | Survival-focused | Energy accumulation, long-term stability |
| `"pestilence"` | Disease mechanics | Agent health, infection dynamics |
| `"collaboration"` | Resource sharing | Energy transfer, cooperation |
| `"sideways"` | Horizontal movement | Lateral motion constraints |

### Agent Model Configuration

Agent architecture selection at [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:129-130]():

| `agent_model` | Neural Network | Use Case |
|---------------|----------------|----------|
| `"minimal"` | Smaller network | Faster training, simpler behaviors |
| `"extended"` | Larger network | More complex behaviors, slower training |

### Mutator Configuration

Mutation strategy selection at [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:132-135]():

| `mutator_type` | Class | Standard Deviation | Adaptivity |
|----------------|-------|-------------------|------------|
| `"basic"` | `BasicMutator` | 1e-2 (minimal) or 1e-3 (extended) | Fixed |
| `"randomly_adaptive"` | `RandomlyAdaptiveMutator` | 1e-3 (initial) | Dynamic |

The mutator is only used during evaluation (`evaluate_biome` and final video generation), not during PGPE training.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:117-136]()

## Code Entity Reference

This section maps conceptual components to specific code entities in the notebook.

### Primary Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `fitness_f` | [Lines 190-210]() | Single program fitness evaluation |
| `v_fitness_f` | [Lines 212-214]() | Vectorized fitness across population |
| `evaluate_biome` | [Lines 351-378]() | Statistical evaluation with mutation |
| `make_frame` | [Lines 296-301, 462-464]() | Video frame generation |
| `pad_text` | [Lines 90-102]() | Add text overlay to frames |

### Key Variables

| Variable | Type | Description |
|----------|------|-------------|
| `solver` | `PGPE` | EvoJAX meta-evolution optimizer |
| `n_agent_target` | `int` | Target population size (50) |
| `min_repr_energy_requirement` | `float` | Energy threshold for reproduction |
| `N_MAX_PROGRAMS` | `int` | Maximum unique programs (128) |
| `mean_fit_log` | `list` | Training fitness history |
| `b_programs` | `Array` | Batch of programs for comparison |

### External Dependencies

| Module | Import | Usage |
|--------|--------|-------|
| `evojax.algo` | `PGPE` | Meta-evolution algorithm |
| `biomakerca.environments` | `evm` | Environment loading and utilities |
| `biomakerca.agent_logic` | `BasicAgentLogic` | Agent neural networks |
| `biomakerca.mutators` | `BasicMutator`, `RandomlyAdaptiveMutator` | Mutation strategies |
| `biomakerca.step_maker` | `step_env` | Simulation step execution |
| `mediapy` | `media` | Video generation |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/petri_evolution.ipynb:1-535]()

---

# Page: Interactive Evolution

# Interactive Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb](self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb)

</details>



## Purpose and Scope

This document describes the Interactive Evolution system, a human-in-the-loop approach to evolving agent programs in the Biomaker CA framework. Rather than using automated fitness functions (see [End-to-End Meta-Evolution](#3.2) and [Petri Dish Evolution](#3.3)), this system enables users to visually select preferred agent behaviors from multiple parallel candidates, creating evolutionary lineages through iterative selection and mutation.

The system is implemented in [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb]() and is designed for exploratory evolution where aesthetic or behavioral preferences are difficult to quantify in automated fitness functions.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:1-30]()

## System Architecture

The Interactive Evolution system operates as a selection-mutation loop where multiple agent programs are evaluated in parallel, users select their preferred candidate, and the selected program is mutated to generate new candidates for the next iteration.

```mermaid
graph TD
    CONFIG["Configuration Setup<br/>ec_id, agent_logic, mutator"]
    INIT["Initial Programs<br/>N_CANDIDATES=8"]
    PARALLEL["Parallel Simulation<br/>v_step_env + vmap"]
    DISPLAY["Visual Display<br/>compose_mosaic + mediapy"]
    USER["User Selection<br/>ipywidgets buttons"]
    MUTATE["Mutation<br/>mutator.mutate"]
    LINEAGE["Lineage Storage<br/>l_imgs_series, selected_idx_series"]
    
    CONFIG --> INIT
    INIT --> PARALLEL
    PARALLEL --> DISPLAY
    DISPLAY --> USER
    USER --> MUTATE
    USER --> LINEAGE
    MUTATE --> PARALLEL
    
    PARALLEL -.->|"tracks"| METRICS["Reproduction Metrics<br/>v_tot_n_successful_repr"]
    METRICS --> DISPLAY
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:117-137](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:156-306]()

## Configuration and Initialization

### Environment and Agent Setup

The system requires three primary configuration choices at initialization:

| Configuration | Options | Purpose |
|---------------|---------|---------|
| `ec_id` | `persistence`, `pestilence`, `collaboration`, `sideways` | Selects environment configuration |
| `agent_model` | `minimal`, `extended` | Determines neural network complexity |
| `mutator_type` | `basic`, `randomly_adaptive` | Controls mutation strategy |

The environment is typically initialized with `width_type="petri"` to provide a constrained training space:

```python
env_and_config = evm.get_env_and_config(ec_id, width_type=env_width_type)
st_env, config = env_and_config
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:124-137]()

### Initial Population Generation

The system generates `N_CANDIDATES` (default 8) initial programs using vectorized operations:

```mermaid
graph LR
    KEY["PRNG Key"]
    INIT_LOGIC["agent_logic.initialize<br/>vmap over N_CANDIDATES"]
    INIT_MUT["mutator.initialize<br/>vmap over programs"]
    PROGRAMS["Initial Programs Array<br/>[N_CANDIDATES, n_params]"]
    
    KEY --> INIT_LOGIC
    INIT_LOGIC --> INIT_MUT
    INIT_MUT --> PROGRAMS
```

The first candidate is initially designated as `chosen_program`, which serves as the parent for the first mutation cycle.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:195-199]()

## Interactive Selection Loop

### Parallel Simulation Execution

The core of the system is the `v_step_env` function, which evaluates all candidates simultaneously using JAX's `vmap`:

```mermaid
graph TD
    VSTENV["v_st_env<br/>Vectorized start environment<br/>[N_CANDIDATES, ...]"]
    PROGRAMS["programs<br/>[N_CANDIDATES, n_params]"]
    VSTEP["v_step_env<br/>vmap(step_env)"]
    VENV["v_env<br/>Updated environments"]
    REPR["v_n_successful_repr<br/>Reproduction counts"]
    
    VSTENV --> VSTEP
    PROGRAMS --> VSTEP
    VSTEP --> VENV
    VSTEP --> REPR
    
    REPR --> CUMSUM["v_tot_n_successful_repr<br/>Cumulative reproduction count"]
```

The vectorized environment `v_st_env` is created by repeating the base environment across the batch dimension using `tree_map`. This ensures all candidates start from identical initial conditions:

```python
v_st_env = tree_map(lambda x: jp.repeat(x[None,:], N_CANDIDATES, axis=0), st_env)
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:201-218](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:269-282]()

### Simulation Parameters

The simulation runs for `n_steps` (typically `config.max_lifetime - 100` for pestilence), with reproduction tracking enabled through `intercept_reproduction=True`. The `min_repr_energy_requirement` is calculated from configuration parameters:

```python
min_repr_energy_requirement = (config.dissipation_per_step * 4) + config.specialize_cost * 2
```

This threshold determines what counts as a successful reproduction event. Only reproduction attempts meeting this energy requirement are tallied in `v_n_successful_repr`.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:163-169]()

### Visual Presentation

The `compose_mosaic` function creates a tiled visualization of all candidates:

```mermaid
graph LR
    VIMGS["v_imgs<br/>[N_CANDIDATES, h, w, 3]"]
    PAD["Padding Operation<br/>White borders"]
    TEXT["Text Overlay<br/>'N repr: X'"]
    HIGHLIGHT["Green Border<br/>for selected candidate"]
    ZOOM["Zoom x3"]
    TILE["tile2d<br/>2x4 grid layout"]
    MOSAIC["Final Mosaic Image"]
    
    VIMGS --> PAD
    PAD --> TEXT
    TEXT --> HIGHLIGHT
    HIGHLIGHT --> ZOOM
    ZOOM --> TILE
    TILE --> MOSAIC
```

Each candidate's image is annotated with its cumulative reproduction count and bordered. The previously selected candidate (if any) is highlighted with a green border to track lineage continuity.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:220-235]()

### User Interface and Selection

The interface uses `ipywidgets` to create button-based selection:

```python
button_list = []
for i in range(0,N_CANDIDATES):
  button = widgets.Button(description="agent %d" % (i+1))
  button_list.append(button)
buttons = widgets.VBox([
    widgets.HBox(button_list[:N_CANDIDATES//2]),
    widgets.HBox(button_list[N_CANDIDATES//2:])])
```

The `yield_for_change` decorator transforms the main loop into a generator that pauses at each selection point. When a button is clicked, the generator receives the button object and extracts the selected index:

```python
chosen_idx = int(x.description.split(" ")[-1])-1
chosen_program = programs[chosen_idx]
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:244-306]()

## Mutation and Lineage Tracking

### Mutation Process

After selection, the chosen program undergoes vectorized mutation to generate new candidates:

```mermaid
graph LR
    CHOSEN["chosen_program<br/>[n_params]"]
    REPEAT["jp.repeat<br/>[N_CANDIDATES, n_params]"]
    VMUTATE["vmap(mutator.mutate)<br/>Independent mutations"]
    NEWPROG["programs<br/>[N_CANDIDATES, n_params]"]
    
    CHOSEN --> REPEAT
    REPEAT --> VMUTATE
    VMUTATE --> NEWPROG
```

All new candidates are mutations of the single selected program, creating a star-like genealogy from each selection point. The mutation function uses independent random keys for each candidate, ensuring diversity in the offspring.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:301-305]()

### Mutation Parameters

The mutation behavior depends on the selected mutator type:

| Mutator | Standard Deviation | Change Percentage | Behavior |
|---------|-------------------|------------------|----------|
| `BasicMutator` | 1e-2 (minimal) or 1e-3 (extended) | 0.2 | Fixed mutation rate |
| `RandomlyAdaptiveMutator` | 1e-3 (initial) | 0.2 | Adapts mutation rate over time |

The `change_perc=0.2` parameter means approximately 20% of program parameters are mutated each generation.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:133-136]()

### Lineage Storage

The system maintains three parallel lists to track evolutionary history:

```python
l_imgs_series = []              # Visual progression
l_v_tot_n_successful_repr_series = []  # Performance metrics
selected_idx_series = []        # Selection decisions
```

Each selection event appends the complete simulation history for that generation, enabling post-hoc video generation that highlights the evolutionary path taken.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:237-299]()

## Performance Metrics

### Reproduction Success Tracking

The primary metric displayed during interactive evolution is cumulative successful reproduction count (`v_tot_n_successful_repr`). This is accumulated across simulation steps:

```python
v_tot_n_successful_repr += v_n_successful_repr
```

Successful reproduction requires:
1. Agent has sufficient energy (≥ `min_repr_energy_requirement`)
2. Adjacent empty space exists for offspring
3. Reproduction operation is selected by agent's neural network

This metric serves as an indirect fitness indicator, showing which programs successfully propagate their behavior.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:163-282]()

### Agent Parameter Separation

Before simulation steps, agent parameters must be separated from mutation parameters:

```python
agent_params, _ = vmap(mutator.split_params)(programs)
```

This is required because `step_env` with `mutate_programs=False` expects pure agent parameters without the additional mutation state carried by adaptive mutators.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:273-275]()

## Video Generation

### Evolution History Visualization

After completing interactive selection, the system can generate a video showing the complete evolutionary lineage with selected candidates highlighted:

```mermaid
graph TD
    SERIES["Stored Series Data<br/>l_imgs_series<br/>l_v_tot_n_successful_repr_series<br/>selected_idx_series"]
    ITER["Iterate Through Generations"]
    COMPOSE["compose_mosaic<br/>with selected_idx highlighting"]
    FRAMES["Video Frames"]
    SHOW["media.show_video"]
    
    SERIES --> ITER
    ITER --> COMPOSE
    COMPOSE --> FRAMES
    FRAMES --> SHOW
```

The green border highlighting in `compose_mosaic` allows viewers to track which candidate was selected at each generation, visualizing the evolutionary path through the fitness landscape.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:327-336]()

### Demonstration Run

The notebook includes a section to demonstrate the final evolved program in a larger environment:

```python
eval_env_width_type = "landscape"
eval_env_and_config = evm.get_env_and_config(ec_id, width_type=eval_env_width_type)
eval_st_env, _ = eval_env_and_config
```

This demonstration uses:
- Longer simulation (500 frames)
- Adaptive speed (`steps_per_frame` doubles at specified frames)
- Larger environment (`landscape` vs `petri`)
- Video output with step counter and speed indicator

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:434-494]()

## Result Evaluation

### Statistical Assessment with evaluate_biome

The final evolved program can be evaluated statistically using the `evaluate_biome` function defined in the notebook:

```mermaid
graph TD
    INITPROG["init_program<br/>chosen_program"]
    REPEAT["Repeat to n_max_programs"]
    FORILP["jax.lax.fori_loop<br/>n_steps iterations"]
    STEPENV["step_env<br/>do_reproduction=True<br/>mutate_programs=True"]
    COUNT["count_agents_f<br/>tot_agents_n"]
    EXTINCT["Check Extinction<br/>is_extinct"]
    METRICS["Return Metrics<br/>(tot_agents_n, is_extinct)"]
    
    INITPROG --> REPEAT
    REPEAT --> FORILP
    FORILP --> STEPENV
    STEPENV --> COUNT
    COUNT --> METRICS
    STEPENV --> EXTINCT
    EXTINCT --> METRICS
```

The function signature is:

```python
@partial(jit, static_argnames=["config", "agent_logic", "mutator", "n_steps", "n_max_programs"])
def evaluate_biome(key, st_env, config, agent_logic, mutator, n_steps,
                   init_program=None, n_max_programs=128)
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:355-386]()

### Evaluation Protocol

The evaluation process runs multiple independent trials:

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `n_reps` | 16 | Number of independent trials |
| `eval_n_steps` | 1000 | Simulation length |
| `eval_env_width_type` | `"landscape"` | Larger environment for testing |
| `n_max_programs` | 128 | Maximum program diversity |

Results are vectorized across all repetitions using `vmap`:

```python
b_tot_agents_n, b_is_extinct = jit(vmap(partial(
    evaluate_biome, st_env=eval_st_env, config=config, agent_logic=agent_logic,
    mutator=mutator, n_steps=eval_n_steps, init_program=chosen_program)))(jr.split(ku, n_reps))
```

This produces arrays of length `n_reps` containing total agent counts and extinction flags, from which mean and standard deviation can be computed.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:396-413]()

### Metrics Interpretation

The two primary metrics returned by `evaluate_biome` are:

1. **Total Agent Count (`tot_agents_n`)**: Sum of all agent cells across all simulation steps. Higher values indicate programs that maintain larger populations for longer durations.

2. **Extinction Flag (`is_extinct`)**: Binary indicator (0 or 1) showing whether the agent population went extinct by the end of simulation. Lower mean values indicate more robust programs.

These metrics complement the user's visual selection criteria with quantitative robustness measures.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:383-385](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:410-412]()

## Implementation Details

### JIT Compilation Strategy

The system uses selective JIT compilation for performance-critical sections while keeping the interactive loop interpretable:

```mermaid
graph LR
    COMPILED["JIT-Compiled Functions"]
    INTERP["Interpreted Loop"]
    
    COMPILED --> VSTEP["v_step_env"]
    COMPILED --> VGRAB["v_grab_images"]
    COMPILED --> VMUT["vmap(mutator.mutate)"]
    COMPILED --> EVAL["evaluate_biome"]
    
    INTERP --> UI["Widget Display"]
    INTERP --> YIELD["Yield for Selection"]
    INTERP --> APPEND["Lineage Tracking"]
```

The `v_step_env` and `v_grab_images` functions are marked with `@jit` decorator, but the main selection loop remains in Python to enable interactive widget integration.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:204-218](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:303-305]()

### Generator Pattern for Interaction

The `yield_for_change` decorator implements a generator-based control flow that pauses execution at selection points:

```python
@yield_for_change(button_list, 'description')
def f():
  while True:
    # ... run simulation ...
    x = yield  # Pause here for user selection
    # ... process selection ...
```

This pattern allows the simulation to run continuously until a user makes a selection, at which point control returns to process the choice before continuing the next generation.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:175-192](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:252-306]()

### Video Rendering Parameters

The system provides configurable video generation with adaptive speed:

```python
when_to_double_speed = [100, 200, 300, 400, 500]  # Frames to increase speed
when_to_reset_speed = []                          # Frames to reset to 1x
fps = 20
zoom_sz = 4  # Must be even for renderer compatibility
```

The `steps_per_frame` parameter starts at 2 or 4 and doubles at specified frames, allowing videos to show both early fine-grained behavior and later long-term dynamics within reasonable file sizes.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:444-473]()

---

# Page: Configuration Testing and Analysis

# Configuration Testing and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb](self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb)

</details>



## Purpose and Scope

This page documents the `run_configuration.ipynb` notebook, which provides tools for testing specific Biomaker CA configurations and analyzing their performance characteristics. Unlike the evolution notebooks that use meta-evolution algorithms to optimize agent programs (see [End-to-End Meta-Evolution](#3.2), [Petri Dish Evolution](#3.3), and [Interactive Evolution](#3.4)), this notebook focuses on **direct testing and statistical evaluation** of configurations with fixed or extracted agent programs.

The page covers:
- Selecting pre-defined configurations (`ec_id` values)
- Configuring agent logic and mutation parameters
- Running single simulations with video generation
- Evaluating configurations statistically using `evaluate_biome()`
- Extracting successful agent programs from completed simulations
- Measuring performance metrics (population sustainability, extinction rates)

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:8-14]()

## Workflow Overview

The configuration testing workflow follows a linear pipeline that allows researchers to test and analyze specific Biomaker CA setups without evolutionary optimization.

```mermaid
graph TB
    SELECT["Select Configuration<br/>(ec_id, env_width_type)"]
    LOGIC["Configure Agent Logic<br/>(BasicAgentLogic)"]
    MUTATOR["Configure Mutator<br/>(BasicMutator / RandomlyAdaptiveMutator)"]
    MODIFY["Optionally Modify Config<br/>(struct_integrity_cap, dissipation, etc.)"]
    SIMULATE["Run Simulation<br/>(step_env loop with video)"]
    EXTRACT["Extract Programs<br/>(from agent_id_grid)"]
    EVALUATE["Statistical Evaluation<br/>(evaluate_biome)"]
    METRICS["Analyze Metrics<br/>(tot_agents_n, is_extinct)"]
    
    SELECT --> LOGIC
    LOGIC --> MUTATOR
    MUTATOR --> MODIFY
    MODIFY --> SIMULATE
    SIMULATE --> EXTRACT
    EXTRACT --> EVALUATE
    SIMULATE --> EVALUATE
    EVALUATE --> METRICS
    
    style SIMULATE fill:#f9f9f9
    style EVALUATE fill:#f9f9f9
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:108-367]()

## Configuration Selection

The notebook uses `evm.get_env_and_config()` to load pre-defined environment configurations. Each configuration is identified by an `ec_id` string that determines the environment type definition and associated parameters.

### Available Configuration IDs

| ec_id | Environment Type | Description |
|-------|------------------|-------------|
| `"persistence"` | Persistence world | Tests long-term population sustainability |
| `"pestilence"` | Pestilence world | Includes disease/decay mechanisms |
| `"collaboration"` | Collaboration world | Emphasizes resource sharing |
| `"sideways"` | Sideways world | Alternative physics constraints |

### Environment Width Types

The `width_type` parameter controls the spatial dimensions of the simulation environment:

| width_type | Typical Dimensions | Use Case |
|-----------|-------------------|----------|
| `"wide"` | Extra wide | Large-scale population dynamics |
| `"landscape"` | Standard landscape | Default for most experiments |
| `"square"` | Square grid | Balanced spatial constraints |
| `"petri"` | Small petri dish | Constrained space experiments |

### Configuration Loading Process

```mermaid
graph LR
    INPUT["User Input:<br/>ec_id='pestilence'<br/>width_type='landscape'"]
    GET["evm.get_env_and_config()"]
    ENV["st_env<br/>(initial State)"]
    CONFIG["config<br/>(EnvConfig object)"]
    MODIFY["Modify Parameters:<br/>soil_unbalance_limit"]
    
    INPUT --> GET
    GET --> ENV
    GET --> CONFIG
    CONFIG --> MODIFY
```

The code initializes configurations at [run_configuration.ipynb:122-128]():

```python
env_and_config = evm.get_env_and_config(ec_id, width_type=env_width_type)
st_env, config = env_and_config
config.soil_unbalance_limit = soil_unbalance_limit
```

**Key Parameter:** `soil_unbalance_limit` controls soil balance mechanics:
- `0`: Original environment behavior (no self-balancing)
- `1/3`: Self-balancing environments (recommended for stable dynamics)

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:115-137]()

## Agent Logic and Mutator Configuration

The notebook configures two critical components that determine agent behavior and evolution dynamics.

### Agent Logic Selection

The `BasicAgentLogic` class implements the neural network-based decision-making system for agents. The `minimal_net` parameter controls network complexity:

```mermaid
graph TD
    AGENT_MODEL["agent_model parameter"]
    MINIMAL["'minimal'<br/>Smaller network<br/>Faster computation"]
    EXTENDED["'extended'<br/>Larger network<br/>More capacity"]
    LOGIC["BasicAgentLogic<br/>(config, minimal_net)"]
    PROGRAMS["Agent Programs<br/>(neural network weights)"]
    
    AGENT_MODEL --> MINIMAL
    AGENT_MODEL --> EXTENDED
    MINIMAL --> LOGIC
    EXTENDED --> LOGIC
    LOGIC --> PROGRAMS
```

**Initialization code** at [run_configuration.ipynb:130-131]():
```python
agent_logic = BasicAgentLogic(config, minimal_net=agent_model=="minimal")
```

### Mutator Configuration

The mutator determines how agent programs change during reproduction. Two implementations are available:

| Mutator Type | Class | Standard Deviation | Change Percentage | Characteristics |
|-------------|-------|-------------------|-------------------|-----------------|
| `"basic"` | `BasicMutator` | 1e-2 (minimal) or 1e-3 (extended) | 0.2 (20%) | Fixed mutation rate |
| `"randomly_adaptive"` | `RandomlyAdaptiveMutator` | 1e-3 (initial) | 0.2 (20%) | Adaptive mutation strength |

**Mutator initialization** at [run_configuration.ipynb:133-136]():
```python
sd = 1e-2 if mutator_type == "basic" and agent_model == "basic" else 1e-3
mutator = (BasicMutator(sd=sd, change_perc=0.2) if mutator_type == "basic"
           else RandomlyAdaptiveMutator(init_sd=sd, change_perc=0.2))
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:130-137]()

## Configuration Modification

The notebook provides a framework for modifying `EnvConfig` parameters to create custom experimental setups. Configuration objects must be copied before modification to trigger recompilation of JIT-compiled functions.

### Modifiable Configuration Parameters

```mermaid
graph TB
    CONFIG["EnvConfig Object"]
    
    subgraph "Physics Parameters"
        STRUCT["struct_integrity_cap<br/>(structural strength)"]
        LIFETIME["max_lifetime<br/>(agent longevity)"]
        DISSIP["dissipation_per_step<br/>(energy loss vector)"]
    end
    
    subgraph "State Parameters"
        AGENT_STATE["agent_state_size<br/>(agent memory)"]
        ENV_STATE["env_state_size<br/>(agent_state_size + 4)"]
    end
    
    subgraph "Soil Parameters"
        SOIL_UNBAL["soil_unbalance_limit<br/>(balance threshold)"]
    end
    
    CONFIG --> STRUCT
    CONFIG --> LIFETIME
    CONFIG --> DISSIP
    CONFIG --> AGENT_STATE
    CONFIG --> ENV_STATE
    CONFIG --> SOIL_UNBAL
    
    AGENT_STATE -.->|"must match"| ENV_STATE
```

### Configuration Modification Pattern

The notebook demonstrates configuration modification at [run_configuration.ipynb:168-192]():

**Critical requirement:** Create a new config object to trigger recompilation:
```python
import copy
config = copy.copy(config)
```

**Example modifications:**
- Simple parameters: `config.struct_integrity_cap = 100`
- Vector parameters: `config.dissipation_per_step = jp.array([0.02, 0.02])`
- Multiplicative changes: `config.dissipation_per_step = config.dissipation_per_step * 2`

**Special case - agent_state_size:**
Modifying `agent_state_size` requires updating `env_state_size` to maintain consistency:
```python
config.agent_state_size = 4
config.env_state_size = config.agent_state_size + 4
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:145-193]()

## Running Simulations

The notebook executes simulations using the core `step_env()` function in a loop, generating videos with adaptive frame rates to visualize long-term dynamics efficiently.

### Simulation Parameters

The simulation loop at [run_configuration.ipynb:214-273]() uses several configurable parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `N_MAX_PROGRAMS` | 128 | Maximum unique organisms (genetic diversity) |
| `n_frames` | 500 | Video frames (not simulation steps) |
| `steps_per_frame` | 2 | Initial steps per frame (increases over time) |
| `when_to_double_speed` | [100, 200, 300, 400, 500] | Frames where speed doubles |
| `when_to_reset_speed` | [] | Frames where speed resets |
| `fps` | 20 | Video playback framerate |
| `zoom_sz` | 4 | Image zoom factor |

### Simulation Execution Flow

```mermaid
graph TD
    INIT_PROGS["Initialize Programs<br/>vmap(agent_logic.initialize)"]
    INIT_MUT["Initialize Mutator State<br/>vmap(mutator.initialize)"]
    START_ENV["st_env<br/>(initial environment)"]
    
    LOOP_START["Frame Loop<br/>(n_frames iterations)"]
    CHECK_SPEED["Check Speed Changes<br/>(when_to_double_speed)"]
    STEP_LOOP["Step Loop<br/>(steps_per_frame iterations)"]
    STEP_ENV["step_env()<br/>(do_reproduction=True,<br/>mutate_programs=True)"]
    UPDATE["Update env, programs"]
    MAKE_FRAME["make_frame()<br/>(zoom + pad_text)"]
    VIDEO["VideoWriter.add_image()"]
    
    INIT_PROGS --> INIT_MUT
    INIT_MUT --> START_ENV
    START_ENV --> LOOP_START
    LOOP_START --> CHECK_SPEED
    CHECK_SPEED --> STEP_LOOP
    STEP_LOOP --> STEP_ENV
    STEP_ENV --> UPDATE
    UPDATE --> STEP_LOOP
    STEP_LOOP --> MAKE_FRAME
    MAKE_FRAME --> VIDEO
    VIDEO --> LOOP_START
```

### Program Initialization

Programs are initialized and mutated at [run_configuration.ipynb:235-238]():

```python
ku, key = jr.split(key)
programs = vmap(agent_logic.initialize)(jr.split(ku, N_MAX_PROGRAMS))
ku, key = jr.split(key)
programs = vmap(mutator.initialize)(jr.split(ku, programs.shape[0]), programs)
```

### Main Simulation Loop

The core simulation at [run_configuration.ipynb:256-271]() executes:

```python
with media.VideoWriter(out_file, shape=frame.shape[:2], fps=fps, crf=18) as video:
    video.add_image(frame)
    for i in tqdm.trange(n_frames):
        if i in when_to_double_speed:
            steps_per_frame *= 2
        if i in when_to_reset_speed:
            steps_per_frame = 1
        for j in range(steps_per_frame):
            step += 1
            key, ku = jr.split(key)
            env, programs = step_env(
                ku, env, config, agent_logic, programs, do_reproduction=True,
                mutate_programs=True, mutator=mutator)
        video.add_image(make_frame(env, step, steps_per_frame))
```

**Key features:**
- Adaptive speed: `steps_per_frame` doubles at specified frames to accelerate later simulation stages
- Text overlay: `pad_text()` adds step count and current speed to video frames
- Reproduction enabled: `do_reproduction=True` allows population dynamics
- Mutation enabled: `mutate_programs=True` with specified `mutator`

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:214-273]()

## Statistical Evaluation with evaluate_biome

The `evaluate_biome()` function provides quantitative performance metrics for configurations by running multiple independent trials and measuring population sustainability.

### Function Architecture

```mermaid
graph TD
    INPUTS["Input Parameters"]
    KEY["key (PRNG)"]
    ST_ENV["st_env (initial state)"]
    CONFIG_IN["config (EnvConfig)"]
    AGENT_LOGIC["agent_logic (BasicAgentLogic)"]
    MUTATOR_IN["mutator (Mutator)"]
    N_STEPS["n_steps (simulation length)"]
    INIT_PROG["init_program (optional)"]
    N_MAX["n_max_programs (128)"]
    
    INIT_COND{"init_program<br/>provided?"}
    INIT_NEW["Initialize Random<br/>Programs"]
    INIT_REPEAT["Repeat init_program<br/>n_max_programs times"]
    
    FORI_LOOP["jax.lax.fori_loop<br/>(n_steps iterations)"]
    BODY_F["body_f:<br/>step_env() +<br/>count_agents_f()"]
    ACCUMULATE["Accumulate<br/>tot_agents_n"]
    
    FINAL_COUNT["Final Agent Count"]
    CHECK_EXTINCT["is_extinct =<br/>(count == 0)"]
    
    OUTPUTS["Return:<br/>tot_agents_n,<br/>is_extinct"]
    
    INPUTS --> KEY
    INPUTS --> ST_ENV
    INPUTS --> CONFIG_IN
    INPUTS --> AGENT_LOGIC
    INPUTS --> MUTATOR_IN
    INPUTS --> N_STEPS
    INPUTS --> INIT_PROG
    INPUTS --> N_MAX
    
    INIT_PROG --> INIT_COND
    INIT_COND -->|"None"| INIT_NEW
    INIT_COND -->|"Provided"| INIT_REPEAT
    
    INIT_NEW --> FORI_LOOP
    INIT_REPEAT --> FORI_LOOP
    
    FORI_LOOP --> BODY_F
    BODY_F --> ACCUMULATE
    ACCUMULATE --> FORI_LOOP
    
    FORI_LOOP --> FINAL_COUNT
    FINAL_COUNT --> CHECK_EXTINCT
    CHECK_EXTINCT --> OUTPUTS
```

### Function Implementation

The `evaluate_biome()` function is defined at [run_configuration.ipynb:300-327]():

**Function signature:**
```python
@partial(jit, static_argnames=["config", "agent_logic", "mutator", "n_steps", "n_max_programs"])
def evaluate_biome(key, st_env, config, agent_logic, mutator, n_steps,
                   init_program=None, n_max_programs=128)
```

**Core simulation loop (fori_loop body):**
```python
def body_f(i, carry):
    key, env, programs, tot_agents_n = carry
    ku, key = jr.split(key)
    
    env, programs = step_env(
        ku, env, config, agent_logic, programs, do_reproduction=True,
        mutate_programs=True, mutator=mutator)
    
    tot_agents_n += count_agents_f(env, config.etd)
    return key, env, programs, tot_agents_n
```

**Extinction detection:**
```python
is_extinct = (count_agents_f(env, config.etd) == 0).astype(jp.int32)
return tot_agents_n, is_extinct
```

### Performance Metrics

| Metric | Type | Interpretation |
|--------|------|----------------|
| `tot_agents_n` | `int` | Total agent-steps across simulation (higher = better sustainability) |
| `is_extinct` | `0 or 1` | Binary extinction indicator (0 = survived, 1 = extinct) |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:296-328]()

## Program Extraction

The notebook demonstrates extracting successful agent programs from completed simulations for subsequent evaluation or transfer to different environments.

### Extraction Process

```mermaid
graph TD
    ENV["Final Environment<br/>(env after simulation)"]
    AGENT_ID["agent_id_grid<br/>(N_MAX_PROGRAMS indices)"]
    TYPE_GRID["type_grid<br/>(material types)"]
    
    FLATTEN["Flatten Grids"]
    IS_AGENT["is_agent_flat =<br/>etd.is_agent_fn(type_grid)"]
    AID_FLAT["aid_flat"]
    
    SEGMENT["segment_sum:<br/>Count agents per ID"]
    N_ALIVE["n_alive_per_id<br/>(population per program)"]
    
    FILTER["Filter: n_alive_per_id > 0"]
    ALIVE_PROGS["alive_programs<br/>(extracted programs)"]
    
    SELECT["Select Subset:<br/>alive_programs[:n_reps]"]
    INIT_PROGS["init_programs<br/>(for evaluation)"]
    
    ENV --> AGENT_ID
    ENV --> TYPE_GRID
    
    AGENT_ID --> FLATTEN
    TYPE_GRID --> FLATTEN
    FLATTEN --> IS_AGENT
    FLATTEN --> AID_FLAT
    
    IS_AGENT --> SEGMENT
    AID_FLAT --> SEGMENT
    SEGMENT --> N_ALIVE
    
    N_ALIVE --> FILTER
    FILTER --> ALIVE_PROGS
    ALIVE_PROGS --> SELECT
    SELECT --> INIT_PROGS
```

### Extraction Implementation

The extraction code at [run_configuration.ipynb:348-356]() performs:

```python
# Extract a living program from the final environment.
aid_flat = env.agent_id_grid.flatten()
is_agent_flat = config.etd.is_agent_fn(env.type_grid).flatten().astype(jp.float32)
n_alive_per_id = jax.ops.segment_sum(is_agent_flat, aid_flat, num_segments=N_MAX_PROGRAMS)
alive_programs = programs[n_alive_per_id>0]
print("Extracted {} programs.".format(alive_programs.shape[0]))
assert alive_programs.shape[0] >= n_reps, "Not enough alive programs found."

init_programs = alive_programs[:n_reps]
```

**Key operations:**
- `agent_id_grid.flatten()`: Creates flat array of agent IDs
- `etd.is_agent_fn()`: Boolean mask identifying agent cells
- `segment_sum()`: Aggregates agent counts by program ID
- Filter by `n_alive_per_id > 0`: Selects only programs with living agents

### Evaluation Modes

The notebook supports two evaluation modes at [run_configuration.ipynb:338-356]():

| Mode | `init_programs` Value | Use Case |
|------|----------------------|----------|
| `"initialization"` | `None` | Test random initialization performance |
| `"extracted"` | Extracted programs | Test evolved programs from prior simulation |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:338-367]()

## Batch Evaluation and Statistical Analysis

The notebook uses vectorized evaluation (`vmap`) to run multiple independent trials in parallel, providing statistical robustness for configuration assessment.

### Batch Evaluation Architecture

```mermaid
graph LR
    KEYS["PRNG Keys<br/>jr.split(ku, n_reps)"]
    INIT_PROGS["init_programs<br/>(optional)"]
    
    VMAP["vmap(evaluate_biome)"]
    
    subgraph "Parallel Trials"
        TRIAL1["Trial 1<br/>(independent sim)"]
        TRIAL2["Trial 2<br/>(independent sim)"]
        TRIALN["Trial n_reps<br/>(independent sim)"]
    end
    
    RESULTS["Results Arrays"]
    TOT_AGENTS["b_tot_agents_n<br/>(shape: [n_reps])"]
    EXTINCT["b_is_extinct<br/>(shape: [n_reps])"]
    
    STATS["Statistical Summary"]
    MEAN["mean()"]
    STD["std()"]
    
    KEYS --> VMAP
    INIT_PROGS --> VMAP
    VMAP --> TRIAL1
    VMAP --> TRIAL2
    VMAP --> TRIALN
    
    TRIAL1 --> RESULTS
    TRIAL2 --> RESULTS
    TRIALN --> RESULTS
    
    RESULTS --> TOT_AGENTS
    RESULTS --> EXTINCT
    
    TOT_AGENTS --> STATS
    EXTINCT --> STATS
    STATS --> MEAN
    STATS --> STD
```

### Batch Evaluation Code

The batch evaluation at [run_configuration.ipynb:359-366]() executes:

```python
key, ku = jr.split(key)
b_tot_agents_n, b_is_extinct = jit(vmap(partial(
    evaluate_biome, st_env=st_env, config=config, agent_logic=agent_logic,
    mutator=mutator, n_steps=n_steps)))(jr.split(ku, n_reps), init_program=init_programs)

print("Total number of agents", b_tot_agents_n, b_tot_agents_n.mean(), b_tot_agents_n.std())
print("Extinction events", b_is_extinct, b_is_extinct.mean(), b_is_extinct.std())
```

**Key components:**
- `partial()`: Pre-fills common parameters for `evaluate_biome`
- `vmap()`: Vectorizes function across first argument (keys)
- `jit()`: JIT-compiles entire batch evaluation for performance
- `jr.split(ku, n_reps)`: Generates independent PRNG keys per trial
- `init_program=init_programs`: Broadcasts programs to all trials

### Evaluation Parameters

**Standard settings** at [run_configuration.ipynb:342-343]():
- `n_steps = 1000`: Steps per trial (shorter than visualization simulations)
- `n_reps = 16`: Number of independent trials for statistical sampling

### Statistical Outputs

**For population sustainability:**
- Individual trial values: `b_tot_agents_n` (array of 16 values)
- Mean: `b_tot_agents_n.mean()` (average agent-steps across trials)
- Std: `b_tot_agents_n.std()` (variability in population dynamics)

**For extinction rate:**
- Individual outcomes: `b_is_extinct` (binary array)
- Mean: `b_is_extinct.mean()` (extinction probability)
- Std: `b_is_extinct.std()` (consistency of survival)

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:331-367]()

## Performance Considerations

The notebook implements several JAX optimization patterns to enable efficient configuration testing:

### JIT Compilation Strategy

The `evaluate_biome()` function uses static argument specification for optimal compilation:

```python
@partial(jit, static_argnames=["config", "agent_logic", "mutator", "n_steps", "n_max_programs"])
```

**Static arguments:**
- `config`: `EnvConfig` object (triggers recompilation when changed)
- `agent_logic`: `BasicAgentLogic` instance
- `mutator`: Mutator implementation
- `n_steps`: Simulation length
- `n_max_programs`: Maximum program count

**Impact:** Each unique configuration triggers one compilation; subsequent evaluations with same static arguments reuse compiled code.

### Vectorization with vmap

Batch evaluation uses `vmap()` to parallelize independent trials:

```python
vmap(partial(evaluate_biome, ...))(jr.split(ku, n_reps), init_program=init_programs)
```

**Benefits:**
- Parallel execution across trials on GPU/TPU
- Single kernel launch for all trials
- Efficient memory utilization

### fori_loop for Simulation Steps

Internal to `evaluate_biome()`, the simulation uses `jax.lax.fori_loop()`:

```python
key, env, programs, tot_agents_n = jax.lax.fori_loop(
    0, n_steps, body_f, (key, st_env, programs, 0))
```

**Advantages over Python loop:**
- Compiles to single XLA operation
- Eliminates Python interpreter overhead
- Enables loop unrolling optimizations

**Typical performance:** 16 trials × 1000 steps evaluated in seconds (with JIT warmup), as noted at [run_configuration.ipynb:359-364]().

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:300-364]()

## Common Use Cases

### Testing Default Configurations

Evaluate how different `ec_id` values perform with default settings:

```python
ec_id = "pestilence"  # or "persistence", "collaboration", "sideways"
env_and_config = evm.get_env_and_config(ec_id, width_type="landscape")
# ... run evaluation
```

### Comparing Agent Logic Complexity

Test performance difference between minimal and extended networks:

```python
agent_logic_minimal = BasicAgentLogic(config, minimal_net=True)
agent_logic_extended = BasicAgentLogic(config, minimal_net=False)
# ... evaluate each
```

### Analyzing Mutation Strategies

Compare fixed vs. adaptive mutation:

```python
basic_mutator = BasicMutator(sd=1e-3, change_perc=0.2)
adaptive_mutator = RandomlyAdaptiveMutator(init_sd=1e-3, change_perc=0.2)
# ... evaluate with each mutator
```

### Testing Configuration Modifications

Evaluate impact of parameter changes:

```python
import copy
config_modified = copy.copy(config)
config_modified.struct_integrity_cap = 200  # doubled
config_modified.max_lifetime = 1000  # doubled
# ... run evaluation with modified config
```

### Cross-Environment Transfer

Extract programs from one environment and test in another:

```python
# Run in "pestilence", extract programs
# ... (extraction code)
# Load different environment
st_env_new, config_new = evm.get_env_and_config("collaboration", ...)
# Evaluate extracted programs in new environment
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:115-367]()

---

# Page: Extensions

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

# Page: Eruption Extension

# Eruption Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/display_utils.py](self_organising_systems/biomakerca/display_utils.py)
- [self_organising_systems/biomakerca/extensions/eruption.py](self_organising_systems/biomakerca/extensions/eruption.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Eruption extension adds catastrophic environmental challenges to the Biomaker CA system by introducing two new materials: **LAVA** and **FIRE**. These materials create dynamic, destructive environments that test the resilience and adaptability of evolved agent populations. This extension enables research into evolutionary pressure, survival strategies, and robustness under extreme conditions.

The extension modifies the environment type system (see [Environment System](#2.1)) and adds specialized exclusive operations (see [Simulation Engine and Step Execution](#2.3)). For general Biomaker CA architecture, see [Biomaker CA System](#2). For how this extension is used in cross-environment evolution experiments, see [Small Worlds Evolution](#3.1).

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:1-16]()

---

## Material Properties

### Material Definitions

The Eruption extension introduces two new materials with distinct physical behaviors:

| Material | Type ID | Color (RGB) | Structural Decay | Gravity | Aging | Structural Propagation |
|----------|---------|-------------|------------------|---------|-------|----------------------|
| **LAVA** | Added to enum | (76, 0, 19) | 1 | Yes | Yes | Yes |
| **FIRE** | Added to enum | (207, 16, 32) | -1 | Yes | Yes | No |

**Key Properties:**
- **LAVA**: Propagates structural integrity (structural_decay=1), flows under gravity, ages over time, and can ignite burnable cells
- **FIRE**: Negative structural decay (-1), also a gravity material, ages rapidly, spreads to burnable cells, then self-extinguishes

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:36-44]()

### Burnable Agent Types

Three agent specializations are vulnerable to ignition:

```mermaid
graph TD
    LAVA["LAVA material"]
    FIRE["FIRE material"]
    
    LEAF["AGENT_LEAF"]
    FLOWER["AGENT_FLOWER"]
    SEXUAL["AGENT_FLOWER_SEXUAL"]
    UNSPEC["AGENT_UNSPECIALIZED"]
    
    LAVA -->|"can ignite"| LEAF
    LAVA -->|"can ignite"| FLOWER
    LAVA -->|"can ignite"| SEXUAL
    LAVA -->|"can ignite"| UNSPEC
    
    FIRE -->|"can spread to"| LEAF
    FIRE -->|"can spread to"| FLOWER
    FIRE -->|"can spread to"| SEXUAL
    FIRE -->|"can spread to"| UNSPEC
    
    LEAF -->|"becomes"| FIRE
    FLOWER -->|"becomes"| FIRE
    SEXUAL -->|"becomes"| FIRE
    UNSPEC -->|"becomes"| FIRE
```

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:80-85]()

---

## EruptionTypeDef Class

### Class Hierarchy and Extension

```mermaid
graph TD
    DefaultTypeDef["DefaultTypeDef<br/>(evm.DefaultTypeDef)"]
    EruptionTypeDef["EruptionTypeDef<br/>(extends DefaultTypeDef)"]
    
    DefaultTypeDef -->|"inherits from"| EruptionTypeDef
    
    MATERIALS["ERUPTION_MATERIALS<br/>DEFAULT_MATERIALS + ['LAVA', 'FIRE']"]
    COLORS["ERUPTION_TYPE_COLOR_DICT<br/>+ LAVA/FIRE colors"]
    DECAY["ERUPTION_STRUCTURE_DECAY_MATS_DICT<br/>+ LAVA: 1, FIRE: -1"]
    
    MATERIALS --> EruptionTypeDef
    COLORS --> EruptionTypeDef
    DECAY --> EruptionTypeDef
    
    EruptionTypeDef -->|"modifies"| gravity_mats["gravity_mats<br/>+ [LAVA, FIRE]"]
    EruptionTypeDef -->|"modifies"| propagate_structure_mats["propagate_structure_mats<br/>+ [LAVA]"]
    EruptionTypeDef -->|"modifies"| aging_mats["aging_mats<br/>+ [LAVA, FIRE]"]
```

The `EruptionTypeDef` class extends the base type definition system by:

1. **Adding materials to constants**: Concatenates LAVA and FIRE to `ERUPTION_MATERIALS` list
2. **Defining visual appearance**: Maps materials to RGB colors in `ERUPTION_TYPE_COLOR_DICT`
3. **Setting structural properties**: Configures decay behavior in `ERUPTION_STRUCTURE_DECAY_MATS_DICT`
4. **Registering physics behaviors**: Adds materials to behavior category arrays

**Implementation Details:**
- Constructed via `super().__init__()` with eruption-specific dictionaries
- Uses `jp.concatenate()` to append new material type IDs to existing behavior arrays
- LAVA included in `propagate_structure_mats` but not `structural_mats` (propagates but isn't structural itself)

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:46-74]()

---

## Cell Operations

### LAVA Cell Operation

`lava_cell_op(key, perc, config)` implements LAVA's exclusive behavior with three sequential checks:

#### LAVA Behavior Flow

```mermaid
graph TD
    START["lava_cell_op called"]
    
    CHECK1{"Age >= 200<br/>AND<br/>random < 0.05?"}
    EXTINGUISH["Set self to VOID<br/>(extinguish)"]
    DONE1["Return - done"]
    
    CHECK2{"Can fall down?<br/>(neigh[7] is intangible)"}
    FALL["Let gravity handle it"]
    DONE2["Return - done"]
    
    CHECK3{"Can fall to side?<br/>(side + down-side<br/>both intangible)"}
    SIDE_FALL["Swap with random side<br/>(3 or 5)"]
    DONE3["Return - done"]
    
    CHECK4{"Random neighbor<br/>is burnable?"}
    IGNITE["Set neighbor to FIRE"]
    DONE4["Return"]
    
    START --> CHECK1
    CHECK1 -->|"Yes"| EXTINGUISH --> DONE1
    CHECK1 -->|"No"| CHECK2
    CHECK2 -->|"Yes"| FALL --> DONE2
    CHECK2 -->|"No"| CHECK3
    CHECK3 -->|"Yes"| SIDE_FALL --> DONE3
    CHECK3 -->|"No"| CHECK4
    CHECK4 -->|"Yes"| IGNITE --> DONE4
    CHECK4 -->|"No"| DONE4
```

**Operation Parameters:**
- `key`: JAX random key for stochastic decisions
- `perc`: Perception tuple `(neigh_type, neigh_state, neigh_id)` - 9-cell neighborhood
- `config`: Environment configuration containing `etd` (EnvTypeDef)

**Return Structure:**
- Returns `env_logic.ExclusiveOp` containing two `UpdateOp` instances:
  - Target update: modifications to target cell
  - Actor update: modifications to actor cell (self)

**Key Implementation Details:**
- **Extinguishment** (line 114-120): After `min_age=200`, `extinction_prob=0.05` per step
- **Gravity behavior** (line 126-129): Checks `neigh_type[7]` (below) for intangible materials
- **Side falling** (line 136-163): Randomly chooses left (3) or right (5), verifies both side and diagonal-down are intangible, then swaps positions
- **Ignition** (line 170-177): Randomly selects one of 8 neighbors (excluding self at index 4), converts burnable types to FIRE

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:87-182]()

### FIRE Cell Operation

`fire_cell_op(key, perc, config)` implements simpler but more aggressive spreading behavior:

#### FIRE Behavior Logic

```mermaid
graph LR
    START["fire_cell_op called"]
    
    EXTINGUISH_CHECK{"Age >= 10<br/>AND<br/>random < 0.2?"}
    SPREAD_CHECK{"Random neighbor<br/>is burnable?"}
    
    BOTH["Extinguish AND Spread"]
    EXTINGUISH_ONLY["Extinguish<br/>(self to VOID)"]
    SPREAD_ONLY["Spread<br/>(neighbor to FIRE)"]
    NEITHER["No action"]
    
    START --> EXTINGUISH_CHECK
    START --> SPREAD_CHECK
    
    EXTINGUISH_CHECK -->|"Yes"| EC["extinguish = true"]
    EXTINGUISH_CHECK -->|"No"| ENO["extinguish = false"]
    SPREAD_CHECK -->|"Yes"| SC["spread = true"]
    SPREAD_CHECK -->|"No"| SNO["spread = false"]
    
    EC --> COMB1
    ENO --> COMB1
    SC --> COMB1
    SNO --> COMB1
    
    COMB1{"Check combinations"}
    
    COMB1 -->|"both true"| BOTH
    COMB1 -->|"only extinguish"| EXTINGUISH_ONLY
    COMB1 -->|"only spread"| SPREAD_ONLY
    COMB1 -->|"neither"| NEITHER
```

**Implementation Highlights:**
- **Rapid aging**: `min_age=10` (vs LAVA's 200)
- **Higher extinction probability**: `extinction_prob=0.2` (vs LAVA's 0.05)
- **Simultaneous logic**: Both extinguishment and spreading are checked independently
- **Target selection** (line 213): Target is random neighbor if burnable, else self (for self-extinguishment)
- **Update redundancy** (line 214-215): Extinguishment placed in both target and actor updates to handle self-targeting case

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:186-234]()

### Exclusive Function Registration

```python
make_eruption_excl_fs(etd)
```

Creates tuple of `(type_id, operation_function)` pairs for exclusive operation dispatch:

```mermaid
graph LR
    EXCL["make_eruption_excl_fs"]
    
    AIR["(etd.types.AIR,<br/>cells_logic.air_cell_op)"]
    EARTH["(etd.types.EARTH,<br/>cells_logic.earth_cell_op)"]
    LAVA["(etd.types.LAVA,<br/>lava_cell_op)"]
    FIRE["(etd.types.FIRE,<br/>fire_cell_op)"]
    
    EXCL --> AIR
    EXCL --> EARTH
    EXCL --> LAVA
    EXCL --> FIRE
    
    STEP["step_env function"]
    
    AIR --> STEP
    EARTH --> STEP
    LAVA --> STEP
    FIRE --> STEP
```

This tuple is passed to `step_env()` to enable dispatch of exclusive operations based on cell type.

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:237-243]()

---

## Environment Creation

### Configuration

```python
get_eruption_config()
```

Returns an `EnvConfig` instance configured for eruption scenarios:

- **Base environment**: Uses "persistence" environment as template
- **Width type**: "petri" (constrained width)
- **Height parameter**: `h=10` (default small height)
- **Type definition**: `EruptionTypeDef()` instance

This configuration is minimal and intended as a starting point for eruption experiments.

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:246-252]()

### Environment Initialization

```python
create_eruption_env(h, config)
```

Creates the specialized eruption testing environment:

**Parameters:**
- `h`: Height of environment (in cells)
- `config`: Environment configuration

**Environment Structure:**
- **Fixed width**: `w = 360` cells (regardless of height parameter)
- **Base creation**: Uses `evm.create_default_environment(config, h, w)`
- **Seed placement**: Places initial agent seed at `(w//2, config)` (center x-position)

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:256-264]()

---

## Dynamic Lava Injection

### Primary Injection Function

```mermaid
graph TD
    FUNC["add_eruption_lava_f(key, env, etd)"]
    
    subgraph LEFT["Left Side: Wave Pattern"]
        L1["side_lengths = w*2/5"]
        L2["wave_max_stop = side_lengths/10"]
        L3["wave_lava_perc:<br/>max=1.0 for first 10%<br/>linear decay to 0.25"]
        L4["Triggered with 0.5% probability"]
        L5["update_slice_with_lava<br/>at (1, 0)"]
    end
    
    subgraph RIGHT["Right Side: Frequency Pattern"]
        R1["side_lengths = w*2/5"]
        R2["freq_lava_perc:<br/>linear 0.001 to 0.007"]
        R3["Always active"]
        R4["update_slice_with_lava<br/>at (1, -side_lengths)"]
    end
    
    FUNC --> LEFT
    FUNC --> RIGHT
    
    LEFT --> OUTPUT["Modified env"]
    RIGHT --> OUTPUT
```

**Asymmetric Injection Strategy:**

The function implements two distinct lava injection patterns on opposite sides of the environment:

| Side | Position | Length | Pattern Type | Activation | Max Probability |
|------|----------|--------|--------------|------------|----------------|
| **Left** | Column 0 | `w*2/5` | Wave (periodic) | 0.5% per step | 100% (first 10%), tapers to 25% |
| **Right** | Column `-w*2/5` | `w*2/5` | Frequency (constant) | Always active | 0.7% (gradual increase) |

**Behavior:**
- **Wave pattern (left)**: Creates occasional large lava events that flow inward
- **Frequency pattern (right)**: Provides constant low-level lava drip that gradually increases along the edge

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:267-300]()

### Slice Update Utility

```python
@partial(jit, static_argnames=["etd"])
def update_slice_with_lava(key, env, r, c, lava_perc, etd)
```

Low-level function for placing lava in a rectangular slice of the environment:

**Parameters:**
- `key`: Random key for sampling
- `env`: Environment tuple `(type_grid, state_grid, agent_id_grid)`
- `r`, `c`: Row and column position for slice origin
- `lava_perc`: Array of probabilities (shape determines slice size)
- `etd`: EnvTypeDef instance

**Implementation Steps:**

```mermaid
graph TD
    START["update_slice_with_lava called"]
    
    SAMPLE["Sample lava_mask<br/>using uniform < lava_perc"]
    
    UPDATE_TYPE["type_grid:<br/>LAVA where mask=1<br/>unchanged where mask=0"]
    UPDATE_STATE["state_grid:<br/>zeros where mask=1<br/>unchanged where mask=0"]
    UPDATE_ID["agent_id_grid:<br/>0 where mask=1<br/>unchanged where mask=0"]
    
    DYNAMIC["Use jax.lax.dynamic_update_slice<br/>for efficient in-place update"]
    
    RETURN["Return modified Environment"]
    
    START --> SAMPLE
    SAMPLE --> UPDATE_TYPE
    SAMPLE --> UPDATE_STATE
    SAMPLE --> UPDATE_ID
    UPDATE_TYPE --> DYNAMIC
    UPDATE_STATE --> DYNAMIC
    UPDATE_ID --> DYNAMIC
    DYNAMIC --> RETURN
```

**Performance Optimization:**
- JIT compiled with `etd` as static argument
- Uses `jax.lax.dynamic_update_slice()` for efficient grid updates
- Maintains JAX pure function properties (no in-place mutation)

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:303-335]()

---

## Resilience Testing Functions

### General Eruption Runner

```python
run_eruption_env(key, config, programs, env, agent_logic, mutator, 
                 n_steps, zoom_sz=12, steps_per_frame=2, 
                 when_to_double_speed=[100, 500, 1000, 2000, 5000])
```

Runs a full eruption simulation with video output:

**Workflow:**
1. Initialize exclusive functions via `make_eruption_excl_fs(config.etd)`
2. For each step:
   - Call `add_eruption_lava_f()` to inject lava
   - Call `step_env()` with reproduction and mutation enabled
   - Generate video frame every `steps_per_frame` steps
3. Dynamically increase `steps_per_frame` at specified milestones for efficiency

**Video Generation:**
- FPS: 20
- Zoom factor: configurable `zoom_sz`
- Output: "video.mp4" with CRF=18 compression

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:340-371]()

### Frequency Lava Test

```python
test_freq_lava(key, st_env, config, init_program, agent_logic, mutator, zoom_sz=8)
```

Progressive stress test that incrementally increases lava frequency until population extinction:

#### Test Protocol

```mermaid
graph TD
    START["Initialize:<br/>freq_lava_perc = 0.00025"]
    
    RUN["Run 250 steps<br/>with current frequency"]
    
    CHECK{"Agents alive?"}
    
    INCREASE["freq_lava_perc += 0.00025<br/>Print 'Survived'"]
    
    FAIL["Print 'Not survived'<br/>Break loop"]
    
    MAXCHECK{"freq_lava_perc<br/>< 1.0?"}
    
    FINAL["Run 250 more steps<br/>at final frequency"]
    
    VIDEO["Generate video.mp4<br/>with frequency overlay"]
    
    START --> RUN
    RUN --> CHECK
    CHECK -->|"Yes"| INCREASE
    CHECK -->|"No"| FAIL
    INCREASE --> MAXCHECK
    MAXCHECK -->|"Yes"| RUN
    MAXCHECK -->|"No"| FINAL
    FAIL --> FINAL
    FINAL --> VIDEO
```

**Test Parameters:**
- **Initial frequency**: 0.00025 (0.025%)
- **Increment**: 0.00025 per survival
- **Test duration**: 250 steps per frequency level
- **Injection pattern**: Uniform across full width at row 1
- **Text overlay**: Displays current frequency percentage

**Population Capacity:**
- `N_MAX_PROGRAMS = 128` agent slots

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:374-464]()

### Wave Lava Test

```python
test_wave_lava(key, st_env, config, init_program, agent_logic, mutator, zoom_sz=8)
```

Similar to frequency test but using periodic wave patterns:

**Differences from Frequency Test:**

| Parameter | Frequency Test | Wave Test |
|-----------|----------------|-----------|
| Initial value | 0.00025 (0.025%) | 0.25 (25%) |
| Increment | 0.00025 | 0.05 |
| Pattern | Constant low drip | Periodic full wave |
| First period | No lava | 250 steps with no lava injection |

**Wave Pattern Behavior:**
- First 250 steps: No lava (adaptation period)
- Subsequently: Full-width lava wave every 250 steps
- Each wave uses `wave_lava_perc * ones` for uniform probability

**Confirmation Round:**
- If agents survive at `wave_lava_perc >= 1.0`, runs additional 250 steps to confirm survival
- Prints "Confirmed survived" or "Actually not survived"

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:467-577]()

---

## Integration with Evolution System

### Code Entity Integration Map

```mermaid
graph TB
    subgraph ERUPTION["Eruption Extension"]
        ETD["EruptionTypeDef"]
        LAVA_OP["lava_cell_op"]
        FIRE_OP["fire_cell_op"]
        EXCL["make_eruption_excl_fs"]
        ADD_LAVA["add_eruption_lava_f"]
    end
    
    subgraph CORE["Core Biomaker CA"]
        STEP_ENV["step_env<br/>(step_maker.py)"]
        ENV_LOGIC["env_logic module"]
        ENVIRONMENTS["environments module"]
        AGENT_LOGIC["agent_logic module"]
    end
    
    subgraph EVOLUTION["Evolution Notebooks"]
        SMALL_WORLDS["evolving_in_small_worlds.ipynb"]
        E2E["e2e_evolution.ipynb"]
        INTERACTIVE["interactive_evolution.ipynb"]
    end
    
    ETD -->|"extends"| ENVIRONMENTS
    LAVA_OP -->|"uses"| ENV_LOGIC
    FIRE_OP -->|"uses"| ENV_LOGIC
    
    EXCL --> STEP_ENV
    ADD_LAVA --> ENVIRONMENTS
    
    ETD --> SMALL_WORLDS
    EXCL --> SMALL_WORLDS
    ADD_LAVA --> SMALL_WORLDS
    
    STEP_ENV --> SMALL_WORLDS
    STEP_ENV --> E2E
    STEP_ENV --> INTERACTIVE
    
    AGENT_LOGIC --> STEP_ENV
```

### Usage in Evolution Experiments

The Eruption extension is primarily used in cross-environment adaptation experiments:

1. **Initial Evolution**: Agents evolved in "persistence" environment (benign)
2. **DNA Adaptation**: `adapt_dna_to_different_basic_logic()` transfers programs to eruption config
3. **Testing**: Adapted programs tested with `test_freq_lava()` or `test_wave_lava()`
4. **Evaluation**: Survival metrics measure resilience and adaptation

**Key Functions Used Together:**
```python
# From evolving_in_small_worlds.ipynb workflow
config_eruption = get_eruption_config()
excl_fs = make_eruption_excl_fs(config_eruption.etd)
env = create_eruption_env(h, config_eruption)
test_freq_lava(key, env, config_eruption, adapted_dna, agent_logic, mutator)
```

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:1-578]()

---

## Summary

The Eruption extension provides a complete system for testing agent resilience under catastrophic environmental conditions:

**Core Components:**
- **EruptionTypeDef**: Extended type system with LAVA and FIRE materials
- **Cell operations**: `lava_cell_op()` and `fire_cell_op()` implement material behaviors
- **Dynamic injection**: `add_eruption_lava_f()` creates asymmetric lava patterns
- **Testing utilities**: `test_freq_lava()` and `test_wave_lava()` provide standardized resilience tests

**Design Philosophy:**
- **Gradual pressure**: Tests incrementally increase lava intensity to find survival thresholds
- **Stochastic behavior**: Both materials use probabilistic rules for realistic dynamics
- **Integration**: Seamlessly extends existing Biomaker CA infrastructure without modifying core systems

**Research Applications:**
- Evolutionary pressure for robustness
- Cross-environment generalization testing
- Adaptation and learning under extreme conditions
- Population dynamics under resource scarcity

**Sources:** [self_organising_systems/biomakerca/extensions/eruption.py:1-578]()

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/cells_logic.py](self_organising_systems/biomakerca/cells_logic.py)
- [self_organising_systems/biomakerca/display_utils.py](self_organising_systems/biomakerca/display_utils.py)
- [self_organising_systems/biomakerca/extensions/eruption.py](self_organising_systems/biomakerca/extensions/eruption.py)
- [self_organising_systems/biomakerca/utils.py](self_organising_systems/biomakerca/utils.py)
- [setup.py](setup.py)

</details>



This page documents supporting utilities and infrastructure components used throughout the Biomaker CA system. These utilities provide essential functionality for array manipulation, DNA persistence, visualization, and helper functions that enable the core simulation and evolution frameworks.

For information about the simulation engine that uses these utilities, see [Simulation Engine and Step Execution](#2.3). For details on video generation patterns in evolution experiments, see [Video Generation and Visualization](#8.2).

## Overview of Utility Modules

The Biomaker CA system relies on two primary utility modules that provide infrastructure across all components:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `utils.py` | Core utilities for array operations, DNA persistence, and helper functions | `dotdict`, `vmap2`, `split_2d`, `conditional_update`, `arrayContains`, `save_dna`, `load_dna`, `stringify_class` |
| `display_utils.py` | Visualization and image manipulation utilities | `zoom`, `add_text_to_img`, `imshow`, `np2pil`, `tile2d`, `grab_plot` |

Sources: [self_organising_systems/biomakerca/utils.py:1-146](), [self_organising_systems/biomakerca/display_utils.py:1-105]()

## Array Operations and JAX Utilities

### Core Array Utilities

The `utils.py` module provides several JAX-compatible array operation utilities that are used extensively throughout the codebase:

```mermaid
graph TD
    subgraph "Array Utilities in utils.py"
        vmap2["vmap2<br/>Double vectorization"]
        split_2d["split_2d<br/>2D PRNG key splitting"]
        conditional_update["conditional_update<br/>Conditional array updates"]
        arrayContains["arrayContains<br/>Membership testing"]
    end
    
    subgraph "Usage Locations"
        cell_logic["cells_logic.py<br/>Material behaviors"]
        env_logic["env_logic.py<br/>Environment updates"]
        eruption["eruption.py<br/>Extension logic"]
        agent_logic["agent_logic.py<br/>Agent decisions"]
    end
    
    vmap2 --> agent_logic
    split_2d --> agent_logic
    conditional_update --> cell_logic
    conditional_update --> eruption
    arrayContains --> cell_logic
    arrayContains --> eruption
```

**Diagram: Array Operation Utilities and Their Usage**

Sources: [self_organising_systems/biomakerca/utils.py:30-49](), [self_organising_systems/biomakerca/cells_logic.py:38-39](), [self_organising_systems/biomakerca/extensions/eruption.py:31-32]()

### vmap2: Double Vectorization

The `vmap2` function provides convenient double vectorization for operations on 2D grids:

[self_organising_systems/biomakerca/utils.py:30]()

```python
vmap2 = lambda f: vmap(vmap(f))
```

This utility applies JAX's `vmap` twice, enabling efficient vectorization of cell-level operations across entire 2D grids. It is commonly used in agent logic for processing perception data.

### split_2d: 2D Random Key Generation

The `split_2d` function generates a 2D grid of random keys for parallel random number generation:

[self_organising_systems/biomakerca/utils.py:33-34]()

This function splits a JAX random key into a `w × h` grid of independent keys, ensuring that each cell in the simulation has access to its own random state without correlation artifacts.

### conditional_update: Masked Array Updates

The `conditional_update` function performs conditional array updates based on boolean conditions:

[self_organising_systems/biomakerca/utils.py:37-39]()

This utility updates `arr[idx]` to `val` only when `cond` is `True`, implemented using JAX's functional array update API. It is critical for material behavior implementations where updates depend on environmental conditions.

**Example usage in EARTH material logic:**

[self_organising_systems/biomakerca/cells_logic.py:127-128]()

The function enables conditional updates to the `t_upd_mask` array when `can_fall_to_side_i` is true, allowing EARTH cells to move sideways only when conditions permit.

### arrayContains: Batched Membership Testing

The `arrayContains` function checks if an array contains specific values, supporting batched queries:

[self_organising_systems/biomakerca/utils.py:41-49]()

This utility works with both NumPy and JAX arrays and handles batched values efficiently. It is used extensively in material logic to check if neighboring cells belong to specific material types (e.g., checking if a cell is in `intangible_mats`).

**Example usage in EARTH material logic:**

[self_organising_systems/biomakerca/cells_logic.py:107-108]()

Sources: [self_organising_systems/biomakerca/utils.py:30-49](), [self_organising_systems/biomakerca/cells_logic.py:80-147]()

## DNA Persistence System

The DNA persistence system provides standardized methods for saving and loading agent programs (DNA) with associated metadata. This system ensures reproducibility and enables DNA transfer across different environments and experiments.

```mermaid
graph LR
    subgraph "DNA Creation"
        program["Agent Program<br/>jp.array"]
        config["EnvConfig"]
        agent_logic["AgentLogic"]
        mutator["Mutator"]
        metadata["Metadata<br/>author, notes, env_h, env_w"]
    end
    
    subgraph "save_dna Function"
        save_dna["save_dna()<br/>utils.py:71-122"]
        timestamp["Generate timestamp<br/>time.time_ns()"]
        npy_file[".npy File<br/>Binary array data"]
        txt_file[".txt File<br/>Configuration metadata"]
    end
    
    subgraph "Storage"
        filesystem["File System<br/>or dnalib package"]
    end
    
    subgraph "DNA Loading"
        load_dna["load_dna()<br/>utils.py:125-144"]
        pkg_resources["pkg_resources<br/>Package resource loader"]
    end
    
    subgraph "Usage"
        experiments["Evolution Experiments<br/>interactive_evolution.ipynb<br/>run_configuration.ipynb"]
    end
    
    program --> save_dna
    config --> save_dna
    agent_logic --> save_dna
    mutator --> save_dna
    metadata --> save_dna
    
    save_dna --> timestamp
    save_dna --> npy_file
    save_dna --> txt_file
    
    npy_file --> filesystem
    txt_file --> filesystem
    
    filesystem --> load_dna
    pkg_resources --> load_dna
    load_dna --> experiments
```

**Diagram: DNA Persistence System Data Flow**

Sources: [self_organising_systems/biomakerca/utils.py:71-144]()

### save_dna: Saving Agent Programs

The `save_dna` function persists agent programs (DNA) along with their configuration metadata:

[self_organising_systems/biomakerca/utils.py:71-122]()

**Function signature:**
```python
save_dna(dna, configuration_name, config, agent_logic, mutator, 
         env_h=None, env_w=None, author="anonymous", notes="", out_dir="./")
```

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `dna` | `jp.array` | The agent program to save (neural network parameters) |
| `configuration_name` | `str` | Prefix for the output files (typically the environment configuration name) |
| `config` | `EnvConfig` | Environment configuration used with this DNA |
| `agent_logic` | `AgentLogic` | Agent logic implementation used with this DNA |
| `mutator` | `Mutator` | Mutator used for this DNA's evolution |
| `env_h`, `env_w` | `int` (optional) | Environment dimensions |
| `author` | `str` | Author metadata |
| `notes` | `str` | Additional notes about the DNA |
| `out_dir` | `str` | Output directory path |

**Output files:**

The function generates two files with a timestamp-based identifier:

1. **`.npy` file**: Binary NumPy array containing the DNA (program parameters)
2. **`.txt` file**: Human-readable metadata including:
   - Configuration name
   - `EnvConfig` string representation
   - `AgentLogic` string representation
   - `Mutator` string representation
   - Optional environment dimensions
   - Author and notes

**Example metadata format:**

[self_organising_systems/biomakerca/utils.py:110-120]()

The function returns the output file path (without extension), which can be used to reference both the `.npy` and `.txt` files.

Sources: [self_organising_systems/biomakerca/utils.py:71-122]()

### load_dna: Loading Agent Programs

The `load_dna` function loads DNA from `.npy` files, with support for loading from the package's built-in `dnalib` directory:

[self_organising_systems/biomakerca/utils.py:125-144]()

**Function signature:**
```python
load_dna(file, load_from_this_package=True)
```

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `file` | `str` | Path to the DNA file (with or without `.npy` extension) |
| `load_from_this_package` | `bool` | If `True`, loads from the package's `dnalib` directory; otherwise loads from file system path |

**Loading from package resources:**

When `load_from_this_package=True`, the function uses `pkg_resources` to extract DNA from the installed package:

[self_organising_systems/biomakerca/utils.py:137-142]()

This enables distribution of pre-evolved DNA files as part of the package installation.

**Security considerations:**

The function explicitly disables pickle to prevent security risks:

[self_organising_systems/biomakerca/utils.py:132-133](), [self_organising_systems/biomakerca/utils.py:142-144]()

Sources: [self_organising_systems/biomakerca/utils.py:125-144]()

## Visualization Utilities

The `display_utils.py` module provides utilities for image manipulation, zooming, text overlay, and visualization output used across the system.

```mermaid
graph TD
    subgraph "Core Image Operations"
        np2pil["np2pil<br/>NumPy to PIL conversion"]
        zoom_fn["zoom<br/>Pixel replication scaling"]
        tile2d["tile2d<br/>Grid layout of images"]
    end
    
    subgraph "Image I/O"
        imwrite["imwrite<br/>Write image to file"]
        imencode["imencode<br/>Encode to bytes"]
        imshow["imshow<br/>Display in notebook"]
    end
    
    subgraph "Annotation"
        add_text["add_text_to_img<br/>OpenCV text overlay"]
    end
    
    subgraph "Plotting Integration"
        grab_plot["grab_plot<br/>Capture matplotlib figure"]
    end
    
    subgraph "Usage in Experiments"
        evolution["Evolution Experiments<br/>e2e_evolution.ipynb<br/>interactive_evolution.ipynb"]
        eruption["Eruption Testing<br/>test_freq_lava<br/>test_wave_lava"]
        visualization["Video Generation<br/>mediapy.VideoWriter"]
    end
    
    zoom_fn --> eruption
    add_text --> eruption
    zoom_fn --> visualization
    imshow --> evolution
    np2pil --> imwrite
    imwrite --> imencode
    imencode --> imshow
```

**Diagram: Visualization Utilities and Usage Patterns**

Sources: [self_organising_systems/biomakerca/display_utils.py:1-105](), [self_organising_systems/biomakerca/extensions/eruption.py:29]()

### zoom: Image Scaling

The `zoom` function performs nearest-neighbor upscaling by pixel replication:

[self_organising_systems/biomakerca/display_utils.py:70-73]()

This simple but effective function repeats each pixel `scale` times in both dimensions, creating crisp pixelated visualization suitable for cellular automata. It is extensively used in video generation to make small simulation grids visible.

**Example usage in Eruption extension:**

[self_organising_systems/biomakerca/extensions/eruption.py:348]()

The function is often combined with `grab_image_from_env` to create frames for video output.

### add_text_to_img: Text Overlay

The `add_text_to_img` function uses OpenCV to overlay text on images:

[self_organising_systems/biomakerca/display_utils.py:88-104]()

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `img` | `np.array` | Input image |
| `text` | `str` | Text to overlay |
| `origin` | `tuple` | (x, y) coordinates for text position |
| `thickness` | `int` | Text line thickness (default: 2) |
| `color` | `str` | "white" or "black" |
| `fontScale` | `float` | Font size scaling factor |

**Example usage in Eruption testing:**

[self_organising_systems/biomakerca/extensions/eruption.py:405-409]()

This function displays lava frequency percentage on test videos, providing visual feedback during resilience testing.

### Image Conversion Utilities

The module provides a suite of image format conversion functions:

**np2pil: NumPy to PIL Image**

[self_organising_systems/biomakerca/display_utils.py:28-31]()

Converts NumPy arrays to PIL Images, handling float (0-1) and uint8 formats automatically.

**imwrite: Save Images to Files**

[self_organising_systems/biomakerca/display_utils.py:34-41]()

Saves images to files with automatic format detection from file extension, using high-quality JPEG encoding (quality=95).

**imencode: Encode to Bytes**

[self_organising_systems/biomakerca/display_utils.py:44-50]()

Encodes images to byte streams (JPEG or PNG), useful for embedding images in notebooks or web interfaces.

**imshow: Display in Jupyter**

[self_organising_systems/biomakerca/display_utils.py:53-54]()

Displays images in Jupyter notebooks using IPython's display system.

### tile2d: Grid Layout

The `tile2d` function arranges multiple images in a grid layout:

[self_organising_systems/biomakerca/display_utils.py:57-67]()

This utility automatically determines grid dimensions (width `w`) and pads the array to fill the grid completely. It is useful for visualizing multiple simulation states or comparing different agent programs side-by-side.

### grab_plot: Capture Matplotlib Figures

The `grab_plot` function captures the current Matplotlib figure as a NumPy array:

[self_organising_systems/biomakerca/display_utils.py:76-85]()

This utility enables integration of Matplotlib plots into video generation pipelines, allowing animated graphs to be embedded in simulation videos.

Sources: [self_organising_systems/biomakerca/display_utils.py:28-105]()

## Helper Functions

### dotdict: Dictionary with Attribute Access

The `dotdict` class provides dot-notation access to dictionary attributes:

[self_organising_systems/biomakerca/utils.py:23-27]()

This simple utility class enables cleaner syntax when accessing configuration dictionaries:

```python
# Instead of: config['etd']['types']['AIR']
# Can write:  config.etd.types.AIR
```

### stringify_class: Class Serialization

The `stringify_class` function creates string representations of class instances for logging:

[self_organising_systems/biomakerca/utils.py:51-69]()

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `instance` | `object` | Class instance to stringify |
| `exclude_list` | `list[str]` | Attribute names to exclude |
| `include_list` | `list[str]` or `None` | If set, only include these attributes |

**Output format:**

```
ClassName: {attr1: value1, attr2: value2, ...}
```

This function is used extensively in DNA persistence to create human-readable metadata files. The string representations of `EnvConfig`, `AgentLogic`, and `Mutator` are generated using this utility or similar `__str__` implementations.

Sources: [self_organising_systems/biomakerca/utils.py:51-69]()

## Dependencies and Installation

The utility infrastructure requires specific external dependencies defined in the package setup:

[setup.py:16-19]()

**Core dependencies:**

| Package | Purpose | Used By |
|---------|---------|---------|
| `evojax` | PGPE algorithm and evolution utilities | Meta-evolution experiments (e2e_evolution, petri_evolution) |
| `mediapy` | Video writing and reading | All video generation pipelines |
| JAX ecosystem | Array operations, JIT compilation | All Biomaker CA modules |
| OpenCV (`cv2`) | Image processing and text overlay | `display_utils.py`, Eruption extension |

**Import patterns:**

The utilities are designed for minimal dependencies and broad reusability:

```python
# Array utilities - pure JAX
from jax import vmap
import jax.numpy as jp
import jax.random as jr

# Visualization utilities - standard libraries
import cv2
import PIL
import numpy as np

# DNA persistence - standard + pkg_resources
import time
import pkg_resources
```

Sources: [setup.py:16-19](), [self_organising_systems/biomakerca/utils.py:16-21](), [self_organising_systems/biomakerca/display_utils.py:16-22]()

## Usage Patterns Across the System

The utility functions are used pervasively throughout the Biomaker CA system:

```mermaid
graph TB
    subgraph "Material Logic Layer"
        air["AIR Material<br/>air_cell_op"]
        earth["EARTH Material<br/>earth_cell_op"]
        lava["LAVA Material<br/>lava_cell_op"]
        fire["FIRE Material<br/>fire_cell_op"]
    end
    
    subgraph "Utility Functions"
        cond_upd["conditional_update"]
        arr_contains["arrayContains"]
        save_load["save_dna / load_dna"]
        zoom_text["zoom / add_text_to_img"]
    end
    
    subgraph "Experiment Layer"
        interactive["interactive_evolution.ipynb"]
        run_config["run_configuration.ipynb"]
        eruption_tests["test_freq_lava / test_wave_lava"]
    end
    
    air --> arr_contains
    earth --> cond_upd
    earth --> arr_contains
    lava --> cond_upd
    lava --> arr_contains
    fire --> arr_contains
    
    interactive --> save_load
    run_config --> save_load
    
    eruption_tests --> zoom_text
```

**Diagram: Utility Function Call Hierarchy**

**Common patterns:**

1. **Material behavior implementation**: Uses `conditional_update` and `arrayContains` extensively to implement state transitions based on neighborhood conditions

2. **Evolution experiment workflows**: Use `save_dna` and `load_dna` to persist evolved programs between sessions and experiments

3. **Video generation pipelines**: Combine `zoom` and `add_text_to_img` to create annotated visualization frames

4. **Cross-environment DNA transfer**: Use `load_dna` to load pre-evolved programs and `adapt_dna_to_different_basic_logic` (documented in [DNA Persistence and Transfer](#2.5)) to adapt them to new environments

Sources: [self_organising_systems/biomakerca/cells_logic.py:38-147](), [self_organising_systems/biomakerca/extensions/eruption.py:31-32](), [self_organising_systems/biomakerca/extensions/eruption.py:348](), [self_organising_systems/biomakerca/extensions/eruption.py:405-409]()

---

# Page: Neural Cellular Automata Systems

# Neural Cellular Automata Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/growing_ca/planaria2_48.png](assets/growing_ca/planaria2_48.png)
- [assets/mnist_ca/models.zip](assets/mnist_ca/models.zip)
- [notebooks/growing_ca.ipynb](notebooks/growing_ca.ipynb)
- [notebooks/mnist_ca.ipynb](notebooks/mnist_ca.ipynb)
- [notebooks/texture_nca_pytorch.ipynb](notebooks/texture_nca_pytorch.ipynb)
- [notebooks/texture_nca_tf2.ipynb](notebooks/texture_nca_tf2.ipynb)
- [opensource/CONTRIBUTING.md](opensource/CONTRIBUTING.md)

</details>



## Purpose and Scope

This document covers the three Neural Cellular Automata (NCA) research systems in the repository: **Growing CA** (pattern self-assembly), **Texture Generation CA** (style transfer), and **MNIST Classification CA** (self-classifying patterns). These systems explore how neural networks can guide cellular automata to produce complex emergent behaviors. Each system uses gradient-based training to learn local update rules that produce global patterns.

For the minimal reference implementations, see [μNCA (Minimal NCA)](#6.4). For biological evolution-based cellular automata, see [Biomaker CA System](#2).

---

## System Overview

```mermaid
graph TB
    subgraph GrowingCA["Growing CA System"]
        GCA_Model["CAModel<br/>16 channels<br/>TensorFlow"]
        GCA_Train["L2 Loss<br/>Target: RGBA emoji"]
        GCA_Pool["SamplePool<br/>1024 patterns"]
        GCA_Export["TensorFlow.js<br/>Interactive Demo"]
    end
    
    subgraph TextureCA["Texture CA System"]
        TCA_Model["CA<br/>12 channels<br/>PyTorch"]
        TCA_Train["VGG16 Style Loss<br/>Sliced OT"]
        TCA_Pool["Pool-based<br/>256 patterns"]
        TCA_Export["WebGL Demo"]
    end
    
    subgraph MNISTCA["MNIST CA System"]
        MCA_Model["CAModel<br/>19 channels<br/>10 class outputs"]
        MCA_Train["CE or L2 Loss<br/>Classification"]
        MCA_Pool["Mutating Pool<br/>160 patterns"]
        MCA_Export["TensorFlow.js<br/>Demo"]
    end
    
    GCA_Model --> GCA_Train
    GCA_Train --> GCA_Pool
    GCA_Pool --> GCA_Export
    
    TCA_Model --> TCA_Train
    TCA_Train --> TCA_Pool
    TCA_Pool --> TCA_Export
    
    MCA_Model --> MCA_Train
    MCA_Train --> MCA_Pool
    MCA_Pool --> MCA_Export
```

**Sources:** [notebooks/growing_ca.ipynb:1-1213](), [notebooks/texture_nca_pytorch.ipynb:1-436](), [notebooks/mnist_ca.ipynb:1-857]()

---

## Common Architecture Patterns

All three NCA systems share fundamental design patterns despite using different frameworks and solving different tasks.

### Perception Mechanism

Each CA implements local perception using convolution filters to detect spatial features in neighboring cells:

```mermaid
graph LR
    State["Cell State<br/>(n channels)"]
    Sobel["Sobel Filters<br/>dx, dy"]
    Identity["Identity Filter"]
    Laplacian["Laplacian<br/>(optional)"]
    Perception["Concatenated<br/>Perception Vector"]
    
    State --> Sobel
    State --> Identity
    State --> Laplacian
    Sobel --> Perception
    Identity --> Perception
    Laplacian --> Perception
```

**Growing CA** uses 3 perception filters:
- Identity kernel: `[[0,1,0],[0,1,0],[0,0,0]]`
- Sobel X and Y for gradient detection

[notebooks/growing_ca.ipynb:241-250]()

**Texture CA** uses 4 perception filters:
- Identity (`ident`)
- Sobel X (`sobel_x`)
- Sobel Y (`sobel_x.T`)
- Laplacian (`lap`)

[notebooks/texture_nca_pytorch.ipynb:296-310]()

**MNIST CA** uses a 3×3 convolutional layer with 80 output channels for perception.

[notebooks/mnist_ca.ipynb:333-336]()

**Sources:** [notebooks/growing_ca.ipynb:241-250](), [notebooks/texture_nca_pytorch.ipynb:296-310](), [notebooks/mnist_ca.ipynb:333-336]()

### Stochastic Cell Updates

All systems use stochastic updates controlled by a `fire_rate` parameter to prevent synchronization and enable robust, asynchronous behavior:

| System | Fire Rate | Implementation |
|--------|-----------|----------------|
| Growing CA | 0.5 | `update_mask = tf.random.uniform(...) <= fire_rate` |
| Texture CA | 0.5 | `udpate_mask = (torch.rand(...)+update_rate).floor()` |
| MNIST CA | 0.5 | `update_mask = tf.random.uniform(...) <= fire_rate` |

[notebooks/growing_ca.ipynb:260](), [notebooks/texture_nca_pytorch.ipynb:324](), [notebooks/mnist_ca.ipynb:358]()

### Living Mask Computation

Growing CA and MNIST CA apply updates only to "living" cells (cells where the alpha/grayscale channel exceeds a threshold):

```mermaid
graph TD
    AlphaChannel["Alpha/Gray Channel"]
    Threshold["Threshold > 0.1"]
    MaxPool["Max Pool 3×3<br/>(Growing CA only)"]
    LivingMask["Living Mask"]
    Updates["Apply Updates<br/>Only to Living Cells"]
    
    AlphaChannel --> Threshold
    Threshold --> MaxPool
    MaxPool --> LivingMask
    Threshold --> LivingMask
    LivingMask --> Updates
```

[notebooks/growing_ca.ipynb:215-217](), [notebooks/mnist_ca.ipynb:359]()

**Sources:** [notebooks/growing_ca.ipynb:215-217](), [notebooks/mnist_ca.ipynb:359]()

---

## Growing CA

Growing CA trains neural cellular automata to grow target patterns (emoji) from a single seed cell, with optional damage recovery capabilities.

### Model Architecture

```mermaid
graph TB
    Input["State<br/>[batch, h, w, 16]"]
    Perceive["perceive()<br/>Sobel + Identity<br/>[batch, h, w, 48]"]
    Conv1["Conv2D(128, 1)<br/>ReLU activation"]
    Conv2["Conv2D(16, 1)<br/>Zero-initialized"]
    FireMask["Fire Rate Mask<br/>Stochastic updates"]
    LifeMask["Living Mask<br/>Alpha > 0.1"]
    Output["Updated State<br/>[batch, h, w, 16]"]
    
    Input --> Perceive
    Perceive --> Conv1
    Conv1 --> Conv2
    Conv2 --> FireMask
    FireMask --> LifeMask
    LifeMask --> Output
    Output -.->|"Recurrent"| Input
```

The `CAModel` class defines the model structure:
- **Channels:** 16 (4 RGBA visible + 12 hidden state)
- **Perception:** 3 filters per channel = 48 total features
- **Network:** Two 1×1 convolutions (128 hidden units)
- **Output:** Zero-initialized to ensure stable initial training

[notebooks/growing_ca.ipynb:225-269]()

Key methods:
- `perceive(x, angle=0.0)`: Applies rotatable Sobel filters
- `call(x, fire_rate, angle, step_size)`: Performs one CA step
- `get_living_mask(x)`: Computes which cells are alive

**Sources:** [notebooks/growing_ca.ipynb:225-269]()

### Training Strategies

Growing CA supports three experiment types with different training regimes:

| Experiment Type | Pool Usage | Damage Application | Use Case |
|----------------|------------|-------------------|----------|
| Growing | No pool | None | Basic pattern growth |
| Persistent | Pool (1024) | None | Stable long-term patterns |
| Regenerating | Pool (1024) | 3 patterns/batch | Damage recovery |

[notebooks/growing_ca.ipynb:168-173]()

**Loss function:** L2 distance between predicted RGBA and target (padded emoji):
```python
def loss_f(x):
  return tf.reduce_mean(tf.square(to_rgba(x)-pad_target), [-2, -3, -1])
```

[notebooks/growing_ca.ipynb:404-405]()

**Damage mechanism:** Creates circular masks to zero out portions of patterns during training:
```python
make_circle_masks(n, h, w)  # Random circles with radius 0.1-0.4
```

[notebooks/growing_ca.ipynb:316-323]()

**Training loop structure:**
1. Sample batch from pool (or use fresh seeds)
2. Rank by loss, replace worst with seed
3. Apply circular damage to worst N patterns (if regenerating)
4. Run 64-96 CA steps
5. Compute loss and update weights
6. Commit updated patterns back to pool

[notebooks/growing_ca.ipynb:445-475]()

**Sources:** [notebooks/growing_ca.ipynb:168-173](), [notebooks/growing_ca.ipynb:404-405](), [notebooks/growing_ca.ipynb:316-323](), [notebooks/growing_ca.ipynb:445-475]()

### Export and Deployment

Models export to TensorFlow.js for browser-based interactive demos:

```python
def export_model(ca, base_fn):
  ca.save_weights(base_fn)
  cf = ca.call.get_concrete_function(...)
  cf = convert_to_constants.convert_variables_to_constants_v2(cf)
  # Convert to graph-model JSON format
```

[notebooks/growing_ca.ipynb:325-343]()

The exported model supports:
- Interactive seeding (shift-click)
- Damage application (click and drag)
- Rotation via `angle` parameter

[notebooks/growing_ca.ipynb:847-1050]()

**Sources:** [notebooks/growing_ca.ipynb:325-343](), [notebooks/growing_ca.ipynb:847-1050]()

---

## Texture Generation CA

Texture CA learns to generate stable texture patterns using VGG16-based perceptual style loss and Sliced Optimal Transport.

### Model Architecture

```mermaid
graph TB
    Input["State<br/>[batch, 12, h, w]"]
    Perception["perception()<br/>4 filters per channel<br/>[batch, 48, h, w]"]
    Conv1["Conv2D(96, 1)<br/>ReLU"]
    Conv2["Conv2D(12, 1)<br/>Zero-initialized"]
    UpdateMask["Update Mask<br/>fire_rate=0.5"]
    Output["Updated State"]
    
    Input --> Perception
    Perception --> Conv1
    Conv1 --> Conv2
    Conv2 --> UpdateMask
    UpdateMask --> Output
    Output -.->|"Recurrent"| Input
```

The PyTorch `CA` class:
- **Channels:** 12 (3 RGB visible + 9 hidden)
- **Perception:** 4 filters (identity, sobel_x, sobel_y, laplacian)
- **Hidden units:** 96
- **Parameters:** ~5,856 total

[notebooks/texture_nca_pytorch.ipynb:312-335]()

Key functions:
- `perchannel_conv(x, filters)`: Applies filters to each channel independently
- `perception(x)`: Stacks 4 filter responses per channel
- `CA.forward(x, update_rate)`: Single CA step with stochastic updates
- `to_rgb(x)`: Extracts visible RGB channels (adds 0.5 offset)

**Sources:** [notebooks/texture_nca_pytorch.ipynb:312-335]()

### Style Loss Functions

Texture CA uses VGG16 feature statistics for style matching:

```mermaid
graph TD
    Input["CA Output RGB<br/>[batch, 3, h, w]"]
    Normalize["Normalize<br/>ImageNet mean/std"]
    VGG["VGG16 Layers<br/>Extract features at<br/>layers 1,6,11,18,25"]
    Features["Feature Maps<br/>[batch, channels, pixels]"]
    Project["Random Projections<br/>32 directions"]
    Sort["Sort Projected Features"]
    Compare["Compare to<br/>Target Sorted Features"]
    Loss["Sliced OT Loss"]
    
    Input --> Normalize
    Normalize --> VGG
    VGG --> Features
    Features --> Project
    Project --> Sort
    Sort --> Compare
    Compare --> Loss
```

**VGG16 feature extraction:**
```python
def calc_styles_vgg(imgs):
  style_layers = [1, 6, 11, 18, 25]
  # Normalize with ImageNet statistics
  # Extract features at specified layers
  # Reshape to [batch, channels, height*width]
```

[notebooks/texture_nca_pytorch.ipynb:236-248]()

**Sliced Optimal Transport loss:**
```python
def ot_loss(source, target, proj_n=32):
  # Project features onto 32 random directions
  # Sort projected features
  # Compute L2 distance between sorted projections
  # Interpolate target to match source resolution
```

[notebooks/texture_nca_pytorch.ipynb:253-259]()

This loss compares texture statistics without requiring pixel-level correspondence, allowing the CA to generate textures of any size.

**Sources:** [notebooks/texture_nca_pytorch.ipynb:236-259]()

### Training Configuration

**Optimizer:** Adam with learning rate schedule:
- Initial: 1e-3
- Decay at steps [1000, 2000] by factor 0.3

[notebooks/texture_nca_pytorch.ipynb:379-380]()

**Pool:** 256 seed patterns, trains on batches from pool

[notebooks/texture_nca_pytorch.ipynb:382-383]()

**Training iterations:** Typically 5000 steps with periodic visualization

**Sources:** [notebooks/texture_nca_pytorch.ipynb:379-383]()

---

## MNIST Classification CA

MNIST CA learns to classify digit images through local cellular automata rules, with the classification emerging from collective cell behavior.

### Model Architecture

```mermaid
graph TB
    Input["Input State<br/>[batch, 28, 28, 20]<br/>1 gray + 19 state"]
    Split["Split Channels<br/>gray, state"]
    Perceive["perceive()<br/>Conv2D(80, 3)<br/>ReLU"]
    DModel["dmodel<br/>Conv2D(80, 1) ReLU<br/>Conv2D(19, 1) zeros"]
    Noise["Add Noise<br/>N(0, 0.02)"]
    FireMask["Fire Rate & Living Mask"]
    Residual["Add Residual<br/>to State"]
    Concat["Concatenate<br/>gray, state"]
    Output["Output State<br/>[batch, 28, 28, 20]"]
    Classify["classify()<br/>Extract last 10 channels"]
    
    Input --> Split
    Split --> Perceive
    Perceive --> DModel
    DModel --> Noise
    Noise --> FireMask
    FireMask --> Residual
    Residual --> Concat
    Concat --> Output
    Output --> Classify
```

The `CAModel` class for MNIST:
- **Channels:** 20 total (1 grayscale input + 19 state channels)
- **Classification channels:** Last 10 channels represent class logits (one per digit)
- **Perception network:** Conv2D(80, 3) with SAME padding
- **Update network:** Two 1×1 convolutions (80 hidden, 19 output)
- **Noise:** Optional Gaussian noise (σ=0.02) for robustness

[notebooks/mnist_ca.ipynb:322-380]()

Key methods:
- `initialize(images)`: Creates initial state from grayscale images
- `call(x, fire_rate, manual_noise)`: Performs one CA step
- `classify(x)`: Extracts classification logits from last 10 channels

**Sources:** [notebooks/mnist_ca.ipynb:322-380]()

### Classification Mechanism

Classification occurs through emergent consensus among living cells:

```mermaid
graph LR
    Input["MNIST Image<br/>28×28 grayscale"]
    Initialize["initialize()<br/>Zero state channels"]
    Steps["N CA Steps<br/>(64-96)"]
    Extract["classify()<br/>Last 10 channels"]
    Aggregate["Mean over<br/>living cells"]
    Prediction["Class Prediction"]
    
    Input --> Initialize
    Initialize --> Steps
    Steps --> Extract
    Extract --> Aggregate
    Aggregate --> Prediction
```

Only pixels within the digit (grayscale > 0.1) participate in classification. The loss is applied only to living cells:

```python
live_mask = x[..., 0] > 0.1
# Classification from last 10 channels
predictions = x[:,:,:,-10:]
# Loss only on living cells
loss = compute_loss(predictions[live_mask], labels[live_mask])
```

[notebooks/mnist_ca.ipynb:506-525]()

**Color-coded visualization:** Each of the 10 classes is assigned a distinct color for visualization using a lookup table.

[notebooks/mnist_ca.ipynb:182-221]()

**Sources:** [notebooks/mnist_ca.ipynb:182-221](), [notebooks/mnist_ca.ipynb:506-525]()

### Training Configurations

MNIST CA supports three model types with different training strategies:

| Model Type | Use Pool | Mutate Pool | Description |
|------------|----------|-------------|-------------|
| 1 Naive | No | No | Fresh seed each batch |
| 2 Persistent | Yes (160) | No | Fixed pool patterns |
| 3 Mutating | Yes (160) | Yes | Pool with random mutations |

[notebooks/mnist_ca.ipynb:299-303]()

**Loss types:**
- **L2:** Mean squared error between predictions and one-hot labels
- **CE:** Cross-entropy loss for classification

[notebooks/mnist_ca.ipynb:296]()

**Pool mutation mechanism:** Applies random noise to pool patterns to maintain diversity:
```python
if MUTATE_POOL:
  noise = np.random.normal(0., 0.02, pool.x.shape)
  pool.x += noise
```

This prevents overfitting to specific initialization patterns.

**Training hyperparameters:**
- **Batch size:** 16
- **Pool size:** 160 (10 × batch_size)
- **CA steps per training:** 64-96 (random)
- **Optional noise:** σ=0.02 added during forward pass

[notebooks/mnist_ca.ipynb:290-304]()

**Sources:** [notebooks/mnist_ca.ipynb:290-304]()

---

## Training Infrastructure

All three systems share common training patterns and utilities.

### SamplePool Pattern

The `SamplePool` class manages a diverse collection of CA states for curriculum learning:

```mermaid
graph TD
    Pool["SamplePool<br/>Store N patterns"]
    Sample["sample(n)<br/>Random selection"]
    Batch["Training Batch<br/>Child pool"]
    Train["Run CA + Training"]
    Commit["commit()<br/>Write back to parent"]
    
    Pool --> Sample
    Sample --> Batch
    Batch --> Train
    Train --> Commit
    Commit --> Pool
```

**Implementation:**
```python
class SamplePool:
  def __init__(self, **slots):
    # Store multiple arrays (e.g., x, y, loss)
    self._slot_names = slots.keys()
    for k, v in slots.items():
      setattr(self, k, np.asarray(v))
  
  def sample(self, n):
    idx = np.random.choice(self._size, n, False)
    batch = {k: getattr(self, k)[idx] for k in self._slot_names}
    return SamplePool(**batch, _parent=self, _parent_idx=idx)
  
  def commit(self):
    # Write child arrays back to parent at sampled indices
```

[notebooks/growing_ca.ipynb:293-313](), [notebooks/mnist_ca.ipynb:408-428]()

**Usage pattern:**
1. Initialize pool with seed patterns
2. Sample batch (maintains parent reference)
3. Train on batch patterns
4. Commit modified patterns back to pool

This enables:
- **Curriculum learning:** Patterns evolve during training
- **Diversity:** Large pool prevents overfitting
- **Persistence:** Same patterns improve incrementally

**Sources:** [notebooks/growing_ca.ipynb:293-313](), [notebooks/mnist_ca.ipynb:408-428]()

### Loss Functions

Each system uses task-specific loss functions:

| System | Loss Type | Formula | Purpose |
|--------|-----------|---------|---------|
| Growing CA | L2 RGBA | `mean((pred_rgba - target_rgba)²)` | Pixel-perfect pattern matching |
| Texture CA | Sliced OT + VGG | `sum(OT(VGG_features(pred), VGG_features(target)))` | Texture statistics matching |
| MNIST CA | CE or L2 | `cross_entropy(logits, labels)` or L2 | Classification accuracy |

**Growing CA:** Computes L2 loss over all pixels and channels simultaneously.

[notebooks/growing_ca.ipynb:404-405]()

**Texture CA:** Aggregates OT losses from 6 VGG layers (input + 5 style layers).

[notebooks/texture_nca_pytorch.ipynb:261-266]()

**MNIST CA:** Can use either cross-entropy (for classification) or L2 (matching one-hot labels).

[notebooks/mnist_ca.ipynb:296]()

**Sources:** [notebooks/growing_ca.ipynb:404-405](), [notebooks/texture_nca_pytorch.ipynb:261-266](), [notebooks/mnist_ca.ipynb:296]()

### Export and Deployment

All systems export trained models for interactive browser-based demos:

```mermaid
graph LR
    Weights["Model Weights"]
    Concrete["TensorFlow:<br/>Concrete Function<br/>---<br/>PyTorch:<br/>ONNX/Custom"]
    JSON["Model JSON<br/>graph-model format"]
    TFJS["TensorFlow.js<br/>Browser Runtime"]
    WebGL["WebGL<br/>Custom Renderer"]
    
    Weights --> Concrete
    Concrete --> JSON
    JSON --> TFJS
    JSON --> WebGL
```

**Growing CA and MNIST CA (TensorFlow.js):**
```python
def export_model(ca, base_fn):
  ca.save_weights(base_fn)
  cf = ca.call.get_concrete_function(...)
  cf = convert_to_constants.convert_variables_to_constants_v2(cf)
  graph_def = cf.graph.as_graph_def()
  graph_json = MessageToDict(graph_def)
  model_json = {
    'format': 'graph-model',
    'modelTopology': graph_json,
    'weightsManifest': []
  }
```

[notebooks/growing_ca.ipynb:325-343](), [notebooks/mnist_ca.ipynb:430-447]()

**Texture CA (WebGL):** Uses custom WebGL shaders for efficient rendering.

Interactive features:
- **Growing CA:** Seed placement, damage application, rotation control
- **Texture CA:** Real-time pattern generation at arbitrary resolutions
- **MNIST CA:** Draw digits, observe classification emergence

**Sources:** [notebooks/growing_ca.ipynb:325-343](), [notebooks/mnist_ca.ipynb:430-447]()

---

## Key Differences Summary

| Aspect | Growing CA | Texture CA | MNIST CA |
|--------|-----------|------------|----------|
| **Framework** | TensorFlow 2.x | PyTorch | TensorFlow 2.x |
| **Channels** | 16 (4 visible + 12 hidden) | 12 (3 visible + 9 hidden) | 20 (1 visible + 19 hidden, last 10 = classes) |
| **Task** | Pattern growth/regeneration | Texture synthesis | Digit classification |
| **Loss** | L2 pixel-wise | VGG + Sliced OT | Cross-entropy or L2 |
| **Perception** | 3 filters (Sobel + identity) | 4 filters (Sobel + Laplacian) | Conv2D(80, 3) |
| **Hidden Units** | 128 | 96 | 80 |
| **Pool Size** | 1024 | 256 | 160 |
| **Training Steps** | 8000 | 5000 | Variable |
| **Export** | TensorFlow.js | WebGL | TensorFlow.js |
| **Key Feature** | Damage recovery | Style matching without input | Emergent classification |

**Sources:** [notebooks/growing_ca.ipynb:159-173](), [notebooks/texture_nca_pytorch.ipynb:312-335](), [notebooks/mnist_ca.ipynb:290-304]()

---

# Page: Growing CA

# Growing CA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/growing_ca/planaria2_48.png](assets/growing_ca/planaria2_48.png)
- [notebooks/growing_ca.ipynb](notebooks/growing_ca.ipynb)
- [opensource/CONTRIBUTING.md](opensource/CONTRIBUTING.md)

</details>



This document describes the Growing Neural Cellular Automata system, which trains neural networks to grow target patterns (typically emoji images) from single-cell seeds through local update rules. The system implements three experimental paradigms: basic Growing, Persistent (with pattern pools), and Regenerating (with damage resistance).

For texture generation using CA, see [Texture Generation CA](#6.2). For classification tasks with CA, see [MNIST Classification CA](#6.3). For the minimal implementation reference, see [μNCA](#6.4).

---

## System Overview

The Growing CA system uses TensorFlow 2.x to train cellular automata that self-organize into target patterns. Each cell maintains 16 channels of state (4 RGBA + 12 hidden), and updates are computed by a small convolutional neural network that processes local perceptual information. The system supports three training modes with increasing complexity: naive growing from seed, persistent pool-based training, and regenerative training with damage recovery.

**Sources:** [notebooks/growing_ca.ipynb:24-40](), [notebooks/growing_ca.ipynb:158-174]()

---

## Architecture Components

```mermaid
graph TB
    subgraph "CAModel Architecture"
        STATE["State Grid<br/>[batch, h, w, 16 channels]<br/>RGBA + 12 hidden"]
        PERCEIVE["perceive()<br/>Sobel filter convolution<br/>Returns [batch, h, w, 48]"]
        DMODEL["dmodel Sequential<br/>Conv2D(128, 1, relu)<br/>Conv2D(16, 1, zeros_init)"]
        UPDATE["call()<br/>Stochastic update with fire_rate"]
        LIVING["get_living_mask()<br/>Max pool alpha > 0.1"]
        
        STATE --> PERCEIVE
        PERCEIVE --> DMODEL
        DMODEL --> UPDATE
        UPDATE --> STATE
        LIVING --> UPDATE
    end
    
    subgraph "State Channels"
        CH0["Channel 0-3: RGBA<br/>premultiplied"]
        CH4["Channel 4-15: Hidden<br/>learned features"]
    end
    
    subgraph "Perception Filters"
        IDENTITY["Identity: cell value"]
        DX["dx: Sobel horizontal<br/>rotated by angle"]
        DY["dy: Sobel vertical<br/>rotated by angle"]
    end
    
    STATE -.-> CH0
    STATE -.-> CH4
    PERCEIVE -.-> IDENTITY
    PERCEIVE -.-> DX
    PERCEIVE -.-> DY
```

**Sources:** [notebooks/growing_ca.ipynb:225-268](), [notebooks/growing_ca.ipynb:215-217]()

---

## CAModel Implementation

The `CAModel` class implements the core cellular automaton with learnable parameters.

### State Representation

- **Total channels**: 16 per cell ([notebooks/growing_ca.ipynb:159]())
- **Channels 0-3**: RGBA values (premultiplied by alpha)
- **Channels 4-15**: Hidden state for learned features
- **Grid dimensions**: Variable, typically 64x64 to 96x96 with padding

### Perception Function

The `perceive()` method computes local gradients using Sobel filters:

```mermaid
graph LR
    INPUT["Input State<br/>[batch, h, w, 16]"]
    IDENTITY["Identity Filter<br/>[0,1,0; 1,2,1; 0,1,0]/8"]
    SOBEL_X["Sobel X<br/>[1,2,1; 0,0,0; -1,-2,-1]/8"]
    SOBEL_Y["Sobel Y (transposed)"]
    ROTATE["Optional Rotation<br/>by angle parameter"]
    DEPTHWISE["tf.nn.depthwise_conv2d<br/>Applied per channel"]
    OUTPUT["Perception<br/>[batch, h, w, 48]<br/>16 channels × 3 filters"]
    
    INPUT --> DEPTHWISE
    IDENTITY --> ROTATE
    SOBEL_X --> ROTATE
    SOBEL_Y --> ROTATE
    ROTATE --> DEPTHWISE
    DEPTHWISE --> OUTPUT
```

The perception operation applies three 3x3 filters to each of the 16 channels, producing 48 output channels total ([notebooks/growing_ca.ipynb:240-250]()).

**Sources:** [notebooks/growing_ca.ipynb:240-250]()

### Update Rule Network

The `dmodel` is a small feedforward network:

| Layer | Type | Filters | Activation | Initialization |
|-------|------|---------|------------|----------------|
| 1 | Conv2D | 128 | ReLU | default |
| 2 | Conv2D | 16 | None | zeros |

This network maps from 48 perception channels to 16 state update channels ([notebooks/growing_ca.ipynb:232-236]()).

### Living Mask and Fire Rate

The `call()` method implements stochastic updates:

1. **Pre-update living mask**: `get_living_mask()` uses max pooling on alpha channel (threshold 0.1) ([notebooks/growing_ca.ipynb:215-217]())
2. **Compute update**: `dx = dmodel(perceive(x))` ([notebooks/growing_ca.ipynb:256-257]())
3. **Stochastic firing**: Each cell updates with probability `fire_rate` (default 0.5) ([notebooks/growing_ca.ipynb:260-261]())
4. **Apply update**: `x += dx * update_mask` ([notebooks/growing_ca.ipynb:261]())
5. **Post-update living mask**: Only cells living before and after persist ([notebooks/growing_ca.ipynb:263-265]())

**Sources:** [notebooks/growing_ca.ipynb:252-265](), [notebooks/growing_ca.ipynb:164]()

---

## Training Strategies

The system implements three experimental paradigms, controlled by `EXPERIMENT_TYPE`:

```mermaid
graph TD
    subgraph "Experiment Type Selection"
        TYPE["EXPERIMENT_TYPE parameter<br/>Growing / Persistent / Regenerating"]
        USE_POOL["USE_PATTERN_POOL<br/>[0, 1, 1]"]
        DAMAGE_N["DAMAGE_N<br/>[0, 0, 3]"]
        
        TYPE --> USE_POOL
        TYPE --> DAMAGE_N
    end
    
    subgraph "Growing (Type 0)"
        G_INIT["Always start from seed"]
        G_TRAIN["Train for 64-96 steps"]
        G_LOSS["L2 loss to target"]
    end
    
    subgraph "Persistent (Type 1)"
        P_POOL["SamplePool of 1024 states"]
        P_SELECT["Sample batch by loss rank"]
        P_TRAIN["Train for 64-96 steps"]
        P_COMMIT["Commit updated states to pool"]
    end
    
    subgraph "Regenerating (Type 2)"
        R_POOL["SamplePool of 1024 states"]
        R_SELECT["Sample batch by loss rank"]
        R_DAMAGE["Apply circle damage to 3 samples"]
        R_TRAIN["Train for 64-96 steps"]
        R_COMMIT["Commit to pool"]
    end
    
    TYPE -.-> G_INIT
    TYPE -.-> P_POOL
    TYPE -.-> R_POOL
```

### Growing Mode (Experiment 0)

- **USE_PATTERN_POOL**: False
- **DAMAGE_N**: 0
- Each training batch starts from the seed state ([notebooks/growing_ca.ipynb:456]())
- Trains the CA to grow the target pattern from scratch
- Fastest to train but patterns may become unstable

### Persistent Mode (Experiment 1)

- **USE_PATTERN_POOL**: True
- **DAMAGE_N**: 0
- Maintains a `SamplePool` of 1024 pattern states ([notebooks/growing_ca.ipynb:163]())
- Samples batch by loss ranking, worst patterns first ([notebooks/growing_ca.ipynb:447-450]())
- Resets one sample to seed each batch ([notebooks/growing_ca.ipynb:451]())
- Commits trained states back to pool ([notebooks/growing_ca.ipynb:460-462]())
- Enables curriculum learning and stable long-term patterns

### Regenerating Mode (Experiment 2)

- **USE_PATTERN_POOL**: True
- **DAMAGE_N**: 3
- Same as Persistent mode, plus circular damage applied to 3 samples ([notebooks/growing_ca.ipynb:173](), [notebooks/growing_ca.ipynb:452-454]())
- Trains patterns to recover from damage
- Most robust but slowest to train

**Sources:** [notebooks/growing_ca.ipynb:168-174](), [notebooks/growing_ca.ipynb:446-462]()

---

## SamplePool System

The `SamplePool` class implements curriculum learning by maintaining a population of training samples at different developmental stages.

```mermaid
graph TB
    subgraph "SamplePool Structure"
        POOL["SamplePool<br/>Size: 1024<br/>Slot: x [1024, h, w, 16]"]
        PARENT["_parent reference"]
        IDX["_parent_idx indices"]
        
        POOL --> PARENT
        POOL --> IDX
    end
    
    subgraph "Pool Operations"
        SAMPLE["sample(n)<br/>Random selection"]
        COMMIT["commit()<br/>Write back to parent"]
        RANK["Loss-based ranking<br/>Worst samples first"]
        RESET["Reset worst to seed"]
        
        POOL --> SAMPLE
        SAMPLE --> RANK
        RANK --> RESET
        SAMPLE --> COMMIT
    end
    
    subgraph "Training Loop Integration"
        BATCH["Batch Selection<br/>BATCH_SIZE=8"]
        TRAIN["train_step()<br/>64-96 iterations"]
        UPDATE["Update pool samples"]
        
        SAMPLE --> BATCH
        BATCH --> TRAIN
        TRAIN --> UPDATE
        UPDATE --> COMMIT
    end
```

### Pool Initialization

Created with repeated seed state: `pool = SamplePool(x=np.repeat(seed[None, ...], POOL_SIZE, 0))` ([notebooks/growing_ca.ipynb:417]())

### Sampling Strategy

1. Sample batch of size 8 from pool ([notebooks/growing_ca.ipynb:447]())
2. Compute loss for each sample ([notebooks/growing_ca.ipynb:449]())
3. Sort by loss descending (worst first) ([notebooks/growing_ca.ipynb:449]())
4. Replace worst sample with seed ([notebooks/growing_ca.ipynb:451]())
5. In Regenerating mode, damage 3 samples ([notebooks/growing_ca.ipynb:452-454]())

### Commit Mechanism

After training, batch samples are written back to the pool at their original indices ([notebooks/growing_ca.ipynb:460-462]()), maintaining the population's diversity.

**Sources:** [notebooks/growing_ca.ipynb:293-313](), [notebooks/growing_ca.ipynb:446-462]()

---

## Loss Function and Training Loop

### Loss Function

Mean squared error between predicted and target RGBA: `loss_f(x) = tf.reduce_mean(tf.square(to_rgba(x) - pad_target), [-2, -3, -1])` ([notebooks/growing_ca.ipynb:404-405]())

The target image is padded with `TARGET_PADDING=16` pixels ([notebooks/growing_ca.ipynb:160](), [notebooks/growing_ca.ipynb:398-399]()).

### Training Step

```mermaid
graph LR
    BATCH["Batch States<br/>x0 [8, h, w, 16]"]
    ITER["Random iterations<br/>64-96 steps"]
    FORWARD["CA forward passes<br/>x = ca(x)"]
    LOSS["Mean L2 loss<br/>vs pad_target"]
    GRAD["Compute gradients<br/>tf.GradientTape"]
    NORM["Normalize gradients<br/>g/(norm(g)+1e-8)"]
    APPLY["Apply to ca.weights<br/>Adam optimizer"]
    
    BATCH --> ITER
    ITER --> FORWARD
    FORWARD --> LOSS
    LOSS --> GRAD
    GRAD --> NORM
    NORM --> APPLY
```

The `train_step()` function performs:
1. Random number of CA iterations (64-96) ([notebooks/growing_ca.ipynb:435]())
2. Compute mean loss ([notebooks/growing_ca.ipynb:439]())
3. Normalize gradients to unit norm ([notebooks/growing_ca.ipynb:441]())
4. Apply with Adam optimizer ([notebooks/growing_ca.ipynb:442]())

**Sources:** [notebooks/growing_ca.ipynb:433-443]()

### Training Loop Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| CHANNEL_N | 16 | State channels per cell |
| BATCH_SIZE | 8 | Samples per training step |
| POOL_SIZE | 1024 | Persistent pool size |
| CELL_FIRE_RATE | 0.5 | Update probability |
| TARGET_SIZE | 40 | Target image size (pre-padding) |
| TARGET_PADDING | 16 | Border padding |
| Learning Rate | 2e-3 → 2e-4 | Decays at step 2000 |
| Training Steps | 8000 | Total iterations |

**Sources:** [notebooks/growing_ca.ipynb:158-174](), [notebooks/growing_ca.ipynb:411-414]()

---

## Damage and Regeneration

For the Regenerating experiment, circular damage masks are applied using `make_circle_masks()`:

```mermaid
graph TB
    DAMAGE_FUNC["make_circle_masks(n, h, w)"]
    CENTER["Random centers<br/>uniform(-0.5, 0.5)"]
    RADIUS["Random radius<br/>uniform(0.1, 0.4)"]
    DISTANCE["Distance calculation<br/>(x-cx)²+(y-cy)² < r²"]
    MASK["Binary mask<br/>[n, h, w]"]
    APPLY["x *= (1.0 - mask)<br/>Zero out damaged regions"]
    
    DAMAGE_FUNC --> CENTER
    DAMAGE_FUNC --> RADIUS
    CENTER --> DISTANCE
    RADIUS --> DISTANCE
    DISTANCE --> MASK
    MASK --> APPLY
```

The damage function creates circular regions with random centers and radii, then zeros out those regions in the state grid ([notebooks/growing_ca.ipynb:316-323](), [notebooks/growing_ca.ipynb:452-454]()).

**Sources:** [notebooks/growing_ca.ipynb:316-323]()

---

## Model Export and Deployment

The system exports trained models for browser-based demos using TensorFlow.js.

### Export Process

The `export_model()` function performs:

1. Save TensorFlow weights: `ca.save_weights(base_fn)` ([notebooks/growing_ca.ipynb:326]())
2. Convert to constant graph ([notebooks/growing_ca.ipynb:328-334]())
3. Export as JSON graph definition ([notebooks/growing_ca.ipynb:335-343]())

### TensorFlow.js Demo

The notebook includes an interactive browser demo ([notebooks/growing_ca.ipynb:847-1018]()):

```mermaid
graph LR
    EXPORT["Exported Model<br/>JSON + weights"]
    TFJS["TensorFlow.js<br/>tf.loadGraphModel()"]
    CANVAS["HTML5 Canvas<br/>96x96 pixels"]
    SEED["Seed placement<br/>Shift+click"]
    DAMAGE_UI["Damage tool<br/>Click+drag"]
    STEP["CA step loop<br/>requestAnimationFrame"]
    
    EXPORT --> TFJS
    TFJS --> CANVAS
    SEED --> STEP
    DAMAGE_UI --> STEP
    STEP --> CANVAS
```

The demo allows users to:
- Place seeds with Shift+click
- Apply damage by clicking and dragging
- Watch patterns grow and regenerate in real-time

**Sources:** [notebooks/growing_ca.ipynb:325-343](), [notebooks/growing_ca.ipynb:847-1018]()

---

## Pretrained Models

The system includes pretrained models for 10 emoji targets: 🦎😀💥👁🐠🦋🐞🕸🥨🎄 ([notebooks/growing_ca.ipynb:568]())

### Model Loading

The `get_model()` function loads pretrained checkpoints:

```python
# Parameters:
# - emoji: target emoji character
# - fire_rate: 0.5 or 1.0
# - use_pool: 0 or 1 (Persistent/Regenerating)
# - damage_n: 0 or 3 (Persistent vs Regenerating)
# - run: run index (0-based)
```

Models are organized by training configuration and stored at checkpoint 8000 ([notebooks/growing_ca.ipynb:570-586]()).

**Sources:** [notebooks/growing_ca.ipynb:560-589]()

---

## Visualization and Analysis

### Training Progress Visualization

The system generates several types of visualizations:

| Visualization | Function | Output |
|--------------|----------|---------|
| Pool contents | `generate_pool_figures()` | Grid of 49 pool samples |
| Training batches | `visualize_batch()` | Before/after comparison |
| Loss history | `plot_loss()` | Log10 loss curve |
| Video sequences | `VideoWriter` | Growth/damage videos |

### Video Generation

The `VideoWriter` class wraps moviepy for creating training videos:

```mermaid
graph LR
    WRITER["VideoWriter<br/>FFMPEG backend"]
    ADD["add(img)<br/>Per-frame addition"]
    CONVERT["Auto-convert<br/>float32 → uint8"]
    EXPAND["Grayscale → RGB<br/>if needed"]
    OUTPUT["MP4 video file"]
    
    WRITER --> ADD
    ADD --> CONVERT
    CONVERT --> EXPAND
    EXPAND --> OUTPUT
```

Videos are generated at 30 fps by default ([notebooks/growing_ca.ipynb:122-146]()).

**Sources:** [notebooks/growing_ca.ipynb:122-146](), [notebooks/growing_ca.ipynb:345-367]()

---

## Utility Functions

### Image Utilities

| Function | Purpose | Source |
|----------|---------|--------|
| `load_emoji(emoji)` | Fetch emoji PNG from noto-emoji | [notebooks/growing_ca.ipynb:198-201]() |
| `to_rgba(x)` | Extract first 4 channels | [notebooks/growing_ca.ipynb:204-205]() |
| `to_alpha(x)` | Extract alpha, clip [0,1] | [notebooks/growing_ca.ipynb:207-208]() |
| `to_rgb(x)` | Convert premultiplied RGBA to RGB | [notebooks/growing_ca.ipynb:210-213]() |
| `make_seed(size, n)` | Create seed with center alpha=1 | [notebooks/growing_ca.ipynb:219-222]() |
| `zoom(img, scale)` | Pixel-perfect upscaling | [notebooks/growing_ca.ipynb:117-120]() |
| `tile2d(a, w)` | Arrange images in grid | [notebooks/growing_ca.ipynb:105-115]() |

### Seed Initialization

Seeds are created as zero-filled grids with a single active cell at the center with alpha=1.0 and hidden channels=1.0 ([notebooks/growing_ca.ipynb:219-222](), [notebooks/growing_ca.ipynb:401-402]()).

**Sources:** [notebooks/growing_ca.ipynb:189-222](), [notebooks/growing_ca.ipynb:75-120]()

---

## Key Training Parameters

```mermaid
graph TB
    subgraph "Optimization"
        LR["Learning Rate<br/>2e-3 → 2e-4<br/>Step decay at 2000"]
        OPT["Adam Optimizer"]
        GRAD_NORM["Gradient Normalization<br/>g/(||g||+1e-8)"]
    end
    
    subgraph "Iteration Control"
        ITER["Random iterations<br/>64-96 per step"]
        STEPS["Total steps: 8000"]
        CHECKPOINT["Save every 100 steps"]
    end
    
    subgraph "Batch Configuration"
        BATCH["BATCH_SIZE=8"]
        POOL_SIZE["POOL_SIZE=1024"]
        FIRE["CELL_FIRE_RATE=0.5"]
    end
    
    subgraph "Architecture"
        CHANNELS["CHANNEL_N=16"]
        HIDDEN["Hidden: 128 units"]
        SIZE["Grid: 72x72<br/>(40+2×16 padding)"]
    end
```

The random iteration count (64-96) prevents overfitting to specific timesteps and encourages robust growing behavior ([notebooks/growing_ca.ipynb:435]()).

**Sources:** [notebooks/growing_ca.ipynb:158-174](), [notebooks/growing_ca.ipynb:411-414](), [notebooks/growing_ca.ipynb:435]()

---

## Experimental Results

### Figures Generated

The notebook generates several demonstration figures:

1. **Teaser video**: 10 emoji growing simultaneously with damage ([notebooks/growing_ca.ipynb:610-646]())
2. **Unstable patterns**: Models trained without pools showing instability ([notebooks/growing_ca.ipynb:655-690]())
3. **Rotation invariance**: Patterns grown at various angles ([notebooks/growing_ca.ipynb:699-727]())
4. **Regeneration comparison**: With/without damage training ([notebooks/growing_ca.ipynb:736-795]())
5. **Planarian**: Specialized model for planaria flatworm regeneration ([notebooks/growing_ca.ipynb:804-829]())

### Performance Characteristics

| Experiment Type | Training Time | Stability | Damage Recovery |
|----------------|---------------|-----------|-----------------|
| Growing | Fastest | Unstable | Poor |
| Persistent | Medium | Stable | Poor |
| Regenerating | Slowest | Very Stable | Excellent |

**Sources:** [notebooks/growing_ca.ipynb:610-829]()

---

# Page: Texture Generation CA

# Texture Generation CA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/texture_nca_pytorch.ipynb](notebooks/texture_nca_pytorch.ipynb)
- [notebooks/texture_nca_tf2.ipynb](notebooks/texture_nca_tf2.ipynb)

</details>



## Purpose and Scope

This document describes the **Texture Generation CA** system, a self-organizing cellular automaton trained to generate stable, repeating texture patterns without requiring input images. The system learns to synthesize textures by matching the style statistics of a target image using VGG16-based perceptual loss and Sliced Optimal Transport. This page covers the PyTorch implementation, which serves as the primary research codebase. For pattern generation from seed images, see [Growing CA](#6.1). For classification tasks, see [MNIST Classification CA](#6.3).

Sources: [notebooks/texture_nca_pytorch.ipynb:1-33]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        TARGET["Target Texture Image<br/>(style reference)"]
    end
    
    subgraph "Neural CA Model"
        SEED["Seed State<br/>ca.seed(n, sz=128)<br/>zeros(n, chn, sz, sz)"]
        PERCEPTION["Perception Layer<br/>perception(x)<br/>4 filters applied"]
        UPDATE["Update Network<br/>w1: Conv2d(chn*4, hidden_n, 1)<br/>w2: Conv2d(hidden_n, chn, 1)"]
        STATE["CA State<br/>(batch, 12, 128, 128)"]
        MASK["Stochastic Update<br/>update_rate=0.5"]
    end
    
    subgraph "Loss Computation"
        RGB["to_rgb(x)<br/>Extract RGB channels"]
        VGG["VGG16 Feature Extraction<br/>calc_styles_vgg(imgs)<br/>layers [1,6,11,18,25]"]
        SOT["Sliced Optimal Transport<br/>ot_loss(source, target)<br/>project_sort + interpolate"]
        LOSS["Total Style Loss<br/>sum across all layers"]
    end
    
    subgraph "Training Infrastructure"
        POOL["Sample Pool<br/>pool = ca.seed(256)<br/>maintains diversity"]
        OPT["Adam Optimizer<br/>lr=1e-3, capturable=True"]
        SCHED["LR Scheduler<br/>MultiStepLR [1000,2000] * 0.3"]
    end
    
    TARGET --> VGG
    SEED --> STATE
    STATE --> PERCEPTION
    PERCEPTION --> UPDATE
    UPDATE --> MASK
    MASK --> STATE
    STATE --> RGB
    RGB --> VGG
    VGG --> SOT
    SOT --> LOSS
    LOSS --> OPT
    OPT --> UPDATE
    POOL --> STATE
    SCHED --> OPT
```

**Texture Generation CA Architecture**

The system consists of three main components: (1) a cellular automaton with perception filters and update rules, (2) a VGG16-based style loss using Sliced Optimal Transport, and (3) a pool-based training strategy to maintain sample diversity.

Sources: [notebooks/texture_nca_pytorch.ipynb:210-385]()

---

## Core Components

### CA Model Architecture

The `CA` class implements a minimal neural cellular automaton with the following structure:

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| **State Channels** | `chn=12` | Hidden state representation (first 3 are RGB) |
| **Perception Filters** | 4 filters × 12 channels = 48 inputs | Extract local spatial patterns |
| **Hidden Layer** | `Conv2d(chn*4, hidden_n, 1)` with `hidden_n=96` | Non-linear transformation |
| **Output Layer** | `Conv2d(hidden_n, chn, 1)` with zero initialization | Residual update to state |
| **Stochastic Update** | `update_rate=0.5` | Random masking for asynchronous updates |
| **Parameter Count** | 5,856 parameters | Compact model size |

```mermaid
graph LR
    STATE["State Tensor<br/>(b, 12, h, w)"] --> PERC["perception()<br/>4 filters per channel"]
    PERC --> CONCAT["Concatenated<br/>(b, 48, h, w)"]
    CONCAT --> W1["w1: Conv2d(48, 96, 1)<br/>+ ReLU"]
    W1 --> W2["w2: Conv2d(96, 12, 1)<br/>zero-initialized"]
    W2 --> DELTA["State Delta<br/>(b, 12, h, w)"]
    DELTA --> RAND["Random Mask<br/>update_rate=0.5"]
    RAND --> ADD["Residual Addition<br/>x + y * mask"]
    ADD --> STATE
```

**CA Forward Pass Data Flow**

The CA operates as a recurrent network where each step applies perception, computes updates via two convolution layers, and stochastically adds deltas back to the state.

Sources: [notebooks/texture_nca_pytorch.ipynb:294-335]()

---

### Perception Mechanism

The perception system extracts local spatial features using four fixed convolution filters applied to each channel independently:

```mermaid
graph TB
    INPUT["Input State<br/>(batch, 12, h, w)"]
    
    subgraph "Filter Bank"
        IDENT["Identity Filter<br/>[[0,0,0],[0,1,0],[0,0,0]]"]
        SOBELX["Sobel X<br/>[[-1,0,1],[-2,0,2],[-1,0,1]]"]
        SOBELY["Sobel Y<br/>sobel_x.T"]
        LAP["Laplacian<br/>[[1,2,1],[2,-12,2],[1,2,1]]"]
    end
    
    CONV["perchannel_conv(x, filters)<br/>Circular padding<br/>Per-channel convolution"]
    
    OUTPUT["Perceived Features<br/>(batch, 48, h, w)<br/>4 filters × 12 channels"]
    
    INPUT --> CONV
    IDENT --> CONV
    SOBELX --> CONV
    SOBELY --> CONV
    LAP --> CONV
    CONV --> OUTPUT
```

**Perception Filter Application**

The `perchannel_conv()` function applies each filter to all channels independently using circular boundary conditions to enable seamless tiling.

Sources: [notebooks/texture_nca_pytorch.ipynb:295-310]()

---

### VGG-based Style Loss

The style loss is computed by extracting features from multiple layers of a pretrained VGG16 network and comparing their distributions:

```mermaid
graph TB
    IMG["Input Images<br/>RGB normalized"]
    
    subgraph "VGG16 Feature Extraction"
        NORM["Normalization<br/>mean=[0.485,0.456,0.406]<br/>std=[0.229,0.224,0.225]"]
        L1["VGG Layer 1<br/>style_layers[0]"]
        L6["VGG Layer 6<br/>style_layers[1]"]
        L11["VGG Layer 11<br/>style_layers[2]"]
        L18["VGG Layer 18<br/>style_layers[3]"]
        L25["VGG Layer 25<br/>style_layers[4]"]
    end
    
    RESHAPE["Reshape Features<br/>(b, c, h*w)"]
    
    IMG --> NORM
    NORM --> L1
    L1 --> L6
    L6 --> L11
    L11 --> L18
    L18 --> L25
    L1 --> RESHAPE
    L6 --> RESHAPE
    L11 --> RESHAPE
    L18 --> RESHAPE
    L25 --> RESHAPE
```

**VGG16 Feature Extraction Pipeline**

The `calc_styles_vgg()` function extracts features from layers [1, 6, 11, 18, 25] and reshapes them to `(batch, channels, height*width)` for distribution comparison.

Sources: [notebooks/texture_nca_pytorch.ipynb:233-248]()

---

### Sliced Optimal Transport Loss

The Sliced Optimal Transport (OT) loss efficiently compares feature distributions by projecting them onto random directions and computing 1D optimal transport:

```mermaid
graph LR
    SOURCE["Source Features<br/>(b, c, n)"]
    TARGET["Target Features<br/>(b, c, n')"]
    
    subgraph "Sliced OT Computation"
        PROJ["Random Projections<br/>F.normalize(randn(c, proj_n))<br/>proj_n=32"]
        PSOURCE["project_sort(source, proj)<br/>einsum + sort"]
        PTARGET["project_sort(target, proj)<br/>einsum + sort"]
        INTERP["Interpolate Target<br/>F.interpolate(..., n)"]
        DIFF["L2 Distance<br/>(source - target).square().sum()"]
    end
    
    SOURCE --> PSOURCE
    TARGET --> PTARGET
    PROJ --> PSOURCE
    PROJ --> PTARGET
    PTARGET --> INTERP
    PSOURCE --> DIFF
    INTERP --> DIFF
```

**Sliced Optimal Transport Computation**

The `ot_loss()` function projects features onto 32 random directions, sorts the projections, interpolates to match dimensions, and computes squared L2 distance.

Sources: [notebooks/texture_nca_pytorch.ipynb:250-259]()

---

## Training Pipeline

### Pool-based Training Strategy

The training maintains a pool of diverse CA states to prevent mode collapse and ensure robust texture generation:

```mermaid
graph TB
    INIT["Initialize Pool<br/>pool = ca.seed(256)<br/>all zeros"]
    
    subgraph "Training Loop"
        SAMPLE["Sample from Pool<br/>Batch of CA states"]
        STEPS["CA Steps<br/>Random 32-96 iterations"]
        RGB["Extract RGB<br/>to_rgb(x)"]
        LOSS["Compute Style Loss<br/>loss_f(imgs)"]
        BACK["Backpropagation<br/>Update CA weights"]
        UPDATE["Update Pool<br/>Replace with new states"]
    end
    
    SCHEDULE["LR Scheduling<br/>MultiStepLR<br/>[1000, 2000] * 0.3"]
    
    INIT --> SAMPLE
    SAMPLE --> STEPS
    STEPS --> RGB
    RGB --> LOSS
    LOSS --> BACK
    BACK --> UPDATE
    UPDATE --> SAMPLE
    SCHEDULE --> BACK
```

**Pool-based Training Loop**

The pool contains 256 CA states that are sampled, evolved for random durations (32-96 steps), evaluated for style loss, and updated after gradient descent. This maintains diversity and prevents overfitting to specific states.

Sources: [notebooks/texture_nca_pytorch.ipynb:376-385]()

---

### Loss Function Implementation

The complete loss function combines VGG features from multiple layers with Sliced OT:

| Component | Configuration | Role |
|-----------|--------------|------|
| **VGG Layers** | [1, 6, 11, 18, 25] | Multi-scale style features |
| **Projections** | 32 random directions per layer | Sliced OT efficiency |
| **Normalization** | ImageNet mean/std | VGG preprocessing |
| **Loss Aggregation** | Sum across all layers | Multi-scale matching |

The `create_vgg_loss()` function pre-computes target features and returns a loss function that compares generated textures:

```python
# Pseudo-code representation
def create_vgg_loss(target_img):
    target_features = calc_styles_vgg(target_img)  # 6 layers including input
    
    def loss_f(generated_imgs):
        generated_features = calc_styles_vgg(generated_imgs)
        return sum(
            ot_loss(gen_feat, tgt_feat) 
            for gen_feat, tgt_feat in zip(generated_features, target_features)
        )
    
    return loss_f
```

Sources: [notebooks/texture_nca_pytorch.ipynb:261-266]()

---

### Optimization Configuration

```mermaid
graph LR
    PARAMS["CA Parameters<br/>5,856 total<br/>w1.weight, w1.bias<br/>w2.weight"]
    
    ADAM["Adam Optimizer<br/>lr=1e-3<br/>capturable=True"]
    
    SCHED["MultiStepLR Scheduler<br/>milestones=[1000, 2000]<br/>gamma=0.3"]
    
    TRAIN["Training Step<br/>loss.backward()<br/>opt.step()<br/>lr_sched.step()"]
    
    PARAMS --> ADAM
    ADAM --> SCHED
    SCHED --> TRAIN
    TRAIN --> PARAMS
```

**Optimization Setup**

The system uses Adam optimizer with initial learning rate 1e-3, dropping by 0.3× at steps 1000 and 2000. The `capturable=True` flag enables CUDA graph optimizations for faster training.

Sources: [notebooks/texture_nca_pytorch.ipynb:377-380]()

---

## Implementation Variants

### PyTorch Implementation

The primary research implementation uses PyTorch for flexibility and debugging:

| Feature | Implementation | Location |
|---------|---------------|----------|
| **CA Model** | `torch.nn.Module` with Conv2d layers | [notebooks/texture_nca_pytorch.ipynb:312-329]() |
| **Perception** | Custom `perchannel_conv()` with circular padding | [notebooks/texture_nca_pytorch.ipynb:300-310]() |
| **VGG Features** | `torchvision.models.vgg16` pretrained | [notebooks/texture_nca_pytorch.ipynb:234]() |
| **Device** | `torch.set_default_device('cuda')` | [notebooks/texture_nca_pytorch.ipynb:222]() |
| **Gradient Checkpointing** | Fixed in 2022-06-23 update | [notebooks/texture_nca_pytorch.ipynb:31]() |

Sources: [notebooks/texture_nca_pytorch.ipynb:210-223]()

---

### TensorFlow Implementation

A TensorFlow 2 version exists with pretrained models and additional experiments:

```mermaid
graph TB
    PT["PyTorch Version<br/>texture_nca_pytorch.ipynb<br/>Minimalistic research code"]
    
    TF["TensorFlow Version<br/>texture_nca_tf2.ipynb<br/>Pretrained models<br/>Additional experiments"]
    
    NOTE["Note: For pretrained models<br/>and experiments, refer to TF2 version"]
    
    PT -.->|"Reference implementation"| TF
    TF --> NOTE
```

**Implementation Comparison**

The PyTorch notebook (primary focus of this document) provides a minimal, clean implementation for research. The TensorFlow version includes pretrained models and deployment features.

Sources: [notebooks/texture_nca_pytorch.ipynb:10-11]()

---

## Key Classes and Functions

### CA Class

```mermaid
classDiagram
    class CA {
        +int chn
        +Conv2d w1
        +Conv2d w2
        +forward(x, update_rate=0.5) Tensor
        +seed(n, sz=128) Tensor
    }
    
    class Conv2d {
        +in_channels int
        +out_channels int
        +kernel_size int
        +weight Tensor
        +bias Tensor
    }
    
    CA --> Conv2d : contains
    
    note for CA "Default: chn=12, hidden_n=96\nw2 initialized to zeros\nfor residual updates"
```

**CA Class Structure**

The `CA` class encapsulates the cellular automaton model with two convolutional layers. The `forward()` method applies perception → update → stochastic masking. The `seed()` method creates initial zero states.

Sources: [notebooks/texture_nca_pytorch.ipynb:312-329]()

---

### Utility Functions

| Function | Signature | Purpose |
|----------|-----------|---------|
| `perception(x)` | `Tensor → Tensor` | Apply 4 filters to all channels |
| `perchannel_conv(x, filters)` | `Tensor, Tensor → Tensor` | Per-channel convolution with circular padding |
| `to_rgb(x)` | `Tensor → Tensor` | Extract RGB from state: `x[...,:3,:,:]+0.5` |
| `calc_styles_vgg(imgs)` | `Tensor → List[Tensor]` | Extract VGG features from 6 layers |
| `project_sort(x, proj)` | `Tensor, Tensor → Tensor` | Project and sort for OT: `einsum + sort` |
| `ot_loss(source, target, proj_n=32)` | `Tensor, Tensor → Tensor` | Sliced optimal transport loss |
| `create_vgg_loss(target_img)` | `Tensor → Callable` | Factory for loss function |
| `to_nchw(img)` | `ndarray → Tensor` | Convert HWC to NCHW format |

Sources: [notebooks/texture_nca_pytorch.ipynb:295-273]()

---

## Training Workflow

```mermaid
sequenceDiagram
    participant User
    participant Notebook
    participant CA
    participant VGG
    participant Pool
    participant Optimizer
    
    User->>Notebook: Load target image
    Notebook->>VGG: calc_styles_vgg(target)
    VGG-->>Notebook: target_features
    Notebook->>Notebook: create_vgg_loss()
    
    User->>CA: ca = CA()
    User->>Optimizer: Adam(ca.parameters())
    User->>Pool: pool = ca.seed(256)
    
    loop Training Loop
        Pool->>CA: Sample batch
        CA->>CA: forward() × random_steps
        CA->>Notebook: to_rgb(state)
        Notebook->>VGG: calc_styles_vgg(rgb)
        VGG->>Notebook: generated_features
        Notebook->>Notebook: ot_loss() per layer
        Notebook->>Optimizer: loss.backward()
        Optimizer->>CA: Update weights
        CA->>Pool: Update pool states
    end
```

**Training Sequence**

The training workflow involves: (1) loading and preprocessing the target texture, (2) extracting VGG features once, (3) initializing CA and pool, (4) iteratively sampling from pool, running CA steps, computing loss, and updating both CA weights and pool states.

Sources: [notebooks/texture_nca_pytorch.ipynb:360-407]()

---

## Export and Visualization

### RGB Extraction

The CA state contains 12 channels where the first 3 represent RGB values centered at 0:

```python
def to_rgb(x):
    return x[...,:3,:,:]+0.5  # Shift from [-0.5, 0.5] to [0, 1]
```

This simple transformation extracts displayable RGB images from the CA state for visualization and loss computation.

Sources: [notebooks/texture_nca_pytorch.ipynb:330-331]()

---

### Video Generation Support

The notebook includes utilities for creating videos of CA evolution:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `VideoWriter` | Basic video generation | `add(img)`, `close()`, `show()` |
| `LoopWriter` | Seamless looping videos | Cross-fade intro/outro frames |

These utilities use `moviepy` and `FFMPEG_VideoWriter` to export CA dynamics as MP4 videos.

Sources: [notebooks/texture_nca_pytorch.ipynb:151-205]()

---

### WebGL Demo Export

While the PyTorch notebook focuses on training, the system design enables WebGL deployment:

```mermaid
graph LR
    MODEL["Trained CA Model<br/>PyTorch weights"]
    EXPORT["Weight Export<br/>to JSON/arrays"]
    WEBGL["WebGL Shader<br/>Implements perception<br/>+ update rules"]
    DEMO["Interactive Demo<br/>Real-time texture<br/>generation in browser"]
    
    MODEL --> EXPORT
    EXPORT --> WEBGL
    WEBGL --> DEMO
```

**Deployment Pipeline**

The compact CA model (5,856 parameters) can be exported to WebGL shaders for real-time browser-based texture generation. This deployment path is more extensively covered in the TensorFlow implementation.

Sources: [notebooks/texture_nca_pytorch.ipynb:10-11]()

---

## Changelog and Updates

| Date | Update | Impact |
|------|--------|--------|
| **2022-06-23** | Switched to sliced optimal transport VGG style loss | Improved style matching quality |
| **2022-06-23** | Fixed gradient checkpointing | More stable training |

The system evolved from standard Gram matrix style loss to Sliced Optimal Transport, providing better texture quality and more efficient gradient computation.

Sources: [notebooks/texture_nca_pytorch.ipynb:27-31]()

---

## Related Systems

For other Neural CA implementations in this repository:
- Pattern generation with self-assembly: see [Growing CA](#6.1)
- Self-classifying cellular automata: see [MNIST Classification CA](#6.3)
- Minimal reference implementations: see [μNCA](#6.4)

Sources: [notebooks/texture_nca_pytorch.ipynb:1-33]()

---

# Page: MNIST Classification CA

# MNIST Classification CA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/mnist_ca/models.zip](assets/mnist_ca/models.zip)
- [notebooks/mnist_ca.ipynb](notebooks/mnist_ca.ipynb)

</details>



## Purpose and Scope

This document describes the MNIST Classification CA system, a self-classifying neural cellular automaton that learns to classify MNIST handwritten digits while maintaining a persistent internal state. The system demonstrates how cellular automata can perform classification tasks where each cell "knows" what digit it belongs to, enabling robustness to input changes through state preservation and mutation.

For information about other Neural CA systems, see [Growing CA](#6.1) for pattern generation and [Texture Generation CA](#6.2) for style transfer. For minimal CA implementations, see [μNCA](#6.4).

**Sources:** [notebooks/mnist_ca.ipynb:1-44]()

## System Overview

The MNIST Classification CA is a TensorFlow-based system that treats digit classification as a spatial computation problem. Unlike traditional neural networks that produce a single classification vector, this CA maintains a 10-dimensional classification vector at each pixel location. Cells that are part of the digit (gray value > 0.1) learn to output the correct class label, while background cells remain inactive.

The system supports three distinct training paradigms that progressively increase robustness:
1. **Naive training**: Fresh initialization for each batch
2. **Persistent training**: Maintains state across batches using a sample pool
3. **Mutating training**: Randomly changes input digits while preserving hidden state, forcing the CA to adapt

```mermaid
graph TB
    subgraph "Input Processing"
        MNIST["MNIST Dataset<br/>x_train, y_train<br/>x_test, y_test"]
        TO_TEN["to_ten_dim_label()<br/>Convert labels to spatial maps"]
        COLOR["color_labels()<br/>RGB visualization"]
    end
    
    subgraph "CA Model"
        CAMODEL["CAModel Class<br/>20 channels total"]
        PERCEIVE["perceive network<br/>Conv2D(80, 3x3)"]
        DMODEL["dmodel network<br/>Conv2D(80, 1x1)<br/>Conv2D(19, 1x1)"]
        FIRE["Fire rate masking<br/>CELL_FIRE_RATE=0.5"]
        NOISE["Residual noise<br/>N(0, 0.02)"]
    end
    
    subgraph "Training Strategies"
        NAIVE["Naive: No pool<br/>USE_PATTERN_POOL=False"]
        PERSIST["Persistent: SamplePool<br/>MUTATE_POOL=False"]
        MUTATE["Mutating: SamplePool<br/>MUTATE_POOL=True"]
    end
    
    subgraph "Evaluation"
        EVAL_ACC["eval_perform_steps()<br/>Cell accuracy"]
        EVAL_AGR["Agreement metrics<br/>Batch consensus"]
        EVAL_MAG["eval_mag_perform_steps()<br/>State magnitude"]
    end
    
    MNIST --> TO_TEN
    TO_TEN --> CAMODEL
    CAMODEL --> PERCEIVE
    PERCEIVE --> DMODEL
    DMODEL --> FIRE
    FIRE --> NOISE
    NOISE --> CAMODEL
    
    CAMODEL --> NAIVE
    CAMODEL --> PERSIST
    CAMODEL --> MUTATE
    
    CAMODEL --> EVAL_ACC
    CAMODEL --> EVAL_AGR
    CAMODEL --> EVAL_MAG
    
    PERSIST --> EVAL_ACC
    MUTATE --> EVAL_ACC
```

**Sources:** [notebooks/mnist_ca.ipynb:286-304](), [notebooks/mnist_ca.ipynb:318-381]()

## Architecture: CAModel

The `CAModel` class implements the core cellular automaton with a carefully designed channel structure and update mechanism.

### Channel Structure

The CA state consists of 20 channels per pixel:
- **Channel 0**: Immutable grayscale input (MNIST digit image)
- **Channels 1-9**: Hidden/mutable state (9 channels)
- **Channels 10-19**: Classification outputs (10 channels, one per digit class)

```mermaid
graph LR
    subgraph "State Tensor [batch, 28, 28, 20]"
        CH0["Channel 0<br/>Gray (immutable)"]
        CH1_9["Channels 1-9<br/>Hidden state<br/>(mutable)"]
        CH10_19["Channels 10-19<br/>Classification<br/>(10 classes)"]
    end
    
    subgraph "Operations"
        SPLIT["tf.split()<br/>Separate gray from state"]
        PERCEIVE["perceive()<br/>Conv2D perception"]
        UPDATE["dmodel()<br/>Compute delta"]
        MASK["Living & fire masks<br/>gray > 0.1"]
        ADD["state += ds"]
        CONCAT["tf.concat()<br/>Reassemble"]
    end
    
    CH0 --> SPLIT
    CH1_9 --> SPLIT
    CH10_19 --> SPLIT
    
    SPLIT --> PERCEIVE
    PERCEIVE --> UPDATE
    UPDATE --> MASK
    MASK --> ADD
    ADD --> CONCAT
    CH0 --> CONCAT
```

**Sources:** [notebooks/mnist_ca.ipynb:322-364]()

### Network Architecture

The `CAModel` contains two sequential sub-networks:

| Component | Architecture | Purpose |
|-----------|-------------|---------|
| `perceive` | `Conv2D(80, 3, activation=relu, padding=SAME)` | Local neighborhood perception with 3x3 kernel |
| `dmodel` | `Conv2D(80, 1, activation=relu)` → `Conv2D(19, 1, activation=None)` | Compute state updates (excludes gray channel) |

The `dmodel` output is initialized with zeros to ensure stable initial behavior.

**Sources:** [notebooks/mnist_ca.ipynb:333-341]()

### Update Mechanism

The `call` method implements the stochastic CA update with the following steps:

```mermaid
graph TD
    INPUT["Input state x<br/>[batch, 28, 28, 20]"]
    SPLIT["Split channels<br/>gray, state = tf.split(x, [1, 19], -1)"]
    PERCEIVE["Perceive<br/>features = perceive(x)"]
    COMPUTE["Compute delta<br/>ds = dmodel(features)"]
    NOISE{"add_noise?"}
    ADD_NOISE["ds += N(0, 0.02)"]
    FIRE_MASK["Fire mask<br/>uniform(0,1) <= fire_rate"]
    LIVE_MASK["Living mask<br/>gray > 0.1"]
    RESIDUAL["Residual mask<br/>fire_mask & living_mask"]
    APPLY["Apply masked update<br/>state += ds * mask"]
    CONCAT["Concatenate<br/>return [gray, state]"]
    
    INPUT --> SPLIT
    SPLIT --> PERCEIVE
    PERCEIVE --> COMPUTE
    COMPUTE --> NOISE
    NOISE -->|True| ADD_NOISE
    NOISE -->|False| FIRE_MASK
    ADD_NOISE --> FIRE_MASK
    FIRE_MASK --> LIVE_MASK
    LIVE_MASK --> RESIDUAL
    RESIDUAL --> APPLY
    APPLY --> CONCAT
    SPLIT --> CONCAT
```

Key details:
- **Fire rate** (`CELL_FIRE_RATE=0.5`): Only 50% of cells update at each step, adding stochasticity
- **Living mask**: Updates only apply to cells where `gray > 0.1` (digit pixels, not background)
- **Residual noise**: Optional Gaussian noise `N(0, 0.02)` added to updates for robustness

**Sources:** [notebooks/mnist_ca.ipynb:345-364]()

### Classification and Initialization

```python
# Classification extracts last 10 channels
def classify(self, x):
    return x[:,:,:,-10:]

# Initialization concatenates MNIST image with zero state
def initialize(self, images):
    state = tf.zeros([tf.shape(images)[0], 28, 28, self.channel_n])
    images = tf.reshape(images, [-1, 28, 28, 1])
    return tf.concat([images, state], -1)
```

**Sources:** [notebooks/mnist_ca.ipynb:366-377]()

## Training Strategies

The notebook implements three training strategies controlled by `USE_PATTERN_POOL` and `MUTATE_POOL` flags:

### Strategy Comparison

| Strategy | USE_PATTERN_POOL | MUTATE_POOL | Description |
|----------|------------------|-------------|-------------|
| **1 Naive** | `False` | `False` | Fresh initialization each batch; no state persistence |
| **2 Persistent** | `True` | `False` | Maintains state in `SamplePool`; partial batch refresh |
| **3 Mutating** | `True` | `True` | Pool-based + random digit mutation; highest robustness |

```mermaid
graph TD
    subgraph "Naive Training"
        N1["Random batch indices"]
        N2["ca.initialize(x_train[idx])"]
        N3["train_step(x0, y0)"]
        N4["Discard state"]
    end
    
    subgraph "Persistent Training"
        P1["pool.sample(BATCH_SIZE)"]
        P2["Replace 1/4 with fresh samples<br/>Replace 1/4 with pool samples"]
        P3["train_step(x0, y0)"]
        P4["batch.commit()<br/>Update pool"]
    end
    
    subgraph "Mutating Training"
        M1["pool.sample(BATCH_SIZE)"]
        M2["Replace 1/4 with fresh samples<br/>Replace 1/4 with mutated samples"]
        M3["Mutation: new digit,<br/>preserved hidden state"]
        M4["train_step(x0, y0)"]
        M5["batch.commit()<br/>Update pool"]
    end
    
    N1 --> N2 --> N3 --> N4
    P1 --> P2 --> P3 --> P4
    M1 --> M2 --> M3 --> M4 --> M5
```

**Sources:** [notebooks/mnist_ca.ipynb:286-304](), [notebooks/mnist_ca.ipynb:659-696]()

### SamplePool Implementation

The `SamplePool` class manages persistent state across training batches:

```mermaid
graph LR
    POOL["SamplePool<br/>POOL_SIZE=160<br/>x, y slots"]
    SAMPLE["sample(BATCH_SIZE=16)<br/>Random without replacement"]
    BATCH["Batch object<br/>_parent reference<br/>_parent_idx"]
    TRAIN["Training modifies<br/>batch.x in-place"]
    COMMIT["batch.commit()<br/>Write back to pool"]
    
    POOL --> SAMPLE
    SAMPLE --> BATCH
    BATCH --> TRAIN
    TRAIN --> COMMIT
    COMMIT --> POOL
```

Key methods:
- `sample(n)`: Returns a batch with random indices, maintaining parent reference
- `commit()`: Writes modified batch data back to parent pool at original indices

**Sources:** [notebooks/mnist_ca.ipynb:408-428]()

### Mutation Mechanism

For the mutating strategy, pool samples are transformed by replacing the input digit while preserving hidden state:

```python
# Mutation formula (line 673-680)
new_x = x_train[new_idx]  # New digit image
new_x = tf.reshape(new_x, [q_bs, 28, 28, 1])
mutate_mask = tf.cast(new_x > 0.1, tf.float32)  # New digit mask
mutated_x = tf.concat([new_x, x0[-q_bs:,:,:,1:] * mutate_mask], -1)
# Result: new gray channel + old state channels masked by new digit
```

This forces the CA to learn to adapt its classification when the input changes mid-computation.

**Sources:** [notebooks/mnist_ca.ipynb:673-680]()

## Loss Functions

The system supports two loss types selected by the `LOSS_TYPE` parameter:

### L2 Loss

```python
def batch_l2_loss(x, y):
    t = y - ca.classify(x)
    return tf.reduce_mean(tf.reduce_sum(t**2, [1, 2, 3]) / 2)
```

Computes mean squared error between predicted and target 10-dimensional vectors at each pixel. Loss is only meaningful for living cells (where target `y` is non-zero).

### Cross-Entropy Loss

```python
def batch_ce_loss(x, y):
    one_hot = tf.argmax(y, axis=-1)
    return tf.losses.sparse_softmax_cross_entropy(one_hot, x)
```

Standard classification loss treating each pixel as an independent classification problem.

### Training Loop

```python
@tf.function
def train_step(x, y):
    iter_n = 20  # Number of CA steps per training iteration
    with tf.GradientTape() as g:
        for i in tf.range(iter_n):
            x = ca(x)
        loss = batch_l2_loss(x, y)
    grads = g.gradient(loss, ca.weights)
    grads = [g/(tf.norm(g)+1e-8) for g in grads]  # Gradient normalization
    trainer.apply_gradients(zip(grads, ca.weights))
    return x, loss
```

Key features:
- **Unrolled training**: 20 CA steps before computing loss
- **Gradient normalization**: Prevents exploding gradients
- **Learning rate schedule**: `PiecewiseConstantDecay([30000, 70000], [1e-3, 1e-4, 1e-5])`

**Sources:** [notebooks/mnist_ca.ipynb:606-657]()

## Evaluation Metrics

The system uses three types of evaluation metrics to assess performance and behavior:

### Accuracy Metrics

```mermaid
graph TD
    INIT["Initialize CA<br/>x = ca.initialize(x_test)"]
    STEPS["Run N steps<br/>x = ca(x)"]
    CLASSIFY["y = ca.classify(x)<br/>y_label = argmax(y, -1)"]
    COMPARE["correct = (y_label == yt_label)<br/>& (gray > 0.1)"]
    ACC["accuracy = sum(correct) / sum(living)"]
    
    MUTATE{"Evaluate<br/>mutation?"}
    REPLACE["Replace input digits<br/>x = [new_x, x[1:] * mask]"]
    
    INIT --> STEPS
    STEPS --> CLASSIFY
    CLASSIFY --> COMPARE
    COMPARE --> ACC
    ACC --> MUTATE
    MUTATE -->|Yes| REPLACE
    REPLACE --> STEPS
    MUTATE -->|No| END["Return metrics"]
```

Two accuracy metrics are computed:

1. **Cell accuracy**: Percentage of living cells with correct classification
2. **Total agreement**: Percentage of samples where all living cells agree on the same class

**Sources:** [notebooks/mnist_ca.ipynb:503-579]()

### State Magnitude Metrics

The `eval_magnitude_all` function tracks internal state evolution:

```python
# State magnitude: average absolute value of mutable channels
state_magnitude = tf.reduce_sum(tf.abs(x[..., 1:])) / total_living_cells

# Delta magnitude: average change per step (only for active cells)
delta_magnitude = tf.reduce_sum(tf.abs(x_new - x_old)) / active_cells
```

These metrics reveal:
- **CE models**: State magnitudes grow unbounded, reaching 10-30
- **L2 models**: State magnitudes remain bounded, around 1-5
- **L2 + noise models**: State magnitudes ~5-15, with stable residual magnitudes

**Sources:** [notebooks/mnist_ca.ipynb:1182-1244]()

### Evaluation Functions

| Function | Purpose | Line Reference |
|----------|---------|----------------|
| `eval_perform_steps` | Compute accuracy and agreement over N steps | [503-542]() |
| `eval_batch_fn` | Evaluate single batch with optional mutation | [544-561]() |
| `eval_all` | Aggregate metrics over full test set (10 batches) | [563-579]() |
| `eval_mag_perform_steps` | Track state/delta magnitudes | [1182-1208]() |
| `eval_mag_batch_fn` | Magnitude evaluation with mutation | [1210-1227]() |
| `eval_magnitude_all` | Aggregate magnitude metrics | [1229-1244]() |

**Sources:** [notebooks/mnist_ca.ipynb:501-579](), [notebooks/mnist_ca.ipynb:1180-1244]()

## Data Processing and Visualization

### Label Encoding

The system uses a spatial 10-dimensional encoding where each digit class is assigned a unique color:

```python
# Color lookup table for 10 digit classes
color_lookup = tf.constant([
    [128, 0, 0],    # Class 0: dark red
    [230, 25, 75],  # Class 1: bright red
    [70, 240, 240], # Class 2: cyan
    # ... 7 more colors
    [0, 0, 0],      # Black for digit pixels
    [255, 255, 255] # White for background
])

def to_ten_dim_label(x, y):
    """Convert scalar labels to spatial 10-dim one-hot"""
    y_res = np.zeros(list(x.shape) + [10])
    y_expanded = np.broadcast_to(y, x.T.shape).T
    y_res[x >= 0.1, y_expanded[x >= 0.1]] = 1.0
    return y_res
```

The `color_labels` function visualizes predictions by:
1. Computing argmax over classification channels to get predicted class
2. Looking up RGB color for that class
3. Masking by digit pixels (gray > 0.1) vs background

**Sources:** [notebooks/mnist_ca.ipynb:182-221](), [notebooks/mnist_ca.ipynb:223-232]()

### Visualization Utilities

| Function | Purpose |
|----------|---------|
| `zoom(img, scale=4)` | Nearest-neighbor upsampling for pixel art rendering |
| `tile2d(a, w=None)` | Arrange array of images into grid |
| `generate_pool_figures` | Visualize pool contents with fade borders |
| `visualize_batch` | Show before/after training comparison |
| `vis_internal_states` | Visualize all 19 hidden state channels with color mapping |

The internal state visualization uses arctangent squashing to handle unbounded values:

```python
squasher = np.arctan  # Map (-∞, ∞) to (-π/2, π/2)
vis = squasher(state_channels)
vis = pl.cm.RdBu_r((vis / (np.pi / 2)) / 2. + 0.5)  # Map to red-blue colormap
```

**Sources:** [notebooks/mnist_ca.ipynb:108-124](), [notebooks/mnist_ca.ipynb:454-487](), [notebooks/mnist_ca.ipynb:1393-1461]()

## Model Export and Deployment

### TensorFlow SavedModel Export

The `export_model` function creates two output formats:

1. **TensorFlow weights**: `.h5` checkpoint file
2. **TensorFlow.js model**: `.json` graph definition for browser deployment

```python
def export_model(ca, base_fn):
    ca.save_weights(base_fn)
    
    # Create concrete function with fixed signatures
    cf = ca.call.get_concrete_function(
        x=tf.TensorSpec([None, None, None, CHANNEL_N+1]),
        fire_rate=tf.constant(0.5),
        manual_noise=tf.TensorSpec([None, None, None, CHANNEL_N]))
    
    # Convert to constants and export as JSON
    cf = convert_variables_to_constants_v2(cf)
    graph_def = cf.graph.as_graph_def()
    # ... serialize to JSON
```

**Sources:** [notebooks/mnist_ca.ipynb:430-447]()

### Interactive Demo

The notebook includes two interactive TensorFlow.js demos that run entirely in the browser:

| Demo | Canvas Size | Features |
|------|-------------|----------|
| Small | 28×28 (2x input) | Blank canvas for drawing |
| Full whiteboard | 140×140 (5x input) | Pre-populated with sample digits |

Demo features:
- Real-time CA simulation at 30 FPS
- Drawing with adjustable brush size
- Shift+click to erase (clears state channels)
- Automatic color-coded classification visualization

The JavaScript implementation:
- Loads model via `tf.loadGraphModel(GRAPH_URL)`
- Maintains state as `tf.Variable([1, h, w, 20])`
- Calls model at each frame: `model.execute({x: state, fire_rate: 0.5, manual_noise: ...})`
- Renders using HTML5 Canvas with color lookup table

**Sources:** [notebooks/mnist_ca.ipynb:1627-1922](), [notebooks/mnist_ca.ipynb:1935-2235]()

## Pretrained Models

The notebook provides pretrained models for all experiment combinations:

```mermaid
graph TD
    DOWNLOAD["Download models.zip<br/>from GitHub assets"]
    UNZIP["Unzip to models/ directory"]
    
    subgraph "Model Matrix"
        M1["use_sample_pool=False<br/>mutate_pool=False<br/>loss_type=l2/ce<br/>add_noise=True/False"]
        M2["use_sample_pool=True<br/>mutate_pool=False<br/>loss_type=l2/ce<br/>add_noise=True/False"]
        M3["use_sample_pool=True<br/>mutate_pool=True<br/>loss_type=l2/ce<br/>add_noise=True/False"]
    end
    
    GET["get_model()<br/>Load by configuration"]
    CAMODEL["CAModel instance<br/>with loaded weights"]
    
    DOWNLOAD --> UNZIP
    UNZIP --> M1
    UNZIP --> M2
    UNZIP --> M3
    M1 --> GET
    M2 --> GET
    M3 --> GET
    GET --> CAMODEL
```

Models are stored at paths like:
```
models/use_sample_pool_True mutate_pool_True loss_type_l2 add_noise_True/0100000
```

The `get_model` helper function simplifies loading:

```python
ca = get_model(use_sample_pool=True, mutate_pool=True, 
               loss_type='l2', add_noise=True)
```

**Sources:** [notebooks/mnist_ca.ipynb:824-873]()

## Experimental Results

### Performance Comparison

Based on evaluation over 200 steps with mutation:

| Model Type | Peak Accuracy | Peak Agreement | Stability |
|------------|---------------|----------------|-----------|
| Cross-Entropy | ~92% | ~85% | Unstable after mutation |
| L2 (no noise) | ~88% | ~75% | Moderate stability |
| L2 + Noise | ~90% | ~80% | High stability, robust to mutation |

Key findings:
1. **CE models** achieve highest peak accuracy but struggle to maintain agreement after mutation
2. **L2 models** have lower peak accuracy but better stability
3. **L2 + noise models** balance accuracy and robustness, with bounded state magnitudes

### State Magnitude Analysis

State evolution patterns differ significantly:

- **CE models**: Exponential growth of state magnitudes (reaching 20-30), indicating unbounded internal dynamics
- **L2 models**: Logarithmic growth that eventually saturates (peaking around 5-10)
- **L2 + noise models**: Moderate magnitudes (5-15) with consistent residual updates

The **residual magnitude** (average per-step change) reveals:
- CE: Residual magnitude ~5-10, indicating continuous large updates
- L2: Residual magnitude ~0.01-0.1, with exponential decay
- L2 + noise: Residual magnitude ~1-2, maintained by injected noise

**Sources:** [notebooks/mnist_ca.ipynb:1018-1159](), [notebooks/mnist_ca.ipynb:1257-1372]()

---

# Page: μNCA (Minimal NCA)

# μNCA (Minimal NCA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/muNCA/textures.zip](assets/muNCA/textures.zip)

</details>



## Purpose and Scope

μNCA (mu-NCA or Minimal NCA) provides simplified, bare-bones implementations of Neural Cellular Automata in both JAX and PyTorch. These implementations serve as educational examples and starting points for NCA development, stripping away the complexity of the full production systems like Growing CA ([6.1](#6.1)), Texture CA ([6.2](#6.2)), and MNIST CA ([6.3](#6.3)).

The μNCA implementations focus on the essential mechanics of NCA:
- **Perception**: How cells observe their local neighborhood
- **Update rule**: A small neural network that determines state changes
- **State propagation**: Iterative application of the update rule

For full-featured NCA systems with training pools, advanced loss functions, and deployment pipelines, see the other Neural CA sections ([6.1](#6.1)-[6.3](#6.3)).

Sources: High-level system overview (Diagram 1), table of contents section 6.4

## Minimal NCA Architecture

The μNCA implementations demonstrate the core NCA loop without auxiliary training infrastructure:

```mermaid
graph TD
    State["Cell State Grid<br/>(H×W×C channels)"]
    Perceive["Perception Layer<br/>Sobel filters + identity"]
    NN["Small Neural Network<br/>1-2 hidden layers"]
    Update["State Update<br/>ds = NN(perception)"]
    NewState["New State Grid<br/>state + ds"]
    
    State --> Perceive
    Perceive --> NN
    NN --> Update
    State --> Update
    Update --> NewState
    NewState --> State
```

**Key simplifications compared to full NCA systems:**
- No `SamplePool` for diverse training samples
- No persistence mechanisms or damage recovery
- Minimal loss functions (typically L2 distance to target)
- No WebGL or TensorFlow.js export
- Single-file implementation

Sources: Neural CA systems architecture (Diagram 1), comparison with full NCA systems (sections 6.1-6.3)

## Core Components

### Perception Mechanism

The perception layer extracts spatial information from the local neighborhood using convolution-like operations:

| Filter Type | Purpose | Channels Generated |
|-------------|---------|-------------------|
| Identity | Current cell state | Same as input (C) |
| Sobel X | Horizontal gradients | Same as input (C) |
| Sobel Y | Vertical gradients | Same as input (C) |

**Total perception size**: `C × 3` features per cell

This matches the perception mechanism used in the full NCA systems but without additional architectural complexity like learnable perception filters or multi-scale inputs.

### Update Neural Network

A minimal feedforward network processes the perception vector:

```mermaid
graph LR
    Input["Perception<br/>(C×3 features)"]
    Hidden["Hidden Layer<br/>(64-128 units)<br/>ReLU activation"]
    Output["Output Layer<br/>(C channels)<br/>No activation"]
    Alpha["Alpha Channel<br/>controls update magnitude"]
    
    Input --> Hidden
    Hidden --> Output
    Output --> Alpha
```

The output represents a state delta (change), not the new state directly. The alpha channel (typically the last channel) controls update magnitude, enabling stochastic cellular automata behavior where cells don't all update simultaneously.

Sources: Growing CA architecture ([6.1](#6.1)), Texture CA implementation ([6.2](#6.2))

### State Update Rule

The basic update equation:

```
perception = perceive(state)
delta = update_network(perception)
stochastic_mask = (random() < alive_threshold)
new_state = state + delta * stochastic_mask
```

The stochastic mask prevents all cells from updating simultaneously, creating more natural emergent patterns and allowing the CA to "rest" in stable configurations.

Sources: NCA update mechanisms from Growing CA and Texture CA systems

## JAX Implementation

The JAX version of μNCA leverages JAX's functional programming model and JIT compilation for performance:

```mermaid
graph TD
    JaxState["jax.numpy array<br/>(batch, H, W, C)"]
    JitPerceive["jax.jit decorated<br/>perceive_fn"]
    HaikuNet["hk.Module<br/>MLP network"]
    VmapUpdate["jax.vmap<br/>batched updates"]
    OptaxStep["optax optimizer<br/>gradient updates"]
    
    JaxState --> JitPerceive
    JitPerceive --> HaikuNet
    HaikuNet --> VmapUpdate
    VmapUpdate --> JaxState
    JaxState --> OptaxStep
```

**JAX-specific features:**
- **JIT compilation**: Perception and update functions compiled for speed
- **vmap**: Automatic batching across multiple CA instances
- **Functional transforms**: Easy to compose with `jax.grad` for custom training loops
- **Haiku**: Lightweight neural network library for defining the update network
- **Optax**: Gradient-based optimizers for training

**Typical structure:**
1. Define perception as a pure function operating on JAX arrays
2. Define update network as `hk.Module` subclass
3. Transform with `hk.transform` to separate parameters from function
4. JIT-compile the forward pass for performance
5. Use `jax.vmap` for efficient batch processing
6. Train with `optax` optimizers

The JAX implementation demonstrates the same functional programming patterns used in the Biomaker CA system ([2](#2)) and shares performance optimization strategies ([8.1](#8.1)).

Sources: Technology stack (Diagram 3), JAX usage patterns in Biomaker CA

## PyTorch Implementation

The PyTorch version uses standard `nn.Module` patterns familiar to PyTorch users:

```mermaid
graph TD
    TorchState["torch.Tensor<br/>(batch, C, H, W)"]
    Conv2d["nn.Conv2d<br/>perception filters"]
    Sequential["nn.Sequential<br/>MLP layers"]
    Forward["forward() method<br/>single CA step"]
    Optim["torch.optim<br/>Adam/SGD"]
    
    TorchState --> Conv2d
    Conv2d --> Sequential
    Sequential --> Forward
    Forward --> TorchState
    TorchState --> Optim
```

**PyTorch-specific features:**
- **nn.Module**: Standard PyTorch class-based structure
- **Conv2d**: Perception implemented as convolutions (fixed or learnable)
- **Autograd**: Automatic differentiation for training
- **Device flexibility**: Easy CPU/GPU switching with `.to(device)`
- **torch.optim**: Standard optimizers (Adam, SGD, etc.)

**Typical structure:**
1. Define `CAModel` as `nn.Module` subclass
2. Implement `perceive()` method using Conv2d layers
3. Implement `forward()` for a single CA step
4. Standard PyTorch training loop with optimizer
5. Use `.train()` and `.eval()` modes

The PyTorch implementation demonstrates similar patterns to the Texture CA system ([6.2](#6.2)) but without VGG-based perceptual losses or Sliced Optimal Transport.

Sources: Technology stack (Diagram 3), PyTorch patterns from Texture CA

## Framework Comparison

| Aspect | JAX Implementation | PyTorch Implementation |
|--------|-------------------|------------------------|
| **Neural Network** | Haiku `hk.Module` | `nn.Module` |
| **Perception** | Functional `jax.scipy.signal` | `nn.Conv2d` layers |
| **Compilation** | `@jax.jit` decorators | TorchScript (optional) |
| **Batching** | `jax.vmap` | Native batch dimension |
| **Training** | Optax optimizers | `torch.optim` |
| **State Management** | Pure functions, explicit params | Object state, implicit params |
| **Best For** | Functional style, research | Object-oriented, rapid prototyping |
| **Performance** | High (compiled) | Good (eager execution) |

Both implementations produce equivalent CA behavior but demonstrate idiomatic patterns for their respective frameworks. The choice depends on user familiarity and integration needs with other systems in the repository.

Sources: Technology stack comparison (Diagram 3)

## Minimal vs. Full NCA Systems

The μNCA implementations omit several features present in production NCA systems:

### Feature Comparison Table

| Feature | μNCA | Growing CA (6.1) | Texture CA (6.2) | MNIST CA (6.3) |
|---------|------|------------------|------------------|----------------|
| **SamplePool** | ✗ | ✓ | ✓ | ✓ |
| **Damage/Regeneration** | ✗ | ✓ | ✗ | ✓ |
| **Loss Function** | Simple L2 | L2 with overflow | VGG + Sliced OT | Cross-entropy |
| **Web Export** | ✗ | TensorFlow.js | WebGL | TensorFlow.js |
| **Training Pools** | ✗ | Growing/Persistent | Style matching | Mutation pools |
| **Target Type** | Static image | Static pattern | Texture reference | Digit classification |
| **Code Complexity** | ~100-200 lines | ~500+ lines | ~800+ lines | ~600+ lines |

### Features in Full Systems (Not in μNCA)

**SamplePool**: Maintains a pool of CA states at different stages of development for curriculum learning. μNCA trains on a single trajectory from seed to target.

**Persistence/Damage**: Tests whether CA can maintain patterns under perturbation or regenerate after damage. μNCA focuses only on growing patterns from scratch.

**Advanced Losses**: Full systems use perceptual losses (VGG features), optimal transport, or task-specific losses (classification). μNCA uses simple pixel-wise L2 distance.

**Deployment Pipelines**: Full systems include export to TensorFlow.js or WebGL for interactive demos. μNCA is Python-only.

**Training Strategies**: Full systems implement sophisticated training schedules, pool management, and multi-objective optimization. μNCA uses basic gradient descent.

Sources: Growing CA ([6.1](#6.1)), Texture CA ([6.2](#6.2)), MNIST CA ([6.3](#6.3))

### When to Use μNCA

**Use μNCA when:**
- Learning NCA fundamentals and core mechanics
- Prototyping new CA architectures or update rules
- Testing perception mechanisms or network structures
- Building custom training loops for research
- Teaching or educational purposes
- Need minimal dependencies and quick iteration

**Use full NCA systems when:**
- Production deployments or public demos
- Advanced training strategies (pools, curriculum)
- Web-based demonstrations needed
- Research publications requiring standard benchmarks
- Complex loss functions (perceptual, task-specific)
- Robustness testing (damage, persistence)

Sources: Purpose statements from sections 6.1-6.4

## Integration with Repository Systems

```mermaid
graph TB
    subgraph "μNCA Role"
        MUNCA_JAX["μNCA JAX<br/>jax + haiku<br/>minimal_nca_jax"]
        MUNCA_PT["μNCA PyTorch<br/>torch + nn.Module<br/>minimal_nca_pytorch"]
    end
    
    subgraph "Full NCA Systems"
        GROWING["Growing CA<br/>growing_ca.ipynb<br/>Pattern self-assembly"]
        TEXTURE["Texture CA<br/>texture_nca_pytorch.ipynb<br/>Style transfer"]
        MNIST["MNIST CA<br/>mnist_ca.ipynb<br/>Classification"]
    end
    
    subgraph "Related Systems"
        BIOMAKER["Biomaker CA<br/>step_maker.py<br/>agent_logic.py"]
    end
    
    MUNCA_JAX -.->|"JAX patterns"| BIOMAKER
    MUNCA_JAX -.->|"Simplified"| GROWING
    MUNCA_PT -.->|"Core CA"| TEXTURE
    MUNCA_PT -.->|"Minimal version"| MNIST
    
    GROWING -->|"Adds pools"| MUNCA_JAX
    TEXTURE -->|"Adds VGG"| MUNCA_PT
    MNIST -->|"Adds classification"| MUNCA_PT
```

The μNCA implementations serve as:

1. **Educational bridges** between NCA theory and implementation
2. **Starting templates** for custom NCA research projects
3. **Framework examples** showing idiomatic JAX and PyTorch patterns
4. **Minimal references** demonstrating core CA mechanics without distractions
5. **Performance baselines** for comparing optimization strategies

Sources: Repository architecture (Diagram 1), cross-system relationships (Diagram 3)

## Typical Workflow

### Training a Minimal NCA

```mermaid
graph LR
    Init["Initialize<br/>random weights<br/>small network"]
    Target["Load target<br/>image or pattern<br/>resize to CA grid"]
    Seed["Create seed<br/>single pixel<br/>or small shape"]
    Step["Run CA steps<br/>N iterations<br/>perceive + update"]
    Loss["Compute loss<br/>L2 distance<br/>state vs target"]
    Grad["Backpropagate<br/>through time<br/>gradient computation"]
    Update["Update weights<br/>optimizer.step()<br/>Adam/SGD"]
    
    Init --> Seed
    Target --> Loss
    Seed --> Step
    Step --> Loss
    Loss --> Grad
    Grad --> Update
    Update --> Step
```

**Training loop pseudocode:**
```
for iteration in range(num_iterations):
    state = seed_state  # Reset to seed
    for step in range(num_ca_steps):
        state = ca_model.forward(state)
    loss = L2_distance(state, target)
    loss.backward()
    optimizer.step()
```

### Inference (Pattern Generation)

```mermaid
graph LR
    Seed["Seed state<br/>small initial<br/>pattern"]
    Step["Apply update rule<br/>perceive + network<br/>+ state delta"]
    Check{"Reached<br/>step limit?"}
    Stable{"Pattern<br/>stable?"}
    Render["Render<br/>final pattern<br/>or video"]
    
    Seed --> Step
    Step --> Check
    Check -->|"No"| Stable
    Stable -->|"Not stable"| Step
    Stable -->|"Stable"| Render
    Check -->|"Yes"| Render
```

Sources: Training workflows from Growing CA and Texture CA

## Code Structure Pattern

Both JAX and PyTorch implementations follow a similar high-level structure:

```mermaid
graph TD
    Model["Model Definition<br/>CAModel class or<br/>hk.transform function"]
    Perceive["Perception Function<br/>Sobel filters<br/>Conv2d or scipy"]
    Update["Update Network<br/>MLP 1-2 layers<br/>outputs state delta"]
    Train["Training Loop<br/>seed → steps → loss<br/>backprop → update"]
    Vis["Visualization<br/>render CA states<br/>as images/video"]
    Main["Main Script<br/>config + train + eval<br/>orchestration"]
    
    Perceive --> Model
    Update --> Model
    Model --> Train
    Model --> Vis
    Train --> Main
    Vis --> Main
```

**Typical file structure:**

**JAX version:**
- Model definition using Haiku
- Pure functional perception
- JIT-compiled update loop
- Optax optimizer setup
- Training loop with `fori_loop` or Python loop
- Visualization utilities

**PyTorch version:**
- `CAModel(nn.Module)` class
- `perceive()` method with Conv2d
- `forward()` method for single step
- Training loop with `torch.optim`
- Visualization with matplotlib or mediapy

Sources: JAX patterns ([8.1](#8.1)), typical NCA structure from full systems

## Performance Characteristics

### Execution Performance

| Metric | JAX Version | PyTorch Version |
|--------|-------------|-----------------|
| **First Run** | Slow (JIT compilation) | Fast (eager execution) |
| **Subsequent Runs** | Very fast (compiled) | Good (optimized) |
| **Memory Usage** | Lower (functional, immutable) | Higher (computation graph) |
| **Batch Processing** | Excellent (vmap) | Good (native batching) |
| **Development Speed** | Slower (functional style) | Faster (imperative style) |

### Training Performance

| Aspect | JAX | PyTorch |
|--------|-----|---------|
| **Gradient Computation** | jax.grad (functional) | autograd (graph-based) |
| **Optimizer Speed** | Fast (JIT-compiled) | Fast (native) |
| **Memory Efficiency** | Better (can use scan/checkpoint) | Good |
| **Debugging** | Harder (functional transforms) | Easier (imperative) |

**Recommendations:**
- Use JAX for long training runs where compilation overhead amortizes
- Use PyTorch for rapid prototyping and debugging
- Use JAX when integrating with Biomaker CA ([2](#2))
- Use PyTorch when building on Texture CA ([6.2](#6.2))

Sources: JAX performance patterns ([8.1](#8.1)), framework comparison

## Extension Points

The minimal implementations can be extended with various enhancements:

### Enhanced Perception

**Additional filters:**
- Laplacian filters for edge detection
- Gaussian blur for smoothing
- Distance fields for spatial awareness
- Gradient angles for directional information
- Custom learnable convolution kernels

**Multi-scale perception:**
- Pyramid of perception at different scales
- Dilated convolutions for larger receptive fields
- Attention-based perception weighting

### Advanced Update Rules

**Network architectures:**
- Deeper networks (3-4 layers) for complex patterns
- Residual connections for training stability
- Attention mechanisms for long-range interactions
- Gated updates (similar to GRU/LSTM)

**Conditional updates:**
- Cell type-specific networks
- Age-dependent behavior
- Resource-dependent activation

### Training Enhancements

**Loss functions:**
- Perceptual losses (VGG features) like Texture CA ([6.2](#6.2))
- Adversarial losses (GAN-based)
- Diversity-promoting losses
- Multi-objective optimization

**Training strategies:**
- Curriculum learning (growing complexity)
- Pool-based training like Growing CA ([6.1](#6.1))
- Meta-learning for quick adaptation
- Self-supervised objectives

**Robustness:**
- Damage injection during training
- Noise augmentation
- Perturbation testing like MNIST CA ([6.3](#6.3))

Sources: Full NCA systems ([6.1](#6.1)-[6.3](#6.3))

## Relationship to Other Systems

μNCA provides the conceptual foundation for CA-based systems throughout the repository:

```mermaid
graph TB
    MUNCA["μNCA<br/>Core CA mechanics<br/>perceive-update loop"]
    
    MUNCA --> NCA_FAMILY["Neural CA Family"]
    MUNCA -.-> BIOMAKER["Biomaker CA"]
    
    NCA_FAMILY --> GROW["Growing CA<br/>+ SamplePool<br/>+ persistence"]
    NCA_FAMILY --> TEX["Texture CA<br/>+ VGG loss<br/>+ Sliced OT"]
    NCA_FAMILY --> MNIST["MNIST CA<br/>+ classification<br/>+ mutation pools"]
    
    BIOMAKER -.-> AGENT["Agent Logic<br/>Similar: perception<br/>→ network → action"]
    BIOMAKER -.-> ENV["Environment<br/>Grid-based states<br/>local updates"]
```

### Shared Concepts Across Systems

**Perception → Network → Update pattern:**
- **μNCA**: Perception of neighborhood → MLP → state delta
- **Growing CA**: Same + pool management
- **Biomaker Agent**: Perception of env → MLP → action probabilities
- **MNIST CA**: Perception → MLP → classification + state delta

**Grid-based computation:**
- **μNCA**: 2D grid of cell states
- **Biomaker Environment**: 2D grid of material types and states
- **Neural CA**: 2D/3D grids with channel dimensions

**Local update rules:**
- **μNCA**: Each cell updates based on local neighborhood
- **Biomaker**: Agents act based on local perception
- **Neural CA**: Stochastic local updates

Sources: System architecture diagrams (Diagrams 1-2), Biomaker CA ([2](#2))

## Getting Started

### Prerequisites

**For JAX version:**
```
jax
jaxlib
dm-haiku
optax
numpy
matplotlib
```

**For PyTorch version:**
```
torch
torchvision
numpy
matplotlib
```

**Shared utilities:**
```
mediapy  # For video generation (optional)
PIL/pillow  # For image loading
```

### Running JAX μNCA

**Typical usage pattern:**
1. Install JAX and Haiku dependencies
2. Load or create target pattern (e.g., simple image)
3. Initialize CA model with random Haiku parameters
4. Define training loop with Optax optimizer
5. Run training for 100-1000 iterations
6. Visualize evolved patterns with matplotlib or mediapy

**Expected outputs:**
- Trained CA parameters (serializable with pickle/numpy)
- Generated patterns matching target
- Optional: training videos showing growth process

### Running PyTorch μNCA

**Typical usage pattern:**
1. Install PyTorch
2. Define `CAModel(nn.Module)` class
3. Create optimizer (typically Adam) and loss function (L2)
4. Load target image and create seed state
5. Train on target for several hundred iterations
6. Generate animations of pattern growth

**Expected outputs:**
- Saved model checkpoint (`.pt` file)
- Final generated patterns
- Training loss curves
- Optional: video of CA evolution

### Basic Customization

**Adjust channel count:**
- Increase from 16 to 32-64 channels for complex patterns
- Reduce to 4-8 channels for simple demonstrations

**Modify perception:**
- Add more Sobel-like filters
- Change kernel sizes (3x3 to 5x5)
- Add learnable perception weights

**Change network architecture:**
- Increase hidden layer size (128 → 256)
- Add second hidden layer
- Experiment with activations (ReLU → ELU/GELU)

**Implement custom loss:**
- Multi-scale L2 loss
- Edge-aware losses
- Style transfer losses (similar to Texture CA)

Sources: NCA training patterns from full systems, JAX and PyTorch best practices

## Minimal Example Walkthrough

### Core Update Loop (Framework-Agnostic)

The fundamental NCA update can be expressed as:

```
def nca_step(state, update_fn):
    """Single NCA step.
    
    Args:
        state: (H, W, C) array of cell states
        update_fn: neural network function
    
    Returns:
        new_state: updated cell states
    """
    # 1. Perceive: extract spatial features
    identity = state
    sobel_x = convolve(state, sobel_x_kernel)
    sobel_y = convolve(state, sobel_y_kernel)
    perception = concatenate([identity, sobel_x, sobel_y])
    
    # 2. Update: apply neural network
    delta = update_fn(perception)
    
    # 3. Apply: add delta to state
    # Optional: stochastic updates based on alpha channel
    alpha = delta[..., -1]
    stochastic_mask = (random() < alpha)
    new_state = state + delta * stochastic_mask
    
    return new_state
```

### Training Loop Pattern

```
def train_nca(model, target, num_iters=1000, num_steps=64):
    """Train NCA to reproduce target pattern.
    
    Args:
        model: NCA model (JAX or PyTorch)
        target: target image to match
        num_iters: training iterations
        num_steps: CA steps per training iteration
    """
    optimizer = create_optimizer(model.parameters())
    
    for iter in range(num_iters):
        # Start from seed
        state = create_seed()
        
        # Run CA forward
        for step in range(num_steps):
            state = model.step(state)
        
        # Compute loss and update
        loss = L2_distance(state, target)
        gradients = compute_gradients(loss)
        optimizer.apply_gradients(gradients)
        
        if iter % 100 == 0:
            print(f"Iter {iter}, Loss: {loss}")
```

This pattern applies to both JAX and PyTorch implementations with framework-specific syntax for gradients and optimization.

Sources: NCA training patterns, comparison with full systems

---

## Summary

μNCA provides **minimal, educational implementations** of Neural Cellular Automata in both JAX and PyTorch. These implementations:

- **Strip away complexity** to focus on core CA mechanics
- **Demonstrate framework patterns** (functional JAX vs. object-oriented PyTorch)
- **Serve as starting points** for custom NCA research
- **Bridge to full systems** like Growing CA, Texture CA, and MNIST CA
- **Share concepts** with the Biomaker CA agent architecture

Use μNCA for **learning, prototyping, and teaching**. Graduate to full NCA systems ([6.1](#6.1)-[6.3](#6.3)) when you need advanced training strategies, deployment pipelines, or specialized loss functions.

Sources: Overall repository architecture (Diagrams 1-6), Neural CA system comparisons (sections 6.1-6.4)

---

# Page: Transformer In-Context Learning Research

# Transformer In-Context Learning Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [transformers_learn_icl_by_gd/README.md](transformers_learn_icl_by_gd/README.md)
- [transformers_learn_icl_by_gd/constructed_token_setup.ipynb](transformers_learn_icl_by_gd/constructed_token_setup.ipynb)
- [transformers_learn_icl_by_gd/non_linear_regression.ipynb](transformers_learn_icl_by_gd/non_linear_regression.ipynb)
- [transformers_learn_icl_by_gd/normal_token_construct.ipynb](transformers_learn_icl_by_gd/normal_token_construct.ipynb)

</details>



## Purpose and Scope

This system implements experiments to investigate whether transformers perform in-context learning (ICL) by implicitly implementing gradient descent. The research demonstrates that trained transformers can learn to mimic gradient descent updates through their self-attention mechanisms, enabling them to solve regression tasks in-context without explicit weight updates.

This is an independent research system within the repository. For information about other neural network systems, see [Neural Cellular Automata Systems](#6). For the main self-organizing biological agents system, see [Biomaker CA System](#2).

**Sources:** [transformers_learn_icl_by_gd/README.md:1-14]()

## Research Hypothesis

The central hypothesis is that transformers performing in-context learning internally implement gradient descent-like algorithms. When given example input-output pairs as context tokens, the transformer's self-attention layers compute updates that are mathematically equivalent to gradient descent steps on a linear regression objective.

### Key Research Questions

| Question | Approach | Notebook |
|----------|----------|----------|
| Can transformers implement gradient descent with concatenated tokens? | Train transformers where tokens combine (x_i, y_i) | `constructed_token_setup.ipynb` |
| Do standard token sequences require copying before gradient descent? | Train with interleaved tokens e_{2i}=x_i, e_{2i+1}=y_i | `normal_token_construct.ipynb` |
| Can transformers learn non-linear in-context mappings? | Test on sine wave regression tasks | `non_linear_regression.ipynb` |

**Sources:** [transformers_learn_icl_by_gd/README.md:1-14](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:8-11]()

## System Architecture

```mermaid
graph TB
    subgraph "Data Generation"
        DATA_CREATOR["create_reg_data_classic_token<br/>create_reg_data_sin"]
        WEIGHTS_GD["create_weights<br/>Construct GD baseline"]
    end
    
    subgraph "Model Components"
        TRANSFORMER["Transformer<br/>src.transformer.Transformer"]
        CONFIG["Configuration<br/>config dict"]
        HAIKU["Haiku Neural Network<br/>dm-haiku"]
    end
    
    subgraph "Training Pipeline"
        INIT["init()<br/>Initialize optimizer and state"]
        UPDATE["update()<br/>Training step"]
        PREDICT_TEST["predict_test.apply<br/>Evaluation"]
    end
    
    subgraph "Analysis Functions"
        ANALYSE["analyse()<br/>Gradient alignment"]
        ANALYSE_COPY["analyse_copy()<br/>Token copying behavior"]
        OOD["ood() / ood_other_d()<br/>Out-of-distribution tests"]
        NOISY["noisy_data_ana()<br/>Robustness tests"]
        PREDICT_ATTN["predict_attn.apply<br/>Attention visualization"]
    end
    
    DATA_CREATOR --> INIT
    CONFIG --> TRANSFORMER
    TRANSFORMER --> INIT
    HAIKU --> TRANSFORMER
    
    INIT --> UPDATE
    UPDATE --> PREDICT_TEST
    
    PREDICT_TEST --> ANALYSE
    PREDICT_TEST --> ANALYSE_COPY
    PREDICT_TEST --> OOD
    PREDICT_TEST --> NOISY
    PREDICT_TEST --> PREDICT_ATTN
    
    WEIGHTS_GD --> ANALYSE
```

**System Architecture Diagram**

The system consists of three main layers: data generation creates linear/non-linear regression tasks, model components define the transformer architecture, and analysis functions compare transformer behavior against explicit gradient descent.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:69-76](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:69-76]()

## Token Construction Strategies

The system supports two fundamentally different token construction approaches, each requiring different transformer architectures to succeed.

### Concatenated Token Construction

In this approach, each token embeds both input and output: `e_i = (x_i, y_i)`.

**Configuration:**
- Set `config.classic_token_const = False` (default)
- Use `create_reg_data()` for data generation
- Enables single-layer transformers to perform gradient descent directly

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:8-11](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:160-164]()

### Interleaved Token Construction

Standard approach where inputs and outputs alternate: `e_{2i} = x_i, e_{2i+1} = y_i`.

**Configuration:**
- Set `config.classic_token_const = True`
- Use `create_reg_data_classic_token()` for data generation
- Requires first layer to copy neighboring tokens before gradient descent can occur
- Often uses `config.first_layer_sm = True` to enable softmax attention in first layer for copying

**Sources:** [transformers_learn_icl_by_gd/normal_token_construct.ipynb:8-11](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:130]()

## Core Configuration System

```mermaid
graph LR
    subgraph "Architecture Settings"
        NUM_LAYERS["config.num_layers<br/>Transformer depth"]
        NUM_HEADS["config.num_heads<br/>Attention heads"]
        KEY_SIZE["config.key_size<br/>Token dimension"]
        DEQ["config.deq<br/>Recurrent layer sharing"]
    end
    
    subgraph "Attention Settings"
        SOFTMAX["config.use_softmax<br/>Softmax attention"]
        FIRST_SM["config.first_layer_sm<br/>Softmax in layer 1 only"]
        LAYER_NORM["config.layer_norm<br/>Layer normalization"]
    end
    
    subgraph "Training Settings"
        LR["config.lr<br/>Learning rate"]
        BS["config.bs<br/>Batch size"]
        STEPS["config.training_steps<br/>Training iterations"]
        ADAM["config.adam<br/>Use Adam optimizer"]
    end
    
    subgraph "Task Settings"
        INPUT_SIZE["config.input_size<br/>Input dimensionality"]
        DATASET_SIZE["config.dataset_size<br/>Context examples"]
        INPUT_RANGE["config.input_range<br/>Data distribution scale"]
    end
    
    subgraph "Analysis Settings"
        ANALYSE_FLAG["config.analyse<br/>Enable gradient analysis"]
        PRE_TRAIN_GD["config.pre_train_gd<br/>Optimize GD baseline"]
        GD_DEQ["config.gd_deq<br/>Recurrent GD"]
    end
```

**Configuration System Diagram**

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:104-183](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:86-149]()

## Training and Evaluation Pipeline

The training pipeline alternates between supervised training on regression tasks and analysis of gradient alignment.

```mermaid
graph TD
    INIT["init()<br/>Initialize optimizer, train_state, rng"]
    
    CREATE_GD["create_weights()<br/>Construct GD baseline"]
    SCAN_LRS["scan_lrs()<br/>Find optimal GD learning rate"]
    PRE_TRAIN["pre_train_gd_hps()<br/>Optimize GD whitening/lr"]
    
    TRAINING_LOOP["Training Loop<br/>(config.training_steps iterations)"]
    
    GEN_DATA["data_creator()<br/>Generate batch"]
    UPDATE_STEP["update(train_state, data)<br/>Gradient descent step"]
    
    EVAL_EVERY["Every 100-1000 steps"]
    PREDICT["predict_test.apply()<br/>Compute loss on eval set"]
    
    ALIGNMENT["analyse()<br/>cos_sim, w_norm, p_norm"]
    OOD_TESTS["ood() / ood_other_d()<br/>Test on larger inputs/targets"]
    NOISY_TESTS["noisy_data_ana()<br/>Test with noisy data"]
    INTERPOLATE["interpolate_weights()<br/>Blend TF and GD weights"]
    
    INIT --> CREATE_GD
    CREATE_GD --> SCAN_LRS
    SCAN_LRS --> PRE_TRAIN
    PRE_TRAIN --> TRAINING_LOOP
    
    TRAINING_LOOP --> GEN_DATA
    GEN_DATA --> UPDATE_STEP
    UPDATE_STEP --> EVAL_EVERY
    
    EVAL_EVERY --> PREDICT
    PREDICT --> ALIGNMENT
    PREDICT --> OOD_TESTS
    PREDICT --> NOISY_TESTS
    PREDICT --> INTERPOLATE
    
    ALIGNMENT --> TRAINING_LOOP
    OOD_TESTS --> TRAINING_LOOP
    NOISY_TESTS --> TRAINING_LOOP
    INTERPOLATE --> TRAINING_LOOP
```

**Training Pipeline Diagram**

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:545-703](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:476-543]()

### Key Training Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `init()` | Initialize optimizer, training state, and RNG | src/train.py |
| `update(train_state, data, optimiser)` | Perform single training step | src/train.py |
| `predict_test.apply(params, rng, data, is_gd)` | Evaluate loss on test data | src/train.py |
| `scan_lrs(eval_rng, lin_diag, bs)` | Find optimal learning rate for GD baseline | src/train.py |
| `pre_train_gd_hps(rng, params)` | Optimize GD hyperparameters (whitening, lr) | src/train.py |

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:545-703]()

## Gradient Descent Baseline Construction

A critical component is constructing an explicit gradient descent baseline to compare against transformer behavior.

### Baseline Creation

The `create_weights()` function constructs transformer parameters that explicitly implement gradient descent:

```python
params_gd = create_weights(
    config.input_size,      # Input dimensionality
    1,                       # Output dimensionality  
    config.dataset_size,    # Number of context examples
    lr_min,                 # Learning rate for GD
    initial_weights,        # Initial predictor weights
    lin_diag=False,         # Use full matrices vs diagonal
    gd_deq=config.gd_deq,  # Recurrent (weight-tied) GD
    num_layers=config.num_layers,
    input_mlp_rnd=rng,      # For input projection
    in_proj=config.in_proj  # Use input projection
)
```

### Two-Stage Optimization (GD++)

For multi-layer transformers, a two-stage process creates an improved baseline:

1. **Stage 1:** Find optimal learning rate via `scan_lrs()`
2. **Stage 2:** Pre-train GD to optimize whitening and learning rate via `pre_train_gd_hps()`

This "GD++" baseline provides tighter alignment with learned transformers.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:556-577](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:486-494]()

## Alignment Analysis Metrics

The system measures how closely transformer updates match gradient descent using three complementary metrics:

### Cosine Similarity

Measures angular alignment between transformer gradients and GD gradients:

```
cos_sim = <∇TF, ∇GD> / (||∇TF|| × ||∇GD||)
```

Values near 1 indicate the transformer computes gradients parallel to true gradient descent.

### Gradient Norm Difference

L2 distance between transformer-computed gradients and GD gradients:

```
w_norm = ||∇TF - ∇GD||₂
```

Low values indicate gradient magnitudes match.

### Prediction Difference

L2 distance between transformer predictions and GD predictions:

```
p_norm = ||y_TF - y_GD||₂
```

Measures end-to-end functional equivalence.

**Analysis Function:**
```python
cos_sim, w_norm, p_norm = analyse(eval_data, train_state, eval_rng, params_gd)
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:619-639](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:527-539]()

## Out-of-Distribution Testing

The system rigorously tests whether learned ICL behavior generalizes beyond training distribution.

```mermaid
graph LR
    subgraph "Input Scale Tests"
        IR_IN["Input range test<br/>x ~ U(-α, α)"]
        IR_OUT["Input multiplier test<br/>αx"]
    end
    
    subgraph "Target Scale Tests"
        WS_IN["Weight scale test<br/>W ~ N(0, αI)"]
        WS_OUT["Weight multiplier test<br/>αW"]
    end
    
    subgraph "Functions"
        OOD_FUNC["ood(train_state, rng, params, steps)<br/>Test on same distribution"]
        OOD_OTHER["ood_other_d(train_state, rng, params)<br/>Test on scaled data"]
    end
    
    IR_IN --> OOD_FUNC
    IR_OUT --> OOD_OTHER
    WS_IN --> OOD_FUNC
    WS_OUT --> OOD_OTHER
```

**Out-of-Distribution Test Types**

### Test Functions

**`ood(train_state, eval_rng, params, steps)`**
- Tests on input ranges α ∈ [0.5, 2.0] where x ~ U(-α, α)
- Tests on weight scales α ∈ [0.5, 5.0] where W ~ N(0, αI)
- Returns: `(ir_t, ws_t, ir_gd, ws_gd, losses)`

**`ood_other_d(train_state, eval_rng, params)`**
- Tests on input multipliers α ∈ [0.5, 5.0] where inputs are αx
- Tests on weight multipliers α ∈ [0.5, 5.0] where weights are αW  
- Returns: `(ir_t_ood, ws_t_ood, ir_gd_ood, ws_gd_ood, losses)`

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:647-689](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:833-975]()

## Noisy Data Robustness

Tests transformer and GD baseline robustness to noisy training examples:

```python
losses_noisy, losses_gd_noisy = noisy_data_ana(train_state, eval_rng, params_gd)
```

Progressively adds noisy samples (from 0 to `config.dataset_size`) and measures loss degradation.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:691-703]()

## Weight Interpolation

For single-head, recurrent transformers without softmax, the system can interpolate between learned transformer weights and constructed GD weights:

```python
losses_int, inter_params = interpolate_weights(train_state, params_gd_trained)
```

This interpolation is possible because both models exist in equivalent function spaces when properly parameterized. The interpolated model often achieves intermediate performance between pure transformer and pure GD.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:481-534](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:613]()

## Non-Linear Regression Experiments

The `non_linear_regression.ipynb` notebook extends the framework to test whether transformers can learn non-linear in-context mappings.

### Sine Wave Task

**Data Generation:**
```python
data_creator = vmap(create_reg_data_sin,
                    in_axes=(0, None, None, None, None, None),
                    out_axes=0)
```

Generates sine wave regression tasks: `y = sin(x + phase) × amplitude`

### Architecture Modifications

- Uses MLP input projection: `config.input_mlp = True`
- Higher dimensional embeddings: `config.input_mlp_out_dim = 40`
- Embedding projection: `config.in_proj = True`, `config.emb_size = 40`

### Visualization

```python
preds, eval_data = test_sin(params_c, rng, True)
preds_tr, eval_data = test_sin(save_train_params, rng, False)
sin_plot(preds, eval_data, other_preds=preds_tr)
```

Plots learned functions at each iteration step, showing progressive refinement from initialization through multiple gradient descent / attention layers.

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:8-11](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:128-149](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:579-586]()

## Token Copying Analysis

For standard (interleaved) token construction, the first transformer layer must copy neighboring tokens before subsequent layers can perform gradient descent.

### Copying Metrics

```python
own, own_one, other = analyse_copy(eval_data, train_state, eval_rng)
```

Computes three partial derivative norms:

| Metric | Meaning | Desired Value |
|--------|---------|---------------|
| `own` | ∂t(e_j) / ∂e_j | Low (minimal self-dependence) |
| `own_one` | ∂t(e_j) / ∂e_{j+1} | High (copy from neighbor) |
| `other` | ∂t(e_j) / ∂e_{k≠j,j+1} | Low (ignore other tokens) |

For successful copying, `own_one >> own` and `own_one >> other`.

**Sources:** [transformers_learn_icl_by_gd/normal_token_construct.ipynb:8-11](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:476]()

## Attention Visualization

The system provides extensive attention visualization capabilities to understand learned mechanisms.

### Attention Matrices

```python
attn = predict_attn.apply(train_state.params, eval_rng, eval_data[0], False)
```

Returns attention activations `K^T Q` for each layer and head before softmax (if used).

### Single Task Attention

Visualizes attention pattern for individual regression tasks:
- X-axis: Key tokens (1 to dataset_size+1)
- Y-axis: Query tokens (1 to dataset_size+1)  
- Color: Attention activation strength

### Task-Averaged Attention

Averages attention patterns across multiple tasks to reveal general learned structures:
```python
mean = jnp.mean(attn[layer_idx][:, head_idx, :, :], axis=0)
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:987-1030](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:536-579]()

## Weight Matrix Visualization

Visualizes effective weight transformations in each attention head:

```python
# For each layer and head, compute:
KQ = W_K^T @ W_Q  # Key-Query product
LV = W_V @ W_P    # Value-Projection product
```

These products reveal:
- **KQ matrix:** Which tokens attend to which (before softmax)
- **LV matrix:** How values are transformed and combined

For gradient descent-like behavior:
- KQ should show causal (lower-triangular) structure
- LV should approximate gradient update operators

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:1067-1114](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:632-675]()

## Recurrent Transformers

The system supports recurrent transformers that share weights across layers via `config.deq = True`.

### Deep Equilibrium (DEQ) Mode

When `config.deq = True`:
- Same attention layer applied multiple times
- `config.num_layers` controls iteration count
- `config.dampening` controls step size scaling

### Iterative Refinement

For recurrent single-layer transformers, you can visualize iterative refinement:

```python
config.num_layers = 50  # Many iterations
config.dampening = 0.75  # Step size dampening
losses_tr = predict_test.apply(train_state.params, eval_rng, eval_data, False)
```

Each iteration should progressively reduce loss, mimicking gradient descent iterations.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:770-822](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:109-119]()

## Linear Regression Ground Truth

The notebooks include standalone linear regression code to validate the gradient descent baseline:

```python
def forward(W, X, Y, X_test, Y_test, lr=1., wd=0.0):
    def update_step(carry, i):
        (W, X, Y, lr, wd) = carry
        P = jnp.einsum("...oj,...ij->...io", W, X)
        delta_W = -lr * 1/X.shape[1] * (jnp.einsum("...ij,...ik->...jk", P-Y, X) - wd*W)
        return (W + delta_W, X, Y, lr, wd), (0.5*jnp.mean((Y-P)**2), ...)
    return jax.lax.scan(update_step, (W, X, Y, lr, wd), xs=None, length=num_iterations)
```

This explicit implementation serves as ground truth for validating that `create_weights()` correctly implements gradient descent.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:1152-1223]()

## Running Constructed Transformer Forward

The notebook can run the explicitly constructed GD-equivalent transformer forward to verify exact equivalence:

```python
# Construct GD weights
params_new = create_weights(input_size, output_size, 
                            number_of_datapoints, learning_rate, W_init, 
                            gd_deq=True)

# Create token context
query = jnp.concatenate([data[2], jnp.zeros_like(data[3])], axis=2)
context = jnp.concatenate([data[0], data[1]], axis=2)
all_data = jnp.concatenate([context, query], axis=1)

# Initialize query with initial prediction
inits = jnp.einsum("nkj,nij->nki", all_data[:, -1:, :-output_size], W_init)
all_data = all_data.at[:, -1:, -output_size:].set((-1)*inits)

# Run forward pass
preds = predict.apply(params_new, rng, all_data, True)
preds_stack = predict_stack.apply(params_new, rng, all_data, True)
```

The difference between `preds` and ground truth GD predictions should be numerically negligible.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:1234-1264]()

## Key Configuration Parameters

### Architecture Parameters

| Parameter | Type | Purpose | Default Values |
|-----------|------|---------|----------------|
| `num_layers` | int | Number of transformer layers | 1-3 |
| `num_heads` | int | Attention heads per layer | 1-2 |
| `key_size` | int | Token embedding dimension | 11-40 |
| `widening_factor` | int | MLP hidden layer expansion | 4 |
| `deq` | bool | Recurrent weight sharing | True/False |
| `gd_deq` | bool | Recurrent GD baseline | True/False |

### Attention Parameters

| Parameter | Type | Purpose | Default Values |
|-----------|------|---------|----------------|
| `use_softmax` | bool | Apply softmax to attention | True/False |
| `first_layer_sm` | bool | Softmax only in first layer | True/False |
| `layer_norm` | bool | Use layer normalization | False |
| `att_only_trans` | bool | Attention-only (no MLP) | True |
| `dampening` | float | Gradient step size scaling | 1.0 |

### Training Parameters

| Parameter | Type | Purpose | Default Values |
|-----------|------|---------|----------------|
| `training_steps` | int | Training iterations | 5000-50000 |
| `lr` | float | Learning rate | 0.0005-0.001 |
| `bs` | int | Batch size | 512-2048 |
| `adam` | bool | Use Adam optimizer | True |
| `grad_clip_value` | float | Gradient clipping threshold | 0.001-100 |
| `init_scale` | float | Weight initialization scale | 0.002/num_layers |

### Task Parameters

| Parameter | Type | Purpose | Default Values |
|-----------|------|---------|----------------|
| `dataset_size` | int | Context examples per task | 10 |
| `input_size` | int | Input dimensionality | 10-39 |
| `input_range` | float | Data distribution scale | 1-10 |
| `distract_size` | int | Number of distractor tokens | 0 |
| `non_linear_reg_task` | bool | Use non-linear regression | False |

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:104-183](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:86-149]()

## Typical Experimental Workflow

### 1. Concatenated Token Setup (Single Layer)

```python
# Configure for concatenated tokens
config.deq = True
config.gd_deq = True  
config.num_layers = 1
config.num_heads = 1
config.use_softmax = False

# Train transformer
optimiser, train_state, _, rng = init()
for step in range(config.training_steps):
    train_data = data_creator(...)
    train_state, metrics = update(train_state, train_data, optimiser)
    
    if step % 100 == 0:
        # Evaluate alignment with GD
        cos_sim, w_norm, p_norm = analyse(eval_data, train_state, eval_rng, params_gd)
```

### 2. Interleaved Token Setup (Multi-Layer)

```python
# Configure for standard tokens
config.classic_token_const = True
config.deq = False
config.num_layers = 2
config.first_layer_sm = True  # Softmax in first layer for copying
config.pos_enc = True
config.concat_pos_enc = True

# Train and analyze copying behavior
for step in range(config.training_steps):
    train_state, metrics = update(train_state, train_data, optimiser)
    
    if step % 500 == 0:
        own, own_one, other = analyse_copy(eval_data, train_state, eval_rng)
```

### 3. Non-Linear Regression

```python
# Configure for sine waves
config.non_linear_reg_task = True
config.input_mlp = True
config.input_mlp_out_dim = 40
config.in_proj = True
config.emb_size = 40

# Use sine wave data creator
data_creator = vmap(create_reg_data_sin, ...)

# Visualize learned functions
preds, eval_data = test_sin(params_trained, rng, False)
sin_plot(preds, eval_data)
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:545-703](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:450-488](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:476-586]()

## JAX Implementation Details

The system leverages JAX's functional programming model for efficient training and analysis.

### Vectorization with vmap

Data creators are vectorized to generate batches:

```python
data_creator = vmap(create_reg_data_classic_token,
                    in_axes=(0, None, None, None, None, None),
                    out_axes=0)
```

This maps the single-task data generator across batches with different random seeds.

### JIT Compilation

Key functions are JIT-compiled for performance:

```python
@partial(jax.jit, static_argnums=(1,2,3,4))
def create_lin_reg_data(rng: jnp.ndarray, i_size, o_size, c_size, input_scale):
    ...
```

### Haiku Transform

The transformer model is wrapped with Haiku's transform:

```python
import haiku as hk

def forward(data, is_training):
    transformer = Transformer(...)
    return transformer(data, is_training)

forward_fn = hk.transform(forward)
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:43-57](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:160-164](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:1162-1174]()

## Dependencies and Requirements

The system requires the following packages:

| Package | Purpose |
|---------|---------|
| `jax` | Array computing and automatic differentiation |
| `jaxlib` | JAX backend (CPU/GPU/TPU) |
| `dm-haiku` | Neural network library for JAX |
| `optax` | Gradient processing and optimization |
| `ml_collections` | Configuration management |
| `matplotlib` | Visualization |
| `numpy` | Numerical computing |
| `PIL` | Image processing for plots |

Installation commands are included in notebook cells:
```python
!pip install --quiet --upgrade jax jaxlib
!pip install --quiet -U dm-haiku optax ml_collections
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:22-57]()

## Visualization Utilities

### Loss Plotting

The `display_learning()` function provides comprehensive loss visualization:

```python
display_learning(
    train=loss_trans_list,      # Transformer training loss
    test=losses_gd_list,         # GD baseline loss
    gt=losses_gd_trained_list,   # Optimized GD baseline (GD++)
    inter=losses_int_list,       # Interpolated model loss
    second_axis=True,            # Use dual y-axes for alignment metrics
    title1="Trained TF",
    title2="GD", 
    title3="GD++",
    title4="Interpolated"
)
```

Supports:
- Multiple seeds with confidence bands
- Dual y-axis plots (loss + alignment)
- Log scale
- Custom markers and colors

### Sine Wave Plotting

```python
sin_plot(
    preds=gd_predictions,        # GD predictions at each step
    eval_data=test_data,         # Test data points
    other_preds=tf_predictions,  # Transformer predictions
    title="GD",
    title_other="Tr. TF"
)
```

Visualizes progressive function learning with increasing opacity per iteration.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:193-418](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:385-447]()

## Expected Results Summary

Based on the research paper and notebook configurations:

### Single-Layer Recurrent Transformer (Concatenated Tokens)

- **Cosine similarity:** Approaches 1.0 (near-perfect gradient alignment)
- **Loss:** Matches GD baseline closely (< 0.05 difference)
- **OOD behavior:** Maintains alignment on input scales α ∈ [0.5, 2.0]
- **Interpolation:** Smooth interpolation possible between TF and GD weights

### Multi-Layer Transformer (Interleaved Tokens)

- **First layer:** Learns to copy neighboring tokens (`own_one >> own, other`)
- **Subsequent layers:** Perform gradient descent on copied representations
- **Cosine similarity:** Requires GD++ baseline for good alignment (> 0.9)
- **Requires softmax:** First layer typically needs `first_layer_sm = True`

### Non-Linear Regression (Sine Waves)

- **MLP+Attention:** Can fit sine waves with phase/amplitude variation
- **Alignment:** Partial alignment with iterated gradient descent on MLP
- **Visualization:** Shows progressive function refinement across layers/iterations

**Sources:** [transformers_learn_icl_by_gd/README.md:1-14](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:715-758]()

---

# Page: Token Construction Experiments

# Token Construction Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [transformers_learn_icl_by_gd/README.md](transformers_learn_icl_by_gd/README.md)
- [transformers_learn_icl_by_gd/constructed_token_setup.ipynb](transformers_learn_icl_by_gd/constructed_token_setup.ipynb)
- [transformers_learn_icl_by_gd/non_linear_regression.ipynb](transformers_learn_icl_by_gd/non_linear_regression.ipynb)
- [transformers_learn_icl_by_gd/normal_token_construct.ipynb](transformers_learn_icl_by_gd/normal_token_construct.ipynb)

</details>



## Purpose and Scope

This document describes the token construction experiments in the Transformer In-Context Learning (ICL) research system. These experiments investigate how different tokenization strategies affect a transformer's ability to learn in-context by simulating gradient descent. The system compares two token construction approaches: **concatenated tokens** where input-output pairs are combined into single tokens ($e_i = (x_i, y_i)$), and **interleaved tokens** where inputs and outputs occupy separate tokens ($e_{2i} = x_i, e_{2i+1} = y_i$).

For the broader Transformer ICL research framework, see [Transformer In-Context Learning Research](#7). For non-linear regression tasks specifically, see the dedicated section within this page.

**Sources:** [transformers_learn_icl_by_gd/README.md:1-14]()

## Token Construction Strategies

The system implements two distinct approaches to constructing token sequences for linear regression tasks:

```mermaid
graph TB
    subgraph "Concatenated Token Construction"
        C_INPUT["Input-output pairs<br/>(x₁,y₁), (x₂,y₂), ..., (xₙ,yₙ)"]
        C_TOKEN["Token sequence<br/>e₁=(x₁,y₁), e₂=(x₂,y₂), ..., eₙ=(xₙ,yₙ)"]
        C_TRANS["Single-layer Transformer<br/>can perform GD directly"]
        
        C_INPUT --> C_TOKEN
        C_TOKEN --> C_TRANS
    end
    
    subgraph "Interleaved Token Construction"
        I_INPUT["Input-output pairs<br/>(x₁,y₁), (x₂,y₂), ..., (xₙ,yₙ)"]
        I_TOKEN["Token sequence<br/>e₁=x₁, e₂=y₁, e₃=x₂, e₄=y₂, ..."]
        I_COPY["Layer 1: Copy mechanism<br/>Combines neighboring tokens"]
        I_GD["Layer 2+: Gradient descent<br/>Performs ICL update"]
        
        I_INPUT --> I_TOKEN
        I_TOKEN --> I_COPY
        I_COPY --> I_GD
    end
```

### Concatenated Construction

In this approach, implemented in [transformers_learn_icl_by_gd/constructed_token_setup.ipynb](), each token contains both an input and its corresponding output: $e_i = (x_i, y_i)$. This construction allows a single transformer layer to directly perform gradient descent operations without requiring a copying mechanism.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:9-10](), [transformers_learn_icl_by_gd/README.md:6]()

### Interleaved Construction

In the standard token construction, implemented in [transformers_learn_icl_by_gd/normal_token_construct.ipynb](), inputs and outputs occupy separate, neighboring tokens: $e_{2i} = x_i$ and $e_{2i+1} = y_i$. This requires multi-layer transformers where the first layer learns to copy information from neighboring tokens before subsequent layers can perform gradient descent.

**Sources:** [transformers_learn_icl_by_gd/normal_token_construct.ipynb:9-10](), [transformers_learn_icl_by_gd/README.md:7]()

## Concatenated Token Construction Experiments

### Configuration and Setup

The concatenated token experiments are controlled through a configuration object with the following key parameters:

| Parameter | Purpose | Default/Options |
|-----------|---------|-----------------|
| `recurrent_Transformer` | Share weights across self-attention layers | Boolean |
| `num_layers` | Number of transformer layers | 1 (for recurrent) |
| `num_heads` | Number of attention heads | 1 (linear), 2+ (for softmax) |
| `softmax` | Use softmax attention | False (uses linear attention) |
| `layernorm` | Apply layer normalization | False |
| `dataset_size` | Number of in-context examples | 10 |
| `input_size` | Dimensionality of input vectors | 10 |
| `key_size` | Attention key/value dimension | 11 |

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:105-183]()

### Data Generation

Linear regression data is created using `create_reg_data_classic_token` from [transformers_learn_icl_by_gd/src/data.py]():

```mermaid
graph LR
    RNG["Random seed"] --> WEIGHTS["Generate W ~ N(0,1)"]
    RNG --> INPUTS["Generate X ~ U(-1,1)"]
    WEIGHTS --> TARGETS["Y = WX"]
    INPUTS --> TARGETS
    TARGETS --> CONTEXT["Context tokens<br/>[(x₁,y₁), ..., (xₙ,yₙ)]"]
    INPUTS --> QUERY["Query token<br/>(xₜₑₛₜ, 0)"]
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:160-162](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:73]()

### Training and Comparison Pipeline

The experimental workflow compares trained transformers against explicit gradient descent:

```mermaid
graph TB
    INIT["Initialize Transformer<br/>init()"]
    
    subgraph "Gradient Descent Baseline"
        SCAN_LR["scan_lrs()<br/>Find optimal learning rate"]
        CREATE_GD["create_weights()<br/>Construct GD parameters"]
        PRETRAIN_GD["pre_train_gd_hps()<br/>Optional: Optimize GD hyperparams"]
    end
    
    subgraph "Transformer Training"
        GEN_DATA["data_creator()<br/>Generate training batches"]
        UPDATE["update()<br/>SGD/Adam optimization"]
        EVAL["predict_test.apply()<br/>Evaluate on test set"]
    end
    
    subgraph "Analysis"
        ALIGN["analyse()<br/>Compute alignment metrics"]
        OOD["ood(), ood_other_d()<br/>Out-of-distribution tests"]
        INTERP["interpolate_weights()<br/>Interpolate TF and GD weights"]
    end
    
    INIT --> GEN_DATA
    INIT --> SCAN_LR
    SCAN_LR --> CREATE_GD
    CREATE_GD --> PRETRAIN_GD
    
    GEN_DATA --> UPDATE
    UPDATE --> EVAL
    
    EVAL --> ALIGN
    EVAL --> OOD
    PRETRAIN_GD --> ALIGN
    PRETRAIN_GD --> INTERP
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:545-703]()

### Alignment Metrics

The `analyse` function (from [transformers_learn_icl_by_gd/src/train.py]()) computes three key metrics comparing transformer behavior to gradient descent:

1. **Cosine Similarity**: Measures alignment between transformer and GD weight updates
   - Range: [-1, 1], where 1 indicates perfect alignment
   
2. **Weight Norm Difference**: L2 distance between transformer and GD parameter updates
   - Lower values indicate closer match to gradient descent
   
3. **Prediction Norm Difference**: L2 distance between transformer and GD predictions
   - Measures functional equivalence on test data

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:619-639]()

### Weight Interpolation

For single-head, single-layer transformers without softmax, the system supports weight interpolation between the trained transformer and gradient descent baseline:

```mermaid
graph LR
    TF_PARAMS["Transformer Weights<br/>Wₖ, Wᵥ, Wq, Wₗ"]
    GD_PARAMS["GD Weights<br/>Wₖᴳᴰ, Wᵥᴳᴰ, Wqᴳᴰ, Wₗᴳᴰ"]
    
    REWRITE["Rewrite:<br/>Wq' = WqWₖᵀ<br/>Wₗ' = WᵥWₗ"]
    AVG["Average:<br/>(Wq' + Wqᴳᴰ)/2<br/>(Wₗ' + Wₗᴳᴰ)/2"]
    
    TF_PARAMS --> REWRITE
    GD_PARAMS --> REWRITE
    REWRITE --> AVG
    AVG --> INTERP_MODEL["Interpolated Model"]
```

This technique demonstrates that transformer weights lie in a similar subspace to gradient descent updates.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:481-533]()

### Out-of-Distribution Testing

The system evaluates generalization through two OOD scenarios:

1. **Input Scale Testing** (`ood()`): Scales input vectors by factors $\alpha \in [0.5, 2.0]$ while maintaining the same distribution
2. **Weight Scale Testing** (`ood_other_d()`): Scales the regression weights to test on different target magnitudes

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:647-689]()

## Interleaved Token Construction Experiments

### Multi-Layer Architecture Requirements

The interleaved token construction requires at least 2 layers:

```mermaid
graph TB
    INPUT["Token sequence<br/>e₁=x₁, e₂=y₁, e₃=x₂, e₄=y₂, ..."]
    
    LAYER1["Layer 1: Copying Layer<br/>Softmax attention to combine<br/>neighboring tokens"]
    
    LAYER2["Layer 2: Gradient Descent<br/>Linear attention performs<br/>weight updates"]
    
    OUTPUT["Predictions on query"]
    
    INPUT --> LAYER1
    LAYER1 --> LAYER2
    LAYER2 --> OUTPUT
    
    style LAYER1 fill:#f9f9f9
    style LAYER2 fill:#f9f9f9
```

**Sources:** [transformers_learn_icl_by_gd/normal_token_construct.ipynb:9-10]()

### Configuration Differences

The interleaved construction requires specific configuration changes:

| Parameter | Concatenated | Interleaved | Reason |
|-----------|-------------|-------------|--------|
| `classic_token_const` | False | True | Enables interleaved mode |
| `pos_enc` | False | True | Required to distinguish positions |
| `pos_enc_size` | N/A | 10 | Dimensionality of positional encoding |
| `concat_pos_enc` | N/A | True | Concatenate position to token |
| `key_size` | 11 | 20 | Increased for concatenated pos encoding |
| `first_layer_sm` | False | True | Softmax in layer 1 for copying |
| `num_layers` | 1 | 2+ | Multi-layer required |

**Sources:** [transformers_learn_icl_by_gd/normal_token_construct.ipynb:122-186]()

### Copying Mechanism Analysis

The system includes specialized analysis for the copying mechanism via `analyse_copy`:

```mermaid
graph TB
    TOKEN["Token eⱼ at position j"]
    
    GRAD_OWN["∂t(eⱼ)/∂eⱼ<br/>Gradient to own token"]
    GRAD_NEXT["∂t(eⱼ)/∂eⱼ₊₁<br/>Gradient to next token"]
    GRAD_OTHER["∂t(eⱼ)/∂e_other<br/>Gradient to all other tokens"]
    
    TOKEN --> GRAD_OWN
    TOKEN --> GRAD_NEXT
    TOKEN --> GRAD_OTHER
    
    METRIC_OWN["L2 norm<br/>Measures self-dependence"]
    METRIC_NEXT["L2 norm<br/>Measures copying strength"]
    METRIC_OTHER["L2 norm<br/>Should be minimal"]
    
    GRAD_OWN --> METRIC_OWN
    GRAD_NEXT --> METRIC_NEXT
    GRAD_OTHER --> METRIC_OTHER
```

During training, the first layer learns to increase the gradient to the next token (copying) while minimizing gradients to other tokens.

**Sources:** [transformers_learn_icl_by_gd/normal_token_construct.ipynb:476]()

### Attention Pattern Visualization

The notebooks provide visualization of attention patterns using `predict_attn.apply()`:

- **Layer 1 patterns**: Show strong attention to neighboring tokens (copying mechanism)
- **Layer 2 patterns**: Show attention patterns consistent with gradient descent updates

The visualization uses heatmaps of the $K^TQ$ attention activations for both single tasks and task-averaged patterns.

**Sources:** [transformers_learn_icl_by_gd/normal_token_construct.ipynb:536-578](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:590-620]()

## Non-Linear Regression Experiments

### Sine Wave Task

The non-linear regression experiments extend the framework to sine wave prediction:

```mermaid
graph TB
    TASK["Regression task:<br/>y = amplitude × sin(x + phase)"]
    
    GEN["Generate data points<br/>Sample x uniformly in range"]
    COMPUTE["Compute y values<br/>with random phase, amplitude"]
    
    MLP["Input MLP projection<br/>config.input_mlp = True"]
    EMBED["Embed to key_size dimensions<br/>config.input_mlp_out_dim = 40"]
    
    TASK --> GEN
    GEN --> COMPUTE
    COMPUTE --> MLP
    MLP --> EMBED
    EMBED --> TRANSFORMER["Transformer layers"]
```

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:9-10](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:139]()

### Configuration for Non-Linear Tasks

The sine wave experiments require additional components:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `non_linear_reg_task` | True | Enables sine wave data generation |
| `input_mlp` | True | Adds MLP for feature transformation |
| `input_mlp_out_dim` | 40 | Output dimension of MLP |
| `in_proj` | True | Input projection layer |
| `emb_size` | 40 | Embedding dimension |
| `input_size` | 39 | Input dimensionality (1D for x-coordinate) |

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:87-148]()

### Data Generation

The `create_reg_data_sin` and `create_reg_data_sin_test` functions generate sine wave regression tasks:

```mermaid
graph LR
    RNG["Random seed"]
    
    PHASE["Random phase<br/>φ ~ U(0, 2π)"]
    AMP["Random amplitude<br/>a ~ U(0.5, 2.0)"]
    
    CONTEXT_X["Context inputs<br/>x₁, ..., xₙ"]
    CONTEXT_Y["Context outputs<br/>y = a×sin(x+φ)"]
    
    TEST_X["Test inputs<br/>Dense sampling in [-5, 5]"]
    TEST_Y["Test outputs"]
    
    RNG --> PHASE
    RNG --> AMP
    RNG --> CONTEXT_X
    
    PHASE --> CONTEXT_Y
    AMP --> CONTEXT_Y
    CONTEXT_X --> CONTEXT_Y
    
    PHASE --> TEST_Y
    AMP --> TEST_Y
    TEST_X --> TEST_Y
```

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:128-132](), [transformers_learn_icl_by_gd/src/data.py]()

### Visualization

The `sin_plot` function visualizes learned functions by plotting:

- Ground truth sine wave (black dashed line)
- Context data points (red stars)
- Predictions at different training iterations (colored lines with increasing opacity)
- Comparison between gradient descent and transformer predictions

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:385-447]()

## Key Components and Infrastructure

### Core Modules

```mermaid
graph TB
    CONFIG["src.config.config<br/>ConfigDict with all hyperparameters"]
    
    TRANSFORMER["src.transformer.Transformer<br/>Haiku transformer implementation"]
    
    DATA["src.data module"]
    DATA_REG["create_reg_data_classic_token<br/>Linear regression data"]
    DATA_SIN["create_reg_data_sin<br/>Sine wave data"]
    DATA_WEIGHTS["create_weights<br/>Construct GD parameters"]
    
    TRAIN["src.train module"]
    TRAIN_INIT["init()<br/>Initialize model and optimizer"]
    TRAIN_UPDATE["update()<br/>Training step"]
    TRAIN_PREDICT["predict_test<br/>Evaluation"]
    TRAIN_ANALYSE["analyse()<br/>Alignment metrics"]
    TRAIN_OOD["ood(), ood_other_d()<br/>OOD evaluation"]
    
    CONFIG --> TRANSFORMER
    DATA --> DATA_REG
    DATA --> DATA_SIN
    DATA --> DATA_WEIGHTS
    
    TRAIN --> TRAIN_INIT
    TRAIN --> TRAIN_UPDATE
    TRAIN --> TRAIN_PREDICT
    TRAIN --> TRAIN_ANALYSE
    TRAIN --> TRAIN_OOD
    
    TRANSFORMER --> TRAIN_INIT
    CONFIG --> TRAIN_INIT
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:69-75](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:88-94](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:69-75]()

### JAX and Haiku Integration

The system uses JAX for automatic differentiation and Haiku for neural network construction:

- **JAX operations**: `jit`, `vmap`, `grad` for efficient computation
- **Haiku modules**: `hk.transform` for stateless function transformation
- **Optax optimizers**: Adam optimizer for transformer training

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:43-57]()

### Visualization Utilities

The notebooks include extensive plotting utilities:

| Function | Purpose |
|----------|---------|
| `display_learning` | Plots training curves with multiple series |
| `sin_plot` | Visualizes sine wave predictions |
| `grab_plot` | Captures matplotlib figure as image |
| `moving_average` | Smooths curves for visualization |

These support comparison visualizations with multiple seeds, error bands, and dual y-axes for different metrics.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:239-418]()

## Experimental Workflow

### Standard Experimental Loop

The typical experiment follows this pattern:

```mermaid
graph TB
    START["Set config parameters<br/>num_layers, num_heads, etc."]
    
    LISTS["Initialize metric lists<br/>loss, cosine_sim, etc."]
    
    SEED_LOOP["For each seed"]
    
    INIT_EXP["init() - Create model"]
    CREATE_GD_EXP["Create GD baseline"]
    
    STEP_LOOP["For each training step"]
    
    GEN["Generate training batch"]
    UPD["update() - SGD step"]
    
    EVAL_CHECK{"step % 100 == 0?"}
    
    EVAL_RUN["Run evaluation:<br/>- predict_test<br/>- analyse<br/>- ood tests"]
    
    STORE["Append to metric lists"]
    
    VIS["Visualize results:<br/>- display_learning<br/>- Attention heatmaps<br/>- Weight visualizations"]
    
    START --> LISTS
    LISTS --> SEED_LOOP
    SEED_LOOP --> INIT_EXP
    INIT_EXP --> CREATE_GD_EXP
    CREATE_GD_EXP --> STEP_LOOP
    STEP_LOOP --> GEN
    GEN --> UPD
    UPD --> EVAL_CHECK
    EVAL_CHECK -->|Yes| EVAL_RUN
    EVAL_CHECK -->|No| STEP_LOOP
    EVAL_RUN --> STORE
    STORE --> STEP_LOOP
    STEP_LOOP -->|Done| VIS
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:545-703](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:450-487]()

### Multi-Seed Experiments

The system supports running experiments with multiple random seeds (`config.num_seeds`). Results are aggregated by computing:

- Mean across seeds for primary curves
- Standard deviation for error bands
- Individual seed traces for detailed analysis

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:112](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:173]()

### Gradient Descent Hyperparameter Tuning

For multi-layer transformers, the system uses `pre_train_gd_hps` to optimize gradient descent hyperparameters:

```mermaid
graph LR
    INIT_GD["Initial GD params<br/>with default learning rate"]
    
    SCAN["scan_lrs()<br/>Grid search over learning rates"]
    
    TRAIN_META["pre_train_gd_hps()<br/>Meta-optimize:<br/>- Learning rate<br/>- Whitening"]
    
    OPT_GD["Optimized GD++ baseline"]
    
    INIT_GD --> SCAN
    SCAN --> TRAIN_META
    TRAIN_META --> OPT_GD
```

This creates a "GD++" baseline that better matches transformer capabilities.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:123-125](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:566-576]()

## Analysis and Results

### Key Findings

The experiments demonstrate that:

1. **Concatenated tokens** enable single-layer transformers to directly implement gradient descent with high alignment (cosine similarity > 0.9)

2. **Interleaved tokens** require two-stage processing:
   - First layer: Learns copying mechanism (high $\partial t(e_j) / \partial e_{j+1}$)
   - Second layer: Performs gradient descent on copied representations

3. **Weight interpolation** between transformer and gradient descent produces functional models, confirming they operate in similar representational spaces

4. **Out-of-distribution generalization** differs between transformers and gradient descent, with transformers often showing better robustness to input/weight scaling

### Visualization Examples

The notebooks generate several standard visualizations:

1. **Loss curves**: Transformer vs GD vs GD++ over training steps
2. **Alignment metrics**: Cosine similarity and L2 norms on dual y-axes
3. **Attention heatmaps**: $K^TQ$ activations per layer and head
4. **Weight matrices**: Visualize $W_K^T W_Q$ and $PW_V$ products
5. **OOD plots**: Performance across varying input/weight scales
6. **Function plots** (for sine waves): Learned predictions vs ground truth

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:715-758](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:499-524]()

---

# Page: Non-Linear Regression Tasks

# Non-Linear Regression Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [transformers_learn_icl_by_gd/README.md](transformers_learn_icl_by_gd/README.md)
- [transformers_learn_icl_by_gd/constructed_token_setup.ipynb](transformers_learn_icl_by_gd/constructed_token_setup.ipynb)
- [transformers_learn_icl_by_gd/non_linear_regression.ipynb](transformers_learn_icl_by_gd/non_linear_regression.ipynb)
- [transformers_learn_icl_by_gd/normal_token_construct.ipynb](transformers_learn_icl_by_gd/normal_token_construct.ipynb)

</details>



## Purpose and Scope

This page documents the non-linear regression experiments within the Transformer In-Context Learning (ICL) research system. These experiments demonstrate that transformers can learn to perform gradient descent on non-linear regression tasks, specifically sine wave function approximation, during in-context learning. The system trains transformers to predict sine wave patterns given a small number of context examples, then compares the learned behavior to explicit gradient descent on a multi-layer perceptron (MLP).

For experiments on linear regression with different token construction strategies, see [Token Construction Experiments](#7.1). For an overview of the entire Transformer ICL system, see [Transformer In-Context Learning Research](#7).

**Sources:** [transformers_learn_icl_by_gd/README.md:1-14](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:1-12]()

## System Overview

The non-linear regression system tests whether transformers can learn to implement gradient descent steps for non-linear function approximation. The key hypothesis is that self-attention layers can mimic gradient-based optimization of an MLP when learning sine wave patterns in-context.

```mermaid
graph TB
    subgraph "Data Generation"
        SineGen["create_reg_data_sin<br/>Generate sine wave data"]
        SineTest["create_reg_data_sin_test<br/>Generate test points"]
        DataParams["Parameters:<br/>phase, amplitude, x-range"]
    end
    
    subgraph "Model Architectures"
        TF["Transformer Model<br/>+input MLP projection"]
        GD["Gradient Descent Baseline<br/>MLP + explicit GD steps"]
        Weights["create_weights<br/>Initialize GD params"]
    end
    
    subgraph "Training"
        Init["init()<br/>Initialize optimizer & state"]
        Update["update()<br/>Training step"]
        PreTrain["pre_train_gd_hps<br/>Pre-train GD learning rate"]
    end
    
    subgraph "Evaluation"
        PredTest["predict_test.apply<br/>Compute test loss"]
        Analyse["analyse()<br/>Alignment metrics"]
        TestSin["test_sin()<br/>Generate predictions"]
    end
    
    subgraph "Visualization"
        SinPlot["sin_plot()<br/>Plot learned functions"]
        Display["display_learning<br/>Plot training curves"]
    end
    
    DataParams --> SineGen
    DataParams --> SineTest
    SineGen --> TF
    SineGen --> GD
    
    Weights --> GD
    PreTrain --> GD
    
    Init --> Update
    Update --> PredTest
    
    TF --> PredTest
    GD --> PredTest
    
    PredTest --> Analyse
    TF --> Analyse
    GD --> Analyse
    
    TF --> TestSin
    GD --> TestSin
    TestSin --> SinPlot
    
    PredTest --> Display
    Analyse --> Display
```

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:66-76](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:476-543]()

## Configuration

The non-linear regression task uses a specialized configuration distinct from linear regression experiments. The configuration emphasizes single-layer recurrent architectures and MLP projection layers.

### Key Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `non_linear_reg_task` | `True` | Enable sine wave regression mode |
| `deq` | `True` | Use Deep Equilibrium (recurrent single layer) |
| `gd_deq` | `True` | Apply DEQ to gradient descent baseline |
| `num_layers` | `1` | Single transformer layer (recurrent) |
| `num_heads` | `1` | Single attention head |
| `input_size` | `39` | Input feature dimensionality |
| `key_size` | `40` | Attention key/query dimensionality |
| `dataset_size` | `10` | Number of context examples |
| `input_mlp` | `True` | Use MLP to project inputs |
| `input_mlp_out_dim` | `40` | MLP output dimension |
| `in_proj` | `True` | Use input projection layer |
| `emb_size` | `40` | Embedding size |
| `training_steps` | `20000` | Transformer training iterations |
| `training_steps_gd` | `20000` | GD baseline training iterations |

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:86-150]()

### Configuration Flow

```mermaid
graph LR
    Config["config object<br/>ml_collections.config_dict"]
    
    Config --> TaskMode["Task Settings<br/>non_linear_reg_task=True"]
    Config --> ArchMode["Architecture<br/>deq=True, num_layers=1"]
    Config --> MLPMode["MLP Settings<br/>input_mlp=True, in_proj=True"]
    Config --> TrainMode["Training<br/>training_steps=20000"]
    
    TaskMode --> DataLoader["change_dataloader()<br/>Switch to sine wave data"]
    ArchMode --> Model["Transformer init<br/>Recurrent single layer"]
    MLPMode --> Model
    TrainMode --> Optimizer["Adam optimizer<br/>lr=0.001"]
    
    DataLoader --> CreateSin["create_reg_data_sin"]
    Model --> Init["init()<br/>Initialize model state"]
```

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:86-150]()

## Data Generation

The system generates synthetic sine wave regression tasks where the model must learn to predict `y = sin(x + phase) * amplitude` given a set of context examples.

### Sine Wave Data Structure

The data generation creates batches of regression problems with varying phase shifts and amplitudes:

```mermaid
graph TB
    subgraph "Data Creation Pipeline"
        RNG["JAX Random Key"]
        Params["Random Parameters<br/>phase ~ distribution<br/>amplitude ~ distribution"]
        
        ContextX["Context X<br/>shape: [dataset_size, 1]<br/>x values in range"]
        ContextY["Context Y<br/>shape: [dataset_size, 1]<br/>y = sin(x + phase) * amp"]
        
        TestX["Test X<br/>shape: [num_test, 1]<br/>Dense sampling of x"]
        TestY["Test Y<br/>shape: [num_test, 1]<br/>Ground truth sine"]
    end
    
    subgraph "Data Format"
        Context["Context Data<br/>[x_1, y_1], ..., [x_n, y_n]"]
        Query["Query Data<br/>[x_test, ?]"]
        Combined["Combined Input<br/>context + query tokens"]
    end
    
    RNG --> Params
    Params --> ContextX
    Params --> ContextY
    Params --> TestX
    Params --> TestY
    
    ContextX --> Context
    ContextY --> Context
    TestX --> Query
    
    Context --> Combined
    Query --> Combined
```

The `create_reg_data_sin` function uses JAX's vectorized mapping (`vmap`) to generate batches of sine wave tasks efficiently. Each task has:
- **Context examples**: `dataset_size` pairs of `(x, y)` where `y = sin(x + phase) * amplitude`
- **Test queries**: Dense sampling of x values for evaluating the learned function
- **Metadata**: The phase and amplitude parameters for visualization

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:128-132](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:495-500]()

### Data Creator Invocation

The system creates two data creators using JAX's `vmap`:

```
data_creator = vmap(create_reg_data_sin,
                    in_axes=(0, None, None, None, None, None),
                    out_axes=0)

data_creator_sin_test = vmap(create_reg_data_sin_test, 
                              in_axes=(0, None, None, None, None), 
                              out_axes=0)
```

These vectorized functions generate batches of independent sine wave tasks in parallel for efficient training and evaluation.

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:128-132]()

## Training Process

The training process runs two parallel learning procedures: training a transformer to perform in-context learning, and training gradient descent hyperparameters on an MLP baseline for comparison.

### Training Loop Structure

```mermaid
graph TB
    subgraph "Initialization"
        InitOpt["init()<br/>Create optimizer & model state"]
        InitRNG["Split random keys"]
        CreateGD["create_weights()<br/>Initialize GD baseline"]
        PreTrainGD["pre_train_gd_hps()<br/>Optimize GD learning rate"]
    end
    
    subgraph "Training Step"
        GenData["data_creator()<br/>Generate batch of sine tasks"]
        UpdateModel["update(train_state, data)<br/>Transformer gradient step"]
        EvalStep["Every 1000 steps:<br/>Evaluate on test data"]
    end
    
    subgraph "Evaluation"
        TFLoss["predict_test.apply<br/>Transformer loss"]
        GDLoss["predict_test.apply<br/>GD baseline loss"]
        AlignMetrics["analyse()<br/>Compute alignment:<br/>- Cosine similarity<br/>- Gradient norm diff<br/>- Prediction norm diff"]
    end
    
    InitOpt --> InitRNG
    InitRNG --> CreateGD
    CreateGD --> PreTrainGD
    
    InitRNG --> GenData
    GenData --> UpdateModel
    UpdateModel --> EvalStep
    
    EvalStep --> TFLoss
    EvalStep --> GDLoss
    EvalStep --> AlignMetrics
    
    AlignMetrics --> GenData
```

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:476-543]()

### Training Metrics Collection

The system tracks multiple metrics across training to measure both task performance and alignment between transformer and gradient descent behaviors:

| Metric List | Contents | Purpose |
|-------------|----------|---------|
| `loss_trans_list` | Transformer test loss per seed | Track transformer learning |
| `losses_gd_list` | GD baseline test loss per seed | Track baseline performance |
| `cos_sim_list` | Cosine similarity between gradients | Measure directional alignment |
| `p_norm_list` | L2 norm of prediction differences | Measure output similarity |
| `grad_norm_list` | L2 norm of gradient differences | Measure update similarity |

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:459-465](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:527-539]()

### Update Step

Each training iteration performs:

1. **Data Generation**: Create a batch of `bs=2048` sine wave tasks with random phase/amplitude
2. **Forward Pass**: Compute transformer predictions on context + query tokens
3. **Loss Computation**: Calculate MSE between predictions and ground truth sine values
4. **Backward Pass**: Compute gradients with respect to transformer parameters
5. **Optimizer Update**: Apply Adam optimizer with learning rate `0.001` and gradient clipping

The `update` function is JIT-compiled for performance and executes these steps as a single optimized operation.

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:510-511]()

## Gradient Descent Baseline

The system compares transformer behavior against an explicit gradient descent baseline that optimizes an MLP on the same sine wave tasks.

### GD Baseline Architecture

```mermaid
graph LR
    subgraph "GD Baseline Components"
        InputMLP["Input MLP<br/>input_size → emb_size"]
        GDParams["GD Parameters<br/>Learnable learning rate<br/>Whitening transform"]
        GDSteps["Gradient Descent Steps<br/>Explicit parameter updates"]
    end
    
    subgraph "Comparison Mechanism"
        TFPreds["Transformer Predictions"]
        GDPreds["GD Baseline Predictions"]
        
        AlignFunc["analyse() function<br/>Compute alignment metrics"]
    end
    
    InputMLP --> GDSteps
    GDParams --> GDSteps
    GDSteps --> GDPreds
    
    TFPreds --> AlignFunc
    GDPreds --> AlignFunc
    
    AlignFunc --> CosSim["Cosine Similarity<br/>Direction alignment"]
    AlignFunc --> GradNorm["Gradient Norm Diff<br/>Update magnitude"]
    AlignFunc --> PredNorm["Prediction Norm Diff<br/>Output similarity"]
```

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:488-494]()

### Pre-training GD Hyperparameters

The `pre_train_gd_hps` function optimizes the gradient descent learning rate and whitening parameters before comparison. This ensures the GD baseline represents the best possible explicit optimization approach for the sine wave tasks.

The pre-training process:
1. Initializes GD parameters with a diagonal learning rate matrix
2. Trains for `training_steps_gd=20000` iterations
3. Learns optimal learning rate scaling for each parameter
4. Optionally learns a whitening transformation for better conditioning

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:494](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:103-106]()

## Analysis and Alignment Metrics

The `analyse` function computes three key metrics to quantify how closely the transformer's learned algorithm matches gradient descent:

### Alignment Metrics Definition

```mermaid
graph TB
    subgraph "Metric Computation"
        TFGrad["Transformer<br/>Implicit Gradients<br/>∂Loss/∂predictions"]
        GDGrad["GD Baseline<br/>Explicit Gradients<br/>∂Loss/∂parameters"]
        
        TFPred["Transformer<br/>Predictions"]
        GDPred["GD Baseline<br/>Predictions"]
    end
    
    subgraph "Cosine Similarity"
        Dot["Dot Product<br/>gradTF · gradGD"]
        Norms["Norm Product<br/>||gradTF|| × ||gradGD||"]
        CosSim["cos_sim = dot / norms"]
    end
    
    subgraph "Norm Differences"
        GradDiff["||gradTF - gradGD||²"]
        PredDiff["||predTF - predGD||²"]
    end
    
    TFGrad --> Dot
    GDGrad --> Dot
    TFGrad --> Norms
    GDGrad --> Norms
    Dot --> CosSim
    Norms --> CosSim
    
    TFGrad --> GradDiff
    GDGrad --> GradDiff
    
    TFPred --> PredDiff
    GDPred --> PredDiff
```

**Cosine Similarity** (`cos_sim`): Measures the directional alignment of gradient updates. A value close to 1 indicates the transformer and GD are optimizing in the same direction.

**Gradient Norm Difference** (`w_norm`): Measures the L2 distance between gradient vectors. Lower values indicate similar update magnitudes.

**Prediction Norm Difference** (`p_norm`): Measures the L2 distance between final predictions. Lower values indicate the transformer produces outputs similar to explicit GD.

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:527-539]()

## Visualization

The system provides two primary visualization modes: training curve analysis and learned function visualization.

### Training Curve Visualization

The `display_learning` function generates plots comparing transformer and gradient descent performance across training:

```mermaid
graph LR
    subgraph "Loss Visualization"
        LossTF["Transformer Loss<br/>loss_trans_list"]
        LossGD["GD Baseline Loss<br/>losses_gd_list"]
        PlotLoss["display_learning()<br/>Plot loss curves"]
    end
    
    subgraph "Alignment Visualization"
        CosSimData["Cosine Similarity<br/>cos_sim_list"]
        GradNormData["Gradient Norm<br/>grad_norm_list"]
        PredNormData["Prediction Norm<br/>p_norm_list"]
        PlotAlign["display_learning()<br/>Dual-axis plot<br/>second_axis=True"]
    end
    
    LossTF --> PlotLoss
    LossGD --> PlotLoss
    
    CosSimData --> PlotAlign
    GradNormData --> PlotAlign
    PredNormData --> PlotAlign
```

The loss visualization shows:
- **Transformer loss**: Blue line showing in-context learning progress
- **GD baseline loss**: Orange line showing explicit optimization performance
- **Standard deviation bands**: Shaded regions when `num_seeds > 1`

The alignment visualization uses a dual-axis plot:
- **Left axis**: L2 norm differences (gradient and prediction norms)
- **Right axis**: Cosine similarity (0.5 to 1.0 range)

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:554-568]()

### Sine Wave Function Visualization

The `sin_plot` function visualizes the learned sine wave approximations:

```mermaid
graph TB
    subgraph "Function Visualization"
        TestSin["test_sin()<br/>Generate predictions<br/>at dense x values"]
        EvalData["eval_data:<br/>- context points (red *)<br/>- test x range<br/>- ground truth (black --)"]
        
        GDPreds["GD Predictions<br/>Multiple steps colored<br/>by transparency"]
        TFPreds["Transformer Predictions<br/>Multiple steps colored<br/>by transparency"]
    end
    
    subgraph "Plot Elements"
        GT["Ground Truth<br/>sin(x + phase) × amp<br/>Black dashed line"]
        Data["Context Data<br/>Red stars"]
        GDCurve["GD Steps<br/>Orange curves<br/>Increasing opacity"]
        TFCurve["TF Steps<br/>Green curves<br/>Increasing opacity"]
    end
    
    TestSin --> GDPreds
    TestSin --> TFPreds
    EvalData --> GT
    EvalData --> Data
    
    GDPreds --> GDCurve
    TFPreds --> TFCurve
    
    GT --> SinPlot["sin_plot()<br/>Matplotlib figure"]
    Data --> SinPlot
    GDCurve --> SinPlot
    TFCurve --> SinPlot
```

The visualization shows:
1. **Ground truth**: Black dashed line showing the true sine function
2. **Context data**: Red stars at the observed `(x, y)` pairs
3. **GD evolution**: Orange curves showing predictions after each GD step (increasing opacity)
4. **Transformer evolution**: Green curves showing predictions after each transformer layer pass (increasing opacity)

This allows visual comparison of how the transformer's learned optimization compares to explicit gradient descent in function space.

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:385-447](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:579-586]()

### Visualization Parameters

The `sin_plot` function accepts key parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `preds` | GD predictions at each step | Required |
| `eval_data` | Context and test data | Required |
| `other_preds` | Transformer predictions | `None` |
| `title` | Label for GD baseline | `"GD"` |
| `title_other` | Label for transformer | `"Tr. TF"` |
| `y_lim_l`, `y_lim_u` | Y-axis limits | `-0.25`, `0.4` |
| `allow_download` | Save PDF option | `False` |

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:385-447]()

---

# Page: Cross-Cutting Concepts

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

# Page: JAX Performance Optimization

# JAX Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/env_logic.py](self_organising_systems/biomakerca/env_logic.py)
- [self_organising_systems/biomakerca/environments.py](self_organising_systems/biomakerca/environments.py)
- [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb](self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb)
- [transformers_learn_icl_by_gd/README.md](transformers_learn_icl_by_gd/README.md)
- [transformers_learn_icl_by_gd/constructed_token_setup.ipynb](transformers_learn_icl_by_gd/constructed_token_setup.ipynb)
- [transformers_learn_icl_by_gd/non_linear_regression.ipynb](transformers_learn_icl_by_gd/non_linear_regression.ipynb)
- [transformers_learn_icl_by_gd/normal_token_construct.ipynb](transformers_learn_icl_by_gd/normal_token_construct.ipynb)

</details>



## Purpose and Scope

This page documents JAX performance optimization patterns used throughout the repository. JAX enables high-performance numerical computing through Just-In-Time (JIT) compilation, automatic differentiation, and automatic vectorization. These capabilities are essential for the computationally intensive simulations in the Biomaker CA system and the Transformer ICL research.

For visualization utilities that work with JAX arrays, see [Video Generation and Visualization](#8.2). For pool-based training strategies in Neural CA systems, see [Training Pool Strategies](#8.3).

## Overview of JAX Usage Patterns

The repository employs JAX across two primary systems with different performance requirements:

```mermaid
graph TD
    JAX["JAX Core Library"]
    
    subgraph "Biomaker CA System"
        BIO_ENV["environments.py<br/>Grid operations, visualization"]
        BIO_LOGIC["env_logic.py<br/>Simulation engine"]
        BIO_STEP["step_maker.py<br/>Step orchestration"]
    end
    
    subgraph "Transformer ICL System"
        TRANS_MODEL["Transformer models<br/>Haiku-based"]
        TRANS_TRAIN["Training loops<br/>Gradient analysis"]
    end
    
    subgraph "Core JAX Functions"
        JIT["jax.jit<br/>Compilation"]
        VMAP["jax.vmap<br/>Vectorization"]
        FORI["jax.lax.fori_loop<br/>Efficient loops"]
        LAX["jax.lax.*<br/>Low-level ops"]
    end
    
    JAX --> JIT
    JAX --> VMAP
    JAX --> FORI
    JAX --> LAX
    
    JIT --> BIO_ENV
    JIT --> BIO_LOGIC
    JIT --> TRANS_TRAIN
    
    VMAP --> BIO_ENV
    VMAP --> BIO_LOGIC
    VMAP --> TRANS_MODEL
    
    FORI --> BIO_LOGIC
    FORI --> TRANS_TRAIN
    
    LAX --> BIO_ENV
    LAX --> BIO_LOGIC
```

**Sources:** [self_organising_systems/biomakerca/environments.py](), [self_organising_systems/biomakerca/env_logic.py](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb]()

## JIT Compilation Strategies

### Basic JIT Decoration

JIT compilation converts Python functions into optimized XLA code. The simplest usage applies the `@jit` decorator:

```python
@jit
def grab_image_from_env(env, config, color_by_id=True, id_color_intensity=0.15):
    # Function body
```

**Sources:** [self_organising_systems/biomakerca/environments.py:839-840]()

### Static Arguments Specification

For functions with arguments that control execution flow or array shapes, specify them as static to enable more aggressive optimization:

```python
@partial(jit, static_argnames=["config", "color_by_id"])
def grab_image_from_env(env, config, color_by_id=True, id_color_intensity=0.15):
    # Static arguments are compiled into the function
```

The `static_argnames` parameter tells JAX which arguments are compile-time constants. This is critical for:
- Configuration objects (`config`)
- Boolean flags that control execution paths (`color_by_id`)
- Integer sizes that determine array shapes

**Sources:** [self_organising_systems/biomakerca/environments.py:839]()

### Partial JIT Application

Use `functools.partial` to create JIT-compiled functions with pre-specified arguments:

```python
@partial(jit, static_argnames=["config", "agent_logic", "mutator", "n_steps", "n_max_programs"])
def evaluate_biome(key, st_env, config, agent_logic, mutator, n_steps,
                   init_program=None, n_max_programs=128):
    # Evaluation logic
```

This pattern is extensively used in evolution experiments where configuration remains constant across evaluations.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:154]()

## Vectorization with vmap

### Single-Dimension Vectorization

`vmap` automatically vectorizes functions over batch dimensions:

```python
# Vectorize over first axis
data_creator = vmap(create_reg_data_classic_token,
                    in_axes=(0, None, None, None, None, None),
                    out_axes=0)
```

The `in_axes` parameter specifies which axis to vectorize for each input argument. `None` means the argument is not vectorized and is shared across all batch elements.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:160-162]()

### Custom 2D Vectorization Utility

The codebase defines `vmap2` for vectorizing over 2D grids:

```python
def vmap2(f):
    """Vectorize a function over 2D grids (height, width dimensions)"""
    return vmap(vmap(f))
```

This is used extensively for cell-wise operations on environment grids:

```python
env_c_grid = vmap2(map_cell)(env.type_grid, env.state_grid)
```

**Sources:** [self_organising_systems/biomakerca/environments.py:862]()

### Nested Vectorization Pattern

```mermaid
graph LR
    SCALAR["Scalar Function<br/>Operates on single cell"]
    VMAP1["vmap (outer)<br/>Vectorizes over rows"]
    VMAP2["vmap (inner)<br/>Vectorizes over columns"]
    GRID["Grid Operation<br/>Processes entire 2D array"]
    
    SCALAR --> VMAP2
    VMAP2 --> VMAP1
    VMAP1 --> GRID
```

**Sources:** [self_organising_systems/biomakerca/utils.py]()

### Vectorization in Agent Logic

Agent operations are vectorized to process entire populations efficiently:

```python
v_part_cell_f = vmap(partial(cell_f, programs=programs))
v_keys = jr.split(key, n_sparse_max)
sparse_output_tree = v_part_cell_f(v_keys, sparse_perc_flat)
```

Each agent receives its own random key and operates on its local perception, but all agents are processed in parallel.

**Sources:** [self_organising_systems/biomakerca/env_logic.py:279-281]()

## Efficient Iteration with fori_loop

### Basic fori_loop Structure

`jax.lax.fori_loop` provides efficient loop compilation compared to Python loops:

```python
def body_f(i, carry):
    key, env, programs, tot_agents_n = carry
    ku, key = jr.split(key)
    
    env, programs = step_env(
        ku, env, config, agent_logic, programs, do_reproduction=True,
        mutate_programs=True, mutator=mutator)
    
    tot_agents_n += count_agents_f(env, config.etd)
    return key, env, programs, tot_agents_n

key, env, programs, tot_agents_n = jax.lax.fori_loop(
    0, n_steps, body_f, (key, st_env, programs, 0))
```

The `carry` tuple maintains state across iterations. JAX compiles this into efficient machine code without Python interpreter overhead.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:157-177]()

### Comparison: Python Loop vs. fori_loop

| Pattern | Performance | JIT Compatibility | Use Case |
|---------|-------------|-------------------|----------|
| Python `for` loop | Slow (interpreter overhead) | Poor (creates XLA control flow) | Outer training loops, debugging |
| `jax.lax.fori_loop` | Fast (compiled) | Excellent (native XLA) | Inner simulation loops, JIT'd functions |
| `vmap` over range | Fast (parallel) | Excellent | Independent iterations |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:176-177]()

## Sparse Computation Optimization

### Sparse Agent Computation Pattern

For large grids with sparse agent populations, computing operations only for active agents significantly improves performance:

```python
def compute_sparse_agent_cell_f(
    key: KeyType,
    cell_f: Callable,
    perc: PerceivedData,
    env_type_grid, programs: AgentProgramType, etd: EnvTypeDef,
    n_sparse_max: int,
    b_pos=None):
    """Compute agent operations only for alive cells"""
    
    # Identify agent cells
    is_agent_flat = etd.is_agent_fn(env_type_grid.flatten())
    
    # Get top n_sparse_max agent indices
    sorted_agent_idx = jp.argsort(is_agent_flat)
    sparse_idx = sorted_agent_idx[-n_sparse_max:]
    
    # Compute only for these agents
    v_part_cell_f = vmap(partial(cell_f, programs=programs))
    v_keys = jr.split(key, n_sparse_max)
    sparse_perc_flat = jax.tree_util.tree_map(
        lambda x: x.reshape((-1,)+ x.shape[2:])[sparse_idx], perc)
    sparse_output_tree = v_part_cell_f(v_keys, sparse_perc_flat)
    
    # Scatter results back to full grid
    return jax.tree_util.tree_map(
        lambda x: jax.ops.segment_sum(
            x, sparse_idx, num_segments=is_agent_flat.shape[0]).reshape(
                env_type_grid.shape + x.shape[1:]),
        sparse_output_tree)
```

**Sources:** [self_organising_systems/biomakerca/env_logic.py:251-297]()

### Sparse Computation Flow

```mermaid
graph TD
    FULL_GRID["Full Environment Grid<br/>h × w cells"]
    IDENTIFY["Identify Active Agents<br/>is_agent_fn()"]
    SORT["Sort and Select Top N<br/>argsort() + slice"]
    EXTRACT["Extract Sparse Data<br/>tree_map + indexing"]
    COMPUTE["Vectorized Computation<br/>vmap(cell_f)"]
    SCATTER["Scatter Results<br/>segment_sum()"]
    UPDATED_GRID["Updated Grid<br/>h × w cells"]
    
    FULL_GRID --> IDENTIFY
    IDENTIFY --> SORT
    SORT --> EXTRACT
    EXTRACT --> COMPUTE
    COMPUTE --> SCATTER
    SCATTER --> UPDATED_GRID
```

This pattern is used in `execute_and_aggregate_exclusive_ops` and `env_perform_parallel_update` when `n_sparse_max` is specified.

**Sources:** [self_organising_systems/biomakerca/env_logic.py:251-297](), [self_organising_systems/biomakerca/env_logic.py:450-487](), [self_organising_systems/biomakerca/env_logic.py:749-755]()

## Custom JAX Utilities

### Random Key Splitting for 2D Grids

The `split_2d` utility efficiently generates unique random keys for each grid cell:

```python
def split_2d(key, h, w):
    """Split a random key into an h×w grid of keys"""
    # Implementation creates unique keys for each position
```

Used extensively in environment operations:

```python
rnd_neigh_idx = vmap2(_cell_choose_random_action)(
    split_2d(key, h, w), excl_op_neighs)
```

**Sources:** [self_organising_systems/biomakerca/env_logic.py:560-561]()

### Vectorized Interface Constructors

The codebase uses higher-order functions to create vectorized interfaces:

```python
def vectorize_agent_cell_f(
    cell_f: Callable[[KeyType, PerceivedData, AgentProgramType],
                     ExclusiveOp|ParallelOp], h, w):
    """Vectorizes an agent cell_f to work from 0d to 2d."""
    return lambda key, perc, progs: vmap2(partial(cell_f, programs=progs))(
        split_2d(key, h, w), perc)
```

This pattern separates the concerns of defining single-cell logic from parallelizing it across the grid.

**Sources:** [self_organising_systems/biomakerca/env_logic.py:239-249]()

### Dynamic Update Operations

JAX's `dynamic_update_slice` enables JIT-compatible array updates at computed indices:

```python
type_grid = jax.lax.dynamic_update_slice(
    type_grid,
    jp.full((2, 1), etd.types.AGENT_UNSPECIALIZED, dtype=jp.uint32),
    (row, col))
```

This is used in `place_seed` to insert agents at dynamically computed positions while maintaining JIT compatibility.

**Sources:** [self_organising_systems/biomakerca/environments.py:559-562]()

## JAX Convolution Operations

### Efficient Neighbor Perception

The `perceive_neighbors` function uses JAX's convolution operations to extract 3×3 neighborhoods:

```python
def perceive_neighbors(env: Environment, etd: EnvTypeDef) -> PerceivedData:
    """Extract 3×3 neighborhoods for each cell using convolution"""
    
    # Pad with out-of-bounds type
    pad_type_grid = jp.pad(env.type_grid, 1,
                           constant_values=etd.types.OUT_OF_BOUNDS)
    
    # Extract patches using convolution
    neigh_type = jax.lax.conv_general_dilated_patches(
        pad_type_grid[None, :, :, None].astype(jp.float32),
        (3, 3), (1, 1), "VALID", dimension_numbers=("NHWC", "OIHW", "NHWC")
    )[0].astype(jp.uint32)
    
    # Similar for state and agent_id grids
    neigh_state = jax.lax.conv_general_dilated_patches(...)
    neigh_id = jax.lax.conv_general_dilated_patches(...)
    
    return PerceivedData(neigh_type, neigh_state, neigh_id)
```

Using `conv_general_dilated_patches` instead of explicit loops provides orders of magnitude speedup for neighborhood extraction.

**Sources:** [self_organising_systems/biomakerca/env_logic.py:195-227]()

### Patch Extraction for Exclusive Operations

Similar convolution operations aggregate neighboring exclusive operations:

```python
def extract_patches_that_target_cell(x):
    """Extract all ExclusiveOps that target each cell"""
    neigh_state = jax.lax.conv_general_dilated_patches(
        x[None,:], (3, 3), (1, 1), "SAME",
        dimension_numbers=("NHWC", "OIHW", "NHWC"))[0]
    # Reshape and reorder to get proper targeting
```

**Sources:** [self_organising_systems/biomakerca/env_logic.py:511-553]()

## Performance Considerations

### Memory Layout and Data Types

| Data Type | Use Case | Performance Impact |
|-----------|----------|-------------------|
| `jp.float32` | Computation, state grids | Default for neural networks, good performance |
| `jp.uint32` | Type IDs, agent IDs | Memory efficient, requires casting for computation |
| `jp.int32` | Indices, masks | Standard integer operations |

The codebase carefully manages conversions between types to optimize both memory and computation:

```python
# Convert for convolution, then back
x = x.astype(jp.float32)
neigh_state = jax.lax.conv_general_dilated_patches(...)
if old_dtype == jp.uint32:
    neigh_state = neigh_state.astype(jp.uint32)
```

**Sources:** [self_organising_systems/biomakerca/env_logic.py:523-552]()

### Avoiding Python Overhead

```mermaid
graph TD
    SLOW["Slow Patterns<br/>• Python loops in JIT<br/>• Dynamic shapes<br/>• Conditional on values"]
    FAST["Fast Patterns<br/>• fori_loop<br/>• Fixed shapes<br/>• jax.lax.cond"]
    
    IMPACT["Performance Impact"]
    
    SLOW -->|"10-100x slower"| IMPACT
    FAST -->|"Optimal"| IMPACT
```

The codebase consistently uses:
- `jax.lax.fori_loop` instead of Python `for` loops
- `jax.lax.cond` instead of Python `if`/`else`
- `jax.lax.dynamic_update_slice` instead of index assignment

**Sources:** [self_organising_systems/biomakerca/env_logic.py:312-319](), [self_organising_systems/biomakerca/env_logic.py:424-433]()

### Tree Map Operations

JAX's `tree_map` efficiently applies operations to nested structures:

```python
excl_op_neighs = jax.tree_util.tree_map(
    extract_patches_that_target_cell, excl_op)

sparse_perc_flat = jax.tree_util.tree_map(
    lambda x: x.reshape((-1,)+ x.shape[2:])[sparse_idx], perc)
```

This maintains efficient vectorization while working with complex nested data structures like `ExclusiveOp` and `PerceivedData`.

**Sources:** [self_organising_systems/biomakerca/env_logic.py:555-556](), [self_organising_systems/biomakerca/env_logic.py:281-282]()

## Integration with Training Frameworks

### EvoJAX Integration

The PGPE solver from EvoJAX integrates seamlessly with JAX-based evaluation:

```python
from evojax.algo import PGPE

solver = PGPE(
    pop_size=32,
    param_size=init_program.shape[0],
    optimizer='adam',
    center_learning_rate=0.001,
    stdev_learning_rate=0.001,
    stdev_max_change=0.002,
    seed=ku[0],
    init_params=init_program,
    init_stdev=0.001,
)

@jit
def v_fitness_f(key, v_params):
    # Vectorized fitness evaluation
    tot_agents_n, num_deaths = vmap(partial(
        evaluate_biome, st_env=st_env, config=config, agent_logic=agent_logic,
        mutator=mutator, n_steps=n_steps, n_max_programs=n_max_programs))(
            jr.split(key, pop_size), init_program=v_params)
    return tot_agents_n - num_deaths * death_penalty
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:192-235]()

### Haiku and Optax Integration

The Transformer ICL system uses Haiku for neural network definitions and Optax for optimization, both designed for JAX:

```python
import haiku as hk
import optax

# Haiku automatically handles parameter initialization and application
# Optax provides gradient transformations and optimizers
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:49-51](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:49-51]()

## Performance Best Practices Summary

| Practice | Benefit | Implementation |
|----------|---------|----------------|
| Use `@jit` with `static_argnames` | Compile-time optimization | Specify configs, sizes as static |
| Batch with `vmap` | Parallel execution | Vectorize over batch dimension |
| Use `fori_loop` | Efficient iteration | Replace Python loops in JIT functions |
| Sparse computation | Skip empty cells | Filter, compute, scatter pattern |
| Structured arrays | Memory efficiency | Use namedtuples, pytrees |
| `conv_general_dilated_patches` | Fast neighborhood ops | Avoid explicit loops for neighbors |
| `tree_map` | Nested structure ops | Process complex pytrees efficiently |
| `dynamic_update_slice` | JIT-compatible updates | Replace index assignment |

**Sources:** [self_organising_systems/biomakerca/environments.py](), [self_organising_systems/biomakerca/env_logic.py](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb]()

---

# Page: Video Generation and Visualization

# Video Generation and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/growing_ca/planaria2_48.png](assets/growing_ca/planaria2_48.png)
- [notebooks/growing_ca.ipynb](notebooks/growing_ca.ipynb)
- [notebooks/texture_nca_pytorch.ipynb](notebooks/texture_nca_pytorch.ipynb)
- [notebooks/texture_nca_tf2.ipynb](notebooks/texture_nca_tf2.ipynb)
- [opensource/CONTRIBUTING.md](opensource/CONTRIBUTING.md)
- [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb](self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb)

</details>



## Purpose and Scope

This page documents the video generation and visualization infrastructure used across all research systems in the repository. The visualization pipeline converts simulation states and training progress into video files for analysis and publication. All systems converge on common patterns for video encoding, frame rate management, and visual enhancements like zooming and text overlays.

For information about specific simulation systems that generate these visualizations, see the Biomaker CA System ([2](#2)), Neural CA Systems ([6](#6)), and Transformer ICL Research ([7](#7)).

## Video Generation Architecture

The repository uses a unified video generation architecture based on `moviepy.editor` and `FFMPEG_VideoWriter` as the backend, with system-specific wrappers providing convenience features.

```mermaid
graph TB
    subgraph "Simulation/Training Layer"
        SIM["Simulation State<br/>(arrays, grids)"]
        TRAIN["Training Progress<br/>(model states)"]
    end
    
    subgraph "Frame Generation Layer"
        RGB["to_rgb()<br/>Convert state to RGB"]
        ZOOM["zoom()<br/>Upscale for visibility"]
        TEXT["pad_text()<br/>Add annotations"]
        TILE["tile2d()<br/>Grid layouts"]
    end
    
    subgraph "Video Writer Layer"
        VW_GROWING["VideoWriter<br/>growing_ca.ipynb"]
        VW_TEXTURE["VideoWriter<br/>texture_nca_pytorch.ipynb"]
        VW_BIOMAKER["media.VideoWriter<br/>e2e_evolution.ipynb"]
        LOOP["LoopWriter<br/>Seamless loops"]
    end
    
    subgraph "Backend Layer"
        FFMPEG["FFMPEG_VideoWriter<br/>moviepy.video.io.ffmpeg_writer"]
        MEDIAPY["mediapy.VideoWriter<br/>mediapy library"]
    end
    
    SIM --> RGB
    TRAIN --> RGB
    RGB --> ZOOM
    ZOOM --> TEXT
    RGB --> TILE
    TEXT --> VW_GROWING
    TEXT --> VW_TEXTURE
    TEXT --> VW_BIOMAKER
    TILE --> VW_GROWING
    TILE --> VW_TEXTURE
    
    VW_GROWING --> FFMPEG
    VW_TEXTURE --> FFMPEG
    VW_BIOMAKER --> MEDIAPY
    LOOP --> FFMPEG
    
    FFMPEG --> VIDEO["video.mp4"]
    MEDIAPY --> VIDEO
```

**Sources:** [notebooks/growing_ca.ipynb:122-146](), [notebooks/texture_nca_pytorch.ipynb:151-183](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:82-100]()

## VideoWriter Implementations

### Growing CA and Texture CA VideoWriter

Both Growing CA and Texture CA implement a custom `VideoWriter` class that wraps `FFMPEG_VideoWriter` with context manager support:

| Feature | Implementation |
|---------|----------------|
| **Class Name** | `VideoWriter` |
| **Backend** | `moviepy.video.io.ffmpeg_writer.FFMPEG_VideoWriter` |
| **Context Manager** | `__enter__` and `__exit__` support |
| **Initialization** | Deferred until first frame added |
| **Auto-sizing** | Determines dimensions from first frame |
| **Type Conversion** | Handles float32/float64 → uint8 conversion |
| **Grayscale Support** | Automatically converts 2D to 3-channel |

```mermaid
graph LR
    subgraph "VideoWriter Lifecycle"
        INIT["__init__<br/>Store params only"]
        FIRST["add() first call<br/>Initialize writer<br/>Determine size"]
        SUBSEQUENT["add() subsequent<br/>Write frames"]
        CLOSE["close()<br/>Finalize video"]
    end
    
    INIT --> FIRST
    FIRST --> SUBSEQUENT
    SUBSEQUENT --> SUBSEQUENT
    SUBSEQUENT --> CLOSE
```

**Key Methods:**

- **`__init__(filename, fps=30.0, **kw)`**: Stores parameters without initializing the writer
- **`add(img)`**: Adds a frame; initializes writer on first call; handles type conversion
- **`close()`**: Finalizes and closes the video file
- **`__enter__` / `__exit__`**: Context manager support for automatic cleanup

**Sources:** [notebooks/growing_ca.ipynb:122-146](), [notebooks/texture_nca_pytorch.ipynb:151-183]()

### LoopWriter for Seamless Loops

The Texture CA notebook includes a specialized `LoopWriter` class for creating seamlessly looping videos:

```mermaid
graph TB
    subgraph "LoopWriter Strategy"
        INTRO["Intro Frames<br/>Buffered at start"]
        MIDDLE["Middle Frames<br/>Written immediately"]
        OUTRO["Outro Frames<br/>Buffered at end"]
        CROSSFADE["Crossfade<br/>Blend intro/outro"]
    end
    
    INTRO --> MIDDLE
    MIDDLE --> OUTRO
    OUTRO --> CROSSFADE
    CROSSFADE --> VIDEO["Seamless Loop Video"]
```

The `LoopWriter` maintains two buffers (`_intro` and `_outro`) and crossfades them during `close()` to create smooth transitions between the end and beginning of the video.

**Sources:** [notebooks/texture_nca_pytorch.ipynb:185-204]()

### Biomaker CA Media Writer

The Biomaker CA system uses the `mediapy` library directly:

```python
with media.VideoWriter(out_file, shape=frame.shape[:2], fps=fps) as video:
    video.add_image(frame)
```

This provides a cleaner API with automatic shape inference and simplified frame addition.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:357-372]()

## Image Processing Utilities

### Zoom Function

The `zoom()` function upscales pixel art by repeating pixels, preserving sharp edges:

```mermaid
graph LR
    INPUT["Input Array<br/>[H, W, C]"]
    REPEAT_H["np.repeat(scale, 0)<br/>Repeat rows"]
    REPEAT_W["np.repeat(scale, 1)<br/>Repeat columns"]
    OUTPUT["Output Array<br/>[H×scale, W×scale, C]"]
    
    INPUT --> REPEAT_H
    REPEAT_H --> REPEAT_W
    REPEAT_W --> OUTPUT
```

**Implementation Pattern:**
```python
def zoom(img, scale=4):
    img = np.repeat(img, scale, 0)  # Repeat along height
    img = np.repeat(img, scale, 1)  # Repeat along width
    return img
```

Common scale values: 2 (texture CA), 4 (growing CA, biomaker CA)

**Sources:** [notebooks/growing_ca.ipynb:117-120](), [notebooks/texture_nca_pytorch.ipynb:146-149](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:337]()

### Image Encoding and Conversion

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `np2pil()` | NumPy to PIL Image | `np.ndarray` (float or uint8) | `PIL.Image` |
| `imwrite()` | Save image to file | `np.ndarray`, filename | File on disk |
| `imencode()` | Encode to bytes | `np.ndarray`, format | `bytes` |
| `im2url()` | Create data URL | `np.ndarray`, format | Base64 data URL string |
| `imshow()` | Display in notebook | `np.ndarray`, format | IPython display |

**Type Conversion Logic in `np2pil()`:**
- If `dtype` is `np.float32` or `np.float64`: Clip to [0, 1] and scale to [0, 255]
- Convert to `np.uint8`
- Create `PIL.Image` from array

**Sources:** [notebooks/growing_ca.ipynb:75-103](), [notebooks/texture_nca_pytorch.ipynb:93-122]()

### Tile Layout

The `tile2d()` function arranges multiple images in a grid:

```mermaid
graph TB
    BATCH["Batch of Images<br/>[N, H, W, C]"]
    CALC_W["Calculate grid width<br/>w = ceil(sqrt(N))"]
    PAD["Pad to fill grid<br/>N → w × h images"]
    RESHAPE["Reshape to grid<br/>[h, w, H, W, C]"]
    MERGE["Merge dimensions<br/>[H×h, W×w, C]"]
    OUTPUT["Tiled Image"]
    
    BATCH --> CALC_W
    CALC_W --> PAD
    PAD --> RESHAPE
    RESHAPE --> MERGE
    MERGE --> OUTPUT
```

Used extensively in Growing CA and Texture CA for visualizing training pools and batch progress.

**Sources:** [notebooks/growing_ca.ipynb:105-115](), [notebooks/texture_nca_pytorch.ipynb:134-144]()

## Frame Generation Patterns

### Neural CA Pattern

Neural CA systems (Growing, Texture, MNIST) follow this pattern:

```mermaid
sequenceDiagram
    participant Loop as Training Loop
    participant State as CA State
    participant RGB as to_rgb()
    participant Zoom as zoom()
    participant Tile as tile2d()
    participant VW as VideoWriter
    
    Loop->>State: Step CA model
    Loop->>RGB: Extract RGB channels
    RGB->>Tile: Arrange batch in grid
    Tile->>Zoom: Upscale for visibility
    Zoom->>VW: Add frame
    VW->>VW: Write to video
```

**Example from Growing CA:**
```python
with VideoWriter(out_fn) as vid:
    for i in tqdm.trange(500):
        vis = np.hstack(to_rgb(x))  # Extract RGB
        vid.add(zoom(vis, 2))        # Zoom and add
        for ca, xk in zip(models, x):
            xk[:] = ca(xk[None,...])[0]  # Step model
```

**Sources:** [notebooks/growing_ca.ipynb:505-513](), [notebooks/texture_nca_pytorch.ipynb:397-407]()

### Biomaker CA Pattern

Biomaker CA uses a more sophisticated pattern with text overlays and adaptive frame rates:

```mermaid
sequenceDiagram
    participant Loop as Frame Loop
    participant Step as Simulation Steps
    participant Grab as grab_image_from_env()
    participant Zoom as zoom()
    participant Text as pad_text()
    participant VW as media.VideoWriter
    
    Loop->>Step: Execute N simulation steps
    Step->>Grab: Extract RGB from env
    Grab->>Zoom: Upscale (zoom_sz=4)
    Zoom->>Text: Add step count, speed
    Text->>VW: Add annotated frame
    VW->>VW: Write to video
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:343-372]()

## Adaptive Frame Rates

### Dynamic Steps Per Frame

Biomaker CA implements adaptive frame rates by varying the number of simulation steps between video frames:

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `n_frames` | Total video frames | 500-750 |
| `steps_per_frame` | Initial steps per frame | 1-4 |
| `when_to_double_speed` | Frame indices to double speed | `[100, 200, 300, 400, 500]` |
| `when_to_reset_speed` | Frame indices to reset speed | `[]` (typically unused) |
| `fps` | Video playback rate | 20 |

```mermaid
graph LR
    subgraph "Timeline Example"
        F0_100["Frames 0-99<br/>2 steps/frame"]
        F100_200["Frames 100-199<br/>4 steps/frame"]
        F200_300["Frames 200-299<br/>8 steps/frame"]
        F300_400["Frames 300-399<br/>16 steps/frame"]
        F400_500["Frames 400-499<br/>32 steps/frame"]
    end
    
    F0_100 --> F100_200
    F100_200 --> F200_300
    F200_300 --> F300_400
    F300_400 --> F400_500
```

**Rationale:** Early simulation dynamics are slow and interesting; later stages stabilize and can be sped up.

**Implementation:**
```python
steps_per_frame = 2
for i in range(n_frames):
    if i in when_to_double_speed:
        steps_per_frame *= 2
    for j in range(steps_per_frame):
        env, programs = step_env(...)  # Run simulation
    video.add_image(frame)  # Add one video frame
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:330-372]()

## Text Overlays and Annotations

### Biomaker CA Text Overlay

The `pad_text()` function adds informational text to video frames using OpenCV:

```mermaid
graph TB
    INPUT["Input Frame<br/>[H, W, 3]"]
    CALC["Calculate header height<br/>H//15, ensure even"]
    PAD["Pad white header<br/>np.concatenate"]
    TEXT["cv2.putText()<br/>Add annotation"]
    OUTPUT["Annotated Frame"]
    
    INPUT --> CALC
    CALC --> PAD
    PAD --> TEXT
    TEXT --> OUTPUT
```

**Configuration:**
- **Font:** `cv2.FONT_HERSHEY_SIMPLEX`
- **Position:** `(5, 15)` pixels from top-left
- **Scale:** `0.5`
- **Color:** Black `(0, 0, 0)`
- **Thickness:** `1`

**Typical Annotations:**
- Step count: `"Step {step}"`
- Speed multiplier: `"Speed: {steps_per_frame}x"`

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:88-100](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:343-346]()

### Growing CA Visual Enhancements

Growing CA adds fade effects to pool visualizations:

```python
fade = np.linspace(1.0, 0.0, 72)
tiled_pool[:, :72] += (-tiled_pool[:, :72] + ones[None, :, None]) * fade[None, :, None]
```

This creates gradual fade-to-white borders on the edges of tiled pool visualizations.

**Sources:** [notebooks/growing_ca.ipynb:347-352]()

## System-Specific Integration

### Growing CA Video Generation

Growing CA generates three types of videos:

| Video Type | Purpose | Source |
|------------|---------|--------|
| **Training Progress** | Shows checkpoints at 100, 500, 1000, 4000 steps | Lines 496-513 |
| **Training Batches** | Sequence of saved batch images | Lines 525-528 |
| **Pool Contents** | Evolution of the sample pool | Lines 540-543 |
| **Teaser** | Demonstration with growth and damage | Lines 610-643 |

**Sources:** [notebooks/growing_ca.ipynb:496-643]()

### Texture CA Video Generation

Texture CA uses the pool-based training visualization but also supports seamless loops via `LoopWriter` for artistic texture demonstrations.

**Sources:** [notebooks/texture_nca_pytorch.ipynb:185-204]()

### Biomaker CA Video Generation

Biomaker CA focuses on long-duration evolutionary simulations with:
- Adaptive frame rates to cover thousands of steps
- Text overlays showing current step and speed
- Integration with the `mediapy` library for cleaner API
- Support for even-sized frames to ensure video codec compatibility

**Frame Size Constraint:**
```python
zoom_sz = 4  # Must result in even dimensions
# The code ensures header height is even to preserve even total size
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:318-372]()

## Common Video Generation Workflow

```mermaid
graph TB
    START["Start Video Generation"]
    INIT["Initialize VideoWriter<br/>with filename, fps"]
    LOOP_START["Begin Frame Loop"]
    SIM["Execute Simulation<br/>or Training Steps"]
    RENDER["Render State to RGB<br/>Apply utilities (zoom, text)"]
    ADD["Add Frame to Video<br/>writer.add(frame)"]
    CHECK{"More<br/>Frames?"}
    CLOSE["Close VideoWriter<br/>Finalize video file"]
    END["Video File Ready"]
    
    START --> INIT
    INIT --> LOOP_START
    LOOP_START --> SIM
    SIM --> RENDER
    RENDER --> ADD
    ADD --> CHECK
    CHECK -->|Yes| SIM
    CHECK -->|No| CLOSE
    CLOSE --> END
```

**Sources:** [notebooks/growing_ca.ipynb:507-513](), [notebooks/texture_nca_pytorch.ipynb:397-407](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:357-372]()

---

# Page: Training Pool Strategies

# Training Pool Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/growing_ca/planaria2_48.png](assets/growing_ca/planaria2_48.png)
- [assets/mnist_ca/models.zip](assets/mnist_ca/models.zip)
- [notebooks/growing_ca.ipynb](notebooks/growing_ca.ipynb)
- [notebooks/mnist_ca.ipynb](notebooks/mnist_ca.ipynb)
- [notebooks/texture_nca_pytorch.ipynb](notebooks/texture_nca_pytorch.ipynb)
- [notebooks/texture_nca_tf2.ipynb](notebooks/texture_nca_tf2.ipynb)
- [opensource/CONTRIBUTING.md](opensource/CONTRIBUTING.md)

</details>



## Purpose and Scope

This page documents the `SamplePool` pattern and pool-based training strategies used across the Neural Cellular Automata systems (Growing CA, Texture CA, and MNIST CA) to maintain diverse training samples and enable curriculum learning. The pool-based approach addresses the challenge of training CA models that need to handle varied states and recover from damage or perturbations.

For JAX performance optimization patterns used in the Biomaker CA system, see [JAX Performance Optimization](#8.1). For video generation utilities that visualize pool contents during training, see [Video Generation and Visualization](#8.2).

---

## SamplePool Class Architecture

The `SamplePool` class provides a parent-child relationship pattern that allows batch sampling from a pool of training states and committing updated states back to the pool after training.

```mermaid
graph TB
    subgraph "SamplePool Pattern"
        Parent["Parent Pool<br/>(full pool state)"]
        Child["Child Batch<br/>(sampled subset)"]
        
        Parent -->|"sample(n)"| Child
        Child -->|"commit()"| Parent
    end
    
    subgraph "Pool Contents"
        SlotX["Slot: x<br/>(CA states)"]
        SlotY["Slot: y<br/>(optional labels)"]
        SlotOther["Slot: ...<br/>(arbitrary data)"]
    end
    
    Parent -.-> SlotX
    Parent -.-> SlotY
    Parent -.-> SlotOther
```

**Core Implementation**

The `SamplePool` class stores arbitrary data slots (typically CA states) and supports random sampling with parent-child tracking:

[notebooks/growing_ca.ipynb:293-313]()
[notebooks/mnist_ca.ipynb:408-428]()

**Key Design Features:**

| Feature | Description |
|---------|-------------|
| **Flexible Slots** | Accepts arbitrary keyword arguments as data slots (e.g., `x=states, y=labels`) |
| **Parent Tracking** | Child batches maintain `_parent` and `_parent_idx` references |
| **Random Sampling** | `sample(n)` selects n random indices without replacement |
| **In-place Updates** | `commit()` writes child data back to parent at original indices |

Sources: [notebooks/growing_ca.ipynb:293-313](), [notebooks/mnist_ca.ipynb:408-428]()

---

## Three Training Strategies

The Neural CA systems implement three distinct pool-based training strategies, each with different complexity-robustness tradeoffs.

```mermaid
graph LR
    subgraph "1. Naive Strategy"
        N1["No Pool"]
        N2["Fresh seed<br/>each batch"]
        N3["Fast convergence<br/>Low robustness"]
        
        N1 --> N2 --> N3
    end
    
    subgraph "2. Persistent Strategy"
        P1["Static Pool"]
        P2["Reuse evolved states"]
        P3["Better diversity<br/>No damage training"]
        
        P1 --> P2 --> P3
    end
    
    subgraph "3. Mutating Strategy"
        M1["Dynamic Pool"]
        M2["Apply damage/noise"]
        M3["High robustness<br/>Recovery abilities"]
        
        M1 --> M2 --> M3
    end
```

**Strategy Configuration**

The strategy is selected via configuration parameters:

[notebooks/growing_ca.ipynb:163-174]()
[notebooks/mnist_ca.ipynb:286-304]()

| Strategy | `USE_PATTERN_POOL` | `MUTATE_POOL` / `DAMAGE_N` | Characteristics |
|----------|-------------------|---------------------------|-----------------|
| **Naive** | `False` | `False` / `0` | Fresh seed every batch, fastest but least robust |
| **Persistent** | `True` | `False` / `0` | Reuses pool states, maintains diversity |
| **Mutating** | `True` | `True` / `> 0` | Applies damage/mutations, highest robustness |

Sources: [notebooks/growing_ca.ipynb:163-174](), [notebooks/mnist_ca.ipynb:286-304]()

---

## Curriculum Learning Mechanisms

Pool-based training enables several curriculum learning techniques that progressively increase task difficulty.

### Loss-Based Sample Selection

Batches prioritize high-loss samples to focus training on challenging cases:

[notebooks/growing_ca.ipynb:446-451]()

```mermaid
graph TD
    Sample["batch = pool.sample(BATCH_SIZE)"]
    Eval["loss_rank = loss_f(x0).argsort()[::-1]"]
    Sort["x0 = x0[loss_rank]"]
    Reset["x0[:1] = seed"]
    
    Sample --> Eval --> Sort --> Reset
```

**Process:**
1. Sample batch from pool
2. Compute loss for each sample
3. Sort samples by descending loss (worst first)
4. Reset one sample to seed for exploration
5. Apply damage to worst samples (if using mutating strategy)

Sources: [notebooks/growing_ca.ipynb:446-451]()

### Damage Application

The Growing CA and MNIST CA systems apply circular damage masks to worst-performing samples:

[notebooks/growing_ca.ipynb:316-323]()
[notebooks/growing_ca.ipynb:452-454]()

```mermaid
graph TB
    Generate["make_circle_masks(DAMAGE_N, h, w)"]
    Apply["damage = 1.0 - masks"]
    Multiply["x0[-DAMAGE_N:] *= damage"]
    
    Generate --> Apply --> Multiply
    
    subgraph "Circular Mask Generation"
        Center["Random center (x, y)"]
        Radius["Random radius r"]
        Distance["distance = sqrt((x-cx)² + (y-cy)²)"]
        Mask["mask = distance < r"]
    end
```

The `make_circle_masks` function creates random circular regions to zero out, forcing the CA to learn regeneration capabilities.

Sources: [notebooks/growing_ca.ipynb:316-323](), [notebooks/growing_ca.ipynb:452-454]()

### Noise Injection (MNIST CA)

MNIST CA adds optional Gaussian noise during forward passes to improve robustness:

[notebooks/mnist_ca.ipynb:349-354]()

This noise is applied as a residual to the state update, with configurable manual noise for reproducibility.

Sources: [notebooks/mnist_ca.ipynb:349-354]()

---

## Training Loop Integration

The pool-based training loop follows a consistent pattern across all three Neural CA systems:

```mermaid
sequenceDiagram
    participant Pool as Pool State
    participant Batch as Sample Batch
    participant Model as CA Model
    participant Optimizer as Optimizer
    
    loop Training Iterations
        Pool->>Batch: sample(BATCH_SIZE)
        
        alt USE_PATTERN_POOL
            Batch->>Batch: loss_rank = loss_f(x0).argsort()
            Batch->>Batch: x0 = x0[loss_rank]
            Batch->>Batch: x0[:1] = seed
            
            alt DAMAGE_N > 0
                Batch->>Batch: apply damage masks
            end
        else Naive Strategy
            Batch->>Batch: x0 = repeat(seed, BATCH_SIZE)
        end
        
        Batch->>Model: x = ca(x0) for iter_n steps
        Model->>Optimizer: loss, grads = compute_loss(x)
        Optimizer->>Model: apply_gradients()
        
        alt USE_PATTERN_POOL
            Batch->>Pool: commit() updated states
        end
    end
```

**Growing CA Training Loop:**

[notebooks/growing_ca.ipynb:445-475]()

Key steps:
1. Sample batch (or create fresh seeds if naive)
2. Apply loss ranking and damage (if using pool)
3. Run CA for variable number of steps (64-96)
4. Compute loss and gradients
5. Commit updated states back to pool

**MNIST CA Training Loop:**

[notebooks/mnist_ca.ipynb:568-614]()

Similar pattern but with classification-specific loss functions and optional noise injection.

Sources: [notebooks/growing_ca.ipynb:445-475](), [notebooks/mnist_ca.ipynb:568-614]()

---

## Pool Initialization and Size

Pool size is a critical hyperparameter balancing diversity and memory usage:

| System | Pool Size | Batch Size | Ratio |
|--------|-----------|------------|-------|
| **Growing CA** | 1024 | 8 | 128:1 |
| **MNIST CA** | 160 (16×10) | 16 | 10:1 |
| **Texture CA (PyTorch)** | 256 | varies | varies |

**Growing CA Initialization:**

[notebooks/growing_ca.ipynb:417]()

```python
pool = SamplePool(x=np.repeat(seed[None, ...], POOL_SIZE, 0))
```

All pool samples start as identical seed states (single pixel with alpha=1.0 at center). During training, the pool diversifies as different samples evolve along different trajectories.

**MNIST CA Initialization:**

[notebooks/mnist_ca.ipynb:555-557]()

```python
x_pool = model.initialize(x_train[:POOL_SIZE])
pool = SamplePool(x=x_pool, y_pic=y_train_pic[:POOL_SIZE])
```

MNIST CA initializes the pool with actual training images (grayscale inputs) plus their 10-dimensional label encodings.

Sources: [notebooks/growing_ca.ipynb:417](), [notebooks/mnist_ca.ipynb:555-557]()

---

## Pool Visualization and Monitoring

Pool contents are periodically visualized to monitor training progress and diversity:

```mermaid
graph TB
    subgraph "Visualization Pipeline"
        Pool["Pool States"]
        Convert["to_rgb(pool.x[:49])"]
        Tile["tile2d()"]
        Fade["apply_fade_borders()"]
        Save["imwrite('train_log/step_pool.jpg')"]
        
        Pool --> Convert --> Tile --> Fade --> Save
    end
    
    subgraph "Growing CA Specific"
        G1["classify_and_color(ca, pool.x)"]
    end
    
    subgraph "MNIST CA Specific"
        M1["color_labels(x, y_pic)"]
    end
```

**Growing CA Pool Visualization:**

[notebooks/growing_ca.ipynb:345-353]()

Creates a 7×7 tiled grid (49 samples) with faded borders for aesthetic presentation.

**MNIST CA Pool Visualization:**

[notebooks/mnist_ca.ipynb:465-473]()

Uses `classify_and_color()` to show classification predictions as colors, providing visual feedback on model performance.

**Visualization Frequency:**
- Pool contents saved every 10 steps
- Batch before/after saved every 100 steps
- Checkpoints exported every 100 steps

Sources: [notebooks/growing_ca.ipynb:345-353](), [notebooks/mnist_ca.ipynb:465-473](), [notebooks/growing_ca.ipynb:467-473]()

---

## Comparison: TensorFlow vs PyTorch Implementations

The Texture CA system has both TensorFlow 2 and PyTorch implementations with slightly different pool management:

| Aspect | Growing/MNIST CA (TF2) | Texture CA (PyTorch) |
|--------|----------------------|---------------------|
| Pool Class | `SamplePool` with slots | Direct tensor management |
| Initialization | `SamplePool(x=...)` | `ca.seed(256)` |
| Storage | NumPy arrays | PyTorch tensors on GPU |
| Sampling | Random choice without replacement | Implicit batching |
| Gradient Context | N/A (pool is frozen) | `with torch.no_grad():` |

**PyTorch Pool Initialization:**

[notebooks/texture_nca_pytorch.ipynb:382-383]()

```python
with torch.no_grad():
    pool = ca.seed(256)
```

The PyTorch version stores pool tensors directly on GPU and uses `torch.no_grad()` context to prevent gradient tracking during pool operations.

Sources: [notebooks/texture_nca_pytorch.ipynb:382-383](), [notebooks/growing_ca.ipynb:293-313]()

---

## Benefits and Trade-offs

**Advantages of Pool-Based Training:**

1. **Diversity Maintenance:** Pool prevents mode collapse by maintaining multiple evolved states
2. **Curriculum Learning:** Damage and loss ranking create progressive difficulty
3. **Robustness:** Models learn to recover from perturbations and incomplete states
4. **Efficiency:** Reusing evolved states reduces wasted computation on easy cases

**Trade-offs:**

| Strategy | Training Speed | Memory Usage | Robustness | Implementation Complexity |
|----------|---------------|--------------|------------|--------------------------|
| Naive | Fastest | Lowest | Low | Trivial |
| Persistent | Medium | Medium | Medium | Simple |
| Mutating | Slowest | Medium | Highest | Moderate |

**Memory Considerations:**

Pool memory = `POOL_SIZE × height × width × channels × dtype_size`

For Growing CA: `1024 × 72 × 72 × 16 × 4 bytes ≈ 340 MB`

Sources: [notebooks/growing_ca.ipynb:163](), [notebooks/mnist_ca.ipynb:292]()

---

## Implementation Variants

### Growing CA: Regeneration Training

[notebooks/growing_ca.ipynb:168-174]()

Three experiment types with different damage strategies:
- **Growing (0):** No pool, no damage - learns to grow from seed
- **Persistent (1):** Pool without damage - maintains pattern stability  
- **Regenerating (2):** Pool with 3 damage samples - learns repair

### MNIST CA: Classification Stability

[notebooks/mnist_ca.ipynb:299-304]()

Three model types with progressive robustness:
- **Naive (1):** No pool - fast but fragile classification
- **Persistent (2):** Pool without mutation - stable classification
- **Mutating (3):** Pool with noise injection - robust to input changes

Sources: [notebooks/growing_ca.ipynb:168-174](), [notebooks/mnist_ca.ipynb:299-304]()

---

## Key Takeaways

1. **SamplePool** provides a reusable pattern for maintaining training state diversity across epochs
2. **Loss ranking** implements curriculum learning by prioritizing difficult samples
3. **Damage application** teaches regeneration and recovery capabilities
4. **Pool size** should be 10-100× larger than batch size for sufficient diversity
5. **Mutating strategies** trade training speed for robustness and generalization

The pool-based approach is essential for training Neural CA models that must operate robustly over many timesteps and recover from perturbations—capabilities that emerge from the curriculum learning mechanisms rather than from architectural constraints.

Sources: [notebooks/growing_ca.ipynb:293-475](), [notebooks/mnist_ca.ipynb:408-614](), [notebooks/texture_nca_pytorch.ipynb:382-383]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/growing_ca/planaria2_48.png](assets/growing_ca/planaria2_48.png)
- [notebooks/growing_ca.ipynb](notebooks/growing_ca.ipynb)
- [opensource/CONTRIBUTING.md](opensource/CONTRIBUTING.md)
- [self_organising_systems/biomakerca/display_utils.py](self_organising_systems/biomakerca/display_utils.py)
- [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb](self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb)
- [self_organising_systems/biomakerca/extensions/eruption.py](self_organising_systems/biomakerca/extensions/eruption.py)
- [setup.py](setup.py)

</details>



This page provides practical instructions for new users to install the repository, run their first experiments, and understand the output artifacts. It covers the initial setup process and provides pointers to key notebooks organized by research interest.

For detailed documentation of specific systems after getting started, see:
- Biomaker CA core concepts: [Environment System](#2.1), [Agent Logic](#2.2), [Simulation Engine](#2.3)
- Neural CA systems: [Growing CA](#6.1), [Texture CA](#6.2), [MNIST CA](#6.3)
- Evolution experiments: [Small Worlds Evolution](#3.1), [End-to-End Meta-Evolution](#3.2)

---

## Installation and Setup

### System Requirements

The repository contains multiple independent research systems with different framework dependencies:

| System | Framework | Hardware | GPU Required |
|--------|-----------|----------|--------------|
| Biomaker CA | JAX, Haiku, EvoJAX | CPU/GPU | Recommended for evolution |
| Growing CA | TensorFlow 2.x | CPU/GPU | Recommended for training |
| Texture CA | PyTorch | CPU/GPU | Recommended for training |
| MNIST CA | TensorFlow 2.x | CPU/GPU | Recommended for training |
| Transformer ICL | JAX | CPU/GPU | Recommended |
| μNCA | JAX or PyTorch | CPU/GPU | Optional |

Sources: [setup.py:1-24]()

### Installation Methods

**Method 1: Install from GitHub (Biomaker CA - Stable Version)**

For the Biomaker CA system with version pinning:

```bash
pip install --upgrade -e git+https://github.com/google-research/self-organising-systems.git@biomaker-v1.0.0#egg=self_organising_systems&subdirectory=biomakerca
```

This installs the tagged version `biomaker-v1.0.0` which is consistent with the original paper.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:49-54]()

**Method 2: Clone and Install (Development)**

For development or accessing all systems:

```bash
git clone https://github.com/google-research/self-organising-systems.git
cd self-organising-systems
pip install -e .
```

This installs the base package with core dependencies (`evojax`, `mediapy`).

Sources: [setup.py:6-24]()

**Method 3: Notebook-Specific Installation**

Individual notebooks (especially Neural CA systems) include their own installation cells with specific version requirements. Run the installation cell at the top of each notebook.

Sources: [notebooks/growing_ca.ipynb:44-73]()

### Verify Installation

After installation, verify by importing core modules:

```python
# For Biomaker CA
from self_organising_systems.biomakerca import environments as evm
from self_organising_systems.biomakerca.agent_logic import BasicAgentLogic
from self_organising_systems.biomakerca.step_maker import step_env

# Check JAX availability
import jax
print(f"JAX devices: {jax.devices()}")
```

---

## Entry Points by Research Interest

The repository provides different starting notebooks depending on your research focus:

### Research Interest Decision Tree

```mermaid
graph TD
    START["New User:<br/>What interests you?"]
    
    START --> BIO["Evolutionary Biology<br/>Self-Organization"]
    START --> PATTERN["Pattern Generation<br/>Neural CA"]
    START --> ML["Meta-Learning<br/>In-Context Learning"]
    
    BIO --> BIO_Q["What aspect?"]
    BIO_Q --> BIO_RUN["Quick Demo<br/>→ run_configuration.ipynb"]
    BIO_Q --> BIO_EVO["Automated Evolution<br/>→ e2e_evolution.ipynb"]
    BIO_Q --> BIO_INT["Interactive Selection<br/>→ interactive_evolution.ipynb"]
    BIO_Q --> BIO_EXT["Environment Extensions<br/>→ eruption.py"]
    
    PATTERN --> PAT_Q["What task?"]
    PAT_Q --> PAT_GROW["Growing Patterns<br/>→ growing_ca.ipynb"]
    PAT_Q --> PAT_TEX["Texture Synthesis<br/>→ texture_nca_pytorch.ipynb"]
    PAT_Q --> PAT_CLASS["Classification<br/>→ mnist_ca.ipynb"]
    
    ML --> TRANS["Transformer ICL<br/>→ transformers_learn_icl_by_gd/"]
```

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:1-402](), [notebooks/growing_ca.ipynb:1-150]()

### Notebook Quick Reference

| Research Goal | Notebook Path | Key Concepts | Estimated Runtime |
|--------------|---------------|--------------|-------------------|
| **Basic Biomaker CA** | `biomakerca/examples/notebooks/run_configuration.ipynb` | Configuration, simulation, evaluation | 5-10 min |
| **PGPE Meta-Evolution** | `biomakerca/examples/notebooks/e2e_evolution.ipynb` | Fitness functions, automated evolution | 30-60 min |
| **Small Worlds Evolution** | `biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb` | Cross-environment adaptation | 30-60 min |
| **Petri Dish Evolution** | `biomakerca/examples/notebooks/petri_evolution.ipynb` | Constrained environments | 30-60 min |
| **Interactive Evolution** | `biomakerca/examples/notebooks/interactive_evolution.ipynb` | Human-in-the-loop selection | 20-40 min |
| **Growing Neural CA** | `notebooks/growing_ca.ipynb` | Pattern self-assembly, damage recovery | 60-120 min training |
| **Texture Neural CA** | `notebooks/texture_nca_pytorch.ipynb` | Style transfer, VGG loss | 60-120 min training |
| **MNIST Neural CA** | `notebooks/mnist_ca.ipynb` | Self-classifying CA | 60-120 min training |

---

## Running Your First Experiment: Biomaker CA

This walkthrough uses `run_configuration.ipynb` as it demonstrates core Biomaker CA concepts with minimal setup.

### Step 1: Import Core Modules

```python
from self_organising_systems.biomakerca import environments as evm
from self_organising_systems.biomakerca.agent_logic import BasicAgentLogic
from self_organising_systems.biomakerca.mutators import BasicMutator
from self_organising_systems.biomakerca.step_maker import step_env
from self_organising_systems.biomakerca.display_utils import zoom

import jax.random as jr
import jax.numpy as jp
from jax import vmap, jit
import mediapy as media
```

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:64-86]()

### Step 2: Select Configuration and Agent Type

```python
# Choose a predefined environment configuration
ec_id = "persistence"  # Options: 'persistence', 'pestilence', 'collaboration', 'sideways'
env_width_type = "landscape"  # Options: 'wide', 'landscape', 'square', 'petri'

# Get environment and configuration
env_and_config = evm.get_env_and_config(ec_id, width_type=env_width_type)
st_env, config = env_and_config

# Choose agent model complexity
agent_model = "extended"  # Options: 'minimal', 'extended'
agent_logic = BasicAgentLogic(config, minimal_net=agent_model=="minimal")

# Choose mutation strategy
mutator = BasicMutator(sd=1e-3, change_perc=0.2)
```

The `ec_id` parameter selects one of four predefined challenge environments:
- `persistence`: Agents must maintain population over time
- `pestilence`: Rapid environmental changes test adaptability
- `collaboration`: Rewards cooperative behaviors
- `sideways`: Gravity acts sideways, testing spatial adaptation

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:122-136]()

### Step 3: Initialize Agent Programs

```python
key = jr.PRNGKey(42)
N_MAX_PROGRAMS = 128  # Maximum number of unique organisms

# Initialize programs (agent "DNA")
ku, key = jr.split(key)
programs = vmap(agent_logic.initialize)(jr.split(ku, N_MAX_PROGRAMS))

# Initialize mutator state for each program
ku, key = jr.split(key)
programs = vmap(mutator.initialize)(jr.split(ku, programs.shape[0]), programs)
```

The `programs` array contains the neural network parameters for each agent type. The shape is `[N_MAX_PROGRAMS, program_size]` where `program_size` depends on `agent_logic.config`.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:236-238]()

### Step 4: Run Simulation and Generate Video

```python
n_frames = 500
steps_per_frame = 2
when_to_double_speed = [100, 200, 300, 400, 500]
fps = 20
zoom_sz = 4

env = st_env
step = 0

out_file = "video.mp4"
with media.VideoWriter(out_file, shape=(env[0].shape[0]*zoom_sz, env[0].shape[1]*zoom_sz), fps=fps, crf=18) as video:
    for i in range(n_frames):
        if i in when_to_double_speed:
            steps_per_frame *= 2
        
        for j in range(steps_per_frame):
            step += 1
            key, ku = jr.split(key)
            env, programs = step_env(
                ku, env, config, agent_logic, programs, 
                do_reproduction=True,
                mutate_programs=True, 
                mutator=mutator)
        
        # Capture frame
        frame_img = zoom(evm.grab_image_from_env(env, config), zoom_sz)
        video.add_image(frame_img)

media.show_video(media.read_video(out_file))
```

The simulation accelerates by doubling `steps_per_frame` at specified intervals, allowing long evolutionary timescales to be visualized efficiently.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:256-273]()

### Simulation Flow Diagram

```mermaid
graph LR
    INIT["Initialize:<br/>st_env, programs,<br/>config, agent_logic,<br/>mutator"]
    
    LOOP_START["For each frame"]
    
    STEP["step_env()<br/>Execute agents,<br/>physics, reproduction"]
    
    MUTATE["Mutate offspring<br/>using mutator"]
    
    UPDATE["Update env<br/>and programs"]
    
    CAPTURE["Capture frame:<br/>evm.grab_image_from_env()"]
    
    ZOOM["zoom() for<br/>visualization"]
    
    VIDEO["Add to<br/>media.VideoWriter"]
    
    INIT --> LOOP_START
    LOOP_START --> STEP
    STEP --> MUTATE
    MUTATE --> UPDATE
    UPDATE --> CAPTURE
    CAPTURE --> ZOOM
    ZOOM --> VIDEO
    VIDEO --> LOOP_START
```

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:242-273](), [self_organising_systems/biomakerca/step_maker.py]()

---

## Understanding Output Artifacts

### Video Output Structure

The simulation generates MP4 videos with the following characteristics:

| Property | Value | Controlled By |
|----------|-------|---------------|
| Format | MP4 (H.264) | `media.VideoWriter` |
| Frame Rate | 20 fps (typical) | `fps` parameter |
| Resolution | `(h*zoom_sz, w*zoom_sz)` | `zoom_sz` parameter |
| Compression | CRF 18 (high quality) | `crf` parameter |
| Color Encoding | RGB, material-type dependent | `config.etd.type_to_rgb_fn` |

**Frame Content:**
- Each pixel represents one grid cell
- Color indicates material type (AIR, EARTH, AGENT types)
- Brightness encodes cell state (energy, age, structural integrity)

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:256-258](), [self_organising_systems/biomakerca/display_utils.py:70-73]()

### Environment State Components

After running `step_env()`, the environment tuple contains:

```python
env = (type_grid, state_grid, agent_id_grid)

# type_grid: shape (h, w), dtype int32
# Each value maps to a material type (VOID=0, EARTH, AIR, AGENT_*, etc.)

# state_grid: shape (h, w, env_state_size), dtype float32
# Channels: [energy_0, energy_1, ..., age, integrity, specialization_progress, ...]

# agent_id_grid: shape (h, w), dtype uint32
# Maps each agent cell to its program index in the programs array
```

Sources: [self_organising_systems/biomakerca/environments.py]()

### Program (DNA) Structure

The `programs` array stores agent genotypes:

```python
# Shape: (N_MAX_PROGRAMS, program_size)
# For BasicAgentLogic with minimal_net=False:
#   program_size = number of neural network parameters
# For BasicMutator:
#   Each program also contains mutator state (mutation rates)

# Extract a living program after simulation:
aid_flat = env.agent_id_grid.flatten()
is_agent_flat = config.etd.is_agent_fn(env.type_grid).flatten().astype(jp.float32)
n_alive_per_id = jax.ops.segment_sum(is_agent_flat, aid_flat, num_segments=N_MAX_PROGRAMS)
alive_programs = programs[n_alive_per_id > 0]
```

Programs can be saved/loaded for future experiments or cross-environment testing.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:348-356]()

### Evaluation Metrics

The `evaluate_biome()` function computes fitness metrics:

```python
@jit
def evaluate_biome(key, st_env, config, agent_logic, mutator, n_steps, init_program=None):
    # Returns:
    # tot_agents_n: int - Sum of agent count over all steps
    # is_extinct: int - 1 if population died, 0 if survived
    pass
```

**Typical Usage:**
```python
n_steps = 1000
n_reps = 16  # Statistical repetitions

b_tot_agents_n, b_is_extinct = jit(vmap(partial(
    evaluate_biome, st_env=st_env, config=config, agent_logic=agent_logic,
    mutator=mutator, n_steps=n_steps)))(jr.split(key, n_reps), init_program=programs[0:n_reps])

print(f"Average agents: {b_tot_agents_n.mean():.1f}")
print(f"Extinction rate: {b_is_extinct.mean():.2%}")
```

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:300-327](), [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:358-366]()

---

## System-Specific Quick Starts

### Growing Neural CA

For pattern generation experiments:

```python
# Key setup from growing_ca.ipynb
TARGET_EMOJI = "🦎"
CHANNEL_N = 16
EXPERIMENT_TYPE = "Regenerating"  # Options: "Growing", "Persistent", "Regenerating"

# Load target
target_img = load_emoji(TARGET_EMOJI)

# Initialize model
ca = CAModel(channel_n=CHANNEL_N, fire_rate=0.5)

# Training loop with SamplePool
pool = SamplePool(x=np.repeat(seed[None, ...], POOL_SIZE, 0))
for i in range(8000):
    batch = pool.sample(BATCH_SIZE)
    x, loss = train_step(batch.x)
    batch.x[:] = x
    batch.commit()
```

**Output Artifacts:**
- Trained model weights: `train_log/XXXX` (TensorFlow checkpoint)
- Model JSON: `train_log/XXXX.json` (TensorFlow.js export)
- Video: Growing pattern over time

Sources: [notebooks/growing_ca.ipynb:158-176](), [notebooks/growing_ca.ipynb:225-268](), [notebooks/growing_ca.ipynb:430-476]()

### Texture Neural CA (PyTorch)

For texture synthesis:

```python
# Uses PyTorch instead of TensorFlow
import torch

# Load target texture
target_img = load_texture("path/to/texture.jpg")

# Initialize CA with perception
ca_model = CAModel(channel_n=16, fire_rate=0.5)

# VGG-based perceptual loss
style_loss = VGGPerceptualLoss()

# Training with sliced optimal transport
for step in range(training_steps):
    x = ca_model(x)
    loss = style_loss(x, target_img)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
```

**Output Artifacts:**
- PyTorch model: `.pth` checkpoint
- WebGL demo export: Custom format for browser
- Generated textures: PNG images

Sources: [notebooks/texture_nca_pytorch.ipynb]()

### Running Eruption Extension

For testing evolved agents against environmental catastrophes:

```python
from self_organising_systems.biomakerca.extensions import eruption

# Get eruption-specific configuration
config = eruption.get_eruption_config()

# Create eruption environment (includes LAVA and FIRE materials)
env = eruption.create_eruption_env(h=10, config=config)

# Load a pre-evolved program
init_program = jp.load("saved_dna.npy")

# Test with increasing lava frequency
eruption.test_freq_lava(
    key, env, config, init_program, agent_logic, mutator, zoom_sz=8)

# Or test with wave lava pattern
eruption.test_wave_lava(
    key, env, config, init_program, agent_logic, mutator, zoom_sz=8)
```

**Output Artifacts:**
- Video showing survival/extinction under lava stress
- Console output: Maximum survived lava frequency

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:246-252](), [self_organising_systems/biomakerca/extensions/eruption.py:374-464](), [self_organising_systems/biomakerca/extensions/eruption.py:467-577]()

---

## Common Configuration Patterns

### Adaptive Frame Rate for Long Simulations

```python
# Accelerate video as simulation progresses
when_to_double_speed = [100, 200, 300, 400, 500]  # Frame numbers
steps_per_frame = 2  # Initial speed

for frame_i in range(n_frames):
    if frame_i in when_to_double_speed:
        steps_per_frame *= 2
    
    for _ in range(steps_per_frame):
        env, programs = step_env(...)
```

This keeps video length manageable while capturing both early dynamics (slow) and late-stage evolution (fast).

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:227-229](), [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:260-263]()

### Custom Environment Configurations

```python
import copy

# Start with a base configuration
config = evm.get_env_and_config("persistence", width_type="petri").config

# Create a new copy (required for JIT recompilation)
config = copy.copy(config)

# Modify parameters
config.struct_integrity_cap = 100
config.max_lifetime = 500
config.dissipation_per_step = config.dissipation_per_step * 2

# If changing agent_state_size, also update env_state_size
config.agent_state_size = 4
config.env_state_size = config.agent_state_size + 4
```

**Important:** Creating a new config object triggers recompilation of JIT-compiled functions like `step_env`.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:168-192]()

### Extracting and Reusing Evolved Programs

```python
# After simulation, extract living programs
aid_flat = env.agent_id_grid.flatten()
is_agent_flat = config.etd.is_agent_fn(env.type_grid).flatten().astype(jp.float32)
n_alive_per_id = jax.ops.segment_sum(is_agent_flat, aid_flat, num_segments=N_MAX_PROGRAMS)
alive_programs = programs[n_alive_per_id > 0]

# Save for later use
jp.save("evolved_programs.npy", alive_programs)

# Load and use in new simulation
loaded_programs = jp.load("evolved_programs.npy")
programs = jp.repeat(loaded_programs[0:1], N_MAX_PROGRAMS, axis=0)
```

This enables transfer learning: evolve in one environment, test in another.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:348-356]()

---

## Troubleshooting Common Issues

### JAX Device Errors

**Problem:** `RuntimeError: No GPU/TPU found`

**Solution:** JAX defaults to CPU. To use GPU:
```bash
pip install --upgrade "jax[cuda]" -f https://storage.googleapis.com/jax-releases/jax_cuda_releases.html
```

Verify with:
```python
import jax
print(jax.devices())  # Should show [cuda(id=0)] or similar
```

### Out of Memory During Evolution

**Problem:** `RuntimeError: RESOURCE_EXHAUSTED: Out of memory`

**Solution:** Reduce parallelism:
```python
# In evolution experiments
n_reps = 8  # Instead of 16
POOL_SIZE = 512  # Instead of 1024 (for Neural CA)
```

Or enable XLA memory fraction:
```python
import os
os.environ['XLA_PYTHON_CLIENT_MEM_FRACTION'] = '0.8'
```

### Video Not Displaying in Notebook

**Problem:** `media.show_video()` shows no output

**Solution:** 
1. Check if file was created: `ls -lh video.mp4`
2. Use explicit display:
   ```python
   from IPython.display import Video
   Video("video.mp4", embed=True)
   ```
3. Verify mediapy installation: `pip install --upgrade mediapy`

### Slow Simulation Speed

**Problem:** Simulation runs slower than expected

**Solution:**
1. Ensure JIT compilation completed (first run is slow)
2. Check if running on GPU:
   ```python
   print(jax.default_backend())  # Should be 'gpu' or 'cuda'
   ```
3. Reduce environment size:
   ```python
   env_width_type = "petri"  # Smaller than "landscape"
   ```
4. Disable video generation for pure simulation:
   ```python
   # Run without video
   for i in range(n_steps):
       env, programs = step_env(...)
   ```

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:256-273]()

---

## Next Steps by Research Track

### For Evolutionary Biology Research

After completing `run_configuration.ipynb`:

1. **Automated Meta-Evolution**: [End-to-End Meta-Evolution](#3.2) - Use PGPE to evolve initial DNA
2. **Cross-Environment Testing**: [Small Worlds Evolution](#3.1) - Evolve in simple environments, test in complex ones
3. **Human-Guided Evolution**: [Interactive Evolution](#3.4) - Select interesting behaviors manually
4. **Understanding Evolution Mechanics**: [Mutation and Evolution](#2.4) - Deep dive into mutation strategies
5. **Custom Extensions**: [Eruption Extension](#4.1) - Add new materials and environmental challenges

### For Pattern Generation Research

After completing `growing_ca.ipynb`:

1. **Texture Synthesis**: [Texture Generation CA](#6.2) - Style transfer with Neural CA
2. **Classification Tasks**: [MNIST Classification CA](#6.3) - Self-organizing classifiers
3. **Minimal Implementation**: [μNCA](#6.4) - Understand core NCA mechanics
4. **Training Strategies**: [Training Pool Strategies](#8.3) - Curriculum learning patterns
5. **Web Deployment**: Export to TensorFlow.js for interactive demos

### For Meta-Learning Research

After completing Transformer ICL notebooks:

1. **Token Construction**: [Token Construction Experiments](#7.1) - Compare tokenization strategies
2. **Non-Linear Tasks**: [Non-Linear Regression Tasks](#7.2) - Test on harder problems
3. **Gradient Analysis**: Examine how transformers simulate gradient descent

### For System Architecture Understanding

To understand the codebase structure:

1. **Core Infrastructure**: [JAX Performance Optimization](#8.1) - Learn JIT, vmap, efficient computation
2. **Visualization Patterns**: [Video Generation and Visualization](#8.2) - Reusable video utilities
3. **Environment Design**: [Environment System](#2.1) - Create custom environments
4. **Agent Behavior**: [Agent Logic and Behavior](#2.2) - Design agent decision-making

---

## Key Code Entry Points Reference

| Component | Primary File | Key Function/Class |
|-----------|--------------|-------------------|
| **Biomaker Simulation** | `step_maker.py` | `step_env()` |
| **Environment Creation** | `environments.py` | `get_env_and_config()`, `EnvConfig` |
| **Agent Intelligence** | `agent_logic.py` | `BasicAgentLogic` |
| **Mutation** | `mutators.py` | `BasicMutator`, `RandomlyAdaptiveMutator` |
| **Fitness Evaluation** | Example notebooks | `evaluate_biome()` (defined in notebooks) |
| **Video Generation** | `display_utils.py` | `zoom()`, `add_text_to_img()` |
| **Growing CA Model** | `growing_ca.ipynb` | `CAModel` class |
| **Texture CA Model** | `texture_nca_pytorch.ipynb` | `CAModel` (PyTorch version) |
| **MNIST CA Model** | `mnist_ca.ipynb` | `CAModel` (classification) |
| **Eruption Extension** | `extensions/eruption.py` | `EruptionTypeDef`, `lava_cell_op()`, `fire_cell_op()` |
| **PGPE Meta-Evolution** | `e2e_evolution.ipynb`, `petri_evolution.ipynb` | Uses EvoJAX PGPE solver |

Sources: [self_organising_systems/biomakerca/step_maker.py](), [self_organising_systems/biomakerca/environments.py](), [self_organising_systems/biomakerca/agent_logic.py](), [self_organising_systems/biomakerca/mutators.py](), [self_organising_systems/biomakerca/display_utils.py](), [self_organising_systems/biomakerca/extensions/eruption.py:1-578](), [notebooks/growing_ca.ipynb:225-268]()

---

## Additional Resources

- **Repository README**: [README.md:1-6]() - Links to published articles
- **Original Biomaker CA Paper**: Referenced in notebook headers (arXiv:2307.09320)
- **Growing Neural CA Article**: http://distill.pub/2020/growing-ca
- **License**: Apache 2.0 - [LICENSE:1-202]()
- **Contributing Guidelines**: [opensource/CONTRIBUTING.md:1-29]()

For detailed technical documentation of each system component, refer to the specific wiki pages linked throughout this guide.