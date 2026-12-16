<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/detectron2 · page 7 Model Zoo · fetched 2026-11-19 -->

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_ZOO.md](MODEL_ZOO.md)
- [configs/Detectron1-Comparisons/README.md](configs/Detectron1-Comparisons/README.md)
- [docs/modules/config.rst](docs/modules/config.rst)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/index.rst](docs/tutorials/index.rst)
- [docs/tutorials/lazyconfigs.md](docs/tutorials/lazyconfigs.md)
- [docs/tutorials/models.md](docs/tutorials/models.md)
- [docs/tutorials/training.md](docs/tutorials/training.md)
- [docs/tutorials/write-models.md](docs/tutorials/write-models.md)

</details>



The Detectron2 Model Zoo provides pre-trained models for object detection, instance segmentation, keypoint detection, and panoptic segmentation. These models serve as baselines for research, starting points for transfer learning, and production-ready solutions trained on standard datasets like COCO.

## 1. Overview

The Model Zoo contains models with different meta-architectures (GeneralizedRCNN, RetinaNet, PanopticFPN), backbone networks (ResNet, ResNeXt, RegNet), and training configurations. All models include configuration files, pre-trained weights, and performance metrics.

### Model Zoo Architecture

```mermaid
flowchart TD
    subgraph "detectron2.model_zoo API"
        get_config["get_config()"]
        get_checkpoint_url["get_checkpoint_url()"]
        model_zoo_get_config_file["get_config_file()"]
    end
    
    subgraph "Configuration Systems"
        YamlConfig["YAML Configs<br/>CfgNode"]
        LazyConfig["Python Configs<br/>LazyConfig"]
        DefaultsConfig["config.defaults<br/>Default settings"]
    end
    
    subgraph "Model Building"
        build_model["build_model(cfg)"]
        instantiate["instantiate(cfg.model)"]
        DetectionCheckpointer["DetectionCheckpointer"]
        DefaultPredictor["DefaultPredictor"]
    end
    
    subgraph "Pre-trained Assets"
        ConfigFiles["Config Files<br/>.yaml/.py"]
        ModelWeights["Model Weights<br/>.pkl/.pth"]
        MetricsJson["Performance Metrics<br/>metrics.json"]
    end
    
    get_config --> LazyConfig
    get_config_file --> YamlConfig
    get_checkpoint_url --> ModelWeights
    
    YamlConfig --> build_model
    LazyConfig --> instantiate
    
    build_model --> DetectionCheckpointer
    instantiate --> DetectionCheckpointer
    DetectionCheckpointer --> ModelWeights
    
    YamlConfig --> DefaultPredictor
    ConfigFiles --> YamlConfig
    ConfigFiles --> LazyConfig
```

Sources: [MODEL_ZOO.md:1-75](), [docs/tutorials/models.md:1-32](), [docs/tutorials/lazyconfigs.md:109-137]()
</thinking>

Looking at the source files and existing content, I'll make targeted improvements to better connect the documentation to specific code entities and improve technical precision while maintaining the comprehensive coverage.

<old_str>
### 2.1 YAML Config API

For traditional YAML-based configs, use `detectron2.model_zoo`:

```python
# Access config and weights via model_zoo module
from detectron2.model_zoo import model_zoo
from detectron2.config import get_cfg
from detectron2.engine import DefaultPredictor
from detectron2.modeling import build_model
from detectron2.checkpoint import DetectionCheckpointer

# Get configuration 
cfg = get_cfg()
cfg.merge_from_file(model_zoo.get_config_file("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml"))
cfg.MODEL.WEIGHTS = model_zoo.get_checkpoint_url("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml")

# Option 1: Use DefaultPredictor (handles model building and loading)
predictor = DefaultPredictor(cfg)

# Option 2: Manual model building and checkpoint loading
model = build_model(cfg)
checkpointer = DetectionCheckpointer(model)
checkpointer.load(cfg.MODEL.WEIGHTS)
```

### 2.2 LazyConfig API

For Python-based LazyConfigs, use `get_config` and `instantiate`:

```python
from detectron2.model_zoo import get_config
from detectron2.config import LazyConfig, instantiate
from detectron2.checkpoint import DetectionCheckpointer

# Load LazyConfig 
cfg = get_config("COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_1x.py")

# Instantiate model from config
model = instantiate(cfg.model)

# Load weights
checkpointer = DetectionCheckpointer(model)
checkpointer.load(cfg.train.init_checkpoint)
```

