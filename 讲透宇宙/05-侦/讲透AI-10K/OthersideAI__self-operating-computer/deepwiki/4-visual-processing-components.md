<!-- source: DeepWiki mcp.deepwiki.com · repo OthersideAI/self-operating-computer · page 4 Visual Processing Components · fetched 2026-11-19 -->

# Visual Processing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [operate/utils/label.py](operate/utils/label.py)
- [operate/utils/ocr.py](operate/utils/ocr.py)
- [operate/utils/screenshot.py](operate/utils/screenshot.py)

</details>



This page documents the components responsible for visual understanding and processing in the Self-Operating Computer system. These components enable AI models to perceive and interpret screen contents for effective computer operation. For information about how the system interacts with the computer through mouse and keyboard actions, see [Computer Interaction](#3.4).

## Overview

The Visual Processing Components form the "eyes" of the Self-Operating Computer, allowing AI models to understand what's on screen and make informed decisions. The system employs three main visual processing techniques:

1. Screenshot Capture - Captures the current state of the screen
2. Optical Character Recognition (OCR) - Extracts and locates text from screenshots
3. Object Detection with YOLO - Identifies and labels UI elements for interaction

```mermaid
flowchart TB
    subgraph "Visual Processing Pipeline"
        direction TB
        Screenshot["Screenshot Capture\n(capture_screen_with_cursor)"] --> ImageProcessing["Image Processing\n(compress_screenshot)"]
        
        ImageProcessing --> OCRProcessing["OCR Processing\n(get_text_element, get_text_coordinates)"]
        ImageProcessing --> YOLOProcessing["YOLO Object Detection\n(add_labels, get_label_coordinates)"]
        
        OCRProcessing --> TextCoordinates["Text Element Coordinates"]
        YOLOProcessing --> UIElementCoordinates["UI Element Coordinates"]
        
        TextCoordinates --> AIModel["AI Model Input"]
        UIElementCoordinates --> AIModel
    end
```

Sources: [operate/utils/screenshot.py:11-27](). [operate/utils/ocr.py:10-100](). [operate/utils/label.py:29-161]().

## Screenshot System

The Screenshot System captures the current state of the screen across different operating systems, providing the foundational visual input for AI analysis.

### Cross-Platform Screenshot Capture

```mermaid
flowchart TD
    capture["capture_screen_with_cursor()"] --> platformCheck{"Platform Check"}
    platformCheck -->|"Windows"| pyautogui["pyautogui.screenshot()"]
    platformCheck -->|"Linux"| xlib["Xlib.display + ImageGrab"]
    platformCheck -->|"macOS"| screencapture["screencapture -C utility"]
    
    pyautogui --> save["Save screenshot"]
    xlib --> save
    screencapture --> save
    
    save --> compress["compress_screenshot()"]
    compress --> jpegConversion["Convert to JPEG with\noptimal quality"]
```

The system handles platform-specific screenshot capture:
- **Windows**: Uses `pyautogui.screenshot()`
- **Linux**: Uses Xlib display and ImageGrab
- **macOS**: Uses the native `screencapture` utility with cursor included

### Image Compression

The `compress_screenshot` function optimizes screenshot file size by:
1. Checking for alpha channels (transparency)
2. Converting transparent images to RGB with white background
3. Saving as JPEG with optimized quality

This compression is essential for efficient transmission to AI models, particularly for models with token or input size limitations.

Sources: [operate/utils/screenshot.py:1-42]().

## OCR Integration

The OCR Integration identifies and locates text elements on the screen, enabling precise interaction with text-based UI elements.

### Text Element Detection and Localization

```mermaid
flowchart TB
    subgraph "OCR Processing Workflow"
        OCRResult["OCR Result"] --> TextSearch["get_text_element()\nSearch for text match"]
        TextSearch -->|"Text found"| DrawBoundingBox["Draw bounding box\n(for debugging)"]
        
        DrawBoundingBox --> GetCoordinates["get_text_coordinates()\nCalculate element position"]
        GetCoordinates --> ConvertToPercentages["Convert coordinates to\nscreen percentage"]
        
        ConvertToPercentages --> ReturnCoordinates["Return {x,y} position\nfor interaction"]
    end
```

The OCR system provides two core functions:

1. **`get_text_element`**: Locates a specific text on screen
   - Inputs: OCR results, search text, and image path
   - Outputs: Index of the matching text element
   - Debugging: Optionally draws bounding boxes (blue for all text, red for matches)

2. **`get_text_coordinates`**: Converts text position to screen coordinates
   - Calculates the center point of the text bounding box
   - Returns the position as percentages of screen dimensions (x, y)
   - Format suitable for mouse/keyboard interaction

The percentage-based coordinate system ensures that the system works correctly regardless of screen resolution.

Sources: [operate/utils/ocr.py:10-100]().

## YOLO and Set-of-Mark (SoM) Prompting

The YOLO integration with Set-of-Mark (SoM) prompting enhances visual understanding beyond text recognition, enabling interaction with various UI elements.

### Element Detection and Labeling Process

```mermaid
flowchart TB
    subgraph "YOLO and SoM Processing"
        Screenshot["Base64 Screenshot"] --> YOLOModel["YOLO Model Detection"]
        
        YOLOModel --> BoundingBoxes["UI Element Bounding Boxes"]
        BoundingBoxes --> FilterOverlaps["Filter Overlapping Elements"]
        
        FilterOverlaps --> LabelElements["Label Elements with ~N Format"]
        LabelElements --> SaveImages["Save Original, Labeled,\nand Debug Images"]
        
        SaveImages --> CoordinateMap["Build Label-Coordinate Map"]
        CoordinateMap --> ReturnLabeledImage["Return Labeled Image\nand Coordinate Map"]
    end
```

The Set-of-Mark system works as follows:

1. **Object Detection**: The YOLO model identifies UI elements (buttons, fields, icons)
2. **Labeling**: Each unique element receives a label in the format "~N" (e.g., "~0", "~1")
3. **Coordinate Mapping**: The system creates a map of labels to screen coordinates
4. **Visual Feedback**: 
   - Labeled image shows elements with "~N" notation
   - Debug image shows additional detection details

### Coordinate Calculation

The `get_click_position_in_percent` function:
1. Calculates the center point of each detected element
2. Converts coordinates to percentages of screen dimensions
3. Returns a format suitable for mouse interaction

This system allows the AI to refer to UI elements by their labels (e.g., "click ~3") rather than describing their visual appearance or position.

Sources: [operate/utils/label.py:10-161]().

## Integration with AI Model Workflow

The following diagram illustrates how visual processing components integrate with the broader Self-Operating Computer system:

```mermaid
sequenceDiagram
    participant MainLoop as "Main Loop (operate.py)"
    participant Screenshot as "Screenshot System"
    participant VisionProcessor as "Vision Processing"
    participant AIModel as "AI Model"
    participant OS as "Operating System"
    
    MainLoop->>Screenshot: Capture screenshot
    Screenshot->>VisionProcessor: Process image
    
    alt OCR Mode
        VisionProcessor->>VisionProcessor: Apply OCR
    else SoM Mode
        VisionProcessor->>VisionProcessor: Apply YOLO + labeling
    end
    
    VisionProcessor->>AIModel: Enhanced screenshot + coordinates
    AIModel->>MainLoop: Action recommendation
    MainLoop->>OS: Execute action
```

The Visual Processing Components serve as the critical bridge between the physical screen and the AI's understanding of it. By combining screenshot capture with OCR and object detection, the system enables AI models to "see" the screen in a structured way that supports accurate decision-making and precise interaction.

Sources: [operate/utils/screenshot.py:1-42](). [operate/utils/ocr.py:10-100](). [operate/utils/label.py:10-161]().

## Visual Processing Selection by Model

Different AI models in the Self-Operating Computer utilize different visual processing methods based on their capabilities:

| Model | OCR Used | YOLO SoM Used | Notes |
|-------|----------|---------------|-------|
| GPT-4o | No | No | Uses raw images |
| GPT-4o with OCR | Yes | No | Text-enhanced understanding |
| GPT-4o with SoM | No | Yes | UI element labeling |
| O1 with OCR | Yes | No | Text-enhanced understanding |
| Claude 3 with OCR | Yes | No | Text-enhanced understanding |
| Qwen-VL with OCR | Yes | No | Text-enhanced understanding |
| Gemini Pro Vision | No | No | Uses raw images |
| LLaVA | No | No | Uses raw images (local model) |

The integration of these visual processing components enables the Self-Operating Computer to provide AI models with enhanced perception capabilities, allowing them to function effectively when operating real computer interfaces.

Sources: [operate/utils/screenshot.py:1-42](). [operate/utils/ocr.py:10-100](). [operate/utils/label.py:10-161]().

---

