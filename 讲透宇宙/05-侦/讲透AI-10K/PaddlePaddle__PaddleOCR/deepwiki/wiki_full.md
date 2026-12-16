# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.en.md](docs/index.en.md)
- [docs/index.md](docs/index.md)
- [docs/index/index.en.md](docs/index/index.en.md)
- [docs/index/index.hi.md](docs/index/index.hi.md)
- [docs/index/index.ja.md](docs/index/index.ja.md)
- [docs/index/index.ko.md](docs/index/index.ko.md)
- [docs/index/index.md](docs/index/index.md)
- [docs/index/index.ru.md](docs/index/index.ru.md)
- [docs/version2.x/ppocr/model_train/angle_class.en.md](docs/version2.x/ppocr/model_train/angle_class.en.md)
- [docs/version2.x/ppocr/model_train/angle_class.md](docs/version2.x/ppocr/model_train/angle_class.md)
- [docs/version2.x/ppocr/model_train/recognition.en.md](docs/version2.x/ppocr/model_train/recognition.en.md)
- [docs/version2.x/ppocr/model_train/recognition.md](docs/version2.x/ppocr/model_train/recognition.md)
- [mkdocs.yml](mkdocs.yml)
- [readme/README_ar.md](readme/README_ar.md)
- [readme/README_cn.md](readme/README_cn.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_ru.md](readme/README_ru.md)
- [readme/README_tcn.md](readme/README_tcn.md)

</details>



PaddleOCR is an industry-leading, production-ready OCR (Optical Character Recognition) and document AI engine that provides end-to-end solutions for converting documents and images into structured, AI-friendly data formats. The system is implemented as a Python package (`paddleocr`) built on the PaddlePaddle deep learning framework (version 3.0+), offering comprehensive capabilities from basic text extraction to intelligent document understanding with support for over 111 languages [README.md:9-32](), [docs/index.en.md:16-31](), [pyproject.toml:5-17]().

This document provides a high-level introduction to PaddleOCR's architecture, core pipelines, and design principles.

- For detailed modular architecture, pipeline relationships, and core algorithm pipelines, see [System Architecture and Major Pipelines](#1.1).
- For installation methods, environment requirements, optional dependencies, and quick start examples, see [Installation and Environment Setup](#1.2).
- For upgrade paths and migration details from PaddleOCR 2.x to 3.x, see [Version Migration Guide](#1.3).

Sources: [README.md:1-32](), [docs/index.en.md:1-31](), [pyproject.toml:5-17]()

---

## System Purpose and Capabilities

PaddleOCR converts documents and images into structured formats (JSON, Markdown, DOCX) through several specialized technological approaches [README.md:37-49](), [docs/index.en.md:27-38](), [readme/README_cn.md:75-78]():

- **Text Recognition**: Detecting and recognizing text in natural scenes and documents. The latest **PP-OCRv6** model supports 50 languages (Chinese, English, Japanese, and 46 Latin-script languages) within a single unified model, offering a +5.1% recognition accuracy boost over PP-OCRv5 [README.md:44-49](), [docs/index.en.md:22-22]().
- **Document Parsing**: Extracting structured content from complex documents including layout, tables, formulas, and charts using **PP-StructureV3** [README.md:37-42](), [docs/index.en.md:33-35]().
- **Intelligent Understanding**: Precisely extracting key information using integrated large language models (LLMs) like ERNIE 4.5 through **PP-ChatOCRv4** [docs/index.en.md:36-38]().
- **Vision-Language Processing**: Utilizing ultra-compact 0.9B VLMs (Vision-Language Models) like **PaddleOCR-VL-1.6** for high-accuracy document element localization and recognition (96.3% on OmniDocBench v1.6) [README.md:40-40](), [docs/index.en.md:20-20]().
- **High-Throughput Parsing**: The new **HPD-Parsing** model adopts a hierarchical parallel decoding paradigm and Progressive Multi-Token Prediction (P-MTP) to achieve peak throughput of 4,752 tokens/s [README.md:65-67](), [readme/README_cn.md:64-66]().

Sources: [README.md:35-68](), [docs/index.en.md:16-38](), [readme/README_cn.md:64-90]()

---

## High-Level System Architecture

### Diagram: System Components and Code Entities
```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["paddleocr CLI<br/>paddleocr.__main__:console_entry"]
        PythonAPI["Python Package API<br/>from paddleocr import *"]
        WebSDK["PaddleOCR.js<br/>@paddleocr/paddleocr-js"]
    end
    
    subgraph "PaddleOCR 3.x Core Pipelines"
        direction TB
        OCRPipeline["PaddleOCR<br/>Class: paddleocr.PaddleOCR"]
        StructPipeline["PPStructureV3<br/>Class: paddleocr.PPStructureV3"]
        VLPipeline["PaddleOCRVL<br/>Class: paddleocr.PaddleOCRVL"]
        DocTrans["PP-DocTranslation<br/>Pipeline for translation"]
        HPDParsing["HPD-Parsing<br/>High-throughput pipeline"]
    end
    
    subgraph "Specialized Modules"
        TextDet["TextDetection<br/>Class: paddleocr.TextDetection"]
        TextRec["TextRecognition<br/>Class: paddleocr.TextRecognition"]
        DocConv["_doc2md<br/>paddleocr._doc2md:doc2md_convert"]
    end
    
    subgraph "Integration Layer"
        PipeWrapper["PaddleXPipelineWrapper<br/>paddleocr._pipelines.base:PaddleXPipelineWrapper"]
        PredWrapper["PaddleXPredictorWrapper<br/>paddleocr._models.base:PaddleXPredictorWrapper"]
    end
    
    subgraph "Infrastructure"
        PaddlePaddle["PaddlePaddle 3.0+<br/>Framework Core"]
        PaddleX["PaddleX 3.7+<br/>Inference Orchestrator"]
        InferenceBackends["Inference Backends<br/>Paddle Static/Dynamic, Transformers, vLLM"]
    end
    
    CLI --> OCRPipeline
    CLI --> StructPipeline
    PythonAPI --> OCRPipeline
    PythonAPI --> VLPipeline
    PythonAPI --> TextDet
    PythonAPI --> TextRec
    WebSDK --> OCRPipeline
    
    OCRPipeline --> PipeWrapper
    StructPipeline --> PipeWrapper
    VLPipeline --> PipeWrapper
    DocTrans --> PipeWrapper
    HPDParsing --> PipeWrapper
    
    PipeWrapper --> PaddleX
    PredWrapper --> PaddleX
    PaddleX --> InferenceBackends
    InferenceBackends --> PaddlePaddle
```

**Architecture Overview Diagram**: Maps user-facing interfaces to core pipeline classes and their underlying integration with PaddleX and the multi-backend inference system [pyproject.toml:63-64](), [README.md:57-61](), [docs/index.en.md:47-52]().

The PaddleOCR system follows a **layered modular architecture**:

1. **User Interface Layer**: Provides CLI commands via `paddleocr` (mapped to `paddleocr.__main__:console_entry` in [pyproject.toml:63-64]()), a Python API, and the `PaddleOCR.js` browser SDK [readme/README_cn.md:101-101]().
2. **Pipeline Layer**: High-level task executors like `PPStructureV3`, `PaddleOCRVL`, `HPD-Parsing`, and `PP-DocTranslation` [README.md:65-68](), [readme/README_cn.md:159-167]().
3. **Integration Layer**: Leverages `PaddleXPipelineWrapper` to delegate model orchestration to the PaddleX framework and manages office document conversions via the `paddleocr._doc2md` module [pyproject.toml:50-55](), [mkdocs.yml:181-182]().
4. **Infrastructure Layer**: Built on PaddlePaddle 3.0+ with flexible backends supporting Paddle static/dynamic graphs, Transformers (Hugging Face integration), and specialized runtimes like vLLM for HPD-Parsing [pyproject.toml:49-55](), [README.md:66-67](), [readme/README_cn.md:98-98]().

For further details on system architecture and major pipelines, refer to [System Architecture and Major Pipelines](#1.1).

Sources: [docs/index.en.md:18-38](), [pyproject.toml:49-64](), [README.md:57-70](), [readme/README_cn.md:73-80]()

---

## Core Pipelines and Their Use Cases

PaddleOCR 3.x provides specialized pipelines designed for different document understanding scenarios [README.md:35-50](), [docs/index.en.md:25-38]():

| Pipeline | Registration Name | Primary Use Case | Key Features |
|----------|-------------------|------------------|--------------|
| **PP-OCRv6** | `OCR` | Universal text recognition | Unified model for 50 languages; tiny/small/medium tiers; 5.2x CPU speedup [docs/index.en.md:22-22](). |
| **PP-StructureV3** | `PP-StructureV3` | Complex document parsing | Layout-first strategy; outputs Markdown/JSON/DOCX; handles tables, formulas, charts [docs/index.en.md:33-35](). |
| **PP-ChatOCRv4** | `PP-ChatOCRv4` | Intelligent extraction | Integrates ERNIE 4.5 LLM for question-answering over documents [docs/index.en.md:36-38](). |
| **PaddleOCR-VL** | `PaddleOCR-VL-1.6` | End-to-end parsing | 0.9B VLM; 96.3% accuracy on OmniDocBench v1.6; supports 111 languages [docs/index.en.md:20-20](). |
| **HPD-Parsing** | `HPD-Parsing` | High-throughput parsing | Hierarchical parallel decoding; 4,752 tokens/s; customized vLLM runtime [README.md:65-67](). |

### Diagram: Pipeline Execution Paradigms Bridging Natural Language Space to Code Entity Space
```mermaid
graph LR
    subgraph "Modular Pipeline (PP-OCRv6)"
        ModInput["Input Image"]
        ModDetect["TextDetection<br/>paddleocr.TextDetection"]
        ModRecog["TextRecognition<br/>paddleocr.TextRecognition"]
        ModOutput["Structured JSON/Text"]
        
        ModInput --> ModDetect
        ModDetect --> ModRecog
        ModRecog --> ModOutput
    end
    
    subgraph "VLM End-to-End (PaddleOCR-VL)"
        VLMInput["Image + Prompt"]
        VLMModel["PaddleOCRVL<br/>paddleocr.PaddleOCRVL"]
        VLMOutput["Direct Markdown/DOCX"]
        
        VLMInput --> VLMModel
        VLMModel --> VLMOutput
    end
```

**Pipeline Paradigms Diagram**: Links natural language descriptions of execution workflows to specific code classes (`paddleocr.TextDetection`, `paddleocr.TextRecognition`, `paddleocr.PaddleOCRVL`) [docs/index.en.md:18-35](), [readme/README_cn.md:39-41]().

- **Modular Pipeline**: Sequential processing through specialized components like `TextDetection` and `TextRecognition`.
- **VLM End-to-End**: Unified vision-language processing for flexible, high-accuracy document element extraction, supporting irregular-shaped bounding boxes and direct structured output [docs/index.en.md:18-20](), [README.md:65-66]().

Sources: [docs/index.en.md:18-38](), [readme/README_cn.md:36-48](), [README.md:65-68]()

---

## Deployment and Hardware Support

PaddleOCR 3.x is designed for cross-platform deployment on a variety of hardware [README.md:17-19](), [README.md:60-61]():

- **Hardware Support**: NVIDIA GPU (CUDA), Kunlunxin XPU, Huawei Ascend NPU, Hygon DCU, MetaX GPU, Iluvatar GPU, Intel CPU, and Apple Silicon [README.md:19-19](), [readme/README_cn.md:18-18](), [mkdocs.yml:115-123]().
- **Deployment Modes**:
    - **Python Inference**: Standard usage via the `paddleocr` package with flexible backend switching (Paddle/Transformers/vLLM) [readme/README_cn.md:75-75](), [README.md:67-67]().
    - **Service Deployment**: High-stability serving via Triton, OpenAI-compatible serving for VLMs, or Docker Compose [README.md:67-67](), [mkdocs.yml:143-143]().
    - **Browser Deployment**: Running `PP-OCRv5` directly in the browser via `PaddleOCR.js` [readme/README_cn.md:101-101]().
    - **Mobile/Edge**: Deployment on Android/iOS via Paddle-Lite and ONNX Runtime integration [README.md:60-60](), [mkdocs.yml:141-142]().

For complete installation and environment configuration instructions, see [Installation and Environment Setup](#1.2).

Sources: [README.md:17-61](), [readme/README_cn.md:16-19](), [mkdocs.yml:115-144]()

---

## Version 3.x Architecture Changes

PaddleOCR 3.x introduces several significant changes from the 2.x series [docs/index.en.md:56-58](), [readme/README_cn.md:73-80]():

1. **Flexible Inference Backends**: Seamless switching between Paddle static graph, dynamic graph, and Transformers [readme/README_cn.md:98-98]().
2. **Framework Requirement**: Requires PaddlePaddle version `3.0` or above for core inference [pyproject.toml:49-55]().
3. **Enhanced Document AI**: Transition to SOTA document parsing via VLM models (**PaddleOCR-VL-1.6**) and high-throughput models (**HPD-Parsing**) [docs/index.en.md:20-20](), [README.md:65-66]().
4. **Expanded Output Formats**: Native support for Markdown, JSON, and DOCX exports across major pipelines [readme/README_cn.md:99-100]().
5. **AI Agent Integration**: Deep integration with AI Agent ecosystems and official [Agent Skills] support [README.md:57-59](), [docs/index.en.md:47-47]().

For detailed upgrade procedures and backward-compatibility guidance, consult the [Version Migration Guide](#1.3).

Sources: [docs/index.en.md:54-58](), [pyproject.toml:49-55](), [readme/README_cn.md:64-100](), [README.md:57-68]()

---

# Page: System Architecture and Major Pipelines

# System Architecture and Major Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.en.md](docs/index.en.md)
- [docs/index.md](docs/index.md)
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
- [mkdocs.yml](mkdocs.yml)
- [readme/README_ar.md](readme/README_ar.md)
- [readme/README_cn.md](readme/README_cn.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_ru.md](readme/README_ru.md)
- [readme/README_tcn.md](readme/README_tcn.md)

</details>



This document details the modular architecture of PaddleOCR 3.x, the relationship between high-level pipelines and specialized modules, the core execution data flows, and the four major pipelines (PP-OCRv6, PP-StructureV3, PP-ChatOCRv4, and PaddleOCR-VL) along with their specific production use cases.

Sources: [README.md:1-55](), [docs/index.en.md:25-45]()

## 1. Architectural Overview

PaddleOCR 3.x utilizes a **layered architecture** where user-facing entry points delegate execution to high-level pipeline orchestrators. These pipelines compose atomic processing modules, all supported by a unified inference infrastructure built on top of PaddleX and PaddlePaddle.

### 1.1 Layer Structure

Title: "PaddleOCR 3.x Layered Architecture and Code Entities"
```mermaid
graph TB
    subgraph UserLayer["UserLayer"]
        CLI["paddleocrCLI<br/>paddleocr._utils.cli:console_entry"]
        PyAPI["PythonAPI<br/>paddleocr:PaddleOCR"]
    end
    
    subgraph PipelineLayer["CorePipelinesLayer"]
        PPOCRv6["PaddleOCR<br/>paddleocr._pipelines.ocr:PaddleOCR"]
        PPStructV3["PPStructureV3<br/>paddleocr._pipelines.pp_structurev3:PPStructureV3"]
        PPChatOCR["PPChatOCRv4Doc<br/>paddleocr._pipelines.pp_chatocrv4_doc:PPChatOCRv4Doc"]
        PaddleOCRVL["PaddleOCRVL<br/>paddleocr._pipelines.paddleocr_vl:PaddleOCRVL"]
    end
    
    subgraph ModuleLayer["ModuleLayer"]
        TextDet["TextDetection"]
        TextRec["TextRecognition"]
        LayoutDet["LayoutDetection"]
        TableRec["TableStructureRecognition"]
        DocPreproc["DocPreprocessor"]
    end
    
    subgraph InfraLayer["InfrastructureLayer"]
        PXWrapper["PaddleXPipelineWrapper<br/>paddleocr._pipelines.base:PaddleXPipelineWrapper"]
        PXPipeline["PaddleXPipelineObjects"]
    end
    
    subgraph IntegrationLayer["IntegrationLayer"]
        PaddleX["paddlex[ocr-core]"]
        PaddlePaddle["PaddlePaddle3.0+"]
    end
    
    CLI --> PPOCRv6
    CLI --> PPStructV3
    PyAPI --> PPOCRv6
    PyAPI --> PPStructV3
    
    PPOCRv6 --> TextDet
    PPOCRv6 --> TextRec
    
    PPStructV3 --> LayoutDet
    PPStructV3 --> TextDet
    PPStructV3 --> TextRec
    PPStructV3 --> TableRec
    
    PPOCRv6 --> PXWrapper
    PPStructV3 --> PXWrapper
    PPChatOCR --> PXWrapper
    PaddleOCRVL --> PXWrapper
    
    PXWrapper --> PXPipeline
    PXPipeline --> PaddleX
    PaddleX --> PaddlePaddle
```

Sources: [README.md:1-55](), [docs/index.en.md:25-45]()

The six architectural layers are summarized below:

| Layer | Responsibility | Key Code Components |
|-------|---------------|----------------|
| **User Layer** | External interaction interfaces | `paddleocr.__main__:console_entry`, CLI parsers |
| **Core Pipelines Layer** | High-level OCR and document workflows | `PaddleOCR`, `PPStructureV3`, `PaddleOCRVL`, `DocPreprocessor` |
| **Module Layer** | Specialized atomic task modules | `TextDetection`, `TextRecognition`, `LayoutDetection`, `DocPreprocessor` |
| **Infrastructure Layer** | Configuration merging, wrapping, and backend execution | `PaddleXPipelineWrapper`, `paddleocr._pipelines.base` |
| **Integration Layer** | Framework linking | `paddlex[ocr-core]`, `pyproject.toml` dependencies |
| **Hardware Layer** | Heterogeneous hardware execution | CUDA, TensorRT, OpenVINO, MLX backend |

Sources: [README.md:17-19](), [docs/index.en.md:25-45]()

---

## 2. Core Pipelines Architecture

PaddleOCR 3.x provides specialized pipelines designed for distinct document AI use cases. Each pipeline is implemented as a Python class inheriting from `PaddleXPipelineWrapper`.

### 2.1 Pipeline Class Hierarchy and Code Entities

Title: "Pipeline Inheritance and Code Entities"
```mermaid
graph TB
    Base["PaddleXPipelineWrapper<br/>paddleocr._pipelines.base:PaddleXPipelineWrapper"]
    
    OCR["PaddleOCR<br/>paddleocr._pipelines.ocr:PaddleOCR"]
    Struct["PPStructureV3<br/>paddleocr._pipelines.pp_structurev3:PPStructureV3"]
    VL["PaddleOCRVL<br/>paddleocr._pipelines.paddleocr_vl:PaddleOCRVL"]
    DocPrep["DocPreprocessor<br/>paddleocr._pipelines.doc_preprocessor:DocPreprocessor"]
    DocTrans["PPDocTranslation<br/>paddleocr._pipelines.pp_doctranslation:PPDocTranslation"]
    HPD["HPDParsing<br/>paddleocr._pipelines.hpd_parsing:HPDParsing"]
    
    Base --> OCR
    Base --> Struct
    Base --> VL
    Base --> DocPrep
    Base --> DocTrans
    Base --> HPD
```

Sources: [README.md:37-49](), [docs/index.en.md:31-45]()

### 2.2 Pipeline-to-PaddleX Mapping

Every pipeline maps directly to a registered PaddleX pipeline string identifier used during dynamic instantiation:

| Pipeline Python Class | Registration Name | Primary Use Case & Characteristics |
|----------------------|-------------------|--------------------------------------|
| `PaddleOCR` | `OCR` | Universal text detection and recognition via PP-OCRv6 (50 languages). |
| `PPStructureV3` | `PP-StructureV3` | Complex document layout analysis, table parsing, coordinate extraction. |
| `PPChatOCRv4Doc` | `PPChatOCRv4-doc` | Intelligent document understanding, RAG integration, ERNIE 4.5. |
| `PaddleOCRVL` | `PaddleOCR-VL` | 0.9B VLM-based multilingual parsing across 109 languages. |
| `PPDocTranslation` | `PP-DocTranslation` | Markdown-based document translation preserving layout structure. |
| `DocPreprocessor` | `doc_preprocessor` | Image orientation classification and unwarping/dewarping. |
| `HPDParsing` | `hpd_parsing` | High-throughput parsing utilizing Progressive Multi-Token Prediction. |

Sources: [README.md:37-49](), [README.md:64-68]()

---

## 3. PaddleXPipelineWrapper Design Pattern

PaddleOCR adopts the **Adapter Pattern** via `PaddleXPipelineWrapper` to bridge user-facing classes with the underlying PaddleX inference infrastructure.

### 3.1 Wrapper Initialization and Data Flow

Title: "Pipeline Initialization and Execution Data Flow"
```mermaid
graph TB
    UserInit["UserCode<br/>e.g. PPStructureV3"]
    MergeConfig["PaddleXPipelineWrapper<br/>paddleocr._pipelines.base:PaddleXPipelineWrapper"]
    CreatePipeline["paddlex:create_pipeline"]
    PXPipeline["PaddleXPipelineObject"]
    ExecuteCall["PipelineCall<br/>InputImageOrPDF"]
    Result["StructuredResultObject"]
    
    UserInit --> MergeConfig
    MergeConfig --> CreatePipeline
    CreatePipeline --> PXPipeline
    PXPipeline --> ExecuteCall
    ExecuteCall --> Result
```

Sources: [README.md:37-55](), [docs/index.en.md:31-45]()

The instantiation sequence executes as follows:
1. **User Invocation**: The developer instantiates a high-level pipeline class (e.g., `PPStructureV3`) [docs/version3.x/pipeline_usage/PP-StructureV3.md:7-11]().
2. **Configuration Merging**: `PaddleXPipelineWrapper` merges default parameters with any custom dictionary or YAML configuration provided [docs/index.en.md:29-45]().
3. **Backend Initialization**: `paddlex.create_pipeline` loads the appropriate model weights and constructs the computation graph [docs/index.en.md:29-45]().

Sources: [docs/version3.x/pipeline_usage/PP-StructureV3.md:7-11](), [docs/index.en.md:29-45]()

---

## 4. Pipeline Composition and Module Reuse

High-level pipelines act as orchestrators that chain together atomic modules. For instance, `PPStructureV3` coordinates document layout analysis, text detection, text recognition, and specialized recognition sub-modules [docs/version3.x/pipeline_usage/PP-StructureV3.md:11-20]().

### 4.1 Module Composition in PP-StructureV3

- **Layout Detection**: Utilizes **PP-DocLayoutV3** to segment text blocks, tables, figures, and equations [docs/version3.x/pipeline_usage/PP-StructureV3.md:83-107]().
- **Text Detection & Recognition**: Applies **PP-OCRv6** within detected bounding boxes to extract raw text [docs/version3.x/pipeline_usage/OCR.md:11-21]().
- **Table Structure Recognition**: Employs table recognition v2 to parse cell adjacency, spanning, and HTML/Markdown table representations [docs/version3.x/pipeline_usage/PP-StructureV3.md:16]().
- **Specialized Recognition**: Handles seals, formulas, and charts [docs/version3.x/pipeline_usage/PP-StructureV3.md:17-19]().

Sources: [docs/version3.x/pipeline_usage/PP-StructureV3.md:11-20](), [docs/version3.x/pipeline_usage/OCR.md:11-21]()

### 4.2 Module Control Flags

Pipelines expose toggle flags to enable or disable specific processing steps dynamically:

| Parameter Flag | Governing Module | Description |
|----------------|------------------|-------------|
| `use_doc_orientation_classify` | `DocPreprocessor` | Classifies document rotation ($0^\circ, 90^\circ, 180^\circ, 270^\circ$). |
| `use_doc_unwarping` | `DocPreprocessor` | Corrects page curl and geometric distortion in scanned documents. |
| `use_textline_orientation` | `TextClassifier` | Detects vertical or inverted text lines prior to recognition. |
| `use_seal_recognition` | `SealTextRecognition` | Detects and extracts circular/official corporate stamps. |
| `use_table_recognition` | `TableStructureRecognition`| Parses structured tabular data and cell layouts. |
| `use_formula_recognition` | `FormulaRecognition` | Translates mathematical notation into LaTeX. |

Sources: [docs/version3.x/pipeline_usage/PP-StructureV3.md:11-20](), [docs/version3.x/pipeline_usage/OCR.md:17-21]()

---

## 5. Inference Infrastructure

### 5.1 Hardware Support Matrix

PaddleOCR 3.x provides out-of-the-box support for diverse hardware backends:
- **NVIDIA GPU**: CUDA execution with TensorRT optimization and dynamic shape profiling [README.md:19]()
- **Intel CPU**: Optimized via MKL-DNN and OpenVINO threading [README.md:19](), [readme/README_cn.md:70-77]()
- **Domestic & Alternative Accelerators**: Kunlunxin XPU, Huawei Ascend NPU, Hygon DCU, MetaX, and Iluvatar GPUs [README.md:19](), [mkdocs.yml:116-120]()
- **Apple Silicon**: MLX-VLM backend for M-series chips, delivering high-speed inference on Apple Neural Engine and GPU [readme/README_cn.md:70-77]()

Sources: [README.md:19](), [mkdocs.yml:116-120](), [readme/README_cn.md:70-77]()

### 5.2 Inference Engines

Pipeline execution supports multiple runtime backends selectable via configuration:
- **`paddle`**: Native PaddlePaddle static and dynamic graph execution [docs/index.md:18]()
- **`transformers`**: Hugging Face ecosystem integration for VLM models [readme/README_cn.md:84-93]()
- **`vllm`**: Customized vLLM runtime for high-throughput serving of models like HPD-Parsing [README.md:66-67]()

Sources: [README.md:66-67](), [docs/index.md:18](), [readme/README_cn.md:84-93]()

---

## 6. Model Selection and Versioning

### 6.1 PP-OCRv6 Universal Text Recognition

**PP-OCRv6** is built on the **PPLCNetV4** unified backbone, providing three resource tiers [docs/index.en.md:24]():
- **Tiny (1.5M parameters)**: Optimized for edge and browser-based inference (`PaddleOCR.js`) [readme/README_cn.md:70-78]()
- **Small (7.7M parameters)**: Balanced mobile deployment tier [readme/README_cn.md:70-78]()
- **Medium (34.5M parameters)**: Server-grade model yielding a +5.1% recognition improvement and +4.6% detection improvement over PP-OCRv5 while unifying 50 languages into a single model [README.md:47-49](), [readme/README_cn.md:70-78]()

Sources: [README.md:47-49](), [docs/index.en.md:24](), [readme/README_cn.md:70-78]()

### 6.2 Vision-Language Models (VLMs)

- **PaddleOCR-VL-1.6**: A 0.9B parameter VLM using a **NaViT** dynamic resolution encoder and an **ERNIE-4.5-0.3B** language decoder, achieving 96.3% on OmniDocBench v1.6 [README.md:40](), [readme/README_cn.md:84-93]().
- **HPD-Parsing**: High-throughput document VLM using **Progressive Multi-Token Prediction (P-MTP)**, reaching 4,752 tokens/s [README.md:64-67]().

Sources: [README.md:40](), [README.md:64-67](), [readme/README_cn.md:84-93]()

---

# Page: Installation and Environment Setup

# Installation and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [deploy/paddleocr_vl_docker/build_pipeline.sh](deploy/paddleocr_vl_docker/build_pipeline.sh)
- [deploy/paddleocr_vl_docker/build_vlm.sh](deploy/paddleocr_vl_docker/build_vlm.sh)
- [deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml](deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml)
- [deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml](deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml)
- [docs/quick_start.en.md](docs/quick_start.en.md)
- [docs/quick_start.md](docs/quick_start.md)
- [docs/version3.x/installation.en.md](docs/version3.x/installation.en.md)
- [docs/version3.x/installation.md](docs/version3.x/installation.md)
- [docs/version3.x/paddleocr_and_paddlex.en.md](docs/version3.x/paddleocr_and_paddlex.en.md)
- [docs/version3.x/paddleocr_and_paddlex.md](docs/version3.x/paddleocr_and_paddlex.md)
- [paddleocr/_common_args.py](paddleocr/_common_args.py)
- [paddleocr/_constants.py](paddleocr/_constants.py)
- [paddleocr/_models/base.py](paddleocr/_models/base.py)
- [paddleocr/_pipelines/base.py](paddleocr/_pipelines/base.py)
- [paddleocr/_pipelines/doc_preprocessor.py](paddleocr/_pipelines/doc_preprocessor.py)
- [paddleocr/_utils/cli.py](paddleocr/_utils/cli.py)
- [ppstructure/__init__.py](ppstructure/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page covers the installation methods, environment requirements, optional dependency groups, and quick-start examples for PaddleOCR 3.x. It details the integration between PaddleOCR, the PaddlePaddle framework, and the underlying PaddleX engine that powers the 3.x execution pipelines [docs/version3.x/paddleocr_and_paddlex.en.md:17-21]().

---

## Environment Requirements and Framework Matrix

PaddleOCR 3.x is designed to execute across multiple hardware platforms and operating systems, leveraging the PaddlePaddle deep learning framework or Hugging Face Transformers as runtime backends [docs/quick_start.en.md:9-11]().

| Requirement | Supported Values |
|---|---|
| **Python** | `>= 3.8` (Supports Python 3.8 through 3.13) [pyproject.toml:40-46] |
| **Operating System** | Linux, Windows, macOS [pyproject.toml:38-38] |
| **PaddlePaddle Framework** | `>= 3.0.0` (`3.2.0+` recommended) [docs/quick_start.en.md:29-29] |
| **Transformers Engine** | `>= 5.8.0` (Optional runtime backend) [docs/quick_start.en.md:36-36] |
| **Hardware Targets** | CPU, NVIDIA GPU, Kunlunxin XPU, Huawei Ascend NPU, Hygon DCU, Apple Silicon (Metal) |

Sources: [pyproject.toml:38-46](), [docs/quick_start.en.md:29-36](), [docs/version3.x/installation.en.md:11-11]()

---

## Installing Inference Engines and Core Dependencies

PaddleOCR 3.x uses a unified inference engine architecture defined in `paddleocr/_common_args.py`, supporting execution via `paddle`, `paddle_static`, `paddle_dynamic`, `transformers`, and `onnxruntime` [paddleocr/_common_args.py:29-35]().

### PaddlePaddle Runtime Installation
To install PaddlePaddle for CPU or NVIDIA GPU environments, use the official package channel:

```bash
# CPU installation
python -m pip install paddlepaddle==3.2.0 -i https://www.paddlepaddle.org.cn/packages/stable/cpu/

# GPU installation (Linux with CUDA 11.8 example)
python -m pip install paddlepaddle-gpu==3.2.0 -i https://www.paddlepaddle.org.cn/packages/stable/cu118/
```
Sources: [docs/quick_start.en.md:17-27]()

### Transformers Runtime Installation
To use Hugging Face Transformers as an alternative inference engine backend, install the required library:

```bash
python -m pip install "transformers>=5.8.0"
```
Sources: [docs/quick_start.en.md:35-37]()

Sources: [docs/quick_start.en.md:17-37](), [paddleocr/_common_args.py:29-35]()

---

## Optional Dependency Groups and Package Structure

The core package configuration declared in `pyproject.toml` binds PaddleOCR to `paddlex[ocr-core]` along with fundamental utilities like `PyYAML`, `requests`, `aiohttp`, and `typing-extensions` [pyproject.toml:49-55](). Optional dependencies are partitioned into distinct capability domains via Python extras [pyproject.toml:66-71]().

| Dependency Group | Target Capability Domain | Upstream Packages / Extras | Minimum Python |
|---|---|---|---|
| *Base* (`default`) | General OCR, Document Preprocessing | `paddlex[ocr-core]>=3.7.0,<3.8.0` | `>= 3.8` |
| `doc-parser` | Document Parsing (PP-StructureV3) | `paddlex[ocr,genai-client]>=3.7.0,<3.8.0` | `>= 3.9` |
| `ie` | Information Extraction (PP-ChatOCRv4) | `paddlex[ie]>=3.7.0,<3.8.0` | `>= 3.9` |
| `trans` | Document Translation (PP-DocTranslation) | `paddlex[trans]>=3.7.0,<3.8.0` | `>= 3.9` |
| `doc2md` | Document-to-Markdown (Word, Excel, PPT) | `python-docx`, `python-pptx`, `openpyxl`, `pylatexenc` | `>= 3.8` |
| `all` | Full Functional Suite | Combination of all optional groups | `>= 3.9` |

Sources: [pyproject.toml:49-71](), [docs/version3.x/installation.en.md:11-12]()

---

## Source Installation and Training Dependencies

For users performing model training, fine-tuning, or exporting, dependencies must be installed from the repository clone via `requirements.txt` [docs/version3.x/installation.en.md:53-55]().

```bash
git clone --depth 1 https://github.com/PaddlePaddle/PaddleOCR.git
cd PaddleOCR
python -m pip install -r requirements.txt
```

The underlying data loaders and operators rely on core Python packages listed in `requirements.txt`:
- `shapely` and `pyclipper` for geometric polygon operations [requirements.txt:1-3]()
- `lmdb` for high-performance dataset caching [requirements.txt:4-5]()
- `opencv-python` and `albumentations` for image augmentation and processing [requirements.txt:9-15]()

Sources: [requirements.txt:1-18](), [docs/version3.x/installation.en.md:53-80]()

---

## Architecture and Code Entity Space Bridge

When a user invokes a command or instantiates a pipeline, the entry point delegates argument validation and engine configuration before executing inference through PaddleX and PaddlePaddle.

```mermaid
graph TD
    UserCLI[""User CLI / Script invocation"" --> ConsoleEntry[""paddleocr.__main__:console_entry"" pyproject.toml]
    ConsoleEntry --> ParseArgs[""paddleocr._common_args:parse_common_args"" paddleocr/_common_args.py]
    ParseArgs --> InitArgs[""paddleocr._common_args:prepare_common_init_args"" paddleocr/_common_args.py]
    InitArgs --> POCRClass[""paddleocr:PaddleOCR / TextDetection"" paddleocr/_pipelines/base.py]
    POCRClass --> PXEngine[""PaddleX Underlying Engine & Runtime"" paddlex]
    PXEngine --> PPFramework[""PaddlePaddle Framework Execution"" paddlepaddle]
```
Sources: [pyproject.toml:63-64](), [paddleocr/_common_args.py:38-74](), [paddleocr/_common_args.py:102-126]()

---

## Engine Configuration and Parameter Handling

Inference execution parameters are managed in `paddleocr/_common_args.py`. The function `parse_common_args` enforces supported hardware engines, precision rules, and thread configurations [paddleocr/_common_args.py:38-74]().

```python
# Configuration validation pattern in paddleocr/_common_args.py
def parse_common_args(kwargs, *, default_enable_hpi):
    default_vals = {
        "device": DEFAULT_DEVICE,
        "engine": None,
        "engine_config": None,
        "enable_hpi": default_enable_hpi,
        "use_tensorrt": DEFAULT_USE_TENSORRT,
        "precision": DEFAULT_PRECISION,
        "enable_mkldnn": DEFAULT_ENABLE_MKLDNN,
        "mkldnn_cache_capacity": DEFAULT_MKLDNN_CACHE_CAPACITY,
        "cpu_threads": DEFAULT_CPU_THREADS,
        "enable_cinn": DEFAULT_USE_CINN,
    }
    ...
```
Sources: [paddleocr/_common_args.py:38-51]()

---

## Quick Start Examples

### Command Line Interface (CLI)
The `paddleocr` command routes requests to subcommands using engine configurations defined in `paddleocr/_common_args.py` [paddleocr/_common_args.py:29-35]().

```bash
# Run universal OCR (PP-OCRv6) using Paddle engine
paddleocr ocr -i ./general_ocr_002.png --engine paddle

# Run Text Detection module
paddleocr text_detection -i ./general_ocr_001.png --engine paddle
```
Sources: [docs/quick_start.en.md:57-77]()

### Python API Usage
Instantiating `PaddleOCR` or modular extractors allows direct integration within Python scripts [docs/quick_start.en.md:120-184]().

```python
from paddleocr import PaddleOCR, TextDetection

# Initialize universal OCR pipeline
ocr = PaddleOCR(engine="paddle")
result = ocr.predict("./general_ocr_002.png")
for res in result:
    res.print()

# Initialize text detection module
detector = TextDetection(engine="paddle")
output = detector.predict("general_ocr_001.png")
```
Sources: [docs/quick_start.en.md:120-185]()

---

## Pipeline and Package Dependency Mapping

```mermaid
graph LR
    DomainOCR[""General OCR Pipeline"" --> ExtrasOCR[""paddlex[ocr-core]"" pyproject.toml]
    DomainParser[""PP-StructureV3 Parser"" --> ExtrasParser[""paddlex[ocr,genai-client]"" pyproject.toml]
    DomainIE[""PP-ChatOCRv4 Information Extraction"" --> ExtrasIE[""paddlex[ie]"" pyproject.toml]
    DomainTrans[""PP-DocTranslation Pipeline"" --> ExtrasTrans[""paddlex[trans]"" pyproject.toml]
    DomainMD[""Doc-to-Markdown Converter"" --> ExtrasMD[""python-docx, openpyxl, python-pptx"" pyproject.toml]
```
Sources: [pyproject.toml:49-71](), [docs/version3.x/installation.en.md:37-45]()

---

# Page: Version Migration Guide

# Version Migration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/code_and_doc.en.md](docs/community/code_and_doc.en.md)
- [docs/community/code_and_doc.md](docs/community/code_and_doc.md)
- [docs/update/update.en.md](docs/update/update.en.md)
- [docs/update/update.md](docs/update/update.md)
- [docs/version2.x/legacy/paddle_cloud.md](docs/version2.x/legacy/paddle_cloud.md)
- [docs/version2.x/ppocr/blog/multi_languages.en.md](docs/version2.x/ppocr/blog/multi_languages.en.md)
- [docs/version2.x/ppocr/blog/multi_languages.md](docs/version2.x/ppocr/blog/multi_languages.md)
- [docs/version2.x/ppocr/installation.md](docs/version2.x/ppocr/installation.md)
- [docs/version2.x/ppocr/quick_start.en.md](docs/version2.x/ppocr/quick_start.en.md)
- [docs/version2.x/ppocr/quick_start.md](docs/version2.x/ppocr/quick_start.md)

</details>



## Purpose and Scope

This document provides comprehensive guidance for migrating code and systems from PaddleOCR 2.x to PaddleOCR 3.x. It covers major architectural changes, API modifications, pipeline renames, deprecated features, and dependency updates that affect backward compatibility. Users currently running PaddleOCR 2.x should consult this guide before upgrading to understand breaking changes and required code modifications.

PaddleOCR 3.x represents a fundamental architectural redesign, shifting from a monolithic utility-based structure to a modular, plugin-based system integrated with [PaddleX](https://github.com/PaddlePaddle/PaddleX) [docs/update/update.md:121-129]().

Sources: [docs/update/update.md:121-129]()

## 1. Architecture Evolution: 2.x to 3.x

The following diagram illustrates the fundamental architectural shift from PaddleOCR 2.x to 3.x, highlighting the transition from a monolithic utility-based structure to a unified pipeline wrapper system.

**PaddleOCR 2.x vs 3.x Architecture Comparison**

```mermaid
graph TB
    subgraph "PaddleOCR_2.x_Architecture"
        [UserCode2] --> [PaddleOCR_API_OCR_class]
        [PaddleOCR_API_OCR_class] --> [Text_Detection]
        [PaddleOCR_API_OCR_class] --> [Text_Recognition]
        [PaddleOCR_API_OCR_class] --> [PPStructure]
        [Text_Detection] --> [Various_Utilities_Duplicated_Code]
        [Text_Recognition] --> [Various_Utilities_Duplicated_Code]
        [PPStructure] --> [Various_Utilities_Duplicated_Code]
        [Various_Utilities_Duplicated_Code] --> [PaddlePaddle_2.x]
    end
    
    subgraph "PaddleOCR_3.x_Architecture"
        [UserCode3] --> [Unified_API_Layer]
        [Unified_API_Layer] --> [PaddleX_Integration]
        [PaddleX_Integration] --> [Pipeline_Orchestration]
        [Pipeline_Orchestration] --> [High_performance_Inference_Plugins]
        [Pipeline_Orchestration] --> [PaddlePaddle_3_0_or_3_1]
        [High_performance_Inference_Plugins] --> [PaddlePaddle_3_0_or_3_1]
    end
```
Sources: [docs/update/update.md:121-129]()

**Key architectural changes:**
1. **Unified Base Class:** All pipelines in 3.x benefit from a modular design implemented via the PaddleX integration layer [docs/update/update.md:129-129]().
2. **PaddleX Integration:** PaddleOCR 3.x merges the underlying capabilities of PaddleX 3.0 for model inference, preprocessing, and multi-model combination [docs/update/update.md:129-129]().
3. **Clean Separation:** User-facing APIs remain simple while complex multi-model orchestration is handled by the underlying PaddleX layer [docs/update/update.md:129-129]().
4. **Dependency Decoupling:** Core and optional dependencies are now separated. Basic text recognition requires only minimal core dependencies, while document parsing and information extraction require additional opt-in installations [docs/update/update.en.md:31-32]().

Sources: [docs/update/update.md:121-129](), [docs/update/update.en.md:31-32]()

## 2. Version Compatibility Matrix

PaddleOCR 3.x introduces strict version dependencies, requiring PaddlePaddle 3.0+ for optimized performance, CINN compiler support, and hardware adaptation. As of version 3.2.0, it fully supports PaddlePaddle 3.1.0 and 3.1.1 [docs/update/update.en.md:15-16]().

| PaddleOCR Version | PaddlePaddle Version Support | Key Features |
| :--- | :--- | :--- |
| `2.x` | `2.0.0` to `2.6.x` | Legacy PP-OCRv2/v3/v4 support [docs/version2.x/ppocr/quick_start.md:20-27]() |
| `3.0.x` | `3.0.0-beta` | PP-OCRv5, PP-StructureV3, PP-ChatOCRv4 [docs/update/update.md:121-127]() |
| `3.2.x` | `3.1.0`, `3.1.1` | CUDA 12 support, C++ parity with Python [docs/update/update.en.md:15-18]() |

**Hardware and Runtime Support:**
* **CUDA:** High-performance inference supports CUDA 12 as of version 3.2.0 [docs/update/update.en.md:18-18]().
* **Backends:** Inference can be performed using either the Paddle Inference or ONNX Runtime backends [docs/update/update.en.md:18-18]().
* **New Hardware:** Added support for NVIDIA RTX 50 series graphics cards on Windows [docs/update/update.en.md:33-33]().

Sources: [docs/update/update.en.md:15-33](), [docs/version2.x/ppocr/quick_start.md:20-27](), [docs/update/update.md:121-127]()

## 3. API Changes and Migration

### 3.1 Code Entity Mapping: Python API

The following diagram bridges the natural language concept of "Inference Configuration" to the specific code entities and configuration modules used in the 3.x migration.

**3.x Inference Code Entity Map**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        [MigrateInference]
        [ConfigurePipeline]
        [HandleResults]
    end

    subgraph "Code_Entity_Space"
        [MigrateInference] --> [PaddleOCR_API]
        [ConfigurePipeline] --> [YAML_Config]
        [ConfigurePipeline] --> [CLI_Arguments]
        [HandleResults] --> [Markdown_Output]
        [HandleResults] --> [JSON_Output]
    end

    [PaddleOCR_API] -- "uses" --> [YAML_Config]
    [PaddleOCR_API] -- "uses" --> [CLI_Arguments]
    [PaddleOCR_API] -- "returns" --> [Markdown_Output]
    [PaddleOCR_API] -- "returns" --> [JSON_Output]
```
Sources: [docs/update/update.md:129-133](), [docs/update/update.en.md:70-80]()

The following diagram bridges the natural language concepts of upgrading pipeline models to the underlying codebase classes and execution scripts.

**Pipeline Migration Code Entity Map**

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        [UpgradeTextRecognition]
        [ParseDocumentLayout]
    end

    subgraph "Code_Entity_Space"
        [UpgradeTextRecognition] --> [PP_OCRv5]
        [ParseDocumentLayout] --> [PP_StructureV3]
        [PP_OCRv5] --> [PaddleXPredictorWrapper]
        [PP_StructureV3] --> [PaddleXPipelineWrapper]
    end
```
Sources: [docs/update/update.md:123-125]()

**Key changes in the API:**
* **Unified Interface:** PaddleOCR 3.0 unified and optimized the Python API and CLI [docs/update/update.md:129-129]().
* **Model Naming:** A more standardized and unified naming rule was introduced for all models in 3.0 [docs/update/update.md:133-133]().
* **Default Behavior:** The default download source for models changed from `BOS` to `HuggingFace` [docs/update/update.en.md:76-76]().
* **MKL-DNN:** CPU inference now defaults to using MKL-DNN, with a configurable cache size limit to prevent memory bloat [docs/update/update.en.md:70-80]().

Sources: [docs/update/update.md:129-133](), [docs/update/update.en.md:70-80]()

### 3.2 PP-Structure Migration

Users must migrate from the legacy `PP-StructureV2` to `PP-StructureV3`.

**PP-StructureV3 Improvements:**
* **Layout Parsing:** Optimized complex layout reading order and supports end-to-end conversion to Markdown and JSON [docs/update/update.md:125-125]().
* **Sorting Logic:** Improved partition sorting for complex vertical layouts [docs/update/update.en.md:78-78]().
* **Chart Parsing:** Introduced the `PP-Chart2Table` module for chart-to-table conversion [docs/update/update.en.md:36-36]().
* **New Components:** Added `PP-DocLayout` series (L/M/S) for high-quality layout detection across 23 categories [docs/update/update.md:139-140]().

Sources: [docs/update/update.md:125-140](), [docs/update/update.en.md:36-78]()

## 4. Pipeline Name Mapping

PaddleOCR 3.x introduces several new model pipelines that replace or extend 2.x functionality.

| Legacy 2.x Pipeline | New 3.x Pipeline | Description |
| :--- | :--- | :--- |
| `PP-OCRv4` | `PP-OCRv5` | Improved accuracy by 13% and support for complex handwriting [docs/update/update.md:123-123](). |
| `PP-StructureV2` | `PP-StructureV3` | Universal document parsing with layout-first strategy [docs/update/update.md:125-125](). |
| `PP-ChatOCRv3` | `PP-ChatOCRv4-doc` | Integrates ERNIE 4.5 and supports local LLMs [docs/update/update.md:127-127](). |
| N/A | `PP-DocTranslation` | New pipeline for Markdown-based document translation [docs/update/update.en.md:59-59](). |
| N/A | `doc_preprocessor` | New pipeline for distortion correction and orientation [docs/update/update.md:107-107](). |

Sources: [docs/update/update.md:123-127](), [docs/update/update.en.md:59-59]()

## 5. Deprecated Features and Legacy Support

| Deprecated Feature | Replacement / Migration Path |
| :--- | :--- |
| `xxx.pdmodel` files | Static graph models now use `xxx.json` format in Paddle 3.0 [docs/update/update.md:131-131](). |
| Legacy `BOS` source | Use `HuggingFace` or set `PADDLE_PDX_MODEL_SOURCE=BOS` [docs/update/update.en.md:76-76](). |
| Manual CLI params | Use unified CLI with usage hints when no params are provided [docs/update/update.md:110-110](). |
| `PP-StructureV2` | Migrated to `PP-StructureV3` [docs/update/update.md:125-125](). |

**Legacy Reference:**
Users maintaining older deployments can still access legacy documentation for algorithms like DB, CRNN, and SVTR under the legacy systems reference sections [docs/version2.x/legacy/paddle_cloud.md:1-12]() (referring to legacy deployment utilities and historical system notes).

Sources: [docs/update/update.md:110-131](), [docs/update/update.en.md:76-76](), [docs/version2.x/legacy/paddle_cloud.md:1-12]()

---

# Page: Core Pipelines and Models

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

# Page: PP-OCRv5 and PP-OCRv6 Universal Text Recognition

# PP-OCRv5 and PP-OCRv6 Universal Text Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/rec/PP-OCRv5/multi_language/arabic_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/arabic_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/cyrillic_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/cyrillic_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/devanagari_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/devanagari_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/ta_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/ta_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/te_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/te_PP-OCRv5_mobile_rec.yaml)
- [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.en.md](docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.en.md)
- [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.md](docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.md)
- [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md](docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md)
- [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.md](docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.md)
- [docs/version3.x/algorithm/PP-StructureV3/PP-StructureV3.en.md](docs/version3.x/algorithm/PP-StructureV3/PP-StructureV3.en.md)
- [docs/version3.x/algorithm/PP-StructureV3/PP-StructureV3.md](docs/version3.x/algorithm/PP-StructureV3/PP-StructureV3.md)
- [docs/version3.x/module_usage/doc_img_orientation_classification.en.md](docs/version3.x/module_usage/doc_img_orientation_classification.en.md)
- [docs/version3.x/module_usage/doc_img_orientation_classification.md](docs/version3.x/module_usage/doc_img_orientation_classification.md)
- [docs/version3.x/module_usage/doc_vlm.en.md](docs/version3.x/module_usage/doc_vlm.en.md)
- [docs/version3.x/module_usage/doc_vlm.md](docs/version3.x/module_usage/doc_vlm.md)
- [docs/version3.x/module_usage/layout_detection.en.md](docs/version3.x/module_usage/layout_detection.en.md)
- [docs/version3.x/module_usage/layout_detection.md](docs/version3.x/module_usage/layout_detection.md)
- [docs/version3.x/module_usage/seal_text_detection.en.md](docs/version3.x/module_usage/seal_text_detection.en.md)
- [docs/version3.x/module_usage/seal_text_detection.md](docs/version3.x/module_usage/seal_text_detection.md)
- [docs/version3.x/module_usage/table_cells_detection.en.md](docs/version3.x/module_usage/table_cells_detection.en.md)
- [docs/version3.x/module_usage/table_cells_detection.md](docs/version3.x/module_usage/table_cells_detection.md)
- [docs/version3.x/module_usage/table_classification.en.md](docs/version3.x/module_usage/table_classification.en.md)
- [docs/version3.x/module_usage/table_classification.md](docs/version3.x/module_usage/table_classification.md)
- [docs/version3.x/module_usage/table_structure_recognition.en.md](docs/version3.x/module_usage/table_structure_recognition.en.md)
- [docs/version3.x/module_usage/table_structure_recognition.md](docs/version3.x/module_usage/table_structure_recognition.md)
- [docs/version3.x/module_usage/text_detection.en.md](docs/version3.x/module_usage/text_detection.en.md)
- [docs/version3.x/module_usage/text_detection.md](docs/version3.x/module_usage/text_detection.md)
- [docs/version3.x/module_usage/text_image_unwarping.en.md](docs/version3.x/module_usage/text_image_unwarping.en.md)
- [docs/version3.x/module_usage/text_image_unwarping.md](docs/version3.x/module_usage/text_image_unwarping.md)
- [docs/version3.x/module_usage/text_recognition.en.md](docs/version3.x/module_usage/text_recognition.en.md)
- [docs/version3.x/module_usage/text_recognition.md](docs/version3.x/module_usage/text_recognition.md)
- [docs/version3.x/module_usage/textline_orientation_classification.en.md](docs/version3.x/module_usage/textline_orientation_classification.en.md)
- [docs/version3.x/module_usage/textline_orientation_classification.md](docs/version3.x/module_usage/textline_orientation_classification.md)
- [docs/version3.x/paddlex/quick_start.en.md](docs/version3.x/paddlex/quick_start.en.md)
- [docs/version3.x/paddlex/quick_start.md](docs/version3.x/paddlex/quick_start.md)
- [paddleocr/_pipelines/ocr.py](paddleocr/_pipelines/ocr.py)
- [ppocr/utils/dict/ppocrv5_latin_dict.txt](ppocr/utils/dict/ppocrv5_latin_dict.txt)
- [tests/pipelines/test_ocr.py](tests/pipelines/test_ocr.py)

</details>



This page documents the PP-OCRv5 and PP-OCRv6 Universal Text Recognition pipelines. It details the modular architecture, the transition to the `PPLCNetV4` unified backbone in v6, model variants, multi-language support, and technical implementation for high-performance text extraction.

---

## Overview

The Universal OCR pipeline in PaddleOCR is designed to convert text from images into editable, machine-readable data. It supports multiple generations of PP-OCR models, notably scaling up to PP-OCRv5 and PP-OCRv6 [paddleocr/_pipelines/ocr.py:58]().

**PP-OCRv6 Highlights:**
- **Unified Backbone:** Built on the newly designed `PPLCNetV4` unified backbone [docs/version3.x/module_usage/text_recognition.md:31]().
- **Model Tiers:** Offers `tiny`, `small`, and `medium` tiers to balance precision and speed [docs/version3.x/module_usage/text_recognition.md:31]().
- **Accuracy Gains:** The `medium` tier achieves a significant improvement in recognition and detection over previous generations while maintaining fast inference [docs/version3.x/module_usage/text_recognition.md:31]().
- **Expanded Language Support:** A single model weight supports up to 50 languages (with the tiny tier supporting 49), including Chinese, English, Japanese, and Latin-script languages [docs/version3.x/module_usage/text_recognition.md:31]().

**PP-OCRv5 Highlights:**
- **Unified Recognition:** Handles Simplified/Traditional Chinese, English, Japanese, and Pinyin in a single weight file [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.en.md:3]().
- **Accuracy:** `PP-OCRv5_server_rec` and `PP-OCRv5_server_det` achieve high accuracy across handwritten, vertical, and ancient texts [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.en.md:3]().
- **Language Support:** Supports extensive multilingual configurations via dedicated YAML files [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.md:2]().

Sources: [paddleocr/_pipelines/ocr.py:58](), [docs/version3.x/module_usage/text_recognition.md:25-31](), [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.en.md:3]()

---

## Pipeline Architecture and Data Flow

The pipeline is modular, consisting of five primary components. While Text Detection (`TextDetection`) and Recognition (`TextRecognition`) form the core, optional modules handle document-level geometry and orientation [paddleocr/_pipelines/ocr.py:66-154]().

### System Data Flow Diagram
This diagram maps the logical OCR process to the specific modules and classes utilized in the PP-OCRv5/v6 pipelines.

```mermaid
graph TD
    Input["Image/PDF Input"]
    
    subgraph Preprocessing["Optional Preprocessing Modules"]
        DocOri["DocImgOrientationClassification\n(PP-LCNet_x1_0_doc_ori)"]
        Unwarp["TextImageUnwarping\n(UVDoc)"]
    end

    subgraph Core_OCR["Core OCR Modules (paddleocr/_pipelines/ocr.py)"]
        TextDet["TextDetection Class\n(PP-OCRv6_medium_det / PP-OCRv5_server_det)"]
        LineOri["TextLineOrientationClassification\n(PP-LCNet_x0_25_textline_ori)"]
        TextRec["TextRecognition Class\n(PP-OCRv6_medium_rec / PP-OCRv5_server_rec)"]
    end

    Output["Structured Text Result"]

    Input --> DocOri
    DocOri --> Unwarp
    Unwarp --> TextDet
    TextDet -- "Bounding Boxes" --> LineOri
    LineOri -- "Normalized Crops" --> TextRec
    TextRec --> Output

    style TextDet stroke-width:4px
    style TextRec stroke-width:4px
```
Sources: [paddleocr/_pipelines/ocr.py:66-154](), [docs/version3.x/module_usage/text_detection.md:27-52](), [docs/version3.x/module_usage/text_recognition.md:25-48]()

---

## Module Technical Details

### 1. Document Preprocessing (Optional)
- **Document Orientation Classification:** Detects 0°, 90°, 180°, and 270° orientations using `PP-LCNet` variants [paddleocr/_pipelines/ocr.py:69-70]().
- **Text Image Unwarping:** Corrects geometric distortion and curvature using the `UVDoc` model [paddleocr/_pipelines/ocr.py:71-72]().
- **Text Line Orientation:** Corrects orientation for individual line crops before recognition [paddleocr/_pipelines/ocr.py:75-77]().

Sources: [paddleocr/_pipelines/ocr.py:69-83]()

### 2. Text Detection
The detection module identifies bounding boxes for text regions. PP-OCRv6 introduces tiered models for different hardware constraints, utilizing `PPLCNetV4` combined with `RepLKFPN` for robust feature aggregation [docs/version3.x/module_usage/text_detection.md:27-52]().

| Generation | Model Variant | Size (MB) | Backbone + Neck | Target Deployment |
| :--- | :--- | :--- | :--- | :--- |
| **v6** | `PP-OCRv6_medium_det` | 59.4 | PPLCNetV4 + RepLKFPN | Server [docs/version3.x/module_usage/text_detection.md:27-33]() |
| **v6** | `PP-OCRv6_small_det` | 9.6 | PPLCNetV4 + RepLKFPN | Mobile [docs/version3.x/module_usage/text_detection.md:36-43]() |
| **v6** | `PP-OCRv6_tiny_det` | 1.9 | PPLCNetV4 + RepLKFPN | IoT / Edge [docs/version3.x/module_usage/text_detection.md:46-52]() |
| **v5** | `PP-OCRv5_server_det` | 84.3 | DBNet Architecture | High-perf Server [docs/version3.x/module_usage/text_detection.md:54-60]() |
| **v5** | `PP-OCRv5_mobile_det` | 4.7 | DBNet Architecture | Mobile Devices [docs/version3.x/module_usage/text_detection.md:63-69]() |

Sources: [docs/version3.x/module_usage/text_detection.md:27-70]()

### 3. Text Recognition
The recognition module decodes characters from detected regions. PP-OCRv6 utilizes the `PPLCNetV4` backbone with `LightSVTR` and CTC/NRTR multi-head decoders [docs/version3.x/module_usage/text_recognition.md:25-31]().

| Generation | Model Variant | Size (MB) | Backbone | Accuracy (%) |
| :--- | :--- | :--- | :--- | :--- |
| **v6** | `PP-OCRv6_medium_rec` | 73.3 | PPLCNetV4 + LightSVTR | 83.2* [docs/version3.x/module_usage/text_recognition.md:25-30]() |
| **v6** | `PP-OCRv6_small_rec` | 20.4 | PPLCNetV4 + LightSVTR | 81.3* [docs/version3.x/module_usage/text_recognition.md:34-39]() |
| **v6** | `PP-OCRv6_tiny_rec` | 4.4 | PPLCNetV4 + LightSVTR | 73.5* [docs/version3.x/module_usage/text_recognition.md:42-47]() |
| **v5** | `PP-OCRv5_server_rec` | 81.0 | Standard Backbone | 86.38 [docs/version3.x/module_usage/text_recognition.md:50-56]() |
| **v5** | `PP-OCRv5_mobile_rec` | 16.0 | Standard Backbone | 81.29 [docs/version3.x/module_usage/text_recognition.md:60-66]() |

Sources: [docs/version3.x/module_usage/text_recognition.md:25-67]()

---

## Implementation and API Usage

The pipeline is implemented via the `PaddleOCR` class in `paddleocr/_pipelines/ocr.py`, which inherits from `PaddleXPipelineWrapper` to orchestrate underlying detection and recognition predictors [paddleocr/_pipelines/ocr.py:66-96]().

### Code Entity Association Diagram
This diagram links user-facing execution methods to internal pipeline and module classes.

```mermaid
graph LR
    UserApp["Python Script / CLI"]
    
    subgraph Pipeline_Logic["paddleocr/_pipelines/ocr.py"]
        P_OCR["PaddleOCR Class"]
    end

    subgraph Module_Entities["Module Classes"]
        Det["TextDetection\n(text_detection.md)"]
        Rec["TextRecognition\n(text_recognition.md)"]
        Ori["DocImgOrientationClassification"]
    end

    UserApp -- "init(ocr_version='PP-OCRv6')" --> P_OCR
    P_OCR -- "Instantiates" --> Det
    P_OCR -- "Instantiates" --> Rec
    P_OCR -- "Optional Check" --> Ori
```
Sources: [paddleocr/_pipelines/ocr.py:66-154](), [docs/version3.x/module_usage/text_detection.md:172-182]()

### CLI and Python Usage
The pipeline can be invoked via the `paddleocr` command-line tool or the Python SDK [docs/version3.x/module_usage/text_detection.md:172-182]().

```bash
# General OCR prediction using command line
paddleocr text_detection -i general_ocr_001.png --model_name PP-OCRv6_medium_det

# Specify an alternative inference engine
paddleocr text_detection -i general_ocr_001.png --engine onnxruntime
```

```python
from paddleocr import PaddleOCR

# Initialize pipeline with PP-OCRv6 defaults
ocr = PaddleOCR(ocr_version="PP-OCRv6", lang="ch")

# Perform prediction on an image
result = ocr.predict("general_ocr_001.png")
for res in result:
    res.print()
```
Sources: [paddleocr/_pipelines/ocr.py:66-121](), [docs/version3.x/module_usage/text_detection.md:172-200]()

---

## Multi-Language and Specialized Support

### 1. Multi-Language Support
- **PP-OCRv6:** A single model supports 50 languages, merging multi-script capabilities into unified weights [docs/version3.x/module_usage/text_recognition.md:31]().
- **PP-OCRv5:** Supports multiple language groups (e.g., Arabic, Devanagari, Cyrillic) via specialized configuration files [configs/rec/PP-OCRv5/multi_language/arabic_PP-OCRv5_mobile_rec.yaml:1-10]().

### 2. Specialized Downstream Pipelines
The Universal OCR pipeline serves as the foundation for higher-level document AI tasks:
- **PP-StructureV3:** Utilizes the OCR subline to recover multi-column reading order and convert documents into Markdown format [docs/version3.x/algorithm/PP-StructureV3/PP-StructureV3.md:2]().
- **Seal Recognition:** Integrates text detection and recognition to parse curved seal text [docs/version3.x/module_usage/seal_text_detection.md:9]().
- **Table Recognition v2:** Combines table structure recognition (`SLANet`) with text extraction cells [docs/version3.x/module_usage/table_structure_recognition.en.md:9]().

Sources: [docs/version3.x/module_usage/text_recognition.md:31](), [docs/version3.x/algorithm/PP-StructureV3/PP-StructureV3.md:2](), [docs/version3.x/module_usage/seal_text_detection.md:7-10](), [docs/version3.x/module_usage/table_structure_recognition.en.md:7-10]()

---

# Page: PaddleOCR-VL Vision-Language Model

# PaddleOCR-VL Vision-Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.5.en.md](docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.5.en.md)
- [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.5.md](docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.5.md)
- [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.6.en.md](docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.6.en.md)
- [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.6.md](docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.6.md)
- [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md](docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md)
- [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.md](docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.md)
- [docs/version3.x/inference_deployment/serving/paddleocr_official_api/go.en.md](docs/version3.x/inference_deployment/serving/paddleocr_official_api/go.en.md)
- [docs/version3.x/inference_deployment/serving/paddleocr_official_api/go.md](docs/version3.x/inference_deployment/serving/paddleocr_official_api/go.md)
- [docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.en.md](docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.en.md)
- [docs/version3.x/inference_deployment/serving/paddleocr_official_api/typescript.en.md](docs/version3.x/inference_deployment/serving/paddleocr_official_api/typescript.en.md)
- [docs/version3.x/inference_deployment/serving/paddleocr_official_api/typescript.md](docs/version3.x/inference_deployment/serving/paddleocr_official_api/typescript.md)

</details>



## Purpose and Scope

This document provides a high-level overview of **PaddleOCR-VL**, a state-of-the-art vision-language model (VLM) engineered specifically for document parsing and element recognition within the PaddleOCR ecosystem. PaddleOCR-VL integrates visual encoding and language modeling to accurately parse complex documents, handling text, tables, formulas, charts, and seals.

This page covers the core architecture, version evolution, performance metrics, and comparison against traditional pipeline approaches. As a parent page, it introduces key sub-topics and links to dedicated child pages for deep technical dives:
- **Architecture, Configuration, and Preprocessing**: [PaddleOCR-VL Architecture and Configuration](#2.2.1)
- **Inference Backends and Acceleration**: [PaddleOCR-VL Inference Backends and Acceleration](#2.2.2)
- **Service Deployment and Production**: [PaddleOCR-VL Service Deployment](#2.2.3)

Sources: [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md:1-4](), [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.5.en.md:1-3]()

---

## Model Versions and Evolution

PaddleOCR-VL has evolved through major iterations to enhance multi-element recognition and physical robustness:

| Version | Release Date | Key Metrics & Improvements |
|---------|--------------|----------------------------|
| **PaddleOCR-VL v1** | October 2025 | Initial release; 109 languages; 0.9B parameter VLM combining NaViT visual encoder with ERNIE-4.5-0.3B. |
| **PaddleOCR-VL-1.5** | January 2026 | 94.5% accuracy on OmniDocBench v1.5; irregular bounding box support; added seal recognition and text spotting. |
| **PaddleOCR-VL-1.6** | May 2026 | **96.33% accuracy** on OmniDocBench v1.6; SOTA across text, formula, and table parsing; enhanced ancient document and rare character support. |

### PaddleOCR-VL-1.6 Progressive Post-Training
PaddleOCR-VL-1.6 adopts a systematic data engine and a progressive three-stage post-training strategy (continued pre-training, supervised fine-tuning, and reinforcement learning) to optimize underperforming areas while retaining the ultra-compact 0.9B parameter footprint.

Sources: [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.6.en.md:1-3](), [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.5.en.md:1-4]()

---

## Architecture Overview

### High-Level Model Structure

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        InputDoc["Document Image"]
        StructOutput["Structured Markdown / LaTeX / JSON"]
    end

    subgraph "CodeEntitySpace"
        Preproc["ImagePreproc / imaug operators"]
        NaViTEnc["NaViTVisualEncoder<br/>Dynamic Resolution Encoder"]
        ErnieModel["ERNIEModel / LanguageDecoder<br/>ERNIE-4.5-0.3B"]
        VLRecModule["VLRecognizer<br/>Inference Engine"]
    end

    InputDoc --> Preproc
    Preproc --> NaViTEnc
    NaViTEnc --> ErnieModel
    ErnieModel --> VLRecModule
    VLRecModule --> StructOutput
```
**Diagram: PaddleOCR-VL Architecture Code Mapping** - Maps high-level data flow to internal code modules and components.

### Key Architectural Characteristics
- **Two-Stage Workflow**: Combines `LayoutDetection` for region cropping and reading order recovery with `VLRecognizer` for fine-grained VLM-based element decoding. [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md:13-27]()
- **Compact & Efficient**: The 0.9B VLM core integrates a NaViT-style dynamic high-resolution patch encoder with the lightweight `ERNIE-4.5-0.3B` language model. [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md:1-4]()
- **Multilingual & Multi-Element**: Native support for 109 languages and complex structures such as tables, formulas, charts, and seals. [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md:10-21]()

For detailed VLM architecture configuration, feature modules, and parameter tuning, see [PaddleOCR-VL Architecture and Configuration](#2.2.1).

Sources: [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md:1-27](), [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.5.en.md:1-4]()

---

## Integration and Access

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIUser["CLI User / Python Client"]
        ParsedResult["Parsed Document Artifacts"]
    end

    subgraph "CodeEntitySpace"
        CLI["paddleocr CLI<br/>(paddleocr.entrypoints.cli)"]
        PythonAPI["PaddleOCRVL Class<br/>(paddleocr.pipelines.paddleocr_vl)"]
        ParserPipeline["DocumentParserPipeline<br/>(paddleocr.pipelines.doc_parser)"]
        LayoutComp["LayoutDetectionModule"]
        RecComp["VLRecognizerModule"]
    end

    CLIUser --> CLI
    CLIUser --> PythonAPI
    CLI --> ParserPipeline
    PythonAPI --> ParserPipeline
    ParserPipeline --> LayoutComp
    ParserPipeline --> RecComp
    RecComp --> ParsedResult
```
**Diagram: PaddleOCR-VL Integration Stack** - Associates user-facing execution entrypoints with internal pipeline classes and modules.

Sources: [docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.en.md:1-35](), [docs/version3.x/inference_deployment/serving/paddleocr_official_api/go.en.md:1-35]()

---

## Hardware and Backend Support Matrix

PaddleOCR-VL supports various acceleration frameworks and hardware architectures. For deep details on backend tuning, dynamic shapes, and memory management, see [PaddleOCR-VL Inference Backends and Acceleration](#2.2.2).

| Backend | NVIDIA GPU | Kunlunxin XPU | MetaX GPU | Iluvatar GPU | Apple Silicon | x64 CPU |
|---------|------------|---------------|-----------|--------------|---------------|---------|
| **PaddlePaddle** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **vLLM** | ✅ (CC≥8.0) | 🚧 | 🚧 | 🚧 | ❌ | ❌ |
| **FastDeploy** | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| **MLX-VLM** | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| **llama.cpp** | ✅ | 🚧 | 🚧 | 🚧 | 🚧 | ✅ |

Sources: [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md:111-119](), [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:46-60]()

---

## VLM vs. Pipeline Approaches

PaddleOCR-VL represents a paradigm shift compared to traditional modular pipeline approaches (such as PP-OCRv6 + PP-StructureV3):
- **Unified Modeling**: Replaces separate detection, orientation, recognition, and table structure modules with a single unified vision-language model. [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md:3-14]()
- **Contextual Semantic Parsing**: Leverages the underlying `ERNIE-4.5` language model to resolve ambiguous characters, cross-page headers, and table formatting using global linguistic context. [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md:1-15]()
- **Robustness to Physical Distortion**: Native polygonal detection and dynamic patch encoding handle challenging real-world degradations (skew, warping, illumination, screen photos) covered in Real5-OmniDocBench. [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.5.en.md:1-4]()

For production deployment patterns, scaling architectures, and Triton inference services, see [PaddleOCR-VL Service Deployment](#2.2.3).

Sources: [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL.en.md:1-22](), [docs/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.5.en.md:1-4]()

---

# Page: PaddleOCR-VL Architecture and Configuration

# PaddleOCR-VL Architecture and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL.md](docs/version3.x/pipeline_usage/PaddleOCR-VL.md)
- [paddleocr/_pipelines/paddleocr_vl.py](paddleocr/_pipelines/paddleocr_vl.py)

</details>



## Purpose and Scope

This page documents the internal architecture of the PaddleOCR-VL pipeline, the design of its core Vision-Language Model (VLM), layout detection configurations, preprocessing options, feature modules, and parameter tuning. It covers model components (NaViT visual encoder and ERNIE-4.5 language model), pipeline execution flow, configuration parameters, and multiple inference backend options [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:10-20]().

PaddleOCR-VL is a specialized document parsing model designed for high-accuracy element recognition. It integrates layout analysis with VLM-based recognition to process text, tables, formulas, and charts within documents [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:10-18](). As of May 28, 2026, the latest version **v1.6** achieves 96.3% accuracy on OmniDocBench v1.6 while maintaining architectural consistency with v1.5 [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:14-14]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:10-20]()

---

## Architecture Overview

### Pipeline Composition

PaddleOCR-VL is a complete document parsing pipeline that combines traditional computer vision modules with a Vision-Language Model. The pipeline consists of two primary stages: **Layout Analysis** and **VLM-based Recognition** [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:16-20]().

**Pipeline Execution Flow**

```mermaid
graph TB
    Input["Input (Image/PDF)"] --> Preprocess["Optional Preprocessing"]
    
    subgraph OptionalPreprocessing["Optional Preprocessing"]
        DocOrient["doc_orientation_classify_model"]
        DocUnwarp["doc_unwarping_model"]
    end
    
    Preprocess --> LayoutStage["Stage 1: Layout Analysis"]
    
    subgraph LayoutStageSub["Stage 1: Layout Analysis"]
        LayoutDet["layout_detection_model (PP-DocLayoutV2/V3)"]
        LayoutSort["Layout Box Sorting & Reading Order"]
        LayoutCrop["Element-level Sub-image Cropping"]
    end
    
    LayoutStage --> VLMStage["Stage 2: VLM-based Recognition"]
    
    subgraph VLMStageSub["Stage 2: VLM-based Recognition"]
        PixelScale["min_pixels / max_pixels Scaling"]
        NaViTEnc["NaViT Visual Encoder"]
        ErnieLLM["ERNIE-4.5-0.3B LLM"]
        Sampling["temperature / top_p Sampling"]
    end
    
    VLMStage --> ResultMerge["Result Merging"]
    
    subgraph ResultMergeSub["Result Merging"]
        FormatBlock["Markdown/JSON Formatting"]
        MergeOrder["Merge Results by Reading Order"]
    end
    
    ResultMerge --> FinalOutput["Final Output"]
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:14-20](), [paddleocr/_pipelines/paddleocr_vl.py:100-155]()

The `PaddleOCRVL` class in `paddleocr/_pipelines/paddleocr_vl.py` provides the Python interface to control these flags:
- `use_doc_orientation_classify`: Enables document rotation correction [paddleocr/_pipelines/paddleocr_vl.py:58-58]().
- `use_doc_unwarping`: Enables document dewarping for curved/distorted pages [paddleocr/_pipelines/paddleocr_vl.py:59-59]().
- `use_layout_detection`: Enables layout region detection (enabled by default) [paddleocr/_pipelines/paddleocr_vl.py:60-60]().
- `use_chart_recognition`: Enables specialized chart parsing [paddleocr/_pipelines/paddleocr_vl.py:61-61]().
- `use_seal_recognition`: Enables seal/stamp recognition [paddleocr/_pipelines/paddleocr_vl.py:62-62]().

Sources: [paddleocr/_pipelines/paddleocr_vl.py:37-68](), [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:12-14]()

### Model Architecture and Entity Mapping

The core recognition engine is a compact Vision-Language Model. Version 1.5/1.6 introduced support for irregular-shaped bounding box localization, significantly improving performance in real-world scenarios like screen photography and scanning [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:12-14]().

**PaddleOCR-VL System to Code Entity Mapping**

```mermaid
graph LR
    subgraph CodeEntitySpace["Code Entity Space"]
        ClassPipeline["class PaddleOCRVL"]
        MethodPredictIter["predict_iter()"]
        ParamsDict["_params dict"]
        BackendsList["_SUPPORTED_VL_BACKENDS"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space"]
        LayoutAnalysis["Layout Analysis"]
        VLMRecognition["VLM Recognition"]
        Preprocessing["Preprocessing"]
        InferenceBackends["Inference Backends"]
    end

    ClassPipeline -- "orchestrates" --> LayoutAnalysis
    ClassPipeline -- "orchestrates" --> VLMRecognition
    MethodPredictIter -- "toggles" --> Preprocessing
    ParamsDict -- "configures" --> VLMRecognition
    BackendsList -- "defines" --> InferenceBackends
```

Sources: [paddleocr/_pipelines/paddleocr_vl.py:27-128](), [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:16-20]()

**Pipeline Wrapper to PaddleX Mapping**

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        Wrapper["PaddleXPipelineWrapper"]
        SubClass["PaddleOCRVL"]
        PropName["_paddlex_pipeline_name"]
        PredictMethod["predict()"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space"]
        BaseWrapper["Base Pipeline Wrapper"]
        PipelineVersion["PaddleOCR-VL v1/v1.5/v1.6 Versions"]
        VersionIdentifier["PaddleX Identifier Mapping"]
        InferenceExecution["Execution & Result Formatting"]
    end

    Wrapper -- "inherits" --> BaseWrapper
    SubClass -- "implements" --> PipelineVersion
    PropName -- "maps" --> VersionIdentifier
    PredictMethod -- "executes" --> InferenceExecution
```

Sources: [paddleocr/_pipelines/paddleocr_vl.py:21-37](), [paddleocr/_pipelines/paddleocr_vl.py:89-98]()

#### Components and Capabilities
- **Visual Encoder**: Uses a NaViT-style dynamic resolution architecture to handle images without forced resizing, preserving aspect ratios [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:10-10]().
- **Language Model**: Based on ERNIE-4.5-0.3B, supporting 109+ languages and complex element recognition [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:10-14]().
- **Irregular Bounding Boxes**: v1.5+ supports localization for skewed, warped, or screen-photographed documents [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:12-12]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:10-14]()

---

## Configuration System

### Parameter Handling and CLI

PaddleOCR-VL uses a common argument parsing system. The `PaddleOCRVL` class initializes with parameters that map directly to the underlying PaddleX pipeline [paddleocr/_pipelines/paddleocr_vl.py:38-68]().

**Key Pipeline Configuration Parameters**

| Parameter | Description | File Reference |
|-----------|-------------|----------------|
| `pipeline_version` | Supports "v1", "v1.5", "v1.6" | [paddleocr/_pipelines/paddleocr_vl.py:25-26]() |
| `layout_threshold` | Score threshold for layout detection | [paddleocr/_pipelines/paddleocr_vl.py:43-43]() |
| `vl_rec_backend` | Inference backend (native, vllm-server, etc.) | [paddleocr/_pipelines/paddleocr_vl.py:27-34]() |
| `vl_rec_server_url` | URL for remote VLM inference service | [paddleocr/_pipelines/paddleocr_vl.py:50-50]() |
| `min_pixels` | Minimum resolution for VLM input | [paddleocr/_pipelines/paddleocr_vl.py:121-121]() |
| `max_pixels` | Maximum resolution for VLM input | [paddleocr/_pipelines/paddleocr_vl.py:122-122]() |

Sources: [paddleocr/_pipelines/paddleocr_vl.py:37-69](), [paddleocr/_pipelines/paddleocr_vl.py:100-128]()

### PaddleX Integration

PaddleOCR-VL is implemented as a `PaddleXPipelineWrapper` [paddleocr/_pipelines/paddleocr_vl.py:37-37](). This allows it to leverage the unified PaddleX configuration system:

- **Pipeline Mapping**: The `_paddlex_pipeline_name` property maps internal versions to PaddleX pipeline identifiers (`PaddleOCR-VL-1.6`, etc.) [paddleocr/_pipelines/paddleocr_vl.py:89-98]().
- **Parameter Pass-through**: Prediction parameters like `repetition_penalty`, `temperature`, and `top_p` are passed directly to the `paddlex_pipeline.predict` method [paddleocr/_pipelines/paddleocr_vl.py:129-155]().

Sources: [paddleocr/_pipelines/paddleocr_vl.py:37-98](), [paddleocr/_pipelines/paddleocr_vl.py:129-155]()

---

## Inference Backend System

The pipeline architecture separates **Layout Analysis** (typically local PaddlePaddle) from the **VLM Recognition** backend. This allows offloading heavy VLM computation to specialized servers [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:20-22]().

### Backend Support Matrix

| Backend | Supported Hardware | Usage Scenario |
|---------|-------------------|----------------|
| **native** | NVIDIA, XPU, DCU, MetaX, CPU, Apple Silicon | Default local inference via PaddlePaddle |
| **vllm-server** | NVIDIA (CC 8.0+), NPU, AMD, Intel Arc | High-throughput GPU serving |
| **sglang-server** | NVIDIA (CC 8.0+) | Optimized latency for LLM/VLM |
| **fastdeploy-server** | NVIDIA, XPU, MetaX, Iluvatar | Multi-hardware acceleration |
| **mlx-vlm-server** | Apple Silicon (M1/M2/M3/M4) | Native Apple Silicon optimization |
| **llama-cpp-server** | NVIDIA, CPU | Quantized edge deployment |

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:46-59](), [paddleocr/_pipelines/paddleocr_vl.py:27-34]()

### Backend Configuration (Python API)

When initializing the `PaddleOCRVL` pipeline, users specify the VLM backend and server details to decouple the client from the VLM workload:

```python
from paddleocr import PaddleOCRVL

# Example: Offloading VLM to an MLX-VLM server on Apple Silicon
pipeline = PaddleOCRVL(
    pipeline_version="v1.6",
    vl_rec_backend="mlx-vlm-server", 
    vl_rec_server_url="http://localhost:8111/",
    vl_rec_api_model_name="PaddlePaddle/PaddleOCR-VL-1.6",
)
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:117-122](), [paddleocr/_pipelines/paddleocr_vl.py:38-53]()

### Hardware Specific Setup
- **NVIDIA Blackwell**: Requires `paddlepaddle-gpu==3.2.1` and CUDA 12.9+ [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:97-102]().
- **Iluvatar GPU**: Requires `paddle-iluvatar-gpu==3.2.0` and typically uses the `fastdeploy` backend for VLM [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md:93-134]().
- **Huawei Ascend NPU**: Requires `paddle-custom-npu==3.2.0` and uses `vllm` for VLM acceleration [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:90-129]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:97-102](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md:93-134](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:90-129]()

---

# Page: PaddleOCR-VL Inference Backends and Acceleration

# PaddleOCR-VL Inference Backends and Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL.md](docs/version3.x/pipeline_usage/PaddleOCR-VL.md)

</details>



This page covers the available inference modes, hardware requirements, and acceleration backend options for PaddleOCR-VL. It focuses on the runtime execution layer: how to choose an inference method, what hardware it requires, and how to configure it for production use.

For the overall architecture of the PaddleOCR-VL pipeline — including its models, configuration parameters, and pipeline versions — see [2.2.1](). For service deployment (Docker Compose, API endpoints, and client invocation), see [2.2.3]().

---

## Inference Method Overview

PaddleOCR-VL decomposes inference into two independent stages:

1.  **Layout analysis stage** — The model (e.g., `PP-DocLayoutV2` or `PP-DocLayoutV3`) takes the entire image as input, detects elements (tables, formulas, etc.), determines reading order, and crops sub-images [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:16-20]().
2.  **VLM-based recognition stage** — Each sub-image is fed into the VLM (e.g., `PaddleOCR-VL-0.9B`) to produce Markdown text, which is then merged [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:20-20]().

The naming convention for inference methods follows the format `<layout detection backend> + <VLM backend>`. The baseline mode where both components use PaddlePaddle natively is referred to simply as **PaddlePaddle** [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:67-69]().

**Inference Method × Hardware Support Matrix**

| Inference Method | NVIDIA GPU | Kunlunxin XPU | Hygon DCU | MetaX GPU | Iluvatar GPU | Huawei Ascend NPU | x64 CPU | Apple Silicon | AMD GPU | Intel Arc |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| PaddlePaddle | ✅ | ✅ | ✅ | ✅ | ✅ | 🚧 | ✅ | ✅ | ✅ | 🚧 |
| Transformers | ✅ | 🚧 | 🚧 | 🚧 | 🚧 | 🚧 | ✅ | 🚧 | 🚧 | 🚧 |
| PaddlePaddle + vLLM | ✅ | 🚧 | ✅ | 🚧 | 🚧 | ✅ | ❌ | ❌ | ✅ | ✅ |
| PaddlePaddle + SGLang | ✅ | 🚧 | 🚧 | 🚧 | 🚧 | 🚧 | ❌ | ❌ | 🚧 | 🚧 |
| PaddlePaddle + FastDeploy | ✅ | ✅ | 🚧 | ✅ | ✅ | 🚧 | ❌ | ❌ | 🚧 | 🚧 |
| PaddlePaddle + MLX-VLM | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ |
| PaddlePaddle + llama.cpp | ✅ | 🚧 | 🚧 | 🚧 | 🚧 | 🚧 | ✅ | 🚧 | 🚧 | 🚧 |

✅ = supported, 🚧 = adaptation in progress, ❌ = not currently supported/applicable

> **Note:** Huawei Ascend NPU and Intel Arc GPU do not support the baseline PaddlePaddle inference method for the full pipeline; it is recommended to use the vLLM backend for VLM recognition [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:20-21](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:20-21]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:42-73](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:20-21](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:20-21]()

---

## NVIDIA GPU Compute Capability Requirements

When using NVIDIA GPUs, the minimum Compute Capability (CC) and CUDA version vary by backend.

| Backend | Min. Compute Capability | Min. CUDA Version |
| :--- | :--- | :--- |
| PaddlePaddle | CC ≥ 7.0 | CUDA ≥ 11.8 |
| vLLM | CC ≥ 8.0 | CUDA ≥ 12.6 |
| SGLang | 8.0 ≤ CC < 12.0 | CUDA ≥ 12.6 |
| FastDeploy | 8.0 ≤ CC < 12.0 | CUDA ≥ 12.6 |

-   Common GPUs with CC ≥ 8.0: RTX 30/40/50 series, A10, A100 [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:85-85]().
-   GPUs with CC 7.x (T4, V100) can start vLLM but may encounter timeout or OOM errors — not recommended [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:87-87]().
-   vLLM, SGLang, and FastDeploy do not run natively on Windows; use the provided Docker images [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:73-73]().
-   NVIDIA Blackwell-architecture GPUs (RTX 50 series) require CUDA 12.9 or higher and a separate image tag (`latest-nvidia-gpu-sm120`) [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:22-69]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:78-88](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:12-22]()

---

## Inference Architecture and Code Entity Mapping

The two-tier separation between the pipeline and the VLM inference service is a core design point. When a production acceleration framework is used, the VLM component runs as a standalone network service (`paddleocr genai_server`) that the pipeline (`PaddleOCRVL`) queries over HTTP.

Diagram: Two-tier Inference Architecture and Code Entities
```mermaid
graph TD
    Client["ClientCLI or Python API"] --> Pipeline["PaddleOCRVL Pipeline"]
    subgraph Local_Execution_Environment
    Pipeline --> LayoutStage["PP-DocLayoutV2/V3 Layout Analysis"]
    end
    Pipeline --> BackendRouter{"vl_rec_backend Selector"}
    subgraph Native_Local_Inference
    BackendRouter --> PaddlePredictor["PaddlePaddlePredictor paddle_static/paddle_dynamic"]
    end
    subgraph VLM_Inference_Service
    BackendRouter --> VLLMServer["vllm_server paddleocr genai_server --backend vllm"]
    BackendRouter --> SGLangServer["sglang_server paddleocr genai_server --backend sglang"]
    BackendRouter --> FastDeployServer["fastdeploy_server paddleocr genai_server --backend fastdeploy"]
    BackendRouter --> MLXServer["mlx_vlm_server mlx_vlm.server"]
    BackendRouter --> LlamaServer["llama_cpp_server"]
    end
    Pipeline --> Output["Output: Merged Markdown/JSON Result"]
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:16-22](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:90-94]()

---

## Default Mode: PaddlePaddle Inference

The `PaddleOCRVL` class from `paddleocr` uses PaddlePaddle inference for both layout detection and VLM by default. This mode is the simplest to set up but is not optimized for high-throughput production.

**CLI usage:**

```shell
paddleocr doc_parser --input ./input.png                        # NVIDIA GPU (default)
paddleocr doc_parser --input ./input.png --device xpu           # Kunlunxin XPU
paddleocr doc_parser --input ./input.png --device metax_gpu     # MetaX GPU
paddleocr doc_parser --input ./input.png --device iluvatar_gpu  # Iluvatar GPU
```

**Python API:**

```python
from paddleocr import PaddleOCRVL

pipeline = PaddleOCRVL()                        # NVIDIA GPU
# pipeline = PaddleOCRVL(device="xpu")          # Kunlunxin XPU
# pipeline = PaddleOCRVL(device="metax_gpu")    # MetaX GPU
# pipeline = PaddleOCRVL(device="iluvatar_gpu") # Iluvatar GPU

output = pipeline.predict("./input.png")
```

The `device` parameter accepts hardware identifiers such as `gpu`, `cpu`, `npu`, `xpu`, `dcu`, `metax_gpu`, and `iluvatar_gpu` [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md:101-101](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md:97-97]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md:101-101](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md:97-97]()

---

## Inference Acceleration Frameworks

For production use, it is strongly recommended to run the VLM as a dedicated inference service using one of the supported acceleration frameworks. The `paddleocr genai_server` CLI command starts this service.

### Starting the VLM Inference Service

The `genai_server` subcommand parameters are:

| Parameter | Description |
| :--- | :--- |
| `--model_name` | Model identifier (e.g., `PaddleOCR-VL-1.6-0.9B`) |
| `--model_dir` | Local directory for model weights |
| `--host` | Server bind address |
| `--port` | Server listen port |
| `--backend` | Backend name: `vllm`, `sglang`, or `fastdeploy` |
| `--backend_config` | Path to a YAML file with backend-specific parameters |

Install the relevant backend dependencies using `paddleocr install_genai_server_deps`:

```shell
paddleocr install_genai_server_deps vllm      # installs vLLM
paddleocr install_genai_server_deps sglang    # installs SGLang
```

> **Important:** Because vLLM and SGLang may have dependency conflicts with the `transformers` library used by the local engine, it is recommended to install them in a separate virtual environment [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md:199-199]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md:204-215]()

### Connecting the Pipeline to an Acceleration Service

Once the VLM inference service is running, tell the `PaddleOCRVL` pipeline to use it via `vl_rec_backend` and `vl_rec_server_url`.

**CLI:**

```shell
paddleocr doc_parser \
  --input input.png \
  --vl_rec_backend vllm \
  --vl_rec_server_url http://localhost:8118/
```

**Python API:**

```python
from paddleocr import PaddleOCRVL

pipeline = PaddleOCRVL(
    vl_rec_backend="vllm",
    vl_rec_server_url="http://localhost:8118/",
)
```

For MLX-VLM on Apple Silicon, also specify the model identifier:

```python
pipeline = PaddleOCRVL(
    vl_rec_backend="mlx-vlm-server", 
    vl_rec_server_url="http://localhost:8111/",
    vl_rec_api_model_name="PaddlePaddle/PaddleOCR-VL-1.6",
)
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:100-121]()

---

## Backend-Specific Acceleration Details

### vLLM (NVIDIA GPU, Hygon DCU, Huawei Ascend NPU, Intel Arc GPU)

vLLM is the recommended backend for production on NVIDIA GPUs, Huawei Ascend NPUs, and Intel Arc GPUs. It requires FlashAttention; if CUDA compilation tools are unavailable, prebuilt wheels (version 2.8.3) are available [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md:179-179]().

Start via Docker image (NVIDIA Blackwell architecture):

```shell
docker run -it --gpus all --network host \
    ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddleocr-genai-vllm-server:latest-nvidia-gpu-sm120 \
    paddleocr genai_server --model_name PaddleOCR-VL-1.6-0.9B --host 0.0.0.0 --port 8118 --backend vllm
```

### SGLang (NVIDIA GPU)

SGLang is supported on NVIDIA GPUs with CC in range [8.0, 12.0) [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:83-83]().

```shell
paddleocr genai_server --model_name PaddleOCR-VL-1.6-0.9B --backend sglang --port 8118
```

### FastDeploy (NVIDIA GPU, MetaX GPU, Iluvatar GPU, Kunlunxin XPU)

FastDeploy is the recommended backend for non-NVIDIA accelerators that support it, such as MetaX and Iluvatar.

Start via Docker image (Iluvatar GPU example):

```shell
docker run -it --privileged --network host \
  ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddleocr-genai-fastdeploy-server:latest-iluvatar-gpu \
  paddleocr genai_server --model_name PaddleOCR-VL-1.6-0.9B --host 0.0.0.0 --port 8118 --backend fastdeploy
```

### MLX-VLM (Apple Silicon only)

MLX-VLM uses Apple's MLX framework and runs on the unified memory of Apple Silicon (M1/M2/M3/M4) [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:12-17]().

```shell
python -m pip install "mlx-vlm>=0.3.11"
mlx_vlm.server --port 8111
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:84-94](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md:120-135](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:134-143]()

---

## Decision Guide and Code Entity Routing

Diagram: Hardware Decision Guide and Code Routing
```mermaid
flowchart TD
    Start["User Hardware Input"] --> CheckNVIDIA{"NVIDIA GPU?"}
    CheckNVIDIA -- "Yes" --> CheckCC{"Compute Capability >= 8.0?"}
    CheckCC -- "No (T4/V100)" --> NativePaddle["PaddleOCRVL Native PaddlePaddle Mode"]
    CheckCC -- "Yes" --> CheckBlackwell{"Blackwell RTX 50?"}
    CheckBlackwell -- "Yes" --> VLLMBlackwell["vllm_server latest-nvidia-gpu-sm120"]
    CheckBlackwell -- "No" --> VLLMStandard["vllm_server or sglang_server"]
    CheckNVIDIA -- "No" --> CheckArch{"Architecture?"}
    CheckArch -- "Apple_Silicon" --> MLXBackend["PaddleOCRVL with mlx_vlm_server"]
    CheckArch -- "x64_CPU" --> CPUMode["PaddleOCRVL or llama.cpp_server"]
    CheckArch -- "Kunlunxin_XPU" --> XPUBackend["PaddlePaddle or fastdeploy_server"]
    CheckArch -- "MetaX / Iluvatar_GPU" --> FastDeployBackend["fastdeploy_server backend=fastdeploy"]
    CheckArch -- "Hygon_DCU" --> DCUBackend["PaddlePaddle or vllm_server"]
    CheckArch -- "Huawei_Ascend_NPU / Intel_Arc" --> NPUBackend["vllm_server backend=vllm"]
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:46-60](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:20-21](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:20-21]()

---

# Page: PaddleOCR-VL Service Deployment

# PaddleOCR-VL Service Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/paddleocr_vl_docker/build_pipeline.sh](deploy/paddleocr_vl_docker/build_pipeline.sh)
- [deploy/paddleocr_vl_docker/build_vlm.sh](deploy/paddleocr_vl_docker/build_vlm.sh)
- [deploy/paddleocr_vl_docker/hps/.env.example](deploy/paddleocr_vl_docker/hps/.env.example)
- [deploy/paddleocr_vl_docker/hps/README.md](deploy/paddleocr_vl_docker/hps/README.md)
- [deploy/paddleocr_vl_docker/hps/README_en.md](deploy/paddleocr_vl_docker/hps/README_en.md)
- [deploy/paddleocr_vl_docker/hps/compose.yaml](deploy/paddleocr_vl_docker/hps/compose.yaml)
- [deploy/paddleocr_vl_docker/hps/gateway.Dockerfile](deploy/paddleocr_vl_docker/hps/gateway.Dockerfile)
- [deploy/paddleocr_vl_docker/hps/gateway/app.py](deploy/paddleocr_vl_docker/hps/gateway/app.py)
- [deploy/paddleocr_vl_docker/hps/gateway/requirements.txt](deploy/paddleocr_vl_docker/hps/gateway/requirements.txt)
- [deploy/paddleocr_vl_docker/hps/pipeline.Dockerfile](deploy/paddleocr_vl_docker/hps/pipeline.Dockerfile)
- [deploy/paddleocr_vl_docker/hps/prepare.sh](deploy/paddleocr_vl_docker/hps/prepare.sh)
- [deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml](deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml)
- [deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml](deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml)
- [docs/version3.x/paddleocr_and_paddlex.en.md](docs/version3.x/paddleocr_and_paddlex.en.md)
- [docs/version3.x/paddleocr_and_paddlex.md](docs/version3.x/paddleocr_and_paddlex.md)
- [paddleocr/_common_args.py](paddleocr/_common_args.py)
- [paddleocr/_constants.py](paddleocr/_constants.py)
- [paddleocr/_models/base.py](paddleocr/_models/base.py)
- [paddleocr/_pipelines/base.py](paddleocr/_pipelines/base.py)
- [paddleocr/_pipelines/doc_preprocessor.py](paddleocr/_pipelines/doc_preprocessor.py)
- [paddleocr/_utils/cli.py](paddleocr/_utils/cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page documents the production-grade deployment of PaddleOCR-VL as a network-accessible API service. It covers the two-tier service architecture, hardware-accelerated Docker Compose deployments, and the high-performance Triton-based serving solution (HPS) designed for high-concurrency request processing.

---

## Service Architecture

PaddleOCR-VL service deployment employs a decoupled multi-tier architecture to separate layout detection and document post-processing from the resource-intensive Vision-Language Model (VLM) inference stage.

### Standard Two-Tier Architecture
In the standard deployment pattern, the gateway container handles HTTP requests and orchestrates tasks between layout processing and VLM execution.

**Architecture: Standard Pipeline Service**
```mermaid
flowchart TD
  Client["Client (HTTP)"]
  subgraph Pipeline_Service_Container["Pipeline Container (paddleocr-vl-api)"]
    API["FastAPI HTTP Server\n(gateway/app.py)"]
    PipelineCode["PaddleOCRVL Pipeline\n(paddleocr/_pipelines/paddleocr_vl.py)"]
    LayoutDet["Layout Detection Module\n(PP-DocLayoutV3)"]
    API --> PipelineCode
    PipelineCode --> LayoutDet
  end
  subgraph VLM_Server_Container["VLM Service Container (paddleocr-vlm-server)"]
    VLMServer["vllm-server / fastdeploy-server\n(deploy/paddleocr_vl_docker/hps/gateway.Dockerfile)"]
    Backend["Backend: vLLM / FastDeploy"]
    VLMServer --> Backend
  end
  Client -- "POST /paddleocr-vl" --> API
  PipelineCode -- "REST API (server_url)" --> VLMServer
```
Sources: `[deploy/paddleocr_vl_docker/hps/README_en.md:9-19]()`, `[deploy/paddleocr_vl_docker/hps/gateway/app.py:131-136]()`, `[deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml:24-65]()`

### High-Performance Serving (HPS) Architecture
For enterprise workloads, the High-Performance Serving (HPS) architecture integrates NVIDIA Triton Inference Server to manage concurrent layout parsing and page restructuring, coupled with a vLLM continuous batching backend.

**Architecture: High-Performance Serving (HPS)**
```mermaid
flowchart TD
  Client["Client (HTTP)"]
  subgraph Gateway_Container["Gateway Container (paddleocr-vl-api)"]
    FastAPI["FastAPI Gateway\n(deploy/paddleocr_vl_docker/hps/gateway/app.py)"]
    ConcControl["Concurrency Manager\n(asyncio.Semaphore)"]
  end
  subgraph Triton_Container["Triton Container (paddleocr-vl-pipeline)"]
    Layout["layout-parsing model\n(PP-DocLayoutV3)"]
    Restruct["restructure-pages model\n(CPU Post-processing)"]
  end
  subgraph VLM_Container["VLM Container (paddleocr-vlm-server)"]
    vLLM["vLLM Engine\n(PaddleOCR-VL-1.6-0.9B)"]
  end

  Client --> FastAPI
  FastAPI -- "gRPC (triton_grpc_aio)" --> Layout
  Layout -- "HTTP (vllm-server)" --> vLLM
  vLLM -- "Result" --> Restruct
  Restruct -- "Final JSON" --> FastAPI
```
Sources: `[deploy/paddleocr_vl_docker/hps/README_en.md:9-19]()`, `[deploy/paddleocr_vl_docker/hps/gateway/app.py:108-119]()`, `[deploy/paddleocr_vl_docker/hps/gateway/app.py:54-55]()`

---

## Deployment Method 1: Docker Compose (Standard)

Docker Compose provides containerized orchestration for the API gateway, Triton server, and VLM backend.

### Hardware-Specific Support
PaddleOCR-VL provides tailored build scripts and configurations supporting multiple hardware targets:

| Hardware Accelerator | Device Type Argument | Supported Backends |
|---|---|---|
| **NVIDIA GPU** | `nvidia-gpu` | vLLM, FastDeploy `[deploy/paddleocr_vl_docker/build_vlm.sh:57-57]()` |
| **Hygon DCU** | `hygon-dcu` | FastDeploy `[deploy/paddleocr_vl_docker/build_vlm.sh:57-57]()` |
| **Kunlunxin XPU** | `kunlunxin-xpu` | FastDeploy `[deploy/paddleocr_vl_docker/build_vlm.sh:57-57]()` |
| **Huawei Ascend NPU** | `huawei-npu` | FastDeploy `[deploy/paddleocr_vl_docker/build_vlm.sh:57-57]()` |

### Startup Procedure
1. Prepare the serving environment by executing `prepare.sh`, which downloads the high-stability serving SDK and configures the Triton pipeline configuration `[deploy/paddleocr_vl_docker/hps/prepare.sh:1-68]()`.
2. Configure environment overrides in `.env` (such as `HPS_PIPELINE_NAME` and `HPS_DEVICE_ID`) `[deploy/paddleocr_vl_docker/hps/.env.example:10-58]()`.
3. Launch services using Docker Compose:
```bash
cd deploy/paddleocr_vl_docker/hps
docker compose up
```

Sources: `[deploy/paddleocr_vl_docker/hps/compose.yaml:1-77]()`, `[deploy/paddleocr_vl_docker/hps/README_en.md:57-67]()`, `[deploy/paddleocr_vl_docker/build_vlm.sh:57-192]()`, `[deploy/paddleocr_vl_docker/hps/prepare.sh:1-68]()`

---

## Deployment Method 2: High-Performance Service (HPS)

The HPS infrastructure is implemented in `deploy/paddleocr_vl_docker/hps/gateway/app.py` and managed via `compose.yaml`.

### Implementation Details & Concurrency Control
The FastAPI gateway manages asynchronous client requests using independent concurrency semaphores defined in `_lifespan()`:
- **Inference Semaphore**: Governs parallel execution of GPU-bound models like `layout-parsing` (`PP-DocLayoutV3`), controlled by `HPS_MAX_CONCURRENT_INFERENCE_REQUESTS` (default: `16`) `[deploy/paddleocr_vl_docker/hps/gateway/app.py:35-37]()`.
- **Non-Inference Semaphore**: Governs CPU-bound post-processing tasks like `restructure-pages`, controlled by `HPS_MAX_CONCURRENT_NON_INFERENCE_REQUESTS` (default: `64`) `[deploy/paddleocr_vl_docker/hps/gateway/app.py:38-40]()`.
- **Triton Client**: Uses `triton_grpc_aio.InferenceServerClient` configured with custom keep-alive options and inference timeouts `[deploy/paddleocr_vl_docker/hps/gateway/app.py:108-113]()`.

### Configuration Parameters

| Environment Variable | Default | Purpose |
|---|---|---|
| `HPS_MAX_CONCURRENT_INFERENCE_REQUESTS` | `16` | Maximum concurrent layout parsing requests on GPU `[deploy/paddleocr_vl_docker/hps/gateway/app.py:35-37]()`. |
| `HPS_MAX_CONCURRENT_NON_INFERENCE_REQUESTS` | `64` | Maximum concurrent page restructuring tasks on CPU `[deploy/paddleocr_vl_docker/hps/gateway/app.py:38-40]()`. |
| `HPS_INFERENCE_TIMEOUT` | `600` | Request timeout duration in seconds `[deploy/paddleocr_vl_docker/hps/gateway/app.py:41-41]()`. |
| `HPS_UVICORN_WORKERS` | `4` | Number of worker processes spawned by Uvicorn `[deploy/paddleocr_vl_docker/hps/gateway/app.py:27-27]()`. |

Sources: `[deploy/paddleocr_vl_docker/hps/README_en.md:15-19]()`, `[deploy/paddleocr_vl_docker/hps/gateway/app.py:89-123]()`, `[deploy/paddleocr_vl_docker/hps/compose.yaml:1-28]()`

---

## Configuration and Pipeline Orchestration

Pipeline execution behavior is defined in YAML configuration files such as `pipeline_config_vllm.yaml` and `pipeline_config_fastdeploy.yaml`.

### Data Flow and Code Mapping
The data flow bridges the gateway concurrency primitives to the underlying Triton models and VLM backend servers.

**Data Flow: Gateway Concurrency to Triton and vLLM**
```mermaid
flowchart LR
  subgraph GatewayApp["gateway/app.py"]
    SemInf["inference_semaphore (asyncio.Semaphore)"]
    SemNonInf["non_inference_semaphore (asyncio.Semaphore)"]
    TritonClient["triton_client (triton_grpc_aio.InferenceServerClient)"]
  end
  subgraph PipelineConfig["pipeline_config_vllm.yaml"]
    LayoutMod["LayoutDetection\n(PP-DocLayoutV3)"]
    VLMod["VLRecognition\n(vllm-server backend)"]
  end
  subgraph ServingBackends["Backend Containers"]
    TritonSrv["Triton Server (layout-parsing)"]
    vLLMSrv["vLLM Server (vl_recognition)"]
  end

  TritonClient -- "gRPC infer()" --> TritonSrv
  TritonSrv -- "HTTP REST" --> vLLMSrv
  LayoutMod -.-> TritonSrv
  VLMod -.-> vLLMSrv
  SemInf -.-> TritonClient
```
Sources: `[deploy/paddleocr_vl_docker/hps/gateway/app.py:108-119]()`, `[deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml:24-65]()`, `[deploy/paddleocr_vl_docker/hps/prepare.sh:51-55]()`

---

## Health Checks

The HPS Gateway exposes endpoints in `gateway/app.py` to monitor service liveness and backend readiness.

| Endpoint | Method | Implementation Details |
|---|---|---|
| `/health` | `GET` | Executes `health()` returning a standardized AIStudio response confirming the gateway process is running `[deploy/paddleocr_vl_docker/hps/gateway/app.py:139-142]()`. |
| `/health/ready` | `GET` | Executes `ready(request)` which calls `client.is_server_ready()` for Triton, verifies model readiness for `TRITON_MODELS` (`layout-parsing`, `restructure-pages`), and queries the VLM server health endpoint via `_check_vlm_ready()` `[deploy/paddleocr_vl_docker/hps/gateway/app.py:159-202]()`. |

Sources: `[deploy/paddleocr_vl_docker/hps/gateway/app.py:139-210]()`, `[deploy/paddleocr_vl_docker/hps/README_en.md:133-141]()`

---

# Page: PP-StructureV3 Document Parsing

# PP-StructureV3 Document Parsing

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
- [paddleocr/_pipelines/_patch_layout_parsing.py](paddleocr/_pipelines/_patch_layout_parsing.py)
- [paddleocr/_pipelines/formula_recognition.py](paddleocr/_pipelines/formula_recognition.py)
- [paddleocr/_pipelines/pp_chatocrv4_doc.py](paddleocr/_pipelines/pp_chatocrv4_doc.py)
- [paddleocr/_pipelines/pp_doctranslation.py](paddleocr/_pipelines/pp_doctranslation.py)
- [paddleocr/_pipelines/pp_structurev3.py](paddleocr/_pipelines/pp_structurev3.py)
- [paddleocr/_pipelines/seal_recognition.py](paddleocr/_pipelines/seal_recognition.py)
- [paddleocr/_pipelines/table_recognition_v2.py](paddleocr/_pipelines/table_recognition_v2.py)

</details>



## Purpose and Scope

PP-StructureV3 is a production-ready document parsing pipeline designed to convert complex PDF documents and document images into structured, machine-readable formats while preserving the original layout and hierarchical structure. This pipeline implements a **layout-first strategy**, where document regions are first detected and classified, then processed by specialized recognition modules optimized for each content type (text, tables, formulas, seals, charts).

This page documents the architecture, component modules, data flow, and implementation details of the `PPStructureV3` pipeline class defined in `paddleocr/_pipelines/pp_structurev3.py`. It improves upon previous versions by enhancing layout region detection, table recognition, and formula recognition, while adding multi-column reading order recovery and chart understanding.

Sources: [paddleocr/_pipelines/pp_structurev3.py:31-146](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:1-20]()

## Architecture Overview

PP-StructureV3 follows a modular pipeline architecture that orchestrates multiple specialized sub-pipelines and modules via the `PaddleXPipelineWrapper` base class. The system is designed to handle complex layouts by first identifying the document's structure and then applying specialized models to each region.

### High-Level Pipeline Architecture

The diagram below illustrates the flow from document input through layout analysis to specialized recognition and final structured output, linking functional steps to code entities.

**PP-StructureV3 Pipeline Flow**
```mermaid
graph TB
    subgraph "PPStructureV3_Pipeline"
        Input["Document_Input<br/>(Image/Numpy)"]
        
        subgraph "Optional_Preprocessing"
            DocOri["Document_Orientation_Classification<br/>PP-LCNet_x1_0_doc_ori"]
            Unwarp["Text_Image_Unwarping<br/>UVDoc"]
        end
        
        subgraph "Layout_Analysis_Stage"
            LayoutDet["Layout_Detection<br/>PP-DocLayout_plus-L<br/>20_region_categories"]
        end
        
        subgraph "Region-Specific_Recognition"
            TextPipeline["General_OCR_Subline<br/>Text_Detection_+_Recognition"]
            TablePipeline["Table_Recognition_Subline<br/>PP-TableMagic"]
            FormulaPipeline["Formula_Recognition_Subline<br/>LaTeX_Output"]
            SealPipeline["Seal_Recognition_Subline<br/>Detection_+_Recognition"]
            ChartModule["Chart_Parsing_Module<br/>Chart_to_Table"]
        end
        
        subgraph "Post-Processing_&_Recovery"
            ReadingOrder["Reading_Order_Recovery<br/>multi-column_support"]
            MDExport["Markdown_Export"]
        end
    end
    
    Input --> DocOri
    DocOri --> Unwarp
    Unwarp --> LayoutDet
    
    LayoutDet --> TextPipeline
    LayoutDet --> TablePipeline
    LayoutDet --> FormulaPipeline
    LayoutDet --> SealPipeline
    LayoutDet --> ChartModule
    
    TextPipeline --> ReadingOrder
    TablePipeline --> ReadingOrder
    FormulaPipeline --> ReadingOrder
    SealPipeline --> ReadingOrder
    ChartModule --> ReadingOrder
    
    ReadingOrder --> MDExport
```
Sources: [paddleocr/_pipelines/pp_structurev3.py:31-146](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:7-20]()

### Code Entity Mapping

The following diagram bridges functional modules to specific internal pipeline implementations within the `paddleocr` package and its integration with PaddleX (`PaddleXPipelineWrapper`).

**Pipeline Entity Mapping**
```mermaid
classDiagram
    class PPStructureV3 {
        <<PaddleXPipelineWrapper>>
        +__init__(...)
        +predict_iter(input, ...)
        +_paddlex_pipeline_name: "PP-StructureV3"
    }
    class PaddleXPipelineWrapper {
        <<abstract>>
        +_common_args
        +_merged_paddlex_config
        +export_paddlex_config_to_yaml(yaml_path)
        +close()
    }
    class TableRecognitionV2 {
        <<PaddleXPipelineWrapper>>
    }
    class FormulaRecognition {
        <<PaddleXPipelineWrapper>>
    }
    class SealRecognition {
        <<PaddleXPipelineWrapper>>
    }
    
    PPStructureV3 --|> PaddleXPipelineWrapper : "inherits"
    PPStructureV3 ..> TableRecognitionV2 : "invokes_via_paddlex"
    PPStructureV3 ..> FormulaRecognition : "invokes_via_paddlex"
    PPStructureV3 ..> SealRecognition : "invokes_via_paddlex"
    PPStructureV3 ..> paddleocr._pipelines._patch_layout_parsing : "applies_patches"
```
Sources: [paddleocr/_pipelines/pp_structurev3.py:31-147](), [paddleocr/_pipelines/base.py:54-111](), [paddleocr/_pipelines/_patch_layout_parsing.py:22-26]()

## Component Modules

The `PPStructureV3` constructor accepts numerous initialization parameters to configure sub-models for layout detection, table recognition, general OCR, and formatting options [paddleocr/_pipelines/pp_structurev3.py:31-102]().

### Module Composition Table

| Module | Type | Purpose | Key Models / Parameters |
|--------|------|---------|-------------------------|
| **Layout Detection** | Module | Detect and classify regions (20+ categories) | `layout_detection_model_name`, `layout_threshold`, `PP-DocLayout_plus-L` [paddleocr/_pipelines/pp_structurev3.py:34-39](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:97-104]() |
| **General OCR** | Sub-Pipeline | Extract text from non-table regions | `text_detection_model_name`, `text_recognition_model_name` [paddleocr/_pipelines/pp_structurev3.py:49-62]() |
| **Document Preprocessing** | Sub-Pipeline | Correct orientation and distortion | `use_doc_orientation_classify`, `use_doc_unwarping`, `UVDoc` [paddleocr/_pipelines/pp_structurev3.py:89-90](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:68-76]() |
| **Table Recognition** | Sub-Pipeline | Parse table structure to HTML/Excel | `use_table_recognition`, `SLANet`, `SLANet_plus` [paddleocr/_pipelines/pp_structurev3.py:63-74](), [docs/version3.x/pipeline_usage/table_recognition_v2.md:45-62]() |
| **Seal Recognition** | Sub-Pipeline | Detect and recognize curved seal text | `use_seal_recognition`, `seal_text_detection_model_name` [paddleocr/_pipelines/pp_structurev3.py:75-85]() |
| **Formula Recognition** | Sub-Pipeline | Convert formulas to LaTeX | `use_formula_recognition`, `formula_recognition_model_name` [paddleocr/_pipelines/pp_structurev3.py:86-88]() |
| **Chart Parsing** | Module | Convert charts to structured tables | `use_chart_recognition`, `chart_recognition_model_name` [paddleocr/_pipelines/pp_structurev3.py:40-42]() |

Sources: [paddleocr/_pipelines/pp_structurev3.py:31-102](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:11-20]()

### Layout Detection and OCR Model Resolution

The `PPStructureV3.__init__` method validates OCR versions against `_SUPPORTED_OCR_VERSIONS = ["PP-OCRv3", "PP-OCRv4", "PP-OCRv5"]` [paddleocr/_pipelines/pp_structurev3.py:28, 103-106](). If text detection and recognition model names are not explicitly provided, it resolves them using `self._get_ocr_model_names(lang, ocr_version)` [paddleocr/_pipelines/pp_structurev3.py:108-128](). It also applies layout parsing patches via `_apply_layout_parsing_patches()` [paddleocr/_pipelines/pp_structurev3.py:24-26]().

Sources: [paddleocr/_pipelines/pp_structurev3.py:24-143]()

## Implementation and Data Flow

The pipeline executes layout analysis and specialized sub-pipelines through the underlying PaddleX inference engine wrapped by `PPStructureV3` [paddleocr/_pipelines/pp_structurev3.py:31-147](), [paddleocr/_pipelines/base.py:54-111]().

### Execution Logic and Data Flow

The `predict_iter` method manages iterator-based batch prediction across document pages or images [paddleocr/_pipelines/pp_structurev3.py:148-188]().

**Execution Flow Sequence**
```mermaid
sequenceDiagram
    participant User
    participant PSV3 as "PPStructureV3"
    participant Base as "PaddleXPipelineWrapper"
    participant Patch as "_patch_layout_parsing"

    User->>PSV3: predict_iter(input, **kwargs)
    PSV3->>Base: self.paddlex_pipeline.predict(input, **kwargs)
    Note over Base: 1. Layout Detection<br/>2. Region Extraction<br/>3. OCR / Table / Formula / Seal
    Base->>Patch: recover_reading_order(results)
    Note over Patch: Multi-column Analysis & Sorting
    Patch-->>Base: ordered_results
    Base-->>PSV3: Yield Result Iterators
    PSV3-->>User: Structured Document Results
```
Sources: [paddleocr/_pipelines/pp_structurev3.py:148-188](), [paddleocr/_pipelines/base.py:67-81](), [paddleocr/_pipelines/_patch_layout_parsing.py:1-50]()

### Configuration Management

Configuration files can be exported or loaded dynamically via `export_paddlex_config_to_yaml` or by passing `paddlex_config` to the constructor, leveraging `PaddleXPipelineWrapper` [paddleocr/_pipelines/base.py:54-111]().

Sources: [paddleocr/_pipelines/base.py:54-111](), [docs/version3.x/paddleocr_and_paddlex.en.md:58-102]()

---

# Page: PP-ChatOCRv4 Intelligent Document Understanding

# PP-ChatOCRv4 Intelligent Document Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/pipeline_usage/doc_understanding.en.md](docs/version3.x/pipeline_usage/doc_understanding.en.md)
- [docs/version3.x/pipeline_usage/doc_understanding.md](docs/version3.x/pipeline_usage/doc_understanding.md)
- [paddleocr/_pipelines/_patch_layout_parsing.py](paddleocr/_pipelines/_patch_layout_parsing.py)
- [paddleocr/_pipelines/formula_recognition.py](paddleocr/_pipelines/formula_recognition.py)
- [paddleocr/_pipelines/pp_chatocrv4_doc.py](paddleocr/_pipelines/pp_chatocrv4_doc.py)
- [paddleocr/_pipelines/pp_doctranslation.py](paddleocr/_pipelines/pp_doctranslation.py)
- [paddleocr/_pipelines/pp_structurev3.py](paddleocr/_pipelines/pp_structurev3.py)
- [paddleocr/_pipelines/seal_recognition.py](paddleocr/_pipelines/seal_recognition.py)
- [paddleocr/_pipelines/table_recognition_v2.py](paddleocr/_pipelines/table_recognition_v2.py)

</details>



## Purpose and Scope

PP-ChatOCRv4 is a hybrid document understanding pipeline that combines traditional OCR-based structured extraction with Large Language Model (LLM) and Multimodal Large Language Model (MLLM) reasoning capabilities. It addresses complex document information extraction challenges—including layout analysis, rare characters, multi-page PDFs, tables, and seal text recognition—by first using `PP-StructureV3` for precise structural analysis and then integrating `ERNIE` models for knowledge fusion, vector retrieval, and intelligent chat interfaces. 

This page documents the internal architecture, data flows, core Python classes (`PPChatOCRv4Doc`), vector retrieval mechanisms, and chat integrations of the PP-ChatOCRv4 system.

Sources: [paddleocr/_pipelines/pp_chatocrv4_doc.py:23-50]()

## Architectural Overview

PP-ChatOCRv4 implements a three-stage hybrid architecture that distinguishes it from pure OCR pipelines and pure vision-language models. It is exposed via the wrapper class `PPChatOCRv4Doc` which maps to the underlying PaddleX pipeline `PP-ChatOCRv4-doc`.

- **Stage 1: Structured Extraction via PP-StructureV3**: Processes raw images or multi-page PDFs into structured data elements (text blocks, tables, formulas, seals) using fine-grained layout detection and recognition sub-modules.
- **Stage 2: Vector Retrieval and Context Enhancement**: Embeds structured document elements and provides vector indexing (`save_vector`, `load_vector`) to retrieve relevant context for Retrieval-Augmented Generation (RAG).
- **Stage 3: LLM/MLLM Integration**: Combines structured OCR outputs with chat-bot configurations (`chat_bot_config`, `mllm_chat_bot_config`) powered by the ERNIE ecosystem to perform natural language reasoning and QA.

### System Architecture Diagram

```mermaid
graph TB
    Input["Document_Image_or_PDF"]
    
    subgraph Natural_Language_Space
        direction TB
        NL_Extract["Structured_Extraction"]
        NL_Retriever["Vector_Retrieval_RAG"]
        NL_LLM["ERNIE_Chat_Interface"]
    end
    
    subgraph Code_Entity_Space
        direction TB
        Wrapper["PPChatOCRv4Doc"]
        VisualPredict["visual_predict"]
        VectorMgr["save_vector_load_vector"]
        ChatConfig["chat_bot_config"]
        
        Wrapper --> VisualPredict
        Wrapper --> VectorMgr
        Wrapper --> ChatConfig
    end
    
    Input --> Wrapper
    VisualPredict --> NL_Extract
    VectorMgr --> NL_Retriever
    ChatConfig --> NL_LLM
```

Sources: [paddleocr/_pipelines/pp_chatocrv4_doc.py:23-100]()

## Pipeline Component Modules

The pipeline instantiates multiple sub-modules to handle document preprocessing, layout detection, and specialized text/table recognition. The initialization arguments accepted by `PPChatOCRv4Doc.__init__` configure these sub-modules.

| Module Parameter | Default / Options | Code Reference |
|----------------|-------------------|----------------|
| `layout_detection_model_name` | `PP-DocLayout_plus-L` | [paddleocr/_pipelines/pp_chatocrv4_doc.py:26-27]() |
| `use_doc_orientation_classify` | Boolean flag | [paddleocr/_pipelines/pp_chatocrv4_doc.py:47]() |
| `use_doc_unwarping` | Boolean flag (`UVDoc`) | [paddleocr/_pipelines/pp_chatocrv4_doc.py:48]() |
| `text_detection_model_name` | `PP-OCRv6_medium_det` | [paddleocr/_pipelines/pp_chatocrv4_doc.py:32-33]() |
| `text_recognition_model_name` | `PP-OCRv6_medium_rec` | [paddleocr/_pipelines/pp_chatocrv4_doc.py:37-38]() |
| `table_structure_recognition_model_name` | `SLANet_plus` / `SLANeXt` | [paddleocr/_pipelines/pp_chatocrv4_doc.py:40-41]() |
| `retriever_config` | Dict configuration | [paddleocr/_pipelines/pp_chatocrv4_doc.py:68]() |
| `chat_bot_config` / `mllm_chat_bot_config` | Dict configuration | [paddleocr/_pipelines/pp_chatocrv4_doc.py:69-70]() |

### Module Routing and Execution Flow

```mermaid
graph LR
    subgraph Code_Execution_Space
        Init["PPChatOCRv4Doc.__init__"]
        VisPred["visual_predict"]
        PaddleXPipe["paddlex_pipeline.visual_predict"]
        
        Init --> VisPred
        VisPred --> PaddleXPipe
    end
    
    subgraph Pipeline_Stages
        DocPrep["Document_Preprocessing"]
        Layout["Layout_Detection"]
        Recog["OCR_and_Table_Recognition"]
        Retrieval["Vector_Retrieval"]
        Chat["ERNIE_Chat_Bot"]
        
        PaddleXPipe --> DocPrep
        DocPrep --> Layout
        Layout --> Recog
        Recog --> Retrieval
        Retrieval --> Chat
    end
```

Sources: [paddleocr/_pipelines/pp_chatocrv4_doc.py:23-186]()

## Vector Retrieval and Context Enhancement

To support large multi-page documents and grounded question answering, PP-ChatOCRv4 includes dedicated vector storage and retrieval hooks wrapped directly in the `PPChatOCRv4Doc` class:

- `save_vector(vector_info, save_path, retriever_config=None)`: Serializes and saves document vector embeddings to disk [paddleocr/_pipelines/pp_chatocrv4_doc.py:84-89].
- `load_vector(data_path, retriever_config=None)`: Loads pre-computed vector databases for fast similarity search during queries [paddleocr/_pipelines/pp_chatocrv4_doc.py:91-94].
- `save_visual_info_list(visual_info, save_path)` / `load_visual_info_list(data_path)`: Persists intermediate visual layout parsing results [paddleocr/_pipelines/pp_chatocrv4_doc.py:96-102].

Sources: [paddleocr/_pipelines/pp_chatocrv4_doc.py:84-102]()

## LLM and MLLM Integration (ERNIE Integration & Chat Interface)

The interaction layer relies on configurations passed to `chat_bot_config` and `mllm_chat_bot_config`. 

1. **Structured Prompt Construction**: OCR bounding box tokens, markdown tables, and paragraph structures extracted by `visual_predict()` are formatted into context prompts.
2. **ERNIE API / Local LLM Client**: The structured context and user query are sent to the ERNIE language model endpoint.
3. **Multi-Modal Verification**: When `mllm_chat_bot_config` is active, cropped image regions (such as charts or complex seals) are passed alongside text tokens to the vision-language module for visual grounding.

Sources: [paddleocr/_pipelines/pp_chatocrv4_doc.py:69-70]()

---

# Page: PP-DocTranslation Pipeline

# PP-DocTranslation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md](docs/version3.x/pipeline_usage/PP-DocTranslation.en.md)
- [docs/version3.x/pipeline_usage/PP-DocTranslation.md](docs/version3.x/pipeline_usage/PP-DocTranslation.md)
- [paddleocr/_pipelines/_patch_layout_parsing.py](paddleocr/_pipelines/_patch_layout_parsing.py)
- [paddleocr/_pipelines/formula_recognition.py](paddleocr/_pipelines/formula_recognition.py)
- [paddleocr/_pipelines/pp_chatocrv4_doc.py](paddleocr/_pipelines/pp_chatocrv4_doc.py)
- [paddleocr/_pipelines/pp_doctranslation.py](paddleocr/_pipelines/pp_doctranslation.py)
- [paddleocr/_pipelines/pp_structurev3.py](paddleocr/_pipelines/pp_structurev3.py)
- [paddleocr/_pipelines/seal_recognition.py](paddleocr/_pipelines/seal_recognition.py)
- [paddleocr/_pipelines/table_recognition_v2.py](paddleocr/_pipelines/table_recognition_v2.py)

</details>



## Purpose and Scope

PP-DocTranslation is an intelligent document translation solution implemented in `paddleocr/_pipelines/pp_doctranslation.py` [paddleocr/_pipelines/pp_doctranslation.py:24-92]() that extends PP-StructureV3 document parsing capabilities with Large Language Model (LLM) translation. The pipeline performs comprehensive layout analysis to extract text blocks, headings, paragraphs, images, tables, and complex structures, then utilizes LLM services to produce high-quality multilingual translated Markdown output while preserving the original document's structural integrity [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:7-11]().

The pipeline is registered in PaddleX as `"PP-DocTranslation"` and wraps the corresponding PaddleX pipeline implementation [paddleocr/_pipelines/pp_doctranslation.py:100-102](). It supports mutual translation among mainstream languages and excels in handling documents with complex layouts and strong contextual dependencies [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:9]().

Sources: [paddleocr/_pipelines/pp_doctranslation.py:24-102](), [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:7-11]()

## Architecture Overview

PP-DocTranslation executes in two sequential stages: visual parsing via a sub-pipeline architecture (inheriting PP-StructureV3 functions), followed by LLM-based translation. The `PPDocTranslation` class at `paddleocr/_pipelines/pp_doctranslation.py` [paddleocr/_pipelines/pp_doctranslation.py:24-92]() inherits from `PaddleXPipelineWrapper` [paddleocr/_pipelines/base.py:22]() and orchestrates data flow between OCR modules and the translation engine.

Title: PP-DocTranslation Two-Stage Processing Architecture (Code Entity Space)
```mermaid
graph TB
    subgraph "InputSpace"
        DocInput["DocInput"]
    end
    
    subgraph "StageOneVisualParsing"
        Preproc["DocPreprocessor<br/>SubPipelines.DocPreprocessor"]
        LayoutDetection["LayoutDetection<br/>SubModules.LayoutDetection"]
        
        subgraph "RecognitionModules"
            GeneralOCR["GeneralOCR<br/>SubPipelines.GeneralOCR"]
            TableRecV2["TableRecognitionV2<br/>SubPipelines.TableRecognitionV2"]
            FormulaRec["FormulaRecognition<br/>SubModules.FormulaRecognition"]
            SealRec["SealRecognition<br/>SubModules.SealRecognition"]
            ChartRec["ChartRecognition<br/>SubModules.ChartRecognition"]
        end
        
        ReadingOrder["ReadingOrderRecovery<br/>format_block_content"]
        MDGeneration["MarkdownGeneration"]
    end
    
    subgraph "StageTwoTranslationEngine"
        LLMService["LLMService<br/>chat_bot_config"]
        GlossaryMap["GlossaryMapping<br/>glossary"]
        RateLimit["RateLimiting<br/>llm_request_interval"]
    end
    
    subgraph "OutputSpace"
        TranslatedMD["TranslatedMarkdown"]
    end
    
    DocInput --> Preproc
    Preproc --> LayoutDetection
    LayoutDetection --> GeneralOCR
    LayoutDetection --> TableRecV2
    LayoutDetection --> FormulaRec
    LayoutDetection --> SealRec
    LayoutDetection --> ChartRec
    
    GeneralOCR --> ReadingOrder
    TableRecV2 --> ReadingOrder
    FormulaRec --> ReadingOrder
    SealRec --> ReadingOrder
    ChartRec --> ReadingOrder
    
    ReadingOrder --> MDGeneration
    MDGeneration --> LLMService
    GlossaryMap --> LLMService
    RateLimit --> LLMService
    LLMService --> TranslatedMD
```

Sources: [paddleocr/_pipelines/pp_doctranslation.py:24-102](), [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:8-11](), [paddleocr/_pipelines/base.py:22]()

## Class Structure and Core Components

The `PPDocTranslation` class serves as the primary technical interface, wrapping PaddleX pipeline capabilities while providing document-specific translation methods.

Title: PPDocTranslation Class Structure and PaddleX Integration
```mermaid
graph TB
    subgraph "PaddleOCRAPI"
        PPDocTrans["PPDocTranslation<br/>paddleocr/_pipelines/pp_doctranslation.py"]
    end
    
    subgraph "BaseClasses"
        PXWrapper["PaddleXPipelineWrapper<br/>paddleocr/_pipelines/base.py"]
        PXPipeline["PaddleX_Pipeline<br/>PP-DocTranslation"]
    end
    
    subgraph "KeyMethods"
        VisualPredict["visual_predict_iter()<br/>paddleocr/_pipelines/pp_doctranslation.py:104"]
        Translate["translate_iter()<br/>paddleocr/_pipelines/pp_doctranslation.py:239"]
        ConcatMD["concatenate_markdown_pages()<br/>paddleocr/_pipelines/pp_doctranslation.py:283"]
    end
    
    subgraph "ConfigurationParameters"
        ModelParams["ModelParameters<br/>layout_detection_model_name<br/>text_detection_model_name<br/>table_classification_model_name"]
        Switches["FeatureSwitches<br/>use_doc_orientation_classify<br/>use_table_recognition<br/>use_formula_recognition"]
        LLMConfig["LLMConfiguration<br/>chat_bot_config<br/>glossary"]
    end
    
    PPDocTrans --> PXWrapper
    PXWrapper --> PXPipeline
    
    PPDocTrans --> VisualPredict
    PPDocTrans --> Translate
    PPDocTrans --> ConcatMD
    
    ModelParams --> PPDocTrans
    Switches --> PPDocTrans
    LLMConfig --> PPDocTrans
```

The `PPDocTranslation` class [paddleocr/_pipelines/pp_doctranslation.py:24-92]() handles initialization of parameters covering model paths, detection thresholds, and feature flags. It overrides `_paddlex_pipeline_name` to return `"PP-DocTranslation"` [paddleocr/_pipelines/pp_doctranslation.py:100-102]().

Sources: [paddleocr/_pipelines/pp_doctranslation.py:24-102](), [paddleocr/_pipelines/base.py:22]()

## Pipeline Processing Flow

PP-DocTranslation follows a sequential pattern where visual parsing produces structured content that is then translated by the LLM.

Title: PP-DocTranslation Processing Pipeline Flow
```mermaid
graph TB
    subgraph "VisualParsingStage"
        Input1["InputDocument"]
        VisualIter["visual_predict_iter()"]
        ParsedResult["ParsedResult"]
    end
    
    subgraph "TranslationStage"
        TranslateIter["translate_iter()"]
        LLMCall["LLMServiceCall"]
        TransResult["TranslatedMarkdown"]
    end
    
    subgraph "AggregationStage"
        ConcatMD["concatenate_markdown_pages()"]
        FinalMD["FinalMarkdown"]
    end
    
    Input1 --> VisualIter
    VisualIter --> ParsedResult
    ParsedResult --> TranslateIter
    
    TranslateIter --> LLMCall
    LLMCall --> TransResult
    
    TransResult --> ConcatMD
    ConcatMD --> FinalMD
```

1. **Visual Parsing**: `visual_predict_iter()` [paddleocr/_pipelines/pp_doctranslation.py:104-168]() delegates to the underlying PaddleX pipeline's `visual_predict` method. It supports parameters for orientation classification, unwarping, and various recognition modules.
2. **Translation**: `translate_iter()` processes the visual results through the LLM. It manages source/target languages, glossary mapping, and request intervals.
3. **Aggregation**: `concatenate_markdown_pages()` merges individual page results into a cohesive document.

Sources: [paddleocr/_pipelines/pp_doctranslation.py:104-168]()

## Layout Parsing Patches

To ensure stability during document translation (especially after heavy preprocessing like unwarping), the pipeline applies patches to core layout parsing utilities in `paddleocr/_pipelines/_patch_layout_parsing.py` [paddleocr/_pipelines/_patch_layout_parsing.py:15-24]().

* **Overflow Prevention**: `_fixed_calculate_overlap_ratio` casts coordinates to `float64` to prevent `int32` overflow when calculating areas for large images [paddleocr/_pipelines/_patch_layout_parsing.py:35-74](). This was identified as a critical issue when processing unwarped documents where coordinates can exceed standard integer limits [paddleocr/_pipelines/_patch_layout_parsing.py:17-19]().
* **Empty List Handling**: `_fixed_calculate_minimum_enclosing_bbox` returns a degenerate `[0, 0, 0, 0]` box instead of raising a `ValueError` when an empty list of bounding boxes is provided [paddleocr/_pipelines/_patch_layout_parsing.py:76-98]().

These patches are applied via `apply_patches()` [paddleocr/_pipelines/_patch_layout_parsing.py:101-133]() which is invoked during initialization of PP-StructureV3 components [paddleocr/_pipelines/pp_structurev3.py:24-26]().

Sources: [paddleocr/_pipelines/_patch_layout_parsing.py:15-133](), [paddleocr/_pipelines/pp_structurev3.py:24-26]()

## Model Configuration Matrix

PP-DocTranslation utilizes a specialized suite of models for high-accuracy document translation.

| Module | Model Name Parameter | Default Model | Description |
| :--- | :--- | :--- | :--- |
| **Layout Detection** | `layout_detection_model_name` | PP-DocLayout_plus-L | Detects 20+ region types including vertical text [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:79-86]() |
| **Text Image Unwarping** | `doc_unwarping_model_name` | UVDoc | High-accuracy correction for warped document images [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:56-61]() |
| **Table Structure** | `wired_table_structure_recognition_model_name` | SLANeXt_wired | Specialized weights for wired table structures [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:128-131]() |
| **Formula Recognition** | `formula_recognition_model_name` | UniMERNet | Converts complex mathematical formulas to LaTeX [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:214-222]() |
| **Seal Recognition** | `seal_text_detection_model_name` | PP-OCRv4_seal_det | Detects and recognizes circular/rectangular seals [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:200-205]() |

Sources: [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:19-222](), [paddleocr/_pipelines/pp_doctranslation.py:25-81]()

## Feature Control Switches

The pipeline provides granular control over active modules during inference via Boolean flags.

| Parameter | Function | Source |
| :--- | :--- | :--- |
| `use_doc_orientation_classify` | Corrects document rotation (0, 90, 180, 270 degrees) | [paddleocr/_pipelines/pp_doctranslation.py:82]() |
| `use_doc_unwarping` | Straightens curved or warped document pages | [paddleocr/_pipelines/pp_doctranslation.py:83]() |
| `use_table_recognition` | Extracts structured data from tables | [paddleocr/_pipelines/pp_doctranslation.py:86]() |
| `use_formula_recognition` | Recognizes and converts formulas to LaTeX | [paddleocr/_pipelines/pp_doctranslation.py:87]() |
| `use_chart_recognition` | Parses charts into structured table formats | [paddleocr/_pipelines/pp_doctranslation.py:88]() |

Sources: [paddleocr/_pipelines/pp_doctranslation.py:82-92](), [paddleocr/_pipelines/pp_doctranslation.py:104-138]()

## LLM Integration and Translation Configuration

Translation is configured via the `chat_bot_config` parameter [paddleocr/_pipelines/pp_doctranslation.py:90](). The pipeline supports both ERNIE-based services and OpenAI-compatible APIs.

Title: LLM Translation Data Flow
```mermaid
graph TB
    subgraph "TranslationInput"
        VisualResults["VisualResults<br/>Markdown-formatted content"]
    end
    
    subgraph "TranslationConfig"
        ChatBotCfg["chat_bot_config"]
        Glossary["glossary"]
        Langs["source_lang / target_lang"]
    end
    
    subgraph "ExecutionEngine"
        TranslateIter["translate_iter()<br/>paddleocr/_pipelines/pp_doctranslation.py"]
        PXTranslate["paddlex_pipeline.translate()"]
    end
    
    VisualResults --> TranslateIter
    ChatBotCfg --> TranslateIter
    Glossary --> TranslateIter
    Langs --> TranslateIter
    TranslateIter --> PXTranslate
```

### Translation Parameters

* **`source_lang` / `target_lang`**: Defines the translation direction.
* **`glossary`**: A dictionary providing fixed translations for specific terminology to ensure consistency.
* **`llm_request_interval`**: Controls the delay between sequential LLM API calls to avoid rate limiting.

Sources: [paddleocr/_pipelines/pp_doctranslation.py:25-92]()

## Usage Patterns

### Python API Usage

The pipeline supports both synchronous list-based prediction and memory-efficient iterator-based prediction.

```python
from paddleocr import PPDocTranslation

# Initialization
pipeline = PPDocTranslation(
    use_table_recognition=True,
    use_formula_recognition=True,
    chat_bot_config={"api_key": "YOUR_KEY", "model": "ernie-4.0"}
)

# Visual Parsing (Stage 1)
visual_results = pipeline.visual_predict("input_doc.pdf")
```

Sources: [paddleocr/_pipelines/pp_doctranslation.py:24-102]()

## Configuration Override System

PP-DocTranslation uses a structured dictionary to override PaddleX pipeline defaults. The configuration mapping ensures high-level Python arguments are correctly routed to deep sub-modules.

Title: Hierarchical Configuration Mapping to PaddleX Entities
```mermaid
graph LR
    subgraph "SourceInstance"
        Params["self._params"]
    end
    
    subgraph "ProcessingMapping"
        Mapping["_get_paddlex_config_overrides()"]
    end
    
    subgraph "TargetPaddleXConfig"
        DocPrep["SubPipelines.DocPreprocessor"]
        GenOCR["SubPipelines.GeneralOCR"]
        TableRec["SubPipelines.TableRecognitionV2"]
    end
    
    Params --> Mapping
    Mapping --> DocPrep
    Mapping --> GenOCR
    Mapping --> TableRec
```

Sources: [paddleocr/_pipelines/pp_doctranslation.py:24-102]()

---

# Page: Document Preprocessing Modules

# Document Preprocessing Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/paddleocr_vl_docker/build_pipeline.sh](deploy/paddleocr_vl_docker/build_pipeline.sh)
- [deploy/paddleocr_vl_docker/build_vlm.sh](deploy/paddleocr_vl_docker/build_vlm.sh)
- [deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml](deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml)
- [deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml](deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml)
- [docs/version3.x/module_usage/doc_img_orientation_classification.en.md](docs/version3.x/module_usage/doc_img_orientation_classification.en.md)
- [docs/version3.x/module_usage/doc_img_orientation_classification.md](docs/version3.x/module_usage/doc_img_orientation_classification.md)
- [docs/version3.x/module_usage/doc_vlm.en.md](docs/version3.x/module_usage/doc_vlm.en.md)
- [docs/version3.x/module_usage/doc_vlm.md](docs/version3.x/module_usage/doc_vlm.md)
- [docs/version3.x/module_usage/layout_detection.en.md](docs/version3.x/module_usage/layout_detection.en.md)
- [docs/version3.x/module_usage/layout_detection.md](docs/version3.x/module_usage/layout_detection.md)
- [docs/version3.x/module_usage/seal_text_detection.en.md](docs/version3.x/module_usage/seal_text_detection.en.md)
- [docs/version3.x/module_usage/seal_text_detection.md](docs/version3.x/module_usage/seal_text_detection.md)
- [docs/version3.x/module_usage/table_cells_detection.en.md](docs/version3.x/module_usage/table_cells_detection.en.md)
- [docs/version3.x/module_usage/table_cells_detection.md](docs/version3.x/module_usage/table_cells_detection.md)
- [docs/version3.x/module_usage/table_classification.en.md](docs/version3.x/module_usage/table_classification.en.md)
- [docs/version3.x/module_usage/table_classification.md](docs/version3.x/module_usage/table_classification.md)
- [docs/version3.x/module_usage/table_structure_recognition.en.md](docs/version3.x/module_usage/table_structure_recognition.en.md)
- [docs/version3.x/module_usage/table_structure_recognition.md](docs/version3.x/module_usage/table_structure_recognition.md)
- [docs/version3.x/module_usage/text_detection.en.md](docs/version3.x/module_usage/text_detection.en.md)
- [docs/version3.x/module_usage/text_detection.md](docs/version3.x/module_usage/text_detection.md)
- [docs/version3.x/module_usage/text_image_unwarping.en.md](docs/version3.x/module_usage/text_image_unwarping.en.md)
- [docs/version3.x/module_usage/text_image_unwarping.md](docs/version3.x/module_usage/text_image_unwarping.md)
- [docs/version3.x/module_usage/text_recognition.en.md](docs/version3.x/module_usage/text_recognition.en.md)
- [docs/version3.x/module_usage/text_recognition.md](docs/version3.x/module_usage/text_recognition.md)
- [docs/version3.x/module_usage/textline_orientation_classification.en.md](docs/version3.x/module_usage/textline_orientation_classification.en.md)
- [docs/version3.x/module_usage/textline_orientation_classification.md](docs/version3.x/module_usage/textline_orientation_classification.md)
- [docs/version3.x/paddleocr_and_paddlex.en.md](docs/version3.x/paddleocr_and_paddlex.en.md)
- [docs/version3.x/paddleocr_and_paddlex.md](docs/version3.x/paddleocr_and_paddlex.md)
- [paddleocr/_common_args.py](paddleocr/_common_args.py)
- [paddleocr/_constants.py](paddleocr/_constants.py)
- [paddleocr/_models/base.py](paddleocr/_models/base.py)
- [paddleocr/_pipelines/base.py](paddleocr/_pipelines/base.py)
- [paddleocr/_pipelines/doc_preprocessor.py](paddleocr/_pipelines/doc_preprocessor.py)
- [paddleocr/_utils/cli.py](paddleocr/_utils/cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

Document preprocessing modules provide optional image correction capabilities that improve OCR accuracy in challenging real-world scenarios. These modules handle common document quality issues including incorrect orientation, perspective distortion, and curved/warped surfaces before text detection and recognition occur.

This page documents three preprocessing modules that operate on document images:

- **Document Image Orientation Classification Module** - Corrects document rotation (0°/90°/180°/270°) [docs/version3.x/pipeline_usage/OCR.md:42-49]()
- **Document Image Unwarping Module** - Flatten curved or distorted documents [docs/version3.x/pipeline_usage/OCR.md:69-75]()
- **Text Line Orientation Classification Module** - Corrects individual text line orientation (0°/180°) [docs/version3.x/pipeline_usage/OCR.md:97-113]()

Sources: [docs/version3.x/pipeline_usage/OCR.md:42-113](), [docs/version3.x/paddleocr_and_paddlex.md:51-51]()

## Module Overview

The preprocessing modules address distinct image quality challenges that occur before text analysis. In the PaddleOCR 3.x architecture, these are integrated as optional sub-pipelines within larger document analysis systems like PP-OCRv6, PP-StructureV3, and PP-ChatOCRv4 [docs/version3.x/pipeline_usage/OCR.md:11-21](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:11-20](), [docs/version3.x/pipeline_usage/PP-ChatOCRv4.md:15-25]().

### Preprocessing Data Flow

Title: Preprocessing Module Execution Order
```mermaid
graph TB
    Input["InputImage"]
    
    subgraph OptionalPreprocessing["Optional Preprocessing Modules"]
        direction TB
        DocOri["DocumentOrientationClassification<br/>PP-LCNet_x1_0_doc_ori<br/>4 classes: 0°, 90°, 180°, 270°"]
        DocUnwarp["DocumentUnwarping<br/>UVDoc<br/>Curved -> Flat"]
        TextLineOri["TextLineOrientationClassification<br/>PP-LCNet_x0_25_textline_ori<br/>2 classes: 0°, 180°"]
    end
    
    subgraph CoreOCR["Core OCR Modules"]
        TextDet["TextDetection"]
        TextRec["TextRecognition"]
    end
    
    Input --> DocOri
    DocOri -->|"Rotated if needed"| DocUnwarp
    DocUnwarp -->|"Flattened if needed"| TextDet
    TextDet -->|"Text regions"| TextLineOri
    TextLineOri -->|"Corrected regions"| TextRec
    
    Input -.->|"Direct path if modules disabled"| TextDet
```
Sources: [docs/version3.x/pipeline_usage/OCR.md:11-21](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:11-20]()

**Module Activation Parameters**

| Module | Triggered When | Default State | Control Parameter |
|--------|---------------|---------------|-------------------|
| Document Orientation | Entire document is rotated | Disabled | `use_doc_orientation_classify` |
| Document Unwarping | Document surface is curved/distorted | Disabled | `use_doc_unwarping` |
| Text Line Orientation | Individual text lines are upside-down | Disabled | `use_textline_orientation` |

All preprocessing modules are **optional and disabled by default** to maximize inference speed. Enable them only when your use case requires the specific correction they provide [docs/version3.x/pipeline_usage/OCR.md:15-22]().

Sources: [docs/version3.x/pipeline_usage/OCR.md:15-22](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:11-20](), [docs/version3.x/pipeline_usage/PP-ChatOCRv4.md:15-25]()

## Document Orientation Classification Module

### Purpose and Architecture

The document orientation classification module detects and corrects whole-document rotation using a lightweight classification network. It addresses scenarios where documents are photographed or scanned at incorrect angles (90°, 180°, or 270° rotation).

**Model: PP-LCNet_x1_0_doc_ori** [docs/version3.x/pipeline_usage/OCR.md:42]()

### Orientation Correction Logic

Title: Orientation Classification Architecture
```mermaid
graph LR
    Input["InputImage"]
    Preprocess["ResizeAndNormalize"]
    Backbone["PPLCNetBackbone<br/>PP-LCNet_x1_0"]
    Classifier["Classifier4Class<br/>0°, 90°, 180°, 270°"]
    Rotate["RotateImage<br/>by predicted angle"]
    Output["CorrectedImage<br/>0° orientation"]
    
    Input --> Preprocess
    Preprocess --> Backbone
    Backbone --> Classifier
    Classifier -->|"Rotation angle"| Rotate
    Input --> Rotate
    Rotate --> Output
```
Sources: [docs/version3.x/pipeline_usage/OCR.md:42-52]()

**Technical Specifications**

| Metric | Value | Notes |
|--------|-------|-------|
| Architecture | PP-LCNet_x1_0 | Efficient classification backbone [docs/version3.x/pipeline_usage/OCR.md:48]() |
| Classes | 4 | 0°, 90°, 180°, 270° [docs/version3.x/pipeline_usage/OCR.md:48]() |
| Top-1 Accuracy | 99.06% | High reliability [docs/version3.x/pipeline_usage/OCR.md:44]() |
| GPU Inference (Normal) | 2.62 ms | NVIDIA Tesla T4, batch=1 [docs/version3.x/pipeline_usage/OCR.md:45]() |
| GPU Inference (High-Perf) | 0.59 ms | TensorRT FP16 [docs/version3.x/pipeline_usage/OCR.md:45]() |
| CPU Inference (Normal) | 3.24 ms | Intel Xeon [docs/version3.x/pipeline_usage/OCR.md:46]() |
| CPU Inference (High-Perf) | 1.19 ms | MKL-DNN enabled [docs/version3.x/pipeline_usage/OCR.md:46]() |
| Model Size | 7 MB | Compact for deployment [docs/version3.x/pipeline_usage/OCR.md:47]() |

Sources: [docs/version3.x/pipeline_usage/OCR.md:27-52](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:25-50](), [docs/version3.x/pipeline_usage/PP-ChatOCRv4.md:31-56]()

## Document Image Unwarping Module

### Purpose and Architecture

The document unwarping module corrects geometric distortions in curved, folded, or perspective-warped documents. It transforms distorted images into flat, perspective-corrected views suitable for accurate OCR.

**Model: UVDoc** [docs/version3.x/pipeline_usage/OCR.md:69]()

### Unwarping Pipeline

Title: UVDoc Unwarping Process
```mermaid
graph TB
    Input["DistortedImage<br/>Curved/Warped"]
    
    subgraph UVDocNetwork["UVDoc Network"]
        Encoder["ImageEncoder<br/>Extract features"]
        UVMap["UVCoordinateMap<br/>Prediction"]
        Sampler["BackwardMapping<br/>Grid sampling"]
    end
    
    Output["FlattenedImage<br/>Perspective-corrected"]
    
    Input --> Encoder
    Encoder --> UVMap
    UVMap --> Sampler
    Input --> Sampler
    Sampler --> Output
```
Sources: [docs/version3.x/pipeline_usage/OCR.md:69-75]()

**Technical Specifications**

| Metric | Value | Notes |
|--------|-------|-------|
| Architecture | UVDoc | Coordinate-based warping [docs/version3.x/pipeline_usage/OCR.md:75]() |
| Evaluation Metric | CER (Character Error Rate) | 0.179 after unwarping [docs/version3.x/pipeline_usage/OCR.md:71]() |
| GPU Inference (Normal) | 19.05 ms | NVIDIA Tesla T4, batch=1 [docs/version3.x/pipeline_usage/OCR.md:72]() |
| CPU Inference (High-Perf) | 869.82 ms | Very slow on CPU [docs/version3.x/pipeline_usage/OCR.md:73]() |
| Model Size | 30.3 MB | Larger due to dense prediction [docs/version3.x/pipeline_usage/OCR.md:74]() |

**Performance Note**: UVDoc is significantly slower than other preprocessing modules (~20ms vs 2-3ms) and should only be enabled when document distortion is present. **CPU inference is not practical** (>800ms) [docs/version3.x/pipeline_usage/OCR.md:72-73]().

Sources: [docs/version3.x/pipeline_usage/OCR.md:54-79](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:52-78](), [docs/version3.x/pipeline_usage/PP-ChatOCRv4.md:58-82]()

## Text Line Orientation Classification Module

### Purpose and Architecture

The text line orientation classification module corrects individual text line orientation **after text detection**. Unlike document orientation classification (which operates on the full image), this module processes detected text regions that may be upside-down (180° rotation).

**Models: PP-LCNet_x0_25_textline_ori and PP-LCNet_x1_0_textline_ori** [docs/version3.x/pipeline_usage/OCR.md:97, 106]()

### Text Line Correction Flow

Title: Text Line Orientation Pipeline
```mermaid
graph TB
    DetectedLines["DetectedTextLines<br/>from Text Detection"]
    
    subgraph TextLineLoop["For Each Text Line"]
        Crop["CropTextRegion"]
        Resize["ResizeAndNormalize"]
        Backbone["PPLCNetBackbone<br/>x0_25 or x1_0"]
        Classifier["Classifier2Class<br/>0°, 180°"]
        Rotate["RotateIf180"]
    end
    
    CorrectedLines["CorrectedTextLines"]
    Recognition["TextRecognition"]
    
    DetectedLines --> Crop
    Crop --> Resize
    Resize --> Backbone
    Backbone --> Classifier
    Classifier --> Rotate
    Rotate --> CorrectedLines
    CorrectedLines --> Recognition
```
Sources: [docs/version3.x/pipeline_usage/OCR.md:81-116]()

**Model Comparison**

| Model | Parameters | Accuracy | GPU Time (Normal) | CPU Time (Normal) | Size | Use Case |
|-------|-----------|----------|-------------------|-------------------|------|----------|
| PP-LCNet_x0_25_textline_ori | 0.25× | 98.85% | 2.16 ms | 2.37 ms | 0.96 MB | **Mobile/Edge** [docs/version3.x/pipeline_usage/OCR.en.md:96-102]() |
| PP-LCNet_x1_0_textline_ori | 1.0× | **99.42%** | - | 2.98 ms | 6.5 MB | **Server** [docs/version3.x/pipeline_usage/OCR.en.md:105-112]() |

The **PP-LCNet_x1_0_textline_ori** model is a high-precision choice for server-side processing, offering higher accuracy. The x0_25 variant is available for resource-constrained environments.

Sources: [docs/version3.x/pipeline_usage/OCR.md:81-116](), [docs/version3.x/pipeline_usage/PP-ChatOCRv4.md:21, 23]()

## Integration in OCR Pipelines

### Pipeline Processing Flow

Document preprocessing modules integrate into OCR pipelines as optional preprocessing steps. The execution order follows document-level corrections before region-level corrections.

Title: Comprehensive Pipeline Integration
```mermaid
graph TB
    Input["InputImage"]
    
    subgraph DocPreprocessing["Document-Level Preprocessing"]
        DocOriCheck{{"use_doc_orientation_classify?"}}
        DocOriModule["DocumentOrientationClassification"]
        DocUnwarpCheck{{"use_doc_unwarping?"}}
        DocUnwarpModule["DocumentUnwarping"]
    end
    
    subgraph CoreOCR["Core OCR"]
        TextDetection["TextDetection<br/>PP-OCRv6_det"]
    end
    
    subgraph RegionPreprocessing["Region-Level Preprocessing"]
        TextLineOriCheck{{"use_textline_orientation?"}}
        TextLineOriModule["TextLineOrientationClassification"]
    end
    
    subgraph Recognition["Recognition"]
        TextRecognition["TextRecognition<br/>PP-OCRv6_rec"]
    end
    
    Output["OCRResults<br/>Text + Coordinates"]
    
    Input --> DocOriCheck
    DocOriCheck -->|"True"| DocOriModule
    DocOriCheck -->|"False"| DocUnwarpCheck
    DocOriModule --> DocUnwarpCheck
    
    DocUnwarpCheck -->|"True"| DocUnwarpModule
    DocUnwarpCheck -->|"False"| TextDetection
    DocUnwarpModule --> TextDetection
    
    TextDetection -->|"Text regions"| TextLineOriCheck
    
    TextLineOriCheck -->|"True"| TextLineOriModule
    TextLineOriCheck -->|"False"| TextRecognition
    TextLineOriModule --> TextRecognition
    
    TextRecognition --> Output
```
Sources: [docs/version3.x/pipeline_usage/OCR.md:1-22](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:11-20]()

**Pipeline Integration Points**

| Pipeline | Document Orientation | Document Unwarping | Text Line Orientation |
|----------|---------------------|-------------------|----------------------|
| PP-OCRv6 | ✓ Supported [docs/version3.x/pipeline_usage/OCR.md:17-19]() | ✓ Supported [docs/version3.x/pipeline_usage/OCR.md:18]() | ✓ Supported [docs/version3.x/pipeline_usage/OCR.md:19]() |
| PP-StructureV3 | ✓ Supported [docs/version3.x/pipeline_usage/PP-StructureV3.md:15]() | ✓ Supported [docs/version3.x/pipeline_usage/PP-StructureV3.md:15]() | Via OCR sub-pipeline |
| PP-ChatOCRv4 | ✓ Supported [docs/version3.x/pipeline_usage/PP-ChatOCRv4.md:17]() | ✓ Supported [docs/version3.x/pipeline_usage/PP-ChatOCRv4.md:18]() | ✓ Supported [docs/version3.x/pipeline_usage/PP-ChatOCRv4.md:23]() |
| Table Recognition v2 | ✓ Supported [docs/version3.x/pipeline_usage/table_recognition_v2.md:25]() | ✓ Supported [docs/version3.x/pipeline_usage/table_recognition_v2.md:26]() | Via OCR sub-pipeline |
| Seal Recognition | ✓ Supported [docs/version3.x/pipeline_usage/seal_recognition.md:19]() | ✓ Supported [docs/version3.x/pipeline_usage/seal_recognition.md:20]() | Via OCR sub-pipeline |
| Formula Recognition | ✓ Supported [docs/version3.x/pipeline_usage/formula_recognition.md:19]() | ✓ Supported [docs/version3.x/pipeline_usage/formula_recognition.md:20]() | N/A |

Sources: [docs/version3.x/pipeline_usage/OCR.md:1-22](), [docs/version3.x/pipeline_usage/PP-StructureV3.md:11-20](), [docs/version3.x/pipeline_usage/PP-ChatOCRv4.md:15-25]()

## Model Resources

### Model Download Links

| Module | Model Name | Inference Model | Size |
|--------|-----------|----------------|------|
| Document Orientation | PP-LCNet_x1_0_doc_ori | [Download](https://paddle-model-ecology.bj.bcebos.com/paddlex/official_inference_model/paddle3.0.0/PP-LCNet_x1_0_doc_ori_infer.tar) | 7 MB [docs/version3.x/pipeline_usage/OCR.md:43-47]() |
| Document Unwarping | UVDoc | [Download](https://paddle-model-ecology.bj.bcebos.com/paddlex/official_inference_model/paddle3.0.0/UVDoc_infer.tar) | 30.3 MB [docs/version3.x/pipeline_usage/OCR.md:70-74]() |
| Text Line Orientation | PP-LCNet_x0_25_textline_ori | [Download](https://paddle-model-ecology.bj.bcebos.com/paddlex/official_inference_model/paddle3.0.0/PP-LCNet_x0_25_textline_ori_infer.tar) | 0.96 MB [docs/version3.x/pipeline_usage/OCR.md:98-101]() |
| Text Line Orientation | PP-LCNet_x1_0_textline_ori | [Download](https://paddle-model-ecology.bj.bcebos.com/paddlex/official_inference_model/paddle3.0.0/PP-LCNet_x1_0_textline_ori_infer.tar) | 6.5 MB [docs/version3.x/pipeline_usage/OCR.md:107-111]() |

Sources: [docs/version3.x/pipeline_usage/OCR.md:40-112]()

---

# Page: Specialized Recognition Modules

# Specialized Recognition Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/table/SLANeXt_wired.yml](configs/table/SLANeXt_wired.yml)
- [configs/table/SLANeXt_wireless.yml](configs/table/SLANeXt_wireless.yml)
- [configs/table/SLANet.yml](configs/table/SLANet.yml)
- [configs/table/SLANet_plus.yml](configs/table/SLANet_plus.yml)
- [configs/table/table_master.yml](configs/table/table_master.yml)
- [configs/table/table_mv3.yml](configs/table/table_mv3.yml)
- [docs/version3.x/module_usage/chart_parsing.en.md](docs/version3.x/module_usage/chart_parsing.en.md)
- [docs/version3.x/module_usage/chart_parsing.md](docs/version3.x/module_usage/chart_parsing.md)
- [docs/version3.x/module_usage/formula_recognition.en.md](docs/version3.x/module_usage/formula_recognition.en.md)
- [docs/version3.x/module_usage/formula_recognition.md](docs/version3.x/module_usage/formula_recognition.md)
- [docs/version3.x/module_usage/layout_analysis.en.md](docs/version3.x/module_usage/layout_analysis.en.md)
- [docs/version3.x/module_usage/layout_analysis.md](docs/version3.x/module_usage/layout_analysis.md)
- [ppocr/losses/table_att_loss.py](ppocr/losses/table_att_loss.py)
- [ppocr/metrics/table_metric.py](ppocr/metrics/table_metric.py)
- [ppocr/modeling/backbones/rec_vary_vit.py](ppocr/modeling/backbones/rec_vary_vit.py)
- [ppocr/modeling/heads/table_att_head.py](ppocr/modeling/heads/table_att_head.py)
- [ppocr/postprocess/table_postprocess.py](ppocr/postprocess/table_postprocess.py)
- [tools/infer_table.py](tools/infer_table.py)

</details>



This document covers the specialized recognition modules in PaddleOCR that address specific document element types beyond general text recognition: Table Recognition v2 (PP-TableMagic), Seal Recognition, Formula Recognition, and Chart Parsing. These modules serve as core building blocks for advanced document parsing pipelines such as PP-StructureV3 and PP-ChatOCRv4.

Sources:
- [docs/version3.x/pipeline_usage/table_recognition_v2.md:11-13]()
- [docs/version3.x/pipeline_usage/seal_recognition.md:10-11]()
- [docs/version3.x/pipeline_usage/formula_recognition.md:11-12]()
- [docs/version3.x/pipeline_usage/PP-StructureV3.md:9-20]()

---

## 1. Table Recognition v2 (PP-TableMagic) & Implementation Architecture

Table Recognition v2 (PP-TableMagic) implements a robust multi-model cascade and attention-based architecture designed to parse both wired (bordered) and wireless (borderless) tables into structured HTML strings and cell bounding coordinates [docs/version3.x/pipeline_usage/table_recognition_v2.md:11-13](). 

The codebase provides specialized neural network architectures, attention heads, loss functions, evaluation metrics, and inference scripts located in the `ppocr/` and `tools/` directories.

### Code Entity Mapping: Table Recognition

The following diagram bridges the natural language conceptual space of table recognition models to their concrete code implementations and class entities within PaddleOCR.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TN["TableAttentionHeadModel"]
        SLN["SLANetModel"]
        SLNX["SLANeXtModel"]
    end
    
    subgraph "CodeEntitySpace"
        TAH["TableAttentionHead<br/>ppocr/modeling/heads/table_att_head.py"]
        SLA["SLALoss<br/>ppocr/losses/table_att_loss.py"]
        TM["TableMetric<br/>ppocr/metrics/table_metric.py"]
        INF["main<br/>tools/infer_table.py"]
        CFG["SLANetConfig<br/>configs/table/SLANet.yml"]
    end
    
    TN --> TAH
    SLN --> CFG
    SLNX --> TAH
    CFG --> INF
    TAH --> SLA
    SLA --> TM
```
Sources:
- [ppocr/modeling/heads/table_att_head.py:43-135]()
- [configs/table/SLANet.yml:1-58]()
- [ppocr/losses/table_att_loss.py:24-100]()
- [ppocr/metrics/table_metric.py:73-161]()
- [tools/infer_table.py:45-120]()

### Data Flow and Execution Pipeline

During inference, table images pass through preprocessing operators, backbone feature extraction, attention-based structure generation, and post-processing decoding [tools/infer_table.py:83-95]().

```mermaid
graph TD
    Input["RawImageFile"] --> Read["ImageRead<br/>tools/infer_table.py:85"]
    Read --> Trans["TransformOps<br/>tools/infer_table.py:88"]
    Trans --> Model["BuildModel<br/>ppocr/modeling/architectures"]
    
    subgraph "Model Forward Pass"
        Model --> Feat["FeatureExtraction<br/>ppocr/modeling/heads/table_att_head.py:81"]
        Feat --> Attn["AttentionCell<br/>ppocr/modeling/heads/table_att_head.py:60"]
        Attn --> Struct["StructureGenerator<br/>ppocr/modeling/heads/table_att_head.py:63"]
        Attn --> Loc["LocGenerator<br/>ppocr/modeling/heads/table_att_head.py:72"]
    end
    
    Struct & Loc --> Post["TableLabelDecode<br/>tools/infer_table.py:94"]
    Post --> Output["HTMLStringAndBBoxes<br/>tools/infer_table.py:96-104"]
```
Sources:
- [tools/infer_table.py:83-115]()
- [ppocr/modeling/heads/table_att_head.py:43-135]()

### Core Components and Configuration
*   **Table Attention Head**: Defined in `ppocr/modeling/heads/table_att_head.py` as `TableAttentionHead`, it utilizes `AttentionGRUCell` to iteratively generate table structures alongside bounding box regressions (`loc_generator`) [ppocr/modeling/heads/table_att_head.py:43-73]().
*   **Loss Functions**: Implemented in `ppocr/losses/table_att_loss.py`. `TableAttentionLoss` combines cross-entropy loss for structure tokens with mean squared error (MSE) for cell localization, while `SLALoss` applies smooth L1 loss for box regression [ppocr/losses/table_att_loss.py:24-100]().
*   **Metrics**: `TableMetric` in `ppocr/metrics/table_metric.py` evaluates table structure recognition accuracy via `TableStructureMetric` and optional bounding box metrics via `DetMetric` [ppocr/metrics/table_metric.py:73-90]().
*   **Configuration Files**: 
    *   Standard SLANet: `configs/table/SLANet.yml` [configs/table/SLANet.yml:1-48]()
    *   MobileNetV3 Table Baseline: `configs/table/table_mv3.yml` [configs/table/table_mv3.yml:36-49]()
    *   TableMaster: `configs/table/table_master.yml` [configs/table/table_master.yml:37-57]()
    *   SLANeXt Wireless: `configs/table/SLANeXt_wireless.yml` [configs/table/SLANeXt_wireless.yml:1-55]()

Sources:
- [ppocr/modeling/heads/table_att_head.py:43-135]()
- [configs/table/SLANet.yml:1-75]()
- [configs/table/table_mv3.yml:36-62]()
- [configs/table/table_master.yml:37-72]()
- [ppocr/losses/table_att_loss.py:24-100]()
- [ppocr/metrics/table_metric.py:73-161]()

---

## 2. Seal Recognition

### Architecture and Pipeline

Seal recognition handles curved and circular text detection and recognition found on official stamps and seals [docs/version3.x/pipeline_usage/seal_recognition.md:10-14]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        LD["LayoutDetection<br/>PP-DocLayout_plus-L"]
        SD["SealTextDetection<br/>PP-OCRv4_server_seal_det"]
        TR["TextRecognition<br/>PP-OCRv5_server_rec"]
    end
    
    InputImage --> LD
    LD -->|"Seal Region"| SD
    SD --> TR
    TR --> Result["Extracted Seal Text"]
```
Sources:
- [docs/version3.x/pipeline_usage/seal_recognition.md:10-21]()

### Specialized Models
*   **Seal Detection**: Uses `PP-OCRv4_server_seal_det` optimized for curved text geometry [docs/version3.x/pipeline_usage/seal_recognition.md:10-14]().
*   **Text Recognition**: Uses `PP-OCRv5_server_rec` or equivalent recognizers to transcribe curved transcriptions [docs/version3.x/pipeline_usage/seal_recognition.md:10-14]().

Sources:
- [docs/version3.x/pipeline_usage/seal_recognition.md:10-21]()

---

## 3. Formula Recognition

### Module Overview

The formula recognition module converts mathematical expression images into LaTeX or MathML strings [docs/version3.x/module_usage/formula_recognition.md:5-9]().

### Supported Models
The module supports several high-performance model variants configured for different accuracy and speed trade-offs:
*   **UniMERNet**: Encoder-decoder architecture using Donut Swin and MBartDecoder [docs/version3.x/module_usage/formula_recognition.md:26-34]().
*   **PP-FormulaNet-S / L**: Baidu PaddlePaddle vision models utilizing PP-HGNetV2-B4 or Vary_VIT_B backbones with parallel masking and distillation [docs/version3.x/module_usage/formula_recognition.md:35-52]().
*   **PP-FormulaNet_plus (S, M, L)**: Enhanced variants supporting Chinese formulas and expanded token lengths up to 2,560 tokens [docs/version3.x/module_usage/formula_recognition.md:53-81]().
*   **LaTeX_OCR_rec**: Autoregressive large model combining Hybrid ViT and Transformer decoder [docs/version3.x/module_usage/formula_recognition.md:80-91]().

Sources:
- [docs/version3.x/module_usage/formula_recognition.md:5-91]()

---

## 4. Chart Parsing

### Overview and Integration

Multimodal chart parsing converts graphical charts (bar, line, pie charts) into structured data tables [docs/version3.x/module_usage/chart_parsing.md:5-9](). 

### Model Specifications
*   **PP-Chart2Table**: A 0.58B parameter vision-language model trained using Shuffled Chart Data Retrieval tasks and two-stage distillation [docs/version3.x/module_usage/chart_parsing.md:22-28]().
*   **Python Usage**: Instantiated via `ChartParsing` and executed with `predict()` [docs/version3.x/module_usage/chart_parsing.md:70-79]().

Sources:
- [docs/version3.x/module_usage/chart_parsing.md:5-79]()

---

# Page: Model Selection and Language Support

# Model Selection and Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/rec/multi_language/generate_multi_language_configs.py](configs/rec/multi_language/generate_multi_language_configs.py)
- [configs/rec/multi_language/rec_en_number_lite_train.yml](configs/rec/multi_language/rec_en_number_lite_train.yml)
- [configs/rec/multi_language/rec_french_lite_train.yml](configs/rec/multi_language/rec_french_lite_train.yml)
- [configs/rec/multi_language/rec_german_lite_train.yml](configs/rec/multi_language/rec_german_lite_train.yml)
- [configs/rec/multi_language/rec_japan_lite_train.yml](configs/rec/multi_language/rec_japan_lite_train.yml)
- [configs/rec/multi_language/rec_korean_lite_train.yml](configs/rec/multi_language/rec_korean_lite_train.yml)
- [configs/rec/multi_language/rec_multi_language_lite_train.yml](configs/rec/multi_language/rec_multi_language_lite_train.yml)
- [ppocr/utils/dict/french_dict.txt](ppocr/utils/dict/french_dict.txt)
- [ppocr/utils/dict/german_dict.txt](ppocr/utils/dict/german_dict.txt)
- [ppocr/utils/dict/japan_dict.txt](ppocr/utils/dict/japan_dict.txt)
- [ppocr/utils/dict/korean_dict.txt](ppocr/utils/dict/korean_dict.txt)
- [ppocr/utils/dict/ppocrv5_el_dict.txt](ppocr/utils/dict/ppocrv5_el_dict.txt)
- [ppocr/utils/dict/ppocrv5_en_dict.txt](ppocr/utils/dict/ppocrv5_en_dict.txt)
- [ppocr/utils/dict/ppocrv5_th_dict.txt](ppocr/utils/dict/ppocrv5_th_dict.txt)

</details>



## 1. Purpose and Scope

This document guides users through selecting appropriate OCR models based on three criteria: **language requirements**, **OCR version** (PP-OCRv6, PP-OCRv5, PP-OCRv4, PP-OCRv3), and **deployment target** (server vs. mobile/medium). Model selection involves trade-offs between accuracy, inference speed, model size, and language coverage.

**Key Selection Dimensions**:
- **Language**: Single-model multilingual (PP-OCRv6 supports 50+ languages; PP-OCRv5 supports 106+), language-specific models, or universal VLM (PaddleOCR-VL supports 111 languages).
- **Version**: PP-OCRv6 (latest, high performance), PP-OCRv5 (standard, multi-scenario), PP-OCRv4 (15K+ character support), PP-OCRv3 (legacy).
- **Scale**: Server models (higher accuracy) vs. Mobile/Medium models (efficiency-optimized).

Model selection directly impacts pipeline configuration through the `PaddleOCR` class constructor parameters defined in `paddleocr/_pipelines/ocr.py` [paddleocr/_pipelines/ocr.py:66-96]().

**Sources**: [paddleocr/_pipelines/ocr.py:58-62](), [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md:7-8]()

## 2. Model Version Selection

### 2.1 Version Overview and Model Registry Names

PaddleOCR provides multiple versions with distinct model registry names used in `text_detection_model_name` and `text_recognition_model_name` parameters.

**Title: PP-OCR Version Evolution and Model Names**

```mermaid
graph TB
    subgraph ["V3: PP-OCRv3 (Legacy)"]
        V3_det["PP-OCRv3_mobile_det"]
        V3_rec["PP-OCRv3_mobile_rec"]
    end
    
    subgraph ["V4: PP-OCRv4 (Stable)"]
        V4_det_s["PP-OCRv4_server_det"]
        V4_det_m["PP-OCRv4_mobile_det"]
        V4_rec_s["PP-OCRv4_server_rec"]
        V4_rec_doc["PP-OCRv4_server_rec_doc"]
    end
    
    subgraph ["V5: PP-OCRv5 (Standard)"]
        V5_det_s["PP-OCRv5_server_det"]
        V5_rec_s["PP-OCRv5_server_rec"]
        V5_rec_m["PP-OCRv5_mobile_rec"]
    end

    subgraph ["V6: PP-OCRv6 (Latest)"]
        V6_det_med["PP-OCRv6_medium_det"]
        V6_rec_med["PP-OCRv6_medium_rec"]
        V6_langs["Supports 50+ Langs"]
    end
    
    V5_det_s -.->|"Evolution"| V6_det_med
    V5_rec_s -.->|"Performance Boost"| V6_rec_med
```

**Version Selection Criteria**:

| Version | When to Use | Model Registry Names |
|---------|-------------|---------------------|
| **PP-OCRv6** | **Default choice.** Unified support for 50+ languages (Chinese, English, Japanese, and most Latin scripts). Uses PPLCNetV4 backbone. | `PP-OCRv6_medium_det`, `PP-OCRv6_medium_rec` |
| **PP-OCRv5** | Multilingual support for 106+ languages; highest accuracy for specific non-Latin groups (Arabic, Cyrillic, Devanagari). | `PP-OCRv5_server_det`, `PP-OCRv5_server_rec`, `PP-OCRv5_mobile_rec` |
| **PP-OCRv4** | Need 15K+ character dictionary (`_doc` variant); legacy compatibility. | `PP-OCRv4_server_det`, `PP-OCRv4_server_rec_doc` |
| **PP-OCRv3** | Legacy system integration only. | `PP-OCRv3_mobile_det`, `PP-OCRv3_mobile_rec` |

**Sources**: [paddleocr/_pipelines/ocr.py:58-62](), [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md:7-8](), [tests/pipelines/test_ocr.py:145-157]()

## 3. Model Scale Selection: Server vs. Mobile

### 3.1 Scale Variant Characteristics

| Characteristic | Server Models | Mobile/Medium Models |
|---|---|---|
| **Primary Goal** | Maximum accuracy | Deployment efficiency |
| **Architecture** | Large backbones (e.g., ResNet/LCNet) | Light backbones (e.g., MobileNetV3/PPLCNetV4) |
| **Target Hardware** | NVIDIA GPU / High-end CPU | ARM / Edge Devices / Mobile |

### 3.2 Configuration Logic

The `PaddleOCR` class in `paddleocr/_pipelines/ocr.py` implements the selection logic. If `lang` and `ocr_version` are provided without specific model paths, the `_get_ocr_model_names` method resolves the appropriate registry names [paddleocr/_pipelines/ocr.py:113-121]().

**Title: Model Resolution and Parameter Forwarding**

```mermaid
graph TD
    User["User Code"] -- "PaddleOCR(lang='ch', ocr_version='PP-OCRv6')" --> Init["PaddleOCR.__init__"]
    Init -- "Calls" --> Resolve["PaddleOCR._get_ocr_model_names"]
    Resolve -- "Lookup Registry" --> Result["det: 'PP-OCRv6_medium_det'<br/>rec: 'PP-OCRv6_medium_rec'"]
    Result --> Pipeline["PaddleXPipelineWrapper"]
    
    subgraph Entities["Code Entities"]
        Init_Code["paddleocr/_pipelines/ocr.py:67"]
        Resolve_Code["paddleocr/_pipelines/ocr.py:113"]
        Wrapper_Code["paddleocr/_pipelines/base.py:PaddleXPipelineWrapper"]
    end
```

**Sources**: [paddleocr/_pipelines/ocr.py:67-121](), [tests/pipelines/test_ocr.py:90-143]()

## 4. Language Support

### 4.1 Language Coverage and Architecture

PaddleOCR supports 106+ languages in PP-OCRv5 and 50+ in the unified PP-OCRv6. The default PP-OCRv6 configuration recognizes Chinese, English, Japanese, and a wide range of Latin-based scripts.

**Title: Multilingual Model Registry Architecture**

```mermaid
graph TB
    subgraph UnifiedV6["PP-OCRv6 Unified Model"]
        V6Rec["PP-OCRv6_medium_rec"]
        V6Rec --> V6L1["Chinese / English"]
        V6Rec --> V6L2["Japanese"]
        V6Rec --> V6L3["40+ Latin Langs"]
    end
    
    subgraph SpecificV5["PP-OCRv5 Specialized Models"]
        direction LR
        KR["korean_PP-OCRv5_mobile_rec"]
        AR["arabic_PP-OCRv5_mobile_rec"]
        DEV["devanagari_PP-OCRv5_mobile_rec"]
        CYR["cyrillic_PP-OCRv5_mobile_rec"]
    end
```

**Language Groupings**:
- **Latin (`latin`)**: Covers 40+ languages including French (`fr`), German (`de`), Spanish (`es`), Italian (`it`) [configs/rec/multi_language/generate_multi_language_configs.py:46-88](). PP-OCRv6 supports all Latin languages except Pali (`pi`) [paddleocr/_pipelines/ocr.py:59-62]().
- **Arabic (`arabic`)**: Covers Arabic (`ar`), Persian (`fa`), Uyghur (`ug`), Urdu (`ur`) [configs/rec/multi_language/generate_multi_language_configs.py:89]().
- **Cyrillic (`cyrillic`)**: Covers Russian (`ru`), Bulgarian (`bg`), Ukrainian (`uk`), etc [configs/rec/multi_language/generate_multi_language_configs.py:90-108]().
- **Devanagari (`devanagari`)**: Covers Hindi (`hi`), Marathi (`mr`), Nepali (`ne`), etc [configs/rec/multi_language/generate_multi_language_configs.py:109-124]().

**Sources**: [paddleocr/_pipelines/ocr.py:58-62](), [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md:7-8](), [configs/rec/multi_language/generate_multi_language_configs.py:22-125]()

### 4.2 Language Performance

PP-OCRv5 and v6 achieve significant accuracy improvements for various language groups compared to previous versions. PP-OCRv5 shows over 30% improvement in multilingual accuracy over PP-OCRv3 [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md:8]().

| Model | Accuracy (%) | Improvement over v3 (%) |
|---|---|---|
| `korean_PP-OCRv5_mobile_rec` | 88.0 | 65.0 |
| `latin_PP-OCRv5_mobile_rec` | 84.7 | 46.8 |
| `eslav_PP-OCRv5_mobile_rec` | 81.6 | 31.4 |
| `en_PP-OCRv5_mobile_rec` | 85.25 | 11.0 |

**Sources**: [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md:141-150]()

## 5. Implementation and Configuration

### 5.1 Automatic Model Selection Logic

The `PaddleOCR` class resolves model names based on `lang` and `ocr_version`. If specific model names or directories are provided, they take precedence over the automatic selection logic [paddleocr/_pipelines/ocr.py:122-127]().

```python
# paddleocr/_pipelines/ocr.py:113-121
det_model_name, rec_model_name = self._get_ocr_model_names(
    lang, ocr_version
)
if det_model_name is None or rec_model_name is None:
    raise ValueError(
        f"No models are available for lang={repr(lang)} and ocr_version={repr(ocr_version)}."
    )
text_detection_model_name = det_model_name
text_recognition_model_name = rec_model_name
```

**Sources**: [paddleocr/_pipelines/ocr.py:113-121](), [tests/pipelines/test_ocr.py:159-179]()

### 5.2 Multi-Language Training Configuration

Training configurations for specific languages are defined in YAML files. These files specify the `character_dict_path` and model architecture.

**Common Training Parameters**:
- **Backbone**: `MobileNetV3` with scale `0.5` is common for mobile recognition [configs/rec/multi_language/rec_multi_language_lite_train.yml:41-43]().
- **Head**: `CTCHead` for recognition [configs/rec/multi_language/rec_multi_language_lite_train.yml:51]().
- **Dictionary**: Specified via `character_dict_path` [configs/rec/multi_language/rec_multi_language_lite_train.yml:18](). Dictionary files are located in `ppocr/utils/dict/` [ppocr/utils/dict/ppocrv5_el_dict.txt:1-354]().

**Sources**: [configs/rec/multi_language/rec_multi_language_lite_train.yml:1-60](), [configs/rec/multi_language/rec_en_number_lite_train.yml:35-51](), [ppocr/utils/dict/ppocrv5_el_dict.txt:1-354]()

### 5.3 Configuration Examples

**Universal Deployment (Default v6)**:
```python
from paddleocr import PaddleOCR
# Automatically selects PP-OCRv6_medium_det and PP-OCRv6_medium_rec
ocr = PaddleOCR(ocr_version="PP-OCRv6") 
```

**Specialized Language Deployment (Arabic v5)**:
```python
from paddleocr import PaddleOCR
# Automatically selects PP-OCRv5_server_det and arabic_PP-OCRv5_mobile_rec
ocr = PaddleOCR(lang="ar", ocr_version="PP-OCRv5") 
```

**Sources**: [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md:132-148](), [tests/pipelines/test_ocr.py:120-125](), [tests/pipelines/test_ocr.py:145-150]()

## 6. Multi-Language Config Generation

The script `configs/rec/multi_language/generate_multi_language_configs.py` programmatically generates training configurations for different languages based on a base template (`rec_multi_language_lite_train.yml`) [configs/rec/multi_language/generate_multi_language_configs.py:133-135]().

**Key Functions**:
- `_set_language(self, type)`: Maps a language code (e.g., `fr`) to its group (e.g., `latin`) and sets the corresponding dictionary path [configs/rec/multi_language/generate_multi_language_configs.py:186-218]().
- `merge_config(config)`: Merges command-line overrides into the global configuration object [configs/rec/multi_language/generate_multi_language_configs.py:221-247]().

**Sources**: [configs/rec/multi_language/generate_multi_language_configs.py:1-247]()

---

# Page: Python Package and API

# Python Package and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/paddleocr_vl_docker/build_pipeline.sh](deploy/paddleocr_vl_docker/build_pipeline.sh)
- [deploy/paddleocr_vl_docker/build_vlm.sh](deploy/paddleocr_vl_docker/build_vlm.sh)
- [deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml](deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml)
- [deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml](deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml)
- [docs/version3.x/paddleocr_and_paddlex.en.md](docs/version3.x/paddleocr_and_paddlex.en.md)
- [docs/version3.x/paddleocr_and_paddlex.md](docs/version3.x/paddleocr_and_paddlex.md)
- [paddleocr/__init__.py](paddleocr/__init__.py)
- [paddleocr/_cli.py](paddleocr/_cli.py)
- [paddleocr/_common_args.py](paddleocr/_common_args.py)
- [paddleocr/_constants.py](paddleocr/_constants.py)
- [paddleocr/_models/__init__.py](paddleocr/_models/__init__.py)
- [paddleocr/_models/_doc_vlm.py](paddleocr/_models/_doc_vlm.py)
- [paddleocr/_models/_text_detection.py](paddleocr/_models/_text_detection.py)
- [paddleocr/_models/base.py](paddleocr/_models/base.py)
- [paddleocr/_models/chart_parsing.py](paddleocr/_models/chart_parsing.py)
- [paddleocr/_models/doc_vlm.py](paddleocr/_models/doc_vlm.py)
- [paddleocr/_models/layout_detection.py](paddleocr/_models/layout_detection.py)
- [paddleocr/_models/seal_text_detection.py](paddleocr/_models/seal_text_detection.py)
- [paddleocr/_models/text_detection.py](paddleocr/_models/text_detection.py)
- [paddleocr/_models/text_recognition.py](paddleocr/_models/text_recognition.py)
- [paddleocr/_pipelines/base.py](paddleocr/_pipelines/base.py)
- [paddleocr/_pipelines/doc_preprocessor.py](paddleocr/_pipelines/doc_preprocessor.py)
- [paddleocr/_utils/cli.py](paddleocr/_utils/cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a high-level overview of the `paddleocr` Python package, its internal architecture, integration with PaddleX, and user-facing command-line and programmatic interfaces. As a parent page, it introduces core architectural patterns and links to specialized child pages for deep technical details.

Sources: [pyproject.toml:5-12](), [docs/version3.x/paddleocr_and_paddlex.en.md:7-11]()

---

## Package Overview

The `paddleocr` package is distributed via PyPI and provides a unified interface for OCR, document layout analysis, and text understanding tasks [pyproject.toml:6](). The package architecture is built on top of PaddleX [docs/version3.x/paddleocr_and_paddlex.en.md:9-11](), leveraging its model inference and pipeline orchestration capabilities while presenting a simplified API to users.

### Installation and Dependencies

The package requires Python 3.8+ and PaddlePaddle 3.0+ [pyproject.toml:17](), [docs/version3.x/paddleocr_and_paddlex.en.md:27-37](). PaddleX is integrated as a core dependency to provide the underlying inference engine [pyproject.toml:50](), [docs/version3.x/paddleocr_and_paddlex.en.md:9-11](). While `paddleocr` depends on `paddlex`, it utilizes PaddleX's optional dependency installation feature to ensure that only OCR-related requirements are installed, minimizing the dependency footprint [docs/version3.x/paddleocr_and_paddlex.en.md:23]().

Sources: [pyproject.toml:17-55](), [docs/version3.x/paddleocr_and_paddlex.en.md:9-23]()

---

## 3.1 Package Structure and PaddleX Integration

The `paddleocr` package implements a wrapper architecture that simplifies PaddleX's complex configuration while maintaining full compatibility. All pipeline classes inherit from `PaddleXPipelineWrapper` [paddleocr/_pipelines/base.py:54](), and individual models inherit from `PaddleXPredictorWrapper` [paddleocr/_models/base.py:20](). 

### System-to-Code Entity Map: Interface Layer
```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Entry Point<br/>'paddleocr' command<br/>paddleocr._cli:subcommand_executor"]
        PyAPI["Python API<br/>from paddleocr import *"]
    end
    
    subgraph "PaddleOCR Pipeline Classes [paddleocr._pipelines]"
        PaddleOCR["PaddleOCR<br/>General OCR Pipeline"]
        PPStructV3["PPStructureV3<br/>Document Parsing Pipeline"]
        PPChatOCR["PPChatOCRv4Doc<br/>Info Extraction Pipeline"]
    end
    
    subgraph "Base Abstraction [paddleocr._pipelines.base]"
        Wrapper["PaddleXPipelineWrapper<br/>Abstract base class"]
    end
    
    subgraph "PaddleX Integration [paddlex]"
        PXPipeline["paddlex.create_pipeline()<br/>Actual model execution"]
        PXConfig["paddlex.inference.load_pipeline_config()<br/>Nested configuration"]
    end
    
    CLI --> PaddleOCR
    CLI --> PPStructV3
    CLI --> PPChatOCR
    PyAPI --> PaddleOCR
    PyAPI --> PPStructV3
    PyAPI --> PPChatOCR
    
    PaddleOCR --> Wrapper
    PPStructV3 --> Wrapper
    PPChatOCR --> Wrapper
    
    Wrapper --> PXPipeline
    Wrapper --> PXConfig
```
Sources: [paddleocr/_pipelines/base.py:54-110](), [paddleocr/_cli.py:57-73]()

For details on configuration merging, wrapper patterns, and PaddleX plugin interactions, see [Package Structure and PaddleX Integration](#3.1).

---

## 3.2 Command-Line Interface

The command-line interface is exposed via the `paddleocr` console script configured in `pyproject.toml` [pyproject.toml:64]() and implemented via `paddleocr/_cli.py` [paddleocr/_cli.py:1-213](). It registers subparsers for all core pipelines, individual models, server management, dependency installers, and document conversion tools [paddleocr/_cli.py:57-213]().

### System-to-Code Entity Map: CLI Execution Flow
```mermaid
graph TB
    subgraph "CLI Entry [pyproject.toml]"
        ConsoleScript["console_entry()<br/>paddleocr.__main__:console_entry"]
    end
    
    subgraph "Dispatcher [paddleocr._cli]"
        RegisterPipelines["_register_pipelines()<br/>paddleocr._cli:_register_pipelines"]
        RegisterModels["_register_models()<br/>paddleocr._cli:_register_models"]
        RegisterDoc2Md["_register_doc2md_command()<br/>paddleocr._cli:_register_doc2md_command"]
    end
    
    subgraph "Execution Target"
        SubcommandExecutor["CLISubcommandExecutor<br/>paddleocr._abstract:CLISubcommandExecutor"]
    end
    
    ConsoleScript --> RegisterPipelines
    ConsoleScript --> RegisterModels
    ConsoleScript --> RegisterDoc2Md
    RegisterPipelines --> SubcommandExecutor
    RegisterModels --> SubcommandExecutor
    RegisterDoc2Md --> SubcommandExecutor
```
Sources: [pyproject.toml:63-65](), [paddleocr/_cli.py:57-183]()

For details on all subcommands, common arguments, and execution patterns, see [Command-Line Interface](#3.2).

Sources: [pyproject.toml:63-65](), [paddleocr/_cli.py:57-213]()

---

## 3.3 Python API Usage

The Python API exposes top-level classes such as `PaddleOCR`, `PPStructureV3`, `PaddleOCRVL`, and various individual model wrappers directly from the package root [paddleocr/__init__.py:17-43](). Users can instantiate pipelines with custom parameters, execute prediction methods, and handle results cleanly.

For details on instantiation patterns, prediction methods, and result handling, see [Python API Usage](#3.3).

Sources: [paddleocr/__init__.py:17-43]()

---

## 3.4 MCP Server Integration

The package supports Model Context Protocol (MCP) server deployment to bridge PaddleOCR pipelines with AI Agent frameworks, supporting multiple operational modes and protocol standards.

For details on MCP server setup and protocol support, see [MCP Server Integration](#3.4).

Sources: [pyproject.toml:17-34]()

---

## 3.5 Configuration System

PaddleOCR utilizes a YAML-based configuration system integrated with PaddleX [docs/version3.x/paddleocr_and_paddlex.en.md:58-102](). Common arguments such as hardware devices, inference engines, precision modes, and thread counts are parsed and managed through `parse_common_args` and `prepare_common_init_args` [paddleocr/_common_args.py:37-126]().

For details on YAML formats, parameter overriding, and config export/import, see [Configuration System](#3.5).

Sources: [paddleocr/_common_args.py:37-126](), [docs/version3.x/paddleocr_and_paddlex.en.md:58-102]()

---

## 3.6 LangChain and Agent Integrations

Integration with downstream agent frameworks is provided through external extension packages and built-in skill definitions, enabling seamless incorporation of OCR and document parsing into LLM tool-calling loops.

For details on the `langchain-paddleocr` package and agent skill systems, see [LangChain and Agent Integrations](#3.6).

Sources: [pyproject.toml:30-34]()

---

## 3.7 Browser SDK (PaddleOCR.js)

The `paddleocr-js` browser SDK enables client-side OCR inference directly in web browsers leveraging ONNX Runtime Web and a Web Worker execution model.

For details on browser integration, model loading, and worker models, see [Browser SDK (PaddleOCR.js)](#3.7).

Sources: [pyproject.toml:6-34]()

---

## 3.8 Office Document to Markdown Conversion

The package provides utility functions for converting office documents (`.docx`, `.pptx`, `.xlsx`, etc.) into Markdown format via `doc2md_convert` and `doc2md_supported_formats` [paddleocr/__init__.py:70-81](), backed by a modular converter registry [paddleocr/_cli.py:168-213]().

For details on supported file formats, the converter registry pattern, and PP-DocTranslation integration, see [Office Document to Markdown Conversion](#3.8).

Sources: [paddleocr/__init__.py:70-81](), [paddleocr/_cli.py:168-213]()

---

## 3.9 Official API SDKs

PaddleOCR provides cloud service integration through official client SDKs (`PaddleOCRClient` and `AsyncPaddleOCRClient`) [paddleocr/__init__.py:44-45](), supporting authentication, request payload configuration, and asynchronous job polling.

For details on client SDKs, cloud authentication, and error handling, see [Official API SDKs](#3.9).

Sources: [paddleocr/__init__.py:44-65]()

---

# Page: Package Structure and PaddleX Integration

# Package Structure and PaddleX Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/paddleocr_vl_docker/build_pipeline.sh](deploy/paddleocr_vl_docker/build_pipeline.sh)
- [deploy/paddleocr_vl_docker/build_vlm.sh](deploy/paddleocr_vl_docker/build_vlm.sh)
- [deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml](deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml)
- [deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml](deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml)
- [docs/version3.x/paddleocr_and_paddlex.en.md](docs/version3.x/paddleocr_and_paddlex.en.md)
- [docs/version3.x/paddleocr_and_paddlex.md](docs/version3.x/paddleocr_and_paddlex.md)
- [paddleocr/_common_args.py](paddleocr/_common_args.py)
- [paddleocr/_constants.py](paddleocr/_constants.py)
- [paddleocr/_models/base.py](paddleocr/_models/base.py)
- [paddleocr/_pipelines/base.py](paddleocr/_pipelines/base.py)
- [paddleocr/_pipelines/doc_preprocessor.py](paddleocr/_pipelines/doc_preprocessor.py)
- [paddleocr/_utils/cli.py](paddleocr/_utils/cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document details the internal structure of the `paddleocr` Python package, focusing on how PaddleOCR 3.x encapsulates and integrates with the PaddleX framework for inference execution, model deployment, dependency management, and configuration routing. It covers package organization, dependency groups, wrapper base classes for multi-model pipelines (`PaddleXPipelineWrapper`) and single-model predictors (`PaddleXPredictorWrapper`), recursive configuration merging systems, YAML export mechanics, and unified hardware/engine argument parsing (`parse_common_args`, `prepare_common_init_args`).

For command-line execution workflows, refer to [Command-Line Interface](3.2). For Python API usage patterns, refer to [Python API Usage](3.3). For configuration file details, refer to [Configuration System](3.5).

Sources: [pyproject.toml:49-71](), [paddleocr/_pipelines/base.py:54-110](), [paddleocr/_common_args.py:38-126]()

---

## Package Overview and Dependency Management

PaddleOCR 3.x is structured as a specialized OCR and document AI toolkit built on top of [PaddleX](https://github.com/PaddlePaddle/PaddleX) [docs/version3.x/paddleocr_and_paddlex.en.md:5-9](). Instead of duplicating low-level pre-processing, model inference, or post-processing modules, PaddleOCR utilizes a wrapper pattern that delegates core orchestration to PaddleX pipelines and predictors [docs/version3.x/paddleocr_and_paddlex.en.md:17-21]().

To maintain a lean distribution footprint, PaddleOCR leverages PaddleX's modular optional dependency system. Installing `paddleocr` installs only core OCR-related sub-dependencies, while heavy task-specific modules are isolated into optional dependency groups defined in `pyproject.toml`:

```toml
dependencies = [
    "paddlex[ocr-core]>=3.7.0,<3.8.0",
    "PyYAML>=6",
    "requests",
    "aiohttp>=3.8.0",
    "typing-extensions>=4.12",
]
```[pyproject.toml:49-55]()

Optional dependency groups include `doc-parser`, `ie`, `trans`, `doc2md`, and `all`:
- `doc-parser`: `paddlex[ocr,genai-client]>=3.7.0,<3.8.0` [pyproject.toml:67]()
- `ie`: `paddlex[ie]>=3.7.0,<3.8.0` [pyproject.toml:68]()
- `trans`: `paddlex[trans]>=3.7.0,<3.8.0` [pyproject.toml:69]()
- `doc2md`: `python-docx>=0.8.11`, `python-pptx>=0.6.21`, `openpyxl>=3.0.0`, `pylatexenc>=2.10,<3` [pyproject.toml:70]()
- `all`: Combines all extraction and translation feature flags with document serialization libraries [pyproject.toml:71]()

Sources: [pyproject.toml:49-71](), [docs/version3.x/paddleocr_and_paddlex.en.md:17-24]()

---

## Package Structure and Module Organization

The codebase inside `paddleocr/` separates public entrypoints, CLI subcommand routing, argument initialization utilities, composite multi-model pipelines, and atomic model predictors.

Diagram: Package Structure and Wrapper Delegation
```mermaid
graph TB
    subgraph PackageRoot ["paddleocr/"]
        init["__init__.py"]
        cli["_cli.py"]
        common["_common_args.py"]
        constants["_constants.py"]
        
        subgraph PipelinesDir ["_pipelines/"]
            base_p["base.py<br/>PaddleXPipelineWrapper"]
            ocr_p["paddleocr.py"]
            struct_p["pp_structurev3.py"]
        end
        
        subgraph ModelsDir ["_models/"]
            base_m["base.py<br/>PaddleXPredictorWrapper"]
            det_m["text_detection.py"]
            rec_m["text_recognition.py"]
        end
    end
    
    subgraph PaddleX ["External PaddleX Framework"]
        create_p["paddlex.create_pipeline()"]
        create_m["paddlex.create_predictor()"]
    end
    
    init --> PipelinesDir
    init --> ModelsDir
    cli --> PipelinesDir
    cli --> ModelsDir
    base_p --> create_p
    base_m --> create_m
```
Sources: [pyproject.toml:1-87](), [paddleocr/_pipelines/base.py:54-110](), [paddleocr/_common_args.py:38-126]()

| Directory / Module | Role & Description |
|--------------------|--------------------|
| `paddleocr/__init__.py` | Exposes public classes (`PaddleOCR`, `PPStructureV3`, `TextDetection`, etc.). |
| `paddleocr/_cli.py` | Registers CLI subcommands and orchestrates execution. |
| `paddleocr/_common_args.py` | Defines hardware flags, device parsing, precision settings, and engine configurations (`parse_common_args`, `prepare_common_init_args`) [paddleocr/_common_args.py:38-126](). |
| `paddleocr/_pipelines/` | Contains composite multi-model pipelines inheriting from `PaddleXPipelineWrapper` [paddleocr/_pipelines/base.py:54](). |
| `paddleocr/_models/` | Contains single-model predictors inheriting from `PaddleXPredictorWrapper` [paddleocr/_models/base.py:30](). |

Sources: [pyproject.toml:1-87](), [paddleocr/_pipelines/base.py:54-110](), [paddleocr/_common_args.py:38-126]()

---

## PaddleX Integration Architecture & Registration Mapping

PaddleOCR maintains direct name correspondence with PaddleX's pipeline registration registry. When initializing wrapper classes, PaddleOCR maps identifiers to PaddleX registration keys.

| PaddleOCR Wrapper Class | PaddleX Registration Name | Module Path |
|-------------------------|---------------------------|-------------|
| `PaddleOCR` (General OCR) | `OCR` | `paddleocr._pipelines.paddleocr` |
| `PPStructureV3` | `PP-StructureV3` | `paddleocr._pipelines.pp_structurev3` |
| `PPChatOCRv4Doc` | `PP-ChatOCRv4-doc` | `paddleocr._pipelines.pp_chatocrv4_doc` |
| `PPDocTranslation` | `PP-DocTranslation` | `paddleocr._pipelines.pp_doctranslation` |
| `TextDetection` | `PP-OCRv6_medium_det` | `paddleocr._models.text_detection` |
| `TextRecognition` | `PP-OCRv6_medium_rec` | `paddleocr._models.text_recognition` |

Sources: [docs/version3.x/paddleocr_and_paddlex.en.md:41-57](), [paddleocr/_pipelines/base.py:54-110]()

---

## Wrapper Base Classes (`PaddleXPipelineWrapper` and `PaddleXPredictorWrapper`)

PaddleOCR defines abstract base classes to encapsulate initialization complexity: `PaddleXPipelineWrapper` for multi-stage pipelines and `PaddleXPredictorWrapper` for atomic model predictors.

### 1. `PaddleXPipelineWrapper`
Located in `paddleocr/_pipelines/base.py`, this class manages configuration loading, dictionary merging, parameter overriding, and pipeline creation [paddleocr/_pipelines/base.py:54-110]().

- `__init__(self, *, paddlex_config=None, **common_args)`: Parses common arguments via `parse_common_args()`, retrieves merged configurations via `_get_merged_paddlex_config()`, and initializes the pipeline using `_create_paddlex_pipeline()` [paddleocr/_pipelines/base.py:55-67]().
- `_get_merged_paddlex_config(self)`: Loads base configurations using `load_pipeline_config()` (or user-supplied files/dicts), merges subclass overrides from `_get_paddlex_config_overrides()`, and combines them via `_merge_dicts()` [paddleocr/_pipelines/base.py:90-100]().
- `export_paddlex_config_to_yaml(self, yaml_path)`: Converts `AttrDict` structures to builtin types via `_to_builtin()` and exports them using `yaml.safe_dump()` [paddleocr/_pipelines/base.py:43-51, 74-77]().

Diagram: Pipeline Instantiation Lifecycle
```mermaid
sequenceDiagram
    participant User as User
    participant Wrapper as PaddleXPipelineWrapper
    participant Common as parse_common_args()
    participant PaddleX as paddlex.create_pipeline()
    
    User->>Wrapper: __init__(paddlex_config, **common_args)
    Wrapper->>Common: parse_common_args(common_args)
    Common-->>Wrapper: validated common_args
    Wrapper->>Wrapper: _get_merged_paddlex_config()
    Note over Wrapper: Loads YAML & merges via _merge_dicts()
    Wrapper->>Common: prepare_common_init_args(model_name, common_args)
    Common-->>Wrapper: init_kwargs (device, engine_config)
    Wrapper->>PaddleX: create_pipeline(config=merged_config, **init_kwargs)
    PaddleX-->>Wrapper: paddlex_pipeline instance
    Wrapper-->>User: Initialized Pipeline Object
```
Sources: [paddleocr/_pipelines/base.py:33-110](), [paddleocr/_common_args.py:38-126]()

### 2. `PaddleXPredictorWrapper`
Located in `paddleocr/_models/base.py`, this class provides a lightweight wrapper for individual task models.

- `__init__(self, *, model_name=None, model_dir=None, **common_args)`: Resolves default model configurations, parses common arguments, and calls `_create_paddlex_predictor()`.
- `_create_paddlex_predictor(self)`: Invokes `paddlex.create_predictor()` with parameters prepared by `prepare_common_init_args()`, catching `DependencyError` and raising a descriptive `RuntimeError`.

Sources: [paddleocr/_pipelines/base.py:54-110](), [paddleocr/_models/base.py:30-84]()

---

## Configuration Merging System

The configuration system relies on recursive dictionary merging and type normalization functions in `paddleocr/_pipelines/base.py`.

- `_merge_dicts(d1, d2)`: Recursively merges two configuration dictionaries (`d2` into `d1`). If nested keys are dictionaries, `_merge_dicts` is called recursively; otherwise, values from `d2` overwrite `d1` [paddleocr/_pipelines/base.py:33-40]().
- `_to_builtin(obj)`: Recursively converts PaddleX `AttrDict` objects and nested dictionaries/lists into standard Python builtin types for YAML serialization [paddleocr/_pipelines/base.py:43-51]().

Sources: [paddleocr/_pipelines/base.py:33-51]()

---

## Common Arguments and Inference Engine Configuration

Hardware selection, backend engines, and acceleration flags are centralized in `paddleocr/_common_args.py`.

### Argument Validation and Mapping
The `parse_common_args(kwargs, *, default_enable_hpi)` function validates parameters against `SUPPORTED_INFERENCE_ENGINE_LIST` (`paddle`, `paddle_static`, `paddle_dynamic`, `transformers`, `onnxruntime`) and `SUPPORTED_PRECISION_LIST` (`fp32`, `fp16`) [paddleocr/_common_args.py:29-74](). It maps user-facing flags like `use_tensorrt` to internal keys `use_pptrt` and `precision` to `pptrt_precision` [paddleocr/_common_args.py:71-72]().

Diagram: Argument Transformation Flow
```mermaid
graph TD
    subgraph UserInputs ["User Initialization Arguments"]
        dev["device"]
        eng["engine"]
        trt["use_tensorrt"]
        prec["precision"]
        mkln["enable_mkldnn"]
    end
    
    subgraph CommonModule ["_common_args.py"]
        parse["parse_common_args()"]
        prep["prepare_common_init_args()"]
        build["_build_paddle_static_engine_config()"]
    end
    
    subgraph EngineConfig ["PaddleX Engine Configuration"]
        run_mode["run_mode (trt_fp32, trt_fp16, paddle)"]
        cpu_cfg["mkldnn_cache_capacity, cpu_threads"]
    end
    
    dev & eng & trt & prec & mkln --> parse
    parse --> prep
    prep --> build
    build --> run_mode
    build --> cpu_cfg
```
Sources: [paddleocr/_common_args.py:38-126](), [paddleocr/_constants.py:15-22]()

### Engine Configuration Builder
`_build_paddle_static_engine_config(common_args, device_type)` generates backend-specific configuration dictionaries [paddleocr/_common_args.py:77-99]():
- **GPU Device**: If `use_pptrt` is true, configures `run_mode` as `trt_fp32` or `trt_fp16`; otherwise defaults to `"paddle"` [paddleocr/_common_args.py:79-89]().
- **CPU Device**: If `enable_mkldnn` is true, sets `mkldnn_cache_capacity` and `cpu_threads` [paddleocr/_common_args.py:90-95]().
- **CINN Compiler**: Appends `enable_cinn` settings [paddleocr/_common_args.py:98]().

Sources: [paddleocr/_common_args.py:38-126](), [paddleocr/_constants.py:15-22]()

---

## CLI Orchestration and Config Loading

The command-line interface registers pipeline and model subcommands, forwarding arguments through `PipelineCLISubcommandExecutor` [paddleocr/_pipelines/base.py:112](). 

Users can export and supply custom PaddleX YAML configurations via the `--paddlex_config` flag in both CLI and Python APIs:
```bash
paddleocr ocr --paddlex_config ocr_config.yaml -i input.jpg
```[docs/version3.x/paddleocr_and_paddlex.en.md:91]()

In Python:
```python
from paddleocr import PaddleOCR

pipeline = PaddleOCR(paddlex_config="ocr_config.yaml")
```[docs/version3.x/paddleocr_and_paddlex.en.md:101]()

Sources: [paddleocr/_pipelines/base.py:112-135](), [docs/version3.x/paddleocr_and_paddlex.en.md:58-102]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddleocr/__init__.py](paddleocr/__init__.py)
- [paddleocr/_cli.py](paddleocr/_cli.py)
- [paddleocr/_models/__init__.py](paddleocr/_models/__init__.py)
- [paddleocr/_models/_doc_vlm.py](paddleocr/_models/_doc_vlm.py)
- [paddleocr/_models/_text_detection.py](paddleocr/_models/_text_detection.py)
- [paddleocr/_models/chart_parsing.py](paddleocr/_models/chart_parsing.py)
- [paddleocr/_models/doc_vlm.py](paddleocr/_models/doc_vlm.py)
- [paddleocr/_models/layout_detection.py](paddleocr/_models/layout_detection.py)
- [paddleocr/_models/seal_text_detection.py](paddleocr/_models/seal_text_detection.py)
- [paddleocr/_models/text_detection.py](paddleocr/_models/text_detection.py)
- [paddleocr/_models/text_recognition.py](paddleocr/_models/text_recognition.py)

</details>



## Purpose and Scope

This page documents the `paddleocr` command-line interface (CLI): its entry point, available subcommands, universal and pipeline-specific arguments, implementation logic, and integration with the PaddleX configuration system. The CLI allows users to run inference on any supported pipeline (e.g., PP-OCRv6, PP-StructureV3) or individual model module directly from a shell.

The CLI serves as a high-level wrapper around the `paddlex` inference engine, providing a simplified interface for document AI tasks and unified access to the broader PaddleOCR ecosystem [docs/version3.x/paddleocr_and_paddlex.en.md:9-19]().

Sources: [docs/version3.x/paddleocr_and_paddlex.en.md:9-19]()

---

## Entry Point

The `paddleocr` executable is the primary entry point for all operations. It is defined as a console script mapping to the CLI execution logic in `paddleocr/_cli.py` [paddleocr/_cli.py:228-238]().

```python
def main():
    logger.setLevel(logging.INFO)
    warnings.filterwarnings("default", category=CLIDeprecationWarning)
    parser = _get_parser()
    args = parser.parse_args()
    if args.subcommand is None:
        parser.print_usage(sys.stderr)
        sys.exit(2)
    _execute(args)
```
[paddleocr/_cli.py:228-238]()

The `_get_parser` function initializes an `argparse.ArgumentParser` and populates it by iterating through registered pipeline and model classes, each of which contributes its own subparser via a `CLISubcommandExecutor` [paddleocr/_cli.py:57-94]().

Sources: [paddleocr/_cli.py:57-94](), [paddleocr/_cli.py:228-238]()

---

## CLI Architecture

The CLI uses a modular registration system. Every pipeline and model class provides a `get_cli_subcommand_executor()` method that returns an instance of a subcommand executor (e.g., `DocVLMSubcommandExecutor` [paddleocr/_models/doc_vlm.py:28-29]()). This executor is responsible for adding specific arguments to the subparser and defining the execution logic.

### CLI Dispatch and Execution Flow
```mermaid
flowchart TD
    A["CLIInvocation"] --> B["main"]
    B --> C["_get_parser"]
    C --> D["SubcommandExecutor"]
    
    subgraph PipelineRegistration ["Pipeline Registration (_register_pipelines)"]
        P1["PaddleOCR"]
        P2["PPStructureV3"]
        P3["PPDocTranslation"]
        P4["DocUnderstanding"]
        P5["PaddleOCRVL"]
    end
    
    subgraph ModelRegistration ["Model Registration (_register_models)"]
        M1["TextDetection"]
        M2["TextRecognition"]
        M3["DocVLM"]
        M4["LayoutDetection"]
    end

    D --> P1
    D --> P2
    D --> P3
    D --> P4
    D --> P5
    D --> M1
    D --> M2
    D --> M3
    D --> M4
```
[paddleocr/_cli.py:57-94]()

Sources: [paddleocr/_cli.py:57-94](), [paddleocr/_models/doc_vlm.py:28-32](), [paddleocr/_models/text_detection.py:30-31]()

---

## Subcommand Reference

### CLI Subcommands Mapped to Code Entities
```mermaid
flowchart LR
    subgraph CLI_Subcommand ["CLI Subcommand Name"]
        S1["ocr"]
        S2["pp_structurev3"]
        S3["doc_vlm"]
        S4["text_detection"]
        S5["text_recognition"]
        S6["layout_detection"]
        S7["doc_parser"]
        S8["paddleocr_vl"]
        S9["doc_preprocessor"]
        S10["formula_recognition"]
    end

    subgraph Implementation_Entity ["Implementation Entity"]
        C1["PaddleOCR"]
        C2["PPStructureV3"]
        C3["DocVLM"]
        C4["TextDetection"]
        C5["TextRecognition"]
        C6["LayoutDetection"]
        C7["DocUnderstanding"]
        C8["PaddleOCRVL"]
        C9["DocPreprocessor"]
        C10["FormulaRecognitionPipeline"]
    end

    S1 --- C1
    S2 --- C2
    S3 --- C3
    S4 --- C4
    S5 --- C5
    S6 --- C6
    S7 --- C7
    S8 --- C8
    S9 --- C9
    S10 --- C10
```
[paddleocr/_cli.py:58-69](), [paddleocr/_cli.py:76-90]()

### Common Arguments
Most subcommands share a set of universal arguments that control hardware acceleration, precision, and model selection. These are added via `add_common_cli_opts` [paddleocr/_common_args.py:129-188]().

| Argument | Type | Description |
|---|---|---|
| `-i`, `--input` | `str` | Path to input image, PDF, or directory. |
| `--device` | `str` | Device for inference (e.g., `cpu`, `gpu:0`, `npu`). [paddleocr/_common_args.py:134-139]() |
| `--engine` | `str` | Inference engine (`paddle`, `paddle_static`, `paddle_dynamic`, `transformers`, `onnxruntime`). [paddleocr/_common_args.py:29-35]() |
| `--enable_hpi` | `bool` | Enable high performance inference via PaddleX plugins. [paddleocr/_common_args.py:147-151]() |
| `--use_tensorrt` | `bool` | Whether to use Paddle Inference TensorRT subgraph engine. [paddleocr/_common_args.py:153-157]() |
| `--precision` | `str` | Precision mode (`fp32`, `fp16`). [paddleocr/_common_args.py:159-164]() |
| `--enable_mkldnn`| `bool` | Enable MKL-DNN acceleration for CPU. [paddleocr/_common_args.py:166-170]() |
| `--cpu_threads` | `int` | Number of threads for CPU inference. [paddleocr/_common_args.py:178-182]() |
| `--enable_cinn` | `bool` | Whether to use the CINN compiler (Paddle 3.0 feature). [paddleocr/_common_args.py:184-188]() |
| `--paddlex_config` | `str` | Path to a PaddleX YAML configuration file. [paddleocr/_pipelines/base.py:127-130]() |

Sources: [paddleocr/_common_args.py:29-188](), [paddleocr/_pipelines/base.py:127-130](), [paddleocr/_cli.py:58-90]()

---

## Utility Commands

### Dependency Installation
The CLI provides shortcuts to install specialized PaddleX plugins required for high-performance inference or serving:
*   `install_hpi_deps`: Installs High Performance Inference dependencies for specific hardware (`cpu`, `gpu`, `npu`) [paddleocr/_cli.py:96-108]().
*   `install_genai_server_deps`: Installs backends for VLM serving (`vllm`, `sglang`, `fastdeploy`) [paddleocr/_cli.py:110-124]().

### `genai_server` — VLM Serving
Starts an OpenAI-compatible HTTP server for Vision-Language Models. This command checks for the `paddlex.inference.genai.server` plugin and runs the server [paddleocr/_cli.py:126-166]().

```bash
paddleocr genai_server --model_name PP-DocBee2-3B --host 0.0.0.0 --port 8080 --backend vllm
```
[paddleocr/_cli.py:146-147]()

### `doc2md` — Document Conversion
Converts office documents (Word, Excel, PPT) to Markdown format using the `_doc2md` module [paddleocr/_cli.py:168-207](). This command supports filtering elements like drawings or headers/footers via arguments [paddleocr/_cli.py:191-199]().

```bash
# Basic conversion
paddleocr doc2md --input example.docx --output ./output/

# List supported formats
paddleocr doc2md --formats
```
[paddleocr/_cli.py:172-181](), [paddleocr/_cli.py:183-202]()

Sources: [paddleocr/_cli.py:96-207](), [paddleocr/__init__.py:70-81]()

---

## Pipeline and Model Subcommands

### `ocr` (PP-OCRv6/v5)
The primary command for universal text extraction, combining detection and recognition. It is implemented by the `PaddleOCR` pipeline class [paddleocr/_cli.py:62](). It uses PaddleX's `OCR` pipeline registration name [docs/version3.x/paddleocr_and_paddlex.en.md:45]().

### `pp_structurev3` (Document Parsing)
Used for complex layout analysis, converting images/PDFs into structured Markdown/JSON. Implemented by the `PPStructureV3` pipeline class [paddleocr/_cli.py:66](). It supports a layout-first strategy to recover document reading order [docs/version3.x/paddleocr_and_paddlex.en.md:46]().

### `doc_vlm` (Vision-Language Model)
Direct interface to the `DocVLM` module for visual question answering. It requires a JSON-like input string containing the image and the query [paddleocr/_models/doc_vlm.py:42-45]().
```bash
paddleocr doc_vlm --input '{"image": "demo.png", "query": "Recognize this table"}'
```
[paddleocr/_models/doc_vlm.py:44-45]()

### `text_detection` and `text_recognition`
Standalone commands for individual modules [paddleocr/_cli.py:86](), [paddleocr/_cli.py:89]().
```bash
# Text Detection (Default: PP-OCRv6_medium_det)
paddleocr text_detection -i ./img.png --engine paddle

# Text Recognition
paddleocr text_recognition -i ./crop.png --engine paddle
```
[paddleocr/_models/text_detection.py:26-27](), [paddleocr/_models/text_detection.py:45-47](), [paddleocr/_cli.py:89]()

Sources: [paddleocr/_cli.py:62](), [paddleocr/_cli.py:66](), [paddleocr/_cli.py:86](), [paddleocr/_cli.py:89](), [paddleocr/_models/doc_vlm.py:42-45](), [paddleocr/_models/text_detection.py:26-47]()

---

## Implementation and Data Flow

Subcommands are implemented using a wrapper pattern. CLI arguments are parsed, mapped to the corresponding wrapper class, and executed via a simple inference helper.

### CLI to Predictor Data Flow
```mermaid
flowchart LR
    A["CLIArguments"] --> B["SubcommandExecutor"]
    B --> C["perform_simple_inference"]
    C --> D["PaddleXPredictorWrapper"]
    D --> E["PaddlePredictor"]
```
[paddleocr/_models/text_detection.py:45-47](), [paddleocr/_models/base.py:20]()

1. **Subcommand Dispatch**: The `main` function identifies the subcommand and calls its associated executor [paddleocr/_cli.py:238]().
2. **Argument Extraction**: The `get_subcommand_args` utility extracts relevant parameters from the `argparse.Namespace` [paddleocr/_models/text_detection.py:46]().
3. **Inference Execution**: `perform_simple_inference` instantiates the wrapper class (e.g., `TextDetection`) and executes the underlying PaddleX predictor [paddleocr/_models/text_detection.py:47]().
4. **Configuration Merging**: For pipelines, `_get_merged_paddlex_config` merges default PaddleX configurations with CLI overrides or user-provided YAML via `--paddlex_config` [paddleocr/_pipelines/base.py:90-100]().

Sources: [paddleocr/_cli.py:228-238](), [paddleocr/_models/text_detection.py:45-47](), [paddleocr/_pipelines/base.py:90-100](), [paddleocr/_common_args.py:38-74](), [docs/version3.x/paddleocr_and_paddlex.en.md:86-93]()

---

# Page: Python API Usage

# Python API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/rec/PP-OCRv5/multi_language/arabic_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/arabic_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/cyrillic_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/cyrillic_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/devanagari_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/devanagari_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/ta_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/ta_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/te_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/te_PP-OCRv5_mobile_rec.yaml)
- [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md](docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md)
- [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.md](docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.md)
- [paddleocr/_pipelines/_patch_layout_parsing.py](paddleocr/_pipelines/_patch_layout_parsing.py)
- [paddleocr/_pipelines/formula_recognition.py](paddleocr/_pipelines/formula_recognition.py)
- [paddleocr/_pipelines/ocr.py](paddleocr/_pipelines/ocr.py)
- [paddleocr/_pipelines/pp_chatocrv4_doc.py](paddleocr/_pipelines/pp_chatocrv4_doc.py)
- [paddleocr/_pipelines/pp_doctranslation.py](paddleocr/_pipelines/pp_doctranslation.py)
- [paddleocr/_pipelines/pp_structurev3.py](paddleocr/_pipelines/pp_structurev3.py)
- [paddleocr/_pipelines/seal_recognition.py](paddleocr/_pipelines/seal_recognition.py)
- [paddleocr/_pipelines/table_recognition_v2.py](paddleocr/_pipelines/table_recognition_v2.py)
- [ppocr/utils/dict/ppocrv5_latin_dict.txt](ppocr/utils/dict/ppocrv5_latin_dict.txt)
- [tests/pipelines/test_ocr.py](tests/pipelines/test_ocr.py)

</details>



This document provides technical documentation for PaddleOCR's Python API, detailing the primary classes, instantiation patterns, prediction methods, and result handling for all major pipelines (PP-OCRv6, PP-StructureV3, PP-ChatOCRv4, etc.).

## 1. Python API Architecture and Wrapper Pattern

The PaddleOCR Python API is structured into two layers: pipeline-level APIs for end-to-end tasks and module-level APIs for fine-grained control. All components are built on top of the PaddleX infrastructure, utilizing a wrapper pattern (`PaddleXPipelineWrapper`) to expose high-level OCR capabilities [docs/version3.x/paddleocr_and_paddlex.en.md:17-21](). This architecture ensures that PaddleOCR 3.x remains consistent with the PaddleX ecosystem while maintaining a simplified, backward-compatible interface for OCR-specific tasks [paddleocr/_pipelines/ocr.py:65-66]().

**PaddleOCR Python API Entity Mapping**

```mermaid
graph TB
    subgraph "Python_API_Space"
        direction BT
        PaddleOCR["class PaddleOCR"]
        PPStructureV3["class PPStructureV3"]
        PPChatOCRv4Doc["class PPChatOCRv4Doc"]
        TableRecognitionPipelineV2["class TableRecognitionPipelineV2"]
        SealRecognition["class SealRecognition"]
        FormulaRecognitionPipeline["class FormulaRecognitionPipeline"]
        PPDocTranslation["class PPDocTranslation"]
    end
    
    subgraph "PaddleX_Pipeline_Space"
        direction BT
        OCR_Pipe["Pipeline: 'OCR'"]
        PPS_Pipe["Pipeline: 'PP-StructureV3'"]
        Chat_Pipe["Pipeline: 'PP-ChatOCRv4-doc'"]
        Table_Pipe["Pipeline: 'table_recognition_v2'"]
        Seal_Pipe["Pipeline: 'seal_recognition'"]
        Formula_Pipe["Pipeline: 'formula_recognition'"]
        Trans_Pipe["Pipeline: 'PP-DocTranslation'"]
    end
    
    PaddleOCR --> OCR_Pipe
    PPStructureV3 --> PPS_Pipe
    PPChatOCRv4Doc --> Chat_Pipe
    TableRecognitionPipelineV2 --> Table_Pipe
    SealRecognition --> Seal_Pipe
    FormulaRecognitionPipeline --> Formula_Pipe
    PPDocTranslation --> Trans_Pipe
```

Sources: [paddleocr/_pipelines/ocr.py:66-66](), [paddleocr/_pipelines/pp_chatocrv4_doc.py:23-23](), [paddleocr/_pipelines/pp_doctranslation.py:24-24](), [paddleocr/_pipelines/table_recognition_v2.py:25-25](), [paddleocr/_pipelines/seal_recognition.py:25-80](), [paddleocr/_pipelines/formula_recognition.py:25-48](), [docs/version3.x/paddleocr_and_paddlex.en.md:17-21]()

---

## 2. Core Pipeline Classes and Instantiation Patterns

### 2.1 PaddleOCR (General OCR Pipeline)
The `PaddleOCR` class in `paddleocr._pipelines.ocr` implements the universal OCR pipeline [paddleocr/_pipelines/ocr.py:66-66](). In PaddleOCR 3.x, it defaults to the **PP-OCRv6** system for supported languages (`ch`, `chinese_cht`, `en`, `japan`, and Latin variants), utilizing `PP-OCRv6_medium_det` and `PP-OCRv6_medium_rec` models [paddleocr/_pipelines/ocr.py:58-62](), [tests/pipelines/test_ocr.py:145-157]().

**Instantiation and Prediction Example**
```python
from paddleocr import PaddleOCR

# Instantiation with automatic model selection based on lang and ocr_version
ocr = PaddleOCR(
    lang="ch", 
    ocr_version="PP-OCRv6",
    use_textline_orientation=True
)

# Inference (returns a list of result objects)
result = ocr.predict("./image.png")
for res in result:
    res.print()
    res.save_to_img("output_dir")
    res.save_to_json("output_dir")
```

**Key Parameters for `PaddleOCR`**:
- `lang`: Specifies the target language (e.g., `ch`, `en`, `fr`, `ar`) [paddleocr/_pipelines/ocr.py:93-93]().
- `ocr_version`: Selects the algorithm generation, supporting `PP-OCRv3`, `PP-OCRv4`, `PP-OCRv5`, and `PP-OCRv6` [paddleocr/_pipelines/ocr.py:58-58], [paddleocr/_pipelines/ocr.py:94-94]().
- `use_doc_orientation_classify`: Boolean toggle for document-level orientation correction [paddleocr/_pipelines/ocr.py:81-81]().
- `use_doc_unwarping`: Boolean toggle for document perspective correction [paddleocr/_pipelines/ocr.py:82-82]().
- `use_textline_orientation`: Boolean toggle for text line direction classification [paddleocr/_pipelines/ocr.py:83-83]().

Sources: [paddleocr/_pipelines/ocr.py:66-154](), [tests/pipelines/test_ocr.py:90-143]()

### 2.2 Specialized Document Pipelines
PaddleOCR provides dedicated wrapper classes for complex document intelligence tasks:
- **`PPStructureV3`**: Document layout analysis, reading order recovery, and structure parsing [paddleocr/_pipelines/pp_structurev3.py:31-102]().
- **`PPChatOCRv4Doc`**: Hybrid pipeline integrating OCR, vector retrieval (`save_vector`, `load_vector`), and Large Language Models [paddleocr/_pipelines/pp_chatocrv4_doc.py:23-94]().
- **`PPDocTranslation`**: End-to-end document translation maintaining original layout formatting via Markdown workflows [paddleocr/_pipelines/pp_doctranslation.py:24-102]().
- **`TableRecognitionPipelineV2`**: Advanced table extraction handling wired/wireless grids and cell coordinate detection [paddleocr/_pipelines/table_recognition_v2.py:25-60]().
- **`SealRecognition`**: Specialized pipeline for official seal detection and curved text recognition [paddleocr/_pipelines/seal_recognition.py:25-80]().
- **`FormulaRecognitionPipeline`**: Mathematical formula parser backed by layout detection and specialized recognition heads [paddleocr/_pipelines/formula_recognition.py:25-48]().

Sources: [paddleocr/_pipelines/pp_chatocrv4_doc.py:23-102](), [paddleocr/_pipelines/pp_doctranslation.py:24-102](), [paddleocr/_pipelines/table_recognition_v2.py:25-60](), [paddleocr/_pipelines/seal_recognition.py:25-80](), [paddleocr/_pipelines/formula_recognition.py:25-48]()

---

## 3. Configuration System and Parameter Overrides

Pipelines accept explicit keyword arguments during `__init__`, which are mapped to underlying PaddleX config overrides via `_get_paddlex_config_overrides()` or structured dictionary builders [paddleocr/_pipelines/seal_recognition.py:171-177](), [paddleocr/_pipelines/formula_recognition.py:120-176]().

```mermaid
graph LR
    subgraph "User_API_Invocation"
        UserParams["PaddleOCR(lang='fr', use_textline_orientation=False)"]
    end
    
    subgraph "Wrapper_Layer"
        Wrapper["PaddleXPipelineWrapper._get_paddlex_config_overrides"]
    end
    
    subgraph "Configuration_Space"
        ConfigDict["Structured_YAML_Config"]
    end
    
    UserParams --> Wrapper --> ConfigDict
```

Sources: [paddleocr/_pipelines/base.py:55-67](), [paddleocr/_pipelines/formula_recognition.py:120-176]()

---

## 4. Prediction Methods and Result Handling

All pipeline wrappers expose standard execution methods:
- `predict(input, **kwargs)`: Executes pipeline inference synchronously and returns a list of result objects [tests/pipelines/test_ocr.py:40-48]().
- `predict_iter(input, **kwargs)`: Generator-based inference for streaming large batches or multi-page documents [paddleocr/_pipelines/table_recognition_v2.py:72-117]().
- `visual_predict(input, **kwargs)`: Performs inference while returning or rendering visual overlay outputs [paddleocr/_pipelines/pp_chatocrv4_doc.py:157-186]().

### 4.1 Result Object Methods
Result containers returned by `predict()` support uniform export and inspection interfaces:
- `res.print()`: Prints structured text and layout dicts to standard output [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md:145-145]().
- `res.save_to_json(save_path)`: Serializes prediction fields (`dt_polys`, `rec_texts`, `rec_scores`) into JSON format [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md:147-147]().
- `res.save_to_img(save_path)`: Renders bounding boxes and overlays onto the input image [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md:146-146]().

Sources: [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md:132-148](), [tests/pipelines/test_ocr.py:40-57]()

---

## 5. Natural Language Task to Code Entity Mapping

The following diagram maps high-level user intents to specific Python pipeline classes and default configuration parameters within the codebase.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        GenOCR["General Text Recognition"]
        DocParse["Document Structure Parsing"]
        ChatDoc["Intelligent Document QA"]
        TableExt["Table Extraction"]
    end
    
    subgraph "Code_Entity_Space"
        ClassOCR["class PaddleOCR"]
        ClassPPS["class PPStructureV3"]
        ClassChat["class PPChatOCRv4Doc"]
        ClassTable["class TableRecognitionPipelineV2"]
    end
    
    GenOCR --> ClassOCR
    DocParse --> ClassPPS
    ChatDoc --> ClassChat
    TableExt --> ClassTable
    
    ClassOCR -- "uses" --> DefaultDet["'PP-OCRv6_medium_det'"]
    ClassPPS -- "uses" --> DefaultLayout["'PP-DocLayoutV3'"]
    ClassChat -- "uses" --> DefaultVector["retriever_config"]
    ClassTable -- "uses" --> DefaultTable["'table_recognition_v2'"]
```

Sources: [paddleocr/_pipelines/ocr.py:66-66](), [paddleocr/_pipelines/pp_structurev3.py:31-31](), [paddleocr/_pipelines/pp_chatocrv4_doc.py:23-23](), [paddleocr/_pipelines/table_recognition_v2.py:25-25](), [tests/pipelines/test_ocr.py:149-149]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [configs/rec/rec_r31_robustscanner.yml](configs/rec/rec_r31_robustscanner.yml)
- [mcp_server/README.md](mcp_server/README.md)
- [mcp_server/README_en.md](mcp_server/README_en.md)
- [mcp_server/paddleocr_mcp/__init__.py](mcp_server/paddleocr_mcp/__init__.py)
- [mcp_server/paddleocr_mcp/__main__.py](mcp_server/paddleocr_mcp/__main__.py)
- [mcp_server/paddleocr_mcp/py.typed](mcp_server/paddleocr_mcp/py.typed)
- [mcp_server/pyproject.toml](mcp_server/pyproject.toml)
- [test_tipc/configs/rec_r31_robustscanner/rec_r31_robustscanner.yml](test_tipc/configs/rec_r31_robustscanner/rec_r31_robustscanner.yml)

</details>



This page explains the implementation, deployment, and protocol support of the `paddleocr-mcp` package (`mcp_server/`), which exposes PaddleOCR pipeline capabilities as Model Context Protocol (MCP) tools for AI Agent applications such as Claude for Desktop, VS Code, and other LLM-powered environments.

---

## 1. Package Structure and Dependencies

The `paddleocr-mcp` package is independently configured and managed via `mcp_server/pyproject.toml` `[mcp_server/pyproject.toml:1-31]`. It relies on core libraries including `mcp>=1.5.0`, `fastmcp>=2.0.0`, and `paddleocr>=3.7.0` `[mcp_server/pyproject.toml:9-18]`. 

The project defines several optional dependency groups to support different operational environments:
- **`local`**: Installs document parsing extensions via `paddleocr[doc-parser]>=3.7.0` `[mcp_server/pyproject.toml:20-23]`.
- **`local-cpu`**: Installs CPU-bound execution requirements including `paddlepaddle>=3.2.1` `[mcp_server/pyproject.toml:24-27]`.

The command-line script entry point is registered under `[project.scripts]`, mapping `paddleocr_mcp` to `paddleocr_mcp.__main__:main` `[mcp_server/pyproject.toml:29-30]`.

Sources: `[mcp_server/pyproject.toml:1-30]()`

---

## 2. System Architecture and Component Data Flow

The MCP server acts as an integration bridge between Natural Language Space (LLM prompts) and Code Entity Space (PaddleOCR inference engines). The entry point function `_parse_args()` and `_create_inference_from_args()` initialize the underlying models and register them with `FastMCP` `[mcp_server/paddleocr_mcp/__main__.py:32-46]`, `[mcp_server/paddleocr_mcp/__main__.py:184-191]`.

**Diagram: MCP Server Architecture and Code Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLMAgentHost"]
    end

    subgraph "CodeEntitySpace_MCPServer"
        B["paddleocr_mcp.__main__:main"]
        C["fastmcp:FastMCP"]
        D["paddleocr_mcp.inference:create_inference"]
        E["paddleocr_mcp.tasks:create_task"]
        F["paddleocr_mcp.providers:InferenceProvider"]
    end

    subgraph "CodeEntitySpace_Execution"
        G["LocalInference"]
        H["AiStudioInference"]
        I["QianfanInference"]
        J["SelfHostedInference"]
    end

    A -- "stdio/HTTPProtocol" --> C
    B --> D
    B --> E
    B --> F
    D --> G
    D --> H
    D --> I
    D --> J
```
Sources: `[mcp_server/paddleocr_mcp/__main__.py:24-30]`, `[mcp_server/paddleocr_mcp/__main__.py:32-46]()`

---

## 3. Operational Modes and Provider Backends

The server supports multiple operational modes determined by the `--ppocr_source` argument or the `PADDLEOCR_MCP_PPOCR_SOURCE` environment variable `[mcp_server/paddleocr_mcp/__main__.py:42-46]`. The validation function `_validate_args()` enforces environment constraints for each provider before execution starts `[mcp_server/paddleocr_mcp/__main__.py:144-182]`.

| Operational Mode | `ppocr_source` Value | Required Configuration / Token |
|---|---|---|
| **Local Inference** | `local` | Local `paddlepaddle` and `paddleocr` installation |
| **Official Service** | `aistudio` | `PADDLEOCR_MCP_AISTUDIO_ACCESS_TOKEN` `[mcp_server/paddleocr_mcp/__main__.py:101-104]` |
| **Cloud Platform** | `qianfan` | `PADDLEOCR_MCP_QIANFAN_API_KEY` `[mcp_server/paddleocr_mcp/__main__.py:106-109]` |
| **Self-Hosted** | `self_hosted` | `PADDLEOCR_MCP_SELF_HOSTED_BASE_URL` `[mcp_server/paddleocr_mcp/__main__.py:95-99]` |

If `aistudio` is selected without a valid access token, `_validate_args()` aborts execution with exit code `2` and writes an error to `sys.stderr` `[mcp_server/paddleocr_mcp/__main__.py:153-161]`. Similar checks exist for `qianfan` (`[mcp_server/paddleocr_mcp/__main__.py:162-170]`) and `self_hosted` (`[mcp_server/paddleocr_mcp/__main__.py:171-181]`).

Sources: `[mcp_server/paddleocr_mcp/__main__.py:42-46]`, `[mcp_server/paddleocr_mcp/__main__.py:144-182]()`

---

## 4. Transport Protocols and Command-Line Interface

The server supports two transport protocols configured via command-line arguments:
1. **`stdio` (Default)**: Standard input/output transport suitable for local process spawning by desktop MCP clients.
2. **Streamable HTTP**: Enabled via the `--http` flag, binding to a specified host (`--host`, default `127.0.0.1`) and port (`--port`, default `8000`) `[mcp_server/paddleocr_mcp/__main__.py:49-63]`.

The CLI argument parser `_parse_args()` manages operational parameters such as `--model`, `--pipeline_config`, `--device`, and various API timeout configurations (`--http-timeout`, `--aistudio-request-timeout`, `--aistudio-poll-timeout`) `[mcp_server/paddleocr_mcp/__main__.py:32-141]`.

**Diagram: Transport and Protocol Flow**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Client["MCPClient"]
    end

    subgraph "CodeEntitySpace_Transport"
        Parser["paddleocr_mcp.__main__:_parse_args"]
        Validator["paddleocr_mcp.__main__:_validate_args"]
        HTTPMode["Streamable_HTTP"]
        StdioMode["Stdio_Transport"]
    end

    Client -- "HTTP Requests" --> HTTPMode
    Client -- "Stdio Streams" --> StdioMode
    HTTPMode --> Parser
    StdioMode --> Parser
    Parser --> Validator
```
Sources: `[mcp_server/paddleocr_mcp/__main__.py:32-63]`, `[mcp_server/paddleocr_mcp/__main__.py:144-152]`, `[mcp_server/paddleocr_mcp/__main__.py:184-191]()`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/det/ch_ppocr_v2.0/ch_det_mv3_db_v2.0.yml](configs/det/ch_ppocr_v2.0/ch_det_mv3_db_v2.0.yml)
- [configs/det/ch_ppocr_v2.0/ch_det_res18_db_v2.0.yml](configs/det/ch_ppocr_v2.0/ch_det_res18_db_v2.0.yml)
- [configs/det/det_mv3_db.yml](configs/det/det_mv3_db.yml)
- [configs/det/det_mv3_east.yml](configs/det/det_mv3_east.yml)
- [configs/det/det_r50_vd_db.yml](configs/det/det_r50_vd_db.yml)
- [configs/det/det_r50_vd_east.yml](configs/det/det_r50_vd_east.yml)
- [configs/det/det_r50_vd_sast_icdar15.yml](configs/det/det_r50_vd_sast_icdar15.yml)
- [configs/det/det_r50_vd_sast_totaltext.yml](configs/det/det_r50_vd_sast_totaltext.yml)
- [deploy/paddleocr_vl_docker/build_pipeline.sh](deploy/paddleocr_vl_docker/build_pipeline.sh)
- [deploy/paddleocr_vl_docker/build_vlm.sh](deploy/paddleocr_vl_docker/build_vlm.sh)
- [deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml](deploy/paddleocr_vl_docker/pipeline_config_fastdeploy.yaml)
- [deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml](deploy/paddleocr_vl_docker/pipeline_config_vllm.yaml)
- [docs/version3.x/paddleocr_and_paddlex.en.md](docs/version3.x/paddleocr_and_paddlex.en.md)
- [docs/version3.x/paddleocr_and_paddlex.md](docs/version3.x/paddleocr_and_paddlex.md)
- [paddleocr/_common_args.py](paddleocr/_common_args.py)
- [paddleocr/_constants.py](paddleocr/_constants.py)
- [paddleocr/_models/base.py](paddleocr/_models/base.py)
- [paddleocr/_pipelines/base.py](paddleocr/_pipelines/base.py)
- [paddleocr/_pipelines/doc_preprocessor.py](paddleocr/_pipelines/doc_preprocessor.py)
- [paddleocr/_utils/cli.py](paddleocr/_utils/cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



PaddleOCR utilizes a unified configuration system across inference and training workflows. For inference, PaddleOCR delegates underlying execution, pre/post-processing, and multi-model composition to the PaddleX ecosystem while providing streamlined Python APIs and Command-Line Interfaces (CLI). For training, PaddleOCR employs a structured YAML configuration schema that defines the end-to-end model architecture, loss functions, optimizers, and data augmentation pipelines.

---

## 1. Overview and Configuration Tiers

Inference configuration in PaddleOCR operates across two distinct tiers to accommodate both rapid prototyping and advanced deployment tuning:

| Tier | Mechanism | Target Audience & Scope |
|---|---|---|
| **Simple Parameters** | Named arguments in the Python API (e.g., `device`, `engine`) or CLI flags defined in `add_common_cli_opts` [paddleocr/_common_args.py:129-188](). | Standard users requiring basic hardware or engine selection. |
| **PaddleX YAML Config** | Hierarchical YAML files exported via `export_paddlex_config_to_yaml` or imported via `paddlex_config` [docs/version3.x/paddleocr_and_paddlex.en.md:58-102](). | Advanced developers requiring fine-grained tuning of sub-modules, batch sizes, and hardware engine parameters. |

Sources: [docs/version3.x/paddleocr_and_paddlex.en.md:7-21](), [paddleocr/_common_args.py:129-188]()

---

## 2. Inference Configuration Architecture & Data Flow

The configuration architecture translates user inputs from CLI arguments, Python keyword arguments, or YAML configuration files into structured initialization dictionaries and execution engines. 

The diagram below bridges natural language concepts to the underlying code entities in `paddleocr/_common_args.py` and `paddleocr/_pipelines/base.py`:

**Diagram: Inference Configuration and Initialization Flow**
```mermaid
graph TD
    CLI["CLI Arguments (--device / --engine)"] --> PCA["parse_common_args() [paddleocr/_common_args.py:38-74]"]
    API["Python API kwargs"] --> PCA
    YAML_FILE["PaddleX YAML Config (--paddlex_config)"] --> WRAPPER["PaddleXPipelineWrapper [paddleocr/_pipelines/base.py:54-110]"]

    PCA --> PCIA["prepare_common_init_args() [paddleocr/_common_args.py:102-126]"]
    PCIA --> BSEC["_build_paddle_static_engine_config() [paddleocr/_common_args.py:77-99]"]
    
    PCIA --> WRAPPER
    BSEC --> ENGINE["Inference Engine Config"]
    
    WRAPPER --> MERGE["_get_merged_paddlex_config() [paddleocr/_pipelines/base.py:90-101]"]
    MERGE --> CREATE["_create_paddlex_pipeline() [paddleocr/_pipelines/base.py:102-110]"]
    CREATE --> PADDLEX_PIPE["paddlex.create_pipeline()"]
```
Sources: [paddleocr/_common_args.py:38-126](), [paddleocr/_pipelines/base.py:54-110](), [docs/version3.x/paddleocr_and_paddlex.en.md:58-102]()

---

## 3. Common Argument Parsing & Parameter Override Mechanisms

Common inference arguments are validated and normalized by `parse_common_args` and `prepare_common_init_args` in `paddleocr/_common_args.py`.

### Supported Common Arguments
- `device`: Target inference device (e.g., `cpu`, `gpu`, `npu`, `gpu:0`) [paddleocr/_common_args.py:129-139]().
- `engine`: Inference engine backend chosen from `SUPPORTED_INFERENCE_ENGINE_LIST` (`paddle`, `paddle_static`, `paddle_dynamic`, `transformers`, `onnxruntime`) [paddleocr/_common_args.py:29-35]().
- `enable_hpi`: High Performance Inference toggle [paddleocr/_common_args.py:147-151]().
- `use_tensorrt`: Controls TensorRT subgraph acceleration (`use_pptrt`) [paddleocr/_common_args.py:153-157]().
- `precision`: Precision mode (`fp32`, `fp16`) mapped to `pptrt_precision` [paddleocr/_common_args.py:159-170]().
- `enable_mkldnn`: MKL-DNN acceleration toggle for CPU inference [paddleocr/_common_args.py:166-170]().
- `cpu_threads`: Thread count allocated for CPU inference operations [paddleocr/_common_args.py:178-182]().

**Diagram: Parameter Processing and Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    NL_DEV["DeviceSelection"]
    NL_ENG["EngineBackend"]
    NL_PREC["PrecisionMode"]
    end

    subgraph "CodeEntitySpace"
    PCA["parse_common_args() [paddleocr/_common_args.py:38-74]"]
    BSEC["_build_paddle_static_engine_config() [paddleocr/_common_args.py:77-99]"]
    PCIA["prepare_common_init_args() [paddleocr/_common_args.py:102-126]"]
    end

    NL_DEV --> PCA
    NL_ENG --> PCA
    NL_PREC --> PCA
    PCA --> PCIA
    PCIA --> BSEC
```
Sources: [paddleocr/_common_args.py:29-188]()

---

## 4. PaddleX Config Export, Import, and Merging

PaddleOCR pipelines inherit from `PaddleXPipelineWrapper` [paddleocr/_pipelines/base.py:54-110](). This base class handles configuration merging via `_merge_dicts` [paddleocr/_pipelines/base.py:33-40]() and exports pipeline state via `export_paddlex_config_to_yaml` [paddleocr/_pipelines/base.py:74-78]().

### Configuration Export and Loading Workflow
Users can export default runtime configurations to a YAML file, customize parameters, and reload them:

```python
from paddleocr import PaddleOCR

# Initialize default pipeline
pipeline = PaddleOCR()

# Export current configuration to YAML
pipeline.export_paddlex_config_to_yaml("ocr_config.yaml")

# Initialize pipeline with custom configuration file
custom_pipeline = PaddleOCR(paddlex_config="ocr_config.yaml")
```
[docs/version3.x/paddleocr_and_paddlex.en.md:64-102]()

Sources: [paddleocr/_pipelines/base.py:33-110](), [docs/version3.x/paddleocr_and_paddlex.en.md:58-102]()

---

## 5. Model Training Configuration Structure (YAML Schema)

Model training and evaluation are controlled through structured YAML configuration files (e.g., `configs/det/det_mv3_db.yml` [configs/det/det_mv3_db.yml:1-133](), `configs/det/det_r50_vd_db.yml` [configs/det/det_r50_vd_db.yml:1-128]()). These files are partitioned into distinct functional blocks:

### 1. Global Block
Defines global environment parameters, logging intervals, checkpoint directories, and pretrained weight paths [configs/det/det_mv3_db.yml:1-18]().
- `use_gpu`: Hardware acceleration toggle.
- `epoch_num`: Total training epochs.
- `save_model_dir`: Checkpoint output directory.
- `pretrained_model`: Initialization weights path.

### 2. Architecture Block
Specifies the model topology, including backbone, neck, and head definitions [configs/det/det_mv3_db.yml:20-34]().
- **Backbone**: Feature extraction network (e.g., `MobileNetV3`, `ResNet_vd`) [configs/det/det_mv3_db.yml:24-27]().
- **Neck**: Feature fusion module (e.g., `DBFPN`) [configs/det/det_mv3_db.yml:28-30]().
- **Head**: Task-specific prediction head (e.g., `DBHead`) [configs/det/det_mv3_db.yml:31-34]().

### 3. Loss and Optimizer Blocks
- **Loss**: Defines training loss functions and weighting hyperparameters (e.g., `DBLoss`) [configs/det/det_mv3_db.yml:35-42]().
- **Optimizer**: Configures optimization algorithms, learning rate schedules, and regularization factors (e.g., `Adam`, L2 regularization) [configs/det/det_mv3_db.yml:43-52]().

### 4. PostProcess and Metric Blocks
- **PostProcess**: Defines output decoding and binarization thresholds (e.g., `DBPostProcess`) [configs/det/det_mv3_db.yml:53-59]().
- **Metric**: Specifies evaluation metrics (e.g., `DetMetric` with `hmean`) [configs/det/det_mv3_db.yml:60-63]().

### 5. Train and Eval Data Pipelines
Specifies datasets (`SimpleDataSet`), transformation operator chains (`transforms`), and dataloader loader parameters (`batch_size_per_card`, `num_workers`) [configs/det/det_mv3_db.yml:64-133]().

Sources: [configs/det/det_mv3_db.yml:1-133](), [configs/det/det_r50_vd_db.yml:1-128]()

---

# Page: LangChain and Agent Integrations

# LangChain and Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langchain-paddleocr/Makefile](langchain-paddleocr/Makefile)
- [langchain-paddleocr/langchain_paddleocr/__init__.py](langchain-paddleocr/langchain_paddleocr/__init__.py)
- [langchain-paddleocr/langchain_paddleocr/document_loaders/__init__.py](langchain-paddleocr/langchain_paddleocr/document_loaders/__init__.py)
- [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py](langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py)
- [langchain-paddleocr/langchain_paddleocr/py.typed](langchain-paddleocr/langchain_paddleocr/py.typed)
- [langchain-paddleocr/pyproject.toml](langchain-paddleocr/pyproject.toml)
- [langchain-paddleocr/scripts/check_imports.py](langchain-paddleocr/scripts/check_imports.py)
- [langchain-paddleocr/scripts/lint_imports.sh](langchain-paddleocr/scripts/lint_imports.sh)
- [langchain-paddleocr/tests/integration_tests/document_loaders/test_paddleocr_vl_loader.py](langchain-paddleocr/tests/integration_tests/document_loaders/test_paddleocr_vl_loader.py)
- [langchain-paddleocr/tests/unit_tests/document_loaders/test_paddleocr_vl_loader.py](langchain-paddleocr/tests/unit_tests/document_loaders/test_paddleocr_vl_loader.py)
- [langchain-paddleocr/uv.lock](langchain-paddleocr/uv.lock)
- [skills/README.md](skills/README.md)
- [skills/README_cn.md](skills/README_cn.md)
- [skills/paddleocr-doc-parsing/SKILL.md](skills/paddleocr-doc-parsing/SKILL.md)
- [skills/paddleocr-text-recognition/SKILL.md](skills/paddleocr-text-recognition/SKILL.md)

</details>



## Purpose and Scope
This page documents the integration of PaddleOCR into the modern AI Agent ecosystem. It covers the `langchain-paddleocr` package for LangChain workflows [langchain-paddleocr/pyproject.toml:6-17](), the specialized Agent Skills system for Claude Code and OpenClaw [skills/README.md:1-5](), and API-based integration patterns bridging natural language interfaces with codebase entities.

Sources: [langchain-paddleocr/pyproject.toml:6-17](), [skills/README.md:1-5]()

---

## 1. LangChain Integration: `langchain-paddleocr`

The `langchain-paddleocr` package provides a seamless bridge between PaddleOCR's document parsing capabilities and the LangChain framework [langchain-paddleocr/pyproject.toml:6-17](). It is designed for Python 3.10+ and requires `paddleocr>=3.7.0` alongside `langchain-core>=1.2.5` [langchain-paddleocr/pyproject.toml:12-15]().

### 1.1 `PaddleOCRVLLoader`
The primary class is `PaddleOCRVLLoader`, which inherits from LangChain's `BaseLoader` [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:23-48](). It utilizes `PaddleOCR-VL` document parsing APIs through the official SDK to ingest images and PDFs into LangChain `Document` objects [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:49-50]().

**Key Features:**
- **Lazy Loading**: Implements `lazy_load()` to process documents iteratively [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:19-21]().
- **Multi-source Support**: Accepts single paths, URLs, or collections of inputs [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:95-97]().
- **Metadata Enrichment**: Extracted documents embed source indicators and raw API responses in their metadata [langchain-paddleocr/tests/integration_tests/document_loaders/test_paddleocr_vl_loader.py:58-59]().
- **Granular Options**: Exposes flags for layout detection, table merging, and unwarping [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:58-62]().

Sources: [langchain-paddleocr/pyproject.toml:6-17](), [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:23-97](), [langchain-paddleocr/tests/integration_tests/document_loaders/test_paddleocr_vl_loader.py:58-59]()

### 1.2 Data Flow and Logic
The loader initializes a `PaddleOCRClient` instance to communicate with the processing backend [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:25-25](). It defaults to the official endpoint `https://paddleocr.aistudio-app.com` unless overridden via `base_url` [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:30-149]().

Title: PaddleOCRVLLoader Data Flow and System Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LangChainRAGChain"] -- "load()" --> B["langchain_paddleocr.PaddleOCRVLLoader"]
    end

    subgraph "CodeEntitySpace"
        B -- "lazy_load()" --> C["_resolve_vl_model"]
        C --> D["paddleocr.PaddleOCRClient"]
        D -- "parse_document()" --> E["paddleocr.PaddleOCRVLOptions"]
        
        subgraph "SDKInference"
            E -- "POST /api/v1/ocr" --> F["PaddleOCRCloudService"]
            F -- "Markdown/JSON" --> G["langchain_core.documents.Document"]
        end
    end
    
    G -- "yield" --> A
```

Sources: [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:48-232](), [langchain-paddleocr/langchain_paddleocr/__init__.py:1-17](), [langchain-paddleocr/tests/unit_tests/document_loaders/test_paddleocr_vl_loader.py:25-148]()

---

## 2. Agent Skills System

The Skills system provides specialized scripts and metadata for agents like **Claude Code** and **OpenClaw** [skills/README.md:1-5](). These skills enable agents to invoke PaddleOCR functionality via CLI commands [skills/paddleocr-text-recognition/SKILL.md:47-58]().

### 2.1 Skill Types
1.  **`paddleocr-text-recognition`**: Extracts line-level strings and bounding boxes from images and PDFs [skills/paddleocr-text-recognition/SKILL.md:4-6]().
2.  **`paddleocr-doc-parsing`**: Performs advanced layout recovery, table extraction, and formula recognition using `PP-StructureV3` or `PaddleOCR-VL` [skills/paddleocr-doc-parsing/SKILL.md:3-9]().

Sources: [skills/README.md:1-19](), [skills/paddleocr-text-recognition/SKILL.md:1-10](), [skills/paddleocr-doc-parsing/SKILL.md:1-10]()

### 2.2 Execution Flow and Data Handling
Skills are invoked using the `paddleocr api` subcommand [skills/paddleocr-text-recognition/SKILL.md:47-50](), supporting local files and remote URLs [skills/paddleocr-doc-parsing/SKILL.md:42-56]().

Title: Agent Skills Execution Sequence and Code Mapping
```mermaid
sequenceDiagram
    participant Agent as "ClaudeCodeOrOpenClaw"
    participant CLI as "paddleocr_CLI_Command"
    participant SDK as "PaddleOCRClient"
    participant Cloud as "PaddleOCRCloudService"

    Agent->>CLI: "paddleocr api --model_type doc_parsing --file_path ./doc.pdf"
    Note over CLI: [skills/paddleocr-doc-parsing/SKILL.md:53-56]
    CLI->>SDK: "Invoke PaddleOCRClient"
    SDK->>Cloud: "POST /v1/ocr (with PADDLEOCR_ACCESS_TOKEN)"
    Note over SDK: [skills/paddleocr-text-recognition/SKILL.md:15-18]
    Cloud-->>SDK: "Job ID / Async Result"
    SDK-->>CLI: "JSON Response (Markdown/OCR)"
    Note over SDK: [skills/paddleocr-doc-parsing/SKILL.md:96-112]
    CLI-->>Agent: "Print JSON to stdout"
    Agent->>Agent: "Parse Markdown & Respond to User"
```

Sources: [skills/paddleocr-text-recognition/SKILL.md:47-104](), [skills/paddleocr-doc-parsing/SKILL.md:42-112]()

### 2.3 Configuration and Optimization
Skills utilize environment variables and parameters for performance tweaking:
- **Authentication**: Requires `PADDLEOCR_ACCESS_TOKEN` [skills/paddleocr-text-recognition/SKILL.md:15-18]().
- **Performance**: Preprocessing flags (`use_doc_unwarping`, `use_doc_orientation_classify`) can be disabled for clean screenshots to improve speed [skills/paddleocr-text-recognition/SKILL.md:69-74]().
- **Markdown Formatting**: Supports `prettify_markdown` for structured outputs [skills/paddleocr-doc-parsing/SKILL.md:88-91]().

Sources: [skills/paddleocr-text-recognition/SKILL.md:15-74](), [skills/paddleocr-doc-parsing/SKILL.md:88-91]()

---

## 3. Integration Patterns

PaddleOCR bridges natural language applications and code execution environments through modular service abstractions.

### 3.1 API-Based Integration
The official API service allows consumers to bypass local accelerator requirements via `paddleocr api` [skills/paddleocr-text-recognition/SKILL.md:48-56]().

| Feature | Agent Skills | LangChain / Python API |
| :--- | :--- | :--- |
| **Primary Target** | Claude Code, OpenClaw | Python RAG Pipelines, Custom Agents |
| **Interface** | CLI (`paddleocr api`) | `PaddleOCRVLLoader` class |
| **Data Format** | Markdown / JSON | `langchain_core.documents.Document` |
| **Config Source** | Environment Variables | `SecretStr` / `kwargs` |
| **Inference Engine**| Cloud API (Default) | Cloud API via `PaddleOCRClient` |

Sources: [skills/paddleocr-text-recognition/SKILL.md:47-58](), [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:23-50]()

### 3.2 Error Handling and Best Practices
Robust integrations account for common API failure modes:
- **Authentication Failures**: Ensure `PADDLEOCR_ACCESS_TOKEN` is present and valid [skills/paddleocr-text-recognition/SKILL.md:122]().
- **Quota Exceeded**: Handle rate limits gracefully [skills/paddleocr-doc-parsing/SKILL.md:131]().
- **Empty Content**: Detect blank or unreadable documents [skills/paddleocr-text-recognition/SKILL.md:124]().

Sources: [langchain-paddleocr/langchain_paddleocr/document_loaders/paddleocr_vl.py:25-25](), [skills/paddleocr-text-recognition/SKILL.md:121-125](), [skills/paddleocr-doc-parsing/SKILL.md:129-133]()

---

# Page: Browser SDK (PaddleOCR.js)

# Browser SDK (PaddleOCR.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.en.md](docs/index.en.md)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [readme/README_ar.md](readme/README_ar.md)
- [readme/README_cn.md](readme/README_cn.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_ru.md](readme/README_ru.md)
- [readme/README_tcn.md](readme/README_tcn.md)

</details>



The PaddleOCR.js browser SDK, distributed as the `@paddleocr/paddleocr-js` NPM package, enables high-performance OCR capabilities directly within web browsers [README.md:101-101](). It leverages ONNX Runtime Web for hardware-accelerated inference and utilizes a worker-based execution model to ensure the main UI thread remains responsive during compute-intensive tasks. This SDK allows the latest **PP-OCRv6** and **PP-OCRv5** models to run entirely client-side, reducing server costs and enhancing privacy [README.md:101-101](), [readme/README_cn.md:101-101]().

Sources: [README.md:101-101](), [readme/README_cn.md:101-101](), [readme/README_ja.md:101-101]()

## Architecture and Execution Model

PaddleOCR.js is designed to run the full OCR pipeline client-side. To achieve this, it employs a multi-layered architecture that bridges JavaScript application logic with optimized C++/WebAssembly inference engines.

### Worker Execution Model
To prevent browser UI freezing, PaddleOCR.js executes inference within a **Web Worker**. The main thread communicates with the worker via message passing, sending image data and receiving structured JSON results. This isolation allows for parallel processing and a smooth user experience even on lower-end hardware.

### Data Flow Diagram
The following diagram illustrates the data flow from an input image to the final structured OCR result within the browser environment.

**PaddleOCR.js Inference Pipeline**
```mermaid
graph TD
    subgraph "Main_Thread_Context"
        A["Input_Image"] --> B["paddleocr.predict"]
        H["JSON_Result"] --- G["Result_Handler"]
    end

    subgraph "Web_Worker_Context"
        B --> C["postMessage"]
        C --> D["Image_Preprocessing"]
        D --> E["ONNX_Runtime_Web"]
        E --> F["Post_processing"]
        F --> G
    end

    subgraph "External_Assets"
        I[".onnx_Models"] -.-> E
        J["WASM_Binaries"] -.-> E
    end
```
Sources: [README.md:101-101](), [readme/README_cn.md:101-101](), [readme/README_ko.md:101-101]()

## Core Components

### Model Loading and Initialization
The SDK supports the latest **PP-OCRv6** model series, which offers significant improvements in accuracy and speed [README.md:24-24](). PP-OCRv6 models are optimized for the browser through quantization and conversion to the ONNX format. Notably, the PP-OCRv6 tiny tier achieves high speeds even in low-compute browser environments [readme/README_cn.md:24-24]().

*   **PP-OCRv6 Tiny**: Reaches speeds as fast as 97ms per image in pure front-end browser environments with extremely low compute power [readme/README_cn.md:24-24]().
*   **Detection Model**: Based on the DB (Differentiable Binarization) algorithm, responsible for locating text regions [readme/README_ru.md:48-48]().
*   **Recognition Model**: Optimized models for multilingual support, handling 50 languages in a single unified model for PP-OCRv6 (Chinese, English, Japanese, and 46 Latin-script languages) [README.md:34-35]().
*   **Asset Management**: Models and WebAssembly (WASM) binaries are loaded dynamically from a CDN or local static assets to minimize initial bundle size.

Sources: [README.md:24-24](), [README.md:34-35](), [readme/README_cn.md:24-24](), [readme/README_ru.md:48-48]()

### Pipeline Configuration
Users can configure the pipeline via a JavaScript object. While the browser version is a specialized implementation, it mirrors the logic of the Python `PaddleOCR` class and the configuration parameters defined in the global argument system [mkdocs.yml:145-147]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `use_doc_orientation_classify` | boolean | Enables automatic rotation of document images using the Document Image Orientation Classification Module [mkdocs.yml:147-147](). |
| `use_doc_unwarping` | boolean | Corrects perspective and curved distortions using the Text Image Rectification Module [mkdocs.yml:157-157](). |
| `use_textline_orientation` | boolean | Classifies the orientation of individual text lines [mkdocs.yml:158-158](). |
| `engine` | string | Inference engine selection (e.g., `onnxruntime`). |

Sources: [mkdocs.yml:145-158](), [README.md:40-42](), [readme/README_cn.md:40-41](), [readme/README_ko.md:40-41]()

## Integration with Web Applications

### Code Entity Mapping
This diagram maps Natural Language concepts to the specific Code Entities used in the PaddleOCR.js ecosystem.

**Browser SDK Entity Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        N1["Browser_SDK"]
        N2["Inference_Engine"]
        N3["Model_Format"]
        N4["Execution_Context"]
        N5["Configuration"]
    end

    subgraph "Code_Entity_Space"
        C1["@paddleocr/paddleocr-js"]
        C2["ONNX_Runtime_Web"]
        C3[".onnx"]
        C4["Web_Worker"]
        C5["PaddleOCR_Constructor"]
    end

    N1 <--> C1
    N2 <--> C2
    N3 <--> C3
    N4 <--> C4
    N5 <--> C5
```
Sources: [README.md:101-101](), [readme/README_cn.md:101-101](), [readme/README_ja.md:101-101]()

### Implementation Steps
1.  **Installation**: Add the package via `npm install @paddleocr/paddleocr-js`.
2.  **Initialization**: Point the SDK to the hosted `.onnx` model files and `.wasm` runtime files.
3.  **Inference**: Pass an `HTMLImageElement`, `HTMLCanvasElement`, or `ImageData` to the prediction function.
4.  **Result Handling**: Process the resulting JSON which includes text content, confidence scores, and bounding box coordinates.

Sources: [README.md:101-101](), [readme/README_cn.md:101-101]()

## Performance Considerations
*   **Backend Selection**: The SDK leverages ONNX Runtime Web, which automatically selects the best available backend. WebGPU (where supported) provides the highest performance, while WASM (WebAssembly) ensures compatibility across all modern browsers.
*   **Model Tiers**: PP-OCRv6 tiny (1.5M parameters) is highly recommended for browser deployment to ensure fast download times and minimal resource consumption [README.md:34-35]().
*   **Speed Benchmarks**: PP-OCRv6 tiny can achieve 6.1× speedup on modern hardware like Apple M4 compared to legacy server models, making it ideal for client-side execution [README.md:24-24]().
*   **Concurrency**: While the worker model prevents UI blocking, multiple simultaneous requests should be managed to avoid memory exhaustion in the browser tab.

Sources: [README.md:24-24](), [README.md:34-35](), [readme/README_cn.md:24-24](), [readme/README_es.md:101-101]()

---

# Page: Office Document to Markdown Conversion

# Office Document to Markdown Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md](docs/version3.x/pipeline_usage/PP-DocTranslation.en.md)
- [docs/version3.x/pipeline_usage/PP-DocTranslation.md](docs/version3.x/pipeline_usage/PP-DocTranslation.md)
- [paddleocr/__init__.py](paddleocr/__init__.py)
- [paddleocr/_cli.py](paddleocr/_cli.py)
- [paddleocr/_models/__init__.py](paddleocr/_models/__init__.py)
- [paddleocr/_models/_doc_vlm.py](paddleocr/_models/_doc_vlm.py)
- [paddleocr/_models/_text_detection.py](paddleocr/_models/_text_detection.py)
- [paddleocr/_models/chart_parsing.py](paddleocr/_models/chart_parsing.py)
- [paddleocr/_models/doc_vlm.py](paddleocr/_models/doc_vlm.py)
- [paddleocr/_models/layout_detection.py](paddleocr/_models/layout_detection.py)
- [paddleocr/_models/seal_text_detection.py](paddleocr/_models/seal_text_detection.py)
- [paddleocr/_models/text_detection.py](paddleocr/_models/text_detection.py)
- [paddleocr/_models/text_recognition.py](paddleocr/_models/text_recognition.py)

</details>



The Office Document to Markdown conversion system in PaddleOCR provides a structured way to transform Microsoft Office formats (`.docx`, `.pptx`, `.xlsx`) into Markdown text. This functionality is primarily used as a preprocessing or complementary step for the **PP-DocTranslation** pipeline and RAG workflows, where structured text extraction is required from native digital documents rather than images [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:9]().

Sources: [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:5-11]()

## System Overview

The conversion logic is encapsulated in the `paddleocr._doc2md` module. It employs a registry-based pattern to manage different converters for specific file extensions. The system is exposed via high-level wrappers in the package root and a dedicated CLI subcommand.

### Key Functions
*   **`doc2md_convert(source, **kwargs)`**: The primary API entry point for performing conversions. It accepts a source path and optional configuration parameters [paddleocr/__init__.py:70-74]().
*   **`doc2md_supported_formats()`**: A utility function to query which file extensions are currently supported by the environment [paddleocr/__init__.py:77-81]().

### Command-Line Interface
The system is accessible via the `paddleocr doc2md` subcommand. This interface allows for batch processing and configuration of extraction parameters through CLI arguments [paddleocr/_cli.py:168-170]().

| Argument | Description | Code Pointer |
| :--- | :--- | :--- |
| `--input` | Path to the input office document. | [paddleocr/_cli.py:179-181]() |
| `--output` | Path to save the converted Markdown file. | [paddleocr/_cli.py:186-186]() |
| `--formats` | List all supported file extensions. | [paddleocr/_cli.py:172-177]() |
| `--no_drawings` | Disable extraction of drawings/images. | [paddleocr/_cli.py:191-192]() |
| `--no_headers_footers` | Disable extraction of headers and footers. | [paddleocr/_cli.py:193-194]() |
| `--sheet_name` | Specific Excel sheet to convert. | [paddleocr/_cli.py:195-196]() |
| `--max_rows` | Maximum rows to extract from Excel sheets. | [paddleocr/_cli.py:197-198]() |

Sources: [paddleocr/__init__.py:70-81](), [paddleocr/_cli.py:168-201]()

## Implementation Architecture

The conversion process follows a standard format detection via file extension, library-specific parsing, and Markdown serialization.

### Data Flow Diagram
This diagram illustrates how a file path is processed through the `_doc2md` internal logic to produce a Markdown string, highlighting the CLI execution path.

Title: Document Conversion Data Flow
```mermaid
graph TD
    CLI_Input["CLI Input"] --> _execute_doc2md["_execute_doc2md()"]
    API_Call["API Call"] --> doc2md_convert["doc2md_convert()"]
    _execute_doc2md --> convert["paddleocr._doc2md.convert()"]
    doc2md_convert --> convert
    convert --> ConverterRegistry["ConverterRegistry"]
    ConverterRegistry -- ".docx" --> DocxConverter["DocxConverter"]
    ConverterRegistry -- ".pptx" --> PptxConverter["PptxConverter"]
    ConverterRegistry -- ".xlsx" --> XlsxConverter["XlsxConverter"]
    
    subgraph Parsing_Libraries
        DocxConverter --> python_docx["python-docx"]
        PptxConverter --> python_pptx["python-pptx"]
        XlsxConverter --> openpyxl["openpyxl"]
    end

    python_docx --> Markdown_Serializer["Markdown Serializer"]
    python_pptx --> Markdown_Serializer
    openpyxl --> Markdown_Serializer
    Markdown_Serializer --> Markdown_Output["Markdown Output"]
```
Sources: [paddleocr/__init__.py:70-75](), [paddleocr/_cli.py:171-202]()

### Code Entity Association
The following diagram bridges the high-level conversion request to the specific code entities responsible for the operation within the PaddleOCR architecture.

Title: Conversion Entity Mapping
```mermaid
graph LR
    subgraph Entry_Points
        API["paddleocr.doc2md_convert"]
        CLI["paddleocr._cli._execute_doc2md"]
    end

    subgraph Core_Logic
        MOD["paddleocr._doc2md.convert"]
        SUP["paddleocr._doc2md.supported_formats"]
    end

    subgraph Internal_Registry
        REG["_doc2md.ConverterRegistry"]
        DOCX["_doc2md.DocxHandler"]
        PPTX["_doc2md.PptxHandler"]
        XLSX["_doc2md.XlsxHandler"]
    end

    API --> MOD
    CLI --> MOD
    MOD --> REG
    REG --> DOCX
    REG --> PPTX
    REG --> XLSX
    SUP -.-> REG
```
Sources: [paddleocr/__init__.py:70-81](), [paddleocr/_cli.py:168-183]()

## Integration with PP-DocTranslation

The `PPDocTranslation` pipeline utilizes these conversion capabilities to handle non-image inputs. When a user provides an Office document, the system can extract the text and layout information to facilitate high-quality multilingual translation.

### Workflow in PP-DocTranslation
1.  **Input Identification**: The pipeline identifies if the input is a digital Office document or an image.
2.  **Text Extraction**: If it is an Office document, `doc2md_convert` is invoked to retrieve structured text.
3.  **Layout Analysis**: The pipeline uses `PP-StructureV3` logic to maintain complex layout structures like headings, paragraphs, and tables. `PPDocTranslation` specifically utilizes the `PPStructureV3` sub-pipeline, inheriting all its functions [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:11]().
4.  **LLM Translation**: The extracted Markdown is processed by a Large Language Model (LLM) for context-aware translation. This solution integrates layout analysis technology with LLM capabilities [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:9]().

The `PPDocTranslation` pipeline is registered as a CLI subcommand executor alongside other major pipelines [paddleocr/_cli.py:65-72]().

Sources: [docs/version3.x/pipeline_usage/PP-DocTranslation.en.md:5-11](), [paddleocr/_cli.py:65-72](), [paddleocr/__init__.py:39]()

## API Reference

### `doc2md_convert`
```python
def doc2md_convert(source, **kwargs):
    """
    Convert an office document to Markdown.
    Args:
        source (str): Path to the source file.
        **kwargs: Configuration options like extract_drawings (bool), 
                 extract_headers_footers (bool), sheet_name (str), max_rows (int).
    Returns:
        str: The converted Markdown content.
    """
```
Defined in: [paddleocr/__init__.py:70-74]()

### `doc2md_supported_formats`
```python
def doc2md_supported_formats():
    """
    Return a list of supported file extensions (e.g., ['docx', 'pptx', 'xlsx']).
    """
```
Defined in: [paddleocr/__init__.py:77-81]()

Sources: [paddleocr/__init__.py:70-81]()

---

# Page: Official API SDKs

# Official API SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TEST_REPORT.md](TEST_REPORT.md)
- [docs/version3.x/inference_deployment/serving/paddleocr_official_api/cli.en.md](docs/version3.x/inference_deployment/serving/paddleocr_official_api/cli.en.md)
- [docs/version3.x/inference_deployment/serving/paddleocr_official_api/cli.md](docs/version3.x/inference_deployment/serving/paddleocr_official_api/cli.md)
- [docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.md](docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.md)
- [paddleocr/_api_client/_async_http.py](paddleocr/_api_client/_async_http.py)
- [paddleocr/_api_client/_async_poller.py](paddleocr/_api_client/_async_poller.py)
- [paddleocr/_api_client/async_client.py](paddleocr/_api_client/async_client.py)
- [paddleocr/_api_client/cli.py](paddleocr/_api_client/cli.py)

</details>



The PaddleOCR Official API provides a hosted cloud service model that allows developers to access state-of-the-art OCR and Document AI capabilities without managing local hardware or inference engines. This service is accessible via multi-language SDKs (Python, TypeScript, Go) and a command-line interface, supporting authentication through access tokens and asynchronous job management.

## 1. Service Model and Architecture

The Official API differs from local inference by offloading the computational burden to PaddlePaddle's managed cloud infrastructure. While local inference uses the `paddleocr` package directly with local models, the API SDKs act as lightweight clients that communicate with a remote endpoint hosted on AI Studio.

### 1.1 Key Differences from Local Inference
| Feature | Local Inference | Official API SDK |
| :--- | :--- | :--- |
| **Compute** | Local GPU/CPU | Managed Cloud (e.g., NVIDIA A100) |
| **Setup** | Requires `paddlepaddle` & model weights | Lightweight client library |
| **Scaling** | Manual scaling | Elastic cloud scaling |
| **Latency** | Low (no network overhead) | Network dependent |
| **Async Support** | Manual implementation | Built-in job polling |

Sources: [docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.md:7-8]()

### 1.2 Data Flow and Entity Mapping
The following diagram illustrates how high-level SDK requests map to internal code entities and remote service interactions.

**SDK Entity and Data Flow Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SubmitOCRFile"] --> B["WaitForCompletion"]
        B --> C["DownloadAssets"]
    end

    subgraph "CodeEntitySpace"
        D["PaddleOCRClient"] -.->|uses| E["HTTPClient"]
        F["AsyncPaddleOCRClient"] -.->|uses| G["AsyncHTTPClient"]
        E -.->|calls| H["_http.submit_file"]
        G -.->|calls| I["_async_http.submit_file"]
        F -.->|uses| P["AsyncPoller"]
    end

    subgraph "RemoteAPIService"
        J["POST /jobs (Submission)"]
        K["GET /jobs/{id} (Status Polling)"]
        L["GET {resource_url} (Result Assets)"]
    end

    H -->|MultipartForm| J
    I -->|MultipartForm| J
    J -.->|returns job_id| K
    K -->|terminal state| L
```
Sources: [paddleocr/_api_client/_async_http.py:36-139](), [docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.md:39-52](), [paddleocr/_api_client/_async_poller.py:36-79]()

## 2. Python SDK Implementation

The Python SDK provides both synchronous and asynchronous clients to interact with the Official API. It is integrated directly into the `paddleocr` package under `paddleocr._api_client`.

### 2.1 PaddleOCRClient and AsyncPaddleOCRClient
The `PaddleOCRClient` is the primary entry point for synchronous cloud-based OCR and document parsing. For high-throughput concurrent workloads, the `AsyncPaddleOCRClient` utilizes asynchronous HTTP sessions to manage non-blocking requests [paddleocr/_api_client/async_client.py:45-49]().

*   **Authentication**: Both clients read the `PADDLEOCR_ACCESS_TOKEN` environment variable by default [docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.md:15-19](), [paddleocr/_api_client/async_client.py:60-64]().
*   **Job Management**: Methods like `submit_ocr()` and `submit_document_parsing()` return a `Job` object, while `ocr()` or `parse_document()` internally poll the service until completion [paddleocr/_api_client/async_client.py:89-161]().
*   **Polling Logic**: The `AsyncPoller` and `AsyncHTTPClient` implement status checks via `get_job_status(job_id)` [paddleocr/_api_client/_async_http.py:141-145](), [paddleocr/_api_client/_async_poller.py:51-79]().

### 2.2 Result Processing and Resources
The SDKs handle result parsing and resource downloading (e.g., visualization images or Markdown assets).
*   **JSONL Parsing**: Asynchronous results in JSONL format are fetched and parsed into structured lists of dictionaries [paddleocr/_api_client/_async_http.py:153-165]().
*   **Resource Saving**: `save_ocr_result_resources()` and `save_document_parsing_result_resources()` automate the downloading of remote assets to a local directory [docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.md:48-50](), [paddleocr/_api_client/async_client.py:198-200]().

Sources: [paddleocr/_api_client/_async_http.py:1-188](), [paddleocr/_api_client/async_client.py:45-200](), [docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.md:1-129]()

## 3. Asynchronous Polling and HTTP Transport

The asynchronous client architecture relies on exponential backoff polling and specialized HTTP session handlers.

### 3.1 Polling Strategy (`AsyncPoller`)
The `AsyncPoller` manages status checks with configurable backoff intervals [paddleocr/_api_client/_async_poller.py:36-50]():
*   `initial_interval`: Starts at `3.0` seconds [paddleocr/_api_client/_async_poller.py:30]()
*   `multiplier`: Scales by `1.5` per poll iteration [paddleocr/_api_client/_async_poller.py:31]()
*   `max_interval`: Capped at `15.0` seconds [paddleocr/_api_client/_async_poller.py:32]()
*   `max_wait_time`: Defaults to `600.0` seconds total wait time before raising `PollTimeoutError` [paddleocr/_api_client/_async_poller.py:33](), [paddleocr/_api_client/_async_poller.py:55-60]()

### 3.2 Transport Handling (`AsyncHTTPClient`)
The `AsyncHTTPClient` handles multipart file uploads and JSON payload submissions with authorization headers (`Authorization: Bearer <token>`) [paddleocr/_api_client/_async_http.py:36-139](). When fetching remote JSONL results from object storage pre-signed URLs, `fetch_jsonl()` executes unauthenticated bare requests (`requests.get` / `bare_session.get`) to prevent header conflicts with pre-signed authorization parameters [paddleocr/_api_client/_async_http.py:153-166](), [TEST_REPORT.md:31-46]().

Sources: [paddleocr/_api_client/_async_poller.py:1-86](), [paddleocr/_api_client/_async_http.py:1-188](), [TEST_REPORT.md:29-50]()

## 4. Command Line Interface (CLI)

The `paddleocr api` subcommand allows users to interact with the cloud service directly from the terminal without manual script writing.

### 4.1 Usage and Parameters
The CLI registers its argument parser via `register_api_command()` in `paddleocr._api_client.cli`, bridging local files and remote URLs to the cloud service [paddleocr/_api_client/cli.py:30-205]().

```bash
paddleocr api --model_type ocr --file_path ./invoice.pdf --output result.json
```

*   **Model Types**: Supports `ocr` and `doc_parsing` [paddleocr/_api_client/cli.py:36-42]().
*   **Asset Management**: The `--save_resources` flag triggers the automatic download of all images and files referenced in the OCR/Parsing result [paddleocr/_api_client/cli.py:99-103]().

### 4.2 Error Handling
CLI errors are directed to `stderr` with non-zero exit codes corresponding to API exceptions or configuration validation failures [paddleocr/_api_client/cli.py:219-223]().

Sources: [docs/version3.x/inference_deployment/serving/paddleocr_official_api/cli.md:1-105](), [paddleocr/_api_client/cli.py:1-224]()

## 5. Multi-Language SDKs (TypeScript & Go)

The Official API is accessible through dedicated client libraries for TypeScript and Go, ensuring consistent development patterns across diverse technology stacks.

### 5.1 TypeScript SDK (`@paddleocr/api-sdk`)
Targeting Node.js 18+, this SDK provides a type-safe client interface using TypeScript enums and interfaces.
*   **Model Selection**: Uses the `Model` enum to ensure valid model identifiers are transmitted to the API endpoint [docs/version3.x/inference_deployment/serving/paddleocr_official_api/typescript.en.md:31-37]().
*   **Configuration**: Supports `requestTimeout` for individual HTTP transactions and `pollTimeout` for total asynchronous job duration [docs/version3.x/inference_deployment/serving/paddleocr_official_api/typescript.en.md:71-78]().

### 5.2 Go SDK
The Go SDK offers a robust client with context support for request cancellation and timeout handling.
*   **Interface**: Methods like `OCR`, `ParseDocument`, and `WaitOCRResult` mirror the core architecture of the Python SDK [docs/version3.x/inference_deployment/serving/paddleocr_official_api/go.en.md:43-53]().
*   **Options Pattern**: Employs struct pointers where unassigned fields are omitted from the JSON payload, allowing flexible parameter overrides [docs/version3.x/inference_deployment/serving/paddleocr_official_api/go.en.md:94-96]().

Sources: [docs/version3.x/inference_deployment/serving/paddleocr_official_api/typescript.en.md:1-139](), [docs/version3.x/inference_deployment/serving/paddleocr_official_api/go.en.md:1-136]()

## 6. Authentication, Quotas, and Error System

All SDK implementations share a unified authentication scheme and error handling hierarchy.

### 6.1 Access Tokens
Authentication is token-based. Access tokens are obtained from the AI Studio Access Token portal and injected via the `Authorization: Bearer <token>` HTTP header [docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.md:13-19](), [paddleocr/_api_client/_async_http.py:74-78]().

### 6.2 Error Hierarchy
The SDKs implement an inheritance-based error hierarchy allowing granular exception catching and retry handling.

**Error Entity Mapping**
```mermaid
classDiagram
    class PaddleOCRAPIError {
        +message: str
        +status_code: int
    }
    class AuthError {
        <<Exception>>
    }
    class RateLimitError {
        <<Exception>>
    }
    class JobFailedError {
        +job_id: str
    }
    class RequestTimeoutError {
        <<Exception>>
    }
    class PollTimeoutError {
        <<Exception>>
    }

    PaddleOCRAPIError <|-- AuthError
    PaddleOCRAPIError <|-- RateLimitError
    PaddleOCRAPIError <|-- JobFailedError
    PaddleOCRAPIError <|-- RequestTimeoutError
    PaddleOCRAPIError <|-- PollTimeoutError
```
Sources: [docs/version3.x/inference_deployment/serving/paddleocr_official_api/python.md:113-114](), [paddleocr/_api_client/_async_poller.py:24-28]()

---

# Page: Model Training System

# Model Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppocr/data/imaug/__init__.py](ppocr/data/imaug/__init__.py)
- [ppocr/data/imaug/label_ops.py](ppocr/data/imaug/label_ops.py)
- [ppocr/data/imaug/rec_img_aug.py](ppocr/data/imaug/rec_img_aug.py)
- [ppocr/losses/__init__.py](ppocr/losses/__init__.py)
- [ppocr/modeling/backbones/__init__.py](ppocr/modeling/backbones/__init__.py)
- [ppocr/modeling/heads/__init__.py](ppocr/modeling/heads/__init__.py)
- [ppocr/postprocess/__init__.py](ppocr/postprocess/__init__.py)
- [ppocr/postprocess/rec_postprocess.py](ppocr/postprocess/rec_postprocess.py)
- [ppocr/utils/save_load.py](ppocr/utils/save_load.py)
- [tools/eval.py](tools/eval.py)
- [tools/export_model.py](tools/export_model.py)
- [tools/infer_det.py](tools/infer_det.py)
- [tools/infer_rec.py](tools/infer_rec.py)
- [tools/program.py](tools/program.py)
- [tools/train.py](tools/train.py)

</details>



The Model Training System provides the complete infrastructure for training, evaluating, and exporting OCR and document AI models within PaddleOCR. It orchestrates the end-to-end training lifecycle across diverse hardware devices, managing data loading, model architecture construction, multi-task loss calculation, optimizer scheduling, mixed precision training (AMP), and knowledge distillation.

For information on downstream model deployment, see [Deployment and Inference](#6). For specific algorithmic details and child topics, refer to the respective child pages linked below.

---

## 4.1 Training Infrastructure and Orchestration

Training execution is centrally orchestrated via `tools/program.py` and `tools/train.py`. The infrastructure handles device capability validation, distributed parallel environment initialization (`paddle.distributed`), automatic mixed precision (AMP) state tracking, and signal handling for graceful interruption.

```mermaid
graph TB
    subgraph "Natural Language Space"
        [TrainingOrchestration]["Training Orchestration"]
        [DeviceSetup]["Device Configuration"]
        [DistributedEnv]["Distributed Setup"]
    end
    
    subgraph "Code Entity Space"
        [TrainScript]["tools/train.py:main()"]
        [ProgramModule]["tools/program.py"]
        [CheckDeviceFunc]["tools/program.py:check_device()"]
        [DistInit]["paddle.distributed.init_parallel_env()"]
    end
    
    [TrainingOrchestration] --> [TrainScript]
    [TrainingOrchestration] --> [ProgramModule]
    [DeviceSetup] --> [CheckDeviceFunc]
    [DistributedEnv] --> [DistInit]
```

Sources: `tools/train.py:46-51]`, `tools/program.py:44-115]`, `tools/program.py:118-178]`

For details, see [Training Infrastructure and Orchestration](#4.1).

---

## 4.2 Model Architecture Building

Models are dynamically constructed through `ppocr.modeling.architectures.build_model()`. The system decomposes vision and text architectures into interchangeable components: backbones, necks, and heads. Backbone instantiation is managed by `build_backbone()` supporting variants like MobileNet, ResNet, PPLCNet, and SVTR [ppocr/modeling/backbones/__init__.py:18-156](). Recognition models dynamically scale output channels according to character dictionary sizes defined in post-processing configurations [tools/train.py:76-140]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        [ModelBuilding]["Model Architecture Building"]
        [BackboneSelection]["Backbone Selection"]
        [HeadConfiguration]["Dynamic Head Channels"]
    end
    
    subgraph "Code Entity Space"
        [BuildModelFunc]["ppocr.modeling.architectures.build_model()"]
        [BuildBackboneFunc]["ppocr.modeling.backbones.build_backbone()"]
        [TrainScriptMain]["tools/train.py:main()"]
    end
    
    [ModelBuilding] --> [BuildModelFunc]
    [BackboneSelection] --> [BuildBackboneFunc]
    [HeadConfiguration] --> [TrainScriptMain]
```

Sources: `tools/train.py:76-140]`, `ppocr/modeling/backbones/__init__.py:18-156]`

For details, see [Model Architecture Building](#4.2).

---

## 4.3 Data Processing Pipeline

The data processing pipeline manages dataset reading, operator chaining, and stochastic augmentation. Datasets such as `SimpleDataSet` and `LMDBDataSet` feed raw samples into transformation workflows built via `create_operators()` [ppocr/data/imaug/__init__.py:79-96](). Augmentation strategies include spatial distortions (`RecAug`), color jittering, and text-line composition (`RecConAug`) [ppocr/data/imaug/rec_img_aug.py:35-146]().

Sources: `ppocr/data/imaug/__init__.py:68-96]`, `ppocr/data/imaug/rec_img_aug.py:35-193]`, `ppocr/data/imaug/label_ops.py:36-80]`

For details, see [Data Processing Pipeline](#4.3).

---

## 4.4 Training Loop and Optimization

The core optimization workflow iterates through dataloader batches, computes forward losses, performs backward propagation, and updates weights using configured optimizers and learning rate schedulers. Gradient scaling (`paddle.amp.GradScaler`) stabilizes mixed precision training, while model parameters are periodically checkpointed and evaluated [tools/eval.py:131-152]().

Sources: `tools/train.py:161-164]`, `tools/eval.py:131-152]`, `tools/program.py:180-193]`

For details, see [Training Loop and Optimization](#4.4).

---

## 4.5 Loss Functions and Metrics

Model training utilizes task-specific loss functions instantiated via `build_loss()` (e.g., CTCLoss, DBLoss, and multi-head distillation losses) [tools/train.py:159-159](). Evaluation metrics are constructed via `build_metric()` to compute accuracy, edit distance, mean average precision, or Tree-Edit-Distance-based Similarity (TEDS) for table structures.

Sources: `tools/train.py:159-160]`, `tools/eval.py:128-129]`

For details, see [Loss Functions and Metrics](#4.5).

---

## 4.6 Model Configuration Files

All training runs are parameterized by YAML configuration files. The configuration system utilizes `ArgsParser` and `merge_config()` to parse files and override parameters dynamically via command-line `-o` flags [tools/program.py:44-115](). These files define global variables, network architectures, loss parameters, optimizers, and dataset paths.

Sources: `tools/program.py:44-115]`

For details, see [Model Configuration Files](#4.6).

---

## 4.7 Model Checkpointing and Export

Model persistence is handled by `ppocr.utils.save_load.load_model()` and `save_model()`, which manage checkpoints, optimizer states, and exponential moving average (EMA) weights [ppocr/utils/save_load.py:66-174](). Trained models can be exported into optimized inference models via `tools/export_model.py` and `export()` [tools/export_model.py:28-34]().

Sources: `tools/export_model.py:28-34]`, `ppocr/utils/save_load.py:66-174]`, `tools/program.py:35-41]`

For details, see [Model Checkpointing and Export](#4.7).

---

## 4.8 Knowledge Distillation

PaddleOCR supports knowledge distillation training modes where the architecture is configured as `Distillation`. In this mode, teacher and student networks are trained simultaneously, coordinating multi-head output decoders and specialized distillation loss functions (e.g., `DistillationSARLoss`) [tools/train.py:82-112]().

Sources: `tools/train.py:82-112]`, `tools/eval.py:48-69]`

For details, see [Knowledge Distillation](#4.8).

---

## 4.9 Specialized Task Training (KIE, E2E, Table)

Specialized domains require custom training pipelines. Key Information Extraction (KIE) supports LayoutXLM (SER/RE) and SDMGR; end-to-end text spotting utilizes algorithms like PGNet; table recognition relies on specialized structure models and post-processing decoders [ppocr/postprocess/__init__.py:51-64]().

Sources: `ppocr/postprocess/__init__.py:51-64]`, `ppocr/modeling/backbones/__init__.py:122-145]`

For details, see [Specialized Task Training (KIE, E2E, Table)](#4.9).

---

# Page: Training Infrastructure and Orchestration

# Training Infrastructure and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/PaddleOCR_DBNet/requirement.txt](benchmark/PaddleOCR_DBNet/requirement.txt)
- [ppocr/data/imaug/__init__.py](ppocr/data/imaug/__init__.py)
- [ppocr/data/imaug/label_ops.py](ppocr/data/imaug/label_ops.py)
- [ppocr/data/imaug/rec_img_aug.py](ppocr/data/imaug/rec_img_aug.py)
- [ppocr/losses/__init__.py](ppocr/losses/__init__.py)
- [ppocr/modeling/backbones/__init__.py](ppocr/modeling/backbones/__init__.py)
- [ppocr/modeling/heads/__init__.py](ppocr/modeling/heads/__init__.py)
- [ppocr/postprocess/__init__.py](ppocr/postprocess/__init__.py)
- [ppocr/postprocess/rec_postprocess.py](ppocr/postprocess/rec_postprocess.py)
- [ppocr/utils/loggers/__init__.py](ppocr/utils/loggers/__init__.py)
- [ppocr/utils/loggers/loggers.py](ppocr/utils/loggers/loggers.py)
- [ppocr/utils/loggers/wandb_logger.py](ppocr/utils/loggers/wandb_logger.py)
- [ppocr/utils/logging.py](ppocr/utils/logging.py)
- [ppocr/utils/save_load.py](ppocr/utils/save_load.py)
- [tools/eval.py](tools/eval.py)
- [tools/export_model.py](tools/export_model.py)
- [tools/infer_det.py](tools/infer_det.py)
- [tools/infer_rec.py](tools/infer_rec.py)
- [tools/program.py](tools/program.py)
- [tools/train.py](tools/train.py)

</details>



## Purpose and Scope

This page documents the training infrastructure and orchestration layer of PaddleOCR, which coordinates the end-to-end training process from initialization through model convergence. The system centers around the `program.train()` function, which orchestrates data loading, forward/backward passes, distributed training, automatic mixed precision (AMP), evaluation, and checkpointing.

For information about specific model architectures, see **4.2 Model Architecture Building**. For data loading pipelines, see **4.3 Data Processing Pipeline**. For model export after training, see **4.7 Model Checkpointing and Export**.

---

## System Architecture Overview

The orchestration layer bridges the high-level user configuration (YAML) with the low-level PaddlePaddle execution engine.

### Diagram: Training System Architecture (Code Entity Mapping)
```mermaid
graph TB
    subgraph "Entry Point Layer"
        TrainScript["tools/train.py:main()"]
        EvalScript["tools/eval.py:main()"]
    end
    
    subgraph "Orchestration Layer"
        Preprocess["tools/program.py:preprocess()"]
        TrainFunc["tools/program.py:train()"]
        EvalFunc["tools/program.py:eval()"]
    end
    
    subgraph "Component Builders"
        BuildData["ppocr/data/__init__.py:build_dataloader()"]
        BuildModel["ppocr/modeling/architectures/__init__.py:build_model()"]
        BuildLoss["ppocr/losses/__init__.py:build_loss()"]
        BuildOptim["ppocr/optimizer/__init__.py:build_optimizer()"]
        BuildMetric["ppocr/metrics/__init__.py:build_metric()"]
        BuildPostProc["ppocr/postprocess/__init__.py:build_post_process()"]
    end
    
    TrainScript --> Preprocess
    Preprocess --> BuildData
    Preprocess --> BuildModel
    Preprocess --> BuildLoss
    Preprocess --> BuildOptim
    Preprocess --> BuildMetric
    Preprocess --> BuildPostProc
    
    TrainScript --> TrainFunc
    EvalScript --> EvalFunc
    TrainFunc --> EvalFunc
```
Sources: [tools/train.py:46-164](), [tools/program.py:1-193](), [tools/eval.py:35-177]()

---

## Training Entry Point and Setup

### Main Entry Point Flow

The training process begins in `tools/train.py`, which handles configuration loading, component initialization, and invocation of the training orchestrator.

### Diagram: Initialization Sequence
```mermaid
graph LR
    subgraph "Configuration Phase"
        Args["tools/program.py:ArgsParser"]
        LoadConfig["tools/program.py:load_config()"]
        MergeConfig["tools/program.py:merge_config()"]
    end
    
    subgraph "Device Setup"
        CheckDevice["tools/program.py:check_device()"]
        SetSeed["ppocr/utils/utility.py:set_seed()"]
        InitDist["paddle.distributed:init_parallel_env()"]
    end
    
    subgraph "Model Preparation"
        SyncBN["naive_sync_bn:convert_syncbn()"]
        LoadPretrain["ppocr/utils/save_load.py:load_model()"]
    end
    
    Args --> LoadConfig
    LoadConfig --> MergeConfig
    MergeConfig --> CheckDevice
    CheckDevice --> SetSeed
    SetSeed --> InitDist
    InitDist --> SyncBN
    SyncBN --> LoadPretrain
    LoadPretrain --> TrainOrchestrator["tools/program.py:train()"]
```
Sources: [tools/train.py:46-164](), [tools/program.py:44-179]()

### Configuration Loading and Merging

The system uses a hierarchical configuration approach where a base YAML file can be overridden by command-line arguments via `ArgsParser` [tools/program.py:44-72]().

| Configuration Source | Function | Description |
|---------------------|----------|-------------|
| YAML Config File | `load_config()` | Primary configuration from `--config` argument [tools/program.py:75-85]() |
| Command-line --opt | `merge_config()` | Dynamic overrides (e.g., `-o Global.batch_size=16`) [tools/program.py:88-115]() |
| Environment Variables | `check_device()` | Hardware detection (GPU, XPU, NPU, MLU, GCU, Metax, Iluvatar) [tools/program.py:118-179]() |
| Pretrained Models | `load_model()` | Checkpoint or pretrained parameter loading [tools/train.py:37]() |

Sources: [tools/program.py:44-115](), [tools/train.py:27-41]()

---

## The program.train Function

The orchestration layer coordinates data iterations, the forward/backward pass, and periodic validation within `tools/program.py` and `tools/train.py`.

### Training Loop Architecture

The training loop iterates through epochs and batches, handling the complexity of mixed precision and distributed synchronization.

### Diagram: Training Loop Execution
```mermaid
graph TB
    subgraph "Training Loop"
        DataLoad["ppocr/data:build_dataloader()"]
        Forward["Model Forward Pass"]
        LossComp["ppocr/losses:build_loss()"]
        Backward["loss.backward()"]
        OptimStep["optimizer.step()"]
        EvalPeriodic["tools/program.py:eval()"]
    end
    
    DataLoad --> Forward
    Forward --> LossComp
    LossComp --> Backward
    Backward --> OptimStep
    OptimStep --> EvalPeriodic
```
Sources: [tools/train.py:46-164](), [tools/eval.py:130-173]()

---

## Training Loop Components

### Forward Pass and Model Input Handling

The training loop handles different model architectures with varying input requirements through conditional logic. Recognition models require dynamic output channel adjustments based on the character dictionary size, which is handled during model construction in `tools/train.py` [tools/train.py:79-140]().

| Model Type | Input Pattern | Code Reference |
|-----------|---------------|----------------|
| **Standard (Detection/Recognition)** | `model(images)` | [tools/train.py:144]() |
| **Table / Extra Input Models** | `model(images, data=batch[1:])` | [tools/eval.py:84-104]() |
| **KIE (Key Information Extraction)** | `model(batch)` | [ppocr/modeling/backbones/__init__.py:122-139]() |

Sources: [tools/train.py:79-144](), [tools/eval.py:84-104](), [ppocr/modeling/backbones/__init__.py:122-139]()

### Loss Computation and Backward Propagation

The loss class is invoked with model predictions and the data batch [tools/train.py:159](). For AMP training, the `GradScaler` scales the loss before backward propagation to maintain numerical stability [tools/eval.py:143-146]().

Sources: [tools/train.py:159](), [tools/eval.py:130-153]()

---

## Distributed Training Support

### Initialization and Configuration

Distributed training is enabled when `config["Global"]["distributed"] = True` [tools/train.py:48](). PaddleOCR uses `paddle.distributed.init_parallel_env()` to set up the collective backend [tools/train.py:49]().

**Key Components**:
- **DataParallel**: Models are wrapped in `paddle.DataParallel` to distribute data across multiple devices [tools/train.py:28-29]().
- **SyncBatchNorm**: Standard Batch Normalization layers are converted to SyncBN via `paddle.nn.SyncBatchNorm.convert_sync_batchnorm` or `naive_sync_bn.convert_syncbn()` [tools/train.py:146-154]().

Sources: [tools/train.py:48-49](), [tools/train.py:146-154]()

---

## Automatic Mixed Precision (AMP)

### AMP Implementation Details

AMP reduces memory usage and accelerates training by using float16/bfloat16 for most operations while maintaining float32 for sensitive calculations.

- **Automatic Casting**: Uses `paddle.amp.auto_cast` during the forward pass to select appropriate precision [tools/eval.py:134-146]().
- **Type Conversion**: The `to_float32()` function recursively converts output tensors back to float32 for stable loss computation and metric calculation [tools/program.py:180-197]().
- **Gradient Scaling**: `paddle.amp.GradScaler` handles loss scaling to prevent gradient underflow during backward passes [tools/eval.py:143-146]().

Sources: [tools/program.py:180-197](), [tools/eval.py:130-153]()

---

## Evaluation During Training

### Periodic Evaluation

The evaluation routine computes metrics such as Accuracy for recognition or Hmean for detection [tools/eval.py:163-173]().

**Key Steps**:
1. `model.eval()`: Sets model to evaluation mode (disabling dropout/BN update) [tools/infer_rec.py:136]().
2. `paddle.no_grad()`: Disables gradient tracking for memory efficiency.
3. `eval_class.get_metric()`: Computes final metrics [tools/eval.py:129]().

Sources: [tools/eval.py:129-177](), [tools/infer_rec.py:136]()

---

## Checkpointing and Model Saving

### save_model Function

The `save_model()` function manages parameter persistence, including model state and optimizer state [ppocr/utils/save_load.py:66-108]().

| Checkpoint Type | Trigger | Code Reference |
|----------------|---------|----------------|
| **Best Model** | Validation metric improvement | [ppocr/utils/save_load.py:159-162]() |
| **Latest Model** | End of each epoch | [ppocr/utils/save_load.py:66]() |
| **Periodic** | Interval steps | [ppocr/utils/save_load.py:66]() |

Sources: [ppocr/utils/save_load.py:66-164](), [tools/train.py:37]()

---

## Key Code Entities Summary

### Primary Orchestration Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `main()` | [tools/train.py:46-164]() | Training entry point and orchestrator setup |
| `main()` | [tools/eval.py:35-177]() | Evaluation entry point |
| `main()` | [tools/export_model.py:28-37]() | Model export script |

### Support Systems

| Function | Location | Purpose |
|----------|----------|---------|
| `to_float32()` | [tools/program.py:180-197]() | Convert AMP tensors to FP32 |
| `check_device()` | [tools/program.py:118-179]() | Validate hardware availability |
| `load_config()` | [tools/program.py:75-85]() | YAML configuration loader |
| `merge_config()` | [tools/program.py:88-115]() | Config override handler |
| `load_model()` | [ppocr/utils/save_load.py:66-108]() | Checkpoint loading handler |

Sources: [tools/program.py:1-193](), [tools/train.py:46-164](), [ppocr/utils/save_load.py:66-108]()

---

# Page: Model Architecture Building

# Model Architecture Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/det/det_r50_drrg_ctw.yml](configs/det/det_r50_drrg_ctw.yml)
- [configs/det/det_repsvtr_db.yml](configs/det/det_repsvtr_db.yml)
- [ppocr/ext_op/__init__.py](ppocr/ext_op/__init__.py)
- [ppocr/ext_op/roi_align_rotated/roi_align_rotated.cu](ppocr/ext_op/roi_align_rotated/roi_align_rotated.cu)
- [ppocr/ext_op/roi_align_rotated/roi_align_rotated.py](ppocr/ext_op/roi_align_rotated/roi_align_rotated.py)
- [ppocr/losses/cls_loss.py](ppocr/losses/cls_loss.py)
- [ppocr/losses/det_drrg_loss.py](ppocr/losses/det_drrg_loss.py)
- [ppocr/losses/rec_ctc_loss.py](ppocr/losses/rec_ctc_loss.py)
- [ppocr/losses/rec_multi_loss.py](ppocr/losses/rec_multi_loss.py)
- [ppocr/modeling/backbones/det_mobilenet_v3.py](ppocr/modeling/backbones/det_mobilenet_v3.py)
- [ppocr/modeling/backbones/det_resnet_vd.py](ppocr/modeling/backbones/det_resnet_vd.py)
- [ppocr/modeling/backbones/rec_mobilenet_v3.py](ppocr/modeling/backbones/rec_mobilenet_v3.py)
- [ppocr/modeling/backbones/rec_resnet_vd.py](ppocr/modeling/backbones/rec_resnet_vd.py)
- [ppocr/modeling/backbones/rec_svtrnet.py](ppocr/modeling/backbones/rec_svtrnet.py)
- [ppocr/modeling/backbones/rec_svtrv2.py](ppocr/modeling/backbones/rec_svtrv2.py)
- [ppocr/modeling/backbones/rec_vit.py](ppocr/modeling/backbones/rec_vit.py)
- [ppocr/modeling/backbones/rec_vit_parseq.py](ppocr/modeling/backbones/rec_vit_parseq.py)
- [ppocr/modeling/heads/rec_cppd_head.py](ppocr/modeling/heads/rec_cppd_head.py)
- [ppocr/modeling/heads/rec_ctc_head.py](ppocr/modeling/heads/rec_ctc_head.py)
- [ppocr/modeling/heads/rec_multi_head.py](ppocr/modeling/heads/rec_multi_head.py)
- [ppocr/modeling/necks/rnn.py](ppocr/modeling/necks/rnn.py)
- [ppocr/optimizer/regularizer.py](ppocr/optimizer/regularizer.py)

</details>



## Purpose and Scope

This page explains the model architecture building system in PaddleOCR, detailing how neural network models are constructed dynamically from YAML configuration files using a factory pattern. It covers the component pipeline (`Transform` → `Backbone` → `Neck` → `Head`), dynamic output channel adjustment, multi-head recognition architectures [ppocr/modeling/heads/rec_multi_head.py:67-153](), distillation models, and key backbone/head implementations.

Sources: [ppocr/modeling/architectures/__init__.py:27-35](), [ppocr/modeling/architectures/base_model.py:21-77](), [ppocr/modeling/heads/rec_multi_head.py:67-153]()

## Model Construction Flow

Model construction proceeds through configuration loading, character count adjustment, and component instantiation via factories.

Title: Model Construction Pipeline
```mermaid
graph TB
    ConfigYAML["YAML_Config_File"]
    LoadConfig["load_model(config, model)<br/>ppocr/utils/save_load.py"]
    AdjustHeadOut["Adjust_Head_out_channels<br/>Based_on_Character_Dict"]
    BuildModel["build_model(config['Architecture'])<br/>ppocr/modeling/architectures/__init__.py"]
    CheckAlgorithm{"algorithm_distillation?"}
    BaseModel["BaseModel(config)<br/>ppocr/modeling/architectures/base_model.py"]
    DistModel["DistillationModel(config)<br/>ppocr/modeling/architectures/distillation_model.py"]
    ReturnModel["Return_model_instance"]

    ConfigYAML --> LoadConfig
    LoadConfig --> AdjustHeadOut
    AdjustHeadOut --> BuildModel
    BuildModel --> CheckAlgorithm
    CheckAlgorithm -->|"No"| BaseModel
    CheckAlgorithm -->|"Yes"| DistModel
    BaseModel --> ReturnModel
    DistModel --> ReturnModel
```

Sources: [ppocr/modeling/architectures/__init__.py:27-35](), [ppocr/modeling/architectures/base_model.py:21-77](), [ppocr/utils/save_load.py:66-169]()

### Construction Stages

| Stage | Function/Module | Purpose |
|-------|----------------|---------|
| **1. Build Model** | `build_model()` in [ppocr/modeling/architectures/__init__.py:27]() | Entry point for architecture instantiation based on the `algorithm` field. |
| **2. Load Params** | `load_model()` in [ppocr/utils/save_load.py:66]() | Load weights from checkpoints or pretrained models into the architecture. |
| **3. Pretrained Init** | `load_pretrained_params()` in [ppocr/utils/save_load.py:172]() | Downloads and assigns pretrained parameters if no checkpoint is found. |
| **4. Static Conversion**| `apply_to_static()` in [ppocr/modeling/architectures/__init__.py:38]() | Optionally converts the dynamic graph model to a static graph for training acceleration. |

Sources: [ppocr/utils/save_load.py:66-181](), [ppocr/modeling/architectures/__init__.py:38-145]()

## Factory Pattern and Component Building

PaddleOCR uses a factory pattern to instantiate sub-modules. The `build_model` function acts as the primary factory, delegating to specialized factories for each component.

Title: Component Factory Association
```mermaid
graph TD
    subgraph FactoryFunctions["Factory Functions"]
        B_B["build_backbone(config)"]
        B_N["build_neck(config)"]
        B_H["build_head(config)"]
        B_T["build_transform(config)"]
    end

    subgraph CodeEntities["Code Entities"]
        MobileNetV3Rec["MobileNetV3<br/>ppocr/modeling/backbones/rec_mobilenet_v3.py"]
        MobileNetV3Det["MobileNetV3<br/>ppocr/modeling/backbones/det_mobilenet_v3.py"]
        CTCHead["CTCHead<br/>ppocr/modeling/heads/rec_ctc_head.py"]
        MultiHead["MultiHead<br/>ppocr/modeling/heads/rec_multi_head.py"]
    end

    B_B -->|"Backbone_Rec"| MobileNetV3Rec
    B_B -->|"Backbone_Det"| MobileNetV3Det
    B_H -->|"CTC_Head"| CTCHead
    B_H -->|"Multi_Head"| MultiHead
```

Sources: [ppocr/modeling/backbones/rec_mobilenet_v3.py:26-36](), [ppocr/modeling/backbones/det_mobilenet_v3.py:37-47](), [ppocr/modeling/heads/rec_ctc_head.py:35-46](), [ppocr/modeling/heads/rec_multi_head.py:67-75]()

### Component Initialization in BaseModel

The `BaseModel` class [ppocr/modeling/architectures/base_model.py:21]() automates the connection between components. It sequentially calls sub-factories and propagates the `out_channels` from one stage to the `in_channels` of the next.

| Component | Factory Function | Propagation Logic |
|-----------|------------------|-------------------|
| **Transform** | `build_transform` | Sets `in_channels` for Backbone if present [ppocr/modeling/architectures/base_model.py:35-47]() |
| **Backbone** | `build_backbone` | Provides `out_channels` to Neck or Head [ppocr/modeling/architectures/base_model.py:50-56]() |
| **Neck** | `build_neck` | Provides `out_channels` to Head [ppocr/modeling/architectures/base_model.py:62-68]() |
| **Head** | `build_head` | Final output layer [ppocr/modeling/architectures/base_model.py:72-76]() |

Sources: [ppocr/modeling/architectures/base_model.py:35-76]()

## Component Pipeline: Transform → Backbone → Neck → Head

The forward pass in `BaseModel` [ppocr/modeling/architectures/base_model.py:80-117]() follows a strict linear sequence where input features flow through optional transforms, feature extraction backbones (e.g., `MobileNetV3` [ppocr/modeling/backbones/rec_mobilenet_v3.py:26](), `ResNet` [ppocr/modeling/backbones/rec_resnet_vd.py:191]()), sequence encoders or necks (`EncoderWithRNN` [ppocr/modeling/necks/rnn.py:46](), `EncoderWithSVTR` [ppocr/modeling/necks/rnn.py:140]()), and classification/decoding heads (`CTCHead` [ppocr/modeling/heads/rec_ctc_head.py:35](), `MultiHead` [ppocr/modeling/heads/rec_multi_head.py:67](), `CPPDHead` [ppocr/modeling/heads/rec_cppd_head.py:209]()).

Sources: [ppocr/modeling/architectures/base_model.py:80-117](), [ppocr/modeling/backbones/rec_mobilenet_v3.py:26-36](), [ppocr/modeling/backbones/rec_resnet_vd.py:191-200](), [ppocr/modeling/necks/rnn.py:46-52](), [ppocr/modeling/necks/rnn.py:140-148](), [ppocr/modeling/heads/rec_ctc_head.py:35-46](), [ppocr/modeling/heads/rec_multi_head.py:67-75](), [ppocr/modeling/heads/rec_cppd_head.py:209-216]()

### Dynamic Output Channel Adjustment

For recognition models, the final output layer (`Head`) must match the number of characters in the provided dictionary. 
- **Recognition Models**: Standard models set `out_channels` to `char_num`.
- **MultiHead Architecture**: `MultiHead` [ppocr/modeling/heads/rec_multi_head.py:67]() constructs an `out_channels_list` to handle multiple decoding heads simultaneously (e.g., CTC, SAR, NRTR).
- **CTC Head**: Instantiated via `CTCHead` [ppocr/modeling/heads/rec_ctc_head.py:35]() using `in_channels` and `out_channels`.

Sources: [ppocr/modeling/heads/rec_multi_head.py:67-133](), [ppocr/modeling/heads/rec_ctc_head.py:35-46]()

## Distillation and Multi-Head Architectures

### DistillationModel and MultiHead Class Mapping

Title: Architecture Mapping for Multi-Head and Distillation
```mermaid
graph TD
    subgraph ArchitecturalContainers["Containers"]
        DistModel["DistillationModel<br/>ppocr/modeling/architectures/distillation_model.py"]
        MultiHead["MultiHead<br/>ppocr/modeling/heads/rec_multi_head.py"]
    end

    subgraph ComponentHeads["Heads and Losses"]
        CTCHead["CTCHead<br/>ppocr/modeling/heads/rec_ctc_head.py"]
        CPPDHead["CPPDHead<br/>ppocr/modeling/heads/rec_cppd_head.py"]
        CTCLoss["CTCLoss<br/>ppocr/losses/rec_ctc_loss.py"]
        ClsLoss["ClsLoss<br/>ppocr/losses/cls_loss.py"]
    end

    DistModel -->|"Manages multiple BaseModel instances"| MultiHead
    MultiHead -->|"Contains"| CTCHead
    CTCHead -->|"Evaluated via"| CTCLoss
    CPPDHead -->|"Calculates attention"| ClsLoss
```

Sources: [ppocr/modeling/architectures/distillation_model.py:29-60](), [ppocr/modeling/heads/rec_multi_head.py:67-133](), [ppocr/modeling/heads/rec_ctc_head.py:35-46](), [ppocr/modeling/heads/rec_cppd_head.py:209-216](), [ppocr/losses/rec_ctc_loss.py:23-46](), [ppocr/losses/cls_loss.py:22-30]()

### Distillation Loss Logic
- **DistillationDMLLoss**: Computes Deep Mutual Learning loss between model pairs.
- **DistillationKLDivLoss**: Provides standard KL divergence between teacher and student logits.
- **Multi-Head Support**: Classes like `CTCHead` [ppocr/modeling/heads/rec_ctc_head.py:35]() and `CTCLoss` [ppocr/losses/rec_ctc_loss.py:23]() handle sequential output mappings.

Sources: [ppocr/modeling/heads/rec_ctc_head.py:35-46](), [ppocr/losses/rec_ctc_loss.py:23-46]()

## Key Model Components

| Component Type | Example Class | Implementation File |
|----------------|---------------|---------------------|
| **Backbone (Rec)** | `MobileNetV3` | [ppocr/modeling/backbones/rec_mobilenet_v3.py:26]() |
| **Backbone (Det)** | `MobileNetV3` | [ppocr/modeling/backbones/det_mobilenet_v3.py:37]() |
| **Backbone (ResNet)** | `ResNet` | [ppocr/modeling/backbones/rec_resnet_vd.py:191]() |
| **Neck (RNN)** | `EncoderWithRNN` | [ppocr/modeling/necks/rnn.py:46]() |
| **Neck (SVTR)** | `EncoderWithSVTR` | [ppocr/modeling/necks/rnn.py:140]() |
| **Head (CTC)** | `CTCHead` | [ppocr/modeling/heads/rec_ctc_head.py:35]() |
| **Head (MultiHead)** | `MultiHead` | [ppocr/modeling/heads/rec_multi_head.py:67]() |
| **Head (CPPD)** | `CPPDHead` | [ppocr/modeling/heads/rec_cppd_head.py:209]() |
| **Loss (CTC)** | `CTCLoss` | [ppocr/losses/rec_ctc_loss.py:23]() |
| **Loss (Cls)** | `ClsLoss` | [ppocr/losses/cls_loss.py:22]() |

Sources: [ppocr/modeling/backbones/rec_mobilenet_v3.py:26](), [ppocr/modeling/backbones/det_mobilenet_v3.py:37](), [ppocr/modeling/backbones/rec_resnet_vd.py:191](), [ppocr/modeling/necks/rnn.py:46](), [ppocr/modeling/necks/rnn.py:140](), [ppocr/modeling/heads/rec_ctc_head.py:35](), [ppocr/modeling/heads/rec_multi_head.py:67](), [ppocr/modeling/heads/rec_cppd_head.py:209](), [ppocr/losses/rec_ctc_loss.py:23](), [ppocr/losses/cls_loss.py:22]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppocr/data/__init__.py](ppocr/data/__init__.py)
- [ppocr/data/imaug/iaa_augment.py](ppocr/data/imaug/iaa_augment.py)
- [ppocr/data/imaug/make_border_map.py](ppocr/data/imaug/make_border_map.py)
- [ppocr/data/imaug/make_pse_gt.py](ppocr/data/imaug/make_pse_gt.py)
- [ppocr/data/imaug/make_shrink_map.py](ppocr/data/imaug/make_shrink_map.py)
- [ppocr/data/imaug/operators.py](ppocr/data/imaug/operators.py)
- [ppocr/data/imaug/random_crop_data.py](ppocr/data/imaug/random_crop_data.py)
- [ppocr/data/imaug/text_image_aug/augment.py](ppocr/data/imaug/text_image_aug/augment.py)
- [ppocr/data/imaug/text_image_aug/warp_mls.py](ppocr/data/imaug/text_image_aug/warp_mls.py)
- [ppocr/data/imaug/unimernet_aug.py](ppocr/data/imaug/unimernet_aug.py)
- [ppocr/data/lmdb_dataset.py](ppocr/data/lmdb_dataset.py)
- [ppocr/data/pubtab_dataset.py](ppocr/data/pubtab_dataset.py)
- [ppocr/data/simple_dataset.py](ppocr/data/simple_dataset.py)
- [ppocr/ext_op/roi_align_rotated/roi_align_rotated.cc](ppocr/ext_op/roi_align_rotated/roi_align_rotated.cc)
- [ppocr/losses/det_basic_loss.py](ppocr/losses/det_basic_loss.py)
- [ppocr/losses/det_db_loss.py](ppocr/losses/det_db_loss.py)
- [ppocr/losses/det_pse_loss.py](ppocr/losses/det_pse_loss.py)
- [ppocr/modeling/backbones/rec_hybridvit.py](ppocr/modeling/backbones/rec_hybridvit.py)
- [ppocr/modeling/backbones/rec_lcnetv3.py](ppocr/modeling/backbones/rec_lcnetv3.py)
- [ppocr/modeling/heads/det_db_head.py](ppocr/modeling/heads/det_db_head.py)
- [ppocr/modeling/heads/det_pse_head.py](ppocr/modeling/heads/det_pse_head.py)
- [ppocr/modeling/heads/rec_ppformulanet_head.py](ppocr/modeling/heads/rec_ppformulanet_head.py)
- [ppocr/modeling/heads/rec_unimernet_head.py](ppocr/modeling/heads/rec_unimernet_head.py)
- [ppocr/modeling/necks/__init__.py](ppocr/modeling/necks/__init__.py)
- [ppocr/modeling/necks/db_fpn.py](ppocr/modeling/necks/db_fpn.py)
- [ppocr/modeling/necks/fpn.py](ppocr/modeling/necks/fpn.py)
- [ppocr/postprocess/pse_postprocess/pse_postprocess.py](ppocr/postprocess/pse_postprocess/pse_postprocess.py)
- [ppocr/utils/iou.py](ppocr/utils/iou.py)
- [tools/naive_sync_bn.py](tools/naive_sync_bn.py)

</details>



## Purpose and Scope

This document describes the data processing pipeline used during model training and evaluation in PaddleOCR. The pipeline encompasses dataset classes (`SimpleDataSet`, `LMDBDataSet`, `MultiScaleDataSet`), asynchronous URL prefetching for remote datasets, operator chains for transformations and augmentation (`create_operators`, `transform`), and batch construction via `build_dataloader`. This subsystem converts raw image files, streams, or key-value stores along with annotations into structured tensor batches ready for neural network consumption.

For information about training orchestration, see [Training Infrastructure and Orchestration](4.1). For details on model configuration files defining dataset specs, see [Model Configuration Files](4.6).

Sources: `ppocr/data/__init__.py:83-154`, `ppocr/data/simple_dataset.py:172-183`, `ppocr/data/lmdb_dataset.py:56-58`

---

## Dataset Architecture Overview

PaddleOCR provides multiple dataset implementations optimized for different storage backends and use cases. All dataset classes inherit from `paddle.io.Dataset` and implement standard dataset traversal and indexing.

### Dataset Class Entity Association (Code Entity Space)

```mermaid
graph TB
    subgraph "Dataset_Factory"
        BuildDataloader["build_dataloader()<br/>ppocr/data/__init__.py"]
        SupportDict["support_dict:<br/>SimpleDataSet, LMDBDataSet<br/>PGDataSet, PubTabDataSet<br/>MultiScaleDataSet, etc."]
    end
    
    subgraph "Core_Dataset_Classes"
        SimpleDataSet["SimpleDataSet<br/>ppocr/data/simple_dataset.py"]
        LMDBDataSet["LMDBDataSet<br/>ppocr/data/lmdb_dataset.py"]
        MultiScaleDataSet["MultiScaleDataSet<br/>ppocr/data/simple_dataset.py"]
        PubTabDataSet["PubTabDataSet<br/>ppocr/data/pubtab_dataset.py"]
    end
    
    subgraph "Common_Components"
        CreateOps["create_operators()<br/>ppocr/data/imaug/__init__.py"]
        Transform["transform(data, ops)<br/>ppocr/data/imaug/__init__.py"]
        GetExtData["get_ext_data()<br/>Sample additional training data"]
    end
    
    subgraph "Output_Entity"
        DataLoader["paddle.io.DataLoader<br/>Batch sampler<br/>Multi-worker loading"]
    end
    
    BuildDataloader --> SupportDict
    SupportDict --> SimpleDataSet
    SupportDict --> LMDBDataSet
    SupportDict --> MultiScaleDataSet
    SupportDict --> PubTabDataSet
    
    SimpleDataSet --> CreateOps
    LMDBDataSet --> CreateOps
    MultiScaleDataSet --> CreateOps
    PubTabDataSet --> CreateOps
    
    CreateOps --> Transform
    Transform --> GetExtData
    GetExtData --> DataLoader
    
    BuildDataloader --> DataLoader
```
Sources: `ppocr/data/__init__.py:83-154`, `ppocr/data/simple_dataset.py:172-174`, `ppocr/data/lmdb_dataset.py:56-58`

### Dataset Class Hierarchy

| Dataset Class | Base Class | Storage Format | Primary Use Case |
|--------------|------------|----------------|------------------|
| `SimpleDataSet` | `paddle.io.Dataset` | Text files with tab-delimited annotations | General detection/recognition `[ppocr/data/simple_dataset.py:172-174]()` |
| `MultiScaleDataSet` | `SimpleDataSet` | Text files + width/height metadata | Recognition with dynamic batching `[ppocr/data/__init__.py:46]()` |
| `LMDBDataSet` | `paddle.io.Dataset` | LMDB key-value database | Large-scale training with fast I/O `[ppocr/data/lmdb_dataset.py:56-58]()` |
| `PubTabDataSet` | `paddle.io.Dataset` | JSON annotations | PubTabNet table structure `[ppocr/data/pubtab_dataset.py:24-25]()` |

Sources: `ppocr/data/__init__.py:36-49`, `ppocr/data/simple_dataset.py:172-174`, `ppocr/data/lmdb_dataset.py:56-58`

---

## Data Loading Workflow and URL Prefetching

The data processing pipeline follows a consistent execution flow across dataset implementations: loading raw data items, resolving remote sources via prefetchers, applying transformation operator sequences, handling exceptions gracefully, and yielding formatted tensors.

### Pipeline Execution Flow

```mermaid
flowchart TD
    Start["Dataset.__getitem__(idx)<br/>ppocr/data/simple_dataset.py"]
    
    subgraph "Data_Source_Access"
        SimpleLoad["SimpleDataSet:<br/>Read label file line<br/>Parse tab-delimited format<br/>Extract img_path, label"]
        LMDBLoad["LMDBDataSet:<br/>Query LMDB by index<br/>Get image bytes + label"]
    end
    
    subgraph "Image_Loading"
        ReadImage["_load_image_bytes()<br/>Read image bytes<br/>ppocr/data/simple_dataset.py"]
        ValidatePath["_img_path_exists()<br/>Check file existence"]
    end
    
    subgraph "Operator_Chain_Application"
        GetExtData["get_ext_data()<br/>Sample additional images<br/>ppocr/data/simple_dataset.py"]
        TransformOps["transform(data, self.ops)<br/>ppocr/data/imaug/__init__.py"]
        
        subgraph "Operator_Sequence_Example"
            DecodeImage["DecodeImage<br/>ppocr/data/imaug/operators.py"]
            Normalize["NormalizeImage<br/>ppocr/data/imaug/operators.py"]
            Resize["Resize or DetResizeForTest<br/>ppocr/data/imaug/operators.py"]
            KeepKeys["KeepKeys<br/>ppocr/data/imaug/operators.py"]
        end
    end
    
    subgraph "Error_Handling"
        CheckOutput["Check if output is None"]
        RetryRandom["Training: random index<br/>Eval: (idx+1) % len"]
    end
    
    Output["Return processed data<br/>List of tensors"]
    
    Start --> SimpleLoad
    Start --> LMDBLoad
    
    SimpleLoad --> ValidatePath
    LMDBLoad --> ReadImage
    
    ValidatePath --> ReadImage
    ReadImage --> GetExtData
    
    GetExtData --> TransformOps
    TransformOps --> DecodeImage
    DecodeImage --> Normalize
    Normalize --> Resize
    Resize --> KeepKeys
    
    KeepKeys --> CheckOutput
    CheckOutput -->|Success| Output
    KeepKeys -->|None| RetryRandom
    RetryRandom --> Start
```
Sources: `ppocr/data/simple_dataset.py:146-181`, `ppocr/data/lmdb_dataset.py:166-181`

### URL Prefetching System
`SimpleDataSet` implements a high-performance URL prefetch cache to accelerate remote dataset training `[ppocr/data/simple_dataset.py:31-66]()`.
- **Per-Worker Cache**: Each DataLoader worker runs as a forked subprocess with an independent `OrderedDict` LRU cache (`_url_cache`) bounded by `_URL_CACHE_MAX = 200` entries `[ppocr/data/simple_dataset.py:34-56]()`.
- **Asynchronous Execution**: A lazy `ThreadPoolExecutor` (`_url_executor`) manages background downloads across up to 4 worker threads `[ppocr/data/simple_dataset.py:68-77]()`.
- **Epoch Scanning**: When epochs transition, `_prefetch_epoch_urls()` scans incoming label indices, submitting the first `_URL_PREFETCH_SUBMIT = 200` remote URLs to the thread pool `[ppocr/data/simple_dataset.py:127-144]()`.
- **Retrieval Logic**: `_load_image_bytes()` checks the local LRU cache first, waits on in-flight `concurrent.futures.Future` objects second, or falls back to synchronous downloading on cold misses `[ppocr/data/simple_dataset.py:146-160]()`.

### Error Recovery Strategy
If image decoding or operator transformations return `None` due to corrupted files or invalid spatial geometry, robust exception handlers trigger:
- **Training Mode**: Automatically samples a random valid index via `self.__getitem__(np.random.randint(self.__len__()))` `[ppocr/data/simple_dataset.py:174]()`.
- **Evaluation Mode**: Advances sequentially or loops to the next sample index via modulo arithmetic `[ppocr/data/simple_dataset.py:173-181]()`.

Sources: `ppocr/data/simple_dataset.py:31-181`, `ppocr/data/lmdb_dataset.py:166-181`

---

## SimpleDataSet and LMDBDataSet Implementation

### SimpleDataSet
`SimpleDataSet` processes tab-delimited text files containing relative paths and associated ground-truth labels `[ppocr/data/simple_dataset.py:172-183]()`. It supports multi-source dataset combination via `label_file_list` and data subsampling via `ratio_list` `[ppocr/data/simple_dataset.py:183-189]()`. It also implements `get_ext_data()` to sample supplementary images required by advanced copy-paste or text line concatenation augmentations `[ppocr/data/simple_dataset.py:130-154]()`.

### LMDBDataSet
`LMDBDataSet` opens hierarchical directory trees of LMDB key-value stores in read-only mode (`readonly=True`, `lock=False`) `[ppocr/data/lmdb_dataset.py:56-90]()`.
- **Traversal Indexing**: Calculates total sample sizes across all discovered LMDB environments, constructing a unified `data_idx_order_list` mapping global indices to `(lmdb_idx, sample_idx)` tuples `[ppocr/data/lmdb_dataset.py:102-116]()`.
- **Secure Unpickling**: Features a strict unpickling wrapper (`_RestrictedDatasetUnpickler`) limiting deserialized global types to primitive data structures (`bytes`, `str`, `list`, `dict`, etc.) to prevent arbitrary code execution during table-structure dataset loading `[ppocr/data/lmdb_dataset.py:41-54]()`.

Sources: `ppocr/data/simple_dataset.py:130-189`, `ppocr/data/lmdb_dataset.py:41-116`

---

## Operator Chain System

The operator chain translates configuration dictionaries into a sequential pipeline of transformation callables.

### Operator Building and Execution

```mermaid
graph LR
    subgraph "Configuration_Space"
        YAMLConfig["YAML Configuration"]
    end
    
    subgraph "Operator_Creation_Logic"
        CreateOps["create_operators()<br/>ppocr/data/imaug/__init__.py"]
        
        subgraph "Operator_Classes"
            Op1["DecodeImage<br/>ppocr/data/imaug/operators.py"]
            Op2["NormalizeImage<br/>ppocr/data/imaug/operators.py"]
            Op3["ToCHWImage<br/>ppocr/data/imaug/operators.py"]
            Op4["KeepKeys<br/>ppocr/data/imaug/operators.py"]
        end
    end
    
    subgraph "Transform_Execution_Space"
        TransformFunc["transform(data, ops)<br/>ppocr/data/imaug/__init__.py"]
    end
    
    YAMLConfig --> CreateOps
    CreateOps --> Op1
    CreateOps --> Op2
    CreateOps --> Op3
    CreateOps --> Op4
    
    Op1 --> TransformFunc
    Op2 --> TransformFunc
    Op3 --> TransformFunc
    Op4 --> TransformFunc
```
Sources: `ppocr/data/imaug/operators.py:31-134`, `ppocr/data/simple_dataset.py:28`

Every operator conforms to a callable interface accepting and returning a `data` dictionary `[ppocr/data/imaug/operators.py:41]()`.

Sources: `ppocr/data/imaug/operators.py:31-134`, `ppocr/data/simple_dataset.py:28`

---

## Core Transform Operators

### DecodeImage
`DecodeImage` parses raw buffer data into OpenCV image matrices `[ppocr/data/imaug/operators.py:31-69]()`.
- Supports `img_mode="GRAY"` (single-channel) or `"RGB"` (color conversion via channel reversal `img[:, :, ::-1]`) `[ppocr/data/imaug/operators.py:45-63]()`.
- Supports `ignore_orientation` flag mapped to `cv2.IMREAD_IGNORE_ORIENTATION` `[ppocr/data/imaug/operators.py:35-53]()`.
- Supports `channel_first` transposition to CHW format `[ppocr/data/imaug/operators.py:65-66]()`.

### NormalizeImage
`NormalizeImage` executes standard channel-wise scaling and normalization: `(img * scale - mean) / std` `[ppocr/data/imaug/operators.py:72-94]()`. Default ImageNet statistics are applied (`mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]`, `scale=1/255.0`) `[ppocr/data/imaug/operators.py:78-80]()`.

### Pad and Resize
- `Pad`: Extends image boundaries using constant border padding (`cv2.copyMakeBorder`) to meet divisibility constraints (`size_div=32`) or fixed target dimensions `[ppocr/data/imaug/operators.py:137-175]()`.
- `Resize`: Scales image arrays and adjusts bounding polygons coordinate-wise by `[ratio_h, ratio_w]` factors `[ppocr/data/imaug/operators.py:178-205]()`.

### KeepKeys
`KeepKeys` filters the data dictionary, retaining only specified tensor keys (e.g., `['image', 'shrink_map', 'shrink_mask']`) and packaging them into a tuple/list for the training loop `[ppocr/data/imaug/operators.py:126-134]()`.

Sources: `ppocr/data/imaug/operators.py:31-175`

---

## Augmentation Strategies

PaddleOCR integrates multiple augmentation engines tailored for text detection, recognition, and document parsing tasks.

| Strategy | Code Entity | Implementation Detail |
|----------|-------------|-----------------------|
| **Albumentations Wrapper** | `AugmenterBuilder` `[ppocr/data/imaug/iaa_augment.py:67]()` | Translates custom imgaug/albumentations YAML specs into `albumentations.Compose` pipelines `[ppocr/data/imaug/iaa_augment.py:67-110]()`. |
| **Shrink Map Generation** | `MakeShrinkMap` `[ppocr/data/imaug/make_shrink_map.py:32]()` | Computes text polygon shrinkage using `pyclipper` and generates binary ground-truth segmentation masks for DBNet `[ppocr/data/imaug/make_shrink_map.py:32-102]()`. |
| **Formula Augmentation** | `unimernet_aug.py` `[ppocr/data/imaug/unimernet_aug.py:1]()` | Specialized morphological transforms (`Erosion`, `Dilation`, `Bitmap`, `Fog`, `Frost`) for formula recognition datasets `[ppocr/data/imaug/unimernet_aug.py:33-200]()`. |

Sources: `ppocr/data/imaug/iaa_augment.py:67-110`, `ppocr/data/imaug/make_shrink_map.py:32-102`, `ppocr/data/imaug/unimernet_aug.py:33-47`

---

## DataLoader Construction

The `build_dataloader()` function instantiates `paddle.io.DataLoader` objects with appropriate batch samplers and hardware placement `[ppocr/data/__init__.py:83-154]()`.
- **Distributed Sampling**: Automatically configures `DistributedBatchSampler` during training across multiple cards, or `BatchSampler` for evaluation `[ppocr/data/__init__.py:120-136]()`.
- **Worker Management**: Configures multiprocessing workers (`num_workers`), shared memory usage (`use_shared_memory`), and persistence (`persistent_workers=True` for training) `[ppocr/data/__init__.py:108-152]()`.

Sources: `ppocr/data/__init__.py:83-154`

---

# Page: Training Loop and Optimization

# Training Loop and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppocr/data/imaug/__init__.py](ppocr/data/imaug/__init__.py)
- [ppocr/data/imaug/label_ops.py](ppocr/data/imaug/label_ops.py)
- [ppocr/data/imaug/rec_img_aug.py](ppocr/data/imaug/rec_img_aug.py)
- [ppocr/losses/__init__.py](ppocr/losses/__init__.py)
- [ppocr/modeling/backbones/__init__.py](ppocr/modeling/backbones/__init__.py)
- [ppocr/modeling/heads/__init__.py](ppocr/modeling/heads/__init__.py)
- [ppocr/optimizer/__init__.py](ppocr/optimizer/__init__.py)
- [ppocr/optimizer/learning_rate.py](ppocr/optimizer/learning_rate.py)
- [ppocr/optimizer/lr_scheduler.py](ppocr/optimizer/lr_scheduler.py)
- [ppocr/optimizer/optimizer.py](ppocr/optimizer/optimizer.py)
- [ppocr/postprocess/__init__.py](ppocr/postprocess/__init__.py)
- [ppocr/postprocess/rec_postprocess.py](ppocr/postprocess/rec_postprocess.py)
- [ppocr/utils/save_load.py](ppocr/utils/save_load.py)
- [tools/eval.py](tools/eval.py)
- [tools/export_model.py](tools/export_model.py)
- [tools/infer_det.py](tools/infer_det.py)
- [tools/infer_rec.py](tools/infer_rec.py)
- [tools/program.py](tools/program.py)
- [tools/train.py](tools/train.py)

</details>



This page provides a technical deep dive into the training loop, optimization strategies, and learning rate scheduling within the PaddleOCR codebase. It details the execution flow from data ingestion to parameter updates, including support for specialized hardware and precision modes.

## Training Loop Architecture

The training system is orchestrated by `tools/program.py`, which contains the core orchestration logic called by the entry-point script `tools/train.py` [tools/train.py:181](). 

### Core Training Flow
The training process follows a standard iterative approach but includes specific routing logic for different OCR tasks (Detection, Recognition, KIE, Table, and Formula). Recognition models often require dynamic adjustment of the output channels based on the character dictionary size [tools/train.py:80-143]().

### Training Loop Execution Logic
The following diagram illustrates the relationship between the high-level orchestration and the low-level execution components.

```mermaid
graph TD
    subgraph "Initialization [tools/train.py]"
        A["main()"] --> B["build_dataloader()"]
        A --> C["build_model()"]
        A --> D["build_loss()"]
        A --> E["build_optimizer()"]
    end

    subgraph "Training Loop [tools/program.py]"
        F["Epoch Loop"] --> G["Batch Loop"]
        G --> H{"AMP Enabled?"}
        H -- "Yes" --> I["paddle.amp.auto_cast()"]
        H -- "No" --> J["Standard Forward"]
        I --> K["model(images)"]
        J --> K
        K --> L["to_float32(preds)"]
        L --> M["loss_class(preds, batch)"]
        M --> N["Backward Pass"]
        N --> O["optimizer.step()"]
        O --> P["lr_scheduler.step()"]
    end

    subgraph "Monitoring & Checkpointing"
        P --> Q["TrainingStats.update()"]
        Q --> R{"Eval Step?"}
        R -- "Yes" --> S["program.eval()"]
        S --> T["save_model()"]
    end
```

Sources: [tools/train.py:46-170](), [tools/program.py:200-450](), [tools/program.py:180-197]()

---

## Optimizer Configuration

PaddleOCR supports various optimizers through a wrapper system that filters for trainable parameters and applies gradient clipping.

### Optimizer Construction
The `build_optimizer` function orchestrates the creation of the learning rate scheduler and the optimizer instance [ppocr/optimizer/__init__.py:34]().

1. **Learning Rate Scheduler**: Built via `build_lr_scheduler` [ppocr/optimizer/__init__.py:39]().
2. **Regularization**: Weight decay is applied if specified in the configuration [ppocr/optimizer/__init__.py:42-53]().
3. **Gradient Clipping**: Supports `clip_norm` and `clip_norm_global` to prevent gradient explosion [ppocr/optimizer/__init__.py:55-62]().

### Supported Optimizers
| Class Name | Implementation File | Base Paddle API |
| :--- | :--- | :--- |
| `Adam` | `ppocr/optimizer/optimizer.py` | `paddle.optimizer.Adam` |
| `Momentum` | `ppocr/optimizer/optimizer.py` | `paddle.optimizer.Momentum` |
| `RMSProp` | `ppocr/optimizer/optimizer.py` | `paddle.optimizer.RMSProp` |
| `Adadelta` | `ppocr/optimizer/optimizer.py` | `paddle.optimizer.Adadelta` |

Sources: [ppocr/optimizer/__init__.py:34-66](), [ppocr/optimizer/optimizer.py:22-140]()

---

## Learning Rate Scheduling

The learning rate is updated at the end of every batch iteration within the training loop [tools/program.py:448-449](). PaddleOCR implements several advanced schedules beyond standard Paddle defaults.

### Common Schedulers
* **Cosine**: `CosineAnnealingDecay` with optional linear warmup [ppocr/optimizer/learning_rate.py:44]().
* **Linear**: Polynomial decay with power=1.0 [ppocr/optimizer/learning_rate.py:22]().
* **OneCycle**: Implements the 1cycle policy for fast convergence [ppocr/optimizer/lr_scheduler.py:45]().
* **Piecewise**: Step-based decay at specific boundaries [ppocr/optimizer/lr_scheduler.py:23]().

### Warmup Logic
Most schedulers integrate a `warmup_epoch` or `warmup_step` parameter. During the warmup phase, the learning rate increases linearly from a small value to the base learning rate to stabilize early training.

Sources: [ppocr/optimizer/learning_rate.py:22-70](), [ppocr/optimizer/lr_scheduler.py:23-100](), [tools/program.py:448-449]()

---

## Gradient Scaling and Mixed Precision (AMP)

To optimize training speed and memory on modern GPUs and other accelerators, PaddleOCR utilizes Automatic Mixed Precision (AMP).

### AMP Implementation Detail
In `tools/program.py`, the training step uses `paddle.amp.GradScaler` [tools/program.py:339]() to manage loss scaling, preventing numerical underflow in FP16 gradients.

1. **Auto Cast**: Operations are wrapped in `paddle.amp.auto_cast` [tools/program.py:341]().
2. **Float32 Conversion**: Predictions are cast back to `float32` via `to_float32()` before loss calculation to ensure mathematical stability [tools/program.py:343](), [tools/program.py:180-197]().
3. **Scaling**: The loss is scaled before the backward pass: `scaler.scale(avg_loss).backward()` [tools/program.py:368]().
4. **Minimization**: The scaler updates the optimizer: `scaler.minimize(optimizer, scaled_avg_loss)` [tools/program.py:369]().

Sources: [tools/program.py:339-369](), [tools/program.py:180-197]()

---

## Checkpointing and Best Model Selection

PaddleOCR maintains a `best_model_dict` to track the highest performing model based on a specific evaluation metric (`main_indicator`).

### Checkpointing Logic
* **Periodic Saving**: Models are saved every `save_epoch_step` [tools/program.py:596]().
* **Best Model Tracking**: After evaluation, if the current metric exceeds the previous best, the model is saved with the suffix `best_accuracy` [tools/program.py:539-559]().
* **State Persistence**: The system saves `.pdparams` (weights), `.pdopt` (optimizer state), and `.states` (epoch and metric metadata) [ppocr/utils/save_load.py:156-163]().

### Model Loading
The `load_model` function in `ppocr/utils/save_load.py` [ppocr/utils/save_load.py:66]() handles resuming training:
1. Loading weights into the model [ppocr/utils/save_load.py:118-140]().
2. Restoring optimizer states to ensure continuity in momentum and adaptive LR [ppocr/utils/save_load.py:145-148]().
3. Recovering the start epoch and best metric from `.states` files [ppocr/utils/save_load.py:156-162]().
4. Restoring Exponential Moving Average (EMA) weights if enabled [ppocr/utils/save_load.py:166-181]().

Sources: [tools/program.py:501-590](), [ppocr/utils/save_load.py:66-181]()

---

## Training System Component Map

The following diagram maps the training loop concepts to the specific code entities and data flow patterns used in the repository, bridging natural language concepts to concrete code entities.

```mermaid
classDiagram
    class TrainingLoop {
        +tools/program.py train()
        +tools/program.py eval()
        +tools/program.py to_float32()
    }
    class OptimizerManager {
        +ppocr/optimizer/optimizer.py Adam
        +ppocr/optimizer/optimizer.py Momentum
        +ppocr/optimizer/__init__.py build_optimizer()
    }
    class LRScheduler {
        +ppocr/optimizer/learning_rate.py Cosine
        +ppocr/optimizer/lr_scheduler.py OneCycleDecay
        +ppocr/optimizer/__init__.py build_lr_scheduler()
    }
    class StatTracker {
        +ppocr/utils/stats.py TrainingStats
        +ppocr/utils/utility.py AverageMeter
        +ppocr/utils/loggers.py Loggers
    }
    class CheckpointHandler {
        +ppocr/utils/save_load.py load_model()
        +ppocr/utils/save_load.py save_model()
        +tools/program.py save_model()
    }

    TrainingLoop --> OptimizerManager : "invokes optimizer.step()"
    OptimizerManager --> LRScheduler : "updates LR via scheduler"
    TrainingLoop --> StatTracker : "logs via TrainingStats"
    TrainingLoop --> CheckpointHandler : "saves best_accuracy model"
```

Sources: [tools/program.py:200-659](), [ppocr/optimizer/__init__.py:34-66](), [ppocr/utils/save_load.py:66-181](), [tools/train.py:162-170]()

---

# Page: Loss Functions and Metrics

# Loss Functions and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/PaddleOCR_DBNet/data_loader/modules/make_shrink_map.py](benchmark/PaddleOCR_DBNet/data_loader/modules/make_shrink_map.py)
- [configs/det/det_mv3_pse.yml](configs/det/det_mv3_pse.yml)
- [configs/det/det_r50_vd_dcn_fce_ctw.yml](configs/det/det_r50_vd_dcn_fce_ctw.yml)
- [configs/det/det_r50_vd_pse.yml](configs/det/det_r50_vd_pse.yml)
- [ppocr/data/imaug/east_process.py](ppocr/data/imaug/east_process.py)
- [ppocr/data/imaug/sast_process.py](ppocr/data/imaug/sast_process.py)
- [ppocr/losses/basic_loss.py](ppocr/losses/basic_loss.py)
- [ppocr/losses/combined_loss.py](ppocr/losses/combined_loss.py)
- [ppocr/losses/distillation_loss.py](ppocr/losses/distillation_loss.py)
- [ppocr/metrics/__init__.py](ppocr/metrics/__init__.py)
- [ppocr/metrics/cls_metric.py](ppocr/metrics/cls_metric.py)
- [ppocr/metrics/det_metric.py](ppocr/metrics/det_metric.py)
- [ppocr/metrics/rec_metric.py](ppocr/metrics/rec_metric.py)
- [ppocr/modeling/architectures/base_model.py](ppocr/modeling/architectures/base_model.py)
- [ppocr/modeling/architectures/distillation_model.py](ppocr/modeling/architectures/distillation_model.py)
- [ppocr/postprocess/db_postprocess.py](ppocr/postprocess/db_postprocess.py)
- [ppocr/postprocess/pse_postprocess/pse/README.md](ppocr/postprocess/pse_postprocess/pse/README.md)

</details>



## Purpose and Scope

This document covers the loss functions and evaluation metrics used in PaddleOCR's training system. Loss functions define the optimization objective during training, while metrics quantify model performance during evaluation. The system is designed with a factory pattern, using `build_loss` and `build_metric` to instantiate components based on YAML configurations.

---

## Loss Function System Architecture

PaddleOCR provides a modular loss function system that supports multiple task types (detection, recognition, classification, KIE, table recognition) and advanced training techniques like distillation and multi-loss combinations.

### Loss Function Builder and Mapping

The loss builder maps configuration names to specific implementation classes using factory functions.

**Loss Function Builder Mapping**

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        N_Det[""Text Detection Losses""]
        N_Rec[""Text Recognition Losses""]
        N_Dist[""Knowledge Distillation""]
    end

    subgraph "Code_Entity_Space"
        Config[""YAML Loss Config""]
        Builder["""build_loss()"""]
        DBLoss["""ppocr.losses.det_db_loss.DBLoss""]
        CTCLoss["""ppocr.losses.rec_ctc_loss.CTCLoss""]
        DistDMLLoss["""ppocr.losses.distillation_loss.DistillationDMLLoss""]
        CombinedLoss["""ppocr.losses.combined_loss.CombinedLoss""]
    end

    N_Det --> Config
    N_Rec --> Config
    N_Dist --> Config

    Config --> Builder
    Builder --> DBLoss
    Builder --> CTCLoss
    Builder --> DistDMLLoss
    Builder --> CombinedLoss
```

Sources: [ppocr/losses/combined_loss.py:43-84](), [ppocr/losses/distillation_loss.py:45-141](), [ppocr/losses/distillation_loss.py:143-210]()

### Loss Computation in Training Loop

The `BaseModel` handles the forward pass [ppocr/modeling/architectures/base_model.py:80-117](), and the training loop integrates loss computation. The `CombinedLoss` class allows for the aggregation of multiple loss functions, which is common in distillation and multi-head architectures.

```mermaid
graph LR
    BaseModel[""BaseModel.forward()""]
    LossFunc[""CombinedLoss.forward()""]
    
    BaseModel -->|"predicts"| LossFunc
    BatchData[""Batch_Labels""] --> LossFunc
    
    subgraph "Internal_Aggregation"
        L1[""loss_func_1""]
        L2[""loss_func_2""]
    end
    
    LossFunc --> L1
    LossFunc --> L2
    L1 --> Total[""loss_dict['loss']""]
    L2 --> Total
```

Sources: [ppocr/modeling/architectures/base_model.py:80-117](), [ppocr/losses/combined_loss.py:66-84]()

---

## Detection Loss Functions

Detection models optimize text region localization. Different algorithms utilize specific loss components to handle text of various shapes and scales.

### DB Loss (Differentiable Binarization)

`DBLoss` is used for models like PP-OCRv3/v4/v5/v6 detection. It optimizes three primary maps:
1. **Probability Map (shrink_maps)**: Optimized using `BalanceLoss` which performs hard negative mining.
2. **Threshold Map (threshold_maps)**: Optimized using `MaskL1Loss`.
3. **Binary Map (binary_maps)**: Optimized using `DiceLoss` to ensure the differentiable binarization matches the shrink mask.

It also supports auxiliary losses for intermediate feature maps (`p2`, `p3`, `p4`).

Sources: [ppocr/losses/det_db_loss.py:29-146](), [ppocr/losses/det_basic_loss.py:29-151]()

### PSE Loss (Progressive Scale Expansion)

`PSELoss` implements the loss for the PSENet algorithm. It calculates a combination of `loss_text` (for the complete text region) and `loss_kernels` (for various scaled kernels) using a custom `dice_loss` implementation. It utilizes Online Hard Example Mining (OHEM) to handle pixel-level sample imbalance.

Sources: [configs/det/det_r50_vd_pse.yml:33-39]()

---

## Recognition Loss Functions

Recognition models map image features to character sequences. The system supports CTC-based, Attention-based, and multi-head recognition losses.

### CTC Loss (Connectionist Temporal Classification)

`CTCLoss` is the standard for non-aligned sequence recognition. In PaddleOCR, recognition heads like `CTCHead` output logits which are processed by `CTCLoss` during training. For distillation, specialized distillation CTC losses are used [ppocr/losses/combined_loss.py:23-23]().

Sources: [ppocr/losses/distillation_loss.py:21-21](), [ppocr/modeling/architectures/base_model.py:98-108](), [ppocr/losses/combined_loss.py:23-23]()

### SAR and Basic Losses

* **SARLoss**: Used for the "Show, Attend and Read" algorithm [ppocr/losses/distillation_loss.py:22-22]().
* **CELoss**: Standard Cross-Entropy loss with optional label smoothing via `_labelsmoothing` [ppocr/losses/basic_loss.py:24-54]().
* **DistanceLoss**: Supports `l1`, `l2` (MSE), and `smooth_l1` modes [ppocr/losses/basic_loss.py:136-154]().
* **KLDivLoss**: Standard KL divergence implementation for distillation [ppocr/losses/basic_loss.py:173-197]().

Sources: [ppocr/losses/distillation_loss.py:21-22](), [ppocr/losses/basic_loss.py:24-54](), [ppocr/losses/basic_loss.py:136-154](), [ppocr/losses/basic_loss.py:173-197]()

---

## Advanced Loss Techniques

### Knowledge Distillation Losses

PaddleOCR uses specialized distillation architectures where `DistillationModel` [ppocr/modeling/architectures/distillation_model.py:29-60]() manages multiple sub-models. Distillation is implemented via specialized loss classes:

* **DistillationDMLLoss**: Implements Deep Mutual Learning using KL divergence between model pairs [ppocr/losses/distillation_loss.py:45-141]().
* **DistillationKLDivLoss**: Wraps standard KL divergence for distillation workflows, supporting `multi_head` and `maps_name` slicing [ppocr/losses/distillation_loss.py:143-210]().
* **DKDLoss**: Decoupled Knowledge Distillation, separating target and non-target class information [ppocr/losses/basic_loss.py:199-247]().
* **DMLLoss**: The base implementation of Deep Mutual Learning, supporting `softmax` or `sigmoid` activations [ppocr/losses/basic_loss.py:95-134]().

Sources: [ppocr/losses/distillation_loss.py:45-210](), [ppocr/losses/basic_loss.py:95-247](), [ppocr/modeling/architectures/distillation_model.py:29-60]()

### Combined Loss

The `CombinedLoss` class allows the training system to use multiple weighted loss functions by iterating through a `loss_config_list` [ppocr/losses/combined_loss.py:49-64](). It aggregates individual losses into a single `loss_dict["loss"]` [ppocr/losses/combined_loss.py:83-84]().

Sources: [ppocr/losses/combined_loss.py:43-84]()

---

## Metric System Architecture (`build_metric`)

Metrics are used during evaluation to determine model quality. All metrics follow a standard interface with `__call__`, `get_metric`, and `reset` methods instantiated via `build_metric` [ppocr/metrics/__init__.py:37-62]().

### Metric System Mapping

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        N_RecEval[""Sequence Recognition Evaluation""]
        N_DetEval[""Polygon Detection Evaluation""]
        N_TableEval[""Table Structure & Content Evaluation""]
    end

    subgraph "Code_Entity_Space"
        Config[""Metric Config""]
        Builder["""build_metric()"""]
        RecM["""ppocr.metrics.rec_metric.RecMetric""]
        DetM["""ppocr.metrics.det_metric.DetMetric""]
        TableM["""ppocr.metrics.table_metric.TableMetric""]
    end

    N_RecEval --> Config
    N_DetEval --> Config
    N_TableEval --> Config

    Config --> Builder
    Builder --> RecM
    Builder --> DetM
    Builder --> TableM
```

Sources: [ppocr/metrics/__init__.py:37-62](), [ppocr/metrics/rec_metric.py:23-80](), [ppocr/metrics/det_metric.py:24-72]()

### Recognition Metrics (`RecMetric`)

`RecMetric` provides sequence-level evaluation, calculating accuracy and normalized edit distance [ppocr/metrics/rec_metric.py:23-80]().

| Metric | Implementation | Description |
| :--- | :--- | :--- |
| **acc** | `correct_num / all_num` | Percentage of images where the entire string matches perfectly [ppocr/metrics/rec_metric.py:70](). |
| **norm_edit_dis** | `1 - (norm_edit_dis / all_num)` | 1 minus the normalized Levenshtein distance [ppocr/metrics/rec_metric.py:71](). |

Sources: [ppocr/metrics/rec_metric.py:23-80]()

### Detection Metrics (`DetMetric`)

`DetMetric` utilizes `DetectionIoUEvaluator` to calculate Precision, Recall, and H-mean (F1-score) based on Intersection over Union (IoU) of polygons [ppocr/metrics/det_metric.py:24-72]().

* **DetMetric**: Standard detection evaluator [ppocr/metrics/det_metric.py:24-72]().
* **DetFCEMetric**: Evaluates detection at multiple score thresholds (0.3 to 0.9) to analyze performance curves [ppocr/metrics/det_metric.py:74-153]().

Sources: [ppocr/metrics/det_metric.py:24-153]()

### Specialized Metrics

* **CANMetric**: Used for mathematical formula recognition, calculating `word_rate` and `exp_rate` based on `SequenceMatcher` ratios [ppocr/metrics/rec_metric.py:116-170]().
* **LaTeXOCRMetric**: Specifically for LaTeX output, supporting BLEU score via `compute_bleu_score` and edit distance calculations [ppocr/metrics/rec_metric.py:183-212]().
* **CNTMetric**: A simple counter-based accuracy metric for classification or simple tasks [ppocr/metrics/rec_metric.py:81-114]().

Sources: [ppocr/metrics/rec_metric.py:81-212]()

---

## Table Recognition Metrics (TEDS)

For table recognition, PaddleOCR evaluates both the structure and the cell content using **TEDS** (Tree Edit Distance-based Similarity).

| Component | Logic | Code Entity |
| :--- | :--- | :--- |
| **Structure** | Tree edit distance between HTML structures | `TEDS.evaluate` |
| **Content** | Normalized edit distance of text within cells | `Levenshtein.normalized_distance` |

The `TEDS` metric converts HTML to a tree format and computes distance, penalizing both structural mismatches and incorrect cell text.

Sources: [ppocr/metrics/rec_metric.py:15-20](), [ppocr/metrics/__init__.py:38-54]()

---

## Summary Table: Task to Code Entity Mapping

| Task | Builder Key | Implementation Class | Metric Class |
| :--- | :--- | :--- | :--- |
| **Text Detection** | `DBLoss` | `ppocr.losses.det_db_loss.DBLoss` | `DetMetric` |
| **Text Recognition** | `CTCLoss` | `ppocr.losses.rec_ctc_loss.CTCLoss` | `RecMetric` |
| **Distillation** | `CombinedLoss` | `ppocr.losses.combined_loss.CombinedLoss` | `DistillationMetric` |
| **Formula** | `CANMetric` | N/A (Metric Only) | `CANMetric` |
| **LaTeX OCR** | `LaTeXOCRMetric` | N/A (Metric Only) | `LaTeXOCRMetric` |
| **Table Recognition**| `TableMetric` | N/A (Metric Only) | `TableMetric` |

Sources: [ppocr/losses/combined_loss.py:43-84](), [ppocr/metrics/rec_metric.py:23-110](), [ppocr/metrics/__init__.py:38-54]()

---

# Page: Model Configuration Files

# Model Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/det/ch_ppocr_v2.0/ch_det_mv3_db_v2.0.yml](configs/det/ch_ppocr_v2.0/ch_det_mv3_db_v2.0.yml)
- [configs/det/ch_ppocr_v2.0/ch_det_res18_db_v2.0.yml](configs/det/ch_ppocr_v2.0/ch_det_res18_db_v2.0.yml)
- [configs/det/det_mv3_db.yml](configs/det/det_mv3_db.yml)
- [configs/det/det_mv3_east.yml](configs/det/det_mv3_east.yml)
- [configs/det/det_r50_vd_db.yml](configs/det/det_r50_vd_db.yml)
- [configs/det/det_r50_vd_east.yml](configs/det/det_r50_vd_east.yml)
- [configs/det/det_r50_vd_sast_icdar15.yml](configs/det/det_r50_vd_sast_icdar15.yml)
- [configs/det/det_r50_vd_sast_totaltext.yml](configs/det/det_r50_vd_sast_totaltext.yml)
- [configs/rec/ch_ppocr_v2.0/rec_chinese_common_train_v2.0.yml](configs/rec/ch_ppocr_v2.0/rec_chinese_common_train_v2.0.yml)
- [configs/rec/ch_ppocr_v2.0/rec_chinese_lite_train_v2.0.yml](configs/rec/ch_ppocr_v2.0/rec_chinese_lite_train_v2.0.yml)
- [configs/rec/rec_icdar15_train.yml](configs/rec/rec_icdar15_train.yml)
- [configs/rec/rec_mv3_none_bilstm_ctc.yml](configs/rec/rec_mv3_none_bilstm_ctc.yml)
- [configs/rec/rec_mv3_none_none_ctc.yml](configs/rec/rec_mv3_none_none_ctc.yml)
- [configs/rec/rec_mv3_tps_bilstm_att.yml](configs/rec/rec_mv3_tps_bilstm_att.yml)
- [configs/rec/rec_mv3_tps_bilstm_ctc.yml](configs/rec/rec_mv3_tps_bilstm_ctc.yml)
- [configs/rec/rec_r34_vd_none_bilstm_ctc.yml](configs/rec/rec_r34_vd_none_bilstm_ctc.yml)
- [configs/rec/rec_r34_vd_none_none_ctc.yml](configs/rec/rec_r34_vd_none_none_ctc.yml)
- [configs/rec/rec_r34_vd_tps_bilstm_att.yml](configs/rec/rec_r34_vd_tps_bilstm_att.yml)
- [configs/rec/rec_r34_vd_tps_bilstm_ctc.yml](configs/rec/rec_r34_vd_tps_bilstm_ctc.yml)

</details>



Model configuration files are YAML files that define all aspects of model training, evaluation, and inference in PaddleOCR. They provide a declarative way to specify model architecture, training hyperparameters, data processing pipelines, and evaluation metrics without modifying code.

For information about training orchestration that uses these configurations, see page 4.1. For how model architectures are constructed from these configs, see page 4.2. For data processing pipelines driven by these configs, see page 4.3.

---

## Configuration File Structure

Configuration files follow a hierarchical structure with eight top-level sections (`Global`, `Architecture`, `Loss`, `Optimizer`, `PostProcess`, `Metric`, `Train`, `Eval`). These sections are parsed and used to instantiate the corresponding components via factory functions in the `ppocr` module.

```mermaid
graph TB
    ConfigFile["YAML Config File\n(e.g. configs/det/det_mv3_db.yml)"]

    Global["Global\nTraining control & paths"]
    Architecture["Architecture\nModel structure"]
    Loss["Loss\nLoss functions"]
    Optimizer["Optimizer\nOptimization strategy"]
    PostProcess["PostProcess\nOutput decoding"]
    Metric["Metric\nEvaluation metrics"]
    Train["Train\nTraining data pipeline"]
    Eval["Eval\nEvaluation data pipeline"]

    ConfigFile --> Global
    ConfigFile --> Architecture
    ConfigFile --> Loss
    ConfigFile --> Optimizer
    ConfigFile --> PostProcess
    ConfigFile --> Metric
    ConfigFile --> Train
    ConfigFile --> Eval

    Architecture --> Transform["Transform\n(optional)"]
    Architecture --> Backbone["Backbone"]
    Architecture --> Neck["Neck\n(optional)"]
    Architecture --> Head["Head"]

    Train --> TrainDataset["dataset\nname, data_dir, label_file_list"]
    Train --> TrainTransforms["transforms\nAugmentation pipeline"]
    Train --> TrainLoader["loader\nbatch_size_per_card, shuffle, num_workers"]

    Eval --> EvalDataset["dataset\nname, data_dir, label_file_list"]
    Eval --> EvalTransforms["transforms\nPreprocessing only"]
    Eval --> EvalLoader["loader\nshuffle: False"]
```

**Diagram: YAML Config File — Top-Level Sections and Subsections**

Sources: [configs/det/det_mv3_db.yml:1-133](), [configs/det/det_r50_vd_db.yml:1-128](), [configs/rec/rec_icdar15_train.yml:1-99]()

---

## Global Section

The `Global` section controls training execution, device settings, logging, checkpoint management, and task-specific settings shared across all pipeline stages.

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `use_gpu` | bool | Enable GPU training | `true` [configs/det/det_mv3_db.yml:2]() |
| `epoch_num` | int | Total training epochs | `1200` [configs/det/det_mv3_db.yml:5]() |
| `save_model_dir` | str | Checkpoint output directory | `./output/db_mv3/` [configs/det/det_mv3_db.yml:8]() |
| `eval_batch_step` | list[int] | Evaluation schedule `[start_iter, interval]` | `[0, 2000]` [configs/rec/rec_icdar15_train.yml:9]() |
| `character_dict_path` | str | Path to character dictionary | `ppocr/utils/en_dict.txt` [configs/rec/rec_icdar15_train.yml:17]() |
| `max_text_length` | int | Maximum sequence length | `25` [configs/rec/rec_icdar15_train.yml:18]() |
| `pretrained_model` | str | Path to pretrained weights | `./pretrain_models/ResNet50_vd_ssld_pretrained` [configs/det/det_r50_vd_db.yml:11]() |

Sources: [configs/det/det_mv3_db.yml:1-18](), [configs/rec/rec_icdar15_train.yml:1-21](), [configs/det/det_r50_vd_db.yml:1-17]()

---

## Architecture Section

The `Architecture` section defines the neural network structure using a modular pattern. The code uses these parameters to instantiate models via factory builders, mapping declarative YAML names directly to execution classes.

```mermaid
graph LR
    Input["Input Image"]
    
    subgraph "Natural Language Space (YAML)"
        YAMLConfig["Architecture:\n  algorithm: DB\n  Backbone: MobileNetV3\n  Neck: DBFPN\n  Head: DBHead"]
    end
    
    subgraph "Code Entity Space (ppocr/modeling)"
        Transform["Transform\n(optional TPS)"]
        Backbone["MobileNetV3\n[ppocr/modeling/backbones/det_mobilenet_v3.py]()"]
        Neck["DBFPN\n[ppocr/modeling/necks/det_db_fpn.py]()"]
        Head["DBHead\n[ppocr/modeling/heads/det_db_head.py]()"]
    end
    
    YAMLConfig --> Transform
    Transform --> Backbone
    Backbone --> Neck
    Neck --> Head
    Head --> Output["Prediction Maps"]
```

**Diagram: Architecture Configuration Mapping to Code Entities**

**Key Components and Implementations:**
*   **Transform**: Optional spatial transformation like `TPS` (Thin Plate Spline) [configs/rec/rec_mv3_tps_bilstm_ctc.yml:37]().
*   **Backbone**: Feature extractors like `MobileNetV3` [configs/det/det_mv3_db.yml:25]() or `ResNet_vd` [configs/det/det_r50_vd_db.yml:23]().
*   **Neck**: Aggregates features, such as `DBFPN` for detection [configs/det/det_mv3_db.yml:29]() or `SequenceEncoder` for recognition [configs/rec/rec_icdar15_train.yml:42]().
*   **Head**: Task-specific prediction layers like `DBHead` [configs/det/det_mv3_db.yml:32]() or `CTCHead` [configs/rec/rec_icdar15_train.yml:46]().

Sources: [configs/det/det_mv3_db.yml:20-33](), [configs/rec/rec_icdar15_train.yml:33-47](), [configs/rec/rec_mv3_tps_bilstm_ctc.yml:33-51]()

---

## Optimizer Section

The `Optimizer` section configures the optimization algorithm and learning rate strategy. PaddleOCR parses this to instantiate `paddle.optimizer` objects.

```mermaid
graph TD
    OptBlock["Optimizer Config Block\n(YAML)"]
    
    subgraph "Factory Mapping"
        Name["name: Adam"]
        LR_Config["lr: learning_rate: 0.001"]
        Reg_Config["regularizer: L2"]
    end
    
    subgraph "PaddlePaddle API"
        Adam["paddle.optimizer.Adam"]
        L2["paddle.regularizer.L2Decay"]
        Sched["paddle.optimizer.lr.LRScheduler"]
    end
    
    OptBlock --> Name
    OptBlock --> LR_Config
    OptBlock --> Reg_Config
    Name --> Adam
    LR_Config --> Sched
    Reg_Config --> L2
```

**Diagram: Optimizer Configuration to Code Entity Mapping**

Most configurations utilize the `Adam` optimizer [configs/det/det_mv3_db.yml:44](). Learning rate strategies include static rates [configs/det/det_mv3_db.yml:47-48](). Regularization is typically `L2` decay [configs/det/det_mv3_db.yml:50-51]().

Sources: [configs/rec/rec_icdar15_train.yml:23-31](), [configs/det/det_mv3_db.yml:43-51]()

---

## Data Pipeline (Train and Eval)

The `Train` and `Eval` sections define how data is loaded and transformed. They specify the dataset class and an ordered list of `transforms`.

**Dataset Types:**
*   `SimpleDataSet`: Standard text-based label files [configs/det/det_mv3_db.yml:66]().
*   `LMDBDataSet`: High-performance binary format for recognition [configs/rec/rec_mv3_none_bilstm_ctc.yml:61]().

**Transformation Chains:**
1.  **Detection**: Includes `IaaAugment` [configs/det/det_mv3_db.yml:76](), `EastRandomCropData` [configs/det/det_mv3_db.yml:81](), and `MakeShrinkMap` [configs/det/det_mv3_db.yml:89]().
2.  **Recognition**: Includes `RecResizeImg` [configs/rec/rec_icdar15_train.yml:69]() and `CTCLabelDecode` [configs/rec/rec_icdar15_train.yml:68]().

Sources: [configs/det/det_mv3_db.yml:64-133](), [configs/rec/rec_icdar15_train.yml:59-99](), [configs/rec/rec_mv3_none_bilstm_ctc.yml:59-95]()

---

## PostProcess and Metric Sections

These sections define the logic for converting model raw output into human-readable results and calculating performance indicators.

| Task | PostProcess | Metric | Indicator |
|------|-------------|--------|-----------|
| **Detection (DB)** | `DBPostProcess` [configs/det/det_mv3_db.yml:54]() | `DetMetric` [configs/det/det_mv3_db.yml:61]() | `hmean` [configs/det/det_mv3_db.yml:62]() |
| **Recognition (CRNN)** | `CTCLabelDecode` [configs/rec/rec_icdar15_train.yml:53]() | `RecMetric` [configs/rec/rec_icdar15_train.yml:56]() | `acc` [configs/rec/rec_icdar15_train.yml:57]() |
| **Detection (SAST)** | `SASTPostProcess` [configs/det/det_r50_vd_sast_icdar15.yml:48]() | `DetMetric` [configs/det/det_r50_vd_sast_icdar15.yml:56]() | `hmean` [configs/det/det_r50_vd_sast_icdar15.yml:57]() |

Sources: [configs/det/det_mv3_db.yml:53-62](), [configs/rec/rec_icdar15_train.yml:52-57](), [configs/det/det_r50_vd_sast_icdar15.yml:47-57]()

---

# Page: Model Checkpointing and Export

# Model Checkpointing and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppocr/data/imaug/__init__.py](ppocr/data/imaug/__init__.py)
- [ppocr/data/imaug/label_ops.py](ppocr/data/imaug/label_ops.py)
- [ppocr/data/imaug/rec_img_aug.py](ppocr/data/imaug/rec_img_aug.py)
- [ppocr/data/latexocr_dataset.py](ppocr/data/latexocr_dataset.py)
- [ppocr/losses/__init__.py](ppocr/losses/__init__.py)
- [ppocr/metrics/bleu.py](ppocr/metrics/bleu.py)
- [ppocr/modeling/architectures/__init__.py](ppocr/modeling/architectures/__init__.py)
- [ppocr/modeling/backbones/__init__.py](ppocr/modeling/backbones/__init__.py)
- [ppocr/modeling/backbones/rec_resnetv2.py](ppocr/modeling/backbones/rec_resnetv2.py)
- [ppocr/modeling/heads/__init__.py](ppocr/modeling/heads/__init__.py)
- [ppocr/modeling/heads/rec_latexocr_head.py](ppocr/modeling/heads/rec_latexocr_head.py)
- [ppocr/postprocess/__init__.py](ppocr/postprocess/__init__.py)
- [ppocr/postprocess/rec_postprocess.py](ppocr/postprocess/rec_postprocess.py)
- [ppocr/utils/export_model.py](ppocr/utils/export_model.py)
- [ppocr/utils/formula_utils/math_txt2pkl.py](ppocr/utils/formula_utils/math_txt2pkl.py)
- [ppocr/utils/save_load.py](ppocr/utils/save_load.py)
- [tools/eval.py](tools/eval.py)
- [tools/export_model.py](tools/export_model.py)
- [tools/infer_det.py](tools/infer_det.py)
- [tools/infer_rec.py](tools/infer_rec.py)
- [tools/program.py](tools/program.py)
- [tools/train.py](tools/train.py)

</details>



This page documents how PaddleOCR saves training checkpoints, resumes from them, and exports models to the static inference format used by the deployment system. For inference using exported models, see [6. Deployment and Inference](). For training configuration including the `Global` section where checkpoint paths are set, see [4.6. Model Configuration Files]().

---

## Overview

The checkpointing and export system has three distinct responsibilities:

1.  **Saving checkpoints** during training at configurable intervals and when a new best metric is reached via `ppocr/utils/save_load.py` [ppocr/utils/save_load.py:66-74]().
2.  **Loading checkpoints** via `load_model()` to resume training or initialize weights from a pretrained model [ppocr/utils/save_load.py:66-163]().
3.  **Exporting to static inference format** — converting a dynamic training model via `ppocr/utils/export_model.py` to a serialized form consumable by Paddle Inference and downstream services [ppocr/utils/export_model.py:22-33]().

The central implementation lives in `ppocr/utils/save_load.py`, and the export logic is contained in `ppocr/utils/export_model.py`.

Sources: `[ppocr/utils/save_load.py:66-74](), [ppocr/utils/export_model.py:22-33]()`

---

## Checkpoint File Format

Each checkpoint consists of up to five files written with a shared path prefix:

| File | Content |
| :--- | :--- |
| `{prefix}.pdparams` | Model parameter weights (serialized state dict) |
| `{prefix}.pdopt` | Optimizer state dict (momentum, learning rate state, etc.) |
| `{prefix}.states` | Training metadata: best metric, epoch number (pickled dict) |
| `{prefix}.pdema` | Exponential Moving Average (EMA) weights, if enabled |
| `inference.yml` | Structured metadata for deployment (written during export) |

For the `best_accuracy` prefix, all files are typically stored in the root of the `save_model_dir` or a specific subdirectory.

KIE (Key Information Extraction) models handle checkpoints differently; for these models, resume training for distillation is currently not supported [ppocr/utils/save_load.py:80-83]().

Sources: `[ppocr/utils/save_load.py:80-108](), [ppocr/utils/save_load.py:110-163](), [ppocr/utils/save_load.py:166-181]()`

---

## Save Triggers During Training

The training loop manages the saving logic through utility functions that write state to disk.

Diagram: Training Save Event Flow to Code Entities (`tools/program.py` & `ppocr/utils/save_load.py`)

```mermaid
graph TD
    ProgramTrain["program.train()"] --> CheckEval{"Eval interval reached?"}
    CheckEval -- "Yes" --> ProgramEval["program.eval()"]
    ProgramEval --> CheckBest{"is_best?"}
    CheckBest -- "Yes" --> SaveModelBest["save_model(prefix='best_accuracy')"]
    SaveModelBest --> CheckUniform{"uniform_output_enabled?"}
    CheckUniform -- "Yes" --> ExportModel["export_model.export()"]
    CheckUniform -- "No" --> EndEval["End of eval step"]
    ExportModel --> EndEval
    CheckBest -- "No" --> EndEval
    EndEval --> CheckEpoch{"End of epoch?"}
    CheckEpoch -- "Yes" --> SaveModelLatest["save_model(prefix='latest')"]
    SaveModelLatest --> CheckStep{"epoch % save_epoch_step == 0?"}
    CheckStep -- "Yes" --> SaveModelIter["save_model(prefix='iter_epoch_N')"]
    CheckStep -- "No" --> ContinueTraining["Continue training"]
    SaveModelIter --> ContinueTraining
```

Sources: `[ppocr/utils/save_load.py:110-163](), [ppocr/utils/export_model.py:50-51](), [tools/program.py:1-42]()`

| Trigger | Prefix | When |
| :--- | :--- | :--- |
| New best metric | `best_accuracy` | Evaluation score exceeds previous best |
| End of every epoch | `latest` | Always, used for resuming the most recent state |
| Periodic epoch | `iter_epoch_{epoch}` | Every `save_epoch_step` epochs |

The `uniform_output_enabled` flag (set in `Global`) causes the export logic to run automatically alongside `save_model` at each save event [ppocr/utils/export_model.py:50-51]().

---

## `save_model` Implementation Details

The saving process is handled in `ppocr/utils/save_load.py`.

Key behaviors:
-   **Directory Management**: Creates the target directory if it does not exist using `_mkdir_if_not_exist` [ppocr/utils/save_load.py:50-64]().
-   **Optimizer State**: Writes `{prefix}.pdopt` using `paddle.save(optimizer.state_dict(), ...)` [ppocr/utils/save_load.py:146-148]().
-   **Parameters**: Writes `{prefix}.pdparams` via `paddle.save(model.state_dict(), ...)` [ppocr/utils/save_load.py:118-120]().
-   **Metadata**: Writes `{prefix}.states` as a pickled dictionary containing `best_model_dict`, `epoch`, and other training counters [ppocr/utils/save_load.py:156-162]().
-   **EMA Support**: If EMA is used, it saves training weights and EMA weights into `{prefix}.pdema` [ppocr/utils/save_load.py:166-181]().

Sources: `[ppocr/utils/save_load.py:50-163](), [ppocr/utils/save_load.py:166-181]()`

---

## Loading Checkpoints

The `load_model` function in `ppocr/utils/save_load.py` handles two distinct loading modes controlled by `Global.checkpoints` and `Global.pretrained_model` [ppocr/utils/save_load.py:66-74]().

Diagram: Checkpoint Loading Resolution Flow (`ppocrv.utils.save_load.load_model`)

```mermaid
graph TD
    StartLoad["save_load.load_model()"] --> CheckCkpt{"Global.checkpoints set?"}
    CheckCkpt -- "Yes" --> LoadPdParams["paddle.load(.pdparams)"]
    LoadPdParams --> SetState["model.set_state_dict()"]
    SetState --> LoadOpt["paddle.load(.pdopt)"]
    LoadOpt --> LoadStates["Load .states (epoch/acc)"]
    LoadStates --> ResumeTrain["Resume Training"]
    
    CheckCkpt -- "No" --> CheckPretrain{"Global.pretrained_model set?"}
    CheckPretrain -- "Yes" --> DownloadParams["maybe_download_params()"]
    DownloadParams --> PartialLoad["Partial state_dict load"]
    PartialLoad --> StartFresh["Start Fresh Training"]
    
    CheckPretrain -- "No" --> Scratch["Train from Scratch"]
```

Sources: `[ppocr/utils/save_load.py:66-169](), [ppocr/utils/network.py:28-30]()`

### Resume vs. Pretrain

| Config key | Files loaded | Optimizer restored | Epoch counter restored |
| :--- | :--- | :--- | :--- |
| `Global.checkpoints` | `.pdparams`, `.pdopt`, `.states` | Yes | Yes (from `.states`) |
| `Global.pretrained_model` | `.pdparams` only | No | No |

### Shape and dtype mismatch handling

During loading, `load_model` logs warnings for:
-   Keys present in the checkpoint but absent in the current model [ppocr/utils/save_load.py:123-126]().
-   Keys where the shape does not match (e.g., when changing head output channels) [ppocr/utils/save_load.py:135-140]().
-   Parameters that are `float16` in the checkpoint — these are upcast to `float32` and a notice is logged [ppocr/utils/save_load.py:128-131]().

Sources: `[ppocr/utils/save_load.py:110-163](), [ppocr/utils/save_load.py:172-200]()`

---

## Exporting to Inference Format

### Entry Points

There are two ways to trigger model export:

1.  **Standalone script**: `tools/export_model.py` — a wrapper that invokes the `export` function [tools/export_model.py:28-33]().
2.  **Automatic during training**: Triggered by `uniform_output_enabled` in the `Global` config within `save_model` [ppocr/utils/export_model.py:50-51]().

### `export` Logic and Static Conversion

The export process involves converting the dynamic PaddlePaddle model to a static inference graph using `paddle.jit.to_static` [ppocr/utils/export_model.py:22-23]().

Diagram: Inference Model Export Pipeline (`ppocr.utils.export_model`)

```mermaid
graph LR
    ConfigYAML["YAML_Config"] --> BuildModel["architectures.build_model()"]
    BuildModel --> LoadCkpt["save_load.load_model()"]
    LoadCkpt --> ToStatic["export_model.dynamic_to_static()"]
    ToStatic --> JitSave["paddle.jit.save()"]
    JitSave --> ModelFile["inference.pdmodel"]
    JitSave --> ParamFile["inference.pdiparams"]
    ConfigYAML --> DumpConfig["export_model.dump_infer_config()"]
    DumpConfig --> YmlFile["inference.yml"]
```

Sources: `[ppocr/utils/export_model.py:22-41](), [ppocr/utils/export_model.py:169-200]()`

### Inference Configuration (`inference.yml`)

The `dump_infer_config` function generates a deployment-ready YAML file containing:
-   **PreProcess**: Extracted from the `Eval` dataset transforms [ppocr/utils/export_model.py:110]().
-   **PostProcess**: Algorithm-specific parameters and character dictionaries. For formula models like `UniMERNet` or `PP-FormulaNet`, it exports tokenizer configurations from `tokenizer.json` and `tokenizer_config.json` [ppocr/utils/export_model.py:111-162]().
-   **Hpi (High Performance Inference)**: Automatic dynamic shape configurations for TensorRT and Paddle Inference backends [ppocr/utils/export_model.py:97-108]().

Sources: `[ppocr/utils/export_model.py:41-166]()`

### Dynamic Shape Handling

The export system automatically defines recommended dynamic shapes for various algorithms to optimize TensorRT performance [ppocr/utils/export_model.py:52-94]().

| Algorithm | Input Shape Specs (Min, Opt, Max) |
| :--- | :--- |
| `SVTR_LCNet` | `[[1, 3, 48, 160], [1, 3, 48, 320], [8, 3, 48, 3200]]` |
| `det` (General) | `[[1, 3, 32, 32], [1, 3, 736, 736], [1, 3, 4000, 4000]]` |
| `SLANet` | `[[1, 3, 32, 32], [1, 3, 64, 448], [8, 3, 488, 488]]` |
| `LaTeXOCR` | `[[1, 1, 32, 32], [1, 1, 64, 448], [1, 1, 192, 672]]` |
| `PP-FormulaNet-L`| `[[1, 1, 768, 768], [1, 1, 768, 768], [8, 1, 768, 768]]` |

Sources: `[ppocr/utils/export_model.py:50-95]()`

---

## State Dict and Distillation Handling

When using distillation training, the `tools/train.py` script manages complex output channel adjustments for multiple heads (e.g., CTC, SAR, NRTR) before building the model [tools/train.py:80-116]().

**Distillation Logic Mapping:**

```mermaid
graph TD
    BuildPostProcess["build_post_process()"] --> GetCharCount["Get character count"]
    GetCharCount --> CheckDistillation{"Is Distillation?"}
    CheckDistillation -- "Yes" --> IterateModels["Iterate config.Architecture.Models"]
    IterateModels --> CheckMultiHead{"MultiHead?"}
    CheckMultiHead -- "Yes" --> AdjustChannels["Adjust out_channels_list for CTC/SAR/NRTR"]
    CheckMultiHead -- "No" --> SetChannels["Set out_channels = char_num"]
    AdjustChannels --> BuildModel["build_model()"]
    SetChannels --> BuildModel
```

Sources: `[tools/train.py:76-144](), [ppocr/modeling/architectures/__init__.py:1-15]()`

---

## Configuration Reference

All checkpointing behavior is controlled from the `Global` section of the training YAML.

| Key | Type | Description |
| :--- | :--- | :--- |
| `save_model_dir` | `str` | Root directory for all checkpoint output |
| `save_epoch_step` | `int` | Epoch interval for periodic `iter_epoch_N` saves |
| `checkpoints` | `str` | Path prefix to resume from (loads params, opt, and state) |
| `pretrained_model` | `str` | Path prefix or URL for pretrained weights (loads params only) |
| `uniform_output_enabled` | `bool` | Automatically export inference model on each save event |

Sources: `[ppocr/utils/save_load.py:66-75](), [ppocr/utils/export_model.py:50-51](), [tools/program.py:47-60]()`

---

# Page: Knowledge Distillation

# Knowledge Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_cml.yml](configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_cml.yml)
- [configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_distill.yml](configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_distill.yml)
- [configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_dml.yml](configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_dml.yml)
- [configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_student.yml](configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_student.yml)
- [ppocr/losses/basic_loss.py](ppocr/losses/basic_loss.py)
- [ppocr/losses/combined_loss.py](ppocr/losses/combined_loss.py)
- [ppocr/losses/distillation_loss.py](ppocr/losses/distillation_loss.py)
- [ppocr/modeling/architectures/base_model.py](ppocr/modeling/architectures/base_model.py)
- [ppocr/modeling/architectures/distillation_model.py](ppocr/modeling/architectures/distillation_model.py)

</details>



## Purpose and Scope

Knowledge distillation in PaddleOCR is a training technique that transfers knowledge from a large, complex teacher model to a smaller, efficient student model. The student model learns to mimic the teacher's behavior, achieving comparable accuracy with reduced computational requirements. This system supports various distillation strategies including Deep Mutual Learning (DML), Collaborative Mutual Learning (CML), feature-level distillation, and task-specific distillation for detection and recognition models.

This page covers the distillation training infrastructure, model architecture, loss functions, and configuration logic.

Sources: [ppocr/modeling/architectures/distillation_model.py:29-60](), [ppocr/losses/distillation_loss.py:21-41]()

## System Architecture

### DistillationModel Class

The `DistillationModel` class (defined in `ppocr/modeling/architectures/distillation_model.py`) serves as a container that manages multiple models (teacher and student) during distillation training. It orchestrates parallel forward passes through all models and collects their outputs for loss computation.

Title: "DistillationModel Architecture and Code Flow"
```mermaid
graph TB
    subgraph "Architecture_Initialization"
        DM_Init["DistillationModel.__init__<br/>(ppocr/modeling/architectures/distillation_model.py)"]
        BM_Build["BaseModel(model_config)<br/>(ppocr/modeling/architectures/base_model.py)"]
        Load_Pre["load_pretrained_params(model, path)<br/>(ppocr/utils/save_load.py)"]
    end
    
    subgraph "Runtime_Execution"
        Forward["DistillationModel.forward(x, data)"]
        Model_List["self.model_list<br/>(Sublayers)"]
        Result_Dict["result_dict<br/>{name: output}"]
    end

    DM_Init -->|"loops over config['Models']"| BM_Build
    BM_Build -->|"if pretrained"| Load_Pre
    Load_Pre -->|"if freeze_params"| Freeze["param.trainable = False"]
    
    Forward -->|"iterates"| Model_List
    Model_List -->|"Student Output"| Result_Dict
    Model_List -->|"Teacher Output"| Result_Dict
```
Sources: [ppocr/modeling/architectures/distillation_model.py:29-60](), [ppocr/modeling/architectures/base_model.py:27-117]()

### Model Initialization and Parameter Freezing

The distillation model supports several key features during initialization:

| Feature | Configuration Key | Code Entity / Behavior |
|---------|------------------|------------------------|
| Parameter Freezing | `freeze_params: True` | `param.trainable = False` in `DistillationModel.__init__` [ppocr/modeling/architectures/distillation_model.py:50-52]() |
| Pretrained Loading | `pretrained: "path"` | Calls `load_pretrained_params` [ppocr/modeling/architectures/distillation_model.py:48-49]() |
| Dynamic Building | `Models: {key: {}}` | Instantiates `BaseModel` for each key [ppocr/modeling/architectures/distillation_model.py:47]() |
| Output Mapping | Dictionary keys | `result_dict[model_name] = self.model_list[idx](x, data)` [ppocr/modeling/architectures/distillation_model.py:59]() |

Sources: [ppocr/modeling/architectures/distillation_model.py:30-60]()

## Configuration Structure

### Model Configuration

A typical distillation configuration defines multiple models under the `Architecture.Models` section. For example, in PP-OCRv2 detection CML, three models are defined: one Teacher (ResNet-18) and two Students (MobileNetV3).

```yaml
Architecture:
  name: DistillationModel
  algorithm: Distillation
  model_type: det
  Models:
    Teacher:
      pretrained: ./pretrain_models/ch_ppocr_server_v2.0_det_train/best_accuracy
      freeze_params: true
      Backbone:
        name: ResNet_vd
        layers: 18
    Student:
      Backbone:
        name: MobileNetV3
        scale: 0.5
    Student2:
      Backbone:
        name: MobileNetV3
        scale: 0.5
```
Sources: [configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_cml.yml:21-76]()

### Loss Configuration

Distillation training uses `CombinedLoss` to manage multiple loss functions. These losses are applied to pairs of model outputs.

| Loss Class | Description |
|-----------|-------------|
| `DistillationDMLLoss` | Deep Mutual Learning loss using KL divergence [ppocr/losses/distillation_loss.py:45]() |
| `DistillationKLDivLoss` | Standard KL Divergence distillation [ppocr/losses/distillation_loss.py:143]() |
| `DistillationDKDLoss` | Decoupled Knowledge Distillation loss [ppocr/losses/distillation_loss.py:28]() |
| `DistillationDBLoss` | Standard DB loss applied to multiple distillation models [ppocr/losses/distillation_loss.py:32]() |
| `DistillationDilaDBLoss`| Dilation-based DB loss for distillation [ppocr/losses/distillation_loss.py:33]() |

Sources: [ppocr/losses/distillation_loss.py:21-41](), [ppocr/losses/combined_loss.py:43-84]()

## Distillation Loss Functions

### Deep Mutual Learning (DML)

The `DistillationDMLLoss` computes consistency loss between model pairs. It is particularly effective when training multiple student models simultaneously (Mutual Learning).

Title: "DML Loss Logic and Code Mapping"
```mermaid
graph LR
    subgraph "DistillationDMLLoss_forward"
        Preds["predicts (Dict from DistillationModel)"]
        Pair["model_name_pairs<br/>['Student', 'Student2']"]
        
        Out1["out1 = predicts[pair[0]]"]
        Out2["out2 = predicts[pair[1]]"]
        
        subgraph "DMLLoss_Logic"
            DML_Base["DMLLoss.forward<br/>(ppocr/losses/basic_loss.py)"]
            Act["Activation<br/>(Softmax/Sigmoid)"]
            KLD["_kldiv(out1, out2)"]
        end
    end
    
    Preds --> Out1
    Preds --> Out2
    Out1 --> DML_Base
    Out2 --> DML_Base
    DML_Base --> Act
    Act --> KLD
```
Sources: [ppocr/losses/distillation_loss.py:101-140](), [ppocr/losses/basic_loss.py:95-133]()

### Implementation Details

- **`DistillationDMLLoss`**: Inherits from `DMLLoss`. It iterates through `model_name_pairs` provided in the YAML config and computes bidirectional KL divergence. It can slice specific DB maps (e.g., `thrink_maps`, `threshold_maps`, `binary_maps`) using the `_slice_out` method. [ppocr/losses/distillation_loss.py:88-140]()
- **`DistillationKLDivLoss`**: Inherits from `KLDivLoss`. It computes KL divergence between a student and teacher, supporting `multi_head` configurations (e.g., for CTC/Attention architectures) by extracting specific heads like `dis_head="ctc"`. [ppocr/losses/distillation_loss.py:143-212]()
- **`CombinedLoss`**: Orchestrates the summation of various losses. It instantiates loss classes via `eval(name)(**param)` and computes the weighted sum during the `forward` pass, maintaining a `loss_dict` for all components. [ppocr/losses/combined_loss.py:43-84]()
- **`DKDLoss`**: Implements Decoupled Knowledge Distillation, which separates the KL divergence into Target Class Knowledge Distillation (TCKD) and Non-Target Class Knowledge Distillation (NCKD) using temperature-scaled logits. [ppocr/losses/basic_loss.py:199-223]()
- **`DistillationLossFromOutput`**: A wrapper around `LossFromOutput` that allows extracting specific keys from the model output dictionary for loss calculation. [ppocr/losses/distillation_loss.py:39]()

Sources: [ppocr/losses/distillation_loss.py:21-212](), [ppocr/losses/basic_loss.py:95-223](), [ppocr/losses/combined_loss.py:43-84]()

## Post-processing and Metrics

Distillation models require specialized post-processing because the output is a dictionary of results from multiple models.

- **`DistillationDBPostProcess`**: Used in detection to handle dictionary outputs. It identifies which model's output (e.g., "Student") to use for generating final bounding boxes via the `model_name` parameter. [configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_cml.yml:125-131]()
- **`DistillationMetric`**: Extracts the results of a specific model (defined by the `key` parameter in config) and passes them to a base metric class (like `DetMetric`) for calculation. [configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_cml.yml:134-138]()

Sources: [configs/det/ch_PP-OCRv2/ch_PP-OCRv2_det_cml.yml:125-138]()

---

# Page: Specialized Task Training (KIE, E2E, Table)

# Specialized Task Training (KIE, E2E, Table)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/e2e/e2e_r50_vd_pg.yml](configs/e2e/e2e_r50_vd_pg.yml)
- [configs/kie/layoutlm_series/re_layoutxlm_xfund_zh.yml](configs/kie/layoutlm_series/re_layoutxlm_xfund_zh.yml)
- [configs/kie/vi_layoutxlm/re_vi_layoutxlm_xfund_zh.yml](configs/kie/vi_layoutxlm/re_vi_layoutxlm_xfund_zh.yml)
- [configs/kie/vi_layoutxlm/re_vi_layoutxlm_xfund_zh_udml.yml](configs/kie/vi_layoutxlm/re_vi_layoutxlm_xfund_zh_udml.yml)
- [ppocr/data/imaug/pg_process.py](ppocr/data/imaug/pg_process.py)
- [ppocr/data/pgnet_dataset.py](ppocr/data/pgnet_dataset.py)
- [ppocr/losses/e2e_pg_loss.py](ppocr/losses/e2e_pg_loss.py)
- [ppocr/losses/kie_sdmgr_loss.py](ppocr/losses/kie_sdmgr_loss.py)
- [ppocr/losses/rec_aster_loss.py](ppocr/losses/rec_aster_loss.py)
- [ppocr/losses/vqa_token_layoutlm_loss.py](ppocr/losses/vqa_token_layoutlm_loss.py)
- [ppocr/metrics/e2e_metric.py](ppocr/metrics/e2e_metric.py)
- [ppocr/metrics/kie_metric.py](ppocr/metrics/kie_metric.py)
- [ppocr/modeling/backbones/kie_unet_sdmgr.py](ppocr/modeling/backbones/kie_unet_sdmgr.py)
- [ppocr/modeling/backbones/rec_hgnet.py](ppocr/modeling/backbones/rec_hgnet.py)
- [ppocr/modeling/backbones/rec_resnet_fpn.py](ppocr/modeling/backbones/rec_resnet_fpn.py)
- [ppocr/modeling/backbones/vqa_layoutlm.py](ppocr/modeling/backbones/vqa_layoutlm.py)
- [ppocr/modeling/heads/e2e_pg_head.py](ppocr/modeling/heads/e2e_pg_head.py)
- [ppocr/modeling/heads/kie_sdmgr_head.py](ppocr/modeling/heads/kie_sdmgr_head.py)
- [ppocr/modeling/heads/rec_parseq_head.py](ppocr/modeling/heads/rec_parseq_head.py)
- [ppocr/modeling/heads/rec_srn_head.py](ppocr/modeling/heads/rec_srn_head.py)
- [ppocr/modeling/necks/pg_fpn.py](ppocr/modeling/necks/pg_fpn.py)
- [ppocr/postprocess/pg_postprocess.py](ppocr/postprocess/pg_postprocess.py)
- [ppocr/postprocess/vqa_token_re_layoutlm_postprocess.py](ppocr/postprocess/vqa_token_re_layoutlm_postprocess.py)
- [ppocr/postprocess/vqa_token_ser_layoutlm_postprocess.py](ppocr/postprocess/vqa_token_ser_layoutlm_postprocess.py)
- [ppocr/utils/e2e_metric/Deteval.py](ppocr/utils/e2e_metric/Deteval.py)
- [ppocr/utils/e2e_utils/extract_textpoint_fast.py](ppocr/utils/e2e_utils/extract_textpoint_fast.py)
- [ppocr/utils/e2e_utils/extract_textpoint_slow.py](ppocr/utils/e2e_utils/extract_textpoint_slow.py)
- [ppocr/utils/e2e_utils/pgnet_pp_utils.py](ppocr/utils/e2e_utils/pgnet_pp_utils.py)
- [ppstructure/kie/README.md](ppstructure/kie/README.md)
- [ppstructure/kie/README_ch.md](ppstructure/kie/README_ch.md)
- [ppstructure/kie/predict_kie_token_ser.py](ppstructure/kie/predict_kie_token_ser.py)
- [ppstructure/kie/predict_kie_token_ser_re.py](ppstructure/kie/predict_kie_token_ser_re.py)
- [ppstructure/kie/requirements.txt](ppstructure/kie/requirements.txt)
- [tools/infer/predict_e2e.py](tools/infer/predict_e2e.py)
- [tools/infer_cls.py](tools/infer_cls.py)
- [tools/infer_e2e.py](tools/infer_e2e.py)
- [tools/infer_kie.py](tools/infer_kie.py)

</details>



This document provides a technical reference for specialized task training and inference workflows within PaddleOCR, focusing on Key Information Extraction (KIE), End-to-End (E2E) text spotting via PGNet, and Table Structure Recognition. It details model architectures, data pipelines, post-processing steps, configuration files, and key source code entities.

Sources: `ppstructure/kie/README.md:1-50]`, `configs/e2e/e2e_r50_vd_pg.yml:1-70]()`

---

## 1. Key Information Extraction (KIE) Training and Inference

Key Information Extraction (KIE) extracts structured semantic entities and relationships from document images. PaddleOCR implements multi-modal models including LayoutXLM, VI-LayoutXLM, and SDMGR (Spatial Dual-Modality Graph Recognition).

### 1.1 KIE Architecture and Task Modes

KIE is split into two primary tasks:
1. **Semantic Entity Recognition (SER)**: Token classification tasks assigning semantic labels (e.g., `header`, `question`, `answer`) to detected text boxes. Implemented via token classification backbones like `LayoutXLMForSer` [ppocr/modeling/backbones/vqa_layoutlm.py:149-189]().
2. **Relation Extraction (RE)**: Linking related entity pairs (e.g., connecting a `question` entity to its corresponding `answer` entity). Implemented via relation extraction wrappers like `LayoutXLMForRe` [ppocr/modeling/backbones/vqa_layoutlm.py:223-260]().

VI-LayoutXLM improves efficiency by omitting heavy visual backbone features during downstream task fine-tuning while retaining robust text-layout multi-modal representations. SDMGR (`kie_unet_sdmgr.py`) combines a UNet visual feature extractor with graph modules (`Kie_backbone`) to process bounding boxes and spatial relations [ppocr/modeling/backbones/kie_unet_sdmgr.py:138-199]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Document_Image"] --> B["OCR_Detection_and_Recognition"]
        B --> C["Semantic_Entity_Recognition_SER"]
        C --> D["Relation_Extraction_RE"]
    end
    subgraph "Code_Entity_Space"
        B --> E["tools/infer_kie.py:main()"]
        C --> F["ppocr/modeling/backbones/vqa_layoutlm.py:LayoutXLMForSer"]
        D --> G["ppocr/modeling/backbones/vqa_layoutlm.py:LayoutXLMForRe"]
    end
```
Sources: `ppstructure/kie/README.md:18-34]`, `ppocr/modeling/backbones/vqa_layoutlm.py:149-261]`, `ppocr/modeling/backbones/kie_unet_sdmgr.py:138-200]()`

### 1.2 KIE Inference Pipeline and Execution Flow

The inference script `tools/infer_kie.py` loads configuration files, builds the KIE architecture, executes forward passes with softmax normalization, and generates visualized outputs and written JSON results.

```mermaid
graph TD
    subgraph "Inference_Flow"
        I1["tools/infer_kie.py:main()"] --> I2["ppocr.modeling.architectures:build_model()"]
        I2 --> I3["ppocr.utils.save_load:load_model()"]
        I3 --> I4["ppocr.data:create_operators()"]
        I4 --> I5["model(batch_pred)"]
        I5 --> I6["draw_kie_result()"]
        I5 --> I7["write_kie_result()"]
    end
```
Sources: `tools/infer_kie.py:126-186]()`

---

## 2. End-to-End (E2E) Text Spotting Training and Inference (PGNet)

End-to-end text spotting integrates text detection and text recognition into a single unified architecture, eliminating the pipeline bottleneck of cascading separate detector and recognizer stages. PaddleOCR uses **PGNet** (Point-Gather Network) for E2E text spotting.

### 2.1 PGNet Architecture & Configuration

The PGNet configuration defines a ResNet backbone, a PGFPN neck (`PGFPN`), a PGHead (`PGHead`), and specific losses (`PGLoss`) and metrics (`E2EMetric`).

| Component | Class / Name | Code Path |
| :--- | :--- | :--- |
| **Backbone** | `ResNet` (layers: 50) | `configs/e2e/e2e_r50_vd_pg.yml:29-31` |
| **Neck** | `PGFPN` | `configs/e2e/e2e_r50_vd_pg.yml:32-33` |
| **Head** | `PGHead` | `configs/e2e/e2e_r50_vd_pg.yml:34-36` |
| **Loss** | `PGLoss` | `configs/e2e/e2e_r50_vd_pg.yml:38-43` |
| **Dataset** | `PGDataSet` | `ppocr/data/pgnet_dataset.py:21-108` |
| **PostProcess** | `PGPostProcess` | `ppocr/postprocess/pg_postprocess.py:28-61` |
| **Metric** | `E2EMetric` | `ppocr/metrics/e2e_metric.py:25-85` |

Sources: `configs/e2e/e2e_r50_vd_pg.yml:25-69]`, `ppocr/data/pgnet_dataset.py:21-25]`, `ppocr/postprocess/pg_postprocess.py:28-41]`

### 2.2 Data Processing and Augmentation for PGNet

Training PGNet requires special label encoding and geometry processing handlers. The data pipeline is managed by `PGDataSet` [ppocr/data/pgnet_dataset.py:21-107]() and operators instantiated through `PGProcessTrain` [ppocr/data/imaug/pg_process.py:26-56]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NS1["Raw_Text_Spotting_Dataset"] --> NS2["Polygon_Ground_Truth"]
        NS2 --> NS3["Direction_and_Text_Labels"]
    end
    subgraph "Code_Entity_Space"
        NS3 --> DS["ppocr/data/pgnet_dataset.py:PGDataSet"]
        DS --> TR["ppocr/data/imaug/transform()"]
        TR --> PT["ppocr/data/imaug/pg_process.py:PGProcessTrain"]
        PT --> QT["gen_quad_from_poly()"]
        PT --> CP["crop_area()"]
    end
```

`PGProcessTrain` validates polygons, computes quadrilateral geometry, handles text line orientation matching, and extracts point sequences using direction maps [ppocr/data/imaug/pg_process.py:26-110]().

Sources: `ppocr/data/pgnet_dataset.py:73-108]`, `ppocr/data/imaug/pg_process.py:26-110]()`

### 2.3 E2E Inference and Evaluation

During inference, `TextE2E` (`tools/infer/predict_e2e.py`) handles model setup, preprocessing via `E2EResizeForTest`, prediction extraction, and post-processing via `PGPostProcess` [tools/infer/predict_e2e.py:37-149]().

```mermaid
graph TD
    subgraph "E2E_Inference_Code_Entities"
        NI["tools/infer/predict_e2e.py:TextE2E.__init__"] --> OP["ppocr/data:create_operators()"]
        OP --> PP["ppocr/postprocess:build_post_process()"]
        NI --> PR["utility:create_predictor()"]
        EX["tools/infer/predict_e2e.py:TextE2E.__call__"] --> PP_RUN["PGPostProcess.__call__()"]
        PP_RUN --> MET["ppocr/metrics/e2e_metric.py:E2EMetric"]
    end
```

The evaluation metric (`E2EMetric`) calculates Deteval scores (`get_socre_A` or `get_socre_B`) to assess text detection polygon overlaps combined with string recognition accuracy [ppocr/metrics/e2e_metric.py:25-85]().

Sources: `tools/infer/predict_e2e.py:37-149]`, `ppocr/metrics/e2e_metric.py:25-85]`, `ppocr/utils/e2e_metric/Deteval.py:24-80]()`

---

## 3. Table Structure Recognition Training

Table structure recognition converts document tables into structured formats (such as HTML or Markdown tags). 

### 3.1 Architecture Overview
PaddleOCR's table structure models (such as SLANet) combine visual feature extraction with sequence decoding to predict table adjacency matrices, bounding box coordinates, and HTML cell tokens simultaneously.

### 3.2 Training & Loss Formulation
Table training configs define structural classification losses combined with bounding box regression losses (such as Smooth L1 or GIoU loss). The training loops leverage standard orchestration utilities (`tools/program.py`), managing learning rate warmup, cosine decay scheduling, and distributed data parallel training.

Sources: `tools/infer_kie.py:185-187]()`

---

# Page: Model Compression and Optimization

# Model Compression and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/slim/prune/README.md](deploy/slim/prune/README.md)
- [deploy/slim/prune/README_en.md](deploy/slim/prune/README_en.md)
- [deploy/slim/quantization/README.md](deploy/slim/quantization/README.md)
- [deploy/slim/quantization/README_en.md](deploy/slim/quantization/README_en.md)

</details>



This document covers model compression and optimization techniques in PaddleOCR, focusing on reducing model size and improving inference performance while maintaining accuracy. PaddleOCR integrates [PaddleSlim](https://github.com/PaddlePaddle/PaddleSlim) to provide two primary compression methods: **quantization** (converting FP32 to INT8 precision) and **pruning** (removing redundant network layers) [deploy/slim/quantization/README.md:6-7](), [deploy/slim/prune/README.md:5-6](). These techniques are particularly valuable for deploying models to resource-constrained environments such as mobile devices and edge hardware [deploy/slim/quantization/README.md:4]().

For detailed training workflows, see [Model Training System](#4). For deployment of compressed models, see [Deployment and Inference](#6).

---

## Overview of Compression Workflow

PaddleOCR supports two complementary model compression approaches through PaddleSlim integration [deploy/slim/quantization/README.md:6-7](), [deploy/slim/prune/README.md:5-6]().

Title: ModelCompressionWorkflowMapping
```mermaid
graph TB
    subgraph "Input_Models"
        [TrainedModel] --> [Decision]
        [PretrainedModel] --> [Decision]
    end
    
    subgraph "Quantization_Pipeline"
        [Decision] -->|"Quantization"| [QInstall]
        [QInstall] --> [QTrain]
        [QTrain] --> [QExport]
        [QExport] --> [QModel]
    end
    
    subgraph "Pruning_Pipeline"
        [Decision] -->|"Pruning"| [PInstall]
        [PInstall] --> [PSensitivity]
        [PSensitivity] --> [SenFile]
        [SenFile] --> [PExport]
        [PExport] --> [PModel]
    end

    [TrainedModel]["Trained Model"]
    [PretrainedModel]["Pre-trained Model"]
    [Decision]["Compression Strategy"]
    [QInstall]["pip install paddleslim==2.3.2"]
    [QTrain]["deploy/slim/quantization/quant.py"]
    [QExport]["deploy/slim/quantization/export_model.py"]
    [QModel]["Quantized Inference Model"]
    [PInstall]["setup.py install"]
    [PSensitivity]["deploy/slim/prune/sensitivity_anal.py"]
    [SenFile]["sen.pickle"]
    [PExport]["deploy/slim/prune/export_prune_model.py"]
    [PModel]["Pruned Inference Model"]
```

Sources: [deploy/slim/quantization/README.md:15-60](), [deploy/slim/prune/README.md:15-63]()

---

## 5.1 Quantization-Aware Training

Quantization reduces the numerical precision of model parameters from 32-bit floating point (FP32) to 8-bit integers (INT8), significantly reducing model size and computational requirements [deploy/slim/quantization/README.md:3-4](). PaddleOCR supports **Quantization-Aware Training (QAT)** using scripts such as `deploy/slim/quantization/quant.py` and `deploy/slim/quantization/export_model.py` to simulate quantization effects during training and export models for TensorRT or PaddleLite deployment [deploy/slim/quantization/README.md:36-52]().

For deep technical details, comprehensive usage guides, configuration adjustments, and accuracy trade-offs, see [Quantization-Aware Training](#5.1).

Sources: [deploy/slim/quantization/README.md:1-60](), [deploy/slim/quantization/README_en.md:1-65]()

---

## 5.2 Model Pruning

Model pruning removes redundant convolutional filters and network layers based on sensitivity analysis, which measures the impact of removing each layer on model accuracy [deploy/slim/prune/README.md:4-36](). This produces a structurally smaller model with reduced computational complexity by analyzing layers via `deploy/slim/prune/sensitivity_anal.py` and outputting structural pruning configurations into `sen.pickle` before exporting via `deploy/slim/prune/export_prune_model.py` [deploy/slim/prune/README.md:36-63]().

For deep technical details, sensitivity analysis workflows, layer-wise pruning ratio determination, and deployment instructions, see [Model Pruning](#5.2).

Sources: [deploy/slim/prune/README.md:1-67](), [deploy/slim/prune/README_en.md:1-73]()

---

# Page: Quantization-Aware Training

# Quantization-Aware Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome_projects.md](awesome_projects.md)
- [deploy/cpp_infer/src/common/processors.cc](deploy/cpp_infer/src/common/processors.cc)
- [deploy/cpp_infer/src/modules/text_recognition/predictor.cc](deploy/cpp_infer/src/modules/text_recognition/predictor.cc)
- [deploy/cpp_infer/src/utils/ilogger.cc](deploy/cpp_infer/src/utils/ilogger.cc)
- [deploy/cpp_infer/src/utils/utility.cc](deploy/cpp_infer/src/utils/utility.cc)
- [deploy/slim/prune/export_prune_model.py](deploy/slim/prune/export_prune_model.py)
- [deploy/slim/prune/sensitivity_anal.py](deploy/slim/prune/sensitivity_anal.py)
- [deploy/slim/quantization/export_model.py](deploy/slim/quantization/export_model.py)
- [deploy/slim/quantization/quant.py](deploy/slim/quantization/quant.py)
- [deploy/slim/quantization/quant_kl.py](deploy/slim/quantization/quant_kl.py)
- [tools/export_center.py](tools/export_center.py)

</details>



## Purpose and Scope

This document explains the Quantization-Aware Training (QAT) process in PaddleOCR, which compresses trained models by reducing parameter precision from FP32 to INT8. QAT is implemented using PaddleSlim and is particularly suited for deploying models on mobile and edge devices where model size and inference speed are critical constraints.

For model pruning techniques, see [Model Pruning](#5.2). For general model training procedures, see [Training Infrastructure and Orchestration](#4.1).

**Sources:** [deploy/slim/quantization/export_model.py:1-65](), [deploy/slim/quantization/quant.py:41-86]()

## Overview

Quantization-Aware Training reduces model computational complexity by converting full-precision (FP32) model parameters to fixed-point (INT8) representations. This compression technique achieves significant reductions in model size and inference latency with minimal accuracy loss.

The quantization system integrates PaddleSlim's quantization APIs with PaddleOCR's training infrastructure, supporting both text detection and recognition models across the PP-OCR model families.

**Key Benefits:**
- Model size reduction of approximately 4x (FP32 → INT8).
- Faster inference on mobile devices via PaddleLite.
- Accelerated server inference via TensorRT INT8 precision mode.
- Minimal accuracy degradation with proper training.

**Sources:** [deploy/slim/quantization/quant.py:65-86](), [deploy/slim/quantization/export_model.py:44-65]()

## Quantization Pipeline Architecture

### System Data Flow
The following diagram maps the high-level quantization process to the specific scripts and functions within the `deploy/slim/quantization` directory.

**Title: Quantization Pipeline Data Flow**
```mermaid
graph TB
    subgraph "Input_Phase"
        PretrainedModel["Pretrained Model<br/>(FP32 parameters)"]
        ConfigFile["Configuration File<br/>(YAML)"]
        TrainingData["Training Dataset<br/>(for fine-tuning)"]
    end
    
    subgraph "Quantization_Training_quant.py"
        LoadModel["load_model()<br/>Global.pretrained_model"]
        QuantStrategy["QAT(config=quant_config)<br/>PaddleSlim API"]
        QuantTrain["program.train()<br/>Insert quant/dequant ops"]
        SaveQuant["Save Checkpoint<br/>Global.save_model_dir"]
    end
    
    subgraph "Export_Phase_export_model.py"
        LoadQuant["load_model()<br/>Global.checkpoints"]
        ExportInference["export_single_model()<br/>Global.save_inference_dir"]
        QuantInferModel["Quantized Inference Model<br/>(FP32 type, INT8 range)"]
    end
    
    subgraph "Deployment_Conversion"
        TRTConvert["TensorRT Deployment<br/>precision=INT8"]
        LiteConvert["PaddleLite Conversion<br/>opt tool → .nb format"]
    end
    
    PretrainedModel --> LoadModel
    ConfigFile --> LoadModel
    TrainingData --> QuantTrain
    
    LoadModel --> QuantStrategy
    QuantStrategy --> QuantTrain
    QuantTrain --> SaveQuant
    
    SaveQuant --> LoadQuant
    LoadQuant --> ExportInference
    ExportInference --> QuantInferModel
    
    QuantInferModel --> TRTConvert
    QuantInferModel --> LiteConvert
```

**Sources:** [deploy/slim/quantization/quant.py:164-170](), [deploy/slim/quantization/export_model.py:133-154]()

## Quantization Training Process

### Quantization Script Structure

The quantization training script is located at [deploy/slim/quantization/quant.py](). This script extends the standard PaddleOCR training infrastructure with PaddleSlim's quantization-aware training capabilities [deploy/slim/quantization/quant.py:41-42]().

### Code Entity Association
This diagram bridges the quantization logic to specific class and function entities in the `quant.py` and `program.py` files, mapping out execution responsibilities.

**Title: Quantization Code Entity Association**
```mermaid
graph LR
    subgraph "quant.py_Entities"
        PACT_Class["class PACT<br/>(paddle.nn.Layer)"]
        Main_Func["def main<br/>(config, device, logger, vdl_writer)"]
        Quant_Config["quant_config<br/>(dict)"]
    end

    subgraph "PaddleSlim_and_Tools"
        Slim_QAT["paddleslim.dygraph.quant.QAT"]
        Prog_Train["tools.program.train()"]
        Prog_Eval["tools.program.eval()"]
    end

    Main_Func --> Quant_Config
    Main_Func -- "Initializes" --> Slim_QAT
    Main_Func -- "Uses for activation clipping" --> PACT_Class
    Main_Func -- "Orchestrates fine-tuning" --> Prog_Train
    Prog_Train -- "Performs validation" --> Prog_Eval
```

**Sources:** [deploy/slim/quantization/quant.py:46-86](), [deploy/slim/quantization/quant.py:89-172]()

### Quantization Configuration

The default quantization configuration `quant_config` defines the bit-width and quantization types:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `weight_quantize_type` | `channel_wise_abs_max` | Granularity of weight quantization [deploy/slim/quantization/quant.py:71]() |
| `activation_quantize_type` | `moving_average_abs_max` | Strategy for activation range [deploy/slim/quantization/quant.py:73]() |
| `weight_bits` | `8` | Bits for weights [deploy/slim/quantization/quant.py:75]() |
| `activation_bits` | `8` | Bits for activations [deploy/slim/quantization/quant.py:77]() |
| `quantizable_layer_type` | `["Conv2D", "Linear"]` | Layers to be quantized [deploy/slim/quantization/quant.py:85]() |

The `PACT` (Parameterized Clipping Activation) layer is defined at [deploy/slim/quantization/quant.py:46-62]() to improve quantization accuracy by learning the clipping threshold during training.

**Sources:** [deploy/slim/quantization/quant.py:46-86]()

## Model Export for Deployment

### Export Script Architecture

After quantization training, the model must be exported to inference format using [deploy/slim/quantization/export_model.py](). This script rebuilds the architecture using `build_model` [deploy/slim/quantization/export_model.py:127]() and loads the quantized parameters via `load_model` [deploy/slim/quantization/export_model.py:133](). It handles channel adjustment for recognition models, including multi-head architectures and distillation models [deploy/slim/quantization/export_model.py:75-125]().

### Static Post-Quantization (KL)

In addition to QAT, PaddleOCR supports static post-quantization using KL divergence via [deploy/slim/quantization/quant_kl.py](). This method does not require full retraining but uses a small calibration dataset generator [deploy/slim/quantization/quant_kl.py:91-97](). It invokes `paddleslim.quant.quant_post_static` [deploy/slim/quantization/quant_kl.py:156-167]() and is specifically optimized for models like LayoutXLM for SER (Semantic Entity Recognition) [deploy/slim/quantization/quant_kl.py:123-132]().

**Sources:** [deploy/slim/quantization/export_model.py:75-133](), [deploy/slim/quantization/quant_kl.py:91-167]()

## Integration with PaddleOCR Ecosystem

### Synergy with Model Pruning

Quantization is often used alongside pruning to maximize compression. The sensitivity of network layers can be analyzed using `FPGMFilterPruner` [deploy/slim/prune/sensitivity_anal.py:88-92](). The sensitivity results, typically saved in `sen.pickle` [deploy/slim/prune/sensitivity_anal.py:153](), allow for determining optimal pruning ratios before applying QAT.

**Title: Pruning and Quantization Logic Flow**
```mermaid
graph TD
    subgraph "Pruning_Logic_sensitivity_anal.py"
        Pruner["FPGMFilterPruner"]
        SenFile["sen.pickle"]
        PruneVars["prune_vars()"]
    end

    subgraph "Quantization_Logic_quant.py"
        QAT_Init["QAT(quant_config)"]
        Quantize["quanter.quantize(model)"]
    end

    subgraph "Shared_Infrastructure"
        BuildModel["build_model()"]
        ProgTrain["program.train()"]
    end

    BuildModel --> Pruner
    Pruner --> SenFile
    SenFile --> PruneVars
    PruneVars --> QAT_Init
    QAT_Init --> Quantize
    Quantize --> ProgTrain
```

**Sources:** [deploy/slim/prune/sensitivity_anal.py:88-174](), [deploy/slim/quantization/quant.py:160-176]()

---

# Page: Model Pruning

# Model Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/slim/prune/README.md](deploy/slim/prune/README.md)
- [deploy/slim/prune/README_en.md](deploy/slim/prune/README_en.md)
- [deploy/slim/prune/export_prune_model.py](deploy/slim/prune/export_prune_model.py)
- [deploy/slim/prune/sensitivity_anal.py](deploy/slim/prune/sensitivity_anal.py)
- [deploy/slim/quantization/README.md](deploy/slim/quantization/README.md)
- [deploy/slim/quantization/README_en.md](deploy/slim/quantization/README_en.md)
- [deploy/slim/quantization/export_model.py](deploy/slim/quantization/export_model.py)
- [deploy/slim/quantization/quant.py](deploy/slim/quantization/quant.py)
- [tools/export_center.py](tools/export_center.py)

</details>



This document describes the model pruning functionality in PaddleOCR, which leverages PaddleSlim to compress trained models by removing redundant filters and channels from neural network layers. Model pruning reduces model size and computational complexity while maintaining acceptable accuracy levels.

For quantization-based compression, see section 5.1. For complete training workflows, see section 4.

Sources: [deploy/slim/prune/README.md:1-11](), [deploy/slim/prune/README_en.md:1-11]()

---

## Overview

Model pruning addresses redundancy in complex neural networks by removing less important sub-models (filters/channels) from convolutional layers. This technique:

- **Reduces Model Size**: Fewer parameters mean smaller checkpoint and inference model files. [deploy/slim/prune/README_en.md:4-6]()
- **Improves Inference Speed**: Fewer computations required during forward passes. [deploy/slim/prune/README_en.md:4-6]()
- **Maintains Accuracy**: When done correctly, pruning can remove significant portions of filters with minimal accuracy degradation. [deploy/slim/prune/README_en.md:4-6]()
- **Enables Edge Deployment**: Pruned models are more suitable for resource-constrained environments. [deploy/slim/prune/README_en.md:15-16]()

PaddleOCR integrates [PaddleSlim](https://github.com/PaddlePaddle/PaddleSlim)'s filter pruning APIs to provide sensitivity-guided pruning for OCR models. [deploy/slim/prune/README.md:5-7]()

Sources: [deploy/slim/prune/README.md:1-11](), [deploy/slim/prune/README_en.md:1-11]()

---

## Pruning Workflow

The following diagram illustrates the complete model pruning pipeline in PaddleOCR:

**Figure 1: Pruning Data Flow**
```mermaid
flowchart TB
    PretrainedModel["PretrainedModel"]
    
    subgraph "Step1:SensitivityAnalysis"
        SensScript["deploy/slim/prune/sensitivity_anal.py"]
        SensProcess["IterativeLayerAnalysis"]
        SensFile["sen.pickle"]
    end
    
    subgraph "Step2:DeterminePruningStrategy"
        LoadSens["LoadSenPickle"]
        AnalyzeSens["AnalyzeAccuracyLoss"]
        SetRatios["SetPruningRatios"]
    end
    
    subgraph "Step3:ExportPrunedModel"
        ExportScript["deploy/slim/prune/export_prune_model.py"]
        PrunedParams["PrunedParameters"]
        InferenceModel["InferenceModel"]
    end
    
    subgraph "Step4:Deployment"
        Deploy["DeploymentTargets"]
    end
    
    PretrainedModel --> SensScript
    SensScript --> SensProcess
    SensProcess --> SensFile
    
    SensFile --> LoadSens
    LoadSens --> AnalyzeSens
    AnalyzeSens --> SetRatios
    
    SetRatios --> ExportScript
    PrunedParams --> ExportScript
    ExportScript --> InferenceModel
    
    InferenceModel --> Deploy
```
Sources: [deploy/slim/prune/README.md:15-21](), [deploy/slim/prune/README_en.md:15-20]()

---

## Sensitivity Analysis

Sensitivity analysis is the core of intelligent pruning. It determines how much each layer can be pruned without significantly degrading model performance. [deploy/slim/prune/README_en.md:38]()

### Implementation and Logic

The script `deploy/slim/prune/sensitivity_anal.py` orchestrates the analysis using the `FPGMFilterPruner` from PaddleSlim. [deploy/slim/prune/sensitivity_anal.py:88-92]()

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Pruner Class** | `FPGMFilterPruner` | Uses Filter Pruning via Geometric Median (FPGM) to identify redundant filters [deploy/slim/prune/sensitivity_anal.py:88-92](). |
| **Main Entry** | `main()` | Handles environment init, dataloader building, and pruning loop [deploy/slim/prune/sensitivity_anal.py:56-195](). |
| **Metric Logic** | `eval_fn()` | Returns `hmean` for detection or `acc` for recognition models [deploy/slim/prune/sensitivity_anal.py:124-134](). |
| **Parameter Filter** | `get_pruned_params()` | Filters parameters suitable for pruning (e.g., 4D tensors, excluding depthwise/transpose) [deploy/slim/prune/sensitivity_anal.py:41-53](). |

Sources: [deploy/slim/prune/sensitivity_anal.py:41-53](), [deploy/slim/prune/sensitivity_anal.py:88-92](), [deploy/slim/prune/sensitivity_anal.py:124-134](), [deploy/slim/prune/sensitivity_anal.py:56-195]()

The analysis can run in two modes based on the `run_sensitive_analysis` flag: [deploy/slim/prune/sensitivity_anal.py:136-150]()
1. **Automatic Analysis**: `run_sensitive_analysis = True` calculates the sensitivity of each convolution layer across multiple ratios and saves to `sen.pickle`. [deploy/slim/prune/sensitivity_anal.py:150-162]()
2. **Fixed Ratio**: `run_sensitive_analysis = False` applies a uniform pruning ratio (default 10%) across all eligible layers. [deploy/slim/prune/sensitivity_anal.py:167-172]()

Sources: [deploy/slim/prune/sensitivity_anal.py:136-172]()

### Running Sensitivity Analysis

To begin the process, execute the script with the corresponding configuration file and pre-trained model path:

```bash
python3 deploy/slim/prune/sensitivity_anal.py \
    -c configs/det/ch_ppocr_v2.0/ch_det_mv3_db_v2.0.yml \
    -o Global.pretrained_model="your_model_path" \
       Global.save_model_dir=./output/prune_model/
```

Sources: [deploy/slim/prune/README.md:53-56](), [deploy/slim/prune/README_en.md:57-61]()

### sen.pickle File Structure

The sensitivity file is a Python pickle containing a nested dictionary mapping parameter names to their accuracy impact at different pruning ratios. [deploy/slim/prune/README.md:39-43]()

```python
# Data format of sensitivity file
sen.pickle(Dict){
    'layer_weight_name_0': {
        'pruning_ratio_0': acc_loss, 
        'pruning_ratio_1': acc_loss
    },
    'layer_weight_name_1': { ... }
}
```

**Example Data**:
Pruning 10% of filters in `conv10_expand_weights` results in a performance drop of approximately 0.65%. [deploy/slim/prune/README_en.md:46-51]()

Sources: [deploy/slim/prune/README.md:39-51](), [deploy/slim/prune/README_en.md:42-50]()

---

## Model Export and Deployment

Once sensitivity analysis is complete and the model is fine-tuned, it must be exported to a format suitable for high-performance inference engines. [deploy/slim/prune/README_en.md:64-66]()

### Exporting Pruned Models

The script `deploy/slim/prune/export_prune_model.py` converts the pruned checkpoint into an inference model. It initializes a `FPGMFilterPruner` and applies the pruning plan before calling `paddle.jit.save` and `paddle.jit.to_static`. [deploy/slim/prune/export_prune_model.py:65-131]()

```bash
python deploy/slim/prune/export_prune_model.py \
    -c configs/det/ch_ppocr_v2.0/ch_det_mv3_db_v2.0.yml \
    -o Global.pretrained_model=./output/det_db/best_accuracy \
       Global.save_inference_dir=./prune/prune_inference_model
```

Sources: [deploy/slim/prune/README.md:58-63](), [deploy/slim/prune/README_en.md:64-69](), [deploy/slim/prune/export_prune_model.py:65-131]()

### Deployment Considerations

Pruned models are exported using `paddle.jit.to_static` with specific `InputSpec`. For recognition models, the height is typically fixed to 32, and variable length input is supported unless TPS (Thin Plate Spline) transformation is used. [deploy/slim/prune/export_prune_model.py:111-128]()

**Figure 2: Export and Inference Bridge**
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        EPM["deploy/slim/prune/export_prune_model.py"]
        FFP["FPGMFilterPruner"]
        TS["paddle.jit.to_static"]
        JS["paddle.jit.save"]
    end

    subgraph "InferenceSpace"
        PDMODEL["inference.pdmodel"]
        PDIPARAMS["inference.pdiparams"]
    end

    EPM --> FFP
    FFP -->|"prune_vars()"| TS
    TS --> JS
    JS --> PDMODEL
    JS --> PDIPARAMS
```
Sources: [deploy/slim/prune/export_prune_model.py:65-131]()

---

## Quantization vs. Pruning Comparison

PaddleOCR supports both pruning and quantization (QAT). They are often used together to achieve maximum compression. [deploy/slim/quantization/README.md:3-7]()

| Feature | Model Pruning | Model Quantization |
| :--- | :--- | :--- |
| **Method** | Removes filters/channels [deploy/slim/prune/README.md:4]() | Reduces precision (FP32 to INT8) [deploy/slim/quantization/README.md:4]() |
| **Tool** | `FPGMFilterPruner` [deploy/slim/prune/sensitivity_anal.py:92]() | `QAT` [deploy/slim/quantization/quant.py:41]() |
| **Main Files** | `sensitivity_anal.py`, `export_prune_model.py` | `quant.py`, `export_model.py` |
| **Output** | Fewer parameters | Same parameters, INT8 numerical range [deploy/slim/quantization/README.md:60]() |
| **Acceleration** | Reduces FLOPs [deploy/slim/prune/sensitivity_anal.py:84-86]() | Uses INT8 hardware instructions (e.g., TensorRT INT8) [deploy/slim/quantization/README.md:60]() |

Sources: [deploy/slim/quantization/README.md:3-7](), [deploy/slim/quantization/README.md:60](), [deploy/slim/quantization/quant.py:41](), [deploy/slim/prune/sensitivity_anal.py:84-92]()

**Figure 3: Compression API Association**
```mermaid
classDiagram
    class sensitivity_anal {
        +get_pruned_params()
        +eval_fn()
        +main()
    }
    class quant {
        +PACT
        +main()
    }
    class export_model {
        +main()
    }
    class FPGMFilterPruner {
        +sensitive()
        +prune_vars()
    }
    class QAT {
        +quantize()
    }
    
    sensitivity_anal --> FPGMFilterPruner : Uses
    quant --> QAT : Uses
    export_model --> QAT : Uses
```
Sources: [deploy/slim/quantization/quant.py:41-86](), [deploy/slim/prune/sensitivity_anal.py:92](), [deploy/slim/quantization/README.md:3-7](), [deploy/slim/quantization/export_model.py:130-131]()

---

# Page: Deployment and Inference

# Deployment and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/infer/predict_cls.py](tools/infer/predict_cls.py)
- [tools/infer/predict_det.py](tools/infer/predict_det.py)
- [tools/infer/predict_rec.py](tools/infer/predict_rec.py)
- [tools/infer/predict_system.py](tools/infer/predict_system.py)
- [tools/infer/utility.py](tools/infer/utility.py)

</details>



This document describes the deployment and inference capabilities of PaddleOCR, covering how models are loaded, executed, and optimized for production environments. The inference system supports multiple deployment options ranging from simple Python scripts to high-performance C++ executables and containerized services.

**Scope**: This page focuses on model inference (prediction) after models have been trained and exported. For information about model training, see page 4. For pipeline-level usage patterns, see page 2. For specific hardware platform configurations, see page 8.

## Deployment Options at a Glance

PaddleOCR supports several deployment paths, providing flexibility across different hardware and software stacks. Starting with version 3.5, a unified inference engine configuration mechanism has been introduced.

| Option | Reference Page | Key Entry Point |
|--------|---------------|-----------------|
| Python Inference | [Python Inference System](#6.1) | `tools/infer/predict_system.py` |
| High-Performance Inference | [High-Performance Inference](#6.2) | `tools/infer/utility.py` |
| C++ Inference | [C++ Inference and Build System](#6.3) | `deploy/cpp_infer/` |
| Service Deployment | [Service Deployment](#6.4) | `paddlex --serve` |
| Parallel / Multi-Device | [Parallel and Multi-Device Inference](#6.5) | `tools/infer/predict_system.py:main` |
| Mobile / Edge | [Mobile and Edge Deployment](#6.6) | `deploy/lite/` |

Sources: [tools/infer/utility.py:38-160](), [tools/infer/predict_system.py:48-61]()

## 6.1 Python Inference System

The Python inference system provides the foundation for running PaddleOCR models through a unified API. The system consists of predictor classes for individual tasks (detection, recognition, classification) and orchestration classes that combine these components into complete pipelines.

Diagram: Inference System Architecture and Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_Sys["OCR System Pipeline"]
        NS_Det["Text Detector"]
        NS_Rec["Text Recognizer"]
        NS_Cls["Text Classifier"]
    end
    
    subgraph "CodeEntitySpace"
        CE_Sys["tools/infer/predict_system.py:TextSystem"]
        CE_Det["tools/infer/predict_det.py:TextDetector"]
        CE_Rec["tools/infer/predict_rec.py:TextRecognizer"]
        CE_Cls["tools/infer/predict_cls.py:TextClassifier"]
        CE_Util["tools/infer/utility.py:create_predictor"]
    end
    
    NS_Sys --> CE_Sys
    NS_Det --> CE_Det
    NS_Rec --> CE_Rec
    NS_Cls --> CE_Cls
    
    CE_Sys --> CE_Det
    CE_Sys --> CE_Rec
    CE_Sys --> CE_Cls
    CE_Det --> CE_Util
    CE_Rec --> CE_Util
    CE_Cls --> CE_Util
```
Sources: [tools/infer/predict_det.py:36-153](), [tools/infer/predict_rec.py:39-181](), [tools/infer/predict_system.py:48-61](), [tools/infer/predict_cls.py:38-64](), [tools/infer/utility.py:38-160]()

The `TextSystem` class ([tools/infer/predict_system.py:48-61]()) orchestrates the complete OCR pipeline. Its `__call__` method ([tools/infer/predict_system.py:76-157]()) runs the detector, crops text regions using `get_rotate_crop_image` ([tools/infer/predict_system.py:129]()) or `get_minarea_rect_crop` ([tools/infer/predict_system.py:131]()), optionally executes the angle classifier [tools/infer/predict_cls.py:38](), and runs the text recognizer [tools/infer/predict_rec.py:39]().

For details, see [Python Inference System](#6.1).

Sources: [tools/infer/predict_system.py:48-158](), [tools/infer/predict_det.py:36-153](), [tools/infer/predict_rec.py:39-181](), [tools/infer/predict_cls.py:38-64]()

## 6.2 High-Performance Inference

High-performance inference (HPI) leverages hardware-accelerated backends like TensorRT, OpenVINO, and ONNX Runtime. Command-line parameters initialized in `tools/infer/utility.py:init_args` ([tools/infer/utility.py:38-160]()) control execution flags such as `--use_tensorrt`, `--precision`, and `--enable_mkldnn`.

Diagram: High-Performance and Multi-Device Execution Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLS_HPI["High-Performance Inference"]
        NLS_MP["Multi-Process Distribution"]
    end
    
    subgraph "CodeEntitySpace"
        CES_UtilArgs["tools/infer/utility.py:init_args"]
        CES_Pred["tools/infer/utility.py:create_predictor"]
        CES_SysMain["tools/infer/predict_system.py:main"]
    end
    
    NLS_HPI --> CES_UtilArgs
    NLS_HPI --> CES_Pred
    NLS_MP --> CES_SysMain
```
Sources: [tools/infer/utility.py:38-160](), [tools/infer/predict_system.py:185-190]()

For details on TensorRT, dynamic shapes, and CPU MKL-DNN optimization, see [High-Performance Inference](#6.2).

Sources: [tools/infer/utility.py:38-160](), [tools/infer/predict_system.py:185-190]()

## 6.3 C++ Inference and Build System

The C++ deployment path provides standalone executables with minimal dependencies for production environments. It utilizes a CMake-based build system located under `deploy/cpp_infer/` to manage dependencies like Paddle Inference, OpenCV, and MKL.

The build configuration supports GPU (`WITH_GPU`) and MKL (`WITH_MKL`) flags, compiling against the Paddle C++ inference library headers (`paddle_inference_api.h`) to produce the `ppocr` binary.

For details on the C++ build process and executable usage, see [C++ Inference and Build System](#6.3).

Sources: [tools/infer/utility.py:24]()

## 6.4 Service Deployment

PaddleOCR supports service-based deployment for high-stability production requirements. This includes HTTP API services via PaddleX or high-performance serving backends like Triton.

Configuration parameters like `use_pdserving` ([tools/infer/utility.py:135]()) enable specialized inference modes. Service deployment often utilizes Docker containers to ensure environment consistency and multi-language client SDK integration.

For details on Docker deployment and production API patterns, see [Service Deployment](#6.4).

Sources: [tools/infer/utility.py:135]()

## 6.5 Parallel and Multi-Device Inference

PaddleOCR supports parallel inference to increase throughput by distributing tasks across multiple processes or devices.

`tools/infer/predict_system.py` exposes multi-process execution via CLI flags. When `--use_mp=True` ([tools/infer/utility.py:149]()), the `main` entry point divides the `image_file_list` based on the `process_id` and `total_process_num` ([tools/infer/predict_system.py:186-187]()).

For details on task queue management and multi-GPU distribution, see [Parallel and Multi-Device Inference](#6.5).

Sources: [tools/infer/predict_system.py:185-188](), [tools/infer/utility.py:149-151]()

## 6.6 Mobile and Edge Deployment

On-device deployment is supported via Paddle-Lite and ONNX Runtime-based SDKs. Models are converted to specialized formats to optimize for ARM architectures and edge hardware.

Mobile deployment involves specialized orchestration of detection, classification, and recognition models. Optimized mobile variants include `PP-OCRv5_mobile_det` ([tools/infer/predict_det.py:42]()) and `PP-OCRv5_mobile_rec` ([tools/infer/predict_rec.py:45]()), alongside ONNX Runtime Android SDK integrations (`ppocr-android`).

For details on Paddle-Lite integration and mobile pipeline implementation, see [Mobile and Edge Deployment](#6.6).

Sources: [tools/infer/predict_det.py:42](), [tools/infer/predict_rec.py:45-52]()

---

# Page: Python Inference System

# Python Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppstructure/layout/README.md](ppstructure/layout/README.md)
- [ppstructure/layout/README_ch.md](ppstructure/layout/README_ch.md)
- [ppstructure/predict_system.py](ppstructure/predict_system.py)
- [ppstructure/recovery/README.md](ppstructure/recovery/README.md)
- [ppstructure/recovery/README_ch.md](ppstructure/recovery/README_ch.md)
- [ppstructure/recovery/recovery_to_doc.py](ppstructure/recovery/recovery_to_doc.py)
- [ppstructure/recovery/recovery_to_markdown.py](ppstructure/recovery/recovery_to_markdown.py)
- [ppstructure/recovery/requirements.txt](ppstructure/recovery/requirements.txt)
- [ppstructure/recovery/table_process.py](ppstructure/recovery/table_process.py)
- [ppstructure/utility.py](ppstructure/utility.py)
- [tools/infer/predict_cls.py](tools/infer/predict_cls.py)
- [tools/infer/predict_det.py](tools/infer/predict_det.py)
- [tools/infer/predict_rec.py](tools/infer/predict_rec.py)
- [tools/infer/predict_system.py](tools/infer/predict_system.py)
- [tools/infer/utility.py](tools/infer/utility.py)

</details>



## Purpose and Scope
This page details the low-level Python inference infrastructure in PaddleOCR, focusing on predictor creation, inference backend selection, model loading, tensor handling, and the unified engine configuration system. The inference system is implemented primarily in `tools/infer/` and provides the foundation for all Python-based model execution, while integrating with the `paddleocr` package configuration layer.

---

## 1. Overview and System Architecture

The Python inference system is built around modular predictor classes that handle preprocessing, inference execution via underlying runtimes, and postprocessing. The architecture bridges high-level text processing concepts with concrete code entities in `tools/infer/`.

### Architecture: Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_SYS["End-to-End OCR Pipeline"]
        NL_DET["Text Detection Module"]
        NL_REC["Text Recognition Module"]
        NL_CLS["Text Orientation Classifier"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        CE_SYS["tools/infer/predict_system.py:TextSystem"]
        CE_DET["tools/infer/predict_det.py:TextDetector"]
        CE_REC["tools/infer/predict_rec.py:TextRecognizer"]
        CE_CLS["tools/infer/predict_cls.py:TextClassifier"]
    end
    
    NL_SYS --> CE_SYS
    NL_DET --> CE_DET
    NL_REC --> CE_REC
    NL_CLS --> CE_CLS
```
*Figure 1: Component Mapping between Natural Language Concepts and Code Entities*

Sources: `[tools/infer/utility.py:38-156]()`, `[tools/infer/predict_det.py:36-157]()`, `[tools/infer/predict_rec.py:39-166]()`, `[tools/infer/predict_cls.py:38-138]()`, `[tools/infer/predict_system.py:48-158]()`

**Component Mapping Table:**

| Component | File Path & Class/Function | Purpose |
|-----------|----------------------------|---------|
| Predictor Factory | `[tools/infer/utility.py:38-156]()` | Parses arguments, configures hardware, creates inference engines. |
| Text Detector | `[tools/infer/predict_det.py:36-157]()` | Wraps text detection inference and bounding box postprocessing. |
| Text Recognizer | `[tools/infer/predict_rec.py:39-166]()` | Wraps text recognition inference and sequence decoding. |
| Text Classifier | `[tools/infer/predict_cls.py:38-138]()` | Wraps text orientation classification (0° / 180°). |
| Text System | `[tools/infer/predict_system.py:48-158]()` | Orchestrates end-to-end detection, classification, and recognition. |

Sources: `[tools/infer/utility.py:38-156]`, `[tools/infer/predict_det.py:36-157]`, `[tools/infer/predict_rec.py:39-166]`, `[tools/infer/predict_cls.py:38-138]`, `[tools/infer/predict_system.py:48-158]`

---

## 2. Unified Inference Engine Configuration

PaddleOCR introduces a unified inference-engine configuration mechanism: use `engine` to select the underlying inference engine, and use `engine_config` to pass engine-specific settings. If `engine` is not explicitly specified, the default behavior uses the PaddlePaddle framework for inference.

### Supported Engines and Configuration

| Engine Category | `engine` Values | Description |
|-----------------|-----------------|-------------|
| PaddlePaddle framework | `paddle`, `paddle_static`, `paddle_dynamic` | Runs on the PaddlePaddle framework. |
| Transformers | `transformers` | Runs on Hugging Face Transformers. |
| ONNX Runtime | `onnxruntime` | Runs on ONNX Runtime. |

- **`paddle_static` common fields**: `run_mode`, `device_type`, `device_id`, `cpu_threads`, `delete_pass`, `enable_new_ir`, `enable_cinn`, `trt_cfg_setting`, `trt_use_dynamic_shapes`, `mkldnn_cache_capacity`.
- **`paddle_dynamic` common fields**: `device_type`, `device_id`.
- **`transformers` common fields**: `dtype`, `device_type`, `device_id`, `trust_remote_code`, `attn_implementation`, `generation_config`, `model_kwargs`, `processor_kwargs`, `tokenizer_kwargs`.
- **`onnxruntime` common fields**: `device_type`, `device_id`, `providers`, `provider_options`, `graph_optimization_level`, `intra_op_num_threads`, `execution_mode`, `enable_mem_pattern`, `session_options`.

Sources: `[tools/infer/utility.py:38-156]()`

---

## 3. Model Loading and Predictor Creation (`utility.py`)

### Predictor Initialization and Hardware Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Inference Concepts"]
        NL_INIT["Model Initialization"]
        NL_BACK["Backend Selection"]
        NL_HW["Hardware Device Config"]
    end
    
    subgraph CodeEntitySpace["Code Entities in utility.py"]
        CE_INIT["tools/infer/utility.py:init_args"]
        CE_BACK["tools/infer/utility.py:use_onnx"]
        CE_HW["tools/infer/utility.py:use_gpu"]
    end
    
    NL_INIT --> CE_INIT
    NL_BACK --> CE_BACK
    NL_HW --> CE_HW
```
*Figure 2: Mapping of Model Initialization and Hardware Configurations to Code Entities*

Sources: `[tools/infer/utility.py:38-156]()`

The utility module `[tools/infer/utility.py:38-156]()` defines the argument parser (`init_args()`) which establishes flags for GPU (`use_gpu`), XPU (`use_xpu`), NPU (`use_npu`), MLU (`use_mlu`), and multi-process inference (`use_mp`) `[tools/infer/utility.py:41-151]()`. It also configures TensorRT parameters, MKLDNN, and CPU thread counts `[tools/infer/utility.py:53-134]()`.

Sources: `[tools/infer/utility.py:38-156]()`

---

## 4. Core Predictor Classes

### TextDetector
The `TextDetector` class (`[tools/infer/predict_det.py:36-157]()`) initializes detection preprocessing operators (`DetResizeForTest`, `NormalizeImage`, `ToCHWImage`, `KeepKeys`) and configures postprocessing algorithms such as `DBPostProcess`, `EASTPostProcess`, `SASTPostProcess`, `PSEPostProcess`, and `FCEPostProcess` `[tools/infer/predict_det.py:57-144]()`. It interfaces with the predictor created via `utility.create_predictor` `[tools/infer/predict_det.py:148-153]()`.

Sources: `[tools/infer/predict_det.py:36-157]()`

### TextRecognizer
The `TextRecognizer` class (`[tools/infer/predict_rec.py:39-166]()`) parses recognition shapes and maps recognition algorithms to label decoders such as `CTCLabelDecode`, `AttnLabelDecode`, `SARLabelDecode`, and `VLLabelDecode` `[tools/infer/predict_rec.py:73-174]()`. It also automatically extracts character dictionaries from `inference.yml` for PP-OCRv5/v6 models `[tools/infer/predict_rec.py:41-69]()`.

Sources: `[tools/infer/predict_rec.py:39-166]()`

### TextClassifier
The `TextClassifier` class (`[tools/infer/predict_cls.py:38-138]()`) handles text line orientation classification (`0` and `180` degrees) using `ClsPostProcess` `[tools/infer/predict_cls.py:51-58]()`. If classification scores exceed `cls_thresh`, images are rotated accordingly `[tools/infer/predict_cls.py:130-136]()`.

Sources: `[tools/infer/predict_cls.py:38-138]()`

### TextSystem
The `TextSystem` class (`[tools/infer/predict_system.py:48-158]()`) orchestrates detection, classification, and recognition. Its `__call__()` method executes bounding box detection `[tools/infer/predict_system.py:109]()`, box sorting (`sorted_boxes`) `[tools/infer/predict_system.py:124]()`, cropping (`get_rotate_crop_image`) `[tools/infer/predict_system.py:126-132]()`, optional classification `[tools/infer/predict_system.py:133-138]`, and recognition `[tools/infer/predict_system.py:144]()`.

Sources: `[tools/infer/predict_system.py:48-158]()`

---

## 5. Execution, Multi-Process, and Benchmarking

The inference scripts support multi-process execution (`use_mp`) controlled by `total_process_num` and `process_id` `[tools/infer/utility.py:149-151]()`, distributing image lists across parallel workers in `predict_system.py` `[tools/infer/predict_system.py:187]()`. Performance benchmarks and hardware warmup iterations are enabled via `--benchmark` and `--warmup` flags `[tools/infer/utility.py:137]`, `[tools/infer/utility.py:153]()`.

Sources: `[tools/infer/utility.py:137-155]()`, `[tools/infer/predict_system.py:185-190]()`

---

# Page: High-Performance Inference

# High-Performance Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/avh/README.md](deploy/avh/README.md)
- [deploy/avh/README_ch.md](deploy/avh/README_ch.md)
- [deploy/avh/configure_avh.sh](deploy/avh/configure_avh.sh)
- [deploy/avh/run_demo.sh](deploy/avh/run_demo.sh)
- [deploy/paddle2onnx/readme.md](deploy/paddle2onnx/readme.md)
- [docs/datasets/ocr_datasets.md](docs/datasets/ocr_datasets.md)
- [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md](docs/version3.x/inference_deployment/local_inference/inference_engine.en.md)
- [docs/version3.x/inference_deployment/local_inference/inference_engine.md](docs/version3.x/inference_deployment/local_inference/inference_engine.md)

</details>



## Purpose and Scope

High-Performance Inference (HPI) in PaddleOCR refers to a suite of optimization techniques and configurations that significantly accelerate model inference while maintaining accuracy. This includes hardware-accelerated inference backends (TensorRT, ONNX Runtime, MKLDNN), reduced precision computation (FP16, INT8), and optimized model formats (ONNX). This document covers the configuration, implementation logic, and usage of these optimization techniques, specifically focusing on the unified inference engine introduced in version 3.5, the `enable_hpi` flag, and the integration of `Paddle2ONNX` for cross-platform execution.

For information about basic Python inference workflows, see page 6.1 (Python Inference System). For C++ deployment with Paddle Inference API, see page 6.3 (C++ Inference and Build System).

Sources: [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:7-10]()

---

## Unified Inference Engine (PaddleOCR 3.5+)

PaddleOCR 3.5 introduced a unified inference engine configuration mechanism. Users can now select the underlying runtime using the `engine` parameter and pass specific settings via `engine_config` [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:7]().

### Supported Engines
| Engine Category | `engine` value | Description |
| :--- | :--- | :--- |
| **PaddlePaddle** | `paddle`, `paddle_static`, `paddle_dynamic` | Native framework execution. `paddle_static` is preferred for performance [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:20-27](). |
| **Transformers** | `transformers` | Based on Hugging Face Transformers [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:29](). |
| **ONNX Runtime** | `onnxruntime` | Cross-platform execution for ONNX models [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:30](). |

### Engine Selection and Configuration Logic
The selection logic prioritizes explicit `engine` settings. If `engine` is set, the legacy `enable_hpi` flag no longer takes effect [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:151]().

Title: "Unified Inference Engine Selection and Data Flow"
```mermaid
graph TD
    User["User Config / CLI"] --> Init["Predictor Initialization"]
    Init --> EngineCheck{"engine specified?"}
    
    subgraph "Legacy_Path"
        EngineCheck -- "No" --> HPI_Check{"enable_hpi?"}
        HPI_Check -- "Yes" --> HPI_Logic["Auto-select optimized backend"]
        HPI_Check -- "No" --> Default["Standard Paddle Inference"]
    end
    
    subgraph "Unified_Engine_Path"
        EngineCheck -- "Yes" --> EngineType{"Engine Type"}
        EngineType -- "paddle_static" --> StaticCfg["Apply engine_config:<br/>run_mode, trt_cfg, mkldnn"]
        EngineType -- "onnxruntime" --> ONNXCfg["Apply engine_config:<br/>providers, session_options"]
        EngineType -- "transformers" --> TransCfg["Apply engine_config:<br/>dtype, attn_implementation"]
    end

    StaticCfg --> P_Static["paddle.inference.Predictor"]
    ONNXCfg --> ORT_Sess["onnxruntime.InferenceSession"]
    TransCfg --> HF_Model["transformers.PreTrainedModel"]
```
Sources: [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:7-31](), [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:143-152]()

---

## TensorRT Acceleration for GPU

TensorRT is NVIDIA's high-performance deep learning inference optimizer. PaddleOCR integrates TensorRT via the `paddle_static` engine or the legacy `use_tensorrt` flag [tools/infer/utility.py:53]().

### TensorRT Configuration via engine_config
In the unified engine system, TensorRT is configured under the `paddle_static` bucket [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:79-97]():
- `run_mode`: Set to `trt_fp32`, `trt_fp16`, or `trt_int8`.
- `trt_use_dynamic_shapes`: Boolean to enable dynamic input support.
- `trt_collect_shape_range_info`: Used to calibrate dynamic shapes during a warmup phase.
- `trt_allow_rebuild_at_runtime`: Allows the engine to re-optimize if input shapes change significantly.

### Precision Modes
- **FP32**: Default precision [tools/infer/utility.py:55]().
- **FP16**: Significant speedup on modern GPUs (Tensor Cores) with minimal accuracy loss.
- **INT8**: Requires calibration or Post-Training Quantization (PTQ).

Sources: [tools/infer/utility.py:53-56](), [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:83-94]()

---

## CPU Optimization with MKLDNN (oneDNN)

MKLDNN provides optimized primitive operations for CPU inference.

### Implementation Details
- **Configuration**: Enabled via `run_mode: "mkldnn"` in `engine_config` [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:83]() or `--enable_mkldnn=True` in legacy CLI [tools/infer/utility.py:133]().
- **Threading**: The `cpu_threads` parameter controls the thread pool size for OpenMP/MKLDNN [tools/infer/utility.py:134]().
- **Cache Capacity**: `mkldnn_cache_capacity` controls the number of different shapes of primitives cached to avoid re-compilation overhead [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:97]().

Sources: [tools/infer/utility.py:133-134](), [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:83-97]()

---

## ONNX Model Export and Deployment

PaddleOCR supports exporting models to ONNX format using the `Paddle2ONNX` tool for execution via the `onnxruntime` engine [deploy/paddle2onnx/readme.md:3]().

### Conversion via Paddle2ONNX
The conversion requires a Paddle inference model (comprising `.pdmodel` and `.pdiparams`) [deploy/paddle2onnx/readme.md:39-40]().

```bash
paddle2onnx --model_dir ./inference/en_PP-OCRv3_det_infer \
--model_filename inference.pdmodel \
--params_filename inference.pdiparams \
--save_file ./inference/det_onnx/model.onnx \
--opset_version 11 \
--enable_onnx_checker True
```
Sources: [deploy/paddle2onnx/readme.md:57-65]()

### Dynamic Shape Handling in ONNX
OCR models often require dynamic shapes due to varying image sizes. `Paddle2ONNX` supports dynamic dimensions by default [deploy/paddle2onnx/readme.md:87](). Input shapes can be adjusted using the `paddle2onnx.optimize` tool to handle arbitrary batch sizes and image dimensions (e.g., `{'x': [-1, 3, -1, -1]}`) [deploy/paddle2onnx/readme.md:89-93]().

Sources: [deploy/paddle2onnx/readme.md:87-93]()

---

## Performance Testing and Benchmarking

PaddleOCR includes a benchmarking system to measure latency and throughput across different backends.

### Benchmark API
Setting `--benchmark=True` enables performance metric collection [tools/infer/utility.py:153](). 
- **System Latency**: The `TextSystem` class aggregates time for detection (`det`), recognition (`rec`), and classification (`cls`).
- **Per-Layer Latency**: While internal to the Paddle Inference runtime, the unified engine allows passing `trt_cfg_setting` to influence low-level profiling [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:89]().

Title: "TextSystem Performance Monitoring Flow"
```mermaid
graph LR
    Image["Input Image"] --> Det["TextDetector"]
    Det -->|elapse_det| Cls["TextClassifier"]
    Cls -->|elapse_cls| Rec["TextRecognizer"]
    Rec -->|elapse_rec| Output["Final Result"]
    
    subgraph "Time_Collection"
        T1["time.time()"]
        T2["time.time()"]
        T3["time.time()"]
    end
    
    Det -.-> T1
    Cls -.-> T2
    Rec -.-> T3
    T1 & T2 & T3 --> Dict["time_dict"]
```
Sources: [tools/infer/utility.py:153](), [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:89]()

---

## Specialized Hardware Backends

PaddleOCR supports a variety of alternative accelerators through specific flags in `tools/infer/utility.py`:
- **GPU**: NVIDIA GPUs via CUDA [tools/infer/utility.py:41]().
- **XPU**: Kunlunxin [tools/infer/utility.py:42]().
- **NPU**: Huawei Ascend [tools/infer/utility.py:43]().
- **MLU**: Cambricon [tools/infer/utility.py:44]().
- **Metax GPU**: MetaX [tools/infer/utility.py:45]().
- **GCU**: Enflame General Compute Unit [tools/infer/utility.py:47-51]().
- **Cortex-M55**: Deployment via TVM and Arm Virtual Hardware (AVH) for bare-metal edge devices [deploy/avh/README.md:20-23]().

Sources: [tools/infer/utility.py:41-51](), [deploy/avh/README.md:20-23]()

---

# Page: C++ Inference and Build System

# C++ Inference and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/cpp_infer/CMakeLists.txt](deploy/cpp_infer/CMakeLists.txt)
- [deploy/cpp_infer/tools/build.sh](deploy/cpp_infer/tools/build.sh)
- [test_tipc/configs/ch_PP-OCRv2/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt](test_tipc/configs/ch_PP-OCRv2/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt)
- [test_tipc/configs/ch_PP-OCRv2/model_linux_gpu_normal_normal_infer_python_linux_gpu_cpu.txt](test_tipc/configs/ch_PP-OCRv2/model_linux_gpu_normal_normal_infer_python_linux_gpu_cpu.txt)
- [test_tipc/configs/ch_PP-OCRv2_det/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt](test_tipc/configs/ch_PP-OCRv2_det/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt)
- [test_tipc/configs/ch_PP-OCRv2_rec/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt](test_tipc/configs/ch_PP-OCRv2_rec/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt)
- [test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt](test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt)
- [test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_infer_python_linux_gpu_cpu.txt](test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_infer_python_linux_gpu_cpu.txt)
- [test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_lite_cpp_arm_cpu.txt](test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_lite_cpp_arm_cpu.txt)
- [test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_lite_cpp_arm_gpu_opencl.txt](test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_lite_cpp_arm_gpu_opencl.txt)
- [test_tipc/configs/ch_PP-OCRv3_det/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt](test_tipc/configs/ch_PP-OCRv3_det/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt)
- [test_tipc/test_inference_cpp.sh](test_tipc/test_inference_cpp.sh)
- [test_tipc/test_inference_python.sh](test_tipc/test_inference_python.sh)

</details>



## Purpose and Scope

The C++ inference system for PaddleOCR provides a high-performance, native implementation for production deployment. By leveraging the **Paddle Inference** library, it offers lower latency, reduced memory overhead, and better resource utilization compared to the Python-based pipeline. This system is designed to produce a standalone executable (`ppocr`) capable of running full OCR pipelines (detection, classification, and recognition) across Linux and Windows environments [deploy/cpp_infer/CMakeLists.txt:2-4]().

**Key Capabilities:**
- **Cross-Platform Support:** Unified build logic for Linux (GCC) and Windows (MSVC) [deploy/cpp_infer/CMakeLists.txt:42-67]().
- **Hardware Acceleration:** Support for Intel MKL/OneDNN (CPU) and CUDA/cuDNN (GPU) [deploy/cpp_infer/CMakeLists.txt:9-10]().
- **Flexible Linking:** Options for static linking to simplify deployment or shared linking for smaller binaries [deploy/cpp_infer/CMakeLists.txt:11]().
- **Automated Build Scripts:** Helper scripts such as `tools/build.sh` to streamline configuration and compilation [deploy/cpp_infer/tools/build.sh:1-22]().

Sources: [deploy/cpp_infer/CMakeLists.txt:1-67](), [deploy/cpp_infer/tools/build.sh:1-22]()

---

## System Architecture

### C++ Inference Stack and Data Flow

The architecture bridges high-level OCR logic with low-level hardware acceleration through the Paddle Inference API. The build system configures the environment to link against specialized math libraries and the Paddle core.

**C++ Build and Inference Entity Mapping**
```mermaid
graph TB
    subgraph Build_System_Entities
        CMake["CMakeLists.txt"]
        BuildSH["tools/build.sh"]
    end
    
    subgraph Execution_Entities
        PPOCR_EXE["ppocr"]
        PaddleLib["libpaddle_inference.so/a"]
        OpenCV["OpenCV"]
    end
    
    subgraph Pipeline_Logic_Entities
        CMake -->|"Generates"| PPOCR_EXE
        BuildSH -->|"Invokes"| CMake
        PPOCR_EXE -->|"Links"| PaddleLib
        PPOCR_EXE -->|"Links"| OpenCV
    end
```
Sources: [deploy/cpp_infer/CMakeLists.txt:2-11](), [deploy/cpp_infer/tools/build.sh:11-22]()

---

## Build System Configuration

### CMake Project Definition
The project is managed via `CMakeLists.txt` (version 3.14+) and adheres to the **C++11** standard [deploy/cpp_infer/CMakeLists.txt:1-7]().

### Compilation Options
Users can toggle features using CMake options during configuration:

| Option | Default | Description |
| :--- | :--- | :--- |
| `WITH_MKL` | `ON` | Enable Intel Math Kernel Library and OneDNN (MKL-DNN) support [deploy/cpp_infer/CMakeLists.txt:9](). |
| `WITH_GPU` | `OFF` | Enable GPU inference via CUDA/cuDNN [deploy/cpp_infer/CMakeLists.txt:10](). |
| `WITH_STATIC_LIB` | `ON` | Link Paddle Inference as a static library [deploy/cpp_infer/CMakeLists.txt:11](). |
| `USE_FREETYPE` | `OFF` | Enable FreeType for advanced font rendering in results [deploy/cpp_infer/CMakeLists.txt:12](). |

### Required Environment Variables
The build system requires absolute paths to core dependencies passed via `-D` flags. Failure to provide these results in a `FATAL_ERROR` during the CMake configuration phase [deploy/cpp_infer/CMakeLists.txt:33-40]().

- `PADDLE_LIB`: Path to the Paddle Inference C++ prediction library [deploy/cpp_infer/CMakeLists.txt:14,34]().
- `OPENCV_DIR`: Path to the OpenCV installation [deploy/cpp_infer/CMakeLists.txt:15,38]().
- `CUDA_LIB` / `CUDNN_LIB`: Paths to NVIDIA libraries (required if `WITH_GPU=ON`) [deploy/cpp_infer/CMakeLists.txt:16-17,98-103]().

Sources: [deploy/cpp_infer/CMakeLists.txt:9-40](), [deploy/cpp_infer/CMakeLists.txt:98-103]()

---

## Dependency Management

### Library Resolution Strategy
The system manages dependencies by including specific directories from the `PADDLE_LIB` structure, which typically bundles third-party components:

1. **Paddle-Bundled Third Party:** Headers for Protobuf, Glog, Gflags, xxhash, zlib, ONNXRuntime, Paddle2ONNX, YAML-CPP, and OpenVINO are sourced from `third_party/install/` [deploy/cpp_infer/CMakeLists.txt:109-118]().
2. **Math Libraries:**
   - If `WITH_MKL` is ON: Links `mklml` and `libiomp5`. On Linux, it attempts to copy the MKL library to `/usr/lib` [deploy/cpp_infer/CMakeLists.txt:136-145]().
   - If `WITH_MKL` is OFF: Falls back to `openblas` [deploy/cpp_infer/CMakeLists.txt:155-161]().
3. **OneDNN (MKLDNN):** If the `onednn` path exists in third-party installs, it is automatically included and linked as `libdnnl.so.3` (Linux) or `mkldnn.lib` (Windows) [deploy/cpp_infer/CMakeLists.txt:146-154]().

**Dependency Linking Flow**
```mermaid
graph LR
    subgraph External_Dependencies
        OpenCV["OpenCV"]
        CUDA["CUDA_or_cuDNN"]
    end

    subgraph Paddle_Inference_Package
        StaticLib["paddle_inference.a"]
        SharedLib["paddle_inference.so"]
        ThirdParty["third_party/install/*"]
    end

    ThirdParty --> HeaderSearch["Include_Paths"]
    StaticLib -->|"WITH_STATIC_LIB"| Linker["Linker"]
    SharedLib -->|"else"| Linker
    OpenCV --> Linker
    CUDA -->|"WITH_GPU"| Linker
    Linker --> PPOCR["ppocr"]
```
Sources: [deploy/cpp_infer/CMakeLists.txt:109-180]()

---

## Compilation and Build Process

### Linux Build Workflow
On Linux, the build uses GCC with `-O3` optimizations and `-fopenmp` for parallel CPU execution [deploy/cpp_infer/CMakeLists.txt:90-92](). A helper script `tools/build.sh` automates directory creation and CMake invocation [deploy/cpp_infer/tools/build.sh:6-22]().

```bash
# Typical manual build sequence using tools/build.sh parameters
mkdir build && cd build
cmake .. -DPADDLE_LIB=/path/to/lib -DOPENCV_DIR=/path/to/opencv -DWITH_GPU=OFF
make -j
```
Sources: [deploy/cpp_infer/tools/build.sh:6-22](), [deploy/cpp_infer/CMakeLists.txt:88-95]()

### Windows Build Workflow
The Windows build utilizes MSVC. Key differences include:
- **Static Runtime Replacement:** The `safe_set_static_flag` macro replaces `/MD` (Dynamic CRT) with `/MT` (Static CRT) across all build configurations to ensure deployment portability [deploy/cpp_infer/CMakeLists.txt:19-27](), [deploy/cpp_infer/CMakeLists.txt:79-81]().
- **Library Naming:** Uses `.lib` extensions and handles specific DLL declarations like `GOOGLE_GLOG_DLL_DECL` [deploy/cpp_infer/CMakeLists.txt:71](), [deploy/cpp_infer/CMakeLists.txt:139]().

Sources: [deploy/cpp_infer/CMakeLists.txt:19-27](), [deploy/cpp_infer/CMakeLists.txt:71](), [deploy/cpp_infer/CMakeLists.txt:79-81]()

---

## TIPC Integration and Testing

The C++ executable `ppocr` is validated through the Test Inference Performance and Consistency (TIPC) framework. Scripts such as `test_tipc/test_inference_cpp.sh` parse configuration parameters from model-specific configuration files (e.g., `test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt`) to execute automated validation routines across multiple thread counts, batch sizes, and hardware backends [test_tipc/test_inference_cpp.sh:1-50](), [test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt:1-20]().

Sources: [test_tipc/test_inference_cpp.sh:1-50](), [test_tipc/configs/ch_PP-OCRv3/model_linux_gpu_normal_normal_infer_cpp_linux_gpu_cpu.txt:1-20]()

---

# Page: Service Deployment

# Service Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/hubserving/README.md](deploy/docker/hubserving/README.md)
- [deploy/docker/hubserving/README_cn.md](deploy/docker/hubserving/README_cn.md)
- [deploy/docker/hubserving/cpu/Dockerfile](deploy/docker/hubserving/cpu/Dockerfile)
- [deploy/docker/hubserving/gpu/Dockerfile](deploy/docker/hubserving/gpu/Dockerfile)
- [deploy/docker/hubserving/sample_request.txt](deploy/docker/hubserving/sample_request.txt)
- [deploy/hubserving/ocr_cls/__init__.py](deploy/hubserving/ocr_cls/__init__.py)
- [deploy/hubserving/ocr_cls/config.json](deploy/hubserving/ocr_cls/config.json)
- [deploy/hubserving/ocr_cls/module.py](deploy/hubserving/ocr_cls/module.py)
- [deploy/hubserving/ocr_cls/params.py](deploy/hubserving/ocr_cls/params.py)
- [deploy/hubserving/ocr_det/__init__.py](deploy/hubserving/ocr_det/__init__.py)
- [deploy/hubserving/ocr_det/config.json](deploy/hubserving/ocr_det/config.json)
- [deploy/hubserving/ocr_det/module.py](deploy/hubserving/ocr_det/module.py)
- [deploy/hubserving/ocr_det/params.py](deploy/hubserving/ocr_det/params.py)
- [deploy/hubserving/ocr_rec/__init__.py](deploy/hubserving/ocr_rec/__init__.py)
- [deploy/hubserving/ocr_rec/module.py](deploy/hubserving/ocr_rec/module.py)
- [deploy/hubserving/ocr_rec/params.py](deploy/hubserving/ocr_rec/params.py)
- [deploy/hubserving/ocr_system/__init__.py](deploy/hubserving/ocr_system/__init__.py)
- [deploy/hubserving/ocr_system/config.json](deploy/hubserving/ocr_system/config.json)
- [deploy/hubserving/ocr_system/module.py](deploy/hubserving/ocr_system/module.py)
- [deploy/hubserving/ocr_system/params.py](deploy/hubserving/ocr_system/params.py)
- [deploy/hubserving/readme.md](deploy/hubserving/readme.md)
- [deploy/hubserving/readme_en.md](deploy/hubserving/readme_en.md)
- [deploy/hubserving/structure_system/__init__.py](deploy/hubserving/structure_system/__init__.py)
- [deploy/hubserving/structure_system/config.json](deploy/hubserving/structure_system/config.json)
- [deploy/hubserving/structure_system/module.py](deploy/hubserving/structure_system/module.py)
- [deploy/hubserving/structure_system/params.py](deploy/hubserving/structure_system/params.py)
- [deploy/hubserving/structure_table/__init__.py](deploy/hubserving/structure_table/__init__.py)
- [deploy/hubserving/structure_table/module.py](deploy/hubserving/structure_table/module.py)
- [deploy/hubserving/structure_table/params.py](deploy/hubserving/structure_table/params.py)
- [tools/test_hubserving.py](tools/test_hubserving.py)

</details>



This page documents the deployment strategies for PaddleOCR models as HTTP prediction services, covering modular PaddleHub Serving for specialized tasks, high-performance inference configurations, containerized production patterns for OCR pipelines, and client SDK integrations.

---

## 1. Overview

PaddleOCR provides multiple service deployment strategies depending on the target environment and performance requirements:
- **Based on PaddleHub Serving**: A modular HTTP solution providing granular service packages for detection, recognition, angle classification, and layout analysis. Code path: `deploy/hubserving`. [deploy/hubserving/readme_en.md:17-18]()
- **Based on PaddleServing**: A high-stability production deployment framework supporting gRPC and HTTP, suitable for high-concurrency scenarios. Code path: `deploy/pdserving`. [deploy/hubserving/readme_en.md:18-18]()
- **Docker Deployment**: Containerized environments for both CPU and GPU, ensuring consistent dependency management for complex OCR stacks. [deploy/docker/hubserving/gpu/Dockerfile:1-34]()
- **PyInstaller Packaging**: Support for creating standalone executables for Windows/Linux environments, allowing deployment without a full Python environment.

Sources: [deploy/hubserving/readme_en.md:16-19](), [deploy/docker/hubserving/gpu/Dockerfile:1-34]()

---

## 2. PaddleHub Serving Architecture & Implementation

For users requiring modular deployment (e.g., only detection or only recognition as a standalone service) or rapid prototyping, PaddleOCR offers `hubserving`. [deploy/hubserving/readme_en.md:16-18]()

### 2.1 Service Modules
The `deploy/hubserving` directory contains specialized service packages that can be installed via `hub install`. [deploy/hubserving/readme_en.md:22-34]()

| Service Module | Functionality | Implementation Class |
| :--- | :--- | :--- |
| `ocr_det` | Text Detection | `OCRDet` [deploy/hubserving/ocr_det/module.py:46-46]() |
| `ocr_rec` | Text Recognition | `OCRRec` [deploy/hubserving/ocr_rec/module.py:44-44]() |
| `ocr_cls` | Angle Classification | `OCRCls` [deploy/hubserving/ocr_cls/module.py:44-44]() |
| `ocr_system` | End-to-End OCR | `OCRSystem` [deploy/hubserving/ocr_system/module.py:47-47]() |
| `structure_layout` | Layout Analysis | [deploy/hubserving/readme_en.md:29-29]() |
| `structure_table` | Table Recognition | [deploy/hubserving/readme_en.md:30-30]() |
| `structure_system`| PP-Structure | [deploy/hubserving/readme_en.md:31-31]() |
| `kie_ser` | KIE (SER) | [deploy/hubserving/readme_en.md:32-32]() |
| `kie_ser_re` | KIE (SER+RE) | [deploy/hubserving/readme_en.md:33-33]() |

Sources: [deploy/hubserving/readme_en.md:22-34]()

### 2.2 Internal Implementation and Flow
Each module inherits from `hub.Module` and implements an `_initialize` method to load the model and a `predict` method for inference. The `serving` decorator marks the entry point for HTTP requests, which decodes base64 images into OpenCV format using `base64_to_cv2`. [deploy/hubserving/ocr_system/module.py:47-48](), [deploy/hubserving/ocr_system/module.py:100-100](), [deploy/hubserving/ocr_system/module.py:147-154]()

HubServing Entity Relationship and Control Flow
```mermaid
flowchart TD
    HubCLI["hub serving start"]
    ConfigJSON["config.json\n(use_gpu, workers)"]
    ModuleClass["OCRSystem\n(deploy/hubserving/ocr_system/module.py)"]
    ParamsFunc["read_params()\n(deploy/hubserving/ocr_system/params.py)"]
    TextSys["TextSystem\n(tools/infer/predict_system.py)"]
    Base64Dec["base64_to_cv2\n(tools/infer/utility.py)"]
    PredictFunc["predict()\n(OCRSystem.predict)"]

    HubCLI -->|"loads"| ConfigJSON
    ConfigJSON -->|"initializes"| ModuleClass
    ModuleClass -->|"calls"| ParamsFunc
    ModuleClass -->|"instantiates"| TextSys
    ModuleClass -->|"decodes input"| Base64Dec
    Base64Dec -->|"passes image data"| PredictFunc
    TextSys -->|"executes inference"| PredictFunc
```
Sources: [deploy/hubserving/ocr_system/module.py:47-70](), [deploy/hubserving/ocr_system/params.py:24-73](), [deploy/hubserving/readme_en.md:113-136](), [deploy/hubserving/ocr_system/module.py:147-154]()

### 2.3 Configuration and Scaling
Services can be started via command line for CPU-only tasks or via `config.json` for GPU support. [deploy/hubserving/readme_en.md:89-96](), [deploy/hubserving/readme_en.md:113-121]()
- **Multi-processing**: Enabled via `--use_multiprocess` for multi-core CPU machines. [deploy/hubserving/readme_en.md:103-104]()
- **GPU Acceleration**: Enabled by setting `use_gpu: true` in `config.json` and exporting `CUDA_VISIBLE_DEVICES`. [deploy/hubserving/readme_en.md:126-153]()
- **Constraint**: `use_gpu` and `use_multiprocess` cannot be `true` at the same time. [deploy/hubserving/readme_en.md:148-148]()

Sources: [deploy/hubserving/readme_en.md:89-153]()

---

## 3. Docker Deployment and Containerized Patterns

### 3.1 Dockerfile Configuration
Official Dockerfiles provide a consistent environment. For HubServing, images are based on Python 3.7 and Paddle 2.0.0. [deploy/docker/hubserving/gpu/Dockerfile:2-7]()

Containerized Service Architecture
```mermaid
flowchart LR
    subgraph Host_Machine["Host Machine"]
        Images["Source Images"]
        ClientScript["test_hubserving.py\n(tools/test_hubserving.py)"]
    end
    
    subgraph Docker_Container["Docker Container"]
        HubServ["OCRSystem\n(deploy/hubserving/ocr_system/module.py)"]
        InferDir["/PaddleOCR/inference/"]
        ModuleParams["params.py\n(read_params)"]
        
        HubServ -->|"reads config"| ModuleParams
        ModuleParams -->|"points to models"| InferDir
    end

    Images --> ClientScript
    ClientScript -->|"HTTP POST (JSON/Base64)"| HubServ
    HubServ -->|"JSON Response"| ClientScript
```
Sources: [deploy/docker/hubserving/gpu/Dockerfile:10-34](), [tools/test_hubserving.py:114-115](), [deploy/hubserving/ocr_system/params.py:28-67]()

| Environment | Base Image | Entrypoint Command |
|---|---|---|
| **GPU HubServing** | `registry.baidubce.com/paddlepaddle/paddle:2.0.0-gpu-cuda10.1-cudnn7` | `hub install ... && hub serving start -m ocr_system` [deploy/docker/hubserving/gpu/Dockerfile:2-34]() |
| **CPU HubServing** | `paddlepaddle/paddle:2.0.0` | `hub install ... && hub serving start -m ocr_system` [deploy/docker/hubserving/cpu/Dockerfile:2-30]() |

Sources: [deploy/docker/hubserving/gpu/Dockerfile:2-34](), [deploy/docker/hubserving/cpu/Dockerfile:2-30]()

---

## 4. Client Request Flow and Testing Utilities

Clients interact with the service by sending JSON payloads containing base64 encoded images. The testing utility `tools/test_hubserving.py` demonstrates the standard workflow:
1. **Encoding**: Convert image to base64 using `cv2_to_base64`. [tools/test_hubserving.py:39-40]()
2. **Request**: Send HTTP POST to the server URL (e.g., `http://[ip]:[port]/predict/ocr_system`). [tools/test_hubserving.py:115-115](), [deploy/hubserving/readme_en.md:168-177]()
3. **Response Handling**: Parse JSON results which include text, confidence, and `text_region` coordinates. [tools/test_hubserving.py:119-119](), [deploy/hubserving/readme_en.md:194-203]()

Sources: [tools/test_hubserving.py:39-121](), [deploy/hubserving/readme_en.md:168-203]()

---

## 5. Configuration, Parameters, and Stability

The service logic is driven by `params.py` files within each module directory. These files define the underlying algorithm and threshold parameters used by the inference engines. [deploy/hubserving/ocr_system/params.py:24-73]()

**Key Deployment Parameters**
| Parameter | Role | Default (System) |
|---|---|---|
| `det_algorithm` | Text detection algorithm | "DB" [deploy/hubserving/ocr_system/params.py:28-28]() |
| `rec_algorithm` | Text recognition algorithm | "CRNN" [deploy/hubserving/ocr_system/params.py:46-46]() |
| `det_db_thresh` | Binarization threshold for DB | 0.3 [deploy/hubserving/ocr_system/params.py:34-34]() |
| `use_angle_cls` | Whether to use angle classifier | True [deploy/hubserving/ocr_system/params.py:57-57]() |
| `use_pdserving` | Toggle for PaddleServing backend | False [deploy/hubserving/ocr_system/params.py:69-69]() |

Sources: [deploy/hubserving/ocr_system/params.py:24-73](), [deploy/hubserving/ocr_det/params.py:24-48](), [deploy/hubserving/ocr_rec/params.py:24-41]()

---

## 6. Multi-language Client SDKs and Standalone Packaging

PaddleOCR provides official SDKs and packaging utilities for interacting with hosted cloud services or self-hosted instances. These SDKs handle authentication, asynchronous job polling, and result parsing.

- **Python SDK**: Provides client classes for synchronous and asynchronous interactions.
- **TypeScript/Node.js**: Available via the official API wrapper packages.
- **Go SDK**: For high-performance backend integration.
- **CLI**: The command line utility allows quick testing of the cloud service.
- **PyInstaller Packaging**: Bundles the inference engine and dependencies into a standalone executable for offline deployment.

Sources: [deploy/hubserving/readme_en.md:1-19]()

---

# Page: Parallel and Multi-Device Inference

# Parallel and Multi-Device Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md](docs/version3.x/other_devices_support/multi_devices_use_guide.en.md)
- [docs/version3.x/other_devices_support/multi_devices_use_guide.md](docs/version3.x/other_devices_support/multi_devices_use_guide.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md](docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_NPU.md](docs/version3.x/other_devices_support/paddlepaddle_install_NPU.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_XPU.en.md](docs/version3.x/other_devices_support/paddlepaddle_install_XPU.en.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_XPU.md](docs/version3.x/other_devices_support/paddlepaddle_install_XPU.md)
- [tools/infer/predict_cls.py](tools/infer/predict_cls.py)
- [tools/infer/predict_det.py](tools/infer/predict_det.py)
- [tools/infer/predict_rec.py](tools/infer/predict_rec.py)
- [tools/infer/predict_system.py](tools/infer/predict_system.py)
- [tools/infer/utility.py](tools/infer/utility.py)

</details>



This page explains parallel inference architecture, task queues, multi-GPU distribution, and throughput optimization techniques across multiple compute devices in PaddleOCR. Two main approaches are supported: PaddleOCR's built-in multi-device support for parallel execution via pipeline wrappers, and advanced multi-process sharding for high-throughput document processing.

For general inference setup, see [Python Inference System](#6.1). For GPU-specific optimizations, see [High-Performance Inference](#6.2). For production deployment patterns, see [Service Deployment](#6.4).

---

## Built-in Multi-Device Parallel Inference

PaddleOCR pipelines support native multi-device parallelism by distributing inference tasks across hardware accelerators using argument parsers and process sharding logic defined in `tools/infer/utility.py` [tools/infer/utility.py:38-57]() and `tools/infer/predict_system.py` [tools/infer/predict_system.py:185-187]().

### Device Specification Syntax

Device targets are configured via command-line arguments parsed by `init_args()` in `tools/infer/utility.py` [tools/infer/utility.py:38-57](). The system supports multiple backend switches:

| Device Type | Argument | Description | Code Reference |
|---------------|-------------|-------------|----------------|
| **CPU** | `--use_gpu=False` | Use CPU execution | `tools/infer/utility.py:41`, `tools/infer/utility.py:133-134` |
| **NVIDIA GPU** | `--use_gpu=True --gpu_id=0` | Use specific NVIDIA GPU ID | `tools/infer/utility.py:41`, `tools/infer/utility.py:57` |
| **Kunlunxin XPU** | `--use_xpu=True` | Use Baidu Kunlun XPU | `tools/infer/utility.py:42` |
| **Huawei NPU** | `--use_npu=True` | Use Huawei Ascend NPU | `tools/infer/utility.py:43` |
| **Cambricon MLU** | `--use_mlu=True` | Use Cambricon MLU | `tools/infer/utility.py:44` |
| **MetaX GPU** | `--use_metax_gpu=True` | Use MetaX GPU | `tools/infer/utility.py:45` |
| **Enflame GCU** | `--use_gcu=True` | Use Enflame General Compute Unit | `tools/infer/utility.py:47-51` |

Sources: `tools/infer/utility.py:41-57`, `tools/infer/utility.py:133-134`

### Multi-Process Support

PaddleOCR provides multi-process parameters to partition workloads across CPU cores or GPU devices via `use_mp`, `total_process_num`, and `process_id` (`tools/infer/utility.py:149-151`).

*   `use_mp`: Boolean switch enabling multi-process sharding (`tools/infer/utility.py:149`).
*   `total_process_num`: Total concurrent processes spawned (`tools/infer/utility.py:150`).
*   `process_id`: Current process rank used to slice the file list (`tools/infer/utility.py:151`).

Inside `main()` in `tools/infer/predict_system.py`, the image list is sharded using slice operations: `image_file_list[args.process_id :: args.total_process_num]` (`tools/infer/predict_system.py:187`).

```bash
# Example: Running OCR with 4 parallel processes on CPU
python tools/infer/predict_system.py --image_dir="./imgs" --use_gpu=False --use_mp=True --total_process_num=4
```

Sources: `tools/infer/utility.py:149-151`, `tools/infer/predict_system.py:185-187`

---

## Multi-Device Architecture

PaddleOCR manages execution across different hardware by initializing specific predictor instances for each processing stage through `utility.create_predictor` (`tools/infer/utility.py`).

### Parallel Execution Flow

Title: "PaddleOCR Inference Engine Orchestration"
```mermaid
graph TB
    subgraph "Natural_Language_Control_Space"
        CLI["CommandLine Arguments Parser"]
        Predictor["OCR System Coordinator"]
    end
    
    subgraph "Code_Entity_Space"
        InitArgs["tools/infer/utility.py: init_args()"]
        TextSys["tools/infer/predict_system.py: TextSystem"]
        CreatePred["tools/infer/utility.py: create_predictor()"]
        PaddleInf["paddle.inference: Predictor"]
    end
    
    subgraph "Hardware_Abstraction_Layer"
        GPU["GPU (CUDA/TensorRT)"]
        CPU["CPU (MKLDNN/Threads)"]
        XPU["XPU (Kunlunxin)"]
        NPU["NPU (Ascend)"]
    end
    
    CLI --> InitArgs
    Predictor --> TextSys
    InitArgs --> CreatePred
    TextSys --> CreatePred
    CreatePred --> PaddleInf
    
    PaddleInf --> GPU
    PaddleInf --> CPU
    PaddleInf --> XPU
    PaddleInf --> NPU
```
Sources: `tools/infer/utility.py:38-57`, `tools/infer/predict_system.py:48-60`

### Configuration for Parallelism

*   **CPU Threading**: Configured via `cpu_threads` (`tools/infer/utility.py:134`), setting thread pools for MKL-DNN and OpenMP backends.
*   **Device Assignment**: Controlled by `gpu_id` (`tools/infer/utility.py:57`) or process sharding via `use_mp` (`tools/infer/predict_system.py:187`).

Sources: `tools/infer/utility.py:57`, `tools/infer/utility.py:134`, `tools/infer/predict_system.py:48`, `tools/infer/predict_system.py:187`

---

## Task Queue and Throughput Optimization

In multi-stage pipelines (Detection -> Classification -> Recognition), overall throughput is optimized by grouping image crops into dynamic batches at each stage.

### Pipeline Batching Architecture

Title: "Multi-Stage Pipeline Batching"
```mermaid
graph LR
    subgraph "Pipeline_Stages"
        DetStage["Text Detection Stage"]
        ClsStage["Angle Classification Stage"]
        RecStage["Text Recognition Stage"]
    end
    
    subgraph "Code_Entity_Batching"
        Det["tools/infer/predict_det.py: TextDetector"]
        DetBatch["tools/infer/utility.py: max_batch_size"]
        Cls["tools/infer/predict_cls.py: TextClassifier"]
        ClsBatch["tools/infer/utility.py: cls_batch_num"]
        Rec["tools/infer/predict_rec.py: TextRecognizer"]
        RecBatch["tools/infer/utility.py: rec_batch_num"]
    end
    
    DetStage --> Det
    Det --> DetBatch
    DetBatch --> ClsStage
    ClsStage --> Cls
    Cls --> ClsBatch
    ClsBatch --> RecStage
    RecStage --> Rec
    Rec --> RecBatch
```
Sources: `tools/infer/predict_det.py:36`, `tools/infer/predict_cls.py:38`, `tools/infer/predict_rec.py:39`, `tools/infer/utility.py:72`, `tools/infer/utility.py:102`, `tools/infer/utility.py:130`

### Key Throughput Parameters

| Parameter | Impact | File Reference |
|-----------|--------|----------------|
| `max_batch_size` | Detection batch size | `tools/infer/utility.py:72` |
| `cls_batch_num` | Classification batch size | `tools/infer/utility.py:130` |
| `rec_batch_num` | Recognition batch size | `tools/infer/utility.py:102` |
| `cpu_threads` | CPU execution threads | `tools/infer/utility.py:134` |

In `TextClassifier` (`tools/infer/predict_cls.py:38`), throughput is further enhanced by sorting text crops by aspect ratio prior to batching (`tools/infer/predict_cls.py:92-97`), minimizing padding overhead.

Sources: `tools/infer/utility.py:72-134`, `tools/infer/predict_cls.py:38`, `tools/infer/predict_cls.py:92-97`, `tools/infer/predict_rec.py:74`, `tools/infer/predict_det.py:72`

---

## High-Performance Optimization Strategies

PaddleOCR leverages backend-specific features to maximize throughput on multi-device setups:

1.  **MKLDNN Acceleration**: Intel CPU acceleration enabled via `--enable_mkldnn=True` (`tools/infer/utility.py:133`).
2.  **TensorRT Engine**: NVIDIA GPU acceleration enabled via `--use_tensorrt=True` (`tools/infer/utility.py:53`), supporting `fp32`, `fp16`, and `int8` precision modes (`tools/infer/utility.py:55`).
3.  **Graph IR Optimization**: Operator fusion and graph optimizations via `--ir_optim=True` (`tools/infer/utility.py:52`).
4.  **Dynamic Shape Handling**: TensorRT dynamic shapes configured in `utility.create_predictor` (`tools/infer/utility.py:153`) to handle variable text line resolutions.

Sources: `tools/infer/utility.py:52-55`, `tools/infer/utility.py:133`, `tools/infer/utility.py:153`

---

# Page: Mobile and Edge Deployment

# Mobile and Edge Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/PaddleOCR_DBNet/README.MD](benchmark/PaddleOCR_DBNet/README.MD)
- [benchmark/PaddleOCR_DBNet/single_gpu_train.sh](benchmark/PaddleOCR_DBNet/single_gpu_train.sh)
- [benchmark/PaddleOCR_DBNet/utils/__init__.py](benchmark/PaddleOCR_DBNet/utils/__init__.py)
- [benchmark/PaddleOCR_DBNet/utils/cal_recall/__init__.py](benchmark/PaddleOCR_DBNet/utils/cal_recall/__init__.py)
- [benchmark/PaddleOCR_DBNet/utils/cal_recall/script.py](benchmark/PaddleOCR_DBNet/utils/cal_recall/script.py)
- [deploy/android_demo/README.md](deploy/android_demo/README.md)
- [deploy/android_demo/app/src/main/cpp/ppredictor.cpp](deploy/android_demo/app/src/main/cpp/ppredictor.cpp)
- [deploy/android_demo/app/src/main/cpp/ppredictor.h](deploy/android_demo/app/src/main/cpp/ppredictor.h)
- [deploy/android_demo/app/src/main/java/com/baidu/paddle/lite/demo/ocr/Predictor.java](deploy/android_demo/app/src/main/java/com/baidu/paddle/lite/demo/ocr/Predictor.java)
- [deploy/android_demo/app/src/main/java/com/baidu/paddle/lite/demo/ocr/SettingsActivity.java](deploy/android_demo/app/src/main/java/com/baidu/paddle/lite/demo/ocr/SettingsActivity.java)
- [deploy/android_demo/app/src/main/res/menu/menu_action_options.xml](deploy/android_demo/app/src/main/res/menu/menu_action_options.xml)
- [deploy/android_demo/app/src/main/res/values/arrays.xml](deploy/android_demo/app/src/main/res/values/arrays.xml)
- [deploy/android_demo/app/src/main/res/values/strings.xml](deploy/android_demo/app/src/main/res/values/strings.xml)
- [deploy/android_demo/app/src/main/res/xml/settings.xml](deploy/android_demo/app/src/main/res/xml/settings.xml)
- [deploy/avh/README.md](deploy/avh/README.md)
- [deploy/avh/README_ch.md](deploy/avh/README_ch.md)
- [deploy/avh/configure_avh.sh](deploy/avh/configure_avh.sh)
- [deploy/avh/run_demo.sh](deploy/avh/run_demo.sh)
- [deploy/lite/Makefile](deploy/lite/Makefile)
- [deploy/lite/config.txt](deploy/lite/config.txt)
- [deploy/lite/crnn_process.cc](deploy/lite/crnn_process.cc)
- [deploy/lite/crnn_process.h](deploy/lite/crnn_process.h)
- [deploy/lite/db_post_process.cc](deploy/lite/db_post_process.cc)
- [deploy/lite/db_post_process.h](deploy/lite/db_post_process.h)
- [deploy/lite/ocr_db_crnn.cc](deploy/lite/ocr_db_crnn.cc)
- [deploy/lite/prepare.sh](deploy/lite/prepare.sh)
- [deploy/lite/readme.md](deploy/lite/readme.md)
- [deploy/lite/readme_ch.md](deploy/lite/readme_ch.md)
- [deploy/paddle2onnx/readme.md](deploy/paddle2onnx/readme.md)
- [docs/datasets/ocr_datasets.md](docs/datasets/ocr_datasets.md)
- [test_tipc/test_lite_arm_cpp.sh](test_tipc/test_lite_arm_cpp.sh)

</details>



This page documents the deployment of PaddleOCR models to mobile and edge devices using Paddle-Lite, a lightweight inference engine optimized for ARM CPUs and mobile GPUs, as well as ONNX Runtime via Paddle2ONNX and embedded bare-metal deployment via Arm Virtual Hardware (AVH). It covers model optimization, C++ inference implementation, Android and iOS deployment, ONNX Runtime integration, the AVH embedded demo, and mobile inference pipelines with ARM NEON optimizations.

---

## Overview

PaddleOCR mobile and edge deployment utilizes lightweight inference engines such as **Paddle-Lite**, **ONNX Runtime**, and **Apache TVM**. The core workflow involves converting standard PaddlePaddle training/inference models into optimized execution formats (such as `.nb` Naive Buffer files for PaddleLite or ONNX graphs) and executing them across mobile and IoT platforms [deploy/lite/readme.md:13-16](), [deploy/paddle2onnx/readme.md:1-4]().

Key capabilities include:
- **Multi-Platform Support**: Android (ARMv7/ARMv8) and iOS (ARMv7/ARMv8) [deploy/lite/readme.md:39-42]().
- **Hardware Acceleration**: Optimized kernels for ARM CPUs (NEON), mobile GPUs (OpenCL), and specialized NPUs [deploy/lite/readme.md:15](), [deploy/lite/readme_ch.md:126]().
- **Quantization Support**: Execution of INT8 quantized "slim" models (e.g., `PP-OCRv3_slim`) for reduced memory footprint and increased inference speed [deploy/lite/readme.md:103-105]().
- **Modular Pipeline**: Support for 6 running modes including standalone detection, standalone recognition, or the full OCR system (Detection + Direction Classification + Recognition) [deploy/android_demo/README.md:18-27]().
- **Embedded & Bare-Metal Support**: Running text recognition on bare-metal ARM Cortex-M55 CPUs using Arm Virtual Hardware (AVH) and TVM/CMSIS-NN [deploy/avh/README.md:20-23]().

Sources: [deploy/lite/readme.md:1-16](), [deploy/android_demo/README.md:12-27](), [deploy/lite/readme_ch.md:126](), [deploy/avh/README.md:20-23](), [deploy/paddle2onnx/readme.md:1-4]()

---

## Mobile Deployment Architecture

The following diagram illustrates the relationship between the Java/Android application layer (`MainActivity.java`, `Predictor.java`), the JNI bridge (`OCRPredictorNative.java`), and the underlying C++ inference core (`ocr_db_crnn.cc`, `db_post_process.cc`, `crnn_process.cc`).

### System Entity Map: Android to C++ Core
```mermaid
graph TD
    subgraph "Java_Application_Layer_(Android)"
        MainAct["MainActivity.java"]
        NativeBridge["OCRPredictorNative.java"]
        PredJava["Predictor.java"]
    end

    subgraph "JNI_/_Native_Layer"
        JNI["native.cpp"]
        PPred["ocr_ppredictor.cpp"]
    end

    subgraph "C++_Inference_Core"
        DB["db_post_process.cc"]
        CRNN["crnn_process.cc"]
        CLS["cls_process.h"]
        MainCore["ocr_db_crnn.cc"]
    end

    MainAct -- "init/run" --> PredJava
    PredJava -- "Native_Calls" --> NativeBridge
    NativeBridge -- "JNI_Calls" --> JNI
    JNI -- "Instantiates" --> PPred
    PPred -- "Wraps" --> DB
    PPred -- "Wraps" --> CRNN
    
    MainCore -- "Shared_Logic" --> DB
    MainCore -- "Shared_Logic" --> CRNN
    MainCore -- "Shared_Logic" --> CLS
```
Sources: [deploy/android_demo/app/src/main/java/com/baidu/paddle/lite/demo/ocr/Predictor.java:30](), [deploy/lite/ocr_db_crnn.cc:19-23]()

---

## Model Optimization (.nb format)

Before deployment, PaddlePaddle inference models must be converted using the `paddle_lite_opt` tool. This tool performs graph optimizations, operator fusion, and kernel selection specifically for target mobile hardware [deploy/lite/readme_ch.md:91-92]().

### Conversion Process
The optimization tool produces a `.nb` file which is a serialized "Naive Buffer" format optimized for fast mobile loading [deploy/lite/readme.md:94-96]().

| Model Component | Original Format | Optimized Format | Tool Command (Example) |
| :--- | :--- | :--- | :--- |
| **Detection** | `inference.pdmodel` | `det_db.nb` | `paddle_lite_opt --model_file=... --param_file=... --optimize_out=... --valid_targets=arm` [deploy/lite/readme_ch.md:141]() |
| **Recognition** | `inference.pdmodel` | `rec_crnn.nb` | `paddle_lite_opt --model_file=... --param_file=... --optimize_out=... --valid_targets=arm` [deploy/lite/readme_ch.md:143]() |
| **Classifier** | `inference.pdmodel` | `cls.nb` | `paddle_lite_opt --model_file=... --param_file=... --optimize_out=... --valid_targets=arm` [deploy/lite/readme_ch.md:145]() |

Sources: [deploy/lite/readme.md:92-106](), [deploy/lite/readme_ch.md:89-147]()

---

## ARM Optimization: NEON Acceleration

PaddleOCR implements manual SIMD optimizations using ARM NEON intrinsics in `ocr_db_crnn.cc` to accelerate image preprocessing, which is often a performance bottleneck on mobile CPUs.

### NeonMeanScale Implementation
The function `NeonMeanScale` [deploy/lite/ocr_db_crnn.cc:28-69]() performs normalization and layout transformation (NHWC to NCHW) in a single pass using NEON registers.

```mermaid
graph LR
    subgraph "Input:_NHWC_(Interleaved)"
        P1["Pixel_1_[R,G,B]"]
        P2["Pixel_2_[R,G,B]"]
    end

    subgraph "NEON_Vector_Engine"
        VLD["vld3q_f32_(Load_3_channels)"]
        VSUB["vsubq_f32_(Subtract_Mean)"]
        VMUL["vmulq_f32_(Multiply_Scale)"]
    end

    subgraph "Output:_NCHW_(Planar)"
        R_Plane["Red_Channel_Buffer"]
        G_Plane["Green_Channel_Buffer"]
        B_Plane["Blue_Channel_Buffer"]
    end

    P1 & P2 --> VLD
    VLD --> VSUB --> VMUL
    VMUL --> R_Plane & G_Plane & B_Plane
```

**Key Code Entities**:
- `vld3q_f32`: Loads 3 vectors of float32, de-interleaving RGB channels into separate registers [deploy/lite/ocr_db_crnn.cc:48]().
- `vsubq_f32`: Subtracts the mean vector from channel data [deploy/lite/ocr_db_crnn.cc:49-51]().
- `vmulq_f32`: Multiplies by scale factor [deploy/lite/ocr_db_crnn.cc:52-54]().
- `vst1q_f32`: Stores the result into planar (NCHW) memory layout [deploy/lite/ocr_db_crnn.cc:55-57]().

Sources: [deploy/lite/ocr_db_crnn.cc:28-69]()

---

## Mobile Inference Pipeline

The inference pipeline is modular, allowing users to toggle components (Detection, Classification, Recognition) based on use cases [deploy/android_demo/README.md:20-27]().

### Pipeline Data Flow
```mermaid
sequenceDiagram
    participant App as "MainActivity.java"
    participant Pred as "Predictor.java"
    participant Det as "Detection_(DB)"
    participant Cls as "Classifier"
    participant Rec as "Recognition_(CRNN)"

    App->>Pred: runModel(run_det, run_cls, run_rec)
    
    rect rgb(240, 240, 240)
    Note over Pred, Det: Step 1: Text Detection
    Pred->>Det: DetResizeImg()
    Det-->>Pred: Probability Map
    end

    loop for each detected box
        rect rgb(240, 240, 240)
        Note over Pred, Cls: Step 2: Orientation Correction
        Pred->>Cls: GetRotateCropImage()
        Pred->>Cls: RunClsModel()
        Cls-->>Pred: Corrected Crop
        end

        rect rgb(240, 240, 240)
        Note over Pred, Rec: Step 3: Text Recognition
        Pred->>Rec: CrnnResizeImg()
        Rec-->>Pred: Character Indices
        end
    end
    
    Pred-->>App: Result Display (drawResults)
```
Sources: [deploy/android_demo/app/src/main/java/com/baidu/paddle/lite/demo/ocr/Predictor.java:139-160](), [deploy/lite/ocr_db_crnn.cc:111-200](), [deploy/lite/crnn_process.cc:61-118]()

### Key Classes and Functions

| Class/Function | File | Description |
| :--- | :--- | :--- |
| `Predictor` | [deploy/android_demo/app/src/main/java/com/baidu/paddle/lite/demo/ocr/Predictor.java:21]() | Orchestrates model loading, execution, and post-processing on Android. |
| `DetResizeImg` | [deploy/lite/ocr_db_crnn.cc:72-109]() | Resizes images to multiples of 32 for the DB detection network. |
| `GetRotateCropImage` | [deploy/lite/crnn_process.cc:61-118]() | Uses perspective transformation to extract and rectify text regions. |
| `CrnnResizeImg` | [deploy/lite/crnn_process.cc:22-44]() | Resizes text crops to a fixed height while maintaining aspect ratio. |
| `Unclip` | [deploy/lite/db_post_process.cc:37-67]() | Expands detected text boxes using the Clipper library. |

Sources: [deploy/lite/ocr_db_crnn.cc:72-109](), [deploy/lite/crnn_process.cc:22-118](), [deploy/lite/db_post_process.cc:37-67](), [deploy/android_demo/app/src/main/java/com/baidu/paddle/lite/demo/ocr/Predictor.java:21]()

---

## ONNX Runtime and Paddle2ONNX Integration

For edge deployment environments where ONNX Runtime is preferred over Paddle-Lite, PaddleOCR supports exporting models to ONNX using **Paddle2ONNX** [deploy/paddle2onnx/readme.md:1-4]().

### Conversion and Inference Flow
1. **Installation**: Install `paddle2onnx` and `onnxruntime` [deploy/paddle2onnx/readme.md:24-31]().
2. **Model Conversion**: Convert Paddle inference models (detection, recognition, classification) to ONNX format with dynamic shapes enabled [deploy/paddle2onnx/readme.md:57-80]().
   ```bash
   paddle2onnx --model_dir ./inference/en_PP-OCRv3_det_infer \
   --model_filename inference.pdmodel \
   --params_filename inference.pdiparams \
   --save_file ./inference/det_onnx/model.onnx \
   --opset_version 11 \
   --enable_onnx_checker True
   ```
3. **Inference Execution**: Run inference using `tools/infer/predict_system.py` with `--use_onnx=True` [deploy/paddle2onnx/readme.md:100-106]().

Sources: [deploy/paddle2onnx/readme.md:1-106]()

---

## Android and iOS Deployment Details

### Android Build Configuration
The Android project (`deploy/android_demo`) uses CMake and NDK to link Paddle-Lite and OpenCV.
- **NDK Configuration**: Uses the `c++_shared` STL and enables ARM NEON [deploy/android_demo/app/build.gradle:17]().
- **Dependency Management**: Automatically downloads `paddle_lite_libs_v2_10` and OpenCV Android SDK [deploy/android_demo/app/build.gradle:44-52]().
- **Runtime Settings**: Configurable via `SettingsActivity` and `config.txt` for CPU thread counts, power modes (`LITE_POWER_HIGH`), detection long size (`detLongSize`), and score thresholds [deploy/android_demo/app/src/main/java/com/baidu/paddle/lite/demo/ocr/Predictor.java:26-35](), [deploy/lite/config.txt:1-8]().

### iOS Deployment
Paddle-Lite supports iOS deployment via pre-compiled or source-built libraries targeting `ios.armv7` and `ios.armv8` [deploy/lite/readme.md:39-42](). 
- **Prediction Library**: Download or build `inference_lite_lib.ios.armv8.with_cv.with_extra.with_log.tiny_publish.tar.gz` [deploy/lite/readme.md:42]().
- **Integration**: The library includes C++ headers (`paddle_api.h`, `paddle_place.h`) that integrate into iOS Xcode projects via Objective-C++ wrappers, matching the runtime workflow of the Android C++ backend.

Sources: [deploy/lite/readme.md:34-42](), [deploy/android_demo/README.md:94-115](), [deploy/lite/config.txt:1-8]()

---

## AVH Embedded Demo (ARM Cortex-M55)

PaddleOCR provides an embedded deployment demonstration for running text recognition on bare-metal ARM Cortex-M55 CPUs using Arm Virtual Hardware (AVH) and Apache TVM [deploy/avh/README.md:20-23]().

### System Entity Map: Embedded AVH Pipeline
```mermaid
graph TD
    subgraph "Model_Preparation"
        PPOCR["PP-OCRv3_English_Recognition"]
        Prune["Remove_Unsupported_RNN_Operators"]
        Model27["2.7M_Embedded_Model"]
    end

    subgraph "Compilation_Toolchain"
        TVMC["TVMC_Compiler"]
        CMSIS["CMSIS-NN_Backend"]
    end

    subgraph "Execution_Environment"
        InputC["inputs.c_(Byte_Array)"]
        OutputC["outputs.c_(Tensor_Buffer)"]
        FVP["Corstone-300_FVP_/_AWS_AVH"]
    end

    PPOCR --> Prune --> Model27
    Model27 --> TVMC
    TVMC -- "Uses" --> CMSIS
    TVMC --> InputC & OutputC
    InputC & OutputC --> FVP
```
Sources: [deploy/avh/README.md:90-98](), [deploy/avh/README.md:113-116]()

- **Model Adaptation**: Because standard Cortex-M55 CPUs do not natively support complex RNN operators, the PP-OCRv3 English recognition model is modified/pruned to remove unsupported RNN operators, resulting in a lightweight 2.7M embedded model [deploy/avh/README.md:113-116]().
- **Compilation Toolchain**: Uses `tvmc` to compile the model for Cortex-M55 and CMSIS-NN backends [deploy/avh/README.md:90-94]().
- **Execution Workflow**: The `run_demo.sh` script converts an input image into a C byte array (`inputs.c`), compiles the model, builds the target application, and executes it on an Arm Corstone-300 Fixed Virtual Platform (FVP) or AWS AVH AMI instance [deploy/avh/README.md:70-100]().

Sources: [deploy/avh/README.md:20-116]()

---

# Page: Development Tools and Testing

# Development Tools and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_tipc/configs/en_table_structure/model_linux_gpu_normal_normal_paddle2onnx_python_linux_cpu.txt](test_tipc/configs/en_table_structure/model_linux_gpu_normal_normal_paddle2onnx_python_linux_cpu.txt)
- [test_tipc/configs/slanet/model_linux_gpu_normal_normal_paddle2onnx_python_linux_cpu.txt](test_tipc/configs/slanet/model_linux_gpu_normal_normal_paddle2onnx_python_linux_cpu.txt)
- [test_tipc/docs/mac_test_train_inference_python.md](test_tipc/docs/mac_test_train_inference_python.md)
- [test_tipc/docs/test_inference_cpp.md](test_tipc/docs/test_inference_cpp.md)
- [test_tipc/docs/test_paddle2onnx.md](test_tipc/docs/test_paddle2onnx.md)
- [test_tipc/docs/test_ptq_inference_python.md](test_tipc/docs/test_ptq_inference_python.md)
- [test_tipc/docs/test_serving.md](test_tipc/docs/test_serving.md)
- [test_tipc/docs/test_train_fleet_inference_python.md](test_tipc/docs/test_train_fleet_inference_python.md)
- [test_tipc/docs/test_train_inference_python.md](test_tipc/docs/test_train_inference_python.md)
- [test_tipc/docs/win_test_train_inference_python.md](test_tipc/docs/win_test_train_inference_python.md)
- [test_tipc/readme.md](test_tipc/readme.md)
- [test_tipc/test_paddle2onnx.sh](test_tipc/test_paddle2onnx.sh)

</details>



This page provides a high-level overview of the testing frameworks, benchmarking tools, annotation applications, and utility tools used for quality assurance and development in PaddleOCR. These tools ensure model performance, data quality, and system stability across diverse hardware environments.

For detailed information on specific tools:
- **TIPC testing framework**: See [TIPC Testing and Benchmarking Framework](#7.1)
- **PDF to Word conversion**: See [PDF2Word Document Conversion](#7.2)
- **Profiling and performance**: See [Profiling and Performance Analysis](#7.3)
- **PPOCRLabel annotation**: See [PPOCRLabel Annotation Tool](#7.4)
- **Unit and Integration tests**: See [Unit and Integration Testing](#7.5)

---

## Overview of Development Infrastructure

PaddleOCR employs a multi-layered testing and development strategy, bridging raw model training with production-grade deployment validation through automated scripts and verification pipelines.

### Tooling Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph "Data Preparation Module"
        "EnvPrepare"["test_tipc/prepare.sh"]
        "ConfigParser"["test_tipc/common_func.sh"]
    end

    subgraph "Execution Pipelines"
        "PythonTrainInfer"["test_tipc/test_train_inference_python.sh"]
        "CppInfer"["test_tipc/test_inference_cpp.sh"]
        "ServingInfer"["test_tipc/test_serving.sh"]
        "OnnxConvert"["test_tipc/test_paddle2onnx.sh"]
    end

    subgraph "Verification Module"
        "ResultComparer"["test_tipc/compare_results.py"]
    end

    "EnvPrepare" --> "PythonTrainInfer"
    "ConfigParser" --> "PythonTrainInfer"
    "PythonTrainInfer" --> "ResultComparer"
    "CppInfer" --> "ResultComparer"
    "OnnxConvert" --> "CppInfer"
```

**Sources**: [test_tipc/prepare.sh:1-12](), [test_tipc/readme.md:67-95](), [test_tipc/test_paddle2onnx.sh:1-10]()

---

## TIPC Testing and Benchmarking Framework

The Training/Inference Pipeline Criterion (TIPC) framework is the primary tool for end-to-end validation across multiple backends and hardware configurations [test_tipc/readme.md:4-7](). It automates the setup of datasets and pretrained weights via `test_tipc/prepare.sh` [test_tipc/readme.md:88-88](), and executes training and inference workflows via `test_tipc/test_train_inference_python.sh` [test_tipc/readme.md:89-89]().

Modes such as `lite_train_lite_infer`, `lite_train_whole_infer`, `whole_infer`, and `whole_train_whole_infer` allow developers to selectively validate pipeline correctness and numerical accuracy against reference results using `test_tipc/compare_results.py` [test_tipc/readme.md:93-93](), [test_tipc/docs/test_train_inference_python.md:60-87]().

For details, see [TIPC Testing and Benchmarking Framework](#7.1).

**Sources**: [test_tipc/readme.md:4-95](), [test_tipc/docs/test_train_inference_python.md:60-87]()

---

## PPOCRLabel Annotation Tool

PPOCRLabel is a semi-automatic graphical annotation utility tailored for OCR workflows. It leverages built-in PaddleOCR detection and recognition modules to pre-label images, reducing manual bounding box creation overhead and exporting standard annotations for retraining.

For details, see [PPOCRLabel Annotation Tool](#7.4).

**Sources**: [test_tipc/readme.md:1-10]()

---

## Unit and Integration Testing

The codebase maintains integration testing scripts under the `test_tipc/` directory to validate Python inference, C++ inference (`test_tipc/test_inference_cpp.sh`) [test_tipc/readme.md:90-90](), and service deployments (`test_tipc/test_serving.sh`) [test_tipc/readme.md:91-91](). Platform-specific validation is supported for Linux, macOS, and Windows environments [test_tipc/docs/mac_test_train_inference_python.md:1-5](), [test_tipc/docs/win_test_train_inference_python.md:1-4]().

For details, see [Unit and Integration Testing](#7.5).

**Sources**: [test_tipc/readme.md:88-95](), [test_tipc/docs/mac_test_train_inference_python.md:1-5](), [test_tipc/docs/win_test_train_inference_python.md:1-4]()

---

## Profiling and Performance Analysis

Performance tracking is integrated into benchmark runs to collect operational metrics such as Images Per Second (IPS), CPU/GPU memory footprint (`cpu_rss`, `gpu_rss`), and granular latency breakdowns (`preprocess_time`, `inference_time`, `postprocess_time`) [test_tipc/docs/test_train_fleet_inference_python.md:74-101]().

For details, see [Profiling and Performance Analysis](#7.3).

**Sources**: [test_tipc/docs/test_train_fleet_inference_python.md:74-101]()

---

## PDF2Word Document Conversion

PDF2Word is a specialized application built on top of PP-Structure pipelines that converts multi-page PDF documents into editable Word files while preserving layouts, tables, and formatting.

For details, see [PDF2Word Document Conversion](#7.2).

**Sources**: [test_tipc/readme.md:1-10]()

---

## Code Entity Mapping

### Development Tool Entity Map

```mermaid
classDiagram
    class TIPCFramework {
        +string prepare_sh : "test_tipc/prepare.sh"
        +string test_train_inference_python_sh : "test_tipc/test_train_inference_python.sh"
        +string test_inference_cpp_sh : "test_tipc/test_inference_cpp.sh"
        +string compare_results_py : "test_tipc/compare_results.py"
    }
    class TestingModes {
        +string lite_train_lite_infer
        +string lite_train_whole_infer
        +string whole_infer
        +string whole_train_whole_infer
    }
    class PerformanceMetrics {
        +float cpu_rss
        +float gpu_rss
        +float inference_time
    }
    TIPCFramework --> TestingModes : "executes"
    TIPCFramework --> PerformanceMetrics : "logs via AutoLogger"
```

**Sources**: [test_tipc/readme.md:67-95](), [test_tipc/docs/test_train_inference_python.md:60-87]()

---

# Page: TIPC Testing and Benchmarking Framework

# TIPC Testing and Benchmarking Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppocr/utils/profiler.py](ppocr/utils/profiler.py)
- [test_tipc/benchmark_train.sh](test_tipc/benchmark_train.sh)
- [test_tipc/common_func.sh](test_tipc/common_func.sh)
- [test_tipc/configs/ch_ppocr_mobile_v2_0_rec/train_pact_infer_python.txt](test_tipc/configs/ch_ppocr_mobile_v2_0_rec/train_pact_infer_python.txt)
- [test_tipc/configs/ch_ppocr_mobile_v2_0_rec/train_ptq_infer_python.txt](test_tipc/configs/ch_ppocr_mobile_v2_0_rec/train_ptq_infer_python.txt)
- [test_tipc/configs/det_r50_dcn_fce_ctw_v2_0/det_r50_vd_dcn_fce_ctw.yml](test_tipc/configs/det_r50_dcn_fce_ctw_v2_0/det_r50_vd_dcn_fce_ctw.yml)
- [test_tipc/configs/en_table_structure/model_linux_gpu_normal_normal_paddle2onnx_python_linux_cpu.txt](test_tipc/configs/en_table_structure/model_linux_gpu_normal_normal_paddle2onnx_python_linux_cpu.txt)
- [test_tipc/configs/layoutxlm_ser/ser_layoutxlm_xfund_zh.yml](test_tipc/configs/layoutxlm_ser/ser_layoutxlm_xfund_zh.yml)
- [test_tipc/configs/layoutxlm_ser/train_infer_python.txt](test_tipc/configs/layoutxlm_ser/train_infer_python.txt)
- [test_tipc/configs/slanet/model_linux_gpu_normal_normal_paddle2onnx_python_linux_cpu.txt](test_tipc/configs/slanet/model_linux_gpu_normal_normal_paddle2onnx_python_linux_cpu.txt)
- [test_tipc/docs/benchmark_train.md](test_tipc/docs/benchmark_train.md)
- [test_tipc/docs/mac_test_train_inference_python.md](test_tipc/docs/mac_test_train_inference_python.md)
- [test_tipc/docs/test_inference_cpp.md](test_tipc/docs/test_inference_cpp.md)
- [test_tipc/docs/test_paddle2onnx.md](test_tipc/docs/test_paddle2onnx.md)
- [test_tipc/docs/test_ptq_inference_python.md](test_tipc/docs/test_ptq_inference_python.md)
- [test_tipc/docs/test_serving.md](test_tipc/docs/test_serving.md)
- [test_tipc/docs/test_train_fleet_inference_python.md](test_tipc/docs/test_train_fleet_inference_python.md)
- [test_tipc/docs/test_train_inference_python.md](test_tipc/docs/test_train_inference_python.md)
- [test_tipc/docs/win_test_train_inference_python.md](test_tipc/docs/win_test_train_inference_python.md)
- [test_tipc/prepare.sh](test_tipc/prepare.sh)
- [test_tipc/readme.md](test_tipc/readme.md)
- [test_tipc/test_paddle2onnx.sh](test_tipc/test_paddle2onnx.sh)
- [test_tipc/test_ptq_inference_python.sh](test_tipc/test_ptq_inference_python.sh)
- [test_tipc/test_serving_infer_cpp.sh](test_tipc/test_serving_infer_cpp.sh)
- [test_tipc/test_serving_infer_python.sh](test_tipc/test_serving_infer_python.sh)
- [test_tipc/test_train_inference_python.sh](test_tipc/test_train_inference_python.sh)
- [test_tipc/test_train_inference_python_npu.sh](test_tipc/test_train_inference_python_npu.sh)
- [test_tipc/test_train_inference_python_xpu.sh](test_tipc/test_train_inference_python_xpu.sh)

</details>



TIPC (Training-Inference Pipeline Consistency) is the automated testing and benchmarking framework used in PaddleOCR to validate that models train correctly, export cleanly, and run inference reproducibly across diverse hardware configurations. This page covers the TIPC shell scripts, configuration file parsing, supported test modes, benchmarking workflows, and log analysis.

For information about the Python inference system exercised by TIPC tests, see [Python Inference System](). For C++ inference testing, see [C++ Inference and Build System](). For service deployment testing, see [Service Deployment]().

---

## Framework Overview

TIPC tests are driven by coordinating shell scripts and per-model plain-text configuration files located under `test_tipc/configs/`. The execution flow relies on common parsing and validation utilities defined in `test_tipc/common_func.sh`.

```mermaid
flowchart TD
    Config[""train_infer_python.txt (ConfigFile)""] --> Prep[""prepare.sh (DataPrep)""]
    Config --> TrainInfer[""test_train_inference_python.sh (TrainInferOrchestrator)""]
    Config --> Bench[""benchmark_train.sh (BenchmarkOrchestrator)""]
    Config --> Serve[""test_serving_infer_python.sh (ServiceTest)""]
    Common[""test_tipc/common_func.sh (func_parser_value, status_check)""] --> Prep
    Common --> TrainInfer
    Prep --> TrainInfer
    Bench --> TrainInfer
    TrainInfer --> Output[""test_tipc/output/ (ResultLogs)""]
    Bench --> BenchLogs[""benchmark_log/ (SpeedIndexLogs)""]
```

Sources: [test_tipc/prepare.sh:1-10](), [test_tipc/test_train_inference_python.sh:1-10](), [test_tipc/benchmark_train.sh:1-10](), [test_tipc/readme.md:88-91]()

---

## Test Modes

Every invocation of `prepare.sh`, `test_train_inference_python.sh`, or `benchmark_train.sh` expects a `MODE` parameter. The mode governs dataset selection, training epochs, and execution paths.

| Mode | Training Data Scale | Inference Data Scale | Primary Use Case |
|---|---|---|---|
| `lite_train_lite_infer` | Small subset | Small subset | CI smoke testing and fast pipeline verification [test_tipc/docs/test_train_inference_python.md:62-66]() |
| `lite_train_whole_infer` | Small subset | Full dataset | Validating exported model inference quality [test_tipc/docs/test_train_inference_python.md:68-72]() |
| `whole_train_whole_infer` | Full dataset | Full dataset | Continuous evaluation (CE) and full accuracy validation [test_tipc/docs/test_train_inference_python.md:83-87]() |
| `whole_infer` | None (Pretrained) | Full dataset | Inference-only evaluation and dynamic-to-static conversion check [test_tipc/test_train_inference_python.sh:74-81]() |
| `klquant_whole_infer` | None | Full dataset | KL quantization offline inference testing [test_tipc/prepare.sh:7-10]() |
| `cpp_infer` | None | Full dataset | C++ inference engine validation [test_tipc/prepare.sh:8-10]() |
| `serving_infer` | None | Full dataset | Paddle Serving deployment validation [test_tipc/prepare.sh:8-10]() |
| `benchmark_train` | Benchmark dataset | N/A | Throughput benchmarking and profiling [test_tipc/benchmark_train.sh:72-74]() |

Sources: [test_tipc/prepare.sh:4-10](), [test_tipc/test_train_inference_python.sh:4-6](), [test_tipc/benchmark_train.sh:72-74](), [test_tipc/docs/test_train_inference_python.md:60-87]()

---

## Config File Format and Parsing

Model-specific configuration files (e.g., `test_tipc/configs/ch_ppocr_mobile_v2_0_det/train_infer_python.txt`) are structured as flat text files where lines correspond to specific configuration parameters. The shell scripts parse these lines using helper functions such as `func_parser_value` and `func_parser_key`.

### Configuration Line Mapping

`test_train_inference_python.sh` extracts parameters using fixed line indices:

| Line Index | Parameter Key | Description |
|---|---|---|
| 1 | `model_name` | Target model identifier [test_tipc/configs/layoutxlm_ser/train_infer_python.txt:2]() |
| 2 | `python` | Python executable name [test_tipc/configs/layoutxlm_ser/train_infer_python.txt:3]() |
| 3 | `gpu_list` | Available GPU IDs for training/inference [test_tipc/test_train_inference_python.sh:17]() |
| 4 | `train_use_gpu_key` / `value` | Flag indicating GPU utilization during training [test_tipc/test_train_inference_python.sh:18-19]() |
| 5 | `autocast_list` | Mixed precision / AMP configuration [test_tipc/test_train_inference_python.sh:20-21]() |
| 6 | `epoch_num` | Epoch configuration mapped per `MODE` [test_tipc/test_train_inference_python.sh:22-23]() |
| 14 | `trainer_list` | Supported trainer types (`norm_train`, `pact_trainer`, etc.) [test_tipc/test_train_inference_python.sh:34]() |
| 23 | `eval_py` | Evaluation script path and arguments [test_tipc/test_train_inference_python.sh:48]() |
| 27 | `save_infer_key` | Directory key for saving inference models [test_tipc/test_train_inference_python.sh:52]() |

Sources: [test_tipc/test_train_inference_python.sh:15-90](), [test_tipc/configs/layoutxlm_ser/train_infer_python.txt:1-52]()

---

## Core Script Workflows

### Environment and Data Preparation: `prepare.sh`

`test_tipc/prepare.sh` handles dependency installation and dataset acquisition based on the requested `MODE`.

1. Parses the model name and trainer list from the config file [test_tipc/prepare.sh:12-21]().
2. Installs Python dependencies from `requirements.txt` when running benchmark modes [test_tipc/prepare.sh:23-27]().
3. Downloads model-specific pretrained weights (e.g., MobileNetV3 or ResNet backbones) into `./pretrain_models/` [test_tipc/prepare.sh:28-29]().
4. Downloads and unpacks benchmark datasets (such as `icdar2015_benckmark.tar` or `ic15_data_benckmark.tar`) into `./train_data/`, creating necessary symbolic links and expanding label files [test_tipc/prepare.sh:30-41]().

Sources: [test_tipc/prepare.sh:1-140]()

### Training and Inference Execution: `test_train_inference_python.sh`

`test_tipc/test_train_inference_python.sh` orchestrates the complete lifecycle: training, evaluation, model export, and multi-backend inference.

```mermaid
flowchart TD
    Start[""Execution Start""] --> Parse[""func_parser_value (common_func.sh)""]
    Parse --> LoopGPU[""Iterate gpu_list""]
    LoopGPU --> LoopTrain[""Iterate trainer_list (norm_train, pact_train, etc.)""]
    LoopTrain --> RunTrain[""Execute Training Script (tools/train.py)""]
    RunTrain --> RunExport[""Execute Model Export (tools/export_model.py)""]
    RunExport --> RunInfer[""func_inference() (Python Inference Loop)""]
    RunInfer --> CheckStatus[""status_check() (common_func.sh)""]
```

The inference loop `func_inference` tests combinations of CPU settings (`use_mkldnn`, `cpu_threads`, `batch_size`, `precision`) and GPU settings (`use_trt`, `precision`, `batch_size`), logging each command's exit status via `status_check` [test_tipc/test_train_inference_python.sh:99-178]().

Sources: [test_tipc/test_train_inference_python.sh:1-179]()

### Performance Benchmarking: `benchmark_train.sh`

`test_tipc/benchmark_train.sh` wraps the training system to monitor performance metrics (such as images per second, `ips`) and loss convergence.

- Parses `train_benchmark_params` to extract batch sizes, precision items (`fp32`, `amp`), and epoch multipliers [test_tipc/benchmark_train.sh:105-112]().
- Modifies configuration files dynamically using `func_sed_params` [test_tipc/benchmark_train.sh:30-44]().
- Supports dynamic-to-static training evaluation when `dynamicTostatic` parameters are supplied, replacing `trainer:norm_train` with `trainer:to_static_train` [test_tipc/benchmark_train.sh:78-85]().

Sources: [test_tipc/benchmark_train.sh:1-215]()

---

## Supported Trainer Types and Compression

TIPC supports multiple training and compression workflows by switching the `trainer` keys parsed from the configuration file [test_tipc/test_train_inference_python.sh:34-42]().

```mermaid
flowchart LR
    TL[""trainer_list (config line 14)""] --> NT[""norm_trainer (Normal Training)""]
    TL --> PT[""pact_trainer (PACT Quantization via PaddleSlim)""]
    TL --> FT[""fpgm_trainer (FPGM Pruning via PaddleSlim)""]
    TL --> DT[""distill_trainer (Knowledge Distillation)""]
    TL --> ST[""to_static_trainer (Dynamic-to-Static Training)""]
```

Sources: [test_tipc/test_train_inference_python.sh:34-42](), [test_tipc/benchmark_train.sh:78-85]()

---

## Benchmark Log Analysis and Output Structure

When benchmark runs complete, logs and parsed metrics are exported into structured directories defined by `SAVE_LOG` [test_tipc/benchmark_train.sh:130-132]().

```
benchmark_log/
├── train_log/
│   └── PaddleOCR_{model_name}_{batch_size}_{precision}_{run_mode}_{device_num}_log
├── profiling_log/
│   └── PaddleOCR_{model_name}_{batch_size}_{precision}_{run_mode}_{device_num}_profiling
└── index/
    └── PaddleOCR_{model_name}_{batch_size}_{precision}_{run_mode}_{device_num}_speed
```

The log parser extracts convergence values and throughput indices (`ips`), producing structured JSON records [test_tipc/docs/benchmark_train.md:34-53]():

```json
{
  "model_name": "det_mv3_db_v2_0_bs8_fp32_SingleP_DP",
  "batch_size": 8,
  "fp_item": "fp32",
  "run_mode": "DP",
  "convergence_value": "5.413110",
  "convergence_key": "loss:",
  "ips": 19.333,
  "speed_unit": "samples/s",
  "device_num": "N1C1",
  "frame_version": "0.0.0"
}
```

Sources: [test_tipc/benchmark_train.sh:130-224](), [test_tipc/docs/benchmark_train.md:34-53]()

---

## Performance Reference

Representative single-card throughput values (measured on NVIDIA V100 16GB GPU) validated through the TIPC benchmarking framework include [test_tipc/docs/benchmark_train.md:54-57]():

| Model Name | Config Reference | Large Dataset (FP32 IPS) | Large Dataset (FP16/AMP IPS) |
|---|---|---|---|
| `ch_ppocr_mobile_v2.0_det` | [config](https://github.com/PaddlePaddle/PaddleOCR/blob/dygraph/test_tipc/configs/ch_ppocr_mobile_v2.0_det/train_infer_python.txt) [test_tipc/docs/benchmark_train.md:61]() | 53.836 [test_tipc/docs/benchmark_train.md:61]() | 45.574 [test_tipc/docs/benchmark_train.md:61]() |
| `ch_ppocr_mobile_v2.0_rec` | [config](https://github.com/PaddlePaddle/PaddleOCR/blob/dygraph/test_tipc/configs/ch_ppocr_mobile_v2.0_rec/train_infer_python.txt) [test_tipc/docs/benchmark_train.md:62]() | 2083.311 [test_tipc/docs/benchmark_train.md:62]() | 2153.261 [test_tipc/docs/benchmark_train.md:62]() |
| `ch_ppocr_server_v2.0_det` | [config](https://github.com/PaddlePaddle/PaddleOCR/blob/dygraph/test_tipc/configs/ch_ppocr_server_v2.0_det/train_infer_python.txt) [test_tipc/docs/benchmark_train.md:63]() | 20.716 [test_tipc/docs/benchmark_train.md:63]() | 20.592 [test_tipc/docs/benchmark_train.md:63]() |
| `ch_PP-OCRv2_det` | [config](https://github.com/PaddlePaddle/PaddleOCR/blob/dygraph/test_tipc/configs/ch_PP-OCRv2_det/train_infer_python.txt) [test_tipc/docs/benchmark_train.md:65]() | 13.870 [test_tipc/docs/benchmark_train.md:65]() | 17.847 [test_tipc/docs/benchmark_train.md:65]() |
| `ch_PP-OCRv3_det` | [config](https://github.com/PaddlePaddle/PaddleOCR/blob/dygraph/test_tipc/configs/ch_PP-OCRv3_det/train_infer_python.txt) [test_tipc/docs/benchmark_train.md:75]() | 8.622 [test_tipc/docs/benchmark_train.md:75]() | 14.203 [test_tipc/docs/benchmark_train.md:75]() |

Sources: [test_tipc/docs/benchmark_train.md:54-76]()

---

# Page: PDF2Word Document Conversion

# PDF2Word Document Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ppocr/utils/utility.py](ppocr/utils/utility.py)
- [ppstructure/pdf2word/README.md](ppstructure/pdf2word/README.md)
- [ppstructure/pdf2word/pdf2word.py](ppstructure/pdf2word/pdf2word.py)
- [ppstructure/table/table_metric/table_metric.py](ppstructure/table/table_metric/table_metric.py)
- [ppstructure/table/tablepyxl/__init__.py](ppstructure/table/tablepyxl/__init__.py)
- [ppstructure/table/tablepyxl/style.py](ppstructure/table/tablepyxl/style.py)
- [ppstructure/table/tablepyxl/tablepyxl.py](ppstructure/table/tablepyxl/tablepyxl.py)

</details>



## Purpose and Scope

PDF2Word is a specialized application within the PaddleOCR ecosystem designed to convert PDF documents and images into editable Microsoft Word (DOCX) format. It leverages the **PP-Structure** layout analysis and document recovery pipeline to reconstruct document elements—including text paragraphs, tables, and figures—while preserving original styling and logical reading order [ppstructure/pdf2word/README.md:1-4]().

The system supports two primary conversion paths:
1.  **Standard PDF Parsing**: Integrates direct PDF metadata and page element extraction when available [ppstructure/pdf2word/pdf2word.py:158-160]().
2.  **Image-based Document Recovery**: Employs a multi-stage pipeline involving layout detection, OCR, and table recognition (SLANet) to process scanned PDFs or images [ppstructure/pdf2word/pdf2word.py:167-199]().

Sources: [ppstructure/pdf2word/pdf2word.py:1-57](), [ppstructure/pdf2word/README.md:1-15]()

---

## System Architecture

The PDF2Word application is built on a multi-tier architecture that bridges a Qt-based GUI (using `qtpy`) with the high-performance `StructureSystem` backend.

### Component Relationship Diagram
The following diagram illustrates the interaction between the GUI controller, the background worker thread, and the core prediction systems.

**PDF2Word Component Interaction**
```mermaid
graph TD
    subgraph "GUI_Layer"
        App["QApplication"]
        Worker["Worker"]
    end

    subgraph "Logic_Controller"
        PredictorMap["predictors"]
        StructSys["StructureSystem"]
    end

    subgraph "Data_Processing"
        ImgRead["readImage"]
        DocRec["convert_info_docx"]
        ResSave["save_structure_res"]
    end

    App -->|"start()"| Worker
    Worker -->|"calls"| ImgRead
    Worker -->|"executes"| PredictorMap
    PredictorMap --> StructSys
    Worker -->|"post-process"| ResSave
    Worker -->|"DOCX recovery"| DocRec
```
Sources: [ppstructure/pdf2word/pdf2word.py:129-202](), [ppstructure/pdf2word/pdf2word.py:48-51](), [ppstructure/predict_system.py:44-96]()

### Code Entity Mapping
This diagram bridges natural language concepts of the document conversion lifecycle to concrete code entities in the repository.

**Entity Mapping**
```mermaid
graph LR
    subgraph "Input_Handling"
        A["pdf2word.py::readImage()"]
        B["fitz.open()"]
    end

    subgraph "Inference_Engine"
        C["pdf2word.py::Worker.ppocrPrecitor()"]
        D["predict_system.py::StructureSystem.__call__()"]
    end

    subgraph "Document_Reconstruction"
        E["recovery_to_doc.py::sorted_layout_boxes()"]
        F["recovery_to_doc.py::convert_info_docx()"]
    end

    A -->|"returns list[ndarray]"| C
    B -->|"PDF parsing"| A
    C -->|"runs"| D
    D -->|"returns layout res"| E
    E -->|"ordered elements"| F
```
Sources: [ppstructure/pdf2word/pdf2word.py:105-126](), [ppstructure/pdf2word/pdf2word.py:167-199](), [ppstructure/recovery/recovery_to_doc.py:32-84]()

---

## Implementation Details

### Multi-Language Support
The application maintains separate model configurations and dictionary paths for English (EN) and Chinese (CN) to optimize layout and recognition accuracy [ppstructure/pdf2word/pdf2word.py:58-86]().

| Language | Layout Model | OCR Detection | OCR Recognition | Table Recognition |
| :--- | :--- | :--- | :--- | :--- |
| **English** | `picodet_lcnet_x1_0_fgd_layout_infer` | `en_PP-OCRv3_det_infer` | `en_PP-OCRv3_rec_infer` | `en_ppstructure_mobile_v2.0_SLANet_infer` |
| **Chinese** | `picodet_lcnet_x1_0_fgd_layout_cdla_infer` | `cn_PP-OCRv3_det_infer` | `cn_PP-OCRv3_rec_infer` | `cn_ppstructure_mobile_v2.0_SLANet_infer` |

Sources: [ppstructure/pdf2word/pdf2word.py:58-86]()

### Core Processing Loop
The `Worker` class in `ppstructure/pdf2word/pdf2word.py` manages the asynchronous execution of the conversion pipeline [ppstructure/pdf2word/pdf2word.py:129-202]().
1.  **Image Loading**: `readImage` uses `fitz` (PyMuPDF) to convert PDF pages to OpenCV-compatible BGR images with adaptive scaling [ppstructure/pdf2word/pdf2word.py:105-126]().
2.  **Inference**: `ppocrPrecitor` invokes the `StructureSystem` to perform layout analysis and region-specific OCR [ppstructure/pdf2word/pdf2word.py:167-175]().
3.  **Layout Sorting**: Results are processed via `sorted_layout_boxes` which sorts regions top-to-bottom and left-to-right [ppstructure/pdf2word/pdf2word.py:185](); [ppstructure/recovery/recovery_to_doc.py:32-84]().
4.  **Reconstruction**: `convert_info_docx` serializes text, titles, and figures into Word document structures [ppstructure/pdf2word/pdf2word.py:192](); [ppstructure/recovery/recovery_to_doc.py:64-69]().

Sources: [ppstructure/pdf2word/pdf2word.py:129-202](), [ppstructure/recovery/recovery_to_doc.py:32-84]()

---

## Deployment and Packaging

### Windows Executable (QPT)
The application is packaged for Windows using **QPT (Quick Python Transfer)**, enabling standalone execution without a pre-installed Python environment [ppstructure/pdf2word/README.md:21]().

Two distribution variants are provided:
-   **Lite Version**: A small installer that downloads necessary dependencies and models during installation [ppstructure/pdf2word/README.md:9]().
-   **Full/Serve Version**: Bundles related libraries and model files for offline deployment [ppstructure/pdf2word/README.md:9,49]().

### Script Execution
For developers, the application can be launched directly via Python [ppstructure/pdf2word/README.md:28-31]():
```bash
cd ./ppstructure/pdf2word
python pdf2word.py
```
Sources: [ppstructure/pdf2word/README.md:21-31,47-49]()

---

## Technical Constraints and Requirements

-   **Operating System**: Optimized for Windows 10/11; standard `paddleocr` whl packages are recommended for Linux/macOS users [ppstructure/pdf2word/README.md:22,35]().
-   **Dependencies**: Requires `python-docx` for document generation, `beautifulsoup4` for table HTML parsing, and `fitz` (PyMuPDF) for PDF processing [ppstructure/pdf2word/pdf2word.py:27-41]().
-   **PDF Handling**: The `check_and_read` utility in `ppocr/utils/utility.py` provides PDF-to-image conversion logic, including adaptive scaling for high-resolution documents to prevent memory overflow [ppocr/utils/utility.py:131-151]().

Sources: [ppstructure/pdf2word/README.md:17-23](), [ppocr/utils/utility.py:131-151](), [ppstructure/pdf2word/pdf2word.py:27-41]()

---

# Page: Profiling and Performance Analysis

# Profiling and Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/PaddleOCR_DBNet/data_loader/modules/augment.py](benchmark/PaddleOCR_DBNet/data_loader/modules/augment.py)
- [benchmark/PaddleOCR_DBNet/models/backbone/resnet.py](benchmark/PaddleOCR_DBNet/models/backbone/resnet.py)
- [benchmark/PaddleOCR_DBNet/models/losses/basic_loss.py](benchmark/PaddleOCR_DBNet/models/losses/basic_loss.py)
- [benchmark/PaddleOCR_DBNet/post_processing/seg_detector_representer.py](benchmark/PaddleOCR_DBNet/post_processing/seg_detector_representer.py)
- [benchmark/PaddleOCR_DBNet/tools/infer.py](benchmark/PaddleOCR_DBNet/tools/infer.py)
- [benchmark/PaddleOCR_DBNet/tools/predict.py](benchmark/PaddleOCR_DBNet/tools/predict.py)
- [benchmark/PaddleOCR_DBNet/utils/ocr_metric/icdar2015/detection/deteval.py](benchmark/PaddleOCR_DBNet/utils/ocr_metric/icdar2015/detection/deteval.py)
- [benchmark/PaddleOCR_DBNet/utils/ocr_metric/icdar2015/detection/icdar2013.py](benchmark/PaddleOCR_DBNet/utils/ocr_metric/icdar2015/detection/icdar2013.py)
- [benchmark/PaddleOCR_DBNet/utils/ocr_metric/icdar2015/quad_metric.py](benchmark/PaddleOCR_DBNet/utils/ocr_metric/icdar2015/quad_metric.py)
- [benchmark/PaddleOCR_DBNet/utils/util.py](benchmark/PaddleOCR_DBNet/utils/util.py)
- [benchmark/analysis.py](benchmark/analysis.py)
- [benchmark/readme.md](benchmark/readme.md)
- [benchmark/run_benchmark_det.sh](benchmark/run_benchmark_det.sh)
- [benchmark/run_det.sh](benchmark/run_det.sh)
- [configs/det/det_res18_db_v2.0.yml](configs/det/det_res18_db_v2.0.yml)

</details>



## Purpose and Scope

This document details the performance analysis infrastructure in PaddleOCR, focusing on the integration of PaddlePaddle's Profiler, the TIPC (Test Infrastructure for Prediction and Calibration) benchmarking suite, the DBNet benchmark suite [benchmark/run_det.sh:1-36](), and the collection of standardized performance metrics. These tools enable developers to identify bottlenecks in OCR pipelines, validate throughput (IPS), and monitor model convergence across different hardware backends.

---

## Performance Metrics Collection

PaddleOCR utilizes specialized scripts and log analysis tools to evaluate model performance and throughput during training and inference.

### Throughput (IPS) Calculation
In benchmarking scenarios, throughput is measured as **IPS (Images Per Second)** or **samples/s**. The system calculates this by skipping initial "warm-up" steps to account for graph optimization and lazy loading overhead.
- **Keyword Filtering:** Log parsers like `benchmark/analysis.py` and the TIPC framework look for the `ips:` string to extract real-time performance data [benchmark/analysis.py:35](), [benchmark/run_benchmark_det.sh:17]().
- **Unit Specification:** Standard units include `samples/s` or `images/sec` [benchmark/run_benchmark_det.sh:15]().

### Performance Data Extraction Logic
The system records convergence values (e.g., `loss:`) and speed metrics into standardized formats. The `TimeAnalyzer` class in `benchmark/analysis.py` implements the core logic for distilling these records from raw log files [benchmark/analysis.py:92-108]().

```mermaid
graph TD
    Raw_Log["Raw_Log_File<br/>(benchmark/run_benchmark_det.sh)"] -- "Reads lines via f_object.readlines()" --> TimeAnalyzer["TimeAnalyzer<br/>(benchmark/analysis.py:92)"]
    TimeAnalyzer -- "Filters by keyword (ips:)" --> Extract_String["Extract string following keyword"]
    Extract_String -- "Applies range/separator" --> Float_Records["self.records.append(float(result))"]
    Float_Records -- "_get_fps()" --> Computed_IPS["Computed IPS / FPS<br/>(samples/s or steps/s)"]

    subgraph "Analysis Module"
        TimeAnalyzer
        Extract_String
        Float_Records
        Computed_IPS
    end
```

Sources: [benchmark/run_benchmark_det.sh:12-19](), [benchmark/analysis.py:92-157]()

---

## DBNet Benchmark Suite

PaddleOCR includes dedicated benchmarking suites for individual architectures, such as the DBNet benchmark suite located under `benchmark/PaddleOCR_DBNet/` [benchmark/PaddleOCR_DBNet/tools/predict.py:1-175](), [benchmark/run_det.sh:1-36]().

### DBNet Inference Engine and Benchmarking
The `InferenceEngine` class in `benchmark/PaddleOCR_DBNet/tools/infer.py` [benchmark/PaddleOCR_DBNet/tools/infer.py:35-162]() provides structured warmup logic and tensor manipulation to accurately profile C++ / Python inference pipelines using Paddle Inference:
- **Warmup Phase:** Iterates a pre-defined number of warmup steps using random tensors to eliminate initialization overhead [benchmark/PaddleOCR_DBNet/tools/infer.py:71-81]().
- **Dynamic Shape & TensorRT Support:** Configures Paddle Inference with TensorRT integration, dynamic shape collection (`collect_shape_range_info`), and MKL-DNN caching capabilities [benchmark/PaddleOCR_DBNet/tools/infer.py:107-144]().

### DBNet Metrics and Evaluation
Model accuracy and performance during benchmarking are validated via evaluation modules such as `QuadMetric` [benchmark/PaddleOCR_DBNet/utils/ocr_metric/icdar2015/quad_metric.py:26-100]() and data loaders equipped with augmentation operators [benchmark/PaddleOCR_DBNet/data_loader/modules/augment.py:14-142]() like `RandomNoise`, `RandomScale`, and `RandomRotateImgBox`.

Sources: [benchmark/run_det.sh:1-36](), [benchmark/PaddleOCR_DBNet/tools/infer.py:35-162](), [benchmark/PaddleOCR_DBNet/utils/ocr_metric/icdar2015/quad_metric.py:26-100](), [benchmark/PaddleOCR_DBNet/data_loader/modules/augment.py:14-142]()

---

## TIPC Benchmarking Framework

The TIPC (Test Infrastructure for Prediction and Calibration) provides a standardized way to run benchmarks across different modes (FP32, FP16/AMP, INT8) and hardware configurations (N1C1, N1C4, N1C8).

### Benchmark Execution Flow

The `benchmark_train.sh` script orchestrates the benchmarking process, handling environment setup, data preparation, and log collection [test_tipc/benchmark_train.sh:1-220]().

**TIPC Benchmark Pipeline**
```mermaid
graph TB
    start_node["benchmark_train.sh_Start"] --> prepare_sh["prepare.sh<br/>(test_tipc/prepare.sh)"]
    prepare_sh -- "Downloads Datasets" --> func_sed_params["func_sed_params<br/>(Modifies FILENAME)"]
    
    subgraph "Execution_Logic"
        func_sed_params --> profiling_timer_check["PROFILING_TIMER_ONLY_Check"]
        profiling_timer_check -- "Timer Only" --> run_with_profiler["Run_with_Profiler<br/>(timeout 5m)"]
        profiling_timer_check -- "Full Run" --> run_without_profiler["Run_without_Profiler<br/>(Full Training)"]
    end
    
    run_with_profiler --> profiler_log_dir["profiler_log/"]
    run_without_profiler --> train_log_dir["train_log/"]
    train_log_dir --> log_parsing["Log_Parsing_into_JSON"]
```

### Key Benchmarking Components
1. **`test_tipc/prepare.sh`**: Handles environment installation and dataset downloads for specific models like PP-OCRv4 and LayoutXLM [test_tipc/prepare.sh:43-60]().
2. **`test_tipc/benchmark_train.sh`**: The main entry point for running performance tests. It modifies configuration files on-the-fly using `func_sed_params` to iterate through batch sizes and precisions [test_tipc/benchmark_train.sh:30-44](), [test_tipc/benchmark_train.sh:187-200]().
3. **`test_tipc/test_train_inference_python.sh`**: Executes the actual Python command. It constructs the command line by combining parameters for GPU usage, MKLDNN, and precision [test_tipc/test_train_inference_python.sh:109-135]().

Sources: [test_tipc/benchmark_train.sh:1-220](), [test_tipc/prepare.sh:1-137](), [test_tipc/test_train_inference_python.sh:99-150](), [test_tipc/docs/benchmark_train.md:1-33]()

---

## Optimization Strategies and Analysis

PaddleOCR provides several flags and modes to optimize performance, which are validated through the profiling system.

### Hardware-Specific Optimizations
- **CPU Acceleration**: Uses `use_mkldnn` and `cpu_threads` to optimize inference on Intel CPUs [benchmark/PaddleOCR_DBNet/tools/infer.py:133-143](), [test_tipc/test_train_inference_python.sh:130-131]().
- **GPU Acceleration**: Supports precision modes like `fp16` (AMP) and `fp32` [benchmark/run_benchmark_det.sh:7](), [test_tipc/benchmark_train.sh:191-195]().
- **Memory Management**: Flags like `FLAGS_eager_delete_tensor_gb` and `FLAGS_fraction_of_gpu_memory_to_use` are tuned in benchmark configs to prevent OOM [test_tipc/configs/layoutxlm_ser/train_infer_python.txt:59]().
- **Dynamic to Static**: Supports `dynamicTostatic` conversion to improve training speed via graph optimization [test_tipc/benchmark_train.sh:78-85]().

### Performance Comparison Reference
The system tracks performance across datasets to ensure scalability:

| Model Name | Big Dataset float32 fps | Small Dataset float32 fps | Big Dataset float16 fps |
|:---|:---|:---|:---|
| `ch_ppocr_mobile_v2.0_det` | 53.836 | 53.343 | 45.574 |
| `ch_ppocr_server_v2.0_rec` | 528.56 | 528.386 | 1189.788 |
| `det_mv3_db_v2.0` | 61.802 | 62.078 | 82.947 |

*Data metrics extracted from [test_tipc/docs/benchmark_train.md:61-75]()*

Sources: [benchmark/PaddleOCR_DBNet/tools/infer.py:107-146](), [test_tipc/test_train_inference_python.sh:111-135](), [test_tipc/docs/benchmark_train.md:34-76](), [test_tipc/benchmark_train.sh:78-85]()

---

# Page: PPOCRLabel Annotation Tool

# PPOCRLabel Annotation Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [applications/README.md](applications/README.md)
- [docs/data_anno_synth/data_annotation.en.md](docs/data_anno_synth/data_annotation.en.md)
- [docs/data_anno_synth/data_annotation.md](docs/data_anno_synth/data_annotation.md)
- [docs/data_anno_synth/data_synthesis.en.md](docs/data_anno_synth/data_synthesis.en.md)
- [docs/data_anno_synth/data_synthesis.md](docs/data_anno_synth/data_synthesis.md)

</details>



PPOCRLabel is a semi-automatic graphic annotation tool built using **PyQt5** [docs/data_anno_synth/data_annotation.en.md:9-12](). It is specifically designed for the PaddleOCR ecosystem to facilitate the creation and refinement of high-quality datasets for text detection, text recognition, and layout analysis tasks. By integrating PaddleOCR's pre-trained detection and recognition models, PPOCRLabel offers an automated "Auto-Annotation" capability that significantly reduces manual labeling overhead [docs/data_anno_synth/data_annotation.en.md:9-12]().

---

## System Architecture and GUI Framework

PPOCRLabel is architected around the **Qt** framework via **PyQt5**, providing a cross-platform graphical user interface for Windows, macOS, and Linux environments. The core software separates canvas rendering logic, geometric shape management, and backend OCR inference execution.

### Key GUI Components
*   **Canvas:** The primary workspace where target images are rendered and bounding shapes (quadrilaterals, rotated boxes, or multi-point polygons) are interactively drawn and manipulated.
*   **Shape Manager:** Manages geometric vertices and bounding structures, supporting standard rectangular boxes, rotated rectangular boxes (similar to `roLabelImg`), and multi-point polygons (similar to `labelme`) [docs/data_anno_synth/data_annotation.en.md:21-33]().
*   **Property Panel:** Exposes input and editing interfaces for ground-truth text transcriptions associated with selected bounding boxes.

### Data Flow and Interaction

The following diagram bridges the natural language system description to the underlying inference pipeline and GUI layers during auto-annotation execution.

**Title: PPOCRLabel Auto-Annotation Data Flow and Code Entities**
```mermaid
graph TD
    subgraph "GUI_Layer_PyQt5"
        MainWindow["MainWindow"] --> Canvas["Canvas"]
        MainWindow --> Property_Panel["Property_Panel"]
        Canvas --> Shape_Objects["Shape_Objects"]
    end

    subgraph "Inference_Layer"
        PaddleOCRBackend["PaddleOCRBackend"]
        TextDetector["TextDetector"]
        TextRecognizer["TextRecognizer"]
    end

    MainWindow -- "triggerAutoLabel()" --> PaddleOCRBackend
    PaddleOCRBackend -- "image_ndarray" --> TextDetector
    TextDetector -- "detected_boxes" --> TextRecognizer
    TextRecognizer -- "transcriptions" --> PaddleOCRBackend
    PaddleOCRBackend -- "emitShapesAndLabels()" --> MainWindow
    MainWindow -- "updateCanvas()" --> Canvas
```
Sources: [docs/data_anno_synth/data_annotation.en.md:9-12](), [docs/data_anno_synth/data_annotation.md:9-12]()

---

## Core Features

### 1. Semi-Automatic Annotation Workflow
PPOCRLabel leverages the underlying `paddleocr` Python package to perform initial inference passes on unlabeled imagery:
*   **Auto-Detection:** Employs text detection models (such as DBNet) to locate text blocks and isolate regions of interest.
*   **Auto-Recognition:** Passes cropped text regions through recognition models (such as CRNN or SVTR) to generate candidate transcriptions.
*   **Manual Refinement:** Allows operators to adjust vertices, merge/split bounding boxes, and correct transcriptions for complex or curved text lines.

### 2. Canvas and Shape System
The tool supports flexible coordinate representations via specialized shape handlers:
*   **Point Manipulation:** Operators can drag individual polygon vertices to conform precisely to curved, slanted, or irregularly shaped text.
*   **Polygon Mode:** Supports multi-point polygon annotation mirroring `labelme` semantics for complex geometries [docs/data_anno_synth/data_annotation.en.md:30-33]().
*   **Rotated Bounding Boxes:** Supports oriented bounding boxes mirroring `roLabelImg` for rotated text lines [docs/data_anno_synth/data_annotation.en.md:21-25]().

### 3. Supported Export Formats
PPOCRLabel exports annotations directly into standard training formats required by PaddleOCR and external frameworks:

| Format | Description | Target Task |
| :--- | :--- | :--- |
| **PPOCR Format** | Image path and JSON-encoded list of points and transcriptions (`[{"transcription": "...", "points": [...]}]`) | Universal OCR Training |
| **YOLO** | Normalized bounding coordinates and class indices | Object Detection |
| **Pascal VOC** | XML-based annotation files | Layout Analysis / Bounding Box Detection |
| **Vott / Labelme** | JSON-based multi-point polygon formats | Complex Polygon Detection |

Sources: [docs/data_anno_synth/data_annotation.en.md:14-36](), [docs/data_anno_synth/data_annotation.md:14-40]()

---

## Technical Implementation Details

### Model Integration and Class Relationships

The tool dynamically instantiates OCR pipelines via wrapper classes that invoke core PaddleOCR prediction routines. 

**Title: PPOCRLabel Class Entity Relationships**
```mermaid
classDiagram
    class MainWindow {
        +openFile()
        +autoLabel()
        +saveFile()
    }
    class Canvas {
        +shapes: List[Shape]
        +drawingPolygon: bool
        +paintEvent()
    }
    class Shape {
        +points: List[QPointF]
        +label: str
        +isRect: bool
    }
    class PaddleOCRBackend {
        +ocr_instance: PaddleOCR
        +predict(image)
    }

    MainWindow "1" *-- "1" Canvas
    Canvas "1" *-- "n" Shape
    MainWindow "1" o-- "1" PaddleOCRBackend : "calls"
```
Sources: [docs/data_anno_synth/data_annotation.en.md:9-12](), [docs/data_anno_synth/data_annotation.md:9-12]()

---

## Integration with Data Pipeline

PPOCRLabel serves as the primary entry point for custom dataset creation within the PaddleOCR development lifecycle:
1.  **Dataset Labeling:** Generate initial bounding box and text transcriptions using PPOCRLabel's semi-automatic tools [docs/data_anno_synth/data_annotation.en.md:11-12]().
2.  **Data Synthesis Augmentation:** Supplement scarce classes or specialized typography using data synthesis tools like `Style-Text`, `text_renderer`, or `SynthTIGER` [docs/data_anno_synth/data_synthesis.en.md:11-19]().
3.  **Model Fine-Tuning:** Use the exported PPOCR-format dataset files (`rec_gt_train.txt` or detection label files) to fine-tune pre-trained server or mobile models [docs/data_anno_synth/data_annotation.en.md:9-12]().

Sources: [docs/data_anno_synth/data_synthesis.en.md:11-19](), [docs/data_anno_synth/data_synthesis.md:9-17](), [docs/data_anno_synth/data_annotation.en.md:9-12]()

---

# Page: Unit and Integration Testing

# Unit and Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/detect-docs-only/action.yml](.github/actions/detect-docs-only/action.yml)
- [.github/workflows/build_publish_develop_docs.yml](.github/workflows/build_publish_develop_docs.yml)
- [.github/workflows/build_publish_release_docs.yml](.github/workflows/build_publish_release_docs.yml)
- [.github/workflows/codestyle.yml](.github/workflows/codestyle.yml)
- [.github/workflows/test_gpu.yml](.github/workflows/test_gpu.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [configs/rec/PP-OCRv5/multi_language/arabic_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/arabic_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/cyrillic_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/cyrillic_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/devanagari_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/devanagari_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/ta_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/ta_PP-OCRv5_mobile_rec.yaml)
- [configs/rec/PP-OCRv5/multi_language/te_PP-OCRv5_mobile_rec.yaml](configs/rec/PP-OCRv5/multi_language/te_PP-OCRv5_mobile_rec.yaml)
- [docs/javascripts/katex.js](docs/javascripts/katex.js)
- [docs/papers.en.md](docs/papers.en.md)
- [docs/papers.md](docs/papers.md)
- [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md](docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md)
- [docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.md](docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.md)
- [docs/version3.x/algorithm/PP-OCRv6/PP-OCRv6.md](docs/version3.x/algorithm/PP-OCRv6/PP-OCRv6.md)
- [paddleocr/_pipelines/ocr.py](paddleocr/_pipelines/ocr.py)
- [ppocr/utils/dict/ppocrv5_latin_dict.txt](ppocr/utils/dict/ppocrv5_latin_dict.txt)
- [tests/pipelines/test_ocr.py](tests/pipelines/test_ocr.py)

</details>



PaddleOCR utilizes a robust testing infrastructure to ensure the reliability of its diverse OCR and document analysis pipelines. The testing suite covers individual model components, end-to-end pipelines (PP-OCRv6, PP-StructureV3, PP-ChatOCRv4), and automated validation through GitHub Actions CI workflows.

## CI Workflow Architecture

The codebase employs multiple GitHub Actions workflows to validate pull requests and maintain code quality across different environments (CPU and GPU).

### Automated Test Pipelines

PaddleOCR's CI is triggered on `push` and `pull_request` events to the `main` and `release/*` branches [.github/workflows/tests.yml:3-7](), [.github/workflows/codestyle.yml:6-9](). To optimize resource usage, a `detect-changes` job filters out documentation-only changes before running the full test suite [.github/workflows/tests.yml:13-22](), [.github/workflows/test_gpu.yml:22-31]().

The primary CI components include:
*   **GPU PR Tests**: Executes on self-hosted GPU runners (`GPU-2Card-OCR`) [.github/workflows/test_gpu.yml:34](). It utilizes a specialized Docker container (`ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddle:latest-dev-cuda11.8-cudnn8.6-trt8.5-gcc82`) to validate high-performance inference paths [.github/workflows/test_gpu.yml:42](). The workflow installs `paddlepaddle-gpu==3.1.0` and `paddlex` from the corresponding release branch determined from `pyproject.toml` before running `pytest` [.github/workflows/test_gpu.yml:76-90]().
*   **Python Matrix Tests**: Runs on `ubuntu-latest` across Python versions 3.8, 3.9, and 3.13 [.github/workflows/tests.yml:25-30](). For Python 3.8, it installs a specific `[doc2md]` extra to avoid incompatible dependencies [.github/workflows/tests.yml:58-60]().
*   **Code Style Check**: Uses `pre-commit` and `clang-format` (version 13.0.0) to enforce consistent formatting across the repository [.github/workflows/codestyle.yml:33-41]().
*   **Documentation Build**: Automated workflows build and publish documentation using `mkdocs-material` and `mike` for versioning when changes are pushed to `main` or new tags are created [.github/workflows/build_publish_develop_docs.yml:28-37](), [.github/workflows/build_publish_release_docs.yml:28-37]().

### CI/CD Data Flow and Code Entity Mapping

The following diagram bridges the natural language description of CI execution to actual workflow jobs and step entities defined in GitHub Actions configurations.

Title: "CI Workflow Execution and Job Dependency Graph"

```mermaid
graph TD
    PR_Submission["Pull Request Event"] --> detect_changes["detect-changes Job [.github/workflows/tests.yml:13]"]
    detect_changes -- "docs_only: false" --> prepare_paddlex["prepare-paddlex Job [.github/workflows/test_gpu.yml:33]"]
    detect_changes -- "docs_only: false" --> test_pr_python["test_pr_python Job [.github/workflows/tests.yml:24]"]
    detect_changes -- "docs_only: true" --> Skip_Tests["Skip Pipeline Executions"]
    
    subgraph Execution_Environment
        prepare_paddlex --> test_pr_gpu_impl["test_pr_gpu_impl Job [.github/workflows/test_gpu.yml:61]"]
        test_pr_gpu_impl --> Docker_Run["docker run [.github/workflows/test_gpu.yml:89]"]
        Docker_Run --> GPU_Pytest["python -m pytest tests/ [.github/workflows/test_gpu.yml:131]"]
        
        test_pr_python --> Matrix_Pytest["pytest --verbose tests/ [.github/workflows/tests.yml:82]"]
    end

    GPU_Pytest --> test_pr_gpu["test-pr-gpu Aggregator [.github/workflows/test_gpu.yml:139]"]
    Matrix_Pytest --> test_pr["test-pr Aggregator [.github/workflows/tests.yml:89]"]
    test_pr_gpu --> Status_Checks["GitHub Status Checks"]
    test_pr --> Status_Checks
```

Sources: [.github/workflows/test_gpu.yml:1-158](), [.github/workflows/tests.yml:1-108](), [.github/workflows/codestyle.yml:1-41](), [.github/actions/detect-docs-only/action.yml:1-55]()

## Pipeline Integration Testing

The `tests/` directory contains unit and integration tests for high-level pipelines. These tests validate the `PaddleOCR` wrapper and ensure correct model selection and parameter forwarding.

### OCR Pipeline Validation
Integration tests in `tests/pipelines/test_ocr.py` validate the end-to-end OCR process using the `PaddleOCR` class [tests/pipelines/test_ocr.py:17]().
*   **Prediction Logic**: The `test_predict` function checks if the `ocr_engine` correctly identifies text polygons (`dt_polys`) and recognition results (`rec_texts`) from test images like `table.jpg` [tests/pipelines/test_ocr.py:40-57]().
*   **Model Selection Logic**: Tests verify that providing specific `lang` and `ocr_version` parameters correctly maps to the expected internal model names. For example, `PP-OCRv6` defaults to `PP-OCRv6_medium_det` and `PP-OCRv6_medium_rec` for standard languages [tests/pipelines/test_ocr.py:145-150](). Legacy versions like `PP-OCRv3` are also tested to ensure backward compatibility in model mapping [tests/pipelines/test_ocr.py:109-114]().
*   **Parameter Forwarding**: The `test_predict_params` function uses `monkeypatch` and `check_wrapper_simple_inference_param_forwarding` to ensure user-provided parameters (like `text_det_thresh`) are correctly propagated to the underlying `paddlex_pipeline` [tests/pipelines/test_ocr.py:73-84]().

### Multilingual Support Verification
Testing also covers the extensive multilingual capabilities. Configurations for various languages (e.g., Arabic, Devanagari, Tamil, Telugu, Cyrillic) are validated to ensure they correctly reference the appropriate character dictionaries and model architectures [configs/rec/PP-OCRv5/multi_language/arabic_PP-OCRv5_mobile_rec.yaml:17](), [configs/rec/PP-OCRv5/multi_language/devanagari_PP-OCRv5_mobile_rec.yaml:17](). Character dictionaries like `ppocrv5_latin_dict.txt` are used to verify the character set coverage for Latin-based languages, containing 837 entries including extended Latin characters and symbols [ppocr/utils/dict/ppocrv5_latin_dict.txt:1-836]().

### OCR Test Parameter Forwarding and Wrapper Architecture

The following diagram associates the testing functions in `tests/pipelines/test_ocr.py` with the pipeline implementation classes in `paddleocr/_pipelines/ocr.py`.

Title: "OCR Pipeline Parameter Forwarding and Test Structure"

```mermaid
graph TD
    test_predict_params["test_predict_params() [tests/pipelines/test_ocr.py:73]"] --> check_forwarding["check_wrapper_simple_inference_param_forwarding() [tests/testing_utils.py]"]
    check_forwarding -- "Invokes Mock Forwarding" --> PaddleOCR_init["PaddleOCR.__init__() [paddleocr/_pipelines/ocr.py:67]"]
    PaddleOCR_init --> mapping_dict["_DEPRECATED_PARAM_NAME_MAPPING [paddleocr/_pipelines/ocr.py:44]"]
    mapping_dict --> BaseWrapper["PaddleXPipelineWrapper [paddleocr/_pipelines/base.py:41]"]
    BaseWrapper --> paddlex_pipeline["paddlex.create_pipeline()"]
    
    test_predict["test_predict() [tests/pipelines/test_ocr.py:40]"] --> ocr_engine["PaddleOCR.predict() [paddleocr/_pipelines/ocr.py:66]"]
    ocr_engine --> check_result["check_simple_inference_result() [tests/testing_utils.py]"]
```

Sources: [tests/pipelines/test_ocr.py:1-179](), [paddleocr/_pipelines/ocr.py:44-173](), [tests/pipelines/test_ocr.py:20-84]()

## Testing Utilities

The `tests/testing_utils.py` file (referenced in `test_ocr.py`) provides shared functionality to simplify test assertions and environment setup.

*   **Result Validation**: `check_simple_inference_result` verifies the structure of the output dictionary from a pipeline prediction [tests/pipelines/test_ocr.py:20](), [tests/pipelines/test_ocr.py:50]().
*   **Mocking and Forwarding**: `check_wrapper_simple_inference_param_forwarding` facilitates testing the interaction between the `PaddleOCR` wrapper and the PaddleX backend without requiring full model execution [tests/pipelines/test_ocr.py:21](), [tests/pipelines/test_ocr.py:78]().
*   **Test Data**: `TEST_DATA_DIR` provides a centralized path for accessing sample images used during integration tests [tests/pipelines/test_ocr.py:19]().

Sources: [tests/pipelines/test_ocr.py:1-179]()

## CI Workflow Summary

| Workflow | Trigger | Environment | Purpose |
| :--- | :--- | :--- | :--- |
| `PaddleOCR PR Tests GPU` | PR/Push to `main` | GPU (Docker) | Runs full `pytest` suite on GPU hardware [.github/workflows/test_gpu.yml:1-118]() |
| `PaddleOCR PR Tests` | PR/Push | CPU Matrix (3.8-3.13) | Validates cross-version Python compatibility [.github/workflows/tests.yml:1-108]() |
| `Code Style Check` | PR/Push | Ubuntu | Enforces `clang-format` and `pre-commit` hooks [.github/workflows/codestyle.yml:1-41]() |
| `Build/Publish Docs` | Push to `main` / Tag | Ubuntu | Deploys documentation via `mkdocs` and `mike` [.github/workflows/build_publish_develop_docs.yml:1-39]() |

Sources: [.github/workflows/test_gpu.yml:1-158](), [.github/workflows/tests.yml:1-108](), [.github/workflows/codestyle.yml:1-41](), [.github/workflows/build_publish_develop_docs.yml:1-39]()

---

# Page: Hardware Support and Optimization

# Hardware Support and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md](docs/version3.x/other_devices_support/multi_devices_use_guide.en.md)
- [docs/version3.x/other_devices_support/multi_devices_use_guide.md](docs/version3.x/other_devices_support/multi_devices_use_guide.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md](docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_NPU.md](docs/version3.x/other_devices_support/paddlepaddle_install_NPU.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_XPU.en.md](docs/version3.x/other_devices_support/paddlepaddle_install_XPU.en.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_XPU.md](docs/version3.x/other_devices_support/paddlepaddle_install_XPU.md)

</details>



PaddleOCR 3.x provides comprehensive multi-hardware support for OCR and document AI workloads, enabling deployment across diverse computing platforms from high-performance servers to edge devices. This page documents the hardware backends supported, inference acceleration frameworks available, and optimization strategies for each platform.

---

## Overview

PaddleOCR 3.x supports heterogeneous hardware through multiple layers:

1. **PaddlePaddle Framework Layer**: Provides native device support via custom device plugins and the `paddle.device` API.
2. **Inference Acceleration Layer**: Framework-specific optimizations including TensorRT for NVIDIA GPUs `[tools/infer/utility.py:53]`, vLLM/SGLang/FastDeploy for VLMs `[docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:47-60]`, and MKL-DNN for CPUs `[tools/infer/utility.py:133]`.
3. **Pipeline Integration Layer**: Unified API across hardware through the `PaddleXPipelineWrapper` architecture and `PaddleOCR` class which accepts a `device` parameter `[docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:51-53]`.

**Supported Hardware Platforms:**

| Platform Category | Hardware | Support Status | Key Models |
| :--- | :--- | :--- | :--- |
| NVIDIA GPU | RTX 30/40/50, A10, A100, etc. | ✅ Full | All models |
| Huawei Ascend | Ascend 910B (CANN 8.0.0) | ✅ Full | PP-OCRv5, PaddleOCR-VL `[docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md:7]` |
| Kunlunxin XPU | Kunlun R200/R300 | ✅ Full | PP-OCRv5, PaddleOCR-VL `[docs/version3.x/other_devices_support/paddlepaddle_install_XPU.en.md:5]` |
| General Purpose CPU | x64 CPU | ✅ Full | All models |
| Apple Silicon | M1/M2/M3/M4 | ✅ Full | All models (MLX-VLM for VL) `[docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:14-17]` |
| Alternative GPUs | MetaX C550, Iluvatar BI-V150, Hygon DCU | ✅ Full | PaddleOCR-VL, PP-OCRv5 `[docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:35-37]` |

Diagram: Multi-Hardware Model Execution Architecture
```mermaid
graph TB
    subgraph Model_Formats ["Model Formats"]
        PD["PaddleModel pdmodel/pdiparams"]
        NB["PaddleLiteNB .nb Mobile"]
        ONNX["ONNXFormat paddle2onnx"]
        OM["AscendOMFormat atc"]
    end
    
    subgraph Inference_Backends ["Inference Backends"]
        PI["utility.create_predictor Paddle_Inference"]
        PL["PaddleLite MobileEngine"]
        ORT["ONNXRuntime Execution"]
        TRT["TensorRT Engine"]
        VLLM["vLLMServer High Throughput"]
        MLX["mlx_vlm.server Apple Silicon"]
    end
    
    subgraph Hardware_Platforms ["Hardware Platforms"]
        NVIDIA["NVIDIA_GPU CUDA/TensorRT"]
        XPU["Kunlunxin_XPU BKCL/XRE"]
        NPU["Huawei_Ascend_NPU CANN/ACLNN"]
        ARM["ARM_CPU Mobile/Edge"]
        X86["x86_CPU MKL-DNN"]
        Apple["Apple_Silicon Metal/MLX"]
    end
    
    PD --> PI
    PD --> TRT
    NB --> PL
    ONNX --> ORT
    ONNX --> OM
    
    PI --> NVIDIA
    PI --> XPU
    PI --> NPU
    PI --> X86
    
    PL --> ARM
    
    OM --> NPU
    
    MLX --> Apple
```
Sources: `[docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:107-123]`, `[tools/infer/utility.py:24-25]`, `[docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:47-60]`

### Hardware Selection in PaddleOCR 3.x

Hardware backend selection is primarily managed through the `device` string (e.g., `gpu:0`, `npu:0`, `xpu:0`):

* **Pipeline API**: Users specify hardware during instantiation, such as `PaddleOCR(device="npu:0")` or `PaddleOCRVL(device="iluvatar_gpu")`.
* **Command Line**: Controlled via the `--device` flag or specific boolean flags. For example: `paddleocr doc_parser --vl_rec_backend mlx-vlm-server` `[docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:105-110]`.
* **Training**: For distributed training on alternative hardware, use the `Global.use_npu=True` or `Global.use_xpu=True` flags in the YAML configuration `[docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:93-104]`.

Sources: `[docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:37-104]`, `[tools/infer/utility.py:38-58]`, `[docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:102-110]`

---

## Device Selection and Configuration

### Common Device Parameter

The inference utility parses flags in `tools/infer/utility.py` to determine hardware capabilities and configurations:

| Device Flag | Hardware Target | Default |
| :--- | :--- | :--- |
| `--use_gpu` | NVIDIA GPU | `True` `[tools/infer/utility.py:41]` |
| `--use_xpu` | Kunlunxin XPU | `False` `[tools/infer/utility.py:42]` |
| `--use_npu` | Huawei Ascend NPU | `False` `[tools/infer/utility.py:43]` |
| `--use_mlu` | Cambricon MLU | `False` `[tools/infer/utility.py:44]` |

Diagram: Device Initialization Flow Logic
```mermaid
flowchart TD
    A["utility.init_args"] --> B{"check_device"}
    B --> C{"use_gpu && !paddle.is_compiled_with_cuda()"}
    C -- "True" --> D["ExitWithCUDAError"]
    C -- "False" --> E{"use_xpu && !is_compiled_with_xpu()"}
    E -- "True" --> D
    E -- "False" --> F{"use_npu && !is_compiled_with_custom_device('npu')"}
    F -- "True" --> D
    F -- "False" --> G["ProceedWithDeviceConfig"]
```
Sources: `[tools/infer/utility.py:38-58]`

---

## 8.1 NVIDIA GPU and TensorRT

PaddleOCR leverages NVIDIA GPUs for high-performance inference. TensorRT acceleration can be enabled to optimize latency and throughput for production environments, while newer architectures like Blackwell are supported via dedicated container images.

For full technical specifications, CUDA requirements, dynamic shape configurations, and precision modes, see [NVIDIA GPU and TensorRT](#8.1).

Sources: `[tools/infer/utility.py:53-58]`, `[docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:50-51]`

---

## 8.2 Alternative Accelerators

PaddleOCR provides broad support for alternative and domestic accelerators, including Huawei Ascend NPU, Kunlunxin XPU, MetaX, Iluvatar, Intel Arc, and AMD GPUs. Integration is handled via custom device libraries and specialized runtime targets (such as Ascend OM/ONNX pipelines).

For deployment guides, environment setups (e.g. CANN-8.0.0), and compilation flags, see [Alternative Accelerators](#8.2).

Sources: `[docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md:7]`, `[docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:107-123]`

---

## 8.3 CPU Optimization

For general-purpose CPU architectures and edge servers, PaddleOCR supports deep optimizations using Intel MKL-DNN, explicit OpenMP multithreading controls, and runtime cache capacity adjustments.

For instructions on configuring thread counts, cache parameters, and maximizing CPU inference throughput, see [CPU Optimization](#8.3).

Sources: `[tools/infer/utility.py:131-134]`

---

## 8.4 Apple Silicon Optimization

PaddleOCR supports native execution on Apple M-series chips (M1 through M4) by leveraging the MLX framework and `mlx_vlm.server` backends, taking advantage of unified memory architectures and Metal acceleration.

For deployment considerations, backend configuration, and execution flows on Apple hardware, see [Apple Silicon Optimization](#8.4).

Sources: `[docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:69-93]`

---

## Shared Inference Optimization Passes

The inference engine applies several IR (Intermediate Representation) optimization passes implemented in `tools/infer/utility.py` to improve performance across all hardware:

| Pass Name | Description |
| :--- | :--- |
| `conv_transpose_eltwiseadd_bn_fuse_pass` | Fuses convolution and batch norm |
| `fc_fuse_pass` | Fuses fully connected layers |
| `memory_optim` | Enables memory reuse between operators |

Sources: `[tools/infer/utility.py:409-435]`

---

# Page: NVIDIA GPU and TensorRT

# NVIDIA GPU and TensorRT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md](docs/version3.x/inference_deployment/local_inference/inference_engine.en.md)
- [docs/version3.x/inference_deployment/local_inference/inference_engine.md](docs/version3.x/inference_deployment/local_inference/inference_engine.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL.md](docs/version3.x/pipeline_usage/PaddleOCR-VL.md)

</details>



## Purpose and Scope

This page documents how PaddleOCR enables NVIDIA GPU acceleration and TensorRT optimization during inference. It covers the runtime inference path, requirements for modern architectures (including Blackwell), and the integration strategies used by the codebase for both standard OCR pipelines and Vision-Language Models (VLM).

Sources: `tools/infer/utility.py:240-435]`, `docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:48-50`

---

## Overview

PaddleOCR GPU and TensorRT support is primarily implemented within the `create_predictor` function in `tools/infer/utility.py` [tools/infer/utility.py:240-435]() for standard pipelines. High-performance inference (HPI) provides a simplified interface to automatically select the best backend, including TensorRT, and is documented for production environments.

For the newer **PaddleOCR-VL** series, NVIDIA GPU support extends beyond standard inference to include specialized acceleration frameworks like `vLLM`, `SGLang`, and `FastDeploy` for VLM components [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:48-50]().

Sources: `tools/infer/utility.py:240-435]`, `docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:48-50`

---

## Hardware Requirements and Architecture Support

### General NVIDIA GPU Requirements
For standard PaddlePaddle inference and PaddleOCR-VL pipelines, the following minimums apply:
- **CUDA Version:** Supported versions include CUDA 11.8 or CUDA 12.6 [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:80-84]().
- **Compute Capability (CC):** Generally requires CC ≥ 7.0 for PaddlePaddle and Transformers backends [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:80-81]().
- **Advanced Frameworks:** `vLLM`, `SGLang`, and `FastDeploy` typically require CC ≥ 8.0 (e.g., RTX 30/40/50 series, A10/A100) and CUDA ≥ 12.6 [docs/version3.x/pipeline_usage/PaddleOCR-VL.md:82-85]().

### NVIDIA Blackwell (RTX 50 Series) Support
Specific support is provided for the Blackwell architecture (SM120) through specialized environments:
- **Requirement:** NVIDIA driver must support **CUDA 12.9** or higher for Blackwell GPUs like RTX 5090/5070 [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:22-22]().
- **Framework:** Requires PaddlePaddle version **3.2.1** or higher [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:102-102]().
- **Docker Image:** Official Blackwell-optimized image: `ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddleocr-vl:latest-nvidia-gpu-sm120` [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:64-64]().

Sources: `docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:22-102]`, `docs/version3.x/pipeline_usage/PaddleOCR-VL.md:80-85]`

---

## Runtime Configuration Arguments

All GPU and TensorRT knobs for standard pipelines are expressed as command-line arguments initialized in `tools/infer/utility.py`.

| Argument | Type | Default | Purpose |
|---|---|---|---|
| `--use_gpu` | bool | `True` | Enable NVIDIA GPU execution [tools/infer/utility.py:41-41]() |
| `--gpu_id` | int | `0` | Which GPU device to use [tools/infer/utility.py:57-57]() |
| `--gpu_mem` | int | `500` | Initial GPU memory allocation (MB) [tools/infer/utility.py:56-56]() |
| `--use_tensorrt` | bool | `False` | Enable TensorRT engine optimization [tools/infer/utility.py:53-53]() |
| `--precision` | str | `"fp32"` | Precision: `fp32`, `fp16`, or `int8` [tools/infer/utility.py:55-55]() |

Sources: `tools/infer/utility.py:38-58]`

---

## Predictor Creation Flow

The following diagram illustrates the logic within `utility.py` to initialize a GPU-accelerated predictor, mapping natural language concepts to code entities like `create_predictor`, `Config`, and `enable_tensorrt_engine`.

Diagram: Predictor Initialization for GPU/TRT

```mermaid
flowchart TD
    A["utility.create_predictor(args, mode, logger)"] --> B{"args.use_onnx?"}
    B -- "Yes" --> C{"args.use_gpu?"}
    C -- "Yes" --> D["ort.InferenceSession\nCUDAExecutionProvider"]
    B -- "No" --> F["inference.Config(model_file, params_file)"]
    F --> G{"args.use_gpu?"}
    G -- "Yes" --> I["config.enable_use_gpu\n(gpu_mem, gpu_id)"]
    I --> J{"args.use_tensorrt?"}
    J -- "Yes" --> L{"model format\n.json (PIR)?"}
    L -- "Yes (.json)" --> M["_convert_trt()\npaddle.tensorrt.export.convert"]
    L -- "No (.pdmodel)" --> N["config.enable_tensorrt_engine"]
    N --> O{"shape file exists?"}
    O -- "No" --> P["config.collect_shape_range_info"]
    P --> Q["config.enable_tuned_tensorrt_dynamic_shape"]
    M --> S["inference.create_predictor(config)"]
    Q --> S
```

Sources: `tools/infer/utility.py:240-435]`

---

## VLM Inference Acceleration

For PaddleOCR-VL, the NVIDIA GPU is utilized through specialized server backends to offload the Vision-Language Model (VLM) stage.

Diagram: PaddleOCR-VL NVIDIA GPU Execution Flow

```mermaid
flowchart LR
    subgraph ClientSideProcess["ClientSideProcess"]
        A["PaddleOCR_CLI_Python_API"] --> B["PP-DocLayoutV2\n(Paddle_Inference_GPU)"]
    end
    subgraph VLMInferenceServer["VLMInferenceServer"]
        B -- "HTTPRequest" --> C["paddleocr_genai_server\n(vLLM_SGLang_FastDeploy)"]
        C --> D["PaddleOCR-VL-0.9B\n(OptimizedKernels)"]
    end
    D -- "JSONResponse" --> A
```

- **Backends:** Supports `vLLM`, `SGLang`, and `FastDeploy` for NVIDIA GPUs [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:47-59]().
- **Service Command:** `paddleocr genai_server --model_name PaddleOCR-VL-1.6-0.9B --backend vllm` [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:142-142]().
- **Optimization:** Utilizes `FlashAttention` (version 2.8.3 recommended) for performance gains [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md:179-179]().

Sources: `docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:47-59]`, `docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:142-142]`, `docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md:179-179]`

---

## Dynamic Shape Configuration

Dynamic shapes allow the engine to handle variable input dimensions, which is critical for OCR models processing text lines of arbitrary lengths.

### Implementation and Logic Flow

Diagram: Dynamic Shape Resolution Flow

```mermaid
flowchart TD
    Start["PredictorInitialization"] --> CheckFormat{"ModelFormat?"}
    CheckFormat -- "PIR_json" --> PIRLogic["Check_trt_dynamic_shapes_in_inference_yml"]
    PIRLogic --> PIRFound{"Found?"}
    PIRFound -- "No" --> PIRError["Raise_RuntimeError"]
    PIRFound -- "Yes" --> PIRApply["paddle_tensorrt_export_convert"]
    
    CheckFormat -- "Legacy_pdmodel" --> LegacyLogic["Check_mode_trt_dynamic_shape_txt"]
    LegacyLogic --> LegacyFound{"File_exists?"}
    LegacyFound -- "No" --> Collect["config.collect_shape_range_info"]
    LegacyFound -- "Yes" --> Load["config.enable_tuned_tensorrt_dynamic_shape"]
    
    PIRApply --> End["PredictorReady"]
    Load --> End
    Collect --> End
```

- **Legacy Path (.pdmodel):** The shape range file is typically named `{mode}_trt_dynamic_shape.txt`. If the file is missing, `config.collect_shape_range_info` is triggered to profile the first inference run [tools/infer/utility.py:324-344]().
- **PIR Path (.json):** For newer PIR (Paddle Intermediate Representation) models, dynamic shapes must be defined in `inference.yml` under `Hpi.backend_configs.paddle_infer.trt_dynamic_shapes`. If absent when TRT is enabled, a `RuntimeError` is raised [tools/infer/utility.py:282-323]().

Sources: `tools/infer/utility.py:282-344]`

---

## Precision Modes

The `precision` argument determines the numerical format used by the engine. Precision is set via `config.set_optim_cache_dir` and specialized TRT methods.

| Mode | Flag | Description |
|---|---|---|
| **FP32** | `--precision=fp32` | Standard 32-bit floating point [tools/infer/utility.py:265-273]() |
| **FP16** | `--precision=fp16` | 16-bit float. Requires `--use_tensorrt=True` to activate TRT `Half` mode [tools/infer/utility.py:265-273]() |
| **INT8** | `--precision=int8` | 8-bit integer. Used for quantized models [tools/infer/utility.py:265-273]() |

Sources: `tools/infer/utility.py:265-273]`

---

## Troubleshooting and Notes

- **Allocator Strategy:** The environment variable `FLAGS_allocator_strategy` is set to `auto_growth` across detection, recognition, and classification scripts to manage GPU memory efficiently [tools/infer/predict_det.py:21-21](), [tools/infer/predict_rec.py:22-22](), [tools/infer/predict_cls.py:21-21]().
- **Blackwell Driver:** Ensure the NVIDIA driver supports CUDA 12.9+ for Blackwell hardware [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:22-22]().

Sources: `tools/infer/utility.py]`, `tools/infer/predict_det.py:21-21]`, `tools/infer/predict_rec.py:22-22]`, `tools/infer/predict_cls.py:21-21]`, `docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md:22-22]`

---

# Page: Alternative Accelerators

# Alternative Accelerators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md](docs/version3.x/other_devices_support/multi_devices_use_guide.en.md)
- [docs/version3.x/other_devices_support/multi_devices_use_guide.md](docs/version3.x/other_devices_support/multi_devices_use_guide.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md](docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_NPU.md](docs/version3.x/other_devices_support/paddlepaddle_install_NPU.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_XPU.en.md](docs/version3.x/other_devices_support/paddlepaddle_install_XPU.en.md)
- [docs/version3.x/other_devices_support/paddlepaddle_install_XPU.md](docs/version3.x/other_devices_support/paddlepaddle_install_XPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.md)

</details>



This document covers PaddleOCR's support for non-NVIDIA hardware accelerators, including Chinese domestic accelerators (Kunlunxin XPU, Huawei Ascend NPU, Hygon DCU, MetaX GPU, Iluvatar GPU) and international alternative architectures (AMD GPU, Intel Arc GPU, and Apple Silicon). For NVIDIA GPU deployment with TensorRT optimization, see [8.1](). For CPU-only deployment optimizations, see [8.3]().

PaddleOCR provides production-ready support for diverse hardware platforms, enabling deployment across heterogeneous computing environments. Each accelerator type has specific requirements for PaddlePaddle framework versions, driver compatibility, and inference backend support.

## Hardware Support Matrix

The following table documents inference method compatibility across alternative accelerators, primarily focused on the PaddleOCR-VL pipeline [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:47-59](), Intel Arc GPU [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:20-22](), and AMD GPU [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md:18-24]():

| Inference Method | Kunlunxin XPU | Hygon DCU | Huawei Ascend NPU | Intel Arc GPU | MetaX GPU | Iluvatar GPU | Apple Silicon | AMD GPU |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| PaddlePaddle | ✅ | ✅ | 🚧 | 🚧 | ✅ | ✅ | ✅ | ✅ |
| vLLM Backend | 🚧 | ✅ | ✅ | ✅ | 🚧 | 🚧 | ❌ | ✅ |
| FastDeploy Backend | ✅ | 🚧 | 🚧 | 🚧 | ✅ | ✅ | ❌ | 🚧 |
| MLX-VLM | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |

Legend: ✅ = Supported and verified, 🚧 = In development or untested, ❌ = Not supported

**Key observations:**
- **Apple Silicon** (M1/M2/M3/M4) leverages the `MLX-VLM` backend for optimized performance on Metal [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:69-71]().
- **Intel Arc GPU** (verified on B60 Pro) relies on the `vLLM` inference acceleration framework and specialized Docker images [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:20-22](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:54-55]().
- **AMD GPU** (verified on MI300X) supports local direct inference and client + VLM inference service via `vLLM` [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md:20-22](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md:123-125]().
- **Kunlunxin XPU** (verified on P800) primary acceleration path for PaddleOCR-VL is through the `FastDeploy` backend [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md:98-100]().
- **Huawei Ascend NPU** (910B) supports high-performance deployment using the `vLLM` backend and CANN toolkits [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:12-12](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:128-129]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:47-59](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:20-22](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md:18-24]()

## Device Specification System

PaddleOCR uses standardized device strings to target specific accelerators. The `device` parameter in Python constructors or the `--device` flag in the Command Line Interface accepts the following formats [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:35-38]():

- **Kunlunxin XPU**: `xpu` or `xpu:0` [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:36-36]()
- **Huawei Ascend NPU**: `npu` or `npu:0` [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:37-37]()
- **MetaX GPU**: `metax_gpu` [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md:98-98]()
- **Iluvatar GPU**: `iluvatar_gpu` [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md:101-101]()

### Hardware Abstraction and Device Dispatch

Title: "Hardware Abstraction and Device Dispatch"
```mermaid
graph TB
    subgraph "Natural_Language_CLI_Space"
        CLI["paddle_cli<br/>--device_flag"]
        PY["python_api<br/>PaddleOCRVL(device='npu')"]
    end
    
    subgraph "Code_Entity_Space"
        Predictor["PaddleOCRVL_Object<br/>(paddleocr.PaddleOCRVL)"]
        GenaiServer["genai_server<br/>(paddleocr_genai_server)"]
        VlRecBackend["vl_rec_backend<br/>(mlx-vlm-server/vllm/fastdeploy)"]
    end
    
    subgraph "Backend_Execution"
        VLLM["vLLM_Backend<br/>(Intel/AMD/Ascend)"]
        FD["FastDeploy_Backend<br/>(XPU/MetaX/Iluvatar)"]
        MLX["MLX_VLM_Backend<br/>(Apple_Silicon)"]
        PaddleNative["Paddle_Native_Inference<br/>(NPU/XPU/DCU)"]
    end
    
    CLI --> GenaiServer
    PY --> Predictor
    Predictor --> VlRecBackend
    GenaiServer --> FD
    GenaiServer --> VLLM
    Predictor --> PaddleNative
    VlRecBackend --> MLX
```
Sources: [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:50-53](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md:129-130](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:128-129]()

## Accelerator Specifics

### Huawei Ascend NPU
- **Hardware & Environment**: Optimized for Ascend 910B with CANN 8.0.0 operator library [docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md:7-11]().
- **Installation**: Requires installing CPU PaddlePaddle followed by `paddle-custom-npu` wheels [docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md:31-34]().
- **Environment Flags**: Training and fine-tuning require specific flags such as `export FLAGS_npu_storage_format=0` and `export FLAGS_npu_jit_compile=0` [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:84-89]().

Sources: [docs/version3.x/other_devices_support/paddlepaddle_install_NPU.en.md:7-11](), [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:84-89]()

### Kunlunxin XPU
- **Hardware & Environment**: Targets R200/R300 chips with pre-installed Kunlun basic runtime environment library (XRE) [docs/version3.x/other_devices_support/paddlepaddle_install_XPU.en.md:5-7]().
- **Installation**: Uses dedicated Python 3.10 XPU wheel packages (`paddlepaddle_xpu`) [docs/version3.x/other_devices_support/paddlepaddle_install_XPU.en.md:27-33]().
- **Fine-tuning Configs**: Utilizes environment overrides like `export BKCL_FORCE_SYNC=1` and `export XPU_BLACK_LIST=pad3d,pad3d_grad` [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:98-101]().

Sources: [docs/version3.x/other_devices_support/paddlepaddle_install_XPU.en.md:5-7](), [docs/version3.x/other_devices_support/multi_devices_use_guide.en.md:98-101]()

### AMD GPU & Intel Arc GPU
- **AMD GPU**: Verified on MI300X using official Docker images (`ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddleocr-vl:latest-amd-gpu`) and `vLLM` backend services [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md:12-12](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md:54-55]().
- **Intel Arc GPU**: Verified on Intel Arc B60 Pro using dedicated Intel GPU containers (`latest-intel-gpu`) with vLLM acceleration [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:12-12](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:54-55]().

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md:12-12](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:12-12]()

## Backend Selection Logic

Title: "Pipeline Backend and Hardware Mapping"
```mermaid
graph LR
    subgraph "Pipeline_Configuration"
        Backend["--vl_rec_backend"]
        DeviceFlag["--device"]
    end

    subgraph "Backend_Providers"
        MLX_P["MLX_VLM<br/>(Apple_Silicon)"]
        VLLM_P["vLLM<br/>(Intel_/_AMD_/_Ascend)"]
        FD_P["FastDeploy<br/>(XPU_/_MetaX_/_Iluvatar)"]
        Native["Paddle_Native"]
    end

    Backend == "mlx-vlm-server" --> MLX_P
    Backend == "vllm" --> VLLM_P
    Backend == "fastdeploy" --> FD_P
    DeviceFlag == "npu" --> Native
    DeviceFlag == "xpu" --> Native
    DeviceFlag == "metax_gpu" --> Native
```
Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:107-109](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md:129-130](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:128-129]()

## Platform-Specific Configurations

### TIPC Script Adaptations
Test Inference and Performance Check (TIPC) scripts configure training and inference environments for alternative devices. For instance, `test_tipc/test_train_inference_python_npu.sh` substitutes `use_gpu` with `use_npu` in configuration files and adapts execution arguments [test_tipc/test_train_inference_python_npu.sh:28-62](). Similarly, `test_tipc/test_train_inference_python_xpu.sh` maps configurations to `use_xpu` [test_tipc/test_train_inference_python_xpu.sh:28-61]().

### Docker Deployment Patterns
PaddleOCR provides specialized Docker images to handle hardware-specific dependencies and driver mounts.

| Hardware | Image Repository (VLM Server) | Key Flags/Mounts |
| :--- | :--- | :--- |
| **Kunlunxin XPU** | `paddleocr-genai-fastdeploy-server:latest-kunlunxin-xpu` | `--privileged`, `--shm-size 64g` [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md:123-125]() |
| **MetaX GPU** | `paddleocr-genai-fastdeploy-server:latest-metax-gpu` | `--device /dev/dri`, `--device /dev/mxcd` [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md:120-125]() |
| **Huawei NPU** | `paddleocr-genai-vllm-server:latest-huawei-npu` | `-v /usr/local/Ascend/driver`, `--privileged` [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md:120-128]() |
| **Intel Arc GPU** | `paddleocr-genai-vllm-server:latest-intel-gpu` | `--device /dev:/dev`, `--shm-size 64g` [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:117-123]() |
| **AMD GPU** | `paddleocr-genai-vllm-server:latest-amd-gpu` | `--device /dev:/dev`, `--shm-size 64g` [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md:117-123]() |

Sources: [test_tipc/test_train_inference_python_npu.sh:28-62](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Intel-Arc-GPU.en.md:117-123](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-AMD-GPU.en.md:117-123]()

---

# Page: CPU Optimization

# CPU Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md](docs/version3.x/inference_deployment/local_inference/inference_engine.en.md)
- [docs/version3.x/inference_deployment/local_inference/inference_engine.md](docs/version3.x/inference_deployment/local_inference/inference_engine.md)
- [tools/infer/predict_cls.py](tools/infer/predict_cls.py)
- [tools/infer/predict_det.py](tools/infer/predict_det.py)
- [tools/infer/predict_rec.py](tools/infer/predict_rec.py)
- [tools/infer/predict_system.py](tools/infer/predict_system.py)
- [tools/infer/utility.py](tools/infer/utility.py)

</details>



## Purpose and Scope
This page documents CPU-specific performance optimizations in PaddleOCR, including MKL-DNN (OneDNN) integration, OpenMP threading configuration, cache management, and CPU performance tuning.

## Overview

PaddleOCR provides comprehensive CPU optimization support through multiple strategies:

1. **MKL-DNN/OneDNN Integration**: Integration with Intel's Deep Neural Network Library for optimized CPU inference [tools/infer/utility.py:391]().
2. **Thread Pool Management**: Configurable CPU thread allocation for parallel computation using OpenMP [tools/infer/utility.py:134]().
3. **MKLDNN Cache**: Memory optimization to reduce overhead from dynamic shapes by caching operator kernels [tools/infer/utility.py:390]().
4. **Memory Strategy**: Efficient memory allocation using environment flags like `FLAGS_allocator_strategy` [tools/infer/predict_det.py:21]().
5. **Multi-process Inference**: Parallelizing inference across multiple CPU processes to increase throughput [tools/infer/utility.py:149-151]().
6. **Multi-Hardware Support**: Beyond standard x86/ARM CPUs, PaddleOCR supports specialized hardware like Huawei Ascend NPU and Kunlun XPU, which often require specific CPU-side environment variable tuning for optimal interaction [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:83-97]().

Sources: [tools/infer/utility.py:133-134](), [tools/infer/utility.py:390-391](), [tools/infer/predict_det.py:21](), [tools/infer/utility.py:149-151](), [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:83-97]()

## CPU Inference Configuration Flow

The following diagram illustrates how CPU-specific flags from the CLI or API are translated into internal `paddle.inference.Config` settings within the `create_predictor` utility, bridging natural language configurations to explicit code entities.

**Title: CPU Predictor Configuration Pipeline**
```mermaid
graph TB
    subgraph "Inference Entry Points"
        EntryCLI --> ParseArgs
        EntryAPI --> ParseArgs
        EntryScript --> ParseArgs
    end
    
    subgraph "Configuration Layer"
        ParseArgs --> InitArgs
        InitArgs --> ThreadsParam
        InitArgs --> MKLDNNParam
    end
    
    subgraph "Predictor Creation"
        ThreadsParam --> CreatePred
        MKLDNNParam --> CreatePred
        CreatePred --> InfConfig
        InfConfig --> GPUCheck
    end
    
    subgraph "CPU-Specific Configuration"
        GPUCheck -- "use_gpu=False" --> DisableGPU
        DisableGPU --> EnableMKLDNN
        EnableMKLDNN --> SetCache
        EnableMKLDNN --> EnableBF16
        SetCache --> SetThreads
        EnableBF16 --> SetThreads
    end
    
    subgraph "Optimization Passes"
        SetThreads --> MemOptim
        MemOptim --> GLog
        GLog --> DelPass
        DelPass --> IROptim
    end
    
    subgraph "Predictor Instance"
        IROptim --> FinalPred
        FinalPred --> InputH
        FinalPred --> OutputT
    end

    EntryCLI["CLI: paddleocr command"]
    EntryAPI["Python API: PaddleOCR()"]
    EntryScript["Direct Inference Scripts tools/infer/predict_system.py:185"]
    ParseArgs["utility.parse_args() tools/infer/predict_system.py:241"]
    InitArgs["init_args() tools/infer/utility.py:38"]
    ThreadsParam["--cpu_threads=10 tools/infer/utility.py:134"]
    MKLDNNParam["--enable_mkldnn=None tools/infer/utility.py:133"]
    CreatePred["utility.create_predictor() tools/infer/predict_det.py:153"]
    InfConfig["paddle.inference.Config tools/infer/utility.py:263"]
    GPUCheck["use_gpu check tools/infer/utility.py:275"]
    DisableGPU["config.disable_gpu() tools/infer/utility.py:386"]
    EnableMKLDNN["config.enable_mkldnn() tools/infer/utility.py:391"]
    SetCache["config.set_mkldnn_cache_capacity(10) tools/infer/utility.py:390"]
    SetThreads["config.set_cpu_math_library_num_threads() tools/infer/utility.py:399"]
    EnableBF16["config.enable_mkldnn_bfloat16() tools/infer/utility.py:393"]
    MemOptim["config.enable_memory_optim() tools/infer/utility.py:410"]
    GLog["config.disable_glog_info() tools/infer/utility.py:411"]
    DelPass["config.delete_pass() tools/infer/utility.py:413"]
    IROptim["config.switch_ir_optim(True) tools/infer/utility.py:422"]
    FinalPred["paddle.inference.create_predictor() tools/infer/utility.py:425"]
    InputH["predictor.get_input_handle() tools/infer/utility.py:433"]
    OutputT["get_output_tensors() tools/infer/utility.py:434"]
```

Sources: [tools/infer/utility.py:38-169](), [tools/infer/utility.py:177-435](), [tools/infer/predict_system.py:185-241]()

## MKL-DNN/OneDNN Acceleration

### Overview
MKL-DNN (OneDNN) is Intel's performance library for deep learning. PaddleOCR integrates MKL-DNN to accelerate CPU inference through optimized implementations of common operators like convolutions and matrix multiplications [tools/infer/utility.py:391]().

### Configuration Parameters
These parameters are initialized in `init_args()` [tools/infer/utility.py:38-169]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--enable_mkldnn` | bool | `None` | Enable MKL-DNN acceleration. `None` means auto-detect [tools/infer/utility.py:133](). |
| `--precision` | str | `"fp32"` | Precision mode: `"fp32"` or `"fp16"` (BFloat16 on CPU) [tools/infer/utility.py:55](). |
| `--cpu_threads` | int | `10` | Number of CPU threads for math library [tools/infer/utility.py:134](). |

Sources: [tools/infer/utility.py:38-169](), [tools/infer/utility.py:55](), [tools/infer/utility.py:133-134]()

### MKL-DNN Enablement Logic
The logic for applying these settings resides in `create_predictor()` [tools/infer/utility.py:387-396]():

**Title: MKL-DNN Activation Logic Flow**
```mermaid
graph TB
    Start --> IsNone
    IsNone -- "No" --> IsTrue
    IsNone -- "Yes" --> SkipMKLDNN
    
    IsTrue -- "Yes" --> SetCache
    IsTrue -- "No" --> DisableMKLDNN
    
    SetCache --> EnableMKL
    EnableMKL --> CheckPrecision
    
    CheckPrecision -- "Yes" --> EnableBF16
    CheckPrecision -- "No" --> SkipMKLDNN
    EnableBF16 --> SkipMKLDNN

    Start["Check args.enable_mkldnn tools/infer/utility.py:387"]
    IsNone{"enable_mkldnn is None?"}
    IsTrue{"enable_mkldnn is True?"}
    SkipMKLDNN["No MKLDNN configuration"]
    SetCache["config.set_mkldnn_cache_capacity(10) tools/infer/utility.py:390"]
    DisableMKLDNN["config.disable_mkldnn() tools/infer/utility.py:396"]
    EnableMKL["config.enable_mkldnn() tools/infer/utility.py:391"]
    CheckPrecision{"precision == 'fp16'?"}
    EnableBF16["config.enable_mkldnn_bfloat16() tools/infer/utility.py:393"]
```

Sources: [tools/infer/utility.py:387-396]()

### MKLDNN Cache Management
Because OCR involves dynamic input shapes (e.g., text lines of varying lengths), MKLDNN can suffer from memory overhead if it creates new kernels for every shape. PaddleOCR mitigates this by setting a cache capacity in `create_predictor` [tools/infer/utility.py:390]():

```python
# Cache 10 different shapes for mkldnn to avoid memory leak
config.set_mkldnn_cache_capacity(10)
```

Additionally, via `engine_config` under the `paddle_static` execution engine, users can explicitly configure `mkldnn_cache_capacity` [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:97]().

Sources: [tools/infer/utility.py:389-390](), [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:97]()

## Threading and Build Configuration

### OpenMP and Math Libraries
PaddleOCR utilizes OpenMP for parallelization when MKL is enabled. The number of threads used for the math library (MKL, OpenMP) is configured via `config.set_cpu_math_library_num_threads()` in Python [tools/infer/utility.py:399]().

### Thread Pool Management
* **Default**: 10 threads [tools/infer/utility.py:134]().
* **Behavior**: If the `cpu_threads` attribute is missing from the arguments, it defaults to 10 in `create_predictor` [tools/infer/utility.py:401-402]().
* **Special Case (ARM/NPU)**: On ARM-based NPU systems, `LD_PRELOAD` is often used to resolve `libgomp` memory allocation errors [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:83-97]().

Sources: [tools/infer/utility.py:134](), [tools/infer/utility.py:398-402](), [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:83-97]()

## Performance Tuning Guidelines

To maximize CPU performance:
1. **Enable MKL-DNN**: Always set `--enable_mkldnn True` on Intel hardware [tools/infer/utility.py:133]().
2. **Thread Alignment**: Match `--cpu_threads` to the number of physical cores for best performance [tools/infer/utility.py:134]().
3. **Precision**: Use `--precision fp32` for maximum accuracy, or `fp16` (BFloat16) on supported Intel CPUs for speed [tools/infer/utility.py:393]().
4. **Memory Strategy**: Ensure `FLAGS_allocator_strategy=auto_growth` is set (default in inference scripts) to manage memory efficiently [tools/infer/predict_det.py:21](), [tools/infer/predict_rec.py:22](), [tools/infer/predict_cls.py:21]().
5. **Multi-process Inference**: For high-throughput scenarios, use `--use_mp True` to distribute tasks across multiple processes [tools/infer/utility.py:149-151]().
6. **Environment Variables**: For specific hardware like NPU or XPU, set appropriate storage and jit flags to prevent CPU-side bottlenecks during hardware orchestration [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:83-97]().

Sources: [tools/infer/utility.py:55](), [tools/infer/utility.py:133-134](), [tools/infer/utility.py:149-151](), [tools/infer/predict_det.py:21](), [tools/infer/predict_rec.py:22](), [tools/infer/predict_cls.py:21](), [docs/version3.x/inference_deployment/local_inference/inference_engine.en.md:83-97]()

---

# Page: Apple Silicon Optimization

# Apple Silicon Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Huawei-Ascend-NPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Hygon-DCU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Iluvatar-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-Kunlunxin-XPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-MetaX-GPU.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md](docs/version3.x/pipeline_usage/PaddleOCR-VL-NVIDIA-Blackwell.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md](docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md)
- [docs/version3.x/pipeline_usage/PaddleOCR-VL.md](docs/version3.x/pipeline_usage/PaddleOCR-VL.md)

</details>



This document describes PaddleOCR's support for Apple Silicon processors (M1/M2/M3/M4) and the optimizations available for these platforms. Apple Silicon support in PaddleOCR is specifically designed for PaddleOCR-VL inference using the MLX framework for Metal GPU acceleration.

**Scope**: This page covers Apple Silicon-specific deployment for M-series processors. For general CPU optimization (including x86/ARM architectures), see section 8.3. For NVIDIA GPU acceleration, see section 8.1.

**Key Distinction**: Apple Silicon support in PaddleOCR is currently focused on the PaddleOCR-VL pipeline. Traditional OCR pipelines (PP-OCRv5, PP-StructureV3) typically run in CPU mode without native Metal acceleration in the base PaddlePaddle framework.

## Supported Hardware

PaddleOCR-VL has been verified on the following Apple Silicon chips:

| Chip | Architecture | Verification Status |
|------|--------------|---------------------|
| Apple M1 | ARM64 (5nm) | Community testing invited |
| Apple M2 | ARM64 (5nm) | Community testing invited |
| Apple M3 | ARM64 (3nm) | Community testing invited |
| Apple M4 | ARM64 (3nm) | Officially verified |

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:12-19]()

## Backend Architecture

### Inference Backend Stack

The PaddleOCR-VL pipeline on Apple Silicon utilizes a split-backend strategy. While layout detection remains on the PaddlePaddle CPU backend, the Vision-Language Model (VLM) component can be offloaded to the `MLX-VLM` backend for hardware acceleration.

**PaddleOCR-VL Backend Architecture**
```mermaid
graph TB
    subgraph "User_Layer"
        CLI["paddleocr doc_parser<br/>--device cpu"]
        API["PaddleOCRVL()<br/>device='cpu'"]
    end
    
    subgraph "PaddleOCR_Pipeline_Layer"
        Pipeline["PaddleOCRVL Pipeline"]
        LayoutDet["Layout Detection<br/>PaddlePaddle Inference"]
        VLMRec["VLM Recognition Module"]
    end
    
    subgraph "Backend_Selection"
        PaddleBackend["PaddlePaddle Backend<br/>Default, CPU-only"]
        MLXBackend["MLX-VLM Backend<br/>vl_rec_backend='mlx-vlm-server'"]
    end
    
    subgraph "Execution_Layer"
        PPCPUInf["PaddlePaddle CPU Inference<br/>ARM64 optimized"]
        MLXServer["mlx_vlm.server<br/>Metal GPU acceleration"]
        MetalGPU["Metal Performance Shaders<br/>Apple GPU"]
    end
    
    CLI --> Pipeline
    API --> Pipeline
    Pipeline --> LayoutDet
    Pipeline --> VLMRec
    
    LayoutDet --> PPCPUInf
    
    VLMRec --> PaddleBackend
    VLMRec --> MLXBackend
    
    PaddleBackend --> PPCPUInf
    MLXBackend --> MLXServer
    MLXServer --> MetalGPU
```
Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:67-92](), [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:44-58]()

**Backend Selection Logic**:
- **Layout Detection**: Always uses PaddlePaddle CPU inference (no Metal acceleration support for these specific models).
- **VLM Inference**: Supports two primary backends on Apple Silicon:
  - `PaddlePaddle`: Standard CPU inference via the base framework. [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:48-48]()
  - `mlx-vlm-server`: MLX framework integration with Metal GPU acceleration. [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:53-53](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:107-107]()

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:67-92](), [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:44-58]()

### Device Configuration Mapping

Users configure the Apple Silicon acceleration through specific command-line arguments or Python parameters that map to the underlying MLX service.

**CLI to Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI_Arguments"
        DeviceArg["--device cpu"]
        BackendArg["--vl_rec_backend mlx-vlm-server"]
        ServerURL["--vl_rec_server_url http://localhost:8111/"]
        ModelName["--vl_rec_api_model_name PaddlePaddle/PaddleOCR-VL-1.6"]
    end
    
    subgraph "Python_API_Parameters"
        DeviceParam["device='cpu'"]
        BackendParam["vl_rec_backend='mlx-vlm-server'"]
        ServerParam["vl_rec_server_url='http://localhost:8111/'"]
        ModelParam["vl_rec_api_model_name='...'"]
    end
    
    subgraph "Runtime_Configuration"
        CPUDevice["CPU Device<br/>ARM64 execution"]
        MLXService["MLX-VLM Service<br/>Port 8111"]
        HFRepo["HuggingFace Model Repo<br/>or local weights path"]
    end
    
    DeviceArg -.-> DeviceParam
    BackendArg -.-> BackendParam
    ServerURL -.-> ServerParam
    ModelName -.-> ModelParam
    
    DeviceParam --> CPUDevice
    BackendParam --> MLXService
    ServerParam --> MLXService
    ModelParam --> HFRepo
```
Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:100-110](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:112-122]()

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:100-110](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:112-122]()

## MLX-VLM Framework Integration

### MLX-VLM Overview

MLX-VLM is an Apple-native Machine Learning framework optimized for Apple Silicon, providing efficient Vision-Language Model inference through Metal GPU acceleration. PaddleOCR integrates MLX-VLM as an optional backend for the PaddleOCR-VL inference step.

**Key Characteristics**:
- **Metal Acceleration**: Uses Metal Performance Shaders for GPU-bound operations.
- **Unified Memory**: Leverages Apple's unified memory architecture to reduce data copying between CPU and GPU.
- **Version Requirement**: Requires `mlx-vlm>=0.3.11`. [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:84-88]()

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:67-74](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:82-88]()

### MLX-VLM Service Architecture

The integration follows a client-server model where the MLX runtime runs as a standalone service.

**MLX-VLM Communication Flow**
```mermaid
graph TB
    subgraph "MLX-VLM_Server_Process"
        ServerCmd["mlx_vlm.server<br/>--port 8111"]
        MLXRuntime["MLX Runtime"]
        ModelLoader["Model Loader<br/>HuggingFace format"]
        Inference["Inference Engine<br/>Metal-accelerated"]
    end
    
    subgraph "PaddleOCR_Client_Process"
        VLRecModule["VLMRecognition Module"]
        HTTPClient["HTTP Client<br/>requests library"]
        RequestQueue["Request Queue"]
    end
    
    subgraph "Model_Weights"
        HFModels["HuggingFace Repository<br/>PaddlePaddle/PaddleOCR-VL-1.6"]
        LocalWeights["Local Model Directory"]
    end
    
    subgraph "Metal_GPU_Stack"
        MetalAPI["Metal API"]
        MPShaders["Metal Performance Shaders"]
    end
    
    ServerCmd --> MLXRuntime
    MLXRuntime --> ModelLoader
    ModelLoader --> HFModels
    ModelLoader --> LocalWeights
    ModelLoader --> Inference
    
    VLRecModule --> HTTPClient
    HTTPClient --> RequestQueue
    RequestQueue -->|"HTTP POST"| ServerCmd
    
    Inference --> MetalAPI
    MetalAPI --> MPShaders
```
Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:90-94](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:100-111]()

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:90-94](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:100-111]()

## Environment Setup

### Installation Procedure

**1. Create Virtual Environment** [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:45-52]()
```bash
# Create a virtual environment
python -m venv .venv_paddleocr
# Activate the environment
source .venv_paddleocr/bin/activate
```

**2. Install PaddlePaddle (CPU version)**
Apple Silicon chips currently use the CPU-only build of PaddlePaddle for the main pipeline logic. [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:57-57]()
```bash
python -m pip install paddlepaddle==3.2.1 -i https://www.paddlepaddle.org.cn/packages/stable/cpu/
```

**3. Install PaddleOCR with Document Parser Support** [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:58-58]()
```bash
python -m pip install -U "paddleocr[doc-parser]"
```

**4. Install MLX-VLM Framework** [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:84-88]()
```bash
python -m pip install "mlx-vlm>=0.3.11"
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:43-61](), [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:82-88]()

## Deployment Configurations

### Configuration 1: CPU-Only Mode (Default)
In this mode, both layout detection and VLM inference run on the CPU using the PaddlePaddle framework.

**Usage Pattern**:
```python
from paddleocr import PaddleOCRVL

# device="cpu" is default on Apple Silicon
pipeline = PaddleOCRVL(device="cpu")
output = pipeline.predict("./document.png")
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:48-48]()

### Configuration 2: MLX-VLM Accelerated Mode
This mode offloads the heavy VLM inference to the MLX-VLM server, which utilizes the Apple GPU via Metal.

**Server Startup**: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:90-94]()
```bash
mlx_vlm.server --port 8111
```

**Python API Integration**: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:112-122]()
```python
pipeline = PaddleOCRVL(
    vl_rec_backend="mlx-vlm-server", 
    vl_rec_server_url="http://localhost:8111/",
    vl_rec_api_model_name="PaddlePaddle/PaddleOCR-VL-1.6",
)
```

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:67-122]()

## Performance Tuning

### Optimization Strategies

1. **Backend Selection**:
   - `vl_rec_backend`: Set to `mlx-vlm-server` to enable Metal acceleration. [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:107-107]()
   - `vl_rec_server_url`: Points to the local or remote MLX-VLM server address. [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:108-108]()
   - `vl_rec_api_model_name`: Specifies the HuggingFace repo ID (e.g., `PaddlePaddle/PaddleOCR-VL-1.6`) or a local path to model weights on the server side. [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:109-109]()

2. **Unified Memory Management**:
   Since Apple Silicon uses unified memory, ensure your device has sufficient RAM (8GB minimum, 16GB+ recommended) for the PaddleOCR-VL-1.6 model to avoid swap performance degradation.

3. **Manual Deployment**:
   Currently, Docker Compose deployment is not directly supported for Apple Silicon. Production deployment requires manual setup of the environment and services as described in the manual deployment section. [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:130-135]()

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:124-147]()

## Limitations and Workarounds

### Current Limitations

- **Pipeline Support**: Metal acceleration via MLX-VLM is currently limited to the PaddleOCR-VL pipeline. Standard OCR (PP-OCRv5) does not yet have a native MLX backend. [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:53-58]()
- **Docker Support**: Official Docker images for Apple Silicon are not provided; local virtual environment installation is required. [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:38-41]()
- **Layout Detection**: Remains CPU-bound in the current implementation, which may be a bottleneck for page-heavy document parsing.

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:130-135](), [docs/version3.x/pipeline_usage/PaddleOCR-VL.en.md:46-59]()

### Workarounds

For high-throughput requirements on Apple Silicon:
1. **Model Fine-Tuning**: If accuracy on specific documents is insufficient, follow the standard PaddleOCR-VL fine-tuning guide. [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:149-151]()
2. **Manual Service Deployment**: Reference the manual deployment instructions in the main PaddleOCR-VL tutorial to set up a robust production environment. [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:137-139]()

Sources: [docs/version3.x/pipeline_usage/PaddleOCR-VL-Apple-Silicon.en.md:128-151]()

---

# Page: Legacy Systems Reference

# Legacy Systems Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppocr/utils/dict/table_dict.txt](ppocr/utils/dict/table_dict.txt)
- [ppstructure/README.md](ppstructure/README.md)
- [ppstructure/table/README.md](ppstructure/table/README.md)
- [ppstructure/table/README_ch.md](ppstructure/table/README_ch.md)
- [ppstructure/table/convert_label2html.py](ppstructure/table/convert_label2html.py)
- [ppstructure/table/eval_table.py](ppstructure/table/eval_table.py)
- [ppstructure/table/matcher.py](ppstructure/table/matcher.py)
- [ppstructure/table/predict_structure.py](ppstructure/table/predict_structure.py)
- [ppstructure/table/predict_table.py](ppstructure/table/predict_table.py)
- [ppstructure/table/table_master_match.py](ppstructure/table/table_master_match.py)

</details>



This document provides reference documentation for deprecated PaddleOCR systems that are no longer actively maintained. These systems are documented here to support users maintaining existing deployments and planning migrations to current versions.

**Scope**: This section covers legacy systems including PP-StructureV2 (document parsing), PP-OCRv3 and earlier model versions (v1, v2), and deprecated KIE (Key Information Extraction) capabilities. For current systems, see [PP-OCRv5 and PP-OCRv6 Universal Text Recognition](#2.1), [PP-StructureV3 Document Parsing](#2.3), and [PP-ChatOCRv4 Intelligent Document Understanding](#2.4).

**Maintenance Status**: All legacy systems documented in this section will be removed from the repository at an appropriate time. Users are strongly encouraged to migrate to PaddleOCR 3.x. No bug fixes, updates, or new features will be provided for deprecated systems. 

**Navigation**: This page provides a high-level overview of deprecated systems. Detailed documentation is available in the child subsections:
- [PP-StructureV2 Overview and Deprecation](#9.1) — Second-generation document parsing system architecture, deprecation status, and migration path.
- [PP-StructureV2 Table Recognition Pipeline](#9.2) — Legacy table pipeline (DB + CRNN + SLANet), evaluation metrics, and comparison.
- [Legacy Algorithm Reference](#9.3) — Legacy detection, recognition, and table algorithms and their configuration parameters.

Sources: [ppstructure/README.md:4-16]()

## System Deprecation Timeline

The following timeline illustrates the evolution of PaddleOCR systems from early releases to current architectures, highlighting deprecation milestones.

**PaddleOCR System Evolution and Deprecation**
```mermaid
timeline
    title "PaddleOCR System Evolution and Deprecation"
    section "2020-2021"
        "PP-OCR v1" : "Released 2020"
        "PP-OCR v2" : "Released 2021 : Now deprecated"
    section "2021-2022"
        "PP-Structure v1" : "Released 2021"
        "PP-OCR v3" : "Released 2022 : Now deprecated"
        "PP-Structure v2" : "Released 2022 : Now deprecated"
    section "2023"
        "PP-OCR v4" : "Released 2023 : Legacy support"
    section "2024-2025"
        "PP-OCR v5" : "Released 2024 : Current"
        "PP-Structure v3" : "Released 2024 : Current"
        "PP-ChatOCR v4" : "Released 2024 : Current"
        "PaddleOCR-VL" : "Released 2024 : Current"
```

**Deprecation Status Summary**:
- **Actively Deprecated**: PP-StructureV2, PP-OCRv3, PP-OCRv2, PP-OCRv1, V2 KIE system. [ppstructure/README.md:4-16]()
- **Legacy Support**: PP-OCRv4 (maintenance mode).
- **Current**: PP-OCRv5, PP-StructureV3, PP-ChatOCRv4, PaddleOCR-VL.

Sources: [ppstructure/README.md:2-16]()

## PP-StructureV2 Overview and Deprecation

PP-StructureV2 was the second generation of PaddleOCR's document analysis system. It introduced a modular pipeline for layout analysis, table recognition, and Key Information Extraction (KIE).

**Maintenance Notice**: Maintenance for PP-StructureV2 and its associated KIE capabilities has been discontinued. Users are urged to migrate to **PP-StructureV3** for document parsing and **PP-ChatOCRv4** for KIE. [ppstructure/README.md:4-8](), [ppstructure/README.md:12-16]()

For details on architecture and migration, see [PP-StructureV2 Overview and Deprecation](#9.1).

Sources: [ppstructure/README.md:2-16]()

## PP-StructureV2 Table Recognition Pipeline

The legacy table recognition pipeline in PP-StructureV2 combines text detection, text recognition, and structure extraction modules to convert table images into structured HTML or Excel formats [ppstructure/table/README.md:15-29]().

**Pipeline Architecture**:
1. **Text Detection**: DB model identifies text bounding boxes via `TextDetector` [ppstructure/table/README.md:17-17](), [ppstructure/table/predict_table.py:67-71]().
2. **Text Recognition**: CRNN model recognizes text within detected coordinates via `TextRecognizer` [ppstructure/table/README.md:18-18](), [ppstructure/table/predict_table.py:72-76]().
3. **Structure Prediction**: `SLANet` predicts the table structure and cell coordinates via `TableStructurer` [ppstructure/table/README.md:19-19](), [ppstructure/table/predict_structure.py:71-91]().
4. **Result Merging**: Text and structure are combined via `TableMatch` to generate HTML and Excel outputs [ppstructure/table/README.md:27-28](), [ppstructure/table/predict_table.py:109-112]().

**Table Recognition Pipeline and Code Entities**
```mermaid
graph TD
    Input["Image Input"] --> TableSystem["ppstructure/predict_system.py<br/>StructureSystem"]
    
    subgraph "Table Pipeline Components"
        TableSystem --> TableSys["ppstructure/table/predict_table.py<br/>TableSystem"]
        TableSys --> DB["tools/infer/predict_det.py<br/>TextDetector"]
        TableSys --> CRNN["tools/infer/predict_rec.py<br/>TextRecognizer"]
        TableSys --> SLANet["ppstructure/table/predict_structure.py<br/>TableStructurer"]
    end
    
    DB --> Match["ppstructure/table/matcher.py<br/>TableMatch"]
    CRNN --> Match
    SLANet --> Match
    
    Match --> HTML["HTML Output"]
    Match --> Excel["to_excel()<br/>tablepyxl.document_to_xl"]
```

For details, see [PP-StructureV2 Table Recognition Pipeline](#9.2).

Sources: [ppstructure/table/README.md:15-29](), [ppstructure/table/predict_table.py:58-115](), [ppstructure/table/predict_table.py:150-153](), [ppstructure/table/predict_structure.py:71-117]()

## Legacy Algorithm Reference

This section references algorithms used in older versions of PaddleOCR, including legacy detection models (DB, EAST, SAST, PSE, FCE, PGNet) and recognition models (CRNN, SAR, SRN, SVTR, ABINet).

### Table Recognition Performance Reference
| Algorithm | Task | Accuracy (PubTabNet) | TEDS |
| :--- | :--- | :--- | :--- |
| **SLANet** | Structure + Cell Coords | 76.31% | 95.89% |
| **TableRec-RARE** | Structure + Cell Coords | 71.73% | 93.88% |
| **EDD** | Structure Recognition | - | 88.30% |

Sources: [ppstructure/table/README.md:33-43]()

### Legacy Parameter Mapping

**Legacy System CLI Parameter Mapping**
```mermaid
graph LR
    subgraph "CLI Arguments (ppstructure/utility.py)"
        DetModel["--det_model_dir"]
        RecModel["--rec_model_dir"]
        TableModel["--table_model_dir"]
        TableDict["--table_char_dict_path"]
        MergeSpan["--merge_no_span_structure"]
        Recovery["--recovery"]
    end
    
    subgraph "Code Implementation"
        StructureSystem["ppstructure/predict_system.py<br/>StructureSystem"]
        TableSystem["ppstructure/table/predict_table.py<br/>TableSystem"]
        SLANet["TableStructurer<br/>(Legacy Default)"]
    end
    
    DetModel --> StructureSystem
    RecModel --> StructureSystem
    TableModel --> TableSystem
    TableDict --> TableSystem
    MergeSpan --> SLANet
    Recovery --> StructureSystem
```

**Legacy Usage Example (Table Recognition)**:
Users maintaining legacy systems typically run inference via `predict_table.py`:
```python
# [ppstructure/table/README.md:73-82]()
python3 table/predict_table.py \
    --det_model_dir=inference/PP-OCRv3_mobile_det_infer \
    --rec_model_dir=inference/ch_PP-OCRv3_rec_infer  \
    --table_model_dir=inference/ch_ppstructure_mobile_v2.0_SLANet_infer \
    --rec_char_dict_path=../ppocr/utils/ppocr_keys_v1.txt \
    --table_char_dict_path=../ppocr/utils/dict/table_structure_dict_ch.txt \
    --image_dir=docs/table/table.jpg \
    --output=../output/table
```

For details, see [Legacy Algorithm Reference](#9.3).

Sources: [ppstructure/table/README.md:73-82](), [ppstructure/table/README.md:88-91](), [ppstructure/utility.py:34-42](), [ppstructure/predict_system.py:44-96]()

---

# Page: PP-StructureV2 Overview and Deprecation

# PP-StructureV2 Overview and Deprecation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ppocr/postprocess/picodet_postprocess.py](ppocr/postprocess/picodet_postprocess.py)
- [ppstructure/layout/README.md](ppstructure/layout/README.md)
- [ppstructure/layout/README_ch.md](ppstructure/layout/README_ch.md)
- [ppstructure/layout/predict_layout.py](ppstructure/layout/predict_layout.py)
- [ppstructure/predict_system.py](ppstructure/predict_system.py)
- [ppstructure/recovery/README.md](ppstructure/recovery/README.md)
- [ppstructure/recovery/README_ch.md](ppstructure/recovery/README_ch.md)
- [ppstructure/recovery/recovery_to_doc.py](ppstructure/recovery/recovery_to_doc.py)
- [ppstructure/recovery/recovery_to_markdown.py](ppstructure/recovery/recovery_to_markdown.py)
- [ppstructure/recovery/requirements.txt](ppstructure/recovery/requirements.txt)
- [ppstructure/recovery/table_process.py](ppstructure/recovery/table_process.py)
- [ppstructure/utility.py](ppstructure/utility.py)

</details>



This document provides a technical overview of PP-StructureV2, the second-generation document structure analysis system in PaddleOCR. PP-StructureV2 is now **deprecated and scheduled for removal**, having been superseded by PP-StructureV3. This page serves as a technical reference for maintaining existing legacy deployments and provides a structured migration path to current PaddleOCR document parsing engines.

For current document parsing capabilities, refer to **PP-StructureV3 Document Parsing (Section 2.3)**. For intelligent key information extraction, refer to **PP-ChatOCRv4 Intelligent Document Understanding (Section 2.4)**.

---

## System Overview and Deprecation Status

PP-StructureV2 is the legacy document structure analysis pipeline introduced in PaddleOCR to handle layout analysis, table recognition, formula recognition, and information extraction. All code and documentation contained within the `ppstructure/` directory reflects PP-StructureV2 architecture and is officially deprecated [ppstructure/README.md:4-16](). Maintenance has been discontinued in favor of modern PaddleX-integrated architectures [ppstructure/README.md:4-12]().

### Deprecation Timeline

```mermaid
gantt
    title "PP-Structure Version Lifecycle"
    dateFormat "YYYY-MM"
    axisFormat "%Y-%m"
    section "V2 Lifecycle"
    "PP-StructureV2 Launch"        :milestone, 2021-06, 0d
    "Active Development"           :done, 2021-06, 2023-06
    "Maintenance Mode"             :done, 2023-06, 2024-06
    "Deprecation Announced"        :crit, milestone, 2024-06, 0d
    "Legacy Support Only"          :active, 2024-06, 2025-06
    "Planned Removal"              :milestone, 2025-06, 0d
    section "V3 Lifecycle"
    "PP-StructureV3 Launch"        :milestone, 2024-06, 0d
    "Current Version"              :active, 2024-06, 2026-12
```
**Diagram: PP-Structure Version Lifecycle Timeline**

Sources: [ppstructure/README.md:4-16]()

### Reasons for Deprecation

| Limitation in V2 | Improvement in V3 / PaddleX |
|------------------|-----------------------------|
| Sequential pipeline processing with compounding latency | Layout-first strategy with optimized execution paths |
| Fixed template Key Information Extraction (KIE) | PP-ChatOCRv4 incorporating Large Language Model (LLM) reasoning |
| Rule-based reading order and layout recovery | Advanced semantic reading order recovery |
| Fragmented standalone module scripts | Unified PaddleX pipeline wrapper integration |

Sources: [ppstructure/README.md:4-9]()

---

## PP-StructureV2 Architecture

### Pipeline Implementation and Data Flow

PP-StructureV2 implements its core execution logic through the `StructureSystem` class defined in `ppstructure/predict_system.py`. It accepts command-line arguments parsed via `init_args()` in `ppstructure/utility.py` and branches into two primary operational modes: `structure` and `kie` [ppstructure/predict_system.py:44-46](), [ppstructure/utility.py:76-82]().

```mermaid
flowchart TD
    A["InputImage"] --> B{"ImageOrientation?"}
    B -- "Yes" --> C["ImageOrientationPredictor (paddleclas.PaddleClas)"]
    B -- "No" --> D{"ModeSelection (args.mode)"}

    C --> D

    subgraph StructureMode ["Structure Mode"]
        D -- "mode=structure" --> E["LayoutPredictor (ppstructure/layout/predict_layout.py)"]
        E --> F["TextSystem (tools/infer/predict_system.py)"]
        E --> G["TableSystem (ppstructure/table/predict_table.py)"]
        E --> H["FormulaSystem (tools/infer/predict_rec.TextRecognizer)"]
    end

    subgraph KIEMode ["KIE Mode"]
        D -- "mode=kie" --> I["SerRePredictor (ppstructure/kie/predict_kie_token_ser_re.py)"]
    end

    F --> J["ResultAggregation"]
    G --> J
    H --> J
    I --> J
    J --> K["OutputResult"]

    subgraph Recovery ["Optional Recovery"]
        K --> L{"RecoveryEnabled? (args.recovery)"}
        L -- "Yes" --> M["RecoveryToDocOrMarkdown (ppstructure/recovery/recovery_to_doc.py)"]
    end
```
**Diagram: PP-StructureV2 Code Entity and Data Flow**

Sources: [ppstructure/predict_system.py:44-96](), [ppstructure/predict_system.py:127-180](), [ppstructure/utility.py:76-82]()

### Core Components and Classes

#### 1. Layout Analysis (`LayoutPredictor`)
Layout segmentation is handled by `LayoutPredictor` [ppstructure/predict_system.py:71-71]() implemented in `ppstructure/layout/predict_layout.py` [ppstructure/layout/predict_layout.py:38-38](). It leverages lightweight detection models derived from `PP-PicoDet` [ppstructure/layout/README.md:24-30]() and decodes bounding boxes via `PicoDetPostProcess` [ppstructure/layout/predict_layout.py:33-33](), [ppocr/postprocess/picodet_postprocess.py:99-116]().
- **English Categories:** Text, Title, List, Table, Figure [ppstructure/layout/README.md:73-74]().
- **Chinese Categories:** Text, Title, Figure, Figure caption, Table, Table caption, Header, Footer, Reference, Equation [ppstructure/layout/README_ch.md:25-26]().

Sources: [ppstructure/layout/README.md:24-30](), [ppstructure/layout/predict_layout.py:38-69](), [ppocr/postprocess/picodet_postprocess.py:99-116]()

#### 2. Table Recognition (`TableSystem`)
The table parsing sub-pipeline relies on `TableSystem` [ppstructure/predict_system.py:76-82]() which coordinates text detection (`TextDetector`), text recognition (`TextRecognizer`), table structure extraction (`TableStructurer`), and spatial matching (`TableMatch`) [ppstructure/table/predict_table.py:58-91](), [ppstructure/table/predict_structure.py:71-91]().

```mermaid
graph TD
    A["InputImage"] --> B["TextDetector (tools/infer/predict_det.TextDetector)"]
    B --> C["SortedTextBoxes (sorted_boxes)"]
    C --> D["TextRecognizer (tools/infer/predict_rec.TextRecognizer)"]
    D --> E["OCRResults (dt_boxes, rec_res)"]

    A --> F["TableStructurer (ppstructure/table/predict_structure.TableStructurer)"]
    F --> G["TableStructureAndCellBBoxes (structure_res)"]

    E & G --> H["TableMatcher (ppstructure/table/matcher.TableMatch)"]
    H --> I["PredictedHTMLTable (pred_html)"]
    I --> J["OutputResult"]
```
**Diagram: PP-StructureV2 Table Recognition Pipeline**

Sources: [ppstructure/table/README.md:15-28](), [ppstructure/table/predict_table.py:58-91](), [ppstructure/table/predict_structure.py:71-91]()

#### 3. Layout Recovery (`recovery`)
The layout recovery system rebuilds parsed elements into editable documents using two distinct paradigms:
- **Standard PDF Parse:** Invokes `pdf2docx` via `PyMuPDF` bindings, triggered by `--use_pdf2docx_api=True` [ppstructure/recovery/README.md:24-24](), [ppstructure/utility.py:126-131]().
- **Image/OCR Parse:** Coordinates layout bounding boxes, OCR text fragments, and table HTML structures via `sorted_layout_boxes` in `ppstructure/recovery/recovery_to_doc.py` and outputs formatted Word (`.docx`) or Markdown (`.md`) files through `convert_info_docx` and `convert_info_markdown` [ppstructure/recovery/recovery_to_doc.py:32-155](), [ppstructure/recovery/recovery_to_markdown.py:129-187]().

Sources: [ppstructure/recovery/README.md:17-34](), [ppstructure/recovery/recovery_to_doc.py:32-155](), [ppstructure/recovery/recovery_to_markdown.py:129-187](), [ppstructure/utility.py:113-131]()

---

## Key Capabilities and Performance

### Table Recognition Performance (PubTabNet Benchmark)

| Method | Accuracy | TEDS Metric | Inference Speed (CPU + MKL) |
| --- | --- | --- | --- |
| EDD | — | 88.30% | — |
| TableRec-RARE | 71.73% | 93.88% | 779 ms |
| **SLANet (V2)** | **76.31%** | **95.89%** | **766 ms** |

Sources: [ppstructure/table/README.md:30-43]()

### Supported Output Formats
- **Excel Tables:** Exported via `to_excel` in `ppstructure/table/predict_table.py` [ppstructure/table/predict_table.py:38-38]().
- **Word Documents (`.docx`):** Managed by `convert_info_docx` using `python-docx` primitives [ppstructure/recovery/recovery_to_doc.py:32-84]().
- **Markdown (`.md`):** Managed by `convert_info_markdown` with special character escaping and paragraph merging logic (`check_merge_method`) [ppstructure/recovery/recovery_to_markdown.py:23-187]().

Sources: [ppstructure/table/predict_table.py:38-38](), [ppstructure/recovery/recovery_to_doc.py:32-84](), [ppstructure/recovery/recovery_to_markdown.py:23-187]()

---

## Migration Guide

### Migration Mapping

```mermaid
flowchart LR
    subgraph LegacyV2 ["Legacy PP-StructureV2"]
        V2_Table["TableSystem (ppstructure/table/predict_table.py)"]
        V2_KIE["SerRePredictor (ppstructure/kie/predict_kie_token_ser_re.py)"]
        V2_Layout["LayoutPredictor (ppstructure/layout/predict_layout.py)"]
    end
    
    subgraph ModernV3 ["Modern PP-StructureV3 / PaddleOCR 3.x"]
        V3_Table["PP-TableMagic (TableRecognition v2)"]
        V3_Chat["PP-ChatOCRv4 (LLM-based KIE)"]
        V3_Layout["PP-StructureV3 (Layout-first strategy)"]
    end
    
    V2_Table -- "Migrate to" --> V3_Table
    V2_KIE -- "Migrate to" --> V3_Chat
    V2_Layout -- "Migrate to" --> V3_Layout
```
**Diagram: PP-Structure Version Migration Mapping**

Sources: [ppstructure/README.md:4-9]()

### Architectural Transition Steps
1. **API Integration:** Migrate from direct execution of legacy scripts inside `ppstructure/` to the unified `paddleocr` package wrapper interface [ppstructure/README.md:6-6]().
2. **KIE Replacement:** The `kie` mode handlers (`SerRePredictor`) in `StructureSystem` [ppstructure/predict_system.py:91-94]() are obsolete. Adopt `PP-ChatOCRv4` for large-language-model-backed key information extraction [ppstructure/README.md:8-8]().
3. **Table Engine Upgrade:** Replace legacy SLANet configurations with TableRecognition v2 (PP-TableMagic) for superior structural accuracy [ppstructure/README.md:6-6]().

Sources: [ppstructure/README.md:2-9](), [ppstructure/predict_system.py:91-94]()

---

## Legacy Systems Reference

For maintenance teams supporting deployed V2 instances, the following command-line parameters defined in `ppstructure/utility.py` govern runtime execution:

| Argument | Type | Default | Description |
| --- | --- | --- | --- |
| `--mode` | str | `structure` | Selects operational mode (`structure` or `kie`) [ppstructure/utility.py:76-82](). |
| `--image_orientation` | bool | `False` | Enables image orientation correction predictor [ppstructure/utility.py:83-88](). |
| `--layout` | bool | `True` | Enables document layout analysis [ppstructure/utility.py:89-94](). |
| `--table` | bool | `True` | Enables table recognition within detected regions [ppstructure/utility.py:95-100](). |
| `--formula` | bool | `False` | Enables formula recognition [ppstructure/utility.py:101-106](). |
| `--ocr` | bool | `True` | Enables text OCR for non-table regions [ppstructure/utility.py:107-112](). |
| `--recovery` | bool | `False` | Enables layout recovery to Word (`.docx`) [ppstructure/utility.py:113-119](). |
| `--recovery_to_markdown` | bool | `False` | Enables layout recovery to Markdown (`.md`) [ppstructure/utility.py:120-125](). |
| `--use_pdf2docx_api` | bool | `False` | Uses native `pdf2docx` parser for standard PDFs [ppstructure/utility.py:126-131](). |

Sources: [ppstructure/utility.py:76-131]()

### Legacy Table Prediction Command Example
```bash
python3 table/predict_table.py \
    --det_model_dir=inference/PP-OCRv3_mobile_det_infer \
    --rec_model_dir=inference/ch_PP-OCRv3_rec_infer \
    --table_model_dir=inference/ch_ppstructure_mobile_v2.0_SLANet_infer \
    --rec_char_dict_path=../ppocr/utils/ppocr_keys_v1.txt \
    --table_char_dict_path=../ppocr/utils/dict/table_structure_dict_ch.txt \
    --image_dir=docs/table/table.jpg \
    --output=../output/table
```
Sources: [ppstructure/table/README.md:73-80]()

---

# Page: PP-StructureV2 Table Recognition Pipeline

# PP-StructureV2 Table Recognition Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/table/SLANeXt_wired.yml](configs/table/SLANeXt_wired.yml)
- [configs/table/SLANeXt_wireless.yml](configs/table/SLANeXt_wireless.yml)
- [configs/table/SLANet.yml](configs/table/SLANet.yml)
- [configs/table/SLANet_plus.yml](configs/table/SLANet_plus.yml)
- [configs/table/table_master.yml](configs/table/table_master.yml)
- [configs/table/table_mv3.yml](configs/table/table_mv3.yml)
- [ppocr/losses/table_att_loss.py](ppocr/losses/table_att_loss.py)
- [ppocr/metrics/table_metric.py](ppocr/metrics/table_metric.py)
- [ppocr/modeling/backbones/rec_vary_vit.py](ppocr/modeling/backbones/rec_vary_vit.py)
- [ppocr/modeling/heads/table_att_head.py](ppocr/modeling/heads/table_att_head.py)
- [ppocr/postprocess/table_postprocess.py](ppocr/postprocess/table_postprocess.py)
- [ppocr/utils/dict/table_dict.txt](ppocr/utils/dict/table_dict.txt)
- [ppstructure/README.md](ppstructure/README.md)
- [ppstructure/table/README.md](ppstructure/table/README.md)
- [ppstructure/table/README_ch.md](ppstructure/table/README_ch.md)
- [ppstructure/table/convert_label2html.py](ppstructure/table/convert_label2html.py)
- [ppstructure/table/eval_table.py](ppstructure/table/eval_table.py)
- [ppstructure/table/matcher.py](ppstructure/table/matcher.py)
- [ppstructure/table/predict_structure.py](ppstructure/table/predict_structure.py)
- [ppstructure/table/predict_table.py](ppstructure/table/predict_table.py)
- [ppstructure/table/table_master_match.py](ppstructure/table/table_master_match.py)
- [tools/infer_table.py](tools/infer_table.py)

</details>



> **Deprecation Notice:** This document covers the PP-StructureV2 table recognition pipeline, located under `ppstructure/`. This directory and its associated models are no longer actively maintained and will be removed in a future release. For current table recognition capabilities, see the PP-StructureV3 document parsing system [ppstructure/README.md:2-16]().

---

## 1. Overview and Scope

The PP-StructureV2 table recognition pipeline is a legacy modular system designed to convert table images into structured HTML and Excel formats. It relies on a three-stage hybrid pipeline combining text detection, text recognition, and table structure prediction models [ppstructure/table/README.md:15-28]().

Key components covered in this reference include:
- The multi-model pipeline architecture (DB + CRNN/Recognizer + SLANet).
- The `TableSystem` orchestration class [ppstructure/table/predict_table.py:58-115]().
- Model configuration files and architecture definitions [configs/table/SLANet.yml:1-64]().
- Evaluation metrics (TEDS) and benchmarking results [ppstructure/table/README.md:30-43]().

Sources: [ppstructure/README.md:2-16](), [ppstructure/table/README.md:15-28]()

---

## 2. Pipeline Architecture and Data Flow

The table recognition pipeline executes three independent models sequentially. Because text detection and table structure parsing occur in parallel branches, OCR boxes and table structures must be programmatically aligned and matched [ppstructure/table/README.md:15-28]().

### Data Flow Architecture

The diagram below illustrates the flow from an input image through the parallel OCR and Structure branches, culminating in the final HTML/Excel output.

Title: "PP-StructureV2 Data Flow Architecture"
```mermaid
graph TD
    Input["Input Image"] --> Det["predict_det.TextDetector"]
    Input --> Struct["predict_structure.TableStructurer"]
    
    subgraph "OCR Branch"
    Det --> DetBoxes["dt_boxes (Sorted)"]
    DetBoxes --> Crop["Image Cropping & Expand"]
    Crop --> Rec["predict_rec.TextRecognizer"]
    Rec --> RecRes["rec_res (Text + Confidence)"]
    end
    
    subgraph "Structure Branch"
    Struct --> StructRes["structure_res (HTML Tags + Cell Boxes)"]
    end
    
    RecRes --> Match["matcher.TableMatch"]
    DetBoxes --> Match
    StructRes --> Match
    
    Match --> HTML["HTML String"]
    HTML --> Excel["tablepyxl.document_to_xl"]
```
Sources: [ppstructure/table/predict_table.py:92-115](), [ppstructure/table/README.md:21-28]()

### Natural Language to Code Entity Space Mapping

The following diagram bridges the functional components of the table recognition pipeline directly with their implementation classes and modules in the codebase.

Title: "Pipeline Components to Code Entity Mapping"
```mermaid
flowchart TB
    subgraph "Functional Pipeline"
    NL_Det["Text Detection (DB)"]
    NL_Rec["Text Recognition (CRNN)"]
    NL_Struct["Table Structure Prediction (SLANet)"]
    NL_Match["Coordinate Matching & HTML Assembly"]
    end

    subgraph "Code Entity Space"
    CE_Det["predict_det.TextDetector"]
    CE_Rec["predict_rec.TextRecognizer"]
    CE_Struct["predict_structure.TableStructurer"]
    CE_Match["matcher.TableMatch"]
    CE_Sys["predict_table.TableSystem"]
    end

    NL_Det --> CE_Det
    NL_Rec --> CE_Rec
    NL_Struct --> CE_Struct
    NL_Match --> CE_Match
    
    CE_Det --> CE_Sys
    CE_Rec --> CE_Sys
    CE_Struct --> CE_Sys
    CE_Match --> CE_Sys
```
Sources: [ppstructure/table/predict_table.py:58-115](), [ppstructure/table/predict_structure.py:71-167](), [ppstructure/table/matcher.py:58-76]()

---

## 3. Models and Configuration

The pipeline requires three distinct inference models loaded via `utility.create_predictor` [ppstructure/table/predict_table.py:85-90]().

| Role | Model Type | Implementation Class | Dictionary File |
|---|---|---|---|
| Text Detection | DB | `predict_det.TextDetector` | — [ppstructure/table/predict_table.py:67-71]() |
| Text Recognition | CRNN | `predict_rec.TextRecognizer` | `ppocr_keys_v1.txt` [ppstructure/table/README.md:77]() |
| Table Structure | SLANet | `predict_structure.TableStructurer` | `table_structure_dict_ch.txt` [ppstructure/table/README.md:78]() |

### SLANet Structure Recognition
SLANet is the default table structure recognition model, configured via `configs/table/SLANet.yml`. It uses a `PPLCNet` backbone, a `CSPPAN` neck, and an `SLAHead` (`TableAttentionHead`), optimized using `SLALoss` [configs/table/SLANet.yml:42-64](), [ppocr/modeling/heads/table_att_head.py:43-136](), [ppocr/losses/table_att_loss.py:60-100]().

The inference process outputs two primary tensors:
- **`structure_probs`**: Probabilities for HTML structure tokens [ppstructure/table/predict_structure.py:149]().
- **`loc_preds`**: Predicted bounding box coordinates for table cells [ppstructure/table/predict_structure.py:150]().

Sources: [configs/table/SLANet.yml:1-64](), [ppocr/modeling/heads/table_att_head.py:43-136](), [ppocr/losses/table_att_loss.py:60-100]()

---

## 4. Script Reference and Execution

### Code Entity Relationship Map — Core Logic

The following diagram maps the execution flow from the orchestrator script down to underlying matching and export utilities.

Title: "Code Entity Relationship Map"
```mermaid
flowchart LR
    A["predict_table.py"] -- "calls" --> B["TableSystem.__call__"]
    B -- "1. _structure()" --> C["TableStructurer"]
    B -- "2. _ocr()" --> D["TextDetector & TextRecognizer"]
    B -- "3. match()" --> E["TableMatch"]
    
    E -- "calculates" --> F["compute_iou & distance"]
    E -- "assembles" --> G["get_pred_html"]
    
    subgraph "External Dependencies"
    G -- "export" --> H["tablepyxl"]
    end
```
Sources: [ppstructure/table/predict_table.py:92-115](), [ppstructure/table/matcher.py:58-76]()

### Key Scripts
- **`predict_table.py`**: The main execution entry point for predicting table structures, extracting OCR text, aligning boxes via `TableMatch`, and generating spreadsheet outputs [ppstructure/table/predict_table.py:58-196]().
- **`eval_table.py`**: Evaluates model predictions against ground-truth HTML files using the TEDS metric [ppstructure/table/eval_table.py:67-102]().
- **`convert_label2html.py`**: Utility script to convert raw annotation labels into evaluation-ready `\t`-separated HTML files [ppstructure/table/README.md:106-112]().

Sources: [ppstructure/table/predict_table.py:58-196](), [ppstructure/table/eval_table.py:67-102](), [ppstructure/table/README.md:106-112]()

---

## 5. Evaluation Metrics and Performance

### TEDS (Tree-Edit-Distance-based Similarity)
The primary metric for table recognition is TEDS, which evaluates both the tree structure of the HTML output and the text content within cells using a tree edit distance algorithm [ppstructure/table/README.md:41-47]().
- **`TEDS` class**: Implemented in `ppstructure/table/table_metric/table_metric.py`, computing similarity scores between predicted and ground-truth HTML strings [ppstructure/table/eval_table.py:100-102]().

### Benchmarks (PubTabNet)
Performance comparisons on the PubTabNet evaluation dataset (CPU with MKL enabled) [ppstructure/table/README.md:30-43]():

| Method | Acc | TEDS | Speed (CPU) |
|---|---|---|---|
| EDD | — | 88.30% | — |
| TableRec-RARE | 71.73% | 93.88% | 779ms |
| **SLANet (ours)** | **76.31%** | **95.89%** | **766ms** |

Sources: [ppstructure/table/README.md:30-43](), [ppstructure/table/eval_table.py:100-102]()

---

## 6. Output Generation and Post-Processing

### HTML to Excel Conversion
The pipeline integrates the `tablepyxl` library to convert predicted HTML table strings into formatted spreadsheet documents (`.xlsx`) [ppstructure/table/predict_table.py:150-153]().
- **`to_excel`**: Invokes `tablepyxl.document_to_xl(html_table, excel_path)` to serialize table markup into native Excel files [ppstructure/table/predict_table.py:150-153]().

Sources: [ppstructure/table/predict_table.py:150-153]()

---

# Page: Legacy Algorithm Reference

# Legacy Algorithm Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/rec/rec_mtb_nrtr.yml](configs/rec/rec_mtb_nrtr.yml)
- [configs/rec/rec_r31_sar.yml](configs/rec/rec_r31_sar.yml)
- [configs/rec/rec_r45_abinet.yml](configs/rec/rec_r45_abinet.yml)
- [configs/rec/rec_r45_visionlan.yml](configs/rec/rec_r45_visionlan.yml)
- [configs/rec/rec_r50_fpn_srn.yml](configs/rec/rec_r50_fpn_srn.yml)
- [configs/rec/rec_svtrnet.yml](configs/rec/rec_svtrnet.yml)
- [configs/rec/rec_svtrnet_ch.yml](configs/rec/rec_svtrnet_ch.yml)
- [configs/rec/rec_vitstr_none_ce.yml](configs/rec/rec_vitstr_none_ce.yml)
- [ppocr/data/imaug/abinet_aug.py](ppocr/data/imaug/abinet_aug.py)
- [ppocr/data/imaug/ct_process.py](ppocr/data/imaug/ct_process.py)
- [ppocr/data/imaug/drrg_targets.py](ppocr/data/imaug/drrg_targets.py)
- [ppocr/data/imaug/fce_aug.py](ppocr/data/imaug/fce_aug.py)
- [ppocr/data/imaug/fce_targets.py](ppocr/data/imaug/fce_targets.py)
- [ppocr/data/imaug/text_image_aug/__init__.py](ppocr/data/imaug/text_image_aug/__init__.py)
- [ppocr/losses/det_fce_loss.py](ppocr/losses/det_fce_loss.py)
- [ppocr/losses/rec_att_loss.py](ppocr/losses/rec_att_loss.py)
- [ppocr/losses/rec_ce_loss.py](ppocr/losses/rec_ce_loss.py)
- [ppocr/losses/rec_sar_loss.py](ppocr/losses/rec_sar_loss.py)
- [ppocr/losses/rec_vl_loss.py](ppocr/losses/rec_vl_loss.py)
- [ppocr/losses/table_master_loss.py](ppocr/losses/table_master_loss.py)
- [ppocr/modeling/backbones/det_resnet_vd_sast.py](ppocr/modeling/backbones/det_resnet_vd_sast.py)
- [ppocr/modeling/backbones/rec_nrtr_mtb.py](ppocr/modeling/backbones/rec_nrtr_mtb.py)
- [ppocr/modeling/backbones/rec_resnet_31.py](ppocr/modeling/backbones/rec_resnet_31.py)
- [ppocr/modeling/backbones/rec_resnet_45.py](ppocr/modeling/backbones/rec_resnet_45.py)
- [ppocr/modeling/backbones/rec_resnet_aster.py](ppocr/modeling/backbones/rec_resnet_aster.py)
- [ppocr/modeling/backbones/table_master_resnet.py](ppocr/modeling/backbones/table_master_resnet.py)
- [ppocr/modeling/heads/cls_head.py](ppocr/modeling/heads/cls_head.py)
- [ppocr/modeling/heads/det_east_head.py](ppocr/modeling/heads/det_east_head.py)
- [ppocr/modeling/heads/det_fce_head.py](ppocr/modeling/heads/det_fce_head.py)
- [ppocr/modeling/heads/det_sast_head.py](ppocr/modeling/heads/det_sast_head.py)
- [ppocr/modeling/heads/rec_abinet_head.py](ppocr/modeling/heads/rec_abinet_head.py)
- [ppocr/modeling/heads/rec_aster_head.py](ppocr/modeling/heads/rec_aster_head.py)
- [ppocr/modeling/heads/rec_att_head.py](ppocr/modeling/heads/rec_att_head.py)
- [ppocr/modeling/heads/rec_nrtr_head.py](ppocr/modeling/heads/rec_nrtr_head.py)
- [ppocr/modeling/heads/rec_sar_head.py](ppocr/modeling/heads/rec_sar_head.py)
- [ppocr/modeling/heads/rec_visionlan_head.py](ppocr/modeling/heads/rec_visionlan_head.py)
- [ppocr/modeling/heads/self_attention.py](ppocr/modeling/heads/self_attention.py)
- [ppocr/modeling/heads/sr_rensnet_transformer.py](ppocr/modeling/heads/sr_rensnet_transformer.py)
- [ppocr/modeling/heads/table_master_head.py](ppocr/modeling/heads/table_master_head.py)
- [ppocr/modeling/necks/fce_fpn.py](ppocr/modeling/necks/fce_fpn.py)
- [ppocr/modeling/transforms/__init__.py](ppocr/modeling/transforms/__init__.py)
- [ppocr/modeling/transforms/stn.py](ppocr/modeling/transforms/stn.py)
- [ppocr/modeling/transforms/tbsrn.py](ppocr/modeling/transforms/tbsrn.py)
- [ppocr/modeling/transforms/tps.py](ppocr/modeling/transforms/tps.py)
- [ppocr/modeling/transforms/tps_spatial_transformer.py](ppocr/modeling/transforms/tps_spatial_transformer.py)
- [ppocr/postprocess/east_postprocess.py](ppocr/postprocess/east_postprocess.py)
- [ppocr/postprocess/fce_postprocess.py](ppocr/postprocess/fce_postprocess.py)
- [ppocr/postprocess/locality_aware_nms.py](ppocr/postprocess/locality_aware_nms.py)
- [ppocr/postprocess/sast_postprocess.py](ppocr/postprocess/sast_postprocess.py)
- [ppocr/utils/dict90.txt](ppocr/utils/dict90.txt)
- [ppocr/utils/poly_nms.py](ppocr/utils/poly_nms.py)
- [test_tipc/configs/ch_PP-OCRv2_rec/train_infer_python.txt](test_tipc/configs/ch_PP-OCRv2_rec/train_infer_python.txt)
- [test_tipc/configs/rec_mtb_nrtr/rec_mtb_nrtr.yml](test_tipc/configs/rec_mtb_nrtr/rec_mtb_nrtr.yml)
- [test_tipc/configs/rec_mtb_nrtr/train_infer_python.txt](test_tipc/configs/rec_mtb_nrtr/train_infer_python.txt)
- [test_tipc/configs/rec_r31_sar/train_infer_python.txt](test_tipc/configs/rec_r31_sar/train_infer_python.txt)
- [test_tipc/configs/rec_r45_abinet/train_infer_python.txt](test_tipc/configs/rec_r45_abinet/train_infer_python.txt)
- [test_tipc/configs/rec_r50_fpn_vd_none_srn/train_infer_python.txt](test_tipc/configs/rec_r50_fpn_vd_none_srn/train_infer_python.txt)
- [test_tipc/configs/rec_svtrnet/rec_svtrnet.yml](test_tipc/configs/rec_svtrnet/rec_svtrnet.yml)
- [test_tipc/configs/rec_svtrnet/train_infer_python.txt](test_tipc/configs/rec_svtrnet/train_infer_python.txt)
- [test_tipc/configs/rec_vitstr_none_ce/rec_vitstr_none_ce.yml](test_tipc/configs/rec_vitstr_none_ce/rec_vitstr_none_ce.yml)
- [test_tipc/configs/rec_vitstr_none_ce/train_infer_python.txt](test_tipc/configs/rec_vitstr_none_ce/train_infer_python.txt)
- [train.sh](train.sh)

</details>



This page provides technical documentation for legacy detection, recognition, and end-to-end (E2E) algorithms supported in PaddleOCR. While modern architectures like PP-OCRv6 are recommended for new applications, these legacy models remain available for maintenance, backward compatibility, and specific academic or edge-case requirements.

## Legacy Detection Algorithms

PaddleOCR supports several legacy text detection algorithms, categorized into segmentation-based approaches (DB, PSE, FCE) and regression-based approaches (EAST, SAST).

### Differentiable Binarization (DB)
DB is a segmentation-based text detector that integrates binarization directly into the neural network training loop using a differentiable threshold function.

*   **Architecture:** Typically uses a `ResNet_vd` or `MobileNetV3` backbone, coupled with a Feature Pyramid Network (`DBFPN`) and `DBHead` [ppocr/modeling/backbones/det_resnet_vd:31-104]().
*   **Post-Processing:** The `DBPostProcess` class extracts polygonal bounding boxes from the predicted probability maps [ppocr/postprocess/db_postprocess.py:29-44]().
*   **Key Functions & Classes:**
    *   `boxes_from_bitmap`: Applies `cv2.findContours` to extract text regions and `get_mini_boxes` to compute minimum bounding rectangles [ppocr/postprocess/db_postprocess.py:109-132]().
    *   `unclip`: Expands predicted polygons using `pyclipper` based on the configured `unclip_ratio` parameter [ppocr/postprocess/db_postprocess.py:160-166]().
    *   `box_score_fast`: Computes mean confidence scores over the predicted bitmap region [ppocr/postprocess/db_postprocess.py:189-204]().

Sources: [ppocr/postprocess/db_postprocess.py:29-204](), [ppocr/modeling/backbones/det_resnet_vd:31-104]()

### EAST (Efficient and Accurate Scene Text Detector)
EAST directly predicts words or text lines in arbitrary orientations via dense regression maps.

*   **Implementation:** Utilizes `EASTHead` to predict score maps and geometric attributes (RBOX or QUAD) [ppocr/modeling/heads/det_east_head.py](). Post-processing is managed by `EASTPostProcess` [ppocr/postprocess/east_postprocess.py:29-38]().
*   **Data Processing:** Preprocessing pipelines use `EASTProcessTrain` for geometry label generation [ppocr/data/imaug/east_process.py]().
*   **Key Functions:**
    *   `detect`: Reconstructs bounding boxes from score and geometry feature maps with non-maximum suppression (NMS) [ppocr/postprocess/east_postprocess.py:51-94]().
    *   `restore_rectangle_quad`: Maps regression offsets back to quadrangle coordinates [ppocr/postprocess/east_postprocess.py:39-49]().

Sources: [ppocr/postprocess/east_postprocess.py:29-141](), [ppocr/modeling/heads/det_east_head.py](), [ppocr/data/imaug/east_process.py]()

### SAST (Scene Text Detector with Aligned Shot)
SAST is engineered for multi-oriented and curved text detection by predicting pixel-level score, geometry, and part affinity fields.

*   **Components:** Leverages a specialized `ResNet50_vd` backbone and `SASTHead` [ppocr/modeling/heads/det_sast_head.py:22-35]().
*   **Post-Processing:** `SASTPostProcess` coordinates instance mask extraction [ppocr/postprocess/sast_postprocess.py]().
*   **Data Processing:** `SASTProcessTrain` generates training targets and performs specialized augmentations [ppocr/data/imaug/sast_process.py]().

Sources: [ppocr/modeling/heads/det_sast_head.py:22-35](), [ppocr/postprocess/sast_postprocess.py](), [ppocr/data/imaug/sast_process.py]()

### PSE (Pixel Structure Embedding)
PSE is a segmentation-based method that reconstructs text instances using a progressive scale expansion algorithm across multiple shrunk text margins.

*   **Post-Processing:** `PSEPostProcess` aggregates pixel clusters progressively.
*   **Data Processing:** `PSEProcessTrain` builds multi-scale ground truth segmentation maps.

Sources: [ppocr/postprocess/](), [ppocr/data/imaug/]()

### FCE (Fourier Contour Embedding)
FCE handles arbitrary-shaped text detection by predicting text boundary contours represented via Fourier Descriptors.

*   **Architecture:** Combines a backbone with `FCEFPN` and `FCEHead` [ppocr/modeling/necks/fce_fpn.py](), [ppocr/modeling/heads/det_fce_head.py]().
*   **Data Processing:** `FCENetTargets` generates Fourier coefficients from polygon annotations [ppocr/data/imaug/fce_targets.py:31-57](). Random scaling and cropping are handled by `RandomScaling` and `RandomCropFlip` [ppocr/data/imaug/fce_aug.py:26-60]().
*   **Post-Processing:** `FCEPostProcess` converts predicted Fourier series coefficients back into spatial polygon contours [ppocr/postprocess/fce_postprocess.py]().

Sources: [ppocr/data/imaug/fce_targets.py:31-57](), [ppocr/data/imaug/fce_aug.py:26-60](), [ppocr/modeling/necks/fce_fpn.py](), [ppocr/modeling/heads/det_fce_head.py](), [ppocr/postprocess/fce_postprocess.py]()

### Legacy Detection Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DB_LABEL["DB Detection Pipeline"]
        FCE_LABEL["FCE Detection Pipeline"]
    end

    subgraph "CodeEntitySpace"
        DB_CFG["det_mv3_db.yml"]
        FCE_HEAD["FCEHead (ppocr/modeling/heads/det_fce_head.py)"]
        FCE_FPN["FCEFPN (ppocr/modeling/necks/fce_fpn.py)"]
        DB_PP["DBPostProcess (ppocr/postprocess/db_postprocess.py)"]
        FCE_PP["FCEPostProcess (ppocr/postprocess/fce_postprocess.py)"]
        TARGETS["FCENetTargets (ppocr/data/imaug/fce_targets.py)"]
    end

    DB_LABEL --> DB_CFG
    DB_CFG --> DB_PP
    FCE_LABEL --> FCE_FPN
    FCE_FPN --> FCE_HEAD
    FCE_HEAD --> FCE_PP
    TARGETS --> FCE_HEAD
```
Sources: [ppocr/postprocess/db_postprocess.py:29-204](), [ppocr/data/imaug/fce_targets.py:31-57](), [ppocr/postprocess/fce_postprocess.py]()

## Legacy Recognition Algorithms

### CRNN (Convolutional Recurrent Neural Network)
CRNN combines CNN feature extractors, recurrent sequence modeling (RNN/GRU/LSTM), and connectionist temporal classification (CTC) loss.

*   **Structure:** Utilizes a `SequenceEncoder` neck mapping visual features to sequential representations, paired with `CTCHead` and `CTCLoss`.

Sources: [ppocr/modeling/heads/rec_ctc_head.py]()

### SAR (Show, Attend and Read)
SAR is a 2D-attention-based recognition model designed for horizontal and curved text.

*   **Encoder:** `SAREncoder` encodes feature maps via pooling and RNN layers [ppocr/modeling/heads/rec_sar_head.py:31-82](). The `forward` method processes feature tensor `feat` [ppocr/modeling/heads/rec_sar_head.py:95-98]().
*   **Decoder:** `ParallelSARDecoder` implements 2D attention decoding [ppocr/modeling/heads/rec_sar_head.py:136-208](). It utilizes internal convolutional projections (`conv3x3_1`, `conv1x1_1`) to handle hidden states and spatial features [ppocr/modeling/heads/rec_sar_head.py:187-189]().
*   **Loss & Config:** `SARLoss` computes cross-entropy over sequence predictions [ppocr/losses/rec_sar_loss.py:23-35](). Defined in configuration `configs/rec/rec_r31_sar.yml` [configs/rec/rec_r31_sar.yml:36-49]().

Sources: [ppocr/modeling/heads/rec_sar_head.py:31-208](), [ppocr/losses/rec_sar_loss.py:23-35](), [configs/rec/rec_r31_sar.yml:36-49]()

### SRN (Semantic Reasoning Network)
SRN introduces a Global Semantic Reasoning Module (GSRM) to incorporate linguistic context alongside visual features.

*   **Rectification:** Often incorporates Thin Plate Spline (`TPS`) spatial transformation modules via `TPSSpatialTransformer` to rectify warped text [ppocr/modeling/transforms/tps_spatial_transformer.py:90-147]().
*   **Head:** `SRNHead` handles semantic-guided recognition decoding [ppocr/modeling/heads/rec_srn_head.py]().
*   **Configuration:** Typically configured via `configs/rec/rec_r50_fpn_srn.yml` [configs/rec/rec_r50_fpn_srn.yml:1-43]().

Sources: [ppocr/modeling/transforms/tps_spatial_transformer.py:90-147](), [ppocr/modeling/heads/rec_srn_head.py](), [configs/rec/rec_r50_fpn_srn.yml:1-43]()

### SVTR (Symmetry-aware Transformer for Scene Text Recognition)
SVTR is a pure Transformer-based recognition model leveraging character symmetry and self-attention blocks.

*   **Architecture:** Built around `SVTRNet` backbones, using `SequenceEncoder` and `CTCHead` [configs/rec/rec_svtrnet.yml:39-67]().
*   **Transforms:** Frequently uses `STN_ON` (Spatial Transformer Network) for input normalization [configs/rec/rec_svtrnet.yml:42-48]().

Sources: [configs/rec/rec_svtrnet.yml:39-67]()

### ABINet (Adaptive Bi-directional Attention Network)
ABINet decouples vision and language models, integrating them with an iterative adaptive attention mechanism.

*   **Architecture:** Uses `ResNet45` backbone [configs/rec/rec_r45_abinet.yml:37-43]() and `ABINetHead` containing `BCNLanguage` and `PositionAttention` modules [ppocr/modeling/heads/rec_abinet_head.py:27-172]().
*   **Configuration:** Configured via `configs/rec/rec_r45_abinet.yml` [configs/rec/rec_r45_abinet.yml:1-50]().

Sources: [configs/rec/rec_r45_abinet.yml:1-50](), [ppocr/modeling/heads/rec_abinet_head.py:27-172]()

### Legacy Recognition Entity Space

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        REC_SAR["SAR Recognition"]
        REC_SRN["SRN Recognition"]
        REC_ABI["ABINet Recognition"]
    end

    subgraph "CodeEntitySpace"
        SAR_ENC["SAREncoder (ppocr/modeling/heads/rec_sar_head.py)"]
        SAR_DEC["ParallelSARDecoder (ppocr/modeling/heads/rec_sar_head.py)"]
        TPS_TR["TPSSpatialTransformer (ppocr/modeling/transforms/tps_spatial_transformer.py)"]
        SRN_HEAD["SRNHead (ppocr/modeling/heads/rec_srn_head.py)"]
        ABI_HEAD["ABINetHead (ppocr/modeling/heads/rec_abinet_head.py)"]
        BCN_LANG["BCNLanguage (ppocr/modeling/heads/rec_abinet_head.py)"]
    end

    REC_SAR --> SAR_ENC
    SAR_ENC --> SAR_DEC
    REC_SRN --> TPS_TR
    TPS_TR --> SRN_HEAD
    REC_ABI --> ABI_HEAD
    ABI_HEAD --> BCN_LANG
```
Sources: [ppocr/modeling/heads/rec_sar_head.py:31-208](), [ppocr/modeling/transforms/tps_spatial_transformer.py:90-147](), [ppocr/modeling/heads/rec_abinet_head.py:27-172]()

## Legacy End-to-End (E2E) Algorithms

### PGNet (Point Gathering Network)
PGNet performs joint text detection and recognition in a single forward pass without requiring intermediate crop-and-resize operations.

*   **Architecture:** Employs a `ResNet` backbone [configs/e2e/e2e_r50_vd_pg.yml:29-31](), `PGFPN` neck [ppocr/modeling/necks/pg_fpn.py:23-35](), and `PGHead` [ppocr/modeling/heads/e2e_pg_head.py:22-35]().
*   **Inference & Post-Processing:** `TextE2E` coordinates inference [tools/infer/predict_e2e.py:37-47](), predicting `f_border`, `f_char`, `f_direction`, and `f_score` maps [tools/infer/predict_e2e.py:137-141](). `PGPostProcess` reconstructs text polygons and recognizes strings [ppocr/postprocess/pg_postprocess.py:28-47]().
*   **Training Data Flow:** Utilizes `PGDataSet` [ppocr/data/pgnet_dataset.py:21-30]() and `PGProcessTrain` for generating Text Center Line (TCL) and point-gathering ground truths [ppocr/data/imaug/pg_process.py:26-55]().

Sources: [configs/e2e/e2e_r50_vd_pg.yml:25-44](), [ppocr/modeling/necks/pg_fpn.py:23-35](), [ppocr/modeling/heads/e2e_pg_head.py:22-35](), [tools/infer/predict_e2e.py:37-141](), [ppocr/postprocess/pg_postprocess.py:28-61](), [ppocr/data/pgnet_dataset.py:21-30](), [ppocr/data/imaug/pg_process.py:26-55]()

## Summary of Legacy Components

| Algorithm | Type | Backbone | Neck | Head | Loss | PostProcess |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DB** | Detection | `ResNet`/`MobileNetV3` | `DBFPN` | `DBHead` | `DBLoss` | `DBPostProcess` |
| **EAST** | Detection | `ResNet`/`MobileNetV3` | `EASTFPN` | `EASTHead` | `MultiLoss` | `EASTPostProcess` |
| **SAST** | Detection | `ResNet50_vd` | `SASTFPN` | `SASTHead` | `SASTLoss` | `SASTPostProcess` |
| **PSE** | Detection | `ResNet` | `PSEFPN` | `PSEHead` | `PSELoss` | `PSEPostProcess` |
| **FCE** | Detection | `ResNet` | `FCEFPN` | `FCEHead` | `FCELoss` | `FCEPostProcess` |
| **CRNN** | Recognition | `ResNet`/`MobileNetV3` | `SequenceEncoder` | `CTCHead` | `CTCLoss` | `CTCLabelDecode` |
| **SAR** | Recognition | `ResNet31` | N/A | `SARHead` | `SARLoss` | `SARLabelDecode` |
| **SRN** | Recognition | `ResNet50` | `SequenceEncoder` | `SRNHead` | `SRNLoss` | `SRNLabelDecode` |
| **SVTR** | Recognition | `SVTRNet` | N/A | `CTCHead` | `CTCLoss` | `CTCLabelDecode` |
| **ABINet** | Recognition | `ResNet45` | N/A | `ABINetHead` | `CELoss` | `ABINetLabelDecode` |
| **PGNet** | E2E | `ResNet` | `PGFPN` | `PGHead` | `PGLoss` | `PGPostProcess` |

Sources: [configs/e2e/e2e_r50_vd_pg.yml:25-44](), [ppocr/modeling/heads/rec_sar_head.py:31-40](), [ppocr/postprocess/db_postprocess.py:29-35](), [tools/infer/predict_e2e.py:64-75]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lycheeignore](.lycheeignore)
- [README.md](README.md)
- [deploy/README.md](deploy/README.md)
- [deploy/README_ch.md](deploy/README_ch.md)
- [docs/FAQ.en.md](docs/FAQ.en.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/community/community_contribution.md](docs/community/community_contribution.md)
- [docs/datasets/datasets.en.md](docs/datasets/datasets.en.md)
- [docs/datasets/datasets.md](docs/datasets/datasets.md)
- [docs/datasets/ocr_datasets.en.md](docs/datasets/ocr_datasets.en.md)
- [docs/datasets/vertical_and_multilingual_datasets.en.md](docs/datasets/vertical_and_multilingual_datasets.en.md)
- [docs/datasets/vertical_and_multilingual_datasets.md](docs/datasets/vertical_and_multilingual_datasets.md)
- [docs/index.en.md](docs/index.en.md)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [ppocr/data/imaug/__init__.py](ppocr/data/imaug/__init__.py)
- [ppocr/data/imaug/label_ops.py](ppocr/data/imaug/label_ops.py)
- [ppocr/data/imaug/rec_img_aug.py](ppocr/data/imaug/rec_img_aug.py)
- [ppocr/losses/__init__.py](ppocr/losses/__init__.py)
- [ppocr/modeling/backbones/__init__.py](ppocr/modeling/backbones/__init__.py)
- [ppocr/modeling/heads/__init__.py](ppocr/modeling/heads/__init__.py)
- [ppocr/postprocess/__init__.py](ppocr/postprocess/__init__.py)
- [ppocr/postprocess/rec_postprocess.py](ppocr/postprocess/rec_postprocess.py)
- [ppocr/utils/save_load.py](ppocr/utils/save_load.py)
- [readme/README_ar.md](readme/README_ar.md)
- [readme/README_cn.md](readme/README_cn.md)
- [readme/README_es.md](readme/README_es.md)
- [readme/README_fr.md](readme/README_fr.md)
- [readme/README_ja.md](readme/README_ja.md)
- [readme/README_ko.md](readme/README_ko.md)
- [readme/README_ru.md](readme/README_ru.md)
- [readme/README_tcn.md](readme/README_tcn.md)
- [tools/eval.py](tools/eval.py)
- [tools/export_model.py](tools/export_model.py)
- [tools/infer_det.py](tools/infer_det.py)
- [tools/infer_rec.py](tools/infer_rec.py)
- [tools/program.py](tools/program.py)
- [tools/train.py](tools/train.py)

</details>



This wiki page provides technical definitions, architectural explanations, domain concepts, abbreviations, and codebase-specific jargon for the PaddleOCR engine, complete with code pointers and system mappings.

---

## Purpose and Scope

The purpose of this glossary is to establish a shared technical vocabulary for developers, researchers, and engineers working with or contributing to the PaddleOCR codebase. It links high-level domain concepts (such as OCR pipelines, VLM models, and compression techniques) directly to their implementation files, configuration parameters, and execution scripts within the repository.

Sources: [README.md:1-69](), [tools/program.py:44-73]()

---

## Core Pipeline Concepts

### TextSystem
The high-level orchestration class that manages the end-to-end OCR inference pipeline. It coordinates the data flow between detection, optional classification (angle correction), and recognition modules.

*   **Implementation**: Defined in `tools/infer/predict_system.py`.
*   **Data Flow**:
    1.  `TextDetector` identifies text regions (bounding boxes).
    2.  Sub-images are extracted and aligned.
    3.  `TextClassifier` (optional) determines orientation (0 or 180 degrees).
    4.  `TextRecognizer` converts cropped images into text strings.
*   **Key Function**: `__call__(img, cls=True)` orchestrates the execution logic.

Sources: [README.md:35-55](), [tools/program.py:44-73]()

### PP-OCRv6 & PP-OCRv5
Generations of PaddleOCR's universal text recognition pipeline. PP-OCRv6 is the latest version featuring the **PPLCNetV4** backbone.

*   **PP-OCRv6 Highlights**: Supports 50 languages in a single model (Chinese, English, Japanese, and 46 Latin languages) [README.md:47](). It offers three tiers: `tiny`, `small`, and `medium` [README.md:78]().
*   **Detection**: Uses algorithms like **DB (Differentiable Binarization)** with **RepLKFPN** [mkdocs.yml:1-178]().
*   **Recognition**: Utilizes **SVTR** (Single-line Visual Text Recognition) variants.
*   **Performance**: PP-OCRv6 medium achieves +4.6% detection and +5.1% recognition accuracy over PP-OCRv5 [README.md:49]().

Sources: [README.md:47-78](), [mkdocs.yml:1-178]()

### PaddleOCR-VL
A Vision-Language Model (VLM) based document parsing solution. Unlike traditional pipeline-based OCR, it uses a unified multimodal architecture to recognize text, tables, formulas, and charts simultaneously.

*   **Architecture**: Composed of a **NaViT**-style dynamic resolution visual encoder and the **ERNIE-4.5** language model [README.md:40]().
*   **Capabilities**: Supports multiple languages and achieves 96.3% accuracy on **OmniDocBench** v1.6 [README.md:40]().
*   **Deployment**: Supports backends like `vLLM`, `SGLang`, and `MLX-VLM` [mkdocs.yml:81-178]().

Sources: [README.md:40](), [mkdocs.yml:81-178]()

### PP-StructureV3
The document analysis pipeline designed for structured information extraction. It handles layout analysis, table recognition, and document element parsing.

*   **Components**: Includes layout detection and table recognition modules [mkdocs.yml:81-178]().
*   **Features**: Supports reading order recovery and conversion to Markdown/JSON [README.md:41]().

Sources: [README.md:41](), [mkdocs.yml:81-178]()

### PP-ChatOCRv4
An intelligent document understanding pipeline that combines Hybrid LLM + MLLM + OCR architectures, integrating **ERNIE** for precise key information extraction and vector retrieval.

*   **Implementation**: Document understanding and RAG integration modules [README.md:32](), [docs/index.en.md:41]().

Sources: [README.md:32](), [docs/index.en.md:41]()

### HPD-Parsing
A lightweight vision-language model designed for high-throughput document parsing.
*   **Paradigm**: Uses hierarchical parallel decoding and **Progressive Multi-Token Prediction (P-MTP)** [README.md:66]().
*   **Throughput**: Achieves peak throughput of 4,752 tokens/s on public benchmarks [README.md:66]().

Sources: [README.md:65-66]()

---

## Technical Terminology & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **PaddleX** | Unified development toolkit integrating PaddleOCR models and pipelines. | [README.md:1-69]() |
| **PPLCNetV4** | Unified lightweight backbone architecture introduced in PP-OCRv6. | [README.md:24]() |
| **RepLKFPN** | Re-parameterized Large Kernel FPN used in modern detection networks. | [mkdocs.yml:1-178]() |
| **DB (Differentiable Binarization)** | A text detection algorithm that performs binarization within the network. | [ppocr/data/imaug/label_ops.py:49-80]() |
| **CRNN** | Convolutional Recurrent Neural Network; a classic baseline for sequence recognition. | [tools/eval.py:35-178]() |
| **SVTR** | Single-line Visual Text Recognition; a transformer-based recognition model. | [tools/eval.py:84-94]() |
| **SLANet / SLANeXt** | Structure-Line Alignment Network; used for high-precision table structure recognition. | [mkdocs.yml:81-178]() |
| **CTC** | Connectionist Temporal Classification; a loss function used for sequence alignment without explicit alignment. | [ppocr/postprocess/rec_postprocess.py:144-180]() |
| **TPS** | Thin Plate Spline; a spatial transformation module used to rectify curved text. | [tools/eval.py:84-94]() |
| **TEDS** | Tree Edit Distance-based Similarity; the primary evaluation metric for table recognition. | [mkdocs.yml:81-178]() |
| **KIE (SER/RE)** | Key Information Extraction. **SER**: Semantic Entity Recognition; **RE**: Relation Extraction. | [ppocr/utils/save_load.py:66-108]() |
| **AMP** | Automatic Mixed Precision training. Configured via `use_amp` in global training settings. | [tools/eval.py:131-153]() |
| **EMA** | Exponential Moving Average of model weights used during training for stability. | [ppocr/utils/save_load.py:166-181]() |
| **TIPC** | Test Intelligence Project Control; the standard cross-platform test and benchmarking framework. | [mkdocs.yml:81-178]() |
| **HPI** | High-Performance Inference. Refers to optimizations like TensorRT integration and dynamic shape handling. | [mkdocs.yml:81-178]() |
| **OmniDocBench** | A benchmark suite for evaluating document parsing models, particularly VLMs. | [README.md:40]() |
| **NaViT** | Native Vision Transformer; a dynamic resolution visual encoder architecture used in PaddleOCR-VL. | [README.md:40]() |
| **ERNIE** | Enhanced Representation through kNowledge IntEgration; foundational LLM family integrated for chat and understanding. | [README.md:40]() |
| **VLM / MLLM** | Vision-Language Model / Multimodal Large Language Model. | [README.md:40]() |
| **MCP** | Model Context Protocol; server protocol integration for AI Agent applications. | [mkdocs.yml:81-178]() |
| **LMDB** | Lightning Memory-Mapped Database; format used for high-speed training data disk access. | [tools/program.py:44-73]() |
| **FPN** | Feature Pyramid Network; modular component used for multi-scale feature fusion. | [tools/train.py:31-46]() |
| **PP-TableMagic** | Advanced table recognition model module used in PP-StructureV3. | [mkdocs.yml:81-178]() |
| **UVDoc** | High-precision text image unwarping model module. | [mkdocs.yml:81-178]() |
| **imaug** | Internal data augmentation package containing data transformation operators. | [ppocr/data/imaug/label_ops.py:1-48]() |
| **PaddleSlim** | Model compression toolkit used for quantization (PACT) and pruning (FPGM). | [README.md:1-69]() |
| **PACT** | Parameterized Clipping Activation for quantization-aware training. | [README.md:1-69]() |
| **FPGM** | Filter Pruning via Geometric Median for model pruning. | [README.md:1-69]() |
| **Paddle2ONNX** | Official conversion tool for exporting PaddlePaddle models to ONNX runtime format. | [mkdocs.yml:81-178]() |
| **P-MTP** | Progressive Multi-Token Prediction paradigm used in high-throughput document parsing (HPD-Parsing). | [README.md:66]() |

Sources: [README.md:40-112](), [tools/eval.py:35-178](), [mkdocs.yml:81-178](), [ppocr/utils/save_load.py:66-181](), [ppocr/data/imaug/label_ops.py:1-80]()

---

## Code Entity Space Mapping

### Pipeline Architecture
The following diagram maps high-level system names to internal code modules and classes used for inference and model building.

**Diagram: Pipeline Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph Natural_Language_Space
        PPOCR["PP-OCRv6_Pipeline"]
        PPSTR["PP-StructureV3_Pipeline"]
        PPOVL["PaddleOCR-VL"]
        HPDP["HPD-Parsing"]
    end

    subgraph Code_Entity_Space
        PPOCR --> DET_HEAD["ppocr/data/imaug/label_ops.py:DetLabelEncode"]
        PPOCR --> REC_BACKBONE["tools/train.py:main"]
        
        PPSTR --> LAYOUT_MODEL["mkdocs.yml:mkdocs"]
        PPSTR --> TABLE_MODEL["tools/eval.py:main"]
        
        PPOVL --> VLM_ARCH["README.md:PaddleOCR-VL"]
        HPDP --> P_MTP["README.md:HPD-Parsing"]
    end
```
Sources: [README.md:40-66](), [tools/train.py:31-46](), [tools/eval.py:35-178](), [mkdocs.yml:81-178]()

### Training Lifecycle
The training system is driven by `tools/program.py` and `tools/train.py`, managing the execution workflow from configuration loading to optimization.

**Diagram: Training Workflow Architecture and Code Entities**
```mermaid
graph LR
    subgraph Configuration_Input
        YML["YAML_Config"]
    end

    subgraph Execution_Engine
        YML --> LOAD_CONFIG["tools/program.py:load_config"]
        LOAD_CONFIG --> BUILD_MODEL["tools/train.py:main"]
        LOAD_CONFIG --> BUILD_DATALOADER["tools/program.py:check_device"]
        LOAD_CONFIG --> BUILD_LOSS["tools/train.py:main"]
        LOAD_CONFIG --> BUILD_OPTIMIZER["tools/train.py:main"]
        
        BUILD_MODEL --> TRAIN_FUNC["tools/train.py:main"]
        BUILD_DATALOADER --> TRAIN_FUNC
        BUILD_LOSS --> TRAIN_FUNC
        BUILD_OPTIMIZER --> TRAIN_FUNC
        
        TRAIN_FUNC --> SAVE_MODEL["ppocr/utils/save_load.py:load_model"]
        TRAIN_FUNC --> EXPORT_MODEL["tools/export_model.py:main"]
    end
```
Sources: [tools/program.py:44-115](), [tools/train.py:31-46](), [ppocr/utils/save_load.py:66-69](), [tools/export_model.py:28-37]()

---

## Data & Processing Concepts

### Label Encoding
The codebase uses dedicated encoder classes to transform raw bounding box coordinates and text strings into training tensors:
*   **Detection**: `DetLabelEncode` parses JSON points and transcriptions, handling polygon expansion and NaN coordinate masking [ppocr/data/imaug/label_ops.py:49-80]().
*   **Recognition**: `CTCLabelEncode` maps text strings to character index sequences using a dictionary, adding a blank token for CTC loss [ppocr/data/imaug/label_ops.py:173-196]().
*   **Classification**: `ClsLabelEncode` maps discrete orientation string labels to integer indices [ppocr/data/imaug/label_ops.py:36-46]().

Sources: [ppocr/data/imaug/label_ops.py:36-196]()

### Dictionary & Decoding
*   **BaseRecLabelDecode**: Base class for converting model output classification indices back into readable text strings, handling case normalization and Arabic script inversion [ppocr/postprocess/rec_postprocess.py:23-52]().
*   **character_dict_path**: Configuration parameter specifying the path to the character set text file. Defaults to basic lowercase letters and digits if omitted [ppocr/postprocess/rec_postprocess.py:26](), [ppocr/data/imaug/label_ops.py:120-127]().

Sources: [ppocr/postprocess/rec_postprocess.py:23-52](), [ppocr/data/imaug/label_ops.py:120-127]()

### Inference Configuration
*   **utility.py**: Contains argument parsers and initialization functions which define the parameter space for inference engines.

Sources: [tools/program.py:44-73]()