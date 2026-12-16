<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/litepose · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive technical overview of the LitePose system, an efficient architecture for real-time multi-person pose estimation on edge devices. LitePose addresses the computational challenges of deploying state-of-the-art pose estimation models on resource-constrained hardware through innovative architectural design and a complete training-to-deployment pipeline.

For detailed training procedures, see [Training System](#3). For deployment instructions and edge inference details, see [Edge Deployment](#4). For hands-on usage guides, see [User Guide](#5).

## System Purpose and Goals

LitePose is designed to solve the fundamental challenge of running high-accuracy pose estimation models on edge devices with limited computational resources. Traditional models like HRNet require over 150 GMACs per frame, making real-time deployment impractical on mobile and embedded platforms.

The system achieves efficiency through three core innovations:
- **Single-branch architecture** that eliminates redundant high-resolution branches
- **Fusion Deconv Head** for scale-aware feature fusion with low overhead
- **Large Kernel Convolutions** that improve model capacity while maintaining computational efficiency

## Architecture Overview

The LitePose system consists of two primary subsystems that work together to enable efficient pose estimation from research to deployment:

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Research System"
        A[arch_manager.py] --> B[supermobile.yaml]
        B --> C[dist_train.py]
        C --> D[weight_transfer.py]
        D --> E[mobile.yaml]
        E --> F[valid.py]
    end
    
    subgraph "Model Variants"
        G["LitePose-Auto-L<br/>13.7G MACs"]
        H["LitePose-Auto-M<br/>7.8G MACs"]
        I["LitePose-Auto-S<br/>5.0G MACs"]
        J["LitePose-Auto-XS<br/>1.2G MACs"]
    end
    
    subgraph "Deployment System"
        K[nano_demo/core] --> L[start.py]
        M[lite_pose_nano.tar] --> K
    end
    
    subgraph "Configuration Management"
        N["search-L.json"]
        O["search-M.json"]
        P["search-S.json"]
        Q["search-XS.json"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
    
    N --> G
    O --> H
    P --> I
    Q --> J
    
    G --> M
    H --> M
    I --> M
    J --> M
```

Sources: [README.md:138-160](), [README.md:188-228]()

### Core Components

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **Architecture Manager** | Defines searchable model space | `arch_manager.py` |
| **Training Pipeline** | Super-net training and model extraction | `dist_train.py`, `weight_transfer.py` |
| **Configuration System** | Model specifications and training parameters | `supermobile.yaml`, `mobile.yaml`, `search-*.json` |
| **Validation System** | Model evaluation and performance measurement | `valid.py` |
| **Deployment Runtime** | Edge inference and real-time processing | `nano_demo/core/`, `start.py` |

## Model Family Characteristics

LitePose provides four model variants that offer different trade-offs between accuracy and computational efficiency:

### Performance Comparison

| Model | MACs (G) | CrowdPose mAP | COCO mAP | Jetson Nano Latency (ms) |
|-------|----------|---------------|----------|--------------------------|
| LitePose-Auto-L | 13.7 | 61.9 | 62.5 | 330 |
| LitePose-Auto-M | 7.8 | 59.9 | 59.8 | 144 |
| LitePose-Auto-S | 5.0 | 58.3 | 56.8 | 97 |
| LitePose-Auto-XS | 1.2 | 49.5 | 40.6 | 22 |

Sources: [README.md:188-228]()

### Training to Deployment Flow

```mermaid
flowchart LR
    subgraph "Training Phase"
        A[dist_train.py] --> B["supermobile.yaml<br/>Super-net Training"]
        B --> C[weight_transfer.py]
        C --> D["mobile.yaml<br/>Architecture-specific Training"]
    end
    
    subgraph "Model Selection"
        E["search-L.json"]
        F["search-M.json"]
        G["search-S.json"]
        H["search-XS.json"]
    end
    
    subgraph "Deployment"
        I[Model Checkpoints] --> J[TVM Compilation]
        J --> K[lite_pose_nano.tar]
        K --> L["nano_demo/start.py"]
    end
    
    C --> E
    C --> F
    C --> G
    C --> H
    
    E --> I
    F --> I
    G --> I
    H --> I
```

Sources: [README.md:136-160]()

## Key Technical Innovations

### Single-Branch Design
Unlike traditional multi-branch architectures (HRNet), LitePose uses a single-branch design that eliminates computational redundancy while maintaining performance. This design emerges from gradual shrinking experiments that revealed high-resolution branches are redundant in low-computation regions.

### Fusion Deconv Head
The Fusion Deconv Head enables efficient multi-scale feature fusion without the overhead of maintaining multiple resolution streams throughout the entire network. This component is critical for preserving spatial resolution needed for accurate keypoint localization.

### Large Kernel Convolutions
LitePose incorporates large kernel convolutions (up to 7×7) that significantly expand the receptive field while maintaining computational efficiency. With only 25% computation increment, 7×7 kernels achieve +14.0 mAP improvement over 3×3 kernels on CrowdPose.

Sources: [README.md:9]()

## Framework Integration

The system integrates multiple frameworks across the research-to-deployment pipeline:

### Framework Stack

```mermaid
graph TB
    subgraph "Development Frameworks"
        A[PyTorch] --> B["Training Scripts<br/>dist_train.py, valid.py"]
        C[YACS] --> D["Configuration Management<br/>YAML/JSON configs"]
        E["COCOAPI/CrowdPoseAPI"] --> F["Dataset Processing"]
    end
    
    subgraph "Deployment Frameworks"
        G[Apache TVM] --> H["Model Compilation<br/>lite_pose_nano.tar"]
        I[CUDA Runtime] --> J["GPU Acceleration"]
        K["ARM Optimization"] --> L["CPU Efficiency"]
    end
    
    subgraph "Edge Runtime"
        M["TVM Graph Executor"] --> N["Real-time Inference<br/>nano_demo/core"]
        O["Multi-scale Processing"] --> P["Pose Visualization"]
    end
    
    B --> G
    H --> M
    J --> M
    L --> M
    N --> O
```

Sources: [README.md:121-126]()

## Deployment Targets and Performance

LitePose supports deployment across a range of hardware platforms with varying computational constraints:

### Hardware Performance Matrix

| Platform | LitePose-XS | LitePose-S | LitePose-M | LitePose-L |
|----------|-------------|------------|------------|------------|
| **Jetson Nano** | 22ms | 97ms | 144ms | 330ms |
| **Mobile ARM** | 27ms | 76ms | 97ms | 289ms |
| **Raspberry Pi** | 109ms | 420ms | 588ms | 1414ms |

The nano_demo system provides a complete reference implementation for Jetson Nano deployment, including environment setup, TVM integration, and real-time processing capabilities.

Sources: [README.md:30-61](), [README.md:79-105]()

This overview establishes the foundation for understanding LitePose's architecture, training system, and deployment capabilities. Each component is covered in detail in the subsequent sections of this documentation.

---

