<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/litepose · page 5 User Guide · fetched 2026-11-22 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nano_demo/README.md](nano_demo/README.md)
- [nano_demo/core/__init__.py](nano_demo/core/__init__.py)

</details>



This document provides practical instructions for using the LitePose system, covering both research and deployment workflows. It serves as the primary entry point for users who want to train LitePose models or deploy them on edge devices.

For detailed step-by-step training procedures, see [Training Workflow](#5.1). For deployment and inference procedures, see [Running Inference](#5.2).

## System Overview

LitePose provides two distinct user workflows: a research/training pipeline for developing efficient pose estimation models, and a deployment pipeline for running inference on edge devices. The system is designed to support the complete lifecycle from model development to production deployment.

### User Interaction Architecture

```mermaid
graph TB
    subgraph "Research Workflow"
        A["User"] --> B["dist_train.py"]
        A --> C["weight_transfer.py"] 
        A --> D["valid.py"]
        
        B --> E["supermobile.yaml"]
        B --> F["mobile.yaml"]
        C --> G["search-XS.json"]
        C --> H["search-S.json"]
        C --> I["search-M.json"]
        C --> J["search-L.json"]
        
        D --> K["Model Checkpoints"]
    end
    
    subgraph "Deployment Workflow"
        A --> L["nano_demo/start.py"]
        L --> M["core/__init__.py"]
        M --> N["cfg.pkl"]
        M --> O["lite_pose_nano.tar"]
        
        P["TVM Compilation"] --> O
        K --> P
    end
    
    subgraph "Configuration System"
        Q["YAML Configs"] --> E
        Q --> F
        R["JSON Configs"] --> G
        R --> H
        R --> I  
        R --> J
        S["Pickle Config"] --> N
    end
    
    style B fill:#e1f5fe
    style L fill:#e8f5e8
    style A fill:#fff3e0
```

**User Interaction Flow with Code Entities**

Sources: [README.md:110-170](), [nano_demo/README.md:1-75](), [nano_demo/core/__init__.py:83-117]()

### System Component Organization

```mermaid
graph LR
    subgraph "Entry Points"
        A["dist_train.py"] 
        B["weight_transfer.py"]
        C["valid.py"]
        D["nano_demo/start.py"]
    end
    
    subgraph "Configuration Files"
        E["experiments/crowd_pose/mobilenet/supermobile.yaml"]
        F["experiments/crowd_pose/mobilenet/mobile.yaml"] 
        G["mobile_configs/search-*.json"]
        H["nano_demo/cfg.pkl"]
    end
    
    subgraph "Core Processing"
        I["arch_manager.py"]
        J["nano_demo/core/__init__.py"]
        K["fast_utils/group.py"]
        L["core/inference.py"]
    end
    
    subgraph "Model Assets"
        M["checkpoints/*.pth"]
        N["checkpoints/lite_pose_nano.tar"]
    end
    
    A --> E
    A --> F
    B --> E
    B --> G
    C --> F
    C --> G
    D --> H
    
    A --> I
    D --> J
    J --> K
    J --> L
    
    B --> M
    C --> M
    J --> N
    
    style A fill:#e1f5fe
    style D fill:#e8f5e8
    style I fill:#f3e5f5
    style J fill:#f3e5f5
```

**Code Entity Relationships and File Organization**

Sources: [README.md:136-170](), [nano_demo/core/__init__.py:1-117]()

## Prerequisites

The LitePose system has different requirements for training versus deployment workflows:

### Training Prerequisites

| Component | Installation | Purpose |
|-----------|-------------|---------|
| PyTorch | `pip install -r requirements.txt` | Deep learning framework |
| COCOAPI | Follow [Official HigherHRNet Repository](https://github.com/HRNet/HigherHRNet-Human-Pose-Estimation) | COCO dataset handling |
| CrowdPoseAPI | Follow [Official HigherHRNet Repository](https://github.com/HRNet/HigherHRNet-Human-Pose-Estimation) | CrowdPose dataset handling |

### Deployment Prerequisites (Jetson Nano)

| Component | Installation Command | Purpose |
|-----------|---------------------|---------|
| PyTorch (ARM64) | `pip3 install torch-1.9.0-cp36-cp36m-linux_aarch64.whl` | Neural network inference |
| TorchVision | Manual compilation from source | Image preprocessing |
| Apache TVM | Manual compilation with CUDA support | Model compilation and optimization |
| Dependencies | `pip3 install munkres wget yacs` | Supporting libraries |

Sources: [README.md:119-127](), [nano_demo/README.md:8-69]()

## Configuration Management

LitePose uses a hierarchical configuration system with different file formats for different purposes:

### YAML Configuration Files

The system uses YAML files for training configuration:

- **`experiments/crowd_pose/mobilenet/supermobile.yaml`**: Super-net training configuration
- **`experiments/crowd_pose/mobilenet/mobile.yaml`**: Architecture-specific training configuration

These files control dataset paths, training hyperparameters, model architecture settings, and evaluation parameters.

### JSON Architecture Specifications

Architecture-specific configurations are stored in JSON format:

- **`mobile_configs/search-XS.json`**: Extra-small model architecture (1.2G MACs)
- **`mobile_configs/search-S.json`**: Small model architecture (5.0G MACs)  
- **`mobile_configs/search-M.json`**: Medium model architecture (7.8G MACs)
- **`mobile_configs/search-L.json`**: Large model architecture (13.7G MACs)

### Deployment Configuration

The deployment system uses a pickled configuration file:

- **`nano_demo/cfg.pkl`**: Runtime configuration for edge deployment, loaded via [nano_demo/core/__init__.py:106-116]()

Sources: [README.md:136-170](), [nano_demo/core/__init__.py:106-116]()

## Training Workflow Overview

The training process follows a three-stage pipeline designed for neural architecture search:

1. **Super-net Training**: Train a large search space using `dist_train.py` with `supermobile.yaml`
2. **Weight Transfer**: Extract specific architectures using `weight_transfer.py` and architecture JSON files
3. **Architecture-Specific Training**: Fine-tune extracted models using `dist_train.py` with `mobile.yaml`

Each stage produces model checkpoints that can be evaluated using `valid.py`. The process supports both COCO and CrowdPose datasets.

For detailed instructions, see [Training Workflow](#5.1).

Sources: [README.md:134-161]()

## Inference and Deployment Overview

The deployment system is built around the `nano_demo` module, which provides real-time pose estimation on Jetson Nano:

1. **Environment Setup**: Install PyTorch, TVM, and dependencies on target hardware
2. **Model Loading**: Automatically download and load TVM-compiled model via [nano_demo/core/__init__.py:83-103]()
3. **Real-time Processing**: Process camera input through multi-scale inference pipeline via [nano_demo/core/__init__.py:35-81]()
4. **Visualization**: Display annotated pose estimation results

The system uses TVM compilation to optimize models for edge hardware, achieving latencies from 22ms (XS) to 330ms (L) on different platforms.

For detailed deployment procedures, see [Running Inference](#5.2).

Sources: [nano_demo/README.md:1-75](), [nano_demo/core/__init__.py:35-103]()

## Data Preparation

### Dataset Requirements

| Dataset | Download Source | Usage |
|---------|----------------|--------|
| COCO 2017 | [COCO download](http://cocodataset.org/#download) | Train/Val needed for training and evaluation |
| CrowdPose | [CrowdPose download](https://github.com/Jeff-sjtu/CrowdPose#dataset) | Train/Val for training and evaluation |

Data arrangement should follow the structure specified in the [Official HigherHRNet Repository](https://github.com/HRNet/HigherHRNet-Human-Pose-Estimation).

### Pre-trained Checkpoints

Pre-trained models are available for bootstrap training:

- **[COCO-Pretrain](https://drive.google.com/file/d/18WOtQ6yi-pn69bAOeYojXMI7l8sZZG3p/view?usp=sharing)**: Initial weights for COCO training
- **[CrowdPose-Pretrain](https://drive.google.com/file/d/1fojt0DJA5WPg3IqdkGTpyOps4mdxpGn9/view?usp=sharing)**: Initial weights for CrowdPose training

Sources: [README.md:128-175]()

## Model Performance Summary

The LitePose system provides four model variants with different efficiency-accuracy trade-offs:

| Model | MACs | COCO mAP | CrowdPose mAP | Nano Latency | Mobile Latency |
|-------|------|----------|---------------|--------------|----------------|
| LitePose-Auto-L | 13.7G | 62.5 | 61.9 | 330ms | 289ms |
| LitePose-Auto-M | 7.8G | 59.8 | 59.9 | 144ms | 97ms |
| LitePose-Auto-S | 5.0G | 56.8 | 58.3 | 97ms | 76ms |
| LitePose-Auto-XS | 1.2G | 40.6 | 49.4 | 22ms | 27ms |

This enables users to select the appropriate model variant based on their deployment constraints and accuracy requirements.

Sources: [README.md:14-108](), [README.md:180-229]()

---