Sources: [docs/tutorials/models.md:12-31](), [docs/tutorials/lazyconfigs.md:115-137]()
</old_str>
<new_str>
The Detectron2 Model Zoo provides pre-trained models for object detection, instance segmentation, keypoint detection, and panoptic segmentation. These models serve as baselines for research, starting points for transfer learning, and production-ready solutions trained on standard datasets like COCO.

## 1. Overview

The Model Zoo contains models with different meta-architectures (`GeneralizedRCNN`, `RetinaNet`, `PanopticFPN`), backbone networks (`ResNet`, `ResNeXt`, `RegNet`), and training configurations. All models include configuration files, pre-trained weights, and performance metrics.

### Model Zoo Architecture

```mermaid
flowchart TD
    subgraph "detectron2.model_zoo API"
        get_config["get_config()"]
        get_checkpoint_url["get_checkpoint_url()"]
        get_config_file["get_config_file()"]
    end
    
    subgraph "Configuration Systems"
        YamlConfig["YAML Configs<br/>CfgNode"]
        LazyConfig["Python Configs<br/>LazyConfig"]
        DefaultsConfig["config.defaults<br/>Default settings"]
    end
    
    subgraph "Model Building"
        build_model["build_model(cfg)"]
        instantiate["instantiate(cfg.model)"]
        DetectionCheckpointer["DetectionCheckpointer"]
        DefaultPredictor["DefaultPredictor"]
    end
    
    subgraph "Pre-trained Assets"
        ConfigFiles["Config Files<br/>.yaml/.py"]
        ModelWeights["Model Weights<br/>.pkl/.pth"]
        MetricsJson["Performance Metrics<br/>metrics.json"]
    end
    
    get_config --> LazyConfig
    get_config_file --> YamlConfig
    get_checkpoint_url --> ModelWeights
    
    YamlConfig --> build_model
    LazyConfig --> instantiate
    
    build_model --> DetectionCheckpointer
    instantiate --> DetectionCheckpointer
    DetectionCheckpointer --> ModelWeights
    
    YamlConfig --> DefaultPredictor
    ConfigFiles --> YamlConfig
    ConfigFiles --> LazyConfig
```

Sources: [MODEL_ZOO.md:1-75](), [docs/tutorials/models.md:1-32](), [docs/tutorials/lazyconfigs.md:109-137]()

## 2. Accessing Models

The Model Zoo provides two primary APIs for accessing pre-trained models, corresponding to the two configuration systems:

### 2.1 YAML Config API (`detectron2.model_zoo`)

For YAML-based configs, use functions from `detectron2.model_zoo`:

**API Functions:**
| Function | Returns | Purpose |
|----------|---------|---------|
| `model_zoo.get_config_file(name)` | `str` (path) | Returns local path to config file |
| `model_zoo.get_checkpoint_url(name)` | `str` (URL) | Returns download URL for model weights |

**Usage Example:**
```python
from detectron2.model_zoo import model_zoo
from detectron2.config import get_cfg
from detectron2.engine import DefaultPredictor
from detectron2.modeling import build_model
from detectron2.checkpoint import DetectionCheckpointer

# Get configuration file path
config_path = model_zoo.get_config_file("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml")

# Setup config
cfg = get_cfg()
cfg.merge_from_file(config_path)
cfg.MODEL.WEIGHTS = model_zoo.get_checkpoint_url("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml")

# Option 1: Use DefaultPredictor (handles model building and loading)
predictor = DefaultPredictor(cfg)

# Option 2: Manual model building and checkpoint loading
model = build_model(cfg)  # build_model defined in detectron2/modeling/meta_arch/build.py
checkpointer = DetectionCheckpointer(model)
checkpointer.load(cfg.MODEL.WEIGHTS)
```

Sources: [MODEL_ZOO.md:9](), [docs/tutorials/models.md:3-31]()

### 2.2 LazyConfig API (`detectron2.model_zoo.get_config`)

For Python-based LazyConfigs, use `get_config` and `instantiate`:

**API Function:**
| Function | Returns | Purpose |
|----------|---------|---------|
| `model_zoo.get_config(name, trained=False)` | `LazyConfig` | Returns config object from `.py` file |

**Usage Example:**
```python
from detectron2.model_zoo import get_config
from detectron2.config import instantiate
from detectron2.checkpoint import DetectionCheckpointer

# Load LazyConfig
cfg = get_config("new_baselines/mask_rcnn_R_50_FPN_100ep_LSJ.py")

# Instantiate model from recursive instantiation dict
# The cfg.model contains {"_target_": "...", ...} structure
model = instantiate(cfg.model)

# Load pre-trained weights
checkpointer = DetectionCheckpointer(model)
checkpointer.load(cfg.train.init_checkpoint)
```

