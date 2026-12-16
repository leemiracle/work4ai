<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 8 Deployment and Distribution · fetched 2026-11-19 -->

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-arm64](docker/Dockerfile-arm64)
- [docker/Dockerfile-conda](docker/Dockerfile-conda)
- [docker/Dockerfile-cpu](docker/Dockerfile-cpu)
- [docker/Dockerfile-jetson-jetpack4](docker/Dockerfile-jetson-jetpack4)
- [docker/Dockerfile-jetson-jetpack5](docker/Dockerfile-jetson-jetpack5)
- [docker/Dockerfile-jetson-jetpack6](docker/Dockerfile-jetson-jetpack6)
- [docker/Dockerfile-jupyter](docker/Dockerfile-jupyter)
- [docker/Dockerfile-python](docker/Dockerfile-python)
- [docker/Dockerfile-runner](docker/Dockerfile-runner)
- [docker/Dockerfile-runner-cpu](docker/Dockerfile-runner-cpu)
- [docs/en/guides/export-non-yolo-models.md](docs/en/guides/export-non-yolo-models.md)
- [docs/en/reference/utils/export/tensorflow.md](docs/en/reference/utils/export/tensorflow.md)
- [ultralytics/nn/backends/base.py](ultralytics/nn/backends/base.py)
- [ultralytics/nn/backends/rknn.py](ultralytics/nn/backends/rknn.py)
- [ultralytics/nn/backends/tensorrt.py](ultralytics/nn/backends/tensorrt.py)
- [ultralytics/utils/export/coreml.py](ultralytics/utils/export/coreml.py)
- [ultralytics/utils/export/engine.py](ultralytics/utils/export/engine.py)
- [ultralytics/utils/export/executorch.py](ultralytics/utils/export/executorch.py)
- [ultralytics/utils/export/imx.py](ultralytics/utils/export/imx.py)
- [ultralytics/utils/export/litert.py](ultralytics/utils/export/litert.py)
- [ultralytics/utils/export/mnn.py](ultralytics/utils/export/mnn.py)
- [ultralytics/utils/export/ncnn.py](ultralytics/utils/export/ncnn.py)
- [ultralytics/utils/export/openvino.py](ultralytics/utils/export/openvino.py)
- [ultralytics/utils/export/rknn.py](ultralytics/utils/export/rknn.py)
- [ultralytics/utils/export/tensorflow.py](ultralytics/utils/export/tensorflow.py)

</details>



This document covers the deployment and distribution infrastructure of the Ultralytics YOLO repository. It explains how trained PyTorch models are exported to 20+ deployment formats, packaged into Docker containers, distributed via PyPI, and deployed to specialized hardware. This includes the export system architecture, format-specific optimizations, containerization strategies, and platform-specific deployment pipelines for NVIDIA Jetson, Raspberry Pi, Sony IMX500, and Axelera AI.

