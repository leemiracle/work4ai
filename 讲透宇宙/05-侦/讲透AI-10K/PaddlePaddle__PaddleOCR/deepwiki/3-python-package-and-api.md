<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · page 3 Python Package and API · fetched 2026-11-19 -->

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

