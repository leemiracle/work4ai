<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/MinerU · page 3 Model Subsystems · fetched 2026-11-19 -->

# Model Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/cli/mineru-kit-models.md](docs/next/cli/mineru-kit-models.md)
- [docs/next/decisions/0025-model-download-local-dir.md](docs/next/decisions/0025-model-download-local-dir.md)
- [mineru/model/_download_manifest.py](mineru/model/_download_manifest.py)
- [mineru/model/_manifest_upgrade.py](mineru/model/_manifest_upgrade.py)
- [mineru/model/download.py](mineru/model/download.py)
- [mineru/model/registry.py](mineru/model/registry.py)
- [mineru/model/runtime/__init__.py](mineru/model/runtime/__init__.py)
- [mineru/model/runtime/hybrid.py](mineru/model/runtime/hybrid.py)
- [mineru/model/runtime/onnx.py](mineru/model/runtime/onnx.py)
- [mineru/model/table/rec/slanet_plus/table_structure_utils.py](mineru/model/table/rec/slanet_plus/table_structure_utils.py)
- [mineru/model/table/rec/unet_table/utils.py](mineru/model/table/rec/unet_table/utils.py)
- [tests/unittest/test_directml_runtime.py](tests/unittest/test_directml_runtime.py)
- [tests/unittest/test_model_file_manifest.py](tests/unittest/test_model_file_manifest.py)
- [tests/unittest/test_model_manifest_upgrade.py](tests/unittest/test_model_manifest_upgrade.py)
- [tests/unittest/test_model_readiness.py](tests/unittest/test_model_readiness.py)
- [tests/unittest/test_models_download_utils.py](tests/unittest/test_models_download_utils.py)
- [tests/unittest/test_modelscope_revision.py](tests/unittest/test_modelscope_revision.py)
- [tests/unittest/test_table_onnx_runtime.py](tests/unittest/test_table_onnx_runtime.py)

</details>



MinerU utilizes a collection of specialized machine learning models to perform document decomposition and understanding. These models are organized under `mineru/model/` and are managed as atomic units, supporting independent ONNX and PyTorch backends, hardware device detection, memory management, and multi-engine VLM execution.

This page provides a high-level overview of the model subsystems and their orchestration. For deep technical details, refer to the child pages linked throughout this document.

## Subsystem Architecture & Registry Flow

The following diagram maps user configurations and environment probes to concrete code entities responsible for selecting model repositories and resolving model backends.

Title: "Model Registry and Runtime Resolution Architecture"
```mermaid
graph TD
    ConfigInput["User Configuration or Environment Variables"] --> BackendResolver["small_model_repo() mineru/model/registry.py"]
    BackendResolver --> SmallRepo["MINERU_4_MODELS_ONNX mineru/model/registry.py"]
    BackendResolver --> TorchRepo["MINERU_4_MODELS_TORCH mineru/model/registry.py"]
    VLMSelector["vlm_model_repo() mineru/model/registry.py"] --> VLMRepo["MINERU_2_5_PRO_2605_1_2B_GGUF mineru/model/registry.py"]
    SmallRepo --> LayoutOnnx["PPDocLayoutV2LayoutModelONNX mineru/model/layout/pp_doclayout_v2_onnx.py"]
    TorchRepo --> LayoutTorch["PPDocLayoutV2LayoutModel mineru/model/layout/pp_doclayoutv2.py"]
```
Sources: [mineru/model/registry.py:15-113](), [mineru/model/layout/pp_doclayoutv2.py:54-92](), [mineru/model/layout/pp_doclayout_v2_onnx.py:33-78]()

## Model Registry, Runtime, Device & Memory Management

The `mineru/model/registry.py` module defines model repository wrappers such as `MINERU_4_MODELS_TORCH`, `MINERU_4_MODELS_ONNX`, `MINERU_2_5_PRO_2605_1_2B`, and `MINERU_2_5_PRO_2605_1_2B_GGUF` [mineru/model/registry.py:15-84](). These map deployment tiers and engine choices to concrete remote repositories and paths.

Device detection, backend selection, and memory management handle platform-specific hardware adapters, ONNX session creation (`ort_session`), and memory budgeting across PyTorch and ONNX runtimes.

Sources: [mineru/model/registry.py:15-84](), [mineru/model/layout/pp_doclayout_v2_onnx.py:24-69]()

## Model Families Overview

The execution flow branches from layout detection into specialized atomic models for table recognition, OCR, formula recognition, and VLM processing.

