<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · extra page KV Compression, Reuse and Security · fetched 2026-11-17 -->

# KV Compression, Reuse and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/kv_cache/01_concepts/compression/kv_cache_compression.md](09_inference_system/kv_cache/01_concepts/compression/kv_cache_compression.md)
- [09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md](09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md)
- [09_inference_system/kv_cache/01_concepts/cross_model/cross_model_kv_transfer.md](09_inference_system/kv_cache/01_concepts/cross_model/cross_model_kv_transfer.md)
- [09_inference_system/kv_cache/05_kv_security/auditing-prompt-caching.md](09_inference_system/kv_cache/05_kv_security/auditing-prompt-caching.md)
- [09_inference_system/kv_cache/05_kv_security/i-know-what-you-asked.md](09_inference_system/kv_cache/05_kv_security/i-know-what-you-asked.md)
- [09_inference_system/kv_cache/05_kv_security/kv-security-overview.md](09_inference_system/kv_cache/05_kv_security/kv-security-overview.md)
- [09_inference_system/kv_cache/05_kv_security/references/auditing-prompt-caching-report.md](09_inference_system/kv_cache/05_kv_security/references/auditing-prompt-caching-report.md)
- [09_inference_system/kv_cache/05_kv_security/references/i-know-what-you-asked-report.md](09_inference_system/kv_cache/05_kv_security/references/i-know-what-you-asked-report.md)
- [09_inference_system/kv_cache/05_kv_security/references/papers/auditing-prompt-caching-icml25.pdf](09_inference_system/kv_cache/05_kv_security/references/papers/auditing-prompt-caching-icml25.pdf)
- [09_inference_system/kv_cache/05_kv_security/references/papers/i-know-what-you-asked-ndss25.pdf](09_inference_system/kv_cache/05_kv_security/references/papers/i-know-what-you-asked-ndss25.pdf)
- [09_inference_system/kv_cache/05_kv_security/references/papers/shadow-in-the-cache-arxiv-2508.09442.pdf](09_inference_system/kv_cache/05_kv_security/references/papers/shadow-in-the-cache-arxiv-2508.09442.pdf)
- [09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md](09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md)
- [09_inference_system/kv_cache/05_kv_security/references/shadow-in-the-cache-report.md](09_inference_system/kv_cache/05_kv_security/references/shadow-in-the-cache-report.md)
- [09_inference_system/kv_cache/05_kv_security/shadow-in-the-cache.md](09_inference_system/kv_cache/05_kv_security/shadow-in-the-cache.md)
- [09_inference_system/kv_cache/06_kv_reuse/droidspeak.md](09_inference_system/kv_cache/06_kv_reuse/droidspeak.md)
- [09_inference_system/kv_cache/06_kv_reuse/kv-reuse-overview.md](09_inference_system/kv_cache/06_kv_reuse/kv-reuse-overview.md)
- [09_inference_system/kv_cache/06_kv_reuse/kvlink.md](09_inference_system/kv_cache/06_kv_reuse/kvlink.md)
- [09_inference_system/kv_cache/06_kv_reuse/references/droidspeak-report.md](09_inference_system/kv_cache/06_kv_reuse/references/droidspeak-report.md)
- [09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md](09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md)
- [09_inference_system/kv_cache/06_kv_reuse/references/papers/droidspeak-nsdi26.pdf](09_inference_system/kv_cache/06_kv_reuse/references/papers/droidspeak-nsdi26.pdf)
- [09_inference_system/kv_cache/06_kv_reuse/references/papers/kvlink-arxiv-2502.16002.pdf](09_inference_system/kv_cache/06_kv_reuse/references/papers/kvlink-arxiv-2502.16002.pdf)
- [09_inference_system/kv_cache/07_kv_compression/echokv.md](09_inference_system/kv_cache/07_kv_compression/echokv.md)
- [09_inference_system/kv_cache/07_kv_compression/kv-compression-overview.md](09_inference_system/kv_cache/07_kv_compression/kv-compression-overview.md)
- [09_inference_system/kv_cache/07_kv_compression/references/compression-report.md](09_inference_system/kv_cache/07_kv_compression/references/compression-report.md)
- [09_inference_system/kv_cache/07_kv_compression/references/echokv-report.md](09_inference_system/kv_cache/07_kv_compression/references/echokv-report.md)
- [09_inference_system/kv_cache/07_kv_compression/references/papers/echokv-arxiv-2603.22910.pdf](09_inference_system/kv_cache/07_kv_compression/references/papers/echokv-arxiv-2603.22910.pdf)
- [09_inference_system/kv_cache/07_kv_compression/references/papers/sals-arxiv-2510.24273.pdf](09_inference_system/kv_cache/07_kv_compression/references/papers/sals-arxiv-2510.24273.pdf)
- [09_inference_system/kv_cache/07_kv_compression/references/papers/self-indexing-kvcache-arxiv-2603.14224.pdf](09_inference_system/kv_cache/07_kv_compression/references/papers/self-indexing-kvcache-arxiv-2603.14224.pdf)
- [09_inference_system/kv_cache/07_kv_compression/references/sals-report.md](09_inference_system/kv_cache/07_kv_compression/references/sals-report.md)
- [09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md](09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md)
- [09_inference_system/kv_cache/07_kv_compression/sals.md](09_inference_system/kv_cache/07_kv_compression/sals.md)
- [09_inference_system/kv_cache/07_kv_compression/self-indexing.md](09_inference_system/kv_cache/07_kv_compression/self-indexing.md)

