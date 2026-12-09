<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 15 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [auto_round/auto_scheme/delta_loss.py](auto_round/auto_scheme/delta_loss.py)
- [auto_round/auto_scheme/gen_auto_scheme.py](auto_round/auto_scheme/gen_auto_scheme.py)
- [auto_round/auto_scheme/utils.py](auto_round/auto_scheme/utils.py)
- [auto_round/autoround.py](auto_round/autoround.py)
- [auto_round/compressors/utils.py](auto_round/compressors/utils.py)
- [auto_round/envs.py](auto_round/envs.py)
- [auto_round/experimental/qmodules/__init__.py](auto_round/experimental/qmodules/__init__.py)
- [auto_round/experimental/qmodules/mx.py](auto_round/experimental/qmodules/mx.py)
- [auto_round/formats.py](auto_round/formats.py)
- [auto_round/schemes.py](auto_round/schemes.py)
- [auto_round/utils/offload.py](auto_round/utils/offload.py)
- [auto_round/version.py](auto_round/version.py)
- [auto_round_extension/ark/auto_round_kernel/version.py](auto_round_extension/ark/auto_round_kernel/version.py)
- [docs/environments.md](docs/environments.md)
- [docs/environments_CN.md](docs/environments_CN.md)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/unit/common/core/test_init.py](test/unit/common/core/test_init.py)
- [test/unit/common/utils/test_offload_helpers.py](test/unit/common/utils/test_offload_helpers.py)

</details>



This page provides definitions and technical details for the key terms, jargon, algorithms, hardware backends, quantization formats, internal systems, and important code entities within the AutoRound codebase. It is intended to help onboarding engineers navigate the system's architecture and concepts efficiently.

---

## 1. Core Quantization Concepts

### 1.1. Sign-Gradient Descent (SignRound)

**Definition:** SignRound is the core algorithm in AutoRound that optimizes the rounding of neural network weights by using the sign of the gradient to decide whether to round each weight up or down. This improves quantization accuracy compared to naive Round-To-Nearest (RTN).

- **Fundamental difference:** Unlike RTN, which rounds solely based on proximity to quantization levels, SignRound uses gradient information to minimize output reconstruction loss during tuning.
- **Implementation:** Managed through the `WrapperLinear` class which wraps a layer to add learnable rounding offsets and apply quantization-aware rounding [auto_round/wrapper.py:62-88]().
- **Optimization:** Tuning is performed using sign-based gradient descent or variants like `AdamRound`, configurable by tuning iterations (`iters`) [auto_round/wrapper.py:99-99]().
- **SignRoundV2:** An improved SignRound variant available when `enable_alg_ext` is enabled, providing higher accuracy especially for 2-bit mixed precision and GGUF formats [README.md:55-67]().

---

### 1.2. Quantization Schemes

A **Quantization Scheme** defines bit widths, grouping, symmetries, and data types for weight and activation quantization.

| Name       | Weight Bits | Group Size | Symmetry | Activation Bits | Data Type  | Notes                                  |
|------------|-------------|------------|----------|-----------------|------------|----------------------------------------|
| **W4A16**  | 4-bit       | 128        | Sym     | 16-bit          | Integer    | Standard 4-bit weight quantization     |
| **W2A16**  | 2-bit       | 128        | Sym     | 16-bit          | Integer    | Very low-bit scheme for weight         |
| **MXFP4**  | 4-bit       | 32         | Sym     | 4-bit           | MX Floating-Point | Microscaling floating format (OCP std)|
| **NVFP4**  | 4-bit       | 16         | Sym     | 4-bit           | NV Floating-Point | NVIDIA FP4 custom floating format     |
| **FP8_BLOCK** | 8-bit    | Block-wise | Sym     | 8-bit           | Floating-Point Static | Block-wise FP8 quantization          |

Key properties:

- `bits`: Quantization bit width for weights.
- `group_size`: Number of weights sharing one scale factor.
- `sym`: Symmetric (zero-centered) or asymmetric quantization.
- `act_bits`: Bit width for activations.
- `data_type`: Specifies integer, floating-point variants such as MXFP or NVFP.

Schemes can be dynamically composed and resolved for layers by referencing `QuantizationScheme` objects [auto_round/schemes.py:198-234](), and used extensively throughout tuning and export.

---

### 1.3. AutoScheme: Automatic Mixed Precision Quantization

