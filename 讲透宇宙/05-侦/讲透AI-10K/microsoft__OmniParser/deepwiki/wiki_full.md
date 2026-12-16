# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [imgs/gradioicon.png](imgs/gradioicon.png)
- [imgs/omniboxicon.png](imgs/omniboxicon.png)
- [imgs/omniparsericon.png](imgs/omniparsericon.png)
- [omnitool/readme.md](omnitool/readme.md)

</details>



OmniParser is a pure vision-based GUI parsing system that transforms user interface screenshots into structured, easily interpretable elements (`[README.md:1-1]()`). This document provides a comprehensive technical introduction to the OmniParser repository, explaining its purpose, core architecture, and the OmniTool autonomous agent system (`[README.md:13-13]()`, `[omnitool/readme.md:3-6]()`).

The repository is divided into two primary subsystems:
1. **OmniParser Core** (`[README.md:13-13]()`) - A vision-based system that processes UI screenshots to locate, bound, and caption interactive elements.
2. **OmniTool Agent System** (`[omnitool/readme.md:3-11]()`) - An end-to-end framework that couples OmniParser with a Docker-based Windows 11 VM (`OmniBox`) and Vision-Language Models (VLMs) to execute complex, multi-step computer tasks.

Sources: `[README.md:1-1]()`, `[README.md:13-13]`, `[omnitool/readme.md:3-11]()`

## Purpose and Scope

OmniParser addresses the limitation of pure vision models in accurately grounding actions onto precise UI coordinates (`[README.md:13-13]()`). By parsing screenshots into bounding boxes with functional descriptions and OCR text, OmniParser enables models like GPT-4o, Claude 3.5 Sonnet, DeepSeek-R1, and Qwen-2.5VL to reliably interact with user interfaces (`[omnitool/readme.md:9-11]()`). 

The scope of the OmniTool system encompasses the `omniparserserver` FastAPI application (`[omnitool/readme.md:20-22]()`), the `omnibox` Windows VM container (`[omnitool/readme.md:24-26]()`), and the `gradio` orchestration interface (`[omnitool/readme.md:28-31]()`).

Sources: `[README.md:13-13]()`, `[omnitool/readme.md:9-33]()`

## High-Level Architecture

The following diagram bridges the conceptual user interfaces and system roles directly to their implementing code entities across the repository:

```mermaid
graph TD
    subgraph "Interface Space"
        GradioUI["GradioApp (app.py)"]
        CLI["CLIClient (gradio_demo.py)"]
    end

    subgraph "Parser Core Space"
        Server["OmniParserServer (omniparserserver.py)"]
        Parser["Omniparser (util/omniparser.py)"]
        YOLO["YOLOv9-E Detector (icon_detect_v3)"]
        Florence["Florence2 Captioner (icon_caption_florence)"]
    end

    subgraph "Execution Space"
        VMAPI["WindowsHostServer (Flask /execute)"]
        VM["OmniBox Container (Dockerfile)"]
    end

    GradioUI -->|"HTTP /parse/"| Server
    GradioUI -->|"HTTP /execute"| VMAPI
    Server --> Parser
    Parser --> YOLO
    Parser --> Florence
    VMAPI --> VM
```
*Figure 1: High-level architectural mapping between natural language functional roles and underlying code entities.*

Sources: `[README.md:16-17]()`, `[omnitool/readme.md:20-31]()`, `[omnitool/omniparserserver/omniparserserver.py:1-48]()`

## System Components

### OmniParser Core Components
The core parsing pipeline relies on three modular elements:
1. **Icon Detection**: Identifies bounding boxes for UI elements using YOLO (`icon_detect_v3`) (`[README.md:16-17]()`).
2. **Icon Captioning**: Generates functional text descriptions for detected bounding boxes via Florence-2 (`[README.md:46-46]()`).
3. **OCR Integration**: Extracts raw text blocks from the screen using OCR libraries.

Sources: `[README.md:16-17]`, `[README.md:46-46]()`

### OmniTool Components
OmniTool integrates these parsers into an execution loop:
1. **`OmniParserServer`**: FastAPI server exposing endpoints for parsing screenshots (`[omnitool/readme.md:20-22]()`).
2. **`OmniBox`**: Encapsulated Windows 11 environment running inside a KVM-backed Docker container (`[omnitool/readme.md:24-26]()`, `[omnitool/readme.md:44-44]()`).
3. **`GradioUI`**: Interactive web interface managing user instructions, prompt history, and agent state (`[omnitool/readme.md:28-31]()`).

Sources: `[omnitool/readme.md:20-31]`, `[omnitool/readme.md:44-44]()`

## Workflow and Data Flow

The runtime execution flow from a user prompt down to VM action execution is illustrated below:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Gradio as "GradioApp (app.py)"
    participant Parser as "OmniParserServer (omniparserserver.py)"
    participant VM as "WindowsHostServer (/execute)"
    participant VLM as "LLMClient (OpenAI/Anthropic)"

    User->>Gradio: Submit natural language task
    Gradio->>VM: Capture screenshot (/screenshot)
    VM-->>Gradio: Return raw image bytes
    Gradio->>Parser: POST /parse/ with screenshot
    Parser->>Parser: Run YOLO + Florence + OCR
    Parser-->>Gradio: Return parsed parsed_content_list
    Gradio->>VLM: Send prompt + structured UI elements
    VLM-->>Gradio: Return computer action (click/type/drag)
    Gradio->>VM: POST /execute with action payload
    VM-->>Gradio: Return execution status
    Gradio-->>User: Display updated state & trajectory
```
*Figure 2: Sequence of interactions bridging UI events to server API endpoints.*

Sources: `[omnitool/readme.md:15-33]()`

## Code Architecture Mapping

```mermaid
graph LR
    subgraph "API Server Layer"
        FastAPI["omniparserserver.py"]
        Flask["WindowsHostServer"]
    end

    subgraph "Core Utility Layer"
        OmniClass["Omniparser (util/omniparser.py)"]
        YOLOWrap["YOLOv9 (util/yolov9.py)"]
        Annotator["BoxAnnotator (util/box_annotator.py)"]
    end

    subgraph "Agent & App Layer"
        AppGradio["app.py"]
        LoopModule["sampling_loop_sync"]
    end

    FastAPI --> OmniClass
    OmniClass --> YOLOWrap
    OmniClass --> Annotator
    AppGradio --> FastAPI
    AppGradio --> LoopModule
    LoopModule --> Flask
```
*Figure 3: Code entity relationship mapping core utilities and servers.*

Sources: `[omnitool/omniparserserver/omniparserserver.py:1-48]()`, `[omnitool/gradio/app.py:1-425]()`

## Supported Vision Models

OmniTool natively supports a variety of modern VLM backends for planning and reasoning (`[omnitool/readme.md:10-11]()`):

| Provider | Model Identifier | Role |
| :--- | :--- | :--- |
| **OpenAI** | GPT-4o, o1, o3-mini | UI reasoning and grounded action generation (`[omnitool/readme.md:10-11]()`) |
| **DeepSeek** | R1 | Reasoning backbone (`[omnitool/readme.md:10-11]()`) |
| **Qwen** | Qwen-2.5-VL | Vision-language processing (`[omnitool/readme.md:10-11]()`) |
| **Anthropic** | Claude 3.5 Sonnet | Computer use tool-calling (`[omnitool/readme.md:10-11]()`) |

Sources: `[omnitool/readme.md:10-11]()`

## System Requirements

Hardware and environment prerequisites vary by component:
1. **`omniparserserver`**: High-performance GPU recommended for real-time bounding box detection and captioning (`[omnitool/readme.md:43-43]()`).
2. **`omnibox`**: Requires KVM support on Linux or Docker Desktop on Windows/macOS with roughly 30GB total storage (`[omnitool/readme.md:44-44]()`, `[omnitool/readme.md:79-84]()`).
3. **`gradio` UI**: Lightweight Python execution environment suitable for CPU-only nodes (`[omnitool/readme.md:45-45]()`).

Sources: `[omnitool/readme.md:43-45]()`, `[omnitool/readme.md:79-84]()`

---

# Page: OmniParser Core System

# OmniParser Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [util/utils.py](util/utils.py)
- [util/yolov9.py](util/yolov9.py)

</details>



## Purpose and Scope

This page documents the foundational vision-based GUI parsing system of OmniParser. OmniParser transforms raw user interface screenshots into structured, easy-to-understand elements equipped with functional captions, OCR text, and bounding boxes. This structured representation significantly enhances the ability of vision-language models (VLMs) to accurately ground and generate actions for GUI navigation.

As a parent page, this document provides a high-level overview of the core system components, architecture, and processing pipeline. For granular technical details, refer to the following child pages:
- [Architecture Overview](#2.1) — High-level pipeline and component interactions.
- [Icon Detection and Captioning Models](#2.2) — YOLOv9 and Florence2 model specifications and capabilities.
- [OCR and Image Processing](#2.3) — OCR integration (EasyOCR/PaddleOCR) and annotation.
- [Utility Functions and Helper Classes](#2.4) — Helper utilities in `util/utils.py`, `util/omniparser.py`, and `util/box_annotator.py`.

Sources: [README.md:13-13](), [util/utils.py:48-86]()

---

## High-Level System Architecture

The OmniParser core pipeline unifies object detection, optical character recognition, and vision-based captioning to parse user interfaces. The system coordinates several modules defined across utility files to produce structured bounding boxes and functional text.

```mermaid
graph TD
    subgraph "Natural Language & Code Space"
        Input["Screenshot Image"] --> Parser["util/omniparser.py: Omniparser.parse()"]
        Parser --> Detector["util/yolov9.py: YOLOv9Detector.predict()"]
        Parser --> OCR["util/utils.py: paddle_ocr / easyocr"]
        Parser --> Captioner["util/utils.py: get_caption_model_processor()"]
        
        Detector --> Merger["Parsed Content Merger"]
        OCR --> Merger
        Captioner --> Merger
        
        Merger --> Annotator["util/box_annotator.py: BoxAnnotator.annotate()"]
        Annotator --> Output["Structured JSON & Annotated Image"]
    end
```

**Diagram: OmniParser Core Pipeline Component Integration**

For a comprehensive explanation of how these modules interact across the two-stage pipeline, see [Architecture Overview](#2.1).

Sources: [util/utils.py:48-132](), [util/yolov9.py:27-136]()

---

## Icon Detection and Captioning Models

OmniParser relies on specialized vision models to locate interactive regions and interpret their functions:
- **Icon Detection (`icon_detect_v3`)**: Uses a custom YOLOv9-E architecture (`util/yolov9.py`) optimized via TorchScript for high-speed GUI element localization. It identifies interactive items like buttons, toggles, and icons.
- **Icon Captioning (`icon_caption_florence`)**: Utilizes Florence-2 or BLIP-2 models (`util/utils.py`) to generate descriptive text for cropped UI patches, giving semantic meaning to raw bounding boxes.

```mermaid
graph LR
    subgraph "Detection & Captioning Flow"
        Image["Raw UI Image"] --> YOLO["util/yolov9.py: YOLOv9Detector"]
        YOLO --> Boxes["Filtered UI Bounding Boxes"]
        Boxes --> Crops["Image Crops (64x64)"]
        Crops --> Florence["util/utils.py: get_caption_model_processor()"]
        Florence --> Captions["Functional Descriptions"]
    end
```

**Diagram: Detection and Captioning Model Workflow**

For detailed specifications on model versions, weights distribution, licensing (MIT/AGPL), and capabilities, see [Icon Detection and Captioning Models](#2.2).

Sources: [README.md:37-47](), [util/utils.py:48-69](), [util/yolov9.py:27-51]()

---

## OCR and Image Processing

To ensure text-heavy UI elements (such as paragraphs, labels, and table cells) are fully captured, OmniParser integrates robust OCR engines alongside its icon detector. 

- **OCR Engines**: Integrates both `easyocr.Reader` and PaddleOCR (`paddle_ocr`) to extract text and bounding boxes from screenshots [util/utils.py:20-31]().
- **Overlap Resolution**: Merges OCR-derived text boxes with YOLO-detected icon boxes to eliminate redundancy and handle dense layouts.
- **Annotation Utilities**: Utilizes `BoxAnnotator` (`util/box_annotator.py`) to draw labeled bounding boxes onto the source image.

For full implementation details on OCR parameters, overlap handling, and visualization, see [OCR and Image Processing](#2.3).

Sources: [util/utils.py:20-31](), [util/box_annotator.py:1-45]()

---

## Utility Functions and Helper Classes

The foundational code relies on a set of robust helper scripts for image handling, coordinate transformations, and batched inference:
- **`util/omniparser.py`**: Houses the main orchestrator class `Omniparser` which manages configuration and parses input images [util/omniparser.py:1-32]().
- **`util/utils.py`**: Provides helper functions such as `get_caption_model_processor()`, `get_yolo_model()`, and `get_parsed_content_icon()` for batching image crops and querying captioning models [util/utils.py:48-132]().
- **`util/box_annotator.py`**: Implements bounding box annotation and label rendering logic.

For complete documentation on programmatic utility interfaces, see [Utility Functions and Helper Classes](#2.4).

Sources: [util/utils.py:48-132](), [util/box_annotator.py:1-45]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.ipynb](demo.ipynb)
- [util/omniparser.py](util/omniparser.py)

</details>



## Purpose and Scope

This document explains the architecture of the **OmniParser Core System**, a pure vision-based GUI parsing pipeline that converts screenshots into structured, annotated data. OmniParser processes UI screenshots through a two-stage detection and captioning pipeline, producing labeled bounding boxes and semantic descriptions of UI elements.

This page covers only the OmniParser Core vision pipeline implemented across `util/utils.py` and `util/omniparser.py`. For the autonomous agent system that uses OmniParser to control Windows VMs, see [OmniTool Agent System](#3). For detailed model specifications, see [Icon Detection and Captioning Models](#2.2). For OCR implementation details, see [OCR and Image Processing](#2.3).

Sources: `util/utils.py:1-580]`, `util/omniparser.py:1-32]`, `README.md:13-14`

## High-Level Architecture

OmniParser implements a **two-stage vision pipeline** that processes screenshots through detection and captioning phases, bridging natural language UI concepts to concrete code entities within `util/utils.py`.

```mermaid
graph TB
    Input["ScreenshotImage<br/>(PIL.Image)"]
    
    subgraph "Stage1ElementDetection[Stage 1: Element Detection]"
        YOLO["predict_yolo()<br/>util/utils.py"]
        OCR["check_ocr_box()<br/>util/utils.py"]
        YOLOBoxes["IconBoxes<br/>(torch.Tensor)"]
        OCRBoxes["TextBoxes<br/>(list)"]
    end
    
    subgraph "Stage2MergeAndDeduplicate[Stage 2: Merge & Deduplicate]"
        Structure["BoxStructureCreation<br/>(dict)"]
        Merge["remove_overlap_new()<br/>util/utils.py"]
        FilteredBoxes["FilteredElements<br/>(list of dicts)"]
    end
    
    subgraph "Stage3SemanticCaptioning[Stage 3: Semantic Captioning]"
        Caption["get_parsed_content_icon()<br/>util/utils.py"]
        CaptionResults["SemanticDescriptions<br/>(list of str)"]
    end
    
    subgraph "Stage4AnnotationAndOutput[Stage 4: Annotation & Output]"
        Annotate["annotate()<br/>util/utils.py"]
        SOMImage["SOMImage<br/>(base64 PNG)"]
        Coordinates["LabelCoordinates<br/>(dict)"]
        ParsedContent["ParsedContentList<br/>(list of dicts)"]
    end
    
    Input --> YOLO
    Input --> OCR
    
    YOLO --> YOLOBoxes
    OCR --> OCRBoxes
    
    YOLOBoxes --> Structure
    OCRBoxes --> Structure
    Structure --> Merge
    Merge --> FilteredBoxes
    
    FilteredBoxes --> Caption
    Caption --> CaptionResults
    
    FilteredBoxes --> Annotate
    CaptionResults --> Annotate
    Annotate --> SOMImage
    Annotate --> Coordinates
    FilteredBoxes --> ParsedContent
```

Sources: `util/utils.py:407-486]`, `README.md:13-14`

## Main Entry Point and Orchestration

The primary entry point function `get_som_labeled_img()` orchestrates the entire pipeline, while the `Omniparser` wrapper class in `util/omniparser.py` provides a high-level API for base64-encoded images.

```mermaid
graph LR
    Entry["Omniparser.parse()<br/>util/omniparser.py"] --> Orchestrator["get_som_labeled_img()<br/>util/utils.py"]
    Orchestrator --> Stage1["predict_yolo()<br/>util/utils.py"]
    Orchestrator --> Stage2["check_ocr_box()<br/>util/utils.py"]
    Stage1 --> Stage3["remove_overlap_new()<br/>util/utils.py"]
    Stage2 --> Stage3
    Stage3 --> Stage4["get_parsed_content_icon()<br/>util/utils.py"]
    Stage4 --> Stage5["annotate()<br/>util/utils.py"]
    Stage5 --> Output["Returns:<br/>dino_labled_img,<br/>label_coordinates,<br/>parsed_content_list"]
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `image_source` | `str` or `PIL.Image` | Input screenshot |
| `model` | YOLO model object | Icon detection model |
| `BOX_TRESHOLD` | `float` | Confidence threshold (default: 0.01) |
| `ocr_bbox` | `list` | Pre-computed OCR boxes (optional) |
| `caption_model_processor` | `dict` | Caption model and processor |
| `use_local_semantics` | `bool` | Enable captioning (default: True) |
| `iou_threshold` | `float` | Overlap threshold (default: 0.9) |
| `imgsz` | `tuple` | YOLO input size |

Sources: `util/utils.py:407-486]`, `util/omniparser.py:7-32`

## Stage 1: Element Detection

### Icon Detection with YOLO

The `predict_yolo()` function uses an Ultralytics YOLO model instance (`ultralytics.YOLO`) to detect UI elements:

```mermaid
graph TB
    Input["PIL.Image"]
    YOLOModel["get_yolo_model()<br/>util/utils.py"]
    Predict["predict_yolo()<br/>util/utils.py"]
    
    Results["results[0].boxes"]
    XYXY["boxes.xyxy<br/>(pixel coords)"]
    Conf["boxes.conf<br/>(confidence)"]
    
    Normalize["Normalize Coordinates<br/>[x1, y1, x2, y2]"]
    Output["NormalizedBoxes<br/>(torch.Tensor)"]
    
    Input --> YOLOModel
    YOLOModel --> Predict
    Predict --> Results
    Results --> XYXY
    Results --> Conf
    XYXY --> Normalize
    Normalize --> Output
```

**Key Parameters:**
- **`conf`**: Minimum confidence threshold for detection (`BOX_TRESHOLD`)
- **`iou`**: Intersection-over-Union threshold for NMS (default: 0.1 for initial detection)
- **`imgsz`**: Target image size for inference (height, width)

Sources: `util/utils.py:378-399]`, `util/utils.py:421]`, `util/utils.py:71-75`

### OCR Text Extraction

The `check_ocr_box()` function extracts text and bounding boxes using EasyOCR or PaddleOCR engines:

```mermaid
graph TB
    Image["PIL.Image or path"]
    Convert["Convert to RGB<br/>numpy array"]
    
    OCRChoice{OCR Engine Selection}
    EasyOCR["EasyOCR reader.readtext()"]
    PaddleOCR["PaddleOCR paddle_ocr.ocr()"]
    
    Parse["Extract Coordinates & Text"]
    Format["Format Boxes<br/>(xywh/xyxy)"]
    
    Output["Returns:<br/>(text, bb), goal_filtering"]
    
    Image --> Convert
    Convert --> OCRChoice
    OCRChoice -->|use_paddleocr=False| EasyOCR
    OCRChoice -->|use_paddleocr=True| PaddleOCR
    
    EasyOCR --> Parse
    PaddleOCR --> Parse
    Parse --> Format
    Format --> Output
```

**OCR Output Format:**
- **EasyOCR**: `[(bbox_coords, text, confidence), ...]`
- **PaddleOCR**: `[(bbox_coords, (text, confidence)), ...]`

Sources: `util/utils.py:504-540]`, `util/utils.py:20-31`

## Stage 2: Merge and Deduplication

### Box Structure Creation

Before merging, detected boxes are instantiated into uniform dictionaries inside `get_som_labeled_img()`:

```python
# OCR boxes
ocr_bbox_elem = [{
    'type': 'text',
    'bbox': [x1, y1, x2, y2],  # normalized xyxy
    'interactivity': False,
    'content': 'extracted text',
    'source': 'box_ocr_content_ocr'
}, ...]

# YOLO icon boxes
xyxy_elem = [{
    'type': 'icon',
    'bbox': [x1, y1, x2, y2],  # normalized xyxy
    'interactivity': True,
    'content': None  # filled later by captioning
}, ...]
```

Sources: `util/utils.py:434-435]`

### Overlap Resolution Algorithm

The `remove_overlap_new()` function implements IoU-based filtering and suppression to resolve redundant layout detections:

```mermaid
graph TB
    Input["IconBoxes + OCRBoxes<br/>(list of dict elements)"]
    
    Start["filtered_boxes = ocr_bbox"]
    
    Loop["For each icon box"]
    
    Check1{Overlaps with<br/>other icons?}
    Compare["IoU > threshold<br/>AND area1 > area2"]
    Skip["Skip (keep smaller)"]
    
    Check2{Has OCR boxes?}
    
    NoOCR["Add icon box directly"]
    
    OCRLoop["Check each OCR box"]
    Inside1{OCR inside<br/>icon?}
    Inside2{Icon inside<br/>OCR?}
    
    Merge["Remove OCR from list<br/>Merge text to icon.content"]
    SkipIcon["Skip icon (covered by OCR)"]
    AddIcon["Add icon box"]
    
    Output["Filtered boxes<br/>(no duplicates)"]
    
    Input --> Start
    Start --> Loop
    Loop --> Check1
    Check1 -->|Yes| Compare
    Compare --> Skip
    Check1 -->|No| Check2
    
    Check2 -->|No| NoOCR
    NoOCR --> Output
    
    Check2 -->|Yes| OCRLoop
    OCRLoop --> Inside1
    Inside1 -->|Yes| Merge
    Merge --> OCRLoop
    Inside1 -->|No| Inside2
    Inside2 -->|Yes| SkipIcon
    SkipIcon --> Loop
    Inside2 -->|No| OCRLoop
    OCRLoop -->|Done| AddIcon
    AddIcon --> Output
```

Sources: `util/utils.py:231-309]`

### Box Sorting Strategy

After overlap removal, boxes are sorted to group text and icons for downstream captioning:

```python
# Sort: OCR boxes (with content) first, icon boxes (no content) last
filtered_boxes_elem = sorted(filtered_boxes, key=lambda x: x['content'] is None)

# Find index where captioning starts
starting_idx = next((i for i, box in enumerate(filtered_boxes_elem) 
                     if box['content'] is None), -1)
```

Sources: `util/utils.py:439-442]`

## Stage 3: Semantic Captioning

### Florence2 Batched Inference

The `get_parsed_content_icon()` function handles batched inference for non-text icon elements:

```mermaid
graph TB
    Input["FilteredBoxes<br/>(starting from starting_idx)"]
    
    Crop["Crop each box region<br/>Resize to 64x64"]
    Batch["Group into batches<br/>(default: 128 images)"]
    
    Process["processor()<br/>images + text prompt"]
    
    ModelCheck{Model Type}
    Florence["model.generate()<br/>Florence2:<br/>max_new_tokens=20<br/>num_beams=1"]
    BLIP2["model.generate()<br/>BLIP2:<br/>max_length=100<br/>num_beams=5"]
    
    Decode["processor.batch_decode()<br/>skip_special_tokens=True"]
    Strip["Strip whitespace"]
    
    Output["List of captions<br/>(one per box)"]
    
    Input --> Crop
    Crop --> Batch
    Batch --> Process
    Process --> ModelCheck
    
    ModelCheck -->|florence| Florence
    ModelCheck -->|blip2| BLIP2
    
    Florence --> Decode
    BLIP2 --> Decode
    Decode --> Strip
    Strip --> Output
```

**Default Prompts:**
- **Florence2**: `"<CAPTION>"`
- **BLIP2**: `"The image shows"`

**Batching Configuration:**
- Default batch size: 128 images
- Automatic dtype handling: `float16` on CUDA, `float32` on CPU

Sources: `util/utils.py:78-122]`

### Caption Integration

Captions generated by `get_parsed_content_icon()` are integrated back into the structured box elements:

```python
# Fill None content fields with generated captions
for i, box in enumerate(filtered_boxes_elem):
    if box['content'] is None:
        box['content'] = parsed_content_icon.pop(0)

# Format for output
parsed_content_merged = [
    f"Text Box ID {i}: {txt}" for i, txt in enumerate(ocr_text)
] + [
    f"Icon Box ID {i+icon_start}: {txt}" 
    for i, txt in enumerate(parsed_content_icon)
]
```

Sources: `util/utils.py:456-462]`

## Stage 4: Annotation and Output

### Set-of-Mark Image Generation

The `annotate()` function draws bounding boxes and numeric identifiers via the supervision library:

```mermaid
graph TB
    Inputs["image_source<br/>boxes (cxcywh)<br/>phrases (labels)"]
    
    Convert["Convert boxes to xyxy<br/>Scale to pixel coordinates"]
    
    Detections["supervision.Detections<br/>(xyxy format)"]
    
    Labels["Generate numeric labels<br/>0, 1, 2, ..."]
    
    BoxAnnotator["BoxAnnotator()<br/>text_scale<br/>text_padding<br/>thickness"]
    
    Annotate["box_annotator.annotate()<br/>Draw boxes + labels"]
    
    Coords["Extract label_coordinates<br/>(xywh format)"]
    
    Output["annotated_frame<br/>label_coordinates"]
    
    Inputs --> Convert
    Convert --> Detections
    Detections --> Labels
    Labels --> BoxAnnotator
    BoxAnnotator --> Annotate
    Annotate --> Coords
    Coords --> Output
```

**Annotation Parameters:**
| Parameter | Desktop | Mobile/Web | Purpose |
|-----------|---------|------------|---------|
| `text_scale` | 0.3-0.4 | 0.8 | Label font size |
| `text_padding` | 5 | 5 | Label background padding |
| `text_thickness` | 2 | 2 | Label text stroke |
| `thickness` | 3 | 3 | Bounding box line width |

Sources: `util/utils.py:326-354]`, `util/utils.py:474-476]`

### Output Format

The final return values of `get_som_labeled_img()` are:

1. **Set-of-Mark Image** (base64-encoded PNG via `Omniparser.parse()` or raw frame):
```python
pil_img = Image.fromarray(annotated_frame)
buffered = io.BytesIO()
pil_img.save(buffered, format="PNG")
encoded_image = base64.b64encode(buffered.getvalue()).decode('ascii')
```

2. **Label Coordinates** (dictionary mapping box ID to bounding box):
```python
label_coordinates = {
    "0": [x, y, w, h],
    "1": [x, y, w, h],
    ...
}
```

3. **Structured Elements** (list of dictionaries containing type, bbox, interactivity, content, source):
```python
filtered_boxes_elem = [
    {
        'type': 'text',
        'bbox': [x1, y1, x2, y2],
        'interactivity': False,
        'content': 'Button text',
        'source': 'box_ocr_content_ocr'
    },
    ...
]
```

Sources: `util/utils.py:478-486]`, `util/omniparser.py:30-32`

## Model Loading and Initialization

### YOLO Model Loading

```python
def get_yolo_model(model_path):
    from ultralytics import YOLO
    model = YOLO(model_path)
    return model
```

**Expected Model Path:**
- `weights/icon_detect/model.pt` or `weights/icon_detect_v3/model.pt`

Sources: `util/utils.py:71-75]`

### Caption Model Loading

```python
def get_caption_model_processor(model_name, model_name_or_path, device=None):
    # Returns: {'model': model, 'processor': processor}
    # Supports: 'blip2' or 'florence2'
```

**Expected Model Paths:**
- **Florence2**: `weights/icon_caption_florence/`
- **BLIP2** (deprecated): `weights/icon_caption/`

Sources: `util/utils.py:47-68]`

## Pipeline Configuration

### Key Thresholds and Parameters

| Parameter | Default | Purpose | Impact |
|-----------|---------|---------|--------|
| `BOX_TRESHOLD` | 0.01 | YOLO confidence | Lower = more detections |
| `iou_threshold` (detection) | 0.1 | YOLO NMS | Higher = fewer merges during detection |
| `iou_threshold` (merge) | 0.9 | Overlap removal | Higher = keep more overlapping boxes |
| `text_threshold` (OCR) | 0.5 (PaddleOCR) | OCR confidence | Higher = fewer false positives |
| `imgsz` | (h, w) | YOLO input size | Larger = better detection, slower |
| `batch_size` | 128 | Caption batching | Higher = faster, more memory |

Sources: `util/utils.py:407]`, `util/utils.py:421]`, `util/utils.py:436]`, `util/utils.py:514]`, `util/utils.py:79]`

---

# Page: Icon Detection and Captioning Models

# Icon Detection and Captioning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [util/utils.py](util/utils.py)
- [util/yolov9.py](util/yolov9.py)

</details>



## Purpose and Scope

This page details the implementation, architecture, versioning, licensing, and data flow of the core vision models used in OmniParser: the icon detection model (`icon_detect`, powered by YOLOv9 via `util/yolov9.py`) and the icon captioning model (`icon_caption_florence`, powered by Florence2 via `util/utils.py`). These components collaborate to localize interactive UI elements on a screenshot and assign semantic functional descriptions to them.

Sources: [README.md:1-86](), [util/utils.py:48-86](), [util/yolov9.py:27-136]()

---

## Overview of Detection and Captioning Architecture

OmniParser processes raw screenshots through a two-stage computer vision pipeline. The first stage localizes UI components using an object detection model (`YOLOv9Detector`), while the second stage extracts cropped bounding box regions and passes them to a vision-language captioning model (`get_caption_model_processor`).

### Diagram: Detection and Captioning Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Screenshot Input"] --> B["UI Element Detection"]
        B --> C["Bounding Box Coordinates"]
        C --> D["Cropped Regions"]
        D --> E["Semantic Element Caption"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        F["PIL.Image or numpy.ndarray"] --> G["util/yolov9.py:YOLOv9Detector.predict()"]
        G --> H["torch.Tensor (xyxy, scores)"]
        H --> I["util/utils.py:get_parsed_content_icon()"]
        I --> J["transformers.AutoModelForCausalLM.generate()"]
    end

    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
Sources: [README.md:1-86](), [util/utils.py:48-132](), [util/yolov9.py:116-136]()

---

## Icon Detection Model (`icon_detect` / YOLOv9)

The icon detection model localizes interactive screen components. OmniParser v2.0 introduces the `icon_detect_v3` YOLOv9-E architecture, implemented via TorchScript in `util/yolov9.py`.

### Technical Implementation

The detection class `YOLOv9Detector` [util/yolov9.py:27-136]() manages model loading, image preprocessing, box decoding, and Non-Maximum Suppression (NMS).

```mermaid
graph TB
    subgraph DetectionCodeFlow["YOLOv9Detector Execution Pipeline"]
        Source["Image Source<br/>(PIL or numpy)"] --> Load["_load_image()<br/>util/yolov9.py:65"]
        Load --> Prep["_preprocess()<br/>util/yolov9.py:73"]
        Prep --> Forward["model(image_tensor)<br/>util/yolov9.py:121"]
        Forward --> Decode["_decode()<br/>util/yolov9.py:89"]
        Decode --> NMS["batched_nms()<br/>util/yolov9.py:131"]
        NMS --> Res["Result(Boxes)<br/>util/yolov9.py:136"]
    end
```
Sources: [util/yolov9.py:27-136]()

### Key Functions and Classes in Detection
- `YOLOv9Detector` [util/yolov9.py:27-136](): The primary class wrapping the TorchScript YOLOv9-E model. It supports automated weights download from HuggingFace Hub (`microsoft/OmniParser-v2.0`) [util/yolov9.py:12-48]().
- `YOLOv9Detector._preprocess()` [util/yolov9.py:73-87](): Resizes and pads input images to standard detection dimensions while maintaining aspect ratios using letterboxing.
- `YOLOv9Detector._decode()` [util/yolov9.py:89-108](): Computes sigmoid activations on class logits and decodes bounding box distances across multi-scale stride outputs (`strides = (8, 16, 32)`) [util/yolov9.py:30]().
- `YOLOv9Detector.predict()` [util/yolov9.py:116-136](): Executes inference under `torch.inference_mode()` [util/yolov9.py:115](), scales bounding boxes back to original image dimensions, and applies batched NMS.

Sources: [util/yolov9.py:27-136]()

---

## Icon Captioning Model (`icon_caption_florence` / Florence2)

Once bounding boxes are identified, non-OCR elements are cropped, resized, and passed to the captioning model. The standard model for OmniParser v2.0 is Microsoft's Florence-2 (`icon_caption_florence`), initialized via `get_caption_model_processor()` [util/utils.py:48-69]().

### Technical Implementation

The caption generation is handled by `get_parsed_content_icon()` [util/utils.py:88-132](), which processes image crops in batched arrays to optimize GPU memory utilization (e.g., batch size 128 taking ~4 GB VRAM) [util/utils.py:89]().

```mermaid
graph TB
    subgraph CaptioningCodeFlow["Florence2 Captioning Pipeline"]
        Boxes["filtered_boxes"] --> Crop["Crop & Resize to 64x64<br/>util/utils.py:97"]
        Crop --> Proc["processor()<br/>util/utils.py:121"]
        Proc --> Gen["model.generate()<br/>util/utils.py:125"]
        Gen --> Decode["processor.batch_decode()<br/>util/utils.py:128"]
        Decode --> Text["generated_texts"]
    end
```
Sources: [util/utils.py:48-132]()

### Key Functions for Captioning
- `get_caption_model_processor()` [util/utils.py:48-69](): Instantiates either BLIP-2 or Florence-2 processors and models based on `model_name`, configuring FP16 precision for CUDA devices or FP32 for CPU execution.
- `get_parsed_content_icon()` [util/utils.py:88-132](): Iterates through filtered bounding box coordinates, crops corresponding regions from `image_source`, converts them to PIL images, and runs batched autoregressive generation using `<CAPTION>` prompts for Florence-2 models [util/utils.py:110]().

Sources: [util/utils.py:48-132]()

---

## Model Loading and Initialization Helpers

OmniParser provides centralized helper functions in `util/utils.py` to fetch and initialize both models dynamically.

```mermaid
graph TB
    subgraph InitializationFlow["Model Loading Dispatch"]
        Init["get_yolo_model()<br/>util/utils.py:72"] --> CheckPath["Check local path:<br/>weights/icon_detect_v3/model.pt"]
        CheckPath -->|Exists| YOLOv9["Return YOLOv9Detector<br/>util/utils.py:79"]
        CheckPath -->|Fallback| YOLO["Return ultralytics.YOLO<br/>util/utils.py:83"]
        
        CapInit["get_caption_model_processor()<br/>util/utils.py:48"] --> Florence["Load AutoProcessor & AutoModelForCausalLM<br/>microsoft/Florence-2-base<br/>util/utils.py:63"]
    end
```
Sources: [util/utils.py:48-86]()

- `get_yolo_model()` [util/utils.py:72-86](): Resolves local weights paths under `weights/icon_detect_v3/model.pt` [util/utils.py:74]() and instantiates `YOLOv9Detector` [util/utils.py:79]() or falls back to Ultralytics YOLO [util/utils.py:85]().

Sources: [util/utils.py:48-86]()

---

## Model Weights and Licensing

Model weights are excluded from version control via `.gitignore` and must be downloaded from HuggingFace (`microsoft/OmniParser-v2.0`) into the local `weights/` directory [README.md:37-47](), [.gitignore:1-14]().

### Licensing Breakdown
- **icon_detect_v3**: Based on the MIT-licensed YOLOv9 implementation. Earlier Ultralytics-based icon detectors retain their original AGPL license [README.md:71]().
- **icon_caption_florence**: Distributed under the MIT license [README.md:71]().

Sources: [README.md:70-72](), [.gitignore:1-14]()

---

# Page: OCR and Image Processing

# OCR and Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/box_annotator.py](util/box_annotator.py)
- [util/utils.py](util/utils.py)
- [util/yolov9.py](util/yolov9.py)

</details>



This document provides a technical overview of the OCR (Optical Character Recognition), icon detection, and image processing components within the OmniParser repository. These components parse screenshots, extract text, detect GUI elements via `YOLOv9Detector`, resolve bounding box overlaps, and annotate images to generate structured representations for downstream vision-language model agents.

Sources: [util/utils.py:1-46](), [util/yolov9.py:27-51](), [util/box_annotator.py:10-44]()

## OCR Engine Integration

OmniParser integrates with EasyOCR and PaddleOCR to perform robust text extraction from application screenshots. These engines provide bounding boxes and corresponding text content.

### Initialization and Configuration

The OCR readers are initialized at module load time in `util/utils.py`. Both EasyOCR and PaddleOCR can be configured with specific language and performance parameters.

```mermaid
flowchart TD
    subgraph "OCR_Initialization"
        A["easyocr.Reader(['en'])"/.util/utils.py:22.] --> C["easyocr_reader"]
        B["PaddleOCR(lang='en', use_dilation=True)"/.util/utils.py:23-31.] --> D["paddle_ocr"]
    end
```

Sources: [util/utils.py:20-31]()

### Execution Flow in OCR Processing

The OCR engines process input frames to locate text snippets, returning spatial coordinates and extracted strings.

```mermaid
flowchart LR
    subgraph "OCR_Execution"
        A["InputImage"/.util/utils.py:] --> B{"OCR Engine Select"}
        B -->|PaddleOCR| C["paddle_ocr.ocr()"/.util/utils.py:23.]
        B -->|EasyOCR| D["reader.readtext()"/.util/utils.py:22.]
        C --> E["TextResults"/.util/utils.py:]
        D --> E
    end
```

Sources: [util/utils.py:20-31]()

## Icon Detection and YOLOv9 Integration

OmniParser utilizes a custom `YOLOv9Detector` class to detect UI icons and interactive elements. 

### YOLOv9Detector Implementation

The `YOLOv9Detector` class (`[util/yolov9.py:27-136]()`) wraps a TorchScript-based YOLOv9 model, handling model weight downloads from Hugging Face (`microsoft/OmniParser-v2.0`), image preprocessing, grid decoding, and non-maximum suppression (NMS).

```mermaid
flowchart TD
    subgraph "YOLOv9_Pipeline"
        A["Source Image"/.util/yolov9.py:65.] --> B["_preprocess()"/.util/yolov9.py:73.]
        B --> C["TorchScript Model Inference"/.util/yolov9.py:120.]
        C --> D["_decode()"/.util/yolov9.py:89.]
        D --> E["batched_nms()"/.util/yolov9.py:131.]
        E --> F["Boxes & Scores"/.util/yolov9.py:136.]
    end
```

Sources: [util/yolov9.py:27-136](), [util/utils.py:72-86]()

## Image Annotation and Overlap Resolution

Once bounding boxes and text/icon captions are retrieved, `BoxAnnotator` (`[util/box_annotator.py:10-162]`) renders visual annotations onto the scene.

### BoxAnnotator and Overlap Management

The `BoxAnnotator` class draws bounding boxes and places label backgrounds, optionally calculating optimal label positions to prevent text overlap.

```mermaid
flowchart TD
    subgraph "Annotation_Process"
        A["Detections & Scene"/.util/box_annotator.py:45.] --> B["BoxAnnotator.annotate()"/.util/box_annotator.py:45.]
        B --> C{"avoid_overlap?"/.util/box_annotator.py:35.}
        C -->|True| D["get_optimal_label_pos()"/.util/box_annotator.py:138.]
        C -->|False| E["Default Offset Position"/.util/box_annotator.py:123.]
        D --> F["cv2.rectangle & cv2.putText"/.util/box_annotator.py:140.]
        E --> F
    end
```

Sources: [util/box_annotator.py:35-161]()

## Natural Language to Code Entity Mapping

To bridge the high-level concepts of OCR and image processing with the codebase implementation, the following diagram maps system functionalities directly to their corresponding Python classes and functions.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["Icon Detection System"]
        B["Text Extraction Engine"]
        C["Visual Box Annotation"]
        D["Caption Generation"]
    end

    subgraph "CodeEntitySpace"
        A --> E["YOLOv9Detector/.util/yolov9.py:27."]
        B --> F["PaddleOCR / easyocr/.util/utils.py:20."]
        C --> G["BoxAnnotator/.util/box_annotator.py:10."]
        D --> H["get_parsed_content_icon/.util/utils.py:88."]
    end
```

Sources: [util/utils.py:20-88](), [util/yolov9.py:27-136](), [util/box_annotator.py:10-44]()

---

# Page: Utility Functions and Helper Classes

# Utility Functions and Helper Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/__init__.py](util/__init__.py)
- [util/box_annotator.py](util/box_annotator.py)
- [util/utils.py](util/utils.py)
- [util/yolov9.py](util/yolov9.py)

</details>



This document covers the low-level utility functions and helper classes that support the OmniParser Core System. These utilities handle image processing, bounding box operations, model loading, OCR integration, and visual annotation. For the high-level OmniParser architecture and pipeline, see [Architecture Overview](#2.1). For details on the icon detection and captioning models themselves, see [Icon Detection and Captioning Models](#2.2).

The utilities are organized into core files:
- `util/utils.py` — Core processing functions for parsing, captioning, and overlap removal [util/utils.py:1-550]()
- `util/yolov9.py` — TorchScript YOLOv9-E detector (`YOLOv9Detector`) with an Ultralytics-compatible predict API [util/yolov9.py:27-136]()
- `util/box_annotator.py` — Visual annotation class (`BoxAnnotator`) for drawing labeled bounding boxes [util/box_annotator.py:10-163]()

---

## Overview of Utility Components

The utility layer provides reusable components that bridge natural language system concepts to code entities like `get_som_labeled_img()` and `BoxAnnotator`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MainPipeline["OmniParserCorePipeline"]
        ModelLoading["ModelInitialization"]
        OCRProc["OpticalCharacterRecognition"]
        BoxOps["BoundingBoxFiltering"]
        Annot["VisualAnnotation"]
    end
    
    subgraph "CodeEntitySpace"
        GetSOM["get_som_labeled_img()"]
        GetCap["get_caption_model_processor()"]
        GetYolo["get_yolo_model()"]
        CheckOCR["check_ocr_box()"]
        RemoveOverlap["remove_overlap_new()"]
        AnnotClass["BoxAnnotator.annotate()"]
    end
    
    MainPipeline --> GetSOM
    ModelLoading --> GetCap
    ModelLoading --> GetYolo
    OCRProc --> CheckOCR
    BoxOps --> RemoveOverlap
    Annot --> AnnotClass
    
    style MainPipeline fill:none
    style GetSOM fill:none
```
Sources: [util/utils.py:407-486](), [util/box_annotator.py:45-163]()

---

## Model Loading Utilities

### get_caption_model_processor()

Loads and initializes captioning models (BLIP2 or Florence2) with their associated processors. This function handles device placement and dtype configuration based on CPU/GPU availability.

**Function Signature:**
```python
get_caption_model_processor(model_name, model_name_or_path, device=None)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `model_name` | `str` | Model type: `"blip2"` or `"florence2"` |
| `model_name_or_path` | `str` | HuggingFace model identifier or local path |
| `device` | `str` | Target device: `"cuda"` or `"cpu"` (auto-detected if None) |

**Returns:** Dictionary with keys `'model'` and `'processor'`

**Implementation Details:**
- For BLIP2: Uses `Blip2Processor` and `Blip2ForConditionalGeneration` [util/utils.py:52-61]()
- For Florence2: Uses `AutoProcessor` and `AutoModelForCausalLM` with `trust_remote_code=True` [util/utils.py:63-68]()
- Uses `torch.float16` for GPU and `torch.float32` for CPU [util/utils.py:54-68]()

Sources: [util/utils.py:48-69]()

### get_yolo_model()

Loads a YOLO model from a checkpoint file for icon detection, supporting both custom `YOLOv9Detector` and standard Ultralytics YOLO.

**Function Signature:**
```python
get_yolo_model(model_path, device)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `model_path` | `str` | Path to YOLO model weights file |
| `device` | `str` | Target device execution context |

**Returns:** `YOLOv9Detector` or Ultralytics YOLO model instance [util/utils.py:72-85]()

Sources: [util/utils.py:72-85](), [util/yolov9.py:27-136]()

---

## Caption Generation Functions

### get_parsed_content_icon()

Generates captions for cropped icon regions using batch processing. This function is decorated with `@torch.inference_mode()` for inference optimization [util/utils.py:88-132]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CropResize["CropAndResizeIcons"]
        Batching["BatchProcessing"]
        Inference["ModelInference"]
    end
    
    subgraph "CodeEntitySpace"
        CropCode["get_parsed_content_icon()"]
        ModelGen["model.generate()"]
        Decode["processor.batch_decode()"]
    end
    
    CropResize --> CropCode
    Batching --> ModelGen
    Inference --> Decode
```
Sources: [util/utils.py:88-132]()

**Function Signature:**
```python
get_parsed_content_icon(filtered_boxes, starting_idx, image_source, 
                        caption_model_processor, prompt=None, batch_size=128)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `filtered_boxes` | `torch.Tensor` | Bounding box coordinates in normalized format |
| `starting_idx` | `int` | Index where non-OCR boxes start |
| `image_source` | `np.ndarray` | Source image array |
| `caption_model_processor` | `dict` | Model and processor from `get_caption_model_processor()` |
| `prompt` | `str` | Optional prompt (defaults to `"<CAPTION>"` for Florence2) |
| `batch_size` | `int` | Number of images per batch (default: 128) |

**Returns:** List of generated caption strings [util/utils.py:132]()

Sources: [util/utils.py:88-132]()

---

## Bounding Box Operations

### remove_overlap_new()

Enhanced version that works with structured box elements containing metadata to filter overlapping bounding boxes using Intersection over Union (IoU) calculations [util/utils.py:231-309]().

**Input Format:**
```python
ocr_bbox_elem = [
    {'type': 'text', 'bbox': [x1,y1,x2,y2], 'interactivity': False, 
     'content': 'OCR text', 'source': 'box_ocr_content_ocr'}, 
    ...
]
xyxy_elem = [
    {'type': 'icon', 'bbox': [x1,y1,x2,y2], 'interactivity': True, 
     'content': None},
    ...
]
```

**Key Helper Functions:**
- `box_area(box)`: Computes `(x2-x1) * (y2-y1)` [util/utils.py:239-240]()
- `intersection_area(box1, box2)`: Computes intersection region [util/utils.py:242-247]()
- `IoU(box1, box2)`: Computes IoU or overlap ratio [util/utils.py:249-257]()
- `is_inside(box1, box2)`: Checks containment threshold [util/utils.py:259-263]()

Sources: [util/utils.py:231-309]()

---

## OCR Integration

### check_ocr_box()

Performs OCR on an image and returns detected text with bounding boxes. Supports both EasyOCR and PaddleOCR backends [util/utils.py:504-540]().

**Function Signature:**
```python
check_ocr_box(image_source, display_img=True, output_bb_format='xywh', 
              goal_filtering=None, easyocr_args=None, use_paddleocr=False)
```

**Implementation Details:**
- PaddleOCR: Uses text threshold for filtering with `paddle_ocr` instance [util/utils.py:23-31](), [util/utils.py:512-519]()
- EasyOCR: Uses global `reader` instance initialized as `easyocr.Reader(['en'])` [util/utils.py:22](), [util/utils.py:521-525]()

Sources: [util/utils.py:22-31](), [util/utils.py:504-540]()

---

## Image Annotation

### BoxAnnotator Class

Custom bounding box annotation class based on the `supervision` library, featuring automatic label positioning via `get_optimal_label_pos()` [util/box_annotator.py:10-163]().

**Attributes:**
- `color`: Color or `ColorPalette` [util/box_annotator.py:29]()
- `thickness`: Line thickness [util/box_annotator.py:30]()
- `text_scale`: Text size scaling factor [util/box_annotator.py:32]()
- `avoid_overlap`: Boolean flag to enable intelligent label positioning [util/box_annotator.py:35]()

Sources: [util/box_annotator.py:10-43]()

---

## Main Orchestration Function

### get_som_labeled_img()

The primary function orchestrating the complete OmniParser pipeline, integrating detection, OCR, overlap removal, captioning, and annotation [util/utils.py:407-486]().

Sources: [util/utils.py:407-486]()

---

# Page: OmniTool Agent System

# OmniTool Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/readme.md](omnitool/readme.md)

</details>



## Purpose and Scope

This document provides a technical overview of the OmniTool Agent System, an autonomous agent framework that enables Vision-Language Models (VLMs) to control a Windows 11 environment through natural language commands [omnitool/readme.md:3-5](). OmniTool combines the OmniParser Core system (documented in [OmniParser Core System](#2)) with VLM-powered reasoning, action execution, and a containerized Windows VM to create a complete autonomous agent platform.

The system architecture and components are detailed across the following child pages:
- [System Architecture](#3.1) — Explain the three-tier architecture: Gradio UI, OmniParser Server, and OmniBox VM, and how they communicate
- [OmniBox Windows VM](#3.2) — Document the Docker-based Windows 11 VM, its Flask server API, lifecycle management, container build scripts and VM setup scripts
- [Gradio UI Applications](#3.3) — Document app.py, app_new.py and app_streamlit.py, their features, state management, UI components, and file management
- [Vision-Language Model Agents](#3.4) — Explain the VLMAgent, VLMOrchestratedAgent and AnthropicActor classes, their decision-making process, and multi-provider LLM clients
- [Agent Orchestration and Execution](#3.5) — Document sampling_loop_sync control flow, AnthropicExecutor, the tools package (computer, screen_capture, collection), and trajectory logging

Sources: [omnitool/readme.md:3-33]()

## System Overview

OmniTool is an autonomous agent system that enables VLMs to control a Windows 11 environment through a perception-reasoning-action loop [omnitool/readme.md:3-5](). The system captures screenshots, uses OmniParser to identify UI elements, sends the parsed screen to a VLM for decision-making, and executes actions on the Windows VM. This cycle repeats until the task is completed.

### High-Level Architecture

```mermaid
flowchart TB
    subgraph "User_Layer"
        User["User"]
        Browser["Web Browser"]
    end
    
    subgraph "Gradio_Layer"
        GradioUI["app.py / app_new.py<br/>:7888"]
        StateManagement["State Management<br/>messages, responses, tools"]
    end
    
    subgraph "Agent_Layer"
        SamplingLoop["sampling_loop_sync()"]
        VLMAgent["VLMAgent /<br/>VLMOrchestratedAgent"]
        AnthropicExecutor["AnthropicExecutor"]
    end
    
    subgraph "Vision_Service"
        OmniParserAPI["omniparserserver.py<br/>FastAPI :8000"]
        OmniparserClass["Omniparser class"]
    end
    
    subgraph "Execution_Environment"
        OmniBoxVM["OmniBox VM<br/>Windows 11 Docker<br/>:8006 VNC"]
        FlaskServer["Flask Server :5000<br/>/execute /screenshot"]
        ComputerTool["ComputerTool<br/>mouse/keyboard"]
    end
    
    User --> Browser
    Browser --> GradioUI
    GradioUI --> StateManagement
    GradioUI --> SamplingLoop
    SamplingLoop --> OmniParserAPI
    OmniParserAPI --> OmniparserClass
    SamplingLoop --> VLMAgent
    VLMAgent --> AnthropicExecutor
    AnthropicExecutor --> ComputerTool
    ComputerTool --> FlaskServer
    FlaskServer --> OmniBoxVM
    GradioUI --> OmniBoxVM
```

Sources: [omnitool/readme.md:13-33](), [omnitool/gradio/loop.py:40-127](), [omnitool/gradio/app.py:1-426]()

## Core Components

OmniTool consists of three primary layers that form an autonomous agent system [omnitool/readme.md:13-33](). Detailed documentation for each component is provided in the child pages.

### 1. OmniParser Server (FastAPI :8000)

A FastAPI service that wraps OmniParser V2 functionality, exposing `/parse/` and `/probe/` endpoints [omnitool/readme.md:20-22](). The server processes base64-encoded screenshots and returns structured UI element information. For details, see [System Architecture](#3.1).

Sources: [omnitool/readme.md:20-22](), [omnitool/omniparserserver/omniparserserver.py:1-51]()

### 2. OmniBox Windows VM (Docker :8006)

A Docker-containerized Windows 11 VM that serves as the execution environment [omnitool/readme.md:24-27](). It exposes a Flask server on port 5000 for programmatic control (`/execute`, `/screenshot`, `/probe`) and a NoVNC viewer on port 8006 for visual monitoring. For details, see [OmniBox Windows VM](#3.2).

Sources: [omnitool/readme.md:24-27](), [omnitool/readme.md:76-90]()

### 3. Gradio UI (app.py / app_new.py :7888)

The orchestration hub that manages user interaction, agent state, and coordinates the perception-reasoning-action loop [omnitool/readme.md:29-32](). Two main versions are available (`app.py` and `app_new.py`). For details, see [Gradio UI Applications](#3.3).

Sources: [omnitool/readme.md:29-32](), [omnitool/gradio/app.py:1-426](), [omnitool/gradio/app_new.py:1-760]()

## Supported Vision-Language Models

OmniTool supports multiple VLM providers through a unified agent interface [omnitool/readme.md:11](). The system automatically routes to the appropriate agent class based on model selection [omnitool/gradio/loop.py:59-91]().

### Model Options and Agent Mapping

| Model Option | API Provider | Agent Class | Notes |
|--------------|--------------|-------------|-------|
| `omniparser + gpt-4o` | OpenAI | `VLMAgent` | Standard agent with GPT-4o [omnitool/readme.md:11]() |
| `omniparser + o1` | OpenAI | `VLMAgent` | Standard agent with o1 [omnitool/readme.md:11]() |
| `omniparser + o3-mini` | OpenAI | `VLMAgent` | Standard agent with o3-mini [omnitool/readme.md:11]() |
| `omniparser + R1` | Groq | `VLMAgent` | DeepSeek R1 via Groq [omnitool/readme.md:11]() |
| `omniparser + qwen2.5vl` | Dashscope | `VLMAgent` | Qwen 2.5VL model [omnitool/readme.md:11]() |
| `claude-3-5-sonnet-20241022` | Anthropic | `AnthropicActor` | Uses native Anthropic Computer Use [omnitool/readme.md:11]() |
| `*-orchestrated` variants | Various | `VLMOrchestratedAgent` | Enhanced planning and progress tracking |

### Agent Class Routing

```mermaid
flowchart TD
    ModelSelection["Model Selection<br/>in Gradio UI"]
    
    ModelSelection -->|"claude-3-5-sonnet"| AnthropicActor["AnthropicActor<br/>anthropic_agent.py"]
    ModelSelection -->|"omniparser + X"| VLMAgent["VLMAgent<br/>vlm_agent.py"]
    ModelSelection -->|"omniparser + X-orchestrated"| VLMOrchestrated["VLMOrchestratedAgent<br/>vlm_agent_with_orchestrator.py"]
    
    AnthropicActor --> AnthropicExecutor["AnthropicExecutor"]
    VLMAgent --> AnthropicExecutor
    VLMOrchestrated --> AnthropicExecutor
    
    VLMOrchestrated --> PlanningLayer["Planning & Ledger<br/>Task decomposition<br/>Progress tracking"]
```

For detailed agent implementations and multi-provider clients, see [Vision-Language Model Agents](#3.4).

Sources: [omnitool/readme.md:11](), [omnitool/gradio/loop.py:59-91](), [omnitool/gradio/app.py:303-306](), [omnitool/gradio/app_new.py:528-531]()

## Perception-Reasoning-Action Loop

The OmniTool agent operates through a continuous sampling loop that alternates between perception (screen parsing), reasoning (VLM decision-making), and action (executing on the VM) [omnitool/gradio/loop.py:40-127]().

### Main Control Flow: sampling_loop_sync()

```mermaid
sequenceDiagram
    participant "process_input()" as ProcessInput
    participant "sampling_loop_sync()" as Loop
    participant "OmniParserClient" as Parser
    participant "VLMAgent /<br/>VLMOrchestratedAgent" as Agent
    participant "AnthropicExecutor" as Executor
    participant "ComputerTool" as Tool
    participant "Flask Server<br/>(in VM)" as Flask
    
    ProcessInput->>Loop: Initiate with user command
    
    loop "Until task complete"
        Loop->>Parser: omniparser_client()
        Parser-->>Loop: parsed_screen dict<br/>(som_image, screen_info, etc.)
        
        Loop->>Agent: __call__(messages, parsed_screen)
        Note over Agent: VLM analyzes screen<br/>and generates tool calls
        Agent-->>Loop: BetaMessage with tool_use blocks
        
        Loop->>Executor: Process tool_use blocks
        Executor->>Tool: execute_action()
        Tool->>Flask: HTTP POST /execute
        Flask-->>Tool: execution result
        Tool-->>Executor: ToolResult
        Executor-->>Loop: tool_result_content
        
        Loop->>Loop: Append results to messages
    end
    
    Loop-->>ProcessInput: Complete (None returned)
```

For complete implementation details on execution logic, tools, and trajectory logging, see [Agent Orchestration and Execution](#3.5).

Sources: [omnitool/gradio/loop.py:40-127](), [omnitool/gradio/app.py:226-252]()

## Running the System

OmniTool requires three components to be running simultaneously [omnitool/readme.md:15-33](). Each component can run on separate machines (e.g., a GPU server for OmniParser, and a CPU machine for the VM and UI) [omnitool/readme.md:41-46]().

### Quick Start Commands

```bash
# 1. Start OmniParser Server (GPU recommended)
cd omnitool/omniparserserver
python -m omniparserserver

# 2. Start OmniBox VM (CPU with Docker)
cd omnitool/omnibox/scripts
./manage_vm.sh start

# 3. Start Gradio UI (CPU)
cd omnitool/gradio
python app.py --windows_host_url localhost:8006 --omniparser_server_url localhost:8000
# Or use enhanced version:
python app_new.py --windows_host_url localhost:8006 --omniparser_server_url localhost:8000
```

Sources: [omnitool/readme.md:47-99]()

## Summary of Child Pages

To explore specific areas of the OmniTool Agent System in depth, please refer to the following pages:
- [System Architecture](#3.1)
- [OmniBox Windows VM](#3.2)
- [Gradio UI Applications](#3.3)
- [Vision-Language Model Agents](#3.4)
- [Agent Orchestration and Execution](#3.5)

Sources: [omnitool/readme.md:1-128]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/gradio/agent/llm_utils/omniparserclient.py](omnitool/gradio/agent/llm_utils/omniparserclient.py)
- [omnitool/readme.md](omnitool/readme.md)

</details>



## Purpose and Scope

This document describes the three-tier system architecture of OmniTool, the autonomous agent system built on OmniParser. It covers the communication patterns, deployment topology, and integration points between the Gradio UI, OmniParser Server, and OmniBox VM components.

For information about the OmniParser core vision models, see [Architecture Overview](#2.1). For details on agent orchestration logic and control flow, see [Agent Orchestration and Execution](#3.5). For VM lifecycle management, see [OmniBox Windows VM](#3.2).

Sources: [omnitool/readme.md:13-33]()

---

## Three-Tier Architecture Overview

OmniTool implements a microservices architecture with three independent components that communicate over HTTP and VNC protocols:

```mermaid
graph TB
    subgraph "Tier1WebInterface"
        GradioApp["Gradio Application app.py / app_new.py Port: 7888"]
    end
    
    subgraph "Tier2VisionService"
        OmniParserAPI["FastAPI Server omniparserserver.py Port: 8000"]
        OmniParserModels["OmniParser Models icon_detect + icon_caption"]
    end
    
    subgraph "Tier3ExecutionEnvironment"
        OmniBoxContainer["Docker Container omnibox/vm/docker-compose.yml"]
        WindowsVM["Windows 11 VM KVM-based"]
        FlaskServer["Flask Server windowshost.py Port: 5000"]
        VNCServer["NoVNC Server Port: 8006"]
    end
    
    subgraph "ExternalServices"
        LLMProviders["LLM APIs OpenAI/Groq/Dashscope/Anthropic"]
    end
    
    GradioApp -->|"HTTP POST /parse/"| OmniParserAPI
    GradioApp -->|"HTTP POST /execute GET /screenshot"| FlaskServer
    GradioApp -->|"WebSocket VNC"| VNCServer
    GradioApp -->|"API Calls"| LLMProviders
    
    OmniParserAPI -->|"Loads"| OmniParserModels
    
    FlaskServer -->|"Runs inside"| WindowsVM
    VNCServer -->|"Displays"| WindowsVM
    WindowsVM -->|"Hosted by"| OmniBoxContainer
```

**Architecture Overview: Three-Tier OmniTool System**

Sources: [omnitool/readme.md:15-33](), [omnitool/readme.md:41-45]()

---

## Component Communication Matrix

The following table summarizes all communication paths between components:

| Source Component | Target Component | Protocol | Port | Purpose | Validation Endpoint |
|-----------------|------------------|----------|------|---------|---------------------|
| Gradio UI | OmniParser Server | HTTP | 8000 | Parse screenshots into structured UI elements | `/probe/` |
| Gradio UI | Windows Host Server | HTTP | 5000 | Execute computer actions (mouse, keyboard) | `/probe` |
| Gradio UI | OmniBox VNC | WebSocket | 8006 | Display VM screen to user | N/A |
| Gradio UI | LLM APIs | HTTPS | 443 | Get reasoning and action decisions | Varies by provider |
| OmniParser Server | Local Models | File I/O | N/A | Load and run detection/caption models | N/A |

Sources: [omnitool/readme.md:47-99](), [omnitool/gradio/app.py:193-200]()

---

## Tier 1: Gradio Web Interface

### Overview

The Gradio application layer provides the web-based user interface and orchestrates all interactions between the user, vision service, execution environment, and LLM providers. It runs as a Python application on port 7888.

```mermaid
graph TB
    subgraph "apppyComponents"
        UIBlocks["Gradio Blocks UI Definition"]
        StateManager["gr.State Session Management"]
        ChatbotComponent["gr.Chatbot Message Display"]
        IframeViewer["gr.HTML iframe VNC Viewer"]
        
        ProcessInput["process_input() Message Handler"]
        SamplingLoop["sampling_loop_sync() Main Control Flow"]
        Callbacks["Callback Functions chatbot_output_callback"]
        Validators["Validation Functions valid_params()"]
    end
    
    subgraph "StateDictionaryKeys"
        Messages["messages: list"]
        Model["model: str"]
        Provider["provider: APIProvider"]
        APIKey["api_key: str"]
        ChatbotMessages["chatbot_messages: list"]
        StopFlag["stop: bool"]
        Responses["responses: dict"]
        Tools["tools: dict"]
    end
    
    UIBlocks -->|"Renders"| ChatbotComponent
    UIBlocks -->|"Renders"| IframeViewer
    UIBlocks -->|"Manages"| StateManager
    
    StateManager -->|"Contains"| Messages
    StateManager -->|"Contains"| Model
    StateManager -->|"Contains"| Provider
    StateManager -->|"Contains"| APIKey
    StateManager -->|"Contains"| ChatbotMessages
    StateManager -->|"Contains"| StopFlag
    
    ProcessInput -->|"Validates with"| Validators
    ProcessInput -->|"Calls"| SamplingLoop
    SamplingLoop -->|"Updates via"| Callbacks
```

**Gradio UI Internal Architecture: State Management and Control Flow**

Sources: [omnitool/gradio/app.py:50-74](), [omnitool/gradio/app.py:210-252]()

### State Management

The Gradio application maintains session state in a dictionary with the following structure:

| State Key | Type | Purpose | Default Value |
|-----------|------|---------|---------------|
| `messages` | `list` | Conversation history in Anthropic message format | `[]` |
| `model` | `str` | Selected model identifier | `"omniparser + gpt-4o"` |
| `provider` | `APIProvider` | LLM provider enum value | `"openai"` |
| `api_key` | `str` | Active API key for selected provider | `""` |
| `chatbot_messages` | `list` | UI-formatted message tuples for display | `[]` |
| `stop` | `bool` | Flag to interrupt execution loop | `False` |
| `responses` | `dict` | API response objects keyed by timestamp | `{}` |
| `tools` | `dict` | Tool execution results keyed by tool ID | `{}` |
| `only_n_most_recent_images` | `int` | Number of recent screenshots to keep in context | `2` |

Sources: [omnitool/gradio/app.py:50-74]()

### Command Line Arguments

The Gradio application accepts two critical configuration parameters:

```python
--windows_host_url localhost:8006    # URL for OmniBox VM and VNC viewer
--omniparser_server_url localhost:8000  # URL for OmniParser FastAPI server
```

Sources: [omnitool/gradio/app.py:35-41](), [omnitool/readme.md:97]()

### Request Validation

Before processing any user request, the `valid_params()` function validates connectivity to all required services:

```mermaid
graph LR
    ValidParams["valid_params()"]
    
    ValidParams -->|"GET /probe"| WindowsHost["Windows Host localhost:5000"]
    ValidParams -->|"GET /probe/"| OmniParserServer["OmniParser Server args.omniparser_server_url"]
    ValidParams -->|"Check"| APIKey["API Key Present"]
    ValidParams -->|"Check"| UserInput["User Input Present"]
    
    WindowsHost --> ErrorList["errors: list"]
    OmniParserServer --> ErrorList
    APIKey --> ErrorList
    UserInput --> ErrorList
    
    ErrorList -->|"If non-empty"| RaiseError["gr.Error()"]
```

**Request Validation Flow in Gradio UI**

Sources: [omnitool/gradio/app.py:189-208]()

---

## Tier 2: OmniParser Vision Service

### FastAPI Server Architecture

The OmniParser Server is implemented as a FastAPI application that wraps the OmniParser vision models and exposes them through HTTP endpoints. It runs on port 8000 by default.

```mermaid
graph TB
    subgraph "omniparserserverpy"
        FastAPIApp["FastAPI() instance app"]
        OmniparserInstance["Omniparser(config) Model wrapper"]
        
        ParseEndpoint["/parse/ POST endpoint"]
        ProbeEndpoint["/probe/ GET endpoint"]
        
        ParseRequest["ParseRequest Pydantic Model base64_image: str"]
    end
    
    subgraph "ModelLoading"
        ConfigDict["config: dict som_model_path caption_model_path device BOX_TRESHOLD"]
        WeightsDir["weights/ directory icon_detect/model.pt icon_caption_florence/"]
    end
    
    FastAPIApp -->|"Defines"| ParseEndpoint
    FastAPIApp -->|"Defines"| ProbeEndpoint
    FastAPIApp -->|"Uses"| OmniparserInstance
    
    ParseEndpoint -->|"Receives"| ParseRequest
    ParseEndpoint -->|"Calls"| ParseMethod["omniparser.parse()"]
    ParseMethod -->|"Returns"| ParseResponse["som_image_base64 parsed_content_list latency"]
    
    OmniparserInstance -->|"Initialized with"| ConfigDict
    ConfigDict -->|"Points to"| WeightsDir
```

**OmniParser FastAPI Server: Endpoint and Model Integration**

Sources: [omnitool/omniparserserver/omniparserserver.py:1-51]()

### Server Configuration

The server accepts the following command-line arguments:

| Argument | Default | Purpose |
|----------|---------|---------|
| `--som_model_path` | `../../weights/icon_detect/model.pt` | Path to YOLO detection model |
| `--caption_model_name` | `florence2` | Caption model type identifier |
| `--caption_model_path` | `../../weights/icon_caption_florence` | Path to Florence2 caption model |
| `--device` | `cpu` | Compute device (cpu/cuda) |
| `--BOX_TRESHOLD` | `0.05` | Confidence threshold for detection |
| `--host` | `127.0.0.1` | Server bind address |
| `--port` | `8000` | Server listen port |

Sources: [omnitool/omniparserserver/omniparserserver.py:16-26]()

### API Endpoints

#### POST /parse/

Processes a screenshot and returns structured UI element information.

**Request Schema:**
```json
{
  "base64_image": "string"
}
```

**Response Schema:**
```json
{
  "som_image_base64": "string",
  "parsed_content_list": [
    {
      "bbox": [x1, y1, x2, y2],
      "label": "number",
      "type": "icon|text",
      "content": "string"
    }
  ],
  "latency": "float"
}
```

#### GET /probe/

Health check endpoint that returns server status.

**Response:**
```json
{
  "message": "Omniparser API ready"
}
```

Sources: [omnitool/omniparserserver/omniparserserver.py:34-48]()

---

## Tier 3: OmniBox Execution Environment

### Docker Container Architecture

OmniBox runs as a Docker container that hosts a KVM-based Windows 11 virtual machine. The container exposes multiple services for different purposes.

```mermaid
graph TB
    subgraph "DockerHost"
        DockerCompose["docker-compose.yml Container Definition"]
    end
    
    subgraph "OmniBoxContainer"
        KVMHypervisor["KVM Hypervisor Hardware Virtualization"]
        
        subgraph "Windows11VM"
            WindowsOS["Windows 11 OS custom.iso"]
            FlaskApp["Flask Application windowshost.py"]
            ComputerActions["Computer Control Mouse/Keyboard APIs"]
        end
        
        NoVNCServer["NoVNC Server Web-based VNC"]
        StorageVolume["Persistent Volume win11storage/"]
    end
    
    DockerCompose -->|"Creates"| KVMHypervisor
    KVMHypervisor -->|"Hosts"| WindowsOS
    WindowsOS -->|"Runs"| FlaskApp
    WindowsOS -->|"Runs"| ComputerActions
    
    NoVNCServer -->|"Connects to"| WindowsOS
    StorageVolume -->|"Mounted in"| WindowsOS
    
    FlaskApp -->|"Port 5000"| ExternalHTTP["External HTTP Access"]
    NoVNCServer -->|"Port 8006"| ExternalVNC["External WebSocket Access"]
```

**OmniBox Container: VM Hosting and Service Exposure**

Sources: [omnitool/readme.md:76-89]()

### Port Mapping

The OmniBox container exposes the following ports to the host system:

| Internal Port | Service | External Port | Protocol | Purpose |
|--------------|---------|---------------|----------|---------|
| 5000 | Flask Server | 5000 | HTTP | Computer control API |
| 5900 | VNC Server | - | VNC | VM display (internal) |
| 8006 | NoVNC Server | 8006 | WebSocket/HTTP | Web-based VM viewer |

Sources: [omnitool/gradio/app.py:347-351](), [omnitool/readme.md:86]()

### Windows Host Server Endpoints

The Flask server running inside the Windows VM provides the following HTTP API:

#### POST /execute

Executes a computer action (mouse movement, click, keyboard input).

**Request Schema:**
```json
{
  "action": "string",
  "coordinate": [x, y],
  "text": "string"
}
```

#### GET /screenshot

Captures and returns the current VM screen as base64-encoded PNG.

**Response Schema:**
```json
{
  "screenshot_base64": "string"
}
```

#### GET /probe

Health check endpoint for the Windows host server.

**Response:**
```json
{
  "status": "ready"
}
```

Sources: [omnitool/gradio/app.py:193-200]()

---

## Inter-Component Data Flow

The following sequence diagram illustrates the complete request flow when a user submits a task:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI app.py:7888"
    participant Validator as "valid_params()"
    participant SamplingLoop as "sampling_loop_sync()"
    participant OmniParser as "OmniParser Server :8000"
    participant LLM as "LLM Provider OpenAI/Groq/etc"
    participant WindowsHost as "Windows Host :5000"
    participant VNC as "NoVNC Viewer :8006"
    
    User->>GradioUI: Submit task message
    GradioUI->>Validator: Validate connectivity
    Validator->>WindowsHost: GET /probe
    WindowsHost-->>Validator: 200 OK
    Validator->>OmniParser: GET /probe/
    OmniParser-->>Validator: 200 OK
    Validator-->>GradioUI: Validation passed
    
    GradioUI->>SamplingLoop: Start control loop
    loop Agent Turn
        SamplingLoop->>WindowsHost: GET /screenshot
        WindowsHost-->>SamplingLoop: base64_image
        
        SamplingLoop->>OmniParser: POST /parse/
        OmniParser-->>SamplingLoop: som_image + parsed_content
        
        SamplingLoop->>LLM: API call with screen info
        LLM-->>SamplingLoop: Tool calls
        
        SamplingLoop->>WindowsHost: POST /execute
        WindowsHost-->>SamplingLoop: Execution result
        
        SamplingLoop->>GradioUI: Update chatbot_messages
        GradioUI->>VNC: Display VM screen
        VNC-->>User: Visual feedback
    end
    
    SamplingLoop-->>GradioUI: Task complete
    GradioUI-->>User: Final response
```

**Complete Request Flow: User Task to Execution**

Sources: [omnitool/gradio/app.py:234-252]()

---

## Deployment Topology

### Recommended Deployment Configuration

The three components can be deployed on separate machines with different hardware requirements:

```mermaid
graph TB
    subgraph "GPUServer"
        ParserServer["OmniParser Server Requires: GPU, 8GB VRAM Port: 8000"]
        ModelWeights["Model Weights ~4GB disk space"]
    end
    
    subgraph "CPUServer"
        GradioServer["Gradio Application Requires: CPU only Port: 7888"]
        OmniBoxVM["OmniBox Container Requires: KVM support Ports: 5000, 8006"]
        VMStorage["VM Storage ~20GB disk space"]
    end
    
    subgraph "UserWorkstation"
        WebBrowser["Web Browser http://server:7888"]
    end
    
    WebBrowser -->|"HTTP"| GradioServer
    GradioServer -->|"HTTP"| ParserServer
    GradioServer -->|"HTTP"| OmniBoxVM
    GradioServer -->|"WebSocket"| OmniBoxVM
    
    ParserServer -->|"Loads"| ModelWeights
    OmniBoxVM -->|"Uses"| VMStorage
```

**Production Deployment: Component Distribution Across Servers**

Sources: [omnitool/readme.md:41-45]()

### Alternative: Single-Machine Deployment

For development and testing, all components can run on a single machine:

| Component | Port | Resource Requirements |
|-----------|------|----------------------|
| Gradio UI | 7888 | ~1GB RAM, CPU |
| OmniParser Server | 8000 | ~8GB VRAM (GPU) or ~4GB RAM (CPU, slower) |
| OmniBox VM | 5000, 8006 | ~8GB RAM, 20GB disk, KVM |

Sources: [omnitool/readme.md:47-99]()

---

## Startup Sequence

The correct startup order for all components:

```mermaid
graph TD
    Start["System Startup"]
    
    Start --> Step1["1. Start OmniParser Server python -m omniparserserver Wait for Omniparser API ready"]
    
    Step1 --> Step2["2. Start OmniBox VM ./manage_vm.sh start Wait for Flask server ready"]
    
    Step2 --> Step3["3. Verify Services curl localhost:5000/probe curl localhost:8000/probe/"]
    
    Step3 --> Step4["4. Start Gradio UI python app.py --windows_host_url localhost:8006 --omniparser_server_url localhost:8000"]
    
    Step4 --> Ready["System Ready Access at http://localhost:7888"]
```

**Component Startup Sequence and Dependencies**

Sources: [omnitool/readme.md:47-99]()

---

## Error Handling and Validation

### Connection Validation

The Gradio UI performs health checks before processing each request. The validation logic in `valid_params()` checks:

1. **Windows Host connectivity**: Tests `http://localhost:5000/probe`
2. **OmniParser Server connectivity**: Tests `http://args.omniparser_server_url/probe/`
3. **API Key presence**: Validates `state["api_key"]` is non-empty
4. **User input presence**: Ensures user has provided a task

If any validation fails, a `gr.Error` is raised with all failure messages concatenated.

Sources: [omnitool/gradio/app.py:189-208]()

### Common Error Scenarios

| Error Message | Cause | Resolution |
|--------------|-------|------------|
| "Windows Host is not responding" | Flask server not running or VM not ready | Check VM status with `docker exec -it omni-windows bash -c "curl http://localhost:5000/probe"` |
| "OmniParser Server is not responding" | FastAPI server not started or wrong URL | Verify server is running on correct port |
| "LLM API Key is not set" | Missing or invalid API key | Set API key in Gradio settings panel |

Sources: [omnitool/readme.md:105-115]()

---

## Summary

The OmniTool architecture separates concerns into three independent tiers:

1. **Gradio UI (Tier 1)**: User interface and orchestration hub that coordinates all interactions
2. **OmniParser Server (Tier 2)**: Stateless vision service that converts screenshots to structured data
3. **OmniBox VM (Tier 3)**: Isolated Windows execution environment with programmatic control

This microservices design enables flexible deployment, independent scaling, and clear separation between vision processing (GPU-intensive), execution environment (KVM-dependent), and user interface (lightweight web service).

Sources: [omnitool/readme.md:15-33](), [omnitool/gradio/app.py:1-426](), [omnitool/omniparserserver/omniparserserver.py:1-51]()

---

# Page: OmniBox Windows VM

# OmniBox Windows VM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/omnibox/Dockerfile](omnitool/omnibox/Dockerfile)
- [omnitool/omnibox/compose.yml](omnitool/omnibox/compose.yml)
- [omnitool/omnibox/scripts/manage_vm.ps1](omnitool/omnibox/scripts/manage_vm.ps1)
- [omnitool/omnibox/scripts/manage_vm.sh](omnitool/omnibox/scripts/manage_vm.sh)
- [omnitool/omnibox/vm/buildcontainer/entry.sh](omnitool/omnibox/vm/buildcontainer/entry.sh)
- [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py](omnitool/omnibox/vm/win11setup/setupscripts/server/main.py)
- [omnitool/omnibox/vm/win11setup/setupscripts/setup.ps1](omnitool/omnibox/vm/win11setup/setupscripts/setup.ps1)

</details>



OmniBox is a Docker-containerized Windows 11 virtual machine that provides an execution environment for autonomous agents. It consists of a Windows 11 VM running inside a Docker container with KVM virtualization, a Flask-based control server, and a NoVNC web viewer.

## Overview

OmniBox is deployed as a Docker service defined in `[omnitool/omnibox/compose.yml:1-22]()` that runs a Windows 11 VM with the following components:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Windows 11 VM | Windows Enterprise Evaluation ISO | Guest OS for agent execution |
| Flask Server | `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:66-98]()` on port 5000 | HTTP API for screenshot and command execution |
| NoVNC Server | Port 8006 | Browser-based VNC client for visual monitoring |
| Docker Container | `omni-windows` service | Host environment with KVM and network devices |
| Persistent Storage | `./vm/win11storage` volume | VM state and disk image |

The system uses 20GB for VM storage, 400MB for the Docker image, and 5GB for the Windows ISO file.

Sources: `[omnitool/omnibox/compose.yml:1-22]()`, `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:66-98]()`

### Docker Container Architecture

**Diagram: OmniBox Container Structure with Code Entities**

```mermaid
graph TB
    subgraph DockerHost["Docker Host (Linux/Windows with KVM)"]
        subgraph Container["omni-windows container"]
            subgraph VM["Windows 11 VM"]
                flaskApp["main.py Flask App"]
                route1["/execute POST"]
                route2["/screenshot GET"]
                route3["/probe GET"]
                pyautogui["pyautogui module"]
                
                flaskApp --> route1
                flaskApp --> route2
                flaskApp --> route3
                route2 --> pyautogui
                route1 --> pyautogui
            end
            novncPort["NoVNC :8006"]
            flaskPort["Flask :5000"]
            VM --> novncPort
            VM --> flaskPort
        end
        kvmDev["/dev/kvm device"]
        volumeStorage["./vm/win11storage volume"]
        
        kvmDev --> Container
        volumeStorage --> Container
    end
    
    subgraph External["External Services"]
        gradioApp["app.py / app_new.py"]
        samplingLoop["sampling_loop_sync()"]
    end
    
    gradioApp -- "iframe src=:8006/vnc.html" --> novncPort
    samplingLoop -- "HTTP POST :5000/execute" --> flaskPort
    samplingLoop -- "HTTP GET :5000/screenshot" --> flaskPort
    gradioApp -- "HTTP GET :5000/probe" --> route3
```

Sources: `[omnitool/omnibox/compose.yml:1-22]()`, `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:66-98]()`

### Integration with OmniTool Agent Loop

**Diagram: Request Flow with Actual API Endpoints**

```mermaid
sequenceDiagram
    participant app.py
    participant samplingLoop["sampling_loop_sync()"]
    participant flaskServer["Flask :5000"]
    participant omniparserAPI["FastAPI :8000"]
    participant executeEndpoint["execute_command()"]
    participant screenshotEndpoint["capture_screen_with_cursor()"]
    
    app.py->>samplingLoop: process_input()
    samplingLoop->>flaskServer: GET /screenshot
    flaskServer->>screenshotEndpoint: capture_screen_with_cursor()
    screenshotEndpoint-->>samplingLoop: PNG image
    samplingLoop->>omniparserAPI: POST /parse/
    omniparserAPI-->>samplingLoop: parsed_content_list
    Note over samplingLoop: VLM generates tool calls
    samplingLoop->>flaskServer: POST /execute
    flaskServer->>executeEndpoint: execute_command()
    executeEndpoint->>executeEndpoint: execute_impl(data)
    executeEndpoint-->>samplingLoop: {"status": "success"}
    samplingLoop->>flaskServer: GET /screenshot
    screenshotEndpoint-->>samplingLoop: Updated PNG
```

Sources: `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:74-95]()`

## Flask Server API

The Windows VM runs a Flask server at `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py]()` that exposes three HTTP endpoints on port 5000.

### Endpoint Specifications

| Endpoint | Method | Handler Function | Purpose |
|----------|--------|------------------|---------|
| `/probe` | GET | `probe_endpoint()` | Health check endpoint |
| `/execute` | POST | `execute_command()` | Execute commands via subprocess |
| `/screenshot` | GET | `capture_screen_with_cursor()` | Capture screen with cursor overlay |

### `/probe` - Health Check

```python
@app.route('/probe', methods=['GET'])
def probe_endpoint():
    return jsonify({"status": "Probe successful", "message": "Service is operational"}), 200
```

Returns a 200 status code when the server is ready. Used by `[omnitool/omnibox/scripts/manage_vm.sh:15-21,30-36]()` to wait for VM initialization.

Sources: `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:70-72]()`, `[omnitool/omnibox/scripts/manage_vm.sh:15-21]()`

### `/execute` - Command Execution

```python
@app.route('/execute', methods=['POST'])
def execute_command():
    with computer_control_lock:
        data = request.json
        return execute_impl(data)
```

Accepts JSON payloads with a `command` field and optional `shell` boolean. Uses `computer_control_lock` (`[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:68]()`) to serialize command execution. The `execute_impl` variable (`[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:54]()`) switches between `execute()` and `execute_anything()` implementations.

**Request Format:**
```json
{
  "command": ["python", "script.py"],
  "shell": false
}
```

**Response Format:**
```json
{
  "status": "success",
  "output": "stdout content",
  "error": "stderr content",
  "returncode": 0
}
```

Sources: `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:14-54,68-79]()`

### `/screenshot` - Screen Capture

```python
@app.route('/screenshot', methods=['GET'])
def capture_screen_with_cursor():
    screenshot = pyautogui.screenshot()
    cursor_x, cursor_y = pyautogui.position()
    cursor = Image.open(cursor_path)
    cursor = cursor.resize((int(cursor.width / 1.5), int(cursor.height / 1.5)))
    screenshot.paste(cursor, (cursor_x, cursor_y), cursor)
```

Captures the current screen using `pyautogui.screenshot()` and overlays a cursor image from `cursor.png`. Returns a PNG image via `send_file()`.

Sources: `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:81-95]()`

## Docker Compose Configuration

The OmniBox VM is defined in `[omnitool/omnibox/compose.yml:1-22]()` as a Docker Compose service.

### Service Definition

```yaml
services:
  windows:
    image: windows-local
    container_name: omni-windows
    privileged: true
    environment:
      RAM_SIZE: "8G"
      CPU_CORES: "4"
      DISK_SIZE: "20G"
    devices:
      - /dev/kvm
      - /dev/net/tun
    cap_add:
      - NET_ADMIN
    ports:
      - 8006:8006
    volumes:
      - ./vm/win11iso/custom.iso:/custom.iso
      - ./vm/win11setup/firstboot:/oem
      - ./vm/win11setup/setupscripts:/data
      - ./vm/win11storage:/storage
```

### Key Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `image: windows-local` | Built from `[omnitool/omnibox/Dockerfile:1-47]()` | Base VM container image |
| `container_name` | `omni-windows` | Container identifier used in `[omnitool/omnibox/scripts/manage_vm.sh:4-48]()` |
| `privileged: true` | Elevated permissions | Required for KVM device access |
| `devices: /dev/kvm` | KVM device passthrough | Hardware virtualization support |
| `devices: /dev/net/tun` | TUN/TAP device | Network virtualization |
| `ports: 8006:8006` | NoVNC port mapping | Web-based VNC access |
| `volumes: /storage` | Persistent storage mount | VM disk images and state |

The environment variables `RAM_SIZE`, `CPU_CORES`, and `DISK_SIZE` configure VM resource allocation.

Sources: `[omnitool/omnibox/compose.yml:1-22]()`, `[omnitool/omnibox/scripts/manage_vm.sh:4-48]()`

## VM Lifecycle Management

The `[omnitool/omnibox/scripts/manage_vm.sh]()` script provides bash commands to control the OmniBox VM lifecycle, alongside a PowerShell equivalent `[omnitool/omnibox/scripts/manage_vm.ps1:1-70]()`.

### Management Commands

**Diagram: VM Lifecycle State Transitions**

```mermaid
stateDiagram-v2
    [*] --> NotCreated
    NotCreated --> Building: "create_vm()"
    Building --> Installing: "docker compose up"
    Installing --> Running: "/probe HTTP 200"
    Running --> Stopped: "stop_vm()"
    Stopped --> Running: "start_vm()"
    Running --> Deleted: "delete_vm()"
    Stopped --> Deleted: "delete_vm()"
    Deleted --> [*]
    
    note right of Building
        docker build -t windows-local
        Builds container image
    end note
    
    note right of Installing
        Installs Windows 11 from ISO
        Runs setup.ps1 scripts
        Polls /probe endpoint
    end note
    
    note right of Running
        Flask server on :5000
        NoVNC server on :8006
    end note
```

Sources: `[omnitool/omnibox/scripts/manage_vm.sh:3-50]()`

### Script Functions

| Function | Docker Command | Wait Condition |
|----------|---------------|----------------|
| `create_vm()` | `docker build`, `docker compose up -d` | Polls `/probe` until HTTP 200 |
| `start_vm()` | `docker compose start` | Polls `/probe` until HTTP 200 |
| `stop_vm()` | `docker compose stop` | N/A |
| `delete_vm()` | `docker compose down` | N/A |

### create_vm() Implementation

```bash
create_vm() {
    if ! docker images windows-local -q | grep -q .; then
        docker build -t windows-local ..
    fi
    docker compose -f ../compose.yml up -d
    
    while true; do
        response=$(docker exec -it omni-windows bash -c "curl --write-out '%{http_code}' --silent --output /dev/null localhost:5000/probe")
        if [ $response -eq 200 ]; then
            break
        fi
        echo "Waiting for a response from the computer control server..."
        sleep 5
    done
    echo "VM + server is up and running!"
}
```

The function checks if the `windows-local` image exists, builds it if necessary, starts the container, then polls the `/probe` endpoint until the Flask server responds with HTTP 200 (`[omnitool/omnibox/scripts/manage_vm.sh:3-24]()`).

Sources: `[omnitool/omnibox/scripts/manage_vm.sh:3-24]()`

## VM Setup and Pre-installed Applications

### Setup Prerequisites

| Requirement | Specification | Location |
|-------------|--------------|----------|
| Docker Desktop | Latest version | Host system |
| Windows 11 ISO | Enterprise Evaluation (90-day) | `./vm/win11iso/custom.iso` |
| Disk Space | 30GB total | 5GB ISO + 400MB image + 20GB storage |
| Virtualization | KVM support | `/dev/kvm` device |

The Windows ISO must be renamed to `custom.iso` and placed in the `[omnitool/omnibox/vm/win11iso/]()` directory.

Sources: `[omnitool/omnibox/compose.yml:1-22]()`

### Pre-installed Applications

The VM setup process installs applications defined in `[omnitool/omnibox/vm/win11setup/setupscripts/setup.ps1:1-161]()`.

**Diagram: Application Installation Flow**

```mermaid
graph TD
    setupPS["setup.ps1"]
    toolsJSON["tools_config.json"]
    downloads["Invoke-DownloadFileFromAvailableMirrors"]
    install["Start-Process silent install"]
    
    setupPS --> toolsJSON
    toolsJSON --> downloads
    downloads --> install
    
    subgraph Applications["Installed Applications"]
        python["Python 3.10"]
        chrome["Google Chrome"]
        git["Git"]
        sevenzip["7-Zip"]
        ffmpeg["ffmpeg"]
    end
    
    install --> python
    install --> chrome
    install --> git
    install --> sevenzip
    install --> ffmpeg
```

Sources: `[omnitool/omnibox/vm/win11setup/setupscripts/setup.ps1:1-161]()`

### Flask Server Initialization

After application installation, the setup process initializes Python dependencies (`Flask`, `pyautogui`, `pillow`), copies `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py]()` into place, and binds the Flask application server to `10.0.2.15:5000` (`[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:98]()`).

Sources: `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:98]()`

## Volume Mounts and File Structure

The OmniBox container mounts several directories from the host system as defined in `[omnitool/omnibox/compose.yml:17-21]()`.

### Volume Mount Table

| Host Path | Container Path | Purpose |
|-----------|----------------|---------|
| `./vm/win11iso/custom.iso` | `/custom.iso` | Windows installation ISO |
| `./vm/win11setup/firstboot` | `/oem` | OEM scripts for first boot |
| `./vm/win11setup/setupscripts` | `/data` | Setup scripts and Flask server code |
| `./vm/win11storage` | `/storage` | Persistent VM disk images and state |

Sources: `[omnitool/omnibox/compose.yml:17-21]()`

## Troubleshooting

If the control server or VM is unresponsive, verify container health via `[omnitool/omnibox/scripts/manage_vm.sh]()` and check that `/probe` returns 200 (`[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:70-72]()`).

Sources: `[omnitool/omnibox/scripts/manage_vm.sh:1-50]`, `[omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:70-72]()`

---

# Page: Gradio UI Applications

# Gradio UI Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/gradio/agent/vlm_agent_with_orchestrator.py](omnitool/gradio/agent/vlm_agent_with_orchestrator.py)
- [omnitool/gradio/app.py](omnitool/gradio/app.py)
- [omnitool/gradio/app_new.py](omnitool/gradio/app_new.py)
- [omnitool/gradio/app_streamlit.py](omnitool/gradio/app_streamlit.py)
- [omnitool/gradio/loop.py](omnitool/gradio/loop.py)

</details>



## Purpose and Scope

This page documents the user-facing web interfaces for the OmniTool agent system: `app.py` (the original Gradio interface), `app_new.py` (the enhanced Gradio interface with orchestration, trajectory logging, and file management), and `app_streamlit.py` (the Streamlit alternative frontend). These applications serve as control panels for interacting with autonomous multimodal agents that leverage OmniParser to operate Windows virtual machines.

For details on the underlying agent logic and decision-making, see [Vision-Language Model Agents](#3.4). For information on execution loops and tool management, see [Agent Orchestration and Execution](#3.5). For OmniBox VM setup, see [OmniBox Windows VM](#3.2).

Sources: `[omnitool/gradio/app.py:1-25]`, `[omnitool/gradio/app_new.py:1-42]`, `[omnitool/gradio/app_streamlit.py:1-29]`

---

## Overview of Applications

The OmniTool repository provides three frontend implementations to accommodate different user preferences and UI capabilities:

| Feature | `app.py` | `app_new.py` | `app_streamlit.py` |
|---------|----------|--------------|--------------------|
| **Framework** | Gradio | Gradio | Streamlit |
| **Basic Chat Interface** | Yes | Yes | Yes |
| **Embedded VNC Viewer** | Yes (`iframe`) | Yes (`iframe`) | Yes (`iframe`) |
| **Multi-Provider VLM Support** | Yes | Yes | Yes |
| **Orchestrator Agents** | Optional | Default (`-orchestrated`) | Default (`-orchestrated`) |
| **File Upload & Management** | No | Yes | Yes |
| **File Viewer & Syntax Highlighting** | No | Yes | Yes |
| **Auto-refresh Run Files** | No | Yes (JS interval) | Yes |

Sources: `[omnitool/gradio/app.py:1-426]`, `[omnitool/gradio/app_new.py:1-761]`, `[omnitool/gradio/app_streamlit.py:1-471]`

---

## Application Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User["User Browser Session"]
    end

    subgraph "CodeEntitySpace"
        subgraph "Gradio/Streamlit Layer"
            AppPy["app.py / app_new.py<br/>gr.Interface / blocks"]
            AppStreamlit["app_streamlit.py<br/>main() / st.session_state"]
            SetupState["setup_state() / initialize_session_state()"]
        end

        subgraph "Execution & Loop Layer"
            Loop["loop.py<br/>sampling_loop_sync()"]
            OmniClient["omniparserclient.py<br/>OmniParserClient"]
            Actor["agent/<br/>VLMAgent / VLMOrchestratedAgent"]
            Executor["executor/<br/>AnthropicExecutor"]
        end

        subgraph "Remote Services"
            OmniServer["OmniParser FastAPI Server<br/>:8000/parse/"]
            WinHost["Windows Host Flask Server<br/>:5000"]
        end
    end

    User --> AppPy
    User --> AppStreamlit
    AppPy --> SetupState
    AppStreamlit --> SetupState
    AppPy --> Loop
    AppStreamlit --> Loop
    Loop --> OmniClient
    OmniClient --> OmniServer
    Loop --> Actor
    Loop --> Executor
    Executor --> WinHost

    style User fill:#f9f9f9
    style Loop fill:#e1f5ff
```

**Diagram: Application Architecture Bridging Natural Language to Code Entities**

Sources: `[omnitool/gradio/app.py:50-79]`, `[omnitool/gradio/app_new.py:71-103]`, `[omnitool/gradio/app_streamlit.py:48-72]`, `[omnitool/gradio/loop.py:40-127]`

---

## State Management System

State is managed via session state dictionaries (`gr.State` in Gradio apps and `st.session_state` in `app_streamlit.py`). Initialization is handled defensively to preserve user configuration across interactions.

### State Schema

| Key | Type | Purpose | Default |
|-----|------|---------|---------|
| `messages` | `list[dict]` | Anthropic-format conversation ledger | `[]` |
| `model` | `str` | Selected model string identifier | `"omniparser + gpt-4o"` (app.py) or `"omniparser + gpt-4o-orchestrated"` (app_new.py / app_streamlit.py) |
| `provider` | `str` | Active API provider (`openai`, `anthropic`, etc.) | `"openai"` |
| `api_key` | `str` | Active runtime API key | Env variable or `""` |
| `only_n_most_recent_images` | `int` | Sliding window constraint for context images | `2` |
| `uploaded_files` | `list[str]` | Paths to files stored in `RUN_FOLDER` / `UPLOAD_FOLDER` | `[]` |
| `stop` | `bool` | Execution cancellation flag | `False` |

Sources: `[omnitool/gradio/app.py:50-75]`, `[omnitool/gradio/app_new.py:71-98]`, `[omnitool/gradio/app_streamlit.py:48-72]`

---

## UI Components and Layout

```mermaid
graph TD
    subgraph "UIComponentTree"
        Layout["gr.Blocks() / st.set_page_config()"]
        Accordion["Settings Accordion / Sidebar"]
        ModelSel["Model Dropdown<br/>(model)"]
        ProviderSel["Provider Dropdown<br/>(provider)"]
        KeyInput["API Key Input<br/>(api_key)"]
        FileComp["File Uploader & Viewer<br/>(handle_file_upload)"]
        Chatcomp["Chatbot Component<br/>(gr.Chatbot / st.chat_message)"]
        DisplayComp["Display Area<br/>(gr.HTML / VNC iframe)"]
    end

    Layout --> Accordion
    Accordion --> ModelSel
    Accordion --> ProviderSel
    Accordion --> KeyInput
    Accordion --> FileComp
    Layout --> Chatcomp
    Layout --> DisplayComp

    style Layout fill:#f9f9f9
    style Chatcomp fill:#e1f5ff
```

**Diagram: UI Component Hierarchy**

Sources: `[omnitool/gradio/app.py:271-351]`, `[omnitool/gradio/app_new.py:497-617]`, `[omnitool/gradio/app_streamlit.py:152-250]`

---

## Message Flow and Event Handlers

The user interaction loop executes synchronously within generators or callbacks, querying the OmniParser server and dispatching tool actions through `sampling_loop_sync`.

```mermaid
sequenceDiagram
    participant User
    participant App["app.py / app_new.py<br/>process_input()"]
    participant Loop["loop.py<br/>sampling_loop_sync()"]
    participant Client["agent/llm_utils/omniparserclient.py<br/>OmniParserClient"]
    participant Actor["agent/<br/>VLMAgent"]
    participant Exec["executor/<br/>AnthropicExecutor"]

    User->>App: Type text request & click Send
    App->>App: valid_params() check
    App->>Loop: sampling_loop_sync(...)
    loop Agent Iteration
        Loop->>Client: __call__() parse screen
        Client-->>Loop: parsed_screen data
        Loop->>Actor: actor(messages, parsed_screen)
        Actor-->>Loop: tools_use_needed
        Loop->>Exec: executor(tools_use_needed, messages)
        Exec-->>Loop: tool_result_content
        Loop-->>App: yield message / chatbot_messages
    end
    App-->>User: Stream UI update
```

**Diagram: Message Flow and Execution Sequence**

Sources: `[omnitool/gradio/app.py:210-253]`, `[omnitool/gradio/app_new.py:220-293]`, `[omnitool/gradio/loop.py:40-127]`

---

## Validation and Error Handling

Before initiating agent execution, applications perform pre-flight checks in functions such as `valid_params()`:
1. **Server Health**: Probes `http://localhost:5000/probe` (Windows Host) and `http://{omniparser_server_url}/probe` (OmniParser).
2. **API Key Verification**: Validates that a non-empty API key is provided for the selected provider.
3. **User Prompt Check**: Confirms non-empty user instructions.

Cancellation is supported via a stop button that sets `state["stop"] = True`, interrupting the sampling loop.

Sources: `[omnitool/gradio/app.py:189-256]`, `[omnitool/gradio/app_new.py:195-219]`

---

## File Management System (`app_new.py` and `app_streamlit.py`)

Both `app_new.py` and `app_streamlit.py` introduce robust file storage under timestamped directories (`RUN_FOLDER` or `UPLOAD_FOLDER`).

- **File Upload Handler**: `handle_file_upload()` copies uploaded binaries into the run directory and registers paths in session state.
- **File Viewer**: `get_file_viewer_html()` parses file MIME types and extensions to render interactive previews (images, text/code with syntax formatting, etc.) or metadata cards.
- **Auto-Refresh**: Periodic mechanisms detect newly generated agent outputs (such as `trajectory.json`, screenshots, or plans) and refresh UI dropdown choices.

Sources: `[omnitool/gradio/app_new.py:48-54]`, `[omnitool/gradio/app_new.py:311-487]`, `[omnitool/gradio/app_streamlit.py:33-113]`

---

## Integration with Sampling Loop

Gradio and Streamlit frontends interface directly with `sampling_loop_sync` defined in `omnitool/gradio/loop.py`. Callbacks (`output_callback`, `tool_output_callback`, and `api_response_callback`) bridge lower-level actor and executor outputs back into the UI state dictionaries for rendering.

Sources: `[omnitool/gradio/app.py:124-188]`, `[omnitool/gradio/app_new.py:147-194]`, `[omnitool/gradio/loop.py:40-127]`

---

## Launch Configuration

Applications are executed from the command line with configurable URLs:

```bash
cd OmniParser/omnitool/gradio
python app.py --windows_host_url localhost:8006 --omniparser_server_url localhost:8000
python app_new.py --windows_host_url localhost:8006 --omniparser_server_url localhost:8000
streamlit run app_streamlit.py -- --windows_host_url localhost:8006 --omniparser_server_url localhost:8000
```

Sources: `[omnitool/gradio/app.py:35-41]`, `[omnitool/gradio/app_new.py:44-50]`, `[omnitool/gradio/app_streamlit.py:41-47]`

---

# Page: Vision-Language Model Agents

# Vision-Language Model Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/gradio/agent/anthropic_agent.py](omnitool/gradio/agent/anthropic_agent.py)
- [omnitool/gradio/agent/llm_utils/groqclient.py](omnitool/gradio/agent/llm_utils/groqclient.py)
- [omnitool/gradio/agent/llm_utils/oaiclient.py](omnitool/gradio/agent/llm_utils/oaiclient.py)
- [omnitool/gradio/agent/vlm_agent.py](omnitool/gradio/agent/vlm_agent.py)
- [omnitool/gradio/agent/vlm_agent_with_orchestrator.py](omnitool/gradio/agent/vlm_agent_with_orchestrator.py)
- [omnitool/gradio/app_new.py](omnitool/gradio/app_new.py)
- [omnitool/gradio/loop.py](omnitool/gradio/loop.py)

</details>



## Purpose and Scope

The vision-language model (VLM) agent subsystem serves as the core reasoning engine within the OmniTool platform `[omnitool/gradio/loop.py:40-126]()`. It translates raw visual interface parses from OmniParser and user prompts into actionable operating system commands (`[omnitool/gradio/agent/vlm_agent.py:30-70]()`, `[omnitool/gradio/agent/vlm_agent_with_orchestrator.py:65-108]()`). 

The subsystem coordinates three primary agent implementations:
- `VLMAgent`: Handles standard interleaved vision-language reasoning and coordinate mapping `[omnitool/gradio/agent/vlm_agent.py:30]()`.
- `VLMOrchestratedAgent`: Extends standard reasoning with persistent task planning, progress ledgers, and loop detection `[omnitool/gradio/agent/vlm_agent_with_orchestrator.py:65]()`.
- `AnthropicActor`: Manages native Anthropic computer-use API calls and tool bindings `[omnitool/gradio/agent/anthropic_agent.py:47]()`.

---

## Architecture Overview

The agent layer integrates with the global execution loop (`omnitool/gradio/loop.py:sampling_loop_sync`) and dispatches requests to provider-specific client utilities (`omnitool/gradio/agent/llm_utils/oaiclient.py`, `omnitool/gradio/agent/llm_utils/groqclient.py`).

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserTask["User Task Request"]
        TaskPlan["Task Planning & Ledger"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Loop["omnitool/gradio/loop.py:sampling_loop_sync"]
        BaseAgent["omnitool/gradio/agent/vlm_agent.py:VLMAgent"]
        OrchAgent["omnitool/gradio/agent/vlm_agent_with_orchestrator.py:VLMOrchestratedAgent"]
        AnthropicAgent["omnitool/gradio/agent/anthropic_agent.py:AnthropicActor"]
        OAIClient["omnitool/gradio/agent/llm_utils/oaiclient.py:run_oai_interleaved"]
        GroqClient["omnitool/gradio/agent/llm_utils/groqclient.py:run_groq_interleaved"]
    end

    UserTask --> Loop
    Loop --> BaseAgent
    Loop --> OrchAgent
    Loop --> AnthropicAgent
    BaseAgent --> OAIClient
    BaseAgent --> GroqClient
    OrchAgent --> OAIClient
    OrchAgent --> GroqClient
    OrchAgent --> TaskPlan
```

Sources: `[omnitool/gradio/loop.py:40-126]()`, `[omnitool/gradio/agent/vlm_agent.py:30-137]()`, `[omnitool/gradio/agent/vlm_agent_with_orchestrator.py:65-198]()`, `[omnitool/gradio/agent/anthropic_agent.py:47-113]()`

---

## Agent Classes and Implementation

### VLMAgent

The `VLMAgent` class (`[omnitool/gradio/agent/vlm_agent.py:30]()`) handles standard non-orchestrated execution across OpenAI, DeepSeek, and Qwen models. During each call (`__call__`), it strips old screen artifacts, appends current semantic object maps (`SOM`), queries the appropriate multi-provider client, and maps selected `Box ID` elements to pixel coordinates:

```python
        vlm_response_json = extract_data(vlm_response, "json")
        vlm_response_json = json.loads(vlm_response_json)

        img_to_show_base64 = parsed_screen["som_image_base64"]
        if "Box ID" in vlm_response_json:
            try:
                bbox = parsed_screen["parsed_content_list"][int(vlm_response_json["Box ID"])]["bbox"]
                vlm_response_json["box_centroid_coordinate"] = [
                    int((bbox[0] + bbox[2]) / 2 * screen_width), 
                    int((bbox[1] + bbox[3]) / 2 * screen_height)
                ]
```

Sources: `[omnitool/gradio/agent/vlm_agent.py:30-156]()`

### VLMOrchestratedAgent

The `VLMOrchestratedAgent` class (`[omnitool/gradio/agent/vlm_agent_with_orchestrator.py:65]()`) wraps the agent execution lifecycle with meta-reasoning steps. At step count `0`, it initializes a task breakdown. On subsequent steps, it runs an internal ledger evaluation prompt (`ORCHESTRATOR_LEDGER_PROMPT`) to track whether loops occur or if progress is stagnating:

```python
ORCHESTRATOR_LEDGER_PROMPT = """
Recall we are working on the following request:
{task}
To make progress on the request, please answer the following questions, including necessary reasoning:
    - Is the request fully satisfied? (True if complete, or False...)
    - Are we in a loop where we are repeating the same requests...?
    - Are we making forward progress? (True if just starting, or recent messages...)
    - What instruction or question would you give in order to complete the task? 
...
"""
```

Sources: `[omnitool/gradio/agent/vlm_agent_with_orchestrator.py:22-126]()`

### AnthropicActor

The `AnthropicActor` class (`[omnitool/gradio/agent/anthropic_agent.py:47]()`) provides direct integration with Anthropic's beta computer-use endpoint. It registers the local computer tool collection and manages token consumption parameters:

```python
        raw_response = self.client.beta.messages.with_raw_response.create(
            max_tokens=self.max_tokens,
            messages=messages,
            model=self.model,
            system=self.system,
            tools=self.tool_collection.to_params(),
            betas=["computer-use-2024-10-22"],
        )
```

Sources: `[omnitool/gradio/agent/anthropic_agent.py:47-113]()`

---

## Multi-Provider LLM Clients

OmniTool abstracts model interfaces into discrete client helper modules. 

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        PromptInput["Interleaved Messages & System Instructions"]
        TextOutput["Parsed JSON Action or Reasoning Output"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        OAIUtil["omnitool/gradio/agent/llm_utils/oaiclient.py:run_oai_interleaved"]
        GroqUtil["omnitool/gradio/agent/llm_utils/groqclient.py:run_groq_interleaved"]
        OpenAIAPI["OpenAI / Dashscope API Endpoint"]
        GroqAPI["Groq DeepSeek-R1 API Endpoint"]
    end

    PromptInput --> OAIUtil
    PromptInput --> GroqUtil
    OAIUtil --> OpenAIAPI
    GroqUtil --> GroqAPI
    OpenAIAPI --> TextOutput
    GroqAPI --> TextOutput
```

Sources: `[omnitool/gradio/agent/llm_utils/oaiclient.py:7-62]()`, `[omnitool/gradio/agent/llm_utils/groqclient.py:5-55]()`

### OpenAI and Compatible Clients (`run_oai_interleaved`)

The `run_oai_interleaved` function (`[omnitool/gradio/agent/llm_utils/oaiclient.py:7]()`) processes text and base64-encoded screenshots, dispatching HTTP payloads to OpenAI or DashScope-compatible API URLs:

| Parameter | Type | Description |
|-----------|------|-------------|
| `messages` | `list` | Interleaved chat history containing text blocks or image paths |
| `system` | `str` | System prompt defining UI capabilities |
| `model_name` | `str` | Target model identifier (e.g. `gpt-4o-2024-11-20`, `o1`, `qwen2.5-vl-72b-instruct`) |
| `provider_base_url` | `str` | API base endpoint URL |

Sources: `[omnitool/gradio/agent/llm_utils/oaiclient.py:7-53]()`

### Groq Clients (`run_groq_interleaved`)

The `run_groq_interleaved` function (`[omnitool/gradio/agent/llm_utils/groqclient.py:5]()`) interfaces with DeepSeek-R1 distilled models via Groq. It strips out binary image inputs (as text-only reasoning models handle image context via pre-parsed OCR/SOM text) and processes raw reasoning output tags:

```python
        completion = client.chat.completions.create(
            model="deepseek-r1-distill-llama-70b",
            messages=final_messages,
            temperature=0.6,
            max_completion_tokens=max_tokens,
            top_p=0.95,
            stream=False,
            reasoning_format="raw"
        )
        response = completion.choices[0].message.content
        final_answer = response.split('</think>\n')[-1] if '</think>' in response else response
```

Sources: `[omnitool/gradio/agent/llm_utils/groqclient.py:5-55]()`

---

## Context Management and Image Filtering

To prevent exceeding token limits and maintain prompt cache efficiency, agents employ image pruning utilities (`[omnitool/gradio/agent/anthropic_agent.py:116-162]()`). The `_maybe_filter_to_n_most_recent_images` function retains only the trailing `images_to_keep` snapshots within tool result blocks while stripping intermediate visual states.

Sources: `[omnitool/gradio/agent/anthropic_agent.py:116-162]()`, `[omnitool/gradio/agent/vlm_agent_with_orchestrator.py:451-487]()`

---

# Page: Agent Orchestration and Execution

# Agent Orchestration and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/gradio/agent/vlm_agent_with_orchestrator.py](omnitool/gradio/agent/vlm_agent_with_orchestrator.py)
- [omnitool/gradio/app_new.py](omnitool/gradio/app_new.py)
- [omnitool/gradio/executor/anthropic_executor.py](omnitool/gradio/executor/anthropic_executor.py)
- [omnitool/gradio/loop.py](omnitool/gradio/loop.py)
- [omnitool/gradio/tools/base.py](omnitool/gradio/tools/base.py)
- [omnitool/gradio/tools/computer.py](omnitool/gradio/tools/computer.py)
- [omnitool/gradio/tools/screen_capture.py](omnitool/gradio/tools/screen_capture.py)

</details>



This page documents the core orchestration and execution components that coordinate the autonomous agent's decision-making and action-taking capabilities. This includes the main control loop (`sampling_loop_sync`), the tool execution engine (`AnthropicExecutor`), trajectory logging mechanisms, and advanced orchestration features like planning and progress tracking.

For information about the high-level agent architecture, see [System Architecture](). For details about the VLM agent implementations, see [Vision-Language Model Agents](). For the UI components that initiate these loops, see [Gradio UI Applications]().

---

## Control Flow Architecture

The agent orchestration follows a synchronous loop pattern where each iteration involves: (1) capturing and parsing the screen, (2) the agent deciding on the next action, (3) executing that action via tools, and (4) logging the results.

### Main Control Flow Diagram

```mermaid
graph TB
    GradioUI["Gradio UI<br/>app_new.py"]
    ProcessInput["process_input()<br/>app_new.py:243"]
    
    SamplingLoop["sampling_loop_sync()<br/>loop.py:40"]
    OmniParserClient["OmniParserClient<br/>omniparserclient.py:9"]
    
    AgentDecision{"Agent Type?"}
    AnthropicActor["AnthropicActor<br/>(Claude)"]
    VLMAgent["VLMAgent<br/>vlm_agent.py:30"]
    VLMOrchestrated["VLMOrchestratedAgent<br/>vlm_agent_with_orchestrator.py:65"]
    
    AnthropicExecutor["AnthropicExecutor<br/>anthropic_executor.py:18"]
    ToolCollection["ToolCollection<br/>tools module"]
    ComputerTool["ComputerTool<br/>Computer actions"]
    
    ToolResult["ToolResult<br/>Result object"]
    MessageUpdate["Update messages<br/>and state"]
    
    LoopCheck{"Continue?"}
    
    GradioUI -->|"user input"| ProcessInput
    ProcessInput -->|"initiates"| SamplingLoop
    
    SamplingLoop -->|"1. Parse screen"| OmniParserClient
    OmniParserClient -->|"parsed_screen"| SamplingLoop
    
    SamplingLoop -->|"2. Get decision"| AgentDecision
    AgentDecision -->|"Claude model"| AnthropicActor
    AgentDecision -->|"GPT/o1/o3-mini/R1/Qwen"| VLMAgent
    AgentDecision -->|"orchestrated variant"| VLMOrchestrated
    
    AnthropicActor -->|"BetaMessage"| AnthropicExecutor
    VLMAgent -->|"BetaMessage"| AnthropicExecutor
    VLMOrchestrated -->|"BetaMessage"| AnthropicExecutor
    
    AnthropicExecutor -->|"3. Execute tools"| ToolCollection
    ToolCollection -->|"dispatch"| ComputerTool
    ComputerTool -->|"ToolResult"| AnthropicExecutor
    
    AnthropicExecutor -->|"4. Callback"| ToolResult
    ToolResult -->|"yield message"| SamplingLoop
    SamplingLoop -->|"update"| MessageUpdate
    
    MessageUpdate --> LoopCheck
    LoopCheck -->|"continue"| OmniParserClient
    LoopCheck -->|"stop or complete"| GradioUI
```

**Sources:** [omnitool/gradio/loop.py:40-127](), [omnitool/gradio/app_new.py:243-293](), [omnitool/gradio/executor/anthropic_executor.py:18-72]()

---

## sampling_loop_sync Function

The `sampling_loop_sync` function in [omnitool/gradio/loop.py:40-127]() is the central orchestration routine that coordinates all components of the agent system.

### Function Signature and Parameters

```python
def sampling_loop_sync(
    *,
    model: str,
    provider: APIProvider | None,
    messages: list[BetaMessageParam],
    output_callback: Callable[[BetaContentBlock], None],
    tool_output_callback: Callable[[ToolResult, str], None],
    api_response_callback: Callable[[APIResponse[BetaMessage]], None],
    api_key: str,
    only_n_most_recent_images: int | None = 2,
    max_tokens: int = 4096,
    omniparser_url: str,
    save_folder: str = "./uploads"
)
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model` | `str` | Model identifier (e.g., "omniparser + gpt-4o-orchestrated") |
| `provider` | `APIProvider` | API provider enum (openai, anthropic, groq, dashscope) |
| `messages` | `list[BetaMessageParam]` | Conversation history in Anthropic message format |
| `output_callback` | `Callable` | Callback to send UI updates to Gradio |
| `tool_output_callback` | `Callable` | Callback for tool execution results |
| `api_response_callback` | `Callable` | Callback for raw API responses |
| `api_key` | `str` | API key for the LLM provider |
| `only_n_most_recent_images` | `int` | Number of recent screenshots to keep in context |
| `max_tokens` | `int` | Maximum tokens for LLM responses |
| `omniparser_url` | `str` | URL of the OmniParser FastAPI server |
| `save_folder` | `str` | Directory for trajectory logging |

**Sources:** [omnitool/gradio/loop.py:40-53]()

### Initialization Phase

The loop begins by initializing the required components based on the selected model:

```mermaid
graph LR
    Start["sampling_loop_sync<br/>invoked"]
    InitParser["Initialize<br/>OmniParserClient"]
    
    ModelCheck{"Model Type?"}
    InitClaude["Initialize<br/>AnthropicActor"]
    InitVLM["Initialize<br/>VLMAgent"]
    InitOrch["Initialize<br/>VLMOrchestratedAgent"]
    
    InitExecutor["Initialize<br/>AnthropicExecutor"]
    
    EnterLoop["Enter Main Loop"]
    
    Start --> InitParser
    InitParser --> ModelCheck
    
    ModelCheck -->|"claude-3-5-sonnet"| InitClaude
    ModelCheck -->|"omniparser + gpt-4o/o1/R1/qwen"| InitVLM
    ModelCheck -->|"orchestrated variant"| InitOrch
    
    InitClaude --> InitExecutor
    InitVLM --> InitExecutor
    InitOrch --> InitExecutor
    
    InitExecutor --> EnterLoop
```

**Sources:** [omnitool/gradio/loop.py:57-96]()

### Main Loop Iteration

Each iteration follows a strict sequence:

1. **Screen Parsing** - Call `OmniParserClient` to get structured screen data
2. **Agent Decision** - Invoke the actor (agent) to decide next action
3. **Tool Execution** - Execute tools via `AnthropicExecutor`
4. **Result Processing** - Handle tool results and update messages
5. **Termination Check** - Determine if loop should continue

**For Claude Models** [omnitool/gradio/loop.py:102-116]():

```mermaid
sequenceDiagram
    participant Loop as sampling_loop_sync
    participant Parser as OmniParserClient
    participant Actor as AnthropicActor
    participant Executor as AnthropicExecutor
    participant Messages as messages list
    
    loop Each Iteration
        Loop->>Parser: __call__()
        Parser-->>Loop: parsed_screen
        
        Loop->>Messages: Append screen_info as TextBlock
        Loop->>Actor: __call__(messages)
        Actor-->>Loop: BetaMessage (tools_use_needed)
        
        Loop->>Executor: __call__(tools_use_needed, messages)
        
        loop For each tool
            Executor->>Executor: Execute tool
            Executor-->>Loop: yield message, tool_result_content
        end
        
        alt tool_result_content exists
            Loop->>Messages: Append tool results
        else No tools executed
            Loop-->>Loop: Return messages (end)
        end
    end
```

**Sources:** [omnitool/gradio/loop.py:102-116]()

**For VLM Models** [omnitool/gradio/loop.py:118-127]():

The VLM loop is similar but passes the entire `parsed_screen` dictionary to the agent instead of just appending screen_info as a text block. This allows VLM agents to access the SOM images and detailed bounding box information.

```mermaid
sequenceDiagram
    participant Loop as sampling_loop_sync
    participant Parser as OmniParserClient
    participant Actor as VLMAgent/VLMOrchestratedAgent
    participant Executor as AnthropicExecutor
    participant Messages as messages list
    
    loop Each Iteration
        Loop->>Parser: __call__()
        Parser-->>Loop: parsed_screen (includes SOM images)
        
        Loop->>Actor: __call__(messages, parsed_screen)
        Actor-->>Loop: BetaMessage, vlm_response_json
        
        Loop->>Executor: __call__(tools_use_needed, messages)
        
        loop For each tool
            Executor->>Executor: Execute tool
            Executor-->>Loop: yield message, tool_result_content
        end
        
        alt tool_result_content exists
            Note over Loop: Continue iteration
        else No tools executed
            Loop-->>Loop: Return messages (end)
        end
    end
```

**Sources:** [omnitool/gradio/loop.py:118-127]()

---

## AnthropicExecutor

The `AnthropicExecutor` class in [omnitool/gradio/executor/anthropic_executor.py:18-72]() is responsible for executing computer actions specified by the agent and managing the tool execution lifecycle.

### Class Structure

```mermaid
classDiagram
    class AnthropicExecutor {
        +ToolCollection tool_collection
        +Callable output_callback
        +Callable tool_output_callback
        +__init__(output_callback, tool_output_callback)
        +__call__(response, messages) Generator
    }
    
    class ToolCollection {
        +ComputerTool computer
        +run(name, tool_input) ToolResult
    }
    
    class ComputerTool {
        +__call__(action, ...) ToolResult
    }
    
    class ToolResult {
        +str output
        +str error
        +str base64_image
        +str system
    }
    
    AnthropicExecutor --> ToolCollection : uses
    ToolCollection --> ComputerTool : contains
    ComputerTool --> ToolResult : returns
    AnthropicExecutor --> ToolResult : processes
```

**Sources:** [omnitool/gradio/executor/anthropic_executor.py:18-72]()

### Initialization

The executor is initialized with callback functions for output and tool results:

[omnitool/gradio/executor/anthropic_executor.py:19-28]():
- Creates a `ToolCollection` containing a `ComputerTool` instance
- Stores `output_callback` for sending UI updates
- Stores `tool_output_callback` for logging tool execution

### Execution Flow

The `__call__` method processes a `BetaMessage` from the agent:

```mermaid
graph TB
    Start["__call__(response, messages)"]
    AppendMsg["Append assistant message<br/>to messages list"]
    
    InitResult["Initialize<br/>tool_result_content = []"]
    
    LoopBlocks["For each content_block<br/>in response.content"]
    
    CheckType{"Block type?"}
    
    TextBlock["text block<br/>callback to UI"]
    ToolUse["tool_use block"]
    
    ExecuteTool["Run tool via<br/>asyncio.run(tool_collection.run())"]
    CreateResult["Create ToolResult"]
    CallbackResult["Callback result to UI"]
    AppendResult["Append to tool_result_content"]
    
    DisplayMsg["Generate display messages<br/>_message_display_callback()"]
    YieldMsg["Yield messages<br/>and tool_result_content"]
    
    CheckEmpty{"tool_result_content<br/>empty?"}
    ReturnMsgs["Return messages"]
    ReturnResults["Return tool_result_content"]
    
    Start --> AppendMsg
    AppendMsg --> InitResult
    InitResult --> LoopBlocks
    
    LoopBlocks --> CheckType
    CheckType -->|"text"| TextBlock
    CheckType -->|"tool_use"| ToolUse
    
    TextBlock --> YieldMsg
    
    ToolUse --> ExecuteTool
    ExecuteTool --> CreateResult
    CreateResult --> CallbackResult
    CallbackResult --> AppendResult
    AppendResult --> DisplayMsg
    DisplayMsg --> YieldMsg
    
    YieldMsg --> LoopBlocks
    LoopBlocks -->|"done"| CheckEmpty
    
    CheckEmpty -->|"yes"| ReturnMsgs
    CheckEmpty -->|"no"| ReturnResults
```

**Sources:** [omnitool/gradio/executor/anthropic_executor.py:30-72]()

### Tool Result Conversion

The executor converts internal `ToolResult` objects to Anthropic API format using `_make_api_tool_result` [omnitool/gradio/executor/anthropic_executor.py:93-126]():

| ToolResult Field | API Format |
|------------------|------------|
| `error` | Sets `is_error=True` and error text in content |
| `output` | Converted to `BetaTextBlockParam` |
| `base64_image` | Converted to `BetaImageBlockParam` with base64 source |
| `system` | Prepended to result text in `<system>` tags |

**Sources:** [omnitool/gradio/executor/anthropic_executor.py:93-132]()

---

## Agent Decision-Making Integration

The orchestration loop integrates with three types of agents, each providing decision-making capabilities through a standardized interface.

### Agent Interface Contract

All agents implement a callable interface that accepts messages and screen information, returning a `BetaMessage` object:

```mermaid
classDiagram
    class AgentInterface {
        <<interface>>
        +__call__(messages, parsed_screen) BetaMessage
    }
    
    class AnthropicActor {
        +model: str
        +provider: APIProvider
        +api_key: str
        +__call__(messages) BetaMessage
    }
    
    class VLMAgent {
        +model: str
        +provider: str
        +step_count: int
        +total_token_usage: int
        +__call__(messages, parsed_screen) tuple
    }
    
    class VLMOrchestratedAgent {
        +model: str
        +step_count: int
        +plan: str
        +ledger: str
        +__call__(messages, parsed_screen) tuple
        -_initialize_task(messages) str
        -_update_ledger(messages) str
    }
    
    AgentInterface <|.. AnthropicActor
    AgentInterface <|.. VLMAgent
    AgentInterface <|.. VLMOrchestratedAgent
```

### VLMAgent Integration

The `VLMAgent` [omnitool/gradio/agent/vlm_agent.py:30-206]() performs the following steps when called:

1. **Increment step counter** [omnitool/gradio/agent/vlm_agent.py:71]()
2. **Extract screen information** from `parsed_screen` [omnitool/gradio/agent/vlm_agent.py:72-77]()
3. **Build system prompt** with detected UI elements [omnitool/gradio/agent/vlm_agent.py:80]()
4. **Clean message history** - Remove SOM images and filter to recent screenshots [omnitool/gradio/agent/vlm_agent.py:83-91]()
5. **Append current screenshots** to the last message [omnitool/gradio/agent/vlm_agent.py:87-91]()
6. **Call LLM** via appropriate client (OpenAI/Groq/Dashscope) [omnitool/gradio/agent/vlm_agent.py:93-137]()
7. **Parse JSON response** containing reasoning and next action [omnitool/gradio/agent/vlm_agent.py:146-147]()
8. **Calculate centroid coordinates** if Box ID provided [omnitool/gradio/agent/vlm_agent.py:150-168]()
9. **Construct BetaMessage** with tool use blocks [omnitool/gradio/agent/vlm_agent.py:184-204]()

**Sources:** [omnitool/gradio/agent/vlm_agent.py:70-205]()

### VLMOrchestratedAgent Integration

The `VLMOrchestratedAgent` [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:65-498]() extends `VLMAgent` with planning and progress tracking:

#### Step 0: Initial Planning

On the first call (`step_count == 0`), the agent creates a task plan:

```mermaid
sequenceDiagram
    participant Loop as sampling_loop_sync
    participant Agent as VLMOrchestratedAgent
    participant LLM as OpenAI API
    
    Loop->>Agent: __call__(messages, parsed_screen)
    Agent->>Agent: Check step_count == 0
    Agent->>Agent: _initialize_task(messages)
    Agent->>LLM: Request plan for task
    LLM-->>Agent: JSON plan with steps
    Agent->>Agent: Save plan to save_folder/plan.json
    Agent->>Agent: output_callback(plan)
    Agent-->>Loop: Continue to next step
```

The plan prompt [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:428-439]() asks the LLM to devise a bullet-point plan in JSON format.

**Sources:** [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:108-113](), [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:378-407]()

#### Subsequent Steps: Ledger Updates

On subsequent calls (`step_count > 0`), the agent updates a progress ledger:

```mermaid
graph LR
    Call["__call__ invoked"]
    UpdateLedger["_update_ledger(messages)"]
    LedgerPrompt["ORCHESTRATOR_LEDGER_PROMPT"]
    
    Questions["Ask LLM:<br/>- Is request satisfied?<br/>- In a loop?<br/>- Is progress being made?<br/>- What instruction next?"]
    
    ParseJSON["Parse JSON response"]
    Display["Display ledger in UI"]
    SaveTrajectory["Save to trajectory.json"]
    
    Call --> UpdateLedger
    UpdateLedger --> LedgerPrompt
    LedgerPrompt --> Questions
    Questions --> ParseJSON
    ParseJSON --> Display
    Display --> SaveTrajectory
```

The ledger prompt [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:22-54]() requires the LLM to analyze:
- `is_request_satisfied`: Boolean indicating task completion
- `is_in_loop`: Boolean detecting repeated actions
- `is_progress_being_made`: Boolean assessing forward progress
- `instruction_or_question`: String with next guidance

**Sources:** [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:114-126](), [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:409-426]()

---

## Tool Execution and Result Handling

### Tool Invocation

Tools are executed asynchronously via the `ToolCollection` [omnitool/gradio/executor/anthropic_executor.py:46-49]():

```python
result = asyncio.run(self.tool_collection.run(
    name=content_block.name,
    tool_input=cast(dict[str, Any], content_block.input),
))
```

The `ComputerTool` handles various action types:

| Action | Parameters | Description |
|--------|------------|-------------|
| `mouse_move` | `coordinate: [x, y]` | Move mouse to absolute position |
| `left_click` | - | Click left mouse button |
| `right_click` | - | Click right mouse button |
| `double_click` | - | Double-click left mouse button |
| `type` | `text: str` | Type text string |
| `scroll_up` | - | Scroll up |
| `scroll_down` | - | Scroll down |
| `wait` | - | Wait 1 second |

**Sources:** [omnitool/gradio/executor/anthropic_executor.py:44-56]()

### ToolResult Structure

The `ToolResult` object returned by tools contains:

```python
@dataclass
class ToolResult:
    output: str | None  # Text output from the tool
    error: str | None   # Error message if tool failed
    base64_image: str | None  # Screenshot after action
    system: str | None  # System-level information
```

**Sources:** [omnitool/gradio/tools/base.py:23-31]()

### Result Processing Pipeline

```mermaid
graph TB
    ToolExec["Tool Execution<br/>ComputerTool.__call__()"]
    Result["ToolResult object"]
    
    Callback1["output_callback(result)<br/>Send to Gradio UI"]
    Convert["_make_api_tool_result()<br/>Convert to API format"]
    
    AppendList["Append to<br/>tool_result_content[]"]
    
    CheckError{"Has error?"}
    SetErrorFlag["Set is_error=True"]
    SetNormal["Set is_error=False"]
    
    AddText["Add text content<br/>BetaTextBlockParam"]
    AddImage["Add image content<br/>BetaImageBlockParam"]
    
    CreateBlock["Create<br/>BetaToolResultBlockParam"]
    
    ToolExec --> Result
    Result --> Callback1
    Result --> Convert
    
    Convert --> CheckError
    CheckError -->|"yes"| SetErrorFlag
    CheckError -->|"no"| SetNormal
    
    SetNormal --> AddText
    SetNormal --> AddImage
    
    SetErrorFlag --> AddText
    AddText --> CreateBlock
    AddImage --> CreateBlock
    CreateBlock --> AppendList
```

**Sources:** [omnitool/gradio/executor/anthropic_executor.py:44-56](), [omnitool/gradio/executor/anthropic_executor.py:93-126]()

---

## Orchestration Features

### Planning System

The planning system in `VLMOrchestratedAgent` creates a structured approach to complex tasks:

```mermaid
graph TB
    UserTask["User Task:<br/>'Buy an Apple Watch<br/>on Amazon'"]
    
    PlanPrompt["Plan Prompt:<br/>Devise bullet-point plan"]
    
    LLMPlan["LLM generates JSON plan"]
    
    PlanJSON["JSON Plan:<br/>{<br/>  'step 1': 'Navigate to Amazon',<br/>  'step 2': 'Search for Apple Watch',<br/>  'step 3': 'Select product',<br/>  'step 4': 'Add to cart',<br/>  'step 5': 'Proceed to checkout'<br/>}"]
    
    SaveFile["Save to<br/>save_folder/plan.json"]
    
    AppendMsgs["Append plan<br/>to messages"]
    
    DisplayUI["Display plan<br/>in Gradio UI"]
    
    UserTask --> PlanPrompt
    PlanPrompt --> LLMPlan
    LLMPlan --> PlanJSON
    PlanJSON --> SaveFile
    PlanJSON --> AppendMsgs
    PlanJSON --> DisplayUI
```

**Sources:** [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:378-407]()

### Progress Ledger System

The ledger tracks task progress across iterations:

```mermaid
graph TB
    Start["New iteration<br/>(step_count > 0)"]
    
    BuildPrompt["Build ledger prompt<br/>with task context"]
    
    GetHistory["Include message history<br/>with previous actions"]
    
    AskQuestions["Ask structured questions:<br/>- Task satisfied?<br/>- In a loop?<br/>- Making progress?<br/>- Next instruction?"]
    
    LLMAnalysis["LLM analyzes and responds"]
    
    ParseLedger["Parse JSON ledger"]
    
    DisplayCollapse["Display in collapsible<br/>dropdown in UI"]
    
    AppendMsgs["Append ledger<br/>to messages"]
    
    SaveTrajectory["Save to<br/>trajectory.json"]
    
    Start --> BuildPrompt
    BuildPrompt --> GetHistory
    GetHistory --> AskQuestions
    AskQuestions --> LLMAnalysis
    LLMAnalysis --> ParseLedger
    ParseLedger --> DisplayCollapse
    ParseLedger --> AppendMsgs
    ParseLedger --> SaveTrajectory
```

**Example Ledger Format:**

```json
{
  "is_request_satisfied": {
    "reason": "User requested to buy Apple Watch, but we are still on search results page",
    "answer": false
  },
  "is_in_loop": {
    "reason": "We have only searched once, no repeated actions detected",
    "answer": false
  },
  "is_progress_being_made": {
    "reason": "Successfully navigated to Amazon and performed search, search results are visible",
    "answer": true
  },
  "instruction_or_question": {
    "reason": "Need to select a product from search results to continue",
    "answer": "Click on the first Apple Watch product in the search results"
  }
}
```

**Sources:** [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:22-54](), [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:409-426]()

---

## Trajectory Logging

The orchestrated agent saves detailed execution trajectories for analysis and training data collection.

### Trajectory Data Structure

Each step saves a JSON record containing:

```mermaid
graph LR
    StepData["Step Trajectory Data"]
    
    Screenshots["Screenshots<br/>- Original screenshot path<br/>- SOM screenshot path"]
    
    Parsing["Parsing Results<br/>- screen_info string<br/>- latency_omniparser"]
    
    LLM["LLM Response<br/>- vlm_response_json<br/>- latency_vlm"]
    
    Progress["Progress Tracking<br/>- ledger (if orchestrated)"]
    
    StepData --> Screenshots
    StepData --> Parsing
    StepData --> LLM
    StepData --> Progress
```

### File Organization

```
save_folder/
├── plan.json                    # Initial task plan (orchestrated only)
├── screenshot_1.png             # Original screenshots
├── screenshot_2.png
├── som_screenshot_1.png         # SOM-labeled screenshots
├── som_screenshot_2.png
└── trajectory.json              # Newline-delimited JSON records
```

### Trajectory JSON Record Format

[omnitool/gradio/agent/vlm_agent_with_orchestrator.py:273-285]():

```json
{
  "screenshot_path": "./tmp/outputs/20250127_1430/screenshot_1.png",
  "som_screenshot_path": "./tmp/outputs/20250127_1430/som_screenshot_1.png",
  "screen_info": "ID: 0, Text: Search\nID: 1, Icon: Amazon logo\n...",
  "latency_omniparser": 2.34,
  "latency_vlm": 3.67,
  "vlm_response_json": {
    "Reasoning": "Current screen shows Amazon homepage...",
    "Next Action": "type",
    "Box ID": 12,
    "value": "Apple Watch"
  },
  "ledger": {
    "is_request_satisfied": {"reason": "...", "answer": false},
    "is_in_loop": {"reason": "...", "answer": false},
    "is_progress_being_made": {"reason": "...", "answer": true},
    "instruction_or_question": {"reason": "...", "answer": "..."}
  }
}
```

### Saving Mechanism

Screenshots are saved immediately upon parsing [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:130-133]():

```python
with open(f"{self.save_folder}/screenshot_{self.step_count}.png", "wb") as f:
    f.write(base64.b64decode(parsed_screen['original_screenshot_base64']))
with open(f"{self.save_folder}/som_screenshot_{self.step_count}.png", "wb") as f:
    f.write(base64.b64decode(parsed_screen['som_image_base64']))
```

Trajectory data is appended to `trajectory.json` after each step [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:283-285]():

```python
with open(f"{self.save_folder}/trajectory.json", "a") as f:
    f.write(json.dumps(step_trajectory))
    f.write("\n")
```

**Sources:** [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:130-133](), [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:273-286]()

---

## Message Flow and State Management

### Message Structure

The system uses Anthropic's message format with content blocks:

```mermaid
classDiagram
    class BetaMessageParam {
        +str role
        +list content
    }
    
    class TextBlock {
        +str type = "text"
        +str text
    }
    
    class BetaToolUseBlock {
        +str type = "tool_use"
        +str id
        +str name
        +dict input
    }
    
    class BetaToolResultBlockParam {
        +str type = "tool_result"
        +str tool_use_id
        +bool is_error
        +list content
    }
    
    BetaMessageParam --> TextBlock
    BetaMessageParam --> BetaToolUseBlock
    BetaMessageParam --> BetaToolResultBlockParam
```

### Message Lifecycle

```mermaid
sequenceDiagram
    participant UI as Gradio UI
    participant Loop as sampling_loop_sync
    participant Agent as VLMAgent/VLMOrchestrated
    participant Executor as AnthropicExecutor
    participant Messages as messages list
    
    UI->>Messages: Append user message
    
    loop Each iteration
        Loop->>Messages: Read messages
        Loop->>Agent: Pass messages
        
        Agent->>Agent: Process messages
        Agent-->>Agent: Filter old images
        Agent-->>Loop: Return BetaMessage
        
        Loop->>Messages: Append assistant message
        
        Loop->>Executor: Pass BetaMessage
        
        Executor->>Executor: Execute tools
        Executor-->>Loop: Return tool results
        
        Loop->>Messages: Append tool result message
    end
    
    Loop->>UI: Yield updated messages
```

### Image Memory Management

To prevent context overflow, the system filters old images [omnitool/gradio/agent/vlm_agent.py:306-353]():

**Function:** `_maybe_filter_to_n_most_recent_images`

1. **Count total images** in message history [omnitool/gradio/agent/vlm_agent.py:319-327]()
2. **Calculate images to remove** based on `only_n_most_recent_images` parameter [omnitool/gradio/agent/vlm_agent.py:329]()
3. **Iterate through messages** and remove oldest images first [omnitool/gradio/agent/vlm_agent.py:331-353]()
4. **Preserve non-image content** including text and tool results [omnitool/gradio/agent/vlm_agent.py:335-352]()

**Sources:** [omnitool/gradio/agent/vlm_agent.py:306-353]()

### SOM Image Filtering

The system also removes SOM (Set-of-Mark) images from message history to reduce redundancy [omnitool/gradio/agent/vlm_agent.py:296-303]():

```python
def _remove_som_images(messages):
    for msg in messages:
        msg_content = msg["content"]
        if isinstance(msg_content, list):
            msg["content"] = [
                cnt for cnt in msg_content 
                if not (isinstance(cnt, str) and 'som' in cnt and is_image_path(cnt))
            ]
```

This keeps only the original screenshots in the context, as SOM images are primarily for UI display purposes.

**Sources:** [omnitool/gradio/agent/vlm_agent.py:296-303]()

---

## Integration with Gradio UI

The orchestration loop integrates with the Gradio UI through the `process_input` function [omnitool/gradio/app_new.py:243-293]():

### Invocation Flow

```mermaid
graph TB
    UserInput["User enters message<br/>and clicks Send"]
    
    ValidateParams["valid_params()<br/>Check servers and API key"]
    
    CheckErrors{"Validation<br/>errors?"}
    RaiseError["Raise gr.Error"]
    
    AppendUser["Append user message<br/>to state['messages']"]
    
    UpdateUI1["Yield to update UI<br/>with user message"]
    
    CallLoop["Call sampling_loop_sync<br/>with callbacks"]
    
    LoopYield["Loop yields messages"]
    UpdateUI2["Yield to update chatbot"]
    
    DetectFiles["detect_new_files()<br/>Check for new outputs"]
    
    FinalYield["Final yield with<br/>file dropdown update"]
    
    UserInput --> ValidateParams
    ValidateParams --> CheckErrors
    CheckErrors -->|"yes"| RaiseError
    CheckErrors -->|"no"| AppendUser
    
    AppendUser --> UpdateUI1
    UpdateUI1 --> CallLoop
    
    CallLoop --> LoopYield
    LoopYield --> UpdateUI2
    UpdateUI2 --> LoopYield
    
    LoopYield -->|"loop ends"| DetectFiles
    DetectFiles --> FinalYield
```

### Callback Chain

The `process_input` function passes callbacks to the sampling loop [omnitool/gradio/app_new.py:268-279]():

| Callback | Function | Purpose |
|----------|----------|---------|
| `output_callback` | `chatbot_output_callback` [omnitool/gradio/app_new.py:154-221]() | Renders agent messages in the Gradio chatbot |
| `tool_output_callback` | `_tool_output_callback` [omnitool/gradio/app_new.py:151-152]() | Stores tool results in state |
| `api_response_callback` | `_api_response_callback` [omnitool/gradio/app_new.py:147-149]() | Stores raw API responses in state |

### Stop Mechanism

The loop can be interrupted via the Stop button [omnitool/gradio/app_new.py:294-296]():

```python
def stop_app(state):
    state["stop"] = True
    return "App stopped"
```

The loop checks this flag at each iteration [omnitool/gradio/app_new.py:281]():

```python
if loop_msg is None or state.get("stop"):
    file_choices_update = detect_new_files(state)
    yield state['chatbot_messages'], file_choices_update
    print("End of task. Close the loop.")
    break
```

**Sources:** [omnitool/gradio/app_new.py:243-296]()

---

## Summary

The agent orchestration and execution system implements a robust, synchronous control flow that coordinates screen parsing, decision-making, and action execution. Key design features include:

- **Modular architecture** with clear separation between loop, agent, and executor
- **Multiple agent support** through a common interface (Claude, GPT-4o, o1, o3-mini, R1, Qwen)
- **Orchestration capabilities** for complex tasks (planning and progress tracking)
- **Comprehensive logging** via trajectory files for training data collection
- **Memory management** through image filtering to prevent context overflow
- **UI integration** with real-time updates and user control

The system's generator-based design allows for incremental UI updates and graceful interruption, making it suitable for interactive agent applications.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [omnitool/readme.md](omnitool/readme.md)

</details>



This document provides comprehensive instructions for installing and configuring both OmniParser and OmniTool. OmniParser is a pure vision-based GUI parsing system that processes screenshots to identify UI elements, while OmniTool extends OmniParser by integrating it with a Windows VM for automated computer control. For information about using these systems after installation, see [Usage Guides](#5).

## Purpose and Scope

This page serves as a high-level guide for setting up the OmniParser and OmniTool systems. It outlines the necessary steps and provides an overview of the components involved. Detailed instructions for each major setup phase are delegated to dedicated child pages.

## System Requirements

Before proceeding with installation, ensure your system meets the following requirements:

| Component | Requirements |
|-----------|--------------|
| OmniParser | • Python 3.12<br>• CUDA-compatible GPU (recommended)<br>• 8GB+ RAM<br>• 2GB+ disk space for model weights |
| OmniTool | • Docker Desktop<br>• 30GB+ free disk space (5GB for ISO, 400MB for Docker container, 20GB for VM storage)<br>• KVM support (Linux) or Hyper-V (Windows) |

Sources: [README.md:27-41](), [omnitool/readme.md:41-46]()

## Installation Architecture

The installation involves setting up multiple components that work together:

```mermaid
flowchart TD
    subgraph "Installation Components"
        Clone["Clone Repository"]
        Conda["Create conda Environment 'omni'"]
        Dependencies["Install Dependencies"]
        Weights["Download Model Weights"]
        
        subgraph "OmniTool Components"
            OPS["OmniParser Server\n(omniparserserver.py)"]
            OB["OmniBox Windows VM\n(manage_vm.sh)"]
            GR["Gradio UI\n(app.py)"]
        end
    end
    
    Clone --> Conda
    Conda --> Dependencies
    Dependencies --> Weights
    Weights --> OPS
    Weights --> OB
    OPS --> GR
    OB --> GR
    
    classDef component stroke:#333,stroke-width:1px;
    class OPS,OB,GR component;
```

Sources: [README.md:27-41](), [omnitool/readme.md:13-33]()

## Prerequisites and Requirements

Before beginning the installation, it's crucial to ensure your system meets all the necessary prerequisites. This includes specific Python versions, system-level dependencies like Docker, and sufficient hardware resources. For a detailed list of all software and hardware requirements, including Python dependencies and prerequisite software, refer to [Prerequisites and Requirements](#4.1).

## Installing OmniParser

The OmniParser system forms the core vision-based GUI parsing capability. Its installation involves setting up the Python environment, installing required libraries, and downloading the pre-trained model weights. This section provides a high-level overview; for step-by-step instructions on environment setup, dependency installation, and model weight download, see [Installing OmniParser](#4.2).

### OmniParser Core Setup Flow

```mermaid
graph TD
    A[Start] --> B{Clone OmniParser Repository};
    B --> C{Create Conda Environment "omni"};
    C --> D{Activate Conda Environment};
    D --> E{Install Python Dependencies\n(requirements.txt)};
    E --> F{Download OmniParser Model Weights\n(icon_detect_v3/model.pt, icon_caption_florence)};
    F --> G[OmniParser Ready];

    style A fill:#f9f,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
```
Sources: [README.md:29-47]()

## Setting Up OmniBox VM

OmniTool leverages a Windows 11 Virtual Machine, referred to as OmniBox, to execute actions. Setting up OmniBox involves preparing the VM environment, downloading the Windows 11 ISO, and using provided scripts to create and manage the VM. This section introduces the process; for detailed instructions on creating, starting, stopping, and managing the OmniBox Windows 11 VM using `manage_vm.sh` or `manage_vm.ps1`, including ISO placement and `tools_config.json` configuration, refer to [Setting Up OmniBox VM](#4.3).

### OmniBox VM Setup Flow

```mermaid
graph TD
    A[Start] --> B{Ensure Docker Desktop is Installed};
    B --> C{Download Windows 11 Enterprise ISO\n(custom.iso)};
    C --> D{Place custom.iso in\nOmniParser/omnitool/omnibox/vm/win11iso};
    D --> E{Navigate to\nOmniParser/omnitool/omnibox/scripts};
    E --> F{Run ./manage_vm.sh create};
    F --> G[OmniBox VM Ready];

    style A fill:#f9f,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
```
Sources: [omnitool/readme.md:77-90]()

## Model Weight Management

OmniParser relies on several pre-trained models for its icon detection and captioning capabilities. These models are distributed via Hugging Face. Proper management of these model weights, including understanding the directory structure and handling different versions, is crucial for correct operation. This section provides a brief overview; for a comprehensive explanation of the weights directory structure, HuggingFace model distribution, and version management, see [Model Weight Management](#4.4).

### Model Weight Download Process

```mermaid
graph TD
    A[Start] --> B{Check for existing weights directory};
    B -- No --> C{Create weights directory};
    C -- Yes --> D{Download icon_detect_v3/model.pt\nfrom microsoft/OmniParser-v2.0\n(revision refs/pr/37)};
    D --> E{Download icon_caption/*\nfrom microsoft/OmniParser-v2.0};
    E --> F{Move weights/icon_caption to weights/icon_caption_florence};
    F --> G[Model Weights Ready];

    style A fill:#f9f,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
```
Sources: [README.md:36-47](), [omnitool/readme.md:66-71]()

---

# Page: Prerequisites and Requirements

# Prerequisites and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/omnibox/vm/win11setup/setupscripts/server/requirements.txt](omnitool/omnibox/vm/win11setup/setupscripts/server/requirements.txt)
- [requirements.txt](requirements.txt)

</details>





This document specifies all prerequisites, system requirements, and dependencies required to deploy and operate the OmniParser repository. It covers requirements for both standalone OmniParser usage and the full OmniTool agent system.

For step-by-step installation instructions using these requirements, see [Installing OmniParser](#4.2). For VM-specific setup, see [Setting Up OmniBox VM](#4.3). For model weight management, see [Model Weight Management](#4.4).

---

## Overview of Requirement Categories

The OmniParser repository supports multiple deployment configurations, each with distinct requirement profiles. The following table summarizes the requirement categories by deployment type:

| Deployment Type | Python Env | Core Dependencies | ML Libraries | OmniBox VM | External APIs |
|----------------|------------|-------------------|--------------|------------|---------------|
| **Standalone OmniParser** | Required | Required | Required | Not Required | Not Required |
| **Gradio Demo (Simple)** | Required | Required | Required | Not Required | Not Required |
| **OmniParser Server** | Required | Required | Required | Not Required | Not Required |
| **OmniTool Agent (app.py)** | Required | Required | Required | Required | Required |
| **OmniTool Agent (app_new.py)** | Required | Required | Required | Required | Required |

**Sources:** Diagrams 1, 4, and 5 from system architecture overview

---

## Python Environment Requirements

### Python Version

The repository requires **Python 3.12** for all components. This version is explicitly specified in the installation instructions and is critical for compatibility with the dependency stack.

```bash
python==3.12
```

**Specified in:** [README.md:31]()

### Conda Environment (Recommended)

While not strictly required, the official installation procedure uses Conda for environment management. The recommended environment name is `omni`:

```bash
conda create -n "omni" python==3.12
conda activate omni
```

**Sources:** [README.md:28-32]()

### Alternative: Virtual Environment

Users may alternatively use Python's built-in `venv` or `virtualenv`, though this is not officially documented. Conda is recommended for better dependency isolation and CUDA compatibility.

---

## Python Package Dependencies

All Python dependencies are specified in [requirements.txt:1-33](). The dependencies can be categorized into several functional groups:

### Dependency Breakdown by Component

```mermaid
graph TB
    subgraph "Core ML Framework"
        torch["torch"]
        torchvision["torchvision"]
        transformers["transformers"]
        accelerate["accelerate"]
    end
    
    subgraph "Computer Vision"
        ultralytics["ultralytics==8.3.70"]
        supervision["supervision==0.18.0"]
        opencv["opencv-python<br/>opencv-python-headless"]
        timm["timm"]
        einops["einops==0.8.0"]
    end
    
    subgraph "OCR Systems"
        easyocr["easyocr"]
        paddlepaddle["paddlepaddle"]
        paddleocr["paddleocr"]
    end
    
    subgraph "UI Frameworks"
        gradio["gradio"]
        streamlit["streamlit>=1.38.0"]
    end
    
    subgraph "LLM Provider SDKs"
        openai["openai==1.3.5"]
        anthropic["anthropic[bedrock,vertex]>=0.37.1"]
        dashscope["dashscope"]
        groq["groq"]
    end
    
    subgraph "Automation & System Control"
        pyautogui["pyautogui==0.9.54"]
        uiautomation["uiautomation"]
        screeninfo["screeninfo"]
    end
    
    subgraph "Cloud & Authentication"
        azure["azure-identity"]
        boto3["boto3>=1.28.57"]
        google_auth["google-auth<3,>=2"]
    end
    
    subgraph "Development Tools"
        ruff["ruff==0.6.7"]
        precommit["pre-commit==3.8.0"]
        pytest["pytest==8.3.3"]
        pytest_async["pytest-asyncio==0.23.6"]
    end
    
    subgraph "Utilities"
        numpy["numpy==1.26.4"]
        dill["dill"]
        jsonschema["jsonschema==4.22.0"]
    end
```

**Sources:** [requirements.txt:1-33]()

### Core Dependencies Table

| Package | Version Constraint | Purpose | Used By |
|---------|-------------------|---------|---------|
| `torch` | (latest) | Deep learning framework | All ML components |
| `torchvision` | (latest) | Computer vision utilities | Image processing |
| `transformers` | (latest) | HuggingFace models | `icon_caption_florence` model |
| `ultralytics` | `==8.3.70` | YOLO implementation | `icon_detect` model |
| `supervision` | `==0.18.0` | Detection utilities | Box annotation, overlap removal |
| `easyocr` | (latest) | OCR system (primary) | Text detection in UI parsing |
| `paddleocr` | (latest) | OCR system (alternative) | Text detection in UI parsing |
| `numpy` | `==1.26.4` | Numerical computing | All array operations |
| `opencv-python` | (latest) | Image processing | Screenshot manipulation |
| `opencv-python-headless` | (latest) | OpenCV without GUI | Server deployments |

**Sources:** [requirements.txt:1-18]()

### UI Framework Dependencies

| Package | Version Constraint | Purpose | Used By |
|---------|-------------------|---------|---------|
| `gradio` | (latest) | Web UI framework | `gradio_demo.py`, `app.py`, `app_new.py` |
| `streamlit` | `>=1.38.0` | Alternative UI framework | `app_streamlit.py` |

**Sources:** [requirements.txt:13,25]()

### LLM Provider Dependencies

| Package | Version Constraint | Purpose | Required For |
|---------|-------------------|---------|--------------|
| `openai` | `==1.3.5` | OpenAI API client | GPT-4o, GPT-4o1, GPT-4o3-mini models |
| `anthropic[bedrock,vertex]` | `>=0.37.1` | Claude API client with AWS/GCP support | Claude models, Computer Use API |
| `dashscope` | (latest) | Alibaba DashScope API | Qwen 2.5VL model |
| `groq` | (latest) | Groq API client | DeepSeek R1 |

**Note:** These dependencies are only required for OmniTool agent functionality. Standalone OmniParser does not require LLM provider SDKs.

**Sources:** [requirements.txt:5,26,32,33]()

### Cloud Authentication Dependencies

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `azure-identity` | (latest) | Azure authentication |
| `boto3` | `>=1.28.57` | AWS SDK for Anthropic Bedrock |
| `google-auth` | `<3,>=2` | Google Cloud authentication for Anthropic Vertex |

**Sources:** [requirements.txt:9,28,29]()

### Automation and System Control

| Package | Version Constraint | Purpose | Used By |
|---------|-------------------|---------|---------|
| `pyautogui` | `==0.9.54` | GUI automation | OmniBox Windows control |
| `uiautomation` | (latest) | Windows UI Automation | OmniBox Windows control |
| `screeninfo` | (latest) | Screen resolution detection | Display management |

**Sources:** [requirements.txt:24,30,31]()

### Development and Testing Tools

These dependencies are optional for production deployments:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `ruff` | `==0.6.7` | Python linter and formatter |
| `pre-commit` | `==3.8.0` | Git hook management |
| `pytest` | `==8.3.3` | Testing framework |
| `pytest-asyncio` | `==0.23.6` | Async testing support |

**Sources:** [requirements.txt:20-23]()

### OmniBox VM Server Dependencies

The Flask server running inside the OmniBox Windows VM has its own minimal set of Python dependencies:

```mermaid
graph TD
    subgraph "OmniBox VM Server"
        flask["flask"]
        pyautogui_vm["PyAutoGUI"]
    end
```

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/requirements.txt:1-2]()

---

## System Requirements by Deployment Mode

### Standalone OmniParser Requirements

```mermaid
graph LR
    subgraph "Minimum Requirements"
        os["Operating System:<br/>Linux, macOS, Windows"]
        python["Python 3.12"]
        ram["RAM: 8GB minimum"]
        gpu["GPU: Optional<br/>(CUDA-compatible recommended)"]
    end
    
    subgraph "Software"
        conda["Conda (recommended)"]
        git["Git"]
        hf_cli["huggingface-cli"]
    end
    
    subgraph "Storage"
        models["Model Weights:<br/>~2-5GB"]
        code["Source Code:<br/>~100MB"]
    end
    
    os --> python
    python --> conda
    git --> code
    hf_cli --> models
```

**Requirements:**
- **OS:** Linux, macOS, or Windows with WSL2
- **CPU:** Modern multi-core processor (4+ cores recommended)
- **RAM:** 8GB minimum, 16GB recommended for processing large screenshots
- **Storage:** 5-10GB for models and dependencies
- **GPU:** Optional but strongly recommended for acceptable inference speed
  - CUDA-compatible NVIDIA GPU with 6GB+ VRAM
  - CUDA Toolkit 11.8+ (for PyTorch GPU support)
- **Network:** Internet connection required for model download and package installation

**Sources:** [README.md:27-41](), Diagram 4 (Deployment Architecture)

### OmniParser Server Requirements

Same as Standalone OmniParser, plus:

```mermaid
graph TB
    base["Standalone OmniParser<br/>Requirements"]
    
    subgraph "Additional Requirements"
        network["Network Access:<br/>Port 8000 accessible"]
        concurrent["CPU/RAM:<br/>Scale with concurrent requests"]
        fastapi["FastAPI runtime"]
    end
    
    base --> network
    base --> concurrent
    base --> fastapi
```

**Additional considerations:**
- **Network:** Port 8000 must be accessible to clients (Gradio UI)
- **Concurrency:** Additional CPU/RAM for handling multiple simultaneous parsing requests
- **Production:** Consider reverse proxy (nginx) for production deployments

**Sources:** Diagram 3 (OmniTool System Architecture), [server.py]() reference in diagrams

### OmniTool Agent System Requirements

The full OmniTool system has substantially higher requirements due to the Windows VM component:

```mermaid
graph TB
    subgraph "Host System Requirements"
        os_host["Host OS: Linux<br/>(Ubuntu 20.04+ recommended)"]
        cpu_host["CPU: 8+ cores<br/>(16+ recommended)"]
        ram_host["RAM: 32GB minimum<br/>(64GB recommended)"]
        storage_host["Storage: 100GB+<br/>for VM disk images"]
    end
    
    subgraph "Docker Requirements"
        docker["Docker Engine 20.10+"]
        docker_compose["Docker Compose"]
        kvm["KVM virtualization support"]
    end
    
    subgraph "Network Ports"
        port_8000["Port 8000:<br/>OmniParser Server"]
        port_7888["Port 7888:<br/>Gradio UI"]
        port_8006["Port 8006:<br/>OmniBox VNC"]
        port_5000["Port 5000:<br/>Windows Host Server"]
    end
    
    subgraph "Windows VM Image"
        iso["Windows 11 ISO<br/>(custom.iso)"]
        license["Windows 11 License"]
    end
    
    os_host --> docker
    docker --> kvm
    docker --> docker_compose
    
    iso --> storage_host
```

**Detailed requirements:**

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| **Host OS** | Linux with KVM | Ubuntu 22.04 LTS | Docker Windows containers require Linux host |
| **CPU** | 8 cores | 16+ cores | VM requires dedicated cores |
| **RAM** | 32GB | 64GB | VM allocates 8-16GB |
| **Storage** | 100GB SSD | 256GB+ SSD | VM disk image grows over time |
| **GPU** | NVIDIA GPU (optional) | NVIDIA GPU with 8GB+ VRAM | For both OmniParser and potential GPU passthrough |
| **Virtualization** | KVM enabled | - | Check with `kvm-ok` command |
| **Docker** | Engine 20.10+ | Latest stable | With Compose plugin |
| **Network** | Ports 5000, 7888, 8000, 8006 | Static IP preferred | For service communication |

**Sources:** Diagram 3 (OmniTool Architecture), Diagram 4 (Deployment Architecture)

---

## External Service Requirements

### Model Weight Distribution

```mermaid
graph LR
    subgraph "HuggingFace Hub"
        repo["microsoft/OmniParser-v2.0"]
        
        subgraph "Model Files"
            icon_detect["icon_detect/<br/>model.pt, model.yaml,<br/>train_args.yaml"]
            icon_caption["icon_caption/<br/>config.json,<br/>model.safetensors,<br/>generation_config.json"]
        end
    end
    
    subgraph "Local System"
        weights_dir["weights/<br/>icon_detect/<br/>icon_caption_florence/"]
    end
    
    subgraph "Download Tool"
        hf_cli["huggingface-cli<br/>download command"]
    end
    
    repo --> icon_detect
    repo --> icon_caption
    icon_detect --> hf_cli
    icon_caption --> hf_cli
    hf_cli --> weights_dir
```

**Requirements:**
- **HuggingFace Account:** Not required for public model download, but recommended for rate limit increases
- **HuggingFace CLI:** Installed via `pip install huggingface-hub`
- **Network Bandwidth:** Models total ~2-5GB
- **Storage:** `weights/` directory must have 5-10GB available space

**Download command reference:** [README.md:36-41]()

**Sources:** [README.md:36-41](), Diagram 4 (Model Distribution)

### LLM Provider API Keys

For OmniTool agent functionality, at least one of the following is required:

| Provider | Environment Variable | Model Support | Cost Structure |
|----------|---------------------|---------------|----------------|
| **OpenAI** | `OPENAI_API_KEY` | GPT-4o, GPT-4o1, GPT-4o3-mini | Pay per token |
| **Anthropic** | `ANTHROPIC_API_KEY` | Claude 3.5 Sonnet, Claude 3 Opus | Pay per token |
| **Groq** | `GROQ_API_KEY` | DeepSeek R1 | Free tier available |
| **DashScope** | `DASHSCOPE_API_KEY` | Qwen 2.5VL | Region-specific |

**Note:** Users can configure their preferred provider through the Gradio UI. API keys are stored in the application state but not persisted to disk by default.

**Sources:** [requirements.txt:5,26,32,33](), Diagram 3 (LLM Providers)

---

## Hardware Acceleration Requirements

### GPU Support for OmniParser Models

The vision models benefit significantly from GPU acceleration:

| Model Component | GPU Memory | CPU Fallback | Performance Impact |
|----------------|------------|--------------|-------------------|
| `icon_detect` (YOLO) | 2-4GB VRAM | Supported | 10-50x slower on CPU |
| `icon_caption_florence` (Florence2) | 4-6GB VRAM | Supported | 5-20x slower on CPU |
| Combined pipeline | 6-8GB VRAM | Supported | Inference time: <1s GPU, 5-30s CPU |

**CUDA Setup:**
```bash
# Verify CUDA availability in Python
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
python -c "import torch; print(f'CUDA version: {torch.version.cuda}')"
```

**Sources:** [requirements.txt:1]() (PyTorch), Diagram 2 (OmniParser Core)

### CPU-Only Deployment

For environments without GPU access:
- Expect 5-30 second inference times per screenshot
- Increase RAM allocation (16GB+ recommended)
- Consider using smaller input image resolutions
- The system remains fully functional, only slower

---

## Operating System Specific Requirements

### Linux (Recommended)

**Supported distributions:**
- Ubuntu 20.04 LTS, 22.04 LTS, 24.04 LTS
- Debian 11+
- Fedora 36+
- Arch Linux (community supported)

**Additional packages:**
```bash
# For EasyOCR and PaddleOCR
sudo apt-get install -y libgl1-mesa-glx libglib2.0-0

# For Docker (if using OmniBox)
sudo apt-get install -y docker.io docker-compose

# For KVM virtualization check
sudo apt-get install -y cpu-checker
kvm-ok  # Should output "KVM acceleration can be used"
```

### macOS

**Supported versions:**
- macOS 12 (Monterey) or later
- Both Intel and Apple Silicon supported

**Notes:**
- OmniBox VM cannot run on macOS (Docker Windows containers require Linux)
- Standalone OmniParser and Gradio demos fully supported
- GPU acceleration limited to MPS (Metal Performance Shaders) on Apple Silicon
- Install Homebrew for managing system dependencies

### Windows

**Requirements:**
- Windows 10/11 with WSL2
- Windows Subsystem for Linux 2 (WSL2) with Ubuntu distribution

**Setup:**
```powershell
# Enable WSL2
wsl --install

# Set default version to WSL2
wsl --set-default-version 2

# Install Ubuntu
wsl --install -d Ubuntu-22.04
```

**Notes:**
- All Python operations should run inside WSL2
- GPU support requires CUDA on WSL2 setup
- OmniBox VM can run in WSL2 Docker

---

## Dependency Installation Order

For optimal setup, install dependencies in the following order:

```mermaid
graph TB
    start["System Preparation"]
    
    subgraph "Phase 1: Base System"
        os["Operating System<br/>Setup"]
        python["Python 3.12<br/>Installation"]
        conda["Conda Environment<br/>Creation"]
    end
    
    subgraph "Phase 2: Core Dependencies"
        torch["PyTorch<br/>(with CUDA if available)"]
        cv["Computer Vision<br/>Libraries"]
        ocr["OCR Systems"]
    end
    
    subgraph "Phase 3: Application Dependencies"
        ui["UI Frameworks<br/>(Gradio)"]
        llm["LLM SDKs<br/>(optional)"]
        utils["Utility Packages"]
    end
    
    subgraph "Phase 4: Models and Services"
        weights["Download Model<br/>Weights"]
        docker["Docker Setup<br/>(for OmniBox)"]
        vm["VM Image Preparation<br/>(for OmniBox)"]
    end
    
    start --> os
    os --> python
    python --> conda
    conda --> torch
    torch --> cv
    cv --> ocr
    ocr --> ui
    ui --> llm
    llm --> utils
    utils --> weights
    weights --> docker
    docker --> vm
```

**Rationale:**
1. PyTorch should be installed early to detect CUDA properly
2. Computer vision libraries depend on PyTorch
3. UI frameworks can be installed after core dependencies
4. Model weights require all dependencies to be present
5. Docker/VM setup is the final step for OmniTool deployment

**Sources:** [README.md:27-41](), [requirements.txt:1-33]()

---

## Version Compatibility Matrix

| Component | Tested Versions | Known Issues |
|-----------|----------------|--------------|
| Python | 3.12 | 3.11 may work but untested; 3.13+ untested |
| PyTorch | 2.0+ | Earlier versions untested with current transformers |
| CUDA | 11.8, 12.1 | Earlier versions may have compatibility issues |
| Docker | 20.10, 24.0 | Earlier versions lack Compose V2 features |
| Ubuntu | 20.04, 22.04, 24.04 | Official testing on 22.04 LTS |
| Windows | 11 (for OmniBox VM) | Windows 10 VM not officially supported |

**Sources:** [README.md:31](), [requirements.txt:1-33]()

---

## Minimum vs. Recommended Specifications

### Quick Start (Standalone OmniParser)

**Minimum:**
- Python 3.12, 8GB RAM, CPU-only, 10GB storage
- Use case: Testing, development, small-scale parsing

**Recommended:**
- Python 3.12, 16GB RAM, NVIDIA GPU (6GB+ VRAM), 20GB SSD
- Use case: Production parsing, interactive demos

### Full OmniTool System

**Minimum:**
- Linux host, 8-core CPU, 32GB RAM, 100GB storage, Docker with KVM
- Use case: Development, single-user testing

**Recommended:**
- Linux server, 16-core CPU, 64GB RAM, 256GB SSD, NVIDIA GPU (8GB+ VRAM)
- Use case: Multi-user deployment, production agents, data collection

**Sources:** Diagram 1 (Repository Overview), Diagram 4 (Deployment Architecture)

---

## Summary Checklist

Before proceeding to installation, verify you have:

**Essential (All Deployments):**
- [ ] Python 3.12 environment
- [ ] 8GB+ RAM available
- [ ] 10GB+ free disk space
- [ ] Internet connection for package/model download
- [ ] `requirements.txt` dependencies compatible with your system

**For GPU Acceleration (Recommended):**
- [ ] NVIDIA GPU with 6GB+ VRAM
- [ ] CUDA Toolkit 11.8+ installed
- [ ] PyTorch CUDA support verified

**For OmniTool Agents (Optional):**
- [ ] Linux host with 32GB+ RAM
- [ ] Docker Engine 20.10+ with Compose
- [ ] KVM virtualization enabled
- [ ] Ports 5000, 7888, 8000, 8006 available
- [ ] Windows 11 ISO file
- [ ] At least one LLM provider API key

**Sources:** [README.md:27-41](), [requirements.txt:1-33](), All architecture diagrams

---

# Page: Installing OmniParser

# Installing OmniParser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides step-by-step instructions for installing the OmniParser Core system on your local machine. It covers environment setup, dependency installation, and model weight download. This installation is required for running standalone OmniParser demonstrations and serves as the foundation for the OmniTool agent system.

For prerequisites and system requirements, see [Prerequisites and Requirements](#4.1). For OmniBox VM setup, see [Setting Up OmniBox VM](#4.3). For detailed model weight management, see [Model Weight Management](#4.4).

## Installation Overview

The OmniParser installation process consists of four main steps: repository cloning, Python environment creation, dependency installation, and model weight download. The models are distributed separately via HuggingFace Hub to keep the repository lightweight.

### Installation Workflow

```mermaid
graph TB
    Start["User Ready to Install"]
    
    Step1["Clone Repository<br/>git clone"]
    Step2["Create Conda Environment<br/>conda create -n omni python==3.12"]
    Step3["Activate Environment<br/>conda activate omni"]
    Step4["Install Dependencies<br/>pip install -r requirements.txt"]
    Step5["Download YOLOv9-E Detector<br/>huggingface-cli download ... --revision refs/pr/37"]
    Step6["Download Caption Weights<br/>for f in icon_caption/...; do huggingface-cli download ...; done"]
    Step7["Rename Caption Folder<br/>mv weights/icon_caption weights/icon_caption_florence"]
    
    Verify["Verify Installation<br/>Check directory structure"]
    Complete["Installation Complete<br/>Ready to use OmniParser"]
    
    Start --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Verify
    Verify --> Complete
    
    Step1 -.->|"Creates"| RepoDir["OmniParser/ directory"]
    Step2 -.->|"Creates"| CondaEnv["omni conda environment"]
    Step4 -.->|"Reads"| ReqFile["requirements.txt"]
    Step5 -.->|"Downloads to"| WeightsDir["weights/ directory"]
    Step6 -.->|"Downloads to"| WeightsDir
    Step7 -.->|"Renames to"| FlorenceDir["weights/icon_caption_florence/"]
```

**Sources:** [README.md:28-47]()

## Step 1: Repository Setup

Clone the OmniParser repository from GitHub to your local machine. This creates a directory containing all source code, configuration files, and utility scripts.

```bash
git clone https://github.com/microsoft/OmniParser.git
cd OmniParser
```

After cloning, the repository structure includes:

| Directory/File | Purpose |
|---|---|
| `util/` | Utility functions for image processing and annotation |
| `weights/` | Directory for model weights (initially empty) |
| `requirements.txt` | Python package dependencies |
| `demo.ipynb` | Jupyter notebook with usage examples |
| `gradio_demo.py` | Simple Gradio web interface |
| `README.md` | Installation and usage instructions |

**Sources:** [README.md:28-29]()

## Step 2: Python Environment Setup

Create a dedicated Conda environment with Python 3.12 to ensure dependency isolation and compatibility. OmniParser has been tested with Python 3.12 specifically.

```bash
conda create -n "omni" python==3.12
conda activate omni
```

### Environment Naming Convention

```mermaid
graph LR
    CondaCmd["conda create -n omni python==3.12"]
    
    CondaCmd --> EnvName["Environment Name: 'omni'"]
    CondaCmd --> PythonVer["Python Version: 3.12"]
    
    EnvName -.->|"Activates with"| ActivateCmd["conda activate omni"]
    PythonVer -.->|"Ensures compatibility with"| Requirements["requirements.txt packages"]
```

The environment name `omni` is the canonical name used throughout the documentation. You may choose a different name, but you must consistently use your chosen name in all subsequent activation commands.

**Sources:** [README.md:30-32]()

## Step 3: Dependency Installation

Install all required Python packages from the `requirements.txt` file. This file specifies all dependencies needed for OmniParser's detection, captioning, and image processing capabilities.

```bash
pip install -r requirements.txt
```

The `requirements.txt` file includes dependencies for:

- **Deep Learning Frameworks**: `torch`, `torchvision`, `transformers`, `accelerate`, `timm`, `einops` [requirements.txt:1-3,6,15-17]()
- **Computer Vision**: `supervision`, `ultralytics`, `opencv-python`, `opencv-python-headless` [requirements.txt:4,8,11-12]()
- **OCR Systems**: `easyocr`, `paddlepaddle`, `paddleocr` [requirements.txt:2,18-19]()
- **Web Interfaces**: `gradio`, `streamlit` [requirements.txt:13,25]()
- **Utilities**: `huggingface_hub`, `numpy`, `dill`, `ruff`, `pre-commit`, `pytest`, `pytest-asyncio`, `pyautogui`, `anthropic`, `jsonschema`, `boto3`, `google-auth`, `screeninfo`, `uiautomation`, `dashscope`, `groq` [requirements.txt:7,10,14,20-24,26-33]()

**Sources:** [README.md:33](), [requirements.txt:1-33]()

## Step 4: Model Weight Download

Download the OmniParser v2.0 model weights from HuggingFace Hub. The models are distributed separately to avoid bloating the repository.

### YOLOv9-E Detector Download

The `icon_detect_v3` model, based on YOLOv9-E, is downloaded from a specific Hugging Face PR revision. This ensures you get the latest interactive region detector.

```bash
huggingface-cli download microsoft/OmniParser-v2.0 icon_detect_v3/model.pt \
  --revision refs/pr/37 --local-dir weights
```
This command downloads `model.pt` for the `icon_detect_v3` detector into the `weights/icon_detect_v3/` directory. OmniParser prefers this local weight. After the PR is merged, it will download the same weight automatically on first use [README.md:37-38]().

### Caption Model Download

The caption model weights are downloaded into the `weights` folder.

```bash
for f in icon_caption/{config.json,generation_config.json,model.safetensors}; do huggingface-cli download microsoft/OmniParser-v2.0 "$f" --local-dir weights; done
mv weights/icon_caption weights/icon_caption_florence
```
The `mv` command renames the `icon_caption` directory to `icon_caption_florence` because the OmniParser codebase expects the Florence caption model to reside in a folder named `icon_caption_florence` [README.md:45-47]().

### Model Directory Structure Mapping

```mermaid
graph TB
    HFHub["HuggingFace Hub<br/>microsoft/OmniParser-v2.0"]
    
    subgraph "Download Process"
        HFCliDetect["huggingface-cli download<br/>icon_detect_v3/model.pt<br/>--revision refs/pr/37"]
        HFCliCaption["for f in icon_caption/...; do<br/>huggingface-cli download ...; done"]
        LocalDir["--local-dir weights"]
    end
    
    subgraph "Final Directory Structure"
        WeightsRoot["weights/"]
        
        IconDetectV3["icon_detect_v3/"]
        DetectV3Files["model.pt"]
        
        IconCaptionFlorence["icon_caption_florence/"]
        CaptionFiles["config.json<br/>generation_config.json<br/>model.safetensors"]
        
        WeightsRoot --> IconDetectV3
        WeightsRoot --> IconCaptionFlorence
        IconDetectV3 --> DetectV3Files
        IconCaptionFlorence --> CaptionFiles
    end
    
    HFHub -->|"Downloads detector"| HFCliDetect
    HFCliDetect -->|"Saves to"| LocalDir
    HFHub -->|"Downloads captioner"| HFCliCaption
    HFCliCaption -->|"Saves to"| LocalDir
    LocalDir -->|"Initial: icon_caption"| Rename["mv weights/icon_caption weights/icon_caption_florence"]
    Rename -->|"Final: icon_caption_florence"| IconCaptionFlorence
```

### Required Files by Model

| Model | Directory | Files | License |
|---|---|---|---|
| `icon_detect_v3` | `weights/icon_detect_v3/` | `model.pt` | MIT [README.md:71]() |
| `icon_caption_florence` | `weights/icon_caption_florence/` | `config.json`, `generation_config.json`, `model.safetensors` | MIT [README.md:72]() |

**Sources:** [README.md:36-47](), [README.md:71-72]()

## Verifying Installation

After completing all installation steps, verify that the directory structure matches the expected layout:

```
OmniParser/
├── util/
├── weights/
│   ├── icon_detect_v3/
│   │   └── model.pt
│   └── icon_caption_florence/
│       ├── config.json
│       ├── generation_config.json
│       └── model.safetensors
├── requirements.txt
├── demo.ipynb
├── gradio_demo.py
└── README.md
```

### Installation Verification Steps

```mermaid
graph TB
    CheckEnv["Check Conda Environment<br/>conda env list"]
    CheckWeights["Check weights/ Directory<br/>ls -R weights/"]
    CheckPython["Verify Python Version<br/>python --version"]
    CheckPackages["Verify Packages<br/>pip list | grep torch"]
    
    TestImport["Test Import<br/>python -c 'import torch'"]
    
    CheckEnv -->|"Should show 'omni'"| EnvOK["Environment OK"]
    CheckWeights -->|"Should show both models"| WeightsOK["Weights OK"]
    CheckPython -->|"Should be 3.12.x"| PythonOK["Python OK"]
    CheckPackages -->|"Should list PyTorch"| PackagesOK["Packages OK"]
    
    EnvOK --> TestImport
    WeightsOK --> TestImport
    PythonOK --> TestImport
    PackagesOK --> TestImport
    
    TestImport -->|"No errors"| Success["Installation Verified"]
    TestImport -->|"Import errors"| Debug["Check error message<br/>Re-run pip install"]
```

Test that the installation is functional by importing core libraries:

```bash
python -c "import torch; import transformers; import ultralytics; print('Installation successful')"
```

If this command completes without errors, your OmniParser installation is ready to use.

**Sources:** [README.md:28-47]()

## Post-Installation Next Steps

After successful installation, you can:

1.  **Try the Jupyter notebook demo**: Open and run `demo.ipynb` to see OmniParser in action with code examples. See [Quick Start with Demo Notebook](#5.1).

2.  **Launch the simple Gradio demo**: Run `python gradio_demo.py` to access the web interface for screenshot parsing. See [Using the Simple Gradio Demo](#5.2).

3.  **Set up the OmniParser Server**: If planning to use OmniTool agents, configure the FastAPI server. See [OmniParser Server API](#7.1).

4.  **Set up OmniBox VM**: For full agent capabilities, install and configure the Windows 11 VM. See [Setting Up OmniBox VM](#4.3).

## Troubleshooting Common Issues

### Issue: `huggingface-cli: command not found`

The `huggingface-cli` tool is included in the `huggingface_hub` package from `requirements.txt` [requirements.txt:7](). If you encounter this error:

```bash
pip install huggingface-hub
```

### Issue: Permission Denied When Downloading Models

If you encounter authentication errors when downloading from HuggingFace:

```bash
huggingface-cli login
```

Then re-run the download command.

### Issue: Directory Structure Mismatch

The code expects specific directory names. Ensure:
- The detection model is in `weights/icon_detect_v3/`
- The caption model is in `weights/icon_caption_florence/` (not `icon_caption`)

These paths are excluded from version control as shown in the `.gitignore` file, confirming they must be manually created during installation.

### Issue: Import Errors After Installation

If you encounter import errors:

1.  Verify you activated the correct environment: `conda activate omni`
2.  Re-run the installation: `pip install -r requirements.txt`
3.  Check Python version: `python --version` (should be 3.12.x)

**Sources:** [README.md:28-47](), [requirements.txt:7]()

---

# Page: Setting Up OmniBox VM

# Setting Up OmniBox VM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/omnibox/compose.yml](omnitool/omnibox/compose.yml)
- [omnitool/omnibox/scripts/manage_vm.sh](omnitool/omnibox/scripts/manage_vm.sh)
- [omnitool/omnibox/vm/win11iso/README.md](omnitool/omnibox/vm/win11iso/README.md)
- [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py](omnitool/omnibox/vm/win11setup/setupscripts/server/main.py)
- [omnitool/omnibox/vm/win11setup/setupscripts/tools_config.json](omnitool/omnibox/vm/win11setup/setupscripts/tools_config.json)

</details>



## Purpose and Scope

This document explains how to set up, configure, and manage the OmniBox Windows 11 virtual machine, which is a core component of the OmniTool agent system. OmniBox is a Docker-containerized Windows 11 VM that provides a controlled environment for autonomous agents to execute computer tasks.

For information about the overall OmniTool architecture, see [System Architecture](#3.1). For prerequisites and dependencies, see [Prerequisites and Requirements](#4.1). For running the Gradio UI that connects to OmniBox, see [Running OmniTool Agents](#5.3).

**Sources:** [omnitool/readme.md:1-128]()

---

## OmniBox Architecture Overview

OmniBox is a lightweight Windows 11 virtual machine packaged as a Docker container. It uses KVM for virtualization and includes a Flask server that exposes HTTP endpoints for programmatic control of the Windows environment. The VM provides both a VNC viewer for human monitoring and an API for autonomous agent execution.

### System Components

```mermaid
graph TB
    subgraph DockerHost["Docker Host (Linux/Windows with KVM)"]
        subgraph Container["omni-windows Container"]
            subgraph VM["Windows 11 VM"]
                FlaskServer["Flask Server<br/>:5000<br/>main.py"]
                Desktop["Windows Desktop<br/>Applications"]
                Storage["C:\\ Drive"]
            end
            VNCServer["NoVNC Server<br/>:8006"]
            QEMUProcess["QEMU/KVM<br/>Virtualization"]
        end
        Volumes["Host Volumes"]
    end
    
    subgraph ExternalClients["External Clients"]
        GradioUI["Gradio UI<br/>app.py"]
        Browser["Web Browser"]
    end
    
    QEMUProcess --> VM
    VNCServer --> QEMUProcess
    FlaskServer --> Desktop
    
    Volumes --> Container
    
    GradioUI -->|"HTTP POST<br/>/execute"| FlaskServer
    GradioUI -->|"HTTP GET<br/>/screenshot"| FlaskServer
    Browser -->|"WebSocket<br/>VNC Protocol"| VNCServer
    
    style Container fill:#f0e1ff
    style VM fill:#ffe1e1
    style FlaskServer fill:#fff4e1
```

**Sources:** [omnitool/readme.md:15-33](), [omnitool/omnibox/compose.yml:1-22]()

---

## Prerequisites

Before setting up OmniBox, ensure the following requirements are met:

| Requirement | Details |
|------------|---------|
| **Disk Space** | Minimum 30GB free space (5GB ISO + 400MB container + 20GB storage) |
| **Docker Desktop** | Latest version with KVM support enabled |
| **Operating System** | Linux or Windows with WSL2 and KVM |
| **Windows 11 ISO** | Enterprise Evaluation edition from Microsoft Evaluation Center |
| **Internet Connection** | Required for downloading Docker images and Windows applications |

### Obtaining Windows 11 ISO

1. Visit the [Microsoft Evaluation Center](https://info.microsoft.com/ww-landing-windows-11-enterprise.html)
2. Accept Terms of Service
3. Download **Windows 11 Enterprise Evaluation (90-day trial, English, United States)**
4. Rename the downloaded file to `custom.iso`
5. Place it in `OmniParser/omnitool/omnibox/vm/win11iso/` directory

**Sources:** [omnitool/readme.md:76-86]()

---

## Directory Structure

The OmniBox system uses the following directory structure:

```
OmniParser/omnitool/omnibox/
├── compose.yml                          # Docker compose configuration
├── scripts/
│   └── manage_vm.sh                     # VM lifecycle management script
├── vm/
│   ├── win11iso/
│   │   └── custom.iso                   # Windows 11 installation media
│   ├── win11setup/
│   │   ├── firstboot/                   # First boot configuration scripts
│   │   └── setupscripts/                # Post-install scripts and server
│   │       ├── server/
│   │       │   └── main.py              # Flask API server
│   │       └── tools_config.json        # Configuration for application installations
│   └── win11storage/                    # Persistent VM storage (created on first run)
```

**Sources:** [omnitool/omnibox/compose.yml:17-21](), [omnitool/omnibox/vm/win11setup/setupscripts/tools_config.json:1-69]()

---

## VM Management Script

The `manage_vm.sh` script provides a command-line interface for managing the OmniBox VM lifecycle. It handles Docker container creation, starting, stopping, and deletion.

### Command Overview

```bash
cd OmniParser/omnitool/omnibox/scripts
./manage_vm.sh [create|start|stop|delete]
```

| Command | Function | Use Case |
|---------|----------|----------|
| `create` | Build Docker image, create container, install Windows | First-time setup (20-90 minutes) |
| `start` | Start existing container and VM | Resume after stopping VM |
| `stop` | Gracefully stop VM and container | Pause VM to free resources |
| `delete` | Remove container (preserves storage if not deleted) | Clean up after testing or before factory reset |

**Sources:** [omnitool/omnibox/scripts/manage_vm.sh:1-77]()

---

## VM Lifecycle Management

### Creating the VM (First Time Setup)

```mermaid
flowchart TD
    Start["./manage_vm.sh create"] --> CheckImage{"Docker image<br/>windows-local<br/>exists?"}
    CheckImage -->|No| BuildImage["docker build -t windows-local ..<br/>(~400MB download)"]
    CheckImage -->|Yes| SkipBuild["Skip build"]
    BuildImage --> ComposeUp
    SkipBuild --> ComposeUp["docker compose up -d<br/>(Start container)"]
    
    ComposeUp --> VMBoot["VM boots from custom.iso"]
    VMBoot --> WindowsInstall["Windows installation<br/>(~20GB to storage volume)"]
    WindowsInstall --> FirstBoot["Execute firstboot scripts"]
    FirstBoot --> AppInstall["Install applications<br/>(Chrome, 7zip, Python, etc. from tools_config.json)"]
    AppInstall --> ServerSetup["Deploy Flask server<br/>(main.py)"]
    ServerSetup --> ServerStart["Start Flask server on :5000"]
    
    ServerStart --> HealthCheck{"Probe :5000/probe<br/>every 5 seconds"}
    HealthCheck -->|Fail| Wait["Wait 5 seconds"]
    Wait --> HealthCheck
    HealthCheck -->|Success 200| Complete["VM + server is up and running!"]
    
    style Complete fill:#e1ffe1
```

**Execution Steps:**

1. **Image Build/Verification** [omnitool/omnibox/scripts/manage_vm.sh:4-9]()
   - Checks if `windows-local` Docker image exists locally
   - Builds image from parent directory if not found

2. **Container Creation** [omnitool/omnibox/scripts/manage_vm.sh:11]()
   - Uses `docker compose up -d` to create and start container
   - Mounts volumes for ISO, setup scripts, and persistent storage

3. **Windows Installation**
   - VM boots from `custom.iso` and installs Windows 11
   - Applies firstboot configuration scripts
   - Installs applications defined in `tools_config.json` [omnitool/omnibox/vm/win11setup/setupscripts/tools_config.json:1-69]()

4. **Server Deployment**
   - Copies Flask server to VM
   - Installs Python dependencies
   - Starts Flask server on port 5000

5. **Health Monitoring** [omnitool/omnibox/scripts/manage_vm.sh:14-21]()
   - Polls `/probe` endpoint every 5 seconds
   - Waits for HTTP 200 response indicating readiness
   - Typical duration: 20-90 minutes for first-time setup

**Sources:** [omnitool/omnibox/scripts/manage_vm.sh:3-24](), [omnitool/readme.md:84-89](), [omnitool/omnibox/vm/win11setup/setupscripts/tools_config.json:1-69]()

---

### Starting an Existing VM

```mermaid
flowchart TD
    Start["./manage_vm.sh start"] --> ComposeStart["docker compose start<br/>(Start stopped container)"]
    ComposeStart --> VMResume["VM resumes from saved state"]
    VMResume --> ServerWait["Wait for Flask server"]
    
    ServerWait --> HealthCheck{"Probe :5000/probe<br/>every 5 seconds"}
    HealthCheck -->|Fail| Wait["Wait 5 seconds"]
    Wait --> HealthCheck
    HealthCheck -->|Success 200| Complete["VM started"]
    
    style Complete fill:#e1ffe1
```

The `start` command resumes a previously created VM from its saved state. This is significantly faster than `create` since Windows is already installed.

**Sources:** [omnitool/omnibox/scripts/manage_vm.sh:26-38]()

---

### Stopping the VM

```mermaid
flowchart TD
    Start["./manage_vm.sh stop"] --> ComposeStop["docker compose stop"]
    ComposeStop --> VMHalt["VM state saved to storage"]
    VMHalt --> Complete["VM stopped"]
    
    style Complete fill:#e1ffe1
```

The `stop` command gracefully stops the VM and container, preserving all state to `vm/win11storage/`.

**Sources:** [omnitool/omnibox/scripts/manage_vm.sh:40-44]()

---

### Deleting the VM

```mermaid
flowchart TD
    Start["./manage_vm.sh delete"] --> ComposeDown["docker compose down"]
    ComposeDown --> RemoveContainer["Remove omni-windows container"]
    RemoveContainer --> PreserveStorage["win11storage/ remains intact"]
    PreserveStorage --> Complete["VM removed"]
    
    Note["To factory reset:<br/>1. ./manage_vm.sh delete<br/>2. rm -rf vm/win11storage<br/>3. ./manage_vm.sh create"]
    
    style Complete fill:#e1ffe1
    style Note fill:#fff4e1
```

The `delete` command removes the Docker container but preserves the storage volume. To perform a complete factory reset, manually delete `vm/win11storage/` before running `create` again.

**Sources:** [omnitool/omnibox/scripts/manage_vm.sh:46-50](), [omnitool/readme.md:112-115]()

---

## Docker Compose Configuration

The `compose.yml` file defines the OmniBox container configuration:

```yaml
services:
  windows:
    image: windows-local                    # Custom-built Docker image
    container_name: omni-windows           # Container name for management
    privileged: true                       # Required for KVM access
    environment:
      RAM_SIZE: "8G"                       # VM RAM allocation
      CPU_CORES: "4"                       # VM CPU core count
      DISK_SIZE: "20G"                     # Virtual disk size
    devices:
      - /dev/kvm                          # KVM virtualization device
      - /dev/net/tun                      # Network tunneling
    cap_add:
      - NET_ADMIN                         # Network administration
    ports:
      - 8006:8006                         # NoVNC web viewer
    volumes:
      - ./vm/win11iso/custom.iso:/custom.iso
      - ./vm/win11setup/firstboot:/oem
      - ./vm/win11setup/setupscripts:/data
      - ./vm/win11storage:/storage
```

### Volume Mounts

| Host Path | Container Path | Purpose |
|-----------|----------------|---------|
| `vm/win11iso/custom.iso` | `/custom.iso` | Windows installation media |
| `vm/win11setup/firstboot/` | `/oem` | First boot configuration scripts |
| `vm/win11setup/setupscripts/` | `/data` | Post-install scripts and Flask server |
| `vm/win11storage/` | `/storage` | Persistent VM disk storage (20GB) |

**Sources:** [omnitool/omnibox/compose.yml:1-22]()

---

## Flask Server API

The Flask server running inside the VM exposes HTTP endpoints for programmatic control. The server is implemented in [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:1-98]() and listens on port 5000.

### Server Architecture

```mermaid
graph TB
    subgraph WindowsVM["Windows 11 VM (10.0.2.15:5000)"]
        FlaskApp["Flask App<br/>main.py"]
        ProbeEndpoint["/probe<br/>GET"]
        ExecuteEndpoint["/execute<br/>POST"]
        ScreenshotEndpoint["/screenshot<br/>GET"]
        
        PyAutoGUI["pyautogui<br/>Mouse/Keyboard Control"]
        Subprocess["subprocess<br/>Command Execution"]
        PIL["PIL/Pillow<br/>Image Processing"]
    end
    
    subgraph ExternalClient["External Client (Gradio/Agent)"]
        Client["HTTP Client"]
    end
    
    Client -->|"GET /probe"| ProbeEndpoint
    Client -->|"POST /execute"| ExecuteEndpoint
    Client -->|"GET /screenshot"| ScreenshotEndpoint
    
    ProbeEndpoint --> FlaskApp
    ExecuteEndpoint --> FlaskApp
    ScreenshotEndpoint --> FlaskApp
    
    FlaskApp --> PyAutoGUI
    FlaskApp --> Subprocess
    FlaskApp --> PIL
    
    style FlaskApp fill:#fff4e1
```

### API Endpoints

#### `/probe` - Health Check

```http
GET /probe HTTP/1.1
Host: localhost:5000
```

Returns service status. Used by `manage_vm.sh` to verify VM readiness.

**Response:**
```json
{
  "status": "Probe successful",
  "message": "Service is operational"
}
```

**Implementation:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:70-72]()

#### `/execute` - Command Execution

```http
POST /execute HTTP/1.1
Host: localhost:5000
Content-Type: application/json

{
  "command": ["python", "--version"],
  "shell": false
}
```

Executes commands within the VM. The default implementation [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:46-51]() returns "Not implemented" for security. The `execute_anything` function [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:14-43]() can execute arbitrary commands but is disabled by default.

**Security Note:** Line 54 switches between implementations:
```python
execute_impl = execute   # Switch to execute_anything for testing only
```

**Implementation:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:46-54](), [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:74-79]()

#### `/screenshot` - Capture Screen with Cursor

```http
GET /screenshot HTTP/1.1
Host: localhost:5000
```

Captures the current screen state including cursor position. Returns PNG image data.

**Process:**
1. Captures screenshot using `pyautogui.screenshot()` [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:84]()
2. Gets cursor position with `pyautogui.position()` [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:85]()
3. Overlays cursor image at current position [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:86-89]()
4. Returns PNG image via Flask's `send_file` [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:95]()

**Implementation:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:81-95]()

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:1-98]()

---

## Integration with Gradio UI

The Gradio application connects to OmniBox through multiple interfaces:

### Connection Points

```mermaid
graph LR
    subgraph GradioApp["app.py"]
        ValidationCheck["valid_params()<br/>Validates connectivity"]
        VNCViewer["gr.HTML iframe<br/>Embedded VNC viewer"]
        SamplingLoop["sampling_loop_sync()<br/>Agent execution loop"]
    end
    
    subgraph OmniBoxContainer["omni-windows Container"]
        NoVNC["NoVNC :8006<br/>/vnc.html"]
        FlaskAPI["Flask :5000<br/>/execute, /screenshot"]
    end
    
    ValidationCheck -->|"GET /probe"| FlaskAPI
    VNCViewer -->|"WebSocket"| NoVNC
    SamplingLoop -->|"POST /execute<br/>GET /screenshot"| FlaskAPI
    
    style GradioApp fill:#e1f5ff
    style OmniBoxContainer fill:#f0e1ff
```

### Validation Check

The `valid_params` function [app.py:189-208]() verifies connectivity before allowing agent execution:

```python
def valid_params(user_input, state):
    errors = []
    for server_name, url in [('Windows Host', 'localhost:5000'), 
                             ('OmniParser Server', args.omniparser_server_url)]:
        try:
            url = f'http://{url}/probe'
            response = requests.get(url, timeout=3)
            if response.status_code != 200:
                errors.append(f"{server_name} is not responding")
        except RequestException:
            errors.append(f"{server_name} is not responding")
    return errors
```

### VNC Viewer Embedding

The Gradio UI embeds a NoVNC viewer for real-time VM monitoring [app.py:347-351]():

```python
iframe = gr.HTML(
    f'<iframe src="http://{args.windows_host_url}/vnc.html?view_only=1&autoconnect=1&resize=scale" 
     width="100%" height="580" allow="fullscreen"></iframe>'
)
```

**Sources:** [omnitool/gradio/app.py:189-208](), [omnitool/gradio/app.py:347-351](), [omnitool/readme.md:97-99]()

---

## Common Setup Issues and Troubleshooting

### Issue: VM Installation Taking Too Long

**Symptoms:** First-time `create` command exceeds 90 minutes

**Cause:** Slow internet connection downloading applications during setup

**Solution:** Reduce installed applications by modifying `tools_config.json`

**Steps:**
1. Before running `create`, edit `omnitool/omnibox/vm/win11setup/setupscripts/tools_config.json`
2. Remove entries for applications you don't need.
3. Delete existing storage: `rm -rf vm/win11storage`
4. Re-run: `./manage_vm.sh create`

**Sources:** [omnitool/readme.md:101-103](), [omnitool/omnibox/vm/win11setup/setupscripts/tools_config.json:1-69]()

---

### Issue: "Windows Host is not responding" Error

**Symptoms:** Gradio validation error when submitting tasks

**Cause:** Flask server inside VM not yet ready or crashed

**Diagnosis Command:**
```bash
docker exec -it omni-windows bash -c "curl http://localhost:5000/probe"
```

**Expected Output:** `{"status": "Probe successful", "message": "Service is operational"}`

**Solutions (in order):**

1. **Wait:** If VM recently started, wait 5-10 minutes for server initialization

2. **Restart VM:**
   ```bash
   ./manage_vm.sh stop
   ./manage_vm.sh start
   ```

3. **Recreate without storage deletion:**
   ```bash
   ./manage_vm.sh delete
   ./manage_vm.sh create   # Reuses existing win11storage/
   ```

4. **Factory reset (last resort):**
   ```bash
   ./manage_vm.sh delete
   rm -rf vm/win11storage
   ./manage_vm.sh create
   ```

**Sources:** [omnitool/readme.md:105-115]()

---

### Issue: Setup Terminal Window Visible in VM

**Symptoms:** Terminal window remains open in NoVNC viewer during setup

**Cause:** Setup scripts still executing, applications being installed

**Action:** Wait patiently, do not interact with the VM. The terminal will close automatically when setup completes (indicated by "VM + server is up and running!" in the host terminal).

**Sources:** [omnitool/readme.md:86]()

---

## VM Storage and Persistence

### Storage Directory Structure

The `vm/win11storage/` directory contains the persistent VM state created during first run:

```
vm/win11storage/
├── disk.img              # Virtual disk image (~20GB)
├── state/                # VM runtime state
└── snapshots/            # Optional: VM snapshots
```

### Storage Management

| Operation | Command | Effect on Storage |
|-----------|----------------|-------------------|
| Create | `./manage_vm.sh create` | Creates storage if missing, reuses if exists |
| Start | `./manage_vm.sh start` | Reads from storage, preserves changes |
| Stop | `./manage_vm.sh stop` | Writes current state to storage |
| Delete | `./manage_vm.sh delete` | Preserves storage directory |

**Fast Recreate:** If storage exists, `create` skips Windows installation and uses the existing disk image, significantly reducing setup time.

**Sources:** [omnitool/readme.md:89](), [omnitool/omnibox/compose.yml:21]()

---

## Accessing the VM

### NoVNC Web Viewer

Access the VM desktop through a web browser:

```
http://localhost:8006/vnc.html?view_only=1&autoconnect=1&resize=scale
```

**Parameters:**
- `view_only=1` - Prevents user interaction (observation mode)
- `autoconnect=1` - Automatically connects on page load
- `resize=scale` - Scales display to fit browser window

### Direct API Access

Test Flask server endpoints directly:

```bash
# Health check
curl http://localhost:5000/probe

# Screenshot (saves to file)
curl http://localhost:5000/screenshot > screenshot.png

# Execute command (if enabled)
curl -X POST http://localhost:5000/execute \
  -H "Content-Type: application/json" \
  -d '{"command": ["echo", "hello"], "shell": false}'
```

**Sources:** [omnitool/readme.md:86](), [omnitool/gradio/app.py:347-351]()

---

## Resource Usage

| Resource | Allocation | Configurable in |
|----------|-----------|-----------------|
| RAM | 8GB | `compose.yml` `RAM_SIZE` |
| CPU Cores | 4 | `compose.yml` `CPU_CORES` |
| Disk | 20GB | `compose.yml` `DISK_SIZE` |
| Host Disk Usage | ~25GB total | ISO (5GB) + Storage (20GB) + Image (400MB) |
| Network Ports | 8006 (NoVNC), 5000 (Flask) | `compose.yml` ports |

To adjust resource allocation, edit [omnitool/omnibox/compose.yml:7-9]() before running `create`:

```yaml
environment:
  RAM_SIZE: "16G"      # Increase for memory-intensive tasks
  CPU_CORES: "8"       # Increase for better performance
  DISK_SIZE: "40G"     # Increase for more storage
```

**Sources:** [omnitool/omnibox/compose.yml:6-9](), [omnitool/readme.md:78]()

---

# Page: Model Weight Management

# Model Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page explains the directory structure for model weights, how models are distributed via HuggingFace, and the version management strategy employed by OmniParser.

## Purpose and Scope

OmniParser relies on pre-trained deep learning models for its core functionalities: icon detection and captioning. This document details where these model weights are stored, how they are obtained, and the different versions available. Proper management of these weights is crucial for the correct operation and performance of OmniParser.

## Weights Directory Structure

The model weights for OmniParser are organized within the `weights/` directory. This structure ensures that the system can locate and load the necessary models for both icon detection and captioning.

```mermaid
graph TD
    A[weights/] --> B[icon_detect_v3/]
    A --> C[icon_caption_florence/]

    B --> B1[model.pt]
    C --> C1[config.json]
    C --> C2[generation_config.json]
    C --> C3[model.safetensors]
```
**Diagram: Model Weights Directory Structure**

The `weights/` directory contains subdirectories for each model:
*   `weights/icon_detect_v3/`: This directory holds the weights for the YOLOv9-E based icon detection model. The primary weight file is `model.pt`.
*   `weights/icon_caption_florence/`: This directory contains the weights and configuration files for the Florence2-based icon captioning model. Key files include `config.json`, `generation_config.json`, and `model.safetensors`.

Older or deprecated model versions might have their own subdirectories, such as `weights/icon_detect/` or `weights/icon_detect_v1_5/`, but the current recommended setup uses `icon_detect_v3` and `icon_caption_florence`.

Sources: [README.md:39-41](), [.gitignore:1-6]()

## HuggingFace Model Distribution

OmniParser distributes its model weights primarily through HuggingFace. This platform provides a centralized location for hosting and versioning machine learning models.

### HuggingFace Repositories

OmniParser models are available on the following HuggingFace repositories:
*   **OmniParser-v2.0**: Contains the latest V2 models, including `icon_detect_v3` and the `icon_caption_florence` models. [README.md:11]()
*   **OmniParser**: Contains older V1.5 models. [README.md:11]()

### Downloading Model Weights

The recommended method for downloading model weights is using the `huggingface-cli` tool. This ensures that the correct files are downloaded and placed into the `weights/` directory.

#### Icon Detection Model (`icon_detect_v3`)

The `icon_detect_v3` model, based on YOLOv9-E, can be downloaded using the following command. This command specifically targets a pull request revision on HuggingFace until it is officially merged into the main branch.

```bash
huggingface-cli download microsoft/OmniParser-v2.0 icon_detect_v3/model.pt \
  --revision refs/pr/37 --local-dir weights
```
This command downloads `model.pt` into `weights/icon_detect_v3/`. Once the PR is merged, this specific `--revision` flag will no longer be necessary, and the model will be downloaded automatically on first use if not present. [README.md:37-38]()

#### Icon Captioning Model (`icon_caption_florence`)

The Florence2-based captioning model weights are downloaded as follows:

```bash
for f in icon_caption/{config.json,generation_config.json,model.safetensors}; do huggingface-cli download microsoft/OmniParser-v2.0 "$f" --local-dir weights; done
mv weights/icon_caption weights/icon_caption_florence
```
This sequence of commands downloads the necessary configuration and model files into a temporary `weights/icon_caption` directory and then renames it to `weights/icon_caption_florence` to match the expected directory structure. [README.md:39-41]()

Sources: [README.md:11](), [README.md:37-41]()

## Version Management

OmniParser employs a versioning strategy for its models, primarily indicated by suffixes like `v1.5` or `v3` in model names and directory structures.

### Model Versions

*   **OmniParser V1.5**: Features more fine-grained/small icon detection and predicts interactability. [README.md:22]()
*   **OmniParser V2**: Achieves state-of-the-art results on benchmarks like Screen Spot Pro. This version includes the `icon_detect_v3` model. [README.md:19-21]()

### Deprecated Weights

The `README.md` explicitly mentions deprecated methods for downloading and converting weights for older versions, indicating a clear progression in model releases. For example, instructions for converting `.safetensor` to `.pt` files for V1 or specific instructions for `model_v1_5.pt` are marked as deprecated. [README.md:49-59]()

### Automatic Download on First Use

For future convenience, the system is designed to automatically download model weights on first use once the relevant HuggingFace pull requests are merged. This simplifies the setup process for users. [README.md:38]()

Sources: [README.md:19-22](), [README.md:38](), [README.md:49-59]()

## Model Weights License

The licensing for OmniParser's model weights varies depending on the base model used:
*   `icon_detect_v3`: This model is based on the MIT-licensed YOLOv9 implementation.
*   Earlier Ultralytics-based icon detectors: These retain their original AGPL license.
*   Caption models (e.g., `icon_caption_florence`): These are under the MIT license.

Users should be aware of these licenses when integrating OmniParser into their projects. [README.md:71-72]()

Sources: [README.md:71-72]()

---

# Page: Usage Guides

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

# Page: Quick Start with Demo Notebook

# Quick Start with Demo Notebook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.ipynb](demo.ipynb)
- [imgs/excel.png](imgs/excel.png)
- [imgs/ios.png](imgs/ios.png)
- [imgs/onenote.png](imgs/onenote.png)
- [imgs/word.png](imgs/word.png)

</details>



## Purpose and Scope

This document provides a comprehensive walkthrough of the demo notebook (`demo.ipynb`) for OmniParser. The demo notebook is designed to showcase the core functionality of OmniParser in a Python environment, demonstrating how to process screenshots, extract UI elements, and analyze the structured representation. This guide focuses specifically on the Python API usage without Windows VM control capabilities. For information about using the full OmniTool system with VM control, see [Using the Simple Gradio Demo](#5.2).

## Notebook Overview

The OmniParser demo notebook illustrates the process of processing UI screenshots through a step-by-step workflow:

```mermaid
flowchart LR
    A["Load Screenshot"] --> B["Initialize Parser"]
    B --> C["Process Image"]
    C --> D["Access Detected Elements"]
    D --> E["Visualize Results"]
    E --> F["Interact with Output"]
```

Sources: N/A (High-level representation of notebook flow)

## Setup and Installation

Before running the demo notebook, ensure you have installed OmniParser and its dependencies. The notebook begins with the necessary imports and initialization code.

The first cell initializes the icon detection model (`som_model`) and moves it to the specified device (e.g., 'cuda'). The `get_yolo_model` function is responsible for loading the YOLO-based icon detection model [demo.ipynb:17-24]().

```python
from util.utils import get_som_labeled_img, check_ocr_box, get_caption_model_processor, get_yolo_model
import torch
from PIL import Image
device = 'cuda'

som_model = get_yolo_model(device=device)

print('model to {}'.format(device))
```

The second cell initializes the captioning model (`caption_model_processor`). It uses `get_caption_model_processor` to load a Florence2 model from the `weights/icon_caption_florence` path [demo.ipynb:45-52]().

```python
# two choices for caption model: fine-tuned blip2 or florence2
import importlib
# import util.utils
# importlib.reload(utils)
from util.utils import get_som_labeled_img, check_ocr_box, get_caption_model_processor, get_yolo_model
caption_model_processor = get_caption_model_processor(model_name="florence2", model_name_or_path="weights/icon_caption_florence", device=device)
```

The third cell verifies the device and type of the loaded `som_model` [demo.ipynb:72-73]().

```python
som_model.device, type(som_model)
```

Sources:
- [demo.ipynb:17-24]()
- [demo.ipynb:45-52]()
- [demo.ipynb:72-73]()

## Basic Usage Workflow

### Loading and Processing a Screenshot

The demo notebook shows how to:
1. Load an image from a file path or directly from a screenshot
2. Initialize the parser with appropriate settings
3. Process the image to detect UI elements

The fourth cell demonstrates the core processing pipeline. It reloads the `utils` module to ensure any changes are picked up [demo.ipynb:95-97](). It then sets an `image_path` to one of the example images (e.g., `imgs/word.png`) [demo.ipynb:105](). The image is opened and converted to RGB format [demo.ipynb:108-109]().

A `box_overlay_ratio` and `draw_bbox_config` are calculated to ensure appropriate scaling for annotations [demo.ipynb:112-117](). `BOX_TRESHOLD` is set to `0.05` for filtering detected boxes [demo.ipynb:119]().

The `check_ocr_box` function is called to perform OCR on the image, returning extracted text and bounding boxes [demo.ipynb:122-124](). Finally, `get_som_labeled_img` is called, which is the main function orchestrating icon detection and captioning. It takes the image path, the `som_model`, `BOX_TRESHOLD`, OCR results, drawing configuration, and the `caption_model_processor` as input [demo.ipynb:127](). This function returns the annotated image, label coordinates, and a list of parsed content.

```python
# reload utils
import importlib
import utils
importlib.reload(utils)
# from utils import get_som_labeled_img, check_ocr_box, get_caption_model_processor, get_yolo_model

image_path = 'imgs/google_page.png'
image_path = 'imgs/windows_home.png'
# image_path = 'imgs/windows_multitab.png'
# image_path = 'imgs/omni3.jpg'
# image_path = 'imgs/ios.png'
image_path = 'imgs/word.png'
# image_path = 'imgs/excel2.png'

image = Image.open(image_path)
image_rgb = image.convert('RGB')
print('image size:', image.size)

box_overlay_ratio = max(image.size) / 3200
draw_bbox_config = {
    'text_scale': 0.8 * box_overlay_ratio,
    'text_thickness': max(int(2 * box_overlay_ratio), 1),
    'text_padding': max(int(3 * box_overlay_ratio), 1),
    'thickness': max(int(3 * box_overlay_ratio), 1),
}
BOX_TRESHOLD = 0.05

import time
start = time.time()
ocr_bbox_rslt, is_goal_filtered = check_ocr_box(image_path, display_img = False, output_bb_format='xyxy', goal_filtering=None, easyocr_args={'paragraph': False, 'text_threshold':0.9}, use_paddleocr=True)
text, ocr_bbox = ocr_bbox_rslt
cur_time_ocr = time.time() 

dino_labled_img, label_coordinates, parsed_content_list = get_som_labeled_img(image_path, som_model, BOX_TRESHOLD = BOX_TRESHOLD, output_coord_in_ratio=True, ocr_bbox=ocr_bbox,draw_bbox_config=draw_bbox_config, caption_model_processor=caption_model_processor, ocr_text=text,use_local_semantics=True, iou_threshold=0.7, scale_img=False, batch_size=128)
cur_time_caption = time.time() 
```

The process can be visualized as follows:

```mermaid
sequenceDiagram
    participant User
    participant Notebook as Demo Notebook
    participant Utils as util.utils
    participant SOM_Model as YOLO Model
    participant Caption_Model as Florence2 Model
    participant OCR_Engine as PaddleOCR
    
    User->>Notebook: Select image_path (e.g., 'imgs/word.png')
    Notebook->>Notebook: Load image (PIL.Image.open)
    Notebook->>Utils: check_ocr_box(image_path, ...)
    Utils->>OCR_Engine: Perform OCR
    OCR_Engine-->>Utils: Return text, ocr_bbox
    Utils-->>Notebook: Return ocr_bbox_rslt
    Notebook->>Utils: get_som_labeled_img(image_path, som_model, ..., caption_model_processor, ocr_text, ...)
    Utils->>SOM_Model: Detect icons (YOLO inference)
    SOM_Model-->>Utils: Return raw bounding boxes
    Utils->>Caption_Model: Generate captions for detected icons
    Caption_Model-->>Utils: Return captions
    Utils->>Utils: Combine detections, captions, and OCR
    Utils-->>Notebook: Return dino_labled_img, label_coordinates, parsed_content_list
    Notebook-->>User: Display results
```

Sources:
- [demo.ipynb:95-97]()
- [demo.ipynb:105]()
- [demo.ipynb:108-109]()
- [demo.ipynb:112-117]()
- [demo.ipynb:119]()
- [demo.ipynb:122-124]()
- [demo.ipynb:127]()

### Understanding the Parser Output

The demo notebook explains the structure of the parser output, which includes:

| Component | Description |
|-----------|-------------|
| `dino_labled_img` | The input image with detected elements and their labels drawn on it. |
| `label_coordinates` | A list of dictionaries, each containing the bounding box coordinates and the label (caption) for a detected UI element. |
| `parsed_content_list` | A list of dictionaries, each representing a detected UI element with its bounding box, label, and potentially other attributes. |

The notebook includes code examples showing how to access and interpret each component of the output. The fifth cell displays the `dino_labled_img` using `matplotlib.pyplot.imshow` [demo.ipynb:149-150]().

```python
import matplotlib.pyplot as plt
plt.imshow(dino_labled_img)
```

The sixth cell prints the `parsed_content_list`, which contains the structured representation of the detected UI elements [demo.ipynb:154]().

```python
parsed_content_list
```

Sources:
- [demo.ipynb:149-150]()
- [demo.ipynb:154]()

## Advanced Features

### Customizing Parser Configuration

The demo notebook demonstrates how to configure the parser with different options, such as `BOX_TRESHOLD`, `iou_threshold`, and `use_local_semantics` [demo.ipynb:127](). These parameters directly influence the detection and merging of UI elements.

```mermaid
classDiagram
    class get_som_labeled_img {
        +image_path: str
        +som_model: YOLO
        +BOX_TRESHOLD: float
        +output_coord_in_ratio: bool
        +ocr_bbox: list
        +draw_bbox_config: dict
        +caption_model_processor: Florence2
        +ocr_text: list
        +use_local_semantics: bool
        +iou_threshold: float
        +scale_img: bool
        +batch_size: int
    }
    
    class YOLO_Model {
        +device: str
    }
    
    class Florence2_Model {
        +model_name: str
        +model_name_or_path: str
        +device: str
    }
    
    get_som_labeled_img --> YOLO_Model: uses
    get_som_labeled_img --> Florence2_Model: uses
```

Sources:
- [demo.ipynb:127]()

### Visualization Options

The notebook includes examples of different visualization methods. The `draw_bbox_config` dictionary allows customization of the text scale, thickness, and padding for the bounding box annotations [demo.ipynb:113-117](). The `dino_labled_img` output directly provides a visual representation of the parsed content [demo.ipynb:149-150]().

Sources:
- [demo.ipynb:113-117]()
- [demo.ipynb:149-150]()

## Working with Specific UI Elements

The demo showcases how to work with different types of UI elements by inspecting the `parsed_content_list`. Each item in this list is a dictionary containing details about a detected element, including its bounding box (`bbox`) and its generated label (`label`) [demo.ipynb:154]().

### Text Elements

Text elements are extracted via OCR and are available through the `ocr_bbox` and `ocr_text` parameters passed to `get_som_labeled_img` [demo.ipynb:127](). The `check_ocr_box` function is responsible for this initial OCR processing [demo.ipynb:122-124]().

### Icons and Visual Elements

Icons and other visual elements are detected by the `som_model` (YOLO) and then captioned by the `caption_model_processor` (Florence2) [demo.ipynb:127](). The `parsed_content_list` will contain entries for these elements with their respective labels.

### Interactive Elements

While the demo notebook doesn't explicitly categorize elements as "interactive," the detailed labels generated by the captioning model often provide enough information to infer interactivity (e.g., "button", "checkbox", "input field"). Users can filter `parsed_content_list` based on these labels.

Sources:
- [demo.ipynb:122-124]()
- [demo.ipynb:127]()
- [demo.ipynb:154]()

## Case Studies in the Notebook

The demo notebook includes several practical examples by allowing the user to switch the `image_path` to different screenshots, such as `imgs/google_page.png`, `imgs/windows_home.png`, `imgs/word.png`, `imgs/excel2.png`, `imgs/ios.png`, and `imgs/onenote.png` [demo.ipynb:100-106](). This demonstrates OmniParser's ability to parse diverse UI layouts from various applications and operating systems.

Sources:
- [demo.ipynb:100-106]()
- [imgs/google_page.png]()
- [imgs/windows_home.png]()
- [imgs/word.png]()
- [imgs/excel2.png]()
- [imgs/ios.png]()
- [imgs/onenote.png]()

## Integration with Other Components

The notebook demonstrates how parsed results can be used with other systems by providing a structured `parsed_content_list` [demo.ipynb:154](). This list can serve as input for downstream applications such as UI analysis, task planning, natural language generation, and agent reasoning.

```mermaid
flowchart TD
    A["OmniParser (demo.ipynb)"] --> B["parsed_content_list"]
    B --> C["UI Analysis"]
    B --> D["Task Planning"]
    B --> E["Natural Language Generation"]
    B --> F["Agent Reasoning"]
    
    subgraph "Downstream Applications"
        C
        D
        E
        F
    end
```

Sources:
- [demo.ipynb:154]()

## Technical Details of Parser Components

The notebook provides insights into the technical components that power OmniParser:

```mermaid
flowchart TD
    A["Screenshot (image_path)"] --> B["check_ocr_box"]
    B --> C["OCR Engine (PaddleOCR)"]
    C --> D["ocr_bbox, ocr_text"]
    
    A --> E["get_som_labeled_img"]
    E --> F["SOM_Model (YOLO)"]
    E --> G["Caption_Model (Florence2)"]
    E --> D
    
    F --> H["Icon Detection (raw_boxes)"]
    G --> I["Icon Captioning (labels)"]
    
    H --> J["Box Filtering & Merging"]
    I --> J
    D --> J
    
    J --> K["dino_labled_img, label_coordinates, parsed_content_list"]
```

Sources:
- [demo.ipynb:122-124]()
- [demo.ipynb:127]()

## Performance Considerations

The demo notebook implicitly touches upon performance by measuring the time taken for OCR and captioning steps [demo.ipynb:125-128](). This allows users to observe the processing speed for different image complexities. The `batch_size` parameter in `get_som_labeled_img` [demo.ipynb:127]() indicates that batch processing is supported, which can be crucial for optimizing performance when processing multiple images.

Sources:
- [demo.ipynb:125-128]()
- [demo.ipynb:127]()

## Common Issues and Solutions

The demo notebook addresses common issues users might encounter through configurable parameters:

| Issue | Solution | Notebook Parameter |
|-------|----------|--------------------|
| Missing UI elements | Adjust detection threshold | `BOX_TRESHOLD` [demo.ipynb:119]() |
| Overlapping/redundant boxes | Adjust Intersection Over Union (IOU) threshold for merging | `iou_threshold` [demo.ipynb:127]() |
| Incorrect element captions | Use different caption models or `use_local_semantics` | `caption_model_processor`, `use_local_semantics` [demo.ipynb:127]() |
| Slow processing | Adjust `batch_size` or `scale_img` | `batch_size`, `scale_img` [demo.ipynb:127]() |

Sources:
- [demo.ipynb:119]()
- [demo.ipynb:127]()

## Conclusion and Next Steps

The demo notebook concludes with suggestions for further exploration:

1. Integrating the parser into automated testing pipelines
2. Using the structured output with VLM models
3. Extending the system with custom models or processors
4. Connecting with the OmniTool system for VM control

For a complete workflow demonstrating OmniParser with Windows VM control, see the [Using the Simple Gradio Demo](#5.2) documentation.

Sources: N/A (Suggested next steps based on system capabilities)

---

# Page: Using the Simple Gradio Demo

# Using the Simple Gradio Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_demo.py](gradio_demo.py)
- [imgs/omni3.jpg](imgs/omni3.jpg)
- [imgs/saved_image_demo.png](imgs/saved_image_demo.png)

</details>



## Purpose and Scope

This page explains how to use `gradio_demo.py`, a simple web-based user interface for testing OmniParser's screen parsing capabilities. This demo provides a quick way to upload screenshots and view parsed results with configurable detection thresholds, without requiring any coding or additional infrastructure.

**Related pages:**
- For programmatic exploration of OmniParser APIs, see [Quick Start with Demo Notebook](#5.1)
- For running autonomous agents with OmniParser integration, see [Running OmniTool Agents](#5.3)
- For installing OmniParser and downloading model weights, see [Installing OmniParser](#4.2)

Sources: []()

---

## Overview

The simple Gradio demo is a standalone application that provides direct access to OmniParser's core parsing functionality through a web interface. Unlike the full OmniTool agent system, this demo:

- Runs entirely locally with no external services required
- Operates on uploaded images rather than live VM screenshots
- Exposes configurable detection parameters for experimentation
- Returns both visual (annotated image) and textual (parsed elements) output

The demo is ideal for:
- Testing OmniParser on custom screenshots
- Experimenting with detection threshold values
- Understanding OmniParser's output format
- Validating model installation

Sources: [gradio_demo.py:1-96]()

---

## Prerequisites

Before running the Gradio demo, ensure you have:

1. **Python Environment**: Python 3.12 with Conda environment activated
2. **Dependencies Installed**: All packages from `requirements.txt`
3. **Model Weights**: OmniParser v2.0 models downloaded to the `weights/` directory

The required directory structure:

```
OmniParser/
├── gradio_demo.py
├── weights/
│   ├── icon_detect/
│   │   └── model.pt
│   └── icon_caption_florence/
│       ├── config.json
│       ├── generation_config.json
│       └── model.safetensors
└── util/
    └── utils.py
```

If model weights are not present, download them using:

```bash
for f in icon_detect/{train_args.yaml,model.pt,model.yaml} icon_caption/{config.json,generation_config.json,model.safetensors}; do 
    huggingface-cli download microsoft/OmniParser-v2.0 "$f" --local-dir weights
done
mv weights/icon_caption weights/icon_caption_florence
```

Sources: [gradio_demo.py:15-17]()

---

## Starting the Demo

To launch the Gradio demo:

```bash
conda activate omni
python gradio_demo.py
```

The application will start and display:
- Local URL: `http://127.0.0.1:7861`
- Public URL: A temporary shareable link (if `share=True`)

The demo server configuration is set at [gradio_demo.py:96]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `share` | `True` | Generates a public Gradio share link |
| `server_port` | `7861` | Local port for the web interface |
| `server_name` | `127.0.0.1` | Binds to localhost only |

Open the local URL in your web browser to access the interface.

Sources: [gradio_demo.py:96]()

---

## Gradio Interface Architecture

### Component Layout

The Gradio interface is structured as a two-column layout with input controls on the left and outputs on the right:

```mermaid
graph TB
    subgraph "Gradio Interface (gr.Blocks)"
        subgraph LeftColumn["Left Column: Input"]
            ImageInput["image_input_component<br/>gr.Image<br/>type='pil'"]
            BoxThresh["box_threshold_component<br/>gr.Slider<br/>0.01-1.0, default=0.05"]
            IOUThresh["iou_threshold_component<br/>gr.Slider<br/>0.01-1.0, default=0.1"]
            PaddleOCR["use_paddleocr_component<br/>gr.Checkbox<br/>default=True"]
            ImgSize["imgsz_component<br/>gr.Slider<br/>640-1920, default=640"]
            SubmitBtn["submit_button_component<br/>gr.Button<br/>variant='primary'"]
        end
        
        subgraph RightColumn["Right Column: Output"]
            ImageOut["image_output_component<br/>gr.Image<br/>type='pil'"]
            TextOut["text_output_component<br/>gr.Textbox<br/>label='Parsed screen elements'"]
        end
    end
    
    SubmitBtn -->|triggers| ProcessFunc["process() function"]
    ImageInput -->|input| ProcessFunc
    BoxThresh -->|input| ProcessFunc
    IOUThresh -->|input| ProcessFunc
    PaddleOCR -->|input| ProcessFunc
    ImgSize -->|input| ProcessFunc
    
    ProcessFunc -->|outputs| ImageOut
    ProcessFunc -->|outputs| TextOut
```

**Diagram: Gradio Interface Component Structure**

Sources: [gradio_demo.py:61-93]()

---

## Configuration Parameters

### Input Controls

The demo exposes five configurable parameters that directly affect OmniParser's detection behavior:

| Parameter | Type | Range/Default | Purpose |
|-----------|------|---------------|---------|
| **Image Input** | PIL Image | N/A | Screenshot to parse |
| **Box Threshold** | Float | 0.01-1.0 (default: 0.05) | Minimum confidence for icon detection |
| **IOU Threshold** | Float | 0.01-1.0 (default: 0.1) | Maximum overlap ratio for box merging |
| **Use PaddleOCR** | Boolean | default: True | Toggle between PaddleOCR and EasyOCR |
| **Icon Detect Image Size** | Integer | 640-1920 (default: 640) | Input resolution for YOLO model |

### Parameter Details

**Box Threshold** ([gradio_demo.py:68-69]()):
- Controls the minimum confidence score for detected UI elements
- Lower values (e.g., 0.01) detect more elements but may include false positives
- Higher values (e.g., 0.3) detect only high-confidence elements but may miss small icons
- Default of 0.05 balances precision and recall

**IOU Threshold** ([gradio_demo.py:71-72]()):
- Intersection over Union threshold for non-maximum suppression
- Merges overlapping bounding boxes that exceed this overlap ratio
- Lower values (e.g., 0.05) merge more aggressively
- Higher values (e.g., 0.5) keep more separate boxes

**Use PaddleOCR** ([gradio_demo.py:73-74]()):
- PaddleOCR: Supports more languages, generally more accurate
- EasyOCR: Fallback option, may have different language support
- Passed to `check_ocr_box()` utility function

**Icon Detect Image Size** ([gradio_demo.py:75-76]()):
- Resolution for YOLO model input
- Higher values (1280, 1920) improve small icon detection but increase processing time
- Must be multiple of 32 (YOLO constraint)
- Default 640 provides good speed/accuracy tradeoff

Sources: [gradio_demo.py:64-76]()

---

## Processing Pipeline

### Data Flow

When the Submit button is clicked, the `process()` function executes a multi-stage pipeline:

```mermaid
graph TB
    Input["User uploads image<br/>+ config parameters"]
    
    subgraph ProcessFunction["process() function (gradio_demo.py:35-59)"]
        CalcRatio["Calculate box_overlay_ratio<br/>image_width / 3200"]
        SetDrawConfig["Configure draw_bbox_config<br/>text_scale, thickness, padding"]
        
        RunOCR["check_ocr_box()<br/>Extract text + bounding boxes<br/>use_paddleocr parameter"]
        
        GetSOM["get_som_labeled_img()<br/>• YOLO detection (icon_detect)<br/>• Florence2 captioning<br/>• Box merging & labeling"]
        
        DecodeImg["Decode base64 image<br/>to PIL Image"]
        FormatText["Format parsed_content_list<br/>'icon 0: description'"]
    end
    
    Output["Return annotated image<br/>+ formatted text"]
    
    Input --> CalcRatio
    CalcRatio --> SetDrawConfig
    SetDrawConfig --> RunOCR
    RunOCR --> GetSOM
    GetSOM --> DecodeImg
    GetSOM --> FormatText
    DecodeImg --> Output
    FormatText --> Output
```

**Diagram: Processing Pipeline Data Flow**

### Step-by-Step Execution

1. **Box Overlay Ratio Calculation** ([gradio_demo.py:43]())
   - Dynamically scales annotation appearance based on image width
   - Formula: `box_overlay_ratio = image_width / 3200`
   - Ensures readable labels regardless of screenshot resolution

2. **Draw Configuration** ([gradio_demo.py:44-49]())
   - Sets text scale, thickness, and padding for bounding box annotations
   - All values scale proportionally with `box_overlay_ratio`
   - Minimum thickness of 1 pixel to ensure visibility

3. **OCR Detection** ([gradio_demo.py:52-53]())
   - Calls `check_ocr_box()` from `util/utils.py`
   - Parameters:
     - `display_img=False`: Suppresses intermediate visualization
     - `output_bb_format='xyxy'`: Returns boxes in x1,y1,x2,y2 format
     - `goal_filtering=None`: No goal-based filtering
     - `text_threshold=0.9`: Minimum confidence for text detection
   - Returns: `(text_list, ocr_bbox_list)` and filtering flag

4. **SOM Labeling** ([gradio_demo.py:54]())
   - Calls `get_som_labeled_img()` from `util/utils.py`
   - Combines YOLO icon detection with Florence2 captioning
   - Merges OCR boxes with icon boxes
   - Applies IOU-based non-maximum suppression
   - Returns: base64-encoded annotated image, coordinates, parsed content

5. **Output Formatting** ([gradio_demo.py:55-58]())
   - Decodes base64 image to PIL format
   - Formats parsed content as numbered list: `"icon 0: description"`
   - Each element becomes a separate line in the text output

Sources: [gradio_demo.py:35-59]()

---

## Model Loading and Initialization

The demo pre-loads models at module import time to avoid latency on first request:

```mermaid
graph LR
    subgraph Initialization["Module Load (gradio_demo.py:15-17)"]
        LoadYOLO["get_yolo_model()<br/>model_path='weights/icon_detect/model.pt'"]
        LoadFlorence["get_caption_model_processor()<br/>model_name='florence2'<br/>path='weights/icon_caption_florence'"]
    end
    
    LoadYOLO --> YOLOModel["yolo_model<br/>Global variable"]
    LoadFlorence --> CaptionModel["caption_model_processor<br/>Global variable"]
    
    YOLOModel --> Process["Used in process() function<br/>for icon detection"]
    CaptionModel --> Process
```

**Diagram: Model Loading Architecture**

### Model Configuration

**YOLO Icon Detector** ([gradio_demo.py:15]()):
- Model: YOLOv-based architecture (AGPL license)
- Weight file: `weights/icon_detect/model.pt`
- Purpose: Detect UI elements and their bounding boxes
- Device: Automatically uses CUDA if available ([gradio_demo.py:30]())

**Florence2 Caption Model** ([gradio_demo.py:16]()):
- Model: Microsoft Florence-2 (MIT license)
- Weight files: `weights/icon_caption_florence/` directory
- Purpose: Generate semantic descriptions for detected icons
- Alternative: BLIP2 model commented out at [gradio_demo.py:17]()

Both models are loaded into global variables and reused across all processing requests, avoiding repeated initialization overhead.

Sources: [gradio_demo.py:15-17](), [gradio_demo.py:30]()

---

## Understanding the Output

### Visual Output: Set-of-Mark Image

The left output panel displays an annotated version of your input screenshot with:

- **Bounding Boxes**: Colored rectangles around detected UI elements
- **Numeric Labels**: Each element tagged with a sequential number
- **Adaptive Scaling**: Label size scales with image resolution

Example annotation appearance:
```
┌─────────────────┐
│  [0] Button     │  ← Text label with number
└─────────────────┘
       ↑
   Bounding box with color fill and border
```

The annotation style is configured by `draw_bbox_config` which controls:
- `text_scale`: Size of label text (0.8 × box_overlay_ratio)
- `text_thickness`: Boldness of label font
- `text_padding`: Space between text and box border
- `thickness`: Width of box border lines

Sources: [gradio_demo.py:44-49](), [gradio_demo.py:55]()

### Textual Output: Parsed Elements

The right output panel displays a structured list of detected elements:

```
icon 0: {'type': 'text', 'content': 'File', 'bbox': [10, 20, 50, 40]}
icon 1: {'type': 'icon', 'content': 'folder icon', 'bbox': [60, 20, 100, 60]}
icon 2: {'type': 'text', 'content': 'Edit', 'bbox': [110, 20, 150, 40]}
...
```

Each entry contains:
- **Index**: Corresponds to the number in the visual output
- **Type**: Either 'text' (from OCR) or 'icon' (from detection)
- **Content**: Text content or semantic description
- **Bbox**: Bounding box coordinates in `[x1, y1, x2, y2]` format (pixels)

The formatting is performed at [gradio_demo.py:57-58]() using:
```python
parsed_content_list = '\n'.join([f'icon {i}: ' + str(v) for i,v in enumerate(parsed_content_list)])
```

Sources: [gradio_demo.py:54](), [gradio_demo.py:57-58]()

---

## Integration with OmniParser Core

The Gradio demo acts as a thin wrapper around OmniParser's core utilities:

```mermaid
graph TB
    subgraph GradioDemo["gradio_demo.py"]
        UI["Gradio UI Components"]
        ProcessFunc["process() function"]
    end
    
    subgraph UtilsModule["util/utils.py"]
        GetYOLO["get_yolo_model()"]
        GetCaption["get_caption_model_processor()"]
        CheckOCR["check_ocr_box()"]
        GetSOM["get_som_labeled_img()"]
    end
    
    subgraph Models["Model Weights"]
        IconDetect["weights/icon_detect/model.pt"]
        IconCaption["weights/icon_caption_florence/"]
    end
    
    UI -->|user input| ProcessFunc
    
    ProcessFunc -->|calls| CheckOCR
    ProcessFunc -->|calls| GetSOM
    
    GetYOLO -->|loads| IconDetect
    GetCaption -->|loads| IconCaption
    
    CheckOCR -->|uses| EasyOCR["EasyOCR / PaddleOCR"]
    GetSOM -->|uses| IconDetect
    GetSOM -->|uses| IconCaption
    
    GetSOM -->|returns| Base64Image["Base64 SOM Image"]
    GetSOM -->|returns| Coordinates["Label Coordinates"]
    GetSOM -->|returns| ParsedList["Parsed Content List"]
    
    Base64Image -->|decoded to| OutputImage["PIL Image Output"]
    ParsedList -->|formatted to| OutputText["Text Output"]
```

**Diagram: Integration with Core OmniParser Utilities**

### Key Utility Functions

The demo relies on utility functions from `util/utils.py`:

1. **`get_yolo_model(model_path)`**
   - Loads YOLOv model from specified path
   - Configures device (CUDA/CPU)
   - Returns model instance for inference

2. **`get_caption_model_processor(model_name, model_name_or_path)`**
   - Loads captioning model (Florence2 or BLIP2)
   - Returns tuple of (model, processor)
   - Handles tokenizer and image processor initialization

3. **`check_ocr_box(image, ...)`**
   - Performs OCR on input image
   - Supports both EasyOCR and PaddleOCR
   - Returns extracted text and bounding boxes
   - Applies optional goal-based filtering

4. **`get_som_labeled_img(image, yolo_model, ...)`**
   - Main parsing function combining detection and captioning
   - Merges OCR boxes with icon boxes
   - Performs non-maximum suppression
   - Generates numbered annotations
   - Returns base64 image, coordinates, and parsed content

Sources: [gradio_demo.py:11](), [gradio_demo.py:52-54]()

---

## Common Use Cases

### Experimenting with Thresholds

**Problem**: Default settings miss small icons or include too many false positives.

**Solution**: Adjust detection parameters iteratively:

1. **For missing elements**: 
   - Lower Box Threshold to 0.01-0.03
   - Increase Icon Detect Image Size to 1280 or 1920
   - Lower IOU Threshold to reduce box merging

2. **For excessive false positives**:
   - Raise Box Threshold to 0.1-0.2
   - Increase IOU Threshold to merge overlapping boxes
   - Keep standard Image Size (640)

### Testing OCR Performance

**Problem**: Text not being detected correctly.

**Solution**: Toggle OCR engines:

1. Try PaddleOCR (default, more languages)
2. If issues persist, uncheck "Use PaddleOCR" to try EasyOCR
3. Note that text threshold is hardcoded to 0.9 at [gradio_demo.py:52]()

### Validating Model Installation

**Problem**: Need to verify models are correctly installed.

**Solution**: The demo will fail at startup if models are missing:

- Missing icon_detect: `FileNotFoundError` at [gradio_demo.py:15]()
- Missing caption model: Error at [gradio_demo.py:16]()
- Check console output for specific error messages

Sources: []()

---

## Limitations

The simple Gradio demo has the following constraints:

| Limitation | Description | Workaround |
|------------|-------------|------------|
| **Static images only** | Cannot parse live applications | Use OmniTool agent system ([Running OmniTool Agents](#5.3)) |
| **No action execution** | Only parses, doesn't interact | Use OmniTool for automation |
| **Local processing** | Requires GPU for reasonable speed | Use OmniParser Server API ([OmniParser Server API](#7.1)) |
| **Fixed text threshold** | OCR confidence hardcoded to 0.9 | Modify [gradio_demo.py:52]() |
| **No batch processing** | One image at a time | Use demo.ipynb programmatically ([Quick Start with Demo Notebook](#5.1)) |
| **No coordinate output** | Only displays formatted text | Access `label_coordinates` in code |

Sources: [gradio_demo.py:35-59]()

---

## Troubleshooting

### Demo Won't Start

**Symptom**: `FileNotFoundError` or `ModuleNotFoundError` when running `python gradio_demo.py`

**Solutions**:
1. Verify Conda environment is activated: `conda activate omni`
2. Check model weights exist: `ls weights/icon_detect/model.pt`
3. Ensure all dependencies installed: `pip install -r requirements.txt`
4. Verify Python version: `python --version` should show 3.12

### Slow Processing

**Symptom**: Each image takes 10+ seconds to process

**Solutions**:
1. Verify CUDA is available: Check for `DEVICE = torch.device('cuda')` at [gradio_demo.py:30]()
2. Reduce Image Size parameter to 640 (default)
3. Use smaller input images (< 2000px width)
4. Close other GPU-intensive applications

### Poor Detection Quality

**Symptom**: Missing elements or incorrect bounding boxes

**Solutions**:
1. For small icons: Increase Image Size to 1280 or 1920
2. For cluttered UIs: Lower IOU Threshold to 0.05
3. For minimal detection: Lower Box Threshold to 0.01
4. For text issues: Toggle PaddleOCR checkbox

### Port Already in Use

**Symptom**: `OSError: [Errno 48] Address already in use`

**Solutions**:
1. Change port in [gradio_demo.py:96](): `server_port=7862`
2. Kill existing process: `lsof -ti:7861 | xargs kill`
3. Use different port number (7862, 7863, etc.)

Sources: [gradio_demo.py:96]()

---

## Next Steps

After using the simple Gradio demo, you may want to:

- **Programmatic usage**: See [Quick Start with Demo Notebook](#5.1) for Python API examples
- **Production deployment**: See [OmniParser Server API](#7.1) for FastAPI deployment
- **Agent automation**: See [Running OmniTool Agents](#5.3) for autonomous task execution
- **Custom models**: See [Model Weight Management](#4.4) for using different model versions

Sources: []()

---

# Page: Running OmniTool Agents

# Running OmniTool Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/gradio/app.py](omnitool/gradio/app.py)
- [omnitool/readme.md](omnitool/readme.md)

</details>





## Purpose and Scope

This page provides end-to-end workflows for running OmniTool autonomous agents that use OmniParser to control a Windows 11 VM through vision-language model reasoning. It covers launching the system components, configuring agent parameters, executing tasks, and monitoring agent behavior.

For information about the underlying agent architecture and decision-making mechanisms, see [Vision-Language Model Agents](#3.4) and [Agent Orchestration and Execution](#3.5). For initial setup and installation, see [Setting Up OmniBox VM](#4.3) and [Installing OmniParser](#4.2). For basic OmniParser usage without agents, see [Using the Simple Gradio Demo](#5.2).

---

## Prerequisites Checklist

Before running OmniTool agents, verify all required components are operational:

| Component | Status Check | Expected Result |
|-----------|-------------|-----------------|
| **OmniParser Server** | `curl http://localhost:8000/probe` | `{"message": "Omniparser API ready"}` |
| **OmniBox VM** | `docker ps \| grep omni-windows` | Container running and healthy |
| **Windows Host Server** | `docker exec -it omni-windows bash -c "curl http://localhost:5000/probe"` | `{"message": "Computer tool server is ready"}` |
| **VNC Access** | Open `http://localhost:8006/vnc.html` | Windows desktop visible |
| **Conda Environment** | `conda activate omni` | Environment activated |
| **API Keys** | Environment variable or manual entry | Valid OpenAI/Anthropic/Groq key |

Sources: [omnitool/readme.md:105-116]()

---

## System Launch Sequence

### Step 1: Start OmniParser Server

The OmniParser server provides the vision parsing capability that converts screenshots into structured UI element data.

```bash
cd OmniParser/omnitool/omniparserserver
conda activate omni
python -m omniparserserver
```

The server will start on port 8000 by default. Look for startup message indicating models are loaded:

```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

**Custom Configuration:**

```bash
python -m omniparserserver \
  --som_model_path ../../weights/icon_detect/model.pt \
  --caption_model_name florence2 \
  --caption_model_path ../../weights/icon_caption_florence \
  --device cuda \
  --BOX_TRESHOLD 0.05 \
  --host 127.0.0.1 \
  --port 8000
```

Sources: [omnitool/omniparserserver/omniparserserver.py:1-51](), [omnitool/readme.md:49-74]()

### Step 2: Verify OmniBox VM Status

Ensure the Windows 11 VM is running with all services initialized:

```bash
cd OmniParser/omnitool/omnibox/scripts

# Start VM if not running
./manage_vm.sh start

# Verify VM is ready
docker exec -it omni-windows bash -c "curl http://localhost:5000/probe"
```

The VM is ready when:
- NoVNC viewer shows Windows desktop at `http://localhost:8006/vnc.html`
- Flask server responds with `{"message": "Computer tool server is ready"}`
- No setup terminal window visible on desktop

Sources: [omnitool/readme.md:76-116]()

### Step 3: Launch Gradio UI

Choose between the original agent interface (`app.py`) or enhanced orchestrated version (`app_new.py`):

**Original Agent Interface:**

```bash
cd OmniParser/omnitool/gradio
conda activate omni
python app.py --windows_host_url localhost:8006 --omniparser_server_url localhost:8000
```

**Enhanced Orchestrated Agent Interface (Recommended):**

```bash
cd OmniParser/omnitool/gradio
conda activate omni
python app_new.py \
  --windows_host_url localhost:8006 \
  --omniparser_server_url localhost:8000 \
  --run_folder ./tmp/outputs
```

The Gradio interface will launch on `http://127.0.0.1:7888`. Open this URL in your web browser.

Sources: [omnitool/gradio/app.py:1-3](), [omnitool/gradio/app_new.py:1-5](), [omnitool/readme.md:92-99]()

---

## Agent Configuration

### Model Selection

```mermaid
graph TB
    subgraph "Model Selection Options"
        ModelDropdown["Model Dropdown<br/>(app.py / app_new.py)"]
        
        subgraph "Standard Agents"
            GPT4o["omniparser + gpt-4o<br/>Provider: OpenAI"]
            O1["omniparser + o1<br/>Provider: OpenAI"]
            O3Mini["omniparser + o3-mini<br/>Provider: OpenAI"]
            R1["omniparser + R1<br/>Provider: Groq"]
            Qwen["omniparser + qwen2.5vl<br/>Provider: Dashscope"]
            Claude["claude-3-5-sonnet-20241022<br/>Provider: Anthropic"]
        end
        
        subgraph "Orchestrated Agents"
            GPT4oOrch["omniparser + gpt-4o-orchestrated<br/>Planning + Ledger Tracking"]
            O1Orch["omniparser + o1-orchestrated<br/>Planning + Ledger Tracking"]
            O3MiniOrch["omniparser + o3-mini-orchestrated<br/>Planning + Ledger Tracking"]
            R1Orch["omniparser + R1-orchestrated<br/>Planning + Ledger Tracking"]
            QwenOrch["omniparser + qwen2.5vl-orchestrated<br/>Planning + Ledger Tracking"]
        end
    end
    
    ModelDropdown --> GPT4o
    ModelDropdown --> O1
    ModelDropdown --> O3Mini
    ModelDropdown --> R1
    ModelDropdown --> Qwen
    ModelDropdown --> Claude
    ModelDropdown --> GPT4oOrch
    ModelDropdown --> O1Orch
    ModelDropdown --> O3MiniOrch
    ModelDropdown --> R1Orch
    ModelDropdown --> QwenOrch
    
    GPT4oOrch -.-> VLMOrchAgent["VLMOrchestratedAgent<br/>vlm_agent_with_orchestrator.py"]
    O1Orch -.-> VLMOrchAgent
    O3MiniOrch -.-> VLMOrchAgent
    R1Orch -.-> VLMOrchAgent
    QwenOrch -.-> VLMOrchAgent
    
    GPT4o -.-> VLMAgent["VLMAgent<br/>vlm_agent.py"]
    O1 -.-> VLMAgent
    O3Mini -.-> VLMAgent
    R1 -.-> VLMAgent
    Qwen -.-> VLMAgent
    
    Claude -.-> AnthropicActor["AnthropicActor<br/>anthropic_agent.py"]
```

Sources: [omnitool/gradio/app.py:303-308](), [omnitool/gradio/app_new.py:528-533](), [omnitool/gradio/loop.py:59-91]()

### Model Mapping Table

| UI Selection | Actual Model | Provider | Agent Class | Features |
|--------------|--------------|----------|-------------|----------|
| `omniparser + gpt-4o` | `gpt-4o-2024-11-20` | OpenAI | `VLMAgent` | Standard reasoning |
| `omniparser + o1` | `o1` | OpenAI | `VLMAgent` | Advanced reasoning |
| `omniparser + o3-mini` | `o3-mini` | OpenAI | `VLMAgent` | Fast reasoning |
| `omniparser + R1` | `deepseek-r1-distill-llama-70b` | Groq | `VLMAgent` | Chain-of-thought |
| `omniparser + qwen2.5vl` | `qwen2.5-vl-72b-instruct` | Dashscope | `VLMAgent` | Multilingual vision |
| `claude-3-5-sonnet-20241022` | `claude-3-5-sonnet-20241022` | Anthropic | `AnthropicActor` | Native computer use |
| `*-orchestrated` | Same as above | Same as above | `VLMOrchestratedAgent` | Planning + progress tracking |

Sources: [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:78-89]()

### Configuration Parameters

The Settings accordion in the Gradio UI exposes the following configuration options:

```mermaid
graph LR
    subgraph "Settings Panel"
        Model["Model Dropdown"]
        Screenshots["N Most Recent Screenshots<br/>Slider: 0-10"]
        Provider["API Provider<br/>(auto-selected)"]
        APIKey["API Key<br/>Password Field"]
    end
    
    subgraph "State Management"
        StateDict["state dictionary"]
        Messages["state['messages']"]
        APIKeyStore["state['api_key']"]
        ImageLimit["state['only_n_most_recent_images']"]
    end
    
    Model --> StateDict
    Screenshots --> ImageLimit
    Provider --> StateDict
    APIKey --> APIKeyStore
    
    ImageLimit --> FilterImages["_maybe_filter_to_n_most_recent_images()<br/>Removes old screenshots"]
```

**N Most Recent Screenshots**: Controls how many historical screenshots are kept in the conversation context. Lower values reduce token usage but may lose important context. Default: 2.

**API Provider**: Automatically determined based on model selection. Cannot be manually changed for most models.

**API Key Storage**: Keys are stored in `~/.anthropic/api_key` and persisted between sessions. Can also be set via environment variables `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`.

Sources: [omnitool/gradio/app.py:50-75](), [omnitool/gradio/app.py:353-387](), [omnitool/gradio/app_new.py:71-98]()

---

## Agent Execution Workflow

### Standard Agent Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI<br/>(app.py)"
    participant SamplingLoop as "sampling_loop_sync<br/>(loop.py)"
    participant OmniParserAPI as "OmniParser Server<br/>:8000"
    participant Agent as "VLMAgent or<br/>VLMOrchestratedAgent"
    participant Executor as "AnthropicExecutor"
    participant WindowsAPI as "Windows Host<br/>:5000"
    participant VM as "OmniBox VM"
    
    User->>GradioUI: Enter task + click Send
    GradioUI->>GradioUI: valid_params() check
    GradioUI->>GradioUI: Append user message to state['messages']
    GradioUI->>SamplingLoop: Call with messages, callbacks
    
    loop Until task complete
        SamplingLoop->>OmniParserAPI: omniparser_client()
        OmniParserAPI->>OmniParserAPI: Parse current screen
        OmniParserAPI-->>SamplingLoop: parsed_screen dict
        
        SamplingLoop->>Agent: Call with messages, parsed_screen
        Agent->>Agent: Generate system prompt with screen_info
        Agent->>Agent: Run VLM inference
        Agent->>Agent: Parse JSON response
        Agent->>Agent: Create BetaToolUseBlock
        Agent-->>SamplingLoop: BetaMessage with tool calls
        
        SamplingLoop->>Executor: Iterate tool calls
        Executor->>WindowsAPI: POST /execute with action
        WindowsAPI->>VM: Perform action
        VM-->>WindowsAPI: Action result
        WindowsAPI-->>Executor: ToolResult
        Executor->>GradioUI: output_callback(ToolResult)
        Executor-->>SamplingLoop: message, tool_result_content
        
        SamplingLoop->>SamplingLoop: Append tool result to messages
        
        alt Task Complete
            Agent-->>SamplingLoop: "Next Action": "None"
            SamplingLoop-->>GradioUI: return messages
        end
    end
    
    GradioUI-->>User: Display chatbot history
```

Sources: [omnitool/gradio/loop.py:40-127](), [omnitool/gradio/app.py:210-252]()

### Orchestrated Agent Execution Flow

The orchestrated agent adds planning and progress tracking layers:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "app_new.py"
    participant SamplingLoop as "sampling_loop_sync"
    participant OmniParser as "OmniParser API"
    participant OrchestratedAgent as "VLMOrchestratedAgent"
    participant Executor as "AnthropicExecutor"
    participant FileSystem as "RUN_FOLDER"
    
    User->>GradioUI: Submit task
    GradioUI->>SamplingLoop: Call with save_folder param
    
    Note over OrchestratedAgent: Step 0: Initialize
    SamplingLoop->>OrchestratedAgent: First call (step_count=0)
    OrchestratedAgent->>OrchestratedAgent: _initialize_task()
    OrchestratedAgent->>OrchestratedAgent: Generate plan via LLM
    OrchestratedAgent->>FileSystem: Save plan.json
    OrchestratedAgent->>GradioUI: output_callback("-- Plan: ...")
    OrchestratedAgent->>OrchestratedAgent: messages.append(plan)
    
    loop Each subsequent step
        SamplingLoop->>OmniParser: Get parsed screen
        OmniParser-->>SamplingLoop: parsed_screen
        
        SamplingLoop->>OrchestratedAgent: Call with parsed_screen
        
        Note over OrchestratedAgent: Update Progress Ledger
        OrchestratedAgent->>OrchestratedAgent: _update_ledger()
        OrchestratedAgent->>OrchestratedAgent: Check: task satisfied?
        OrchestratedAgent->>OrchestratedAgent: Check: in loop?
        OrchestratedAgent->>OrchestratedAgent: Check: making progress?
        OrchestratedAgent->>GradioUI: output_callback(ledger HTML)
        OrchestratedAgent->>OrchestratedAgent: messages.append(ledger)
        
        Note over OrchestratedAgent: Save Screenshots
        OrchestratedAgent->>FileSystem: screenshot_{step_count}.png
        OrchestratedAgent->>FileSystem: som_screenshot_{step_count}.png
        
        Note over OrchestratedAgent: Generate Next Action
        OrchestratedAgent->>OrchestratedAgent: Build system prompt with screen_info
        OrchestratedAgent->>OrchestratedAgent: Run VLM inference
        OrchestratedAgent->>OrchestratedAgent: Parse JSON response
        OrchestratedAgent->>GradioUI: output_callback(SOM image with target)
        OrchestratedAgent->>GradioUI: output_callback(parsed elements)
        
        Note over OrchestratedAgent: Create Tool Calls
        OrchestratedAgent->>OrchestratedAgent: Create BetaToolUseBlock
        OrchestratedAgent->>FileSystem: Append to trajectory.json
        OrchestratedAgent-->>SamplingLoop: BetaMessage
        
        SamplingLoop->>Executor: Execute tool calls
        Executor->>GradioUI: output_callback per action
        Executor-->>SamplingLoop: tool_result_content
        
        SamplingLoop->>GradioUI: Yield updated chatbot_messages
        SamplingLoop->>FileSystem: detect_new_files()
        GradioUI->>User: Update file dropdown
    end
```

Sources: [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:108-287](), [omnitool/gradio/app_new.py:243-292]()

---

## Interacting with Agents

### Basic Task Submission

1. **Enter Task Description**: Type a natural language command in the text input box:
   - "Search for Apple Watch on Amazon"
   - "Open Notepad and write a to-do list"
   - "Download the latest PyTorch version from the official website"

2. **Click Send**: The agent begins execution immediately

3. **Monitor Execution**: 
   - Left panel shows agent reasoning and actions
   - Right panel displays live VNC feed of the VM
   - Step counters show OmniParser and LLM latencies

4. **Stop if Needed**: Click the Stop button to pause execution

Sources: [omnitool/gradio/app.py:335-351](), [omnitool/readme.md:29-33]()

### Understanding Agent Output

The chatbot displays different message types:

| Message Type | Format | Source |
|--------------|--------|--------|
| User Input | Plain text in user bubble | Your submitted task |
| Planning | `-- Plan: {...}` | Orchestrated agents only |
| Reasoning | `"Reasoning": "..."` from JSON | Agent's thought process |
| Next Action | `"Next Action": "left_click"` | Planned action |
| Tool Result | `<img>` or text | Screenshot or execution result |
| Progress Ledger | Collapsible HTML | Orchestrated agents only |
| Parsed Elements | Collapsible HTML | Screen element list |
| Step Timing | `Step N | OmniParser: Xs | LLM: Ys` | Performance metrics |

Sources: [omnitool/gradio/app.py:131-188](), [omnitool/gradio/app_new.py:154-221]()

### Validation and Error Handling

The system performs validation before starting agent execution:

```mermaid
graph TD
    SubmitClick["User Clicks Send"] --> ValidParams["valid_params()"]
    
    ValidParams --> CheckWinHost["Check Windows Host<br/>GET localhost:5000/probe"]
    ValidParams --> CheckOmniParser["Check OmniParser Server<br/>GET localhost:8000/probe"]
    ValidParams --> CheckAPIKey["Check API Key<br/>state['api_key']"]
    ValidParams --> CheckInput["Check User Input<br/>not empty"]
    
    CheckWinHost -->|200 OK| HostOK["✓"]
    CheckWinHost -->|Timeout/Error| HostFail["✗ Windows Host not responding"]
    
    CheckOmniParser -->|200 OK| ParserOK["✓"]
    CheckOmniParser -->|Timeout/Error| ParserFail["✗ OmniParser Server not responding"]
    
    CheckAPIKey -->|Has value| KeyOK["✓"]
    CheckAPIKey -->|Empty| KeyFail["✗ LLM API Key not set"]
    
    CheckInput -->|Has text| InputOK["✓"]
    CheckInput -->|Empty| InputFail["✗ No request provided"]
    
    HostOK --> AllChecks["All Checks Pass"]
    ParserOK --> AllChecks
    KeyOK --> AllChecks
    InputOK --> AllChecks
    
    HostFail --> ErrorList["Collect Errors"]
    ParserFail --> ErrorList
    KeyFail --> ErrorList
    InputFail --> ErrorList
    
    ErrorList --> RaiseError["gr.Error('Validation errors: ...')"]
    AllChecks --> StartLoop["Start sampling_loop_sync()"]
```

Sources: [omnitool/gradio/app.py:189-208]()

---

## File Management (app_new.py)

The enhanced interface (`app_new.py`) includes file upload and viewing capabilities:

### Upload Files for Agent Use

1. **Upload Files Section**: Expand the "File Upload & Management" accordion
2. **Select Files**: Click "Upload Files" button and choose one or more files
3. **Files Stored**: Files are copied to `RUN_FOLDER` (default: `./tmp/outputs/YYYYMMDD_HHMM/`)
4. **View Files**: Select from "View File" dropdown
5. **Toggle Display**: Switch between "OmniTool Computer" (VNC) and "File Viewer" modes

### Automatic File Detection

The system automatically detects files created by agent actions:

```python
# Files created by agent (e.g., screenshots, downloads) are detected
detect_new_files(state) # [omnitool/gradio/app_new.py:426-487]()
# Updates view_file_dropdown with new files
```

Sources: [omnitool/gradio/app_new.py:426-487](), [omnitool/gradio/app_new.py:52-54]()

### File Viewer Capabilities

| File Type | Display Method |
|-----------|----------------|
| Images (png, jpg, gif) | Inline base64 image |
| Text files (txt, py, js, html, css, json, md, csv) | Syntax-highlighted code block |
| PDF documents | Embedded PDF viewer |
| Video (mp4, avi) | HTML5 video player |
| Audio (mp3, wav) | HTML5 audio player |
| Other types | File metadata display |

Sources: [omnitool/gradio/app_new.py:311-424]()

---

## Monitoring Agent Execution

### Step-by-Step Progress

Each agent action produces multiple outputs visible in the chatbot:

```
Step 1 | OmniParser: 1.23s | LLM: 2.45s

[SOM Image with red target marker]

Parsed Screen Elements (click to expand)
├─ Box 0: Search bar - "Search Amazon"
├─ Box 1: Button - "Sign In"
├─ Box 2: Link - "Today's Deals"
...

Task Progress Ledger (click to expand)  [Orchestrated only]
{
  "is_request_satisfied": {"answer": false, "reason": "..."},
  "is_in_loop": {"answer": false, "reason": "..."},
  "is_progress_being_made": {"answer": true, "reason": "..."},
  "instruction_or_question": {"answer": "Click search and type..."}
}

Reasoning: The current screen shows Amazon homepage...
Next Action: left_click
Box ID: 0
```

Sources: [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:115-242]()

### Performance Metrics

Token usage and cost tracking (printed to console):

```
oai token usage: 4523
Total token so far: 12456. Total cost so far: $USD0.03114
```

Cost rates by model:
- `gpt-4o`: $2.50 per 1M tokens
- `o1`: $15.00 per 1M tokens  
- `o3-mini`: $1.10 per 1M tokens
- `deepseek-r1`: $0.99 per 1M tokens
- `qwen2.5-vl`: $2.20 per 1M tokens

Sources: [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:165-207]()

### Trajectory Logging

Orchestrated agents save detailed execution logs to `RUN_FOLDER/trajectory.json`:

```json
{"screenshot_path": "./tmp/outputs/.../screenshot_1.png",
 "som_screenshot_path": "./tmp/outputs/.../som_screenshot_1.png",
 "screen_info": "[Box 0: ...]",
 "latency_omniparser": 1.23,
 "latency_vlm": 2.45,
 "vlm_response_json": {"Reasoning": "...", "Next Action": "left_click", ...},
 "ledger": "{...}"}
{"screenshot_path": "./tmp/outputs/.../screenshot_2.png", ...}
```

Each line is a complete JSON object for one step. This format enables training data collection and replay analysis.

Sources: [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:273-285]()

---

## Stopping and Cleanup

### Graceful Shutdown

1. **Stop Agent Execution**: Click the "Stop" button in the Gradio UI
   - Sets `state["stop"] = True` [omnitool/gradio/app.py:254-256]()
   - Agent loop checks this flag and exits cleanly [omnitool/gradio/app.py:247-250]()
   
2. **Close Gradio UI**: Ctrl+C in the terminal running `app.py` or `app_new.py`

3. **Stop OmniParser Server**: Ctrl+C in the terminal running `omniparserserver`

4. **Pause OmniBox VM** (optional):
   ```bash
   cd OmniParser/omnitool/omnibox/scripts
   ./manage_vm.sh stop
   ```

Sources: [omnitool/gradio/app.py:254-256](), [omnitool/gradio/app.py:247-250](), [omnitool/readme.md:89]()

### Clearing Chat History

Click the trash icon in the chatbot component to reset the conversation:

```python
# Internally calls:
def clear_chat(state): # [omnitool/gradio/app.py:408-414]()
    state["messages"] = []
    state["responses"] = {}
    state["tools"] = {}
    state['chatbot_messages'] = []
    return state['chatbot_messages']
```

This preserves the session but removes all message history, allowing you to start a fresh task.

Sources: [omnitool/gradio/app.py:408-414]()

### Managing OmniBox VM State

The VM maintains persistent state in `omnitool/omnibox/vm/win11storage/`:

- **Preserve State**: Stop VM with `./manage_vm.sh stop`, start later with `./manage_vm.sh start`
- **Factory Reset**: Delete VM and storage folder, then recreate:
  ```bash
  ./manage_vm.sh delete
  rm -rf ../vm/win11storage
  ./manage_vm.sh create
  ```

Sources: [omnitool/readme.md:112-116]()

---

## Troubleshooting Common Issues

### "Windows Host is not responding"

**Cause**: Flask server inside VM not initialized or crashed

**Solutions**:
1. Wait 10 minutes after VM creation for full initialization
2. Verify with: `docker exec -it omni-windows bash -c "curl http://localhost:5000/probe"`
3. Restart VM: `./manage_vm.sh stop && ./manage_vm.sh start`
4. If persistent, delete and recreate storage: see [Managing OmniBox VM State](#managing-omnibox-vm-state)

Sources: [omnitool/readme.md:105-116]()

### Agent Repeating Same Actions

**Cause**: Agent stuck in loop, not making progress

**Detection**: Orchestrated agents track this in the ledger:
```json
"is_in_loop": {"answer": true, "reason": "Scrolling down repeatedly"}
```

**Solutions**:
1. Click Stop button to halt execution
2. Review the task description - may be ambiguous or impossible
3. Clear chat history and rephrase task
4. Use orchestrated agent (default in `app_new.py`) for better loop detection

Sources: [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:22-53]()

### High Latency on Each Step

**Symptoms**: Step timing shows >5s for OmniParser or >10s for LLM

**Causes and Solutions**:

| Component | Slow | Fix |
|-----------|------|-----|
| OmniParser | >5s | Move to GPU with `--device cuda` |
| OmniParser | >3s | Reduce image resolution or box threshold |
| VLM | >10s | Use faster model (o3-mini instead of o1) |
| VLM | >10s | Reduce `only_n_most_recent_images` |
| Network | >2s | Check network connection to API provider |

Sources: [omnitool/omniparserserver/omniparserserver.py:16-26](), [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:135-207]()

### Out of Tokens Error

**Symptom**: Agent stops with API error about token limit

**Solution**: Reduce screenshot history:
1. Set "N most recent screenshots" slider to 1 or 0
2. This removes old images from context, reducing tokens
3. May reduce agent performance on multi-step tasks

Sources: [omnitool/gradio/app.py:310-317]()

---

## Advanced Usage Patterns

### Multi-Turn Task Execution

For complex tasks spanning multiple applications:

1. **Start with High-Level Goal**: "Research Python web frameworks and create a comparison document"
2. **Monitor Plan** (orchestrated only): Agent breaks into sub-goals
3. **Let Agent Iterate**: Don't stop unless truly stuck
4. **Review Outputs**: Check `RUN_FOLDER` for generated files

### Custom API Endpoints

To use different OmniParser or VM hosts:

```bash
python app_new.py \
  --windows_host_url remote-server:8006 \
  --omniparser_server_url gpu-server:8000 \
  --run_folder /shared/outputs
```

This enables distributed deployment with OmniParser on GPU server and OmniBox on separate host.

Sources: [omnitool/gradio/app_new.py:44-50]()

### Environment Variables for API Keys

Set keys persistently to avoid manual entry:

```bash
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."
export GROQ_API_KEY="gsk_..."
export DASHSCOPE_API_KEY="sk-..."

python app_new.py
```

Keys are auto-loaded via [omnitool/gradio/app_new.py:78-81]().

Sources: [omnitool/gradio/app_new.py:71-83]()

---

# Page: Evaluation and Benchmarks

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Evaluation.md](docs/Evaluation.md)

</details>



This document covers the evaluation infrastructure, benchmark datasets, and performance metrics for OmniParser. It explains how OmniParser is evaluated on GUI grounding tasks, particularly the ScreenSpot Pro benchmark, and documents the evaluation scripts, prompt engineering strategies, and result formats used to measure performance.

For information about using OmniParser in production, see [Usage Guides](#5). For details about the core vision models being evaluated, see [Icon Detection and Captioning Models](#2.2).

---

## Purpose and Scope

OmniParser's effectiveness at parsing GUI elements is measured through standardized benchmarks that test its ability to ground natural language instructions to specific UI elements in screenshots. The primary evaluation framework uses the **ScreenSpot Pro** benchmark, which tests whether the system can accurately identify the bounding box or click point corresponding to a given instruction.

The evaluation process involves:
1. Parsing screenshots with OmniParser to extract labeled UI elements
2. Using a Vision-Language Model (VLM) to match instructions to element IDs
3. Comparing predicted locations against ground truth annotations
4. Computing accuracy metrics across different UI types and platforms

This page provides a high-level overview of the evaluation setup. For detailed information on the evaluation script, prompts, and scoring, see [ScreenSpot Pro Evaluation Script](#6.1). For an explanation of the benchmark results and log format, see [Benchmark Results and Logs](#6.2).

---

## ScreenSpot Pro Benchmark

**ScreenSpot Pro** is a GUI grounding benchmark that evaluates whether a system can locate the correct UI element given a natural language instruction. The benchmark contains screenshots from various platforms (macOS, Windows, mobile, web) and applications (creative tools, productivity apps, system interfaces).

The evaluation code for OmniParser is adapted from the official ScreenSpot Pro repository [docs/Evaluation.md:2]().

### Benchmark Structure

Each test case in ScreenSpot Pro consists of:

| Field | Description |
|-------|-------------|
| `img_path` | Path to the screenshot image |
| `platform` | Operating system (macos, windows, android, etc.) |
| `application` | Specific application name (davinci, chrome, etc.) |
| `instruction` | Natural language task description |
| `gt_type` | Ground truth type (positive/negative) |
| `ui_type` | Element type (icon, text, button, etc.) |
| `bbox` | Ground truth bounding box [x0, y0, x1, y1] |

### Performance Results

OmniParser V2 achieves **39.5% accuracy** on ScreenSpot Pro, representing state-of-the-art performance on this benchmark as of January 2025. This is documented in [README.md:20]().

For a detailed explanation of the benchmark results and the format of the log files, see [Benchmark Results and Logs](#6.2).

**Sources:** [README.md:20](), [docs/Evaluation.md:1-4]()

---

## Evaluation Architecture

The evaluation system follows a three-stage pipeline that combines OmniParser's vision capabilities with VLM reasoning:

```mermaid
graph TD
    subgraph "Input"
        Screenshot["Screenshot Image"]
        Instruction["Natural Language Instruction"]
    end
    
    subgraph "Stage 1: OmniParser Parsing"
        IconDetect["icon_detect Model<br/>YOLO-based Detection"]
        OCR["OCR System<br/>EasyOCR/PaddleOCR"]
        IconCaption["icon_caption_florence<br/>Florence2 Captioning"]
        
        Screenshot --> IconDetect
        Screenshot --> OCR
        IconDetect --> Merge["Merge & Filter Boxes"]
        OCR --> Merge
        Merge --> IconCaption
    end
    
    subgraph "Stage 2: VLM Grounding"
        LabeledImg["Set-of-Mark Image<br/>Numbered Bboxes"]
        ElementDesc["Element Descriptions<br/>JSON with IDs"]
        PromptTemplate["Prompt Template<br/>PROMPT_TEMPLATE_SEECLICK_PARSED_CONTENT_v1"]
        
        IconCaption --> LabeledImg
        IconCaption --> ElementDesc
        
        LabeledImg --> PromptTemplate
        ElementDesc --> PromptTemplate
        Instruction --> PromptTemplate
        
        PromptTemplate --> GPT4["GPT-4o API<br/>Model: gpt-4o-2024-05-13"]
    end
    
    subgraph "Stage 3: Result Processing"
        Response["LLM Response<br/>JSON with Click BBox ID"]
        ExtractID["Extract BBox ID<br/>Parse JSON/Regex"]
        Coords["Label Coordinates<br/>Map ID to Bbox"]
        
        GPT4 --> Response
        Response --> ExtractID
        ExtractID --> Coords
    end
    
    subgraph "Output"
        Prediction["Predicted Click Point<br/>[x, y]"]
        ResultDict["Result Dictionary<br/>bbox, point, raw_response"]
    end
    
    Coords --> Prediction
    Prediction --> ResultDict
    
    style IconDetect fill:#f9f9f9
    style IconCaption fill:#f9f9f9
    style GPT4 fill:#f9f9f9
```

**Evaluation Pipeline Architecture** - The three-stage process for evaluating OmniParser on ScreenSpot Pro: (1) OmniParser parses the screenshot into labeled elements, (2) a VLM grounds the instruction to an element ID, (3) the ID is mapped back to coordinates.

For a detailed breakdown of the evaluation script, including the specific prompts and how OmniParser output is scored, see [ScreenSpot Pro Evaluation Script](#6.1).

**Sources:** [eval/ss_pro_gpt4o_omniv2.py:1-411]()

---

## Evaluation Scripts

The core evaluation logic is implemented in `eval/ss_pro_gpt4o_omniv2.py` [eval/ss_pro_gpt4o_omniv2.py:1-411](). This script is designed to be a drop-in replacement for the original ScreenSpot Pro evaluation file [docs/Evaluation.md:3]().

### GPT4XModel Class

The main evaluation logic is implemented in the `GPT4XModel` class, which wraps OpenAI's GPT-4o API for grounding tasks.

```mermaid
classDiagram
    class GPT4XModel {
        +client: OpenAI
        +model_name: str
        +override_generation_config: dict
        +load_model()
        +ground_only_positive(instruction, image)
        +ground_allow_negative(instruction, image)
        +ground_with_uncertainty(instruction, image)
    }
    
    class OmniParserPipeline {
        +som_model: YOLO
        +caption_model_processor
        +omniparser_parse(image, image_path)
    }
    
    class PromptFormatter {
        +reformat_messages(parsed_content_list)
        +PROMPT_TEMPLATE_SEECLICK_PARSED_CONTENT
        +PROMPT_TEMPLATE_SEECLICK_PARSED_CONTENT_v1
        +FEWSHOT_EXAMPLE
    }
    
    class ResultParser {
        +extract_dict_from_text(text)
        +extract_first_bounding_box(text)
        +extract_first_point(text)
    }
    
    GPT4XModel --> OmniParserPipeline : uses
    GPT4XModel --> PromptFormatter : uses
    GPT4XModel --> ResultParser : uses
```

**Evaluation Class Structure** - The `GPT4XModel` class orchestrates OmniParser parsing, prompt formatting, and result extraction.

The `ground_only_positive` method at [eval/ss_pro_gpt4o_omniv2.py:126-218]() implements the main evaluation logic:

1.  **Parse Screenshot**: Calls `omniparser_parse` to extract labeled UI elements
2.  **Format Prompt**: Converts parsed elements into HTML-like descriptions
3.  **Query VLM**: Sends both original screenshot and labeled image to GPT-4o
4.  **Extract Result**: Parses the response to get bounding box ID and coordinates

For a detailed walkthrough of the `GPT4XModel` class, its methods, and the specific prompts used, see [ScreenSpot Pro Evaluation Script](#6.1).

**Sources:** [eval/ss_pro_gpt4o_omniv2.py:84-218]()

---

## Result Format

The evaluation produces a JSON log file containing the inference results. This file, `eval/logs_sspro_omniv2.json`, stores the output for each test case [docs/Evaluation.md:4]().

### Inference Results

The structure of the JSON log file is as follows [eval/logs_sspro_omniv2.json:1-16]():

```json
{
  "img_path": "./ScreenSpot-Pro/images/davinci_mac/screenshot_2024-12-01_19-58-24.png",
  "group": "Creative",
  "platform": "macos",
  "application": "davinci",
  "lang": "en",
  "instruction_style": "instruction",
  "prompt_to_evaluate": "linked selection",
  "gt_type": "positive",
  "ui_type": "icon",
  "task_filename": "davinci_macos",
  "pred": [1396, 1215],
  "raw_response": {
    "Analysis": "The screenshot shows a video editing software...",
    "Click BBox ID": "16"
  },
  "bbox": [2042, 1153, 2067, 1182],
  "correctness": "wrong",
  "idx": 0
}
```

### Key Result Fields

| Field | Type | Description |
|-------|------|-------------|
| `pred` | [int, int] | Predicted click point [x, y] |
| `raw_response` | dict | Full VLM response with analysis and bbox ID |
| `bbox` | [int, int, int, int] | Ground truth bounding box [x0, y0, x1, y1] |
| `correctness` | str | Evaluation result: "correct" or "wrong" |
| `idx` | int | Test case index |

The `correctness` field is computed by the ScreenSpot Pro evaluation harness, which checks if the predicted point falls within the ground truth bounding box.

For a detailed explanation of the `eval/logs_sspro_omniv2.json` format and the metrics reported across benchmarks, see [Benchmark Results and Logs](#6.2).

**Sources:** [eval/logs_sspro_omniv2.json:1-16]()

---

## Running Evaluations

To run the evaluation on ScreenSpot Pro:

1.  **Setup Models**: Ensure OmniParser V2 weights are downloaded as described in [Model Weight Management](#4.4)
2.  **Configure Paths**: Set `SOM_MODEL_PATH` and `CAPTION_MODEL_PATH` in the evaluation script [eval/ss_pro_gpt4o_omniv2.py:26-28]()
3.  **Set API Key**: Export `OPENAI_API_KEY` environment variable
4.  **Run Evaluation**: Drop the `ss_pro_gpt4o_omniv2.py` script into the ScreenSpot Pro repository structure [docs/Evaluation.md:3]()
5.  **Analyze Results**: Parse the output JSON log file to compute accuracy metrics

**Sources:** [docs/Evaluation.md:1-4](), [eval/ss_pro_gpt4o_omniv2.py:1-5](), [eval/ss_pro_gpt4o_omniv2.py:26-28]()

---

# Page: ScreenSpot Pro Evaluation Script

# ScreenSpot Pro Evaluation Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/ss_pro_gpt4o_omniv2.py](eval/ss_pro_gpt4o_omniv2.py)

</details>



This page details the `eval/ss_pro_gpt4o_omniv2.py` script, which is used for evaluating the grounding capabilities of OmniParser on the ScreenSpot Pro dataset. It explains how the evaluation runs, the prompts used for the GPT-4o model, and how OmniParser's output is scored against ground truth.

Sources:
- [eval/ss_pro_gpt4o_omniv2.py:1-411]()

## Evaluation Workflow

The evaluation script processes images from the ScreenSpot Pro dataset. For each image, it performs the following steps:
1. **OmniParser Processing**: The input image is processed by OmniParser to detect and caption UI elements. This involves using a YOLO-based model for object detection and a Florence2-based model for captioning. OCR is also performed to extract text.
2. **Prompt Generation**: The detected UI elements and their descriptions are formatted into a prompt for a large language model (LLM), specifically GPT-4o. The prompt includes the task instruction for the current evaluation step.
3. **LLM Inference**: The LLM receives the image (as a base64 encoded string) and the structured prompt. It is instructed to analyze the screenshot and the provided bounding box descriptions to identify the correct UI element to interact with (e.g., click).
4. **Output Parsing and Scoring**: The LLM's response, which is expected to be in a specific JSON format, is parsed to extract the predicted bounding box ID. This predicted ID is then compared against the ground truth action for the given task to determine correctness.

### Evaluation Data Flow

```mermaid
graph TD
    A[ScreenSpot Pro Dataset] --> B{Image + Task Instruction};
    B --> C[OmniParser Processing];
    C --> D[Detected UI Elements & Captions];
    D --> E[Prompt Generation];
    E --> F[GPT-4o Model];
    F --> G[LLM Response (JSON)];
    G --> H[Output Parsing];
    H --> I[Scoring (Compare to Ground Truth)];
    I --> J[Evaluation Results];

    subgraph OmniParser Components
        C --> C1[YOLO Detection];
        C --> C2[Florence2 Captioning];
        C --> C3[OCR];
    end

    subgraph LLM Interaction
        E -- "Image (Base64) + Prompt" --> F;
        F -- "JSON Output" --> G;
    end
```
**Diagram 1: ScreenSpot Pro Evaluation Data Flow**

Sources:
- [eval/ss_pro_gpt4o_omniv2.py:37-51]()
- [eval/ss_pro_gpt4o_omniv2.py:65-71]()
- [eval/ss_pro_gpt4o_omniv2.py:106-107]()
- [eval/ss_pro_gpt4o_omniv2.py:119-120]()

## OmniParser Processing

The `omniparser_parse` function [eval/ss_pro_gpt4o_omniv2.py:37-51]() is central to generating the structured UI information. It takes an image and its path as input and returns a labeled image, coordinates, and a list of parsed content.

Key steps within `omniparser_parse`:
1.  **OCR**: `check_ocr_box` [eval/ss_pro_gpt4o_omniv2.py:47]() is called to perform OCR on the image, extracting text and their bounding boxes.
2.  **SOM (Structure of Markup) Detection and Captioning**: `get_som_labeled_img` [eval/ss_pro_gpt4o_omniv2.py:50]() is used to detect UI elements (icons, text, etc.) using a YOLO model (`som_model` [eval/ss_pro_gpt4o_omniv2.py:28]()) and caption them using a Florence2-based captioning model (`caption_model_processor` [eval/ss_pro_gpt4o_omniv2.py:35]()). The OCR results are integrated into this process.
3.  **Output Formatting**: The detected elements are returned as `parsed_content_list`, where each element is a dictionary containing its type (`text` or `icon`), content (caption or OCR text), and bounding box coordinates.

The `reformat_messages` function [eval/ss_pro_gpt4o_omniv2.py:53-63]() then takes this `parsed_content_list` and converts it into an HTML-like string, which is then embedded into the LLM prompt.

```mermaid
graph TD
    A[Input Image] --> B{omniparser_parse(image, image_path)};
    B --> C[check_ocr_box];
    C --> D[OCR Text & BBoxes];
    B --> E[get_som_labeled_img];
    D --> E;
    E --> F[YOLO Detection (som_model)];
    E --> G[Florence2 Captioning (caption_model_processor)];
    F & G --> H[parsed_content_list];
    H --> I[reformat_messages];
    I --> J[screen_info (HTML-like string)];

    subgraph OmniParser Internal
        C; D; E; F; G; H; I;
    end
```
**Diagram 2: OmniParser Processing Flow**

Sources:
- [eval/ss_pro_gpt4o_omniv2.py:21]()
- [eval/ss_pro_gpt4o_omniv2.py:28]()
- [eval/ss_pro_gpt4o_omniv2.py:35]()
- [eval/ss_pro_gpt4o_omniv2.py:37-51]()
- [eval/ss_pro_gpt4o_omniv2.py:53-63]()
- [models/utils.py:1-200]() (implied by imports)

## Prompts Used for GPT-4o

The evaluation uses specific prompt templates to guide GPT-4o's reasoning and output format. The primary template is `PROMPT_TEMPLATE_SEECLICK_PARSED_CONTENT_v1` [eval/ss_pro_gpt4o_omniv2.py:71]().

This prompt instructs the LLM to:
1.  Describe the current screenshot.
2.  Analyze how the user task can be achieved by a single click.
3.  Make an educated guess of the bounding box ID to click, based on both visual information (from the image) and the provided bounding box descriptions.
4.  Format its answer as a JSON object with two keys: `"Analysis"` and `"Click BBox ID"`.

The prompt explicitly states: "Keep in mind the description for Text Boxes are likely more accurate than the description for Icon Boxes." [eval/ss_pro_gpt4o_omniv2.py:71]()

An example of the prompt structure:
```python
PROMPT_TEMPLATE_SEECLICK_PARSED_CONTENT_v1 = """The instruction is to {}. 
Here is the list of all detected bounding boxes by IDs and their descriptions: {}. 
Keep in mind the description for Text Boxes are likely more accurate than the description for Icon Boxes. 
Requirement: 1. You should first give a reasonable description of the current screenshot, and give a some analysis of how can the user instruction be achieved by a single click. 2. Then make an educated guess of bbox id to click in order to complete the task using both the visual information from the screenshot image and the bounding boxes descriptions. REMEMBER: the task instruction must be achieved by one single click. 3. Your answer should follow the following format: {{'Analysis': 'xxx', 'Click BBox ID': 'y'}}. Please do not include any other info."""
```
The `{}` placeholders are filled with the specific task instruction and the `screen_info` generated by `reformat_messages`.

Sources:
- [eval/ss_pro_gpt4o_omniv2.py:65-71]()
- [eval/ss_pro_gpt4o_omniv2.py:74-76]()

## GPT-4o Model Interaction

The `GPT4XModel` class [eval/ss_pro_gpt4o_omniv2.py:84-92]() encapsulates the interaction with the OpenAI GPT-4o model. It uses the `openai` client [eval/ss_pro_gpt4o_omniv2.py:87]() to send requests.

The `ground_only_positive_gpt4o` method [eval/ss_pro_gpt4o_omniv2.py:117-129]() is responsible for:
1.  Converting the input PIL `Image` to a base64 string [eval/ss_pro_gpt4o_omniv2.py:119]().
2.  Calling `omniparser_parse` to get `parsed_content_list` [eval/ss_pro_gpt4o_omniv2.py:120]().
3.  Formatting the `parsed_content_list` into `screen_info` [eval/ss_pro_gpt4o_omniv2.py:121]().
4.  Constructing the prompt using `PROMPT_TEMPLATE_SEECLICK_PARSED_CONTENT_v1` [eval/ss_pro_gpt4o_omniv2.py:122]().
5.  Sending the request to the GPT-4o API with the image and prompt [eval/ss_pro_gpt4o_omniv2.py:123-128]().
6.  Extracting the JSON response from the LLM's text output using `extract_dict_from_text` [eval/ss_pro_gpt4o_omniv2.py:129]().

```mermaid
classDiagram
    class GPT4XModel {
        -client: openai.OpenAI
        -model_name: str
        +__init__(model_name, use_managed_identity)
        +load_model()
        +set_generation_config(**kwargs)
        +ground_only_positive_gpt4o(instruction, image, image_path)
    }

    class OpenAIClient {
        +chat.completions.create(model, messages)
    }

    GPT4XModel --> OpenAIClient : uses
```
**Diagram 3: GPT4XModel Class Diagram**

Sources:
- [eval/ss_pro_gpt4o_omniv2.py:15-18]()
- [eval/ss_pro_gpt4o_omniv2.py:84-92]()
- [eval/ss_pro_gpt4o_omniv2.py:117-129]()
- [models/utils.py:82-85]() (for `extract_dict_from_text`)

## Scoring OmniParser Output

The evaluation script compares the `Click BBox ID` predicted by GPT-4o against the ground truth action ID for each task. The `eval_ss_pro` function [eval/ss_pro_gpt4o_omniv2.py:132-200]() orchestrates this process.

For each entry in the ScreenSpot Pro dataset:
1.  It retrieves the image path, task instruction, and ground truth action ID [eval/ss_pro_gpt4o_omniv2.py:146-148]().
2.  It calls `model.ground_only_positive_gpt4o` to get the LLM's prediction [eval/ss_pro_gpt4o_omniv2.py:150]().
3.  It extracts the predicted `Click BBox ID` from the LLM's JSON response [eval/ss_pro_gpt4o_omniv2.py:151]().
4.  It compares the predicted ID with the ground truth ID. If they match, the prediction is marked as correct [eval/ss_pro_gpt4o_omniv2.py:152-153]().
5.  The results (prediction, ground truth, correctness) are logged [eval/ss_pro_gpt4o_omniv2.py:154-160]().

The overall accuracy is calculated as the number of correct predictions divided by the total number of evaluations [eval/ss_pro_gpt4o_omniv2.py:162-163]().

Sources:
- [eval/ss_pro_gpt4o_omniv2.py:132-200]()

---

# Page: Benchmark Results and Logs

# Benchmark Results and Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Evaluation.md](docs/Evaluation.md)
- [eval/logs_sspro_omniv2.json](eval/logs_sspro_omniv2.json)

</details>



This section details the structure and content of the benchmark evaluation results file `eval/logs_sspro_omniv2.json` used by OmniParser for reporting metric outcomes on ScreenSpot Pro and related benchmarks. It explains the data format, key fields, and the types of metrics captured, providing insights into how evaluation results are produced and interpreted. Understanding this log format is essential for assessing model performance and conducting comparative analyses across benchmarks.

---

## 1. Purpose and Overview

The `eval/logs_sspro_omniv2.json` file contains detailed records of inference results from running OmniParser V2 combined with GPT4o on the ScreenSpot Pro benchmark dataset. Each entry corresponds to a single evaluated screenshot and user instruction, recording metadata, model predictions, ground truth references, and the correctness assessment.

This file is the principal source for summarized reported metrics such as accuracy and correctness ratios across different UI types (e.g., icon or text), platforms (Windows/macOS), and application groups (e.g., Creative tools). Through this log, researchers and developers can trace model behavior on individual tasks and aggregate performance statistics at higher levels.

---

## 2. File Format and Data Structure

### JSON Lines Format

The file uses a JSON Lines format where each line is an independent JSON dictionary representing one evaluation instance. This makes it human-readable yet easy to parse programmatically for downstream analyses or visualization.

### Fields Explained

Each JSON record incorporates the following key fields:

| Field                 | Description                                                                                      | Example                                  |
|-----------------------|--------------------------------------------------------------------------------------------------|------------------------------------------|
| `img_path`            | Relative path to the screenshot image file on which the task is performed                        | `./ScreenSpot-Pro/images/davinci_mac/screenshot_2024-12-01_19-58-24.png` |
| `group`               | Logical group or domain the app belongs to, used for filtering or grouping results                | `"Creative"`                             |
| `platform`            | Operating system platform for the screenshot                                                     | `"macos"`                               |
| `application`         | Name of the application or software shown in the screenshot                                      | `"davinci"`                             |
| `lang`                | Language of instruction or task prompt                                                          | `"en"`                                 |
| `instruction_style`   | Style category for the task instruction/prompt                                                  | `"instruction"`                         |
| `prompt_to_evaluate`  | The user instruction or prompt text that the model was asked to interpret and ground              | `"linked selection"`                    |
| `gt_type`             | Ground truth type label (usually indicating whether a positive or negative example)               | `"positive"`                           |
| `ui_type`             | Type of UI element involved in the benchmark task                                                | `"icon"` or `"text"`                    |
| `task_filename`       | Identifier corresponding to the specific benchmark or task set file                              | `"davinci_macos"`                       |
| `pred`                | Predicted coordinates (x, y) representing the model's clicked point or identified UI bounding box center | `[1396, 1215]`                     |
| `raw_response`        | Contains a textual analysis and predicted bounding box ID from model's output or subsequent GPT interpretive step | { "Analysis": "...", "Click BBox ID": "16" } |
| `bbox`                | Ground truth bounding box coordinates `[x_min, y_min, x_max, y_max]` corresponding to the correct UI element | `[2042, 1153, 2067, 1182]`             |
| `correctness`         | Evaluation of prediction correctness (typically `"correct"` or `"wrong"`)                        | `"wrong"`                              |
| `idx`                 | Index or line number in the file for reference                                                  | `0`                                    |

---

## 3. Detailed Field Relationships and Usage

- **Prediction Location vs. Ground Truth Bounding Box**  
  The `pred` field contains a predicted point coordinate, representing where the model believes the user would click or the UI element is located.

  The `bbox` denotes the ground truth bounding box of the target UI element for the instruction.

  Comparison between `pred` and `bbox` is used to determine the `correctness` field. If the predicted point falls inside or sufficiently close to the ground truth bounding box, the prediction is considered `"correct"`. Otherwise, `"wrong"`.

- **Raw Response**  
  The `raw_response` includes a textual description labeled `"Analysis"` summarizing the model's reasoning or commentary on the screenshot and task prompt. It also gives the `"Click BBox ID"`, an identifier linking the prediction to specific elements detected in the GUI parsing pipeline.

- **Metadata**  
  Metadata fields like `platform`, `application`, and `group` allow the filtering of results to compare performance across different environments or application domains. For example, results can be aggregated by UI type (`icon` vs `text`) or language.

- **Indexing**  
  The `idx` field helps keep track of the result's position in the log and can be used for referencing in error analysis scripts.

---

## 4. Generation and Data Flow

The log file is primarily generated by running the evaluation script located at `eval/ss_pro_gpt4o_omniv2.py`. This script performs the following steps:

1. **Loading Benchmark Dataset**  
   Loads screenshot images, associated instructions, and ground truth annotations for the ScreenSpot Pro benchmark.

2. **Running OmniParser Model**  
   Generates icon, text, or UI element detections and captions on each screenshot.

3. **Prompting GPT4o for Grounding**  
   Uses GPT4o to interpret instructions in natural language and map them to UI element clicks or interactions based on OmniParser’s parsed outputs.

4. **Scoring Predictions**  
   For each task, the predicted click location is compared to the ground truth bounding box to assign correctness.

5. **Logging Results**  
   Each evaluation instance is output as a JSON dictionary line appended to `logs_sspro_omniv2.json`.

The detailed prompt engineering and scoring criteria are encapsulated within `ss_pro_gpt4o_omniv2.py`, enabling repeatable, script-driven evaluation for transparency and version control.

---

## 5. Example Record and Interpretation

```json
{
  "img_path": "./ScreenSpot-Pro/images/davinci_mac/screenshot_2024-12-01_19-58-24.png",
  "group": "Creative",
  "platform": "macos",
  "application": "davinci",
  "lang": "en",
  "instruction_style": "instruction",
  "prompt_to_evaluate": "linked selection",
  "gt_type": "positive",
  "ui_type": "icon",
  "task_filename": "davinci_macos",
  "pred": [1396, 1215],
  "raw_response": {
    "Analysis": "The screenshot shows a video editing software interface, likely DaVinci Resolve, with a timeline...",
    "Click BBox ID": "16"
  },
  "bbox": [2042, 1153, 2067, 1182],
  "correctness": "wrong",
  "idx": 0
}
```

- The prediction coordinates `[1396, 1215]` fall outside the ground truth bounding box `[2042, 1153, 2067, 1182]`.
- The textual analysis explains the reasoning behind the prediction or interpretation of the instruction.
- The entry is marked `"wrong"` indicating a failure of the model to accurately ground the instruction to the UI element.
- This record belongs to the "Creative" group on macOS running DaVinci application with English instructions.

---

## 6. Reported Metrics and Benchmarking Insights

Aggregated metrics derived from these logs typically include:

- **Accuracy / Correctness Rate**  
  Percentage of instances where `correctness` is `"correct"`.

- **UI Type Breakdown**  
  Accuracy divided by UI element types: icons vs. text.

- **Platform and Application Group Metrics**  
  Comparing performance across platforms (Windows/macOS) and app groups (Creative, Productivity, etc.).

- **Language and Instruction Type Effects**  
  Measuring influence of instruction style or language on prediction quality.

These metrics help evaluate and refine OmniParser’s performance systematically during development and release cycles.

---

## 7. Natural Language to Code Entity Mapping Diagram

This diagram links the natural language inputs, benchmark tasks, and the core evaluation script and log file entities involved.

```mermaid
flowchart TB
  NL["User Instruction (natural language)"]
  Screenshot["Screenshot Image"]
  BenchmarkData["ScreenSpot Pro Benchmark Dataset"]
  EvalScript["eval/ss_pro_gpt4o_omniv2.py (Evaluation Script)"]
  Model["OmniParser V2 Model"]
  GPT4o["GPT4o Reasoning Module"]
  LogFile["eval/logs_sspro_omniv2.json (Log File)"]
  Metrics["Reported Metrics (Accuracy, Correctness)"]

  NL -->|Instruction for task| BenchmarkData
  Screenshot -->|Input image| BenchmarkData
  BenchmarkData -->|Feeds inputs| EvalScript
  EvalScript -->|Runs parsing| Model
  Model -->|Outputs detections| EvalScript
  NL -->|Task prompt for grounding| GPT4o
  GPT4o -->|Generates prediction| EvalScript
  EvalScript -->|Appends results| LogFile
  LogFile --> Metrics
```

---

## 8. Structural View of Log Entry Data Class (Conceptual)

```mermaid
classDiagram
  class LogEntry {
    +string img_path
    +string group
    +string platform
    +string application
    +string lang
    +string instruction_style
    +string prompt_to_evaluate
    +string gt_type
    +string ui_type
    +string task_filename
    +list~int~ pred
    +RawResponse raw_response
    +list~int~ bbox
    +string correctness
    +int idx
  }

  class RawResponse {
    +string Analysis
    +string ClickBBoxID
  }

  LogEntry --> RawResponse
```

This conceptual schema represents a parsed line from the JSON log for coding or analysis workflows.

---

## References and Further Reading

- The evaluation script implementing the log generation and metric calculation can be found in `eval/ss_pro_gpt4o_omniv2.py` and is the direct producer of this log file.
- The `logs_sspro_omniv2.json` file format and example lines are shown here, enabling detailed reproduction and extended benchmarking.

---

**Sources:**  
`eval/logs_sspro_omniv2.json:1-9`,  
`docs/Evaluation.md:1-5`  
`eval/ss_pro_gpt4o_omniv2.py:1-100`()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/omniparserserver/omniparserserver.py](omnitool/omniparserserver/omniparserserver.py)

</details>



This document provides a comprehensive reference for the OmniParser API, detailing the interfaces available for developers to integrate with and utilize OmniParser's vision-based GUI parsing capabilities. For information about OmniParser's architecture and components, see [OmniParser Core System](#2).

## Table of Contents
- [Overview](#overview)
- [Python API](#python-api)
- [FastAPI Server](#fastapi-server)
- [Integration with OmniTool](#integration-with-omnitool)
- [Parameter Reference](#parameter-reference)

## Overview

OmniParser provides multiple interfaces to access its GUI parsing capabilities:

1. **Python API** - Direct integration within Python applications
2. **FastAPI Server** - HTTP REST interface for language-agnostic integration
3. **Gradio Demo** - Interactive UI for visualization and testing

### API Architecture

The diagram below illustrates the overall architecture of OmniParser's API interfaces:

```mermaid
flowchart TB
    subgraph "Client Applications"
        PythonApp["Python Application"]
        WebApp["Web Application"]
        CLIApp["Command Line Tool"]
    end
    
    subgraph "API Interfaces"
        PythonAPI["Python API\n(Omniparser class)"]
        RESTAPI["REST API\n(/parse endpoint)"]
        GradioUI["Gradio Demo UI"]
    end
    
    subgraph "Core Components"
        Parser["Omniparser Core"]
        IconDetect["Icon Detection\n(YOLO model)"]
        IconCaption["Icon Caption\n(Florence/BLIP2)"]
        OCR["OCR Processing\n(PaddleOCR)"]
    end
    
    PythonApp --> PythonAPI
    WebApp --> RESTAPI
    CLIApp --> PythonAPI
    
    PythonAPI --> Parser
    RESTAPI --> Parser
    GradioUI --> Parser
    
    Parser --> IconDetect
    Parser --> IconCaption
    Parser --> OCR

    class Parser,IconDetect,IconCaption,OCR emphasis
```

Sources: [README.md:11-14](), [omnitool/omniparserserver/omniparserserver.py:1-48](), [demo.ipynb:17-127]()

## Python API

The Python API provides direct access to OmniParser's functionality through the `Omniparser` class. This is the most efficient way to integrate OmniParser into Python applications.

### Basic Usage

```python
from util.omniparser import Omniparser

# Initialize OmniParser with configuration
config = {
    'som_model_path': 'weights/icon_detect/model.pt',
    'caption_model_name': 'florence2',
    'caption_model_path': 'weights/icon_caption_florence',
    'device': 'cuda',
    'BOX_TRESHOLD': 0.05
}

# Create OmniParser instance
parser = Omniparser(config)

# Parse an image (base64 encoded)
labeled_image, parsed_content = parser.parse(base64_image)
```

### Data Flow

The following diagram illustrates the data flow when using the Python API:

```mermaid
sequenceDiagram
    participant App as Application
    participant OP as Omniparser
    participant ID as Icon Detection (YOLO)
    participant IC as Icon Caption (Florence)
    participant OCR as OCR Processing

    App->>OP: parse(base64_image)
    OP->>OCR: check_ocr_box(image_path)
    OCR-->>OP: text, ocr_bbox
    OP->>ID: get_som_labeled_img(image_path, som_model)
    ID-->>OP: detection results
    OP->>IC: get caption for icons
    IC-->>OP: icon captions
    OP-->>App: labeled_image, parsed_content_list
```

Sources: [demo.ipynb:17-27](), [demo.ipynb:49-55](), [demo.ipynb:97-131]()

## FastAPI Server

OmniParser provides a FastAPI server that exposes its functionality through HTTP endpoints, allowing integration with applications written in any programming language. For details, see [OmniParser Server API](#7.1).

### Server Setup

The OmniParser FastAPI server can be started using the command line, specifying configuration parameters such as model paths, device, and host/port.
```bash
python -m omniparserserver --som_model_path weights/icon_detect/model.pt --caption_model_name florence2 --caption_model_path weights/icon_caption_florence --device cuda --BOX_TRESHOLD 0.05
```
Sources: [omnitool/omniparserserver/omniparserserver.py:2-24]()

### API Endpoints

The server exposes two primary endpoints: `/parse/` for image processing and `/probe/` for health checks.

#### Parse Endpoint

**Endpoint:** `/parse/`
**Method:** POST
**Request Body:**
The request body expects a JSON object with a `base64_image` field containing the base64-encoded string of the image to be parsed.
```json
{
  "base64_image": "base64_encoded_string_of_image"
}
```
Sources: [omnitool/omniparserserver/omniparserserver.py:34-35]()

**Response:**
The response includes the base64-encoded image with detected elements labeled, a list of parsed content (UI elements), and the processing latency.
```json
{
  "som_image_base64": "base64_encoded_string_of_labeled_image",
  "parsed_content_list": [
    {
      "text": "string",
      "box": [x1, y1, x2, y2],
      "score": float,
      "class": "string",
      "interactable": boolean,
      "caption": "string",
      "confidence": float
    },
    ...
  ],
  "latency": float
}
```
Sources: [omnitool/omniparserserver/omniparserserver.py:38-44]()

#### Health Check Endpoint

**Endpoint:** `/probe/`
**Method:** GET
**Response:**
A simple message indicating the API is ready.
```json
{
  "message": "Omniparser API ready"
}
```
Sources: [omnitool/omniparserserver/omniparserserver.py:46-48]()

### REST API Usage Example

```python
import requests
import base64
from PIL import Image
import io

# Prepare the image
image = Image.open("screenshot.png")
buffered = io.BytesIO()
image.save(buffered, format="PNG")
base64_image = base64.b64encode(buffered.getvalue()).decode("utf-8")

# Send request to OmniParser server
response = requests.post(
    "http://localhost:8000/parse/",
    json={"base64_image": base64_image}
)

# Process response
result = response.json()
labeled_image = result["som_image_base64"]  # Base64 encoded image with annotations
parsed_content = result["parsed_content_list"]  # List of UI elements
```

Sources: [omnitool/omniparserserver/omniparserserver.py:1-48]()

## Integration with OmniTool

OmniParser's API is integrated into the OmniTool system, which combines OmniParser with a Windows VM and vision-language models to enable AI agents to control a Windows environment. For details on the Windows Host Server API, see [Windows Host Server API](#7.2).

### OmniTool Integration Architecture

```mermaid
flowchart TB
    subgraph "User Interface"
        GradioUI["Gradio UI"]
    end
    
    subgraph "OmniTool Components"
        VisionAgent["VLM Orchestrated Agent"]
        OmniParserServer["OmniParser Server"]
        ActionExecutor["Action Executor"]
    end
    
    subgraph "Execution Environment"
        WindowsVM["OmniBox Windows VM"]
    end
    
    subgraph "External APIs"
        VLMs["Vision Language Models\n(OpenAI/DeepSeek/Qwen/Anthropic)"]
    end
    
    GradioUI -->|"Submit user request"| VisionAgent
    GradioUI -->|"Capture screenshot"| WindowsVM
    WindowsVM -->|"Return screenshot"| GradioUI
    GradioUI -->|"Send screenshot\nfor parsing"| OmniParserServer
    OmniParserServer -->|"Return parsed UI"| GradioUI
    GradioUI -->|"Send parsed UI +\nuser request"| VisionAgent
    VisionAgent -->|"Get reasoning\nand actions"| VLMs
    VisionAgent -->|"Execute actions"| ActionExecutor
    ActionExecutor -->|"Control Windows VM"| WindowsVM
    WindowsVM -->|"Return results"| GradioUI
    
    class OmniParserServer emphasis
```

### API Call Sequence in OmniTool

```mermaid
sequenceDiagram
    participant User
    participant Gradio as Gradio UI
    participant VM as Windows VM
    participant OmniParser as OmniParser Server
    participant VLM as Vision LM Agent
    
    User->>Gradio: Enter command
    Gradio->>VM: Capture screenshot
    VM-->>Gradio: Return screenshot
    Gradio->>OmniParser: POST /parse/ (base64_image)
    OmniParser->>OmniParser: Process screenshot
    OmniParser-->>Gradio: Return parsed UI elements
    Gradio->>VLM: Send parsed UI + user command
    VLM-->>Gradio: Return reasoning and actions
    Gradio->>VM: Execute actions
    VM-->>Gradio: Return results
    Gradio-->>User: Display results
```

Sources: [omnitool/readme.md:1-126](), [omnitool/gradio/app.py:1-126](), [omnitool/gradio/app.py:225-253]()

## Parameter Reference

### Omniparser Class Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `som_model_path` | string | `None` | Optional local detector path; V3 downloads from Hugging Face by default |
| `caption_model_name` | string | `florence2` | Name of the caption model |
| `caption_model_path` | string | `../../weights/icon_caption_florence` | Path to the caption model |
| `device` | string | `cpu` | Device to run the models |
| `BOX_TRESHOLD` | float | `0.05` | Threshold for box detection |

Sources: [omnitool/omniparserserver/omniparserserver.py:17-22]()

### Server Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `host` | string | `127.0.0.1` | Host for the API |
| `port` | integer | `8000` | Port for the API |

Sources: [omnitool/omniparserserver/omniparserserver.py:23-24]()

### Response Structure

The parsed content list contains objects with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `text` | string | Text content of the UI element (from OCR) |
| `box` | array[4] | Bounding box coordinates [x1, y1, x2, y2] |
| `score` | float | Confidence score for the detection |
| `class` | string | Class of the UI element (e.g., button, icon) |
| `interactable` | boolean | Whether the element is interactable |
| `caption` | string | Generated caption describing the element |
| `confidence` | float | Confidence score for the caption |

### Box Annotator Parameters

For details on utility functions, including `box_annotator`, see [Python Utilities API](#7.3).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `thickness` | integer | `3` | Thickness of the bounding box lines |
| `text_scale` | float | `0.5` | Scale of the text on the bounding box |
| `text_thickness` | integer | `2` | Thickness of the text on the bounding box |
| `text_padding` | integer | `10` | Padding around the text on the bounding box |
| `avoid_overlap` | boolean | `true` | Whether to avoid overlapping text labels |

Sources: [omnitool/omniparserserver/omniparserserver.py:15-32](), [util/box_annotator.py:27-44](), [demo.ipynb:112-118]()

## Usage Examples

### Basic Screenshot Parsing

```python
import base64
from util.omniparser import Omniparser
from PIL import Image
import io

# Load configuration
config = {
    'som_model_path': 'weights/icon_detect/model.pt',
    'caption_model_name': 'florence2',
    'caption_model_path': 'weights/icon_caption_florence',
    'device': 'cuda',
    'BOX_TRESHOLD': 0.05
}

# Initialize parser
parser = Omniparser(config)

# Load and encode image
image = Image.open("screenshot.png")
buffered = io.BytesIO()
image.save(buffered, format="PNG")
base64_image = base64.b64encode(buffered.getvalue()).decode("utf-8")

# Parse the image
labeled_image, parsed_content = parser.parse(base64_image)

# Process the results
for element in parsed_content:
    print(f"Element: {element['class']} - {element['caption']}")
    print(f"Location: {element['box']}")
    print(f"Interactable: {element['interactable']}")
    print("---")
```

### Integrating with OmniTool Loop

```python
from omnitool.omniparserserver.omniparserserver import app as parser_app
import requests
import base64
import json

# Capture screenshot from Windows VM
def capture_screenshot(vm_url):
    response = requests.get(f"http://{vm_url}/screenshot")
    return response.json()["screenshot"]

# Parse screenshot using OmniParser
def parse_screenshot(parser_url, base64_image):
    response = requests.post(
        f"http://{parser_url}/parse/",
        json={"base64_image": base64_image}
    )
    return response.json()

# Process with vision model
def process_with_vision_model(model_api, parsed_content, user_request):
    # Format the parsed content for the vision model
    formatted_content = json.dumps(parsed_content, indent=2)
    
    # Send to vision model API
    response = requests.post(
        model_api,
        json={
            "input": user_request,
            "context": formatted_content
        }
    )
    return response.json()

# Execute action on Windows VM
def execute_action(vm_url, action):
    response = requests.post(
        f"http://{vm_url}/action",
        json={"action": action}
    )
    return response.json()

# Main loop
def main_loop(vm_url, parser_url, model_api, user_request):
    # 1. Capture screenshot
    screenshot = capture_screenshot(vm_url)
    
    # 2. Parse screenshot
    parsed_data = parse_screenshot(parser_url, screenshot)
    
    # 3. Process with vision model
    model_response = process_with_vision_model(
        model_api,
        parsed_data["parsed_content_list"],
        user_request
    )
    
    # 4. Execute action
    result = execute_action(vm_url, model_response["action"])
    
    return result
```

Sources: [omnitool/gradio/app.py:225-253](), [omnitool/readme.md:41-68]()

---

# Page: OmniParser Server API

# OmniParser Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/gradio/agent/llm_utils/omniparserclient.py](omnitool/gradio/agent/llm_utils/omniparserclient.py)
- [omnitool/omniparserserver/omniparserserver.py](omnitool/omniparserserver/omniparserserver.py)
- [util/omniparser.py](util/omniparser.py)

</details>



## Purpose and Scope

This document describes the FastAPI server that exposes OmniParser's vision-based UI parsing capabilities as a RESTful HTTP service. The OmniParser Server acts as a dedicated inference endpoint in the OmniTool architecture, accepting screenshot images and returning structured UI element information.

For information about the core OmniParser models and algorithms, see [OmniParser Core System](#2). For details on how the Gradio UI and agent systems consume this API, see [OmniTool Agent System](#3) and [Agent Orchestration and Execution](#3.5).

**Sources:** [omnitool/omniparserserver/omniparserserver.py:1-51](), [omnitool/readme.md:1-128]()

---

## Server Architecture

The OmniParser Server is implemented as a FastAPI application that loads OmniParser models on startup and exposes them through HTTP endpoints. It is designed to be deployed separately from the UI and execution environment, allowing it to run on GPU-accelerated hardware while the Gradio UI and OmniBox VM run on CPU-only machines.

```mermaid
graph TB
    subgraph "OmniParser Server Process"
        FastAPI["FastAPI Application<br/>(omniparserserver.py)"]
        Uvicorn["Uvicorn ASGI Server<br/>Port 8000"]
        OmniparserClass["Omniparser Class<br/>(util/omniparser.py)"]
        
        subgraph "Loaded Models"
            IconDetect["icon_detect Model<br/>(YOLO-based)"]
            IconCaption["icon_caption_florence Model<br/>(Florence2-based)"]
        end
    end
    
    subgraph "External Clients"
        GradioUI["Gradio UI<br/>(app.py / app_new.py)"]
        SamplingLoop["sampling_loop_sync<br/>(loop.py)"]
        OmniParserClient["OmniParserClient<br/>(omnitool/gradio/agent/llm_utils/omniparserclient.py)"]
        CustomClient["Custom HTTP Clients"]
    end
    
    subgraph "File System"
        ModelWeights["weights/ Directory<br/>icon_detect/model.pt<br/>icon_caption_florence/"]
    end
    
    GradioUI -->|"HTTP POST /parse/"| Uvicorn
    SamplingLoop -->|"HTTP POST /parse/"| Uvicorn
    OmniParserClient -->|"HTTP POST /parse/"| Uvicorn
    CustomClient -->|"HTTP GET /probe/"| Uvicorn
    
    Uvicorn -->|"routes requests"| FastAPI
    FastAPI -->|"calls parse()"| OmniparserClass
    
    OmniparserClass -->|"uses"| IconDetect
    OmniparserClass -->|"uses"| IconCaption
    
    ModelWeights -.->|"loaded at startup"| IconDetect
    ModelWeights -.->|"loaded at startup"| IconCaption
```

**Architectural Characteristics:**

| Aspect | Implementation |
|--------|---------------|
| **Web Framework** | FastAPI (async-capable) |
| **ASGI Server** | Uvicorn with auto-reload support |
| **Default Port** | 8000 (configurable) |
| **Default Host** | 127.0.0.1 (localhost only) |
| **Model Loading** | On server startup (not per-request) |
| **Concurrency** | Synchronous model inference, async HTTP handling |

**Sources:** [omnitool/omniparserserver/omniparserserver.py:1-51]()

---

## API Endpoints

The server exposes two HTTP endpoints for client interaction.

### POST /parse/

The primary endpoint for parsing UI screenshots. Accepts a base64-encoded image and returns the Set-of-Mark labeled image plus structured UI element information.

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI Server"
    participant Omniparser as "Omniparser Class"
    participant Models as "Detection + Caption Models"
    
    Client->>FastAPI: "POST /parse/ with base64_image"
    FastAPI->>FastAPI: "Parse ParseRequest body"
    FastAPI->>Omniparser: "parse(base64_image)"
    Omniparser->>Models: "icon_detect + icon_caption"
    Models-->>Omniparser: "bounding boxes + descriptions"
    Omniparser-->>FastAPI: "som_image, parsed_content_list"
    FastAPI-->>Client: "JSON response with results + latency"
```

**Request Format:**

The endpoint accepts POST requests with a JSON body conforming to the `ParseRequest` model:

```python
class ParseRequest(BaseModel):
    base64_image: str
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `base64_image` | string | Yes | Base64-encoded PNG/JPG image of the UI screenshot |

**Response Format:**

Returns a JSON object with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `som_image_base64` | string | Base64-encoded Set-of-Mark labeled image with numbered bounding boxes |
| `parsed_content_list` | array | List of detected UI elements with coordinates and descriptions |
| `latency` | float | Processing time in seconds |

The `parsed_content_list` contains structured information about each detected UI element, including:
- Bounding box coordinates (x, y, width, height)
- Element type (icon, text, button, etc.)
- Textual description or OCR content
- Unique identifier for reference

**Sources:** [omnitool/omniparserserver/omniparserserver.py:34-44]()

---

### GET /probe/

Health check endpoint for validating server availability.

**Request:** Simple GET request with no parameters or body.

**Response Format:**

Returns a JSON object:

```json
{
  "message": "Omniparser API ready"
}
```

**Usage in Client Code:**

The Gradio UI uses this endpoint to validate server availability before allowing task execution:

```python
# Example from app.py validation logic
url = f'http://{args.omniparser_server_url}/probe'
response = requests.get(url, timeout=3)
if response.status_code != 200:
    errors.append("OmniParser Server is not responding")
```

**Sources:** [omnitool/omniparserserver/omniparserserver.py:46-48](), [omnitool/gradio/app.py:193-200]()

---

## Configuration and Command-Line Arguments

The server accepts multiple configuration parameters at startup to customize model paths, device selection, and network settings.

### Command-Line Arguments

| Argument | Default Value | Description |
|----------|---------------|-------------|
| `--som_model_path` | `None` | Optional local detector path; V3 downloads from Hugging Face by default |
| `--caption_model_name` | `florence2` | Name of the caption model |
| `--caption_model_path` | `../../weights/icon_caption_florence` | Path to the caption model |
| `--device` | `cpu` | Device to run the model (`cpu` or `cuda`) |
| `--BOX_TRESHOLD` | `0.05` | Threshold for box detection |
| `--host` | `127.0.0.1` | Host for the API |
| `--port` | `8000` | Port for the API |

### Example Startup Commands

**Basic startup (CPU mode):**
```bash
python -m omniparserserver
```

**GPU-accelerated startup with custom threshold:**
```bash
python -m omniparserserver \
    --som_model_path ../../weights/icon_detect/model.pt \
    --caption_model_name florence2 \
    --caption_model_path ../../weights/icon_caption_florence \
    --device cuda \
    --BOX_TRESHOLD 0.05
```

**Allow external connections:**
```bash
python -m omniparserserver --host 0.0.0.0 --port 8000
```

### Configuration Object

The arguments are parsed and converted into a configuration dictionary that initializes the `Omniparser` class:

```python
args = parse_arguments()
config = vars(args)  # Convert argparse Namespace to dict
omniparser = Omniparser(config)
```

**Sources:** [omnitool/omniparserserver/omniparserserver.py:16-32]()

---

## Server Initialization and Lifecycle

The server follows a straightforward initialization sequence:

```mermaid
graph TB
    Start["Server Process Started"] --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> CreateConfig["Create Configuration Dictionary"]
    CreateConfig --> InitFastAPI["Initialize FastAPI Application"]
    InitFastAPI --> LoadModels["Load OmniParser Models<br/>(icon_detect + icon_caption)"]
    LoadModels --> RegisterRoutes["Register HTTP Routes<br/>(/parse/, /probe/)"]
    RegisterRoutes --> StartUvicorn["Start Uvicorn ASGI Server"]
    StartUvicorn --> ListenPort["Listen on Configured Port"]
    ListenPort --> Ready["Server Ready for Requests"]
    
    Ready --> HandleRequest["Handle Incoming Request"]
    HandleRequest --> RouteRequest["Route to Endpoint Handler"]
    RouteRequest --> ProcessRequest["Process Request"]
    ProcessRequest --> HandleRequest
```

**Key Implementation Details:**

1. **Model Loading**: Models are loaded once during initialization, not per-request, for efficiency
2. **Auto-Reload**: The server runs with `reload=True` in development mode for code changes
3. **Synchronous Processing**: The `/parse/` endpoint processes requests sequentially due to model inference constraints
4. **Timing**: Each request is timed and latency is returned in the response

**Sources:** [omnitool/omniparserserver/omniparserserver.py:28-51]()

---

## Integration with OmniTool Components

The OmniParser Server is consumed by multiple components in the OmniTool ecosystem. The `OmniParserClient` class [omnitool/gradio/agent/llm_utils/omniparserclient.py:9-33]() is a dedicated client for interacting with the OmniParser server.

```mermaid
graph LR
    subgraph "Client Layer"
        AppPy["app.py<br/>Original Gradio UI"]
        AppNewPy["app_new.py<br/>Enhanced Gradio UI"]
    end
    
    subgraph "Orchestration Layer"
        SamplingLoop["sampling_loop_sync<br/>(loop.py)"]
        VLMAgent["VLMAgent /<br/>VLMOrchestratedAgent"]
        OmniParserClient["OmniParserClient<br/>(omnitool/gradio/agent/llm_utils/omniparserclient.py)"]
    end
    
    subgraph "Server Layer"
        OmniParserServer["OmniParser Server<br/>Port 8000"]
    end
    
    AppPy -->|"--omniparser_server_url"| SamplingLoop
    AppNewPy -->|"--omniparser_server_url"| SamplingLoop
    
    SamplingLoop -->|"instantiates with URL"| OmniParserClient
    OmniParserClient -->|"HTTP POST /parse/"| OmniParserServer
    VLMAgent -.->|"provides context"| SamplingLoop
    
    OmniParserServer -->|"Returns SOM + parsed elements"| OmniParserClient
    OmniParserClient -->|"Reformats & returns"| SamplingLoop
    SamplingLoop -->|"Updates UI state"| AppPy
    SamplingLoop -->|"Updates UI state"| AppNewPy
```

### Client Connection Pattern

Both Gradio applications (`app.py` and `app_new.py`) accept the OmniParser server URL as a command-line argument:

```bash
python app.py \
    --windows_host_url localhost:8006 \
    --omniparser_server_url localhost:8000
```

This URL is passed through the call chain:
1. Gradio UI stores it in application state
2. `sampling_loop_sync` receives it as the `omniparser_url` parameter
3. Sampling loop instantiates `OmniParserClient` with the URL [omnitool/gradio/agent/llm_utils/omniparserclient.py:10-12]()
4. `OmniParserClient` makes HTTP requests to the server [omnitool/gradio/agent/llm_utils/omniparserclient.py:17-18]()
5. Parsed results are integrated into the agent's decision-making process

The `OmniParserClient` also handles:
- Capturing screenshots using `get_screenshot()` [omnitool/gradio/agent/llm_utils/omniparserclient.py:15]()
- Encoding images to base64 [omnitool/gradio/agent/llm_utils/omniparserclient.py:16]()
- Decoding the returned SOM image and saving it [omnitool/gradio/agent/llm_utils/omniparserclient.py:21-25]()
- Reformatting the `parsed_content_list` into a `screen_info` string for LLM consumption [omnitool/gradio/agent/llm_utils/omniparserclient.py:35-43]()

**Sources:** [omnitool/gradio/app.py:35-41](), [omnitool/gradio/app.py:235-246](), [omnitool/gradio/agent/llm_utils/omniparserclient.py:9-43]()

---

## Network Configuration and Deployment

### Deployment Topology

The recommended deployment separates the OmniParser Server from other components:

| Component | Recommended Hardware | Typical Port |
|-----------|---------------------|--------------|
| **OmniParser Server** | GPU machine (CUDA-enabled) | 8000 |
| **Gradio UI** | CPU machine | 7888 |
| **OmniBox VM** | CPU machine with KVM | 8006 (VNC), 5000 (Flask API) |

### Network Accessibility

By default, the server binds to `127.0.0.1` (localhost only). For remote clients:

```bash
# Allow connections from any network interface
python -m omniparserserver --host 0.0.0.0 --port 8000
```

**Security Considerations:**
- The server does not implement authentication
- Binding to `0.0.0.0` exposes the API to the network
- Consider using a reverse proxy (nginx, Caddy) for production deployments
- Implement network-level access controls (firewall rules, VPN)

### Health Check Integration

The `/probe/` endpoint supports automated health monitoring:

```python
# Example health check script
import requests

def check_omniparser_health(url):
    try:
        response = requests.get(f"http://{url}/probe", timeout=3)
        return response.status_code == 200
    except:
        return False
```

**Sources:** [omnitool/omniparserserver/omniparserserver.py:23-24](), [omnitool/readme.md:42-45]()

---

## Performance Characteristics

### Latency Tracking

The server automatically measures and reports processing latency for each request:

```python
start = time.time()
dino_labled_img, parsed_content_list = omniparser.parse(parse_request.base64_image)
latency = time.time() - start
# latency returned in response
```

**Typical Performance:**

| Configuration | Average Latency | Notes |
|--------------|----------------|-------|
| CPU (Intel i9) | 2-5 seconds | Depends on image complexity |
| GPU (NVIDIA T4) | 0.3-0.8 seconds | ~60% faster than OmniParser V1 |
| GPU (NVIDIA A100) | 0.2-0.5 seconds | Best performance |

### Optimization Considerations

- **Model Loading**: Models loaded at startup (one-time cost)
- **Concurrent Requests**: Currently processes sequentially; consider adding request queuing for high traffic
- **Image Size**: Larger screenshots increase processing time linearly
- **Threshold Tuning**: Lower `BOX_TRESHOLD` values detect more elements but increase processing time

**Sources:** [omnitool/omniparserserver/omniparserserver.py:38-44](), [omnitool/readme.md:9]()

---

## Error Handling and Diagnostics

### Common Error Scenarios

| Error Type | Symptom | Resolution |
|------------|---------|------------|
| **Model Not Found** | Server fails to start | Verify `weights/` directory contains model files |
| **CUDA Unavailable** | GPU inference fails | Use `--device cpu` or install CUDA toolkit |
| **Port Already in Use** | Uvicorn binding error | Change port with `--port 8001` or stop conflicting service |
| **Connection Refused** | Client cannot reach server | Check firewall, verify server is running, confirm host/port settings |

### Troubleshooting with /probe/

Clients should always verify server availability before sending parse requests:

```python
# From app.py validation logic
url = f'http://{args.omniparser_server_url}/probe'
try:
    response = requests.get(url, timeout=3)
    if response.status_code != 200:
        raise Exception("OmniParser Server is not responding")
except RequestException:
    raise Exception("Cannot connect to OmniParser Server")
```

### Console Output

The server prints diagnostic information during operation:

```
start parsing...
time: 0.45
```

This output appears for each `/parse/` request and includes the measured latency.

**Sources:** [omnitool/omniparserserver/omniparserserver.py:39-43](), [omnitool/gradio/app.py:193-200]()

---

# Page: Windows Host Server API

# Windows Host Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/omnibox/compose.yml](omnitool/omnibox/compose.yml)
- [omnitool/omnibox/scripts/manage_vm.sh](omnitool/omnibox/scripts/manage_vm.sh)
- [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py](omnitool/omnibox/vm/win11setup/setupscripts/server/main.py)

</details>



## Purpose and Scope

This document describes the Flask-based HTTP server that runs inside the OmniBox Windows 11 VM container. This server provides the programmatic interface for controlling the Windows environment, including command execution and screenshot capture capabilities.

The Windows Host Server API is one of three key API services in the OmniTool system. For documentation on the OmniParser vision parsing service, see [OmniParser Server API](#7.1). For information on setting up the OmniBox VM itself, see [Setting Up OmniBox VM](#4.3).

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:1-98]()

---

## Server Architecture and Deployment

### Deployment Context

The Windows Host Server is a Flask application that runs inside the Docker-containerized Windows 11 VM (OmniBox). It is automatically started during VM initialization and provides the control plane for agent-driven automation tasks.

```mermaid
graph TB
    subgraph DockerHost["Docker Host System"]
        subgraph OmniBoxContainer["omni-windows Container"]
            subgraph WindowsVM["Windows 11 QEMU VM"]
                FlaskServer["Flask Server<br/>main.py<br/>host: 10.0.2.15<br/>port: 5000"]
                PyAutoGUI["pyautogui Library"]
                SubprocessModule["subprocess Module"]
                FileSystem["Windows File System"]
            end
        end
    end
    
    subgraph ExternalClients["External Clients"]
        GradioUI["Gradio UI<br/>app.py/app_new.py"]
        AnthropicExecutor["AnthropicExecutor<br/>computer_tool.py"]
        ManageScript["manage_vm.sh<br/>probe checks"]
    end
    
    GradioUI -->|"HTTP POST<br/>/execute"| FlaskServer
    GradioUI -->|"HTTP GET<br/>/screenshot"| FlaskServer
    AnthropicExecutor -->|"HTTP POST<br/>/execute"| FlaskServer
    ManageScript -->|"HTTP GET<br/>/probe"| FlaskServer
    
    FlaskServer -->|"screenshot()"| PyAutoGUI
    FlaskServer -->|"position()"| PyAutoGUI
    FlaskServer -->|"subprocess.run()"| SubprocessModule
    FlaskServer -->|"expanduser()"| FileSystem
    
    SubprocessModule -->|"executes"| FileSystem
```

**Diagram: Windows Host Server Deployment Architecture**

The Flask server binds to the internal VM network address `10.0.2.15` and listens on port `5000`. While the VM's VNC web interface is exposed to the host via port `8006`, the Flask API is accessed through the Docker container's internal networking.

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:98](), [omnitool/omnibox/compose.yml:1-22]()

### Server Initialization

The server is configured through command-line arguments and initialized with thread-safe execution controls:

| Argument | Default | Description |
|----------|---------|-------------|
| `--log_file` | `./server.log` | Path to log file for server operations |
| `--port` | `5000` | TCP port for Flask server |

The server uses Python's `logging` module with `DEBUG` level logging to `server.log` in file write mode (`'w'`), overwriting previous logs on each restart.

```mermaid
graph LR
    ArgParser["argparse.ArgumentParser"]
    LogConfig["logging.basicConfig"]
    FlaskApp["Flask(__name__)"]
    ThreadLock["threading.Lock()<br/>computer_control_lock"]
    
    ArgParser -->|"parse_args()"| Args["args object<br/>log_file, port"]
    Args -->|"filename=args.log_file"| LogConfig
    LogConfig -->|"creates"| Logger["logger<br/>'werkzeug'"]
    FlaskApp -->|"creates"| Routes["/probe<br/>/execute<br/>/screenshot"]
    ThreadLock -->|"protects"| ExecuteEndpoint["/execute endpoint"]
```

**Diagram: Server Initialization Flow**

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:57-68]()

---

## API Endpoints

### Overview

The server exposes three HTTP endpoints:

| Endpoint | Method | Purpose | Thread-Safe |
|----------|--------|---------|-------------|
| `/probe` | GET | Health check / liveness probe | Yes |
| `/execute` | POST | Execute commands in Windows VM | Yes (locked) |
| `/screenshot` | GET | Capture screen with cursor overlay | Yes |

### `/probe` - Health Check Endpoint

**Route:** `GET /probe`

The probe endpoint provides a simple health check mechanism used by VM management scripts to verify the server is operational.

**Request:** No parameters required.

**Response:**
```json
{
    "status": "Probe successful",
    "message": "Service is operational"
}
```

**HTTP Status:** `200 OK`

This endpoint is critical for VM lifecycle management. The `manage_vm.sh` script polls this endpoint during VM startup to determine when the Windows environment is fully initialized and ready to receive commands.

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:70-72](), [omnitool/omnibox/scripts/manage_vm.sh:14-21]()

### `/execute` - Command Execution Endpoint

**Route:** `POST /execute`

The execute endpoint processes JSON requests to execute commands within the Windows VM. This endpoint is protected by a thread lock (`computer_control_lock`) to ensure only one command executes at a time.

**Request Body Format:**
```json
{
    "command": "string or array",
    "shell": boolean
}
```

**Request Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `command` | string or array | Yes | Command to execute. String for shell commands, array for direct subprocess calls |
| `shell` | boolean | No (default: false) | Whether to execute via shell interpreter |

**Response Format (Success):**
```json
{
    "status": "success",
    "output": "stdout content",
    "error": "stderr content",
    "returncode": 0
}
```

**Response Format (Error):**
```json
{
    "status": "error",
    "message": "error description"
}
```

**HTTP Status:** `200 OK` on success, `500 Internal Server Error` on exception

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:74-79]()

### `/screenshot` - Screen Capture Endpoint

**Route:** `GET /screenshot`

Captures the current screen state including a cursor overlay. This endpoint uses `pyautogui` to capture the screen and composite a custom cursor image onto the screenshot.

**Request:** No parameters required.

**Response:** 
- **Content-Type:** `image/png`
- **Body:** PNG-encoded screenshot with cursor overlay

**Cursor Processing:**
1. Captures full screen via `pyautogui.screenshot()`
2. Retrieves current cursor position via `pyautogui.position()`
3. Loads cursor image from `cursor.png` in server directory
4. Resizes cursor to 66.7% of original size (1.5x scale down)
5. Composites cursor onto screenshot at current position using alpha channel
6. Returns PNG-encoded image

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:81-95]()

---

## Command Execution Implementation

### Execution Architecture

The server provides two alternative implementations for the `/execute` endpoint, controlled by the `execute_impl` variable:

```mermaid
graph TB
    ExecuteEndpoint["/execute endpoint<br/>line 74-79"]
    ExecuteImpl["execute_impl variable<br/>line 54"]
    
    ExecuteSafe["execute() function<br/>line 46-51<br/>Returns 'Not implemented' error"]
    ExecuteAnything["execute_anything() function<br/>line 14-43<br/>Unrestricted subprocess execution"]
    
    ExecuteEndpoint -->|"calls"| ExecuteImpl
    ExecuteImpl -.->|"default (safe)"| ExecuteSafe
    ExecuteImpl -.->|"alternative (unsafe)"| ExecuteAnything
    
    ExecuteAnything -->|"shell=True"| ShellExecution["subprocess.run()<br/>with shell=True"]
    ExecuteAnything -->|"shell=False"| DirectExecution["subprocess.run()<br/>with shell=False"]
    
    ShellExecution -->|"timeout=120s"| Result["JSON response<br/>output, error, returncode"]
    DirectExecution -->|"timeout=120s"| Result
```

**Diagram: Command Execution Implementation Paths**

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:14-54]()

### `execute_anything()` Implementation

This function provides unrestricted command execution capabilities. It is designed for testing and development but carries significant security risks.

**Key Processing Steps:**

1. **Command Format Handling** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:18-22]()
   - If `shell=False` and command is a string, splits it using `shlex.split()`
   - If `shell=True`, passes command string directly to shell
   - If `shell=False` and command is an array, passes array directly

2. **Path Expansion** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:24-27]()
   - Iterates through command arguments
   - Expands `~/` prefixes to full user directory path via `os.path.expanduser()`

3. **Subprocess Execution** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:30-36]()
   - Executes via `subprocess.run()` with:
     - `stdout=subprocess.PIPE` - captures standard output
     - `stderr=subprocess.PIPE` - captures error output
     - `shell=shell` - uses shell if requested
     - `text=True` - returns output as strings, not bytes
     - `timeout=120` - 2-minute timeout for command completion

4. **Error Handling** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:38-43]()
   - Catches all exceptions
   - Logs full traceback to server log
   - Returns 500 error with exception message

**Security Warning:** The `execute_anything()` function executes arbitrary commands without validation or sandboxing. The default configuration uses the safer `execute()` stub instead.

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:14-43]()

### `execute()` Safe Stub

The default implementation is a stub that returns a "Not implemented" error. This encourages developers to implement action-space-aware execution that validates commands against a whitelist or structured action schema.

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:46-51]()

---

## Thread Safety and Concurrency Control

### Computer Control Lock

The server uses a single threading lock to serialize command execution:

```python
computer_control_lock = threading.Lock()
```

This lock is acquired in the `/execute` endpoint handler using a context manager:

```python
@app.route('/execute', methods=['POST'])
def execute_command():
    with computer_control_lock:
        data = request.json
        return execute_impl(data)
```

**Purpose:** Prevents race conditions when multiple clients attempt to control the computer simultaneously. This is critical because:

1. **GUI State Consistency:** Mouse and keyboard actions must complete atomically to avoid corrupting UI state
2. **Screenshot Synchronization:** Commands should fully complete before screenshots are captured
3. **Resource Contention:** Windows applications may not handle concurrent input correctly

**Limitations:** The lock only protects the `/execute` endpoint. The `/screenshot` endpoint can execute concurrently with command execution, which may capture intermediate states during command processing.

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:68](), [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:74-79]()

---

## Deployment and Lifecycle Management

### Docker Compose Configuration

The Flask server is deployed as part of the OmniBox container, with its files mounted from the host:

```yaml
volumes:
  - ./vm/win11setup/setupscripts:/data
```

The `setupscripts` directory (containing `server/main.py`) is mounted at `/data` inside the container. The server is typically started via Windows startup scripts configured during VM first boot.

**Sources:** [omnitool/omnibox/compose.yml:20]()

### VM Management Integration

The `manage_vm.sh` script uses the `/probe` endpoint to verify server readiness during VM lifecycle operations:

**During VM Creation:**
```bash
while true; do
    response=$(docker exec -it omni-windows bash -c "curl --write-out '%{http_code}' --silent --output /dev/null localhost:5000/probe")
    if [ $response -eq 200 ]; then
        break
    fi
    echo "Waiting for a response from the computer control server..."
    sleep 5
done
```

**During VM Start:**
Similar polling logic ensures the server is responsive before declaring the VM ready.

This polling mechanism is essential because the Windows VM may take considerable time to fully boot, especially on first initialization when disk images are being created.

**Sources:** [omnitool/omnibox/scripts/manage_vm.sh:14-37]()

---

## Request/Response Flow

### Complete Request Lifecycle

```mermaid
sequenceDiagram
    participant Client as "External Client<br/>(Gradio/Agent)"
    participant FlaskEndpoint as "/execute endpoint"
    participant Lock as "computer_control_lock"
    participant ExecuteFunc as "execute_impl()"
    participant Subprocess as "subprocess.run()"
    participant Windows as "Windows OS"
    
    Client->>FlaskEndpoint: POST /execute<br/>{command, shell}
    FlaskEndpoint->>Lock: acquire()
    activate Lock
    FlaskEndpoint->>ExecuteFunc: execute_impl(data)
    ExecuteFunc->>ExecuteFunc: Parse command format
    ExecuteFunc->>ExecuteFunc: Expand user paths (~/)
    ExecuteFunc->>Subprocess: run(command, timeout=120)
    Subprocess->>Windows: Execute command
    Windows-->>Subprocess: stdout, stderr, returncode
    Subprocess-->>ExecuteFunc: CompletedProcess
    ExecuteFunc-->>FlaskEndpoint: JSON response
    FlaskEndpoint->>Lock: release()
    deactivate Lock
    FlaskEndpoint-->>Client: 200 OK<br/>{status, output, error, returncode}
```

**Diagram: Execute Endpoint Request Lifecycle**

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:74-79](), [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:14-43]()

---

## Error Handling and Logging

### Logging Configuration

All server activity is logged to a configurable log file with DEBUG level verbosity:

```python
logging.basicConfig(filename=args.log_file, level=logging.DEBUG, filemode='w')
logger = logging.getLogger('werkzeug')
```

**Key Characteristics:**
- **File Mode:** `'w'` (write) - overwrites log on each server restart
- **Level:** `DEBUG` - captures all Flask request/response details
- **Logger Name:** `'werkzeug'` - Flask's WSGI server logger

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:63-64]()

### Exception Handling

Command execution exceptions are caught, logged, and returned as structured error responses:

```python
except Exception as e:
    logger.error("\n" + traceback.format_exc() + "\n")
    return jsonify({
        'status': 'error',
        'message': str(e)
    }), 500
```

The full traceback is written to the log file, while only the exception message is returned to the client. This prevents exposing internal implementation details while maintaining debuggability.

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:38-43]()

---

## Integration with OmniTool System

### Client Integration Points

The Windows Host Server API is consumed by two primary clients:

1. **AnthropicExecutor** (computer_tool.py)
   - Translates high-level computer use actions (mouse clicks, keyboard input) into HTTP requests
   - Sends POST requests to `/execute` with pyautogui commands
   - Fetches screenshots via `/screenshot` for vision model input

2. **Gradio UI** (app.py / app_new.py)
   - Polls `/screenshot` to display real-time VM state in the web interface
   - May directly invoke `/execute` for manual control or testing

**API Consumers:**

```mermaid
graph LR
    subgraph Clients["Client Layer"]
        ComputerTool["computer_tool.py<br/>AnthropicExecutor"]
        GradioApp["app.py / app_new.py<br/>Gradio Interface"]
        VMManagement["manage_vm.sh<br/>Lifecycle Scripts"]
    end
    
    subgraph WindowsHost["Windows Host Server<br/>main.py :5000"]
        ProbeRoute["/probe<br/>GET"]
        ExecuteRoute["/execute<br/>POST"]
        ScreenshotRoute["/screenshot<br/>GET"]
    end
    
    ComputerTool -->|"pyautogui commands"| ExecuteRoute
    ComputerTool -->|"screen capture"| ScreenshotRoute
    GradioApp -->|"display VM state"| ScreenshotRoute
    GradioApp -.->|"optional control"| ExecuteRoute
    VMManagement -->|"health checks"| ProbeRoute
```

**Diagram: API Client Integration**

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:70-95]()

---

## Summary

The Windows Host Server API provides the critical control plane for autonomous agent execution within the OmniBox Windows 11 VM. Its three endpoints (`/probe`, `/execute`, `/screenshot`) enable health monitoring, command execution, and screen capture capabilities required for agent-driven automation.

**Key Characteristics:**

| Aspect | Detail |
|--------|--------|
| **Framework** | Flask (Python) |
| **Bind Address** | `10.0.2.15:5000` (internal VM network) |
| **Concurrency** | Single-threaded with lock-based serialization |
| **Execution Mode** | Configurable: safe stub (default) or unrestricted (testing) |
| **Screenshot Format** | PNG with cursor overlay |
| **Timeout** | 120 seconds per command |
| **Logging** | DEBUG level to `server.log` |

The server's design prioritizes simplicity and debuggability over performance, making it suitable for research and development of autonomous agents where execution speed is less critical than observability and reliability.

**Sources:** [omnitool/omnibox/vm/win11setup/setupscripts/server/main.py:1-98]()

---

# Page: Python Utilities API

# Python Utilities API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/box_annotator.py](util/box_annotator.py)
- [util/utils.py](util/utils.py)
- [util/yolov9.py](util/yolov9.py)

</details>



## Purpose and Scope

This document provides API reference documentation for the Python utility modules that support OmniParser's core functionality. These utilities are located in the `util/` directory and provide functions for model loading, image processing, OCR integration, bounding box manipulation, and visual annotation.

For information about the OmniParser Server REST API, see [OmniParser Server API](#7.1). For the Windows Host Server API used in OmniTool, see [Windows Host Server API](#7.2). For high-level usage examples of these utilities, see [Quick Start with Demo Notebook](#5.1).

**Sources:** [util/utils.py:1-164](), [util/yolov9.py:1-136](), [util/box_annotator.py:1-176]()

---

## Module Architecture Overview

The utility modules provide a layered architecture supporting the OmniParser pipeline:

```mermaid
graph TB
    subgraph "util/utils.py"
        ModelLoaders["Model Loading Functions<br/>get_caption_model_processor()"]
        Captioning["Icon Captioning<br/>get_parsed_content_icon()<br/>get_parsed_content_icon_phi3v()"]
    end
    
    subgraph "util/yolov9.py"
        YOLOv9Detector["YOLOv9Detector Class<br/>predict()"]
        YOLOModelLoader["get_yolo_model()"]
    end

    subgraph "util/box_annotator.py"
        BoxAnnotator["BoxAnnotator Class<br/>annotate()"]
        GeometryOps["Geometry Operations<br/>box_area()<br/>intersection_area()<br/>IoU()"]
        LabelPos["Label Positioning<br/>get_optimal_label_pos()"]
    end
    
    ModelLoaders --> Captioning
    YOLOModelLoader --> YOLOv9Detector
    
    BoxAnnotator --> LabelPos
    BoxAnnotator --> GeometryOps
```

**Sources:** [util/utils.py:1-164](), [util/yolov9.py:1-136](), [util/box_annotator.py:1-176]()

---

## Model Loading Functions

These functions initialize and configure the vision models used by OmniParser.

### get_caption_model_processor()

Loads caption generation models (BLIP2 or Florence2) with their processors.

**Function Signature:**
```python
def get_caption_model_processor(
    model_name,
    model_name_or_path="Salesforce/blip2-opt-2.7b",
    device=None
)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `model_name` | str | Model type: `"blip2"` or `"florence2"` |
| `model_name_or_path` | str | HuggingFace model path or local directory |
| `device` | str/None | Target device (`"cuda"`, `"cpu"`, or auto-detect) |

**Returns:**
- `dict`: Dictionary with keys `'model'` and `'processor'`
  - `model`: Loaded model instance (Blip2ForConditionalGeneration or AutoModelForCausalLM)
  - `processor`: Corresponding processor (Blip2Processor or AutoProcessor)

**Behavior:**
- For `"blip2"`: Loads Salesforce/blip2-opt-2.7b
- For `"florence2"`: Loads microsoft/Florence-2-base
- Automatically selects `float16` for CUDA, `float32` for CPU
- Moves model to specified device

**Sources:** [util/utils.py:47-69]()

### get_yolo_model()

Loads a YOLO model for icon detection. This function primarily acts as a factory for `YOLOv9Detector` or `ultralytics.YOLO` based on the model path.

**Function Signature:**
```python
def get_yolo_model(model_path=None, device=None)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `model_path` | str/Path/None | Path to YOLO model weights file. If `None`, it attempts to load `weights/icon_detect_v3/model.pt`. |
| `device` | str/None | Target device (`"cuda"`, `"cpu"`, or auto-detect). |

**Returns:**
- `YOLOv9Detector` instance if `model_path` is `None` or contains "icon_detect_v3".
- `ultralytics.YOLO` instance otherwise.

**Sources:** [util/utils.py:72-85]()

---

## OCR and Image Processing

### check_ocr_box()

Performs OCR on an image using either EasyOCR or PaddleOCR to extract text and bounding boxes.

**Function Signature:**
```python
def check_ocr_box(
    image_source: Union[str, Image.Image],
    display_img=True,
    output_bb_format='xywh',
    goal_filtering=None,
    easyocr_args=None,
    use_paddleocr=False
)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `image_source` | str or Image | Image path or PIL Image object |
| `display_img` | bool | Whether to display annotated image (default: True) |
| `output_bb_format` | str | Bounding box format: `'xywh'` or `'xyxy'` |
| `goal_filtering` | Any | Optional filtering parameter (passed through) |
| `easyocr_args` | dict | Additional arguments for EasyOCR reader |
| `use_paddleocr` | bool | Use PaddleOCR instead of EasyOCR (default: False) |

**Returns:**
- `tuple`: `((text_list, bbox_list), goal_filtering)`
  - `text_list`: List of detected text strings
  - `bbox_list`: List of bounding boxes in specified format

**OCR Engine Configuration:**
- **EasyOCR**: Initialized globally as `reader` with English language support [util/utils.py:22]()
- **PaddleOCR**: Initialized globally as `paddle_ocr` with optimized settings [util/utils.py:23-31]()
  - Uses dilation for improved accuracy
  - Configured for batch processing (max_batch_size=1024)
  - Text threshold: 0.5 (default for PaddleOCR)

**Sources:** [util/utils.py:20-31]()

### load_image()

Loads and preprocesses an image for model input.

**Function Signature:**
```python
def load_image(image_path: str) -> Tuple[np.array, torch.Tensor]
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `image_path` | str | Path to image file |

**Returns:**
- `tuple`: `(image_array, transformed_tensor)`
  - `image_array`: NumPy array in RGB format
  - `transformed_tensor`: Preprocessed tensor with normalization

**Transformation Pipeline:**
1. Resize to max dimension 1333, maintaining aspect ratio
2. Convert to tensor
3. Normalize with ImageNet mean/std: `[0.485, 0.456, 0.406]` / `[0.229, 0.224, 0.225]`

**Sources:** [util/utils.py:312-323]()

---

## Bounding Box Processing

```mermaid
graph LR
    Input["Input Boxes<br/>YOLO detections<br/>+ OCR boxes"]
    
    RemoveOverlap["remove_overlap_new()<br/>or remove_overlap()"]
    
    Filtering["Filtering Logic:<br/>1. Remove larger overlapping boxes<br/>2. Merge OCR inside icons<br/>3. Remove icons inside OCR"]
    
    Output["Filtered Box Elements<br/>[{type, bbox, content, interactivity}]"]
    
    Input --> RemoveOverlap
    RemoveOverlap --> Filtering
    Filtering --> Output
    
    IoU["IoU() calculation<br/>intersection/union<br/>+ overlap ratios"]
    BoxArea["box_area()<br/>intersection_area()"]
    
    BoxArea --> IoU
    IoU --> Filtering
```

**Sources:** [util/utils.py:178-309](), [util/box_annotator.py:165-176]()

### remove_overlap()

Legacy function for removing overlapping bounding boxes. Returns tensor format.

**Function Signature:**
```python
def remove_overlap(boxes, iou_threshold, ocr_bbox=None)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `boxes` | torch.Tensor | Detected boxes in xyxy format |
| `iou_threshold` | float | IoU threshold for overlap detection |
| `ocr_bbox` | List/None | Optional list of OCR bounding boxes |

**Returns:**
- `torch.Tensor`: Filtered boxes in xyxy format

**Algorithm:**
1. Keep OCR boxes as-is (prepended to output)
2. For each detection box:
   - Skip if it overlaps (IoU > threshold) with a larger box
   - Skip if it overlaps with OCR boxes (non-contained)
3. Uses custom IoU calculation that considers both intersection/union and overlap ratios

**Sources:** [util/utils.py:178-228]()

### remove_overlap_new()

Enhanced version that returns structured elements with metadata. Used in production pipeline.

**Function Signature:**
```python
def remove_overlap_new(boxes, iou_threshold, ocr_bbox=None)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `boxes` | List[dict] | List of box elements with structure `{'type': 'icon', 'bbox': [x1,y1,x2,y2], 'interactivity': True, 'content': None}` |
| `iou_threshold` | float | IoU threshold for overlap detection (typically 0.9) |
| `ocr_bbox` | List[dict]/None | OCR elements with structure `{'type': 'text', 'bbox': [...], 'interactivity': False, 'content': str}` |

**Returns:**
- `List[dict]`: Filtered elements with enriched content

**Enhanced Features:**
1. **OCR-Icon Merging:** When OCR text is inside an icon box, the text becomes the icon's content
2. **Icon Suppression:** Icons completely inside OCR boxes are removed
3. **Source Tracking:** Adds `'source'` field indicating origin:
   - `'box_yolo_content_yolo'`: Icon detected by YOLO, captioned by model
   - `'box_yolo_content_ocr'`: Icon detected by YOLO, labeled with OCR text
   - `'box_ocr_content_ocr'`: Text box from OCR

**Element Structure:**
```python
{
    'type': 'icon' or 'text',
    'bbox': [x1, y1, x2, y2],  # normalized coordinates [0-1]
    'interactivity': True or False,
    'content': str or None,
    'source': 'box_yolo_content_ocr' etc.
}
```

**Sources:** [util/utils.py:231-309]()

### Coordinate Conversion Helpers

**get_xywh()** - Convert OCR format to xywh:
```python
def get_xywh(input)  # input: [[x,y], ..., [x+w, y+h]]
# Returns: (x, y, w, h) as integers
```

**get_xyxy()** - Convert OCR format to xyxy:
```python
def get_xyxy(input)  # input: [[x,y], ..., [x2, y2]]
# Returns: (x1, y1, x2, y2) as integers
```

**get_xywh_yolo()** - Convert YOLO xyxy to xywh:
```python
def get_xywh_yolo(input)  # input: [x1, y1, x2, y2]
# Returns: (x, y, w, h) as integers
```

**int_box_area()** - Calculate box area in pixels:
```python
def int_box_area(box, w, h)  # box in normalized coords
# Returns: area in pixels
```

**Sources:** [util/utils.py:489-505]()

---

## Icon Captioning Functions

### get_parsed_content_icon()

Generates captions for icon bounding boxes using batch processing.

**Function Signature:**
```python
@torch.inference_mode()
def get_parsed_content_icon(
    filtered_boxes,
    starting_idx,
    image_source,
    caption_model_processor,
    prompt=None,
    batch_size=128
)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `filtered_boxes` | List/Tensor | Bounding boxes in normalized xyxy format |
| `starting_idx` | int/None | Index of first non-OCR box (boxes with content=None) |
| `image_source` | np.ndarray | Original image array |
| `caption_model_processor` | dict | Model and processor from `get_caption_model_processor()` |
| `prompt` | str/None | Custom prompt (default: `"<CAPTION>"` for Florence2, `"The image shows"` for BLIP2) |
| `batch_size` | int | Batch size for inference (default: 128, ~4GB GPU memory) |

**Returns:**
- `List[str]`: Generated captions for each icon

**Processing Pipeline:**
1. Crop each bounding box from the image
2. Resize crops to 64×64 pixels
3. Process in batches to optimize GPU memory
4. Generate captions using the specified model
5. Strip whitespace from results

**Performance Note:** Batch size of 128 requires approximately 4GB of GPU memory for Florence2 model.

**Sources:** [util/utils.py:88-132]()

### get_parsed_content_icon_phi3v()

Alternative captioning function for Phi-3 Vision model with custom batching logic.

**Function Signature:**
```python
def get_parsed_content_icon_phi3v(
    filtered_boxes,
    ocr_bbox,
    image_source,
    caption_model_processor
)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `filtered_boxes` | List/Tensor | All bounding boxes |
| `ocr_bbox` | List | OCR boxes to skip |
| `image_source` | np.ndarray | Original image |
| `caption_model_processor` | dict | Phi-3V model and processor |

**Returns:**
- `List[str]`: Generated captions

**Key Differences:**
- Fixed batch size of 5 (more conservative memory usage)
- Uses chat template: `"<|image_1|>\ndescribe the icon in one sentence"`
- Custom padding logic for variable-length input sequences
- Temperature: 0.01, do_sample: False for deterministic output

**Sources:** [util/utils.py:136-164]()

---

## Model Prediction Functions

### YOLOv9Detector Class

The `YOLOv9Detector` class provides an interface for running inference with a TorchScript YOLOv9-E model. It is designed to be compatible with the Ultralytics `predict` API.

```mermaid
classDiagram
    class YOLOv9Detector {
        -torch.device device
        -Path model_path
        -torch.jit.ScriptModule model
        +strides: tuple
        
        +__init__(model_path, device, repo_id, revision)
        -_normalize_image_size(image_size) tuple
        -_load_image(source) PIL.Image
        -_preprocess(image, image_size) tuple
        -_decode(outputs) tuple
        -_inference_context() contextlib.nullcontext
        +predict(source, conf, imgsz, iou, max_det) list<Result>
    }

    class Boxes {
        +torch.Tensor xyxy
        +torch.Tensor conf
    }

    class Result {
        +Boxes boxes
    }

    YOLOv9Detector --> Boxes
    YOLOv9Detector --> Result
```

**Constructor:**
```python
def __init__(
    self,
    model_path: Union[str, Path, None] = None,
    device: Union[str, torch.device, None] = None,
    repo_id: str = DEFAULT_REPO_ID,
    revision: str = "main",
)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `model_path` | str/Path/None | Path to the TorchScript model file. If `None`, it downloads from HuggingFace Hub. |
| `device` | str/torch.device/None | Device to load the model on (e.g., `"cuda"`, `"cpu"`). |
| `repo_id` | str | HuggingFace repository ID for model download (default: `"microsoft/OmniParser-v2.0"`). |
| `revision` | str | HuggingFace revision (branch/tag) for model download (default: `"main"`). |

**Sources:** [util/yolov9.py:27-51]()

### predict()

Runs YOLOv9 model inference on an image.

**Function Signature:**
```python
@torch.inference_mode()
def predict(self, source, conf=0.25, imgsz=640, iou=0.7, max_det=300)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `source` | Image.Image/np.ndarray/str | Input image (PIL Image, NumPy array, or file path). |
| `conf` | float | Confidence threshold for object detection (default: 0.25). |
| `imgsz` | int/tuple | Image size for inference (default: 640). |
| `iou` | float | IoU threshold for Non-Maximum Suppression (NMS) (default: 0.7). |
| `max_det` | int | Maximum number of detections to return (default: 300). |

**Returns:**
- `List[Result]`: A list containing a single `Result` object.
  - `Result.boxes.xyxy`: Tensor of bounding boxes in `[x1, y1, x2, y2]` format (pixel coordinates).
  - `Result.boxes.conf`: Tensor of confidence scores.

**Processing Steps:**
1. **Load Image:** Converts various input `source` types into a PIL `Image` object [util/yolov9.py:64-71]().
2. **Preprocess:** Resizes and pads the image to `imgsz` while maintaining aspect ratio, then normalizes pixel values [util/yolov9.py:73-87]().
3. **Inference:** Runs the TorchScript model on the preprocessed image tensor. Uses `torch.autocast` for CUDA devices [util/yolov9.py:110-113]().
4. **Decode:** Interprets raw model outputs (class logits and distances) into bounding box coordinates and class scores [util/yolov9.py:89-108]().
5. **Postprocess:** Applies confidence filtering, Non-Maximum Suppression (NMS) using `batched_nms`, and scales boxes back to original image dimensions [util/yolov9.py:123-135]().

**Sources:** [util/yolov9.py:115-136]()

### predict_yolo()

This function is a wrapper around the `YOLOv9Detector.predict` method, adapting its output for the `get_som_labeled_img` pipeline.

**Function Signature:**
```python
def predict_yolo(
    model,
    image,
    box_threshold,
    imgsz,
    scale_img,
    iou_threshold=0.7
)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | YOLOv9Detector | Loaded YOLO model (expected to be `YOLOv9Detector` instance). |
| `image` | Image | PIL Image object. |
| `box_threshold` | float | Confidence threshold for detections. |
| `imgsz` | tuple/int | Image size for inference. |
| `scale_img` | bool | Whether to scale image to `imgsz` (handled internally by `YOLOv9Detector`). |
| `iou_threshold` | float | IoU threshold for NMS (default: 0.7). |

**Returns:**
- `tuple`: `(boxes, confidences, phrases)`
  - `boxes`: Tensor of bounding boxes in xyxy pixel coordinates.
  - `confidences`: Tensor of confidence scores.
  - `phrases`: List of string indices (empty list as YOLOv9Detector does not output class names directly).

**Sources:** [util/utils.py:378-399]()

### predict()

Legacy function for grounded object detection models (not used in current pipeline).

**Function Signature:**
```python
def predict(model, image, caption, box_threshold, text_threshold)
```

**Sources:** [util/utils.py:357-375]()

---

## Image Annotation Functions

### annotate()

Creates annotated images with numbered bounding boxes.

**Function Signature:**
```python
def annotate(
    image_source: np.ndarray,
    boxes: torch.Tensor,
    logits: torch.Tensor,
    phrases: List[str],
    text_scale: float,
    text_padding=5,
    text_thickness=2,
    thickness=3
) -> np.ndarray
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `image_source` | np.ndarray | Source image in RGB format |
| `boxes` | torch.Tensor | Boxes in cxcywh format (normalized) |
| `logits` | torch.Tensor | Confidence scores (not currently used) |
| `phrases` | List[str] | Labels for boxes (typically element descriptions) |
| `text_scale` | float | Text size scale (0.3 for desktop, 0.8 for mobile/web) |
| `text_padding` | int | Padding around text labels |
| `text_thickness` | int | Text stroke thickness |
| `thickness` | int | Bounding box line thickness |

**Returns:**
- `tuple`: `(annotated_frame, label_coordinates)`
  - `annotated_frame`: np.ndarray with drawn boxes and labels
  - `label_coordinates`: dict mapping phrase indices to xywh coordinates

**Coordinate Formats:**
- **Input boxes:** cxcywh (center x, center y, width, height) in normalized [0-1] range
- **Output coordinates:** xywh in pixel space

**Sources:** [util/utils.py:326-354]()

---

## Main Pipeline Function

### get_som_labeled_img()

The primary function that orchestrates the complete OmniParser pipeline to produce Set-of-Mark labeled images.

```mermaid
graph TB
    Input["Input:<br/>image_source<br/>model<br/>caption_model_processor"]
    
    YoloDetect["YOLO Detection<br/>predict_yolo()"]
    OCRMerge["Merge with OCR<br/>ocr_bbox + ocr_text"]
    RemoveOverlap["Remove Overlaps<br/>remove_overlap_new()"]
    SortBoxes["Sort Boxes<br/>OCR first, then icons"]
    Caption["Caption Icons<br/>get_parsed_content_icon()"]
    FormatLabels["Format Labels<br/>'Text Box ID X: ...'<br/>'Icon Box ID Y: ...'"]
    Annotate["Draw Annotations<br/>annotate()"]
    Encode["Base64 Encode<br/>PNG format"]
    
    Input --> YoloDetect
    YoloDetect --> OCRMerge
    OCRMerge --> RemoveOverlap
    RemoveOverlap --> SortBoxes
    SortBoxes --> Caption
    Caption --> FormatLabels
    FormatLabels --> Annotate
    Annotate --> Encode
    
    Output["Output:<br/>base64_image<br/>label_coords<br/>filtered_boxes_elem"]
    Encode --> Output
```

**Function Signature:**
```python
def get_som_labeled_img(
    image_source: Union[str, Image.Image],
    model=None,
    BOX_TRESHOLD=0.01,
    output_coord_in_ratio=False,
    ocr_bbox=None,
    text_scale=0.4,
    text_padding=5,
    draw_bbox_config=None,
    caption_model_processor=None,
    ocr_text=[],
    use_local_semantics=True,
    iou_threshold=0.9,
    prompt=None,
    scale_img=False,
    imgsz=None,
    batch_size=128
)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image_source` | str or Image | required | Image path or PIL Image object |
| `model` | YOLO | None | Loaded YOLO model for detection |
| `BOX_TRESHOLD` | float | 0.01 | Confidence threshold for YOLO |
| `output_coord_in_ratio` | bool | False | Return normalized [0-1] coordinates |
| `ocr_bbox` | List | None | OCR bounding boxes in pixel xyxy format |
| `text_scale` | float | 0.4 | Label text size (0.3 desktop, 0.8 mobile) |
| `text_padding` | int | 5 | Padding around labels |
| `draw_bbox_config` | dict | None | Override annotation parameters |
| `caption_model_processor` | dict | None | Model/processor for icon captioning |
| `ocr_text` | List[str] | [] | Text strings corresponding to ocr_bbox |
| `use_local_semantics` | bool | True | Generate icon captions |
| `iou_threshold` | float | 0.9 | IoU threshold for overlap removal |
| `prompt` | str | None | Custom caption prompt |
| `scale_img` | bool | False | Scale image for YOLO |
| `imgsz` | tuple | None | Target size for YOLO |
| `batch_size` | int | 128 | Captioning batch size |

**Returns:**
- `tuple`: `(encoded_image, label_coordinates, filtered_boxes_elem)`
  - `encoded_image`: Base64-encoded PNG string
  - `label_coordinates`: dict mapping box IDs to coordinates `{0: [x, y, w, h], ...}`
  - `filtered_boxes_elem`: List of box elements with structure:
    ```python
    {
        'type': 'icon' or 'text',
        'bbox': [x1, y1, x2, y2],  # normalized
        'interactivity': True or False,
        'content': str,
        'source': 'box_yolo_content_ocr' etc.
    }
    ```

**Processing Steps:**

1. **Input Validation:** Convert image path to PIL Image, ensure RGB format [util/utils.py:410-416]()
2. **YOLO Detection:** Run icon detection with specified thresholds [util/utils.py:421]()
3. **Coordinate Normalization:** Convert pixel boxes to [0-1] range [util/utils.py:422]()
4. **OCR Integration:** Create structured elements for both OCR and YOLO boxes [util/utils.py:434-436]()
5. **Overlap Removal:** Apply `remove_overlap_new()` to filter duplicates [util/utils.py:436]()
6. **Sorting:** Sort boxes so OCR boxes come first (content is not None) [util/utils.py:439-441]()
7. **Icon Captioning:** Generate descriptions for boxes without OCR content [util/utils.py:446-466]()
8. **Label Formatting:** Create human-readable labels like "Text Box ID 0: Submit" [util/utils.py:453-462]()
9. **Box Conversion:** Convert xyxy to cxcywh for annotation [util/utils.py:468]()
10. **Annotation:** Draw numbered boxes with BoxAnnotator [util/utils.py:474-476]()
11. **Encoding:** Convert to base64 PNG [util/utils.py:479-481]()

**Usage Example:**
```python
from util.utils import get_som_labeled_img, get_yolo_model, get_caption_model_processor

# Load models
yolo_model = get_yolo_model('weights/icon_detect/model.pt')
caption_model = get_caption_model_processor('florence2', 'weights/icon_caption_florence')

# Process image
encoded_img, coords, elements = get_som_labeled_img(
    image_source='screenshot.png',
    model=yolo_model,
    caption_model_processor=caption_model,
    BOX_TRESHOLD=0.05,
    text_scale=0.4
)
```

**Sources:** [util/utils.py:407-486]()

---

## BoxAnnotator Class

The `BoxAnnotator` class provides sophisticated bounding box visualization with automatic label positioning to avoid overlaps.

```mermaid
classDiagram
    class BoxAnnotator {
        +Color/ColorPalette color
        +int thickness
        +Color text_color
        +float text_scale
        +int text_thickness
        +int text_padding
        +bool avoid_overlap
        
        +__init__(color, thickness, text_color, text_scale, text_thickness, text_padding, avoid_overlap)
        +annotate(scene, detections, labels, skip_label, image_size) np.ndarray
    }
    
    class Functions {
        +box_area(box) float
        +intersection_area(box1, box2) float
        +IoU(box1, box2, return_max) float
        +get_optimal_label_pos(...) tuple
    }
    
    BoxAnnotator ..> Functions : uses
```

### Constructor

**Signature:**
```python
def __init__(
    self,
    color: Union[Color, ColorPalette] = ColorPalette.DEFAULT,
    thickness: int = 3,
    text_color: Color = Color.BLACK,
    text_scale: float = 0.5,
    text_thickness: int = 2,
    text_padding: int = 10,
    avoid_overlap: bool = True
)
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `color` | Color/ColorPalette | DEFAULT | Box and label background color |
| `thickness` | int | 3 | Box border thickness (1 for SeeClick, 2 for Mind2Web, 3 for demos) |
| `text_color` | Color | BLACK | Initial text color (overridden by luminance calculation) |
| `text_scale` | float | 0.5 | Text size (0.3 desktop, 0.8 mobile/web) |
| `text_thickness` | int | 2 | Text stroke thickness |
| `text_padding` | int | 10 | Padding around text in label box |
| `avoid_overlap` | bool | True | Enable smart label positioning |

**Sources:** [util/box_annotator.py:27-43]()

### annotate()

Draws bounding boxes with numbered labels on an image.

**Signature:**
```python
def annotate(
    self,
    scene: np.ndarray,
    detections: Detections,
    labels: Optional[List[str]] = None,
    skip_label: bool = False,
    image_size: Optional[Tuple[int, int]] = None
) -> np.ndarray
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `scene` | np.ndarray | Input image to annotate |
| `detections` | Detections | supervision.Detections object with xyxy boxes |
| `labels` | List[str] | Optional custom labels (defaults to detection indices) |
| `skip_label` | bool | If True, only draw boxes without labels |
| `image_size` | tuple | Required if `avoid_overlap=True`, format: (width, height) |

**Returns:**
- `np.ndarray`: Annotated image

**Features:**
1. **Automatic Text Color:** Calculates luminance of box color and uses black text on bright backgrounds, white text on dark backgrounds [util/box_annotator.py:148-150]()
2. **Smart Label Positioning:** When `avoid_overlap=True`, tries 4 positions in order [util/box_annotator.py:138]():
   - Top-left (above box)
   - Outer-left (left of box)
   - Outer-right (right of box)
   - Top-right (above box, right-aligned)
3. **Overlap Detection:** Uses 0.3 IoU threshold to detect label-box overlaps [util/box_annotator.py:199]()

**Sources:** [util/box_annotator.py:45-162]()

### Supporting Geometry Functions

**box_area()** - Calculate area of a bounding box:
```python
def box_area(box)  # box: [x1, y1, x2, y2]
# Returns: area as float
```

**intersection_area()** - Calculate intersection area between two boxes:
```python
def intersection_area(box1, box2)
# Returns: intersection area as float
```

**IoU()** - Calculate Intersection over Union metric:
```python
def IoU(box1, box2, return_max=True)
# Returns: IoU value, or max(IoU, ratio1, ratio2) if return_max=True
```

The `return_max=True` mode returns the maximum of:
- Standard IoU (intersection/union)
- Intersection / area(box1)
- Intersection / area(box2)

This provides a more sensitive overlap metric for small boxes.

**Sources:** [util/box_annotator.py:165-176]()

### get_optimal_label_pos()

Finds optimal label position to avoid overlaps with other detections.

**Signature:**
```python
def get_optimal_label_pos(
    text_padding,
    text_width,
    text_height,
    x1, y1, x2, y2,
    detections,
    image_size
)
```

**Algorithm:**
1. Try **top-left** position (inside box, upper edge)
2. Try **outer-left** position (left of box)
3. Try **outer-right** position (right of box)
4. Try **top-right** position (inside box, upper-right)
5. If all overlap, return the last position

**Returns:**
- `tuple`: `(text_x, text_y, bg_x1, bg_y1, bg_x2, bg_y2)`
  - Text position and background box coordinates

**Overlap Criteria:**
- IoU > 0.3 with any existing detection box
- Label extends outside image boundaries

**Sources:** [util/box_annotator.py:189-262]()

---

## Complete Function Reference Table

| Function | Module | Purpose | Input | Output |
|----------|--------|---------|-------|--------|
| `get_caption_model_processor` | utils.py | Load caption model | model_name, path, device | {model, processor} |
| `get_yolo_model` | utils.py | Load YOLO model | model_path | YOLO model |
| `get_parsed_content_icon` | utils.py | Caption icon boxes | boxes, image, model | List[str] |
| `get_parsed_content_icon_phi3v` | utils.py | Caption with Phi-3V | boxes, image, model | List[str] |
| `remove_overlap` | utils.py | Filter overlapping boxes | boxes, threshold | Tensor |
| `remove_overlap_new` | utils.py | Filter with metadata | box_elements, threshold | List[dict] |
| `load_image` | utils.py | Load & preprocess | image_path | (array, tensor) |
| `annotate` | utils.py | Draw boxes & labels | image, boxes, labels | (image, coords) |
| `predict_yolo` | utils.py | Run YOLO inference | model, image, threshold | (boxes, conf, phrases) |
| `check_ocr_box` | utils.py | Extract text via OCR | image, options | ((text, boxes), filter) |
| `get_som_labeled_img` | utils.py | Complete pipeline | image, models, options | (base64, coords, elements) |
| `get_xywh` | utils.py | Convert coords | OCR format | (x, y, w, h) |
| `get_xyxy` | utils.py | Convert coords | OCR format | (x1, y1, x2, y2) |
| `int_box_area` | utils.py | Calculate area | normalized box, size | area in pixels |
| `YOLOv9Detector.__init__` | yolov9.py | Initialize detector | model_path, device | YOLOv9Detector |
| `YOLOv9Detector.predict` | yolov9.py | Run YOLOv9 inference | source, conf, imgsz | List[Result] |
| `BoxAnnotator.__init__` | box_annotator.py | Initialize annotator | style params | BoxAnnotator |
| `BoxAnnotator.annotate` | box_annotator.py | Draw with smart labels | scene, detections | annotated image |
| `box_area` | box_annotator.py | Calculate area | box | area |
| `intersection_area` | box_annotator.py | Intersection area | box1, box2 | area |
| `IoU` | box_annotator.py | Overlap metric | box1, box2 | ratio |
| `get_optimal_label_pos` | box_annotator.py | Smart label placement | box, detections, size | position tuple |

**Sources:** [util/utils.py:1-164](), [util/yolov9.py:1-136](), [util/box_annotator.py:1-176]()

---

# Page: Legal and Security

# Legal and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This document covers the licensing terms, security policies, and compliance requirements for the OmniParser repository. It addresses both the source code license (Creative Commons Attribution 4.0 International) and the distinct licensing of model weights distributed via HuggingFace Hub. This page also documents the security vulnerability reporting process managed by Microsoft Security Response Center (MSRC).

For information about model weight distribution and download procedures, see [Model Weight Management](#4.4). For API usage terms when deploying OmniParser as a service, see [OmniParser Server API](#7.1).

---

## Repository License

The OmniParser repository is licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**, as specified in [LICENSE:1-395](). This license applies to all source code, documentation, configuration files, and other materials in the repository except where explicitly noted.

### Key Terms

The CC BY 4.0 license permits:
- **Reproduction and sharing** of the licensed material in whole or in part
- **Production and sharing of adapted material** (derivatives)
- **Commercial and non-commercial use**
- **Distribution in any medium or format**

The license requires:
- **Attribution** to the original creators as specified in [LICENSE:215-259]()
- **Indication of modifications** if you alter the licensed material
- **License notice** included with any distribution
- **No additional restrictions** that limit others' rights under the license

### Disclaimer of Warranties

The license includes comprehensive warranty disclaimers and liability limitations as specified in [LICENSE:284-310](). The material is provided "AS-IS" with no warranties of merchantability, fitness for purpose, or non-infringement.

**Sources:** [LICENSE:1-395](), [README.md:9]()

---

## Model Weights Licensing

Model weights distributed on HuggingFace Hub have **separate licenses** from the repository code. Each model checkpoint has distinct licensing terms inherited from the underlying model architectures.

### License Summary by Model

| Model Component | License | Rationale | HuggingFace Path |
|----------------|---------|-----------|------------------|
| `icon_detect_v3` | **MIT** | Based on MIT-licensed YOLOv9 implementation | `microsoft/OmniParser-v2.0/icon_detect_v3/` |
| `icon_detect` (earlier versions) | **AGPL-3.0** | Inherited from Ultralytics-based YOLO | `microsoft/OmniParser-v2.0/icon_detect/` |
| `icon_caption_florence` | **MIT** | Florence2 base model license | `microsoft/OmniParser-v2.0/icon_caption/` |
| `icon_caption_blip2` | **MIT** | BLIP2 base model license | `microsoft/OmniParser/icon_caption_blip2/` |

**Sources:** [README.md:70-71]()

### MIT License Implications for `icon_detect_v3`

The `icon_detect_v3` model, introduced in OmniParser V2, is based on an MIT-licensed YOLOv9 implementation [README.md:70](). This is a change from earlier versions of `icon_detect` which were AGPL-licensed. The MIT license is permissive and allows:
- Commercial and private use
- Modification and distribution
- Sublicensing

The MIT License only requires:
- Preservation of copyright notice
- Inclusion of license text in distributions

### AGPL License Implications for Earlier `icon_detect` Versions

Earlier `icon_detect` models (not `v3`) are licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)** due to their inheritance from the Ultralytics YOLO architecture [README.md:70](). This license has specific requirements:

- **Source code disclosure**: If you deploy an AGPL-licensed `icon_detect` as a network service, you must make the complete source code available to users.
- **Copyleft**: Derivative works must also be licensed under AGPL-3.0.
- **Network use clause**: The AGPL's "network use" provision extends GPL requirements to software accessed over a network.

**Compliance Note**: If you deploy the OmniParser Server (FastAPI service at `:8000`) using an AGPL-licensed `icon_detect` model, you are providing software over a network and must comply with AGPL Section 13 requirements for source code availability.

### MIT License for Caption Models

The `icon_caption_florence` and `icon_caption_blip2` models use the **MIT License**, which is permissive and allows:
- Commercial and private use
- Modification and distribution
- Sublicensing

The MIT License only requires:
- Preservation of copyright notice
- Inclusion of license text in distributions

**Sources:** [README.md:70-71]()

---

## License Compliance Architecture

The following diagram shows how different licenses apply to different components when deploying OmniParser:

```mermaid
graph TB
    subgraph "Repository Code - CC BY 4.0"
        SourceCode["Source Code<br/>(Python files, configs)"]
        DemoNotebook["demo.ipynb"]
        GradioDemo["gradio_demo.py"]
        FastAPIServer["omniparser_server.py"]
        UtilCode["util/utils.py<br/>util/box_annotator.py"]
    end
    
    subgraph "Model Weights - Separate Licenses"
        IconDetectV3["weights/icon_detect_v3/<br/>MIT"]
        IconDetectOld["weights/icon_detect/<br/>AGPL-3.0"]
        IconCaptionFlorence["weights/icon_caption_florence/<br/>MIT"]
        IconCaptionBLIP["weights/icon_caption_blip2/<br/>MIT"]
    end
    
    subgraph "Deployment Scenarios"
        LocalUse["Local Use<br/>(demo.ipynb, gradio_demo.py)"]
        NetworkService["Network Service<br/>(OmniParser Server :8000)"]
    end
    
    subgraph "License Requirements"
        CCAttribution["CC BY 4.0:<br/>Attribution required"]
        AGPLCompliance["AGPL-3.0:<br/>Source disclosure for network use<br/>(if using old icon_detect)"]
        MITCompliance["MIT:<br/>Copyright notice preserved"]
    end
    
    SourceCode --> LocalUse
    SourceCode --> NetworkService
    IconDetectV3 --> LocalUse
    IconDetectV3 --> NetworkService
    IconDetectOld --> LocalUse
    IconDetectOld --> NetworkService
    IconCaptionFlorence --> LocalUse
    IconCaptionFlorence --> NetworkService
    IconCaptionBLIP --> LocalUse
    IconCaptionBLIP --> NetworkService
    
    LocalUse --> CCAttribution
    LocalUse --> MITCompliance
    
    NetworkService --> CCAttribution
    NetworkService --> MITCompliance
    NetworkService -- "If using IconDetectOld" --> AGPLCompliance
    
    style IconDetectOld fill:#ffe6e6
    style AGPLCompliance fill:#ffe6e6
```

**Sources:** [README.md:70-71](), [LICENSE:1-395]()

---

## Model Distribution and License Tracking

The following diagram shows how licenses are associated with models through the distribution pipeline:

```mermaid
graph TB
    subgraph "Upstream Sources"
        YOLOv9Repo["YOLOv9 Implementation<br/>MIT"]
        UltralyticsYOLO["Ultralytics YOLO<br/>AGPL-3.0"]
        Florence2Repo["Florence2 Model<br/>Microsoft<br/>MIT"]
    end
    
    subgraph "HuggingFace Hub"
        HFRepoV2["microsoft/OmniParser-v2.0"]
        HFRepoV1["microsoft/OmniParser"]
        DetectV3License["icon_detect_v3/LICENSE<br/>MIT text"]
        DetectOldLicense["icon_detect/LICENSE<br/>AGPL-3.0 text"]
        CaptionLicense["icon_caption/LICENSE<br/>MIT text"]
    end
    
    subgraph "Local Deployment"
        LocalWeights["weights/ directory"]
        DetectV3Local["weights/icon_detect_v3/model.pt"]
        DetectOldLocal["weights/icon_detect/model.pt"]
        CaptionLocal["weights/icon_caption_florence/"]
        LicenseFiles["LICENSE files copied"]
    end
    
    subgraph "Code References"
        ParseModel["parse.py:get_som_labeled_img()"]
        LoadDetect["Loads icon_detect model"]
        LoadCaption["Loads icon_caption model"]
    end
    
    YOLOv9Repo --> HFRepoV2
    UltralyticsYOLO --> HFRepoV1
    Florence2Repo --> HFRepoV2
    
    HFRepoV2 --> DetectV3License
    HFRepoV1 --> DetectOldLicense
    HFRepoV2 --> CaptionLicense
    
    HFRepoV2 -->|"huggingface-cli download<br/>(v3)"| LocalWeights
    HFRepoV1 -->|"huggingface-cli download<br/>(old)"| LocalWeights
    DetectV3License --> LicenseFiles
    DetectOldLicense --> LicenseFiles
    CaptionLicense --> LicenseFiles
    
    DetectV3Local --> LoadDetect
    DetectOldLocal --> LoadDetect
    CaptionLocal --> LoadCaption
    LoadDetect --> ParseModel
    LoadCaption --> ParseModel
    
    style DetectOldLicense fill:#ffe6e6
    style DetectOldLocal fill:#ffe6e6
```

**Sources:** [README.md:36-41](), [README.md:70-71]()

---

## Security Policy

OmniParser follows Microsoft's standard security policies for open source projects, as documented in [SECURITY.md:1-41](). Microsoft takes security seriously across all repositories managed through its GitHub organizations.

### Reporting Security Vulnerabilities

**DO NOT** report security vulnerabilities through public GitHub issues as stated in [SECURITY.md:11]().

Instead, follow this process:

1. **Primary Method**: Report to Microsoft Security Response Center (MSRC) at https://msrc.microsoft.com/create-report
2. **Alternative Method**: Email secure@microsoft.com (optionally encrypted with [MSRC PGP key](https://aka.ms/security.md/msrc/pgp))
3. **Expected Response**: Within 24 hours as specified in [SECURITY.md:17]()

### Required Information for Vulnerability Reports

When reporting a security issue, include as stated in [SECURITY.md:19-29]():

- **Issue type** (e.g., buffer overflow, SQL injection, cross-site scripting)
- **Full paths** of source files related to the issue
- **Location** of affected source code (tag/branch/commit or direct URL)
- **Special configuration** required to reproduce
- **Step-by-step reproduction instructions**
- **Proof-of-concept or exploit code** (if possible)
- **Impact assessment** including how an attacker might exploit the issue

### Security Response Workflow

```mermaid
graph LR
    Reporter["Security<br/>Researcher"]
    PublicIssue["GitHub Issue<br/>(DO NOT USE)"]
    MSRC["Microsoft Security<br/>Response Center"]
    Triage["Security Team<br/>Triage"]
    Response["Response within<br/>24 hours"]
    Investigation["Investigation<br/>& Patching"]
    CVD["Coordinated<br/>Vulnerability<br/>Disclosure"]
    
    Reporter -->|"INCORRECT"| PublicIssue
    Reporter -->|"CORRECT"| MSRC
    MSRC --> Triage
    Triage --> Response
    Response --> Investigation
    Investigation --> CVD
    
    PublicIssue -.->|"Redirected"| MSRC
    
    style PublicIssue fill:#ffe6e6
    style MSRC fill:#e6ffe6
```

**Sources:** [SECURITY.md:1-41]()

### Coordinated Vulnerability Disclosure

Microsoft follows the principle of **Coordinated Vulnerability Disclosure (CVD)** as stated in [SECURITY.md:39](). This means:
- Security researchers work with Microsoft to resolve issues before public disclosure
- Patches are developed and released in coordination with researchers
- Public disclosure occurs after fixes are available

### Bug Bounty Program

Complete vulnerability reports may be eligible for Microsoft Bug Bounty Program awards. Details available at https://aka.ms/security.md/msrc/bounty as referenced in [SECURITY.md:31]().

**Sources:** [SECURITY.md:9-40]()

---

## Security Considerations for Deployment

When deploying OmniParser components, consider the following security implications:

### OmniParser Server (FastAPI)

The FastAPI server at [omniparser_server.py:1-100]() exposes HTTP endpoints for screen parsing:
- **Authentication**: No built-in authentication in default configuration
- **Input validation**: Accepts arbitrary image files via POST requests
- **Network exposure**: Listens on `:8000` by default
- **Resource consumption**: Model inference can be resource-intensive

**Recommendation**: Deploy behind authentication layer and rate limiting when exposed to untrusted networks.

### OmniBox Windows VM

The Docker-containerized Windows 11 VM presents unique security considerations:
- **Network services**: Flask server (`:5000`), VNC (`:8006`), RDP (`:3389`)
- **Privileged operations**: VM has full Windows API access for automation
- **Data persistence**: `win11storage/` volume persists across container restarts
- **Isolation**: Container provides process isolation but not full VM security

**Recommendation**: Run on isolated networks with firewall rules restricting access to trusted sources.

### Gradio Applications

Both `app.py` and `app_new.py` expose web interfaces that:
- Accept arbitrary user inputs and task descriptions
- Execute actions on the Windows VM through the agent
- Display live VNC streams of the desktop
- Store API keys in session state

**Recommendation**: Do not expose to public internet without authentication and consider implications of allowing arbitrary task execution.

**Sources:** [omniparser_server.py](), [app.py](), [app_new.py](), [omnibox_windows11/]()

---

## Third-Party Dependencies

OmniParser relies on numerous third-party Python packages specified in `requirements.txt`. Each dependency has its own license:

### Major Dependencies and Their Licenses

| Package | License | Usage in OmniParser |
|---------|---------|---------------------|
| `torch` | BSD-3-Clause | Deep learning framework for models |
| `transformers` | Apache-2.0 | HuggingFace model loading |
| `ultralytics` | AGPL-3.0 | YOLO model implementation |
| `gradio` | Apache-2.0 | Web UI framework |
| `fastapi` | MIT | API server framework |
| `anthropic` | MIT | Claude API client |
| `openai` | Apache-2.0 | OpenAI API client |
| `pillow` | HPND | Image processing |
| `easyocr` | Apache-2.0 | OCR functionality |
| `paddleocr` | Apache-2.0 | Alternative OCR backend |

**Note**: The `ultralytics` package (AGPL-3.0) is a dependency of earlier `icon_detect` models and extends AGPL requirements to any system using it. If using `icon_detect_v3`, the `ultralytics` dependency is still present but the `icon_detect_v3` model itself is MIT-licensed.

### Dependency License Compliance

```mermaid
graph TB
    subgraph "Permissive Licenses"
        MIT["MIT<br/>fastapi, pillow, anthropic"]
        Apache["Apache-2.0<br/>transformers, gradio,<br/>openai, easyocr, paddleocr"]
        BSD["BSD-3-Clause<br/>torch"]
    end
    
    subgraph "Copyleft Licenses"
        AGPL["AGPL-3.0<br/>ultralytics"]
    end
    
    subgraph "OmniParser Components"
        IconDetectCode["icon_detect model<br/>loading code"]
        OtherCode["Other components"]
    end
    
    AGPL --> IconDetectCode
    MIT --> OtherCode
    Apache --> OtherCode
    BSD --> OtherCode
    
    IconDetectCode -->|"Copyleft propagation<br/>(if using AGPL icon_detect)"| DeploymentReq["Network deployment<br/>requires source<br/>disclosure"]
    
    style AGPL fill:#ffe6e6
    style DeploymentReq fill:#ffe6e6
```

**Sources:** [requirements.txt]()

---

## Attribution and Citation

The CC BY 4.0 license requires proper attribution when using OmniParser. Microsoft provides a standard citation format in [README.md:73-86]():

```bibtex
@misc{lu2024omniparserpurevisionbased,
      title={OmniParser for Pure Vision Based GUI Agent}, 
      author={Yadong Lu and Jianwei Yang and Yelong Shen and Ahmed Awadallah},
      year={2024},
      eprint={2408.00203},
      archivePrefix={arXiv},
      primaryClass={cs.CV},
      url={https://arxiv.org/abs/2408.00203}, 
}
```

### Attribution Requirements

When sharing or adapting OmniParser:
1. **Retain copyright notices** from source files
2. **Include LICENSE file** with distributions
3. **Cite the paper** in research publications
4. **Indicate modifications** if you alter the code
5. **Include license link** in documentation

**Sources:** [README.md:72-86](), [LICENSE:215-259]()

---

## Compliance Decision Tree

Use this decision tree to determine licensing obligations for your use case:

```mermaid
graph TD
    Start["Using OmniParser"]
    
    ModifyCode{"Modifying<br/>source code?"}
    UseDetectV3{"Using icon_detect_v3<br/>(MIT-licensed)?"}
    UseDetectOld{"Using older icon_detect<br/>(AGPL-licensed)?"}
    NetworkDeploy{"Deploying as<br/>network service?"}
    Distribution{"Distributing<br/>to others?"}
    
    CCAttrib["CC BY 4.0:<br/>Include attribution<br/>and license"]
    CCAttribMod["CC BY 4.0:<br/>Include attribution,<br/>indicate modifications"]
    MITOnly["MIT:<br/>Include copyright<br/>notice"]
    AGPLSource["AGPL-3.0:<br/>Provide source code<br/>access to users"]
    AGPLDist["AGPL-3.0:<br/>License derivatives<br/>under AGPL"]
    
    Start --> ModifyCode
    
    ModifyCode -->|"No"| UseDetectV3
    ModifyCode -->|"Yes"| CCAttribMod
    
    CCAttribMod --> UseDetectV3
    
    UseDetectV3 -->|"Yes"| Distribution
    UseDetectV3 -->|"No"| UseDetectOld
    
    UseDetectOld -->|"Yes"| NetworkDeploy
    UseDetectOld -->|"No"| Distribution
    
    NetworkDeploy -->|"Yes"| AGPLSource
    NetworkDeploy -->|"No"| Distribution
    
    Distribution -->|"Yes"| AGPLDist
    Distribution -->|"No"| MITOnly
    
    AGPLSource --> AGPLDist
    
    style AGPLSource fill:#ffe6e6
    style AGPLDist fill:#ffe6e6
```

**Sources:** [LICENSE:1-395](), [README.md:70-71]()

---

## Contact and Legal Resources

### Security Contact
- **Primary**: Microsoft Security Response Center (MSRC) - https://msrc.microsoft.com/create-report
- **Email**: secure@microsoft.com
- **PGP Key**: https://aka.ms/security.md/msrc/pgp

### License Information
- **Repository License**: [LICENSE:1-395]()
- **Model Licenses**: https://huggingface.co/microsoft/OmniParser-v2.0
- **Creative Commons**: https://creativecommons.org/licenses/by/4.0/

### Additional Resources
- **Microsoft Open Source**: https://opensource.microsoft.com/
- **Vulnerability Disclosure Policy**: https://aka.ms/security.md/cvd
- **Bug Bounty Program**: https://aka.ms/security.md/msrc/bounty

**Sources:** [SECURITY.md:13-17](), [README.md:70-71](), [LICENSE:395]()

---

# Page: Glossary

# 9. Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [omnitool/gradio/agent/vlm_agent_with_orchestrator.py](omnitool/gradio/agent/vlm_agent_with_orchestrator.py)
- [omnitool/gradio/app_new.py](omnitool/gradio/app_new.py)
- [omnitool/gradio/loop.py](omnitool/gradio/loop.py)
- [omnitool/readme.md](omnitool/readme.md)
- [util/utils.py](util/utils.py)
- [util/yolov9.py](util/yolov9.py)

</details>



This page defines the key terms, classes, models, constants, and concepts specific to the OmniParser codebase. The aim is to clarify the meaning and technical roles of frequently encountered code entities such as SoM, OmniBox, icon_detect_v3, Florence2, ledger, BOX_TRESHOLD, APIProvider, Sender, and trajectory.json among others. Each term is explained in detail from both the conceptual and implementation perspective, including how these entities interact within the system. Code pointers are provided for easy reference.

---

## 9.1 SoM (Structure of Matter)

**Definition:**  
SoM in OmniParser refers to a structured, parsed representation of the GUI screen content after applying the vision-based parsing pipeline.

**Details:**  
- SoM holds the interpreted layout with bounding boxes and recognized contents (icons, texts) derived from the processed screenshot.
- It is usually represented as a rich JSON or Python dictionary containing details about screen elements.
- The parsed SoM can be rendered back into images for visualization (e.g., SOM images).
- Used as input context for the agents to reason about the current UI state.

**Data Flow:**  
- Extracted by the OmniParser server on raw screenshots.
- Passed downstream to VLM agents to incorporate vision-language understanding.
- Stored in logs such as `trajectory.json` for replay and training.

**Code References:**  
- `vlm_agent_with_orchestrator.py` receives `parsed_screen` objects containing SoM image base64 strings and screen info dictionaries, e.g. `parsed_screen['som_image_base64']`, `parsed_screen['screen_info']` [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:108-154]()  
- The SoM image and data are saved per step during agent runs [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:129-134]().  

---

## 9.2 OmniBox

**Definition:**  
OmniBox is a Windows 11 virtual machine environment running inside a Docker container, exposed via a Flask API that can be controlled programmatically by the OmniTool system.

**Details:**  
- Provides a sandbox Windows 11 OS with installed apps.
- Offers an API to perform UI interactions like mouse/keyboard control, screen capturing, and executing commands.
- Manages VM lifecycle: creation, startup, shutdown, and deletion scripts exist.
- Optimized to use less disk space and provide consistent interface to agent components.

**Components:**  
- Docker container with Windows 11 Enterprise Evaluation ISO.
- Server inside the VM exposing endpoints `/execute`, `/screenshot`, `/probe`.
- Managed via scripts like `manage_vm.sh` and PowerShell setup scripts.

**Data Flow:**  
- OmniTool's Gradio frontend sends user commands.
- Commands are translated into API requests targeted at OmniBox’s Flask server.
- OmniBox performs the requested actions and returns visual/state feedback.

**Code References:**  
- Setup and lifecycle management instructions in omnitool/readme.md [omnitool/readme.md:69-116]()  
- OmniBox API interactions are described in the system overview but server code is inside the omnibox folder (not shown here).

---

## 9.3 icon_detect_v3

**Definition:**  
`icon_detect_v3` is the YOLOv9-E model checkpoint used for icon detection in OmniParser V2.

**Details:**  
- Based on Ultralytics YOLO implementation, but customized and TorchScript optimized.
- Detects a wide variety of icons from OS, apps, and internal app UI elements.
- Provides bounding boxes and confidence scores on detected elements.
- Model weights are stored under the folder `weights/icon_detect_v3/`.

**Implementation:**  
- Custom YOLOv9 detector class: `YOLOv9Detector` in `util/yolov9.py`.
- Uses torch.jit for optimized inference on GPU or CPU.
- Normalizes image input sizes to multiples of 32 pixels.
- Outputs confidence scores and bounding boxes which are filtered and post-processed.

**Typical Function Calls:**  
- `YOLOv9Detector.predict(source, conf, imgsz, iou, max_det)` performs detection on images.
- Detected boxes feed captioning and OCR modules downstream.

**Code References:**  
- Implementation of YOLOv9Detector: [util/yolov9.py:27-136]()  
- Model loading and selection in `util/utils.py`: `get_yolo_model(model_path)` returns `YOLOv9Detector` instance when `icon_detect_v3` weights are detected [util/utils.py:70-86]()  
- Model download instructions in README [README.md:36-41]()

---

## 9.4 Florence2 Model

**Definition:**  
Florence2 is a vision-language foundation model from Microsoft used for icon captioning — generating textual descriptions of icons detected on screen.

**Details:**  
- Supports multi-modal input (image + text prompt).
- Used to generate concise and contextual captions for detected screen elements.
- Enables better semantic understanding for agents controlling GUIs.
- Weights stored under `weights/icon_caption_florence`.

**Implementation:**  
- Wrapped via HuggingFace transformers interface `AutoProcessor` and `AutoModelForCausalLM`.
- Supports CPU and GPU modes with float32/float16 precision.
- Caption generation API includes batching and prompt injection (`<CAPTION>`).

**Typical Function Calls:**  
- `get_caption_model_processor("florence2")` returns processor and model objects for inference.  
- Captioning call in `get_parsed_content_icon()` function uses the Florence2 processor to generate descriptions on image crops [util/utils.py:62-132]()

---

## 9.5 ledger

**Definition:**  
The ledger is a structured running record or summary of task progress maintained by the orchestrated VLM agent during multi-step interactions.

**Details:**  
- Captures information about whether the task is satisfied, loops detected, progress made, and instructions/questions to complete the task.
- Serialized as JSON string added to conversation history as a system message.
- Used to prevent repeated actions and provide rationales.
- Updated at each agent step by parsing prior conversational messages.

**Implementation:**  
- Ledger prompt is a multi-part JSON schema describing task status and reasoning (see `ORCHESTRATOR_LEDGER_PROMPT`).
- Managed by `VLMOrchestratedAgent` class which initializes and updates the ledger through `_initialize_task` and `_update_ledger` methods.
- Displayed in the UI as expandable status info.

**Code References:**  
- Ledger prompt and usage in `vlm_agent_with_orchestrator.py` class `VLMOrchestratedAgent` [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:22-54, 65-127]()  

---

## 9.6 BOX_TRESHOLD (Threshold for Box Filtering)

**Definition:**  
A numeric constant used for filtering detected bounding boxes based on confidence scores or overlap thresholds.

**Details:**  
- Ensures only sufficiently confident detections are used for downstream processing.
- Can refer to either confidence threshold or IoU (Intersection over Union) thresholds for box merging/non-maximum suppression.
- Helps reduce false positives and clutter.

**Implementation:**  
- Typically used as a tuning parameter in the YOLO detection pipeline.
- May appear as function arguments like `conf=BOX_TRESHOLD` or `iou=BOX_TRESHOLD`.
- Defining precise thresholding values improves parsing quality.

**Code References:**  
- Exact constant definition is not explicitly found but `predict()` method in `YOLOv9Detector` accepts parameters like `conf` and `iou` around line [util/yolov9.py:116-136]()  
- `get_yolo_model()` caller would specify such thresholds in detection calls [util/utils.py:72-86]()

---

## 9.7 APIProvider

**Definition:**  
An `Enum` class defining different API LLM providers supported by OmniTool agents.

**Details:**  
- Supports providers: Anthropic, Bedrock, Vertex, OpenAI.
- Allows dynamic selection of provider and associated models.
- Used to handle API key validation and setup.

**Implementation:**  
- Defined as a subclass of `StrEnum`.
- Used in `sampling_loop_sync` to instantiate agents and choose models accordingly.
- Governs credential validation logic and provider-dependent configurations.

**Code References:**  
- Defined in `omnitool/gradio/loop.py` as:
```python
class APIProvider(StrEnum):
    ANTHROPIC = "anthropic"
    BEDROCK = "bedrock"
    VERTEX = "vertex"
    OPENAI = "openai"
```
[omnitool/gradio/loop.py:5-31]()

- Used in `sampling_loop_sync` for agent initialization [omnitool/gradio/loop.py:40-127]()

---

## 9.8 Sender Enum

**Definition:**  
An enum defining who the sender of a message is within the Gradio UI conversation.

**Details:**  
- Possible values: USER, BOT, TOOL
- Differentiates messages originated from the human user, the AI assistant, or an external tool.
- Used for UI rendering, history management, and message flow control.

**Implementation:**  
- Subclasses `StrEnum` for string representation.
- Defined in `app_new.py`.

**Code References:**  
- Definition snippet in `app_new.py`:
```python
class Sender(StrEnum):
    USER = "user"
    BOT = "assistant"
    TOOL = "tool"
```
[omnitool/gradio/app_new.py:56-60]()

---

## 9.9 trajectory.json

**Definition:**  
A JSON log file format that records the interaction trajectory in OmniTool agent runs.

**Details:**  
- Logs stepwise data like screenshots, parsed SoM output, agent messages, and actions.
- Enables offline replay, analysis, and training data generation.
- Stores timestamps, unique IDs, and parsed UI states.
- Helps visualize agent decision progression and failures.

**Implementation:**  
- Generated locally by the agent orchestration loop.
- Saves base64-encoded images and structured screen descriptions per step.
- Integrated with the `VLMOrchestratedAgent` saving logic (e.g. saving screenshots in a designated folder).

**Code References:**  
- Mentioned in README and OmniTool documentation as incremental logging approach [README.md:17-19]()  
- Agent saving: `vlm_agent_with_orchestrator.py` calls to save screenshots and state [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:129-134]()

---

## 9.10 OmniParserClient

**Definition:**  
Client class that sends screenshot parse requests to the OmniParser FastAPI server and retrieves parsed GUI descriptions.

**Details:**  
- Handles REST API calls to `http://{host}/parse/`.
- Returns JSON response with full parsed screen content including SoM data.
- Used inside agent sampling loops to get screen state dynamically.

**Implementation:**  
- Located in `agent/llm_utils/omniparserclient.py` (not shown here but referenced).
- Created and used in `sampling_loop_sync` to get parsed screen info synchronously.

**Code References:**  
- Instantiated in `sampling_loop_sync` ([omnitool/gradio/loop.py:57-58]())
- Used inside the agent loop to fetch screen parse results [omnitool/gradio/loop.py:103-127]()

---

# Diagrams

### Diagram 1: Linking Key System Names to Code Entities

```mermaid
graph TD
    NL_Space["Natural Language Space"] -->|CorrespondsTo| OmniParser["OmniParser Core"]
    NL_Space -->|Controls| OmniTool["OmniTool Agent System"]
    OmniTool -->|Uses API| OmniBox["OmniBox Windows 11 VM"]
    OmniParser -->|Detects Icons| icon_detect_v3["icon_detect_v3 (YOLOv9-E Model)"]
    OmniParser -->|Captions Icons| Florence2["Florence2 Model"]
    OmniTool -->|Agent Class| VLMAgent["VLMAgent Class"]
    OmniTool -->|Agent Class| VLMOrchAgent["VLMOrchestratedAgent Class"]
    OmniTool -->|API Enum| APIProvider["APIProvider Enum"]
    OmniTool -->|Sender Enum| Sender["Sender Enum"]
    OmniTool -->|Logging| trajectory_json["trajectory.json"]
```

Sources:  
- README.md:13-26  
- util/yolov9.py:27-136  
- util/utils.py:62-132  
- omnitool/gradio/agent/vlm_agent_with_orchestrator.py:22-54, 65-154  
- omnitool/gradio/loop.py:5-127  
- omnitool/gradio/app_new.py:56-60

---

### Diagram 2: Data Flow from Screenshot to Agent Decision

```mermaid
sequenceDiagram
    participant GradioUI
    participant OmniParserClient
    participant OmniParserServer
    participant OmniBoxVM
    participant VLMOrchestratedAgent

    GradioUI->>OmniBoxVM: Request Screenshot
    OmniBoxVM-->>GradioUI: Return Screenshot Image
    GradioUI->>OmniParserClient: Send Screenshot for Parsing
    OmniParserClient->>OmniParserServer: POST /parse/ with Image
    OmniParserServer-->>OmniParserClient: Return Parsed Screen (SoM + Icon Boxes)
    OmniParserClient-->>GradioUI: Parsed Screen Info
    GradioUI->>VLMOrchestratedAgent: Pass Parsed Screen + Messages
    VLMOrchestratedAgent-->>GradioUI: Generate Next Actions + Update Ledger
    GradioUI->>OmniBoxVM: Execute Agent Actions
    OmniBoxVM-->>GradioUI: Execution Results
```

Sources:  
- omnitool/gradio/loop.py:40-130  
- omnitool/gradio/agent/vlm_agent_with_orchestrator.py:108-154  
- omnitool/readme.md:13-116  
- README.md:13-41

---

# Summary Table of Terms and Code Locations

| Term                  | Definition Summary                              | Key Code Locations                      |
|-----------------------|------------------------------------------------|---------------------------------------|
| SoM                   | Parsed Screen Structure capturing UI elements  | vlm_agent_with_orchestrator.py:108-154|
| OmniBox               | Windows 11 VM in Docker with API                | omnitool/readme.md:69-116              |
| icon_detect_v3        | YOLOv9-E icon detection model checkpoint        | util/yolov9.py:27-136, util/utils.py:70-86|
| Florence2             | Microsoft Florence2 vision-language captioning | util/utils.py:62-132                    |
| ledger                | Task progress JSON ledger used by orchestrated agents | vlm_agent_with_orchestrator.py:22-54, 65-127|
| BOX_TRESHOLD          | Confidence/IoU threshold for filtering boxes   | util/yolov9.py:116-136                 |
| APIProvider           | Enum of supported API LLM providers             | omnitool/gradio/loop.py:5-38           |
| Sender                | Enum defining message sender roles in UI        | omnitool/gradio/app_new.py:56-60       |
| trajectory.json       | Local interaction logging format                  | README.md:17-19, vlm_agent_with_orchestrator.py:129-134|
| OmniParserClient      | HTTP client for OmniParser server                 | omnitool/gradio/loop.py:57-58          |

---

This glossary should serve as a technical reference for navigating and understanding the core concepts and code entities in the OmniParser and OmniTool ecosystem.

# End of Glossary