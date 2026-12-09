<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 4 Compression Techniques · fetched 2026-11-28 -->

# Compression Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/guides/compression_schemes.md](docs/guides/compression_schemes.md)
- [docs/guides/entrypoints/model-free-ptq.md](docs/guides/entrypoints/model-free-ptq.md)
- [docs/index.md](docs/index.md)
- [docs/steps/choosing-scheme.md](docs/steps/choosing-scheme.md)
- [examples/model_free_ptq/qwen3_8_27b_mxfp6.py](examples/model_free_ptq/qwen3_8_27b_mxfp6.py)
- [examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py](examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py)
- [setup.py](setup.py)
- [tests/examples/test_example_scripts.py](tests/examples/test_example_scripts.py)

</details>



This page provides a high-level overview of the model compression techniques, formats, and algorithms supported in `llm-compressor`. The library provides modular components to optimize models for deployment with vLLM [README.md:27-31](). 

For detailed technical specifications, algorithms, and implementation deep-dives, see the child pages: [Quantization Overview](#4.1), [GPTQ Quantization](#4.2), [AWQ Quantization](#4.3), [SmoothQuant & Activation Smoothing](#4.4), [AutoRound Quantization](#4.5), [Sparsification & Expert Pruning](#4.6), [Transform Modifiers](#4.7), [Compression Formats & Model Saving](#4.8), and [HIGGS Mixed-Precision & QAD](#4.9).

## Compression Technique Categories

`llm-compressor` organizes optimization workflows into modular phases executed through the modifier system and compression formats.

| Category | Approach | Typical Compression Ratio | Accuracy Impact |
|----------|----------|---------------------------|-----------------|
| **Quantization** | Reduce numerical precision of weights and activations | 2x–8x | Low to moderate |
| **Sparsification & Pruning** | Remove redundant weights or collapse low-saliency mixture-of-experts (MoE) | 1.5x–4x | Low to moderate |
| **Transformations** | Rotations (SpinQuant) and channel smoothing (SmoothQuant) | N/A (Pre-processing) | Improves recovery |

Sources: [docs/guides/compression_schemes.md:1-12](), [docs/steps/choosing-scheme.md:11-20]()

## Quantization and Modifier Code Mapping

The following diagram bridges conceptual quantization algorithms to their underlying Python class implementations in the codebase.

```mermaid
graph TD
    subgraph "Conceptual Quantization"
        AlgGPTQ["GPTQ Algorithm"]
        AlgAWQ["AWQ Algorithm"]
        AlgSmooth["SmoothQuant Smoothing"]
        AlgRound["AutoRound Optimization"]
        AlgQAD["Quantization-Aware Distillation"]
    end

    subgraph "Code Entity Space"
        GPTQMod["GPTQModifier<br/>llmcompressor.modifiers.gptq.base"]
        AWQMod["AWQModifier<br/>llmcompressor.modifiers.transform.awq.base"]
        SmoothMod["SmoothQuantModifier<br/>llmcompressor.modifiers.transform.smoothquant.base"]
        RoundMod["AutoRoundModifier<br/>llmcompressor.modifiers.autoround.base"]
        QADMod["QADModifier<br/>llmcompressor.modifiers.quantization.qad"]
    end

    AlgGPTQ --> GPTQMod
    AlgAWQ --> AWQMod
    AlgSmooth --> SmoothMod
    AlgRound --> RoundMod
    AlgQAD --> QADMod
```

Sources: [src/llmcompressor/modifiers/gptq/base.py:47-52](), [src/llmcompressor/modifiers/transform/awq/base.py:55-67](), [src/llmcompressor/modifiers/transform/smoothquant/base.py:63-69]()

## Transform, Pruning, and Saving Code Mapping

The following diagram associates transform, expert pruning, and serialization features with their corresponding codebase entities.

```mermaid
graph TD
    subgraph "Transform & Pruning Concepts"
        ConceptSpin["Offline Hadamard Rotations"]
        ConceptREAP["Router-weighted Expert Pruning"]
        ConceptMoNe["MoNe Expert Novice Collapsing"]
        ConceptSave["Model Serialization"]
    end

    subgraph "Code Entity Space"
        SpinConv["SpinQuantConverter<br/>llmcompressor.transformers.tracing"]
        REAPMod["REAPModifier<br/>llmcompressor.modifiers.pruning.reap"]
        MoNeMod["MoNeModifier<br/>llmcompressor.modifiers.pruning.mone"]
        Compressor["ModelCompressor<br/>compressed_tensors.compressors"]
    end

    ConceptSpin --> SpinConv
    ConceptREAP --> REAPMod
    ConceptMoNe --> MoNeMod
    ConceptSave --> Compressor
```

Sources: [README.md:52-64](), [docs/index.md:26-36]()

## Overview of Supported Techniques

### 4.1 Quantization Overview
Introduces foundational quantization concepts, including `QuantizationScheme`, `QuantizationArgs`, and granularities (`TENSOR`, `GROUP`, `CHANNEL`, `TOKEN`, `BLOCK`). Supports formats ranging from standard W8A8 and W4A16 to microscale formats like FP8, NVFP4, MXFP4, MXFP6, and MXFP8 [docs/guides/compression_schemes.md:1-14]().
- For details, see [Quantization Overview](#4.1).

### 4.2 GPTQ Quantization
Implements second-order Hessian-based weight quantization via `GPTQModifier`. Features block-wise error propagation, activation ordering, batched MoE compression, dampening, and Triton kernel acceleration [README.md:62]().
- For details, see [GPTQ Quantization](#4.2).

### 4.3 AWQ Quantization
Details `AWQModifier` for activation-aware weight quantization. Utilizes grid search optimization, `duo_scaling`, static/dynamic `AWQMapping` resolution, and loss masking to preserve salient weight channels.
- For details, see [AWQ Quantization](#4.3).

### 4.4 SmoothQuant & Activation Smoothing
Describes `SmoothQuantModifier` and `LogarithmicEqualizationModifier`. Performs channel-wise smoothing to migrate outlier activation scales into weights, preparing models for quantization without accuracy degradation.
- For details, see [SmoothQuant & Activation Smoothing](#4.4).

### 4.5 AutoRound Quantization
Covers `AutoRoundModifier`, which applies signed gradient descent optimization to fine-tune rounding and clipping ranges. Integrates with the external `auto_round` library, supporting DDP and block-wise tuning.
- For details, see [AutoRound Quantization](#4.5).

### 4.6 Sparsification & Expert Pruning
Covers legacy pruning methods, alongside advanced MoE pruning techniques like REAP (Router-weighted Expert Activation Pruning) and MoNe (which collapses low-saliency experts into novice vectors instead of removing them). Includes saliency report generation [README.md:57-58]().
- For details, see [Sparsification & Expert Pruning](#4.6).

### 4.7 Transform Modifiers
Explains `SpinQuantModifier` (R1-R4 Hadamard rotations, norm fusion), `QuIPModifier`, offline `SpinQuantConverter` checkpoint manipulation, and `imatrix` importance score gathering [README.md:59]().
- For details, see [Transform Modifiers](#4.7).

### 4.8 Compression Formats & Model Saving
Describes the `compressed-tensors` format and `ModelCompressor` integrations. Covers format selection, `save_checkpoint`, config resaving, run-compressed paths, and checkpoint conversion utilities [docs/steps/choosing-scheme.md:75-83]().
- For details, see [Compression Formats & Model Saving](#4.8).

### 4.9 HIGGS Mixed-Precision & QAD
Documents the HIGGS entrypoint for layer MSE sensitivity analysis and integer linear programming (ILP) bitwidth solving, alongside `QADModifier` for block-wise quantization-aware distillation [README.md:54-55]().
- For details, see [HIGGS Mixed-Precision & QAD](#4.9).

Sources: [README.md:52-64](), [docs/guides/compression_schemes.md:1-14](), [docs/steps/choosing-scheme.md:75-83]()

---

