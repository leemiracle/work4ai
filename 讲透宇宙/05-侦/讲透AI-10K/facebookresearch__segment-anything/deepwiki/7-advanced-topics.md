<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/segment-anything · page 7 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [segment_anything/automatic_mask_generator.py](segment_anything/automatic_mask_generator.py)
- [segment_anything/modeling/image_encoder.py](segment_anything/modeling/image_encoder.py)
- [segment_anything/utils/onnx.py](segment_anything/utils/onnx.py)

</details>



This page covers advanced features and customization options for the Segment Anything Model (SAM), focusing on details that allow users to tune the model's behavior for specific use cases. For basic usage, refer to the [Getting Started](#2) page. For details about the core components, see [Core Components](#3).

## 1. Customizing Automatic Mask Generation

The `SamAutomaticMaskGenerator` class provides numerous parameters that can be fine-tuned to control mask generation behavior. Understanding these parameters is crucial for optimizing SAM's performance for specific applications.

```mermaid
flowchart TD
    subgraph "SamAutomaticMaskGenerator Workflow"
        A["Input Image"] --> B["Generate Point Grid"]
        B --> C["Process Points in Batches"]
        C --> D["Filter by Predicted IoU"]
        D --> E["Filter by Stability Score"]
        E --> F["Remove Duplicates via NMS"]
        F --> G["Process Image Crops"] 
        G --> H["Merge Results"]
        H --> I["Remove Small Regions"]
        I --> J["Final Masks"]
    end

    subgraph "Key Parameters"
        P1["points_per_side"] --> B
        P2["points_per_batch"] --> C
        P3["pred_iou_thresh"] --> D
        P4["stability_score_thresh"] --> E
        P5["box_nms_thresh"] --> F
        P6["crop_n_layers"] --> G
        P7["crop_nms_thresh"] --> H
        P8["min_mask_region_area"] --> I
    end
```

Sources: [segment_anything/automatic_mask_generator.py:34-136]()

### 1.1 Point Grid Generation

The automatic mask generator creates a grid of points across the image which are used as prompts:

- `points_per_side`: Controls density of the sampling grid (default: 32)
- `point_grids`: Allows explicit specification of custom point grids

```python
# Example initialization with custom point density
mask_generator = SamAutomaticMaskGenerator(
    model,
    points_per_side=64,  # Denser grid than default
    points_per_batch=64
)
```

Sources: [segment_anything/automatic_mask_generator.py:35-110]()

### 1.2 Mask Quality Filtering

SAM provides two primary methods for filtering mask quality:

| Parameter | Description | Default | Recommended Range |
|-----------|-------------|---------|------------------|
| `pred_iou_thresh` | Minimum predicted IoU for a mask to be kept | 0.88 | 0.80-0.95 |
| `stability_score_thresh` | Minimum stability score (mask consistency under threshold variation) | 0.95 | 0.90-0.97 |
| `stability_score_offset` | Offset for threshold when calculating stability | 1.0 | 0.8-1.2 |

Increasing these thresholds produces fewer but higher-quality masks.

Sources: [segment_anything/automatic_mask_generator.py:42-44](), [segment_anything/automatic_mask_generator.py:295-306]()

### 1.3 Multi-scale Crop Processing

For high-resolution images, SAM can process the image in crops at multiple scales:

```mermaid
flowchart LR
    subgraph "Crop Processing"
        A["Original Image"] --> B["Layer 1 Crops"]
        A --> C["Layer 2 Crops (more crops)"]
        A --> D["Layer N Crops (many crops)"]
        B --> E["Process Each Crop"]
        C --> E
        D --> E
        E --> F["Merge Results with NMS"]
        F --> G["Final Masks"]
    end
```

Key parameters:
- `crop_n_layers`: Number of crop layers (0 = no crops)
- `crop_nms_thresh`: NMS threshold for filtering duplicates between crops
- `crop_overlap_ratio`: Overlap between adjacent crops
- `crop_n_points_downscale_factor`: Reduction factor for point density in deeper layers

