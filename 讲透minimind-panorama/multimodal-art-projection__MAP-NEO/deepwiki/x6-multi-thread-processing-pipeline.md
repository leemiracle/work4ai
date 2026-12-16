<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/MAP-NEO · extra page Multi-thread Processing Pipeline · fetched 2026-11-26 -->

# Multi-thread Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matrix/document-convert/multi_thread_process_to_doc.py](Matrix/document-convert/multi_thread_process_to_doc.py)
- [Matrix/document-convert/readme.md](Matrix/document-convert/readme.md)

</details>



## Purpose and Scope

This document describes the multi-thread processing pipeline within the MAP-NEO document conversion system. This pipeline is responsible for transforming PDF documents and scanned images into structured formats suitable for LLM training, using parallel processing techniques to improve efficiency. The pipeline handles layout analysis, text extraction, table detection, formula recognition, and optional LLM-based post-processing.

For information about the overall Document Conversion System, see [Document Conversion System](#2.2). For details on OCR and Layout Analysis specifically, see [OCR and Layout Analysis](#2.2.2).

Sources: [Matrix/document-convert/readme.md:3-9]()

## System Architecture

### High-Level Pipeline Architecture

```mermaid
flowchart TD
    subgraph "multi_thread_process_to_doc.py"
        A["PDF Input"] --> B["Process Pool"]
        B --> |"Initialize Models"| C["Layout Detection"]
        C --> D["Element Processing"]
        D --> E["Text Recognition"]
        D --> F["Table Processing"]
        D --> G["Formula Recognition"]
        H["Optional LLM Post-Processing"] --> I["Output Generation"]
        E --> I
        F --> I
        G --> I
        I --> J["Markdown/DOCX Output"]
    end
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:5-16](), [Matrix/document-convert/readme.md:7-8]()

The multi-thread processing pipeline leverages parallel computing to efficiently process PDF documents. It uses Python's `multiprocessing.Pool` to distribute work across multiple processes, each handling a separate PDF document concurrently.

## Core Components

### Components and Responsibilities

```mermaid
flowchart LR
    subgraph "Pipeline Components"
        A["load_model()"] --> |"Initializes"| B["layout_model"]
        A --> |"Initializes"| C["det_model/rec_model"]
        A --> |"Initializes"| D["table_structurer"]
        A --> |"Initializes"| E["Analyzer"]
        
        F["process_predict()"] --> |"Uses"| B
        F --> |"Uses"| C
        F --> |"Uses"| D
        F --> |"Uses"| E
        
        F --> G["text_system()"]
        F --> H["AsyncLLMQueryHandler"]
        
        I["Pool.map()"] --> |"Invokes"| F
    end
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:34-152](), [Matrix/document-convert/multi_thread_process_to_doc.py:180-337]()

The pipeline consists of several key components:

1. **Model Loading Subsystem**: Initializes all required models in each process
   - Layout detection model
   - Text detection model
   - Text recognition model
   - Table analysis model
   - Formula recognition model

2. **Image Processing Functions**: Processes images extracted from PDFs
   - Layout analysis to identify document elements
   - Text detection and recognition
   - Table detection and structure extraction
   - Formula recognition

3. **Post-Processing Components**: Formats and enhances the extracted content
   - Optional LLM-based text correction
   - Conversion to markdown/DOCX output

## Processing Workflow

### Detailed Processing Flow

```mermaid
sequenceDiagram
    participant MC as "Main Process"
    participant PP as "Process Pool"
    participant WP as "Worker Process"
    participant LD as "Layout Detector"
    participant TR as "Text Recognizer"
    participant TA as "Table Analyzer"
    participant FR as "Formula Recognizer"
    participant LLM as "LLM Post-Processor"
    
    MC->>PP: Initialize with process_num
    MC->>PP: Load models in each process
    MC->>PP: Map PDFs to processes
    PP->>WP: process_predict(pdf_info)
    WP->>WP: Read images from PDF
    loop For each image
        WP->>LD: Detect layout elements
        LD-->>WP: Return layout results
        loop For each layout region
            WP->>WP: Extract region ROI
            alt is table region
                WP->>TA: Process table structure
                WP->>TR: Recognize text in table
                TA-->>WP: Return table structure
                TR-->>WP: Return text results
                WP->>WP: Match text with structure
            else is text/title/other region
                WP->>FR: Check for formulas
                alt contains formulas
                    FR-->>WP: Return formula text
                    WP->>TR: Recognize remaining text
                else no formulas
                    WP->>TR: Recognize all text
                end
                TR-->>WP: Return text results
            end
        end
    end
    opt post_process enabled
        WP->>LLM: Send for post-processing
        LLM-->>WP: Return improved text
    end
    WP->>WP: Convert to markdown/DOCX
    WP-->>MC: Return processing results
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:180-337](), [Matrix/document-convert/multi_thread_process_to_doc.py:405-412]()

## Implementation Details

### Multiprocessing Implementation

The pipeline utilizes Python's `multiprocessing.Pool` to create multiple worker processes. Each process independently loads all required models and processes assigned PDF documents. This approach allows for efficient parallel processing across multiple CPU cores and GPU devices.

Key implementation aspects:

1. A process pool is initialized with a specified number of worker processes
2. Each worker process loads all required models during initialization
3. PDF documents are distributed among the worker processes
4. Each process handles the entire conversion pipeline for its assigned documents

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:405-412]()

### Model Loading and Initialization

The `load_model()` function initializes all required models in each worker process:

```mermaid
flowchart TB
    subgraph "load_model()"
        A["Layout Model"] --> |"PP-StructureV2Layout"| B["layout_model"]
        C["Detection Model"] --> |"DBDetector"| D["det_model"]
        E["Recognition Model"] --> |"Recognizer"| F["rec_model"]
        G["Table Detection"] --> |"table()"| H["table_structurer"]
        I["Formula Recognition"] --> |"Latex2Text"| J["Analyzer"]
    end
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:34-152]()

