<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/litepose · page 2 LitePose Architecture · fetched 2026-11-22 -->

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

