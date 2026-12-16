<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/piper · page 7 Development · fetched 2026-11-25 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/requirements.txt](src/python/requirements.txt)
- [src/python_run/mypy.ini](src/python_run/mypy.ini)
- [src/python_run/pylintrc](src/python_run/pylintrc)
- [src/python_run/requirements.txt](src/python_run/requirements.txt)
- [src/python_run/requirements_dev.txt](src/python_run/requirements_dev.txt)

</details>



This page provides high-level guidance for developers contributing to the Piper text-to-speech system. It covers the project structure, development workflow, and the relationship between the C++ inference engine and the Python training pipeline.

For detailed instructions on setting up your local machine, see [Development Environment](#7.1). For specifics on linting, type checking, and test suites, see [Code Style and Testing](#7.2).

## Codebase Architecture

Piper is a hybrid codebase consisting of a high-performance C++ core for inference and a Python-based ecosystem for training, research, and high-level APIs.

### System Mapping: Logic to Code Entities

The following diagram bridges high-level system concepts to the specific code entities that implement them.

**Entity Mapping: Inference and Training**
```mermaid
graph TD
    subgraph "Inference Space (C++)"
        "piper_binary"["piper CLI [src/cpp/main.cpp]"]
        "PiperVoice"["PiperVoice Class [src/cpp/piper.hpp]"]
        "Synthesize"["Synthesize() [src/cpp/piper.cpp]"]
    end

    subgraph "Training & Tooling Space (Python)"
        "piper_train"["piper_train Module [src/python/piper_train/]"]
        "VitsModel"["VitsModel [src/python/piper_train/vits/model.py]"]
        "Export"["export_onnx.py [src/python/piper_train/export_onnx.py]"]
        "PythonRun"["piper-tts package [src/python_run/piper/]"]
    end

    "piper_binary" -- "calls" --> "PiperVoice"
    "PiperVoice" -- "executes" --> "Synthesize"
    "VitsModel" -- "exported via" --> "Export"
    "Export" -- "produces .onnx for" --> "PiperVoice"
    "PythonRun" -- "wraps" --> "piper_binary"
```
Sources: [src/python/piper_train/vits/model.py:1-20](), [src/python/piper_train/export_onnx.py:1-15](), [src/python_run/piper/__init__.py:1-10]()

## Development Environment Overview

Piper requires a multi-faceted environment to support its various components. Developers typically work within a Python virtual environment to manage dependencies for training and linting.

### Dependency Management
The project separates dependencies into runtime and development sets:
*   **Runtime Dependencies**: Necessary for model inference and training, including `onnxruntime`, `torch`, and `piper-phonemize` [src/python/requirements.txt:1-7]().
*   **Development Tools**: Used for maintaining code quality, such as `pylint`, `mypy`, and `black` [src/python_run/requirements_dev.txt:1-5]().

For a step-by-step setup guide, see [Development Environment](#7.1).

## Development Workflow

The workflow is designed to ensure that changes to the neural network architecture (Python/PyTorch) remain compatible with the optimized inference engine (C++/ONNX Runtime).

**Workflow: From Training to Inference**
```mermaid
graph LR
    subgraph "Research & Training"
        "DataPrep"["preprocess.py"]
        "Train"["piper_train"]
    end

    subgraph "Optimization"
        "CKPT"["PyTorch .ckpt"]
        "ONNX_Export"["export_onnx.py"]
    end

    subgraph "Distribution"
        "Model"["model.onnx"]
        "Config"["model.onnx.json"]
    end

    "DataPrep" --> "Train"
    "Train" --> "CKPT"
    "CKPT" --> "ONNX_Export"
    "ONNX_Export" --> "Model"
    "ONNX_Export" --> "Config"
```
Sources: [src/python/piper_train/export_onnx.py:1-50](), [src/python/piper_train/preprocess.py:1-20]()

## Standards and Quality Control

To maintain a consistent codebase across different languages and contributors, Piper enforces strict linting and testing protocols.

### Python Standards
Python code is governed by configurations that balance strictness with the practicalities of deep learning development.
*   **Static Analysis**: `pylint` is configured to ignore certain "too-many" metrics (e.g., `too-many-arguments`, `too-many-locals`) which are common in complex neural network implementations [src/python_run/pylintrc:12-20]().
*   **Type Checking**: `mypy` handles type safety, with specific overrides to ignore missing imports from binary dependencies like `onnxruntime` and `piper_phonemize` [src/python_run/mypy.ini:3-8]().

### Testing
Testing spans from C++ unit tests to Python-based validation of phonemization accuracy. For details on running these suites, see [Code Style and Testing](#7.2).

| Test Layer | Tools Used | Focus |
| :--- | :--- | :--- |
| **C++ Core** | `ctest` | Inference engine stability, memory safety |
| **Python API** | `pytest` | Wrapper logic, HTTP server endpoints |
| **Model Quality** | Test Sentences | Phoneme coverage, audio clarity |

Sources: [src/python_run/requirements_dev.txt:1-6](), [src/python_run/pylintrc:1-38](), [src/python_run/mypy.ini:1-8]()

---

