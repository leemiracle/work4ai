<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 7 Model Export and Optimization · fetched 2026-11-19 -->

# Model Export and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/bicif_paraformer/export.py](examples/industrial_data_pretraining/bicif_paraformer/export.py)
- [examples/industrial_data_pretraining/bicif_paraformer/export.sh](examples/industrial_data_pretraining/bicif_paraformer/export.sh)
- [examples/industrial_data_pretraining/ct_transformer/export.sh](examples/industrial_data_pretraining/ct_transformer/export.sh)
- [examples/industrial_data_pretraining/paraformer/export.py](examples/industrial_data_pretraining/paraformer/export.py)
- [examples/industrial_data_pretraining/paraformer/export.sh](examples/industrial_data_pretraining/paraformer/export.sh)
- [examples/industrial_data_pretraining/paraformer_streaming/export.py](examples/industrial_data_pretraining/paraformer_streaming/export.py)
- [examples/industrial_data_pretraining/paraformer_streaming/export.sh](examples/industrial_data_pretraining/paraformer_streaming/export.sh)
- [funasr/bin/export.py](funasr/bin/export.py)
- [funasr/frontends/fused.py](funasr/frontends/fused.py)
- [funasr/models/bicif_paraformer/export_meta.py](funasr/models/bicif_paraformer/export_meta.py)
- [funasr/models/contextual_paraformer/export_meta.py](funasr/models/contextual_paraformer/export_meta.py)
- [funasr/models/fsmn_vad_streaming/export_meta.py](funasr/models/fsmn_vad_streaming/export_meta.py)
- [funasr/models/paraformer/cif_predictor.py](funasr/models/paraformer/cif_predictor.py)
- [funasr/models/paraformer/export_meta.py](funasr/models/paraformer/export_meta.py)
- [funasr/models/paraformer_streaming/export_meta.py](funasr/models/paraformer_streaming/export_meta.py)
- [funasr/models/seaco_paraformer/export_meta.py](funasr/models/seaco_paraformer/export_meta.py)
- [funasr/utils/export_utils.py](funasr/utils/export_utils.py)
- [runtime/python/libtorch/funasr_torch/utils/timestamp_utils.py](runtime/python/libtorch/funasr_torch/utils/timestamp_utils.py)

</details>



This page provides a high-level overview of the FunASR model export and optimization framework designed to transform trained ASR models into production-ready formats. It guides users through the main concepts of model export, format options, and optimization strategies while linking to detailed child pages for in-depth instructions.

## Purpose and Scope

FunASR's export system enables the conversion of PyTorch ASR models into efficient runtime formats tailored for deployment. The process focuses on:

- Translating model architectures into interoperable formats such as ONNX, TorchScript, and BladeDisc.
- Applying quantization and precision optimizations like INT8 and FP16 to improve inference speed and reduce model size.
- Supporting encoder-decoder style models with customized export behaviors.
- Offering GPU-specific and CPU-specific optimizations.
- Handling dynamic input shapes and associated export metadata.

This page serves as a navigation hub to the export and optimization child pages:

