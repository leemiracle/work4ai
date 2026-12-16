# Page: Overview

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

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/README_TEMPLATE.md](.github/README_TEMPLATE.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [community/README.md](community/README.md)
- [research/README.md](research/README.md)

</details>



The TensorFlow Models repository at https://github.com/tensorflow/models is organized into four top-level directories (`official/`, `research/`, `community/`, `orbit/`) with distinct maintenance models. This page documents the directory hierarchy, ownership structure defined in `CODEOWNERS`, and contribution guidelines.

## Root Directory Contents

The repository root contains organizational and distribution files:

| File/Directory | Purpose |
|----------------|---------|
| `README.md` | Repository overview and installation instructions |
| `CODEOWNERS` | GitHub code ownership assignments for pull request reviews |
| `CONTRIBUTING.md` | Contribution guidelines and process |
| `LICENSE` | Apache License 2.0 |
| `setup.py` | Python package configuration for PyPI distribution |
| `official/` | Production-ready TensorFlow 2 models |
| `research/` | Research model implementations |
| `community/` | Curated external repository list |
| `orbit/` | Custom training loop library |

Sources: [README.md:1-131](), [CODEOWNERS:1-30](), [CONTRIBUTING.md:1-11]()

## Top-Level Directory Organization

**Directory Organization with Key Files**

```mermaid
graph TB
    root["Repository Root"]
    
    root --> README["README.md"]
    root --> CODEOWNERS["CODEOWNERS"]
    root --> setup["setup.py"]
    root --> official["official/"]
    root --> research["research/"]
    root --> community["community/"]
    root --> orbit["orbit/"]
    
    official --> official_readme["official/README.md"]
    official --> official_req["official/requirements.txt"]
    official --> official_nlp["official/nlp/"]
    official --> official_vision["official/vision/"]
    official --> official_rec["official/recommendation/"]
    official --> official_core["official/core/"]
    
    research --> research_readme["research/README.md"]
    research --> obj_det["research/object_detection/"]
    research --> slim_dir["research/slim/"]
    research --> deeplab_dir["research/deeplab/"]
    research --> audioset_dir["research/audioset/"]
    
    community --> community_readme["community/README.md"]
    
    orbit --> orbit_controller["orbit/controller.py"]
    orbit --> orbit_runner["orbit/standard_runner.py"]
```

Sources: [README.md:21-26]()

### official/

Production-ready TensorFlow 2 model implementations maintained by the TensorFlow team. Uses high-level APIs (`tf.keras`, `tf.data`) with optimization for performance and readability.

**Subdirectory Structure:**

| Path | Contents | Key Files |
|------|----------|-----------|
| `official/core/` | Shared training infrastructure | `base_task.py`, `base_trainer.py`, `input_reader.py`, `train_lib.py` |
| `official/nlp/` | Natural language processing | `bert/`, `transformer/`, `xlnet/`, task implementations |
| `official/vision/` | Computer vision | `image_classification/`, `detection/`, `segmentation/` |
| `official/recommendation/` | Recommendation systems | `ncf/`, `ranking/` |
| `official/requirements.txt` | Python dependencies | TensorFlow, NumPy, etc. |

**Distribution:** Code in `official/` is packaged as `tf-models-official` (stable) and `tf-models-nightly` on PyPI.

Sources: [README.md:23](), [CODEOWNERS:2-5]()

### research/

Research model implementations maintained by individual researchers. Contains both TensorFlow 1 and 2 code with experimental architectures.

**Major Research Projects:**

| Path | Description | Maintainers |
|------|-------------|-------------|
| `research/object_detection/` | Object Detection API with meta-architectures (CenterNet, Faster R-CNN, SSD) | `@jch1`, `@tombstone`, `@pkulzc` |
| `research/slim/` | TensorFlow-Slim image classification library | `@sguada`, `@marksandler2` |
| `research/deeplab/` | Semantic segmentation (DeepLabv1-v3+) | `@aquariusjay`, `@yknzhu` |
| `research/audioset/` | Audio classification | `@plakal`, `@dpwe` |
| `research/delf/` | Deep local features for retrieval | `@andrefaraujo` |
| `research/lstm_object_detection/` | Mobile video object detection | `@yinxiaoli`, `@yongzhe2160` |

Each subdirectory contains its own `README.md` with specific documentation.

Sources: [research/README.md:1-80](), [CODEOWNERS:11-28]()

### community/

A curated list in `community/README.md` linking to external repositories with TensorFlow 2 models. Does not contain code implementations.

**Organization:** Models are categorized by domain (Computer Vision, NLP, Recommendation Systems) with links to external repositories maintained by Intel, NVIDIA, and other organizations.

**Example External Repositories:**
- Intel AI optimized models (Inception, ResNet, BERT)
- NVIDIA DeepLearning examples (EfficientNet, Mask R-CNN, BERT)
- Wide & Deep, DLRM implementations

Contributing organizations maintain their own repositories.

Sources: [README.md:25](), [community/README.md:1-61]()

### orbit/

Standalone training loop library for custom TensorFlow 2.x training. Provides `Controller`, `StandardTrainer`, and `StandardEvaluator` classes.

**Key Components:**
- `orbit.Controller` - Manages training/evaluation loop with checkpointing
- `orbit.StandardTrainer` - Implements `AbstractTrainer` interface
- `orbit.StandardEvaluator` - Implements `AbstractEvaluator` interface
- Integration with `tf.distribute` for multi-device training

Used as foundation by `official/core/` training infrastructure.

Sources: [README.md:26]()

## Code Ownership Structure

Code ownership is defined in the `CODEOWNERS` file at the repository root. GitHub automatically requests reviews from code owners on pull requests affecting their paths.

**CODEOWNERS Mapping to GitHub Users**

```mermaid
graph TB
    root_owner["* → @tensorflow/tf-model-garden-team"]
    
    official_owner["/official/ → @rachellj218"]
    nlp_owner["/official/nlp/ → @lehougoogle @rachellj218"]
    vision_owner["/official/vision/ → @yeqingli @arashwan @rachellj218"]
    rec_owner["/official/recommendation/ranking/ → @gagika"]
    
    obj_det_owner["/research/object_detection/ → @jch1 @tombstone @pkulzc"]
    slim_owner["/research/slim/ → @sguada @marksandler2"]
    deeplab_owner["/research/deeplab/ → @aquariusjay @yknzhu"]
    audioset_owner["/research/audioset/ → @plakal @dpwe"]
    delf_owner["/research/delf/ → @andrefaraujo"]
    
    root_owner --> official_owner
    official_owner --> nlp_owner
    official_owner --> vision_owner
    official_owner --> rec_owner
    
    root_owner --> obj_det_owner
    root_owner --> slim_owner
    root_owner --> deeplab_owner
    root_owner --> audioset_owner
    root_owner --> delf_owner
```

**Ownership Table:**

| Path Pattern | GitHub Users | Scope |
|--------------|--------------|-------|
| `*` | `@tensorflow/tf-model-garden-team` | Default fallback |
| `/official/` | `@rachellj218` | All official models |
| `/official/nlp/` | `@lehougoogle` `@rachellj218` | NLP implementations |
| `/official/vision/` | `@yeqingli` `@arashwan` `@rachellj218` | Vision models |
| `/official/recommendation/ranking/` | `@gagika` | Ranking models (DLRM, DCN v2) |
| `/research/object_detection/` | `@jch1` `@tombstone` `@pkulzc` | Object Detection API |
| `/research/slim/` | `@sguada` `@marksandler2` | TF-Slim library |
| `/research/deeplab/` | `@aquariusjay` `@yknzhu` | Semantic segmentation |

**Pull Request Process:** Only listed code owners can merge PRs affecting their directories. Contributors should tag appropriate owners for review.

Sources: [CODEOWNERS:1-30](), [CONTRIBUTING.md:9-10]()

## Directory Dependencies and Package Distribution

**Code Dependencies Between Directories**

```mermaid
graph TB
    tensorflow["tensorflow (pip dependency)"]
    orbit_lib["orbit/"]
    official_core["official/core/"]
    official_models["official/nlp/, official/vision/, official/recommendation/"]
    research_models["research/object_detection/, research/slim/, etc."]
    
    tensorflow --> orbit_lib
    tensorflow --> official_core
    tensorflow --> research_models
    
    orbit_lib --> official_core
    official_core --> official_models
    
    official_models --> pypi_stable["tf-models-official (PyPI)"]
    official_models --> pypi_nightly["tf-models-nightly (PyPI)"]
    
    official_models --> setup_py["setup.py"]
    setup_py --> pypi_stable
    setup_py --> pypi_nightly
```

**Dependency Characteristics:**

| Directory | Depends On | Packaged in PyPI | Installation Method |
|-----------|------------|------------------|---------------------|
| `orbit/` | `tensorflow` | No (included in `tf-models-official`) | Part of official package |
| `official/core/` | `orbit/`, `tensorflow` | Yes | `pip install tf-models-official` |
| `official/nlp/` | `official/core/`, `tensorflow-text` | Yes | `pip install tf-models-official` |
| `official/vision/` | `official/core/` | Yes | `pip install tf-models-official` |
| `research/` | `tensorflow` (varies) | No | Clone repository, manual setup |
| `community/` | N/A (external links) | No | External repositories |

**Package Distribution:** The `setup.py` file configures PyPI distribution for `official/` directory only. Research models require repository cloning.

Sources: [README.md:30-101]()

## Installation Methods

The repository provides three installation methods with different directory access patterns.

**Method 1: PyPI Stable Package**

```shell
pip3 install tf-models-official
```

Installs: `official/` directory models and `orbit/` library. Does not include `research/` or `community/`.

**Method 2: PyPI Nightly Package**

```shell
pip3 install tf-models-nightly
```

Installs: Latest `official/` directory from master branch. Updated daily.

**Method 3: Source Clone**

```shell
git clone https://github.com/tensorflow/models.git
export PYTHONPATH=$PYTHONPATH:/path/to/models
pip3 install --user -r models/official/requirements.txt
```

Provides access to all directories: `official/`, `research/`, `community/`, `orbit/`. Required for research models.

**Additional NLP Dependencies:**

```shell
pip3 install tensorflow-text-nightly
```

Required for NLP tasks using `tensorflow-text` tokenizers.

Sources: [README.md:32-101]()

## Quality Assurance and Testing Structure

Each directory maintains different quality assurance standards aligned with their maintenance models and target use cases.

**Quality Standards by Directory:**

- **Official**: Comprehensive testing, continuous integration, determinism verification, performance benchmarking
- **Research**: Variable testing standards, researcher-dependent quality assurance
- **Community**: External repository owners responsible for their own QA
- **Orbit**: Library-level testing as foundational infrastructure

The repository structure reflects a clear separation of concerns between production-ready implementations (`official/`), experimental research (`research/`), external community contributions (`community/`), and shared infrastructure (`orbit/`).

Sources: [README.md:104-113](), [CONTRIBUTING.md:1-11]()

---

# Page: Installation and Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/README_TEMPLATE.md](.github/README_TEMPLATE.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [community/README.md](community/README.md)
- [official/nightly_requirements.txt](official/nightly_requirements.txt)
- [official/pip_package/setup.py](official/pip_package/setup.py)
- [official/recommendation/ranking/README.md](official/recommendation/ranking/README.md)
- [official/recommendation/ranking/__init__.py](official/recommendation/ranking/__init__.py)
- [official/recommendation/ranking/common.py](official/recommendation/ranking/common.py)
- [official/recommendation/ranking/configs/config_test.py](official/recommendation/ranking/configs/config_test.py)
- [official/recommendation/ranking/configs/yaml/dcn_v2_criteo_tpu.yaml](official/recommendation/ranking/configs/yaml/dcn_v2_criteo_tpu.yaml)
- [official/recommendation/ranking/configs/yaml/dlrm_criteo_tpu.yaml](official/recommendation/ranking/configs/yaml/dlrm_criteo_tpu.yaml)
- [official/recommendation/ranking/preprocessing/README.md](official/recommendation/ranking/preprocessing/README.md)
- [official/recommendation/ranking/preprocessing/criteo_preprocess.py](official/recommendation/ranking/preprocessing/criteo_preprocess.py)
- [official/recommendation/ranking/preprocessing/setup.py](official/recommendation/ranking/preprocessing/setup.py)
- [official/recommendation/ranking/preprocessing/shard_rebalancer.py](official/recommendation/ranking/preprocessing/shard_rebalancer.py)
- [official/requirements.txt](official/requirements.txt)
- [official/utils/testing/scripts/presubmit.sh](official/utils/testing/scripts/presubmit.sh)
- [research/README.md](research/README.md)

</details>



This document covers the package distribution system for TensorFlow Model Garden, including the PyPI packages, version management, dependency handling, and installation methods. The Model Garden distributes its models and utilities through multiple PyPI packages to support different use cases and TensorFlow versions.

For information about the overall repository structure, see [Repository Structure](#1.1).

## Package Variants

The TensorFlow Model Garden distributes three main PyPI packages, each serving different installation scenarios and dependency requirements.

### Package Architecture

```mermaid
graph TB
    subgraph "PyPI Distribution"
        TFModelsOfficial["tf-models-official"]
        TFModelsNightly["tf-models-nightly"]
        TFModelsNoDeps["tf-models-no-deps"]
    end
    
    subgraph "Source Code"
        SetupScript["setup.py"]
        Requirements["requirements.txt"]
        NightlyReqs["nightly_requirements.txt"]
        OfficialCode["official/ codebase"]
    end
    
    subgraph "Dependencies"
        TensorFlow["tensorflow"]
        TensorFlowText["tensorflow-text"]
        TFNightly["tf-nightly"]
        TFTextNightly["tensorflow-text-nightly"]
        CoreDeps["Core Dependencies"]
    end
    
    SetupScript --> TFModelsOfficial
    SetupScript --> TFModelsNightly
    SetupScript --> TFModelsNoDeps
    
    Requirements --> TFModelsOfficial
    NightlyReqs --> TFModelsNightly
    
    OfficialCode --> TFModelsOfficial
    OfficialCode --> TFModelsNightly
    OfficialCode --> TFModelsNoDeps
    
    TFModelsOfficial --> TensorFlow
    TFModelsOfficial --> TensorFlowText
    TFModelsOfficial --> CoreDeps
    
    TFModelsNightly --> TFNightly
    TFModelsNightly --> TFTextNightly
    TFModelsNightly --> CoreDeps
    
    TFModelsNoDeps --> CoreDeps
```

**Sources**: [official/pip_package/setup.py:1-101](), [official/README.md:156-163]()

### Stable Package: tf-models-official

The `tf-models-official` package provides stable, tested releases that align with specific TensorFlow versions. This package includes all dependencies required for running the models.

| Property | Value |
|----------|-------|
| Package Name | `tf-models-official` |
| Version Format | Matches TensorFlow releases (e.g., `2.19.0`) |
| TensorFlow Dependency | Pinned to specific version |
| Update Frequency | Follows TensorFlow release cycle |
| Stability | High - thoroughly tested |

**Sources**: [official/pip_package/setup.py:26](), [official/pip_package/setup.py:70-73]()

### Nightly Package: tf-models-nightly

The `tf-models-nightly` package provides daily builds with the latest changes from the master branch, using nightly TensorFlow builds.

| Property | Value |
|----------|-------|
| Package Name | `tf-models-nightly` |
| Version Format | `X.Y.Z.devYYYYMMDD` format |
| TensorFlow Dependency | `tf-nightly` |
| Update Frequency | Daily |
| Stability | Lower - latest changes |

**Sources**: [official/pip_package/setup.py:62-69](), [official/nightly_requirements.txt:1-32]()

### No-Dependencies Package: tf-models-no-deps

The `tf-models-no-deps` package excludes TensorFlow and TensorFlow Text from the dependency list, allowing users to manage these dependencies independently.

**Sources**: [official/README.md:161-162]()

## Version Management System

```mermaid
graph LR
    subgraph "Version Generation"
        BaseVersion["version = '2.19.0'"]
        TFVersion["tf_version = '2.19.0'"]
        
        StableLogic["Stable Build Logic"]
        NightlyLogic["Nightly Build Logic"]
        
        BaseVersion --> StableLogic
        BaseVersion --> NightlyLogic
        
        StableLogic --> StableOutput["2.19.0"]
        NightlyLogic --> DateAppend["version += '.dev' + YYYYMMDD"]
        DateAppend --> NightlyOutput["2.20.0.dev20241215"]
    end
    
    subgraph "Dependency Matching"
        StableOutput --> StableTF["tensorflow~=2.19.0"]
        StableOutput --> StableTFText["tensorflow-text~=2.19.0"]
        
        NightlyOutput --> NightlyTF["tf-nightly"]
        NightlyOutput --> NightlyTFText["tensorflow-text-nightly"]
    end
```

The version management system ensures compatibility between the model library and TensorFlow versions. For stable releases, version numbers directly correspond to TensorFlow releases. For nightly builds, the version is incremented and appended with a development suffix and date.

**Sources**: [official/pip_package/setup.py:23-24](), [official/pip_package/setup.py:64-67]()

## Dependency Management

### Core Dependencies

The package includes dependencies organized by functional area:

```mermaid
graph TB
    subgraph "Core Python Libraries"
        Six["six"]
        NumPy["numpy>=1.20"]
        SciPy["scipy>=0.19.1"]
        Pandas["pandas>=0.22.0"]
    end
    
    subgraph "TensorFlow Ecosystem"
        TFHub["tensorflow-hub>=0.6.0"]
        TFModelOpt["tensorflow-model-optimization>=0.4.1"]
        TFDatasets["tensorflow-datasets"]
        TFKeras["tf-keras>=2.16.0"]
        TFSlim["tf_slim>=1.1.0"]
    end
    
    subgraph "Computer Vision"
        OpenCV["opencv-python-headless"]
        Pillow["Pillow"]
        PyCocoTools["pycocotools"]
    end
    
    subgraph "Natural Language Processing"
        SeqEval["seqeval"]
        SentencePiece["sentencepiece"]
        SacreBleu["sacrebleu"]
    end
    
    subgraph "Configuration & Utilities"
        GinConfig["gin-config"]
        PyYAML["pyyaml>=6.0.0"]
        Matplotlib["matplotlib"]
        Cython["Cython"]
    end
    
    subgraph "Cloud & APIs"
        GoogleAPI["google-api-python-client>=1.6.7"]
        Kaggle["kaggle>=1.3.9"]
        OAuth2["oauth2client"]
    end
```

**Sources**: [official/requirements.txt:1-30](), [official/nightly_requirements.txt:1-32]()

### Requirements File Processing

The `_get_requirements()` function in the setup script parses requirement files and handles different package types:

```mermaid
graph TD
    RequirementsFile["requirements.txt / nightly_requirements.txt"]
    ParseFunction["_get_requirements(is_nightly)"]
    
    RequirementsFile --> ParseFunction
    
    ParseFunction --> SkipEmpty["Skip empty lines and comments"]
    ParseFunction --> HandleEditable["Handle -e packages as dependency_links"]
    ParseFunction --> RegularDeps["Regular packages as install_requires"]
    
    SkipEmpty --> OutputLists
    HandleEditable --> OutputLists
    RegularDeps --> OutputLists
    
    OutputLists["install_requires, dependency_links"]
```

**Sources**: [official/pip_package/setup.py:41-60]()

## Installation Methods

### Standard Installation

Users can install the stable version using pip:

```bash
pip3 install tf-models-official==2.8.0
pip3 install tensorflow-text==2.8.0  # when using NLP packages
```

### Nightly Installation

For the latest features and bug fixes:

```bash
pip3 install tf-models-nightly
pip3 install tensorflow-text-nightly  # when using NLP packages
```

### Development Installation

For development work, users can install from source:

```bash
git clone https://github.com/tensorflow/models.git
export PYTHONPATH=$PYTHONPATH:$(pwd)/models
```

**Sources**: [official/README.md:117-131](), [official/README.md:133-137]()

## Build and Distribution Process

### Package Building Configuration

```mermaid
graph TD
    subgraph "Build Configuration"
        ProjectName["project_name determination"]
        VersionCalc["Version calculation"]
        DepsResolution["Dependencies resolution"]
    end
    
    subgraph "Package Assembly"
        FindPackages["find_packages() excluding research*, tests"]
        ExcludeTests["exclude_package_data: *_test.py"]
        SetupCall["setup() function call"]
    end
    
    subgraph "Output Packages"
        WheelFile["Built wheel file"]
        PyPIUpload["PyPI distribution"]
    end
    
    ProjectName --> VersionCalc
    VersionCalc --> DepsResolution
    DepsResolution --> FindPackages
    
    FindPackages --> ExcludeTests
    ExcludeTests --> SetupCall
    
    SetupCall --> WheelFile
    WheelFile --> PyPIUpload
```

The build process uses setuptools to create distributable packages. Key exclusions include research models, test files, and specific directories that are not part of the stable API.

**Sources**: [official/pip_package/setup.py:87-96](), [official/pip_package/setup.py:78-100]()

### Package Exclusions

The setup configuration excludes several directories and file types from the distributed packages:

| Exclusion Pattern | Reason |
|------------------|--------|
| `research*` | Research models are not part of stable API |
| `official.pip_package*` | Build infrastructure not needed in package |
| `official.benchmark*` | Benchmarking code not for end users |
| `official.colab*` | Colab-specific code |
| `*_test.py` | Test files not needed in distribution |
| `official.recommendation.ranking.data.preprocessing*` | Large preprocessing code excluded |

**Sources**: [official/pip_package/setup.py:87-96]()

---

# Page: Core Training Framework

# Core Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/core/base_task.py](official/core/base_task.py)
- [official/core/base_trainer.py](official/core/base_trainer.py)
- [official/core/base_trainer_test.py](official/core/base_trainer_test.py)
- [official/core/config_definitions.py](official/core/config_definitions.py)
- [official/core/exp_factory.py](official/core/exp_factory.py)
- [official/core/input_reader.py](official/core/input_reader.py)
- [official/core/registry.py](official/core/registry.py)
- [official/core/registry_test.py](official/core/registry_test.py)
- [official/core/task_factory.py](official/core/task_factory.py)
- [official/core/train_lib.py](official/core/train_lib.py)
- [official/core/train_lib_test.py](official/core/train_lib_test.py)
- [official/core/train_utils.py](official/core/train_utils.py)
- [official/core/train_utils_test.py](official/core/train_utils_test.py)
- [official/modeling/hyperparams/base_config.py](official/modeling/hyperparams/base_config.py)
- [official/modeling/hyperparams/base_config_test.py](official/modeling/hyperparams/base_config_test.py)
- [official/projects/basnet/configs/basnet.py](official/projects/basnet/configs/basnet.py)
- [official/projects/deepmac_maskrcnn/configs/deep_mask_head_rcnn.py](official/projects/deepmac_maskrcnn/configs/deep_mask_head_rcnn.py)
- [official/projects/labse/config_labse.py](official/projects/labse/config_labse.py)
- [official/utils/testing/mock_task.py](official/utils/testing/mock_task.py)
- [official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml](official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml)
- [official/vision/dataloaders/input_reader.py](official/vision/dataloaders/input_reader.py)

</details>



The Core Training Framework provides the foundational training infrastructure used across all official models in the TensorFlow Model Garden. It defines standardized abstractions for tasks, trainers, data pipelines, and configuration management that enable consistent experiment setup and execution across NLP, computer vision, and recommendation domains.

The framework consists of four main subsystems documented in the following sections:
- **Task and Trainer Architecture** (page 2.1): The `Task` and `Trainer` abstractions that define model building, training steps, and evaluation procedures
- **Data Input Pipeline** (page 2.2): The `InputReader` class and data loading infrastructure
- **Orbit Training Library** (page 2.3): Integration with the Orbit training loop framework
- **Configuration System** (page 2.4): The hierarchical configuration framework for experiment definition

## Architecture Overview

The Core Training Framework consists of five primary components that work together to enable distributed model training:

**High-Level Component Architecture**

```mermaid
graph TB
    subgraph "Experiment Orchestration"
        OrbitExperimentRunner["OrbitExperimentRunner<br/>(train_lib.py)"]
        OrbitController["orbit.Controller"]
    end
    
    subgraph "Training Execution"
        Trainer["Trainer<br/>(base_trainer.py)"]
        Task["Task<br/>(base_task.py)"]
    end
    
    subgraph "Model & Data"
        Model["tf_keras.Model"]
        InputReader["InputReader<br/>(input_reader.py)"]
        Dataset["tf.data.Dataset"]
    end
    
    subgraph "Configuration"
        ExperimentConfig["ExperimentConfig"]
        TaskConfig["TaskConfig"]
        TrainerConfig["TrainerConfig"]
        DataConfig["DataConfig"]
    end
    
    ExperimentConfig --> TaskConfig
    ExperimentConfig --> TrainerConfig
    TaskConfig --> DataConfig
    
    OrbitExperimentRunner --> OrbitController
    OrbitExperimentRunner --> Trainer
    OrbitExperimentRunner --> ExperimentConfig
    
    OrbitController --> Trainer
    Trainer --> Task
    
    Task --> Model
    Task --> InputReader
    InputReader --> Dataset
    InputReader --> DataConfig
    
    Dataset --> Trainer
```

Sources: [official/core/train_lib.py:34-305](), [official/core/base_trainer.py:137-499](), [official/core/base_task.py:34-361](), [official/core/input_reader.py:214-600]()

## Core Components

### Task Abstraction

The `Task` class [official/core/base_task.py:34-361]() defines the interface for model training and evaluation. Each domain-specific task (NLP, vision, recommendation) implements this base class to provide:

- `build_inputs()`: Creates tf.data.Dataset for training/validation
- `build_model()`: Constructs the model architecture
- `build_losses()`: Computes total loss from model outputs
- `train_step()` / `validation_step()`: Defines forward/backward pass logic
- `build_metrics()`: Specifies metrics for tracking

See **Task and Trainer Architecture** (page 2.1) for detailed information on the task interface and training procedures.

Sources: [official/core/base_task.py:34-361]()

### Trainer

The `Trainer` class [official/core/base_trainer.py:137-499]() manages the training loop execution and integrates with the Orbit library. It handles:

- Distributed training across multiple devices/workers
- Checkpoint management and model state persistence  
- Metrics aggregation and logging
- Exponential moving average (EMA) of model weights
- Mixed precision training support

The trainer delegates the actual training logic to the task while managing infrastructure concerns.

See **Task and Trainer Architecture** (page 2.1) for implementation details.

Sources: [official/core/base_trainer.py:137-499]()

### Data Input Pipeline

The `InputReader` class [official/core/input_reader.py:214-600]() provides a unified interface for constructing tf.data pipelines from various sources:

- File-based inputs (TFRecord, CSV, etc.)
- TensorFlow Datasets (TFDS)
- tf.data service for distributed data loading
- Custom data mixing and sampling strategies

The input reader handles file matching, sharding, decoding, parsing, batching, and prefetching based on `DataConfig` settings.

See **Data Input Pipeline** (page 2.2) for the complete data loading infrastructure.

Sources: [official/core/input_reader.py:214-600]()

### Configuration System

The configuration system uses dataclass-based hierarchical configs built on `base_config.Config` [official/modeling/hyperparams/base_config.py:71-359](). The top-level `ExperimentConfig` [official/core/config_definitions.py:308-313]() contains:

- `TaskConfig`: Model architecture, data paths, losses, task parameters
- `TrainerConfig`: Training steps, validation intervals, optimization settings
- `RuntimeConfig`: Distribution strategy, mixed precision, hardware settings

Configurations can be defined in Python, loaded from YAML files, and overridden via command-line parameters.

See **Configuration System** (page 2.4) for the configuration framework details.

Sources: [official/core/config_definitions.py:27-313](), [official/modeling/hyperparams/base_config.py:71-359]()

### Orbit Integration  

The framework integrates with the Orbit training library through the `OrbitExperimentRunner` [official/core/train_lib.py:34-305]() and `orbit.Controller`. Orbit provides:

- Standardized training/evaluation loop execution
- Checkpoint management and recovery
- Summary writing and metrics tracking
- Support for custom training actions

The `Trainer` class implements Orbit's `StandardTrainer` and `StandardEvaluator` interfaces to enable this integration.

See **Orbit Training Library** (page 2.3) for Orbit integration details.

Sources: [official/core/train_lib.py:34-305]()

## Training Workflow

The typical training workflow involves several stages from configuration to model checkpointing:

**Experiment Execution Flow**

```mermaid
graph TB
    subgraph "1. Configuration"
        ParseConfig["parse_configuration()<br/>(train_utils.py)"]
        ExpConfig["ExperimentConfig"]
    end
    
    subgraph "2. Setup"
        CreateTask["task_factory.get_task()"]
        Task["Task instance"]
        CreateTrainer["train_utils.create_trainer()"]
        Trainer["Trainer instance"]
    end
    
    subgraph "3. Orchestration"
        CreateRunner["OrbitExperimentRunner()"]
        BuildController["_build_controller()"]
        Controller["orbit.Controller"]
    end
    
    subgraph "4. Execution"
        TrainLoop["controller.train()"]
        EvalLoop["controller.evaluate()"]
        TrainSteps["Trainer.train_step()"]
        EvalSteps["Trainer.eval_step()"]
    end
    
    subgraph "5. Persistence"
        Checkpoints["CheckpointManager.save()"]
        BestExport["BestCheckpointExporter"]
        Summaries["SummaryWriter"]
    end
    
    ParseConfig --> ExpConfig
    ExpConfig --> CreateTask
    CreateTask --> Task
    Task --> CreateTrainer
    CreateTrainer --> Trainer
    
    Trainer --> CreateRunner
    CreateRunner --> BuildController
    BuildController --> Controller
    
    Controller --> TrainLoop
    Controller --> EvalLoop
    TrainLoop --> TrainSteps
    EvalLoop --> EvalSteps
    
    TrainLoop --> Checkpoints
    EvalLoop --> BestExport
    TrainSteps --> Summaries
    EvalSteps --> Summaries
```

Sources: [official/core/train_lib.py:307-371](), [official/core/train_utils.py:266-284](), [official/core/base_trainer.py:383-499]()

### Execution Modes

The `OrbitExperimentRunner.run()` method [official/core/train_lib.py:253-304]() supports multiple execution modes:

| Mode | Description | Controller Method |
|------|-------------|------------------|
| `train` | Training only, no evaluation | `controller.train(steps)` |
| `eval` | Evaluation only on existing checkpoint | `controller.evaluate(steps)` |
| `train_and_eval` | Interleaved training and validation | `controller.train_and_evaluate()` |
| `continuous_eval` | Continuous evaluation of new checkpoints | `controller.evaluate_continuously()` |
| `train_and_post_eval` | Training followed by final evaluation | `controller.train()` + `controller.evaluate()` |

### Checkpoint Management

Checkpoints are managed through two mechanisms:

1. **Regular Checkpoints**: `tf.train.CheckpointManager` [official/core/train_lib.py:182-191]() saves periodic checkpoints based on `checkpoint_interval`
2. **Best Checkpoints**: `BestCheckpointExporter` [official/core/train_utils.py:133-242]() tracks the best model based on validation metrics and exports it separately

Sources: [official/core/train_lib.py:162-252](), [official/core/train_utils.py:113-242]()

## Task and Model Registration

The framework provides registration patterns for experiments and tasks to enable command-line experiment selection and automatic task instantiation.

### Experiment Registration

Experiments are registered through the factory system using the `@exp_factory.register_config_factory()` decorator [official/core/exp_factory.py:24-32]():

```python
@exp_factory.register_config_factory('my_experiment')
def my_experiment() -> cfg.ExperimentConfig:
    return cfg.ExperimentConfig(
        task=MyTaskConfig(),
        trainer=cfg.TrainerConfig()
    )
```

This enables experiments to be specified via command-line: `--experiment=my_experiment`

### Task Registration

Tasks are bound to their configuration classes using the `@base_config.bind()` decorator [official/core/task_factory.py:23-55]():

```python
@dataclasses.dataclass
class MyTaskConfig(cfg.TaskConfig):
    # Task-specific fields
    pass

@base_config.bind(MyTaskConfig)
class MyTask(base_task.Task):
    # Task implementation
    pass
```

The task factory [official/core/task_factory.py:58-70]() uses this binding to automatically instantiate the correct task class from a config instance.

Sources: [official/core/exp_factory.py:24-32](), [official/core/task_factory.py:23-70](), [official/projects/basnet/configs/basnet.py:80-90]()

## Usage Example

A typical training script follows this pattern:

**Configuration and Parsing**

```python
# Parse configuration from command-line flags
params = train_utils.parse_configuration(FLAGS)

# Or build configuration programmatically
params = exp_factory.get_exp_config('my_experiment')
params.override({'task.train_data.input_path': 'gs://...'})
```

**Task and Training Setup**

```python
# Create distribution strategy
strategy = tf.distribute.MirroredStrategy()

with strategy.scope():
    # Instantiate task from configuration
    task = task_factory.get_task(params.task, logging_dir=model_dir)
    
    # Run experiment
    model, eval_logs = train_lib.run_experiment(
        distribution_strategy=strategy,
        task=task,
        mode='train_and_eval',
        params=params,
        model_dir=model_dir
    )
```

The `run_experiment()` function [official/core/train_lib.py:307-371]() creates the `OrbitExperimentRunner` and executes the specified training mode.

Sources: [official/core/train_lib.py:307-371](), [official/core/train_utils.py:377-391](), [official/core/task_factory.py:58-63]()

## Configuration Management

Configurations support multiple override mechanisms:

**YAML Configuration Files**

```yaml
# config.yaml
task:
  model:
    num_layers: 12
  train_data:
    global_batch_size: 256
trainer:
  train_steps: 100000
```

**Command-Line Overrides**

```bash
python train.py \
  --experiment=my_experiment \
  --config_file=config.yaml \
  --params_override="task.train_data.input_path=gs://my-data,trainer.train_steps=50000"
```

The `ExperimentParser` [official/core/train_utils.py:300-375]() handles the configuration parsing and override precedence.

Sources: [official/core/train_utils.py:300-391]()

## Integration Patterns

The core framework provides several integration patterns that enable domain-specific customization while maintaining consistency across the codebase.

| Pattern | Purpose | Implementation | Examples |
|---------|---------|----------------|----------|
| Configuration Factory | Register experiment configs | `@exp_factory.register_config_factory()` | [official/projects/basnet/configs/basnet.py:80-90]() |
| Task Registration | Bind tasks to config classes | `@base_config.bind(ConfigClass)` | [official/utils/testing/mock_task.py:45-46]() |
| Custom Input Readers | Domain-specific data processing | Inherit from `InputReader` | [official/vision/dataloaders/input_reader.py:124-252]() |
| Trainer Customization | Override training behavior | Subclass `Trainer` or use `trainer_cls` parameter | [official/core/train_utils.py:272]() |

**Configuration Extension Pattern**

Domain-specific configurations extend the base configuration classes:

```python
@dataclasses.dataclass
class CustomDataConfig(cfg.DataConfig):
    custom_field: int = 42
    
@dataclasses.dataclass  
class CustomTaskConfig(cfg.TaskConfig):
    train_data: CustomDataConfig = dataclasses.field(default_factory=CustomDataConfig)
```

**Experiment Registration Pattern**

Experiments are registered through the factory system:

```python
@exp_factory.register_config_factory('custom_experiment')
def custom_experiment() -> cfg.ExperimentConfig:
    return cfg.ExperimentConfig(
        task=CustomTaskConfig(),
        trainer=cfg.TrainerConfig()
    )
```

This enables command-line experiment selection via `--experiment=custom_experiment`.

Sources: [official/core/exp_factory.py:24-32](), [official/core/task_factory.py:23-70](), [official/projects/basnet/configs/basnet.py:80-161]()

---

# Page: Task and Trainer Architecture

# Task and Trainer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/core/base_task.py](official/core/base_task.py)
- [official/core/base_trainer.py](official/core/base_trainer.py)
- [official/core/base_trainer_test.py](official/core/base_trainer_test.py)
- [official/core/config_definitions.py](official/core/config_definitions.py)
- [official/core/exp_factory.py](official/core/exp_factory.py)
- [official/core/input_reader.py](official/core/input_reader.py)
- [official/core/registry.py](official/core/registry.py)
- [official/core/registry_test.py](official/core/registry_test.py)
- [official/core/task_factory.py](official/core/task_factory.py)
- [official/core/train_lib.py](official/core/train_lib.py)
- [official/core/train_lib_test.py](official/core/train_lib_test.py)
- [official/core/train_utils.py](official/core/train_utils.py)
- [official/core/train_utils_test.py](official/core/train_utils_test.py)
- [official/modeling/hyperparams/base_config.py](official/modeling/hyperparams/base_config.py)
- [official/modeling/hyperparams/base_config_test.py](official/modeling/hyperparams/base_config_test.py)
- [official/projects/basnet/configs/basnet.py](official/projects/basnet/configs/basnet.py)
- [official/projects/deepmac_maskrcnn/configs/deep_mask_head_rcnn.py](official/projects/deepmac_maskrcnn/configs/deep_mask_head_rcnn.py)
- [official/projects/labse/config_labse.py](official/projects/labse/config_labse.py)
- [official/utils/testing/mock_task.py](official/utils/testing/mock_task.py)
- [official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml](official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml)
- [official/vision/dataloaders/input_reader.py](official/vision/dataloaders/input_reader.py)

</details>



## Purpose and Scope

This document describes the core Task and Trainer architecture used across all official models in the TensorFlow Models repository. The `Task` abstraction defines the model-specific training logic (model building, loss computation, metrics), while the `Trainer` class orchestrates the training loop by invoking Task methods within a distribution strategy context.

For data loading and input pipelines, see [Data Input Pipeline](#2.2). For the Orbit training framework that manages checkpointing and evaluation intervals, see [Orbit Training Library](#2.3). For configuration management, see [Configuration System](#2.4).

## Architecture Overview

The Task and Trainer architecture implements a separation of concerns where domain-specific logic (Task) is cleanly separated from training orchestration (Trainer):

```mermaid
graph TB
    subgraph "Task Abstraction"
        Task["BaseTask<br/>(base_task.py)"]
        Task --> BuildModel["build_model()"]
        Task --> BuildInputs["build_inputs()"]
        Task --> BuildLosses["build_losses()"]
        Task --> BuildMetrics["build_metrics()"]
        Task --> TrainStep["train_step()"]
        Task --> ValidationStep["validation_step()"]
    end
    
    subgraph "Trainer Orchestration"
        Trainer["Trainer<br/>(base_trainer.py)"]
        Trainer --> GlobalStep["global_step: Variable"]
        Trainer --> Model["model: tf_keras.Model"]
        Trainer --> Optimizer["optimizer: Optimizer"]
        Trainer --> TrainMetrics["train_metrics: List[Metric]"]
        Trainer --> ValidationMetrics["validation_metrics: List[Metric]"]
    end
    
    subgraph "Integration Layer"
        ExpRunner["OrbitExperimentRunner<br/>(train_lib.py)"]
        CreateTrainer["create_trainer()<br/>(train_utils.py)"]
    end
    
    ExpRunner --> CreateTrainer
    CreateTrainer --> Trainer
    CreateTrainer --> Task
    
    Trainer -.calls.-> TrainStep
    Trainer -.calls.-> ValidationStep
    Trainer -.uses.-> BuildModel
    Trainer -.uses.-> BuildMetrics
```

**Sources:** [official/core/base_task.py:34-361](), [official/core/base_trainer.py:137-499](), [official/core/train_lib.py:34-305](), [official/core/train_utils.py:266-284]()

## BaseTask Abstraction

The `Task` class ([official/core/base_task.py:34-361]()) provides a standardized interface for defining model architecture, data loading, loss computation, and training/validation logic.

### Core Task Interface

| Method | Purpose | Required |
|--------|---------|----------|
| `build_model()` | Creates the model architecture | Optional |
| `build_inputs(params, input_context)` | Returns tf.data.Dataset for training/validation | **Required** |
| `build_losses(labels, model_outputs, aux_losses)` | Computes total loss | Optional (defaults to aux_losses only) |
| `build_metrics(training)` | Returns list of metrics to track | Optional |
| `train_step(inputs, model, optimizer, metrics)` | Single training iteration | Has default implementation |
| `validation_step(inputs, model, metrics)` | Single validation iteration | Has default implementation |
| `initialize(model)` | Loads pretrained checkpoints | Optional callback |

### Task Configuration and Properties

```mermaid
classDiagram
    class Task {
        +_task_config: Any
        +_logging_dir: str
        +task_config: property
        +logging_dir: property
        +create_optimizer() classmethod
        +initialize(model)
    }
    
    class TaskConfig {
        +init_checkpoint: str
        +model: Config
        +train_data: DataConfig
        +validation_data: DataConfig
        +differential_privacy_config: Optional
    }
    
    class ExperimentConfig {
        +task: TaskConfig
        +trainer: TrainerConfig
        +runtime: RuntimeConfig
    }
    
    Task --> TaskConfig : uses
    ExperimentConfig --> TaskConfig : contains
```

The Task receives its configuration through the `params` argument in `__init__`, which is typically a `TaskConfig` instance ([official/core/config_definitions.py:288-305]()):

- **init_checkpoint**: Path to pretrained model checkpoint
- **model**: Model architecture configuration
- **train_data/validation_data**: Data pipeline configurations
- **differential_privacy_config**: Optional DP training configuration

**Sources:** [official/core/base_task.py:34-71](), [official/core/config_definitions.py:288-305]()

## BaseTrainer Implementation

The `Trainer` class ([official/core/base_trainer.py:137-499]()) implements the Orbit `StandardTrainer` and `StandardEvaluator` interfaces to provide training and evaluation functionality.

### Trainer Initialization

```mermaid
graph LR
    Init["Trainer.__init__()"]
    Init --> Strategy["Get Distribution Strategy"]
    Init --> ValidateParams["_validate_params()"]
    Init --> CreateGlobalStep["Create global_step Variable"]
    Init --> CreateCheckpoint["Create tf.train.Checkpoint"]
    Init --> BuildMetrics["Build train/validation metrics"]
    Init --> CreateDatasets["Create distributed datasets"]
    
    CreateCheckpoint --> CheckpointItems["Checkpoint Items:<br/>- global_step<br/>- model<br/>- optimizer<br/>- checkpoint_items (custom)"]
```

Key initialization steps in [official/core/base_trainer.py:141-241]():

1. **Strategy Context**: Obtains the current distribution strategy
2. **Validation**: Ensures config has required `trainer`, `task`, `train_data`, and `validation_data` attributes
3. **Global Step**: Creates a global step counter using `orbit.utils.create_global_step()`
4. **Checkpoint**: Assembles checkpoint with model, optimizer, and optional custom items
5. **Metrics**: Builds training and validation metrics via `task.build_metrics()`
6. **Datasets**: Creates distributed datasets using `distribute_dataset()` method

**Sources:** [official/core/base_trainer.py:141-241](), [official/core/base_trainer.py:242-273]()

### Trainer Properties

The Trainer exposes several key properties for external access:

```python
# From base_trainer.py
@property
def model(self):
    return self._model

@property
def optimizer(self):
    return self._optimizer

@property
def global_step(self):
    return self._global_step

@property
def checkpoint(self):
    return self._checkpoint
```

**Sources:** [official/core/base_trainer.py:276-340]()

## Training and Validation Steps

The core training logic is implemented through three key methods in the Trainer class that delegate to Task methods.

### Training Step Flow

```mermaid
sequenceDiagram
    participant Controller as Orbit Controller
    participant Trainer as Trainer
    participant Strategy as Distribution Strategy
    participant Task as Task
    participant Model as Model
    
    Controller->>Trainer: train_step(iterator)
    Trainer->>Trainer: next_train_inputs(iterator)
    Trainer->>Strategy: strategy.run(step_fn, inputs)
    Strategy->>Task: task.train_step(inputs, model, optimizer, metrics)
    Task->>Model: model(inputs, training=True)
    Task->>Task: build_losses(labels, outputs, model.losses)
    Task->>Task: compute scaled_loss
    Task->>Task: GradientTape.gradient(scaled_loss, trainable_vars)
    Task->>Task: optimizer.apply_gradients(grads, vars)
    Task->>Task: process_metrics(metrics, labels, outputs)
    Task-->>Strategy: return logs
    Strategy-->>Trainer: distributed outputs
    Trainer->>Trainer: global_step.assign_add(1)
```

The `train_step` implementation ([official/core/base_trainer.py:383-400]()):

1. **Input Fetching**: Calls `next_train_inputs(iterator)` to get next batch
2. **Distributed Execution**: Wraps step in `strategy.run()` for multi-device execution
3. **Optional XLA**: Compiles with `jit_compile=True` if XLA is enabled for GPUs
4. **Loss Update**: Updates `train_loss` metric
5. **Step Increment**: Increments `global_step` counter

The actual training logic in `Task.train_step()` ([official/core/base_task.py:223-280]()):

1. **Forward Pass**: Calls `model(features, training=True)` 
2. **Loss Computation**: Computes per-replica loss using `build_losses()`
3. **Loss Scaling**: Scales loss by `1/num_replicas_in_sync` for gradient all-reduce
4. **Mixed Precision**: Scales loss if using `LossScaleOptimizer`
5. **Gradient Computation**: Uses `GradientTape` to compute gradients
6. **Gradient Unscaling**: Unscales gradients if using mixed precision
7. **Optimizer Step**: Applies gradients via `optimizer.apply_gradients()`
8. **Metrics Update**: Updates metrics via `process_metrics()`

**Sources:** [official/core/base_trainer.py:383-400](), [official/core/base_task.py:223-280]()

### Validation Step Flow

```mermaid
sequenceDiagram
    participant Controller as Orbit Controller
    participant Trainer as Trainer
    participant Strategy as Distribution Strategy
    participant Task as Task
    
    Controller->>Trainer: eval_begin()
    Trainer->>Trainer: Reset metrics
    Trainer->>Trainer: Swap to EMA weights (if applicable)
    
    loop For each validation batch
        Controller->>Trainer: eval_step(iterator)
        Trainer->>Trainer: next_eval_inputs(iterator)
        Trainer->>Strategy: strategy.run(step_fn, inputs)
        Strategy->>Task: task.validation_step(inputs, model, metrics)
        Task->>Task: inference_step(inputs, model)
        Task->>Task: build_losses(labels, outputs, model.losses)
        Task->>Task: process_metrics(metrics, labels, outputs)
        Task-->>Strategy: return logs
        Strategy-->>Trainer: distributed outputs + passthrough_logs
    end
    
    Controller->>Trainer: eval_end(aggregated_logs)
    Trainer->>Task: task.reduce_aggregated_logs(aggregated_logs)
    Trainer->>Trainer: Export best checkpoint (if configured)
    Trainer->>Trainer: Swap back from EMA weights
    Trainer-->>Controller: return evaluation logs
```

The evaluation process consists of three phases:

**1. Evaluation Begin** ([official/core/base_trainer.py:402-409]()):
- Resets all validation metrics
- Swaps to Exponential Moving Average (EMA) weights if using EMA optimizer

**2. Evaluation Step** ([official/core/base_trainer.py:436-463]()):
- Fetches inputs and optional passthrough logs via `next_eval_inputs()`
- Runs `task.validation_step()` within strategy context
- Returns logs with both model outputs and passthrough logs

**3. Evaluation End** ([official/core/base_trainer.py:465-495]()):
- Aggregates metrics from all validation steps
- Calls `task.reduce_aggregated_logs()` for custom metric reduction
- Exports best checkpoint if checkpoint exporter is configured
- Swaps back from EMA weights to regular weights

**Sources:** [official/core/base_trainer.py:402-495](), [official/core/base_task.py:282-324]()

## Loss Computation and Metrics

### Loss Building Interface

The `build_losses()` method ([official/core/base_task.py:169-187]()) provides a standard interface for computing total loss:

```python
def build_losses(self, labels, model_outputs, aux_losses=None) -> tf.Tensor:
    """Standard interface to compute losses.
    
    Args:
      labels: optional label tensors.
      model_outputs: a nested structure of output tensors.
      aux_losses: auxiliary loss tensors, i.e. `losses` in keras.Model.
    
    Returns:
      The total loss tensor.
    """
```

The default implementation simply sums auxiliary losses (regularization losses from model layers). Task implementations typically override this to add task-specific losses.

### Metrics Management

```mermaid
graph TB
    subgraph "Metrics Lifecycle"
        BuildMetrics["task.build_metrics(training)"]
        ProcessMetrics["task.process_metrics(metrics, labels, outputs)"]
        ResetMetrics["metric.reset_states() for all metrics"]
        ResultMetrics["metric.result() for all metrics"]
    end
    
    subgraph "Training Phase"
        TrainBuild["Build train metrics"]
        TrainProcess["Update in train_step"]
        TrainEnd["Collect in train_loop_end()"]
        TrainReset["Reset after train_loop_end()"]
        
        TrainBuild --> TrainProcess
        TrainProcess --> TrainEnd
        TrainEnd --> TrainReset
    end
    
    subgraph "Validation Phase"
        EvalBuild["Build validation metrics"]
        EvalBegin["Reset in eval_begin()"]
        EvalProcess["Update in eval_step"]
        EvalEnd["Collect in eval_end()"]
        
        EvalBuild --> EvalBegin
        EvalBegin --> EvalProcess
        EvalProcess --> EvalEnd
    end
    
    BuildMetrics -.implements.-> TrainBuild
    BuildMetrics -.implements.-> EvalBuild
    ProcessMetrics -.implements.-> TrainProcess
    ProcessMetrics -.implements.-> EvalProcess
```

The metrics flow ([official/core/base_task.py:189-221]()):

1. **Building**: `build_metrics(training=True/False)` creates metric objects
2. **Processing**: `process_metrics()` or `process_compiled_metrics()` updates metric state
3. **Collection**: `metric.result()` returns accumulated values
4. **Reset**: `metric.reset_states()` clears accumulated state

**Sources:** [official/core/base_task.py:169-221](), [official/core/base_trainer.py:210-241](), [official/core/base_trainer.py:342-359](), [official/core/base_trainer.py:465-495]()

## Model Building and Initialization

### Model Creation Flow

```mermaid
graph TB
    TaskInit["Task Initialization"]
    CreateTrainer["train_utils.create_trainer()"]
    BuildModel["task.build_model()"]
    CreateOptimizer["task.create_optimizer()"]
    InitCheckpoint["task.initialize(model)"]
    
    TaskInit --> CreateTrainer
    CreateTrainer --> BuildModel
    CreateTrainer --> CreateOptimizer
    CreateTrainer --> TrainerInit["Trainer.__init__()"]
    
    TrainerInit --> CheckpointManager["CheckpointManager creation"]
    CheckpointManager --> InitFn["init_fn=trainer.initialize"]
    InitFn -.callback.-> TrainerInitialize["trainer.initialize()"]
    TrainerInitialize --> InitCheckpoint
    
    InitCheckpoint --> LoadCheckpoint["Load init_checkpoint<br/>if no checkpoint found"]
```

The model building and initialization process:

**1. Model Creation** ([official/core/train_utils.py:266-284]()):
```python
def create_trainer(...):
    model = task.build_model()
    optimizer = create_optimizer(task, params)
    return trainer_cls(params, task, model=model, optimizer=optimizer, ...)
```

**2. Checkpoint Manager Setup** ([official/core/train_lib.py:162-191]()):
- Creates `tf.train.CheckpointManager` with the trainer's checkpoint
- Sets `init_fn=trainer.initialize` as callback when no checkpoint exists
- Configures `max_to_keep` and `checkpoint_interval`

**3. Initialization Callback** ([official/core/base_task.py:113-142](), [official/core/base_trainer.py:322-330]()):
- Called by CheckpointManager when no checkpoint is found
- Loads pretrained checkpoint from `task_config.init_checkpoint`
- Supports loading specific model components via `checkpoint_items`
- Uses `expect_partial().assert_existing_objects_matched()` for partial restoration

**Sources:** [official/core/train_utils.py:244-284](), [official/core/train_lib.py:162-191](), [official/core/base_task.py:113-142](), [official/core/base_trainer.py:322-330]()

## Optimizer Creation

The `Task.create_optimizer()` class method ([official/core/base_task.py:73-111]()) provides centralized optimizer creation with support for learning rate schedules, warmup, and differential privacy:

```mermaid
graph TB
    CreateOpt["Task.create_optimizer(optimizer_config, runtime_config, dp_config)"]
    
    CreateOpt --> CheckDP{dp_config<br/>provided?}
    CheckDP -->|Yes| DPTransforms["Create gradient transformers:<br/>- clip_l2_norm<br/>- add_noise"]
    CheckDP -->|No| NoTransforms["gradient_transformers = None"]
    
    DPTransforms --> OptimizerFactory
    NoTransforms --> OptimizerFactory["OptimizerFactory(optimizer_config)"]
    
    OptimizerFactory --> BuildLR["build_learning_rate()"]
    OptimizerFactory --> BuildOptimizer["build_optimizer(lr, gradient_transformers)"]
    
    BuildOptimizer --> CheckMixedPrecision{runtime_config.mixed_precision_dtype<br/>== 'float16'?}
    CheckMixedPrecision -->|Yes| WrapLossScale["performance.configure_optimizer()<br/>wraps with LossScaleOptimizer"]
    CheckMixedPrecision -->|No| ReturnOpt["Return optimizer"]
    
    WrapLossScale --> ReturnOpt
```

Key features:

**Differential Privacy Support** ([official/core/base_task.py:86-96]()):
- Clips gradients to L2 norm specified by `dp_config.clipping_norm`
- Adds Gaussian noise with stddev = `clipping_norm * noise_multiplier`

**Mixed Precision** ([official/core/base_task.py:103-109]()):
- Wraps optimizer with `LossScaleOptimizer` for float16 training
- Configures dynamic or static loss scaling

**Learning Rate Schedules** ([official/core/base_task.py:98-102]()):
- Uses `OptimizerFactory` from `official.modeling.optimization`
- Supports warmup, polynomial decay, cosine decay, etc.

**Sources:** [official/core/base_task.py:73-111](), [official/core/train_utils.py:244-263]()

## Experiment Runner Integration

The `OrbitExperimentRunner` ([official/core/train_lib.py:34-305]()) serves as the main entry point that connects Task, Trainer, and Orbit Controller:

```mermaid
graph TB
    subgraph "OrbitExperimentRunner"
        Init["__init__(strategy, task, mode, params, model_dir)"]
        Run["run()"]
        
        Init --> BuildTrainer["_build_trainer(task)"]
        Init --> BuildCheckpointMgr["_maybe_build_checkpoint_manager()"]
        Init --> BuildController["_build_controller(trainer, actions)"]
        
        BuildTrainer --> CreateTrainer["train_utils.create_trainer()"]
        
        Run --> ExecuteMode{mode}
        ExecuteMode -->|train| Train["controller.train(steps)"]
        ExecuteMode -->|train_and_eval| TrainAndEval["controller.train_and_evaluate()"]
        ExecuteMode -->|eval| Eval["controller.evaluate(steps)"]
        ExecuteMode -->|continuous_eval| ContinuousEval["controller.evaluate_continuously()"]
    end
    
    CreateTrainer --> Trainer
    BuildController --> Controller["orbit.Controller"]
    
    Controller -.uses.-> Trainer
```

The runner's responsibilities ([official/core/train_lib.py:57-121]()):

1. **Trainer Creation**: Builds trainer via `train_utils.create_trainer()`
2. **Checkpoint Management**: Creates `CheckpointManager` for model checkpoints
3. **Controller Setup**: Configures Orbit Controller with trainer and evaluator
4. **Mode Execution**: Runs training/evaluation based on mode parameter
5. **Best Checkpoint Export**: Optionally tracks and exports best checkpoints

The `run_experiment()` function ([official/core/train_lib.py:307-371]()) provides a simpler interface that creates and runs an `OrbitExperimentRunner`:

```python
def run_experiment(
    distribution_strategy: tf.distribute.Strategy,
    task: base_task.Task,
    mode: str,
    params: config_definitions.ExperimentConfig,
    model_dir: str,
    ...
) -> Tuple[tf_keras.Model, Mapping[str, Any]]:
    runner = OrbitExperimentRunner(...)
    return runner.run()
```

**Sources:** [official/core/train_lib.py:34-371]()

## Async Training Support

The Trainer supports both synchronous and asynchronous parameter server training through the `_AsyncTrainer` base class ([official/core/base_trainer.py:36-124]()):

```mermaid
graph TB
    AsyncTrainer["_AsyncTrainer"]
    
    AsyncTrainer --> InitAsync["init_async()"]
    InitAsync --> CheckStrategy{Strategy type?}
    CheckStrategy -->|ParameterServerStrategy| CreateCoordinator["Create ClusterCoordinator"]
    CheckStrategy -->|Other| NoCoordinator["No coordinator"]
    
    AsyncTrainer --> CreateTrainLoop["create_train_loop_fn()"]
    CreateTrainLoop --> CheckAsync{_is_async?}
    CheckAsync -->|Yes| ScheduleTrain["coordinator.schedule(train_loop_fn)"]
    CheckAsync -->|No| NormalTrain["Return train_loop_fn"]
    
    AsyncTrainer --> CreateEvalLoop["create_eval_loop_fn()"]
    CreateEvalLoop --> CheckAsyncEval{_is_async?}
    CheckAsyncEval -->|Yes| ScheduleEval["coordinator.schedule(eval_loop_fn)"]
    CheckAsyncEval -->|No| NormalEval["Return eval_loop_fn"]
    
    AsyncTrainer --> Join["join()"]
    Join --> WaitAsync["coordinator.join()<br/>(wait for async ops)"]
```

Key async features:

**Coordinator Setup** ([official/core/base_trainer.py:39-57]()):
- Detects `ParameterServerStrategy` and creates `ClusterCoordinator`
- Coordinator schedules training/eval functions on workers

**Loop Wrapping** ([official/core/base_trainer.py:64-96]()):
- Wraps train/eval loops to schedule them via coordinator
- Async eval does not support stateful evaluation

**Joining** ([official/core/base_trainer.py:59-62]()):
- `join()` method waits for all async operations to complete
- Called in `train_loop_end()` and `eval_end()`

**Sources:** [official/core/base_trainer.py:36-124]()

## Key Class Relationships

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +build_model() Model
        +build_inputs(params, input_context) Dataset
        +build_losses(labels, outputs, aux_losses) Tensor
        +build_metrics(training) List~Metric~
        +train_step(inputs, model, optimizer, metrics) dict
        +validation_step(inputs, model, metrics) dict
        +initialize(model)
    }
    
    class Trainer {
        +model: Model
        +optimizer: Optimizer
        +global_step: Variable
        +checkpoint: Checkpoint
        +train_metrics: List~Metric~
        +validation_metrics: List~Metric~
        +train_step(iterator)
        +eval_step(iterator)
        +train_loop_end() dict
        +eval_begin()
        +eval_end(aggregated_logs) dict
    }
    
    class OrbitExperimentRunner {
        +params: ExperimentConfig
        +model_dir: str
        +trainer: Trainer
        +checkpoint_manager: CheckpointManager
        +controller: Controller
        +run() Tuple
    }
    
    class StandardTrainer {
        <<interface>>
        +train_step(iterator)
        +train_loop_end() dict
    }
    
    class StandardEvaluator {
        <<interface>>
        +eval_begin()
        +eval_step(iterator)
        +eval_end() dict
    }
    
    Trainer ..|> StandardTrainer : implements
    Trainer ..|> StandardEvaluator : implements
    Trainer --> Task : delegates to
    OrbitExperimentRunner --> Trainer : orchestrates
    OrbitExperimentRunner --> Task : creates trainer with
```

**Sources:** [official/core/base_task.py:34-361](), [official/core/base_trainer.py:137-499](), [official/core/train_lib.py:34-305]()

---

# Page: Data Input Pipeline

# Data Input Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/core/base_task.py](official/core/base_task.py)
- [official/core/base_trainer.py](official/core/base_trainer.py)
- [official/core/base_trainer_test.py](official/core/base_trainer_test.py)
- [official/core/config_definitions.py](official/core/config_definitions.py)
- [official/core/exp_factory.py](official/core/exp_factory.py)
- [official/core/input_reader.py](official/core/input_reader.py)
- [official/core/registry.py](official/core/registry.py)
- [official/core/registry_test.py](official/core/registry_test.py)
- [official/core/task_factory.py](official/core/task_factory.py)
- [official/core/train_lib.py](official/core/train_lib.py)
- [official/core/train_lib_test.py](official/core/train_lib_test.py)
- [official/core/train_utils.py](official/core/train_utils.py)
- [official/core/train_utils_test.py](official/core/train_utils_test.py)
- [official/modeling/hyperparams/base_config.py](official/modeling/hyperparams/base_config.py)
- [official/modeling/hyperparams/base_config_test.py](official/modeling/hyperparams/base_config_test.py)
- [official/projects/basnet/configs/basnet.py](official/projects/basnet/configs/basnet.py)
- [official/projects/deepmac_maskrcnn/configs/deep_mask_head_rcnn.py](official/projects/deepmac_maskrcnn/configs/deep_mask_head_rcnn.py)
- [official/projects/labse/config_labse.py](official/projects/labse/config_labse.py)
- [official/utils/testing/mock_task.py](official/utils/testing/mock_task.py)
- [official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml](official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml)
- [official/vision/dataloaders/input_reader.py](official/vision/dataloaders/input_reader.py)

</details>



## Purpose and Scope

This document describes the data input pipeline infrastructure in the TensorFlow Models repository, which provides a standardized way to load, preprocess, and batch data for training and evaluation. The pipeline is built around the `InputReader` class and `DataConfig`, supporting multiple file formats, distributed training, data augmentation, and various optimization strategies.

For information about how tasks define their specific data preprocessing, see [Task and Trainer Architecture](#2.1). For training orchestration that consumes these datasets, see [Orbit Training Library](#2.3).

## Overview

The data input pipeline transforms raw data files into batched `tf.data.Dataset` objects ready for model consumption. It handles file discovery, sharding across multiple workers, decoding, parsing, augmentation, batching, and prefetching.

```mermaid
graph TB
    Files["Input Files<br/>(TFRecord, TFDS, etc.)"]
    Config["DataConfig<br/>Configuration"]
    InputReader["InputReader<br/>main orchestrator"]
    MatchFiles["match_files()<br/>File Discovery"]
    ShardRead["_shard_files_then_read()<br/>or _read_files_then_shard()"]
    Decode["decoder_fn<br/>Decode serialized data"]
    Combine["combine_fn<br/>Mix datasets (optional)"]
    Sample["sample_fn<br/>Sampling (optional)"]
    Parse["parser_fn<br/>Parse into tensors"]
    Filter["filter_fn<br/>Filter examples (optional)"]
    TransformBatch["transform_and_batch_fn<br/>Augment & Batch"]
    Postprocess["postprocess_fn<br/>Post-batch processing"]
    TFDataService["tf.data.service<br/>(optional)"]
    Prefetch["prefetch()<br/>Final prefetch"]
    Output["tf.data.Dataset<br/>Ready for training"]
    
    Files --> MatchFiles
    Config --> InputReader
    MatchFiles --> InputReader
    InputReader --> ShardRead
    ShardRead --> Decode
    Decode --> Combine
    Combine --> Sample
    Sample --> Parse
    Parse --> Filter
    Filter --> TransformBatch
    TransformBatch --> Postprocess
    Postprocess --> TFDataService
    TFDataService --> Prefetch
    Prefetch --> Output
```

**Sources:** [official/core/input_reader.py:214-600]()

## Core Components

### InputReader Class

The `InputReader` class is the central abstraction for building data pipelines. It accepts various callback functions to customize each stage of the pipeline.

| Constructor Parameter | Type | Purpose |
|----------------------|------|---------|
| `params` | `DataConfig` | Configuration object with paths, batch sizes, etc. |
| `dataset_fn` | callable | Function to read files (e.g., `tf.data.TFRecordDataset`) |
| `decoder_fn` | callable | Decodes serialized data into raw tensors |
| `combine_fn` | callable | Combines multiple datasets (for mixing) |
| `sample_fn` | callable | Sampling transformation before parsing |
| `parser_fn` | callable | Parses raw tensors into model inputs |
| `filter_fn` | callable | Filters examples (returns boolean) |
| `transform_and_batch_fn` | callable | Applies augmentation and batching |
| `postprocess_fn` | callable | Post-batch processing |

**Sources:** [official/core/input_reader.py:221-237]()

### DataConfig

`DataConfig` is a dataclass that specifies all parameters for the input pipeline:

```mermaid
classDiagram
    class DataConfig {
        +input_path: Union[str, list, Config]
        +tfds_name: Union[str, Config]
        +tfds_split: str
        +global_batch_size: int
        +is_training: bool
        +drop_remainder: bool
        +shuffle_buffer_size: int
        +cache: bool
        +cycle_length: int
        +deterministic: bool
        +sharding: bool
        +enable_tf_data_service: bool
        +tf_data_service_address: str
        +seed: int
        +prefetch_buffer_size: int
    }
```

**Key Configuration Options:**

- **File Sources**: Supports file patterns (`input_path`) or TensorFlow Datasets (`tfds_name`)
- **Batching**: `global_batch_size` is divided across replicas in distributed training
- **Shuffling**: `shuffle_buffer_size` controls randomization; `seed` for reproducibility
- **Caching**: `cache=True` caches decoded/parsed data in memory
- **Sharding**: `sharding=True` enables data sharding across workers
- **tf.data Service**: Offload preprocessing to remote workers

**Sources:** [official/core/config_definitions.py:27-137]()

## Pipeline Execution Flow

### File Discovery and Sharding

The pipeline begins by matching input files and deciding how to shard them across workers:

```mermaid
graph TB
    Input["input_path or tfds_name"]
    MatchFiles["match_files()<br/>Glob patterns and validation"]
    FileCount{"Number of files vs<br/>number of workers"}
    ReadThenShard["_read_files_then_shard()<br/>All workers read same files"]
    ShardThenRead["_shard_files_then_read()<br/>Files split across workers"]
    ShuffleFiles["shuffle() files<br/>(if is_training)"]
    Interleave["interleave()<br/>Parallel file reading"]
    
    Input --> MatchFiles
    MatchFiles --> FileCount
    FileCount -->|"Files < Workers"| ReadThenShard
    FileCount -->|"Files >= Workers"| ShardThenRead
    ShardThenRead --> ShuffleFiles
    ShuffleFiles --> Interleave
```

**File Sharding Strategy:**

1. **Few Files**: If `len(files) < num_input_pipelines`, use `_read_files_then_shard()` - all workers read all files, then shard the resulting dataset
2. **Many Files**: If `len(files) >= num_input_pipelines`, use `_shard_files_then_read()` - files are distributed to workers, then each worker reads its subset

**Sources:** [official/core/input_reader.py:77-148](), [official/core/input_reader.py:372-459]()

### Decoding and Parsing

After files are read, data flows through decode and parse stages:

```mermaid
graph LR
    RawData["Raw serialized data<br/>(e.g., tf.Example)"]
    DecoderFn["decoder_fn<br/>Deserialize"]
    RawTensors["Raw tensor dict<br/>(images, labels as bytes)"]
    SampleFn["sample_fn<br/>(optional sampling)"]
    ParserFn["parser_fn<br/>Preprocessing"]
    ModelInputs["Model input dict<br/>(preprocessed tensors)"]
    
    RawData --> DecoderFn
    DecoderFn --> RawTensors
    RawTensors --> SampleFn
    SampleFn --> ParserFn
    ParserFn --> ModelInputs
```

The distinction between `decoder_fn` and `parser_fn`:
- **decoder_fn**: Deserializes data (e.g., `tf.io.parse_single_example`)
- **parser_fn**: Preprocesses tensors (e.g., resize images, normalize, augment)

**Sources:** [official/core/input_reader.py:461-515]()

### Batching and Augmentation

The `transform_and_batch_fn` callback handles data augmentation and batching:

```python
def transform_and_batch_fn(dataset, input_context):
    # Apply augmentations per-example
    dataset = dataset.map(augment_fn)
    
    # Batch with per-replica batch size
    per_replica_batch_size = input_context.get_per_replica_batch_size(
        global_batch_size)
    dataset = dataset.batch(per_replica_batch_size, drop_remainder=True)
    
    return dataset
```

If `transform_and_batch_fn` is not provided, the pipeline defaults to simple batching:

**Sources:** [official/core/input_reader.py:507-514]()

## Distributed Training Support

### Input Context and Per-Replica Batching

The `tf.distribute.InputContext` object provides information about the distributed training setup:

```mermaid
graph TB
    GlobalBatch["global_batch_size<br/>(from DataConfig)"]
    InputContext["tf.distribute.InputContext"]
    NumReplicas["num_replicas_in_sync"]
    PipelineId["input_pipeline_id"]
    NumPipelines["num_input_pipelines"]
    PerReplicaBatch["per_replica_batch_size<br/>= global / num_replicas"]
    Sharding["Dataset sharding<br/>shard(num_pipelines, pipeline_id)"]
    
    GlobalBatch --> PerReplicaBatch
    InputContext --> NumReplicas
    InputContext --> PipelineId
    InputContext --> NumPipelines
    NumReplicas --> PerReplicaBatch
    PipelineId --> Sharding
    NumPipelines --> Sharding
```

The pipeline automatically handles:
1. **Batch size division**: `global_batch_size` is divided by `num_replicas_in_sync`
2. **Data sharding**: Each input pipeline gets a disjoint subset of data
3. **Synchronization**: Seeds are shared to ensure consistent file ordering

**Sources:** [official/core/input_reader.py:95-97](), [official/core/input_reader.py:133-135]()

### tf.data Service Integration

For large-scale training, the pipeline supports offloading preprocessing to `tf.data.service`:

```mermaid
graph TB
    Worker1["Training Worker 1"]
    Worker2["Training Worker 2"]
    WorkerN["Training Worker N"]
    TFDataService["tf.data.service<br/>Preprocessing Workers"]
    SharedCache["Shared Cache<br/>(optional)"]
    
    Worker1 -.->|"Request batches"| TFDataService
    Worker2 -.->|"Request batches"| TFDataService
    WorkerN -.->|"Request batches"| TFDataService
    TFDataService -.->|"Return batches"| Worker1
    TFDataService -.->|"Return batches"| Worker2
    TFDataService -.->|"Return batches"| WorkerN
    TFDataService --> SharedCache
```

**Configuration:**
- `enable_tf_data_service=True`: Enable the service
- `tf_data_service_address`: URI of the service (e.g., "grpc://host:5050")
- `tf_data_service_job_name`: Job name for sharing across trainers
- `enable_shared_tf_data_service_between_parallel_trainers=True`: Share service across multiple training jobs

**Sources:** [official/core/input_reader.py:320-356](), [official/core/input_reader.py:517-567]()

## Integration with Training System

### Task.build_inputs()

Tasks implement `build_inputs()` to create datasets using `InputReader`:

```mermaid
graph TB
    Task["Task.build_inputs()"]
    InputReader["InputReader"]
    DataConfig["params (DataConfig)"]
    DecoderFn["Task-specific decoder_fn"]
    ParserFn["Task-specific parser_fn"]
    Dataset["tf.data.Dataset"]
    
    Task --> DataConfig
    Task --> DecoderFn
    Task --> ParserFn
    DataConfig --> InputReader
    DecoderFn --> InputReader
    ParserFn --> InputReader
    InputReader --> Dataset
```

Example from a typical task:

```python
def build_inputs(self, params, input_context=None):
    decoder = MyDecoder()
    parser = MyParser(params)
    
    reader = InputReader(
        params=params,
        dataset_fn=tf.data.TFRecordDataset,
        decoder_fn=decoder.decode,
        parser_fn=parser.parse,
        transform_and_batch_fn=parser.transform_and_batch
    )
    
    return reader.read(input_context)
```

**Sources:** [official/core/base_task.py:151-167]()

### Trainer Integration

The `Trainer` class creates distributed datasets from task inputs:

```mermaid
sequenceDiagram
    participant Trainer
    participant Strategy as tf.distribute.Strategy
    participant Task
    participant InputReader
    participant Dataset as tf.data.Dataset
    
    Trainer->>Strategy: scope()
    Trainer->>Task: build_inputs(train_data)
    Task->>InputReader: read(input_context)
    InputReader->>Dataset: create pipeline
    Dataset-->>InputReader: dataset
    InputReader-->>Task: dataset
    Task-->>Trainer: dataset
    Trainer->>Strategy: distribute_dataset()
    Strategy-->>Trainer: distributed_dataset
```

The trainer calls `distribute_dataset()` which wraps the task's dataset function:

**Sources:** [official/core/base_trainer.py:217-228](), [official/core/base_trainer.py:98-123]()

## Advanced Features

### Dataset Mixing and Combination

The `combine_fn` callback enables mixing multiple datasets:

```mermaid
graph TB
    InputPath1["input_path: Config<br/>labeled: 'path/to/labeled/*'"]
    InputPath2["pseudo_labeled: 'path/to/pseudo/*'"]
    Dataset1["Labeled Dataset"]
    Dataset2["Pseudo-labeled Dataset"]
    CombineFn["combine_fn<br/>(weighted sampling)"]
    Mixed["Mixed Dataset"]
    
    InputPath1 --> Dataset1
    InputPath2 --> Dataset2
    Dataset1 --> CombineFn
    Dataset2 --> CombineFn
    CombineFn --> Mixed
```

Example configuration for weighted sampling:

```python
data_config = DataConfig(
    input_path=Config({
        'labeled': 'gs://bucket/labeled/*',
        'pseudo': 'gs://bucket/pseudo/*'
    }),
    weights=Config({
        'labeled': 0.7,
        'pseudo': 0.3
    })
)
```

**Sources:** [official/core/input_reader.py:271-275](), [official/vision/dataloaders/input_reader.py:29-79]()

### CombinationDatasetInputReader

The vision dataloaders provide `CombinationDatasetInputReader` for semi-supervised learning:

| Feature | Description |
|---------|-------------|
| Purpose | Mix labeled and pseudo-labeled data |
| Batching | Separate batch sizes for each dataset |
| Concatenation | Batches are concatenated before model input |
| Configuration | `pseudo_label_data.data_ratio` controls mixing ratio |

**Sources:** [official/vision/dataloaders/input_reader.py:124-251]()

### Caching and Performance

The pipeline supports dataset caching to avoid re-reading and re-processing data:

```mermaid
graph TB
    FirstEpoch["First Epoch"]
    ReadFiles["Read files"]
    Decode["Decode & Parse"]
    Cache["cache()<br/>Store in memory/disk"]
    SecondEpoch["Second Epoch"]
    ReadCache["Read from cache"]
    Shuffle["shuffle()<br/>(if is_training)"]
    Repeat["repeat()"]
    
    FirstEpoch --> ReadFiles
    ReadFiles --> Decode
    Decode --> Cache
    SecondEpoch --> ReadCache
    ReadCache --> Shuffle
    Shuffle --> Repeat
```

**Caching behavior:**
- When `cache=True`, `shuffle()` is called after `cache()` to reshuffle cached data each epoch
- `reshuffle_each_iteration=False` when caching to avoid regenerating the cache
- Works well with small-to-medium datasets that fit in memory

**Sources:** [official/core/input_reader.py:119-129](), [official/core/input_reader.py:488-492]()

### Determinism and Reproducibility

For reproducible training, the pipeline supports deterministic execution:

| Parameter | Effect |
|-----------|--------|
| `deterministic=True` | Forces deterministic operations in tf.data |
| `seed` | Seed for shuffling and random operations |
| `static_randnum` | Shared random number across InputReader instances |

```python
# Ensure deterministic training
data_config = DataConfig(
    deterministic=True,
    seed=42,
    shuffle_buffer_size=10000
)
```

**Sources:** [official/core/input_reader.py:583-586](), [official/core/input_reader.py:217-219]()

### Performance Optimization

The pipeline includes several optimization options:

```mermaid
graph TB
    Options["Performance Options"]
    Prefetch["prefetch_buffer_size<br/>Overlap data loading"]
    CycleLength["cycle_length<br/>Parallel file reading"]
    BlockLength["block_length<br/>Elements per file"]
    AutotuneAlg["autotune_algorithm<br/>HILL_CLIMB or GRADIENT_DESCENT"]
    RAMBudget["ram_budget<br/>Limit tf.data memory"]
    
    Options --> Prefetch
    Options --> CycleLength
    Options --> BlockLength
    Options --> AutotuneAlg
    Options --> RAMBudget
```

**Optimization parameters:**
- `prefetch_buffer_size`: Number of batches to prefetch (default: AUTOTUNE)
- `cycle_length`: Number of files to read in parallel
- `block_length`: Number of consecutive elements from each file
- `autotune_algorithm`: Algorithm for autotuning (HILL_CLIMB or GRADIENT_DESCENT)
- `ram_budget`: RAM budget in GB for tf.data.service

**Sources:** [official/core/input_reader.py:311-314](), [official/core/input_reader.py:587-598]()

## File Matching and Validation

The `match_files()` function handles file pattern matching with validation:

```python
def match_files(input_path):
    # Supports:
    # 1. Single file path: "path/to/file.tfrecord"
    # 2. Glob pattern: "path/to/*.tfrecord"
    # 3. Comma-separated: "path/a,path/b"
    # 4. List of patterns: ["path/a/*", "path/b/*"]
    
    matched_files = []
    for pattern in patterns:
        if has_wildcards(pattern):
            matched_files.extend(tf.io.gfile.glob(pattern))
        else:
            matched_files.append(pattern)
    
    if not matched_files:
        raise ValueError(f'{input_path} does not match any files.')
    
    return matched_files
```

**Sources:** [official/core/input_reader.py:38-74]()

## TFDS Integration

The pipeline supports loading datasets from TensorFlow Datasets (TFDS):

```mermaid
graph TB
    Config["DataConfig<br/>tfds_name='mnist'<br/>tfds_split='train'"]
    TFDSLoad["tfds.load()"]
    ReadConfig["tfds.ReadConfig<br/>interleave, shuffle, etc."]
    Builder["tfds.builder()"]
    ShardCheck{"num_files < num_workers?"}
    LoadNoShard["Load without input_context"]
    ManualShard["Manual shard after loading"]
    LoadWithShard["Load with input_context"]
    Dataset["tf.data.Dataset"]
    
    Config --> TFDSLoad
    Config --> ReadConfig
    ReadConfig --> TFDSLoad
    TFDSLoad --> Builder
    Builder --> ShardCheck
    ShardCheck -->|Yes| LoadNoShard
    LoadNoShard --> ManualShard
    ManualShard --> Dataset
    ShardCheck -->|No| LoadWithShard
    LoadWithShard --> Dataset
```

**Configuration for TFDS:**
- `tfds_name`: Name of the dataset (e.g., "mnist", "imagenet2012")
- `tfds_split`: Which split to load ("train", "test", "validation")
- `tfds_data_dir`: Custom directory for TFDS data
- `tfds_as_supervised`: Load as (input, label) tuples
- `tfds_skip_decoding_feature`: Skip decoding for specific features (for performance)

**Sources:** [official/core/input_reader.py:151-211]()

## Summary Table: Pipeline Stages

| Stage | Function Parameter | When Executed | Purpose |
|-------|-------------------|---------------|---------|
| File Discovery | N/A | Once at initialization | Match file patterns, validate existence |
| File Sharding | N/A | Once per epoch | Distribute files across workers |
| Shuffling | `seed` | Per epoch (training only) | Randomize file order |
| Interleaving | `cycle_length`, `block_length` | Continuous | Read multiple files in parallel |
| Decoding | `decoder_fn` | Per example | Deserialize raw data (e.g., tf.Example) |
| Combining | `combine_fn` | After decode | Mix multiple datasets |
| Sampling | `sample_fn` | After combine | Apply sampling strategy |
| Parsing | `parser_fn` | Per example | Preprocess to model inputs |
| Filtering | `filter_fn` | After parse | Remove unwanted examples |
| Caching | `cache` | After parse | Store processed data |
| Transform & Batch | `transform_and_batch_fn` | Per batch | Augment and batch |
| Postprocessing | `postprocess_fn` | Per batch | Final processing |
| tf.data Service | `enable_tf_data_service` | Optional | Offload to remote workers |
| Prefetching | `prefetch_buffer_size` | Final stage | Overlap compute and I/O |

**Sources:** [official/core/input_reader.py:569-599]()

---

# Page: Orbit Training Library

# Orbit Training Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/nlp/optimization.py](official/nlp/optimization.py)
- [orbit/LICENSE](orbit/LICENSE)
- [orbit/README.md](orbit/README.md)
- [orbit/__init__.py](orbit/__init__.py)
- [orbit/controller.py](orbit/controller.py)
- [orbit/controller_test.py](orbit/controller_test.py)
- [orbit/runner.py](orbit/runner.py)
- [orbit/standard_runner.py](orbit/standard_runner.py)
- [orbit/standard_runner_test.py](orbit/standard_runner_test.py)
- [orbit/utils/__init__.py](orbit/utils/__init__.py)
- [orbit/utils/common.py](orbit/utils/common.py)
- [orbit/utils/epoch_helper.py](orbit/utils/epoch_helper.py)
- [orbit/utils/loop_fns.py](orbit/utils/loop_fns.py)
- [orbit/utils/summary_manager.py](orbit/utils/summary_manager.py)

</details>



## Purpose and Scope

The Orbit Training Library provides a flexible framework for implementing custom training loops in TensorFlow 2. It handles common training tasks such as checkpointing, evaluation scheduling, summary writing, and distributed training orchestration while giving users full control over the inner training and evaluation logic. The library is designed to integrate seamlessly with `tf.distribute` strategies and supports running on CPU, GPU, and TPU devices.

For information about the broader training infrastructure that uses Orbit, see [Training Infrastructure](#2.2). For details about optimization strategies and learning rate schedules, see [Optimization Framework](#2.4).

## Core Architecture

Orbit divides training into "inner" and "outer" loops. The inner loops are user-implemented training and evaluation steps, while the outer loop handles coordination, checkpointing, and logging. This separation allows for optimal performance on different hardware while maintaining clean abstractions.

```mermaid
graph TB
    subgraph "Outer Loop Management"
        Controller["Controller"]
    end
    
    subgraph "Inner Loop Implementation"
        AbstractTrainer["AbstractTrainer"]
        AbstractEvaluator["AbstractEvaluator"]
        StandardTrainer["StandardTrainer"]
        StandardEvaluator["StandardEvaluator"]
    end
    
    subgraph "Supporting Infrastructure"
        LoopFns["loop_fns"]
        SummaryManager["SummaryManager"]
        CheckpointManager["tf.train.CheckpointManager"]
    end
    
    Controller --> AbstractTrainer
    Controller --> AbstractEvaluator
    Controller --> SummaryManager
    Controller --> CheckpointManager
    
    StandardTrainer --> AbstractTrainer
    StandardEvaluator --> AbstractEvaluator
    StandardTrainer --> LoopFns
    StandardEvaluator --> LoopFns
```

**Sources**: [orbit/controller.py:60-92](), [orbit/runner.py:28-84](), [orbit/standard_runner.py:71-84](), [orbit/__init__.py:17-31]()

## Controller Class

The `Controller` class orchestrates the outer training loop and provides four main training modes: `train`, `evaluate`, `train_and_evaluate`, and `evaluate_continuously`. It manages checkpointing, summary writing, and the execution of user-defined training and evaluation steps.

```mermaid
graph TB
    subgraph "Controller Methods"
        train["train(steps)"]
        evaluate["evaluate(steps)"]
        train_and_evaluate["train_and_evaluate(train_steps, eval_steps, eval_interval)"]
        evaluate_continuously["evaluate_continuously(steps, timeout)"]
    end
    
    subgraph "Controller Components"
        global_step["global_step: tf.Variable"]
        trainer["trainer: AbstractTrainer"]
        evaluator["evaluator: AbstractEvaluator"]
        checkpoint_manager["checkpoint_manager: tf.train.CheckpointManager"]
        summary_manager["summary_manager: SummaryManager"]
        strategy["strategy: tf.distribute.Strategy"]
    end
    
    subgraph "Actions"
        train_actions["train_actions: List[Action]"]
        eval_actions["eval_actions: List[Action]"]
    end
    
    train --> trainer
    evaluate --> evaluator
    train_and_evaluate --> trainer
    train_and_evaluate --> evaluator
    evaluate_continuously --> evaluator
    
    train --> checkpoint_manager
    train --> summary_manager
    evaluate --> summary_manager
```

### Key Controller Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `global_step` | `tf.Variable` | Integer variable tracking training progress |
| `trainer` | `AbstractTrainer` | Implements inner training loop |
| `evaluator` | `AbstractEvaluator` | Implements evaluation logic |
| `steps_per_loop` | `int` or `Callable` | Number of steps per inner loop iteration |
| `checkpoint_manager` | `tf.train.CheckpointManager` | Handles model checkpointing |
| `summary_interval` | `int` | Step interval for writing summaries |
| `train_actions` | `List[Action]` | Custom actions to run after training steps |
| `eval_actions` | `List[Action]` | Custom actions to run after evaluation |

**Sources**: [orbit/controller.py:94-175](), [orbit/controller.py:257-289](), [orbit/controller.py:291-351]()

## StandardTrainer and StandardEvaluator

The `StandardTrainer` and `StandardEvaluator` classes provide concrete implementations of the abstract training and evaluation APIs with built-in support for TensorFlow's performance optimizations.

### StandardTrainer Structure

```mermaid
graph LR
    subgraph "StandardTrainer Flow"
        train_loop_begin["train_loop_begin()"]
        train_step["train_step(iterator)"]
        train_loop_end["train_loop_end()"]
    end
    
    subgraph "Loop Options"
        tf_function["use_tf_function"]
        tf_while_loop["use_tf_while_loop"]
        tpu_summary_opt["use_tpu_summary_optimization"]
    end
    
    train_loop_begin --> train_step
    train_step --> train_loop_end
    tf_function --> train_step
    tf_while_loop --> train_step
    tpu_summary_opt --> train_step
```

### StandardEvaluator Structure

```mermaid
graph LR
    subgraph "StandardEvaluator Flow"
        eval_begin["eval_begin()"]
        eval_step["eval_step(iterator)"]
        eval_reduce["eval_reduce(state, outputs)"]
        eval_end["eval_end(state)"]
    end
    
    eval_begin --> eval_step
    eval_step --> eval_reduce
    eval_reduce --> eval_step
    eval_step --> eval_end
```

### Configuration Options

The `StandardTrainerOptions` and `StandardEvaluatorOptions` classes control performance optimizations:

| Option | Default | Description |
|--------|---------|-------------|
| `use_tf_function` | `True` | Apply `tf.function` to training/eval loops |
| `use_tf_while_loop` | `True`/`False` | Use TF while loops for better TPU performance |
| `use_tpu_summary_optimization` | `False` | Optimize summary writing on TPU |
| `recreate_iterator_for_each_eval` | `True` | Reset eval dataset iterator between evaluations |

**Sources**: [orbit/standard_runner.py:48-69](), [orbit/standard_runner.py:214-236](), [orbit/standard_runner.py:86-147](), [orbit/standard_runner.py:261-352]()

## Loop Functions and Performance Optimization

Orbit provides different loop function implementations to optimize performance across different hardware configurations through the `loop_fns` module.

```mermaid
graph TB
    subgraph "Loop Function Types"
        create_loop_fn["create_loop_fn()"]
        create_tf_while_loop_fn["create_tf_while_loop_fn()"]
        create_tf_while_loop_fn_with_state["create_tf_while_loop_fn_with_state()"]
        LoopFnWithSummaries["LoopFnWithSummaries"]
    end
    
    subgraph "Use Cases"
        python_loop["Python while loop"]
        autograph_loop["AutoGraph tf.while_loop"]
        stateful_loop["Stateful evaluation"]  
        tpu_summaries["TPU summary optimization"]
    end
    
    create_loop_fn --> python_loop
    create_tf_while_loop_fn --> autograph_loop
    create_tf_while_loop_fn_with_state --> stateful_loop
    LoopFnWithSummaries --> tpu_summaries
```

### Loop Function Selection Strategy

1. **Python loops** (`create_loop_fn`): Simple Python `while` loops for debugging and CPU training
2. **TF while loops** (`create_tf_while_loop_fn`): AutoGraph-converted loops for TPU optimization
3. **Stateful loops** (`create_tf_while_loop_fn_with_state`): Support state accumulation across steps
4. **TPU summary optimization** (`LoopFnWithSummaries`): Two-program approach for efficient TPU summaries

**Sources**: [orbit/utils/loop_fns.py:27-89](), [orbit/utils/loop_fns.py:92-126](), [orbit/utils/loop_fns.py:129-196](), [orbit/utils/loop_fns.py:199-213]()

## Summary Management

The `SummaryManager` class handles TensorBoard summary writing with support for hierarchical directory structures and conditional writing.

```mermaid
graph TB
    subgraph "Summary Writing Flow"
        SummaryManager["SummaryManager"]
        summary_writer["summary_writer(relative_path)"]
        write_summaries["write_summaries(summary_dict)"]
        flush["flush()"]
    end
    
    subgraph "Summary Writers"
        train_writer["Training Summaries"]
        eval_writer["Evaluation Summaries"]
        nested_writer["Nested Directories"]
    end
    
    SummaryManager --> summary_writer
    summary_writer --> write_summaries
    write_summaries --> flush
    
    summary_writer --> train_writer
    summary_writer --> eval_writer
    summary_writer --> nested_writer
```

### Summary Directory Structure

The `SummaryManager` supports nested dictionary structures that create hierarchical summary directories:

```python
# Example nested summary structure
{
    "dataset1": {
        "loss": loss1,
        "accuracy": accuracy1
    },
    "dataset2": {
        "loss": loss2,
        "accuracy": accuracy2
    }
}
```

This creates separate subdirectories `dataset1/` and `dataset2/` with their respective metrics.

**Sources**: [orbit/utils/summary_manager.py:24-113](), [orbit/controller.py:226-244]()

## Integration with tf.distribute

Orbit seamlessly integrates with TensorFlow's distribution strategies through the `Controller` and standard runner classes.

```mermaid
graph TB
    subgraph "Distribution Strategy Integration"
        strategy["tf.distribute.Strategy"]
        distributed_dataset["DistributedDataset"]
        cross_replica_context["Cross-replica Context"]
        replica_context["Replica Context"]
    end
    
    subgraph "Orbit Components"
        Controller["Controller"]
        StandardTrainer["StandardTrainer"]
        train_step["train_step()"]
        strategy_run["strategy.run()"]
    end
    
    strategy --> Controller
    strategy --> distributed_dataset
    distributed_dataset --> StandardTrainer
    StandardTrainer --> train_step
    train_step --> strategy_run
    strategy_run --> replica_context
    train_step --> cross_replica_context
```

### Key Integration Points

1. **Strategy Scope**: The `Controller` uses the distribution strategy scope for checkpoint operations
2. **Distributed Datasets**: Training and evaluation datasets are distributed using `strategy.distribute_datasets_from_function`
3. **Cross-replica Context**: `train_step` and `eval_step` methods run in cross-replica context for maximum flexibility
4. **Global Step Management**: Global step variables use `tf.VariableAggregation.ONLY_FIRST_REPLICA` for consistency

**Sources**: [orbit/controller.py:210-211](), [orbit/controller.py:457-464](), [orbit/utils/common.py:22-44](), [orbit/utils/common.py:47-91]()

## Utility Functions

Orbit provides several utility functions for common training loop operations:

| Function | Purpose | Location |
|----------|---------|----------|
| `create_global_step()` | Creates properly configured global step variable | [orbit/utils/common.py:22-44]() |
| `make_distributed_dataset()` | Helper for creating distributed datasets | [orbit/utils/common.py:47-91]() |
| `get_value()` | Converts TensorFlow tensors to NumPy values | [orbit/utils/common.py:93-106]() |
| `EpochHelper` | Manages epoch-based training bookkeeping | [orbit/utils/epoch_helper.py:20-66]() |

**Sources**: [orbit/utils/__init__.py:17-31](), [orbit/utils/common.py:1-106](), [orbit/utils/epoch_helper.py:20-66]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/core/base_task.py](official/core/base_task.py)
- [official/core/base_trainer.py](official/core/base_trainer.py)
- [official/core/base_trainer_test.py](official/core/base_trainer_test.py)
- [official/core/config_definitions.py](official/core/config_definitions.py)
- [official/core/exp_factory.py](official/core/exp_factory.py)
- [official/core/input_reader.py](official/core/input_reader.py)
- [official/core/registry.py](official/core/registry.py)
- [official/core/registry_test.py](official/core/registry_test.py)
- [official/core/task_factory.py](official/core/task_factory.py)
- [official/core/train_lib.py](official/core/train_lib.py)
- [official/core/train_lib_test.py](official/core/train_lib_test.py)
- [official/core/train_utils.py](official/core/train_utils.py)
- [official/core/train_utils_test.py](official/core/train_utils_test.py)
- [official/modeling/hyperparams/base_config.py](official/modeling/hyperparams/base_config.py)
- [official/modeling/hyperparams/base_config_test.py](official/modeling/hyperparams/base_config_test.py)
- [official/projects/basnet/configs/basnet.py](official/projects/basnet/configs/basnet.py)
- [official/projects/deepmac_maskrcnn/configs/deep_mask_head_rcnn.py](official/projects/deepmac_maskrcnn/configs/deep_mask_head_rcnn.py)
- [official/projects/labse/config_labse.py](official/projects/labse/config_labse.py)
- [official/utils/testing/mock_task.py](official/utils/testing/mock_task.py)
- [official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml](official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml)
- [official/vision/dataloaders/input_reader.py](official/vision/dataloaders/input_reader.py)

</details>



## Purpose and Scope

The Configuration System provides a type-safe, dataclass-based framework for defining, registering, overriding, and managing experiment parameters across all official TensorFlow models. It enables structured configuration of models, datasets, training loops, and runtime settings through a hierarchical design that supports YAML/JSON serialization, command-line overrides, and factory-based registration.

This document covers the configuration abstractions, the factory pattern for experiment and task registration, and the override mechanisms. For information about how configurations are consumed by the training loop, see [Task and Trainer Architecture](#2.1). For details on the Orbit training framework that uses these configurations, see [Orbit Training Library](#2.3).

---

## Configuration Hierarchy

The configuration system follows a hierarchical structure where `ExperimentConfig` serves as the top-level container for all experiment parameters.

```mermaid
graph TB
    ExperimentConfig["ExperimentConfig<br/>(config_definitions.py)"]
    
    ExperimentConfig --> TaskConfig["TaskConfig"]
    ExperimentConfig --> TrainerConfig["TrainerConfig"]
    ExperimentConfig --> RuntimeConfig["RuntimeConfig"]
    
    TaskConfig --> ModelConfig["model: Config"]
    TaskConfig --> TrainData["train_data: DataConfig"]
    TaskConfig --> ValidationData["validation_data: DataConfig"]
    TaskConfig --> InitCheckpoint["init_checkpoint: str"]
    TaskConfig --> DPConfig["differential_privacy_config"]
    
    TrainerConfig --> OptimizerConfig["optimizer_config:<br/>OptimizationConfig"]
    TrainerConfig --> TrainSteps["train_steps: int"]
    TrainerConfig --> ValidationSteps["validation_steps: int"]
    TrainerConfig --> CheckpointInterval["checkpoint_interval: int"]
    TrainerConfig --> BestCheckpoint["best_checkpoint_*"]
    
    RuntimeConfig --> DistStrategy["distribution_strategy: str"]
    RuntimeConfig --> MixedPrecision["mixed_precision_dtype: str"]
    RuntimeConfig --> TPU["tpu: str"]
    RuntimeConfig --> NumGPUs["num_gpus: int"]
    RuntimeConfig --> XLA["enable_xla: bool"]
    
    DataConfig["DataConfig"]
    DataConfig --> InputPath["input_path: str | Config"]
    DataConfig --> TFDSName["tfds_name: str | Config"]
    DataConfig --> BatchSize["global_batch_size: int"]
    DataConfig --> IsTraining["is_training: bool"]
    DataConfig --> Sharding["sharding: bool"]
    DataConfig --> TFDataService["tf_data_service_*"]
    
    TrainData --> DataConfig
    ValidationData --> DataConfig
```

**Sources**: [official/core/config_definitions.py:27-313]()

---

## Base Configuration Class

The `Config` class in `official.modeling.hyperparams.base_config` provides the foundation for all configuration objects in the repository. It extends `ParamsDict` with dataclass semantics and YAML/JSON serialization support.

### Core Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Dataclass Integration** | Uses Python dataclasses with type annotations | [official/modeling/hyperparams/base_config.py:71-103]() |
| **Nested Structures** | Automatically converts nested dicts to Config objects | [official/modeling/hyperparams/base_config.py:137-163]() |
| **Type Safety** | Validates types based on annotations | [official/modeling/hyperparams/base_config.py:178-224]() |
| **Serialization** | YAML/JSON export via `as_dict()` | [official/modeling/hyperparams/base_config.py:315-324]() |
| **Immutability** | Can be locked to prevent changes | [official/modeling/hyperparams/base_config.py:276-279]() |
| **Override Mechanism** | Hierarchical override of nested values | [official/modeling/hyperparams/base_config.py:281-314]() |

### Config Class Design

```mermaid
graph TB
    Config["base_config.Config<br/>(ParamsDict subclass)"]
    
    Config --> ClassMethods["<b>Class Methods</b>"]
    Config --> InstanceMethods["<b>Instance Methods</b>"]
    Config --> SpecialAttrs["<b>Special Attributes</b>"]
    
    ClassMethods --> GetAnnotations["_get_annotations():<br/>Extract type hints"]
    ClassMethods --> GetSubconfigType["_get_subconfig_type():<br/>Determine field types"]
    ClassMethods --> FromYAML["from_yaml():<br/>Load from file"]
    ClassMethods --> FromArgs["from_args():<br/>Build from arguments"]
    
    InstanceMethods --> Override["override():<br/>Update nested values"]
    InstanceMethods --> AsDict["as_dict():<br/>Export to dict"]
    InstanceMethods --> Replace["replace():<br/>Create modified copy"]
    InstanceMethods --> Validate["validate():<br/>Check restrictions"]
    InstanceMethods --> Lock["lock():<br/>Prevent modifications"]
    
    SpecialAttrs --> BUILDER["_BUILDER:<br/>Bound class/function"]
    SpecialAttrs --> ImmutableTypes["IMMUTABLE_TYPES:<br/>str, int, float, bool, None"]
    SpecialAttrs --> SequenceTypes["SEQUENCE_TYPES:<br/>list, tuple"]
```

**Sources**: [official/modeling/hyperparams/base_config.py:71-359]()

### Type Annotation Processing

The configuration system uses type annotations to determine how to construct and validate nested configuration objects:

```mermaid
graph LR
    Annotation["Field Type<br/>Annotation"]
    
    Annotation --> DirectConfig{"Is subclass<br/>of Config?"}
    Annotation --> OptionalConfig{"Is Optional[Config]?"}
    Annotation --> SequenceConfig{"Is List[Config]<br/>or Tuple[Config]?"}
    
    DirectConfig -->|Yes| UseType["Use annotated<br/>Config type"]
    OptionalConfig -->|Yes| StripOptional["Strip Optional,<br/>use inner type"]
    SequenceConfig -->|Yes| ExtractElement["Extract element<br/>type from sequence"]
    
    StripOptional --> UseType
    ExtractElement --> UseType
    
    DirectConfig -->|No| OptionalConfig
    OptionalConfig -->|No| SequenceConfig
    SequenceConfig -->|No| DefaultConfig["Use base<br/>Config type"]
    
    UseType --> InstantiateConfig["Instantiate with<br/>specific Config type"]
    DefaultConfig --> InstantiateConfig
```

**Sources**: [official/modeling/hyperparams/base_config.py:178-224]()

---

## Standard Configuration Classes

The `config_definitions` module defines standard configuration dataclasses used across all official models.

### DataConfig

`DataConfig` specifies input pipeline parameters for both training and validation datasets:

| Field | Type | Purpose |
|-------|------|---------|
| `input_path` | `str \| Sequence[str] \| Config` | File paths/patterns or dict for dataset mixing |
| `tfds_name` | `str \| Config` | TensorFlow Datasets name |
| `global_batch_size` | `int` | Total batch size across all replicas |
| `is_training` | `bool` | Whether data is for training or evaluation |
| `drop_remainder` | `bool` | Drop incomplete final batch |
| `shuffle_buffer_size` | `int` | Shuffle buffer size |
| `cache` | `bool` | Cache dataset in memory |
| `cycle_length` | `int` | Number of files processed concurrently |
| `sharding` | `bool` | Enable automatic sharding |
| `enable_tf_data_service` | `bool` | Use tf.data service |
| `tf_data_service_address` | `str` | Service URI (e.g., "grpc://...") |
| `seed` | `int` | Random seed for reproducibility |
| `deterministic` | `bool` | Enforce deterministic ordering |

**Sources**: [official/core/config_definitions.py:27-137]()

### RuntimeConfig

`RuntimeConfig` defines hardware and distribution strategy parameters:

| Field | Purpose |
|-------|---------|
| `distribution_strategy` | Strategy type: "mirrored", "tpu", "multi_worker_mirrored" |
| `mixed_precision_dtype` | "float32", "float16", or "bfloat16" |
| `loss_scale` | Loss scaling for mixed precision (dynamic or static) |
| `tpu` | TPU address |
| `num_gpus` | Number of GPUs to use |
| `enable_xla` | Enable XLA compilation |
| `tpu_enable_xla_dynamic_padder` | Handle dynamic shapes in XLA |

**Sources**: [official/core/config_definitions.py:139-208]()

### TrainerConfig

`TrainerConfig` controls the training loop behavior:

| Field | Purpose |
|-------|---------|
| `optimizer_config` | `OptimizationConfig` (optimizer, learning rate, warmup) |
| `train_steps` | Total number of training steps |
| `validation_steps` | Number of evaluation steps (-1 = full dataset) |
| `validation_interval` | Steps between evaluations |
| `steps_per_loop` | Steps per training loop iteration |
| `checkpoint_interval` | Steps between checkpoints |
| `max_to_keep` | Maximum checkpoints to retain |
| `best_checkpoint_export_subdir` | Directory for best checkpoint |
| `best_checkpoint_eval_metric` | Metric to track for best checkpoint |
| `best_checkpoint_metric_comp` | "higher" or "lower" comparison |

**Sources**: [official/core/config_definitions.py:210-286]()

### TaskConfig and ExperimentConfig

```mermaid
graph TB
    subgraph TaskConfig["<b>TaskConfig</b><br/>(config_definitions.py:288-305)"]
        InitCheckpoint["init_checkpoint: str<br/>Pretrained checkpoint path"]
        ModelField["model: Config<br/>Model architecture config"]
        TrainDataTask["train_data: DataConfig"]
        ValidationDataTask["validation_data: DataConfig"]
        TaskName["name: str"]
        DPConfigTask["differential_privacy_config"]
        AllowImageSummary["allow_image_summary: bool"]
    end
    
    subgraph ExperimentConfig["<b>ExperimentConfig</b><br/>(config_definitions.py:307-313)"]
        TaskField["task: TaskConfig"]
        TrainerField["trainer: TrainerConfig"]
        RuntimeField["runtime: RuntimeConfig"]
    end
    
    ExperimentConfig --> TaskConfig
```

**Sources**: [official/core/config_definitions.py:288-313]()

---

## Factory Pattern and Registry

The configuration system uses factory patterns to register and retrieve experiments and tasks. This enables modular, discoverable configurations across the codebase.

### Experiment Factory

The `exp_factory` module maintains a registry of experiment configuration builders:

```mermaid
graph TB
    ExpFactory["exp_factory.py"]
    
    ExpFactory --> Register["@register_config_factory(name)"]
    ExpFactory --> GetConfig["get_exp_config(name)"]
    ExpFactory --> Registry["_REGISTERED_CONFIGS<br/>(global dict)"]
    
    Register -->|Decorator| ConfigBuilder["Config Builder<br/>Function"]
    ConfigBuilder -->|Returns| ExperimentConfig["ExperimentConfig<br/>instance"]
    
    GetConfig -->|Lookup| Registry
    Registry -->|Returns| ConfigBuilder
    
    Examples["<b>Examples</b>"]
    Examples --> MockExp["@register_config_factory('mock')<br/>def mock_experiment()"]
    Examples --> BASNetExp["@register_config_factory('basnet_duts')<br/>def basnet_duts()"]
    Examples --> LaBSEExp["@register_config_factory('labse/train')<br/>def labse_train()"]
```

**Usage Pattern**:
```python
# Registration (in config file)
@exp_factory.register_config_factory('my_experiment')
def my_experiment() -> cfg.ExperimentConfig:
    return cfg.ExperimentConfig(
        task=MyTaskConfig(...),
        trainer=cfg.TrainerConfig(...)
    )

# Retrieval (in training script)
config = exp_factory.get_exp_config('my_experiment')
```

**Sources**: [official/core/exp_factory.py:1-33](), [official/utils/testing/mock_task.py:98-102]()

### Task Factory

The `task_factory` module maps `TaskConfig` subclasses to their corresponding `Task` implementations:

```mermaid
graph TB
    TaskFactory["task_factory.py"]
    
    TaskFactory --> RegisterTask["@register_task_cls(ConfigClass)"]
    TaskFactory --> GetTask["get_task(config, **kwargs)"]
    TaskFactory --> GetTaskCls["get_task_cls(ConfigClass)"]
    TaskFactory --> Registry["_REGISTERED_TASK_CLS<br/>(global dict)"]
    
    RegisterTask -->|Decorator| TaskClass["Task Class<br/>Implementation"]
    TaskClass -->|Implements| BaseTask["base_task.Task"]
    
    GetTask --> ConfigBUILDER{"config.BUILDER<br/>exists?"}
    ConfigBUILDER -->|Yes| UseBUILDER["Use config.BUILDER"]
    ConfigBUILDER -->|No| LookupRegistry["Lookup in registry"]
    
    UseBUILDER --> InstantiateTask["Instantiate Task<br/>with config"]
    LookupRegistry --> Registry --> InstantiateTask
    
    BindDecorator["@base_config.bind(ConfigClass)"]
    BindDecorator -->|Sets| BUILDER["ConfigClass._BUILDER<br/>= TaskClass"]
```

**Registration Approaches**:

1. **Factory Registration**:
```python
@dataclasses.dataclass
class MyTaskConfig(cfg.TaskConfig):
    pass

@task_factory.register_task_cls(MyTaskConfig)
class MyTask(base_task.Task):
    pass
```

2. **Config Binding** (preferred):
```python
@dataclasses.dataclass
class MyTaskConfig(cfg.TaskConfig):
    pass

@base_config.bind(MyTaskConfig)
class MyTask(base_task.Task):
    pass
```

**Sources**: [official/core/task_factory.py:1-71](), [official/modeling/hyperparams/base_config.py:35-58](), [official/utils/testing/mock_task.py:40-46]()

### Generic Registry Utility

Both factories use a common registry utility for hierarchical registration:

```mermaid
graph LR
    Registry["registry.py"]
    
    Registry --> RegisterFn["register(collection, key)<br/>Returns decorator"]
    Registry --> LookupFn["lookup(collection, key)<br/>Returns registered item"]
    
    RegisterFn --> HierarchicalKey["Key: 'model/task/config'<br/>Creates nested dicts"]
    LookupFn --> HierarchicalLookup["Traverses hierarchy:<br/>collection['model']['task']['config']"]
    
    RegisterFn --> Validation["Validates no<br/>duplicate keys"]
    LookupFn --> ErrorHandling["Raises LookupError<br/>if not found"]
```

**Sources**: [official/core/registry.py:1-102]()

---

## Configuration Override System

The override system allows hierarchical modification of configuration values through multiple sources with a defined precedence order.

### Override Flow

```mermaid
graph TB
    Start["Start"]
    
    Start --> BaseExp["1. Base Experiment<br/>get_exp_config(name)"]
    BaseExp --> ConfigFile["2. Config File Override<br/>--config_file=path.yaml"]
    ConfigFile --> RuntimeOverride["3. Runtime Override<br/>--tpu, --tf_data_service"]
    RuntimeOverride --> ParamsOverride["4. Params Override<br/>--params_override='task.model.x=y'"]
    ParamsOverride --> Validate["5. Validate<br/>params.validate()"]
    Validate --> Lock["6. Lock (optional)<br/>params.lock()"]
    
    Lock --> FinalConfig["Final ExperimentConfig"]
    
    subgraph Sources["<b>Override Sources</b>"]
        Flag1["--experiment=name"]
        Flag2["--config_file=file1.yaml,file2.yaml"]
        Flag3["--params_override='key1=val1,key2=val2'"]
        Flag4["--tpu=address"]
        Flag5["--tf_data_service=address"]
    end
```

**Sources**: [official/core/train_utils.py:300-392]()

### ExperimentParser

The `ExperimentParser` class orchestrates the configuration construction process:

```mermaid
graph TB
    Parser["ExperimentParser"]
    
    Parser --> Init["__init__(flags_obj)"]
    Parser --> Parse["parse():<br/>Complete pipeline"]
    
    Parse --> Step1["base_experiment():<br/>Get base config from registry"]
    Step1 --> Step2["parse_config_file():<br/>Override from YAML files"]
    Step2 --> Step3["parse_runtime():<br/>Set TPU address"]
    Step3 --> Step4["parse_data_service():<br/>Set tf.data service"]
    Step4 --> Step5["parse_params_override():<br/>Apply command-line overrides"]
    
    Step5 --> Result["Final<br/>ExperimentConfig"]
    
    FlagObj["Flags Object"]
    FlagObj --> ExperimentName["experiment: str"]
    FlagObj --> ConfigFiles["config_file: List[str]"]
    FlagObj --> TPU["tpu: str"]
    FlagObj --> TFDataService["tf_data_service: str"]
    FlagObj --> ParamsOverrideStr["params_override: str"]
    
    FlagObj --> Parser
```

**Example Usage**:
```python
# Parse configuration from flags
flags_obj = train_utils.ParseConfigOptions(
    experiment='resnet50_imagenet',
    config_file=['custom_config.yaml'],
    params_override='trainer.train_steps=1000,task.model.num_classes=100'
)
parser = train_utils.ExperimentParser(flags_obj)
params = parser.parse()
params.validate()
params.lock()
```

**Sources**: [official/core/train_utils.py:300-392]()

### Override Mechanics

The `override()` method performs deep merging of nested configurations:

```mermaid
graph TB
    Override["config.override(override_dict, is_strict=True)"]
    
    Override --> Iterate["Iterate override_dict items"]
    Iterate --> CheckKey{"Key exists<br/>in config?"}
    
    CheckKey -->|No, is_strict=True| RaiseError["Raise KeyError"]
    CheckKey -->|No, is_strict=False| AddKey["Add new key"]
    CheckKey -->|Yes| CheckType{"Value is<br/>dict/Config?"}
    
    CheckType -->|Yes| RecursiveOverride["Recursively override<br/>nested config"]
    CheckType -->|No| SetValue["Set scalar value"]
    
    AddKey --> ImportConfig["Import value as Config<br/>based on type annotation"]
    RecursiveOverride --> ImportConfig
    SetValue --> Done["Done"]
    ImportConfig --> Done
    
    Restrictions["Restrictions:<br/>- Cannot override reserved keys<br/>- Cannot modify locked configs"]
    Restrictions -.-> Override
```

**Override String Syntax**:
- Comma-separated: `key1=val1,key2=val2`
- Nested access: `task.model.num_classes=100`
- List values: `task.losses.weights=[0.5,0.5]`
- YAML/JSON files: Entire nested structures

**Sources**: [official/modeling/hyperparams/base_config.py:281-314](), [official/core/train_utils.py:365-374]()

---

## Integration with Training Infrastructure

The configuration system integrates seamlessly with the training infrastructure, providing configuration to all components.

### Training Pipeline Integration

```mermaid
graph TB
    ConfigParsing["<b>1. Configuration Parsing</b><br/>train_utils.parse_configuration()"]
    
    ConfigParsing --> Serialize["<b>2. Serialization</b><br/>train_utils.serialize_config()<br/>Save params.yaml"]
    
    Serialize --> TaskCreation["<b>3. Task Creation</b><br/>task_factory.get_task(config.task)"]
    
    TaskCreation --> TrainerCreation["<b>4. Trainer Creation</b><br/>train_utils.create_trainer(config, task)"]
    
    TrainerCreation --> Components["<b>5. Component Building</b>"]
    
    Components --> BuildModel["task.build_model()<br/>Uses config.task.model"]
    Components --> BuildOptimizer["task.create_optimizer()<br/>Uses config.trainer.optimizer_config"]
    Components --> BuildDataset["task.build_inputs()<br/>Uses config.task.train_data"]
    Components --> BuildMetrics["task.build_metrics()<br/>Uses task config"]
    
    BuildModel --> TrainerObj["<b>Trainer Object</b><br/>Contains model, optimizer, datasets"]
    BuildOptimizer --> TrainerObj
    BuildDataset --> TrainerObj
    BuildMetrics --> TrainerObj
    
    TrainerObj --> Controller["<b>6. Orbit Controller</b><br/>train_lib.OrbitExperimentRunner"]
    
    Controller --> Execute["<b>7. Execute Training</b><br/>controller.train() / evaluate()"]
```

**Sources**: [official/core/train_lib.py:34-305](), [official/core/train_utils.py:244-285]()

### Configuration Access Patterns

Components access configuration through multiple pathways:

| Component | Config Access | Usage |
|-----------|---------------|-------|
| **Task** | `self._task_config` | Access model, loss, and data parameters |
| **Trainer** | `self._config` | Access trainer settings and runtime config |
| **InputReader** | Constructor `params` | Build data pipeline from `DataConfig` |
| **Model** | Task config's `model` field | Architecture hyperparameters |
| **Optimizer** | `optimizer_config` | Learning rate, warmup, weight decay |

**Sources**: [official/core/base_task.py:45-66](), [official/core/base_trainer.py:141-241](), [official/core/input_reader.py:221-323]()

### Configuration in Orbit Workflow

```mermaid
graph TB
    ExpRunner["OrbitExperimentRunner"]
    
    ExpRunner --> InitParams["<b>Initialization</b><br/>params: ExperimentConfig"]
    
    InitParams --> CreateTrainer["<b>_build_trainer()</b><br/>Uses params.task, params.trainer"]
    CreateTrainer --> CreateChkptMgr["<b>_maybe_build_checkpoint_manager()</b><br/>Uses params.trainer.max_to_keep"]
    CreateChkptMgr --> CreateController["<b>_build_controller()</b><br/>Uses params.trainer.steps_per_loop"]
    
    CreateController --> ControllerConfig["<b>Controller Config</b>"]
    ControllerConfig --> StepsPerLoop["steps_per_loop:<br/>params.trainer.steps_per_loop"]
    ControllerConfig --> SummaryInterval["summary_interval:<br/>params.trainer.summary_interval"]
    ControllerConfig --> CheckpointInterval["checkpoint_interval:<br/>params.trainer.checkpoint_interval"]
    
    CreateTrainer --> TrainerConfig["<b>Trainer Config</b>"]
    TrainerConfig --> TrainSteps["train_steps:<br/>params.trainer.train_steps"]
    TrainerConfig --> ValidationSteps["validation_steps:<br/>params.trainer.validation_steps"]
    TrainerConfig --> ValidationInterval["validation_interval:<br/>params.trainer.validation_interval"]
    TrainerConfig --> OptimizerSettings["optimizer_config:<br/>params.trainer.optimizer_config"]
    
    ExpRunner --> RunMethod["<b>run() Method</b><br/>Execute based on mode"]
    
    RunMethod --> TrainMode["mode='train':<br/>controller.train(params.trainer.train_steps)"]
    RunMethod --> EvalMode["mode='eval':<br/>controller.evaluate(params.trainer.validation_steps)"]
    RunMethod --> TrainAndEval["mode='train_and_eval':<br/>controller.train_and_evaluate(...)"]
```

**Sources**: [official/core/train_lib.py:57-305]()

---

## Configuration Examples

### Example 1: Simple Mock Task Configuration

```python
# Registration
@exp_factory.register_config_factory('mock')
def mock_experiment() -> cfg.ExperimentConfig:
    return cfg.ExperimentConfig(
        task=MockTaskConfig(),
        trainer=cfg.TrainerConfig(
            optimizer_config=cfg.OptimizationConfig({
                'optimizer': {'type': 'sgd'},
                'learning_rate': {'type': 'constant'}
            }),
            train_steps=1000,
            validation_steps=100
        )
    )

# Usage
config = exp_factory.get_exp_config('mock')
config.override({'trainer.train_steps': 5000})
```

**Sources**: [official/utils/testing/mock_task.py:98-102]()

### Example 2: ImageNet ResNet50 GPU Configuration

This YAML configuration demonstrates a complete experiment setup:

```yaml
# official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml
runtime:
  distribution_strategy: 'mirrored'
  mixed_precision_dtype: 'float16'
  loss_scale: 'dynamic'
  
task:
  model:
    num_classes: 1001
    input_size: [224, 224, 3]
    backbone:
      type: 'resnet'
      resnet:
        model_id: 50
        
  train_data:
    input_path: 'gs://.../train*'
    global_batch_size: 2048
    dtype: 'float16'
    
  validation_data:
    input_path: 'gs://.../valid*'
    global_batch_size: 2048
    dtype: 'float16'
    
trainer:
  train_steps: 56160
  validation_steps: 25
  validation_interval: 625
  optimizer_config:
    optimizer:
      type: 'sgd'
      sgd:
        momentum: 0.9
    learning_rate:
      type: 'stepwise'
      stepwise:
        boundaries: [18750, 37500, 50000]
        values: [0.8, 0.08, 0.008, 0.0008]
```

**Sources**: [official/vision/configs/experiments/image_classification/imagenet_resnet50_gpu.yaml:1-53]()

### Example 3: Programmatic Configuration with Overrides

```python
# Start with base configuration
config = exp_factory.get_exp_config('basnet_duts')

# Override via file
config = hyperparams.override_params_dict(
    config, 
    'custom_config.yaml',
    is_strict=True
)

# Override via string
config.override({
    'trainer': {
        'train_steps': 100000,
        'optimizer_config': {
            'learning_rate': {
                'constant': {'learning_rate': 0.0001}
            }
        }
    },
    'task': {
        'train_data': {
            'global_batch_size': 128
        }
    }
})

# Validate and lock
config.validate()
config.lock()
```

**Sources**: [official/projects/basnet/configs/basnet.py:99-162](), [official/core/train_utils.py:377-392]()

---

## Best Practices

### Configuration Definition

1. **Use dataclasses**: Always define configs as `@dataclasses.dataclass` with proper type annotations
2. **Provide defaults**: Set sensible default values for all fields
3. **Document fields**: Use docstrings and comments to explain parameters
4. **Nest logically**: Group related parameters into sub-configs
5. **Type annotations**: Use `Optional[]`, `List[]`, `Union[]` for precise types

### Factory Registration

1. **Descriptive names**: Use hierarchical names like `"model/dataset/variant"`
2. **Return type hints**: Annotate factory functions with `-> cfg.ExperimentConfig`
3. **Validation**: Include restrictions list in `ExperimentConfig`
4. **Bind configs to tasks**: Use `@base_config.bind()` for automatic task discovery

### Override Usage

1. **Override order**: Base experiment → config files → runtime → params_override
2. **Strict mode**: Use `is_strict=True` to catch typos in override keys
3. **Lock after finalization**: Call `.lock()` after all overrides to prevent accidental changes
4. **Validate before use**: Call `.validate()` to check restrictions

### Integration

1. **Access via properties**: Use trainer/task properties to access config, don't store separately
2. **Immutable after lock**: Don't modify configs after locking
3. **Serialize early**: Save `params.yaml` to model directory for reproducibility
4. **Use factories**: Prefer `exp_factory.get_exp_config()` over manual construction

**Sources**: [official/core/train_utils.py:377-403](), [official/modeling/hyperparams/base_config.py:326-359]()

---

# Page: Natural Language Processing Models

# Natural Language Processing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/nlp/modeling/layers/attention.py](official/nlp/modeling/layers/attention.py)
- [official/nlp/modeling/layers/attention_test.py](official/nlp/modeling/layers/attention_test.py)
- [official/nlp/modeling/layers/masked_softmax.py](official/nlp/modeling/layers/masked_softmax.py)
- [official/nlp/modeling/layers/masked_softmax_test.py](official/nlp/modeling/layers/masked_softmax_test.py)
- [official/nlp/modeling/layers/multi_channel_attention.py](official/nlp/modeling/layers/multi_channel_attention.py)
- [official/nlp/modeling/layers/multi_channel_attention_test.py](official/nlp/modeling/layers/multi_channel_attention_test.py)
- [official/nlp/modeling/layers/position_embedding.py](official/nlp/modeling/layers/position_embedding.py)
- [official/nlp/modeling/layers/position_embedding_test.py](official/nlp/modeling/layers/position_embedding_test.py)
- [official/nlp/modeling/layers/rezero_transformer.py](official/nlp/modeling/layers/rezero_transformer.py)
- [official/nlp/modeling/layers/talking_heads_attention.py](official/nlp/modeling/layers/talking_heads_attention.py)
- [official/nlp/modeling/layers/talking_heads_attention_test.py](official/nlp/modeling/layers/talking_heads_attention_test.py)
- [official/nlp/modeling/layers/transformer.py](official/nlp/modeling/layers/transformer.py)
- [official/nlp/modeling/layers/transformer_scaffold.py](official/nlp/modeling/layers/transformer_scaffold.py)
- [official/nlp/modeling/layers/transformer_scaffold_test.py](official/nlp/modeling/layers/transformer_scaffold_test.py)
- [official/nlp/modeling/layers/transformer_test.py](official/nlp/modeling/layers/transformer_test.py)
- [official/nlp/modeling/models/seq2seq_transformer.py](official/nlp/modeling/models/seq2seq_transformer.py)
- [official/nlp/modeling/models/seq2seq_transformer_test.py](official/nlp/modeling/models/seq2seq_transformer_test.py)

</details>



The NLP subsystem in TensorFlow Model Garden provides a comprehensive suite of transformer-based models and building blocks for natural language understanding and generation tasks. The implementation follows a layered architecture, with reusable transformer components at the foundation, configurable encoder networks in the middle layer, and task-specific models at the top.

This page provides an overview of the NLP models and their organization. For detailed information about specific components, see:
- [Transformer Architecture](#3.1) - Core transformer layers and attention mechanisms
- [Encoder Networks](#3.2) - Pre-trained encoder implementations (BERT, ALBERT, XLNet, etc.)
- [NLP Tasks Framework](#3.3) - Task-specific implementations for classification, QA, and generation
- [NLP Data Processing](#3.4) - Data preprocessing pipelines
- [NLP Layers and Components](#3.5) - Reusable building blocks

For information about the training infrastructure, see [Core Training Framework](#2).

## Architecture Overview

The NLP subsystem is organized in a layered architecture that promotes reusability and modularity. From bottom to top, the layers are:

**Diagram: NLP Subsystem Layered Architecture**

```mermaid
graph TB
    subgraph Layer1["Foundation Layer: Transformer Components"]
        TransformerScaffold["TransformerScaffold<br/>official/nlp/modeling/layers/transformer_scaffold.py"]
        TransformerEncoderBlock["TransformerEncoderBlock<br/>official/nlp/modeling/layers/transformer_encoder_block.py"]
        TransformerDecoderBlock["TransformerDecoderBlock<br/>official/nlp/modeling/layers/transformer.py:157-458"]
        MultiHeadAttention["MultiHeadAttention<br/>tf_keras.layers.MultiHeadAttention"]
        CachedAttention["CachedAttention<br/>official/nlp/modeling/layers/attention.py:26-108"]
    end
    
    subgraph Layer2["Encoder Layer: Pre-trained Models"]
        EncoderScaffold["EncoderScaffold<br/>official/nlp/modeling/networks/encoder_scaffold.py"]
        BertEncoder["BertEncoder<br/>official/nlp/modeling/networks/bert_encoder.py"]
        AlbertEncoder["AlbertEncoder<br/>official/nlp/modeling/networks/albert_encoder.py"]
        XLNetEncoder["XLNetBase<br/>official/nlp/modeling/networks/xlnet_base.py"]
    end
    
    subgraph Layer3["Model Layer: Complete Architectures"]
        Seq2SeqTransformer["Seq2SeqTransformer<br/>official/nlp/modeling/models/seq2seq_transformer.py:31-360"]
        BertClassifier["BertClassifier<br/>official/nlp/modeling/models/bert_classifier.py"]
        BertSpanLabeler["BertSpanLabeler<br/>official/nlp/modeling/models/bert_span_labeler.py"]
    end
    
    subgraph Layer4["Task Layer: Training & Inference"]
        SentencePredictionTask["SentencePredictionTask<br/>official/nlp/tasks/sentence_prediction.py"]
        QuestionAnsweringTask["QuestionAnsweringTask<br/>official/nlp/tasks/question_answering.py"]
        MaskedLMTask["MaskedLMTask<br/>official/nlp/tasks/masked_lm.py"]
    end
    
    TransformerScaffold --> EncoderScaffold
    TransformerEncoderBlock --> BertEncoder
    TransformerEncoderBlock --> AlbertEncoder
    MultiHeadAttention --> TransformerEncoderBlock
    CachedAttention --> TransformerDecoderBlock
    
    EncoderScaffold --> BertEncoder
    BertEncoder --> BertClassifier
    BertEncoder --> BertSpanLabeler
    TransformerDecoderBlock --> Seq2SeqTransformer
    
    BertClassifier --> SentencePredictionTask
    BertSpanLabeler --> QuestionAnsweringTask
    BertEncoder --> MaskedLMTask
```

**Sources:** Based on repository structure analysis, [official/nlp/modeling/layers/transformer_scaffold.py:29-360](), [official/nlp/modeling/models/seq2seq_transformer.py:31-651]()

The importance scores from code analysis indicate the relative significance of each component:
- Transformer layers: 125.03 (highest in NLP)
- Task implementations: 118.98
- Data preprocessing: 108.32
- Encoder scaffold: 82.70
- Encoder configurations: 82.62

## Core Component Overview

### Transformer Building Blocks

The foundation layer provides reusable transformer components that implement the core attention mechanism and feedforward networks. Key classes include:

| Class | Location | Purpose |
|-------|----------|---------|
| `TransformerScaffold` | [official/nlp/modeling/layers/transformer_scaffold.py:29-360]() | Base transformer layer with pluggable attention/FFN |
| `TransformerEncoderBlock` | [official/nlp/modeling/layers/transformer_encoder_block.py]() | Standard encoder block (self-attention + FFN) |
| `TransformerDecoderBlock` | [official/nlp/modeling/layers/transformer.py:157-458]() | Decoder block (self-attention + cross-attention + FFN) |
| `CachedAttention` | [official/nlp/modeling/layers/attention.py:26-108]() | Attention with KV caching for autoregressive decoding |
| `ReZeroTransformer` | [official/nlp/modeling/layers/rezero_transformer.py:31-361]() | Transformer with ReZero residual connections |

These components are designed for maximum flexibility through dependency injection and configuration objects. See [Transformer Architecture](#3.1) for detailed documentation.

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:29-360](), [official/nlp/modeling/layers/transformer.py:157-458](), [official/nlp/modeling/layers/attention.py:26-108]()

### Encoder Networks

The encoder layer provides configurable implementations of popular pre-trained language models. The `EncoderScaffold` class serves as a factory for building different encoder architectures from configuration:

- **BERT**: Bidirectional encoder with masked language modeling
- **ALBERT**: Parameter-efficient BERT variant with factorized embeddings and cross-layer parameter sharing
- **XLNet**: Permutation-based language model with relative positional encoding
- **MobileBERT**: Compressed BERT optimized for mobile deployment

All encoders can be loaded from pre-trained checkpoints and fine-tuned for downstream tasks. See [Encoder Networks](#3.2) for details on each encoder architecture and configuration options.

**Sources:** Inferred from repository structure and Diagram 4 in context

### Task-Specific Models

The model layer combines encoders with task-specific heads to create complete models for:

- **Text Classification**: `BertClassifier` for sentence-level or token-level classification
- **Question Answering**: `BertSpanLabeler` for extractive QA with start/end span prediction
- **Sequence Generation**: `Seq2SeqTransformer` for translation and summarization
- **Masked Language Modeling**: Models for pre-training and domain adaptation

See [NLP Tasks Framework](#3.3) for complete documentation of task implementations.

**Sources:** Inferred from repository structure

## Sequence-to-Sequence Models

The `Seq2SeqTransformer` class provides a complete implementation of the transformer architecture for sequence-to-sequence tasks, supporting both training and inference with beam search.

```mermaid
graph TB
    subgraph "Seq2SeqTransformer Model"
        Embedding["OnDeviceEmbedding<br/>vocab_size → embedding_width"]
        PosEmb["RelativePositionEmbedding<br/>Sinusoidal encoding"]
        
        subgraph "Encoder Stack"
            EncLayer["TransformerEncoder<br/>N encoder layers"]
        end
        
        subgraph "Decoder Stack"
            DecLayer["TransformerDecoder<br/>N decoder layers"]
        end
        
        BeamSearch["beam_search.sequence_beam_search<br/>Inference"]
    end
    
    subgraph "Layer Details"
        EncBlock["TransformerEncoderBlock<br/>Self-attention + FFN"]
        DecBlock["TransformerDecoderBlock<br/>Self-attn + Cross-attn + FFN"]
    end
    
    Embedding --> PosEmb
    PosEmb --> EncLayer
    EncLayer --> DecLayer
    DecLayer --> BeamSearch
    
    EncLayer --> EncBlock
    DecLayer --> DecBlock
```

**Sources:** [official/nlp/modeling/models/seq2seq_transformer.py:31-651]()

### Encoder and Decoder Components

The `TransformerEncoder` creates a stack of `TransformerEncoderBlock` layers, while `TransformerDecoder` creates a stack of `TransformerDecoderBlock` layers. Each decoder block implements three sub-layers:

1. **Self-attention:** Attends to previously generated tokens
2. **Cross-attention:** Attends to encoder outputs  
3. **Feedforward:** Position-wise transformation

The decoder supports flexible attention mechanisms through `self_attention_cls` and `cross_attention_cls` parameters, allowing injection of custom attention implementations.

**Sources:** [official/nlp/modeling/models/seq2seq_transformer.py:362-644]()

### Beam Search Integration

For inference, the model integrates with the `beam_search` module to generate sequences using beam search with length normalization. The implementation supports both padded decoding (for TPU) and dynamic decoding (for GPU/CPU).

**Sources:** [official/nlp/modeling/models/seq2seq_transformer.py:246-263]()

## Position Embeddings

Position information is crucial for transformer models since the attention mechanism is permutation-invariant. The framework provides multiple position embedding strategies:

```mermaid
graph TB
    subgraph "Position Embedding Types"
        PositionEmbedding["PositionEmbedding<br/>Learnable absolute positions"]
        RelativePositionEmbedding["RelativePositionEmbedding<br/>Sinusoidal relative positions"]
        RelativePositionBias["RelativePositionBias<br/>T5-style relative bias"]
    end
    
    subgraph "Usage Patterns"
        AbsolutePattern["Input + Position<br/>BERT-style"]
        RelativePattern["Attention bias<br/>T5-style"]
        SinusoidalPattern["Fixed encoding<br/>Original Transformer"]
    end
    
    PositionEmbedding --> AbsolutePattern
    RelativePositionEmbedding --> SinusoidalPattern
    RelativePositionBias --> RelativePattern
```

**Sources:** [official/nlp/modeling/layers/position_embedding.py:28-308]()

### PositionEmbedding

Provides learnable absolute position embeddings similar to BERT. The embeddings are added to token embeddings and support dynamic sequence lengths up to a maximum length.

### RelativePositionEmbedding

Implements the sinusoidal position encoding from the original "Attention Is All You Need" paper, using sine and cosine functions with geometrically increasing wavelengths.

### RelativePositionBias

Implements T5-style relative position bias that modifies attention scores based on relative distances between positions, using bucketed relative position encodings.

**Sources:** [official/nlp/modeling/layers/position_embedding.py:177-308]()

## Specialized Transformer Variants

### ReZeroTransformer

The `ReZeroTransformer` implements the ReZero residual connection method, replacing layer normalization with learnable scalar parameters that gate the residual connections. This approach can improve training dynamics and gradient flow.

```mermaid
graph LR
    subgraph "ReZero Architecture"
        Input["input_tensor"]
        Attention["attention_layer"]
        FFN["feedforward_layers"]
        AlphaAttn["α_attention<br/>Learnable scalar"]
        AlphaFFN["α_ffn<br/>Learnable scalar"]
        Output["output_tensor"]
    end
    
    Input --> Attention
    Attention --> AlphaAttn
    AlphaAttn --> FFN
    FFN --> AlphaFFN
    AlphaFFN --> Output
    
    Input -.-> Output
```

The ReZero approach can optionally share the same scalar parameter between attention and feedforward layers via the `share_rezero` parameter.

**Sources:** [official/nlp/modeling/layers/rezero_transformer.py:31-361]()

### Masked Softmax Utilities

The `MaskedSoftmax` layer provides efficient masking for attention computations, supporting various masking patterns and normalization axes. This is essential for handling variable-length sequences and implementing causal attention masks.

**Sources:** [official/nlp/modeling/layers/masked_softmax.py:38-86]()

## Model Configuration and Extensibility

The transformer architecture is designed for extensibility through several mechanisms:

| Extension Point | Mechanism | Examples |
|----------------|-----------|----------|
| Attention Type | Class injection via `attention_cls` | `CachedAttention`, `TalkingHeadsAttention` |
| Feedforward Network | Class injection via `feedforward_cls` | Custom feedforward blocks |
| Position Encoding | Separate embedding layers | Absolute, relative, or bias-based |
| Normalization | `norm_first` parameter | Pre-norm vs post-norm |

This modular design allows researchers and practitioners to experiment with different architectural components while maintaining compatibility with the broader training infrastructure.

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:155-204](), [official/nlp/modeling/models/seq2seq_transformer.py:496-567]()

---

# Page: Transformer Architecture

# Transformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/nlp/modeling/layers/attention.py](official/nlp/modeling/layers/attention.py)
- [official/nlp/modeling/layers/attention_test.py](official/nlp/modeling/layers/attention_test.py)
- [official/nlp/modeling/layers/masked_softmax.py](official/nlp/modeling/layers/masked_softmax.py)
- [official/nlp/modeling/layers/masked_softmax_test.py](official/nlp/modeling/layers/masked_softmax_test.py)
- [official/nlp/modeling/layers/multi_channel_attention.py](official/nlp/modeling/layers/multi_channel_attention.py)
- [official/nlp/modeling/layers/multi_channel_attention_test.py](official/nlp/modeling/layers/multi_channel_attention_test.py)
- [official/nlp/modeling/layers/position_embedding.py](official/nlp/modeling/layers/position_embedding.py)
- [official/nlp/modeling/layers/position_embedding_test.py](official/nlp/modeling/layers/position_embedding_test.py)
- [official/nlp/modeling/layers/rezero_transformer.py](official/nlp/modeling/layers/rezero_transformer.py)
- [official/nlp/modeling/layers/talking_heads_attention.py](official/nlp/modeling/layers/talking_heads_attention.py)
- [official/nlp/modeling/layers/talking_heads_attention_test.py](official/nlp/modeling/layers/talking_heads_attention_test.py)
- [official/nlp/modeling/layers/transformer.py](official/nlp/modeling/layers/transformer.py)
- [official/nlp/modeling/layers/transformer_scaffold.py](official/nlp/modeling/layers/transformer_scaffold.py)
- [official/nlp/modeling/layers/transformer_scaffold_test.py](official/nlp/modeling/layers/transformer_scaffold_test.py)
- [official/nlp/modeling/layers/transformer_test.py](official/nlp/modeling/layers/transformer_test.py)
- [official/nlp/modeling/models/seq2seq_transformer.py](official/nlp/modeling/models/seq2seq_transformer.py)
- [official/nlp/modeling/models/seq2seq_transformer_test.py](official/nlp/modeling/models/seq2seq_transformer_test.py)

</details>



This document covers the transformer architecture implementation in the TensorFlow Model Garden NLP modeling library. It focuses on the core transformer components, attention mechanisms, and sequence-to-sequence models that form the foundation for various NLP tasks.

For information about encoder networks built on these transformer components, see [Encoder Networks](#3.2). For task-specific implementations using transformers, see [NLP Tasks Framework](#3.3).

## Core Components

The transformer architecture is implemented through several key components that work together to provide flexible and extensible transformer models.

### Transformer Layer Building Blocks

The core transformer implementation centers around the `TransformerScaffold` class, which provides a customizable foundation for building transformer layers:

```mermaid
graph TB
    subgraph "transformer_scaffold.py"
        TransformerScaffold["TransformerScaffold<br/>line 29<br/>build(), call()"]
    end
    
    subgraph "transformer.py"
        Transformer["Transformer<br/>line 30 (Deprecated)"]
        TransformerDecoderBlock["TransformerDecoderBlock<br/>line 157<br/>build(), call(), common_layers_with_encoder()"]
    end
    
    subgraph "attention.py"
        CachedAttention["CachedAttention<br/>line 26<br/>_update_cache(), call()"]
        MultiHeadAttention["tf_keras.layers.MultiHeadAttention"]
    end
    
    subgraph "position_embedding.py"
        PositionEmbedding["PositionEmbedding<br/>line 28<br/>max_length param"]
        RelativePositionEmbedding["RelativePositionEmbedding<br/>line 98<br/>sinusoidal"]
        RelativePositionBias["RelativePositionBias<br/>line 231<br/>T5-style"]
    end
    
    TransformerScaffold --> MultiHeadAttention
    TransformerDecoderBlock --> CachedAttention
    TransformerDecoderBlock --> MultiHeadAttention
```

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:29-360](), [official/nlp/modeling/layers/transformer.py:30-458](), [official/nlp/modeling/layers/attention.py:26-108](), [official/nlp/modeling/layers/position_embedding.py:28-308]()

The `TransformerScaffold` provides the most flexible interface, allowing custom attention and feedforward implementations through the `attention_cls` and `feedforward_cls` parameters [official/nlp/modeling/layers/transformer_scaffold.py:84-203](). The `build()` method instantiates the attention layer and feedforward block based on the provided configuration [official/nlp/modeling/layers/transformer_scaffold.py:127-256](). The `call()` method implements the standard transformer pattern: attention followed by feedforward layers with residual connections and layer normalization [official/nlp/modeling/layers/transformer_scaffold.py:294-359]().

**Configuration parameters for TransformerScaffold:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `num_attention_heads` | int | Number of attention heads | Required |
| `inner_dim` | int | Feedforward hidden dimension | 768 |
| `attention_cls` | class/instance | Attention layer class or instance | `MultiHeadAttention` |
| `feedforward_cls` | class/instance | Feedforward layer class or instance | None (uses default) |
| `norm_first` | bool | Apply layer norm before sublayers | False |
| `norm_epsilon` | float | Layer normalization epsilon | 1e-12 |

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:84-103]()

### Attention Layer Architecture

The attention system is built on a hierarchy of classes that provide different capabilities:

```mermaid
graph TB
    subgraph "Keras Base"
        BaseAttention["tf_keras.layers.MultiHeadAttention"]
    end
    
    subgraph "attention.py"
        CachedAttention["CachedAttention<br/>line 26<br/>Methods:<br/>_update_cache(key, value, cache, decode_loop_step)<br/>call(query, value, cache, decode_loop_step)"]
    end
    
    subgraph "talking_heads_attention.py"
        TalkingHeadsAttention["TalkingHeadsAttention<br/>line 30<br/>Methods:<br/>_build_attention(qkv_rank)<br/>_compute_attention(...)<br/>Weights: _pre_softmax_weight, _post_softmax_weight"]
    end
    
    subgraph "multi_channel_attention.py"
        MultiChannelAttention["MultiChannelAttention<br/>line 106<br/>call(query, value, context_attention_weights)"]
    end
    
    BaseAttention --> CachedAttention
    BaseAttention --> TalkingHeadsAttention
    BaseAttention --> MultiChannelAttention
```

**Sources:** [official/nlp/modeling/layers/attention.py:26-108](), [official/nlp/modeling/layers/talking_heads_attention.py:30-158](), [official/nlp/modeling/layers/multi_channel_attention.py:106-177]()

The `CachedAttention` class extends the base attention with caching capabilities essential for autoregressive decoding. It implements the `_update_cache()` method [official/nlp/modeling/layers/attention.py:32-55]() that efficiently manages key/value tensors during inference. The method handles two cases: TPU padded decode (using one-hot indexing) and CPU/GPU decode (using concatenation).

**CachedAttention cache structure:**

```python
cache = {
    "key": tf.Tensor([batch_size, seq_length, num_heads, head_size]),
    "value": tf.Tensor([batch_size, seq_length, num_heads, head_size])
}
```

**Sources:** [official/nlp/modeling/layers/attention.py:32-55]()

### Position Embedding Systems

Position encodings are handled through specialized embedding layers:

| Class | Type | Usage |
|-------|------|-------|
| `PositionEmbedding` | Learnable | BERT-style absolute positions |
| `RelativePositionEmbedding` | Sinusoidal | Transformer-style relative encoding |
| `RelativePositionBias` | Bias-based | T5-style relative position bias |

**Sources:** [official/nlp/modeling/layers/position_embedding.py:28-308]()

## Seq2Seq Transformer Architecture

The complete sequence-to-sequence transformer is implemented in the `Seq2SeqTransformer` class, which orchestrates encoder and decoder components:

```mermaid
graph TB
    subgraph "seq2seq_transformer.py"
        Seq2SeqTransformer["Seq2SeqTransformer<br/>line 31<br/>__init__, call(), _parse_inputs()"]
        EmbeddingLookup["self.embedding_lookup<br/>OnDeviceEmbedding<br/>line 82-87"]
        PositionEmb["self.position_embedding<br/>RelativePositionEmbedding<br/>line 90-91"]
        GetSymbolsToLogits["_get_symbols_to_logits_fn()<br/>line 298-359"]
        EmbeddingLinear["_embedding_linear()<br/>line 112-124"]
    end
    
    subgraph "TransformerEncoder"
        EncoderClass["TransformerEncoder<br/>line 362<br/>build(), call()"]
        EncoderLayers["self.encoder_layers[]<br/>TransformerEncoderBlock<br/>line 416-430"]
        EncoderNorm["self.output_normalization<br/>LayerNormalization<br/>line 431-432"]
    end
    
    subgraph "TransformerDecoder" 
        DecoderClass["TransformerDecoder<br/>line 474<br/>build(), call()"]
        DecoderLayers["self.decoder_layers[]<br/>TransformerDecoderBlock<br/>line 548-566"]
        DecoderNorm["self.output_normalization<br/>LayerNormalization<br/>line 567-568"]
    end
    
    subgraph "beam_search module"
        BeamSearch["beam_search.sequence_beam_search<br/>line 247-257"]
    end
    
    Seq2SeqTransformer --> EmbeddingLookup
    Seq2SeqTransformer --> PositionEmb
    Seq2SeqTransformer --> EncoderClass
    Seq2SeqTransformer --> DecoderClass
    Seq2SeqTransformer --> BeamSearch
    
    EncoderClass --> EncoderLayers
    EncoderClass --> EncoderNorm
    
    DecoderClass --> DecoderLayers
    DecoderClass --> DecoderNorm
    
    BeamSearch --> GetSymbolsToLogits
    GetSymbolsToLogits --> EmbeddingLinear
```

**Sources:** [official/nlp/modeling/models/seq2seq_transformer.py:31-651]()

The encoder processes the input sequence through a stack of `TransformerEncoderBlock` layers [official/nlp/modeling/models/seq2seq_transformer.py:414-430](), while the decoder generates output autoregressively using `TransformerDecoderBlock` layers with cross-attention to the encoder output [official/nlp/modeling/models/seq2seq_transformer.py:548-566]().

**Seq2SeqTransformer initialization parameters:**

| Parameter | Type | Description | Line Reference |
|-----------|------|-------------|----------------|
| `vocab_size` | int | Size of vocabulary | 43 |
| `embedding_width` | int | Embedding dimension | 44 |
| `encoder_layer` | TransformerEncoder | Encoder stack | 51 |
| `decoder_layer` | TransformerDecoder | Decoder stack | 52 |
| `padded_decode` | bool | Use padded decode for TPU | 46 |
| `beam_size` | int | Beam search beam size | 49 |
| `alpha` | float | Length normalization strength | 50 |

**Sources:** [official/nlp/modeling/models/seq2seq_transformer.py:42-81]()

### Decoder Block Internal Structure

The `TransformerDecoderBlock` implements the three-sublayer decoder architecture:

```mermaid
graph TD
    Input["inputs[0]<br/>input_tensor"] --> CheckNormFirst{"norm_first?<br/>line 410"}
    
    CheckNormFirst -->|Yes| PreSelfNorm["self.self_attention_layer_norm<br/>line 411"]
    CheckNormFirst -->|No| SelfAttention["self.self_attention<br/>CachedAttention<br/>line 272-281, 412-417"]
    PreSelfNorm --> SelfAttention
    
    SelfAttention --> SelfAttnDropout["self.self_attention_dropout<br/>line 290-291, 418"]
    SelfAttnDropout --> SelfAttnResidual["+ source_tensor<br/>line 420 or 423"]
    Input --> SelfAttnResidual
    
    SelfAttnResidual --> CheckNormFirst2{"norm_first?<br/>line 424"}
    CheckNormFirst2 -->|Yes| PreEncDecNorm["self.encdec_attention_layer_norm<br/>line 426-427"]
    CheckNormFirst2 -->|No| EncDecAttention["self.encdec_attention<br/>MultiHeadAttention<br/>line 299-309, 435"]
    PreEncDecNorm --> EncDecAttention
    
    EncDecAttention --> EncDecDropout["self.encdec_attention_dropout<br/>line 311-312, 437"]
    EncDecDropout --> EncDecResidual["+ source_self_attention_output<br/>line 439 or 442"]
    SelfAttnResidual --> EncDecResidual
    
    EncDecResidual --> FFNorm["self.output_layer_norm<br/>line 443-445"]
    FFNorm --> IntermediateDense["self.intermediate_dense<br/>EinsumDense<br/>line 321-328, 447"]
    IntermediateDense --> IntermediateActivation["self.intermediate_activation_layer<br/>line 329-330, 448-449"]
    IntermediateActivation --> IntermediateDropout["self._intermediate_dropout_layer<br/>line 331-332, 450"]
    IntermediateDropout --> OutputDense["self.output_dense<br/>EinsumDense<br/>line 333-340, 451"]
    OutputDense --> OutputDropout["self.output_dropout<br/>line 341, 452"]
    OutputDropout --> FFResidual["+ source_attention_output<br/>line 454 or 456"]
    EncDecResidual --> FFResidual
    
    FFResidual --> Output["layer_output, cache<br/>line 457"]
```

**Sources:** [official/nlp/modeling/layers/transformer.py:157-458]()

Each decoder block maintains cache state for efficient autoregressive generation [official/nlp/modeling/layers/transformer.py:398-457](). The `call()` method accepts inputs as a list: `[input_tensor, memory, attention_mask, self_attention_mask]` [official/nlp/modeling/layers/transformer.py:398-408]() and returns both the layer output and updated cache [official/nlp/modeling/layers/transformer.py:457]().

**Key methods and attributes:**

| Component | Type | Description |
|-----------|------|-------------|
| `self.self_attention` | CachedAttention | Self-attention with cache support (line 272-281) |
| `self.encdec_attention` | MultiHeadAttention | Cross-attention to encoder (line 299-309) |
| `self.intermediate_dense` | EinsumDense | First FFN projection (line 321-328) |
| `self.output_dense` | EinsumDense | Second FFN projection (line 333-340) |
| `common_layers_with_encoder()` | method | Returns layers shared with encoder (line 391-396) |

**Sources:** [official/nlp/modeling/layers/transformer.py:254-396]()

## Advanced Transformer Features

### Custom Attention Mechanisms

The transformer scaffold supports pluggable attention mechanisms through the `attention_cls` parameter [official/nlp/modeling/layers/transformer_scaffold.py:88-89]():

| Attention Type | Class | File | Key Features |
|----------------|-------|------|--------------|
| Standard | `MultiHeadAttention` | tf_keras.layers | Baseline multi-head attention |
| Cached | `CachedAttention` | attention.py:26 | Key/value caching, `_update_cache()` method |
| Talking Heads | `TalkingHeadsAttention` | talking_heads_attention.py:30 | Linear projections via `_pre_softmax_weight`, `_post_softmax_weight` |
| Multi-Channel | `MultiChannelAttention` | multi_channel_attention.py:106 | Multiple cross-attention streams with `context_attention_weights` |
| ReZero | `ReZeroTransformer` | rezero_transformer.py:31 | ReZero residual connections with trainable `_rezero_a` |

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:84-183](), [official/nlp/modeling/layers/attention.py:26](), [official/nlp/modeling/layers/talking_heads_attention.py:30](), [official/nlp/modeling/layers/multi_channel_attention.py:106](), [official/nlp/modeling/layers/rezero_transformer.py:31]()

**Example usage of custom attention:**

```python
# Using TransformerScaffold with custom attention
layer = TransformerScaffold(
    num_attention_heads=8,
    attention_cls=CachedAttention,  # or TalkingHeadsAttention
    attention_cfg={"dropout": 0.1}  # passed to attention __init__
)
```

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:155-183]()

### Normalization Strategies

The transformer implementation supports different normalization strategies through the `norm_first` parameter:

- **Post-norm (default)**: Layer normalization after attention and feedforward sublayers
- **Pre-norm**: Layer normalization before attention and feedforward sublayers, as used in T5

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:310-359]()

### Beam Search Integration

The `Seq2SeqTransformer` integrates beam search for high-quality sequence generation:

```mermaid
graph TB
    subgraph "Seq2SeqTransformer.call()"
        CheckTargets{"targets is None?<br/>line 205"}
        InitCache["Initialize cache<br/>dict with key/value tensors<br/>line 224-236"]
        CreateInitialIds["initial_ids = tf.zeros([batch_size])<br/>line 215"]
        GetSymbolsToLogitsFn["symbols_to_logits_fn =<br/>_get_symbols_to_logits_fn(max_decode_length)<br/>line 211"]
    end
    
    subgraph "beam_search.sequence_beam_search"
        BeamSearch["sequence_beam_search(<br/>symbols_to_logits_fn,<br/>initial_ids,<br/>initial_cache,<br/>vocab_size,<br/>beam_size,<br/>alpha,<br/>max_decode_length,<br/>eos_id,<br/>padded_decode)<br/>line 247-257"]
    end
    
    subgraph "Output"
        DecodedIds["decoded_ids<br/>[batch, beam_size, length]<br/>line 247"]
        Scores["scores<br/>[batch, beam_size]<br/>line 247"]
        TopSequence["top_decoded_ids = decoded_ids[:, 0, 1:]<br/>top_scores = scores[:, 0]<br/>line 260-261"]
    end
    
    CheckTargets -->|Yes| CreateInitialIds
    CheckTargets -->|Yes| InitCache
    CheckTargets -->|Yes| GetSymbolsToLogitsFn
    CreateInitialIds --> BeamSearch
    InitCache --> BeamSearch
    GetSymbolsToLogitsFn --> BeamSearch
    BeamSearch --> DecodedIds
    BeamSearch --> Scores
    DecodedIds --> TopSequence
    Scores --> TopSequence
```

**Sources:** [official/nlp/modeling/models/seq2seq_transformer.py:205-263]()

**Cache initialization for beam search:**

The cache is initialized as a dictionary where each key is the layer index (as a string) [official/nlp/modeling/models/seq2seq_transformer.py:224-236]():

```python
cache = {
    str(layer): {
        "key": tf.zeros([batch_size, init_decode_length, num_heads, dim_per_head]),
        "value": tf.zeros([batch_size, init_decode_length, num_heads, dim_per_head])
    } for layer in range(self.decoder_layer.num_layers)
}
cache["encoder_outputs"] = encoder_outputs
cache["encoder_decoder_attention_mask"] = attention_mask
```

**Sources:** [official/nlp/modeling/models/seq2seq_transformer.py:224-244]()

The `_get_symbols_to_logits_fn()` method returns a closure that performs a single decode step [official/nlp/modeling/models/seq2seq_transformer.py:298-359](), which is called repeatedly by beam search. The inner function `symbols_to_logits_fn()` handles embedding lookup, position encoding, and decoder layer execution [official/nlp/modeling/models/seq2seq_transformer.py:309-357]().

## Code Organization and Extension Points

### Layer Registration and Serialization

All transformer components are registered as Keras serializable objects for easy configuration and checkpointing:

```python
@tf_keras.utils.register_keras_serializable(package="Text")
class TransformerDecoderBlock(tf_keras.layers.Layer):
```

**Sources:** [official/nlp/modeling/layers/transformer.py:156-157]()

### Configuration Through Gin

Many components support Gin configuration for hyperparameter tuning. Classes decorated with `@gin.configurable` can have their constructor parameters set via Gin config files:

**Gin-configurable transformer components:**

| Class | File | Line |
|-------|------|------|
| `TransformerScaffold` | transformer_scaffold.py | 28-29 |
| `ReZeroTransformer` | rezero_transformer.py | 30-31 |
| `TalkingHeadsAttention` | talking_heads_attention.py | 29-30 |
| `CompiledTransformer` | transformer.py | 148-149 |

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:28-29](), [official/nlp/modeling/layers/rezero_transformer.py:30-31](), [official/nlp/modeling/layers/talking_heads_attention.py:29-30](), [official/nlp/modeling/layers/transformer.py:148-149]()

Example Gin configuration:

```python
# In a .gin config file
TransformerScaffold.num_attention_heads = 12
TransformerScaffold.inner_dim = 3072
TransformerScaffold.norm_first = True
```

### Import Structure

The transformer components are exposed through a clean import hierarchy:

- Core layers available through `official.nlp.modeling.layers`
- Complete models through `official.nlp.modeling.models`
- Network architectures through `official.nlp.modeling.networks`

**Sources:** [official/nlp/modeling/layers/__init__.py:72-77](), [official/nlp/modeling/models/__init__.py:26-27]()

This modular organization allows users to compose custom transformer architectures by selecting appropriate attention mechanisms, position encodings, and layer configurations while maintaining compatibility with the broader TensorFlow Model Garden ecosystem.

---

# Page: Encoder Networks

# Encoder Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/nlp/configs/encoders.py](official/nlp/configs/encoders.py)
- [official/nlp/modeling/layers/masked_lm_test.py](official/nlp/modeling/layers/masked_lm_test.py)
- [official/nlp/modeling/layers/mobile_bert_layers.py](official/nlp/modeling/layers/mobile_bert_layers.py)
- [official/nlp/modeling/layers/mobile_bert_layers_test.py](official/nlp/modeling/layers/mobile_bert_layers_test.py)
- [official/nlp/modeling/models/bert_classifier.py](official/nlp/modeling/models/bert_classifier.py)
- [official/nlp/modeling/models/bert_classifier_test.py](official/nlp/modeling/models/bert_classifier_test.py)
- [official/nlp/modeling/models/bert_pretrainer.py](official/nlp/modeling/models/bert_pretrainer.py)
- [official/nlp/modeling/models/bert_pretrainer_test.py](official/nlp/modeling/models/bert_pretrainer_test.py)
- [official/nlp/modeling/models/bert_span_labeler.py](official/nlp/modeling/models/bert_span_labeler.py)
- [official/nlp/modeling/models/bert_span_labeler_test.py](official/nlp/modeling/models/bert_span_labeler_test.py)
- [official/nlp/modeling/models/bert_token_classifier.py](official/nlp/modeling/models/bert_token_classifier.py)
- [official/nlp/modeling/models/bert_token_classifier_test.py](official/nlp/modeling/models/bert_token_classifier_test.py)
- [official/nlp/modeling/models/dual_encoder.py](official/nlp/modeling/models/dual_encoder.py)
- [official/nlp/modeling/models/dual_encoder_test.py](official/nlp/modeling/models/dual_encoder_test.py)
- [official/nlp/modeling/models/electra_pretrainer.py](official/nlp/modeling/models/electra_pretrainer.py)
- [official/nlp/modeling/models/electra_pretrainer_test.py](official/nlp/modeling/models/electra_pretrainer_test.py)
- [official/nlp/modeling/networks/albert_encoder.py](official/nlp/modeling/networks/albert_encoder.py)
- [official/nlp/modeling/networks/bert_dense_encoder_test.py](official/nlp/modeling/networks/bert_dense_encoder_test.py)
- [official/nlp/modeling/networks/classification.py](official/nlp/modeling/networks/classification.py)
- [official/nlp/modeling/networks/encoder_scaffold.py](official/nlp/modeling/networks/encoder_scaffold.py)
- [official/nlp/modeling/networks/encoder_scaffold_test.py](official/nlp/modeling/networks/encoder_scaffold_test.py)
- [official/nlp/modeling/networks/mobile_bert_encoder.py](official/nlp/modeling/networks/mobile_bert_encoder.py)
- [official/nlp/modeling/networks/mobile_bert_encoder_test.py](official/nlp/modeling/networks/mobile_bert_encoder_test.py)
- [official/nlp/modeling/networks/packed_sequence_embedding.py](official/nlp/modeling/networks/packed_sequence_embedding.py)
- [official/nlp/modeling/networks/packed_sequence_embedding_test.py](official/nlp/modeling/networks/packed_sequence_embedding_test.py)
- [official/nlp/modeling/networks/span_labeling.py](official/nlp/modeling/networks/span_labeling.py)
- [official/projects/edgetpu/nlp/experiments/mobilebert_edgetpu_xxs.yaml](official/projects/edgetpu/nlp/experiments/mobilebert_edgetpu_xxs.yaml)
- [official/projects/edgetpu/nlp/modeling/model_builder.py](official/projects/edgetpu/nlp/modeling/model_builder.py)
- [official/projects/qat/vision/modeling/factory.py](official/projects/qat/vision/modeling/factory.py)
- [official/projects/qat/vision/modeling/factory_test.py](official/projects/qat/vision/modeling/factory_test.py)
- [official/projects/qat/vision/modeling/layers/nn_blocks.py](official/projects/qat/vision/modeling/layers/nn_blocks.py)
- [official/projects/qat/vision/modeling/layers/nn_blocks_test.py](official/projects/qat/vision/modeling/layers/nn_blocks_test.py)
- [official/projects/qat/vision/modeling/layers/nn_layers.py](official/projects/qat/vision/modeling/layers/nn_layers.py)
- [official/projects/qat/vision/modeling/layers/nn_layers_test.py](official/projects/qat/vision/modeling/layers/nn_layers_test.py)
- [official/projects/qat/vision/modeling/segmentation_model.py](official/projects/qat/vision/modeling/segmentation_model.py)
- [official/projects/qat/vision/quantization/helper.py](official/projects/qat/vision/quantization/helper.py)
- [official/projects/qat/vision/quantization/layer_transforms.py](official/projects/qat/vision/quantization/layer_transforms.py)
- [official/vision/modeling/heads/__init__.py](official/vision/modeling/heads/__init__.py)

</details>



## Purpose and Scope

This document describes the encoder network implementations in the NLP modeling system. Encoder networks are transformer-based models that convert input token sequences into contextualized representations. This page covers:

- The `EncoderScaffold` abstraction for building flexible encoder architectures
- Configuration dataclasses for all encoder types (BERT, ALBERT, XLNet, MobileBERT, BigBird, and variants)
- The `build_encoder()` factory function that instantiates encoders from configurations
- Architecture-specific implementations and their key differences

For information about the underlying transformer layers and attention mechanisms, see [Transformer Architecture](#3.1). For how encoders are used within task-specific models, see [NLP Tasks Framework](#3.3).

Sources: [official/nlp/configs/encoders.py:1-776](), [official/nlp/modeling/networks/encoder_scaffold.py:1-397]()

## Architecture Overview

The encoder system is organized around a flexible configuration-driven design. All encoder types share a common interface but differ in their internal architectures and parameters.

### Encoder Configuration Hierarchy

```mermaid
graph TB
    EncoderConfig["EncoderConfig<br/>(OneOfConfig)"]
    
    EncoderConfig --> BertConfig["BertEncoderConfig<br/>vocab_size, hidden_size<br/>num_layers, num_attention_heads"]
    EncoderConfig --> AlbertConfig["AlbertEncoderConfig<br/>embedding_width<br/>parameter sharing"]
    EncoderConfig --> MobileBertConfig["MobileBertEncoderConfig<br/>intra_bottleneck_size<br/>mobile-optimized"]
    EncoderConfig --> XLNetConfig["XLNetEncoderConfig<br/>memory_length<br/>relative attention"]
    EncoderConfig --> BigBirdConfig["BigBirdEncoderConfig<br/>num_rand_blocks, block_size<br/>sparse attention"]
    EncoderConfig --> OtherConfigs["KernelEncoderConfig<br/>FNetEncoderConfig<br/>SparseMixerEncoderConfig<br/>..."]
    
    BertConfig --> BuildEncoder["build_encoder()"]
    AlbertConfig --> BuildEncoder
    MobileBertConfig --> BuildEncoder
    XLNetConfig --> BuildEncoder
    BigBirdConfig --> BuildEncoder
    OtherConfigs --> BuildEncoder
    
    BuildEncoder --> Networks["Encoder Networks<br/>BertEncoder<br/>AlbertEncoder<br/>MobileBERTEncoder<br/>XLNetBase<br/>..."]
```

**Configuration System**

The `EncoderConfig` class uses the `OneOfConfig` pattern to represent a choice among different encoder architectures. Each encoder type has its own configuration dataclass:

| Encoder Type | Config Class | Key Parameters | Use Case |
|--------------|--------------|----------------|----------|
| BERT | `BertEncoderConfig` | `hidden_size`, `num_layers`, `num_attention_heads` | General-purpose encoder |
| ALBERT | `AlbertEncoderConfig` | `embedding_width`, parameter sharing | Parameter-efficient variant |
| MobileBERT | `MobileBertEncoderConfig` | `intra_bottleneck_size`, `num_blocks` | Mobile/edge deployment |
| XLNet | `XLNetEncoderConfig` | `memory_length`, `two_stream` | Permutation language modeling |
| BigBird | `BigBirdEncoderConfig` | `num_rand_blocks`, `block_size` | Long-sequence processing |
| Kernel | `KernelEncoderConfig` | `feature_transform`, `num_random_features` | Linearized attention |
| FNet | `FNetEncoderConfig` | `use_fft`, `attention_layers` | FFT-based mixing |

Sources: [official/nlp/configs/encoders.py:33-362](), [official/nlp/configs/encoders.py:364-419]()

## EncoderScaffold: Flexible Encoder Construction

The `EncoderScaffold` class provides a flexible framework for building transformer-based encoders with customizable components.

### EncoderScaffold Architecture

```mermaid
graph TB
    subgraph Inputs
        WordIDs["input_word_ids"]
        Mask["input_mask"]
        TypeIDs["input_type_ids"]
    end
    
    subgraph "Embedding Layer (Optional Custom)"
        EmbeddingCls["embedding_cls<br/>(custom or default)"]
        WordEmbed["OnDeviceEmbedding<br/>vocab_size → hidden_size"]
        PosEmbed["PositionEmbedding<br/>max_seq_length"]
        TypeEmbed["OnDeviceEmbedding<br/>type_vocab_size"]
        EmbSum["Add"]
        EmbNorm["LayerNormalization"]
        EmbDrop["Dropout"]
        
        EmbeddingCls -.custom.-> Embeddings
        WordIDs --> WordEmbed
        WordEmbed --> EmbSum
        PosEmbed --> EmbSum
        TypeIDs --> TypeEmbed
        TypeEmbed --> EmbSum
        EmbSum --> EmbNorm
        EmbNorm --> EmbDrop
        EmbDrop --> Embeddings["embeddings"]
    end
    
    subgraph "Attention Mask"
        MaskCls["mask_cls<br/>(SelfAttentionMask or custom)"]
        Embeddings --> MaskCls
        Mask --> MaskCls
        MaskCls --> AttentionMask["attention_mask<br/>[B, S, S]"]
    end
    
    subgraph "Hidden Layers (Stacked)"
        Hidden1["hidden_cls instance 1<br/>(Transformer or custom)"]
        Hidden2["hidden_cls instance 2"]
        HiddenN["hidden_cls instance N"]
        
        Embeddings --> Hidden1
        AttentionMask --> Hidden1
        Hidden1 --> Hidden2
        AttentionMask --> Hidden2
        Hidden2 --> HiddenN
        AttentionMask --> HiddenN
        HiddenN --> SequenceOut["sequence_output<br/>[B, S, H]"]
    end
    
    subgraph "Pooling"
        LayerNorm["layer_norm_before_pooling<br/>(optional)"]
        FirstToken["first_token = output[:, 0, :]"]
        PoolerDense["pooler_layer<br/>Dense(units=pooled_output_dim)<br/>activation=tanh"]
        
        SequenceOut --> LayerNorm
        LayerNorm --> FirstToken
        FirstToken --> PoolerDense
        PoolerDense --> PooledOut["pooled_output<br/>[B, H]"]
    end
    
    subgraph "Outputs"
        DictOut["dict_outputs=True:<br/>{sequence_output, pooled_output,<br/>encoder_outputs}"]
        ListOut["dict_outputs=False:<br/>[sequence_output, pooled_output]<br/>or [all_layers, pooled_output]"]
        
        SequenceOut --> DictOut
        PooledOut --> DictOut
        SequenceOut --> ListOut
        PooledOut --> ListOut
    end
```

**Key Components**

The `EncoderScaffold` constructor accepts the following parameters to customize the encoder:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `embedding_cls` | `Optional[Layer/class]` | Custom embedding network (if None, uses default) |
| `embedding_cfg` | `Optional[dict]` | Configuration for embedding layer |
| `hidden_cls` | `Layer/class/list` | Hidden layer class (default: `Transformer`) |
| `hidden_cfg` | `Optional[dict]` | Configuration for hidden layers |
| `num_hidden_instances` | `int` | Number of stacked hidden layers |
| `mask_cls` | `Layer/class` | Mask generation layer (default: `SelfAttentionMask`) |
| `mask_cfg` | `Optional[dict]` | Configuration for mask layer |
| `pooled_output_dim` | `int` | Dimension of pooled output |
| `pooler_layer_initializer` | `Initializer` | Initializer for pooler dense layer |
| `return_all_layer_outputs` | `bool` | Whether to return all layer outputs |
| `dict_outputs` | `bool` | Whether to return outputs as dictionary |

Sources: [official/nlp/modeling/networks/encoder_scaffold.py:30-130](), [official/nlp/modeling/networks/encoder_scaffold.py:143-196]()

### Default Embedding Implementation

When `embedding_cls` is not provided, `EncoderScaffold` creates a standard BERT-style embedding:

```mermaid
graph LR
    WordIDs["input_word_ids<br/>[B, S]"]
    Mask["input_mask<br/>[B, S]"]
    TypeIDs["input_type_ids<br/>[B, S]"]
    
    WordIDs --> OnDeviceEmbed["OnDeviceEmbedding<br/>vocab_size → hidden_size"]
    OnDeviceEmbed --> WordEmbed["word_embeddings<br/>[B, S, H]"]
    
    WordEmbed --> PositionEmbed["PositionEmbedding<br/>max_seq_length"]
    PositionEmbed --> PosEmbed["position_embeddings<br/>[B, S, H]"]
    
    TypeIDs --> TypeOnDevice["OnDeviceEmbedding<br/>type_vocab_size → hidden_size"]
    TypeOnDevice --> TypeEmbed["type_embeddings<br/>[B, S, H]"]
    
    WordEmbed --> Add["Add"]
    PosEmbed --> Add
    TypeEmbed --> Add
    Add --> Sum["sum<br/>[B, S, H]"]
    
    Sum --> LayerNorm["LayerNormalization<br/>epsilon=1e-12"]
    LayerNorm --> Dropout["Dropout<br/>rate=dropout_rate"]
    Dropout --> Embeddings["embeddings<br/>[B, S, H]"]
    
    Mask --> MaskLayer["SelfAttentionMask"]
    Embeddings --> MaskLayer
    MaskLayer --> AttMask["attention_mask<br/>[B, S, S]"]
```

Sources: [official/nlp/modeling/networks/encoder_scaffold.py:146-196]()

## Encoder Factory Function

The `build_encoder()` function instantiates encoder networks from configurations.

### Build Flow

```mermaid
graph TB
    Config["EncoderConfig<br/>type='bert', 'albert', etc."]
    
    Config --> CheckBypass{"bypass_config?"}
    CheckBypass -->|Yes| DirectCls["encoder_cls()"]
    CheckBypass -->|No| CheckType{"config.type?"}
    
    CheckType -->|"'any'"| CustomBuilder["encoder_cfg.BUILDER(encoder_cfg)"]
    
    CheckType -->|"'bert' or 'bert_v2'"| BertPath["BertEncoder/BertEncoderV2"]
    CheckType -->|"'albert'"| AlbertPath["AlbertEncoder"]
    CheckType -->|"'mobilebert'"| MobileBertPath["MobileBERTEncoder"]
    CheckType -->|"'xlnet'"| XLNetPath["XLNetBase"]
    CheckType -->|"'bigbird'"| BigBirdCheck{"use_gradient_checkpointing?"}
    CheckType -->|"'funnel'"| FunnelPath["FunnelTransformerEncoder"]
    CheckType -->|"'kernel'"| KernelPath["EncoderScaffold<br/>with KernelAttention"]
    CheckType -->|"other types"| OtherPaths["FNet, SparseMixer, etc."]
    
    BigBirdCheck -->|Yes| BigBirdOld["BigBirdEncoder<br/>(legacy)"]
    BigBirdCheck -->|No| BigBirdNew["EncoderScaffold<br/>with BigBirdAttention"]
    
    subgraph "EncoderScaffold Usage"
        ScaffoldConfigs["embedding_cfg, hidden_cfg"]
        ScaffoldBuild["EncoderScaffold(**kwargs)"]
        ScaffoldConfigs --> ScaffoldBuild
    end
    
    KernelPath --> ScaffoldBuild
    BigBirdNew --> ScaffoldBuild
    
    BertPath --> ReturnEncoder["Return encoder instance"]
    AlbertPath --> ReturnEncoder
    MobileBertPath --> ReturnEncoder
    XLNetPath --> ReturnEncoder
    BigBirdOld --> ReturnEncoder
    BigBirdNew --> ReturnEncoder
    FunnelPath --> ReturnEncoder
    ScaffoldBuild --> ReturnEncoder
    OtherPaths --> ReturnEncoder
    CustomBuilder --> ReturnEncoder
    DirectCls --> ReturnEncoder
```

**Function Signature**

```python
def build_encoder(
    config: EncoderConfig,
    embedding_layer: Optional[tf_keras.layers.Layer] = None,
    encoder_cls=None,
    bypass_config: bool = False
) -> Union[tf_keras.Model, tf_keras.layers.Layer]
```

Sources: [official/nlp/configs/encoders.py:364-419](), [official/nlp/configs/encoders.py:428-776]()

## Specific Encoder Implementations

### BERT Encoder

**Architecture**: Standard transformer encoder with multi-head self-attention and feed-forward layers.

**Key Configuration Parameters**:

```python
@dataclasses.dataclass
class BertEncoderConfig:
    vocab_size: int = 30522              # Vocabulary size
    hidden_size: int = 768               # Hidden dimension
    num_layers: int = 12                 # Number of transformer layers
    num_attention_heads: int = 12        # Number of attention heads
    intermediate_size: int = 3072        # FFN intermediate size
    hidden_activation: str = "gelu"      # Activation function
    dropout_rate: float = 0.1            # Dropout rate
    attention_dropout_rate: float = 0.1  # Attention dropout
    max_position_embeddings: int = 512   # Max sequence length
    type_vocab_size: int = 2             # Segment type count
    initializer_range: float = 0.02      # Weight initialization stddev
    embedding_size: Optional[int] = None # Factorized embedding size
    norm_first: bool = False             # Pre-LN vs Post-LN
```

**Instantiation**: The `build_encoder()` function creates either `BertEncoder` or `BertEncoderV2` based on the `type` field ('bert' or 'bert_v2').

Sources: [official/nlp/configs/encoders.py:33-53](), [official/nlp/configs/encoders.py:749-776]()

### ALBERT Encoder

**Architecture**: ALBERT uses parameter sharing across layers and factorized embeddings to reduce model size.

**Key Differences from BERT**:
- `embedding_width`: Separate embedding dimension (typically smaller than `hidden_size`)
- Parameter sharing: All transformer layers share the same weights
- Factorized embeddings: Vocabulary embeddings project to `embedding_width`, then to `hidden_size`

**Configuration**:

```python
@dataclasses.dataclass
class AlbertEncoderConfig:
    vocab_size: int = 30000
    embedding_width: int = 128        # Embedding dimension (< hidden_size)
    hidden_size: int = 768
    num_layers: int = 12              # Layers share parameters
    # ... other parameters similar to BERT
```

**Instantiation**: [official/nlp/configs/encoders.py:450-465]()

Sources: [official/nlp/configs/encoders.py:139-153](), [official/nlp/configs/encoders.py:450-465]()

### MobileBERT Encoder

**Architecture**: Optimized for mobile and edge devices with bottleneck structures and inverted bottleneck feed-forward networks.

```mermaid
graph TB
    subgraph "MobileBERT Block"
        Input["input<br/>[B, S, hidden_size]"]
        
        Input --> BottleneckIn["Bottleneck Input<br/>hidden_size → intra_bottleneck_size"]
        BottleneckIn --> NormIn["NoNorm/LayerNorm"]
        
        NormIn --> KQBottleneck["Key-Query Bottleneck<br/>(optional, shared)"]
        NormIn --> Attention["Multi-Head Attention<br/>intra_bottleneck_size"]
        KQBottleneck --> Attention
        
        Attention --> NormAtt["NoNorm/LayerNorm"]
        NormAtt --> FFNStack["Stacked FFN Blocks<br/>num_feedforward_networks"]
        
        FFNStack --> BottleneckOut["Bottleneck Output<br/>intra_bottleneck_size → hidden_size"]
        BottleneckOut --> NormOut["NoNorm/LayerNorm"]
        
        Input --> Residual["Residual Connection"]
        NormOut --> Residual
        Residual --> Output["output<br/>[B, S, hidden_size]"]
    end
```

**Key Configuration Parameters**:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `word_embed_size` | 128 | Small embedding size |
| `intra_bottleneck_size` | 1024 | Bottleneck dimension |
| `num_blocks` | 24 | More layers, but smaller |
| `hidden_size` | 512 | Main hidden dimension |
| `use_bottleneck_attention` | False | Attention input source |
| `key_query_shared_bottleneck` | False | Share K/Q projections |
| `num_feedforward_networks` | 1 | Stacked FFN count |
| `normalization_type` | "layer_norm" | "no_norm" for student, "layer_norm" for teacher |

**Embedding Layer**: MobileBERT uses a specialized `MobileBertEmbedding` that concatenates word embeddings from adjacent positions for trigram-like features.

Sources: [official/nlp/configs/encoders.py:83-136](), [official/nlp/modeling/networks/mobile_bert_encoder.py:23-214](), [official/nlp/modeling/layers/mobile_bert_layers.py:70-168]()

### XLNet Encoder

**Architecture**: Autoregressive encoder using permutation language modeling and two-stream self-attention.

**Key Configuration Parameters**:

```python
@dataclasses.dataclass
class XLNetEncoderConfig:
    vocab_size: int = 32000
    num_layers: int = 24
    hidden_size: int = 1024
    num_attention_heads: int = 16
    head_size: int = 64                # Explicit head dimension
    memory_length: int = 0             # Cached memory length
    reuse_length: int = 0              # Reusable segment length
    two_stream: bool = False           # Enable two-stream attention
    attention_type: str = "bi"         # "bi" or "uni"
    use_cls_mask: bool = False         # Mask CLS token in attention
```

**Unique Features**:
- Relative positional encoding (not absolute)
- Two-stream attention for target-aware representations
- Memory caching for longer context

Sources: [official/nlp/configs/encoders.py:229-251](), [official/nlp/configs/encoders.py:614-635]()

### BigBird Encoder

**Architecture**: Sparse attention mechanism for long sequences using random, window, and global attention.

**Attention Pattern**:

```mermaid
graph LR
    subgraph "BigBird Attention Blocks"
        Global["Global Tokens<br/>(CLS, SEP)"]
        Window["Sliding Window<br/>block_size"]
        Random["Random Blocks<br/>num_rand_blocks"]
    end
    
    Input["Input Sequence<br/>max_position_embeddings"] --> Blocks["Divide into blocks<br/>block_size=64"]
    
    Blocks --> Global
    Blocks --> Window
    Blocks --> Random
    
    Global --> Attention["Sparse Attention<br/>O(n) complexity"]
    Window --> Attention
    Random --> Attention
    
    Attention --> Output["Output<br/>[B, S, H]"]
```

**Configuration**:

```python
@dataclasses.dataclass
class BigBirdEncoderConfig:
    vocab_size: int = 50358
    hidden_size: int = 768
    num_layers: int = 12
    num_attention_heads: int = 12
    max_position_embeddings: int = 4096    # Long sequences
    num_rand_blocks: int = 3               # Random attention blocks
    block_size: int = 64                   # Block size for sparse attention
    use_gradient_checkpointing: bool = False
```

**Implementation**: BigBird can use either the legacy `BigBirdEncoder` or `EncoderScaffold` with `BigBirdAttention` and `BigBirdMasks` components.

Sources: [official/nlp/configs/encoders.py:156-175](), [official/nlp/configs/encoders.py:467-531]()

### Other Encoder Variants

**Kernel Encoder**: Uses linearized attention with random feature approximation.
- Key parameter: `feature_transform` (e.g., "exp"), `num_random_features`
- Built using `EncoderScaffold` with `KernelAttention` layer

**FNet Encoder**: Replaces some/all attention layers with FFT-based mixing.
- Key parameters: `use_fft`, `attention_layers` (which layers keep attention)

**SparseMixer Encoder**: Mixture-of-experts (MoE) architecture with sparse attention.
- Key parameters: `moe_layers`, `attention_layers`, `num_experts`

**Funnel Encoder**: Progressive downsampling via pooling between layers.
- Key parameters: `pool_type`, `pool_stride`, `unpool_length`

**Reuse Encoder**: Attention reuse across layers for efficiency.
- Key parameters: `reuse_attention`, `use_relative_pe`

Sources: [official/nlp/configs/encoders.py:178-320](), [official/nlp/configs/encoders.py:533-747]()

## Encoder Comparison Matrix

| Feature | BERT | ALBERT | MobileBERT | XLNet | BigBird |
|---------|------|--------|------------|-------|---------|
| **Parameter Efficiency** | Baseline | High (sharing) | Medium (bottleneck) | Low | Medium |
| **Memory Efficiency** | Baseline | High | High | Low | Medium |
| **Max Sequence Length** | 512 | 512 | 512 | 512+ | 4096+ |
| **Attention Type** | Full | Full | Full | Relative | Sparse |
| **Mobile Optimized** | No | No | Yes | No | No |
| **Long Context** | No | No | No | Yes (memory) | Yes (sparse) |
| **Training Speed** | Baseline | Slow (sharing) | Medium | Slow | Medium |
| **Unique Features** | - | Layer sharing, factorized embeddings | Bottleneck blocks, trigram embeddings | Two-stream, permutation LM | Random+window+global attention |

Sources: [official/nlp/configs/encoders.py:33-362]()

## Usage Examples

### Building an Encoder from Configuration

```python
from official.nlp.configs import encoders

# Create BERT configuration
bert_config = encoders.BertEncoderConfig(
    vocab_size=30522,
    hidden_size=768,
    num_layers=12,
    num_attention_heads=12,
    max_position_embeddings=512
)

# Create EncoderConfig with type selection
encoder_config = encoders.EncoderConfig(
    type='bert',
    bert=bert_config
)

# Build the encoder
encoder = encoders.build_encoder(encoder_config)

# encoder is now a BertEncoder instance
# Inputs: [word_ids, mask, type_ids]
# Outputs: dict with keys ['sequence_output', 'pooled_output', ...]
```

### Using EncoderScaffold with Custom Components

```python
from official.nlp.modeling.networks import encoder_scaffold
from official.nlp.modeling import layers

# Configuration for embedding
embedding_cfg = {
    'vocab_size': 30000,
    'type_vocab_size': 2,
    'hidden_size': 768,
    'max_seq_length': 512,
    'initializer': tf_keras.initializers.TruncatedNormal(stddev=0.02),
    'dropout_rate': 0.1,
}

# Configuration for transformer layers
hidden_cfg = {
    'num_attention_heads': 12,
    'intermediate_size': 3072,
    'intermediate_activation': tf_utils.get_activation('gelu'),
    'dropout_rate': 0.1,
    'attention_dropout_rate': 0.1,
    'kernel_initializer': tf_keras.initializers.TruncatedNormal(stddev=0.02),
}

# Build custom encoder
custom_encoder = encoder_scaffold.EncoderScaffold(
    num_hidden_instances=12,
    pooled_output_dim=768,
    pooler_layer_initializer=tf_keras.initializers.TruncatedNormal(stddev=0.02),
    hidden_cls=layers.Transformer,  # Can use custom layer class
    hidden_cfg=hidden_cfg,
    embedding_cfg=embedding_cfg,
    dict_outputs=True
)
```

Sources: [official/nlp/configs/encoders.py:364-419](), [official/nlp/modeling/networks/encoder_scaffold.py:111-275]()

### Integration with Pretraining and Fine-tuning Models

Encoders are used as the core component in task-specific models:

```python
from official.nlp.modeling.models import bert_pretrainer

# Create encoder
encoder = encoders.build_encoder(encoder_config)

# Wrap in pretraining model
pretrainer = bert_pretrainer.BertPretrainerV2(
    encoder_network=encoder,
    mlm_activation='gelu',
    mlm_initializer='glorot_uniform'
)

# Inputs include masked_lm_positions
# Outputs include mlm_logits, sequence_output, pooled_output
```

Sources: [official/nlp/modeling/models/bert_pretrainer.py:163-228]()

## Output Format

All encoders return outputs in one of two formats:

**Dictionary Format** (`dict_outputs=True`):
```python
{
    'sequence_output': Tensor[B, S, H],      # All token representations
    'pooled_output': Tensor[B, H],           # CLS token representation
    'encoder_outputs': List[Tensor],         # All layer outputs (if return_all_layer_outputs=True)
    # Additional keys may be present for specific encoders
}
```

**List Format** (`dict_outputs=False`):
```python
[
    sequence_output: Tensor[B, S, H],  # or List of all layers
    pooled_output: Tensor[B, H]
]
```

Sources: [official/nlp/modeling/networks/encoder_scaffold.py:256-275](), [official/nlp/modeling/networks/mobile_bert_encoder.py:160-166]()

---

# Page: NLP Tasks Framework

# NLP Tasks Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/nlp/configs/bert.py](official/nlp/configs/bert.py)
- [official/nlp/data/data_loader_factory.py](official/nlp/data/data_loader_factory.py)
- [official/nlp/tasks/masked_lm.py](official/nlp/tasks/masked_lm.py)
- [official/nlp/tasks/masked_lm_test.py](official/nlp/tasks/masked_lm_test.py)
- [official/nlp/tasks/question_answering.py](official/nlp/tasks/question_answering.py)
- [official/nlp/tasks/question_answering_test.py](official/nlp/tasks/question_answering_test.py)
- [official/nlp/tasks/sentence_prediction.py](official/nlp/tasks/sentence_prediction.py)
- [official/nlp/tasks/sentence_prediction_test.py](official/nlp/tasks/sentence_prediction_test.py)
- [official/nlp/tasks/tagging.py](official/nlp/tasks/tagging.py)
- [official/nlp/tasks/tagging_test.py](official/nlp/tasks/tagging_test.py)
- [official/nlp/tasks/utils.py](official/nlp/tasks/utils.py)

</details>



The NLP Tasks Framework provides concrete implementations of natural language processing tasks that build upon the core training infrastructure and encoder networks. This framework defines task-specific logic for model construction, loss computation, metrics evaluation, and data processing for common NLP problems including sentence classification, token-level tagging, question answering, and masked language modeling.

For information about the underlying training infrastructure, see [Core Framework](#2). For details about encoder architectures used by these tasks, see [Transformer Architecture](#3.1) and [Encoder Networks](#3.2).

## Task Architecture

The NLP Tasks Framework follows a standardized architecture where all tasks inherit from `base_task.Task` and implement task-specific methods for model building, loss computation, and evaluation. Each task is paired with a configuration class that defines model parameters, data paths, and training settings.

### Task Class Hierarchy

```mermaid
graph TB
    BaseTask["base_task.Task"]
    
    SentencePredictionTask["SentencePredictionTask"]
    TaggingTask["TaggingTask"] 
    QuestionAnsweringTask["QuestionAnsweringTask"]
    XLNetQuestionAnsweringTask["XLNetQuestionAnsweringTask"]
    MaskedLMTask["MaskedLMTask"]
    
    BaseTask --> SentencePredictionTask
    BaseTask --> TaggingTask
    BaseTask --> QuestionAnsweringTask
    BaseTask --> MaskedLMTask
    QuestionAnsweringTask --> XLNetQuestionAnsweringTask
    
    SentencePredictionConfig["SentencePredictionConfig"]
    TaggingConfig["TaggingConfig"]
    QuestionAnsweringConfig["QuestionAnsweringConfig"] 
    XLNetQuestionAnsweringConfig["XLNetQuestionAnsweringConfig"]
    MaskedLMConfig["MaskedLMConfig"]
    
    SentencePredictionTask -.-> SentencePredictionConfig
    TaggingTask -.-> TaggingConfig
    QuestionAnsweringTask -.-> QuestionAnsweringConfig
    XLNetQuestionAnsweringTask -.-> XLNetQuestionAnsweringConfig
    MaskedLMTask -.-> MaskedLMConfig
```

**Sources:** [official/nlp/tasks/sentence_prediction.py:63-64](), [official/nlp/tasks/tagging.py:81-82](), [official/nlp/tasks/question_answering.py:76-77](), [official/nlp/tasks/masked_lm.py:55-56]()

### Task Method Interface

All NLP tasks implement a standard set of methods that integrate with the core training framework:

| Method | Purpose | Returns |
|--------|---------|---------|
| `build_model()` | Constructs task-specific model architecture | `tf_keras.Model` |
| `build_losses()` | Computes task-specific loss functions | `tf.Tensor` |
| `build_inputs()` | Creates data input pipeline | `tf.data.Dataset` |
| `build_metrics()` | Defines evaluation metrics | `List[tf_keras.metrics.Metric]` |
| `validation_step()` | Executes validation computation | `Dict[str, tf.Tensor]` |
| `aggregate_logs()` | Aggregates validation outputs | Task-specific state |
| `reduce_aggregated_logs()` | Computes final metrics | `Dict[str, float]` |

**Sources:** [official/nlp/tasks/sentence_prediction.py:77-320](), [official/nlp/tasks/tagging.py:85-266](), [official/nlp/tasks/question_answering.py:102-321]()

## Core Task Types

The framework provides four primary task implementations, each designed for specific NLP problem categories.

### Sentence Prediction Task

The `SentencePredictionTask` handles text classification and regression problems where the entire input sequence is mapped to a single output label or score.

```mermaid
graph LR
    Input["Input Sequence"]
    Encoder["Encoder Network"]
    Classifier["BertClassifier/XLNetClassifier"]
    Output["Classification Logits"]
    
    Input --> Encoder
    Encoder --> Classifier
    Classifier --> Output
    
    Config["SentencePredictionConfig"]
    ModelConfig["ModelConfig"]
    
    Config --> ModelConfig
    ModelConfig --> Classifier
```

The task supports both classification (multi-class with sparse categorical crossentropy) and regression (single output with mean squared error). Model selection depends on the encoder type, with BERT and XLNet variants available.

**Key Features:**
- Supports classification and regression modes via `num_classes` parameter
- Multiple metric types: accuracy, F1, Matthews correlation, Pearson-Spearman correlation
- Hub module integration for pretrained encoders
- Test-time augmentation support in prediction

**Sources:** [official/nlp/tasks/sentence_prediction.py:40-61](), [official/nlp/tasks/sentence_prediction.py:77-100](), [official/nlp/tasks/sentence_prediction.py:255-320]()

### Tagging Task

The `TaggingTask` implements token-level sequence labeling for problems like Named Entity Recognition (NER) and Part-of-Speech (POS) tagging.

```mermaid
graph LR
    TokenSequence["Token Sequence"]
    Encoder["Encoder Network"] 
    TokenClassifier["BertTokenClassifier"]
    TokenLogits["Per-Token Logits"]
    
    TokenSequence --> Encoder
    Encoder --> TokenClassifier
    TokenClassifier --> TokenLogits
    
    ClassNames["class_names"]
    MaskedLabels["Masked Labels"]
    
    ClassNames --> TokenClassifier
    TokenLogits --> MaskedLabels
```

The task handles variable-length sequences with padding through label masking, where negative label IDs indicate tokens that should be ignored during training and evaluation.

**Key Features:**
- Negative label masking for subword tokenization handling
- SeqEval metrics for entity-level evaluation (F1, precision, recall, accuracy)
- Support for IOB tagging schemes
- Class name mapping for interpretable outputs

**Sources:** [official/nlp/tasks/tagging.py:35-59](), [official/nlp/tasks/tagging.py:85-103](), [official/nlp/tasks/tagging.py:172-205]()

### Question Answering Task

The `QuestionAnsweringTask` implements span-based question answering following the SQuAD format, where answers are extracted as continuous text spans from input passages.

```mermaid
graph TB
    subgraph "Input Processing"
        Question["Question"]
        Passage["Passage"]
        Combined["Combined Sequence"]
    end
    
    subgraph "Model Components"
        Encoder["Encoder Network"]
        SpanLabeler["BertSpanLabeler/XLNetSpanLabeler"]
    end
    
    subgraph "Output Processing" 
        StartLogits["Start Position Logits"]
        EndLogits["End Position Logits"]
        PostProcess["Postprocessing"]
        Predictions["Final Predictions"]
    end
    
    Question --> Combined
    Passage --> Combined
    Combined --> Encoder
    Encoder --> SpanLabeler
    SpanLabeler --> StartLogits
    SpanLabeler --> EndLogits
    StartLogits --> PostProcess
    EndLogits --> PostProcess
    PostProcess --> Predictions
```

The task includes sophisticated postprocessing logic to convert raw logits into ranked answer candidates, with support for both SQuAD v1.1 and v2.0 formats.

**Key Features:**
- Dual encoder support (BERT/XLNet) with architecture-specific span labeling
- SQuAD v1.1 and v2.0 evaluation protocols
- N-best answer generation with configurable beam size
- Impossibility detection for unanswerable questions (v2.0)
- Preprocessing pipeline for converting JSON datasets to TFRecord format

**Sources:** [official/nlp/tasks/question_answering.py:49-63](), [official/nlp/tasks/question_answering.py:102-116](), [official/nlp/tasks/question_answering.py:283-321]()

### Masked Language Modeling Task

The `MaskedLMTask` implements pretraining objectives for transformer models, combining masked language modeling with optional next sentence prediction.

```mermaid
graph LR
    subgraph "Input"
        MaskedTokens["Masked Input Tokens"]
        NextSentenceLabels["Next Sentence Labels"]
    end
    
    subgraph "Model"
        Encoder["Encoder Network"]
        Pretrainer["BertPretrainerV2"]
        MLMHead["MLM Head"]
        NSPHead["NSP Head"]
    end
    
    subgraph "Losses"
        MLMLoss["MLM Loss"]
        NSPLoss["NSP Loss"]
        TotalLoss["Total Loss"]
    end
    
    MaskedTokens --> Encoder
    NextSentenceLabels --> Encoder
    Encoder --> Pretrainer
    Pretrainer --> MLMHead
    Pretrainer --> NSPHead
    MLMHead --> MLMLoss
    NSPHead --> NSPLoss
    MLMLoss --> TotalLoss
    NSPLoss --> TotalLoss
```

The task uses weighted loss computation to handle variable numbers of masked tokens per sequence and supports flexible classification head configurations.

**Key Features:**
- Weighted masked language modeling loss based on token masks
- Optional next sentence prediction with configurable classification heads
- Support for multiple encoder architectures through `encoders.build_encoder()`
- Configurable MLM activation and initialization parameters

**Sources:** [official/nlp/tasks/masked_lm.py:31-53](), [official/nlp/tasks/masked_lm.py:62-75](), [official/nlp/tasks/masked_lm.py:76-107]()

## Configuration System

Each task uses a dataclass-based configuration system that separates model architecture parameters from training and data configuration.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "Base Configuration"
        TaskConfig["cfg.TaskConfig"]
        DataConfig["cfg.DataConfig"]
        BaseConfig["base_config.Config"]
    end
    
    subgraph "Task-Specific Configs"
        SentenceConfig["SentencePredictionConfig"]
        TaggingConfig["TaggingConfig"] 
        QAConfig["QuestionAnsweringConfig"]
        MLMConfig["MaskedLMConfig"]
    end
    
    subgraph "Model Configs"
        SentenceModelConfig["sentence_prediction.ModelConfig"]
        TaggingModelConfig["tagging.ModelConfig"]
        QAModelConfig["question_answering.ModelConfig"]
        BertPretrainerConfig["bert.PretrainerConfig"]
    end
    
    TaskConfig --> SentenceConfig
    TaskConfig --> TaggingConfig
    TaskConfig --> QAConfig
    TaskConfig --> MLMConfig
    
    BaseConfig --> SentenceModelConfig
    BaseConfig --> TaggingModelConfig
    BaseConfig --> QAModelConfig
    BaseConfig --> BertPretrainerConfig
    
    SentenceConfig --> SentenceModelConfig
    TaggingConfig --> TaggingModelConfig
    QAConfig --> QAModelConfig
    MLMConfig --> BertPretrainerConfig
```

**Configuration Parameters:**

| Task | Key Parameters | Purpose |
|------|----------------|---------|
| SentencePrediction | `num_classes`, `metric_type` | Output dimensionality and evaluation metric |
| Tagging | `class_names`, `head_dropout` | Label vocabulary and regularization |
| QuestionAnswering | `n_best_size`, `max_answer_length` | Answer candidate generation |
| MaskedLM | `scale_loss`, `mlm_activation` | Training scaling and activation function |

**Sources:** [official/nlp/tasks/sentence_prediction.py:40-61](), [official/nlp/tasks/tagging.py:35-59](), [official/nlp/tasks/question_answering.py:49-63](), [official/nlp/tasks/masked_lm.py:31-53]()

## Integration Points

The NLP Tasks Framework integrates with multiple components of the broader model garden infrastructure.

### Data Pipeline Integration

```mermaid
graph LR
    subgraph "Data Sources"
        TFRecord["TFRecord Files"]
        Dummy["Dummy Data"]
        JSON["JSON Files"]
    end
    
    subgraph "Data Loading"
        Factory["data_loader_factory"]
        DataLoader["Task-Specific DataLoader"]
        Dataset["tf.data.Dataset"]
    end
    
    subgraph "Task Processing"
        BuildInputs["task.build_inputs()"]
        TaskLogic["Task-Specific Logic"]
    end
    
    TFRecord --> Factory
    JSON --> Factory
    Dummy --> BuildInputs
    Factory --> DataLoader
    DataLoader --> Dataset
    Dataset --> BuildInputs
    BuildInputs --> TaskLogic
```

Tasks use the `data_loader_factory.get_data_loader()` pattern to obtain dataset-specific data loaders, with fallback to dummy data generation for testing and development.

**Sources:** [official/nlp/tasks/sentence_prediction.py:137](), [official/nlp/tasks/tagging.py:139](), [official/nlp/data/data_loader_factory.py:55-58]()

### Encoder Integration

```mermaid
graph TB
    subgraph "Encoder Sources"
        EncoderConfig["encoders.EncoderConfig"]
        HubModule["TensorFlow Hub"]
        InitCheckpoint["Pretrained Checkpoint"]
    end
    
    subgraph "Model Building"
        EncoderBuild["encoders.build_encoder()"]
        HubLoad["utils.get_encoder_from_hub()"]
        TaskModel["Task-Specific Model"]
    end
    
    subgraph "Model Types"
        BertClassifier["models.BertClassifier"]
        BertTokenClassifier["models.BertTokenClassifier"]
        BertSpanLabeler["models.BertSpanLabeler"]
        XLNetClassifier["models.XLNetClassifier"]
    end
    
    EncoderConfig --> EncoderBuild
    HubModule --> HubLoad
    EncoderBuild --> TaskModel
    HubLoad --> TaskModel
    
    TaskModel --> BertClassifier
    TaskModel --> BertTokenClassifier  
    TaskModel --> BertSpanLabeler
    TaskModel --> XLNetClassifier
```

Tasks support flexible encoder backends through configuration-driven model building, with automatic architecture selection based on encoder type.

**Sources:** [official/nlp/tasks/sentence_prediction.py:82-99](), [official/nlp/tasks/utils.py:23-46](), [official/nlp/tasks/tagging.py:89-102]()

### Training Framework Integration

The tasks integrate seamlessly with the core training infrastructure through standardized method signatures and the task factory registration system.

```mermaid
graph TB
    subgraph "Task Registration"
        TaskFactory["@task_factory.register_task_cls"]
        ConfigClass["Task Config Class"]
        TaskClass["Task Implementation"]
    end
    
    subgraph "Training Integration"
        OrbitController["orbit.Controller"]
        TrainingLoop["Training Loop"]
        ValidationLoop["Validation Loop"]
    end
    
    subgraph "Task Methods"
        TrainStep["train_step()"]
        ValidationStep["validation_step()"]
        BuildModel["build_model()"]
        BuildLosses["build_losses()"]
    end
    
    ConfigClass --> TaskFactory
    TaskFactory --> TaskClass
    TaskClass --> TrainStep
    TaskClass --> ValidationStep
    TaskClass --> BuildModel
    TaskClass --> BuildLosses
    
    OrbitController --> TrainingLoop
    OrbitController --> ValidationLoop
    TrainingLoop --> TrainStep
    ValidationLoop --> ValidationStep
```

**Sources:** [official/nlp/tasks/sentence_prediction.py:63](), [official/nlp/tasks/tagging.py:81](), [official/nlp/tasks/question_answering.py:76](), [official/nlp/tasks/masked_lm.py:55]()

---

# Page: NLP Data Processing

# NLP Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/legacy/bert/export_tfhub.py](official/legacy/bert/export_tfhub.py)
- [official/legacy/bert/run_classifier.py](official/legacy/bert/run_classifier.py)
- [official/legacy/bert/run_pretraining.py](official/legacy/bert/run_pretraining.py)
- [official/legacy/bert/run_squad.py](official/legacy/bert/run_squad.py)
- [official/nlp/data/classifier_data_lib.py](official/nlp/data/classifier_data_lib.py)
- [official/nlp/data/classifier_data_lib_test.py](official/nlp/data/classifier_data_lib_test.py)
- [official/nlp/data/create_finetuning_data.py](official/nlp/data/create_finetuning_data.py)
- [official/nlp/data/create_pretraining_data.py](official/nlp/data/create_pretraining_data.py)
- [official/nlp/data/create_xlnet_pretraining_data.py](official/nlp/data/create_xlnet_pretraining_data.py)
- [official/nlp/data/sentence_retrieval_lib.py](official/nlp/data/sentence_retrieval_lib.py)
- [official/nlp/data/squad_lib.py](official/nlp/data/squad_lib.py)
- [official/nlp/data/squad_lib_sp.py](official/nlp/data/squad_lib_sp.py)
- [official/vision/configs/backbones_3d.py](official/vision/configs/backbones_3d.py)
- [official/vision/configs/common.py](official/vision/configs/common.py)
- [official/vision/configs/decoders.py](official/vision/configs/decoders.py)
- [official/vision/evaluation/coco_evaluator.py](official/vision/evaluation/coco_evaluator.py)
- [official/vision/evaluation/coco_utils.py](official/vision/evaluation/coco_utils.py)

</details>



This document covers the data preprocessing infrastructure for Natural Language Processing models in the TensorFlow Model Garden. The NLP data processing system handles dataset preparation, tokenization, and TF record generation for various NLP tasks including text classification, question answering, sentence retrieval, and language model pretraining.

For information about NLP model architectures, see [Transformer Architecture](#3.1) and [Encoder Networks](#3.2). For details about NLP training tasks, see [NLP Tasks Framework](#3.3).

## Overview

The NLP data processing system provides a unified framework for converting raw text data into training-ready TensorFlow records. It supports multiple datasets (GLUE, SQuAD, XNLI, etc.), tokenization schemes (WordPiece, SentencePiece), and task types (classification, regression, question answering, retrieval).

## Data Processing Pipeline

The core data processing pipeline transforms raw text through several stages before training:

```mermaid
graph TD
    RawText["Raw Text Data"] --> DataProcessor["DataProcessor"]
    DataProcessor --> InputExample["InputExample Objects"]
    InputExample --> Tokenizer["Tokenizer (WordPiece/SentencePiece)"]
    Tokenizer --> InputFeatures["InputFeatures Objects"]
    InputFeatures --> TFRecordWriter["TFRecord Writer"]
    TFRecordWriter --> TFRecords["TF Record Files"]
    TFRecords --> TrainingPipeline["Training Pipeline"]
    
    DataProcessor --> ColaProcessor["ColaProcessor"]
    DataProcessor --> MnliProcessor["MnliProcessor"]
    DataProcessor --> SquadProcessor["Squad Processors"]
    DataProcessor --> TfdsProcessor["TfdsProcessor"]
```

**Data Processing Flow Through Core Classes**

Sources: [official/nlp/data/classifier_data_lib.py:30-135](), [official/nlp/data/create_finetuning_data.py:172-283]()

## Core Data Structures

### InputExample

The `InputExample` class represents a single training or test example before tokenization:

| Field | Type | Purpose |
|-------|------|---------|
| `guid` | str | Unique identifier for the example |
| `text_a` | str | First text sequence (or only sequence for single-sentence tasks) |
| `text_b` | str | Second text sequence for sentence pair tasks |
| `label` | str/float | Classification label or regression target |
| `weight` | float | Optional sample weight for training |
| `example_id` | int | Optional numeric identifier |

### InputFeatures

The `InputFeatures` class represents tokenized and encoded features ready for model input:

| Field | Type | Purpose |
|-------|------|---------|
| `input_ids` | List[int] | Token IDs after tokenization |
| `input_mask` | List[int] | Attention mask (1 for real tokens, 0 for padding) |
| `segment_ids` | List[int] | Segment IDs for distinguishing sentence pairs |
| `label_id` | int/float | Encoded label |
| `is_real_example` | bool | Whether this is a real example or padding |

Sources: [official/nlp/data/classifier_data_lib.py:30-82]()

## Dataset Processors

The system includes specialized processors for different datasets and tasks:

```mermaid
graph TD
    DataProcessor["DataProcessor (Base Class)"] --> DefaultGLUEDataProcessor["DefaultGLUEDataProcessor"]
    DataProcessor --> TfdsProcessor["TfdsProcessor"]
    DataProcessor --> CustomProcessors["Custom Processors"]
    
    DefaultGLUEDataProcessor --> ColaProcessor["ColaProcessor"]
    DefaultGLUEDataProcessor --> MnliProcessor["MnliProcessor"] 
    DefaultGLUEDataProcessor --> QnliProcessor["QnliProcessor"]
    DefaultGLUEDataProcessor --> SstProcessor["SstProcessor"]
    DefaultGLUEDataProcessor --> StsBProcessor["StsBProcessor"]
    
    CustomProcessors --> XnliProcessor["XnliProcessor"]
    CustomProcessors --> PawsxProcessor["PawsxProcessor"]
    CustomProcessors --> ImdbProcessor["ImdbProcessor"]
    
    TfdsProcessor --> GenericTFDS["Generic TFDS Integration"]
```

**Dataset Processor Hierarchy**

### Key Processor Classes

| Processor | Dataset | Task Type | Source |
|-----------|---------|-----------|---------|
| `ColaProcessor` | CoLA | Sentence acceptability | GLUE/TFDS |
| `MnliProcessor` | MultiNLI | Natural language inference | GLUE/TFDS |
| `QnliProcessor` | QNLI | Question answering NLI | GLUE/TFDS |
| `SstProcessor` | SST-2 | Sentiment analysis | GLUE/TFDS |
| `StsBProcessor` | STS-B | Semantic similarity regression | GLUE/TFDS |
| `XnliProcessor` | XNLI | Cross-lingual NLI | Custom TSV |
| `PawsxProcessor` | PAWS-X | Cross-lingual paraphrase | Custom TSV |
| `TfdsProcessor` | Generic | Configurable via parameters | TFDS |

Sources: [official/nlp/data/classifier_data_lib.py:137-777]()

## Data Generation Workflows

### Fine-tuning Data Generation

The `create_finetuning_data.py` script orchestrates data generation for different task types:

```mermaid
graph TD
    TaskType{Task Type} --> Classification["generate_classifier_dataset()"]
    TaskType --> Regression["generate_regression_dataset()"]
    TaskType --> Squad["generate_squad_dataset()"]
    TaskType --> Retrieval["generate_retrieval_dataset()"]
    TaskType --> Tagging["generate_tagging_dataset()"]
    
    Classification --> ProcessorSelection["Processor Selection"]
    ProcessorSelection --> TokenizerSetup["Tokenizer Setup"]
    TokenizerSetup --> RecordGeneration["TF Record Generation"]
    
    TokenizerSetup --> WordPiece["WordPiece Tokenization"]
    TokenizerSetup --> SentencePiece["SentencePiece Tokenization"]
```

**Fine-tuning Data Generation Flow**

The main entry point supports multiple task types through command-line flags:

- `--fine_tuning_task_type`: classification, regression, squad, retrieval, tagging
- `--classification_task_name`: specific dataset name (MNLI, COLA, etc.)
- `--tokenization`: WordPiece or SentencePiece

Sources: [official/nlp/data/create_finetuning_data.py:35-441]()

### Pretraining Data Generation

For BERT pretraining, the system creates masked language model and next sentence prediction data:

```mermaid
graph TD
    RawText["Raw Text Files"] --> PreprocessText["Text Preprocessing"]
    PreprocessText --> CreateInstances["create_training_instances()"]
    CreateInstances --> TrainingInstance["TrainingInstance Objects"]
    
    TrainingInstance --> MaskedLM["create_masked_lm_predictions()"]
    MaskedLM --> WholeWordMask["Whole Word Masking"]
    MaskedLM --> NGramMask["N-gram Masking"]
    MaskedLM --> TokenMask["Token-level Masking"]
    
    TrainingInstance --> NextSentence["Next Sentence Prediction"]
    NextSentence --> SameSentence["Same Sentence (50%)"]
    NextSentence --> RandomSentence["Random Sentence (50%)"]
    
    TrainingInstance --> TFExample["TF Example Generation"]
```

**BERT Pretraining Data Pipeline**

Key features of pretraining data generation:
- **Masked LM**: 15% of tokens masked, with 80% replaced by `[MASK]`, 10% unchanged, 10% random
- **Whole word masking**: Masks complete words rather than subword tokens
- **N-gram masking**: Extends whole word masking to contiguous n-grams
- **Next sentence prediction**: Binary classification for sentence ordering

Sources: [official/nlp/data/create_pretraining_data.py:220-636]()

## Tokenization Support

The data processing system supports multiple tokenization schemes:

### WordPiece Tokenization

Used by canonical BERT models:

```python
tokenizer = tokenization.FullTokenizer(
    vocab_file=FLAGS.vocab_file, 
    do_lower_case=FLAGS.do_lower_case
)
```

### SentencePiece Tokenization

Used by ALBERT and other models:

```python
tokenizer = tokenization.FullSentencePieceTokenizer(FLAGS.sp_model_file)
```

The tokenization choice affects text preprocessing and feature conversion throughout the pipeline.

Sources: [official/nlp/data/create_finetuning_data.py:195-204](), [official/nlp/data/create_pretraining_data.py:669-677]()

## SQuAD Data Processing

Question answering tasks use specialized processing for context-question pairs:

### Key SQuAD Components

| Class | Purpose |
|-------|---------|
| `SquadExample` | Raw question-context-answer triplet |
| `InputFeatures` | Tokenized features with answer span positions |
| `FeatureWriter` | Writes processed features to TF records |

### SQuAD Processing Features

- **Sliding window**: Handles long documents exceeding maximum sequence length
- **Answer span extraction**: Identifies start/end positions in tokenized text
- **Impossible question handling**: SQuAD 2.0 support for unanswerable questions
- **Multi-language support**: XQUAD and other cross-lingual datasets

The system includes separate implementations for WordPiece (`squad_lib.py`) and SentencePiece (`squad_lib_sp.py`) tokenization.

Sources: [official/nlp/data/squad_lib.py:31-114](), [official/nlp/data/squad_lib_sp.py:34-110]()

## Cross-lingual and Retrieval Tasks

### Sentence Retrieval Processing

The `sentence_retrieval_lib.py` handles cross-lingual sentence retrieval tasks:

| Processor | Dataset | Languages |
|-----------|---------|-----------|
| `BuccProcessor` | BUCC | de, fr, ru, zh |
| `TatoebaProcessor` | Tatoeba | 36 languages |

### Cross-lingual Classification

Processors like `XnliProcessor` and `PawsxProcessor` support multilingual training and evaluation with language-specific data handling.

Sources: [official/nlp/data/sentence_retrieval_lib.py:24-166]()

## Integration with Training Framework

The processed TF records integrate with the broader training infrastructure:

```mermaid
graph LR
    TFRecords["TF Record Files"] --> InputReader["InputReader"]
    InputReader --> DataConfig["DataConfig"]
    DataConfig --> TaskConfig["Task Configuration"]
    TaskConfig --> TrainingLoop["Training Loop"]
    
    MetaData["Input Meta Data"] --> TaskConfig
    MetaData --> ModelConfig["Model Configuration"]
```

**Integration with Training Pipeline**

The data processing generates metadata files containing:
- Maximum sequence length
- Number of labels/classes  
- Label types (int/float for classification/regression)
- Training/evaluation data sizes

This metadata drives task configuration and model instantiation in the training framework.

Sources: [official/nlp/data/create_finetuning_data.py:433-436]()

---

# Page: NLP Layers and Components

# NLP Layers and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/nlp/configs/electra.py](official/nlp/configs/electra.py)
- [official/nlp/modeling/layers/README.md](official/nlp/modeling/layers/README.md)
- [official/nlp/modeling/layers/__init__.py](official/nlp/modeling/layers/__init__.py)
- [official/nlp/modeling/layers/kernel_attention.py](official/nlp/modeling/layers/kernel_attention.py)
- [official/nlp/modeling/layers/kernel_attention_test.py](official/nlp/modeling/layers/kernel_attention_test.py)
- [official/nlp/modeling/models/README.md](official/nlp/modeling/models/README.md)
- [official/nlp/modeling/models/__init__.py](official/nlp/modeling/models/__init__.py)
- [official/nlp/modeling/models/t5.py](official/nlp/modeling/models/t5.py)
- [official/nlp/modeling/models/t5_test.py](official/nlp/modeling/models/t5_test.py)
- [official/nlp/modeling/models/xlnet.py](official/nlp/modeling/models/xlnet.py)
- [official/nlp/modeling/models/xlnet_test.py](official/nlp/modeling/models/xlnet_test.py)
- [official/nlp/modeling/networks/README.md](official/nlp/modeling/networks/README.md)
- [official/nlp/modeling/networks/__init__.py](official/nlp/modeling/networks/__init__.py)
- [official/nlp/modeling/networks/span_labeling_test.py](official/nlp/modeling/networks/span_labeling_test.py)
- [official/nlp/modeling/networks/xlnet_base.py](official/nlp/modeling/networks/xlnet_base.py)
- [official/nlp/modeling/networks/xlnet_base_test.py](official/nlp/modeling/networks/xlnet_base_test.py)
- [official/nlp/tasks/electra_task.py](official/nlp/tasks/electra_task.py)
- [official/nlp/tasks/electra_task_test.py](official/nlp/tasks/electra_task_test.py)

</details>



This document describes the reusable NLP layer components that serve as building blocks for constructing NLP models. These are `tf.keras` layers that implement specific functionality like attention mechanisms, position encodings, prediction heads, and specialized transformer blocks. For complete model architectures that combine these layers, see [Transformer Architecture](#3.1) and [Encoder Networks](#3.2). For task-specific model implementations, see [NLP Tasks Framework](#3.3).

## Layer Organization

The NLP modeling layers are organized in `official/nlp/modeling/layers/` and exported through a central `__init__.py` file. These layers fall into several categories:

| Category | Purpose | Key Layers |
|----------|---------|------------|
| Attention Mechanisms | Various attention implementations | `MultiHeadAttention`, `KernelAttention`, `BigBirdAttention`, `TalkingHeadsAttention` |
| Position Encodings | Positional information for sequences | `PositionEmbedding`, `RelativePositionEmbedding`, `RelativePositionBias` |
| Prediction Heads | Task-specific output layers | `MaskedLM`, `ClassificationHead`, `GaussianProcessClassificationHead` |
| Transformer Blocks | Complete transformer components | `TransformerEncoderBlock`, `Transformer`, `TransformerDecoderBlock` |
| Specialized Layers | Domain-specific implementations | `MobileBertEmbedding`, `MobileBertTransformer`, `MobileBertMaskedLM` |
| Text Processing | Tokenization and packing | `BertTokenizer`, `BertPackInputs`, `SentencepieceTokenizer` |

**Sources:** [official/nlp/modeling/layers/__init__.py:1-78](), [official/nlp/modeling/layers/README.md:1-136]()

## Layer Architecture Overview

```mermaid
graph TB
    subgraph "Core Building Blocks"
        Attention["Attention Layers<br/>MultiHeadAttention<br/>CachedAttention"]
        Position["Position Layers<br/>PositionEmbedding<br/>RelativePositionEmbedding"]
        Norm["Normalization<br/>LayerNorm<br/>RMSNorm"]
    end
    
    subgraph "Attention Variants"
        KernelAttn["KernelAttention<br/>Linear complexity"]
        BigBird["BigBirdAttention<br/>Sparse patterns"]
        TalkingHeads["TalkingHeadsAttention<br/>Head interactions"]
        RelativeAttn["MultiHeadRelativeAttention<br/>Transformer-XL style"]
        MultiChannel["MultiChannelAttention<br/>Multiple streams"]
    end
    
    subgraph "Transformer Components"
        EncoderBlock["TransformerEncoderBlock<br/>Self-attention + FFN"]
        DecoderBlock["TransformerDecoderBlock<br/>Self + Cross attention"]
        TransformerFull["Transformer<br/>Complete encoder/decoder"]
        Scaffold["TransformerScaffold<br/>Configurable structure"]
    end
    
    subgraph "Prediction Heads"
        MaskedLM["MaskedLM<br/>Token prediction"]
        ClsHead["ClassificationHead<br/>Sequence classification"]
        SpanLabel["SpanLabeling<br/>Start/end prediction"]
    end
    
    subgraph "Specialized"
        MobileBERT["MobileBERT Layers<br/>Bottleneck design"]
        MoE["MoeLayer<br/>Mixture of Experts"]
        Gaussian["RandomFeatureGaussianProcess<br/>Uncertainty estimation"]
    end
    
    Attention --> EncoderBlock
    Position --> EncoderBlock
    Norm --> EncoderBlock
    
    KernelAttn -.alternative.-> Attention
    BigBird -.alternative.-> Attention
    TalkingHeads -.alternative.-> Attention
    RelativeAttn -.alternative.-> Attention
    
    EncoderBlock --> TransformerFull
    DecoderBlock --> TransformerFull
    Scaffold --> TransformerFull
    
    EncoderBlock --> MaskedLM
    EncoderBlock --> ClsHead
    EncoderBlock --> SpanLabel
    
    style Attention fill:#f9f9f9
    style Position fill:#f9f9f9
    style EncoderBlock fill:#f9f9f9
    style MaskedLM fill:#f9f9f9
```

**Diagram: NLP Layer Architecture and Composition**

**Sources:** [official/nlp/modeling/layers/__init__.py:21-78](), [official/nlp/modeling/networks/__init__.py:15-34]()

## Attention Mechanisms

### Standard Multi-Head Attention

The base `MultiHeadAttention` layer implements the attention mechanism from "Attention Is All You Need". It supports masked attention, cached attention for auto-regressive decoding, and optional dropout.

```mermaid
graph LR
    Query["Query<br/>[B, T, dim]"]
    Key["Key<br/>[B, S, dim]"]
    Value["Value<br/>[B, S, dim]"]
    
    Query --> QProj["query_dense<br/>Linear projection"]
    Key --> KProj["key_dense<br/>Linear projection"]
    Value --> VProj["value_dense<br/>Linear projection"]
    
    QProj --> QSplit["Split heads<br/>[B, T, N, H]"]
    KProj --> KSplit["Split heads<br/>[B, S, N, H]"]
    VProj --> VSplit["Split heads<br/>[B, S, N, H]"]
    
    QSplit --> Scores["Attention Scores<br/>QK^T / sqrt(d)"]
    KSplit --> Scores
    
    Scores --> Mask["Apply Mask"]
    Mask --> Softmax["Softmax"]
    Softmax --> Drop["Dropout"]
    Drop --> Matmul["Multiply by V"]
    VSplit --> Matmul
    
    Matmul --> Concat["Concatenate heads"]
    Concat --> Output["output_dense<br/>Linear projection"]
    Output --> Result["Output<br/>[B, T, dim]"]
    
    Cache["Cache<br/>key/value"] -.-> KSplit
    Cache -.-> VSplit
```

**Diagram: Standard Multi-Head Attention Data Flow**

**Sources:** [official/nlp/modeling/layers/attention.py:1-400](), [official/nlp/modeling/layers/README.md:6-9]()

### KernelAttention

`KernelAttention` replaces the softmax attention with kernel feature maps to achieve linear complexity, making it suitable for long sequences. It implements methods from "Rethinking Attention with Performers" and "Transformers are RNNs".

#### Feature Transforms

The layer supports multiple feature transformation functions to approximate the attention kernel:

| Transform | Formula | Use Case | Supports Causal |
|-----------|---------|----------|-----------------|
| `elu` | `elu(x) + 1` | Stable approximation | Yes |
| `relu` | `relu(x) + 1e-3` | Fast computation | Yes |
| `square` | `x^2` | Quadratic kernel | Yes |
| `exp` | `exp(x - max(x)) * exp(-0.5 * ||x||^2)` | Softmax approximation | Yes |
| `expplus` | FAVOR++ mechanism | Improved approximation | No |
| `identity` | `x` | No transformation | Yes |

**Sources:** [official/nlp/modeling/layers/kernel_attention.py:469-513]()

#### Implementation Details

```mermaid
graph TB
    Input["Query, Key, Value<br/>[B, T, N, H]"]
    
    Input --> Scale["Scale by sqrt(d) or log(L)"]
    Scale --> Decision{"num_random_features > 0?"}
    
    Decision -->|Yes| Projection["Random Projection<br/>create_projection_matrix"]
    Decision -->|No| NoProj["No Projection"]
    
    Projection --> Transform["Feature Transform<br/>elu/relu/exp/expplus"]
    NoProj --> Transform
    
    Transform --> TransformK["key_prime = transform(K)"]
    Transform --> TransformQ["query_prime = transform(Q)"]
    
    TransformK --> Mask["Apply attention_mask<br/>to key_prime"]
    
    Mask --> Mode{"is_short_seq?"}
    
    Mode -->|True| ShortSeq["Compute full matrix<br/>QK^T then softmax<br/>then multiply by V"]
    Mode -->|False| Causal{"use_causal_windowed?"}
    
    Causal -->|Yes| WindowedAttn["causal_windowed_performer_attention<br/>Chunked + windowed"]
    Causal -->|No| LongSeq["Compute KV product<br/>Q(KV) / Q(sum(K))"]
    
    ShortSeq --> Output["Attention Output"]
    WindowedAttn --> Output
    LongSeq --> Output
    
    Output --> OutputDense["output_dense<br/>Linear projection"]
    OutputDense --> Final["Final Output<br/>[B, T, dim]"]
```

**Diagram: KernelAttention Computation Flow**

The key optimization occurs in the long sequence path where attention is computed as:

```
attention_output = Q'(K'V) / (Q' sum(K'))
```

Instead of the standard `softmax(QK^T)V`, avoiding the explicit `[B, T, S]` attention matrix.

**Sources:** [official/nlp/modeling/layers/kernel_attention.py:518-844](), [official/nlp/modeling/layers/kernel_attention.py:636-728]()

#### Windowed Causal Attention

For causal (auto-regressive) tasks, `KernelAttention` supports windowed attention that partitions the sequence into chunks:

```mermaid
graph TB
    Sequence["Input Sequence<br/>Length T"]
    
    Sequence --> Pad["pad_to_chunk_length<br/>Pad to divisible by chunk_length"]
    Pad --> Split["split_tensor_into_chunks<br/>[B, N, C, H, dim]<br/>N = num_chunks<br/>C = chunk_length"]
    
    Split --> IntraChunk["Intra-chunk Attention<br/>Bidirectional within chunk"]
    Split --> InterChunk["Inter-chunk Attention<br/>Causal across chunks"]
    
    IntraChunk --> Compute["Q_chunk * (K_chunk^T V_chunk)"]
    InterChunk --> Window["rectangular_window_sum or<br/>weighted_window_sum<br/>Attend to W previous chunks"]
    
    Window --> Combine["Combine intra + inter<br/>chunk attention"]
    Compute --> Combine
    
    Combine --> Reshape["Reshape back to<br/>[B, T, H, out_dim]"]
    Reshape --> Slice["Slice to original length"]
```

**Diagram: Windowed Causal Performer Attention**

This allows efficient streaming inference with a decaying memory of past chunks.

**Sources:** [official/nlp/modeling/layers/kernel_attention.py:157-278](), [official/nlp/modeling/layers/kernel_attention.py:44-154]()

### Other Attention Variants

#### BigBirdAttention

Implements sparse attention patterns (random, window, global) to reduce complexity from O(n²) to O(n) for long sequences.

**Sources:** [official/nlp/modeling/layers/bigbird_attention.py:1-500](), [official/nlp/modeling/layers/README.md:11-13]()

#### TalkingHeadsAttention

Adds learned linear projections before and after the softmax to allow attention heads to communicate.

**Sources:** [official/nlp/modeling/layers/talking_heads_attention.py:1-200](), [official/nlp/modeling/layers/README.md:37-39]()

#### MultiHeadRelativeAttention

Implements relative position encodings as in Transformer-XL and XLNet, where positions are represented as relative distances rather than absolute positions.

**Sources:** [official/nlp/modeling/layers/relative_attention.py:1-400](), [official/nlp/modeling/layers/README.md:102-108]()

## Position Encodings

### PositionEmbedding

Standard learned or sinusoidal position embeddings that are added to token embeddings:

```python
# Usage pattern from layer
position_embedding = PositionEmbedding(max_length=512)
pos_emb = position_embedding(inputs)  # [B, T, dim]
output = word_embeddings + pos_emb
```

**Sources:** [official/nlp/modeling/layers/position_embedding.py:1-200](), [official/nlp/modeling/layers/README.md:68-70]()

### RelativePositionEmbedding and RelativePositionBias

Used in Transformer-XL and T5 architectures, these layers encode relative distances between positions rather than absolute positions:

```mermaid
graph LR
    Query["Query Position q"]
    Key["Key Position k"]
    
    Query --> Diff["Relative Distance<br/>d = k - q"]
    Key --> Diff
    
    Diff --> Bucket["Bucket Assignment<br/>_relative_position_bucket"]
    Bucket --> Embed["Embedding Lookup<br/>relative_attention_bias"]
    Embed --> Bias["Position Bias<br/>[1, num_heads, qlen, klen]"]
    
    Bias --> AddToScores["Add to attention scores<br/>before softmax"]
```

**Diagram: Relative Position Encoding Flow**

The bucketing function maps continuous relative distances to discrete buckets, with finer granularity for nearby positions and coarser for distant positions.

**Sources:** [official/nlp/modeling/layers/position_embedding.py:200-400](), [official/nlp/modeling/models/t5.py:469-563]()

## Prediction Heads

### MaskedLM

Implements the masked language modeling head used in BERT-style pre-training:

```mermaid
graph TB
    SeqOutput["Sequence Output<br/>[B, T, hidden_size]"]
    
    SeqOutput --> Gather["Gather Masked Positions<br/>tf.gather(positions)"]
    Gather --> Dense["Dense Layer<br/>hidden_size → hidden_size"]
    Dense --> Activation["Activation<br/>gelu/relu"]
    Activation --> LN["LayerNorm"]
    LN --> MatMul["MatMul with<br/>Embedding Table^T"]
    MatMul --> Bias["Add Output Bias"]
    Bias --> Logits["Logits<br/>[B, num_predictions, vocab_size]"]
```

**Diagram: MaskedLM Head Architecture**

**Sources:** [official/nlp/modeling/layers/masked_lm.py:1-150](), [official/nlp/modeling/layers/README.md:87-88]()

### ClassificationHead

A pooling and classification head for sequence-level tasks:

```python
# Typical usage
cls_head = ClassificationHead(
    inner_dim=768,
    num_classes=2,
    dropout_rate=0.1,
    cls_token_idx=0  # Use [CLS] token
)
logits = cls_head(sequence_output)  # [B, num_classes]
```

The layer extracts a specific token (typically the first or last), applies dropout and a dense transformation, then projects to class logits.

**Sources:** [official/nlp/modeling/layers/cls_head.py:1-200](), [official/nlp/modeling/layers/README.md:90-91]()

### GaussianProcessClassificationHead

Extends `ClassificationHead` with spectral normalization and Gaussian process output for uncertainty estimation:

```mermaid
graph TB
    Input["Pooled Output"]
    
    Input --> Dense["Spectral Normalized<br/>Dense Layer"]
    Dense --> GP["RandomFeatureGaussianProcess<br/>Laplace approximation"]
    GP --> Mean["Predictive Mean<br/>Class logits"]
    GP --> Var["Predictive Variance<br/>Uncertainty"]
    
    Mean --> Output["Logits + Variance"]
    Var --> Output
```

**Diagram: SNGP Classification Head**

This enables principled uncertainty quantification for out-of-distribution detection.

**Sources:** [official/nlp/modeling/layers/cls_head.py:200-400](), [official/nlp/modeling/layers/README.md:93-96]()

## Transformer Building Blocks

### TransformerEncoderBlock

The core transformer encoder block combines self-attention and feed-forward layers with residual connections:

```mermaid
graph TB
    Input["Input<br/>[B, T, dim]"]
    
    Input --> LN1["LayerNorm"]
    LN1 --> SelfAttn["MultiHeadAttention"]
    SelfAttn --> Drop1["Dropout"]
    Drop1 --> Add1["Residual Add"]
    Input --> Add1
    
    Add1 --> LN2["LayerNorm"]
    LN2 --> FFN["FeedForward Network<br/>Linear → Activation → Linear"]
    FFN --> Drop2["Dropout"]
    Drop2 --> Add2["Residual Add"]
    Add1 --> Add2
    
    Add2 --> Output["Output<br/>[B, T, dim]"]
    
    Mask["attention_mask"] -.-> SelfAttn
```

**Diagram: TransformerEncoderBlock Structure**

**Sources:** [official/nlp/modeling/layers/transformer_encoder_block.py:1-300](), [official/nlp/modeling/layers/README.md:133-135]()

### TransformerScaffold

A configurable scaffold for building custom transformer architectures by specifying the attention and feedforward implementations:

```python
# Example: Custom transformer with kernel attention
scaffold = TransformerScaffold(
    num_attention_heads=12,
    intermediate_size=3072,
    attention_cls=KernelAttention,
    attention_cfg={
        'feature_transform': 'elu',
        'num_random_features': 256
    }
)
```

**Sources:** [official/nlp/modeling/layers/transformer_scaffold.py:1-400]()

### Transformer and TransformerDecoderBlock

Complete transformer encoder (`Transformer`) and decoder block (`TransformerDecoderBlock`) implementations with optional masking for sequence-to-sequence models.

**Sources:** [official/nlp/modeling/layers/transformer.py:1-500](), [official/nlp/modeling/layers/README.md:41-46]()

## Specialized Layer Implementations

### MobileBERT Layers

Optimized layers for mobile deployment with bottleneck architectures:

| Layer | Purpose | Key Features |
|-------|---------|--------------|
| `MobileBertEmbedding` | Efficient embeddings | Factorized embedding with bottleneck |
| `MobileBertTransformer` | Mobile-optimized encoder | Bottleneck self-attention and inverted-bottleneck FFN |
| `MobileBertMaskedLM` | Mobile MLM head | Compressed prediction head |

**Sources:** [official/nlp/modeling/layers/mobile_bert_layers.py:1-500](), [official/nlp/modeling/layers/README.md:123-126]()

### Mixture of Experts (MoE)

Sparse MoE layers for scaling model capacity:

```mermaid
graph TB
    Input["Input<br/>[B, T, dim]"]
    
    Input --> Router["ExpertsChooseMaskedRouter<br/>Expert assignment"]
    Router --> Dispatch["Dispatch to Experts"]
    
    Dispatch --> E1["FeedForwardExperts[0]"]
    Dispatch --> E2["FeedForwardExperts[1]"]
    Dispatch --> EN["FeedForwardExperts[N-1]"]
    
    E1 --> Combine["Combine Expert Outputs<br/>Weighted sum"]
    E2 --> Combine
    EN --> Combine
    
    Combine --> Output["Output<br/>[B, T, dim]"]
    
    Router -.aux_loss.-> AuxLoss["Load Balancing Loss"]
```

**Diagram: MoE Layer Structure**

**Sources:** [official/nlp/modeling/layers/moe.py:1-600](), [official/nlp/modeling/layers/__init__.py:43-46]()

### Text Processing Layers

#### BertTokenizer and BertPackInputs

Layers for tokenization and packing that can be integrated into the model graph:

```python
# Tokenizer layer
tokenizer = BertTokenizer(
    vocab_file='vocab.txt',
    lower_case=True
)
token_ids = tokenizer(text_inputs)  # [B, T]

# Packing layer
packer = BertPackInputs(
    seq_length=128,
    special_tokens_dict={
        'start_of_sequence_id': 101,
        'end_of_segment_id': 102
    }
)
packed = packer({
    'input_word_ids': segment1_ids,
    'segment_ids': segment2_ids
})
```

**Sources:** [official/nlp/modeling/layers/text_layers.py:1-400](), [official/nlp/modeling/layers/README.md:128-131]()

## Layer Composition Patterns

### From Layers to Models

The layers compose hierarchically to form complete models:

```mermaid
graph TB
    subgraph "Layer Level"
        Emb["OnDeviceEmbedding<br/>PositionEmbedding"]
        Attn["MultiHeadAttention or<br/>KernelAttention"]
        FFN["Dense + Activation"]
    end
    
    subgraph "Block Level"
        Emb --> EncBlock["TransformerEncoderBlock"]
        Attn --> EncBlock
        FFN --> EncBlock
    end
    
    subgraph "Network Level"
        EncBlock --> Stack["Stack of N blocks"]
        Stack --> Encoder["BertEncoder or<br/>EncoderScaffold"]
    end
    
    subgraph "Model Level"
        Encoder --> Task["Task-specific Model"]
        Head["ClassificationHead or<br/>MaskedLM"] --> Task
        
        Task --> BertClass["BertClassifier"]
        Task --> BertPre["BertPretrainer"]
        Task --> XLNet["XLNetClassifier"]
    end
```

**Diagram: Layer Composition Hierarchy**

**Sources:** [official/nlp/modeling/networks/__init__.py:15-34](), [official/nlp/modeling/models/__init__.py:15-32]()

### Configuration-Driven Construction

Layers are typically instantiated through configuration objects that specify all hyperparameters:

```python
# Example: Building an encoder with custom attention
from official.nlp.modeling import networks

encoder_config = {
    'vocab_size': 30522,
    'hidden_size': 768,
    'num_layers': 12,
    'num_attention_heads': 12,
    'intermediate_size': 3072,
    'hidden_activation': 'gelu',
    'dropout_rate': 0.1,
    'attention_dropout_rate': 0.1,
}

encoder = networks.BertEncoder(**encoder_config)
```

Each layer exposes a `get_config()` method for serialization and `from_config()` for deserialization, enabling model persistence.

**Sources:** [official/nlp/modeling/networks/bert_encoder.py:1-500](), [official/nlp/configs/encoders.py:1-300]()

## Usage Examples

### Building a Custom Attention Model

```python
# Combining KernelAttention with standard transformer components
from official.nlp.modeling import layers

# Create encoder block with kernel attention
encoder_block = layers.TransformerScaffold(
    num_attention_heads=12,
    inner_dim=768,
    inner_activation='gelu',
    output_dropout=0.1,
    attention_dropout=0.1,
    attention_cls=layers.KernelAttention,
    attention_cfg={
        'feature_transform': 'elu',
        'num_random_features': 256,
        'is_short_seq': False  # Use linear complexity
    }
)

# Add position embeddings
position_embedding = layers.PositionEmbedding(max_length=512)

# Stack blocks to form encoder
# (typically done through BertEncoder or EncoderScaffold)
```

### Using Specialized Heads

```python
# Masked language modeling
mlm_head = layers.MaskedLM(
    embedding_table=word_embeddings,  # Tied embeddings
    activation='gelu',
    initializer='truncated_normal'
)
mlm_logits = mlm_head(
    sequence_output,
    masked_positions=masked_positions
)

# Classification with uncertainty
cls_head = layers.GaussianProcessClassificationHead(
    inner_dim=768,
    num_classes=2,
    dropout_rate=0.1,
    use_spec_norm=True,
    use_gp_layer=True
)
logits, covmat = cls_head(sequence_output)
```

**Sources:** [official/nlp/modeling/layers/masked_lm.py:50-150](), [official/nlp/modeling/layers/cls_head.py:200-400]()

## Testing and Validation

Each layer includes comprehensive tests covering:

1. **Shape validation**: Ensuring correct output dimensions
2. **Numerical correctness**: Comparing with reference implementations
3. **Serialization**: Testing `get_config()` / `from_config()` round-trips
4. **Integration**: Testing within complete models

Example test patterns:

```python
# Shape test
def test_kernel_attention_shape():
    layer = KernelAttention(
        num_heads=12,
        key_dim=64,
        feature_transform='elu'
    )
    output = layer(query, value, attention_mask=mask)
    assert output.shape == (batch_size, seq_length, hidden_size)

# Serialization test
def test_masked_lm_serialization():
    layer = MaskedLM(embedding_table=embeddings)
    config = layer.get_config()
    new_layer = MaskedLM.from_config(config)
    assert config == new_layer.get_config()
```

**Sources:** [official/nlp/modeling/layers/kernel_attention_test.py:1-259](), [official/nlp/modeling/models/xlnet_test.py:1-322]()

---

# Page: Computer Vision Models

# Computer Vision Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/README.md](official/README.md)
- [research/object_detection/builders/model_builder.py](research/object_detection/builders/model_builder.py)
- [research/object_detection/builders/model_builder_tf2_test.py](research/object_detection/builders/model_builder_tf2_test.py)
- [research/object_detection/core/region_similarity_calculator.py](research/object_detection/core/region_similarity_calculator.py)
- [research/object_detection/core/region_similarity_calculator_test.py](research/object_detection/core/region_similarity_calculator_test.py)
- [research/object_detection/core/target_assigner.py](research/object_detection/core/target_assigner.py)
- [research/object_detection/core/target_assigner_test.py](research/object_detection/core/target_assigner_test.py)
- [research/object_detection/meta_architectures/center_net_meta_arch.py](research/object_detection/meta_architectures/center_net_meta_arch.py)
- [research/object_detection/meta_architectures/center_net_meta_arch_tf2_test.py](research/object_detection/meta_architectures/center_net_meta_arch_tf2_test.py)
- [research/object_detection/meta_architectures/deepmac_meta_arch.py](research/object_detection/meta_architectures/deepmac_meta_arch.py)
- [research/object_detection/meta_architectures/deepmac_meta_arch_test.py](research/object_detection/meta_architectures/deepmac_meta_arch_test.py)
- [research/object_detection/models/center_net_hourglass_feature_extractor.py](research/object_detection/models/center_net_hourglass_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py](research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_feature_extractor_tf2_test.py](research/object_detection/models/center_net_mobilenet_v2_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py](research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor_tf2_test.py](research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_resnet_feature_extractor.py](research/object_detection/models/center_net_resnet_feature_extractor.py)
- [research/object_detection/models/center_net_resnet_feature_extractor_tf2_test.py](research/object_detection/models/center_net_resnet_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py](research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py)
- [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor_tf2_test.py](research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor_tf2_test.py)
- [research/object_detection/packages/tf2/setup.py](research/object_detection/packages/tf2/setup.py)
- [research/object_detection/protos/center_net.proto](research/object_detection/protos/center_net.proto)
- [research/object_detection/utils/target_assigner_utils.py](research/object_detection/utils/target_assigner_utils.py)
- [research/object_detection/utils/target_assigner_utils_test.py](research/object_detection/utils/target_assigner_utils_test.py)

</details>



This page provides an overview of computer vision model implementations in the TensorFlow Models repository, including object detection, instance segmentation, semantic segmentation, panoptic segmentation, image classification, and video classification models. These models are organized into two main branches: research implementations in `research/object_detection/` and production-ready implementations in `official/vision/`.

For detailed information about specific model types, see:
- Object detection frameworks and models: [Object Detection](#4.1)
- Semantic segmentation models: [Semantic Segmentation](#4.2)
- Panoptic segmentation architectures: [Panoptic Segmentation](#4.3)

For NLP models, see [Natural Language Processing Models](#3). For recommendation models, see [Recommendation Systems](#5).

## Repository Organization

The computer vision models are divided between two main directories with different purposes and maintenance approaches:

**Research Models** (`research/object_detection/`): Implements cutting-edge object detection architectures from research papers. The primary focus is the Object Detection API which provides a flexible framework for training and deploying detection models. The CenterNet meta architecture has the highest importance score (160.20) in this branch.

**Official Models** (`official/vision/`): Contains production-ready, well-tested implementations optimized for performance. These models are maintained by the TensorFlow team with regular updates and are designed for production deployment. This branch has an importance score of 120.42.

Sources: [official/README.md:44-73](), Diagram 5 from context

## Available Models by Task

### Image Classification Models

The official models repository provides several state-of-the-art image classification architectures:

| Model | Paper Reference | Location |
|-------|----------------|----------|
| ResNet | [Deep Residual Learning](https://arxiv.org/abs/1512.03385) | `official/vision/` |
| ResNet-RS | [Revisiting ResNets](https://arxiv.org/abs/2103.07579) | `official/vision/` |
| EfficientNet | [Rethinking Model Scaling](https://arxiv.org/abs/1905.11946) | `official/vision/` |
| Vision Transformer (ViT) | [An Image is Worth 16x16 Words](https://arxiv.org/abs/2010.11929) | `official/vision/` |

Sources: [official/README.md:46-53]()

### Object Detection and Instance Segmentation Models

Object detection models predict bounding boxes and class labels for objects in images, while instance segmentation models additionally predict pixel-level masks for each detected object.

| Model | Paper Reference | Implementation Branch |
|-------|----------------|----------------------|
| RetinaNet | [Focal Loss for Dense Object Detection](https://arxiv.org/abs/1708.02002) | Official |
| Mask R-CNN | [Mask R-CNN](https://arxiv.org/abs/1703.06870) | Official |
| YOLOv7 | [Trainable bag-of-freebies](https://arxiv.org/abs/2207.02696) | Official (projects/yolo) |
| SpineNet | [Learning Scale-Permuted Backbone](https://arxiv.org/abs/1912.05027) | Official |
| Cascade RCNN-RS | [Simple Training Strategies](https://arxiv.org/abs/2107.00057) | Official |
| CenterNet | [Objects as Points](https://arxiv.org/abs/1904.07850) | Research |
| Faster R-CNN | Various backbones | Research |
| SSD | Various backbones | Research |

The research branch focuses on CenterNet and related architectures. For detailed information about object detection frameworks, see [Object Detection](#4.1).

Sources: [official/README.md:55-63](), Diagram 5 from context

### Video Classification Models

| Model | Paper Reference | Location |
|-------|----------------|----------|
| MoViNets | [Mobile Video Networks](https://arxiv.org/abs/2103.11511) | `official/projects/movinet/` |

Sources: [official/README.md:65-69]()

## Research Object Detection Framework Architecture

The research object detection framework uses a flexible meta-architecture pattern that separates feature extraction, anchor generation, target assignment, and loss computation into composable components.

```mermaid
graph TB
    subgraph "Model Builder Factory"
        ModelBuilder["model_builder.py<br/>build()"]
        ModelBuilder --> BuildSSD["_build_ssd_model()"]
        ModelBuilder --> BuildFasterRCNN["_build_faster_rcnn_model()"]
        ModelBuilder --> BuildCenterNet["CenterNet builder"]
    end
    
    subgraph "Meta Architectures"
        SSDMetaArch["ssd_meta_arch.SSDMetaArch"]
        FasterRCNNMetaArch["faster_rcnn_meta_arch.FasterRCNNMetaArch"]
        CenterNetMetaArch["center_net_meta_arch.CenterNetMetaArch"]
        DeepMACMetaArch["deepmac_meta_arch.DeepMACMetaArch"]
        
        CenterNetMetaArch --> DeepMACMetaArch
    end
    
    subgraph "Feature Extractors"
        CenterNetFE["CenterNetFeatureExtractor<br/>Abstract Base"]
        CenterNetFE --> ResNetFE["CenterNetResnetFeatureExtractor"]
        CenterNetFE --> HourglassFE["CenterNetHourglassFeatureExtractor"]
        CenterNetFE --> MobileNetFE["CenterNetMobileNetV2FeatureExtractor"]
        CenterNetFE --> ResNetFPNFE["CenterNetResnetV1FpnFeatureExtractor"]
    end
    
    subgraph "Core Components"
        TargetAssigner["target_assigner.TargetAssigner"]
        RegionSimilarity["region_similarity_calculator<br/>IouSimilarity"]
        Matcher["Matcher<br/>ArgMaxMatcher"]
        BoxCoder["BoxCoder"]
        
        TargetAssigner --> RegionSimilarity
        TargetAssigner --> Matcher
        TargetAssigner --> BoxCoder
    end
    
    BuildSSD --> SSDMetaArch
    BuildFasterRCNN --> FasterRCNNMetaArch
    BuildCenterNet --> CenterNetMetaArch
    
    SSDMetaArch -.uses.-> TargetAssigner
    FasterRCNNMetaArch -.uses.-> TargetAssigner
    
    CenterNetMetaArch --> CenterNetFE
    
    style ModelBuilder fill:#f9f9f9
    style CenterNetMetaArch fill:#f9f9f9
    style TargetAssigner fill:#f9f9f9
```

**Key Components:**

- **`model_builder.py`**: Factory module that constructs detection models from protocol buffer configurations. The `build()` function dispatches to model-specific builders based on the config type.

- **Meta Architectures**: Abstract base classes defining the training and inference interface. Each meta-architecture implements `predict()`, `loss()`, and `postprocess()` methods.

- **Feature Extractors**: Convolutional backbones that transform input images into feature maps. The `CenterNetFeatureExtractor` base class defines the interface with `preprocess()`, `call()`, and properties like `out_stride`.

- **Target Assigner**: Assigns ground truth labels and boxes to anchors/predictions during training. Uses similarity calculators and matchers to determine positive/negative examples.

Sources: [research/object_detection/builders/model_builder.py:16-274](), [research/object_detection/meta_architectures/center_net_meta_arch.py:46-149](), [research/object_detection/core/target_assigner.py:67-99]()

## CenterNet Model Architecture

CenterNet is a keypoint-based object detection approach that represents objects as points (their centers) rather than bounding boxes. It is the primary focus of the research object detection branch.

```mermaid
graph TB
    subgraph "CenterNet Meta Architecture"
        CenterNetModel["center_net_meta_arch.CenterNetMetaArch"]
        
        CenterNetModel --> FeatureExtraction["Feature Extraction<br/>Backbone Network"]
        CenterNetModel --> PredictionHeads["Prediction Heads"]
        CenterNetModel --> Postprocessing["Postprocessing"]
    end
    
    subgraph "Feature Extractors (out_stride=4)"
        ResNetV2["resnet_v2_50/101<br/>center_net_resnet_feature_extractor"]
        ResNetV1FPN["resnet_v1_18/34/50/101_fpn<br/>center_net_resnet_v1_fpn_feature_extractor"]
        Hourglass["hourglass_10/20/32/52/104<br/>center_net_hourglass_feature_extractor"]
        MobileNetV2["mobilenet_v2<br/>center_net_mobilenet_v2_feature_extractor"]
        MobileNetV2FPN["mobilenet_v2_fpn<br/>center_net_mobilenet_v2_fpn_feature_extractor"]
    end
    
    subgraph "Prediction Heads (make_prediction_net)"
        CenterHeatmap["Object Center Heatmap<br/>class scores"]
        BoxOffset["Box Offset<br/>y, x offsets"]
        BoxSize["Box Height/Width<br/>h, w predictions"]
        KeypointHeatmap["Keypoint Heatmap<br/>(optional)"]
        KeypointOffset["Keypoint Offset<br/>(optional)"]
        KeypointRegression["Keypoint Regression<br/>(optional)"]
    end
    
    subgraph "Postprocessing Functions"
        TopK["top_k_feature_map_locations()<br/>Extract peak locations"]
        PredToBoxes["prediction_tensors_to_boxes()<br/>Convert to bounding boxes"]
        PredToKpts["prediction_tensors_to_keypoint_candidates()<br/>Convert to keypoints"]
    end
    
    FeatureExtraction --> ResNetV2
    FeatureExtraction --> ResNetV1FPN
    FeatureExtraction --> Hourglass
    FeatureExtraction --> MobileNetV2
    FeatureExtraction --> MobileNetV2FPN
    
    PredictionHeads --> CenterHeatmap
    PredictionHeads --> BoxOffset
    PredictionHeads --> BoxSize
    PredictionHeads --> KeypointHeatmap
    PredictionHeads --> KeypointOffset
    PredictionHeads --> KeypointRegression
    
    Postprocessing --> TopK
    Postprocessing --> PredToBoxes
    Postprocessing --> PredToKpts
    
    style CenterNetModel fill:#f9f9f9
```

**Architecture Details:**

**Feature Extractors** all produce feature maps with an output stride of 4 (i.e., output resolution is 1/4 of input resolution). The `CenterNetFeatureExtractor` base class defines:
- `preprocess()`: Normalizes images using channel means and standard deviations
- `call()`: Applies the backbone network
- `out_stride` property: Returns the output stride (always 4)
- `num_feature_outputs` property: Number of feature maps returned

**Prediction Heads** are constructed using `make_prediction_net()` which creates a sequence of convolutional layers followed by a 1x1 conv to produce the desired output channels. Key parameters:
- `num_out_channels`: Number of output channels
- `kernel_sizes`: List of kernel sizes for intermediate convolutions
- `num_filters`: List of filter counts for intermediate convolutions
- `bias_fill`: Optional bias initialization (e.g., -2.19 for focal loss)
- `use_depthwise`: Whether to use depthwise separable convolutions

**Postprocessing** extracts detections from heatmaps:
- `top_k_feature_map_locations()`: Finds top-k peak locations in heatmaps using max pooling to suppress nearby peaks
- `prediction_tensors_to_boxes()`: Combines y/x indices, offsets, and height/width predictions to form bounding boxes
- `prediction_tensors_to_keypoint_candidates()`: Extracts keypoint locations from keypoint heatmaps and offsets

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:46-213](), [research/object_detection/meta_architectures/center_net_meta_arch.py:260-369](), [research/object_detection/meta_architectures/center_net_meta_arch.py:371-427]()

## Feature Extractor Implementations

CenterNet supports multiple backbone architectures through a consistent interface. All feature extractors inherit from `CenterNetFeatureExtractor` and produce feature maps at stride 4.

### ResNet Backbones

**ResNet V2** (`center_net_resnet_feature_extractor.py`):
- Supports ResNet-50 and ResNet-101 variants
- Uses ResNetV2 architecture with pre-activation
- Adds upsampling layers to achieve stride 4 output
- No FPN, direct upsampling from conv5 features

**ResNet V1 + FPN** (`center_net_resnet_v1_fpn_feature_extractor.py`):
- Supports ResNet-18, ResNet-34, ResNet-50, ResNet-101
- Uses Feature Pyramid Network (FPN) architecture
- Builds top-down feature maps by merging upsampled features with skip connections
- Feature map sizes: [h/4, w/4, 64], [h/8, w/8, 128], [h/16, w/16, 256], [h/32, w/32, 256]
- Final output is h/4, w/4 with strong semantic and localization information

Sources: [research/object_detection/models/center_net_resnet_feature_extractor.py:26-48](), [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py:39-75]()

### Hourglass Network

**Hourglass** (`center_net_hourglass_feature_extractor.py`):
- Implements the Hourglass architecture from "Stacked Hourglass Networks"
- Variants: hourglass-10, 20, 32, 52, 104 (numbers indicate depth)
- Uses repeated downsample-upsample modules with skip connections
- Each hourglass produces a feature map that can be used for multi-scale prediction
- Native stride 4 output without additional upsampling

Sources: [research/object_detection/models/center_net_hourglass_feature_extractor.py:25-64]()

### MobileNet Backbones

**MobileNet V2** (`center_net_mobilenet_v2_feature_extractor.py`):
- Lightweight architecture for mobile deployment
- Uses MobileNetV2 with inverted residual blocks
- Adds upsampling layers to achieve stride 4

**MobileNet V2 + FPN** (`center_net_mobilenet_v2_fpn_feature_extractor.py`):
- Combines MobileNetV2 with FPN for better multi-scale features
- Skip layers: 'block_2_add', 'block_5_add', 'block_9_add', 'out_relu'
- Top-down pathway merges features with progressively more channels: 64→32→24
- Optional depthwise separable convolutions for FPN layers
- Configurable upsampling interpolation (nearest or bilinear)

Sources: [research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py:27-48](), [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py:33-118]()

## Model Builder and Configuration

The `model_builder` module provides a factory pattern for constructing detection models from protocol buffer configurations. This enables configuration-driven model construction without code changes.

### Feature Extractor Maps

The builder maintains mappings from string identifiers to feature extractor classes/functions:

**CenterNet Extractors** (`CENTER_NET_EXTRACTOR_FUNCTION_MAP`):
```
'resnet_v2_50', 'resnet_v2_101'
'resnet_v1_18_fpn', 'resnet_v1_34_fpn', 'resnet_v1_50_fpn', 'resnet_v1_101_fpn'
'hourglass_10', 'hourglass_20', 'hourglass_32', 'hourglass_52', 'hourglass_104'
'mobilenet_v2', 'mobilenet_v2_fpn', 'mobilenet_v2_fpn_sep_conv'
```

**SSD Keras Extractors** (`SSD_KERAS_FEATURE_EXTRACTOR_CLASS_MAP`):
```
'ssd_mobilenet_v1_keras', 'ssd_mobilenet_v1_fpn_keras'
'ssd_mobilenet_v2_keras', 'ssd_mobilenet_v2_fpn_keras'
'ssd_resnet50_v1_fpn_keras', 'ssd_resnet101_v1_fpn_keras', 'ssd_resnet152_v1_fpn_keras'
'ssd_efficientnet-b0/1/2/3/4/5/6/7_bifpn_keras'
```

**Faster R-CNN Keras Extractors** (`FASTER_RCNN_KERAS_FEATURE_EXTRACTOR_CLASS_MAP`):
```
'faster_rcnn_resnet50_keras', 'faster_rcnn_resnet101_keras', 'faster_rcnn_resnet152_keras'
'faster_rcnn_inception_resnet_v2_keras'
'faster_rcnn_resnet50/101/152_fpn_keras'
```

Sources: [research/object_detection/builders/model_builder.py:149-184]()

### Building Models

The main entry point is `build()` which dispatches based on model type:

```python
# From model_builder.py
def build(model_config, is_training, add_summaries=True):
    # Dispatches to:
    # - _build_ssd_model() for SSD
    # - _build_faster_rcnn_model() for Faster R-CNN / Mask R-CNN
    # - CenterNet construction (various paths)
```

Each builder function:
1. Extracts configuration parameters from the proto
2. Constructs the feature extractor
3. Builds prediction heads (box predictors)
4. Configures losses and matchers
5. Creates the meta-architecture instance

Sources: [research/object_detection/builders/model_builder.py:266-274](), [research/object_detection/builders/model_builder.py:396-496](), [research/object_detection/builders/model_builder.py:597-773]()

## Target Assignment for Object Detection

Target assignment is the process of matching ground truth annotations to anchors or predictions during training. The `TargetAssigner` class implements this using a configurable pipeline.

```mermaid
graph LR
    subgraph "Target Assignment Pipeline"
        Anchors["Anchors<br/>BoxList"]
        GTBoxes["Ground Truth Boxes<br/>BoxList"]
        
        Anchors --> Similarity["RegionSimilarityCalculator<br/>compute pairwise similarity"]
        GTBoxes --> Similarity
        
        Similarity --> MatchMatrix["Similarity Matrix<br/>[N_anchors, M_gt]"]
        MatchMatrix --> Matcher["Matcher<br/>assign anchors to GT"]
        Matcher --> Matches["Match Results<br/>matched/unmatched/ignored"]
        
        Matches --> ClsTargets["assign_classification_targets()"]
        Matches --> RegTargets["assign_regression_targets()"]
        Matches --> ClsWeights["assign_classification_weights()"]
        Matches --> RegWeights["assign_regression_weights()"]
        
        GTBoxes --> BoxCoder["BoxCoder<br/>encode GT boxes"]
        Anchors --> BoxCoder
        BoxCoder --> RegTargets
    end
    
    subgraph "Similarity Calculators"
        IouSim["IouSimilarity"]
        IoaSim["IoaSimilarity"]
        NegSqDist["NegSqDistSimilarity"]
        ThresholdedIou["ThresholdedIouSimilarity"]
    end
    
    subgraph "Matchers"
        ArgMaxMatcher["ArgMaxMatcher<br/>greedy best match"]
        HungarianMatcher["HungarianMatcher<br/>optimal assignment"]
    end
    
    Similarity -.implements.-> IouSim
    Similarity -.implements.-> IoaSim
    Similarity -.implements.-> NegSqDist
    Similarity -.implements.-> ThresholdedIou
    
    Matcher -.implements.-> ArgMaxMatcher
    Matcher -.implements.-> HungarianMatcher
    
    style Similarity fill:#f9f9f9
    style Matcher fill:#f9f9f9
    style BoxCoder fill:#f9f9f9
```

**Target Assignment Process:**

1. **Compute Similarity**: `RegionSimilarityCalculator.compare()` computes pairwise similarity between anchors and ground truth boxes
   - `IouSimilarity`: Intersection over Union
   - `IoaSimilarity`: Intersection over Area
   - `NegSqDistSimilarity`: Negative squared distance
   - `ThresholdedIouSimilarity`: IOU with score threshold

2. **Match Anchors to Ground Truth**: `Matcher.match()` assigns each anchor to a ground truth box or marks it as background/ignored
   - `ArgMaxMatcher`: Greedy assignment using threshold-based rules
   - `HungarianMatcher`: Optimal bipartite matching

3. **Encode Targets**: `BoxCoder.encode()` transforms ground truth boxes into training targets relative to anchors
   - `FasterRcnnBoxCoder`: Used by Faster R-CNN (parameterized by scale factors)
   - `MeanStddevBoxCoder`: Generic encoder with mean/stddev normalization
   - `KeypointBoxCoder`: Encodes boxes with keypoints

4. **Assign Weights**: Determines which anchors contribute to loss
   - Positive matches (matched to GT): weight 1.0
   - Negative matches (background): weight controlled by `negative_class_weight`
   - Ignored matches (ambiguous): weight 0.0

Sources: [research/object_detection/core/target_assigner.py:67-230](), [research/object_detection/core/region_similarity_calculator.py:35-61](), [research/object_detection/core/region_similarity_calculator.py:63-80]()

## DeepMAC: Deep Mask Heads for CenterNet

DeepMAC (Deep Mask heads above CenterNet) extends CenterNet with instance segmentation capabilities by adding a mask prediction network on top of the object detection predictions.

**Architecture Components:**

1. **Instance Embeddings**: Per-detection feature vectors extracted from the CenterNet backbone
2. **Pixel Embeddings**: Dense spatial feature maps from the backbone
3. **Mask Network**: A neural network (Hourglass, ResNet, or fully connected) that combines instance and pixel embeddings to predict masks
4. **Weak Supervision**: Optional training with box-level or point-level annotations instead of full masks

**Key Classes:**

- `DeepMACMetaArch`: Extends `CenterNetMetaArch` to add mask prediction
- `DeepMACParams`: Configuration dataclass containing all DeepMAC-specific parameters
- `_get_deepmac_network_by_type()`: Factory for creating mask networks (hourglass10/20/32/52/100, resnet variants, fully connected)

**Loss Components:**

- **Deep Mask Estimation Loss**: Supervised loss when mask annotations are available
- **Box Consistency Loss**: Weak supervision ensuring masks are consistent with predicted boxes
- **Feature Consistency Loss**: Self-supervised loss encouraging similar features to have similar mask predictions
- **Augmented Self-Supervision Loss**: Self-supervised loss using augmented views of the same image
- **Pointly Supervised Loss**: Weak supervision using point annotations instead of full masks

Sources: [research/object_detection/meta_architectures/deepmac_meta_arch.py:1-93](), [research/object_detection/meta_architectures/deepmac_meta_arch.py:131-168]()

## Integration with Core Training Framework

Computer vision models in the `official/vision/` directory integrate with the core training framework described in [Core Training Framework](#2).

**Key Integration Points:**

1. **Task Interface**: Vision models implement `BaseTask` with task-specific `build_model()`, `build_losses()`, and `build_metrics()` methods

2. **Input Pipeline**: Use `InputReader` to construct `tf.data.Dataset` pipelines with preprocessing and augmentation

3. **Configuration**: Vision model configurations extend `TaskConfig` and `ModelConfig` for type-safe configuration management

4. **Training Loop**: Leverage `orbit.Controller` and `StandardTrainer` for distributed training across GPUs/TPUs

5. **Model Export**: Vision models can be exported to SavedModel format for deployment using the standard export interface

The research object detection models have a separate training infrastructure in `model_lib_v2.py` that provides similar functionality but is specialized for detection workflows. See [Object Detection Training Pipeline](#4.1.2) for details.

Sources: [official/README.md:44-73](), Diagram 2 and Diagram 3 from context

---

# Page: Object Detection

# Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/object_detection/builders/model_builder.py](research/object_detection/builders/model_builder.py)
- [research/object_detection/builders/model_builder_tf2_test.py](research/object_detection/builders/model_builder_tf2_test.py)
- [research/object_detection/core/region_similarity_calculator.py](research/object_detection/core/region_similarity_calculator.py)
- [research/object_detection/core/region_similarity_calculator_test.py](research/object_detection/core/region_similarity_calculator_test.py)
- [research/object_detection/core/target_assigner.py](research/object_detection/core/target_assigner.py)
- [research/object_detection/core/target_assigner_test.py](research/object_detection/core/target_assigner_test.py)
- [research/object_detection/meta_architectures/center_net_meta_arch.py](research/object_detection/meta_architectures/center_net_meta_arch.py)
- [research/object_detection/meta_architectures/center_net_meta_arch_tf2_test.py](research/object_detection/meta_architectures/center_net_meta_arch_tf2_test.py)
- [research/object_detection/meta_architectures/deepmac_meta_arch.py](research/object_detection/meta_architectures/deepmac_meta_arch.py)
- [research/object_detection/meta_architectures/deepmac_meta_arch_test.py](research/object_detection/meta_architectures/deepmac_meta_arch_test.py)
- [research/object_detection/models/center_net_hourglass_feature_extractor.py](research/object_detection/models/center_net_hourglass_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py](research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_feature_extractor_tf2_test.py](research/object_detection/models/center_net_mobilenet_v2_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py](research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor_tf2_test.py](research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_resnet_feature_extractor.py](research/object_detection/models/center_net_resnet_feature_extractor.py)
- [research/object_detection/models/center_net_resnet_feature_extractor_tf2_test.py](research/object_detection/models/center_net_resnet_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py](research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py)
- [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor_tf2_test.py](research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor_tf2_test.py)
- [research/object_detection/packages/tf2/setup.py](research/object_detection/packages/tf2/setup.py)
- [research/object_detection/protos/center_net.proto](research/object_detection/protos/center_net.proto)
- [research/object_detection/utils/target_assigner_utils.py](research/object_detection/utils/target_assigner_utils.py)
- [research/object_detection/utils/target_assigner_utils_test.py](research/object_detection/utils/target_assigner_utils_test.py)

</details>



## Purpose and Scope

This document covers the object detection frameworks in the TensorFlow Models repository, including both the research Object Detection API (`research/object_detection/`) and official detection models. The page focuses on the overall architecture, meta-architectures (especially CenterNet), model building patterns, and target assignment mechanisms.

For detailed information about specific components:
- CenterNet meta-architecture details: [4.1.1](#4.1.1)
- Object detection training pipeline: [4.1.2](#4.1.2)
- Semantic segmentation models: [4.2](#4.2)
- Panoptic segmentation models: [4.3](#4.3)

## System Architecture Overview

The object detection system consists of two main implementations:

```mermaid
graph TB
    subgraph "Research Object Detection API"
        ResearchAPI["research/object_detection/"]
        ResearchAPI --> MetaArch["meta_architectures/"]
        ResearchAPI --> Builders["builders/"]
        ResearchAPI --> Core["core/"]
        ResearchAPI --> Models["models/"]
        
        MetaArch --> CenterNetMeta["center_net_meta_arch.py"]
        MetaArch --> FasterRCNNMeta["faster_rcnn_meta_arch.py"]
        MetaArch --> SSDMeta["ssd_meta_arch.py"]
        MetaArch --> DeepMACMeta["deepmac_meta_arch.py"]
        
        Builders --> ModelBuilder["model_builder.py"]
        Core --> TargetAssigner["target_assigner.py"]
        Core --> RegionSim["region_similarity_calculator.py"]
        
        Models --> FeatureExtractors["Feature Extractors<br/>ResNet, MobileNet, Hourglass"]
    end
    
    subgraph "Official Vision Models"
        OfficialVision["official/vision/"]
        OfficialVision --> VisionTasks["Detection Tasks"]
        OfficialVision --> VisionBackbones["Backbones"]
        VisionTasks --> RetinaNet["RetinaNet"]
        VisionTasks --> MaskRCNN["Mask R-CNN"]
    end
```

**Sources:** [research/object_detection/meta_architectures/center_net_meta_arch.py:1-100](), [research/object_detection/builders/model_builder.py:1-100](), [research/object_detection/core/target_assigner.py:1-100]()

## Model Builder Factory Pattern

The `model_builder` module provides a factory for constructing detection models from Protocol Buffer configurations.

### Model Building Flow

```mermaid
graph TB
    ProtoConfig["model_pb2.DetectionModel"]
    Build["model_builder.build()"]
    
    ProtoConfig --> Build
    
    Build --> CheckExtractor["_check_feature_extractor_exists()"]
    
    CheckExtractor --> BuildSSD["_build_ssd_model()"]
    CheckExtractor --> BuildFasterRCNN["_build_faster_rcnn_model()"]
    CheckExtractor --> BuildCenterNet["_build_center_net_model()"]
    
    BuildSSD --> ExtractorSSD["_build_ssd_feature_extractor()"]
    BuildFasterRCNN --> ExtractorFRCNN["_build_faster_rcnn_keras_feature_extractor()"]
    BuildCenterNet --> ExtractorCN["_build_center_net_feature_extractor()"]
    
    ExtractorSSD --> SSDMetaArch["ssd_meta_arch.SSDMetaArch"]
    ExtractorFRCNN --> FasterRCNNMetaArch["faster_rcnn_meta_arch.FasterRCNNMetaArch"]
    ExtractorCN --> CenterNetMetaArch["center_net_meta_arch.CenterNetMetaArch"]
    
    BuildSSD --> Components["Build Components:<br/>box_predictor, anchor_generator,<br/>target_assigner, losses"]
    BuildFasterRCNN --> Components
    BuildCenterNet --> Components
```

**Sources:** [research/object_detection/builders/model_builder.py:266-274](), [research/object_detection/builders/model_builder.py:396-496](), [research/object_detection/builders/model_builder.py:597-800]()

### Feature Extractor Maps

Feature extractors are registered in version-specific maps:

| Meta-Architecture | TF2 Feature Extractor Map | Example Entries |
|-------------------|--------------------------|-----------------|
| CenterNet | `CENTER_NET_EXTRACTOR_FUNCTION_MAP` | `resnet_v2_50`, `resnet_v2_101`, `hourglass_104`, `mobilenet_v2_fpn` |
| SSD | `SSD_KERAS_FEATURE_EXTRACTOR_CLASS_MAP` | `ssd_resnet50_v1_fpn_keras`, `ssd_mobilenet_v2_keras`, `ssd_efficientnet-b0_bifpn_keras` |
| Faster R-CNN | `FASTER_RCNN_KERAS_FEATURE_EXTRACTOR_CLASS_MAP` | `faster_rcnn_resnet101_keras`, `faster_rcnn_resnet50_fpn_keras` |

**Sources:** [research/object_detection/builders/model_builder.py:149-184]()

### Feature Extractor Construction

Example for SSD:

```python
# From _build_ssd_feature_extractor
feature_extractor_class = SSD_KERAS_FEATURE_EXTRACTOR_CLASS_MAP[feature_type]
kwargs = {
    'is_training': is_training,
    'depth_multiplier': depth_multiplier,
    'min_depth': min_depth,
    'pad_to_multiple': pad_to_multiple,
    'use_explicit_padding': use_explicit_padding,
    'use_depthwise': use_depthwise,
    'conv_hyperparams': conv_hyperparams,
    'freeze_batchnorm': freeze_batchnorm
}
return feature_extractor_class(**kwargs)
```

**Sources:** [research/object_detection/builders/model_builder.py:276-394]()

## CenterNet Meta-Architecture

CenterNet represents objects as single points at their bounding box centers, avoiding anchor boxes.

### Core Architecture Components

```mermaid
graph TB
    Input["Input Image<br/>[batch, H, W, 3]"]
    
    subgraph "CenterNetFeatureExtractor"
        Preprocess["preprocess()<br/>channel normalization"]
        Backbone["call()<br/>Feature Extraction"]
    end
    
    Input --> Preprocess
    Preprocess --> Backbone
    
    subgraph "Prediction Heads"
        Backbone --> ObjCenter["Object Center Head<br/>make_prediction_net()<br/>output: [batch, H/4, W/4, num_classes]"]
        Backbone --> Offset["Offset Head<br/>output: [batch, H/4, W/4, 2]"]
        Backbone --> Scale["Scale Head<br/>output: [batch, H/4, W/4, 2]"]
        Backbone --> Keypoint["Keypoint Heads (optional)<br/>heatmap, offset, regression"]
        Backbone --> Mask["Mask Head (optional)<br/>DeepMAC"]
    end
    
    subgraph "Postprocessing"
        ObjCenter --> TopK["top_k_feature_map_locations()<br/>find peaks in heatmap"]
        TopK --> Indices["y_indices, x_indices, channel_indices"]
        Indices --> BoxConv["prediction_tensors_to_boxes()<br/>gather offsets & scales"]
        Offset --> BoxConv
        Scale --> BoxConv
        BoxConv --> Boxes["Detection Boxes"]
    end
```

**Sources:** [research/object_detection/meta_architectures/center_net_meta_arch.py:46-150](), [research/object_detection/meta_architectures/center_net_meta_arch.py:151-213](), [research/object_detection/meta_architectures/center_net_meta_arch.py:260-369]()

### Feature Extractor Base Class

The `CenterNetFeatureExtractor` base class defines the interface:

```python
class CenterNetFeatureExtractor(tf.keras.Model):
    def __init__(self, channel_means=(0., 0., 0.), 
                 channel_stds=(1., 1., 1.), 
                 bgr_ordering=False):
        # Initialization with normalization parameters
    
    def preprocess(self, inputs):
        # Normalizes images: (inputs - channel_means) / channel_stds
        # Optionally converts RGB to BGR
    
    @abc.abstractmethod
    def call(self, inputs):
        # Returns feature maps from backbone
        
    @property
    @abc.abstractmethod
    def out_stride(self):
        # Stride of output feature map (typically 4)
        
    @property
    @abc.abstractmethod
    def num_feature_outputs(self):
        # Number of feature maps returned
```

**Sources:** [research/object_detection/meta_architectures/center_net_meta_arch.py:46-150]()

### Available Feature Extractors

| Implementation | File | Backbone | Output Stride | Key Features |
|----------------|------|----------|---------------|--------------|
| `CenterNetResnetFeatureExtractor` | `center_net_resnet_feature_extractor.py` | ResNet-50/101 v2 | 4 | Deformable convolutions for upsampling |
| `CenterNetResnetV1FpnFeatureExtractor` | `center_net_resnet_v1_fpn_feature_extractor.py` | ResNet-18/34/50/101 v1 | 4 | FPN with top-down pathway |
| `CenterNetHourglassFeatureExtractor` | `center_net_hourglass_feature_extractor.py` | Hourglass-10/20/32/52/104 | 4 | Stacked hourglass modules |
| `CenterNetMobileNetV2FeatureExtractor` | `center_net_mobilenet_v2_feature_extractor.py` | MobileNet v2 | 4 | Lightweight, mobile-optimized |
| `CenterNetMobileNetV2FPNFeatureExtractor` | `center_net_mobilenet_v2_fpn_feature_extractor.py` | MobileNet v2 + FPN | 4 | FPN with optional separable convs |

**Sources:** [research/object_detection/models/center_net_resnet_feature_extractor.py:26-150](), [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py:39-150](), [research/object_detection/models/center_net_hourglass_feature_extractor.py:25-100](), [research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py:27-100](), [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py:33-150]()

### Prediction Head Construction

The `make_prediction_net` function creates task-specific prediction heads:

```python
def make_prediction_net(num_out_channels, 
                        kernel_sizes=(3), 
                        num_filters=(256),
                        bias_fill=None, 
                        use_depthwise=False, 
                        name=None,
                        unit_height_conv=True):
    """Creates a sequential network for predictions.
    
    Args:
        num_out_channels: Final output channels
        kernel_sizes: List of kernel sizes for intermediate layers
        num_filters: List of filter counts for intermediate layers
        bias_fill: Initial bias for final layer (e.g., -2.19 for focal loss)
        use_depthwise: Use SeparableConv2D instead of Conv2D
        unit_height_conv: Use asymmetric kernels [1, k] instead of [k, k]
    
    Returns:
        Sequential model: [batch, H, W, in_channels] -> [batch, H, W, num_out_channels]
    """
```

**Sources:** [research/object_detection/meta_architectures/center_net_meta_arch.py:151-213]()

### Peak Detection and Top-K Selection

Object centers are detected by finding local maxima in the heatmap:

```mermaid
graph LR
    Heatmap["Heatmap<br/>[B, H, W, C]"]
    MaxPool["tf.nn.max_pool()<br/>kernel_size=3, stride=1"]
    Compare["Peak Mask<br/>abs(heatmap - pooled) < epsilon"]
    Filter["Multiply:<br/>heatmap * peak_mask"]
    Flatten["Flatten to<br/>[B, H*W*C]"]
    TopK["tf.math.top_k()"]
    Unpack["row_col_channel_indices_from_flattened_indices()"]
    
    Heatmap --> MaxPool
    MaxPool --> Compare
    Heatmap --> Compare
    Compare --> Filter
    Heatmap --> Filter
    Filter --> Flatten
    Flatten --> TopK
    TopK --> Unpack
    Unpack --> YIndices["y_indices"]
    Unpack --> XIndices["x_indices"]
    Unpack --> ChannelIndices["channel_indices"]
```

**Key parameters:**
- `max_pool_kernel_size`: Size of neighborhood for peak detection (default 3)
- `k`: Number of top detections to retrieve (default 100)
- `per_channel`: If True, returns top-k per class; if False, top-k overall

**Sources:** [research/object_detection/meta_architectures/center_net_meta_arch.py:260-369]()

### Box Construction from Predictions

Once peaks are identified, boxes are constructed from offset and scale predictions:

```python
def prediction_tensors_to_boxes(y_indices, x_indices, 
                                height_width_predictions,
                                offset_predictions):
    # 1. Gather height/width at detected centers
    # combined_indices = [batch_idx, y_indices, x_indices]
    # new_height_width = tf.gather_nd(height_width_predictions, combined_indices)
    
    # 2. Gather offsets at detected centers
    # offsets = tf.gather_nd(offset_predictions, combined_indices)
    
    # 3. Compute box corners
    # ymin = y_indices + y_offsets - heights / 2.0
    # xmin = x_indices + x_offsets - widths / 2.0
    # ymax = y_indices + y_offsets + heights / 2.0
    # xmax = x_indices + x_offsets + widths / 2.0
    
    # 4. Clip to image bounds
    # boxes = tf.stack([ymin, xmin, ymax, xmax], axis=2)
```

**Sources:** [research/object_detection/meta_architectures/center_net_meta_arch.py:371-427]()

## Target Assignment System

Target assignment matches ground truth annotations to prediction locations for supervised training.

### TargetAssigner Architecture

```mermaid
graph TB
    subgraph "TargetAssigner Components"
        TA["TargetAssigner.__init__()"]
        SimilarityCalc["similarity_calc:<br/>RegionSimilarityCalculator"]
        Matcher["matcher:<br/>Matcher"]
        BoxCoder["box_coder:<br/>BoxCoder"]
        NegWeight["negative_class_weight:<br/>float"]
        
        TA --> SimilarityCalc
        TA --> Matcher
        TA --> BoxCoder
        TA --> NegWeight
    end
    
    subgraph "assign() Method"
        Anchors["anchors: BoxList"]
        GTBoxes["groundtruth_boxes: BoxList"]
        GTLabels["groundtruth_labels"]
        
        Anchors --> CompareFn["similarity_calc.compare()<br/>pairwise similarity matrix"]
        GTBoxes --> CompareFn
        
        CompareFn --> MatchFn["matcher.match()<br/>assign anchors to GT"]
        
        MatchFn --> CreateReg["_create_regression_targets()<br/>box_coder.encode()"]
        MatchFn --> CreateCls["_create_classification_targets()"]
        MatchFn --> CreateRegW["_create_regression_weights()"]
        MatchFn --> CreateClsW["_create_classification_weights()"]
        
        GTBoxes --> CreateReg
        GTLabels --> CreateCls
        
        CreateReg --> RegTargets["reg_targets"]
        CreateCls --> ClsTargets["cls_targets"]
        CreateRegW --> RegWeights["reg_weights"]
        CreateClsW --> ClsWeights["cls_weights"]
    end
```

**Sources:** [research/object_detection/core/target_assigner.py:67-100](), [research/object_detection/core/target_assigner.py:106-231]()

### Assignment Process Details

The `assign` method performs the following steps:

| Step | Method | Input | Output | Description |
|------|--------|-------|--------|-------------|
| 1 | `similarity_calc.compare()` | anchors, GT boxes | `[N, M]` similarity matrix | Computes pairwise similarity (e.g., IoU) |
| 2 | `matcher.match()` | similarity matrix | match results | Assigns each anchor to GT box, background, or ignore |
| 3 | `_create_regression_targets()` | anchors, GT boxes, match | `[N, box_code_dim]` | Encodes GT boxes relative to matched anchors |
| 4 | `_create_classification_targets()` | GT labels, match | `[N, label_dim]` | Assigns class labels to anchors |
| 5 | `_create_regression_weights()` | match, GT weights | `[N]` | Assigns weights (1 for matched, 0 for unmatched/ignored) |
| 6 | `_create_classification_weights()` | match, GT weights | `[N]` | Assigns weights (1 for matched, negative_class_weight for unmatched, 0 for ignored) |

**Match result interpretation:**
- `match[i] >= 0`: Anchor i is matched to ground truth box `match[i]`
- `match[i] == -1`: Anchor i is background (unmatched)
- `match[i] == -2`: Anchor i is ignored (insufficient overlap)

**Sources:** [research/object_detection/core/target_assigner.py:106-231]()

### Region Similarity Calculators

Multiple similarity metrics are available:

```mermaid
graph TB
    Base["RegionSimilarityCalculator<br/>Abstract Base Class"]
    
    Base --> IOU["IouSimilarity<br/>Intersection over Union"]
    Base --> NegSqDist["NegSqDistSimilarity<br/>Negative Squared Distance"]
    Base --> IOA["IoaSimilarity<br/>Intersection over Area"]
    Base --> Thresholded["ThresholdedIouSimilarity<br/>IoU with Score Threshold"]
    Base --> DETR["DETRSimilarity<br/>Weighted L1 + GIoU + Classification"]
    
    IOU --> IOU_compare["box_list_ops.iou()"]
    NegSqDist --> SqDist_compare["-1 * box_list_ops.sq_dist()"]
    IOA --> IOA_compare["box_list_ops.ioa()"]
    Thresholded --> Threshold_compare["IoU > threshold ? score : 0"]
    DETR --> DETR_compare["-(L1_weight*L1 + GIoU_weight*(1-GIoU) - cls_score)"]
```

**Sources:** [research/object_detection/core/region_similarity_calculator.py:35-193]()

### Standard Target Assigner Configurations

The `create_target_assigner` factory function provides pre-configured assigners:

```python
def create_target_assigner(reference, stage=None, 
                          negative_class_weight=1.0, 
                          use_matmul_gather=False):
    """Factory for standard target assigners.
    
    Args:
        reference: 'FasterRCNN', 'FastRCNN', or 'Multibox'
        stage: 'proposal' or 'detection' (for FasterRCNN)
        negative_class_weight: Weight for negative anchors
        use_matmul_gather: Use matmul-based gather for TPU
    """
```

| Reference | Stage | Similarity | Matcher Configuration | Box Coder |
|-----------|-------|------------|----------------------|-----------|
| `FasterRCNN` | `proposal` | IoU | matched ≥ 0.7, unmatched < 0.3, force match | `FasterRcnnBoxCoder(scale=[10,10,5,5])` |
| `FasterRCNN` | `detection` | IoU | matched ≥ 0.5, negatives < unmatched | `FasterRcnnBoxCoder(scale=[10,10,5,5])` |
| `FastRCNN` | N/A | IoU | matched ≥ 0.5, unmatched < 0.1 | `FasterRcnnBoxCoder()` |
| `Multibox` | `proposal` | Neg Sq Dist | Greedy Bipartite | `MeanStddevBoxCoder()` |

**Sources:** [research/object_detection/core/target_assigner.py:386-443]()

### Batched Target Assignment

The `batch_assign` function handles batched inputs:

```python
def batch_assign(target_assigner, anchors_batch, gt_box_batch,
                gt_class_targets_batch, unmatched_class_label=None,
                gt_weights_batch=None):
    """Batched assignment.
    
    Returns:
        batch_cls_targets: [batch_size, num_anchors, num_classes]
        batch_cls_weights: [batch_size, num_anchors, num_classes]
        batch_reg_targets: [batch_size, num_anchors, box_code_dim]
        batch_reg_weights: [batch_size, num_anchors]
        batch_match: [batch_size, num_anchors]
    """
    # For each batch element:
    #   1. Call target_assigner.assign()
    #   2. Stack results across batch
```

**Sources:** [research/object_detection/core/target_assigner.py:445-532]()

## DeepMAC: Instance Segmentation Extension

DeepMAC extends CenterNet with instance segmentation by adding mask prediction heads.

### DeepMAC Architecture

```mermaid
graph TB
    subgraph "CenterNet Base"
        Features["Feature Maps<br/>from CenterNet backbone"]
        DetBoxes["Detected Boxes<br/>from object detection"]
        Classes["Detected Classes"]
    end
    
    subgraph "DeepMAC Components"
        Features --> PixelEmbed["Pixel Embedding Head<br/>[B, H, W, pixel_embedding_dim]"]
        Features --> InstanceEmbed["Instance Embedding Head<br/>[B, num_instances, dim]"]
        
        DetBoxes --> ROICrop["ROI Crop/Resize"]
        PixelEmbed --> ROICrop
        
        ROICrop --> MaskNetwork["Mask Network<br/>(Hourglass/ResNet/FC)"]
        InstanceEmbed --> MaskNetwork
        
        MaskNetwork --> Masks["Instance Masks<br/>[B, num_instances, mask_H, mask_W]"]
    end
    
    subgraph "Training Losses"
        Masks --> MaskLoss["Mask Estimation Loss<br/>Dice/BCE"]
        Masks --> BoxConsist["Box Consistency Loss"]
        Masks --> FeatConsist["Feature Consistency Loss"]
        Masks --> AugSelfSup["Augmented Self-Supervision"]
    end
```

**Sources:** [research/object_detection/meta_architectures/deepmac_meta_arch.py:1-100]()

### DeepMAC Configuration

The `DeepMACParams` namedtuple defines the configuration:

```python
DeepMACParams = collections.namedtuple('DeepMACParams', [
    'classification_loss',          # Loss for mask prediction
    'dim',                          # Instance embedding dimension
    'task_loss_weight',             # Overall mask task weight
    'pixel_embedding_dim',          # Dimension of pixel embeddings
    'allowed_masked_classes_ids',   # Which classes get masks (e.g., [1] for person)
    'mask_size',                    # Output mask resolution
    'mask_num_subsamples',          # Subsample instances for efficiency (-1 = all)
    'use_xy',                       # Include x,y coords in embeddings
    'network_type',                 # 'hourglass10', 'resnet', 'fully_connected'
    'use_instance_embedding',       # Use instance-level embeddings
    'num_init_channels',            # Initial channels in mask network
    'predict_full_resolution_masks', # Predict at full image resolution
    # ... additional parameters for losses and augmentation
])
```

**Sources:** [research/object_detection/meta_architectures/deepmac_meta_arch.py:54-76]()

### Mask Network Types

Available mask network architectures:

| Network Type | Function | Description |
|--------------|----------|-------------|
| `hourglass10/20/32/52/100` | `hourglass_network.hourglass_*()` | Stacked hourglass with symmetric encoder-decoder |
| `fully_connected` | `FullyConnectedMaskHead` | Simple fully connected layers |
| `resnet` | `ResNetMaskNetwork` | ResNet-based mask decoder |

The network takes concatenated pixel and instance embeddings and predicts per-instance masks.

**Sources:** [research/object_detection/meta_architectures/deepmac_meta_arch.py:131-168]()

### Weakly Supervised Training Losses

DeepMAC supports training with limited mask annotations through consistency losses:

**Box Consistency Loss:** Ensures predicted masks align with predicted/GT bounding boxes
- Checks that mask is non-zero inside box and zero outside
- Loss weight: `box_consistency_loss_weight`

**Feature Consistency Loss:** Encourages similar pixels (in feature space) to have similar masks
- Computes feature similarity between neighboring pixels
- Masks should be consistent for similar features
- Loss weight: `feature_consistency_loss_weight`

**Augmented Self-Supervision:** Uses augmented versions of the same image
- Applies random translation, scaling, flipping
- Masks should be consistent across augmentations
- Loss weight: `augmented_self_supervision_loss_weight`

**Pointly Supervised Loss:** Uses keypoint annotations as weak supervision
- Loss weight: `pointly_supervised_keypoint_loss_weight`

**Sources:** [research/object_detection/meta_architectures/deepmac_meta_arch.py:47-93]()

### Helper Functions for Mask Processing

```python
def subsample_instances(classes, weights, boxes, masks, num_subsamples):
    """Randomly subsample instances to num_subsamples for efficient training."""

def filter_masked_classes(masked_class_ids, classes, weights, masks):
    """Zero out masks for classes not in masked_class_ids list."""

def resize_instance_masks(masks, shape):
    """Resize [batch, num_instances, H, W] masks to new shape."""
    
def per_instance_no_class_overlap(classes, boxes, height, width):
    """Create masks that are 1 inside boxes but 0 where boxes of same class overlap."""
```

**Sources:** [research/object_detection/meta_architectures/deepmac_meta_arch.py:95-289]()

## Configuration System

Models are configured using Protocol Buffers for type safety and validation.

### CenterNet Proto Structure

```
CenterNet {
  num_classes: 90
  
  feature_extractor {
    type: "hourglass_104"
    channel_means: [104.01, 114.03, 119.91]
    channel_stds: [73.60, 69.89, 70.91]
  }
  
  image_resizer {
    keep_aspect_ratio_resizer {
      min_dimension: 512
      max_dimension: 512
    }
  }
  
  object_center_params {
    object_center_loss_weight: 1.0
    heatmap_bias_init: -2.19
    min_box_overlap_iou: 0.7
    max_box_predictions: 100
    classification_loss {
      penalty_reduced_logistic_focal_loss {
        alpha: 2.0
        beta: 4.0
      }
    }
  }
  
  object_detection_task {
    task_loss_weight: 1.0
    offset_loss_weight: 1.0
    scale_loss_weight: 0.1
    localization_loss {
      l1_localization_loss {}
    }
  }
}
```

**Sources:** [research/object_detection/protos/center_net.proto:14-300]()

### PredictionHeadParams Configuration

Allows customization of prediction head architecture:

```protobuf
message PredictionHeadParams {
  repeated int32 num_filters = 1;    // [256, 128] creates 2 conv layers
  repeated int32 kernel_sizes = 2;   // [3, 3] uses 3x3 kernels for both
}
```

Example usage:
```
object_center_params {
  center_head_params {
    num_filters: 256
    num_filters: 256
    kernel_sizes: 3
    kernel_sizes: 3
  }
}
```

Creates a head with: Conv(256, 3x3) -> ReLU -> Conv(256, 3x3) -> ReLU -> Conv(num_classes, 1x1)

**Sources:** [research/object_detection/protos/center_net.proto:36-49](), [research/object_detection/protos/center_net.proto:111-113]()

### KeypointEstimation Task Configuration

Each keypoint task is configured independently:

```protobuf
message KeypointEstimation {
  optional string task_name = 1;                    // "human_pose"
  optional float task_loss_weight = 2;              // Overall task weight
  optional string keypoint_class_name = 4;          // "/m/01g317" from label map
  
  map<string, float> keypoint_label_to_std = 5;    // Gaussian std per keypoint
  
  // Loss weights for different components
  optional float keypoint_regression_loss_weight = 6;
  optional float keypoint_heatmap_loss_weight = 7;
  optional float keypoint_offset_loss_weight = 8;
  optional float keypoint_depth_loss_weight = 21;
  
  // Detection parameters
  optional float keypoint_candidate_score_threshold = 10;
  optional int32 num_candidates_per_keypoint = 11;
  optional int32 peak_max_pool_kernel_size = 12;
  
  // Candidate ranking
  optional string candidate_ranking_mode = 16;      // "score_distance_ratio"
  optional float score_distance_offset = 22;
  
  // Advanced options
  optional bool per_keypoint_offset = 18;           // Separate offset per keypoint
  optional bool predict_depth = 19;                 // Predict keypoint depth
  optional bool per_keypoint_depth = 20;            // Separate depth per keypoint
}
```

**Sources:** [research/object_detection/protos/center_net.proto:130-294]()

## Utility Functions

### Coordinate Space Conversions

```mermaid
graph LR
    OutputSpace["Output Feature Space<br/>(stride=4)<br/>[0, H/4] x [0, W/4]"]
    NormSpace["Normalized Space<br/>[0, 1] x [0, 1]"]
    AbsSpace["Absolute Image Space<br/>[0, H] x [0, W]"]
    
    OutputSpace -->|"convert_strided_predictions_to_normalized_boxes()"| NormSpace
    OutputSpace -->|"* stride, clip to true_image_shape"| AbsSpace
    NormSpace -->|"* [H, W]"| AbsSpace
```

Key functions:

```python
def convert_strided_predictions_to_normalized_boxes(boxes, stride, true_image_shapes):
    """Converts boxes from output stride coordinates to normalized [0,1] coordinates."""

def convert_strided_predictions_to_normalized_keypoints(keypoint_coords, keypoint_scores, 
                                                        stride, true_image_shapes,
                                                        clip_to_window):
    """Converts keypoint predictions to normalized coordinates, optionally clipping."""
    
def row_col_channel_indices_from_flattened_indices(indices, width, num_channels):
    """Converts flat indices [0, H*W*C) to (row, col, channel) tuples."""
    # row_idx = indices // (width * num_channels)
    # col_idx = (indices // num_channels) % width
    # channel_idx = indices % num_channels
```

**Sources:** [research/object_detection/meta_architectures/center_net_meta_arch.py:1450-1650]()

### Valid Anchor Weights

Handles variable image sizes in batched processing:

```python
def get_valid_anchor_weights_in_flattened_image(true_image_shapes, height, width):
    """Creates weight masks for valid anchor positions.
    
    Args:
        true_image_shapes: [batch, 3] with actual (height, width, channels)
        height: int, padded height
        width: int, padded width
    
    Returns:
        weights: [batch, height * width] with 1.0 for valid positions, 0.0 for padding
    """
```

**Sources:** [research/object_detection/utils/target_assigner_utils.py:24-100]()

## Code Organization

```
research/object_detection/
├── meta_architectures/              # Meta-architecture implementations
│   ├── center_net_meta_arch.py     # CenterNet base class (importance: 65.85)
│   ├── deepmac_meta_arch.py        # DeepMAC mask extension (importance: 16.35)
│   ├── faster_rcnn_meta_arch.py    # Faster R-CNN two-stage detector
│   └── ssd_meta_arch.py            # SSD single-stage detector
│
├── builders/                        # Factory patterns for model construction
│   ├── model_builder.py            # Main model factory (importance: 47.33)
│   ├── anchor_generator_builder.py
│   ├── box_coder_builder.py
│   ├── losses_builder.py
│   └── post_processing_builder.py
│
├── core/                            # Core detection components
│   ├── target_assigner.py          # Target assignment (importance: 39.57)
│   ├── region_similarity_calculator.py  # Similarity metrics (importance: 13.66)
│   ├── box_coder.py                # Box encoding/decoding
│   ├── matcher.py                  # Anchor-GT matching
│   └── model.py                    # DetectionModel base class
│
├── models/                          # Feature extractors
│   ├── center_net_resnet_feature_extractor.py         # (importance: 4.51)
│   ├── center_net_resnet_v1_fpn_feature_extractor.py  # (importance: 5.62)
│   ├── center_net_hourglass_feature_extractor.py      # (importance: 4.55)
│   ├── center_net_mobilenet_v2_feature_extractor.py   # (importance: 4.50)
│   ├── center_net_mobilenet_v2_fpn_feature_extractor.py  # (importance: 5.70)
│   └── keras_models/               # Reusable backbone architectures
│       ├── hourglass_network.py
│       ├── resnet_v1.py
│       └── mobilenet_v2.py
│
├── protos/                          # Protocol Buffer configurations
│   ├── model.proto                 # Top-level model config
│   ├── center_net.proto            # CenterNet config (importance: 24.72)
│   ├── faster_rcnn.proto
│   └── ssd.proto
│
└── utils/
    ├── target_assigner_utils.py    # Target assignment utilities (importance: 4.03)
    └── ...
```

**Sources:** Based on all provided file paths

## Testing Infrastructure

Each component has corresponding test files ensuring correctness:

| Component | Test File | Purpose |
|-----------|-----------|---------|
| CenterNet meta-arch | `center_net_meta_arch_tf2_test.py` | Tests prediction heads, postprocessing, loss computation |
| Target assignment | `target_assigner_test.py` | Tests matching, target creation, batching |
| Similarity calculators | `region_similarity_calculator_test.py` | Tests IoU, IoA, distance metrics |
| Model builder | `model_builder_tf2_test.py` | Tests model construction from configs |
| Feature extractors | `center_net_*_feature_extractor_tf2_test.py` | Tests backbone output shapes, preprocessing |
| DeepMAC | `deepmac_meta_arch_test.py` | Tests mask prediction, consistency losses |
| Target utils | `target_assigner_utils_test.py` | Tests coordinate conversions, grid creation |

**Sources:** [research/object_detection/meta_architectures/center_net_meta_arch_tf2_test.py:1-100](), [research/object_detection/core/target_assigner_test.py:1-100](), [research/object_detection/core/region_similarity_calculator_test.py:1-100](), [research/object_detection/builders/model_builder_tf2_test.py:1-100](), [research/object_detection/utils/target_assigner_utils_test.py:1-100]()

---

# Page: CenterNet Meta Architecture

# CenterNet Meta Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/object_detection/builders/model_builder.py](research/object_detection/builders/model_builder.py)
- [research/object_detection/builders/model_builder_tf2_test.py](research/object_detection/builders/model_builder_tf2_test.py)
- [research/object_detection/core/region_similarity_calculator.py](research/object_detection/core/region_similarity_calculator.py)
- [research/object_detection/core/region_similarity_calculator_test.py](research/object_detection/core/region_similarity_calculator_test.py)
- [research/object_detection/core/target_assigner.py](research/object_detection/core/target_assigner.py)
- [research/object_detection/core/target_assigner_test.py](research/object_detection/core/target_assigner_test.py)
- [research/object_detection/meta_architectures/center_net_meta_arch.py](research/object_detection/meta_architectures/center_net_meta_arch.py)
- [research/object_detection/meta_architectures/center_net_meta_arch_tf2_test.py](research/object_detection/meta_architectures/center_net_meta_arch_tf2_test.py)
- [research/object_detection/meta_architectures/deepmac_meta_arch.py](research/object_detection/meta_architectures/deepmac_meta_arch.py)
- [research/object_detection/meta_architectures/deepmac_meta_arch_test.py](research/object_detection/meta_architectures/deepmac_meta_arch_test.py)
- [research/object_detection/models/center_net_hourglass_feature_extractor.py](research/object_detection/models/center_net_hourglass_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py](research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_feature_extractor_tf2_test.py](research/object_detection/models/center_net_mobilenet_v2_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py](research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor_tf2_test.py](research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_resnet_feature_extractor.py](research/object_detection/models/center_net_resnet_feature_extractor.py)
- [research/object_detection/models/center_net_resnet_feature_extractor_tf2_test.py](research/object_detection/models/center_net_resnet_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py](research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py)
- [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor_tf2_test.py](research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor_tf2_test.py)
- [research/object_detection/packages/tf2/setup.py](research/object_detection/packages/tf2/setup.py)
- [research/object_detection/protos/center_net.proto](research/object_detection/protos/center_net.proto)
- [research/object_detection/utils/target_assigner_utils.py](research/object_detection/utils/target_assigner_utils.py)
- [research/object_detection/utils/target_assigner_utils_test.py](research/object_detection/utils/target_assigner_utils_test.py)

</details>



This page documents the CenterNet meta architecture implementation in the TensorFlow Object Detection API. CenterNet is an anchor-free object detection approach that represents objects as single points (their centers) and regresses other properties such as size, location offset, and optionally keypoints or masks. For training and evaluation pipeline details, see [Object Detection Training Pipeline](#4.1.2). For other detection architectures, see [Object Detection](#4.1).

---

## Purpose and Scope

This document covers:

- The `CenterNetMetaArch` class and its core detection mechanism
- Feature extractor implementations (ResNet, MobileNet, Hourglass)
- Prediction head construction and output tensor formats
- Target assignment for anchor-free detection
- Configuration via protocol buffers
- Integration with the model builder factory

This page does **not** cover:
- DeepMAC mask prediction extension (documented separately)
- Training loop implementation (see [Object Detection Training Pipeline](#4.1.2))
- Data preprocessing pipelines

---

## Architecture Overview

CenterNet detects objects by identifying their center points in a heatmap, then regressing additional properties at those locations. Unlike anchor-based detectors (Faster R-CNN, SSD), it does not require predefined anchor boxes.

### High-Level Architecture Flow

```mermaid
graph TB
    Input["Input Image<br/>[batch, H, W, 3]"]
    Preprocess["CenterNetFeatureExtractor.preprocess()"]
    Backbone["Feature Extraction<br/>(ResNet/MobileNet/Hourglass)"]
    Features["Feature Maps<br/>[batch, H/4, W/4, C]"]
    
    Input --> Preprocess
    Preprocess --> Backbone
    Backbone --> Features
    
    Features --> CenterHead["Object Center Head<br/>make_prediction_net()"]
    Features --> ScaleHead["Height/Width Head<br/>make_prediction_net()"]
    Features --> OffsetHead["Offset Head<br/>make_prediction_net()"]
    Features --> KeypointHead["Keypoint Heads<br/>(optional)"]
    
    CenterHead --> Heatmap["Object Heatmap<br/>[batch, H/4, W/4, num_classes]"]
    ScaleHead --> Scale["Size Predictions<br/>[batch, H/4, W/4, 2]"]
    OffsetHead --> Offset["Offset Predictions<br/>[batch, H/4, W/4, 2]"]
    KeypointHead --> Keypoints["Keypoint Predictions<br/>(heatmaps + offsets)"]
    
    Heatmap --> PostProcess["top_k_feature_map_locations()<br/>prediction_tensors_to_boxes()"]
    Scale --> PostProcess
    Offset --> PostProcess
    Keypoints --> PostProcess
    
    PostProcess --> Detections["Detection Boxes, Scores,<br/>Classes, Keypoints"]
    
    style Input fill:#f9f9f9
    style Features fill:#e1f5ff
    style Detections fill:#e8f5e9
```

**Key Principle**: Objects are represented as points at their centers in a downsampled heatmap (stride 4). The network predicts:
1. **Object center heatmap**: Classification scores for each class at each spatial location
2. **Local offsets**: Sub-pixel refinement for center locations
3. **Object sizes**: Height and width for bounding boxes
4. **Optional keypoints**: Per-object keypoint locations and heatmaps

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:1-50]()

---

## Core Components

### Feature Extractor Base Class

The `CenterNetFeatureExtractor` defines the interface for backbone networks.

```mermaid
classDiagram
    class CenterNetFeatureExtractor {
        +preprocess(inputs)
        +preprocess_reverse(inputs)
        +call(inputs)
        +out_stride: int
        +num_feature_outputs: int
        -_channel_means: tuple
        -_channel_stds: tuple
        -_bgr_ordering: bool
    }
    
    class CenterNetResnetFeatureExtractor {
        -_base_model: ResNet
        -_feature_extractor_model: Model
        +call(inputs)
        +out_stride: 4
        +load_feature_extractor_weights(path)
    }
    
    class CenterNetResnetV1FpnFeatureExtractor {
        -_base_model: ResNet
        -_fpn_features_generator: Model
        +call(inputs)
        +out_stride: 4
    }
    
    class CenterNetHourglassFeatureExtractor {
        -_network: HourglassNetwork
        +call(inputs)
        +out_stride: 4
        +num_feature_outputs: int
    }
    
    class CenterNetMobileNetV2FeatureExtractor {
        -_base_model: MobileNetV2
        -_feature_extractor_model: Model
        +call(inputs)
        +out_stride: 4
    }
    
    class CenterNetMobileNetV2FPNFeatureExtractor {
        -_base_model: MobileNetV2
        -_fpn_model: Model
        +call(inputs)
        +out_stride: 4
    }
    
    CenterNetFeatureExtractor <|-- CenterNetResnetFeatureExtractor
    CenterNetFeatureExtractor <|-- CenterNetResnetV1FpnFeatureExtractor
    CenterNetFeatureExtractor <|-- CenterNetHourglassFeatureExtractor
    CenterNetFeatureExtractor <|-- CenterNetMobileNetV2FeatureExtractor
    CenterNetFeatureExtractor <|-- CenterNetMobileNetV2FPNFeatureExtractor
```

**Key Methods**:
- `preprocess(inputs)`: Normalizes images using channel means/stds, optionally converts to BGR
- `call(inputs)`: Forward pass through backbone, returns feature map(s)
- `out_stride`: Output stride relative to input (always 4 for CenterNet)
- `num_feature_outputs`: Number of feature maps returned (1 for single-scale, >1 for multi-scale like Hourglass)

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:46-149](), [research/object_detection/models/center_net_resnet_feature_extractor.py:26-86](), [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py:39-135](), [research/object_detection/models/center_net_hourglass_feature_extractor.py:25-64]()

### Feature Extractor Implementations

| Extractor Type | Backbone | Architecture Details | Output Stride | Config Key |
|----------------|----------|---------------------|---------------|------------|
| ResNet V2 | ResNet50/101 V2 | Standard ResNet with transposed convolutions for upsampling | 4 | `resnet_v2_50`, `resnet_v2_101` |
| ResNet V1 FPN | ResNet18/34/50/101 V1 | FPN with top-down pathway, produces single stride-4 output | 4 | `resnet_v1_18_fpn`, `resnet_v1_50_fpn`, etc. |
| MobileNet V2 | MobileNetV2 | Lightweight backbone with depth multiplier support | 4 | `mobilenet_v2` |
| MobileNet V2 FPN | MobileNetV2 | MobileNet with FPN for better multi-scale features | 4 | `mobilenet_v2_fpn` |
| Hourglass | Custom | Hourglass architecture with repeated encoder-decoder modules | 4 | `hourglass_10`, `hourglass_20`, `hourglass_52`, `hourglass_104` |

**Preprocessing**: All extractors apply channel-wise normalization:
```python
normalized = (inputs - channel_means) / channel_stds
```

Sources: [research/object_detection/builders/model_builder.py:149-178](), [research/object_detection/models/center_net_resnet_feature_extractor.py:1-86](), [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py:1-135]()

---

### Prediction Head Construction

Prediction heads convert feature maps into task-specific outputs. The `make_prediction_net()` function creates these heads.

```mermaid
graph TB
    Features["Feature Map<br/>[batch, H/4, W/4, in_channels]"]
    
    Features --> Conv1["Conv2D/SeparableConv2D<br/>filters=num_filters[0]<br/>kernel=kernel_sizes[0]"]
    Conv1 --> ReLU1["ReLU"]
    ReLU1 --> Conv2["Conv2D/SeparableConv2D<br/>filters=num_filters[1]<br/>kernel=kernel_sizes[1]"]
    Conv2 --> ReLU2["ReLU"]
    ReLU2 --> ConvDots["..."]
    ConvDots --> FinalConv["Conv2D<br/>filters=num_out_channels<br/>kernel=1x1<br/>bias_init=bias_fill"]
    FinalConv --> Output["Output<br/>[batch, H/4, W/4, num_out_channels]"]
    
    style Features fill:#e1f5ff
    style Output fill:#e8f5e9
```

**Function Signature**: `make_prediction_net(num_out_channels, kernel_sizes, num_filters, bias_fill, use_depthwise, name, unit_height_conv)`

**Parameters**:
- `num_out_channels`: Output depth (e.g., `num_classes` for center heatmap, `2` for offsets/sizes)
- `kernel_sizes`: List of kernel sizes for intermediate layers (default `[3]`)
- `num_filters`: List of filter counts for intermediate layers (default `[256]`)
- `bias_fill`: Initial bias value for final conv (e.g., `-2.19` for center heatmap)
- `use_depthwise`: Use `SeparableConv2D` instead of `Conv2D` for efficiency
- `unit_height_conv`: Use asymmetric kernels `[1, k]` instead of `[k, k]`

**Bias Initialization**: For heatmap heads, `bias_fill=-2.19` initializes predictions with ~10% foreground probability, following Focal Loss recommendations.

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:151-212]()

### Prediction Head Types

The architecture creates multiple prediction heads for different tasks:

| Head Type | Output Channels | Purpose | Configuration Field |
|-----------|----------------|---------|---------------------|
| Object Center | `num_classes` | Per-class center heatmaps | `object_center_params.center_head_params` |
| Height/Width | 2 | Bounding box dimensions | `object_detection_task.scale_head_params` |
| Offset | 2 | Sub-pixel center refinement | `object_detection_task.offset_head_params` |
| Keypoint Heatmap | `num_keypoints` | Per-keypoint heatmaps | `keypoint_estimation_task[].heatmap_head_params` |
| Keypoint Offset | 2 or `2*num_keypoints` | Keypoint sub-pixel offsets | `keypoint_estimation_task[].offset_head_params` |
| Keypoint Regression | `2*num_keypoints` | Direct keypoint coordinates from centers | `keypoint_estimation_task[].regress_head_params` |

Sources: [research/object_detection/protos/center_net.proto:36-49](), [research/object_detection/protos/center_net.proto:52-76](), [research/object_detection/protos/center_net.proto:129-294]()

---

## Target Assignment

CenterNet uses a unique anchor-free target assignment strategy that converts ground truth boxes to heatmap targets.

### Target Generation Process

```mermaid
graph TB
    GTBoxes["Ground Truth Boxes<br/>[ymin, xmin, ymax, xmax]"]
    GTLabels["Ground Truth Labels<br/>[num_gt, num_classes]"]
    
    GTBoxes --> ComputeCenter["Compute Box Centers<br/>cy = (ymin + ymax) / 2<br/>cx = (xmin + xmax) / 2"]
    
    ComputeCenter --> DownscaleCenter["Downscale to Output Space<br/>cy_out = cy / stride<br/>cx_out = cx / stride"]
    
    DownscaleCenter --> GaussianKernel["Generate Gaussian Kernel<br/>G(x,y) = exp(-(dx² + dy²)/(2σ²))<br/>σ = box_size * gaussian_std"]
    
    GaussianKernel --> Heatmap["Object Center Heatmap<br/>[H/4, W/4, num_classes]<br/>Value at (y,x,c) = max(existing, G(x,y))"]
    
    GTBoxes --> ComputeSize["Compute Box Size<br/>h = ymax - ymin<br/>w = xmax - xmin"]
    ComputeSize --> SizeTarget["Height/Width Targets<br/>[H/4, W/4, 2]<br/>Only at center locations"]
    
    DownscaleCenter --> ComputeOffset["Compute Fractional Offset<br/>offset_y = cy_out - floor(cy_out)<br/>offset_x = cx_out - floor(cx_out)"]
    ComputeOffset --> OffsetTarget["Offset Targets<br/>[H/4, W/4, 2]<br/>Only at center locations"]
    
    style Heatmap fill:#e8f5e9
    style SizeTarget fill:#e8f5e9
    style OffsetTarget fill:#e8f5e9
```

### Gaussian Heatmap Generation

The target center heatmap is generated using Gaussian kernels centered at object locations. This allows nearby locations to also contribute to the loss, reducing the penalty for small localization errors.

**Key Parameters**:
- `min_box_overlap_iou`: Boxes with IOU above this threshold don't penalize each other (default: 0.7)
- `gaussian_std`: Standard deviation of Gaussian kernel relative to box size
- Heatmap values are computed as: `max(existing_value, gaussian_value)` to handle overlapping objects

**Target Tensor Shapes** (assuming output stride 4):
- Center heatmap: `[batch, H/4, W/4, num_classes]`
- Size targets: `[batch, H/4, W/4, 2]` (height, width)
- Offset targets: `[batch, H/4, W/4, 2]` (y_offset, x_offset)
- Weights: `[batch, H/4, W/4]` (binary mask indicating valid target locations)

Sources: [research/object_detection/utils/target_assigner_utils.py:44-303]()

### Target Assignment Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `compute_object_center_targets()` | Generate center heatmaps | GT boxes, labels, output shape | Center heatmap, weights |
| `compute_box_scale_targets()` | Generate size targets | GT boxes, output shape | Height/width targets, weights |
| `compute_offset_targets()` | Generate offset targets | GT boxes, output shape | Offset targets, weights |
| `assign_keypoints_to_instances()` | Match keypoints to boxes | GT boxes, keypoints | Keypoint assignments |

Sources: [research/object_detection/utils/target_assigner_utils.py:304-856]()

---

## Prediction and Post-Processing

### Peak Detection and Box Decoding

```mermaid
graph TB
    Heatmap["Object Heatmap<br/>[batch, H/4, W/4, num_classes]"]
    OffsetMap["Offset Map<br/>[batch, H/4, W/4, 2]"]
    SizeMap["Size Map<br/>[batch, H/4, W/4, 2]"]
    
    Heatmap --> MaxPool["Max Pooling<br/>kernel=max_pool_kernel_size<br/>(typically 3x3)"]
    MaxPool --> PeakMask["Peak Mask<br/>peaks = (heatmap == max_pooled)"]
    PeakMask --> TopK["top_k_feature_map_locations()<br/>Extract top k peaks per class"]
    
    TopK --> Scores["Scores<br/>[batch, k]"]
    TopK --> YIndices["Y Indices<br/>[batch, k]"]
    TopK --> XIndices["X Indices<br/>[batch, k]"]
    TopK --> Classes["Class Indices<br/>[batch, k]"]
    
    YIndices --> GatherOps["Gather Offsets & Sizes<br/>at (y, x) locations<br/>tf.gather_nd()"]
    XIndices --> GatherOps
    OffsetMap --> GatherOps
    SizeMap --> GatherOps
    
    GatherOps --> DecodeBoxes["prediction_tensors_to_boxes()<br/>ymin = y + offset_y - h/2<br/>xmin = x + offset_x - w/2<br/>ymax = y + offset_y + h/2<br/>xmax = x + offset_x + w/2"]
    
    DecodeBoxes --> Boxes["Detection Boxes<br/>[batch, k, 4]"]
    
    Boxes --> NormalizeBoxes["Normalize to [0, 1]<br/>Clip to image boundaries"]
    Scores --> CombineOutputs["Combine Outputs"]
    Classes --> CombineOutputs
    NormalizeBoxes --> CombineOutputs
    
    CombineOutputs --> FinalDetections["Final Detections<br/>boxes, scores, classes"]
    
    style FinalDetections fill:#e8f5e9
```

### Key Post-Processing Functions

**`top_k_feature_map_locations(feature_map, max_pool_kernel_size, k, per_channel)`**

Extracts the top-k scoring locations from a feature map using local maxima filtering.

- **Max pooling**: Identifies local peaks by comparing each location with its `max_pool_kernel_size` neighborhood
- **Peak filtering**: Only locations where `|value - max_pooled_value| < PEAK_EPSILON` are considered peaks
- **Top-k selection**: Returns top `k` peaks globally or per-channel
- **Safe k handling**: Automatically handles cases where `k > num_valid_locations` for TPU compatibility

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:260-368]()

**`prediction_tensors_to_boxes(y_indices, x_indices, height_width_predictions, offset_predictions)`**

Converts predicted center locations, sizes, and offsets to bounding boxes.

Box decoding formula:
```
y_center = y_index + y_offset
x_center = x_index + x_offset
ymin = clip(y_center - height/2, 0, output_height)
xmin = clip(x_center - width/2, 0, output_width)
ymax = clip(y_center + height/2, 0, output_height)
xmax = clip(x_center + width/2, 0, output_width)
```

**Important**: Coordinates are in output feature map space (stride 4). They must be converted to normalized coordinates by dividing by output dimensions and multiplying by stride.

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:371-426]()

### Keypoint Post-Processing

For keypoint estimation, CenterNet provides specialized functions:

**`prediction_tensors_to_keypoint_candidates(keypoint_heatmap_predictions, keypoint_heatmap_offsets, ...)`**

Extracts keypoint candidates from per-keypoint heatmaps:
1. Use `top_k_feature_map_locations(per_channel=True)` to get top candidates per keypoint type
2. Gather corresponding offsets at peak locations
3. Refine locations: `keypoint_location = peak_location + offset`
4. Filter candidates by score threshold
5. Return candidate locations, scores, and valid counts

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:465-592]()

---

## Configuration System

CenterNet uses Protocol Buffers for configuration. The configuration is defined in `center_net.proto`.

### Configuration Structure

```mermaid
graph TB
    CenterNet["CenterNet Config"]
    
    CenterNet --> NumClasses["num_classes: int"]
    CenterNet --> FeatureExtractor["feature_extractor:<br/>CenterNetFeatureExtractor"]
    CenterNet --> ImageResizer["image_resizer:<br/>ImageResizer"]
    CenterNet --> UseDepthwise["use_depthwise: bool"]
    CenterNet --> ObjectCenter["object_center_params:<br/>ObjectCenterParams"]
    CenterNet --> ObjectDetection["object_detection_task:<br/>ObjectDetection"]
    CenterNet --> KeypointTasks["keypoint_estimation_task:<br/>repeated KeypointEstimation"]
    CenterNet --> KeypointLabelMap["keypoint_label_map_path:<br/>string"]
    
    ObjectCenter --> CenterLossWeight["object_center_loss_weight"]
    ObjectCenter --> CenterClassLoss["classification_loss"]
    ObjectCenter --> HeatmapBiasInit["heatmap_bias_init"]
    ObjectCenter --> MinBoxOverlap["min_box_overlap_iou"]
    ObjectCenter --> MaxBoxPreds["max_box_predictions"]
    ObjectCenter --> CenterHeadParams["center_head_params:<br/>PredictionHeadParams"]
    ObjectCenter --> PeakKernelSize["peak_max_pool_kernel_size"]
    
    ObjectDetection --> DetLossWeight["task_loss_weight"]
    ObjectDetection --> OffsetLossWeight["offset_loss_weight"]
    ObjectDetection --> ScaleLossWeight["scale_loss_weight"]
    ObjectDetection --> LocalizationLoss["localization_loss"]
    ObjectDetection --> ScaleHeadParams["scale_head_params:<br/>PredictionHeadParams"]
    ObjectDetection --> OffsetHeadParams["offset_head_params:<br/>PredictionHeadParams"]
    
    KeypointTasks --> TaskName["task_name: string"]
    KeypointTasks --> KpClassName["keypoint_class_name: string"]
    KeypointTasks --> KpLoss["loss: Loss"]
    KeypointTasks --> KpHeadParams["heatmap_head_params,<br/>offset_head_params,<br/>regress_head_params"]
    KeypointTasks --> KpPostProcessing["candidate_search_scale,<br/>candidate_ranking_mode,<br/>box_scale, etc."]
    
    style CenterNet fill:#e1f5ff
    style ObjectCenter fill:#fff4e1
    style ObjectDetection fill:#e8f5e9
    style KeypointTasks fill:#fce4ec
```

### PredictionHeadParams

Allows customization of prediction head architecture:

```protobuf
message PredictionHeadParams {
  repeated int32 num_filters = 1;    // e.g., [256, 128] for 2-layer head
  repeated int32 kernel_sizes = 2;   // e.g., [3, 3]
}
```

**Default**: If not specified, heads use a single 3×3 convolution with 256 filters.

### Example Configuration Snippet

```protobuf
center_net {
  num_classes: 90
  feature_extractor {
    type: "resnet_v1_50_fpn"
  }
  image_resizer {
    fixed_shape_resizer {
      height: 512
      width: 512
    }
  }
  object_center_params {
    object_center_loss_weight: 1.0
    heatmap_bias_init: -2.19
    min_box_overlap_iou: 0.7
    max_box_predictions: 100
    classification_loss {
      penalty_reduced_logistic_focal_loss {
        alpha: 2.0
        beta: 4.0
      }
    }
    center_head_params {
      num_filters: [256, 128]
      kernel_sizes: [3, 3]
    }
  }
  object_detection_task {
    task_loss_weight: 1.0
    offset_loss_weight: 1.0
    scale_loss_weight: 0.1
    localization_loss {
      l1_localization_loss {}
    }
  }
}
```

Sources: [research/object_detection/protos/center_net.proto:14-294]()

---

## Model Builder Integration

The `model_builder.build()` function constructs CenterNet models from configuration.

### Factory Pattern for Feature Extractors

```mermaid
graph LR
    Config["center_net.proto<br/>feature_extractor.type"]
    
    Config --> Lookup["CENTER_NET_EXTRACTOR_FUNCTION_MAP<br/>(model_builder.py)"]
    
    Lookup --> ResNetV2["resnet_v2_50<br/>resnet_v2_101"]
    Lookup --> ResNetV1FPN["resnet_v1_18_fpn<br/>resnet_v1_50_fpn<br/>resnet_v1_101_fpn"]
    Lookup --> Hourglass["hourglass_10<br/>hourglass_20<br/>hourglass_52<br/>hourglass_104"]
    Lookup --> MobileNet["mobilenet_v2<br/>mobilenet_v2_fpn"]
    
    ResNetV2 --> ResNetFunc["center_net_resnet_feature_extractor<br/>.resnet_v2_XX()"]
    ResNetV1FPN --> ResNetFPNFunc["center_net_resnet_v1_fpn_feature_extractor<br/>.resnet_v1_XX_fpn()"]
    Hourglass --> HourglassFunc["center_net_hourglass_feature_extractor<br/>.hourglass_XX()"]
    MobileNet --> MobileNetFunc["center_net_mobilenet_v2_feature_extractor<br/>.mobilenet_v2()"]
    
    ResNetFunc --> FeatureExtractor["CenterNetFeatureExtractor<br/>instance"]
    ResNetFPNFunc --> FeatureExtractor
    HourglassFunc --> FeatureExtractor
    MobileNetFunc --> FeatureExtractor
    
    style Config fill:#e1f5ff
    style FeatureExtractor fill:#e8f5e9
```

### Model Construction Flow

The `_build_center_net_model()` function orchestrates model construction:

1. **Feature Extractor**: Instantiated via `CENTER_NET_EXTRACTOR_FUNCTION_MAP[feature_type]`
2. **Object Center Params**: Parsed from config, includes classification loss and heatmap parameters
3. **Object Detection Params**: Contains localization loss and loss weights for offset/scale
4. **Keypoint Tasks**: List of keypoint estimation tasks with per-task configurations
5. **CenterNetMetaArch**: Assembled with all components

**Key Functions**:
- `_build_center_net_feature_extractor(feature_extractor_config)`: Creates feature extractor
- `_build_center_net_model(center_net_config, is_training)`: Builds complete model

Sources: [research/object_detection/builders/model_builder.py:858-1150]()

### Feature Extractor Map (TF2)

| Config String | Factory Function | Feature Extractor Class |
|--------------|------------------|------------------------|
| `resnet_v2_50` | `center_net_resnet_feature_extractor.resnet_v2_50` | `CenterNetResnetFeatureExtractor` |
| `resnet_v2_101` | `center_net_resnet_feature_extractor.resnet_v2_101` | `CenterNetResnetFeatureExtractor` |
| `resnet_v1_18_fpn` | `center_net_resnet_v1_fpn_feature_extractor.resnet_v1_18_fpn` | `CenterNetResnetV1FpnFeatureExtractor` |
| `resnet_v1_50_fpn` | `center_net_resnet_v1_fpn_feature_extractor.resnet_v1_50_fpn` | `CenterNetResnetV1FpnFeatureExtractor` |
| `hourglass_10` | `center_net_hourglass_feature_extractor.hourglass_10` | `CenterNetHourglassFeatureExtractor` |
| `hourglass_52` | `center_net_hourglass_feature_extractor.hourglass_52` | `CenterNetHourglassFeatureExtractor` |
| `mobilenet_v2` | `center_net_mobilenet_v2_feature_extractor.mobilenet_v2` | `CenterNetMobileNetV2FeatureExtractor` |
| `mobilenet_v2_fpn` | `center_net_mobilenet_v2_fpn_feature_extractor.mobilenet_v2_fpn` | `CenterNetMobileNetV2FPNFeatureExtractor` |

Sources: [research/object_detection/builders/model_builder.py:149-178]()

---

## Key Implementation Details

### Coordinate Spaces

CenterNet operates in multiple coordinate spaces that must be carefully tracked:

| Space | Description | Example Shape | Conversion |
|-------|-------------|---------------|------------|
| Input Image | Original input pixels | `[H, W]` | - |
| True Image | After padding/resizing | `[H_true, W_true]` | Tracked via `true_image_shapes` |
| Output Feature Map | After stride-4 backbone | `[H/4, W/4]` | Divide by 4 |
| Normalized | [0, 1] coordinates | `[0-1, 0-1]` | Divide by true image shape |

**Important Conversions**:
- Output to input: `multiply by 4`
- Output to normalized: `divide by (true_shape / 4)` or equivalently `multiply by 4 / true_shape`
- The function `convert_strided_predictions_to_normalized_boxes()` handles these conversions

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:1453-1547]()

### TF Lite Compatibility

Several design decisions support TF Lite deployment:

1. **`tf.gather_nd()` instead of `tf.gather(..., batch_dims=1)`**: TF Lite doesn't support `batch_dims > 0`
2. **Combined indices**: Pre-compute batch indices and combine with spatial indices
3. **Safe top-k**: Handle cases where `k > num_elements` by padding with zeros

Example pattern for TF Lite-compatible gathering:
```python
combined_indices = tf.stack([
    _multi_range(batch_size, value_repetitions=num_boxes),
    tf.reshape(y_indices, [-1]),
    tf.reshape(x_indices, [-1])
], axis=1)
gathered_values = tf.gather_nd(tensor, combined_indices)
```

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:395-406](), [research/object_detection/meta_architectures/center_net_meta_arch.py:519-527]()

### Multi-Output Support for Hourglass

The Hourglass architecture produces multiple feature maps (one per hourglass module). CenterNet can leverage this for multi-scale supervision:

- `num_feature_outputs > 1`: Hourglass networks
- Prediction heads applied to all outputs
- Losses computed for each output and summed
- Final predictions come from the last output

Sources: [research/object_detection/models/center_net_hourglass_feature_extractor.py:60-64]()

---

## Summary

The CenterNet meta architecture implements anchor-free object detection through:

1. **Flexible Feature Extraction**: Multiple backbone options (ResNet, MobileNet, Hourglass) via `CenterNetFeatureExtractor` base class
2. **Multi-Head Prediction**: Shared feature maps feed task-specific heads created by `make_prediction_net()`
3. **Gaussian Target Assignment**: Ground truth converted to heatmaps with Gaussian kernels for robust training
4. **Peak-Based Detection**: Post-processing via `top_k_feature_map_locations()` and `prediction_tensors_to_boxes()`
5. **Extensible Configuration**: Protocol buffer definitions enable flexible model specification
6. **Factory-Based Construction**: `model_builder` provides clean integration with training pipelines

**Key Advantages**:
- No anchor boxes or NMS required during training (NMS still used in some post-processing scenarios)
- Single-stage detection with competitive accuracy
- Supports multiple tasks (detection, keypoints, masks via DeepMAC extension)
- TF Lite compatible for mobile deployment

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:1-50](), [research/object_detection/builders/model_builder.py:858-1150]()

---

# Page: Object Detection Training Pipeline

# Object Detection Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/object_detection/builders/dataset_builder.py](research/object_detection/builders/dataset_builder.py)
- [research/object_detection/builders/dataset_builder_test.py](research/object_detection/builders/dataset_builder_test.py)
- [research/object_detection/builders/decoder_builder.py](research/object_detection/builders/decoder_builder.py)
- [research/object_detection/builders/decoder_builder_test.py](research/object_detection/builders/decoder_builder_test.py)
- [research/object_detection/builders/input_reader_builder.py](research/object_detection/builders/input_reader_builder.py)
- [research/object_detection/builders/model_builder_tf1_test.py](research/object_detection/builders/model_builder_tf1_test.py)
- [research/object_detection/core/model.py](research/object_detection/core/model.py)
- [research/object_detection/core/standard_fields.py](research/object_detection/core/standard_fields.py)
- [research/object_detection/data_decoders/tf_example_decoder.py](research/object_detection/data_decoders/tf_example_decoder.py)
- [research/object_detection/data_decoders/tf_example_decoder_test.py](research/object_detection/data_decoders/tf_example_decoder_test.py)
- [research/object_detection/data_decoders/tf_sequence_example_decoder.py](research/object_detection/data_decoders/tf_sequence_example_decoder.py)
- [research/object_detection/data_decoders/tf_sequence_example_decoder_test.py](research/object_detection/data_decoders/tf_sequence_example_decoder_test.py)
- [research/object_detection/dataset_tools/download_and_preprocess_ava.sh](research/object_detection/dataset_tools/download_and_preprocess_ava.sh)
- [research/object_detection/dataset_tools/seq_example_util.py](research/object_detection/dataset_tools/seq_example_util.py)
- [research/object_detection/dataset_tools/seq_example_util_test.py](research/object_detection/dataset_tools/seq_example_util_test.py)
- [research/object_detection/export_tflite_ssd_graph_lib_tf1_test.py](research/object_detection/export_tflite_ssd_graph_lib_tf1_test.py)
- [research/object_detection/inputs.py](research/object_detection/inputs.py)
- [research/object_detection/inputs_test.py](research/object_detection/inputs_test.py)
- [research/object_detection/model_lib.py](research/object_detection/model_lib.py)
- [research/object_detection/model_lib_tf2_test.py](research/object_detection/model_lib_tf2_test.py)
- [research/object_detection/model_lib_v2.py](research/object_detection/model_lib_v2.py)
- [research/object_detection/model_main.py](research/object_detection/model_main.py)
- [research/object_detection/model_main_tf2.py](research/object_detection/model_main_tf2.py)
- [research/object_detection/model_tpu_main.py](research/object_detection/model_tpu_main.py)
- [research/object_detection/protos/input_reader.proto](research/object_detection/protos/input_reader.proto)
- [research/object_detection/utils/dataset_util.py](research/object_detection/utils/dataset_util.py)

</details>



This document describes the training infrastructure for object detection models in the Research Object Detection API. It covers the orchestration of training loops, input pipeline construction, model building, loss computation, and checkpoint management implemented in `model_lib_v2.py`.

For information about specific detection architectures like CenterNet, see [CenterNet Meta Architecture](#4.1.1). For the core Task/Trainer framework used in official models, see [Task and Trainer Architecture](#2.1).

## Overview

The Object Detection training pipeline provides a complete training system that:
- Parses pipeline configuration files to build models and input pipelines
- Supports TensorFlow 2.x eager execution with `tf.function` compilation
- Integrates with `tf.distribute.Strategy` for distributed training (TPU, multi-GPU, multi-worker)
- Manages checkpoints and fine-tuning from pre-trained models
- Provides both training and evaluation loops

The pipeline is designed for the Research Object Detection API and operates independently from the official models' Orbit framework.

**Main Training Loop Architecture**

```mermaid
graph TB
    ConfigFile["pipeline.config<br/>TrainEvalPipelineConfig"]
    
    ConfigFile --> ParseConfig["config_util.get_configs_from_pipeline_file()"]
    
    ParseConfig --> ModelConfig["model_config<br/>DetectionModel proto"]
    ParseConfig --> TrainConfig["train_config<br/>TrainConfig proto"]
    ParseConfig --> InputConfig["train_input_config<br/>InputReader proto"]
    
    subgraph "train_loop()"
        ModelConfig --> BuildModel["model_builder.build()<br/>Creates DetectionModel"]
        TrainConfig --> BuildOptimizer["optimizer_builder.build()"]
        InputConfig --> BuildDataset["inputs.train_input()<br/>Returns tf.data.Dataset"]
        
        BuildModel --> Model["detection_model<br/>Keras-based DetectionModel"]
        BuildOptimizer --> Optimizer["optimizer<br/>tf.keras.optimizers.Optimizer"]
        BuildDataset --> Dataset["train_input<br/>tf.data.Dataset"]
        
        Model --> TrainStep["eager_train_step()"]
        Optimizer --> TrainStep
        Dataset --> TrainStep
        
        TrainStep --> GradTape["tf.GradientTape<br/>Compute gradients"]
        GradTape --> ApplyGrad["optimizer.apply_gradients()"]
        
        ApplyGrad --> CheckpointMgr["tf.train.CheckpointManager<br/>Save checkpoints"]
        CheckpointMgr --> Summary["tf.summary<br/>TensorBoard logging"]
    end
    
    style ConfigFile fill:#f9f9f9
    style Model fill:#e8f5e9
    style Optimizer fill:#e8f5e9
    style Dataset fill:#e8f5e9
```

Sources: [research/object_detection/model_lib_v2.py:444-731]()

## Pipeline Configuration

Training is driven by a `TrainEvalPipelineConfig` protocol buffer that specifies all aspects of the training pipeline. The configuration is typically stored in a `.config` file and parsed at the start of training.

**Configuration Components**

| Component | Proto Type | Purpose |
|-----------|-----------|---------|
| `model` | `DetectionModel` | Defines model architecture (SSD, Faster R-CNN, CenterNet, etc.) |
| `train_config` | `TrainConfig` | Training hyperparameters, optimizer, fine-tuning settings |
| `train_input_config` | `InputReader` | Training data source, augmentation, batch size |
| `eval_config` | `EvalConfig` | Evaluation settings, metrics, visualization |
| `eval_input_configs` | `List[InputReader]` | Evaluation dataset configurations |

**Key Training Configuration Fields**

```mermaid
graph LR
    TrainConfig["train_config"]
    
    TrainConfig --> NumSteps["num_steps<br/>Total training steps"]
    TrainConfig --> Optimizer["optimizer<br/>Optimizer configuration"]
    TrainConfig --> FineTune["fine_tune_checkpoint<br/>Pre-trained checkpoint path"]
    TrainConfig --> FTType["fine_tune_checkpoint_type<br/>detection or classification"]
    TrainConfig --> Regularization["add_regularization_loss<br/>Include L2 regularization"]
    TrainConfig --> GradClip["gradient_clipping_by_norm<br/>Gradient clipping threshold"]
    TrainConfig --> UnpadGT["unpad_groundtruth_tensors<br/>Remove padding from GT"]
    TrainConfig --> BFloat16["use_bfloat16<br/>Use bfloat16 precision"]
```

The configuration is loaded and merged with command-line overrides using the `MODEL_BUILD_UTIL_MAP` dictionary, which provides factory functions for building components:

[research/object_detection/model_lib_v2.py:42-43](), [research/object_detection/model_lib_v2.py:497-512]()

Sources: [research/object_detection/model_lib_v2.py:444-543](), [research/object_detection/protos/train.proto]()

## Input Pipeline Construction

The input pipeline is constructed using the `inputs.train_input()` function, which builds a `tf.data.Dataset` that decodes TFRecords, applies preprocessing and augmentation, and batches examples.

**Input Pipeline Flow**

```mermaid
graph TB
    TFRecords["TFRecord files<br/>*.tfrecord"]
    
    TFRecords --> DatasetBuilder["dataset_builder.build()<br/>Read and shuffle files"]
    
    DatasetBuilder --> Decoder["tf_example_decoder.TfExampleDecoder<br/>Decode serialized examples"]
    
    Decoder --> TensorDict["tensor_dict<br/>InputDataFields"]
    
    TensorDict --> Transform["transform_input_data()<br/>Preprocessing pipeline"]
    
    subgraph "transform_input_data()"
        Transform --> DataAug["data_augmentation_fn<br/>Random crops, flips, etc."]
        DataAug --> ModelPreprocess["model.preprocess()<br/>Resize, normalize"]
        ModelPreprocess --> ImageResize["image_resizer_fn<br/>Resize to fixed shape"]
        ImageResize --> OneHot["One-hot encode classes"]
        OneHot --> Padding["pad_input_data_to_static_shapes()<br/>Pad to max_num_boxes"]
    end
    
    Padding --> Batch["dataset.batch()<br/>Create batches"]
    Batch --> Features["features dict<br/>image, hash_key, true_image_shape"]
    Batch --> Labels["labels dict<br/>groundtruth boxes, classes, masks, etc."]
    
    Features --> TrainStep
    Labels --> TrainStep
    
    style TensorDict fill:#fff4e1
    style Features fill:#e1f5ff
    style Labels fill:#e1f5ff
```

**Key InputDataFields**

The input pipeline produces dictionaries with standardized field names from `fields.InputDataFields`:

| Field | Type | Description |
|-------|------|-------------|
| `image` | `[batch, H, W, C]` | Preprocessed images |
| `true_image_shape` | `[batch, 3]` | True shapes before padding |
| `groundtruth_boxes` | `[batch, N, 4]` | Bounding boxes in [ymin, xmin, ymax, xmax] |
| `groundtruth_classes` | `[batch, N, num_classes]` | One-hot encoded classes |
| `groundtruth_weights` | `[batch, N]` | Per-box weights |
| `groundtruth_instance_masks` | `[batch, N, H, W]` | Optional instance masks |
| `groundtruth_keypoints` | `[batch, N, K, 2]` | Optional keypoints |
| `num_groundtruth_boxes` | `[batch]` | Valid boxes per image |

Sources: [research/object_detection/inputs.py:151-395](), [research/object_detection/inputs.py:398-590](), [research/object_detection/core/standard_fields.py:27-153]()

## Data Decoding and Preprocessing

### TFExample Decoding

The `TfExampleDecoder` class decodes serialized TFExamples into tensor dictionaries. It handles various optional features like instance masks, keypoints, and DensePose annotations.

**Decoder Configuration**

```mermaid
graph LR
    InputReader["InputReader proto"]
    
    InputReader --> LoadMasks["load_instance_masks<br/>PNG or numerical masks"]
    InputReader --> LoadKpts["num_keypoints<br/>Number of keypoints"]
    InputReader --> LoadDP["load_dense_pose<br/>DensePose annotations"]
    InputReader --> LoadMulticlass["load_multiclass_scores<br/>Soft labels"]
    InputReader --> LoadContext["load_context_features<br/>Context R-CNN features"]
    InputReader --> LabelMap["label_map_path<br/>String to int mapping"]
    
    LoadMasks --> Decoder
    LoadKpts --> Decoder
    LoadDP --> Decoder
    LoadMulticlass --> Decoder
    LoadContext --> Decoder
    LabelMap --> Decoder
    
    Decoder["TfExampleDecoder.__init__()"]
    
    Decoder --> KeysToFeatures["keys_to_features<br/>tf.FixedLenFeature specs"]
    Decoder --> ItemsToHandlers["items_to_handlers<br/>Decode handlers"]
```

Sources: [research/object_detection/data_decoders/tf_example_decoder.py:134-469](), [research/object_detection/protos/input_reader.proto:34-200]()

### Data Transformation Pipeline

The `transform_input_data()` function applies a series of transformations to prepare data for training:

1. **Data Augmentation** (optional): Random crops, flips, color distortions
2. **Model Preprocessing**: Normalize pixel values, apply model-specific transforms
3. **Image Resizing**: Resize to fixed dimensions for batching
4. **Class Encoding**: Convert class IDs to one-hot vectors
5. **Box Merging** (optional): Merge duplicate boxes with k-hot labels
6. **Padding**: Pad to `max_num_boxes` for static shapes

[research/object_detection/inputs.py:151-395]()

Sources: [research/object_detection/inputs.py:151-395]()

## Training Loop Orchestration

The `train_loop()` function is the main entry point that orchestrates the entire training process. It runs within a `tf.distribute.Strategy` scope to support distributed training.

**Training Loop Phases**

```mermaid
graph TB
    Start["train_loop() entry"]
    
    Start --> Phase1["Phase 1: Initialization"]
    
    subgraph "Phase 1: Initialization"
        Phase1 --> LoadConfig["Load pipeline config"]
        LoadConfig --> MergeOverrides["Merge external overrides"]
        MergeOverrides --> SaveConfig["Save final config to model_dir"]
    end
    
    SaveConfig --> Phase2["Phase 2: Build Components"]
    
    subgraph "Phase 2: Build Components"
        Phase2 --> BuildModel["Build detection_model<br/>MODEL_BUILD_UTIL_MAP"]
        BuildModel --> BuildDataset["Build train_input dataset"]
        BuildDataset --> BuildOpt["Build optimizer<br/>optimizer_builder.build()"]
        BuildOpt --> CreateVars["Create global_step variable"]
        CreateVars --> EnsureBuilt["_ensure_model_is_built()<br/>Dummy forward pass"]
    end
    
    EnsureBuilt --> Phase3["Phase 3: Checkpoint Loading"]
    
    subgraph "Phase 3: Checkpoint Loading"
        Phase3 --> CheckFineTune{"fine_tune_checkpoint<br/>specified?"}
        CheckFineTune -->|Yes| LoadFineTune["load_fine_tune_checkpoint()"]
        CheckFineTune -->|No| CreateCkpt["Create new Checkpoint object"]
        LoadFineTune --> RestoreLatest["Restore latest checkpoint"]
        CreateCkpt --> RestoreLatest
    end
    
    RestoreLatest --> Phase4["Phase 4: Training Loop"]
    
    subgraph "Phase 4: Training Loop"
        Phase4 --> Iterator["Create dataset iterator"]
        Iterator --> LoopStart{"global_step < train_steps?"}
        LoopStart -->|Yes| DistTrainStep["_dist_train_step()<br/>tf.function wrapped"]
        DistTrainStep --> RecordMetrics["Record summaries<br/>losses, learning_rate, steps_per_sec"]
        RecordMetrics --> CheckCkpt{"checkpoint_every_n<br/>steps elapsed?"}
        CheckCkpt -->|Yes| SaveCkpt["manager.save()"]
        CheckCkpt -->|No| LoopStart
        SaveCkpt --> LoopStart
        LoopStart -->|No| Cleanup["Clean temp directories"]
    end
    
    style Phase1 fill:#e8f5e9
    style Phase2 fill:#fff4e1
    style Phase3 fill:#e1f5ff
    style Phase4 fill:#f3e5f5
```

Sources: [research/object_detection/model_lib_v2.py:444-731]()

### Distribution Strategy Integration

The training loop automatically detects and uses the current `tf.distribute.Strategy`:

```mermaid
graph LR
    GetStrategy["tf.distribute.get_strategy()"]
    
    GetStrategy --> Check{"Strategy type?"}
    
    Check -->|"MirroredStrategy"| SyncReplicas["Synchronous training<br/>across GPUs"]
    Check -->|"TPUStrategy"| TPUTraining["TPU pod training<br/>with CrossShardOptimizer"]
    Check -->|"MultiWorkerMirroredStrategy"| MultiWorker["Multi-machine training<br/>with parameter server"]
    
    SyncReplicas --> StrategyRun["strategy.run()<br/>Replicate train_step"]
    TPUTraining --> StrategyRun
    MultiWorker --> StrategyRun
    
    StrategyRun --> ReduceOp["strategy.reduce()<br/>Sum losses across replicas"]
```

The strategy is used in two key places:
1. **Dataset distribution**: `strategy.experimental_distribute_datasets_from_function()` [research/object_detection/model_lib_v2.py:563-564]()
2. **Training step execution**: `strategy.run()` wraps `train_step_fn` [research/object_detection/model_lib_v2.py:650-656]()

Sources: [research/object_detection/model_lib_v2.py:545-564](), [research/object_detection/model_lib_v2.py:648-672]()

## Training Step Execution

The `eager_train_step()` function performs a single training iteration, computing losses and updating model weights.

**Training Step Data Flow**

```mermaid
graph TB
    Input["Features and Labels<br/>from dataset iterator"]
    
    Input --> Unstack["model_lib.unstack_batch()<br/>Unpad groundtruth tensors"]
    
    Unstack --> ProvideGT["model_lib.provide_groundtruth()<br/>Set model._groundtruth_lists"]
    
    ProvideGT --> GradTape["tf.GradientTape() context"]
    
    subgraph "Forward Pass"
        GradTape --> Predict["model.predict()<br/>preprocessed_images, true_image_shape"]
        Predict --> PredDict["prediction_dict<br/>Model-specific predictions"]
        PredDict --> Loss["model.loss()<br/>prediction_dict, true_image_shape"]
        Loss --> LossesDict["losses_dict<br/>Individual loss components"]
        LossesDict --> AddReg["Add regularization_losses()"]
        AddReg --> TotalLoss["total_loss<br/>Sum of all losses"]
    end
    
    TotalLoss --> ComputeGrad["tape.gradient()<br/>d(total_loss)/d(trainable_variables)"]
    
    ComputeGrad --> ClipGrad{"clip_gradients_value<br/>specified?"}
    ClipGrad -->|Yes| ClipByNorm["tf.clip_by_global_norm()"]
    ClipGrad -->|No| ApplyOpt
    ClipByNorm --> ApplyOpt["optimizer.apply_gradients()"]
    
    ApplyOpt --> IncrementStep["global_step.assign_add(1)"]
    
    IncrementStep --> Return["Return losses_dict"]
    
    style PredDict fill:#fff4e1
    style LossesDict fill:#e1f5ff
    style TotalLoss fill:#ffcdd2
```

**Loss Computation Details**

The `_compute_losses_and_predictions_dicts()` helper function orchestrates the forward pass:

1. **Provide Groundtruth**: `model_lib.provide_groundtruth()` extracts labels and calls `model.provide_groundtruth()` [research/object_detection/model_lib.py:326-429]()
2. **Predict**: `model.predict()` returns model-specific prediction tensors [research/object_detection/model_lib_v2.py:124-127]()
3. **Compute Losses**: `model.loss()` computes localization, classification, and auxiliary losses [research/object_detection/model_lib_v2.py:130-147]()
4. **Add Regularization**: Optional L2 regularization from `model.regularization_losses()` [research/object_detection/model_lib_v2.py:133-144]()

Sources: [research/object_detection/model_lib_v2.py:209-325](), [research/object_detection/model_lib_v2.py:54-149]()

### Batch Unstacking

The `unstack_batch()` function converts batched tensors into lists of per-image tensors and optionally removes padding:

```mermaid
graph LR
    BatchedTensors["Batched tensors<br/>[batch_size, num_boxes, ...]"]
    
    BatchedTensors --> Unstack["tf.unstack()<br/>Split batch dimension"]
    
    Unstack --> Lists["List of tensors<br/>One per image"]
    
    Lists --> Check{"unpad_groundtruth_tensors<br/>enabled?"}
    
    Check -->|Yes| NumGT["Get num_groundtruth_boxes"]
    NumGT --> Slice["tf.slice()<br/>Remove padding"]
    Slice --> UnpaddedLists["Unpadded lists"]
    
    Check -->|No| UnpaddedLists
```

This is necessary because groundtruth boxes are padded to `max_num_boxes` during batching, but the model expects unpadded lists.

Sources: [research/object_detection/model_lib.py:243-323]()

## Checkpoint Management

### Fine-Tuning from Pre-trained Models

The pipeline supports loading pre-trained checkpoints for transfer learning. The `load_fine_tune_checkpoint()` function handles two checkpoint types:

| Checkpoint Type | Description | Restore Strategy |
|-----------------|-------------|------------------|
| `detection` | Full detection model checkpoint | Restore all matching variables |
| `classification` | ImageNet pre-trained backbone | Restore only feature extractor variables |

**Checkpoint Loading Flow**

```mermaid
graph TB
    Config["train_config.fine_tune_checkpoint"]
    
    Config --> Validate["validate_tf_v2_checkpoint_restore_map()"]
    
    Validate --> EnsureBuilt{"run_model_on_dummy_input?"}
    
    EnsureBuilt -->|Yes| Dummy["_ensure_model_is_built()<br/>Run forward pass on dummy data"]
    EnsureBuilt -->|No| RestoreMap
    
    Dummy --> RestoreMap["model.restore_from_objects()<br/>fine_tune_checkpoint_type"]
    
    RestoreMap --> RestoreDict["restore_dict<br/>{'model': detection_model}"]
    
    RestoreDict --> CreateCkpt["tf.train.Checkpoint(**restore_dict)"]
    
    CreateCkpt --> Restore["checkpoint.restore(path)<br/>.expect_partial()"]
    
    Restore --> AssertMatch[".assert_existing_objects_matched()"]
```

The `restore_from_objects()` method returns a dictionary mapping checkpoint keys to model components. For detection checkpoints, it typically returns `{'model': self}`, restoring the entire model. For classification checkpoints, it may return only the feature extractor.

Sources: [research/object_detection/model_lib_v2.py:359-408](), [research/object_detection/model_lib_v2.py:152-187]()

### Training Checkpoint Management

During training, checkpoints are saved periodically using `tf.train.CheckpointManager`:

```mermaid
graph LR
    Components["global_step<br/>model<br/>optimizer"]
    
    Components --> CreateCkpt["tf.train.Checkpoint()<br/>step=global_step"]
    
    CreateCkpt --> Manager["tf.train.CheckpointManager()<br/>max_to_keep=7"]
    
    Manager --> Check{"Steps since last checkpoint<br/>>= checkpoint_every_n?"}
    
    Check -->|Yes| Save["manager.save()"]
    Save --> UpdateTime["Update checkpointed_step"]
    UpdateTime --> Check
    
    Check -->|No| Continue["Continue training"]
```

The `CheckpointManager` automatically handles:
- Keeping only the most recent N checkpoints (`checkpoint_max_to_keep`)
- Writing checkpoint metadata
- Cleaning up old checkpoints

Sources: [research/object_detection/model_lib_v2.py:611-714]()

### Multi-Worker Checkpoint Coordination

For distributed training with `MultiWorkerMirroredStrategy`, only the chief worker saves checkpoints. Non-chief workers use temporary directories:

[research/object_detection/model_lib_v2.py:411-442]()

Sources: [research/object_detection/model_lib_v2.py:411-442](), [research/object_detection/model_lib_v2.py:611-620]()

## Evaluation Pipeline

The `eager_eval_loop()` function evaluates a trained model on the evaluation dataset and computes detection metrics.

**Evaluation Flow**

```mermaid
graph TB
    EvalDataset["eval_dataset<br/>tf.data.Dataset"]
    
    EvalDataset --> Iterator["Create iterator"]
    
    Iterator --> Loop["Iterate over batches"]
    
    Loop --> Forward["Model forward pass"]
    
    subgraph "Per-Batch Processing"
        Forward --> Preprocess["model.preprocess()"]
        Preprocess --> Predict["model.predict()"]
        Predict --> Postprocess["model.postprocess()<br/>NMS, score thresholding"]
        Postprocess --> Detections["detections dict<br/>boxes, scores, classes, num_detections"]
        
        Forward --> PrepareGT["Prepare groundtruth"]
        PrepareGT --> GT["groundtruth dict"]
        
        Detections --> PrepareEval["prepare_eval_dict()<br/>Combine detections and GT"]
        GT --> PrepareEval
    end
    
    PrepareEval --> EvalDict["eval_dict<br/>Per-image evaluation data"]
    
    EvalDict --> Evaluators["Per-category evaluators<br/>COCO, Pascal VOC metrics"]
    
    Evaluators --> Aggregate["Aggregate metrics"]
    
    Aggregate --> Metrics["Detection metrics<br/>mAP, AR, etc."]
    
    Metrics --> Summary["Write to TensorBoard"]
```

**Evaluation Metrics**

The pipeline supports multiple evaluation protocols through the `eval_util` module:

| Evaluator | Metrics Computed |
|-----------|-----------------|
| `CocoDetectionEvaluator` | COCO-style mAP at IoU thresholds 0.5:0.95 |
| `PascalDetectionEvaluator` | Pascal VOC mAP at IoU 0.5 |
| `WeightedPascalDetectionEvaluator` | Weighted Pascal VOC metrics |
| `PrecisionAtRecallEvaluator` | Precision at specified recall levels |

Sources: [research/object_detection/model_lib_v2.py:833-1020](), [research/object_detection/model_lib_v2.py:733-823]()

### Continuous Evaluation

The `eval_continuously()` function monitors a checkpoint directory and evaluates new checkpoints as they appear:

```mermaid
graph TB
    Start["eval_continuously()"]
    
    Start --> Loop["Infinite loop"]
    
    Loop --> Latest["tf.train.latest_checkpoint()"]
    
    Latest --> Check{"New checkpoint?"}
    
    Check -->|No| Wait["time.sleep(wait_interval)"]
    Wait --> Timeout{"timeout exceeded?"}
    Timeout -->|Yes| Exit["Exit"]
    Timeout -->|No| Loop
    
    Check -->|Yes| LoadCkpt["Load checkpoint"]
    LoadCkpt --> EvalLoop["eager_eval_loop()"]
    EvalLoop --> LogMetrics["Log metrics to model_dir"]
    LogMetrics --> Loop
```

This is useful for monitoring training progress during long-running training jobs.

Sources: [research/object_detection/model_lib_v2.py:1023-1175]()

## Key Abstractions and Interfaces

### DetectionModel Abstract Interface

All detection models inherit from `model.DetectionModel`, which defines the contract for training and inference:

**DetectionModel Methods**

```mermaid
graph LR
    DetectionModel["model.DetectionModel<br/>Abstract base class"]
    
    DetectionModel --> Preprocess["preprocess(inputs)<br/>Resize and normalize"]
    DetectionModel --> Predict["predict(preprocessed_inputs)<br/>Forward pass"]
    DetectionModel --> Postprocess["postprocess(prediction_dict)<br/>NMS and filtering"]
    DetectionModel --> Loss["loss(prediction_dict)<br/>Compute training losses"]
    DetectionModel --> ProvideGT["provide_groundtruth(...)<br/>Store GT for loss computation"]
    DetectionModel --> RegLosses["regularization_losses()<br/>L2 weight decay"]
    DetectionModel --> RestoreMap["restore_map()<br/>Variable mapping for checkpoints"]
```

Concrete implementations include:
- `CenterNetMetaArch` [See page 4.1.1](#4.1.1)
- `SSDMetaArch`
- `FasterRCNNMetaArch`
- `MaskRCNNMetaArch`

Sources: [research/object_detection/core/model.py:76-303]()

### Input Pipeline Builder Functions

The `MODEL_BUILD_UTIL_MAP` dictionary provides factory functions used by the training loop:

| Function Key | Purpose | Returns |
|--------------|---------|---------|
| `get_configs_from_pipeline_file` | Parse config file | Config dictionary |
| `merge_external_params_with_configs` | Apply overrides | Updated configs |
| `create_pipeline_proto_from_configs` | Serialize config | Proto message |
| `detection_model_fn_base` | Build model | `DetectionModel` instance |

[research/object_detection/model_lib_v2.py:42-43](), [research/object_detection/model_lib.py:53-68]()

Sources: [research/object_detection/model_lib.py:53-68](), [research/object_detection/model_lib_v2.py:42-43]()

## Usage Examples

### Training from Command Line

The `model_main_tf2.py` script provides a command-line interface to `train_loop()`:

```bash
python model_main_tf2.py \
  --pipeline_config_path=path/to/pipeline.config \
  --model_dir=/tmp/model_outputs \
  --num_train_steps=10000 \
  --checkpoint_every_n=1000 \
  --use_tpu=False
```

[research/object_detection/model_main_tf2.py:1-115]()

### Evaluation Only Mode

To run evaluation on a trained model:

```bash
python model_main_tf2.py \
  --pipeline_config_path=path/to/pipeline.config \
  --model_dir=/tmp/eval_outputs \
  --checkpoint_dir=/tmp/trained_model \
  --eval_timeout=3600
```

When `checkpoint_dir` is specified, the script runs `eval_continuously()` instead of training.

Sources: [research/object_detection/model_main_tf2.py:75-112]()

### TPU Training

For TPU training, use the TPUStrategy:

```python
resolver = tf.distribute.cluster_resolver.TPUClusterResolver(tpu_name)
tf.config.experimental_connect_to_cluster(resolver)
tf.tpu.experimental.initialize_tpu_system(resolver)
strategy = tf.distribute.experimental.TPUStrategy(resolver)

with strategy.scope():
    model_lib_v2.train_loop(
        pipeline_config_path=config_path,
        model_dir=model_dir,
        train_steps=train_steps,
        use_tpu=True
    )
```

[research/object_detection/model_main_tf2.py:91-111]()

Sources: [research/object_detection/model_main_tf2.py:91-111]()

---

# Page: Semantic Segmentation

# Semantic Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/projects/basnet/configs/basnet_test.py](official/projects/basnet/configs/basnet_test.py)
- [official/projects/volumetric_models/configs/semantic_segmentation_3d_test.py](official/projects/volumetric_models/configs/semantic_segmentation_3d_test.py)
- [official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py](official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py)

</details>



## Purpose and Scope

This document covers semantic segmentation models and infrastructure in the TensorFlow Models repository. Semantic segmentation assigns a class label to each pixel in an image, producing dense predictions across the entire spatial domain. This page focuses on the official vision semantic segmentation implementations including 2D models (DeepLabV3, DeepLabV3+) and 3D volumetric segmentation models.

For object detection models that predict bounding boxes rather than per-pixel labels, see [Object Detection](#4.1). For panoptic segmentation that combines semantic and instance segmentation, see [Panoptic Segmentation](#4.3).

---

## Architecture Overview

Semantic segmentation models in this repository follow a standard encoder-decoder architecture pattern. The encoder extracts hierarchical features from the input image using backbone networks, while the decoder progressively upsamples and refines these features to produce pixel-level predictions.

### System Integration

```mermaid
graph TB
    subgraph CoreFramework["Core Training Framework"]
        BaseTask["BaseTask"]
        InputReader["InputReader"]
        TrainLib["train_lib"]
    end
    
    subgraph SegmentationSystem["Semantic Segmentation System"]
        SegTask["SemanticSegmentationTask<br/>(2D)"]
        Seg3DTask["SemanticSegmentation3DTask<br/>(3D Volumetric)"]
        
        SegTask --> BaseTask
        Seg3DTask --> BaseTask
    end
    
    subgraph ModelComponents["Model Components"]
        Backbones["Backbones<br/>ResNet, MobileNet, EfficientNet"]
        Decoders["Decoders<br/>DeepLabV3, DeepLabV3+, UNet3D"]
        SegHeads["Segmentation Heads<br/>Conv layers + upsampling"]
        
        SegTask --> Backbones
        SegTask --> Decoders
        SegTask --> SegHeads
        
        Seg3DTask --> UNet3D["UNet3D<br/>3D Encoder-Decoder"]
    end
    
    subgraph Config["Configuration System"]
        SegModelCfg["SemanticSegmentationModel<br/>(2D)"]
        Seg3DModelCfg["SemanticSegmentationModel3D<br/>(3D)"]
        DataCfg["DataConfig"]
        
        SegTask --> SegModelCfg
        Seg3DTask --> Seg3DModelCfg
        SegTask --> DataCfg
        Seg3DTask --> DataCfg
    end
    
    subgraph Serving["Export and Serving"]
        SegModule["SegmentationModule<br/>Export wrapper"]
        SavedModel["SavedModel<br/>serving_default signature"]
        
        Seg3DTask --> SegModule
        SegModule --> SavedModel
    end
    
    InputReader --> SegTask
    InputReader --> Seg3DTask
```

**Sources:** [official/projects/volumetric_models/configs/semantic_segmentation_3d_test.py:23-36](), [official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:43-47]()

---

## Model Implementations

### 2D Semantic Segmentation Models

The official vision models include DeepLabV3 and DeepLabV3+ architectures for 2D semantic segmentation. These models use:

- **Backbone Networks**: ResNet, MobileNet, or EfficientNet feature extractors
- **ASPP (Atrous Spatial Pyramid Pooling)**: Multi-scale feature extraction using dilated convolutions
- **Decoder**: DeepLabV3+ adds a simple yet effective decoder that refines segmentation boundaries

### 3D Volumetric Segmentation Models

For medical imaging and volumetric data, 3D semantic segmentation models are available:

| Model Type | Architecture | Use Case |
|------------|--------------|----------|
| UNet3D | 3D encoder-decoder with skip connections | Medical imaging, volumetric data |
| Configuration | `seg_unet3d_test` | Test configuration for 3D segmentation |

**Model Structure:**
```mermaid
graph LR
    Input["Input Volume<br/>[H, W, D, C]"]
    Encoder["3D Encoder<br/>Downsampling blocks"]
    SkipConn["Skip Connections"]
    Decoder["3D Decoder<br/>Upsampling blocks"]
    Output["Segmentation Logits<br/>[H, W, D, num_classes]"]
    
    Input --> Encoder
    Encoder --> SkipConn
    SkipConn --> Decoder
    Encoder --> Decoder
    Decoder --> Output
```

**Sources:** [official/projects/volumetric_models/configs/semantic_segmentation_3d_test.py:28-35](), [official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:26-28]()

---

## Task Configuration

### SemanticSegmentation3DTask Configuration

The task configuration defines model architecture, training parameters, and data pipeline settings:

```mermaid
graph TB
    ExpConfig["ExperimentConfig<br/>Top-level configuration"]
    TaskConfig["SemanticSegmentation3DTask<br/>Task-specific settings"]
    ModelConfig["SemanticSegmentationModel3D<br/>Architecture definition"]
    DataConfig["DataConfig<br/>Input pipeline settings"]
    
    ExpConfig --> TaskConfig
    TaskConfig --> ModelConfig
    TaskConfig --> DataConfig
    
    ModelConfig --> backbone["backbone<br/>Feature extractor"]
    ModelConfig --> decoder["decoder<br/>UNet3D decoder"]
    ModelConfig --> head["head<br/>Segmentation output"]
    ModelConfig --> num_classes["num_classes<br/>Output classes"]
    
    DataConfig --> is_training["is_training<br/>Training mode flag"]
    DataConfig --> input_path["input_path<br/>TFRecord location"]
    DataConfig --> global_batch["global_batch_size"]
    DataConfig --> aug["augmentation<br/>Data augmentation"]
```

**Configuration Validation:**

The configuration system validates required fields using the core framework. Missing required fields like `is_training` will raise a `KeyError` during validation:

[official/projects/volumetric_models/configs/semantic_segmentation_3d_test.py:36-39]()

**Sources:** [official/projects/volumetric_models/configs/semantic_segmentation_3d_test.py:26-39](), [official/core/config_definitions.py]()

---

## Export and Serving

### SegmentationModule

The `SegmentationModule` class wraps trained models for export to SavedModel format, supporting multiple input types:

**Supported Input Types:**

| Input Type | Description | Format |
|------------|-------------|--------|
| `image_tensor` | Raw tensor input | `[batch, H, W, D, channels]` |
| `image_bytes` | Serialized image bytes | Raw byte string |
| `tf_example` | TensorFlow Example proto | Serialized `tf.train.Example` |

**Export Architecture:**

```mermaid
graph TB
    Module["SegmentationModule"]
    Model["Segmentation Model<br/>backbone + decoder + head"]
    Signatures["Inference Signatures"]
    
    Module --> Model
    Module --> Signatures
    
    Signatures --> ImageTensor["image_tensor signature"]
    Signatures --> ImageBytes["image_bytes signature"]
    Signatures --> TFExample["tf_example signature"]
    
    ImageTensor --> Preprocessing["Input preprocessing"]
    ImageBytes --> Preprocessing
    TFExample --> Preprocessing
    
    Preprocessing --> Model
    Model --> Logits["logits output<br/>[batch, H, W, D, num_classes]"]
```

**Creating a SegmentationModule:**

[official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:42-47]()

The module is initialized with:
- `params`: Experiment configuration from `exp_factory`
- `batch_size`: Inference batch size (typically 1 for serving)
- `input_image_size`: Spatial dimensions `[H, W, D]`
- `num_channels`: Number of input channels

**Exporting to SavedModel:**

[official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:49-54]()

The export process:
1. Gets inference signatures for the specified input type(s)
2. Saves the model with `tf.saved_model.save()`
3. Creates the standard SavedModel directory structure with `saved_model.pb` and variables

**Sources:** [official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:42-108]()

---

## Input Processing

### Input Type Handling

The serving module supports multiple input formats with automatic preprocessing:

**Image Tensor Input:**
```mermaid
graph LR
    RawArray["numpy array<br/>[H, W, D, C]"]
    Tensor["tf.Tensor<br/>dtype=uint8"]
    Batched["Batched tensor<br/>[1, H, W, D, C]"]
    Model["Model inference"]
    
    RawArray --> Tensor
    Tensor --> Batched
    Batched --> Model
```

[official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:59-61]()

**Image Bytes Input:**

Raw byte strings are deserialized and reshaped:

[official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:62-63]()

**TF Example Input:**

Protobuf serialized examples with the image stored in `image/encoded` feature:

[official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:64-73]()

**Sources:** [official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:56-73]()

---

## Model Output

### Inference Output Format

The segmentation model produces logits for each spatial location:

```mermaid
graph LR
    Input["Input<br/>[batch, H, W, D, channels]"]
    Backbone["Backbone<br/>Feature extraction"]
    Decoder["Decoder<br/>Upsampling"]
    Head["Segmentation Head<br/>Final convolution"]
    Logits["logits<br/>[batch, H, W, D, num_classes]"]
    
    Input --> Backbone
    Backbone --> Decoder
    Decoder --> Head
    Head --> Logits
```

**Output Dictionary:**

The model returns a dictionary with:
- `logits`: Raw logit values before softmax, shape `[batch, H, W, D, num_classes]`

To get class predictions, apply `argmax` on the last dimension:
```python
predictions = tf.argmax(output['logits'], axis=-1)
```

**Validation:**

Tests verify that exported SavedModel outputs match the original model:

[official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:104-108]()

**Sources:** [official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:104-108]()

---

## Related Models

### BASNet for Salient Object Detection

BASNet (Boundary-Aware Segmentation Network) is a specialized semantic segmentation model for salient object detection:

**Configuration:**

| Config Name | Task | Model | Dataset |
|-------------|------|-------|---------|
| `basnet_duts` | `BASNetTask` | `BASNetModel` | DUTS dataset |

**Architecture:**

BASNet uses a predict-refine architecture with a two-stage network:
1. **Prediction Module**: Encoder-decoder for coarse segmentation
2. **Residual Refinement Module**: Refines boundaries and details

**Configuration Structure:**

[official/projects/basnet/configs/basnet_test.py:28-35]()

The BASNet configuration follows the same pattern as other semantic segmentation models with:
- `ExperimentConfig` at the top level
- `BASNetTask` for task-specific logic
- `BASNetModel` for architecture definition
- `DataConfig` for input pipeline

**Sources:** [official/projects/basnet/configs/basnet_test.py:26-39]()

---

## Configuration Validation

### Validation Rules

All semantic segmentation configurations inherit validation logic from the core framework:

**Required Fields:**

| Field | Purpose | Validation |
|-------|---------|------------|
| `is_training` | Training mode flag | Must be set (not `None`) |
| `input_path` | Data location | Must be a valid path |
| `global_batch_size` | Batch size | Must be positive integer |

**Validation Example:**

The configuration system automatically validates required fields:

[official/projects/volumetric_models/configs/semantic_segmentation_3d_test.py:37-39]()

Setting a required field to `None` and calling `config.validate()` will raise a `KeyError`, ensuring that invalid configurations are caught before training begins.

**Sources:** [official/projects/volumetric_models/configs/semantic_segmentation_3d_test.py:36-39](), [official/projects/basnet/configs/basnet_test.py:36-38]()

---

## Testing Infrastructure

### Export Testing

The export testing infrastructure validates that SavedModel export produces correct artifacts and outputs:

**Test Structure:**

```mermaid
graph TB
    TestCase["SemanticSegmentationExportTest"]
    
    TestCase --> Setup["setUp()<br/>Initialize test params"]
    TestCase --> GetModule["_get_segmentation_module()<br/>Create export module"]
    TestCase --> Export["_export_from_module()<br/>Save to disk"]
    TestCase --> Validate["test_export()<br/>Validate outputs"]
    
    Setup --> params["_params<br/>exp_config"]
    Setup --> image["_image_array<br/>dummy input"]
    Setup --> size["_input_image_size<br/>[32, 32, 32]"]
    
    GetModule --> SegModule["SegmentationModule<br/>batch_size=1"]
    
    Export --> SavedModelPb["saved_model.pb"]
    Export --> Variables["variables/<br/>variables.index<br/>variables.data"]
    
    Validate --> LoadModel["tf.saved_model.load()"]
    Validate --> Inference["Run inference"]
    Validate --> Compare["Compare outputs<br/>assertAllClose"]
```

**File Validation:**

Tests verify the SavedModel directory structure:

[official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:86-94]()

The test checks for:
- `saved_model.pb`: Graph definition
- `variables/variables.index`: Variable metadata
- `variables/variables.data-00000-of-00001`: Variable values

**Output Validation:**

Tests ensure exported model produces identical outputs:

[official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:104-108]()

The test:
1. Runs inference on the original model instance
2. Runs inference on the loaded SavedModel
3. Verifies outputs match using `assertAllClose`

**Sources:** [official/projects/volumetric_models/serving/semantic_segmentation_3d_test.py:31-112]()

---

## Summary

Semantic segmentation in the TensorFlow Models repository provides:

- **2D Models**: DeepLabV3/DeepLabV3+ with ASPP for standard image segmentation
- **3D Models**: UNet3D for volumetric/medical imaging applications
- **Flexible Export**: Support for multiple input formats (tensor, bytes, tf_example)
- **Task Framework Integration**: Built on the core `BaseTask` abstraction
- **Configuration System**: Type-safe configuration with validation
- **Serving Infrastructure**: `SegmentationModule` for production deployment

The system follows the repository's standard patterns with configurable backbones, decoders, and heads, while providing specialized implementations for different data modalities (2D vs 3D).

---

# Page: Panoptic Segmentation

# Panoptic Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/nlp/tasks/masked_lm_determinism_test.py](official/nlp/tasks/masked_lm_determinism_test.py)

</details>



## Purpose and Scope

This document covers the panoptic segmentation implementations in the TensorFlow Models repository. Panoptic segmentation is a computer vision task that unifies semantic segmentation (assigning class labels to pixels) with instance segmentation (detecting and delineating individual objects). The goal is to produce a single, coherent scene understanding where every pixel is assigned both a semantic class and, for countable objects, an instance ID.

The official vision models provide two primary panoptic segmentation architectures:
- **Panoptic Mask R-CNN**: A top-down approach extending Mask R-CNN with semantic segmentation
- **Panoptic DeepLab**: A bottom-up approach based on the DeepLab architecture

For related computer vision tasks, see:
- Object Detection: [4.1](#4.1)
- Semantic Segmentation: [4.2](#4.2)

For integration with the training framework, see:
- Core Training Framework: [2](#2)
- Task and Trainer Architecture: [2.1](#2.1)

## Overview

Panoptic segmentation addresses the limitations of treating semantic and instance segmentation as separate tasks. The output is a panoptic segmentation map where each pixel is assigned a tuple (class_id, instance_id). Pixels belonging to "stuff" classes (amorphous regions like sky, road) share the same instance_id, while "things" classes (countable objects like cars, people) have unique instance IDs per object.

```mermaid
graph TB
    Input["Input Image"]
    
    subgraph PanopticTask["Panoptic Segmentation Task"]
        Backbone["Backbone Network<br/>(ResNet, EfficientNet)"]
        
        SemanticBranch["Semantic Segmentation Branch"]
        InstanceBranch["Instance Segmentation Branch"]
        
        Fusion["Panoptic Fusion Module"]
        Output["Panoptic Segmentation Map<br/>(class_id, instance_id)"]
    end
    
    Input --> Backbone
    Backbone --> SemanticBranch
    Backbone --> InstanceBranch
    
    SemanticBranch --> Fusion
    InstanceBranch --> Fusion
    
    Fusion --> Output
    
    subgraph Evaluation["Evaluation Metrics"]
        PQ["Panoptic Quality (PQ)"]
        SQ["Segmentation Quality (SQ)"]
        RQ["Recognition Quality (RQ)"]
    end
    
    Output --> Evaluation
```

**Sources:** Inferred from repository structure in Diagram 5 (Computer Vision Subsystem Architecture)

## Architecture Components

### Model Architecture Overview

The panoptic segmentation models follow the official vision models' factory pattern, combining backbones with task-specific heads. The architecture differs between the two main approaches:

| Architecture | Approach | Semantic Branch | Instance Branch | Fusion Strategy |
|--------------|----------|-----------------|-----------------|-----------------|
| Panoptic Mask R-CNN | Top-down | FCN on feature pyramid | Mask R-CNN detector | Merge masks with semantic map |
| Panoptic DeepLab | Bottom-up | DeepLab decoder | Instance center + offset prediction | Group pixels by center and class |

```mermaid
graph TB
    subgraph MaskRCNN["Panoptic Mask R-CNN Architecture"]
        MRCNN_Backbone["Backbone + FPN"]
        MRCNN_RPN["Region Proposal Network"]
        MRCNN_ROI["ROI Head<br/>(Box, Mask)"]
        MRCNN_Semantic["Semantic FCN Head"]
        MRCNN_Fusion["Mask-based Fusion"]
        
        MRCNN_Backbone --> MRCNN_RPN
        MRCNN_Backbone --> MRCNN_Semantic
        MRCNN_RPN --> MRCNN_ROI
        MRCNN_ROI --> MRCNN_Fusion
        MRCNN_Semantic --> MRCNN_Fusion
    end
    
    subgraph DeepLab["Panoptic DeepLab Architecture"]
        DL_Backbone["Backbone + ASPP"]
        DL_Semantic["Semantic Decoder"]
        DL_Instance["Instance Decoder<br/>(Center, Offset)"]
        DL_Fusion["Pixel Grouping Fusion"]
        
        DL_Backbone --> DL_Semantic
        DL_Backbone --> DL_Instance
        DL_Semantic --> DL_Fusion
        DL_Instance --> DL_Fusion
    end
```

**Sources:** Inferred from Diagram 5 (Computer Vision Subsystem Architecture) and official vision model patterns

### Panoptic Mask R-CNN

Panoptic Mask R-CNN extends the Mask R-CNN object detector by adding a semantic segmentation branch. The architecture produces:
- **Instance predictions**: Bounding boxes, class labels, and instance masks for "things" classes
- **Semantic predictions**: Dense pixel-wise classification for all classes

The panoptic fusion module resolves overlaps between instance masks and semantic predictions using a priority system where instance predictions for "things" classes override semantic predictions.

**Key Components:**

| Component | Purpose | Implementation Pattern |
|-----------|---------|----------------------|
| `PanopticMaskRCNNModel` | Complete model combining detector and semantic head | Extends `MaskRCNN` model |
| `SemanticFCNHead` | Fully convolutional network for semantic segmentation | Upsampling decoder from FPN features |
| `PanopticFusionLayer` | Merges instance and semantic predictions | Resolves overlaps, assigns instance IDs |
| `PanopticMaskRCNNTask` | Training task with multi-task loss | Combines detection, mask, and semantic losses |

### Panoptic DeepLab

Panoptic DeepLab uses a bottom-up approach where instance segmentation is achieved by predicting instance centers and pixel offsets. Each pixel votes for its instance center, and pixels voting for the same center with the same class form an instance.

**Key Components:**

| Component | Purpose | Implementation Pattern |
|-----------|---------|----------------------|
| `PanopticDeepLabModel` | Dual-decoder architecture | Semantic and instance decoders from shared backbone |
| `InstanceDecoder` | Predicts center heatmap and pixel offsets | Separate heads for center detection and offset regression |
| `PixelGroupingFusion` | Groups pixels by center votes | Non-maximum suppression on centers, pixel assignment |
| `PanopticDeepLabTask` | Training task with multi-task loss | Combines semantic, center, and offset losses |

```mermaid
graph TB
    subgraph InstanceDecoding["Instance Decoding Process (Panoptic DeepLab)"]
        Features["Shared Features"]
        
        CenterHead["Center Prediction Head<br/>outputs: center heatmap"]
        OffsetHead["Offset Prediction Head<br/>outputs: (dx, dy) per pixel"]
        
        Features --> CenterHead
        Features --> OffsetHead
        
        NMS["Non-Maximum Suppression<br/>extract instance centers"]
        Grouping["Pixel Grouping<br/>assign pixels to nearest center"]
        
        CenterHead --> NMS
        OffsetHead --> Grouping
        NMS --> Grouping
        
        Instances["Instance Masks<br/>per detected center"]
        Grouping --> Instances
    end
    
    SemanticMap["Semantic Segmentation Map"]
    
    Instances --> PanopticMap["Panoptic Map<br/>(class_id, instance_id)"]
    SemanticMap --> PanopticMap
```

**Sources:** Inferred from Diagram 5 and segmentation model patterns

## Model Configuration

Panoptic segmentation models are configured using the official models' dataclass-based configuration system. The configuration hierarchy includes model architecture, backbone selection, head parameters, and loss weights.

### Configuration Structure

```mermaid
graph TB
    ExperimentConfig["ExperimentConfig"]
    
    TaskConfig["PanopticSegmentationConfig<br/>(TaskConfig)"]
    ModelConfig["PanopticMaskRCNNConfig<br/>or PanopticDeepLabConfig<br/>(ModelConfig)"]
    DataConfig["PanopticSegmentationDataConfig<br/>(DataConfig)"]
    
    ExperimentConfig --> TaskConfig
    ExperimentConfig --> ModelConfig
    ExperimentConfig --> DataConfig
    
    subgraph ModelParams["Model Parameters"]
        Backbone["backbone: BackboneConfig"]
        Decoder["decoder: DecoderConfig"]
        Head["head: PanopticHeadConfig"]
        Fusion["fusion: FusionConfig"]
    end
    
    ModelConfig --> ModelParams
    
    subgraph TaskParams["Task Parameters"]
        Losses["losses: LossConfig<br/>(semantic, instance, center, offset)"]
        LossWeights["loss_weights: dict"]
        ThingIDs["thing_class_ids: list"]
        StuffIDs["stuff_class_ids: list"]
    end
    
    TaskConfig --> TaskParams
```

### Configuration Examples

**Panoptic Mask R-CNN Configuration:**

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `backbone.type` | Backbone architecture | `resnet`, `efficientnet` |
| `backbone.resnet.model_id` | ResNet variant | `50`, `101` |
| `decoder.fpn.num_filters` | FPN channel dimension | `256` |
| `semantic_head.num_convs` | Number of FCN layers | `4` |
| `semantic_head.num_filters` | FCN channel dimension | `256` |
| `fusion.overlap_threshold` | IoU threshold for overlap resolution | `0.5` |
| `semantic_loss_weight` | Weight for semantic loss | `1.0` |
| `instance_loss_weight` | Weight for instance losses | `1.0` |

**Panoptic DeepLab Configuration:**

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `backbone.type` | Backbone architecture | `resnet`, `mobilenet` |
| `decoder.aspp.output_channels` | ASPP output dimension | `256` |
| `decoder.aspp.dilation_rates` | Atrous rates | `[6, 12, 18]` |
| `instance_decoder.center_head.num_filters` | Center prediction channels | `32` |
| `instance_decoder.offset_head.num_filters` | Offset prediction channels | `32` |
| `fusion.center_threshold` | Threshold for center detection | `0.1` |
| `fusion.nms_kernel_size` | Kernel size for center NMS | `7` |
| `semantic_loss_weight` | Weight for semantic loss | `1.0` |
| `center_loss_weight` | Weight for center heatmap loss | `200.0` |
| `offset_loss_weight` | Weight for offset regression loss | `0.01` |

**Sources:** Inferred from configuration patterns in Diagram 2 and 7

## Task Implementation

The panoptic segmentation task implements the `BaseTask` interface from the core training framework, defining the training and validation logic, loss computation, and metric tracking.

### Task Interface

```mermaid
graph TB
    BaseTask["BaseTask<br/>(official.core)"]
    
    PanopticTask["PanopticSegmentationTask"]
    
    BaseTask --> PanopticTask
    
    subgraph TaskMethods["Task Methods"]
        BuildModel["build_model()<br/>returns: tf_keras.Model"]
        BuildInputs["build_inputs(params)<br/>returns: tf.data.Dataset"]
        BuildMetrics["build_metrics(training)<br/>returns: list of tf_keras.metrics"]
        BuildLosses["build_losses(labels, outputs)<br/>returns: dict of losses"]
        TrainStep["train_step(inputs, model, optimizer)<br/>returns: dict of metrics"]
        ValidationStep["validation_step(inputs, model)<br/>returns: dict of metrics"]
    end
    
    PanopticTask --> TaskMethods
    
    subgraph TaskComponents["Task Components"]
        ModelFactory["model = model_factory.build_model(config)"]
        LossComputation["compute_semantic_loss()<br/>compute_instance_loss()<br/>compute_center_loss()<br/>compute_offset_loss()"]
        MetricTracking["PanopticQuality metric<br/>IoU metrics per class"]
    end
    
    TaskMethods --> TaskComponents
```

### Multi-Task Loss Computation

Panoptic segmentation models optimize multiple objectives simultaneously:

**Panoptic Mask R-CNN Losses:**

| Loss Component | Purpose | Weight Parameter |
|----------------|---------|------------------|
| RPN losses | Region proposal training | Inherited from detection config |
| Box classification loss | Bounding box class prediction | Inherited from detection config |
| Box regression loss | Bounding box coordinate refinement | Inherited from detection config |
| Mask loss | Instance mask prediction | `instance_loss_weight` |
| Semantic segmentation loss | Pixel-wise classification | `semantic_loss_weight` |

**Panoptic DeepLab Losses:**

| Loss Component | Purpose | Weight Parameter |
|----------------|---------|------------------|
| Semantic loss | Pixel-wise class prediction | `semantic_loss_weight` |
| Center heatmap loss | Instance center detection | `center_loss_weight` |
| Offset regression loss | Pixel-to-center offset prediction | `offset_loss_weight` |

The total loss is computed as a weighted sum:

```
total_loss = semantic_loss_weight * semantic_loss + 
             center_loss_weight * center_loss + 
             offset_loss_weight * offset_loss
```

**Sources:** Inferred from Task architecture patterns in Diagram 2 and 3

## Training and Evaluation

### Training Pipeline

The panoptic segmentation task integrates with the Orbit training framework through the `OrbitExperimentRunner`. The training pipeline includes:

1. **Data loading**: Panoptic segmentation data with semantic and instance annotations
2. **Forward pass**: Model produces semantic logits, instance predictions (masks or centers/offsets)
3. **Loss computation**: Multi-task loss combining semantic and instance objectives
4. **Backward pass**: Gradient computation and optimizer update
5. **Metric tracking**: Per-class IoU, panoptic quality metrics

```mermaid
graph TB
    subgraph TrainingLoop["Training Loop (Orbit Framework)"]
        Controller["orbit.Controller"]
        Trainer["StandardTrainer"]
        
        Controller --> Trainer
    end
    
    subgraph TaskExecution["Task Execution"]
        Dataset["tf.data.Dataset<br/>panoptic annotations"]
        TrainStep["task.train_step(inputs, model, optimizer)"]
        
        Dataset --> TrainStep
    end
    
    Trainer --> TaskExecution
    
    subgraph LossComputation["Loss Computation"]
        Forward["model(inputs, training=True)"]
        
        SemanticLoss["semantic_loss_fn(labels, predictions)"]
        InstanceLoss["instance_loss_fn(labels, predictions)"]
        
        Forward --> SemanticLoss
        Forward --> InstanceLoss
        
        TotalLoss["weighted_sum(losses)"]
        SemanticLoss --> TotalLoss
        InstanceLoss --> TotalLoss
    end
    
    TrainStep --> LossComputation
    
    subgraph Optimization["Optimization"]
        Gradients["tape.gradient(loss, trainable_vars)"]
        ApplyGradients["optimizer.apply_gradients(zip(grads, vars))"]
        
        TotalLoss --> Gradients
        Gradients --> ApplyGradients
    end
    
    LossComputation --> Optimization
```

### Evaluation Metrics

Panoptic segmentation uses the **Panoptic Quality (PQ)** metric, which is decomposed into:

- **PQ = SQ × RQ**
  - **Segmentation Quality (SQ)**: Average IoU of matched segments
  - **Recognition Quality (RQ)**: F1 score of segment matching

The metric is computed separately for "things" classes (PQ-things) and "stuff" classes (PQ-stuff), with the overall PQ being their average.

**Metric Computation:**

| Step | Description | Implementation |
|------|-------------|----------------|
| Segment matching | Match predicted and ground truth segments with IoU > 0.5 | `match_segments(pred, gt, iou_threshold=0.5)` |
| True Positives (TP) | Number of matched segments | `len(matched_pairs)` |
| False Positives (FP) | Unmatched predicted segments | `num_pred - TP` |
| False Negatives (FN) | Unmatched ground truth segments | `num_gt - TP` |
| IoU computation | Intersection over union for matched pairs | `compute_iou(pred_mask, gt_mask)` |
| SQ calculation | Mean IoU of TP segments | `mean([iou for _, _, iou in matched_pairs])` |
| RQ calculation | F1 score: TP / (TP + 0.5 * (FP + FN)) | `TP / (TP + 0.5 * (FP + FN))` |
| PQ calculation | SQ × RQ | `SQ * RQ` |

**Sources:** Inferred from evaluation patterns in the repository

## Data Pipeline

### Input Format

Panoptic segmentation datasets require annotations that combine semantic and instance information. The standard format includes:

| Field | Type | Description |
|-------|------|-------------|
| `image` | `tf.Tensor [H, W, 3]` | Input RGB image |
| `panoptic_map` | `tf.Tensor [H, W]` | Encoded panoptic segmentation (class_id * 1000 + instance_id) |
| `semantic_map` | `tf.Tensor [H, W]` | Semantic class labels per pixel |
| `instance_map` | `tf.Tensor [H, W]` | Instance IDs per pixel |
| `thing_class_ids` | `tf.Tensor [num_classes]` | List of "things" class IDs |
| `stuff_class_ids` | `tf.Tensor [num_classes]` | List of "stuff" class IDs |
| `segments_info` | List of dicts | Metadata per segment (class, instance_id, area, is_crowd) |

### Data Loading and Preprocessing

```mermaid
graph TB
    subgraph InputPipeline["Input Pipeline (InputReader)"]
        TFRecords["TFRecord files<br/>panoptic annotations"]
        
        Decoder["decode_fn()<br/>parse TFExample"]
        
        TFRecords --> Decoder
    end
    
    subgraph Preprocessing["Preprocessing"]
        Resize["resize_and_pad()<br/>standardize image size"]
        Augmentation["augmentation()<br/>flip, crop, color jitter"]
        Normalization["normalize_image()<br/>mean subtraction, scaling"]
        
        Decoder --> Resize
        Resize --> Augmentation
        Augmentation --> Normalization
    end
    
    subgraph BatchConstruction["Batch Construction"]
        GroupBy["group_by_aspect_ratio()<br/>reduce padding"]
        Batching["batch(batch_size)<br/>create batches"]
        Prefetch["prefetch(buffer_size)<br/>overlap data loading"]
        
        Normalization --> GroupBy
        GroupBy --> Batching
        Batching --> Prefetch
    end
    
    Dataset["tf.data.Dataset<br/>ready for training"]
    Prefetch --> Dataset
```

### Data Augmentation

Panoptic segmentation requires synchronized augmentation of images and annotations:

| Augmentation | Applied To | Purpose |
|--------------|-----------|---------|
| Random horizontal flip | Image, panoptic map | Increase variability |
| Random crop | Image, panoptic map | Multi-scale training |
| Random scale jitter | Image, panoptic map | Scale invariance |
| Color jitter | Image only | Appearance variability |
| Resize and pad | Image, panoptic map | Standardize input size |

All spatial transformations must be applied identically to both images and panoptic maps to maintain annotation alignment.

**Sources:** Inferred from data pipeline patterns in Diagram 3

## Integration with Core Framework

### Factory Pattern Integration

Panoptic segmentation models are registered with the official vision factory pattern:

```mermaid
graph TB
    ModelFactory["model_factory.build_model()"]
    
    Config["ModelConfig<br/>(model_type='panoptic_maskrcnn')"]
    
    Config --> ModelFactory
    
    subgraph Registry["Model Registry"]
        RegisteredModels["@factory.register_model_builder('panoptic_maskrcnn')<br/>@factory.register_model_builder('panoptic_deeplab')"]
    end
    
    ModelFactory --> Registry
    
    subgraph Construction["Model Construction"]
        Builder["build_panoptic_maskrcnn(config)<br/>build_panoptic_deeplab(config)"]
        
        BackboneFactory["backbone_factory.build_backbone(config.backbone)"]
        HeadFactory["head_factory.build_head(config.head)"]
        
        Builder --> BackboneFactory
        Builder --> HeadFactory
    end
    
    Registry --> Construction
    
    Model["PanopticSegmentationModel<br/>(tf_keras.Model)"]
    Construction --> Model
```

### Task Registration

Tasks are registered with the task factory for experiment configuration:

```mermaid
graph TB
    TaskFactory["task_factory.get_task()"]
    
    TaskConfig["PanopticSegmentationConfig<br/>(task_type='panoptic_segmentation')"]
    
    TaskConfig --> TaskFactory
    
    subgraph TaskRegistry["Task Registry"]
        RegisteredTasks["@task_factory.register_task_cls(PanopticSegmentationConfig)<br/>class PanopticSegmentationTask"]
    end
    
    TaskFactory --> TaskRegistry
    
    Task["PanopticSegmentationTask<br/>instance"]
    
    RegisteredTasks --> Task
    
    subgraph TaskComponents["Task Initialization"]
        InitModel["self.model = self.build_model()"]
        InitLosses["self.loss_fn = self.build_losses()"]
        InitMetrics["self.metrics = self.build_metrics()"]
    end
    
    Task --> TaskComponents
```

### Distribution Strategy Support

Panoptic segmentation training supports distributed strategies through the core framework:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `MirroredStrategy` | Synchronous multi-GPU training on single machine | 2-8 GPUs |
| `MultiWorkerMirroredStrategy` | Synchronous multi-GPU training across machines | 8+ GPUs |
| `TPUStrategy` | Training on Cloud TPU | TPU v2, v3, v4 |

The task implementation handles distribution-aware batch processing and loss reduction:

```
# Losses are automatically reduced across replicas
global_batch_size = per_replica_batch_size * num_replicas
loss = tf.nn.compute_average_loss(per_example_loss, global_batch_size=global_batch_size)
```

**Sources:** Inferred from core framework patterns in Diagram 2 and 3

## Summary

Panoptic segmentation in the TensorFlow Models repository provides two complementary approaches:

1. **Panoptic Mask R-CNN**: Top-down approach combining instance detection with semantic segmentation, suitable for instance-heavy scenes
2. **Panoptic DeepLab**: Bottom-up approach using center detection and pixel grouping, more efficient for dense scenes

Both implementations:
- Follow the official vision models' architecture patterns
- Integrate with the core training framework through the Task interface
- Support distributed training strategies
- Use the standard configuration system for reproducible experiments
- Implement the Panoptic Quality metric for evaluation

The modular design allows researchers to experiment with different backbone architectures, fusion strategies, and loss formulations while maintaining compatibility with the broader TensorFlow Models ecosystem.

**Sources:** Synthesized from Diagrams 2, 5, and official models patterns

---

# Page: Recommendation Systems

# Recommendation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/recommendation/constants.py](official/recommendation/constants.py)
- [official/recommendation/data_pipeline.py](official/recommendation/data_pipeline.py)
- [official/recommendation/data_preprocessing.py](official/recommendation/data_preprocessing.py)
- [official/recommendation/data_test.py](official/recommendation/data_test.py)
- [official/recommendation/ncf_common.py](official/recommendation/ncf_common.py)
- [official/recommendation/ncf_input_pipeline.py](official/recommendation/ncf_input_pipeline.py)
- [official/recommendation/ncf_keras_main.py](official/recommendation/ncf_keras_main.py)
- [official/recommendation/ncf_test.py](official/recommendation/ncf_test.py)
- [official/recommendation/neumf_model.py](official/recommendation/neumf_model.py)
- [official/recommendation/popen_helper.py](official/recommendation/popen_helper.py)
- [official/recommendation/run.sh](official/recommendation/run.sh)
- [official/recommendation/stat_utils.py](official/recommendation/stat_utils.py)
- [official/utils/flags/_base.py](official/utils/flags/_base.py)
- [official/utils/flags/_performance.py](official/utils/flags/_performance.py)
- [official/utils/flags/core.py](official/utils/flags/core.py)
- [official/utils/flags/flags_test.py](official/utils/flags/flags_test.py)
- [official/utils/testing/integration.py](official/utils/testing/integration.py)

</details>



The recommendation systems in TensorFlow Model Garden implement two primary approaches: collaborative filtering through Neural Collaborative Filtering (NCF) and ranking models for large-scale click-through rate prediction. These implementations support production-scale training on MovieLens and Criteo datasets with distributed training on TPUs and GPUs.

For detailed NCF implementation, see [Neural Collaborative Filtering](#5.1). For ranking models, see [Ranking Models](#5.2). For the underlying training infrastructure, see [Core Training Framework](#2).

## System Organization

The recommendation systems are organized into two main subsystems based on the problem type:

```mermaid
graph TB
    RecommendationSystems["official/recommendation/"]
    
    subgraph NCFSystem["NCF System<br/>(Collaborative Filtering)"]
        NCFMain["ncf_keras_main.py<br/>Training Entry Point"]
        NCFModel["neumf_model.py<br/>NeuMF Architecture"]
        NCFData["Data Pipeline<br/>MovieLens Support"]
    end
    
    subgraph RankingSystem["Ranking Models<br/>(CTR Prediction)"]
        RankingNote["DLRM, DCN v2<br/>(Separate Implementation)"]
    end
    
    subgraph SharedInfra["Shared Infrastructure"]
        DataPreprocessing["data_preprocessing.py<br/>Dataset Processing"]
        DataPipeline["data_pipeline.py<br/>Async Data Constructor"]
        Constants["constants.py<br/>Configuration Values"]
        Common["ncf_common.py<br/>Common Utilities"]
    end
    
    RecommendationSystems --> NCFSystem
    RecommendationSystems --> RankingSystem
    RecommendationSystems --> SharedInfra
    
    NCFSystem --> SharedInfra
```

**Recommendation System Organization**

The codebase distinguishes between:
- **NCF System**: User-item collaborative filtering with implicit feedback (importance: 242.56)
- **Ranking Models**: Large-scale CTR prediction with explicit features (importance: 113.92)
- **Shared Infrastructure**: Common data processing and utilities used by both systems

Sources: [official/recommendation/ncf_keras_main.py:1-19](), [official/recommendation/data_pipeline.py:1-56](), [official/recommendation/constants.py:1-80]()

## NCF Collaborative Filtering System

The NCF system implements Neural Collaborative Filtering for implicit feedback recommendation using the MovieLens dataset. The implementation combines Generalized Matrix Factorization (GMF) with Multi-Layer Perceptrons (MLP) in the NeuMF model.

### Code Organization

```mermaid
graph LR
    subgraph TrainingEntry["Training Entry Points"]
        NCFKerasMain["ncf_keras_main.py<br/>run_ncf()"]
        KerasUseCtl["--keras_use_ctl flag"]
    end
    
    subgraph ModelDef["Model Definition"]
        NeuMFModel["neumf_model.py<br/>construct_model()"]
        GMFComponent["GMF: Element-wise Product"]
        MLPComponent["MLP: Deep Network"]
    end
    
    subgraph DataFlow["Data Pipeline"]
        NCFInput["ncf_input_pipeline.py<br/>create_ncf_input_data()"]
        ProducerMode["Data Producer Mode"]
        TFRecordMode["TF Record Mode"]
    end
    
    NCFKerasMain --> NeuMFModel
    NCFKerasMain --> NCFInput
    NCFInput --> ProducerMode
    NCFInput --> TFRecordMode
    NeuMFModel --> GMFComponent
    NeuMFModel --> MLPComponent
    KerasUseCtl --> NCFKerasMain
```

**NCF System Code Structure**

Key entry points and components:
- `ncf_keras_main.run_ncf()`: Main training function coordinating model, data, and training loop
- `neumf_model.construct_model()`: Builds the NeuMF architecture combining GMF and MLP
- `ncf_input_pipeline.create_ncf_input_data()`: Creates training and evaluation datasets
- `--keras_use_ctl` flag: Switches between standard Keras training and custom training loop

Sources: [official/recommendation/ncf_keras_main.py:207-346](), [official/recommendation/neumf_model.py:138-242](), [official/recommendation/ncf_input_pipeline.py:114-184]()

### Training Modes

The NCF system supports two training approaches:

| Mode | Implementation | Use Case |
|------|---------------|----------|
| Standard Keras | `model.fit()` with custom layers | GPU training, standard workflow |
| Custom Training Loop | `run_ncf_custom_training()` | TPU training, advanced optimization |

The custom training loop is required for TPU training and provides explicit control over gradient computation, loss scaling, and metric calculation.

Sources: [official/recommendation/ncf_keras_main.py:291-346](), [official/recommendation/ncf_keras_main.py:349-518]()

### Model Architecture

The NeuMF model in `neumf_model.py` combines two approaches for learning user-item interactions:

```mermaid
graph TD
    UserInput["User IDs"]
    ItemInput["Item IDs"]
    
    SharedEmbedding["Combined Embedding<br/>Embedding Layer"]
    
    subgraph GMFPath["GMF Path"]
        GMFUserLatent["mf_slice_fn<br/>User MF Embedding"]
        GMFItemLatent["mf_slice_fn<br/>Item MF Embedding"]
        ElementWise["Element-wise Multiply"]
    end
    
    subgraph MLPPath["MLP Path"]
        MLPUserLatent["mlp_slice_fn<br/>User MLP Embedding"]
        MLPItemLatent["mlp_slice_fn<br/>Item MLP Embedding"]
        MLPConcat["Concatenate"]
        DenseLayers["Dense Layers<br/>ReLU Activation"]
    end
    
    FusionLayer["Concatenate<br/>GMF + MLP"]
    PredictionLayer["Dense(1)<br/>Rating Prediction"]
    
    UserInput --> SharedEmbedding
    ItemInput --> SharedEmbedding
    SharedEmbedding --> GMFUserLatent
    SharedEmbedding --> GMFItemLatent
    SharedEmbedding --> MLPUserLatent
    SharedEmbedding --> MLPItemLatent
    
    GMFUserLatent --> ElementWise
    GMFItemLatent --> ElementWise
    MLPUserLatent --> MLPConcat
    MLPItemLatent --> MLPConcat
    MLPConcat --> DenseLayers
    
    ElementWise --> FusionLayer
    DenseLayers --> FusionLayer
    FusionLayer --> PredictionLayer
```

**NeuMF Architecture: GMF and MLP Fusion**

The architecture implements:
- **Shared Embedding Table**: Single embedding per user/item sliced into GMF and MLP portions for efficiency
- **GMF Component**: Linear interaction through element-wise product of latent factors
- **MLP Component**: Non-linear interaction through deep neural network with configurable layers
- **Fusion Layer**: Concatenation of GMF and MLP representations before final prediction

Sources: [official/recommendation/neumf_model.py:138-242](), [official/recommendation/neumf_model.py:168-227]()

### Evaluation Metrics

NCF uses specialized ranking metrics for implicit feedback evaluation:

```mermaid
graph LR
    subgraph EvalProtocol["Evaluation Protocol"]
        TestItem["1 Positive Item<br/>(User's held-out item)"]
        NegItems["999 Negative Items<br/>(Random sampling)"]
        RankList["Ranked List<br/>1000 items total"]
    end
    
    subgraph MetricCalc["Metric Calculation"]
        TopK["Top-K = 10"]
        HitRate["Hit Rate<br/>Item in top-10?"]
        NDCG["NDCG<br/>Position-weighted score"]
    end
    
    subgraph Implementation["Implementation"]
        ComputeMetrics["compute_top_k_and_ndcg()"]
        DupHandling["Duplicate Masking<br/>match_mlperf flag"]
        MetricWeights["metric_weights<br/>Exclude padding"]
    end
    
    TestItem --> RankList
    NegItems --> RankList
    RankList --> TopK
    TopK --> HitRate
    TopK --> NDCG
    
    HitRate --> ComputeMetrics
    NDCG --> ComputeMetrics
    ComputeMetrics --> DupHandling
    ComputeMetrics --> MetricWeights
```

**NCF Evaluation Metrics Pipeline**

The evaluation follows the standard NCF protocol:
- **Test Set Construction**: Each user has 1 positive item and 999 negative items
- **Hit Rate (HR)**: Binary metric indicating if positive item appears in top-K (K=10)
- **NDCG**: Normalized Discounted Cumulative Gain accounting for position in ranking
- **Duplicate Handling**: `match_mlperf` flag enables MLPerf-compliant duplicate masking

Sources: [official/recommendation/neumf_model.py:275-386](), [official/recommendation/neumf_model.py:389-443](), [official/recommendation/constants.py:44-57]()

## Ranking Models System

The ranking models system implements large-scale CTR (click-through rate) prediction models for recommendation scenarios. This includes implementations of DLRM (Deep Learning Recommendation Model) and DCN v2 (Deep & Cross Network v2), though detailed implementation files are not shown in the current file listing.

### Ranking vs. Collaborative Filtering

The two recommendation approaches serve different use cases:

| Aspect | NCF (Collaborative Filtering) | Ranking Models (CTR Prediction) |
|--------|------------------------------|--------------------------------|
| **Input** | User-item pairs (implicit feedback) | Dense/sparse feature vectors |
| **Output** | Rating prediction | Click probability |
| **Dataset** | MovieLens (user-item interactions) | Criteo (ads with features) |
| **Model Size** | Moderate embeddings | Large-scale embedding tables |
| **Training** | Negative sampling required | Direct binary classification |
| **Hardware** | GPU/TPU with standard pipeline | TPU with embedding specialization |

### Ranking Model Components

While detailed files are not provided, ranking models typically include:

- **DLRM Architecture**: Explicit feature interactions through cross products
- **DCN v2 Architecture**: Cross networks for automatic feature crossing
- **TPU Embedding Layers**: Specialized hardware support for large embedding tables
- **Criteo Preprocessing**: Apache Beam pipelines for vocabulary generation and data sharding
- **Distribution Strategy**: Multi-host training with parameter server or all-reduce

For detailed ranking model implementation, see [Ranking Models](#5.2).

## Shared Data Infrastructure

The recommendation systems share common data processing infrastructure across both NCF and ranking models.

### Data Preprocessing Pipeline

The `data_preprocessing.py` module provides the foundation for dataset processing:

```mermaid
graph TD
    RawData["Raw Dataset<br/>CSV/Text Files"]
    
    subgraph Preprocessing["data_preprocessing.py"]
        ReadDF["read_dataframe()<br/>Load and filter data"]
        FilterUsers["User Filtering<br/>MIN_NUM_RATINGS = 20"]
        ZeroIndex["ID Remapping<br/>user_map, item_map"]
        SortData["Temporal Sorting<br/>User + Timestamp"]
    end
    
    subgraph Caching["Caching Layer"]
        CachePath["RAW_CACHE_FILE"]
        FilterIndexSort["_filter_index_sort()<br/>Pickle serialization"]
        CacheValidation["Cache Validation<br/>Key checks"]
    end
    
    subgraph Output["Processed Data"]
        TrainUsers["TRAIN_USER_KEY<br/>Training users"]
        TrainItems["TRAIN_ITEM_KEY<br/>Training items"]
        EvalUsers["EVAL_USER_KEY<br/>Evaluation users"]
        EvalItems["EVAL_ITEM_KEY<br/>Evaluation items"]
    end
    
    RawData --> ReadDF
    ReadDF --> FilterUsers
    FilterUsers --> ZeroIndex
    ZeroIndex --> SortData
    SortData --> FilterIndexSort
    FilterIndexSort --> CachePath
    FilterIndexSort --> TrainUsers
    FilterIndexSort --> TrainItems
    FilterIndexSort --> EvalUsers
    FilterIndexSort --> EvalItems
```

**Data Preprocessing Architecture**

Key preprocessing steps:
1. **`read_dataframe()`**: Loads raw CSV and filters users with insufficient interactions (< 20 ratings)
2. **ID Remapping**: Creates zero-indexed mappings stored in `USER_MAP` and `ITEM_MAP` constants
3. **Temporal Sorting**: Sorts by user and timestamp to enable proper train/test splitting
4. **Caching**: Serializes processed data to `RAW_CACHE_FILE` with validation checks

Sources: [official/recommendation/data_preprocessing.py:43-115](), [official/recommendation/data_preprocessing.py:118-199](), [official/recommendation/constants.py:27-38]()

### Asynchronous Data Construction

The `data_pipeline.py` implements producer-consumer pattern for efficient data generation:

```mermaid
graph TB
    subgraph ThreadingModel["Threading Model"]
        MainThread["Main Thread<br/>Training Loop"]
        ProducerThread["BaseDataConstructor<br/>Producer Thread"]
        DataQueue["Queue/File Stream<br/>Data Buffer"]
    end
    
    subgraph DatasetManager["DatasetManager"]
        StreamMode["stream_files=True<br/>TFRecord Files"]
        MemoryMode["stream_files=False<br/>In-memory Queue"]
        Serialize["serialize()<br/>TFRecord creation"]
        Deserialize["deserialize()<br/>Batch reconstruction"]
    end
    
    subgraph BatchConstruction["Batch Construction"]
        TrainBatch["_get_training_batch()<br/>Positive + Negatives"]
        EvalBatch["_get_eval_batch()<br/>1 + 999 items"]
        NegativeSampling["lookup_negative_items()<br/>Random sampling"]
        PaddingMasking["Padding and Masking<br/>VALID_POINT_MASK"]
    end
    
    ProducerThread --> TrainBatch
    ProducerThread --> EvalBatch
    TrainBatch --> NegativeSampling
    TrainBatch --> PaddingMasking
    EvalBatch --> PaddingMasking
    
    TrainBatch --> DataQueue
    EvalBatch --> DataQueue
    DataQueue --> MainThread
    
    DataQueue --> StreamMode
    DataQueue --> MemoryMode
    StreamMode --> Serialize
    MemoryMode --> Deserialize
```

**Asynchronous Data Pipeline Threading Model**

The data pipeline implements several key patterns:

- **`BaseDataConstructor`**: Thread subclass that runs data generation asynchronously
- **`DatasetManager`**: Handles storage (memory queue vs. TFRecord files) and serialization
- **Streaming Modes**:
  - `stream_files=False`: In-memory queue for GPU training
  - `stream_files=True`: TFRecord files for TPU training with `StreamingFilesDataset`
- **Batch Construction**: `_get_training_batch()` and `_get_eval_batch()` create batches with proper negative sampling and masking

Sources: [official/recommendation/data_pipeline.py:58-357](), [official/recommendation/data_pipeline.py:360-514](), [official/recommendation/data_pipeline.py:526-606]()

### Data Format Constants

The `constants.py` module defines data format specifications used across the recommendation systems:

| Constant | Value | Purpose |
|----------|-------|---------|
| `USER_DTYPE` | `np.int32` | Data type for user IDs |
| `ITEM_DTYPE` | `np.int32` | Data type for item IDs |
| `MIN_NUM_RATINGS` | `20` | Minimum ratings per user for filtering |
| `NUM_EVAL_NEGATIVES` | `999` | Negative samples in evaluation |
| `TOP_K` | `10` | Ranking cutoff for metrics |
| `TRAIN_USER_KEY` | `"train_user_id"` | Key for training user data |
| `TRAIN_ITEM_KEY` | `"train_item_id"` | Key for training item data |
| `VALID_POINT_MASK` | `"valid_point_mask"` | Key for batch padding mask |
| `DUPLICATE_MASK` | `"duplicate_mask"` | Key for duplicate item mask |

Sources: [official/recommendation/constants.py:23-62]()

## Configuration and Flag System

The recommendation systems use a comprehensive flag system for configuration, defined in `ncf_common.py`:

```mermaid
graph LR
    subgraph FlagDefinition["Flag Definition"]
        DefineNCFFlags["define_ncf_flags()"]
        BaseFlags["Base Flags<br/>--model_dir, --data_dir"]
        PerformanceFlags["Performance Flags<br/>--dtype, --enable_xla"]
        DeviceFlags["Device Flags<br/>--num_gpus, --tpu"]
    end
    
    subgraph ModelConfig["Model Configuration"]
        NumFactors["--num_factors<br/>Embedding size (default: 8)"]
        Layers["--layers<br/>[64,32,16,8]"]
        LearningRate["--learning_rate<br/>Adam LR (default: 0.001)"]
        NumNeg["--num_neg<br/>Negatives per positive (4)"]
    end
    
    subgraph TrainingConfig["Training Configuration"]
        BatchSize["--batch_size<br/>Global batch size"]
        TrainEpochs["--train_epochs<br/>Number of epochs"]
        EarlyStopping["--early_stopping<br/>--hr_threshold"]
        KerasUseCtl["--keras_use_ctl<br/>Custom training loop"]
    end
    
    subgraph DataConfig["Data Configuration"]
        ConstructorType["--constructor_type<br/>bisection/materialized"]
        DatasetPath["--train_dataset_path<br/>--eval_dataset_path"]
        MLPerf["--ml_perf<br/>MLPerf compliance"]
    end
    
    DefineNCFFlags --> BaseFlags
    DefineNCFFlags --> PerformanceFlags
    DefineNCFFlags --> DeviceFlags
    DefineNCFFlags --> ModelConfig
    DefineNCFFlags --> TrainingConfig
    DefineNCFFlags --> DataConfig
```

**NCF Configuration Flag System**

Key flag categories:
- **Model Flags**: Architecture hyperparameters (embedding sizes, layer dimensions, regularization)
- **Training Flags**: Training control (batch sizes, epochs, early stopping criteria)
- **Data Flags**: Data pipeline configuration (constructor type, dataset paths, MLPerf mode)
- **Device Flags**: Hardware configuration (GPU/TPU selection, distribution strategy)

Sources: [official/recommendation/ncf_common.py:147-340](), [official/recommendation/ncf_common.py:66-102]()

## Training Infrastructure

### Custom Training Loop

The framework provides both standard Keras training and custom training loops for advanced use cases:

```mermaid
graph LR
    subgraph "Training Modes"
        KerasStandard["model.fit()<br/>Standard Training"]
        CustomLoop["run_ncf_custom_training()<br/>Custom Loop"]
    end
    
    subgraph "Custom Loop Components"
        TrainStep["train_step()<br/>Per-batch Training"]
        EvalStep["eval_step()<br/>Per-batch Evaluation"]
        GradientTape["tf.GradientTape"]
        LossComputation["Loss Computation"]
        MetricComputation["HR/NDCG Metrics"]
    end
    
    subgraph "Mixed Precision"
        LossScaling["Loss Scaling"]
        GradientScaling["Gradient Scaling"]
        SparseGrads["sparse_to_dense_grads()"]
    end
    
    CustomLoop --> TrainStep
    CustomLoop --> EvalStep
    TrainStep --> GradientTape
    TrainStep --> LossComputation
    EvalStep --> MetricComputation
    
    TrainStep --> LossScaling
    LossScaling --> GradientScaling
    GradientScaling --> SparseGrads
```

**Training Infrastructure Components**

The custom training loop provides several advantages:
- **Mixed Precision**: Full support for FP16 training with loss scaling
- **Sparse Gradients**: Conversion from sparse to dense gradients for better performance
- **Custom Metrics**: Specialized Hit Rate (HR) and NDCG metric computation
- **Distributed Training**: Support for multi-GPU and TPU training strategies

Sources: [official/recommendation/ncf_keras_main.py:349-518](), [official/recommendation/neumf_model.py:49-71]()

### Evaluation Metrics

The framework implements specialized recommendation metrics:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Hit Rate (HR) | Proportion of test items in top-K recommendations | `compute_top_k_and_ndcg()` |
| NDCG | Normalized Discounted Cumulative Gain | Position-weighted accuracy score |
| Duplicate Handling | MLPerf-compliant duplicate masking | `match_mlperf` parameter |

The evaluation protocol ranks the test item among 999 randomly sampled negative items, computing metrics on the top-10 ranked list.

Sources: [official/recommendation/neumf_model.py:275-443](), [official/recommendation/neumf_model.py:389-443]()

### Distribution Strategy Support

The system supports multiple distribution strategies for scalable training:

- **MirroredStrategy**: Multi-GPU training on single machine
- **TPUStrategy**: Training on Cloud TPUs with specialized data pipeline
- **ParameterServerStrategy**: Multi-worker distributed training
- **Custom Training Loop**: Required for TPU training with specialized optimizations

Sources: [official/recommendation/ncf_common.py:105-144](), [official/recommendation/ncf_keras_main.py:221-232]()

---

# Page: Neural Collaborative Filtering (NCF)

# Neural Collaborative Filtering (NCF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/recommendation/constants.py](official/recommendation/constants.py)
- [official/recommendation/data_pipeline.py](official/recommendation/data_pipeline.py)
- [official/recommendation/data_preprocessing.py](official/recommendation/data_preprocessing.py)
- [official/recommendation/data_test.py](official/recommendation/data_test.py)
- [official/recommendation/ncf_common.py](official/recommendation/ncf_common.py)
- [official/recommendation/ncf_input_pipeline.py](official/recommendation/ncf_input_pipeline.py)
- [official/recommendation/ncf_keras_main.py](official/recommendation/ncf_keras_main.py)
- [official/recommendation/ncf_test.py](official/recommendation/ncf_test.py)
- [official/recommendation/neumf_model.py](official/recommendation/neumf_model.py)
- [official/recommendation/popen_helper.py](official/recommendation/popen_helper.py)
- [official/recommendation/run.sh](official/recommendation/run.sh)
- [official/recommendation/stat_utils.py](official/recommendation/stat_utils.py)
- [official/utils/flags/_base.py](official/utils/flags/_base.py)
- [official/utils/flags/_performance.py](official/utils/flags/_performance.py)
- [official/utils/flags/core.py](official/utils/flags/core.py)
- [official/utils/flags/flags_test.py](official/utils/flags/flags_test.py)
- [official/utils/testing/integration.py](official/utils/testing/integration.py)

</details>



The Neural Collaborative Filtering (NCF) system implements the NeuMF (Neural Matrix Factorization) model for collaborative filtering recommendation. The implementation combines Generalized Matrix Factorization (GMF) and Multi-Layer Perceptron (MLP) components under a unified neural framework. The system supports custom training loops with TPU/GPU distribution strategies, sophisticated negative sampling strategies (materialized and bisection), and evaluation using Hit Rate (HR) and Normalized Discounted Cumulative Gain (NDCG) metrics.

The primary entry point is `ncf_keras_main.py` which implements both standard Keras training (`keras_model.fit`) and custom training loops (`run_ncf_custom_training`) for distributed environments.

**Sources:** [official/recommendation/ncf_keras_main.py:15-19](), [official/recommendation/neumf_model.py:15-31]()

## Overview

The NCF framework consists of four main components:

1. **NeuMF Model Architecture**: Dual-path neural network combining GMF (element-wise product) and MLP (concatenation + dense layers) for user-item interaction modeling
2. **Data Pipeline**: `BaseDataConstructor` subclasses implementing negative sampling strategies with `DatasetManager` for TFRecord serialization or queue-based delivery
3. **Training Framework**: Custom training loop in `run_ncf_custom_training` with distribution strategy support, or standard Keras training via `keras_model.fit`
4. **Evaluation System**: Top-10 ranking evaluation with HR and NDCG metrics using `compute_top_k_and_ndcg`

The system is designed for the MovieLens dataset but can be extended to other user-item interaction datasets.

**Sources:** [official/recommendation/ncf_keras_main.py:1-560](), [official/recommendation/neumf_model.py:1-444](), [official/recommendation/data_pipeline.py:1-800]()

## NeuMF Model Architecture

### Model Structure and Components

The NeuMF model is constructed by the `construct_model` function which creates a dual-path architecture. The model uses a unified embedding table for efficiency, with embeddings sliced using `mf_slice_fn` and `mlp_slice_fn` Lambda layers to separate GMF and MLP portions.

```mermaid
graph TB
    UserInput["user_input<br/>tf_keras.layers.Input"]
    ItemInput["item_input<br/>tf_keras.layers.Input"]
    
    UserEmbed["embedding_user<br/>Embedding(num_users, mf_dim + mlp_dim/2)"]
    ItemEmbed["embedding_item<br/>Embedding(num_items, mf_dim + mlp_dim/2)"]
    
    MFUserSlice["Lambda(mf_slice_fn)<br/>[:, :mf_dim]"]
    MFItemSlice["Lambda(mf_slice_fn)<br/>[:, :mf_dim]"]
    
    MLPUserSlice["Lambda(mlp_slice_fn)<br/>[:, mf_dim:]"]
    MLPItemSlice["Lambda(mlp_slice_fn)<br/>[:, mf_dim:]"]
    
    MFMultiply["multiply<br/>GMF: element-wise product"]
    MLPConcat["concatenate<br/>MLP input"]
    
    MLPDense["Dense layers<br/>with ReLU activation<br/>and L2 regularization"]
    
    FinalConcat["concatenate<br/>[mf_vector, mlp_vector]"]
    OutputDense["Dense(1, activation=None)<br/>logits output"]
    
    UserInput --> UserEmbed
    ItemInput --> ItemEmbed
    
    UserEmbed --> MFUserSlice
    UserEmbed --> MLPUserSlice
    ItemEmbed --> MFItemSlice
    ItemEmbed --> MLPItemSlice
    
    MFUserSlice --> MFMultiply
    MFItemSlice --> MFMultiply
    
    MLPUserSlice --> MLPConcat
    MLPItemSlice --> MLPConcat
    MLPConcat --> MLPDense
    
    MFMultiply --> FinalConcat
    MLPDense --> FinalConcat
    FinalConcat --> OutputDense
```

**NeuMF Model Architecture with Code Entity Names**

The embedding dimension for each user/item is `mf_dim + model_layers[0] // 2`, where the first `mf_dim` elements are used for GMF and the remaining elements for MLP.

**Sources:** [official/recommendation/neumf_model.py:138-242]()

### Embedding Strategy

The model uses a unified embedding approach to optimize memory and computation:

| Component | Implementation | Dimensions |
|-----------|---------------|------------|
| **User Embedding** | `tf_keras.layers.Embedding(num_users, mf_dim + model_layers[0]//2)` | Combined GMF + MLP embeddings |
| **Item Embedding** | `tf_keras.layers.Embedding(num_items, mf_dim + model_layers[0]//2)` | Combined GMF + MLP embeddings |
| **GMF Slice** | `mf_slice_fn`: `x[:, :mf_dim]` | First `mf_dim` dimensions |
| **MLP Slice** | `mlp_slice_fn`: `x[:, mf_dim:]` | Remaining dimensions |

This approach stores MF and MLP embeddings in the same table and slices as needed, which is more efficient than maintaining separate embedding tables.

**Sources:** [official/recommendation/neumf_model.py:168-210]()

### GMF and MLP Paths

**GMF (Generalized Matrix Factorization) Path:**
- Extracts user and item latent vectors via `mf_slice_fn`
- Applies element-wise multiplication: `tf_keras.layers.multiply([mf_user_latent, mf_item_latent])`
- Captures linear user-item interactions through the product operation

**MLP (Multi-Layer Perceptron) Path:**
- Extracts user and item latent vectors via `mlp_slice_fn`
- Concatenates vectors: `tf_keras.layers.concatenate([mlp_user_latent, mlp_item_latent])`
- Processes through dense layers with ReLU activation and L2 regularization controlled by `mlp_reg_layers`
- Captures non-linear user-item interactions

**Fusion Layer:**
The final prediction layer concatenates GMF and MLP outputs and applies a final dense layer:
```
predict_vector = concatenate([mf_vector, mlp_vector])
logits = Dense(1, activation=None, kernel_initializer="lecun_uniform")(predict_vector)
```

**Sources:** [official/recommendation/neumf_model.py:196-236]()

### Model Construction Function

The `construct_model(user_input, item_input, params)` function in `neumf_model.py` builds the complete model graph:

1. Validates that `model_layers[0]` is even (required for splitting MLP dimensions)
2. Creates unified embedding layers with `glorot_uniform` initialization
3. Defines Lambda layers for slicing embeddings
4. Constructs GMF path with element-wise multiplication
5. Constructs MLP path with concatenation and dense layers
6. Fuses both paths and adds final output layer
7. Returns a `tf_keras.Model` with inputs `[user_input, item_input]` and output `logits`

The function also prints `model.summary()` for debugging.

**Sources:** [official/recommendation/neumf_model.py:138-242]()

### Keras Model Integration

The `_get_keras_model(params)` function in `ncf_keras_main.py` wraps the base NeuMF model with additional layers for training:

1. **Input Layers**: Creates input tensors for `user_input`, `item_input`, `valid_pt_mask_input`, `dup_mask_input`, and `label_input`
2. **Base Model**: Calls `construct_model(user_input, item_input, params)` to build the NeuMF architecture
3. **Softmax Conversion**: Adds a zero column to logits to convert to softmax format: `concatenate([zeros, logits], axis=-1)`
4. **Custom Layers** (when not using custom training loop):
   - `MetricLayer`: Computes HR metrics during evaluation
   - `LossLayer`: Computes sparse categorical cross-entropy loss
5. **Final Model**: Returns a `tf_keras.Model` with all inputs and the softmax logits output

This wrapper integrates the base NeuMF model with NCF-specific training and evaluation infrastructure.

**Sources:** [official/recommendation/ncf_keras_main.py:156-204]()

## Data Pipeline and Negative Sampling

### Pipeline Architecture

The data pipeline orchestrates data flow from raw CSV files to training-ready `tf.data.Dataset` objects:

```mermaid
graph TB
    RawCSV["ratings.csv<br/>MovieLens dataset"]
    
    FilterSort["_filter_index_sort<br/>Filter users with <20 ratings<br/>Create user_map, item_map<br/>Sort by user, timestamp"]
    
    InstantiatePipeline["instantiate_pipeline<br/>Create BaseDataConstructor"]
    
    MaterializedConstructor["MaterializedDataConstructor<br/>Pre-compute negative candidates"]
    BisectionConstructor["BisectionDataConstructor<br/>On-demand sampling"]
    
    TrainDataset["_train_dataset<br/>DatasetManager(is_training=True)"]
    EvalDataset["_eval_dataset<br/>DatasetManager(is_training=False)"]
    
    GetTrainingBatch["_get_training_batch<br/>Sample negatives<br/>Pad to batch_size"]
    GetEvalBatch["_get_eval_batch<br/>999 negatives + 1 positive"]
    
    TFRecordShards["TFRecord shards<br/>NUM_FILE_SHARDS=16"]
    Queue["Queue/Generator<br/>In-memory batches"]
    
    FinalDataset["tf.data.Dataset<br/>from TFRecords or generator"]
    
    RawCSV --> FilterSort
    FilterSort --> InstantiatePipeline
    
    InstantiatePipeline --> MaterializedConstructor
    InstantiatePipeline --> BisectionConstructor
    
    MaterializedConstructor --> GetTrainingBatch
    BisectionConstructor --> GetTrainingBatch
    
    MaterializedConstructor --> GetEvalBatch
    BisectionConstructor --> GetEvalBatch
    
    GetTrainingBatch --> TrainDataset
    GetEvalBatch --> EvalDataset
    
    TrainDataset --> TFRecordShards
    TrainDataset --> Queue
    EvalDataset --> TFRecordShards
    EvalDataset --> Queue
    
    TFRecordShards --> FinalDataset
    Queue --> FinalDataset
```

**Data Pipeline Architecture with Code Entities**

The pipeline is initialized by `instantiate_pipeline` in `data_preprocessing.py` which creates a `BaseDataConstructor` subclass instance running as a background thread.

**Sources:** [official/recommendation/data_preprocessing.py:202-266](), [official/recommendation/data_pipeline.py:360-607]()

### Data Preprocessing

The `read_dataframe` function implements the core preprocessing pipeline:

1. **Filtering**: Remove users with fewer than `MIN_NUM_RATINGS` (20 ratings)
2. **Index Mapping**: Create `user_map` and `item_map` dictionaries mapping raw IDs to zero-based indices
3. **Data Type Casting**: Convert to `USER_DTYPE` (np.int32) and `ITEM_DTYPE` (np.int32)
4. **Sorting**: Sort by `TIMESTAMP_COLUMN` then by `USER_COLUMN` using `mergesort` for stable sorting
5. **Train/Eval Split**: Group by user and take last item for evaluation (`grouped.tail(1)`), remaining for training (`grouped.apply(lambda x: x.iloc[:-1])`)

The `_filter_index_sort` function adds caching using pickle files stored at `cache_path` with the key `RAW_CACHE_FILE`.

**Sources:** [official/recommendation/data_preprocessing.py:43-200]()


### Negative Sampling Strategies

The NCF framework implements two negative sampling strategies through `BaseDataConstructor` subclasses:

| Strategy | Implementation | Characteristics | Use Case |
|----------|---------------|----------------|----------|
| **Materialized** | `MaterializedDataConstructor` | Pre-computes negative item sets using `construct_lookup_variables`<br/>Faster per-epoch construction | Smaller datasets, sufficient memory |
| **Bisection** | `BisectionDataConstructor` | Samples negatives on-demand using bisection search<br/>Lower memory footprint | Large-scale datasets, memory-constrained |

Both strategies implement the abstract method `lookup_negative_items(negative_users)` which returns an array of sampled negative items for the given users.

**Training Negative Sampling:**
- Each positive user-item pair is augmented with `num_train_negatives` (default 4) negative items
- Negative items are sampled uniformly from items the user has not interacted with
- The `_get_training_batch` method coordinates sampling by calling `lookup_negative_items`

**Evaluation Negative Sampling:**
- Each user is evaluated with exactly `NUM_EVAL_NEGATIVES` (999) negative items plus 1 positive item
- Negatives are sampled uniformly from unobserved items
- The `_get_eval_batch` method constructs evaluation batches with proper duplicate masking

**Sources:** [official/recommendation/data_pipeline.py:360-647](), [official/recommendation/constants.py:45-48]()

### BaseDataConstructor Thread

The `BaseDataConstructor` class runs as a daemon thread to asynchronously generate training data:

```python
class BaseDataConstructor(threading.Thread):
    def __init__(self, maximum_number_epochs, num_users, num_items, 
                 train_pos_users, train_pos_items, train_batch_size, 
                 num_train_negatives, eval_pos_users, eval_pos_items, 
                 eval_batch_size, stream_files, ...):
        # Initialize training and evaluation dataset managers
        self._train_dataset = DatasetManager(True, stream_files, ...)
        self._eval_dataset = DatasetManager(False, stream_files, ...)
```

The thread's `_run` method:
1. Calls `construct_lookup_variables()` for strategy-specific initialization
2. Constructs one evaluation epoch via `_construct_eval_epoch()`
3. Constructs `maximum_number_epochs - 1` training epochs via `_construct_training_epoch()`
4. Uses `_shuffle_iterator` (backed by multiprocessing pool) to generate random orderings

Each epoch construction uses `_get_training_batch(i)` or `_get_eval_batch(i)` to create individual batches, which are passed to `DatasetManager.put(index, data)` for storage.

**Sources:** [official/recommendation/data_pipeline.py:360-607]()

## Training Framework

### Training Modes

The NCF system supports two training modes selected by the `keras_use_ctl` flag:

| Mode | Implementation | Distribution Support | Use Case |
|------|---------------|---------------------|----------|
| **Standard Keras** | `keras_model.fit()` | MirroredStrategy, MultiWorkerMirroredStrategy | Standard GPU training |
| **Custom Training Loop** | `run_ncf_custom_training()` | All strategies including TPUStrategy | TPU training, fine-grained control |

The custom training loop is **required** for TPU training and provides better control over the training process.

**Sources:** [official/recommendation/ncf_keras_main.py:207-347](), [official/recommendation/ncf_keras_main.py:349-519]()

### Custom Training Loop Architecture

```mermaid
graph TB
    RunNCF["run_ncf(_):<br/>Main entry point"]
    
    GetDistStrategy["distribute_utils.get_distribution_strategy<br/>TPUStrategy or MirroredStrategy"]
    
    GetKerasModel["_get_keras_model(params)<br/>Build NeuMF model"]
    
    CreateOptimizer["tf_keras.optimizers.Adam<br/>with LossScaleOptimizer for fp16"]
    
    RunCustomTraining["run_ncf_custom_training<br/>Custom training loop"]
    
    DistributeDataset["strategy.experimental_distribute_dataset<br/>Shard data across devices"]
    
    TrainStepFn["train_step(train_iterator)<br/>@tf.function decorated"]
    StepFn["step_fn(features)<br/>Per-replica computation"]
    
    GradientTape["tf.GradientTape<br/>Record forward pass"]
    ComputeLoss["loss_object(labels, softmax_logits)<br/>SparseCategoricalCrossentropy"]
    ComputeGrads["tape.gradient(loss, trainable_variables)"]
    SparseToDense["sparse_to_dense_grads<br/>Convert IndexedSlices to Tensor"]
    ApplyGrads["optimizer.apply_gradients(grads)"]
    
    StrategyRun["strategy.run(step_fn, args)"]
    StrategyReduce["strategy.reduce(ReduceOp.SUM, per_replica_losses)"]
    
    EvalStepFn["eval_step(eval_iterator)<br/>@tf.function decorated"]
    MetricFn["metric_fn(logits, dup_mask)<br/>Compute HR and NDCG"]
    
    RunNCF --> GetDistStrategy
    RunNCF --> GetKerasModel
    RunNCF --> CreateOptimizer
    RunNCF --> RunCustomTraining
    
    RunCustomTraining --> DistributeDataset
    RunCustomTraining --> TrainStepFn
    
    TrainStepFn --> StrategyRun
    StrategyRun --> StepFn
    
    StepFn --> GradientTape
    GradientTape --> ComputeLoss
    ComputeLoss --> ComputeGrads
    ComputeGrads --> SparseToDense
    SparseToDense --> ApplyGrads
    
    StrategyRun --> StrategyReduce
    
    RunCustomTraining --> EvalStepFn
    EvalStepFn --> MetricFn
```

**Custom Training Loop with Distribution Strategy**

The custom training loop uses `strategy.run()` to execute per-replica computations and `strategy.reduce()` to aggregate results across devices.

**Sources:** [official/recommendation/ncf_keras_main.py:349-519]()

### Training Step Implementation

The `run_ncf_custom_training` function implements the custom training loop:

```python
def run_ncf_custom_training(params, strategy, keras_model, optimizer, 
                            callbacks, train_input_dataset, eval_input_dataset,
                            num_train_steps, num_eval_steps, generate_input_online=True):
```

**Key components:**

1. **Loss Object**: `SparseCategoricalCrossentropy(reduction="sum", from_logits=True)`
2. **Train Step Function**:
   ```python
   @tf.function
   def train_step(train_iterator):
       def step_fn(features):
           with tf.GradientTape() as tape:
               softmax_logits = keras_model(features)
               loss = loss_object(labels, softmax_logits, sample_weight=valid_point_mask)
               loss *= (1.0 / batch_size)
               if FLAGS.dtype == "fp16":
                   loss = optimizer.get_scaled_loss(loss)
           grads = tape.gradient(loss, keras_model.trainable_variables)
           if FLAGS.dtype == "fp16":
               grads = optimizer.get_unscaled_gradients(grads)
           grads = sparse_to_dense_grads(list(zip(grads, keras_model.trainable_variables)))
           optimizer.apply_gradients(grads)
           return loss
       per_replica_losses = strategy.run(step_fn, args=(next(train_iterator),))
       return strategy.reduce(tf.distribute.ReduceOp.SUM, per_replica_losses, axis=None)
   ```

3. **Evaluation Step Function**:
   ```python
   @tf.function
   def eval_step(eval_iterator):
       def step_fn(features):
           softmax_logits = keras_model(features)
           in_top_k, metric_weights = metric_fn(softmax_logits, features[DUPLICATE_MASK], match_mlperf)
           hr_sum = tf.reduce_sum(in_top_k * metric_weights)
           hr_count = tf.reduce_sum(metric_weights)
           return hr_sum, hr_count
       # Aggregate across replicas
       return strategy.run(step_fn, args=(next(eval_iterator),))
   ```

4. **Training Loop**: Iterates over `train_epochs` and `num_train_steps`, calling `train_step` and `eval_step`

**Sources:** [official/recommendation/ncf_keras_main.py:383-519]()

### Mixed Precision Support

The system supports FP16 training through two mechanisms:

1. **Keras Mixed Precision API** (`fp16_implementation="keras"`):
   ```python
   if FLAGS.dtype == "fp16" and FLAGS.fp16_implementation == "keras":
       tf_keras.mixed_precision.set_global_policy("mixed_float16")
   optimizer = tf_keras.mixed_precision.LossScaleOptimizer(optimizer)
   ```

2. **Graph Rewrite** (`fp16_implementation="graph_rewrite"`):
   ```python
   if FLAGS.fp16_implementation == "graph_rewrite":
       optimizer = tf.compat.v1.train.experimental.enable_mixed_precision_graph_rewrite(
           optimizer, loss_scale=flags_core.get_loss_scale(FLAGS, default_for_fp16="dynamic"))
   ```

The custom training loop explicitly handles loss scaling when using FP16:
- Scale loss before backward pass: `loss = optimizer.get_scaled_loss(loss)`
- Unscale gradients before applying: `grads = optimizer.get_unscaled_gradients(grads)`

**Sources:** [official/recommendation/ncf_keras_main.py:218-290](), [official/recommendation/ncf_keras_main.py:398-403]()

### Gradient Processing

The `sparse_to_dense_grads` function converts sparse gradients (IndexedSlices) to dense tensors:

```python
def sparse_to_dense_grads(grads_and_vars):
    return [(tf.convert_to_tensor(g), v) for g, v in grads_and_vars]
```

This conversion improves performance for small embedding tables used in NCF, as applying dense gradients with AdamOptimizer is faster than applying sparse gradients.

**Sources:** [official/recommendation/neumf_model.py:49-71](), [official/recommendation/ncf_keras_main.py:405-407]()

### Distribution Strategy Support

The system supports multiple distribution strategies:

| Strategy | Configuration | Use Case |
|----------|--------------|----------|
| **TPUStrategy** | `--distribution_strategy=tpu --tpu=<tpu_name>` | Cloud TPU training |
| **MirroredStrategy** | `--distribution_strategy=mirrored --num_gpus=<N>` | Multi-GPU single-node |
| **OneDeviceStrategy** | `--distribution_strategy=one_device` | Single device |
| **Off** | `--distribution_strategy=off` | No distribution strategy |

The distribution strategy is obtained via `distribute_utils.get_distribution_strategy()` and wrapped using `distribute_utils.get_strategy_scope(strategy)` context manager.

**Sources:** [official/recommendation/ncf_keras_main.py:221-228](), [official/recommendation/ncf_keras_main.py:266-267]()

### Loss and Custom Keras Layers

When using standard Keras training (`keras_use_ctl=False`), the model includes custom layers:

**LossLayer:**
```python
class LossLayer(tf_keras.layers.Layer):
    def __init__(self, loss_normalization_factor):
        super(LossLayer, self).__init__(dtype="float32")  # Prevent fp16 overflow
        self.loss_normalization_factor = loss_normalization_factor
        self.loss = tf_keras.losses.SparseCategoricalCrossentropy(from_logits=True, reduction="sum")
    
    def call(self, inputs):
        logits, labels, valid_pt_mask_input = inputs
        loss = self.loss(y_true=labels, y_pred=logits, sample_weight=valid_pt_mask_input)
        loss = loss * (1.0 / self.loss_normalization_factor)
        self.add_loss(loss)
        return logits
```

The loss is normalized by `batch_size` and weighted by `valid_pt_mask` to handle padded examples.

**MetricLayer:**
```python
class MetricLayer(tf_keras.layers.Layer):
    def call(self, inputs, training=False):
        logits, dup_mask = inputs
        if not training:
            metric, metric_weights = metric_fn(logits, dup_mask, self.match_mlperf)
            hr_sum = tf.reduce_sum(metric * metric_weights)
            hr_count = tf.reduce_sum(metric_weights)
            self.add_metric(hr_sum, name="hr_sum", aggregation="mean")
            self.add_metric(hr_count, name="hr_count", aggregation="mean")
        return logits
```

During evaluation, this layer computes `hr_sum` and `hr_count` which are used to calculate the final Hit Rate: `HR = hr_sum / hr_count`.

**Sources:** [official/recommendation/ncf_keras_main.py:84-108](), [official/recommendation/ncf_keras_main.py:54-82]()

## Evaluation Metrics

### HR and NDCG Computation

The NCF system uses ranking-based evaluation metrics following the NCF paper protocol:

| Metric | Formula | Interpretation |
|--------|---------|---------------|
| **Hit Rate (HR@10)** | `1` if true item in top-10, else `0` | Binary relevance measure |
| **NDCG@10** | `log(2) / log(position + 2)` if in top-10, else `0` | Position-weighted relevance |

**Evaluation Protocol:**
1. For each user, rank 1 positive item (ground truth) against `NUM_EVAL_NEGATIVES` (999) negative items
2. Compute position of positive item in sorted predictions
3. Check if position < `TOP_K` (10) for HR
4. Apply log-based position discount for NDCG
5. Average metrics across all users

**Sources:** [official/recommendation/neumf_model.py:275-292](), [official/recommendation/constants.py:45-57]()

### Metric Computation Implementation

The `compute_top_k_and_ndcg` function implements the core metric logic:

```python
def compute_top_k_and_ndcg(logits, duplicate_mask, match_mlperf=False):
    # Reshape to (num_users, NUM_EVAL_NEGATIVES + 1)
    logits_by_user = tf.reshape(logits, (-1, NUM_EVAL_NEGATIVES + 1))
    duplicate_mask_by_user = tf.cast(tf.reshape(duplicate_mask, (-1, NUM_EVAL_NEGATIVES + 1)), 
                                     logits_by_user.dtype)
    
    if match_mlperf:
        # Mask duplicate items by setting their logits to dtype.min
        logits_by_user *= (1 - duplicate_mask_by_user)
        logits_by_user += duplicate_mask_by_user * logits_by_user.dtype.min
    
    # Sort predictions in descending order
    sort_indices = tf.argsort(logits_by_user, axis=1, direction="DESCENDING")
    
    # Find position of true item (index NUM_EVAL_NEGATIVES)
    one_hot_position = tf.cast(tf.equal(sort_indices, NUM_EVAL_NEGATIVES), tf.int32)
    position_vector = tf.reduce_sum(tf.multiply(one_hot_position, 
                                    tf.range(logits_by_user.shape[1])[tf.newaxis, :]), axis=1)
    
    # Compute HR and NDCG
    in_top_k = tf.cast(tf.less(position_vector, TOP_K), tf.float32)
    ndcg = tf.math.log(2.) / tf.math.log(tf.cast(position_vector, tf.float32) + 2)
    ndcg *= in_top_k
    
    # Compute metric weights (exclude padded rows)
    metric_weights = tf.not_equal(tf.reduce_sum(duplicate_mask_by_user, axis=1), NUM_EVAL_NEGATIVES)
    
    return in_top_k, ndcg, metric_weights, logits_by_user
```

**Key implementation details:**
- True positive item is always at index `NUM_EVAL_NEGATIVES` (last position in each user's items)
- `duplicate_mask` marks items that appear multiple times to handle sampling with replacement
- When `match_mlperf=True`, duplicate items are effectively removed by setting logits to minimum value
- `metric_weights` excludes padded users (where all items except first are duplicates)

**Sources:** [official/recommendation/neumf_model.py:389-444]()

### MLPerf Duplicate Handling

The `match_mlperf` flag enables MLPerf-compliant evaluation behavior:

**Without MLPerf mode** (`match_mlperf=False`):
- Duplicate items in evaluation negatives are treated as separate items
- If item appears N times, it contributes N entries to the ranking

**With MLPerf mode** (`match_mlperf=True`):
- Duplicate items are de-duplicated by masking all but one occurrence
- Logits for duplicate items are set to `dtype.min` to push them to bottom of ranking
- This matches the MLPerf reference implementation behavior

Example from docstring:
```
logits_by_user:  [[ 2,  3,  3],
                  [ 5,  4,  4]]
items_by_user:   [[10, 20, 20],
                  [30, 40, 40]]
top_k: 2

With match_mlperf=True:  HR = 2/2 = 1.0
With match_mlperf=False: HR = 1/2 = 0.5
```

**Sources:** [official/recommendation/neumf_model.py:293-339]()

### Evaluation Loss

The `compute_eval_loss_and_metrics_helper` function computes evaluation loss with proper weighting:

1. **Label Construction**: Create one-hot labels with positive at index `NUM_EVAL_NEGATIVES`
2. **Negative Scaling**: Scale negative examples by `num_training_neg / NUM_EVAL_NEGATIVES` to match training loss
3. **Example Weighting**: Apply `metric_weights` to exclude padded examples
4. **Loss Computation**: `SparseSoftmaxCrossEntropy` with scaled weights

This ensures evaluation loss is comparable to training loss despite different negative ratios (4:1 in training vs 999:1 in evaluation).

**Sources:** [official/recommendation/neumf_model.py:342-387]()

## Configuration System

### Flag Definitions

The `ncf_common.define_ncf_flags()` function defines comprehensive command-line flags:

**Model Architecture Flags:**
```python
flags.DEFINE_integer("num_factors", default=8, help="Embedding size of MF model")
flags.DEFINE_list("layers", default=["64", "32", "16", "8"], help="Sizes of hidden layers for MLP")
flags.DEFINE_float("mf_regularization", default=0., help="Regularization factor for MF embeddings")
flags.DEFINE_list("mlp_regularization", default=["0.", "0.", "0.", "0."], 
                 help="Regularization factor for each MLP layer")
```

**Training Flags:**
```python
flags.DEFINE_integer("batch_size", default=99000, help="Batch size for training and evaluation")
flags.DEFINE_integer("eval_batch_size", default=None, help="Batch size used for evaluation")
flags.DEFINE_float("learning_rate", default=0.001, help="The learning rate")
flags.DEFINE_integer("num_neg", default=4, help="Number of negative instances to pair with a positive")
flags.DEFINE_integer("train_epochs", default=2, help="Number of epochs used to train")
```

**Data Pipeline Flags:**
```python
flags.DEFINE_enum("constructor_type", default="bisection", enum_values=["bisection", "materialized"],
                 help="Strategy for generating false negatives")
flags.DEFINE_string("train_dataset_path", default=None, help="Path to training data")
flags.DEFINE_string("eval_dataset_path", default=None, help="Path to evaluation data")
flags.DEFINE_string("input_meta_data_path", default=None, help="Path to input meta data file")
```

**Optimizer Flags:**
```python
flags.DEFINE_float("beta1", default=0.9, help="beta1 hyperparameter for Adam optimizer")
flags.DEFINE_float("beta2", default=0.999, help="beta2 hyperparameter for Adam optimizer")
flags.DEFINE_float("epsilon", default=1e-8, help="epsilon hyperparameter for Adam optimizer")
```

**MLPerf and Control Flags:**
```python
flags.DEFINE_bool("ml_perf", default=False, help="Match MLPerf reference implementation behavior")
flags.DEFINE_bool("keras_use_ctl", default=False, help="Use custom training loop for Keras")
flags.DEFINE_bool("early_stopping", default=False, help="Stop training when reaching hr_threshold")
flags.DEFINE_float("hr_threshold", default=1.0, help="Stop training when HR >= this value")
```

**Sources:** [official/recommendation/ncf_common.py:147-340]()

### Parameter Dictionary

The `parse_flags` function converts command-line flags to a parameter dictionary:

```python
def parse_flags(flags_obj):
    return {
        "train_epochs": flags_obj.train_epochs,
        "batch_size": flags_obj.batch_size,
        "eval_batch_size": flags_obj.eval_batch_size or flags_obj.batch_size,
        "learning_rate": flags_obj.learning_rate,
        "mf_dim": flags_obj.num_factors,
        "model_layers": [int(layer) for layer in flags_obj.layers],
        "mf_regularization": flags_obj.mf_regularization,
        "mlp_reg_layers": [float(reg) for reg in flags_obj.mlp_regularization],
        "num_neg": flags_obj.num_neg,
        "beta1": flags_obj.beta1,
        "beta2": flags_obj.beta2,
        "epsilon": flags_obj.epsilon,
        "match_mlperf": flags_obj.ml_perf,
        "keras_use_ctl": flags_obj.keras_use_ctl,
        "hr_threshold": flags_obj.hr_threshold,
        "train_dataset_path": flags_obj.train_dataset_path,
        "eval_dataset_path": flags_obj.eval_dataset_path,
        "input_meta_data_path": flags_obj.input_meta_data_path,
        # ... distribution strategy parameters
    }
```

This dictionary is passed throughout the system to configure model construction, data pipeline, and training.

**Sources:** [official/recommendation/ncf_common.py:66-102]()

### Typical Usage Patterns

**Standard GPU Training:**
```bash
python ncf_keras_main.py \
  --data_dir=/tmp/movielens-data/ \
  --model_dir=/tmp/ncf/ \
  --dataset=ml-1m \
  --num_gpus=4 \
  --batch_size=99000 \
  --learning_rate=0.001 \
  --num_factors=8 \
  --layers=64,32,16,8 \
  --num_neg=4 \
  --train_epochs=10
```

**TPU Training with Custom Loop:**
```bash
python ncf_keras_main.py \
  --tpu=<tpu-name> \
  --distribution_strategy=tpu \
  --keras_use_ctl=True \
  --train_dataset_path=gs://bucket/train_data/ \
  --eval_dataset_path=gs://bucket/eval_data/ \
  --input_meta_data_path=gs://bucket/metadata.json
```

**MLPerf Benchmark:**
```bash
python ncf_keras_main.py \
  --ml_perf=True \
  --hr_threshold=0.635 \
  --early_stopping=True \
  --dataset=ml-20m
```

**Sources:** [official/recommendation/run.sh:1-102]()

## Input Pipeline Integration

### Dataset Creation

```mermaid
graph TB
    subgraph "Input Sources"
        TFRecordFiles["TFRecord files"]
        DataProducer["BaseDataConstructor"]
    end
    
    subgraph "Dataset Creation"
        CreateFromFiles["create_dataset_from_tf_record_files"]
        CreateFromProducer["create_dataset_from_data_producer"]
        DeserializeFn["DatasetManager.deserialize"]
    end
    
    subgraph "Preprocessing"
        PreprocessTrain["preprocess_train_input"]
        PreprocessEval["preprocess_eval_input"]
        AddFakeFields["Add DUPLICATE_MASK/VALID_POINT_MASK"]
    end
    
    subgraph "Final Datasets"
        TrainDataset["train_input_dataset"]
        EvalDataset["eval_input_dataset"]
    end
    
    TFRecordFiles --> CreateFromFiles
    DataProducer --> CreateFromProducer
    CreateFromFiles --> DeserializeFn
    
    CreateFromFiles --> PreprocessTrain
    CreateFromProducer --> PreprocessTrain
    CreateFromFiles --> PreprocessEval
    CreateFromProducer --> PreprocessEval
    
    PreprocessTrain --> AddFakeFields
    PreprocessEval --> AddFakeFields
    
    PreprocessTrain --> TrainDataset
    PreprocessEval --> EvalDataset
```

**Input Pipeline Integration**

The `create_ncf_input_data` function orchestrates dataset creation, ensuring proper batch size validation and field harmonization between training and evaluation data.

**Sources:** [official/recommendation/ncf_input_pipeline.py:114-184](), [official/recommendation/ncf_input_pipeline.py:61-111]()

### Batch Size Validation

The system enforces strict batch size constraints:

- Evaluation batch size must be divisible by `num_devices * (1 + NUM_EVAL_NEGATIVES)`
- Training batch size consistency across data producers and parameter specifications
- Special handling for TPU Pod configurations with rebatching

**Sources:** [official/recommendation/ncf_input_pipeline.py:139-149](), [official/recommendation/ncf_input_pipeline.py:160-168]()

---

# Page: Ranking Models

# Large-Scale Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/nightly_requirements.txt](official/nightly_requirements.txt)
- [official/pip_package/setup.py](official/pip_package/setup.py)
- [official/recommendation/ranking/README.md](official/recommendation/ranking/README.md)
- [official/recommendation/ranking/__init__.py](official/recommendation/ranking/__init__.py)
- [official/recommendation/ranking/common.py](official/recommendation/ranking/common.py)
- [official/recommendation/ranking/configs/config_test.py](official/recommendation/ranking/configs/config_test.py)
- [official/recommendation/ranking/configs/yaml/dcn_v2_criteo_tpu.yaml](official/recommendation/ranking/configs/yaml/dcn_v2_criteo_tpu.yaml)
- [official/recommendation/ranking/configs/yaml/dlrm_criteo_tpu.yaml](official/recommendation/ranking/configs/yaml/dlrm_criteo_tpu.yaml)
- [official/recommendation/ranking/preprocessing/README.md](official/recommendation/ranking/preprocessing/README.md)
- [official/recommendation/ranking/preprocessing/criteo_preprocess.py](official/recommendation/ranking/preprocessing/criteo_preprocess.py)
- [official/recommendation/ranking/preprocessing/setup.py](official/recommendation/ranking/preprocessing/setup.py)
- [official/recommendation/ranking/preprocessing/shard_rebalancer.py](official/recommendation/ranking/preprocessing/shard_rebalancer.py)
- [official/requirements.txt](official/requirements.txt)
- [official/utils/testing/scripts/presubmit.sh](official/utils/testing/scripts/presubmit.sh)

</details>



This document covers the large-scale data processing infrastructure for recommendation systems, specifically the Apache Beam-based preprocessing pipelines for the Criteo dataset and integration with DLRM and DCN v2 ranking models. The system handles terabyte-scale datasets and provides distributed preprocessing capabilities using Google Cloud Dataflow.

For information about the neural collaborative filtering models and recommendation-specific training infrastructure, see [Neural Collaborative Filtering](#5.1).

## Overview

The large-scale data processing system provides end-to-end preprocessing capabilities for recommendation datasets, with specific support for the Criteo Terabyte dataset. The system uses Apache Beam to enable distributed processing and can scale from local execution to large cloud-based deployments on Google Cloud Dataflow.

```mermaid
graph TB
    subgraph "Raw Data Sources"
        CriteoRaw["Criteo Terabyte Dataset<br/>~1TB click logs"]
        SyntheticData["Synthetic Data Generation"]
    end
    
    subgraph "Preprocessing Pipeline"
        ShardRebalancer["shard_rebalancer.py<br/>Data redistribution"]
        CriteoPreprocess["criteo_preprocess.py<br/>Feature transformation"]
        VocabGeneration["Vocabulary Generation<br/>compute_vocab_fn"]
        DataTransform["Data Transformation<br/>apply_vocab_fn"]
    end
    
    subgraph "Processing Infrastructure"
        BeamPipeline["Apache Beam Pipeline"]
        DataflowRunner["Google Cloud Dataflow"]
        DirectRunner["Local DirectRunner"]
    end
    
    subgraph "Output Data"
        ProcessedTrain["Training Dataset<br/>TSV format"]
        ProcessedEval["Evaluation Dataset<br/>TSV format"]
        VocabFiles["Vocabulary Files<br/>feature_*_vocab"]
    end
    
    CriteoRaw --> ShardRebalancer
    ShardRebalancer --> CriteoPreprocess
    CriteoPreprocess --> VocabGeneration
    VocabGeneration --> DataTransform
    
    BeamPipeline --> DataflowRunner
    BeamPipeline --> DirectRunner
    CriteoPreprocess --> BeamPipeline
    ShardRebalancer --> BeamPipeline
    
    DataTransform --> ProcessedTrain
    DataTransform --> ProcessedEval
    VocabGeneration --> VocabFiles
```

**Data Processing Pipeline Architecture**

The preprocessing system follows a multi-stage pipeline that transforms raw Criteo data into model-ready format through vocabulary generation, feature transformation, and data sharding.

Sources: [official/recommendation/ranking/preprocessing/README.md:1-123](), [official/recommendation/ranking/preprocessing/criteo_preprocess.py:1-311](), [official/recommendation/ranking/preprocessing/shard_rebalancer.py:1-116]()

## Criteo Dataset Processing

The system is designed primarily for processing the Criteo Terabyte dataset, which contains click-through rate prediction data with numerical and categorical features. The processing workflow involves multiple stages to handle the scale and complexity of the data.

### Data Organization

The raw Criteo dataset is organized into daily files that must be partitioned for training and evaluation:

| Directory | Content | Usage |
|-----------|---------|-------|
| `${STORAGE_BUCKET}/criteo_raw/train/` | `day_0.gz` to `day_22.gz` | Training data (23 days) |
| `${STORAGE_BUCKET}/criteo_raw/test/` | `day_23.gz` | Evaluation data (1 day) |
| `${STORAGE_BUCKET}/criteo_raw_sharded/` | Rebalanced shards | Intermediate processing |
| `${STORAGE_BUCKET}/criteo_balanced/` | Final processed data | Model input |

### Feature Schema

The Criteo dataset contains 39 features total:
- **13 numerical features**: Integer values requiring log transformation
- **26 categorical features**: Hexadecimal-encoded values requiring vocabulary mapping

The feature processing pipeline in `criteo_preprocess.py` defines these through constants:

```python
NUM_NUMERIC_FEATURES = 13
NUMERIC_FEATURE_KEYS = [f"int-feature-{x + 1}" for x in range(NUM_NUMERIC_FEATURES)]
CATEGORICAL_FEATURE_KEYS = ["categorical-feature-%d" % x for x in range(NUM_NUMERIC_FEATURES + 1, 40)]
LABEL_KEY = "clicked"
```

Sources: [official/recommendation/ranking/preprocessing/README.md:30-41](), [official/recommendation/ranking/preprocessing/criteo_preprocess.py:99-106]()

## Apache Beam Pipeline Implementation

The preprocessing system is built on Apache Beam, enabling distributed processing across different execution environments. The main processing logic is implemented through custom `DoFn` transformations and TensorFlow Transform integration.

```mermaid
graph LR
    subgraph "Beam DoFn Transformations"
        FillMissing["FillMissing<br/>Replace empty with '0'"]
        NegsToZeroLog["NegsToZeroLog<br/>log(max(0, x) + 1)"]
        HexToIntModRange["HexToIntModRange<br/>int(hex_val) % vocab_size"]
    end
    
    subgraph "TensorFlow Transform"
        ComputeVocabFn["compute_vocab_fn<br/>tft.compute_and_apply_vocabulary"]
        ApplyVocabFn["apply_vocab_fn<br/>tft.apply_vocabulary"]
    end
    
    subgraph "Pipeline Execution"
        DataflowOptions["DataflowRunner Options<br/>staging_location, temp_location"]
        DirectOptions["DirectRunner Options<br/>direct_num_workers"]
    end
    
    FillMissing --> NegsToZeroLog
    NegsToZeroLog --> HexToIntModRange
    HexToIntModRange --> ComputeVocabFn
    ComputeVocabFn --> ApplyVocabFn
    
    ComputeVocabFn --> DataflowOptions
    ApplyVocabFn --> DirectOptions
```

**Apache Beam Processing Components**

The system uses custom DoFn classes for data transformation and TensorFlow Transform for vocabulary management, with support for both local and distributed execution.

### Custom DoFn Transformations

The preprocessing pipeline implements three core transformation classes:

1. **`FillMissing`** [official/recommendation/ranking/preprocessing/criteo_preprocess.py:176-186](): Replaces missing values with "0" strings
2. **`NegsToZeroLog`** [official/recommendation/ranking/preprocessing/criteo_preprocess.py:188-203](): Applies log transformation to numerical features
3. **`HexToIntModRange`** [official/recommendation/ranking/preprocessing/criteo_preprocess.py:205-218](): Converts hexadecimal categorical features to integers with modulo operation

### Pipeline Configuration

The system supports two execution modes through pipeline options:

| Runner | Configuration | Use Case |
|--------|---------------|----------|
| `DataflowRunner` | Cloud-based with staging/temp locations | Large-scale distributed processing |
| `DirectRunner` | Local with multi-threading | Development and small datasets |

Sources: [official/recommendation/ranking/preprocessing/criteo_preprocess.py:176-257](), [official/recommendation/ranking/preprocessing/criteo_preprocess.py:240-257]()

## Data Transformations

The preprocessing system applies a sequence of transformations to convert raw Criteo data into model-ready format. The transformations are applied in two phases: vocabulary generation and data transformation.

### Numerical Feature Processing

Numerical features undergo a three-step transformation process:

1. **Missing Value Handling**: Empty values replaced with zeros [official/recommendation/ranking/preprocessing/criteo_preprocess.py:183-185]()
2. **Negative Value Clipping**: Negative values set to zero [official/recommendation/ranking/preprocessing/criteo_preprocess.py:196-197]()
3. **Log Transformation**: Applied as `log(x + 1)` to normalize distributions [official/recommendation/ranking/preprocessing/criteo_preprocess.py:197-198]()

### Categorical Feature Processing

Categorical features are processed through vocabulary mapping:

1. **Hexadecimal Conversion**: Convert hex strings to integers [official/recommendation/ranking/preprocessing/criteo_preprocess.py:213]()
2. **Vocabulary Bucketing**: Apply modulo operation with `max_vocab_size` [official/recommendation/ranking/preprocessing/criteo_preprocess.py:213]()
3. **Vocabulary Application**: Map to final vocabulary indices using TensorFlow Transform

### Two-Phase Processing

The system requires two processing passes:

**Phase 1: Vocabulary Generation** (`vocab_gen_mode=True`)
- Processes the entire dataset to build vocabulary files
- Uses `compute_vocab_fn` with `tft.compute_and_apply_vocabulary` [official/recommendation/ranking/preprocessing/criteo_preprocess.py:169-171]()
- Outputs vocabulary files to `${temp_dir}/tftransform_tmp/feature_*_vocab`

**Phase 2: Data Transformation** (`vocab_gen_mode=False`)
- Uses pre-built vocabularies from Phase 1
- Applies `apply_vocab_fn` with `tft.apply_vocabulary` [official/recommendation/ranking/preprocessing/criteo_preprocess.py:142]()
- Outputs processed CSV files for training

Sources: [official/recommendation/ranking/preprocessing/criteo_preprocess.py:121-174](), [official/recommendation/ranking/preprocessing/README.md:76-88]()

## Shard Management

The preprocessing system includes comprehensive shard management capabilities to optimize data distribution for training efficiency. The `shard_rebalancer.py` script provides functionality to redistribute data across a target number of output files.

### Shard Rebalancing Operations

The shard rebalancer supports both CSV and TFRecord formats through dedicated pipeline functions:

```mermaid
graph TB
    subgraph "Input Data"
        InputShards["Original Data Shards<br/>Variable sizes"]
        CSVFiles["CSV Format Files"]
        TFRecordFiles["TFRecord Format Files"]
    end
    
    subgraph "Rebalancing Logic"
        ShardRebalancer["shard_rebalancer.py<br/>rebalance_data_shards()"]
        CSVPipeline["csv_pipeline()<br/>ReadFromText → WriteToText"]
        TFRecordPipeline["tfrecord_pipeline()<br/>ReadFromTFRecord → WriteToTFRecord"]
    end
    
    subgraph "Output Configuration"
        NumOutputFiles["num_output_files<br/>Target shard count"]
        OutputShards["Balanced Output Shards<br/>Uniform distribution"]
    end
    
    InputShards --> ShardRebalancer
    CSVFiles --> CSVPipeline
    TFRecordFiles --> TFRecordPipeline
    ShardRebalancer --> CSVPipeline
    ShardRebalancer --> TFRecordPipeline
    
    NumOutputFiles --> OutputShards
    CSVPipeline --> OutputShards
    TFRecordPipeline --> OutputShards
```

**Shard Rebalancing Architecture**

The system provides format-specific pipelines for redistributing data shards to achieve optimal training performance.

### Rebalancing Configuration

The typical rebalancing workflow involves multiple stages with different shard counts:

| Stage | Input | Output Shards | Purpose |
|-------|-------|---------------|---------|
| Initial Sharding | Raw compressed files | 1024 (train), 64 (test) | Initial distribution |
| Post-Processing | Transformed data | 8192 (train), 1024 (test) | Training optimization |

### Pipeline Implementation

The rebalancer implements two specialized pipelines:

1. **CSV Pipeline** [official/recommendation/ranking/preprocessing/shard_rebalancer.py:66-76](): Uses `beam.io.ReadFromText` and `beam.io.WriteToText`
2. **TFRecord Pipeline** [official/recommendation/ranking/preprocessing/shard_rebalancer.py:78-90](): Uses `beam.io.ReadFromTFRecord` and `beam.io.WriteToTFRecord` with `ProtoCoder`

Sources: [official/recommendation/ranking/preprocessing/shard_rebalancer.py:63-112](), [official/recommendation/ranking/preprocessing/README.md:42-58](), [official/recommendation/ranking/preprocessing/README.md:99-113]()

## Integration with Ranking Models

The processed data integrates directly with DLRM and DCN v2 ranking models through configuration files and data input specifications. The preprocessing output format aligns with the model input requirements for numerical and categorical features.

### Model Configuration Integration

The vocabulary sizes generated during preprocessing must be specified in model configurations:

```yaml
task:
  model:
    num_dense_features: 13
    vocab_sizes: [39884406, 39043, 17289, 7420, 20263, 3, 7120, 1543, 63,
                  38532951, 2953546, 403346, 10, 2208, 11938, 155, 4, 976, 14,
                  39979771, 25641295, 39664984, 585935, 12972, 108, 36]
```

### Data Input Specification

The processed datasets are consumed by ranking models through data configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `input_path` | `${DATA_DIR}/train/*` | Training data location |
| `global_batch_size` | `16384` | Batch size for distributed training |
| `is_training` | `true/false` | Training vs evaluation mode |
| `sharding` | `true/false` | Data sharding configuration |

### Model Variants

The preprocessing system supports both ranking model variants:

- **DLRM**: Uses `interaction: 'dot'` for feature interactions [official/recommendation/ranking/configs/yaml/dlrm_criteo_tpu.yaml:9]()
- **DCN v2**: Uses `interaction: 'cross'` for feature interactions [official/recommendation/ranking/configs/yaml/dcn_v2_criteo_tpu.yaml:9]()

Both models share the same preprocessing pipeline and data format, differing only in their feature interaction mechanisms.

Sources: [official/recommendation/ranking/configs/yaml/dlrm_criteo_tpu.yaml:1-36](), [official/recommendation/ranking/configs/yaml/dcn_v2_criteo_tpu.yaml:1-36](), [official/recommendation/ranking/README.md:120-149]()