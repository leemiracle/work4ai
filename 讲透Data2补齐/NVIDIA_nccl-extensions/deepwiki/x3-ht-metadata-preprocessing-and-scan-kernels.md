<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · extra page HT Metadata Preprocessing and Scan Kernels · fetched 2026-11-22 -->

# HT Metadata Preprocessing and Scan Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/count_kernel.cuh](nccl_ep/device/count_kernel.cuh)
- [nccl_ep/device/ht_compact_prob.cuh](nccl_ep/device/ht_compact_prob.cuh)
- [nccl_ep/device/jit/ht_compact_prob_jit.cuh](nccl_ep/device/jit/ht_compact_prob_jit.cuh)
- [nccl_ep/device/jit/preprocess_jit.cuh](nccl_ep/device/jit/preprocess_jit.cuh)
- [nccl_ep/device/scan_kernel.cuh](nccl_ep/device/scan_kernel.cuh)
- [nccl_ep/ht_compact_prob.h](nccl_ep/ht_compact_prob.h)

</details>



## Purpose and Scope

This page documents the High-Throughput (HT) metadata preprocessing and prefix scan pipelines within `nccl_ep`. The HT path relies on fine-grained metadata processing to calculate expert and rank token distribution histograms, resolve sparse-to-dense mappings, execute parallel prefix scans (`scan_impl_flat` and `scan_impl_em`), construct rank masks (`rank_mask_t`), and handle compact probability payloads. These preprocessing stages execute prior to TMA pull-push data movement, establishing the routing offsets and buffer allocations required by the communication primitives.

---

## 1. Count Metadata and Histogram Construction

The count-exchange pipeline builds per-destination-rank and per-expert token frequency histograms from routing tokens. The host passes configuration parameters via `build_count_metadata_param_t`, and device execution is handled by `build_count_metadata_impl`.

The kernel processes tokens across a grid-strided loop, reading routing indices from `topk_idx`, caching them into `cached_topk_idx` for dense probability reconstruction, and building destination rank bitmaps (`token_dst_rank_bitmap`) alongside atomic increments for expert counts (`cnt_expert`) and rank counts (`cnt_rank`).

```
[build_count_metadata_param_t] --> [build_count_metadata_impl]
                                         |
         +-------------------------------+-------------------------------+
         |                               |                               |
         v                               v                               v
[cnt_expert histogram]         [cnt_rank histogram]           [token_dst_rank_bitmap]
```

Key symbols involved in count metadata preprocessing:
- `build_count_metadata_param_t`: Configuration structure defining input expert indices, output counters, and LSA team sizing [nccl_ep/device/count_kernel.cuh:15-29]().
- `build_count_metadata_impl`: Template device function performing token frequency histograms, rank deduplication via bitsets, and LSA gate generation [nccl_ep/device/count_kernel.cuh:31-94]().

Sources: [nccl_ep/device/count_kernel.cuh:15-94]()

---

## 2. Shared-Memory Layout and Geometry (`scan_flat_smem_t` & `scan_geometry_t`)

Prefix scan kernels allocate dynamic shared memory using `scan_flat_smem_t`. This structure defines mutually exclusive memory layouts for FLAT rank-scan regions and Expert-Major (EM) permute regions, ensuring proper byte alignment and bounds verification without overlapping sub-regions [nccl_ep/device/scan_kernel.cuh:48-53]().

```
+-------------------------------------------------------------------------+
| scan_flat_smem_t::from_raw()                                            |
|   ├── warp_rank_sums      [num_warps * num_ranks]                       |
|   ├── block_prefix        [num_ranks]                                   |
|   ├── warp_prefix         [num_warps * num_ranks]                       |
|   ├── expert_counts       [experts_per_rank] (if ENABLE_PER_EXPERT_COUNTS)|
|   └── EM-permute region   (if ENABLE_EM_PERMUTE)                        |
|       ├── expert_warp_sums                                              |
|       ├── expert_block_prefix                                           |
|       └── overflow_flag                                                 |
+-------------------------------------------------------------------------+
```