The function configures models with appropriate runtime options, including:
- GPU device selection
- Threading parameters
- Batch size settings
- Model-specific thresholds and parameters

### Document Processing Pipeline

The main processing function, `process_predict()`, handles the complete document conversion workflow:

1. **Image Reading**: Extracts images from the PDF document
2. **Layout Analysis**: Identifies different elements in each page (text, titles, tables, figures)
3. **Element Processing**: Processes each detected element based on its type:
   - Tables are processed by the table analyzer
   - Text regions are processed by the OCR system
   - Formulas are processed by the formula recognizer
4. **Result Collection**: Aggregates results from all elements and pages
5. **Post-Processing**: Optionally enhances text quality using LLM-based correction
6. **Output Generation**: Converts the structured results to markdown or DOCX format

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:180-337]()

### Table Processing

For table regions, the pipeline performs specialized processing:

1. Table structure analysis using `table_structurer`
2. Text detection and recognition within the table region
3. Matching recognized text with the detected table structure
4. Generating HTML representation of the table

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:206-227]()

### Text and Formula Processing

For text regions, the pipeline:

1. Checks for mathematical formulas using `Analyzer.recognize_by_cnstd()`
2. Processes any detected formulas
3. Performs text recognition on the remaining content
4. Sorts and combines the results

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:229-299]()

### LLM Post-Processing

When enabled, the pipeline uses an LLM to improve the quality of extracted text:

1. Creates an `AsyncLLMQueryHandler` instance
2. Processes extracted text using asynchronous LLM queries
3. Replaces original text with improved versions from the LLM

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:329-332](), [Matrix/document-convert/readme.md:36-36]()

## Usage and Configuration

### Command-Line Interface

The pipeline is executed through a command-line interface with various configuration options:

| Argument | Default | Description |
|----------|---------|-------------|
| `root_path` | (required) | Path to the folder containing PDF files |
| `--process-num` | 4 | Number of processes to use |
| `--layout-model-path` | models/picodet_lcnet_x1_0_fgd_layout_cdla_infer | Path to the layout model |
| `--det-path` | models/ch_PP-OCRv4_det_infer | Path to the detection model |
| `--rec-path` | models/ch_PP-OCRv4_rec_infer | Path to the recognition model |
| `--formula-path` | models/latex_rec.pth | Path to the LaTeX recognition model |
| `--anay-path` | models/mfd.pt | Path to the analysis model |
| `--rec-bs` | 16 | Recognition batch size |
| `--post-process` | False | Enable LLM post-processing |
| `--save-intermediate` | False | Save intermediate files during processing |
| `--visualize-layout` | False | Save layout visualization files |

Example usage:
```
python multi_thread_process_to_doc.py /path/to/pdfs --process-num 8 --post-process
```

Sources: [Matrix/document-convert/multi_thread_process_to_doc.py:344-390](), [Matrix/document-convert/readme.md:22-35]()

### Optimizing Performance

The performance of the pipeline can be tuned by adjusting several parameters:

1. **Process Count**: Increase or decrease the number of worker processes based on available CPU cores
2. **Recognition Batch Size**: Adjust the batch size for text recognition to balance memory usage and throughput
3. **GPU Resources**: The pipeline uses GPU acceleration when available, and performance scales with GPU capabilities

If GPU memory issues occur, reducing the process count can help prevent out-of-memory errors.

Sources: [Matrix/document-convert/readme.md:28-29]()

## Integration with Document Conversion System

The multi-thread processing pipeline is a core component of the larger document conversion system, which transforms various document formats into structured text suitable for LLM training. This pipeline specifically handles the parallel processing aspect, enabling efficient conversion of large document collections.

Sources: [Matrix/document-convert/readme.md:3-9]()

---

