<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · page 5 Model Compression and Optimization · fetched 2026-11-19 -->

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

