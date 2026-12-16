<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/PDF-Extract-Kit · page 4 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a technical overview of the core task components within PDF-Extract-Kit. These specialized components work together to extract structured content from PDF documents. For information about how these components are organized in the system architecture, see [System Architecture](#3). For details on the registry system that manages these components, see [Task System and Registry](#3.1).

## Component Overview

PDF-Extract-Kit is organized around several specialized task components, each focused on extracting specific types of content from documents:

```mermaid
graph TD
    subgraph "Core Components"
        LD["Layout Detection"]
        FD["Formula Detection"]
        FR["Formula Recognition"]
        OCR["OCR"]
        TR["Table Recognition"]
        RO["Reading Order (Coming Soon)"]
    end
    
    subgraph "Implementation"
        LD --- LD_S["layout_detection.py"]
        LD --- LD_C["layout_detection.yaml"]
        
        FD --- FD_S["formula_detection.py"]
        FD --- FD_C["formula_detection.yaml"]
        
        FR --- FR_S["formula_recognition.py"]
        FR --- FR_C["formula_recognition.yaml"]
        
        OCR --- OCR_S["ocr.py"]
        OCR --- OCR_C["ocr.yaml"]
        
        TR --- TR_S["table_parsing.py"]
        TR --- TR_C["table_parsing.yaml"]
    end
    
    subgraph "Model Options"
        LD --> LD_M["DocLayout-YOLO<br>YOLO-v10<br>LayoutLMv3"]
        FD --> FD_M["YOLOv8_ft"]
        FR --> FR_M["UniMERNet"]
        OCR --> OCR_M["PaddleOCR"]
        TR --> TR_M["PaddleOCR+TableMaster<br>StructEqTable"]
    end
```

Sources: README.md:40-49, scripts/layout_detection.py, scripts/formula_detection.py, scripts/formula_recognition.py, scripts/ocr.py, scripts/table_parsing.py

## Task Components in Detail

### Layout Detection

The Layout Detection component identifies and classifies different elements in a document, providing the structural foundation for the entire extraction pipeline.

**Available Models:**
- **DocLayout-YOLO** (default): Optimized for accuracy and speed in document layout analysis
- **YOLO-v10**: A fine-tuned YOLO model for document layout detection
- **LayoutLMv3**: A multimodal model combining text and layout information

**Implementation:**
- Script: `scripts/layout_detection.py`
- Configuration: `configs/layout_detection.yaml`
- Dependencies: `doclayout-yolo`, `ultralytics`

**Output:**
- Bounding boxes with classification labels for different document elements (text, tables, formulas, figures, etc.)

**Usage Example:**
```bash
python scripts/layout_detection.py --config=configs/layout_detection.yaml
```

Sources: README.md:44, README.md:109-120, requirements.txt:4-5

### Formula Detection

The Formula Detection component locates mathematical formulas within documents, distinguishing between inline formulas (within text) and block formulas (standalone).

**Available Models:**
- **YOLOv8_ft**: A fine-tuned YOLOv8 model specialized for formula detection

**Implementation:**
- Script: `scripts/formula_detection.py`
- Configuration: `configs/formula_detection.yaml`
- Dependencies: `ultralytics`

**Output:**
- Bounding boxes specifically identifying formula regions

**Usage Example:**
```bash
python scripts/formula_detection.py --config=configs/formula_detection.yaml
```

Sources: README.md:45, README.md:122-127, requirements.txt:4

### Formula Recognition

The Formula Recognition component converts identified formula images into LaTeX code, making mathematical content machine-readable and reusable.

**Available Models:**
- **UniMERNet**: A universal network for real-world mathematical expression recognition

**Implementation:**
- Script: `scripts/formula_recognition.py`
- Configuration: `configs/formula_recognition.yaml`
- Dependencies: `unimernet`

**Output:**
- LaTeX code corresponding to the input formula images

**Usage Example:**
```bash
python scripts/formula_recognition.py --config=configs/formula_recognition.yaml
```

Sources: README.md:46, README.md:138-143, requirements.txt:6

### OCR (Optical Character Recognition)

The OCR component extracts text content from document images, handling both localization and recognition of text.

**Available Models:**
- **PaddleOCR**: A comprehensive OCR toolkit with high accuracy for multiple languages

**Implementation:**
- Script: `scripts/ocr.py`
- Configuration: `configs/ocr.yaml`
- Dependencies: `paddleocr`, `paddlepaddle-gpu` (or `paddlepaddle` for CPU)

**Output:**
- Extracted text with position information

**Usage Example:**
```bash
python scripts/ocr.py --config=configs/ocr.yaml
```

Sources: README.md:47, README.md:130-135, requirements.txt:7-8

### Table Recognition

The Table Recognition component identifies and parses tables within documents, converting table images to structured formats.

**Available Models:**
- **PaddleOCR+TableMaster**: Combines PaddleOCR and TableMaster for table recognition
- **StructEqTable**: High-efficiency toolkit for converting table images to various formats

**Implementation:**
- Script: `scripts/table_parsing.py`
- Configuration: `configs/table_parsing.yaml`
- Dependencies: `struct-eqtable`, `paddleocr`

**Output:**
- Structured table data in LaTeX, HTML, or Markdown format

**Usage Example:**
```bash
python scripts/table_parsing.py --config configs/table_parsing.yaml
```

Sources: README.md:48, README.md:146-151, requirements.txt:9

### Reading Order (Coming Soon)

The Reading Order component will sort and concatenate discrete text paragraphs to determine the correct reading sequence, improving the flow of extracted content.

Sources: README.md:49

## Component Integration and Data Flow

The components in PDF-Extract-Kit work together in a pipeline to process PDF documents:

```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFtoImages["PDF to Images Conversion (PyMuPDF)"]
    PDFtoImages --> LayoutDetection["Layout Detection Task"]
    
    LayoutDetection --> |"Text Regions"| OCR["OCR Task"]
    LayoutDetection --> |"Formula Regions"| FormulaDetection["Formula Detection Task"]
    LayoutDetection --> |"Table Regions"| TableRecognition["Table Parsing Task"]
    
    FormulaDetection --> FormulaRecognition["Formula Recognition Task"]
    
    OCR --> |"Text Content"| ResultsAssembly["Results Assembly"]
    FormulaRecognition --> |"LaTeX Formulas"| ResultsAssembly
    TableRecognition --> |"Structured Tables"| ResultsAssembly
    
    ResultsAssembly --> Output["Structured Output (JSON/Markdown)"]
```

This pipeline illustrates the typical data flow:

1. **PDF Conversion**: PDF documents are converted to images using PyMuPDF
2. **Layout Detection**: Images are analyzed to identify different content regions
3. **Specialized Processing**: Each region type is processed by the appropriate component
4. **Results Assembly**: Outputs from each component are combined into a coherent structure
5. **Output Generation**: The assembled results are formatted as JSON or Markdown

Sources: requirements.txt:3, README.md:25-31

## Configuration System

Each component in PDF-Extract-Kit is configured through dedicated YAML files that control input/output paths, model selection, and processing parameters. The following table summarizes the configuration files for each component:

| Component | Configuration File | Key Parameters |
|-----------|-------------------|----------------|
| Layout Detection | `configs/layout_detection.yaml` | Model type, confidence threshold, classes |
| Formula Detection | `configs/formula_detection.yaml` | Model path, confidence threshold |
| Formula Recognition | `configs/formula_recognition.yaml` | Model path, tokenizer settings |
| OCR | `configs/ocr.yaml` | Language settings, recognition parameters |
| Table Recognition | `configs/table_parsing.yaml` | Model type, output format settings |

For integrated execution, project-level configuration files (e.g., `projects/pdf2markdown.yaml`) can be used to coordinate multiple components through `run_project.py`.

Sources: README.md:109-151

## Model Registry and Loading Mechanism

PDF-Extract-Kit uses a registry pattern to organize and load task implementations and models:

```mermaid
graph TD
    subgraph "Registry System"
        MR["MODEL_REGISTRY"]
        TR["TASK_REGISTRY"]
    end
    
    subgraph "Task Classes"
        LDT["LayoutDetectionTask"] --> |"register('layout_detection')"| TR
        FDT["FormulaDetectionTask"] --> |"register('formula_detection')"| TR
        FRT["FormulaRecognitionTask"] --> |"register('formula_recognition')"| TR
        OCRT["OCRTask"] --> |"register('ocr')"| TR
        TPT["TableParsingTask"] --> |"register('table_parsing')"| TR
    end
    
    subgraph "Model Implementations"
        LDY["LayoutDetectionYOLO"] --> |"register('layout_detection_doclayout_yolo')"| MR
        LDU["LayoutDetectionUltralytics"] --> |"register('layout_detection_yolo')"| MR
        LDL["LayoutDetectionLayoutlmv3"] --> |"register('layout_detection_layoutlmv3')"| MR
        FDY["FormulaDetectionYOLO"] --> |"register('formula_detection_yolo')"| MR
        FRU["FormulaRecognitionUniMERNet"] --> |"register('formula_recognition_unimernet')"| MR
        OCRP["OCR_PPOCR"] --> |"register('ocr_ppocr')"| MR
        TPSE["TableParsingStructEqTable"] --> |"register('table_parsing_struct_eqtable')"| MR
    end
    
    TR --> |"instantiate from config"| TaskInst["Task Instances"]
    MR --> |"instantiate from config"| ModelInst["Model Instances"]
    
    TaskInst --> |"uses"| ModelInst
```

This registry system enables:
- Dynamic loading of tasks and models based on configuration
- Easy extension with new model implementations
- Flexible component swapping without code changes

Sources: Diagram 4 in the provided materials

## Summary

PDF-Extract-Kit's core components provide a comprehensive set of tools for extracting structured content from PDF documents. Each component focuses on a specific aspect of document parsing, and they work together in a pipeline to transform unstructured PDF content into usable formats.

The modular design and registry system allow users to:
1. Use components individually for specific extraction tasks
2. Combine components for end-to-end document processing
3. Configure components through YAML files without code changes
4. Extend the system with new model implementations

For detailed information about installation and setup, see [Installation and Setup](#2). For specific examples of using these components, see [Example Usage](#8).

---

