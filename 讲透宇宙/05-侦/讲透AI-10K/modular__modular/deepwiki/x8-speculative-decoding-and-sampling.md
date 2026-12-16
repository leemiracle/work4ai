<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · extra page Speculative Decoding and Sampling · fetched 2026-11-19 -->

# Speculative Decoding and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mojo/test/mojo-integration/comptime_tuples_e2e.mojo](Mojo/test/mojo-integration/comptime_tuples_e2e.mojo)
- [max/CONTRIBUTING.md](max/CONTRIBUTING.md)
- [max/docs/README.md](max/docs/README.md)
- [max/docs/accuracy-debugging.md](max/docs/accuracy-debugging.md)
- [max/docs/contributing/README.md](max/docs/contributing/README.md)
- [max/docs/contributing/contribution-areas.md](max/docs/contributing/contribution-areas.md)
- [max/docs/contributing/contribution-process.md](max/docs/contributing/contribution-process.md)
- [max/docs/contributing/issue-pr-etiquette.md](max/docs/contributing/issue-pr-etiquette.md)
- [max/docs/design-docs/README.md](max/docs/design-docs/README.md)
- [max/docs/design-docs/amd-printf-lessons-learned.md](max/docs/design-docs/amd-printf-lessons-learned.md)
- [max/docs/design-docs/elementwise-ops.md](max/docs/design-docs/elementwise-ops.md)
- [max/docs/design-docs/genai-paged-attention.md](max/docs/design-docs/genai-paged-attention.md)
- [max/docs/design-docs/matmul-on-blackwell-part-1.md](max/docs/design-docs/matmul-on-blackwell-part-1.md)
- [max/docs/design-docs/matmul-on-blackwell-part-2.md](max/docs/design-docs/matmul-on-blackwell-part-2.md)
- [max/docs/design-docs/matmul-on-blackwell-part-3.md](max/docs/design-docs/matmul-on-blackwell-part-3.md)
- [max/docs/design-docs/matmul-to-flash-attention.md](max/docs/design-docs/matmul-to-flash-attention.md)
- [max/docs/design-docs/uwgmma-flash-decoding.md](max/docs/design-docs/uwgmma-flash-decoding.md)
- [max/docs/development.md](max/docs/development.md)
- [max/docs/kernel-benchmarking.md](max/docs/kernel-benchmarking.md)
- [max/docs/kernel-profiling.md](max/docs/kernel-profiling.md)
- [max/docs/max-benchmarking.md](max/docs/max-benchmarking.md)
- [max/kernels/benchmarks/gpu/nn/bench_acceptance_residual.mojo](max/kernels/benchmarks/gpu/nn/bench_acceptance_residual.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_acceptance_residual.yaml](max/kernels/benchmarks/gpu/nn/bench_acceptance_residual.yaml)
- [max/kernels/benchmarks/gpu/nn/bench_topk.mojo](max/kernels/benchmarks/gpu/nn/bench_topk.mojo)
- [max/kernels/src/nn/attention/gpu/mha_cross.mojo](max/kernels/src/nn/attention/gpu/mha_cross.mojo)
- [max/kernels/src/nn/attention/gpu/sparse_indexer_common.mojo](max/kernels/src/nn/attention/gpu/sparse_indexer_common.mojo)
- [max/kernels/src/nn/sampling/__init__.mojo](max/kernels/src/nn/sampling/__init__.mojo)
- [max/kernels/src/nn/sampling/sampling.mojo](max/kernels/src/nn/sampling/sampling.mojo)
- [max/kernels/src/nn/sampling/topk_fi.mojo](max/kernels/src/nn/sampling/topk_fi.mojo)
- [max/kernels/src/nn/sampling/topk_fi_cluster.mojo](max/kernels/src/nn/sampling/topk_fi_cluster.mojo)
- [max/kernels/src/nn/topk.mojo](max/kernels/src/nn/topk.mojo)
- [max/kernels/src/nn/toppminp_gpu.mojo](max/kernels/src/nn/toppminp_gpu.mojo)
- [max/kernels/test/gpu/kv_cache/test_sliced_add.mojo](max/kernels/test/gpu/kv_cache/test_sliced_add.mojo)
- [max/kernels/test/gpu/linalg/matmul_blackwell_iterative/1_naive_sm100.mojo](max/kernels/test/gpu/linalg/matmul_blackwell_iterative/1_naive_sm100.mojo)
- [max/kernels/test/gpu/nn/test_fused_token_sampling_greedy.mojo](max/kernels/test/gpu/nn/test_fused_token_sampling_greedy.mojo)
- [max/kernels/test/gpu/nn/test_gumbel_argmax_from_probs.mojo](max/kernels/test/gpu/nn/test_gumbel_argmax_from_probs.mojo)
- [max/kernels/test/gpu/nn/test_sparse_indexer_common.mojo](max/kernels/test/gpu/nn/test_sparse_indexer_common.mojo)
- [max/kernels/test/gpu/nn/test_topk_gpu.mojo](max/kernels/test/gpu/nn/test_topk_gpu.mojo)
- [max/kernels/test/gpu/nn/test_topk_topp_masked_probs.mojo](max/kernels/test/gpu/nn/test_topk_topp_masked_probs.mojo)
- [max/kernels/test/gpu/nn/test_topk_topp_sampling_with_dist.mojo](max/kernels/test/gpu/nn/test_topk_topp_sampling_with_dist.mojo)
- [max/kernels/test/gpu/nn/test_toppminp_gpu.mojo](max/kernels/test/gpu/nn/test_toppminp_gpu.mojo)
- [max/mojo/max/gpu/primitives/block.mojo](max/mojo/max/gpu/primitives/block.mojo)
- [max/mojo/max/gpu/primitives/cluster.mojo](max/mojo/max/gpu/primitives/cluster.mojo)
- [max/python/max/nn/_graph_ops/sampling.py](max/python/max/nn/_graph_ops/sampling.py)
- [max/python/max/nn/legacy/sampling/rejection_sampler.py](max/python/max/nn/legacy/sampling/rejection_sampler.py)
- [max/python/max/pipelines/sampling/__init__.py](max/python/max/pipelines/sampling/__init__.py)
- [max/python/max/pipelines/sampling/sampling.py](max/python/max/pipelines/sampling/sampling.py)
- [max/python/max/pipelines/sampling/sampling_config.py](max/python/max/pipelines/sampling/sampling_config.py)
- [max/python/max/pipelines/sampling/sampling_logits_processor.py](max/python/max/pipelines/sampling/sampling_logits_processor.py)
- [max/python/max/pipelines/weights/hf_utils.py](max/python/max/pipelines/weights/hf_utils.py)
- [max/tests/integration/architectures/mistral3/BUILD.bazel](max/tests/integration/architectures/mistral3/BUILD.bazel)
- [max/tests/integration/pipelines/text_generation_pipeline/BUILD.bazel](max/tests/integration/pipelines/text_generation_pipeline/BUILD.bazel)
- [max/tests/integration/pipelines/text_generation_pipeline/test_overlap_scatter_future_token_processor_gpu.py](max/tests/integration/pipelines/text_generation_pipeline/test_overlap_scatter_future_token_processor_gpu.py)
- [max/tests/integration/tools/README.md](max/tests/integration/tools/README.md)
- [max/tests/integration/tools/download_models_for_testing.py](max/tests/integration/tools/download_models_for_testing.py)
- [max/tests/integration/unorganized/sampling/test_stochastic_acceptance_distribution.py](max/tests/integration/unorganized/sampling/test_stochastic_acceptance_distribution.py)
- [max/tests/integration/unorganized/sampling/test_token_sampler.py](max/tests/integration/unorganized/sampling/test_token_sampler.py)
- [max/tests/integration/unorganized/test_huggingface_utilities.py](max/tests/integration/unorganized/test_huggingface_utilities.py)
- [max/tests/tests/graph/BUILD.bazel](max/tests/tests/graph/BUILD.bazel)
- [max/tests/tests/graph/test_uninit_check_e2e.py](max/tests/tests/graph/test_uninit_check_e2e.py)
- [max/tests/tests/graph/uninit_check/env_var_plumbing.py](max/tests/tests/graph/uninit_check/env_var_plumbing.py)
- [max/tests/tests/graph/uninit_check/read_uninit_op/__init__.mojo](max/tests/tests/graph/uninit_check/read_uninit_op/__init__.mojo)
- [max/tests/tests/graph/uninit_check/well_behaved_model.py](max/tests/tests/graph/uninit_check/well_behaved_model.py)
- [max/tests/tests/nn/BUILD.bazel](max/tests/tests/nn/BUILD.bazel)
- [max/tests/tests/nn/test_sampling_gpu.py](max/tests/tests/nn/test_sampling_gpu.py)

