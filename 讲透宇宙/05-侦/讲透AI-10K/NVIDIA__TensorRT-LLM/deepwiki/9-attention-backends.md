<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 9 Attention Backends · fetched 2026-11-19 -->

# Attention Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/developer-guide/sparse-attention-development-guide.md](docs/source/developer-guide/sparse-attention-development-guide.md)
- [docs/source/features/visualgen-quantized-attention.md](docs/source/features/visualgen-quantized-attention.md)
- [tensorrt_llm/_torch/attention/attention.py](tensorrt_llm/_torch/attention/attention.py)
- [tensorrt_llm/_torch/attention/backends/fmha/fallback.py](tensorrt_llm/_torch/attention/backends/fmha/fallback.py)
- [tensorrt_llm/_torch/attention/backends/fmha/interface.py](tensorrt_llm/_torch/attention/backends/fmha/interface.py)
- [tensorrt_llm/_torch/attention/backends/fmha/prims_ts.py](tensorrt_llm/_torch/attention/backends/fmha/prims_ts.py)
- [tensorrt_llm/_torch/attention/backends/fmha/prims_ts_block_sparse.py](tensorrt_llm/_torch/attention/backends/fmha/prims_ts_block_sparse.py)
- [tensorrt_llm/_torch/attention/backends/interface.py](tensorrt_llm/_torch/attention/backends/interface.py)
- [tensorrt_llm/_torch/attention/backends/trtllm.py](tensorrt_llm/_torch/attention/backends/trtllm.py)
- [tensorrt_llm/_torch/attention/kernels/blackwell/mixed_precision_kv.py](tensorrt_llm/_torch/attention/kernels/blackwell/mixed_precision_kv.py)
- [tensorrt_llm/_torch/attention/mla.py](tensorrt_llm/_torch/attention/mla.py)
- [tensorrt_llm/_torch/pyexecutor/kv_cache/mixed_precision_staging.py](tensorrt_llm/_torch/pyexecutor/kv_cache/mixed_precision_staging.py)
- [tensorrt_llm/_torch/visual_gen/attention/backends/trtllm.py](tensorrt_llm/_torch/visual_gen/attention/backends/trtllm.py)
- [tests/unittest/_torch/attention/fmha_test_utils.py](tests/unittest/_torch/attention/fmha_test_utils.py)
- [tests/unittest/_torch/attention/sparse/test_prims_ts_block_sparse.py](tests/unittest/_torch/attention/sparse/test_prims_ts_block_sparse.py)
- [tests/unittest/_torch/attention/test_attention_op_sync.py](tests/unittest/_torch/attention/test_attention_op_sync.py)
- [tests/unittest/_torch/attention/test_fmha_interface.py](tests/unittest/_torch/attention/test_fmha_interface.py)
- [tests/unittest/_torch/attention/test_fmha_manager.py](tests/unittest/_torch/attention/test_fmha_manager.py)
- [tests/unittest/_torch/attention/test_prims_ts_attention_backend.py](tests/unittest/_torch/attention/test_prims_ts_attention_backend.py)
- [tests/unittest/_torch/attention/test_prims_ts_fmha.py](tests/unittest/_torch/attention/test_prims_ts_fmha.py)
- [tests/unittest/_torch/attention/test_trtllm_paged_context_fmha_gate.py](tests/unittest/_torch/attention/test_trtllm_paged_context_fmha_gate.py)

</details>



## Purpose and Scope

This page introduces the pluggable attention backend system in TensorRT-LLM and shows how attention modules, runtime metadata, and FMHA implementations fit together. It is a parent page: implementation details are covered by the linked child pages. The shared attention interface defines runtime metadata and forward arguments, while backend implementations handle execution and may impose different support conditions. [tensorrt_llm/_torch/attention/backends/interface.py:51-92]()