Sources: [segment_anything/automatic_mask_generator.py:45-48](), [segment_anything/automatic_mask_generator.py:197-221]()

### 1.4 Post-processing

SAM can clean up small disconnected regions and holes in masks:

- `min_mask_region_area`: Minimum area (in pixels) for mask regions and holes
- `output_mode`: Format for mask output (`binary_mask`, `uncompressed_rle`, or `coco_rle`)

Sources: [segment_anything/automatic_mask_generator.py:50-51](), [segment_anything/automatic_mask_generator.py:166-171](), [segment_anything/automatic_mask_generator.py:323-372]()

## 2. Working with Different Model Sizes

SAM is available in three model sizes, each with different performance and resource requirements.

```mermaid
graph TD
    subgraph "SAM Model Variants"
        A["SAM (Segment Anything Model)"] --> B["ViT-B (Base)"]
        A --> C["ViT-L (Large)"]
        A --> D["ViT-H (Huge)"]
    end

    subgraph "ImageEncoderViT Parameters"
        E["embed_dim"] --> Complexity
        F["depth"] --> Complexity
        G["num_heads"] --> Complexity
        Complexity --> Memory
        Complexity --> Speed
        Complexity --> Quality
    end
```

### 2.1 Model Size Comparison

| Model | Encoder | Parameters | Memory | Inference Speed | Typical Use Cases |
|-------|---------|------------|--------|----------------|------------------|
| ViT-H | 632M params | 636M | High | Slowest | Highest quality segmentation |
| ViT-L | 307M params | 311M | Medium | Medium | Good quality-performance tradeoff |
| ViT-B | 91M params | 94M | Low | Fastest | Resource-constrained environments |

Sources: [segment_anything/modeling/image_encoder.py:16-117]()

### 2.2 Key Architectural Parameters

The Vision Transformer architecture has several parameters that determine model size and capability:

```python
# Example of parameters for different model sizes
ViT_B = {
    "embed_dim": 768,
    "depth": 12,
    "num_heads": 12,
}

ViT_L = {
    "embed_dim": 1024,
    "depth": 24,
    "num_heads": 16,
}

ViT_H = {
    "embed_dim": 1280,
    "depth": 32,
    "num_heads": 16,
}
```

These parameters affect:
- `embed_dim`: Size of the embedding dimension
- `depth`: Number of transformer blocks
- `num_heads`: Number of attention heads

Sources: [segment_anything/modeling/image_encoder.py:16-66]()

### 2.3 Memory Requirements and Optimization

The memory requirements of SAM grow significantly with:
1. Model size (ViT-B, ViT-L, ViT-H)
2. Input image resolution
3. Number of prompts processed simultaneously

For memory-constrained environments:
- Use a smaller model (ViT-B)
- Reduce image size with `ResizeLongestSide`
- Process fewer points per batch in `SamAutomaticMaskGenerator`
- Use ONNX export with optimizations

Sources: [segment_anything/modeling/image_encoder.py:16-117]()

## 3. Advanced ONNX Export Options

The SAM model can be exported to ONNX format for deployment in various environments with specific optimizations.

```mermaid
flowchart TD
    subgraph "ONNX Export Components"
        A["SamOnnxModel"] --> B["Prompt Encoder"]
        A --> C["Mask Decoder"]
        A --> D["Mask Post-processing"]
    end

    subgraph "Export Options"
        E["return_single_mask"] --> A
        F["use_stability_score"] --> A
        G["return_extra_metrics"] --> A
    end

    subgraph "Usage Models"
        H["Separate Image Encoder"] --> I["Pre-computed Embeddings"]
        I --> A
        A --> J["Output Masks"]
    end
```

Sources: [segment_anything/utils/onnx.py:17-144]()

### 3.1 Customizing the ONNX Model

When exporting SAM to ONNX, several options are available to customize the model's behavior:

| Option | Description | Use Case |
|--------|-------------|----------|
| `return_single_mask` | Returns only the best mask instead of all mask candidates | Interactive applications |
| `use_stability_score` | Uses stability score instead of IoU prediction for ranking | Applications requiring more stable masks |
| `return_extra_metrics` | Returns additional metrics such as stability scores and areas | Advanced filtering workflows |