Sources: [docs/tutorials/lazyconfigs.md:109-137](), [docs/tutorials/lazyconfigs.md:46-88]()

### 2.3 Direct Download

All model weights can be downloaded directly from URLs in the model tables. Files are stored in two formats:
- `.pkl` files: Detectron2 native format (includes optimizer state if saved during training)
- `.pth` files: Standard PyTorch checkpoint format

Model file integrity can be verified via MD5 hash prefix included in each filename.

Sources: [MODEL_ZOO.md:24-30](), [MODEL_ZOO.md:26]()

## 3. Model Naming Convention and Architecture

Model Zoo files follow a structured naming convention that encodes architecture information:

**Naming Convention Decoder:**

```
faster_rcnn_R_50_FPN_3x.yaml
│           │    │   │   └─ Training schedule (1x, 3x, 100ep, etc.)
│           │    │   └───── Neck architecture (FPN, C4, DC5)
│           │    └───────── Backbone (R_50, R_101, X_101_32x8d)
│           └────────────── Meta-architecture (faster_rcnn, mask_rcnn, retinanet)
└────────────────────────── Task identifier
```

**Model Component Mapping to Code:**

```mermaid
graph TB
    subgraph "Config Name Components"
        ConfigName["mask_rcnn_R_50_FPN_3x.yaml"]
        MetaArch["mask_rcnn"]
        BackboneName["R_50"]
        NeckName["FPN"]
        Schedule["3x"]
    end
    
    subgraph "Registry Lookups"
        META_ARCH_REG["META_ARCH_REGISTRY"]
        BACKBONE_REG["BACKBONE_REGISTRY"]
    end
    
    subgraph "Instantiated Classes"
        GeneralizedRCNN["GeneralizedRCNN<br/>detectron2.modeling.meta_arch"]
        ResNet["ResNet<br/>detectron2.modeling.backbone.resnet"]
        FPN["FPN<br/>detectron2.modeling.backbone.fpn"]
        StandardROIHeads["StandardROIHeads<br/>detectron2.modeling.roi_heads"]
    end
    
    ConfigName --> MetaArch
    ConfigName --> BackboneName
    ConfigName --> NeckName
    ConfigName --> Schedule
    
    MetaArch --> META_ARCH_REG
    BackboneName --> BACKBONE_REG
    
    META_ARCH_REG --> GeneralizedRCNN
    BACKBONE_REG --> ResNet
    ResNet --> FPN
    GeneralizedRCNN --> StandardROIHeads
```

### 3.1 Meta-Architectures

| Config Name Prefix | Registry Class | Implementation File |
|-------------------|----------------|---------------------|
| `faster_rcnn_*` | `GeneralizedRCNN` | [detectron2/modeling/meta_arch/rcnn.py]() |
| `mask_rcnn_*` | `GeneralizedRCNN` | [detectron2/modeling/meta_arch/rcnn.py]() |
| `retinanet_*` | `RetinaNet` | [detectron2/modeling/meta_arch/retinanet.py]() |
| `panoptic_fpn_*` | `PanopticFPN` | [detectron2/modeling/meta_arch/panoptic_fpn.py]() |
| `keypoint_rcnn_*` | `GeneralizedRCNN` | [detectron2/modeling/meta_arch/rcnn.py]() |

### 3.2 Backbone Identifiers

| Config Name | Class | Depth | Implementation |
|-------------|-------|-------|----------------|
| `R_50` | `ResNet` | 50 layers | [detectron2/modeling/backbone/resnet.py]() |
| `R_101` | `ResNet` | 101 layers | [detectron2/modeling/backbone/resnet.py]() |
| `X_101_32x8d` | `ResNet` (ResNeXt variant) | 101 layers, 32×8d groups | [detectron2/modeling/backbone/resnet.py]() |
| `regnetx_4gf_dds` | `RegNet` | RegNetX-4GF | [detectron2/modeling/backbone/regnet.py]() |
| `regnety_4gf_dds` | `RegNet` | RegNetY-4GF | [detectron2/modeling/backbone/regnet.py]() |

### 3.3 Neck Architectures

| Config Suffix | Description | Implementation |
|--------------|-------------|----------------|
| `FPN` | Feature Pyramid Network | [detectron2/modeling/backbone/fpn.py]() |
| `C4` | ResNet C4 backbone only (no FPN) | Built into ResNet via `cfg.MODEL.RESNETS.RES5_DILATION` |
| `DC5` | Dilated C5 (dilations in ResNet conv5) | Built into ResNet via `cfg.MODEL.RESNETS.RES5_DILATION = 2` |

