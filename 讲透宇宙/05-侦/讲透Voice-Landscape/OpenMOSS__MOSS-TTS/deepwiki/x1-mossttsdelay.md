<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · extra page MossTTSDelay · fetched 2026-12-09 -->

# MossTTSDelay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_delay/README.md](moss_tts_delay/README.md)
- [moss_tts_delay/configuration_moss_tts.py](moss_tts_delay/configuration_moss_tts.py)
- [moss_tts_delay/modeling_moss_tts.py](moss_tts_delay/modeling_moss_tts.py)
- [moss_tts_delay/processing_moss_tts.py](moss_tts_delay/processing_moss_tts.py)

</details>



MossTTSDelay is a production-optimized architecture variant in the MOSS-TTS Family that uses **multi-head parallel RVQ prediction with delay-pattern scheduling** to generate high-fidelity speech. It serves as the backbone for four models in the family: MOSS-TTS-8B, MOSS-TTSD-v1.0, MOSS-VoiceGenerator, and MOSS-SoundEffect. This architecture prioritizes long-context stability, inference speed, and production readiness.

For information about the alternative MossTTSLocal architecture, see [3.3.2](). For the streaming-focused MossTTSRealtime architecture, see [3.3.3](). For general system architecture overview, see [3.1]().

---

## Architecture Overview

### Core Design Philosophy

MossTTSDelay implements a **delay-pattern scheduling approach** to multi-codebook audio generation. Rather than predicting all RVQ layers synchronously at each time step, the architecture staggers predictions across time steps, allowing each codebook layer to benefit from previously predicted layers in a causal manner.

**Key characteristics:**

| Property | Specification |
|----------|-------------|
| **Backbone** | Single Transformer (based on **Qwen-8B** scale) [moss_tts_delay/README.md:27]() |
| **Prediction Heads** | **33 LM Heads** (1 Main Text + 32 RVQ Heads) [moss_tts_delay/README.md:28]() |
| **Audio Tokenizer** | **Cat** (Causal Audio Tokenizer) [moss_tts_delay/README.md:29]() |
| **Frame Rate** | 12.5 Hz (1s ≈ 12.5 tokens) [moss_tts_delay/README.md:31]() |
| **Scheduling** | Delay pattern: each RVQ layer offset by 1 time step [moss_tts_delay/README.md:19]() |
| **Primary Advantage** | Inference speed & Long-context stability (up to 1 hour) [moss_tts_delay/README.md:34-75]() |

**Sources:** [moss_tts_delay/README.md:11-35](), [moss_tts_delay/modeling_moss_tts.py:159-195](), [docs/moss_tts_model_card.md:42-46]()

---

### Architectural Positioning

The diagram below illustrates how `MossTTSDelay` fits into the broader MOSS-TTS family and maps its conceptual traits to specific code entities like `Qwen3Model` and `emb_ext`.

```mermaid
graph TB
    subgraph "MOSS-TTS Architecture Variants"
        DELAY["MossTTSDelay<br/>Production-Optimized"]
        LOCAL["MossTTSLocal<br/>Research-Grade"]
    end
    
    subgraph "Code Entity Space: MossTTSDelay"
        BACKBONE["Qwen3Model<br/>(Backbone Transformer)"]
        HEADS["lm_heads<br/>(ModuleList of 33 Heads)"]
        EMB["emb_ext<br/>(ModuleList of RVQ Embeddings)"]
        DELAY_LOGIC["apply_delay_pattern()<br/>(Processor Logic)"]
    end
    
    subgraph "Models Using MossTTSDelay"
        TTS8B["MOSS-TTS 8B<br/>(General TTS)"]
        TTSD["MOSS-TTSD-v1.0<br/>(Dialogue Model)"]
        VG["MOSS-VoiceGenerator<br/>(Voice Design)"]
        SE["MOSS-SoundEffect<br/>(SFX Model)"]
    end
    
    DELAY --> BACKBONE
    DELAY --> HEADS
    DELAY --> EMB
    DELAY --> DELAY_LOGIC
    
    DELAY -.->|"implemented in"| TTS8B
    DELAY -.->|"implemented in"| TTSD
    DELAY -.->|"implemented in"| VG
    DELAY -.->|"implemented in"| SE
```

