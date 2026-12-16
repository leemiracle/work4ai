<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 4 AI and ML Models · fetched 2026-11-19 -->

# AI and ML Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/image_classification_engine_options.py](docling/datamodel/image_classification_engine_options.py)
- [docling/datamodel/object_detection_engine_options.py](docling/datamodel/object_detection_engine_options.py)
- [docling/experimental/models/table_crops_layout_model.py](docling/experimental/models/table_crops_layout_model.py)
- [docling/models/inference_engines/common/kserve_v2_types.py](docling/models/inference_engines/common/kserve_v2_types.py)
- [docling/models/inference_engines/image_classification/onnxruntime_engine.py](docling/models/inference_engines/image_classification/onnxruntime_engine.py)
- [docling/models/inference_engines/image_classification/transformers_engine.py](docling/models/inference_engines/image_classification/transformers_engine.py)
- [docling/models/inference_engines/object_detection/__init__.py](docling/models/inference_engines/object_detection/__init__.py)
- [docling/models/inference_engines/object_detection/base.py](docling/models/inference_engines/object_detection/base.py)
- [docling/models/inference_engines/object_detection/factory.py](docling/models/inference_engines/object_detection/factory.py)
- [docling/models/inference_engines/object_detection/hf_base.py](docling/models/inference_engines/object_detection/hf_base.py)
- [docling/models/inference_engines/object_detection/onnxruntime_engine.py](docling/models/inference_engines/object_detection/onnxruntime_engine.py)
- [docling/models/inference_engines/object_detection/transformers_engine.py](docling/models/inference_engines/object_detection/transformers_engine.py)
- [docling/models/inference_engines/vlm/base.py](docling/models/inference_engines/vlm/base.py)
- [docling/models/plugins/defaults.py](docling/models/plugins/defaults.py)
- [docling/models/stages/layout/layout_model.py](docling/models/stages/layout/layout_model.py)
- [docling/models/stages/layout/layout_object_detection_model.py](docling/models/stages/layout/layout_object_detection_model.py)

</details>



This page provides a high-level overview of the AI and ML model ecosystem within Docling. It describes the major categories of models used to process documents—including OCR, layout detection, table structure recognition, vision-language models (VLMs), enrichment, and ASR—and explains their roles, interactions, and runtime architecture. Detailed technical aspects and model-specific configurations are covered in the linked child pages.

---

## Overview

Docling's AI/ML ecosystem is designed around modular, stage-based processing. Each document processing stage is backed by specialized models and inference engines that transform raw document data into unified, structured representations for downstream AI workflows.

Models are configured via hierarchical configuration options, including `PipelineOptions`, stage-specific model presets, and `AcceleratorOptions` that manage device and performance settings [docling/datamodel/pipeline_options.py:59-75](). This flexibility supports multiple model families and inference engines per stage, facilitating best-fit deployment on diverse hardware.

### High-Level Configuration to Model Mapping

```mermaid
graph TD
    subgraph "Natural Language Space (Configuration)"
        DC["DocumentConverter"]
        DC --> PO["PipelineOptions"]
        PO --> AO["AcceleratorOptions"]
        PO --> MOpts["Model-Specific Options"]
    end

    subgraph "Code Entity Space (Models and Engines)"
        OCRM["BaseOcrModel\n(e.g. OcrAutoModel)"]
        LAYOUTM["LayoutObjectDetectionModel"]
        TABLEM["BaseTableStructureModel\n(e.g. GraniteVisionTableStructureModel)"]
        VLMM["BaseVlmModel\n(e.g. VlmConvertModel)"]
        ENRICHM["BaseItemAndImageEnrichmentModel"]
        ASRM["BaseAsrModel"]

        OCRM --> OCREng["Ocr Engines:\nTesseract, EasyOCR, RapidOCR, ..."]
        LAYOUTM --> ObjectDetEng["Object Detection Engines:\nTransformers, ONNX, KServe"]
        TABLEM --> TableFormer["TableFormer Models\nGraniteVision VLM"]
        VLMM --> VLMEng["VLM Engines:\nInline (Transformers, MLX, vLLM)\nAPI-based (Ollama, LM Studio)"]
        ENRICHM --> EnrichModels["Image Captioning, Chart Extraction,\nCode & Formula Detection"]
        ASRM --> WhisperEng["Whisper-based ASR Engines"]
    end

    MOpts -- "Configures" --> OCRM
    MOpts -- "Configures" --> LAYOUTM
    MOpts -- "Configures" --> TABLEM
    MOpts -- "Configures" --> VLMM
    MOpts -- "Configures" --> ENRICHM
    MOpts -- "Configures" --> ASRM
```

