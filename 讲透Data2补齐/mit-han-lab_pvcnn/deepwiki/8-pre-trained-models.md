<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/pvcnn · page 8 Pre-trained Models · fetched 2026-11-22 -->

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of available pre-trained models in the PVCNN repository, their performance metrics, and instructions for using them. If you're looking for information about training new models from scratch, see [Training and Evaluation](#4).

## Overview

PVCNN offers various pre-trained models for three datasets: S3DIS, ShapeNet, and KITTI. These models demonstrate different accuracy-efficiency tradeoffs through various architectural configurations. The pre-trained models serve as benchmarks and starting points for transfer learning or inference tasks.

```mermaid
flowchart TD
    subgraph "Pre-trained Model Types"
        S3DIS["S3DIS Models"]
        ShapeNet["ShapeNet Models"]
        KITTI["KITTI Models"]
        
        S3DIS --> PointNet["PointNet (Baseline)"]
        S3DIS --> PVCNN_S3DIS["PVCNN Variants"]
        S3DIS --> PVCNN2_S3DIS["PVCNN++ Variants"]
        
        ShapeNet --> PointNet_SN["PointNet (Baseline)"]
        ShapeNet --> PointNet2_SN["PointNet++ Variants"]
        ShapeNet --> PVCNN_SN["PVCNN Variants"]
        ShapeNet --> PVCNN_DML["PVCNN with DML"]
        
        KITTI --> FrustumPointNet["Frustum PointNet"]
        KITTI --> FrustumPointNet2["Frustum PointNet++"]
        KITTI --> FrustumPVCNNE["Frustum PVCNN-E"]
    end
```

Sources: [README.md:68-127]()

## Available Pre-trained Models

### S3DIS Models

The S3DIS (Stanford 3D Indoor Semantics) models are trained for semantic segmentation of indoor scenes. The table below shows the performance of various models on Area 5 of the S3DIS dataset.

