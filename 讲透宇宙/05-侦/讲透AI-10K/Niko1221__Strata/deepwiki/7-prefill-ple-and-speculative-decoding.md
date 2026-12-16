<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 7 Prefill, PLE and Speculative Decoding · fetched 2026-11-19 -->

# Prefill, PLE and Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/GDN_CONTRACT.md](docs/GDN_CONTRACT.md)
- [include/strata/prefill/gdn_probe.hpp](include/strata/prefill/gdn_probe.hpp)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [src/prefill/gdn_harness.cu](src/prefill/gdn_harness.cu)
- [src/prefill/gdn_tc.cuh](src/prefill/gdn_tc.cuh)
- [src/prefill/kernels.cu](src/prefill/kernels.cu)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)
- [tests/gdn/gdn_fixture.hpp](tests/gdn/gdn_fixture.hpp)

</details>



This page provides a high-level overview of Strata's throughput-oriented optimization paths: batched prompt prefill processing, SSD-backed Predictive Lookup Engine (PLE) operations, and speculative decoding controllers. These subsystems collectively ensure high token generation rates and efficient utilization of the tiered GPU, CPU, and SSD hardware architecture [src/program/generate.cpp:1-12]().

For deep technical details, implementation specifics, and kernel-level code, refer to the child pages:
- [Prefill Pipeline](#7.1)
- [PLE and N-gram Subsystem](#7.2)
- [Speculative Decoding](#7.3)
- [DFlash2 Block Drafter](#7.4)

---

## Prefill Pipeline

The prefill pipeline is responsible for the initial processing of prompt tokens across all model layers in large chunks. This path emphasizes throughput by batching tokens and leveraging highly optimized GEMM operations, including cuBLAS/hipBLASLt calls and specialized WMMA tensor-core kernels for efficient matrix multiplications [src/prefill/gemm.cu:1-12](), [include/strata/prefill/prefill.hpp:1-11](). 

Weights are often stored in compressed quantized formats (e.g., BF16, Q2_0), and are dequantized on the fly into device buffers for the GEMM operations. Shared expert and MoE fused paths allow optimized routing and expert computation [include/strata/prefill/kernels.hpp:1-84](). Throughout prefill, recurrent states such as Gated Recurrent Network (GR) norm, Gated Dense Network (GDN), and key-value caches are updated in bulk [src/prefill/kernels.cu:108-141](). Expert loading is done asynchronously from RAM or SSD tiers using pinned memory buffers, facilitating constant GPU saturation and low-latency streaming of large models.

The core class handling these processes is `strata::prefill::Prefill`, which orchestrates batched GEMMs, kernel launches, and memory management [include/strata/prefill/prefill.hpp:56-114](). The interaction with GEMM engines is encapsulated to manage multiple backends and specialized kernels for different GPU architectures [include/strata/prefill/prefill.hpp:48-54]().

Title: Prefill Pipeline Execution Flow
```mermaid
graph TD
    subgraph Natural_Language_Space
        Prompt[("Input Prompt")]
        Tokenizer["Tokenizer"]
    end
    subgraph Code_Entity_Space
        PrefillClass["strata::prefill::Prefill"]
        GemmModule["strata::prefill GEMM kernels (gemm.cu)"]
        KernelsCU["strata::prefill kernels (kernels.cu:108-141)"]
        ExpertStream["Expert Cache & Streaming"]
    end

    Prompt --> Tokenizer
    Tokenizer --> PrefillClass
    PrefillClass --> GemmModule
    PrefillClass --> ExpertStream
    PrefillClass --> KernelsCU

    classDef default stroke:#000,fill:#fff;
```

Sources:  
[src/program/generate.cpp:1-12](), [src/prefill/prefill.cpp:1-31](), [include/strata/prefill/prefill.hpp:1-114](), [src/prefill/gemm.cu:1-12](), [src/prefill/kernels.cu:108-141]()

For full details on chunking loops, fused expert paths, and logits selection, see [Prefill Pipeline](#7.1).

---

## PLE and N-gram Subsystem

The Predictive Lookup Engine (PLE) subsystem accelerates decoding by exploiting repeated n-gram patterns in the token history [src/program/generate.cpp:60](). PLE maintains normalized history buffers representing token embeddings from prior context, enabling a deterministic, property-testable forward pass that computes candidate token distributions [src/prefill/prefill.cpp:30-31]().

This subsystem implements a series of operations constituting the PLE block: key and query projections, signed square-root gating, 1D convolutions with SiLU activations, and residual stack updates that refine token likelihoods.

PLE benefits from SSD-backed lookup tables that store large n-gram embeddings compressed (e.g., fp8, q5 formats) and efficient direct I/O via auxiliary CPU threads [src/program/generate.cpp:57](). These allow rapid asynchronous fetching and unpacking of lookup data during decode steps without blocking the GPU.

Title: PLE and N-gram Subsystem Data Flow
```mermaid
graph TD
    subgraph Natural_Language_Space
        TokenHistory[("Normalized Token History Embeddings")]
    end
    subgraph Code_Entity_Space
        PleCU["strata::kernels::ple (kernels/ple.hpp)"]
        NgramModule["strata::kernels::ngram (kernels/ngram.hpp)"]
        PleReader["strata::ngram::PleReader"]
        AuxCpus["strata::platform::aux_cpus"]
    end

    TokenHistory --> PleCU
    PleCU --> NgramModule
    PleCU --> PleReader
    PleReader --> AuxCpus

    classDef default stroke:#000,fill:#fff;
```

Sources:  
[src/program/generate.cpp:57](), [src/program/generate.cpp:60](), [src/prefill/prefill.cpp:30-31]()

For details on SSD packing, n-gram lookup tables, and post-op fusion, see [PLE and N-gram Subsystem](#7.2).

---

## Speculative Decoding

Strata’s speculative decoding subsystem improves throughput by predicting probable token sequences ahead of the verify step during generation [src/program/generate.cpp:79-82](). This is especially valuable for large models where single-token decode steps limit token-per-second throughput.

The subsystem includes a dynamic policy controller that selects among:  
- MTP (Multi-Token Prediction) drafts, which produce multiple token candidates sampled heuristically [src/program/generate.cpp:79]();  
- suffix (lookup) drafts, which exploit repeated suffix patterns from an n-gram suffix drafter [src/program/generate.cpp:111]();  
- window rules for optimal verify boundary selection [include/strata/spec/window_rule.hpp:1-70]();  
- no speculation (regular decode).

The `choose_window` utility function manages statistical acceptance rates and round-trip costs per speculation window size by tracking probability thresholds [include/strata/spec/window_rule.hpp:56-70](). It adapts window sizes dynamically to maximize throughput and ensure parity across execution passes [src/spec/window_rule_test.cpp:1-108]().

Title: Speculative Decoding and Policy Architecture
```mermaid
graph TD
    subgraph Natural_Language_Space
        DecoderState[("Current Generation State")]
    end
    subgraph Code_Entity_Space
        SpecController["strata::spec Controller & Policy"]
        WindowRule["strata::spec::choose_window (window_rule.hpp:56-70)"]
        SuffixDrafter["strata::spec::SuffixDrafter"]
        MtpDrafter["strata::core::MtpDrafter (mtp.hpp)"]
    end

    DecoderState --> SpecController
    SpecController --> WindowRule
    WindowRule --> SuffixDrafter
    WindowRule --> MtpDrafter

    classDef default stroke:#000,fill:#fff;
```

Sources:  
[src/program/generate.cpp:79-82](), [src/program/generate.cpp:111](), [include/strata/spec/window_rule.hpp:1-70](), [src/spec/window_rule_test.cpp:1-108]()

For details on controller algorithms, suffix and MTP drafting strategies, coupled sampling, acceptance rate statistics, and tokens-per-round tuning, see [Speculative Decoding](#7.3).

---

Each of these throughput-oriented subsystems integrates closely with the tiered execution architecture described in the earlier pages, especially in resource placement across GPU, CPU RAM, and SSD tiers, ensuring Strata’s ability to serve large MoE models efficiently on consumer hardware [src/program/generate.cpp:4-8]().

# Child Pages

- [Prefill Pipeline](#7.1) — Details on batched prompt processing, cuBLAS and WMMA kernels, expert routing, and fused expert paths.  
- [PLE and N-gram Subsystem](#7.2) — Covers SSD-backed n-gram embedding lookup, PLE block computations, fp8/q5 compressed packing, and auxiliary CPU roles.  
- [Speculative Decoding](#7.3) — Explains the spec controller, suffix and MTP drafters, draft vocabularies, policy tuning, and acceptance feedback.
- [DFlash2 Block Drafter](#7.4) — The DFlash2 drafter end to end: core/dflash2.cpp and include/strata/core/dflash2.hpp, the CUDA kernels (src/kernels/cuda/dflash2.cu), layer taps and ring buffer lineage, Q4_0 selector packing, GEMM/attention benches and q4 parity, plus the Metal and SYCL ports.

---

This overview bridges Strata's functional design and corresponding core source code entities, aiding developers in locating relevant implementations for throughput optimization topics [src/program/generate.cpp:1-16]().

---