This diagram associates configuration concepts common to users and integrators (`DocumentConverter`, `PipelineOptions`, `AcceleratorOptions`) with the precise code entities implementing model runtimes. Stage models and inference engines encapsulate specific tasks like OCR or layout detection under the hood.

Sources: [docling/datamodel/pipeline_options.py:59-75](), [docling/models/plugins/defaults.py:1-84](), [docling/models/stages/layout/layout_object_detection_model.py:33-53]()

---

## Hardware Acceleration and Inference Engines

Docling meticulously manages hardware acceleration and inference runtimes via `AcceleratorOptions`, enabling efficient use of CPU, GPU (CUDA), Apple MPS, and other devices. Accelerator options influence device selection, numerical precision, and threading to optimize throughput [docling/datamodel/accelerator_options.py:13-111]().

Inference engines encapsulate backend-specific implementations for models:
- **Object Detection Engines** support `TransformersObjectDetectionEngine` and `OnnxRuntimeObjectDetectionEngine` runtimes and remote serving via KServe v2 APIs [docling/datamodel/object_detection_engine_options.py:17-76]().
- **Image Classification Engines** use Transformers and ONNX implementations with device-aware optimizations [docling/datamodel/image_classification_engine_options.py:1-74]().
- **VLM Inference Engines** include local inline engines (`transformers`, `mlx`, `vllm`) and remote API engines (`api`, `api_ollama`, `api_lmstudio`, `api_openai`) [docling/models/inference_engines/vlm/base.py:32-48]().

### Inference Engine to Options Relationship

```mermaid
graph LR
    subgraph "Object Detection Engines"
        TR["TransformersObjectDetectionEngine"]
        ORT["OnnxRuntimeObjectDetectionEngine"]
        KSERVE["ApiKserveV2ObjectDetectionEngine"]
    end

    subgraph "Options"
        TROPT["TransformersObjectDetectionEngineOptions"]
        ORTOPT["OnnxRuntimeObjectDetectionEngineOptions"]
        KSOPT["ApiKserveV2ObjectDetectionEngineOptions"]
    end

    TROPT --> TR
    ORTOPT --> ORT
    KSOPT --> KSERVE
```

Sources: [docling/datamodel/accelerator_options.py:13-111](), [docling/datamodel/object_detection_engine_options.py:17-76](), [docling/datamodel/image_classification_engine_options.py:1-74](), [docling/models/inference_engines/vlm/base.py:32-48]()

---

## OCR Models (4.1)

OCR models extract textual content from images and scanned pages. Docling supports multiple OCR engines integrated via a plugin architecture allowing flexible selection and fallbacks:
- Supported engines include Tesseract, EasyOCR, RapidOCR, macOS Vision OCR, NemotronOCR, and KServe v2 OCR [docling/models/plugins/defaults.py:5-26]().
- Auto-selection via `OcrAutoModel` dynamically chooses the best available engine based on the environment.