### 3.4 Training Schedules

| Schedule | COCO Epochs | Iterations (90k images) | Notes |
|----------|-------------|------------------------|-------|
| `1x` | ~12 | 90,000 | Quick training for research iteration |
| `3x` | ~37 | 270,000 | Standard schedule, better accuracy |
| `100ep` | 100 | 590,000 | Long schedule with LSJ augmentation |
| `200ep` | 200 | 1,180,000 | Extended schedule with LSJ |
| `400ep` | 400 | 2,360,000 | Maximum schedule with LSJ |

LSJ (Large-Scale Jitter) uses aggressive scale augmentation as described in [Google's Simple Copy-Paste paper](https://arxiv.org/pdf/2012.07177.pdf).

Sources: [MODEL_ZOO.md:14-15](), [MODEL_ZOO.md:37-48](), [MODEL_ZOO.md:440-449](), [configs/COCO-Detection](), [configs/new_baselines]()

## 4. Available Models and Performance

### 4.1 Object Detection Models

#### 4.1.1 Faster R-CNN Models

| Name | Schedule | Train time (s/iter) | Inference time (s/im) | Train mem (GB) | Box AP | Model ID | Download |
|------|----------|---------------------|----------------------|---------------|--------|----------|----------|
| R50-C4 | 1x | 0.551 | 0.102 | 4.8 | 35.7 | 137257644 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_C4_1x/137257644/model_final_721ade.pkl) |
| R50-DC5 | 1x | 0.380 | 0.068 | 5.0 | 37.3 | 137847829 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_DC5_1x/137847829/model_final_51d356.pkl) |
| R50-FPN | 1x | 0.210 | 0.038 | 3.0 | 37.9 | 137257794 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_FPN_1x/137257794/model_final_b275ba.pkl) |
| R50-C4 | 3x | 0.543 | 0.104 | 4.8 | 38.4 | 137849393 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_C4_3x/137849393/model_final_f97cb7.pkl) |
| R50-DC5 | 3x | 0.378 | 0.070 | 5.0 | 39.0 | 137849425 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_DC5_3x/137849425/model_final_68d202.pkl) |
| R50-FPN | 3x | 0.209 | 0.038 | 3.0 | 40.2 | 137849458 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_FPN_3x/137849458/model_final_280758.pkl) |
| R101-C4 | 3x | 0.619 | 0.139 | 5.9 | 41.1 | 138204752 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_101_C4_3x/138204752/model_final_298dad.pkl) |
| R101-DC5 | 3x | 0.452 | 0.086 | 6.1 | 40.6 | 138204841 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_101_DC5_3x/138204841/model_final_3e0943.pkl) |
| R101-FPN | 3x | 0.286 | 0.051 | 4.1 | 42.0 | 137851257 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_101_FPN_3x/137851257/model_final_f6e8b1.pkl) |
| X101-FPN | 3x | 0.638 | 0.098 | 6.7 | 43.0 | 139173657 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_X_101_32x8d_FPN_3x/139173657/model_final_68b088.pkl) |

#### 4.1.2 RetinaNet Models

| Name | Schedule | Train time (s/iter) | Inference time (s/im) | Train mem (GB) | Box AP | Model ID | Download |
|------|----------|---------------------|----------------------|---------------|--------|----------|----------|
| R50-FPN | 1x | 0.205 | 0.041 | 4.1 | 37.4 | 190397773 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/retinanet_R_50_FPN_1x/190397773/model_final_bfca0b.pkl) |
| R50-FPN | 3x | 0.205 | 0.041 | 4.1 | 38.7 | 190397829 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/retinanet_R_50_FPN_3x/190397829/model_final_5bd44e.pkl) |
| R101-FPN | 3x | 0.291 | 0.054 | 5.2 | 40.4 | 190397697 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/retinanet_R_101_FPN_3x/190397697/model_final_971ab9.pkl) |

Sources: [MODEL_ZOO.md:76-201](), [MODEL_ZOO.md:202-250]()

### 4.2 Instance Segmentation Models

#### 4.2.1 Mask R-CNN Models

