<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-SpeCo · page 6 Data Pipeline · fetched 2026-11-22 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit/test_build_eagle3_dataset_cache_args.py](tests/unit/test_build_eagle3_dataset_cache_args.py)
- [verl_speco/data/parse.py](verl_speco/data/parse.py)
- [verl_speco/data/preprocessing.py](verl_speco/data/preprocessing.py)
- [verl_speco/trainer/data_buffer.py](verl_speco/trainer/data_buffer.py)
- [verl_speco/trainer/feature_store.py](verl_speco/trainer/feature_store.py)

</details>



The `verl-SpeCo` data pipeline is responsible for transforming raw conversation datasets into structured tensors suitable for training speculative drafter models. It manages the complexities of chat templates, multi-turn parsing, loss masking, and vision-language data. Additionally, it provides a `DataBuffer` mechanism to accumulate samples across Reinforcement Learning (RL) steps, ensuring the drafter trains on a sufficiently diverse and large dataset.

### Data Flow Architecture

The following diagram illustrates how natural language conversations are processed into the "Code Entity Space" used by the training engines.

**Conversation Processing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Dataset (ShareGPT/JSONL)"]
    end

    subgraph "Code Entity Space: verl_speco.data"
        B["TEMPLATE_REGISTRY"]
        C["ChatTemplate"]
        D["GeneralParser / HarmonyParser / ThinkingParser"]
        E["preprocess_conversations()"]
    end

    subgraph "Training Preparation"
        F["input_ids"]
        G["loss_mask"]
        H["DataBuffer"]
        I["DraftFeatureSample"]
    end

    A --> E
    B -->|get| C
    C --> D
    E --> D
    D --> F
    D --> G
    F --> H
    G --> H
    H --> I
```
**Sources:**
- [verl_speco/data/template.py:62-89]()
- [verl_speco/data/preprocessing.py:130-189]()
- [verl_speco/data/parse.py:25-30]()
- [verl_speco/trainer/feature_store.py:35-53]()

---

### Dataset Preprocessing and Chat Templates

Preprocessing is the first stage of the pipeline, converting raw text or structured conversations into tokenized tensors. This stage is heavily dependent on the `ChatTemplate` [verl_speco/data/template.py:29-60](), which defines headers for roles (user, assistant, system) and turn separators.

*   **Template Registry**: The `TEMPLATE_REGISTRY` [verl_speco/data/template.py:89-220]() contains predefined configurations for popular models like Llama 3, Qwen, and DeepSeek-R1.
*   **Parsing Logic**: Different `Parser` subclasses handle specific formatting requirements. For example, `GeneralParser` [verl_speco/data/parse.py:127-176]() handles standard turn-based chat, while `ThinkingParser` [verl_speco/data/parse.py:288-300]() is optimized for models with explicit reasoning blocks.
*   **Loss Masking**: The pipeline automatically applies a `loss_mask` [verl_speco/data/preprocessing.py:73-126]() to ensure the drafter only learns to predict the assistant's responses, ignoring user prompts and system headers.
*   **Vision-Language Support**: For multimodal models, the pipeline integrates with `qwen_vl_utils` [verl_speco/data/preprocessing.py:52-58]() to handle image inputs via `process_vision_info`.

For details, see [Dataset Preprocessing and Chat Templates](#6.1).

**Sources:**
- [verl_speco/data/template.py:89-220]()
- [verl_speco/data/parse.py:25-30]()
- [verl_speco/data/preprocessing.py:165-174]()

---

### DataBuffer: Multi-Step Sample Accumulation

Unlike standard PPO where data is often discarded after one update, speculative training often benefits from accumulating samples across multiple RL steps. The `DataBuffer` class [verl_speco/trainer/data_buffer.py:37-53]() manages this accumulation.

**Data Accumulation Lifecycle**
```mermaid
graph LR
    subgraph "RL Step N"
        R1["Rollout Samples"] --> B["DataBuffer.add_batch()"]
    end
    subgraph "RL Step N+1"
        R2["Rollout Samples"] --> B
    end
    
    B -->|"get_all_data()"| T["Drafter Training Loop"]
    B -.->|"Eviction (max_size)"| E["Old Samples Removed"]
```

*   **Sample Storage**: The buffer uses a `collections.deque` [verl_speco/trainer/data_buffer.py:52]() to store dictionaries containing `input_ids`, `responses`, and critical `hidden_states` collected from the target model.
*   **Retention Policy**: It supports a `max_size` parameter [verl_speco/trainer/data_buffer.py:50]() to prevent memory exhaustion, automatically evicting the oldest samples when the limit is reached.
*   **Temporal Retrieval**: The trainer can request data from a specific window using `get_data_from_last_n_steps` [verl_speco/trainer/data_buffer.py:80-91](), allowing the drafter to maintain stability by training on a mix of fresh and slightly older rollout data.

For details, see [DataBuffer: Multi-Step Sample Accumulation](#6.2).

**Sources:**
- [verl_speco/trainer/data_buffer.py:37-66]()
- [verl_speco/trainer/data_buffer.py:80-91]()

---

### Summary of Data Components

| Component | Class/Function | Purpose |
| :--- | :--- | :--- |
| **Template Registry** | `TEMPLATE_REGISTRY` | Global store for model-specific chat formats. |
| **Logic Parser** | `GeneralParser` | Regex-based extraction of assistant turns and loss masks. |
| **Feature Schema** | `DraftFeatureSample` | Standardized container for training tensors (hidden states, masks). |
| **Memory Manager** | `DataBuffer` | Accumulates hidden states and tokens across RL iterations. |

**Sources:**
- [verl_speco/data/template.py:89-95]()
- [verl_speco/data/parse.py:127-138]()
- [verl_speco/trainer/feature_store.py:35-53]()
- [verl_speco/trainer/data_buffer.py:37-53]()

---