**Sources:** [docs/moss_tts_model_card.md:63-69](), [docs/moss_ttsd_model_card.md:32-41](), [docs/moss_voice_generator_model_card.md:20-21](), [docs/moss_sound_effect_model_card.md:33-34]()

---

## Delay Pattern Mechanism

### Conceptual Overview

The delay pattern is a **time-shifting schedule** for multi-layer RVQ prediction. Instead of predicting all 32 RVQ codebook indices at position `t` simultaneously, the model predicts them at staggered positions. This creates a **diagonal dependency pattern** where later RVQ layers can condition on earlier layers' predictions within the same acoustic frame.

**The Pattern Logic:**
- Head 1 predicts Layer 1 of Frame $t$.
- Head 2 predicts Layer 2 of Frame $t-1$.
- Head 3 predicts Layer 3 of Frame $t-2$.
- ... and so on.

Because the Transformer is causal, when the model predicts tokens for "Step $t$", it has already seen the tokens from "Step $t-1$" in its context. This allows Layer $k$ to effectively "see" information from Layer $k-1$ from the previous time step.

**Sources:** [moss_tts_delay/README.md:48-60]()

---

### Delay Pattern Implementation

The delay pattern is applied during preprocessing by the `MossTTSDelayProcessor`.

**Algorithm (`apply_delay_pattern`):**
The function takes audio codes of shape `[T, n_vq]` and returns delayed tokens of shape `[T + n_vq - 1, n_vq]`.

```python
# [moss_tts_delay/processing_moss_tts.py:516-525]()
@staticmethod
def apply_delay_pattern(codes: torch.Tensor, pad_code: int) -> torch.Tensor:
    delayed_tokens = torch.full(
        (codes.shape[0] + codes.shape[1] - 1, codes.shape[1]),
        pad_code,
        device=codes.device,
        dtype=codes.dtype,
    )
    for i in range(codes.shape[1]):
        delayed_tokens[i : i + codes.shape[0], i] = codes[:, i]
    return delayed_tokens
```

**Example (n_vq=4, T=3):**

| Step | RVQ 0 | RVQ 1 | RVQ 2 | RVQ 3 |
|---|---|---|---|---|
| 0 | C[0,0] | PAD | PAD | PAD |
| 1 | C[1,0] | C[0,1] | PAD | PAD |
| 2 | C[2,0] | C[1,1] | C[0,2] | PAD |
| 3 | PAD | C[2,1] | C[1,2] | C[0,3] |

**Sources:** [moss_tts_delay/processing_moss_tts.py:516-525]()

---

## Model Architecture

### MossTTSDelayModel Structure

The diagram below maps the data flow from inputs to the multi-head output projections.

```mermaid
graph TB
    subgraph "Input Space"
        INPUT["input_ids<br/>[B, S, 1+n_vq]"]
    end

    subgraph "Embedding Logic (get_input_embeddings)"
        TEXT_EMB["language_model.embed_tokens<br/>(Channel 0)"]
        VQ_EMB["emb_ext ModuleList<br/>(Channels 1 to n_vq)"]
        SUM["Additive Sum<br/>[B, S, hidden_size]"]
    end

    subgraph "Backbone"
        QWEN["Qwen3Model<br/>(Transformer Layers)"]
    end

    subgraph "Output Space (lm_heads)"
        H0["lm_heads[0]<br/>(Text Head)"]
        H1["lm_heads[1]<br/>(RVQ Layer 1)"]
        HN["lm_heads[32]<br/>(RVQ Layer 32)"]
    end

    INPUT --> TEXT_EMB
    INPUT --> VQ_EMB
    TEXT_EMB --> SUM
    VQ_EMB --> SUM
    SUM --> QWEN
    QWEN --> H0
    QWEN --> H1
    QWEN --> HN
```

**Key Code Components:**
- **`emb_ext`**: A `nn.ModuleList` of `nn.Embedding` layers, one for each of the `n_vq` audio channels. [moss_tts_delay/modeling_moss_tts.py:180-183]()
- **`lm_heads`**: A `nn.ModuleList` containing the text head (index 0) and `n_vq` audio heads. [moss_tts_delay/modeling_moss_tts.py:185-191]()
- **`language_model`**: The core `Qwen3Model` backbone. [moss_tts_delay/modeling_moss_tts.py:177]()