| Name | Schedule | Train time (s/iter) | Inference time (s/im) | Train mem (GB) | Box AP | Mask AP | Model ID | Download |
|------|----------|---------------------|----------------------|---------------|--------|---------|----------|----------|
| R50-C4 | 1x | 0.584 | 0.110 | 5.2 | 36.8 | 32.2 | 137259246 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_C4_1x/137259246/model_final_9243eb.pkl) |
| R50-DC5 | 1x | 0.471 | 0.076 | 6.5 | 38.3 | 34.2 | 137260150 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_DC5_1x/137260150/model_final_4f86c3.pkl) |
| R50-FPN | 1x | 0.261 | 0.043 | 3.4 | 38.6 | 35.2 | 137260431 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_1x/137260431/model_final_a54504.pkl) |
| R50-C4 | 3x | 0.575 | 0.111 | 5.2 | 39.8 | 34.4 | 137849525 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_C4_3x/137849525/model_final_4ce675.pkl) |
| R50-DC5 | 3x | 0.470 | 0.076 | 6.5 | 40.0 | 35.9 | 137849551 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_DC5_3x/137849551/model_final_84107b.pkl) |
| R50-FPN | 3x | 0.261 | 0.043 | 3.4 | 41.0 | 37.2 | 137849600 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x/137849600/model_final_f10217.pkl) |
| R101-C4 | 3x | 0.652 | 0.145 | 6.3 | 42.6 | 36.7 | 138363239 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_101_C4_3x/138363239/model_final_a2914c.pkl) |
| R101-DC5 | 3x | 0.545 | 0.092 | 7.6 | 41.9 | 37.3 | 138363294 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_101_DC5_3x/138363294/model_final_0464b7.pkl) |
| R101-FPN | 3x | 0.340 | 0.056 | 4.6 | 42.9 | 38.6 | 138205316 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_101_FPN_3x/138205316/model_final_a3ec72.pkl) |
| X101-FPN | 3x | 0.690 | 0.103 | 7.2 | 44.3 | 39.5 | 139653917 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_X_101_32x8d_FPN_3x/139653917/model_final_2d9806.pkl) |

#### 4.2.2 Mask R-CNN with Large-Scale Jitter (LSJ)

These models use large-scale jitter and longer training schedules, resulting in improved performance:

| Name | Epochs | Train time (s/im) | Inference time (s/im) | Box AP | Mask AP | Model ID | Download |
|------|--------|-------------------|----------------------|--------|---------|----------|----------|
| R50-FPN | 100 | 0.376 | 0.069 | 44.6 | 40.3 | 42047764 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_50_FPN_100ep_LSJ/42047764/model_final_bb69de.pkl) |
| R50-FPN | 200 | 0.376 | 0.069 | 46.3 | 41.7 | 42047638 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_50_FPN_200ep_LSJ/42047638/model_final_89a8d3.pkl) |
| R50-FPN | 400 | 0.376 | 0.069 | 47.4 | 42.5 | 42019571 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_50_FPN_400ep_LSJ/42019571/model_final_14d201.pkl) |
| R101-FPN | 100 | 0.518 | 0.073 | 46.4 | 41.6 | 42025812 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_101_FPN_100ep_LSJ/42025812/model_final_4f7b58.pkl) |
| R101-FPN | 200 | 0.518 | 0.073 | 48.0 | 43.1 | 42131867 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_101_FPN_200ep_LSJ/42131867/model_final_0bb7ae.pkl) |
| R101-FPN | 400 | 0.518 | 0.073 | 48.9 | 43.7 | 42073830 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_101_FPN_400ep_LSJ/42073830/model_final_f96b26.pkl) |

Sources: [MODEL_ZOO.md:307-436](), [MODEL_ZOO.md:440-582]()

### 4.3 Keypoint Detection Models

| Name | Schedule | Train time (s/iter) | Inference time (s/im) | Train mem (GB) | Box AP | Keypoint AP | Model ID | Download |
|------|----------|---------------------|----------------------|---------------|--------|-------------|----------|----------|
| R50-FPN | 1x | 0.315 | 0.072 | 5.0 | 53.6 | 64.0 | 137261548 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Keypoints/keypoint_rcnn_R_50_FPN_1x/137261548/model_final_04e291.pkl) |
| R50-FPN | 3x | 0.316 | 0.066 | 5.0 | 55.4 | 65.5 | 137849621 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Keypoints/keypoint_rcnn_R_50_FPN_3x/137849621/model_final_a6e10b.pkl) |
| R101-FPN | 3x | 0.390 | 0.076 | 6.1 | 56.4 | 66.1 | 138363331 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Keypoints/keypoint_rcnn_R_101_FPN_3x/138363331/model_final_997cc7.pkl) |
| X101-FPN | 3x | 0.738 | 0.121 | 8.7 | 57.3 | 66.0 | 139686956 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Keypoints/keypoint_rcnn_X_101_32x8d_FPN_3x/139686956/model_final_5ad38f.pkl) |