</details>



This page details the implementation of speculative decoding and token sampling within the MAX AI platform. It covers unified draft models (such as EAGLE, MTP, DFlash, and DSpark), sequential and block execution drivers, rejection sampling mechanics, sampling logits processors, pseudorandom number generator (RNG) seed management, and GPU-optimized top-k/top-p/min-p sampling kernels including their interaction with structured output bitmasks.

## Unified Draft Models: EAGLE, MTP, and Block Drafts

The MAX platform supports speculative decoding via unified graph architectures that co-locate draft proposal models and target verification models. These models avoid host-device roundtrips during verification by executing the proposer and target within a single compiled graph workflow.

### Architectural Variants

- `SequentialDriver` orchestrates token generation for sequential methods like EAGLE and Multi-Token Prediction (MTP). It manages phases such as merge, verify, mask, accept, shift, propose, and pack [max/python/max/pipelines/speculative/driver.py:13-19]().
- `BlockDriver` manages block speculative decoding methods like DFlash and DSpark. Unlike sequential models that loop step-by-step, block draft methods spend their token budget in a single parallel forward pass over the anchor token followed by mask tokens [max/python/max/pipelines/speculative/block_driver.py:13-19]().
- `SpeculativeConfig` controls selection via parameters like `speculative_method` (e.g., `"eagle"`, `"mtp"`, `"dflash"`, `"dspark"`) and `num_speculative_tokens` [max/python/max/pipelines/speculative/config.py:119-146]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Speculative Generation Request"] --> B["Unified Spec-Decode Pipeline"];
    end

    subgraph Code Entity Space
        B --> C["SpeculativeConfig max/python/max/pipelines/speculative/config.py:84-115"];
        C --> D["SequentialDriver max/python/max/pipelines/speculative/driver.py:104-104"];
        C --> E["BlockDriver max/python/max/pipelines/speculative/block_driver.py:91-91"];
        D --> F["SequentialProposer max/python/max/pipelines/speculative/driver.py:105-105"];
        E --> G["BlockProposer max/python/max/pipelines/speculative/block_driver.py:92-92"];
        D --> H["Verification Target max/python/max/pipelines/speculative/spec_target.py"];
    end
