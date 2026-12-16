<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/BitNet · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [include/ggml-bitnet.h](include/ggml-bitnet.h)
- [src/README.md](src/README.md)
- [src/ggml-bitnet-mad.cpp](src/ggml-bitnet-mad.cpp)
- [utils/convert-bitnet-embedding-to-gguf.py](utils/convert-bitnet-embedding-to-gguf.py)

</details>



## Purpose and scope

This page defines terms used in BitNet.cpp and its supplied CPU-kernel and embedding-conversion documentation. It distinguishes model and file-format terminology from operations and kernel strategies, and points to the code or documentation where each term appears. The available source excerpts do not define every term listed in the requested glossary; those cases are identified rather than inferred. [README.md:50-56](); [src/README.md:1-17](); [src/ggml-bitnet-mad.cpp:51-96](); [utils/convert-bitnet-embedding-to-gguf.py:26-40]()

Sources: [README.md:50-56](); [src/README.md:1-17](); [src/ggml-bitnet-mad.cpp:51-96](); [utils/convert-bitnet-embedding-to-gguf.py:26-40]()

## Terms at a glance

| Term | Meaning in this codebase | Code or documentation pointer |
|---|---|---|
| BitNet b1.58 | A ternary-weight model family described as using 1.58 bits per weight; BitNet.cpp is presented as an inference framework for these models. [README.md:50-56](); [README.md:62-68]() | [README.md:50-56](); [README.md:62-68]() |
| I2_S | A GGML quantization type with CPU quantization and dot-product support in the supplied implementation. [src/ggml-bitnet-mad.cpp:11-15](); [src/ggml-bitnet-mad.cpp:51-96](); [src/ggml-bitnet-mad.cpp:198-203]() | `quantize_i2_s`, `ggml_vec_dot_i2_i8_s_1x1` |
| TL1 / TL2 | Names for architecture-specific lookup-table kernel variants exposed through build-conditioned declarations. The supplied header does not include their kernel implementations. [include/ggml-bitnet.h:41-48]() | `GGML_BITNET_ARM_TL1`, `GGML_BITNET_X86_TL2`, `ggml_qgemm_lut`, `ggml_preprocessor` |
| GGUF | The model container format used by the embedding conversion utility; the converter maps Hugging Face tensor names to GGUF names and writes tokenizer metadata. [utils/convert-bitnet-embedding-to-gguf.py:17-22](); [utils/convert-bitnet-embedding-to-gguf.py:26-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103]() | `build_tensor_name_map`, `get_vocab_base_pre` |
| W2A8 | A weight-and-activation computation strategy named in the CPU optimization documentation. The supplied excerpt does not specify its numeric representation or implementation details. [src/README.md:7-8]() | Documentation term; implementation not shown in supplied excerpts |
| Q6_K | A GGML quantization format recommended for embedding layers in the CPU optimization documentation. [src/README.md:16-17](); [src/README.md:33-46](); [src/README.md:113-148]() | `setup_env.py --quant-embd` usage described in documentation |
| GEMM / GEMV | Matrix-matrix and matrix-vector operations, respectively; the documentation associates GEMM with prompt processing and GEMV with token generation. [src/README.md:79-85]() | I2_S operations integrated into the llama.cpp compute graph |
| ACT_PARALLEL | A compile-time selection in `quantize_i2_s` for an activation-parallel quantization path. [src/ggml-bitnet-mad.cpp:51-58]() | `#if defined(ACT_PARALLEL)` |
| Prefill | The prompt-processing workload, contrasted with token generation; embedding-model performance is reported for prefill. [src/README.md:79-85](); [README.md:20-24](); [README.md:75-83]() | Prompt-processing workload |
| T-MAC | The supplied excerpts do not define this term or identify a corresponding code entity. No implementation meaning is asserted here. | No supporting source in the supplied excerpts |

Sources: [README.md:50-56](); [README.md:62-68](); [README.md:20-24](); [README.md:75-83](); [src/README.md:7-17](); [src/README.md:33-46](); [src/README.md:79-85](); [src/README.md:113-148](); [src/ggml-bitnet-mad.cpp:11-15](); [src/ggml-bitnet-mad.cpp:51-96](); [src/ggml-bitnet-mad.cpp:198-203](); [include/ggml-bitnet.h:41-48](); [utils/convert-bitnet-embedding-to-gguf.py:17-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103]()

## Model and quantization terms

