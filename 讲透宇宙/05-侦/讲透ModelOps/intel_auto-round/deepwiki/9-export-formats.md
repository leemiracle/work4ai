<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 9 Export Formats · fetched 2026-11-28 -->

# Export Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/export/__init__.py](auto_round/export/__init__.py)
- [auto_round/export/utils.py](auto_round/export/utils.py)
- [test/integration/test_cpu/requirements_inc.txt](test/integration/test_cpu/requirements_inc.txt)
- [test/unit/common/export/test_export_utils.py](test/unit/common/export/test_export_utils.py)

</details>



This page provides a high-level overview of the export formats supported by AutoRound. Export formats define how quantized weights, scales, and related parameters are packed and serialized for various inference backends and hardware targets. Understanding these formats is essential for ensuring compatibility between the quantized models and deployment environments.

## Overview

AutoRound bridges advanced quantization tuning with diverse deployment targets by supporting multiple export formats. After tuning quantization parameters, models can be exported into different formats, each tailored to specific inference backends, hardware platforms, and quantization schemes.

The export system is based on a registry of `OutputFormat` classes defined in [`auto_round/export/formats/base.py`](auto_round/export/formats/base.py#L45-L68), with subclasses implementing backend-specific serialization logic. These formats encapsulate packing logic for quantized layers and handle compatibility checks.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserReq["User chooses format (e.g. 'auto_gptq', 'gguf', 'auto_round')"]
    end
    subgraph "Code Entity Space"
        BackendDT["BackendDataType (Enum)"]
        OutFormat["OutputFormat.register()"]
        PackFunc["pack_layer()"]
        SaveFunc["save_quantized_as_...()"]
        
        UserReq --> BackendDT
        BackendDT --> OutFormat
        OutFormat --> PackFunc
        PackFunc --> SaveFunc
        
        SaveFunc --> GGUF["export_to_gguf"]
        SaveFunc --> GPTQ["export_to_autogptq"]
        SaveFunc --> AWQ["export_to_awq"]
        SaveFunc --> ARNative["export_to_autoround"]
        SaveFunc --> LLMC["export_to_llmcompressor"]
    end

    GGUF -.-> |"llama.cpp (CPU)"| CPU["Edge Devices"]
    GPTQ -.-> |"AutoGPTQ / vLLM (CUDA)"| CUDA["NVIDIA GPUs"]
    ARNative -.-> |"Intel IntelXPU/HPU/CPU"| XPU["Intel Hardware"]
    LLMC -.-> |"compressed-tensors / vLLM"| FP8["Specialized FP8 & MXFP4"]
```
This diagram highlights how user-specified format choices map to code entities controlling the export pipeline.

Sources: [auto_round/export/formats/base.py:45-68](), [auto_round/export/formats/base.py:119-129](), [auto_round/export/formats/backends/autoround.py:28-34]().

## Format Selection and Compatibility

Format selection is driven by the `OutputFormat` registry and strictly validated via integration with `QuantizationScheme` definitions ([`auto_round/schemes.py`](auto_round/schemes.py#L35)). The system enforces constraints like tensor size divisibility to guarantee kernel compatibility on target hardware ([`auto_round/export/formats/base.py`](auto_round/export/formats/base.py#L70-L91)).

| Format Key | Implementation Class       | Primary Target                     | Supported Quantization Schemes and Features                          |
|------------|----------------------------|----------------------------------|----------------------------------------------------------------------|
| `auto_round`  | `AutoRoundFormat`          | Intel CPU/XPU/HPU, CUDA          | W4A16, MXFP4, FP8_STATIC; native packing and Triton activation quantization ([autoround.py:35-52]()) |
| `auto_gptq`  | `AutoGPTQFormat`            | NVIDIA GPU (standard AutoGPTQ)   | W2-W8 symmetric integer; dynamic configuration of layers ([export_to_autogptq/export.py:58-62]())       |
| `auto_awq`  | `AutoAWQFormat`              | NVIDIA GPU (asymmetric AWQ)      | 4-bit asymmetric quantization with WQLinear_GEMM support ([export_to_awq/export.py:120-123]())            |
| `gguf`      | `GGUFFormat`                | llama.cpp ecosystem (CPU)         | Various block types (Q4_K_M, Q2_K); double quantization support and llama.cpp headers                      |
| `llm-compressor` | `LLMCompressorFormat`        | vLLM, compressed-tensors backend | Experimental floating-point formats NVFP4, MXFP4, FP8_STATIC ([export_to_llmcompressor/export.py:69-80]()) |

For detailed format selection advice based on hardware, backend compatibility, and quantization scheme, see the child page [Format Selection Guide](#9.1).

Sources: [auto_round/export/formats/base.py:131-143](), [auto_round/export/formats/backends/autoround.py:35-52](), [auto_round/export/formats/base.py:70-91]().

## Supported Export Formats

### AutoRound Format (Native)

The AutoRound format is the native serialization format designed primarily for Intel hardware (CPU, XPU, HPU) but is also usable on CUDA devices. It supports advanced packing logic—including Triton-based activation quantization—and can handle Intel-specific quantized data types like `MXINT4` and `NVFP4_E5M3` [autoround.py:44-51](). This format emphasizes flexible packing and backend compatibility.

For in-depth details see [AutoRound Format](#9.2).

Sources: [auto_round/export/export_to_autoround/export.py:56-79](), [auto_round/export/formats/backends/autoround.py:137-146]().

---

### GPTQ Format

`auto_gptq` exports models conforming to the popular AutoGPTQ format supporting NVIDIA GPU execution. It features dynamic layer configuration mapping from AutoRound's regex style to AutoGPTQ's dynamic quantizer configs and uses `get_autogptq_packing_qlinear` for packing selection. It enables CUDA kernel optimizations for efficient inference.

For full details, including CUDA kernel support, see [GPTQ Format](#9.3).

Sources: [auto_round/export/export_to_autogptq/export.py:86-108](), [auto_round/export/export_to_autogptq/export.py:147-161]().

---

### AWQ Format

The `auto_awq` format targets asymmetric 4-bit quantization optimized for NVIDIA GPUs using the `WQLinear_GEMM` kernel. It carefully manages modules that should remain in higher precision to preserve model accuracy. This format facilitates efficient inference for asymmetric quantization schemes.

For further information on AWQ export and integration, see [AWQ Format](#9.4).

Sources: [auto_round/export/export_to_awq/export.py:60-111](), [auto_round/export/export_to_awq/export.py:134-143]().

---

### GGUF Format

The GGUF format is primarily used by the `llama.cpp` ecosystem for CPU-based inference of quantized LLMs. AutoRound supports multiple GGUF block types such as Q4_K_M and Q2_K, double quantization, and integrates specialized model metadata for correct header construction.

For technical specifics on GGUF block types, conversion, and llama.cpp integration, see [GGUF Format](#9.5).

---

### LLM-Compressor Format

This format leverages the `compressed-tensors` library to enable experimental quantization schemes including FP8 static, NVFP4, and MXFP4. It includes hardware compatibility logic such as the Intel Gaudi2 `float8_e4m3fnuz` quantization flavor and integrates tightly with vLLM inference frameworks that support these advanced formats.

For detailed discussion of experimental quantization and compression workflows, see [LLM-Compressor Format](#9.6).

Sources: [auto_round/export/export_to_llmcompressor/export.py:66-95](), [auto_round/export/export_to_llmcompressor/export_to_static_fp.py:148-161]().

## Export Workflow Logic

The export process is a stepwise pipeline:

1. **Compatibility Check** — The selected `OutputFormat` verifies compatibility with the quantization scheme and layer configuration, possibly updating configurations [base.py:176-185]().
2. **Layer Packing** — Quantized layers are packed via the `pack_layer()` method into backend formats.
3. **Saving Mode Detection** — `is_immediate_saving_mode()` determines if serialization happens block-by-block during quantization or deferred after all layers are processed.
4. **Model Serialization** — The packed layers and metadata are saved to disk using backend-specific exporters ([utils.py:69-85](), [export_to_autoround/export.py:143-159]()).

```mermaid
flowchart LR
    subgraph "Export Logic"
        Check["OutputFormat.check_and_reset_format()"]
        Pack["pack_layer()"]
        MetaCheck["is_immediate_saving_mode()"]
        Save["save_model()"]
    end
    subgraph "Code Entities"
        BaseQ["BaseQuantizer"]
        LayerCfg["layer_config (dict)"]
        ShardW["ShardWriter"]
    end

    BaseQ --> Check
    Check -->|Updates layer_config| LayerCfg
    LayerCfg --> Pack
    Pack --> MetaCheck
    MetaCheck -->|True: Immediate saving| ShardW
    MetaCheck -->|False: Deferred saving| Save
```

This design helps manage memory during export, especially for large models or constrained environments.

Sources: [auto_round/export/formats/base.py:176-185](), [auto_round/export/utils.py:69-85](), [auto_round/export/export_to_autoround/export.py:143-159]().

---

## Links to Child Pages for Detailed Coverage

| Section      | Title                           | Description                                                  |
|--------------|--------------------------------|--------------------------------------------------------------|
| 9.1          | Format Selection Guide          | How to select the right export format given hardware backend and quant scheme. |
| 9.2          | AutoRound Format                | Native AutoRound format: packing logic, qlinear variants, backend support. |
| 9.3          | GPTQ Format                    | AutoGPTQ export format, its dynamic config mapping and CUDA kernel optimizations. |
| 9.4          | AWQ Format                    | AutoAWQ export details and integration of WQLinear_GEMM modules. |
| 9.5          | GGUF Format                    | GGUF block types, double quantization, llama.cpp compatibility. |
| 9.6          | LLM-Compressor Format          | Support for experimental FP8/NVFP4/MXFP4 schemes and compressed tensor integration. |

Users should refer to these pages for comprehensive technical details and code references.

---

This overview situates the AutoRound export formats within the end-to-end quantization and deployment pipeline. Correct format selection and understanding export internals are critical for achieving efficient and accurate inference results on supported hardware targets.  

Sources:  
- [auto_round/export/formats/base.py:45-68,70-91,119-143,176-185]()  
- [auto_round/export/formats/backends/autoround.py:28-52,137-146]()  
- [auto_round/export/export_to_autoround/export.py:56-79,143-159]()  
- [auto_round/export/export_to_autogptq/export.py:58-62,86-108,147-161]()  
- [auto_round/export/export_to_awq/export.py:60-111,120-123,134-143]()  
- [auto_round/export/export_to_llmcompressor/export.py:66-95]()  
- [auto_round/export/export_to_llmcompressor/export_to_static_fp.py:148-161]()  
- [auto_round/export/utils.py:69-85]()

---