The shared geometry for scan kernels is encapsulated by `scan_geometry_t`, which tracks token counts per thread, warp, and block, as well as LSA team team parameters and thread offsets [nccl_ep/device/scan_kernel.cuh:107-119]().

- `scan_flat_smem_t`: Manages shared memory offsets, integer requirements (`num_ints`), and byte sizing (`byte_size`) for scan primitives [nccl_ep/device/scan_kernel.cuh:53-103]().
- `scan_geometry_t`: Geometry descriptor passed by reference to scan helper routines [nccl_ep/device/scan_kernel.cuh:107-119]().

Sources: [nccl_ep/device/scan_kernel.cuh:53-119]()

---

## 3. Flat and EM Scan Kernels and JIT Integration

Rank masks and prefix scan kernels determine token routing boundaries across ranks and experts. `rank_mask_t` provides fixed-size bit vectors for tracking rank membership [nccl_ep/device/scan_kernel.cuh:26-46]().

JIT compilation wrappers generate specialized scan kernels at runtime based on block sizing, LSA team geometry, and expert counts.

```
[jit_runtime] ---> [scan_flat_jit_source()] ---> [kScanFlatJitEntryName] ---> [ht_ep::scan_impl_flat]
[jit_runtime] ---> [scan_em_jit_source()]   ---> [kScanEmJitEntryName]   ---> [ht_ep::scan_impl_em]
```

Key JIT and scan kernel management symbols:
- `rank_mask_t`: Template structure managing 64-bit word arrays with device inline methods (`test`, `set`, `any`, `clear`) [nccl_ep/device/scan_kernel.cuh:26-46]().
- `kScanFlatJitEntryName` / `kScanEmJitEntryName`: Entry point strings for flat and EM JIT kernels [nccl_ep/device/jit/preprocess_jit.cuh:25-26]().
- `scan_flat_jit_source()` / `scan_em_jit_source()`: Source generators building specialized CUDA C++ source text for JIT compilation [nccl_ep/device/jit/preprocess_jit.cuh:28-98]().
- `launch_scan_flat()`: Host launcher handling variant hashing, caching, and stream dispatch [nccl_ep/device/jit/preprocess_jit.cuh:100-154]().

Sources: [nccl_ep/device/scan_kernel.cuh:26-46](), [nccl_ep/device/jit/preprocess_jit.cuh:28-154]()

---

## 4. Compact Probability Path and Sparse-to-Dense Maps

When payloads are transmitted in compact format, the communication path avoids transferring sparse weight matrices by packing weights and global expert identifiers into fixed-width rows.

The compact row format stores floating-point weights followed by packed 16-bit expert IDs, aligned to 16-byte boundaries [nccl_ep/ht_compact_prob.h:13-22]().

```
+-----------------------------------------------------------------+
| compact_prob_output_param_t                                     |
|   ├── wire_prob           (opaque wire payload)                 |
|   ├── local_expert_routing_map (LERM bitmap / array)            |
|   └── recv_topk_weights / recv_topk_idx                         |
+-----------------------------------------------------------------+
                                 |
                                 v
[compact_prob_to_output()] ---> [compact_find_pos()] ---> [sparse-to-dense map]
```

Key symbols for the compact probability path:
- `compact_prob_output_param_t`: Parameter structure configuring wire probability inputs, LERM routing maps, and output weight/index buffers [nccl_ep/device/ht_compact_prob.cuh:18-36]().
- `compact_find_pos()`: Helper function performing bit-preserving searches over wire probability rows to locate target global expert indices [nccl_ep/device/ht_compact_prob.cuh:38-52]().
- `compact_prob_to_output()`: Template device kernel mapping compact wire probabilities back to dense expert routing positions for downstream consumption [nccl_ep/device/ht_compact_prob.cuh:55-164]().
- `launch_compact_prob_output()`: JIT launcher managing specialization for position widths (`u8` vs `u16`) and sorted top-k configurations [nccl_ep/device/jit/ht_compact_prob_jit.cuh:36-62]().

Sources: [nccl_ep/ht_compact_prob.h:13-56](), [nccl_ep/device/ht_compact_prob.cuh:18-164](), [nccl_ep/device/jit/ht_compact_prob_jit.cuh:36-62]()

---

