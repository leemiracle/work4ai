<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/OmniParser · page 2 OmniParser Core System · fetched 2026-11-19 -->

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

