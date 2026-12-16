<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/scenic · page 5 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/baselines/pondernet/pondernet_trainer.py](scenic/projects/baselines/pondernet/pondernet_trainer.py)
- [scenic/projects/baselines/universal_transformer/trainer.py](scenic/projects/baselines/universal_transformer/trainer.py)
- [scenic/projects/owl_vit/trainer.py](scenic/projects/owl_vit/trainer.py)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)
- [scenic/train_lib/classification_trainer.py](scenic/train_lib/classification_trainer.py)
- [scenic/train_lib/tests/test_train_utils.py](scenic/train_lib/tests/test_train_utils.py)
- [scenic/train_lib/train_utils.py](scenic/train_lib/train_utils.py)
- [scenic/train_lib/transfer/linear_probe_utils.py](scenic/train_lib/transfer/linear_probe_utils.py)
- [scenic/train_lib/transfer/transfer_trainer.py](scenic/train_lib/transfer/transfer_trainer.py)

</details>



This document provides a practical guide for beginning your journey with Scenic, a JAX library for computer vision research. Scenic focuses on attention-based models for tasks including classification, segmentation, and detection across multiple modalities (images, video, audio, and multimodal combinations).

This guide will help you install Scenic, run your first model, and understand the basic workflows. For information about the core architecture, see [Core Architecture](#2).

## System Overview

```mermaid
flowchart TD
    A["Scenic Library"] --> B["Configuration & Setup"]
    A --> C["Models"]
    A --> D["Datasets"]
    A --> E["Training"]
    
    B --> B1["app.run Main Entrypoint"]
    B --> B2["Configuration Files"]
    
    C --> C1["Base Models"]
    C --> C2["Project-Specific Models"]
    
    D --> D1["Dataset Loading"]
    D --> D2["Preprocessing Pipeline"]
    
    E --> E1["Training Loop"]
    E --> E2["Evaluation"]
    E --> E3["Checkpointing"]
    
    C1 --> F["ClassificationModel, SegmentationModel, etc."]
    C2 --> G["ViT, DETR, CLIP, ViViT, etc."]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:1-120](https://github.com/google-research/scenic/blob/main/README.md), [README.md:147-196](https://github.com/google-research/scenic/blob/main/README.md)

## Installation

### Basic Installation

To install Scenic, you need Python 3.9 or later. Download the code from GitHub and install it using pip:

```shell
git clone https://github.com/google-research/scenic.git
cd scenic
pip install .
```

This installs the core dependencies needed to run basic Scenic functionality.

### Core Dependencies

Scenic relies on the following core dependencies:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| JAX        | 0.4.3           | Machine learning framework |
| Flax       | 0.4.0           | Neural network library |
| TensorFlow | 2.7             | Data loading & preprocessing |
| NumPy      | 1.12            | Numerical operations |
| ML Collections | 0.1.1       | Configuration management |
| ABSL       | 1.0.0           | Command-line utilities |

### Project-Specific Dependencies

Different projects within Scenic may require additional dependencies. Check project-specific `requirements.txt` files or READMEs for details. For example:

```shell
# For CLIP (Contrastive Language-Image Pre-training):
pip install -r scenic/projects/baselines/clip/requirements.txt

# For ViViT (Video Vision Transformer):
pip install -r scenic/projects/vivit/requirements.txt
```

Sources: [setup.py:63-83](https://github.com/google-research/scenic/blob/main/setup.py), [README.md:123-145](https://github.com/google-research/scenic/blob/main/README.md), [projects/baselines/clip/requirements.txt:1-3](https://github.com/google-research/scenic/blob/main/projects/baselines/clip/requirements.txt), [projects/vivit/README.md:9-13](https://github.com/google-research/scenic/blob/main/projects/vivit/README.md)

## Running Your First Model

Let's run a Vision Transformer (ViT) model on ImageNet:

```shell
python scenic/main.py -- \
  --config=scenic/projects/baselines/configs/imagenet/imagenet_vit_config.py \
  --workdir=./
```

This command:
1. Loads the ViT configuration for ImageNet
2. Sets up the model, dataset, and training parameters
3. Runs training with results saved to the current directory

### Understanding Configuration Files

Configuration files specify all aspects of model training:

```mermaid
classDiagram
    class ConfigDict {
        +model_name: str
        +dataset_configs: Dict
        +trainer_configs: Dict
        +init_from: Dict
    }
    
    class DatasetConfigs {
        +dataset_name: str
        +batch_size: int
        +preprocessing: Dict
    }
    
    class TrainerConfigs {
        +optimizer: Dict
        +lr_configs: Dict
        +num_training_steps: int
        +checkpoint: Dict
    }
    
    ConfigDict --> DatasetConfigs: dataset_configs
    ConfigDict --> TrainerConfigs: trainer_configs
    
    note for ConfigDict "Defines complete experiment"
    note for DatasetConfigs "Controls data loading & preprocessing"
    note for TrainerConfigs "Controls training behavior"
```

### Interactive Example with Colab

You can also try Scenic without installing anything using this Colab notebook:
[Scenic Playground](https://colab.research.google.com/github/google-research/scenic/blob/main/scenic/common_lib/colabs/scenic_playground.ipynb)

Sources: [README.md:132-144](https://github.com/google-research/scenic/blob/main/README.md)

## Using Pretrained Models

Scenic provides many pretrained models that can be used for inference or fine-tuning.

### CLIP Example

Here's how to use a pretrained CLIP model:

```python
from scenic.projects.baselines.clip import model as clip
from scenic.projects.baselines.clip import tokenizer as clip_tokenizer

# Load the model
model_name = 'vit_b16'
model = clip.MODELS[model_name]()
clip_vars = clip.load_model_vars(model_name)
model_bound = model.bind(clip_vars)

# Process inputs
tokenizer = clip_tokenizer.build_tokenizer()
text = tokenizer('This is a cat.')
image = jnp.zeros((1, 224, 224, 3))
image = clip.normalize_image(image)

# Get embeddings
encoded_image, encoded_text = model_bound(image, text)

# Or individually:
encoded_text = model_bound.encode_text(text)
encoded_image = model_bound.encode_image(image)
```

### Model Export

You can export trained models using the export utilities:

```python
from scenic.common_lib import export_utils

def _predict_fn(params, input_data):
  return flax_model.apply({'params': params}, input_data, train=False)

export_utils.convert_and_save_model(
    _predict_fn, params, 'saved_model_dir',
    input_signatures=[tf.TensorSpec([None, 224, 224, 3], tf.float32)])
```

Sources: [projects/baselines/clip/README.md:17-41](https://github.com/google-research/scenic/blob/main/projects/baselines/clip/README.md), [common_lib/export_utils.py:30-164](https://github.com/google-research/scenic/blob/main/common_lib/export_utils.py)

## Working with Projects

Scenic organizes implementations into projects, which are collections of models, datasets, and configurations for specific research areas.

### Project Structure

```mermaid
graph TB
    A["scenic/projects/"] --> B["baselines/"]
    A --> C["vivit/"]
    A --> D["owl_vit/"]
    A --> E["boundary_attention/"]
    A --> F["other projects..."]
    
    B --> B1["bert/"]
    B --> B2["clip/"]
    B --> B3["detr/"]
    B --> B4["centernet/"]
    
    subgraph "Project Internal Structure"
        X["project_name/"] --> X1["main.py"]
        X --> X2["modeling/"]
        X --> X3["configs/"]
        X --> X4["dataset_lib/"]
        X --> X5["README.md"]
    end
```

### Example: Running ViViT

To train a ViViT model on Kinetics-400 dataset:

1. Install dependencies:
   ```shell
   pip install -r scenic/projects/vivit/requirements.txt
   ```

2. Run the training:
   ```shell
   python -m scenic.projects.vivit.main \
     --config=scenic/projects/vivit/configs/kinetics400/vivit_base_factorised_encoder.py \
     --workdir=vivit_base_factorised_encoder/
   ```

### Example: Using Boundary Attention

To use a pretrained Boundary Attention model on new images:

```shell
PRETRAINED_PATH='scenic/projects/boundary_attention/pretrained_weights/'
IMAGE_PATH='scenic/projects/boundary_attention/noisy_flower.png'
SAVE_PATH='scenic/projects/boundary_attention/workdir/'

python scenic/projects/boundary_attention/helpers/test_new_images.py \
  --weights_dir=${PRETRAINED_PATH} \
  --img_path=${IMAGE_PATH} \
  --save_path=${SAVE_PATH} \
  --height=216 \
  --width=216
```

Sources: [projects/vivit/README.md:10-31](https://github.com/google-research/scenic/blob/main/projects/vivit/README.md), [projects/boundary_attention/README.md:52-66](https://github.com/google-research/scenic/blob/main/projects/boundary_attention/README.md)

## Data Handling

Scenic provides utilities for handling various datasets and implementing preprocessing pipelines.

### Video Processing Example

For video datasets, Scenic offers tools for operations like random cropping, resizing, and augmentation:

```python
import ml_collections
from scenic.dataset_lib import video_ops

# Configure augmentations
augmentation_params = ml_collections.ConfigDict()
augmentation_params.do_simclr_crop_resize = True
augmentation_params.do_color_augment = True
augmentation_params.do_random_erasing = True
augmentation_params.random_erasing_prob = 0.25

# Apply to dataset factory
ds_factory = additional_augmentations(
    ds_factory,
    augmentation_params,
    crop_size=224,
    num_frames=32,
    zero_centering=True)
```

The core preprocessing operations include:
- Random cropping and resizing
- Color augmentation (brightness, contrast, saturation)
- Random erasing (for occlusion robustness)
- Random horizontal flipping
- Temporal augmentations (e.g., random time reversal)

Sources: [dataset_lib/video_ops.py:477-598](https://github.com/google-research/scenic/blob/main/dataset_lib/video_ops.py)

## Development Patterns

### Model Hierarchy

Scenic uses an inheritance-based model structure:

```mermaid
classDiagram
    BaseModel <|-- ClassificationModel
    BaseModel <|-- SegmentationModel
    BaseModel <|-- EncoderDecoderModel
    BaseModel <|-- MultiLabelClassificationModel
    
    ClassificationModel <|-- ViTClassificationModel
    SegmentationModel <|-- UNetSegmentationModel
    EncoderDecoderModel <|-- DETRModel
    MultiLabelClassificationModel <|-- PointCloudClassificationModel
    
    class BaseModel {
        +get_metrics_fn(split)
        +loss_function(logits, batch, params)
        +build_flax_model()
    }
    
    class ClassificationModel {
        +loss_function: softmax_cross_entropy
    }
    
    class MultiLabelClassificationModel {
        +loss_function: sigmoid_cross_entropy
    }
```

### Scenic Philosophy

Scenic follows the principle of "forking and copy-pasting over adding complexity or increasing abstraction." To extend functionality:

1. Find a similar implementation in the codebase
2. Copy and modify the code for your needs
3. Functionality is only abstracted when it proves widely useful across many models

This approach keeps the codebase simple to understand and extend.

Sources: [README.md:103-111](https://github.com/google-research/scenic/blob/main/README.md), [model_lib/base_models/tests/test_multilabel_classification_model.py:29-45](https://github.com/google-research/scenic/blob/main/model_lib/base_models/tests/test_multilabel_classification_model.py)

## Next Steps

After getting familiar with the basics, you might want to explore:

- [Core Architecture](#2) for details on Scenic's components
- [Training System](#2.1) to understand how training works
- [Dataset System](#2.2) for more on data handling
- [Model Framework](#2.3) to learn about the model interfaces

You can also check specific model implementations in [Models](#3) section.

---

