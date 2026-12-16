# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [g3doc/projects/motion_deeplab.md](g3doc/projects/motion_deeplab.md)
- [g3doc/setup/getting_started.md](g3doc/setup/getting_started.md)
- [g3doc/setup/installation.md](g3doc/setup/installation.md)
- [g3doc/setup/kitti_step.md](g3doc/setup/kitti_step.md)
- [g3doc/setup/motchallenge_step.md](g3doc/setup/motchallenge_step.md)
- [model/post_processor/panoptic_deeplab.py](model/post_processor/panoptic_deeplab.py)

</details>



This document provides detailed instructions for installing DeepLab2, a TensorFlow library for deep labeling tasks including semantic segmentation, instance segmentation, panoptic segmentation, depth estimation, and video panoptic segmentation. For information about running DeepLab2 after installation, please see [Getting Started](#4).

## System Requirements

DeepLab2 has the following dependencies:

- Python 3
- TensorFlow 2.6
- Keras 2.6
- NumPy
- Pillow
- Matplotlib
- Cython
- Google Protobuf
- Orbit (from TensorFlow Models repository)
- pycocotools (for AP-Mask evaluation)

Sources: [g3doc/setup/installation.md:4-17]()

## Installation Process

The installation process consists of several steps as outlined below:

```mermaid
flowchart TD
    subgraph "Installation Workflow"
        A["Clone Repository"] --> B["Install TensorFlow"]
        B --> C["Install Protobuf"]
        C --> D["Install Other Libraries"]
        D --> E["Install Orbit"]
        E --> F["Install pycocotools"]
        F --> G["Add Libraries to PYTHONPATH"]
        G --> H["Compile Protocol Buffers"]
        H --> I["Compile Custom Ops (Optional)"]
        I --> J["Test Configuration"]
    end
```

### Clone the Repository

First, clone the DeepLab2 repository from GitHub:

```bash
mkdir YOUR_PROJECT_NAME
cd YOUR_PROJECT_NAME
git clone https://github.com/google-research/deeplab2.git
```

Sources: [g3doc/setup/installation.md:23-31]()

### Install TensorFlow

DeepLab2 requires TensorFlow 2.6 and Keras 2.6:

```bash
pip install tensorflow==2.6 keras==2.6
```

**Note**: You might need to install a different version of TensorFlow based on your system configuration. Refer to [TensorFlow's tested build configurations](https://www.tensorflow.org/install/source#tested_build_configurations) to find the appropriate version for your system.

Sources: [g3doc/setup/installation.md:35-45]()

### Install Protobuf

DeepLab2 uses Protocol Buffers for configuration. On Linux, you can install it with:

```bash
sudo apt-get install protobuf-compiler
```

Alternatively, you can download and install Protobuf from the [official repository](https://github.com/protocolbuffers/protobuf) for other platforms.

Sources: [g3doc/setup/installation.md:49-58]()

### Install Other Libraries

Install the remaining required Python libraries:

```bash
# Pillow
pip install pillow
# matplotlib
pip install matplotlib
# Cython
pip install cython
```

Sources: [g3doc/setup/installation.md:62-71]()

### Install Orbit

Orbit is a flexible, lightweight library for custom training loops in TensorFlow 2. To install it, clone the TensorFlow Models repository:

```bash
cd YOUR_PROJECT_NAME
git clone https://github.com/tensorflow/models.git
```

Sources: [g3doc/setup/installation.md:75-83]()

### Install pycocotools

pycocotools is required for instance segmentation evaluation:

```bash
cd YOUR_PROJECT_NAME
git clone https://github.com/cocodataset/cocoapi.git

# Compile cocoapi
cd YOUR_PROJECT_NAME/cocoapi/PythonAPI
make
cd YOUR_PROJECT_NAME
```

Sources: [g3doc/setup/installation.md:87-99]()

## Compilation and Configuration

After installing all the necessary dependencies, several additional steps are required to properly set up DeepLab2.

### Add Libraries to PYTHONPATH

To ensure Python can find all required libraries, add them to your PYTHONPATH:

```bash
# From YOUR_PROJECT_NAME directory:

# deeplab2
export PYTHONPATH=$PYTHONPATH:`pwd`
# orbit
export PYTHONPATH=$PYTHONPATH:PATH_TO_MODELS
# pycocotools
export PYTHONPATH=$PYTHONPATH:PATH_TO_cocoapi_PythonAPI
```

If you cloned both repositories under `YOUR_PROJECT_NAME`, you can use:

```bash
export PYTHONPATH=$PYTHONPATH:`pwd`:`pwd`/models:`pwd`/cocoapi/PythonAPI
```

Sources: [g3doc/setup/installation.md:111-130]()

### Compile Protocol Buffers

DeepLab2 uses Protocol Buffers to configure training and evaluation. To compile the proto files:

```bash
# If protobuf compiler is globally accessible
protoc deeplab2/*.proto --python_out=.

# Otherwise, specify the path to the protoc binary
PATH_TO_PROTOC deeplab2/*.proto --python_out=.
```

Sources: [g3doc/setup/installation.md:134-146]()

```mermaid
flowchart LR
    subgraph "DeepLab2 Components and Dependencies"
        A["DeepLab2 Core"] --> B["Protocol Buffers Config"]
        A --> C["TensorFlow Ops"]
        
        subgraph "External Dependencies"
            D["TensorFlow 2.6"]
            E["Keras 2.6"]
            F["Protobuf Compiler"]
            G["Orbit Library"]
            H["pycocotools"]
            I["Python Libraries"]
        end
        
        A --> D
        A --> E
        B --> F
        A --> G
        A --> H
        A --> I
        
        C --> J["Custom C++ Ops (Optional)"]
        J --> K["CUDA Support (Optional)"]
    end
```

### Compile Custom Ops (Optional)

DeepLab2 provides efficient implementation of merging operations in C++. This step is optional but recommended for better performance:

For CPU:
```bash
TF_CFLAGS=( $(python -c 'import tensorflow as tf; print(" ".join(tf.sysconfig.get_compile_flags()))') )
TF_LFLAGS=( $(python -c 'import tensorflow as tf; print(" ".join(tf.sysconfig.get_link_flags()))') )
OP_NAME='deeplab2/tensorflow_ops/kernels/merge_semantic_and_instance_maps_op'

g++ -std=c++14 -shared \
${OP_NAME}.cc ${OP_NAME}_kernel.cc -o ${OP_NAME}.so -fPIC ${TF_CFLAGS[@]} ${TF_LFLAGS[@]} -O2
```

For GPU support:
```bash
nvcc -std=c++14 -c -o ${OP_NAME}_kernel.cu.o ${OP_NAME}_kernel.cu.cc \
  ${TF_CFLAGS[@]} -D GOOGLE_CUDA=1 -x cu -Xcompiler -fPIC --expt-relaxed-constexpr

g++ -std=c++14 -shared -o ${OP_NAME}.so ${OP_NAME}.cc ${OP_NAME}_kernel.cc \
  ${OP_NAME}_kernel.cu.o ${TF_CFLAGS[@]} -fPIC -lcudart ${TF_LFLAGS[@]}
```

To test if the compilation was successful:
```bash
python deeplab2/tensorflow_ops/python/kernel_tests/merge_semantic_and_instance_maps_op_test.py
```

If you encounter issues with the custom ops, you can use pure TensorFlow implementation by setting `merge_semantic_and_instance_with_tf_op` to `false` in your configuration file.

Sources: [g3doc/setup/installation.md:150-187]()

### Test the Configuration

To verify that DeepLab2 is successfully installed and configured, run the following tests:

```bash
# Test for custom ops and protobuf
python deeplab2/model/deeplab_test.py

# Test for other packages (orbit, cocoapi, etc.)
python deeplab2/trainer/evaluator_test.py
```

Sources: [g3doc/setup/installation.md:191-200]()

### Quick Compilation Script (Linux Only)

For Linux users, DeepLab2 provides a shell script to quickly compile and test everything:

```bash
# For CPU
deeplab2/compile.sh

# For GPU
deeplab2/compile.sh gpu
```

Sources: [g3doc/setup/installation.md:204-213]()

## Troubleshooting

### Conda Installation Issues
Q: Can I use conda instead of pip?

A: The DeepLab2 team has experienced dependency issues with recent conda packages and currently does not provide support for installing DeepLab2 via conda.

Sources: [g3doc/setup/installation.md:217-221]()

### GCC Version Requirements
Q: How can I specify a specific nvcc to use a specific gcc version?

A: TensorFlow requires a gcc version < 9. If your default compiler has a higher version, you need to specify the path to gcc-7 or gcc-8 when compiling the custom GPU op:

```bash
nvcc -std=c++14 -c -o ${OP_NAME}_kernel.cu.o ${OP_NAME}_kernel.cu.cc \
${TF_CFLAGS[@]} -D GOOGLE_CUDA=1 -x cu -Xcompiler -fPIC -ccbin=/usr/bin/g++-7 \
--expt-relaxed-constexpr

g++-7 -std=c++14 -shared -o ${OP_NAME}.so ${OP_NAME}.cc ${OP_NAME}_kernel.cc \
${OP_NAME}_kernel.cu.o ${TF_CFLAGS[@]} -fPIC -lcudart ${TF_LFLAGS[@]}
```

Sources: [g3doc/setup/installation.md:227-243]()

### CUDA Headers Missing
Q: What if I get errors about missing CUDA headers?

A: You need to create a symbolic link to your CUDA installation:

1. Find your CUDA installation directory (e.g., `~/CUDA/gpus/cuda_11_0`).
2. Navigate to the directory where TensorFlow is installed (find it with `pip show tensorflow`).
3. Go to `tensorflow/include/third_party/gpus/` (create this directory if it doesn't exist).
4. Create a symlink to your CUDA directory:
   ```bash
   ln -s CUDA_DIR ./cuda
   ```

Sources: [g3doc/setup/installation.md:249-268]()

## Next Steps

After successfully installing DeepLab2, refer to [Getting Started](#4) for instructions on how to run and configure DeepLab2 models.

Sources: [g3doc/setup/getting_started.md:1-4](), [README.md:104-114]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [g3doc/projects/axial_deeplab.md](g3doc/projects/axial_deeplab.md)
- [g3doc/projects/max_deeplab.md](g3doc/projects/max_deeplab.md)
- [g3doc/projects/panoptic_deeplab.md](g3doc/projects/panoptic_deeplab.md)
- [g3doc/setup/getting_started.md](g3doc/setup/getting_started.md)
- [g3doc/setup/kitti_step.md](g3doc/setup/kitti_step.md)
- [g3doc/setup/motchallenge_step.md](g3doc/setup/motchallenge_step.md)

</details>



## Introduction and Purpose

This document provides a comprehensive overview of the various model architectures within the DeepLab2 framework. DeepLab2 offers a collection of state-of-the-art architectures for dense pixel labeling tasks, including semantic segmentation, instance segmentation, panoptic segmentation, and video panoptic segmentation.

We'll cover the architectural design, key components, and evolution of the following models:
- Panoptic-DeepLab: A box-free bottom-up approach for panoptic segmentation
- Axial-DeepLab: Enhancing models with axial self-attention
- MaX-DeepLab: End-to-end architecture with mask transformers
- kMaX-DeepLab: Extension of MaX-DeepLab with k-means cross-attention
- Video models: ViP-DeepLab and Motion-DeepLab

For information about data preprocessing, please refer to [Data Pipeline](#4), and for training and evaluation details, see [Training System](#5) and [Evaluation System](#6) respectively.

## Model Architecture Evolution

DeepLab2 builds upon earlier DeepLab models, with each new architecture introducing innovations while preserving strengths from previous iterations.

### Evolution of DeepLab Architectures

```mermaid
graph LR
    subgraph "Legacy"
        DeepLabV3["DeepLabV3<br>- Semantic Segmentation<br>- ASPP module"]
        DeepLabV3Plus["DeepLabV3+<br>- Encoder-decoder structure<br>- Improved boundary"]
    end

    subgraph "CurrentModels"
        PanopticDeepLab["Panoptic-DeepLab<br>- Box-free bottom-up approach<br>- Instance center heatmap<br>- Center regression"]
        AxialDeepLab["Axial-DeepLab<br>- Axial-attention blocks<br>- Position-sensitive attention"]
        MaXDeepLab["MaX-DeepLab<br>- Mask Transformer<br>- End-to-end approach<br>- Dual-path architecture"]
        KMaXDeepLab["kMaX-DeepLab<br>- k-means cross-attention<br>- Cluster-wise argmax"]
        ViPDeepLab["ViP-DeepLab<br>- Video panoptic segmentation<br>- Stitching algorithm<br>- Depth-aware perception"]
        MotionDeepLab["Motion-DeepLab<br>- Video panoptic segmentation<br>- Tracking approach"]
    end

    DeepLabV3 --> DeepLabV3Plus
    DeepLabV3Plus --> PanopticDeepLab
    PanopticDeepLab --> AxialDeepLab
    AxialDeepLab --> MaXDeepLab
    MaXDeepLab --> KMaXDeepLab
    PanopticDeepLab --> ViPDeepLab
    PanopticDeepLab --> MotionDeepLab
```

Sources: [README.md:81-89](), [g3doc/projects/panoptic_deeplab.md:1-21](), [g3doc/projects/axial_deeplab.md:1-15](), [g3doc/projects/max_deeplab.md:1-8]()

## Common Architectural Components

All DeepLab2 architectures share fundamental building blocks that serve as the foundation for their specific designs.

### Component Structure and Relationships

```mermaid
graph TD
    subgraph "DeepLabModel"
        ModelFactory["model_factory.py<br>build_deeplab_model()"]
        
        subgraph "Backbone"
            ResNet["ResNet variants"]
            MobileNet["MobileNetV3"]
            SWideRNet["SWideRNet"]
            AxialResNet["Axial-ResNet"]
        end
        
        subgraph "FeatureProcessing"
            ASPP["ASPP Module"]
            Decoder["Decoder Modules"]
            AxialAttention["Axial-Attention"]
            Transformer["Transformer Modules"]
        end
        
        subgraph "TaskHeads"
            SemanticHead["Semantic Segmentation Head"]
            InstanceHead["Instance Segmentation Head"]
            MaskHead["Mask Prediction Head"]
            DepthHead["Depth Prediction Head"]
        end
        
        subgraph "PostProcessing"
            PanopticFusion["Panoptic Fusion"]
            MaskTransformer["Mask Transformer"]
        end
    end
    
    ModelFactory --> ResNet
    ModelFactory --> MobileNet
    ModelFactory --> SWideRNet
    ModelFactory --> AxialResNet
    
    ResNet --> ASPP
    MobileNet --> ASPP
    SWideRNet --> ASPP
    AxialResNet --> ASPP
    AxialResNet --> AxialAttention
    AxialResNet --> Transformer
    
    ASPP --> Decoder
    AxialAttention --> Decoder
    Transformer --> Decoder
    
    Decoder --> SemanticHead
    Decoder --> InstanceHead
    Decoder --> MaskHead
    Decoder --> DepthHead
    
    SemanticHead --> PanopticFusion
    InstanceHead --> PanopticFusion
    MaskHead --> MaskTransformer
    
    PanopticFusion --> "Final Output"
    MaskTransformer --> "Final Output"
```

Sources: [g3doc/projects/panoptic_deeplab.md:40-82](), [g3doc/projects/axial_deeplab.md:75-108](), [g3doc/projects/max_deeplab.md:47-75]()

### Key Components

1. **Backbone Networks**:
   - **ResNet variants**: ResNet-50, ResNet-50-Beta (Inception stem), Wide-ResNet-41
   - **MobileNetV3**: Efficient models for deployment on edge devices
   - **SWideRNet**: "Scaling Wide ResNets" with different scaling factors
   - **Axial-attention augmented backbones**: For capturing long-range dependencies

2. **Feature Processing**:
   - **ASPP (Atrous Spatial Pyramid Pooling)**: Multi-scale context through dilated convolutions
   - **Axial-attention blocks**: Factorized self-attention for efficient global context
   - **Transformer modules**: For global memory and mask prediction

3. **Task-Specific Heads**:
   - **Semantic segmentation head**: Per-pixel semantic class prediction
   - **Instance segmentation head**: Center heatmap and offset prediction
   - **Mask prediction head**: Direct mask prediction in transformer-based models
   - **Depth prediction head**: For ViP-DeepLab's depth-aware video panoptic segmentation

4. **Post-Processing**:
   - **Panoptic fusion module**: Combines semantic and instance predictions
   - **Mask transformer**: End-to-end prediction without post-processing heuristics

## Panoptic-DeepLab

Panoptic-DeepLab is a box-free approach for panoptic segmentation, combining semantic segmentation with instance segmentation in a unified architecture.

### Panoptic-DeepLab Architecture

```mermaid
graph TD
    Input["Input Image"] --> Backbone["Backbone Network<br>(ResNet/MobileNet/SWideRNet)"]
    Backbone --> ASPP["ASPP Module"]
    ASPP --> Decoder["Decoder Module"]
    
    Decoder --> SemanticHead["Semantic Segmentation Head"]
    Decoder --> InstanceHead["Instance Segmentation Head"]
    
    InstanceHead --> CenterHead["Center Prediction Head"]
    InstanceHead --> OffsetHead["Offset Regression Head"]
    
    SemanticHead --> SemanticMap["Semantic Segmentation Map"]
    CenterHead --> CenterMap["Instance Center Heatmap"]
    OffsetHead --> OffsetMap["Center Regression Field"]
    
    SemanticMap --> PanopticFusion["Panoptic Fusion Module"]
    CenterMap --> PanopticFusion
    OffsetMap --> PanopticFusion
    
    PanopticFusion --> Output["Panoptic Segmentation"]
```

Sources: [g3doc/projects/panoptic_deeplab.md:1-21](), [g3doc/projects/panoptic_deeplab.md:40-82]()

### Key Features

1. **Box-free approach**: Unlike two-stage methods that rely on object detection, Panoptic-DeepLab directly predicts semantic and instance segmentation.

2. **Class-agnostic instance segmentation**: Predicts instance centers and offset vectors to group pixels.

3. **Components**:
   - **Backbone**: Various options (ResNet-50, MobileNetV3, Wide-ResNet-41, SWideRNet) with different output strides (16 or 32).
   - **ASPP module**: Captures multi-scale context through parallel dilated convolutions.
   - **Decoder**: Upsamples and refines features.
   - **Semantic head**: Produces semantic segmentation.
   - **Instance head**: Produces center heatmap and offset field.

4. **Panoptic fusion**: Groups pixels to their closest predicted instance centers and merges with semantic segmentation using a majority-vote scheme.

## Axial-DeepLab

Axial-DeepLab builds upon Panoptic-DeepLab by incorporating axial self-attention modules for more effective long-range context modeling.

### Axial-DeepLab Architecture

```mermaid
graph TD
    Input["Input Image"] --> Backbone["CNN Backbone<br>(First Few Stages)"]
    
    Backbone --> AxialBlocks["Axial-Attention Blocks"]
    AxialBlocks --> HeightAtt["Height-Axis Attention"]
    AxialBlocks --> WidthAtt["Width-Axis Attention"]
    
    HeightAtt --> PositionSensitive["Position-Sensitive Self-Attention"]
    WidthAtt --> PositionSensitive
    
    PositionSensitive --> ASPP["ASPP Module"]
    ASPP --> Decoder["Decoder"]
    
    Decoder --> SemanticHead["Semantic Head"]
    Decoder --> InstanceHead["Instance Head"]
    
    SemanticHead --> SemanticMap["Semantic Map"]
    InstanceHead --> CenterMap["Center Heatmap"]
    InstanceHead --> OffsetMap["Offset Field"]
    
    SemanticMap --> PanopticFusion["Panoptic Fusion"]
    CenterMap --> PanopticFusion
    OffsetMap --> PanopticFusion
    
    PanopticFusion --> Output["Panoptic Segmentation"]
```

Sources: [g3doc/projects/axial_deeplab.md:1-24](), [g3doc/projects/axial_deeplab.md:75-108]()

### Key Features

1. **Axial-attention blocks**: Factorizes 2D self-attention into two 1D self-attentions (height-axis and width-axis) to reduce computational complexity while maintaining global receptive fields.

2. **Position-sensitive self-attention**: Captures long-range interactions with precise positional information.

3. **Hybrid CNN-Transformer design**: Uses CNN layers for initial processing, then stacks axial-attention blocks after stride 16 feature maps for better speed-accuracy trade-off.

4. **Backbone options**: Various configurations including Axial-SWideRNet with different scaling factors and MaX-DeepLab backbones.

## MaX-DeepLab

MaX-DeepLab is a fully end-to-end architecture for panoptic segmentation that uses mask transformers to directly predict class-labeled masks.

### MaX-DeepLab Architecture

```mermaid
graph TD
    Input["Input Image"] --> Backbone["Backbone<br>(with Axial-Attention)"]
    
    Backbone --> PixelPath["Pixel Path<br>(CNN Decoder)"]
    Backbone --> MemoryPath["Memory Path<br>(Transformer Memory)"]
    
    PixelPath <--> BidirectionalAttention["Bidirectional Attention<br>(4 Types of Attention)"]
    MemoryPath <--> BidirectionalAttention
    
    PixelPath --> PixelFeatures["Pixel-Space Features"]
    MemoryPath --> MemoryFeatures["Memory Features"]
    
    PixelFeatures --> MaskPrediction["Mask Prediction"]
    MemoryFeatures --> ClassPrediction["Class Prediction"]
    
    MaskPrediction --> PQStyleLoss["PQ-Style Loss"]
    ClassPrediction --> PQStyleLoss
    
    MaskPrediction --> Output["Panoptic Segmentation"]
    ClassPrediction --> Output
```

Sources: [g3doc/projects/max_deeplab.md:1-26](), [g3doc/projects/max_deeplab.md:47-75]()

### Key Features

1. **End-to-end approach**: Eliminates hand-designed post-processing like NMS, box prediction, and thing-stuff merging.

2. **Dual-path architecture**:
   - **Pixel path**: CNN-based for local feature processing
   - **Memory path**: Transformer-based for global instance reasoning
   - **Bidirectional attention**: All 4 types of attention between the two paths

3. **Mask transformer**: Directly predicts a set of class-labeled masks through:
   - Memory-pixel cross-attention
   - Transformer class predictions

4. **PQ-style loss**: Trained end-to-end with a panoptic quality inspired loss function.

5. **Model variants**:
   - **MaX-DeepLab-S**: Uses ResNet-50-beta backbone with axial-attention in last stages
   - **MaX-DeepLab-L**: Uses Wide-ResNet-41 with stacked decoder and axial-attention

## kMaX-DeepLab

kMaX-DeepLab extends MaX-DeepLab with k-means cross-attention to further improve the transformer-based panoptic segmentation.

### kMaX-DeepLab Architecture

```mermaid
graph TD
    Input["Input Image"] --> Backbone["Backbone Network"]
    
    Backbone --> PixelPath["Pixel Path<br>(CNN Features)"]
    Backbone --> MemoryPath["Memory Path<br>(Transformer Memory)"]
    
    PixelPath --> PixelFeatures["Pixel Features"]
    MemoryPath --> Clusters["K Memory Clusters"]
    
    PixelFeatures --> KMeansCrossAttention["K-means Cross-Attention"]
    Clusters --> KMeansCrossAttention
    
    KMeansCrossAttention --> ClusterWiseArgmax["Cluster-wise Argmax"]
    
    ClusterWiseArgmax --> MaskPrediction["Mask Prediction"]
    MemoryPath --> ClassPrediction["Class Prediction"]
    
    MaskPrediction --> Output["Panoptic Segmentation"]
    ClassPrediction --> Output
```

Sources: [README.md:34-36]()

### Key Features

1. **K-means cross-attention**: Improves upon vanilla cross-attention with clustering-inspired mechanism.

2. **Cluster-wise argmax**: More effective mask assignment compared to pixel-wise argmax.

3. **End-to-end training**: Maintains the end-to-end nature of MaX-DeepLab while improving quality.

## Video Panoptic Segmentation Models

DeepLab2 extends panoptic segmentation to video with two specialized architectures: ViP-DeepLab and Motion-DeepLab.

### ViP-DeepLab

ViP-DeepLab combines video panoptic segmentation with depth estimation, enabling depth-aware video perception.

```mermaid
graph TD
    Input["Video Frames"] --> Backbone["Backbone Network"]
    
    Backbone --> TemporalFeatures["Temporal Feature Processing"]
    
    TemporalFeatures --> PanopticBranch["Panoptic Branch<br>(PanopticDeepLab)"]
    TemporalFeatures --> DepthBranch["Depth Branch"]
    
    PanopticBranch --> SemanticHead["Semantic Head"]
    PanopticBranch --> InstanceHead["Instance Head"]
    DepthBranch --> DepthHead["Depth Head"]
    
    SemanticHead --> SemanticOutput["Semantic Maps"]
    InstanceHead --> InstanceOutput["Instance Maps"]
    DepthHead --> DepthOutput["Depth Maps"]
    
    SemanticOutput --> StitchingModule["Stitching Algorithm"]
    InstanceOutput --> StitchingModule
    DepthOutput --> StitchingModule
    
    StitchingModule --> Output["Video Panoptic + Depth"]
```

Sources: [README.md:25-26](), [README.md:41]()

### Motion-DeepLab

Motion-DeepLab specializes in video panoptic segmentation with explicit motion modeling for tracking.

```mermaid
graph TD
    Input["Video Frames"] --> Backbone["Backbone Network"]
    
    Backbone --> FrameFeatures["Per-Frame Features"]
    
    FrameFeatures --> PanopticBranch["Panoptic Branch"]
    FrameFeatures --> MotionBranch["Motion Branch"]
    
    PanopticBranch --> SemanticHead["Semantic Head"]
    PanopticBranch --> InstanceHead["Instance Head"]
    MotionBranch --> MotionHead["Motion Head"]
    
    SemanticHead --> SemanticOutput["Semantic Maps"]
    InstanceHead --> InstanceOutput["Instance Maps"]
    MotionHead --> MotionOutput["Motion Vectors"]
    
    SemanticOutput --> TrackingModule["Tracking Module"]
    InstanceOutput --> TrackingModule
    MotionOutput --> TrackingModule
    
    TrackingModule --> Output["Video Panoptic Segmentation"]
```

Sources: [README.md:87]()

## Model Implementation Architecture

The model architectures in DeepLab2 are implemented through a modular design pattern that allows flexible component selection and model configuration.

```mermaid
graph TD
    subgraph "ModelFactory"
        Factory["model_factory.py<br>build_deeplab_model()"]
    end
    
    subgraph "BaseModels"
        PanopticDeepLabModel["PanopticDeepLabModel"]
        MaXDeepLabModel["MaXDeepLabModel"]
        ViPDeepLabModel["ViPDeepLabModel"]
    end
    
    subgraph "Backbones"
        ResNet["ResNet"]
        MobileNet["MobileNetV3"]
        SWideRNet["SWideRNet"]
        AxialResNet["AxialResNet"]
    end
    
    subgraph "Decoders"
        ASPPModule["ASPPModule"]
        PanopticDecoder["PanopticDecoder"]
        TransformerDecoder["TransformerDecoder"]
    end
    
    subgraph "Heads"
        SemanticHead["SemanticPredictionHead"]
        InstanceHead["InstancePredictionHead"]
        MaskHead["MaskPredictionHead"]
        DepthHead["DepthPredictionHead"]
    end
    
    Factory --> PanopticDeepLabModel
    Factory --> MaXDeepLabModel
    Factory --> ViPDeepLabModel
    
    PanopticDeepLabModel --> ResNet
    PanopticDeepLabModel --> MobileNet
    PanopticDeepLabModel --> SWideRNet
    
    MaXDeepLabModel --> AxialResNet
    ViPDeepLabModel --> ResNet
    ViPDeepLabModel --> SWideRNet
    
    PanopticDeepLabModel --> ASPPModule
    PanopticDeepLabModel --> PanopticDecoder
    
    MaXDeepLabModel --> ASPPModule 
    MaXDeepLabModel --> TransformerDecoder
    
    ViPDeepLabModel --> ASPPModule
    ViPDeepLabModel --> PanopticDecoder
    
    PanopticDeepLabModel --> SemanticHead
    PanopticDeepLabModel --> InstanceHead
    
    MaXDeepLabModel --> MaskHead
    
    ViPDeepLabModel --> SemanticHead
    ViPDeepLabModel --> InstanceHead
    ViPDeepLabModel --> DepthHead
```

Sources: [g3doc/setup/getting_started.md:18-29](), [README.md:81-89]()

## Summary

DeepLab2 provides a comprehensive family of architectures for dense pixel labeling tasks, with each model building upon previous innovations:

1. **Panoptic-DeepLab**: A box-free bottom-up approach combining semantic segmentation with instance center prediction.

2. **Axial-DeepLab**: Enhances Panoptic-DeepLab with efficient axial-attention mechanisms for long-range context.

3. **MaX-DeepLab**: First fully end-to-end approach using mask transformers to directly predict class-labeled masks.

4. **kMaX-DeepLab**: Improves MaX-DeepLab with k-means cross-attention for better mask prediction.

5. **Video Extensions**: ViP-DeepLab and Motion-DeepLab extend capabilities to video with depth awareness and motion tracking.

The modular design allows for flexible component selection based on application requirements and computational constraints. For detailed information about each specific architecture, please refer to their dedicated pages:
- [Panoptic-DeepLab](#3.1)
- [Axial-DeepLab](#3.2)
- [MaX-DeepLab](#3.3)
- [kMaX-DeepLab](#3.4)
- [Video Panoptic Segmentation Models](#3.5)

---

# Page: Panoptic-DeepLab

# Panoptic-DeepLab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/projects/axial_deeplab.md](g3doc/projects/axial_deeplab.md)
- [g3doc/projects/max_deeplab.md](g3doc/projects/max_deeplab.md)
- [g3doc/projects/panoptic_deeplab.md](g3doc/projects/panoptic_deeplab.md)

</details>



## Introduction

Panoptic-DeepLab is a box-free approach for panoptic segmentation that unifies semantic segmentation (assigning class labels to pixels) and instance segmentation (distinguishing individual object instances). It provides a simple yet effective architecture for assigning a unique value to every pixel in an image, encoding both semantic label (e.g., person, car) and instance ID (e.g., instance_1, instance_2).

For information about other DeepLab variants, see [Axial-DeepLab](#3.2), [MaX-DeepLab](#3.3), [kMaX-DeepLab](#3.4), or [Video Panoptic Segmentation Models](#3.5).

Sources: [g3doc/projects/panoptic_deeplab.md:1-6]()

## Architecture Overview

Panoptic-DeepLab improves over DeeperLab by simplifying class-agnostic instance detection to use only a center keypoint. The architecture generates three key outputs:

1. **Semantic Segmentation**: Predicts class labels for every pixel
2. **Instance Center Heatmap**: Predicts the locations of instance centers
3. **Instance Center Regression**: Predicts offset vectors from each pixel to its corresponding instance center

These outputs are then processed to obtain the final panoptic segmentation result.

```mermaid
flowchart TD
    subgraph "Panoptic-DeepLab Architecture"
        Input["Input Image"] --> Backbone["CNN Backbone"]
        Backbone --> ASPP["Atrous Spatial Pyramid Pooling"]
        
        ASPP --> SemanticDecoder["Semantic Decoder"]
        ASPP --> InstanceDecoder["Instance Decoder"]
        
        SemanticDecoder --> SemanticHead["Semantic Segmentation Head"]
        InstanceDecoder --> CenterHead["Instance Center Prediction Head"]
        InstanceDecoder --> OffsetHead["Instance Offset Prediction Head"]
        
        SemanticHead --> SemanticOutput["Semantic Segmentation"]
        CenterHead --> CenterOutput["Instance Center Heatmap"]
        OffsetHead --> OffsetOutput["Instance Center Regression"]
        
        SemanticOutput --> Fusion["Panoptic Fusion"]
        CenterOutput --> InstanceSeg["Instance Segmentation"]
        OffsetOutput --> InstanceSeg
        
        InstanceSeg --> Fusion
        Fusion --> PanopticOutput["Panoptic Segmentation"]
    end
```

Sources: [g3doc/projects/panoptic_deeplab.md:7-19]()

## Feature Extraction and Prediction Heads

Panoptic-DeepLab uses a shared CNN backbone, typically a variant of ResNet or MobileNet, followed by an Atrous Spatial Pyramid Pooling (ASPP) module to extract multi-scale features. The extracted features are then processed by two separate decoder paths:

```mermaid
flowchart LR
    subgraph "Panoptic-DeepLab Prediction Heads"
        Backbone["Backbone Network\n(ResNet/MobileNet)"] --> ASPP["ASPP Module"]
        
        ASPP --> SemanticDecoder["Semantic Decoder"]
        ASPP --> InstanceDecoder["Instance Decoder"]
        
        SemanticDecoder --> SemanticHead["Semantic Head\n- Conv layers\n- Class prediction"]
        
        InstanceDecoder --> CenterHead["Center Head\n- Conv layers\n- Center heatmap"]
        InstanceDecoder --> OffsetHead["Offset Head\n- Conv layers\n- Offset vectors"]
    end
```

Sources: [g3doc/projects/panoptic_deeplab.md:7-19]()

## Panoptic Segmentation Process

The panoptic segmentation is generated through the following steps:

1. **Instance Segmentation**: 
   - The instance center heatmap is used to identify center points of instances
   - For each pixel, the offset prediction guides it to its corresponding instance center
   - Pixels are grouped to their closest predicted instance centers, forming instance masks

2. **Fusion**: 
   - The class-agnostic instance segmentation is combined with semantic segmentation
   - A majority-vote scheme is used to resolve conflicts and assign final class labels to instances

```mermaid
flowchart TD
    subgraph "Panoptic-DeepLab Segmentation Process"
        SemanticMap["Semantic Segmentation"] --> IdentifyForeground["Identify Foreground Pixels"]
        CenterMap["Instance Center Heatmap"] --> DetectCenters["Detect Instance Centers"]
        OffsetMap["Instance Offset Prediction"] --> GroupPixels["Group Pixels to Nearest Center"]
        
        IdentifyForeground --> InstanceSegmentation["Class-Agnostic Instance Segmentation"]
        DetectCenters --> InstanceSegmentation
        GroupPixels --> InstanceSegmentation
        
        InstanceSegmentation --> PanopticFusion["Panoptic Fusion\n(Majority-Vote Scheme)"]
        SemanticMap --> PanopticFusion
        
        PanopticFusion --> FinalSegmentation["Final Panoptic Segmentation"]
    end
```

Sources: [g3doc/projects/panoptic_deeplab.md:15-19]()

## Backbone Variants

Panoptic-DeepLab can use various backbone architectures:

1. **ResNet-50-Beta**: Replaces the original stem in ResNet-50 with the Inception stem (three 3x3 convolutions instead of one 7x7 convolution)

2. **Wide-ResNet-41**: A modified Wide-ResNet-38 with the last residual block removed and the second-to-last residual block repeated two more times

3. **SWideRNet-SAC-(1, 1, x)**, where x = {1, 3, 4.5}: Scales the backbone layers of Wide-ResNet-41 by a factor of x and employs Switchable Atrous Convolution

4. **MobileNetV3**: Lightweight architecture optimized for mobile applications

Sources: [g3doc/projects/panoptic_deeplab.md:43-56]()

## Performance on Benchmarks

### Cityscapes Panoptic Segmentation

Panoptic-DeepLab achieves strong results on the Cityscapes benchmark. The table below shows the performance of different backbone variants:

| Backbone | Output stride | PQ | mIoU | AP<sup>Mask</sup> |
|----------|:-------------:|:---:|:----:|:----------------:|
| MobilenetV3-S | 16 | 48.67 | 69.85 | 17.32 |
| MobilenetV3-L | 16 | 55.51 | 74.77 | 24.06 |
| ResNet-50 | 32 | 60.24 | 76.36 | 30.01 |
| ResNet-50-Beta | 32 | 61.16 | 77.37 | 31.58 |
| Wide-ResNet-41 | 16 | 64.83 | 81.92 | 36.07 |
| SWideRNet-SAC-(1, 1, 1) | 16 | 64.81 | 82.24 | 36.80 |
| SWideRNet-SAC-(1, 1, 3) | 16 | 67.05 | 82.67 | 38.59 |
| SWideRNet-SAC-(1, 1, 4.5) | 16 | 67.29 | 82.74 | 39.51 |

*All results obtained with single-scale inference and ImageNet-1K pretrained checkpoints*

Sources: [g3doc/projects/panoptic_deeplab.md:58-82]()

### COCO Panoptic Segmentation

Panoptic-DeepLab also performs well on the COCO dataset:

| Backbone | Output stride | Input resolution | PQ | mIoU | AP<sup>Mask</sup> |
|----------|:-------------:|:----------------:|:---:|:----:|:----------------:|
| ResNet-50 | 32 | 641 x 641 | 34.60 | 54.75 | 18.50 |
| ResNet-50-Beta | 32 | 641 x 641 | 35.10 | 54.98 | 19.24 |
| ResNet-50 | 16 | 641 x 641 | 35.67 | 55.52 | 19.40 |
| ResNet-50-Beta | 16 | 641 x 641 | 35.76 | 55.45 | 19.63 |

*All results obtained with single-scale inference and ImageNet-1K pretrained checkpoints*

Sources: [g3doc/projects/panoptic_deeplab.md:84-103]()

## Implementation Details

The Panoptic-DeepLab implementation in this codebase consists of:

1. **Backbone**: A convolutional neural network that extracts features from the input image
2. **ASPP**: Atrous Spatial Pyramid Pooling module that captures multi-scale information
3. **Decoders**: Separate decoder paths for semantic and instance segmentation
4. **Prediction Heads**: Specialized layers for predicting semantic classes, instance centers, and offset vectors
5. **Post-processing**: A fusion algorithm that combines the predictions into the final panoptic segmentation

```mermaid
classDiagram
    class PanopticDeepLab {
        backbone
        aspp
        semantic_decoder
        instance_decoder
        semantic_head
        center_head
        offset_head
        post_processor
        
        build()
        predict()
        post_process()
    }
    
    class PostProcessor {
        semantic_prediction
        instance_center_prediction
        instance_regression_prediction
        
        process()
        get_panoptic_segmentation()
    }
    
    PanopticDeepLab --> PostProcessor: uses
```

Sources: [g3doc/projects/panoptic_deeplab.md:7-19]()

## Usage

To use Panoptic-DeepLab:

1. Ensure proper [installation](../setup/installation.md) of the software
2. Prepare the target dataset (e.g., Cityscapes, COCO)
3. Download the ImageNet pretrained checkpoints and update the `initial_checkpoint` path in the configuration files
4. Use the provided configuration files in the appropriate directory for your dataset:
   - Cityscapes: `configs/cityscapes/panoptic_deeplab/`
   - COCO: `configs/coco/panoptic_deeplab/`

Sources: [g3doc/projects/panoptic_deeplab.md:27-36](), [g3doc/projects/panoptic_deeplab.md:62-63](), [g3doc/projects/panoptic_deeplab.md:87-89]()

## References

Panoptic-DeepLab was introduced in the paper "Panoptic-DeepLab: A Simple, Strong, and Fast Baseline for Bottom-Up Panoptic Segmentation" by Bowen Cheng et al. at CVPR 2020.

Sources: [g3doc/projects/panoptic_deeplab.md:107-119]()

---

# Page: Axial-DeepLab

# Axial-DeepLab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/projects/axial_deeplab.md](g3doc/projects/axial_deeplab.md)
- [g3doc/projects/max_deeplab.md](g3doc/projects/max_deeplab.md)
- [g3doc/projects/panoptic_deeplab.md](g3doc/projects/panoptic_deeplab.md)
- [model/layers/axial_block_groups.py](model/layers/axial_block_groups.py)
- [model/layers/dual_path_transformer.py](model/layers/dual_path_transformer.py)
- [model/layers/dual_path_transformer_test.py](model/layers/dual_path_transformer_test.py)
- [model/transformer_decoder/kmax_test.py](model/transformer_decoder/kmax_test.py)

</details>



## Introduction

Axial-DeepLab is a neural network architecture for panoptic segmentation that improves upon [Panoptic-DeepLab](#3.1) by incorporating axial self-attention modules. It uses a more efficient attention mechanism to capture long-range dependencies while maintaining computational efficiency. This document explains the architecture, attention mechanisms, and implementation details of Axial-DeepLab.

Axial-DeepLab is particularly effective for panoptic segmentation tasks, which combine semantic segmentation (classifying each pixel) and instance segmentation (distinguishing individual object instances).

Sources: [g3doc/projects/axial_deeplab.md:1-7](g3doc/projects/axial_deeplab.md:1-7)

## Architecture Overview

The key innovation of Axial-DeepLab is the factorization of 2D self-attention into two sequential 1D self-attention operations. This factorization significantly reduces the computational complexity that typically makes 2D attention prohibitive for dense prediction tasks on high-resolution images.

### Axial Attention Block Design

Axial-DeepLab replaces traditional convolutional residual blocks with axial-attention blocks in the backbone network.

```mermaid
flowchart TD
    subgraph "Axial-Attention Block"
        Input["Input Feature Map"] --> HeightAxis["Height-Axis Attention Layer"]
        HeightAxis --> WidthAxis["Width-Axis Attention Layer"]
        WidthAxis --> Output["Output Feature Map"]
        
        Input -.-> Shortcut["Skip Connection"]
        Shortcut -.-> Output
    end
```

Sources: [g3doc/projects/axial_deeplab.md:9-22](g3doc/projects/axial_deeplab.md:9-22)

### Position-Sensitive Attention

A key feature of Axial-DeepLab is its position-sensitive self-attention design, which differs from typical non-local blocks by explicitly incorporating positional information.

```mermaid
flowchart LR
    subgraph "Non-local Block"
        NL_Input["Input Feature"] --> NL_Query["1x1 Conv\nQuery"]
        NL_Input --> NL_Key["1x1 Conv\nKey"]
        NL_Input --> NL_Value["1x1 Conv\nValue"]
        NL_Query --> NL_Multiply["Matrix Multiply"]
        NL_Key --> NL_Multiply
        NL_Multiply --> NL_Softmax["Softmax"]
        NL_Softmax --> NL_Multiply2["Matrix Multiply"]
        NL_Value --> NL_Multiply2
        NL_Multiply2 --> NL_Output["Output"]
        NL_Input -.-> NL_Output
    end
    
    subgraph "Position-Sensitive Axial Attention"
        PS_Input["Input Feature"] --> PS_Query["1x1 Conv\nQuery"]
        PS_Input --> PS_Key["1x1 Conv\nKey"]
        PS_Input --> PS_Value["1x1 Conv\nValue"]
        PS_Query --> PS_RelPos["Relative\nPositional\nEncoding"]
        PS_Key --> PS_RelPos
        PS_RelPos --> PS_Multiply["Matrix Multiply"]
        PS_Multiply --> PS_Softmax["Softmax"]
        PS_Softmax --> PS_Multiply2["Matrix Multiply"]
        PS_Value --> PS_Multiply2
        PS_Multiply2 --> PS_Output["Output"]
        PS_Input -.-> PS_Output
    end
```

Sources: [g3doc/projects/axial_deeplab.md:38-51](g3doc/projects/axial_deeplab.md:38-51)

## Hybrid CNN-Transformer Architecture

Axial-DeepLab uses a hybrid architecture that combines CNNs with transformers for better speed-accuracy trade-offs.

```mermaid
flowchart TD
    Input["Input Image"] --> CNNStages["Early CNN Stages\n(ResNet/Wide-ResNet)"]
    
    subgraph "Axial-ResNet Backbone"
        CNNStages --> AxialBlocks["Axial-Attention Blocks\n(After stride 16)"]
        AxialBlocks --> BackboneOutput["Backbone Output Features"]
    end
    
    BackboneOutput --> PanopticHead["Panoptic Segmentation Head"]
    PanopticHead --> Output["Panoptic Segmentation Output"]
    
    classDef stageClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class AxialBlocks stageClass;
```

Instead of using standalone self-attention for the entire backbone, Axial-DeepLab stacks axial-attention blocks on top of the first few stages of a CNN backbone (typically after the stride 16 feature maps). This design choice provides a good balance between capturing long-range dependencies and computational efficiency.

Sources: [g3doc/projects/axial_deeplab.md:23-36](g3doc/projects/axial_deeplab.md:23-36)

## Implementation Details

### BlockGroup Implementation

The core implementation of Axial-DeepLab is in the `BlockGroup` class, which applies a group of residual blocks potentially with dual-path transformer layers.

```mermaid
classDiagram
    class BlockGroup {
        +__init__(filters, num_blocks, name, original_resnet_stride, etc.)
        +call(inputs, training)
        -_add_absolute_positional_encoding
        -_activation_fn
        -_num_blocks
        -_drop_path_keep_prob[]
        -_recompute_grad[]
    }
    
    class AxialBlock {
        +__init__(filters_list, kernel_size, strides, etc.)
        +call(inputs)
        -attention_type: "axial" or "global"
    }
    
    class DualPathTransformerLayer {
        +__init__(name, activation, filters, etc.)
        +call(inputs)
        +kmeans_assignment_step()
        +kmeans_update_memory_step()
    }
    
    BlockGroup --> AxialBlock : creates
    BlockGroup --> DualPathTransformerLayer : optionally creates
```

The `BlockGroup` determines which type of attention to use (axial or global) based on the feature map stride and configuration parameters. For Axial-DeepLab, axial attention is typically used for feature maps with stride 16 or greater.

Sources: [model/layers/axial_block_groups.py:42-322](model/layers/axial_block_groups.py:42-322)

### Dual-Path Architecture

Axial-DeepLab also supports a dual-path architecture where a transformer memory path complements the CNN pixel path:

```mermaid
flowchart LR
    subgraph "Dual-Path Architecture"
        direction TB
        PixelPath["Pixel Space (CNN Path)"] <--> M2P["Memory2Pixel\nAttention"]
        PixelPath <--> P2M["Pixel2Memory\nAttention"]
        MemoryPath["Memory Space\n(Transformer Path)"] <--> M2M["Memory2Memory\nSelf-Attention"]
        M2P <--> MemoryPath
        P2M <--> MemoryPath
    end
```

The `DualPathTransformerLayer` class implements this dual-path architecture, allowing bi-directional communication between the CNN path and the transformer memory path. This enables the model to leverage both local and global contextual information.

Sources: [model/layers/dual_path_transformer.py:107-651](model/layers/dual_path_transformer.py:107-651)

## Attention Operation Implementation

At the core of Axial-DeepLab is the `AttentionOperation` class, which computes multi-head attention with query, key, and value tensors:

```mermaid
flowchart LR
    Query["Query\n[batch, heads, query_len, channels]"] --> SimilarityCalc["Calculate\nSimilarity Logits"]
    Key["Key\n[batch, heads, key_len, channels]"] --> SimilarityCalc
    SimilarityCalc --> BatchNorm["Batch\nNormalization"]
    BatchNorm --> Activation["Attention Activation\n(Softmax/Sigmoid)"]
    Activation --> Retrieve["Retrieve Value"]
    Value["Value\n[batch, key_len, heads, value_channels]"] --> Retrieve
    Retrieve --> OutputBN["Output\nBatch Norm"]
    OutputBN --> OutputAct["Output\nActivation"]
    OutputAct --> Reshape["Reshape to\n[batch, query_len, heads*value_channels]"]
```

The attention operation includes several optimizations:
- Batch normalization on the similarity logits and retrieved values
- Support for different activation functions (softmax or sigmoid)
- Proper reshaping for multi-head attention

Sources: [model/layers/dual_path_transformer.py:41-104](model/layers/dual_path_transformer.py:41-104)

## Model Variants and Performance

Axial-DeepLab supports several backbone variants:

1. **Axial-SWideRNet**: Scaling Wide ResNet with axial-attention blocks in the last two stages
2. **MaX-DeepLab-S-Backbone**: ResNet-50-Beta with axial-attention blocks in the last two stages
3. **MaX-DeepLab-L-Backbone**: Wide ResNet-41 with a stacked decoder and axial-attention blocks

### Performance on Cityscapes

| Backbone | Output stride | Input resolution | PQ | mIoU | AP<sup>Mask</sup> |
|----------|---------------|------------------|----|----|-----------------|
| Axial-SWideRNet-(1, 1, 1) | 16 | 1025 x 2049 | 66.63 | 83.43 | 37.18 |
| Axial-SWideRNet-(1, 1, 3) | 16 | 1025 x 2049 | 67.63 | 83.97 | 40.00 |
| Axial-SWideRNet-(1, 1, 4.5) | 16 | 1025 x 2049 | 68.53 | 83.49 | 39.51 |
| MaX-DeepLab-S-Backbone | 16 | 1025 x 2049 | 64.97 | 82.63 | 35.55 |
| MaX-DeepLab-L-Backbone | 16 | 1025 x 2049 | 66.77 | 83.67 | 38.09 |

Performance metrics:
- **PQ**: Panoptic Quality
- **mIoU**: mean Intersection over Union (semantic segmentation)
- **AP<sup>Mask</sup>**: Average Precision for masks (instance segmentation)

Sources: [g3doc/projects/axial_deeplab.md:92-112](g3doc/projects/axial_deeplab.md:92-112)

## Prerequisites and Usage

To use Axial-DeepLab:

1. Install DeepLab2 with TensorFlow ≥ 2.6 (required for the attention layers)
2. Prepare your dataset (e.g., Cityscapes)
3. Download the ImageNet pretrained checkpoints
4. Use the appropriate configuration file from the `configs/cityscapes/axial_deeplab` directory

Sources: [g3doc/projects/axial_deeplab.md:53-67](g3doc/projects/axial_deeplab.md:53-67)

## Conclusion

Axial-DeepLab represents a significant advancement in panoptic segmentation by efficiently incorporating transformer-like attention mechanisms into CNN architectures. The key innovations of factorized axial attention and position-sensitive design allow the model to capture long-range dependencies while maintaining computational efficiency. This makes it particularly effective for dense prediction tasks like panoptic segmentation.

For more advanced transformer-based models in the DeepLab family, see [MaX-DeepLab](#3.3) and [kMaX-DeepLab](#3.4).

---

# Page: MaX-DeepLab

# MaX-DeepLab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/projects/axial_deeplab.md](g3doc/projects/axial_deeplab.md)
- [g3doc/projects/max_deeplab.md](g3doc/projects/max_deeplab.md)
- [g3doc/projects/panoptic_deeplab.md](g3doc/projects/panoptic_deeplab.md)
- [model/builder.py](model/builder.py)
- [model/kmax_deeplab.py](model/kmax_deeplab.py)

</details>



## Overview

MaX-DeepLab is the first fully end-to-end method for panoptic segmentation in the DeepLab family. It removes the need for hand-designed priors such as object bounding boxes, instance centers, non-maximum suppression, or thing-stuff merging algorithms that were required in previous panoptic segmentation approaches. The model directly predicts a set of class-labeled, non-overlapping masks using a mask transformer architecture.

For information about kMaX-DeepLab, which extends MaX-DeepLab with k-means cross-attention, see [kMaX-DeepLab](#3.4).

Sources: [g3doc/projects/max_deeplab.md:1-9]()

## Key Innovations

1. **End-to-End Architecture**: MaX-DeepLab predicts panoptic segmentation masks directly without requiring any post-processing heuristics.

2. **Dual-Path Framework**: Introduces a global memory path alongside the pixel path CNN, enabling interaction between pixel features and global object representations.

3. **Mask Transformer**: Employs a transformer architecture to predict masks and class labels simultaneously.

4. **PQ-style Loss Function**: Uses a panoptic quality inspired loss function that matches and optimizes predicted masks to ground truth masks.

Sources: [g3doc/projects/max_deeplab.md:10-26]()

## Architecture

MaX-DeepLab employs a dual-path architecture that processes both pixel-level features and global memory representations.

```mermaid
flowchart TD
    subgraph "MaX-DeepLab Architecture"
        Input["Input Image"] --> CNN["Pixel Path CNN\n(Backbone)"]
        CNN --> PixelFeatures["Pixel Features"]
        
        MemInit["Global Memory\nInitialization"] --> Memory["Memory Path\n(Global Features)"]
        
        subgraph "Dual-Path Transformer"
            PixelFeatures <--> |"Self-Attention"| PixelFeatures
            Memory <--> |"Self-Attention"| Memory
            PixelFeatures --> |"Memory-to-Pixel\nCross-Attention"| PixelFeatures
            Memory --> |"Pixel-to-Memory\nCross-Attention"| Memory
        end
        
        PixelFeatures --> PixelHead["Pixel Head\n(Semantic Segmentation)"]
        Memory --> MaskHead["Mask Head\n(Instance Classification)"]
        
        PixelFeatures --> MaskDecoder["Mask Decoder"]
        Memory --> MaskDecoder
        
        MaskDecoder --> MaskLogits["Mask Logits"]
        MaskHead --> ClassLogits["Class Logits"]
        
        MaskLogits --> Panoptic["Panoptic Segmentation"]
        ClassLogits --> Panoptic
    end
```

Sources: [g3doc/projects/max_deeplab.md:17-26](), [model/builder.py:177-183]()

### Dual-Path Interaction

A key feature of MaX-DeepLab is the bidirectional interaction between the pixel and memory paths through four types of attention:

```mermaid
flowchart LR
    subgraph "Dual-Path Attention Mechanisms"
        direction TB
        subgraph "Pixel Path"
            P1["Pixel\nFeatures"] --> PSA["Pixel\nSelf-Attention"] --> P2["Updated\nPixel Features"]
            P2 --> MPC["Memory-to-Pixel\nCross-Attention"] --> P3["Final\nPixel Features"]
        end
        
        subgraph "Memory Path"
            M1["Memory\nFeatures"] --> MSA["Memory\nSelf-Attention"] --> M2["Updated\nMemory Features"]
            M2 --> PMC["Pixel-to-Memory\nCross-Attention"] --> M3["Final\nMemory Features"]
        end
        
        P1 -.-> PMC
        M1 -.-> MPC
    end
```

The four types of attention allow comprehensive interaction:
1. **Pixel Self-Attention**: Captures pixel-to-pixel relationships
2. **Memory Self-Attention**: Updates global object representations
3. **Memory-to-Pixel Cross-Attention**: Allows pixels to query information from memory
4. **Pixel-to-Memory Cross-Attention**: Allows memory to extract information from pixels

Sources: [g3doc/projects/max_deeplab.md:17-26]()

## Implementation Details

### Code Structure

MaX-DeepLab is implemented as one of the meta-architectures in the DeepLab2 framework:

```mermaid
classDiagram
    class MaXDeepLab {
        +__init__(decoder_options, max_deeplab_options, ignore_label, bn_layer)
        +call(pixel_feature, transformer_feature, training)
        +checkpoint_items
    }
    
    class DeeplabModel {
        +build_encoder()
        +build_decoder()
        +call(inputs, training)
    }
    
    DeeplabModel --> MaXDeepLab : uses
    
    class builder {
        +create_encoder()
        +create_decoder()
    }
    
    builder --> MaXDeepLab : creates
```

The main implementation is in the `max_deeplab.py` file within the decoder directory, which is instantiated through the model builder.

Sources: [model/builder.py:177-183]()

### Core Components

MaX-DeepLab consists of several key components:

1. **Backbone**: Usually a ResNet variant or Axial-ResNet, which processes the input image to extract pixel features.

2. **Pixel Decoder**: Processes and upsamples the features from the backbone.

3. **Transformer Decoder**: Contains the dual-path transformer that handles attention between pixel and memory paths.

4. **Prediction Heads**:
   - Semantic Head: Produces per-pixel semantic segmentation
   - Instance Head: Predicts class labels for each mask slot
   - Mask Head: Generates mask logits for each instance

When MaX-DeepLab is created through the builder, the appropriate components are assembled based on the configuration:

```python
# Model creation in builder.py
def create_decoder(model_options, bn_layer, ignore_label, use_auxiliary_semantic_head=True):
    # ...
    elif meta_architecture == 'max_deeplab':
        return max_deeplab.MaXDeepLab(
            model_options.decoder,
            model_options.max_deeplab,
            ignore_label=ignore_label,
            bn_layer=bn_layer,
            use_auxiliary_semantic_head=use_auxiliary_semantic_head)
```

Sources: [model/builder.py:135-185]()

### MaX-DeepLab Variants

The repository provides two main variants of MaX-DeepLab:

1. **MaX-DeepLab-S**: A smaller variant that replaces the last two stages of ResNet-50-beta with axial-attention blocks and applies a small dual-path transformer.

2. **MaX-DeepLab-L**: A larger variant that builds on Wide ResNet-41 with added stacked decoder and axial-attention blocks on all feature maps with output stride 16 and larger.

Sources: [g3doc/projects/max_deeplab.md:47-55](), [g3doc/projects/axial_deeplab.md:87-91]()

## Training and Inference

### Loss Function

MaX-DeepLab is trained end-to-end with a Panoptic Quality (PQ) inspired loss function. This loss function consists of:

1. **Mask Loss**: Ensures predicted masks match ground truth masks
2. **Class Loss**: Ensures correct class prediction for each mask
3. **Auxiliary Semantic Loss**: Additional supervision for pixel-level semantic segmentation

The PQ-style loss matches predicted masks to ground truth masks using a similarity metric.

### Inference Process

During inference, MaX-DeepLab follows these steps:

```mermaid
flowchart TD
    Input["Input Image"] --> Normalize["Normalize Input"]
    Normalize --> Forward["Forward Pass through Model"]
    Forward --> MaskLogits["Mask Logits"]
    Forward --> ClassLogits["Class Logits"]
    
    MaskLogits --> ArgMax["Mask ArgMax\n(Assign each pixel to highest-scoring mask)"]
    ClassLogits --> ClassPred["Class Predictions"]
    
    ArgMax --> Combine["Combine Masks and Classes"]
    ClassPred --> Combine
    
    Combine --> PanopticOutput["Panoptic Segmentation Output"]
```

Unlike previous approaches, MaX-DeepLab doesn't require any post-processing steps like non-maximum suppression or mask merging. The mask argmax operation directly produces non-overlapping masks.

Sources: [kmax_deeplab.py:165-196]()

## Code Implementation

### Main Class

The main `MaXDeepLab` class is implemented in the decoder directory and serves as the prediction head in the DeepLab2 framework:

```python
# In model/decoder/max_deeplab.py
class MaXDeepLab(tf.keras.Model):
  """MaX-DeepLab decoder prediction heads."""

  def __init__(self,
               decoder_options,
               max_deeplab_options,
               ignore_label,
               bn_layer,
               use_auxiliary_semantic_decoder=True,
               use_auxiliary_semantic_head=True,
               activation='relu'):
      # Implementation details...
```

The class takes features from both the pixel path and the transformer memory path and produces mask logits, class logits, and auxiliary outputs.

### Using in kMaX-DeepLab

While MaX-DeepLab is a standalone model, its components are also used in kMaX-DeepLab. The auxiliary predictor in kMaX-DeepLab uses MaX-DeepLab:

```python
# In model/kmax_deeplab.py
def auxiliary_predictor_func():
  return max_deeplab.MaXDeepLab(
      config.model_options.decoder,
      config.model_options.max_deeplab,
      ignore_label=dataset_descriptor.ignore_label,
      bn_layer=norm_layer,
      use_auxiliary_semantic_decoder=False,
      use_auxiliary_semantic_head=False,
      activation='gelu')
```

This showcases how MaX-DeepLab components can be reused in more advanced architectures.

Sources: [model/kmax_deeplab.py:67-75]()

## Performance and Model Zoo

MaX-DeepLab has been evaluated on the COCO panoptic segmentation dataset with multiple configurations:

| Model | Input Resolution | Training Steps | PQ | PQ<sup>thing</sup> | PQ<sup>stuff</sup> |
|-------|------------------|---------------|-----|---------------------|-------------------|
| MaX-DeepLab-S | 641 x 641 | 100k | 45.9 | 49.2 | 40.9 |
| MaX-DeepLab-S | 1025 x 1025 | 400k | 49.0 | 54.0 | 41.4 |
| MaX-DeepLab-L | 1025 x 1025 | 400k | 51.3 | 57.5 | 42.0 |

The models are available as pretrained checkpoints, and their configurations can be found in the `configs/coco/max_deeplab` directory.

Sources: [g3doc/projects/max_deeplab.md:56-76]()

## Evolution in DeepLab Family

MaX-DeepLab represents a significant evolution in the DeepLab model family, moving from bottom-up approaches like Panoptic-DeepLab to an end-to-end transformer-based architecture:

```mermaid
flowchart LR
    DeepLabV3["DeepLabV3\n(Semantic Segmentation)"] --> DeepLabV3Plus["DeepLabV3+\n(Enhanced Semantic)"]
    DeepLabV3Plus --> PanopticDeepLab["Panoptic-DeepLab\n- Bottom-up approach\n- Instance center heatmap"]
    PanopticDeepLab --> AxialDeepLab["Axial-DeepLab\n- Axial-attention blocks\n- Position-sensitive attention"]
    AxialDeepLab --> MaXDeepLab["MaX-DeepLab\n- Mask Transformer\n- End-to-end approach\n- Dual-path architecture"]
    MaXDeepLab --> KMaXDeepLab["kMaX-DeepLab\n- k-means cross-attention\n- Cluster-wise argmax"]
```

This progression shows the move from hand-designed components toward more end-to-end, learned approaches.

Sources: [g3doc/projects/panoptic_deeplab.md:1-19](), [g3doc/projects/axial_deeplab.md:1-22](), [g3doc/projects/max_deeplab.md:1-7]()

## Usage

To use MaX-DeepLab, you need to:

1. Make sure the software is properly installed with TensorFlow >= 2.6
2. Prepare your dataset (e.g., COCO)
3. Download the ImageNet pretrained checkpoints
4. Use one of the provided configuration files or create your own

The model can be instantiated through the DeepLab2 model builder:

```python
# Example of creating a MaX-DeepLab model
decoder = builder.create_decoder(
    model_options=config.model_options,
    bn_layer=tf.keras.layers.BatchNormalization,
    ignore_label=dataset_descriptor.ignore_label,
    use_auxiliary_semantic_head=True)
```

For training and evaluation, follow the standard DeepLab2 workflow using the appropriate configuration files for MaX-DeepLab.

Sources: [g3doc/projects/max_deeplab.md:28-45](), [model/builder.py:177-183]()

## Conclusion

MaX-DeepLab represents a significant advancement in panoptic segmentation by introducing a fully end-to-end approach. Its dual-path architecture with mask transformers eliminates the need for hand-designed priors and post-processing steps. The model achieves competitive performance on benchmark datasets and serves as the foundation for further advancements like kMaX-DeepLab.

---

# Page: kMaX-DeepLab

# kMaX-DeepLab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/img/kmax_deeplab/clustering_view_of_mask_transformer.png](g3doc/img/kmax_deeplab/clustering_view_of_mask_transformer.png)
- [g3doc/img/kmax_deeplab/kmax_decoder.png](g3doc/img/kmax_deeplab/kmax_decoder.png)
- [g3doc/projects/imagenet_pretrained_checkpoints.md](g3doc/projects/imagenet_pretrained_checkpoints.md)
- [g3doc/projects/kmax_deeplab.md](g3doc/projects/kmax_deeplab.md)
- [model/builder.py](model/builder.py)
- [model/kmax_deeplab.py](model/kmax_deeplab.py)
- [model/pixel_decoder/kmax.py](model/pixel_decoder/kmax.py)
- [model/pixel_decoder/kmax_test.py](model/pixel_decoder/kmax_test.py)
- [model/transformer_decoder/kmax.py](model/transformer_decoder/kmax.py)

</details>



This page documents the kMaX-DeepLab architecture implementation in the DeepLab2 repository. kMaX-DeepLab (k-means Mask Transformer) is an end-to-end panoptic segmentation model that introduces a novel k-means cross-attention mechanism. It builds upon previous architectures like MaX-DeepLab (see [MaX-DeepLab](#3.3)) but replaces the traditional cross-attention with a k-means inspired approach.

## Architecture Overview

kMaX-DeepLab consists of a dual-path architecture with four main components that work together to transform input images into panoptic segmentation outputs:

```mermaid
flowchart TD
    subgraph KMaXDeepLab["KMaXDeepLab Class"]
        Input["Input Image"] --> Normalize["Normalize input_tensor / 127.5 - 1.0"]
        Normalize --> PixelEncoder["_pixel_encoder (Backbone)"]
        PixelEncoder --> PixelDecoder["_pixel_decoder (KMaXPixelDecoder)"]
        PixelDecoder --> TransformerDecoder["_transformer_decoder (KMaXTransformerDecoder)"]
        TransformerDecoder --> Predictor["_predictor (MaXDeepLab)"]
        Predictor --> PostProcessor["_post_processor"]
        PostProcessor --> Output["Panoptic Segmentation Result"]
    end
```

Sources: [model/kmax_deeplab.py:32-237](), [model/builder.py:188-304]()

## Architectural Components

### Pixel Encoder (Backbone)

The pixel encoder (backbone) extracts features from the input image. kMaX-DeepLab supports multiple backbone options:

- **ConvNeXt**: Tiny, Small, Base, Large variants
- **MoaT**: Modern architecture with attention
- **ResNet-based models**: Including Axial-ResNet-50 (MaX-S with GeLU)

The pixel encoder is instantiated through the `create_kmax_meta_pixel_encoder` function with various options for architecture type, drop path keep probability, and normalization layer.

Sources: [model/builder.py:188-234](), [model/kmax_deeplab.py:80-85]()

### Pixel Decoder

The pixel decoder processes multi-scale features from the encoder through a series of stages, with skip connections from the backbone. It's implemented by the `KMaXPixelDecoder` class, which supports:

- Multiple stages with different block types (axial or bottleneck)
- Skip connections from the pixel encoder
- Layer normalization for encoder features

```mermaid
flowchart TD
    subgraph KMaXPixelDecoder["KMaXPixelDecoder Class"]
        Input["Encoder Features (endpoints)"] --> Stage5["Stage5 (OS32)"]
        Stage5 --> Stage5Norm["Backbone Norm 0"]
        Stage5Norm --> Stage5Blocks["axial_block (OS32)"]
        Stage5Blocks --> Skip4["Skip Connection 1"]
        
        Backbone4["Backbone Stage4 (OS16)"] --> BackboneNorm4["Backbone Norm 1"]
        BackboneNorm4 --> Skip4
        Skip4 --> Stage4Blocks["axial_block (OS16)"]
        Stage4Blocks --> Skip3["Skip Connection 2"]
        
        Backbone3["Backbone Stage3 (OS8)"] --> BackboneNorm3["Backbone Norm 2"]
        BackboneNorm3 --> Skip3
        Skip3 --> Stage3Blocks["bottleneck_block (OS8)"]
        Stage3Blocks --> Skip2["Skip Connection 3"]
        
        Backbone2["Backbone Stage2 (OS4)"] --> BackboneNorm2["Backbone Norm 3"]
        BackboneNorm2 --> Skip2
        Skip2 --> Stage2Blocks["bottleneck_block (OS4)"]
        Stage2Blocks --> Output["decoder_output (OS4 or OS2)"]
    end
```

The pixel decoder uses different configurations based on the dataset:
- COCO: 4 stages with output stride 4
- Cityscapes: 5 stages with output stride 2 (higher resolution)

Sources: [model/pixel_decoder/kmax.py:76-197](), [model/builder.py:237-274]()

### Transformer Decoder with k-means Cross-Attention

The transformer decoder is the core innovation of kMaX-DeepLab, implemented in the `KMaXTransformerDecoder` class. Key features include:

- Cluster centers that are trainable parameters
- Series of transformer decoder blocks with k-means cross-attention
- Processing decoder features at different output strides (32, 16, 8)
- Projecting cluster centers to class and mask embeddings

The transformer decoder blocks use the `transformer_decoder_block` function with `use_kmeans_cross_attention` set to `True` in the configuration.

Sources: [model/transformer_decoder/kmax.py:46-67](), [model/transformer_decoder/kmax.py:70-193](), [model/builder.py:277-303]()

### Prediction Head

kMaX-DeepLab uses the same prediction head as MaX-DeepLab, which is implemented in the `MaXDeepLab` class. The prediction head:

- Receives class embeddings and mask embeddings from the transformer decoder
- Generates semantic segmentation predictions
- Produces instance-aware mask predictions
- Combines them to create the final panoptic segmentation output

Sources: [model/kmax_deeplab.py:124-131]()

## K-means Cross-Attention Mechanism

The key innovation in kMaX-DeepLab is the k-means cross-attention mechanism, which differs from traditional cross-attention:

```mermaid
flowchart TD
    subgraph StandardCrossAttention["Standard Cross-Attention (MaX-DeepLab)"]
        PF1["Pixel Features"] --> Aff1["Compute Affinity"]
        Aff1 --> Softmax["Apply Softmax along\nSpatial Dimension"]
        Softmax --> WA1["Weighted Aggregation"]
        WA1 --> UC1["Updated Centers"]
    end
    
    subgraph KmeansCrossAttention["k-means Cross-Attention (kMaX-DeepLab)"]
        PF2["Pixel Features"] --> Aff2["Compute Affinity"]
        Aff2 --> Argmax["Apply Argmax along\nCluster Center Dimension"]
        Argmax --> HA["Hard Assignment\n(similar to k-means)"]
        HA --> WA2["Weighted Aggregation"]
        WA2 --> UC2["Updated Centers"]
    end
```

The k-means cross-attention:
1. Computes affinity between pixel features and cluster centers
2. Applies argmax along cluster center dimension (instead of softmax along spatial dimension)
3. Creates a hard assignment of pixels to clusters (similar to k-means clustering)
4. Updates cluster centers by aggregating pixel features based on the assignment

This approach is inspired by the k-means clustering algorithm, treating the transformer's attention mechanism as iterative cluster assignment and update steps.

Sources: [model/transformer_decoder/kmax.py:16-33](), [model/transformer_decoder/kmax.py:46-67]()

## Implementation Details

The `KMaXDeepLab` class ([model/kmax_deeplab.py:32-237]()) ties everything together:

1. During initialization:
   - Creates the pixel encoder using `create_kmax_meta_pixel_encoder`
   - Creates the pixel decoder using `create_kmax_meta_pixel_decoder`
   - Creates the transformer decoder using `create_kmax_meta_transformer_decoder`
   - Creates the predictor (MaX-DeepLab prediction head)
   - Creates a post-processor for generating the final segmentation results

2. During the forward pass (`call` method):
   - Normalizes the input: `input_tensor / 127.5 - 1.0`
   - Forwards the input through the pixel encoder to get multi-scale features
   - Forwards encoder features through the pixel decoder
   - Forwards decoder features through the transformer decoder
   - Forwards transformer features through the predictor
   - (Optionally) Post-processes the predictions

The implementation includes dataset-specific configurations:

| Dataset | High-Resolution Output Stride | Number of Mask Slots | Auxiliary Semantic Decoder | Transformer Decoder Drop Path Keep Prob |
|---------|------------------------------|---------------------|---------------------------|----------------------------------------|
| Cityscapes | 2 | 256 | False | 0.8 |
| COCO | 4 | 128 | True | 0.8 |
| ADE20K | 4 | 128 | True | 1.0 |

Sources: [model/kmax_deeplab.py:89-109](), [model/kmax_deeplab.py:139-196]()

## Configuration and Usage

kMaX-DeepLab can be configured through the `ExperimentOptions` protocol buffer. Key configuration aspects include:

1. **Backbone selection**: Configured through `config.model_options.backbone.name`
   - For ResNet models: `"kmax_resnet50"`, etc.
   - For ConvNeXt models: Configured through `pixel_encoder_name`

2. **Dataset-specific parameters**:
   - Cityscapes: High-resolution output stride 2, 256 mask slots
   - COCO: Output stride 4, 128 mask slots
   - ADE20K: Output stride 4, 128 mask slots

3. **Training and inference configurations**:
   - Normalization types: Synchronized BatchNorm vs. standard BatchNorm
   - Loss function components inherited from MaX-DeepLab
   - Auxiliary outputs for deeper supervision during training

The model has `checkpoint_items` property that exposes its key components for easy checkpoint saving and loading.

Sources: [model/kmax_deeplab.py:198-208](), [g3doc/projects/kmax_deeplab.md:43-49]()

## Experimental Results

kMaX-DeepLab has been evaluated on several datasets:

1. **COCO**: Achieved up to 58.1 PQ with ConvNeXt-L backbone
2. **Cityscapes**: Achieved up to 68.4 PQ with ConvNeXt-L backbone
3. **ADE20K**: Achieved up to 50.9 PQ with ConvNeXt-L backbone at 1281×1281 resolution

The model outperforms previous approaches like MaX-DeepLab through its improved k-means cross-attention mechanism.

Sources: [g3doc/projects/kmax_deeplab.md:65-84](), [g3doc/projects/kmax_deeplab.md:90-107](), [g3doc/projects/kmax_deeplab.md:112-138]()

---

# Page: Video Panoptic Segmentation Models

# Video Panoptic Segmentation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cityscapes_dvps/vip_deeplab/resnet50_beta_os32.textproto](configs/cityscapes_dvps/vip_deeplab/resnet50_beta_os32.textproto)
- [evaluation/video_panoptic_quality.py](evaluation/video_panoptic_quality.py)
- [model.proto](model.proto)
- [model/decoder/vip_deeplab_decoder.py](model/decoder/vip_deeplab_decoder.py)
- [model/post_processor/vip_deeplab.py](model/post_processor/vip_deeplab.py)
- [model/post_processor/vip_deeplab_test.py](model/post_processor/vip_deeplab_test.py)
- [video/motion_deeplab.py](video/motion_deeplab.py)
- [video/vip_deeplab.py](video/vip_deeplab.py)

</details>



This document describes the video panoptic segmentation models implemented in DeepLab2. These models extend the concept of panoptic segmentation (which unifies semantic and instance segmentation) to the video domain, enabling consistent segmentation across video frames. The DeepLab2 framework implements two approaches for video panoptic segmentation: ViP-DeepLab and Motion-DeepLab.

## 1. Overview of Video Panoptic Segmentation

Video panoptic segmentation aims to segment every pixel in video frames with a semantic class label and an instance ID that is consistent across frames. This task combines:

1. Semantic segmentation (classifying each pixel)
2. Instance segmentation (distinguishing individual objects)
3. Temporal consistency (maintaining instance identity across frames)

```mermaid
graph LR
    subgraph "Video Panoptic Segmentation Task"
        SemanticSeg["Semantic Segmentation<br>Classify each pixel"]
        InstanceSeg["Instance Segmentation<br>Distinguish individual objects"]
        TempConsistency["Temporal Consistency<br>Maintain instance IDs over time"]
        SemanticSeg --> PanopticSeg
        InstanceSeg --> PanopticSeg
        PanopticSeg["Panoptic Segmentation<br>Unified segmentation framework"] --> VideoPanoptic
        TempConsistency --> VideoPanoptic
        VideoPanoptic["Video Panoptic Segmentation<br>Frame-consistent panoptic segmentation"]
    end
```

Sources: [evaluation/video_panoptic_quality.py:16-32](), [video/vip_deeplab.py:16-35]()

## 2. ViP-DeepLab Model

### 2.1 Overview

ViP-DeepLab (Visual Perception with Depth-aware Video Panoptic Segmentation) extends Panoptic-DeepLab to handle video data and additionally incorporates depth prediction. It processes pairs of consecutive frames to generate panoptic segmentation with temporally consistent instance IDs.

```mermaid
flowchart TD
    subgraph "ViP-DeepLab Architecture"
        Input["Input Frame Pair<br>(Current + Next Frame)"] --> Encoder["Encoder<br>(ResNet/MobileNet backbone)"]
        Encoder --> Features["Feature Maps"]
        
        Features --> SemanticDecoder["Semantic Decoder<br>(ASPP + Decoder)"]
        Features --> InstanceDecoder["Instance Decoder<br>(ASPP + Decoder)"]
        Features --> NextInstanceDecoder["Next-Frame Instance Decoder<br>(ASPP + Decoder)"]
        
        SemanticDecoder --> SemanticHead["Semantic Head<br>PRED_SEMANTIC_LOGITS_KEY"]
        InstanceDecoder --> CenterHead["Center Head<br>PRED_CENTER_HEATMAP_KEY"]
        InstanceDecoder --> RegressionHead["Regression Head<br>PRED_OFFSET_MAP_KEY"]
        NextInstanceDecoder --> NextRegressionHead["Next-Frame Regression Head<br>PRED_NEXT_OFFSET_MAP_KEY"]
        
        SemanticHead & CenterHead & RegressionHead --> PostProcessor["Panoptic Post-Processor"]
        PostProcessor --> CurrentPanoptic["Current Frame<br>Panoptic Segmentation"]
        NextRegressionHead & CurrentPanoptic --> Stitcher["Video Panoptic<br>Prediction Stitcher"]
        Stitcher --> NextPanoptic["Next Frame<br>Panoptic Segmentation<br>with Consistent IDs"]
    end
```

Sources: [video/vip_deeplab.py:35-93](), [model/decoder/vip_deeplab_decoder.py:31-46]()

### 2.2 Architecture Components

ViP-DeepLab consists of the following key components:

1. **Encoder**: A backbone network (e.g., ResNet, MobileNet) that extracts features from input images.
2. **Dual-Decoder Structure**:
   - Semantic decoder for pixel-level class prediction
   - Instance decoder for instance center prediction and offset regression
   - Next-frame instance decoder for predicting next-frame center offsets
3. **Multiple Task-Specific Heads**:
   - Semantic head for semantic segmentation
   - Center head for instance center heatmap prediction
   - Regression head for offset prediction to instance centers
   - Next-frame regression head for predicting offsets to instance centers in the next frame
   - Optional depth head for depth prediction
4. **Video Panoptic Prediction Stitcher**: A component that maintains instance ID consistency across frames

The dual-decoder and heads structure is implemented in the `ViPDeepLabDecoder` class:

```mermaid
classDiagram
    class ViPDeepLabDecoder {
        -_semantic_decoder: PanopticDeepLabSingleDecoder
        -_semantic_head: PanopticDeepLabSingleHead
        -_instance_decoder: PanopticDeepLabSingleDecoder
        -_instance_center_head: PanopticDeepLabSingleHead
        -_instance_regression_head: PanopticDeepLabSingleHead
        -_next_instance_decoder: PanopticDeepLabSingleDecoder
        -_next_instance_regression_head: PanopticDeepLabSingleHead
        -_depth_head: PanopticDeepLabSingleHead
        +call(features, next_features, training)
        +reset_pooling_layer()
        +set_pool_size(pool_size)
        +get_pool_size()
    }
```

Sources: [model/decoder/vip_deeplab_decoder.py:31-175](), [model/decoder/vip_deeplab_decoder.py:243-317]()

### 2.3 Inference Flow

During inference, ViP-DeepLab performs the following steps:

1. Process a pair of consecutive frames (current and next)
2. Extract features using the encoder backbone
3. Generate semantic segmentation, instance centers, and offsets for both frames
4. Perform panoptic post-processing on the current frame
5. Apply the stitching algorithm to maintain consistent instance IDs between frames

The model can also support multi-scale inference by processing the input at different scales and averaging the predictions.

Sources: [video/vip_deeplab.py:94-149](), [video/vip_deeplab.py:150-241]()

### 2.4 Video Panoptic Prediction Stitching

The core innovation of ViP-DeepLab is its stitching algorithm that maintains instance ID consistency across frames. This is implemented in the `VideoPanopticPredictionStitcher` class.

The algorithm works as follows:

1. Concatenate the current and next frames horizontally
2. Run the model on the concatenated frames to get predictions
3. Compute IoU (Intersection over Union) between segmented instances
4. Match instances between frames based on IoU
5. Propagate instance IDs from the current frame to the next frame based on matches

```mermaid
flowchart TD
    subgraph "Stitching Algorithm"
        A1["Increase next-frame instance IDs<br>to avoid ID overlap"] --> B1
        B1["Compute IoU between<br>instances in both frames"] --> C1
        C1["Match instances by IoU<br>with same semantic category"] --> D1
        D1["Propagate instance IDs<br>from current to next frame"] --> E1
        E1["Output next frame with<br>consistent instance IDs"]
    end
```

Sources: [model/post_processor/vip_deeplab.py:137-330](), [video/vip_deeplab.py:220-237]()

### 2.5 Depth-Aware Perception

ViP-DeepLab also incorporates depth prediction as an auxiliary task. The depth head predicts per-pixel depth values, which can enhance the model's understanding of the 3D scene structure.

The depth prediction is implemented as follows:
- Uses features from the semantic decoder
- Applies a depth-specific head to predict depth values
- Scales the output to a predefined depth range using sigmoid activation

This depth awareness helps improve the overall segmentation performance, especially for distinguishing objects at different distances.

Sources: [model/decoder/vip_deeplab_decoder.py:84-96](), [model/decoder/vip_deeplab_decoder.py:263-273]()

## 3. Motion-DeepLab Model

### 3.1 Overview

Motion-DeepLab is an alternative approach for video panoptic segmentation that focuses on tracking objects through motion prediction. Unlike ViP-DeepLab which uses a stitching algorithm, Motion-DeepLab directly assigns tracking IDs to instances and maintains them across frames.

```mermaid
flowchart TD
    subgraph "Motion-DeepLab Architecture"
        Input["Input Frame<br>(With previous heatmap)"] --> Encoder["Encoder<br>(Backbone)"]
        Encoder --> Features["Feature Maps"]
        Features --> Decoder["Decoder"]
        Decoder --> SemanticHead["Semantic Head"]
        Decoder --> CenterHead["Center Head"]
        Decoder --> OffsetHead["Offset Head"]
        Decoder --> FrameOffsetHead["Frame Offset Head<br>(For tracking)"]
        
        SemanticHead & CenterHead & OffsetHead --> PostProcessor["Panoptic Post-Processor"]
        PostProcessor --> PanopticOutput["Panoptic Segmentation"]
        
        PanopticOutput --> RenderFn["Render Panoptic Map<br>as Heatmap"]
        RenderFn --> NextHeatmap["Next Frame Heatmap"]
        
        PanopticOutput & NextHeatmap & FrameOffsetHead --> TrackFn["Track Function<br>(assign_instances_to_previous_tracks)"]
        TrackFn --> TrackingOutput["Video Panoptic Segmentation<br>with Tracking IDs"]
        
        TrackingOutput --> Buffer["Update Previous Frame<br>Prediction Buffer"]
        Buffer --> |"Next frame"| Input
    end
```

Sources: [video/motion_deeplab.py:32-110](), [video/motion_deeplab.py:112-177]()

### 3.2 Key Components

Motion-DeepLab consists of the following components:

1. **Encoder-Decoder Structure**: Similar to ViP-DeepLab, but with a focus on motion prediction
2. **Frame-level Tracking System**:
   - Maintains a buffer of previous frame predictions
   - Assigns and maintains tracking IDs for instances across frames
3. **Center Rendering**: Renders the panoptic segmentation as a heatmap for the next frame

Motion-DeepLab maintains several state variables to enable tracking:
- `_prev_center_prediction`: Stores the center heatmap from the previous frame
- `_prev_center_list`: Stores the center coordinates of instances from the previous frame
- `_next_tracking_id`: Keeps track of the next available tracking ID

Sources: [video/motion_deeplab.py:73-92](), [video/motion_deeplab.py:153-173]()

### 3.3 Inference Flow

During inference, Motion-DeepLab performs these steps:

1. Add the previous frame's heatmap as an additional input channel
2. Process the input through the encoder and decoder
3. Generate panoptic segmentation for the current frame
4. Render the panoptic segmentation as a heatmap
5. Track instances by matching them with the previous frame's instances
6. Assign consistent tracking IDs across frames
7. Update the buffer with the current frame's predictions for the next iteration

A key difference from ViP-DeepLab is that Motion-DeepLab processes one frame at a time and uses its internal state to maintain temporal consistency, while ViP-DeepLab processes pairs of frames.

Sources: [video/motion_deeplab.py:112-177](), [video/motion_deeplab.py:179-194]()

## 4. Evaluation with Video Panoptic Quality

Both video panoptic segmentation models are evaluated using the Video Panoptic Quality (VPQ) metric. VPQ extends the Panoptic Quality (PQ) metric to the video domain by evaluating both segmentation quality and temporal consistency.

```mermaid
flowchart LR
    subgraph "Video Panoptic Quality (VPQ) Evaluation"
        GT["Ground Truth<br>Video Panoptic Segmentation"] --> Concat["Concatenate Frames<br>Horizontally"]
        Pred["Predicted<br>Video Panoptic Segmentation"] --> Concat
        Concat --> ComputeIoU["Compute IoU Between<br>GT and Prediction"]
        ComputeIoU --> VPQ["Calculate VPQ Metric<br>(Segmentation + Tracking Quality)"]
    end
```

The VPQ metric is calculated as follows:
1. Concatenate the sequence of ground truth frames horizontally
2. Concatenate the sequence of predicted frames horizontally
3. Compute IoU between the ground truth and predicted instances
4. Calculate the VPQ score based on true positives, false positives, and false negatives

Sources: [evaluation/video_panoptic_quality.py:41-63](), [evaluation/video_panoptic_quality.py:89-109]()

## 5. Model Configuration

Both ViP-DeepLab and Motion-DeepLab can be configured using the ExperimentOptions proto. Below is a table summarizing the key configuration options for video panoptic segmentation models:

| Configuration Option | Description | Default Value |
|----------------------|-------------|---------------|
| `backbone.name` | Backbone network architecture | "resnet50_beta" |
| `backbone.output_stride` | Output stride of the backbone | 32 |
| `decoder.feature_key` | High-level feature key | "res5" |
| `decoder.decoder_channels` | Number of channels in the decoder | 256 |
| `decoder.aspp_channels` | Number of channels in ASPP | 256 |
| `vip_deeplab.low_level` | Low-level feature configuration | (Multiple) |
| `vip_deeplab.instance` | Instance branch configuration | (Multiple) |
| `vip_deeplab.semantic_head` | Semantic head configuration | output_channels: 19 |
| `vip_deeplab.depth_head` | Depth head configuration | (Optional) |

Sources: [configs/cityscapes_dvps/vip_deeplab/resnet50_beta_os32.textproto:32-96](), [model.proto:100-236]()

## 6. Implementation Details

### 6.1 ViP-DeepLab Implementation

The ViP-DeepLab model is implemented as a TensorFlow Keras model that inherits from `tf.keras.Model`. The main implementation is in the `ViPDeepLab` class, which orchestrates the encoder, decoder, and post-processing components.

Key implementation details:
- Multi-scale inference is supported for improved accuracy
- Images can be flipped during inference and the predictions averaged for better results
- Special handling is needed for offset prediction when using flipped images

Sources: [video/vip_deeplab.py:35-269](), [model/decoder/vip_deeplab_decoder.py:31-317]()

### 6.2 Motion-DeepLab Implementation

Motion-DeepLab is also implemented as a TensorFlow Keras model. The main implementation is in the `MotionDeepLab` class.

Key implementation details:
- Uses a special technique to detect the first frame of a sequence (both frame1 and frame2 are identical)
- Resets tracking state at the beginning of a new video sequence
- Adds the previous center prediction as an additional input channel

Sources: [video/motion_deeplab.py:33-218](), [video/motion_deeplab.py:179-194]()

### 6.3 Stitching Algorithm Implementation

The stitching algorithm for ViP-DeepLab has two implementations:
1. A NumPy implementation (`stitch_video_panoptic_prediction`)
2. A TensorFlow implementation (`VideoPanopticPredictionStitcher`)

Both implementations follow the same algorithm:
1. Increase instance IDs in the next frame to avoid overlap
2. Compute IoU between instances in concatenated and next frames
3. Create a mapping between instance IDs based on IoU matching
4. Propagate instance IDs from current to next frame based on the mapping

Sources: [model/post_processor/vip_deeplab.py:29-88](), [model/post_processor/vip_deeplab.py:91-134](), [model/post_processor/vip_deeplab.py:137-330]()

## 7. Comparison of Video Panoptic Segmentation Models

Here's a summary comparison of the two video panoptic segmentation approaches:

| Feature | ViP-DeepLab | Motion-DeepLab |
|---------|-------------|----------------|
| Approach | Stitching algorithm with IoU matching | Tracking with frame-to-frame association |
| Input Processing | Processes pairs of frames | Processes one frame at a time with previous state |
| Temporal Consistency | Maintained via stitching algorithm | Maintained via tracking IDs |
| Additional Capabilities | Depth prediction | Motion prediction |
| State Maintenance | Stateless between frame pairs | Maintains state across all frames |
| Implementation Complexity | Higher (multiple decoders and heads) | Lower (similar to Panoptic-DeepLab with tracking) |

Both models effectively address the video panoptic segmentation task but use different approaches to maintain temporal consistency across frames.

Sources: [video/vip_deeplab.py:35-93](), [video/motion_deeplab.py:33-110]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [common.py](common.py)
- [data/build_dvps_data.py](data/build_dvps_data.py)
- [data/data_utils.py](data/data_utils.py)
- [data/sample_generator.py](data/sample_generator.py)
- [data/utils/create_step_panoptic_maps.py](data/utils/create_step_panoptic_maps.py)
- [g3doc/img/vip_deeplab/demo.gif](g3doc/img/vip_deeplab/demo.gif)
- [trainer/runner_utils.py](trainer/runner_utils.py)

</details>



The DeepLab2 data pipeline is responsible for processing input data for training and evaluation across all supported segmentation tasks (semantic, instance, panoptic, and video panoptic segmentation). This document describes the full flow of data through the system, from raw dataset conversion to generating properly formatted samples for model training and inference.

For information about model architectures that consume this data, see [Model Architecture](#3).

## Data Pipeline Overview

```mermaid
flowchart TD
    subgraph DataPrepStage["1. Data Preparation"]
        RawData["Raw Datasets<br>(Images & Annotations)"]
        BuildScripts["Dataset Conversion Scripts<br>(build_*_data.py)"]
        TFRecords["TFRecord Files"]
    end

    subgraph DataLoadStage["2. Data Loading"]
        InputReader["InputReader<br>(data/dataloader/input_reader.py)"]
        SegmentationDecoder["SegmentationDecoder<br>(data/data_utils.py)"]
        DecodedSamples["Decoded Samples"]
    end

    subgraph SampleGenStage["3. Sample Generation"]
        PanopticSampleGenerator["PanopticSampleGenerator<br>(data/sample_generator.py)"]
        Preprocessing["Preprocessing<br>(Resize, Crop)"]
        Augmentation["Augmentation<br>(Scale, Copy-Paste)"]
        LabelProcessing["Label Processing<br>(Semantic, Instance)"]
        ProcessedSample["Processed Sample"]
    end

    RawData --> BuildScripts
    BuildScripts --> TFRecords
    TFRecords --> InputReader
    InputReader --> SegmentationDecoder
    SegmentationDecoder --> DecodedSamples
    DecodedSamples --> PanopticSampleGenerator
    PanopticSampleGenerator --> Preprocessing
    Preprocessing --> Augmentation
    Augmentation --> LabelProcessing
    LabelProcessing --> ProcessedSample
    ProcessedSample --> ModelInput["To Model"]
```

Sources: [data/data_utils.py:15-30](). [data/sample_generator.py:16-27]().

## Dataset Preparation

DeepLab2 provides scripts to convert raw datasets into a standardized TFRecord format. Each script follows a naming pattern of `build_*_data.py` and is tailored to a specific dataset structure.

### TFRecord Format

The converted TFRecord files contain serialized `tf.train.Example` protos with the following structure:

```mermaid
classDiagram
    class TFExample {
        image/encoded: bytes
        image/filename: string
        image/format: string
        image/height: int64
        image/width: int64
        image/channels: int64
        image/segmentation/class/encoded: bytes?
        image/segmentation/class/format: string?
        video/sequence_id: string?
        video/frame_id: string?
        image/depth/encoded: bytes?
        image/depth/format: string?
        next_image/encoded: bytes?
        next_image/segmentation/class/encoded: bytes?
        prev_image/encoded: bytes?
        prev_image/segmentation/class/encoded: bytes?
    }
```

These fields are defined as constants in `common.py` with the prefix `KEY_` (e.g., `KEY_ENCODED_IMAGE`, `KEY_IMAGE_FILENAME`).

Sources: [common.py:96-122](). [data/data_utils.py:74-101]().

### Data Encoding

Dataset annotations are encoded in different formats depending on the task:

1. **Panoptic Labels**: Encoded as a single-channel raw int32 array where:
   ```
   panoptic_id = semantic_id * panoptic_label_divisor + instance_id
   ```

2. **Depth Maps**: Encoded as int32 values where:
   ```
   depth_map = depth_ground_truth * 256
   ```

Example of creating TF Examples for depth-aware video panoptic segmentation:

```python
data_utils.create_video_and_depth_tfexample(
    image_data,              # Current frame image data
    image_format,            # Image format (jpeg/png)
    filename,                # Image filename
    sequence_id,             # Video sequence ID
    image_id,                # Frame ID
    label_data,              # Panoptic label data
    label_format='raw',      # Label format
    next_image_data,         # Next frame image data
    next_label_data,         # Next frame label data
    depth_data,              # Depth data
    depth_format='raw'       # Depth format
)
```

Sources: [data/build_dvps_data.py:52-62](). [data/data_utils.py:238-292]().

## Data Loading

The data loading process in DeepLab2 begins with reading TFRecord files and decoding them into a format suitable for processing.

### Input Reader and Decoder

1. **Input Reader**: The `InputReader` class reads sharded TFRecord files and manages dataset operations like shuffling, prefetching, and batching.

2. **Segmentation Decoder**: The `SegmentationDecoder` class parses serialized `tf.train.Example` protos and extracts the relevant fields.

```mermaid
flowchart LR
    TFRecords["TFRecord Files"] --> |"tf.data.TFRecordDataset"| InputReader["InputReader"]
    InputReader --> |"parse_single_example"| SegmentationDecoder["SegmentationDecoder"]
    SegmentationDecoder --> DecodedDict["Dictionary with:
                                        - image
                                        - image_name
                                        - height
                                        - width
                                        - label
                                        - sequence (optional)
                                        - prev_image (optional)
                                        - prev_label (optional)
                                        - next_image (optional)
                                        - next_label (optional)
                                        - depth (optional)"]
```

The `SegmentationDecoder` is initialized with configuration flags that determine which components to decode:

```python
decoder = SegmentationDecoder(
    is_panoptic_dataset=True,        # Process panoptic segmentation data
    is_video_dataset=True,           # Process video sequence data
    is_depth_dataset=True,           # Process depth data
    use_two_frames=False,            # Include previous frame
    use_next_frame=True,             # Include next frame
    decode_groundtruth_label=True    # Decode ground truth labels
)
```

Sources: [data/data_utils.py:295-400](). [trainer/runner_utils.py:93-156]().

## Sample Generation

The `PanopticSampleGenerator` is the core component for processing decoded data into model-ready samples with proper preprocessing and augmentation.

### Sample Generator Workflow

```mermaid
flowchart TD
    DecodedDict["Decoded Dictionary"] --> |"call(sample_dict)"| SampleGenerator["PanopticSampleGenerator"]
    
    subgraph SampleGeneratorInternals["PanopticSampleGenerator Processing"]
        Preprocess["Image Preprocessing<br>- Resize<br>- Random Crop<br>- Scale"]
        Augment["Image Augmentation<br>- AutoAugment<br>- Panoptic Copy-Paste"]
        ProcessLabels["Label Processing<br>- Semantic Segmentation<br>- Panoptic Segmentation"]
        GenerateCenters["Instance Processing<br>- Center Heatmap<br>- Offset Regression"]
        GenerateWeights["Weight Generation<br>- Semantic Weights<br>- Center Weights<br>- Regression Weights"]
    end
    
    SampleGenerator --> Preprocess
    Preprocess --> Augment
    Augment --> ProcessLabels
    ProcessLabels --> GenerateCenters
    GenerateCenters --> GenerateWeights
    GenerateWeights --> OutputDict["Dictionary with:
                                  - image
                                  - gt_semantic
                                  - gt_panoptic
                                  - gt_instance_center
                                  - gt_instance_regression
                                  - semantic_loss_weight
                                  - center_loss_weight
                                  - regression_loss_weight
                                  - gt_frame_offset (optional)
                                  - gt_depth (optional)"]
```

Sources: [data/sample_generator.py:38-166](). [data/sample_generator.py:199-414]().

### Preprocessing and Augmentation

The sample generator applies various preprocessing and augmentation techniques:

1. **Image Resizing**: Resizes images within specified min/max dimensions
2. **Random Cropping**: Crops images to a specified size during training
3. **Random Scaling**: Applies random scale factors for scale augmentation
4. **AutoAugment**: Optional policy-based augmentation

For panoptic copy-paste augmentation (when enabled), the sample generator:
1. Resizes and crops a second image/label pair
2. Pastes thing and/or stuff instances from the second image onto the main image

Sources: [data/sample_generator.py:121-156](). [data/sample_generator.py:270-291]().

### Ground Truth Generation

The sample generator processes raw labels to create various ground truth targets:

#### Semantic and Panoptic Processing

```python
semantic_label, panoptic_label, thing_mask, crowd_region = dataset_utils.get_semantic_and_panoptic_label(
    dataset_info, label, ignore_label)
```

#### Instance Center and Offset Generation

For instance segmentation, the generator creates:
1. **Center Heatmap**: Gaussian peaks at instance centers
2. **Offset Map**: Per-pixel offsets to instance centers
3. **Frame Offsets**: For video data, offsets to centers in adjacent frames

```mermaid
flowchart TD
    PanopticLabel["Panoptic Label"] --> |"_generate_gt_center_and_offset()"| CenterMap["Instance Center Map<br>(Gaussian peaks)"]
    PanopticLabel --> OffsetMap["Instance Offset Map<br>(x,y offsets to centers)"]
    PanopticLabel --> |"If video data"| FrameOffsets["Frame Offset Map<br>(offsets to prev/next frames)"]
```

Sources: [data/sample_generator.py:297-310](). [data/sample_generator.py:593-740]().

## Output Format

The final output of the data pipeline is a dictionary with the following key components:

| Key | Description | Shape |
|-----|-------------|-------|
| `common.IMAGE` | Input image tensor | [height, width, 3] |
| `common.GT_SEMANTIC_KEY` | Semantic segmentation ground truth | [height, width] |
| `common.GT_PANOPTIC_KEY` | Panoptic segmentation ground truth | [height, width] |
| `common.GT_INSTANCE_CENTER_KEY` | Instance center heatmap | [height, width] |
| `common.GT_INSTANCE_REGRESSION_KEY` | Instance offset regression targets | [height, width, 2] |
| `common.SEMANTIC_LOSS_WEIGHT_KEY` | Weights for semantic loss | [height, width] |
| `common.CENTER_LOSS_WEIGHT_KEY` | Weights for center loss | [height, width] |
| `common.REGRESSION_LOSS_WEIGHT_KEY` | Weights for regression loss | [height, width] |
| `common.GT_DEPTH_KEY` | Depth ground truth (optional) | [height, width] |
| `common.GT_FRAME_OFFSET_KEY` | Frame offset map (optional) | [height, width, 2] |

This structured dictionary is then passed to the model for training or evaluation.

Sources: [data/sample_generator.py:288-413](). [common.py:19-62]().

## Support for Special Cases

### Video Panoptic Segmentation

For video data, the pipeline handles sequential frames with these additional components:

1. **Frame IDs and Sequence IDs**: Identifiers for frames in video sequences
2. **Previous/Next Frame Processing**: Loading adjacent frames for temporal context
3. **Frame Offsets**: Calculating instance offsets between frames

### Depth-Aware Segmentation

For depth-aware segmentation tasks, the pipeline:

1. Loads and processes depth maps
2. Normalizes depth values (stored as int32 × 256)
3. Provides depth targets to the model for joint learning

Sources: [data/build_dvps_data.py:16-62](). [data/sample_generator.py:254-257]().

## Dataset Creation Example

The following example demonstrates the conversion of a raw dataset into TFRecord format using the Depth-aware Video Panoptic Segmentation (DVPS) dataset:

```python
# Convert raw dataset to TFRecord format
for image_path in image_files:
    # Get corresponding panoptic and depth maps
    panoptic_map_path = image_path.replace('_leftImg8bit.png', '_gtFine_instanceTrainIds.png')
    depth_map_path = image_path.replace('_leftImg8bit.png', '_depth.png')
    
    # Get next frame
    next_image_path = _get_next_frame_path(image_path)
    next_panoptic_map_path = _get_next_frame_path(panoptic_map_path)
    
    # Create TF Example
    example = data_utils.create_video_and_depth_tfexample(
        image_data, image_format, image_name, 
        sequence_id=sequence_id, image_id=frame_id,
        label_data=label_data, next_image_data=next_image_data,
        next_label_data=next_label_data, depth_data=depth_data
    )
    
    # Write to TFRecord
    tfrecord_writer.write(example.SerializeToString())
```

Sources: [data/build_dvps_data.py:222-233](). [data/build_dvps_data.py:236-263]().

## Creating a Dataset for Training

To use the data pipeline for training, you'll typically:

1. Convert your raw dataset to TFRecord format using appropriate build scripts
2. Configure dataset options in your experiment config
3. Create the dataset using `runner_utils.create_dataset()`

```python
dataset = runner_utils.create_dataset(
    dataset_config=experiment_options.train_dataset_options,
    is_training=True
)
```

This will create a fully configured tf.data.Dataset that delivers batches of processed samples to your model.

Sources: [trainer/runner_utils.py:77-157]().

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [data/build_cityscapes_data.py](data/build_cityscapes_data.py)
- [data/build_dvps_data.py](data/build_dvps_data.py)
- [data/data_utils.py](data/data_utils.py)
- [data/dataloader/input_reader.py](data/dataloader/input_reader.py)
- [data/dataset.py](data/dataset.py)
- [data/utils/create_step_panoptic_maps.py](data/utils/create_step_panoptic_maps.py)
- [dataset.proto](dataset.proto)
- [export_model.py](export_model.py)
- [g3doc/img/vip_deeplab/demo.gif](g3doc/img/vip_deeplab/demo.gif)
- [g3doc/setup/cityscapes.md](g3doc/setup/cityscapes.md)
- [g3doc/setup/getting_started.md](g3doc/setup/getting_started.md)
- [g3doc/setup/kitti_step.md](g3doc/setup/kitti_step.md)
- [g3doc/setup/motchallenge_step.md](g3doc/setup/motchallenge_step.md)
- [g3doc/setup/your_own_dataset.md](g3doc/setup/your_own_dataset.md)

</details>



This document explains how to prepare datasets for use with DeepLab2. Specifically, it covers the process of converting raw dataset files into the TFRecord format required by the framework for efficient data processing during training and evaluation. For information about sample generation and data augmentation, see [Sample Generation and Augmentation](#4.2).

## Overview of Dataset Preparation

DeepLab2 requires all datasets to be converted to the TFRecord format, which allows for efficient data loading and prefetching during training. The framework provides specific conversion scripts for several standard datasets, but also supports custom dataset preparation.

### Dataset Preparation Workflow

```mermaid
flowchart TD
    A["Raw Dataset Files"] --> B["Preprocess Annotations"]
    B --> C["Convert to TFRecord Format"]
    C --> D["TFRecord Files"]
    D --> E["Dataset Loading<br>for Training/Evaluation"]
    
    subgraph "Preprocessing Steps"
        B
    end
    
    subgraph "Conversion Process"
        C
    end
    
    subgraph "DeepLab2 Training"
        E
    end
```

Sources: [README.md:62-79](), [g3doc/setup/getting_started.md:1-20]()

## Supported Datasets

DeepLab2 officially supports the following datasets:

| Dataset | Description | Task Type |
|---------|-------------|-----------|
| Cityscapes | Urban street scenes | Semantic, Instance, Panoptic Segmentation |
| KITTI-STEP | Autonomous driving scenes with tracking | Video Panoptic Segmentation |
| MOTChallenge-STEP | Multi-object tracking with segmentation | Video Panoptic Segmentation |
| COCO Panoptic | Common objects in context | Panoptic Segmentation |
| ADE20K | Scene parsing | Panoptic Segmentation |
| Cityscapes-DVPS | Depth-aware video extension of Cityscapes | Depth-aware Video Panoptic Segmentation |
| SemKITTI-DVPS | Converted from SemanticKITTI 3D points | Depth-aware Video Panoptic Segmentation |
| WOD-PVPS | Waymo Open Dataset panoramic video | Video Panoptic Segmentation |

Each dataset is configured with specific metadata in the framework, including label maps, class definitions, and conversion settings.

Sources: [data/dataset.py:16-135](), [README.md:62-79]()

## TFRecord Format and Structure

DeepLab2 uses TFRecords with `tf.train.Example` protocol buffers. Each example contains fields that store image data, segmentation annotations, and metadata.

### Common TFRecord Fields

```mermaid
classDiagram
    class "TFRecord Example" {
        "Basic Fields"
        image/encoded: bytes
        image/filename: string
        image/format: string
        image/height: int64
        image/width: int64
        image/channels: int64
        image/segmentation/class/encoded: bytes
        image/segmentation/class/format: string
        "For Video Datasets"
        video/sequence_id: string
        video/frame_id: string
        "For Depth Datasets"
        image/depth/encoded: bytes
        image/depth/format: string
    }
```

Sources: [data/data_utils.py:104-169](), [data/build_dvps_data.py:33-62](), [g3doc/setup/cityscapes.md:96-108]()

### Panoptic Label Format

Most datasets in DeepLab2 use a panoptic label format where each pixel value encodes both semantic class and instance ID:

```
panoptic_label = semantic_label * panoptic_label_divisor + instance_id
```

The `panoptic_label_divisor` is dataset-specific (typically 1000 or 256) and must be larger than the maximum number of instances in any image.

Sources: [g3doc/setup/cityscapes.md:113-121](), [data/dataset.py:175-203]()

## Dataset-Specific Preparation

### Cityscapes Dataset

To prepare the Cityscapes dataset:

1. Register and download data from the [Cityscapes website](https://www.cityscapes-dataset.com/)
2. Install cityscapesscripts: `pip install cityscapesscripts`
3. Create train ID label images: `CITYSCAPES_DATASET='.' csCreateTrainIdLabelImgs`
4. Generate panoptic ground truth: `CITYSCAPES_DATASET='.' csCreatePanopticImgs --use-train-id`
5. Convert to TFRecord:

```bash
python deeplab2/data/build_cityscapes_data.py \
  --cityscapes_root=${PATH_TO_CITYSCAPES_ROOT} \
  --output_dir=${OUTPUT_PATH} \
  --create_panoptic_data=true
```

Sources: [g3doc/setup/cityscapes.md:1-138](), [data/build_cityscapes_data.py:1-322]()

### KITTI-STEP and MOTChallenge-STEP Datasets

KITTI-STEP and MOTChallenge-STEP extend existing datasets with spatially and temporally dense annotations for video panoptic segmentation.

Preparation steps:

1. Download the base dataset (KITTI or MOTChallenge)
2. Download the corresponding STEP ground truth annotations
3. Organize the directory structure as specified in the documentation
4. Convert to TFRecord:

```bash
python deeplab2/data/build_step_data.py \
  --step_root=${STEP_ROOT} \
  --output_dir=${OUTPUT_DIR}
```

Optionally, add `--use_two_frames` to encode consecutive frame pairs for video segmentation.

Sources: [g3doc/setup/kitti_step.md:1-184](), [g3doc/setup/motchallenge_step.md:1-114]()

### Depth-aware Video Panoptic Segmentation (DVPS) Datasets

DVPS datasets include depth information along with panoptic segmentation. To prepare these datasets:

1. Organize the DVPS dataset with the expected directory structure
2. Convert to TFRecord:

```bash
python deeplab2/data/build_dvps_data.py \
  --dvps_root=${DVPS_ROOT} \
  --output_dir=${OUTPUT_DIR} \
  --panoptic_divisor=${PANOPTIC_DIVISOR}
```

Sources: [data/build_dvps_data.py:1-275]()

## Dataset Configuration System

### Dataset Descriptor System

DeepLab2 uses a `DatasetDescriptor` named tuple to maintain metadata about each dataset. This information is crucial for properly processing and interpreting the dataset during training and evaluation.

```mermaid
classDiagram
    class "DatasetDescriptor" {
        dataset_name: str
        splits_to_sizes: dict
        num_classes: int
        ignore_label: int
        panoptic_label_divisor: int
        class_has_instances_list: tuple
        is_video_dataset: bool
        colormap: str
        is_depth_dataset: bool
        ignore_depth: int
        camera_names: list
    }
    
    class "Dataset Registry" {
        MAP_NAME_TO_DATASET_INFO: dict
        MAP_NAMES: list
    }
    
    "Dataset Registry" --> "DatasetDescriptor" : contains
```

Each supported dataset has a corresponding `DatasetDescriptor` instance that stores:

- `dataset_name`: Name identifier for the dataset
- `splits_to_sizes`: Dictionary mapping dataset splits (train, val, test) to sizes
- `num_classes`: Number of semantic classes
- `ignore_label`: Label value used to mask out regions during training/evaluation
- `panoptic_label_divisor`: Value used to separate semantic and instance IDs
- `class_has_instances_list`: Classes that contain instance annotations
- `is_video_dataset`: Whether the dataset includes temporal information
- `is_depth_dataset`: Whether the dataset includes depth annotations
- `colormap`: Colormap for visualization

Sources: [data/dataset.py:174-213](), [data/dataset.py:214-326]()

### Dataset Options Configuration

The dataset options in the experiment configuration control how data is loaded and processed:

```mermaid
classDiagram
    class "DatasetOptions" {
        dataset: str
        file_pattern: list
        batch_size: int
        crop_size: list
        min_resize_value: list
        max_resize_value: list
        resize_factor: int
        augmentations: obj
        use_two_frames: bool
        decode_groundtruth_label: bool
        use_next_frame: bool
        cameras_to_use: list
    }
```

Sources: [dataset.proto:20-125]()

## Creating TFRecord Examples

DeepLab2 provides utility functions in `data_utils.py` for creating TFRecord examples:

- `create_features()`: Creates image/segmentation features dictionary
- `create_tfexample()`: Converts image/segmentation pair to TF example
- `create_video_tfexample()`: For video datasets, includes sequence and frame ID
- `create_video_and_depth_tfexample()`: For depth-aware video datasets

### TFRecord Creation Process

```mermaid
flowchart TD
    A["Image and Label Data"] --> B["create_features()"]
    B --> C["Feature Dictionary"]
    C --> D["create_tfexample()"]
    D --> E["tf.train.Example"]
    E --> F["TFRecord Writer"]
    
    G["Video Frame Data"] --> H["create_video_tfexample()"]
    H --> E
    
    I["Depth Data"] --> J["create_video_and_depth_tfexample()"]
    J --> E
```

Sources: [data/data_utils.py:104-292]()

## Data Loading Pipeline

After dataset preparation, the `InputReader` class and `SegmentationDecoder` handle loading and preprocessing data:

```mermaid
flowchart TD
    A["TFRecord Files"] --> B["InputReader"]
    B --> C["TF.data.Dataset"]
    C --> D["SegmentationDecoder"]
    D --> E["Decoded Samples"]
    E --> F["Sample Generator<br>(Preprocessing)"]
    F --> G["Model Training/Evaluation"]
    
    subgraph "Data Loading"
        B
        C
        D
    end
    
    subgraph "Preprocessing"
        F
    end
```

The `InputReader` reads TFRecord files and creates a `tf.data.Dataset`, while `SegmentationDecoder` decodes the serialized examples into a dictionary of tensors including images, labels, and metadata.

Sources: [data/data_utils.py:295-400](), [data/dataloader/input_reader.py:16-107]()

## Custom Dataset Preparation

To prepare a custom dataset for DeepLab2:

1. Organize your dataset:
   - Images in JPG or PNG format
   - Annotations that can be converted to panoptic format

2. Create a conversion script based on existing examples:
   - Use `data_utils.py` utilities to create TFRecord examples
   - Encode labels in the panoptic format: `semantic_label * label_divisor + instance_id`

3. Add your dataset information to `dataset.py`:
   - Create a new `DatasetDescriptor` with appropriate values
   - Add it to the `MAP_NAME_TO_DATASET_INFO` dictionary

4. Create a configuration file for training and evaluation

For more detailed instructions, see [Your Own Dataset](g3doc/setup/your_own_dataset.md).

Sources: [g3doc/setup/your_own_dataset.md:1-72]()

## Best Practices and Recommendations

- Use sharded TFRecord files for improved data loading performance
- Set appropriate `panoptic_label_divisor` values based on your dataset
- Properly handle ignore regions with the `ignore_label` value
- For video datasets, consider using the `--use_two_frames` option
- When converting large datasets, use parallel processing where possible

Sources: [README.md:62-79](), [g3doc/setup/getting_started.md:1-20]()

---

# Page: Sample Generation and Augmentation

# Sample Generation and Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [common.py](common.py)
- [data/build_dvps_data.py](data/build_dvps_data.py)
- [data/data_utils.py](data/data_utils.py)
- [data/sample_generator.py](data/sample_generator.py)
- [data/utils/create_step_panoptic_maps.py](data/utils/create_step_panoptic_maps.py)
- [g3doc/img/vip_deeplab/demo.gif](g3doc/img/vip_deeplab/demo.gif)
- [trainer/runner_utils.py](trainer/runner_utils.py)

</details>



This document explains the sample generation and augmentation process in DeepLab2. The sample generation stage is responsible for transforming raw input data into the format required by the model, including applying augmentations and generating ground truth targets for training. This page focuses on how samples are processed after being loaded from TFRecord files (for dataset loading details, see [Dataset Preparation](#4.1)).

## Overview

The sample generation process in DeepLab2 plays a crucial role in the data pipeline, converting raw image and label data into properly formatted training and evaluation samples with appropriate augmentations.

```mermaid
flowchart TB
    subgraph "Sample Generation Process"
        direction TB
        InputReader["InputReader<br>- Loads raw data<br>- Decodes TFRecords"]
        SegDecoder["SegmentationDecoder<br>- Decodes images and labels"]
        SampleGen["PanopticSampleGenerator<br>- Preprocessing<br>- Augmentation<br>- GT generation"]
        Dataset["tf.data.Dataset<br>- Batched samples<br>- Ready for model"]

        InputReader --> |"Raw data dict"| SegDecoder
        SegDecoder --> |"Decoded tensors"| SampleGen
        SampleGen --> |"Processed samples"| Dataset
    end

    Model["DeepLab Model"] 
    Dataset --> Model
```

Sources: [data/sample_generator.py:38-163](), [data/data_utils.py:295-400](), [trainer/runner_utils.py:77-157]()

## PanopticSampleGenerator Class

The `PanopticSampleGenerator` class is the core component responsible for generating and augmenting samples, with support for various segmentation tasks including semantic, instance, and panoptic segmentation.

### Initialization

`PanopticSampleGenerator` is initialized with various configuration options that control preprocessing, augmentation, and ground truth generation:

```mermaid
classDiagram
    class PanopticSampleGenerator {
        +__init__(dataset_info, is_training, crop_size, ...)
        +__call__(sample_dict, panoptic_copy_paste_sample_dict)
        +call(image, image_name, label, height, width, ...)
        -_generate_gt_center_and_offset(panoptic_label, ...)
        -_generate_thing_id_mask_and_class(panoptic_label, ...)
        -_generate_prev_centers_with_noise(panoptic_label, ...)
        -_get_panoptic_copy_paste(image, label, ...)
    }
```

Key initialization parameters include:
- `dataset_info`: Dataset metadata including ignore label, class information, etc.
- `is_training`: Whether in training mode (affects augmentation)
- `crop_size`: Target image dimensions
- `min/max_resize_value`: Constraints for image resizing
- `min/max_scale_factor`: Randomized scaling range
- `autoaugment_policy_name`: Optional AutoAugment policy
- `focus_small_instances`: Optional configuration to give higher weights to small instances
- `panoptic_copy_paste_options`: Optional configuration for panoptic copy-paste augmentation

Sources: [data/sample_generator.py:38-164]()

### Sample Processing Workflow

The main processing flow is handled by the `__call__` and `call` methods, which:
1. Take the input sample dictionary with raw image and label data
2. Apply preprocessing including resizing and data augmentation
3. Extract semantic and panoptic labels
4. Generate ground truth targets (center heatmaps, offset fields, etc.)
5. Return a formatted dictionary with processed inputs and targets

```mermaid
sequenceDiagram
    participant InputReader
    participant PanopticSampleGenerator
    participant Preprocessing
    
    InputReader->>PanopticSampleGenerator: sample_dict
    PanopticSampleGenerator->>Preprocessing: image, label
    Preprocessing-->>PanopticSampleGenerator: resized_image, augmented_image, processed_label
    
    Note over PanopticSampleGenerator: Generate ground truth
    PanopticSampleGenerator->>PanopticSampleGenerator: Extract semantic_label, panoptic_label
    PanopticSampleGenerator->>PanopticSampleGenerator: Generate center maps and offsets
    PanopticSampleGenerator->>PanopticSampleGenerator: Handle special cases (crowd regions, small instances)
    
    PanopticSampleGenerator-->>InputReader: processed_sample_dict
```

Sources: [data/sample_generator.py:165-414]()

## Data Augmentation Techniques

DeepLab2 supports various data augmentation techniques to improve model robustness and generalization.

### Standard Augmentations

The sample generator supports several standard augmentation techniques:

- **Random scaling**: Scales images by a random factor between `min_scale_factor` and `max_scale_factor`
- **Random cropping**: Crops images to a fixed size specified by `crop_size`
- **AutoAugment**: Applies a series of automatic augmentations based on predefined policies

The preprocessing functions are handled by the `input_preprocessing` module, which is loaded via the `preprocessing_fn` in the sample generator initialization.

Sources: [data/sample_generator.py:121-139]()

### Panoptic Copy-Paste Augmentation

A specialized augmentation technique called "panoptic copy-paste" is supported, which:

1. Takes instances from a second image
2. Pastes them onto the primary image
3. Updates labels accordingly to maintain consistency

This is controlled by the `panoptic_copy_paste_options` parameter, which includes:
- Scale factor for the source image
- Options for handling "thing" classes (objects with instances) 
- Options for handling "stuff" classes (background regions)
- Options for handling void regions

```mermaid
flowchart LR
    subgraph "Panoptic Copy-Paste Process"
        direction TB
        PrimaryImg["Primary Image<br>& Label"]
        SecondaryImg["Secondary Image<br>& Label"]
        
        Preprocess["Special Preprocessing<br>of Secondary Image"]
        PanopticCopyPaste["Panoptic Copy-Paste<br>Function"]
        
        Result["Augmented Image<br>& Label"]

        PrimaryImg --> PanopticCopyPaste
        SecondaryImg --> Preprocess --> PanopticCopyPaste
        PanopticCopyPaste --> Result
    end
```

Sources: [data/sample_generator.py:141-155](), [data/sample_generator.py:191-196](), [data/sample_generator.py:270-286]()

## Ground Truth Generation

The sample generator creates various ground truth targets needed for training different segmentation models.

### Center and Offset Maps for Instance Segmentation

For panoptic and instance segmentation, the generator produces:
- **Center heatmaps**: Gaussian peaks at the center of each instance
- **Center regression fields**: Per-pixel offset vectors pointing to instance centers

```mermaid
flowchart LR
    subgraph "Center and Offset Map Generation"
        PanopticLabel["Panoptic Label"]
        InstanceMask["Instance Masks<br>for Each Object"]
        Centers["Compute Instance<br>Centers"]
        GaussianHeatmap["Generate Gaussian<br>at Centers"]
        OffsetField["Compute Pixel<br>Offsets to Centers"]
        
        PanopticLabel --> InstanceMask --> Centers
        Centers --> GaussianHeatmap
        Centers --> OffsetField
    end
```

The generation process:
1. Extracts instance masks from the panoptic label
2. Computes the center of each instance
3. Places a Gaussian peak at each center
4. Computes offset vectors from each pixel to its instance center

Sources: [data/sample_generator.py:593-738]()

### Thing-ID Mask Generation

For methods like MaX-DeepLab, the generator creates thing-ID masks:

1. Assigns a unique ID (starting from 0) to each instance
2. Creates a mask where each pixel contains its instance's unique ID
3. Generates a class lookup array matching each thing-ID to its semantic class

```mermaid
flowchart TD
    subgraph "Thing-ID Mask Generation"
        PanopticLabel["Panoptic Label"]
        ExtractInstances["Extract Thing<br>Instances"]
        AssignIDs["Assign Unique IDs<br>0 to N-1"]
        ThingIDMask["Thing-ID Mask<br>(-1 for non-things)"]
        ThingIDClass["Thing-ID Class Array<br>(semantic class for each ID)"]
        
        PanopticLabel --> ExtractInstances
        ExtractInstances --> AssignIDs
        AssignIDs --> ThingIDMask
        AssignIDs --> ThingIDClass
    end
```

Sources: [data/sample_generator.py:417-479]()

### Video and Temporal Processing

For video panoptic segmentation, the generator handles:
- Frame-to-frame instance tracking
- Center offset computation between frames
- Temporal consistency constraints

This allows models like ViP-DeepLab and Motion-DeepLab to learn temporal correspondences between instances across frames.

Sources: [data/sample_generator.py:481-592](), [data/sample_generator.py:721-738]()

### Special Case Handling

#### Small Instance Handling

Small instances can be hard to segment, so the generator can assign higher weights to them:

1. Computes the area of each instance
2. Identifies instances below the `instance_area_threshold`
3. Assigns a higher weight (`small_instance_weight`) to pixels belonging to small instances

Sources: [data/sample_generator.py:669-673]()

#### Crowd Region Handling

Crowd regions (where individual instances are not annotated) receive special handling:

1. Identified from the panoptic label
2. Excluded from instance center and offset computation
3. Given appropriate weights for semantic segmentation

Sources: [data/sample_generator.py:298-320]()

## Integration with Data Pipeline

The sample generator is integrated into DeepLab2's data pipeline through the `create_dataset` function in `runner_utils.py`:

```mermaid
flowchart TB
    Config["Dataset Configuration<br>(config_pb2.DatasetOptions)"]
    
    subgraph "Dataset Creation"
        GetDatasetInfo["Get Dataset Info<br>from MAP_NAME_TO_DATASET_INFO"]
        CreateDecoder["Create Appropriate<br>Decoder"]
        ConfigureGenerator["Configure Sample<br>Generator Options"]
        CreateGenerator["Create PanopticSampleGenerator<br>with Options"]
        CreateReader["Create InputReader<br>with Decoder and Generator"]
        CreateDataset["Create tf.data.Dataset<br>with Batch Size"]
    end
    
    Config --> GetDatasetInfo
    GetDatasetInfo --> CreateDecoder
    Config --> ConfigureGenerator
    ConfigureGenerator --> CreateGenerator
    CreateDecoder --> CreateReader
    CreateGenerator --> CreateReader
    CreateReader --> CreateDataset
```

The dataset creation process:
1. Gets dataset information based on the dataset name
2. Creates an appropriate decoder (e.g., `SegmentationDecoder`)
3. Configures the sample generator based on dataset options
4. Creates the sample generator with the configured options
5. Creates an input reader with the decoder and generator
6. Returns a tf.data.Dataset with the specified batch size

Sources: [trainer/runner_utils.py:77-157]()

## Supported Tasks and Features

DeepLab2's sample generator supports various segmentation tasks and features:

| Task/Feature | Description | Key Components |
|--------------|-------------|----------------|
| Semantic Segmentation | Per-pixel class prediction | Semantic labels, ignore regions |
| Instance Segmentation | Identify individual objects | Center heatmaps, offset fields |
| Panoptic Segmentation | Combined semantic and instance | Panoptic labels, instance regression |
| Video Panoptic | Track instances over time | Frame-to-frame offsets, next frame prediction |
| Depth-Aware | Add depth perception | Depth maps, depth normalization |
| Multi-Camera | Support for panoramic views | Multiple camera inputs and outputs |

Sources: [data/sample_generator.py:38-59](), [common.py:169-174]()

## Usage Examples

The sample generator is typically used indirectly through the dataset creation API:

```python
# Example usage pattern
dataset = create_dataset(
    dataset_config=config_pb2.DatasetOptions(...),
    is_training=True
)

# For training
for sample_batch in dataset:
    # sample_batch contains processed inputs and ground truth
    model_outputs = model(sample_batch[common.IMAGE])
    loss = compute_loss(model_outputs, sample_batch)
```

The `PanopticSampleGenerator` can also be used directly for custom processing:

```python
# Direct usage example
generator = PanopticSampleGenerator(
    dataset_info=dataset_info,
    is_training=True,
    crop_size=[769, 769],
    min_scale_factor=0.5,
    max_scale_factor=2.0
)

processed_sample = generator(raw_sample_dict)
```

Sources: [trainer/runner_utils.py:77-157]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/loss/loss_builder.py](model/loss/loss_builder.py)
- [model/loss/loss_builder_test.py](model/loss/loss_builder_test.py)
- [trainer.proto](trainer.proto)
- [trainer/evaluator_test.py](trainer/evaluator_test.py)
- [trainer/train_lib.py](trainer/train_lib.py)
- [trainer/trainer.py](trainer/trainer.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This document provides a detailed overview of the training system in DeepLab2. It covers the core components involved in model training, including the trainer implementation, loss functions, optimization strategies, and training workflow. For information about dataset preparation and data pipeline, see [Data Pipeline](#4). For details about evaluation, see [Evaluation System](#6).

## Training System Overview

The DeepLab2 training system is built on TensorFlow and the Orbit framework, providing a flexible and efficient way to train different DeepLab model variants. The training system handles all aspects of model training, from data consumption to gradient computation, optimization, and checkpoint management.

```mermaid
flowchart TD
    subgraph "Training System Components"
        Config["ExperimentOptions<br>Configuration"]
        Dataset["Input Dataset<br>TFRecords"]
        Trainer["Trainer Class<br>Training Loop"]
        LossFunctions["DeepLabFamilyLoss<br>Loss Functions"]
        Optimizers["Optimizers<br>AdamWeightDecay, SGD, Adam"]
        CheckpointManager["Checkpoint<br>Management"]
        Model["DeepLab Model<br>Variants"]
    end

    Config --> |"Configures"| Trainer
    Config --> |"Configures"| LossFunctions
    Config --> |"Configures"| Optimizers
    Dataset --> |"Provides data"| Trainer
    Trainer --> |"Computes gradients"| Model
    Model --> |"Produces predictions"| LossFunctions
    LossFunctions --> |"Computes loss"| Trainer
    Trainer --> |"Updates weights"| Optimizers
    Optimizers --> |"Applies updates"| Model
    Trainer --> |"Saves/restores"| CheckpointManager
    CheckpointManager --> |"Preserves"| Model
```

Sources: [trainer/train_lib.py:84-225](), [trainer/trainer.py:88-268]()

## Training Configuration

The training system is configured through the `TrainerOptions` and `SolverOptions` protocol buffers, which specify parameters such as learning rates, optimization strategies, loss configurations, and checkpoint settings.

### Trainer Options

The `TrainerOptions` message defines high-level training configurations:

```mermaid
classDiagram
    class TrainerOptions {
        +int32 num_checkpoints_to_keep
        +int32 save_checkpoints_steps
        +int32 save_summaries_steps
        +int32 steps_per_loop
        +LossOptions loss_options
        +SolverOptions solver_options
    }
    class SolverOptions {
        +bool use_sync_batchnorm
        +float batchnorm_momentum
        +float batchnorm_epsilon
        +string learning_policy
        +float base_learning_rate
        +float poly_learning_power
        +float poly_end_learning_rate
        +int32 warmup_steps
        +string optimizer
        +float weight_decay
        +float adamw_weight_decay
        +bool use_gradient_clipping
        +float clip_gradient_norm
        +int32 training_number_of_steps
        +float backbone_learning_rate_multiplier
    }
    class LossOptions {
        +SingleLossOptions semantic_loss
        +SingleLossOptions center_loss
        +SingleLossOptions regression_loss
        +SingleLossOptions motion_loss
        +SingleLossOptions next_regression_loss
        +SingleLossOptions pq_style_loss
        +SingleLossOptions mask_id_cross_entropy_loss
        +SingleLossOptions instance_discrimination_loss
        +SingleLossOptions depth_loss
    }
    TrainerOptions --> SolverOptions
    TrainerOptions --> LossOptions
```

Sources: [trainer.proto:93-110](), [trainer.proto:23-59](), [trainer.proto:63-91]()

## Trainer Implementation

The core of the training system is the `Trainer` class, which inherits from `orbit.StandardTrainer` and implements the training loop. The trainer handles dataset creation, gradient computation, loss calculation, and metric tracking.

```mermaid
flowchart TD
    subgraph "Trainer Class Workflow"
        TrainLoopBegin["train_loop_begin()<br>Reset metrics"]
        TrainStep["train_step()<br>Process batches"]
        TrainStepInner["_train_step()<br>Forward/backward pass"]
        ApplyGradients["_apply_gradients_to_optimizers()<br>Update weights"]
        TrainLoopEnd["train_loop_end()<br>Return metrics"]
    end

    TrainLoopBegin --> TrainStep
    TrainStep --> TrainStepInner
    TrainStepInner --> ApplyGradients
    ApplyGradients --> TrainStep
    TrainStep --> TrainLoopEnd
```

The `Trainer` class is responsible for:
- Initializing the model, loss functions, and optimizers
- Creating and managing the training dataset
- Executing the training loop
- Computing gradients and updating model weights
- Tracking and reporting training metrics

Sources: [trainer/trainer.py:88-268]()

### Training Loop

The training loop consists of the following key steps:

1. **Initialization**: Set up the model, loss functions, optimizers, and dataset.
2. **Forward Pass**: Pass input data through the model to get predictions.
3. **Loss Computation**: Calculate loss using the `DeepLabFamilyLoss`.
4. **Backward Pass**: Compute gradients of the loss with respect to model parameters.
5. **Parameter Updates**: Apply gradients to update model weights using optimizers.
6. **Metrics**: Update training metrics.

```mermaid
sequenceDiagram
    participant Dataset
    participant Trainer
    participant Model
    participant Loss
    participant Optimizer

    Trainer->>Dataset: Get batch of data
    Dataset-->>Trainer: Return images and labels
    Trainer->>Model: Forward pass (inputs)
    Model-->>Trainer: Return predictions
    Trainer->>Loss: Compute loss (labels, predictions)
    Loss-->>Trainer: Return loss value
    Trainer->>Trainer: Compute gradients
    Trainer->>Optimizer: Apply gradients
    Optimizer->>Model: Update weights
    Trainer->>Trainer: Update metrics
```

Sources: [trainer/trainer.py:173-227]()

## Loss Functions

DeepLab2 uses a modular loss system through the `DeepLabFamilyLoss` class, which can combine multiple loss functions based on the configuration. The loss functions are tailored to the specific tasks and model architectures used in DeepLab2.

```mermaid
flowchart TD
    subgraph "DeepLabFamilyLoss Components"
        MainLoss["DeepLabFamilyLoss"]
        
        subgraph "Single-Term Losses"
            SemanticLoss["Semantic Loss<br>softmax_cross_entropy"]
            CenterLoss["Center Loss<br>mse"]
            RegressionLoss["Regression Loss<br>l1"]
            MotionLoss["Motion Loss<br>l1"]
            NextRegressionLoss["Next Regression Loss<br>l1"]
            DepthLoss["Depth Loss<br>depth_loss"]
        end
        
        subgraph "Multi-Term Losses"
            PQStyleLoss["PQ-Style Loss"]
            MaskIdLoss["Mask ID Cross Entropy Loss"]
            InstanceDiscriminationLoss["Instance Discrimination Loss"]
        end
        
        MainLoss --> SemanticLoss
        MainLoss --> CenterLoss
        MainLoss --> RegressionLoss
        MainLoss --> MotionLoss
        MainLoss --> NextRegressionLoss
        MainLoss --> DepthLoss
        MainLoss --> PQStyleLoss
        MainLoss --> MaskIdLoss
        MainLoss --> InstanceDiscriminationLoss
    end
```

The loss functions are configured through the `LossOptions` protocol buffer, which allows selecting which losses to use and their relative weights.

### Loss Types

DeepLab2 supports several loss functions:

| Loss Type | Purpose | Options |
|-----------|---------|---------|
| Semantic Loss | Pixel-wise classification | softmax_cross_entropy |
| Center Loss | Instance center prediction | mse |
| Regression Loss | Offset regression | l1 |
| Motion Loss | Frame-to-frame motion | l1 |
| Next Regression Loss | Next frame prediction | l1 |
| PQ-Style Loss | Panoptic quality optimization | - |
| Mask ID Cross Entropy Loss | Mask assignment | - |
| Instance Discrimination Loss | Instance feature learning | - |
| Depth Loss | Depth estimation | depth_loss |

Sources: [model/loss/loss_builder.py:81-262]()

## Optimizers

DeepLab2 supports various optimizers with configurable learning rate schedules. The primary optimizers available are:

1. **Adam**: Default optimizer with configurable learning rate.
2. **SGD**: With momentum (default 0.9).
3. **AdamWeightDecay**: Adam with L2 weight decay that correctly handles Adam's m and v parameters.

```mermaid
flowchart TD
    subgraph "Optimizer Creation and Configuration"
        Config["SolverOptions"]
        LRScheduler["Learning Rate Scheduler<br>(Poly, Cosine)"]
        Warmup["Warmup Scheduler<br>(Linear)"]
        OptimizerFactory["_create_optimizer()"]
        
        subgraph "Optimizers"
            Adam["Adam"]
            SGD["SGD"]
            AdamW["AdamWeightDecay"]
        end
        
        Config --> OptimizerFactory
        OptimizerFactory --> LRScheduler
        LRScheduler --> Warmup
        OptimizerFactory --> Adam
        OptimizerFactory --> SGD
        OptimizerFactory --> AdamW
    end
```

### Learning Rate Schedules

DeepLab2 supports the following learning rate schedules:

1. **Polynomial Decay**: Gradually decreases the learning rate according to a polynomial function.
2. **Cosine Decay**: Decreases the learning rate following a cosine function.
3. **Warmup**: Linearly increases the learning rate from 0 to the initial value over a specified number of steps.

Sources: [trainer/trainer.py:29-85](), [trainer/trainer_utils.py:23-57](), [trainer/trainer_utils.py:60-180]()

## Distributed Training

DeepLab2 supports distributed training across multiple GPUs or TPUs using TensorFlow's distribution strategies. The training system automatically handles data sharding, gradient aggregation, and synchronization.

```mermaid
flowchart TD
    subgraph "Distributed Training"
        Strategy["Distribution Strategy<br>(TPU, MirroredStrategy)"]
        Dataset["Distributed Dataset"]
        Trainer["Trainer"]
        ReplicaExecution["Replica Execution"]
        GradientAggregation["Gradient Aggregation"]
        
        Strategy --> Dataset
        Strategy --> Trainer
        Trainer --> ReplicaExecution
        ReplicaExecution --> GradientAggregation
        GradientAggregation --> Trainer
    end
```

The training system scales the loss by the number of replicas to ensure gradient consistency across different distribution setups.

Sources: [trainer/train_lib.py:107-108](), [trainer/trainer.py:212-216]()

## Checkpoint Management

DeepLab2 uses TensorFlow's checkpoint system to save and restore model states during training. The checkpoint manager handles:

1. Saving model weights at regular intervals
2. Restoring from previous checkpoints
3. Managing the number of checkpoints to keep
4. Loading pre-trained weights for initialization

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        CheckpointDict["Checkpoint Dictionary<br>(Model, Optimizers, Global Step)"]
        InitDict["Initialization Dictionary<br>(Pre-trained Weights)"]
        CheckpointManager["CheckpointManager"]
        ModelDir["Model Directory"]
        
        CheckpointDict --> CheckpointManager
        InitDict --> CheckpointManager
        CheckpointManager --> ModelDir
        ModelDir --> CheckpointManager
    end
```

The training system allows fine-grained control over which parts of a pre-trained model to restore, such as separately controlling whether to restore the semantic and instance segmentation heads.

Sources: [trainer/train_lib.py:157-184]()

## Training Execution

The training execution is handled by the `run_experiment` function, which sets up the distribution strategy, creates the dataset, initializes the model and trainer, and starts the training process according to the specified mode (train, train_and_eval, eval, continuous_eval).

```mermaid
flowchart TD
    subgraph "Training Execution Flow"
        Config["ExperimentOptions"]
        RunExperiment["run_experiment()"]
        Strategy["Distribution Strategy"]
        DeeplabModel["create_deeplab_model()"]
        LossLayer["DeepLabFamilyLoss"]
        TrainerObj["Trainer"]
        Controller["orbit.Controller"]
        CheckpointMgr["CheckpointManager"]
        
        Config --> RunExperiment
        RunExperiment --> Strategy
        RunExperiment --> DeeplabModel
        RunExperiment --> LossLayer
        Strategy --> TrainerObj
        DeeplabModel --> TrainerObj
        LossLayer --> TrainerObj
        TrainerObj --> Controller
        CheckpointMgr --> Controller
        Controller --> |"Execute Training"| TrainerObj
    end
```

Sources: [trainer/train_lib.py:84-225]()

## Customizing Training

To customize training in DeepLab2, you can modify the following aspects:

1. **Loss Functions**: Configure different loss combinations via `LossOptions`.
2. **Optimization Strategy**: Choose different optimizers, learning rates, and schedules via `SolverOptions`.
3. **Training Loop**: Adjust the training steps, checkpointing frequency, and other parameters via `TrainerOptions`.
4. **Model Architecture**: Select different model architectures via `ModelOptions`.

These customizations are made through the configuration protobuf, allowing for flexible training setups without code modifications.

Sources: [trainer.proto:23-110]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/layers/drop_path.py](model/layers/drop_path.py)
- [model/loss/base_loss.py](model/loss/base_loss.py)
- [model/loss/loss_builder.py](model/loss/loss_builder.py)
- [model/loss/loss_builder_test.py](model/loss/loss_builder_test.py)
- [model/loss/max_deeplab_loss.py](model/loss/max_deeplab_loss.py)
- [trainer/evaluator_test.py](trainer/evaluator_test.py)
- [trainer/train_lib.py](trainer/train_lib.py)

</details>



This page documents the loss functions used for training the various DeepLab2 models. It explains the architecture of the loss system, individual loss types, and how they are configured and combined during training. For information about the training configuration, see [Training Configuration](#5.2).

## Overview

DeepLab2 employs a flexible loss system that can handle various segmentation tasks (semantic, instance, panoptic) and model architectures. The system is designed to be configurable through protocol buffer definitions, allowing researchers to easily experiment with different loss combinations and weights.

```mermaid
flowchart TD
    subgraph LossSystem ["DeepLab2 Loss System"]
        LossConfig["ExperimentOptions<br>LossOptions"]
        LossBuilder["DeepLabFamilyLoss<br>Loss Builder"]
        
        subgraph SingleTermLosses ["Single-Term Losses"]
            SemanticLoss["Semantic Loss<br>(CrossEntropy)"]
            CenterLoss["Center Loss<br>(MSE)"]
            RegressionLoss["Regression Loss<br>(L1)"]
            MotionLoss["Motion Loss<br>(L1)"]
            NextRegressionLoss["Next Regression<br>Loss (L1)"]
            DepthLoss["Depth Loss<br>(SILog+Relative)"]
        end
        
        subgraph MultiTermLosses ["Multi-Term Losses"]
            MaXLoss["MaXDeepLabLoss"]
            PQStyleLoss["PQ-Style Loss<br>(Class + Mask Dice)"]
            MaskIDLoss["Mask ID Cross<br>Entropy Loss"]
            InstanceDiscLoss["Instance<br>Discrimination Loss"]
        end
        
        BaseLosses["Base Loss Functions<br>(TopK, Dice, etc.)"]
    end

    ModelOutputs["Model Predictions"] --> LossBuilder
    GroundTruth["Ground Truth"] --> LossBuilder
    LossConfig --> LossBuilder
    LossBuilder --> SingleTermLosses
    LossBuilder --> MultiTermLosses
    BaseLosses --> SingleTermLosses
    BaseLosses --> MultiTermLosses
    SingleTermLosses --> TotalLoss["Total Loss"]
    MultiTermLosses --> TotalLoss
    TotalLoss --> Optimizer["Optimizer"]
```

Sources: [model/loss/loss_builder.py:81-262](). [trainer/train_lib.py:134-141]()

## Loss Builder Architecture

The core of the loss system is the `DeepLabFamilyLoss` class, which dynamically builds and combines different loss components based on configuration.

### DeepLabFamilyLoss

This class handles the creation of all needed loss functions and computes the final combined loss during training:

```mermaid
classDiagram
    class DeepLabFamilyLoss {
        +__init__(loss_options, deeplab_options, num_classes, ignore_label, ignore_depth, thing_class_ids, auxiliary_output_number)
        +get_loss_names()
        +call(y_true, y_pred)
        -_single_term_loss_func_and_weight_dict
        -_multi_term_losses
        -_extra_loss_names
    }
    
    DeepLabFamilyLoss --> TopKCrossEntropyLoss: Uses for semantic loss
    DeepLabFamilyLoss --> TopKGeneralLoss: Uses for L1/MSE losses
    DeepLabFamilyLoss --> SILogPlusRelativeSquaredLoss: Uses for depth loss
    DeepLabFamilyLoss --> MaXDeepLabLoss: Uses for MaX-DeepLab models
```

The loss builder accepts configuration through `LossOptions` protocol buffer and builds the appropriate loss functions:

1. **Single-term losses**: Simple losses that directly return a loss value
2. **Multi-term losses**: Complex losses that return dictionaries of multiple loss terms

Sources: [model/loss/loss_builder.py:81-114](). [model/loss/loss_builder.py:134-141]()

## Single-Term Losses

DeepLab2 supports several single-term losses that are created based on the configuration provided:

| Loss Type | Description | Loss Function | Used For |
|-----------|-------------|---------------|----------|
| Semantic Loss | Standard cross-entropy loss for semantic segmentation | TopKCrossEntropyLoss | Semantic segmentation predictions |
| Center Loss | Mean squared error for instance center prediction | TopKGeneralLoss with MSE | Instance center heatmaps |
| Regression Loss | L1 loss for offset prediction | TopKGeneralLoss with L1 | Instance offset regression maps |
| Motion Loss | L1 loss for motion prediction | TopKGeneralLoss with L1 | Frame offset regression (Motion-DeepLab) |
| Next Regression Loss | L1 loss for next-frame regression | TopKGeneralLoss with L1 | Next-frame instance regression (ViP-DeepLab) |
| Depth Loss | Combined SILog and Relative Squared error | SILogPlusRelativeSquaredLoss | Depth prediction (ViP-DeepLab) |

Each loss is created with the `_create_loss_and_weight` function, which returns both the loss function and its corresponding weight:

```python
# Example of how losses are created
self._single_term_loss_func_and_weight_dict[common.CENTER_LOSS] = _create_loss_and_weight(
    loss_options.center_loss, 
    common.GT_INSTANCE_CENTER_KEY,
    common.PRED_CENTER_HEATMAP_KEY, 
    common.CENTER_LOSS_WEIGHT_KEY)
```

Sources: [model/loss/loss_builder.py:114-151](). [model/loss/loss_builder.py:29-78]()

## Multi-Term Losses

For more complex models like MaX-DeepLab, DeepLab2 employs multi-term losses that consist of several loss components:

### MaXDeepLabLoss

The MaX-DeepLab loss is a complex loss function that includes multiple components:

```mermaid
flowchart TD
    subgraph MaXDeepLabLoss ["MaXDeepLabLoss Class"]
        PQStyleLoss["PQ-Style Loss"] --> PQClassTerm["Class Term<br>(Focal CrossEntropy)"]
        PQStyleLoss --> PQMaskTerm["Mask Dice Term"]
        MaskIDLoss["Mask ID Cross Entropy Loss"]
        InstDiscLoss["Instance Discrimination Loss"]
        SemanticLoss["Semantic Loss<br>(Auxiliary)"]
    end
    
    Transformer["Transformer Outputs"] --> PQStyleLoss
    Masks["Predicted Masks"] --> PQStyleLoss
    Masks --> MaskIDLoss
    Features["Pixel Features"] --> InstDiscLoss
    SemanticLogits["Semantic Logits"] --> SemanticLoss
```

The components include:

1. **PQ-Style Loss**: Combines a class term and mask dice term to optimize for panoptic quality
   - Class term: Focal cross-entropy loss for class prediction
   - Mask dice term: Dice loss for mask prediction

2. **Mask ID Cross-Entropy Loss**: Cross-entropy loss for mask ID prediction

3. **Instance Discrimination Loss**: Contrastive loss for pixel embeddings to discriminate between different instances

4. **Semantic Loss**: Optional auxiliary semantic segmentation loss

Sources: [model/loss/max_deeplab_loss.py:203-749](). [model/loss/loss_builder.py:153-191]()

## Base Loss Functions

All the loss functions are built on top of a set of base loss implementations in `base_loss.py`:

### TopK Losses

The TopK losses select the top K percent of the hardest pixels (with highest loss values) to compute the loss:

```mermaid
flowchart LR
    subgraph TopKLosses ["TopK Loss Functions"]
        TopKCrossEntropy["TopKCrossEntropyLoss"]
        TopKGeneral["TopKGeneralLoss"]
        ComputeTopK["compute_average_top_k_loss()"]
    end
    
    TopKCrossEntropy --> ComputeTopK
    TopKGeneral --> ComputeTopK
    L1Loss["mean_absolute_error()"] --> TopKGeneral
    MSELoss["mean_squared_error()"] --> TopKGeneral
```

### Specialized Losses

DeepLab2 also includes specialized loss functions for specific tasks:

1. **MaskDiceLoss**: For computing IoU-based loss between predicted and ground truth masks
2. **FocalCrossEntropyLoss**: Class-balanced loss to handle class imbalance
3. **SILogPlusRelativeSquaredLoss**: Combined depth estimation loss

Sources: [model/loss/base_loss.py:24-53](). [model/loss/base_loss.py:243-375](). [model/loss/base_loss.py:664-699]()

## Loss Computation Flow

During training, losses are computed as follows:

```mermaid
sequenceDiagram
    participant Trainer as "Trainer"
    participant DeepLabModel as "DeepLab Model"
    participant LossBuilder as "DeepLabFamilyLoss"
    participant SingleTermLosses as "Single-Term Losses"
    participant MultiTermLosses as "Multi-Term Losses"
    
    Trainer->>DeepLabModel: Forward pass with inputs
    DeepLabModel->>Trainer: Return prediction dict
    Trainer->>LossBuilder: call(ground_truth_dict, prediction_dict)
    LossBuilder->>SingleTermLosses: Compute single-term losses
    SingleTermLosses->>LossBuilder: Return loss values
    LossBuilder->>MultiTermLosses: Compute multi-term losses
    MultiTermLosses->>LossBuilder: Return loss dictionaries
    LossBuilder->>LossBuilder: Combine all losses
    LossBuilder->>Trainer: Return total loss and individual losses
    Trainer->>Trainer: Apply optimizer using total loss
```

The loss computation aggregates all individual loss terms, weighted according to their configured weights, and returns both the total loss and the individual loss components for logging.

Sources: [trainer/train_lib.py:134-155](). [model/loss/loss_builder.py:201-262]()

## Loss Configuration

Loss functions are configured through the `LossOptions` protocol buffer:

```python
# Example of loss configuration in code:
semantic_loss_options = trainer_pb2.LossOptions.SingleLossOptions(
    name='softmax_cross_entropy',
    weight=1.0,
    top_k_percent=1.0)
center_loss_options = trainer_pb2.LossOptions.SingleLossOptions(
    name='mse',
    weight=100.0)
regression_loss_options = trainer_pb2.LossOptions.SingleLossOptions(
    name='l1',
    weight=10.0)
loss_options = trainer_pb2.LossOptions(
    semantic_loss=semantic_loss_options,
    center_loss=center_loss_options,
    regression_loss=regression_loss_options)
```

Each loss has configurable parameters:
- **name**: Type of loss function (e.g., 'softmax_cross_entropy', 'mse', 'l1')
- **weight**: Relative importance of this loss term
- **top_k_percent**: Percentage of pixels with highest loss values to consider

Sources: [trainer/evaluator_test.py:60-76](). [model/loss/loss_builder_test.py:33-41]()

## Model-Specific Loss Combinations

Different DeepLab2 model architectures use different combinations of loss functions:

| Model | Loss Components |
|-------|----------------|
| Panoptic-DeepLab | Semantic Loss + Center Loss + Regression Loss |
| MaX-DeepLab | PQ-Style Loss + Mask ID Cross Entropy + Instance Discrimination |
| ViP-DeepLab | Semantic Loss + Center Loss + Regression Loss + Next Regression Loss + Depth Loss |
| Motion-DeepLab | Semantic Loss + Center Loss + Regression Loss + Motion Loss |

The loss combinations are determined automatically based on the model options and loss options in the configuration.

Sources: [trainer/train_lib.py:134-141](). [model/loss/loss_builder.py:81-192]()

## Loss Integration with the Trainer

The loss system is integrated into the training loop as follows:

```mermaid
flowchart TD
    ExperimentOptions["ExperimentOptions"] --> TrainingSystem["Training System"]
    TrainingSystem --> ModelBuilder["build_deeplab_model()"]
    TrainingSystem --> LossBuilder["DeepLabFamilyLoss"]
    TrainingSystem --> Optimizer["AdamWeightDecay Optimizer"]
    
    ModelBuilder --> DeepLabModel["DeepLab Model"]
    DeepLabModel --> ForwardPass["Forward Pass"]
    ForwardPass --> ModelOutputs["Model Predictions"]
    
    ModelOutputs --> LossBuilder
    GroundTruth["Ground Truth"] --> LossBuilder
    LossBuilder --> LossValues["Loss Values"]
    
    LossValues --> Optimizer
    Optimizer --> ModelUpdate["Model Parameter Update"]
    ModelUpdate --> DeepLabModel
```

During each training iteration:
1. The model performs a forward pass to generate predictions
2. The `DeepLabFamilyLoss` instance computes losses based on predictions and ground truth
3. The optimizer updates model parameters based on the computed losses

Sources: [trainer/train_lib.py:84-159](). [trainer/train_lib.py:190-202]()

## Conclusion

The loss function system in DeepLab2 is highly flexible and extensible, allowing for experimentation with different loss combinations for various segmentation tasks. By configuring the appropriate loss functions and weights, researchers can optimize models for semantic segmentation, instance segmentation, panoptic segmentation, and depth estimation tasks.

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [g3doc/setup/getting_started.md](g3doc/setup/getting_started.md)
- [g3doc/setup/kitti_step.md](g3doc/setup/kitti_step.md)
- [g3doc/setup/motchallenge_step.md](g3doc/setup/motchallenge_step.md)
- [model/loss/loss_builder.py](model/loss/loss_builder.py)
- [model/loss/loss_builder_test.py](model/loss/loss_builder_test.py)
- [trainer.proto](trainer.proto)
- [trainer/evaluator_test.py](trainer/evaluator_test.py)
- [trainer/train_lib.py](trainer/train_lib.py)
- [trainer/trainer.py](trainer/trainer.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This document describes how to configure the training process for DeepLab2 models. It explains the various training parameters, optimization strategies, and loss configurations available in the framework. For model architecture configuration, see [Model Architecture](#3), and for dataset configuration, see [Data Pipeline](#4).

## 1. Configuration Overview

DeepLab2 uses protocol buffer-based configuration files to define training parameters. These configurations control optimizers, learning rates, loss functions, and other training behaviors. Training configuration in DeepLab2 is primarily defined in the `ExperimentOptions` protobuf under the `trainer_options` field.

```mermaid
flowchart TD
    ExperimentOptions["ExperimentOptions"]
    TrainerOptions["TrainerOptions"]
    SolverOptions["SolverOptions"]
    LossOptions["LossOptions"]
    
    ExperimentOptions --> TrainerOptions
    TrainerOptions --> SolverOptions
    TrainerOptions --> LossOptions
    
    LossOptions --> LossFunctions["LossFunctions
    - Semantic Loss
    - Center Loss
    - Regression Loss
    - Motion Loss
    - PQ-Style Loss
    - etc."]
    
    SolverOptions --> Optimizers["Optimizers
    - Adam
    - SGD
    - AdamW"]
    
    SolverOptions --> LearningRates["Learning Rate Schedules
    - Polynomial Decay
    - Cosine Decay
    - Warmup"]
```

To run training with a specific configuration:

```bash
python trainer/train.py \
    --config_file=${CONFIG_FILE} \
    --mode=train \
    --model_dir=${BASE_MODEL_DIRECTORY} \
    --num_gpus=${NUM_GPUS}
```

Sources: [README.md:108-114](), [g3doc/setup/getting_started.md:86-92]()

## 2. Trainer Options

The `TrainerOptions` message controls the overall training behavior, including checkpoint saving, summary logging, and steps per training loop.

Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_checkpoints_to_keep` | Maximum number of checkpoints to retain | 5 |
| `save_checkpoints_steps` | Frequency of saving checkpoints (steps) | 1000 |
| `save_summaries_steps` | Frequency of saving TensorBoard summaries | 1000 |
| `steps_per_loop` | Steps per orbit training loop | 1000 |

These parameters control the training workflow and checkpointing behavior. The `steps_per_loop` parameter is particularly important for the Orbit training framework that DeepLab2 uses.

Sources: [trainer.proto:93-110]()

## 3. Solver Configuration

The `SolverOptions` message defines optimization parameters including optimizer type, learning rate schedules, and regularization settings.

### 3.1 Optimizer Types

DeepLab2 supports three optimizer types:

- **Adam**: Default optimizer with adaptive learning rates
- **SGD**: Stochastic Gradient Descent with momentum (fixed at 0.9)
- **AdamW**: Adam with decoupled weight decay regularization

```python
# Example from trainer.py
if solver_config.optimizer == 'adam':
    return tf.keras.optimizers.Adam(learning_rate=lr_scheduler)
elif solver_config.optimizer == 'sgd':
    # We use momentum = 0.9, the most frequently used case.
    return tf.keras.optimizers.SGD(learning_rate=lr_scheduler, momentum=0.9)
elif solver_config.optimizer == 'adamw':
    return trainer_utils.AdamWeightDecay(
        learning_rate=lr_scheduler,
        weight_decay_rate=solver_config.adamw_weight_decay,
        # Weight decay is only applied to convolution/linear kernels/weights.
        include_in_weight_decay=[r'.*(kernel|weight):0$'],
        exclude_from_weight_decay=[r'.*$'],
        gradient_clip_norm=0.0)
```

Sources: [trainer/trainer.py:69-85]()

### 3.2 Learning Rate Schedules

DeepLab2 supports the following learning rate schedules:

1. **Polynomial Decay (`poly`)**: Learning rate follows a polynomial decay pattern
   - `base_learning_rate`: Initial learning rate
   - `poly_learning_power`: Power of the polynomial (default: 0.9)
   - `poly_end_learning_rate`: Final learning rate (default: 0.0)

2. **Cosine Decay (`cosine`)**: Learning rate follows a cosine decay pattern
   - `base_learning_rate`: Initial learning rate
   - Decays to zero by default

3. **Linear Warmup**: Optional warmup phase that can be applied to either schedule
   - `warmup_steps`: Number of steps for the linear warmup

```mermaid
graph LR
    subgraph "Learning Rate Schedules"
        direction TB
        LRConfig["Learning Rate
        Configuration"] --> Poly["Polynomial Decay
        lr = base_lr * (1 - step/max_steps)^power"]
        LRConfig --> Cosine["Cosine Decay
        lr = base_lr * cos(π * step/max_steps/2)"]
        
        Warmup["Linear Warmup
        lr = base_lr * step/warmup_steps"] --> Poly
        Warmup --> Cosine
    end
```

The most commonly used schedule in DeepLab2 is polynomial decay with a power of 0.9, which is the default.

Sources: [trainer/trainer.py:47-68](), [trainer/trainer_utils.py:23-57]()

### 3.3 Gradient Clipping and Weight Decay

DeepLab2 provides options for gradient clipping and weight decay:

- `use_gradient_clipping`: Enable/disable gradient clipping
- `clip_gradient_norm`: Maximum norm for gradient clipping
- `weight_decay`: Weight decay value for regularization
- `adamw_weight_decay`: Weight decay specific to the AdamW optimizer

The AdamW implementation in DeepLab2 properly separates weight decay from the adaptive momentum, as shown in [trainer/trainer_utils.py:60-180]().

### 3.4 Transfer Learning Options

For transfer learning scenarios, DeepLab2 supports using different learning rates for the backbone and additional layers:

- `backbone_learning_rate_multiplier`: Multiplier applied to the backbone learning rate (default: 1.0)

This is particularly useful when fine-tuning a pre-trained backbone with newly initialized task-specific layers.

Sources: [trainer.proto:54-58](), [trainer/trainer.py:118-125](), [trainer/trainer.py:141-171]()

## 4. Loss Configuration

The `LossOptions` message configures the various loss functions used during training. DeepLab2 supports multiple loss functions that can be combined depending on the model architecture and task.

### 4.1 Loss Types

Each loss is configured using a `SingleLossOptions` message with:
- `name`: The type of loss function
- `weight`: Weight multiplier for this loss term
- `top_k_percent`: Percentage of top-k pixels to use for loss calculation

Available loss functions include:

| Loss Name | Description | Use Case |
|-----------|-------------|----------|
| `softmax_cross_entropy` | Cross-entropy with softmax | Semantic segmentation |
| `mse` | Mean Squared Error | Instance center prediction |
| `l1` | L1 loss (mean absolute error) | Offset/regression prediction |
| `depth_loss` | SILog plus relative squared error | Depth estimation |

Sources: [model/loss/loss_builder.py:29-78]()

### 4.2 Task-Specific Loss Configurations

Different DeepLab architectures utilize different combinations of losses:

```mermaid
flowchart LR
    subgraph "DeepLabFamily Loss Structure"
        direction TB
        
        LossOptions["LossOptions"] --> SingleTermLosses["Single-Term Losses"]
        LossOptions --> MultiTermLosses["Multi-Term Losses"]
        
        SingleTermLosses --> SemanticLoss["semantic_loss
        (softmax_cross_entropy)"]
        SingleTermLosses --> CenterLoss["center_loss
        (mse)"]
        SingleTermLosses --> RegressionLoss["regression_loss
        (l1)"]
        SingleTermLosses --> MotionLoss["motion_loss
        (l1)"]
        SingleTermLosses --> NextRegressionLoss["next_regression_loss
        (l1)"]
        SingleTermLosses --> DepthLoss["depth_loss
        (SILog+RSE)"]
        
        MultiTermLosses --> MaXDeepLabLoss["MaXDeepLabLoss
        - PQ-Style Loss
        - Mask ID Cross Entropy
        - Instance Discrimination"]
    end
```

1. **Panoptic-DeepLab Loss Configuration**:
   - `semantic_loss`: Cross-entropy for semantic segmentation
   - `center_loss`: MSE for instance center prediction
   - `regression_loss`: L1 loss for offset regression

2. **Motion-DeepLab Loss Configuration**:
   - Adds `motion_loss` for frame offset regression
   
3. **ViP-DeepLab Loss Configuration**:
   - Adds `next_regression_loss` for next-frame regression
   - Adds `depth_loss` for depth estimation

4. **MaX-DeepLab Loss Configuration**:
   - `pq_style_loss`: Combined class term and mask Dice term
   - `mask_id_cross_entropy_loss`: For mask prediction
   - `instance_discrimination_loss`: For contrastive learning

Sources: [model/loss/loss_builder.py:81-199](), [model/loss/loss_builder.py:201-262]()

## 5. Configuring Training Execution

Beyond the configuration file, DeepLab2 provides additional parameters for controlling training execution:

### 5.1 Training Modes

DeepLab2 supports multiple training modes:

- `train`: Only train the model
- `eval`: Only evaluate the model
- `train_and_eval`: Interleaved training and evaluation
- `continuous_eval`: Continuously monitor checkpoints for evaluation

The mode is specified when running the training script:

```bash
python trainer/train.py --mode={train|eval|train_and_eval|continuous_eval} ...
```

Sources: [README.md:108-114](), [g3doc/setup/getting_started.md:69-81]()

### 5.2 Hardware Configuration

Training can be configured for different hardware setups:

- **GPU Training**:
  ```bash
  python trainer/train.py --num_gpus=${NUM_GPUS} ...
  ```

- **TPU Training**:
  ```bash
  python trainer/train.py --master=${TPU_ADDRESS} ...
  ```

Note that when using `eval` mode, `num_gpus` must be ≤ 1, as evaluation is not supported on multiple GPUs.

Sources: [README.md:108-114](), [trainer/train_lib.py:104-119]()

## 6. Example Configuration

Below is an example of a training configuration for Panoptic-DeepLab with ResNet-50 backbone:

```proto
experiment_name: "panoptic_deeplab_resnet50"
model_options {
  # Model architecture configuration here
}
trainer_options {
  save_checkpoints_steps: 1000
  save_summaries_steps: 500
  steps_per_loop: 500
  num_checkpoints_to_keep: 5
  
  loss_options {
    semantic_loss {
      name: "softmax_cross_entropy"
      weight: 1.0
    }
    center_loss {
      name: "mse"
      weight: 200.0
    }
    regression_loss {
      name: "l1"
      weight: 0.01
    }
  }
  
  solver_options {
    optimizer: "adamw"
    base_learning_rate: 0.0001
    weight_decay: 0.00004
    adamw_weight_decay: 0.01
    
    learning_policy: "poly"
    poly_learning_power: 0.9
    poly_end_learning_rate: 0.0
    
    training_number_of_steps: 60000
    warmup_steps: 1000
    
    use_gradient_clipping: true
    clip_gradient_norm: 5.0
  }
}
train_dataset_options {
  # Training dataset configuration here
}
eval_dataset_options {
  # Evaluation dataset configuration here
}
```

Sources: [trainer.proto:1-111](), [g3doc/setup/getting_started.md:36-60]()

## 7. Best Practices

Here are some best practices for training configuration in DeepLab2:

1. **Learning Rate**: Start with a base learning rate of 1e-4 for AdamW optimizer or 1e-3 for Adam optimizer.

2. **Backbone Transfer Learning**: When using a pre-trained backbone, use `backbone_learning_rate_multiplier: 0.1` to apply a lower learning rate to the backbone.

3. **Loss Weighting**: 
   - For Panoptic-DeepLab: Use higher weights for center loss (e.g., 200.0) and lower weights for regression loss (e.g., 0.01)
   - For MaX-DeepLab: Balance the PQ-style loss and semantic loss

4. **Gradient Clipping**: Enable gradient clipping with a norm of 5.0 or 10.0 to stabilize training.

5. **Learning Rate Schedule**: Polynomial decay with power 0.9 works well for most segmentation tasks.

6. **Warmup**: Use 1000-2000 warmup steps when training with a large batch size or learning rate.

Sources: [trainer/trainer.py:29-85](), [trainer/train_lib.py:129-171]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluator.proto](evaluator.proto)
- [model/builder_test.py](model/builder_test.py)
- [model/post_processor/max_deeplab.py](model/post_processor/max_deeplab.py)
- [model/post_processor/max_deeplab_test.py](model/post_processor/max_deeplab_test.py)
- [model/utils.py](model/utils.py)
- [trainer/evaluator.py](trainer/evaluator.py)
- [trainer/vis.py](trainer/vis.py)
- [utils/panoptic_instances.py](utils/panoptic_instances.py)

</details>



The Evaluation System in DeepLab2 provides mechanisms to assess the performance of trained models on various segmentation tasks including semantic, instance, panoptic, and video panoptic segmentation. It handles metric calculation, prediction post-processing, visualization, and result storage.

For training functionality, see [Training System](#5). For model architecture details, see [Model Architecture](#3).

## System Architecture

The evaluation system consists of several key components that work together to provide comprehensive model assessment:

```mermaid
graph TD
    config["EvaluatorOptions Config"] --> Evaluator["Evaluator Class"]
    
    subgraph "Evaluation System"
        Evaluator --> Metrics["Metrics"]
        Evaluator --> PostProcessors["Post-Processors"]
        Evaluator --> Visualization["Visualization"]
        
        Metrics --> IoU["Mean IoU"]
        Metrics --> PQ["PanopticQuality"]
        Metrics --> AP["Instance AP"]
        Metrics --> STQ["STQuality"]
        Metrics --> VPQ["VideoPanopticQuality"]
        Metrics --> DepthMetrics["DepthMetrics"]
        
        PostProcessors --> PDLabProcessor["PanopticDeepLab Processor"]
        PostProcessors --> MaXProcessor["MaX-DeepLab Processor"]
        PostProcessors --> ViPProcessor["ViP-DeepLab Processor"]
        
        Visualization --> SavePredictions["store_predictions()"]
        Visualization --> StoreRawPredictions["store_raw_predictions()"]
    end
    
    Model["DeepLab Model"] --> Evaluator
    Dataset["Evaluation Dataset"] --> Evaluator
    Evaluator --> Results["Evaluation Metrics"]
    Evaluator --> VisOutput["Visualization Output"]
    Evaluator --> RawPreds["Raw Predictions"]
```

Sources: [trainer/evaluator.py:45-67](). [trainer/vis.py:164-329](), [trainer/vis.py:331-448]().

## Evaluation Process

The evaluation system follows a standardized process implemented through the `Evaluator` class, which inherits from `orbit.StandardEvaluator`. Here's how the process flows:

```mermaid
flowchart TD
    Start["Start Evaluation"] --> Init["Initialize Metrics\n(eval_begin)"]
    Init --> DatasetIterator["Create Dataset Iterator"]
    DatasetIterator --> EvalLoop["Evaluation Loop"]
    
    subgraph "Per-Step Processing"
        EvalLoop --> ModelInference["Run Model Inference\n(eval_step)"]
        ModelInference --> UndoPreprocessing["Undo Preprocessing\n(utils.undo_preprocessing)"]
        UndoPreprocessing --> UpdateMetrics["Update Metrics\n(eval_reduce)"]
        UpdateMetrics --> Visualize["Visualize & Store Results\n(vis.store_predictions)"]
    end
    
    EvalLoop --> FinalizeMetrics["Compute Final Metrics\n(eval_end)"]
    FinalizeMetrics --> LogResults["Log Evaluation Results"]
    LogResults --> End["End Evaluation"]
```

Sources: [trainer/evaluator.py:127-141](), [trainer/evaluator.py:143-189](), [trainer/evaluator.py:326-410](), [trainer/evaluator.py:262-325]().

The evaluation process is implemented through four key methods:

1. `eval_begin()`: Resets metrics and creates output directories
2. `eval_step()`: Processes a batch of data through the model
3. `eval_reduce()`: Updates metrics with prediction results
4. `eval_end()`: Finalizes metrics and returns evaluation results

## Supported Tasks and Metrics

The system determines which metrics to use based on the supported tasks in the model configuration:

```mermaid
graph LR
    subgraph "Tasks"
        SemanticSeg["Semantic Segmentation"]
        PanopticSeg["Panoptic Segmentation"]
        InstanceSeg["Instance Segmentation"]
        VideoSeg["Video Panoptic Segmentation"]
        DepthVideoSeg["Depth-Aware Video Panoptic Segmentation"]
    end
    
    subgraph "Evaluation Metrics"
        IoU["MeanIoU\n(semantic accuracy)"]
        PQ["PanopticQuality\n(PQ, SQ, RQ)"]
        AP["Average Precision\n(AP_Mask)"] 
        STQ["STQuality\n(STQ, AQ, IoU)"]
        VPQ["VideoPanopticQuality\n(VPQ metrics)"]
        Depth["DepthMetrics\n(SILog, ErrorRel)"]
    end
    
    SemanticSeg --> IoU
    PanopticSeg --> PQ
    InstanceSeg --> AP
    VideoSeg --> STQ
    DepthVideoSeg --> VPQ
    DepthVideoSeg --> Depth
```

Sources: [trainer/evaluator.py:92-126](), [trainer/evaluator.py:276-324]().

### Metric Initialization

Metrics are initialized based on the supported tasks detected in the configuration:

```python
self._eval_iou_metric = tf.keras.metrics.MeanIoU(self._dataset_info.num_classes, 'IoU')

if common.TASK_PANOPTIC_SEGMENTATION in self._supported_tasks:
  self._eval_pq_metric = panoptic_quality.PanopticQuality(...)
  
if common.TASK_INSTANCE_SEGMENTATION in self._supported_tasks:
  self._eval_ap_metric = instance_ap.PanopticInstanceAveragePrecision(...)
  
if common.TASK_VIDEO_PANOPTIC_SEGMENTATION in self._supported_tasks:
  self._eval_tracking_metric = stq.STQuality(...)
  
if common.TASK_DEPTH_AWARE_VIDEO_PANOPTIC_SEGMENTATION in self._supported_tasks:
  self._eval_vpq_metric = vpq.VideoPanopticQuality(...)
  self._eval_depth_metric = depth_metrics.DepthMetrics()
```

Sources: [trainer/evaluator.py:92-126]().

## Post-Processing

The post-processing pipeline converts raw model outputs into final prediction formats:

```mermaid
flowchart TD
    ModelOutputs["Model Raw Outputs"] --> TaskType{"Task Type"}
    
    TaskType -->|"Semantic"| Semantic["Semantic Map"]
    TaskType -->|"Panoptic\n(PanopticDeepLab)"| PDLab["Center + Offset\nProcessing"]
    TaskType -->|"Panoptic\n(MaX-DeepLab)"| MaX["MaX-DeepLab\nProcessing"]
    
    PDLab --> CenterHeatmap["Process Center\nHeatmap"]
    CenterHeatmap --> Offset["Apply Center\nOffsets"]
    Offset --> InstanceMap["Generate\nInstance Map"]
    InstanceMap --> PDLabMerge["Merge with\nSemantic Map"]
    
    MaX --> PostProcType{"Post-Processing\nStrategy"}
    PostProcType -->|"pixelwise"| PixelWise["Pixel-wise\nPost-Processing"]
    PostProcType -->|"maskwise"| MaskWise["Mask-wise\nPost-Processing"]
    
    PixelWise --> GetMaskID["_get_mask_id_and_semantic_maps()"]
    MaskWise --> MaskThresh["Apply Confidence\nThresholds"]
    MaskThresh --> MaskReorder["Reorder Masks by\nConfidence Score"]
    MaskReorder --> PasteMasks["Paste Binary Masks\nSequentially"]
    PasteMasks --> GetMaskID
    
    GetMaskID --> MergeMaps["_merge_mask_id_and_semantic_maps()"]
    MergeMaps --> FilterSizes["Filter by\nArea Thresholds"]
    
    Semantic --> PanopticOutput["Final Segmentation Output"]
    PDLabMerge --> PanopticOutput
    FilterSizes --> PanopticOutput
```

Sources: [model/post_processor/max_deeplab.py:133-488](), [model/utils.py:109-146]().

### MaX-DeepLab Post-Processing

For MaX-DeepLab, the post-processing pipeline includes these key functions:

1. `_get_mask_id_and_semantic_maps`: Processes pixel-space mask logits and transformer class probabilities
2. `_merge_mask_id_and_semantic_maps`: Combines mask ID maps and semantic maps into final panoptic segmentation
3. `_filter_by_count`: Filters segments based on area thresholds

The system supports two post-processing strategies:
- `pixelwise`: Uses argmax operations on pixel and transformer class logits
- `maskwise`: Applies thresholding to create binary masks which are then pasted sequentially based on confidence

Sources: [model/post_processor/max_deeplab.py:133-488](), [evaluator.proto:42-77]().

## Visualization

The evaluation system can visualize and store various prediction outputs:

| Output Type | Function | Description |
|-------------|----------|-------------|
| Semantic prediction | `save_annotation()` | Color-coded class maps |
| Instance prediction | `create_rgb_from_instance_map()` | Color-coded instance maps |
| Panoptic prediction | `save_parsing_result()` | Combined semantic and instance |
| Center heatmap | `overlay_heatmap_on_image()` | Visualized instance centers |
| Offset prediction | `flow_to_color()` | Vector field visualization |
| Error analysis | `save_annotation()` | Maps showing prediction errors |

Sources: [trainer/vis.py:331-448]().

### Raw Prediction Storage

The system can store raw predictions in various formats for further analysis or test server submission:

```python
def store_raw_predictions(predictions, image_filename, dataset_info, save_dir, sequence,
                          raw_panoptic_format='two_channel_png',
                          convert_to_eval=True):
```

Supported formats for panoptic predictions:
- `two_channel_png`: R-channel for semantic labels, G-channel for instance IDs
- `three_channel_png`: RGB channels for semantic and instance IDs
- `two_channel_numpy_array`: NumPy array with semantic and instance channels

Sources: [trainer/vis.py:164-329]().

## Configuration

The evaluation system is configured through the `EvaluatorOptions` protocol buffer:

| Category | Key Parameters | Description |
|----------|----------------|-------------|
| **Scheduling** | `eval_steps`, `eval_interval` | Control when and how long to run evaluation |
| **Thresholds** | `center_score_threshold`, `transformer_class_confidence_threshold` | Set confidence thresholds |
| **Area Filters** | `stuff_area_limit`, `thing_area_limit` | Filter segments based on area |
| **Post-processing** | `transformer_post_processing` | Choose between "pixelwise" or "maskwise" |
| **Visualization** | `save_predictions`, `num_vis_samples` | Control visualization output |
| **Raw Predictions** | `save_raw_predictions`, `raw_panoptic_format` | Configure raw prediction storage |

Sources: [evaluator.proto:20-131]().

## Implementation Notes

The Evaluator implementation has some important characteristics to be aware of:

1. **Performance Consideration**: As noted in the code: "The evaluator is not well-optimized for inference speed. There are some redundant outputs, e.g., visualization results, evaluation loss, and so on. We still compute them in this implementation with the goal to provide more detailed information for research development. One should remove those redundant outputs for a faster inference speed."

2. **Batch Size Limitation**: The current implementation only supports a batch size of 1 during evaluation due to the need to resize predictions to the original image dimensions.

3. **TensorFlow Function Support**: The system can use TensorFlow function compilation for evaluation steps which improves performance, controlled by the `use_tf_function` configuration option.

Sources: [trainer/evaluator.py:16-23](), [trainer/evaluator.py:190-192]().

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/numpy/__init__.py](evaluation/numpy/__init__.py)
- [evaluation/numpy/segmentation_and_tracking_quality.py](evaluation/numpy/segmentation_and_tracking_quality.py)
- [evaluation/numpy/segmentation_and_tracking_quality_test.py](evaluation/numpy/segmentation_and_tracking_quality_test.py)
- [evaluation/segmentation_and_tracking_quality.py](evaluation/segmentation_and_tracking_quality.py)
- [evaluation/segmentation_and_tracking_quality_test.py](evaluation/segmentation_and_tracking_quality_test.py)
- [g3doc/projects/moat_imagenet_pretrained_checkpoints.md](g3doc/projects/moat_imagenet_pretrained_checkpoints.md)
- [trainer/evaluator.py](trainer/evaluator.py)
- [trainer/vis.py](trainer/vis.py)

</details>



This document describes the evaluation metrics implemented in DeepLab2 for measuring performance of segmentation and tracking tasks. It covers semantic segmentation metrics, panoptic segmentation metrics, instance segmentation metrics, and video panoptic segmentation metrics. For information about post-processing of outputs before evaluation, see [Post-Processing](#6.2).

## Overview of Evaluation Metrics

DeepLab2 provides multiple evaluation metrics depending on the segmentation task:

| Task | Metrics | Description |
| ---- | ------- | ----------- |
| Semantic Segmentation | Mean IoU | Intersection over Union averaged across classes |
| Panoptic Segmentation | PQ, SQ, RQ | Panoptic Quality and its components |
| Instance Segmentation | AP | COCO-style Average Precision |
| Video Panoptic Segmentation | STQ | Segmentation and Tracking Quality |
| Depth-Aware Video Panoptic Segmentation | VPQ, Depth Metrics | Video Panoptic Quality and depth accuracy metrics |

The evaluation system instantiates appropriate metrics based on the supported tasks and dataset configuration:

```mermaid
flowchart TD
    subgraph "Evaluator Initialization"
        EvaluatorClass["Evaluator Class"]
        TaskAnalysis["Determine Supported Tasks"]
        MetricInstantiation["Instantiate Relevant Metrics"]
    end
    
    subgraph "Evaluation Metrics"
        MeanIoU["_eval_iou_metric: tf.keras.metrics.MeanIoU"]
        PQ["_eval_pq_metric: PanopticQuality"]
        AP["_eval_ap_metric: PanopticInstanceAveragePrecision"]
        STQ["_eval_tracking_metric: STQuality"]
        VPQ["_eval_vpq_metric: VideoPanopticQuality"]
        DepthMetrics["_eval_depth_metric: DepthMetrics"]
    end
    
    EvaluatorClass --> TaskAnalysis
    TaskAnalysis --> MetricInstantiation
    MetricInstantiation --> MeanIoU
    MetricInstantiation --> PQ
    MetricInstantiation --> AP
    MetricInstantiation --> STQ
    MetricInstantiation --> VPQ
    MetricInstantiation --> DepthMetrics
```

Sources: [trainer/evaluator.py:93-125](), [trainer/evaluator.py:45-66]()

## Evaluation Process

The evaluation process in DeepLab2 follows these steps:

```mermaid
sequenceDiagram
    participant Evaluator
    participant Model
    participant Metrics
    
    Evaluator->>Evaluator: eval_begin() - Reset metrics
    loop For each dataset batch
        Evaluator->>Model: Run forward pass
        Model-->>Evaluator: Return predictions
        Evaluator->>Evaluator: Process outputs (undo_preprocessing)
        Evaluator->>Metrics: update_state() - Update metrics
    end
    Evaluator->>Metrics: result() - Calculate final metrics
    Evaluator->>Evaluator: eval_end() - Format results
```

Each metric follows a similar pattern with an `update_state()` method to accumulate statistics and a `result()` method to compute the final metric value.

Sources: [trainer/evaluator.py:143-149](), [trainer/evaluator.py:190-226](), [trainer/evaluator.py:262-324]()

## Semantic Segmentation: Mean IoU

Mean Intersection over Union (mIoU) is the standard metric for semantic segmentation. It measures the overlap between prediction and ground truth for each class.

For each class, IoU is calculated as:
```
IoU = TP / (TP + FP + FN)
```

Where:
- TP: True Positives (correctly predicted pixels)
- FP: False Positives (pixels incorrectly predicted as this class)
- FN: False Negatives (pixels of this class incorrectly predicted as another class)

The mean IoU is the average of the IoU values across all classes.

In DeepLab2, mIoU is computed using TensorFlow's built-in `MeanIoU` metric:

```python
self._eval_iou_metric = tf.keras.metrics.MeanIoU(
    self._dataset_info.num_classes, 'IoU')
```

During evaluation, the metric is updated with:

```python
self._eval_iou_metric.update_state(
    tf.where(
        tf.equal(inputs[common.GT_SEMANTIC_RAW], self._ignore_label), 0,
        inputs[common.GT_SEMANTIC_RAW]),
    outputs[common.PRED_SEMANTIC_KEY],
    tf.where(
        tf.equal(inputs[common.GT_SEMANTIC_RAW], self._ignore_label), 0.0,
        1.0))
```

The final metric is reported as `evaluation/iou/IoU`.

Sources: [trainer/evaluator.py:93-95](), [trainer/evaluator.py:219-226](), [trainer/evaluator.py:278-279]()

## Panoptic Segmentation: Panoptic Quality (PQ)

Panoptic Quality (PQ) evaluates panoptic segmentation, which handles both "stuff" (amorphous regions like sky) and "things" (countable objects like cars).

PQ is defined as:
```
PQ = SQ × RQ
```

Where:
- SQ (Segmentation Quality): Average IoU of matched segments
- RQ (Recognition Quality): F1 score of segment recognition (TP / (TP + 0.5×FP + 0.5×FN))

The metric first matches predicted segments to ground truth segments using an IoU threshold of 0.5.

In DeepLab2, PQ is initialized as:

```python
self._eval_pq_metric = panoptic_quality.PanopticQuality(
    self._dataset_info.num_classes,
    self._dataset_info.ignore_label,
    self._dataset_info.panoptic_label_divisor,
    offset=_PANOPTIC_METRIC_OFFSET)
```

The panoptic label format encodes both semantic class and instance ID using the `panoptic_label_divisor`:
```
panoptic_label = semantic_label * label_divisor + instance_id
```

The PQ metrics are reported as:
- `evaluation/pq/PQ`: Overall Panoptic Quality
- `evaluation/pq/SQ`: Segmentation Quality
- `evaluation/pq/RQ`: Recognition Quality
- `evaluation/pq/TP`: True Positives
- `evaluation/pq/FN`: False Negatives
- `evaluation/pq/FP`: False Positives

Sources: [trainer/evaluator.py:98-102](), [trainer/evaluator.py:282-287]()

## Instance Segmentation: Average Precision (AP)

For instance segmentation, DeepLab2 uses COCO-style Average Precision (AP), which evaluates instance mask accuracy across different IoU thresholds.

The AP metric is initialized as:

```python
self._eval_ap_metric = instance_ap.PanopticInstanceAveragePrecision(
    self._dataset_info.num_classes,
    self._dataset_info.class_has_instances_list,
    self._dataset_info.panoptic_label_divisor,
    self._dataset_info.ignore_label)
```

The AP metric requires:
- Panoptic ground truth
- Panoptic predictions
- Semantic class scores
- Instance confidence scores

The detailed metrics include:
- `AP_Mask`: Average Precision over all IoU thresholds (0.5-0.95)
- `AP_Mask_@IoU=0.5`: AP at IoU threshold 0.5
- `AP_Mask_@IoU=0.75`: AP at IoU threshold 0.75
- AP metrics for small, medium, and large objects
- AR (Average Recall) metrics for different settings

Sources: [trainer/evaluator.py:103-108](), [trainer/evaluator.py:290-303]()

## Video Panoptic Segmentation: Segmentation and Tracking Quality (STQ)

The Segmentation and Tracking Quality (STQ) metric evaluates video panoptic segmentation by measuring both segmentation accuracy and tracking consistency over time. It's particularly important for tasks where objects need to be tracked across video frames.

STQ is defined as:
```
STQ = √(AQ × IoU)
```

Where:
- AQ (Association Quality): Measures the quality of instance tracking
- IoU: Standard semantic segmentation IoU

### STQ Implementation

```mermaid
flowchart TD
    subgraph "STQuality Class Components"
        Init["__init__() - Setup tracking structures"]
        Update["update_state() - Process each frame pair"]
        Merge["merge_state() - Combine metrics across sequences"]
        Result["result() - Calculate final STQ score"]
        Reset["reset_states() - Clear accumulated data"]
    end
    
    subgraph "Data Structures"
        ConfusionMatrix["_iou_confusion_matrix_per_sequence<br>(Tracks semantic IoU)"]
        Predictions["_predictions<br>(Tracks predicted instances)"]
        GroundTruth["_ground_truth<br>(Tracks ground truth instances)"]
        Intersections["_intersections<br>(Tracks instance overlaps)"]
        SequenceLength["_sequence_length<br>(Tracks frames per sequence)"]
    end
    
    Init --> |"Creates"|Data Structures
    Update --> |"Updates"|ConfusionMatrix
    Update --> |"Updates"|Predictions
    Update --> |"Updates"|GroundTruth
    Update --> |"Updates"|Intersections
    Result --> |"Computes AQ using"|Predictions
    Result --> |"Computes AQ using"|GroundTruth
    Result --> |"Computes AQ using"|Intersections
    Result --> |"Computes IoU using"|ConfusionMatrix
    Reset --> |"Clears"|Data Structures
```

The STQ metric is initialized in the evaluator with:

```python
self._eval_tracking_metric = stq.STQuality(
    self._dataset_info.num_classes,
    self._dataset_info.class_has_instances_list,
    self._dataset_info.ignore_label,
    self._dataset_info.panoptic_label_divisor,
    offset=_PANOPTIC_METRIC_OFFSET)
```

#### Association Quality (AQ) Calculation

The association quality component measures how well instance identities are preserved across frames. For each ground truth instance tube (the same instance across multiple frames), AQ computes:

```
AQ_tube = (1/size) * Sum_pred (TPA_pred * TPA_pred/(TPA_pred + FPA_pred + FNA_pred))
```

Where:
- TPA_pred: True Positive Association (overlap between GT tube and predicted tube)
- FPA_pred: False Positive Association (predicted tube pixels not in GT tube)
- FNA_pred: False Negative Association (GT tube pixels not in predicted tube)
- size: Size of the ground truth tube

The overall AQ is the average across all ground truth tubes.

#### IoU Calculation for STQ

The IoU component measures semantic segmentation quality:

```
IoU_class = Intersection_class / Union_class
```

The final IoU is the average across all classes.

#### STQ Score Calculation

The final STQ score is the geometric mean of AQ and IoU:

```
STQ = √(AQ × IoU)
```

The STQ implementation also supports:
- Tracking across multiple sequences
- Per-sequence metrics
- Ignoring crowd regions (instance ID 0)
- Per-pixel weights for handling overlapping regions

Sources: [evaluation/segmentation_and_tracking_quality.py:63-356](), [evaluation/numpy/segmentation_and_tracking_quality.py:16-384](), [trainer/evaluator.py:110-115](), [trainer/evaluator.py:306-309]()

## Depth-Aware Video Panoptic Segmentation

For depth-aware video panoptic segmentation, DeepLab2 employs two additional metric types:

### Video Panoptic Quality (VPQ)

VPQ extends the Panoptic Quality metric to evaluate consistency across consecutive frames:

```python
self._eval_vpq_metric = vpq.VideoPanopticQuality(
    self._dataset_info.num_classes,
    self._dataset_info.ignore_label,
    self._dataset_info.panoptic_label_divisor,
    offset=_PANOPTIC_METRIC_OFFSET)
```

VPQ is reported with the same components as PQ (PQ, SQ, RQ, TP, FN, FP), but evaluates consistency between frame pairs.

### Depth Metrics

For evaluating depth estimation, DeepLab2 uses standard depth metrics:

```python
self._eval_depth_metric = depth_metrics.DepthMetrics()
```

The depth metrics include:
- `SILog`: Scale-invariant logarithmic error
- `SqErrorRel`: Squared relative error
- `AbsErrorRel`: Absolute relative error
- `DepthInlier`: Inlier ratio (% of pixels with relative error < threshold)

Sources: [trainer/evaluator.py:120-125](), [trainer/evaluator.py:312-323]()

## Evaluation Visualization

The evaluator can optionally visualize predictions and save raw prediction outputs for qualitative analysis:

```mermaid
flowchart TD
    EvalStep["eval_step()<br>Generate predictions"] --> |"Outputs"|EvalReduce
    EvalReduce["eval_reduce()<br>Post-process outputs"] --> StoreVis["store_predictions()<br>Save visualizations"]
    EvalReduce --> StoreRaw["store_raw_predictions()<br>Save raw outputs"]
    StoreVis --> |"Saves to"|VisDir["visualization directory"]
    StoreRaw --> |"Saves to"|RawDir["raw_semantic/<br>raw_panoptic/<br>raw_instance/<br>raw_depth/"]
```

The visualization process renders:
- Semantic predictions
- Panoptic predictions with instance colors
- Center heatmaps for instance segmentation
- Instance offset predictions
- Error maps showing incorrect predictions

Raw prediction outputs can be saved for submission to benchmark servers or further analysis.

Sources: [trainer/evaluator.py:357-366](), [trainer/vis.py:164-447]()

## Standalone Implementation

DeepLab2 provides a standalone NumPy implementation of the STQ metric in `evaluation/numpy/segmentation_and_tracking_quality.py`, which can be used independently without TensorFlow dependencies.

This implementation follows the same principles as the TensorFlow version but is designed to be easily ported to other frameworks or used in benchmark servers.

```python
# Example usage of NumPy STQ implementation
stq_obj = segmentation_and_tracking_quality.STQuality(
    num_classes, things_list, ignore_label, label_bit_shift, offset)
stq_obj.update_state(y_true_1, y_pred_1)
stq_obj.update_state(y_true_2, y_pred_2)
result = stq_obj.result()
```

The standalone implementation processes panoptic labels with the format:
```
panoptic_label = (semantic_label << label_bit_shift) + instance_id
```

Sources: [evaluation/numpy/segmentation_and_tracking_quality.py:16-384]()

## Using Evaluation Metrics in Custom Code

To use these metrics in custom code:

1. Initialize the appropriate metric class with dataset parameters
2. Call `update_state()` for each prediction-ground truth pair
3. Call `result()` to get the final metric values

For metrics that support sequence tracking (STQ, VPQ), provide a sequence ID when updating the state.

```python
# Example for STQ metric
stq_metric = stq.STQuality(
    num_classes=19,
    things_list=[11, 12, 13, 14, 15, 16, 17, 18],
    ignore_label=255,
    max_instances_per_category=1000,
    offset=256*256*256)

for gt, pred, seq_id in data_generator:
    stq_metric.update_state(gt, pred, sequence_id=seq_id)

results = stq_metric.result()
print(f"STQ: {results['STQ']}, AQ: {results['AQ']}, IoU: {results['IoU']}")
```

For evaluating on multiple sequences in parallel, the `merge_state()` method allows combining results from separate metric instances.

Sources: [evaluation/segmentation_and_tracking_quality.py:227-255](), [evaluation/numpy/segmentation_and_tracking_quality.py:227-255]()

---

# Page: Post-Processing

# Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluator.proto](evaluator.proto)
- [g3doc/projects/motion_deeplab.md](g3doc/projects/motion_deeplab.md)
- [g3doc/setup/installation.md](g3doc/setup/installation.md)
- [model/builder_test.py](model/builder_test.py)
- [model/post_processor/max_deeplab.py](model/post_processor/max_deeplab.py)
- [model/post_processor/max_deeplab_test.py](model/post_processor/max_deeplab_test.py)
- [model/post_processor/panoptic_deeplab.py](model/post_processor/panoptic_deeplab.py)
- [model/utils.py](model/utils.py)
- [utils/panoptic_instances.py](utils/panoptic_instances.py)

</details>



This page documents the post-processing subsystems in DeepLab2, which transform raw model outputs into final segmentation results. Post-processing is a critical step in the segmentation pipeline that handles tasks such as instance detection, segmentation refinement, and format conversion.

For information about evaluation metrics applied after post-processing, see [Evaluation Metrics](#6.1).

## Overview

Post-processing in DeepLab2 consists of model-specific algorithms that convert neural network outputs into usable segmentation maps. The system supports different post-processing approaches depending on the model architecture:

```mermaid
flowchart TB
    subgraph ModelOutputs["Raw Model Outputs"]
        SemanticProbs["Semantic Probability Maps"]
        CenterHeatmap["Center Heatmap & Offsets"]
        MaskLogits["Pixel-Space Mask Logits"]
        ClassLogits["Transformer Class Logits"]
    end

    subgraph PostProcessors["Post-Processing System"]
        PDLProcessor["PanopticDeepLabPostProcessor"]
        MaXProcessor["MaXDeepLabPostProcessor"]
    end

    subgraph ProcessingSteps["Processing Steps"]
        ThresholdFiltering["Confidence Thresholding"]
        InstanceDetection["Instance Detection & Grouping"]
        AreaFiltering["Region Area Filtering"]
        FormatConversion["Format Conversion"]
    end

    subgraph FinalOutputs["Final Outputs"]
        PanopticMap["Panoptic Segmentation Map"]
        SemanticMap["Semantic Segmentation Map"]
        InstanceMap["Instance Segmentation Map"]
    end

    ModelOutputs --> PostProcessors
    PostProcessors --> ProcessingSteps
    ProcessingSteps --> FinalOutputs

    SemanticProbs --> PDLProcessor
    CenterHeatmap --> PDLProcessor
    
    MaskLogits --> MaXProcessor
    ClassLogits --> MaXProcessor
```

Sources:
- [model/post_processor/panoptic_deeplab.py]()
- [model/post_processor/max_deeplab.py]()

## Post-Processing Variants

DeepLab2 includes two main post-processing implementations based on the model architecture:

### 1. Panoptic-DeepLab Post-Processor

This post-processor takes semantic logits, center heatmaps, and offset predictions to generate panoptic, semantic, and instance segmentation maps. It uses a bottom-up approach where pixels are assigned to instance centers.

### 2. MaX-DeepLab Post-Processor

This post-processor handles pixel-space mask logits and transformer class logits to generate panoptic segmentation. It supports two processing modes: pixelwise and maskwise, offering different strategies for mask assignment.

Sources:
- [model/post_processor/panoptic_deeplab.py:411-467]()
- [model/post_processor/max_deeplab.py:601-752]()

## Detailed Post-Processing Workflows

### Panoptic-DeepLab Post-Processing

```mermaid
flowchart TD
    Input["Input:
    - Semantic Logits
    - Center Heatmap
    - Center Offsets"]

    subgraph SemanticProcessing["Semantic Processing"]
        SemPred["_get_semantic_predictions
        (Argmax on semantic logits)"]
    end

    subgraph InstanceProcessing["Instance Processing"]
        GetCenters["_get_instance_centers_from_heatmap
        1. Threshold heatmap
        2. Apply NMS
        3. Keep top-K centers"]
        FindClosest["_find_closest_center_per_pixel
        (Assign pixels to closest center)"]
        InstanceSeg["Generate instance segmentation
        (Filter with thing segmentation)"]
    end

    subgraph Merging["Semantic-Instance Merging"]
        MergeMaps["_merge_semantic_and_instance_maps
        1. Get instance class via majority vote
        2. Track instance counts
        3. Apply area thresholds
        4. Encode as panoptic format"]
    end

    Output["Output:
    - Panoptic Map
    - Semantic Map
    - Instance Map
    - Center Map
    - Instance Score Map"]

    Input --> SemanticProcessing
    Input --> InstanceProcessing
    GetCenters --> FindClosest
    FindClosest --> InstanceSeg
    SemanticProcessing --> Merging
    InstanceSeg --> Merging
    Merging --> Output
```

The workflow involves:
1. Extracting semantic classes via argmax on semantic logits
2. Detecting instance centers by thresholding the center heatmap and applying NMS
3. Assigning pixels to instance centers based on predicted offsets
4. Merging semantic and instance predictions to create the final panoptic segmentation

Sources:
- [model/post_processor/panoptic_deeplab.py:29-40]()
- [model/post_processor/panoptic_deeplab.py:42-87]()
- [model/post_processor/panoptic_deeplab.py:90-121]()
- [model/post_processor/panoptic_deeplab.py:123-187]()
- [model/post_processor/panoptic_deeplab.py:190-268]()
- [model/post_processor/panoptic_deeplab.py:272-382]()

### MaX-DeepLab Post-Processing

```mermaid
flowchart TD
    Input["Input:
    - Pixel-Space Mask Logits
    - Transformer Class Logits"]

    subgraph ClassProcessing["Class Processing"]
        ClassPred["Get transformer class predictions
        1. Find class with highest probability
        2. Apply confidence threshold"]
    end

    subgraph MaskProcessing["Mask Processing"]
        direction LR
        PixelWise["Pixelwise:
        1. Argmax on mask logits
        2. Filter with pixel confidence"]
        
        MaskWise["Maskwise:
        1. Apply threshold to get binary masks
        2. Reorder by confidence
        3. Paste masks sequentially"]
    end

    subgraph Merging["Final Processing"]
        MergeMaps["_merge_mask_id_and_semantic_maps
        1. Apply area thresholds
        2. Merge with label divisor encoding"]
    end

    Output["Output:
    - Panoptic Map
    - Mask ID Map
    - Semantic Map
    - Instance Score Map
    - Semantic Score Map"]

    Input --> ClassProcessing
    Input --> MaskProcessing
    ClassProcessing --> Merging
    MaskProcessing --> Merging
    Merging --> Output
```

The workflow involves:
1. Determining class predictions for each mask slot and filtering by confidence
2. Processing masks through either:
   - Pixelwise: Simple argmax operations on mask logits
   - Maskwise: Thresholding and sequential pasting of binary masks by confidence
3. Filtering regions based on area thresholds
4. Merging mask ID and semantic maps into panoptic format

Sources:
- [model/post_processor/max_deeplab.py:31-85]()
- [model/post_processor/max_deeplab.py:88-130]()
- [model/post_processor/max_deeplab.py:133-488]()
- [model/post_processor/max_deeplab.py:522-598]()
- [model/post_processor/max_deeplab.py:601-752]()

## Key Operations

### 1. Non-Maximum Suppression (NMS)

For Panoptic-DeepLab, NMS identifies instance centers by suppressing non-maximal values in the center heatmap:

```python
# Pool to find maximum values in neighborhood
pooled_center_heatmap = tf.keras.backend.pool2d(
    tf.expand_dims(padded_map, 0),
    pool_size=(nms_kernel_size, nms_kernel_size),
    strides=(1, 1),
    padding='valid',
    pool_mode='max')

# Keep only points where original equals pooled (local maxima)
center_heatmap = tf.where(
    tf.equal(pooled_center_heatmap, center_heatmap), center_heatmap, 0.0)
```

Sources:
- [model/post_processor/panoptic_deeplab.py:63-77]()

### 2. Pixel-to-Center Assignment

Assigns pixels to their closest instance center using the predicted offset vectors:

```python
# Calculate the position each pixel points to after offset
center_per_pixel = tf.cast(coord, tf.float32) + center_offsets

# Find the closest center for each pixel
distances = tf.norm(centers - center_per_pixel, axis=-1)
instance_center_index = tf.reshape(tf.argmin(distances, axis=0), [height, width])
```

Sources:
- [model/post_processor/panoptic_deeplab.py:90-121]()

### 3. Area Filtering

Filters small instance regions based on area thresholds:

```python
# Example from MaX-DeepLab for filtering based on area
if stuff_area_limit > 0:
  # Filter stuff_semantic_maps by stuff_area_limit
  stuff_semantic_maps, _ = _filter_by_count(stuff_semantic_maps, stuff_area_limit)
if thing_area_limit > 0:
  # Filter thing_mask_id_map and thing_semantic_map by thing_area_limit
  thing_mask_id_maps_plus_one, mask_id_count_filter_mask = _filter_by_count(
      thing_mask_id_maps_plus_one, thing_area_limit)
```

Sources:
- [model/post_processor/max_deeplab.py:491-519]()
- [model/post_processor/max_deeplab.py:578-586]()

### 4. Semantic-Instance Merging

For Panoptic-DeepLab, merging combines semantic and instance predictions:

```python
# For each instance, determine its semantic class by majority vote
semantic_bin_counts = tf.math.bincount(
    tf.boolean_mask(semantic_prediction, thing_mask))
semantic_majority = tf.cast(
    tf.math.argmax(semantic_bin_counts), tf.int32)

# Encode as panoptic format: semantic_id * label_divisor + instance_id
panoptic_prediction = tf.where(
    thing_mask,
    tf.ones_like(panoptic_prediction) * semantic_majority * label_divisor
    + new_instance_id,
    panoptic_prediction)
```

Sources:
- [model/post_processor/panoptic_deeplab.py:344-349]()
- [model/post_processor/panoptic_deeplab.py:357-361]()

## Configuration Options

Post-processing behavior is controlled by various parameters defined in the `EvaluatorOptions` protocol buffer:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `center_score_threshold` | Threshold for instance center heatmap | 0.1 |
| `nms_kernel` | Kernel size for non-maximum suppression | 3 |
| `keep_k_centers` | Number of top centers to keep (-1 = all) | 400 |
| `stuff_area_limit` | Minimum area for stuff regions | 0 |
| `thing_area_limit` | Minimum area for thing regions | 0 |
| `transformer_class_confidence_threshold` | Threshold for transformer class confidence | 0.7 |
| `pixel_confidence_threshold` | Threshold for per-pixel mask confidence | 0.4 |
| `transformer_post_processing` | Type of post-processing for transformer models ('pixelwise' or 'maskwise') | 'pixelwise' |
| `merge_semantic_and_instance_with_tf_op` | Use TensorFlow operation for merging | true |

For maskwise post-processing, additional options control behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `transformer_class_confidence_threshold_thing` | Confidence threshold for thing classes | 0.7 |
| `transformer_class_confidence_threshold_stuff` | Confidence threshold for stuff classes | 0.7 |
| `overlapping_threshold` | Threshold for overlapping ratio among binary masks | 0.5 |
| `reorder_class_weight` | Weight of class term when ranking mask slots | 1.0 |
| `reorder_mask_weight` | Weight of mask term when ranking mask slots | 0.0 |

Sources:
- [evaluator.proto:20-131]()

## Integration with the Evaluation System

The post-processing components are implemented as TensorFlow Keras layers and integrated into the evaluation pipeline:

```mermaid
flowchart TB
    subgraph EvalPipeline["Evaluation Pipeline"]
        EvalInputReader["Evaluation InputReader"]
        ModelInference["Model Inference"]
        PostProcessor["Post-Processor Classes:
        - PostProcessor (Panoptic-DeepLab)
        - SemanticOnlyPostProcessor
        - MaXDeepLabPostProcessor"]
        Metrics["Metric Computation"]
        Visualization["Visualization & Storage"]
    end

    subgraph PostProcessingSteps["Post-Processing Functions"]
        PanopticDeepLab["_get_panoptic_predictions
        (PanopticDeepLab)"]
        
        MaXDeepLab["_get_panoptic_predictions
        (MaXDeepLab)"]
    end

    subgraph ConfigSystem["Configuration"]
        ExperimentOptions["ExperimentOptions"]
        EvaluatorOptions["EvaluatorOptions"]
    end

    subgraph Outputs["Post-Processed Outputs"]
        PanopticMap["PRED_PANOPTIC_KEY"]
        SemanticMap["PRED_SEMANTIC_KEY"]
        InstanceMap["PRED_INSTANCE_KEY"]
        InstanceCenterMap["PRED_INSTANCE_CENTER_KEY"]
        InstanceScoreMap["PRED_INSTANCE_SCORES_KEY"]
    end

    ExperimentOptions --> EvaluatorOptions
    EvaluatorOptions --> PostProcessor
    ModelInference --> PostProcessor
    PostProcessor --> PostProcessingSteps
    PostProcessor --> Outputs
    Outputs --> Metrics
    Outputs --> Visualization
```

The `PostProcessor` classes call the appropriate processing functions and return a dictionary of results that are used for evaluation and visualization.

Sources:
- [model/post_processor/panoptic_deeplab.py:385-408]()
- [model/post_processor/panoptic_deeplab.py:411-467]()
- [model/post_processor/max_deeplab.py:601-752]()

## Handling Special Cases

### Pixelwise vs. Maskwise Processing in MaX-DeepLab

MaX-DeepLab supports two post-processing approaches:

1. **Pixelwise Processing**:
   - Uses simple argmax operations on mask logits and class logits
   - Straightforward but may result in fragmented instances

2. **Maskwise Processing**:
   - Creates binary masks by thresholding
   - Reorders masks by confidence
   - Pastes masks sequentially from high to low confidence
   - Can handle overlapping instances better

Sources:
- [model/post_processor/max_deeplab.py:270-329]()
- [model/post_processor/max_deeplab.py:332-445]()

### Efficiency Considerations

For efficient merging in Panoptic-DeepLab, a custom TensorFlow operation is provided:

```python
if merge_semantic_and_instance_with_tf_op:
  # Use custom TensorFlow operation (CUDA kernel)
  from deeplab2.tensorflow_ops.python.ops import merge_semantic_and_instance_maps_op as merge_ops
  panoptic_prediction = merge_ops.merge_semantic_and_instance_maps(
      semantic_prediction, instance_maps, thing_class_ids, label_divisor,
      stuff_area_limit, void_label)
else:
  # Use Python implementation (slower)
  panoptic_prediction = _merge_semantic_and_instance_maps(
      semantic_prediction, instance_maps, thing_class_ids, label_divisor,
      stuff_area_limit, void_label)
```

Sources:
- [model/post_processor/panoptic_deeplab.py:256-266]()
- [g3doc/setup/installation.md:148-153]()

## Output Format

The post-processed outputs are organized in a dictionary with standardized keys:

| Key | Description |
|-----|-------------|
| `common.PRED_SEMANTIC_KEY` | Semantic segmentation map (class per pixel) |
| `common.PRED_INSTANCE_KEY` | Instance segmentation map (instance ID per pixel) |
| `common.PRED_PANOPTIC_KEY` | Panoptic segmentation map (semantic_id * label_divisor + instance_id) |
| `common.PRED_INSTANCE_CENTER_KEY` | Processed center heatmap |
| `common.PRED_INSTANCE_SCORES_KEY` | Instance confidence scores |

Sources:
- [model/post_processor/panoptic_deeplab.py:457-466]()
- [model/utils.py:27-44]()

This standardized format ensures that different post-processing approaches can be used interchangeably in the evaluation pipeline.

---

# Page: Test Server Evaluation

# Test Server Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cityscapes/panoptic_deeplab/mobilenet_v3_large_os32.textproto](configs/cityscapes/panoptic_deeplab/mobilenet_v3_large_os32.textproto)
- [configs/cityscapes/panoptic_deeplab/mobilenet_v3_small_os32.textproto](configs/cityscapes/panoptic_deeplab/mobilenet_v3_small_os32.textproto)
- [g3doc/setup/cityscapes_test_server_evaluation.md](g3doc/setup/cityscapes_test_server_evaluation.md)
- [g3doc/setup/coco_test_server_evaluation.md](g3doc/setup/coco_test_server_evaluation.md)
- [trainer/evaluator.py](trainer/evaluator.py)
- [trainer/vis.py](trainer/vis.py)
- [utils/panoptic_cityscapes_categories.json](utils/panoptic_cityscapes_categories.json)

</details>



This page provides a comprehensive guide to preparing DeepLab2 model predictions for submission to test servers. It covers the necessary steps to convert model outputs into the required formats for official benchmark evaluation on datasets like Cityscapes and COCO.

For information about model evaluation metrics used internally, see [Evaluation Metrics](#6.1). For details on how outputs are post-processed, see [Post-Processing](#6.2).

## Overview of Test Server Submission Process

Test server evaluation involves generating model predictions on test data and converting them to dataset-specific formats required by evaluation servers. DeepLab2 provides utilities to streamline this process.

```mermaid
flowchart TD
    subgraph "Test Server Evaluation Process"
        A["Configure Model<br>for Raw Prediction Output"] --> B["Run Inference<br>on Test Data"]
        B --> C["Convert Predictions<br>to Required Format"]
        C --> D["Create Submission Files"]
        D --> E["Submit to Test Server"]
    end
```

Sources: [g3doc/setup/cityscapes_test_server_evaluation.md:1-26](), [g3doc/setup/coco_test_server_evaluation.md:1-22]()

## Configuring the Model for Test Server Evaluation

To generate predictions suitable for test server submission, you need to configure your model properly using the `ExperimentOptions` proto. Set the following options in your textproto config file:

```
eval_dataset_options.decode_groundtruth_label = false
evaluator_options.save_predictions = true
evaluator_options.save_raw_predictions = true
evaluator_options.convert_raw_to_eval_ids = true
```

The `convert_raw_to_eval_ids` option is particularly important as it converts the model's internal training IDs to the evaluation IDs expected by test servers.

Run the model in evaluation mode with:

```bash
python deeplab2/trainer/train.py \
  --config_file=PATH_TO_CONFIG_FILE \
  --mode=eval
```

This will save raw predictions in the following locations:

- Semantic segmentation: `${BASE_MODEL_DIRECTORY}/vis/raw_semantic/*.png`
- Instance segmentation: `${BASE_MODEL_DIRECTORY}/vis/raw_instance/*`
- Panoptic segmentation: `${BASE_MODEL_DIRECTORY}/vis/raw_panoptic/*.png`

Sources: [trainer/evaluator.py:145-161](), [g3doc/setup/cityscapes_test_server_evaluation.md:27-48](), [g3doc/setup/coco_test_server_evaluation.md:23-37]()

## Prediction Format Conversion

DeepLab2 initially saves raw predictions in a compact internal format that must be converted to dataset-specific formats for test server submission.

```mermaid
flowchart LR
    subgraph "Prediction Format Conversion"
        A["Raw Predictions<br>(DeepLab2 Internal Format)"] --> B["Format Conversion<br>Utilities"]
        B --> C["Dataset-Specific<br>Submission Format"]
    end

    subgraph "Internal Formats"
        D["Two-Channel PNG<br>(Semantic + Instance)"]
        E["Three-Channel PNG<br>(Semantic + Instance High/Low)"]
        F["Two-Channel NumPy Array"]
    end

    subgraph "Test Server Formats"
        G["Cityscapes Format"]
        H["COCO Panoptic Format"]
    end

    A --- D
    A --- E
    A --- F
    C --- G
    C --- H
```

Sources: [trainer/vis.py:164-314]()

### Panoptic Segmentation Format

The raw panoptic predictions are saved in one of the following formats based on the `raw_panoptic_format` setting:

1. **Two-channel PNG** (default): R-channel stores semantic labels, G-channel stores instance IDs
2. **Three-channel PNG**: R-channel for semantic labels, G-channel for instance ID // 256, B-channel for instance ID % 256
3. **Two-channel NumPy array**: More flexible format without PNG channel size constraints

The conversion utilities transform these formats into the COCO panoptic format required by test servers.

Sources: [trainer/vis.py:186-211]()

## Dataset-Specific Submission Workflows

### Cityscapes Dataset Submission

```mermaid
flowchart TD
    subgraph "Cityscapes Submission Workflow"
        A["Save Raw Predictions"] --> B["Create Images JSON"]
        B --> C["Convert to COCO Format"]
        C --> D1["Run Local Evaluation<br>(Validation Set)"]
        C --> D2["Prepare ZIP Submission<br>(Test Set)"]
    end

    subgraph "Code Components"
        E["store_raw_predictions()<br>trainer/vis.py"]
        F["create_images_json_for_cityscapes.py"]
        G["2channels2panoptic_coco_format.py"]
        H["evalPanopticSemanticLabeling.py<br>(Cityscapes Scripts)"]
    end

    A --- E
    B --- F
    C --- G
    D1 --- H
```

Sources: [g3doc/setup/cityscapes_test_server_evaluation.md:1-120]()

#### Step-by-Step Cityscapes Submission Process

1. **Save raw predictions** as described in the configuration section above

2. **Create images JSON file**:
   ```bash
   python deeplab2/utils/create_images_json_for_cityscapes.py \
     --image_dir=${DATA_ROOT}/leftImg8bit/${IMAGES_SPLIT} \
     --output_json_path=${PATH_TO_SAVE}/${IMAGES_SPLIT}_images.json \
     --only_basename \
     --include_image_type_suffix=false
   ```

3. **Convert predictions to COCO format**:
   ```bash
   python panopticapi/converters/2channels2panoptic_coco_format.py \
     --source_folder=${BASE_MODEL_DIRECTORY}/vis/raw_panoptic \
     --images_json_file=${PATH_TO_SAVE}/${IMAGES_SPLIT}_images.json \
     --categories_json_file=deeplab2/utils/panoptic_cityscapes_categories.json \
     --segmentations_folder=${PATH_TO_SAVE}/panoptic_cocoformat \
     --predictions_json_file=${PATH_TO_SAVE}/panoptic_cocoformat.json
   ```

4. **For validation set**: Run local evaluation scripts
   ```bash
   python cityscapesscripts/evaluation/evalPanopticSemanticLabeling.py \
       --prediction-json-file=${PATH_TO_SAVE}/panoptic_cocoformat.json \
       --prediction-folder=${PATH_TO_SAVE}/panoptic_cocoformat \
       --gt-json-file=${DATA_ROOT}/gtFine/cityscapes_panoptic_val.json \
       --gt-folder=${DATA_ROOT}/gtFine/cityscapes_panoptic_val
   ```

5. **For test set**: Create submission ZIP file
   ```bash
   zip -r cityscapes_test_submission_panoptic.zip ${PATH_TO_SAVE}/panoptic_cocoformat ${PATH_TO_SAVE}/panoptic_cocoformat.json
   ```

Sources: [g3doc/setup/cityscapes_test_server_evaluation.md:49-120]()

### COCO Dataset Submission

```mermaid
flowchart TD
    subgraph "COCO Submission Workflow"
        A["Save Raw Predictions"] --> B["Convert to COCO Format"]
        B --> C1["Run Local Evaluation<br>(Validation Set)"]
        B --> C2["Prepare ZIP Submission<br>(Test-Dev Set)"]
    end

    subgraph "Code Components"
        D["store_raw_predictions()<br>trainer/vis.py"]
        E["2channels2panoptic_coco_format.py"]
        F["evaluation.py<br>(COCO PanopticAPI)"]
    end

    A --- D
    B --- E
    C1 --- F
```

Sources: [g3doc/setup/coco_test_server_evaluation.md:1-77]()

#### Step-by-Step COCO Submission Process

1. **Save raw predictions** as described in the configuration section above

2. **Convert predictions to COCO format**:
   ```bash
   python panopticapi/converters/2channels2panoptic_coco_format.py \
     --source_folder=${BASE_MODEL_DIRECTORY}/vis/raw_panoptic \
     --images_json_file=${DATA_ROOT}/annotations/IMG_JSON \
     --categories_json_file=panopticapi/panoptic_coco_categories.json \
     --segmentations_folder=${PATH_TO_SAVE}/panoptic_cocoformat \
     --predictions_json_file=${PATH_TO_SAVE}/panoptic_cocoformat.json
   ```
   Where `IMG_JSON` is `panoptic_val2017.json` for validation set or `image_info_test-dev2017.json` for test-dev set.

3. **For validation set**: Run local evaluation
   ```bash
   python panopticapi/evaluation.py \
       --pred_json_file=${PATH_TO_SAVE}/panoptic_cocoformat.json \
       --pred_folder=${PATH_TO_SAVE}/panoptic_cocoformat \
       --gt_json_file=${DATA_ROOT}/annotations/panoptic_val2017.json \
       --gt_folder=${DATA_ROOT}/annotations/panoptic_val2017
   ```

4. **For test-dev set**: Create submission ZIP file
   ```bash
   zip -r coco_test_submission_panoptic.zip ${PATH_TO_SAVE}/panoptic_cocoformat ${PATH_TO_SAVE}/panoptic_cocoformat.json
   ```

Sources: [g3doc/setup/coco_test_server_evaluation.md:38-77]()

## Key Code Components

The test server evaluation process involves several key components in the DeepLab2 codebase:

```mermaid
flowchart TD
    subgraph "Test Server Evaluation Code Components"
        A["Evaluator<br>trainer/evaluator.py"] --> B["store_raw_predictions()<br>trainer/vis.py"]
        B --> C["Dataset-Specific<br>Conversion Scripts"]
        
        subgraph "Evaluator Functionality"
            A1["eval_step()"]
            A2["eval_reduce()"]
            A3["save_raw_predictions"]
        end
        
        subgraph "Conversion Utilities"
            B1["store_raw_predictions()"]
            B2["_convert_train_id_to_eval_id()"]
            B3["store_raw_instance_predictions_cityscapes()"]
        end
        
        A --- A1
        A --- A2
        A --- A3
        B --- B1
        B --- B2
        B --- B3
    end
```

Sources: [trainer/evaluator.py:16-410](), [trainer/vis.py:16-125]()

### Evaluator Class

The `Evaluator` class in [trainer/evaluator.py]() is responsible for running model inference and saving predictions. Key methods include:

- `eval_step()`: Performs one step of evaluation, generating model predictions
- `eval_reduce()`: Processes evaluation results and optionally saves predictions
- `eval_end()`: Computes final evaluation metrics

The evaluator can be configured to save raw predictions suitable for test server submission using appropriate `evaluator_options` settings in the config file.

Sources: [trainer/evaluator.py:45-164](), [trainer/evaluator.py:326-352]()

### Visualization and Storage Utilities

The `vis.py` module contains functions for storing raw predictions:

- `store_raw_predictions()`: Saves predictions in formats suitable for test servers
- `_convert_train_id_to_eval_id()`: Converts from training class IDs to evaluation IDs
- `store_raw_instance_predictions_cityscapes()`: Special handling for Cityscapes instance segmentation

These functions handle the conversion between internal prediction formats and formats required by test servers.

Sources: [trainer/vis.py:56-89](), [trainer/vis.py:164-328]()

## Common Issues and Solutions

When preparing test server submissions, watch out for these common issues:

1. **ID Conversion**: Make sure `convert_raw_to_eval_ids=true` is set in your config to properly convert training IDs to evaluation IDs.

2. **Format Limitations**: The default two-channel PNG format has limitations:
   - Semantic IDs must be < 256
   - Instance IDs must be < 256
   
   If your dataset exceeds these limits, use `raw_panoptic_format='two_channel_numpy_array'` or `'three_channel_png'`.

3. **Cityscapes-specific Issues**: For Cityscapes, ensure your raw predictions correctly map to Cityscapes evaluation IDs. The mapping is defined in [trainer/vis.py:49-51]().

4. **COCO-specific Issues**: Ensure you're using the correct `IMG_JSON` file - `panoptic_val2017.json` for validation or `image_info_test-dev2017.json` for test-dev.

Sources: [trainer/vis.py:273-312](), [g3doc/setup/cityscapes_test_server_evaluation.md:27-48](), [g3doc/setup/coco_test_server_evaluation.md:23-37]()

---

# Page: Model Deployment

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/dataloader/input_reader.py](data/dataloader/input_reader.py)
- [data/dataset.py](data/dataset.py)
- [dataset.proto](dataset.proto)
- [export_model.py](export_model.py)
- [g3doc/setup/getting_started.md](g3doc/setup/getting_started.md)
- [g3doc/setup/kitti_step.md](g3doc/setup/kitti_step.md)
- [g3doc/setup/motchallenge_step.md](g3doc/setup/motchallenge_step.md)

</details>



This page explains how to export and deploy trained DeepLab2 models for inference in production environments or demonstrations. It covers the model export process, deployment options, and usage examples. For information about training models, see [Training System](#5) and for evaluating models, see [Evaluation System](#6).

## Export Process Overview

DeepLab2 provides a streamlined process to convert trained model checkpoints into deployable TensorFlow SavedModel format. This conversion makes models ready for inference in various environments without requiring the full training framework.

```mermaid
flowchart TD
    subgraph "Export Process"
        checkpoint["Trained Model Checkpoint"]
        config["Experiment Configuration"]
        exportScript["export_model.py Script"]
        savedModel["Exported SavedModel"]
        
        checkpoint --> exportScript
        config --> exportScript
        exportScript --> savedModel
    end
    
    subgraph "Deployment Options"
        savedModel --> cpuDeployment["CPU Deployment"]
        savedModel --> gpuDeployment["GPU Deployment"]
        savedModel --> tfServing["TensorFlow Serving"]
        savedModel --> customApp["Custom Application"]
        savedModel --> colabDemo["Colab Demos"]
    end
```

Sources: [export_model.py:1-158](), [README.md:91-99]()

## Exporting Models

DeepLab2 models can be exported using the `export_model.py` script, which converts a trained checkpoint into a deployable TensorFlow SavedModel.

### Export Script Options

The export script accepts the following command-line arguments:

| Argument | Description | Required |
|----------|-------------|----------|
| `--experiment_option_path` | Path to the experiment option text proto file | Yes |
| `--checkpoint_path` | Path to the saved checkpoint to export | Yes |
| `--output_path` | Output directory for the exported SavedModel | Yes |
| `--merge_with_tf_op` | Whether to use custom TF op for merging semantic and instance predictions (default: False) | No |

### Export Command Example

```bash
python export_model.py \
  --experiment_option_path=configs/cityscapes/panoptic_deeplab/resnet50_os32_merge_with_pure_tf_func.textproto \
  --checkpoint_path=/path/to/model/checkpoint \
  --output_path=/path/to/export/model
```

**Note:** If you set `--merge_with_tf_op=True`, the exported model will require specifically compiled TensorFlow to run, but may reproduce the numbers reported in the paper more accurately.

Sources: [export_model.py:32-54](), [README.md:91-99]()

## Exported Model Architecture

The exported model is encapsulated in a `DeepLabModule` class that manages the complete inference pipeline, including preprocessing and prediction.

```mermaid
classDiagram
    class DeepLabModule {
        -_model: DeepLabModel
        -_preprocess_fn: Function
        -_input_depth: int
        -_is_motion_deeplab: bool
        -_is_vip_deeplab: bool
        +__init__(config, ckpt_path, use_tf_op)
        +get_input_spec()
        +__call__(input_tensor)
    }
    
    note for DeepLabModule "Encapsulates end-to-end\nDeepLab inference"
    
    class TFModule {
        <<tensorflow.Module>>
    }
    
    TFModule <|-- DeepLabModule
```

### Input Specifications

The exported model accepts a single uint8 input tensor with shape `[height, width, channels]`. The number of channels depends on the model architecture:
- Standard models: 3 channels (RGB)
- Motion-DeepLab/ViP-DeepLab: 6 channels (two concatenated RGB frames)

### Output Format

The model outputs a dictionary containing prediction results that vary based on the model architecture:
- Semantic segmentation: Semantic logits and predictions
- Panoptic segmentation: Semantic and instance predictions, merged panoptic segmentation
- ViP-DeepLab: Additional depth predictions

All outputs are automatically upsampled to match the input image resolution.

Sources: [export_model.py:57-137]()

## Deployment Options

DeepLab2 exported models can be deployed in various environments:

### CPU Deployment

CPU deployment is the most accessible option and is used by the provided Colab demos. This is suitable for demonstration purposes or when GPU resources are not available.

```python
# Example of loading and using an exported model in CPU mode
import tensorflow as tf

# Load the model
model = tf.saved_model.load('/path/to/exported/model')

# Prepare input image (height, width, 3) for standard models
input_tensor = tf.convert_to_tensor(image_np)

# Run inference
results = model(input_tensor)

# Access results
panoptic_prediction = results['panoptic_prediction']
```

### GPU Deployment

For higher throughput and lower latency, models can be deployed on GPU servers:

```python
# Same code as CPU deployment, but run on a machine with GPU and TensorFlow GPU support
```

### TensorFlow Serving

For production environments, TensorFlow Serving provides a scalable solution:

```bash
# Start TensorFlow Serving with the exported model
docker run -p 8501:8501 \
  --mount type=bind,source=/path/to/exported/model,target=/models/deeplab \
  -e MODEL_NAME=deeplab \
  tensorflow/serving
```

Sources: [README.md:91-99](), [export_model.py:106-137]()

## Demo Notebooks

DeepLab2 provides several Colab notebooks for demonstrating exported models:

1. **kMaX-DeepLab for COCO**: [DeepLab_COCO_Demo.ipynb](https://colab.research.google.com/github/google-research/deeplab2/blob/main/DeepLab_COCO_Demo.ipynb)

2. **Panoptic-DeepLab for Cityscapes**: [DeepLab_Cityscsapes_Demo.ipynb](https://colab.research.google.com/github/google-research/deeplab2/blob/main/DeepLab_Cityscsapes_Demo.ipynb)

3. **ViP-DeepLab for Cityscapes-DVPS**: [ViP_DeepLab_Demo.ipynb](https://colab.research.google.com/github/google-research/deeplab2/blob/main/ViP_DeepLab_Demo.ipynb)

These demos use exported models in CPU mode to facilitate running in Colab environments.

Sources: [README.md:91-99]()

## Model Export Implementation

The following diagram illustrates the key components involved in the model export process and how they interact:

```mermaid
flowchart TD
    subgraph "Export Process Components"
        config_pb["config_pb2.ExperimentOptions"]
        deeplab_model["DeepLab Model"]
        module["DeepLabModule"]
        signatures["Function Signatures"]
        
        config_pb --> |"configure"|module
        module --> |"contains"|deeplab_model
        module --> |"generates"|signatures
    end
    
    subgraph "Preprocessing Functions"
        preprocess["input_preprocessing.preprocess_image_and_label"]
        module --> |"uses"|preprocess
    end
    
    subgraph "Output Processing"
        undo_preprocess["utils.undo_preprocessing"]
        module --> |"uses"|undo_preprocess
    end
    
    checkpoint["Checkpoint"] --> |"restore weights"|deeplab_model
    signatures --> |"export"|savedModel["tf.saved_model.save"]
```

### DeepLabModule Implementation

The core of the export process is the `DeepLabModule` class, which:

1. Takes the experiment configuration and checkpoint path
2. Builds the DeepLab model according to the configuration
3. Restores weights from the checkpoint
4. Provides preprocessing and inference methods
5. Generates TensorFlow function signatures for SavedModel export

The module handles image preprocessing, model inference, and post-processing to ensure that exported models provide ready-to-use predictions.

Sources: [export_model.py:57-137](), [export_model.py:140-153]()

## Deploying to Different Platforms

### Model Input Requirements

When deploying the exported model, ensure your input matches the model's expected format:

1. Correct image dimensions (adjustable height and width)
2. Correct number of channels:
   - 3 channels for standard models
   - 6 channels for motion/video models (concatenated frames)
3. uint8 data type (standard image format)

### Performance Considerations

- **CPU vs. GPU**: Models can run on both CPU and GPU, with significant performance differences
- **Model Size**: Larger backbone networks (ResNet101 vs. ResNet50) provide better accuracy at the cost of inference speed
- **Image Resolution**: Higher resolution inputs increase computation time but may improve prediction quality

Sources: [export_model.py:101-104](), [README.md:99]()

## Troubleshooting

### Common Issues

1. **Merge with TF Op**: If you used `--merge_with_tf_op=True` during export, the model requires a specific TensorFlow build
   
2. **Memory Issues**: Large models with high-resolution inputs may exceed memory limits
   - Solution: Reduce batch size or input resolution

3. **Input Format Mismatch**: Ensure input tensor has correct shape and type
   - Solution: Check model input specifications with `model.get_input_spec()`

4. **Missing Dependencies**: Exported models might depend on specific TensorFlow operations
   - Solution: Use compatible TensorFlow version (2.6 or newer recommended)

Sources: [export_model.py:48-54](), [README.md:37-38]()