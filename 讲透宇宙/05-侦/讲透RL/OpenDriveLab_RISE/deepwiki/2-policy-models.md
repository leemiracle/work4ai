<!-- source: DeepWiki mcp.deepwiki.com · repo OpenDriveLab/RISE · page 2 Policy Models · fetched 2026-11-13 -->

# Policy Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamics/dynamics_model/data/utils/utils.py](dynamics/dynamics_model/data/utils/utils.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_fast.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0_fast.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer_test.py](policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer_test.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/pi0_pytorch.py)
- [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/preprocessing_pytorch.py](policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/preprocessing_pytorch.py)
- [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py](policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py)

</details>



This section provides a high-level overview of the policy model architectures used within the RISE framework. RISE primarily leverages Vision-Language-Action (VLA) models to map multimodal robotic observations (images, joint states, and natural language) to continuous or discrete action sequences.

The core of the policy architecture is the **Pi0** family, which utilizes a pre-trained transformer backbone and a specialized "Action Expert" to handle high-frequency robotic control.

## Architecture Overview

The policy models in RISE are designed to bridge the gap between high-level semantic understanding (Natural Language Space) and precise motor control (Action Space). This is achieved through a multi-stage transformer architecture that processes visual tokens from a vision encoder and language tokens from a prompt.

### Model Components and Code Entities
The following diagram illustrates how conceptual system components map to specific classes and modules within the codebase.

**Diagram: Policy Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language & Vision Space"
        PROMPT["Language Prompt"] --> TOK["PaligemmaTokenizer"]
        IMG["Camera RGB"] --> SIGLIP["SiglipVisionEmbeddings"]
    end

    subgraph "Core VLA Backbone [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py]"
        TOK --> PG["PaliGemma (Gemma Module)"]
        SIGLIP --> PG
        PG --> AE["Action Expert (Gemma Module)"]
    end

    subgraph "Action Space [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py]"
        STATE["Robot State"] --> SPROJ["state_proj (Linear)"]
        AE --> OUT["action_out_proj (Linear)"]
        OUT --> ACT["Action Chunk"]
    end

    SPROJ --> AE
```
Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:69-104](), [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:122-162]()

---

## Pi0 and Pi0.5 Models

RISE supports two primary variants of the Pi0 architecture:

1.  **Pi0**: A VLA model where the robot state and action tokens are processed by a dedicated "Action Expert" transformer that runs in parallel with or as a suffix to the main PaliGemma backbone [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:69-72]().
2.  **Pi0.5**: An evolution of Pi0 that integrates robot state directly into the language prompt as discretized tokens [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py:26-40]().

These models support **Flow Matching** or **Diffusion** for action generation, allowing the model to represent complex, multi-modal action distributions [policy_and_value/policy_online/rlinf/models/embodiment/openpi_action_model.py:85-100]().

For a deep dive into these architectures, including JAX vs. PyTorch implementations, see **[Pi0 / Pi0.5 Vision-Language-Action Model](#2.1)**.

---

## Transformer Backbone

The policy models are built upon the **PaliGemma** architecture, which combines a **SigLIP** vision encoder with a **Gemma** language model [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:73-94]().

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Vision Encoder** | `_siglip.Module` | Encodes 224x224 RGB images into visual tokens. |
| **Language Model** | `_gemma.Module` | Processes text prompts and visual tokens via self-attention. |
| **Expert Model** | `PaliGemmaWithExpertModel` | A PyTorch implementation that manages dual-transformer blocks. |

For technical details on the backbone layers and custom implementations, see **[Gemma and SigLIP Backbone](#2.2)**.

---

## Data Preprocessing Pipeline

Before observations reach the model, they must be transformed into a structured `Observation` object. This involves:
*   **Image Normalization**: Converting `uint8` images to `float32` in the range `[-1, 1]` [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:149-160]().
*   **Tokenization**: Converting text strings into token IDs using `PaligemmaTokenizer` [policy_and_value/policy_offline_and_value/src/openpi_value/models/tokenizer.py:13-22]().
*   **Temporal Stacking**: Reordering images from multiple cameras and timesteps (e.g., `base_0_rgb`, `wrist_0_rgb`) [policy_and_value/policy_offline_and_value/src/openpi_value/models/pi0.py:158-168]().

**Diagram: Data Flow to Model**
```mermaid
graph LR
    RAW["Raw Data (LeRobot)"] --> PRE["preprocess_observation_pytorch"]
    PRE --> OBS["Observation Class"]
    OBS --> MODEL["Pi0 / PI0Pytorch"]

    subgraph "Transform Logic [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/preprocessing_pytorch.py]"
        PRE
    end
```
Sources: [policy_and_value/policy_offline_and_value/src/openpi_value/models_pytorch/preprocessing_pytorch.py:18-30](), [policy_and_value/policy_offline_and_value/src/openpi_value/models/model.py:79-141]()

For details on how raw data is prepared for inference and training, see **[Data Transforms and Preprocessing Pipeline](#2.3)**.

---

