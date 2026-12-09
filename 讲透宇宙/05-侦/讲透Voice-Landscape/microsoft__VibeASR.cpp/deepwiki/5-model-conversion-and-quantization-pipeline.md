<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/VibeASR.cpp · page 5 Model Conversion and Quantization Pipeline · fetched 2026-12-09 -->

# Model Conversion and Quantization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [media/report_overview.png](media/report_overview.png)
- [utils/convert-ms-to-gguf-bitnet.py](utils/convert-ms-to-gguf-bitnet.py)
- [utils/convert_lm_to_gguf.py](utils/convert_lm_to_gguf.py)
- [utils/convert_vae_to_gguf.py](utils/convert_vae_to_gguf.py)

</details>



The **VibeASR.cpp** model preparation pipeline is responsible for transforming high-precision SafeTensors weights from the VibeVoice-ASR training output into highly optimized GGUF files. This process is bifurcated into two distinct workflows: one for the **VAE Audio Encoder** and another for the **Language Model (LM) Decoder**.

The pipeline ensures that tensors are correctly renamed, padded for SIMD alignment, and quantized to specialized formats (I8_S for VAE and I2_S/Q6_K for LM) that the C++ inference engine can execute efficiently.

### Pipeline Overview

The conversion process involves extracting the dual-tokenizer system (acoustic and semantic) and the Qwen2.5-based BitNet backbone. Because these components use different quantization strategies and architectural constraints, they are handled by separate scripts.

#### Data Flow Diagram
This diagram illustrates how raw SafeTensors are processed through the conversion utilities to produce the final GGUF artifacts used by the inference engine.

```mermaid
graph TD
    subgraph "Natural Language / Training Space"
        ST["SafeTensors (BF16/FP16)"]
        CFG["config.json (Nested)"]
    end

    subgraph "Code Entity Space: Conversion Pipeline"
        CV_VAE["convert_vae_to_gguf.py"]
        CV_LM_WRAP["convert_lm_to_gguf.py"]
        CV_LM_CORE["convert-ms-to-gguf-bitnet.py"]
        
        ST -- "mmap & filter" --> CV_VAE
        ST -- "quant_weight_fp16" --> CV_LM_WRAP
        CFG -- "Flatten decoder_config" --> CV_LM_WRAP
        CV_LM_WRAP -- "Orchestrate" --> CV_LM_CORE
    end

    subgraph "GGUF Output Space"
        VAE_GGUF["vibeasr-vae.gguf (I8_S/F32)"]
        LM_GGUF["vibeasr-lm.gguf (I2_S/Q6_K)"]
    end

    CV_VAE --> VAE_GGUF
    CV_LM_CORE --> LM_GGUF
```
**Sources:** [utils/convert_vae_to_gguf.py:3-12](), [utils/convert_lm_to_gguf.py:2-9]()

---

### VAE Conversion: I8_S Optimization

The VAE conversion script extracts the acoustic and semantic tokenizer encoders from the base model. A critical step in this pipeline is the preparation of weights for the custom **I8_S** (8-bit signed integer) SIMD kernels.

- **SIMD Alignment:** The script uses `pad_conv_weight_for_simd` and `pad_depthwise_conv_weight_for_simd` to ensure convolution kernels are padded to 4, 8, or 16 elements [utils/convert_vae_to_gguf.py:90-178]().
- **Metadata Injection:** It populates GGUF metadata keys such as `vae.acoustic.output_dim` and `vae.semantic.downsample_strides` which are required by the C++ `AudioVAEEncoder` to build the computation graph [utils/convert_vae_to_gguf.py:246-268]().
- **Tensor Renaming:** Tensors are prefixed with `acoustic.` or `semantic.` to allow the VAE loader to distinguish between the two tokenizer paths [utils/convert_vae_to_gguf.py:181-199]().

For detailed documentation on VAE weight processing, see **[VAE Conversion: convert_vae_to_gguf.py](#5.1)**.

**Sources:** [utils/convert_vae_to_gguf.py:181-206](), [utils/convert_vae_to_gguf.py:246-268]()

---

### LM Conversion: BitNet and 2-Bit Quantization

The LM conversion pipeline handles the Qwen2.5-1.5B BitNet model. This is a multi-stage process that involves ternary weight preprocessing followed by GGUF serialization and final quantization.

- **Ternary Preprocessing:** The `quant_weight_fp16` function in `convert_lm_to_gguf.py` scales and rounds BitNet projection weights to the ternary set `{-1, 0, 1}` before they are written to a temporary SafeTensors file [utils/convert_lm_to_gguf.py:45-50]().
- **Config Flattening:** The script extracts the `decoder_config` from the multimodal `config.json` to create a standard LLM configuration that `convert-ms-to-gguf-bitnet.py` can interpret [utils/convert_lm_to_gguf.py:139-151]().
- **Quantization Orchestration:** The pipeline utilizes `llama-quantize` (from the llama.cpp ecosystem) to perform the final conversion into `I2_S` for projection weights and `Q6_K` for other tensors.

For detailed documentation on the LM conversion steps and the BitNet-specific GGUF logic, see **[LM Conversion: convert_lm_to_gguf.py and convert-ms-to-gguf-bitnet.py](#5.2)**.

**Sources:** [utils/convert_lm_to_gguf.py:34-50](), [utils/convert-ms-to-gguf-bitnet.py:179-195]()

---

### Quantization Mapping
The following table summarizes the target quantization types for the different model components:

| Component | Weight Type | Quantization | Code Identifier |
| :--- | :--- | :--- | :--- |
| **VAE Convolutions** | Weights | I8_S | `GGML_TYPE_I8` |
| **VAE Normalization** | Gamma/Bias | F32 | `GGML_TYPE_F32` |
| **LM Projections** | Weights | I2_S | `GGML_TYPE_I2` |
| **LM Embeddings** | Weights | Q6_K / F32 | `GGML_TYPE_Q6_K` |
| **LM Norms** | Weights | F32 | `GGML_TYPE_F32` |

**Sources:** [utils/convert_vae_to_gguf.py:228-244](), [utils/convert-ms-to-gguf-bitnet.py:74-78](), [utils/convert-ms-to-gguf-bitnet.py:185-194]()

---