- [Attention Backend Interface](#9.1) — `AttentionBackend`, `AttentionMetadata`, FMHA phases, and backend selection.
- [TRTLLM Attention Backend](#9.2) — `TrtllmAttention`, the C++ attention operation, kernel dispatch, and TRT-LLM FMHA implementations.
- [FlashInfer Attention Backend](#9.3) — FlashInfer integration and its dense and sparse attention paths.
- [Attention Features and Optimizations](#9.4) — Attention features and their interactions with backends and runtime state.

Sources: [tensorrt_llm/_torch/attention/backends/interface.py:51-92](), [tensorrt_llm/_torch/attention/backends/trtllm.py:51-59]()

---

## Attention Backend Architecture

Attention modules pass inputs, metadata, and forward arguments to backend execution paths. Runtime metadata includes batch and sequence information, KV-cache state, layout, and CUDA-graph state; implementations can extend that metadata with backend-specific state. Backend support can also depend on the requested attention phase and features. [tensorrt_llm/_torch/attention/backends/interface.py:51-68](), [tensorrt_llm/_torch/attention/backends/interface.py:70-97](), [tensorrt_llm/_torch/attention/backends/fmha/interface.py:33-38]()

### Natural Language to Code Entity Mapping: Attention Architecture

```mermaid
graph LR
    A["Attention module: Attention"] --> B["attention._attn_impl"]
    C["MLA module: MLA"] --> D["mla_custom_op_inplace"]
    B --> E["AttentionMetadata"]
    D --> E
    E --> F["TrtllmAttentionMetadata"]
    F --> G["TrtllmAttention.forward"]
    G --> H["FmhaManager.select"]
    H --> I["Fmha.forward"]
```

Sources: [tensorrt_llm/_torch/attention/attention.py:77-119](), [tensorrt_llm/_torch/attention/mla.py:134-164](), [tensorrt_llm/_torch/attention/backends/interface.py:70-97](), [tensorrt_llm/_torch/attention/backends/fmha/interface.py:33-57](), [tests/unittest/_torch/attention/test_fmha_interface.py:105-123]()

---

## Attention Backend Interface and Metadata

`AttentionMetadata` provides shared runtime information such as request and token limits, KV-cache manager and layout, sequence lengths, and graph state. `TrtllmAttentionMetadata` extends this contract with TRT-LLM-specific workspace and FMHA plan-cache state. The FMHA contract separates context and generation phases and gives implementations availability and request-support checks. For interface and selection details, see [Attention Backend Interface](#9.1). [tensorrt_llm/_torch/attention/backends/interface.py:70-97](), [tensorrt_llm/_torch/attention/backends/trtllm.py:127-142](), [tensorrt_llm/_torch/attention/backends/fmha/interface.py:33-57](), [tensorrt_llm/_torch/attention/backends/fmha/interface.py:59-110]()

Sources: [tensorrt_llm/_torch/attention/backends/interface.py:70-97](), [tensorrt_llm/_torch/attention/backends/trtllm.py:127-142](), [tensorrt_llm/_torch/attention/backends/fmha/interface.py:33-57](), [tensorrt_llm/_torch/attention/backends/fmha/interface.py:59-110]()

---

## TRTLLM Attention Backend

The TRT-LLM attention path uses `TrtllmAttention` and its backend metadata. Within its FMHA stack, `FallbackFmha` uses the fused TRT-LLM `thop` attention operation, while `PrimsTSFmha` adapts paged context and decode kernels for supported configurations. These are distinct FMHA implementations within the TRT-LLM path. [tensorrt_llm/_torch/attention/backends/fmha/fallback.py:63-68](), [tensorrt_llm/_torch/attention/backends/fmha/prims_ts.py:155-164]()

For details on the wrapper, C++ operation, dispatch, XQA, and FMHA runners, see [TRTLLM Attention Backend](#9.2). [tensorrt_llm/_torch/attention/backends/trtllm.py:51-59]()

Sources: [tensorrt_llm/_torch/attention/backends/trtllm.py:51-59](), [tensorrt_llm/_torch/attention/backends/fmha/fallback.py:63-68](), [tensorrt_llm/_torch/attention/backends/fmha/prims_ts.py:155-164]()

---

## FlashInfer Attention Backend

FlashInfer is a separate attention backend topic. The shared attention code recognizes `FlashInferAttentionMetadata` alongside TRT-LLM metadata; the FlashInfer integration, wrappers, and sparse-attention paths are covered in [FlashInfer Attention Backend](#9.3). [tensorrt_llm/_torch/attention/attention.py:36-54]()

Sources: [tensorrt_llm/_torch/attention/attention.py:36-54]()

---

## Attention Features and Optimizations

Attention features cross module, backend, and runtime boundaries. The `Attention` and `MLA` paths use attention metadata and backend execution, while backend implementations can reject requests that fall outside their supported feature envelope. For example, `PrimsTSFmha` checks cache layout, decoding policy, and optional attention features before selecting its paged-kernel path. [tensorrt_llm/_torch/attention/attention.py:77-119](), [tensorrt_llm/_torch/attention/mla.py:134-164](), [tensorrt_llm/_torch/attention/backends/fmha/prims_ts.py:65-152]()

For RoPE, MLA, sliding window, speculative decoding, CUDA graphs, KV-cache compression, and KV-cache events, see [Attention Features and Optimizations](#9.4). [tensorrt_llm/_torch/attention/backends/interface.py:94-110]()

Sources: [tensorrt_llm/_torch/attention/attention.py:77-119](), [tensorrt_llm/_torch/attention/mla.py:134-164](), [tensorrt_llm/_torch/attention/backends/fmha/prims_ts.py:65-152](), [tensorrt_llm/_torch/attention/backends/interface.py:94-110]()

---

## Summary Diagram: Backend Implementations and Code Entities

```mermaid
graph LR
    A["TRTLLM backend"] --> B["TrtllmAttention"]
    B --> C["TrtllmAttentionMetadata"]
    B --> D["FmhaManager.select"]
    D --> E["FallbackFmha"]
    D --> F["PrimsTSFmha"]
    G["FlashInfer metadata"] --> H["FlashInferAttentionMetadata"]
    I["Shared contract"] --> J["AttentionMetadata"]
    J --> C
    J --> H
```

Sources: [tensorrt_llm/_torch/attention/backends/trtllm.py:51-59](), [tensorrt_llm/_torch/attention/backends/trtllm.py:127-142](), [tensorrt_llm/_torch/attention/backends/fmha/fallback.py:63-68](), [tensorrt_llm/_torch/attention/backends/fmha/prims_ts.py:155-164](), [tensorrt_llm/_torch/attention/backends/interface.py:70-97](), [tests/unittest/_torch/attention/test_fmha_interface.py:105-123]()

---

