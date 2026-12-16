<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rlds · page 2 Getting Started · fetched 2026-11-24 -->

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

