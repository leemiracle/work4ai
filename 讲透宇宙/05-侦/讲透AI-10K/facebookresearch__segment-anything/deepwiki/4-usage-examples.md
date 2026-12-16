<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/segment-anything · page 4 Usage Examples · fetched 2026-11-19 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/automatic_mask_generator_example.ipynb](notebooks/automatic_mask_generator_example.ipynb)
- [notebooks/onnx_model_example.ipynb](notebooks/onnx_model_example.ipynb)
- [notebooks/predictor_example.ipynb](notebooks/predictor_example.ipynb)

</details>



This page provides comprehensive examples demonstrating how to use the Segment Anything Model (SAM) for different image segmentation tasks. We'll cover using both the interactive `SamPredictor` and the automatic `SamAutomaticMaskGenerator` interfaces, as well as command line tools and deployment options. For installation instructions and basic setup, see [Getting Started](#2), and for technical details about SAM's architecture, see [Core Components](#3).

## Understanding SAM's Workflow

SAM offers two primary interfaces for generating masks:

```mermaid
flowchart TD
    subgraph "Interactive Prompting with SamPredictor"
        A1["Input Image"] --> B1["Set Image\nSamPredictor.set_image()"]
        B1 --> C1["Calculate Image Embeddings"]
        D1["User Prompts\n(points/boxes/masks)"] --> E1["Predict Masks\nSamPredictor.predict()"]
        C1 --> E1
        E1 --> F1["Output Masks"]
    end
    
    subgraph "Automatic Generation with SamAutomaticMaskGenerator"
        A2["Input Image"] --> B2["Generate Point Grid"]
        B2 --> C2["Predict Masks from Each Point"]
        C2 --> D2["Filter and Deduplicate"]
        D2 --> E2["Output Masks"]
    end
```

Sources: [notebooks/predictor_example.ipynb:20-30](), [notebooks/automatic_mask_generator_example.ipynb:18-30]()

## Using SamPredictor for Interactive Segmentation

The `SamPredictor` class enables interactive segmentation by allowing you to provide specific prompts (points, boxes, or masks) to indicate which objects you want to segment.

### Setting Up SamPredictor

```python
# Import required modules
from segment_anything import SamPredictor, sam_model_registry

# Load the SAM model
sam = sam_model_registry["vit_h"](checkpoint="sam_vit_h_4b8939.pth")

# Create predictor instance
predictor = SamPredictor(sam)

# Set the image (this computes the image embeddings)
predictor.set_image(your_image)

# Now you can make multiple predictions with different prompts on this image
```

Sources: [README.md:55-65](), [notebooks/predictor_example.ipynb:80-90]()

### Using Point Prompts

Point prompts allow you to click on an object to generate a mask for it. Each point can be labeled as either a foreground point (inside the object) or a background point (outside the object).

```python
# Input points as an Nx2 array of (x, y) coordinates
# Input labels as an N-length array of 1 (foreground) or 0 (background)
input_points = np.array([[500, 375]])
input_labels = np.array([1])  # 1 for foreground point

# Get masks from the points
masks, scores, logits = predictor.predict(
    point_coords=input_points,
    point_labels=input_labels,
    multimask_output=True  # Return multiple mask options
)
```

The `multimask_output=True` parameter instructs SAM to return three different mask predictions for the same prompt, allowing you to choose the best one.

Sources: [notebooks/predictor_example.ipynb:180-200]()

### Using Box Prompts

Box prompts allow you to draw a bounding box around an object to get a precise mask for it.

```python
# Input box as [x1, y1, x2, y2]
input_box = np.array([425, 600, 700, 875])

# Get masks from the box
masks, scores, logits = predictor.predict(
    point_coords=None,
    point_labels=None,
    box=input_box,
    multimask_output=True
)
```

Sources: [notebooks/predictor_example.ipynb:220-240]()

### Combining Multiple Prompt Types

You can combine point and box prompts for more precise control:

```python
# Use both box and points
masks, scores, logits = predictor.predict(
    point_coords=input_points,
    point_labels=input_labels,
    box=input_box,
    multimask_output=True
)
```

You can also use previously generated mask logits to refine predictions:

```python
# Refine with a new point, using the previous mask logits
new_point = np.array([[550, 400]])
new_label = np.array([0])  # Background point

masks, scores, logits = predictor.predict(
    point_coords=new_point,
    point_labels=new_label,
    mask_input=logits[0],  # Use the first mask's logits from previous prediction
    multimask_output=True
)
```

Sources: [notebooks/predictor_example.ipynb:250-270]()

### SamPredictor Workflow

```mermaid
sequenceDiagram
    participant U as "User"
    participant SP as "SamPredictor"
    participant IE as "Image Encoder"
    participant PE as "Prompt Encoder"
    participant MD as "Mask Decoder"
    
    U->>SP: set_image(image)
    SP->>IE: encode_image(image)
    IE-->>SP: image_embeddings
    
    U->>SP: predict(point_coords, point_labels, box)
    SP->>PE: encode_points(points, labels)
    SP->>PE: encode_box(box)
    PE-->>SP: prompt_embeddings
    
    SP->>MD: decode(image_embeddings, prompt_embeddings)
    MD-->>SP: masks, scores
    SP-->>U: masks, scores, logits
```

Sources: [notebooks/predictor_example.ipynb:20-40](), [README.md:55-70]()

## Automatic Mask Generation

The `SamAutomaticMaskGenerator` class allows you to generate all potential object masks in an image without providing specific prompts.

### Setting Up Automatic Mask Generator

```python
from segment_anything import SamAutomaticMaskGenerator, sam_model_registry

# Load the SAM model
sam = sam_model_registry["vit_h"](checkpoint="sam_vit_h_4b8939.pth")

# Create mask generator instance
mask_generator = SamAutomaticMaskGenerator(sam)

# Generate masks
masks = mask_generator.generate(your_image)
```

Sources: [README.md:68-72](), [notebooks/automatic_mask_generator_example.ipynb:120-130]()

### Customizing Automatic Mask Generation

You can customize the behavior of the automatic mask generator with various parameters:

```python
mask_generator = SamAutomaticMaskGenerator(
    sam,
    points_per_side=32,         # Number of points to sample along each side
    pred_iou_thresh=0.88,       # Threshold for prediction IoU
    stability_score_thresh=0.95, # Threshold for stability score
    crop_n_layers=1,            # Number of crop layers
    crop_n_points_downscale_factor=2, # Downscale factor for points in crop layers
    min_mask_region_area=100,   # Minimum area for mask regions
)
```

The main parameters that affect the quality and quantity of masks:

- `points_per_side`: Controls the density of point sampling (more points = more masks)
- `pred_iou_thresh`: Higher values produce higher quality masks but fewer of them
- `stability_score_thresh`: Higher values select masks more robust to changes in point placement
- `min_mask_region_area`: Removes small disconnected regions and holes in masks

Sources: [notebooks/automatic_mask_generator_example.ipynb:130-150]()

### Automatic Mask Generation Process

```mermaid
flowchart TD
    A["Input Image"] --> B["Sample Points in Grid"]
    B --> C["Generate Masks for Each Point"]
    C --> D["Calculate Prediction IoU\nand Stability Scores"]
    D --> E["Filter by Quality Thresholds"]
    E --> F["Remove Duplicates\n(Non-maximal Suppression)"]
    F --> G["Post-process Masks\n(Remove Small Regions)"]
    G --> H["Final Masks"]
```

Sources: [notebooks/automatic_mask_generator_example.ipynb:18-30]()

### Understanding the Mask Output Format

The `generate()` method returns a list of dictionaries, each containing information about a mask:

```python
# Example of accessing mask information
for i, mask_data in enumerate(masks):
    mask = mask_data["segmentation"]  # The binary mask
    score = mask_data["predicted_iou"]  # Predicted IoU score
    stability = mask_data["stability_score"] # Stability score
    bbox = mask_data["bbox"]  # Bounding box in XYWH format
    
    # Use the mask...
```

Each mask dictionary contains:
- `segmentation`: The binary mask
- `bbox`: Bounding box in XYWH format
- `area`: Area of the mask in pixels
- `predicted_iou`: Model's predicted IoU score
- `stability_score`: Mask stability score
- `crop_box`: The crop of the image used to generate this mask
- `point_coords`: The point coordinates used to generate this mask

Sources: [notebooks/automatic_mask_generator_example.ipynb:140-160](), [README.md:118-145]()

## Command Line Interface

SAM includes a command line script for generating masks automatically for images:

```bash
python scripts/amg.py --checkpoint <path/to/checkpoint> --model-type <model_type> --input <image_or_folder> --output <path/to/output>
```

For example:
```bash
python scripts/amg.py --checkpoint sam_vit_h_4b8939.pth --model-type vit_h --input ./examples/ --output ./outputs/
```

The script supports the following optional arguments:
- `--checkpoint`: Path to the model checkpoint
- `--model-type`: Type of model to load (default: "vit_h")
- `--input`: Path to image file or directory of images
- `--output`: Path to the output directory
- `--amg-kwargs`: JSON-serialized string of arguments for SamAutomaticMaskGenerator

Sources: [README.md:76-78]()

## ONNX Export and Deployment

For deployment in environments that support ONNX, you can export SAM's mask decoder to ONNX format.

### Exporting to ONNX

```bash
python scripts/export_onnx_model.py --checkpoint <path/to/checkpoint> --model-type <model_type> --output <path/to/output>
```

For example:
```bash
python scripts/export_onnx_model.py --checkpoint sam_vit_h_4b8939.pth --model-type vit_h --output sam_mask_decoder.onnx
```

Sources: [README.md:88-96]()

### ONNX Model Architecture

```mermaid
flowchart LR
    subgraph "Python Process"
        A["Input Image"] --> B["Image Encoder\n(PyTorch)"]
        B --> C["Image Embeddings"]
    end
    
    subgraph "ONNX Runtime"
        D["User Prompts"] --> E["Prompt Encoder\n(ONNX)"]
        E --> F["Prompt Embeddings"]
        C --> G["Mask Decoder\n(ONNX)"]
        F --> G
        G --> H["Output Masks"]
    end
```

The ONNX export breaks the model into two parts:
1. The image encoder remains in PyTorch and pre-computes image embeddings
2. The prompt encoder and mask decoder are exported to ONNX for efficient inference

Sources: [README.md:88-95]()

## Working with Different Model Sizes

SAM offers three model sizes that balance accuracy and computational requirements:

| Model Type | Description | Checkpoint Size | Performance |
|------------|-------------|-----------------|------------|
| `vit_h` (default) | ViT-H SAM model | 2.4 GB | Highest accuracy, slowest |
| `vit_l` | ViT-L SAM model | 1.2 GB | Good balance of accuracy and speed |
| `vit_b` | ViT-B SAM model | 375 MB | Fastest, lower accuracy |

To use a specific model:

```python
# Import the model registry
from segment_anything import sam_model_registry

# Load a specific model size
sam = sam_model_registry["vit_l"](checkpoint="sam_vit_l_0b3195.pth")

# Continue with SamPredictor or SamAutomaticMaskGenerator as normal
predictor = SamPredictor(sam)
```

Sources: [README.md:101-115]()

## Tips and Best Practices

1. **Compute Embeddings Once**: When using `SamPredictor`, call `set_image()` once and then make multiple prompt-based predictions, rather than reloading the image for each prediction.

2. **Prompt Selection**:
   - Point prompts work well for smaller, clear objects
   - Box prompts are better for larger objects or when points don't give satisfactory results
   - Combining points and boxes often gives the best results

3. **Multiple Mask Output**: Set `multimask_output=True` to get several alternative mask predictions, then choose the best one.

4. **Automatic Mask Generator Performance**:
   - Decrease `points_per_side` for faster processing
   - Increase `pred_iou_thresh` and `stability_score_thresh` for higher quality masks
   - If you're getting too many small masks, increase `min_mask_region_area`

5. **Memory Optimization**: If you encounter memory issues, especially with the ViT-H model:
   - Use a smaller model like ViT-L or ViT-B
   - Process images in smaller batches
   - Reduce image resolution (but be aware this may affect quality)

Sources: [notebooks/predictor_example.ipynb:30-40](), [notebooks/automatic_mask_generator_example.ipynb:25-30]()

## Visualization Utilities

For displaying masks and prompts in notebooks or applications, you can use these helper functions:

```python
# For displaying masks
def show_mask(mask, ax, random_color=False):
    color = np.random.random(3) if random_color else np.array([30/255, 144/255, 255/255])
    h, w = mask.shape[-2:]
    mask_image = mask.reshape(h, w, 1) * color.reshape(1, 1, -1)
    ax.imshow(mask_image)
    
# For displaying points
def show_points(coords, labels, ax, marker_size=375):
    pos_points = coords[labels==1]
    neg_points = coords[labels==0]
    ax.scatter(pos_points[:, 0], pos_points[:, 1], color='green', marker='*', s=marker_size)
    ax.scatter(neg_points[:, 0], neg_points[:, 1], color='red', marker='*', s=marker_size)
    
# For displaying boxes
def show_box(box, ax):
    x0, y0 = box[0], box[1]
    w, h = box[2] - box[0], box[3] - box[1]
    ax.add_patch(plt.Rectangle((x0, y0), w, h, edgecolor='green', facecolor=(0,0,0,0), lw=2))
```

Sources: [notebooks/predictor_example.ipynb:145-170]()

## SAM Output Format

When working with SAM's output, it's important to understand the mask data format:

### SamPredictor Output

The `predict()` method returns three values:
1. `masks`: A tensor of shape [num_masks, H, W] with boolean values
2. `scores`: A list of prediction confidence scores
3. `logits`: Raw logits that can be used for further refinement

### SamAutomaticMaskGenerator Output

The `generate()` method returns a list of dictionaries, each with:

```python
{
    "segmentation": np.ndarray,  # Binary mask
    "area": int,                 # Area of mask in pixels
    "bbox": [x, y, w, h],        # Bounding box in XYWH format
    "predicted_iou": float,      # Predicted IoU score
    "stability_score": float,    # Mask stability score
    "crop_box": [x, y, w, h],    # Crop box used to generate the mask
    "point_coords": [[x, y]],    # Point coordinates used to generate the mask
}
```

For storing masks in COCO format:

```python
from pycocotools import mask as mask_utils

# Convert mask to RLE format
rle = mask_utils.encode(np.asfortranarray(mask.astype(np.uint8)))
rle["counts"] = rle["counts"].decode("utf-8")  # Convert to string for JSON serialization

# Later, to decode the mask
mask = mask_utils.decode(rle)
```

Sources: [README.md:118-155]()

## Integration with Existing Workflows

```mermaid
flowchart LR
    subgraph "Data Preparation"
        A["Raw Images"] --> B["Preprocessing"]
        B --> C["Input Images"]
    end
    
    subgraph "SAM Processing"
        C --> D["Interactive\nSegmentation\nSamPredictor"]
        C --> E["Automatic\nSegmentation\nSamAutomaticMaskGenerator"]
        D --> F["Selected Masks"]
        E --> G["All Possible Masks"]
    end
    
    subgraph "Downstream Tasks"
        F --> H["Training Data\nPreparation"]
        G --> I["Object Detection"]
        F --> J["Image Editing"]
        G --> K["Scene Understanding"]
    end
```

SAM can be integrated into various computer vision workflows:

1. **Data Annotation**: Use `SamPredictor` to speed up manual annotation of training data
2. **Pre-processing for Other Models**: Use generated masks to isolate objects before further processing
3. **Image Editing**: Extract objects using masks for compositing, removal, or enhancement
4. **Medical Imaging**: Segment anatomical structures with point or box prompts
5. **Robotics**: Identify objects of interest through prompts for pick-and-place operations

Sources: [README.md:20-30]()

## Common Issues and Solutions

1. **Model Loading Errors**:
   - Ensure you're using the correct model type with its matching checkpoint
   - Check that you have enough RAM/VRAM for the model (especially for vit_h)

2. **Slow Performance**:
   - The first prediction is slower due to model initialization
   - Use batched processing when possible
   - Consider using a smaller model or the ONNX export for deployment

3. **Unsatisfactory Masks**:
   - Try different prompt types or combinations
   - Adjust parameters for `SamAutomaticMaskGenerator`
   - Enable `multimask_output` and select the best mask from alternatives

4. **Memory Issues**:
   - Process large images in tiles
   - Use a smaller model variant
   - Reduce batch sizes when processing multiple images

5. **ONNX Export Problems**:
   - Use the latest stable version of PyTorch for export
   - Check compatibility with your target runtime

Sources: [README.md:95-100](), [notebooks/predictor_example.ipynb:40-50](), [notebooks/automatic_mask_generator_example.ipynb:30-40]()

---