```
**Diagram: Mapping Speculative Systems to Code Entities**
Sources: [max/python/max/pipelines/speculative/config.py:84-115](), [max/python/max/pipelines/speculative/driver.py:104-106](), [max/python/max/pipelines/speculative/block_driver.py:91-93]()

Sources: [max/python/max/pipelines/speculative/config.py:84-146](), [max/python/max/pipelines/speculative/driver.py:13-32](), [max/python/max/pipelines/speculative/block_driver.py:13-27]()

## Rejection Sampling and Acceptance Mechanics

Rejection sampling determines whether drafted token sequences are accepted by the target model. The pipeline implements several acceptance samplers depending on the decoding policy.

### Acceptance Samplers

- `greedy_acceptance_sampler` evaluates whether a draft token matches the target model's greedy argmax prediction [max/tests/tests/nn/test_sampling_gpu.py:156-157]().
- `stochastic_acceptance_sampler` performs probabilistic acceptance using likelihood ratios derived from target and draft probability distributions.
- `synthetic_acceptance_sampler` estimates acceptance rates without full target forward evaluations [max/python/max/pipelines/sampling/sampling.py:44-51]().

### Seed Management

RNG streams for rejection sampling and multinomial recovery draws require distinct domain tagging to prevent correlation and token repetition across batch elements and steps [max/python/max/nn/sampling/rejection_sampler.py:39-75]().

- `_seed_offset` computes sequence seeds using a golden gamma multiplier (`_SEED_GOLDEN_GAMMA = 0x9E3779B97F4A7C15`) [max/python/max/nn/sampling/rejection_sampler.py:42-42]().
- `_draft_step_seed` assigns per-step draft proposal seeds.
- Domain tags such as `_SEED_DOMAIN_RECOVERY`, `_SEED_DOMAIN_VERDICT`, `_SEED_DOMAIN_BONUS`, and `_SEED_DOMAIN_COIN` isolate independent RNG streams within graph execution [max/python/max/nn/sampling/rejection_sampler.py:46-68]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["RNG Seed & Step Index"] --> B["Domain-Isolated Stream Generation"];
    end

    subgraph Code Entity Space
        B --> C["_seed_offset max/python/max/nn/sampling/rejection_sampler.py:77-96"];
        C --> D["_draft_step_seed max/python/max/nn/sampling/rejection_sampler.py:99-104"];
        C --> E["_recovery_row_offset max/python/max/nn/sampling/rejection_sampler.py:106-114"];
        C --> F["_set_domain_seed max/python/max/nn/sampling/rejection_sampler.py:116-124"];
        F --> G["_SEED_DOMAIN_VERDICT max/python/max/nn/sampling/rejection_sampler.py:54-54"];
        F --> H["_SEED_DOMAIN_COIN max/python/max/nn/sampling/rejection_sampler.py:67-67"];
    end
```
**Diagram: RNG Seed Management Code Mapping**
Sources: [max/python/max/nn/sampling/rejection_sampler.py:39-124]()