**AutoScheme** automatically generates an optimized mixed-precision bit allocation for layers.

- **Purpose:** Maximize accuracy under bit-width and resource constraints by assigning different bits and data types per layer.
- **How:** Uses sensitivity analysis based on a *delta-loss* scoring mechanism, which quantifies the impact of quantization on outputs by combining weight and activation errors.
- **Implementation:** Core class `AutoScheme` in `auto_round.auto_scheme.gen_auto_scheme` performs evaluation and generates layer configs [auto_round/auto_scheme/delta_loss.py:1-122]() [auto_round/autoround.py:28-30]().
- **Workflow:** Integrates into the tuning pipeline, updating layer-wise quantization parameters and supported by the compressor/ orchestrator classes.

---

## 2. Hardware Backends

AutoRound supports execution on multiple hardware backends:

| Backend | Description                                              | Detection & Support                          | Code Reference                           |
|---------|----------------------------------------------------------|----------------------------------------------|------------------------------------------|
| **CPU** | Intel architectures, optimized for Xeon processors. Uses CPU kernels and checks via `cpuinfo`. | CPU detection uses `cpuinfo` to confirm Intel CPU | [auto_round/inference/backend.py:38-43]() |
| **CUDA**| NVIDIA GPUs with standard CUDA kernels.                   | Detected by PyTorch CUDA availability and device maps | [auto_round/inference/convert_model.py:172-174]() |
| **HPU** | Intel Habana Gaudi AI accelerators.                      | Uses Habana frameworks and related PyTorch extensions | [auto_round/inference/convert_model.py:175-177]() |
| **XPU** | Intel XPU devices, including Intel Gaudi, Arc GPUs.      | Managed via SYCL/XPU runtime; detected by device manager | [auto_round/inference/convert_model.py:178-180]() |

### Backend Selection System

The backend management system maintains a registry of supported backends (`BackendInfos`) prioritized by hardware affinity and kernel support for different quant formats.

- **Entry Point:** Function `get_highest_priority_backend()` selects the ideal `BackendInfo` for given quantization.
- **BackendInfo:** Class encapsulating backend capabilities, device types, and supported schemes.
- **Dynamic:** New backends can be registered and prioritized dynamically.

#### Backend Selection Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Target Hardware (e.g. CUDA)"]
        B["Quantization Format (e.g. GPTQ)"]
    end

    subgraph "Code Entity Space"
        C["BackendInfo Class [auto_round/inference/backend.py:47]"]
        D["get_highest_priority_backend() [auto_round/inference/backend.py:29]"]
        E["BackendInfos Registry [auto_round/inference/backend.py:30]"]
    end

    A --> D
    B --> D
    D --> E
    E --> C
