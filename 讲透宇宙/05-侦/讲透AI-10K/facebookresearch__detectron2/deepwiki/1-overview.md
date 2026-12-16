<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/detectron2 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GETTING_STARTED.md](GETTING_STARTED.md)
- [INSTALL.md](INSTALL.md)
- [MODEL_ZOO.md](MODEL_ZOO.md)
- [README.md](README.md)
- [configs/Detectron1-Comparisons/README.md](configs/Detectron1-Comparisons/README.md)
- [detectron2/data/datasets/coco.py](detectron2/data/datasets/coco.py)
- [detectron2/modeling/backbone/resnet.py](detectron2/modeling/backbone/resnet.py)
- [docs/conf.py](docs/conf.py)
- [docs/modules/config.rst](docs/modules/config.rst)
- [docs/notes/changelog.md](docs/notes/changelog.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/datasets.md](docs/tutorials/datasets.md)
- [docs/tutorials/index.rst](docs/tutorials/index.rst)
- [docs/tutorials/lazyconfigs.md](docs/tutorials/lazyconfigs.md)
- [docs/tutorials/models.md](docs/tutorials/models.md)
- [docs/tutorials/training.md](docs/tutorials/training.md)
- [docs/tutorials/write-models.md](docs/tutorials/write-models.md)
- [setup.py](setup.py)

</details>



Detectron2 is Facebook AI Research's computer vision framework that implements state-of-the-art object detection, instance segmentation, semantic segmentation, and keypoint detection algorithms. This document provides a high-level overview of the system architecture, components, and workflows of Detectron2.