For information about model training and checkpointing, see [Training System](#4). For inference using deployed models, see [Inference and Prediction](#5).

## Deployment Architecture Overview

The Ultralytics deployment system provides multiple distribution channels to support diverse deployment targets ranging from cloud servers to edge devices. The architecture separates model export (PyTorch → target format conversion), packaging (Docker/PyPI distribution), and platform-specific deployment.

### Deployment Logic and Code Entities

The following diagram bridges high-level deployment concepts to the specific classes and workflows defined in the codebase.

```mermaid
graph TB
    subgraph "Source Models"
        [PTModel] -- "yolo26n.pt" --> [ModelClass]
    end
    
    subgraph "Export System"
        [ModelClass] -- "model.export()" --> [Exporter]
        [Exporter] -- "registry" --> [export_formats]
    end
    
    subgraph "Distribution Infrastructure"
        [pyproject.toml] -- "metadata" --> [PyPI]
        [Dockerfile] -- "build" --> [DockerHub]
    end
    
    subgraph "Target Runtimes"
        [AutoBackend] -- "detects" --> [FormatSuffix]
        [FormatSuffix] -- "loads" --> [Backends]
    end
    
    [export_formats] --> [FormatSuffix]
    [PyPI] --> [AutoBackend]
    [DockerHub] --> [CloudGPU]
    
    [ModelClass] ["Model Class<br/>ultralytics/engine/model.py"]
    [Exporter] ["Exporter Class<br/>ultralytics/engine/exporter.py"]
    [export_formats] ["export_formats()<br/>ultralytics/engine/exporter.py"]
    [AutoBackend] ["AutoBackend Class<br/>ultralytics/nn/autobackend.py"]
    [Backends] ["nn/backends/ modules<br/>ultralytics/nn/autobackend.py"]
```

**Sources:** [ultralytics/engine/exporter.py:143-145](), [ultralytics/nn/autobackend.py:90-143](), [ultralytics/engine/model.py:31-81](), [pyproject.toml:26-37]()

## Export Formats and Optimization

The model export system is centered around the `Exporter` class, which handles the conversion of PyTorch weights into optimized runtimes [ultralytics/engine/exporter.py:143-210](). The `export_formats()` function defines the registry of supported formats, their file suffixes, and valid optimization arguments [ultralytics/engine/exporter.py:143-210](). The system supports precision levels including FP32, FP16, and INT8 via the `quantize` argument [ultralytics/engine/exporter.py:154-181]().

Specific export functions such as `torch2onnx` [ultralytics/utils/export/engine.py:80-123](), `torch2openvino` [ultralytics/utils/export/openvino.py:13-79](), and `onnx2saved_model` [ultralytics/utils/export/tensorflow.py:67-95]() handle the underlying library calls for format conversion and quantization.

For details, see [Export Formats and Optimization](#8.1).

### Supported Export Matrix

The following formats are supported for export via the CLI or Python API.

| Format | Argument | Suffix | Optimization Support |
|--------|----------|--------|----------------------|
| ONNX | `onnx` | `.onnx` | batch, dynamic, quantize, opset, simplify, nms |
| OpenVINO | `openvino` | `_openvino_model/` | batch, dynamic, quantize, nms |
| TensorRT | `engine` | `.engine` | batch, dynamic, quantize, simplify, nms |
| CoreML | `coreml` | `.mlpackage` | batch, dynamic, quantize, nms |
| LiteRT (TFLite) | `litert` | `.tflite` | batch, quantize, nms |
| NCNN | `ncnn` | `_ncnn_model/` | batch, quantize |
| IMX | `imx` | `_imx_model/` | int8, nms |
| Axelera | `axelera` | `_axelera_model/` | int8 |
| DeepX | `deepx` | `_deepx_model/` | int8 |

**Sources:** [ultralytics/engine/exporter.py:143-210](), [ultralytics/engine/exporter.py:5-27]()

## Docker Deployment

Ultralytics provides a comprehensive set of Docker images tailored for different hardware architectures and software environments. The primary image is `ultralytics/ultralytics:latest`, which is CUDA-optimized for YOLO single/multi-GPU training and inference, using `pytorch/pytorch:2.11.0-cuda12.8-cudnn9-runtime` as a base [docker/Dockerfile:3-7]().

For details, see [Docker Deployment](#8.2).

### Docker Image Hierarchy

The hierarchy is built from various base images to optimize for size (CPU-only) or performance (CUDA/Jetson).

```mermaid
graph TD
    [PyTorchBase] -- "FROM" --> [Latest]
    [PythonBase] -- "FROM" --> [CPUImg]
    [UbuntuBase] -- "FROM" --> [ARMImg]
    [L4TBase] -- "FROM" --> [Jetson]

    [Latest] ["ultralytics:latest<br/>CUDA 12.8 Runtime"]
    [CPUImg] ["ultralytics:latest-cpu<br/>Python 3.13 Slim"]
    [ARMImg] ["ultralytics:latest-arm64<br/>Ubuntu 24.04 ARM"]
    [Jetson] ["ultralytics:latest-jetson-jetpack6<br/>L4T R36.4.0"]
    
    [PyTorchBase] ["pytorch/pytorch:2.11.0-cuda12.8<br/>docker/Dockerfile"]
    [PythonBase] ["python:3.13-slim-trixie<br/>docker/Dockerfile-python"]
    [UbuntuBase] ["arm64v8/ubuntu:24.04<br/>docker/Dockerfile-arm64"]
    [L4TBase] ["nvcr.io/nvidia/l4t-jetpack:r36.4.0<br/>docker/Dockerfile-jetson-jetpack6"]
```

**Sources:** [docker/Dockerfile:7](), [docker/Dockerfile-cpu:7](), [docker/Dockerfile-arm64:9](), [docker/Dockerfile-python:6](), [docker/Dockerfile-jetson-jetpack6:7]()

## Platform-Specific Deployment

The repository includes specialized logic for various edge platforms. The `AutoBackend` system facilitates seamless transitions by dynamically mapping file extensions to backend classes such as `RKNNBackend`, `AxeleraBackend`, or `DeepXBackend` [ultralytics/nn/autobackend.py:145-169](). Specific Dockerfiles are provided for Jetson JetPack 4, 5, and 6 to ensure compatibility with NVIDIA's L4T (Linux for Tegra) runtimes [docker/Dockerfile-jetson-jetpack6:3-7](), [docker/Dockerfile-jetson-jetpack4:3-7]().

For details, see [Platform-Specific Deployment](#8.3).

### Hardware Support Summary

| Platform | Recommended Format | Acceleration Hardware |
|----------|--------------------|-----------------------|
| NVIDIA Jetson | TensorRT (`.engine`) | GPU, DLA [ultralytics/utils/export/engine.py:12]() |
| Raspberry Pi | NCNN (`_ncnn_model`) | ARM CPU (SIMD) [docker/Dockerfile-arm64:4]() |
| Intel Platforms | OpenVINO (`_openvino_model`) | CPU, iGPU, NPU [ultralytics/utils/export/openvino.py:13-22]() |
| Rockchip | RKNN (`_rknn_model`) | NPU [ultralytics/utils/export/rknn.py:1-10]() |
| Sony IMX500 | IMX (`_imx_model`) | On-chip AI [ultralytics/utils/export/imx.py:1-10]() |
| Axelera | Axelera (`_axelera_model`) | Metis NPU [ultralytics/engine/exporter.py:25]() |

**Sources:** [ultralytics/nn/autobackend.py:145-169](), [ultralytics/engine/exporter.py:5-27](), [docker/Dockerfile-jetson-jetpack6:4]()

## PyPI Package Publishing

The distribution of the `ultralytics` package is managed via `pyproject.toml`. The package includes essential dependencies like `numpy`, `opencv-python`, and `torch` [pyproject.toml:64-79](), with optional dependency groups for different export runtimes such as `export-tensorflow`, `export-coreml`, and `export-deepx` [pyproject.toml:82-141]().

For details, see [PyPI Package Publishing](#8.4).

### Automated Distribution Pipeline

The project uses `setuptools` as the build backend [pyproject.toml:21-23](). The version is managed dynamically [pyproject.toml:28](), typically defined in the package root [ultralytics/__init__.py:3](). Automated workflows trigger on version increments to build wheels and source distributions using trusted publishing via GitHub Actions OIDC.

**Sources:** [pyproject.toml:21-37](), [ultralytics/__init__.py:3]()

---

