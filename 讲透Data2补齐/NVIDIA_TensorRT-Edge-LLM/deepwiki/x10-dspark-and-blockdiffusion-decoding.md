<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page DSpark and BlockDiffusion Decoding · fetched 2026-11-22 -->

# DSpark and BlockDiffusion Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/specDecodeConfigUtils.h](cpp/common/specDecodeConfigUtils.h)

</details>



This page documents the high-performance advanced decoding strategies in TensorRT-Edge-LLM: **DSpark speculative decoding** and **BlockDiffusion non-autoregressive decoding**. These strategies accelerate inference for advanced model architectures like Qwen3 and DiffusionGemma through parallel token generation, tree-based verification, and diffusion-based block generation.

---

## DSpark Speculative Decoding

DSpark is a speculative decoding strategy utilizing a dedicated draft model to generate multiple candidate tokens, which are verified in parallel by the target LLM. It integrates the **DDTree** (Dynamic Decoding Tree) structure for multi-candidate management. Configuration parsing detects DSpark engines via flags such as `dspark_base` and `is_dspark_draft` [cpp/common/specDecodeConfigUtils.h:27-44]().

### Architecture and Data Flow

The DSpark system coordinates candidate generation and verification via C++ components including `DSparkDecoder` and `DSparkDraftModel`.

**DSpark Decoding Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Prompt"]
        Output["Verified Tokens"]
    end

    subgraph "Code Entity Space (edgellmCore)"
        direction TB
        DS_DEC["DSparkDecoder"]
        DS_DRAFT["DSparkDraftModel"]
        DDTREE["DDTree Management"]
        
        Input --> DS_DEC
        DS_DEC -->|1. Request Draft| DS_DRAFT
        DS_DRAFT -->|2. Generate Candidates| DDTREE
        DDTREE -->|3. Speculative Tokens| DS_DEC
        DS_DEC -->|4. Verify with Target Engine| DS_DEC
        DS_DEC -->|5. Accept/Reject| Output
    end
```
Sources: [cpp/common/specDecodeConfigUtils.h:27-44]()

### Key Components

| Class / Utility | Role | Source |
| :--- | :--- | :--- |
| `configRevealsSpecDecode` | Parses engine configuration JSON to detect spec-decoding flags including `dspark_base` and `is_dspark_draft`. | [cpp/common/specDecodeConfigUtils.h:27-44]() |
| `DSparkDecoder` | Implements `DecodingStrategy`, orchestrating the draft model and verifying tree-structured tokens. | [cpp/runtime/decoding/dsparkDecoder.h]() |
| `DSparkDraftModel` | Manages the lightweight draft engine for speculative token sequence generation. | [cpp/runtime/decoding/dsparkDraftModel.h]() |
| `CuteDslFMHARunner` | Provides underlying CUDA kernels for tree attention during verification. | [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:57-98]() |

Sources: [cpp/common/specDecodeConfigUtils.h:27-44](), [cpp/runtime/decoding/dsparkDecoder.cpp](), [cpp/runtime/decoding/dsparkDraftModel.cpp](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:57-98]()

---

## BlockDiffusion Decoding

BlockDiffusion is a non-autoregressive decoding strategy implemented for models such as `DiffusionGemma`. Instead of predicting tokens one-by-one, BlockDiffusion generates a block of tokens simultaneously via a diffusion process in token embedding space.

### System Mapping

The logical diffusion process maps to runtime C++ classes and kernel runners as illustrated below.

**BlockDiffusion Code Entity Map**
```mermaid
graph LR
    subgraph "Logic Space"
        DiffProc["Diffusion Process"]
        Backbone["Backbone Forward"]
        BlockGen["Block Generation"]
    end

    subgraph "Code Entity Space"
        BDD["BlockDiffusionDecoder"]
        DGB["DiffusionGemmaBackbone"]
        FMHA["CuteDslFMHAV2Runner"]
    end

    DiffProc --- BDD
    Backbone --- DGB
    BlockGen --- FMHA
    
    BDD -->|Uses| DGB
    DGB -->|Executes Kernels| FMHA
```
Sources: [cpp/runtime/decoding/blockDiffusionDecoder.cpp]()

### Implementation Details

*   **BlockDiffusionDecoder**: Manages iterative refinement, handling transitions from noise to discrete tokens across diffusion steps [cpp/runtime/decoding/blockDiffusionDecoder.cpp]().
*   **DiffusionGemmaBackbone**: Specialized backbone implementation supporting diffusion model requirements, including temporal embeddings and block-parallel processing.
*   **Attention Kernels**: Utilizes `CuteDslFMHAV2Runner` for context attention supporting sliding-causal and vision-block masks [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:45-51]().

### Kernel Support for BlockDiffusion
`CuteDslFMHAV2Runner` provides mask types for non-standard attention patterns:
*   `kCAUSAL`: Standard autoregressive masking.
*   `kSLIDING_CAUSAL`: Long-context diffusion.
*   `kVISION_BLOCK`: Gemma4 vision-block attention [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:109-112]().

Sources: [cpp/runtime/decoding/blockDiffusionDecoder.cpp](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:45-51](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.cpp:88-106]()

---

## Comparison of Advanced Decoding Strategies

| Feature | DSpark | BlockDiffusion |
| :--- | :--- | :--- |
| **Strategy Type** | Speculative (Autoregressive Verification) | Non-Autoregressive (Diffusion) |
| **Model Compatibility** | Qwen3, DSpark-compatible hybrids | DiffusionGemma |
| **Parallelism** | Tree-based candidate verification | Block-wide token generation |
| **Key Kernel** | `CuteDslFMHARunner` (Tree Attention) | `CuteDslFMHAV2Runner` (Vision Block) |
| **Configuration Detection** | `configRevealsSpecDecode` (`dspark_base`) | Backbone configuration |

Sources: [cpp/common/specDecodeConfigUtils.h:27-44](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:106-110](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.cpp:127-131]()

---

