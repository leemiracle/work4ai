<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 12 Speculative Decoding · fetched 2026-11-22 -->

# Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/srt/managers/tp_worker.py](python/sglang/srt/managers/tp_worker.py)
- [python/sglang/srt/model_executor/model_runner.py](python/sglang/srt/model_executor/model_runner.py)
- [python/sglang/srt/model_executor/runner/decode_cuda_graph_runner.py](python/sglang/srt/model_executor/runner/decode_cuda_graph_runner.py)
- [python/sglang/srt/speculative/base_spec_worker.py](python/sglang/srt/speculative/base_spec_worker.py)
- [python/sglang/srt/speculative/eagle_draft_cuda_graph_runner.py](python/sglang/srt/speculative/eagle_draft_cuda_graph_runner.py)
- [python/sglang/srt/speculative/eagle_draft_extend_cuda_graph_runner.py](python/sglang/srt/speculative/eagle_draft_extend_cuda_graph_runner.py)
- [python/sglang/srt/speculative/eagle_info.py](python/sglang/srt/speculative/eagle_info.py)
- [python/sglang/srt/speculative/eagle_utils.py](python/sglang/srt/speculative/eagle_utils.py)
- [python/sglang/srt/speculative/eagle_worker_common.py](python/sglang/srt/speculative/eagle_worker_common.py)
- [python/sglang/srt/speculative/eagle_worker_v2.py](python/sglang/srt/speculative/eagle_worker_v2.py)
- [python/sglang/srt/speculative/frozen_kv_mtp_cuda_graph_runner.py](python/sglang/srt/speculative/frozen_kv_mtp_cuda_graph_runner.py)
- [python/sglang/srt/speculative/frozen_kv_mtp_worker_v2.py](python/sglang/srt/speculative/frozen_kv_mtp_worker_v2.py)
- [python/sglang/srt/speculative/multi_layer_eagle_draft_extend_cuda_graph_runner.py](python/sglang/srt/speculative/multi_layer_eagle_draft_extend_cuda_graph_runner.py)
- [python/sglang/srt/speculative/multi_layer_eagle_worker_v2.py](python/sglang/srt/speculative/multi_layer_eagle_worker_v2.py)
- [python/sglang/srt/speculative/ngram_info.py](python/sglang/srt/speculative/ngram_info.py)
- [python/sglang/srt/speculative/ngram_worker.py](python/sglang/srt/speculative/ngram_worker.py)
- [python/sglang/srt/speculative/spec_utils.py](python/sglang/srt/speculative/spec_utils.py)
- [python/sglang/srt/speculative/standalone_worker_v2.py](python/sglang/srt/speculative/standalone_worker_v2.py)
- [python/sglang/test/kits/attention_unittest/runner_modes/speculative_draft_extend_runner.py](python/sglang/test/kits/attention_unittest/runner_modes/speculative_draft_extend_runner.py)
- [python/sglang/test/kits/attention_unittest/runner_modes/speculative_draft_runner.py](python/sglang/test/kits/attention_unittest/runner_modes/speculative_draft_runner.py)
- [test/registered/unit/spec/test_eagle_draft_cuda_graph_runner.py](test/registered/unit/spec/test_eagle_draft_cuda_graph_runner.py)
- [test/registered/unit/spec/test_eagle_draft_sampling.py](test/registered/unit/spec/test_eagle_draft_sampling.py)
- [test/registered/unit/spec/test_eagle_worker_v2_topk1_fastpath.py](test/registered/unit/spec/test_eagle_worker_v2_topk1_fastpath.py)

</details>



## Purpose and Scope

This page gives a high-level map of speculative decoding in SGLang: how draft proposals relate to target-model verification, which implementation families are represented in the codebase, and where scheduling and execution fit. As a parent page, it provides a high-level overview of EAGLE, N-gram, DFlash, DSpark, and Frozen-KV MTP implementations, leaving deep technical details to the respective child pages.

Sources: [python/sglang/srt/speculative/eagle_worker_v2.py:176-198](), [python/sglang/srt/speculative/base_spec_worker.py:92-114]()

## Architecture and Key Components