### BitNet b1.58 and ternary weights

BitNet b1.58 denotes the ternary, 1.58-bit model family described in the project overview. The README characterizes BitNet.cpp as an inference framework for 1-bit LLMs, including BitNet b1.58, and describes the official 2B model as ternary and trained on 4 trillion tokens. [README.md:50-56](); [README.md:62-68]()

The “1.58-bit” description is a model/weight representation label, not a claim that every runtime tensor or operation uses exactly 1.58 physical bits. The supplied CPU code identifies `GGML_TYPE_I2_S` as the type passed to `ggml_row_size` and packs values into two-bit fields; it also stores a scale. [src/ggml-bitnet-mad.cpp:51-55](); [src/ggml-bitnet-mad.cpp:74-96]()

Sources: [README.md:50-56](); [README.md:62-68](); [src/ggml-bitnet-mad.cpp:51-55](); [src/ggml-bitnet-mad.cpp:74-96]()

### I2_S

`I2_S` is the GGML type identifier `GGML_TYPE_I2_S` used in the supplied CPU implementation. `quantize_i2_s` calculates a maximum-magnitude scale, maps values to three code values, packs those values into bytes, stores the scale after the packed data, and returns a size including an alignment allowance. [src/ggml-bitnet-mad.cpp:51-96]()

The source comments associate the intermediate codes `0`, `1`, and `2` with `-1`, `0`, and `1`, respectively. The packing arrangement differs by branch: the AVX-family non-`ACT_PARALLEL` path packs four rows into one byte, while the AVX-family `ACT_PARALLEL` path and the NEON path pack values from groups into bytes. [src/ggml-bitnet-mad.cpp:74-87](); [src/ggml-bitnet-mad.cpp:97-149](); [src/ggml-bitnet-mad.cpp:151-194]()

The block size is architecture-conditioned in this file: `QK_I2_S` is 128 under the listed x86 SIMD feature macros and 64 under `__ARM_NEON`. The dot-product function `ggml_vec_dot_i2_i8_s_1x1` accepts the I2_S data and signed 8-bit values in the shown AVX2 branch. [src/ggml-bitnet-mad.cpp:11-15](); [src/ggml-bitnet-mad.cpp:198-203]()

Sources: [src/ggml-bitnet-mad.cpp:11-15](); [src/ggml-bitnet-mad.cpp:51-96](); [src/ggml-bitnet-mad.cpp:97-149](); [src/ggml-bitnet-mad.cpp:151-194](); [src/ggml-bitnet-mad.cpp:198-203]()

### TL1 and TL2

`TL1` and `TL2` appear in `include/ggml-bitnet.h` as architecture-conditioned interfaces. When `GGML_BITNET_ARM_TL1` is defined, the header declares `ggml_qgemm_lut` and `ggml_preprocessor` with ARM-TL1 signatures. When `GGML_BITNET_X86_TL2` is defined, it declares those names with x86-TL2 signatures, including additional parameters such as `bs`, `BK`, and separate two-/three-bit lookup tables. [include/ggml-bitnet.h:41-48]()

These declarations establish the integration points and conditional names, but the supplied header does not define the functions’ bodies or explain the full TL1/TL2 encoding and execution algorithms. [include/ggml-bitnet.h:41-48]()

Sources: [include/ggml-bitnet.h:41-48]()

### GGUF

`GGUF` is the model-file format used by the embedding conversion utility. The converter imports `gguf`, optionally adds a repository-local `gguf-py` directory to the Python import path, and defines `build_tensor_name_map` to translate Hugging Face tensor names such as `embed_tokens.weight` into GGUF names such as `token_embd.weight`. [utils/convert-bitnet-embedding-to-gguf.py:17-40]()

The utility also handles tokenizer identity: `get_vocab_base_pre` tokenizes a test string, hashes the resulting token sequence, and uses recognized hashes to select a tokenizer pre-tokenizer name for GGUF metadata. [utils/convert-bitnet-embedding-to-gguf.py:94-103](); [utils/convert-bitnet-embedding-to-gguf.py:108-141]()

Sources: [utils/convert-bitnet-embedding-to-gguf.py:17-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103](); [utils/convert-bitnet-embedding-to-gguf.py:108-141]()

### W2A8

