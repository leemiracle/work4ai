<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/detectron2 · page 6 Visualization · fetched 2026-11-19 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/quick_schedules/panoptic_fpn_R_50_training_acc_test.yaml](configs/quick_schedules/panoptic_fpn_R_50_training_acc_test.yaml)
- [demo/demo.py](demo/demo.py)
- [demo/predictor.py](demo/predictor.py)
- [detectron2/utils/colormap.py](detectron2/utils/colormap.py)
- [detectron2/utils/video_visualizer.py](detectron2/utils/video_visualizer.py)
- [detectron2/utils/visualizer.py](detectron2/utils/visualizer.py)
- [tests/test_visualizer.py](tests/test_visualizer.py)

</details>



## Purpose and Scope

This page documents Detectron2's visualization system, which provides tools for rendering detection, segmentation, and other computer vision results on images and videos. The visualization system is designed for high-quality rendering rather than real-time performance, making it suitable for result inspection, demonstration, and publication.

For information about running inference to generate predictions, see [Getting Started](#1.2). For evaluation metrics computation without visualization, see [Evaluation](#5).

## Overview

The visualization system consists of three primary layers:

1. **Low-level rendering** - `Visualizer` class provides primitive drawing functions and high-level wrappers for different prediction types
2. **Video support** - `VideoVisualizer` extends visualization with instance tracking across frames
3. **Demo utilities** - `VisualizationDemo` combines prediction and visualization for easy deployment

```mermaid
graph TB
    subgraph "Input Data"
        Image["Input Image<br/>(numpy array)"]
        Predictions["Model Predictions<br/>(Instances, tensors)"]
        Metadata["MetadataCatalog<br/>(class names, colors)"]
    end
    
    subgraph "Core Visualization"
        Visualizer["Visualizer<br/>detectron2.utils.visualizer"]
        VisImage["VisImage<br/>matplotlib backend"]
        ColorMode["ColorMode enum<br/>IMAGE, SEGMENTATION, IMAGE_BW"]
        GenericMask["GenericMask<br/>polygon/mask conversion"]
    end
    
    subgraph "Video Extensions"
        VideoVisualizer["VideoVisualizer<br/>frame-to-frame tracking"]
        DetectedInstance["_DetectedInstance<br/>instance state"]
    end
    
    subgraph "High-Level API"
        VisualizationDemo["VisualizationDemo<br/>demo.predictor"]
        DefaultPredictor["DefaultPredictor"]
    end
    
    subgraph "Output"
        RenderedImage["Rendered Image<br/>(numpy array)"]
        VideoFrames["Video Frames"]
    end
    
    Image --> Visualizer
    Predictions --> Visualizer
    Metadata --> Visualizer
    
    Visualizer --> VisImage
    Visualizer --> GenericMask
    ColorMode --> Visualizer
    
    Image --> VideoVisualizer
    Predictions --> VideoVisualizer
    VideoVisualizer --> DetectedInstance
    VideoVisualizer --> Visualizer
    
    VisualizationDemo --> DefaultPredictor
    VisualizationDemo --> Visualizer
    VisualizationDemo --> VideoVisualizer
    
    VisImage --> RenderedImage
    VideoVisualizer --> VideoFrames
```

**Sources:** [detectron2/utils/visualizer.py:1-1500](), [detectron2/utils/video_visualizer.py:1-288](), [demo/predictor.py:1-221]()

## Core Classes

### Visualizer

The `Visualizer` class is the main entry point for rendering detection and segmentation results. It maintains a matplotlib figure internally and provides both primitive drawing functions and high-level wrappers.

| Component | Type | Purpose |
|-----------|------|---------|
| `Visualizer` | Class | Main visualization engine for single images |
| `VisImage` | Class | Wrapper around matplotlib figure and canvas |
| `ColorMode` | Enum | Defines visualization color schemes |
| `GenericMask` | Class | Unified mask representation (polygons/binary masks) |
| `_PanopticPrediction` | Class | Processes panoptic segmentation format |

**Key initialization parameters:**

```python
Visualizer(
    img_rgb,              # numpy array (H, W, 3) in [0, 255]
    metadata=None,        # MetadataCatalog with class names, colors
    scale=1.0,           # output image scaling factor
    instance_mode=ColorMode.IMAGE,  # visualization mode
    font_size_scale=1.0  # text size scaling
)
```

**Sources:** [detectron2/utils/visualizer.py:331-386](), [detectron2/utils/visualizer.py:257-329]()

### ColorMode Options

The `ColorMode` enum defines three visualization styles:

| Mode | Value | Description |
|------|-------|-------------|
| `IMAGE` | 0 | Random colors per instance, low opacity overlays |
| `SEGMENTATION` | 1 | Class-consistent colors from metadata, high opacity |
| `IMAGE_BW` | 2 | Grayscale background, colored masks (instance masks only) |

```mermaid
graph LR
    subgraph "ColorMode.IMAGE"
        IMG_IN["Color Image"]
        IMG_MASKS["Random Colors<br/>Alpha=0.5"]
        IMG_OUT["Blended Output"]
        IMG_IN --> IMG_MASKS --> IMG_OUT
    end
    
    subgraph "ColorMode.SEGMENTATION"
        SEG_IN["Color Image"]
        SEG_MASKS["Class Colors<br/>Alpha=0.8"]
        SEG_OUT["High-contrast Output"]
        SEG_IN --> SEG_MASKS --> SEG_OUT
    end
    
    subgraph "ColorMode.IMAGE_BW"
        BW_IN["Grayscale Background"]
        BW_MASKS["Colored Masks<br/>Alpha=0.3"]
        BW_OUT["Focus on Masks"]
        BW_IN --> BW_MASKS --> BW_OUT
    end
```

**Sources:** [detectron2/utils/visualizer.py:36-57](), [detectron2/utils/visualizer.py:413-436]()

## High-Level Drawing Methods

### Drawing Instance Predictions

The `draw_instance_predictions` method handles `Instances` objects containing detection/segmentation results:

```python
output = visualizer.draw_instance_predictions(predictions)
# predictions: Instances with fields:
#   - pred_boxes: Boxes or RotatedBoxes
#   - pred_classes: tensor of class ids
#   - scores: tensor of confidence scores
#   - pred_masks: tensor of binary masks (optional)
#   - pred_keypoints: tensor of keypoints (optional)
```

**Processing flow:**

```mermaid
graph TD
    Input["Instances<br/>pred_boxes, pred_classes, scores, pred_masks"]
    
    ExtractBoxes["Extract Boxes<br/>convert to numpy"]
    ExtractMasks["Convert Masks<br/>wrap in GenericMask"]
    CreateLabels["Create Text Labels<br/>_create_text_labels"]
    DetermineColors["Determine Colors<br/>based on ColorMode"]
    
    CheckBW{"ColorMode<br/>== IMAGE_BW?"}
    GrayscaleConv["Convert to Grayscale<br/>_create_grayscale_image"]
    
    OverlayInstances["overlay_instances<br/>draw masks, boxes, labels"]
    
    Output["VisImage<br/>rendered result"]
    
    Input --> ExtractBoxes
    Input --> ExtractMasks
    Input --> CreateLabels
    Input --> DetermineColors
    
    ExtractBoxes --> CheckBW
    ExtractMasks --> CheckBW
    CreateLabels --> CheckBW
    DetermineColors --> CheckBW
    
    CheckBW -->|Yes| GrayscaleConv
    CheckBW -->|No| OverlayInstances
    GrayscaleConv --> OverlayInstances
    
    OverlayInstances --> Output
```

**Sources:** [detectron2/utils/visualizer.py:387-446]()

### Drawing Semantic Segmentation

The `draw_sem_seg` method renders semantic segmentation maps:

```python
output = visualizer.draw_sem_seg(
    sem_seg,              # (H, W) tensor/array of class labels
    area_threshold=None,  # filter small segments
    alpha=0.8,           # opacity
    draw_text=True,      # show class names
    edge_color=_OFF_WHITE
)
```

The method processes each semantic class separately, rendering masks sorted by area (largest first).

**Sources:** [detectron2/utils/visualizer.py:448-491]()

### Drawing Panoptic Segmentation

The `draw_panoptic_seg` (alias `draw_panoptic_seg_predictions`) method handles panoptic segmentation:

```python
output = visualizer.draw_panoptic_seg(
    panoptic_seg,    # (H, W) tensor of segment ids
    segments_info,   # list[dict] with 'id', 'category_id', 'isthing'
    area_threshold=None,
    alpha=0.7
)
```

The method uses `_PanopticPrediction` to unify different panoptic formats and renders stuff classes first, then thing instances.

**Sources:** [detectron2/utils/visualizer.py:492-557](), [detectron2/utils/visualizer.py:155-228]()

### Drawing Dataset Annotations

The `draw_dataset_dict` method visualizes annotations in Detectron2's dataset format:

```python
output = visualizer.draw_dataset_dict(dic)
# dic: dataset dict with fields:
#   - annotations: list of annotation dicts
#   - sem_seg / sem_seg_file_name: semantic segmentation
#   - pan_seg / pan_seg_file_name: panoptic segmentation
```

This method is useful for visualizing ground truth annotations during dataset inspection.

**Sources:** [detectron2/utils/visualizer.py:558-628]()

## Primitive Drawing Functions

The `Visualizer` class provides low-level drawing primitives that can be used for custom visualizations:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `draw_text` | Render text on image | `text, position, font_size, color, horizontal_alignment, rotation` |
| `draw_box` | Draw bounding box | `box_coord (x0,y0,x1,y1), alpha, edge_color, line_style` |
| `draw_rotated_box_with_label` | Draw oriented box | `rotated_box (cx,cy,w,h,angle), edge_color, label` |
| `draw_circle` | Draw circle marker | `circle_coord (x,y), color, radius` |
| `draw_line` | Draw line segment | `x_data, y_data, color, linestyle, linewidth` |
| `draw_binary_mask` | Draw binary mask | `binary_mask, color, edge_color, text, alpha, area_threshold` |
| `draw_soft_mask` | Draw soft/probabilistic mask | `soft_mask, color, edge_color, text, alpha` |
| `draw_polygon` | Draw polygon outline | `segment (Nx2 array), color, edge_color, alpha` |

**Example primitive usage:**

```python
visualizer = Visualizer(img)
visualizer.draw_box([10, 10, 100, 100], edge_color="red")
visualizer.draw_text("Object", (10, 10), color="green")
output = visualizer.output.get_image()
```

**Sources:** [detectron2/utils/visualizer.py:872-1142]()

## Video Visualization

### VideoVisualizer Class

The `VideoVisualizer` class extends visualization for video sequences by maintaining instance identity across frames through color tracking:

```python
video_visualizer = VideoVisualizer(
    metadata,                    # MetadataCatalog
    instance_mode=ColorMode.IMAGE
)
```

**Key features:**

1. **Instance tracking** - Assigns consistent colors to the same object across frames
2. **TTL mechanism** - Maintains instance state for several frames even if temporarily occluded
3. **Color pool management** - Reuses colors when instances disappear

```mermaid
graph TD
    Frame1["Frame 1<br/>Predictions"]
    Frame2["Frame 2<br/>Predictions"]
    Frame3["Frame 3<br/>Predictions"]
    
    Track1["Track Instances<br/>_assign_colors"]
    Track2["Track Instances<br/>_assign_colors"]
    Track3["Track Instances<br/>_assign_colors"]
    
    State1["_old_instances<br/>store state"]
    State2["_old_instances<br/>update state"]
    State3["_old_instances<br/>update state"]
    
    IOU1["Compute IoU<br/>match instances"]
    IOU2["Compute IoU<br/>match instances"]
    
    Color1["Assign Colors<br/>new=random, matched=preserved"]
    Color2["Assign Colors<br/>new=random, matched=preserved"]
    Color3["Assign Colors<br/>new=random, matched=preserved"]
    
    Frame1 --> Track1
    Track1 --> State1
    Track1 --> Color1
    
    Frame2 --> Track2
    State1 --> IOU1
    Track2 --> IOU1
    IOU1 --> Color2
    Color2 --> State2
    
    Frame3 --> Track3
    State2 --> IOU2
    Track3 --> IOU2
    IOU2 --> Color3
    Color3 --> State3
```

**Instance matching logic:**

1. Compute IoU between current and previous instances (using masks or boxes)
2. Match instances with IoU > threshold (0.5 for masks, 0.6 for boxes)
3. Transfer colors from matched previous instances
4. Assign random colors to new instances
5. Keep unmatched instances in state with decremented TTL

**Sources:** [detectron2/utils/video_visualizer.py:41-288](), [detectron2/utils/video_visualizer.py:211-267]()

### Video Drawing Methods

`VideoVisualizer` provides similar high-level methods adapted for video:

| Method | Purpose | Differences from Visualizer |
|--------|---------|----------------------------|
| `draw_instance_predictions` | Draw instances on video frame | Maintains color consistency across frames |
| `draw_sem_seg` | Draw semantic segmentation | Delegates to base `Visualizer` |
| `draw_panoptic_seg_predictions` | Draw panoptic segmentation | Tracks instance colors |

**Sources:** [detectron2/utils/video_visualizer.py:59-209]()

## VisualizationDemo

The `VisualizationDemo` class provides a high-level interface combining prediction and visualization:

```python
demo = VisualizationDemo(
    cfg,                          # config with model and dataset info
    instance_mode=ColorMode.IMAGE,
    parallel=False                # use AsyncPredictor for speedup
)
```

### Single Image Inference

```python
predictions, vis_output = demo.run_on_image(image)
# Returns:
#   predictions: dict with 'instances', 'sem_seg', or 'panoptic_seg'
#   vis_output: VisImage with rendered result
```

**Processing flow:**

```mermaid
graph LR
    Input["BGR Image<br/>OpenCV format"]
    
    Predict["DefaultPredictor<br/>or AsyncPredictor"]
    
    Convert["Convert to RGB"]
    
    CheckType{"Prediction<br/>Type"}
    
    DrawPanoptic["draw_panoptic_seg_predictions"]
    DrawSemSeg["draw_sem_seg"]
    DrawInstance["draw_instance_predictions"]
    
    Output["predictions dict<br/>VisImage"]
    
    Input --> Predict
    Predict --> Convert
    Convert --> CheckType
    
    CheckType -->|panoptic_seg| DrawPanoptic
    CheckType -->|sem_seg| DrawSemSeg
    CheckType -->|instances| DrawInstance
    
    DrawPanoptic --> Output
    DrawSemSeg --> Output
    DrawInstance --> Output
```

**Sources:** [demo/predictor.py:37-66]()

### Video Processing

```python
for vis_frame in demo.run_on_video(video):
    # vis_frame: BGR numpy array ready for display/writing
    cv2.imshow("window", vis_frame)
```

The video processing uses `VideoVisualizer` for consistent instance coloring and supports both synchronous and parallel (multi-GPU) prediction.

**Sources:** [demo/predictor.py:76-129](), [demo/predictor.py:132-221]()

## GenericMask

The `GenericMask` class provides a unified interface for different mask representations:

**Supported input formats:**

1. **RLE dictionary** - COCO-style run-length encoding
2. **Polygon list** - List of polygons, each as flattened array `[x0,y0,x1,y1,...]`
3. **Binary mask** - Numpy array of shape `(H, W)`

**Lazy conversion:**

```mermaid
graph TD
    Input{"Input Type"}
    
    RLE["RLE Dict<br/>_mask set"]
    Polygon["Polygon List<br/>_polygons set"]
    Binary["Binary Array<br/>_mask set"]
    
    GetMask["mask property<br/>requested"]
    GetPoly["polygons property<br/>requested"]
    
    RLE2Mask["mask_util.decode"]
    Poly2Mask["polygons_to_mask<br/>mask_util.frPyObjects"]
    Mask2Poly["mask_to_polygons<br/>cv2.findContours"]
    
    Input -->|RLE| RLE
    Input -->|list| Polygon
    Input -->|ndarray| Binary
    
    RLE --> GetMask
    Binary --> GetMask
    Polygon --> GetMask
    
    RLE --> GetPoly
    Binary --> GetPoly
    Polygon --> GetPoly
    
    GetMask -->|from RLE| RLE2Mask
    GetMask -->|from polygons| Poly2Mask
    
    GetPoly -->|from mask| Mask2Poly
```

**Key methods:**

- `mask` property: Returns binary mask, converting from polygons if needed
- `polygons` property: Returns polygon list, converting from mask if needed
- `has_holes` property: Detects if mask contains holes
- `area()`: Computes mask area
- `bbox()`: Computes bounding box

**Sources:** [detectron2/utils/visualizer.py:59-153]()

## Usage Patterns

### Basic Instance Visualization

```python
from detectron2.utils.visualizer import Visualizer
from detectron2.data import MetadataCatalog

# Setup
img = cv2.imread("image.jpg")[:, :, ::-1]  # BGR to RGB
metadata = MetadataCatalog.get("coco_2017_train")
visualizer = Visualizer(img, metadata, scale=1.2)

# Draw predictions
instances = model(img)["instances"]
output = visualizer.draw_instance_predictions(instances)

# Get result
result = output.get_image()
# or save directly
output.save("output.png")
```

**Sources:** [tests/test_visualizer.py:115-128]()

### Custom Drawing

```python
visualizer = Visualizer(img, metadata)

# Draw custom annotations
for box, label in zip(boxes, labels):
    visualizer.draw_box(box, edge_color="red")
    visualizer.draw_text(label, (box[0], box[1]), color="white")

for mask in masks:
    visualizer.draw_binary_mask(mask, color="blue", alpha=0.5)

output = visualizer.output.get_image()
```

**Sources:** [detectron2/utils/visualizer.py:629-769]()

### Video Demo

```python
from demo.predictor import VisualizationDemo
from detectron2.config import get_cfg

cfg = get_cfg()
cfg.merge_from_file("config.yaml")
cfg.MODEL.WEIGHTS = "model.pth"

demo = VisualizationDemo(cfg, instance_mode=ColorMode.IMAGE)

video = cv2.VideoCapture("input.mp4")
for vis_frame in demo.run_on_video(video):
    cv2.imshow("Demo", vis_frame)
    if cv2.waitKey(1) == 27:  # ESC
        break
```

**Sources:** [demo/demo.py:138-148]()

### Dataset Annotation Visualization

```python
from detectron2.data import DatasetCatalog

# Get dataset dicts
dataset_dicts = DatasetCatalog.get("my_dataset")

for d in dataset_dicts:
    img = cv2.imread(d["file_name"])[:, :, ::-1]
    visualizer = Visualizer(img, metadata)
    vis = visualizer.draw_dataset_dict(d)
    vis.save(f"vis_{d['image_id']}.png")
```

**Sources:** [detectron2/utils/visualizer.py:558-628](), [tests/test_visualizer.py:39-67]()

## Implementation Details

### Matplotlib Backend

`VisImage` wraps a matplotlib figure with the Agg backend for rendering:

- **Figure setup** - Creates frameless figure with exact pixel dimensions
- **Canvas** - Uses `FigureCanvasAgg` for fast rasterization
- **Image retrieval** - `get_image()` renders to buffer and returns numpy array

**Sources:** [detectron2/utils/visualizer.py:257-329]()

### Text Label Generation

The `_create_text_labels` helper function creates formatted labels:

```python
labels = _create_text_labels(
    classes=[0, 1, 2],           # class indices
    scores=[0.95, 0.87, 0.92],  # confidence scores
    class_names=["person", "car", "dog"],
    is_crowd=[False, False, True]
)
# Returns: ["person 95%", "car 87%", "dog 92%|crowd"]
```

**Sources:** [detectron2/utils/visualizer.py:230-254]()

### Color Assignment

Color selection follows these rules:

1. **COLOR mode=IMAGE**: Random color per instance via `random_color()`
2. **COLOR mode=SEGMENTATION**: Class-consistent colors from `metadata.thing_colors` with optional jittering
3. **Assigned colors**: Caller can provide explicit color list

The `_jitter` method adds small random variations to class colors to distinguish instances.

**Sources:** [detectron2/utils/visualizer.py:413-426](), [detectron2/utils/colormap.py:112-126]()

### Rendering Optimizations

Several heuristics improve visual quality:

| Heuristic | Purpose | Implementation |
|-----------|---------|----------------|
| Area-based sorting | Render large objects first | Sort by box/mask area descending |
| Small object handling | Avoid label occlusion | Move text to side for objects < 1000px² |
| Font size scaling | Readable text | Scale based on object height ratio |
| Edge color enhancement | Visible boundaries | Brighten colors for better contrast |
| Polygon hole detection | Proper mask rendering | Use `cv2.RETR_CCOMP` to detect holes |

**Sources:** [detectron2/utils/visualizer.py:694-762](), [detectron2/utils/visualizer.py:119-136]()

## Command-Line Demo

The `demo/demo.py` script provides a complete command-line interface:

```bash
python demo/demo.py \
  --config-file configs/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml \
  --input image1.jpg image2.jpg \
  --output output_dir/ \
  --confidence-threshold 0.5 \
  --opts MODEL.WEIGHTS detectron2://COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x/137849600/model_final_f10217.pkl
```

**Supported input modes:**

- `--input`: Image files or glob patterns
- `--video-input`: Video file
- `--webcam`: Live webcam feed

**Sources:** [demo/demo.py:1-195]()

---

