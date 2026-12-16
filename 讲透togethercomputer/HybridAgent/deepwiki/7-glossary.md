<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/HybridAgent · page 7 Glossary · fetched 2026-12-02 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hybrid_agent/README.md](hybrid_agent/README.md)
- [hybrid_rl/README.md](hybrid_rl/README.md)
- [hybrid_sft/README.md](hybrid_sft/README.md)
- [interpretable_latent_mode/README.md](interpretable_latent_mode/README.md)

</details>



## Purpose and Scope

This wiki page provides formal technical definitions, conceptual explanations, and codebase mappings for HybridAgent-specific terminology. It covers core architectural components, generation mechanics, inspection utilities, training stages, and execution control parameters utilized across `hybrid_agent/`, `hybrid_sft/`, `hybrid_rl/`, and `interpretable_latent_mode/`.

Sources: [README.md:20-23](), [hybrid_agent/README.md:5-14]()

---

## 1. Core Architectural Concepts

### HybridLink
A lightweight residual adapter module that maps last-layer hidden states of the LLM backbone back into the input-embedding space. This enables the model to transition seamlessly from text generation to internal latent reasoning without decoding discrete tokens.
* **Code Entity**: `HybridLink` class defined in `hybrid_agent/hybridlink.py` (referenced via `hybrid_agent/model.py`).

### Latent Mode
A decoding-free operational state where the model performs multi-step internal reasoning. Instead of sampling discrete tokens from a vocabulary distribution, the hidden states produced by the backbone are transformed via `HybridLink` and fed directly back as continuous input embeddings for subsequent forward passes.
* **Code Entity**: Managed by `HybridGenerationEngine` in `hybrid_agent/engine.py`.

### Entry and Exit Anchors
Special syntactic tokens (`<latent>` and `</latent>`) that signal the boundaries of a latent reasoning span. The backbone learns to emit the entry anchor to switch into latent mode and emits or triggers the exit anchor to terminate latent execution and resume text mode.
* **Code Entity**: Anchor registration and handling implemented in `hybrid_agent/model.py` and prompted via `hybrid_agent/prompts.py`.

### Working Memory
The complete contextual accumulator carrying multi-turn histories consisting of interleaved text tokens, latent thought spans, tool execution blocks, and external tool observations (`<result>`). Working memory ensures cross-turn persistence of the hybrid agent's complete state.
* **Code Entity**: Integrated state tracking in `HybridGenerationEngine` (`hybrid_agent/engine.py`).

```mermaid
graph TD
    sub5[""Natural_Language_Space: Hybrid Core Components""]
    A[""HybridLink Adapter""] -->|Maps hidden states| B[""Input-Embedding Space""]
    C[""Latent Mode""] -->|Continuous feed| A
    D[""Entry/Exit Anchors""] -->|Controls switch| C
    E[""Working Memory""] -->|Persists across turns| C

    sub6[""Code_Entity_Space: Module Mapping""]
    F[""hybrid_agent/hybridlink.py:HybridLink""] -->|Implements| A
    G[""hybrid_agent/engine.py:HybridGenerationEngine""] -->|Manages| C
    H[""hybrid_agent/model.py:AnchorRegistration""] -->|Handles| D
    I[""hybrid_agent/engine.py:WorkingMemory""] -->|Stores| E
```
*Sources: [README.md:20-22](), [hybrid_agent/README.md:5-13](), [hybrid_sft/README.md:12-14]()*

---

## 2. Readout and Inspection Mechanics

### Pseudo-Text Readout
An interpretable visualization mechanism where continuous latent hidden states are projected onto the nearest token embeddings in the vocabulary using cosine similarity or Euclidean distance, rendering latent thoughts human-readable without running actual text decoding.
* **Code Entity**: Implemented via `readout.py` and `LatentRecordingEngine` (`interpretable_latent_mode/`).

### Readability
A numerical metric (ranging from $0$ to $1$) calculated as the cosine similarity between a latent step's projected hidden state and its nearest vocabulary token embedding. High readability indicates that the latent representation is sharply clustered around coherent language concepts.
* **Code Entity**: Computed during inspection routines in `interpretable_latent_mode/README.md`.

Sources: [README.md:20-21](), [interpretable_latent_mode/README.md:3-6]()

---

## 3. Training and Optimization Paradigms

### Exact Rollout Replay
An optimization technique used during reinforcement learning where trajectories sampled during the rollout phase are replayed exactly in embedding space during policy updates, calculating log-probabilities without re-running full generation steps.
* **Code Entity**: Implemented in `hybrid_rl/` training loops (`hybrid_rl/train.py`).

### Format Activation
The first stage of supervised fine-tuning where the pre-trained backbone is trained via cross-entropy loss on hybrid trajectories to learn correct syntax placement, specifically when to emit entry and exit anchors (`<latent>` / `</latent>`).
* **Code Entity**: Training stage configuration (`format_activation`) in `hybrid_sft/` (`hybrid_sft/README.md`).

### Self-Conditioned SFT
The third and final stage of supervised fine-tuning where both the backbone and `HybridLink` are trained jointly on the model's own generated latent inputs, effectively closing the train-inference distribution gap.
* **Code Entity**: Training stage configuration (`self_conditioned`) in `hybrid_sft/` (`hybrid_sft/model.py`).

```mermaid
graph TD
    sub7[""Natural_Language_Space: Training Paradigms""]
    J[""Format Activation""] -->|Learns anchor placement| K[""Backbone Cross-Entropy""]
    L[""Self-Conditioned SFT""] -->|Joint optimization| M[""Backbone plus HybridLink""]
    N[""Exact Rollout Replay""] -->|Embedding re-evaluation| O[""Policy Gradient Update""]

    sub8[""Code_Entity_Space: Training Modules""]
    P[""hybrid_sft/train.py:format_activation""] -->|Executes| K
    Q[""hybrid_sft/train.py:self_conditioned""] -->|Executes| M
    R[""hybrid_rl/train.py:ExactRolloutReplay""] -->|Executes| O
```
*Sources: [hybrid_sft/README.md:10-15](), [hybrid_rl/README.md:3-8]()`

---

## 4. Execution Control and Diagnostics

### End Reason (`end_reason`)
A diagnostic string field returned by a generation row indicating why a particular rollout terminated. Common values include `eos` (natural end-of-sequence), step limits reached, or tool constraint caps triggered.
* **Code Entity**: `row_result()` reporting methods in `hybrid_agent/engine.py`.

### Tool Caps
Resource limitation parameters (`max_tool_calls`, `max_search_calls`, `max_python_calls`) that restrict the total number of tool invocations an agent can execute per trajectory or turn, preventing infinite loops or excessive API usage.
* **Code Entity**: Engine configuration constraints in `hybrid_agent/README.md` and `hybrid_rl/config.py`.

Sources: [hybrid_agent/README.md:40-42](), [hybrid_rl/README.md:33-37]()