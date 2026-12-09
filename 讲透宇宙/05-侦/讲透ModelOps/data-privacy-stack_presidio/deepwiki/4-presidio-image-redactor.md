<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · page 4 Presidio Image Redactor · fetched 2026-11-28 -->

# Presidio Image Redactor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/presidio-analyzer-transformers/devcontainer.json](.devcontainer/presidio-analyzer-transformers/devcontainer.json)
- [.devcontainer/presidio-analyzer/devcontainer.json](.devcontainer/presidio-analyzer/devcontainer.json)
- [.devcontainer/presidio-anonymizer/devcontainer.json](.devcontainer/presidio-anonymizer/devcontainer.json)
- [.devcontainer/presidio-image-redactor/devcontainer.json](.devcontainer/presidio-image-redactor/devcontainer.json)
- [docs/image-redactor/index.md](docs/image-redactor/index.md)
- [presidio-analyzer/install_dependencies.sh](presidio-analyzer/install_dependencies.sh)
- [presidio-image-redactor/Dockerfile](presidio-image-redactor/Dockerfile)
- [presidio-image-redactor/Dockerfile.dev](presidio-image-redactor/Dockerfile.dev)
- [presidio-image-redactor/presidio_image_redactor/__init__.py](presidio-image-redactor/presidio_image_redactor/__init__.py)
- [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py](presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py)
- [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py](presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py)
- [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py](presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py)
- [presidio-image-redactor/presidio_image_redactor/ocr.py](presidio-image-redactor/presidio_image_redactor/ocr.py)
- [presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py](presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py)
- [presidio-image-redactor/tests/conftest.py](presidio-image-redactor/tests/conftest.py)
- [presidio-image-redactor/tests/engine_test_utils.py](presidio-image-redactor/tests/engine_test_utils.py)
- [presidio-image-redactor/tests/integration/methods.py](presidio-image-redactor/tests/integration/methods.py)
- [presidio-image-redactor/tests/integration/test_image_analyzer_engine_integration.py](presidio-image-redactor/tests/integration/test_image_analyzer_engine_integration.py)
- [presidio-image-redactor/tests/integration/test_image_redactor_engine.py](presidio-image-redactor/tests/integration/test_image_redactor_engine.py)
- [presidio-image-redactor/tests/test_document_intelligence_ocr.py](presidio-image-redactor/tests/test_document_intelligence_ocr.py)
- [presidio-image-redactor/tests/test_image_analyzer_engine.py](presidio-image-redactor/tests/test_image_analyzer_engine.py)

</details>



The `presidio-image-redactor` package provides capabilities for detecting and redacting Personally Identifiable Information (PII) within images. It utilizes Optical Character Recognition (OCR) to extract text, identifies sensitive entities using the Presidio `AnalyzerEngine`, and maps those entities back to image coordinates for visual redaction.

---

### High-Level Architecture

The image redaction process follows a pipeline where images are preprocessed, analyzed for text via OCR, and then masked. The system bridges the gap between visual pixel data ("Image Space") and natural language processing ("Code Entity Space").

**Image Redaction Data Flow**

```mermaid
graph TD
    subgraph "ImageSpace"
        Input["InputImage(PIL/Numpy)"]
        Output["RedactedImage"]
    end

    subgraph "presidio-image-redactor(CodeSpace)"
        IP["ImagePreprocessor"]
        OCR["OCRBackend(Tesseract/Azure)"]
        IAE["ImageAnalyzerEngine.analyze()"]
        IRE["ImageRedactorEngine.redact()"]
    end

    subgraph "presidio-analyzer"
        AE["AnalyzerEngine.analyze()"]
    end

    Input --> IP
    IP --> OCR
    OCR -- "OCRDict(Text+Bboxes)" --> IAE
    IAE -- "TextString" --> AE
    AE -- "List[RecognizerResult]" --> IAE
    IAE -- "List[ImageRecognizerResult]" --> IRE
    IRE -- "Draw.rectangle()" --> Output
```

**Sources:**
- [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:43-84]()
- [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:28-81]()
- [presidio-image-redactor/presidio_image_redactor/image_processing_engine.py:16-41]()

---

### Core Components

The package is built around specialized engines that handle the transition from image pixels to text analysis and back to bounding boxes.

| Component | Responsibility |
| :--- | :--- |
| `ImageAnalyzerEngine` | Orchestrates OCR and the `AnalyzerEngine` to find PII in images. [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:15-41]() |
| `ImageRedactorEngine` | High-level API to perform both detection and visual redaction (masking) on images. [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:11-27]() |
| `OCR` (Abstract) | Interface for text extraction backends. [presidio-image-redactor/presidio_image_redactor/ocr.py:4-16]() |
| `TesseractOCR` | Default OCR implementation using Tesseract. [presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py:6-18]() |
| `DocumentIntelligenceOCR` | Cloud-based OCR using Azure AI Document Intelligence. [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py:21-52]() |
| `ImagePreprocessor` | Handles image scaling and enhancement (e.g., Bilateral Filter, Adaptive Threshold) to improve OCR accuracy. [presidio-image-redactor/presidio_image_redactor/image_processing_engine.py:16-41]() |