For details, see [OCR Models](#4.1).

Sources: [docling/models/plugins/defaults.py:5-26]()

---

## Layout and Table Structure Models (4.2)

Layout detection models localize and classify document regions such as paragraphs, headings, tables, and images.
- The primary layout detection stage is backed by `LayoutObjectDetectionModel`, utilizing object detection inference engines [docling/models/stages/layout/layout_object_detection_model.py:33-53]().
- Table structure models reconstruct logical table grid structures, including `TableStructureModel`, `TableStructureModelV2`, and `GraniteVisionTableStructureModel` [docling/models/plugins/defaults.py:67-84]().

For details, see [Layout and Table Structure Models](#4.2).

Sources: [docling/models/plugins/defaults.py:49-84](), [docling/models/stages/layout/layout_object_detection_model.py:33-53]()

---

## Vision Language Models (4.3)

Vision Language Models (VLMs) process page images to produce semantically rich structured text or markup outputs that go beyond standard OCR capabilities.
- Supports both inline execution engines (Transformers, MLX, vLLM) and API-based remote engines [docling/models/inference_engines/vlm/base.py:32-67]().
- Models are configured via stage specifications and pipeline options for document understanding tasks.

For details, see [Vision Language Models](#4.3).

Sources: [docling/models/inference_engines/vlm/base.py:32-67]()

---

## Enrichment Models (4.4)

Enrichment models add metadata annotations beyond raw text extraction:
- Picture classification, picture description, chart extraction, and code/formula detection [docling/models/plugins/defaults.py:29-46]().
- These models operate during pipeline enrichment phases after base text and layout extraction.

For details, see [Enrichment Models](#4.4).

Sources: [docling/models/plugins/defaults.py:29-46]()

---

## ASR Models (4.5)

Docling supports Automatic Speech Recognition (ASR) to transcribe speech content from audio and video documents using Whisper-based implementations.

For details, see [ASR Models](#4.5).

Sources: [docling/models/plugins/defaults.py:1-84]()

---

## Summary Table of Core Model Families

| Stage               | Model Family                        | Notable Models / Implementations                        |
|---------------------|-----------------------------------|---------------------------------------------------------|
| OCR                 | Multiple OCR Engines               | `OcrAutoModel`, Tesseract, EasyOCR, RapidOCR, NemotronOCR, KServe OCR [docling/models/plugins/defaults.py:5-26]() |
| Layout Detection     | RT-DETR Object Detection           | `LayoutObjectDetectionModel` [docling/models/stages/layout/layout_object_detection_model.py:33-53]() |
| Table Structure      | TableFormer & Granite Vision VLM  | `TableStructureModelV2`, `GraniteVisionTableStructureModel` [docling/models/plugins/defaults.py:67-84]() |
| Vision Language Model| VLM Inline & API Engines           | `BaseVlmEngine` subclasses [docling/models/inference_engines/vlm/base.py:32-67]() |
| Enrichment           | Picture Classification, Captioning | Picture description and classification engines [docling/models/plugins/defaults.py:29-46]() |
| ASR                 | Whisper-based                     | Audio and video transcription models |

Sources: [docling/models/plugins/defaults.py:5-84](), [docling/models/stages/layout/layout_object_detection_model.py:33-53](), [docling/models/inference_engines/vlm/base.py:32-67]()

---

## Cross-References between Natural Language Models and Code Entities

### Layout Detection Model and Engine Mapping

```mermaid
graph LR
    LayoutModel["LayoutObjectDetectionModel\n(docling/models/stages/layout/layout_object_detection_model.py)"]
    InferenceEngine["BaseObjectDetectionEngine (Transformers, ONNX, KServe)"]
    Options["LayoutObjectDetectionOptions\n(docling/datamodel/pipeline_options.py)"]

    PipelineOptions["PipelineOptions"]
    PipelineOptions --> Options
    Options --> LayoutModel
    LayoutModel --> InferenceEngine
```

This diagram maps the layout detection model configuration options to the actual model and its inference engines.

Sources: [docling/models/stages/layout/layout_object_detection_model.py:33-53](), [docling/datamodel/pipeline_options.py:59-75]()

---

# End of Section 4 – AI and ML Models

---

