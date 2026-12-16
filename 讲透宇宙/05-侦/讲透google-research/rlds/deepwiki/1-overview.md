<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rlds · page 1 Overview · fetched 2026-11-24 -->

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

