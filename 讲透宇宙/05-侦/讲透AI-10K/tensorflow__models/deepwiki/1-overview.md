<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/models · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/README_TEMPLATE.md](.github/README_TEMPLATE.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [community/README.md](community/README.md)
- [official/README.md](official/README.md)
- [research/README.md](research/README.md)

</details>



## Purpose and Scope

The TensorFlow Models repository is a collection of state-of-the-art model implementations built using TensorFlow's high-level APIs. It serves three primary functions: (1) providing production-ready, TensorFlow-maintained models in the `official/` directory, (2) hosting research implementations in the `research/` directory, and (3) curating external community contributions in the `community/` directory. The repository also includes `orbit/`, a standalone training loop library that integrates with `tf.distribute`.

For details on the core training framework shared across official models, see [Core Training Framework](#2). For domain-specific implementations, see [Natural Language Processing Models](#3), [Computer Vision Models](#4), and [Recommendation Systems](#5).

Sources: [README.md:9-26](), [official/README.md:5-16]()

## Repository Structure

The repository is organized into four top-level directories, each serving distinct purposes with separate maintenance responsibilities.

### Directory Organization

```mermaid
graph TB
    Root["tensorflow/models/"]
    
    Root --> Official["official/<br/>TF-maintained models"]
    Root --> Research["research/<br/>Research implementations"]
    Root --> Community["community/<br/>Curated external repos"]
    Root --> Orbit["orbit/<br/>Training loop library"]
    
    Official --> OfficialCore["core/<br/>Shared infrastructure"]
    Official --> Vision["vision/<br/>Image/Video models"]
    Official --> NLP["nlp/<br/>Language models"]
    Official --> Recommendation["recommendation/<br/>Ranking/CF models"]
    
    Research --> ObjectDetection["object_detection/<br/>Detection API"]
    Research --> Slim["slim/<br/>Image classification"]
    Research --> DeepLab["deeplab/<br/>Segmentation"]
    
    Orbit --> Controller["Controller"]
    Orbit --> StandardTrainer["StandardTrainer"]
    Orbit --> StandardEvaluator["StandardEvaluator"]
```

**Directory Ownership and Maintenance**

| Directory | Purpose | Maintainers | Source |
|-----------|---------|-------------|--------|
| `official/` | TensorFlow-maintained production models | @rachellj218 | [CODEOWNERS:2]() |
| `official/nlp/` | NLP models and transformers | @lehougoogle @rachellj218 | [CODEOWNERS:3]() |
| `official/vision/` | Vision models (detection, segmentation) | @yeqingli @arashwan @rachellj218 | [CODEOWNERS:5]() |
| `official/recommendation/ranking/` | Ranking models (DLRM, DCN v2) | @gagika | [CODEOWNERS:4]() |
| `research/object_detection/` | Object Detection API | @jch1 @tombstone @pkulzc | [CODEOWNERS:24]() |
| `research/slim/` | TF-Slim library | @sguada @marksandler2 | [CODEOWNERS:28]() |
| `community/` | External contributions | Individual maintainers | [community/README.md:1-7]() |
| `orbit/` | Training loop framework | TF Model Garden team | [README.md:26]() |

Sources: [CODEOWNERS:1-30](), [README.md:21-26](), [official/README.md:1-18](), [research/README.md:1-8](), [community/README.md:1-7]()

## Official Models Ecosystem

The `official/` directory contains models built on a shared infrastructure that provides common abstractions for data loading, training orchestration, and model configuration.

### Core Infrastructure and Model Domains

```mermaid
graph TB
    subgraph Infrastructure["Shared Infrastructure"]
        Core["official/core/<br/>Training framework"]
        BaseTask["BaseTask<br/>Task abstraction"]
        BaseTrainer["BaseTrainer<br/>Training loop"]
        InputReader["InputReader<br/>Data pipeline"]
        Config["ExperimentConfig<br/>Configuration system"]
        
        Core --> BaseTask
        Core --> BaseTrainer
        Core --> InputReader
        Core --> Config
    end
    
    subgraph Domains["Model Domains"]
        Vision["official/vision/"]
        NLP["official/nlp/"]
        Rec["official/recommendation/"]
    end
    
    BaseTask --> Vision
    BaseTask --> NLP
    BaseTask --> Rec
    
    subgraph VisionModels["Vision Models"]
        Vision --> ImageClass["Image Classification<br/>ResNet, EfficientNet, ViT"]
        Vision --> Detection["Object Detection<br/>RetinaNet, Mask R-CNN"]
        Vision --> Segmentation["Segmentation<br/>DeepLabV3+"]
    end
    
    subgraph NLPModels["NLP Models"]
        NLP --> Encoders["Encoders<br/>BERT, ALBERT, XLNet"]
        NLP --> Transformers["Transformer<br/>Seq2Seq models"]
        NLP --> Tasks["Tasks<br/>Classification, QA, Tagging"]
    end
    
    subgraph RecModels["Recommendation Models"]
        Rec --> NCF["NCF<br/>Collaborative Filtering"]
        Rec --> Ranking["Ranking<br/>DLRM, DCN v2"]
    end
```

**Model Catalog by Domain**

| Domain | Model | Paper | Implementation Path |
|--------|-------|-------|---------------------|
| **Vision - Classification** | ResNet | [Deep Residual Learning](https://arxiv.org/abs/1512.03385) | `official/vision/` |
| | EfficientNet | [Rethinking Model Scaling](https://arxiv.org/abs/1905.11946) | `official/vision/` |
| | Vision Transformer | [An Image is Worth 16x16 Words](https://arxiv.org/abs/2010.11929) | `official/vision/` |
| **Vision - Detection** | RetinaNet | [Focal Loss](https://arxiv.org/abs/1708.02002) | `official/vision/` |
| | Mask R-CNN | [Mask R-CNN](https://arxiv.org/abs/1703.06870) | `official/vision/` |
| **NLP - Encoders** | BERT | [Pre-training Transformers](https://arxiv.org/abs/1810.04805) | `official/nlp/` |
| | ALBERT | [A Lite BERT](https://arxiv.org/abs/1909.11942) | `official/nlp/` |
| | ELECTRA | [Discriminator Pre-training](https://arxiv.org/abs/2003.10555) | `official/nlp/tasks/electra_task.py` |
| **NLP - Translation** | Transformer | [Attention Is All You Need](https://arxiv.org/abs/1706.03762) | `official/nlp/` |
| **Recommendation** | NCF | [Neural Collaborative Filtering](https://arxiv.org/abs/1708.05031) | `official/recommendation/` |
| | DLRM | [Deep Learning Recommendation Model](https://arxiv.org/abs/1906.00091) | `official/recommendation/ranking/` |
| | DCN v2 | [Improved Deep & Cross Network](https://arxiv.org/abs/2008.13535) | `official/recommendation/ranking/` |

Sources: [official/README.md:42-108]()

### Research Models

The `research/` directory contains implementations maintained by individual researchers, with two major components being the Object Detection API and TF-Slim.

**Key Research Implementations**

| Component | Description | Maintainers |
|-----------|-------------|-------------|
| `research/object_detection/` | Framework for constructing, training, and deploying object detection models | @jch1 @tombstone @pkulzc |
| `research/slim/` | Lightweight API for image classification with Inception, ResNet, VGG, MobileNet, NASNet models | @sguada @marksandler2 |
| `research/deeplab/` | DeepLabv1-v3+ semantic segmentation models | @aquariusjay @yknzhu |
| `research/delf/` | DELF (DEep Local Features) for image retrieval | @andrefaraujo |

Sources: [research/README.md:22-41](), [CODEOWNERS:24-28]()

## Installation and Package Distribution

The repository is distributed via PyPI with three package variants targeting different use cases.

### Package Variants

```mermaid
graph LR
    Source["Source Repository<br/>github.com/tensorflow/models"]
    
    Source --> Stable["tf-models-official<br/>Stable release"]
    Source --> Nightly["tf-models-nightly<br/>Nightly build"]
    Source --> NoDeps["tf-models-no-deps<br/>Minimal dependencies"]
    
    Stable --> PyPI["PyPI Distribution"]
    Nightly --> PyPI
    NoDeps --> PyPI
    
    Stable --> TFStable["Requires tensorflow==X.Y.Z"]
    Nightly --> TFNightly["Requires tf-nightly"]
    NoDeps --> NoTF["No TF dependency<br/>User manages versions"]
```

**Installation Methods**

| Method | Command | Use Case | Dependencies |
|--------|---------|----------|--------------|
| Stable Release | `pip3 install tf-models-official==2.8.0` | Production deployments with fixed TF version | TensorFlow 2.8.0 |
| Nightly Build | `pip3 install tf-models-nightly` | Latest features from master branch | TensorFlow nightly |
| No Dependencies | `pip3 install tf-models-no-deps` | Custom TensorFlow version management | User-provided TensorFlow |
| From Source | `git clone` + `export PYTHONPATH` | Development and contributions | Manual installation via requirements.txt |

**NLP Package Requirements**: Models using the `nlp` package require `tensorflow-text` with matching version:
```shell
pip3 install tensorflow-text==2.8.0  # for stable
pip3 install tensorflow-text-nightly  # for nightly
```

Sources: [README.md:28-102](), [official/README.md:109-154]()

### Python Version Requirements

- **Minimum**: Python 3.7+
- **Recommended**: Python 3.7 (used in integration tests)
- **Not recommended**: Python 3.6 or earlier

Sources: [official/README.md:146-149]()

## Key Architectural Patterns

The official models follow consistent architectural patterns that promote code reuse and modularity.

### Task and Trainer Abstraction

All official models implement a `Task` interface that separates model definition from training orchestration:

```mermaid
graph TB
    ExperimentRunner["OrbitExperimentRunner<br/>Entry point"]
    
    ExperimentRunner --> Controller["orbit.Controller<br/>Training loop manager"]
    
    Controller --> Trainer["AbstractTrainer<br/>Interface"]
    Controller --> Evaluator["AbstractEvaluator<br/>Interface"]
    
    Trainer --> StandardTrainer["StandardTrainer<br/>Implementation"]
    Evaluator --> StandardEvaluator["StandardEvaluator<br/>Implementation"]
    
    StandardTrainer --> BaseTask["BaseTask<br/>Model + Loss + Metrics"]
    StandardEvaluator --> BaseTask
    
    BaseTask --> DomainTasks["Domain-specific Tasks"]
    
    DomainTasks --> SentencePred["SentencePredictionTask<br/>official/nlp/"]
    DomainTasks --> MaskedLM["MaskedLMTask<br/>official/nlp/"]
    DomainTasks --> DetectionTask["Detection Tasks<br/>official/vision/"]
    DomainTasks --> SegmentationTask["Segmentation Tasks<br/>official/vision/"]
```

**Key Components**:
- `BaseTask`: Abstract interface defining `build_model()`, `build_losses()`, `build_metrics()`, `train_step()`, `validation_step()`
- `BaseTrainer`: Orchestrates training using Task methods
- `orbit.Controller`: Manages checkpoint saving, evaluation intervals, and summary writing
- Domain tasks (e.g., `SentencePredictionTask`, `MaskedLMTask`) implement task-specific logic

Sources: [README.md:26](), Based on architectural diagrams provided

### Configuration System

Models use dataclass-based configuration with factory pattern registration:

```mermaid
graph TB
    ExpFactory["exp_factory<br/>Registry for experiments"]
    TaskFactory["task_factory<br/>Registry for tasks"]
    
    ExpFactory --> ExperimentConfig["ExperimentConfig<br/>Top-level configuration"]
    TaskFactory --> TaskConfig["TaskConfig<br/>Task parameters"]
    
    ExperimentConfig --> TaskConfig
    ExperimentConfig --> TrainerConfig["TrainerConfig<br/>Training parameters"]
    ExperimentConfig --> RuntimeConfig["RuntimeConfig<br/>Distribution strategy"]
    
    TaskConfig --> ModelConfig["ModelConfig<br/>Architecture parameters"]
    TaskConfig --> DataConfig["DataConfig<br/>Input pipeline"]
    
    ModelConfig --> EncoderConfig["EncoderConfig<br/>BERT/ALBERT/etc"]
    ModelConfig --> BackboneConfig["BackboneConfig<br/>ResNet/EfficientNet/etc"]
```

Configuration objects are Python dataclasses that enable type-safe parameter management and serialization.

Sources: Based on configuration system patterns described in architectural diagrams

### Data Input Pipeline

The `InputReader` abstraction provides a standardized interface for data loading:

```mermaid
graph LR
    RawData["Raw Data<br/>TFRecord, CSV, etc"]
    
    RawData --> InputReader["InputReader.read()<br/>official/core/"]
    
    InputReader --> TFDataset["tf.data.Dataset"]
    
    TFDataset --> Transform["transform_input_data()<br/>Preprocessing"]
    
    Transform --> Augmentation["Augmentation<br/>Domain-specific"]
    
    Augmentation --> Batching["Batching + Prefetch"]
    
    Batching --> Task["Task.train_step()"]
```

Each domain implements domain-specific preprocessing (e.g., `classifier_data_lib` for NLP, TFRecord decoders for vision).

Sources: Based on data pipeline patterns described in architectural diagrams

## Community and External Contributions

The `community/` directory curates external implementations with hardware-specific optimizations:

**Community Contributors**:
- **Intel**: Optimized inference (INT8, FP32) for ResNet, Inception, MobileNet, BERT
- **NVIDIA**: Multi-GPU training with Horovod, automatic mixed precision, XLA optimization for EfficientNet, BERT, ELECTRA, U-Net, Mask R-CNN

Sources: [community/README.md:9-56]()

## Contribution Guidelines

The repository follows a structured contribution process with designated code owners who must approve merges for their respective areas. Contributors should review the contribution guidelines and contact relevant code owners.

Sources: [README.md:108-112](), [CONTRIBUTING.md:1-10](), [CODEOWNERS:1-30]()

---

