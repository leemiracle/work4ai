<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deeplab2 · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [g3doc/setup/getting_started.md](g3doc/setup/getting_started.md)
- [g3doc/setup/kitti_step.md](g3doc/setup/kitti_step.md)
- [g3doc/setup/motchallenge_step.md](g3doc/setup/motchallenge_step.md)

</details>



## Purpose and Scope

DeepLab2 is a TensorFlow library for deep labeling, providing a unified and state-of-the-art codebase for dense pixel labeling tasks. These tasks include semantic segmentation, instance segmentation, panoptic segmentation, depth estimation, and video panoptic segmentation. This document provides a high-level overview of the DeepLab2 framework, explaining its core components, model architectures, and workflow.

For installation instructions, see [Installation](2). For specific model architecture details, see [Model Architecture](3).

## Core System Architecture

### DeepLab2 Main Components

```mermaid
graph TD
    subgraph "Data Pipeline"
        DataPrep["build_*_data.py<br>(Dataset Conversion)"]
        InputReader["InputReader<br>(data/input_reader.py)"]
        SampleGenerator["PanopticSampleGenerator<br>(data/sample_generator.py)"]
    end

    subgraph "Model Components"
        Backbone["Backbone/Encoder<br>(model/encoder/*.py)"]
        PixelDecoder["Pixel Decoder<br>(model/decoder/*.py)"]
        TransformerDecoder["Transformer Decoder<br>(model/transformer_decoder/*.py)"]
        PredictionHead["Prediction Heads<br>(model/post_processor/*.py)"]
    end

    subgraph "Training System"
        Trainer["Trainer<br>(trainer/train.py)"]
        LossFunctions["DeepLabFamilyLoss<br>(model/loss/*.py)"]
        Optimizer["AdamWeightDecay<br>(trainer/optimizer.py)"]
    end

    subgraph "Evaluation System"
        Evaluator["Evaluator<br>(trainer/evaluator.py)"]
        Metrics["Metrics<br>(evaluation/*.py)"]
        PostProcessor["Post-Processor<br>(model/post_processor/*.py)"]
        Visualization["Visualization<br>(visualization/*.py)"]
    end

    DataPrep --> InputReader
    InputReader --> SampleGenerator
    SampleGenerator --> Backbone
    Backbone --> PixelDecoder
    PixelDecoder --> TransformerDecoder
    TransformerDecoder --> PredictionHead
    PredictionHead --> LossFunctions
    LossFunctions --> Optimizer
    Optimizer --> Backbone
    PredictionHead --> PostProcessor
    PostProcessor --> Metrics
    PostProcessor --> Visualization

    ExperimentConfig["ExperimentOptions<br>(config.proto)"] --> DataPrep
    ExperimentConfig --> InputReader
    ExperimentConfig --> SampleGenerator
    ExperimentConfig --> Backbone
    ExperimentConfig --> PixelDecoder
    ExperimentConfig --> TransformerDecoder
    ExperimentConfig --> PredictionHead
    ExperimentConfig --> LossFunctions
    ExperimentConfig --> Evaluator
```

Sources: [README.md:1-13](), [g3doc/setup/getting_started.md:16-93]()

DeepLab2's architecture consists of four major subsystems:

1. **Data Pipeline**: Responsible for converting raw dataset images and annotations to TFRecords, loading data efficiently, and preprocessing samples with augmentation.

2. **Model Components**: The core neural network components including backbone networks (ResNet, MobileNet, etc.), pixel decoders (such as ASPP), transformer decoders (for models like MaX-DeepLab), and various prediction heads for tasks such as semantic segmentation, instance center prediction, and depth estimation.

3. **Training System**: Manages the training process including the training loop, loss function computation, and optimization.

4. **Evaluation System**: Handles evaluation metrics computation, post-processing of model outputs to generate final predictions, and visualization.

All these components are configured through the `ExperimentOptions` proto, which provides a unified configuration interface for the entire system.

## Model Family and Evolution

### DeepLab Architecture Progression

```mermaid
graph LR
    DeepLabV3["DeepLabV3<br>Semantic Segmentation"]
    DeepLabV3Plus["DeepLabV3+<br>Enhanced Semantic"]
    PanopticDeepLab["Panoptic-DeepLab<br>Bottom-up approach<br>Instance center + offset"]
    AxialDeepLab["Axial-DeepLab<br>Axial-attention blocks"]
    MaXDeepLab["MaX-DeepLab<br>Mask Transformer<br>End-to-end approach"]
    KMaXDeepLab["kMaX-DeepLab<br>k-means cross-attention"]
    ViPDeepLab["ViP-DeepLab<br>Video + depth perception"]
    MotionDeepLab["Motion-DeepLab<br>Video tracking approach"]

    DeepLabV3 --> DeepLabV3Plus
    DeepLabV3Plus --> PanopticDeepLab
    PanopticDeepLab --> AxialDeepLab
    AxialDeepLab --> MaXDeepLab
    MaXDeepLab --> KMaXDeepLab
    PanopticDeepLab --> ViPDeepLab
    PanopticDeepLab --> MotionDeepLab
```

Sources: [README.md:81-89]()

DeepLab2 implements several state-of-the-art segmentation models that have evolved over time:

1. **Panoptic-DeepLab**: A box-free bottom-up approach for panoptic segmentation that uses instance center predictions and offset regression.

2. **Axial-DeepLab**: Extends Panoptic-DeepLab with axial-attention blocks for more efficient processing of long-range dependencies.

3. **MaX-DeepLab**: Introduces mask transformers for end-to-end panoptic segmentation with a dual-path architecture.

4. **kMaX-DeepLab**: Enhances MaX-DeepLab with k-means cross-attention for more efficient clustering.