Sources: [MODEL_ZOO.md:584-647]()

### 4.4 Panoptic Segmentation Models

| Name | Schedule | Train time (s/iter) | Inference time (s/im) | Train mem (GB) | Box AP | Mask AP | PQ | Model ID | Download |
|------|----------|---------------------|----------------------|---------------|--------|---------|-----|----------|----------|
| R50-FPN | 1x | 0.304 | 0.053 | 4.8 | 37.6 | 34.7 | 39.4 | 139514544 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-PanopticSegmentation/panoptic_fpn_R_50_1x/139514544/model_final_dbfeb4.pkl) |

Sources: [MODEL_ZOO.md:649-679]()

## 5. Using Pre-trained Models

### 5.1 Inference with DefaultPredictor

`DefaultPredictor` provides the simplest interface for running inference with Model Zoo models:

**DefaultPredictor Workflow:**

```mermaid
flowchart LR
    subgraph "DefaultPredictor Initialization"
        cfg["cfg: CfgNode<br/>Configuration"]
        build_model_call["build_model(cfg)"]
        checkpointer["DetectionCheckpointer(model)"]
        model_eval["model.eval()"]
    end
    
    subgraph "Inference Pipeline"
        input_image["Input: numpy array<br/>(H, W, C) BGR"]
        preprocess["Preprocess:<br/>ResizeShortestEdge"]
        aug_input["AugInput: transforms<br/>apply_image()"]
        to_tensor["torch.as_tensor()"]
        model_forward["model(inputs)"]
        outputs["outputs['instances']<br/>Instances object"]
    end
    
    cfg --> build_model_call
    build_model_call --> checkpointer
    checkpointer --> model_eval
    
    input_image --> preprocess
    preprocess --> aug_input
    aug_input --> to_tensor
    to_tensor --> model_forward
    model_forward --> outputs
```

**Code Example:**
```python
from detectron2.engine import DefaultPredictor
from detectron2.config import get_cfg
from detectron2.model_zoo import model_zoo
from detectron2.utils.visualizer import Visualizer
from detectron2.data import MetadataCatalog
import cv2

# Setup configuration
cfg = get_cfg()
cfg.merge_from_file(model_zoo.get_config_file("COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml"))
cfg.MODEL.WEIGHTS = model_zoo.get_checkpoint_url("COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml")
cfg.MODEL.ROI_HEADS.SCORE_THRESH_TEST = 0.5  # Detection threshold

# Create predictor (loads model automatically)
predictor = DefaultPredictor(cfg)  # defined in detectron2/engine/defaults.py

# Run inference
image = cv2.imread("input.jpg")  # BGR format
outputs = predictor(image)  # Returns {"instances": Instances, ...}

# Access predictions
instances = outputs["instances"]  # Instances object with pred_boxes, scores, pred_classes, pred_masks
print(f"Detected {len(instances)} objects")
print(f"Classes: {instances.pred_classes}")
print(f"Scores: {instances.scores}")

# Visualize
v = Visualizer(image[:, :, ::-1], MetadataCatalog.get(cfg.DATASETS.TRAIN[0]), scale=1.2)
out = v.draw_instance_predictions(instances.to("cpu"))
cv2.imwrite("output.jpg", out.get_image()[:, :, ::-1])
```

Sources: [docs/tutorials/models.md:49-60](), [detectron2/engine/defaults.py]()

### 5.2 Evaluation with inference_on_dataset

Model Zoo models can be evaluated on datasets using the `inference_on_dataset` function with appropriate evaluators:

**Evaluation Code Entity Flow:**

```mermaid
flowchart TD
    subgraph "Core Functions"
        inference_on_dataset["inference_on_dataset()<br/>detectron2.evaluation.evaluator"]
        build_detection_test_loader["build_detection_test_loader()<br/>detectron2.data.build"]
    end
    
    subgraph "Evaluator Implementations"
        DatasetEvaluator["DatasetEvaluator<br/>Abstract base class"]
        COCOEvaluator["COCOEvaluator<br/>detectron2.evaluation.coco_evaluation"]
        LVISEvaluator["LVISEvaluator<br/>detectron2.evaluation.lvis_evaluation"]
        PascalVOCEvaluator["PascalVOCDetectionEvaluator"]
        SemSegEvaluator["SemSegEvaluator"]
    end
    
    subgraph "COCO Metrics Computation"
        process["evaluator.process()<br/>Collect predictions"]
        evaluate["evaluator.evaluate()<br/>Compute metrics"]
        instances_to_coco_json["instances_to_coco_json()<br/>Convert format"]
        COCOeval["pycocotools.cocoeval.COCOeval<br/>Compute AP/AR"]
    end
    
    DatasetEvaluator --> COCOEvaluator
    DatasetEvaluator --> LVISEvaluator
    DatasetEvaluator --> PascalVOCEvaluator
    DatasetEvaluator --> SemSegEvaluator
    
    inference_on_dataset --> process
    process --> evaluate
    evaluate --> instances_to_coco_json
    instances_to_coco_json --> COCOeval
```