At a high level, a speculative worker proposes candidate tokens; the target model evaluates proposals, and the runtime represents proposal and verification inputs using algorithm-specific data structures. For EAGLE, the visible code includes `EagleDraftWorker`, `EagleDraftInput`, and `EagleVerifyInput` [python/sglang/srt/speculative/eagle_worker_v2.py:176-198](), [python/sglang/srt/speculative/eagle_info.py:18-42](). The N-gram worker (`NGRAMWorker`) sources its candidates from a corpus rather than a separate draft model.

**Diagram: Speculative-decoding concepts mapped to code entities**

```mermaid
graph LR
    CandidateProposal["CandidateProposal"] --> EagleWorker["EagleDraftWorker"]
    EagleWorker --> DraftInput["EagleDraftInput"]
    DraftInput --> VerifyInput["EagleVerifyInput"]
    VerifyInput --> TargetVerify["TargetModelVerification"]
    NgramProposal["CorpusProposal"] --> NgramWorker["NGRAMWorker"]
    NgramWorker --> NgramInput["NgramVerifyInput"]
```

Sources: [python/sglang/srt/speculative/eagle_worker_v2.py:176-198](), [python/sglang/srt/speculative/eagle_info.py:18-42]()

The code separates algorithm-specific workers and inputs from execution infrastructure. For example, EAGLE draft graph runners (`EAGLEDraftCudaGraphRunner`, `EAGLEDraftExtendCudaGraphRunner`) subclass `DecodeCudaGraphRunner`, connecting speculative execution directly to the model executor runtime [python/sglang/srt/speculative/eagle_draft_cuda_graph_runner.py:102-116](), [python/sglang/srt/speculative/eagle_draft_extend_cuda_graph_runner.py:92-102](), [python/sglang/srt/model_executor/runner/decode_cuda_graph_runner.py:14-24]().

**Diagram: Worker and execution code entities**

```mermaid
graph TB
    SpecWorker["BaseSpecWorker"] --> EAGLE["EagleDraftWorker"]
    SpecWorker --> NGRAM["NGRAMWorker"]
    SpecWorker --> MultiLayerEAGLE["MultiLayerEagleDraftWorker"]
    EAGLE --> DraftRunner["EAGLEDraftCudaGraphRunner"]
    EAGLE --> ExtendRunner["EAGLEDraftExtendCudaGraphRunner"]
    DraftRunner --> DecodeRunner["DecodeCudaGraphRunner"]
    ExtendRunner --> DecodeRunner
    NGRAM --> Corpus["NgramCorpus"]
```

Sources: [python/sglang/srt/speculative/eagle_worker_v2.py:176-182](), [python/sglang/srt/speculative/multi_layer_eagle_worker_v2.py:114-130](), [python/sglang/srt/speculative/eagle_draft_cuda_graph_runner.py:102-116](), [python/sglang/srt/speculative/eagle_draft_extend_cuda_graph_runner.py:92-102](), [python/sglang/srt/model_executor/runner/decode_cuda_graph_runner.py:14-24]()

## Supported Algorithms

The following table identifies implementation families visible in the codebase:

| Family | High-level role | Code pointer |
|---|---|---|
| `EAGLE` | Draft-worker path with EAGLE-specific proposal and verification input structures. | [python/sglang/srt/speculative/eagle_worker_v2.py:176-198](), [python/sglang/srt/speculative/eagle_info.py:18-42]() |
| Multi-layer EAGLE | Multi-layer draft worker with its own draft runner list and MTP steps. | [python/sglang/srt/speculative/multi_layer_eagle_worker_v2.py:114-130](), [python/sglang/srt/speculative/multi_layer_eagle_worker_v2.py:164-184]() |
| `NGRAM` | Candidate proposals sourced from an N-gram corpus rather than a draft model. | [python/sglang/srt/speculative/base_spec_worker.py:92-114]() |
| DFlash | Speculative worker implementation with DFlash-specific utilities and inputs. | [python/sglang/srt/speculative/base_spec_worker.py:47-63]() |
| DSpark | Referenced in acceptance-sampling imports; works with block verification. | [python/sglang/srt/speculative/base_spec_worker.py:47-63]() |
| Frozen-KV MTP | Worker where the draft reads target KV read-only without owning a separate KV pool. | [python/sglang/srt/speculative/base_spec_worker.py:47-63]() |

