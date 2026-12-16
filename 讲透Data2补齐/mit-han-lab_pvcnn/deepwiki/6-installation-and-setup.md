<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/pvcnn · page 6 Installation and Setup · fetched 2026-11-22 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing dependencies and setting up the PVCNN repository. It covers environment setup, repository installation, data preparation, and verification of the installation. For information about training and evaluating models, see [Training and Evaluation](#4).

## Overview

Setting up PVCNN involves several steps, from preparing the environment to preparing the datasets. The following diagram outlines the complete setup process:

```mermaid
flowchart TD
    subgraph "Setup Process"
        A["Environment Setup"] --> B["Repository Installation"]
        B --> C["Install Dependencies"]
        C --> D["Data Preparation"]
        D --> E["Verify Installation"]
    end
    
    subgraph "Dataset Preparation"
        D --> D1["S3DIS Dataset"]
        D --> D2["ShapeNet Dataset"]
        D --> D3["KITTI Dataset"]
    end
    
    subgraph "Verification Methods"
        E --> E1["Run Inference with Pretrained Models"]
        E --> E2["Test Training Pipeline"]
    end
```

Sources: [README.md:14-173]()

## System Requirements

PVCNN has been tested and optimized for the following system specifications:

```mermaid
flowchart LR
    subgraph "Hardware Requirements"
        GPU["GPU with CUDA Support"]
        RAM["Sufficient RAM (≥16GB recommended)"]
        Storage["Storage for Datasets (≥100GB recommended)"]
    end
    
    subgraph "Software Requirements"
        OS["Linux/Windows/macOS"]
        Python["Python ≥ 3.7"]
        PyTorch["PyTorch ≥ 1.3"]
        CUDA["CUDA Toolkit (for GPU acceleration)"]
    end
```

Sources: [README.md:14-19]()

## Installation Steps

### 1. Setting Up a Python Environment

It's recommended to create a dedicated virtual environment for PVCNN:

```bash
# Using conda (recommended)
conda create -n pvcnn python=3.7
conda activate pvcnn

# Alternatively, using venv
python -m venv pvcnn_env
source pvcnn_env/bin/activate  # On Windows, use: pvcnn_env\Scripts\activate
```

### 2. Cloning the Repository

Clone the PVCNN repository from GitHub:

```bash
git clone https://github.com/mit-han-lab/pvcnn.git
cd pvcnn
```

### 3. Installing Dependencies

PVCNN requires several libraries, all listed in the requirements.txt file:

```bash
pip install -r requirements.txt
```

The key dependencies include:

| Library | Purpose | Minimum Version |
|---------|---------|-----------------|
| PyTorch | Deep learning framework | ≥ 1.3 |
| numba | JIT compiler for numerical functions | - |
| numpy | Numerical computing | - |
| scipy | Scientific computing | - |
| six | Python 2/3 compatibility | - |
| tensorboardX | Visualization tool | ≥ 1.2 |
| tqdm | Progress bar | - |
| plyfile | PLY file handling | - |
| h5py | HDF5 file handling | - |

Sources: [README.md:16-26](), [requirements.txt:1-9]()

### 4. CUDA Setup

For optimal performance, PVCNN uses CUDA-accelerated operations. Ensure your system has a compatible NVIDIA GPU with CUDA installed. The PyTorch installation should automatically detect and use your CUDA installation.

```mermaid
flowchart TD
    subgraph "CUDA Setup Hierarchy"
        CUDA["CUDA Toolkit"] --> PyTorchCUDA["PyTorch with CUDA Support"]
        PyTorchCUDA --> PVCNN["PVCNN Custom CUDA Operations"]
    end
    
    subgraph "Custom CUDA Operations"
        Voxelization["Voxelization"]
        Devoxelization["Devoxelization"]
        BallQuery["Ball Query"]
        FPS["Furthest Point Sampling"]
    end
    
    PVCNN --> Voxelization
    PVCNN --> Devoxelization
    PVCNN --> BallQuery
    PVCNN --> FPS
```

Sources: [README.md:184-185]()

## Data Preparation

PVCNN supports several 3D point cloud datasets. Each dataset requires specific preparation steps.

```mermaid
flowchart LR
    subgraph "Data Preparation Process"
        RawData["Raw Dataset Files"] --> ProcessingScripts["Processing Scripts"]
        ProcessingScripts --> ProcessedData["Processed Dataset"]
        ProcessedData --> DataLoader["PyTorch DataLoader"]
        DataLoader --> Training["Training/Evaluation"]
    end
```

Sources: [README.md:28-55]()

### S3DIS Dataset

The Stanford 3D Indoor Semantics (S3DIS) dataset is used for 3D semantic segmentation tasks.

1. Download the dataset from [Stanford 3D Indoor Semantics](http://buildingparser.stanford.edu/dataset.html)
2. Run the preparation script:

```bash
python data/s3dis/prepare_data.py -d [path to unzipped dataset dir]
```

Sources: [README.md:30-37]()

### ShapeNet Dataset

ShapeNet is used for part segmentation tasks.

1. Run the download script:

```bash
./data/shapenet/download.sh
```

This script automatically downloads and processes the dataset.

Sources: [README.md:39-45]()

### KITTI Dataset

KITTI is used for 3D object detection tasks, particularly with Frustum-PointNet backbone.

1. Download the ground truth labels:
   - Download from [KITTI Object Labels](http://www.cvlibs.net/download.php?file=data_object_label_2.zip)

2. Extract and place the labels:

```bash
unzip data_object_label_2.zip
mv training/label_2 data/kitti/ground_truth
```

3. Run the download script:

```bash
./data/kitti/frustum/download.sh
```

Sources: [README.md:47-55]()

## Data Organization

After preparation, your data directory structure should look like this:

```
pvcnn/
├── data/
│   ├── s3dis/
│   │   ├── prepared_data/
│   │   │   ├── Area_1/
│   │   │   ├── Area_2/
│   │   │   └── ...
│   ├── shapenet/
│   │   ├── shapenetcore_partanno_segmentation_benchmark_v0/
│   │   │   ├── 02691156/
│   │   │   ├── 02773838/
│   │   │   └── ...
│   └── kitti/
│       ├── ground_truth/
│       ├── frustum/
│       │   ├── training/
│       │   └── testing/
```

## Verifying Installation

You can verify your installation by running inference with pretrained models.

### Testing with Pretrained Models

PVCNN provides several pretrained models that can be downloaded to test the installation. For example, to test PVCNN on S3DIS:

```bash
# Download a pretrained model (if not already downloaded)
# Example URL: https://hanlab.mit.edu/files/pvcnn/s3dis.pvcnn.area5.c1.pth.tar

# Run evaluation
python train.py configs/s3dis/pvcnn/area5.py --devices 0,1 --evaluate --configs.evaluate.best_checkpoint_path s3dis.pvcnn.area5.c1.pth.tar
```

For KITTI evaluation:

```bash
python train.py configs/kitti/frustum/pvcnne.py --devices 0 --evaluate --configs.evaluate.best_checkpoint_path kitti.frustum.pvcnne.pth.tar --configs.evaluate.num_tests 20
```

Sources: [README.md:129-147]()

### Test Training Pipeline

You can also verify the installation by running a short training job:

```bash
python train.py configs/s3dis/pvcnn/area5/c1.py --devices 0,1 --configs.train.num_epochs 1
```

This will run one epoch of training, which is sufficient to verify that the system is working correctly.

Sources: [README.md:149-173]()

## Troubleshooting

### Common Installation Issues

1. **CUDA compatibility issues**: Ensure PyTorch is installed with the correct CUDA version for your system
   ```bash
   # Check PyTorch CUDA compatibility
   python -c "import torch; print(torch.version.cuda)"
   ```

2. **Missing dependencies**: If you encounter import errors, ensure all dependencies are installed:
   ```bash
   pip install -r requirements.txt
   ```

3. **Dataset preparation errors**: Make sure the dataset paths are correct when running the preparation scripts

### Performance Optimization

For optimal performance, consider:

1. **GPU Memory**: Monitor GPU memory usage. You may need to adjust batch sizes based on your available GPU memory.
2. **Preprocessing**: Point cloud preprocessing can be memory-intensive. Consider reducing the number of points if memory is limited.
3. **Multi-GPU Training**: For faster training, distribute the workload across multiple GPUs using the `--devices` argument.

## Next Steps

After successfully setting up the PVCNN repository, you can:

1. Learn about the [PVCNN Architecture](#2) and its key components
2. Explore the [Training Pipeline](#4.1) to understand how to train models on your own data
3. Check out [Pre-trained Models](#8) to use them for inference on your datasets

Sources: [README.md:67-127]()

---

