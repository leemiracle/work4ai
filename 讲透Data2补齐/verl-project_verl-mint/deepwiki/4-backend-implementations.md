<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-mint · page 4 Backend Implementations · fetched 2026-11-22 -->

# Backend Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/backends/__init__.py](src/verl_mint/backends/__init__.py)
- [src/verl_mint/backends/base.py](src/verl_mint/backends/base.py)

</details>



The `verl-mint` backend layer provides a standardized abstraction for different machine learning frameworks and execution engines. By decoupling the API logic from the actual model execution, the system can seamlessly switch between lightweight local training (e.g., single-GPU Qwen SFT) and large-scale distributed RL training (e.g., veRL on Ray).

### Backend Abstraction Layer

All backends are built upon a hierarchy of abstract base classes defined in [src/verl_mint/backends/base.py](). These interfaces ensure that the `BackendRouter` can interact with any implementation using a consistent set of methods for session management, training operations, and checkpointing.

#### Class Hierarchy

The system distinguishes between inference-only and training-capable backends:

- **`Backend`**: The root base class [src/verl_mint/backends/base.py:20-21]().
- **`InferenceBackend`**: Defines the `generate` method for text generation and log-probability computation [src/verl_mint/backends/base.py:24-27]().
- **`TrainingBackend`**: A comprehensive interface for stateful training. It includes methods for session lifecycle (`open_session`, `close_session`), training steps (`run_train_op`, `forward_backward_ppo`), and state management (`save_checkpoint`, `load_checkpoint`) [src/verl_mint/backends/base.py:30-81]().

### Lazy-Loading Registry

To minimize memory footprint and avoid unnecessary dependency conflicts (e.g., loading both `peft` and `megatron-lm` simultaneously), `verl-mint` utilizes a lazy-loading mechanism in the backend registry.

Concrete backend classes are mapped in a `_LAZY_EXPORTS` dictionary [src/verl_mint/backends/__init__.py:8-14](). When a specific backend is requested, the `__getattr__` function dynamically imports the required module and injects the class into the global namespace [src/verl_mint/backends/__init__.py:17-25]().

### Backend Architecture Overview

The following diagram illustrates the relationship between the abstract base classes and the concrete implementations.

**Backend Class Relationships**
```mermaid
classDiagram
    class Backend {
        <<interface>>
    }
    class InferenceBackend {
        <<interface>>
        +generate(req: GenerateRequest)
    }
    class TrainingBackend {
        <<interface>>
        +open_session(spec: SessionSpec)
        +run_train_op(handle: SessionHandle, req: TrainOpRequest)
        +save_checkpoint(handle: SessionHandle, req: CheckpointRequest)
    }

    Backend <|-- InferenceBackend
    Backend <|-- TrainingBackend

    TrainingBackend <|-- QwenSFTTrainingBackend
    InferenceBackend <|-- QwenTextInferenceBackend
    TrainingBackend <|-- VerlTrainingBackend
    InferenceBackend <|-- VerlInferenceBackend
    TrainingBackend <|-- MinTTrainingAdapter

    style Backend stroke-dasharray: 5 5
    style InferenceBackend stroke-dasharray: 5 5
    style TrainingBackend stroke-dasharray: 5 5
```
Sources: [src/verl_mint/backends/base.py:20-81](), [src/verl_mint/backends/__init__.py:8-14]()

---

### Concrete Implementations

The codebase provides three primary backend implementations, each serving a specific use case in the RLHF pipeline.

#### 1. Qwen SFT Backend
The Qwen SFT backend is designed for local, single-node training and inference using standard Hugging Face `transformers` and `peft`. It manages a `_TrainSession` lifecycle and supports LoRA-based fine-tuning, including SFT, DPO, and PPO policy gradients. It is the default choice for smaller models or debugging.

For details, see [Qwen SFT Backend](#4.1).

#### 2. veRL Backend
The veRL backend integrates with the [verl](https://github.com/volcengine/verl) framework to support large-scale distributed training. It utilizes Ray for remote execution and handles complex configurations like Megatron-LM parallelism (TP/PP/CP) and Mixture-of-Experts (MoE) detection. It uses a `VerlBatchAdapter` to convert internal data formats into veRL `DataProto` objects.

For details, see [veRL Backend](#4.2).

#### 3. MinT Training Adapter
The `MinTTrainingAdapter` acts as a specialized wrapper, primarily used to bridge the gap between raw experience collection and the veRL training pipeline. It includes utilities for GRPO-specific data transformations, such as group-centered advantage normalization and reverse KL payload processing.

For details, see [MinT Training Adapter](#4.3).

### Backend Component Mapping

This diagram maps the logical backend concepts to the specific code entities that implement them.

**System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Session Management"]
        B["Training Logic"]
        C["Inference Logic"]
        D["Data Adaptation"]
    end

    subgraph "Code Entity Space"
        A --> E["open_session / close_session"]
        B --> F["run_train_op / forward_backward_ppo"]
        C --> G["generate / compute_logprobs"]
        D --> H["VerlBatchAdapter / build_mint_grpo_datums"]
    end

    E -.-> I["src/verl_mint/backends/base.py"]
    F -.-> I
    G -.-> I
    H -.-> J["src/verl_mint/backends/mint_training.py"]
```
Sources: [src/verl_mint/backends/base.py:30-81](), [src/verl_mint/backends/mint_training.py:6]()

| Backend Component | Abstract Class | Concrete Class (Example) | Key File |
| :--- | :--- | :--- | :--- |
| **Training** | `TrainingBackend` | `VerlTrainingBackend` | [src/verl_mint/backends/verl.py]() |
| **Inference** | `InferenceBackend` | `QwenTextInferenceBackend` | [src/verl_mint/backends/qwen_sft.py]() |
| **Data Adapter** | N/A | `MinTTrainingAdapter` | [src/verl_mint/backends/mint_training.py]() |
| **Registry** | N/A | `_LAZY_EXPORTS` | [src/verl_mint/backends/__init__.py]() |

Sources: [src/verl_mint/backends/base.py:20-81](), [src/verl_mint/backends/__init__.py:8-14]()

---

