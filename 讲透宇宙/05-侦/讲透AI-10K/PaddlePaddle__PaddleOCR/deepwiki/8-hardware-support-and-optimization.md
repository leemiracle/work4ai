<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · page 8 Hardware Support and Optimization · fetched 2026-11-19 -->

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

