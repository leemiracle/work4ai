<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 15 Model Compatibility Patches · fetched 2026-11-19 -->

# Model Compatibility Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oQ_Quantization.md](docs/oQ_Quantization.md)
- [omlx/admin/oq_manager.py](omlx/admin/oq_manager.py)
- [omlx/custom_kernels/__init__.py](omlx/custom_kernels/__init__.py)
- [omlx/model_discovery.py](omlx/model_discovery.py)
- [omlx/oq.py](omlx/oq.py)
- [omlx/patches/deepseek_v4/__init__.py](omlx/patches/deepseek_v4/__init__.py)
- [omlx/patches/glm_moe_dsa/__init__.py](omlx/patches/glm_moe_dsa/__init__.py)
- [omlx/patches/mlx_lm_sharded_load.py](omlx/patches/mlx_lm_sharded_load.py)
- [omlx/utils/model_loading.py](omlx/utils/model_loading.py)
- [tests/test_mlx_lm_sharded_load.py](tests/test_mlx_lm_sharded_load.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)
- [tests/test_oq.py](tests/test_oq.py)
- [tests/test_oq_manager.py](tests/test_oq_manager.py)
- [tests/test_status_endpoint.py](tests/test_status_endpoint.py)

</details>



The `omlx/patches` tree provides vendored and patched model implementations for cutting-edge architectures (such as DeepSeek V4, Qwen variants, and GLM-5/MiniMax) that extend `mlx-lm` and `mlx-vlm` without requiring modifications to upstream packages [omlx/patches/deepseek_v4/__init__.py:2-5](), [omlx/patches/glm_moe_dsa/__init__.py:2-10](). This architecture isolates model-specific experimental features, caching structures, and fused Metal operators, ensuring seamless integration with oMLX's inference engine and tiered KV cache system.

Sources: [omlx/patches/deepseek_v4/__init__.py:2-5](), [omlx/patches/glm_moe_dsa/__init__.py:2-10]()

---

## Architecture and Patch Dispatch

The model compatibility layer intercepts model loading requests in `omlx/utils/model_loading.py` and model discovery routines in `omlx/model_discovery.py`, routing checkpoints to specialized execution paths based on their `model_type` and architecture configuration [omlx/model_discovery.py:31-108](), [omlx/utils/model_loading.py:113-126]().

```mermaid
graph TD
    A["ModelCheckPoint"] --> B["model_discovery.py"]
    B --> C{"Detect Model Type"}
    C -->| "deepseek_v4" | D["omlx.patches.deepseek_v4"]
    C -->| "glm_moe_dsa" | E["omlx.patches.glm_moe_dsa"]
    C -->| "qwen4_exp" | F["omlx.patches.qwen35_yarn"]
    C -->| "minimax_m3" | G["omlx.patches.mlx_vlm_minimax_m3_compat"]
    D --> H["BatchedEngine / CacheExtras"]
    E --> I["Custom Kernels / DSA Indexer"]
    F --> J["Yarn Recurrence / HC Prefill"]
    G --> K["MXFP8 Scales & Shards"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for model compatibility patch dispatch.*

Sources: [omlx/model_discovery.py:31-108](), [omlx/utils/model_loading.py:113-126]()

---

## DeepSeek V4 / V4.1 Patches

The DeepSeek V4 integration patches `mlx-lm` to support sparse and WSDPA attention, specialized chat templates, tool parsing, Mixture-of-Experts (MoE) offloading, and custom pooling caches (`PoolingCache` and `BatchPoolingCache`) [omlx/patches/deepseek_v4/__init__.py:2-25](). It injects cache handlers into the oMLX `CacheTypeRegistry` and manages F8_E8M0 dtype fallbacks.

For details and implementation specifics, see [DeepSeek V4 / V4.1 Patches](#15.1).

Sources: [omlx/patches/deepseek_v4/__init__.py:2-25]()

---

## Qwen Family Patches

The Qwen compatibility layer covers Qwen3.5, Qwen3.6, Qwen3.8, and Qwen4-exp architectures [omlx/oq.py:83-91](). It handles Generalized Delta Networks (GDN) prework, chunked recurrence, MoE router/routed decode paths, Sparse Attention (QSA), Hybrid Connection (HC) fused prefill, and verification kernels.

For details and implementation specifics, see [Qwen Family Patches](#15.2).

Sources: [omlx/oq.py:83-91]()

---

## GLM, MiniMax, and Other Model Patches

This layer manages compatibility wrappers for cutting-edge multimodal and hybrid models, including GLM-5-Next / GLM MoE DSA (`omlx/patches/glm_moe_dsa/__init__.py`), MiniMax M3 (`omlx/oq.py:38-39`), MiMo V2, Bailing Hybrid, Laguna, Raon1-mini (`omlx/utils/model_loading.py:18`), Inkling, and Muse Spark (`omlx/oq.py:49-50`). It handles custom sharded weight loading and specialized scaling invariants.

```mermaid
graph TD
    sub:GLM["GLM-5 DSA Module"] -->|Uses| k1["glm_fast.dsa_indexer_scores"]
    sub:GLM -->|Uses| k2["glm_fast.sparse_mla_attention"]
    sub:MiniMax["MiniMax M3 VL"] -->|Uses| k3["minimax_dspark"]
    sub:Muse["Muse Spark"] -->|Uses| k4["muse_spark_serving"]
```
*Figure 2: Model Family Patch Mapping to Native Custom Kernel Modules.*

For details and implementation specifics, see [GLM, MiniMax, and Other Model Patches](#15.3).

Sources: [omlx/patches/glm_moe_dsa/__init__.py:18-38](), [omlx/oq.py:38-50](), [omlx/utils/model_loading.py:18]()

---

## Custom Metal Kernels

To achieve high throughput on Apple Silicon, oMLX implements a native extension tree (`omlx/custom_kernels`) providing optimized routines for attention, quantization matrix multiplication (`quant_matmul`), low-bit packing, sparse indexing (`sparse_index`), and MoE staging (`moe_staging`). These kernels are loaded via a robust loader with strict ABI and symbol verification [omlx/patches/deepseek_v4/__init__.py:132-160](), [omlx/patches/glm_moe_dsa/__init__.py:28-40]().

For details and implementation specifics, see [Custom Metal Kernels](#15.4).

Sources: [omlx/patches/deepseek_v4/__init__.py:132-160](), [omlx/patches/glm_moe_dsa/__init__.py:28-40]()

---

