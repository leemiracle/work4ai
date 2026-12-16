<!-- source: DeepWiki mcp.deepwiki.com · repo QwenAudio/CosyVoice · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [README.md](README.md)
- [cosyvoice/cli/cosyvoice.py](cosyvoice/cli/cosyvoice.py)
- [cosyvoice/cli/frontend.py](cosyvoice/cli/frontend.py)
- [cosyvoice/cli/model.py](cosyvoice/cli/model.py)
- [cosyvoice/flow/flow_matching.py](cosyvoice/flow/flow_matching.py)
- [cosyvoice/hifigan/f0_predictor.py](cosyvoice/hifigan/f0_predictor.py)
- [cosyvoice/hifigan/generator.py](cosyvoice/hifigan/generator.py)
- [cosyvoice/llm/llm.py](cosyvoice/llm/llm.py)
- [cosyvoice/transformer/convolution.py](cosyvoice/transformer/convolution.py)
- [cosyvoice/utils/common.py](cosyvoice/utils/common.py)
- [examples/grpo/cosyvoice2/Dockerfile](examples/grpo/cosyvoice2/Dockerfile)
- [examples/grpo/cosyvoice2/README.md](examples/grpo/cosyvoice2/README.md)
- [examples/grpo/cosyvoice2/requirements.txt](examples/grpo/cosyvoice2/requirements.txt)
- [examples/grpo/cosyvoice2/run.sh](examples/grpo/cosyvoice2/run.sh)
- [examples/grpo/cosyvoice2/scripts/compute_wer.sh](examples/grpo/cosyvoice2/scripts/compute_wer.sh)
- [requirements.txt](requirements.txt)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the CosyVoice codebase. It serves as a reference for onboarding engineers to understand the implementation details and data flow of the multi-stage neural TTS pipeline.

## System Architecture Overview

The following diagram maps the high-level logical stages of CosyVoice to their respective code entities.

### Natural Language to Code Entity Map: Inference Pipeline

```mermaid
graph TD
    subgraph "Frontend (Preprocessing)"
        A["Text Input"] --> B["CosyVoiceFrontEnd"]
        C["Prompt Audio"] --> B
        B --> D["_extract_text_token"]
        B --> E["_extract_spk_embedding"]
        B --> F["_extract_speech_token"]
    end

    subgraph "Stage 1: LLM (Token Generation)"
        D & E & F --> G["TransformerLM / Qwen2LM"]
        G --> H["inference() / inference_bistream()"]
        H --> I["Speech Tokens"]
    end

    subgraph "Stage 2: Flow Matching (Mel Generation)"
        I --> J["ConditionalCFM"]
        J --> K["solve_euler()"]
        K --> L["Mel Spectrogram"]
    end

    subgraph "Stage 3: Vocoder (Waveform Synthesis)"
        L --> M["HiFTGenerator"]
        M --> N["Audio Waveform"]
    end

    style B fill:none,stroke-width:2px
    style G fill:none,stroke-width:2px
    style J fill:none,stroke-width:2px
    style M fill:none,stroke-width:2px
```
**Sources:** [cosyvoice/cli/frontend.py:30-38](), [cosyvoice/llm/llm.py:34-48](), [cosyvoice/flow/flow_matching.py:21-34](), [cosyvoice/cli/model.py:29-40]()

---

## Core Definitions

### A - C

*   **AMP (Automatic Mixed Precision)**: Used during inference and training to speed up computation. In `CosyVoiceModel`, it is toggled via the `fp16` flag [cosyvoice/cli/model.py:103-103]().
*   **CFM (Conditional Flow Matching)**: The framework used for acoustic feature generation. Implemented in `ConditionalCFM`, it uses an ODE solver to transform noise into mel-spectrograms [cosyvoice/flow/flow_matching.py:21-34]().
*   **Classifier-Free Guidance (CFG)**: A technique to improve synthesis quality by combining conditional and unconditional model outputs. Controlled by `inference_cfg_rate` [cosyvoice/flow/flow_matching.py:102-117]().

### F - H

