<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/DeepStream · page 8 Tools & Developer Utilities · fetched 2026-11-22 -->

# Tools & Developer Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [includes/.gitkeep](includes/.gitkeep)
- [src/.gitkeep](src/.gitkeep)
- [src/apps/.gitkeep](src/apps/.gitkeep)
- [src/gst-plugins/.gitkeep](src/gst-plugins/.gitkeep)
- [src/service-maker/.gitkeep](src/service-maker/.gitkeep)
- [src/utils/.gitkeep](src/utils/.gitkeep)
- [tools/.gitkeep](tools/.gitkeep)
- [tools/auto-magic-calib/compose/ms/compose.yml](tools/auto-magic-calib/compose/ms/compose.yml)
- [tools/auto-magic-calib/compose/ui/compose.yml](tools/auto-magic-calib/compose/ui/compose.yml)
- [tools/deepstream-otelcol/start-collector.sh](tools/deepstream-otelcol/start-collector.sh)
- [tools/inference_builder/builder/samples/README.md](tools/inference_builder/builder/samples/README.md)
- [tools/inference_builder/builder/samples/changenet/Dockerfile](tools/inference_builder/builder/samples/changenet/Dockerfile)
- [tools/inference_builder/builder/samples/cradio/Dockerfile](tools/inference_builder/builder/samples/cradio/Dockerfile)
- [tools/inference_builder/builder/samples/cradio/prepare_engine.sh](tools/inference_builder/builder/samples/cradio/prepare_engine.sh)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile](tools/inference_builder/builder/samples/ds_app/Dockerfile)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile.dgxspark](tools/inference_builder/builder/samples/ds_app/Dockerfile.dgxspark)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile.tegra](tools/inference_builder/builder/samples/ds_app/Dockerfile.tegra)
- [tools/inference_builder/builder/samples/dummy/Dockerfile](tools/inference_builder/builder/samples/dummy/Dockerfile)

</details>



The `tools/` directory contains a collection of specialized utilities designed to streamline the DeepStream development lifecycle. These tools range from visual pipeline configurators and model-specific export scripts to automated host provisioning, quantization tools, and automated multi-camera calibration toolchains. This page provides a high-level overview of these utilities and how they integrate with the broader DeepStream ecosystem.

