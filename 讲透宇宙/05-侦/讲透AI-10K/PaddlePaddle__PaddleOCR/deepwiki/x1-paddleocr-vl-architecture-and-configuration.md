<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · extra page PaddleOCR-VL Architecture and Configuration · fetched 2026-11-19 -->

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

