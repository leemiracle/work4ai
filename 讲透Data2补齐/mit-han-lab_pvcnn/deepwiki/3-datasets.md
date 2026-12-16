<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/pvcnn · page 3 Datasets · fetched 2026-11-22 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasets/__init__.py](datasets/__init__.py)

</details>



This page provides an overview of the datasets supported by PVCNN and how they are processed within the system. PVCNN primarily supports three main 3D point cloud datasets: S3DIS, ShapeNet, and KITTI. Each dataset serves different purposes in 3D deep learning tasks such as semantic segmentation, part segmentation, and object detection.

For specific model architectures that work with these datasets, see [PVCNN Architecture](#2.1) and [PVCNN++ Architecture](#2.2). For training and evaluation procedures, see [Training and Evaluation](#4).

## Dataset Overview

PVCNN supports the following 3D point cloud datasets:

| Dataset | Task | Description | Preparation Script |
|---------|------|-------------|-------------------|
| S3DIS | Semantic Segmentation | Stanford 3D Indoor Scene Dataset with room scenes labeled with object categories | `data/s3dis/prepare_data.py` |
| ShapeNet | Part Segmentation | Dataset containing 3D models with part annotations | `data/shapenet/download.sh` |
| KITTI | 3D Object Detection | Autonomous driving dataset with annotated 3D object bounding boxes | `data/kitti/frustum/download.sh` |

## Dataset Processing Pipeline

The datasets follow a consistent processing pipeline from raw data to model-ready format:

```mermaid
flowchart TD
    RawData["Raw Dataset Files"] --> DataPrep["Data Preparation Scripts"]
    DataPrep --> ProcessedData["Processed Point Cloud Data"]
    ProcessedData --> DatasetClass["Dataset Classes"]
    DatasetClass --> DataLoader["PyTorch DataLoader"]
    DataLoader --> Model["PVCNN Models"]

    subgraph "Data Preparation"
        S3DISPrep["prepare_data.py (S3DIS)"]
        ShapeNetPrep["download.sh (ShapeNet)"]
        KITTIPrep["download.sh (KITTI)"]
    end

    DataPrep --> S3DISPrep
    DataPrep --> ShapeNetPrep
    DataPrep --> KITTIPrep
```

Sources: [README.md:28-55]()

## Dataset Implementation Details

The dataset classes in PVCNN handle data loading, caching, preprocessing, and augmentation. They all follow a similar structure as PyTorch dataset classes.

```mermaid
classDiagram
    class Dataset {
        +__init__(root, split)
        +__getitem__(index)
        +__len__()
        +process_data()
        +transform_points()
    }
    
    class S3DIS {
        +cache: Dict
        +points: ndarray
        +labels: ndarray
        +prepare_data()
        +load_data()
    }
    
    class ShapeNet {
        +cache: Dict
        +points: ndarray
        +labels: ndarray
        +process_cat()
        +augment_points()
    }
    
    class KITTIFrustum {
        +cache: Dict
        +points: ndarray
        +boxes: ndarray
        +frustum_rotation()
        +get_center_view_point_set()
    }
    
    Dataset <|-- S3DIS
    Dataset <|-- ShapeNet
    Dataset <|-- KITTIFrustum
```

Sources: [datasets/__init__.py](), [README.md:180-187]()

## S3DIS Dataset

The Stanford 3D Indoor Scene Dataset (S3DIS) is used for semantic segmentation tasks. It contains 3D point cloud data of indoor environments with point-level semantic annotations.

### Data Preparation

S3DIS data preparation follows the process from PointCNN:

1. Download the raw dataset from Stanford
2. Run the preparation script to process the data
3. The script converts the raw data into a format suitable for training

```bash
python data/s3dis/prepare_data.py -d [path to unzipped dataset dir]
```

This creates a processed version of the dataset that the `S3DIS` dataset class can load.

### Dataset Configuration

S3DIS is typically used with area-based cross-validation, where one area (e.g., Area 5) is held out for testing:

```
configs/s3dis/pvcnn/area5/c1.py  # Configuration for PVCNN (full channels) on Area 5
configs/s3dis/pvcnn/area5/c0p5.py  # Configuration for PVCNN (0.5x channels) on Area 5
```

Sources: [README.md:30-37](), [README.md:180-182]()

## ShapeNet Dataset

ShapeNet is used for part segmentation tasks, where the goal is to predict part categories for each point in a 3D model.

### Data Preparation

ShapeNet data is prepared using a download script:

```bash
./data/shapenet/download.sh
```

This script downloads and processes the ShapeNet part segmentation dataset following the preprocessing steps from PointNet++.

### Model Performance

PVCNN achieves competitive performance on ShapeNet part segmentation tasks, with various model configurations available:

| Model | mIoU |
|-------|------|
| PVCNN (0.25 x C) | 84.9 |
| PVCNN (0.5 x C) | 85.5 |
| PVCNN (1.0 x C) | 85.8 |
| PVCNN (DML) | 86.1 |

Sources: [README.md:40-45](), [README.md:90-108]()

## KITTI Dataset

The KITTI dataset is used for 3D object detection tasks in autonomous driving scenarios. PVCNN implements a Frustum-based approach similar to Frustum PointNets.

### Data Preparation

To prepare the KITTI dataset:

1. Download the ground truth labels
2. Run the download script for the Frustum format:

```bash
unzip data_object_label_2.zip
mv training/label_2 data/kitti/ground_truth
./data/kitti/frustum/download.sh
```

### Frustum-based Detection

PVCNN uses a Frustum-based approach for 3D object detection on KITTI:

```mermaid
flowchart LR
    subgraph "Frustum Detection Pipeline"
        direction LR
        Image["2D Image Detection"] --> FrustumProposal["Frustum Proposal"]
        FrustumProposal --> PointCloud["Extract Point Cloud in Frustum"]
        PointCloud --> PVCNNE["Frustum PVCNNE"]
        PVCNNE --> BBox["3D Bounding Box Prediction"]
    end
```

The Frustum PVCNN (Efficient) model achieves state-of-the-art performance on the KITTI validation set, outperforming Frustum PointNet and Frustum PointNet++.

Sources: [README.md:47-55](), [README.md:111-126](), [README.md:187-189]()

## Common Dataset Operations

All dataset implementations in PVCNN include several common operations:

1. **Point Sampling**: Uniform or farthest point sampling to maintain a fixed number of points
2. **Normalization**: Normalizing point coordinates to a standard range
3. **Augmentation**: Data augmentation techniques like rotation, scaling, and jittering
4. **Caching**: Caching processed data to improve training efficiency

### Point Cloud Preprocessing

Point cloud preprocessing typically involves:

1. Loading raw point data (often from PLY or H5 files)
2. Sampling a fixed number of points
3. Normalizing coordinates
4. Extracting or computing features (like normals)
5. Applying transformations or augmentations

During training, these preprocessed point clouds are passed to the dataloader, which organizes them into batches for the PVCNN models.

Sources: [README.md:182-187]()

## Dataset Evaluation

Each dataset has specific evaluation metrics and procedures:

- **S3DIS**: Evaluated using mean Intersection over Union (mIoU) and overall accuracy
- **ShapeNet**: Evaluated using mean Intersection over Union (mIoU) across all parts
- **KITTI**: Evaluated on the validation set using average precision for car, pedestrian, and cyclist categories at easy, moderate, and hard difficulty levels

Testing pre-trained models on these datasets can be done using the `train.py` script with the `--evaluate` flag:

```bash
python train.py [config-file] --devices [gpu-ids] --evaluate --configs.evaluate.best_checkpoint_path [path to model checkpoint]
```

Sources: [README.md:129-147](), [README.md:189]()

---

