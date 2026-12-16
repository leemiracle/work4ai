<!-- source: DeepWiki mcp.deepwiki.com · repo jacobgil/pytorch-grad-cam · page 6 Applications · fetched 2026-11-19 -->

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dogs_scorecam_vgg16.jpg](examples/dogs_scorecam_vgg16.jpg)
- [usage_examples/swinT_example.py](usage_examples/swinT_example.py)
- [usage_examples/vit_example.py](usage_examples/vit_example.py)

</details>



This page provides an overview of how to apply pytorch-grad-cam to different model architectures and computer vision tasks. It covers the specific adaptations required for various architectures and demonstrates how to use the library in practical scenarios.

For information about the implementation details of CAM methods themselves, see [CAM Methods](#3).

## Model Architecture Adaptations

Pytorch-grad-cam supports a wide range of model architectures, each requiring specific adaptations to extract activations and gradients properly.

```mermaid
flowchart TD
    subgraph "Application Adapters"
        CNNs["CNNs (No Adapt)"]
        ViT["Vision Transformers"]
        SwinT["Swin Transformers"]
        ObjDet["Object Detection Models"]
        SegMod["Segmentation Models"]
        HF["Hugging Face Models"]
    end

    subgraph "Adaptation Components"
        RT["reshape_transform"]
        AL["ablation_layer"]
        MT["model_targets"]
    end

    CNNs --> |"Direct application"| BaseCAM
    ViT --> |"Requires"| RT
    SwinT --> |"Requires"| RT
    ObjDet --> |"Requires"| MT
    SegMod --> |"Requires"| MT
    HF --> |"Requires"| RT

    RT --> BaseCAM
    AL --> BaseCAM
    MT --> BaseCAM

    BaseCAM --> CAM["CAM Visualization"]
```

Sources: [usage_examples/vit_example.py:55-62](), [usage_examples/swinT_example.py:55-62]()

### CNN Architectures

For standard CNN architectures, the CAM methods can be applied directly without any special adaptation. Target layers are typically the last convolutional layer or layers before the classification head.

Example usage for a CNN:

```python
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
import torchvision.models as models

# Load a pre-trained model
model = models.resnet50(pretrained=True)
target_layers = [model.layer4[-1]]  # Last convolutional layer

# Initialize CAM with the model and target layer
cam = GradCAM(model=model, target_layers=target_layers)

# Generate the CAM
grayscale_cam = cam(input_tensor=input_tensor)

# Visualize CAM over the input image
cam_image = show_cam_on_image(rgb_img, grayscale_cam[0, :])
```

Sources: No direct source files, inferred from overall architecture and application pattern

### Vision Transformer Architectures

Vision Transformers (ViT) require a `reshape_transform` function to convert the token-based activations to a spatial format that can be visualized as a heatmap.

```mermaid
flowchart LR
    subgraph "ViT Activation Flow"
        direction TB
        A["Tokens [B, N, D]"] --> |"reshape_transform"| B["Spatial Features [B, C, H, W]"]
        B --> |"CAM Computation"| C["CAM Heatmap [B, H, W]"]
    end
    
    subgraph "reshape_transform Implementation"
        direction TB
        D["Remove CLS Token"] --> E["Reshape to [B, H, W, D]"]
        E --> F["Transpose to [B, D, H, W]"]
    end
```

Example implementation for a ViT model:

```python
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
import torch

def reshape_transform(tensor, height=14, width=14):
    # Remove CLS token (first token)
    result = tensor[:, 1:, :].reshape(tensor.size(0), height, width, tensor.size(2))
    
    # Bring channels to the first dimension like in CNNs
    result = result.transpose(2, 3).transpose(1, 2)
    return result

# Load a pre-trained ViT model
model = torch.hub.load('facebookresearch/deit:main', 
                      'deit_tiny_patch16_224', pretrained=True)

# Select the target layer - typically the last attention block
target_layers = [model.blocks[-1].norm1]

# Initialize CAM with the model, target layer, and reshape transform
cam = GradCAM(model=model, 
              target_layers=target_layers,
              reshape_transform=reshape_transform)

# Generate and visualize the CAM
grayscale_cam = cam(input_tensor=input_tensor)
cam_image = show_cam_on_image(rgb_img, grayscale_cam[0, :])
```

Sources: [usage_examples/vit_example.py:55-102]()

### Swin Transformer Architectures

Similar to ViT, Swin Transformers require a `reshape_transform` function, but with slight modifications to account for the architecture differences.

```python
def reshape_transform(tensor, height=7, width=7):
    result = tensor.reshape(tensor.size(0), height, width, tensor.size(2))
    
    # Bring channels to the first dimension, like in CNNs
    result = result.transpose(2, 3).transpose(1, 2)
    return result

# Load a pre-trained Swin Transformer model
model = timm.create_model('swin_base_patch4_window7_224', pretrained=True)

# Select the target layer
target_layers = [model.layers[-1].blocks[-1].norm2]

# Initialize and use CAM
cam = GradCAM(model=model,
              target_layers=target_layers,
              reshape_transform=reshape_transform)
```

Sources: [usage_examples/swinT_example.py:55-105]()

## Specialized Applications

For more complex tasks like object detection and segmentation, additional adaptations are needed.

```mermaid
flowchart TD
    subgraph "Specialized Applications"
        OD["Object Detection"]
        SS["Semantic Segmentation"]
        NLP["NLP Tasks"]
        POSE["Pose Estimation"]
    end

    subgraph "Required Components"
        MT["Custom model_targets"]
        RT["reshape_transform"]
        BOXL["Bounding Box Logic"]
        EVAL["Evaluation Metrics"]
    end

    OD --> MT
    OD --> BOXL
    SS --> MT
    SS --> RT
    NLP --> RT
    POSE --> MT
    
    MT --> |"Targets specific outputs"| CAM["CAM Generation"]
    RT --> |"Reshapes activations"| CAM
    BOXL --> |"Localizes objects"| CAM
    EVAL --> |"Quantifies performance"| CAM
```

Sources: Not directly referenced in provided files, summarized from system architecture

### Object Detection Models

For object detection models like Faster R-CNN or YOLO, we need to create custom target functions to target specific detections.

Example (conceptual):

```python
def faster_rcnn_target_function(output):
    # Target the highest confidence detection
    boxes = output[0]['boxes']
    scores = output[0]['scores']
    class_ids = output[0]['labels']
    
    max_score_idx = scores.argmax()
    return class_ids[max_score_idx]

# Initialize CAM with the model, target layers, and target function
cam = GradCAM(model=detection_model,
              target_layers=[detection_model.backbone.layer4[-1]],
              target_function=faster_rcnn_target_function)
```

Sources: Not directly referenced in provided files, based on architecture summary

## Using AblationCAM with Different Architectures

When using `AblationCAM`, additional architecture-specific `ablation_layer` implementation is required:

```mermaid
flowchart TD
    subgraph "Model Types"
        CNNs["CNNs"]
        ViT["Vision Transformers"]
        SwinT["Swin Transformers"]
    end

    subgraph "AblationCAM Components"
        ALC["AblationLayer (CNN)"]
        ALV["AblationLayerVit"]
        ALS["AblationLayerSwin"]
        AC["AblationCAM"]
    end

    CNNs --> ALC
    ViT --> ALV
    SwinT --> ALS
    
    ALC --> AC
    ALV --> AC
    ALS --> AC
    
    AC --> |"Generates"| CAM["CAM Visualization"]
```

Example for ViT:

```python
from pytorch_grad_cam import AblationCAM
from pytorch_grad_cam.ablation_layer import AblationLayerVit

# Initialize AblationCAM with the correct ablation layer
cam = AblationCAM(model=model,
                  target_layers=target_layers,
                  reshape_transform=reshape_transform,
                  ablation_layer=AblationLayerVit())
```

Sources: [usage_examples/vit_example.py:95-99]()

## Application Process Flow

The following diagram illustrates the typical workflow to apply CAM methods to any model architecture:

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant BaseCAM
    participant ArchAdapters as "Architecture Adapters"
    participant Viz as "Visualization Utils"
    
    User->>Model: Load pre-trained model
    User->>BaseCAM: Initialize CAM method
    User->>ArchAdapters: Apply necessary adaptations 
    User->>User: Preprocess input image
    User->>BaseCAM: Call CAM(input_tensor)
    BaseCAM->>Model: Forward pass
    BaseCAM->>Model: Backward pass
    BaseCAM->>ArchAdapters: Apply reshape_transform if needed
    BaseCAM->>BaseCAM: Compute CAM weights and image
    BaseCAM->>User: Return grayscale CAM
    User->>Viz: Overlay CAM on original image
    Viz->>User: Return visualization
```

Sources: [usage_examples/vit_example.py:65-127](), [usage_examples/swinT_example.py:65-126]()

## Cross-Architecture Feature Comparison

| Feature | CNNs | Vision Transformers | Object Detection | Segmentation |
|---------|------|---------------------|------------------|--------------|
| Target Layers | Last conv layers | Norm layers in last blocks | Backbone features | Encoder features |
| reshape_transform | Not needed | Required | Model-dependent | Model-dependent |
| AblationLayer | Default | AblationLayerVit | Model-specific | Model-specific |
| BatchSize Optimization | Available | Available | Limited by memory | Limited by memory |
| Augmentation Smoothing | Supported | Supported | Supported | Supported |
| Eigen Smoothing | Supported | Supported | Supported | Supported |

Sources: [usage_examples/vit_example.py:72-81](), [usage_examples/swinT_example.py:72-81]()

## Common Options Across All Applications

Regardless of the model architecture, all CAM methods support these common parameters:

1. `eigen_smooth`: Reduces noise by taking the first principal component of `cam_weights * activations`
2. `aug_smooth`: Applies test-time augmentation to generate a smoother CAM
3. `batch_size`: For methods like `AblationCAM` and `ScoreCAM` that support batched computation

```python
# These parameters work across all architectures
grayscale_cam = cam(input_tensor=input_tensor,
                    targets=None,  # If None, targets the highest scoring class
                    eigen_smooth=True,  # Reduce noise
                    aug_smooth=True)    # Test-time augmentation
```

Sources: [usage_examples/vit_example.py:119-122](), [usage_examples/swinT_example.py:117-120]()

## Further Reading

For more specific information about applying CAM methods to different architectures, refer to:

- [CNN Applications](#6.1)
- [Vision Transformer Applications](#6.2)
- [Object Detection and Segmentation](#6.3)
- [Hugging Face Models](#6.4)

---