Title: "Model Family Code Entity Mapping"
```mermaid
graph TD
    RawImage["Raw Document Page Image"] --> LayoutModel["PPDocLayoutV2LayoutModelONNX mineru/model/layout/pp_doclayout_v2_onnx.py"]
    LayoutModel --> PostProcessor["PPDocLayoutV2PostProcessor mineru/model/layout/pp_doclayout_v2_base.py"]
    PostProcessor --> FormulaDecode["UniMERNetImgDecode mineru/model/mfr/pp_formulanet/processors.py"]
    PostProcessor --> FormulaHead["AttentionMaskConverter mineru/model/_internal/pytorchocr/modeling/heads/rec_formulanet_head.py"]
    PostProcessor --> Backbone["DiverseBranchBlock mineru/model/_internal/pytorchocr/modeling/backbones/rec_pphgnetv2.py"]
```
Sources: [mineru/model/layout/pp_doclayout_v2_base.py:132-168](), [mineru/model/layout/pp_doclayout_v2_onnx.py:33-44](), [mineru/model/mfr/pp_formulanet/processors.py:17-50](), [mineru/model/_internal/pytorchocr/modeling/backbones/rec_pphgnetv2.py:193-230](), [mineru/model/_internal/pytorchocr/modeling/heads/rec_ppformulanet_head.py:43-68]()

### 3.1. Layout Detection & Model Runtime
Layout analysis uses PP-DocLayoutV2 (supporting both PyTorch `PPDocLayoutV2LayoutModel` [mineru/model/layout/pp_doclayoutv2.py:54-92]() and ONNX `PPDocLayoutV2LayoutModelONNX` [mineru/model/layout/pp_doclayout_v2_onnx.py:33-78]() variants) via model registry paths [mineru/model/registry.py:23,50-51](). It detects functional bounding boxes, reading order sequences, and structure tags across various hardware targets, sharing post-processing logic in `PPDocLayoutV2PostProcessor` [mineru/model/layout/pp_doclayout_v2_base.py:132-168]().

For details, see [Layout Detection & Model Runtime](#3.1).

Sources: [mineru/model/registry.py:23,50-51](), [mineru/model/layout/pp_doclayoutv2.py:54-92](), [mineru/model/layout/pp_doclayout_v2_base.py:132-168](), [mineru/model/layout/pp_doclayout_v2_onnx.py:33-78]()

### 3.2. Table Recognition
Table structure recognition utilizes a dual-path approach: wired tables are processed via UNet-based models (`unet_structure`), while wireless tables use SlanetPlus variants (`slanet_plus`). Table classification and orientation correction are handled by dedicated table classifiers (`paddle_table_cls`) registered in model definitions [mineru/model/registry.py:27-29,60-62]().

For details, see [Table Recognition](#3.2).

Sources: [mineru/model/registry.py:27-29,60-62]()

### 3.3. OCR Engine
Text recognition is powered by the PaddleOCR-to-PyTorch port under `mineru/model/_internal/pytorchocr` and PP-OCRv6 ONNX models defined in the registry (`ocr_det`, `ocr_rec`, `seal_det`) [mineru/model/registry.py:52-57](). It handles batch detection and recognition, seal detection, and image warping.

For details, see [OCR Engine](#3.3).

Sources: [mineru/model/registry.py:52-57]()

### 3.4. Formula Recognition (MFD/MFR)
Mathematical formulas are recognized using UniMERNet and PP-FormulaNet variants (`pp_formulanet_plus_m_weights`, `pp_formulanet_plus_m_config`). The `UniMERNetImgDecode` class handles image preprocessing for these models, including cropping, resizing, and padding [mineru/model/mfr/pp_formulanet/processors.py:17-50](), alongside sequence and attention model outputs under `mineru/model/_internal/pytorchocr/modeling/heads/rec_ppformulanet_head.py` [mineru/model/_internal/pytorchocr/modeling/heads/rec_ppformulanet_head.py:43-68]().

For details, see [Formula Recognition (MFD/MFR)](#3.4).

Sources: [mineru/model/mfr/pp_formulanet/processors.py:17-50](), [mineru/model/_internal/pytorchocr/modeling/heads/rec_ppformulanet_head.py:43-68]()

### 3.5. VLM Models & Servers
Vision-Language Models (such as MinerU2.5-Pro) are orchestrated via `mineru/model/vlm` runtime and selector logic supporting backends like `llama.cpp` (GGUF), `vLLM`, `LMDeploy`, and `MLX`, mapped through repository configurations [mineru/model/registry.py:67-77,93-98]().

For details, see [VLM Models & Servers](#3.5).

Sources: [mineru/model/registry.py:67-77,93-98]()

---

