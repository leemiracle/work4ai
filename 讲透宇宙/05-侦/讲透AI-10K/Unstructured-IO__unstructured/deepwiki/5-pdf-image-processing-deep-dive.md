<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 5 PDF/Image Processing Deep Dive · fetched 2026-11-19 -->

# PDF/Image Processing Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [test_unstructured/partition/pdf_image/test_image.py](test_unstructured/partition/pdf_image/test_image.py)
- [test_unstructured/partition/pdf_image/test_merge_elements.py](test_unstructured/partition/pdf_image/test_merge_elements.py)
- [test_unstructured/partition/pdf_image/test_ocr.py](test_unstructured/partition/pdf_image/test_ocr.py)
- [test_unstructured/partition/pdf_image/test_pdf.py](test_unstructured/partition/pdf_image/test_pdf.py)
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py](test_unstructured/partition/pdf_image/test_pdf_image_utils.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py](test_unstructured/partition/pdf_image/test_pdfminer_processing.py)
- [test_unstructured/partition/utils/ocr_models/test_ocr_interface.py](test_unstructured/partition/utils/ocr_models/test_ocr_interface.py)
- [unstructured/partition/pdf_image/ocr.py](unstructured/partition/pdf_image/ocr.py)
- [unstructured/partition/pdf_image/pdf_image_utils.py](unstructured/partition/pdf_image/pdf_image_utils.py)
- [unstructured/partition/pdf_image/pdfminer_processing.py](unstructured/partition/pdf_image/pdfminer_processing.py)
- [unstructured/partition/pdf_image/pdfminer_utils.py](unstructured/partition/pdf_image/pdfminer_utils.py)
- [unstructured/partition/utils/config.py](unstructured/partition/utils/config.py)
- [unstructured/partition/utils/constants.py](unstructured/partition/utils/constants.py)
- [unstructured/partition/utils/ocr_models/ocr_interface.py](unstructured/partition/utils/ocr_models/ocr_interface.py)
- [unstructured/partition/utils/ocr_models/paddle_ocr.py](unstructured/partition/utils/ocr_models/paddle_ocr.py)
- [unstructured/partition/utils/ocr_models/tesseract_ocr.py](unstructured/partition/utils/ocr_models/tesseract_ocr.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides comprehensive technical documentation of the PDF and image partitioning pipeline, the most complex processing system in the `unstructured` library. It covers the complete flow from strategy selection through text extraction, OCR, object detection, layout merging, and final element generation.

**Relationships to other pages:**
- For high-level partitioning concepts and entry points, see [Core Partitioning System](#2)
- For element type definitions and metadata structures, see [Elements and Data Model](#3)
- For evaluation metrics specific to PDF processing, see [Metrics and Evaluation](#9)
- For chunking strategies that operate on PDF outputs, see [Chunking System](#7)

**Key characteristics of this pipeline:**
- Handles both PDF and image formats through unified code paths.
- Combines multiple extraction techniques: PDFMiner for embedded text, object detection (e.g., YOLOX) for layout, and OCR for non-extractable text.
- Employs sophisticated merging algorithms to produce optimal results by reconciling inferred and extracted layouts.
- Highly configurable through environment variables (`ENVConfig`) and function parameters.

---

## High-Level Architecture

### Entry Points and Flow

The PDF/Image processing pipeline can be invoked through multiple entry points that converge to a common processing path. The core logic resides in `_partition_pdf_or_image_local` [unstructured/partition/pdf.py:592-880](), which orchestrates the interaction between extraction models and OCR agents.

```mermaid
graph TB
    subgraph "Entry Points"
        PartitionPDF["partition_pdf()<br/>pdf.py:130-253"]
        PartitionImage["partition_image()<br/>image.py:17-119"]
        PartitionAuto["partition()<br/>auto.py:30-293"]
    end
    
    subgraph "Unified Processing"
        PartitionPdfOrImage["partition_pdf_or_image()<br/>pdf.py:256-400"]
        StrategyDetermine["determine_pdf_or_image_strategy()<br/>strategies.py:24-90"]
    end
    
    subgraph "Strategy-Specific Paths"
        Fast["FAST Strategy<br/>extractable_elements()<br/>pdf.py:403-424"]
        HiRes["HI_RES Strategy<br/>_partition_pdf_or_image_local()<br/>pdf.py:592-880"]
        OcrOnly["OCR_ONLY Strategy<br/>_partition_pdf_or_image_with_ocr()"]
    end
    
    subgraph "Core Processing Components"
        PDFMiner["PDFMiner Extraction<br/>process_file_with_pdfminer()<br/>pdfminer_processing.py:43-54"]
        ObjectDetection["Object Detection<br/>process_file_with_model()"]
        OCR["OCR Processing<br/>process_file_with_ocr()<br/>ocr.py:105-148"]
        Merge["Layout Merging<br/>array_merge_inferred_layout_with_extracted_layout()"]
    end
    
    PartitionPDF --> PartitionPdfOrImage
    PartitionImage --> PartitionPdfOrImage
    PartitionAuto --> PartitionPDF
    PartitionAuto --> PartitionImage
    
    PartitionPdfOrImage --> StrategyDetermine
    StrategyDetermine -->|fast| Fast
    StrategyDetermine -->|hi_res| HiRes
    StrategyDetermine -->|ocr_only| OcrOnly
    
    HiRes --> PDFMiner
    HiRes --> ObjectDetection
    HiRes --> Merge
    HiRes --> OCR
    
    Fast --> PDFMiner
    OcrOnly --> OCR
```

**Sources:** 
- [unstructured/partition/pdf_image/pdfminer_processing.py:43-54]()
- [unstructured/partition/pdf_image/ocr.py:105-148]()
- [test_unstructured/partition/pdf_image/test_pdf.py:206-208]()

### Key Function Signatures

| Function | Purpose | Location |
|----------|---------|----------|
| `process_file_with_pdfminer()` | Core PDFMiner entry point for text/link extraction | [unstructured/partition/pdf_image/pdfminer_processing.py:43-54]() |
| `process_file_with_ocr()` | Main OCR processing loop for files | [unstructured/partition/pdf_image/ocr.py:105-148]() |
| `save_elements()` | Utility to save extracted images/tables to disk or payload | [unstructured/partition/pdf_image/pdf_image_utils.py:117-136]() |
| `convert_pdf_to_image()` | PDF rendering utility wrapping `unstructured-inference` | [unstructured/partition/pdf_image/pdf_image_utils.py:58-83]() |

**Sources:**
- [unstructured/partition/pdf_image/pdfminer_processing.py:43-54]()
- [unstructured/partition/pdf_image/ocr.py:105-148]()
- [unstructured/partition/pdf_image/pdf_image_utils.py:58-136]()

---

## PDFMiner Text Extraction Pipeline

For details, see [PDFMiner Text Extraction](#5.2).

### Extraction Flow

PDFMiner extraction is handled via `process_file_with_pdfminer`, which generates an extracted layout and links. It handles complex PDF features like CMaps for character encoding [unstructured/partition/pdf_image/pdfminer_utils.py:46-132]() and AcroForm widgets [unstructured/partition/pdf_image/pdfminer_processing.py:30-34]().

**Sources:**
- [unstructured/partition/pdf_image/pdfminer_processing.py:43-54]()
- [unstructured/partition/pdf_image/pdfminer_utils.py:46-132]()

### PDFMiner Configuration

The `PDFMinerConfig` class controls text extraction behavior:

```python
# From pdfminer_utils.py:23-23
class PDFMinerConfig(BaseModel):
    line_overlap: Optional[float] = None
    word_margin: Optional[float] = None
    line_margin: Optional[float] = None
    char_margin: Optional[float] = None
```

**Sources:**
- [unstructured/partition/pdf_image/pdfminer_utils.py:23-23]()

---

## OCR Processing Architecture

For details, see [OCR Agents and Configuration](#5.3).

### OCR Agent System

The system uses an `OCRAgent` abstract base class to support multiple backends.

```mermaid
graph TB
    subgraph "OCR Agent Interface"
        OCRAgent["OCRAgent (ABC)<br/>ocr_interface.py"]
    end
    
    subgraph "Concrete Implementations"
        Tesseract["OCRAgentTesseract<br/>tesseract_ocr.py"]
        Paddle["OCRAgentPaddle<br/>paddle_ocr.py"]
        GoogleVision["OCRAgentGoogleVision<br/>google_vision_ocr.py"]
    end
    
    subgraph "Configuration"
        EnvConfig["ENVConfig<br/>config.py:26-203"]
        OCRAgentEnv["OCR_AGENT env var<br/>config.py:110-112"]
    end
    
    OCRAgent --> Tesseract
    OCRAgent --> Paddle
    OCRAgent --> GoogleVision
    
    EnvConfig --> OCRAgentEnv
    OCRAgentEnv --> Tesseract
    OCRAgentEnv --> Paddle
```

**Sources:**
- [unstructured/partition/utils/ocr_models/ocr_interface.py:1-33]()
- [unstructured/partition/utils/config.py:110-112]()
- [unstructured/partition/pdf_image/ocr.py:111-117]()

### Tesseract Optimization

Tesseract performance is optimized by scaling images based on estimated text height. Configuration parameters like `TESSERACT_MIN_TEXT_HEIGHT` and `TESSERACT_MAX_TEXT_HEIGHT` determine if an image needs to be zoomed to reach the `TESSERACT_OPTIMUM_TEXT_HEIGHT`.

**Sources:**
- [unstructured/partition/utils/config.py:77-97]()
- [test_unstructured/partition/pdf_image/test_ocr.py:35-38]()

---

## Layout Detection and Merging Algorithm

For details, see [Layout Detection and Merging Algorithm](#5.4).

### Vectorized Merging Rules

The system employs a series of rules to reconcile extracted text (from PDFMiner) with inferred layout (from models like YOLOX). Key logic is found in `_merge_extracted_into_inferred_when_almost_the_same` [unstructured/partition/pdf_image/pdfminer_processing.py:138-180]() and `aggregate_embedded_text_by_block` [unstructured/partition/pdf_image/pdfminer_processing.py:20-22]().

| Rule | Function | Purpose |
|------|----------|---------|
| **Rule 1** | `_merge_extracted_into_inferred_when_almost_the_same` | Merges regions with high IOU. |
| **Rule 2** | `_mark_non_table_inferred_for_removal_if_has_subregion_relationship` | Removes redundant inferred elements. |
| **Rule 3** | `aggregate_embedded_text_by_block` | Aggregates text for image-like elements (Table, Figure). |

**Sources:**
- [unstructured/partition/pdf_image/pdfminer_processing.py:138-180]()
- [unstructured/partition/pdf_image/pdfminer_processing.py:20-22]()
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py:194-200]()

---

## Element Extraction and Image Processing

For details, see [Element Extraction and Image Processing](#5.5).

### Saving Visual Elements

The `save_elements` function [unstructured/partition/pdf_image/pdf_image_utils.py:117-136]() handles the extraction of `Image` and `Table` categories. It uses `pad_bbox` [unstructured/partition/pdf_image/pdf_image_utils.py:101-114]() to add padding around elements before cropping.

**Sources:**
- [unstructured/partition/pdf_image/pdf_image_utils.py:101-136]()
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py:163-171]()

### PDF Rendering

PDF pages are rendered into images using `convert_pdf_to_image` [unstructured/partition/pdf_image/pdf_image_utils.py:58-83](). If the page is too large, it raises a `UnprocessableEntityError` wrapping the underlying `PdfRenderTooLargeError`.

**Sources:**
- [unstructured/partition/pdf_image/pdf_image_utils.py:58-83]()
- [test_unstructured/partition/pdf_image/test_pdf_image_utils.py:67-74]()

---

## Configuration Reference

### Key Environment Variables (`ENVConfig`)

| Variable | Default | Purpose |
|----------|---------|---------|
| `PDF_RENDER_DPI` | 200 | Resolution for rendering PDF pages. |
| `OCR_AGENT` | `tesseract` | Default OCR implementation. |
| `TESSERACT_MIN_TEXT_HEIGHT` | 12 | Minimum height for OCR quality. |
| `TESSERACT_CHARACTER_CONFIDENCE_THRESHOLD` | 0.0 | Filter for low-confidence OCR results. |
| `EXTRACT_IMAGE_BLOCK_CROP_HORIZONTAL_PAD` | 0 | Padding for saved image elements. |

**Sources:**
- [unstructured/partition/utils/config.py:26-203]()
- [unstructured/partition/utils/constants.py:24-25]()

---

