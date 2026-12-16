# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [rlds/__init__.py](rlds/__init__.py)

</details>



## Purpose and Scope

RLDS (Reinforcement Learning Datasets) is an ecosystem of tools and a Python library for storing, retrieving, and manipulating episodic data in the context of Sequential Decision Making, including Reinforcement Learning (RL), Learning from Demonstrations, Offline RL, and Imitation Learning. This document provides a high-level overview of the RLDS library architecture, core concepts, and how components interact.

For installation instructions, see [Installation](#2.1). For hands-on examples, see [Quick Start Tutorial](#2.2). For detailed information on specific components, see the respective sections on [Data Structures](#3.1), [Transformations](#5), and [TFDS Integration](#6).

**Sources:** [README.md:1-20]()

## System Architecture

RLDS consists of three primary layers: core data types, transformation operations, and TFDS integration. The library operates on datasets that conform to the RLDS format and provides tools to process and persist them.

```mermaid
graph TB
    subgraph "External Tools"
        EnvLogger["EnvLogger<br/>(Synthetic Data)"]
        RLDSCreator["RLDS Creator<br/>(Human Data)"]
        ExistingDS["Existing Datasets<br/>(D4RL, RLU, etc.)"]
    end
    
    subgraph "RLDS Core Library"
        subgraph "rlds Package"
            Types["rlds_types.py<br/>Episode, Step, BatchedEpisode<br/>OBSERVATION, ACTION, REWARD"]
            Meta["metadata/<br/>EPISODE_ID, AGENT_ID"]
            
            subgraph "Transformations"
                NestedOps["nested_ops.py<br/>map_nested_steps<br/>apply_nested_steps"]
                FlexBatch["flexible_batch.py<br/>batch operations"]
                DatasetOps["dataset_concat.py<br/>dataset_stats.py"]
                AlignOps["alignment.py<br/>shift_keys"]
            end
        end
        
        subgraph "TFDS Integration"
            ConfigGen["config_generator.py<br/>generate_config_from_spec"]
            Writer["episode_writer.py<br/>EpisodeWriter"]
        end
    end
    
    subgraph "Storage"
        TFDS["TensorFlow Datasets<br/>tf.data.Dataset"]
        LocalFiles["Local TFRecord Files<br/>episode_*.tfrecord"]
    end
    
    subgraph "Consumption"
        Training["ML Training Pipelines"]
        Analysis["Offline Analysis"]
    end
    
    EnvLogger --> Types
    RLDSCreator --> Types
    ExistingDS --> Types
    
    Types --> NestedOps
    Types --> FlexBatch
    Types --> DatasetOps
    Types --> AlignOps
    
    Types --> ConfigGen
    Types --> Writer
    
    NestedOps --> TFDS
    FlexBatch --> TFDS
    DatasetOps --> TFDS
    AlignOps --> TFDS
    
    Writer --> LocalFiles
    LocalFiles --> TFDS
    
    TFDS --> Training
    TFDS --> Analysis
```

**Sources:** [rlds/__init__.py:1-45](), [README.md:1-56](), Diagram 1, Diagram 2

## Core Components

### Data Types Module

The `rlds_types` module defines the fundamental data structures used throughout RLDS. All datasets must conform to these structures.

| Type | Definition | Purpose |
|------|------------|---------|
| `Episode` | Dictionary containing a `tf.data.Dataset` of steps and metadata | Represents a single episode of interaction |
| `Step` | Dictionary with fields like `observation`, `action`, `reward`, `is_first`, `is_last` | Represents a single timestep within an episode |
| `BatchedEpisode` | Batched version of Episode | For efficient processing of multiple episodes |
| `BatchedStep` | Batched version of Step | For efficient processing of multiple steps |

**Key Constants:**
- `STEPS` = "steps" - Key for accessing step dataset within an episode
- `OBSERVATION`, `ACTION`, `REWARD`, `DISCOUNT` - Standard step field names
- `IS_FIRST`, `IS_LAST`, `IS_TERMINAL` - Boolean flags for step state

**Sources:** [rlds/rlds_types.py](), [rlds/__init__.py:25-44](), [README.md:58-116]()

### Transformations Module

The transformations module provides operations for processing RLDS datasets. These are organized into specialized sub-modules:

```mermaid
graph LR
    RawData["Raw RLDS Dataset<br/>(Episodes or Steps)"]
    
    subgraph "Transformation Categories"
        Nested["nested_ops<br/>Episode-level processing"]
        Batch["flexible_batch<br/>Batching & windowing"]
        Dataset["dataset_concat<br/>dataset_stats<br/>Combination & analysis"]
        Align["alignment<br/>Field reordering"]
    end
    
    Processed["Processed Dataset"]
    
    RawData --> Nested
    RawData --> Batch
    RawData --> Dataset
    RawData --> Align
    
    Nested --> Processed
    Batch --> Processed
    Dataset --> Processed
    Align --> Processed
```

**Module Breakdown:**

| Module | Key Functions | Purpose |
|--------|---------------|---------|
| `nested_ops.py` | `map_nested_steps()`, `apply_nested_steps()`, `episode_length()` | Process hierarchical episode/step structures |
| `flexible_batch.py` | `batch()` | Create batches with auto-tuning, sliding windows |
| `dataset_concat.py` | `concatenate()`, `concat_if_terminal()` | Merge and combine datasets |
| `dataset_stats.py` | `mean_and_std()`, `sar_fields_mask()` | Compute statistics across datasets |
| `alignment.py` | `shift_keys()`, `add_alignment_to_step()` | Change data alignment (e.g., SAR to RSA) |
| `pattern.py` | `pattern_map()` | Create transitions using Reverb patterns |

**Sources:** [rlds/transformations/__init__.py](), [README.md:227-238](), Diagram 2, Diagram 3

### TFDS Integration Layer

RLDS integrates with TensorFlow Datasets for data persistence and loading. This layer automates configuration generation and provides high-level APIs for writing episodes.

```mermaid
graph TB
    RLDSData["RLDS Dataset<br/>(Episodes in memory)"]
    
    subgraph "Writing Path"
        ExtractFeature["extract_feature_from_data()<br/>Infer data spec"]
        GenConfig["generate_config_from_spec()<br/>Create DatasetConfig"]
        EpWriter["EpisodeWriter<br/>add_episode()"]
        SeqWriter["TFDS SequentialWriter"]
    end
    
    subgraph "Reading Path"
        BuilderDir["tfds.builder_from_directory()"]
        BuilderDirs["tfds.builder_from_directories()"]
        TFDSLoad["tfds.load()"]
    end
    
    Storage["TFRecord Shards<br/>Local or Catalog"]
    LoadedDS["tf.data.Dataset<br/>(RLDS format)"]
    
    RLDSData --> ExtractFeature
    ExtractFeature --> GenConfig
    GenConfig --> EpWriter
    EpWriter --> SeqWriter
    SeqWriter --> Storage
    
    Storage --> BuilderDir
    Storage --> BuilderDirs
    Storage --> TFDSLoad
    
    BuilderDir --> LoadedDS
    BuilderDirs --> LoadedDS
    TFDSLoad --> LoadedDS
```

**Sources:** [rlds/tfds/config_generator.py](), [rlds/tfds/episode_writer.py](), [README.md:172-223](), Diagram 4

## Dataset Format

RLDS datasets follow a two-level hierarchical structure: episodes containing steps.

### Episode Structure

An `Episode` is a dictionary with the following structure:

```python
{
  'steps': tf.data.Dataset,  # Dataset of Step dictionaries
  'episode_id': tf.Tensor,   # Optional: unique episode identifier
  'agent_id': tf.Tensor,     # Optional: agent identifier
  'environment_config': ..., # Optional: environment configuration
  # ... other optional metadata
}
```

### Step Structure

A `Step` is a dictionary with mandatory and optional fields:

**Mandatory Fields:**
- `is_first`: Boolean indicating first step of episode (contains initial state)
- `is_last`: Boolean indicating last step of episode

**Optional Fields:**
- `observation`: Current observation
- `action`: Action taken in current observation
- `reward`: Reward received after applying action
- `discount`: Discount factor
- `is_terminal`: Boolean indicating terminal state

**Data Alignment Convention:**

Data follows the dm_env convention where step `i` contains:
- `observation[i]`: The i-th observation
- `action[i]`: Action applied to `observation[i]`
- `reward[i]`: Reward from applying `action[i]` to `observation[i]`
- `discount[i]`: Discount for `reward[i]`

When `is_last=True`, the observation is final and `action`, `reward`, `discount` are invalid.
When `is_terminal=False` at episode end, the episode was truncated.

**Sources:** [README.md:57-116](), [rlds/rlds_types.py]()

## Data Flow Through RLDS

The typical workflow for using RLDS involves three stages: creation, transformation, and consumption.

```mermaid
graph LR
    subgraph "Stage 1: Creation"
        Env["RL Environment"]
        Human["Human Interaction"]
        Logger["EnvLogger"]
        Creator["RLDS Creator"]
        
        Env --> Logger
        Human --> Creator
    end
    
    subgraph "Stage 2: Storage"
        RLDSFormat["RLDS Episodes<br/>(in memory)"]
        Writer["EpisodeWriter"]
        TFRecords["TFRecord Files"]
        
        Logger --> RLDSFormat
        Creator --> RLDSFormat
        RLDSFormat --> Writer
        Writer --> TFRecords
    end
    
    subgraph "Stage 3: Loading"
        Builder["tfds.builder_from_directory()"]
        Dataset["tf.data.Dataset"]
        
        TFRecords --> Builder
        Builder --> Dataset
    end
    
    subgraph "Stage 4: Transformation"
        FlatMap["flatten()<br/>Episodes to Steps"]
        MapSteps["map_steps()<br/>Transform steps"]
        Batch["batch()<br/>Create windows"]
        Stats["mean_and_std()<br/>Compute statistics"]
        
        Dataset --> FlatMap
        FlatMap --> MapSteps
        MapSteps --> Batch
        Dataset --> Stats
    end
    
    subgraph "Stage 5: Consumption"
        MLPipeline["ML Training"]
        OfflineRL["Offline RL"]
        ImitationL["Imitation Learning"]
        
        Batch --> MLPipeline
        Batch --> OfflineRL
        Batch --> ImitationL
    end
```

**Sources:** [README.md:118-171](), Diagram 1, Diagram 4

## Ecosystem Tools

RLDS integrates with external tools for dataset generation:

| Tool | Purpose | Output |
|------|---------|--------|
| **EnvLogger** | Records agent-environment interactions | RLDS-compliant episodes with TFDS backend option |
| **RLDS Creator** | Captures human demonstrations | RLDS-compliant episodes from human interaction |
| **TFDS Converters** | Convert existing datasets | Transforms D4RL, RLU, etc. to RLDS format |

These tools produce data that conforms to the RLDS format and can be immediately used with the transformation library.

**Sources:** [README.md:9-16](), [README.md:118-171]()

## Available Datasets

RLDS is compatible with numerous existing datasets accessible through TFDS:

- **D4RL**: MuJoCo, Adroit, and AntMaze tasks
- **RL Unplugged**: DMLab, Atari, Real World RL, Locomotion, Control Suite
- **Robosuite**: Panda pick-place-can datasets
- **Robomimic**: Manipulation tasks
- **MuJoCo Locomotion**: SAC-generated datasets
- **MT Opt**: Multi-task robotics dataset

All datasets can be loaded using `tfds.load()` and are returned in RLDS format.

**Sources:** [README.md:32-54]()

## Library Organization

The RLDS package is organized as follows:

```
rlds/
├── __init__.py              # Public API exports
├── rlds_types.py            # Core data structures and constants
├── metadata/                # Metadata type definitions
│   └── metadata_types.py    # EPISODE_ID, AGENT_ID, etc.
├── transformations/         # Data processing operations
│   ├── __init__.py
│   ├── nested_ops.py        # Episode/step hierarchy operations
│   ├── flexible_batch.py    # Batching with auto-tuning
│   ├── dataset_concat.py    # Dataset combination
│   ├── dataset_stats.py     # Statistical operations
│   ├── alignment.py         # Data alignment transformations
│   ├── pattern.py           # Reverb pattern integration
│   ├── shape_ops.py         # Shape manipulation utilities
│   └── dataset_truncate.py  # Conditional truncation
└── tfds/                    # TensorFlow Datasets integration
    ├── config_generator.py  # Auto-generate TFDS configs
    └── episode_writer.py    # Write episodes to TFDS
```

**Sources:** [rlds/__init__.py:1-45](), Diagram 2, Diagram 5

## Package Dependencies

RLDS has minimal core dependencies and optional dependencies for full functionality:

**Core Dependencies (always required):**
- `absl-py`: Command-line and logging utilities
- `numpy`: Numerical computing

**Optional Dependencies (installed via `pip install rlds[tensorflow]`):**
- `tensorflow`: Machine learning framework
- `tensorflow-datasets`: Dataset catalog and loading
- `dm-reverb`: Experience replay (for pattern operations)

This dependency structure allows downstream projects to avoid version conflicts when using specific TensorFlow versions.

**Sources:** [pip_package/setup.py](), Diagram 5

## Getting Started

To begin using RLDS:

1. **Install the library**: See [Installation](#2.1) for detailed instructions
2. **Follow the tutorial**: Complete the [Quick Start Tutorial](#2.2) for basic operations
3. **Create or load a dataset**: Use [EnvLogger](#4.1), [RLDS Creator](#4.2), or load existing datasets
4. **Transform data**: Apply operations from the [Transformations](#5) module
5. **Use in training**: Feed processed data to your ML pipeline

For practical examples of common use cases, see:
- [Learning from Demonstrations](#8.1)
- [Offline Reinforcement Learning](#8.2)
- [Working with Existing Datasets](#8.3)

**Sources:** [README.md:22-30](), [README.md:172-223]()

## Additional Resources

- **Academic paper**: [RLDS: an Ecosystem to Generate, Share and Use Datasets in Reinforcement Learning](https://arxiv.org/abs/2111.02767)
- **Blog post**: [Google AI Blog announcement](https://ai.googleblog.com/2021/12/rlds-ecosystem-to-generate-share-and.html)
- **Colab tutorials**: Interactive notebooks in [rlds/examples/](https://github.com/google-research/rlds/tree/main/rlds/examples)
- **TFDS catalog**: [TensorFlow Datasets RL datasets](https://www.tensorflow.org/datasets/catalog/overview)

**Sources:** [README.md:18-30](), [README.md:340-354]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pip_package/rlds_version.py](pip_package/rlds_version.py)
- [pip_package/setup.py](pip_package/setup.py)
- [rlds/requirements.txt](rlds/requirements.txt)

</details>



This document provides an overview of the requirements and initial steps for working with RLDS. It explains the library's dependency structure, basic workflow patterns, and points you to detailed setup instructions.

For detailed installation procedures, see [Installation](#2.1). For a hands-on tutorial with code examples, see [Quick Start Tutorial](#2.2). For an introduction to RLDS's role in the RL ecosystem, see [Overview](#1).

## Purpose and Scope

This page helps you understand what you need to begin using RLDS and outlines the typical workflow for working with RL datasets. It covers:

- System requirements and dependencies
- The relationship between core and optional components
- Basic workflow from data generation to consumption
- Where to go next for detailed setup and examples

This page does not provide installation commands (see [Installation](#2.1)) or code examples (see [Quick Start Tutorial](#2.2)).

## System Requirements

RLDS is a Python library with minimal core dependencies, designed to work with or without TensorFlow depending on your use case.

### Core Dependencies

RLDS requires only two packages for basic operation:

| Package | Purpose | Required Version |
|---------|---------|-----------------|
| `absl-py` | Command-line flags and logging utilities | Latest |
| `numpy` | Numerical array operations | Latest |

These dependencies are automatically installed when you install RLDS via pip.

### Optional Dependencies

The full RLDS functionality requires TensorFlow ecosystem packages:

| Package | Purpose | When Needed |
|---------|---------|------------|
| `tensorflow` | ML framework and `tf.data` pipelines | Dataset transformations, TFDS integration |
| `tensorflow-datasets` | Dataset catalog and loading | Reading/writing RLDS datasets to TFDS format |
| `dm-reverb` | Experience replay system | Pattern-based transition generation |

**Sources:** [pip_package/setup.py:29-40](), [rlds/requirements.txt:1-5]()

## Dependency Architecture

The following diagram shows how RLDS's dependencies relate to its components:

```mermaid
graph TB
    subgraph "Core RLDS"
        Types["rlds.rlds_types<br/>Episode, Step, build_episode()"]
        Metadata["rlds.metadata<br/>EPISODE_ID, AGENT_ID"]
    end
    
    subgraph "Transformation Modules"
        NestedOps["rlds.transformations.nested_ops<br/>map_nested_steps()"]
        ShapeOps["rlds.transformations.shape_ops<br/>zeros_from_spec()"]
        DatasetOps["rlds.transformations.dataset_concat<br/>concatenate()"]
    end
    
    subgraph "TFDS Integration"
        ConfigGen["rlds.tfds.config_generator<br/>generate_config_from_spec()"]
        Writer["rlds.tfds.episode_writer<br/>EpisodeWriter"]
    end
    
    subgraph "Optional Features"
        PatternOps["rlds.transformations.pattern<br/>pattern_map()"]
    end
    
    subgraph "Dependencies"
        AbslPy["absl-py"]
        Numpy["numpy"]
        TF["tensorflow"]
        TFDS["tensorflow-datasets"]
        Reverb["dm-reverb"]
    end
    
    Types -->|requires| Numpy
    Types -->|requires| AbslPy
    
    NestedOps -->|requires| Types
    NestedOps -->|requires| TF
    ShapeOps -->|requires| Types
    ShapeOps -->|requires| TF
    DatasetOps -->|requires| Types
    DatasetOps -->|requires| TF
    
    ConfigGen -->|requires| Types
    ConfigGen -->|requires| TFDS
    Writer -->|requires| Types
    Writer -->|requires| TFDS
    
    PatternOps -->|requires| Types
    PatternOps -->|requires| Reverb
    PatternOps -->|requires| TF
    
    style Types fill:#f9f9f9
    style Dependencies fill:#f0f0f0
```

**Key Points:**

- **Core components** (`rlds_types`, `metadata`) depend only on `numpy` and `absl-py`
- **Transformation modules** require TensorFlow for `tf.data.Dataset` operations
- **TFDS integration** requires `tensorflow-datasets` for reading and writing
- **Reverb patterns** require `dm-reverb` for advanced transition generation

This architecture allows you to use RLDS data structures without TensorFlow, but you need TensorFlow for most practical operations.

**Sources:** [pip_package/setup.py:29-40](), [rlds/requirements.txt:1-5]()

## Installation Overview

RLDS can be installed via pip with different dependency configurations:

### Basic Installation
```bash
pip install rlds
```
Installs core dependencies only (`absl-py`, `numpy`). Use this if you only need the data structure definitions from `rlds_types`.

### Full Installation
```bash
pip install rlds[tensorflow]
```
Installs RLDS with all optional dependencies (`tensorflow`, `tensorflow-datasets`, `dm-reverb`). Recommended for most users.

### Version Information

The current RLDS version is defined in [pip_package/rlds_version.py:23-28]():
- Major version: 0
- Minor version: 1
- Patch version: 8
- Full version: 0.1.8

RLDS follows semantic versioning. Development versions append `.devYYYYMMDD` to the version string.

For detailed installation instructions including troubleshooting and development setup, see [Installation](#2.1).

**Sources:** [pip_package/setup.py:58-71](), [pip_package/rlds_version.py:23-28]()

## Basic Workflow

The typical workflow for using RLDS involves three stages: data generation, transformation, and consumption.

```mermaid
graph LR
    subgraph "Stage 1: Data Generation"
        Env["RL Environment"]
        Logger["EnvLogger or<br/>Manual Creation"]
        RLDSFormat["RLDS Format<br/>rlds_types.Episode"]
    end
    
    subgraph "Stage 2: Persistence (Optional)"
        Writer["episode_writer.EpisodeWriter"]
        TFDSFiles["TFDS Shards<br/>*.tfrecord files"]
        Loader["tfds.builder_from_directory()"]
    end
    
    subgraph "Stage 3: Loading & Processing"
        Dataset["tf.data.Dataset<br/>Episodes or Steps"]
        Transform["rlds.transformations<br/>map_nested_steps()<br/>batch()<br/>concatenate()"]
        Output["Processed Data<br/>Transitions, Statistics"]
    end
    
    subgraph "Stage 4: Consumption"
        Training["ML Training<br/>Policy Learning"]
        Analysis["Dataset Analysis<br/>Statistics, Visualization"]
    end
    
    Env --> Logger
    Logger --> RLDSFormat
    
    RLDSFormat -.->|optional| Writer
    Writer --> TFDSFiles
    TFDSFiles --> Loader
    Loader --> Dataset
    
    RLDSFormat -.->|direct use| Dataset
    
    Dataset --> Transform
    Transform --> Output
    
    Output --> Training
    Output --> Analysis
```

**Workflow Stages:**

1. **Data Generation**: Create RLDS-formatted episodes from environment interactions or other sources
   - Core type: `rlds.Episode` (defined in `rlds_types`)
   - Helper functions: `build_episode()`, `build_step()`

2. **Persistence (Optional)**: Save episodes to TFDS format for reuse
   - Writer class: `EpisodeWriter` from `rlds.tfds.episode_writer`
   - Output format: TFRecord shards in TFDS directory structure
   - Loading: Use `tfds.builder_from_directory()` or `tfds.load()`

3. **Loading & Processing**: Load data and apply transformations
   - Dataset type: `tf.data.Dataset` of episodes or steps
   - Transformation modules: `rlds.transformations.*`
   - Common operations: flattening, batching, mapping, concatenation

4. **Consumption**: Use processed data for training or analysis
   - ML training with TensorFlow or JAX
   - Dataset statistics and visualization

**Sources:** Derived from architecture diagrams and package structure

## Package Structure Overview

RLDS is organized into three main layers:

```mermaid
graph TB
    subgraph "Public API Layer"
        Init["rlds.__init__.py<br/>Aggregates and exports<br/>public symbols"]
    end
    
    subgraph "Core Layer"
        Types["rlds.rlds_types<br/>Episode, Step, BatchedStep<br/>OBSERVATION, ACTION, REWARD<br/>build_episode(), build_step()"]
        Meta["rlds.metadata<br/>EPISODE_ID, AGENT_ID<br/>ENVIRONMENT_CONFIG"]
    end
    
    subgraph "Processing Layer"
        TransInit["rlds.transformations<br/>Processing operations"]
        NestedOps["nested_ops.py"]
        FlexBatch["flexible_batch.py"]
        ShapeOps["shape_ops.py"]
        DatasetOps["dataset_concat.py"]
        StatsOps["dataset_stats.py"]
        TruncOps["dataset_truncate.py"]
        AlignOps["alignment.py"]
        PatternOps["pattern.py"]
    end
    
    subgraph "Integration Layer"
        ConfigGen["rlds.tfds.config_generator<br/>generate_config_from_spec()"]
        Writer["rlds.tfds.episode_writer<br/>EpisodeWriter"]
    end
    
    Init --> Types
    Init --> Meta
    Init --> TransInit
    
    TransInit --> NestedOps
    TransInit --> FlexBatch
    TransInit --> ShapeOps
    TransInit --> DatasetOps
    TransInit --> StatsOps
    TransInit --> TruncOps
    TransInit --> AlignOps
    TransInit --> PatternOps
    
    NestedOps --> Types
    FlexBatch --> Types
    DatasetOps --> Types
    StatsOps --> Types
    TruncOps --> Types
    AlignOps --> Types
    PatternOps --> Types
    
    ConfigGen --> Types
    Writer --> Types
```

**Layer Descriptions:**

| Layer | Module Path | Purpose |
|-------|-------------|---------|
| **Public API** | `rlds.__init__.py` | Single import point for all public symbols |
| **Core** | `rlds.rlds_types`, `rlds.metadata` | Data structure definitions and constants |
| **Processing** | `rlds.transformations.*` | 8 specialized transformation modules |
| **Integration** | `rlds.tfds.*` | TFDS reading and writing utilities |

All transformation modules depend on the core layer, establishing `rlds_types` as the foundation of the library.

For detailed module documentation, see [Core Concepts](#3) and [Data Transformations](#5).

**Sources:** Derived from architecture diagrams and import structure

## Typical Import Patterns

When using RLDS, you typically import from three locations:

```python
# Core data structures and constants
import rlds
# Access: rlds.Episode, rlds.Step, rlds.OBSERVATION, rlds.ACTION, etc.

# Transformations (if using processing operations)
from rlds import transformations
# Access: transformations.map_nested_steps(), transformations.batch(), etc.

# TFDS integration (if reading/writing datasets)
from rlds.tfds import episode_writer, config_generator
# Access: episode_writer.EpisodeWriter, config_generator.generate_config_from_spec()
```

The main `rlds` package re-exports core symbols from `rlds_types` and `metadata`, providing a clean top-level API.

**Note:** These import patterns are shown for illustration only. For working code examples, see [Quick Start Tutorial](#2.2).

## Next Steps

Now that you understand RLDS's structure and dependencies:

1. **Install RLDS**: Follow the detailed instructions in [Installation](#2.1)
2. **Try the Tutorial**: Work through the hands-on examples in [Quick Start Tutorial](#2.2)
3. **Learn Core Concepts**: Understand the data structures in [Core Concepts](#3)
4. **Explore Transformations**: See the processing capabilities in [Data Transformations](#5)

For specific use cases:
- **Creating datasets**: See [Creating Datasets](#4)
- **Working with TFDS**: See [TFDS Integration](#6)
- **Learning from demonstrations**: See [Practical Examples](#8.1)

**Sources:** Derived from table of contents and package structure

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pip_package/setup.py](pip_package/setup.py)
- [rlds/requirements.txt](rlds/requirements.txt)

</details>



This page provides instructions for installing RLDS and managing its dependencies. It covers standard installation via PyPI, optional component installation, and development setup from source. For information about basic RLDS usage after installation, see [Quick Start Tutorial](#2.2).

## Purpose and Scope

This document describes:
- System requirements and compatibility
- Installation methods (PyPI, source)
- Dependency management strategy
- Verification procedures
- Common installation issues

## System Requirements

RLDS requires the following environment:

| Requirement | Specification |
|------------|---------------|
| Operating System | Linux (POSIX-compliant) |
| Python Version | Python 3.8 or higher |
| Core Dependencies | `absl-py`, `numpy` |
| Optional Dependencies | `tensorflow`, `tensorflow-datasets`, `dm-reverb` |

**Sources:** [pip_package/setup.py:78-80](), [pip_package/setup.py:29-40]()

## Dependency Architecture

RLDS uses a split dependency model to prevent version conflicts in downstream projects:

```mermaid
graph TB
    subgraph "Package: rlds"
        RLDSCore["rlds core package<br/>(rlds/__init__.py)"]
    end
    
    subgraph "Core Dependencies (install_requires)"
        AbslPy["absl-py<br/>Command-line utilities & logging"]
        Numpy["numpy<br/>Array operations"]
    end
    
    subgraph "Optional Dependencies (extras_require['tensorflow'])"
        TF["tensorflow<br/>ML framework"]
        TFDS["tensorflow-datasets<br/>Dataset catalog & loading"]
        Reverb["dm-reverb<br/>Experience replay patterns"]
    end
    
    subgraph "RLDS Modules"
        Types["rlds.rlds_types<br/>Episode & Step definitions"]
        Trans["rlds.transformations<br/>Data processing"]
        TFDSInt["rlds.tfds<br/>config_generator & episode_writer"]
    end
    
    RLDSCore -->|"always installed"| AbslPy
    RLDSCore -->|"always installed"| Numpy
    RLDSCore -.->|"optional install"| TF
    RLDSCore -.->|"optional install"| TFDS
    RLDSCore -.->|"optional install"| Reverb
    
    Types -->|"uses"| Numpy
    Trans -->|"uses"| Types
    Trans -->|"uses"| Numpy
    Trans -.->|"requires for batching"| TF
    TFDSInt -.->|"requires"| TF
    TFDSInt -.->|"requires"| TFDS
    Trans -.->|"requires for pattern_map"| Reverb
```

**Diagram: Dependency structure showing core vs optional components**

The optional dependency model allows downstream projects to specify their own TensorFlow version without conflicts. As noted in [pip_package/setup.py:34-35](), "TF is a requirement, but some of the libraries that depend on us require a specific version of TF, so we let them install it."

**Sources:** [pip_package/setup.py:29-40](), [pip_package/setup.py:69-71]()

## Installation Methods

### Standard Installation (PyPI)

Install RLDS with core dependencies only:

```bash
pip install rlds
```

This installs:
- `rlds` package
- `absl-py` (required)
- `numpy` (required)

This installation supports:
- Data type definitions (`rlds.rlds_types`)
- Metadata standards (`rlds.metadata`)
- Limited transformation operations that don't require TensorFlow

**Sources:** [pip_package/setup.py:59-68](), [pip_package/setup.py:29-32]()

### Installation with TensorFlow Support

Install RLDS with all optional dependencies:

```bash
pip install rlds[tensorflow]
```

This installs:
- Core dependencies (`absl-py`, `numpy`)
- `tensorflow` (required for most transformations)
- `tensorflow-datasets` (required for dataset loading/writing)
- `dm-reverb` (required for pattern-based transformations)

This enables:
- All transformation operations (`rlds.transformations.*`)
- TFDS integration (`rlds.tfds.config_generator`, `rlds.tfds.episode_writer`)
- Reverb pattern operations (`rlds.transformations.pattern`)

**Sources:** [pip_package/setup.py:36-40](), [pip_package/setup.py:69-71]()

### Manual Dependency Installation

Alternatively, install dependencies individually:

```bash
pip install rlds
pip install tensorflow tensorflow-datasets dm-reverb
```

This approach is useful when:
- Specific TensorFlow versions are required
- GPU-enabled TensorFlow is needed
- Selective feature usage requires only subset of dependencies

**Sources:** [rlds/requirements.txt:1-5]()

### Development Installation (Source)

For development or using unreleased features:

```bash
# Clone repository
git clone https://github.com/google-research/rlds.git
cd rlds

# Install in editable mode with dependencies
pip install -e .
pip install tensorflow tensorflow-datasets dm-reverb

# Or install with extras
pip install -e .[tensorflow]
```

The editable installation (`-e` flag) allows code modifications to take effect without reinstallation.

**Sources:** [pip_package/setup.py:1-88]()

## Installation Flow Diagram

```mermaid
graph TB
    Start["User decides to install RLDS"]
    
    Decision1{"Need TensorFlow<br/>functionality?"}
    Decision2{"Installing from<br/>source?"}
    Decision3{"Need specific<br/>TF version?"}
    
    InstallBasic["pip install rlds"]
    InstallExtras["pip install rlds[tensorflow]"]
    InstallManual["pip install rlds<br/>pip install tensorflow ... (manual)"]
    
    CloneRepo["git clone repository"]
    InstallEditable["pip install -e .[tensorflow]"]
    
    Verify["Verification:<br/>import rlds<br/>check version"]
    
    CoreOnly["Core functionality available:<br/>- rlds_types<br/>- metadata<br/>- basic transformations"]
    
    FullFunc["Full functionality available:<br/>- all transformations<br/>- TFDS integration<br/>- Reverb patterns"]
    
    Start --> Decision1
    
    Decision1 -->|"No"| InstallBasic
    Decision1 -->|"Yes"| Decision3
    
    Decision3 -->|"No"| InstallExtras
    Decision3 -->|"Yes"| InstallManual
    
    Start --> Decision2
    Decision2 -->|"Yes"| CloneRepo
    CloneRepo --> InstallEditable
    
    InstallBasic --> Verify
    InstallExtras --> Verify
    InstallManual --> Verify
    InstallEditable --> Verify
    
    Verify --> Decision1
    Decision1 -.->|"installed core only"| CoreOnly
    Decision1 -.->|"installed with extras"| FullFunc
```

**Diagram: Decision tree for selecting appropriate installation method**

**Sources:** [pip_package/setup.py:29-71]()

## Version Management

### Stable Releases

RLDS uses semantic versioning (MAJOR.MINOR.PATCH). The version is defined in `rlds_version.py` and imported by setup.py:

```python
# Version defined in rlds_version.py
__version__ = '0.1.8'
```

**Sources:** [pip_package/setup.py:25-27](), [pip_package/setup.py:51]()

### Nightly Builds

Nightly/development versions append `.devYYYYMMDD` to the version string:

```python
# From setup.py
if '--nightly' in sys.argv:
  sys.argv.remove('--nightly')
  version += '.dev' + datetime.datetime.now().strftime('%Y%m%d')
```

Example nightly version: `0.1.8.dev20240315`

**Sources:** [pip_package/setup.py:54-56]()

## Verification

### Verify Installation

Check that RLDS is installed correctly:

```bash
python -c "import rlds; print(rlds.__version__)"
```

Expected output: Version number (e.g., `0.1.8`)

### Verify Core Functionality

Test core data types:

```python
import rlds

# Check core types are available
print(dir(rlds))  # Should include: OBSERVATION, ACTION, REWARD, etc.

# Verify metadata types
from rlds.metadata import metadata_types
print(dir(metadata_types))  # Should include: EPISODE_ID, AGENT_ID, etc.
```

### Verify TensorFlow Integration

If installed with TensorFlow support:

```python
import tensorflow as tf
import tensorflow_datasets as tfds
import rlds

# Check transformations are available
from rlds.transformations import transformations
print(dir(transformations))  # Should include transformation functions

# Check TFDS integration
from rlds.tfds import config_generator, episode_writer
print("TFDS integration available")
```

**Sources:** [pip_package/setup.py:67]()

## Platform Support

### Supported Platforms

| Platform | Support Status |
|----------|---------------|
| Linux | ✓ Officially supported |
| macOS | Partial (via TensorFlow compatibility) |
| Windows | Partial (via TensorFlow compatibility) |

The package classifier specifies Linux as the primary platform: `'Operating System :: POSIX :: Linux'`

**Sources:** [pip_package/setup.py:78]()

### Python Version Support

Officially supported: Python 3.8+

The package classifiers specify:
- `'Programming Language :: Python :: 3'`
- `'Programming Language :: Python :: 3.8'`

**Sources:** [pip_package/setup.py:79-80]()

## Common Issues

### ImportError: No module named 'tensorflow'

**Cause:** TensorFlow-dependent functionality used without TensorFlow installed.

**Solution:** Install with extras:
```bash
pip install rlds[tensorflow]
```

### Version Conflicts with TensorFlow

**Cause:** Downstream project requires specific TensorFlow version.

**Solution:** Install RLDS without extras, then install required TensorFlow version:
```bash
pip install rlds
pip install tensorflow==X.Y.Z  # Your required version
pip install tensorflow-datasets dm-reverb
```

**Sources:** [pip_package/setup.py:34-35]()

### Missing dm-reverb

**Cause:** Pattern operations (`rlds.transformations.pattern`) require Reverb.

**Solution:** Install Reverb separately:
```bash
pip install dm-reverb
```

Or install with full extras:
```bash
pip install rlds[tensorflow]
```

**Sources:** [pip_package/setup.py:39](), [rlds/requirements.txt:3]()

## Package Metadata

The RLDS package includes the following metadata:

| Property | Value |
|----------|-------|
| Package Name | `rlds` |
| Description | A Python library for Reinforcement Learning Datasets |
| Author | Google Research |
| License | Apache License, Version 2.0 |
| Keywords | reinforcement-learning, python, machine learning, datasets |
| Development Status | Alpha (3 - Alpha) |
| Audience | Developers, Education, Science/Research |

**Sources:** [pip_package/setup.py:59-87]()

## Next Steps

After successful installation:
- Follow [Quick Start Tutorial](#2.2) for basic usage examples
- Review [Core Concepts](#3) to understand RLDS data structures
- Explore [Data Transformations](#5) for processing operations
- See [TFDS Integration](#6) for dataset persistence

**Sources:** [pip_package/setup.py:42-48]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlds/__init__.py](rlds/__init__.py)
- [rlds/examples/rlds_tutorial.ipynb](rlds/examples/rlds_tutorial.ipynb)

</details>



## Purpose and Scope

This page provides a hands-on introduction to working with RLDS datasets. It demonstrates how to load a dataset, inspect its structure, and apply basic transformations. By the end of this tutorial, you will understand the fundamental data types and operations in RLDS.

For installation instructions, see [Installation](#2.1). For comprehensive examples of advanced use cases, see [Practical Examples](#8).

---

## Overview of the RLDS Workflow

RLDS follows a simple workflow: load an episodic dataset from TFDS, transform it using `tf.data` and RLDS utilities, then consume it for training or analysis.

**Basic RLDS Workflow**

```mermaid
graph LR
    TFDS["TFDS Catalog<br/>(D4RL, RLU, etc.)"]
    Load["tfds.load()"]
    Dataset["tf.data.Dataset<br/>of Episodes"]
    Transform["Apply Transformations<br/>rlds.transformations.*"]
    Consume["Training/Analysis"]
    
    TFDS --> Load
    Load --> Dataset
    Dataset --> Transform
    Transform --> Consume
```

Sources: [rlds/examples/rlds_tutorial.ipynb:122-174]()

---

## Loading a Dataset

RLDS datasets are loaded through TensorFlow Datasets (TFDS). Any episodic dataset in the TFDS catalog can be loaded and used with RLDS transformations.

**Example: Loading a D4RL Dataset**

```python
import tensorflow_datasets as tfds
import rlds

# Load 10 episodes from the D4RL walker2d dataset
dataset = tfds.load('d4rl_mujoco_walker2d', split='train[:10]')
```

Available dataset families include:
- **D4RL**: Mujoco control tasks (see [TFDS catalog](https://www.tensorflow.org/datasets/catalog/overview#d4rl))
- **RL Unplugged**: Atari and DM Control datasets
- **RLDS**: Various robotic and RL datasets

Sources: [rlds/examples/rlds_tutorial.ipynb:122-174]()

---

## Understanding the Data Structure

RLDS datasets follow a nested structure: an outer `tf.data.Dataset` of episodes, where each episode contains metadata and an inner `tf.data.Dataset` of steps.

**RLDS Data Hierarchy**

```mermaid
graph TD
    Dataset["tf.data.Dataset<br/>(Episodes)"]
    Episode["Episode<br/>{steps, metadata}"]
    Steps["steps:<br/>tf.data.Dataset<br/>(Steps)"]
    Step["Step<br/>{observation,<br/>action,<br/>reward,<br/>discount,<br/>is_first,<br/>is_last,<br/>is_terminal}"]
    
    Dataset -->|"iterate"| Episode
    Episode -->|"rlds.STEPS"| Steps
    Steps -->|"iterate"| Step
```

**Inspecting Dataset Structure**

```python
# Print the structure specification
print(dataset.element_spec)

# Output shows:
# {'steps': DatasetSpec({
#     'action': TensorSpec(shape=(6,), dtype=tf.float32),
#     'discount': TensorSpec(shape=(), dtype=tf.float32),
#     'is_first': TensorSpec(shape=(), dtype=tf.bool),
#     'is_last': TensorSpec(shape=(), dtype=tf.bool),
#     'is_terminal': TensorSpec(shape=(), dtype=tf.bool),
#     'observation': TensorSpec(shape=(17,), dtype=tf.float32),
#     'reward': TensorSpec(shape=(), dtype=tf.float32)
# }, TensorShape([]))}
```

**Core Step Fields**

| Field | Type | Description |
|-------|------|-------------|
| `observation` | Tensor | Current state observation |
| `action` | Tensor | Action taken in this step |
| `reward` | Scalar | Reward received after action |
| `discount` | Scalar | Discount factor (γ) |
| `is_first` | Boolean | First step in episode |
| `is_last` | Boolean | Last step in episode |
| `is_terminal` | Boolean | Terminal state indicator |

The field constants are defined in [rlds/rlds_types.py:25-44]():
- `OBSERVATION`, `ACTION`, `REWARD`, `DISCOUNT`
- `IS_FIRST`, `IS_LAST`, `IS_TERMINAL`
- `STEPS` (key for accessing the steps dataset)

Sources: [rlds/examples/rlds_tutorial.ipynb:187-216](), [rlds/__init__.py:25-44](), [rlds/rlds_types.py:1-44]()

---

## Basic Transformations

RLDS provides utilities for common data transformations. These work alongside standard `tf.data.Dataset` operations.

### Standard tf.data Operations

```python
# Skip first episode, take next 5
shortened_dataset = dataset.skip(1).take(5)

# Flatten episodes into a dataset of steps
dataset_steps = dataset.flat_map(lambda episode: episode[rlds.STEPS])
print(dataset_steps.element_spec)
# Output: {'action': TensorSpec(...), 'reward': TensorSpec(...), ...}
```

Sources: [rlds/examples/rlds_tutorial.ipynb:250-301]()

### Creating Zero-Initialized Steps

RLDS provides utilities to create empty steps matching the dataset structure:

```python
# Create a step with all fields initialized to zeros
zero_step = rlds.transformations.zeros_from_spec(
    dataset.element_spec[rlds.STEPS].element_spec)

# Create an episode with zero-initialized steps
zero_episode = rlds.build_episode(
    steps=rlds.transformations.zero_dataset_like(
        dataset.element_spec[rlds.STEPS]),
    metadata=rlds.transformations.zeros_from_spec({
        k: dataset.element_spec[k]
        for k in dataset.element_spec.keys()
        if k != rlds.STEPS
    }))
```

**Key Functions for Shape Operations**

| Function | Purpose |
|----------|---------|
| `zeros_from_spec()` | Create tensors filled with zeros matching a spec |
| `zero_dataset_like()` | Create a single-element dataset of zeros |
| `size_from_spec()` | Compute total size of tensors in a spec |

These functions are implemented in [rlds/transformations/shape_ops.py]().

Sources: [rlds/examples/rlds_tutorial.ipynb:314-359](), [rlds/transformations/shape_ops.py:1-50]()

---

## Step Field Alignment

RLDS steps default to SAR (State-Action-Reward) alignment: the step contains the current observation, the action taken, and the reward received after that action. However, some algorithms require different alignments.

**Default Alignment (SAR)**

```
Step t:   [observation_t, action_t, reward_t+1]
          └─ current state ─┘ └─ action ─┘ └─ next reward ─┘
```

**Alternative Alignment (RSA)**

```
Step t:   [observation_t+1, action_t, reward_t+1]
          └─ next state ──┘ └─ action ─┘ └─ reward ─┘
```

The RLDS library supports alignment transformations through `shift_keys()` and `add_alignment_to_step()` functions defined in [rlds/transformations/alignment.py]().

Sources: [rlds/examples/rlds_tutorial.ipynb:367-369](), [rlds/transformations/alignment.py]()

---

## Common Transformation Patterns

**Mapping Between Episodes and Steps**

```mermaid
graph TD
    Episodes["Episodes Dataset"]
    Steps["Steps Dataset"]
    
    Episodes -->|"flat_map(lambda ep: ep[STEPS])"| Steps
    Steps -->|"batch() + reshape"| Episodes
    
    subgraph "Episode-level Operations"
        MapNested["map_nested_steps()<br/>Transform each step in each episode"]
        ApplyNested["apply_nested_steps()<br/>Transform steps dataset per episode"]
    end
    
    subgraph "Step-level Operations"  
        MapSteps["map_steps()<br/>Transform individual steps"]
        Concat["concatenate()<br/>Merge step datasets"]
    end
    
    Episodes --> MapNested
    Episodes --> ApplyNested
    Steps --> MapSteps
    Steps --> Concat
```

**Available Transformation Modules**

| Module | Purpose |
|--------|---------|
| `nested_ops` | Operations on nested episode/step structures |
| `flexible_batch` | Batching with auto-tuning and sliding windows |
| `shape_ops` | Tensor initialization and sizing utilities |
| `dataset_concat` | Dataset concatenation operations |
| `dataset_stats` | Statistical computations (mean, std) |
| `dataset_truncate` | Conditional dataset truncation |
| `alignment` | Step field alignment transformations |
| `pattern` | Reverb pattern-based transformations |

These modules are exported through [rlds/transformations/__init__.py]() and can be accessed via the `rlds.transformations` namespace.

Sources: [rlds/__init__.py:19-22](), [rlds/transformations/__init__.py]()

---

## Code Entity Reference

The following table maps high-level concepts to their concrete implementations in the codebase:

| Concept | Code Entity | Location |
|---------|-------------|----------|
| Episode type | `Episode` | [rlds/rlds_types.py]() |
| Step type | `Step` | [rlds/rlds_types.py]() |
| Build episode | `build_episode()` | [rlds/rlds_types.py]() |
| Build step | `build_step()` | [rlds/rlds_types.py]() |
| Steps field key | `STEPS` constant | [rlds/__init__.py:43]() |
| Observation field | `OBSERVATION` constant | [rlds/__init__.py:38]() |
| Action field | `ACTION` constant | [rlds/__init__.py:25]() |
| Reward field | `REWARD` constant | [rlds/__init__.py:39]() |
| Zero initialization | `zeros_from_spec()` | [rlds/transformations/shape_ops.py]() |
| Nested operations | `map_nested_steps()` | [rlds/transformations/nested_ops.py]() |
| Alignment | `shift_keys()` | [rlds/transformations/alignment.py]() |

Sources: [rlds/__init__.py:25-44](), [rlds/rlds_types.py]()

---

## Next Steps

After completing this tutorial, you should be able to:
- Load RLDS datasets from TFDS
- Navigate the episode/step data structure
- Apply basic transformations

To learn more:
- **Core Concepts**: For detailed information about data structures, see [Data Structures](#3.1)
- **Advanced Transformations**: See [Data Transformations](#5) for comprehensive coverage
- **Practical Examples**: See [Learning from Demonstrations](#8.1) and [Offline Reinforcement Learning](#8.2) for complete workflows
- **Performance**: For optimization tips, see [Performance Optimization](#7.2)

For the complete interactive tutorial with executable code, refer to [rlds/examples/rlds_tutorial.ipynb]().

Sources: [rlds/examples/rlds_tutorial.ipynb:39-43]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [rlds/rlds_types.py](rlds/rlds_types.py)
- [rlds/transformations/dataset_truncate.py](rlds/transformations/dataset_truncate.py)

</details>



This page explains the fundamental data structures and concepts in RLDS. It covers the hierarchical Episode-Step structure, the semantics of core fields, and the alignment conventions used throughout the library.

For detailed documentation of all fields and their types, see [Data Structures](#3.1). For information about metadata standards, see [Metadata Standards](#3.2). For practical usage of these concepts, see [Quick Start Tutorial](#2.2).

## Hierarchical Dataset Structure

RLDS datasets are structured as a two-level hierarchy: a dataset of **Episodes**, where each episode contains a nested dataset of **Steps**. This structure reflects the episodic nature of reinforcement learning, where an agent interacts with an environment in discrete episodes, and each episode consists of a sequence of timesteps.

```mermaid
graph TD
    Dataset["tf.data.Dataset<br/>of Episodes"]
    Episode1["Episode 1<br/>(Dictionary)"]
    Episode2["Episode 2<br/>(Dictionary)"]
    Episode3["Episode 3<br/>(Dictionary)"]
    
    Steps1["STEPS: tf.data.Dataset"]
    Meta1["Metadata Fields<br/>episode_id, agent_id, etc."]
    
    Step1["Step 1<br/>(Dictionary)"]
    Step2["Step 2<br/>(Dictionary)"]
    Step3["Step 3<br/>(Dictionary)"]
    
    StepFields["is_first, is_last<br/>observation, action<br/>reward, discount<br/>is_terminal"]
    
    Dataset --> Episode1
    Dataset --> Episode2
    Dataset --> Episode3
    
    Episode1 --> Steps1
    Episode1 --> Meta1
    
    Steps1 --> Step1
    Steps1 --> Step2
    Steps1 --> Step3
    
    Step2 --> StepFields
```

**Sources:** [README.md:59-116](), [rlds/rlds_types.py:34-44]()

## Episode Structure

An Episode is represented as a Python dictionary with two categories of content:

1. **Required field:** `STEPS` - A `tf.data.Dataset` containing the sequence of steps
2. **Metadata fields:** User-defined fields providing context about the episode

```mermaid
graph LR
    Episode["Episode Dictionary"]
    StepsField["'steps' key<br/>(STEPS constant)"]
    StepsDataset["tf.data.Dataset<br/>of Step dictionaries"]
    MetadataFields["Optional metadata<br/>episode_id<br/>agent_id<br/>environment_config<br/>experiment_id<br/>invalid"]
    
    Episode --> StepsField
    Episode --> MetadataFields
    StepsField --> StepsDataset
```

The `build_episode()` function creates episodes by combining a steps dataset with metadata:

```python
# From rlds_types.py
def build_episode(
    steps: Union[List[Any], tf.data.Dataset],
    metadata: Dict[str, Any]) -> Episode
```

**Sources:** [README.md:64-89](), [rlds/rlds_types.py:118-138]()

## Step Structure

A Step is a dictionary representing a single timestep in an episode. It contains information about the observation, action taken, and resulting reward at that timestep.

### Mandatory Fields

Every step **must** contain these two boolean fields:

| Field | Constant | Description |
|-------|----------|-------------|
| `is_first` | `IS_FIRST` | True if this is the first step of an episode (initial state) |
| `is_last` | `IS_LAST` | True if this is the last step of an episode |

### Optional Fields

Steps typically contain these fields, though they are not strictly required:

| Field | Constant | Description |
|-------|----------|-------------|
| `observation` | `OBSERVATION` | Current state/observation |
| `action` | `ACTION` | Action taken in this state |
| `reward` | `REWARD` | Reward received after applying the action |
| `discount` | `DISCOUNT` | Discount factor (gamma) |
| `is_terminal` | `IS_TERMINAL` | True if observation is a terminal state |

**Sources:** [README.md:90-116](), [rlds/rlds_types.py:21-31]()

## Field Semantics and Episode Termination

Understanding the semantics of `is_first`, `is_last`, and `is_terminal` is critical for correctly processing RLDS datasets.

```mermaid
graph TD
    subgraph "Normal Episode (Terminal)"
        T1["Step 1<br/>is_first=True<br/>is_last=False<br/>is_terminal=False"]
        T2["Step 2<br/>is_first=False<br/>is_last=False<br/>is_terminal=False"]
        T3["Step 3 (Terminal)<br/>is_first=False<br/>is_last=True<br/>is_terminal=True"]
        
        T1 -->|"action, reward valid"| T2
        T2 -->|"action, reward valid"| T3
        T3 -.->|"action, reward INVALID"| T3_Note["Final observation only<br/>No meaningful action/reward"]
    end
    
    subgraph "Truncated Episode"
        Tr1["Step 1<br/>is_first=True<br/>is_last=False<br/>is_terminal=False"]
        Tr2["Step 2<br/>is_first=False<br/>is_last=False<br/>is_terminal=False"]
        Tr3["Step 3 (Truncated)<br/>is_first=False<br/>is_last=True<br/>is_terminal=False"]
        
        Tr1 -->|"action, reward valid"| Tr2
        Tr2 -->|"action, reward valid"| Tr3
        Tr3 -.->|"action, reward may be invalid"| Tr3_Note["Episode cut off<br/>Not a natural ending"]
    end
```

### Terminal Episodes

When `is_terminal=True`, the step contains a **final state** where:
- The observation represents the terminal state (may be meaningless depending on environment)
- `action`, `reward`, and `discount` are **invalid** and should be ignored
- This is the natural ending of the episode

### Truncated Episodes

When `is_last=True` but `is_terminal=False`, the episode was **truncated**:
- The episode was cut off before reaching a natural terminal state
- Depending on the environment, `action`, `reward`, and `discount` may or may not be valid
- Common causes: time limits, preemption, or episode length constraints

**Sources:** [README.md:94-116](), [rlds/rlds_types.py:52-115]()

## Data Alignment Convention

RLDS uses a specific alignment convention that differs from the `dm_env` convention used during data generation. Understanding this is crucial for correctly interpreting the data.

```mermaid
graph LR
    subgraph "dm_env Convention (Generation Time)"
        direction LR
        DM0["(o_0, _, _, _, m_0)"]
        DM1["(o_1, a_0, r_0, d_0, m_1)"]
        DM2["(o_2, a_1, r_1, d_1, m_2)"]
        
        DM0 --> DM1 --> DM2
    end
    
    subgraph "RLDS Convention (Storage/Loading)"
        direction LR
        RL0["(o_0, a_0, r_0, d_0, m_0)"]
        RL1["(o_1, a_1, r_1, d_1, m_1)"]
        RL2["(o_2, a_2, r_2, d_2, m_2)"]
        
        RL0 --> RL1 --> RL2
    end
    
    Transform["Alignment<br/>Transformation"]
    DM0 -.->|"shifts"| Transform
    Transform -.-> RL0
```

In the **dm_env convention**:
- Step `i` contains observation `o_i` paired with the **previous** action `a_{i-1}` and reward `r_{i-1}`
- The first step has no meaningful action/reward (represented as `_`)

In the **RLDS convention**:
- Step `i` contains observation `o_i` paired with the **current** action `a_i` and reward `r_i`
- Action `a_i` is the action taken in state `o_i`, and `r_i` is the resulting reward

This transformation happens automatically when using EnvLogger with the TFDS backend. For manual conversions, the `shift_keys()` function in the transformations module can be used.

**Sources:** [README.md:147-165]()

## Type System

RLDS defines core types in the `rlds_types` module to provide type hints and improve code clarity:

```mermaid
graph TD
    TypeDefs["Type Definitions<br/>rlds_types.py"]
    
    Episode["Episode<br/>Dict[str, Any]"]
    Step["Step<br/>Dict[str, Any]"]
    BatchedStep["BatchedStep<br/>= Step"]
    BatchedEpisode["BatchedEpisode<br/>= Episode"]
    
    FunctionTypes["Function Types"]
    StepFilterFn["StepFilterFn<br/>Callable[[Step], bool]"]
    EpisodeFilterFn["EpisodeFilterFn<br/>Callable[[Episode], bool]"]
    StepsToStepsFn["StepsToStepsFn<br/>Callable[[Dataset], Dataset]"]
    StepMapFn["StepMapFn<br/>Callable[[Step], Step]"]
    
    Constants["Field Name Constants"]
    StepConstants["OBSERVATION<br/>ACTION<br/>REWARD<br/>IS_TERMINAL<br/>IS_FIRST<br/>IS_LAST<br/>DISCOUNT"]
    EpisodeConstants["STEPS"]
    
    TypeDefs --> Episode
    TypeDefs --> Step
    TypeDefs --> BatchedStep
    TypeDefs --> BatchedEpisode
    TypeDefs --> FunctionTypes
    TypeDefs --> Constants
    
    FunctionTypes --> StepFilterFn
    FunctionTypes --> EpisodeFilterFn
    FunctionTypes --> StepsToStepsFn
    FunctionTypes --> StepMapFn
    
    Constants --> StepConstants
    Constants --> EpisodeConstants
```

### Core Types

- **`Episode`**: Type alias for `Dict[str, Any]`, representing an episode dictionary
- **`Step`**: Type alias for `Dict[str, Any]`, representing a step dictionary
- **`BatchedStep`**: Same as `Step`, used when steps are batched
- **`BatchedEpisode`**: Same as `Episode`, used when episodes are batched

### Function Types

These types describe common function signatures used in transformations:

- **`StepFilterFn`**: Takes a step, returns boolean (for filtering)
- **`EpisodeFilterFn`**: Takes an episode, returns boolean (for filtering)
- **`StepsToStepsFn`**: Transforms a steps dataset to another steps dataset
- **`StepMapFn`**: Maps one step to another step

### Constants

String constants are defined to avoid typos and improve IDE support:

```python
# Step field constants
OBSERVATION = 'observation'
ACTION = 'action'
REWARD = 'reward'
IS_TERMINAL = 'is_terminal'
IS_FIRST = 'is_first'
IS_LAST = 'is_last'
DISCOUNT = 'discount'

# Episode field constants
STEPS = 'steps'
```

**Sources:** [rlds/rlds_types.py:17-50]()

## Builder Functions

RLDS provides builder functions to construct well-formed episodes and steps:

### build_step()

Creates a step dictionary with proper structure and validation:

```python
def build_step(
    observation: Optional[Any],
    action: Optional[Any],
    reward: Optional[Any],
    discount: Optional[Any],
    is_terminal: Optional[Union[List[bool], bool]],
    is_first: Union[List[bool], bool],
    is_last: Union[List[bool], bool],
    metadata: Optional[Dict[str, Any]] = None) -> Step
```

This function:
- Ensures `is_first` and `is_last` are always present
- Includes only non-None fields
- Validates that metadata doesn't conflict with core step fields
- Accepts list types to support batched data

### build_episode()

Creates an episode dictionary with steps and metadata:

```python
def build_episode(
    steps: Union[List[Any], tf.data.Dataset],
    metadata: Dict[str, Any]) -> Episode
```

This function:
- Combines a steps dataset with metadata
- Validates that metadata doesn't use the reserved `STEPS` key
- Returns a properly structured episode dictionary

**Sources:** [rlds/rlds_types.py:52-138]()

## Validation Functions

RLDS provides validation to ensure datasets conform to the expected structure:

```mermaid
graph TD
    ValidateDataset["is_valid_rlds_dataset()<br/>validates episodes dataset"]
    ValidateSteps["_is_valid_steps_dataset()<br/>validates steps dataset"]
    
    CheckEpisode["Checks episode has<br/>STEPS field"]
    CheckFields["Checks steps have<br/>all CORE_STEP_FIELDS"]
    
    CoreFields["CORE_STEP_FIELDS:<br/>OBSERVATION<br/>ACTION<br/>REWARD<br/>IS_TERMINAL<br/>IS_FIRST<br/>IS_LAST<br/>DISCOUNT"]
    
    ValidateDataset --> CheckEpisode
    CheckEpisode --> ValidateSteps
    ValidateSteps --> CheckFields
    CheckFields --> CoreFields
```

- **`is_valid_rlds_dataset(dataset)`**: Validates that a dataset is a proper RLDS episodes dataset by checking:
  - Each episode has a `STEPS` field
  - The steps dataset is valid (has all core fields)

- **`_is_valid_steps_dataset(dataset)`**: Validates a steps dataset by checking:
  - Each step contains all fields in `CORE_STEP_FIELDS`

Note: These validators check for the **presence** of all core fields, not whether they are semantically required. In practice, some fields like `observation` or `action` may be None in certain steps (e.g., terminal steps).

**Sources:** [rlds/rlds_types.py:30-168]()

## Summary

The RLDS core concepts can be summarized as:

1. **Hierarchical Structure**: Episodes contain Steps, both represented as dictionaries
2. **Mandatory Step Fields**: `is_first` and `is_last` identify step positions in episodes
3. **Field Semantics**: `is_terminal` distinguishes terminal states from truncated episodes
4. **Alignment Convention**: RLDS aligns action/reward with the observation they came from, differing from dm_env
5. **Type System**: Type aliases and constants provide clear interfaces and IDE support
6. **Builder Functions**: `build_step()` and `build_episode()` ensure proper structure
7. **Validation**: Helper functions verify dataset conformance to RLDS standards

These concepts form the foundation for all RLDS operations, from dataset creation through transformation and consumption.

**Sources:** [README.md:57-176](), [rlds/rlds_types.py:1-168]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlds/__init__.py](rlds/__init__.py)
- [rlds/rlds_types.py](rlds/rlds_types.py)
- [rlds/transformations/dataset_truncate.py](rlds/transformations/dataset_truncate.py)

</details>



## Purpose and Scope

This document describes the fundamental data structures used throughout RLDS: `Step`, `Episode`, and their batched variants. These structures define how reinforcement learning data is represented in RLDS datasets and form the foundation for all data generation, transformation, and consumption operations.

For information about metadata fields that can be attached to episodes and steps, see [Metadata Standards](#3.2). For information about transforming these data structures, see [Data Transformations](#5).

## Overview of RLDS Data Model

RLDS represents reinforcement learning data using two primary hierarchical structures:

1. **Step**: A dictionary representing a single timestep in an environment interaction
2. **Episode**: A dictionary containing a dataset of steps plus episode-level metadata

```mermaid
graph TB
    Dataset["tf.data.Dataset&lt;Episode&gt;"]
    Episode1["Episode (Dict)"]
    Episode2["Episode (Dict)"]
    EpisodeMeta["Episode Metadata<br/>(agent_id, episode_id, etc.)"]
    StepsDS["steps: tf.data.Dataset&lt;Step&gt;"]
    Step1["Step (Dict)"]
    Step2["Step (Dict)"]
    Step3["Step (Dict)"]
    StepFields["Step Fields:<br/>observation, action, reward,<br/>is_first, is_last, is_terminal, discount"]
    
    Dataset --> Episode1
    Dataset --> Episode2
    Episode1 --> EpisodeMeta
    Episode1 --> StepsDS
    StepsDS --> Step1
    StepsDS --> Step2
    StepsDS --> Step3
    Step1 --> StepFields
    
    style Episode1 fill:#f0f0f0
    style Step1 fill:#e0e0e0
```

**Diagram: RLDS Hierarchical Data Model**

Sources: [rlds/rlds_types.py:40-43]()

## Step Data Structure

A `Step` is a Python dictionary (`Dict[str, Any]`) representing a single timestep of environment interaction. It follows the standard reinforcement learning formulation where each step contains an observation, the action taken, the resulting reward, and episode state indicators.

### Core Step Fields

The following seven fields form the core of every RLDS step and are defined in `CORE_STEP_FIELDS`:

| Field | Constant | Type | Description |
|-------|----------|------|-------------|
| observation | `OBSERVATION` | Any (tensor) | The current state observation from the environment |
| action | `ACTION` | Any (tensor) | The action applied after observing the current state |
| reward | `REWARD` | Any (tensor) | The reward received as a result of applying the action |
| discount | `DISCOUNT` | Any (tensor) | The discount factor (gamma) for this transition |
| is_first | `IS_FIRST` | bool | True if this is the first observation in the episode |
| is_last | `IS_LAST` | bool | True if this is the last observation in the episode |
| is_terminal | `IS_TERMINAL` | bool | True if the observation represents a terminal state |

**Important Semantics**:

- When `is_terminal=True`, the observation is a terminal state. The `action`, `reward`, and `discount` fields are meaningless in this case, as no action can be taken from a terminal state.

- When `is_last=True` without `is_terminal=True`, the episode was truncated (e.g., due to a time limit). In this case, `action`, `reward`, and `discount` may be invalid depending on the environment.

- The `is_first` and `is_last` flags are mutually exclusive except in single-step episodes.

Sources: [rlds/rlds_types.py:21-31](), [rlds/rlds_types.py:62-93]()

### Optional Step Fields

Steps may contain additional fields beyond the core seven:

| Field | Constant | Description |
|-------|----------|-------------|
| alignment | `ALIGNMENT` | Indicates the alignment type (e.g., SAR vs RSA format) |
| *custom fields* | - | Any additional metadata specific to the dataset |

Sources: [rlds/rlds_types.py:36-37]()

### Building Steps

The `build_step()` function constructs a properly formatted Step dictionary:

```mermaid
graph LR
    Inputs["Input Parameters:<br/>observation, action, reward,<br/>discount, is_terminal,<br/>is_first, is_last, metadata"]
    BuildStep["build_step()"]
    Step["Step Dictionary"]
    Validation["Validation:<br/>Metadata keys cannot<br/>conflict with core fields"]
    
    Inputs --> BuildStep
    BuildStep --> Validation
    Validation --> Step
```

**Diagram: Step Construction Flow**

The function signature is defined at [rlds/rlds_types.py:52-61]() and accepts:
- Required boolean flags: `is_first`, `is_last`
- Optional core fields: `observation`, `action`, `reward`, `discount`, `is_terminal`
- Optional metadata dictionary for custom fields

The function validates that metadata keys do not conflict with core step fields [rlds/rlds_types.py:110-114]() and returns a Step dictionary [rlds/rlds_types.py:96-115]().

Sources: [rlds/rlds_types.py:52-116]()

## Episode Data Structure

An `Episode` is a Python dictionary (`Dict[str, Any]`) representing a complete trajectory of environment interaction. It contains a dataset of steps plus episode-level metadata.

### Episode Structure

Every episode has the following structure:

| Field | Constant | Type | Description |
|-------|----------|------|-------------|
| steps | `STEPS` | `tf.data.Dataset` | Dataset containing Step dictionaries for this episode |
| *metadata fields* | - | Any | Custom episode-level metadata (e.g., episode_id, agent_id) |

```mermaid
graph TB
    subgraph Episode["Episode Dictionary"]
        StepsKey["'steps' key"]
        MetaKeys["Metadata keys:<br/>episode_id, agent_id,<br/>environment_config, etc."]
    end
    
    StepsDataset["tf.data.Dataset&lt;Step&gt;"]
    MetaValues["Metadata values:<br/>scalars, tensors, configs"]
    
    StepsKey --> StepsDataset
    MetaKeys --> MetaValues
    
    subgraph StepsContent["Steps Dataset Contents"]
        S1["Step 0: {observation, action, ...}"]
        S2["Step 1: {observation, action, ...}"]
        S3["Step 2: {observation, action, ...}"]
    end
    
    StepsDataset --> StepsContent
```

**Diagram: Episode Structure**

Sources: [rlds/rlds_types.py:34](), [rlds/rlds_types.py:118-137]()

### Building Episodes

The `build_episode()` function constructs an Episode dictionary:

```mermaid
graph LR
    StepsDS["steps:<br/>tf.data.Dataset"]
    Metadata["metadata:<br/>Dict[str, Any]"]
    BuildEpisode["build_episode()"]
    Validation["Validation:<br/>'steps' cannot be<br/>in metadata"]
    Episode["Episode Dictionary:<br/>{steps: ..., **metadata}"]
    
    StepsDS --> BuildEpisode
    Metadata --> BuildEpisode
    BuildEpisode --> Validation
    Validation --> Episode
```

**Diagram: Episode Construction Flow**

The function is defined at [rlds/rlds_types.py:118-137]() and:
- Accepts a `steps` parameter (either `tf.data.Dataset` or `List[Any]` for batched episodes)
- Accepts a `metadata` dictionary containing episode-level information
- Validates that the metadata does not contain a key named `'steps'` [rlds/rlds_types.py:131-133]()
- Returns a dictionary with `STEPS` key plus all metadata fields unpacked [rlds/rlds_types.py:134-137]()

Sources: [rlds/rlds_types.py:118-137]()

## Batched Data Structures

RLDS defines type aliases for batched versions of the core structures:

```mermaid
graph TB
    Step["Step = Dict[str, Any]<br/>Single timestep"]
    Episode["Episode = Dict[str, Any]<br/>Single episode"]
    
    BatchedStep["BatchedStep = Step<br/>Batch of steps with<br/>additional batch dimension"]
    BatchedEpisode["BatchedEpisode = Episode<br/>Batch of episodes<br/>(steps becomes List)"]
    
    Step -.->|"Type alias"| BatchedStep
    Episode -.->|"Type alias"| BatchedEpisode
    
    StepExample["Example Step:<br/>{observation: [1, 2, 3],<br/>action: 0,<br/>is_first: True}"]
    BatchedStepExample["Example BatchedStep:<br/>{observation: [[1,2,3], [4,5,6]],<br/>action: [0, 1],<br/>is_first: [True, False]}"]
    
    Step --> StepExample
    BatchedStep --> BatchedStepExample
```

**Diagram: Batched Structure Type Relationships**

**BatchedStep**: A type alias for `Step` where each field contains a batch dimension. For example, `observation` becomes a batch of observations, `action` becomes a batch of actions, and boolean flags like `is_first` become lists of booleans [rlds/rlds_types.py:57-59]().

**BatchedEpisode**: A type alias for `Episode` where the `steps` field becomes a `List` instead of a `tf.data.Dataset` [rlds/rlds_types.py:119-120]().

These type aliases signal intent but do not enforce different runtime types - they are all dictionaries. The batching operations in the `transformations` module (see [Batching and Windowing](#5.2)) produce these batched structures.

Sources: [rlds/rlds_types.py:42-43]()

## Type Aliases and Function Types

RLDS defines several type aliases for functions that operate on steps and episodes:

```mermaid
graph TB
    subgraph FilterFunctions["Filter Functions"]
        StepFilterFn["StepFilterFn<br/>Callable[[Step], bool]"]
        EpisodeFilterFn["EpisodeFilterFn<br/>Callable[[Episode], bool]"]
    end
    
    subgraph TransformFunctions["Transform Functions"]
        StepMapFn["StepMapFn<br/>Callable[[Step], Step]"]
        StepsToStepsFn["StepsToStepsFn<br/>Callable[[Dataset], Dataset]"]
    end
    
    StepInput["Step"]
    EpisodeInput["Episode"]
    DatasetInput["tf.data.Dataset"]
    
    StepInput --> StepFilterFn
    EpisodeInput --> EpisodeFilterFn
    StepInput --> StepMapFn
    DatasetInput --> StepsToStepsFn
    
    StepFilterFn --> BoolOutput["bool"]
    EpisodeFilterFn --> BoolOutput2["bool"]
    StepMapFn --> StepOutput["Step"]
    StepsToStepsFn --> DatasetOutput["tf.data.Dataset"]
```

**Diagram: Function Type Signatures**

| Type Alias | Signature | Purpose |
|------------|-----------|---------|
| `StepFilterFn` | `Callable[[Step], bool]` | Function to filter individual steps |
| `EpisodeFilterFn` | `Callable[[Episode], bool]` | Function to filter individual episodes |
| `StepMapFn` | `Callable[[Step], Step]` | Function to transform individual steps |
| `StepsToStepsFn` | `Callable[[tf.data.Dataset], tf.data.Dataset]` | Function to transform datasets of steps |

These type aliases are used throughout the RLDS codebase to provide clear function signatures and enable type checking. They are exported from the main RLDS module and can be imported as `rlds.StepFilterFn`, etc.

Sources: [rlds/rlds_types.py:45-49](), [rlds/__init__.py:34-44]()

## Validation Functions

RLDS provides functions to validate dataset structure:

### is_valid_rlds_dataset()

```mermaid
graph TB
    Dataset["tf.data.Dataset&lt;Episode&gt;"]
    CheckSteps["Check: Episode contains<br/>'steps' key"]
    CheckValid["Check: steps is a valid<br/>steps dataset"]
    Valid["Returns True"]
    Invalid["Returns False"]
    
    Dataset --> CheckSteps
    CheckSteps -->|Yes| CheckValid
    CheckSteps -->|No| Invalid
    CheckValid -->|Yes| Valid
    CheckValid -->|No| Invalid
```

**Diagram: Dataset Validation Flow**

This function validates that a dataset is a properly formatted RLDS episodes dataset [rlds/rlds_types.py:154-167]():

1. Retrieves the first episode from the dataset
2. Checks that the episode contains the `STEPS` key
3. Validates the steps dataset using `_is_valid_steps_dataset()`

### _is_valid_steps_dataset()

This internal function validates that a steps dataset is properly formatted [rlds/rlds_types.py:140-151]():

1. Retrieves the first step from the dataset
2. Checks that all fields in `CORE_STEP_FIELDS` are present in the step

**Note**: These validation functions perform basic structural checks but do not validate data types or tensor shapes.

Sources: [rlds/rlds_types.py:140-167]()

## Summary

The RLDS data structures provide a standardized representation for reinforcement learning datasets:

- **Step**: Dictionary with 7 core fields representing a single timestep
- **Episode**: Dictionary with a `steps` dataset and metadata
- **BatchedStep/BatchedEpisode**: Type aliases for batched versions
- **Function Types**: Aliases for common operation signatures
- **Validation**: Functions to check dataset structure compliance

All transformations, storage operations, and consumption patterns in RLDS build upon these fundamental structures. The design uses simple Python dictionaries and TensorFlow datasets, making it easy to inspect, debug, and extend.

Sources: [rlds/rlds_types.py:1-168](), [rlds/__init__.py:25-44]()

---

# Page: Metadata Standards

# Metadata Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlds/metadata/BUILD.bazel](rlds/metadata/BUILD.bazel)
- [rlds/metadata/__init__.py](rlds/metadata/__init__.py)
- [rlds/metadata/metadata_types.py](rlds/metadata/metadata_types.py)
- [rlds/rlds_types.py](rlds/rlds_types.py)
- [rlds/transformations/dataset_truncate.py](rlds/transformations/dataset_truncate.py)

</details>



## Purpose and Scope

This document defines the standard metadata fields for RLDS episodes and steps. Metadata provides additional context about recorded episodes beyond the core step fields (observation, action, reward, etc.). Standard metadata fields enable interoperability across datasets and tools by establishing common naming conventions and semantics.

For information about the core Episode and Step data structures, see [Data Structures](#3.1). For details on creating datasets with metadata, see [Creating Datasets](#4).

---

## Overview

RLDS supports two types of metadata:

- **Episode Metadata**: Fields attached at the episode level, describing the entire episode (e.g., episode identifier, agent information, environment configuration)
- **Step Metadata**: Fields attached at the step level, describing individual timesteps (e.g., alignment information for transition formatting)

All metadata fields are optional. The `build_episode()` and `build_step()` functions accept a `metadata` dictionary parameter that can contain arbitrary key-value pairs. However, RLDS defines standard field names with specified semantics to promote consistency across datasets.

**Sources**: [rlds/rlds_types.py:118-137](), [rlds/metadata/metadata_types.py:1-54]()

---

## Metadata Architecture

The following diagram illustrates how metadata integrates with RLDS data structures:

```mermaid
graph TB
    subgraph Episode["Episode Structure"]
        EpisodeDict["Episode Dict"]
        StepsField["'steps': tf.data.Dataset"]
        EpisodeMeta["Episode Metadata Fields"]
    end
    
    subgraph StepStructure["Step Structure"]
        StepDict["Step Dict"]
        CoreFields["Core Step Fields:<br/>observation, action, reward,<br/>is_terminal, is_first, is_last, discount"]
        StepMeta["Step Metadata Fields"]
    end
    
    subgraph EpisodeMetadataFields["Standard Episode Metadata"]
        EpisodeID["EPISODE_ID<br/>episode_id"]
        AgentID["AGENT_ID<br/>agent_id"]
        EnvConfig["ENVIRONMENT_CONFIG<br/>environment_config"]
        ExpID["EXPERIMENT_ID<br/>experiment_id"]
        Invalid["INVALID<br/>invalid"]
    end
    
    subgraph StepMetadataFields["Standard Step Metadata"]
        Alignment["ALIGNMENT<br/>alignment"]
        CustomStep["Custom Fields"]
    end
    
    EpisodeDict -->|contains| StepsField
    EpisodeDict -->|contains| EpisodeMeta
    StepsField -->|dataset of| StepDict
    
    EpisodeMeta -.->|may include| EpisodeID
    EpisodeMeta -.->|may include| AgentID
    EpisodeMeta -.->|may include| EnvConfig
    EpisodeMeta -.->|may include| ExpID
    EpisodeMeta -.->|may include| Invalid
    
    StepDict -->|required| CoreFields
    StepDict -->|optional| StepMeta
    
    StepMeta -.->|may include| Alignment
    StepMeta -.->|may include| CustomStep
```

**Sources**: [rlds/rlds_types.py:118-137](), [rlds/rlds_types.py:52-115](), [rlds/metadata/metadata_types.py:18-54]()

---

## Episode Metadata Fields

RLDS defines five standard episode metadata fields. These constants are defined in `metadata_types.py` and exported through the `rlds.metadata` module.

### EPISODE_ID

| Property | Value |
|----------|-------|
| **Constant** | `EPISODE_ID` |
| **Field Name** | `'episode_id'` |
| **Type** | UTF-8 encoded string |
| **Purpose** | Unique identifier for the episode |

The episode ID should be unique within the dataset and ideally unique across datasets with very high probability. This field enables episode-level tracking, filtering, and deduplication.

**Common Use Cases**:
- Tracking specific episodes across data processing pipelines
- Deduplicating episodes when merging datasets
- Referencing episodes in analysis and debugging

**Sources**: [rlds/metadata/metadata_types.py:20-23]()

---

### AGENT_ID

| Property | Value |
|----------|-------|
| **Constant** | `AGENT_ID` |
| **Field Name** | `'agent_id'` |
| **Type** | String (single-agent) or Tensor of shape [N, 2] (multi-agent) |
| **Purpose** | Identifies the agent(s) that generated the episode |

The structure of this field depends on the number of agents:

- **Single-agent**: Scalar string containing the agent identifier
- **Multi-agent**: Tensor of size N × 2, where:
  - `agent_id[k, 0]`: Agent's name in the environment
  - `agent_id[k, 1]`: ID of the actual agent instance that generated the episode

**Common Use Cases**:
- Filtering episodes by agent for per-agent analysis
- Tracking agent performance over time
- Multi-agent coordination research

**Sources**: [rlds/metadata/metadata_types.py:25-30]()

---

### ENVIRONMENT_CONFIG

| Property | Value |
|----------|-------|
| **Constant** | `ENVIRONMENT_CONFIG` |
| **Field Name** | `'environment_config'` |
| **Type** | UTF-8 encoded string |
| **Purpose** | Describes the environment configuration used to generate the episode |

This field stores a string representation of the environment configuration. It typically contains a JSON-serialized configuration object.

**Recommended Structure**: RLDS recommends a dictionary format with three items:
- `"module"`: Module name to import for environment instantiation
- `"factory"`: Function name to invoke to create the environment
- `"config"`: Dictionary of keyword arguments for the factory function

This structure enables programmatic environment recreation from the configuration string.

**Example**:
```json
{
  "module": "dm_control.suite",
  "factory": "load",
  "config": {
    "domain_name": "cartpole",
    "task_name": "swingup",
    "task_kwargs": {"time_limit": 10}
  }
}
```

**Common Use Cases**:
- Reproducing episodes with identical environment settings
- Analyzing performance across different environment configurations
- Dataset provenance tracking

**Sources**: [rlds/metadata/metadata_types.py:32-42]()

---

### EXPERIMENT_ID

| Property | Value |
|----------|-------|
| **Constant** | `EXPERIMENT_ID` |
| **Field Name** | `'experiment_id'` |
| **Type** | String |
| **Purpose** | Identifies the experiment that generated the episode |

The experiment ID can be a non-human-readable identifier (e.g., UUID) or a JSON-serialized experiment configuration. This field associates episodes with specific experimental runs or configurations.

**Common Use Cases**:
- Grouping episodes by experiment for aggregate analysis
- Tracking data provenance in multi-experiment studies
- Filtering episodes from specific experimental conditions

**Sources**: [rlds/metadata/metadata_types.py:44-47]()

---

### INVALID

| Property | Value |
|----------|-------|
| **Constant** | `INVALID` |
| **Field Name** | `'invalid'` |
| **Type** | Boolean |
| **Purpose** | Indicates whether the episode is invalid and should be ignored |

This flag marks episodes that are incomplete or corrupted. Since episodes are typically recorded step-by-step during online interaction, various failures (machine preemption, process crashes, network interruptions) can result in incomplete episodes.

When `INVALID` is `True`, consumers should generally skip the episode during processing.

**Common Scenarios for Invalid Episodes**:
- Machine preemption during episode recording
- Process crashes before episode completion
- Data corruption during transmission or storage
- Incomplete episodes due to timeouts

**Sources**: [rlds/metadata/metadata_types.py:49-53]()

---

## Episode Metadata Constants Reference

The following table summarizes all standard episode metadata constants and their definitions:

| Constant | Field Name | Type | Description |
|----------|-----------|------|-------------|
| `EPISODE_ID` | `episode_id` | String | Unique episode identifier |
| `AGENT_ID` | `agent_id` | String or Tensor[N,2] | Agent identifier(s) |
| `ENVIRONMENT_CONFIG` | `environment_config` | String (JSON) | Environment configuration |
| `EXPERIMENT_ID` | `experiment_id` | String | Experiment identifier |
| `INVALID` | `invalid` | Boolean | Episode validity flag |

All constants are exported from `rlds.metadata`:

```python
from rlds.metadata import (
    EPISODE_ID,
    AGENT_ID, 
    ENVIRONMENT_CONFIG,
    EXPERIMENT_ID,
    INVALID
)
```

**Sources**: [rlds/metadata/__init__.py:19-24](), [rlds/metadata/metadata_types.py:18-54]()

---

## Step Metadata Fields

RLDS defines one standard step-level metadata field:

### ALIGNMENT

| Property | Value |
|----------|-------|
| **Constant** | `ALIGNMENT` |
| **Field Name** | `'alignment'` |
| **Type** | String |
| **Purpose** | Indicates the alignment of step fields |

The alignment field specifies how the step's observation, action, reward, and discount fields relate temporally. Common alignment types include:

- **SAR**: State (observation), Action, Reward from that action
- **RSA**: Reward from previous action, State (observation), Action taken
- **SARSA**: State, Action, Reward, next State, next Action

This field is primarily used when transforming episodes into transitions or trajectories for learning algorithms. See [Alignment Operations](#5.5) for details on alignment transformations.

**Sources**: [rlds/rlds_types.py:36-37]()

---

## Using Metadata

### Adding Episode Metadata

Episode metadata is provided as a dictionary to the `build_episode()` function:

```python
from rlds import rlds_types
from rlds.metadata import EPISODE_ID, AGENT_ID, ENVIRONMENT_CONFIG

# Create episode with metadata
metadata = {
    EPISODE_ID: 'episode_12345',
    AGENT_ID: 'agent_001',
    ENVIRONMENT_CONFIG: '{"env": "CartPole-v1"}'
}

episode = rlds_types.build_episode(
    steps=steps_dataset,
    metadata=metadata
)
```

The metadata dictionary can contain any additional custom fields beyond the standard ones. However, it must not contain the reserved key `'steps'`, which is used for the steps dataset.

**Sources**: [rlds/rlds_types.py:118-137]()

---

### Adding Step Metadata

Step metadata is provided as a dictionary to the `build_step()` function:

```python
from rlds import rlds_types

# Create step with metadata
step_metadata = {
    'timestamp': 1234567890,
    'debug_info': 'some_value'
}

step = rlds_types.build_step(
    observation=obs,
    action=action,
    reward=reward,
    discount=0.99,
    is_terminal=False,
    is_first=False,
    is_last=False,
    metadata=step_metadata
)
```

The metadata dictionary must not contain any keys that conflict with core step fields (`observation`, `action`, `reward`, `discount`, `is_terminal`, `is_first`, `is_last`). The `build_step()` function will raise a `ValueError` if conflicts are detected.

**Sources**: [rlds/rlds_types.py:52-115]()

---

## Metadata Validation

### Episode-Level Validation

The `build_episode()` function validates that the metadata dictionary does not contain the reserved `STEPS` key:

```python
if STEPS in metadata.keys():
    raise ValueError(
        f'Invalid Episode Metadata: it contains an episode key ({STEPS})')
```

**Sources**: [rlds/rlds_types.py:131-133]()

---

### Step-Level Validation

The `build_step()` function validates that metadata keys do not conflict with core step fields:

```python
for k, v in metadata.items():
    if k in step:
        raise ValueError(f'Invalid Step Metadata: it contains step key {k}')
```

This prevents accidental overwriting of required step fields through the metadata parameter.

**Sources**: [rlds/rlds_types.py:110-114]()

---

## Metadata Usage Flow

The following diagram shows how metadata flows from dataset creation to consumption:

```mermaid
graph LR
    subgraph Creation["Dataset Creation"]
        EnvLogger["EnvLogger"]
        Creator["RLDS Creator"]
        Manual["Manual Creation"]
    end
    
    subgraph BuildFunctions["Build Functions"]
        BuildEpisode["build_episode()<br/>accepts metadata dict"]
        BuildStep["build_step()<br/>accepts metadata dict"]
    end
    
    subgraph Validation["Validation"]
        EpisodeVal["Episode validation:<br/>rejects 'steps' key"]
        StepVal["Step validation:<br/>rejects core field keys"]
    end
    
    subgraph Storage["TFDS Storage"]
        ConfigGen["config_generator<br/>extracts features<br/>including metadata"]
        Writer["episode_writer<br/>persists metadata"]
    end
    
    subgraph Consumption["Data Consumption"]
        Loader["Dataset loaders<br/>tfds.load, builder_from_directory"]
        Transform["Transformations<br/>preserve metadata"]
        Filter["Filtering<br/>e.g., skip INVALID episodes"]
    end
    
    EnvLogger --> BuildEpisode
    Creator --> BuildEpisode
    Manual --> BuildEpisode
    Manual --> BuildStep
    
    BuildEpisode --> EpisodeVal
    BuildStep --> StepVal
    
    EpisodeVal --> ConfigGen
    StepVal --> ConfigGen
    
    ConfigGen --> Writer
    Writer --> Loader
    
    Loader --> Transform
    Transform --> Filter
```

**Sources**: [rlds/rlds_types.py:52-137](), [rlds/metadata/metadata_types.py:1-54]()

---

## Best Practices

### Metadata Design Principles

1. **Use Standard Fields**: Always use the standard metadata constants (`EPISODE_ID`, `AGENT_ID`, etc.) when applicable rather than custom field names
2. **Maintain Uniqueness**: Ensure `EPISODE_ID` values are unique within datasets and ideally globally unique (e.g., using UUIDs)
3. **JSON for Configurations**: Store complex configurations as JSON strings in `ENVIRONMENT_CONFIG` and `EXPERIMENT_ID` for parseability
4. **Mark Invalid Episodes**: Set `INVALID=True` for incomplete or corrupted episodes rather than deleting them, to preserve dataset provenance
5. **Avoid Redundancy**: Don't duplicate information that already exists in step fields (e.g., don't store per-step timestamps as episode metadata)

### Custom Metadata Fields

While RLDS encourages using standard metadata fields, custom fields are supported:

```python
# Custom episode metadata
custom_metadata = {
    EPISODE_ID: 'ep_001',
    'custom_field': 'custom_value',
    'experiment_date': '2024-01-15',
    'hardware_config': 'GPU_A100'
}
```

**Guidelines for Custom Fields**:
- Use descriptive, lowercase field names with underscores
- Document custom fields in dataset documentation
- Consider whether the field should be standardized if widely useful
- Avoid conflicts with current or potential future standard field names

### Filtering Invalid Episodes

When consuming datasets, filter out invalid episodes early in the pipeline:

```python
def filter_valid_episodes(dataset):
    """Filters out episodes marked as invalid."""
    return dataset.filter(
        lambda episode: not episode.get(rlds.metadata.INVALID, False)
    )

valid_dataset = filter_valid_episodes(episodes_dataset)
```

**Sources**: [rlds/metadata/metadata_types.py:49-53]()

---

## Code Organization

The metadata standards are implemented across two Python modules:

```mermaid
graph TB
    subgraph metadata["rlds/metadata/"]
        MetadataInit["__init__.py<br/>Public API exports"]
        MetadataTypes["metadata_types.py<br/>Constant definitions"]
    end
    
    subgraph rlds["rlds/"]
        RLDSTypes["rlds_types.py<br/>build_episode()<br/>build_step()"]
        RLDSInit["__init__.py<br/>Re-exports metadata"]
    end
    
    MetadataTypes -->|defines| EPISODE_ID_const["EPISODE_ID = 'episode_id'"]
    MetadataTypes -->|defines| AGENT_ID_const["AGENT_ID = 'agent_id'"]
    MetadataTypes -->|defines| ENV_CONFIG_const["ENVIRONMENT_CONFIG = 'environment_config'"]
    MetadataTypes -->|defines| EXP_ID_const["EXPERIMENT_ID = 'experiment_id'"]
    MetadataTypes -->|defines| INVALID_const["INVALID = 'invalid'"]
    
    MetadataInit -->|exports| MetadataTypes
    RLDSInit -->|exports| MetadataInit
    
    RLDSTypes -->|validates| MetadataTypes
    RLDSTypes -->|accepts metadata dict| EPISODE_ID_const
    RLDSTypes -->|accepts metadata dict| AGENT_ID_const
```

### File Structure

| File | Purpose |
|------|---------|
| `rlds/metadata/metadata_types.py` | Defines all metadata constant names and their documentation |
| `rlds/metadata/__init__.py` | Exports metadata constants for public API |
| `rlds/rlds_types.py` | Implements `build_episode()` and `build_step()` with metadata validation |

**Sources**: [rlds/metadata/metadata_types.py:1-54](), [rlds/metadata/__init__.py:1-25](), [rlds/rlds_types.py:1-168]()

---

## Summary

RLDS metadata standards provide a consistent way to annotate episodes and steps with contextual information. The five standard episode metadata fields (`EPISODE_ID`, `AGENT_ID`, `ENVIRONMENT_CONFIG`, `EXPERIMENT_ID`, `INVALID`) cover the most common use cases in RL research, while the system remains extensible through custom metadata fields.

Key takeaways:
- Episode metadata describes entire episodes (agent, environment, experiment context)
- Step metadata describes individual timesteps (currently only `ALIGNMENT` is standardized)
- All metadata is optional but using standard fields improves interoperability
- Metadata is validated by `build_episode()` and `build_step()` to prevent conflicts
- The `INVALID` flag enables graceful handling of incomplete episodes

For practical examples of using metadata in datasets, see [Creating Datasets](#4). For information on how metadata is preserved during data transformations, see [Data Transformations](#5).

---

# Page: Creating Datasets

# Creating Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/examples.md](docs/examples.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [docs/tfds-add.md](docs/tfds-add.md)

</details>



## Purpose and Scope

This page provides an overview of the different methods for creating RLDS-compliant datasets. It covers the fundamental dataset format requirements, the three primary dataset creation approaches, and guidance on choosing the appropriate method for your use case.

For detailed instructions on each creation method, see:
- [Using EnvLogger](#4.1) - for recording synthetic datasets from agent-environment interactions
- [Using RLDS Creator](#4.2) - for collecting human demonstration datasets
- [Converting Existing Datasets](#4.3) - for transforming existing RL datasets to RLDS format

For information about loading and using datasets after creation, see [TFDS Integration](#6).

## RLDS Dataset Format Requirements

RLDS datasets follow a hierarchical structure where each dataset contains Episodes, and each Episode contains Steps. Understanding this format is essential before creating datasets.

### Episode Structure

Episodes are dictionaries containing:
- `steps`: A `tf.data.Dataset` of Step dictionaries
- **Optional metadata fields** (user-defined, but standardized names are recommended):
  - `episode_id`: Unique identifier across all episodes and datasets
  - `agent_id`: Identifier of the agent(s) that generated the episode
  - `environment_config`: Configuration parameters used during episode generation
  - `experiment_id`: Identifier linking episodes to specific experiments
  - `invalid`: Boolean flag indicating incomplete/corrupted episodes

### Step Structure

Steps are dictionaries with:

**Mandatory fields:**
- `is_first`: Boolean indicating the initial state (first observation)
- `is_last`: Boolean indicating the final step

**Optional fields:**
- `observation`: Current environment observation
- `action`: Action taken at this step
- `reward`: Reward received after applying the action
- `discount`: Discount factor for this step
- `is_terminal`: Boolean indicating terminal state
- Custom fields for additional metadata

**Important semantics:**
- When `is_terminal = True`, the observation is a final state where `action`, `reward`, and `discount` are meaningless
- When `is_last = True` but `is_terminal = False`, the episode was truncated (not completed naturally)
- All steps within a dataset must have the same fields (consistent schema)

Sources: [README.md:59-116](), [rlds/rlds_types.py]()

### Data Alignment Convention

```mermaid
graph LR
    subgraph "Environment Interaction Timeline"
        o0["o₀<br/>(initial obs)"]
        a0["a₀"]
        r0["r₀"]
        o1["o₁"]
        a1["a₁"]
        r1["r₁"]
        o2["o₂"]
    end
    
    subgraph "RLDS Step 0"
        step0_obs["observation: o₀"]
        step0_act["action: a₀"]
        step0_rew["reward: r₀"]
        step0_first["is_first: True"]
    end
    
    subgraph "RLDS Step 1"
        step1_obs["observation: o₁"]
        step1_act["action: a₁"]
        step1_rew["reward: r₁"]
        step1_first["is_first: False"]
    end
    
    subgraph "RLDS Step 2"
        step2_obs["observation: o₂"]
        step2_act["action: a₂"]
        step2_rew["reward: r₂"]
        step2_first["is_first: False"]
    end
    
    o0 --> step0_obs
    a0 --> step0_act
    r0 --> step0_rew
    
    o1 --> step1_obs
    a1 --> step1_act
    r1 --> step1_rew
    
    o2 --> step2_obs
```

**RLDS Alignment**: Each step contains `(observation, action, reward)` where the action and reward are aligned with the observation. This differs from the `dm_env` convention where actions and rewards are offset.

**Conversion**: EnvLogger automatically converts from `dm_env` convention `(o₀, _, _, _) → (o₁, a₀, r₀, d₀)` to RLDS convention `(o₀, a₀, r₀, d₀) → (o₁, a₁, r₁, d₁)` during recording.

Sources: [README.md:147-165]()

## Dataset Creation Methods Overview

RLDS supports three primary methods for creating datasets, each suited to different use cases:

| Method | Use Case | Output Format | Key Component |
|--------|----------|---------------|---------------|
| **EnvLogger** | Synthetic data from agent-environment interactions | TFDS-compatible shards | `envlogger.EnvLogger` wrapper |
| **RLDS Creator** | Human demonstrations and interactions | RLDS Episodes | RLDS Creator application |
| **Manual Conversion** | Existing datasets (D4RL, RLU, etc.) | TFDS catalog entries | `EpisodeWriter` + custom logic |

Sources: [README.md:10-16](), [README.md:118-171]()

### Method 1: EnvLogger (Synthetic Datasets)

EnvLogger wraps a `dm_env.Environment` to automatically record agent-environment interactions in RLDS format.

```mermaid
graph TB
    Agent["Agent<br/>(Policy)"]
    EnvWrapper["envlogger.EnvLogger<br/>(Wrapper)"]
    RealEnv["dm_env.Environment<br/>(Actual Environment)"]
    TFDSBackend["TFDS Backend<br/>(tfds_backend_writer.py)"]
    Shards["TFDS Shards<br/>(episode_*.tfrecord)"]
    
    Agent -->|"step(action)"| EnvWrapper
    EnvWrapper -->|"step(action)"| RealEnv
    RealEnv -->|"TimeStep"| EnvWrapper
    EnvWrapper -->|"TimeStep"| Agent
    
    EnvWrapper -->|"record interaction"| TFDSBackend
    TFDSBackend -->|"write"| Shards
    
    EnvWrapper -.->|"per-step callback"| StepMeta["Step Metadata"]
    EnvWrapper -.->|"per-episode callback"| EpMeta["Episode Metadata"]
    
    StepMeta -.-> TFDSBackend
    EpMeta -.-> TFDSBackend
```

**Key characteristics:**
- Minimal code changes (wraps existing environment)
- Automatic format conversion from `dm_env` to RLDS conventions
- Optional callbacks for adding custom metadata
- Direct writing to TFDS format when using TFDS backend

**Basic usage pattern:**
```python
env = envlogger.EnvLogger(
    environment,
    data_directory='/tmp/mydataset',
    # Optional: TFDS backend for direct TFDS writing
)
```

For detailed setup and configuration, see [Using EnvLogger](#4.1).

Sources: [README.md:125-145]()

### Method 2: RLDS Creator (Human Datasets)

RLDS Creator is a separate application designed for collecting data from human interactions with environments. It provides a UI for human operators to control environments while automatically recording the interactions in RLDS format.

**Key characteristics:**
- Interactive UI for human control
- Designed for demonstration collection and teleoperation
- Outputs RLDS-formatted episodes
- Suitable for imitation learning and behavior cloning datasets

**When to use:**
- Collecting expert demonstrations
- Human-in-the-loop data generation
- Teleoperation scenarios
- Datasets where human judgment is required

For detailed information, see [Using RLDS Creator](#4.2) and the [RLDS Creator repository](http://github.com/google-research/rlds-creator).

Sources: [README.md:13-14](), [README.md:167-170]()

### Method 3: Manual Conversion (Existing Datasets)

For datasets that already exist in other formats, manual conversion involves writing code to transform the data into RLDS format and optionally adding it to the TFDS catalog.

```mermaid
graph TB
    subgraph "Source Data"
        D4RL["D4RL Dataset<br/>(HDF5 files)"]
        RLU["RLU Dataset<br/>(Custom format)"]
        Custom["Other RL Dataset<br/>(Various formats)"]
    end
    
    subgraph "Conversion Pipeline"
        Loader["Custom Data Loader<br/>(Read source format)"]
        Converter["Format Converter<br/>(Transform to RLDS)"]
        Validator["rlds_types Validation<br/>(Ensure compliance)"]
    end
    
    subgraph "RLDS Writing"
        ConfigGen["config_generator<br/>extract_feature_from_data()"]
        EpWriter["episode_writer.EpisodeWriter<br/>add_episode()"]
        Shards["TFDS Shards"]
    end
    
    subgraph "TFDS Catalog"
        Builder["TFDS Builder<br/>(DatasetBuilder class)"]
        Catalog["TFDS Catalog<br/>(Public datasets)"]
    end
    
    D4RL --> Loader
    RLU --> Loader
    Custom --> Loader
    
    Loader --> Converter
    Converter --> Validator
    
    Validator --> ConfigGen
    ConfigGen -->|"DatasetConfig"| EpWriter
    Converter -->|"Episode dicts"| EpWriter
    EpWriter --> Shards
    
    Shards -.->|"optional"| Builder
    Builder -.->|"publish"| Catalog
```

**Key components:**
- **`rlds.tfds.config_generator`**: Automatically generates TFDS configuration from RLDS data specs
- **`rlds.tfds.episode_writer.EpisodeWriter`**: Writes RLDS episodes to TFDS format
- **`rlds_types`**: Validates dataset structure and field types

**Conversion approaches:**

1. **Convert and use locally**: Transform data to TFDS format for local use
2. **Convert and add to TFDS catalog**: Create a TFDS builder for public sharing
3. **Direct rewrite**: Use EpisodeWriter to rewrite data in lossless RLDS format

For step-by-step conversion instructions, see [Converting Existing Datasets](#4.3).

Sources: [README.md:219-224](), [docs/tfds-add.md:1-71]()

## Dataset Creation Workflow

The following diagram shows how the three creation methods fit into the overall RLDS ecosystem:

```mermaid
graph TB
    subgraph "1. Data Source Selection"
        Synthetic["Synthetic Data<br/>(Agent interactions)"]
        Human["Human Data<br/>(Demonstrations)"]
        Existing["Existing Datasets<br/>(D4RL, RLU, etc.)"]
    end
    
    subgraph "2. Creation Method"
        EnvLogger["envlogger.EnvLogger<br/>+ TFDS Backend"]
        Creator["RLDS Creator<br/>Application"]
        Manual["Custom Conversion<br/>+ EpisodeWriter"]
    end
    
    subgraph "3. Format Validation"
        Types["rlds_types.py<br/>Episode & Step validation"]
        ConfigGen["config_generator.py<br/>TFDS config generation"]
    end
    
    subgraph "4. Storage"
        LocalTFDS["Local TFDS<br/>episode_*.tfrecord"]
        CatalogTFDS["TFDS Catalog<br/>(Published)"]
    end
    
    subgraph "5. Consumption"
        Load["tfds.load()<br/>tfds.builder_from_directory()"]
        Transform["rlds.transformations"]
        Training["ML Training"]
    end
    
    Synthetic --> EnvLogger
    Human --> Creator
    Existing --> Manual
    
    EnvLogger -->|"auto-validate"| Types
    Creator -->|"generates"| Types
    Manual -->|"must validate"| Types
    
    Types --> ConfigGen
    ConfigGen -->|"creates config"| LocalTFDS
    
    EnvLogger -.->|"direct write"| LocalTFDS
    
    LocalTFDS -->|"optional publish"| CatalogTFDS
    
    LocalTFDS --> Load
    CatalogTFDS --> Load
    Load --> Transform
    Transform --> Training
```

**Workflow steps:**

1. **Choose data source** based on your use case
2. **Select appropriate creation method** (EnvLogger, RLDS Creator, or manual)
3. **Validate format** using `rlds_types` and generate TFDS configuration
4. **Store data** in TFDS format (locally or in catalog)
5. **Load and consume** using TFDS and RLDS transformations

Sources: [README.md:10-16](), [README.md:118-224]()

## Code Components for Dataset Creation

### Core Types and Validation

The `rlds_types` module defines the canonical RLDS data structures and provides validation:

| Component | Location | Purpose |
|-----------|----------|---------|
| `build_episode()` | [rlds/rlds_types.py]() | Construct Episode dictionaries |
| `build_step()` | [rlds/rlds_types.py]() | Construct Step dictionaries |
| `OBSERVATION`, `ACTION`, `REWARD` | [rlds/rlds_types.py]() | Standard field name constants |
| `STEPS` | [rlds/rlds_types.py]() | Key for accessing steps within episodes |
| `EPISODE_ID`, `AGENT_ID` | [rlds/metadata/metadata_types.py]() | Standard metadata constants |

### TFDS Integration Components

When writing datasets to TFDS format:

```mermaid
graph LR
    subgraph "Input"
        Episodes["RLDS Episodes<br/>(Python dicts)"]
        DataSpec["Data Specification<br/>(shapes & types)"]
    end
    
    subgraph "Configuration Generation"
        ExtractFeature["extract_feature_from_data()<br/>(config_generator.py)"]
        GenConfig["generate_config_from_spec()<br/>(config_generator.py)"]
        DatasetConfig["DatasetConfig<br/>(TFDS configuration)"]
    end
    
    subgraph "Episode Writing"
        Writer["EpisodeWriter<br/>(episode_writer.py)"]
        AddEp["add_episode()<br/>(single episode)"]
        AddSplit["add_episode_to_split()<br/>(with split name)"]
        SeqWriter["SequentialWriter<br/>(TFDS low-level)"]
    end
    
    subgraph "Output"
        Shards["TFDS Shards<br/>(TFRecord files)"]
    end
    
    Episodes --> ExtractFeature
    DataSpec --> GenConfig
    ExtractFeature --> DatasetConfig
    GenConfig --> DatasetConfig
    
    DatasetConfig --> Writer
    Episodes --> AddEp
    Episodes --> AddSplit
    
    AddEp --> SeqWriter
    AddSplit --> SeqWriter
    SeqWriter --> Shards
```

| Component | Location | Purpose |
|-----------|----------|---------|
| `extract_feature_from_data()` | [rlds/tfds/config_generator.py]() | Infer TFDS features from sample data |
| `generate_config_from_spec()` | [rlds/tfds/config_generator.py]() | Create TFDS config from data specification |
| `EpisodeWriter` | [rlds/tfds/episode_writer.py]() | High-level API for writing episodes to TFDS |
| `add_episode()` | [rlds/tfds/episode_writer.py]() | Write a single episode |
| `add_episode_to_split()` | [rlds/tfds/episode_writer.py]() | Write episode to specific split (train/test) |

Sources: [rlds/tfds/config_generator.py](), [rlds/tfds/episode_writer.py]()

## Data Generation vs Storage

RLDS separates the concerns of data generation (how data is created) from data storage (how data is persisted):

### Data Generation Layer

- **EnvLogger**: Records interactions in real-time
- **RLDS Creator**: Captures human demonstrations
- **Custom converters**: Transform existing data

### Storage Layer (TFDS)

- **TFDS format**: TFRecord files with episode sharding
- **TFDS catalog**: Public dataset registry
- **Local storage**: Private datasets in TFDS format

**Key benefit**: Datasets created by any method can be stored in the same TFDS format, enabling consistent loading and processing regardless of origin.

Sources: [README.md:172-224]()

## Choosing the Right Method

Use this decision tree to select the appropriate dataset creation method:

```mermaid
graph TD
    Start["Need to create<br/>RLDS dataset?"]
    
    Start -->|"Yes"| Source{"Data source?"}
    
    Source -->|"Agent-environment<br/>interactions"| HasEnv{"Have dm_env<br/>environment?"}
    Source -->|"Human<br/>demonstrations"| UseCreator["Use RLDS Creator<br/>See page 4.2"]
    Source -->|"Existing dataset<br/>(D4RL, RLU, etc.)"| Convert["Manual conversion<br/>See page 4.3"]
    
    HasEnv -->|"Yes"| WrapEnv["Use EnvLogger<br/>See page 4.1"]
    HasEnv -->|"No"| Adapt{"Can adapt to<br/>dm_env interface?"}
    
    Adapt -->|"Yes"| WrapEnv
    Adapt -->|"No"| CustomGen["Custom generation<br/>+ EpisodeWriter"]
    
    WrapEnv --> Backend{"Storage<br/>preference?"}
    Backend -->|"TFDS format"| TFDSBackend["Use TFDS backend<br/>(recommended)"]
    Backend -->|"Other"| OtherBackend["Use Riegeli backend<br/>+ convert later"]
    
    UseCreator --> LocalUse["Local TFDS<br/>or publish?"]
    Convert --> LocalUse
    TFDSBackend --> LocalUse
    OtherBackend --> Reconvert["Convert to TFDS<br/>using EpisodeWriter"]
    CustomGen --> Reconvert
    
    LocalUse -->|"Local only"| LoadLocal["Load with<br/>builder_from_directory()"]
    LocalUse -->|"Share publicly"| Publish["Add to TFDS catalog<br/>See docs/tfds-add.md"]
    
    Reconvert --> LocalUse
    
    Publish --> LoadCatalog["Load with<br/>tfds.load()"]
    
    LoadLocal --> Done["Ready for use"]
    LoadCatalog --> Done
```

### Quick Selection Guide

**Use EnvLogger when:**
- Recording synthetic agent-environment interactions
- Environment implements `dm_env.Environment` interface
- Want automatic format conversion and validation
- Need minimal code changes to existing training loops

**Use RLDS Creator when:**
- Collecting human demonstrations
- Need interactive control interface
- Building imitation learning datasets
- Teleoperation scenarios

**Use Manual Conversion when:**
- Converting existing RL datasets (D4RL, RLU, etc.)
- Data already exists in another format
- Need full control over conversion process
- Want to add dataset to TFDS catalog

Sources: [README.md:10-16](), [README.md:118-171](), [docs/tfds-add.md:1-71]()

## Next Steps

After creating your dataset:

1. **Verify format compliance**: Ensure all episodes have consistent step schemas
2. **Test loading**: Use `tfds.builder_from_directory()` to load and inspect
3. **Apply transformations**: Use [Data Transformations](#5) for preprocessing
4. **Optimize performance**: See [Performance Optimization](#7.2) for best practices

For detailed instructions on each creation method, refer to the respective child pages:
- [Using EnvLogger](#4.1)
- [Using RLDS Creator](#4.2)
- [Converting Existing Datasets](#4.3)

Sources: [README.md:172-224](), [docs/examples.md:1-17]()

---

# Page: Using EnvLogger

# Using EnvLogger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [rlds/examples/rlds_tfds_envlogger.ipynb](rlds/examples/rlds_tfds_envlogger.ipynb)

</details>



This page documents how to use EnvLogger to create RLDS-compliant datasets from synthetic environment interactions. EnvLogger records data by wrapping a `dm_env` environment and logging agent-environment interactions as they occur.

For information about the RLDS data format and structure, see [Data Structures](#3.1). For writing RLDS datasets to TFDS without EnvLogger, see [Writing Episodes to TFDS](#6.2). For collecting human-generated datasets, see [Using RLDS Creator](#4.2).

**Sources:** [README.md:1-369]()

## Overview

EnvLogger is an environment wrapper that automatically records episodes as they are generated. The logged data is compatible with the RLDS format and can be written directly to TensorFlow Datasets (TFDS) for downstream consumption.

### Key Features

- **Transparent recording**: Wraps any `dm_env` environment without modifying its interface
- **Metadata support**: Capture per-step and per-episode metadata through callbacks
- **TFDS integration**: Write directly to TFDS format for seamless loading
- **Shard management**: Automatically splits data across multiple files
- **Recovery support**: Recover incomplete datasets from interrupted recording sessions

**Sources:** [README.md:125-145]()

## EnvLogger Architecture

```mermaid
graph TB
    subgraph "Recording Phase"
        Agent["Agent"]
        EnvLogger["envlogger.EnvLogger<br/>(wrapper)"]
        BaseEnv["dm_env.Environment<br/>(e.g., catch_env.Catch)"]
        
        StepFn["step_fn callback<br/>per-step metadata"]
        EpisodeFn["episode_fn callback<br/>per-episode metadata"]
        
        Backend["tfds_backend_writer<br/>.TFDSBackendWriter"]
        Config["DatasetConfig<br/>(observation_info,<br/>action_info, etc.)"]
    end
    
    subgraph "Storage"
        DataDir["data_directory/<br/>train/<br/>episode_*.tfrecord"]
        Metadata["features.json"]
    end
    
    subgraph "Loading Phase"
        Builder["tfds.builder_from<br/>_directory()"]
        Dataset["tf.data.Dataset<br/>of Episodes"]
    end
    
    Agent -->|"step(action)"| EnvLogger
    EnvLogger -->|"step(action)"| BaseEnv
    BaseEnv -->|"timestep"| EnvLogger
    EnvLogger -->|"timestep"| Agent
    
    EnvLogger -.->|"call on each step"| StepFn
    EnvLogger -.->|"call on episode end"| EpisodeFn
    
    StepFn -->|"metadata dict"| EnvLogger
    EpisodeFn -->|"metadata dict"| EnvLogger
    
    EnvLogger -->|"writes data"| Backend
    Config -->|"defines schema"| Backend
    Backend -->|"creates shards"| DataDir
    Backend -->|"creates"| Metadata
    
    DataDir --> Builder
    Metadata --> Builder
    Builder -->|"loads as"| Dataset
```

**Diagram: EnvLogger Data Recording and Loading Flow**

The diagram shows how EnvLogger sits between the agent and the base environment, recording interactions through the backend writer while optionally enriching data with metadata callbacks.

**Sources:** [README.md:127-145](), [rlds/examples/rlds_tfds_envlogger.ipynb:394-430]()

## Installation

Install EnvLogger with TFDS support:

```bash
pip install envlogger[tfds]
```

For use with RLDS transformations, also install:

```bash
pip install rlds[tensorflow]
```

**Sources:** [rlds/examples/rlds_tfds_envlogger.ipynb:240-246]()

## Basic Usage

### Minimal Example

The following pattern shows the basic workflow for recording episodes:

```python
import envlogger
from envlogger.backends import tfds_backend_writer
import tensorflow_datasets as tfds

# 1. Create your base environment
env = YourEnvironment()

# 2. Configure dataset schema
ds_config = tfds.rlds.rlds_base.DatasetConfig(
    name='my_dataset',
    observation_info=tfds.features.Tensor(shape=(10, 5), dtype=tf.float32),
    action_info=tf.int64,
    reward_info=tf.float64,
    discount_info=tf.float64
)

# 3. Wrap environment with EnvLogger
with envlogger.EnvLogger(
    env,
    backend=tfds_backend_writer.TFDSBackendWriter(
        data_directory='/tmp/my_dataset',
        split_name='train',
        max_episodes_per_file=1000,
        ds_config=ds_config
    )
) as env:
    
    # 4. Run episodes normally
    for episode_idx in range(num_episodes):
        timestep = env.reset()
        while not timestep.last():
            action = agent.select_action(timestep.observation)
            timestep = env.step(action)
```

**Sources:** [rlds/examples/rlds_tfds_envlogger.ipynb:394-430](), [README.md:130-134]()

## Configuration Components

### DatasetConfig Schema Definition

The `DatasetConfig` defines the TFDS schema for your dataset. All fields must be specified with proper types and shapes:

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Dataset identifier | `'catch_example'` |
| `observation_info` | Observation space schema | `tfds.features.Tensor(shape=(10,5), dtype=tf.float32)` |
| `action_info` | Action space schema | `tf.int64` |
| `reward_info` | Reward type | `tf.float64` |
| `discount_info` | Discount factor type | `tf.float64` |
| `step_metadata_info` | Per-step metadata schema (optional) | `{'timestamp_ns': tf.int64}` |

**Encoding Options:**

For large observations, use compression:

```python
observation_info=tfds.features.Tensor(
    shape=(84, 84, 3),
    dtype=tf.uint8,
    encoding=tfds.features.Encoding.ZLIB
)
```

**Sources:** [rlds/examples/rlds_tfds_envlogger.ipynb:400-409]()

### TFDSBackendWriter Configuration

The backend writer controls how data is persisted:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `data_directory` | Root directory for dataset files | Required |
| `split_name` | TFDS split name (e.g., 'train', 'test') | Required |
| `max_episodes_per_file` | Episodes per shard | Required |
| `ds_config` | DatasetConfig instance | Required |

**Sharding Behavior:**

When `max_episodes_per_file` episodes are recorded, EnvLogger automatically creates a new shard file. This prevents individual files from becoming too large and enables parallel loading.

**Sources:** [rlds/examples/rlds_tfds_envlogger.ipynb:413-417]()

## Metadata Callbacks

### Step-Level Metadata

Use `step_fn` to attach metadata to each step:

```python
def step_fn(timestep, action, env):
    """Called after each environment step."""
    return {
        'timestamp_ns': time.time_ns(),
        'policy_logits': agent.get_logits(),
        'value_estimate': agent.get_value()
    }

with envlogger.EnvLogger(
    env,
    backend=backend,
    step_fn=step_fn
) as env:
    # Use environment normally
    pass
```

**Function Signature:**
- **Input:** `(timestep, action, env)` - The timestep returned by the environment, the action taken, and the environment instance
- **Output:** Dictionary mapping string keys to values matching types in `step_metadata_info`

### Episode-Level Metadata

Use `episode_fn` to attach metadata to entire episodes:

```python
def episode_fn(timestep, action, env):
    """Called at episode end."""
    return {
        'episode_return': env.total_reward,
        'episode_length': env.step_count
    }
```

Note: Episode metadata is currently stored but not loaded by default when reading the dataset.

**Sources:** [README.md:136-138](), [rlds/examples/rlds_tfds_envlogger.ipynb:397-398]()

## Data Alignment and dm_env Convention

EnvLogger follows the `dm_env` timestep convention. Understanding the alignment between data generation and loading is critical:

```mermaid
graph LR
    subgraph "Generation (dm_env convention)"
        G1["reset()<br/>o_0, _, _, _"]
        G2["step(a_0)<br/>o_1, r_0, d_0, m_1"]
        G3["step(a_1)<br/>o_2, r_1, d_1, m_2"]
        
        G1 --> G2 --> G3
    end
    
    subgraph "RLDS Loading"
        L1["Step 0<br/>o_0, a_0, r_0, d_0"]
        L2["Step 1<br/>o_1, a_1, r_1, d_1"]
        L3["Step 2<br/>o_2, a_2, r_2, d_2"]
        
        L1 --> L2 --> L3
    end
    
    G1 -.->|"aligned to"| L1
    G2 -.->|"aligned to"| L1
    G3 -.->|"aligned to"| L2
```

**Diagram: Data Alignment Between Generation and Loading**

Key points:
- `o_i`: observation at step i
- `a_i`: action applied to `o_i`
- `r_i`: reward from applying `a_i` to `o_i`
- `d_i`: discount for reward `r_i`

The first timestep from `reset()` contains only the initial observation. The reward and action from step 0 appear in the timestep returned by the first `step()` call, but are aligned with step 0 in the loaded dataset.

**Sources:** [README.md:147-165]()

## Data Recovery

If recording is interrupted (e.g., machine preemption), the last shard may be incomplete. EnvLogger provides recovery utilities:

```python
from envlogger.backends import rlds_utils
import tensorflow_datasets as tfds

# Recover potentially corrupted last shard
builder = tfds.builder_from_directory('/tmp/my_dataset')
builder = rlds_utils.maybe_recover_last_shard(builder)

# Now safe to load
dataset = builder.as_dataset(split='all')
```

The `maybe_recover_last_shard` function:
1. Checks if the last shard is incomplete
2. Attempts to salvage valid episodes
3. Returns a builder with the recovered data

**Sources:** [rlds/examples/rlds_tfds_envlogger.ipynb:439-465]()

## Loading Generated Datasets

### Loading from Single Directory

```python
import tensorflow_datasets as tfds

# Load dataset from directory
builder = tfds.builder_from_directory('/tmp/my_dataset')
dataset = builder.as_dataset(split='all')

# Iterate over episodes
for episode in dataset:
    steps = episode['steps']
    for step in steps:
        observation = step['observation']
        action = step['action']
        reward = step['reward']
```

### Loading from Multiple Directories

Combine multiple recording sessions:

```python
# Load and merge multiple dataset directories
builder = tfds.builder_from_directories([
    '/tmp/dataset_session1',
    '/tmp/dataset_session2',
    '/tmp/dataset_session3'
])
dataset = builder.as_dataset(split='all')
```

**Requirements for merging:**
- All directories must have the same `DatasetConfig` (same shapes and types)
- Directories can be from different recording sessions

**Sources:** [rlds/examples/rlds_tfds_envlogger.ipynb:472-533](), [rlds/examples/rlds_tfds_envlogger.ipynb:541-661]()

## Directory Structure

EnvLogger creates the following structure:

```
data_directory/
├── features.json              # Dataset schema metadata
├── split_name/                # Split directory (e.g., 'train')
│   ├── episode_00000.tfrecord
│   ├── episode_00001.tfrecord
│   └── episode_00002.tfrecord
```

The `features.json` file contains the serialized `DatasetConfig` and is used by TFDS to reconstruct the dataset schema when loading.

**Sources:** [rlds/examples/rlds_tfds_envlogger.ipynb:279-308]()

## Code Entity Reference

```mermaid
graph TB
    subgraph "envlogger package"
        EnvLoggerClass["envlogger.EnvLogger<br/>main wrapper class"]
    end
    
    subgraph "envlogger.backends"
        TFDSWriter["tfds_backend_writer<br/>.TFDSBackendWriter<br/>writes to TFDS format"]
        RLDSUtils["rlds_utils<br/>.maybe_recover_last_shard<br/>recovery utility"]
    end
    
    subgraph "tfds.rlds"
        DsConfig["rlds_base.DatasetConfig<br/>schema definition"]
    end
    
    subgraph "tensorflow_datasets"
        BuilderFromDir["tfds.builder_from_directory<br/>load single dataset"]
        BuilderFromDirs["tfds.builder_from_directories<br/>load merged datasets"]
    end
    
    EnvLoggerClass -->|"requires"| TFDSWriter
    TFDSWriter -->|"uses"| DsConfig
    
    TFDSWriter -->|"creates files"| BuilderFromDir
    TFDSWriter -->|"creates files"| BuilderFromDirs
    
    BuilderFromDir -->|"may need"| RLDSUtils
    BuilderFromDirs -->|"may need"| RLDSUtils
```

**Diagram: Key Code Entities in EnvLogger Workflow**

**Sources:** [rlds/examples/rlds_tfds_envlogger.ipynb:256-267](), [README.md:366-368]()

## Best Practices

### Episode Count Per Shard

Choose `max_episodes_per_file` based on:
- **Episode length**: Shorter episodes → larger value (e.g., 1000-10000)
- **Episode size**: Larger observations → smaller value (e.g., 100-500)
- **Target**: Each shard should be 100MB-1GB for optimal loading performance

### Memory Management

For environments with large observations:
- Use `encoding=tfds.features.Encoding.ZLIB` in `DatasetConfig`
- Reduce `max_episodes_per_file` to limit memory usage during writes
- Consider recording in multiple sessions and merging with `builder_from_directories`

### Metadata Strategy

Only include metadata that will be used during training:
- Avoid storing redundant information that can be recomputed
- Large metadata items (e.g., model weights) can significantly increase dataset size
- Step metadata is more accessible than episode metadata in the RLDS format

**Sources:** [rlds/examples/rlds_tfds_envlogger.ipynb:336-339]()

## Troubleshooting

### Issue: "Unable to open file" Error

**Cause:** Last shard is corrupted from interrupted recording

**Solution:**
```python
builder = rlds_utils.maybe_recover_last_shard(
    tfds.builder_from_directory(path)
)
```

### Issue: Dataset Shape Mismatch When Merging

**Cause:** Different `DatasetConfig` schemas across directories

**Solution:** Ensure all recording sessions use identical `DatasetConfig` parameters. Verify with:
```python
# Check features.json in each directory
```

### Issue: Large Dataset Files

**Cause:** `max_episodes_per_file` too large or no compression

**Solution:**
- Reduce `max_episodes_per_file`
- Add compression: `encoding=tfds.features.Encoding.ZLIB`

**Sources:** [rlds/examples/rlds_tfds_envlogger.ipynb:439-465]()

## Related Pages

- [Data Structures](#3.1) - RLDS episode and step format
- [Writing Episodes to TFDS](#6.2) - Alternative writing methods
- [Loading Datasets](#6.3) - Advanced loading techniques
- [Using RLDS Creator](#4.2) - Recording human demonstrations

---

# Page: Using RLDS Creator

# Using RLDS Creator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/examples.md](docs/examples.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [docs/tfds-add.md](docs/tfds-add.md)

</details>



## Purpose and Scope

This page documents RLDS Creator, an external tool for generating RLDS-compliant datasets from human interactions with environments. RLDS Creator is designed for scenarios where you need to collect demonstration data from human operators rather than programmatic agents.

For creating datasets from programmatic agents and RL environments, see [Using EnvLogger](#4.1). For converting existing datasets to RLDS format, see [Converting Existing Datasets](#4.3). For information on writing RLDS datasets to TFDS format after creation, see [TFDS Integration](#6).

**Note**: RLDS Creator is a separate repository maintained at [github.com/google-research/rlds-creator](http://github.com/google-research/rlds-creator). This page provides an overview of its role in the RLDS ecosystem and how to integrate its outputs with the RLDS library.

## Overview

RLDS Creator is an external tool that enables collection of episodic data from human interactions with environments. Unlike [EnvLogger](#4.1), which records interactions between programmatic agents and environments, RLDS Creator is specifically designed for human-in-the-loop data collection scenarios such as:

- Teleoperation demonstrations
- Expert human gameplay
- Human-generated training data for imitation learning
- Interactive annotation of environment states

The tool generates datasets that conform to the RLDS format specification, ensuring compatibility with the RLDS transformation library and TFDS integration layer.

**Sources**: [README.md:1-16](), [README.md:167-170]()

## RLDS Creator in the Data Pipeline

```mermaid
graph TB
    subgraph "Data Sources"
        Human["Human Operator<br/>Controller/Keyboard/UI"]
        Env["Environment<br/>Game/Simulator/Robot"]
    end
    
    subgraph "RLDS Creator Tool"
        Interface["Human Interface<br/>Input Collection"]
        Recorder["Episode Recorder<br/>State/Action Logging"]
        Creator["rlds-creator<br/>github.com/google-research/rlds-creator"]
    end
    
    subgraph "RLDS Format Output"
        Episodes["Episode Dataset<br/>RLDS-compliant structure"]
        Steps["Step Data<br/>observation, action, reward, etc."]
    end
    
    subgraph "RLDS Library Integration"
        Types["rlds.rlds_types<br/>Episode & Step validation"]
        Transform["rlds.transformations<br/>Data processing"]
        Writer["rlds.tfds.EpisodeWriter<br/>Persist to TFDS"]
    end
    
    subgraph "Storage"
        TFDS["TensorFlow Datasets<br/>Local or Catalog"]
    end
    
    Human -->|controls| Env
    Human -->|inputs| Interface
    Env -->|observations| Interface
    
    Interface --> Recorder
    Recorder --> Creator
    
    Creator -->|generates| Episodes
    Episodes -->|contains| Steps
    
    Episodes --> Types
    Types -->|validates| Transform
    Transform -->|processed data| Writer
    
    Writer -->|writes| TFDS
    
    style Creator fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Episodes fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Types fill:#ffe1f5,stroke:#333,stroke-width:2px
```

**Diagram**: RLDS Creator Data Flow - Shows how human interactions are captured by RLDS Creator and integrated into the RLDS ecosystem.

**Sources**: [README.md:1-20](), High-level diagrams (Diagram 1)

## When to Use RLDS Creator

### RLDS Creator vs EnvLogger

| Aspect | RLDS Creator | EnvLogger |
|--------|--------------|-----------|
| **Data Source** | Human operator | Programmatic agent |
| **Use Cases** | Demonstrations, teleoperation, expert gameplay | RL training runs, policy evaluation, synthetic data |
| **Recording Mode** | Interactive UI/controller input | Automated `dm_env` wrapper |
| **Repository** | [github.com/google-research/rlds-creator](http://github.com/google-research/rlds-creator) | [github.com/deepmind/envlogger](http://github.com/deepmind/envlogger) |
| **Integration** | Outputs RLDS format | Can output RLDS-compatible TFDS format |
| **Typical Volume** | Lower (human-limited) | Higher (can run 24/7) |

Choose RLDS Creator when you need:
- Expert demonstrations for imitation learning
- Human-generated trajectories for learning from demonstrations (LfD)
- Baseline datasets from human performance
- Interactive data collection with real-time human decision-making

Choose [EnvLogger](#4.1) when you need:
- Data from RL agents during training
- Synthetic datasets from policy rollouts
- Large-scale automated data collection
- Reproducible environment interactions

**Sources**: [README.md:125-170]()

## Dataset Structure and Compatibility

RLDS Creator generates datasets that comply with the RLDS format specification, producing the same episode and step structure as other RLDS data sources:

### Episode Structure

```mermaid
graph TB
    subgraph "RLDS Creator Output"
        Dataset["tf.data.Dataset<br/>of Episodes"]
        
        subgraph "Episode Dictionary"
            StepsDS["steps: tf.data.Dataset"]
            EpMeta["episode_metadata<br/>episode_id, agent_id, etc."]
        end
        
        subgraph "Step Dictionary"
            Obs["observation: current state"]
            Act["action: human input"]
            Rew["reward: environment feedback"]
            IsFirst["is_first: bool"]
            IsLast["is_last: bool"]
            IsTerm["is_terminal: bool (optional)"]
            Disc["discount: float (optional)"]
            StepMeta["step_metadata (optional)"]
        end
    end
    
    subgraph "RLDS Library Compatibility"
        BuildEp["rlds.rlds_types.build_episode"]
        BuildStep["rlds.rlds_types.build_step"]
        Constants["OBSERVATION, ACTION,<br/>REWARD, IS_FIRST, etc."]
    end
    
    Dataset --> StepsDS
    Dataset --> EpMeta
    
    StepsDS -->|contains| Obs
    StepsDS -->|contains| Act
    StepsDS -->|contains| Rew
    StepsDS -->|contains| IsFirst
    StepsDS -->|contains| IsLast
    StepsDS -->|contains| IsTerm
    StepsDS -->|contains| Disc
    StepsDS -->|contains| StepMeta
    
    BuildEp -.->|validates| Dataset
    BuildStep -.->|validates| StepsDS
    Constants -.->|defines keys| Obs
    Constants -.->|defines keys| Act
    Constants -.->|defines keys| Rew
    
    style Dataset fill:#e1f5ff,stroke:#333,stroke-width:2px
    style BuildEp fill:#ffe1f5,stroke:#333,stroke-width:2px
    style BuildStep fill:#ffe1f5,stroke:#333,stroke-width:2px
```

**Diagram**: RLDS Creator Output Structure - Shows the nested dataset structure produced by RLDS Creator and its compatibility with `rlds.rlds_types`.

**Sources**: [README.md:59-116](), [rlds/__init__.py]() (exports types)

### Standard Fields

The datasets generated by RLDS Creator include all standard RLDS fields:

**Mandatory Step Fields**:
- `is_first`: Boolean indicating the first step (initial observation)
- `is_last`: Boolean indicating the last step

**Common Optional Step Fields**:
- `observation`: Current environment state visible to human
- `action`: Action taken by human operator
- `reward`: Reward signal from environment
- `is_terminal`: Whether episode ended in terminal state
- `discount`: Discount factor for this transition

**Recommended Episode Metadata**:
- `episode_id`: Unique identifier for the episode
- `agent_id`: Identifier for the human operator
- `environment_config`: Configuration of the environment
- `experiment_id`: ID if part of a data collection experiment

**Sources**: [README.md:64-116]()

## Integration Workflow

### Basic Workflow

```mermaid
graph LR
    subgraph "Step 1: Data Collection"
        Collect["Use RLDS Creator<br/>to record human<br/>interactions"]
    end
    
    subgraph "Step 2: Validation"
        Validate["Validate with<br/>rlds.rlds_types<br/>build_episode"]
    end
    
    subgraph "Step 3: Optional Processing"
        Process["Apply transformations<br/>rlds.transformations.*"]
    end
    
    subgraph "Step 4: Persistence"
        Config["Generate TFDS config<br/>config_generator"]
        Write["Write to TFDS<br/>EpisodeWriter"]
    end
    
    subgraph "Step 5: Distribution"
        Load["Load with TFDS<br/>tfds.builder_from_directory"]
    end
    
    Collect --> Validate
    Validate --> Process
    Process --> Config
    Config --> Write
    Write --> Load
    
    style Collect fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Validate fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Write fill:#ffe1f5,stroke:#333,stroke-width:2px
```

**Diagram**: RLDS Creator Integration Workflow - End-to-end process from data collection to storage.

### Code Integration Pattern

While the actual RLDS Creator tool runs separately, integrating its output follows this pattern:

```python
# Step 1: Load data generated by RLDS Creator
# (Specific loading mechanism depends on RLDS Creator output format)
raw_dataset = load_rlds_creator_output(output_path)

# Step 2: Validate structure using rlds.rlds_types
import rlds
for episode in raw_dataset.take(1):
    # Verify episode has required structure
    assert rlds.STEPS in episode
    steps_ds = episode[rlds.STEPS]
    
    for step in steps_ds.take(1):
        # Verify step has mandatory fields
        assert rlds.IS_FIRST in step
        assert rlds.IS_LAST in step

# Step 3: Apply transformations if needed
from rlds import transformations as rlds_transforms
processed_dataset = raw_dataset.map(
    lambda episode: rlds_transforms.map_nested_steps(
        episode, 
        preprocessing_fn
    )
)

# Step 4: Write to TFDS format
from rlds.tfds import config_generator, episode_writer

# Generate TFDS configuration
config = config_generator.generate_config_from_spec(
    dataset_spec,
    dataset_name='my_human_demos'
)

# Write episodes to TFDS
with episode_writer.EpisodeWriter(
    data_directory='/tmp/my_demos',
    config=config
) as writer:
    for episode in processed_dataset:
        writer.add_episode(episode)
```

**Key Integration Points**:

1. **Type Validation**: Use `rlds.rlds_types` constants (`OBSERVATION`, `ACTION`, `REWARD`, `IS_FIRST`, `IS_LAST`, etc.) to validate dataset structure
2. **Transformations**: Apply any necessary preprocessing using `rlds.transformations`
3. **Configuration**: Auto-generate TFDS config with `rlds.tfds.config_generator`
4. **Persistence**: Write to TFDS format using `rlds.tfds.episode_writer.EpisodeWriter`

**Sources**: [README.md:118-146](), [rlds/tfds/config_generator.py](), [rlds/tfds/episode_writer.py]()

## Data Quality Considerations

When collecting human-generated data with RLDS Creator, consider:

### Episode Metadata

Include comprehensive metadata to enable filtering and analysis:

```python
# Recommended metadata fields
episode_metadata = {
    'episode_id': unique_id,  # Required for deduplication
    'agent_id': operator_identifier,  # Track data source
    'environment_config': env_config_dict,  # Reproducibility
    'experiment_id': experiment_name,  # Group related sessions
    'timestamp': collection_time,  # Temporal ordering
    'skill_level': operator_skill,  # Optional: filter by expertise
    'success': episode_succeeded,  # Optional: filter by outcome
}
```

### Data Validation

After collection, validate data quality:

- **Episode Completeness**: Verify all episodes have `is_first=True` in first step and `is_last=True` in final step
- **Action Consistency**: Check action dimensions match environment action space
- **Observation Validity**: Ensure observations are within expected ranges
- **Reward Signals**: Verify reward values are meaningful for the task

Use the `invalid` episode flag (documented in [README.md:83-88]()) to mark problematic episodes that should be filtered during loading.

**Sources**: [README.md:64-116]()

## Storage and Loading

### Writing to TFDS

After generating data with RLDS Creator, persist to TFDS format for efficient loading:

```python
from rlds.tfds import config_generator, episode_writer

# Auto-generate configuration from first few episodes
sample_episodes = dataset.take(10)
config = config_generator.generate_config_from_spec(
    extract_spec_from_episodes(sample_episodes),
    dataset_name='human_demos'
)

# Write all episodes
with episode_writer.EpisodeWriter(
    data_directory='/path/to/output',
    config=config
) as writer:
    for episode in dataset:
        writer.add_episode(episode)
```

### Loading for Training

Load the persisted dataset using TFDS:

```python
import tensorflow_datasets as tfds

# Load from local directory
builder = tfds.builder_from_directory('/path/to/output')
dataset = builder.as_dataset(split='train')

# Or combine multiple data collection sessions
builders = tfds.builder_from_directories([
    '/path/to/session1',
    '/path/to/session2',
    '/path/to/session3'
])
combined_dataset = builders.as_dataset(split='train')
```

**Sources**: [README.md:183-198](), [docs/tfds-add.md:1-32]()

## Comparison with Other Data Sources

```mermaid
graph TB
    subgraph "Data Generation Methods"
        Human["RLDS Creator<br/>Human demonstrations"]
        Agent["EnvLogger<br/>Agent interactions"]
        Existing["Manual Conversion<br/>Existing datasets"]
    end
    
    subgraph "RLDS Format"
        Format["Standardized Episode/Step<br/>Structure"]
    end
    
    subgraph "Processing & Storage"
        Trans["rlds.transformations<br/>Common preprocessing"]
        Writer["rlds.tfds.EpisodeWriter<br/>Unified persistence"]
        TFDS["TensorFlow Datasets<br/>Unified loading"]
    end
    
    subgraph "Consumption"
        Training["ML Training Pipeline<br/>Identical loading code"]
    end
    
    Human -->|generates| Format
    Agent -->|generates| Format
    Existing -->|converts to| Format
    
    Format --> Trans
    Trans --> Writer
    Writer --> TFDS
    TFDS --> Training
    
    style Human fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Agent fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Format fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Diagram**: Data Source Convergence - All data sources converge to the same RLDS format, enabling unified processing and consumption.

**Key Advantage**: Once data is in RLDS format (regardless of whether it came from RLDS Creator, EnvLogger, or manual conversion), all downstream processing, storage, and loading code is identical.

**Sources**: [README.md:1-20](), High-level diagrams

## Next Steps

After generating data with RLDS Creator:

1. **Validate Format**: Ensure compliance with RLDS standards (see [Core Concepts](#3))
2. **Apply Transformations**: Use RLDS transformation library as needed (see [Data Transformations](#5))
3. **Persist to TFDS**: Write to TFDS format for efficient access (see [Writing Episodes to TFDS](#6.2))
4. **Use in Training**: Load and consume data in ML pipelines (see [Practical Examples](#8))

For detailed information on:
- Episode and Step structure: See [Data Structures](#3.1)
- Metadata standards: See [Metadata Standards](#3.2)
- TFDS configuration: See [Configuration Generation](#6.1)
- Loading datasets: See [Loading Datasets](#6.3)

**Sources**: [README.md:1-224]()

## External Resources

- **RLDS Creator Repository**: [github.com/google-research/rlds-creator](http://github.com/google-research/rlds-creator)
- **RLDS Ecosystem Blog Post**: [Google AI Blog](https://ai.googleblog.com/2021/12/rlds-ecosystem-to-generate-share-and.html)
- **RLDS Paper**: [arXiv:2111.02767](https://arxiv.org/abs/2111.02767)

**Sources**: [README.md:18-20](), [README.md:342-354]()

---

# Page: Converting Existing Datasets

# Converting Existing Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [docs/tfds-add.md](docs/tfds-add.md)
- [rlds/tfds/__init__.py](rlds/tfds/__init__.py)
- [rlds/tfds/config_generator.py](rlds/tfds/config_generator.py)
- [rlds/tfds/config_generator_test.py](rlds/tfds/config_generator_test.py)

</details>



## Purpose and Scope

This page describes how to convert existing RL datasets to RLDS format and integrate them with TensorFlow Datasets (TFDS). The conversion process involves two main activities: (1) transforming your data to conform to the RLDS episode/step structure, and (2) generating the necessary TFDS configuration and writing the data to TFDS format.

For information about creating new datasets from environment interactions, see [Using EnvLogger](#4.1). For human-generated datasets, see [Using RLDS Creator](#4.2). For loading and consuming RLDS datasets once they are in TFDS format, see [Loading Datasets](#6.3).

**Sources:** docs/tfds-add.md:1-71

## Conversion Scenarios

The conversion approach depends on your dataset's current format:

| Scenario | Current State | Required Actions | Complexity |
|----------|--------------|------------------|------------|
| **Raw Format** | Custom file format (HDF5, pickle, etc.) | 1. Transform to RLDS structure<br>2. Generate TFDS config<br>3. Write to TFDS | High |
| **RLDS in TFDS** | Already RLDS-compliant and in TFDS format | Create TFDS builder (optional for reshuffling/sharing) | Low |
| **RLDS not in TFDS** | RLDS-compliant but in Riegeli or other format | Generate config and convert to TFDS | Medium |
| **TFDS (non-RLDS)** | In TFDS but incompatible structure | Transform during loading or regenerate with RLDS structure | Medium |

### Raw Format Datasets

For datasets in custom formats (e.g., D4RL's HDF5 files, custom pickle dumps), you must:

1. Read your raw data files
2. Transform the data into RLDS episode/step structure
3. Use `generate_config_from_spec()` to automatically create TFDS configuration
4. Use `EpisodeWriter` to write episodes to TFDS format

### RLDS Datasets Already in TFDS Format

If your dataset is already in RLDS format and stored as TFDS, you may still want to create a TFDS builder to:

- **Reshuffle episodes**: Episodes generated with EnvLogger are stored in generation order; reshuffling improves training distribution
- **Publish to catalog**: Make the dataset discoverable via the TFDS catalog
- **Add documentation**: Provide dataset description, citations, and metadata

Most steps will be simplified since the data is already in the correct format.

### RLDS Datasets Not in TFDS Format

If you generated data with EnvLogger using the Riegeli backend, or have RLDS-structured data in another format, you need to convert it to TFDS. This involves creating a TFDS builder that reads your data and uses the RLDS helpers in TFDS to structure the output correctly.

**Sources:** docs/tfds-add.md:3-71

## Conversion Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        RawFiles["Raw Dataset Files<br/>(HDF5, pickle, JSON, etc.)"]
        RiegeliData["Riegeli RLDS Data<br/>(EnvLogger backend)"]
        NonRLDS["Non-RLDS TFDS Dataset"]
    end
    
    subgraph "Data Reading Layer"
        CustomReader["Custom Data Reader<br/>User-implemented"]
        RiegeliReader["Riegeli Reader<br/>From EnvLogger"]
        TFDSReader["TFDS Builder<br/>generate_examples()"]
    end
    
    subgraph "RLDS Transformation"
        EpisodeBuilder["Build RLDS Episodes<br/>rlds_types.build_episode()"]
        StepBuilder["Build RLDS Steps<br/>rlds_types.build_step()"]
        Validation["Validate Structure<br/>Check OBSERVATION, ACTION,<br/>REWARD, IS_FIRST, IS_LAST"]
    end
    
    subgraph "Configuration Generation"
        ExtractFeature["extract_feature_from_data()<br/>Infer tensor specs"]
        GenerateConfig["generate_config_from_spec()<br/>Create DatasetConfig"]
        ConfigOutput["tfds.rlds.rlds_base.DatasetConfig<br/>observation_info, action_info,<br/>reward_info, metadata_info"]
    end
    
    subgraph "TFDS Writing"
        EpWriter["EpisodeWriter<br/>add_episode()"]
        SeqWriter["TFDS SequentialWriter<br/>Shard management"]
        TFRecords["TFDS Shards<br/>episode_*.tfrecord"]
    end
    
    subgraph "TFDS Integration"
        BuilderClass["TFDS Builder Class<br/>_generate_examples()<br/>_info()"]
        DownloadPrepare["download_and_prepare()<br/>Run conversion pipeline"]
        Catalog["TFDS Catalog<br/>or Local Directory"]
    end
    
    RawFiles --> CustomReader
    RiegeliData --> RiegeliReader
    NonRLDS --> TFDSReader
    
    CustomReader --> EpisodeBuilder
    RiegeliReader --> EpisodeBuilder
    TFDSReader --> Validation
    
    EpisodeBuilder --> StepBuilder
    StepBuilder --> Validation
    
    Validation --> ExtractFeature
    ExtractFeature --> GenerateConfig
    GenerateConfig --> ConfigOutput
    
    ConfigOutput --> EpWriter
    Validation --> EpWriter
    EpWriter --> SeqWriter
    SeqWriter --> TFRecords
    
    ConfigOutput --> BuilderClass
    TFRecords --> BuilderClass
    BuilderClass --> DownloadPrepare
    DownloadPrepare --> Catalog
```

**Sources:** docs/tfds-add.md:3-71, rlds/tfds/config_generator.py:173-228, Diagram 4 from context

## Automatic Configuration Generation

The `config_generator` module provides automatic TFDS configuration generation from RLDS data, eliminating the need for manual feature specification.

### The `generate_config_from_spec()` Function

The primary entry point for configuration generation is [rlds/tfds/config_generator.py:173-228]():

```python
generate_config_from_spec(
    episode_spec: tf.TensorSpec,
    name: str = 'default_config',
    use_images: bool = True,
    image_encoding: str = 'png'
) -> tfds.rlds.rlds_base.DatasetConfig
```

**Parameters:**
- `episode_spec`: RLDS episode specification (typically from `dataset.element_spec`)
- `name`: Configuration name for identification
- `use_images`: If `True`, automatically detects and encodes images as `tfds.features.Image`
- `image_encoding`: Image encoding format (`'png'`, `'jpeg'`, etc.)

**Returns:** A `DatasetConfig` object with automatically inferred feature types

### Configuration Generation Process

```mermaid
graph TB
    EpisodeSpec["Episode TensorSpec<br/>From tf.data.Dataset.element_spec"]
    
    ExtractEpisodeMeta["Extract Episode Metadata<br/>All keys except STEPS"]
    ExtractSteps["Extract Step Spec<br/>episode_spec[STEPS].element_spec"]
    
    SeparateStandard["Separate Standard Fields<br/>OBSERVATION, ACTION, REWARD,<br/>DISCOUNT, IS_FIRST, IS_LAST,<br/>IS_TERMINAL"]
    ExtractStepMeta["Extract Step Metadata<br/>All other fields"]
    
    FeatureExtraction["extract_feature_from_data()<br/>For each field"]
    
    ObsInfo["observation_info:<br/>TFDS feature type"]
    ActionInfo["action_info:<br/>TFDS feature type"]
    RewardInfo["reward_info:<br/>TFDS feature type"]
    DiscountInfo["discount_info:<br/>TFDS feature type (optional)"]
    EpMetaInfo["episode_metadata_info:<br/>Dict of TFDS features"]
    StepMetaInfo["step_metadata_info:<br/>Dict of TFDS features"]
    
    ConfigObj["DatasetConfig Object<br/>Complete TFDS configuration"]
    
    EpisodeSpec --> ExtractEpisodeMeta
    EpisodeSpec --> ExtractSteps
    
    ExtractEpisodeMeta --> FeatureExtraction
    ExtractSteps --> SeparateStandard
    ExtractSteps --> ExtractStepMeta
    
    SeparateStandard --> FeatureExtraction
    ExtractStepMeta --> FeatureExtraction
    
    FeatureExtraction --> ObsInfo
    FeatureExtraction --> ActionInfo
    FeatureExtraction --> RewardInfo
    FeatureExtraction --> DiscountInfo
    FeatureExtraction --> EpMetaInfo
    FeatureExtraction --> StepMetaInfo
    
    ObsInfo --> ConfigObj
    ActionInfo --> ConfigObj
    RewardInfo --> ConfigObj
    DiscountInfo --> ConfigObj
    EpMetaInfo --> ConfigObj
    StepMetaInfo --> ConfigObj
```

The function performs the following steps [rlds/tfds/config_generator.py:194-228]():

1. **Extract Episode Metadata**: Processes all episode-level fields except `STEPS`
2. **Extract Step Specification**: Gets the element spec from `episode_spec[STEPS]`
3. **Separate Standard Fields**: Identifies core RLDS fields (`OBSERVATION`, `ACTION`, `REWARD`, etc.)
4. **Extract Step Metadata**: Processes additional custom step fields
5. **Generate Feature Types**: Calls `extract_feature_from_data()` for each field
6. **Create DatasetConfig**: Assembles all feature types into a configuration object

**Sources:** rlds/tfds/config_generator.py:173-228, rlds/tfds/config_generator.py:25-29

## Feature Type Detection

The `extract_feature_from_data()` function automatically infers TFDS feature types from data samples [rlds/tfds/config_generator.py:86-168]():

```python
extract_feature_from_data(
    data: Union[Dict[str, Any], List[Any], Union[tf.Tensor, np.ndarray, Any]],
    use_images: bool,
    image_encoding: Optional[str],
    field_name: Optional[str] = None,
    squeeze_scalars: bool = True,
    convert_tuple_to_list: bool = False,
    tensor_encoding=tfds.features.Encoding.ZLIB,
) -> Union[Dict[str, Any], tfds.features.FeatureConnector]
```

### Detection Logic

```mermaid
graph TB
    Input["Data Sample"]
    
    CheckDict{"Is Dict?"}
    CheckTuple{"Is Tuple?"}
    CheckList{"Is List?"}
    CheckImage{"Is Image?<br/>_is_image()"}
    CheckScalar{"Is Scalar?<br/>_is_scalar()"}
    CheckString{"Is String<br/>dtype?"}
    
    DictFeature["tfds.features.FeaturesDict<br/>Recursively process each key"]
    TupleError["ValueError:<br/>Tuples not supported<br/>(unless convert_tuple_to_list)"]
    SequenceFeature["tfds.features.Sequence<br/>Process first element"]
    ImageFeature["tfds.features.Image<br/>With specified encoding"]
    ScalarFeature["tf.dtype<br/>Scalar type"]
    TextFeature["tfds.features.Text<br/>String data"]
    TensorFeature["tfds.features.Tensor<br/>With shape and dtype"]
    
    Input --> CheckDict
    CheckDict -->|Yes| DictFeature
    CheckDict -->|No| CheckTuple
    CheckTuple -->|Yes| TupleError
    CheckTuple -->|No| CheckList
    CheckList -->|Yes| SequenceFeature
    CheckList -->|No| CheckImage
    CheckImage -->|Yes| ImageFeature
    CheckImage -->|No| CheckScalar
    CheckScalar -->|Yes| ScalarFeature
    CheckScalar -->|No| CheckString
    CheckString -->|Yes| TextFeature
    CheckString -->|No| TensorFeature
```

### Image Detection

The `_is_image()` function determines if data should be encoded as an image [rlds/tfds/config_generator.py:32-59]():

**Criteria (all must be satisfied):**
1. Field name contains `"image"` or `"Image"`
2. Valid image encoding specified (e.g., `'png'`, `'jpeg'`)
3. Either:
   - Scalar with `tf.string` dtype (encoded image), OR
   - Tensor with valid image shape (2D or 3D with ≤4 dimensions for GIFs)
4. Valid image dtype (`uint8`, `uint16`, `float32`)
5. For multi-channel images: last dimension must be 1 (handled incorrectly in code, likely a bug)

### Scalar Detection

The `_is_scalar()` function identifies scalar values [rlds/tfds/config_generator.py:62-83]():

- Data has no `shape` attribute → scalar
- Shape is `()` or `tf.TensorShape([])` → scalar
- If `squeeze_scalars=True`: shape `(1,)` → scalar
- Otherwise: shape `(1,)` → 1-element tensor

### Supported Data Types

| Input Type | TFDS Feature | Notes |
|------------|--------------|-------|
| `dict` | `tfds.features.FeaturesDict` | Recursively processes nested structure |
| `list` | `tfds.features.Sequence` | All elements must have same type |
| `tuple` | Error (or `Sequence` if converted) | TFDS does not support tuples |
| Image data | `tfds.features.Image` | Based on field name and data characteristics |
| Scalar | `tf.dtype` | Primitive TensorFlow dtype |
| String tensor | `tfds.features.Text` | For text data |
| Multi-dim tensor | `tfds.features.Tensor` | With shape and dtype |
| NumPy array | `tfds.features.Tensor` | Converted to TensorFlow types |

**Sources:** rlds/tfds/config_generator.py:32-168, rlds/tfds/config_generator_test.py:30-123

## Conversion Workflow

### Step 1: Read and Structure Your Data

Transform your raw data into RLDS episode/step structure. Each episode should be a dictionary containing:

- **Episode-level metadata**: `EPISODE_ID`, custom metadata fields
- **Steps dataset**: `STEPS` key containing a collection of step dictionaries

Each step should contain:
- `OBSERVATION`: State observation
- `ACTION`: Action taken
- `REWARD`: Scalar reward
- `IS_FIRST`: Boolean indicating first step
- `IS_LAST`: Boolean indicating last step
- `IS_TERMINAL`: Boolean indicating terminal state
- `DISCOUNT`: Discount factor (optional)
- Additional metadata (optional)

Refer to page [3.1](#3.1) for detailed information about RLDS data structures.

### Step 2: Generate TFDS Configuration

Create a sample episode or obtain the dataset's element spec, then generate the configuration:

```python
import rlds
import tensorflow_datasets as tfds

# Option 1: From a sample episode
sample_episode = {
    'episode_id': 0,
    'steps': [
        {
            'observation': ...,
            'action': ...,
            'reward': 0.0,
            'is_first': True,
            'is_last': False,
            'is_terminal': False,
        },
        # ... more steps
    ]
}

# Convert to tf.data.Dataset to get element_spec
sample_ds = tf.data.Dataset.from_tensors(sample_episode)
episode_spec = sample_ds.element_spec

# Generate configuration
config = rlds.generate_config_from_spec(
    episode_spec=episode_spec,
    name='my_dataset_config',
    use_images=True,
    image_encoding='png'
)
```

### Step 3: Write Episodes to TFDS

Use the `EpisodeWriter` to write your episodes to TFDS format. See page [6.2](#6.2) for detailed information about the `EpisodeWriter` API.

### Step 4: Create TFDS Builder (Optional)

For sharing or publishing your dataset, create a TFDS builder class. This is particularly simple for RLDS datasets as TFDS provides helper base classes.

**Sources:** docs/tfds-add.md:5-31, rlds/tfds/config_generator.py:173-228

## Integration with TFDS Builder

```mermaid
graph LR
    subgraph "Custom Builder Implementation"
        BuilderInit["__init__()<br/>Set dataset info"]
        InfoMethod["_info()<br/>Return tfds.core.DatasetInfo"]
        GenExamples["_generate_examples()<br/>Yield (key, episode) pairs"]
    end
    
    subgraph "Configuration Usage"
        ConfigLoad["Load DatasetConfig<br/>From generate_config_from_spec()"]
        FeatureDict["Build tfds.features.FeaturesDict<br/>Using config fields"]
        Metadata["Add metadata<br/>description, homepage, citation"]
    end
    
    subgraph "Data Generation"
        ReadSource["Read Source Data<br/>HDF5, Riegeli, etc."]
        Transform["Transform to RLDS<br/>Episode structure"]
        Yield["Yield Episodes<br/>As dictionaries"]
    end
    
    subgraph "TFDS Pipeline"
        DownloadPrep["download_and_prepare()<br/>User invokes"]
        WriteShards["Write TFRecord Shards<br/>Managed by TFDS"]
        BuildInfo["Build dataset_info.json<br/>Store metadata"]
    end
    
    BuilderInit --> InfoMethod
    BuilderInit --> GenExamples
    
    ConfigLoad --> InfoMethod
    InfoMethod --> FeatureDict
    InfoMethod --> Metadata
    
    ReadSource --> GenExamples
    GenExamples --> Transform
    Transform --> Yield
    
    FeatureDict --> DownloadPrep
    Yield --> DownloadPrep
    DownloadPrep --> WriteShards
    DownloadPrep --> BuildInfo
```

### Builder Class Structure

When creating a TFDS builder for your converted dataset:

1. **Inherit from appropriate base class**: Use `tfds.core.GeneratorBasedBuilder` or RLDS-specific helpers
2. **Implement `_info()`**: Define dataset features using the generated `DatasetConfig`
3. **Implement `_split_generators()`**: Specify data splits (train, test, etc.)
4. **Implement `_generate_examples()`**: Read source data and yield RLDS episodes

### Example Builder Pattern

The TFDS repository contains examples of RLDS dataset builders:
- RoboSuite datasets: Use RLDS helpers for Envlogger/Creator data
- D4RL datasets: Custom transformation from HDF5 to RLDS structure
- MT-Opt: Direct use of TFDS backend data

When implementing `_generate_examples()`, ensure your output matches the RLDS structure defined in `rlds_types` to maintain compatibility with RLDS transformation pipelines.

**Sources:** docs/tfds-add.md:55-71

## Handling Different Data Formats

### HDF5 Format (e.g., D4RL)

Common structure in D4RL datasets:
- Flat arrays: `observations`, `actions`, `rewards`, `terminals`
- Need to segment into episodes based on `terminals` array

Conversion approach:
1. Read arrays from HDF5
2. Identify episode boundaries using terminal flags
3. Group arrays into episodes
4. Create RLDS step dictionaries
5. Build episode dictionaries with steps

### Pickle/NumPy Format

For datasets stored as pickled dictionaries or NumPy arrays:
1. Load data structure
2. Map fields to RLDS standard keys
3. Handle variable-length episodes
4. Convert arrays to appropriate TensorFlow dtypes

### Existing TFDS Datasets

For datasets already in TFDS but not RLDS-compliant:
1. Load using standard TFDS methods
2. Apply transformation pipeline to restructure data
3. Use RLDS transformations to ensure correct format
4. Optionally regenerate with RLDS structure

### Video/Image Sequences

For datasets with image observations:
1. Ensure field names include `"image"` or `"Image"` for automatic detection
2. Use appropriate image encoding (`'png'` for lossless, `'jpeg'` for lossy)
3. Consider memory/storage tradeoffs with different encodings
4. Set `use_images=True` in `generate_config_from_spec()`

**Sources:** docs/tfds-add.md:3-71, rlds/tfds/config_generator.py:32-59

## Configuration Options

### Image Encoding

The `image_encoding` parameter controls how image data is stored [rlds/tfds/config_generator.py:186-187]():

| Encoding | Use Case | Characteristics |
|----------|----------|-----------------|
| `'png'` | Lossless compression | Default; good for robot vision, screenshots |
| `'jpeg'` | Lossy compression | Smaller files; acceptable for natural images |
| `None` | No encoding | Raw tensor storage; largest size |

### Scalar Squeezing

The `squeeze_scalars` parameter affects how single-element arrays are treated [rlds/tfds/config_generator.py:91]():

- `squeeze_scalars=True` (default): Shape `(1,)` → scalar
- `squeeze_scalars=False`: Shape `(1,)` → 1-element tensor

This affects how the data is stored and loaded. Use consistent settings throughout your pipeline.

### Tensor Encoding

The `tensor_encoding` parameter controls compression for tensor storage [rlds/tfds/config_generator.py:93]():

- `tfds.features.Encoding.ZLIB` (default): Compressed storage
- `tfds.features.Encoding.NONE`: Uncompressed storage

Compression reduces disk usage but adds decompression overhead during loading.

**Sources:** rlds/tfds/config_generator.py:86-111

## Common Conversion Patterns

### Pattern 1: Flat Trajectory Format

Source format: Flat arrays for full trajectories
```
observations: [T, obs_dim]
actions: [T, action_dim]
rewards: [T]
terminals: [T]  # Boolean indicators
```

Conversion steps:
1. Split arrays at terminal boundaries
2. Iterate through episodes
3. For each episode, create steps from slices
4. Mark first/last/terminal flags appropriately

### Pattern 2: Pre-segmented Episodes

Source format: List of episode dictionaries
```
[
  {
    'observations': [episode_length, obs_dim],
    'actions': [episode_length, action_dim],
    ...
  },
  ...
]
```

Conversion steps:
1. Iterate through episode list
2. For each episode, iterate through timesteps
3. Build step dictionaries
4. Construct episode with steps dataset

### Pattern 3: Hierarchical Format

Source format: Nested structure with metadata
```
{
  'environment_name': 'CartPole',
  'episodes': [
    {
      'episode_id': 0,
      'trajectory': [...],
      'metadata': {...}
    },
    ...
  ]
}
```

Conversion steps:
1. Extract global metadata
2. Process each episode with its metadata
3. Merge environment-level and episode-level metadata
4. Transform trajectories to RLDS steps
5. Preserve all relevant metadata in episode dictionary

**Sources:** docs/tfds-add.md:3-71

## Validation and Testing

After conversion, validate your dataset:

1. **Load dataset**: Verify TFDS can load the data
2. **Check structure**: Ensure all required RLDS fields are present
3. **Verify types**: Confirm dtypes and shapes match expectations
4. **Test transformations**: Apply standard RLDS transformations
5. **Compute statistics**: Calculate episode lengths, reward distributions
6. **Visual inspection**: Plot observations/actions for sanity checking

Example validation:
```python
import tensorflow_datasets as tfds

# Load converted dataset
ds = tfds.load('my_converted_dataset', split='train')

# Check first episode
for episode in ds.take(1):
    print("Episode keys:", episode.keys())
    print("Step keys:", episode['steps'].element_spec.keys())
    
    # Verify required fields
    assert 'observation' in episode['steps'].element_spec
    assert 'action' in episode['steps'].element_spec
    assert 'reward' in episode['steps'].element_spec
    assert 'is_first' in episode['steps'].element_spec
    assert 'is_last' in episode['steps'].element_spec
```

**Sources:** docs/tfds-add.md:3-71, rlds/tfds/config_generator.py:25-29

---

# Page: Data Transformations

# Data Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformations.md](docs/transformations.md)
- [rlds/transformations/__init__.py](rlds/transformations/__init__.py)

</details>



## Purpose and Scope

This page provides an overview of the RLDS transformation system, which offers a comprehensive library of functions for processing, manipulating, and analyzing datasets of RL episodes and steps. The transformation system is designed to work efficiently with `tf.data.Dataset` pipelines and supports common RL data processing patterns.

This page covers the general architecture, design principles, and usage patterns of the transformation system. For detailed documentation of specific transformation categories, see:
- [Nested Operations](#5.1) - Processing hierarchical episode/step structures
- [Batching and Windowing](#5.2) - Creating transitions and trajectories
- [Dataset Operations](#5.3) - Concatenation, truncation, and shape utilities
- [Statistics and Analysis](#5.4) - Computing dataset statistics
- [Alignment Operations](#5.5) - Reordering data fields within steps

For practical examples demonstrating transformation usage in real RL workflows, see [Practical Examples](#8).

**Sources:** [rlds/transformations/__init__.py:1-48](), [docs/transformations.md:1-104]()

## Overview

The RLDS transformation system provides functions that operate on `tf.data.Dataset` objects containing episodes and steps. All transformations are designed to:

1. **Preserve RLDS structure conventions** - Maintain the Episode/Step data model
2. **Optimize performance** - Use TensorFlow best practices for data pipeline efficiency
3. **Compose naturally** - Allow chaining multiple transformations together
4. **Handle nested structures** - Work with both flat steps datasets and hierarchical episodes datasets

Transformations are pure functions that take datasets as input and return transformed datasets as output. They do not modify the input dataset in place.

**Sources:** [docs/transformations.md:1-14]()

## Transformation Module Architecture

The transformation system is organized into specialized modules, each handling a specific category of operations. All public functions are exported through `rlds.transformations`.

```mermaid
graph TB
    subgraph "rlds.transformations Package"
        Init["__init__.py<br/>Public API Exports"]
        
        NestedOps["nested_ops.py"]
        FlexBatch["flexible_batch.py"]
        ShapeOps["shape_ops.py"]
        DatasetConcat["dataset_concat.py"]
        DatasetStats["dataset_stats.py"]
        DatasetTrunc["dataset_truncate.py"]
        Alignment["alignment.py"]
        Pattern["pattern.py"]
    end
    
    subgraph "Nested Operations Module"
        MapNested["map_nested_steps()"]
        ApplyNested["apply_nested_steps()"]
        MapSteps["map_steps()"]
        EpisodeLen["episode_length()"]
        SumNested["sum_nested_steps()"]
        SumDataset["sum_dataset()"]
        FinalStep["final_step()"]
    end
    
    subgraph "Batching Module"
        Batch["batch()"]
        AutoTune["BATCH_AUTO_TUNE"]
    end
    
    subgraph "Shape Operations Module"
        ZerosSpec["zeros_from_spec()"]
        UniformSpec["uniform_from_spec()"]
        ZeroDataset["zero_dataset_like()"]
    end
    
    subgraph "Concatenation Module"
        Concat["concatenate()"]
        ConcatTerm["concat_if_terminal()"]
    end
    
    subgraph "Statistics Module"
        MeanStd["mean_and_std()"]
        SarMask["sar_fields_mask()"]
    end
    
    subgraph "Truncation Module"
        TruncCond["truncate_after_condition()"]
    end
    
    subgraph "Alignment Module"
        ShiftKeys["shift_keys()"]
        AddAlign["add_alignment_to_step()"]
        AlignType["AlignmentType"]
    end
    
    subgraph "Pattern Operations Module"
        PatternMap["pattern_map()"]
        PatternTrans["pattern_map_from_transform()"]
        StepSpec["step_spec()"]
    end
    
    NestedOps --> MapNested
    NestedOps --> ApplyNested
    NestedOps --> MapSteps
    NestedOps --> EpisodeLen
    NestedOps --> SumNested
    NestedOps --> SumDataset
    NestedOps --> FinalStep
    
    FlexBatch --> Batch
    FlexBatch --> AutoTune
    
    ShapeOps --> ZerosSpec
    ShapeOps --> UniformSpec
    ShapeOps --> ZeroDataset
    
    DatasetConcat --> Concat
    DatasetConcat --> ConcatTerm
    
    DatasetStats --> MeanStd
    DatasetStats --> SarMask
    
    DatasetTrunc --> TruncCond
    
    Alignment --> ShiftKeys
    Alignment --> AddAlign
    Alignment --> AlignType
    
    Pattern --> PatternMap
    Pattern --> PatternTrans
    Pattern --> StepSpec
    
    Init --> NestedOps
    Init --> FlexBatch
    Init --> ShapeOps
    Init --> DatasetConcat
    Init --> DatasetStats
    Init --> DatasetTrunc
    Init --> Alignment
    Init --> Pattern
```

**Transformation Module Organization**

| Module | Functions | Purpose |
|--------|-----------|---------|
| `nested_ops.py` | `map_nested_steps`, `apply_nested_steps`, `map_steps`, `episode_length`, `sum_nested_steps`, `sum_dataset`, `final_step` | Process hierarchical episode/step structures at different granularities |
| `flexible_batch.py` | `batch`, `BATCH_AUTO_TUNE` | Create batches with configurable window sizes and overlaps, with automatic performance tuning |
| `shape_ops.py` | `zeros_from_spec`, `uniform_from_spec`, `zero_dataset_like` | Initialize tensors and datasets with specific shapes and values |
| `dataset_concat.py` | `concatenate`, `concat_if_terminal` | Merge multiple datasets of steps, handling field mismatches |
| `dataset_stats.py` | `mean_and_std`, `sar_fields_mask` | Compute statistics across datasets for normalization and analysis |
| `dataset_truncate.py` | `truncate_after_condition` | Conditionally truncate datasets based on step properties |
| `alignment.py` | `shift_keys`, `add_alignment_to_step`, `AlignmentType` | Reorder fields within steps (e.g., SAR to RSA conversion) |
| `pattern.py` | `pattern_map`, `pattern_map_from_transform`, `step_spec` | Apply Reverb patterns to create complex transition structures |

**Sources:** [rlds/transformations/__init__.py:1-48](), [docs/transformations.md:1-104]()

## Data Flow and Transformation Types

Transformations operate on two primary dataset structures and can convert between them. Understanding these structures is essential for selecting the appropriate transformation.

```mermaid
graph LR
    subgraph "Input Dataset Types"
        Episodes["Episodes Dataset<br/>tf.data.Dataset[Episode]<br/>{steps: Dataset[Step], ...}"]
        Steps["Steps Dataset<br/>tf.data.Dataset[Step]<br/>{obs, action, reward, ...}"]
    end
    
    subgraph "Structure Transformations"
        Flatten["Not provided<br/>(use .flat_map())"]
        MapNested["map_nested_steps()<br/>Transform each step"]
        ApplyNested["apply_nested_steps()<br/>Transform steps dataset"]
        MapSteps["map_steps()<br/>Transform each step"]
        Batch["batch()<br/>Create windows"]
    end
    
    subgraph "Analysis Transformations"
        EpLen["episode_length()<br/>Count steps per episode"]
        SumNested["sum_nested_steps()<br/>Sum across episodes"]
        SumDataset["sum_dataset()<br/>Sum steps in episode"]
        FinalStep["final_step()<br/>Get last step"]
        Stats["mean_and_std()<br/>Compute statistics"]
    end
    
    subgraph "Modification Transformations"
        Concat["concatenate()<br/>Merge datasets"]
        ConcatTerm["concat_if_terminal()<br/>Conditional merge"]
        Trunc["truncate_after_condition()<br/>Cut at condition"]
        Shift["shift_keys()<br/>Reorder fields"]
        AddAlign["add_alignment_to_step()<br/>Add alignment label"]
    end
    
    subgraph "Pattern Transformations"
        PatMap["pattern_map()<br/>Apply Reverb pattern"]
        PatTrans["pattern_map_from_transform()<br/>Custom pattern"]
    end
    
    subgraph "Output Dataset Types"
        OutEpisodes["Episodes Dataset"]
        OutSteps["Steps Dataset"]
        OutTransitions["Transitions Dataset<br/>Batched steps"]
        OutMetrics["Scalar Metrics<br/>Statistics"]
    end
    
    Episodes --> MapNested
    Episodes --> ApplyNested
    Episodes --> EpLen
    Episodes --> SumNested
    Episodes --> Stats
    
    Steps --> MapSteps
    Steps --> Batch
    Steps --> SumDataset
    Steps --> FinalStep
    Steps --> Concat
    Steps --> ConcatTerm
    Steps --> Trunc
    Steps --> Shift
    Steps --> AddAlign
    
    Episodes --> Flatten
    Flatten --> Steps
    
    MapNested --> OutEpisodes
    ApplyNested --> OutEpisodes
    
    MapSteps --> OutSteps
    Concat --> OutSteps
    ConcatTerm --> OutSteps
    Trunc --> OutSteps
    Shift --> OutSteps
    AddAlign --> OutSteps
    
    Batch --> PatMap
    Batch --> PatTrans
    PatMap --> OutTransitions
    PatTrans --> OutTransitions
    
    EpLen --> OutMetrics
    SumNested --> OutMetrics
    SumDataset --> OutMetrics
    FinalStep --> OutMetrics
    Stats --> OutMetrics
```

**Transformation Categories by Data Flow**

| Category | Input | Output | Use Case |
|----------|-------|--------|----------|
| **Structure Transformations** | Episodes or Steps | Episodes or Steps (different structure) | Change dataset organization (flatten, batch, map) |
| **Analysis Transformations** | Episodes or Steps | Scalars or Metrics | Extract information without modifying data (length, sum, statistics) |
| **Modification Transformations** | Steps | Steps (modified) | Change step content or dataset structure (concat, truncate, shift) |
| **Pattern Transformations** | Batched Steps | Transitions/Trajectories | Create complex structures for RL algorithms (SARS', overlapping trajectories) |

**Sources:** [rlds/transformations/__init__.py:18-47](), [docs/transformations.md:16-95]()

## Working with Episodes vs Steps Datasets

The RLDS data model distinguishes between two dataset types, and transformations are designed to work with each appropriately.

### Episodes Dataset

An **Episodes Dataset** is a `tf.data.Dataset` where each element is an Episode dictionary containing:
- A nested `steps` field that is itself a `tf.data.Dataset` of Step dictionaries
- Optional episode-level metadata (e.g., `episode_id`, `agent_id`)

**Transformations for Episodes Datasets:**
- `map_nested_steps()` - Apply a function to each individual step across all episodes
- `apply_nested_steps()` - Apply a function to the entire steps dataset within each episode
- `episode_length()` - Compute the number of steps in each episode
- `sum_nested_steps()` - Sum values across all steps in all episodes
- `mean_and_std()` - Compute statistics across all episodes

### Steps Dataset

A **Steps Dataset** is a flat `tf.data.Dataset` where each element is a Step dictionary containing:
- Standard RL fields: `observation`, `action`, `reward`, `is_terminal`, `is_first`, etc.
- No nested structure

**Transformations for Steps Datasets:**
- `map_steps()` - Apply a function to each step
- `batch()` - Create windows/batches of consecutive steps
- `concatenate()` - Merge two steps datasets
- `concat_if_terminal()` - Conditionally merge based on terminal state
- `truncate_after_condition()` - Cut dataset after a condition is met
- `shift_keys()` - Reorder fields (e.g., SAR to RSA)
- `sum_dataset()` - Sum values across steps in a single episode
- `final_step()` - Extract the last step

To convert from Episodes to Steps, use TensorFlow's `flat_map()`:
```python
steps_dataset = episodes_dataset.flat_map(lambda episode: episode['steps'])
```

**Sources:** [rlds/transformations/__init__.py:33-39](), [docs/transformations.md:33-59]()

## Transformation Composition Patterns

Transformations are designed to compose naturally, enabling complex data processing pipelines. Here are common composition patterns used in RL workflows.

```mermaid
graph TB
    subgraph "Pattern 1: Episode-to-Transition Pipeline"
        E1["Episodes Dataset<br/>from TFDS"]
        F1["Flatten to Steps<br/>.flat_map()"]
        B1["Batch Steps<br/>batch(size=2)"]
        P1["Apply Pattern<br/>pattern_map()"]
        T1["Transitions Dataset<br/>{s, a, r, s', d}"]
        
        E1 --> F1
        F1 --> B1
        B1 --> P1
        P1 --> T1
    end
    
    subgraph "Pattern 2: Normalization Pipeline"
        E2["Episodes Dataset"]
        S2["Compute Statistics<br/>mean_and_std()"]
        M2["Apply Normalization<br/>map_nested_steps()"]
        E2_out["Normalized Episodes"]
        
        E2 --> S2
        E2 --> M2
        S2 -.->|"statistics"| M2
        M2 --> E2_out
    end
    
    subgraph "Pattern 3: Absorbing State Pipeline"
        E3["Episodes Dataset"]
        F3["Flatten to Steps<br/>.flat_map()"]
        A3["Create Absorbing Step<br/>zeros_from_spec()"]
        C3["Add if Terminal<br/>concat_if_terminal()"]
        S3["Modified Steps"]
        
        E3 --> F3
        F3 --> C3
        A3 -.->|"absorbing step"| C3
        C3 --> S3
    end
    
    subgraph "Pattern 4: Alignment Change Pipeline"
        Eps["Episodes Dataset<br/>(SAR aligned)"]
        MapN["map_nested_steps()<br/>shift_keys(+1)"]
        Apply["apply_nested_steps()<br/>add_alignment_to_step()"]
        Out["Episodes Dataset<br/>(RSA aligned, labeled)"]
        
        Eps --> MapN
        MapN --> Apply
        Apply --> Out
    end
```

**Common Composition Patterns**

| Pattern | Steps | Use Case |
|---------|-------|----------|
| **Episode to Transitions** | 1. Flatten episodes to steps<br/>2. Batch steps with overlap<br/>3. Apply Reverb pattern | Create (s, a, r, s', done) tuples for offline RL |
| **Normalization** | 1. Compute mean/std across dataset<br/>2. Apply normalization to each step | Normalize observations/actions for training |
| **Absorbing States** | 1. Flatten episodes to steps<br/>2. Create zero-initialized absorbing step<br/>3. Conditionally append after terminal steps | Add absorbing states for learning from demonstrations |
| **Alignment Change** | 1. Shift keys within each step<br/>2. Add alignment label to steps | Convert between SAR and RSA alignments |
| **Episode Filtering** | 1. Compute episode metric (e.g., return)<br/>2. Filter episodes based on metric<br/>3. Process filtered dataset | Select high-performing episodes for training |

**Sources:** [docs/transformations.md:16-95]()

## Performance Considerations

The RLDS transformation system is designed with performance in mind, following TensorFlow data pipeline best practices.

### Automatic Performance Tuning

The `batch()` function supports automatic batch size tuning using the `BATCH_AUTO_TUNE` constant:

```python
import rlds

# Automatically determine optimal batch size
batched_dataset = rlds.transformations.batch(
    steps_dataset, 
    size=rlds.transformations.BATCH_AUTO_TUNE
)
```

This uses `tf.data.AUTOTUNE` internally to optimize throughput based on available system resources.

### Transformation Ordering

For optimal performance, order transformations to:

1. **Filter early** - Remove unwanted data before expensive operations
2. **Map before batch** - Element-wise transformations are more efficient before batching
3. **Batch before heavy computation** - Vectorized operations are faster on batches
4. **Use nested operations appropriately** - `map_nested_steps()` is optimized for hierarchical structures

### Nested Dataset Operations

When working with episodes datasets, prefer:
- `map_nested_steps()` for per-step transformations (automatically parallelized)
- `apply_nested_steps()` for dataset-level transformations (e.g., shuffling, batching)

Both functions are optimized to maintain efficient pipeline execution.

**Sources:** [rlds/transformations/__init__.py:30-31](), [docs/transformations.md:1-6]()

## Integration with RLDS Data Model

All transformations respect the RLDS data model conventions defined in `rlds.rlds_types` (see [Data Structures](#3.1)):

| Convention | How Transformations Respect It |
|------------|--------------------------------|
| **Episode Structure** | `map_nested_steps()` and `apply_nested_steps()` preserve episode boundaries and metadata |
| **Step Fields** | `concatenate()` handles field mismatches by zero-initializing missing fields |
| **Terminal States** | `concat_if_terminal()` checks `is_terminal` to decide whether to append data |
| **First States** | Pattern operations use `is_first` to correctly structure transitions |
| **Discount** | Transformations preserve `discount` field for proper return computation |

### Field Handling in Transformations

Different transformations handle dataset fields differently:

- **Preserve all fields**: `map_steps()`, `map_nested_steps()`, `shift_keys()`
- **Add fields**: `add_alignment_to_step()` adds alignment label
- **Subset fields**: `mean_and_std()` operates only on specified fields
- **Zero-initialize missing**: `concatenate()` adds missing fields with zeros
- **Create new structure**: `pattern_map()` reorganizes fields into transitions

**Sources:** [rlds/transformations/__init__.py:18-47](), [docs/transformations.md:60-95]()

## Usage Examples

### Basic Step Transformation

Transform each step in a flat steps dataset:

```python
import rlds

# Apply a transformation to each step
def add_next_observation(step):
  # User-defined transformation
  step['next_obs'] = compute_next(step)
  return step

transformed_steps = rlds.transformations.map_steps(
    steps_dataset, 
    add_next_observation
)
```

### Nested Episode Transformation

Transform steps within each episode:

```python
# Apply transformation to each step across all episodes
def normalize_observation(step):
  step['observation'] = (step['observation'] - mean) / std
  return step

normalized_episodes = rlds.transformations.map_nested_steps(
    episodes_dataset,
    normalize_observation
)
```

### Computing Episode Statistics

Calculate accumulated reward for each episode:

```python
# Sum rewards across each episode
episode_returns = episodes_dataset.map(
    lambda episode: rlds.transformations.sum_dataset(
        episode['steps'], 
        lambda step: step['reward']
    )
)
```

### Creating Transitions

Convert episodes to (s, a, r, s', done) transitions:

```python
# Flatten episodes to steps
steps = episodes_dataset.flat_map(lambda ep: ep['steps'])

# Batch consecutive steps with overlap
batched = rlds.transformations.batch(steps, size=2, shift=1)

# Apply pattern to create transitions
transitions = rlds.transformations.pattern_map(
    batched,
    pattern=['observation', 'action', 'reward', 
             'observation', 'is_terminal']
)
```

**Sources:** [docs/transformations.md:16-95]()

## Related Pages

For detailed documentation on specific transformation categories:
- [Nested Operations](#5.1) - Full documentation of `map_nested_steps`, `apply_nested_steps`, etc.
- [Batching and Windowing](#5.2) - Detailed batching options and transition creation
- [Dataset Operations](#5.3) - Concatenation, truncation, and shape utilities
- [Statistics and Analysis](#5.4) - Computing means, standard deviations, and masks
- [Alignment Operations](#5.5) - SAR/RSA conversion and alignment labeling

For practical examples in real RL workflows:
- [Learning from Demonstrations](#8.1) - Using transformations for LfD pipelines
- [Offline Reinforcement Learning](#8.2) - Transformations for offline RL setup

For understanding the underlying data structures:
- [Data Structures](#3.1) - Episode and Step definitions
- [Metadata Standards](#3.2) - Standard metadata fields used by transformations

**Sources:** [rlds/transformations/__init__.py:1-48](), [docs/transformations.md:1-104]()

---

# Page: Nested Operations

# Nested Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformations.md](docs/transformations.md)
- [rlds/transformations/nested_ops.py](rlds/transformations/nested_ops.py)
- [rlds/transformations/nested_ops_test.py](rlds/transformations/nested_ops_test.py)

</details>



## Purpose and Scope

This document describes operations for processing hierarchical episode/step structures in RLDS datasets. These operations enable efficient transformations and aggregations across nested datasets where episodes contain datasets of steps.

For batching and windowing operations to create transitions or trajectories, see [Batching and Windowing](#5.2). For dataset concatenation and truncation, see [Dataset Operations](#5.3). For computing statistics across datasets, see [Statistics and Analysis](#5.4).

**Sources:** [docs/transformations.md:33-59](), [rlds/transformations/nested_ops.py:16-16]()

---

## Dataset Structure Overview

RLDS supports two primary dataset formats that nested operations manipulate:

| Dataset Type | Structure | Description |
|-------------|-----------|-------------|
| **Episodes Dataset** | `tf.data.Dataset` of `Episode` | Hierarchical structure where each element is an episode containing a `STEPS` field that holds a nested `tf.data.Dataset` of steps |
| **Steps Dataset** | `tf.data.Dataset` of `Step` | Flat structure where each element is a single step (observation, action, reward, etc.) |

An `Episode` is a dictionary with at minimum the `rlds_types.STEPS` key, and may include additional metadata fields. The `STEPS` value is itself a `tf.data.Dataset` of step dictionaries.

**Sources:** [rlds/transformations/nested_ops.py:26-28](), [rlds_types.py (referenced)]()

```mermaid
graph TB
    subgraph "Episodes Dataset Structure"
        EpDS["tf.data.Dataset"]
        Ep1["Episode 1<br/>(dict)"]
        Ep2["Episode 2<br/>(dict)"]
        EpN["Episode N<br/>(dict)"]
        
        EpDS --> Ep1
        EpDS --> Ep2
        EpDS --> EpN
        
        Steps1["STEPS:<br/>tf.data.Dataset"]
        Meta1["Metadata:<br/>episode_id, etc."]
        Ep1 --> Steps1
        Ep1 --> Meta1
        
        S1_1["Step 1"]
        S1_2["Step 2"]
        S1_M["Step M"]
        Steps1 --> S1_1
        Steps1 --> S1_2
        Steps1 --> S1_M
    end
    
    subgraph "Steps Dataset Structure"
        StepsDS["tf.data.Dataset"]
        Step1["Step 1<br/>(observation, action, reward)"]
        Step2["Step 2"]
        StepK["Step K"]
        
        StepsDS --> Step1
        StepsDS --> Step2
        StepsDS --> StepK
    end
```

**Sources:** [rlds/transformations/nested_ops.py:26-62]()

---

## Operation Hierarchy

Nested operations work at three distinct levels of granularity:

```mermaid
graph LR
    subgraph "Transformation Levels"
        L1["Level 1:<br/>map_nested_steps"]
        L2["Level 2:<br/>apply_nested_steps"]
        L3["Level 3:<br/>map_steps"]
    end
    
    subgraph "Data Structures"
        EpisodesDS["Episodes Dataset<br/>(hierarchical)"]
        EpisodeStepsDS["Episode's Steps Dataset<br/>(per episode)"]
        IndividualStep["Individual Step<br/>(single element)"]
    end
    
    subgraph "Transform Functions"
        TransStep["transform_step:<br/>Step → Any"]
        TransDS["transform_step_dataset:<br/>Dataset → Any"]
    end
    
    L1 --> |"applies to each step"| IndividualStep
    L1 --> |"across all episodes"| EpisodesDS
    L1 --> |"uses"| TransStep
    
    L2 --> |"applies to dataset"| EpisodeStepsDS
    L2 --> |"per episode"| EpisodesDS
    L2 --> |"uses"| TransDS
    
    L3 --> |"applies to each"| IndividualStep
    L3 --> |"in flat dataset"| EpisodeStepsDS
    L3 --> |"uses"| TransStep
```

**Sources:** [rlds/transformations/nested_ops.py:65-169](), [docs/transformations.md:48-58]()

---

## Element-wise Transformation Operations

### map_nested_steps

Applies a per-step transformation function to all steps across all episodes in an episodes dataset.

**Function Signature:** [rlds/transformations/nested_ops.py:65-91]()

```python
def map_nested_steps(
    episodes_dataset: tf.data.Dataset,
    transform_step: Callable[[rlds_types.Step], Any],
    optimization_batch_size: int = flexible_batch.BATCH_AUTO_TUNE
) -> tf.data.Dataset
```

**Parameters:**
- `episodes_dataset`: Dataset of episodes (hierarchical structure)
- `transform_step`: Function that transforms a single step. The return type need not be a step.
- `optimization_batch_size`: Number of steps to process in a single batch. Default `BATCH_AUTO_TUNE` enables automatic tuning.

**Behavior:**
1. Iterates through each episode in the dataset
2. For each episode, applies `transform_step` to every step in the episode's `STEPS` dataset
3. Preserves episode metadata fields
4. Returns a new episodes dataset with transformed steps

**Internal Implementation:** [rlds/transformations/nested_ops.py:30-62]()

The function uses `_map_episode` internally, which:
- Extracts episode metadata using `_get_episode_metadata` [rlds/transformations/nested_ops.py:26-27]()
- When `optimization_batch_size > 1`, batches steps and uses `tf.vectorized_map` for parallel processing [rlds/transformations/nested_ops.py:52-54]()
- Otherwise applies `transform_step` via standard `dataset.map` [rlds/transformations/nested_ops.py:56]()
- Rebuilds the episode with transformed steps using `rlds_types.build_episode` [rlds/transformations/nested_ops.py:61-62]()

**Example Use Case:**
Normalizing observations across all episodes by applying a normalization transform to each step.

**Sources:** [rlds/transformations/nested_ops.py:65-91](), [rlds/transformations/nested_ops_test.py:103-131](), [docs/transformations.md:48-50]()

---

### map_steps

Applies a per-step transformation function to all steps in a flat steps dataset.

**Function Signature:** [rlds/transformations/nested_ops.py:95-124]()

```python
def map_steps(
    steps_dataset: tf.data.Dataset,
    transform_step: Callable[[rlds_types.Step], Any],
    optimization_batch_size: int = flexible_batch.BATCH_AUTO_TUNE
) -> tf.data.Dataset
```

**Parameters:**
- `steps_dataset`: Flat dataset of steps (not hierarchical)
- `transform_step`: Function that transforms a single step
- `optimization_batch_size`: Number of steps to process in a single batch

**Behavior:**
Similar to `map_nested_steps` but operates on a flat steps dataset rather than a hierarchical episodes dataset. This is useful when working with already-flattened data or when processing steps independently of episode boundaries.

**Implementation Details:** [rlds/transformations/nested_ops.py:116-124]()
- Uses `tf.vectorized_map` with batching when `optimization_batch_size > 1` for performance
- Direct `dataset.map` for single-element processing

**Difference from map_nested_steps:**

| Aspect | `map_nested_steps` | `map_steps` |
|--------|-------------------|------------|
| Input structure | Episodes dataset (hierarchical) | Steps dataset (flat) |
| Preserves episodes | Yes | N/A (no episodes) |
| Episode metadata | Preserved | N/A |
| Use case | Transform steps while maintaining episode structure | Transform steps without episode context |

**Sources:** [rlds/transformations/nested_ops.py:95-124](), [rlds/transformations/nested_ops_test.py:134-162](), [docs/transformations.md:56-58]()

---

## Dataset-level Transformation Operations

### apply_nested_steps

Applies a transformation function to the entire steps dataset of each episode. Unlike `map_nested_steps`, which operates on individual steps, this operates on the complete dataset of steps as a unit.

**Function Signature:** [rlds/transformations/nested_ops.py:153-169]()

```python
def apply_nested_steps(
    episodes_dataset: tf.data.Dataset,
    transform_step_dataset: Callable[[tf.data.Dataset], Any]
) -> tf.data.Dataset
```

**Parameters:**
- `episodes_dataset`: Dataset of episodes
- `transform_step_dataset`: Function that takes a dataset of steps and returns a transformed dataset

**Behavior:**
1. For each episode, extracts the `STEPS` dataset
2. Applies `transform_step_dataset` to the entire steps dataset using `dataset.apply()` [rlds/transformations/nested_ops.py:144]()
3. Reconstructs the episode with the transformed steps dataset
4. Preserves episode metadata

**Internal Implementation:** [rlds/transformations/nested_ops.py:127-150]()

The `_apply_episode` helper function handles the transformation for a single episode, either in-place or creating a new episode dictionary depending on the `in_place` parameter.

**Example Use Case:**
Truncating each episode to a fixed length:

```python
def truncate_to_length(steps_ds):
    return steps_ds.take(100)

truncated_episodes = apply_nested_steps(episodes_dataset, truncate_to_length)
```

**Sources:** [rlds/transformations/nested_ops.py:127-169](), [rlds/transformations/nested_ops_test.py:164-173](), [docs/transformations.md:52-54]()

---

## Aggregation Operations

### sum_dataset

Accumulates values across all steps in a steps dataset.

**Function Signature:** [rlds/transformations/nested_ops.py:172-211]()

```python
def sum_dataset(
    steps_dataset: tf.data.Dataset,
    data_to_sum: Callable[[rlds_types.Step], Any],
    optimization_batch_size: int = flexible_batch.BATCH_AUTO_TUNE
) -> Any
```

**Parameters:**
- `steps_dataset`: Dataset of steps to accumulate over
- `data_to_sum`: Function extracting values from each step to accumulate. Must return values with dtypes supporting `tf.add`.
- `optimization_batch_size`: Batch size for processing

**Return Value:**
Aggregated structure matching the output of `data_to_sum`, with all values accumulated via addition.

**Implementation:** [rlds/transformations/nested_ops.py:191-211]()

1. Defines `sum_batched_steps` to sum along batch dimension [rlds/transformations/nested_ops.py:191-192]()
2. Uses `tf.vectorized_map` to apply `data_to_sum` to batched steps [rlds/transformations/nested_ops.py:196]()
3. Creates zero-initialized accumulator using `shape_ops.zeros_from_spec` [rlds/transformations/nested_ops.py:207]()
4. Uses `dataset.reduce()` to accumulate values [rlds/transformations/nested_ops.py:209-211]()

**Example Use Case:**
Computing total reward for an episode:

```python
total_reward = sum_dataset(
    episode[rlds_types.STEPS],
    lambda step: step[rlds_types.REWARD]
)
```

**Sources:** [rlds/transformations/nested_ops.py:172-211](), [rlds/transformations/nested_ops_test.py:196-219](), [docs/transformations.md:38-40]()

---

### sum_nested_steps

Accumulates values across all steps in all episodes of an episodes dataset.

**Function Signature:** [rlds/transformations/nested_ops.py:215-233]()

```python
def sum_nested_steps(
    episodes_dataset: tf.data.Dataset,
    data_to_sum: Callable[[rlds_types.Step], Any],
    optimization_batch_size: int = flexible_batch.BATCH_AUTO_TUNE
) -> Any
```

**Parameters:**
- `episodes_dataset`: Dataset of episodes
- `data_to_sum`: Function extracting values from each step
- `optimization_batch_size`: Batch size for processing

**Implementation:** [rlds/transformations/nested_ops.py:232-233]()

Simply flattens the episodes dataset into a steps dataset using `flat_map`, then delegates to `sum_dataset`:

```python
steps = episodes_dataset.flat_map(lambda x: x[rlds_types.STEPS])
return sum_dataset(steps, data_to_sum, optimization_batch_size)
```

**Example Use Case:**
Computing total reward across all episodes in a dataset:

```python
total_reward_all_episodes = sum_nested_steps(
    episodes_dataset,
    lambda step: step[rlds_types.REWARD]
)
```

**Sources:** [rlds/transformations/nested_ops.py:215-233](), [rlds/transformations/nested_ops_test.py:176-193](), [docs/transformations.md:42-43]()

---

### final_step

Returns the last step from a steps dataset.

**Function Signature:** [rlds/transformations/nested_ops.py:236-252]()

```python
@tf.function
def final_step(steps_dataset: tf.data.Dataset) -> Any
```

**Parameter:**
- `steps_dataset`: Dataset of steps (must contain at least one element)

**Return Value:**
The last step in the dataset.

**Implementation:** [rlds/transformations/nested_ops.py:248-252]()

Uses two strategies depending on whether cardinality is known:

1. **Known cardinality:** Uses `skip()` to efficiently jump to the last element [rlds/transformations/nested_ops.py:250]()
2. **Unknown cardinality:** Uses `reduce()` to iterate through all elements, keeping the last one [rlds/transformations/nested_ops.py:251-252]()

The function is decorated with `@tf.function` for graph optimization.

**Sources:** [rlds/transformations/nested_ops.py:236-252](), [rlds/transformations/nested_ops_test.py:221-225](), [docs/transformations.md:45-46]()

---

### episode_length

Computes the number of steps in a steps dataset.

**Function Signature:** [rlds/transformations/nested_ops.py:255-280]()

```python
def episode_length(
    steps_dataset: tf.data.Dataset,
    optimization_batch_size: int = flexible_batch.BATCH_AUTO_TUNE
) -> int
```

**Parameters:**
- `steps_dataset`: Dataset of steps
- `optimization_batch_size`: Batch size for counting when cardinality is unknown

**Return Value:**
Integer count of steps in the dataset.

**Implementation Strategy:** [rlds/transformations/nested_ops.py:268-280]()

Uses three strategies based on available information:

1. **Known cardinality:** Returns `dataset.cardinality()` directly [rlds/transformations/nested_ops.py:269-270]()
2. **Auto-tuned batch size:** Computes optimal batch size based on step size [rlds/transformations/nested_ops.py:272-274]()
3. **Unbatched counting:** Uses `reduce()` to count elements one by one [rlds/transformations/nested_ops.py:277]()
4. **Batched counting:** Batches steps and counts batch sizes [rlds/transformations/nested_ops.py:279-280]()

**Sources:** [rlds/transformations/nested_ops.py:255-280](), [rlds/transformations/nested_ops_test.py:227-234](), [docs/transformations.md:35-36]()

---

## Performance Optimization

All transformation and aggregation operations support an `optimization_batch_size` parameter that controls internal batching for improved performance.

### Batch Size Options

| Value | Behavior |
|-------|----------|
| `flexible_batch.BATCH_AUTO_TUNE` | Automatically computes optimal batch size based on element size (default) |
| `> 1` | Uses specified batch size for internal processing |
| `1` | Processes elements individually without batching |

### How Auto-Tuning Works

[rlds/transformations/nested_ops.py:83-84](), [rlds/transformations/nested_ops.py:113-114]()

1. Calls `flexible_batch.get_batch_size(dataset, optimization_batch_size)` 
2. If `BATCH_AUTO_TUNE` specified, computes batch size as: `DEFAULT_BATCH_SIZE_IN_BYTES / element_size`
3. Uses `shape_ops.size_from_spec()` to estimate element size

### Vectorized Processing

When `optimization_batch_size > 1`, operations use `tf.vectorized_map` for parallel processing:

[rlds/transformations/nested_ops.py:49-54](), [rlds/transformations/nested_ops.py:116-121]()

```python
def vectorized_transform(steps):
    return tf.vectorized_map(transform_step, steps)

if optimization_batch_size > 1:
    steps = steps_dataset.batch(optimization_batch_size).map(
        vectorized_transform).unbatch()
```

This pattern:
1. Batches steps into groups
2. Applies transformation to all steps in batch in parallel using `tf.vectorized_map`
3. Unbatches results back to individual steps

**Sources:** [rlds/transformations/nested_ops.py:52-54,116-121](), [rlds/transformations/flexible_batch.py (referenced)]()

---

## Operation Flow Diagram

```mermaid
graph TB
    subgraph "Input Datasets"
        EpisodesDS["Episodes Dataset<br/>(tf.data.Dataset)"]
        StepsDS["Steps Dataset<br/>(tf.data.Dataset)"]
    end
    
    subgraph "Transformation Operations"
        MapNested["map_nested_steps<br/>(episodes → episodes)"]
        MapSteps["map_steps<br/>(steps → steps)"]
        ApplyNested["apply_nested_steps<br/>(episodes → episodes)"]
    end
    
    subgraph "Aggregation Operations"
        SumNested["sum_nested_steps<br/>(episodes → scalar)"]
        SumDS["sum_dataset<br/>(steps → scalar)"]
        FinalStep["final_step<br/>(steps → step)"]
        EpLength["episode_length<br/>(steps → int)"]
    end
    
    subgraph "Transform Functions"
        TransStep["transform_step:<br/>Callable[[Step], Any]"]
        TransDS["transform_step_dataset:<br/>Callable[[Dataset], Any]"]
        DataToSum["data_to_sum:<br/>Callable[[Step], Any]"]
    end
    
    EpisodesDS --> MapNested
    EpisodesDS --> ApplyNested
    EpisodesDS --> SumNested
    
    StepsDS --> MapSteps
    StepsDS --> SumDS
    StepsDS --> FinalStep
    StepsDS --> EpLength
    
    TransStep -.-> |"used by"| MapNested
    TransStep -.-> |"used by"| MapSteps
    TransDS -.-> |"used by"| ApplyNested
    DataToSum -.-> |"used by"| SumNested
    DataToSum -.-> |"used by"| SumDS
    
    SumNested --> |"internally uses"| SumDS
    MapNested --> |"internally uses"| MapSteps
```

**Sources:** [rlds/transformations/nested_ops.py:1-280](), [docs/transformations.md:33-59]()

---

## Usage Examples

### Normalizing Observations Across Episodes

[rlds/transformations/nested_ops_test.py:103-131]()

```python
# Compute normalization parameters (mean and std)
mean = {...}  # precomputed mean
std = {...}   # precomputed std

shift = tf.nest.map_structure(lambda x: -x, mean)
scale = tf.nest.map_structure(lambda x: 1.0 / x, std)

def normalize_step(step):
    step[rlds_types.OBSERVATION] = tf.nest.map_structure(
        lambda obs, shift, scale: (obs + shift) * scale,
        step[rlds_types.OBSERVATION], shift, scale
    )
    return step

# Apply to all episodes
normalized_episodes = nested_ops.map_nested_steps(
    episodes_dataset,
    normalize_step,
    optimization_batch_size=flexible_batch.BATCH_AUTO_TUNE
)
```

### Computing Total Reward Per Episode

[rlds/transformations/nested_ops_test.py:196-219]()

```python
def get_reward(step):
    return step[rlds_types.REWARD]

# For a single episode's steps
episode_reward = nested_ops.sum_dataset(
    episode[rlds_types.STEPS],
    get_reward
)

# For all episodes in dataset
total_reward = nested_ops.sum_nested_steps(
    episodes_dataset,
    get_reward
)
```

### Truncating Episodes to Fixed Length

[rlds/transformations/nested_ops_test.py:164-173]()

```python
def truncate_episode(steps):
    return steps.take(100)  # Keep first 100 steps

truncated_episodes = nested_ops.apply_nested_steps(
    episodes_dataset,
    truncate_episode
)
```

**Sources:** [rlds/transformations/nested_ops_test.py:79-234]()

---

## Implementation Dependencies

```mermaid
graph TB
    NestedOps["nested_ops.py"]
    RLDSTypes["rlds_types.py"]
    FlexBatch["flexible_batch.py"]
    ShapeOps["shape_ops.py"]
    TF["tensorflow"]
    
    NestedOps --> |"imports"| RLDSTypes
    NestedOps --> |"imports"| FlexBatch
    NestedOps --> |"imports"| ShapeOps
    NestedOps --> |"uses"| TF
    
    FlexBatch --> |"provides"| GetBatchSize["get_batch_size()<br/>BATCH_AUTO_TUNE"]
    ShapeOps --> |"provides"| ZerosSpec["zeros_from_spec()<br/>size_from_spec()"]
    RLDSTypes --> |"provides"| DataTypes["Episode, Step<br/>STEPS, OBSERVATION, etc."]
    
    NestedOps --> |"uses"| GetBatchSize
    NestedOps --> |"uses"| ZerosSpec
    NestedOps --> |"uses"| DataTypes
```

**Sources:** [rlds/transformations/nested_ops.py:18-23]()

---

# Page: Batching and Windowing

# Batching and Windowing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformations.md](docs/transformations.md)
- [rlds/transformations/flexible_batch.py](rlds/transformations/flexible_batch.py)
- [rlds/transformations/flexible_batch_test.py](rlds/transformations/flexible_batch_test.py)

</details>



This page documents the batching and windowing functionality provided by the `rlds.transformations.flexible_batch` module. This module enables efficient batching of RLDS datasets with support for sliding windows, which is essential for creating transitions, trajectories, and other temporal structures commonly used in reinforcement learning.

For general dataset operations like concatenation and truncation, see [Dataset Operations](#5.3). For pattern-based transition construction using Reverb, see [Reverb Patterns](#7.1).

## Purpose and Scope

The batching and windowing system serves two primary purposes:

1. **Performance Optimization**: Automatically compute optimal batch sizes for efficient dataset processing, targeting a balance between batching overhead and per-element computation cost.

2. **Temporal Structure Creation**: Generate overlapping or non-overlapping windows over step sequences to create transitions (pairs of consecutive steps), trajectories (sequences of N steps), or other temporal patterns required by RL algorithms.

Sources: [rlds/transformations/flexible_batch.py:1-43]()

## Core Concepts

### Batching Parameters

The `batch()` function accepts four key parameters that control window behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `size` | `int` | `BATCH_AUTO_TUNE` (-1) | Number of elements per batch/window |
| `shift` | `int` | `size` | Step increment to start the next window |
| `stride` | `int` | 1 | Element increment within each window |
| `drop_remainder` | `bool` | `False` | Whether to drop final incomplete windows |

**Windowing Behavior Diagram**

```mermaid
graph TB
    subgraph "Input Dataset"
        E1["Element 1"]
        E2["Element 2"]
        E3["Element 3"]
        E4["Element 4"]
        E5["Element 5"]
        E6["Element 6"]
    end
    
    subgraph "size=3, shift=1, stride=1"
        W1["Window 1: [1,2,3]"]
        W2["Window 2: [2,3,4]"]
        W3["Window 3: [3,4,5]"]
        W4["Window 4: [4,5,6]"]
    end
    
    subgraph "size=3, shift=2, stride=1"
        V1["Window 1: [1,2,3]"]
        V2["Window 2: [3,4,5]"]
    end
    
    subgraph "size=3, shift=1, stride=2"
        U1["Window 1: [1,3,5]"]
        U2["Window 2: [2,4,6]"]
    end
    
    E1 --> W1
    E2 --> W1
    E2 --> W2
    E3 --> W1
    E3 --> W2
    E3 --> W3
    
    E1 --> V1
    E3 --> V1
    E3 --> V2
    
    E1 --> U1
    E2 --> U2
```

Sources: [rlds/transformations/flexible_batch.py:187-221](), [docs/transformations.md:16-23]()

### Window Semantics

The relationship between parameters determines the windowing behavior:

- **Standard Batching** (`shift=size`, `stride=1`): Non-overlapping consecutive elements
  - Example: `[1,2,3,4]` → `[1,2], [3,4]`
  
- **Sliding Window** (`shift=1`, `stride=1`): Maximum overlap, useful for transitions
  - Example: `[1,2,3,4]` → `[1,2], [2,3], [3,4]`
  
- **Strided Sampling** (`stride>1`): Skip elements within windows
  - Example with `stride=2`: `[1,2,3,4,5,6]` → `[1,3,5], [2,4,6]`

Sources: [rlds/transformations/flexible_batch.py:213-221]()

## Automatic Batch Size Selection

### Auto-Tuning Mechanism

When `size=BATCH_AUTO_TUNE` (the default value of `-1`), the system automatically computes an optimal batch size based on step size:

```mermaid
graph LR
    Input["Dataset with element_spec"]
    GetSpec["Extract spec<br/>(steps or episodes)"]
    CalcSize["shape_ops.size_from_spec()"]
    Target["DEFAULT_BATCH_SIZE_IN_BYTES<br/>(200,000 bytes)"]
    Compute["batch_size = max(1, target / step_size)"]
    Output["Optimized batch size"]
    
    Input --> GetSpec
    GetSpec --> CalcSize
    CalcSize --> Compute
    Target --> Compute
    Compute --> Output
```

The auto-tuning algorithm:

1. Determines if the dataset contains episodes or steps by checking for `rlds_types.STEPS` in the element spec
2. Extracts the step specification
3. Computes step size in bytes using `shape_ops.size_from_spec()`
4. Divides `DEFAULT_BATCH_SIZE_IN_BYTES` by step size to get batch size
5. Returns at least 1 to avoid empty batches

Sources: [rlds/transformations/flexible_batch.py:33-63]()

### Target Batch Size Configuration

The target batch size is set to 200,000 bytes, chosen experimentally to balance:

- **Batching overhead**: Cost of creating and managing batches
- **Map/reduce call cost**: Efficiency gains from vectorized operations

This constant is defined in `DEFAULT_BATCH_SIZE_IN_BYTES` and can be used as a reference for understanding the system's performance characteristics.

Sources: [rlds/transformations/flexible_batch.py:38-41]()

## Core API

### Main Batching Function

**Function: `batch()`**

The primary interface for batching and windowing operations.

**Signature:**
```
batch(
    dataset: tf.data.Dataset,
    size: int = BATCH_AUTO_TUNE,
    shift: Optional[int] = None,
    stride: int = 1,
    drop_remainder: bool = False
) -> tf.data.Dataset
```

**Implementation Flow:**

```mermaid
graph TB
    Start["batch() called"]
    AutoSize{"size == BATCH_AUTO_TUNE?"}
    GetSize["get_batch_size()"]
    SetShift{"shift specified?"}
    DefaultShift["shift = size"]
    CheckSimple{"shift==size AND stride==1?"}
    SimpleBatch["dataset.batch()"]
    TrySlide["Try _sliding_window_batch()"]
    Fallback{"TypeError?"}
    FallbackWindow["Use dataset.window()"]
    FlatMap["flat_map with batch conversion"]
    Return["Return batched dataset"]
    
    Start --> AutoSize
    AutoSize -->|Yes| GetSize
    AutoSize -->|No| SetShift
    GetSize --> SetShift
    SetShift -->|No| DefaultShift
    SetShift -->|Yes| CheckSimple
    DefaultShift --> CheckSimple
    CheckSimple -->|Yes| SimpleBatch
    CheckSimple -->|No| TrySlide
    SimpleBatch --> Return
    TrySlide --> Fallback
    Fallback -->|Yes| FallbackWindow
    Fallback -->|No| Return
    FallbackWindow --> FlatMap
    FlatMap --> Return
```

**Behavior:**

- If `shift=size` and `stride=1`, delegates to `tf.data.Dataset.batch()` for optimal performance
- Otherwise, uses sliding window implementation via `_sliding_window_batch()`
- Falls back to `dataset.window()` with manual batching for older TensorFlow versions

Sources: [rlds/transformations/flexible_batch.py:187-244]()

### Implementation Components

**Class: `_SlideDataset`**

Internal TensorFlow dataset operation that implements sliding window functionality using low-level TF ops.

Key characteristics:
- Extends `dataset_ops.UnaryDataset` from TensorFlow internals
- Uses `ged_ops.sliding_window_dataset` operation
- Handles element spec batching to reflect windowed structure
- Preserves nested structure of input elements

Sources: [rlds/transformations/flexible_batch.py:106-136]()

**Function: `_sliding_window_batch()`**

Factory function that creates a dataset transformation for sliding windows.

Returns a transformation function compatible with `tf.data.Dataset.apply()` that wraps the `_SlideDataset` class.

Sources: [rlds/transformations/flexible_batch.py:138-184]()

**Nested Structure Handling**

Two helper functions manage windowed nested structures:

- `_windowed_to_batch()`: Converts nested datasets from `window()` operation into batches by applying `batch()` to each leaf dataset
- `_windowed_map_to_batch()`: Specifically handles dictionary structures by zipping windowed datasets and reconstructing the dictionary structure

These enable batching to work correctly with RLDS's nested step structure (observations, actions, rewards as nested dictionaries).

Sources: [rlds/transformations/flexible_batch.py:66-103]()

## Common Use Cases

### Creating Transitions

Transitions are pairs of consecutive steps (s, a, r, s') commonly used in temporal difference learning:

```mermaid
graph LR
    Steps["Steps: [s1, s2, s3, s4, s5]"]
    Batch["batch(size=2, shift=1)"]
    Trans["Transitions:<br/>[s1,s2]<br/>[s2,s3]<br/>[s3,s4]<br/>[s4,s5]"]
    
    Steps --> Batch
    Batch --> Trans
```

**Configuration:** `batch(dataset, size=2, shift=1, stride=1, drop_remainder=True)`

This creates maximally overlapping windows where each pair shares one step with the previous pair.

Sources: [docs/transformations.md:16-23]()

### Creating Trajectories

Trajectories are sequences of N consecutive steps used by algorithms like TD(λ) or multi-step returns:

```mermaid
graph LR
    Steps["Steps: [s1, s2, s3, s4, s5, s6]"]
    Batch["batch(size=4, shift=2)"]
    Traj["Trajectories:<br/>[s1,s2,s3,s4]<br/>[s3,s4,s5,s6]"]
    
    Steps --> Batch
    Batch --> Traj
```

**Configuration:** `batch(dataset, size=N, shift=overlap, stride=1)`

Where `overlap` controls how much consecutive trajectories share. Use `shift=size` for non-overlapping trajectories.

Sources: [docs/transformations.md:16-23]()

### Standard Batching for Performance

For algorithms that process multiple independent samples in parallel:

**Configuration:** `batch(dataset)` (uses auto-tuning)

This is equivalent to `tf.data.Dataset.batch()` but with automatic size selection for optimal throughput.

Sources: [rlds/transformations/flexible_batch.py:227-228]()

## Integration with RLDS Types

### Episode and Step Dataset Handling

The batching system automatically detects dataset structure:

```mermaid
graph TB
    Input["Input Dataset"]
    CheckType{"Contains rlds_types.STEPS?"}
    EpisodeDS["Episodes Dataset<br/>(hierarchical)"]
    StepDS["Steps Dataset<br/>(flat)"]
    ExtractSpec1["Extract from<br/>episode[STEPS].element_spec"]
    ExtractSpec2["Extract from<br/>dataset.element_spec"]
    CalcSize["Calculate step size"]
    
    Input --> CheckType
    CheckType -->|Yes| EpisodeDS
    CheckType -->|No| StepDS
    EpisodeDS --> ExtractSpec1
    StepDS --> ExtractSpec2
    ExtractSpec1 --> CalcSize
    ExtractSpec2 --> CalcSize
```

This allows `batch()` to work correctly whether applied to:
- A dataset of episodes (where each episode contains a `STEPS` dataset)
- A flattened dataset of steps

Sources: [rlds/transformations/flexible_batch.py:58-62]()

### Nested Field Preservation

Batching preserves the nested structure of RLDS steps:

- **Observations**: Dictionaries with multiple fields remain as dictionaries
- **Actions**: Tuples or nested structures are batched element-wise
- **Metadata**: Fields like `IS_TERMINAL`, `IS_FIRST` are batched appropriately

The implementation uses `tf.nest.map_structure()` to recursively apply batching to all nested components.

Sources: [rlds/transformations/flexible_batch.py:81-103]()

## Performance Considerations

### When to Use Auto-Tuning

Auto-tuning is beneficial when:

1. **Unknown step sizes**: Working with multiple datasets with varying observation/action sizes
2. **Variable-length episodes**: Dataset contains episodes of different lengths
3. **Prototyping**: Rapid experimentation without manual tuning

Manual batch size is preferred when:

1. **Fixed pipeline**: Batch size is tuned for specific model architecture
2. **Consistency**: Maintaining exact batch sizes across training runs
3. **Memory constraints**: Explicit control over memory usage

Sources: [rlds/transformations/flexible_batch.py:44-63]()

### Drop Remainder Behavior

The `drop_remainder` parameter affects determinism and completeness:

| Setting | Behavior | Use Case |
|---------|----------|----------|
| `True` | Drop incomplete final windows | Training (consistent batch shapes) |
| `False` | Keep incomplete final windows | Evaluation (process all data) |

When `drop_remainder=False`, the final batch may have fewer elements than `size`, which can cause issues with models expecting fixed batch dimensions.

Sources: [rlds/transformations/flexible_batch.py:206-207]()

### TensorFlow Version Compatibility

The implementation includes fallback logic for older TensorFlow versions:

1. **Primary path**: Uses internal `sliding_window_dataset` op via `_SlideDataset`
2. **Fallback path**: Uses public `dataset.window()` API with manual batching

The fallback catches `TypeError` exceptions that occur when older TensorFlow versions don't support certain parameters (e.g., `drop_remainder` in sliding operations).

Sources: [rlds/transformations/flexible_batch.py:236-243]()

## Testing and Validation

The test suite in `flexible_batch_test.py` validates:

1. **Windowing correctness**: Verifies that windows contain expected elements with correct overlap
2. **Drop remainder behavior**: Tests both `True` and `False` settings
3. **Equivalence to standard batching**: Ensures `batch()` matches `tf.data.Dataset.batch()` when appropriate
4. **Nested structure handling**: Tests with dictionaries, tuples, and complex nested observations
5. **Simple dataset compatibility**: Verifies operation on non-RLDS datasets

Example test case structure:

```mermaid
graph LR
    Setup["Create test steps<br/>with nested structure"]
    Batch["Apply batch()<br/>with specific params"]
    Expected["Create expected<br/>output structure"]
    Compare["Assert datasets equal"]
    
    Setup --> Batch
    Setup --> Expected
    Batch --> Compare
    Expected --> Compare
```

Sources: [rlds/transformations/flexible_batch_test.py:1-112]()

## Module Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `BATCH_AUTO_TUNE` | `-1` | Signals automatic batch size selection in `batch()` |
| `DEFAULT_BATCH_SIZE_IN_BYTES` | `200000` | Target batch size for auto-tuning (200 KB) |

These constants are exported as part of the public API and can be used directly:

```python
import rlds.transformations as rlds_transforms

# Explicit auto-tuning
batched = rlds_transforms.batch(dataset, size=rlds_transforms.BATCH_AUTO_TUNE)

# Default (auto-tuning)
batched = rlds_transforms.batch(dataset)
```

Sources: [rlds/transformations/flexible_batch.py:33-41]()

---

# Page: Dataset Operations

# Dataset Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlds/transformations/__init__.py](rlds/transformations/__init__.py)
- [rlds/transformations/dataset_concat.py](rlds/transformations/dataset_concat.py)
- [rlds/transformations/shape_ops.py](rlds/transformations/shape_ops.py)

</details>



## Purpose and Scope

This document covers dataset-level operations in RLDS for manipulating and combining datasets of steps. These operations include concatenation of datasets, conditional truncation, and shape-related utilities for initializing tensors and computing sizes.

For operations on hierarchical episode/step structures, see [Nested Operations](#5.1). For batching and windowing operations, see [Batching and Windowing](#5.2). For computing statistics across datasets, see [Statistics and Analysis](#5.4).

## Overview

Dataset operations provide utilities for three primary tasks:

1. **Concatenation**: Combining multiple datasets of steps, with automatic schema unification
2. **Truncation**: Conditionally shortening datasets based on predicates
3. **Shape Operations**: Creating tensors from specs, computing sizes, and initializing datasets

These operations work on `tf.data.Dataset` objects containing step dictionaries and are designed to compose with other RLDS transformations.

Sources: [rlds/transformations/__init__.py:22-28](), [rlds/transformations/__init__.py:45-47]()

## Module Organization

```mermaid
graph TB
    TransInit["rlds.transformations.__init__.py"]
    
    ConcatModule["dataset_concat.py"]
    TruncModule["dataset_truncate.py"]
    ShapeModule["shape_ops.py"]
    
    ConcatFn1["concatenate"]
    ConcatFn2["concat_if_terminal"]
    
    TruncFn["truncate_after_condition"]
    
    ShapeFn1["zeros_from_spec"]
    ShapeFn2["uniform_from_spec"]
    ShapeFn3["zero_dataset_like"]
    ShapeFn4["size_from_spec"]
    
    TransInit -->|"exports"| ConcatFn1
    TransInit -->|"exports"| ConcatFn2
    TransInit -->|"exports"| TruncFn
    TransInit -->|"exports"| ShapeFn1
    TransInit -->|"exports"| ShapeFn2
    TransInit -->|"exports"| ShapeFn3
    
    ConcatModule -->|"defines"| ConcatFn1
    ConcatModule -->|"defines"| ConcatFn2
    TruncModule -->|"defines"| TruncFn
    ShapeModule -->|"defines"| ShapeFn1
    ShapeModule -->|"defines"| ShapeFn2
    ShapeModule -->|"defines"| ShapeFn3
    ShapeModule -->|"defines"| ShapeFn4
    
    ConcatFn2 -->|"uses"| ConcatFn1
    ConcatFn1 -->|"uses"| ShapeFn1
    ConcatFn2 -->|"uses"| ShapeFn1
```

Sources: [rlds/transformations/__init__.py:1-48](), [rlds/transformations/dataset_concat.py:1-99](), [rlds/transformations/shape_ops.py:1-124]()

## Concatenation Operations

### concatenate

The `concatenate` function combines two datasets of steps into a single dataset, automatically unifying their schemas.

**Function Signature**: [rlds/transformations/dataset_concat.py:44-66]()

**Key Features**:
- Automatically adds missing fields to both datasets, initialized to zeros
- Handles schema mismatches by creating zero-valued tensors for missing fields
- Assumes dataset elements are dictionaries (step structures)

**Implementation Details**:

The function operates in three phases:

1. **Schema Extraction**: Retrieves `element_spec` from both input datasets
2. **Schema Unification**: Maps over each dataset to add missing fields using `_add_empty_values`
3. **Concatenation**: Combines datasets using TensorFlow's native `concatenate`

The helper function `_add_empty_values` [rlds/transformations/dataset_concat.py:26-41]() iterates through spec keys and adds zero-initialized tensors for any missing fields using `shape_ops.zeros_from_spec`.

**Usage Pattern**:

```python
# Dataset 1 has fields: {observation, action, reward}
# Dataset 2 has fields: {observation, action, discount}
combined = rlds.transformations.concatenate(dataset1, dataset2)
# Result has fields: {observation, action, reward, discount}
# with zeros filling missing fields
```

Sources: [rlds/transformations/dataset_concat.py:44-66](), [rlds/transformations/dataset_concat.py:26-41]()

### concat_if_terminal

The `concat_if_terminal` function conditionally appends additional steps to a dataset based on whether the final step is terminal. This is primarily used for adding absorbing states in episodic RL tasks.

**Function Signature**: [rlds/transformations/dataset_concat.py:69-98]()

**Key Features**:
- Decorated with `@tf.function` for graph compilation
- Checks the final step's `IS_TERMINAL` field
- Only appends extra steps if episode ends in terminal state
- Accepts a callable that generates extra steps from the final step

**Implementation Details**:

```mermaid
graph TB
    Input["tf.data.Dataset<br/>(steps)"]
    
    GetFinal["nested_ops.final_step<br/>Extract last step"]
    CheckTerm{"final_step[IS_TERMINAL]<br/>== True?"}
    
    MakeExtra["make_extra_steps(final_step)<br/>Generate additional steps"]
    ConcatExtra["concatenate(steps, extra_steps)"]
    ConcatEmpty["concatenate(steps, steps.take(0))<br/>Maintain type consistency"]
    
    Output["tf.data.Dataset<br/>(possibly extended)"]
    
    Input --> GetFinal
    GetFinal --> CheckTerm
    CheckTerm -->|"Yes"| MakeExtra
    CheckTerm -->|"No"| ConcatEmpty
    MakeExtra --> ConcatExtra
    ConcatExtra --> Output
    ConcatEmpty --> Output
```

**Branch Consistency**: The function concatenates with an empty dataset in the non-terminal branch [rlds/transformations/dataset_concat.py:95-97]() to ensure both branches return the same dataset type, which is required for TensorFlow graph compilation.

**Typical Use Case - Absorbing States**:

In learning from demonstrations, absorbing states are artificial states added after terminal states to maintain value function estimates. The `make_extra_steps` callable would typically create one or more absorbing steps with zeroed observations and rewards.

Sources: [rlds/transformations/dataset_concat.py:69-98]()

## Truncation Operations

### truncate_after_condition

The `truncate_after_condition` function shortens a dataset by removing all elements after the first element that satisfies a given condition.

**Function**: Exported from [rlds/transformations/__init__.py:28]()

**Behavior**:
- Accepts a predicate function that returns a boolean for each element
- Keeps all elements up to and including the first element where the predicate returns `True`
- Removes all subsequent elements

**Common Use Cases**:

| Use Case | Predicate Example | Result |
|----------|------------------|--------|
| Episode truncation | `lambda step: step[IS_TERMINAL]` | Keep only up to first terminal step |
| Timeout handling | `lambda step: step['timeout']` | Truncate at timeout |
| Error state detection | `lambda step: step['error_flag']` | Stop at first error |

**Implementation Location**: [rlds/transformations/dataset_truncate.py]() (module not provided in source files, but referenced in exports)

Sources: [rlds/transformations/__init__.py:28]()

## Shape Operations

Shape operations provide utilities for creating tensors from TensorFlow specs, initializing datasets, and computing tensor sizes.

### Type Definitions

The module defines a recursive type alias for nested tensor specifications [rlds/transformations/shape_ops.py:23]():

```python
TensorSpecDict: TypeAlias = tf.TensorSpec | Dict[str, 'TensorSpecDict']
```

This supports nested dictionaries of specs, matching the RLDS step structure.

### zeros_from_spec

Creates a tensor filled with zeros matching a given TensorSpec structure.

**Function Signature**: [rlds/transformations/shape_ops.py:54-69]()

**Key Features**:
- Handles nested dictionary structures recursively
- Converts `None` dimensions to `1` for batch dimensions
- Returns `rlds_types.Step` (dictionary structure)

**Dimension Handling**:

The helper function `_zeros_shape` [rlds/transformations/shape_ops.py:26-29]() converts TensorFlow shapes with `None` dimensions to concrete shapes by replacing `None` with `1`. This is useful when working with batched specs where the batch dimension is unknown.

**Example Transformation**:

| Input Shape | Output Shape | Explanation |
|-------------|--------------|-------------|
| `(None, 84, 84, 3)` | `(1, 84, 84, 3)` | Batch dimension set to 1 |
| `(128,)` | `(128,)` | Concrete dimensions unchanged |
| `()` | `()` | Scalar unchanged |

Sources: [rlds/transformations/shape_ops.py:54-69](), [rlds/transformations/shape_ops.py:26-29]()

### uniform_from_spec

Creates a tensor filled with random uniform values matching a given TensorSpec structure.

**Function Signature**: [rlds/transformations/shape_ops.py:72-110]()

**Parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `spec` | `TensorSpecDict` | Specification of output tensor structure |
| `minval` | `int` | Lower bound (inclusive) for random values |
| `maxval` | `int` | Upper bound (exclusive) for random values |
| `seed` | `int` | Random seed for reproducibility |

**Implementation**:

The function uses `tf.random.uniform` with the seed parameter for each leaf tensor in the nested structure [rlds/transformations/shape_ops.py:98-105](). The same `_zeros_shape` helper is used to handle `None` dimensions.

**Use Cases**:
- Generating random test data
- Initializing exploration datasets
- Creating synthetic episodes for testing transformations

Sources: [rlds/transformations/shape_ops.py:72-110]()

### zero_dataset_like

Creates a single-element dataset containing a zero-initialized step with the same spec as an input dataset.

**Function Signature**: [rlds/transformations/shape_ops.py:113-123]()

**Implementation**:
```python
tf.data.Dataset.from_tensors(zeros_from_spec(ds.element_spec))
```

**Purpose**:
- Creating placeholder datasets for schema inference
- Initializing accumulators in dataset statistics computations
- Testing dataset transformations with minimal data

Sources: [rlds/transformations/shape_ops.py:113-123]()

### size_from_spec

Computes the total size in bytes of a tensor specified by a TensorSpec.

**Function Signature**: [rlds/transformations/shape_ops.py:32-51]()

**Computation**:

```mermaid
graph LR
    Spec["tf.TensorSpec or<br/>nested dict"]
    
    Flatten["tf.nest.flatten<br/>Get all leaf specs"]
    
    ComputeSize["For each spec:<br/>dtype.size * shape.num_elements()"]
    
    Sum["sum() all sizes"]
    
    Return["int (total bytes)<br/>or sys.maxsize if indeterminate"]
    
    Spec --> Flatten
    Flatten --> ComputeSize
    ComputeSize --> Sum
    Sum --> Return
```

**Error Handling**:

If the size cannot be determined (e.g., shapes contain `None` dimensions or computation raises `TypeError`), the function returns `sys.maxsize` [rlds/transformations/shape_ops.py:50-51](). This provides a safe fallback for downstream code that uses size estimates for batching or memory management.

**Use Cases**:
- Estimating memory requirements for batching operations
- Computing dataset statistics
- Optimizing data pipeline performance

Sources: [rlds/transformations/shape_ops.py:32-51]()

## Integration with Other Operations

Dataset operations are designed to compose with other RLDS transformations:

```mermaid
graph LR
    subgraph "Data Sources"
        Episodes["Episodes<br/>Dataset"]
        Steps1["Steps<br/>Dataset 1"]
        Steps2["Steps<br/>Dataset 2"]
    end
    
    subgraph "Dataset Operations"
        Concat["concatenate<br/>Merge datasets"]
        ConcatTerm["concat_if_terminal<br/>Add absorbing states"]
        Trunc["truncate_after_condition<br/>Conditional trimming"]
    end
    
    subgraph "Shape Operations"
        Zeros["zeros_from_spec<br/>Initialize tensors"]
        ZeroDS["zero_dataset_like<br/>Create placeholder"]
        Size["size_from_spec<br/>Compute size"]
    end
    
    subgraph "Downstream Processing"
        Batch["batch<br/>See 5.2"]
        MapSteps["map_steps<br/>See 5.1"]
        Stats["mean_and_std<br/>See 5.4"]
    end
    
    Steps1 --> Concat
    Steps2 --> Concat
    
    Episodes -->|"flatten"| Steps1
    
    Concat -->|"unified schema"| ConcatTerm
    ConcatTerm --> Trunc
    
    Zeros -.->|"used by"| Concat
    Zeros -.->|"used by"| ConcatTerm
    ZeroDS -.->|"test data"| MapSteps
    Size -.->|"size estimate"| Batch
    
    Trunc --> Batch
    Trunc --> MapSteps
    Batch --> Stats
```

Sources: [rlds/transformations/__init__.py:1-48](), [rlds/transformations/dataset_concat.py:1-99](), [rlds/transformations/shape_ops.py:1-124]()

## Common Patterns

### Adding Absorbing States

Combining `concat_if_terminal` with shape operations to add absorbing states:

```python
def create_absorbing_step(final_step):
    # Create a step with same structure but zeroed fields
    absorbing = rlds.transformations.zeros_from_spec(final_step)
    # Set is_terminal=False and is_absorbing=True
    absorbing[rlds_types.IS_TERMINAL] = False
    absorbing['is_absorbing'] = True
    return tf.data.Dataset.from_tensors(absorbing)

steps = rlds.transformations.concat_if_terminal(
    steps, 
    make_extra_steps=create_absorbing_step
)
```

Referenced in: [rlds/transformations/dataset_concat.py:76]()

### Merging Heterogeneous Datasets

Using `concatenate` to combine datasets with different field sets:

```python
# Dataset from domain A: {observation_A, action, reward}
# Dataset from domain B: {observation_B, action, reward}
combined = rlds.transformations.concatenate(dataset_a, dataset_b)
# Result: {observation_A, observation_B, action, reward}
# Missing fields filled with zeros
```

Referenced in: [rlds/transformations/dataset_concat.py:44-66]()

### Placeholder Dataset Creation

Using `zero_dataset_like` for testing or initialization:

```python
# Create a placeholder with correct schema
placeholder = rlds.transformations.zero_dataset_like(real_dataset)

# Use for testing transformations
transformed = placeholder.map(lambda x: transform_fn(x))
```

Referenced in: [rlds/transformations/shape_ops.py:113-123]()

Sources: [rlds/transformations/dataset_concat.py:1-99](), [rlds/transformations/shape_ops.py:1-124]()

## Implementation Notes

### Schema Unification Strategy

The `concatenate` function uses a symmetric schema unification strategy [rlds/transformations/dataset_concat.py:62-66]():

1. Extract specs from both datasets
2. Map over dataset 1, adding fields from dataset 2's spec
3. Map over dataset 2, adding fields from dataset 1's spec
4. Concatenate the unified datasets

This ensures both datasets have identical schemas before concatenation, preventing TensorFlow type errors.

### TensorFlow Function Compilation

The `concat_if_terminal` function is decorated with `@tf.function` [rlds/transformations/dataset_concat.py:69](), which compiles it into a TensorFlow graph. This requires:

- Both conditional branches must return the same type
- All operations must be TensorFlow-compatible
- The empty concatenation in the else branch maintains type consistency

### Dimension Handling

The `_zeros_shape` helper [rlds/transformations/shape_ops.py:26-29]() handles unknown dimensions (`None`) by replacing them with `1`. This is necessary because:

- TensorFlow specs from batched data have `None` for the batch dimension
- `tf.zeros` requires concrete shapes
- Using `1` creates a valid batch dimension for initialization

Sources: [rlds/transformations/dataset_concat.py:1-99](), [rlds/transformations/shape_ops.py:1-124]()

---

# Page: Statistics and Analysis

# Statistics and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformations.md](docs/transformations.md)
- [rlds/transformations/dataset_stats.py](rlds/transformations/dataset_stats.py)
- [rlds/transformations/dataset_stats_test.py](rlds/transformations/dataset_stats_test.py)

</details>



## Purpose and Scope

This document covers the statistical analysis and metric computation functions provided by RLDS for analyzing episode and step datasets. These functions enable computation of summary statistics (mean, standard deviation), accumulation of values across steps and episodes, and extraction of episode-level metrics.

For information about general dataset transformations and mapping operations, see [Nested Operations](#5.1). For dataset concatenation and manipulation, see [Dataset Operations](#5.3).

Sources: [docs/transformations.md:71-86]()

## Overview

RLDS provides analysis operations that operate at three levels of granularity:

1. **Dataset-level statistics**: Compute mean, standard deviation, and other aggregate statistics across entire datasets of episodes
2. **Accumulation operations**: Sum or aggregate values across steps within episodes or across entire datasets
3. **Episode metrics**: Extract specific information from individual episodes (length, final step)

These operations are optimized for performance and work seamlessly with nested episode/step structures typical in RLDS datasets.

```mermaid
graph TB
    subgraph "Input Data"
        Episodes["Episodes Dataset<br/>(nested structure)"]
        Steps["Steps Dataset<br/>(flat structure)"]
    end
    
    subgraph "Statistical Operations"
        MeanStd["mean_and_std<br/>Compute mean and std<br/>across dataset"]
        SARMask["sar_fields_mask<br/>Helper for SAR alignment"]
    end
    
    subgraph "Accumulation Operations"
        SumDataset["sum_dataset<br/>Accumulate values<br/>in steps dataset"]
        SumNested["sum_nested_steps<br/>Accumulate across<br/>all episodes"]
    end
    
    subgraph "Episode Metrics"
        EpisodeLen["episode_length<br/>Count steps<br/>in episode"]
        FinalStep["final_step<br/>Extract last step<br/>from episode"]
    end
    
    subgraph "Outputs"
        Stats["Statistics<br/>(mean, std)"]
        Aggregates["Aggregated Values<br/>(sums, totals)"]
        Metrics["Episode Metrics<br/>(lengths, final states)"]
    end
    
    Episodes --> MeanStd
    Episodes --> SumNested
    Episodes --> EpisodeLen
    Episodes --> FinalStep
    
    Steps --> SumDataset
    
    MeanStd --> SARMask
    MeanStd --> Stats
    
    SumDataset --> Aggregates
    SumNested --> Aggregates
    
    EpisodeLen --> Metrics
    FinalStep --> Metrics
```

Sources: [docs/transformations.md:71-86](), [rlds/transformations/dataset_stats.py:1-153]()

## Computing Statistics Across Datasets

### mean_and_std Function

The `mean_and_std` function computes the mean and standard deviation for specified fields across an entire dataset of episodes. This is particularly useful for normalizing observations and actions before training.

**Function Signature:**
[rlds/transformations/dataset_stats.py:57-62]()

**Parameters:**
- `episodes_dataset`: A `tf.data.Dataset` of episodes (nested structure)
- `get_step_fields`: A callable that takes a step and returns a tuple of `(data_dict, mask_dict)` where:
  - `data_dict`: Dictionary containing fields to compute statistics for
  - `mask_dict`: Dictionary of booleans indicating which fields are valid in this step
- `optimization_batch_size`: Batch size for processing (default: `BATCH_AUTO_TUNE`)

**Returns:**
A tuple `(mean, std)` where both are dictionaries with the same structure as the output of `get_step_fields`, containing float64 values.

**Implementation Details:**

The function performs a two-pass algorithm:

1. **First pass** (lines 123-139): Computes the sum and count for each field
   - Flattens episodes into steps and batches them
   - Maps over batches using `map_steps_for_sum_and_count` to accumulate sums
   - Handles invalid fields by masking them to zero
   - Reduces the results to compute mean

2. **Second pass** (lines 140-152): Computes variance and standard deviation
   - Maps over batches again with `map_steps_for_std`
   - Computes squared differences from the mean
   - Reduces and computes standard deviation using `sqrt(sum_squared_diff / (n-1))`

```mermaid
graph LR
    subgraph "First Pass: Mean Computation"
        Input1["Episodes Dataset"]
        FlatMap1["flat_map to steps"]
        Batch1["batch steps"]
        MapSum["map_steps_for_sum_and_count<br/>Apply get_step_fields<br/>Sum valid fields"]
        ReduceSum["reduce<br/>Accumulate sums & counts"]
        ComputeMean["Divide sum by count"]
    end
    
    subgraph "Second Pass: Std Computation"
        Input2["Episodes Dataset"]
        FlatMap2["flat_map to steps"]
        Batch2["batch steps"]
        MapStd["map_steps_for_std<br/>Compute squared differences"]
        ReduceStd["reduce<br/>Accumulate variance"]
        ComputeStd["sqrt variance / n-1"]
    end
    
    Input1 --> FlatMap1
    FlatMap1 --> Batch1
    Batch1 --> MapSum
    MapSum --> ReduceSum
    ReduceSum --> ComputeMean
    
    ComputeMean --> Input2
    Input2 --> FlatMap2
    FlatMap2 --> Batch2
    Batch2 --> MapStd
    MapStd --> ReduceStd
    ReduceStd --> ComputeStd
    
    ComputeMean -.->|"mean used in"| MapStd
```

Sources: [rlds/transformations/dataset_stats.py:57-152]()

### sar_fields_mask Helper

The `sar_fields_mask` function is a convenient helper for use with `mean_and_std` when working with datasets that follow the default SAR (State-Action-Reward) alignment.

**Function Signature:**
[rlds/transformations/dataset_stats.py:27-28]()

**Behavior:**
- Extracts the `OBSERVATION`, `ACTION`, and `REWARD` fields from each step
- Marks `OBSERVATION` as always valid
- Marks `ACTION` and `REWARD` as invalid for the last step (since SAR alignment means these fields are not meaningful in terminal steps)

**Example Usage:**

```python
# Compute statistics for SAR-aligned dataset
mean, std = rlds.transformations.mean_and_std(
    episodes_dataset, 
    rlds.transformations.sar_fields_mask
)

# Access statistics
obs_mean = mean[rlds_types.OBSERVATION]
action_std = std[rlds_types.ACTION]
```

Sources: [rlds/transformations/dataset_stats.py:27-54](), [docs/transformations.md:79-81]()

## Accumulation Operations

### sum_dataset Function

The `sum_dataset` function accumulates values across all elements in a steps dataset. This is commonly used to compute the total reward (return) for an episode.

**Purpose:**
- Accumulates numeric values across a flat dataset of steps
- Returns a single accumulated value or nested structure of values

**Example Use Case from Documentation:**
Computing the accumulated reward for each episode to analyze episode returns.

```mermaid
graph LR
    StepsDataset["Steps Dataset<br/>[step1, step2, ..., stepN]"]
    MapExtract["Extract field<br/>(e.g., reward)"]
    Reduce["reduce operation<br/>Accumulate sum"]
    Result["Accumulated Value<br/>(e.g., total return)"]
    
    StepsDataset --> MapExtract
    MapExtract --> Reduce
    Reduce --> Result
```

Sources: [docs/transformations.md:38-40]()

### sum_nested_steps Function

The `sum_nested_steps` function accumulates values across all steps in a dataset of episodes, handling the nested structure automatically.

**Purpose:**
- Operates on episodes dataset (nested structure)
- Accumulates specified fields across all steps in all episodes
- Returns aggregated values maintaining the structure of the input

**Difference from sum_dataset:**
- `sum_dataset`: Works on flat steps dataset, accumulates one episode
- `sum_nested_steps`: Works on episodes dataset, accumulates across all episodes in the dataset

```mermaid
graph TB
    EpisodesDataset["Episodes Dataset"]
    
    subgraph "Episode 1"
        E1Steps["Steps Dataset 1"]
    end
    
    subgraph "Episode 2"
        E2Steps["Steps Dataset 2"]
    end
    
    subgraph "Episode N"
        ENSteps["Steps Dataset N"]
    end
    
    SumNested["sum_nested_steps<br/>Accumulate across<br/>all steps in all episodes"]
    
    Result["Aggregated Result<br/>(total across dataset)"]
    
    EpisodesDataset --> E1Steps
    EpisodesDataset --> E2Steps
    EpisodesDataset --> ENSteps
    
    E1Steps --> SumNested
    E2Steps --> SumNested
    ENSteps --> SumNested
    
    SumNested --> Result
```

Sources: [docs/transformations.md:42-43]()

## Episode Metrics

### episode_length Function

The `episode_length` function returns the length (number of steps) of an episode dataset.

**Purpose:**
- Counts the number of steps in an episode (which is a dataset of steps)
- Useful for filtering episodes by length or analyzing episode duration distributions

**Input:** An episode (dataset of steps)

**Output:** Integer representing the number of steps

**Example Use Case:**
```python
# Get lengths of all episodes
episode_lengths = episodes_dataset.map(
    lambda episode: rlds.transformations.episode_length(episode[rlds_types.STEPS])
)

# Filter episodes by length
long_episodes = episodes_dataset.filter(
    lambda episode: rlds.transformations.episode_length(
        episode[rlds_types.STEPS]
    ) > 100
)
```

Sources: [docs/transformations.md:35-36]()

### final_step Function

The `final_step` function extracts the last step from an episode (steps dataset).

**Purpose:**
- Returns the terminal step of an episode
- Useful for extracting final observations, terminal states, or episode outcomes

**Input:** A steps dataset

**Output:** The last step in the dataset

**Example Use Case:**
```python
# Extract final observations from all episodes
final_observations = episodes_dataset.map(
    lambda episode: rlds.transformations.final_step(
        episode[rlds_types.STEPS]
    )[rlds_types.OBSERVATION]
)
```

Sources: [docs/transformations.md:45-46]()

## Function Reference Table

| Function | Input Type | Output Type | Purpose | Location |
|----------|-----------|-------------|---------|----------|
| `mean_and_std` | Episodes Dataset | `(mean_dict, std_dict)` | Compute mean and standard deviation across dataset | [rlds/transformations/dataset_stats.py:57-152]() |
| `sar_fields_mask` | Step | `(data_dict, mask_dict)` | Extract SAR fields with validity mask | [rlds/transformations/dataset_stats.py:27-54]() |
| `sum_dataset` | Steps Dataset | Accumulated value | Sum values across steps | Referenced in [docs/transformations.md:38-40]() |
| `sum_nested_steps` | Episodes Dataset | Accumulated value | Sum values across all episodes | Referenced in [docs/transformations.md:42-43]() |
| `episode_length` | Steps Dataset (episode) | Integer | Count number of steps | Referenced in [docs/transformations.md:35-36]() |
| `final_step` | Steps Dataset | Step | Get last step | Referenced in [docs/transformations.md:45-46]() |

## Common Use Cases

### Normalizing Observations and Actions

One of the most common uses of `mean_and_std` is to normalize observations and actions for stable training:

```python
# Compute statistics for normalization
mean, std = rlds.transformations.mean_and_std(
    episodes_dataset,
    rlds.transformations.sar_fields_mask
)

# Apply normalization to dataset
def normalize_step(step):
    normalized_obs = (
        step[rlds_types.OBSERVATION] - mean[rlds_types.OBSERVATION]
    ) / std[rlds_types.OBSERVATION]
    
    normalized_action = (
        step[rlds_types.ACTION] - mean[rlds_types.ACTION]
    ) / std[rlds_types.ACTION]
    
    return {
        **step,
        rlds_types.OBSERVATION: normalized_obs,
        rlds_types.ACTION: normalized_action,
    }

normalized_dataset = episodes_dataset.map(
    lambda episode: {
        **episode,
        rlds_types.STEPS: episode[rlds_types.STEPS].map(normalize_step)
    }
)
```

Sources: [docs/transformations.md:73-77](), [rlds/transformations/dataset_stats_test.py:91-117]()

### Computing Episode Returns

Use `sum_dataset` to compute the total reward (return) for each episode:

```python
# Compute returns for all episodes
returns = episodes_dataset.map(
    lambda episode: rlds.transformations.sum_dataset(
        episode[rlds_types.STEPS].map(lambda step: step[rlds_types.REWARD])
    )
)

# Analyze return distribution
mean_return = returns.reduce(0.0, lambda acc, r: acc + r) / num_episodes
```

Sources: [docs/transformations.md:38-40]()

### Dataset Inspection and Filtering

Combine episode metrics for dataset analysis:

```python
# Get episode lengths
lengths = episodes_dataset.map(
    lambda episode: rlds.transformations.episode_length(episode[rlds_types.STEPS])
)

# Filter by episode length
filtered_dataset = episodes_dataset.filter(
    lambda episode: (
        rlds.transformations.episode_length(episode[rlds_types.STEPS]) >= min_length
        and rlds.transformations.episode_length(episode[rlds_types.STEPS]) <= max_length
    )
)

# Extract terminal states
final_states = episodes_dataset.map(
    lambda episode: rlds.transformations.final_step(
        episode[rlds_types.STEPS]
    )[rlds_types.OBSERVATION]
)
```

Sources: [docs/transformations.md:35-46]()

## Performance Considerations

### Automatic Batch Size Tuning

The `mean_and_std` function supports automatic batch size tuning through the `optimization_batch_size` parameter. Setting it to `flexible_batch.BATCH_AUTO_TUNE` (the default) enables automatic optimization:

[rlds/transformations/dataset_stats.py:61-62](), [rlds/transformations/dataset_stats.py:78-79]()

The function processes steps in batches for efficiency, using `tf.data.AUTOTUNE` for parallel processing:
[rlds/transformations/dataset_stats.py:127-128](), [rlds/transformations/dataset_stats.py:140-142]()

### Two-Pass Algorithm

The `mean_and_std` function uses a numerically stable two-pass algorithm:
1. First pass computes the mean
2. Second pass uses the mean to compute variance

This approach is more numerically stable than single-pass algorithms and handles masked/invalid fields correctly.

Sources: [rlds/transformations/dataset_stats.py:82-152]()

---

# Page: Alignment Operations

# Alignment Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformations.md](docs/transformations.md)
- [rlds/transformations/__init__.py](rlds/transformations/__init__.py)

</details>



## Purpose and Scope

This document describes the alignment transformation operations in RLDS that reorder fields within steps to match different data format conventions. Alignment operations enable conversion between formats such as SAR (State-Action-Reward) and RSA (Reward-State-Action), which are required by different reinforcement learning algorithms and training pipelines.

For other data transformation operations, see [Nested Operations](#5.1), [Batching and Windowing](#5.2), [Dataset Operations](#5.3), and [Statistics and Analysis](#5.4).

Sources: [rlds/transformations/__init__.py:18-20](), [docs/transformations.md:88-94]()

## Alignment Concepts

In reinforcement learning datasets, the ordering of fields within a step can vary depending on the data collection method and algorithm requirements. The two primary alignment conventions are:

| Alignment Type | Field Order | Description |
|---------------|-------------|-------------|
| **SAR** | State → Action → Reward | The reward corresponds to the action taken in the current state. This is the natural format for data collection. |
| **RSA** | Reward → State → Action | The reward corresponds to the action taken in the previous state. This format is common in value-based RL algorithms. |

The alignment operations in RLDS provide utilities to:
1. Shift field positions to convert between alignment types
2. Label steps with their alignment type for tracking and validation
3. Handle terminal states and special cases during alignment conversion

Sources: [docs/transformations.md:88-94]()

## Alignment Module Architecture

```mermaid
graph TB
    subgraph "rlds.transformations.alignment"
        AlignmentType["AlignmentType<br/>(Enum/Constants)"]
        ShiftKeys["shift_keys()<br/>Field reordering function"]
        AddAlignment["add_alignment_to_step()<br/>Metadata annotation function"]
    end
    
    subgraph "Input Data"
        StepsDataset["tf.data.Dataset<br/>of Steps"]
        SingleStep["Single Step<br/>(dict)"]
    end
    
    subgraph "Operations"
        ShiftOp["Shift Operation<br/>Move fields forward/backward"]
        LabelOp["Label Operation<br/>Add alignment field"]
    end
    
    subgraph "Output Data"
        ShiftedDataset["Realigned Steps Dataset"]
        LabeledStep["Step with alignment field"]
    end
    
    StepsDataset -->|"input to"| ShiftKeys
    SingleStep -->|"input to"| AddAlignment
    
    ShiftKeys -->|"uses"| AlignmentType
    ShiftKeys -->|"performs"| ShiftOp
    AddAlignment -->|"uses"| AlignmentType
    AddAlignment -->|"performs"| LabelOp
    
    ShiftOp -->|"produces"| ShiftedDataset
    LabelOp -->|"produces"| LabeledStep
    
    ShiftKeys -->|"exported by"| TransformInit["rlds/transformations/__init__.py"]
    AddAlignment -->|"exported by"| TransformInit
    AlignmentType -->|"exported by"| TransformInit
```

Sources: [rlds/transformations/__init__.py:18-20]()

## Core Functions

### shift_keys()

The `shift_keys()` function reorders fields within a dataset of steps by shifting specified keys forward or backward by a given number of positions.

**Function Signature:**
```
shift_keys(
    dataset: tf.data.Dataset,
    keys: List[str],
    positions: int = 1
) -> tf.data.Dataset
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | `tf.data.Dataset` | A dataset of steps to be realigned |
| `keys` | `List[str]` | The field names to shift (e.g., `['reward']`) |
| `positions` | `int` | Number of positions to shift. Positive values shift forward (future), negative values shift backward (past). Default is 1. |

**Behavior:**
- Shifts specified keys by the given number of positions in the sequence
- Handles boundary conditions (first and last steps)
- Preserves all other fields in their original positions
- Common use case: Convert SAR to RSA by shifting `'reward'` forward by 1 position

**Example Use Case:**
```
# Convert SAR to RSA alignment
rsa_dataset = rlds.transformations.shift_keys(
    dataset=sar_dataset,
    keys=['reward'],
    positions=1
)
```

Sources: [rlds/transformations/__init__.py:20](), [docs/transformations.md:90-91]()

### add_alignment_to_step()

The `add_alignment_to_step()` function adds metadata to a step indicating its alignment type. This is useful for tracking and validating data format throughout processing pipelines.

**Function Signature:**
```
add_alignment_to_step(
    step: Dict[str, tf.Tensor],
    alignment_type: AlignmentType
) -> Dict[str, tf.Tensor]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `step` | `Dict[str, tf.Tensor]` | A single step (dictionary of tensors) |
| `alignment_type` | `AlignmentType` | The alignment type to annotate (e.g., `AlignmentType.SAR` or `AlignmentType.RSA`) |

**Returns:**
A new step dictionary with an additional alignment field indicating the data format.

**Behavior:**
- Adds a field to the step (typically named `'alignment'` or similar)
- Does not modify the original step data
- Enables downstream components to verify expected alignment

Sources: [rlds/transformations/__init__.py:18](), [docs/transformations.md:93-94]()

### AlignmentType

The `AlignmentType` enum or constant set defines the standard alignment conventions supported by RLDS.

**Typical Values:**
- `AlignmentType.SAR` - State-Action-Reward alignment
- `AlignmentType.RSA` - Reward-State-Action alignment

This type is used as a parameter to `add_alignment_to_step()` and may be used internally by `shift_keys()` for validation.

Sources: [rlds/transformations/__init__.py:19]()

## Alignment Conversion Flow

```mermaid
graph LR
    subgraph "SAR Format Episode"
        SAR_S0["Step 0<br/>s₀, a₀, r₀"]
        SAR_S1["Step 1<br/>s₁, a₁, r₁"]
        SAR_S2["Step 2<br/>s₂, a₂, r₂"]
        SAR_ST["Step T<br/>sₜ, aₜ, rₜ"]
    end
    
    subgraph "shift_keys()"
        Shift["Shift 'reward'<br/>forward by 1"]
    end
    
    subgraph "RSA Format Episode"
        RSA_S0["Step 0<br/>r₋₁, s₀, a₀"]
        RSA_S1["Step 1<br/>r₀, s₁, a₁"]
        RSA_S2["Step 2<br/>r₁, s₂, a₂"]
        RSA_ST["Step T<br/>rₜ₋₁, sₜ, aₜ"]
    end
    
    SAR_S0 --> Shift
    SAR_S1 --> Shift
    SAR_S2 --> Shift
    SAR_ST --> Shift
    
    Shift --> RSA_S0
    Shift --> RSA_S1
    Shift --> RSA_S2
    Shift --> RSA_ST
```

This diagram illustrates how `shift_keys()` converts SAR to RSA alignment. Each step's reward is moved to the next step, so that the reward in step `i` corresponds to the action taken in step `i-1`.

Sources: [docs/transformations.md:90-91]()

## Common Use Cases

### Converting SAR to RSA for Value-Based Algorithms

Many value-based RL algorithms (e.g., Q-learning, DQN) expect the reward from taking action `a_{t-1}` in state `s_{t-1}` to appear alongside the resulting state `s_t`. This requires RSA alignment.

```python
# Start with SAR dataset
sar_steps = ...  # Dataset where each step has (state, action, reward)

# Convert to RSA
rsa_steps = rlds.transformations.shift_keys(
    dataset=sar_steps,
    keys=['reward'],
    positions=1
)
```

**Handling Terminal States:**
When shifting rewards forward, the final step will have no next reward. The implementation typically handles this by:
- Filling with a zero reward
- Marking the terminal state appropriately
- Preserving the terminal flag

Sources: [docs/transformations.md:90-91]()

### Annotating Steps with Alignment Type

When processing data from multiple sources or after transformations, it's useful to explicitly label the alignment for debugging and validation:

```python
# Add alignment metadata
def annotate_step(step):
    return rlds.transformations.add_alignment_to_step(
        step=step,
        alignment_type=rlds.transformations.AlignmentType.SAR
    )

# Apply to dataset
annotated_steps = steps_dataset.map(annotate_step)
```

Sources: [docs/transformations.md:93-94]()

### Multi-Step Shifting

The `positions` parameter allows shifting by more than one step, which is useful for multi-step RL algorithms:

```python
# Shift reward by 2 positions for 2-step returns
two_step_dataset = rlds.transformations.shift_keys(
    dataset=steps_dataset,
    keys=['reward'],
    positions=2
)
```

Sources: [rlds/transformations/__init__.py:20]()

## Alignment Operations in the Transformation Pipeline

```mermaid
graph TB
    subgraph "Data Loading"
        Load["Load RLDS Dataset<br/>(SAR format)"]
    end
    
    subgraph "Alignment Operations"
        CheckAlign["Check alignment<br/>requirement"]
        ShiftKeys["shift_keys()<br/>Convert SAR to RSA"]
        AddLabel["add_alignment_to_step()<br/>Label alignment type"]
    end
    
    subgraph "Other Transformations"
        Batch["batch()<br/>Create transitions"]
        MapSteps["map_steps()<br/>Apply transformations"]
        Stats["mean_and_std()<br/>Compute statistics"]
    end
    
    subgraph "Model Training"
        Train["RL Algorithm<br/>(expects RSA format)"]
    end
    
    Load --> CheckAlign
    CheckAlign -->|"needs RSA"| ShiftKeys
    CheckAlign -->|"already RSA"| AddLabel
    ShiftKeys --> AddLabel
    AddLabel --> Batch
    Batch --> MapSteps
    MapSteps --> Stats
    Stats --> Train
```

Alignment operations typically occur early in the transformation pipeline, after loading data but before batching or computing statistics. This ensures that all downstream operations work with data in the expected format.

Sources: [docs/transformations.md:1-104]()

## Integration with Step Structure

Alignment operations work directly with the standard RLDS step structure. Here's how alignment fits into the step data model:

```mermaid
graph TB
    subgraph "RLDS Step Structure"
        StepDict["Step (Dict)"]
        
        subgraph "Standard Fields"
            Obs["OBSERVATION<br/>(state)"]
            Act["ACTION"]
            Rew["REWARD"]
            Discount["DISCOUNT"]
            IsFirst["is_first"]
            IsLast["is_last"]
            IsTerminal["is_terminal"]
        end
        
        subgraph "Optional Metadata"
            StepId["step_id"]
            Alignment["alignment<br/>(added by add_alignment_to_step)"]
        end
    end
    
    StepDict --> Obs
    StepDict --> Act
    StepDict --> Rew
    StepDict --> Discount
    StepDict --> IsFirst
    StepDict --> IsLast
    StepDict --> IsTerminal
    StepDict --> StepId
    StepDict --> Alignment
    
    subgraph "shift_keys() Operations"
        ShiftRew["Shift REWARD field"]
        PreserveOther["Preserve all other fields"]
    end
    
    Rew -.->|"modified by"| ShiftRew
    Obs -.->|"unchanged by"| PreserveOther
    Act -.->|"unchanged by"| PreserveOther
```

The `shift_keys()` function operates on specific fields (typically `REWARD`) while preserving all other fields including terminal flags, which is critical for maintaining episode boundaries.

Sources: [rlds/transformations/__init__.py:18-20]()

## Technical Considerations

### Boundary Handling

When shifting keys forward or backward, the alignment operations must handle boundary conditions:

**Forward Shift (SAR → RSA):**
- First step receives a placeholder reward (typically 0 or from initial state)
- Last step's reward is preserved as the terminal reward
- Terminal flags (`is_last`, `is_terminal`) remain unchanged

**Backward Shift (RSA → SAR):**
- First step's reward is lost (or moved to a special initial reward field)
- Last step requires generating a final reward value
- More complex and less commonly used

### Performance Characteristics

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| `shift_keys()` | O(n) | Linear scan through dataset with lookahead/lookbehind buffering |
| `add_alignment_to_step()` | O(1) | Simple dictionary field addition, applied per-step |

The `shift_keys()` operation uses TensorFlow's dataset windowing or stateful operations to efficiently access adjacent steps without materializing the entire dataset in memory.

### Interaction with Batching

Alignment operations should typically be performed **before** batching operations:

```python
# Correct order
steps = load_steps()
steps = rlds.transformations.shift_keys(steps, ['reward'], 1)  # Align first
batched = rlds.transformations.batch(steps, size=32)  # Then batch

# Incorrect - shifting after batching is more complex
batched = rlds.transformations.batch(steps, size=32)
# shift_keys() expects unbatched steps
```

This ordering simplifies implementation and ensures consistent behavior across episode boundaries.

Sources: [docs/transformations.md:16-23]()

## API Summary

The alignment operations are exported from the main transformations module:

| Symbol | Type | Source Module | Description |
|--------|------|---------------|-------------|
| `shift_keys` | Function | `rlds.transformations.alignment` | Shifts field positions in step sequence |
| `add_alignment_to_step` | Function | `rlds.transformations.alignment` | Adds alignment metadata to step |
| `AlignmentType` | Enum/Constants | `rlds.transformations.alignment` | Defines alignment type constants |

**Import Path:**
```python
from rlds.transformations import shift_keys, add_alignment_to_step, AlignmentType
```

All alignment functions are re-exported through [rlds/transformations/__init__.py:18-20]() for convenient access.

Sources: [rlds/transformations/__init__.py:18-20]()

---

# Page: TFDS Integration

# TFDS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/examples.md](docs/examples.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [docs/tfds-add.md](docs/tfds-add.md)

</details>



## Purpose and Scope

This document explains how RLDS integrates with TensorFlow Datasets (TFDS) to provide persistent storage, cataloging, and efficient loading of episodic reinforcement learning datasets. The TFDS integration layer enables RLDS-compliant datasets to be written to disk in TFDS format and subsequently loaded as `tf.data.Dataset` objects for training and analysis.

For information about the core RLDS data structures being stored, see [Data Structures](#3.1). For guidance on creating datasets from scratch, see [Creating Datasets](#4). For loading and transforming datasets once loaded, see [Data Transformations](#5).

**Sources:** [README.md:1-224](), [docs/tfds-add.md:1-71](), Diagram 1, Diagram 4

---

## Overview of TFDS Integration Layer

The TFDS integration layer consists of two primary modules that enable bidirectional data flow between RLDS format and TFDS storage:

```mermaid
graph TB
    subgraph "rlds.tfds Package"
        ConfigGen["config_generator.py<br/>generate_config_from_spec()<br/>extract_feature_from_data()"]
        EpWriter["episode_writer.py<br/>EpisodeWriter class<br/>add_episode()<br/>add_episode_to_split()"]
    end
    
    subgraph "Input Data"
        RLDSEps["RLDS Episodes<br/>rlds_types.Episode<br/>rlds_types.Step"]
        DataSpec["Data Specifications<br/>tf.data.DatasetSpec<br/>Feature descriptions"]
    end
    
    subgraph "TFDS Storage Layer"
        TFDSConfig["DatasetConfig<br/>tfds.core.DatasetInfo<br/>FeatureConnector specs"]
        TFRecords["TFRecord Shards<br/>episode_000000.tfrecord<br/>episode_000001.tfrecord"]
        Metadata["dataset_info.json<br/>features.json"]
    end
    
    subgraph "Loading APIs"
        BuilderDir["tfds.builder_from_directory()"]
        BuilderDirs["tfds.builder_from_directories()"]
        TFDSLoad["tfds.load()"]
    end
    
    subgraph "Output"
        Dataset["tf.data.Dataset<br/>Nested episodes and steps"]
    end
    
    RLDSEps --> ConfigGen
    DataSpec --> ConfigGen
    ConfigGen --> TFDSConfig
    
    RLDSEps --> EpWriter
    TFDSConfig --> EpWriter
    EpWriter --> TFRecords
    EpWriter --> Metadata
    
    TFRecords --> BuilderDir
    TFRecords --> BuilderDirs
    Metadata --> BuilderDir
    Metadata --> BuilderDirs
    Metadata --> TFDSLoad
    
    BuilderDir --> Dataset
    BuilderDirs --> Dataset
    TFDSLoad --> Dataset
```

**TFDS Integration Components**

| Component | Module | Primary Functions | Purpose |
|-----------|--------|------------------|---------|
| Config Generator | `rlds/tfds/config_generator.py` | `generate_config_from_spec()`<br/>`extract_feature_from_data()` | Automatically infer TFDS configuration from RLDS data specifications |
| Episode Writer | `rlds/tfds/episode_writer.py` | `EpisodeWriter.add_episode()`<br/>`EpisodeWriter.add_episode_to_split()` | Write RLDS episodes to TFDS format with automatic sharding |

**Sources:** [rlds/tfds/config_generator.py](), [rlds/tfds/episode_writer.py](), Diagram 2, Diagram 4

---

## Configuration Generation

### Automatic Config Generation

TFDS requires a `DatasetConfig` object that describes the structure and types of all features in a dataset. The `config_generator` module automates this process by inspecting RLDS episode data and generating appropriate TFDS feature specifications.

```mermaid
graph LR
    subgraph "Input Sources"
        EpisodeDS["Episode Dataset<br/>tf.data.Dataset"]
        DatasetSpec["DatasetSpec<br/>from dataset.element_spec"]
        ManualSpec["Manual Specification<br/>Dict of feature specs"]
    end
    
    subgraph "config_generator Functions"
        ExtractFeature["extract_feature_from_data()<br/>Analyzes actual data samples"]
        GenConfig["generate_config_from_spec()<br/>Converts spec to TFDS config"]
    end
    
    subgraph "Output"
        TFDSConfig["DatasetConfig<br/>episode_metadata_feature<br/>step_metadata_feature<br/>FeatureConnectors"]
    end
    
    EpisodeDS --> ExtractFeature
    DatasetSpec --> GenConfig
    ManualSpec --> GenConfig
    ExtractFeature --> TFDSConfig
    GenConfig --> TFDSConfig
```

**Key Functions in config_generator.py**

The `generate_config_from_spec()` function converts a TensorFlow dataset specification into TFDS-compatible feature connectors:

```python
# Typical usage pattern (not actual code)
dataset_spec = dataset.element_spec
config = rlds.tfds.generate_config_from_spec(dataset_spec)
```

The function handles:
- Nested dictionaries representing episodes and steps
- Variable-length sequences (steps within episodes)
- Standard RLDS fields: `OBSERVATION`, `ACTION`, `REWARD`, `DISCOUNT`, `IS_FIRST`, `IS_LAST`, `IS_TERMINAL`
- Custom metadata fields
- Tensor shape and dtype inference

**Sources:** [rlds/tfds/config_generator.py](), [docs/tfds-add.md:24-31]()

### Feature Extraction from Data

When data specifications are not readily available, `extract_feature_from_data()` inspects actual episode samples to infer the structure:

```mermaid
graph TB
    SampleEps["Sample Episode<br/>from dataset.take(1)"]
    
    subgraph "extract_feature_from_data()"
        InspectMeta["Inspect Episode Metadata<br/>episode_id, agent_id, etc."]
        InspectSteps["Iterate Through Steps<br/>observation, action, reward"]
        InferTypes["Infer Tensor Shapes<br/>and dtypes"]
        BuildFeatures["Build Feature Dictionary<br/>tfds.features.FeaturesDict"]
    end
    
    FeatureDict["Complete Feature Specification<br/>Ready for DatasetConfig"]
    
    SampleEps --> InspectMeta
    SampleEps --> InspectSteps
    InspectMeta --> InferTypes
    InspectSteps --> InferTypes
    InferTypes --> BuildFeatures
    BuildFeatures --> FeatureDict
```

This function is particularly useful when:
- Converting existing datasets without explicit specifications
- Prototyping new dataset formats
- Validating that recorded data matches expectations

**Sources:** [rlds/tfds/config_generator.py](), [docs/tfds-add.md:8-31]()

---

## Writing Episodes to TFDS

### EpisodeWriter API

The `EpisodeWriter` class provides the primary interface for persisting RLDS episodes in TFDS format. It handles all low-level details of TFDS writing, including sharding, serialization, and metadata generation.

```mermaid
graph TB
    subgraph "Initialization"
        DataSpec["Dataset Specification<br/>or DatasetConfig"]
        OutputPath["Output Directory Path<br/>e.g., /tmp/my_dataset"]
        WriterInit["EpisodeWriter.__init__()<br/>config, data_directory"]
    end
    
    subgraph "EpisodeWriter Instance"
        Writer["EpisodeWriter Object"]
        SeqWriter["SequentialWriter<br/>(TFDS internal)"]
        ShardTracker["Shard Tracker<br/>Current file index"]
    end
    
    subgraph "Writing Operations"
        AddEp["add_episode(episode)<br/>Write single episode"]
        AddSplit["add_episode_to_split(episode, split)<br/>Write to specific split"]
        Flush["flush()<br/>Complete current shard"]
        Close["close()<br/>Finalize dataset"]
    end
    
    subgraph "Output Files"
        Shard1["episode_000000.tfrecord"]
        Shard2["episode_000001.tfrecord"]
        Metadata["dataset_info.json"]
        Features["features.json"]
    end
    
    DataSpec --> WriterInit
    OutputPath --> WriterInit
    WriterInit --> Writer
    Writer --> SeqWriter
    Writer --> ShardTracker
    
    Writer --> AddEp
    Writer --> AddSplit
    Writer --> Flush
    Writer --> Close
    
    AddEp --> Shard1
    AddSplit --> Shard2
    Flush --> Shard1
    Close --> Metadata
    Close --> Features
```

**Basic Usage Pattern**

Creating and writing episodes to TFDS:

```python
# Pattern shown in documentation (not actual code)
writer = rlds.tfds.EpisodeWriter(
    config=dataset_config,
    data_directory='/path/to/output',
)

for episode in episode_generator:
    writer.add_episode(episode)

writer.close()
```

**Sources:** [rlds/tfds/episode_writer.py](), [docs/tfds-add.md:24-31](), [README.md:130-145]()

### Shard Management

TFDS automatically splits large datasets into multiple shard files to optimize reading performance and enable parallel processing. The `EpisodeWriter` manages this transparently:

**Sharding Behavior**

| Aspect | Behavior |
|--------|----------|
| File naming | `episode_000000.tfrecord`, `episode_000001.tfrecord`, etc. |
| Shard size | Automatically determined based on episode count and size |
| Episode placement | Episodes are not split across shards (atomic units) |
| Ordering | Episodes maintain insertion order within shards |

**Sources:** [rlds/tfds/episode_writer.py](), Diagram 4

### Write Workflows

Three common patterns for writing RLDS data to TFDS:

```mermaid
graph TB
    subgraph "Pattern 1: Direct EnvLogger Write"
        Env1["Environment"]
        EnvLogger1["EnvLogger<br/>with TFDS backend"]
        TFDS1["TFDS Shards<br/>(direct write)"]
        
        Env1 --> EnvLogger1
        EnvLogger1 -.-> TFDS1
    end
    
    subgraph "Pattern 2: Two-Stage with EpisodeWriter"
        Env2["Environment"]
        EnvLogger2["EnvLogger<br/>with Riegeli backend"]
        RiegeliFiles["Riegeli Files"]
        EpWriter2["EpisodeWriter"]
        TFDS2["TFDS Shards"]
        
        Env2 --> EnvLogger2
        EnvLogger2 --> RiegeliFiles
        RiegeliFiles --> EpWriter2
        EpWriter2 --> TFDS2
    end
    
    subgraph "Pattern 3: Manual Conversion"
        ExistingData["Existing Dataset<br/>(D4RL, custom format)"]
        Converter["Custom Converter<br/>To RLDS format"]
        ConfigGen3["config_generator"]
        EpWriter3["EpisodeWriter"]
        TFDS3["TFDS Shards"]
        
        ExistingData --> Converter
        Converter --> ConfigGen3
        ConfigGen3 --> EpWriter3
        Converter --> EpWriter3
        EpWriter3 --> TFDS3
    end
```

**Pattern 1: Direct EnvLogger Write** - EnvLogger with TFDS backend writes directly to TFDS format during environment interaction. This is the recommended approach for new datasets.

**Pattern 2: Two-Stage Write** - EnvLogger first writes to Riegeli format, then `EpisodeWriter` converts to TFDS. Useful when post-processing or filtering is needed before final storage.

**Pattern 3: Manual Conversion** - Custom code reads existing datasets, converts to RLDS format, and uses `EpisodeWriter` to persist to TFDS. Required for integrating external datasets.

**Sources:** [README.md:130-145](), [docs/tfds-add.md:1-71](), [rlds/tfds/episode_writer.py]()

---

## Loading Datasets

### Loading from Local Directories

For datasets stored locally (e.g., generated by EnvLogger with TFDS backend), use `tfds.builder_from_directory()`:

```mermaid
graph LR
    subgraph "Local Storage"
        DataDir["Dataset Directory<br/>/path/to/dataset"]
        Shards["TFRecord Shards<br/>episode_*.tfrecord"]
        Meta["Metadata Files<br/>dataset_info.json"]
    end
    
    subgraph "Loading API"
        BuilderDir["tfds.builder_from_directory()<br/>path"]
        Builder["DatasetBuilder Object"]
        AsDataset["builder.as_dataset()<br/>split='all'"]
    end
    
    subgraph "Output"
        TFDataset["tf.data.Dataset<br/>Episodes with nested steps"]
    end
    
    DataDir --> BuilderDir
    Shards --> BuilderDir
    Meta --> BuilderDir
    BuilderDir --> Builder
    Builder --> AsDataset
    AsDataset --> TFDataset
```

**Usage Example Pattern:**

```python
# Loading from local directory (pattern from docs)
builder = tfds.builder_from_directory('/path/to/dataset')
dataset = builder.as_dataset(split='all')

# Iterate over episodes
for episode in dataset:
    steps = episode[rlds.STEPS]
    # Process steps...
```

**Sources:** [README.md:183-199](), [docs/tfds-add.md:42-44]()

### Loading from TFDS Catalog

For datasets published to the TFDS catalog (e.g., D4RL, RL Unplugged), use `tfds.load()`:

```mermaid
graph LR
    subgraph "TFDS Catalog"
        CatalogDS["Published Dataset<br/>d4rl_mujoco_halfcheetah"]
        RemoteShards["Remote Storage<br/>GCS or public mirror"]
    end
    
    subgraph "Loading API"
        TFDSLoad["tfds.load()<br/>dataset_name, split"]
        Download["Download & Cache<br/>Local TFDS cache"]
    end
    
    subgraph "Output"
        TFDataset["tf.data.Dataset<br/>Episodes with nested steps"]
    end
    
    CatalogDS --> TFDSLoad
    RemoteShards --> TFDSLoad
    TFDSLoad --> Download
    Download --> TFDataset
```

**Usage Example Pattern:**

```python
# Loading from TFDS catalog (pattern from docs)
dataset = tfds.load('d4rl_mujoco_halfcheetah/v0-medium', split='train')

for episode in dataset:
    # Process episode...
```

**Sources:** [README.md:200-211](), Diagram 4

### Loading Multiple Datasets

The `tfds.builder_from_directories()` function enables loading and concatenating multiple dataset directories:

```mermaid
graph TB
    subgraph "Multiple Dataset Directories"
        Dir1["Dataset 1<br/>/path/to/dataset1"]
        Dir2["Dataset 2<br/>/path/to/dataset2"]
        Dir3["Dataset 3<br/>/path/to/dataset3"]
    end
    
    subgraph "Loading API"
        BuilderDirs["tfds.builder_from_directories()<br/>[paths]"]
        MergedBuilder["Merged DatasetBuilder"]
        AsDataset["builder.as_dataset()<br/>split='all'"]
    end
    
    subgraph "Output"
        CombinedDS["Combined tf.data.Dataset<br/>Episodes from all sources"]
    end
    
    Dir1 --> BuilderDirs
    Dir2 --> BuilderDirs
    Dir3 --> BuilderDirs
    BuilderDirs --> MergedBuilder
    MergedBuilder --> AsDataset
    AsDataset --> CombinedDS
```

**Usage Example Pattern:**

```python
# Merging multiple datasets (pattern from docs)
paths = ['/path/to/dataset1', '/path/to/dataset2', '/path/to/dataset3']
builder = tfds.builder_from_directories(paths)
dataset = builder.as_dataset(split='all')
```

This is useful for:
- Combining data collected from multiple sessions
- Merging datasets with different agents or environments
- Creating mixed-quality training datasets

**Sources:** [README.md:191-198](), Diagram 4

---

## Integration Patterns

### End-to-End Workflow

Complete data lifecycle from generation through storage to consumption:

```mermaid
graph TB
    subgraph "1. Data Generation"
        Env["RL Environment<br/>dm_env interface"]
        Agent["Agent Policy"]
        EnvLogger["EnvLogger<br/>TFDS backend enabled"]
    end
    
    subgraph "2. RLDS Format Validation"
        RLDSTypes["rlds_types validation<br/>Episode and Step structure"]
    end
    
    subgraph "3. TFDS Storage"
        ConfigGen["config_generator<br/>Auto-infer configuration"]
        DirectWrite["Direct TFDS Write<br/>(if using TFDS backend)"]
        EpWriter["EpisodeWriter<br/>(if converting)"]
        TFDSFiles["TFDS Shards<br/>episode_*.tfrecord"]
    end
    
    subgraph "4. Loading & Processing"
        Loader["tfds.builder_from_directory()<br/>or tfds.load()"]
        Dataset["tf.data.Dataset"]
        Transform["rlds.transformations<br/>Data processing"]
    end
    
    subgraph "5. Consumption"
        Training["ML Training Pipeline"]
        Analysis["Dataset Analysis"]
    end
    
    Env --> Agent
    Agent --> EnvLogger
    EnvLogger --> RLDSTypes
    
    RLDSTypes --> ConfigGen
    ConfigGen --> DirectWrite
    ConfigGen --> EpWriter
    DirectWrite --> TFDSFiles
    EpWriter --> TFDSFiles
    
    TFDSFiles --> Loader
    Loader --> Dataset
    Dataset --> Transform
    
    Transform --> Training
    Transform --> Analysis
```

**Workflow Stages:**

1. **Data Generation** - Environment interactions recorded by EnvLogger
2. **RLDS Validation** - Data conforms to RLDS episode/step structure
3. **TFDS Storage** - Configuration generated, episodes written to shards
4. **Loading & Processing** - Dataset loaded and transformed as needed
5. **Consumption** - Used for training or analysis

**Sources:** [README.md:118-224](), Diagram 1, Diagram 4

### EnvLogger Direct Write

The recommended pattern using EnvLogger with TFDS backend:

```python
# Pattern from documentation (not actual code)
import envlogger
import rlds

env = envlogger.EnvLogger(
    environment=base_environment,
    data_directory='/tmp/my_dataset',
    # TFDS backend writes directly to TFDS format
)

# Interact with environment
timestep = env.reset()
while not timestep.last():
    action = agent.select_action(timestep.observation)
    timestep = env.step(action)

# Data is automatically written to TFDS format
```

Later, load the data:

```python
# Load the dataset
dataset = tfds.builder_from_directory('/tmp/my_dataset').as_dataset(split='all')
```

**Sources:** [README.md:130-145](), [README.md:183-198]()

### Manual Dataset Conversion

For converting existing datasets to RLDS/TFDS format:

```mermaid
graph TB
    subgraph "Source Data"
        ExistData["Existing Dataset<br/>D4RL, custom format"]
        ReadFunc["Custom Reader<br/>Parse source format"]
    end
    
    subgraph "Convert to RLDS"
        BuildEp["Build Episode Dict<br/>rlds.build_episode()"]
        BuildStep["Build Step Dicts<br/>rlds.build_step()"]
        ValidateRLDS["Validate RLDS Structure<br/>Required fields present"]
    end
    
    subgraph "Generate Configuration"
        SampleEps["Sample Episodes<br/>For inspection"]
        ConfigGen["config_generator.extract_feature_from_data()"]
        DatasetConfig["DatasetConfig Object"]
    end
    
    subgraph "Write to TFDS"
        EpWriter["EpisodeWriter<br/>Initialized with config"]
        WriteLoop["Iterate and Write<br/>writer.add_episode()"]
        CloseWriter["writer.close()"]
    end
    
    subgraph "Output"
        TFDSShards["TFDS Shards<br/>Ready to load"]
    end
    
    ExistData --> ReadFunc
    ReadFunc --> BuildEp
    ReadFunc --> BuildStep
    BuildEp --> ValidateRLDS
    BuildStep --> ValidateRLDS
    
    ValidateRLDS --> SampleEps
    SampleEps --> ConfigGen
    ConfigGen --> DatasetConfig
    
    DatasetConfig --> EpWriter
    ValidateRLDS --> WriteLoop
    WriteLoop --> CloseWriter
    EpWriter --> WriteLoop
    
    CloseWriter --> TFDSShards
```

**Key Steps:**

1. **Read Source Data** - Parse the existing dataset format
2. **Convert to RLDS** - Transform to episode/step dictionaries using `rlds.build_episode()` and `rlds.build_step()`
3. **Generate Config** - Use `extract_feature_from_data()` to auto-generate TFDS configuration
4. **Write to TFDS** - Use `EpisodeWriter` to persist in TFDS format
5. **Verify** - Load with `tfds.builder_from_directory()` to validate

**Sources:** [docs/tfds-add.md:1-71](), [rlds/tfds/config_generator.py](), [rlds/tfds/episode_writer.py]()

---

## Special Considerations

### Loading Steps as Batched Sequences

By default, TFDS loads episodes with steps as nested `tf.data.Dataset` objects. To load steps as batched tensors instead:

```python
# Using SkipDecoding to load steps as batches
ds = tfds.load(
    'd4rl_mujoco_halfcheetah/v0-medium',
    decoders={rlds.STEPS: tfds.decode.SkipDecoding()},
    split='train'
)

# Convert back to dataset when needed
for episode in ds:
    step_dataset = tf.data.Dataset.from_tensor_slices(episode[rlds.STEPS])
```

This approach can improve performance when:
- Processing entire episodes at once
- Computing episode-level statistics
- Using frameworks that prefer batched inputs

**Sources:** [README.md:299-321]()

### Dataset Splits

TFDS supports standard dataset splits (`train`, `test`, `validation`). When writing episodes:

```python
# Writing to specific splits
writer.add_episode_to_split(episode, split='train')
writer.add_episode_to_split(test_episode, split='test')
```

When loading:

```python
# Load specific split
train_ds = builder.as_dataset(split='train')
test_ds = builder.as_dataset(split='test')

# Load all splits
all_ds = builder.as_dataset(split='all')
```

**Sources:** [rlds/tfds/episode_writer.py](), Diagram 4

### Performance and Memory

For datasets with large episodes, configure TFDS read options to control memory usage:

```python
# Control parallel reading to manage memory
read_config = tfds.ReadConfig(
    num_parallel_calls_for_decode=4,
    num_parallel_calls_for_interleave_files=2,
)

dataset = builder.as_dataset(
    split='all',
    read_config=read_config
)
```

**Sources:** [README.md:292-298]()

---

## Adding Datasets to TFDS Catalog

To publish a dataset to the public TFDS catalog (making it available via `tfds.load()`), follow the TFDS contribution process:

1. **Create Dataset Builder Class** - Implement `tfds.core.DatasetBuilder` with RLDS structure
2. **Add to TFDS Repository** - Submit pull request to tensorflow-datasets repository
3. **Generate Dataset** - Run `download_and_prepare` to create TFDS shards
4. **Documentation** - Add dataset card and examples

For detailed instructions, see [Adding Datasets to TFDS](#4.3) and the external [TFDS documentation](https://www.tensorflow.org/datasets/add_dataset).

**Sources:** [docs/tfds-add.md:55-71](), [README.md:219-223]()

---

# Page: Configuration Generation

# Configuration Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [docs/tfds-add.md](docs/tfds-add.md)
- [rlds/tfds/__init__.py](rlds/tfds/__init__.py)
- [rlds/tfds/config_generator.py](rlds/tfds/config_generator.py)
- [rlds/tfds/config_generator_test.py](rlds/tfds/config_generator_test.py)

</details>



## Purpose and Scope

This document covers the automatic generation of TensorFlow Datasets (TFDS) configurations from RLDS episode specifications. Configuration generation eliminates the need to manually define TFDS `DatasetConfig` objects by automatically inferring the appropriate TFDS feature types from existing RLDS data structures.

For information about writing episodes using generated configurations, see [Writing Episodes to TFDS](#6.2). For loading datasets, see [Loading Datasets](#6.3).

**Sources:** [rlds/tfds/config_generator.py:1-229]()

## Overview

TFDS requires a `DatasetConfig` object to define the structure and types of data in a dataset. Manually creating these configurations is error-prone and time-consuming, especially for datasets with complex nested structures. The configuration generator automates this process by:

1. Analyzing an RLDS episode specification (typically from `tf.data.Dataset.element_spec`)
2. Detecting appropriate TFDS feature types for each field
3. Generating a complete `DatasetConfig` ready for use with `EpisodeWriter`

The generator handles special cases such as image detection, scalar squeezing, and nested data structures, ensuring the resulting configuration accurately represents the dataset.

**Sources:** [rlds/tfds/config_generator.py:173-228](), [docs/tfds-add.md:22-31]()

## Configuration Generation Workflow

```mermaid
graph TB
    EpisodeSpec["Episode Specification<br/>(tf.TensorSpec)"]
    GenConfig["generate_config_from_spec()"]
    ExtractEpisode["Extract Episode Metadata"]
    ExtractSteps["Extract Step Fields"]
    ExtractFeature["extract_feature_from_data()"]
    
    subgraph "Feature Detection Process"
        CheckImage["_is_image():<br/>Check for image data"]
        CheckScalar["_is_scalar():<br/>Check for scalar values"]
        CheckDict["Check for dict:<br/>Create FeaturesDict"]
        CheckList["Check for list:<br/>Create Sequence"]
        CreateFeature["Create TFDS Feature:<br/>Image, Tensor, Scalar, Text"]
    end
    
    DatasetConfig["tfds.rlds.rlds_base.DatasetConfig"]
    
    EpisodeSpec --> GenConfig
    GenConfig --> ExtractEpisode
    GenConfig --> ExtractSteps
    
    ExtractEpisode --> ExtractFeature
    ExtractSteps --> ExtractFeature
    
    ExtractFeature --> CheckDict
    ExtractFeature --> CheckList
    ExtractFeature --> CheckImage
    ExtractFeature --> CheckScalar
    
    CheckDict --> CreateFeature
    CheckList --> CreateFeature
    CheckImage --> CreateFeature
    CheckScalar --> CreateFeature
    
    CreateFeature --> DatasetConfig
    
    ExtractEpisode --> DatasetConfig
    ExtractSteps --> DatasetConfig
```

**Diagram: Configuration Generation Pipeline**

The workflow extracts episode metadata and step fields separately, then recursively processes each field through `extract_feature_from_data()` to determine appropriate TFDS feature types.

**Sources:** [rlds/tfds/config_generator.py:173-228]()

## Primary Functions

### generate_config_from_spec()

```mermaid
graph LR
    Input["episode_spec:<br/>tf.TensorSpec"]
    Function["generate_config_from_spec()"]
    
    subgraph "Parameters"
        Name["name: str<br/>Config name"]
        UseImages["use_images: bool<br/>Detect images"]
        Encoding["image_encoding: str<br/>png/jpeg"]
    end
    
    subgraph "Processing"
        SplitMeta["Split episode metadata<br/>from steps"]
        ProcessMeta["Process metadata fields<br/>(exclude 'steps')"]
        ProcessSteps["Process step fields<br/>(OBSERVATION, ACTION, etc.)"]
        SeparateStepMeta["Separate standard fields<br/>from step metadata"]
    end
    
    Output["DatasetConfig:<br/>observation_info<br/>action_info<br/>reward_info<br/>discount_info<br/>episode_metadata_info<br/>step_metadata_info"]
    
    Input --> Function
    Name --> Function
    UseImages --> Function
    Encoding --> Function
    
    Function --> SplitMeta
    SplitMeta --> ProcessMeta
    SplitMeta --> ProcessSteps
    ProcessSteps --> SeparateStepMeta
    
    ProcessMeta --> Output
    SeparateStepMeta --> Output
```

**Diagram: generate_config_from_spec() Function Flow**

The `generate_config_from_spec()` function is the main entry point for configuration generation. It accepts an episode specification and returns a complete `DatasetConfig` object.

**Function Signature:** [rlds/tfds/config_generator.py:173-177]()

**Parameters:**
- `episode_spec`: RLDS episode specification as a `tf.TensorSpec`, typically obtained from `dataset.element_spec`
- `name`: Name for the generated configuration (default: `'default_config'`)
- `use_images`: Whether to detect and encode image data (default: `True`)
- `image_encoding`: Encoding format for detected images (default: `'png'`)

**Processing Logic:**

1. **Extract Episode Metadata** [rlds/tfds/config_generator.py:194-199](): Processes all fields in `episode_spec` except `rlds_types.STEPS`, converting them to TFDS features

2. **Extract Step Specification** [rlds/tfds/config_generator.py:202](): Gets the element specification from the steps dataset

3. **Separate Standard Step Fields** [rlds/tfds/config_generator.py:209-213](): Extracts `DISCOUNT` field separately since it's optional

4. **Extract Step Metadata** [rlds/tfds/config_generator.py:203-207](): Processes step fields that are not standard RLDS keys (defined in `_STEP_KEYS`)

5. **Build DatasetConfig** [rlds/tfds/config_generator.py:216-227](): Constructs the final configuration with separate fields for:
   - `observation_info`: OBSERVATION field type
   - `action_info`: ACTION field type
   - `reward_info`: REWARD field type
   - `discount_info`: DISCOUNT field type (optional)
   - `episode_metadata_info`: Non-step fields from episode
   - `step_metadata_info`: Non-standard fields from steps

**Sources:** [rlds/tfds/config_generator.py:173-228]()

### extract_feature_from_data()

The `extract_feature_from_data()` function recursively processes data structures to infer appropriate TFDS feature types.

**Function Signature:** [rlds/tfds/config_generator.py:86-94]()

**Parameters:**
- `data`: Input data (nested dict, list, tensor, or scalar)
- `use_images`: Enable image detection
- `image_encoding`: Encoding for detected images
- `field_name`: Field name for image detection heuristics
- `squeeze_scalars`: Treat shape `(1,)` arrays as scalars (default: `True`)
- `convert_tuple_to_list`: Convert tuples to lists (default: `False`)
- `tensor_encoding`: Internal encoding for tensors (default: `tfds.features.Encoding.ZLIB`)

**Return Value:** TFDS feature structure matching the input data structure

**Sources:** [rlds/tfds/config_generator.py:86-169]()

## Data Type Detection Logic

### Detection Priority Flow

```mermaid
graph TB
    Input["Data Input"]
    
    CheckDict{"Is dict?"}
    CheckTuple{"Is tuple?"}
    CheckList{"Is list?"}
    CheckImage{"Is image?<br/>(if use_images)"}
    CheckScalar{"Is scalar?"}
    CheckString{"Is string dtype?"}
    
    FeaturesDict["tfds.features.FeaturesDict<br/>Recursive processing"]
    Sequence["tfds.features.Sequence<br/>Process first element"]
    Image["tfds.features.Image<br/>with encoding_format"]
    ScalarType["tf.as_dtype(data.dtype)<br/>TensorFlow scalar"]
    Text["tfds.features.Text<br/>String feature"]
    Tensor["tfds.features.Tensor<br/>shape, dtype, encoding"]
    
    TupleError["ValueError:<br/>Tuples not supported"]
    EmptyError["ValueError:<br/>Empty list/tuple"]
    
    Input --> CheckDict
    CheckDict -->|Yes| FeaturesDict
    CheckDict -->|No| CheckTuple
    
    CheckTuple -->|Yes| CheckConvert{"convert_tuple_to_list?"}
    CheckConvert -->|No| TupleError
    CheckConvert -->|Yes| CheckEmpty1{"Empty?"}
    CheckEmpty1 -->|Yes| EmptyError
    CheckEmpty1 -->|No| Sequence
    
    CheckTuple -->|No| CheckList
    CheckList -->|Yes| CheckEmpty2{"Empty?"}
    CheckEmpty2 -->|Yes| EmptyError
    CheckEmpty2 -->|No| Sequence
    
    CheckList -->|No| CheckImage
    CheckImage -->|Yes| Image
    CheckImage -->|No| CheckScalar
    
    CheckScalar -->|Yes| ScalarType
    CheckScalar -->|No| CheckString
    
    CheckString -->|Yes| Text
    CheckString -->|No| Tensor
```

**Diagram: Data Type Detection Decision Tree**

The function applies detection rules in priority order to determine the appropriate TFDS feature type.

**Sources:** [rlds/tfds/config_generator.py:86-169]()

### Dictionary Structures

When the input is a dictionary, the function creates a `tfds.features.FeaturesDict` and recursively processes each value:

```python
# From config_generator.py lines 118-123
if isinstance(data, dict):
    return tfds.features.FeaturesDict({
        k: extract_feature_from_data(data[k], use_images, image_encoding, k,
                                     squeeze_scalars, convert_tuple_to_list)
        for k in data
    })
```

Each dictionary value is processed independently with its key name passed as `field_name` for image detection.

**Sources:** [rlds/tfds/config_generator.py:118-123]()

### Lists and Sequences

Lists are converted to `tfds.features.Sequence`, with the feature type inferred from the first element:

```python
# From config_generator.py lines 138-148
elif isinstance(data, list):
    if not data:
        raise ValueError('Trying to extract the type of an empty list.')
    feature = extract_feature_from_data(data[0], use_images, image_encoding,
                                        field_name, squeeze_scalars,
                                        convert_tuple_to_list,
                                        tensor_encoding=tensor_encoding)
    return tfds.features.Sequence(feature=feature)
```

**Important:** All elements in a list are assumed to have the same type. The function only checks the first element. Empty lists raise a `ValueError`.

Tuples are not natively supported by TFDS. Set `convert_tuple_to_list=True` to automatically convert tuples to lists, otherwise a `ValueError` is raised.

**Sources:** [rlds/tfds/config_generator.py:124-148]()

### Image Detection

The `_is_image()` helper function determines if data should be encoded as an image based on multiple criteria:

**Detection Criteria Table:**

| Criterion | Check | Requirement |
|-----------|-------|-------------|
| Field name | `'image'` or `'Image'` in `field_name` | Required |
| Encoding validity | Valid TFDS image encoding | Required |
| Shape | 3 or 4 dimensions (RGB/RGBA or GIF) | For non-scalars |
| Dtype | `uint8` or `string` (encoded) | Required |
| Channels | Last dimension == 1 (for float32) | Special case |

**String Images:** Scalar string values (e.g., PNG-encoded) are detected as images if the field name contains "image" or "Image".

**Example Detection Logic:**

```python
# From config_generator.py lines 32-59
def _is_image(data: tf.Tensor, field_name: Optional[str],
              image_encoding: str) -> bool:
  if not field_name or not('image' in field_name or 'Image' in field_name):
    return False
  # Validate encoding format
  # Check shape constraints
  # Validate dtype
```

When detected as an image:
- Scalars: `tfds.features.Image(encoding_format=image_encoding)` [rlds/tfds/config_generator.py:153]()
- Non-scalars: `tfds.features.Image(shape=data.shape, dtype=..., encoding_format=...)` [rlds/tfds/config_generator.py:155-158]()

**Sources:** [rlds/tfds/config_generator.py:32-59](), [rlds/tfds/config_generator.py:149-159]()

### Scalars

The `_is_scalar()` function determines if data should be treated as a scalar:

**Scalar Detection:**

| `squeeze_scalars` | Shape `()` | Shape `(1,)` | Result |
|-------------------|------------|--------------|---------|
| `True` | Scalar | Scalar | `tf.as_dtype(data.dtype)` |
| `False` | Scalar | Tensor | `tf.as_dtype()` or `Tensor(shape=(1,))` |

```python
# From config_generator.py lines 62-84
def _is_scalar(data: Union[tf.Tensor, np.ndarray],
               squeeze: bool = True) -> bool:
  if squeeze:
    return data.shape == (1,) or data.shape == tf.TensorShape([]) or not data.shape
  else:
    return data.shape == tf.TensorShape([]) or not data.shape
```

**Sources:** [rlds/tfds/config_generator.py:62-84](), [rlds/tfds/config_generator.py:160-161]()

### String Data

Non-image string data is encoded as `tfds.features.Text()`:

```python
# From config_generator.py lines 162-163
elif tfds.core.utils.dtype_utils.is_string(data.dtype):
    return tfds.features.Text()
```

**Sources:** [rlds/tfds/config_generator.py:162-163]()

### Tensors

All other data becomes `tfds.features.Tensor` with explicit shape and dtype:

```python
# From config_generator.py lines 164-168
else:
    return tfds.features.Tensor(
        shape=data.shape,
        dtype=tf.as_dtype(data.dtype),
        encoding=tensor_encoding)
```

The default encoding is `tfds.features.Encoding.ZLIB` for compression.

**Sources:** [rlds/tfds/config_generator.py:164-168]()

## DatasetConfig Structure

The generated `tfds.rlds.rlds_base.DatasetConfig` object contains the following fields:

```mermaid
graph TB
    Config["DatasetConfig"]
    
    subgraph "Standard Step Fields"
        Obs["observation_info:<br/>TFDS feature for OBSERVATION"]
        Act["action_info:<br/>TFDS feature for ACTION"]
        Rew["reward_info:<br/>TFDS feature for REWARD"]
        Disc["discount_info:<br/>TFDS feature for DISCOUNT<br/>(optional)"]
    end
    
    subgraph "Metadata Fields"
        EpMeta["episode_metadata_info:<br/>Dict of episode-level fields<br/>(e.g., EPISODE_ID, ENVIRONMENT_CONFIG)"]
        StepMeta["step_metadata_info:<br/>Dict of additional step fields<br/>(not in standard RLDS keys)"]
    end
    
    ConfigName["name: str<br/>Configuration identifier"]
    
    Config --> ConfigName
    Config --> Obs
    Config --> Act
    Config --> Rew
    Config --> Disc
    Config --> EpMeta
    Config --> StepMeta
```

**Diagram: DatasetConfig Field Structure**

**Standard Step Fields:**
- `observation_info`: Feature type for `rlds_types.OBSERVATION` [rlds/tfds/config_generator.py:218-219]()
- `action_info`: Feature type for `rlds_types.ACTION` [rlds/tfds/config_generator.py:220-221]()
- `reward_info`: Feature type for `rlds_types.REWARD` [rlds/tfds/config_generator.py:222-223]()
- `discount_info`: Feature type for `rlds_types.DISCOUNT` (optional) [rlds/tfds/config_generator.py:209-224]()

**Metadata Fields:**
- `episode_metadata_info`: Dictionary of features for episode-level metadata [rlds/tfds/config_generator.py:194-199]()
- `step_metadata_info`: Dictionary of features for non-standard step fields [rlds/tfds/config_generator.py:203-207]()

**Standard RLDS Step Keys Excluded from Metadata:**

The following keys defined in `_STEP_KEYS` are handled separately and not included in `step_metadata_info`:
- `rlds_types.OBSERVATION`
- `rlds_types.ACTION`
- `rlds_types.DISCOUNT`
- `rlds_types.REWARD`
- `rlds_types.IS_LAST`
- `rlds_types.IS_FIRST`
- `rlds_types.IS_TERMINAL`

**Sources:** [rlds/tfds/config_generator.py:25-29](), [rlds/tfds/config_generator.py:194-227]()

## Practical Usage Examples

### Basic Configuration Generation

```python
# Example: Generate config from a dataset
import rlds
import tensorflow as tf
import tensorflow_datasets as tfds

# Load an RLDS dataset
dataset = tfds.load('rlu_atari_pong/run_1', split='train')

# Get the episode spec
episode_spec = dataset.element_spec

# Generate configuration
config = rlds.tfds.generate_config_from_spec(
    episode_spec=episode_spec,
    name='my_dataset_config'
)

# The config can now be used with EpisodeWriter
```

**Sources:** [rlds/tfds/__init__.py:18-19]()

### Custom Image Encoding

```python
# Example: Use JPEG encoding for images
config = rlds.tfds.generate_config_from_spec(
    episode_spec=episode_spec,
    name='jpeg_config',
    use_images=True,
    image_encoding='jpeg'  # Use JPEG instead of PNG
)
```

Valid image encodings include: `'png'`, `'jpeg'`, `'bytes'` (see TFDS documentation for complete list).

**Sources:** [rlds/tfds/config_generator.py:173-188]()

### Disabling Image Detection

```python
# Example: Treat all data as tensors (no image encoding)
config = rlds.tfds.generate_config_from_spec(
    episode_spec=episode_spec,
    name='tensor_only_config',
    use_images=False  # Disable image detection
)
```

When `use_images=False`, all uint8 arrays and image-named fields are encoded as regular tensors.

**Sources:** [rlds/tfds/config_generator.py:173-188]()

### Direct Feature Extraction

The `extract_feature_from_data()` function can be used directly for custom processing:

```python
# Example: Extract features from custom data structure
import numpy as np

data = {
    'observation': {
        'image': np.zeros((84, 84, 3), dtype=np.uint8),
        'state': np.array([0.1, 0.2, 0.3])
    },
    'action': np.array([1, 0, 0, 0])
}

features = rlds.tfds.extract_feature_from_data(
    data=data,
    use_images=True,
    image_encoding='png'
)

# Result:
# FeaturesDict({
#     'observation': FeaturesDict({
#         'image': Image(shape=(84, 84, 3), dtype=uint8, encoding='png'),
#         'state': Tensor(shape=(3,), dtype=float64)
#     }),
#     'action': Tensor(shape=(4,), dtype=int64)
# })
```

**Sources:** [rlds/tfds/config_generator.py:86-169]()

## Integration with EpisodeWriter

The generated configuration is typically used with `EpisodeWriter` to persist datasets to TFDS format:

```mermaid
graph LR
    Dataset["RLDS Dataset<br/>(tf.data.Dataset)"]
    GetSpec["dataset.element_spec"]
    GenConfig["generate_config_from_spec()"]
    Config["DatasetConfig"]
    Writer["EpisodeWriter"]
    TFDS["TFDS Format Files"]
    
    Dataset --> GetSpec
    GetSpec --> GenConfig
    GenConfig --> Config
    Config --> Writer
    Dataset --> Writer
    Writer --> TFDS
```

**Diagram: Configuration in TFDS Writing Pipeline**

Example workflow:

```python
# 1. Generate config from existing dataset
config = rlds.tfds.generate_config_from_spec(
    episode_spec=dataset.element_spec,
    name='my_dataset'
)

# 2. Create EpisodeWriter with generated config
from rlds.tfds import EpisodeWriter

writer = EpisodeWriter(
    dataset_config=config,
    data_directory='/path/to/output',
    version='1.0.0'
)

# 3. Write episodes using the config
for episode in dataset:
    writer.add_episode(episode)

writer.close()
```

For detailed information on writing episodes, see [Writing Episodes to TFDS](#6.2).

**Sources:** [docs/tfds-add.md:22-31]()

## Common Configuration Scenarios

### Configuration with Optional Fields

When the dataset has optional fields like `DISCOUNT`:

```python
# Episode spec with optional discount
episode_spec = {
    'steps': tf.data.Dataset.from_tensors({
        'observation': tf.TensorSpec(shape=(4,), dtype=tf.float32),
        'action': tf.TensorSpec(shape=(2,), dtype=tf.int32),
        'reward': tf.TensorSpec(shape=(), dtype=tf.float32),
        # discount is optional
    }).element_spec,
    'episode_id': tf.TensorSpec(shape=(), dtype=tf.int64)
}

config = rlds.tfds.generate_config_from_spec(episode_spec)
# config.discount_info will be None
```

The generator sets `discount_info=None` if `DISCOUNT` is not present in the step specification.

**Sources:** [rlds/tfds/config_generator.py:209-213]()

### Configuration with Custom Metadata

Episode and step metadata fields are automatically included:

```python
# Episode spec with custom metadata
episode_spec = {
    'steps': tf.data.Dataset.from_tensors({
        'observation': ...,
        'action': ...,
        'reward': ...,
        # Custom step metadata
        'step_id': tf.TensorSpec(shape=(), dtype=tf.int64),
        'policy_logits': tf.TensorSpec(shape=(10,), dtype=tf.float32)
    }).element_spec,
    # Custom episode metadata
    'episode_id': tf.TensorSpec(shape=(), dtype=tf.int64),
    'environment_config': tf.TensorSpec(shape=(), dtype=tf.string),
    'episode_return': tf.TensorSpec(shape=(), dtype=tf.float32)
}

config = rlds.tfds.generate_config_from_spec(episode_spec)
# config.episode_metadata_info contains: episode_id, environment_config, episode_return
# config.step_metadata_info contains: step_id, policy_logits
```

**Sources:** [rlds/tfds/config_generator.py:194-207]()

## Error Handling

The configuration generator raises `ValueError` in several cases:

**Empty Collections:**
```python
data = {'empty_list': []}
# Raises: ValueError: Trying to extract the type of an empty list
```

**Unsupported Tuples:**
```python
data = {'tuple_field': (1, 2, 3)}
# Raises: ValueError: Tuples are not supported in TFDS. Use dictionaries or lists instead.
```

**Invalid Image Encoding:**
```python
config = rlds.tfds.generate_config_from_spec(
    episode_spec=spec,
    image_encoding='invalid_format'  # Not a valid TFDS image format
)
# Raises: ValueError during image encoding validation
```

**Sources:** [rlds/tfds/config_generator.py:126-130](), [rlds/tfds/config_generator.py:139-141](), [rlds/tfds/config_generator.py:38-40]()

## Testing and Validation

The configuration generator includes comprehensive tests for various scenarios:

**Test Coverage:**

| Test Case | File Location | Purpose |
|-----------|---------------|---------|
| Image detection from uint8 arrays | [rlds/tfds/config_generator_test.py:37-41]() | Verify image feature creation |
| Tensor fallback | [rlds/tfds/config_generator_test.py:43-47]() | Verify non-images become tensors |
| Scalar image handling | [rlds/tfds/config_generator_test.py:49-53]() | Verify uint8 scalars are not images |
| String image detection | [rlds/tfds/config_generator_test.py:61-65]() | Verify encoded images detected |
| List to Sequence conversion | [rlds/tfds/config_generator_test.py:85-90]() | Verify list handling |
| Tuple rejection | [rlds/tfds/config_generator_test.py:79-83]() | Verify tuple error |
| NumPy array handling | [rlds/tfds/config_generator_test.py:98-104]() | Verify NumPy compatibility |
| Scalar squeezing | [rlds/tfds/config_generator_test.py:106-113]() | Verify shape (1,) handling |

**Sources:** [rlds/tfds/config_generator_test.py:30-126]()

## Summary

The configuration generator provides automatic TFDS configuration creation by:

1. **Analyzing** episode specifications to extract structure
2. **Detecting** appropriate feature types (images, scalars, tensors)
3. **Separating** standard RLDS fields from custom metadata
4. **Generating** complete `DatasetConfig` objects ready for use

This automation eliminates manual configuration errors and simplifies the process of persisting RLDS datasets to TFDS format, enabling researchers to focus on data collection and model training rather than format specification.

**Sources:** [rlds/tfds/config_generator.py:1-229](), [docs/tfds-add.md:1-71]()

---

# Page: Writing Episodes to TFDS

# Writing Episodes to TFDS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [docs/tfds-add.md](docs/tfds-add.md)
- [rlds/tfds/episode_writer.py](rlds/tfds/episode_writer.py)

</details>



## Purpose and Scope

This document explains how to use the `EpisodeWriter` class to persist RLDS-formatted datasets in TensorFlow Datasets (TFDS) format. The `EpisodeWriter` provides a high-level API for writing episodes to disk as TFDS-compatible shards, handling file management, sharding, and split organization automatically.

For information about generating TFDS configurations from RLDS specifications, see [Configuration Generation](#6.1). For loading datasets after they have been written, see [Loading Datasets](#6.3).

## EpisodeWriter Overview

The `EpisodeWriter` class in [rlds/tfds/episode_writer.py:27-108]() serves as the primary interface for writing RLDS episodes to TFDS format. It wraps TFDS's lower-level `SequentialWriter` and manages dataset metadata, file organization, and split handling.

### Architecture

```mermaid
graph TB
    User["User Code"]
    EpWriter["EpisodeWriter<br/>(rlds/tfds/episode_writer.py)"]
    Config["DatasetConfig<br/>(tfds.rlds.rlds_base)"]
    Info["DatasetInfo<br/>(tfds.core.dataset_info)"]
    SeqWriter["SequentialWriter<br/>(tfds.core)"]
    Shards["TFDS Shards<br/>(episode_*.tfrecord)"]
    
    User -->|"create"| EpWriter
    User -->|"provides"| Config
    Config -->|"defines structure"| EpWriter
    
    EpWriter -->|"builds"| Info
    EpWriter -->|"creates"| SeqWriter
    EpWriter -->|"add_episode()"| SeqWriter
    EpWriter -->|"add_episode_to_split()"| SeqWriter
    EpWriter -->|"close()"| SeqWriter
    
    SeqWriter -->|"writes"| Shards
    Info -->|"metadata for"| Shards
```

**Sources:** [rlds/tfds/episode_writer.py:27-108]()

## Constructor Parameters

The `EpisodeWriter.__init__()` method at [rlds/tfds/episode_writer.py:30-78]() accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data_directory` | `str` | Required | Directory path where TFDS shards will be written |
| `ds_config` | `DatasetConfig` | Required | Configuration specifying dataset structure and metadata |
| `max_episodes_per_file` | `int` | `1000` | Maximum number of episodes per shard file |
| `split_name` | `str` or `list[str]` | `'train'` | Name(s) of data splits to create |
| `version` | `str` | `'0.0.1'` | Dataset version in `major.minor.patch` format |
| `overwrite` | `bool` | `True` | If `False`, append to existing dataset; if `True`, overwrite |
| `file_format` | `str` | `'tfrecord'` | File format for shards (`'tfrecord'` or `'array_record'`) |

### DatasetConfig Requirement

The `ds_config` parameter must be a `DatasetConfig` object obtained from [rlds/tfds/config_generator.py](). This configuration defines the feature specifications for observations, actions, rewards, and other fields in the dataset. See [Configuration Generation](#6.1) for details on creating this configuration.

**Sources:** [rlds/tfds/episode_writer.py:30-53]()

## Initialization Process

When an `EpisodeWriter` is instantiated, it performs the following steps:

```mermaid
graph TD
    Start["EpisodeWriter.__init__()"]
    Identity["Create DatasetIdentity<br/>(name, version, data_dir)"]
    BuildInfo["Build DatasetInfo<br/>from ds_config"]
    SetFormat["Set file_format<br/>(tfrecord/array_record)"]
    CreateSeq["Create SequentialWriter<br/>(max_episodes_per_file)"]
    InitSplits["Initialize splits<br/>(fail_if_exists=overwrite)"]
    Log["Log creation message"]
    End["Writer ready"]
    
    Start --> Identity
    Identity --> BuildInfo
    BuildInfo --> SetFormat
    SetFormat --> CreateSeq
    CreateSeq --> InitSplits
    InitSplits --> Log
    Log --> End
```

The initialization creates a `DatasetIdentity` [rlds/tfds/episode_writer.py:56-60](), builds a `DatasetInfo` using `tfds.rlds.rlds_base.build_info()` [rlds/tfds/episode_writer.py:61](), and initializes the underlying `SequentialWriter` [rlds/tfds/episode_writer.py:64-77]().

**Sources:** [rlds/tfds/episode_writer.py:54-78]()

## Writing Episodes

### Single Split Datasets

For datasets with a single split, use the `add_episode()` method [rlds/tfds/episode_writer.py:80-91]():

```mermaid
graph LR
    Episode["rlds_types.Episode"]
    AddEp["add_episode(episode)"]
    Check["Check split_name<br/>is not list"]
    SeqAdd["_sequential_writer<br/>.add_examples()"]
    Shard["Written to shard"]
    
    Episode --> AddEp
    AddEp --> Check
    Check -->|"single split"| SeqAdd
    Check -->|"multi-split"| Error["Raise ValueError"]
    SeqAdd --> Shard
```

The method signature is:
```python
def add_episode(self, episode: rlds_types.Episode) -> None
```

If the writer was configured with multiple splits (via a list of split names), calling `add_episode()` raises a `ValueError` [rlds/tfds/episode_writer.py:86-90]().

**Sources:** [rlds/tfds/episode_writer.py:80-91]()

### Multi-Split Datasets

For datasets with multiple splits (e.g., `train`, `validation`, `test`), use the `add_episode_to_split()` method [rlds/tfds/episode_writer.py:93-104]():

```python
def add_episode_to_split(
    self, 
    episode: rlds_types.Episode, 
    split: str
) -> None
```

This method validates that the specified split name exists in the configured splits [rlds/tfds/episode_writer.py:102-103]() before writing the episode.

### Episode Structure Requirements

Episodes passed to either write method must conform to the `rlds_types.Episode` structure:

```mermaid
graph TB
    Episode["Episode Dictionary"]
    Steps["'steps' key<br/>(tf.data.Dataset)"]
    Meta1["'episode_id' key<br/>(optional)"]
    Meta2["Other metadata keys<br/>(optional)"]
    
    Step["Step Dictionary"]
    Obs["'observation'"]
    Act["'action'"]
    Rew["'reward'"]
    Disc["'is_terminal'"]
    IsFirst["'is_first'"]
    IsLast["'is_last'"]
    
    Episode --> Steps
    Episode --> Meta1
    Episode --> Meta2
    
    Steps -->|"contains"| Step
    Step --> Obs
    Step --> Act
    Step --> Rew
    Step --> Disc
    Step --> IsFirst
    Step --> IsLast
```

The episode structure must match the feature specifications defined in the `DatasetConfig` used during initialization.

**Sources:** [rlds/tfds/episode_writer.py:80-104](), docs/tfds-add.md

## Finalizing the Dataset

After writing all episodes, call the `close()` method [rlds/tfds/episode_writer.py:106-107]() to finalize the dataset:

```python
writer.close()
```

This method calls `_sequential_writer.close_all()` to:
- Flush any remaining episodes to disk
- Write dataset metadata files
- Create the final TFDS directory structure

Failing to call `close()` may result in incomplete or corrupted datasets.

**Sources:** [rlds/tfds/episode_writer.py:106-107]()

## Complete Workflow

### Single Split Example

```mermaid
sequenceDiagram
    participant User
    participant ConfigGen as config_generator
    participant Writer as EpisodeWriter
    participant TFDS as TFDS Storage
    
    User->>ConfigGen: generate_config_from_spec()
    ConfigGen-->>User: DatasetConfig
    
    User->>Writer: __init__(data_dir, ds_config)
    Writer-->>User: writer instance
    
    loop For each episode
        User->>User: Generate/load episode
        User->>Writer: add_episode(episode)
        Writer->>TFDS: Write to shard
    end
    
    User->>Writer: close()
    Writer->>TFDS: Finalize dataset
```

### Multi-Split Example

```mermaid
sequenceDiagram
    participant User
    participant Writer as EpisodeWriter
    participant TFDS as TFDS Storage
    
    User->>Writer: __init__(split_name=['train', 'val', 'test'])
    Writer-->>User: writer instance
    
    loop For train episodes
        User->>Writer: add_episode_to_split(ep, 'train')
        Writer->>TFDS: Write to train shard
    end
    
    loop For val episodes
        User->>Writer: add_episode_to_split(ep, 'val')
        Writer->>TFDS: Write to val shard
    end
    
    loop For test episodes
        User->>Writer: add_episode_to_split(ep, 'test')
        Writer->>TFDS: Write to test shard
    end
    
    User->>Writer: close()
    Writer->>TFDS: Finalize all splits
```

**Sources:** [rlds/tfds/episode_writer.py:27-108]()

## File Organization and Sharding

### Directory Structure

The `EpisodeWriter` creates the following directory structure:

```
data_directory/
├── dataset_info.json
├── features.json
└── version/
    └── split_name/
        ├── episode-000000.tfrecord
        ├── episode-000001.tfrecord
        └── ...
```

### Automatic Sharding

Episodes are automatically distributed across multiple shard files based on the `max_episodes_per_file` parameter [rlds/tfds/episode_writer.py:34]():

```mermaid
graph LR
    Episodes["Episode Stream"]
    Writer["EpisodeWriter<br/>(max_episodes_per_file=1000)"]
    
    Shard0["episode-000000.tfrecord<br/>(episodes 0-999)"]
    Shard1["episode-000001.tfrecord<br/>(episodes 1000-1999)"]
    Shard2["episode-000002.tfrecord<br/>(episodes 2000-2999)"]
    ShardN["episode-00000N.tfrecord<br/>(episodes N*1000...)"]
    
    Episodes --> Writer
    Writer --> Shard0
    Writer --> Shard1
    Writer --> Shard2
    Writer --> ShardN
```

Sharding improves:
- **Parallel loading**: Multiple shards can be read simultaneously
- **Memory efficiency**: Only relevant shards need to be loaded
- **Fault tolerance**: Corruption affects only individual shards

**Sources:** [rlds/tfds/episode_writer.py:64-69]()

## Append vs. Overwrite Behavior

The `overwrite` parameter [rlds/tfds/episode_writer.py:37]() controls behavior when a dataset already exists:

| `overwrite` | Behavior |
|-------------|----------|
| `True` (default) | Deletes existing dataset and creates new one |
| `False` | Appends episodes to existing dataset |

When appending (`overwrite=False`):
- New episodes are added to new shards
- Existing shards remain unchanged
- The `SequentialWriter` continues shard numbering from the last existing shard

This is controlled by the `fail_if_exists` parameter passed to `initialize_splits()` [rlds/tfds/episode_writer.py:76-77]().

**Sources:** [rlds/tfds/episode_writer.py:49-50](), [rlds/tfds/episode_writer.py:67](), [rlds/tfds/episode_writer.py:76-77]()

## File Format Options

The `file_format` parameter [rlds/tfds/episode_writer.py:38]() determines the storage format:

| Format | Description | Use Case |
|--------|-------------|----------|
| `'tfrecord'` | TensorFlow's standard record format | General purpose, wide compatibility |
| `'array_record'` | Optimized array storage format | Large arrays, improved performance |

The format is set on both the `DatasetInfo` [rlds/tfds/episode_writer.py:62]() and the `SequentialWriter` [rlds/tfds/episode_writer.py:68]().

**Sources:** [rlds/tfds/episode_writer.py:51-52](), [rlds/tfds/episode_writer.py:62](), [rlds/tfds/episode_writer.py:68]()

## Version Management

The `version` parameter [rlds/tfds/episode_writer.py:36]() follows semantic versioning (`major.minor.patch`):

- **Major**: Incompatible changes to data structure
- **Minor**: Backward-compatible additions
- **Patch**: Bug fixes or metadata updates

The version is embedded in the `DatasetIdentity` [rlds/tfds/episode_writer.py:58]() and determines the subdirectory where data is stored.

**Sources:** [rlds/tfds/episode_writer.py:36](), [rlds/tfds/episode_writer.py:56-60]()

## Integration with Configuration Generation

The `EpisodeWriter` requires a `DatasetConfig` that typically comes from the configuration generator:

```mermaid
graph LR
    Data["Sample Episodes"]
    ExtractFeatures["config_generator<br/>.extract_feature_from_data()"]
    GenConfig["config_generator<br/>.generate_config_from_spec()"]
    Config["DatasetConfig"]
    Writer["EpisodeWriter"]
    WriteData["Write Full Dataset"]
    
    Data --> ExtractFeatures
    ExtractFeatures --> GenConfig
    GenConfig --> Config
    Config --> Writer
    Data --> WriteData
    WriteData --> Writer
```

This workflow ensures that the `DatasetConfig` accurately reflects the actual data structure. See [Configuration Generation](#6.1) for details.

**Sources:** [docs/tfds-add.md:22-31]()

## Best Practices

### Sharding Strategy

Choose `max_episodes_per_file` based on:
- **Episode size**: Larger episodes require fewer episodes per file
- **Total dataset size**: Target shard sizes of 100-200 MB for optimal loading
- **Parallelism**: More shards enable more parallel loading workers

### Memory Management

The `EpisodeWriter` buffers episodes before writing to disk. For large datasets:
- Write episodes incrementally rather than accumulating them in memory
- Call `close()` promptly after writing to free resources
- Consider the `'array_record'` format for datasets with large arrays

### Error Handling

- Always call `close()` in a `finally` block or use context managers
- Validate episode structure matches `DatasetConfig` before writing
- Check that split names match when using multi-split mode

### Dataset Organization

- Use descriptive split names that reflect data purpose
- Version datasets when making structural changes
- Document dataset metadata in the `DatasetConfig` description field

**Sources:** [rlds/tfds/episode_writer.py:27-108](), [docs/tfds-add.md]()

---

# Page: Loading Datasets

# Loading Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [rlds/examples/rlds_tfds_envlogger.ipynb](rlds/examples/rlds_tfds_envlogger.ipynb)

</details>



## Purpose and Scope

This page documents methods for loading RLDS-compliant datasets stored in TFDS format. It covers loading from local directories, the TFDS catalog, and multiple data sources, as well as dataset recovery and loading configuration options.

For information about writing datasets to TFDS format, see [Writing Episodes to TFDS](#6.2). For details on dataset transformations after loading, see [Data Transformations](#5).

---

## Loading Methods Overview

RLDS datasets stored in TFDS format can be loaded through three primary methods, depending on where the data is stored and how it was created.

**Diagram: RLDS Dataset Loading Architecture**

```mermaid
graph TB
    subgraph "Storage Layer"
        LocalDir["Local TFDS Directory<br/>(created by EnvLogger)"]
        MultiDir["Multiple Local Directories<br/>(distributed datasets)"]
        Catalog["TFDS Catalog<br/>(published datasets)"]
    end
    
    subgraph "Loading Functions"
        BuilderFromDir["tfds.builder_from_directory()"]
        BuilderFromDirs["tfds.builder_from_directories()"]
        TFDSLoad["tfds.load()"]
    end
    
    subgraph "Builder Layer"
        Builder["DatasetBuilder<br/>(contains metadata & features)"]
    end
    
    subgraph "Dataset Creation"
        AsDataset["builder.as_dataset()"]
        SplitArg["split='all' | 'train' | ..."]
        ReadConfig["read_config options"]
        Decoders["decoders options"]
    end
    
    subgraph "Output"
        TFDataset["tf.data.Dataset<br/>of Episodes"]
        Steps["episode[rlds.STEPS]<br/>tf.data.Dataset of Steps"]
    end
    
    LocalDir --> BuilderFromDir
    MultiDir --> BuilderFromDirs
    Catalog --> TFDSLoad
    
    BuilderFromDir --> Builder
    BuilderFromDirs --> Builder
    TFDSLoad --> TFDataset
    
    Builder --> AsDataset
    AsDataset --> TFDataset
    
    SplitArg -.-> AsDataset
    ReadConfig -.-> AsDataset
    Decoders -.-> AsDataset
    
    TFDataset --> Steps
    
    style BuilderFromDir fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BuilderFromDirs fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TFDSLoad fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TFDataset fill:#e8e8e8,stroke:#333,stroke-width:2px
```

Sources: [README.md:172-218](), [rlds/examples/rlds_tfds_envlogger.ipynb:439-661]()

---

## Loading from Local Directories

### Single Directory

Datasets created with EnvLogger using the TFDS backend can be loaded directly from a local directory using `tfds.builder_from_directory()`.

**Basic Usage:**

```python
import tensorflow_datasets as tfds

# Load the dataset builder
builder = tfds.builder_from_directory('/path/to/dataset')

# Create the dataset
dataset = builder.as_dataset(split='all')

# Iterate over episodes
for episode in dataset:
    print(episode)  # {'steps': <tf.data.Dataset>}
    # Access steps within the episode
    for step in episode['steps']:
        # Process step data
        observation = step['observation']
        action = step['action']
        reward = step['reward']
```

**Key Points:**

| Parameter | Description | Default |
|-----------|-------------|---------|
| `data_dir` | Path to directory containing TFDS files and `features.json` | Required |
| `split` | Which split to load: `'all'`, `'train'`, `'test'`, etc. | Required |
| `shuffle_files` | Whether to randomize file reading order | `False` |
| `read_config` | `tfds.ReadConfig` for memory/performance tuning | `None` |

The directory must contain:
- `features.json`: Dataset metadata and feature specifications
- Episode shards: Files named `episode_*.tfrecord*`
- Dataset info files: `dataset_info.json`

Sources: [README.md:183-198](), [rlds/examples/rlds_tfds_envlogger.ipynb:480-533]()

### Multiple Directories

When datasets are distributed across multiple directories (e.g., data collected from different runs or environments), use `tfds.builder_from_directories()` to merge them into a single dataset.

**Basic Usage:**

```python
import tensorflow_datasets as tfds

paths = [
    '/path/to/dataset_A',
    '/path/to/dataset_B',
    '/path/to/dataset_C'
]

# Load from multiple directories
builder = tfds.builder_from_directories(paths)
dataset = builder.as_dataset(split='all')
```

**Requirements:**
- All directories must contain datasets with **identical feature specifications**
- Data shapes and types must match exactly across all directories
- The loader will merge episodes from all directories into a single dataset

**Example: Loading Distributed Training Data**

```python
# Get all subdirectories matching a pattern
import tensorflow as tf

def get_dataset_paths(root_dir):
    """Find all TFDS dataset directories under root."""
    paths = []
    for path, dirs, files in tf.io.gfile.walk(root_dir):
        if 'features.json' in files:
            paths.append(path)
    return paths

paths = get_dataset_paths('/data/experiments/run_*')
dataset = tfds.builder_from_directories(paths).as_dataset(split='all')
```

Sources: [README.md:191-198](), [rlds/examples/rlds_tfds_envlogger.ipynb:547-661]()

---

## Loading from TFDS Catalog

Datasets published in the TFDS catalog can be loaded using the standard `tfds.load()` function.

**Basic Usage:**

```python
import tensorflow_datasets as tfds

# Load a published dataset
dataset = tfds.load('d4rl_mujoco_halfcheetah/v0-medium', split='train')

# Or get the builder first for more control
builder = tfds.builder('d4rl_mujoco_halfcheetah/v0-medium')
dataset = builder.as_dataset(split='train')
```

**Available RLDS Datasets in Catalog:**

| Dataset Family | Example Names | Description |
|---------------|---------------|-------------|
| D4RL | `d4rl_mujoco_halfcheetah`, `d4rl_adroit_pen`, `d4rl_antmaze` | Offline RL benchmarks |
| RL Unplugged | `rlu_atari_pong`, `rlu_dmlab_explore`, `rlu_locomotion` | DeepMind offline RL suite |
| Robomimic | `robomimic_ph`, `robomimic_mg` | Robot manipulation tasks |
| Robosuite | `robosuite_panda_pick_place_can` | Simulated robotics |
| MT-Opt | `mt_opt` | Multi-task robotic grasping |

**Dataset Name Format:**
```
dataset_name[/config_name][/version]
```

Sources: [README.md:32-54](), [README.md:200-211]()

---

## Dataset Recovery

When dataset generation is interrupted (e.g., due to machine preemption), the last shard may be incomplete. EnvLogger provides recovery functionality through `rlds_utils.maybe_recover_last_shard()`.

**Recovery Process:**

```python
import tensorflow_datasets as tfds
from envlogger.backends import rlds_utils

# Load the dataset builder
builder = tfds.builder_from_directory('/path/to/dataset')

# Attempt to recover the last shard if incomplete
builder = rlds_utils.maybe_recover_last_shard(builder)

# Now load the dataset normally
dataset = builder.as_dataset(split='all')
```

**What Recovery Does:**

1. Checks if the last shard is incomplete (corrupted TFRecord)
2. If incomplete, truncates the file at the last valid record boundary
3. Updates metadata to reflect the recovered episode count
4. Returns a valid builder that excludes corrupted data

**When to Use Recovery:**

- After dataset generation was interrupted unexpectedly
- Before loading a dataset for the first time after creation
- When encountering TFRecord corruption errors during loading

**Note:** Recovery modifies the dataset files in-place. Always work on a copy if you need to preserve the original data.

Sources: [rlds/examples/rlds_tfds_envlogger.ipynb:435-466]()

---

## Loading Options and Configuration

### Split Selection

TFDS datasets support multiple splits for train/test separation:

```python
# Load all data
dataset = builder.as_dataset(split='all')

# Load specific split
train_ds = builder.as_dataset(split='train')
test_ds = builder.as_dataset(split='test')

# Load percentage-based splits
train_ds = builder.as_dataset(split='train[:80%]')
val_ds = builder.as_dataset(split='train[80%:]')
```

### Decoder Configuration

By default, the nested steps dataset is loaded as a `tf.data.Dataset`. To load it as a batched tensor instead:

```python
import rlds

# Skip decoding the steps - load as raw tensors
decoders = {rlds.STEPS: tfds.decode.SkipDecoding()}
dataset = builder.as_dataset(split='train', decoders=decoders)

for episode in dataset:
    # episode['steps'] is now a tensor, not a tf.data.Dataset
    steps_tensor = episode[rlds.STEPS]
    
    # Convert back to dataset if needed
    steps_dataset = tf.data.Dataset.from_tensor_slices(steps_tensor)
```

**When to Skip Decoding:**

- When you need random access to steps within an episode
- When loading entire episodes into memory at once
- For compatibility with certain preprocessing pipelines

Sources: [README.md:299-321]()

### Read Configuration

`tfds.ReadConfig` controls performance and memory characteristics:

```python
read_config = tfds.ReadConfig(
    # Number of parallel file reads
    interleave_cycle_length=8,
    
    # Number of files to interleave
    interleave_block_length=16,
    
    # Shuffle buffer size for file order
    shuffle_seed=42,
    
    # Skip corrupted records instead of failing
    skip_prefetch=False,
    
    # Number of examples to prefetch
    num_parallel_calls_for_decode=tf.data.AUTOTUNE,
    
    # Enable or disable determinism
    options=tf.data.Options()
)

dataset = builder.as_dataset(split='all', read_config=read_config)
```

**Memory Management:**

For datasets with large episodes, reduce memory usage by limiting parallel reads:

```python
read_config = tfds.ReadConfig(
    interleave_cycle_length=1,  # Read one file at a time
    interleave_block_length=1,  # Process one episode at a time
)
dataset = builder.as_dataset(split='all', read_config=read_config)
```

Sources: [README.md:293-298]()

---

## Advanced Loading Patterns

### Multi-Reader Setup

When multiple processes need to read the same dataset without duplicates, use TFDS splits:

**Diagram: Multi-Reader Data Distribution**

```mermaid
graph TB
    subgraph "Dataset Storage"
        Shards["episode_0.tfrecord<br/>episode_1.tfrecord<br/>...<br/>episode_N.tfrecord"]
    end
    
    subgraph "Reader Processes"
        Reader1["Reader Process 1<br/>split='train[:33%]'"]
        Reader2["Reader Process 2<br/>split='train[33%:66%]'"]
        Reader3["Reader Process 3<br/>split='train[66%:]'"]
    end
    
    subgraph "Training"
        Actors["Actor Processes<br/>(get disjoint subsets)"]
        Learner["Learner Process<br/>(receives data from all actors)"]
    end
    
    Shards --> Reader1
    Shards --> Reader2
    Shards --> Reader3
    
    Reader1 --> Actors
    Reader2 --> Actors
    Reader3 --> Actors
    
    Actors --> Learner
```

**Implementation:**

```python
def load_shard(worker_id, num_workers):
    """Load a disjoint shard for parallel processing."""
    # Calculate split boundaries
    start_pct = (worker_id * 100) // num_workers
    end_pct = ((worker_id + 1) * 100) // num_workers
    
    split = f'train[{start_pct}%:{end_pct}%]'
    return tfds.load('dataset_name', split=split)

# In each worker process
dataset = load_shard(worker_id=2, num_workers=8)
```

**Alternative: Non-Deterministic Shuffling**

For fault-tolerant reading where workers can die and restart:

```python
dataset = tfds.load(
    'dataset_name',
    split='train',
    shuffle_files=True,  # Randomize file order
    read_config=tfds.ReadConfig(
        shuffle_seed=None,  # Different seed per process
        # Additional non-deterministic options
    )
)
```

Sources: [README.md:272-291]()

### Random Step Access

For algorithms that need random access to steps across episodes:

```python
import rlds

# Method 1: Interleave multiple dataset copies
def create_randomized_steps():
    def ds_loader():
        episode_dataset = tfds.load('dataset_name', split='train')
        step_dataset = episode_dataset.flat_map(lambda x: x[rlds.STEPS])
        return step_dataset
    
    # Interleave N copies with different orderings
    N = 10
    dataset = tf.data.Dataset.range(N).interleave(
        lambda _: ds_loader(),
        cycle_length=N,
        block_length=1,
        num_parallel_calls=tf.data.AUTOTUNE
    )
    return dataset

# Method 2: Shuffle with large buffer
def create_shuffled_steps(buffer_size=10000):
    dataset = tfds.load('dataset_name', split='train')
    steps = dataset.flat_map(lambda episode: episode[rlds.STEPS])
    return steps.shuffle(buffer_size)
```

**Trade-offs:**

| Method | Memory Usage | Randomness | Duplicates |
|--------|--------------|------------|------------|
| Interleave | Low | Medium | Yes (N×) |
| Large shuffle | High | High | No |
| Disjoint splits | Low | Low | No |

Sources: [README.md:242-270]()

### Combining Multiple Datasets

Load and combine different datasets for multi-task or mixed-source training:

```python
import rlds

# Load multiple datasets
dataset_a = tfds.load('dataset_a', split='train')
dataset_b = tfds.load('dataset_b', split='train')

# Concatenate datasets
combined = dataset_a.concatenate(dataset_b)

# Or interleave for balanced sampling
combined = tf.data.Dataset.sample_from_datasets(
    [dataset_a, dataset_b],
    weights=[0.7, 0.3],  # Sample 70% from A, 30% from B
    stop_on_empty_dataset=False
)

# Add dataset identifier to each episode
def add_source_id(episode, source_id):
    episode['source'] = source_id
    return episode

dataset_a_tagged = dataset_a.map(lambda e: add_source_id(e, 0))
dataset_b_tagged = dataset_b.map(lambda e: add_source_id(e, 1))
combined = dataset_a_tagged.concatenate(dataset_b_tagged)
```

Sources: [README.md:191-198]()

---

## Loading Decision Tree

**Diagram: Choosing the Right Loading Method**

```mermaid
graph TD
    Start["Need to load RLDS dataset"]
    
    Q1{"Where is the<br/>dataset stored?"}
    Q2{"Single directory<br/>or multiple?"}
    Q3{"Need dataset<br/>recovery?"}
    
    A1["Use tfds.load()<br/>with dataset name"]
    A2["Use tfds.builder_from_directory()"]
    A3["Use tfds.builder_from_directories()"]
    A4["Apply rlds_utils.maybe_recover_last_shard()<br/>then use builder_from_directory()"]
    
    Start --> Q1
    Q1 -->|"TFDS Catalog<br/>(published)"| A1
    Q1 -->|"Local filesystem"| Q2
    
    Q2 -->|"Single directory"| Q3
    Q2 -->|"Multiple directories"| A3
    
    Q3 -->|"Yes (interrupted generation)"| A4
    Q3 -->|"No"| A2
    
    style A1 fill:#f0f0f0,stroke:#333,stroke-width:2px
    style A2 fill:#f0f0f0,stroke:#333,stroke-width:2px
    style A3 fill:#f0f0f0,stroke:#333,stroke-width:2px
    style A4 fill:#f0f0f0,stroke:#333,stroke-width:2px
```

Sources: [README.md:172-218](), [rlds/examples/rlds_tfds_envlogger.ipynb:435-661]()

---

## Common Loading Patterns

### Pattern 1: Load and Flatten to Steps

```python
import rlds

# Load episode dataset
episodes = tfds.load('dataset_name', split='train')

# Flatten to steps
steps = episodes.flat_map(lambda episode: episode[rlds.STEPS])

# Process steps
for step in steps.take(100):
    print(step['observation'], step['action'], step['reward'])
```

### Pattern 2: Load with Episode Filtering

```python
import rlds

episodes = tfds.load('dataset_name', split='train')

# Filter episodes by metadata
def is_valid_episode(episode):
    # Check if episode has minimum length
    return rlds.transformations.episode_length(episode[rlds.STEPS]) >= 10

filtered = episodes.filter(is_valid_episode)
```

### Pattern 3: Load with Batching

```python
import rlds

episodes = tfds.load('dataset_name', split='train')

# Flatten and batch steps
steps = episodes.flat_map(lambda episode: episode[rlds.STEPS])
batched_steps = steps.batch(32)

# Or use RLDS flexible batching for episodes
from rlds.transformations import flexible_batch
batched_episodes = flexible_batch(episodes, batch_size=8)
```

### Pattern 4: Load External Repository Dataset

```python
# For datasets implemented outside TFDS repository
import tensorflow_datasets as tfds
import your_dataset_module  # Contains DatasetBuilder

# Option 1: Load by module
dataset = tfds.load('dataset_name', split='train')

# Option 2: Load from directory containing dataset code
import sys
sys.path.insert(0, '/path/to/dataset/code')
dataset = tfds.load('dataset_name', split='train')
```

Sources: [README.md:213-218](), [README.md:242-270]()

---

## Performance Considerations

### Prefetching and Caching

```python
# Add prefetching for better throughput
dataset = (builder.as_dataset(split='train')
           .prefetch(tf.data.AUTOTUNE))

# Cache episodes in memory (if dataset fits)
dataset = (builder.as_dataset(split='train')
           .cache()
           .prefetch(tf.data.AUTOTUNE))

# Cache to disk for larger datasets
dataset = (builder.as_dataset(split='train')
           .cache('/tmp/cache')
           .prefetch(tf.data.AUTOTUNE))
```

### Memory Optimization

For large episodes or memory-constrained environments:

```python
# Limit parallel operations
read_config = tfds.ReadConfig(
    interleave_cycle_length=1,
    num_parallel_calls_for_decode=1,
)

dataset = (builder.as_dataset(split='train', read_config=read_config)
           .prefetch(1))  # Minimal prefetch
```

### File Reading Order

```python
# Deterministic loading (reproducible)
dataset = builder.as_dataset(
    split='train',
    shuffle_files=False,
    read_config=tfds.ReadConfig(shuffle_seed=42)
)

# Non-deterministic loading (better randomization)
dataset = builder.as_dataset(
    split='train',
    shuffle_files=True,
    read_config=tfds.ReadConfig(shuffle_seed=None)
)
```

Sources: [README.md:225-238](), [README.md:293-298]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [docs/transformations.md](docs/transformations.md)

</details>



This page covers advanced usage patterns and optimization techniques for RLDS datasets. These topics are intended for users who are already familiar with the core concepts and basic transformations.

**Scope**: This page focuses on two advanced areas: (1) integration with Reverb for complex pattern-based data structures, and (2) performance optimization strategies for production pipelines. For basic data transformation operations, see [Data Transformations](#5). For TFDS integration details, see [TFDS Integration](#6).

## Overview

RLDS provides advanced capabilities beyond basic episode and step processing:

- **Reverb Pattern Integration**: Generate complex multi-step structures (transitions, trajectories) using DeepMind's Reverb pattern matching system
- **Performance Optimization**: Techniques for scaling RLDS pipelines to handle large datasets efficiently in production environments

These capabilities are essential for:
- Offline RL algorithms requiring specific temporal structures
- Production training pipelines with throughput requirements
- Multi-process training scenarios with shared datasets
- Memory-constrained environments

---

## Reverb Pattern Integration

### Overview

Reverb is DeepMind's replay buffer system that provides pattern-based data structures. RLDS integrates with Reverb to allow users to define complex temporal patterns (e.g., overlapping trajectories, n-step transitions) declaratively.

**Key Concept**: Rather than manually writing loops to construct transitions or trajectories from steps, Reverb patterns allow you to specify the desired structure declaratively, and RLDS applies the pattern efficiently across the dataset.

### Pattern Operations

The RLDS transformations library provides two main functions for Reverb integration:

```mermaid
graph TB
    subgraph "Input"
        StepsDS["Steps Dataset<br/>(flat steps)"]
        BatchedSteps["Batched Steps<br/>(from batch())"]
    end
    
    subgraph "Pattern Definition Layer"
        UserTransform["User-Defined Transform<br/>(Python function)"]
        ReverbPattern["Reverb Pattern<br/>(reverb.structured_writer.pattern())"]
    end
    
    subgraph "Pattern Application Functions"
        PatternMapTransform["pattern_map_from_transform()<br/>rlds/transformations/pattern.py:58-88"]
        PatternMap["pattern_map()<br/>rlds/transformations/pattern.py:91-120"]
    end
    
    subgraph "Output"
        Transitions["Transitions Dataset<br/>(s, a, r, s')"]
        Trajectories["Trajectories Dataset<br/>(sequences of N steps)"]
    end
    
    UserTransform -->|"wraps"| PatternMapTransform
    ReverbPattern -->|"uses"| PatternMap
    
    BatchedSteps --> PatternMapTransform
    BatchedSteps --> PatternMap
    
    PatternMapTransform --> Transitions
    PatternMapTransform --> Trajectories
    PatternMap --> Transitions
    PatternMap --> Trajectories
    
    StepsDS -->|"batch() first"| BatchedSteps
```

**Pattern Application Flow in RLDS**

Sources: [rlds/transformations/pattern.py](), [docs/transformations.md:27-30]()

### Function Reference

#### `pattern_map_from_transform`

Converts a user-defined transformation function into a Reverb pattern and applies it to batched steps.

**Location**: [rlds/transformations/pattern.py:58-88]()

**Signature**:
```python
def pattern_map_from_transform(
    dataset: tf.data.Dataset,
    transform: Callable,
    pattern_fn: Optional[Callable] = None
) -> tf.data.Dataset
```

**Use Case**: When you have a Python function that describes how to construct your desired output from a window of steps. The function automatically infers the Reverb pattern from your transformation.

**Example Pattern**: Creating transitions (s, a, r, s') from consecutive steps
- Input: Batched steps where each batch contains 2 consecutive steps
- Transform: Extract observation from step[0], action from step[0], reward from step[1], next_observation from step[1]
- Output: Transition structure

#### `pattern_map`

Applies a pre-defined Reverb pattern to batched steps.

**Location**: [rlds/transformations/pattern.py:91-120]()

**Signature**:
```python
def pattern_map(
    dataset: tf.data.Dataset,
    pattern: reverb.structured_writer.pattern,
    respect_episode_boundaries: bool = True
) -> tf.data.Dataset
```

**Use Case**: When you have complex Reverb patterns already defined or need fine-grained control over the pattern structure.

**Parameters**:
- `respect_episode_boundaries`: If True, patterns do not span across episode boundaries (default behavior for RL datasets)

Sources: [rlds/transformations/pattern.py:58-120](), [docs/transformations.md:27-30]()

### Integration Architecture

```mermaid
graph TB
    subgraph "RLDS Layer"
        Episode["Episode Dataset"]
        Flatten["flatten()"]
        Steps["Steps Dataset"]
        Batch["batch()<br/>window size = pattern length"]
        BatchedSteps["Batched Steps"]
    end
    
    subgraph "Reverb Layer"
        PatternDef["reverb.structured_writer.pattern"]
        PatternWriter["Pattern Writer"]
    end
    
    subgraph "Application Layer"
        PatternMapFunc["pattern_map() or<br/>pattern_map_from_transform()"]
    end
    
    subgraph "Output Structures"
        SARTransition["SAR Transition<br/>{s, a, r}"]
        SARSTransition["SARS' Transition<br/>{s, a, r, s'}"]
        NStepTraj["N-Step Trajectory<br/>{s0, a0, r0, ..., sN}"]
        OverlapTraj["Overlapping Trajectories<br/>(sliding window)"]
    end
    
    Episode --> Flatten
    Flatten --> Steps
    Steps --> Batch
    Batch --> BatchedSteps
    
    PatternDef -->|"defines structure"| PatternWriter
    PatternWriter -->|"used by"| PatternMapFunc
    
    BatchedSteps --> PatternMapFunc
    
    PatternMapFunc --> SARTransition
    PatternMapFunc --> SARSTransition
    PatternMapFunc --> NStepTraj
    PatternMapFunc --> OverlapTraj
```

**Reverb Integration Architecture**

Sources: [rlds/transformations/pattern.py](), [rlds/transformations/flexible_batch.py](), [docs/transformations.md:18-23]()

### Common Patterns

| Pattern Type | Window Size | Use Case | Episode Boundary Handling |
|-------------|-------------|----------|---------------------------|
| **SAR Transition** | 1 | Single-step methods | N/A (single step) |
| **SARS' Transition** | 2 | Q-learning, DDPG | Stop at boundary |
| **N-Step Trajectory** | N | Multi-step RL, A3C | Stop at boundary |
| **Overlapping Trajectories** | N (sliding) | Sequence modeling | Configurable |

**Note**: When `respect_episode_boundaries=True` (default), patterns that would span multiple episodes are truncated or skipped, ensuring temporal consistency.

Sources: [rlds/transformations/pattern.py:91-120](), [README.md:22-30]()

### Pattern Creation Workflow

```mermaid
sequenceDiagram
    participant User
    participant RLDS
    participant Batch as batch()
    participant PatternMap as pattern_map()
    participant Reverb
    participant Output
    
    User->>RLDS: Load episode dataset
    RLDS->>User: Return episodes
    User->>RLDS: flatten() to steps
    RLDS->>User: Return steps dataset
    
    User->>Batch: batch(size=N, shift=M)
    Note over Batch: N = pattern length<br/>M = stride
    Batch->>User: Return batched steps
    
    User->>PatternMap: Apply pattern
    PatternMap->>Reverb: Use pattern definition
    Reverb->>PatternMap: Structure specification
    
    alt respect_episode_boundaries=True
        PatternMap->>PatternMap: Check is_last flags
        PatternMap->>PatternMap: Truncate at boundaries
    end
    
    PatternMap->>Output: Generate structured data
    Output->>User: Transitions/Trajectories
```

**Pattern Application Sequence**

Sources: [rlds/transformations/pattern.py](), [rlds/transformations/flexible_batch.py:58-165]()

### Dependencies

Reverb integration requires the optional `dm-reverb` package:

```bash
pip install rlds[tensorflow]  # Includes reverb
```

**Package Configuration**: [pip_package/setup.py]() specifies `dm-reverb` as part of the `tensorflow` extras requirement.

**Import Path**: Pattern functions are available via:
```python
import rlds
# or
from rlds.transformations import pattern_map, pattern_map_from_transform
```

Sources: [pip_package/setup.py](), [rlds/__init__.py](), [rlds/transformations/__init__.py]()

---

## Performance Optimization

### Overview

RLDS datasets built on `tf.data.Dataset` inherit TensorFlow's data pipeline optimization capabilities, but RL datasets have unique characteristics that require specific optimization strategies. This section covers production-grade performance patterns.

**Key Challenges**:
- Nested dataset structure (episodes containing step datasets)
- Variable-length episodes
- Large observation spaces (images, videos)
- Multi-reader scenarios (distributed training)

### Performance Architecture

```mermaid
graph TB
    subgraph "Data Loading Layer"
        TFDS["TFDS Files<br/>(sharded TFRecords)"]
        Builder["tfds.builder_from_directory()"]
        ReadConfig["ReadConfig<br/>parallel reads<br/>interleave settings"]
    end
    
    subgraph "Preprocessing Layer"
        Shuffle["shuffle_files=True<br/>non-deterministic reads"]
        Cache["cache()<br/>memory or disk"]
        Trans["Transformations<br/>map(), filter(), etc."]
    end
    
    subgraph "Batching Layer"
        FlexBatch["flexible_batch()<br/>auto-tuning batch size"]
        RegBatch["batch()<br/>fixed batch size"]
        Window["batch() with shift<br/>sliding windows"]
    end
    
    subgraph "Performance Optimizations"
        Prefetch["prefetch(AUTOTUNE)<br/>pipeline parallelism"]
        ParallelMap["map(num_parallel_calls=AUTOTUNE)<br/>transformation parallelism"]
        Interleave["interleave(cycle_length=N)<br/>episode parallelism"]
    end
    
    subgraph "Output"
        Training["Training Loop<br/>High throughput"]
    end
    
    TFDS --> Builder
    Builder -->|"configure"| ReadConfig
    ReadConfig --> Shuffle
    Shuffle --> Cache
    Cache --> Trans
    Trans --> Interleave
    Interleave --> FlexBatch
    Interleave --> RegBatch
    Interleave --> Window
    FlexBatch --> ParallelMap
    RegBatch --> ParallelMap
    Window --> ParallelMap
    ParallelMap --> Prefetch
    Prefetch --> Training
```

**RLDS Performance Optimization Pipeline**

Sources: [README.md:227-238](), [docs/transformations.md:1-10]()

### Memory Management

#### Problem: High Memory Usage

TFDS loads multiple dataset shards in parallel by default. For RL datasets with large episodes (e.g., long trajectories with image observations), this can cause excessive memory consumption.

#### Solution: Configure ReadConfig

```mermaid
graph LR
    subgraph "Default Behavior"
        D1["Shard 1"]
        D2["Shard 2"]
        D3["Shard 3"]
        D4["Shard N..."]
        Mem1["High Memory<br/>All shards loaded"]
        
        D1 --> Mem1
        D2 --> Mem1
        D3 --> Mem1
        D4 --> Mem1
    end
    
    subgraph "Optimized Behavior"
        O1["Shard 1"]
        O2["Shard 2"]
        Mem2["Controlled Memory<br/>Sequential loading"]
        
        O1 -->|"load one at a time"| Mem2
        O2 -.->|"load next"| Mem2
    end
```

**Memory Management Strategy**

**Configuration Location**: Pass `read_config` to [tfds.load()]() or [builder.as_dataset()]()

**Key Parameters**:
- `interleave_cycle_length`: Number of shards to interleave (reduce for lower memory)
- `interleave_block_length`: Number of consecutive elements from each shard
- `num_parallel_calls_for_interleave_files`: Parallel file reads (reduce for lower memory)

Sources: [README.md:293-297](), [docs/transformations.md]()

### Batching Strategies

#### Flexible Batch with Auto-Tuning

The `flexible_batch()` function provides automatic batch size optimization based on available resources.

**Location**: [rlds/transformations/flexible_batch.py:58-165]()

**Key Features**:
- Automatically adjusts batch size to memory constraints
- Supports sliding window operations for trajectory generation
- Handles variable-length episodes gracefully

**Comparison Table**:

| Feature | `batch()` | `flexible_batch()` |
|---------|-----------|-------------------|
| **Batch Size** | Fixed | Auto-tuned |
| **Memory Adaptation** | No | Yes |
| **Sliding Windows** | Manual setup | Built-in support |
| **Episode Boundaries** | Must handle manually | Respects boundaries |
| **Use Case** | Known constraints | Variable workloads |

#### Sliding Window Configuration

```mermaid
graph LR
    subgraph "Fixed Batch"
        F1["[s0,a0,r0]"]
        F2["[s1,a1,r1]"]
        F3["[s2,a2,r2]"]
        
        F1 -.->|"no overlap"| F2
        F2 -.->|"no overlap"| F3
    end
    
    subgraph "Sliding Window (shift=1)"
        S1["[s0,a0,s1]"]
        S2["[s1,a1,s2]"]
        S3["[s2,a2,s3]"]
        
        S1 -->|"shift 1"| S2
        S2 -->|"shift 1"| S3
    end
    
    subgraph "Sliding Window (shift=2)"
        W1["[s0,a0,a1,s2]"]
        W2["[s2,a2,a3,s4]"]
        
        W1 -->|"shift 2"| W2
    end
```

**Batching Strategies with Different Shift Parameters**

**Usage**: Call `batch(size=N, shift=M)` where:
- `size`: Window size
- `shift`: Step between windows (shift < size creates overlap)

Sources: [rlds/transformations/flexible_batch.py](), [docs/transformations.md:18-23]()

### Parallelization

#### Episode-Level Parallelism

Process multiple episodes concurrently using `interleave()`:

```mermaid
graph TB
    subgraph "Sequential Processing"
        E1["Episode 1<br/>(1000 steps)"]
        E2["Episode 2<br/>(1000 steps)"]
        E3["Episode 3<br/>(1000 steps)"]
        
        E1 --> E2
        E2 --> E3
    end
    
    subgraph "Parallel Processing with Interleave"
        P1["Episode 1"]
        P2["Episode 2"]
        P3["Episode 3"]
        
        Int["interleave()<br/>cycle_length=3<br/>block_length=100"]
        
        P1 -->|"100 steps"| Int
        P2 -->|"100 steps"| Int
        P3 -->|"100 steps"| Int
        
        Int --> Output["Interleaved Output<br/>(100 from E1, 100 from E2,<br/>100 from E3, repeat)"]
    end
```

**Episode Parallelization Pattern**

**Parameters**:
- `cycle_length`: Number of episodes to process in parallel
- `block_length`: Number of consecutive steps from each episode before switching
- `num_parallel_calls`: Degree of parallelism (use `tf.data.AUTOTUNE`)

#### Transformation Parallelism

Apply transformations in parallel using `map()` with parallel calls:

**Pattern**:
```python
dataset.map(
    transformation_fn,
    num_parallel_calls=tf.data.AUTOTUNE
)
```

**Location**: Standard `tf.data.Dataset.map()` API

**Use Cases**:
- Image preprocessing (resizing, normalization)
- Feature extraction
- Data augmentation

Sources: [README.md:227-238](), [docs/transformations.md:1-10]()

### Multi-Reader Scenarios

#### Problem Statement

Multiple training processes reading the same dataset must avoid:
1. Reading identical data (wasting computation)
2. Deterministic ordering (lack of diversity)
3. Incomplete coverage if a reader fails

#### Solution 1: Disjoint Splits

```mermaid
graph TB
    subgraph "Dataset"
        Full["Full Dataset<br/>(N episodes)"]
    end
    
    subgraph "Split Configuration"
        Full -->|"split='train[:25%]'"| R1Split["Reader 1 Split<br/>(25% of data)"]
        Full -->|"split='train[25%:50%]'"| R2Split["Reader 2 Split<br/>(25% of data)"]
        Full -->|"split='train[50%:75%]'"| R3Split["Reader 3 Split<br/>(25% of data)"]
        Full -->|"split='train[75%:]'"| R4Split["Reader 4 Split<br/>(25% of data)"]
    end
    
    subgraph "Readers"
        R1["Reader 1<br/>(Actor 1)"]
        R2["Reader 2<br/>(Actor 2)"]
        R3["Reader 3<br/>(Actor 3)"]
        R4["Reader 4<br/>(Actor 4)"]
    end
    
    R1Split --> R1
    R2Split --> R2
    R3Split --> R3
    R4Split --> R4
```

**Disjoint Split Strategy for Multi-Reader Access**

**Configuration**: Use TFDS split API when loading dataset

**Advantages**:
- No data duplication
- Deterministic coverage
- Simple to implement

**Disadvantages**:
- If a reader dies, its portion is not processed
- Must know number of readers in advance

#### Solution 2: Non-Deterministic Reads

**Configuration**: Set `shuffle_files=True` and configure `ReadConfig` for non-determinism

**Key Settings**:
- `shuffle_files=True`: Randomize shard order
- `shuffle_seed=None`: Different random seed per reader
- Non-deterministic `interleave` settings

**Advantages**:
- Dynamic reader count
- Fault tolerance (another reader may process missed data)
- No pre-configuration needed

**Disadvantages**:
- Possible data duplication
- Non-deterministic coverage

Sources: [README.md:273-290]()

### Random Step Access

#### Problem: Algorithms Requiring Random Step Order

Some offline RL algorithms operate on individual steps rather than episodes and require randomized step order for training stability.

#### Solution Pattern

```mermaid
graph TB
    subgraph "Approach 1: Shuffle Buffer"
        A1["Episode Dataset"]
        A2["flat_map to steps"]
        A3["shuffle(buffer_size)"]
        A4["Steps in random order"]
        
        A1 --> A2
        A2 --> A3
        A3 --> A4
        
        Note1["Note: Large buffer_size<br/>for true randomness<br/>(high memory)"]
        A3 -.-> Note1
    end
    
    subgraph "Approach 2: Interleaved Copies"
        B1["Dataset Copy 1<br/>(split 1)"]
        B2["Dataset Copy 2<br/>(split 2)"]
        B3["Dataset Copy N<br/>(split N)"]
        
        B4["interleave(N copies)"]
        B5["Steps from<br/>unrelated episodes"]
        
        B1 --> B4
        B2 --> B4
        B3 --> B4
        B4 --> B5
        
        Note2["Note: Each step processed N times<br/>or use disjoint splits"]
        B4 -.-> Note2
    end
```

**Random Step Access Strategies**

**Approach 1: Shuffle Buffer**
- **Method**: Use `tf.data.Dataset.shuffle(buffer_size)`
- **Pros**: Simple, true randomness with large buffer
- **Cons**: Memory intensive for perfect shuffling

**Approach 2: Interleaved Copies**
- **Method**: Interleave N dataset copies with different shuffles
- **Pros**: Steps from unrelated episodes, lower per-copy memory
- **Cons**: Duplication unless using disjoint splits

Sources: [README.md:242-270]()

### Prefetching

Always add `prefetch()` as the final operation in the pipeline:

```python
dataset = dataset.prefetch(tf.data.AUTOTUNE)
```

**Effect**: Overlaps data loading and preprocessing with model training, hiding latency.

**Location**: Standard `tf.data.Dataset` API

**Recommendation**: Use `tf.data.AUTOTUNE` to let TensorFlow determine optimal prefetch buffer size based on hardware and pipeline characteristics.

Sources: [README.md:227-238]()

### Performance Checklist

| Optimization | Implementation | Impact | Trade-off |
|-------------|----------------|--------|-----------|
| **Prefetch** | `.prefetch(AUTOTUNE)` | High | None |
| **Parallel Map** | `.map(..., num_parallel_calls=AUTOTUNE)` | High | CPU usage |
| **Shuffle Files** | `shuffle_files=True` | Medium | Non-determinism |
| **Reduce Interleave** | Lower `ReadConfig.interleave_cycle_length` | Medium | Memory vs throughput |
| **Cache** | `.cache()` | High | Memory/disk usage |
| **Flexible Batch** | Use `flexible_batch()` | Medium | Complexity |
| **Disjoint Splits** | Split API for readers | High | Fixed reader count |

Sources: [README.md:227-297](), [docs/transformations.md]()

---

## Best Practices Summary

### When to Use Reverb Patterns

- ✓ Complex multi-step structures (n-step returns, trajectories)
- ✓ Overlapping windows with configurable stride
- ✓ Need to respect episode boundaries automatically
- ✗ Simple single-step transformations (use `map_steps()` instead)
- ✗ When Reverb is not available in environment

### When to Optimize Performance

- ✓ Production training pipelines with throughput requirements
- ✓ Large datasets (>1M episodes or >100GB)
- ✓ Image/video observations (large observation spaces)
- ✓ Multi-GPU or distributed training
- ✓ Memory-constrained environments
- ⚠ Profile first before optimizing (avoid premature optimization)

### Performance Testing

Always profile your pipeline before and after optimizations:

1. Measure baseline throughput (steps/second or episodes/second)
2. Apply one optimization at a time
3. Measure impact
4. Monitor memory usage alongside throughput

**Tool**: TensorFlow Profiler and `tf.data` statistics

Sources: [README.md:225-239](), [docs/transformations.md]()

---

## Related Documentation

- For basic transformation operations, see [Data Transformations](#5)
- For batching fundamentals, see [Batching and Windowing](#5.2)
- For practical examples, see [Practical Examples](#8)
- For TFDS loading configuration, see [Loading Datasets](#6.3)

Sources: [README.md](), [docs/transformations.md](), [docs/examples.md]()

---

# Page: Reverb Patterns

# Reverb Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformations.md](docs/transformations.md)
- [rlds/examples/rlds_dataset_patterns.ipynb](rlds/examples/rlds_dataset_patterns.ipynb)
- [rlds/examples/rlds_reverb_patterns.ipynb](rlds/examples/rlds_reverb_patterns.ipynb)

</details>



## Purpose and Scope

This page documents the integration of Reverb patterns with RLDS datasets for creating structured data like transitions and trajectories from episode steps. Reverb patterns provide a declarative API for transforming streams of steps into streams of more complex structures (e.g., SARS transitions, N-step trajectories) by specifying how to group and combine step data.

For general data transformation operations on RLDS datasets, see [Data Transformations](#5). For batching operations, see [Batching and Windowing](#5.2).

## Overview

Reverb patterns enable transformation of sequential episode steps into structured data formats required by RL algorithms. The pattern system operates on a conceptual queue of steps, accessing elements from the tail of the queue using negative indices. When a new step is added, the pattern evaluates conditions to determine whether to emit a transformed element.

```mermaid
graph LR
    subgraph "Input"
        Episodes["Episodes Dataset<br/>(Nested)"]
        Steps["Steps Dataset<br/>(Flat)"]
    end
    
    subgraph "Pattern Processing"
        PMT["pattern_map_from_transform()"]
        PM["pattern_map()"]
        PD["reverb.PatternDataset"]
    end
    
    subgraph "Pattern Components"
        Transform["Transformation Function<br/>(How to construct output)"]
        Conditions["Conditions<br/>(When to apply)"]
        Config["reverb.structured_writer.create_config()"]
    end
    
    subgraph "Output"
        Transitions["Transitions<br/>(SARS, SAR, etc.)"]
        Trajectories["Trajectories<br/>(N-step sequences)"]
    end
    
    Episodes --> PMT
    Episodes --> PM
    Steps --> PD
    
    Transform --> PMT
    Transform --> Config
    Conditions --> Config
    Config --> PM
    Config --> PD
    
    PMT --> Transitions
    PM --> Transitions
    PD --> Transitions
    PMT --> Trajectories
    PM --> Trajectories
    PD --> Trajectories
```

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:119-132](), [rlds/examples/rlds_reverb_patterns.ipynb:43-52](), [docs/transformations.md:27-30]()

## Pattern Components

### Transformations

A transformation specifies how step elements are grouped to construct output elements. Transformations access steps from a conceptual queue using negative indices, where `-1` refers to the most recent step and `-2` to the previous step.

| Access Method | Description | Use Case |
|---------------|-------------|----------|
| Reference Step | Create reference using `reverb.structured_writer.create_reference_step()` | Manual pattern construction |
| Transform Function | Define Python function accepting step parameter | Simplified pattern creation with `pattern_map_from_transform()` |
| Pattern Object | Created with `reverb.structured_writer.pattern_from_transform()` | Explicit pattern object for reuse |

**Example SARS Transition Transformation:**

```python
def get_sars_pattern(step):
  return {
      rlds.OBSERVATION: step[rlds.OBSERVATION][-2],
      rlds.ACTION: step[rlds.ACTION][-2],
      rlds.REWARD: step[rlds.REWARD][-2],
      'next_observation': step[rlds.OBSERVATION][-1],
  }
```

The transformation extracts observation, action, and reward from step `-2` (previous step) and the next observation from step `-1` (current step), creating a standard SARS transition.

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:140-147](), [rlds/examples/rlds_dataset_patterns.ipynb:192-223](), [rlds/examples/rlds_reverb_patterns.ipynb:373-382]()

### Conditions

Conditions determine when patterns are applied to the step stream. Multiple conditions can be combined, and an implicit condition always ensures sufficient steps exist in the buffer to prevent out-of-bounds errors.

| Condition Type | Example | Purpose |
|----------------|---------|---------|
| Step Index | `reverb.structured_writer.Condition.step_index() < 10` | Apply pattern to first 10 steps only |
| Data Value | `step[rlds.IS_TERMINAL] == False` | Skip terminal states |
| Buffer Size | Implicit (automatic) | Ensure sufficient steps available |

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:231-289]()

## RLDS Pattern Functions

### Function Overview

```mermaid
graph TB
    subgraph "High-Level API"
        PMT["pattern_map_from_transform()<br/>rlds.transformations"]
    end
    
    subgraph "Mid-Level API"
        PM["pattern_map()<br/>rlds.transformations"]
    end
    
    subgraph "Low-Level API"
        PD["PatternDataset<br/>reverb"]
    end
    
    subgraph "Pattern Creation"
        PFT["pattern_from_transform()<br/>reverb.structured_writer"]
        CC["create_config()<br/>reverb.structured_writer"]
    end
    
    PMT -->|"Simplest:<br/>transform function only"| Output["Transformed Dataset"]
    PM -->|"Flexible:<br/>multiple configs"| Output
    PD -->|"Direct control:<br/>steps dataset"| Output
    
    PFT --> CC
    CC --> PM
    CC --> PD
```

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:308-370](), [rlds/examples/rlds_dataset_patterns.ipynb:396-462](), [rlds/examples/rlds_dataset_patterns.ipynb:470-539]()

### pattern_map_from_transform()

The simplest API for applying a single pattern to an episodes dataset. Automatically creates the pattern from a transformation function.

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `episodes_dataset` | `tf.data.Dataset` | Dataset of episodes (nested structure) |
| `transform_fn` | Callable | Function defining how to transform steps |
| `respect_episode_boundaries` | bool | If True, prevents mixing steps from different episodes |

**Usage Example:**

```python
pattern_dataset = rlds.transformations.pattern_map_from_transform(
    episodes_dataset=loaded_dataset,
    transform_fn=transition_fn,
    respect_episode_boundaries=True
)
```

**Sources:** [rlds/examples/rlds_reverb_patterns.ipynb:466-474](), [rlds/examples/rlds_dataset_patterns.ipynb:360-370]()

### pattern_map()

Mid-level API supporting multiple pattern configurations with conditions. Requires explicit pattern configuration creation.

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `episodes_dataset` | `tf.data.Dataset` | Dataset of episodes |
| `configs` | List[Config] | List of pattern configurations to apply |
| `respect_episode_boundaries` | bool | Episode boundary handling |

**Usage Example:**

```python
config = reverb.structured_writer.create_config(
    pattern, 
    table='transition',
    conditions=[condition_first_steps]
)

pattern_dataset = rlds.transformations.pattern_map(
    episodes_dataset=dataset,
    configs=[config],
    respect_episode_boundaries=True
)
```

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:448-462](), [docs/transformations.md:27-30]()

### PatternDataset (Direct Reverb API)

Low-level API providing direct access to Reverb's `PatternDataset`. Operates on flattened steps datasets rather than episodes.

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_dataset` | `tf.data.Dataset` | Dataset of steps (flat structure) |
| `configs` | List[Config] | Pattern configurations |
| `respect_episode_boundaries` | bool | Episode boundary handling |
| `is_end_of_episode` | Callable | Function to identify episode end |

**Usage Example:**

```python
pattern_dataset = reverb.PatternDataset(
    input_dataset=dataset.flat_map(lambda e: e[rlds.STEPS]),
    configs=[config],
    respect_episode_boundaries=True,
    is_end_of_episode=lambda step: step[rlds.IS_LAST]
)
```

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:526-538]()

## Common Use Cases

### Creating SARS Transitions

SARS (State-Action-Reward-State') transitions are the most common pattern, combining consecutive steps into transition tuples.

```mermaid
graph LR
    subgraph "Step Queue (Tail Access)"
        S2["Step[-2]<br/>s, a, r"]
        S1["Step[-1]<br/>s', a', r'"]
    end
    
    subgraph "SARS Transition"
        O["observation<br/>from Step[-2]"]
        A["action<br/>from Step[-2]"]
        R["reward<br/>from Step[-2]"]
        NO["next_observation<br/>from Step[-1]"]
    end
    
    S2 --> O
    S2 --> A
    S2 --> R
    S1 --> NO
```

**Implementation:**

```python
def transition(step):
    return {
        rlds.OBSERVATION: step[rlds.OBSERVATION][-2],
        rlds.ACTION: step[rlds.ACTION][-2],
        'next_observation': step[rlds.OBSERVATION][-1],
    }
```

**Sources:** [rlds/examples/rlds_reverb_patterns.ipynb:373-382](), [rlds/examples/rlds_dataset_patterns.ipynb:208-218]()

### Creating N-Step Trajectories

For temporal difference learning with longer horizons, patterns can extract sequences of multiple consecutive steps.

**Transformation accessing multiple steps:**

```python
def n_step_trajectory(step):
    return {
        'observations': [step[rlds.OBSERVATION][-n+i] for i in range(n)],
        'actions': [step[rlds.ACTION][-n+i] for i in range(n-1)],
        'rewards': [step[rlds.REWARD][-n+i] for i in range(n-1)]
    }
```

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:119-132](), [docs/transformations.md:16-22]()

### Conditional Pattern Application

Patterns can be restricted to specific episode segments using conditions.

**Applying pattern only to first 10 steps:**

```python
condition_first_steps = reverb.structured_writer.Condition.step_index() < 10

config = reverb.structured_writer.create_config(
    pattern, 
    table='transition',
    conditions=[condition_first_steps]
)
```

**Skipping terminal states:**

```python
def condition_fn(step):
    return step[rlds.IS_TERMINAL] == False

condition_terminal = condition_fn(
    reverb.structured_writer.Condition.data(step_spec)
)
```

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:248-262](), [rlds/examples/rlds_dataset_patterns.ipynb:270-289]()

## Integration with Reverb Tables

Reverb patterns enable seamless integration between offline RLDS datasets and online experience replay systems. The same pattern definitions work for both transforming stored datasets and inserting data into Reverb tables.

```mermaid
graph TB
    subgraph "Pattern Definition"
        TF["Transform Function<br/>transition()"]
        Spec["Step Spec<br/>from dataset"]
    end
    
    subgraph "Offline Path: RLDS Dataset"
        RLDSData["RLDS Episodes"]
        PMT["pattern_map_from_transform()"]
        OfflineDS["Transition Dataset"]
    end
    
    subgraph "Online Path: Reverb Table"
        ReverbServer["Reverb Server<br/>with Table"]
        Writer["client.structured_writer()"]
        OnlineDS["Sample from Table"]
    end
    
    TF --> PMT
    TF --> PFT["pattern_from_transform()"]
    Spec --> PFT
    PFT --> Config["create_config()"]
    Config --> Writer
    
    RLDSData --> PMT
    PMT --> OfflineDS
    
    RLDSData -->|"Insert steps"| Writer
    Writer -->|"Apply pattern"| ReverbServer
    ReverbServer -->|"Sample transitions"| OnlineDS
    
    OfflineDS -.->|"Same structure"| OnlineDS
```

**Sources:** [rlds/examples/rlds_reverb_patterns.ipynb:43-52](), [rlds/examples/rlds_reverb_patterns.ipynb:482-485]()

### Offline Dataset Transformation

Transform stored RLDS episodes into transitions using patterns:

```python
pattern_dataset = rlds.transformations.pattern_map_from_transform(
    episodes_dataset=loaded_dataset,
    transform_fn=transition,
    respect_episode_boundaries=True
)
```

**Sources:** [rlds/examples/rlds_reverb_patterns.ipynb:466-474]()

### Online Reverb Insertion

Insert steps into Reverb table with the same pattern:

```python
# Create pattern configuration
step_spec = rlds.transformations.step_spec(loaded_dataset)
pattern = reverb.structured_writer.pattern_from_transform(step_spec, transition)
config = reverb.structured_writer.create_config(pattern, table='transition')

# Write steps to Reverb
reverb_writer = client.structured_writer(configs=[config])
for step in steps_dataset:
    reverb_writer.append(data=step)
    if step[rlds.IS_LAST]:
        reverb_writer.end_episode(clear_buffers=True)
```

**Sources:** [rlds/examples/rlds_reverb_patterns.ipynb:515-522]()

### Reverb Server Configuration

When using patterns with Reverb tables, the table signature must match the pattern output:

```python
simple_server = reverb.Server(
    tables=[
        reverb.Table(
            name='transition',
            sampler=reverb.selectors.Uniform(),
            remover=reverb.selectors.Fifo(),
            max_size=int(1e6),
            signature={
                'action': tf.TensorSpec([], tf.int64),
                'observation': tf.TensorSpec([10, 5], tf.float32),
                'next_observation': tf.TensorSpec([10, 5], tf.float32),
            },
        )
    ]
)
```

**Sources:** [rlds/examples/rlds_reverb_patterns.ipynb:319-341]()

## Technical Details

### Episode Boundary Handling

The `respect_episode_boundaries` parameter controls whether patterns can create output elements that span multiple episodes:

| Setting | Behavior | Use Case |
|---------|----------|----------|
| `True` | Patterns only use steps from single episode | Prevents mixing unrelated experience |
| `False` | Patterns can span episode boundaries | Maximizes data utilization |

When `respect_episode_boundaries=True`, patterns reset internal buffers at episode ends, identified by `step[rlds.IS_LAST]` or custom `is_end_of_episode` functions.

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:363-365](), [rlds/examples/rlds_reverb_patterns.ipynb:469]()

### Buffer Management and Access

Patterns maintain an internal buffer of recent steps. The buffer size depends on the pattern's requirements:

```mermaid
graph LR
    subgraph "Step Stream"
        direction LR
        Step1["Step 0"] --> Step2["Step 1"]
        Step2 --> Step3["Step 2"]
        Step3 --> Step4["Step 3"]
        Step4 --> Step5["Step 4"]
    end
    
    subgraph "Pattern Buffer (Size=2)"
        direction TB
        Idx2["Index [-2]<br/>Step 3"]
        Idx1["Index [-1]<br/>Step 4"]
    end
    
    subgraph "Output"
        Trans["Transition<br/>(s3,a3,r3,s4)"]
    end
    
    Step4 --> Idx2
    Step5 --> Idx1
    Idx2 --> Trans
    Idx1 --> Trans
```

The buffer automatically advances as new steps arrive, maintaining sufficient history to satisfy pattern requirements. An implicit condition ensures patterns only trigger when the buffer contains enough steps.

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:119-132](), [rlds/examples/rlds_dataset_patterns.ipynb:236-239]()

### Step Spec Extraction

Before creating patterns, extract the step specification from the dataset:

```python
step_spec = rlds.transformations.step_spec(dataset)
```

This function analyzes the dataset structure to determine step tensor shapes and dtypes, required for pattern creation and Reverb table configuration.

**Sources:** [rlds/examples/rlds_dataset_patterns.ipynb:110](), [rlds/examples/rlds_reverb_patterns.ipynb:380]()

### Performance Considerations

Pattern-based transformations leverage TensorFlow's graph optimization:

- **Batching**: Apply patterns after batching when possible for better throughput
- **Prefetching**: Use `.prefetch()` on pattern datasets to overlap computation
- **Episode boundaries**: Setting `respect_episode_boundaries=False` increases output rate but may reduce sample quality

For detailed performance optimization strategies, see [Performance Optimization](#7.2).

**Sources:** [docs/transformations.md:1-10]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [docs/transformations.md](docs/transformations.md)
- [rlds/transformations/flexible_batch.py](rlds/transformations/flexible_batch.py)
- [rlds/transformations/flexible_batch_test.py](rlds/transformations/flexible_batch_test.py)

</details>



## Purpose and Scope

This page covers performance optimization techniques for RLDS data pipelines. It focuses on batch size auto-tuning, efficient batching strategies, and RLDS-specific performance considerations when processing episodic datasets. For information about batching transformations and windowing operations, see [Batching and Windowing](#5.2). For general dataset transformation operations, see [Data Transformations](#5).

RLDS datasets expose data as `tf.data.Dataset` objects, which means many of TensorFlow's [performance optimization techniques](https://www.tensorflow.org/guide/data_performance#optimize_performance) apply. However, RLDS datasets have unique characteristics (nested structure, variable-length episodes) that require specialized optimization strategies.

Sources: [README.md:225-239](), [docs/transformations.md:1-6]()

---

## Batch Size Auto-Tuning

### Overview

RLDS provides automatic batch size selection through the `BATCH_AUTO_TUNE` constant and the `get_batch_size()` function. This optimization balances the overhead of batching operations against the efficiency gains from processing multiple elements together.

### Constants and Configuration

| Constant | Value | Purpose |
|----------|-------|---------|
| `BATCH_AUTO_TUNE` | `-1` | Sentinel value indicating automatic batch size selection |
| `DEFAULT_BATCH_SIZE_IN_BYTES` | `200,000` | Target batch size in bytes (200 KB) for optimal performance |

The `DEFAULT_BATCH_SIZE_IN_BYTES` value was selected experimentally to balance batching costs versus map/reduce operation costs.

Sources: [rlds/transformations/flexible_batch.py:33-42]()

### Auto-Tuning Algorithm

```mermaid
flowchart TD
    Input["batch(dataset, size=BATCH_AUTO_TUNE)"]
    CheckAuto{"size == BATCH_AUTO_TUNE?"}
    UseProvided["Use provided batch size"]
    CheckSteps{"STEPS in element_spec?"}
    GetEpisodeSpec["spec = dataset.element_spec[STEPS].element_spec"]
    GetStepSpec["spec = dataset.element_spec"]
    CalcSize["step_size_in_bytes = size_from_spec(spec)"]
    Compute["batch_size = max(1, 200000 // step_size_in_bytes)"]
    Return["Return batch_size"]
    
    Input --> CheckAuto
    CheckAuto -->|No| UseProvided
    CheckAuto -->|Yes| CheckSteps
    CheckSteps -->|Yes Episodes| GetEpisodeSpec
    CheckSteps -->|No Steps| GetStepSpec
    GetEpisodeSpec --> CalcSize
    GetStepSpec --> CalcSize
    CalcSize --> Compute
    Compute --> Return
    UseProvided --> Return
```

**Diagram: Automatic Batch Size Calculation Flow**

The `get_batch_size()` function implements this logic:

1. If a specific `optimization_batch_size` is provided (not `BATCH_AUTO_TUNE`), it uses that value
2. Otherwise, it inspects the dataset's element spec to determine the size of individual elements
3. For episode datasets, it examines the step spec within episodes
4. It calculates the byte size of a single element using `shape_ops.size_from_spec()`
5. It computes the optimal batch size as `max(1, DEFAULT_BATCH_SIZE_IN_BYTES // step_size_in_bytes)`

This ensures at least one element per batch while targeting ~200 KB batches.

Sources: [rlds/transformations/flexible_batch.py:44-64]()

---

## Flexible Batching API

### The `batch()` Function

The `batch()` function in `flexible_batch.py` provides an optimized batching interface with automatic size tuning:

```python
rlds.transformations.batch(
    dataset,
    size=BATCH_AUTO_TUNE,
    shift=None,
    stride=1,
    drop_remainder=False
)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `size` | `int` | `BATCH_AUTO_TUNE` | Number of elements per batch; `-1` enables auto-tuning |
| `shift` | `Optional[int]` | `None` | Increment for next batch start index; defaults to `size` |
| `stride` | `int` | `1` | Increment for selecting elements within a batch |
| `drop_remainder` | `bool` | `False` | Whether to drop incomplete final batches |

### Batching Strategies

```mermaid
flowchart LR
    subgraph "Non-Overlapping Batches"
        DS1["[1,2,3,4,5,6]"] --> B1["batch(size=2, shift=2)"]
        B1 --> R1["[[1,2], [3,4], [5,6]]"]
    end
    
    subgraph "Overlapping Batches (Sliding Window)"
        DS2["[1,2,3,4,5,6]"] --> B2["batch(size=3, shift=1)"]
        B2 --> R2["[[1,2,3], [2,3,4], [3,4,5], [4,5,6]]"]
    end
    
    subgraph "Strided Batches"
        DS3["[1,2,3,4,5,6]"] --> B3["batch(size=2, stride=2)"]
        B3 --> R3["[[1,3], [2,4], [3,5]]"]
    end
```

**Diagram: Batching Strategy Comparison**

**Optimization Paths:**

1. **Simple batching** (`shift == size` and `stride == 1`): Uses `tf.data.Dataset.batch()` directly for maximum efficiency
2. **Sliding window** (`shift != size` or `stride != 1`): Uses internal `_SlideDataset` implementation for overlapping batches
3. **Fallback**: For older TensorFlow versions, uses `window()` transformation with `flat_map()`

Sources: [rlds/transformations/flexible_batch.py:187-244]()

### Internal Implementation Details

```mermaid
graph TB
    subgraph "batch() Function Flow"
        Start["batch(dataset, size, shift, stride, drop_remainder)"]
        AutoSize["size = get_batch_size(dataset, size)"]
        DefaultShift{"shift is None?"}
        SetShift["shift = size"]
        CheckSimple{"shift == size AND stride == 1?"}
        SimpleBatch["dataset.batch(size, drop_remainder)"]
        TrySlide["Try _SlideDataset"]
        CatchError{"TypeError?"}
        WindowFallback["Use window() + flat_map()"]
        CheckDict{"element_spec is dict?"}
        MapBatch["_windowed_map_to_batch()"]
        DirectBatch["windowed_ds.batch(size)"]
        Done["Return batched dataset"]
        
        Start --> AutoSize
        AutoSize --> DefaultShift
        DefaultShift -->|Yes| SetShift
        DefaultShift -->|No| CheckSimple
        SetShift --> CheckSimple
        CheckSimple -->|Yes| SimpleBatch
        CheckSimple -->|No| TrySlide
        SimpleBatch --> Done
        TrySlide --> CatchError
        CatchError -->|No error| Done
        CatchError -->|TypeError| WindowFallback
        WindowFallback --> CheckDict
        CheckDict -->|Yes| MapBatch
        CheckDict -->|No| DirectBatch
        MapBatch --> Done
        DirectBatch --> Done
    end
```

**Diagram: Flexible Batch Implementation Logic**

The implementation includes a fallback mechanism for older TensorFlow versions that don't support the `drop_remainder` parameter in the sliding window operation.

Sources: [rlds/transformations/flexible_batch.py:106-244]()

---

## General Performance Principles

### Core Optimization Techniques

When working with RLDS datasets, apply these standard `tf.data.Dataset` optimizations:

```mermaid
graph LR
    subgraph "Optimization Pipeline"
        Load["Load Dataset"]
        Cache["cache()"]
        Shuffle["shuffle(buffer_size)"]
        Map["map(fn, num_parallel_calls=AUTO)"]
        Batch["batch(size)"]
        Prefetch["prefetch(buffer_size=AUTO)"]
        Train["Training Loop"]
        
        Load --> Cache
        Cache --> Shuffle
        Shuffle --> Map
        Map --> Batch
        Batch --> Prefetch
        Prefetch --> Train
    end
```

**Diagram: Typical Optimized Pipeline Structure**

**Key Techniques:**

1. **Prefetching**: Use `prefetch(tf.data.AUTOTUNE)` at the end of the pipeline to overlap data loading with training
2. **Parallel mapping**: Use `num_parallel_calls=tf.data.AUTOTUNE` in `map()` operations
3. **Caching**: Apply `cache()` after expensive transformations to avoid recomputation
4. **Batching**: Use auto-tuning batch sizes via `rlds.transformations.batch(size=BATCH_AUTO_TUNE)`

### Pipeline Ordering Best Practices

| Operation | Recommended Position | Reason |
|-----------|---------------------|--------|
| `cache()` | After expensive ops, before shuffle | Caches preprocessed data |
| `shuffle()` | After cache, before map | Randomizes without recomputing |
| `map()` with transforms | After shuffle, before batch | Per-element transformations |
| `batch()` | After map, before prefetch | Group elements efficiently |
| `prefetch()` | End of pipeline | Overlap loading with consumption |

Sources: [README.md:227-238]()

---

## RLDS-Specific Considerations

### Nested Dataset Structure Optimization

RLDS datasets have a unique nested structure where each episode contains a `tf.data.Dataset` of steps. This requires special handling:

```mermaid
graph TB
    subgraph "Episode Dataset Processing"
        EpDS["Episode Dataset<br/>(tf.data.Dataset)"]
        
        subgraph "Option 1: Flatten First"
            Flat["flatten episode → steps"]
            MapSteps["map_steps()"]
            BatchSteps["batch() steps"]
        end
        
        subgraph "Option 2: Process Nested"
            MapNested["map_nested_steps()"]
            ApplyNested["apply_nested_steps()"]
        end
        
        subgraph "Option 3: Batch Episodes"
            OptBatch["Use optimization_batch_size<br/>in nested operations"]
        end
        
        EpDS --> Flat
        EpDS --> MapNested
        EpDS --> OptBatch
        
        Flat --> MapSteps
        MapSteps --> BatchSteps
        
        MapNested --> ApplyNested
    end
```

**Diagram: Episode Processing Strategies**

**Optimization Strategies:**

1. **Flatten for step-level processing**: Convert episode datasets to step datasets using `flat_map(lambda x: x[rlds.STEPS])` before applying transformations
2. **Use nested operations with batching**: Functions like `map_nested_steps()` accept an `optimization_batch_size` parameter
3. **Consider memory vs. speed tradeoffs**: Processing entire episodes at once may be faster but uses more memory

### Memory Management

From the README FAQ, when dealing with large episodes:

**Problem**: TFDS loads multiple partitions in parallel by default, which can cause high memory usage with large episodes.

**Solution**: Configure the `read_config` parameter:

```python
# Example: Reduce parallel reads to limit memory
read_config = tfds.ReadConfig(
    skip_prefetch=True,  # Disable automatic prefetching
    num_parallel_calls_for_decode=1,  # Reduce parallelism
)

dataset = tfds.load(
    'dataset_name',
    read_config=read_config,
    split='train'
)
```

Sources: [README.md:293-297]()

### Randomization and Interleaving

For algorithms that process steps in random order:

**Strategy 1: Interleave Multiple Dataset Copies**

```python
def ds_loader():
    episode_dataset = tfds.load(...)
    step_dataset = episode_dataset.flat_map(lambda x: x[rlds.STEPS])
    return step_dataset

# Load N interleaved copies for better randomization
dataset = tf.data.Dataset.range(1, N).interleave(
    ds_loader,
    cycle_length=...,
    block_length=...
)
```

**Strategy 2: Use Disjoint Splits**

To avoid loading each step N times, construct each dataset copy using disjoint splits:

```python
splits = [f'train[{i}shard]' for i in range(num_shards)]
datasets = [tfds.load('dataset', split=split) for split in splits]
```

Sources: [README.md:242-271]()

---

## Performance Measurement and Profiling

### Key Performance Metrics

| Metric | How to Measure | Target |
|--------|---------------|--------|
| Throughput | Steps/second during training | Maximize |
| Memory Usage | Peak RAM during iteration | Below available memory |
| Batch Processing Time | Time per `next()` call | Minimize |
| Pipeline Utilization | TensorBoard profiler | Minimize idle time |

### Identifying Bottlenecks

```mermaid
flowchart TD
    Start["Slow Training?"]
    CheckGPU{"GPU Utilization High?"}
    CheckMem{"High Memory Usage?"}
    CheckPrefetch{"Using prefetch()?"}
    CheckParallel{"Using parallel map()?"}
    CheckBatch{"Using auto-tune batch?"}
    
    FixPrefetch["Add prefetch(AUTOTUNE)"]
    FixParallel["Add num_parallel_calls=AUTOTUNE"]
    FixBatch["Use BATCH_AUTO_TUNE"]
    ReduceMem["Reduce read parallelism"]
    OptimizeModel["Optimize model/transforms"]
    Good["Pipeline Optimized"]
    
    Start --> CheckGPU
    CheckGPU -->|Low| CheckPrefetch
    CheckGPU -->|High| OptimizeModel
    CheckPrefetch -->|No| FixPrefetch
    CheckPrefetch -->|Yes| CheckParallel
    CheckParallel -->|No| FixParallel
    CheckParallel -->|Yes| CheckBatch
    CheckBatch -->|No| FixBatch
    CheckBatch -->|Yes| CheckMem
    CheckMem -->|High| ReduceMem
    CheckMem -->|Normal| Good
    
    FixPrefetch --> Start
    FixParallel --> Start
    FixBatch --> Start
    ReduceMem --> Start
```

**Diagram: Performance Troubleshooting Flowchart**

### Code Entity Reference

| Function/Class | Location | Purpose |
|----------------|----------|---------|
| `get_batch_size()` | [rlds/transformations/flexible_batch.py:44-64]() | Auto-compute optimal batch size |
| `batch()` | [rlds/transformations/flexible_batch.py:187-244]() | Flexible batching with auto-tuning |
| `_SlideDataset` | [rlds/transformations/flexible_batch.py:106-136]() | Internal sliding window implementation |
| `_sliding_window_batch()` | [rlds/transformations/flexible_batch.py:138-184]() | Sliding window factory function |
| `size_from_spec()` | [rlds/transformations/shape_ops.py]() | Calculate tensor size in bytes from spec |
| `BATCH_AUTO_TUNE` | [rlds/transformations/flexible_batch.py:36]() | Constant for enabling auto-tuning |
| `DEFAULT_BATCH_SIZE_IN_BYTES` | [rlds/transformations/flexible_batch.py:41]() | Target batch size (200 KB) |

Sources: [rlds/transformations/flexible_batch.py:1-244]()

---

## Best Practices Summary

1. **Use auto-tuning**: Prefer `batch(size=BATCH_AUTO_TUNE)` over manually specified batch sizes
2. **Apply prefetching**: Always add `prefetch(tf.data.AUTOTUNE)` at the end of your pipeline
3. **Parallelize transformations**: Use `num_parallel_calls=tf.data.AUTOTUNE` in `map()` operations
4. **Flatten when appropriate**: For step-level processing, flatten episodes before transformations
5. **Monitor memory**: Adjust `read_config` if experiencing high memory usage with large episodes
6. **Profile your pipeline**: Use TensorBoard profiler to identify bottlenecks
7. **Consider caching**: Apply `cache()` after expensive preprocessing steps
8. **Optimize batch order**: Place `batch()` after element-wise transformations but before prefetch

For detailed examples and interactive demonstrations, refer to the [RLDS performance colab](https://colab.research.google.com/github/google-research/rlds/blob/main/rlds/examples/rlds_performance.ipynb).

Sources: [README.md:225-239](), [docs/transformations.md:1-6]()

---

# Page: Practical Examples

# Practical Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlds/examples/rlds_examples.ipynb](rlds/examples/rlds_examples.ipynb)
- [rlds/examples/rlds_tutorial.ipynb](rlds/examples/rlds_tutorial.ipynb)

</details>



This page demonstrates common use cases for RLDS in reinforcement learning workflows. Each example shows a complete pipeline from loading data to preparing it for training, using actual RLDS transformations and patterns.

For basic dataset operations and transformations, see [Data Transformations](#5). For information about creating new RLDS datasets, see [Creating Datasets](#4).

## Overview of Example Workflows

RLDS supports three primary use cases in offline reinforcement learning:

| Use Case | Key Operations | Typical Dataset Format |
|----------|---------------|----------------------|
| Learning from Demonstrations | Transition generation, absorbing states, trajectory batching | Expert episodes with full trajectories |
| Offline RL | Return computation, trajectory sampling, value estimation | Mixed-quality episodes with varying returns |
| Dataset Processing | Format conversion, statistics computation, data filtering | Existing RL datasets (D4RL, RLU, etc.) |

The following sections provide end-to-end examples for each scenario.

---

## Example 1: Learning from Demonstrations Pipeline

### Use Case Description

Behavioral cloning and imitation learning require converting expert demonstrations into state-action pairs or short trajectories. This example shows how to:
1. Load demonstration data from TFDS
2. Create transitions (s, a, s') tuples
3. Add absorbing states for episodic tasks
4. Batch data for neural network training

### Data Flow Diagram

```mermaid
graph LR
    A["TFDS Episodes"] --> B["rlds.transformations.flatten"]
    B --> C["Steps Dataset"]
    C --> D["batch(2, drop_remainder=False)"]
    D --> E["Transitions (s,a,s')"]
    E --> F["concat_if_terminal"]
    F --> G["Training Batches<br/>with Absorbing States"]
```

### Implementation Pattern

**Step 1: Load and Flatten Episodes**

```python
import tensorflow_datasets as tfds
import rlds

# Load expert demonstrations
dataset = tfds.load('d4rl_mujoco_halfcheetah/v2-expert', split='train')

# Convert episodes to flat steps
steps_dataset = dataset.flat_map(lambda episode: episode[rlds.STEPS])
```

The `flat_map` operation converts the nested episode structure into a sequential stream of steps, discarding episode boundaries.

**Step 2: Create Transitions**

Transitions require consecutive steps `(s_t, a_t, r_t, s_{t+1})`. Use batching to create overlapping windows:

```python
# Create overlapping pairs of consecutive steps
transitions = steps_dataset.batch(2, drop_remainder=False)

def create_transition(batch):
    """Convert batch of 2 consecutive steps into (s, a, r, s') format."""
    return {
        'observation': batch['observation'][0],
        'action': batch['action'][0],
        'reward': batch['reward'][0],
        'next_observation': batch['observation'][1],
        'discount': batch['discount'][0],
        'is_terminal': batch['is_last'][0]
    }

transitions = transitions.map(create_transition)
```

**Step 3: Add Absorbing States**

For episodic tasks, add absorbing states after terminal states to improve value function learning:

```python
# Add absorbing states using rlds.transformations.concat_if_terminal
absorbing_dataset = rlds.transformations.concat_if_terminal(
    dataset=transitions,
    step_spec=transitions.element_spec
)
```

The `concat_if_terminal` function appends a synthetic absorbing state after each terminal transition, helping algorithms learn proper terminal value estimates.

Sources: [rlds/examples/rlds_tutorial.ipynb:173-300](), [rlds/transformations/dataset_concat.py]()

### Transition Format Details

```mermaid
graph TB
    subgraph "Original Steps"
        S1["Step t:<br/>{obs, action, reward}"]
        S2["Step t+1:<br/>{obs, action, reward}"]
        S3["Step t+2 (terminal):<br/>{obs, action, reward}"]
    end
    
    subgraph "Generated Transitions"
        T1["Transition 1:<br/>{s_t, a_t, r_t, s_t+1}"]
        T2["Transition 2:<br/>{s_t+1, a_t+1, r_t+1, s_t+2}"]
        T3["Terminal Transition:<br/>{s_t+2, a_t+2, r_t+2, absorbing}"]
    end
    
    S1 --> T1
    S2 --> T1
    S2 --> T2
    S3 --> T2
    S3 --> T3
```

### Complete Pipeline Code Structure

```python
def prepare_demonstration_dataset(dataset_name, batch_size=256):
    """Complete pipeline for behavioral cloning from demonstrations."""
    
    # 1. Load dataset
    dataset = tfds.load(dataset_name, split='train')
    
    # 2. Flatten to steps
    steps = dataset.flat_map(lambda ep: ep[rlds.STEPS])
    
    # 3. Create transitions (2 consecutive steps)
    transitions = steps.batch(2, drop_remainder=False).map(create_transition)
    
    # 4. Add absorbing states
    with_absorbing = rlds.transformations.concat_if_terminal(
        transitions, 
        step_spec=transitions.element_spec
    )
    
    # 5. Batch for training
    training_data = with_absorbing.batch(batch_size)
    
    # 6. Prefetch for performance
    training_data = training_data.prefetch(tf.data.AUTOTUNE)
    
    return training_data
```

Sources: [rlds/transformations/dataset_concat.py](), [rlds/transformations/__init__.py]()

---

## Example 2: Offline Reinforcement Learning Dataset Preparation

### Use Case Description

Offline RL algorithms (CQL, IQL, etc.) require computing returns, filtering trajectories by quality, and sampling trajectory segments. This example demonstrates:
1. Loading mixed-quality episodes
2. Computing returns and advantages
3. Computing dataset statistics
4. Creating fixed-length trajectory windows

### Architecture Overview

```mermaid
graph TB
    A["TFDS Dataset<br/>d4rl_mujoco_walker2d"] --> B["Filter Episodes<br/>by Return"]
    B --> C["Compute Statistics<br/>mean_and_std"]
    C --> D["Add Return Labels<br/>map_nested_steps"]
    D --> E["Create Windows<br/>flexible_batch"]
    E --> F["Training Batches<br/>Trajectories of length N"]
```

### Computing Episode Returns

**Step 1: Calculate Returns for Each Episode**

```python
import tensorflow_datasets as tfds
import rlds
import tensorflow as tf

# Load offline RL dataset
dataset = tfds.load('d4rl_mujoco_walker2d/v2-medium', split='train')

def compute_episode_return(episode):
    """Compute sum of rewards for an episode."""
    steps = episode[rlds.STEPS]
    
    # Sum all rewards in the episode
    total_return = steps.reduce(
        tf.constant(0.0),
        lambda acc, step: acc + step['reward']
    )
    
    # Add return as episode metadata
    episode['episode_return'] = total_return
    return episode

# Compute returns for all episodes
dataset_with_returns = dataset.map(compute_episode_return)
```

**Step 2: Filter by Quality**

```python
# Keep only episodes with return above median
def filter_high_quality(episode):
    """Filter episodes based on return threshold."""
    return episode['episode_return'] > median_return

filtered_dataset = dataset_with_returns.filter(filter_high_quality)
```

Sources: [rlds/transformations/nested_ops.py]()

### Computing Dataset Statistics

RLDS provides utilities for computing mean and standard deviation across datasets:

```python
# Compute statistics for normalization
stats = rlds.transformations.mean_and_std(
    dataset=filtered_dataset,
    fields=['observation', 'action']
)

# stats contains: {'observation': {'mean': ..., 'std': ...}, 'action': {...}}
```

The `mean_and_std` function processes the entire dataset and returns statistics for specified fields, useful for normalizing inputs to neural networks.

Sources: [rlds/transformations/dataset_stats.py]()

### Creating Trajectory Windows

**Fixed-Length Trajectory Sampling**

```python
# Flatten episodes to steps
steps_dataset = filtered_dataset.flat_map(lambda ep: ep[rlds.STEPS])

# Create overlapping trajectory windows of length 10
trajectory_length = 10
trajectories = rlds.transformations.flexible_batch(
    dataset=steps_dataset,
    batch_size=trajectory_length,
    drop_remainder=True
)

# Each element now contains 10 consecutive steps
```

The `flexible_batch` transformation creates sliding windows with automatic performance tuning.

Sources: [rlds/transformations/flexible_batch.py]()

### Trajectory Windowing Visualization

```mermaid
graph LR
    subgraph "Episode Steps"
        S1["s_0"] --> S2["s_1"]
        S2 --> S3["s_2"]
        S3 --> S4["s_3"]
        S4 --> S5["s_4"]
        S5 --> S6["s_5"]
    end
    
    subgraph "Trajectory Windows (length=3)"
        W1["Window 1:<br/>[s_0, s_1, s_2]"]
        W2["Window 2:<br/>[s_1, s_2, s_3]"]
        W3["Window 3:<br/>[s_2, s_3, s_4]"]
    end
    
    S1 -.-> W1
    S2 -.-> W2
    S3 -.-> W3
```

### Computing Advantages and Returns

For value-based methods, compute discounted returns:

```python
def compute_returns(episode, gamma=0.99):
    """Add return-to-go for each step in episode."""
    steps = episode[rlds.STEPS]
    
    # Convert to list for reverse iteration
    steps_list = list(steps.as_numpy_iterator())
    
    # Compute returns backwards
    returns = []
    g = 0.0
    for step in reversed(steps_list):
        g = step['reward'] + gamma * g
        returns.append(g)
    returns.reverse()
    
    # Add returns to steps
    def add_return(step, return_value):
        step['return'] = return_value
        return step
    
    # Use map_nested_steps to add returns
    return episode

# Apply to dataset
dataset_with_returns = dataset.map(
    lambda ep: compute_returns(ep, gamma=0.99)
)
```

Sources: [rlds/transformations/nested_ops.py]()

### Complete Offline RL Pipeline

```python
def prepare_offline_rl_dataset(
    dataset_name,
    trajectory_length=10,
    min_return_percentile=25,
    gamma=0.99
):
    """Complete pipeline for offline RL training."""
    
    # 1. Load dataset
    dataset = tfds.load(dataset_name, split='train')
    
    # 2. Compute episode returns
    dataset = dataset.map(lambda ep: compute_episode_return(ep))
    
    # 3. Filter low-quality episodes
    return_threshold = compute_percentile(dataset, min_return_percentile)
    dataset = dataset.filter(lambda ep: ep['episode_return'] > return_threshold)
    
    # 4. Compute normalization statistics
    stats = rlds.transformations.mean_and_std(
        dataset=dataset,
        fields=['observation', 'action']
    )
    
    # 5. Add return-to-go for each step
    dataset = dataset.map(lambda ep: compute_returns(ep, gamma))
    
    # 6. Flatten and create trajectory windows
    steps = dataset.flat_map(lambda ep: ep[rlds.STEPS])
    trajectories = rlds.transformations.flexible_batch(
        steps, 
        batch_size=trajectory_length
    )
    
    # 7. Normalize observations and actions
    trajectories = trajectories.map(
        lambda traj: normalize_trajectory(traj, stats)
    )
    
    return trajectories, stats
```

Sources: [rlds/transformations/flexible_batch.py](), [rlds/transformations/dataset_stats.py](), [rlds/transformations/nested_ops.py]()

---

## Example 3: Working with Existing Datasets

### Use Case Description

RLDS integrates with existing RL dataset collections like D4RL and RL Unplugged. This example shows how to:
1. Load datasets from TFDS catalog
2. Inspect dataset structure
3. Apply standard preprocessing
4. Convert between different alignments (SAR vs RSA)

### Available Dataset Collections

```mermaid
graph TB
    TFDS["TFDS Catalog"] --> D4RL["D4RL Datasets<br/>d4rl_mujoco_*<br/>d4rl_antmaze_*"]
    TFDS --> RLU["RL Unplugged<br/>rlu_atari_*<br/>rlu_dmlab_*"]
    TFDS --> RLDS_Native["RLDS Datasets<br/>Custom datasets"]
    
    D4RL --> Mujoco["Locomotion Tasks<br/>halfcheetah, walker2d, etc."]
    D4RL --> AntMaze["Navigation Tasks<br/>antmaze-*"]
    
    RLU --> Atari["Atari Games<br/>Pong, Breakout, etc."]
    RLU --> DMlab["DeepMind Lab<br/>3D navigation"]
```

### Loading and Inspecting Datasets

**Step 1: Load D4RL Dataset**

```python
import tensorflow_datasets as tfds
import rlds

# Available D4RL datasets
dataset_variants = [
    'd4rl_mujoco_halfcheetah/v2-medium',
    'd4rl_mujoco_walker2d/v2-medium-expert',
    'd4rl_antmaze/umaze-v0'
]

# Load a specific variant
dataset = tfds.load(
    'd4rl_mujoco_walker2d/v2-medium',
    split='train[:100]'  # First 100 episodes
)
```

**Step 2: Inspect Dataset Structure**

```python
# Examine episode structure
for episode in dataset.take(1):
    print("Episode metadata:", {k: v for k, v in episode.items() if k != rlds.STEPS})
    
    # Examine steps
    steps = episode[rlds.STEPS]
    print("Step spec:", steps.element_spec)
    
    # Count steps in episode
    step_count = rlds.transformations.episode_length(episode)
    print(f"Episode length: {step_count}")
```

The output shows the episode structure defined in [rlds_types.py]():

```
Episode metadata: {}
Step spec: {
    'action': TensorSpec(shape=(6,), dtype=tf.float32),
    'discount': TensorSpec(shape=(), dtype=tf.float32),
    'is_first': TensorSpec(shape=(), dtype=tf.bool),
    'is_last': TensorSpec(shape=(), dtype=tf.bool),
    'is_terminal': TensorSpec(shape=(), dtype=tf.bool),
    'observation': TensorSpec(shape=(17,), dtype=tf.float32),
    'reward': TensorSpec(shape=(), dtype=tf.float32)
}
```

Sources: [rlds/examples/rlds_tutorial.ipynb:122-216](), [rlds_types.py]()

### Dataset Comparison Table

| Dataset Collection | Environment Type | Episode Length | Observation Space | Action Space |
|-------------------|------------------|----------------|-------------------|--------------|
| D4RL MuJoCo | Continuous control | 1000 steps | 11-17 dimensional | 3-6 dimensional |
| D4RL AntMaze | Navigation | Variable | 29 dimensional | 8 dimensional |
| RLU Atari | Discrete control | Variable | 84x84x4 images | 18 discrete actions |
| RLU DMlab | 3D navigation | Variable | 72x96x3 images | Variable discrete |

### Alignment Conversion

RLDS stores data in SAR (State-Action-Reward) alignment by default, where each step contains:
- Current observation (s_t)
- Action taken (a_t)
- Reward received (r_t)

Some algorithms require RSA (Reward-State-Action) alignment where reward r_{t-1} is paired with observation s_t.

**Converting SAR to RSA:**

```python
# Convert from SAR to RSA alignment
def convert_to_rsa(dataset):
    """Shift reward field to align with next state."""
    steps = dataset.flat_map(lambda ep: ep[rlds.STEPS])
    
    # Use shift_keys to change alignment
    rsa_steps = rlds.transformations.shift_keys(
        dataset=steps,
        keys=['reward'],
        forward=True
    )
    
    return rsa_steps
```

The `shift_keys` function shifts specified fields forward or backward in time to change alignment.

Sources: [rlds/transformations/alignment.py]()

### Alignment Visualization

```mermaid
graph TB
    subgraph "SAR Alignment (Default)"
        SAR1["Step t:<br/>obs_t, action_t, reward_t"]
        SAR2["Step t+1:<br/>obs_t+1, action_t+1, reward_t+1"]
    end
    
    subgraph "RSA Alignment (After shift_keys)"
        RSA1["Step t:<br/>reward_t-1, obs_t, action_t"]
        RSA2["Step t+1:<br/>reward_t, obs_t+1, action_t+1"]
    end
    
    SAR1 -.->|shift_keys| RSA1
    SAR2 -.->|shift_keys| RSA2
```

### Processing RL Unplugged Atari

Atari datasets have image observations requiring different preprocessing:

```python
import tensorflow as tf

# Load RL Unplugged Atari dataset
dataset = tfds.load('rlu_atari/Pong_run_1', split='train')

def preprocess_atari_step(step):
    """Preprocess Atari observations and actions."""
    # Observations are already preprocessed as 84x84x4
    obs = step['observation']
    
    # Normalize pixel values to [0, 1]
    obs = tf.cast(obs, tf.float32) / 255.0
    
    # One-hot encode discrete actions
    action = tf.one_hot(step['action'], depth=18)
    
    return {
        'observation': obs,
        'action': action,
        'reward': step['reward'],
        'discount': step['discount'],
        'is_terminal': step['is_terminal']
    }

# Apply preprocessing
steps = dataset.flat_map(lambda ep: ep[rlds.STEPS])
preprocessed = steps.map(preprocess_atari_step)
```

Sources: [rlds/examples/rlds_tutorial.ipynb]()

### Computing Dataset Statistics Across Collections

**Computing Mean Return per Dataset:**

```python
def analyze_dataset_quality(dataset_name):
    """Compute quality metrics for a dataset."""
    dataset = tfds.load(dataset_name, split='train')
    
    # Compute episode returns
    returns = []
    for episode in dataset:
        episode_return = 0.0
        for step in episode[rlds.STEPS]:
            episode_return += step['reward'].numpy()
        returns.append(episode_return)
    
    # Compute statistics
    import numpy as np
    stats = {
        'num_episodes': len(returns),
        'mean_return': np.mean(returns),
        'std_return': np.std(returns),
        'min_return': np.min(returns),
        'max_return': np.max(returns)
    }
    
    return stats

# Analyze multiple datasets
datasets = [
    'd4rl_mujoco_halfcheetah/v2-medium',
    'd4rl_mujoco_halfcheetah/v2-expert',
    'd4rl_mujoco_halfcheetah/v2-random'
]

for dataset_name in datasets:
    stats = analyze_dataset_quality(dataset_name)
    print(f"{dataset_name}:")
    print(f"  Episodes: {stats['num_episodes']}")
    print(f"  Mean return: {stats['mean_return']:.2f} ± {stats['std_return']:.2f}")
    print(f"  Range: [{stats['min_return']:.2f}, {stats['max_return']:.2f}]")
```

### Combining Multiple Datasets

**Merging Different Dataset Splits:**

```python
# Combine multiple dataset variants
datasets = [
    tfds.load('d4rl_mujoco_walker2d/v2-medium', split='train'),
    tfds.load('d4rl_mujoco_walker2d/v2-medium-expert', split='train')
]

# Concatenate using tf.data
combined = datasets[0]
for ds in datasets[1:]:
    combined = combined.concatenate(ds)

# Or use rlds.transformations.concatenate for more control
combined = rlds.transformations.concatenate(
    datasets=datasets,
    pad_steps=True  # Pad episodes to same length if needed
)
```

The `concatenate` function intelligently combines datasets with potentially different schemas.

Sources: [rlds/transformations/dataset_concat.py]()

### Complete Multi-Dataset Processing Pipeline

```python
def create_mixed_quality_dataset(dataset_names, weights=None):
    """Create training dataset from multiple sources with sampling weights."""
    
    if weights is None:
        weights = [1.0] * len(dataset_names)
    
    # Load all datasets
    datasets = []
    for name in dataset_names:
        ds = tfds.load(name, split='train')
        datasets.append(ds)
    
    # Sample with weights
    choice_dataset = tf.data.Dataset.range(len(datasets)).repeat()
    choice_dataset = choice_dataset.map(
        lambda i: tf.random.categorical([weights], 1)[0, 0]
    )
    
    # Create sampling dataset
    def sample_from_datasets(idx):
        """Sample from appropriate dataset based on idx."""
        return datasets[idx].take(1)
    
    mixed_dataset = choice_dataset.flat_map(sample_from_datasets)
    
    return mixed_dataset

# Example: Mix medium and expert data with 3:1 ratio
dataset = create_mixed_quality_dataset(
    dataset_names=[
        'd4rl_mujoco_halfcheetah/v2-medium',
        'd4rl_mujoco_halfcheetah/v2-expert'
    ],
    weights=[3.0, 1.0]
)
```

Sources: [rlds/examples/rlds_tutorial.ipynb]()

---

## Performance Considerations

### Prefetching and Caching

All RLDS pipelines should use TensorFlow's performance optimization features:

```python
# Basic optimization
dataset = dataset.prefetch(tf.data.AUTOTUNE)

# Cache small datasets in memory
dataset = dataset.cache()

# Interleave episode loading for parallelism
dataset = dataset.interleave(
    lambda ep: ep,
    cycle_length=4,
    num_parallel_calls=tf.data.AUTOTUNE
)
```

### Batch Size Selection

| Use Case | Recommended Batch Size | Rationale |
|----------|----------------------|-----------|
| Behavioral Cloning | 256-512 transitions | Large batches stabilize supervised learning |
| Offline RL (CQL, IQL) | 256 transitions | Balance between computation and sample efficiency |
| Trajectory-based (Decision Transformer) | 32-64 trajectories | Memory constraints with long sequences |

### Pipeline Optimization Example

```python
def optimized_pipeline(dataset, batch_size=256):
    """Apply standard performance optimizations."""
    
    # 1. Shuffle episodes (if dataset fits in memory)
    dataset = dataset.shuffle(buffer_size=1000)
    
    # 2. Flatten to steps with parallel processing
    dataset = dataset.interleave(
        lambda ep: ep[rlds.STEPS],
        cycle_length=4,
        num_parallel_calls=tf.data.AUTOTUNE
    )
    
    # 3. Cache preprocessed steps
    dataset = dataset.cache()
    
    # 4. Shuffle steps
    dataset = dataset.shuffle(buffer_size=10000)
    
    # 5. Batch
    dataset = dataset.batch(batch_size)
    
    # 6. Prefetch
    dataset = dataset.prefetch(tf.data.AUTOTUNE)
    
    return dataset
```

Sources: [rlds/examples/rlds_tutorial.ipynb:232-233]()

---

## Summary of Key Patterns

| Pattern | Primary Functions | Use Case |
|---------|------------------|----------|
| Flatten episodes | `flat_map(lambda ep: ep[rlds.STEPS])` | Convert to steps dataset |
| Create transitions | `batch(2).map(create_transition)` | (s, a, s') tuples for value learning |
| Add absorbing states | `rlds.transformations.concat_if_terminal` | Terminal state handling |
| Trajectory windows | `rlds.transformations.flexible_batch` | Sequence models (transformers) |
| Compute statistics | `rlds.transformations.mean_and_std` | Normalization parameters |
| Change alignment | `rlds.transformations.shift_keys` | SAR ↔ RSA conversion |
| Filter episodes | `dataset.filter(predicate)` | Quality filtering |

Sources: [rlds/transformations/__init__.py](), [rlds/transformations/nested_ops.py](), [rlds/transformations/flexible_batch.py](), [rlds/transformations/dataset_concat.py](), [rlds/transformations/dataset_stats.py](), [rlds/transformations/alignment.py]()

---

# Page: Learning from Demonstrations

# Learning from Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformations.md](docs/transformations.md)
- [rlds/examples/rlds_examples.ipynb](rlds/examples/rlds_examples.ipynb)

</details>



## Purpose and Scope

This page provides a comprehensive, end-to-end example of preparing datasets for Learning from Demonstrations (LfD) using RLDS. LfD is a setup where an agent learns to imitate behavior from demonstration episodes without explicitly specified rewards. This page covers:

- Loading and sampling demonstration datasets
- Preparing observations by filtering and combining fields
- Converting episodes into transitions for algorithm consumption
- Implementing absorbing terminal states for imitation learning algorithms

For offline reinforcement learning with reward-based training, see [Offline Reinforcement Learning](#8.2). For detailed documentation on individual transformations used here, see [Data Transformations](#5). For general dataset processing patterns, see [TFDS Integration](#6).

---

## Learning from Demonstrations Overview

Learning from Demonstrations (LfD), also known as Imitation Learning, trains agents to replicate expert behavior from demonstration episodes. Unlike standard RL where reward functions guide learning, LfD uses the demonstrations themselves as the training signal.

The RLDS pipeline for LfD typically involves:

1. **Sampling episodes** - Select a subset of demonstrations for training
2. **Observation preparation** - Combine and filter observation fields for agent input
3. **Transition generation** - Convert episodic data into transitions (state, action, next_state tuples)
4. **Absorbing state handling** - Add special terminal state handling for certain IL algorithms

Sources: [rlds/examples/rlds_examples.ipynb:143-162]()

---

## Data Loading and Sampling

### Loading Demonstration Datasets

RLDS datasets are loaded through TFDS, which provides access to various demonstration datasets including Robosuite tasks, Atari demonstrations, and custom datasets.

```mermaid
graph TB
    TFDS["tfds.load()"]
    Dataset["tf.data.Dataset of Episodes"]
    Shuffle["dataset.shuffle()"]
    Take["dataset.take(K)"]
    Sampled["K Sampled Episodes"]
    
    TFDS -->|"loads"| Dataset
    Dataset -->|"randomize order"| Shuffle
    Shuffle -->|"select K episodes"| Take
    Take -->|"training subset"| Sampled
```

**Diagram: Episode Sampling Pipeline**

The sampling process ensures reproducibility through seeded shuffling and allows performance evaluation as a function of training data size.

```python
# Example from rlds_examples.ipynb
dataset = tfds.load(dataset_name, split=f'train[:{num_episodes_to_load}]')
dataset = dataset.shuffle(buffer_size, seed=42, reshuffle_each_iteration=False)
dataset = dataset.take(K)
```

**Key Parameters:**
- `num_episodes_to_load` - Total episodes to load from TFDS
- `buffer_size` - Shuffle buffer size for randomization
- `K` - Number of episodes to sample for training
- `seed` - Random seed for reproducible shuffling

Sources: [rlds/examples/rlds_examples.ipynb:132-186]()

---

## Observation Preparation

### Field Selection and Concatenation

Demonstration datasets often contain many observation fields (e.g., proprioceptive state, object state, images, depth maps). The agent typically needs a subset of these fields combined into a single observation tensor.

```mermaid
graph LR
    Episode["Episode Dataset"]
    Steps["rlds.STEPS"]
    MapNested["rlds.transformations.map_nested_steps()"]
    PrepFunc["prepare_observation()"]
    FilteredEps["Episodes with<br/>Prepared Observations"]
    
    Episode -->|"extract"| Steps
    Steps -->|"transform each step"| MapNested
    MapNested -->|"applies"| PrepFunc
    PrepFunc -->|"filters & flattens"| FilteredEps
    
    subgraph "prepare_observation() Function"
        ObsDict["step[rlds.OBSERVATION]<br/>{robot0_proprio-state,<br/>object-state, ...}"]
        Select["Select Fields"]
        Concat["tf.concat()"]
        FlatObs["Flattened Observation<br/>Vector"]
        
        ObsDict -->|"filter"| Select
        Select -->|"concatenate"| Concat
        Concat --> FlatObs
    end
```

**Diagram: Observation Preparation Transformation**

The `map_nested_steps` function applies a transformation to every step within each episode, preserving the episode structure.

**Implementation Pattern:**

```python
def prepare_observation(step):
    """Filters the observation to only keep the state and flattens it."""
    observation_names = ['robot0_proprio-state', 'object-state']
    step[rlds.OBSERVATION] = tf.concat(
        [step[rlds.OBSERVATION][key] for key in observation_names], axis=-1)
    return step

dataset = rlds.transformations.map_nested_steps(dataset, prepare_observation)
```

**Function Reference:**
- `rlds.transformations.map_nested_steps` - Applies transformation to each step individually within episodes
- `rlds.OBSERVATION` - Standard field name for observations in RLDS steps
- `tf.concat` - Concatenates selected observation fields into single tensor

Sources: [rlds/examples/rlds_examples.ipynb:188-194](), [docs/transformations.md:47-50]()

---

## Transition Generation

### Episode-to-Transition Conversion

Most RL algorithms consume transitions (s, a, r, s') rather than episodes. RLDS provides efficient mechanisms to convert episodes into transitions using overlapping windows.

```mermaid
graph TB
    subgraph "Episode Structure"
        Ep["Episode"]
        Steps["rlds.STEPS Dataset"]
        S0["Step 0:<br/>{obs, action, reward}"]
        S1["Step 1:<br/>{obs, action, reward}"]
        S2["Step 2:<br/>{obs, action, reward}"]
        SN["Step N:<br/>{obs, action, reward}"]
        
        Ep -->|"contains"| Steps
        Steps --> S0
        Steps --> S1
        Steps --> S2
        Steps --> SN
    end
    
    subgraph "Batching Process"
        BatchOp["rlds.transformations.batch(size=2, shift=1)"]
        B01["Batch [Step 0, Step 1]"]
        B12["Batch [Step 1, Step 2]"]
        B2N["Batch [Step 2, Step 3]"]
        
        Steps -->|"create overlapping windows"| BatchOp
        BatchOp --> B01
        BatchOp --> B12
        BatchOp --> B2N
    end
    
    subgraph "Transition Mapping"
        MapFunc["batch_to_transition()"]
        T0["Transition:<br/>{s_cur: obs[0],<br/>a: action[0],<br/>r: reward[0],<br/>s_next: obs[1]}"]
        T1["Transition:<br/>{s_cur: obs[1],<br/>a: action[1],<br/>r: reward[1],<br/>s_next: obs[2]}"]
        TN["Transition N"]
        
        B01 -->|"convert"| MapFunc
        MapFunc --> T0
        B12 -->|"convert"| MapFunc
        MapFunc --> T1
        B2N -->|"convert"| MapFunc
        MapFunc --> TN
    end
    
    TransDataset["Transitions Dataset<br/>for Training"]
    T0 --> TransDataset
    T1 --> TransDataset
    TN --> TransDataset
```

**Diagram: Episode to Transition Conversion Pipeline**

### Implementation Components

**1. Batch Creation with Overlap:**

```python
batched_steps = rlds.transformations.batch(episode[rlds.STEPS], size=2, shift=1)
```

Parameters:
- `size=2` - Creates 2-step windows (current step, next step)
- `shift=1` - Overlaps windows by 1 step, generating transitions from consecutive steps

**2. Batch-to-Transition Mapping:**

```python
def batch_to_transition(batch):
    """Converts a pair of consecutive steps to a custom transition format."""
    return {
        's_cur': batch[rlds.OBSERVATION][0],
        'a': batch[rlds.ACTION][0],
        'r': batch[rlds.REWARD][0],
        's_next': batch[rlds.OBSERVATION][1]
    }
```

**3. Complete Episode-to-Transitions Function:**

```python
def make_transition_dataset(episode):
    """Converts an episode of steps to a dataset of custom transitions."""
    batched_steps = rlds.transformations.batch(episode[rlds.STEPS], size=2, shift=1)
    return batched_steps.map(batch_to_transition)

transitions_ds = dataset.flat_map(make_transition_dataset)
```

The `flat_map` operation converts a dataset of episodes into a flat dataset of transitions by concatenating all episode transitions.

**Key RLDS Constants:**
- `rlds.STEPS` - Field name for steps dataset within an episode
- `rlds.OBSERVATION` - Observation field in steps
- `rlds.ACTION` - Action field in steps  
- `rlds.REWARD` - Reward field in steps

Sources: [rlds/examples/rlds_examples.ipynb:196-209](), [docs/transformations.md:16-23]()

---

## Absorbing States for Imitation Learning

### Motivation and Theory

In standard RL, terminal states have zero value (no future rewards). However, in imitation learning with algorithms like GAIL (Generative Adversarial Imitation Learning), treating terminal states this way introduces bias. The agent should learn appropriate behavior at terminal states, including learning that staying at a terminal state is acceptable.

The absorbing state technique addresses this by:

1. **Adding an absorbing bit** - Augmenting observations with a binary indicator (0 for regular states, 1 for absorbing/terminal states)
2. **Creating self-loop transitions** - Adding transitions from terminal states to themselves
3. **Zeroing out terminal state content** - Replacing observation and action content with zeros for absorbing states

This allows the discriminator in adversarial IL to learn the reward value of absorbing state transitions.

```mermaid
graph TB
    subgraph "Standard Episode"
        S0["Step 0<br/>(regular)"]
        S1["Step 1<br/>(regular)"]
        S2["Step 2<br/>(regular)"]
        ST["Step T<br/>(terminal)"]
        
        S0 --> S1
        S1 --> S2
        S2 --> ST
    end
    
    subgraph "Absorbing State Transformation"
        DupFunc["duplicate_terminal_step()"]
        ConvFunc["convert_to_absorbing_state()"]
        
        ST -->|"if is_terminal"| DupFunc
        DupFunc -->|"creates duplicate"| STDup["Step T<br/>(terminal copy)"]
        
        ST -->|"transform"| ConvFunc
        STDup -->|"transform"| ConvFunc
    end
    
    subgraph "Result: Episode with Absorbing States"
        AS0["Step 0<br/>obs + [0]<br/>(absorbing=0)"]
        AS1["Step 1<br/>obs + [0]<br/>(absorbing=0)"]
        AS2["Step 2<br/>obs + [0]<br/>(absorbing=0)"]
        AST["Step T<br/>zeros + [1]<br/>(absorbing=1)"]
        ASTLoop["Step T+1<br/>zeros + [1]<br/>(absorbing=1)"]
        
        ConvFunc --> AS0
        ConvFunc --> AS1
        ConvFunc --> AS2
        ConvFunc --> AST
        ConvFunc --> ASTLoop
        
        AS0 --> AS1
        AS1 --> AS2
        AS2 --> AST
        AST --> ASTLoop
        ASTLoop -.->|"self-loop"| ASTLoop
    end
```

**Diagram: Absorbing State Transformation Process**

### Implementation

#### Step 1: Duplicate Terminal Step

The `concat_if_terminal` function conditionally adds extra steps to episodes that end in terminal states.

```python
def duplicate_terminal_step(episode):
    """Duplicates the terminal step if the episode ends in one. Noop otherwise."""
    return rlds.transformations.concat_if_terminal(
        episode, make_extra_steps=tf.data.Dataset.from_tensors)
```

**Function Behavior:**
- Checks if episode's last step has `rlds.IS_TERMINAL=True`
- If true, creates additional step(s) using `make_extra_steps` function
- If false, returns episode unchanged
- In this case, `from_tensors` creates one additional copy of the terminal step

#### Step 2: Convert to Absorbing State

Transform terminal steps to absorbing states by zeroing content and adding the absorbing indicator.

```python
def convert_to_absorbing_state(step):
    padding = step[rlds.IS_TERMINAL]
    if step[rlds.IS_TERMINAL]:
        step[rlds.OBSERVATION] = tf.zeros_like(step[rlds.OBSERVATION])
        step[rlds.ACTION] = tf.zeros_like(step[rlds.ACTION])
        # This is no longer a terminal state as the episode loops indefinitely.
        step[rlds.IS_TERMINAL] = False
        step[rlds.IS_LAST] = False
    # Add the absorbing bit to the observation.
    step[rlds.OBSERVATION] = tf.concat([step[rlds.OBSERVATION], [padding]], 0)
    return step
```

**Transformation Logic:**
1. Store original terminal status in `padding` variable
2. If terminal: zero out observation and action, clear terminal flags
3. Append absorbing bit (0 or 1) to observation for all steps

**RLDS Fields Used:**
- `rlds.IS_TERMINAL` - Boolean indicating if step is episode-ending
- `rlds.IS_LAST` - Boolean indicating if step is last in episode
- `rlds.OBSERVATION` - Observation tensor to augment
- `rlds.ACTION` - Action tensor to zero out for absorbing states

#### Step 3: Apply Transformations

```python
absorbing_state_ds = rlds.transformations.apply_nested_steps(
    dataset, duplicate_terminal_step)
absorbing_state_ds = rlds.transformations.map_nested_steps(
    absorbing_state_ds, convert_to_absorbing_state)
```

**Transformation Functions:**
- `apply_nested_steps` - Applies transformation to the entire steps dataset of each episode (dataset-level operation)
- `map_nested_steps` - Applies transformation to each step individually (element-level operation)

Sources: [rlds/examples/rlds_examples.ipynb:218-260](), [docs/transformations.md:66-69]()

---

## Complete LfD Pipeline

### End-to-End Example

The following table summarizes the complete pipeline with transformation functions and their purposes:

| Stage | Transformation Function | Purpose | Input | Output |
|-------|------------------------|---------|-------|--------|
| **Load** | `tfds.load()` | Load dataset from TFDS | Dataset name | Episodes dataset |
| **Sample** | `.shuffle()` + `.take(K)` | Select K random episodes | Episodes | K episodes |
| **Prepare Obs** | `map_nested_steps(prepare_observation)` | Filter and combine observation fields | Episodes with multi-field obs | Episodes with single obs vector |
| **Generate Transitions** | `flat_map(make_transition_dataset)` | Convert episodes to transitions | Episodes | Flat transitions dataset |
| **Add Absorbing** | `apply_nested_steps(duplicate_terminal_step)` | Duplicate terminal steps | Episodes | Episodes with duplicated terminals |
| **Convert Absorbing** | `map_nested_steps(convert_to_absorbing_state)` | Transform to absorbing states | Episodes | Episodes with absorbing states |

### Full Code Example Structure

```mermaid
graph TB
    Load["tfds.load(dataset_name)"]
    Shuffle["dataset.shuffle(buffer, seed)"]
    Take["dataset.take(K)"]
    PrepObs["map_nested_steps(prepare_observation)"]
    FlatMap["flat_map(make_transition_dataset)"]
    
    subgraph "make_transition_dataset()"
        Batch["batch(steps, size=2, shift=1)"]
        MapBatch["map(batch_to_transition)"]
        Batch --> MapBatch
    end
    
    subgraph "Optional: Absorbing States"
        ApplyDup["apply_nested_steps(duplicate_terminal_step)"]
        MapConv["map_nested_steps(convert_to_absorbing_state)"]
        ApplyDup --> MapConv
    end
    
    Load --> Shuffle
    Shuffle --> Take
    Take --> PrepObs
    PrepObs --> FlatMap
    FlatMap --> Transitions["Transitions Dataset"]
    
    PrepObs -.->|"if imitation learning"| ApplyDup
    MapConv -.-> FlatMap
    
    Transitions --> Training["IL Algorithm<br/>(GAIL, BC, etc.)"]
```

**Diagram: Complete LfD Pipeline Architecture**

### Usage Pattern

```python
# 1. Load and sample episodes
dataset = tfds.load(dataset_name, split=f'train[:{num_episodes}]')
dataset = dataset.shuffle(buffer_size, seed=42, reshuffle_each_iteration=False)
dataset = dataset.take(K)

# 2. Prepare observations
dataset = rlds.transformations.map_nested_steps(dataset, prepare_observation)

# 3. (Optional) Add absorbing states for imitation learning
dataset = rlds.transformations.apply_nested_steps(dataset, duplicate_terminal_step)
dataset = rlds.transformations.map_nested_steps(dataset, convert_to_absorbing_state)

# 4. Generate transitions
transitions_ds = dataset.flat_map(make_transition_dataset)

# 5. Use for training
for transition in transitions_ds:
    # Train IL algorithm with transition
    train_step(transition['s_cur'], transition['a'], transition['s_next'])
```

### Performance Considerations

- **Shuffle buffer size**: Balance between randomization quality and memory usage
- **Prefetching**: Use `.prefetch(tf.data.AUTOTUNE)` after transition generation
- **Batching**: Apply batching to transitions dataset before training for efficiency
- **Caching**: Use `.cache()` after expensive transformations if dataset fits in memory

For detailed performance optimization techniques, see [Performance Optimization](#7.2).

Sources: [rlds/examples/rlds_examples.ipynb:143-261](), [docs/transformations.md:1-104]()

---

# Page: Offline Reinforcement Learning

# Offline Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlds/examples/rlds_examples.ipynb](rlds/examples/rlds_examples.ipynb)
- [rlds/transformations/dataset_stats.py](rlds/transformations/dataset_stats.py)
- [rlds/transformations/dataset_stats_test.py](rlds/transformations/dataset_stats_test.py)

</details>



## Purpose and Scope

This page demonstrates how to use RLDS for offline reinforcement learning (ORL) tasks, where an agent is trained exclusively from a pre-collected dataset without additional environment interaction. The content focuses on:

- Setting up data pipelines for offline RL algorithms
- Computing episode returns and dataset statistics
- Preparing transitions for value-based and actor-critic methods
- Analyzing dataset characteristics offline

For imitation learning with absorbing states, see [Learning from Demonstrations](#8.1). For general dataset manipulation techniques, see [Data Transformations](#5).

---

## What is Offline Reinforcement Learning?

Offline RL trains agents solely from fixed datasets of episodes collected from an environment, without any online interaction during training. This contrasts with online RL (where the agent actively collects data) and with imitation learning (where rewards are not necessarily specified).

In the offline RL setup:
- A dataset of episodes with reward labels is available
- The agent must learn a policy to maximize expected return
- No environment interaction occurs during training
- The policy must generalize from the collected data distribution

Common offline RL algorithms include CQL, BRAC, BCQ, and AWAC.

**Sources:** [rlds/examples/rlds_examples.ipynb:143-162]()

---

## Offline RL Data Pipeline

The diagram below shows the typical data flow when preparing RLDS datasets for offline RL training:

```mermaid
graph TB
    subgraph "Dataset Loading"
        TFDSLoad["tfds.load()"]
        RawEpisodes["Raw Episodes Dataset<br/>tf.data.Dataset"]
    end
    
    subgraph "Episode Sampling"
        Shuffle["dataset.shuffle()"]
        Take["dataset.take(K)"]
        SampledEpisodes["K Sampled Episodes"]
    end
    
    subgraph "Observation Preparation"
        MapNested["rlds.transformations.map_nested_steps()"]
        PrepareObs["prepare_observation()<br/>Filter & concatenate fields"]
        PreparedEpisodes["Episodes with<br/>Prepared Observations"]
    end
    
    subgraph "Transition Generation"
        Batch["rlds.transformations.batch()<br/>size=2, shift=1"]
        BatchToTrans["batch_to_transition()<br/>Create (s, a, r, s') tuples"]
        FlatMap["episode.flat_map()"]
        Transitions["Transitions Dataset<br/>{s_cur, a, r, s_next}"]
    end
    
    subgraph "Training Consumption"
        OfflineAlg["Offline RL Algorithm<br/>CQL, BRAC, BCQ, etc."]
    end
    
    TFDSLoad --> RawEpisodes
    RawEpisodes --> Shuffle
    Shuffle --> Take
    Take --> SampledEpisodes
    SampledEpisodes --> MapNested
    MapNested --> PrepareObs
    PrepareObs --> PreparedEpisodes
    PreparedEpisodes --> FlatMap
    FlatMap --> Batch
    Batch --> BatchToTrans
    BatchToTrans --> Transitions
    Transitions --> OfflineAlg
```

**Sources:** [rlds/examples/rlds_examples.ipynb:172-209]()

---

## Episode Sampling and Observation Preparation

### Sampling Episodes

To control the amount of training data and evaluate performance as a function of dataset size, sample a fixed number of episodes `K` from the full dataset:

| Operation | Purpose | Code Entity |
|-----------|---------|-------------|
| Load dataset | Load RLDS dataset from TFDS | `tfds.load(dataset_name, split=...)` |
| Shuffle | Randomize episode order | `dataset.shuffle(buffer_size, seed=...)` |
| Sample K episodes | Limit training data size | `dataset.take(K)` |

The example in [rlds/examples/rlds_examples.ipynb:184-186]() demonstrates:
```python
dataset = tfds.load(dataset_name, split=f'train[:{num_episodes_to_load}]')
dataset = dataset.shuffle(buffer_size, seed=42, reshuffle_each_iteration=False)
dataset = dataset.take(K)
```

### Preparing Observations

Many RLDS datasets (e.g., Robosuite) contain complex nested observations with multiple fields. For offline RL, you typically need to:

1. Select relevant observation fields
2. Concatenate them into a single vector
3. Apply any domain-specific preprocessing

This is accomplished using `rlds.transformations.map_nested_steps()`, which applies a transformation function to every step within every episode.

The `prepare_observation` function in [rlds/examples/rlds_examples.ipynb:188-193]() shows this pattern:
```python
def prepare_observation(step):
  """Filters the observation to only keep the state and flattens it."""
  observation_names = ['robot0_proprio-state', 'object-state']
  step[rlds.OBSERVATION] = tf.concat(
      [step[rlds.OBSERVATION][key] for key in observation_names], axis=-1)
  return step
dataset = rlds.transformations.map_nested_steps(dataset, prepare_observation)
```

**Sources:** [rlds/examples/rlds_examples.ipynb:172-194]()

---

## Generating Transitions

Offline RL algorithms typically consume individual transitions `(s, a, r, s')` rather than full episodes. RLDS provides utilities to convert episodes into transitions efficiently.

### Transition Generation Process

```mermaid
graph LR
    Episode["Episode<br/>[s0,a0,r0,s1,a1,r1,s2]"]
    Batch["rlds.transformations.batch()<br/>size=2, shift=1"]
    Batches["Batched Steps<br/>[[s0,a0,r0],[s1,a1,r1]]<br/>[[s1,a1,r1],[s2,a2,r2]]"]
    Map["batch_to_transition()"]
    Trans["Transitions<br/>{s_cur:s0, a:a0, r:r0, s_next:s1}<br/>{s_cur:s1, a:a1, r:r1, s_next:s2}"]
    
    Episode --> Batch
    Batch --> Batches
    Batches --> Map
    Map --> Trans
```

The implementation in [rlds/examples/rlds_examples.ipynb:196-209]() uses three key functions:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `batch_to_transition()` | Extract transition fields from step pair | Takes batched steps |
| `make_transition_dataset()` | Convert episode to transitions | Processes `episode[rlds.STEPS]` |
| `episode.flat_map()` | Flatten episode dataset to transitions | Applies `make_transition_dataset` |

The `batch_to_transition` function creates a custom transition format:
```python
def batch_to_transition(batch):
  """Converts a pair of consecutive steps to a custom transition format."""
  return {'s_cur': batch[rlds.OBSERVATION][0],
          'a': batch[rlds.ACTION][0],
          'r': batch[rlds.REWARD][0],
          's_next': batch[rlds.OBSERVATION][1]}
```

The `make_transition_dataset` function processes a single episode:
```python
def make_transition_dataset(episode):
  """Converts an episode of steps to a dataset of custom transitions."""
  batched_steps = rlds.transformations.batch(episode[rlds.STEPS], size=2, shift=1)
  return batched_steps.map(batch_to_transition)
```

Finally, use `flat_map` to convert the entire episode dataset:
```python
transitions_ds = dataset.flat_map(make_transition_dataset)
```

**Sources:** [rlds/examples/rlds_examples.ipynb:196-209]()

---

## Return Computation and Episode Truncation

Offline analysis often requires computing episode returns, especially when working with datasets that have variable-length episodes or custom termination conditions.

### Computing Returns with Custom Truncation

Many RLDS datasets include metadata tags that indicate episode completion (e.g., task success). You can truncate episodes at these tags before computing returns.

The workflow shown in [rlds/examples/rlds_examples.ipynb:285-295]():

```mermaid
graph TB
    Episode["Episode with 400 steps<br/>Contains 'tag:placed' metadata"]
    TruncCond["placed_tag_is_set()<br/>Checks if tag is set"]
    Truncate["rlds.transformations.truncate_after_condition()"]
    TruncEpisode["Truncated Episode<br/>Variable length"]
    SumRewards["rlds.transformations.sum_dataset()<br/>Sum rewards"]
    Return["Episode Return<br/>Scalar value"]
    
    Episode --> Truncate
    TruncCond --> Truncate
    Truncate --> TruncEpisode
    TruncEpisode --> SumRewards
    SumRewards --> Return
```

The implementation uses two key functions:

**Truncation Condition:**
```python
def placed_tag_is_set(step):
  return tf.not_equal(tf.math.count_nonzero(step['tag:placed']), 0)
```

**Return Computation:**
```python
def compute_return(steps):
  """Computes the return of the episode up to the 'placed' tag."""
  steps = rlds.transformations.truncate_after_condition(
      steps, truncate_condition=placed_tag_is_set)
  return rlds.transformations.sum_dataset(steps, lambda step: step[rlds.REWARD])
```

**Application to Dataset:**
```python
returns_ds = dataset.map(lambda episode: compute_return(episode[rlds.STEPS]))
```

| Function | Purpose | Location |
|----------|---------|----------|
| `truncate_after_condition()` | Truncate dataset after condition met | [rlds.transformations](#5.3) |
| `sum_dataset()` | Accumulate values across dataset | [rlds.transformations](#5.4) |

**Sources:** [rlds/examples/rlds_examples.ipynb:285-295]()

---

## Dataset Statistics and Normalization

Computing statistics over offline datasets is crucial for:
- Input normalization (improving training stability)
- Understanding data distribution
- Detecting outliers or corrupted data
- Comparing different datasets

### Computing Mean and Standard Deviation

The `dataset_stats.mean_and_std()` function computes statistics over selected fields across the entire dataset. It handles:
- Variable-length episodes
- Nested observation structures
- Invalid data in certain steps (e.g., last step in SAR alignment)

```mermaid
graph TB
    subgraph "Input"
        Dataset["Episodes Dataset"]
        FieldSelector["get_step_fields()<br/>Extract fields & validity mask"]
    end
    
    subgraph "Processing"
        FlatMap["Flatten to steps"]
        Batch["Batch steps<br/>optimization_batch_size"]
        MapSum["Compute sum & count<br/>per batch"]
        ReduceSum["Reduce to totals"]
        ComputeMean["Compute mean = sum/count"]
        MapStd["Compute squared diff<br/>from mean per batch"]
        ReduceStd["Reduce to total variance"]
        ComputeStd["Compute std = sqrt(var)"]
    end
    
    subgraph "Output"
        Mean["Mean<br/>Dict with same structure"]
        Std["Std<br/>Dict with same structure"]
    end
    
    Dataset --> FlatMap
    FieldSelector --> MapSum
    FlatMap --> Batch
    Batch --> MapSum
    MapSum --> ReduceSum
    ReduceSum --> ComputeMean
    ComputeMean --> MapStd
    Batch --> MapStd
    MapStd --> ReduceStd
    ReduceStd --> ComputeStd
    ComputeMean --> Mean
    ComputeStd --> Std
```

### Using `sar_fields_mask()`

For datasets using SAR (State-Action-Reward) alignment—the RLDS default—the `sar_fields_mask()` function provides a convenient way to extract observation, action, and reward fields while properly handling invalid data in the last step.

The function signature from [rlds/transformations/dataset_stats.py:27-54]():

```python
def sar_fields_mask(step: rlds_types.Step) -> Tuple[Dict[str, Any], Dict[str, bool]]:
  """Obtains the core fields assuming SAR alignment."""
  data = {
      k: step[k]
      for k in [rlds_types.OBSERVATION, rlds_types.ACTION, rlds_types.REWARD]
  }
  mask = {
      rlds_types.OBSERVATION: True,
      rlds_types.ACTION: not step[rlds_types.IS_LAST],
      rlds_types.REWARD: not step[rlds_types.IS_LAST],
  }
  return (data, mask)
```

### SAR Alignment and Data Validity

In SAR alignment, each step contains:
- `OBSERVATION`: Always valid
- `ACTION`: Invalid in the last step (no action taken after terminal state)
- `REWARD`: Invalid in the last step (no reward received after terminal state)

The mask ensures these invalid fields are excluded from statistics computation.

| Field | Valid in Last Step? | Reason |
|-------|---------------------|--------|
| `OBSERVATION` | ✓ Yes | Terminal observation is valid |
| `ACTION` | ✗ No | No action after terminal state |
| `REWARD` | ✗ No | No reward after terminal state |

### Computing Statistics

The `mean_and_std()` function from [rlds/transformations/dataset_stats.py:57-152]() computes statistics efficiently:

```python
mean, std = dataset_stats.mean_and_std(
    episodes_dataset, 
    get_step_fields=dataset_stats.sar_fields_mask,
    optimization_batch_size=flexible_batch.BATCH_AUTO_TUNE
)
```

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `episodes_dataset` | `tf.data.Dataset` | Dataset of episodes |
| `get_step_fields` | `Callable` | Function to extract fields and validity mask |
| `optimization_batch_size` | `int` | Batch size for processing (default: auto-tuned) |

**Returns:**
- `mean`: Dictionary with same structure as extracted fields, containing mean values
- `std`: Dictionary with same structure as extracted fields, containing standard deviation values

Both outputs are `float64` tensors preserving the shape of the input fields.

### Custom Field Selection

For custom field selection, define your own `get_step_fields` function:

```python
def get_custom_fields(step):
  """Extract specific observation fields."""
  data = {
      'state': step[rlds.OBSERVATION]['robot_state'],
      'action': step[rlds.ACTION]
  }
  mask = {
      'state': True,
      'action': not step[rlds.IS_LAST]
  }
  return data, mask

mean, std = dataset_stats.mean_and_std(dataset, get_custom_fields)
```

**Sources:** [rlds/transformations/dataset_stats.py:27-152](), [rlds/transformations/dataset_stats_test.py:26-150]()

---

## Complete Offline RL Example

The following diagram shows a complete offline RL pipeline integrating all components:

```mermaid
graph TB
    subgraph "Data Loading & Sampling"
        Load["tfds.load(dataset_name)"]
        Shuffle["dataset.shuffle()"]
        Take["dataset.take(K)"]
    end
    
    subgraph "Data Preparation"
        PrepObs["prepare_observation()<br/>via map_nested_steps()"]
        Stats["dataset_stats.mean_and_std()<br/>with sar_fields_mask()"]
        Normalize["Normalize observations<br/>using computed stats"]
    end
    
    subgraph "Transition Generation"
        MakeTrans["make_transition_dataset()<br/>batch(size=2, shift=1)"]
        FlatMap["flat_map to transitions"]
    end
    
    subgraph "Training"
        Shuffle2["transitions.shuffle()"]
        Batch["transitions.batch()"]
        Algorithm["Offline RL Algorithm<br/>CQL/BRAC/BCQ"]
    end
    
    subgraph "Analysis (Optional)"
        ComputeRet["compute_return()<br/>truncate + sum_dataset()"]
        ReturnDist["Analyze return distribution"]
    end
    
    Load --> Shuffle
    Shuffle --> Take
    Take --> PrepObs
    PrepObs --> Stats
    Stats --> Normalize
    Normalize --> MakeTrans
    MakeTrans --> FlatMap
    FlatMap --> Shuffle2
    Shuffle2 --> Batch
    Batch --> Algorithm
    
    Take --> ComputeRet
    ComputeRet --> ReturnDist
```

### Key Considerations for Offline RL Pipelines

1. **Episode Sampling**: Use deterministic shuffling (`reshuffle_each_iteration=False`) for reproducible experiments when comparing different algorithms or hyperparameters.

2. **Observation Preparation**: Ensure consistent observation format across training and evaluation. Store preprocessing functions or parameters for later use.

3. **Statistics Computation**: Compute statistics before generating transitions to avoid processing the same data multiple times. Cache results if needed.

4. **Transition Format**: Match the transition format to your algorithm's requirements. Some algorithms need:
   - `(s, a, r, s')` for Q-learning variants
   - `(s, a, r, s', done)` for algorithms handling episode boundaries
   - `(s, a, r, s', a')` for n-step returns or SAC

5. **Performance**: Use `optimization_batch_size=BATCH_AUTO_TUNE` for automatic batch size selection, or manually tune based on memory constraints.

**Sources:** [rlds/examples/rlds_examples.ipynb:172-295](), [rlds/transformations/dataset_stats.py:1-153]()

---

## Summary

RLDS provides comprehensive support for offline RL workflows:

- **Data Sampling**: `tfds.load()`, `dataset.shuffle()`, `dataset.take()` for episode selection
- **Observation Processing**: `map_nested_steps()` for consistent preprocessing
- **Transition Generation**: `batch()` with `flat_map()` for efficient conversion
- **Return Computation**: `truncate_after_condition()` and `sum_dataset()` for analysis
- **Statistics**: `mean_and_std()` with `sar_fields_mask()` for normalization
- **Flexibility**: All operations work with arbitrary nested structures

These primitives compose to create efficient, reproducible offline RL data pipelines suitable for research and production use.

**Sources:** [rlds/examples/rlds_examples.ipynb:1-323](), [rlds/transformations/dataset_stats.py:1-153]()

---

# Page: Working with Existing Datasets

# Working with Existing Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [rlds/examples/tfds_rlu_atari.ipynb](rlds/examples/tfds_rlu_atari.ipynb)

</details>



## Overview

This page demonstrates how to load and process existing reinforcement learning datasets that are available in RLDS format. RLDS provides access to several popular RL benchmark datasets through the TensorFlow Datasets (TFDS) catalog, including D4RL, RL Unplugged (RLU), and others. These datasets can be loaded directly and processed using RLDS transformations.

For information about creating new datasets, see [Creating Datasets](#4). For general data transformation patterns, see [Data Transformations](#5).

## Available Datasets

RLDS provides access to several existing RL datasets through TFDS. The following table summarizes the main datasets:

| Dataset Family | Description | Example Datasets |
|---------------|-------------|------------------|
| D4RL | MuJoCo, Adroit, and AntMaze tasks | `d4rl_mujoco_halfcheetah`, `d4rl_adroit_door` |
| RL Unplugged | DMLab, Atari, Real World RL, Locomotion | `rlu_atari_checkpoints_ordered/Pong_run_1` |
| Robosuite | Robosuite manipulation tasks | `robosuite_panda_pick_place_can` |
| Robomimic | Robomimic manipulation tasks | Various robomimic datasets |
| MuJoCo Locomotion | SAC agent on MuJoCo tasks | `locomotion` |
| MT Opt | Multi-task robotics dataset | `mt_opt` |

Sources: [README.md:32-54]()

## Loading Datasets

### From TFDS Catalog

Datasets in the TFDS catalog can be loaded using `tfds.load()`:

```mermaid
graph TB
    Catalog["TFDS Catalog"]
    Load["tfds.load()"]
    Dataset["tf.data.Dataset<br/>of Episodes"]
    
    Catalog -->|dataset_name| Load
    Load --> Dataset
```

**Loading a cataloged dataset:**

```python
ds = tfds.load('d4rl_mujoco_halfcheetah/v0-medium', split='train')
```

Sources: [README.md:200-206]()

### From Local Directories

Datasets created with EnvLogger and the TFDS backend can be loaded from local directories:

```mermaid
graph TB
    LocalDir["Local TFDS Shards<br/>episode_*.tfrecord"]
    Builder1["tfds.builder_from_directory()"]
    Builder2["tfds.builder_from_directories()"]
    Dataset["tf.data.Dataset"]
    
    LocalDir -->|single path| Builder1
    LocalDir -->|multiple paths| Builder2
    Builder1 -->|as_dataset()| Dataset
    Builder2 -->|as_dataset()| Dataset
```

**Loading from a single directory:**

```python
builder = tfds.builder_from_directory('path/to/dataset')
ds = builder.as_dataset(split='all')
```

**Loading from multiple directories:**

```python
paths = ['path1', 'path2', 'path3']
builder = tfds.builder_from_directories(paths)
ds = builder.as_dataset(split='all')
```

Sources: [README.md:183-198]()

## RLU Atari: Detailed Example

The RL Unplugged Atari datasets are commonly used for offline RL research. This section demonstrates a complete workflow for loading and processing these datasets.

### Dataset Structure

RLU Atari datasets are organized into checkpoints, where each checkpoint contains multiple episodes from a DQN agent at a specific training stage:

```mermaid
graph TB
    Dataset["rlu_atari_checkpoints_ordered/Pong_run_1"]
    Split1["checkpoint_00"]
    Split2["checkpoint_01"]
    SplitN["checkpoint_49"]
    Episode1["Episode 0"]
    Episode2["Episode 1"]
    Steps["Steps Dataset"]
    
    Dataset --> Split1
    Dataset --> Split2
    Dataset --> SplitN
    Split1 --> Episode1
    Split1 --> Episode2
    Episode1 --> Steps
```

Sources: [rlds/examples/tfds_rlu_atari.ipynb:162-181]()

### Creating Uniformly Subsampled Datasets

For experiments requiring a specific percentage of data (e.g., 1%, 5%, 10%), use uniform subsampling across all checkpoints:

```mermaid
graph LR
    Builder["tfds.builder()"]
    Splits["Get all splits"]
    Sample["Sample first N%<br/>from each split"]
    Concat["Concatenate splits<br/>with '+'"]
    Load["tfds.load()"]
    Dataset["Subsampled Dataset"]
    
    Builder --> Splits
    Splits --> Sample
    Sample --> Concat
    Concat --> Load
    Load --> Dataset
```

The `uniformly_subsampled_atari_data()` function implements this pattern:

Key steps:
1. Get dataset builder to access split information
2. Calculate number of episodes for desired percentage from each checkpoint
3. Create split specifications (e.g., `checkpoint_00[:10]`)
4. Concatenate splits and load with proper shuffling configuration

Sources: [rlds/examples/tfds_rlu_atari.ipynb:162-181]()

### Creating Transitions with Frame Stacking

Atari datasets require frame stacking to provide temporal information. The following pattern creates (s, a, r, s', a') transitions with stacked frames:

```mermaid
graph TB
    Episode["Episode<br/>{steps: Dataset}"]
    Batch["rlds.transformations.batch()<br/>size=stack_size+update_horizon<br/>shift=1"]
    BatchedSteps["Batched Steps<br/>[stack_size+update_horizon steps]"]
    Transform["BatchToTransition<br/>create_transitions()"]
    Transition["Transition<br/>{states, action, reward,<br/>next_states, terminal,<br/>next_action}"]
    
    Episode --> Batch
    Batch --> BatchedSteps
    BatchedSteps --> Transform
    Transform --> Transition
```

The `BatchToTransition` class implements the transformation:
- Extracts frames for current state (first `stack_size` frames)
- Extracts frames for next state (last `stack_size` frames with horizon offset)
- Computes n-step reward with discounting
- Determines if any terminal state occurs in the window

Sources: [rlds/examples/tfds_rlu_atari.ipynb:99-122]()

### Complete Pipeline

The complete data loading pipeline for RLU Atari:

```mermaid
graph TB
    Load["uniformly_subsampled_atari_data()<br/>Load N% from each checkpoint"]
    Shuffle1["dataset.shuffle()<br/>Shuffle episodes"]
    Interleave["dataset.interleave()<br/>transition_fn, cycle_length=100"]
    Shuffle2["dataset.shuffle()<br/>Shuffle steps"]
    Batch["dataset.batch(32)"]
    Prefetch["dataset.prefetch(2)"]
    Iterator["as_numpy_iterator()"]
    
    Load --> Shuffle1
    Shuffle1 --> Interleave
    Interleave --> Shuffle2
    Shuffle2 --> Batch
    Batch --> Prefetch
    Prefetch --> Iterator
```

The `create_atari_ds_loader()` function implements this pattern with:
- Episode shuffling to avoid consecutive episodes from same checkpoint
- Interleaving with high `cycle_length` to mix steps from many episodes
- Step shuffling for additional randomization
- Batching and prefetching for performance

Sources: [rlds/examples/tfds_rlu_atari.ipynb:191-213]()

### Verifying Shuffle Quality

To verify that episodes and checkpoints are properly shuffled, you can create a dummy dataset that returns episode and checkpoint IDs:

The `get_dummy_transition_dataset_fn()` function demonstrates this pattern by returning tuples of `(episode_id, checkpoint_id)` instead of actual transitions. When iterating through the resulting dataset, you should see diverse episode and checkpoint combinations, confirming proper shuffling.

Sources: [rlds/examples/tfds_rlu_atari.ipynb:143-151]()

## Common Processing Patterns

### Creating Transitions

Most offline RL algorithms require transitions rather than full episodes. Use `rlds.transformations.batch()` with appropriate parameters:

```python
# Create 2-step sequences with overlap of 1
batched_steps = rlds.transformations.batch(
    episode[rlds.STEPS], 
    size=2, 
    shift=1, 
    drop_remainder=True
)
```

For more complex transition formats, map the batched steps through a custom transformation function.

Sources: [rlds/examples/tfds_rlu_atari.ipynb:138-140]()

### Shuffling Episodes and Steps

For proper randomization:

1. **Shuffle episodes** to avoid consecutive episodes from the same source
2. **Interleave** to mix steps from multiple episodes
3. **Shuffle steps** for final randomization

```python
dataset = dataset.shuffle(num_episodes)
dataset = dataset.interleave(
    transition_fn, 
    cycle_length=100, 
    block_length=1,
    deterministic=False
)
dataset = dataset.shuffle(num_steps)
```

Sources: [rlds/examples/tfds_rlu_atari.ipynb:204-211]()

### Handling Multiple Readers

When multiple processes read from the same dataset (e.g., multiple actors):

**Option 1: Use TFDS splits**
```python
# Each reader gets a disjoint portion
split = f'train[{reader_id}shard/{num_readers}shard]'
ds = tfds.load('dataset_name', split=split)
```

**Option 2: Non-deterministic reading**
```python
read_config = tfds.ReadConfig(
    shuffle_reshuffle_each_iteration=True,
    enable_ordering_guard=False
)
ds = tfds.load('dataset_name', shuffle_files=True, read_config=read_config)
```

Sources: [README.md:272-290]()

## Best Practices

### Memory Usage

For datasets with large episodes:
- Tune `read_config.interleave_cycle_length` to control parallel loading
- Reduce `read_config.num_parallel_calls_for_interleave_files`
- Example:

```python
read_config = tfds.ReadConfig(
    interleave_cycle_length=8,
    num_parallel_calls_for_interleave_files=4
)
```

Sources: [README.md:293-298]()

### Loading Steps as Batches

For certain use cases, you can load steps as batched tensors instead of nested datasets:

```python
ds = tfds.load(
    'd4rl_mujoco_halfcheetah/v0-medium',
    decoders={rlds.STEPS: tfds.decode.SkipDecoding()},
    split='train'
)

# Convert back to dataset when needed
for episode in ds:
    steps_ds = tf.data.Dataset.from_tensor_slices(episode[rlds.STEPS])
```

Sources: [README.md:299-321]()

### Performance Optimization

For optimal throughput:
1. Use `dataset.prefetch(tf.data.AUTOTUNE)`
2. Set appropriate `cycle_length` for interleaving
3. Tune shuffle buffer sizes based on available memory
4. Consider using `num_parallel_calls=tf.data.AUTOTUNE` for transformations

See [Performance Optimization](#7.2) for detailed performance guidance.

Sources: [README.md:225-238]()

## Summary

Working with existing RLDS datasets involves:
1. Loading datasets from TFDS catalog or local directories
2. Understanding dataset-specific structures (checkpoints, splits, etc.)
3. Applying appropriate transformations (batching, shuffling, transition creation)
4. Configuring shuffle and read parameters for your use case
5. Optimizing the pipeline for performance

The RLU Atari example demonstrates a complete workflow that can be adapted to other datasets with similar requirements.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pip_package/setup.py](pip_package/setup.py)
- [rlds/tfds/BUILD.bazel](rlds/tfds/BUILD.bazel)

</details>



## Purpose and Scope

This page provides guidance for developers contributing to the RLDS library itself, including information on repository organization, build system, and development workflow. If you are looking to use RLDS in your own projects, see the [Getting Started](#2) guide. For detailed information on specific development topics, see:
- [Package Structure](#9.1) for internal module organization
- [Build System](#9.2) for Bazel build configuration
- [Development Environment](#9.3) for setting up your local development environment

This guide focuses on the technical infrastructure that supports RLDS development, testing, and release processes.

## Repository Organization

The RLDS repository is organized into several top-level directories that serve distinct purposes in the development and distribution lifecycle.

### Directory Structure

```mermaid
graph TB
    Root["rlds/ (repository root)"]
    
    RldsCore["rlds/ (package)"]
    Types["rlds/rlds_types.py"]
    Meta["rlds/metadata/"]
    Trans["rlds/transformations/"]
    Tfds["rlds/tfds/"]
    Examples["rlds/examples/"]
    
    PipPkg["pip_package/"]
    Setup["pip_package/setup.py"]
    Version["pip_package/rlds_version.py"]
    
    Docker["docker/"]
    Release["docker/release.dockerfile"]
    
    Docs["docs/"]
    
    Root --> RldsCore
    Root --> PipPkg
    Root --> Docker
    Root --> Docs
    
    RldsCore --> Types
    RldsCore --> Meta
    RldsCore --> Trans
    RldsCore --> Tfds
    RldsCore --> Examples
    
    PipPkg --> Setup
    PipPkg --> Version
    
    Docker --> Release
```

**Sources:** [pip_package/setup.py:1-89]()

### Core Package Components

The `rlds/` directory contains the main library code, organized into several modules:

| Module | Purpose | Key Files |
|--------|---------|-----------|
| `rlds/` | Core data types and public API | `rlds_types.py`, `__init__.py` |
| `rlds/metadata/` | Episode metadata standards | `metadata_types.py` |
| `rlds/transformations/` | Data processing utilities | 8 specialized modules |
| `rlds/tfds/` | TFDS integration | `config_generator.py`, `episode_writer.py` |
| `rlds/examples/` | Example notebooks | Jupyter notebooks demonstrating usage |

### Distribution Infrastructure

The `pip_package/` directory contains files needed for packaging and distribution:

- `setup.py`: Package configuration, dependencies, and metadata [pip_package/setup.py:1-89]()
- `rlds_version.py`: Centralized version number management

The `docker/` directory provides containerized development environments with all dependencies pre-installed.

**Sources:** [pip_package/setup.py:1-89]()

## Dependency Management Strategy

RLDS employs a deliberate dependency management strategy to avoid version conflicts in downstream projects.

### Core Dependencies

The library has minimal required dependencies, installed with the base package:

```python
requirements = [
    'absl-py',
    'numpy',
]
```

These are specified in [pip_package/setup.py:29-32]().

### Optional Dependencies

TensorFlow, TensorFlow Datasets, and Reverb are marked as optional dependencies:

```python
optional_requirements = [
    'tensorflow',
    'tensorflow-datasets',
    'dm-reverb'
]
```

This approach is documented in [pip_package/setup.py:34-40](), with the comment explaining the rationale: "TF is a requirement, but some of the libraries that depend on us require a specific version of TF, so we let them install it."

Users can install optional dependencies using:
```bash
pip install rlds[tensorflow]
```

This is configured in the `extras_require` parameter [pip_package/setup.py:69-71]().

### Rationale

By making TensorFlow optional, RLDS allows downstream projects to:
- Pin specific TensorFlow versions without conflicts
- Use RLDS in non-TensorFlow contexts (e.g., data analysis with NumPy only)
- Reduce installation size when TensorFlow features are not needed

**Sources:** [pip_package/setup.py:29-71]()

## Build System Overview

RLDS uses Bazel as its primary build system. Bazel provides reproducible builds, dependency management, and efficient incremental compilation.

### Build Target Structure

```mermaid
graph LR
    subgraph "rlds/tfds/"
        TfdsLib["py_library: tfds"]
        ConfigGen["py_library: config_generator"]
        EpisodeWriter["py_library: episode_writer"]
        ConfigTest["py_test: config_generator_test"]
    end
    
    subgraph "Dependencies"
        RldsTypes["//rlds:rlds_types"]
        TF["requirement('tensorflow')"]
        TFDS["requirement('tensorflow-datasets')"]
        Numpy["requirement('numpy')"]
        Absl["requirement('absl-py')"]
    end
    
    TfdsLib -->|"depends on"| ConfigGen
    ConfigGen -->|"depends on"| RldsTypes
    ConfigGen -->|"depends on"| TF
    ConfigGen -->|"depends on"| TFDS
    ConfigGen -->|"depends on"| Numpy
    
    EpisodeWriter -->|"depends on"| RldsTypes
    EpisodeWriter -->|"depends on"| TFDS
    
    ConfigTest -->|"tests"| ConfigGen
    ConfigTest -->|"depends on"| Absl
    ConfigTest -->|"depends on"| Numpy
    ConfigTest -->|"depends on"| TF
    ConfigTest -->|"depends on"| TFDS
```

**Sources:** [rlds/tfds/BUILD.bazel:1-68]()

### Key Build File Components

Each module in RLDS has a `BUILD.bazel` file defining:

1. **Library targets** (`py_library`): Define Python modules and their dependencies
   - Example: [rlds/tfds/BUILD.bazel:24-31]() defines the `tfds` library
   - Example: [rlds/tfds/BUILD.bazel:33-43]() defines `config_generator`

2. **Test targets** (`py_test`): Define unit tests
   - Example: [rlds/tfds/BUILD.bazel:55-67]() defines `config_generator_test`

3. **Dependencies**: Specify both internal (`//rlds:rlds_types`) and external (`requirement("tensorflow")`) dependencies
   - Internal dependencies use the `//` prefix for workspace-relative paths
   - External dependencies use `requirement()` loaded from `@py_deps//:requirements.bzl` [rlds/tfds/BUILD.bazel:17]()

### Visibility and Access Control

Build targets can specify visibility constraints:
```python
package(default_visibility = ["//visibility:public"])
```

This line in [rlds/tfds/BUILD.bazel:20]() makes all targets in the package publicly accessible.

**Sources:** [rlds/tfds/BUILD.bazel:1-68]()

## Development Workflow

The typical development workflow for contributing to RLDS follows this pattern:

```mermaid
graph TB
    Clone["Clone repository<br/>git clone"]
    
    Setup["Setup environment<br/>Install dependencies<br/>Configure Bazel"]
    
    Branch["Create feature branch<br/>git checkout -b feature-name"]
    
    Develop["Make code changes<br/>Edit .py files"]
    
    BuildLocal["Build locally<br/>bazel build //rlds/..."]
    
    Test["Run tests<br/>bazel test //rlds/..."]
    
    TestFail{"Tests pass?"}
    
    Lint["Code quality checks<br/>Formatting, linting"]
    
    Commit["Commit changes<br/>git commit"]
    
    PR["Create pull request<br/>GitHub"]
    
    Review["Code review"]
    
    CI["Continuous Integration<br/>Automated testing"]
    
    CIFail{"CI pass?"}
    
    Merge["Merge to main"]
    
    Clone --> Setup
    Setup --> Branch
    Branch --> Develop
    Develop --> BuildLocal
    BuildLocal --> Test
    Test --> TestFail
    TestFail -->|"No"| Develop
    TestFail -->|"Yes"| Lint
    Lint --> Commit
    Commit --> PR
    PR --> Review
    Review --> CI
    CI --> CIFail
    CIFail -->|"No"| Develop
    CIFail -->|"Yes"| Merge
```

**Sources:** [rlds/tfds/BUILD.bazel:1-68]()

## Testing Practices

RLDS follows comprehensive testing practices to ensure library reliability.

### Test Organization

Tests are co-located with source code in the same directory. For example:
- Source: `rlds/tfds/config_generator.py`
- Test: `rlds/tfds/config_generator_test.py`

This pattern is visible in [rlds/tfds/BUILD.bazel:33-43]() (library) and [rlds/tfds/BUILD.bazel:55-67]() (test).

### Test Target Configuration

Test targets in Bazel specify:

```python
py_test(
    name = "config_generator_test",
    srcs = ["config_generator_test.py"],
    python_version = "PY3",
    srcs_version = "PY3",
    deps = [
        ":config_generator",
        requirement("absl-py"),
        requirement("numpy"),
        requirement("tensorflow"),
        requirement("tensorflow-datasets"),
    ],
)
```

Key elements from [rlds/tfds/BUILD.bazel:55-67]():
- `name`: Test target identifier
- `srcs`: Test source files
- `python_version`: Required Python version
- `deps`: Test dependencies (module under test plus testing utilities)

### Running Tests

Tests can be run using Bazel commands:
```bash
# Run all tests
bazel test //rlds/...

# Run specific test
bazel test //rlds/tfds:config_generator_test

# Run tests with verbose output
bazel test //rlds/tfds:config_generator_test --test_output=all
```

**Sources:** [rlds/tfds/BUILD.bazel:55-67]()

## Version Management and Release Process

RLDS uses a centralized versioning system that supports both stable releases and nightly development builds.

### Version Number Management

The version number is centrally defined in `pip_package/rlds_version.py` and imported by `setup.py`:

```python
spec = import_util.spec_from_file_location('rlds_version', 'rlds_version.py')
rlds_version = import_util.module_from_spec(spec)
spec.loader.exec_module(rlds_version)

version = rlds_version.__version__
```

This pattern from [pip_package/setup.py:25-51]() ensures a single source of truth for version information.

### Release Types

```mermaid
graph LR
    Version["rlds_version.__version__<br/>(e.g., '0.1.8')"]
    
    StableCheck{"--nightly flag?"}
    
    StableVersion["Stable Release<br/>version = '0.1.8'"]
    
    NightlyVersion["Nightly Release<br/>version = '0.1.8.dev20240115'"]
    
    PyPI["Upload to PyPI<br/>pip install rlds"]
    
    Version --> StableCheck
    StableCheck -->|"No"| StableVersion
    StableCheck -->|"Yes"| NightlyVersion
    
    StableVersion --> PyPI
    NightlyVersion --> PyPI
```

**Sources:** [pip_package/setup.py:25-57]()

### Nightly Builds

Nightly builds append a development suffix to the version:

```python
if '--nightly' in sys.argv:
  sys.argv.remove('--nightly')
  version += '.dev' + datetime.datetime.now().strftime('%Y%m%d')
```

This code from [pip_package/setup.py:54-56]() creates versions like `0.1.8.dev20240115`, allowing users to test latest changes before stable releases.

### Package Metadata

The `setup()` function defines package metadata for PyPI [pip_package/setup.py:58-88]():

| Field | Purpose |
|-------|---------|
| `name` | Package name on PyPI (`'rlds'`) |
| `version` | Semantic version number |
| `description` | Short package description |
| `long_description` | Detailed description (Markdown format) |
| `author` | Package maintainer (`'Google Research'`) |
| `license` | Software license (`'Apache License, Version 2.0'`) |
| `keywords` | Search keywords for PyPI |
| `packages` | Python packages to include (via `find_packages()`) |
| `install_requires` | Required dependencies |
| `extras_require` | Optional dependency groups |
| `classifiers` | PyPI classifiers (development status, audience, topics) |

**Sources:** [pip_package/setup.py:58-88]()

## Package Distribution

RLDS supports multiple distribution channels and build systems to accommodate different development workflows.

### Distribution Channels

```mermaid
graph TB
    Source["Source Code<br/>(GitHub)"]
    
    BazelBuild["Bazel Build<br/>Internal Google workflow"]
    
    SetupBuild["setup.py<br/>External distribution"]
    
    PyPIStable["PyPI (Stable)<br/>pip install rlds"]
    
    PyPINightly["PyPI (Nightly)<br/>pip install rlds<br/>(dev builds)"]
    
    GitHub["GitHub Source<br/>git clone"]
    
    Source --> BazelBuild
    Source --> SetupBuild
    Source --> GitHub
    
    SetupBuild --> PyPIStable
    SetupBuild --> PyPINightly
```

**Sources:** [pip_package/setup.py:1-89]()

### Development vs Production Builds

The build system supports both development and production use cases:

**Development (Bazel)**:
- Used for internal development and testing
- Manages dependencies through `@py_deps//:requirements.bzl` [rlds/tfds/BUILD.bazel:17]()
- Provides fine-grained build targets for selective compilation
- Enables efficient incremental builds

**Production (setup.py)**:
- Used for PyPI distribution
- Manages dependencies through `install_requires` and `extras_require` [pip_package/setup.py:29-71]()
- Produces wheel packages for end users
- Supports both stable and nightly releases

This dual-system approach allows RLDS to integrate with Google's internal infrastructure while remaining accessible to external users.

**Sources:** [pip_package/setup.py:1-89](), [rlds/tfds/BUILD.bazel:1-68]()

## Contributing Guidelines

When contributing to RLDS, developers should:

1. **Maintain minimal dependencies**: Avoid adding new required dependencies; prefer optional dependencies when possible
2. **Write comprehensive tests**: Every new feature should have corresponding test coverage
3. **Follow existing patterns**: Use Bazel build file patterns consistent with existing modules
4. **Document changes**: Update relevant wiki pages and docstrings
5. **Maintain backward compatibility**: RLDS is used by downstream projects; breaking changes require careful coordination

For detailed information on setting up your development environment, see [Development Environment](#9.3). For information on the internal package structure and module relationships, see [Package Structure](#9.1).

**Sources:** [pip_package/setup.py:1-89](), [rlds/tfds/BUILD.bazel:1-68]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pip_package/setup.py](pip_package/setup.py)
- [rlds/__init__.py](rlds/__init__.py)
- [rlds/transformations/__init__.py](rlds/transformations/__init__.py)

</details>



## Purpose and Scope

This document describes the internal organization of the RLDS codebase, including directory structure, module relationships, and the public API surface. This information is intended for developers who want to understand, modify, or contribute to RLDS itself.

For information about using RLDS to create or process datasets, see [Getting Started](#2), [Core Concepts](#3), and [Data Transformations](#5). For building and testing the package, see [Build System](#9.2) and [Development Environment](#9.3).

## Directory Layout

The RLDS repository follows a modular structure with clear separation between core functionality, transformations, TFDS integration, and distribution configuration:

```
rlds/
├── rlds/                          # Main package directory
│   ├── __init__.py               # Public API aggregation
│   ├── rlds_types.py             # Core data structures (Episode, Step)
│   ├── metadata/                 # Metadata standards
│   │   ├── __init__.py
│   │   └── metadata_types.py     # Standard metadata fields
│   ├── transformations/          # Data transformation utilities
│   │   ├── __init__.py
│   │   ├── alignment.py          # Alignment operations (SAR ↔ RSA)
│   │   ├── dataset_concat.py     # Concatenation operations
│   │   ├── dataset_stats.py      # Statistical operations
│   │   ├── dataset_truncate.py   # Truncation operations
│   │   ├── flexible_batch.py     # Batching with auto-tuning
│   │   ├── nested_ops.py         # Episode/step hierarchy operations
│   │   ├── pattern.py            # Reverb pattern integration
│   │   └── shape_ops.py          # Shape and initialization utilities
│   ├── tfds/                     # TensorFlow Datasets integration
│   │   ├── config_generator.py   # Auto-generate TFDS configs
│   │   └── episode_writer.py     # Write episodes to TFDS
│   └── examples/                 # Example notebooks
├── pip_package/                   # Distribution configuration
│   ├── setup.py                  # PyPI package setup
│   └── rlds_version.py           # Version management
├── docker/                        # Containerization
│   └── release.dockerfile        # Release environment
├── docs/                          # Documentation
└── BUILD                          # Bazel build configuration
```

Sources: Repository structure inferred from [rlds/__init__.py:1-45](), [rlds/transformations/__init__.py:1-48](), [pip_package/setup.py:1-89]()

## Module Organization

### Core Package (`rlds/`)

The top-level `rlds` package aggregates and exports the primary API surface. The package is organized into three main layers:

```mermaid
graph TB
    subgraph "Public API Layer"
        Init["rlds/__init__.py"]
    end
    
    subgraph "Data Types Layer"
        Types["rlds/rlds_types.py<br/>Episode, Step, BatchedStep<br/>OBSERVATION, ACTION, REWARD"]
        Meta["rlds/metadata/"]
    end
    
    subgraph "Transformations Layer"
        TransInit["rlds/transformations/__init__.py"]
        NestedOps["rlds/transformations/nested_ops.py"]
        FlexBatch["rlds/transformations/flexible_batch.py"]
        ShapeOps["rlds/transformations/shape_ops.py"]
        DatasetConcat["rlds/transformations/dataset_concat.py"]
        DatasetStats["rlds/transformations/dataset_stats.py"]
        DatasetTrunc["rlds/transformations/dataset_truncate.py"]
        Alignment["rlds/transformations/alignment.py"]
        Pattern["rlds/transformations/pattern.py"]
    end
    
    subgraph "TFDS Integration Layer"
        ConfigGen["rlds/tfds/config_generator.py"]
        EpisodeWriter["rlds/tfds/episode_writer.py"]
    end
    
    Init -->|"imports"| Types
    Init -->|"imports"| Meta
    Init -->|"imports"| TransInit
    
    TransInit -->|"exports"| NestedOps
    TransInit -->|"exports"| FlexBatch
    TransInit -->|"exports"| ShapeOps
    TransInit -->|"exports"| DatasetConcat
    TransInit -->|"exports"| DatasetStats
    TransInit -->|"exports"| DatasetTrunc
    TransInit -->|"exports"| Alignment
    TransInit -->|"exports"| Pattern
    
    NestedOps -->|"uses"| Types
    FlexBatch -->|"uses"| Types
    DatasetConcat -->|"uses"| Types
    DatasetConcat -->|"uses"| ShapeOps
    DatasetStats -->|"uses"| Types
    DatasetTrunc -->|"uses"| Types
    Alignment -->|"uses"| Types
    Pattern -->|"uses"| Types
    
    ConfigGen -->|"uses"| Types
    EpisodeWriter -->|"uses"| Types
```

**Diagram: Module dependency graph showing how RLDS components relate**

Sources: [rlds/__init__.py:19-44](), [rlds/transformations/__init__.py:18-47]()

### Data Types Module (`rlds_types.py`)

The `rlds_types` module is the foundational component, defining core data structures and constants. All other modules depend on it:

| Export | Type | Description | Line Reference |
|--------|------|-------------|----------------|
| `Episode` | TypeAlias | Dataset of Steps | [rlds/__init__.py:33]() |
| `Step` | TypeAlias | Dictionary of tensors | [rlds/__init__.py:40]() |
| `BatchedStep` | TypeAlias | Batched step dictionary | [rlds/__init__.py:28]() |
| `BatchedEpisode` | TypeAlias | Batched episode structure | [rlds/__init__.py:27]() |
| `build_episode` | Function | Episode constructor | [rlds/__init__.py:29]() |
| `build_step` | Function | Step constructor | [rlds/__init__.py:30]() |
| `OBSERVATION` | Constant | "observation" key | [rlds/__init__.py:38]() |
| `ACTION` | Constant | "action" key | [rlds/__init__.py:25]() |
| `REWARD` | Constant | "reward" key | [rlds/__init__.py:39]() |
| `DISCOUNT` | Constant | "discount" key | [rlds/__init__.py:32]() |
| `IS_FIRST` | Constant | "is_first" key | [rlds/__init__.py:35]() |
| `IS_LAST` | Constant | "is_last" key | [rlds/__init__.py:36]() |
| `IS_TERMINAL` | Constant | "is_terminal" key | [rlds/__init__.py:37]() |
| `STEPS` | Constant | "steps" key | [rlds/__init__.py:43]() |
| `ALIGNMENT` | Constant | "alignment" key | [rlds/__init__.py:26]() |
| `CORE_STEP_FIELDS` | Constant | Set of required fields | [rlds/__init__.py:31]() |

Sources: [rlds/__init__.py:25-44]()

### Metadata Module (`rlds/metadata/`)

The metadata subpackage defines standard metadata fields for episodes and datasets. These fields are optional but recommended for dataset interoperability.

Sources: [rlds/__init__.py:19]()

### Transformations Subpackage (`rlds/transformations/`)

The transformations subpackage contains eight specialized modules, each handling a specific category of data processing operations:

```mermaid
graph LR
    subgraph "Transformations Entry Point"
        TransInit["transformations/__init__.py"]
    end
    
    subgraph "Structure Operations"
        NestedOps["nested_ops.py<br/>map_nested_steps<br/>apply_nested_steps<br/>map_steps<br/>episode_length<br/>final_step<br/>sum_dataset<br/>sum_nested_steps"]
        FlexBatch["flexible_batch.py<br/>batch<br/>BATCH_AUTO_TUNE"]
    end
    
    subgraph "Data Manipulation"
        DatasetConcat["dataset_concat.py<br/>concatenate<br/>concat_if_terminal"]
        DatasetTrunc["dataset_truncate.py<br/>truncate_after_condition"]
        Alignment["alignment.py<br/>shift_keys<br/>add_alignment_to_step<br/>AlignmentType"]
    end
    
    subgraph "Analysis & Utilities"
        DatasetStats["dataset_stats.py<br/>mean_and_std<br/>sar_fields_mask"]
        ShapeOps["shape_ops.py<br/>zeros_from_spec<br/>uniform_from_spec<br/>zero_dataset_like"]
        Pattern["pattern.py<br/>pattern_map<br/>pattern_map_from_transform<br/>step_spec"]
    end
    
    TransInit -->|"line 33-39"| NestedOps
    TransInit -->|"line 30-31"| FlexBatch
    TransInit -->|"line 22-23"| DatasetConcat
    TransInit -->|"line 28"| DatasetTrunc
    TransInit -->|"line 18-20"| Alignment
    TransInit -->|"line 25-26"| DatasetStats
    TransInit -->|"line 45-47"| ShapeOps
    TransInit -->|"line 41-43"| Pattern
```

**Diagram: Transformations subpackage showing module categories and exported functions**

| Module | Primary Functions | Purpose |
|--------|------------------|---------|
| `nested_ops.py` | `map_nested_steps`, `apply_nested_steps`, `map_steps`, `episode_length`, `sum_dataset`, `sum_nested_steps`, `final_step` | Process hierarchical episode/step structures |
| `flexible_batch.py` | `batch`, `BATCH_AUTO_TUNE` | Batching with automatic performance tuning |
| `dataset_concat.py` | `concatenate`, `concat_if_terminal` | Combine datasets and add absorbing states |
| `dataset_truncate.py` | `truncate_after_condition` | Conditional dataset truncation |
| `alignment.py` | `shift_keys`, `add_alignment_to_step`, `AlignmentType` | Change data alignment (SAR ↔ RSA) |
| `dataset_stats.py` | `mean_and_std`, `sar_fields_mask` | Statistical operations across datasets |
| `shape_ops.py` | `zeros_from_spec`, `uniform_from_spec`, `zero_dataset_like` | Tensor initialization and sizing |
| `pattern.py` | `pattern_map`, `pattern_map_from_transform`, `step_spec` | Reverb pattern integration for transitions |

Sources: [rlds/transformations/__init__.py:18-47]()

### TFDS Integration (`rlds/tfds/`)

The TFDS integration layer provides utilities for persisting RLDS datasets to TensorFlow Datasets format and automatically generating TFDS configurations:

- **`config_generator.py`**: Automatically infers TFDS DatasetConfig from RLDS data specifications
- **`episode_writer.py`**: Provides the `EpisodeWriter` class for writing episodes to TFDS format with automatic sharding

Sources: Repository structure

## Dependency Architecture

RLDS follows a strict layered architecture where higher layers depend on lower layers but not vice versa:

```mermaid
graph TB
    subgraph "Layer 4: Distribution"
        Setup["pip_package/setup.py<br/>Package configuration"]
    end
    
    subgraph "Layer 3: Integration & Extensions"
        TFDS["rlds/tfds/<br/>config_generator.py<br/>episode_writer.py"]
        Examples["rlds/examples/<br/>Notebooks"]
    end
    
    subgraph "Layer 2: Transformations"
        Trans["rlds/transformations/<br/>8 specialized modules"]
    end
    
    subgraph "Layer 1: Core Types"
        Types["rlds/rlds_types.py<br/>Episode, Step, constants"]
        Meta["rlds/metadata/<br/>metadata_types.py"]
    end
    
    subgraph "Layer 0: External Dependencies"
        ExtDeps["absl-py, numpy<br/>tensorflow, tensorflow-datasets<br/>dm-reverb"]
    end
    
    Setup -->|"packages"| TFDS
    Setup -->|"packages"| Trans
    Setup -->|"packages"| Types
    Setup -->|"packages"| Meta
    
    TFDS -->|"imports"| Types
    Examples -->|"demonstrates"| Trans
    Examples -->|"demonstrates"| TFDS
    
    Trans -->|"imports"| Types
    
    Types -->|"depends on"| ExtDeps
    Trans -->|"depends on"| ExtDeps
    TFDS -->|"depends on"| ExtDeps
```

**Diagram: Layered dependency architecture showing how modules depend on each other**

### Dependency Rules

1. **Core types** (`rlds_types`, `metadata`) depend only on external libraries
2. **Transformations** depend on core types but not on TFDS integration
3. **TFDS integration** depends on core types and TensorFlow Datasets
4. **Distribution layer** packages all components but adds no functionality

This architecture ensures:
- Core types remain stable and lightweight
- Transformations can be used independently of TFDS
- Optional dependencies (TensorFlow, TFDS) don't affect core functionality

Sources: [rlds/__init__.py:19-44](), [rlds/transformations/__init__.py:18-47](), [pip_package/setup.py:29-40]()

## Public API Export Strategy

RLDS uses a two-level export strategy to provide a clean, organized public API:

### Top-Level Package (`rlds/__init__.py`)

The main `rlds` package exports:

1. **Subpackage references**: `metadata`, `transformations` (imported as modules)
2. **Core types and constructors**: `Episode`, `Step`, `BatchedEpisode`, `BatchedStep`, `build_episode`, `build_step`
3. **Field constants**: `OBSERVATION`, `ACTION`, `REWARD`, `DISCOUNT`, `IS_FIRST`, `IS_LAST`, `IS_TERMINAL`, `STEPS`, `ALIGNMENT`, `CORE_STEP_FIELDS`
4. **Type aliases**: `EpisodeFilterFn`, `StepFilterFn`, `StepMapFn`, `StepsToStepsFn`

Users access these via:
```python
import rlds

episode = rlds.build_episode(steps_dataset)
obs = step[rlds.OBSERVATION]
```

Sources: [rlds/__init__.py:19-44]()

### Transformations Subpackage (`rlds/transformations/__init__.py`)

The transformations subpackage exports functions from eight specialized modules:

```mermaid
graph TB
    UserCode["User Code:<br/>import rlds.transformations as rlds_trans"]
    
    TransInit["rlds/transformations/__init__.py<br/>Central export point"]
    
    Alignment["alignment.py<br/>add_alignment_to_step (line 18)<br/>AlignmentType (line 19)<br/>shift_keys (line 20)"]
    
    Concat["dataset_concat.py<br/>concat_if_terminal (line 22)<br/>concatenate (line 23)"]
    
    Stats["dataset_stats.py<br/>mean_and_std (line 25)<br/>sar_fields_mask (line 26)"]
    
    Trunc["dataset_truncate.py<br/>truncate_after_condition (line 28)"]
    
    Batch["flexible_batch.py<br/>batch (line 30)<br/>BATCH_AUTO_TUNE (line 31)"]
    
    Nested["nested_ops.py<br/>apply_nested_steps (line 33)<br/>episode_length (line 34)<br/>final_step (line 35)<br/>map_nested_steps (line 36)<br/>map_steps (line 37)<br/>sum_dataset (line 38)<br/>sum_nested_steps (line 39)"]
    
    Pattern["pattern.py<br/>pattern_map (line 41)<br/>pattern_map_from_transform (line 42)<br/>step_spec (line 43)"]
    
    Shape["shape_ops.py<br/>uniform_from_spec (line 45)<br/>zero_dataset_like (line 46)<br/>zeros_from_spec (line 47)"]
    
    UserCode -->|"accesses"| TransInit
    
    TransInit -->|"imports from"| Alignment
    TransInit -->|"imports from"| Concat
    TransInit -->|"imports from"| Stats
    TransInit -->|"imports from"| Trunc
    TransInit -->|"imports from"| Batch
    TransInit -->|"imports from"| Nested
    TransInit -->|"imports from"| Pattern
    TransInit -->|"imports from"| Shape
```

**Diagram: Transformations API export strategy showing how functions are aggregated**

Users access these via:
```python
import rlds.transformations as rlds_trans

batched_ds = rlds_trans.batch(ds, size=32)
episodes = rlds_trans.map_nested_steps(episodes, transform_fn)
```

Sources: [rlds/transformations/__init__.py:18-47]()

## Distribution Configuration

### Package Metadata (`pip_package/setup.py`)

The distribution is configured with:

| Configuration | Value | Line Reference |
|---------------|-------|----------------|
| Package name | `'rlds'` | [pip_package/setup.py:59]() |
| Version source | `rlds_version.__version__` | [pip_package/setup.py:51]() |
| Core dependencies | `absl-py`, `numpy` | [pip_package/setup.py:29-32]() |
| Optional dependencies | `tensorflow`, `tensorflow-datasets`, `dm-reverb` | [pip_package/setup.py:36-40]() |
| Package discovery | `find_packages()` | [pip_package/setup.py:67]() |
| Extra install target | `'tensorflow'` | [pip_package/setup.py:69-71]() |

### Dependency Strategy

RLDS uses a minimal core dependency strategy:

- **Core dependencies** (always installed): `absl-py` for command-line utilities and logging, `numpy` for numerical operations
- **Optional dependencies** (installed via `pip install rlds[tensorflow]`): TensorFlow, TensorFlow Datasets, and Reverb

This approach prevents version conflicts when downstream projects have specific TensorFlow version requirements.

Sources: [pip_package/setup.py:29-71]()

### Versioning

Version management follows semantic versioning with support for nightly builds:

- Version defined in `pip_package/rlds_version.py` as `__version__`
- Production releases use semantic versioning (e.g., `0.1.8`)
- Nightly builds append `.devYYYYMMDD` format (e.g., `0.1.8.dev20240115`)

The `--nightly` flag in setup.py triggers dev version generation.

Sources: [pip_package/setup.py:51-56]()

## Module Import Patterns

### Direct Core Imports

Core types and constants are imported directly:
```python
from rlds import Episode, Step, OBSERVATION, ACTION, REWARD
```

### Subpackage Imports

Subpackages are imported as modules for namespacing:
```python
from rlds import transformations
from rlds import metadata
```

### Aliased Imports

Common pattern for transformations:
```python
import rlds.transformations as rlds_trans
```

This pattern is used throughout examples and documentation to maintain clear code organization while avoiding verbose qualified names.

Sources: [rlds/__init__.py:19-44](), [rlds/transformations/__init__.py:1-48]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pip_package/setup.py](pip_package/setup.py)
- [rlds/tfds/BUILD.bazel](rlds/tfds/BUILD.bazel)

</details>



## Purpose and Scope

This document describes the build systems used in the RLDS project. RLDS employs a dual build system approach: **Bazel** for internal development and testing, and **setuptools** for PyPI distribution. This page covers build target definitions, dependency management, test execution, and package building procedures.

For information about the overall package structure and module organization, see [Package Structure](#9.1). For development environment setup, see [Development Environment](#9.3).

---

## Build System Overview

RLDS uses two complementary build systems to serve different audiences and workflows:

| Build System | Primary Use Case | Configuration Files | Target Audience |
|-------------|------------------|---------------------|-----------------|
| **Bazel** | Development, testing, internal workflows | `BUILD.bazel` files | Google internal developers, contributors |
| **setuptools** | Package distribution, PyPI publishing | `pip_package/setup.py` | External users, pip installation |

This dual approach allows RLDS to leverage Bazel's hermetic build capabilities for development while providing standard Python packaging for public distribution.

**Dual Build System Architecture**

```mermaid
graph TB
    subgraph "Source Code"
        Core["rlds/<br/>Core modules"]
        TFDS["rlds/tfds/<br/>TFDS integration"]
        Trans["rlds/transformations/<br/>Transformation modules"]
        Tests["*_test.py<br/>Unit tests"]
    end
    
    subgraph "Bazel Build System"
        BazelFiles["BUILD.bazel files<br/>Build target definitions"]
        BazelBuild["bazel build<br/>Compile and link"]
        BazelTest["bazel test<br/>Execute tests"]
        BazelRules["rules_python<br/>Python rules"]
        RequirementsBzl["@py_deps//:requirements.bzl<br/>Dependency declarations"]
    end
    
    subgraph "Setuptools Build System"
        SetupPy["pip_package/setup.py<br/>Package configuration"]
        Version["pip_package/rlds_version.py<br/>Version number"]
        FindPackages["find_packages()<br/>Auto-discover modules"]
        WheelBuild["python setup.py bdist_wheel<br/>Build distribution"]
    end
    
    subgraph "Build Artifacts"
        BazelArtifacts["Bazel output<br/>bazel-bin/"]
        Wheel["Wheel file<br/>rlds-x.y.z-py3-none-any.whl"]
        PyPI["PyPI Distribution<br/>pip install rlds"]
    end
    
    Core --> BazelFiles
    TFDS --> BazelFiles
    Trans --> BazelFiles
    Tests --> BazelFiles
    
    BazelFiles --> BazelRules
    RequirementsBzl --> BazelRules
    BazelRules --> BazelBuild
    BazelRules --> BazelTest
    
    BazelBuild --> BazelArtifacts
    BazelTest --> BazelArtifacts
    
    Core --> SetupPy
    TFDS --> SetupPy
    Trans --> SetupPy
    Version --> SetupPy
    SetupPy --> FindPackages
    FindPackages --> WheelBuild
    
    WheelBuild --> Wheel
    Wheel --> PyPI
```

Sources: [pip_package/setup.py:1-89](), [rlds/tfds/BUILD.bazel:1-68]()

---

## Bazel Build System

Bazel is the primary build system for RLDS development. It provides hermetic builds, efficient caching, and precise dependency management.

### BUILD.bazel Structure

Each module in RLDS contains a `BUILD.bazel` file that defines build targets. These files specify:
- **py_library**: Python library targets
- **py_test**: Python test targets
- **dependencies**: Internal and external dependencies

**Example: TFDS Module Build Targets**

The TFDS integration module demonstrates the typical structure:

```mermaid
graph LR
    subgraph "rlds/tfds/BUILD.bazel"
        TFDSLib["py_library: tfds<br/>__init__.py"]
        ConfigGenLib["py_library: config_generator<br/>config_generator.py"]
        EpisodeWriterLib["py_library: episode_writer<br/>episode_writer.py"]
        ConfigGenTest["py_test: config_generator_test<br/>config_generator_test.py"]
    end
    
    subgraph "Dependencies"
        RLDSTypes["//rlds:rlds_types"]
        TF["requirement('tensorflow')"]
        TFDS_Req["requirement('tensorflow-datasets')"]
        Numpy["requirement('numpy')"]
        Absl["requirement('absl-py')"]
    end
    
    TFDSLib --> ConfigGenLib
    
    ConfigGenLib --> RLDSTypes
    ConfigGenLib --> TF
    ConfigGenLib --> TFDS_Req
    ConfigGenLib --> Numpy
    
    EpisodeWriterLib --> RLDSTypes
    EpisodeWriterLib --> TFDS_Req
    
    ConfigGenTest --> ConfigGenLib
    ConfigGenTest --> Absl
    ConfigGenTest --> Numpy
    ConfigGenTest --> TF
    ConfigGenTest --> TFDS_Req
```

Sources: [rlds/tfds/BUILD.bazel:1-68]()

### Build Target Definitions

The `BUILD.bazel` files use Bazel's Python rules to define targets:

**Library Target Pattern**
```
py_library(
    name = "target_name",
    srcs = ["source_files.py"],
    srcs_version = "PY3",
    deps = [
        "//internal:dependencies",
        requirement("external-package"),
    ],
)
```

Key components from [rlds/tfds/BUILD.bazel:24-43]():
- `name`: Target identifier used for dependencies
- `srcs`: Source Python files
- `srcs_version`: Python version specification (PY3)
- `deps`: List of dependencies (internal targets or external requirements)

**Test Target Pattern**
```
py_test(
    name = "test_name",
    srcs = ["test_file.py"],
    python_version = "PY3",
    srcs_version = "PY3",
    deps = [
        ":library_under_test",
        requirement("test-framework"),
    ],
)
```

From [rlds/tfds/BUILD.bazel:55-67](), test targets specify:
- `python_version`: Runtime Python version
- Dependencies include the library being tested
- Test framework dependencies (e.g., `absl-py`)

### Dependency Management

Bazel manages dependencies through the `requirements.bzl` file, which is loaded at the top of each `BUILD.bazel` file:

```
load("@py_deps//:requirements.bzl", "requirement")
```

This provides the `requirement()` function for declaring external dependencies. As seen in [rlds/tfds/BUILD.bazel:17](), this approach ensures consistent dependency versions across all targets.

**Dependency Types**

| Dependency Type | Syntax | Example | Purpose |
|----------------|---------|---------|---------|
| Internal | `"//package:target"` | `"//rlds:rlds_types"` | Other RLDS modules |
| External | `requirement("package")` | `requirement("tensorflow")` | PyPI packages |

### Build Commands

**Building Specific Targets**
```bash
bazel build //rlds/tfds:config_generator
bazel build //rlds/tfds:episode_writer
```

**Building All Targets**
```bash
bazel build //rlds/...
```

**Running Tests**
```bash
bazel test //rlds/tfds:config_generator_test
bazel test //rlds/...
```

Sources: [rlds/tfds/BUILD.bazel:1-68]()

---

## Setuptools Configuration

The setuptools configuration in `setup.py` handles PyPI distribution and external installation via `pip`.

### Package Configuration Structure

**Version Management**

Version numbers are centralized in `rlds_version.py` and imported dynamically:

```python
spec = import_util.spec_from_file_location('rlds_version', 'rlds_version.py')
rlds_version = import_util.module_from_spec(spec)
spec.loader.exec_module(rlds_version)
version = rlds_version.__version__
```

From [pip_package/setup.py:25-51](), this approach allows:
- Single source of truth for version numbers
- Dynamic version modification for nightly builds
- Semantic versioning (e.g., "0.1.8")

**Nightly Build Versioning**

When `--nightly` flag is provided, the version is modified:
```python
if '--nightly' in sys.argv:
  sys.argv.remove('--nightly')
  version += '.dev' + datetime.datetime.now().strftime('%Y%m%d')
```

This produces versions like `0.1.8.dev20240315`.

Sources: [pip_package/setup.py:25-56]()

### Dependency Management Strategy

RLDS uses a tiered dependency approach to prevent version conflicts:

**Core Dependencies** (always installed):
```python
requirements = [
    'absl-py',
    'numpy',
]
```

**Optional Dependencies** (installed via extras):
```python
optional_requirements = [
    'tensorflow',
    'tensorflow-datasets',
    'dm-reverb'
]
```

The rationale from [pip_package/setup.py:34-40]():
> TF is a requirement, but some of the libraries that depend on us require a specific version of TF, so we let them install it.

This design allows downstream projects to specify their own TensorFlow versions without conflicts.

**Dependency Installation Modes**

| Installation Command | Dependencies Installed | Use Case |
|---------------------|------------------------|----------|
| `pip install rlds` | Core only (absl-py, numpy) | When TF is managed separately |
| `pip install rlds[tensorflow]` | Core + optional (TF, TFDS, Reverb) | Full installation |

Sources: [pip_package/setup.py:29-71]()

### Package Discovery and Metadata

**Automatic Package Discovery**
```python
packages=find_packages()
```

From [pip_package/setup.py:67](), `find_packages()` automatically discovers all Python packages in the source tree, ensuring that `rlds`, `rlds.tfds`, `rlds.transformations`, and `rlds.metadata` are all included.

**Package Metadata**

The setup configuration includes comprehensive metadata:

```python
setup(
    name='rlds',
    version=version,
    description='A Python library for Reinforcement Learning Datasets.',
    long_description=long_description,
    author='Google Research',
    license='Apache License, Version 2.0',
    keywords='reinforcement-learning python machine learning datasets',
    classifiers=[...],
)
```

From [pip_package/setup.py:58-88](), classifiers specify:
- Development status: "Alpha"
- Target audience: Developers, Education, Science/Research
- Operating system: POSIX/Linux
- Python version: 3, 3.8
- Topics: Scientific/Engineering, AI, Mathematics

Sources: [pip_package/setup.py:58-88]()

---

## Build Target Dependencies

The following diagram illustrates the dependency relationships between build targets in the TFDS integration module:

**TFDS Module Build Graph**

```mermaid
graph TB
    subgraph "Build Targets"
        TFDS["py_library: tfds<br/>Public API"]
        ConfigGen["py_library: config_generator<br/>Auto-generate TFDS configs"]
        EpisodeWriter["py_library: episode_writer<br/>Write episodes to TFDS"]
        ConfigGenTest["py_test: config_generator_test<br/>Unit tests"]
    end
    
    subgraph "Internal Dependencies"
        RLDSTypes["//rlds:rlds_types<br/>Core data structures"]
    end
    
    subgraph "External Dependencies from @py_deps"
        TensorFlow["requirement('tensorflow')<br/>ML framework"]
        TFDSPkg["requirement('tensorflow-datasets')<br/>Dataset catalog"]
        Numpy["requirement('numpy')<br/>Numerical arrays"]
        Absl["requirement('absl-py')<br/>Testing utilities"]
    end
    
    TFDS -->|exports| ConfigGen
    
    ConfigGen -->|depends on| RLDSTypes
    ConfigGen -->|depends on| TensorFlow
    ConfigGen -->|depends on| TFDSPkg
    ConfigGen -->|depends on| Numpy
    
    EpisodeWriter -->|depends on| RLDSTypes
    EpisodeWriter -->|depends on| TFDSPkg
    
    ConfigGenTest -->|tests| ConfigGen
    ConfigGenTest -->|depends on| Absl
    ConfigGenTest -->|depends on| Numpy
    ConfigGenTest -->|depends on| TensorFlow
    ConfigGenTest -->|depends on| TFDSPkg
```

**Key Observations:**
- All targets depend on `//rlds:rlds_types` as the foundational module
- TensorFlow dependencies are isolated to specific modules
- Test targets depend on both the library under test and test frameworks
- The `tfds` library target aggregates sub-modules for public API

Sources: [rlds/tfds/BUILD.bazel:24-67]()

---

## Running Tests

### Bazel Test Execution

Tests are executed using Bazel's test runner, which provides:
- Hermetic test environments
- Parallel test execution
- Test result caching
- Detailed test output

**Running Individual Tests**
```bash
bazel test //rlds/tfds:config_generator_test
```

**Running All Tests in a Package**
```bash
bazel test //rlds/tfds/...
```

**Running All Tests in the Repository**
```bash
bazel test //rlds/...
```

**Test Output**

Bazel provides test results with:
- Pass/fail status for each test
- Execution time
- Logs for failed tests
- Coverage information (when enabled)

Sources: [rlds/tfds/BUILD.bazel:55-67]()

---

## Building Distribution Packages

### Creating Wheel Files

The standard workflow for creating distribution packages:

**1. Navigate to pip_package directory**
```bash
cd pip_package
```

**2. Build wheel file**
```bash
python setup.py bdist_wheel
```

This creates a wheel file in `dist/` directory, e.g., `rlds-0.1.8-py3-none-any.whl`.

**3. Install locally for testing**
```bash
pip install dist/rlds-0.1.8-py3-none-any.whl
```

### Nightly Builds

For development builds with date-stamped versions:

```bash
python setup.py --nightly bdist_wheel
```

This produces a version like `0.1.8.dev20240315`, allowing multiple development releases per day.

From [pip_package/setup.py:54-56](), the `--nightly` flag:
- Appends `.dev` to the version
- Adds current date in YYYYMMDD format
- Allows testing of unreleased features

### Publishing to PyPI

**Test PyPI Upload** (recommended first step):
```bash
twine upload --repository-url https://test.pypi.org/legacy/ dist/*
```

**Production PyPI Upload**:
```bash
twine upload dist/*
```

Sources: [pip_package/setup.py:1-89]()

---

## Build System Integration

The following diagram shows how the two build systems integrate with the development and distribution workflow:

**Build System Workflow**

```mermaid
graph TB
    Developer["Developer"]
    
    subgraph "Development Workflow (Bazel)"
        CodeChange["Code Changes"]
        BazelBuild["bazel build //rlds/..."]
        BazelTest["bazel test //rlds/..."]
        BazelPass{"Tests Pass?"}
    end
    
    subgraph "Distribution Workflow (setuptools)"
        VersionUpdate["Update rlds_version.py"]
        BuildWheel["python setup.py bdist_wheel"]
        LocalTest["pip install dist/*.whl<br/>Local testing"]
        UploadTest["twine upload to test.pypi.org"]
        UploadProd["twine upload to pypi.org"]
    end
    
    subgraph "Artifacts"
        BazelOut["bazel-bin/<br/>Build artifacts"]
        WheelFile["dist/rlds-x.y.z-py3-none-any.whl"]
        TestPyPI["Test PyPI"]
        PyPI["Production PyPI"]
    end
    
    Developer --> CodeChange
    CodeChange --> BazelBuild
    BazelBuild --> BazelTest
    BazelTest --> BazelPass
    BazelPass -->|No| CodeChange
    BazelPass -->|Yes| BazelOut
    
    BazelOut --> VersionUpdate
    VersionUpdate --> BuildWheel
    BuildWheel --> WheelFile
    WheelFile --> LocalTest
    LocalTest --> UploadTest
    UploadTest --> TestPyPI
    TestPyPI --> UploadProd
    UploadProd --> PyPI
```

**Workflow Stages:**

1. **Development**: Use Bazel for rapid iteration and testing
2. **Pre-release**: Update version, build wheel, test locally
3. **Validation**: Upload to Test PyPI, verify installation
4. **Release**: Upload to production PyPI

Sources: [pip_package/setup.py:1-89](), [rlds/tfds/BUILD.bazel:1-68]()

---

## Summary

The RLDS build system employs a dual approach:

| Aspect | Bazel | setuptools |
|--------|-------|-----------|
| **Purpose** | Development & testing | Distribution |
| **Configuration** | `BUILD.bazel` files | `pip_package/setup.py` |
| **Dependencies** | `@py_deps//:requirements.bzl` | `install_requires`, `extras_require` |
| **Build Command** | `bazel build //rlds/...` | `python setup.py bdist_wheel` |
| **Test Command** | `bazel test //rlds/...` | N/A (use Bazel) |
| **Output** | `bazel-bin/` directory | Wheel file in `dist/` |
| **Audience** | Contributors, Google internal | PyPI users, external developers |

This architecture ensures that RLDS can leverage Google's internal tooling while remaining accessible to the broader Python community through standard packaging conventions.

Sources: [pip_package/setup.py:1-89](), [rlds/tfds/BUILD.bazel:1-68]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/release.dockerfile](docker/release.dockerfile)
- [rlds/requirements.txt](rlds/requirements.txt)

</details>



## Purpose and Scope

This document describes how to set up a development environment for contributing to RLDS. It covers the Docker-based containerized environment, system dependencies, and Python package requirements needed to build, test, and modify the RLDS codebase.

This page is for developers working on RLDS itself. For instructions on installing RLDS as a user, see [Installation](#2.1). For information about the build system and running tests, see [Build System](#9.2). For the overall package structure, see [Package Structure](#9.1).

## Development Environment Overview

RLDS provides a Docker-based development environment that includes all necessary system dependencies, Python packages, and build tools. This containerized approach ensures consistency across different development machines and matches the environment used for releases.

The development environment includes:
- **Base OS**: Ubuntu 20.04
- **Python**: Python 3.8
- **Build System**: Bazel 3.7.2
- **ML Framework**: TensorFlow
- **Dataset Tools**: TensorFlow Datasets
- **Experience Replay**: dm-reverb
- **System Libraries**: Build tools, compression libraries, and development headers

```mermaid
graph TB
    subgraph "Docker Container"
        subgraph "Base System (Ubuntu 20.04)"
            SystemPackages["System Packages<br/>build-essential, git, curl<br/>libhdf5-serial-dev, libpng-dev<br/>python3.8, python3.8-dev"]
            Bazel["Bazel 3.7.2<br/>/usr/local/bin/bazel<br/>bazel-complete.bash"]
        end
        
        subgraph "Python Environment"
            Pip["pip, setuptools, wheel<br/>via get-pip.py"]
            CoreDeps["Core Dependencies<br/>numpy, absl-py<br/>dm-tree, dataclasses"]
            MLDeps["ML Dependencies<br/>tensorflow<br/>tensorflow-datasets<br/>dm-reverb"]
        end
        
        subgraph "RLDS Source"
            SourceCode["RLDS Codebase<br/>/rlds/<br/>Mounted or copied"]
            Workdir["Working Directory<br/>/rlds"]
        end
    end
    
    SystemPackages --> Bazel
    SystemPackages --> Pip
    Pip --> CoreDeps
    Pip --> MLDeps
    CoreDeps --> SourceCode
    MLDeps --> SourceCode
    Bazel --> SourceCode
    SourceCode --> Workdir
    
    style Workdir fill:#f9f9f9
    style Bazel fill:#f9f9f9
    style MLDeps fill:#f9f9f9
```

**Sources**: [docker/release.dockerfile:1-98]()

## Docker-Based Setup

### Dockerfile Structure

The RLDS development environment is defined in a multi-stage Dockerfile that installs dependencies in a specific order to optimize build caching.

```mermaid
graph TD
    Base["FROM ubuntu:20.04<br/>ARG cpu_base_image"]
    
    Timezone["Configure Timezone<br/>DEBIAN_FRONTEND=noninteractive<br/>apt-get install tzdata"]
    
    SysDeps["Install System Dependencies<br/>apt-get install<br/>software-properties-common<br/>build-essential, git, curl<br/>python3.8-dev, python3.8-distutils<br/>libfreetype6-dev, libhdf5-serial-dev"]
    
    GetPip["Download get-pip.py<br/>curl -O bootstrap.pypa.io/get-pip.py"]
    
    InstallBazel["Install Bazel 3.7.2<br/>Download installer<br/>Run installer script<br/>Add bash completion"]
    
    PipPackages["Install Python Packages<br/>tensorflow<br/>tensorflow-datasets<br/>dm-reverb, dm-tree<br/>numpy, pandas, h5py"]
    
    Symlink["Create python symlink<br/>ln -s /usr/bin/python3 /usr/bin/python"]
    
    CopySource["ADD . /rlds/<br/>WORKDIR /rlds"]
    
    Base --> Timezone
    Timezone --> SysDeps
    SysDeps --> GetPip
    GetPip --> InstallBazel
    InstallBazel --> PipPackages
    PipPackages --> Symlink
    Symlink --> CopySource
    
    style Base fill:#f9f9f9
    style CopySource fill:#f9f9f9
```

**Sources**: [docker/release.dockerfile:1-98]()

### Building the Docker Image

To build the Docker development image:

```bash
# From the RLDS repository root
docker build -f docker/release.dockerfile -t rlds-dev .
```

The build process performs the following steps:

1. **Base Image Setup** [docker/release.dockerfile:2-3](): Uses Ubuntu 20.04 as the foundation
2. **Timezone Configuration** [docker/release.dockerfile:15-16](): Sets timezone non-interactively to prevent build hangs
3. **System Dependencies** [docker/release.dockerfile:19-43](): Installs build tools, development headers, and system libraries
4. **pip Installation** [docker/release.dockerfile:46](): Downloads and will use get-pip.py to install pip
5. **Bazel Installation** [docker/release.dockerfile:49-62](): Downloads and installs Bazel 3.7.2 with bash completion
6. **Python Dependencies** [docker/release.dockerfile:65-86](): Installs TensorFlow and related packages
7. **Source Code** [docker/release.dockerfile:94-95](): Copies RLDS codebase to /rlds

### Running the Development Container

To start an interactive development session:

```bash
# Run with source mounted (recommended for development)
docker run -it -v $(pwd):/rlds rlds-dev /bin/bash

# Run with source copied (as per Dockerfile)
docker run -it rlds-dev /bin/bash
```

The container will start in the `/rlds` working directory [docker/release.dockerfile:95]() with all dependencies pre-installed.

**Sources**: [docker/release.dockerfile:94-97]()

## System Dependencies

The Docker environment installs the following system-level dependencies:

| Package Category | Packages | Purpose |
|-----------------|----------|---------|
| Build Tools | `build-essential`, `pkg-config` | C/C++ compilation for native extensions |
| Version Control | `git` | Source code management |
| Python Development | `python3-dev`, `python3.8-dev`, `python3.8-distutils` | Python headers and distribution tools |
| Networking | `curl`, `aria2` | Downloading packages and data |
| Compression | `unzip` | Archive extraction |
| Media Libraries | `libfreetype6-dev`, `libpng-dev`, `sox` | Image and audio processing |
| HDF5 Support | `libhdf5-serial-dev` | Binary data format for datasets |
| Messaging | `libzmq3-dev` | ZeroMQ for distributed computing |
| Utilities | `less`, `lsof`, `rsync`, `rename`, `vim` | Development convenience tools |

**Sources**: [docker/release.dockerfile:19-43]()

## Python Dependencies

### Core Python Packages

The development environment includes both core and optional dependencies:

```mermaid
graph LR
    subgraph "Core Dependencies"
        AbslPy["absl-py<br/>Command-line & logging"]
        Numpy["numpy<br/>Numerical arrays"]
    end
    
    subgraph "ML Framework"
        TF["tensorflow<br/>ML framework"]
    end
    
    subgraph "Dataset Tools"
        TFDS["tensorflow-datasets<br/>Dataset catalog"]
        DMTree["dm-tree>=0.1.5<br/>Nested structure handling"]
        H5py["h5py<br/>HDF5 file I/O"]
        Pandas["pandas<br/>Data analysis"]
    end
    
    subgraph "Experience Replay"
        Reverb["dm-reverb<br/>Replay buffer patterns"]
    end
    
    subgraph "Utilities"
        Contextlib2["contextlib2<br/>Context managers"]
        Dataclasses["dataclasses<br/>Data structures"]
        GoogleAPI["google-api-python-client<br/>API access"]
        OAuth["oauth2client<br/>Authentication"]
        Portpicker["portpicker<br/>Port allocation"]
    end
    
    TF --> TFDS
    Numpy --> TF
    DMTree --> TFDS
    TFDS --> Reverb
```

**Sources**: [docker/release.dockerfile:65-86](), [rlds/requirements.txt:1-6]()

### requirements.txt

The minimal set of dependencies for RLDS is specified in `requirements.txt`:

| Package | Purpose |
|---------|---------|
| `absl-py` | Command-line flags and logging utilities |
| `numpy` | Core numerical computing library |
| `dm-reverb` | Experience replay buffer integration (for pattern operations) |
| `tensorflow` | ML framework (required for TFDS integration) |
| `tensorflow-datasets` | Dataset catalog and loading infrastructure |

**Sources**: [rlds/requirements.txt:1-6]()

### Docker Extended Dependencies

The Docker environment includes additional packages beyond `requirements.txt` for development convenience:

| Package | Purpose | Dockerfile Line |
|---------|---------|-----------------|
| `contextlib2` | Additional context manager utilities | [docker/release.dockerfile:66]() |
| `dm-tree>=0.1.5` | Tree structure manipulation for nested data | [docker/release.dockerfile:67]() |
| `dataclasses` | Data class support (backport for Python < 3.7) | [docker/release.dockerfile:68]() |
| `google-api-python-client` | Google API access for cloud storage | [docker/release.dockerfile:69]() |
| `h5py` | HDF5 file format support for datasets | [docker/release.dockerfile:70]() |
| `oauth2client` | OAuth authentication for APIs | [docker/release.dockerfile:72]() |
| `pandas` | Data analysis and manipulation | [docker/release.dockerfile:73]() |
| `portpicker` | Automatic port selection for testing | [docker/release.dockerfile:74]() |

**Sources**: [docker/release.dockerfile:65-76]()

## Bazel Configuration

The development environment includes Bazel 3.7.2 [docker/release.dockerfile:49](), the build system used by RLDS.

### Bazel Installation Process

```mermaid
graph TD
    Download["Download Bazel Installer<br/>bazel-3.7.2-installer-linux-x86_64.sh<br/>from GitHub releases"]
    
    MakeExecutable["Make Script Executable<br/>chmod +x bazel-*.sh"]
    
    RunInstaller["Run Installer<br/>./bazel-3.7.2-installer-linux-x86_64.sh<br/>Installs to /usr/local/bin/bazel"]
    
    AddCompletion["Add Bash Completion<br/>cp /usr/local/lib/bazel/bin/bazel-complete.bash<br/>to /etc/bash_completion.d"]
    
    Cleanup["Clean Up<br/>rm installer script"]
    
    Download --> MakeExecutable
    MakeExecutable --> RunInstaller
    RunInstaller --> AddCompletion
    AddCompletion --> Cleanup
```

**Sources**: [docker/release.dockerfile:49-62]()

### Bazel Features Available

The installed Bazel environment includes:

- **Bazel Binary**: Located at `/usr/local/bin/bazel`
- **Version**: 3.7.2 [docker/release.dockerfile:49]()
- **Bash Completion**: Auto-complete for Bazel commands in the shell [docker/release.dockerfile:62]()
- **Python Compatibility**: Bazel uses `/usr/bin/python` which is symlinked to `python3` [docker/release.dockerfile:91]()

**Sources**: [docker/release.dockerfile:49-62](), [docker/release.dockerfile:91]()

## Python Version Configuration

The Docker environment is configured for Python 3.8:

```mermaid
graph LR
    Python38["python3.8<br/>System installation<br/>/usr/bin/python3.8"]
    
    Python3["python3<br/>Default Python 3<br/>/usr/bin/python3"]
    
    Python["python<br/>Bazel compatibility<br/>/usr/bin/python"]
    
    Python38 --> Python3
    Python3 -- "symlink" --> Python
    
    Python --> BazelBuilds["Bazel Builds<br/>Uses 'python' executable"]
```

**Key Configuration Points**:

- **Python 3.8 Dev**: Installed with development headers for compiling native extensions [docker/release.dockerfile:33]()
- **Python 3.8 Distutils**: Required for packaging in Python >= 3.8 [docker/release.dockerfile:35]()
- **Python Symlink**: Bazel requires the executable to be named `python` [docker/release.dockerfile:91]()

**Sources**: [docker/release.dockerfile:11](), [docker/release.dockerfile:33-35](), [docker/release.dockerfile:91]()

## Using the Development Environment

### Container Workflow

```mermaid
graph TB
    Start["Start Container<br/>docker run -it -v $(pwd):/rlds rlds-dev"]
    
    WorkDir["Automatically in /rlds<br/>WORKDIR /rlds"]
    
    Build["Build RLDS<br/>bazel build //rlds/..."]
    
    Test["Run Tests<br/>bazel test //rlds/..."]
    
    Modify["Edit Source Code<br/>Changes reflected via volume mount"]
    
    Rebuild["Rebuild<br/>bazel build //rlds/..."]
    
    Shell["Interactive Shell<br/>/bin/bash"]
    
    Start --> WorkDir
    WorkDir --> Shell
    Shell --> Build
    Shell --> Test
    Shell --> Modify
    Modify --> Rebuild
    Build --> Test
```

**Sources**: [docker/release.dockerfile:95-97]()

### Development Commands

Once inside the Docker container, typical development commands include:

**Build Commands**:
- `bazel build //rlds/...` - Build all RLDS targets
- `bazel build //rlds:rlds` - Build the main RLDS package
- `bazel build //rlds/transformations/...` - Build transformations module

**Test Commands**:
- `bazel test //rlds/...` - Run all tests
- `bazel test //rlds/transformations/...` - Run transformation tests
- `bazel test //rlds:rlds_types_test` - Run specific test

**Interactive Python**:
- `python3` - Start Python REPL with all dependencies available
- `python3 -c "import rlds; print(rlds.__version__)"` - Verify RLDS installation

### Volume Mounting for Development

For active development, mount the source directory as a volume:

```bash
# Mount current directory to /rlds in container
docker run -it -v $(pwd):/rlds rlds-dev /bin/bash
```

This approach allows:
- **Live Editing**: Changes to files on the host are immediately visible in the container
- **Build Persistence**: Bazel cache remains in the container for faster rebuilds
- **IDE Integration**: Use your preferred IDE on the host while building/testing in the container

**Sources**: [docker/release.dockerfile:94-97]()

## Local Development (Alternative to Docker)

For developers who prefer not to use Docker, the development environment can be set up locally by following the same steps as the Dockerfile:

### Prerequisites

- Ubuntu 20.04 (or compatible Linux distribution)
- Python 3.8 installed
- sudo access for installing system packages

### Manual Setup Steps

1. **Install System Dependencies**:
   ```bash
   sudo apt-get update
   sudo apt-get install -y \
       software-properties-common build-essential git curl \
       python3.8-dev python3.8-distutils \
       libfreetype6-dev libhdf5-serial-dev libpng-dev libzmq3-dev
   ```

2. **Install pip**:
   ```bash
   curl -O https://bootstrap.pypa.io/get-pip.py
   python3.8 get-pip.py
   ```

3. **Install Bazel** (Optional, for building):
   ```bash
   wget https://github.com/bazelbuild/bazel/releases/download/3.7.2/bazel-3.7.2-installer-linux-x86_64.sh
   chmod +x bazel-3.7.2-installer-linux-x86_64.sh
   ./bazel-3.7.2-installer-linux-x86_64.sh --user
   ```

4. **Install Python Dependencies**:
   ```bash
   python3.8 -m pip install -r rlds/requirements.txt
   ```

5. **Create Python Symlink** (if needed for Bazel):
   ```bash
   sudo ln -s /usr/bin/python3.8 /usr/bin/python
   ```

**Sources**: [docker/release.dockerfile:19-91](), [rlds/requirements.txt:1-6]()

## Environment Variables

The Docker environment sets the following environment variable:

| Variable | Value | Purpose |
|----------|-------|---------|
| `BAZEL_VERSION` | `3.7.2` | Specifies Bazel version for scripts |

**Sources**: [docker/release.dockerfile:51]()

## Customizing the Environment

### Using Different Base Images

The Dockerfile supports customization via build arguments:

```bash
# Use GPU-enabled base image
docker build \
  --build-arg base_image="nvidia/cuda:11.2.2-cudnn8-runtime-ubuntu20.04" \
  -f docker/release.dockerfile \
  -t rlds-dev-gpu .

# Use different Python version (if supported)
docker build \
  --build-arg python_version="python3.9" \
  -f docker/release.dockerfile \
  -t rlds-dev-py39 .
```

**Available Build Arguments**:
- `cpu_base_image`: Base image for CPU-only builds [docker/release.dockerfile:1]()
- `base_image`: Actual base image to use [docker/release.dockerfile:2]()
- `python_version`: Python version to install [docker/release.dockerfile:11]()
- `bazel_version`: Bazel version to install [docker/release.dockerfile:49]()
- `tensorflow_pip`: TensorFlow package name [docker/release.dockerfile:78]()

**Sources**: [docker/release.dockerfile:1-11](), [docker/release.dockerfile:49](), [docker/release.dockerfile:78]()

### Adding Additional Dependencies

To add extra Python packages for development:

```bash
# Run container with pip install
docker run -it rlds-dev /bin/bash
pip install jupyter matplotlib seaborn  # Example: visualization tools
```

For permanent additions, modify the `pip_dependencies` argument in the Dockerfile [docker/release.dockerfile:65-76]().

**Sources**: [docker/release.dockerfile:65-76]()