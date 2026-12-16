<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page Request Scheduling · fetched 2026-11-22 -->

# Request Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/executionPhase.h](cpp/common/executionPhase.h)

</details>



The request scheduling subsystem (`cpp/scheduler`) governs how incoming inference requests are queued, batched, and transitioned through runtime execution loops in TensorRT-Edge-LLM. It balances latency and throughput by managing continuous batching, execution phase transitions, and resource allocation across diverse decoding strategies and model topologies.

---

## 1. Request Queueing and Lifecycle

The scheduler maintains incoming client requests in internal pending queues before dispatching them to the hardware execution engine (`EngineExecutor`). Requests progress through distinct lifecycle stages, mapping directly to engine execution phases that dictate tensor shapes, memory allocations (such as paged KV cache blocks), and kernel execution paths.

Sources: [cpp/common/executionPhase.h:28-38]()

---

## 2. Execution Phases and Scheduling Policies

To support hybrid execution paths—including standard autoregressive decoding, multi-token prediction (MTP), speculative decoding, chunked prefill, and diffusion models—the scheduler categorizes batch work units using the `ExecutionPhase` enumeration.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Request Arrival"] --> B["Context Prefill Phase"]
        B --> C["Autoregressive Decode Phase"]
        C --> D["Speculative Verification Phase"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["RequestQueue"] --> F["rt::ExecutionPhase::kContextPrefill"]
        F --> G["rt::ExecutionPhase::kAutoregressiveDecode"]
        G --> H["rt::ExecutionPhase::kSpecTargetVerify"]
    end

    A ==> E
    B ==> F
    C ==> G
    D ==> H

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Bridging Natural Language Execution States to `rt::ExecutionPhase` Code Entities.*

Sources: [cpp/common/executionPhase.h:28-38]()

### Supported Execution Phases

The runtime scheduler recognizes the following execution modes defined in `cpp/common/executionPhase.h`:
* `kContextPrefill` (`1`): Initial prompt processing for incoming requests.
* `kContextChunk` (`2`): Chunked prefill for long-context requests.
* `kAutoregressiveDecode` (`3`): Standard token-by-token generation phase.
* `kSpecDraftProposal` (`4`): Generating draft tokens during speculative decoding.
* `kSpecTargetVerify` (`5`): Verifying draft tokens against the target model.
* `kDiffusionDenoise` (`6`): Iterative denoising steps for diffusion-based backbones.
* `kDiffusionCommit` (`7`): Finalizing and committing diffusion-generated tokens.
* `kMixedPrefillDecode` (`8`): Reserved contract value (rejected by current backends).

Sources: [cpp/common/executionPhase.h:28-54]()

---

## 3. Batch Formation and Execution Loop Integration

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        I["SchedulerQueue"] --> J["BatchBuilder::formBatch"]
        J --> K{"Check Phase Type"}
        K -->|kContextPrefill| L["ExecutePrefillKernel"]
        K -->|kAutoregressiveDecode| M["ExecuteDecodeKernel"]
        K -->|kSpecTargetVerify| N["ExecuteVerificationKernel"]
        L --> O["EngineExecutor::execute"]
        M --> O
        N --> O
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Batch Formation and Phase Dispatch Flow via `ExecutionPhase`.*

The batching logic inspects active requests in the queue, groups them based on their current `ExecutionPhase`, and ensures that memory constraints (such as available KV cache blocks managed by `ContextCacheManager`) are satisfied before submitting the batch to the hardware runtime.

Sources: [cpp/common/executionPhase.h:28-54]()

---