```

**Sources:** [auto_round/inference/backend.py:20-110](), [auto_round/inference/convert_model.py:170-190]()

---

## 3. Quantization Formats and Data Types

AutoRound supports multiple quantization data formats, each with different numeric representations and hardware compatibilities:

### 3.1. Standard Integer and Floating Formats

- **INT**: Symmetric integer quantization (e.g., W4A16 uses 4-bit integer weights).
- **FP16/BF16**: Standard half-precision floating point (used in activations or some weights).
  
### 3.2. Specialized Formats

| Format   | Description                          | Code/Config Entry                          |
|----------|------------------------------------|-------------------------------------------|
| **MXFP4** | Microscaling floating point 4-bit (OCP standard) | `is_mx_fp()` checks [auto_round/schemes.py:180-192]() |
| **NVFP4** | NVIDIA FP4 floating point format   | `is_nv_fp()` checks [auto_round/schemes.py:184-187]() |
| **FP8_STATIC** | Static FP8 format                | Used in FP8 block quantization mode   |
| **MXINT4** | Microscaling integer 4-bit format | Detected by `is_mx_int()` [auto_round/schemes.py:188-191]() |

### 3.3. GGUF Quantization Presets

GGUF is a low-bit quantized model format popular for llama.cpp and derivatives, supporting various block-wise quant types:

- `gguf:q4_0`, `gguf:q4_1` — 4-bit symmetric/asymmetric integer quant.
- `gguf:q2_k`, `gguf:q3_k`, … — 2-6 bit integer quantized kernels with double quantization.
- `gguf:bf16` — BF16 data.

Each GGUF preset defines `bits`, `group_size`, `sym`, and `data_type` (e.g. `int`, `int_asym_float_zp`) [auto_round/schemes.py:22-123]().

---

## 4. System Components and Implementation Details

### 4.1. Wrapper System

- **WrapperLinear**: Key class that replaces normal linear (or Conv1D) modules to intercept forward passes during tuning. It introduces quantization noise, holds learnable quantization parameters (such as scale, zero point, rounding offsets).
- **Functions:** 
  - Forward implementations: dispatch to `linear_forward` or `conv1d_forward`.
  - Supports enabling Torch Compile for JIT speedups.
- **Tuning params:** weight min/max, group size, bits, scale dtype, etc., are accessed as layer attributes [auto_round/wrapper.py:62-100](), [auto_round/wrapper.py:154-167]().

### 4.2. Compressor Architecture

AutoRound uses a compressor abstraction:

- **AutoRound.main** returns an orchestrator compressor class specialized per model type: `"llm"`, `"mllm"`, or `"diffusion"`.
- **Compressor registry:** Plugins to mix in model-type specific behavior (`MLLMMixin`, `DiffusionMixin`) via multiple inheritance [auto_round/autoround.py:47-75]().
- **Compressor orchestration:** Base orchestrator class manages tuning lifecycle and dispatches to quantization pipeline and algorithm implementations [auto_round/compressors/base.py:157-185]().

#### Compressor Lifecycle Diagram

```mermaid
graph TD
    subgraph "Entry Point"
        AR["AutoRound Class [auto_round/autoround.py:100]"]
    end

    subgraph "Compressor Logic"
        BC["BaseOrchestrator [auto_round/compressors/base.py:157]"]
        DDC["DataDrivenCompressor"]
        MC["MLLMCompressor"]
        DC["DiffusionCompressor"]
    end

    subgraph "Execution"
        QP["QuantizationPipeline [auto_round/algorithms/quantization/pipeline.py]"]
    end

    AR -- "__new__ factory returns" --> BC
    BC <|-- DDC
    BC <|-- MC
    BC <|-- DC
    BC -- "executes" --> QP