Algorithm names and draft configuration are handled by parameter resolution utilities, normalizing algorithm settings and alias handling.

Sources: [python/sglang/srt/speculative/eagle_worker_v2.py:176-198](), [python/sglang/srt/speculative/multi_layer_eagle_worker_v2.py:114-184](), [python/sglang/srt/speculative/base_spec_worker.py:47-63]()

## EAGLE Algorithm and Architecture

EAGLE's worker is constructed with a target `TpModelWorker` and reads speculative settings such as top-k, step count, and draft-token count [python/sglang/srt/speculative/eagle_worker_v2.py:176-198](). Its verification input carries draft tokens, positions, tree-retrieval metadata, and related shape information [python/sglang/srt/speculative/eagle_info.py:18-42](). The multi-layer worker is a separate implementation that configures a draft worker for multi-layer token generation [python/sglang/srt/speculative/multi_layer_eagle_worker_v2.py:114-130]().

For details on EAGLE/EAGLE2/EAGLE3 architecture, draft-model construction, tree verification, and adaptive speculative decoding, see [EAGLE Algorithm and Architecture](#12.1).

Sources: [python/sglang/srt/speculative/eagle_worker_v2.py:176-198](), [python/sglang/srt/speculative/eagle_info.py:18-42](), [python/sglang/srt/speculative/multi_layer_eagle_worker_v2.py:114-130]()

## Draft and Verification Flow

The common conceptual path is proposal followed by target verification, but the proposal source and input representation vary by algorithm [python/sglang/srt/speculative/eagle_info.py:18-42](). EAGLE defines `EagleDraftInput` and `EagleVerifyInput` [python/sglang/srt/speculative/eagle_info.py:18-171](), while alternative workers reuse verify structures while managing state differently.

For details on draft token generation, tree construction, target verification, and alternative workers such as DFlash, DSpark, frozen-KV MTP, and standalone, see [Draft and Verification Flow](#12.2).

Sources: [python/sglang/srt/speculative/eagle_info.py:18-171]()

## Integration with Scheduling

Speculative worker interfaces use runtime batch types such as `ScheduleBatch` and return generation-batch results [python/sglang/srt/speculative/eagle_worker_v2.py:33-36](). The N-gram worker also reads scheduling configurations and maintains corpus state associated with decode batches [python/sglang/srt/speculative/base_spec_worker.py:92-114]().

For details on scheduler and batch integration, including the N-gram worker and spec registry, see [Integration with Scheduling](#12.3).

Sources: [python/sglang/srt/speculative/eagle_worker_v2.py:33-36](), [python/sglang/srt/speculative/base_spec_worker.py:92-114]()

## Memory Management

Speculative execution uses cache-location and batch metadata alongside proposal inputs. The EAGLE verification input can carry cache allocation details [python/sglang/srt/speculative/eagle_info.py:37-42](); workers obtain the target worker's request-to-token pool and KV-pool allocator after allocation occurs [python/sglang/srt/speculative/base_spec_worker.py:137-149]().

Sources: [python/sglang/srt/speculative/eagle_info.py:37-42](), [python/sglang/srt/speculative/base_spec_worker.py:137-149]()

## CUDA Graph Optimization

EAGLE has dedicated draft and draft-extend graph runners (`EAGLEDraftCudaGraphRunner`, `EAGLEDraftExtendCudaGraphRunner`), both built on the `DecodeCudaGraphRunner` infrastructure [python/sglang/srt/speculative/eagle_draft_cuda_graph_runner.py:102-116](), [python/sglang/srt/speculative/eagle_draft_extend_cuda_graph_runner.py:92-102](), [python/sglang/srt/model_executor/runner/decode_cuda_graph_runner.py:14-24](). These runners handle fixed-shape capture and fast-path replay for speculative steps.

Sources: [python/sglang/srt/speculative/eagle_draft_cuda_graph_runner.py:102-116](), [python/sglang/srt/speculative/eagle_draft_extend_cuda_graph_runner.py:92-102](), [python/sglang/srt/model_executor/runner/decode_cuda_graph_runner.py:14-24]()

---

For deeper coverage, follow the child pages:

- [EAGLE Algorithm and Architecture](#12.1)
- [Draft and Verification Flow](#12.2)
- [Integration with Scheduling](#12.3)

---

