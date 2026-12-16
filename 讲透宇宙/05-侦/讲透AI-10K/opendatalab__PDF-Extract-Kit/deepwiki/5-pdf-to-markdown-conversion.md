<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/PDF-Extract-Kit · page 5 PDF to Markdown Conversion · fetched 2026-11-19 -->

# PDF to Markdown Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/project/pdf_extract.rst](docs/en/project/pdf_extract.rst)
- [docs/zh_cn/project/pdf_extract.rst](docs/zh_cn/project/pdf_extract.rst)
- [project/pdf2markdown/configs/pdf2markdown.yaml](project/pdf2markdown/configs/pdf2markdown.yaml)

</details>



## Purpose and Scope

This document explains the PDF to Markdown conversion process in PDF-Extract-Kit, which allows you to transform PDF documents into Markdown format by leveraging the toolkit's various components. The conversion process extracts structured content including text, formulas, tables, and other elements from PDF documents and reassembles them into Markdown files.

This page focuses specifically on the end-to-end process of converting PDFs to Markdown. For detailed information about individual components such as Layout Detection or Formula Recognition, please refer to their respective documentation pages in the [Core Components](#4) section.

## Overview

The PDF to Markdown conversion represents one of the primary practical applications of the PDF-Extract-Kit toolkit. It combines multiple document understanding components to create a comprehensive extraction and transformation pipeline.

```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFProcess["PDF Processing"]
    PDFProcess --> Images["PDF Pages as Images"]
    
    subgraph "Analysis Pipeline"
        Images --> LayoutDet["Layout Detection"]
        LayoutDet --> ContentExtraction["Content Extraction"]
        
        subgraph "Content Extraction"
            OCR["OCR Text Extraction"]
            FD["Formula Detection"]
            TR["Table Recognition"]
            
            FD --> FR["Formula Recognition"]
        end
    end
    
    ContentExtraction --> Result["Structured Output"]
    Result --> Markdown["Markdown Document"]
    
    style PDF stroke-width:2px
    style Markdown stroke-width:2px
```

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:1-35](), [docs/en/project/pdf_extract.rst:1-30]()

## Configuration

The PDF to Markdown conversion is configured through a YAML file that specifies input/output directories and parameters for each component in the extraction pipeline.

### Sample Configuration

```yaml
inputs: assets/demo/formula_detection
outputs: outputs/pdf2markdown
visualize: True
merge2markdown: True
tasks:
  layout_detection:
    model: layout_detection_yolo
    model_config:
      img_size: 1024
      conf_thres: 0.25
      iou_thres: 0.45
      model_path: models/Layout/YOLO/doclayout_yolo_ft.pt
  formula_detection:
    model: formula_detection_yolo
    model_config:
      img_size: 1280
      conf_thres: 0.25
      iou_thres: 0.45
      batch_size: 1
      model_path: models/MFD/YOLO/yolo_v8_ft.pt
  formula_recognition:
    model: formula_recognition_unimernet
    model_config:
      batch_size: 128
      cfg_path: pdf_extract_kit/configs/unimernet.yaml
      model_path: models/MFR/unimernet_tiny
  ocr:
    model: ocr_ppocr
    model_config:
      lang: ch
      show_log: True
      det_model_dir: models/OCR/PaddleOCR/det/ch_PP-OCRv4_det
      rec_model_dir: models/OCR/PaddleOCR/rec/ch_PP-OCRv4_rec
      det_db_box_thresh: 0.3
```

### Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `inputs` | Path to input PDF document(s) or directory |
| `outputs` | Directory where the results will be saved |
| `visualize` | When set to `True`, visualization of processing results will be generated |
| `merge2markdown` | When set to `True`, extracted content will be converted to Markdown |
| `tasks` | Configuration for each task in the extraction pipeline |

The `tasks` section specifies which models to use for each component and their corresponding parameters. The primary tasks include:

- Layout Detection
- Formula Detection 
- Formula Recognition
- OCR (Optical Character Recognition)
- Table Recognition (if required)

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:1-35](), [docs/en/project/pdf_extract.rst:25-65]()

## System Architecture

