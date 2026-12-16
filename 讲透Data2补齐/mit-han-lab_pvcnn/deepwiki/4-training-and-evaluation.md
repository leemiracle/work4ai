<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/pvcnn · page 4 Training and Evaluation · fetched 2026-11-22 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the training and evaluation pipeline for PVCNN models. It covers how to train models from scratch, how to evaluate model performance, and how to use pretrained models. For information about the configuration system used for training and evaluation, see [Configuration System](#5). For details about specific model architectures, see [Architecture](#2).

## Overview of Training and Evaluation Pipeline

The PVCNN training and evaluation pipeline follows a standard PyTorch workflow with some specific components for point cloud processing. The following diagram illustrates the high-level process:

```mermaid
flowchart TD
    Config["Configuration Files"] --> Train["train.py"]
    
    Dataset["Dataset Classes"] --> DataLoader["Data Loaders"]
    DataLoader --> Train
    
    Train --> Model["Model Initialization"]
    Model --> Forward["Forward Pass"]
    Forward --> Loss["Loss Calculation"]
    Loss --> Backward["Backward Pass"]
    Backward --> Optimizer["Optimizer Step"]
    Optimizer --> LRScheduler["LR Scheduler"]
    
    LRScheduler --> NextEpoch{"Next Epoch?"}
    NextEpoch -->|"Yes"| Forward
    NextEpoch -->|"No"| EvalMode["Evaluation Mode"]
    
    EvalMode --> EvalForward["Forward Pass"]
    EvalForward --> Metrics["Calculate Metrics"]
    Metrics --> SaveCheckpoint["Save Best Checkpoint"]
    
    SaveCheckpoint --> PretrainedModels["Pretrained Models"]
```

Sources: [README.md:149-167]()

## Training Process

The training process is managed by the `train.py` script at the root of the repository. This script handles configuration loading, model initialization, data loading, and the training loop.

### Basic Training Command

To train a model, use the following command pattern:

```bash
python train.py [config-file] --devices [gpu-ids]
```

For example, to train PVCNN on S3DIS (holding out Area 5) using GPUs 0 and 1:

```bash
python train.py configs/s3dis/pvcnn/area5/c1.py --devices 0,1
```

Sources: [README.md:149-163]()

### Training Components Relationship

```mermaid
graph TD
    subgraph "Training Entry Point"
        train["train.py"]
    end
    
    subgraph "Configuration Loading"
        configs["configs module"] --> configLoad["load_config()"]
        train --> configLoad
    end
    
    subgraph "Data Pipeline"
        dataloaders["Dataloaders"]
        datasets["Dataset Classes"]
        datasets --> dataloaders
        train --> dataloaders
    end
    
    subgraph "Model Initialization"
        model["PVCNN/PVCNN++"]
        optimizer["Optimizer"]
        criterion["Loss Function"]
        train --> model
        train --> optimizer
        train --> criterion
    end
    
    subgraph "Training Loop"
        loop["train_epoch()"]
        meters["Meters (metrics)"]
        checkpoint["Checkpointing"]
        train --> loop
        loop --> meters
        loop --> checkpoint
    end
    
    subgraph "Evaluation"
        eval["eval_epoch()"]
        metricCalculation["Metric Calculation"]
        train --> eval
        eval --> metricCalculation
    end
```

Sources: [README.md:149-173]()

### Training Flow

During training, the system:

1. Loads the configuration from the specified config file
2. Sets up data loaders for the specified dataset
3. Initializes the model, optimizer, and loss function
4. Iterates through epochs, performing:
   - Forward pass through the model
   - Loss calculation
   - Backward pass (gradient computation)
   - Optimizer step
   - Learning rate scheduling
5. Periodically evaluates the model on validation data
6. Saves checkpoints for the best-performing models

**Note**: The metrics displayed during training (accuracies and IoUs) are rough estimations. For accurate evaluation, you should run the evaluation command after training is complete.

Sources: [README.md:164-167]()

## Evaluation Process

Evaluation is performed to accurately measure the model's performance on test data. The evaluation process can be run on trained models or pretrained models downloaded from the repository.

### Basic Evaluation Command

To evaluate a model, use the following command pattern:

```bash
python train.py [config-file] --devices [gpu-ids] --evaluate
```

To evaluate a downloaded pretrained model:

```bash
python train.py [config-file] --devices [gpu-ids] --evaluate --configs.evaluate.best_checkpoint_path [path to model checkpoint]
```

For example, to evaluate PVCNN on GPU 0,1 (with 4096 points on Area 5 of S3DIS):

```bash
python train.py configs/s3dis/pvcnn/area5.py --devices 0,1 --evaluate --configs.evaluate.best_checkpoint_path s3dis.pvcnn.area5.c1.pth.tar
```

Sources: [README.md:129-141]()

### Dataset-Specific Evaluation

Different datasets have specific evaluation protocols:

#### S3DIS Evaluation
Evaluation on S3DIS follows the protocol established in PointCNN, calculating overall accuracy and mean IoU (mIoU) across the semantic classes.

#### ShapeNet Evaluation
ShapeNet evaluation follows the PointNet protocol, calculating mean IoU for part segmentation.

#### KITTI Evaluation
For KITTI dataset (Frustum-based models), evaluation includes multiple measurements to eliminate the effects of random sampling:

```bash
python train.py configs/kitti/frustum/pvcnne.py --devices 0 --evaluate --configs.evaluate.best_checkpoint_path kitti.frustum.pvcnne.pth.tar --configs.evaluate.num_tests [#measurements]
```

The evaluation calculates average precision (AP) for Easy, Moderate, and Hard categories across car, pedestrian, and cyclist classes.

Sources: [README.md:142-147](), [README.md:74-127]()

### Evaluation Metrics

```mermaid
flowchart LR
    subgraph "Dataset-Specific Metrics"
        S3DIS["S3DIS Metrics"] --> OverallAcc["Overall Accuracy"]
        S3DIS --> mIoU["Mean IoU"]
        
        ShapeNet["ShapeNet Metrics"] --> ShapemIoU["Part Mean IoU"]
        
        KITTI["KITTI Metrics"] --> AP["Average Precision"]
        AP --> APEasy["AP (Easy)"]
        AP --> APMod["AP (Moderate)"]
        AP --> APHard["AP (Hard)"]
        KITTI --> Classes["By Class (Car/Pedestrian/Cyclist)"]
    end
    
    subgraph "Evaluation Logic"
        evalCommand["train.py --evaluate"] --> evalFunction["evaluate()"]
        evalFunction --> datasetDetection["Dataset Detection"]
        datasetDetection --> S3DIS
        datasetDetection --> ShapeNet
        datasetDetection --> KITTI
    end
```

Sources: [README.md:74-127]()

## Pretrained Models

The repository provides pretrained models for different architectures and datasets. These models can be used for evaluation or as starting points for fine-tuning.

### Available Pretrained Models

#### S3DIS Models
- PointNet (reproduce): 80.46% overall accuracy, 44.03% mIoU
- PVCNN (0.125×C): 82.79% overall accuracy, 48.75% mIoU
- PVCNN (0.25×C): 85.00% overall accuracy, 53.08% mIoU
- PVCNN (1×C): 86.47% overall accuracy, 56.64% mIoU
- PVCNN++ (0.5×C): 86.88% overall accuracy, 58.30% mIoU
- PVCNN++: 87.48% overall accuracy, 59.02% mIoU

#### ShapeNet Models
- PointNet (reproduce): 83.5% mIoU
- PVCNN (0.25×C): 84.9% mIoU
- PVCNN (0.25×C, DML): 85.1% mIoU
- PVCNN (0.5×C): 85.5% mIoU
- PVCNN: 85.8% mIoU
- PVCNN (DML): 86.1% mIoU

#### KITTI Models
- Frustum PointNet (reproduce): 85.24% AP (Car, Easy), 71.63% AP (Car, Moderate), etc.
- Frustum PointNet++ (reproduce): 84.72% AP (Car, Easy), 71.99% AP (Car, Moderate), etc.
- Frustum PVCNN (Efficient): 85.25% AP (Car, Easy), 72.12% AP (Car, Moderate), etc.

Full details of the performance metrics can be found in the README.

Sources: [README.md:74-127]()

### Using Pretrained Models

To use a pretrained model for evaluation, download the model from the links provided in the README and run the evaluation command as described in the Evaluation Process section.

## Common Command-Line Options

The training and evaluation process supports various command-line options:

| Option | Description |
|--------|-------------|
| `--devices` | GPU device IDs to use for training/evaluation |
| `--evaluate` | Switch to evaluation mode |
| `--configs.evaluate.best_checkpoint_path` | Path to a pretrained model checkpoint |
| `--configs.evaluate.num_tests` | Number of measurements for KITTI evaluation |
| `--resume` | Resume training from a checkpoint |
| `--configs.*` | Override configuration values |

Sources: [README.md:129-163]()

## Example Workflows

### Training a Model from Scratch

1. Prepare the dataset following the instructions in [Datasets](#3)
2. Choose or create a configuration file in the `configs` directory
3. Run the training command:
   ```bash
   python train.py configs/s3dis/pvcnn/area5/c1.py --devices 0,1
   ```
4. Monitor training progress through terminal output and tensorboard logs
5. After training completes, evaluate the model:
   ```bash
   python train.py configs/s3dis/pvcnn/area5/c1.py --devices 0,1 --evaluate
   ```

### Evaluating a Pretrained Model

1. Download the pretrained model from the links provided in the README
2. Run the evaluation command:
   ```bash
   python train.py configs/s3dis/pvcnn/area5.py --devices 0,1 --evaluate --configs.evaluate.best_checkpoint_path s3dis.pvcnn.area5.c1.pth.tar
   ```
3. View the evaluation results in the terminal output

Sources: [README.md:129-173]()

## Troubleshooting

- **Memory errors**: Reduce batch size in the configuration file if you encounter GPU memory issues
- **Evaluation metrics discrepancy**: Metrics displayed during training are rough estimations; always run the full evaluation for accurate results
- **Random seed effects**: For KITTI evaluation, use multiple measurements to eliminate random seed effects

Sources: [README.md:164-167](), [README.md:142-147]()

---