*   **F0 Predictor**: A module within the vocoder pipeline that predicts the fundamental frequency (pitch) from mel-spectrograms. Classes include `ConvRNNF0Predictor` and `CausalConvRNNF0Predictor` for streaming [cosyvoice/hifigan/f0_predictor.py:23-28](), [cosyvoice/hifigan/f0_predictor.py:62-67]().
*   **Flow Matching**: See **CFM**.
*   **GRPO (Group Relative Policy Optimization)**: A reinforcement learning algorithm used for fine-tuning CosyVoice2/3 models to improve prosody and consistency [examples/grpo/cosyvoice2/run.sh:74-75]().
*   **HiFTNet**: The specific HiFiGAN-based vocoder architecture used in CosyVoice, which incorporates a source-filter mechanism [cosyvoice/cli/model.py:39-39]().

### L - R

*   **LLM (Large Language Model)**: The first stage of the pipeline that predicts speech tokens from text and speaker embeddings. It uses a `TransformerLM` or `Qwen2LM` backbone [cosyvoice/llm/llm.py:34-48]().
*   **Mel-Overlap**: During streaming, a segment of the mel-spectrogram is overlapped and faded using a Hamming window to ensure smooth transitions between chunks [cosyvoice/cli/model.py:44-46]().
*   **RAS (Repetition Aware Sampling)**: A sampling strategy used in the LLM to prevent infinite loops or repetitive speech patterns. Implemented in `ras_sampling` [cosyvoice/utils/common.py:138-144]().

### S - T

*   **SFT (Supervised Fine-Tuning)**: A mode of inference where the model uses a pre-defined speaker ID rather than a zero-shot prompt [cosyvoice/cli/cosyvoice.py:80-82]().
*   **Speech Token**: A discrete representation of audio. CosyVoice uses Whisper-based tokens extracted via `_extract_speech_token` [cosyvoice/cli/frontend.py:95-106]().
*   **TTSFRD**: A high-performance text normalization engine. If unavailable, the system falls back to `wetext` [cosyvoice/cli/frontend.py:56-74]().

---

## Data Flow & Implementation Details

### LLM Input Sequence Construction
The `TransformerLM` constructs a unistream sequence for the decoder. The sequence is composed as follows:
`[SOS] + [Speaker Embedding] + [Text Tokens] + [Task ID] + [Speech Tokens]`.

| Component | Code Implementation | Source |
| :--- | :--- | :--- |
| **SOS/Task ID** | `self.llm_embedding` weights | [cosyvoice/llm/llm.py:132-134]() |
| **Text Tokens** | `self.text_encoder` output | [cosyvoice/llm/llm.py:124-125]() |
| **Spk Embed** | `self.spk_embed_affine_layer` projection | [cosyvoice/llm/llm.py:128-130]() |
| **Speech Tokens**| `self.speech_embedding` lookup | [cosyvoice/llm/llm.py:137-137]() |

**Sources:** [cosyvoice/llm/llm.py:91-98](), [cosyvoice/llm/llm.py:118-142]()

### Flow Matching ODE Solver
The `solve_euler` function implements the Euler method for solving the Probability Flow ODE.

```mermaid
graph LR
    subgraph "solve_euler loop"
        direction TB
        Step1["Assign x_in = current_noise"]
        Step2["forward_estimator(x_in, mask, mu, t, spks, cond)"]
        Step3["Apply CFG: (1+rate)*dphi - rate*cfg_dphi"]
        Step4["Update x = x + dt * dphi"]
        Step1 --> Step2 --> Step3 --> Step4 --> Step1
    end
```
**Sources:** [cosyvoice/flow/flow_matching.py:71-124]()

### Streaming Cache Management
`CosyVoiceModel` maintains several dictionaries to handle stateful streaming across multiple requests identified by a `uuid`.

| Cache Dictionary | Purpose | Implementation Pointer |
| :--- | :--- | :--- |
| `flow_cache_dict` | Stores noise (`z`) and encoder output (`mu`) for Flow continuity. | [cosyvoice/cli/model.py:61]() |
| `hift_cache_dict` | Stores mel and source signal history for the vocoder. | [cosyvoice/cli/model.py:62]() |
| `mel_overlap_dict`| Stores the tail of the previous mel chunk for cross-fading. | [cosyvoice/cli/model.py:60]() |

**Sources:** [cosyvoice/cli/model.py:58-63](), [cosyvoice/cli/model.py:145-160]()