The PDF to Markdown conversion combines several components in a pipeline architecture. Each component is responsible for a specific aspect of document understanding and content extraction.

```mermaid
flowchart TD
    subgraph "pdf2markdown"
        direction LR
        Config["pdf2markdown.yaml"] --> Project["run_project.py"]
        
        Project --> Task1["LayoutDetectionTask"]
        Project --> Task2["FormulaDetectionTask"]
        Project --> Task3["FormulaRecognitionTask"] 
        Project --> Task4["OCRTask"]
        
        Task1 --> |"layout_detection_yolo"| Model1["LayoutDetectionYOLO"]
        Task2 --> |"formula_detection_yolo"| Model2["FormulaDetectionYOLO"]
        Task3 --> |"formula_recognition_unimernet"| Model3["FormulaRecognitionUniMERNet"]
        Task4 --> |"ocr_ppocr"| Model4["OCR_PPOCR"]
        
        Model1 & Model2 & Model3 & Model4 --> ResultProcessor["ResultProcessor"]
        ResultProcessor --> Markdown["MarkdownOutput"]
    end
    
    style Config stroke-width:2px
    style Project stroke-width:2px
    style Markdown stroke-width:2px
```

The architecture leverages the registry pattern from PDF-Extract-Kit, where tasks and models are registered in the `TASK_REGISTRY` and `MODEL_REGISTRY` respectively. This allows for flexible configuration and component swapping.

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:1-35](), [docs/en/project/pdf_extract.rst:1-30]()

## Execution Process

### Running the Conversion

To run the PDF to Markdown conversion, execute the following command:

```bash
python project/pdf2markdown/scripts/run_project.py --config project/pdf2markdown/configs/pdf2markdown.yaml
```

This command starts the conversion process using the specified configuration file.

Sources: [docs/en/project/pdf_extract.rst:11-18]()

### Conversion Pipeline

```mermaid
flowchart TD
    Start["Load PDF"] --> PDFProcessing["Convert PDF to Images"]
    PDFProcessing --> LayoutDetection["Layout Detection"]
    
    LayoutDetection --> |"Text Regions"| OCR["OCR"]
    LayoutDetection --> |"Formula Regions"| FormulaDetection["Formula Detection"]
    LayoutDetection --> |"Table Regions"| TableRecognition["Table Recognition"]
    
    FormulaDetection --> FormulaRecognition["Formula Recognition"]
    
    OCR --> |"Extracted Text"| Assembly["Assembly"]
    FormulaRecognition --> |"LaTeX Formula"| Assembly
    TableRecognition --> |"Table Structure"| Assembly
    
    Assembly --> |"merge2markdown=True"| MarkdownGenerator["Markdown Generation"]
    Assembly --> |"merge2markdown=False"| JSONOnly["JSON Output Only"]
    
    MarkdownGenerator --> OutputMarkdown["Markdown File"]
    JSONOnly --> OutputJSON["JSON File"]
    
    style Start stroke-width:2px
    style OutputMarkdown stroke-width:2px
    style OutputJSON stroke-width:2px
```

The conversion process follows these major steps:

1. **PDF Processing**: Convert PDF pages to images
2. **Layout Detection**: Identify different element types in the document (text, formulas, tables, etc.)
3. **Content Extraction**: Process each region according to its type
   - Text regions are processed by OCR
   - Formula regions are detected and recognized to produce LaTeX
   - Table regions are processed to extract structured data
4. **Assembly**: Combine extracted content while preserving document structure
5. **Output Generation**: Output as JSON and optionally as Markdown

Sources: [docs/en/project/pdf_extract.rst:61-65](), [docs/zh_cn/project/pdf_extract.rst:61-65]()

## Input and Output

### Supported Input Types

The PDF to Markdown conversion supports various input formats:
- Single PDF files
- Single image files
- Directories containing PDF files
- Directories containing image files

Sources: [docs/en/project/pdf_extract.rst:68-72]()

### Output Format

#### JSON Output

The primary output is a JSON file with the following structure:

