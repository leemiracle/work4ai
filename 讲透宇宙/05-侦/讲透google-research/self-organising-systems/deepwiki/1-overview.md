<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/self-organising-systems · page 1 Overview · fetched 2026-11-24 -->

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