**Code Entity Mapping**

```mermaid
classDiagram
    class ImageRedactorEngine {
        +redact(image, fill)
        +redact_and_return_bbox(image, fill)
        -bbox_processor BboxProcessor
    }
    class ImageAnalyzerEngine {
        +analyze(image, ocr_kwargs)
        +map_analyzer_results_to_bounding_boxes()
        -ocr OCR
    }
    class OCR {
        <<abstract>>
        +perform_ocr(image)
        +get_text_from_ocr_dict(ocr_dict)
    }
    class TesseractOCR {
        +perform_ocr(image)
    }
    class DocumentIntelligenceOCR {
        +perform_ocr(image)
        -client DocumentAnalysisClient
    }

    ImageRedactorEngine --> ImageAnalyzerEngine : uses
    ImageAnalyzerEngine --> OCR : uses
    OCR <|-- TesseractOCR
    OCR <|-- DocumentIntelligenceOCR
```

**Sources:**
- [presidio-image-redactor/presidio_image_redactor/__init__.py:6-21]()
- [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:11-27]()
- [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py:21-75]()

---

### Standard Image Redaction

Standard image redaction focuses on common image formats (PNG, JPEG, etc.). The `ImageAnalyzerEngine` extracts text and identifies PII locations as `ImageRecognizerResult` objects, which include coordinate properties like `left`, `top`, `width`, and `height`.

The engine supports:
*   **OCR Confidence Thresholding**: Filtering out low-confidence text detections using `threshold_ocr_result` before PII analysis. [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:87-109]()
*   **Ad-hoc Recognizers**: Passing custom `PatternRecognizer` objects specifically for a single image request to the `redact` or `redact_and_return_bbox` methods. [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:28-48]()
*   **Allow Lists**: Excluding specific words from being redacted even if they are detected as PII by mapping results to bounding boxes only if not in the allow list. [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:133-150]()
*   **REST API**: A Flask-based server provides a `/redact` endpoint for remote image processing. [presidio-image-redactor/docs/image-redactor/index.md:94-116]()

For a detailed walkthrough of standard image processing, bounding box handling, and the REST API, see [Standard Image Redaction](#4.1).

**Sources:**
- [presidio-image-redactor/presidio_image_redactor/image_analyzer_engine.py:43-84]()
- [presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py:83-115]()
- [presidio-image-redactor/presidio_image_redactor/entities.py:1-20]()

---

### DICOM Image Redaction

Presidio provides specialized support for medical imaging through the `DicomImageRedactorEngine`. Unlike standard images, DICOM files contain both pixel data and extensive metadata (Tags) which often contain PHI.

Key features of the DICOM pipeline:
*   **Metadata Integration**: The engine is designed to redact text PII present as pixels in DICOM images, though it is recommended to redact pixels before scrubbing metadata. [presidio-image-redactor/docs/image-redactor/index.md:11-17]()
*   **Pixel Data Redaction**: Specifically targets text PII present as pixels in medical scans using `redact` or `redact_from_file` methods. [presidio-image-redactor/docs/image-redactor/index.md:120-150]()
*   **Verification**: The `DicomImagePiiVerifyEngine` allows for comparing redaction results against ground truth for clinical validation. [presidio-image-redactor/presidio_image_redactor/__init__.py:15-15]()

For details on the DICOM pipeline, metadata-augmented detection, and medical evaluation metrics, see [DICOM Image Redaction](#4.2).

**Sources:**
- [presidio-image-redactor/presidio_image_redactor/__init__.py:14-15]()
- [presidio-image-redactor/docs/image-redactor/index.md:120-150]()

---

### Deployment and Requirements

The image redactor requires an OCR engine to function.

*   **Tesseract OCR**: The default engine. Requires Tesseract (tested with v5.2.0) to be installed on the host or container. [presidio-image-redactor/docs/image-redactor/index.md:22-26]()
*   **Azure Document Intelligence**: An alternative cloud-based OCR that requires an Azure subscription and `DOCUMENT_INTELLIGENCE_ENDPOINT` environment variables. [presidio-image-redactor/presidio_image_redactor/document_intelligence_ocr.py:59-72]()
*   **Docker**: A pre-built container is available at `ghcr.io/data-privacy-stack/presidio-image-redactor`. [presidio-image-redactor/docs/image-redactor/index.md:47-52]()

**Sources:**
- [presidio-image-redactor/docs/image-redactor/index.md:152-185]()
- [presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py:6-18]()

---