Sources: [max/python/max/pipelines/sampling/sampling.py:44-51](), [max/python/max/nn/sampling/rejection_sampler.py:39-124](), [max/tests/tests/nn/test_sampling_gpu.py:156-190]()

## Sampling Logits Processors and Structured Output Interaction

Logits processors apply penalties, truncation, and constraints to model output logits prior to sampling execution.

### Processor Pipeline & Configuration

- `SamplingConfig` defines vocabulary types, structured output flags, and penalties [max/python/max/pipelines/sampling/sampling_config.py:144-166]().
- `TopKSampler` applies frequency penalties, repetition penalties, min-tokens masks, and structured output bitmasks before invoking top-k, top-p, or min-p samplers [max/python/max/pipelines/sampling/sampling.py:174-189]().
- `MinPSampler` filters logits based on a relative minimum probability threshold [max/tests/tests/nn/test_sampling_gpu.py:113-154]().
- Packed int32 bitmasks (1 bit per token, 32 tokens per word) are applied directly via `apply_packed_bitmask` in a single fused GPU pass to enforce constrained output grammars without CPU overhead [max/python/max/pipelines/sampling/sampling.py:126-138]().

Sources: [max/python/max/pipelines/sampling/sampling.py:126-189](), [max/python/max/pipelines/sampling/sampling_config.py:144-166](), [max/tests/tests/nn/test_sampling_gpu.py:84-154]()

## Top-K, Top-P, and Min-P Sampling Kernels

GPU-accelerated sampling relies on specialized Mojo kernels for reduction and search.

### Kernel Implementations

- `topk_fi.mojo` implements a float-integer packed top-K kernel that tracks values and indices within single registers [max/kernels/src/nn/sampling/topk_fi.mojo:13-13](). It includes `_block_minmax` [max/kernels/src/nn/sampling/topk_fi.mojo:110-147]() and `_block_reduce_pivot_bounds` [max/kernels/src/nn/sampling/topk_fi.mojo:150-188]() for fused block-level reductions.
- `topk_fi_cluster.mojo` provides cluster-launched variants that spread row reductions across thread-block clusters via distributed shared memory (`cluster_allreduce`, `cluster_allgather`) [max/kernels/src/nn/sampling/topk_fi_cluster.mojo:13-33]().
- `topk_wrapper` in `topoppminp_gpu.mojo` handles top-p and min-p thresholding calculations alongside stage-1 top-k reductions [max/kernels/src/nn/toppminp_gpu.mojo:45-89]().

Sources: [max/kernels/src/nn/sampling/topk_fi.mojo:13-188](), [max/kernels/src/nn/sampling/topk_fi_cluster.mojo:13-43](), [max/kernels/src/nn/toppminp_gpu.mojo:45-89](), [max/kernels/src/nn/topk.mojo:1-167]()

---

