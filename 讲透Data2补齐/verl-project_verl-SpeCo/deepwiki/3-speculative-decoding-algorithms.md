<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-SpeCo · page 3 Speculative Decoding Algorithms · fetched 2026-11-22 -->

# Speculative Decoding Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration/test_drafter_backend_factory_contract.py](tests/integration/test_drafter_backend_factory_contract.py)
- [verl_speco/backends/factory.py](verl_speco/backends/factory.py)
- [verl_speco/integration/sglang_runtime.py](verl_speco/integration/sglang_runtime.py)
- [verl_speco/models/auto.py](verl_speco/models/auto.py)

</details>



verl-SpeCo supports a wide range of speculative decoding algorithms, including **EAGLE3**, **DFLASH**, **DSPARK**, **P-EAGLE**, **Domino**, and **EAGLE1/EAGLE2**. These algorithms differ in their architectural design, the way they consume target model hidden states, and their specific training objectives. All are integrated into the `verl-SpeCo` triangular data-flow, enabling online co-training during Reinforcement Learning (RL) loops [verl_speco/backends/factory.py:14-19]().

### Algorithm Selection and Mapping

The choice of algorithm is controlled via the Hydra configuration at `actor_rollout_ref.rollout.drafter.speculative_algorithm` [verl_speco/backends/factory.py:49-50](). The `AutoDraftModelConfig` and `AutoDraftModel` classes handle the mapping between these algorithm identifiers and their corresponding model architectures [verl_speco/models/auto.py:163-216]().

| Algorithm | Model Architecture | Rollout Engines | Training Backend |
| :--- | :--- | :--- | :--- |
| **EAGLE3** | `LlamaForCausalLMEagle3` | vLLM, SGLang | `Eagle3TrainerBackend` |
| **DFLASH** | `DFlashDraftModel` | vLLM, SGLang | `DFlashTrainerBackend` |
| **DSPARK** | `DSparkDraftModel` | vLLM | `DSparkTrainerBackend` |
| **P-EAGLE** | `LlamaForCausalLMPeagle` | vLLM | `PEagleTrainerBackend` |
| **Domino** | `DominoDraftModel` | vLLM, SGLang | `DominoTrainerBackend` |
| **EAGLE1/2**| `LlamaForCausalLMEagle1` | vLLM, SGLang | `Eagle1TrainerBackend` |

**Sources:** [verl_speco/backends/factory.py:29-37](), [verl_speco/models/auto.py:29-42](), [verl_speco/models/auto.py:163-168]()

---

### Conceptual Overview

The following diagram illustrates how the abstract speculative decoding components map to specific code entities within the `verl_speco` package.

#### System Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["speculative_algorithm"]
    end

    subgraph "Code Entity Space"
        UserConfig -- "EAGLE3" --> E3M["LlamaForCausalLMEagle3"]
        UserConfig -- "DFLASH" --> DFM["DFlashDraftModel"]
        UserConfig -- "DSPARK" --> DSM["DSparkDraftModel"]
        UserConfig -- "PEAGLE" --> PEM["LlamaForCausalLMPeagle"]
        UserConfig -- "DOMINO" --> DOM["DominoDraftModel"]

        E3M --> E3B["Eagle3TrainerBackend"]
        DFM --> DFB["DFlashTrainerBackend"]
        DSM --> DSB["DSparkTrainerBackend"]
        PEM --> PEB["PEagleTrainerBackend"]
        DOM --> DOB["DominoTrainerBackend"]
    end

    subgraph "Integration Layer"
        E3B --> FB["build_trainer_backend"]
        DFB --> FB
        DSB --> FB
        PEB --> FB
        DOB --> FB
    end