Sources: [segment_anything/utils/onnx.py:25-39](), [segment_anything/utils/onnx.py:107-144]()

### 3.2 Model Splitting for Efficiency

A key optimization is separating the image encoder from the rest of the model:

1. **Pre-computation**: The image encoder is computationally intensive but only needs to run once per image
2. **Interactive use**: The prompt encoder and mask decoder run for each user interaction
3. **Reduced latency**: This split architecture significantly improves responsiveness in interactive applications

Sources: [segment_anything/utils/onnx.py:107-126]()

### 3.3 Mask Selection and Post-processing

The ONNX export includes advanced mask selection and post-processing capabilities:

- Automatic selection of the best mask based on various metrics
- Mask upscaling to the original image dimensions
- Resolution handling and interpolation

Sources: [segment_anything/utils/onnx.py:76-106]()

## 4. Batch Processing Strategies

For applications that need to process multiple prompts or images efficiently, several batching strategies can be employed.

```mermaid
flowchart TD
    subgraph "Point Batch Processing"
        A["All Points"] --> B["Batch 1"]
        A --> C["Batch 2"]
        A --> D["Batch N"]
        B --> E["Process Batch"]
        C --> E
        D --> E
        E --> F["Merge Results"]
    end

    subgraph "Image Crop Batch Processing"
        G["Full Image"] --> H["Crop 1"]
        G --> I["Crop 2"]
        G --> J["Crop N"]
        H --> K["Process Crops"]
        I --> K
        J --> K
        K --> L["Combine Results"]
    end
```

Sources: [segment_anything/automatic_mask_generator.py:242-248](), [segment_anything/automatic_mask_generator.py:197-221]()

### 4.1 Processing Points in Batches

The `SamAutomaticMaskGenerator` processes points in batches to improve efficiency:

```python
# Relevant code from automatic_mask_generator.py
for (points,) in batch_iterator(self.points_per_batch, points_for_image):
    batch_data = self._process_batch(points, cropped_im_size, crop_box, orig_size)
    data.cat(batch_data)
```

The `points_per_batch` parameter controls the number of points processed simultaneously and can be adjusted based on available GPU memory.

Sources: [segment_anything/automatic_mask_generator.py:242-248]()

### 4.2 Processing Image Crops

For high-resolution images, processing in crops can be more memory-efficient:

1. The image is divided into overlapping crops
2. Each crop is processed independently
3. Results are merged with non-maximum suppression (NMS)

The crop processing pipeline allows handling images of arbitrary size with limited memory.

Sources: [segment_anything/automatic_mask_generator.py:197-221](), [segment_anything/automatic_mask_generator.py:225-263]()

## 5. Advanced Prompt Engineering

Effective use of SAM requires understanding how to optimize prompts for different scenarios.

```mermaid
flowchart TD
    subgraph "Prompt Types"
        A["Points"] --> D["SAM Model"]
        B["Boxes"] --> D
        C["Masks"] --> D
        D --> E["Segmentation Masks"]
    end

    subgraph "Point Prompt Strategies"
        F["Center Points"] --> G["Object Detection"]
        H["Boundary Points"] --> I["Refining Boundaries"]
        J["Foreground/Background Points"] --> K["Disambiguation"]
    end
```

### 5.1 Strategic Point Placement

Points can be strategically placed to improve segmentation quality:

- **Center points** (label=1): Most effective for well-defined objects
- **Boundary points** (label=1): Help define the extent of ambiguous objects
- **Background points** (label=0): Useful to exclude specific areas from a mask
- **Multiple points**: Can be used to refine complex shapes

### 5.2 Combining Different Prompt Types

For complex segmentation tasks, combining different prompt types can yield better results:

1. Use a box prompt to define the rough region of interest
2. Add point prompts to refine the segmentation within the box
3. For iterative refinement, use previous mask outputs as mask prompts

### 5.3 Prompt Density Considerations

