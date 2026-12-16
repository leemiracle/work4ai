<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/litepose · page 3 Training System · fetched 2026-11-22 -->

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