</details>



## Purpose and Scope

This page covers advanced KV cache optimization techniques beyond baseline page allocation, focusing on three core pillars:
1. **KV Compression & Quantization**: Advanced compression paradigms including similarity-based reconstruction (EchoKV), pre-RoPE latent space extraction (SALS), self-indexing compressed keys, and granular quantization modes (`KVQuantMode` in vLLM).
2. **Cross-Model Transfer & Reuse**: Inter-model KV transfer pipelines and document/agent-level reuse architectures (KVLink, DroidSpeak).
3. **Cache-Based Security & Privacy**: Side-channel vulnerability analysis, prompt caching auditing, and reconstruction threats like "Shadow in the Cache" and "I Know What You Asked".

---

## 1. Advanced KV Compression: EchoKV, SALS, and Self-Indexing

Modern compression strategies move beyond simple uniform quantization or rigid low-rank approximation (such as Palu or CommonKV) by leveraging structural redundancies in the token, feature, and layer dimensions `[09_inference_system/kv_cache/01_concepts/compression/kv_cache_compression.md:1-58]`.

### EchoKV: Similarity-Based Reconstruction
EchoKV bypasses traditional explicit compression-decompression pipelines by dropping non-essential dimensions and training a lightweight linear prediction network per layer `[09_inference_system/kv_cache/07_kv_compression/echokv.md:1-48]`. 
* **Layer Grouping & Global Input**: Layers are partitioned into groups of size $S$. The first layer in each group preserves full cache precision to serve as global context (`C_global`), while subsequent layers retain only the first $m$ flattened dimensions (`C_local`) `[09_inference_system/kv_cache/07_kv_compression/references/echokv-report.md:25-30]`.
* **Two-Stage Training**: Stage 1 minimizes KV-MSE to align feature representations, while Stage 2 optimizes Output MSE (O-MSE) directly against the attention output, bypassing the high memory overhead of QK-KL divergence matrices `[09_inference_system/kv_cache/07_kv_compression/references/echokv-report.md:30-35]`.

### SALS: Latent Space Sparse Attention
SALS addresses the limitation where rotary position embeddings (RoPE) inflate key variance and rank, making post-RoPE low-rank approximations unstable `[09_inference_system/kv_cache/07_kv_compression/references/sals-report.md:15-25]`.
* **Pre-RoPE Latent Space**: Keys are projected via a shared multi-head joint projection matrix $U_r$ derived from offline calibration corpus data before RoPE is applied `[09_inference_system/kv_cache/07_kv_compression/references/sals-report.md:28-35]`.
* **Top-$K$ Selection & Fusion**: Attention scoring and token selection occur directly in the low-rank latent space (`q̃` and `k̃`), with full-precision reconstruction restricted strictly to the selected subset using custom Triton fusion kernels `[09_inference_system/kv_cache/07_kv_compression/references/sals-report.md:35-45]`.

### Self-Indexing KVCache
Self-Indexing unifies compression and sparse retrieval by treating sign-based 1-bit vector quantization codes as direct search indices `[09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md:5-25]`.
* **Sign-Based 1-bit VQ**: Keys are grouped into 4-dimensional sub-vectors along the head dimension, extracting their sign bits $s = \text{sign}(k) \in \{-1, +1\}^4$ and mapping them into a 16-slot codebook `[09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md:25-30]`.
* **LUT-GEMV Kernel**: Queries index pre-computed lookup tables (LUT) directly in the compressed domain, replacing full-precision dot products with lightweight additions and table lookups executed by customized CUDA kernels `[09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md:35-42]`.