**Sources:** [moss_tts_delay/modeling_moss_tts.py:159-195](), [moss_tts_delay/README.md:38-45]()

---

### Embedding Combination

The model combines text and audio embeddings additively in the `get_input_embeddings` method:

```python
# [moss_tts_delay/modeling_moss_tts.py:196-213]()
def get_input_embeddings(self, input_ids: torch.LongTensor) -> torch.Tensor:
    # Channel 0 is text/semantic
    inputs_embeds = self.language_model.get_input_embeddings()(input_ids[..., 0])
    
    # Channels 1 to n_vq are RVQ codebooks
    for i, embed_layer in enumerate(self.emb_ext):
        inputs_embeds = inputs_embeds + embed_layer(input_ids[..., i + 1])
    
    return inputs_embeds
```

**Sources:** [moss_tts_delay/modeling_moss_tts.py:196-213]()

---

## Processing Pipeline

### MossTTSDelayProcessor

The processor manages the conversion between raw audio/text and the structured `input_ids` required by the model. It handles the `UserMessage` and `AssistantMessage` abstractions.

**Key Processor Functions:**
- **`build_user_message`**: Constructs a structured text prompt including references and instructions. [moss_tts_delay/processing_moss_tts.py:54-121]()
- **`encode_audios_from_wav`**: Uses the `audio_tokenizer` (Cat) to convert waveforms into discrete codes. [moss_tts_delay/processing_moss_tts.py:273-294]()
- **`decode`**: Converts model-generated token IDs back into audio waveforms via the tokenizer's `decode` method. [moss_tts_delay/processing_moss_tts.py:656-681]()

**Sources:** [moss_tts_delay/processing_moss_tts.py:148-230](), [moss_tts_delay/processing_moss_tts.py:656-681]()

---

## Generation Process

### Autoregressive Loop

The `generate()` method in `MossTTSDelayModel` implements the autoregressive sampling loop. It manages `past_key_values` for efficient inference and applies specific sampling logic for the delay pattern.

**Sampling Logic Highlights:**
1. **Text Sampling**: The model checks if it is currently in an audio segment or a text segment.
2. **Audio Sampling**: It uses `audio_lengths` and `delayed_lengths` counters to determine which RVQ heads should be sampled at the current step.
3. **Hyperparameters**: Generation uses `audio_temperature`, `audio_top_p`, and `audio_top_k` to control audio variety. [docs/moss_voice_generator_model_card.md:143-152]()

**Sources:** [moss_tts_delay/modeling_moss_tts.py:392-525](), [docs/moss_tts_model_card.md:70-75]()

---

## Loss Calculation

### Multi-Head Channel Loss

During training, the model calculates a weighted sum of losses across all prediction heads.

- **Text Loss**: Standard CrossEntropy on channel 0.
- **Audio Loss**: CrossEntropy on channels 1 through `n_vq`.
- **Weighting**: Uses `channelwise_loss_weight` to balance text vs. audio importance.

```python
# [moss_tts_delay/modeling_moss_tts.py:364-373]()
normalized_losses = all_sum_losses / token_counts_safe
sample_losses = (normalized_losses * w_tensor).sum(dim=1) / w_tensor.sum()

total_loss_per_channel = all_sum_losses.sum(dim=0)
total_tokens_per_channel = all_token_nums.sum(dim=0).float().clamp(min=1.0)
channel_losses = total_loss_per_channel / total_tokens_per_channel

loss = (channel_losses * w_tensor).sum() / w_tensor.sum()
```

**Sources:** [moss_tts_delay/modeling_moss_tts.py:309-379]()

---

## Technical Specifications

| Feature | Specification |
|:---|:---|
| **Backbone Model** | Qwen-8B scale [moss_tts_delay/README.md:27]() |
| **Prediction Heads** | 33 Parallel Heads (1 Text + 32 RVQ) [moss_tts_delay/README.md:28]() |
| **Sampling Rate** | 24,000 Hz [moss_tts_delay/README.md:30]() |
| **Codebooks** | 32 RVQ layers (10-bit each) [moss_tts_delay/README.md:32]() |
| **Generation Mode** | Parallel Autoregressive (Delay-Pattern) [moss_tts_delay/README.md:33]() |

**Sources:** [moss_tts_delay/README.md:23-35](), [moss_tts_delay/configuration_moss_tts.py:25-58]()

---

