<!-- source: DeepWiki mcp.deepwiki.com · repo opensetlabs/openset-llm · page 7 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench/analyze.py](bench/analyze.py)
- [bench/test_context_analysis.py](bench/test_context_analysis.py)
- [bench/test_multi_analysis_classes.py](bench/test_multi_analysis_classes.py)
- [bench/test_replay_analysis_failures.py](bench/test_replay_analysis_failures.py)
- [install.sh](install.sh)
- [kernels/attn-fast.inc](kernels/attn-fast.inc)
- [patches/0008-attention-kernel.patch](patches/0008-attention-kernel.patch)
- [scripts/graft_mtp.py](scripts/graft_mtp.py)
- [tests/test_attention_concurrent_graphs.py](tests/test_attention_concurrent_graphs.py)
- [tests/test_attention_workspace.py](tests/test_attention_workspace.py)
- [tests/test_graft_alignment.py](tests/test_graft_alignment.py)
- [tests/test_graft_atomic_output.py](tests/test_graft_atomic_output.py)
- [tests/test_graft_byte_order.py](tests/test_graft_byte_order.py)
- [tests/test_graft_metadata_types.py](tests/test_graft_metadata_types.py)
- [tests/test_graft_output_identity.py](tests/test_graft_output_identity.py)
- [tests/test_graft_sidecar_compatibility.py](tests/test_graft_sidecar_compatibility.py)
- [tests/test_install_download_validation.py](tests/test_install_download_validation.py)
- [tests/test_install_range_fallback.py](tests/test_install_range_fallback.py)

</details>



## Purpose and Scope

This page defines technical terms, runtime abbreviations, benchmark dimensions, and architecture concepts used across the `openset-llm` codebase. Each entry bridges conceptual terminology to its underlying implementation, configuration flags, and file paths.

---

## Architectural and Runtime Terms

### Arm
An isolated engine configuration, build variant, or command-line setting tested within the benchmark suite (e.g., `ours`, `ours_ns`, `ik`, `prism`).
- **Sources**: `bench/analyze.py:67-88` [bench/analyze.py:67-88]()

### Box
A designated physical or virtual test machine node (e.g., `e1`, `e2`, `e3`, `d1`) housing specific hardware characteristics (such as Ice Lake or Zen 4 CPUs) used for comparative benchmark execution.
- **Sources**: `bench/analyze.py:5-12` [bench/analyze.py:5-12]()

### CPU Path
The capability-detection routine that inspects CPU instruction sets via `/proc/cpuinfo` to select between full AVX-512 VNNI + VBMI kernels, partial VNNI paths, or 256-bit AVX2 fallback engines.
- **Sources**: `install.sh:59-83` [install.sh:59-83]()

### Engine-ID
A unique, deterministic build fingerprint hash computed from the pinned llama.cpp fork commit SHA, patch files, and custom SIMD kernel sources.
- **Sources**: `install.sh:48-50` [install.sh:48-50]()

### GGUF (Grand Unified Format)
The file format used to store model weights, tokenizer metadata, and tensor configurations, parsed and written via Python bindings using `GGUFReader` and `GGUFWriter`.
- **Sources**: `scripts/graft_mtp.py:32-35` [scripts/graft_mtp.py:32-35]()

### Grafting
The deterministic structural merging process that extracts the next-token-prediction layer (`blk.64.*`) from an MTP sidecar GGUF and appends it to a base model GGUF while incrementing the tensor block count.
- **Sources**: `scripts/graft_mtp.py:1-93` [scripts/graft_mtp.py:1-93]()

### KV Quant (KV Cache Quantization)
Low-bit representations for Key-Value cache tensors (`GGML_TYPE_Q8_K`, `GGML_TYPE_KV4`, `GGML_TYPE_KV5`, `GGML_TYPE_KV6`) designed to compress memory footprint during attention calculations.
- **Sources**: `kernels/attn-fast.inc:8-45` [kernels/attn-fast.inc:8-45](), `patches/0008-attention-kernel.patch:5-10` [patches/0008-attention-kernel.patch:5-10]()

### MTP Head (Next-Token-Prediction Head)
An auxiliary transformer block trained to predict subsequent tokens, grafted onto base models to enable speculative decoding and speed up token generation.
- **Sources**: `scripts/graft_mtp.py:1-9` [scripts/graft_mtp.py:1-9](), `install.sh:10` [install.sh:10]()

### Pass@1
A correctness metric representing the percentage of programming or reasoning benchmark problems solved successfully on the first candidate generation attempt.
- **Sources**: `README.md:50-52` [README.md:50-52]()

### Prefix State
Persistent prompt evaluation states stored under `~/.openset-llm/state` to allow multi-turn chat sessions and streaming requests to resume without re-evaluating prompt token history.
- **Sources**: `install.sh:18-18` [install.sh:18-18]()

### Shard / Split
Partitioning strategies that divide key-value chunks, query groups, or execution tasks across thread pools and compute nodes during flash-attention and graph execution.
- **Sources**: `kernels/attn-fast.inc:14-19` [kernels/attn-fast.inc:14-19](), `patches/0008-attention-kernel.patch:16-33` [patches/0008-attention-kernel.patch:16-33]()

### Speculative Decoding
An inference optimization strategy where lightweight draft heads propose multi-token sequences that are verified in parallel batches against the ternary base model.
- **Sources**: `install.sh:10` [install.sh:10]()

### Ternary / PTQ1_0
Post-training quantization format where model weights are constrained to ternary values (`-1`, `0`, `1`), represented in model files such as `Ternary-Bonsai-2-27B-PTQ1_0.gguf`.
- **Sources**: `README.md:68-70` [README.md:68-70](), `install.sh:22` [install.sh:22]()

### TTFT & LCP
Metrics evaluating **Time to First Token** (initial latency before streaming begins) and **Long Context Processing** throughput stability over extended sequence lengths.
- **Sources**: `README.md:50-52` [README.md:50-52]()

---

## Conceptual to Code Entity Mappings

The following diagrams illustrate how high-level architectural concepts correspond directly to source code entities, functions, and files within `openset-llm`.

### Diagram 1: System Concepts to Implementation Modules

```mermaid
graph TD
    subgraph "Natural Language Space"
      NC1["Model Grafting Pipeline"]
      NC2["CPU Feature Detection"]
      NC3["Fused Attention Kernel"]
    end

    subgraph "Code Entity Space"
      CE1["scripts/graft_mtp.py:main()"]
      CE2["install.sh:cpu_path()"]
      CE3["kernels/attn-fast.inc:attnf_forward()"]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
```
- **Sources**: `install.sh:59-83` [install.sh:59-83](), `scripts/graft_mtp.py:20-97` [scripts/graft_mtp.py:20-97](), `kernels/attn-fast.inc:1-50` [kernels/attn-fast.inc:1-50]()

### Diagram 2: Benchmark and Packaging Concepts to Analysis Modules

```mermaid
graph TD
    subgraph "Natural Language Space"
      BC1["Test Environment Node (Box)"]
      BC2["Engine Variant (Arm)"]
      BC3["Build Fingerprint Hash"]
    end

    subgraph "Code Entity Space"
      CC1["bench/analyze.py:box_of()"]
      CC2["bench/analyze.py:short()"]
      CC3["install.sh:engine_id()"]
    end

    BC1 --> CC1
    BC2 --> CC2
    BC3 --> CC3
```
- **Sources**: `install.sh:48-50` [install.sh:48-50](), `bench/analyze.py:46-47` [bench/analyze.py:46-47](), `bench/analyze.py:63-102` [bench/analyze.py:63-102]()