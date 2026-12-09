<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step · page 9 Glossary · fetched 2026-12-09 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/apg_guidance.py](acestep/apg_guidance.py)
- [acestep/language_segmentation/language_filters.py](acestep/language_segmentation/language_filters.py)
- [acestep/music_dcae/music_dcae_pipeline.py](acestep/music_dcae/music_dcae_pipeline.py)
- [acestep/music_dcae/music_vocoder.py](acestep/music_dcae/music_vocoder.py)
- [acestep/pipeline_ace_step.py](acestep/pipeline_ace_step.py)
- [acestep/schedulers/scheduling_flow_match_euler_discrete.py](acestep/schedulers/scheduling_flow_match_euler_discrete.py)
- [acestep/schedulers/scheduling_flow_match_heun_discrete.py](acestep/schedulers/scheduling_flow_match_heun_discrete.py)
- [acestep/schedulers/scheduling_flow_match_pingpong.py](acestep/schedulers/scheduling_flow_match_pingpong.py)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)
- [colab_inference.ipynb](colab_inference.ipynb)
- [trainer.py](trainer.py)

</details>



This page provides definitions for the technical terminology, architectural components, and domain-specific jargon used within the ACE-Step codebase. It serves as a reference for onboarding engineers to understand how conceptual terms map to specific code entities and implementation logic.

## Core System Architecture

The following diagram illustrates the relationship between high-level system components and their corresponding class implementations within the codebase.

### System to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Pipeline Orchestrator"]
        B["Audio Compression (DCAE)"]
        C["Main Generative Model"]
        D["Text Processing"]
        E["Vocal/Audio Synthesis"]
    end

    subgraph "Code Entity Space"
        A1["ACEStepPipeline"]
        B1["MusicDCAE"]
        C1["ACEStepTransformer2DModel"]
        D1["UMT5EncoderModel"]
        E1["ADaMoSHiFiGANV1"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    A1 -->|Orchestrates| B1
    A1 -->|Orchestrates| C1
    B1 -->|Uses| E1
```
**Sources:** [acestep/pipeline_ace_step.py:94-204](), [acestep/music_dcae/music_dcae_pipeline.py:30-41]()

---

## Definitions and Code Pointers

### APG (Adaptive Projective Guidance)
A guidance mechanism used during inference to enhance the quality and adherence of the generated music to the input prompts. It involves projecting the difference between conditional and unconditional predictions.
*   **Implementation:** `apg_forward` in [acestep/apg_guidance.py:33-56]().
*   **Usage:** Called within the `ACEStepPipeline` generation loop to adjust the `noise_pred`.

### CFG (Classifier-Free Guidance)
A standard technique in diffusion models to trade off sample variety for fidelity by combining conditional and unconditional model outputs.
*   **Implementation:** `cfg_forward` in [acestep/apg_guidance.py:59-60]().
*   **Double-Conditioning:** A specialized version `cfg_double_condition_forward` [acestep/apg_guidance.py:63-74]() handles simultaneous text and lyric constraints.

### DCAE (Deep Compression AutoEncoder)
A model used to compress high-resolution audio into a low-dimensional latent space for efficient diffusion. ACE-Step specifically utilizes the Sana DCAE architecture.
*   **Implementation:** `MusicDCAE` class in [acestep/music_dcae/music_dcae_pipeline.py:30-144]().
*   **Latent Factors:** Uses a `scale_factor` of 0.1786 and `shift_factor` of -1.9091 for normalization [acestep/music_dcae/music_dcae_pipeline.py:59-60]().

### Flow-Matching
The generative framework used by ACE-Step (as opposed to standard Gaussian Diffusion). It learns a vector field that transforms noise into data samples along a probability path.
*   **Schedulers:** Supported via `FlowMatchEulerDiscreteScheduler` [acestep/schedulers/scheduling_flow_match_euler_discrete.py:44](), `FlowMatchHeunDiscreteScheduler` [acestep/schedulers/scheduling_flow_match_heun_discrete.py:44](), and `FlowMatchPingPongScheduler` [acestep/schedulers/scheduling_flow_match_pingpong.py:44]().

### Overlapped Decoding
A technique used during the audio reconstruction phase to generate long-form music (up to 4 minutes) without boundary artifacts by processing segments with overlapping windows and crossfading.
*   **Implementation:** `decode_overlap` in [acestep/music_dcae/music_dcae_pipeline.py:147-185]().
*   **Parameters:** Uses a `crossfade_len_audio` of 128 samples [acestep/music_dcae/music_dcae_pipeline.py:182]().

### REPA (Representation Alignment)
The process of aligning semantic representations from self-supervised models (MERT and m-hubert) during training to ensure the transformer captures musical and linguistic nuances.
*   **Training Integration:** The `Pipeline` class in the trainer handles the extraction of SSL features [trainer.py:145-191]().

---

## Data Flow: From Text to Audio

The diagram below traces the transformation of data through the various internal representations.

### Data Transformation Flow
```mermaid
sequenceDiagram
    participant U as User Input (Text/Lyrics)
    participant TE as UMT5EncoderModel
    participant TR as ACEStepTransformer2DModel
    participant DC as MusicDCAE (Encoder/Decoder)
    participant VC as ADaMoSHiFiGANV1 (Vocoder)

    U->>TE: Raw Text/Lyrics
    TE->>TR: Text Embeddings [B, L, D]
    Note over TR: Flow-Matching Inference Loop
    TR->>DC: Generated Latents [B, C, H, W]
    DC->>DC: dcae.decoder(latents)
    DC->>VC: Mel Spectrograms
    VC->>U: Final Audio Waveform (44.1kHz/48kHz)
```
**Sources:** [acestep/pipeline_ace_step.py:189-210](), [acestep/music_dcae/music_dcae_pipeline.py:115-144](), [trainer.py:88-93]()

---

## Key Abbreviations

| Abbreviation | Full Term | Context in Code |
| :--- | :--- | :--- |
| **BSR** | Base Sample Rate | Usually 48,000Hz for input and 44,100Hz for internal processing [acestep/music_dcae/music_dcae_pipeline.py:44-46](). |
| **LoRA** | Low-Rank Adaptation | Used for fine-tuning specific tasks like Chinese Rap [trainer.py:73-83](). |
| **SSL** | Self-Supervised Learning | Refers to MERT/mHuBERT models used for loss calculation [trainer.py:98-143](). |
| **RTF** | Real-Time Factor | Performance metric; ACE-Step achieves ~15x faster than real-time on A100 [README.md:29](). |

**Sources:** [README.md:27-31](), [trainer.py:36-143](), [acestep/music_dcae/music_dcae_pipeline.py:43-47]()