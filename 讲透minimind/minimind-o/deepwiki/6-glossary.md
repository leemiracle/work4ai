<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-o · page 6 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [dataset/omni_dataset.py](dataset/omni_dataset.py)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_omni.py](model/model_omni.py)
- [requirements.txt](requirements.txt)
- [trainer/train_sft_omni.py](trainer/train_sft_omni.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)
- [webui/web_demo.html](webui/web_demo.html)
- [webui/web_demo.py](webui/web_demo.py)

</details>



This page provides definitions for the technical terms, abbreviations, and domain-specific concepts used throughout the MiniMind-O codebase. It serves as a reference for onboarding engineers to understand the relationship between the multimodal architecture and its implementation.

## Domain Concepts

### 1. Thinker-Talker Architecture
The core design pattern of MiniMind-O, splitting the model into two functional paths that share a common hidden space.
*   **Thinker**: The primary transformer backbone (based on MiniMind) responsible for processing text, image, and audio inputs and generating text responses. It is implemented in `MiniMindModel` [model/model_minimind.py:165-197]() and aliased within `MiniMindOmni` [model/model_omni.py:110-111]().
*   **Talker**: A secondary module that branches off from a middle layer of the Thinker to generate audio tokens (Mimi codes). It is implemented as `TalkerModule` [model/model_omni.py:88-103]().

### 2. Bridge Layer
The specific layer index in the Thinker's transformer stack where the hidden states are extracted and passed into the Talker module. This allows the Talker to "listen" to the Thinker's internal representations.
*   **Implementation**: Defined in `OmniConfig` as `bridge_layer`, defaulting to the middle of the Thinker stack [model/model_omni.py:29-29]().
*   **Data Flow**: In `MiniMindOmni.forward`, the hidden states are extracted after the specified layer and processed by the Talker's projection layer `embed_proj` [model/model_omni.py:228-232]().

### 3. Mimi Codebook
A hierarchical neural audio codec used to discretize audio into 8 layers of tokens. MiniMind-O predicts these tokens to generate speech.
*   **Layers**: 8 layers of codebooks used for MTP [model/model_omni.py:60-60]().
*   **Sampling Rate**: 24 kHz audio compressed to 12.5 Hz token frequency [README.md:93-93]().
*   **Special Tokens**: Includes `<|audio_pad|>` (2049), `<|audio_stop|>` (2050), and `<|audio_spk|>` (2051) [model/model_omni.py:20-22]().

### 4. MTP (Multi-Token Prediction)
A technique where the Talker predicts multiple Mimi codebook layers simultaneously for a single time step, rather than predicting them sequentially.
*   **Implementation**: Handled by `TalkerHead`, which uses a shared `base` linear layer and 8 separate `adapters` (one for each Mimi layer) [model/model_omni.py:57-66]().

---

## Architectural Mapping

The following diagram bridges the conceptual "Omni" space to the specific classes and files in the repository.

**Diagram: Conceptual to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural-Language-Multimodal-Space"
        InputAudio["Audio Input (SenseVoice)"]
        InputVision["Image Input (SigLIP2)"]
        OutputText["Text Generation"]
        OutputAudio["Speech Generation (Mimi)"]
    end

    subgraph "Code-Entity-Space (model_omni.py / model_minimind.py)"
        AudioEnc["SenseVoiceAudioProcessor"]
        VisionEnc["SiglipVisionModel"]
        
        ProjA["MMAudioProjector"]
        ProjV["MMVisionProjector"]
        
        Backbone["MiniMindModel (Thinker)"]
        Talker["TalkerModule (Talker)"]
        
        HeadT["lm_head (Linear)"]
        HeadA["TalkerHead (MTP)"]
    end

    InputAudio --> AudioEnc
    InputVision --> VisionEnc
    
    AudioEnc --> ProjA
    VisionEnc --> ProjV
    
    ProjA --> Backbone
    ProjV --> Backbone
    
    Backbone -- "bridge_layer" --> Talker
    Backbone --> HeadT
    Talker --> HeadA
    
    HeadT --> OutputText
    HeadA --> OutputAudio
