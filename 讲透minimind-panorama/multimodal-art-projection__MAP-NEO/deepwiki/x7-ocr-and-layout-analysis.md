<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/MAP-NEO · extra page OCR and Layout Analysis · fetched 2026-11-26 -->

# OCR and Layout Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/multi_thread_process_to_doc.py](Matrix/document-convert/multi_thread_process_to_doc.py)
- [Matrix/document-convert/tools/visualize.py](Matrix/document-convert/tools/visualize.py)
- [Matrix/document-convert/utils.py](Matrix/document-convert/utils.py)

</details>



This document details the OCR (Optical Character Recognition) and Layout Analysis components in the MAP-NEO document conversion system. These components are responsible for extracting text from images and PDFs while preserving the document's structural information. For the overall document conversion pipeline, see [Document Conversion System](#2.2), and for post-processing of extracted content, see [LLM Post-Processing](#2.2.4).

## System Architecture Overview

The OCR and Layout Analysis system in MAP-NEO consists of several integrated components that work together to extract structured content from documents.

```mermaid
flowchart TD
    A["Input Document"] --> B["Layout Analysis"]
    B --> C["Structure Detection"]
    B --> D["Region Classification"]
    
    A --> E["Text Detection"]
    E --> F["Text Recognition"]
    
    C --> G["Region Processing"]
    D --> G
    F --> G
    
    G --> H1["Text Processing"]
    G --> H2["Table Processing"]
    G --> H3["Formula Recognition"]
    G --> H4["Figure Detection"]
    
    H1 --> I["Structured Document"]
    H2 --> I
    H3 --> I
    H4 --> I
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:34-152](), [Matrix/document-convert/utils.py:65-145]()

## Core Components

### Layout Detection Model

The system uses a PicoDet LCNet model for document layout analysis, capable of identifying different structural elements in a document.

```mermaid
flowchart LR
    A["Document Image"] --> B["layout_model"]
    B --> C["Region Classification"]
    C --> D1["text regions"]
    C --> D2["title regions"]
    C --> D3["list regions"]
    C --> D4["table regions"]
    C --> D5["figure regions"]
    
    subgraph "layout_labels"
        D1
        D2
        D3
        D4
        D5
        D6["equation regions"] 
        D7["header regions"]
        D8["footer regions"]
        D9["reference regions"]
        D10["figure_caption regions"]
    end
```

The system supports both a 5-class and 10-class layout detection model:
- 5-class model: text, title, list, table, figure
- 10-class model: text, title, figure, figure_caption, table, table_caption, header, footer, reference, equation

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:44-50]()

### Text Detection and Recognition

The system employs the PP-OCRv3/v4 models for text detection and recognition:

```mermaid
flowchart TD
    A["Image Region"] --> B["det_model (DBDetector)"]
    B --> C["Detected Text Boxes"]
    C --> D["rec_model (Recognizer)"]
    D --> E["Recognized Text with Confidence Scores"]
    
    subgraph "text_system"
        B
        C
        D
    end
    
    subgraph "ppocr (PP-OCRv3/v4)"
        B
        D
    end
```

The text detection component uses a DB (Differentiable Binarization) detector model that identifies regions containing text, while the recognition component converts these detected regions into actual text.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:86-141](), [Matrix/document-convert/multi_thread_process_to_doc.py:155-164]()

## OCR Process Flow

```mermaid
sequenceDiagram
    participant I as "Input Document"
    participant L as "Layout Analysis"
    participant D as "Text Detector"
    participant R as "Text Recognizer"
    participant T as "Table Processor"
    participant F as "Formula Detector"
    participant O as "Output"
    
    I->>L: document image
    L->>L: detect layout regions
    
    loop For each region
        alt Table Region
            L->>T: process table structure
            L->>D: detect text in table
            D->>R: process text boxes
            T->>T: match structure with text
        else Formula Region
            L->>F: formula recognition
            F->>F: convert to readable text
        else Text/Title/List Region
            L->>D: detect text
            D->>R: recognize text
        end
    end
    
    L->>O: sorted layout with text
    O->>O: generate structured output
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:180-307]()

## Layout Analysis Details

The layout analysis system classifies document regions into different categories:

1. **Text** - Regular paragraph content
2. **Title** - Headings and subheadings
3. **List** - Bulleted or numbered lists
4. **Table** - Structured data in tabular format
5. **Figure** - Images, charts, or diagrams

In the extended model, additional categories include:
- **Figure Caption** - Text describing figures
- **Table Caption** - Text describing tables
- **Header** - Page headers
- **Footer** - Page footers
- **Reference** - Citations and references
- **Equation** - Mathematical formulas

After classifying regions, the system processes each type differently:

| Region Type | Processing Method |
|-------------|------------------|
| Text/Title/List | Standard OCR with text detection and recognition |
| Table | Table structure detection + OCR for cell content |
| Figure | Image extraction |
| Equation | Formula recognition using specialized models |

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:186-192](), [Matrix/document-convert/multi_thread_process_to_doc.py:197-298]()

## Text Processing

The text detection and recognition process follows these steps:

