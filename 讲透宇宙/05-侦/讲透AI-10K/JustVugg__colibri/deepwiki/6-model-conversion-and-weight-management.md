<!-- source: DeepWiki mcp.deepwiki.com · repo JustVugg/colibri · page 6 Model Conversion and Weight Management · fetched 2026-11-19 -->

# Model Conversion and Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/coli](c/coli)
- [c/tests/test_int3_convert.py](c/tests/test_int3_convert.py)
- [c/tests/test_int3_load.c](c/tests/test_int3_load.c)
- [c/tools/convert_fp8_to_int4.py](c/tools/convert_fp8_to_int4.py)
- [c/tools/repair_mtp_int8.py](c/tools/repair_mtp_int8.py)

</details>



This section covers the lifecycle of model weights in the **colibrì** ecosystem, from initial acquisition from the HuggingFace Hub to the high-performance integer quantization required for the C inference engine. Because the source model (**GLM-5.2-FP8**) is extremely large (~756 GB), the pipeline is designed to be "disk-safe," allowing users to convert the model even with limited storage by processing and deleting shards incrementally [c/tools/convert_fp8_to_int4.py:4-6]().

The conversion process transforms the industry-standard FP8 (e4m3) format into the custom **STADIO B** container format, which utilizes packed 4-bit, 3-bit, or 8-bit integers with per-row or group-scaled factors compatible with the engine's SIMD kernels.

## High-Level Pipeline

The weight management workflow consists of three primary stages:
1.  **Acquisition**: Downloading the original FP8 shards using `download_glm52.py` (which replaces older `download_fp8.py` logic) or the `coli` CLI [c/coli:14-15]().
2.  **Conversion**: Transforming FP8/BF16 tensors into `int4`, `gs64`, `int3_g64`, or `e8` formats using `convert_fp8_to_int4.py` [c/tools/convert_fp8_to_int4.py:8-15]().
3.  **Validation & Repair**: Ensuring mathematical parity using `make_glm_oracle.py` and patching specific layers (like MTP) using `repair_mtp_int8.py` [c/tools/repair_mtp_int8.py:1-12]().

### System Entity Mapping
The following diagram maps the logical conversion stages to the specific scripts and data structures in the codebase.

**Weight Lifecycle Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HuggingFace / Hub"]
        B["Local FP8 Shards (.safetensors)"]
        C["Quantized Model (STADIO B)"]
    end

    subgraph "Code Entity Space"
        A -->|snapshot_download| B
        B -->|convert_shard| C
        
        D["download_glm52.py"] -.->|manages| A
        E["convert_fp8_to_int4.py"] -.->|implements| B
        
        F["quant_int4_grouped()"]
        G["quant_e8()"]
        H["quant_int3_g64()"]
        
        E --> F
        E --> G
        E --> H
    end
    
    C -->|loads via| I["st.h (Safetensors Reader)"]
    C -->|patched by| J["repair_mtp_int8.py"]
```
Sources: [c/tools/convert_fp8_to_int4.py:1-27](), [c/tools/repair_mtp_int8.py:1-25](), [c/coli:14-15]()

---

## FP8 to int4 Converter

The core utility for weight transformation is `convert_fp8_to_int4.py`. It implements a specialized pipeline that handles the mixed-precision nature of GLM-5.2.

### Tensor Classification
The converter classifies tensors to determine their final bit-depth:
*   **Resident**: Attention and dense MLP weights, often 4-bit or 8-bit.
*   **Group-Scaled (`gs64`)**: Uses one scale per group (e.g., 128 elements) to match FP8 source granularity, drastically reducing quantization error [c/tools/convert_fp8_to_int4.py:54-61]().
*   **int3_g64**: 3-bit quantization with per-64-group scales, using a custom 24-byte-per-group packing layout (fmt=5) [c/tools/convert_fp8_to_int4.py:86-107]().
*   **E8/IQ3**: High-performance lattice quantization (3.06 bpw) using `iq3_pack.py` [c/tools/convert_fp8_to_int4.py:111-123]().
*   **F32**: Normalization layers, router gates (`mlp.gate.weight`), and biases are kept in full precision for stability [c/tools/convert_fp8_to_int4.py:14-15]().

### Dequantization and Re-quantization
Since source weights are FP8 with 128x128 block-wise scaling (`_scale_inv`), the converter dequantizes them to FP32 before applying the engine's integer quantization [c/tools/convert_fp8_to_int4.py:8-10]().

For details on the packing logic, see [FP8 to int4 Converter (convert_fp8_to_int4.py)](#6.1).

Sources: [c/tools/convert_fp8_to_int4.py:32-52](), [c/tools/convert_fp8_to_int4.py:86-107]()

---

## Model Download and Validation

### Download Tooling
`download_glm52.py` (invoked via `coli convert --repo`) performs resumable downloads from the HuggingFace Hub. It ensures that the disk-safe conversion peak never exceeds one raw shard plus the growing output directory [c/tools/convert_fp8_to_int4.py:4-6]().

### Oracle and Benchmarking
*   `make_glm_oracle.py`: Generates tiny random models to validate the C engine's forward pass against a Python reference [c/tools/make_glm_oracle.py:1-17]().
*   `make_glm_bench_model.py`: Creates medium-sized fixtures for performance benchmarking without requiring the full model.

### Weight Repair
`repair_mtp_int8.py` is a surgical utility that patches the MTP (Multi-Token Prediction) head. It upgrades specific tensors (like `eh_proj`) from 4-bit to 8-bit using HTTP range reads against the source repo to prevent precision loss that causes speculative decoding acceptance to drop to near zero [c/tools/repair_mtp_int8.py:1-12]().

For details on acquisition and verification, see [Model Download and Validation](#6.2).

**Conversion Logic Flow**
```mermaid
graph LR
    subgraph "convert_fp8_to_int4.py"
        direction TB
        INPUT["FP8 Tensor + _scale_inv"]
        DEQ["FP8 -> F32 Dequant"]
        CLASS["classify()"]
        GS4["quant_int4_grouped()"]
        I3["quant_int3_g64()"]
        E8["quant_e8() (IQ3)"]
        OUTPUT["STADIO B Container"]

        INPUT --> DEQ
        DEQ --> CLASS
        CLASS -->|Default| GS4
        CLASS -->|--bits 3| I3
        CLASS -->|--ebits e8| E8
        GS4 --> OUTPUT
        I3 --> OUTPUT
        E8 --> OUTPUT
    end
```
Sources: [c/tools/convert_fp8_to_int4.py:54-61](), [c/tools/convert_fp8_to_int4.py:111-123](), [c/tests/test_int3_convert.py:1-6]()

## Summary of Component Roles

| File | Primary Role | Key Entities |
| :--- | :--- | :--- |
| `convert_fp8_to_int4.py` | Main conversion logic | `quant_int4_grouped`, `quant_e8`, `quant_int3_g64` |
| `repair_mtp_int8.py` | MTP precision patch | `fetch_f32` (HTTP Range), `quant_int8`, `write_shard` |
| `make_glm_oracle.py` | Regression Testing | `GlmMoeDsaConfig`, `ref_glm.json` |
| `repack_rans.py` | Entropy Coding | `rans_ctypes`, `librans.so` |

Sources: [c/tools/convert_fp8_to_int4.py:109-111](), [c/tools/repair_mtp_int8.py:116-120](), [c/tests/test_int3_load.c:1-5]()

---

- [FP8 to int4 Converter (convert_fp8_to_int4.py)](#6.1)
- [Model Download and Validation](#6.2)
- [int4-rans256-g0 Entropy Codec and IQ3 Packing](#6.3)

---