- For details on format conversions including ONNX and TorchScript export, visit **Export System (ONNX/TorchScript)** (#7.1).
- For model quantization techniques and optimization strategies, refer to **Quantization and Optimization** (#7.2).

## Export System Architecture

The export system centers around a main export dispatcher function that delegates to format-specific exporters. Models register or provide custom export configurations via `export_meta.py` helper modules, which define how to prepare models for conversion, how to generate dummy inputs for tracing, and how to specify input/output metadata.

Key components involved include:

- `export_utils.export()`: Main dispatch function that invokes exporters based on user parameters.
- Format exporter functions like `_onnx`, `_torchscripts`, `_bladedisc_opt_for_encdec`.
- Model-specific export rebuild functions such as `export_rebuild_model()` that inject export-related methods into model classes.
- Quantization utilities integrated with ONNXRuntime quantization.

### High-Level Export Flow and Code Entities

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["funasr.bin.export<br/>main_hydra()"]
        PythonAPI["AutoModel.export()<br/>Python API"]
    end
    
    subgraph "Core Export System [funasr/utils/export_utils.py]"
        ExportFunc["export() dispatcher<br/>Line 10-63"]
        ONNX["_onnx() ONNX Export<br/>Line 66-137"]
        TorchScript["_torchscripts() TorchScript Export<br/>Line 139-163"]
        BladeDisc["_bladedisc_opt_for_encdec() BladeDisc Opt<br/>Line 165-188"]
        ONNXFP16["_onnx_opt_for_encdec() ONNX FP16<br/>Line 60-61"]
    end
    
    subgraph "Model Export Metadata and Helpers"
        ParaformerMeta["export_rebuild_model() in<br/>paraformer/export_meta.py"]
        StreamingMeta["export_rebuild_model() in<br/>paraformer_streaming/export_meta.py"]
        ContextualEmbedder["ContextualEmbedderExport<br/>seaco_paraformer/export_meta.py"]
        BiCIFMeta["export_rebuild_model() in<br/>bicif_paraformer/export_meta.py"]
    end
    
    subgraph "Quantization & Performance"
        ONNXQuant["quantize_dynamic() ONNX INT8<br/>Line 128"]
        BladeOpt["torch_blade.optimize()<br/>Line 183"]
    end
    
    CLI --> PythonAPI
    PythonAPI --> ExportFunc
    ExportFunc --> ONNX
    ExportFunc --> TorchScript
    ExportFunc --> BladeDisc
    ExportFunc --> ONNXFP16

    ONNX --> ONNXQuant
    BladeDisc --> BladeOpt

    ParaformerMeta --> ExportFunc
    StreamingMeta --> ExportFunc
    ContextualEmbedder --> ExportFunc
    BiCIFMeta --> ExportFunc
```

**Sources:** [funasr/utils/export_utils.py:10-63](), [funasr/bin/export.py:9-48](), [funasr/models/paraformer/export_meta.py:11-41](), [funasr/models/paraformer_streaming/export_meta.py:11-57](), [funasr/models/seaco_paraformer/export_meta.py:11-40](), [funasr/models/bicif_paraformer/export_meta.py:12-41]()

## Supported Export Formats

| Format       | Runtime           | Precision | GPU Support | Typical Use Case                         |
|--------------|-------------------|-----------|-------------|----------------------------------------|
| ONNX         | ONNXRuntime       | FP32/INT8 | CPU/GPU     | Cross-platform inference with ONNXRuntime |
| TorchScript  | LibTorch          | FP32      | CPU/GPU     | PyTorch-native, portable across platforms |
| BladeDisc    | LibTorch + BladeDISC | FP16   | GPU only    | High-performance GPU execution with TorchBlade compiler |
| ONNX FP16    | ONNXRuntime       | FP16      | GPU only    | Memory and latency-optimized GPU inference |

Format selection is handled in `export_utils.export()`:

- ONNX export calls `_onnx()`, optionally followed by dynamic quantization if enabled.
- TorchScript export traces the model for PyTorch runtime compatibility.
- BladeDisc export optimizes encoder-decoder models with FP16 using TorchBlade.
- ONNX FP16 export optimizes ONNX models for FP16 precision on GPU.

**Sources:** [funasr/utils/export_utils.py:31-61]()

## Export Process Flow

The general export workflow is:

1. Model instance calls `export()` method.
2. The core exporter utility rebuilds the model with export-compatible methods using the appropriate `export_meta.py` logic for the model type.
3. Dummy inputs and metadata for inputs/outputs/dynamic axes are obtained via injected methods.
4. Exporter function (ONNX/TorchScript/BladeDisc) performs the actual conversion and saves exported model files.
5. Optional quantization or precision optimizations are applied for ONNX.

For an in-depth explanation of this process and the exporter utilities, refer to [Export System (ONNX/TorchScript)](#7.1).

### Export Metadata Requirements

Each model for export must implement or have injected:

| Method               | Purpose                                      | Return Type         | File Reference                                           |
|----------------------|----------------------------------------------|--------------------|----------------------------------------------------------|
| `export_dummy_inputs()` | Provides synthetic inputs for tracing        | Tuple of tensors    | e.g. [paraformer/export_meta.py:71-75]()                 |
| `export_input_names()`   | Names of model input tensors                   | List of strings     | e.g. [paraformer/export_meta.py:78-80]()                 |
| `export_output_names()`  | Names of model output tensors                  | List of strings     | e.g. [paraformer/export_meta.py:83-85]()                 |
| `export_dynamic_axes()`  | Specifies dynamic axes (batch size, seq len) | Dict[str, Dict[int,str]] | e.g. [paraformer/export_meta.py:88-97]()             |

This standardization enables consistent model serialization with dynamic shape support.

**Sources:** [funasr/models/paraformer/export_meta.py:33-98]()

## Model-Specific Export Configuration

Different ASR model families in FunASR require distinct export handling reflecting their architecture.

### Paraformer Family

- Uses `export_rebuild_model()` in `paraformer/export_meta.py` to rebuild model with export-friendly forward and metadata methods.
- CifPredictor handles acoustic embeddings required for alignment during decoding [paraformer/cif_predictor.py].
- Exports as a unified `model.onnx` file for offline models.
- Streaming variants export separate encoder (`model.onnx`) and decoder (`decoder.onnx`) models [paraformer_streaming/export_meta.py].
- BiCIF Paraformer exports timestamps and alignment outputs along with ASR logits [bicif_paraformer/export_meta.py].
- Contextual Paraformer models also export a separate hotword embedding model (`model_eb.onnx`) using `ContextualEmbedderExport` [seaco_paraformer/export_meta.py], [contextual_paraformer/export_meta.py].

### Contextual Embedder

- Extracts and exports hotword/keyword embeddings separately to allow biasing ASR decoding at runtime.
- Supports runtime contextual biasing refinement without re-exporting the full model.

**Sources:** [funasr/models/paraformer_streaming/export_meta.py:11-57](), [funasr/models/seaco_paraformer/export_meta.py:11-40](), [funasr/models/contextual_paraformer/export_meta.py:43-156](), [funasr/models/bicif_paraformer/export_meta.py:12-105]()

## Quantization and Optimization Overview

The export system integrates quantization and hardware-specific optimizations:

### ONNX Dynamic Quantization

- Implemented using ONNXRuntime's `quantize_dynamic()` in `_onnx()` function.
- Converts MatMul operators to QUInt8 type with per-channel quantization for efficiency.
- Excludes specific nodes like output and bias nodes to maintain accuracy [funasr/utils/export_utils.py:112-136]().

### GPU-Focused Optimizations

- **BladeDisc**: Utilizes TorchBlade compiler to optimize encoder-decoder models with FP16 precision [funasr/utils/export_utils.py:165-188]().
- **ONNX FP16**: Applies FP16 precision conversion methods to ONNX encoder-decoder models for reduced GPU memory usage.

For detailed optimization techniques, refer to [Quantization and Optimization](#7.2).

**Sources:** [funasr/utils/export_utils.py:112-136](), [funasr/utils/export_utils.py:165-188]()

## Export Usage Interfaces

### Python API

Typical usage involves creating or loading a model via `AutoModel` and calling its `export()` method:

```python
from funasr import AutoModel

model = AutoModel(model="iic/speech_paraformer-large-contextual_asr_nat-zh-cn-16k-common-vocab8404")
res = model.export(type="torchscript", quantize=False)
print(res)
```

This API internally dispatches to the export utilities and handles format and quantization.

**Sources:** [examples/industrial_data_pretraining/paraformer/export.py:10-18]()

### Command Line via Hydra

Users can also perform export through the CLI with Hydra configuration:

```bash
python -m funasr.bin.export ++model=${model} ++type="onnx" ++quantize=false
```

The CLI invokes `funasr.bin.export.main_hydra()`, which parses config arguments and calls the `AutoModel.export()` method with options.

**Sources:** [funasr/bin/export.py:9-48]()

---

For full export instructions, advanced configuration, and format-specific details, please visit the following child pages:

- [Export System (ONNX/TorchScript)](#7.1)
- [Quantization and Optimization](#7.2)

---

