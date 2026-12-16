<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robomimic · page 3 Datasets · fetched 2026-11-13 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/__init__.py](robomimic/__init__.py)
- [robomimic/envs/env_robosuite.py](robomimic/envs/env_robosuite.py)
- [robomimic/scripts/download_datasets.py](robomimic/scripts/download_datasets.py)
- [robomimic/scripts/download_momart_datasets.py](robomimic/scripts/download_momart_datasets.py)
- [robomimic/utils/test_utils.py](robomimic/utils/test_utils.py)

</details>



**Purpose and Scope**: This page provides an overview of robomimic's dataset system, including dataset sources, registry mechanisms, HDF5 format, and integration with the training pipeline. For detailed information on the internal HDF5 structure and data organization, see [Dataset Structure](#3.2). For data loading and processing mechanisms during training, see [SequenceDataset and Loading](#3.3). For tools to manipulate and visualize datasets, see [Dataset Tools](#3.4). For environment configuration and metadata, see [Environment Creation and Metadata](#4.3).

## Overview

Robomimic provides a standardized dataset system for imitation learning and offline reinforcement learning. The framework includes:

- Centralized registry system for dataset discovery (`DATASET_REGISTRY`, `MOMART_DATASET_REGISTRY`)
- Automated download scripts for simulation and real-world datasets
- Standardized HDF5 format storing demonstration trajectories
- Multiple dataset types: proficient-human (ph), multi-human (mh), machine-generated (mg), paired
- Integration with PyTorch data loading infrastructure

All datasets use HDF5 files containing observation sequences, actions, rewards, and environment metadata required to reconstruct the exact simulation configuration.

**Sources**: robomimic/__init__.py:1-170, robomimic/scripts/download_datasets.py:1-174

## Dataset Registry System

Two global dictionaries manage dataset metadata and download URLs:

- `DATASET_REGISTRY`: Maps simulation and real-world datasets
- `MOMART_DATASET_REGISTRY`: Maps mobile manipulation datasets

### Registry Data Structure

```mermaid
graph TB
    subgraph "DATASET_REGISTRY Structure"
        Task["task<br/>'lift', 'can', 'square', etc."]
        DatasetType["dataset_type<br/>'ph', 'mh', 'mg', 'paired'"]
        HDF5Type["hdf5_type<br/>'raw', 'low_dim', 'image', etc."]
        Info["Metadata<br/>{url: str, horizon: int}"]
    end
    
    subgraph "MOMART_DATASET_REGISTRY Structure"
        MTask["task<br/>'table_setup_from_dishwasher', etc."]
        MType["dataset_type<br/>'expert', 'suboptimal', 'generalize', 'sample'"]
        MInfo["Metadata<br/>{url: str, size: float}"]
    end
    
    Task --> DatasetType
    DatasetType --> HDF5Type
    HDF5Type --> Info
    
    MTask --> MType
    MType --> MInfo
```

**Sources**: robomimic/__init__.py:4-29, robomimic/__init__.py:35-54

### Registration Functions

The `register_dataset_link()` and `register_momart_dataset_link()` functions populate the registries:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `register_dataset_link()` | Register robosuite dataset | task, dataset_type, hdf5_type, link, horizon |
| `register_momart_dataset_link()` | Register MoMaRT dataset | task, dataset_type, link, dataset_size |

**Sources**: robomimic/__init__.py:35-54, robomimic/__init__.py:118-135

### Available Dataset Types

#### Robosuite/Real-World Datasets

| Dataset Type | Code | Description | Available Tasks |
|--------------|------|-------------|-----------------|
| Proficient-Human | `ph` | High-quality demonstrations | lift, can, square, transport, tool_hang (sim)<br/>lift_real, can_real, tool_hang_real (real) |
| Multi-Human | `mh` | Varied skill demonstrations | lift, can, square, transport |
| Machine-Generated | `mg` | Automated policy rollouts | lift, can |
| Paired | `paired` | Goal-conditioned pairs | can |

**Sources**: robomimic/__init__.py:62-116, robomimic/scripts/download_datasets.py:53-54

#### MoMaRT Mobile Manipulation Datasets

