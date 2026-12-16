<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/detectron2 · page 9 Projects · fetched 2026-11-19 -->

# Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/DensePose/densepose/__init__.py](projects/DensePose/densepose/__init__.py)
- [projects/DensePose/densepose/config.py](projects/DensePose/densepose/config.py)
- [projects/DensePose/densepose/data/build.py](projects/DensePose/densepose/data/build.py)
- [projects/DensePose/train_net.py](projects/DensePose/train_net.py)

</details>



Projects are self-contained research extensions built on top of Detectron2 that demonstrate how to extend the framework for new computer vision tasks. Each project is a complete implementation of a research paper or experimental feature, packaged with its own configurations, data loaders, models, and training scripts. Projects serve as both functional implementations and as examples for researchers building custom extensions.

For detailed information about the core training system that projects build upon, see [Training System](#4). For model architecture components that projects can extend, see [Model Architecture](#3).

## Purpose and Scope

Projects in Detectron2 are located in the `projects/` directory and represent experimental or task-specific extensions that:
- Implement research papers with full reproducibility
- Extend Detectron2's configuration, data, and modeling systems
- Provide reference implementations for custom task development
- Demonstrate best practices for extending the framework

The primary example project is **DensePose**, which extends Detectron2 for dense human pose estimation. For comprehensive documentation of the DensePose project, see [DensePose](#9.1).

## Project Structure

### Directory Organization

A typical Detectron2 project follows a standardized structure that mirrors and extends the core framework:

```mermaid
graph TB
    subgraph "projects/ProjectName/"
        TrainScript["train_net.py<br/>Main training entry point"]
        ConfigsDir["configs/<br/>YAML/Python configs"]
        
        subgraph "projectname/ (Python package)"
            Init["__init__.py<br/>Registration & imports"]
            Config["config.py<br/>Config extensions"]
            
            subgraph "data/"
                DataBuild["build.py<br/>Data loader builders"]
                DataMapper["dataset_mapper.py<br/>Custom mappers"]
                Datasets["datasets/<br/>Dataset registration"]
            end
            
            subgraph "modeling/"
                Models["Custom model components"]
                ROIHeads["roi_heads.py"]
                Predictors["predictors.py"]
            end
            
            subgraph "evaluation/"
                Evaluators["Custom evaluators"]
            end
        end
    end
    
    TrainScript --> Init
    ConfigsDir --> Config
    Init --> Config
    Init --> DataBuild
    Init --> Models
    Init --> Evaluators
```

**Sources:** [projects/DensePose/train_net.py:1-85](), [projects/DensePose/densepose/__init__.py:1-23]()

### Core Components

Each project typically contains:

| Component | Purpose | Example (DensePose) |
|-----------|---------|---------------------|
| Training Script | Main entry point for training/evaluation | `train_net.py` |
| Configuration Extensions | Task-specific config options | `config.py` with `add_densepose_config()` |
| Data Pipeline | Custom data loading and preprocessing | `data/build.py`, `data/dataset_mapper.py` |
| Model Components | Task-specific architectures | `modeling/roi_heads/`, `modeling/predictors/` |
| Evaluators | Custom evaluation metrics | `evaluation/` |
| Datasets | Dataset registration and utilities | `data/datasets/builtin.py` |

**Sources:** [projects/DensePose/densepose/__init__.py:1-23]()

## Integration with Detectron2

Projects integrate with the core Detectron2 framework through several extension mechanisms:

```mermaid
graph LR
    subgraph "Detectron2 Core"
        CoreConfig["CfgNode<br/>Base Config"]
        CoreRegistry["Registry System<br/>META_ARCH, BACKBONE, etc."]
        CoreData["build_detection_train_loader<br/>build_detection_test_loader"]
        CoreTrainer["DefaultTrainer"]
    end
    
    subgraph "Project (e.g., DensePose)"
        ProjectConfig["add_densepose_config()<br/>Extends CfgNode"]
        ProjectRegistry["Register custom components<br/>@META_ARCH_REGISTRY.register()"]
        ProjectData["Custom build functions<br/>build_detection_train_loader"]
        ProjectTrainer["Custom Trainer<br/>extends DefaultTrainer"]
    end
    
    ProjectConfig -->|"Adds new fields"| CoreConfig
    ProjectRegistry -->|"Registers new classes"| CoreRegistry
    ProjectData -->|"Wraps/extends"| CoreData
    ProjectTrainer -->|"Inherits from"| CoreTrainer
```

**Sources:** [projects/DensePose/densepose/config.py:1-278](), [projects/DensePose/densepose/__init__.py:1-23]()

### Registration Pattern

Projects use Detectron2's registry system to register custom components:

```python
# In project __init__.py
from .data.datasets import builtin  # Registers datasets via import
from .converters import builtin as builtin_converters  # Registers converters
from .modeling.roi_heads import DensePoseROIHeads  # Registers via decorator
```

The import-based registration pattern ensures that project components are automatically available when the project module is imported.

**Sources:** [projects/DensePose/densepose/__init__.py:3-22]()

## Configuration Extension System

### Adding Project-Specific Configuration

Projects extend the base configuration by adding new fields to the `CfgNode`:

```mermaid
graph TD
    GetCfg["get_cfg()<br/>Returns base CfgNode"]
    AddProject["add_densepose_config(cfg)<br/>Adds project fields"]
    MergeFile["cfg.merge_from_file()<br/>Load project config"]
    MergeOpts["cfg.merge_from_list()<br/>CLI overrides"]
    Freeze["cfg.freeze()<br/>Lock configuration"]
    
    GetCfg --> AddProject
    AddProject --> MergeFile
    MergeFile --> MergeOpts
    MergeOpts --> Freeze
    
    subgraph "Configuration Fields Added"
        DensePoseHead["MODEL.ROI_DENSEPOSE_HEAD.*<br/>Head architecture settings"]
        CSEConfig["MODEL.ROI_DENSEPOSE_HEAD.CSE.*<br/>Continuous Surface Embeddings"]
        EvalConfig["DENSEPOSE_EVALUATION.*<br/>Evaluation settings"]
        BootstrapConfig["BOOTSTRAP_DATASETS<br/>BOOTSTRAP_MODEL.*"]
        DatasetConfig["DATASETS.CATEGORY_MAPS<br/>DATASETS.WHITELISTED_CATEGORIES"]
    end
    
    AddProject -.-> DensePoseHead
    AddProject -.-> CSEConfig
    AddProject -.-> EvalConfig
    AddProject -.-> BootstrapConfig
    AddProject -.-> DatasetConfig
```

**Sources:** [projects/DensePose/densepose/config.py:1-278](), [projects/DensePose/train_net.py:26-35]()

### Configuration Functions

The DensePose project demonstrates multiple configuration extension patterns:

| Function | Purpose | Config Scope |
|----------|---------|--------------|
| `add_densepose_head_config()` | Adds DensePose head architecture settings | `MODEL.ROI_DENSEPOSE_HEAD.*` |
| `add_densepose_head_cse_config()` | Adds Continuous Surface Embeddings config | `MODEL.ROI_DENSEPOSE_HEAD.CSE.*` |
| `add_hrnet_config()` | Adds HRNet backbone configuration | `MODEL.HRNET.*` |
| `add_bootstrap_config()` | Adds bootstrapping dataset config | `BOOTSTRAP_DATASETS`, `BOOTSTRAP_MODEL.*` |
| `add_dataset_category_config()` | Adds category mapping/whitelisting | `DATASETS.CATEGORY_MAPS`, `DATASETS.WHITELISTED_CATEGORIES` |
| `add_evaluation_config()` | Adds evaluation-specific settings | `DENSEPOSE_EVALUATION.*` |

**Sources:** [projects/DensePose/densepose/config.py:8-278]()

### Nested Configuration Nodes

Projects can add deeply nested configuration with `CfgNode(new_allowed=True)` for flexible schema:

```python
# Example: CSE configuration with nested options
_C.MODEL.ROI_DENSEPOSE_HEAD.CSE = CN()
_C.MODEL.ROI_DENSEPOSE_HEAD.CSE.EMBED_SIZE = 16
_C.MODEL.ROI_DENSEPOSE_HEAD.CSE.EMBEDDERS = CN(new_allowed=True)
_C.MODEL.ROI_DENSEPOSE_HEAD.CSE.SHAPE_TO_SHAPE_CYCLE_LOSS = CN({"ENABLED": False})
_C.MODEL.ROI_DENSEPOSE_HEAD.CSE.PIX_TO_SHAPE_CYCLE_LOSS = CN({"ENABLED": False})
```

**Sources:** [projects/DensePose/densepose/config.py:105-156]()

## Data Pipeline Extensions

### Custom Data Loaders

Projects can override or wrap the core data loading functions to add custom functionality:

```mermaid
graph TB
    CoreLoader["d2_build_detection_train_loader<br/>(Detectron2 core)"]
    
    ProjectWrapper["build_detection_train_loader<br/>(DensePose wrapper)"]
    
    subgraph "DensePose Extensions"
        CategoryMerge["_merge_categories()<br/>Merge categories across datasets"]
        CategoryMap["_add_category_maps_to_metadata()<br/>Apply category mappings"]
        ClassToMesh["_maybe_add_class_to_mesh_name_map_to_metadata()<br/>Class → mesh mapping"]
        CombineDatasets["combine_detection_dataset_dicts()<br/>Combine multiple datasets"]
        FilterInstances["_get_train_keep_instance_predicate()<br/>Filter annotations"]
    end
    
    subgraph "Bootstrap Loaders"
        InferenceLoader["build_inference_based_loader()<br/>Model-driven data generation"]
        CombinedLoader["CombinedDataLoader<br/>Mix supervised + bootstrap data"]
    end
    
    ProjectWrapper --> CategoryMap
    ProjectWrapper --> ClassToMesh
    CategoryMap --> CombineDatasets
    ClassToMesh --> CombineDatasets
    CombineDatasets --> FilterInstances
    FilterInstances --> CoreLoader
    
    InferenceLoader --> CombinedLoader
    CoreLoader --> CombinedLoader
```

**Sources:** [projects/DensePose/densepose/data/build.py:428-461](), [projects/DensePose/densepose/data/build.py:651-703]()

### Category Merging and Mapping

DensePose implements sophisticated category handling to train on multiple datasets:

```mermaid
graph LR
    Dataset1["Dataset A<br/>cat_id: 1 (person)"]
    Dataset2["Dataset B<br/>cat_id: 225 (cat)<br/>mapped_id: 1"]
    
    CategoryMap["DATASETS.CATEGORY_MAPS<br/>{225: 1}"]
    
    MergeFunc["_merge_categories()<br/>Collect all category mappings"]
    
    ContiguousMap["thing_dataset_id_to_contiguous_id<br/>{1: 0, 225: 0}"]
    
    MergedMeta["MetadataCatalog<br/>thing_classes: ['person']"]
    
    Dataset1 --> MergeFunc
    Dataset2 --> MergeFunc
    CategoryMap --> MergeFunc
    
    MergeFunc --> ContiguousMap
    ContiguousMap --> MergedMeta
```

This allows training class-agnostic models by mapping different animal categories to the same class as human data.

**Sources:** [projects/DensePose/densepose/data/build.py:85-109](), [projects/DensePose/densepose/data/build.py:316-352]()

### Instance Filtering

Projects define custom predicates to filter training instances:

```python
# Combines multiple filtering criteria
def _get_train_keep_instance_predicate(cfg):
    - Has annotations and not crowd-only
    - Has sufficient keypoints (if keypoint task enabled)
    - Has mask annotations (if mask task enabled)  
    - Has DensePose annotations (if DensePose task enabled)
```

**Sources:** [projects/DensePose/densepose/data/build.py:152-246]()

## Model and Component Extensions

### Training Script Customization

Projects provide their own `train_net.py` that sets up project-specific components:

```mermaid
graph TD
    ArgParse["default_argument_parser()<br/>Parse command line args"]
    
    Setup["setup(args)<br/>Initialize configuration"]
    GetCfg["get_cfg()"]
    AddConfig["add_densepose_config(cfg)"]
    MergeConfig["merge_from_file + merge_from_list"]
    
    BuildModel["Trainer.build_model(cfg)<br/>Build model with project components"]
    
    CreateTrainer["Trainer(cfg)<br/>Custom trainer instance"]
    
    Train["trainer.train()<br/>Execute training loop"]
    
    ArgParse --> Setup
    Setup --> GetCfg
    GetCfg --> AddConfig
    AddConfig --> MergeConfig
    
    MergeConfig --> BuildModel
    BuildModel --> CreateTrainer
    CreateTrainer --> Train
```

**Sources:** [projects/DensePose/train_net.py:1-84]()

### Custom Trainer Extensions

Projects can extend `DefaultTrainer` to add custom functionality:

```python
class Trainer(DefaultTrainer):
    # Custom model building
    # Custom evaluator selection
    # Custom data loader building
    # Custom hooks registration
```

The DensePose project uses a custom `Trainer` class (imported from `densepose.engine`) that handles DensePose-specific requirements like bootstrap datasets and custom evaluation.

**Sources:** [projects/DensePose/train_net.py:22](), [projects/DensePose/train_net.py:45-62]()

## Bootstrap Training System

DensePose demonstrates an advanced training technique using inference-based data loaders:

```mermaid
graph TB
    subgraph "Supervised Data Stream"
        SupervisedDataset["Annotated DensePose Dataset"]
        SupervisedLoader["build_detection_train_loader()"]
    end
    
    subgraph "Bootstrap Data Stream"
        VideoDataset["Video/Image Dataset<br/>(unlabeled)"]
        TrainedModel["Pre-trained Model<br/>BOOTSTRAP_MODEL.WEIGHTS"]
        InferenceLoader["InferenceBasedLoader<br/>Run inference on unlabeled data"]
        DataSampler["build_data_sampler()<br/>Sample predictions as pseudo-GT"]
        DataFilter["ScoreBasedFilter<br/>Filter low-confidence predictions"]
    end
    
    subgraph "Combined Training"
        CombinedLoader["CombinedDataLoader<br/>Mix both streams with RATIO"]
        TrainingLoop["Training Loop<br/>Train on real + pseudo labels"]
    end
    
    SupervisedDataset --> SupervisedLoader
    
    VideoDataset --> InferenceLoader
    TrainedModel --> InferenceLoader
    InferenceLoader --> DataSampler
    DataSampler --> DataFilter
    
    SupervisedLoader --> CombinedLoader
    DataFilter --> CombinedLoader
    CombinedLoader --> TrainingLoop
```

**Sources:** [projects/DensePose/densepose/data/build.py:50-52](), [projects/DensePose/densepose/data/build.py:651-703](), [projects/DensePose/densepose/config.py:50-103]()

### Bootstrap Configuration

Bootstrap datasets are configured as a list of specifications:

```python
BOOTSTRAP_DATASETS = [
    {
        "DATASET": "video_dataset_name",
        "RATIO": 0.1,  # Mix ratio with supervised data
        "IMAGE_LOADER": {...},
        "INFERENCE": {"INPUT_BATCH_SIZE": 4, "OUTPUT_BATCH_SIZE": 2},
        "DATA_SAMPLER": {"TYPE": "densepose_uniform", ...},
        "FILTER": {"TYPE": "detection_score", "MIN_VALUE": 0.5}
    }
]
```

**Sources:** [projects/DensePose/densepose/config.py:59-85]()

## Key Takeaways

### Extending Detectron2 for New Tasks

To create a new project:

1. **Create project structure** in `projects/YourProject/`
2. **Extend configuration** via `add_yourproject_config(cfg)` functions
3. **Register components** using Detectron2's registry system
4. **Customize data pipeline** by wrapping or replacing data loaders
5. **Implement custom models** by extending base classes and registering them
6. **Provide training script** that sets up project-specific components
7. **Add evaluators** for task-specific metrics

### DensePose as Reference Implementation

DensePose demonstrates:
- Complex configuration with nested options (CSE, evaluation, bootstrap)
- Multi-dataset training with category mapping
- Custom data filtering and instance predicates
- Bootstrap training with inference-based pseudo-labeling
- Integration of custom model components (ROI heads, predictors)
- Task-specific evaluation metrics

**Sources:** [projects/DensePose/densepose/__init__.py:1-23](), [projects/DensePose/densepose/config.py:1-278](), [projects/DensePose/densepose/data/build.py:1-739]()

---

