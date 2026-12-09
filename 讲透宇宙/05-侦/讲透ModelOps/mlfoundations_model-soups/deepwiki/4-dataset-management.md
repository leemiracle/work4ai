<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/model-soups · page 4 Dataset Management · fetched 2026-11-28 -->

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets.md](datasets.md)
- [datasets/__init__.py](datasets/__init__.py)

</details>



This section documents the dataset acquisition, organization, and integration infrastructure used throughout the model soups evaluation pipeline. The dataset management system handles multiple ImageNet variants and robustness evaluation datasets required for comprehensive model evaluation.

For information about the actual evaluation process using these datasets, see [Individual Model Evaluation](#2.2). For details about the specific dataset implementations and class mappings, see [Dataset Classes and Implementations](#4.2).

## Dataset Ecosystem Overview

The dataset management system provides a standardized interface for accessing seven different datasets used in model soups evaluation, spanning in-distribution performance testing and out-of-distribution robustness evaluation.

### Dataset Architecture

```mermaid
graph TB
    subgraph "Data Storage Layer"
        DataLocation["DATA_LOCATION<br/>~/data"]
        ImageNetDir["imagenet/<br/>train/, val/"]
        ImageNetV2Dir["imagenetv2-matched-frequency-format-val/"]
        ImageNetADir["imagenet-a/"]
        ImageNetRDir["imagenet-r/"]
        SketchDir["sketch/"]
        ObjectNetDir["objectnet-1.0/"]
    end
    
    subgraph "Dataset Classes Layer"
        ImageNetClass["ImageNet"]
        ImageNetV2Class["ImageNetV2"]
        ImageNetAClass["ImageNetA<br/>ImageNetAValClasses"]
        ImageNetRClass["ImageNetR<br/>ImageNetRValClasses"]
        SketchClass["ImageNetSketch"]
        ObjectNetClass["ObjectNet<br/>ObjectNetValClasses"]
    end
    
    subgraph "Evaluation Categories"
        InDist["In-Distribution<br/>ImageNet"]
        OODRobust["OOD Robustness<br/>ImageNetV2, ImageNetA,<br/>ImageNetR"]
        Abstract["Abstract Representations<br/>ImageNetSketch"]
        RealWorld["Real-world<br/>ObjectNet"]
    end
    
    DataLocation --> ImageNetDir
    DataLocation --> ImageNetV2Dir
    DataLocation --> ImageNetADir
    DataLocation --> ImageNetRDir
    DataLocation --> SketchDir
    DataLocation --> ObjectNetDir
    
    ImageNetDir --> ImageNetClass
    ImageNetV2Dir --> ImageNetV2Class
    ImageNetADir --> ImageNetAClass
    ImageNetRDir --> ImageNetRClass
    SketchDir --> SketchClass
    ObjectNetDir --> ObjectNetClass
    
    ImageNetClass --> InDist
    ImageNetV2Class --> OODRobust
    ImageNetAClass --> OODRobust
    ImageNetRClass --> OODRobust
    SketchClass --> Abstract
    ObjectNetClass --> RealWorld
```

Sources: [datasets.md:1-69](), [datasets/__init__.py:1-9]()

## Dataset Categories and Evaluation Purpose

The dataset management system organizes datasets into specific evaluation categories, each serving a distinct purpose in assessing model performance and robustness.

| Dataset | Type | Purpose | Classes | Source |
|---------|------|---------|---------|---------|
| ImageNet | In-distribution | Base performance evaluation | 1000 | image-net.org |
| ImageNetV2 | OOD Robustness | Distribution shift testing | 1000 | Matched frequency variant |
| ImageNet-A | OOD Robustness | Adversarial examples | 200 | Natural adversarial examples |
| ImageNet-R | OOD Robustness | Renditions testing | 200 | Artistic renditions |
| ImageNet Sketch | Abstract | Sketch representations | 1000 | Hand-drawn sketches |
| ObjectNet | Real-world | Real-world bias testing | Variable | Unbiased real-world images |

Sources: [datasets.md:10-51]()

## Dataset Classes Implementation Structure

The Python dataset classes provide a unified interface for accessing different evaluation datasets, with specialized handling for class mappings and validation sets.

### Dataset Class Hierarchy

```mermaid
graph TB
    subgraph "datasets/__init__.py"
        InitFile["from .imagenet import *<br/>from .imagenetv2 import ImageNetV2<br/>from .imagenet_a import ImageNetAValClasses, ImageNetA<br/>from .imagenet_r import ImageNetRValClasses, ImageNetR<br/>from .objectnet import ObjectNetValClasses, ObjectNet<br/>from .imagenet_sketch import ImageNetSketch"]
    end
    
    subgraph "Base Implementations"
        ImageNetModule["imagenet.py<br/>Base ImageNet classes"]
        ImageNetV2Module["imagenetv2.py<br/>ImageNetV2 class"]
        ImageNetAModule["imagenet_a.py<br/>ImageNetA, ImageNetAValClasses"]
        ImageNetRModule["imagenet_r.py<br/>ImageNetR, ImageNetRValClasses"]
        ObjectNetModule["objectnet.py<br/>ObjectNet, ObjectNetValClasses"]
        SketchModule["imagenet_sketch.py<br/>ImageNetSketch class"]
    end
    
    subgraph "Class Categories"
        BaseClasses["Base Dataset Classes<br/>Standard PyTorch Dataset interface"]
        ValClasses["Validation Class Mappings<br/>*ValClasses for class subset handling"]
    end
    
    InitFile --> ImageNetModule
    InitFile --> ImageNetV2Module
    InitFile --> ImageNetAModule
    InitFile --> ImageNetRModule
    InitFile --> ObjectNetModule
    InitFile --> SketchModule
    
    ImageNetAModule --> ValClasses
    ImageNetRModule --> ValClasses
    ObjectNetModule --> ValClasses
    
    ImageNetModule --> BaseClasses
    ImageNetV2Module --> BaseClasses
    ImageNetAModule --> BaseClasses
    ImageNetRModule --> BaseClasses
    ObjectNetModule --> BaseClasses
    SketchModule --> BaseClasses
```

Sources: [datasets/__init__.py:1-9]()

## Data Acquisition Workflow

The dataset acquisition process follows a standardized workflow documented in the datasets configuration file, with specific download commands and directory structure requirements.

### Acquisition Process Flow

```mermaid
flowchart TD
    subgraph "Setup Phase"
        ExportData["export DATA_LOCATION=~/data<br/>cd $DATA_LOCATION"]
    end
    
    subgraph "Download Commands"
        WgetA["wget imagenet-a.tar<br/>tar xvf imagenet-a.tar"]
        WgetR["wget imagenet-r.tar<br/>tar xvf imagenet-r.tar"]
        WgetV2["wget imagenetv2-matched-frequency.tar.gz<br/>tar -xvf imagenetv2-matched-frequency.tar.gz"]
        WgetObj["wget objectnet-1.0.zip<br/>unzip objectnet-1.0.zip"]
        ManualSketch["Manual download:<br/>Google Drive or Kaggle"]
        ManualImageNet["Manual download:<br/>image-net.org"]
    end
    
    subgraph "Verification"
        LSCheck["ls command verification:<br/>imagenet/, imagenetv2-matched-frequency-format-val/,<br/>imagenet-r/, imagenet-a/, sketch/, objectnet-1.0/"]
    end
    
    ExportData --> WgetA
    ExportData --> WgetR
    ExportData --> WgetV2
    ExportData --> WgetObj
    ExportData --> ManualSketch
    ExportData --> ManualImageNet
    
    WgetA --> LSCheck
    WgetR --> LSCheck
    WgetV2 --> LSCheck
    WgetObj --> LSCheck
    ManualSketch --> LSCheck
    ManualImageNet --> LSCheck
```

Sources: [datasets.md:3-69]()

## Directory Structure and Organization

The dataset management system expects a specific directory structure under the `DATA_LOCATION` environment variable, with standardized naming conventions for each dataset.

### Expected Directory Layout

```mermaid
graph TB
    subgraph "DATA_LOCATION (~data/)"
        Root["DATA_LOCATION/"]
        
        subgraph "ImageNet Variants"
            ImageNet["imagenet/<br/>├── train/<br/>└── val/"]
            ImageNetV2["imagenetv2-matched-frequency-format-val/"]
            ImageNetA["imagenet-a/"]
            ImageNetR["imagenet-r/"]
            Sketch["sketch/<br/>(imagenet-sketch)"]
        end
        
        subgraph "Other Datasets"
            ObjectNet["objectnet-1.0/<br/>├── images/<br/>├── mappings/<br/>└── metadata/"]
        end
        
        Root --> ImageNet
        Root --> ImageNetV2
        Root --> ImageNetA
        Root --> ImageNetR
        Root --> Sketch
        Root --> ObjectNet
    end
```

The directory structure follows specific naming conventions required by the dataset classes, with `DATA_LOCATION` serving as the root directory for all evaluation datasets.

Sources: [datasets.md:55-68]()

---