| Dataset Type | Code | Description | Size Range |
|--------------|------|-------------|------------|
| Expert | `expert` | Expert demonstrations | 14-23 GB |
| Suboptimal | `suboptimal` | Mixed quality demonstrations | 14-36 GB |
| Generalize | `generalize` | Generalization test scenarios | 2.9-5.4 GB |
| Sample | `sample` | Small sample datasets | 0.6-1.1 GB |

Tasks: `table_setup_from_dishwasher`, `table_setup_from_dresser`, `table_cleanup_to_dishwasher`, `table_cleanup_to_sink`, `unload_dishwasher`

**Sources**: robomimic/__init__.py:137-166, robomimic/scripts/download_momart_datasets.py:55-67

### HDF5 Types

| HDF5 Type | Code | Content | Use Case |
|-----------|------|---------|----------|
| Raw | `raw` | Simulation states only | Extract observations later |
| Low-dimensional | `low_dim` | Proprioception + object states | State-based policies |
| Image | `image` | RGB images + low-dim | Vision-based policies |
| Low-dim sparse | `low_dim_sparse` | Low-dim + sparse rewards | Sparse reward learning |
| Low-dim dense | `low_dim_dense` | Low-dim + dense rewards | Dense reward learning |
| Image sparse | `image_sparse` | Images + sparse rewards | Vision + sparse rewards |
| Image dense | `image_dense` | Images + dense rewards | Vision + dense rewards |

**Sources**: robomimic/scripts/download_datasets.py:55

## Dataset Sources and Download Mechanism

```mermaid
graph TB
    subgraph "Dataset Hosting"
        HF["HuggingFace Hub<br/>repo: amandlek/robomimic<br/>HF_REPO_ID"]
        Stanford["Stanford Server<br/>downloads.cs.stanford.edu"]
    end
    
    subgraph "Dataset Categories"
        SimDatasets["Simulation Datasets<br/>DATASET_REGISTRY"]
        RealDatasets["Real Robot Datasets<br/>DATASET_REGISTRY<br/>(tasks ending in '_real')"]
        MomartDatasets["MoMaRT Datasets<br/>MOMART_DATASET_REGISTRY"]
    end
    
    subgraph "Download Scripts"
        DLScript["download_datasets.py<br/>FileUtils.download_file_from_hf()<br/>FileUtils.download_url()"]
        DLMomart["download_momart_datasets.py<br/>FileUtils.download_url()"]
    end
    
    subgraph "Local Storage"
        LocalHDF5["robomimic/datasets/<br/>task/dataset_type/<br/>*.hdf5"]
    end
    
    HF -.->|"sim datasets"| SimDatasets
    Stanford -.->|"real datasets"| RealDatasets
    Stanford -.->|"momart datasets"| MomartDatasets
    
    SimDatasets --> DLScript
    RealDatasets --> DLScript
    MomartDatasets --> DLMomart
    
    DLScript --> LocalHDF5
    DLMomart --> LocalHDF5
```

**Sources**: robomimic/__init__.py:32, robomimic/scripts/download_datasets.py:159-172, robomimic/scripts/download_momart_datasets.py:140-161

### Download Scripts Usage

**`download_datasets.py`** - Download simulation and real-world robosuite datasets:

```bash
# Default: lift task, ph dataset, low_dim observations
python download_datasets.py

# Download specific configurations
python download_datasets.py --tasks can square --dataset_types ph mh --hdf5_types low_dim image

# Download all simulation tasks
python download_datasets.py --tasks sim --dataset_types all --hdf5_types all

# Download all real robot datasets
python download_datasets.py --tasks real

# Dry run to preview downloads
python download_datasets.py --tasks all --dry_run
```

**Sources**: robomimic/scripts/download_datasets.py:1-174

**`download_momart_datasets.py`** - Download MoMaRT mobile manipulation datasets:

```bash
# Default: table_setup_from_dishwasher task, expert dataset
python download_momart_datasets.py

# Download all expert datasets (size warning required)
python download_momart_datasets.py --tasks all --dataset_types expert

# Download sample datasets for testing
python download_momart_datasets.py --tasks all --dataset_types sample

# Dry run to check sizes
python download_momart_datasets.py --tasks all --dataset_types all --dry_run
```