```

### 4.3. Export Formats

- **AutoRound Format:** The native export format, supports mixed bit depths and running on Intel CPUs/XPUs with custom kernels. Supports qlinear variants with quantized weights and scale parameters [auto_round/export/formats/backends/auto_round_qlinear.py:10-40]().

- **GGUF:** Block-wise int and float quantization presets compatible with `llama.cpp`. It uses double quantization and different block types like `Q4_K_M`, `Q2_K`. Conversion handled in export scripts [auto_round/export/export_to_gguf/convert.py:40-70]().

- **GPTQ / AWQ:** NVIDIA GPU focused formats with dynamic calibration and CUDA kernel support. Export handled by adapters in `auto_round.export.formats` [auto_round/inference/convert_model.py:20-40]().

---

## 5. Technical Terms & Abbreviations

| Term              | Definition                                                                                                                  | Code Location / Reference                    |
|-------------------|-----------------------------------------------------------------------------------------------------------------------------|----------------------------------------------|
| **RTN**           | Round-To-Nearest quantization — simplest scheme rounding based on quantized value proximity.                               | `RTNConfig` usage [auto_round/autoround.py:27-27]() |
| **Group Size**    | Number of contiguous weights sharing the same scaling factor.                                                               | `group_size` usage [auto_round/wrapper.py:39-59]()  |
| **Sym (Symmetry)**| Symmetric quantization uses zero-centered scales vs. asymmetric which includes zero-point offsets.                         | `sym` attribute [auto_round/compressors/base.py:90-95]() |
| **AMP**           | Automatic Mixed Precision, typically FP16/BF16 used during tuning/calibration to speed up computation.                      | `amp` flag [auto_round/compressors/base.py:95-95]() |
| **NSamples**      | Number of calibration samples to estimate quantization scales during AutoScheme and tuning.                                 | `nsamples` attribute [auto_round/compressors/base.py:105-105]() |
| **SeqLen**        | The length of the token sequences used during calibration or tuning.                                                        | `seqlen` attribute [auto_round/compressors/base.py:109-109]() |
| **MXFP**          | Microscaling floating-point type formats, notably 4-bit and 8-bit variants used in AutoRound.                               | `is_mx_fp()` [auto_round/compressors/utils.py:36-39]() |
| **NVFP**          | NVIDIA 4-bit floating-point format (NVFP4), a special floating-point quantization scheme.                                    | `is_nv_fp()` [auto_round/compressors/utils.py:38-41]() |
| **Hpex**          | Habana PyTorch Extensions (for Gaudi AI hardware acceleration).                                                             | `is_hpex_available` [auto_round/utils/model.py:170-180]() |
| **Model-Free Quantization** | Quantization method that does not require the model architecture code, using fast round-to-nearest via `auto-round-rtn` CLI. | [README.md:111-111](), constructor in `ModelFreeCompressor` [auto_round/autoround.py:102-137]() |

---

## 6. Internal System Names and Important Code Entities

| System Name         | Description                                               | Code Reference                           |
|---------------------|-----------------------------------------------------------|----------------------------------------|
| **AutoRound**       | Main interface class creating compressors per model. It acts as a factory returning the appropriate orchestrator | `auto_round/autoround.py` [100-153]() |
| **WrapperLinear**    | Wraps nn.Linear (or Conv1D) layers to intercept forward, apply quantization noise, and expose parameters for tuning | `auto_round/wrapper.py`                 |
| **CompressionOrchestrator** | Core orchestrator managing compressor lifecycle, tuning, and export functions | `auto_round/compressors/base.py:157-185`() |
| **QuantizationPipeline** | Pipeline managing calibration data collection, layer-wise quantization, and tuning algorithm execution | `auto_round/algorithms/quantization/pipeline.py` |
| **BackendInfo**      | Class describing backend (CPU, CUDA, HPU, XPU) capabilities, priority, and supported formats | `auto_round/inference/backend.py:47-105`() |
| **AutoScheme**       | Automatic mixed precision quantization system generating per-layer bit and dtype configs | `auto_round/auto_scheme/gen_auto_scheme.py` |
| **ModelFreeCompressor** | Compressor variant enabling model-free quantization with only model path (no source code) | `auto_round/autoround.py:102-137`() |
| **GGUF_PRESET_ALIASES** | Dictionary mapping GGUF format preset aliases to standard names | `auto_round/schemes.py:125-141`() |

---

## 7. Diagrams Bridging Natural Language Terms to Code Entities

### 7.1. Quantization Algorithm to Code Classes

```mermaid
graph TD
    subgraph "Algorithm Terms"
        A["SignRound"]
        B["AdamRound"]
        C["RTN (Round To Nearest)"]
        D["AutoScheme"]
    end

    subgraph "Code Implementations"
        W[WrapperLinear [auto_round/wrapper.py]]
        AR[AdamRound Optimizer]
        QP[QuantizationPipeline [quantization/pipeline.py]]
        AS[AutoScheme Class [auto_round/auto_scheme/gen_auto_scheme.py]]
    end

    A --> W
    B --> AR
    C --> QP
    D --> AS
```

### 7.2. Compressor and Backend Selection Flow

```mermaid
graph TD
    subgraph "User Inputs"
        M["Model (str or torch.nn.Module)"]
        S["Scheme (QuantizationScheme)"]
        LC["Layer Config"]
        DM["Device Map"]
    end

    subgraph "Compressor Construction"
        AR[AutoRound Class Factory [auto_round/autoround.py]]
        GC[Get Compressor Class _get_compressor_class()]
        MC[ModelFreeCompressor (model-free quant mode)]
        BC[BaseOrchestrator or derived compressor]
    end

    subgraph "Inference Backend"
        BI[BackendInfo Class Registry]
        BSEL[get_highest_priority_backend()]
    end

    M --> AR
    S --> AR
    LC --> AR
    DM --> AR
    AR --> GC
    GC --> BC
    AR -- if model_free=True --> MC
    BSEL --> BI

    BC --> BSEL
```

---

# Summary

This glossary documents critical system terminologies, special quantization formats, supported hardware backends, key algorithms, and internal entities with relevant code references to support technical onboarding and seamless deep-dives into AutoRound's architecture.

---

**Sources:**  
- [README.md:33-101]()  
- [auto_round/autoround.py:40-160]()  
- [auto_round/schemes.py:20-234]()  
- [auto_round/auto_scheme/delta_loss.py:1-180]()  
- [auto_round/compressors/utils.py:10-180]()  
- [auto_round/inference/backend.py:10-110]()  
- [auto_round/wrapper.py:50-170]()  
- [auto_round/compressors/base.py:150-185]()  
- [auto_round/export/export_to_gguf/convert.py:40-70]()  
- [auto_round/inference/convert_model.py:170-190]()