When using the automatic mask generator, the density of prompts affects the quality and number of masks:

- Higher `points_per_side` values produce more masks and capture more details
- Lower values are more efficient but may miss smaller objects
- For large images, using crops with appropriate point density settings is more effective than simply increasing global point density

Sources: [segment_anything/automatic_mask_generator.py:98-110]()

## 6. Dealing with Large Images

Processing high-resolution images presents specific challenges that can be addressed with advanced techniques.

```mermaid
flowchart TD
    subgraph "Large Image Strategies"
        A["High Resolution Image"] --> B["Resize"]
        A --> C["Crop Processing"]
        B --> D["Single Pass"] --> F["Upscale Masks"]
        C --> E["Multi-scale Processing"] --> G["Merge Results"]
        F --> H["Final Masks"]
        G --> H
    end
```

### 6.1 Multi-scale Processing

For detailed segmentation of large images, multi-scale processing is effective:

- Use `crop_n_layers > 0` to process the image at multiple scales
- Smaller crops capture fine details, while larger areas provide context
- Set `crop_overlap_ratio` appropriately to ensure objects at crop boundaries are properly segmented

Sources: [segment_anything/automatic_mask_generator.py:45-48](), [segment_anything/automatic_mask_generator.py:197-221]()

### 6.2 Memory Optimization Techniques

Several techniques can be used to optimize memory usage:

1. Process points in smaller batches (`points_per_batch`)
2. Use crop-based processing (`crop_n_layers`)
3. Resize the input image while maintaining aspect ratio
4. Use ONNX export with the image encoder separated
5. Consider using a smaller model variant (ViT-B or ViT-L)

Sources: [segment_anything/automatic_mask_generator.py:65-66]()

### 6.3 Handling Objects at Crop Boundaries

When using crops, objects at boundaries require special handling:

- The `crop_overlap_ratio` parameter controls overlap between adjacent crops
- Higher overlap values increase the chance of capturing whole objects
- The mask generator automatically filters masks that touch crop boundaries to avoid truncated objects

Sources: [segment_anything/automatic_mask_generator.py:47](), [segment_anything/automatic_mask_generator.py:312-314]()

## 7. Fine-tuning SAM for Specific Domains

While SAM is designed as a foundation model, it can be optimized for specific domains through prompt engineering and parameter tuning.

### 7.1 Domain-specific Parameter Sets

Different domains may benefit from different parameter settings:

| Domain | Recommended Parameters | Rationale |
|--------|------------------------|-----------|
| Medical Imaging | Higher `stability_score_thresh`, lower `pred_iou_thresh` | Prioritize stability in organ/lesion masks |
| Aerial/Satellite | Higher `points_per_side`, higher `crop_n_layers` | Capture small objects and handle large images |
| Document Analysis | Lower `stability_score_thresh`, higher `min_mask_region_area` | Capture text blocks while avoiding noise |
| Industrial Inspection | Higher `pred_iou_thresh`, lower `crop_overlap_ratio` | Focus on precision of defect boundaries |

Sources: [segment_anything/automatic_mask_generator.py:42-51]()

### 7.2 Post-Processing for Domain Adaptation

Domain-specific post-processing can significantly improve results:

- Use `min_mask_region_area` to filter out noise or artifacts
- Apply the `postprocess_small_regions` method to clean up disconnected regions and holes
- Implement custom filtering based on mask shape, size, or location for domain-specific requirements

Sources: [segment_anything/automatic_mask_generator.py:323-372]()

## Summary

This page covered advanced topics for using the Segment Anything Model, including:

1. Customizing automatic mask generation parameters
2. Working with different model sizes and their trade-offs
3. Advanced ONNX export options for efficient deployment
4. Batch processing strategies for points and image crops
5. Advanced prompt engineering techniques
6. Strategies for handling large images
7. Domain-specific fine-tuning approaches

For more specific details on customizing mask generation parameters, see [Customizing Mask Generation](#7.1). For further information about model size selection, refer to [Working with Different Model Sizes](#7.2).

---