`W2A8` is the name used by the CPU optimization documentation for a vector-dot kernel with weight and activation computation. The documentation says that parallel processing of weights and activations was implemented in this kernel, but the supplied excerpt does not define the bit widths represented by “2” and “8,” nor does it provide the kernel’s source location. [src/README.md:7-8]()

Accordingly, this glossary uses `W2A8` only as the project’s documented kernel label and does not infer a specific storage layout or arithmetic implementation from the name. [src/README.md:7-8]()

Sources: [src/README.md:7-8]()

### Q6_K and embedding quantization

`Q6_K` is the embedding quantization format selected by the CPU optimization documentation after evaluating memory footprint, perplexity, and inference speed. The documented setup path is `setup_env.py --quant-embd`; the manual path invokes `build/bin/llama-quantize` with `--token-embedding-type Q6_K`. [src/README.md:33-46](); [src/README.md:113-148]()

In this context, embedding quantization applies to the token-embedding tensor rather than changing the documented I2_S matrix-kernel format. The manual command names the embedding type separately and supplies `I2_S` as another argument to the quantizer. [src/README.md:43-46]()

Sources: [src/README.md:33-46](); [src/README.md:113-148]()

## Operations and execution workloads

### GEMM and GEMV

`GEMM` means the matrix-matrix operation used in the documentation’s description of prompt processing; `GEMV` means the matrix-vector operation associated with token generation. The documentation says I2_S GEMM and GEMV operations are integrated into the GGML library and llama.cpp compute graph, with configurable block sizes for tiling. [src/README.md:79-85]()

The CPU optimization documentation also distinguishes configurable GEMM and GEMV block sizes and parallelism levels, controlled through `include/gemm-config.h`. Its example configuration names `ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, and `PARALLEL_SIZE`. [src/README.md:13-14](); [src/README.md:21-31]()

Sources: [src/README.md:13-14](); [src/README.md:21-31](); [src/README.md:79-85]()

### Prefill and token generation

`Prefill` is the prompt-processing phase: the CPU optimization documentation contrasts GEMM for prompt processing with GEMV for token generation. For embedding models, the README reports prefill speedups, and explicitly describes those measurements as prefill performance. [src/README.md:79-85](); [README.md:20-24](); [README.md:75-83]()

In the supplied materials, prefill is a workload label, not a function name. The excerpts do not provide a runtime function that marks the transition from prompt processing to autoregressive token generation. [src/README.md:79-85]()

Sources: [src/README.md:79-85](); [README.md:20-24](); [README.md:75-83]()

### ACT_PARALLEL

`ACT_PARALLEL` is a compile-time conditional in `quantize_i2_s`. In the AVX-family branch, defining it selects the path beginning at the `#if defined(ACT_PARALLEL)` guard; otherwise, the alternative branch asserts that `nrow` is divisible by four and packs four rows per output byte. [src/ggml-bitnet-mad.cpp:51-58](); [src/ggml-bitnet-mad.cpp:97-149]()

The optimization documentation describes activation parallelism as building on weight parallelism and amortizing I2_S weight-unpacking cost across multiple activation elements. It recommends activation parallelism for I2_S and says the current kernel defaults to it. [src/README.md:50-58]()

Sources: [src/ggml-bitnet-mad.cpp:51-58](); [src/ggml-bitnet-mad.cpp:97-149](); [src/README.md:50-58]()

### Weight parallelism and activation parallelism

The optimization documentation defines weight parallelism as processing multiple weight rows or columns in one kernel call, reducing kernel-launch overhead. It describes activation parallelism as reusing the I2_S unpacking work across multiple activation elements. [src/README.md:50-58]()

These terms describe parallelization strategies, not model formats. In the documentation’s benchmark discussion, the relative result depends on the matrix/workload size; activation parallelism is recommended for I2_S because of the unpacking cost it amortizes. [src/README.md:50-58](); [src/README.md:60-75]()

Sources: [src/README.md:50-58](); [src/README.md:60-75]()

### T-MAC

The supplied file excerpts do not contain a definition, declaration, or implementation named `T-MAC`. It is therefore listed as an unresolved term here; the available evidence does not support assigning it an algorithm, kernel role, or relationship to `TL1` or `TL2`.

Sources: No supporting source in the supplied excerpts.

## Natural-language terms mapped to code entities

The diagrams below map documentation vocabulary to names that can be searched in the supplied files. They summarize only relationships stated in those excerpts.

### I2_S conversion and CPU execution

**Diagram: I2_S glossary terms mapped to implementation identifiers**