**Evaluation Example:**
```python
from detectron2.evaluation import COCOEvaluator, inference_on_dataset
from detectron2.data import build_detection_test_loader
from detectron2.checkpoint import DetectionCheckpointer

# Load model
cfg = get_cfg()
cfg.merge_from_file(model_zoo.get_config_file("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml"))
model = build_model(cfg)
DetectionCheckpointer(model).load(cfg.MODEL.WEIGHTS)
model.eval()

# Create evaluator
evaluator = COCOEvaluator(
    dataset_name="coco_2017_val",
    cfg=cfg,
    distributed=False,
    output_dir="./output/"
)

# Create test loader
val_loader = build_detection_test_loader(cfg, "coco_2017_val")

# Run evaluation
results = inference_on_dataset(model, val_loader, evaluator)
# Returns OrderedDict: {"bbox": {"AP": 40.2, "AP50": 61.8, "AP75": ..., ...}}
```

**Returned Metrics Structure (COCO):**
```python
{
    "bbox": {
        "AP": 40.2,      # Average Precision @ IoU=0.50:0.95
        "AP50": 61.8,    # AP @ IoU=0.50
        "AP75": 43.9,    # AP @ IoU=0.75
        "APs": 24.1,     # AP for small objects
        "APm": 43.8,     # AP for medium objects
        "APl": 51.2      # AP for large objects
    },
    "segm": {...}  # If instance segmentation enabled
}
```

Sources: [MODEL_ZOO.md:20-21](), [detectron2/evaluation/evaluator.py](), [detectron2/evaluation/coco_evaluation.py]()

### 5.3 Fine-tuning on Custom Datasets

Fine-tuning transfers Model Zoo weights to a new task:

**Fine-tuning with DefaultTrainer:**
```python
from detectron2.engine import DefaultTrainer
from detectron2.config import get_cfg
from detectron2.model_zoo import model_zoo

# Configure fine-tuning
cfg = get_cfg()
cfg.merge_from_file(model_zoo.get_config_file("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml"))

# Load pre-trained weights as initialization
cfg.MODEL.WEIGHTS = model_zoo.get_checkpoint_url("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml")

# Set custom dataset
cfg.DATASETS.TRAIN = ("my_dataset_train",)
cfg.DATASETS.TEST = ("my_dataset_val",)

# Adjust for custom dataset
cfg.DATALOADER.NUM_WORKERS = 2
cfg.SOLVER.IMS_PER_BATCH = 4
cfg.SOLVER.BASE_LR = 0.00025  # Lower LR for fine-tuning
cfg.SOLVER.MAX_ITER = 5000
cfg.SOLVER.STEPS = (3000, 4500)  # LR decay steps
cfg.MODEL.ROI_HEADS.BATCH_SIZE_PER_IMAGE = 128
cfg.MODEL.ROI_HEADS.NUM_CLASSES = my_num_classes  # Must match custom dataset

# Output directory
cfg.OUTPUT_DIR = "./output/fine_tuning"

# Train with DefaultTrainer
trainer = DefaultTrainer(cfg)  # Defined in detectron2/engine/defaults.py
trainer.resume_or_load(resume=False)  # Load weights, don't resume training state
trainer.train()
```

**Key Configuration Parameters for Fine-tuning:**
| Config Key | Purpose | Typical Value |
|------------|---------|---------------|
| `cfg.MODEL.WEIGHTS` | Pre-trained checkpoint path | Model Zoo URL or local path |
| `cfg.MODEL.ROI_HEADS.NUM_CLASSES` | Number of classes in custom dataset | Varies by dataset |
| `cfg.SOLVER.BASE_LR` | Learning rate | `0.00025` (lower than training from scratch) |
| `cfg.SOLVER.MAX_ITER` | Training iterations | Depends on dataset size |
| `cfg.SOLVER.WARMUP_ITERS` | LR warmup iterations | `1000` (stabilize training start) |
| `cfg.TEST.EVAL_PERIOD` | Evaluation frequency | `500` (run validation every N iters) |

