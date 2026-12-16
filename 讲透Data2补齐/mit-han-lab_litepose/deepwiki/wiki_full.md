# Page: Overview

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

# Page: LitePose Architecture

# LitePose Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a detailed technical overview of the LitePose architecture, focusing on the core innovations that enable efficient pose estimation on edge devices. The architecture introduces three key design principles: single-branch design, Fusion Deconv Head, and Large Kernel Convolutions, all derived from experimental findings about redundancy in high-resolution multi-branch networks.

For information about the training pipeline and model variants, see [Training System](#3). For deployment implementation details, see [Edge Deployment](#4).

## Core Architectural Innovations

### Single-Branch Design Philosophy

LitePose departs from the traditional multi-branch HRNet architecture by adopting a single-branch design. This architectural shift is based on experimental evidence showing that high-resolution branches in HRNet become redundant in low-computation scenarios.

```mermaid
graph TD
    subgraph "Traditional HRNet Multi-Branch"
        A1["High-Res Branch<br/>HR-32"] --> F1["Feature Fusion"]
        A2["Medium-Res Branch<br/>HR-64"] --> F1
        A3["Low-Res Branch<br/>HR-128"] --> F1
        A4["Lowest-Res Branch<br/>HR-256"] --> F1
        F1 --> O1["Multi-Scale Output"]
    end
    
    subgraph "LitePose Single-Branch"
        B1["Single Backbone<br/>Efficient Feature Extraction"] --> B2["Fusion Deconv Head<br/>Scale-Aware Processing"]
        B2 --> O2["Efficient Output"]
    end
    
    A1 -.-> |"Redundant in<br/>low-compute region"| B1
    A2 -.-> |"Consolidated into<br/>single branch"| B1
    A3 -.-> B1
    A4 -.-> B1
```

The single-branch approach reduces computational overhead while maintaining performance through strategic feature fusion and large kernel convolutions.

**Sources: README.md:7-9**

### Fusion Deconv Head Architecture

The Fusion Deconv Head replaces the redundant high-resolution branches with a lightweight scale-aware feature fusion mechanism. This component enables multi-scale processing without the computational overhead of maintaining multiple resolution branches throughout the network.

```mermaid
graph TD
    subgraph "Fusion Deconv Head Processing"
        I["Single-Branch Features"] --> D1["Deconv Layer 1<br/>Upsampling"]
        D1 --> D2["Deconv Layer 2<br/>Feature Refinement"]
        D2 --> D3["Deconv Layer 3<br/>Final Resolution"]
        
        I --> F["Scale-Aware Fusion<br/>Multi-Scale Integration"]
        D1 --> F
        D2 --> F
        D3 --> F
        
        F --> H["Heatmap Generation<br/>Pose Estimation Output"]
    end
    
    subgraph "Key Benefits"
        B1["Low Computational Overhead"]
        B2["Scale-Aware Feature Fusion"]
        B3["Efficient Upsampling"]
    end
    
    F --> B1
    F --> B2
    F --> B3
```

The Fusion Deconv Head maintains the benefits of multi-scale processing while eliminating the redundancy identified in traditional high-resolution branches.

**Sources: README.md:7-9**

### Large Kernel Convolution Integration

Large Kernel Convolutions represent a critical architectural enhancement that significantly improves model capacity and receptive field while maintaining computational efficiency. The architecture incorporates kernels larger than the traditional 3×3 convolutions.

```mermaid
graph LR
    subgraph "Kernel Size Impact Analysis"
        K1["3x3 Kernels<br/>Baseline Performance"]
        K2["7x7 Kernels<br/>+14.0 mAP improvement<br/>+25% computation"]
        
        K1 --> |"Receptive Field<br/>Expansion"| K2
        K1 --> |"Capacity<br/>Enhancement"| K2
    end
    
    subgraph "Implementation Benefits"
        B1["Improved Receptive Field<br/>Better Context Capture"]
        B2["Enhanced Model Capacity<br/>Better Feature Learning"]
        B3["Efficient Computation<br/>Minimal Overhead"]
    end
    
    K2 --> B1
    K2 --> B2
    K2 --> B3
```

The large kernel design achieves substantial performance improvements with minimal computational cost increase, demonstrating superior efficiency compared to traditional approaches.

**Sources: README.md:7-9**

## Gradual Shrinking Experimental Findings

The LitePose architecture is grounded in experimental research that revealed fundamental insights about network redundancy in resource-constrained scenarios.

### Experimental Methodology

```mermaid
graph TD
    subgraph "Gradual Shrinking Experiment Process"
        E1["HRNet Baseline<br/>Multi-Branch Architecture"] --> E2["Progressive Branch Removal<br/>High-Resolution First"]
        E2 --> E3["Performance Measurement<br/>mAP vs Computational Cost"]
        E3 --> E4["Redundancy Analysis<br/>Branch Importance Ranking"]
        E4 --> E5["Architecture Optimization<br/>Single-Branch Design"]
    end
    
    subgraph "Key Findings"
        F1["High-Resolution Branches<br/>Redundant in Low-Compute Region"]
        F2["Single-Branch Efficiency<br/>Better Performance per MAC"]
        F3["Feature Fusion Importance<br/>Scale-Aware Processing Critical"]
    end
    
    E4 --> F1
    E5 --> F2
    E2 --> F3
```

These experiments demonstrated that removing high-resolution branches actually improves both efficiency and performance in resource-constrained scenarios.

**Sources: README.md:7-9**

## Architecture Search Space and Variants

The LitePose architecture supports multiple model variants through a configurable search space managed by the architecture definition system.

### Model Variant Specifications

| Model Variant | MACs | mAP (CrowdPose) | Key Characteristics |
|---------------|------|-----------------|-------------------|
| LitePose-Auto-L | 13.7G | 61.9 | High-performance variant |
| LitePose-Auto-M | 7.8G | 59.9 | Balanced efficiency-performance |
| LitePose-Auto-S | 5.0G | 58.3 | Efficiency-focused |
| LitePose-Auto-XS | 1.2G | 49.5 | Ultra-efficient edge deployment |

### Architecture Configuration System

```mermaid
graph TD
    subgraph "Architecture Management System"
        AM["arch_manager.py<br/>Search Space Definition"] --> SC["Super-net Configuration<br/>supermobile.yaml"]
        AM --> VC["Variant Configurations<br/>search-L.json, search-M.json<br/>search-S.json, search-XS.json"]
        
        SC --> ST["Super-net Training<br/>dist_train.py"]
        VC --> WT["Weight Transfer<br/>weight_transfer.py"]
        WT --> NT["Normal Training<br/>Architecture-Specific"]
        
        NT --> V["Model Validation<br/>valid.py"]
    end
    
    subgraph "Configuration Parameters"
        CP1["Network Depth"]
        CP2["Channel Widths"]
        CP3["Kernel Sizes"]
        CP4["Resolution Settings"]
    end
    
    VC --> CP1
    VC --> CP2
    VC --> CP3
    VC --> CP4
```

The architecture search system enables systematic exploration of the design space while maintaining the core single-branch, Fusion Deconv Head, and Large Kernel Convolution principles.

**Sources: README.md:136-160**

## Implementation Mapping

### Core Components in Codebase

The LitePose architecture is implemented through several key components that map directly to the architectural innovations:

```mermaid
graph TD
    subgraph "Architecture Implementation"
        AS["arch_manager.py<br/>Architecture Search Space<br/>Single-Branch Definition"]
        
        TC["Training Configuration<br/>supermobile.yaml<br/>mobile.yaml"]
        
        MC["Model Configurations<br/>search-XS.json<br/>search-S.json<br/>search-M.json<br/>search-L.json"]
        
        WT["weight_transfer.py<br/>Sub-network Extraction<br/>Architecture-Specific Weights"]
        
        DT["dist_train.py<br/>Super-net Training<br/>Multi-GPU Support"]
        
        V["valid.py<br/>Model Validation<br/>Performance Evaluation"]
    end
    
    AS --> TC
    AS --> MC
    TC --> DT
    MC --> WT
    WT --> DT
    DT --> V
    MC --> V
```

### Training Pipeline Integration

The architecture integrates with a sophisticated training system that supports both super-net training and architecture-specific model extraction:

1. **Super-net Training**: Uses `dist_train.py` with `supermobile.yaml` configuration
2. **Weight Transfer**: Employs `weight_transfer.py` to extract specific architectures
3. **Architecture-Specific Training**: Fine-tunes extracted models using variant-specific configurations
4. **Validation**: Evaluates performance using `valid.py` with architecture configurations

**Sources: README.md:136-168**

The LitePose architecture represents a fundamental shift from traditional multi-branch pose estimation networks, achieving superior efficiency through single-branch design, strategic feature fusion, and large kernel convolutions. The experimental foundation and configurable implementation enable deployment across diverse computational constraints while maintaining high pose estimation accuracy.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The LitePose training system implements a multi-stage neural architecture search and training pipeline that enables efficient pose estimation model development. This system encompasses super-net training for architecture exploration, weight transfer mechanisms, and specialized training workflows for different model variants. The training system produces the LitePose model family (Auto-L, Auto-M, Auto-S, Auto-XS) with varying computational costs and performance characteristics.

For specific training workflows and procedures, see [Training Workflow](#5.1). For deployment and inference procedures, see [Edge Deployment](#4).

## Training System Architecture

The LitePose training system follows a three-stage approach: super-net training, weight transfer, and architecture-specific training. This design allows efficient exploration of the architecture search space while minimizing computational overhead.

```mermaid
flowchart TB
    subgraph "Stage 1: Super-net Training"
        A["`dist_train.py`"]
        B["`supermobile.yaml`"]
        C["`arch_manager.py`"]
        D["`Super-net Checkpoint`"]
        
        A --> D
        B --> A
        C --> A
    end
    
    subgraph "Stage 2: Weight Transfer"
        E["`weight_transfer.py`"]
        F["`search-XS.json
        search-S.json
        search-M.json
        search-L.json`"]
        G["`Extracted Model Weights`"]
        
        D --> E
        F --> E
        E --> G
    end
    
    subgraph "Stage 3: Specific Training"
        H["`dist_train.py`"]
        I["`mobile.yaml`"]
        J["`Final Model Checkpoints`"]
        
        G --> H
        F --> H
        I --> H
        H --> J
    end
    
    subgraph "Evaluation Pipeline"
        K["`valid.py`"]
        L["`Performance Metrics`"]
        
        J --> K
        K --> L
    end
```

**Training System Component Mapping**

Sources: [README.md:134-160]()

## Multi-Stage Training Pipeline

The training pipeline implements a systematic approach to neural architecture search and model optimization through three distinct phases.

### Super-net Training Phase

The super-net training phase creates a unified model that encompasses the entire architecture search space defined in `arch_manager.py`. This approach enables efficient exploration of different architectural configurations within a single training run.

```mermaid
graph TB
    subgraph "Super-net Components"
        A["`arch_manager.py`"]
        B["`Search Space Definition`"]
        C["`Architecture Sampling`"]
        
        A --> B
        B --> C
    end
    
    subgraph "Training Configuration"
        D["`supermobile.yaml`"]
        E["`Dataset Configuration`"]
        F["`Training Parameters`"]
        G["`Optimization Settings`"]
        
        D --> E
        D --> F
        D --> G
    end
    
    subgraph "Training Execution"
        H["`dist_train.py`"]
        I["`Distributed Training`"]
        J["`Super-net Weights`"]
        
        C --> H
        E --> H
        F --> H
        G --> H
        H --> I
        I --> J
    end
```

**Super-net Training Architecture**

The super-net contains shared weights that can be selectively activated to represent different architectural configurations, enabling efficient architecture search without training each variant from scratch.

Sources: [README.md:136-142]()

### Weight Transfer Mechanism

The weight transfer mechanism extracts architecture-specific weights from the trained super-net, creating specialized models for each target configuration.

```mermaid
flowchart LR
    subgraph "Super-net Checkpoint"
        A["`Shared Weights`"]
        B["`Architecture Configurations`"]
    end
    
    subgraph "Architecture Specifications"
        C["`search-L.json
        13.7G MACs`"]
        D["`search-M.json
        7.8G MACs`"]
        E["`search-S.json
        5.0G MACs`"]
        F["`search-XS.json
        1.2G MACs`"]
    end
    
    subgraph "Weight Extraction"
        G["`weight_transfer.py`"]
        H["`Model-specific Weights`"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G
    G --> H
```

**Weight Transfer Process for Model Variants**

Sources: [README.md:144-150]()

## Model Family Configuration

The LitePose model family provides four distinct variants optimized for different computational constraints and performance requirements.

| Model Variant | MACs | COCO mAP | CrowdPose mAP | Target Hardware |
|---------------|------|----------|---------------|-----------------|
| LitePose-Auto-L | 13.7G | 62.5 | 61.9 | Server/High-end Edge |
| LitePose-Auto-M | 7.8G | 59.8 | 59.9 | Mid-range Edge |
| LitePose-Auto-S | 5.0G | 56.8 | 58.3 | Mobile/IoT |
| LitePose-Auto-XS | 1.2G | 40.6 | 49.5 | Ultra-low Power |

### Architecture Configuration System

Each model variant is defined through JSON configuration files that specify the architectural parameters for different network components.

```mermaid
graph TB
    subgraph "Configuration Files"
        A["`search-L.json`"]
        B["`search-M.json`"]
        C["`search-S.json`"]
        D["`search-XS.json`"]
    end
    
    subgraph "Architecture Parameters"
        E["`Channel Dimensions`"]
        F["`Layer Configurations`"]
        G["`Fusion Deconv Settings`"]
        H["`Kernel Size Selections`"]
    end
    
    subgraph "Training Configuration"
        I["`mobile.yaml`"]
        J["`Resolution Settings`"]
        K["`Dataset Paths`"]
        L["`Training Hyperparameters`"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
```

**Configuration System Hierarchy**

Sources: [README.md:152-160](), [README.md:180-229]()

## Training System Components

### Core Training Scripts

The training system utilizes several key Python scripts that handle different aspects of the training pipeline:

- **`dist_train.py`**: Primary distributed training script supporting both super-net and architecture-specific training modes
- **`weight_transfer.py`**: Extracts sub-network weights from trained super-nets based on architecture specifications  
- **`valid.py`**: Evaluation script for validating model performance on test datasets
- **`arch_manager.py`**: Defines the searchable architecture space for super-net training

### Configuration Management

The system employs a two-tier configuration approach:

**YAML Configuration Files**:
- **`supermobile.yaml`**: Super-net training configuration with search space parameters
- **`mobile.yaml`**: Architecture-specific training configuration for final model training

**JSON Architecture Files**:
- **`search-*.json`**: Architecture specifications defining layer configurations, channel dimensions, and network topology for each model variant

```mermaid
graph LR
    subgraph "Training Modes"
        A["`Super-net Training Mode`"]
        B["`Architecture-specific Training Mode`"]
    end
    
    subgraph "Configuration Input"
        C["`supermobile.yaml + arch_manager.py`"]
        D["`mobile.yaml + search-*.json`"]
    end
    
    subgraph "Training Execution"
        E["`dist_train.py --cfg supermobile.yaml`"]
        F["`dist_train.py --cfg mobile.yaml --superconfig search-*.json`"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> F
```

**Training Mode Configuration Mapping**

Sources: [README.md:134-160]()

## Dataset Integration

The training system supports both COCO and CrowdPose datasets for multi-person pose estimation training and evaluation. Dataset integration follows the configuration patterns established by the HigherHRNet framework.

**Supported Datasets**:
- **COCO 2017**: Train/Val splits for standard pose estimation benchmarking
- **CrowdPose**: Specialized dataset for crowded scene pose estimation

The dataset configuration is managed through the YAML files, with paths and preprocessing parameters specified in the training configuration files.

Sources: [README.md:128-133]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the multi-stage training process used in LitePose, including super-net training, weight transfer, and architecture-specific training. The training pipeline enables efficient exploration of the neural architecture search space while minimizing computational overhead through a progressive training approach.

For information about the specific model variants produced by this pipeline, see [Model Family](#3.2). For details about the configuration files that control this pipeline, see [Configuration System](#3.3).

## Training Pipeline Overview

The LitePose training system implements a three-stage approach that efficiently produces multiple model variants from a single super-net training process. This approach significantly reduces the computational cost compared to training each architecture variant independently.

### Multi-Stage Training Architecture

```mermaid
flowchart TD
    subgraph "Stage 1: Super-net Training"
        A["`dist_train.py
        --cfg supermobile.yaml`"]
        B["`arch_manager.py
        SearchSpace Definition`"]
        C["`Supernet Checkpoint
        (All Architectures)`"]
    end
    
    subgraph "Stage 2: Weight Transfer"
        D["`weight_transfer.py
        Subnet Extraction`"]
        E["`search-XS.json
        search-S.json
        search-M.json
        search-L.json`"]
        F["`Architecture-Specific
        Checkpoints`"]
    end
    
    subgraph "Stage 3: Architecture Training"
        G["`dist_train.py
        --cfg mobile.yaml`"]
        H["`Final Model
        Checkpoints`"]
        I["`valid.py
        Performance Evaluation`"]
    end
    
    B --> A
    A --> C
    C --> D
    E --> D
    D --> F
    F --> G
    E --> G
    G --> H
    H --> I
    
    style A fill:#f9f9f9
    style D fill:#f0f8ff
    style G fill:#f5f5dc
```

**Training Pipeline Flow Diagram**

Sources: [README.md:134-160]()

## Super-net Training Stage

The first stage involves training a super-net that contains all possible architecture variants within the defined search space. This is accomplished using the `dist_train.py` script with the super-net configuration.

### Super-net Training Process

```mermaid
graph TB
    subgraph "Search Space Definition"
        A["`arch_manager.py
        defines_search_space()`"]
        B["`Architecture Parameters
        - Channel widths
        - Block depths
        - Kernel sizes`"]
    end
    
    subgraph "Super-net Training"
        C["`dist_train.py
        main()`"]
        D["`supermobile.yaml
        Configuration`"]
        E["`Dataset Loading
        COCO/CrowdPose`"]
        F["`Progressive Training
        All Sub-architectures`"]
    end
    
    subgraph "Output"
        G["`Super-net Checkpoint
        Contains All Variants`"]
    end
    
    A --> B
    B --> C
    D --> C
    E --> C
    C --> F
    F --> G
```

**Super-net Training Component Diagram**

The super-net training command:
```bash
python dist_train.py --cfg experiments/crowd_pose/mobilenet/supermobile.yaml
```

During this stage, the system trains a single network that encompasses all possible sub-architectures defined in the search space. The `arch_manager.py` module defines the searchable parameters, including channel widths, block depths, and kernel sizes that can be varied across different model variants.

Sources: [README.md:136-142](), [README.md:138]()

## Weight Transfer Process

After super-net training completes, the weight transfer stage extracts specific sub-network architectures from the trained super-net. This process uses the `weight_transfer.py` script to create architecture-specific checkpoints.

### Weight Transfer Mechanism

```mermaid
graph LR
    subgraph "Input"
        A["`Super-net Checkpoint
        (All Weights)`"]
        B["`Architecture Config
        search-XS.json
        search-S.json
        search-M.json
        search-L.json`"]
    end
    
    subgraph "Transfer Process"
        C["`weight_transfer.py
        extract_subnet()`"]
        D["`Weight Mapping
        Architecture Filtering`"]
    end
    
    subgraph "Output"
        E["`LitePose-Auto-XS
        Checkpoint`"]
        F["`LitePose-Auto-S
        Checkpoint`"]
        G["`LitePose-Auto-M
        Checkpoint`"]
        H["`LitePose-Auto-L
        Checkpoint`"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
```

**Weight Transfer Process Diagram**

The weight transfer command:
```bash
python weight_transfer.py --cfg experiments/crowd_pose/mobilenet/supermobile.yaml --superconfig mobile_configs/search-XS.json TEST.MODEL_FILE your_supernet_checkpoint_path
```

This process selectively extracts weights corresponding to specific architecture configurations (XS, S, M, L) from the comprehensive super-net checkpoint. Each variant configuration file specifies the exact architecture parameters for that model size.

Sources: [README.md:145-150]()

## Architecture-Specific Training

The final training stage fine-tunes each extracted architecture using the `dist_train.py` script with architecture-specific configurations. This stage optimizes each model variant for its specific computational constraints and performance targets.

### Architecture Training Configuration

| Stage | Configuration File | Architecture Config | Purpose |
|-------|-------------------|-------------------|---------|
| Super-net | `supermobile.yaml` | `arch_manager.py` | Train all variants simultaneously |
| Transfer | `supermobile.yaml` | `search-{SIZE}.json` | Extract specific architectures |
| Fine-tune | `mobile.yaml` | `search-{SIZE}.json` | Optimize individual variants |

The architecture-specific training command:
```bash
python dist_train.py --cfg experiments/crowd_pose/mobilenet/mobile.yaml --superconfig mobile_configs/search-XS.json
```

### Model Variant Training Flow

```mermaid
flowchart TD
    subgraph "Parallel Training Paths"
        A["`LitePose-Auto-XS
        1.2G MACs`"]
        B["`LitePose-Auto-S
        5.0G MACs`"]
        C["`LitePose-Auto-M
        7.8G MACs`"]
        D["`LitePose-Auto-L
        13.7G MACs`"]
    end
    
    subgraph "Common Training Process"
        E["`mobile.yaml
        Base Configuration`"]
        F["`dist_train.py
        Training Script`"]
        G["`Dataset Preparation
        COCO/CrowdPose`"]
    end
    
    subgraph "Evaluation"
        H["`valid.py
        Performance Assessment`"]
        I["`Model Checkpoints
        Production Ready`"]
    end
    
    E --> F
    G --> F
    F --> A
    F --> B
    F --> C
    F --> D
    
    A --> H
    B --> H
    C --> H
    D --> H
    
    H --> I
```

**Model Variant Training Flow Diagram**

Each model variant requires resolution configuration matching in the `mobile.yaml` file before training, as noted in the documentation. The training process produces optimized checkpoints for each architecture variant with their respective computational budgets and performance characteristics.

Sources: [README.md:152-160](), [README.md:156]()

## Training Script Integration

The training pipeline relies on several key Python scripts that work together to implement the multi-stage approach:

### Core Training Components

- **`dist_train.py`**: Main training script supporting both super-net and architecture-specific training modes
- **`weight_transfer.py`**: Handles extraction of sub-networks from trained super-nets  
- **`arch_manager.py`**: Defines the neural architecture search space and searchable parameters
- **`valid.py`**: Provides model evaluation and performance assessment capabilities

### Configuration Hierarchy

```mermaid
graph TD
    subgraph "Configuration Files"
        A["`supermobile.yaml
        Super-net Training`"]
        B["`mobile.yaml
        Architecture Training`"]
    end
    
    subgraph "Architecture Specifications"
        C["`search-XS.json
        Ultra-efficient: 1.2G MACs`"]
        D["`search-S.json
        Efficient: 5.0G MACs`"]
        E["`search-M.json
        Balanced: 7.8G MACs`"]
        F["`search-L.json
        High-performance: 13.7G MACs`"]
    end
    
    subgraph "Search Space"
        G["`arch_manager.py
        Defines Searchable Parameters`"]
    end
    
    A --> G
    B --> C
    B --> D
    B --> E
    B --> F
    
    G --> C
    G --> D
    G --> E
    G --> F
```

**Configuration Hierarchy Diagram**

The configuration system ensures consistency between super-net training, weight transfer, and architecture-specific training phases while allowing fine-grained control over each model variant's parameters.

Sources: [README.md:134-168](), [README.md:138](), [README.md:149](), [README.md:159]()

---

# Page: Model Family

# Model Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the LitePose model variants (L, M, S, XS) and their performance characteristics, computational costs, and trade-offs. It covers how these variants are integrated into the training system and their respective configuration files.

For details about the training pipeline that produces these model variants, see [Training Pipeline](#3.1). For information about the configuration system that controls variant selection, see [Configuration System](#3.3).

## Model Variant Overview

The LitePose system provides four distinct model variants that span a wide range of computational requirements and performance levels. Each variant is automatically discovered through the super-net training approach and represents a different point in the efficiency-accuracy trade-off space.

### LitePose Model Hierarchy

```mermaid
graph TB
    subgraph "LitePose Model Family"
        L["LitePose-Auto-L<br/>13.7-13.8G MACs<br/>High Performance"]
        M["LitePose-Auto-M<br/>7.8G MACs<br/>Balanced"]
        S["LitePose-Auto-S<br/>5.0G MACs<br/>Efficient"]
        XS["LitePose-Auto-XS<br/>1.2G MACs<br/>Ultra Efficient"]
    end
    
    subgraph "Configuration Files"
        LConfig["search-L.json<br/>(Inferred)"]
        MConfig["search-M.json<br/>(Inferred)"] 
        SConfig["search-S.json<br/>(Inferred)"]
        XSConfig["search-XS.json"]
    end
    
    subgraph "Training Checkpoints"
        LCheckpoint["LitePose-Auto-L<br/>Checkpoint"]
        MCheckpoint["LitePose-Auto-M<br/>Checkpoint"]
        SCheckpoint["LitePose-Auto-S<br/>Checkpoint"]
        XSCheckpoint["LitePose-Auto-XS<br/>Checkpoint"]
    end
    
    L --> LConfig
    M --> MConfig
    S --> SConfig
    XS --> XSConfig
    
    LConfig --> LCheckpoint
    MConfig --> MCheckpoint
    SConfig --> SCheckpoint
    XSConfig --> XSCheckpoint
```

**Sources:** [README.md:189-228]()

### Training Integration Workflow

```mermaid
flowchart LR
    subgraph "Super-net Training"
        SuperNet["supermobile.yaml<br/>Super-net Config"]
        ArchManager["arch_manager.py<br/>Search Space Definition"]
    end
    
    subgraph "Weight Transfer Process"
        WeightTransfer["weight_transfer.py<br/>Extraction Script"]
        ConfigL["search-L.json"]
        ConfigM["search-M.json"] 
        ConfigS["search-S.json"]
        ConfigXS["search-XS.json"]
    end
    
    subgraph "Specific Training"
        MobileYAML["mobile.yaml<br/>Architecture Training"]
        ModelL["LitePose-Auto-L"]
        ModelM["LitePose-Auto-M"]
        ModelS["LitePose-Auto-S"]
        ModelXS["LitePose-Auto-XS"]
    end
    
    SuperNet --> WeightTransfer
    ArchManager --> SuperNet
    
    WeightTransfer --> ConfigL
    WeightTransfer --> ConfigM
    WeightTransfer --> ConfigS
    WeightTransfer --> ConfigXS
    
    ConfigL --> ModelL
    ConfigM --> ModelM
    ConfigS --> ModelS
    ConfigXS --> ModelXS
    
    MobileYAML --> ModelL
    MobileYAML --> ModelM
    MobileYAML --> ModelS
    MobileYAML --> ModelXS
```

**Sources:** [README.md:136-160]()

## Performance Characteristics

### COCO Dataset Performance

| Model | mAP (val) | mAP (test-dev) | MACs | Jetson Nano (ms) | Mobile (ms) | Raspberry Pi (ms) |
|-------|-----------|----------------|------|------------------|-------------|-------------------|
| LitePose-Auto-L | 62.5 | - | 13.8G | - | - | - |
| LitePose-Auto-M | 59.8 | 59.7 | 7.8G | 144 | 97 | 588 |
| LitePose-Auto-S | 56.8 | - | 5.0G | - | - | - |
| LitePose-Auto-XS | 40.6 | - | 1.2G | - | - | - |

**Sources:** [README.md:209-228]()

### CrowdPose Dataset Performance

| Model | mAP | MACs | Jetson Nano (ms) | Mobile (ms) | Raspberry Pi (ms) |
|-------|-----|------|------------------|-------------|-------------------|
| LitePose-Auto-L | 61.9 | 13.7G | - | - | - |
| LitePose-Auto-M | 59.9 | 7.8G | - | - | - |
| LitePose-Auto-S | 58.3 | 5.0G | 97 | 76 | 420 |
| LitePose-Auto-XS | 49.5 | 1.2G | 22 | 27 | 109 |

**Sources:** [README.md:189-207](), [README.md:47-61]()

## Configuration Integration

### Model Configuration Files

Each model variant is controlled by its corresponding JSON configuration file in the `mobile_configs/` directory:

```mermaid
graph LR
    subgraph "Configuration System"
        XSJson["mobile_configs/search-XS.json<br/>Ultra-efficient config"]
        SJson["mobile_configs/search-S.json<br/>Efficient config (inferred)"]
        MJson["mobile_configs/search-M.json<br/>Balanced config (inferred)"]
        LJson["mobile_configs/search-L.json<br/>High-performance config (inferred)"]
    end
    
    subgraph "Training Commands"
        WeightCmd["weight_transfer.py --superconfig search-XS.json"]
        TrainCmd["dist_train.py --superconfig search-XS.json"]
        ValidCmd["valid.py --superconfig search-XS.json"]
    end
    
    subgraph "YAML Configs"
        SuperMobile["experiments/crowd_pose/mobilenet/supermobile.yaml"]
        Mobile["experiments/crowd_pose/mobilenet/mobile.yaml"]
    end
    
    XSJson --> WeightCmd
    XSJson --> TrainCmd  
    XSJson --> ValidCmd
    
    SuperMobile --> WeightCmd
    Mobile --> TrainCmd
    Mobile --> ValidCmd
```

**Sources:** [README.md:149-167]()

### Training Command Examples

The model variants are trained using consistent command patterns with different configuration files:

**Weight Transfer Example:**
```bash
python weight_transfer.py --cfg experiments/crowd_pose/mobilenet/supermobile.yaml --superconfig mobile_configs/search-XS.json TEST.MODEL_FILE your_supernet_checkpoint_path
```

**Training Example:**
```bash
python dist_train.py --cfg experiments/crowd_pose/mobilenet/mobile.yaml --superconfig mobile_configs/search-XS.json
```

**Evaluation Example:**
```bash
python valid.py --cfg experiments/crowd_pose/mobilenet/mobile.yaml --superconfig mobile_configs/search-XS.json TEST.MODEL_FILE your_checkpoint_path
```

**Sources:** [README.md:149-167]()

## Trade-off Analysis

### Computational Efficiency Spectrum

```mermaid
graph LR
    subgraph "Efficiency Spectrum"
        XS["LitePose-Auto-XS<br/>1.2G MACs<br/>Ultra-efficient<br/>Real-time on all devices"]
        S["LitePose-Auto-S<br/>5.0G MACs<br/>4.2x more compute<br/>Good mobile performance"]
        M["LitePose-Auto-M<br/>7.8G MACs<br/>6.5x more compute<br/>Balanced performance"]
        L["LitePose-Auto-L<br/>13.7G MACs<br/>11.4x more compute<br/>Maximum accuracy"]
    end
    
    subgraph "Performance Gains"
        XSPerf["49.5 mAP CrowdPose<br/>40.6 mAP COCO"]
        SPerf["58.3 mAP CrowdPose<br/>56.8 mAP COCO<br/>+8.8/+16.2 mAP"]
        MPerf["59.9 mAP CrowdPose<br/>59.8 mAP COCO<br/>+10.4/+19.2 mAP"]
        LPerf["61.9 mAP CrowdPose<br/>62.5 mAP COCO<br/>+12.4/+21.9 mAP"]
    end
    
    XS --> XSPerf
    S --> SPerf
    M --> MPerf
    L --> LPerf
```

**Sources:** [README.md:189-228]()

### Deployment Target Mapping

| Model Variant | Primary Targets | Latency Range | Use Cases |
|---------------|-----------------|---------------|-----------|
| LitePose-Auto-XS | IoT devices, Embedded systems | 22-109ms | Real-time monitoring, Ultra-low power |
| LitePose-Auto-S | Mobile devices, Edge computing | 76-420ms | Mobile apps, Edge inference |
| LitePose-Auto-M | Mobile/Edge with GPU, Workstations | 97-588ms | AR/VR applications, Interactive systems |
| LitePose-Auto-L | Servers, High-end edge devices | Not measured | Batch processing, Highest accuracy needs |

**Sources:** [README.md:47-61](), [README.md:98-105]()

## Model Availability

### Pre-trained Checkpoints

The following pre-trained model checkpoints are available for direct use:

**CrowdPose Models:**
- **LitePose-Auto-M**: Available checkpoint, 7.8G MACs, 59.9 mAP
- **LitePose-Auto-S**: Available checkpoint, 5.0G MACs, 58.3 mAP  
- **LitePose-Auto-XS**: Available checkpoint, 1.2G MACs, 49.5 mAP

**COCO Models:**
- **LitePose-Auto-L**: Available checkpoint, 13.8G MACs, 62.5 mAP
- **LitePose-Auto-M**: Available checkpoint, 7.8G MACs, 59.8 mAP
- **LitePose-Auto-S**: Available checkpoint, 5.0G MACs, 56.8 mAP

**Sources:** [README.md:180-228]()

The model family provides a comprehensive range of options for different deployment scenarios, from ultra-efficient edge devices requiring sub-second inference to high-accuracy applications where computational resources are less constrained.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Configuration System in LitePose manages training parameters, model architectures, and deployment settings through structured YAML and JSON files. This system enables reproducible experiments, architecture search, and model variant generation by centralizing all configurable parameters. For practical usage instructions, see [Training Workflow](#5.1). For details about the training processes these configurations control, see [Training Pipeline](#3.1).

The configuration system operates on two primary levels: training configurations (YAML files) that control the training process, dataset settings, and optimization parameters, and architecture configurations (JSON files) that define specific network structures within the searchable space.

## Configuration File Hierarchy

```mermaid
flowchart TD
    subgraph "Training Configurations"
        A["supermobile.yaml<br/>Super-net Training"]
        B["mobile.yaml<br/>Architecture-specific Training"]
    end
    
    subgraph "Architecture Configurations"
        C["search-L.json<br/>Large Model Config"]
        D["search-M.json<br/>Medium Model Config"]
        E["search-S.json<br/>Small Model Config"]  
        F["search-XS.json<br/>Extra-Small Model Config"]
    end
    
    subgraph "Search Space Definition"
        G["arch_manager.py<br/>Searchable Architecture Space"]
    end
    
    subgraph "Training Scripts"
        H["dist_train.py<br/>Distributed Training"]
        I["weight_transfer.py<br/>Model Extraction"]
        J["valid.py<br/>Model Evaluation"]
    end
    
    A --> H
    B --> H
    B --> J
    
    C --> B
    D --> B
    E --> B
    F --> B
    
    C --> I
    D --> I
    E --> I
    F --> I
    
    G --> A
    G --> H
    G --> I
    
    style A fill:#e3f2fd
    style B fill:#e8f5e8
    style G fill:#fff3e0
```

**Configuration File Relationships**

This diagram shows how different configuration files interact with the training system. YAML files control training processes while JSON files define specific architectures within the search space.

Sources: [README.md:138-169]()

## YAML Training Configurations

### Super-net Configuration Structure

The `supermobile.yaml` configuration controls the super-net training process, which trains the entire searchable architecture space simultaneously. This configuration defines the search space, training parameters, and dataset settings for the initial training phase.

```mermaid
graph TB
    subgraph "supermobile.yaml Structure"
        A["DATASET<br/>Data paths and augmentation"]
        B["MODEL<br/>Architecture search space"]
        C["TRAIN<br/>Optimization parameters"]
        D["TEST<br/>Evaluation settings"]
    end
    
    subgraph "Key Parameters"
        E["DATASET.ROOT<br/>Dataset directory path"]
        F["MODEL.NAME<br/>pose_mobilenetv2_supernet"]
        G["TRAIN.LR<br/>Learning rate schedule"]
        H["TRAIN.BATCH_SIZE<br/>Training batch configuration"]
        I["TEST.BATCH_SIZE<br/>Validation batch size"]
    end
    
    subgraph "Training Process"
        J["dist_train.py<br/>Super-net Training Script"]
        K["arch_manager.py<br/>Architecture Sampling"]
    end
    
    A --> E
    B --> F
    C --> G
    C --> H
    D --> I
    
    F --> K
    G --> J
    H --> J
    I --> J
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style C fill:#e8f5e8
    style D fill:#fff3e0
```

**Super-net Configuration Components**

This diagram illustrates the key sections of the super-net configuration and how they connect to the training infrastructure.

Sources: [README.md:138-142]()

### Architecture-Specific Configuration

The `mobile.yaml` configuration manages training of specific architectures extracted from the super-net. This configuration works in conjunction with JSON architecture files to define the exact model structure and training parameters.

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `DATASET` | Dataset configuration | `ROOT`, `DATASET`, `DATA_FORMAT` |
| `MODEL` | Model architecture | `NAME`, `PRETRAINED`, `NUM_JOINTS` |
| `LOSS` | Loss function settings | `USE_TARGET_WEIGHT`, `LOSS_FACTOR` |
| `TRAIN` | Training parameters | `LR`, `LR_STEP`, `BATCH_SIZE`, `EPOCHS` |
| `TEST` | Evaluation settings | `BATCH_SIZE`, `MODEL_FILE`, `FLIP_TEST` |

Sources: [README.md:154-160]()

## JSON Architecture Configurations

### Model Variant Specifications

The JSON configuration files (`search-L.json`, `search-M.json`, `search-S.json`, `search-XS.json`) define specific architectures within the searchable space. Each file corresponds to a model variant with different computational complexity and performance characteristics.

```mermaid
flowchart LR
    subgraph "Architecture JSON Structure"
        A["search-XS.json<br/>1.2G MACs, Ultra-efficient"]
        B["search-S.json<br/>5.0G MACs, Efficient"]
        C["search-M.json<br/>7.8G MACs, Balanced"]
        D["search-L.json<br/>13.7G MACs, High-performance"]
    end
    
    subgraph "Configuration Parameters"
        E["stage_repeats<br/>Layer repetition counts"]
        F["stage_out_channels<br/>Channel dimensions"]
        G["conv_candidates<br/>Kernel size selections"]
        H["depth_candidates<br/>Network depth options"]
    end
    
    subgraph "Usage Context"
        I["weight_transfer.py<br/>Model Extraction"]
        J["dist_train.py<br/>Architecture Training"]
        K["valid.py<br/>Model Evaluation"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> I
    
    style A fill:#fff9c4
    style B fill:#f0f4c3
    style C fill:#dcedc8
    style D fill:#c8e6c9
```

**JSON Architecture Configuration System**

This diagram shows how different model variants are defined through JSON configurations and integrated into the training pipeline.

Sources: [README.md:146-150](), [README.md:154-160](), [README.md:164-168]()

### Architecture Parameter Structure

JSON architecture configurations contain several key parameter groups that define the network structure:

- **`stage_repeats`**: Defines how many times each stage block is repeated
- **`stage_out_channels`**: Specifies output channel dimensions for each stage
- **`conv_candidates`**: Lists available convolution kernel sizes for each layer
- **`depth_candidates`**: Controls network depth variations within the search space

These parameters work together with `arch_manager.py` to define the complete searchable architecture space and enable efficient architecture exploration.

## Configuration Integration Workflow

```mermaid
sequenceDiagram
    participant U as "User"
    participant YC as "YAML Config"
    participant JC as "JSON Config"
    participant AM as "arch_manager.py"
    participant TS as "Training Script"
    
    U->>YC: "Load training configuration"
    U->>JC: "Specify architecture config"
    YC->>TS: "Training parameters"
    JC->>AM: "Architecture specification"
    AM->>TS: "Model construction"
    TS->>TS: "Execute training process"
    
    Note over YC,JC: "Configuration validation"
    Note over AM,TS: "Architecture instantiation"
```

**Configuration Loading and Validation Process**

This sequence diagram illustrates how configurations are loaded, validated, and integrated into the training process.

Sources: [README.md:138-169]()

## Configuration Parameter Categories

### Dataset Configuration Parameters

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `ROOT` | String | Dataset root directory | `'data/crowdpose'` |
| `DATASET` | String | Dataset identifier | `'crowdpose'` |
| `DATA_FORMAT` | String | Input data format | `'jpg'` |
| `FLIP` | Boolean | Enable horizontal flipping | `true` |
| `ROT_FACTOR` | Integer | Rotation augmentation range | `30` |

### Model Architecture Parameters  

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `NAME` | String | Model architecture name | `'pose_mobilenetv2'` |
| `PRETRAINED` | String | Pretrained model path | `'models/pretrain.pth'` |
| `NUM_JOINTS` | Integer | Number of pose keypoints | `14` |
| `EXTRA.FINAL_CONV_KERNEL` | Integer | Final convolution kernel size | `1` |

### Training Optimization Parameters

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `LR` | Float | Initial learning rate | `0.001` |
| `LR_STEP` | List | Learning rate decay steps | `[90, 110]` |
| `BATCH_SIZE` | Integer | Training batch size | `32` |
| `BEGIN_EPOCH` | Integer | Starting epoch number | `0` |
| `END_EPOCH` | Integer | Total training epochs | `140` |

Sources: [README.md:138-169]()

The Configuration System provides centralized parameter management for the entire LitePose training and evaluation pipeline, enabling systematic exploration of architecture variants while maintaining reproducible experimental settings. The dual-layer approach with YAML and JSON files allows both high-level training control and fine-grained architecture specification.

---

# Page: Edge Deployment

# Edge Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nano_demo/README.md](nano_demo/README.md)
- [nano_demo/core/__init__.py](nano_demo/core/__init__.py)

</details>



This document provides an overview of the LitePose edge deployment system, focusing on the `nano_demo` implementation and TVM integration for real-time pose estimation on resource-constrained devices. The deployment system transforms trained PyTorch models into optimized executables capable of running efficiently on edge hardware like the Jetson Nano.

For detailed installation procedures, see [Environment Setup](#4.1). For technical implementation details of the inference processing, see [Inference Pipeline](#4.2). Training-related deployment preparation is covered in [Training System](#3).

## System Overview

The LitePose edge deployment system consists of a TVM-based compilation pipeline that converts trained models into hardware-optimized executables and a real-time inference framework designed for live pose estimation. The system achieves latencies ranging from 22-330ms on Jetson Nano hardware while maintaining competitive accuracy.

The deployment architecture separates model compilation (handled offline via TVM) from runtime inference (handled by the `nano_demo` system), enabling efficient real-time processing on edge devices with limited computational resources.

## Deployment Architecture

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Model Compilation Pipeline"
        A["Trained PyTorch Model"] --> B["TVM Compilation"]
        B --> C["lite_pose_nano.tar<br/>Compiled Graph Module"]
    end
    
    subgraph "Runtime Environment"
        D["nano_demo System"] --> E["get_model_executor()"]
        E --> F["GraphModule Initialization"]
        F --> G["CUDA Device Setup"]
    end
    
    subgraph "Inference Pipeline"
        H["Input Frame"] --> I["process() Function"]
        I --> J["Multi-scale Processing"]
        J --> K["TVM Execution"]
        K --> L["Heatmap Parsing"]
        L --> M["Pose Visualization"]
        M --> N["Annotated Output"]
    end
    
    C --> F
    G --> K
    
    style C fill:#f9f9f9
    style F fill:#f9f9f9
    style I fill:#f9f9f9
```

**TVM Integration Flow**

```mermaid
graph LR
    subgraph "PyTorch Domain"
        A["torch.Tensor Input"] --> B["torch_to_dlpack()"]
    end
    
    subgraph "TVM Domain" 
        B --> C["tvm.nd.from_dlpack()"]
        C --> D["gmod.set_input()"]
        D --> E["gmod.run()"]
        E --> F["gmod.get_output()"]
        F --> G["output.to_dlpack()"]
    end
    
    subgraph "PyTorch Domain"
        G --> H["torch_from_dlpack()"]
        H --> I["torch.Tensor Output"]
    end
    
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```

Sources: [nano_demo/core/__init__.py:83-103](), [nano_demo/core/__init__.py:93-101]()

## Key Components

### Model Executor System

The model executor provides the core interface between PyTorch tensors and the TVM-compiled model. The `get_model_executor()` function initializes the TVM runtime and returns an executor function that handles tensor conversion and model inference.

| Component | Function | Location |
|-----------|----------|----------|
| Model Loading | Downloads and loads compiled TVM module | `get_model_executor()` |
| Device Setup | Initializes CUDA device context | `tvm.cuda()` |
| Tensor Conversion | Converts between PyTorch and TVM formats | `torch_to_dlpack()`, `torch_from_dlpack()` |
| Graph Execution | Runs inference on TVM GraphModule | `gmod.run()` |

The executor function signature handles the conversion automatically:

```python
def executor(input: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]
```

Sources: [nano_demo/core/__init__.py:83-103]()

### Processing Pipeline

The `process()` function orchestrates the complete inference pipeline, handling multi-scale processing, pose parsing, and result visualization. It integrates several specialized components:

**Core Processing Components:**

```mermaid
graph TD
    A["process() Entry Point"] --> B["HeatmapParser Initialization"]
    A --> C["Image Preprocessing"]
    C --> D["get_multi_scale_size()"]
    D --> E["Multi-scale Loop"]
    E --> F["resize_align_multi_scale()"]
    F --> G["transforms Normalization"]
    G --> H["get_multi_stage_outputs()"]
    H --> I["aggregate_results()"]
    I --> J["parser.parse()"]
    J --> K["get_annotated_image()"]
    K --> L["Annotated Output"]
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
    style J fill:#f9f9f9
```

Sources: [nano_demo/core/__init__.py:35-80](), [nano_demo/core/__init__.py:14-21]()

### Configuration Management

The deployment system uses a pickled configuration object that adapts training configurations for inference requirements. The `get_cfg()` function loads and modifies these settings:

| Parameter | Training Value | Inference Value | Purpose |
|-----------|----------------|-----------------|---------|
| `INPUT_SIZE` | Variable | 448 | Fixed input resolution |
| `OUTPUT_SIZE` | Variable | [112, 224] | Multi-resolution outputs |
| `FLIP_TEST` | True | False | Disable augmentation for speed |
| `ADJUST` | True | False | Disable post-processing |
| `REFINE` | True | False | Disable refinement for speed |

Sources: [nano_demo/core/__init__.py:106-116]()

## Model Compilation and Distribution

### TVM Compilation Process

The system uses pre-compiled TVM modules distributed through HuggingFace Hub. The compilation process (handled offline) converts PyTorch models into optimized graph representations:

```mermaid
graph LR
    A["PyTorch Model"] --> B["TVM Relay IR"]
    B --> C["Graph Optimization"]
    C --> D["CUDA Code Generation"]
    D --> E["ARM Code Generation"]
    E --> F["lite_pose_nano.tar"]
    F --> G["HuggingFace Distribution"]
    
    style F fill:#f9f9f9
```

### Runtime Model Loading

The deployment system automatically downloads and loads the compiled model:

```python
# Automatic model download from HuggingFace
wget.download('https://huggingface.co/mit-han-lab/litepose/resolve/main/pretrained/lite_pose_nano.tar')

# TVM module loading
lib = tvm.runtime.load_module('checkpoints/lite_pose_nano.tar')
gmod = GraphModule(lib['default'](device))
```

Sources: [nano_demo/core/__init__.py:84-91]()

## Performance Characteristics

### Hardware Optimization

The deployment system is specifically optimized for Jetson Nano hardware with CUDA acceleration. The TVM compilation targets both CUDA kernels for GPU operations and ARM-optimized code for CPU processing.

**Latency Performance:**
- Jetson Nano: 22-330ms (depending on model variant)
- Raspberry Pi: 109-1414ms 
- Mobile devices: 27-289ms

### Memory Management

The system uses DLPack for zero-copy tensor sharing between PyTorch and TVM, minimizing memory overhead during inference. The `device.sync()` call ensures proper GPU synchronization.

Sources: [nano_demo/core/__init__.py:94-98]()

## Integration Points

The edge deployment system integrates with several core LitePose components:

| Module | Integration Point | Purpose |
|--------|------------------|---------|
| `fast_utils.group` | `HeatmapParser` | Pose parsing from heatmaps |
| `core.inference` | `get_multi_stage_outputs()` | Multi-scale inference |
| `utils.transforms` | `resize_align_multi_scale()` | Image preprocessing |
| `utils.vis` | `get_annotated_image()` | Result visualization |

The deployment system maintains compatibility with the training pipeline through shared utility functions while optimizing execution paths for real-time performance.

Sources: [nano_demo/core/__init__.py:14-20]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nano_demo/README.md](nano_demo/README.md)

</details>



## Purpose and Scope

This document provides comprehensive installation instructions for setting up the LitePose demo environment on Jetson Nano devices. It covers the installation of PyTorch for ARM64 architecture, Apache TVM compilation with CUDA support, and all required dependencies for real-time pose estimation inference.

For information about the actual inference pipeline implementation, see [Inference Pipeline](#4.2). For training-related environment setup, see [Training Workflow](#5.1).

## Environment Components Overview

The LitePose edge deployment requires a carefully orchestrated environment setup involving multiple frameworks and system dependencies.

### Environment Architecture Diagram

```mermaid
graph TB
    subgraph "Hardware Platform"
        A["jetson_nano"] 
        B["cuda_10_2"]
        C["arm64_architecture"]
    end
    
    subgraph "Core Dependencies"
        D["python3_6"]
        E["torch_1_9_0_cp36_linux_aarch64"]
        F["torchvision_0_10_0"]
        G["tvm_recursive_clone"]
    end
    
    subgraph "System Libraries"
        H["libopenblas_base"]
        I["libopenmpi_dev"]  
        J["libjpeg_dev"]
        K["libavcodec_dev"]
        L["llvm"]
        M["cmake_3_21_0"]
    end
    
    subgraph "LitePose Components"
        N["nano_demo_setup_py"]
        O["start_py"]
        P["munkres"]
        Q["yacs"]
    end
    
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
    D --> G
    
    H --> E
    I --> E
    J --> F
    K --> F
    L --> G
    M --> G
    
    E --> N
    F --> N
    G --> N
    N --> O
    P --> O
    Q --> O
```

Sources: [nano_demo/README.md:7-74]()

## PyTorch Installation Process

The PyTorch installation requires a specific ARM64-compiled wheel optimized for Jetson Nano's architecture.

### PyTorch Setup Components

| Component | Version | Purpose |
|-----------|---------|---------|
| `torch-1.9.0-cp36-cp36m-linux_aarch64.whl` | 1.9.0 | ARM64 PyTorch binary |
| `torchvision` | 0.10.0 | Computer vision utilities |
| `Cython` | Latest | C extension compilation |
| `numpy` | Latest | Numerical operations |

### Installation Flow

```mermaid
flowchart TD
    A["wget_torch_wheel"] --> B["install_system_deps"]
    B --> C["pip3_install_cython"]
    C --> D["pip3_install_numpy_torch"]
    D --> E["install_media_libs"]
    E --> F["git_clone_torchvision"]
    F --> G["set_BUILD_VERSION"]
    G --> H["python3_setup_py_install"]
    
    B1["libopenblas_base"] --> B
    B2["libopenmpi_dev"] --> B
    
    E1["libjpeg_dev"] --> E
    E2["zlib1g_dev"] --> E  
    E3["libpython3_dev"] --> E
    E4["libavcodec_dev"] --> E
    E5["libavformat_dev"] --> E
    E6["libswscale_dev"] --> E
    
    F --> F1["release_0_10_branch"]
```

The PyTorch wheel must be downloaded manually if the `wget` command fails, as noted in [nano_demo/README.md:12-13](). The installation sequence ensures all system dependencies are available before compiling torchvision from source.

Sources: [nano_demo/README.md:9-24]()

## TVM Compilation Setup  

TVM compilation requires upgrading the system CMake version and configuring CUDA support for optimal performance.

### TVM Build Configuration

The TVM build process involves several critical configuration changes:

```mermaid
graph LR
    subgraph "CMake Upgrade"
        A["remove_old_cmake"] --> B["wget_cmake_3_21_0"]
        B --> C["install_cmake_system_wide"]
    end
    
    subgraph "TVM Source Setup"  
        D["git_clone_recursive_tvm"] --> E["mkdir_build"]
        E --> F["cp_cmake_config"]
    end
    
    subgraph "Configuration Editing"
        G["USE_CUDA_OFF"] --> G1["USE_CUDA_ON"]
        H["USE_LLVM_OFF"] --> H1["USE_LLVM_ON"] 
        I["USE_THRUST_OFF"] --> I1["USE_THRUST_ON"]
        J["USE_GRAPH_EXECUTOR_CUDA_GRAPH_OFF"] --> J1["USE_GRAPH_EXECUTOR_CUDA_GRAPH_ON"]
    end
    
    subgraph "Build Process"
        K["set_cuda_env_vars"] --> L["cmake_configure"]
        L --> M["make_j4"]
        M --> N["python3_setup_py_install"]
    end
    
    C --> D
    F --> G
    G1 --> H1  
    H1 --> I1
    I1 --> J1
    J1 --> K
```

### Required Environment Variables

The CUDA environment must be properly configured before compilation:

| Variable | Value | Purpose |
|----------|--------|---------|
| `PATH` | `/usr/local/cuda-10.2/bin:$PATH` | CUDA binary access |
| `LD_LIBRARY_PATH` | `/usr/local/cuda/lib64:$LD_LIBRARY_PATH` | CUDA library linking |
| `CUDA_HOME` | `/usr/local/cuda-10.2` | CUDA installation root |

The configuration file `cmake/config.cmake` requires manual editing to enable CUDA, LLVM, Thrust, and CUDA Graph Executor support as specified in [nano_demo/README.md:46-52]().

Sources: [nano_demo/README.md:26-61]()

## Dependencies Installation

The final installation step involves setting up the LitePose-specific dependencies and utility packages.

### Dependency Installation Flow

```mermaid
flowchart LR
    A["cd_nano_demo"] --> B["python3_setup_py_install"]
    B --> C["pip3_install_packages"]
    
    C --> C1["munkres"]
    C --> C2["wget"] 
    C --> C3["yacs"]
    
    C1 --> D["environment_ready"]
    C2 --> D
    C3 --> D
    
    D --> E["python3_start_py"]
```

### Package Dependencies

| Package | Purpose | Usage Context |
|---------|---------|---------------|
| `munkres` | Hungarian algorithm implementation | Pose matching and tracking |
| `wget` | HTTP file downloading | Model/data retrieval |
| `yacs` | Configuration management | Parameter handling |

The `nano_demo/setup.py` script handles the installation of LitePose-specific components, while the additional pip packages provide essential utilities for pose estimation operations.

Sources: [nano_demo/README.md:63-69]()

## Environment Verification

After completing all installation steps, the environment can be verified by executing the demonstration script.

### Execution Command

The environment setup is validated by running:

```bash
python3 start.py
```

This command, specified in [nano_demo/README.md:72](), launches the real-time pose estimation demo and confirms that all dependencies are properly configured.

### Environment Readiness Check

```mermaid
graph TD
    A["python3_start_py"] --> B{"import_torch_success"}
    B --> |"Yes"| C{"import_tvm_success"}
    B --> |"No"| D["pytorch_installation_error"]
    
    C --> |"Yes"| E{"cuda_available"}
    C --> |"No"| F["tvm_installation_error"]
    
    E --> |"Yes"| G["demo_initialization"]
    E --> |"No"| H["cuda_configuration_error"]
    
    G --> I["real_time_inference_ready"]
    
    D --> J["reinstall_pytorch"]
    F --> K["recompile_tvm"]  
    H --> L["check_cuda_env_vars"]
```

Sources: [nano_demo/README.md:70-73]()

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nano_demo/core/__init__.py](nano_demo/core/__init__.py)

</details>



This document provides a technical deep dive into the real-time inference processing pipeline for LitePose on edge devices. The inference pipeline handles the complete flow from raw input frames to annotated pose estimation results, leveraging TVM-optimized execution and multi-scale processing techniques.

For environment setup and installation procedures, see [Environment Setup](#4.1). For practical usage instructions, see [Running Inference](#5.2).

## Pipeline Overview

The LitePose inference pipeline is implemented primarily in the `nano_demo/core` module and provides real-time pose estimation optimized for edge devices. The system processes input frames through multi-scale inference, aggregates results, and generates annotated output images.

### Core Pipeline Architecture

```mermaid
flowchart TD
    Input["Input Frame<br/>(BGR numpy array)"] --> ColorConv["cv2.cvtColor<br/>BGR to RGB"]
    ColorConv --> CropCenter["Center Crop<br/>Square Region"]
    CropCenter --> MultiScale["Multi-scale Processing<br/>cfg.TEST.SCALE_FACTOR"]
    
    MultiScale --> ScaleLoop["For each scale s"]
    ScaleLoop --> Resize["resize_align_multi_scale<br/>Image preprocessing"]
    Resize --> Transform["torchvision.transforms<br/>Normalize tensor"]
    Transform --> TVM["TVM GraphModule<br/>executor(input_tensor)"]
    
    TVM --> Outputs["get_multi_stage_outputs<br/>heatmaps, tags"]
    Outputs --> Aggregate["aggregate_results<br/>Combine scales"]
    
    Aggregate --> FinalHeatmaps["Final heatmaps<br/>averaged across scales"]
    FinalHeatmaps --> Parser["HeatmapParser.parse<br/>Extract poses"]
    Parser --> Annotate["get_annotated_image<br/>Visualize results"]
    Annotate --> Output["Annotated Frame"]
```

**Sources:** [nano_demo/core/__init__.py:35-80]()

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `process` | Main pipeline orchestrator | [nano_demo/core/__init__.py:35-80]() |
| `get_model_executor` | TVM model loading and execution setup | [nano_demo/core/__init__.py:83-103]() |
| `get_cfg` | Configuration management | [nano_demo/core/__init__.py:106-116]() |
| `transforms` | Image normalization pipeline | [nano_demo/core/__init__.py:24-32]() |

## Image Preprocessing

The preprocessing stage prepares input frames for inference by handling color space conversion, center cropping, and multi-scale resizing.

### Preprocessing Flow

```mermaid
flowchart LR
    InputFrame["frame: np.ndarray<br/>(H, W, 3) BGR"] --> RGB["cv2.cvtColor<br/>COLOR_BGR2RGB"]
    RGB --> Dimensions["Extract h, w<br/>image.shape[:2]"]
    Dimensions --> ImgRes["img_res = min(h, w)<br/>Square crop size"]
    
    ImgRes --> CenterCrop["Center crop:<br/>h//2 ± img_res//2<br/>w//2 ± img_res//2"]
    CenterCrop --> BaseSize["get_multi_scale_size<br/>base_size, center, scale"]
    BaseSize --> ResOverride["base_size = (224, 224)<br/>Fixed resolution"]
```

**Sources:** [nano_demo/core/__init__.py:37-46]()

The preprocessing implements these key operations:

1. **Color Space Conversion**: Converts input BGR frames to RGB using `cv2.cvtColor` [nano_demo/core/__init__.py:37]()
2. **Center Cropping**: Extracts the largest square region from the center of the frame [nano_demo/core/__init__.py:38-40]()
3. **Base Size Calculation**: Determines the reference dimensions for multi-scale processing [nano_demo/core/__init__.py:42-46]()

## TVM Model Execution

The inference pipeline uses Apache TVM for optimized model execution on CUDA-enabled edge devices. The TVM integration provides hardware-specific optimizations while maintaining PyTorch tensor compatibility.

### TVM Executor Architecture

```mermaid
flowchart TD
    CheckModel["Check lite_pose_nano.tar<br/>exists locally"] --> Download["wget.download from<br/>huggingface.co/mit-han-lab"]
    Download --> LoadModule["tvm.runtime.load_module<br/>lite_pose_nano.tar"]
    LoadModule --> CUDADevice["tvm.cuda()<br/>Device context"]
    
    CUDADevice --> GraphModule["GraphModule<br/>lib['default'](device)"]
    GraphModule --> ExecutorFunc["executor function<br/>torch.Tensor → Tuple[Tensor, Tensor]"]
    
    ExecutorFunc --> TensorConv["torch_to_dlpack<br/>PyTorch to TVM"]
    TensorConv --> SetInput["gmod.set_input(0, input)<br/>Feed input tensor"]
    SetInput --> Run["gmod.run()<br/>Execute inference"]
    Run --> Sync["device.sync()<br/>Wait for completion"]
    
    Sync --> GetOutputs["gmod.get_output(0/1)<br/>Retrieve results"]
    GetOutputs --> ConvertBack["torch_from_dlpack<br/>TVM to PyTorch"]
    ConvertBack --> ReturnTuple["return (o0, o1)<br/>heatmaps, tags"]
```

**Sources:** [nano_demo/core/__init__.py:83-103]()

### Model Loading Process

The `get_model_executor` function handles the complete TVM setup:

1. **Model Download**: Automatically downloads the pre-compiled TVM model if not present [nano_demo/core/__init__.py:84-87]()
2. **Runtime Loading**: Loads the TVM compiled module [nano_demo/core/__init__.py:89]()
3. **Device Setup**: Initializes CUDA device context [nano_demo/core/__init__.py:90]()
4. **Graph Module**: Creates the executable graph module [nano_demo/core/__init__.py:91]()

The executor function provides a PyTorch-compatible interface while leveraging TVM's optimized runtime [nano_demo/core/__init__.py:93-101]().

## Multi-scale Processing

The pipeline processes each frame at multiple scales to improve pose detection robustness. The multi-scale approach aggregates results across different input resolutions.

### Scale Processing Loop

```mermaid
flowchart TD
    ScaleFactors["cfg.TEST.SCALE_FACTOR<br/>sorted(reverse=True)"] --> InitVars["final_heatmaps = None<br/>tags_list = []"]
    InitVars --> LoopStart["for idx, s in enumerate(scales)"]
    
    LoopStart --> InputSize["input_size = cfg.DATASET.INPUT_SIZE<br/>Target resolution"]
    InputSize --> ResizeAlign["resize_align_multi_scale<br/>image, input_size, s, min_scale"]
    ResizeAlign --> Transform["transforms(image_resized)<br/>.cuda()"]
    
    Transform --> MultiStage["get_multi_stage_outputs<br/>cfg, executor, image_resized"]
    MultiStage --> FlipTest["cfg.TEST.FLIP_TEST<br/>Horizontal flipping"]
    FlipTest --> Project2Image["cfg.TEST.PROJECT2IMAGE<br/>Coordinate mapping"]
    Project2Image --> BaseSize["base_size parameter<br/>(224, 224)"]
    
    BaseSize --> Outputs["outputs, heatmaps, tags<br/>Inference results"]
    Outputs --> Aggregate["aggregate_results<br/>cfg, s, final_heatmaps, tags_list"]
    Aggregate --> UpdateVars["Update final_heatmaps<br/>Append to tags_list"]
    
    UpdateVars --> CheckLoop["More scales?"]
    CheckLoop -->|Yes| LoopStart
    CheckLoop -->|No| Average["final_heatmaps / len(scales)<br/>Average across scales"]
    Average --> ConcatTags["torch.cat(tags_list, dim=4)<br/>Concatenate tag tensors"]
```

**Sources:** [nano_demo/core/__init__.py:50-65]()

### Scale Aggregation

The multi-scale processing involves:

1. **Scale Iteration**: Processes scales in descending order for optimal memory usage [nano_demo/core/__init__.py:50]()
2. **Per-Scale Inference**: Calls `get_multi_stage_outputs` for each scale [nano_demo/core/__init__.py:56-59]()
3. **Result Aggregation**: Combines heatmaps and tags using `aggregate_results` [nano_demo/core/__init__.py:60-62]()
4. **Final Averaging**: Averages heatmaps across all scales [nano_demo/core/__init__.py:64]()

## Result Parsing and Output

The final stage converts the aggregated heatmaps and tags into pose detections and generates annotated visualization.

### Parsing and Visualization Pipeline

```mermaid
flowchart LR
    FinalHeatmaps["final_heatmaps<br/>Averaged across scales"] --> DetachCPU["hmap = final_heatmaps<br/>.detach().cpu()"]
    Tags["tags<br/>torch.cat(tags_list, dim=4)"] --> DetachCPUTags["tmap = tags<br/>.detach().cpu()"]
    
    DetachCPU --> HeatmapParser["parser = HeatmapParser(cfg)<br/>Initialize parser"]
    DetachCPUTags --> HeatmapParser
    ImgRes["img_res / res<br/>Scale factor"] --> HeatmapParser
    
    HeatmapParser --> Parse["parser.parse<br/>hmap, tmap, scale_factor"]
    Parse --> FinalResults["final_results<br/>Detected poses"]
    FinalResults --> Annotate["get_annotated_image<br/>image, final_results, 'CROWDPOSE'"]
    Annotate --> Output["output: np.ndarray<br/>Annotated image"]
```

**Sources:** [nano_demo/core/__init__.py:73-78]()

### Parsing Configuration

The parsing process is controlled by configuration parameters:

| Parameter | Purpose | Value |
|-----------|---------|-------|
| `cfg.TEST.ADJUST` | Coordinate adjustment | `False` [nano_demo/core/__init__.py:113]() |
| `cfg.TEST.REFINE` | Result refinement | `False` [nano_demo/core/__init__.py:114]() |
| `cfg.TEST.FLIP_TEST` | Horizontal flip testing | `False` [nano_demo/core/__init__.py:112]() |

The `HeatmapParser` from `fast_utils.group` performs the actual pose detection from the processed heatmaps and associative embedding tags [nano_demo/core/__init__.py:75-77]().

## Configuration Management

The inference pipeline uses a pickled configuration object that centralizes all processing parameters.

### Configuration Loading and Override

```mermaid
flowchart LR
    PickleFile["cfg.pkl<br/>Serialized config"] --> Load["pickle.load(f)<br/>Deserialize config"]
    Load --> Defrost["cfg.defrost()<br/>Enable modification"]
    
    Defrost --> InputSize["cfg.DATASET.INPUT_SIZE = 448<br/>Set input resolution"]
    InputSize --> OutputSize["cfg.DATASET.OUTPUT_SIZE = [112, 224]<br/>Set output resolutions"]
    OutputSize --> FlipTest["cfg.TEST.FLIP_TEST = False<br/>Disable flip testing"]
    FlipTest --> Adjust["cfg.TEST.ADJUST = False<br/>Disable adjustment"]
    Adjust --> Refine["cfg.TEST.REFINE = False<br/>Disable refinement"]
    
    Refine --> Freeze["cfg.freeze()<br/>Lock configuration"]
    Freeze --> Return["return cfg<br/>Configured object"]
```

**Sources:** [nano_demo/core/__init__.py:106-116]()

The `get_cfg` function loads the base configuration and applies inference-specific overrides optimized for real-time edge performance. The configuration object uses the YACS framework's freeze/defrost mechanism to control parameter mutability [nano_demo/core/__init__.py:109-115]().

---

# Page: User Guide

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

# Page: Training Workflow

# Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive guide to training LitePose models, from initial super-net training through specific model extraction and evaluation. The workflow encompasses a three-stage process: super-net training with architecture search, weight transfer for model extraction, and architecture-specific fine-tuning.

For information about the model variants and their performance characteristics, see [Model Family](#3.2). For details about the configuration system structure, see [Configuration System](#3.3).

## Overview

The LitePose training workflow implements a neural architecture search (NAS) approach using super-net training. This allows efficient exploration of the architectural search space defined in `arch_manager.py` while minimizing computational overhead compared to training individual architectures separately.

### Training Workflow Architecture

```mermaid
graph TB
    subgraph "Phase 1: Super-net Training"
        A["dist_train.py"]
        B["supermobile.yaml"]
        C["arch_manager.py"]
        D["Super-net Checkpoint"]
    end
    
    subgraph "Phase 2: Weight Transfer"
        E["weight_transfer.py"]
        F["search-XS.json<br/>search-S.json<br/>search-M.json<br/>search-L.json"]
        G["Extracted Model Weights"]
    end
    
    subgraph "Phase 3: Architecture-specific Training"
        H["dist_train.py"]
        I["mobile.yaml"]
        J["Final Model Checkpoint"]
    end
    
    subgraph "Evaluation"
        K["valid.py"]
        L["Performance Metrics"]
    end
    
    A --> B
    A --> C
    A --> D
    D --> E
    E --> F
    E --> G
    G --> H
    H --> I
    H --> J
    J --> K
    K --> L
    
    style D fill:#f9f9f9
    style G fill:#f9f9f9
    style J fill:#f9f9f9
```

Sources: [README.md:134-160]()

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Training Scripts"
        A["dist_train.py<br/>Main training entry point"]
        B["weight_transfer.py<br/>Model extraction utility"]
        C["valid.py<br/>Evaluation script"]
    end
    
    subgraph "Configuration Files"
        D["supermobile.yaml<br/>Super-net training config"]
        E["mobile.yaml<br/>Architecture-specific config"]
        F["search-*.json<br/>Architecture specifications"]
    end
    
    subgraph "Architecture Definition"
        G["arch_manager.py<br/>Search space definition"]
    end
    
    subgraph "Model Variants"
        H["LitePose-Auto-XS<br/>1.2G MACs"]
        I["LitePose-Auto-S<br/>5.0G MACs"]
        J["LitePose-Auto-M<br/>7.8G MACs"]
        K["LitePose-Auto-L<br/>13.7G MACs"]
    end
    
    A --> D
    A --> E
    B --> F
    C --> F
    G --> A
    F --> H
    F --> I
    F --> J
    F --> K
```

Sources: [README.md:134-168]()

## Phase 1: Super-net Training

Super-net training creates a single large network that encompasses the entire architectural search space. This approach enables efficient exploration of multiple architectures simultaneously.

### Super-net Training Command

```bash
python dist_train.py --cfg experiments/crowd_pose/mobilenet/supermobile.yaml
```

The super-net training process involves:

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `dist_train.py` | Main distributed training script | Training entry point |
| `supermobile.yaml` | Super-net configuration | [experiments/crowd_pose/mobilenet/supermobile.yaml]() |
| `arch_manager.py` | Architecture search space definition | [arch_manager.py]() |

### Architecture Search Space

The `arch_manager.py` file defines the searchable architectural components and their valid combinations. This includes:

- Layer depth variations
- Channel width options  
- Kernel size selections
- Feature resolution choices

Sources: [README.md:136-142]()

## Phase 2: Weight Transfer

Weight transfer extracts specific sub-network architectures from the trained super-net, creating initialization weights for architecture-specific training.

### Weight Transfer Process

```mermaid
graph TB
    subgraph "Input"
        A["Super-net Checkpoint"]
        B["Architecture Config<br/>(search-*.json)"]
    end
    
    subgraph "weight_transfer.py Process"
        C["Load Super-net Weights"]
        D["Parse Architecture Config"]
        E["Extract Relevant Weights"]
        F["Create Sub-network Checkpoint"]
    end
    
    subgraph "Architecture Configurations"
        G["search-XS.json<br/>Ultra-efficient variant"]
        H["search-S.json<br/>Efficient variant"]
        I["search-M.json<br/>Balanced variant"]
        J["search-L.json<br/>High-performance variant"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
    
    G --> B
    H --> B
    I --> B
    J --> B
```

### Weight Transfer Command

```bash
python weight_transfer.py --cfg experiments/crowd_pose/mobilenet/supermobile.yaml --superconfig mobile_configs/search-XS.json TEST.MODEL_FILE your_supernet_checkpoint_path
```

### Architecture Configuration Files

The architecture configuration files specify the exact network structure for each model variant:

| Configuration File | Model Variant | MACs | Target Use Case |
|-------------------|---------------|------|-----------------|
| `search-XS.json` | LitePose-Auto-XS | 1.2G | Ultra-efficient edge deployment |
| `search-S.json` | LitePose-Auto-S | 5.0G | Efficient mobile deployment |
| `search-M.json` | LitePose-Auto-M | 7.8G | Balanced performance |
| `search-L.json` | LitePose-Auto-L | 13.7G | High-performance deployment |

Sources: [README.md:144-150]()

## Phase 3: Architecture-specific Training

After weight transfer, each extracted model undergoes fine-tuning with its specific architecture configuration.

### Training Configuration Alignment

**Critical Requirement**: The resolution in the training configuration must match the architecture specification before training.

```bash
python dist_train.py --cfg experiments/crowd_pose/mobilenet/mobile.yaml --superconfig mobile_configs/search-XS.json
```

### Configuration Components

| Component | File | Purpose |
|-----------|------|---------|
| Training Config | `mobile.yaml` | Training hyperparameters, dataset settings |
| Architecture Config | `search-*.json` | Network structure specification |
| Resolution Setting | Within `mobile.yaml` | Must match architecture requirements |

### Training Process Flow

```mermaid
graph TB
    subgraph "Pre-training Setup"
        A["Verify Resolution Alignment"]
        B["Load Transferred Weights"]
        C["Initialize Training Config"]
    end
    
    subgraph "Training Execution"
        D["dist_train.py"]
        E["mobile.yaml + search-*.json"]
        F["Architecture-specific Training"]
    end
    
    subgraph "Output"
        G["Final Model Checkpoint"]
        H["Training Logs"]
        I["Performance Metrics"]
    end
    
    A --> D
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
```

Sources: [README.md:152-160]()

## Evaluation

Model evaluation uses the `valid.py` script with the same architecture configuration used during training.

### Evaluation Command

```bash
python valid.py --cfg experiments/crowd_pose/mobilenet/mobile.yaml --superconfig mobile_configs/search-XS.json TEST.MODEL_FILE your_checkpoint_path
```

### Evaluation Metrics

The evaluation process computes standard pose estimation metrics:

- **mAP (mean Average Precision)**: Primary performance metric
- **Computational Cost**: MACs (Multiply-Accumulate operations)
- **Latency Measurements**: Device-specific inference timing

| Model Variant | mAP (CrowdPose) | mAP (COCO) | MACs |
|---------------|-----------------|------------|------|
| LitePose-Auto-L | 61.9 | 62.5 | 13.7G |
| LitePose-Auto-M | 59.9 | 59.8 | 7.8G |
| LitePose-Auto-S | 58.3 | 56.8 | 5.0G |
| LitePose-Auto-XS | 49.5 | 40.6 | 1.2G |

Sources: [README.md:162-168](), [README.md:180-229]()

## Pre-trained Checkpoints

The training workflow requires pre-trained checkpoints for optimal results:

- **COCO-Pretrain**: Foundation weights for COCO dataset training
- **CrowdPose-Pretrain**: Foundation weights for CrowdPose dataset training

These checkpoints provide initialization weights that significantly improve convergence and final performance compared to training from scratch.

### Complete Training Workflow Summary

```mermaid
graph TB
    subgraph "Prerequisites"
        A["Pre-trained Checkpoints<br/>COCO-Pretrain + CrowdPose-Pretrain"]
        B["Dataset Preparation<br/>COCO + CrowdPose"]
        C["Environment Setup<br/>PyTorch + Dependencies"]
    end
    
    subgraph "Super-net Training"
        D["python dist_train.py<br/>--cfg supermobile.yaml"]
        E["Super-net Checkpoint"]
    end
    
    subgraph "Model Extraction"
        F["python weight_transfer.py<br/>--superconfig search-*.json"]
        G["Extracted Weights"]
    end
    
    subgraph "Fine-tuning"
        H["python dist_train.py<br/>--cfg mobile.yaml<br/>--superconfig search-*.json"]
        I["Final Model"]
    end
    
    subgraph "Evaluation"
        J["python valid.py<br/>--cfg mobile.yaml<br/>--superconfig search-*.json"]
        K["Performance Results"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

Sources: [README.md:134-178]()

---

# Page: Running Inference

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nano_demo/README.md](nano_demo/README.md)
- [nano_demo/core/__init__.py](nano_demo/core/__init__.py)

</details>



This page provides a practical guide for deploying and running LitePose inference on edge devices, specifically focusing on the Jetson Nano demo implementation. It covers the complete inference pipeline, from environment setup to real-time pose estimation execution.

For information about training LitePose models, see [Training Workflow](#5.1). For details about the overall deployment architecture, see [Edge Deployment](#4).

## Setup and Execution

### Environment Installation

The LitePose inference demo requires a specific environment setup on Jetson Nano devices. The installation process involves three main components:

**PyTorch Installation**
```bash
wget https://nvidia.box.com/shared/static/2cqb9jwnncv9iii4u60vgd362x4rnkik.whl -O torch-1.9.0-cp36-cp36m-linux_aarch64.whl
sudo apt install python3-pip libopenblas-base libopenmpi-dev 
pip3 install Cython numpy torch-1.9.0-cp36-cp36m-linux_aarch64.whl
```

**TorchVision Installation**
```bash
sudo apt install libjpeg-dev zlib1g-dev libpython3-dev libavcodec-dev libavformat-dev libswscale-dev
git clone --branch release/0.10 https://github.com/pytorch/vision torchvision
cd torchvision && export BUILD_VERSION=0.10.0 && python3 setup.py install --user
```

**TVM Compilation Framework**
The system requires TVM with CUDA support enabled, including specific configuration changes:
- `USE_CUDA OFF` → `USE_CUDA ON`
- `USE_LLVM OFF` → `USE_LLVM ON`
- `USE_THRUST OFF` → `USE_THRUST ON`
- `USE_GRAPH_EXECUTOR_CUDA_GRAPH OFF` → `USE_GRAPH_EXECUTOR_CUDA_GRAPH ON`

### Running the Demo

Once the environment is configured, inference execution is straightforward:

```bash
python3 start.py
```

The demo automatically downloads the pre-trained model if not present and begins real-time pose estimation.

Sources: [nano_demo/README.md:9-74]()

## Inference Pipeline Architecture

### High-Level Processing Flow

```mermaid
flowchart TD
    A[start.py] --> B["get_cfg()"]
    A --> C["get_model_executor()"]
    B --> D["process()"]
    C --> D
    E["Camera Frame"] --> D
    
    D --> F["Image Preprocessing"]
    F --> G["Multi-scale Processing"]
    G --> H["TVM Executor"]
    H --> I["Heatmap Generation"]
    I --> J["HeatmapParser.parse()"]
    J --> K["get_annotated_image()"]
    K --> L["Annotated Output"]
    
    subgraph "TVM Integration"
        M["GraphModule"]
        N["CUDA Device"]
        O["DLPack Conversion"]
        H --> M
        M --> N
        M --> O
    end
    
    subgraph "Multi-scale Pipeline"
        P["resize_align_multi_scale()"]
        Q["get_multi_stage_outputs()"]
        R["aggregate_results()"]
        G --> P
        P --> Q
        Q --> R
        R --> I
    end
```

### Core Components Integration

```mermaid
graph TB
    subgraph "Configuration Management"
        A["cfg.pkl"]
        B["get_cfg()"]
        A --> B
    end
    
    subgraph "Model Loading"
        C["lite_pose_nano.tar"]
        D["tvm.runtime.load_module()"]
        E["GraphModule"]
        C --> D
        D --> E
    end
    
    subgraph "Inference Engine"
        F["executor()"]
        G["torch_to_dlpack()"]
        H["tvm.nd.from_dlpack()"]
        I["gmod.run()"]
        J["torch_from_dlpack()"]
        F --> G
        G --> H
        H --> I
        I --> J
    end
    
    subgraph "Processing Pipeline"
        K["transforms"]
        L["HeatmapParser"]
        M["get_multi_stage_outputs()"]
        N["aggregate_results()"]
        K --> M
        L --> N
        M --> N
    end
    
    B --> F
    E --> F
    F --> M
    N --> L
```

Sources: [nano_demo/core/__init__.py:35-80](), [nano_demo/core/__init__.py:83-103](), [nano_demo/core/__init__.py:106-116]()

## Key Components

### Model Executor and TVM Integration

The `get_model_executor()` function implements the core TVM-based inference engine:

| Component | Function | Implementation |
|-----------|----------|----------------|
| **Model Loading** | Load compiled TVM model | `tvm.runtime.load_module('checkpoints/lite_pose_nano.tar')` |
| **Device Setup** | Initialize CUDA device | `tvm.cuda()` |
| **Graph Module** | Create execution graph | `GraphModule(lib['default'](device))` |
| **Tensor Conversion** | PyTorch ↔ TVM conversion | `torch_to_dlpack()` and `torch_from_dlpack()` |

The executor function at [nano_demo/core/__init__.py:93-101]() handles the complete inference cycle:

```python
def executor(input: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
    input = torch_to_dlpack(input)
    input = tvm.nd.from_dlpack(input)
    gmod.set_input(0, input)
    gmod.run()
    device.sync()
    o0, o1 = gmod.get_output(0).to_dlpack(), gmod.get_output(1).to_dlpack()
    o0, o1 = torch_from_dlpack(o0), torch_from_dlpack(o1)
    return (o0, o1)
```

### Multi-Scale Processing Pipeline

The inference pipeline supports multiple scale factors for improved accuracy:

| Processing Stage | Function | Purpose |
|------------------|----------|---------|
| **Scale Iteration** | `sorted(cfg.TEST.SCALE_FACTOR, reverse=True)` | Process largest scales first |
| **Image Resizing** | `resize_align_multi_scale()` | Prepare input at each scale |
| **Inference** | `get_multi_stage_outputs()` | Generate heatmaps and tags |
| **Aggregation** | `aggregate_results()` | Combine multi-scale results |

### Heatmap Parsing and Pose Extraction

The system uses `HeatmapParser` for converting neural network outputs to pose keypoints:

```python
parser = HeatmapParser(cfg)
final_results = parser.parse(hmap, tmap, img_res / res)
```

The parsing process extracts keypoint coordinates from heatmaps and associative embedding tags, then scales them to the original image resolution.

Sources: [nano_demo/core/__init__.py:36-80](), [nano_demo/core/__init__.py:83-103]()

## Performance Characteristics

### Processing Pipeline Optimization

The inference system implements several optimizations for real-time performance:

| Optimization | Implementation | Benefit |
|--------------|----------------|---------|
| **TVM Compilation** | Pre-compiled model with CUDA graphs | Reduced inference latency |
| **DLPack Integration** | Zero-copy tensor sharing | Minimized memory transfers |
| **Multi-scale Batching** | Sequential scale processing | Memory efficiency |
| **CUDA Synchronization** | `device.sync()` calls | Proper GPU resource management |

### Configuration Parameters

Key performance-related configuration settings loaded by `get_cfg()`:

| Parameter | Value | Impact |
|-----------|-------|---------|
| `DATASET.INPUT_SIZE` | 448 | Input resolution trade-off |
| `DATASET.OUTPUT_SIZE` | [112, 224] | Heatmap resolution |
| `TEST.FLIP_TEST` | False | Disable test-time augmentation |
| `TEST.ADJUST` | False | Skip post-processing adjustment |
| `TEST.REFINE` | False | Disable refinement for speed |

### Memory and Computational Efficiency

The system processes images through a cropping strategy at [nano_demo/core/__init__.py:39-40]():

```python
img_res = min(h, w)
image = image[h // 2 - img_res // 2:h // 2 + img_res // 2, w // 2 - img_res // 2:w // 2 + img_res // 2]
```

This center-crop approach maintains aspect ratio while reducing computational load. The fixed resolution of 224x224 for base processing provides consistent performance characteristics.

Sources: [nano_demo/core/__init__.py:106-116](), [nano_demo/core/__init__.py:45-46](), [nano_demo/core/__init__.py:39-40]()