| Model | Download Link | Overall Accuracy | mIoU |
|-------|--------------|-----------------|------|
| PointNet (Reproduce) | [Download](https://hanlab.mit.edu/files/pvcnn/s3dis.pointnet.area5.pth.tar) | 80.46% | 44.03% |
| PVCNN (0.125×C) | [Download](https://hanlab.mit.edu/files/pvcnn/s3dis.pvcnn.area5.c0p125.pth.tar) | 82.79% | 48.75% |
| PVCNN (0.25×C) | [Download](https://hanlab.mit.edu/files/pvcnn/s3dis.pvcnn.area5.c0p25.pth.tar) | 85.00% | 53.08% |
| PVCNN (1×C) | [Download](https://hanlab.mit.edu/files/pvcnn/s3dis.pvcnn.area5.c1.pth.tar) | 86.47% | 56.64% |
| PVCNN++ (0.5×C) | [Download](https://hanlab.mit.edu/files/pvcnn/s3dis.pvcnn2.area5.c0p5.pth.tar) | 86.88% | 58.30% |
| PVCNN++ (1×C) | [Download](https://hanlab.mit.edu/files/pvcnn/s3dis.pvcnn2.area5.c1.pth.tar) | 87.48% | 59.02% |

Notes:
- The "C" multiplier refers to the channel capacity (width) of the network
- "Overall Accuracy" is the per-point accuracy across all classes
- "mIoU" is the mean Intersection over Union, a standard metric for segmentation tasks

Sources: [README.md:73-88]()

### ShapeNet Models

The ShapeNet models are trained for part segmentation of 3D shapes. The table below shows their performance in terms of mean IoU.

| Model | Download Link | mIoU |
|-------|--------------|------|
| PointNet (Reproduce) | [Download](https://hanlab.mit.edu/files/pvcnn/shapenet.pointnet.pth.tar) | 83.5% |
| PVCNN (0.25×C) | [Download](https://hanlab.mit.edu/files/pvcnn/shapenet.pvcnn.c0p25.pth.tar) | 84.9% |
| PointNet++ SSG | [Download](https://hanlab.mit.edu/files/pvcnn/shapenet.pointnet2ssg.pth.tar) | 85.1% |
| PVCNN (0.25×C, DML) | [Download](https://hanlab.mit.edu/files/pvcnn/shapenet.pvcnn.c0p25.dml.pth.tar) | 85.1% |
| PointNet++ MSG | [Download](https://hanlab.mit.edu/files/pvcnn/shapenet.pointnet2msg.pth.tar) | 85.3% |
| PVCNN (0.5×C) | [Download](https://hanlab.mit.edu/files/pvcnn/shapenet.pvcnn.c0p5.pth.tar) | 85.5% |
| PVCNN (1×C) | [Download](https://hanlab.mit.edu/files/pvcnn/shapenet.pvcnn.c1.pth.tar) | 85.8% |
| PVCNN (DML) | [Download](https://hanlab.mit.edu/files/pvcnn/shapenet.pvcnn.c1.dml.pth.tar) | 86.1% |

Notes:
- "DML" refers to Distillation Metric Learning, a technique used to improve model performance
- "SSG" stands for Single-Scale Grouping in PointNet++
- "MSG" stands for Multi-Scale Grouping in PointNet++

Sources: [README.md:90-108]()

### KITTI Models

The KITTI models are designed for 3D object detection in autonomous driving scenarios, using the Frustum-based approach. Performance is measured on the validation set.

| Model | Download Link | Car (Easy/Moderate/Hard) | Pedestrian (Easy/Moderate/Hard) | Cyclist (Easy/Moderate/Hard) |
|-------|--------------|--------------------------|--------------------------------|------------------------------|
| Frustum PointNet | [Download](https://hanlab.mit.edu/files/pvcnn/kitti.frustum.pointnet.pth.tar) | 85.24/71.63/63.79 | 66.44/56.90/50.43 | 77.14/56.46/52.79 |
| Frustum PointNet++ | [Download](https://hanlab.mit.edu/files/pvcnn/kitti.frustum.pointnet2.pth.tar) | 84.72/71.99/64.20 | 68.40/60.03/52.61 | 75.56/56.74/53.33 |
| Frustum PVCNN-E | [Download](https://hanlab.mit.edu/files/pvcnn/kitti.frustum.pvcnne.pth.tar) | 85.25/72.12/64.24 | 70.60/61.24/56.25 | 78.10/57.45/53.65 |

Notes:
- Values represent average precision (AP) at 0.7 IoU threshold for cars and 0.5 IoU for pedestrians and cyclists
- Easy/Moderate/Hard refers to the difficulty levels defined in the KITTI benchmark
- Results shown are the average of 20 measurements with different random seeds
- PVCNN-E is the efficient version of PVCNN optimized for the KITTI dataset

Sources: [README.md:111-127]()

## Model Variants Architecture

```mermaid
flowchart LR
    subgraph "Base Models"
        PointNet["PointNet"]
        PVCNN["PVCNN"]
        PVCNN2["PVCNN++"]
    end
    
    subgraph "Channel Capacity Variants"
        PVCNN_C0125["PVCNN 0.125×C"]
        PVCNN_C025["PVCNN 0.25×C"]
        PVCNN_C05["PVCNN 0.5×C"]
        PVCNN_C1["PVCNN 1×C"]
        PVCNN2_C05["PVCNN++ 0.5×C"]
        PVCNN2_C1["PVCNN++ 1×C"]
    end
    
    subgraph "Task-Specific Variants"
        PVCNN_DML["PVCNN with DML"]
        FPVCNNE["Frustum PVCNN-E"]
    end
    
    PVCNN --> PVCNN_C0125
    PVCNN --> PVCNN_C025
    PVCNN --> PVCNN_C05
    PVCNN --> PVCNN_C1
    PVCNN --> PVCNN_DML
    PVCNN --> FPVCNNE
    
    PVCNN2 --> PVCNN2_C05
    PVCNN2 --> PVCNN2_C1
```

Sources: [README.md:68-127]()

## Accuracy-Efficiency Tradeoff

The PVCNN models offer different tradeoffs between accuracy and computational efficiency through various channel capacity configurations:

```mermaid
flowchart LR
    subgraph "Increasing Accuracy →"
        subgraph "Increasing Computational Cost →"
            PVCNN_C0125["PVCNN 0.125×C"]
            PVCNN_C025["PVCNN 0.25×C"]
            PVCNN_C05["PVCNN 0.5×C"]
            PVCNN_C1["PVCNN 1×C"]
            PVCNN2_C05["PVCNN++ 0.5×C"]
            PVCNN2_C1["PVCNN++ 1×C"]
        end
    end
    
    PVCNN_C0125 --- PVCNN_C025
    PVCNN_C025 --- PVCNN_C05
    PVCNN_C05 --- PVCNN_C1
    PVCNN_C1 --- PVCNN2_C05
    PVCNN2_C05 --- PVCNN2_C1
```

Sources: [README.md:73-108]()

## Using Pre-trained Models

### Loading and Running Inference

To use a pre-trained model for inference, you'll need to:

1. Download the model checkpoint
2. Run the evaluation script with the appropriate configuration

The basic command structure is:

```bash
python train.py [config-file] --devices [gpu-ids] --evaluate --configs.evaluate.best_checkpoint_path [path-to-model]
```

Sources: [README.md:129-147]()

### Example Commands

#### S3DIS Evaluation

```bash
# Evaluate PVCNN on Area 5 of S3DIS using GPUs 0 and 1
python train.py configs/s3dis/pvcnn/area5.py --devices 0,1 --evaluate --configs.evaluate.best_checkpoint_path s3dis.pvcnn.area5.c1.pth.tar
```

#### KITTI Evaluation

```bash
# Evaluate Frustum PVCNN-E on KITTI with multiple measurements
python train.py configs/kitti/frustum/pvcnne.py --devices 0 --evaluate --configs.evaluate.best_checkpoint_path kitti.frustum.pvcnne.pth.tar --configs.evaluate.num_tests 20
```

Sources: [README.md:129-147]()

## Inference Pipeline

```mermaid
flowchart TD
    Download["Download Pre-trained Model"] --> ConfigSelect["Select Configuration File"]
    ConfigSelect --> Command["Run Evaluation Command"]
    Command --> DataLoading["Data Loading and Preprocessing"]
    DataLoading --> ModelLoad["Load Model Weights"]
    ModelLoad --> Inference["Run Inference"]
    Inference --> PostProcessing["Post-processing"]
    PostProcessing --> Evaluation["Calculate Metrics"]
    Evaluation --> Results["Display Results"]
```

Sources: [README.md:129-147]()

## Model Selection Guide

When choosing a pre-trained model for your task, consider the following:

- **Dataset similarity**: Select a model trained on a dataset similar to your target application
- **Performance requirements**: For higher accuracy, choose PVCNN++ or PVCNN with higher channel capacity
- **Resource constraints**: For efficient inference on limited hardware, use smaller models (e.g., PVCNN 0.125×C)
- **Task requirements**:
  - For semantic segmentation of indoor scenes, use S3DIS models
  - For part segmentation of 3D objects, use ShapeNet models
  - For 3D object detection in driving scenes, use KITTI models

Sources: [README.md:68-127]()

## Notes on Reproducibility

- The accuracy reported in the paper might vary slightly from the provided models as some were retrained for reproducibility
- For KITTI evaluation, results can vary due to random sampling in Frustum PointNets
- The official results are an average of 20 measurements with different random seeds

Sources: [README.md:68-127]()