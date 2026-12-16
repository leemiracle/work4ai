<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · page 2 Core Pipelines and Models · fetched 2026-11-19 -->

# Core Pipelines and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/pipeline_usage/OCR.en.md](docs/version3.x/pipeline_usage/OCR.en.md)
- [docs/version3.x/pipeline_usage/OCR.md](docs/version3.x/pipeline_usage/OCR.md)
- [docs/version3.x/pipeline_usage/PP-ChatOCRv4.en.md](docs/version3.x/pipeline_usage/PP-ChatOCRv4.en.md)
- [docs/version3.x/pipeline_usage/PP-ChatOCRv4.md](docs/version3.x/pipeline_usage/PP-ChatOCRv4.md)
- [docs/version3.x/pipeline_usage/PP-StructureV3.en.md](docs/version3.x/pipeline_usage/PP-StructureV3.en.md)
- [docs/version3.x/pipeline_usage/PP-StructureV3.md](docs/version3.x/pipeline_usage/PP-StructureV3.md)
- [docs/version3.x/pipeline_usage/doc_preprocessor.en.md](docs/version3.x/pipeline_usage/doc_preprocessor.en.md)
- [docs/version3.x/pipeline_usage/doc_preprocessor.md](docs/version3.x/pipeline_usage/doc_preprocessor.md)
- [docs/version3.x/pipeline_usage/formula_recognition.en.md](docs/version3.x/pipeline_usage/formula_recognition.en.md)
- [docs/version3.x/pipeline_usage/formula_recognition.md](docs/version3.x/pipeline_usage/formula_recognition.md)
- [docs/version3.x/pipeline_usage/seal_recognition.en.md](docs/version3.x/pipeline_usage/seal_recognition.en.md)
- [docs/version3.x/pipeline_usage/seal_recognition.md](docs/version3.x/pipeline_usage/seal_recognition.md)
- [docs/version3.x/pipeline_usage/table_recognition_v2.en.md](docs/version3.x/pipeline_usage/table_recognition_v2.en.md)
- [docs/version3.x/pipeline_usage/table_recognition_v2.md](docs/version3.x/pipeline_usage/table_recognition_v2.md)

</details>



## Purpose and Scope

This page documents the core pipelines and models that form the foundation of PaddleOCR 3.x. It provides a technical overview of the four main pipelines (PP-OCRv6, PaddleOCR-VL, PP-StructureV3, PP-ChatOCRv4), specialized sub-pipelines, and the modular architecture that enables their composition.

