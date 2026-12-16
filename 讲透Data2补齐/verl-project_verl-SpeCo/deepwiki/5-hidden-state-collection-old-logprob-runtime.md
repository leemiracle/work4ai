<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-SpeCo · page 5 Hidden State Collection (Old-Logprob Runtime) · fetched 2026-11-22 -->

# Hidden State Collection (Old-Logprob Runtime)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration/test_drafter_runtime_control_contract.py](tests/integration/test_drafter_runtime_control_contract.py)
- [tests/integration/test_oldlogprob_runtime_contract.py](tests/integration/test_oldlogprob_runtime_contract.py)
- [verl_speco/integration/oldlogprob_layer_ids.py](verl_speco/integration/oldlogprob_layer_ids.py)
- [verl_speco/integration/oldlogprob_runtime.py](verl_speco/integration/oldlogprob_runtime.py)
- [verl_speco/integration/rollout_publish.py](verl_speco/integration/rollout_publish.py)

</details>



The **Old-Logprob Hidden State Collection** subsystem is a specialized data acquisition pipeline that intercepts the PPO Actor's `old_logprob` computation to extract target model hidden states. These hidden states serve as the ground-truth features required to train speculative drafter models (e.g., EAGLE3, DFLASH) without performing redundant forward passes on the massive target model.

### Purpose and Motivation
In a standard PPO loop, the Actor performs a forward pass to compute the log-probabilities of the previously generated responses (the "old" log-probs). Since this pass already computes the hidden states of the target model, `verl-SpeCo` hooks into this existing execution to capture the tensors needed by the Drafter.

This approach provides several benefits:
1.  **Zero Computation Overhead**: It reuses the mandatory Actor forward pass, avoiding a second $O(N)$ pass for feature extraction.
2.  **Memory Efficiency**: It utilizes a side-channel offloading mechanism via Ray `ObjectRef` to move large hidden state tensors out of GPU memory immediately after capture.
3.  **Strict Decoupling**: The collection is implemented via a non-invasive runtime patch, ensuring that the base `verl` source code remains unmodified [verl_speco/integration/oldlogprob_runtime.py:16-19]().

### Integration in the PPO Loop
The collection lifecycle is managed by the `SpecoRayPPOTrainer` and is conditionally enabled based on the Hydra configuration.

| Component | Role |
| :--- | :--- |
| **Configuration** | `oldlogprob_hidden_runtime_enabled` checks if `collect_hidden_states_from_old_logprob` is set to `True` [verl_speco/integration/oldlogprob_runtime.py:102-115](). |
| **Orchestration** | `SpecoRayPPOTrainer` determines if collection should occur this step based on `collect_interval_steps` [tests/integration/test_drafter_runtime_control_contract.py:99-111](). |
| **Runtime Patch** | `install_oldlogprob_hidden_runtime_patch` injects the capture logic into the FSDP engine [verl_speco/integration/oldlogprob_runtime.py:162-180](). |

### System Architecture Overview

The following diagram illustrates how the runtime patch intercepts the standard `verl` Actor flow to offload hidden states to the `SpecoWorker`.

**Hidden State Capture and Offloading Flow**
```mermaid
graph TD
    subgraph "Actor Worker (FSDP Engine)"
        A["FSDPEngine.compute_log_prob"] --> B["forward_hook / capture_hidden"]
        B --> C["_select_and_merge_concatenated_hidden"]
        C --> D["Ray ObjectRef Offload"]
    end

    subgraph "Ray Plasma Store"
        D -- "ray.put(hidden_states)" --> E["ObjectRef"]
    end

    subgraph "SpecoWorker (Drafter Trainer)"
        F["SpecoWorker.collect_rollout_features"] -- "ray.get" --> E
        F --> G["Drafter Training Loop"]
    end

    style B stroke-dasharray: 5 5
```
Sources: [verl_speco/integration/oldlogprob_runtime.py:34-48](), [verl_speco/integration/oldlogprob_runtime.py:162-185](), [tests/integration/test_drafter_runtime_control_contract.py:120-132]()

---

### Detailed Subsystems

#### 5.1. oldlogprob_runtime: Monkey-Patching and Capture Lifecycle
This subsystem handles the low-level mechanics of intercepting tensors within the `verl` FSDP engine. It supports multiple capture modes, including `forward_hook` and `output_hidden_states`, and manages the complex task of merging hidden states across Sequence Parallel (SP) ranks.

**Key Features:**
*   **Capture Modes**: Dynamically selects between PyTorch hooks or standard HF outputs via `_oldlogprob_capture_impl` [verl_speco/integration/oldlogprob_runtime.py:159-168]().
*   **ObjectRef Side-Channel**: Offloads tensors to Ray's distributed object store using keys like `OLD_LOGPROB_HIDDEN_OBJECT_REF_KEY` to prevent OOM [verl_speco/integration/oldlogprob_runtime.py:41-45]().
*   **Sparse SP Merge**: Handles cases where tokens are distributed across ranks in a Sequence Parallel group [verl_speco/integration/oldlogprob_runtime.py:148-157]().

For technical details on the patching implementation, see [oldlogprob_runtime: Monkey-Patching and Capture Lifecycle](#5.1).

#### 5.2. Layer ID Resolution and Hidden Layout Contracts
Different speculative algorithms require hidden states from different depths of the target model. This subsystem resolves logical layer IDs into physical indices and ensures the resulting tensor layouts match the Drafter's expectations.

**Key Features:**
*   **Algorithm Defaults**: Automatic resolution for `EAGLE3` vs `DFLASH` family (DFlash, DSpark, Domino) [verl_speco/integration/oldlogprob_layer_ids.py:20-22]().
*   **Layout Contracts**: Supports `eagle3_aux_plus_last`, `dflash_aux`, and `dflash_aux_plus_last` layouts [verl_speco/integration/oldlogprob_layer_ids.py:76-93]().
*   **Concatenation Logic**: Merges auxiliary hidden states with the final layer output using `_select_and_merge_concatenated_hidden` [tests/integration/test_oldlogprob_runtime_contract.py:162-180]().

For details on layer selection and tensor shapes, see [Layer ID Resolution and Hidden Layout Contracts](#5.2).

### Data Flow Mapping

The following table maps the logical system concepts to the specific code entities responsible for their execution.

| Logical Concept | Code Entity | File Location |
| :--- | :--- | :--- |
| **Activation Check** | `oldlogprob_hidden_runtime_enabled` | [verl_speco/integration/oldlogprob_runtime.py:102]() |
| **Layer Resolution** | `resolve_oldlogprob_aux_layer_ids` | [verl_speco/integration/oldlogprob_layer_ids.py:246]() |
| **Tensor Merging** | `_select_and_merge_concatenated_hidden` | [verl_speco/integration/oldlogprob_runtime.py:162]() |
| **Capture Control** | `OLD_LOGPROB_HIDDEN_CAPTURE_IMPL_KEY` | [verl_speco/integration/oldlogprob_runtime.py:47]() |
| **Training Trigger** | `_speco_should_attempt_drafter_train_this_step` | [tests/integration/test_drafter_runtime_control_contract.py:120]() |

Sources: [verl_speco/integration/oldlogprob_runtime.py:36-51](), [verl_speco/integration/oldlogprob_layer_ids.py:22-25](), [tests/integration/test_drafter_runtime_control_contract.py:99-132]()

---