1. **Text Detection**: The DBDetector model identifies text regions and outputs bounding boxes
2. **Box Sorting**: Detected boxes are sorted from top to bottom, left to right using `sorted_boxes`
3. **Text Recognition**: Each detected region is processed by the recognizer to extract text
4. **Filtering**: Results below a confidence threshold are filtered out

```python
def text_system(img, thre = 0.5):
    result = ppocr.predict(img)
    bbox = []
    rec = []
    for i in range(len(result.rec_scores)):
        if result.rec_scores[i] > thre:
            bbox.append(np.reshape(result.boxes[i], (4, 2)))
            rec.append((result.text[i],result.rec_scores[i]))
    return bbox, rec, time.time() - time1
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:155-164](), [Matrix/document-convert/utils.py:42-63]()

## Table Detection and Processing

Tables undergo specialized processing:

```mermaid
flowchart TD
    A["Table Region"] --> B["table_structurer"]
    B --> C["Cell Structure Detection"]
    A --> D["text_system"]
    D --> E["Table Text Detection"]
    
    C --> F["Match"]
    E --> F
    F --> G["HTML Table"]
    
    subgraph "Table Structure Analysis"
        B
        C
        F
    end
```

The table detection process:

1. Identifies the table structure (rows, columns, cells)
2. Detects text within the table cells
3. Matches text to the appropriate cells
4. Converts the result to HTML format

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:206-227](), [Matrix/document-convert/utils.py:591-634]()

## Formula Recognition

For mathematical formulas and equations, the system uses a specialized Latex2Text component:

```mermaid
flowchart LR
    A["Document Region"] --> B["Analyzer (Latex2Text)"]
    B --> C["Formula Detection"]
    C --> D["MFD Output"]
    D --> E["Latex Text"]
    
    B --> F["Regular OCR"]
    F --> G["Regular Text"]
    
    E --> H["Sorted Combined Output"]
    G --> H
```

The system can recognize mathematical formulas and convert them to LaTeX text, which is then integrated with the regular text content.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:235-299](), [Matrix/document-convert/multi_thread_process_to_doc.py:152]()

## Output Processing

After extracting all content, the system:

1. Sorts extracted regions according to their layout positions
2. Optionally performs post-processing using LLMs (see [LLM Post-Processing](#2.2.4))
3. Generates structured output formats (markdown, DOCX)

```mermaid
flowchart TD
    A["Extracted Regions"] --> B["sorted_layout_boxes"]
    B --> C["Post-processing"]
    C --> D1["convert_info_md"]
    C --> D2["convert_info_docx"]
    
    D1 --> E["Markdown Output"]
    D2 --> F["DOCX Output"]
```

The `sorted_layout_boxes` function organizes document elements according to their spatial positioning, handling both single-column and multi-column layouts.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:313-332](), [Matrix/document-convert/utils.py:799-864](), [Matrix/document-convert/utils.py:1329-1364]()

## Components Implementation Details

### OrtInferSession

The system uses ONNX Runtime for model inference through the `OrtInferSession` class, which provides:

- CPU/GPU execution provider selection
- Model optimization
- Input/output name management
- Character list management for recognition models

```python
# Configuration example for ONNX Runtime session
sess_opt = SessionOptions()
sess_opt.log_severity_level = 4
sess_opt.enable_cpu_mem_arena = False
sess_opt.graph_optimization_level = GraphOptimizationLevel.ORT_ENABLE_ALL
```

Sources: [Matrix/document-convert/utils.py:65-145]()

### Image Processing

The OCR system includes utilities for image manipulation:

- `LoadImage` class for loading and converting images from various sources
- `get_rotate_crop_image` function for cropping and rotating detected text regions
- `get_minarea_rect_crop` function for minimal area rectangle-based cropping

These utilities ensure that text regions are properly normalized before being sent to the recognition model.

Sources: [Matrix/document-convert/utils.py:168-257](), [Matrix/document-convert/utils.py:1237-1293]()

## Integration with Multi-threaded Processing Pipeline

The OCR and Layout Analysis system is integrated into the multi-threaded document processing pipeline, allowing efficient processing of multiple documents:

```mermaid
flowchart TD
    A["Input Documents"] --> B["Pool of Workers"]
    
    subgraph "Worker Process"
        C["load_model"]
        D["process_predict"]
        E["Layout Analysis"]
        F["OCR Processing"]
        G["Table Processing"]
        H["Formula Recognition"]
    end
    
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    
    D --> I["Output Documents"]
```

The multi-threaded architecture enables parallel processing of documents, with each worker process handling the complete OCR and layout analysis pipeline for a single document.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:406-413]()

## Visualization Support

For debugging and verification purposes, the system includes visualization capabilities:

- `draw_ocr` function for visualizing detected text regions
- `draw_ocr_box_txt` function for detailed visualization of text boxes
- Color-coded visualization of different region types

These visualization tools help in debugging and verifying the OCR and layout analysis results.

Sources: [Matrix/document-convert/tools/visualize.py:132-173](), [Matrix/document-convert/multi_thread_process_to_doc.py:316-321]()

## Configuration and Customization

The OCR and Layout Analysis system can be configured through command-line arguments:

- Model paths for layout, detection, recognition, and formula models
- Batch size for recognition
- Post-processing options
- Visualization options

This flexibility allows adaptation to different document types and processing requirements.

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:346-357]()

---

