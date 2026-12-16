<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/OmniParser · page 5 Usage Guides · fetched 2026-11-19 -->

# Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [imgs/demo_image.jpg](imgs/demo_image.jpg)
- [imgs/demo_image_som.jpg](imgs/demo_image_som.jpg)
- [imgs/mobile.png](imgs/mobile.png)

</details>



This document provides practical guidance for using OmniParser and OmniTool systems through their various interfaces. It covers the available entry points, common workflows, configuration options, and expected outputs for different use cases.

For detailed step-by-step tutorials, see:
- [Quick Start with Demo Notebook](#5.1) for programmatic exploration
- [Using the Simple Gradio Demo](#5.2) for basic web-based parsing
- [Running OmniTool Agents](#5.3) for autonomous agent execution

For installation instructions before using these interfaces, see [Installation and Setup](#4).

## Available Usage Interfaces

The repository provides four distinct entry points, each suited for different use cases and levels of complexity:

```mermaid
graph TB
    User[User]
    
    subgraph "Entry Points"
        DemoNB["demo.ipynb<br/>Jupyter Notebook"]
        GradioDemo["gradio_demo.py<br/>Simple Web UI"]
        AppOriginal["app.py<br/>Agent UI (Basic)"]
        AppNew["app_new.py<br/>Agent UI (Advanced)"]
    end
    
    subgraph "Use Cases"
        UC1["Programmatic Exploration<br/>Research & Development"]
        UC2["Quick Screen Parsing<br/>Single Image Analysis"]
        UC3["Basic Automation<br/>Multi-turn Tasks"]
        UC4["Advanced Automation<br/>Planning & Logging"]
    end
    
    subgraph "Requirements"
        R1["Local Models Only"]
        R2["Local Models Only"]
        R3["+ OmniParser Server<br/>+ Windows Host<br/>+ OmniBox VM"]
        R4["+ OmniParser Server<br/>+ Windows Host<br/>+ OmniBox VM"]
    end
    
    User --> DemoNB --> UC1 --> R1
    User --> GradioDemo --> UC2 --> R2
    User --> AppOriginal --> UC3 --> R3
    User --> AppNew --> UC4 --> R4
```

**Sources:** [demo.ipynb:1-132](), [gradio_demo.py:1-96](), High-Level System Architecture Diagrams (Diagram 5)

### Interface Comparison Matrix

| Interface | Primary Purpose | Model Loading | Backend Services | Trajectory Logging | File Management |
|-----------|----------------|---------------|------------------|-------------------|-----------------|
| `demo.ipynb` | Research, experimentation | Manual in notebook | None required | No | No |
| `gradio_demo.py` | Quick parsing demo | Auto at startup | None required | No | No |
| `app.py` | Basic agent tasks | Via API server | All required | No | No |
| `app_new.py` | Production agent use | Via API server | All required | Yes | Yes |

**Sources:** [demo.ipynb:16-27](), [gradio_demo.py:15-17](), High-Level System Architecture Diagrams (Diagram 5)

## Common Configuration Options

### Model Parameters

All interfaces support these core OmniParser configuration parameters:

```mermaid
graph LR
    subgraph "Detection Stage"
        BoxThresh["BOX_TRESHOLD<br/>Default: 0.05"]
        IoU["iou_threshold<br/>Default: 0.1"]
        ImgSz["imgsz<br/>Default: 640"]
    end
    
    subgraph "OCR Stage"
        UsePaddle["use_paddleocr<br/>Default: True"]
        TextThresh["text_threshold<br/>Default: 0.9"]
        Paragraph["paragraph<br/>Default: False"]
    end
    
    subgraph "Caption Stage"
        ModelName["model_name<br/>florence2 or blip2"]
        BatchSize["batch_size<br/>Default: 128"]
        LocalSem["use_local_semantics<br/>Default: True"]
    end
    
    BoxThresh --> Detection["Icon Detection<br/>YOLO Model"]
    IoU --> Detection
    ImgSz --> Detection
    
    UsePaddle --> OCR["Text Extraction<br/>PaddleOCR/EasyOCR"]
    TextThresh --> OCR
    Paragraph --> OCR
    
    ModelName --> Caption["Element Captioning<br/>Florence2/BLIP2"]
    BatchSize --> Caption
    LocalSem --> Caption
```

**Sources:** [gradio_demo.py:68-76](), [demo.ipynb:115-131]()

#### Parameter Descriptions

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `BOX_TRESHOLD` | float | 0.01-1.0 | Minimum confidence for bounding box detection. Lower = more detections, more false positives |
| `iou_threshold` | float | 0.01-1.0 | Intersection over Union threshold for overlap removal. Lower = more aggressive filtering |
| `imgsz` | int | 640-1920 | Input image size for YOLO model. Higher = better accuracy, slower inference |
| `use_paddleocr` | bool | - | Use PaddleOCR (True) vs EasyOCR (False) for text extraction |
| `text_threshold` | float | 0.0-1.0 | Minimum confidence for OCR text detection |
| `use_local_semantics` | bool | - | Enable local semantic enhancement for icon descriptions |
| `batch_size` | int | 1-256 | Batch size for caption model inference |

**Sources:** [gradio_demo.py:35-59](), [demo.ipynb:96-131]()

## Output Formats

All interfaces produce three primary outputs from the OmniParser pipeline:

```mermaid
graph TB
    Input["Input Screenshot<br/>PIL Image"]
    
    subgraph "Processing Pipeline"
        Detect["get_yolo_model<br/>Icon Detection"]
        OCR["check_ocr_box<br/>Text Extraction"]
        Caption["get_som_labeled_img<br/>Captioning + Visualization"]
    end
    
    subgraph "Outputs"
        SoM["Set-of-Mark Image<br/>Base64 encoded PNG<br/>Numbered bounding boxes"]
        Coords["Label Coordinates<br/>List of [x1,y1,x2,y2] in ratio"]
        Content["Parsed Content List<br/>JSON/Dict per element"]
    end
    
    Input --> Detect
    Input --> OCR
    Detect --> Caption
    OCR --> Caption
    Caption --> SoM
    Caption --> Coords
    Caption --> Content
```

**Sources:** [gradio_demo.py:35-59](), [demo.ipynb:130-131](), [util/utils.py]() (referenced)

### Output Structure Example

```python
# Example parsed_content_list structure
[
    {
        'label': 0,
        'type': 'icon',
        'description': 'file explorer icon',
        'coordinates': [0.125, 0.250, 0.175, 0.300],  # [x1, y1, x2, y2] normalized
        'ocr_text': None
    },
    {
        'label': 1,
        'type': 'text',
        'description': 'button',
        'coordinates': [0.450, 0.100, 0.550, 0.125],
        'ocr_text': 'Submit'
    },
    # ... additional elements
]
```

**Sources:** [demo.ipynb:57](), [gradio_demo.py:57-58]()

## Basic Usage Workflows

### Workflow 1: Single Image Parsing (Standalone)

This workflow uses only local models without backend services:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "demo.ipynb or<br/>gradio_demo.py"
    participant YOLO as "get_yolo_model<br/>Icon Detector"
    participant OCR as "check_ocr_box<br/>Text Extractor"
    participant Caption as "get_som_labeled_img<br/>Captioner"
    
    User->>Interface: Upload image
    Interface->>YOLO: Load model from weights/icon_detect/
    Interface->>Caption: Load model from weights/icon_caption_florence/
    User->>Interface: Configure parameters<br/>(threshold, OCR, etc)
    Interface->>OCR: Extract text boxes
    OCR-->>Interface: text, ocr_bbox
    Interface->>YOLO: Detect UI elements
    YOLO-->>Interface: bounding boxes
    Interface->>Caption: Generate descriptions
    Caption-->>User: SoM image + coordinates + parsed list
```

**Sources:** [demo.ipynb:16-131](), [gradio_demo.py:10-59]()

**Key Functions:**
- `get_yolo_model(model_path)` - Load icon detection model
- `get_caption_model_processor(model_name, model_name_or_path, device)` - Load captioning model
- `check_ocr_box(image, ...)` - Perform OCR extraction
- `get_som_labeled_img(image, yolo_model, ...)` - Main parsing function

**Sources:** [util/utils.py]() (imported), [demo.ipynb:17](), [gradio_demo.py:11]()

### Workflow 2: Agent-Based Automation (Full System)

This workflow requires all backend services running:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "app.py/app_new.py<br/>Gradio Interface"
    participant Loop as "sampling_loop_sync<br/>Control Loop"
    participant Parser as "OmniParser Server<br/>:8000 /parse/"
    participant VLM as "VLMAgent/VLMOrchestratedAgent<br/>Decision Making"
    participant Exec as "AnthropicExecutor<br/>Tool Execution"
    participant WinHost as "Windows Host<br/>:5000 /execute/"
    participant OmniBox as "OmniBox VM<br/>Windows 11"
    
    User->>GradioUI: Enter task + API keys
    User->>GradioUI: Start execution
    GradioUI->>Loop: Initialize sampling_loop_sync
    
    loop Until task complete
        Loop->>WinHost: GET /screenshot/
        WinHost->>OmniBox: Capture screen
        OmniBox-->>WinHost: Screenshot
        WinHost-->>Loop: Screenshot data
        Loop->>Parser: POST /parse/ with image
        Parser-->>Loop: Parsed screen elements
        Loop->>VLM: Analyze + plan next action
        VLM-->>Loop: Tool call decision
        Loop->>Exec: Execute tool
        Exec->>WinHost: POST /execute/ with action
        WinHost->>OmniBox: Perform action (click, type, etc)
        OmniBox-->>WinHost: Result
        WinHost-->>Exec: Success/failure
        Exec-->>Loop: Execution result
        Loop->>VLM: Update state
    end
    
    Loop-->>GradioUI: Task completion
    GradioUI-->>User: Display trajectory + results
```

**Sources:** High-Level System Architecture Diagrams (Diagram 3), [app.py](), [app_new.py]() (referenced), [OmniTool Agent System documentation]()

**Prerequisites:**
1. OmniParser Server running on port 8000
2. OmniBox VM running with Windows Host API on port 5000
3. Valid API keys for chosen VLM provider
4. VNC connection to OmniBox (optional, for monitoring)

**Sources:** High-Level System Architecture Diagrams (Diagram 1), [Installation and Setup](#4)

## Model Loading and Device Configuration

### Device Selection

```python
# Device configuration examples
DEVICE = torch.device('cuda')  # GPU (recommended)
# DEVICE = torch.device('cuda:0')  # Specific GPU
# DEVICE = torch.device('cpu')  # CPU fallback
```

**Sources:** [gradio_demo.py:30](), [demo.ipynb:21]()

### Model Paths

```mermaid
graph TB
    WeightsDir["weights/<br/>Local model directory"]
    
    subgraph "Icon Detection"
        IconDetect["icon_detect_v3/<br/>MIT Licensed"]
        DetectModel["model.pt<br/>YOLOv9-E weights"]
    end
    
    subgraph "Icon Captioning"
        IconCaption["icon_caption_florence/<br/>MIT Licensed"]
        CaptionModel["Florence2 weights"]
    end
    
    subgraph "Alternative Caption"
        IconBlip["icon_caption_blip2/<br/>Optional"]
        BlipModel["BLIP2 weights"]
    end
    
    WeightsDir --> IconDetect
    WeightsDir --> IconCaption
    WeightsDir --> IconBlip
    IconDetect --> DetectModel
    IconCaption --> CaptionModel
    IconBlip --> BlipModel
```

**Sources:** [demo.ipynb:22](), [gradio_demo.py:15-17](), [Model Weight Management](#4.4), [README.md:71]()

**Loading Pattern:**
```python
# Standard loading pattern used across interfaces
yolo_model = get_yolo_model(model_path='weights/icon_detect_v3/model.pt')
yolo_model.to(device)

caption_model_processor = get_caption_model_processor(
    model_name="florence2",  # or "blip2"
    model_name_or_path="weights/icon_caption_florence",
    device=device
)
```

**Sources:** [demo.ipynb:16-54](), [gradio_demo.py:15-16]()

## Performance Tuning

### Image Size vs Inference Speed

The `imgsz` parameter significantly impacts performance:

| Image Size | Relative Speed | Typical Accuracy | Use Case |
|------------|---------------|------------------|----------|
| 640 | 1.0x (fastest) | Good | Real-time agents, mobile UIs |
| 1280 | ~0.4x | Better | Desktop applications |
| 1920 | ~0.2x | Best | High-DPI screens, detailed UIs |

**Sources:** [gradio_demo.py:75-76]()

### Box Overlay Ratio Calculation

The visualization parameters scale with input image size:

```python
# Auto-scaling pattern from codebase
box_overlay_ratio = image.size[0] / 3200
draw_bbox_config = {
    'text_scale': 0.8 * box_overlay_ratio,
    'text_thickness': max(int(2 * box_overlay_ratio), 1),
    'text_padding': max(int(3 * box_overlay_ratio), 1),
    'thickness': max(int(3 * box_overlay_ratio), 1),
}
```

**Sources:** [gradio_demo.py:43-49](), [demo.ipynb:115-121]()

This ensures annotations remain readable regardless of input resolution.

### Batch Processing Recommendations

For processing multiple images:
- Use `demo.ipynb` with a loop for programmatic control
- Set `batch_size` parameter based on GPU memory:
  - 16GB GPU: batch_size = 128 (default)
  - 8GB GPU: batch_size = 64
  - 4GB GPU: batch_size = 32

**Sources:** [demo.ipynb:130]()

## Error Handling and Troubleshooting

### Common Issues

```mermaid
graph TB
    subgraph "Detection Issues"
        E1["Too many boxes detected"]
        E2["Missing elements"]
        S1["Increase BOX_TRESHOLD"]
        S2["Decrease BOX_TRESHOLD<br/>Decrease iou_threshold"]
        E1 --> S1
        E2 --> S2
    end
    
    subgraph "OCR Issues"
        E3["Missing text"]
        E4["Garbled text"]
        S3["Lower text_threshold<br/>Try different OCR engine"]
        S4["Adjust text_threshold<br/>Check image quality"]
        E3 --> S3
        E4 --> S4
    end
    
    subgraph "Performance Issues"
        E5["Slow inference"]
        E6["Out of memory"]
        S5["Reduce imgsz<br/>Reduce batch_size"]
        S6["Decrease batch_size<br/>Use CPU device"]
        E5 --> S5
        E6 --> S6
    end
```

**Sources:** [gradio_demo.py:68-76](), [demo.ipynb:115-131]()

### Model Loading Failures

If models fail to load:
1. Verify model files exist in `weights/` directory
2. Check file permissions and paths
3. Ensure correct model architecture for weights
4. Verify CUDA availability for GPU inference

**Sources:** [demo.ipynb:7-27](), [gradio_demo.py:15-17]()

### API Connection Issues (OmniTool Only)

For agent interfaces requiring backend services:
1. Verify OmniParser Server is running: `curl http://localhost:8000/probe/`
2. Verify Windows Host is running: `curl http://localhost:5000/probe/`
3. Check OmniBox VM status using VNC viewer on port 8006
4. Review service logs for connection errors

**Sources:** [API Reference](#7), [Setting Up OmniBox VM](#4.3)

## Output Interpretation

### Set-of-Mark (SoM) Image

The SoM image is the primary visual output showing detected elements with numbered labels:

```mermaid
graph LR
    Original["Original Screenshot"] --> Detection["Icon Detection<br/>+ OCR"]
    Detection --> Overlay["Draw Bounding Boxes<br/>+ Numeric Labels"]
    Overlay --> Encode["Base64 Encode"]
    Encode --> SoM["Set-of-Mark Image<br/>For display/analysis"]
```

**Sources:** [gradio_demo.py:55](), [demo.ipynb:130]()

Labels correspond to indices in `parsed_content_list` and `label_coordinates`.

### Coordinate Format

Coordinates are returned in normalized ratio format (0.0-1.0):

```python
# Coordinate conversion
[x1_ratio, y1_ratio, x2_ratio, y2_ratio] = coordinates
pixel_x1 = x1_ratio * image.width
pixel_y1 = y1_ratio * image.height
pixel_x2 = x2_ratio * image.width
pixel_y2 = y2_ratio * image.height
```

**Sources:** [demo.ipynb:54](), [gradio_demo.py:54]()

This format ensures portability across different image resolutions.

## Integration Patterns

### Using OmniParser Output in Custom Code

```python
# Example integration pattern
from util.utils import get_som_labeled_img, check_ocr_box, get_yolo_model, get_caption_model_processor
from PIL import Image

# Load models once
yolo_model = get_yolo_model('weights/icon_detect_v3/model.pt')
caption_model_processor = get_caption_model_processor(
    model_name="florence2",
    model_name_or_path="weights/icon_caption_florence"
)

# Process image
image = Image.open('screenshot.png')
ocr_result, _ = check_ocr_box(image, use_paddleocr=True)
text, ocr_bbox = ocr_result

som_img, coords, parsed_list = get_som_labeled_img(
    image, yolo_model,
    BOX_TRESHOLD=0.05,
    ocr_bbox=ocr_bbox,
    caption_model_processor=caption_model_processor,
    ocr_text=text
)

# Use results
for idx, element in enumerate(parsed_list):
    print(f"Element {idx}: {element['description']}")
    print(f"  Location: {coords[idx]}")
```

**Sources:** [demo.ipynb:16-131](), [gradio_demo.py:10-59]()

### Remote API Usage Pattern

For agent applications, interact with OmniParser Server via HTTP:

```python
import requests
import base64

# Encode image
with open('screenshot.png', 'rb') as f:
    image_b64 = base64.b64encode(f.read()).decode()

# Call parser API
response = requests.post('http://localhost:8000/parse/', json={
    'image': image_b64,
    'box_threshold': 0.05,
    'iou_threshold': 0.1,
    'use_paddleocr': True,
    'imgsz': 640
})

result = response.json()
som_image = result['som_image']  # Base64 encoded
coordinates = result['label_coordinates']
parsed_content = result['parsed_content_list']
```

**Sources:** [OmniParser Server API](#7.1), High-Level System Architecture Diagrams (Diagram 3)

## Next Steps

- For detailed notebook walkthrough: [Quick Start with Demo Notebook](#5.1)
- For web interface usage: [Using the Simple Gradio Demo](#5.2)
- For agent deployment: [Running OmniTool Agents](#5.3)
- For API specifications: [API Reference](#7)
- For model management: [Model Weight Management](#4.4)

**Sources:** Table of Contents (Section 5 and subsections)

---

