<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · extra page Policy & Inference Engine Layer · fetched 2026-12-07 -->

# Policy & Inference Engine Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/collate_fn.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/collate_fn.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/constants.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/constants.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/data_utils.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/data_utils.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py)

</details>



The **Policy & Inference Engine Layer** is the core decision-making component of the `alpagym_runtime`. It transforms raw simulator observations into actionable vehicle trajectories using high-capacity models (e.g., Alpamayo R1). This layer manages the lifecycle of observations, coordinates batching for GPU efficiency, and ensures deterministic execution during reinforcement learning rollouts.

## Layer Overview and Data Flow

The policy layer sits between the Simulator Layer (gRPC boundary) and the Inference Model. It receives `PolicyInput` from the simulator and returns `PolicyOutput` containing sampled trajectories and metadata.

### Per-Tick Flow
1.  **Observation Buffering**: `ObservationBuffers` store a sliding window of historical frames and ego-states [packages/runtime/src/alpagym_runtime/policies/alpamayo/policy.py:34-40]().
2.  **Input Preparation**: The `AlpamayoPolicy` converts buffered observations into a `ModelInput` [packages/runtime/src/alpagym_runtime/policies/alpamayo/policy.py:202-215]().
3.  **Inference Engine Dispatch**: Inputs are sent to the `InferenceEngine`, which batches requests from multiple parallel rollouts [packages/runtime/src/alpagym_runtime/inference/engine.py:24-30]().
4.  **Model Execution**: The `InferenceModel` (e.g., `AlpamayoR1InferenceModel`) executes the forward pass, typically involving a VLM (Qwen-based) and a Diffusion head [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:139-164]().
5.  **Trajectory Selection**: From the batched output, a `TrajectorySelector` picks the specific action to execute in the simulator [packages/runtime/src/alpagym_runtime/policies/alpamayo/policy.py:228-233]().

### Natural Language to Code Entity Space: Policy Components
The following diagram maps high-level policy concepts to the specific classes and files implementing them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Policy Logic"]
        B["Memory / History"]
        C["Batching Engine"]
        D["Model Adapter"]
        E["Action Choice"]
    end

    subgraph "Code Entity Space"
        A1["AlpamayoPolicy"]
        B1["ObservationBuffers"]
        C1["InferenceEngine"]
        D1["AlpamayoR1InferenceModel"]
        E1["TrajectorySelector"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    style A1 fill:none,stroke-dasharray: 5 5
    style B1 fill:none,stroke-dasharray: 5 5
    style C1 fill:none,stroke-dasharray: 5 5
    style D1 fill:none,stroke-dasharray: 5 5
    style E1 fill:none,stroke-dasharray: 5 5
```
**Sources:** [packages/runtime/src/alpagym_runtime/policies/alpamayo/policy.py:34-110](), [packages/runtime/src/alpagym_runtime/inference/engine.py:24-50](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:30-55]()

---

## Inference Engine & Batching

The `InferenceEngine` decouples the rollout workers from the GPU execution. It runs a dedicated batching thread that collects `ModelInput` objects from various rollout instances and combines them into a `BatchedModelInput`.

### Implementation Details
-   **Thread Safety**: Uses a `queue.Queue` to collect inputs and a `threading.Event` per request to signal completion [packages/runtime/src/alpagym_runtime/inference/engine.py:100-115]().
-   **Batch Sizing**: Batches are formed based on a `max_batch_size` or a timeout, ensuring high throughput without excessive latency [packages/runtime/src/alpagym_runtime/inference/engine.py:140-155]().
-   **Model Switching**: The engine supports `set_model`, allowing the `Cosmos-RL` trainer to update weights mid-rollout [packages/runtime/src/alpagym_runtime/inference/engine.py:85-95]().

### Data Types
| Type | Description | Key Fields |
| :--- | :--- | :--- |
| `ModelInput` | Single rollout observation. | `camera_frames`, `ego_history_xyz`, `ego_history_rot` |
| `BatchedModelInput` | Stacked tensors for GPU. | Tensors with leading batch dimension `[B, ...]` |
| `ModelOutput` | Single rollout results. | `trajectories`, `log_probs`, `vlm_generated_ids` |
| `BatchedModelOutput` | Stacked results from GPU. | `trajectories` of shape `[B, S, N, 3]` |

**Sources:** [packages/runtime/src/alpagym_runtime/inference/types.py:10-50](), [packages/runtime/src/alpagym_runtime/inference/engine.py:24-160]()

---

## Alpamayo R1 Inference Model

The `AlpamayoR1InferenceModel` acts as the bridge between AlpaGym and the `ExpertModelRL` from the `alpamayo1_x_rl` library.

### Tokenization & Prompting
The model uses a complex conversation template to interleave images and text.
-   **Conversation Templates**: Managed in `conversation.py`, supporting layouts like `timetick_camera` for streaming-friendly KV cache eviction [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py:140-155]().
-   **Streaming Markers**: Uses fixed-width `<dt NNN ms>` markers to represent time gaps between frames, allowing the model to perceive capture rates [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/common/vla_constant.py:22-34]().
-   **Online Tokenization**: The `tokenize_for_generation` function converts raw image tensors into the `pixel_values` and `input_ids` required by the Qwen backbone [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/tokenize_online.py:30-60]().

### Determinism Controls
To ensure reproducible rollouts (critical for RL debugging), the engine implements `_sample_trajectories_with_determinism`.
-   **Per-Sample Seeding**: Instead of a global GPU seed, it samples each row in the batch independently using a pre-allocated seed queue [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:120-137]().
-   **Diffusion Seeding**: Seeds are passed into the Diffusion head's `sample` call via `seeded_diffusion_kwargs` [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:180-195]().

**Sources:** [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:30-150](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/chat_template/conversation.py:100-120]()

---

## Per-Tick Flow Diagram

This diagram traces the execution from the `AlpamayoPolicy` receiving a tick to the final trajectory selection.

```mermaid
sequenceDiagram
    participant P as AlpamayoPolicy
    participant B as ObservationBuffers
    participant E as InferenceEngine
    participant M as AlpamayoR1InferenceModel
    participant S as TrajectorySelector

    P->>B: update(policy_input)
    Note over B: Stores image_frames & ego_state
    P->>B: get_history()
    B-->>P: ModelInput
    P->>E: infer(ModelInput)
    Note over E: Batching Thread collects B inputs
    E->>M: sample_trajectories_from_data(BatchedModelInput)
    M->>M: tokenize_for_generation()
    M-->>E: BatchedModelOutput
    E-->>P: ModelOutput
    P->>S: select(ModelOutput)
    S-->>P: ActionSelection
    P-->>P: return PolicyOutput
```
**Sources:** [packages/runtime/src/alpagym_runtime/policies/alpamayo/policy.py:180-240](), [packages/runtime/src/alpagym_runtime/inference/engine.py:100-130](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:139-160]()

---

## Policy Factory & Registry

Policies are instantiated via the `PolicyFactory`. This system uses a registry to map configuration strings to specific implementation classes.

-   **Registry**: The `alpagym.policy_bundles` entry point allows external packages to register new policy types [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:12-20]().
-   **Initialization**: The factory handles device placement (GPU/CPU) and dtype configuration (typically `bfloat16` for R1) [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:139-155]().
-   **Bundle Resolution**: `resolve_model_bundle_path` is used to locate model checkpoints and configuration files within the workspace or on disk [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:156-160]().

**Sources:** [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:17-45](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:139-170]()

---