```
**Sources:** [model/model_omni.py:31-122](), [model/model_minimind.py:165-226](), [README.md:54-64]()

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SFT** | Supervised Fine-Tuning. The primary training method used in the pipeline. | [trainer/train_sft_omni.py:141-141]() |
| **VAD** | Voice Activity Detection. Used in the WebUI and inference to detect speech boundaries via Silero VAD. | [model/model_omni.py:311-311]() |
| **Barge-in** | The ability for a user to interrupt the model's audio output with new speech. | [README.md:33-33](), [model/model_omni.py:341-344]() |
| **MoE** | Mixture of Experts. A sparse architecture variant supported by the backbone. | [model/model_minimind.py:140-163]() |
| **GQA** | Grouped Query Attention. Used in the transformer blocks for efficiency. | [model/model_minimind.py:91-125]() |
| **YaRN** | Yet another RoPE extensioN. A scaling method for Rotary Positional Embeddings. | [model/model_minimind.py:64-73]() |
| **Speaker Embedding** | A vector (dim 192) representing a specific voice's characteristics for zero-shot cloning. | [model/model_omni.py:23-23]() |
| **RealtimeSession** | A class managing the state of a duplex conversation, including VAD and streaming. | [model/model_omni.py:304-304]() |

---

## Data Flow: Training vs. Inference

The training process involves a complex collation of text, audio, and vision tokens into a single batch, while inference focuses on streaming generation.

**Diagram: Training Data Flow (omni_collate_fn)**
```mermaid
graph LR
    subgraph "Dataset-omni_dataset.py"
        Raw["Parquet Row"]
        LoadA["load_audio_inputs"]
        LoadI["load_image_inputs"]
    end

    subgraph "Collation-train_sft_omni.py"
        Collate["omni_collate_fn"]
        PadA["Pad Audio Features"]
        Stack["Stack Tensors"]
    end

    subgraph "Loss-Calculation"
        TLoss["Text CrossEntropy"]
        ALoss["Audio CrossEntropy (MTP)"]
        Aux["MoE Aux Loss"]
    end

    Raw --> LoadA
    Raw --> LoadI
    LoadA --> Collate
    LoadI --> Collate
    Collate --> PadA
    PadA --> Stack
    Stack -- "MiniMindOmni.forward()" --> TLoss
    Stack -- "MiniMindOmni.forward()" --> ALoss
    Stack -- "MiniMindOmni.forward()" --> Aux
```
**Sources:** [dataset/omni_dataset.py:44-75](), [trainer/train_sft_omni.py:25-49](), [trainer/train_sft_omni.py:73-96]()

### Key Implementation Details
*   **Audio Loss Weighting**: The `audio_stop_token` (2050) is given a 10x weight (1 + 9) during training to ensure the model learns when to finish speaking [trainer/train_sft_omni.py:89-90]().
*   **Scheduled Sampling**: Used during training to bridge the gap between teacher forcing and auto-regressive generation, where the model sometimes uses its own predicted audio tokens [dataset/omni_dataset.py:68-68]().
*   **Dual-Path Loss**: The total loss is a summation of `text_loss`, `audio_loss`, and `res.aux_loss` (for MoE) [trainer/train_sft_omni.py:96-96]().
*   **Talker Warm-start**: During initialization, the Talker's transformer layers can be initialized by copying weights from the final layers of the Thinker [trainer/trainer_utils.py:86-90]().
*   **Audio Augmentation**: The dataset applies various perturbations (speed, noise, volume, time masking, low-pass filter, reverb) to the input audio to improve robustness [dataset/omni_dataset.py:89-121]().

**Sources:** [dataset/omni_dataset.py:1-158](), [model/model_minimind.py:10-46](), [model/model_omni.py:10-122](), [trainer/train_sft_omni.py:25-139](), [trainer/trainer_utils.py:66-105](), [README.md:1-100]()