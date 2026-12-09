<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/watermark-anything · page 5 Examples and Demos · fetched 2026-11-28 -->

# Examples and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/images/alpaca.jpg](assets/images/alpaca.jpg)
- [assets/images/ducks.jpg](assets/images/ducks.jpg)
- [assets/images/trex_bike.jpg](assets/images/trex_bike.jpg)
- [assets/masks/ducks_1.jpg](assets/masks/ducks_1.jpg)
- [notebooks/colab.ipynb](notebooks/colab.ipynb)
- [notebooks/inference.ipynb](notebooks/inference.ipynb)

</details>



This page provides practical examples and demonstrations of the Watermark Anything system, showcasing how to use the framework to embed and detect localized watermarks in images. It covers basic usage patterns as well as more advanced scenarios. For information about training the watermarking model, see [Training](#4).

## Introduction

The examples in this document demonstrate how to use Watermark Anything in various scenarios, from simple single watermark embedding to more complex use cases with multiple watermarks. These examples serve as a starting point for users to understand the system's capabilities and adapt it to their specific needs.

Sources: [notebooks/colab.ipynb:16-30](), [notebooks/inference.ipynb:16-22]()

## Prerequisites

Before running any examples, you need to:

1. Install the required dependencies
2. Download the pre-trained model weights
3. Set up your environment with the necessary imports

The following code snippet demonstrates the basic setup:

```python
# Clone repository (if using Colab)
!git clone https://github.com/facebookresearch/watermark-anything.git
%cd watermark-anything

# Download model weights
!wget https://dl.fbaipublicfiles.com/watermark_anything/wam_mit.pth -P checkpoints/ 

# Install dependencies
!pip install -r requirements.txt

# Import required libraries
import os
import numpy as np
from PIL import Image
import torch
from watermark_anything.data.metrics import msg_predict_inference
from notebooks.inference_utils import (
    load_model_from_checkpoint, 
    default_transform, 
    create_random_mask, 
    unnormalize_img,
    plot_outputs,
    msg2str
)

# Load the model
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
exp_dir = "checkpoints"
json_path = os.path.join(exp_dir, "params.json")
ckpt_path = os.path.join(exp_dir, 'wam_mit.pth')
wam = load_model_from_checkpoint(json_path, ckpt_path).to(device).eval()
```

Sources: [notebooks/colab.ipynb:34-62](), [notebooks/colab.ipynb:74-103](), [notebooks/inference.ipynb:74-103]()

## Basic Example: Single Watermark

The most basic use case is embedding a single watermark into an image. This example demonstrates the complete workflow from loading an image to watermark embedding and detection.

```mermaid
flowchart TD
    A["Load Image"] --> B["Create Random Mask"]
    B --> C["Generate Message"]
    C --> D["Embed Watermark"]
    D --> E["Watermarked Image"]
    E --> F["Detect Watermark"]
    F --> G["Visualize Results"]
    
    subgraph "Step 1: Preparation"
        A
        B
        C
    end
    
    subgraph "Step 2: Embedding"
        D
        E
    end
    
    subgraph "Step 3: Detection"
        F
        G
    end
    
    %% Code entities mapped to steps
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,D,F codeEntity;
```

### Step 1: Preparation

First, load an image and create a random mask that determines where the watermark will be embedded:

```python
# Load image
def load_img(path):
    img = Image.open(path).convert("RGB")
    img = default_transform(img).unsqueeze(0).to(device)
    return img

# Load an image from a directory
img_path = os.path.join("assets/images", "your_image.jpg")
img_pt = load_img(img_path)

# Create a random mask (proportion_masked controls how much of the image is watermarked)
proportion_masked = 0.5
mask = create_random_mask(img_pt.shape, proportion_masked=proportion_masked, seed=42)
```

### Step 2: Embedding

Next, embed a watermark message into the image using the mask:

```python
# Generate a random message or use a predefined one
msg = torch.randint(0, 2, (wam.nbits,)).float().to(device)
print(f"Original message to hide: {msg2str(msg)}")

# Embed the watermark
img_w = wam.embed(img_pt, msg, mask=mask)

# Save the watermarked image (optional)
output_path = os.path.join("outputs", "watermarked_image.jpg")
save_image(unnormalize_img(img_w), output_path)
```

### Step 3: Detection

Finally, detect the watermark from the watermarked image:

```python
# Detect the watermark
outputs = wam.detect(img_w)
predicted_mask, predicted_bits = outputs["mask_pred"], outputs["bits_pred"]

# Use the metrics function to predict the message from the bits
predicted_msg = msg_predict_inference(predicted_bits)
accuracy = (predicted_msg == msg).float().mean().item()
print(f"Message prediction accuracy: {accuracy:.2%}")

# Visualize the results
plot_outputs(img_pt, img_w, mask, predicted_mask, msg, predicted_msg)
```

Sources: [notebooks/colab.ipynb:126-146](), [notebooks/inference.ipynb:133-146]()

## Advanced Example: Multiple Watermarks

Watermark Anything also supports embedding multiple watermarks in different regions of an image. This is useful when you want to watermark specific objects or areas with different messages.

```mermaid
flowchart TD
    A["Load Image"] --> B["Create Multiple Masks"]
    B --> C["Generate Multiple Messages"]
    C --> D["Embed Multiple Watermarks"]
    D --> E["Watermarked Image"]
    E --> F["Detect Watermarks"]
    F --> G["DBSCAN Clustering"]
    G --> H["Decode Messages"]
    H --> I["Visualize Results"]
    
    subgraph "Preparation"
        A
        B["create_random_mask()"]
        C
    end
    
    subgraph "Embedding"
        D["wam.embed()"]
        E
    end
    
    subgraph "Detection and Clustering"
        F["wam.detect()"]
        G["DBSCAN for multiple watermarks"]
        H["msg_predict_inference()"]
        I
    end
    
    %% Code entities mapped to steps
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,D,F,G,H codeEntity;
```

### Creating Multiple Masks

To embed multiple watermarks, you need to create separate masks for each region:

```python
# Create multiple masks for different regions
mask1 = create_random_mask(img_pt.shape, proportion_masked=0.3, seed=42)
mask2 = create_random_mask(img_pt.shape, proportion_masked=0.3, seed=43)
# Ensure masks don't overlap
mask2 = mask2 * (1 - mask1)
```

### Embedding Multiple Watermarks

Embed different messages into each masked region:

```python
# Create different messages for each watermark
msg1 = torch.randint(0, 2, (wam.nbits,)).float().to(device)
msg2 = torch.randint(0, 2, (wam.nbits,)).float().to(device)

# First embedding
img_w = wam.embed(img_pt, msg1, mask=mask1)
# Second embedding on already watermarked image
img_w = wam.embed(img_w, msg2, mask=mask2)
```

### Detecting Multiple Watermarks

Detecting multiple watermarks requires additional clustering to separate the different watermarked regions:

```python
# Detect watermarks
outputs = wam.detect(img_w)
predicted_mask, predicted_bits = outputs["mask_pred"], outputs["bits_pred"]

# Use DBSCAN clustering to separate multiple watermarked regions
from sklearn.cluster import DBSCAN
# Flatten the mask for clustering
flat_mask = predicted_mask.squeeze().flatten().cpu().numpy()
# Get indices where mask value is above threshold
indices = np.where(flat_mask > 0.5)[0]
# Extract spatial coordinates
h, w = predicted_mask.shape[-2:]
y_coords = indices // w
x_coords = indices % w
points = np.column_stack((y_coords, x_coords))

# Apply DBSCAN clustering
clustering = DBSCAN(eps=20, min_samples=100).fit(points)
labels = clustering.labels_

# Process each cluster to extract separate watermarks
for label in set(labels):
    if label == -1:  # Skip noise
        continue
    # Create mask for this cluster
    cluster_mask = torch.zeros_like(predicted_mask)
    cluster_indices = indices[labels == label]
    cluster_y = cluster_indices // w
    cluster_x = cluster_indices % w
    cluster_mask[0, 0, cluster_y, cluster_x] = 1
    
    # Predict message for this cluster
    cluster_msg = msg_predict_inference(predicted_bits * cluster_mask)
    print(f"Cluster {label} message: {msg2str(cluster_msg)}")
```

Sources: To implement this advanced example, you would need to adapt the single watermark code. The functionality is implied by the system architecture but not explicitly shown in the notebooks.

## Parameter Adjustment Example

The Watermark Anything system allows adjusting parameters to control the trade-off between watermark imperceptibility and robustness. For more details on this trade-off, see [Imperceptibility vs. Robustness](#6).

```mermaid
graph LR
    A["Original Image"] --> B["Low scaling_w\n(High Imperceptibility)"]
    A --> C["High scaling_w\n(High Robustness)"]
    
    B --> D["Better Image Quality\nLower Watermark Robustness"]
    C --> E["Worse Image Quality\nHigher Watermark Robustness"]
    
    subgraph "Parameter Adjustment"
        F["wam.scaling_w = value"]
    end
    
    F --> B
    F --> C
    
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class F codeEntity;
```

This example demonstrates how to adjust the `scaling_w` parameter to control the imperceptibility-robustness trade-off:

```python
# Load the model as before
wam = load_model_from_checkpoint(json_path, ckpt_path).to(device).eval()

# Adjust scaling_w for higher imperceptibility (less visible watermark)
wam.scaling_w = 1.0  # Lower value for better imperceptibility
img_w_imperceptible = wam.embed(img_pt, msg, mask=mask)

# Adjust scaling_w for higher robustness (more robust but more visible watermark)
wam.scaling_w = 3.0  # Higher value for better robustness
img_w_robust = wam.embed(img_pt, msg, mask=mask)

# Compare the results
plot_outputs(img_pt, img_w_imperceptible, mask, outputs_imperceptible["mask_pred"], 
             msg, msg_predict_inference(outputs_imperceptible["bits_pred"]))
plot_outputs(img_pt, img_w_robust, mask, outputs_robust["mask_pred"], 
             msg, msg_predict_inference(outputs_robust["bits_pred"]))
```

Sources: This example is based on the system architecture description and the parameter `scaling_w` mentioned in the documentation.

## Using Custom Masks

Instead of random masks, you can use custom masks to watermark specific regions of interest in an image:

```python
# Load a custom mask from a file
custom_mask_path = os.path.join("assets/masks", "custom_mask.png")
custom_mask_img = Image.open(custom_mask_path).convert("L")
custom_mask = default_transform(custom_mask_img).unsqueeze(0).to(device)

# Or create a mask programmatically (e.g., a circular mask)
h, w = img_pt.shape[-2:]
y, x = torch.meshgrid(torch.arange(h), torch.arange(w))
center_y, center_x = h // 2, w // 2
radius = min(h, w) // 4
circular_mask = ((y - center_y)**2 + (x - center_x)**2 <= radius**2).float()
circular_mask = circular_mask.unsqueeze(0).unsqueeze(0).to(device)

# Embed watermark using the custom mask
img_w_custom = wam.embed(img_pt, msg, mask=circular_mask)
```

Sources: This example is an adaptation based on the mask creation capabilities shown in [notebooks/colab.ipynb:112-123]()

## Practical Example: Watermarking Object Regions

A common use case is to watermark specific objects in an image. This example shows how to use the watermarking system with semantic segmentation masks:

```mermaid
flowchart TD
    A["Input Image"] --> B["Semantic Segmentation"]
    B --> C["Object Masks"]
    C --> D["Embed Watermarks"]
    D --> E["Watermarked Image"]
    
    subgraph "External Segmentation"
        B
    end
    
    subgraph "Watermarking Process"
        C --> F["Message 1"]
        C --> G["Message 2"]
        F --> D
        G --> D
    end
    
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class D codeEntity;
```

The following code demonstrates how you might integrate Watermark Anything with a segmentation model:

```python
# This example assumes you have segmentation masks for objects in your image
# You could use Segment Anything Model (SAM) or another segmentation tool to get these masks

# Load image and segmentation masks
img_pt = load_img("assets/images/image_with_objects.jpg")
object1_mask = load_img("assets/masks/object1_mask.png")
object2_mask = load_img("assets/masks/object2_mask.png")

# Create different messages for each object
msg1 = torch.randint(0, 2, (wam.nbits,)).float().to(device)  # E.g., "Object 1 info"
msg2 = torch.randint(0, 2, (wam.nbits,)).float().to(device)  # E.g., "Object 2 info"

# Embed watermarks for each object
img_w = wam.embed(img_pt, msg1, mask=object1_mask)
img_w = wam.embed(img_w, msg2, mask=object2_mask)

# Detect and visualize watermarks
outputs = wam.detect(img_w)
# Process outputs to separate different watermarked regions...
```

Sources: This example is a practical application that combines concepts from the basic examples with real-world usage scenarios.

## Example with Image Transformations

This example demonstrates the robustness of Watermark Anything against common image transformations:

```python
from torchvision import transforms

# Embed a watermark
img_w = wam.embed(img_pt, msg, mask=mask)

# Apply various transformations to the watermarked image
transform_list = [
    ("Rotation", transforms.RandomRotation(15)),
    ("Color Jitter", transforms.ColorJitter(brightness=0.2, contrast=0.2)),
    ("Resize", transforms.Resize((224, 224))),
    ("Crop", transforms.CenterCrop(200)),
    ("Jpeg Compression", lambda x: transforms.ToPILImage()(x).save("temp.jpg", quality=70))
]

# Test watermark detection after each transformation
for name, transform in transform_list:
    # Apply transformation
    if name == "Jpeg Compression":
        transform(unnormalize_img(img_w))
        transformed_img = default_transform(Image.open("temp.jpg")).unsqueeze(0).to(device)
    else:
        transformed_img = transform(img_w)
    
    # Detect watermark
    outputs = wam.detect(transformed_img)
    predicted_msg = msg_predict_inference(outputs["bits_pred"])
    accuracy = (predicted_msg == msg).float().mean().item()
    
    print(f"Transformation: {name}, Accuracy: {accuracy:.2%}")
```

Sources: This example is inferred from the system's robustness capabilities mentioned in the system architecture overview.

## Summary Table of Example Scenarios

| Example | Description | Key Functions | Parameters to Adjust |
|---------|-------------|--------------|----------------------|
| Single Watermark | Basic watermarking of one region | `wam.embed()`, `wam.detect()` | `scaling_w` |
| Multiple Watermarks | Watermarking different regions with different messages | `wam.embed()` (multiple calls), DBSCAN clustering | `scaling_w`, DBSCAN parameters |
| Custom Masks | Using predefined masks for specific regions | `create_random_mask()` or custom mask creation | `proportion_masked` |
| Imperceptibility vs. Robustness | Adjusting the visibility-robustness trade-off | `wam.scaling_w = value` | `scaling_w` (lower for imperceptibility, higher for robustness) |
| Object Region Watermarking | Watermarking semantic objects | Integration with segmentation models | Segmentation parameters, `scaling_w` |
| Transform Robustness | Testing against image transformations | Various transformation functions | Transformation parameters |

Sources: [notebooks/colab.ipynb](), [notebooks/inference.ipynb]()

## Conclusion

These examples demonstrate the versatility and capabilities of the Watermark Anything system. From basic single-region watermarking to more complex scenarios with multiple watermarks and custom masks, the system provides a flexible framework for embedding and detecting localized watermarks in images.

For more advanced usage, you can explore the trade-off between imperceptibility and robustness by adjusting the `scaling_w` parameter, or integrate the system with other computer vision tools like semantic segmentation models.

Remember that all examples can be adapted and extended to suit your specific use cases and requirements.

---

