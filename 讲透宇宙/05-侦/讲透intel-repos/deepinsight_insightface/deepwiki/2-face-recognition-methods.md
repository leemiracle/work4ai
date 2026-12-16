<!-- source: DeepWiki mcp.deepwiki.com · repo deepinsight/insightface · page 2 Face Recognition Methods · fetched 2026-11-19 -->

# Face Recognition Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recognition/README.md](recognition/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the face recognition algorithms implemented in InsightFace. Face recognition methods are responsible for extracting discriminative features from aligned face images and comparing them for identity verification and identification tasks. These methods form the core of the InsightFace toolkit's recognition capabilities.

For information about face detection and alignment preprocessing steps, see [Face Detection and Alignment](#3). For details about the Python package interface to these methods, see [Face Analysis App](#5.1). For framework-specific implementation details, see [Framework Implementations](#4).

## Face Recognition in the InsightFace Pipeline

Face recognition operates as the feature extraction stage in the InsightFace analysis pipeline, following face detection and alignment:

**Face Recognition Pipeline Architecture**

```mermaid
graph LR
    input[Input Image] --> detect["Face Detection<br/>(SCRFD/RetinaFace)"]
    detect --> align["Face Alignment<br/>(landmark prediction)"]
    align --> extract["Feature Extraction<br/>(ArcFace/PartialFC/VPL)"]
    extract --> compare["Identity Comparison<br/>(cosine similarity)"]
    compare --> apps["Applications<br/>(verification/identification)"]
    
    subgraph "Feature Extraction Methods"
        arcface_torch["arcface_torch"]
        arcface_mxnet["arcface_mxnet"] 
        arcface_paddle["arcface_paddle"]
        partial_fc["partial_fc"]
        vpl["vpl"]
        subcenter["subcenter_arcface"]
        idmmd["idmmd"]
    end
    
    extract --> arcface_torch
    extract --> arcface_mxnet
    extract --> arcface_paddle
    extract --> partial_fc
    extract --> vpl
    extract --> subcenter
    extract --> idmmd
```

Sources: [recognition/README.md:1-49]()

## Implemented Recognition Methods

The InsightFace repository implements multiple state-of-the-art face recognition methods across different deep learning frameworks:

| Method | Publication | Framework Support | Primary Directory |
|--------|-------------|-------------------|------------------|
| ArcFace | CVPR'2019 | PyTorch, MXNet, Paddle, OneFlow | `arcface_torch/`, `arcface_mxnet/`, `arcface_paddle/`, `arcface_oneflow/` |
| PartialFC | CVPR'2022 | PyTorch, MXNet | `arcface_torch/`, `partial_fc/` |
| SubCenter ArcFace | ECCV'2020 | PyTorch | `subcenter_arcface/` |
| VPL | CVPR'2021 | PyTorch | `vpl/` |
| IDMMD | NeurIPS'2022 | PyTorch | `idmmd/` |

Sources: [recognition/README.md:31-42]()

## Core Recognition Method Architecture

The face recognition methods in InsightFace share a common architectural pattern while implementing different loss functions and training strategies:

**Recognition Method Implementation Structure**

```mermaid
graph TB
    subgraph "Common Architecture Pattern"
        backbone["Backbone Network<br/>(ResNet/IResNet/MobileFaceNet)"]
        embedding["Feature Embedding<br/>(512-dim normalized)"]
        head["Classification Head<br/>(method-specific)"]
    end
    
    subgraph "ArcFace Implementation"
        arcface_backbone["backbone.py<br/>(iresnet.py)"]
        arcface_head["head.py<br/>(ArcFace class)"]
        arcface_loss["losses.py<br/>(ArcFace loss)"]
    end
    
    subgraph "PartialFC Implementation"
        pfc_backbone["backbone.py"]
        pfc_head["partial_fc.py<br/>(PartialFC class)"]
        pfc_dist["dist_utils.py<br/>(distributed training)"]
    end
    
    subgraph "VPL Implementation"
        vpl_backbone["backbone.py"]
        vpl_head["head.py<br/>(VPL class)"]
        vpl_loss["losses.py<br/>(VPL loss)"]
    end
    
    backbone --> embedding
    embedding --> head
    
    arcface_backbone --> arcface_head
    arcface_head --> arcface_loss
    
    pfc_backbone --> pfc_head
    pfc_head --> pfc_dist
    
    vpl_backbone --> vpl_head
    vpl_head --> vpl_loss
```

Sources: [recognition/README.md:31-42]()

## Training and Evaluation Framework

All recognition methods implement standardized training and evaluation procedures:

**Training Pipeline Components**

```mermaid
graph TB
    subgraph "Training Components"
        dataset["Dataset Loading<br/>(MXNet RecordIO/PyTorch Dataset)"]
        config["Configuration<br/>(configs/ directory)"]
        trainer["Training Script<br/>(train.py)"]
        scheduler["Learning Rate Scheduler<br/>(lr_scheduler.py)"]
        optimizer["Optimizer<br/>(SGD/AdamW)"]
        callback["Callbacks<br/>(validation/logging)"]
    end
    
    subgraph "Evaluation Components"
        eval_script["Evaluation Script<br/>(eval.py)"]
        verification["Verification Protocol<br/>(LFW/CFP-FP/IJB-C)"]
        metrics["Metrics Calculation<br/>(accuracy/TAR@FAR)"]
        model_export["Model Export<br/>(ONNX/TensorRT)"]
    end
    
    config --> dataset
    config --> trainer
    trainer --> scheduler
    trainer --> optimizer
    trainer --> callback
    
    eval_script --> verification
    verification --> metrics
    metrics --> model_export
```

Sources: [recognition/README.md:19-26]()

## Method-Specific Features

### ArcFace Family
- **Core Implementation**: Additive Angular Margin Loss for deep face recognition
- **Multi-Framework Support**: PyTorch, MXNet, PaddlePaddle, OneFlow implementations
- **Key Classes**: `ArcFace`, `ArcMarginProduct`, `CombinedMarginLoss`

### PartialFC
- **Purpose**: Distributed training framework for large-scale face recognition
- **Scalability**: Supports training on datasets with millions of identities
- **Key Components**: `PartialFC`, `PartialFCAdamW`, distributed sampling strategies

### Specialized Methods
- **SubCenter ArcFace**: Handles intra-class variation through sub-center learning
- **VPL**: Variational Prototype Learning for few-shot recognition scenarios
- **IDMMD**: Identity-aware Maximum Mean Discrepancy for domain adaptation

Sources: [recognition/README.md:31-42]()

## Dataset and Evaluation Integration

The recognition methods integrate with standardized datasets and evaluation protocols:

| Component | Purpose | Location |
|-----------|---------|----------|
| Dataset Preparation | Data loading and preprocessing | `_datasets_/` |
| Evaluation Protocols | Standardized testing procedures | `_evaluation_/` |
| Benchmark Results | Performance comparisons | Method-specific README files |

Face recognition datasets include MS1M, Glint360K, and WebFace42M, while evaluation covers LFW, CFP-FP, AgeDB, and IJB-C benchmarks.

Sources: [recognition/README.md:19-26]()

## Integration with InsightFace Ecosystem

The recognition methods are integrated into the broader InsightFace ecosystem through:

- **Python Package**: Accessible via `insightface.app.FaceAnalysis`
- **Model Zoo**: Pre-trained models available for download
- **Web Services**: Deployed in recognition demos and applications
- **C++ SDK**: Available through InspireFace for production deployment

For detailed usage instructions, see the framework-specific documentation in [Framework Implementations](#4) and the Python package guide in [Face Analysis App](#5.1).

Sources: [recognition/README.md:1-49]()

---

