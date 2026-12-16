<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · page 1 Overview · fetched 2026-11-19 -->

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