For installation instructions, see [Installation Guide](#1.1). For a quick start guide, see [Getting Started](#1.2).

## System Architecture

Detectron2 is designed as a modular platform for computer vision research and applications. The system is composed of several interconnected components that enable both rapid experimentation and efficient deployment.

```mermaid
graph TD
    subgraph "Core Components"
        Config["Configuration System"]
        DataReg["Dataset Registration"]
        DataLoad["Data Loading"]
        Modeling["Model Architecture"]
        Training["Training Loop"]
        Eval["Evaluation"]
        Deploy["Deployment"]
    end

    Config --> Modeling
    Config --> DataLoad
    Config --> Training
    
    DataReg --> DataLoad
    Modeling --> Training
    Modeling --> Eval
    Training --> Eval
    Modeling --> Deploy

    DataLoad --> Training
```

Sources: 
- [setup.py:151-219](setup.py:151-219)
- [detectron2/engine/defaults.py:1-58](detectron2/engine/defaults.py:1-58)
- [detectron2/config/defaults.py:1-50](detectron2/config/defaults.py:1-50)

## Core Components

### Configuration System

Detectron2 uses a centralized configuration system to control all aspects of model training and inference. This system is built on YAML-based configs using the CfgNode class.

```mermaid
graph LR
    subgraph "Configuration System"
        YAML["YAML Files"] --> CfgNode["CfgNode (_C)"]
        CmdArgs["Command Line Args"] --> CfgNode
        CfgNode --> FrozenCfg["Frozen Config"]
        
        FrozenCfg --> BuildModel["build_model()"]
        FrozenCfg --> BuildDataLoader["build_detection_train_loader()"]
        FrozenCfg --> BuildOptimizer["build_optimizer()"]
        FrozenCfg --> BuildLRSched["build_lr_scheduler()"]
    end
```

Sources:
- [detectron2/config/defaults.py:1-30](detectron2/config/defaults.py:1-30)
- [detectron2/engine/defaults.py:82-143](detectron2/engine/defaults.py:82-143)
- [docs/tutorials/configs.md:1-25](docs/tutorials/configs.md:1-25)

### Data Pipeline

The data pipeline in Detectron2 handles dataset registration, loading, and processing.

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        Register["DatasetCatalog.register()"] --> DataDict["Dataset Dictionaries"]
        MetaReg["MetadataCatalog.get()"] --> Metadata["Dataset Metadata"]
        
        DataDict --> Builder["build_detection_train_loader()"]
        Builder --> Mapper["DatasetMapper"]
        Mapper --> Transforms["Transforms (Augmentation)"]
        Transforms --> BatchDataLoader["Batched DataLoader"]
        
        BatchDataLoader --> Model["Model"]
    end
```

Sources:
- [detectron2/data/datasets/coco.py:25-104](detectron2/data/datasets/coco.py:25-104)
- [docs/tutorials/datasets.md:1-50](docs/tutorials/datasets.md:1-50)
- [detectron2/engine/defaults.py:574-583](detectron2/engine/defaults.py:574-583)

### Model Architecture

Detectron2 provides a hierarchical structure for model architectures, with meta-architectures, backbones, and heads.

```mermaid
classDiagram
    class MetaArchitecture {
        <<interface>>
        +forward(batched_inputs)
        +losses()
        +inference()
    }
    
    class GeneralizedRCNN {
        +backbone
        +proposal_generator
        +roi_heads
        +forward()
    }
    
    class RetinaNet {
        +backbone
        +head
        +forward()
    }
    
    class Backbone {
        <<interface>>
        +forward()
        +output_shape()
    }
    
    class ResNet {
        +stages
        +forward()
    }
    
    class FPN {
        +bottom_up
        +forward()
    }
    
    class ROIHeads {
        <<interface>>
        +forward()
    }
    
    class StandardROIHeads {
        +box_pooler
        +box_head
        +mask_head
        +forward()
    }
    
    MetaArchitecture <|-- GeneralizedRCNN
    MetaArchitecture <|-- RetinaNet
    
    Backbone <|-- ResNet
    Backbone <|-- FPN
    
    ROIHeads <|-- StandardROIHeads
    
    GeneralizedRCNN *-- Backbone
    GeneralizedRCNN *-- ROIHeads
    RetinaNet *-- Backbone
```

Sources:
- [detectron2/modeling/backbone/resnet.py:32-200](detectron2/modeling/backbone/resnet.py:32-200)
- [docs/tutorials/models.md:1-50](docs/tutorials/models.md:1-50)
- [docs/tutorials/write-models.md:1-20](docs/tutorials/write-models.md:1-20)

### Training System

Detectron2's training system is built around the TrainerBase class, with extensions for different training scenarios.

```mermaid
classDiagram
    class TrainerBase {
        +register_hooks()
        +train(start_iter, max_iter)
        +run_step()
    }
    
    class SimpleTrainer {
        +model
        +data_loader
        +optimizer
        +run_step()
    }
    
    class AMPTrainer {
        +grad_scaler
        +run_step()
    }
    
    class DefaultTrainer {
        +build_hooks()
        +build_writers()
        +build_evaluator()
    }
    
    class HookBase {
        +before_train()
        +after_train()
        +before_step()
        +after_step()
    }
    
    class EvalHook {
        +test_and_save_results()
    }
    
    class PeriodicWriter {
        +writers
    }
    
    TrainerBase <|-- SimpleTrainer
    SimpleTrainer <|-- AMPTrainer
    SimpleTrainer <|-- DefaultTrainer
    
    HookBase <|-- EvalHook
    HookBase <|-- PeriodicWriter
    
    TrainerBase "1" *-- "many" HookBase
```

Sources:
- [detectron2/engine/train_loop.py:94-225](detectron2/engine/train_loop.py:94-225)
- [detectron2/engine/defaults.py:355-398](detectron2/engine/defaults.py:355-398)
- [detectron2/engine/hooks.py:44-100](detectron2/engine/hooks.py:44-100)
- [docs/tutorials/training.md:1-20](docs/tutorials/training.md:1-20)

### Evaluation System

Detectron2 provides a flexible evaluation system based on DatasetEvaluator interface.

```mermaid
flowchart TD
    subgraph "Evaluation"
        ModelInference["Model Inference"] -->|Predictions| DatasetEval["DatasetEvaluator"]
        TestLoader["build_detection_test_loader()"] -->|Images| ModelInference
        DatasetEval -->|Metrics| Results["Evaluation Results"]
        
        subgraph "Evaluators"
            COCOEval["COCOEvaluator"]
            SemSegEval["SemSegEvaluator"]
            PanopticEval["PanopticEvaluator"]
        end
        
        DatasetEval -.-> COCOEval
        DatasetEval -.-> SemSegEval
        DatasetEval -.-> PanopticEval
    end
```

Sources:
- [detectron2/evaluation/evaluator.py:15-100](detectron2/evaluation/evaluator.py:15-100)
- [detectron2/engine/defaults.py:595-666](detectron2/engine/defaults.py:595-666)
- [docs/tutorials/evaluation.md:1-13](docs/tutorials/evaluation.md:1-13)

## Data Flow

The following diagram illustrates how data flows through Detectron2 during both training and inference.

```mermaid
flowchart TD
    subgraph "Training Flow"
        DataReg["DatasetCatalog.register()"] --> DataLoader["build_detection_train_loader()"]
        DataLoader --> Batch["Batched Data"]
        Batch --> ModelForward["Model Forward Pass"]
        ModelForward --> Loss["Loss Computation"]
        Loss --> Backward["Backward Pass"]
        Backward --> Optimizer["Optimizer Step"]
        Optimizer --> NextIter["Next Iteration"]
        NextIter --> Batch
    end
    
    subgraph "Inference Flow"
        InputImg["Input Image"] --> Preprocess["Preprocessing"]
        Preprocess --> ModelInfer["Model Inference"]
        ModelInfer --> Postprocess["Postprocessing"]
        Postprocess --> Results["Results (Instances)"]
        Results --> Visualizer["Visualizer"]
    end
```

Sources:
- [detectron2/engine/defaults.py:284-352](detectron2/engine/defaults.py:284-352)
- [detectron2/engine/train_loop.py:226-340](detectron2/engine/train_loop.py:226-340)
- [docs/tutorials/models.md:63-96](docs/tutorials/models.md:63-96)

## Standard Data Formats

### Model Input Format

Detectron2 models use a standard input format for both training and inference. Models take a `list[dict]` as input, where each dict contains information about one image.

Key fields in the input dict include:

| Field | Type | Description |
| ----- | ---- | ----------- |
| `image` | Tensor | Image tensor in (C, H, W) format |
| `height`, `width` | int | Original image dimensions |
| `instances` | Instances | Contains ground truth annotations for training |
| `sem_seg` | Tensor | Semantic segmentation ground truth |
| `proposals` | Instances | Pre-computed proposals for Fast R-CNN |

Sources:
- [docs/tutorials/models.md:62-96](docs/tutorials/models.md:62-96)
- [detectron2/engine/defaults.py:329-349](detectron2/engine/defaults.py:329-349)

### Model Output Format

During training, models output a dict of losses. During inference, they output a `list[dict]`, with each dict containing predictions for one image.

Key fields in the output dict include:

| Field | Type | Description |
| ----- | ---- | ----------- |
| `instances` | Instances | Detection/segmentation results |
| `sem_seg` | Tensor | Semantic segmentation prediction |
| `proposals` | Instances | Region proposals for detector |
| `panoptic_seg` | Tuple | Panoptic segmentation prediction |

Sources:
- [docs/tutorials/models.md:107-130](docs/tutorials/models.md:107-130)

## Events and Metrics

Detectron2 provides a comprehensive event system for tracking metrics and visualizing progress during training.

```mermaid
flowchart LR
    subgraph "Events & Metrics"
        Storage["EventStorage"] --> Writer["EventWriter"]
        
        subgraph "Writers"
            JSONWriter["JSONWriter"]
            TensorBoard["TensorboardXWriter"]
            Console["CommonMetricPrinter"]
        end
        
        Writer --> JSONWriter
        Writer --> TensorBoard
        Writer --> Console
        
        Model --> |"metrics"| Storage
        Storage --> |"smoothed metrics"| Writer
    end
```

Sources:
- [detectron2/utils/events.py:321-557](detectron2/utils/events.py:321-557)
- [detectron2/engine/defaults.py:262-281](detectron2/engine/defaults.py:262-281)
- [detectron2/engine/hooks.py:157-189](detectron2/engine/hooks.py:157-189)

## Extending Detectron2

Detectron2 provides several extension points for customization:

1. **Custom datasets**: Register new datasets through the DatasetCatalog and MetadataCatalog
2. **Custom models**: Register new backbones, heads, or meta-architectures
3. **Custom training loop**: Implement a custom Trainer or use hooks to customize DefaultTrainer
4. **Custom data loading**: Define a custom mapper or augmentation pipeline

Sources:
- [docs/tutorials/datasets.md:19-50](docs/tutorials/datasets.md:19-50)
- [docs/tutorials/write-models.md:10-24](docs/tutorials/write-models.md:10-24)
- [docs/tutorials/training.md:6-22](docs/tutorials/training.md:6-22)

## Model Zoo

Detectron2 provides a large collection of pre-trained models for various computer vision tasks, available through the model zoo.

```mermaid
flowchart TD
    subgraph "Model Zoo"
        RCNN["Faster/Mask R-CNN"]
        RetinaNet["RetinaNet"]
        PanopticFPN["Panoptic FPN"]
        SemanticFPN["Semantic FPN"]
        
        subgraph "Backbones"
            ResNet50["ResNet-50"]
            ResNet101["ResNet-101"]
            ResNeXt["ResNeXt"]
        end
        
        RCNN --> ResNet50
        RCNN --> ResNet101
        RCNN --> ResNeXt
        
        RetinaNet --> ResNet50
        RetinaNet --> ResNet101
        
        PanopticFPN --> ResNet50
        PanopticFPN --> ResNet101
        
        SemanticFPN --> ResNet50
        SemanticFPN --> ResNet101
    end
```

Sources:
- [MODEL_ZOO.md:1-50](MODEL_ZOO.md:1-50)
- [setup.py:110-140](setup.py:110-140)

## Conclusion

Detectron2 is a comprehensive computer vision framework that provides state-of-the-art detection and segmentation algorithms. Its modular design allows for flexibility in research and production use cases, while its standardized interfaces make it accessible for both beginners and experts.

For more detailed information on specific components, refer to the other sections in this wiki.

---

