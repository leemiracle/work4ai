<!-- source: DeepWiki mcp.deepwiki.com · repo YuanGongND/ast · page 8 Using Pre-trained Models · fetched 2026-12-09 -->

# Using Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/audioset/download_models.sh](egs/audioset/download_models.sh)
- [egs/audioset/ensemble.py](egs/audioset/ensemble.py)
- [src/demo.py](src/demo.py)
- [src/models/ast_models.py](src/models/ast_models.py)

</details>



This document provides a comprehensive guide on utilizing pre-trained Audio Spectrogram Transformer (AST) models for both inference and fine-tuning on custom datasets. AST models trained on large datasets like AudioSet and ImageNet can be leveraged to achieve strong performance on downstream audio classification tasks, especially when working with limited data.

For information about training AST models from scratch, see [Training and Evaluation](#4).

## Table of Contents
- [Available Pre-trained Models](#available-pre-trained-models)
- [Loading Pre-trained Models](#loading-pre-trained-models)
- [Using Pre-trained Models for Inference](#using-pre-trained-models-for-inference)
- [Fine-tuning on Custom Datasets](#fine-tuning-on-custom-datasets)
- [Model Ensembling](#model-ensembling)
- [Attention Visualization](#attention-visualization)

## Available Pre-trained Models

The AST repository provides several pre-trained models with different configurations and performance metrics:

| Model | Stride Configuration | Weight Averaging | Performance | Download Link |
|-------|---------------------|------------------|-------------|---------------|
| AudioSet | fstride=10, tstride=10 | Yes | 0.459 mAP | audioset_10_10_0.4593.pth |
| AudioSet | fstride=10, tstride=10 | No (Model 1) | 0.450 mAP | audioset_10_10_0.4495.pth |
| AudioSet | fstride=10, tstride=10 | No (Model 2) | 0.448 mAP | audioset_10_10_0.4483.pth |
| AudioSet | fstride=10, tstride=10 | No (Model 3) | 0.448 mAP | audioset_10_10_0.4475.pth |
| AudioSet | fstride=12, tstride=12 | No | 0.447 mAP | audioset_12_12_0.4467.pth |
| AudioSet | fstride=14, tstride=14 | No | 0.443 mAP | audioset_14_14_0.4431.pth |
| AudioSet | fstride=16, tstride=16 | No | 0.442 mAP | audioset_16_16_0.4422.pth |
| SpeechCommands V2 | fstride=10, tstride=10 | No | 98.12% accuracy | speechcommands_10_10_0.9812.pth |

These models can be downloaded automatically when initializing the AST model with appropriate parameters, or manually using the provided download script.

### Diagram: Pre-trained Model Architecture

```mermaid
flowchart TD
    subgraph "Pre-trained AST Model"
        A["Input Audio Spectrogram"] --> B["Patch Embedding Layer"]
        B --> C["Transformer Encoder"]
        C --> D["Classification Head"]
        D --> E["Output Predictions"]
    end
    
    subgraph "Pre-training Sources"
        F["ImageNet Pretrained Weights"] -.-> |"imagenet_pretrain=True"| B
        G["AudioSet Pretrained Weights"] -.-> |"audioset_pretrain=True"| B
    end
    
    subgraph "Initialization Parameters"
        H["model_size: tiny224/small224/base224/base384"] -.-> B
        I["fstride: Frequency stride for patches"] -.-> B
        J["tstride: Time stride for patches"] -.-> B
    end
```

Sources: [README.md:174-186](), [src/models/ast_models.py:35-46]()

## Loading Pre-trained Models

The AST model is designed to easily load pre-trained weights. You can initialize an AST model with pre-trained weights using the `imagenet_pretrain` and `audioset_pretrain` parameters:

```python
import torch
from models import ASTModel

# Set environment variable to specify where to download/store pre-trained models
import os
os.environ['TORCH_HOME'] = '../pretrained_models'

# Initialize AST model with ImageNet pre-trained weights
ast_model = ASTModel(
    label_dim=527,               # Number of output classes
    input_tdim=100,              # Time dimension of input spectrograms
    input_fdim=128,              # Frequency dimension of input spectrograms
    imagenet_pretrain=True,      # Use ImageNet pre-trained weights
    audioset_pretrain=False,     # Don't use AudioSet pre-trained weights
    model_size='base384'         # Model size (tiny224/small224/base224/base384)
)

# Initialize AST model with both ImageNet and AudioSet pre-trained weights
ast_model_audioset = ASTModel(
    label_dim=527,
    input_tdim=100,
    input_fdim=128,
    imagenet_pretrain=True,      # ImageNet pre-training is required for AudioSet pre-training
    audioset_pretrain=True,      # Use AudioSet pre-trained weights (automatically downloads)
    model_size='base384'         # Only 'base384' supported with audioset_pretrain=True
)
```

### Diagram: AST Model Initialization Process

```mermaid
flowchart TD
    A["ASTModel Constructor"] --> B{"audioset_pretrain?"}
    
    B -->|"No"| C{"imagenet_pretrain?"}
    C -->|"Yes"| D["Load ImageNet Pretrained Weights"]
    C -->|"No"| E["Random Initialization"]
    
    D --> F["Adjust Patch Embedding for Audio"]
    E --> F
    
    B -->|"Yes"| G{"imagenet_pretrain?"}
    G -->|"Yes"| H["Load AudioSet & ImageNet Pretrained Weights"]
    G -->|"No"| I["Error: AudioSet pretraining requires ImageNet pretraining"]
    
    H --> J["Adjust Patch Embedding for Audio"]
    
    F --> K["Return Initialized Model"]
    J --> K
```

Sources: [src/models/ast_models.py:47-154]()

## Using Pre-trained Models for Inference

Once you have loaded a pre-trained model, you can use it for inference on audio spectrograms. Here's how to perform inference with a pre-trained AST model:

```python
import torch
from models import ASTModel
import os

# Set environment variable for pre-trained models
os.environ['TORCH_HOME'] = '../pretrained_models'

# Parameters
input_tdim = 100  # Number of time frames in input spectrogram
label_dim = 527   # Number of classes (527 for AudioSet)

# Create a test input: a batch of 10 spectrograms, each with 100 time frames and 128 frequency bins
# Note: In practice, this would be the spectrograms extracted from your audio files
test_input = torch.rand([10, input_tdim, 128])

# Create an AST model with AudioSet pre-trained weights
ast_model = ASTModel(
    label_dim=label_dim,
    input_tdim=input_tdim,
    imagenet_pretrain=True,
    audioset_pretrain=True
)

# Run inference
with torch.no_grad():
    test_output = ast_model(test_input)

# test_output contains raw logits, apply sigmoid for multi-label classification
predictions = torch.sigmoid(test_output)
```

**Important**: The input spectrogram should be normalized with dataset mean and standard deviation. For AudioSet, you can use:
```python
input_spec = (input_spec + 4.26) / (4.57 * 2)
```

### Diagram: Inference Pipeline

```mermaid
flowchart LR
    A["Audio File"] --> B["Extract Spectrogram\nfreq_bins=128"]
    B --> C["Normalize Spectrogram\nmean=-4.26, std=4.57"]
    C --> D["AST Model\nwith Pre-trained Weights"]
    D --> E["Raw Logits"]
    E --> F["Apply Sigmoid for\nMulti-label Classification"]
    F --> G["Final Predictions"]
```

Sources: [README.md:77-123](), [src/demo.py:1-23]()

## Fine-tuning on Custom Datasets

To fine-tune a pre-trained AST model on your custom dataset, you need to follow these steps:

1. **Prepare your dataset**: Create a JSON file with your dataset structure
2. **Configure the fine-tuning parameters**: Modify run.sh script with appropriate parameters
3. **Run the fine-tuning process**: Execute the training script

### 1. Dataset Preparation

Create a JSON file for your dataset following the format used in ESC-50 and SpeechCommands examples. You can refer to `ast/egs/esc50/prep_esc50.py` and `ast/egs/speechcommands/prep_sc.py` for examples.

### 2. Fine-tuning Configuration

Modify the `run.sh` script with appropriate parameters for your dataset:

```bash
# Dataset-specific parameters
dataset=your_dataset
dataset_mean=-4.27   # Use dataset mean or AudioSet default if unknown
dataset_std=4.57     # Use dataset std or AudioSet default if unknown
target_length=1024   # Number of frames in audio spectrogram
num_mel_bins=128     # Number of mel frequency bins
classes=50           # Number of classes in your dataset

# Model parameters
model_size=base384
fstride=10
tstride=10
imagenet_pretrain=True
audioset_pretrain=True  # Use AudioSet pre-trained model for better performance

# Training parameters
batch_size=12
lr=1e-5              # Use smaller learning rate than CNN models
epochs=25            # May need fewer epochs than training from scratch
mixup=0.5            # Mixup augmentation rate
```

### 3. Run Fine-tuning

Execute the modified run.sh script to start fine-tuning:

```bash
cd ast/egs/your_dataset
./run.sh
```

### Diagram: Fine-tuning Process Flow

```mermaid
flowchart TD
    A["Pre-trained AST Model"] --> B["Initialize with\nImageNet + AudioSet Weights"]
    B --> C["Freeze/Modify Base Layers\n(Optional)"]
    C --> D["Replace Classification Head\nwith New Head for Target Classes"]
    
    E["Custom Dataset"] --> F["Create JSON Dataset Files"]
    F --> G["Dataset with\nSpectrogram Transformation"]
    
    D --> H["Fine-tuning Process"]
    G --> H
    
    H --> I["Learning Rate Scheduler\n(Smaller LR than CNN)"]
    H --> J["Data Augmentation\n(SpecAugment, Mixup)"]
    
    I --> K["Fine-tuned Model\nfor Target Task"]
    J --> K
```

Sources: [README.md:195-211]()

## Model Ensembling

The AST repository provides functionality to ensemble multiple pre-trained models for improved performance. The ensemble approach can achieve up to 0.485 mAP on AudioSet (compared to 0.459 mAP for a single model).

### Types of Ensembles

1. **Ensemble-S**: Ensemble of 3 models trained with the same configuration (fstride=10, tstride=10) but different random seeds, achieving 0.475 mAP.
2. **Ensemble-M**: Ensemble of 6 models with different stride configurations (3 with stride 10, plus models with stride 12, 14, and 16), achieving 0.485 mAP.

### Implementing Ensembling

To use model ensembling:

1. Download the pre-trained models using the provided script:
```bash
cd ast/egs/audioset
./download_models.sh
```

2. Modify the `ensemble.py` script to point to your evaluation data and model paths:
```python
eval_data_path = '/path/to/your/eval_data.json'
mdl_list = [
    '/path/to/audioset_10_10_0.4495.pth',
    '/path/to/audioset_10_10_0.4483.pth',
    '/path/to/audioset_10_10_0.4475.pth'
]
```

3. Run the ensemble script:
```bash
python ensemble.py
```

### Diagram: Model Ensembling Architecture

```mermaid
flowchart TD
    A["Input Audio\nSpectrogram"] --> B["Model 1\nfstride=10, tstride=10"]
    A --> C["Model 2\nfstride=10, tstride=10"]
    A --> D["Model 3\nfstride=10, tstride=10"]
    A --> E["Model 4\nfstride=12, tstride=12"]
    A --> F["Model 5\nfstride=14, tstride=14"]
    A --> G["Model 6\nfstride=16, tstride=16"]
    
    B --> H["Prediction 1"]
    C --> I["Prediction 2"]
    D --> J["Prediction 3"]
    E --> K["Prediction 4"]
    F --> L["Prediction 5"]
    G --> M["Prediction 6"]
    
    H --> N["Average Predictions"]
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
    
    N --> O["Final Ensemble\nPrediction"]
```

Sources: [README.md:171-172](), [egs/audioset/ensemble.py:1-114](), [egs/audioset/download_models.sh:1-19]()

## Attention Visualization

The AST repository provides a Google Colab script for visualizing the attention patterns of pre-trained AST models. This can help in understanding what audio patterns the model is focusing on when making predictions.

To use the attention visualization:

1. Access the Google Colab notebook at: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/YuanGongND/ast/blob/master/colab/AST_Inference_Demo.ipynb)

2. Upload your audio file

3. The notebook will:
   - Convert the audio to a spectrogram
   - Run inference with the pre-trained AST model
   - Visualize the attention weights overlaid on the spectrogram
   - Show the top predicted classes

### Diagram: Attention Visualization Process

```mermaid
flowchart LR
    A["Input Audio File"] --> B["Convert to 16kHz\nMono Channel"]
    B --> C["Extract Mel Spectrogram"]
    C --> D["Pre-trained AST Model"]
    
    D --> E["Class Predictions"]
    D --> F["Attention Weights\nFrom Transformer Layers"]
    
    C --> G["Overlay Attention\non Spectrogram"]
    F --> G
    
    G --> H["Attention Heatmap\nVisualization"]
    E --> I["Top Class\nPredictions"]
```

Sources: [README.md:19-40]()

## Practical Considerations

When using pre-trained AST models, keep these important points in mind:

1. **Audio Sampling Rate**: All pre-trained models use 16kHz audio. Convert your audio to 16kHz before using pre-trained models.

2. **Input Normalization**: Normalize your input spectrograms to match the training distribution:
   - AudioSet: mean=-4.27, std=4.57
   - ESC-50: mean=-6.63, std=5.36
   - SpeechCommands: mean=-6.85, std=5.57

3. **Learning Rate**: When fine-tuning, use a smaller learning rate (10x smaller) than what you would use for CNN models.

4. **Model Size**: Only the 'base384' model size supports AudioSet pre-training.

5. **Input Dimensions**: Ensure your input spectrogram has the correct dimensions:
   - Frequency bins: 128 (standard)
   - Time frames: variable (specify with input_tdim parameter)

Sources: [README.md:192-193](), [src/models/ast_models.py:47-54]()