**Sources**: robomimic/scripts/download_momart_datasets.py:1-162

## HDF5 Dataset Format Overview

Robomimic datasets use HDF5 files with a standardized hierarchical structure:

```mermaid
graph TB
    Root["/"]
    
    DataGrp["data/<br/>(demonstration group)"]
    Demo0["demo_0/<br/>(trajectory 0)"]
    Demo1["demo_1/<br/>(trajectory 1)"]
    DemoN["demo_N/<br/>(trajectory N)"]
    
    ObsGrp["obs/<br/>(observation group)"]
    ObsKey1["agentview_image<br/>(RGB camera)"]
    ObsKey2["robot0_eef_pos<br/>(end-effector position)"]
    ObsKeyN["...<br/>(other observations)"]
    
    Actions["actions<br/>(T, action_dim)"]
    States["states<br/>(T, state_dim)"]
    Rewards["rewards<br/>(T,)"]
    Dones["dones<br/>(T,)"]
    
    MaskGrp["mask/<br/>(filter keys)"]
    TrainMask["train<br/>(demo indices array)"]
    ValidMask["valid<br/>(demo indices array)"]
    
    EnvArgs["env_args<br/>(JSON string)<br/>serialized from<br/>EnvRobosuite.serialize()"]
    
    Root --> DataGrp
    Root --> MaskGrp
    Root --> EnvArgs
    
    DataGrp --> Demo0
    DataGrp --> Demo1
    DataGrp --> DemoN
    
    Demo0 --> ObsGrp
    Demo0 --> Actions
    Demo0 --> States
    Demo0 --> Rewards
    Demo0 --> Dones
    
    ObsGrp --> ObsKey1
    ObsGrp --> ObsKey2
    ObsGrp --> ObsKeyN
    
    MaskGrp --> TrainMask
    MaskGrp --> ValidMask
```