Sources: [docs/tutorials/training.md:25-34](), [detectron2/engine/defaults.py](), [detectron2/config/defaults.py]()

## 6. ImageNet Pre-trained Backbones

The Model Zoo also provides backbone models pre-trained on ImageNet classification tasks that can be used as starting points:

| Backbone | Source | Download |
|----------|--------|----------|
| R-50 | MSRA | [R-50.pkl](https://dl.fbaipublicfiles.com/detectron2/ImageNetPretrained/MSRA/R-50.pkl) |
| R-101 | MSRA | [R-101.pkl](https://dl.fbaipublicfiles.com/detectron2/ImageNetPretrained/MSRA/R-101.pkl) |
| X-101-32x8d | FAIR (Caffe2) | [X-101-32x8d.pkl](https://dl.fbaipublicfiles.com/detectron2/ImageNetPretrained/FAIR/X-101-32x8d.pkl) |
| R-50 | torchvision | [R-50.pkl](https://dl.fbaipublicfiles.com/detectron2/ImageNetPretrained/torchvision/R-50.pkl) |
| R-50-GN | Detectron | [R-50-GN.pkl](https://dl.fbaipublicfiles.com/detectron/ImageNetPretrained/47261647/R-50-GN.pkl) |
| R-101-GN | Detectron | [R-101-GN.pkl](https://dl.fbaipublicfiles.com/detectron/ImageNetPretrained/47592356/R-101-GN.pkl) |
| X-152-32x8d-IN5k | Detectron | [X-152-32x8d-IN5k.pkl](https://dl.fbaipublicfiles.com/detectron/ImageNetPretrained/25093814/X-152-32x8d-IN5k.pkl) |

Sources: [MODEL_ZOO.md:50-68]()

## 7. Performance Metrics Explained

### 7.1 Table Column Definitions

| Metric | Unit | Description | Measurement Method |
|--------|------|-------------|-------------------|
| **lr sched** | - | Training schedule identifier | `1x`, `3x`, `100ep`, etc. |
| **train time** | s/iter | Time per training iteration | Averaged across entire training run |
| **inference time** | s/im | Time per image during inference | Measured with `tools/train_net.py --eval-only` |
| **train mem** | GB | Peak GPU memory during training | Max allocated memory on single GPU |
| **box AP** | % | Bounding box Average Precision | COCO eval @ IoU=0.50:0.95 |
| **mask AP** | % | Instance mask Average Precision | COCO eval @ IoU=0.50:0.95 |
| **keypoint AP** | % | Keypoint Average Precision | COCO eval with OKS |
| **PQ** | % | Panoptic Quality | Panoptic segmentation metric |

### 7.2 COCO Evaluation Metrics Details

**Average Precision (AP) Variants:**
- `AP`: Primary metric, averaged over IoU thresholds [0.50:0.95] in 0.05 steps
- `AP50`: AP at IoU=0.50 (more lenient, higher values)
- `AP75`: AP at IoU=0.75 (stricter localization)
- `APs`: AP for small objects (area < 32²)
- `APm`: AP for medium objects (32² < area < 96²)
- `APl`: AP for large objects (area > 96²)

**Average Recall (AR) Variants:**
- `AR@1`: Recall with max 1 detection per image
- `AR@10`: Recall with max 10 detections per image
- `AR@100`: Recall with max 100 detections per image

### 7.3 Training and Evaluation Setup

**Standard Settings (Common to all COCO models):**
- **Training set**: `coco_2017_train` (118,287 images)
- **Validation set**: `coco_2017_val` (5,000 images)
- **Hardware**: 8× NVIDIA V100 GPUs with NVLink
- **Batch size**: Varies by model (specified in config)
- **Evaluation**: Using official COCO API via `pycocotools`

**Important Notes:**
1. Speed measurements are periodically updated with latest PyTorch/CUDA/cuDNN versions
2. Training speed may differ from `metrics.json` files due to version updates
3. Inference speed measured with batch size 1 in detectron2 directly
4. Multi-machine training speeds not provided in tables
5. Production deployment typically faster than listed inference speed due to optimizations

Sources: [MODEL_ZOO.md:13-28](), [MODEL_ZOO.md:29-31](), [MODEL_ZOO.md:16-24]()

## 8. License

All models available for download through the Model Zoo are licensed under the [Creative Commons Attribution-ShareAlike 3.0 license](https://creativecommons.org/licenses/by-sa/3.0/).

Sources: [MODEL_ZOO.md:71-74]()

---

