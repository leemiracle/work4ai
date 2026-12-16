<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/PDF-Extract-Kit · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)

</details>



PDF-Extract-Kit is a powerful open-source toolkit designed to efficiently extract high-quality content from complex and diverse PDF documents. It integrates state-of-the-art models for document parsing tasks such as layout detection, formula detection, formula recognition, OCR, and table recognition through a modular architecture. This toolkit enables users to process various document types including academic papers, textbooks, research reports, and financial reports with high accuracy.

For information on how to install and configure the toolkit, see [Installation and Setup](#2).

## Key Features

- **Integration of Leading Document Parsing Models**: Incorporates state-of-the-art models for layout detection, formula detection, formula recognition, OCR, and table recognition.
- **High-Quality Parsing Across Diverse Documents**: Fine-tuned with diverse document annotation data to deliver high-quality results across various complex document types.
- **Modular Design**: The flexible modular design allows users to easily combine and construct various applications by modifying configuration files with minimal code.
- **Comprehensive Evaluation Benchmarks**: Provides diverse and comprehensive PDF evaluation benchmarks, enabling users to choose the most suitable model based on evaluation results.

Sources: [README.md:25-31]()

## System Architecture

PDF-Extract-Kit follows a modular architecture where PDF documents are processed through specialized tasks, producing structured output that can be used for various applications.

**System Architecture Diagram**
```mermaid
graph TD
    subgraph "PDF-Extract-Kit Pipeline"
        PDF["PDF Document"] --> PDFProc["PDF Processor"]
        PDFProc --> Images["Page Images"]
        
        Images --> TaskSystem["Task System"]
        
        subgraph "Task Registry System"
            LDT["LayoutDetectionTask"]
            FDT["FormulaDetectionTask"]
            FRT["FormulaRecognitionTask"]
            OCRT["OCRTask"]
            TRT["TableParsingTask"]
            RO["Reading Order (Coming Soon)"]
        end
        
        TaskSystem --> Results["Structured Results"]
        Results --> Applications["Applications\n(PDF2Markdown, DocQA, etc.)"]
    end
```

Sources: [README.md:23-40]()

## Core Components and Task System

PDF-Extract-Kit organizes document parsing capabilities into distinct tasks, each addressing a specific aspect of document understanding. Each task is implemented as a class that is registered in a central registry for easy access and configuration.

**Task and Model Registry System**
```mermaid
graph TD
    subgraph "Registration System"
        MR["MODEL_REGISTRY"]
        TR["TASK_REGISTRY"]
    end
    
    subgraph "Models"
        LD1["LayoutDetectionYOLO"]
        LD2["LayoutDetectionLayoutlmv3"] 
        FD["FormulaDetectionYOLO"]
        FR["FormulaRecognitionUniMERNet"]
        OCR["OCR_PPOCR"]
        TP["TableParsingStructEqTable"]
    end
    
    LD1 -->|"register('layout_detection_yolo')"| MR
    LD2 -->|"register('layout_detection_layoutlmv3')"| MR
    FD -->|"register('formula_detection_yolo')"| MR
    FR -->|"register('formula_recognition_unimernet')"| MR
    OCR -->|"register('ocr_ppocr')"| MR
    TP -->|"register('table_parsing_struct_eqtable')"| MR
    
    subgraph "Tasks"
        T1["LayoutDetectionTask"] -->|"register('layout_detection')"| TR
        T2["FormulaDetectionTask"] -->|"register('formula_detection')"| TR
        T3["FormulaRecognitionTask"] -->|"register('formula_recognition')"| TR
        T4["OCRTask"] -->|"register('ocr')"| TR
        T5["TableParsingTask"] -->|"register('table_parsing')"| TR
    end
```

Sources: [README.md:40-49]()

### Task Types and Supported Models

The following table summarizes the main tasks supported by PDF-Extract-Kit and their corresponding models:

| **Task Type** | **Description** | **Models** |
|---------------|-----------------|------------|
| **Layout Detection** | Locates different elements in a document: images, tables, text, titles, formulas | `DocLayout-YOLO`, `YOLO-v10`, `LayoutLMv3` |
| **Formula Detection** | Locates formulas in documents: inline and block formulas | `YOLOv8` |
| **Formula Recognition** | Recognizes formula images into LaTeX source code | `UniMERNet` |
| **OCR** | Extracts text content from images (includes location and recognition) | `PaddleOCR` |
| **Table Recognition** | Recognizes table images into corresponding source code (LaTeX/HTML/Markdown) | `PaddleOCR+TableMaster`, `StructEqTable` |
| **Reading Order** | Sorts and concatenates discrete text paragraphs | Coming Soon! |

Sources: [README.md:42-49]()

## Execution Flow

PDF-Extract-Kit provides dedicated scripts and configuration files for each task, allowing flexible execution and integration of tasks into more complex workflows.

**Execution Flow Diagram**
```mermaid
graph LR
    subgraph "Scripts"
        LD_S["layout_detection.py"]
        FD_S["formula_detection.py"]
        FR_S["formula_recognition.py"]
        OCR_S["ocr.py"]
        TR_S["table_parsing.py"]
    end
    
    subgraph "Configs"
        LD_C["layout_detection.yaml"]
        FD_C["formula_detection.yaml"]
        FR_C["formula_recognition.yaml"]
        OCR_C["ocr.yaml"]
        TR_C["table_parsing.yaml"]
    end
    
    LD_S --> LD_C
    FD_S --> FD_C
    FR_S --> FR_C
    OCR_S --> OCR_C
    TR_S --> TR_C
    
    subgraph "Project Integration"
        P2M["pdf2markdown.yaml"]
        RP["run_project.py"]
    end
    
    LD_C -.-> P2M
    FD_C -.-> P2M
    FR_C -.-> P2M
    OCR_C -.-> P2M
    TR_C -.-> P2M
    P2M --> RP
```

Sources: [README.md:89-140]()

## Data Processing Pipeline

The data flow through the processing pipeline illustrates how PDF documents are transformed into structured content:

**Data Flow Diagram**
```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFtoImages["PDF to Images"]
    PDFtoImages --> LayoutDet["Layout Detection"]
    
    LayoutDet --> |"Text Regions"| OCR["OCR"]
    LayoutDet --> |"Formula Regions"| FormulaDet["Formula Detection"]
    LayoutDet --> |"Table Regions"| TableRec["Table Recognition"]
    
    FormulaDet --> FormulaRec["Formula Recognition"]
    
    OCR --> |"Text Content"| Results["Results Assembly"]
    FormulaRec --> |"LaTeX Formulas"| Results
    TableRec --> |"Table Structure"| Results
    
    Results --> Output["Structured Output\n(Markdown/JSON)"]
```

Sources: [README.md:25-36]()

## Applications and Use Cases

PDF-Extract-Kit can be used for various applications, including:

- **PDF to Markdown Conversion**: Converting PDF documents to structured Markdown format
- **Document Q&A**: Building question-answering systems for document understanding
- **Document Translation**: Translating documents while preserving their structure
- **Custom Document Processing Pipelines**: Creating specialized document processing workflows

For users specifically interested in high-quality document content extraction (e.g., converting PDFs to Markdown), the PDF-Extract-Kit team also provides [MinerU](https://github.com/opendatalab/MinerU), which combines the high-quality predictions from PDF-Extract-Kit with specialized engineering optimizations for more convenient and efficient content extraction.

Sources: [README.md:34-36](), [README.md:143-144]()

## Dependencies

PDF-Extract-Kit has the following core dependencies:

- `omegaconf`: For configuration management
- `PyMuPDF`: For PDF processing
- `ultralytics`: For YOLO-based detection models
- `doclayout-yolo`: For layout detection
- `unimernet`: For formula recognition
- `paddlepaddle` and `paddleocr`: For OCR capabilities
- `struct-eqtable`: For table recognition
- `lmdeploy`: For model deployment

Sources: [requirements.txt:1-10](), [requirements-cpu.txt:1-9]()

For detailed instructions on installation, model weights download, and usage, see [Installation and Setup](#2).

For a deeper understanding of the system architecture and component interactions, see [System Architecture](#3).

---

