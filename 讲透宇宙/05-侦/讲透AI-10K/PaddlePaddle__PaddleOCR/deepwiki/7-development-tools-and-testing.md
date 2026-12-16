<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · page 7 Development Tools and Testing · fetched 2026-11-19 -->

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