**Sources**: Based on system architecture; detailed structure documented in [Dataset Structure](#3.2)

### Environment Metadata Serialization

Each dataset stores environment metadata via `EnvRobosuite.serialize()`:

```python
# Serialized to dataset at "env_args" key
{
    "env_name": "Lift",              # Environment class name
    "env_version": "1.5.0",          # robosuite version
    "type": EnvType.ROBOSUITE_TYPE,  # Environment type enum
    "env_kwargs": {                  # Complete initialization kwargs
        "robots": "Panda",
        "controller_configs": {...},
        "camera_names": ["agentview"],
        "camera_heights": 84,
        "camera_widths": 84,
        # ... all env configuration
    }
}
```

This metadata enables exact environment reconstruction during training and evaluation without manual configuration.

**Sources**: robomimic/envs/env_robosuite.py:451-462

### Dataset Processing Environment Creation

The `EnvRobosuite.create_for_data_processing()` class method creates environments configured for dataset processing tasks:

```python
# Used by dataset processing scripts
env = EnvRobosuite.create_for_data_processing(
    env_name="Lift",
    camera_names=["agentview", "robot0_eye_in_hand"],
    camera_height=84,
    camera_width=84,
    reward_shaping=True,
    use_depth_obs=False,
)
```

This method initializes `ObsUtils` with appropriate modality specifications and configures rendering parameters.

**Sources**: robomimic/envs/env_robosuite.py:464-545

## Integration with Training Pipeline

```mermaid
graph TB
    subgraph "Dataset Storage"
        HDF5Dataset["HDF5 File<br/>.hdf5"]
        EnvMeta["env_args<br/>(environment metadata)"]
    end
    
    subgraph "Data Loading"
        SeqDataset["SequenceDataset<br/>robomimic/utils/dataset.py"]
        MetaDataset["MetaDataset<br/>(multi-dataset aggregation)"]
        DataLoader["torch.utils.data.DataLoader<br/>(batching + workers)"]
    end
    
    subgraph "Observation Processing"
        ObsUtils["ObsUtils<br/>global registry"]
        ProcessObs["process_obs_dict()<br/>normalize, augment"]
        Encoders["ObservationEncoder<br/>feature extraction"]
    end
    
    subgraph "Training"
        TrainScript["train.py<br/>main training loop"]
        Config["config.train<br/>dataset paths, filter keys"]
        Algorithm["Algo<br/>(BC, BCQ, HBC, etc.)"]
    end
    
    HDF5Dataset --> SeqDataset
    EnvMeta -.->|"environment reconstruction"| TrainScript
    
    SeqDataset --> MetaDataset
    MetaDataset --> DataLoader
    
    DataLoader --> ProcessObs
    ProcessObs --> ObsUtils
    ProcessObs --> Encoders
    
    Config --> TrainScript
    TrainScript --> DataLoader
    Encoders --> Algorithm
```

**Sources**: Based on high-level architecture diagrams and training pipeline

### Training Configuration for Datasets

```python
# Configuration parameters from config.train
config.train.data = "/path/to/dataset.hdf5"          # Single dataset path
config.train.data = ["/path1.hdf5", "/path2.hdf5"]   # Multiple datasets

config.train.hdf5_filter_key = "train"               # Filter key for training demos
config.train.hdf5_validation_filter_key = "valid"    # Filter key for validation

config.train.hdf5_cache_mode = "low_dim"             # Cache strategy: all, low_dim, None
config.train.seq_length = 10                         # Sequence length for RNN policies
config.train.frame_stack = 1                         # Number of frames to stack
config.train.pad_seq_length = True                   # Pad sequences to fixed length
config.train.pad_frame_stack = True                  # Pad frame stacks

config.train.dataset_keys = ["actions", "rewards"]   # Dataset keys to load
config.train.goal_mode = None                        # Goal conditioning: None, last, etc.
config.train.num_data_workers = 0                    # PyTorch DataLoader workers
config.train.batch_size = 100                        # Training batch size
```

**Sources**: Based on training configuration system

## Test Datasets

Utility functions provide access to test datasets for development and testing:

```python
from robomimic.utils.test_utils import example_dataset_path, example_momart_dataset_path

# Get appropriate test dataset based on robosuite version
dataset_path = example_dataset_path()
# Returns: tests/assets/test.hdf5 (v0.3)
#          tests/assets/test_v141.hdf5 (v1.4)
#          tests/assets/test_v15.hdf5 (v1.5+)
# Automatically downloads from HuggingFace if missing

# Get test MoMaRT dataset
momart_path = example_momart_dataset_path()
# Returns: tests/assets/test_momart.hdf5
# Downloads sample dataset (0.6GB) if missing with user confirmation
```

**Sources**: robomimic/utils/test_utils.py:42-105

## Summary

The robomimic dataset system provides:

| Component | Description | Key Code Entities |
|-----------|-------------|-------------------|
| **Registry** | Centralized dataset catalog | `DATASET_REGISTRY`, `MOMART_DATASET_REGISTRY`, `HF_REPO_ID` |
| **Download** | Automated dataset retrieval | `download_datasets.py`, `download_momart_datasets.py`, `FileUtils.download_file_from_hf()` |
| **Format** | Standardized HDF5 structure | `data/`, `mask/`, `env_args` groups |
| **Metadata** | Environment serialization | `EnvRobosuite.serialize()`, `env_kwargs` |
| **Integration** | Training pipeline connection | `SequenceDataset`, `MetaDataset`, `DataLoader` |

**Dataset Type Codes**:
- Robosuite: `ph` (proficient-human), `mh` (multi-human), `mg` (machine-generated), `paired`
- MoMaRT: `expert`, `suboptimal`, `generalize`, `sample`

**HDF5 Type Codes**: `raw`, `low_dim`, `image`, `low_dim_sparse`, `low_dim_dense`, `image_sparse`, `image_dense`

For details on internal HDF5 structure including observation format, action storage, and filter keys, see [Dataset Structure](#3.2). For information on data loading mechanisms, caching strategies, and normalization, see [SequenceDataset and Loading](#3.3). For dataset manipulation tools including playback and observation extraction, see [Dataset Tools](#3.4).

**Sources**: robomimic/__init__.py:1-170, robomimic/scripts/download_datasets.py:1-174, robomimic/scripts/download_momart_datasets.py:1-162, robomimic/envs/env_robosuite.py:451-545

---