```mermaid
flowchart LR
    A["Ternary BitNet weights"] --> B["I2_S"]
    B --> C["GGML_TYPE_I2_S"]
    C --> D["ggml_row_size"]
    B --> E["quantize_i2_s"]
    E --> F["ACT_PARALLEL"]
    E --> G["QK_I2_S"]
    B --> H["ggml_vec_dot_i2_i8_s_1x1"]
    I["Prompt processing"] --> J["GEMM"]
    K["Token generation"] --> L["GEMV"]
    J --> M["src/README.md"]
    L --> M
    H --> N["src/ggml-bitnet-mad.cpp"]
    E --> N
```

The diagram connects the documented BitNet/I2_S terminology to the type and function names in `src/ggml-bitnet-mad.cpp`, and connects the GEMM/GEMV workload terminology to the CPU optimization documentation. [README.md:50-56](); [src/ggml-bitnet-mad.cpp:51-55](); [src/ggml-bitnet-mad.cpp:198-203](); [src/README.md:79-85]()

Sources: [README.md:50-56](); [src/ggml-bitnet-mad.cpp:51-55](); [src/ggml-bitnet-mad.cpp:198-203](); [src/README.md:79-85]()

### Embedding conversion and GGUF naming

**Diagram: embedding-model vocabulary mapped to converter entities**

```mermaid
flowchart LR
    A["Hugging Face tensor names"] --> B["build_tensor_name_map"]
    B --> C["GGUF tensor names"]
    D["embed_tokens.weight"] --> B
    B --> E["token_embd.weight"]
    F["Tokenizer"] --> G["get_vocab_base_pre"]
    G --> H["tokenizer.ggml.pre"]
    I["Embedding quantization"] --> J["Q6_K"]
    K["Embedding model prefill"] --> L["Prefill workload"]
    M["utils/convert-bitnet-embedding-to-gguf.py"] --> B
    M --> G
    N["src/README.md"] --> J
```

The converter defines the Hugging Face-to-GGUF tensor mapping and tokenizer pre-tokenizer identification; the separate CPU optimization documentation names Q6_K as the recommended embedding quantization format. [utils/convert-bitnet-embedding-to-gguf.py:26-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103](); [src/README.md:113-148]()

Sources: [utils/convert-bitnet-embedding-to-gguf.py:26-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103](); [src/README.md:113-148]()

## Kernel and format reference

| Name | Category | What the supplied source establishes |
|---|---|---|
| `GGML_TYPE_I2_S` | GGML tensor type | Used by `quantize_i2_s` to obtain a row size. [src/ggml-bitnet-mad.cpp:51-55]() |
| `QK_I2_S` | Block-size macro | Defined as 128 for the listed x86 SIMD macros and 64 for NEON. [src/ggml-bitnet-mad.cpp:11-15]() |
| `quantize_i2_s` | Quantization function | Computes a scale, creates ternary-valued intermediate codes, packs values, and stores the scale. [src/ggml-bitnet-mad.cpp:51-96]() |
| `ggml_vec_dot_i2_i8_s_1x1` | Dot-product function | The shown AVX2 branch reads I2_S data as bytes and activations as signed 8-bit values. [src/ggml-bitnet-mad.cpp:198-203]() |
| `GGML_BITNET_ARM_TL1` | Build condition | Enables the ARM-TL1 `ggml_qgemm_lut` and `ggml_preprocessor` declarations. [include/ggml-bitnet.h:41-44]() |
| `GGML_BITNET_X86_TL2` | Build condition | Enables the x86-TL2 declarations for `ggml_qgemm_lut` and `ggml_preprocessor`. [include/ggml-bitnet.h:45-48]() |
| `build_tensor_name_map` | Converter function | Builds a Hugging Face tensor-name to GGUF tensor-name mapping. [utils/convert-bitnet-embedding-to-gguf.py:36-40]() |
| `get_vocab_base_pre` | Converter function | Identifies a tokenizer pre-tokenizer using a tokenized test string and its hash. [utils/convert-bitnet-embedding-to-gguf.py:94-103]() |

Sources: [src/ggml-bitnet-mad.cpp:11-15](); [src/ggml-bitnet-mad.cpp:51-96](); [src/ggml-bitnet-mad.cpp:198-203](); [include/ggml-bitnet.h:41-48](); [utils/convert-bitnet-embedding-to-gguf.py:36-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103]()