```
**Sources:** [verl_speco/backends/factory.py:40-81](), [verl_speco/models/auto.py:163-216]()

---

### EAGLE3: Multi-Step Hidden State Prediction
EAGLE3 utilizes a `TargetHead` to project target model hidden states and a midlayer backbone to perform multi-step Time-To-Token (TTT) loops. It supports advanced features like Ulysses Sequence Parallelism and temporal decay loss.

*   **Key Components:** `LlamaForCausalLMEagle3`, `Eagle3TrainerBackend`.
*   **Data Contract:** Requires `eagle3_aux_plus_last` hidden state layout [tests/integration/test_drafter_backend_factory_contract.py:56]().
*   **For details, see [EAGLE3: Architecture and Training Backend](#3.1).**

### DFLASH: Block-Attention Speculation
DFLASH focuses on efficient draft generation using specialized block-attention masks. It uses a restricted cross-entropy loss with a temporal decay factor to prioritize immediate token accuracy.

*   **Key Components:** `DFlashDraftModel`, `DFlashTrainerBackend`.
*   **Data Contract:** Requires `dflash_aux` hidden state layout [tests/integration/test_drafter_backend_factory_contract.py:59]().
*   **For details, see [DFLASH: Architecture and Training Backend](#3.2).**

### DSPARK: Markov-Heads and Confidence Scoring
DSPARK extends DFLASH by introducing Markov head variants (Vanilla, Gated, RNN) and a `DSparkConfidenceHead` to predict the likelihood of speculative token acceptance.

*   **Key Components:** `DSparkDraftModel`, `DSparkTrainerBackend`.
*   **Data Contract:** Requires `dflash_aux_plus_last` hidden state layout [tests/integration/test_drafter_backend_factory_contract.py:64]().
*   **For details, see [DSPARK: Architecture and Training Backend](#3.3).**

### P-EAGLE: Parallel Drafting Algorithm
P-EAGLE implements Parallel EAGLE, which uses a tree-based speculative structure. It features specialized fused layers (`PEagleFusedLayer`) and Constrained Online Drafting (COD) sampling.

*   **Key Components:** `LlamaForCausalLMPeagle`, `PEagleTrainerBackend`.
*   **For details, see [P-EAGLE: Parallel Drafting Algorithm](#3.4).**

### Domino: DFlash with GRU Correction Head
Domino is a DFlash variant that incorporates a causal GRU correction head. It utilizes a curriculum-based loss that shifts focus from the base model to anchor-based prediction over time.

*   **Key Components:** `DominoDraftModel`, `DominoTrainerBackend`.
*   **For details, see [Domino: DFlash with GRU Correction Head](#3.5).**

### EAGLE1 and EAGLE2: Feature Regression
These algorithms represent the earlier iterations of EAGLE. Unlike EAGLE3, they typically use SmoothL1 feature-regression combined with soft cross-entropy distillation and lack the TTT recurrence loop.

*   **Key Components:** `LlamaForCausalLMEagle1`, `Eagle1TrainerBackend`.
*   **For details, see [EAGLE1 and EAGLE2: Architecture and Training Backend](#3.6).**

---

### Architectural Data Flow

The `build_trainer_backend` factory serves as the central dispatch point for all speculative algorithms, ensuring that the correct training logic is applied based on the configuration.

#### Drafter Training Dispatch Flow
```mermaid
graph LR
    subgraph "SpecoWorker / Trainer Loop"
        CFG["Drafter Config"] --> FB["build_trainer_backend"]
    end

    subgraph "Algorithm Backends"
        FB -- "EAGLE3" --> EB["Eagle3TrainerBackend"]
        FB -- "DFLASH" --> DB["DFlashTrainerBackend"]
        FB -- "DSPARK" --> SB["DSparkTrainerBackend"]
        FB -- "PEAGLE" --> PB["PEagleTrainerBackend"]
        FB -- "DOMINO" --> OB["DominoTrainerBackend"]
    end

    subgraph "Data Requirements"
        EB --> E3H["eagle3_aux_plus_last"]
        DB --> DFH["dflash_aux"]
        SB --> DSH["dflash_aux_plus_last"]
    end
```
**Sources:** [verl_speco/backends/factory.py:49-75](), [tests/integration/test_drafter_backend_factory_contract.py:53-68]()

---

