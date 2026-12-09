<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/watermark-anything · page 3 Usage · fetched 2026-11-28 -->

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/colab.ipynb](notebooks/colab.ipynb)

</details>



This document provides a comprehensive guide on how to use the Watermark Anything system. It covers installation, basic usage patterns for embedding and detecting watermarks, and advanced features such as handling multiple watermarks in a single image. For information about the system architecture and components, see [Architecture](#2), and for training your own models, see [Training](#4).

## Installation

Before using Watermark Anything, you need to set up the environment and install the necessary dependencies.

### Environment Setup

The system requires Python 3.10.14, PyTorch 2.5.1, CUDA 12.4, and Torchvision 0.20.1. You can set up a Conda environment with these requirements:

```bash
conda create -n "watermark_anything" python=3.10.14
conda activate watermark_anything
conda install pytorch torchvision pytorch-cuda=12.4 -c pytorch -c nvidia
```

Then install the required packages:

```bash
pip install -r requirements.txt
```

### Model Weights

Download the pre-trained model weights to the `checkpoints` directory:

```bash
wget https://dl.fbaipublicfiles.com/watermark_anything/wam_mit.pth -P checkpoints/
```

Alternatively, you can download the model using Hugging Face:

```python
from huggingface_hub import hf_hub_download
ckpt_path = hf_hub_download(
    repo_id="facebook/watermark-anything",
    filename="checkpoint.pth"
)
```

Sources: [README.md:24-66]()

## Basic Usage Flow

The typical workflow for using Watermark Anything involves loading the model, embedding watermarks, and then detecting them when needed.

```mermaid
flowchart TD
    A["Load Model<br>(load_model_from_checkpoint)"] --> B["Prepare Image<br>(default_transform)"]
    B --> C["Create Watermark Message<br>(torch.randint)"]
    C --> D["Embed Watermark<br>(wam.embed)"]
    D --> E["Save Watermarked Image<br>(save_image)"]
    E --> F["Detect Watermark<br>(wam.detect)"]
    F --> G["Decode Message<br>(msg_predict_inference)"]
```

Sources: [README.md:77-155]()

### Loading the Model

To start using the system, first load the pre-trained model:

```python
import os
import torch
from notebooks.inference_utils import load_model_from_checkpoint

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load the model from the specified checkpoint
exp_dir = "checkpoints"
json_path = os.path.join(exp_dir, "params.json")
ckpt_path = os.path.join(exp_dir, 'checkpoint.pth')
wam = load_model_from_checkpoint(json_path, ckpt_path).to(device).eval()
```

The `load_model_from_checkpoint` function initializes the Watermark Anything model with the parameters specified in the JSON file and loads the weights from the checkpoint.

Sources: [README.md:77-96]()

## Embedding Watermarks

### Single Watermark Embedding

To embed a single watermark into an image:

```mermaid
flowchart LR
    A["Original Image"] --> B["Image Transformation<br>(default_transform)"]
    C["Watermark Message<br>(32-bit binary)"] --> D["Embedding Process<br>(wam.embed)"]
    B --> D
    E["Mask<br>(create_random_mask)"] --> F["Apply Mask"]
    D --> F
    F --> G["Watermarked Image"]
```

The code entities and their relationships in the embedding process:

```mermaid
classDiagram
    class "User Code" {
        +img_pt: torch.Tensor
        +wm_msg: torch.Tensor
        +mask: torch.Tensor
    }
    class "Wam Model" {
        +embed(img_pt, wm_msg): dict
        +detect(img_w): dict
    }
    class "Outputs" {
        +imgs_w: torch.Tensor
        +preds: torch.Tensor
        +mask_preds: torch.Tensor
        +bit_preds: torch.Tensor
    }
    "User Code" --> "Wam Model" : passes inputs
    "Wam Model" --> "Outputs" : returns
```

The basic steps for embedding a watermark are:

1. **Prepare the image**: Load and transform the image to the format expected by the model
2. **Create a watermark message**: Generate a binary message (typically 32 bits)
3. **Create a mask** (optional): Define which parts of the image should be watermarked
4. **Embed the watermark**: Use the `wam.embed()` method to embed the watermark
5. **Apply the mask** (if using): Combine the watermarked and original image using the mask
6. **Save the watermarked image**: Store the result for later use

Example code:

```python
# Define a 32-bit message to be embedded
wm_msg = torch.randint(0, 2, (32,)).float().to(device)

# Load and preprocess the image
img = Image.open(img_path).convert("RGB")
img_pt = default_transform(img).unsqueeze(0).to(device)  # [1, 3, H, W]

# Embed the watermark message into the image
outputs = wam.embed(img_pt, wm_msg)

# Create a mask to watermark only a part of the image (optional)
proportion_masked = 0.5
mask = create_random_mask(img_pt, num_masks=1, mask_percentage=proportion_masked)
img_w = outputs['imgs_w'] * mask + img_pt * (1 - mask)

# Save the watermarked image
save_image(unnormalize_img(img_w), "watermarked_image.png")
```

Sources: [README.md:112-155]()

## Detecting Watermarks

After embedding watermarks, you can detect and decode them using the following process:

```mermaid
flowchart TD
    A["Watermarked Image"] --> B["Watermark Detection<br>(wam.detect)"]
    B --> C["Mask Prediction<br>(mask_preds)"]
    B --> D["Bit Prediction<br>(bit_preds)"]
    C --> E["Message Prediction<br>(msg_predict_inference)"]
    D --> E
    E --> F["Decoded Message"]
```

The basic steps for detecting a watermark are:

1. **Load the watermarked image**: Prepare the image for the model
2. **Detect the watermark**: Use the `wam.detect()` method to obtain predictions
3. **Extract the mask**: Process the first channel of the predictions
4. **Extract the bit predictions**: Process the remaining channels
5. **Decode the message**: Use the mask and bit predictions to extract the embedded message

Example code:

```python
# Detect the watermark in the watermarked image
preds = wam.detect(img_w)["preds"]  # [1, 33, 256, 256]
mask_preds = F.sigmoid(preds[:, 0, :, :])  # [1, 256, 256], predicted mask
bit_preds = preds[:, 1:, :, :]  # [1, 32, 256, 256], predicted bits

# Predict the embedded message and calculate bit accuracy
pred_message = msg_predict_inference(bit_preds, mask_preds).cpu().float()
bit_acc = (pred_message == wm_msg).float().mean().item()

print(f"Predicted message: {pred_message[0].numpy()}")
print(f"Bit accuracy: {bit_acc}")
```

Sources: [README.md:138-154]()

## Advanced Usage

### Multiple Watermarks

Watermark Anything can embed and detect multiple watermarks in a single image, each potentially with different messages and locations.

```mermaid
flowchart LR
    A["Original Image"] --> B["Multiple Embedding Process"]
    C["Message 1"] --> B
    D["Message 2"] --> B
    E["Mask 1"] --> B
    F["Mask 2"] --> B
    B --> G["Multi-watermarked Image"]
    G --> H["Detection Process<br>(wam.detect)"]
    H --> I["DBSCAN Clustering<br>(multiwm_dbscan)"]
    I --> J["Cluster 1<br>Message"]
    I --> K["Cluster 2<br>Message"]
```

The process involves:

1. **Prepare multiple watermark messages**: Create several binary messages
2. **Create multiple masks**: Define different regions for each watermark
3. **Embed watermarks sequentially**: Apply each watermark to its designated region
4. **Detect watermarks**: Use the standard detection process
5. **Cluster the predictions**: Use DBSCAN to separate different watermarks
6. **Decode each message**: Process each cluster to extract the embedded messages

Example code:

```python
# Multiple 32-bit messages to hide
wm_msgs = torch.randint(0, 2, (2, 32)).float().to(device)
proportion_masked = 0.1  # max proportion per watermark

# Create masks for each watermark
masks = create_random_mask(img_pt, num_masks=len(wm_msgs), mask_percentage=proportion_masked)

# Embed multiple watermarks
multi_wm_img = img_pt.clone()
for ii in range(len(wm_msgs)):
    wm_msg, mask = wm_msgs[ii].unsqueeze(0), masks[ii]
    outputs = wam.embed(img_pt, wm_msg) 
    multi_wm_img = outputs['imgs_w'] * mask + multi_wm_img * (1 - mask)

# Detect the watermarks
preds = wam.detect(multi_wm_img)["preds"]
mask_preds = F.sigmoid(preds[:, 0, :, :])
bit_preds = preds[:, 1:, :, :]

# Cluster and decode messages
epsilon = 1  # min distance between decoded messages in a cluster
min_samples = 500  # min number of pixels to form a cluster
centroids, positions = multiwm_dbscan(bit_preds, mask_preds, epsilon=epsilon, min_samples=min_samples)
```

Sources: [README.md:162-206]()

### Controlling Imperceptibility vs. Robustness

The system allows you to control the trade-off between imperceptibility (visual quality) and robustness (resistance to manipulation) through the `scaling_w` parameter.

```mermaid
flowchart TB
    A["wam.scaling_w Parameter"] --> B["Trade-off Control"]
    B -->|"Decrease (e.g., 0.5)"| C["Higher Imperceptibility"]
    B -->|"Increase (e.g., 5.0)"| D["Higher Robustness"]
    C --> E["Better Visual Quality<br>Lower Watermark Resistance"]
    D --> F["Lower Visual Quality<br>Higher Watermark Resistance"]
```

The default value is 2.0, but you can adjust it based on your requirements:

```python
# Increase for more robust watermarks (may reduce image quality)
wam.scaling_w = 5.0

# Decrease for more imperceptible watermarks (may reduce robustness)
wam.scaling_w = 0.5
```

This parameter directly affects the strength of the watermark signal applied to the image. Higher values make the watermark more robust against modifications but may make it more visible, while lower values make the watermark less noticeable but potentially easier to remove.

Sources: [README.md:106-108]()

## Complete Usage Example

Here's a table summarizing the main functions used in the Watermark Anything workflow:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `load_model_from_checkpoint` | Loads the model from a checkpoint | JSON path, checkpoint path | `wam` model |
| `default_transform` | Prepares images for the model | PIL Image | Tensor |
| `wam.embed` | Embeds a watermark message | Image tensor, message tensor | Dictionary with watermarked image |
| `wam.detect` | Detects a watermark | Watermarked image tensor | Dictionary with predictions |
| `msg_predict_inference` | Decodes the watermark message | Bit predictions, mask predictions | Predicted message |
| `create_random_mask` | Creates masks for watermarking | Image tensor, parameters | Mask tensor |
| `multiwm_dbscan` | Clusters predictions for multiple watermarks | Bit predictions, mask predictions | Centroids, positions |

Sources: [README.md:77-206]()

---