```json
[
    {
        "layout_dets": [
            {
                "category_type": "text",
                "poly": [
                    380.6792698635707,
                    159.85058512958923,
                    765.1419999999998,
                    159.85058512958923,
                    765.1419999999998,
                    192.51073013642917,
                    380.6792698635707,
                    192.51073013642917
                ],
                "text": "this is an example text",
                "score": 0.97
            },
            // More layout detections...
        ], 
        "page_info": {
            "page_no": 0,
            "height": 2339,
            "width": 1654,
        }
    },
    // More pages...
]
```

The JSON output contains:

| Field | Description |
|-------|-------------|
| `layout_dets` | Array of detected elements on a page |
| `category_type` | Type of content (text, formula, table, etc.) |
| `poly` | Polygon coordinates of the content's bounding box |
| `text` | Extracted text content or LaTeX for formulas |
| `score` | Confidence score of detection |
| `page_info` | Information about the page (number, dimensions) |

Sources: [docs/en/project/pdf_extract.rst:76-118]()

#### Markdown Output

If the `merge2markdown` parameter is set to `True`, a Markdown file will also be generated. The Markdown output follows these conventions:

- Regular text is rendered as plain text
- Inline formulas are enclosed in single dollar signs `$...$`
- Block formulas are enclosed in double dollar signs `$$...$$`
- Tables are represented in Markdown table syntax
- Images are referenced using Markdown image syntax

Sources: [docs/en/project/pdf_extract.rst:119-120](), [docs/zh_cn/project/pdf_extract.rst:119-120]()

## Limitations

The current PDF to Markdown conversion in PDF-Extract-Kit has some limitations:

1. It works best with simple single-column text documents
2. The basic reading order follows a top-to-bottom approach
3. For complex layout documents with multi-column text and advanced formatting, the system may not preserve all layout information perfectly

For more complex document layouts and advanced Markdown conversion features, it's recommended to use [MinerU](https://github.com/opendatalab/MinerU), which is built on top of PDF-Extract-Kit and includes specialized engineering optimizations for content extraction.

Sources: [README.md:32-36](), [docs/en/project/pdf_extract.rst:61-65]()

## Example Use Case

```mermaid
sequenceDiagram
    participant User as "User"
    participant System as "PDF-Extract-Kit"
    participant LD as "LayoutDetectionTask"
    participant FD as "FormulaDetectionTask"
    participant FR as "FormulaRecognitionTask"
    participant OCR as "OCRTask"
    participant Output as "OutputProcessor"
    
    User->>System: Invoke with pdf2markdown.yaml
    System->>LD: Process PDF with layout detection
    LD-->>System: Return layout regions
    
    System->>FD: Detect formulas in formula regions
    FD-->>System: Return formula detections
    
    System->>FR: Recognize detected formulas
    FR-->>System: Return LaTeX formulas
    
    System->>OCR: Extract text from text regions
    OCR-->>System: Return extracted text
    
    System->>Output: Assemble all extracted content
    Output->>User: Return JSON result
    
    alt merge2markdown = True
        Output->>User: Also return Markdown file
    end
```

A typical use case involves processing an academic paper or technical document with mathematical content:

1. User configures `pdf2markdown.yaml` to specify input document and model parameters
2. User runs the conversion script
3. The system processes the document through all components
4. Layout detection identifies text regions, formulas, tables, and other elements
5. Each region type is processed by the appropriate component
6. Results are assembled in correct reading order
7. The final output is produced as JSON and optionally as Markdown

Sources: [project/pdf2markdown/configs/pdf2markdown.yaml:1-35](), [docs/en/project/pdf_extract.rst:1-30]()

## Related Resources

For more information on the individual components used in the PDF to Markdown conversion, refer to:

- [Layout Detection](#4.1)
- [Formula Detection and Recognition](#4.2)
- [OCR (Optical Character Recognition)](#4.3)
- [Table Recognition](#4.4)
- [Configuration System](#6)

For more advanced document content extraction capabilities, check out [MinerU](https://github.com/opendatalab/MinerU), which is a specialized tool built on top of PDF-Extract-Kit.

Sources: [README.md:32-36](), [docs/en/project/pdf_extract.rst:61-65]()

---