5. **ViP-DeepLab**: Extends to video panoptic segmentation with depth-aware perception and a stitching algorithm for temporal consistency.

6. **Motion-DeepLab**: Another approach for video panoptic segmentation focusing on tracking objects between frames.

For more details on each model architecture, see [Model Architecture](3).

## Data Flow Pipeline

### End-to-End Data Processing Workflow

```mermaid
flowchart TD
    RawData["Raw Dataset<br>Images & Annotations"] --> BuildData["build_*_data.py<br>TFRecord Conversion"]
    BuildData --> TFRecords["TFRecord Files<br>Sharded Dataset"]
    TFRecords --> InputReader["InputReader<br>Data Loading"]
    InputReader --> SampleGenerator["PanopticSampleGenerator<br>Pre-processing & Augmentation"]
    SampleGenerator --> Model["DeepLab Model Variants"]
    
    subgraph "Training Path"
        Model --> Loss["Loss Functions<br>DeepLabFamilyLoss"]
        Loss --> Optimizer["Optimizer<br>AdamWeightDecay"]
        Optimizer --> CheckpointManager["Checkpoint Management"]
    end
    
    subgraph "Evaluation Path"
        Model --> PostProcessor["Post-Processor<br>Panoptic Output Generation"]
        PostProcessor --> Metrics["Evaluation Metrics<br>PQ, STQ, VPQ, AP, IoU"]
        PostProcessor --> Visualization["Visualization"]
    end
    
    CheckpointManager -.-> Model
    
    ExperimentConfig["ExperimentOptions<br>config.proto"] --> BuildData
    ExperimentConfig --> InputReader
    ExperimentConfig --> SampleGenerator
    ExperimentConfig --> Model
    ExperimentConfig --> Loss
    ExperimentConfig --> PostProcessor
```

Sources: [g3doc/setup/getting_started.md:36-65](), [g3doc/setup/kitti_step.md:153-167](), [g3doc/setup/motchallenge_step.md:84-100]()

The data flow in DeepLab2 consists of the following stages:

1. **Data Preparation**: Raw dataset images and annotations are converted to TFRecord format using dataset-specific build scripts (e.g., `build_cityscapes_data.py`, `build_step_data.py`).

2. **Data Loading**: The `InputReader` loads data from TFRecords efficiently with prefetching.

3. **Sample Generation**: The `PanopticSampleGenerator` performs preprocessing and augmentation on loaded samples.

4. **Model Forward Pass**: The DeepLab model processes the input images and generates raw predictions.

5. **Loss Computation**: During training, loss functions compare predictions with ground truth and guide optimization.

6. **Post-Processing**: The model outputs are post-processed to generate final segmentation maps (e.g., combining semantic and instance predictions into panoptic segmentation).

7. **Evaluation**: Various metrics are computed to evaluate model performance (e.g., mIoU, PQ, STQ).

The entire pipeline is configured through the `ExperimentOptions` prototype, which provides a unified configuration interface.

## Supported Tasks and Datasets

DeepLab2 supports multiple dense prediction tasks:

| Task | Description | Output Types |
|------|-------------|--------------|
| Semantic Segmentation | Predicting a semantic class for each pixel | Class prediction per pixel |
| Instance Segmentation | Identifying and segmenting individual object instances | Instance center heatmap, offset regression |
| Panoptic Segmentation | Combining semantic and instance segmentation | Unified semantic and instance predictions |
| Video Panoptic Segmentation | Extending panoptic segmentation to videos with temporal consistency | Temporally consistent panoptic predictions |
| Depth Estimation | Predicting depth values for each pixel | Per-pixel depth values |

Sources: [README.md:3-13]()

The framework supports several datasets, including:

- Cityscapes
- COCO
- ADE20K 
- KITTI-STEP
- MOTChallenge-STEP
- SemKITTI-DVPS
- Waymo Open Dataset: Panoramic Video Panoptic Segmentation
- Custom datasets

For information on preparing these datasets, see [Data Pipeline](4).

## Running DeepLab2

DeepLab2 supports four modes of operation:

1. **Training**: Only train the model
2. **Evaluation**: Only evaluate the model
3. **Continuous Evaluation**: Monitor for new checkpoints and evaluate them
4. **Interleaved Training and Evaluation**: Train and evaluate in an interleaved manner

To run on GPUs:

```bash
python trainer/train.py \
    --config_file=${CONFIG_FILE} \
    --mode={train | eval | train_and_eval | continuous_eval} \
    --model_dir=${BASE_MODEL_DIRECTORY} \
    --num_gpus=${NUM_GPUS}
```

To run on TPUs:

```bash
python trainer/train.py \
    --config_file=${CONFIG_FILE} \
    --mode={train | eval | train_and_eval | continuous_eval} \
    --model_dir=${BASE_MODEL_DIRECTORY} \
    --master=${TPU_ADDRESS}
```

Sources: [README.md:101-114](), [g3doc/setup/getting_started.md:69-108]()

## Demo Options

DeepLab2 provides several Colab notebooks for quick demonstrations:

- kMaX-DeepLab Colab notebook for inference with COCO checkpoints
- Panoptic-DeepLab Colab notebook for inference with Cityscapes checkpoints
- ViP-DeepLab Colab notebook for inference with Cityscapes-DVPS checkpoints

Sources: [README.md:91-99]()

## Configuration System

The configuration of DeepLab2 is done through `ExperimentOptions` proto files. Key configuration elements include:

1. Experiment name
2. Initial checkpoint path
3. Training and evaluation dataset patterns
4. Model architecture specifications
5. Training hyperparameters
6. Evaluation metrics

Example configurations are provided for various models and datasets in the `configs/` directory.

Sources: [g3doc/setup/getting_started.md:36-65]()

---