```mermaid
title "Natural Language to Code Entities: KV Compression Frameworks"
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["Similarity-Based Reconstruction (EchoKV)"]
        NL2["Pre-RoPE Latent Projection (SALS)"]
        NL3["Sign-Based 1-bit VQ & Indexing (Self-Indexing)"]
    end

    subgraph CodeEntity["Code Entity Space"]
        CE1["Linear Predictor Weights W_i & O-MSE Loss"]
        CE2["Shared Joint Projection U_r & Triton Fusion Kernel"]
        CE3["Codebook Lookup Table & Custom LUT-GEMV CUDA Kernel"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
Sources: `09_inference_system/kv_cache/01_concepts/compression/kv_cache_compression.md:1-58`, `09_inference_system/kv_cache/07_kv_compression/echokv.md:1-48`, `09_inference_system/kv_cache/07_kv_compression/references/sals-report.md:25-45`, `09_inference_system/kv_cache/07_kv_compression/references/self-indexing-report.md:25-45`

---

## 2. KV Quantization Mechanics and vLLM Integration

Quantization reduces memory footprint by mapping floating-point KV tensors to lower bit-widths, though error propagation through the softmax activation requires careful scale management `[09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:1-42]`.

### Quantization Granularity Modes
vLLM defines quantization strategies via the `KVQuantMode` enumeration [09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:45-56]:
* **`FP8_PER_TENSOR`**: A single scale factor spans the entire tensor `K_fp8 = K_fp16 / scale`. Easy to implement without custom kernels, but sensitive to outliers `[09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:58-66]`.
* **`INT8_PER_TOKEN_HEAD` / `FP8_PER_TOKEN_HEAD` / `INT4_PER_TOKEN_HEAD`**: Computes independent scaling factors per token and per KV head (`scale[i][j]`), isolating outlier tokens and preserving attention accuracy at the cost of modest scale metadata storage `[09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:68-93]`.
* **`NVFP4`**: Hardware-native 4-bit floating point format introduced in Blackwell architectures, utilizing FP8 block-wise scaling across the head dimension for extreme compression `[09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:95-104]`.

Sources: `09_inference_system/kv_cache/01_concepts/compression/kv_cache_quantization.md:1-104`

---

## 3. Cross-Model Transfer and KV Reuse Systems (KVLink, DroidSpeak)

Optimizing inference latency in multi-model or document-heavy serving clusters often relies on reusing precomputed KV caches across requests.

### KVLink: Document-Level Pre-computation and Reuse
* **Positional Re-encoding**: Adjusts cached KV position embeddings to fit new global prompt offset configurations without requiring complete re-prefill `[09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md:30-38]`.
* **Link Token Training**: Introduces trainable connector tokens that bridge attention boundaries across disconnected document segments `[09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md:30-38]`.

### DroidSpeak & Cross-Model Transfer
* **Multi-Model Prefill Sharing**: Decouples prefill modules from fine-tuned decode variants, allowing disparate models sharing a common base architecture to consume identical prefix cache pools `[09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:43-52]`.
* **Cross-Model KV Transfer**: Maps key-value tensors across different hidden dimensions or head counts via linear projection matrices during disaggregated prefill-decode transfer.

Sources: `09_inference_system/kv_cache/01_concepts/cross_model/cross_model_kv_transfer.md:1-30`, `09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md:30-38`, `09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:43-52`

---

## 4. Cache-Based Security and Privacy Attacks

Automatic Prefix Caching (APC) and shared KV memory pools expose multi-tenant inference engines to severe side-channel and reconstruction vulnerabilities.

### Prompt Caching Audits and Side-Channels
* **Timing Oracles**: Cache hit vs. cache miss response latency discrepancies allow malicious tenants to probe whether a specific prefix exists in the global cache pool `[09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:55-64]`.
* **Auditing Frameworks**: Systematic probing frameworks (such as ICML's *Auditing Prompt Caching*) measure leakage rates and reconstruct private prompt substrings by monitoring token generation trajectories `[09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:1-24]`.

### Shadow in the Cache & Data Extraction
* **"Shadow in the Cache" (NDSS)** and **"I Know What You Asked" (NDSS)** demonstrate that cached key-value states can be mathematically inverted or exploited to extract sensitive user inputs, conversational history, or system prompts from shared memory blocks `[09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:1-24]`.

```mermaid
title "Natural Language to Code Entities: Security & Reuse Systems"
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        SEC1["Prompt Caching Timing Side-Channels"]
        SEC2["Cache Inversion & Extraction (Shadow in the Cache)"]
        REV1["Document-Level KV Reuse (KVLink)"]
    end

    subgraph CodeEntity["Code Entity Space"]
        CE_SEC1["PrefixWall / Prefix Caching Match Route (v1/router.py)"]
        CE_SEC2["Cache Block Hash Indexing (RadixTree / hash_cache_block)"]
        CE_REV1["Positional Re-encoding & Link Token Forward Pass"]
    end

    SEC1 --> CE_SEC1
    SEC2 --> CE_SEC2
    REV1 --> CE_REV1
```
Sources: `09_inference_system/kv_cache/05_kv_security/references/reuse-security-report.md:1-64`, `09_inference_system/kv_cache/06_kv_reuse/references/kvlink-report.md:30-38`

---

