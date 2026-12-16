<!-- source: DeepWiki mcp.deepwiki.com · repo opensetlabs/openset-llm · page 3 Engine: Patches and Kernels · fetched 2026-12-07 -->

# Engine: Patches and Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patches/apply.sh](patches/apply.sh)
- [tests/test_patch_failure.py](tests/test_patch_failure.py)

</details>



This page covers how the pinned `llama.cpp` fork is modified to enable CPU-only inference of ternary models within tight memory bounds. The engine modifications consist of a sequenced patch series (`patches/` [patches/apply.sh:1-31]()) and hand-written SIMD kernels (`kernels/` [patches/apply.sh:4-5]()). 

For deeper technical dives, refer to the child pages:
- For individual patches (`0001` through `0010`) and application mechanics, see [Patch Series](#3.1).
- For assembly/SIMD kernel implementations (`ptq1-*`, `x1-q4k.inc`, `attn-fast.inc`, `kvq.h`), see [SIMD Kernels (PTQ1, attention, KV quant)](#3.2).
- For speculative decoding, MTP draft heads, and disk prefix state management, see [Speculative Decoding and Prefix Resume](#3.3).

---

## 1. Engine Architecture and Component Mapping

The engine layer bridges high-level server requests with low-level CPU execution by replacing or augmenting core `llama.cpp` subsystems. The custom components include the PTQ1 fast ternary multiplication paths, fused decode operators, speculative decoding acceleration, and custom quantization schemes for the Key-Value cache.

```mermaid
graph TD
    sub5["High-Level Server"] -->|"Execute Forward"| sub1["ggml_compute_forward_mul_mat"]
    sub1 -->|"Dispatch PTQ1"| sub2["kernels/ptq1-fast.inc"]
    sub2 -->|"AVX-512 / VBMI / AVX2"| sub3["CPU Execution Units"]
    
    sub4["Decode Graph"] -->|"Fuse Norm/GLU/Sign"| sub6["0002-k6-fusion.patch"]
    sub7["Speculative Draft"] -->|"MTP Heads & X1/X2"| sub8["x1-q4k.inc"]
    sub9["Attention & KV Cache"] -->|"Flash Attention Ext"| sub10["kernels/attn-fast.inc"]
    sub9 -->|"KV Quantization"| sub11["kernels/kvq.h"]

    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub2 fill:none,stroke:#000,stroke-width:2px
    style sub10 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Engine architecture component mapping from high-level forward dispatch to low-level SIMD headers and patch series.*

Sources: `patches/apply.sh` [patches/apply.sh:1-31]()

---

## 2. Patch Series Overview

The engine relies on an ordered sequence of ten patches applied to a pinned `llama.cpp` checkout at commit `e3de715` [patches/apply.sh:2](). These patches wire in the ternary GEMM paths, fusion layers, speculative execution controls, and resume logic. 

The patch application process is handled atomically via `patches/apply.sh` [patches/apply.sh:1-31](), which copies necessary kernel headers into `ggml/src/ggml-cpu/` [patches/apply.sh:4-25](), resets modified files, and applies patches in strict numerical sequence [patches/apply.sh:26-31](). If any patch fails to apply, the script aborts immediately and leaves the working tree clean of partial updates, a behavior validated by regression test suites [tests/test_patch_failure.py:12-40]().

```mermaid
graph TD
    start["sh patches/apply.sh <checkout>"] --> copy["Copy kernels/* to ggml/src/ggml-cpu/"]
    copy --> reset["Git checkout target files"]
    reset --> loop["Iterate 0001 to 0010 patches"]
    loop --> apply{"git apply patch"}
    apply -->|Success| next["Next patch"]
    apply -->|Failure| abort["Abort and preserve tree state"]

    style start fill:none,stroke:#000,stroke-width:2px
    style apply fill:none,stroke:#000,stroke-width:2px
    style abort fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Patch application lifecycle and failure handling managed by `patches/apply.sh` [patches/apply.sh:1-31]() and tested in `tests/test_patch_failure.py` [tests/test_patch_failure.py:12-40]().*

For details on individual patches (`0001` through `0010`), failure handling, and idempotent execution, see [Patch Series](#3.1).

Sources: `patches/apply.sh` [patches/apply.sh:1-31](), `tests/test_patch_failure.py` [tests/test_patch_failure.py:1-43]()

---

## 3. Hand-Written SIMD Kernels

To achieve real-time performance on CPU hardware without hardware accelerators, `openset-llm` bypasses standard fallback loops with hand-written SIMD instruction sets. These reside in the `kernels/` directory [patches/apply.sh:4-5]() and are integrated directly into the `ggml` CPU backend [patches/apply.sh:4()].

Key kernel components include:
- **PTQ1 Fast Path (`ptq1-*.inc`)**: Optimized AVX-512, VBMI, AVX2, and panelized implementations for ternary matrix multiplication [patches/apply.sh:4-5,24-25]().
- **Speculation Acceleration (`x1-q4k.inc`)**: Specialized quantization and dot-product routines for multi-token prediction draft heads [patches/apply.sh:8,25]().
- **Attention and KV Quantization (`attn-fast.inc`, `kvq.h`)**: Custom flash attention extensions and 5-bit, 6-bit, and 8-bit Key-Value cache representations (`kv5`, `kv6`, `q8_K`) to minimize memory footprints [patches/apply.sh:14-17,25]().

For details on register allocation, instruction dispatch, and verification tests, see [SIMD Kernels (PTQ1, attention, KV quant)](#3.2).

Sources: `patches/apply.sh` [patches/apply.sh:1-31]()

---

## 4. Speculative Decoding and Prefix State Resume

The engine supports speculative execution strategies via Multi-Token Prediction (MTP) draft heads, adaptive depth bounds, and persistent disk-based prefix states stored under `~/.openset-llm/state` [patches/apply.sh:10,18-20](). These mechanisms allow the inference server to resume context states across restarts without re-evaluating historical prompts, and support multi-stream execution (`serve --multi`) with trailer-sealed state files to protect against incomplete disk writes [patches/apply.sh:18-20]().

For details on speculative depth bounds, model-identity invalidation, and multi-stream resume mechanics, see [Speculative Decoding and Prefix Resume](#3.3).

Sources: `patches/apply.sh` [patches/apply.sh:1-31]()

---