For installation and environment setup, see [Installation and Environment Setup](#1.2). For detailed usage tutorials of individual pipelines, refer to the child pages linked in each section below. For training and customization of individual modules, see [Model Training System](#4).

Sources: [docs/version3.x/pipeline_usage/OCR.en.md:7-21](), [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:7-19]()

## System Architecture

PaddleOCR 3.x is built on a modular architecture where pipelines compose reusable modules to achieve different document understanding capabilities. All pipelines integrate with PaddleX for unified inference execution.

### Pipeline and Module Relationship

```mermaid
graph TB
    subgraph "Natural Language Space (Pipelines)"
        PPOCRv6["PP-OCRv6 Universal Text Recognition"]
        PaddleOCRVL["PaddleOCR-VL Vision-Language Model"]
        PPStructV3["PP-StructureV3 Document Parsing"]
        PPChatOCR["PP-ChatOCRv4 Intelligent Understanding"]
    end
    
    subgraph "Code Entity Space (Classes & Modules)"
        TextDet["TextDetectionModule<br/>text_detection"]
        TextRec["TextRecognitionModule<br/>text_recognition"]
        DocOriCls["DocOrientationModule<br/>doc_img_orientation_classification"]
        LayoutDet["LayoutDetectionModule<br/>layout_detection"]
        TableStruct["TableStructureModule<br/>table_structure_recognition"]
        DocVLM["DocVLMModule<br/>doc_vlm"]
    end
    
    PPOCRv6 --> DocOriCls
    PPOCRv6 --> TextDet
    PPOCRv6 --> TextRec
    
    PaddleOCRVL --> DocVLM
    
    PPStructV3 --> DocOriCls
    PPStructV3 --> LayoutDet
    PPStructV3 --> TextDet
    PPStructV3 --> TextRec
    PPStructV3 --> TableStruct
    
    PPChatOCR --> PPStructV3
```

**Pipeline-Module Composition Diagram**

Sources: [docs/version3.x/pipeline_usage/OCR.en.md:15-21](), [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:11-19](), [docs/version3.x/pipeline_usage/PP-ChatOCRv4.en.md:13-24]()

### Pipeline Execution Architecture

```mermaid
graph TB
    subgraph "User Layer"
        CLI["CLI Interface<br/>'paddleocr' command"]
        PythonAPI["Python API<br/>'PaddleOCR' class"]
    end
    
    subgraph "Pipeline Wrapper Layer (Code Entities)"
        BaseWrapper["'PaddleXPipelineWrapper'<br/>Base class"]
        OCRWrapper["'PaddleOCR'<br/>OCRWrapper"]
        StructWrapper["'PPStructureV3'<br/>PP-StructureWrapper"]
        ChatWrapper["'PPChatOCRv4'<br/>ChatOCRWrapper"]
        VLWrapper["'PaddleOCRVL'<br/>VLMWrapper"]
    end
    
    subgraph "PaddleX Execution Layer"
        CreatePipeline["'create_pipeline()'<br/>Factory function"]
        PaddleXPipeline["PaddleX Pipeline Instance"]
        Inference["Inference Engine"]
    end
    
    CLI --> BaseWrapper
    PythonAPI --> BaseWrapper
    
    BaseWrapper --> OCRWrapper
    BaseWrapper --> StructWrapper
    BaseWrapper --> ChatWrapper
    BaseWrapper --> VLWrapper
    
    OCRWrapper --> CreatePipeline
    StructWrapper --> CreatePipeline
    ChatWrapper --> CreatePipeline
    VLWrapper --> CreatePipeline
    
    CreatePipeline --> PaddleXPipeline
    PaddleXPipeline --> Inference
```

**PaddleOCR 3.x Integration Architecture with PaddleX**

Sources: [docs/version3.x/pipeline_usage/OCR.en.md:11-15](), [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:5-9]()

---

## 2.1. PP-OCRv5 and PP-OCRv6 Universal Text Recognition

PP-OCRv6 is the latest generation universal OCR system, built on the `PPLCNetV4` unified backbone [docs/version3.x/pipeline_usage/OCR.en.md:11-11]().

**Architecture**: Sequential processing through optional preprocessing modules, text detection (`PP-OCRv6_medium_det`), optional text line orientation classification, and text recognition (`PP-OCRv6_medium_rec`) [docs/version3.x/pipeline_usage/OCR.en.md:17-21]().

**Key Capabilities**:
- **Single model support**: covers 50 languages including Chinese, English, Japanese, and 46 Latin-script languages [docs/version3.x/pipeline_usage/OCR.en.md:11-11]().
- **Accuracy**: PP-OCRv6 medium tier achieves +4.6% detection and +5.1% recognition accuracy over `PP-OCRv5_server` [docs/version3.x/pipeline_usage/OCR.en.md:11-11]().
- **Default Model**: The default model for the general OCR pipeline is `PP-OCRv6_medium` [docs/version3.x/pipeline_usage/OCR.en.md:11-11]().

For details, see [PP-OCRv5 and PP-OCRv6 Universal Text Recognition](#2.1).

Sources: [docs/version3.x/pipeline_usage/OCR.en.md:7-21](), [docs/version3.x/pipeline_usage/OCR.en.md:133-158]()

---

## 2.2. PaddleOCR-VL Vision-Language Model

PaddleOCR-VL is an efficient document parsing model series designed for end-to-end element recognition and structured understanding.

For details, see [PaddleOCR-VL Vision-Language Model](#2.2).

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:5-22]()

### 2.2.1. PaddleOCR-VL Architecture and Configuration
Utilizes a NaViT-style dynamic resolution visual encoder and the ERNIE-4.5-0.3B language model for end-to-end document understanding. Configuration parameters control layout detection thresholds, preprocessing options, and feature extraction modules.

For details, see [PaddleOCR-VL Architecture and Configuration](#2.2.1).

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:10-10]()

### 2.2.2. PaddleOCR-VL Inference Backends and Acceleration
Supports multiple inference backends including PaddlePaddle, vLLM, SGLang, FastDeploy, MLX-VLM, and llama.cpp for high-throughput deployment across diverse hardware accelerators.

For details, see [PaddleOCR-VL Inference Backends and Acceleration](#2.2.2).

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:10-22]()

### 2.2.3. PaddleOCR-VL Service Deployment
Provides Docker Compose templates, two-tier microservice architectures, HTTP APIs, and high-performance integration with Triton Inference Server for production environments.

For details, see [PaddleOCR-VL Service Deployment](#2.2.3).

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:10-22]()

---

## 2.3. PP-StructureV3 Document Parsing

PP-StructureV3 extracts structured information from document images, converting complex layouts into machine-readable formats [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:9-9]().

**Architecture**: Enhances layout region detection, table recognition, and formula recognition over v1, adding multi-column reading order recovery and chart understanding [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:9-9]().

**Key Capabilities**:
- **Layout Detection**: Recognizes common categories using models like `PP-DocLayout_plus-L` [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:83-104]().
- **Reading Order**: Recovers reading order for multi-column documents [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:9-9]().
- **Output**: Supports result conversion to Markdown files [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:9-9]().

For details, see [PP-StructureV3 Document Parsing](#2.3).

Sources: [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:7-19](), [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:97-104]()

---

## 2.4. PP-ChatOCRv4 Intelligent Document Understanding

PP-ChatOCRv4 is a unique solution combining LLM, MLLM, and OCR technologies to address complex document extraction challenges [docs/version3.x/pipeline_usage/PP-ChatOCRv4.en.md:7-7]().

**Key Capabilities**:
- **Scope**: Handles layout analysis, rare characters, multi-page PDFs, tables, and seal text recognition [docs/version3.x/pipeline_usage/PP-ChatOCRv4.en.md:7-7]().
- **Intelligence**: Integrated with ERNIE Bot (ERNIE 4.5) to fuse massive data and knowledge for high accuracy [docs/version3.x/pipeline_usage/PP-ChatOCRv4.en.md:7-7]().

For details, see [PP-ChatOCRv4 Intelligent Document Understanding](#2.4).

Sources: [docs/version3.x/pipeline_usage/PP-ChatOCRv4.en.md:7-13]()

---

## 2.5. PP-DocTranslation Pipeline

The PP-DocTranslation pipeline integrates PP-StructureV3 with translation backends and LLM chat interfaces to provide a seamless markdown-based document translation workflow across multiple natural languages.

For details, see [PP-DocTranslation Pipeline](#2.5).

Sources: [docs/version3.x/pipeline_usage/PP-StructureV3.en.md:9-9]()

---

## 2.6. Document Preprocessing Modules

- **Orientation Classification**: `PP-LCNet_x1_0_doc_ori` detects 0°, 90°, 180°, and 270° document orientations [docs/version3.x/pipeline_usage/OCR.en.md:43-49]().
- **Image Unwarping**: `UVDoc` provides high-precision text image rectification for curved documents [docs/version3.x/pipeline_usage/OCR.en.md:70-76]().
- **Text Line Orientation**: `PP-LCNet_x0_25_textline_ori` classifies text line orientations [docs/version3.x/pipeline_usage/OCR.en.md:97-105]().

For details, see [Document Preprocessing Modules](#2.6).

Sources: [docs/version3.x/pipeline_usage/OCR.en.md:43-105]()

---

## 2.7. Specialized Recognition Modules

- **Table Recognition v2 (PP-TableMagic)**: Employs a "Table Classification + Structure Recognition (`SLANet`) + Cell Detection (`RT-DETR-L`)" multi-model serial scheme [docs/version3.x/pipeline_usage/table_recognition_v2.md:11-124]().
- **Seal Recognition**: Supports detection and recognition of curved seal text using the `PP-OCRv4` system [docs/version3.x/pipeline_usage/seal_recognition.md:10-20]().
- **Formula Recognition**: Integrates `PP-FormulaNet` and `UniMERNet` to output LaTeX source code [docs/version3.x/pipeline_usage/formula_recognition.md:11-20]().

For details, see [Specialized Recognition Modules](#2.7).

Sources: [docs/version3.x/pipeline_usage/table_recognition_v2.md:11-125](), [docs/version3.x/pipeline_usage/seal_recognition.md:10-20](), [docs/version3.x/pipeline_usage/formula_recognition.md:11-20]()

---

## 2.8. Model Selection and Language Support

PaddleOCR supports over 100 languages across its various pipelines with automatic model selection logic based on hardware capabilities and task requirements.

- **Version Choice**: PP-OCRv6 is the current recommended tier for universal text recognition [docs/version3.x/pipeline_usage/OCR.en.md:11-11]().
- **Server vs. Mobile**: `PP-OCRv6_medium` is optimized for server-side accuracy, while `PP-OCRv6_small` and `tiny` are tailored for mobile and edge/IoT devices [docs/version3.x/pipeline_usage/OCR.en.md:139-158]().

For details, see [Model Selection and Language Support](#2.8).

Sources: [docs/version3.x/pipeline_usage/OCR.en.md:11-13]()

---