For details, see the child pages:
- [YOLO Integration Tools](#8.1)
- [SAM2 ONNX/TensorRT Export](#8.2)
- [Inference Builder](#8.3)
- [AutoMagicCalib Camera Calibration](#8.4)

---

### Toolchain Overview

The following diagram illustrates the relationship between the developer utilities and the DeepStream runtime components, bridging natural language and configuration spaces to code entities.

**Developer Toolchain Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageAndConfigurationSpace"
        PROMPT["UserRequirementsOrPrompts"]
        YAML_CONFIG["YAML_Pipeline_Config"]
        CALIB_DATA["Calibration_Matrices"]
    end

    subgraph "CodeAndToolEntitySpace"
        INF_BUILDER["tools/inference_builder"]
        YOLO_TOOLS["tools/yolo_deepstream"]
        SAM2_EXPORT["tools/sam2-onnx-tensorrt"]
        MAGIC_CALIB["tools/auto-magic-calib"]
        ANSIBLE["Ansible_Playbooks"]
    end

    subgraph "DeepStreamRuntimeSpace"
        NVINFER["gst-nvinfer"]
        NVTRACKER["gst-nvtracker"]
        PIPELINE["GStreamer_Pipeline"]
    end

    PROMPT --> INF_BUILDER
    INF_BUILDER --> PIPELINE
    YAML_CONFIG --> PIPELINE
    YOLO_TOOLS --> NVINFER
    SAM2_EXPORT --> NVTRACKER
    CALIB_DATA --> MAGIC_CALIB
    MAGIC_CALIB --> NVTRACKER
    ANSIBLE -->|Provision| DeepStream_Host
```
Sources: [.gitmodules:3](), [tools/yolo_deepstream/README.md:10-15]()

---

### YOLO Integration Tools
The `tools/yolo_deepstream/` directory provides a comprehensive suite for deploying various YOLO architectures (v4 through v11) within DeepStream. It addresses the gap between raw PyTorch models and optimized TensorRT engines.

*   **deepstream_yolo**: Contains custom output layer parsers for YOLO models and scripts like `build_DLA_engine.sh` for Deep Learning Accelerator (DLA) optimization [tools/yolo_deepstream/README.md:13-14](), [tools/yolo_deepstream/README.md:106]().
*   **yolov7_qat**: A specialized tool for Quantization-Aware Training. It uses the `pytorch-quantization` library to insert Q/DQ nodes, ensuring optimal INT8 performance and accuracy under TensorRT [tools/yolo_deepstream/yolov7_qat/README.md:42-52]().
*   **tensorrt_yolo**: A standalone C++ application for validating YOLO engines on COCO datasets or processing local video files outside of a full GStreamer pipeline [tools/yolo_deepstream/README.md:10-11]().

For details, see [YOLO Integration Tools](#8.1).

Sources: [.gitmodules:3](), [tools/yolo_deepstream/README.md:10-110]()

---

### SAM2 ONNX/TensorRT Export
The `tools/sam2-onnx-tensorrt/` utility is critical for users implementing the **MaskTracker** reference application. Segment Anything Model 2 (SAM2) consists of several complex sub-modules that must be exported individually to ONNX for TensorRT acceleration.

The tool handles the export of:
*   Image Encoder
*   Mask Decoder
*   Memory Attention & Memory Encoder

It includes helper scripts like `download_ckpts.sh` to retrieve the necessary Meta AI checkpoints (e.g., `sam2.1_hiera_tiny.pt`) before conversion [tools/sam2-onnx-tensorrt/checkpoints/download_ckpts.sh:40-44]().

For details, see [SAM2 ONNX/TensorRT Export](#8.2).

Sources: [.gitmodules:3](), [tools/sam2-onnx-tensorrt/checkpoints/download_ckpts.sh:35-50]()

---

### Inference Builder
The `tools/inference_builder/` framework offers declarative inference application generation. It uses schemas, Jinja templates, responders, an MCP server, and a comprehensive test suite (such as `builder/tests/test_docker_builds.py`) to build, test, and containerize custom DeepStream pipelines [tools/inference_builder/builder/samples/ds_app/Dockerfile.tegra:16-52]().

**Inference Builder Code Mapping**
```mermaid
graph TD
    subgraph "ConfigurationSpace"
        SCHEMA["App_YAML_Schema"]
        JINJA["Jinja_Templates"]
    end

    subgraph "CodeEntitySpace"
        BUILDER["tools/inference_builder"]
        TEST_SUITE["builder/tests/test_docker_builds.py"]
        CONTAINER["Docker_Containers"]
    end

    SCHEMA --> BUILDER
    JINJA --> BUILDER
    BUILDER --> TEST_SUITE
    TEST_SUITE --> CONTAINER
```
Sources: [tools/inference_builder/builder/tests/test_docker_builds.py:18-35](), [tools/inference_builder/builder/tests/README.md:1-15]()

For details, see [Inference Builder](#8.3).

Sources: [tools/inference_builder/builder/tests/README.md:1-25](), [tools/inference_builder/builder/tests/test_docker_builds.py:20-50]()

---

### AutoMagicCalib Camera Calibration
The `tools/auto-magic-calib` utility is an automated calibration microservice designed for multi-camera and single-camera systems. It estimates intrinsic and extrinsic camera parameters (including camera projection matrices and lens distortion coefficients) without traditional checkerboard patterns by analyzing natural object trajectories [tools/auto-magic-calib/README.md:1-7](). 

The service supports both a geometry-based approach (AMC) and a model-based approach (VGGT), exposing a REST API and a 7-step Web UI workflow for project setup, video configuration, parameters, rectification, manual alignment, execution, and results export [tools/auto-magic-calib/README.md:7-26](). As configured in `tools/auto-magic-calib/compose/ms/compose.yml`, the service deploys via Docker with NVIDIA GPU runtime support and model volume mounts [tools/auto-magic-calib/compose/ms/compose.yml:1-35]().

**Calibration Flow**
```mermaid
graph TD
    "Input_Video_Streams" --> "Feature_Detection"
    "Feature_Detection" --> "Extrinsic_Estimation"
    "Extrinsic_Estimation" --> "Intrinsic_Refinement"
    "Intrinsic_Refinement" --> CALIB_FILE["calibration.yml"]
    CALIB_FILE --> "MV3DT_Runtime"
```
Sources: [.gitmodules:3](), [tools/auto-magic-calib/README.md:3-26](), [tools/auto-magic-calib/compose/ms/compose.yml:1-35]()

For details, see [AutoMagicCalib Camera Calibration](#8.4).

Sources: [.gitmodules:3](), [tools/auto-magic-calib/README.md:1-30]()

---

### Host Provisioning & Inference Builder
DeepStream provides utilities to simplify the environment setup and pipeline design:

*   **Ansible Playbooks**: Located within the provisioning tools, these playbooks automate the installation of NVIDIA drivers, CUDA, TensorRT, and DeepStream dependencies on x86 and Jetson hosts.
*   **Inference Builder**: A visual tool (integrated via submodule) that allows developers to configure inference parameters and generate the necessary configuration files for `nvinfer` and `nvinferserver` [tools/inference_builder:8-10]().

Sources: [.gitmodules:3]()

---

### Custom Preprocessing Utilities
While often used within specific apps, the `nvdspreprocess_lib` provides a template for custom CUDA-accelerated preprocessing. This includes the `ROIConversion` class which supports various input formats (NV12, RGBA, RGB) and output layouts (CHW, HWC) with affine transformations [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:25-64]().

| Component | Class/Struct | Purpose |
| :--- | :--- | :--- |
| **ROI Task** | `struct Task` | Defines source coordinates, input/output dimensions, and affine matrices [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:66-81](). |
| **Conversion Engine** | `class ROIConversion` | Interface for adding tasks and executing them on a CUDA stream [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:83-87](). |
| **Data Writer** | `struct DataWriter` | Device-side templates for writing pixels in specific layouts like `HWC_RGB` or `CHW_BGR` [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.cu:118-154](). |

Sources: [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:23-96](), [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.cu:28-154]()

---

